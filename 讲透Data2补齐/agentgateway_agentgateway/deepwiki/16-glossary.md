<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 16 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/resource.pb.go](api/resource.pb.go)
- [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go](controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go)
- [controller/api/v1alpha1/agentgateway/zz_generated.deepcopy.go](controller/api/v1alpha1/agentgateway/zz_generated.deepcopy.go)
- [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaybackends.yaml](controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaybackends.yaml)
- [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaypolicies.yaml](controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaypolicies.yaml)
- [controller/pkg/agentgateway/plugins/backend_policies.go](controller/pkg/agentgateway/plugins/backend_policies.go)
- [controller/pkg/agentgateway/plugins/traffic_plugin.go](controller/pkg/agentgateway/plugins/traffic_plugin.go)
- [crates/agentgateway/src/llm/mod.rs](crates/agentgateway/src/llm/mod.rs)
- [crates/agentgateway/src/llm/model_router.rs](crates/agentgateway/src/llm/model_router.rs)
- [crates/agentgateway/src/llm/tests.rs](crates/agentgateway/src/llm/tests.rs)
- [crates/agentgateway/src/mcp/handler.rs](crates/agentgateway/src/mcp/handler.rs)
- [crates/agentgateway/src/mcp/mcp_tests.rs](crates/agentgateway/src/mcp/mcp_tests.rs)
- [crates/agentgateway/src/mcp/mod.rs](crates/agentgateway/src/mcp/mod.rs)
- [crates/agentgateway/src/mcp/router.rs](crates/agentgateway/src/mcp/router.rs)
- [crates/agentgateway/src/mcp/session.rs](crates/agentgateway/src/mcp/session.rs)
- [crates/agentgateway/src/mcp/sse.rs](crates/agentgateway/src/mcp/sse.rs)
- [crates/agentgateway/src/mcp/streamablehttp.rs](crates/agentgateway/src/mcp/streamablehttp.rs)
- [crates/agentgateway/src/mcp/upstream/mod.rs](crates/agentgateway/src/mcp/upstream/mod.rs)
- [crates/agentgateway/src/proxy/httpproxy.rs](crates/agentgateway/src/proxy/httpproxy.rs)
- [crates/agentgateway/src/proxy/mod.rs](crates/agentgateway/src/proxy/mod.rs)
- [crates/agentgateway/src/store/binds.rs](crates/agentgateway/src/store/binds.rs)
- [crates/agentgateway/src/types/agent.rs](crates/agentgateway/src/types/agent.rs)
- [crates/agentgateway/src/types/agent_xds.rs](crates/agentgateway/src/types/agent_xds.rs)
- [crates/agentgateway/src/types/local.rs](crates/agentgateway/src/types/local.rs)
- [crates/agentgateway/src/types/local_tests.rs](crates/agentgateway/src/types/local_tests.rs)
- [crates/agentgateway/tests/tests/llm.rs](crates/agentgateway/tests/tests/llm.rs)
- [crates/protos/proto/resource.proto](crates/protos/proto/resource.proto)
- [schema/config.json](schema/config.json)
- [schema/config.md](schema/config.md)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the `agentgateway` project. It serves as a technical reference to map conceptual terminology to specific implementation details and code entities across the Rust data plane and Go control plane.

## Core Networking and Proxy Terms

### Bind
A `Bind` represents a specific network interface and port that the gateway listens on. It serves as the parent container for one or more **Listeners**.
*   **Implementation**: Defined by the `Bind` struct in [crates/agentgateway/src/types/agent.rs:48-57]().
*   **Lifecycle**: The `Gateway::run` function manages the lifecycle of binds, subscribing to `BindEvent` updates and spawning `run_bind` for each configured entry [crates/agentgateway/src/proxy/gateway.rs:168-171]() and [crates/agentgateway/src/store/binds.rs:135-139]().
*   **Internal Wildcard**: An internal bind with port 0 acts as a fallback for in-process routing (CONNECT re-entry) [crates/agentgateway/src/types/agent.rs:62-65]().
*   **Configuration**: In local configuration, these are defined as an array of `LocalBind` objects [schema/config.json:18-24]().

Sources: [crates/agentgateway/src/types/agent.rs:48-65](), [crates/agentgateway/src/store/binds.rs:135-139](), [schema/config.json:18-24]()

### Listener
A `Listener` is a logical grouping of routes associated with a specific hostname (which can be a wildcard) and protocol.
*   **Implementation**: Defined in the Rust types as `Listener` [crates/agentgateway/src/types/agent.rs:118-127]().
*   **Matching**: Listeners filter traffic based on the `hostname` field, supporting SNI and Host header matching via the `matches` function [crates/agentgateway/src/types/agent.rs:147-153]().

Sources: [crates/agentgateway/src/types/agent.rs:118-153]()

### Route
A `Route` defines how an incoming request (HTTP or TCP) is matched and which **Backend** it should be forwarded to.
*   **HTTP Route**: Matches based on path, headers, and methods. Defined via `Route` [crates/agentgateway/src/types/agent.rs:33-33]().
*   **TCP Route**: Used for Layer 4 proxying. Defined via `TCPRoute` [crates/agentgateway/src/types/agent.rs:37-37]().
*   **Delegation**: Routes can be organized into `RouteGroups` for hierarchical composition. The selection logic follows a chain resolved by `select_route_chain`, which includes cycle detection and lookup in the `BindStore` [crates/agentgateway/src/proxy/httpproxy.rs:156-194]().

Sources: [crates/agentgateway/src/types/agent.rs:33-33](), [crates/agentgateway/src/types/agent.rs:37-37](), [crates/agentgateway/src/proxy/httpproxy.rs:156-194]()

### Backend
A `Backend` is an upstream service or endpoint that receives traffic from the gateway.
*   **Types**: Can be a simple service, an AI provider, or an MCP server.
*   **Implementation**: Represented in code by the `Backend` enum [crates/agentgateway/src/types/agent.rs:28-29]() and handled for AI specifically via `AIBackend` [crates/agentgateway/src/llm/mod.rs:80-86]().
*   **Selection**: Backends are selected via weighted distribution in `select_backend` [crates/agentgateway/src/proxy/httpproxy.rs:72-78]().

Sources: [crates/agentgateway/src/types/agent.rs:28-29](), [crates/agentgateway/src/llm/mod.rs:80-86](), [crates/agentgateway/src/proxy/httpproxy.rs:72-78]()

### Natural Language to Code Entity: Traffic Routing
The following diagram bridges the conceptual flow of a request to the specific Rust structs and logic used in the codebase.

Title: "Request Routing Flow"
```mermaid
graph TD
    subgraph "IngressSpace"
        A["NetworkPacket"] --> B["Bind"]
    end

    subgraph "LogicalSpace"
        B --> C["Listener"]
        C --> D["Route"]
        D -- "select_best_route (http::route::select_best_route)" --> E["PathMatch"]
        E --> F["RouteBackendReference"]
    end

    subgraph "UpstreamSpace"
        F --> G["AIBackend (llm::AIBackend)"]
        G -- "AIProvider (llm::AIProvider)" --> H["NamedAIProvider (llm::NamedAIProvider)"]
        H --> I["InferenceRouting (http::ext_proc::InferenceRouting)"]
    end
```
Sources: [crates/agentgateway/src/types/agent.rs:48-127](), [crates/agentgateway/src/proxy/httpproxy.rs:72-194](), [crates/agentgateway/src/store/binds.rs:18-42](), [crates/agentgateway/src/llm/mod.rs:80-150]()

---

## AI and Agentic Protocols

### MCP (Model Context Protocol)
A protocol that allows AI models to interact with external tools, prompts, and resources.
*   **Implementation**: Configured via `McpBackend` [crates/agentgateway/src/types/agent.rs:32-32]() and `McpTarget` [crates/agentgateway/src/types/agent.rs:33-33](). The `set_mcp_cel_context` function populates CEL context with MCP-specific information [crates/agentgateway/src/proxy/httpproxy.rs:133-154]().
*   **Authorization**: Handled via `McpAuthorizationSet` which defines RBAC access control for tools and resources [crates/agentgateway/src/store/binds.rs:24-24]().
*   **Authentication**: Supports custom authentication logic via `McpAuthentication` [crates/agentgateway/src/types/agent.rs:32-32]().
*   **Multiplexing**: The gateway can fan-out requests to multiple MCP backends and merge responses, often using name prefixing to avoid collisions [crates/agentgateway/src/mcp/mcp_tests.rs:151-212]().

Sources: [crates/agentgateway/src/types/agent.rs:32-33](), [crates/agentgateway/src/store/binds.rs:24-24](), [crates/agentgateway/src/mcp/mcp_tests.rs:151-212](), [crates/agentgateway/src/proxy/httpproxy.rs:133-154]()

### A2A (Agent-to-Agent)
A protocol enabling direct communication between autonomous agents, supporting skill discovery and card metadata.
*   **Implementation**: Logic for A2A policies is encapsulated in `A2aPolicy` [crates/agentgateway/src/types/agent.rs:28-29]().

Sources: [crates/agentgateway/src/types/agent.rs:28-29]()

### AgentCore
Integration with AWS Bedrock AgentCore for running agentic workflows.
*   **Implementation**: Managed via the `agentcore` module [crates/agentgateway/src/types/local.rs:43-43]().

Sources: [crates/agentgateway/src/types/local.rs:43-43]()

### Token-Based Processing
*   **Token Counting**: The gateway can count or estimate tokens to enable accurate rate limits via integration with `agent_llm::tokenizer` [crates/agentgateway/src/llm/mod.rs:9-9]().
*   **SSE (Server-Sent Events)**: Standard for streaming AI responses. SSE targets are specified via `SseTargetSpec` [crates/agentgateway/src/types/agent.rs:37-37]().

Sources: [crates/agentgateway/src/llm/mod.rs:9-9](), [crates/agentgateway/src/types/agent.rs:37-37]()

### ModelCatalog
A system for tracking LLM cost, model pricing, and cost-based observability.
*   **Implementation**: Configured via `ModelCatalogSource` [schema/config.json:153-162](). Pricing includes rates for input, output, cache reads/writes, and reasoning tokens [schema/config.md:17-29]().

Sources: [schema/config.json:153-162](), [schema/config.md:17-29]()

### InferencePool and EPP
Integration with Gateway API Inference Extension `InferencePool` and the Endpoint Picker Protocol (EPP) for advanced LLM load balancing.
*   **Implementation**: Traffic policies can target `InferencePool`. `InferenceRouting` defines the destination mode [crates/agentgateway/src/store/binds.rs:19-19]().

Sources: [crates/agentgateway/src/store/binds.rs:19-19]()

---

## Policy and Security

### CEL (Common Expression Language)
A non-Turing complete language used throughout the gateway for dynamic policy evaluation, log filtering, and authorization.
*   **Architecture**: Expressions are compiled and evaluated via context builders [crates/agentgateway/src/proxy/httpproxy.rs:113-131]().
*   **Usage**: Used for log filtering, header modification, and dynamic limits.

Sources: [crates/agentgateway/src/proxy/httpproxy.rs:113-131]()

### ExtAuthz (External Authorization)
A policy that delegates authorization decisions to an external service via gRPC or HTTP.
*   **Implementation**: Represented as `LocalExtAuthzPolicy` [crates/agentgateway/src/types/local.rs:45-45]().

Sources: [crates/agentgateway/src/types/local.rs:45-45]()

### ExtProc (External Processing)
A policy that allows an external service to mutate requests or responses using bidirectional streaming.
*   **Implementation**: Defined as `LocalExtProcPolicy` [crates/agentgateway/src/types/local.rs:47-47]().
*   **Modes**: Supports various `BodySendMode` parameters [crates/agentgateway/src/types/agent_xds.rs:69-78]().

Sources: [crates/agentgateway/src/types/local.rs:47-47](), [crates/agentgateway/src/types/agent_xds.rs:69-78]()

### RBAC (Role-Based Access Control)
Implemented using `RuleSet` and `Authorization` policies which define allow/deny logic based on CEL [crates/agentgateway/src/types/agent.rs:28-29]().

Sources: [crates/agentgateway/src/types/agent.rs:28-29]()

### OIDC (OpenID Connect)
Browser-native authentication flow supporting PKCE and session management.
*   **Implementation**: Managed via session persistence and upstream/downstream integrations [crates/agentgateway/src/store/binds.rs:21-22]().

Sources: [crates/agentgateway/src/store/binds.rs:21-22]()

### ID-JAG / Cross-App Access / OAuth Token Exchange
Identity Assertion Authorization Grant mechanisms and RFC 8693 Token Exchange for secure cross-application access.
*   **Implementation**: Included in `BackendAuth` and token exchange handling [crates/agentgateway/src/types/local.rs:18-19]().

Sources: [crates/agentgateway/src/types/local.rs:18-19]()

---

## Infrastructure and Integration

### XDS (xDS API)
The protocol used by the control plane to push dynamic configuration to the gateway.
*   **Conversion**: The gateway converts XDS protobufs into internal representations in the `agent_xds` module [crates/agentgateway/src/types/agent_xds.rs:1-16]().
*   **Diagnostics**: Configuration translation errors and warnings are tracked via the `Diagnostics` struct [crates/agentgateway/src/types/agent_xds.rs:50-67]().

Sources: [crates/agentgateway/src/types/agent_xds.rs:1-16](), [crates/agentgateway/src/types/agent_xds.rs:50-67]()

### HBONE (HTTP-Based Overlay Network)
A tunneling protocol used in service mesh integrations (Istio) that wraps TCP traffic in HTTP/2.
*   **Implementation**: Configured via `TunnelProtocol` settings on binds [crates/agentgateway/src/types/agent.rs:48-57]().

Sources: [crates/agentgateway/src/types/agent.rs:48-57]()

### Waypoint
An architectural pattern where the gateway acts as a dedicated policy enforcement point for a specific service or workload in a mesh.
*   **Implementation**: Supported via internal route handling and proxy forwarding modes.

Sources: [crates/agentgateway/src/types/agent.rs:48-65]()

### Natural Language to Code Entity: Configuration Management
The following diagram shows how configuration is ingested and processed.

Title: "Configuration Ingestion Pipeline"
```mermaid
graph LR
    subgraph "InputSources"
        SourceA["LocalConfig YAML (schema/config.json)"]
        SourceB["Xds Protobuf (crates/agentgateway/src/types/agent_xds.rs)"]
    end

    subgraph "Processing"
        SourceA --> Conv["NormalizedLocalConfig::from (crates/agentgateway/src/types/local.rs)"]
        SourceB --> Proto["agent_xds::translation (crates/agentgateway/src/types/agent_xds.rs)"]
    end

    subgraph "InternalState"
        Conv --> Store["Store (crates/agentgateway/src/store/binds.rs)"]
        Proto --> Store
        Store --> Policy["RequestPolicy (crates/agentgateway/src/store/binds.rs)"]
    end
```
Sources: [crates/agentgateway/src/types/local.rs:79-117](), [crates/agentgateway/src/types/agent_xds.rs:1-16](), [crates/agentgateway/src/store/binds.rs:110-132](), [schema/config.json:1-122]()

---

## Abbreviations Table

| Abbreviation | Full Name | Code Pointer / Context |
| :--- | :--- | :--- |
| **CEL** | Common Expression Language | Core logic for dynamic policies [crates/agentgateway/src/proxy/httpproxy.rs:113-131](). |
| **JWKS** | JSON Web Key Set | Used for JWT authentication [crates/agentgateway/src/types/agent.rs:28-29](). |
| **mTLS** | Mutual TLS | Handled via `ServerTLSConfig` with client cert verifiers [crates/agentgateway/src/types/agent.rs:162-188](). |
| **OTLP** | OpenTelemetry Protocol | Used for tracing and logging [crates/agentgateway/src/store/binds.rs:173-173](). |
| **SSE** | Server-Sent Events | Standard for streaming AI responses [crates/agentgateway/src/types/agent.rs:37-37](). |
| **A2A** | Agent-to-Agent | Inter-agent communication protocol [crates/agentgateway/src/types/agent.rs:28-29](). |
| **MCP** | Model Context Protocol | Tool/resource federation for LLMs [crates/agentgateway/src/types/agent.rs:32-33](). |
| **OIDC** | OpenID Connect | Browser-native authentication flow [crates/agentgateway/src/store/binds.rs:21-22](). |
| **RBAC** | Role-Based Access Control | Permission logic using CEL [crates/agentgateway/src/types/agent.rs:28-29](). |
| **EPP** | Endpoint Picker Protocol | Integration for inference routing and dynamic endpoints [crates/agentgateway/src/store/binds.rs:19-19](). |
| **ID-JAG** | Identity Assertion Authorization Grant | Cross-app identity forwarding [crates/agentgateway/src/types/local.rs:18-19](). |

Sources: [crates/agentgateway/src/types/agent.rs:28-29](), [crates/agentgateway/src/types/agent.rs:32-33](), [crates/agentgateway/src/types/agent.rs:37-37](), [crates/agentgateway/src/types/agent.rs:162-188](), [crates/agentgateway/src/store/binds.rs:19-22](), [crates/agentgateway/src/store/binds.rs:173-173](), [crates/agentgateway/src/types/local.rs:18-19](), [crates/agentgateway/src/proxy/httpproxy.rs:113-131]()