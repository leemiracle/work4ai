<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.secrets.baseline](.secrets.baseline)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/docs/architecture/plugins.md](docs/docs/architecture/plugins.md)
- [mcpgateway/common/models.py](mcpgateway/common/models.py)
- [mcpgateway/main.py](mcpgateway/main.py)
- [mcpgateway/plugins/__init__.py](mcpgateway/plugins/__init__.py)
- [mcpgateway/plugins/gateway_plugin_manager.py](mcpgateway/plugins/gateway_plugin_manager.py)
- [mcpgateway/schemas.py](mcpgateway/schemas.py)
- [tests/integration/test_plugin_runtime_redis.py](tests/integration/test_plugin_runtime_redis.py)
- [tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py](tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py)
- [tests/unit/mcpgateway/test_main.py](tests/unit/mcpgateway/test_main.py)
- [tests/unit/mcpgateway/test_main_extended.py](tests/unit/mcpgateway/test_main_extended.py)
- [tests/unit/mcpgateway/test_models.py](tests/unit/mcpgateway/test_models.py)
- [tests/unit/mcpgateway/test_schemas.py](tests/unit/mcpgateway/test_schemas.py)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and architectural concepts used within ContextForge. It is intended to help onboarding engineers navigate the architectural concepts, implementation details, and service boundaries of the MCP gateway.

## Core Concepts & Protocols

### Model Context Protocol (MCP)
The primary protocol used by ContextForge to standardize how AI models interact with external tools, content, and context.
*   **Implementation**: ContextForge implements the MCP specification, supporting features like dynamic tool discovery, resources, and prompt execution [mcpgateway/common/models.py:6-14]().
*   **Protocol Version**: Configurable via protocol version headers and settings [mcpgateway/main.py:113]().

### Gateway Federation
The process of aggregating multiple upstream MCP servers, REST APIs, or gRPC services into a single, unified MCP-compliant endpoint.
*   **Code Entity**: Gateway routing and service layers manage the lifecycle, discovery, and capability aggregation of federated backends [CHANGELOG.md:14-16]().

### Virtual Server
A logical representation of a non-MCP service (like a REST or gRPC API) that ContextForge virtualizes to make it appear as a native MCP server to AI clients.
*   **Management**: Handled via server registries and configuration loaders [mcpgateway/schemas.py:8-15]().

Sources: [mcpgateway/common/models.py:6-14](), [mcpgateway/main.py:113](), [CHANGELOG.md:14-16](), [mcpgateway/schemas.py:8-15]()

---

## Transport & Connectivity

### Transports & Protocol Translation
ContextForge supports multiple transport mechanisms for MCP communication, bridging different protocols (SSE, Streamable HTTP, WebSocket, and STDIO).
*   **Implementation**: Managed via dedicated transport modules and middleware [mcpgateway/main.py:17]().

### SSE (Server-Sent Events)
The primary transport for stateful MCP sessions over HTTP, used to push JSON-RPC responses and keep-alive frames to clients.
*   **Implementation**: Handled in gateway request pipelines and streaming responses [mcpgateway/main.py:17]().

### Streamable HTTP
A transport mechanism allowing MCP communication over standard HTTP POST/GET/DELETE requests, supporting both stateful and stateless modes.
*   **Implementation**: Handled via streaming session managers and routing components [mcpgateway/main.py:14]().

### Natural Language to Code Mapping: Transport Flow
The following diagram maps high-level transport concepts to specific code entities and data flows.

**Diagram: Transport Protocol Translation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "A[DesktopClientClaude]"
        "B[RemoteMCPServer]"
    end

    subgraph "CodeEntitySpace"
        "C[StdIOEndpoint]"
        "D[ProtocolTranslationMiddleware]"
        "E[EventSourceResponse]"
        "F[StreamableHTTPSessionManager]"
    end

    "A" -->|"STDIO_JSON-RPC"| "C"
    "C" -->|"InternalDispatch"| "D"
    "D" -->|"SSEStream"| "E"
    "E" -->|"HTTPSSE"| "B"
    "F" -->|"Manages"| "E"
```
Sources: [mcpgateway/main.py:14-18](), [mcpgateway/schemas.py:8-15]()

---

## Infrastructure, State & Data Plane

### Data Plane
The operational runtime component responsible for evaluating runtime policies, proxying tool executions, and serving client requests. Recent architecture updates removed internal Rust sidecars in favor of unified Python-native transport and dispatch paths [CHANGELOG.md:7]().
*   **Code Pointer**: [CHANGELOG.md:7-25]()

### Session Registry
A component that tracks active sessions across transports, supporting multiple backends to allow horizontal scaling.
*   **Implementation**: Managed via session registry and pluggable cache backends [mcpgateway/main.py:91]().

Sources: [CHANGELOG.md:7-25](), [mcpgateway/main.py:91]()

---

## Authentication, Authorization & Identity

### UAID (User-Agent Identity)
A mechanism for cross-gateway authentication forwarding, allowing identity propagation across federated hops.
*   **Implementation**: Handled via auth context middleware and header propagation helpers [mcpgateway/main.py:106]().

### Token Exchange (RFC 8693)
A delegation and impersonation mechanism where a `token-exchange` gateway sends an RFC 8693 `actor_token` or user JWT during upstream calls.
*   **Implementation**: Configurable via `oauth_config.actor_token_source` with audit event logging carrying `purpose` and `mode` keys [CHANGELOG.md:14-20]().

### Visibility Scopes
Resource and tool isolation levels (`private`, `team`, `public`) controlling which principals can discover or execute specific gateway entities.
*   **Implementation**: Validated against user team memberships and role scopes [mcpgateway/schemas.py:124]().

Sources: [mcpgateway/main.py:106](), [CHANGELOG.md:14-20](), [mcpgateway/schemas.py:124]()

---

## Policy, Validation & Extensibility

### CEL Policies (Common Expression Language)
Expressions evaluated in sandboxed workers to validate tool descriptions, inputs, or security constraints (`tool_validation_policy`).
*   **Implementation**: Managed via `CelError`, `evaluate_expression`, and execution workers [mcpgateway/schemas.py:67]().

### Plugin Hooks & CPEX
The plugin architecture based on the external `cpex` package, providing pre- and post-processing hooks for tools, resources, prompts, and HTTP requests.
*   **Implementation**: `GatewayTenantPluginManagerFactory` manages tenant-scoped plugin managers, overrides, and Redis pub/sub invalidation [mcpgateway/plugins/gateway_plugin_manager.py:68-115](), [docs/docs/architecture/plugins.md:1-47]().

### System Component Architecture
This diagram bridges system-level concepts to their implementation files and classes.

**Diagram: Component to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CoreGatewayLogic"
        G[GatewayTenantPluginManagerFactory] --- G_FILE[mcpgateway/plugins/gateway_plugin_manager.py]
        S[CelRunner] --- S_FILE[mcpgateway/schemas.py]
        T[PluginManager] --- T_FILE[mcpgateway/plugins/__init__.py]
    end

    subgraph "SecurityLayer"
        A[AuthContext] --- A_FILE[mcpgateway/auth_context.py]
        TS[TokenScopingMiddleware] --- TS_FILE[mcpgateway/middleware/token_scoping.py]
        RBAC[PermissionChecker] --- RBAC_FILE[mcpgateway/middleware/rbac.py]
    end

    subgraph "DataLayer"
        D[SQLAlchemyModels] --- D_FILE[mcpgateway/db.py]
        P[PydanticSchemas] --- P_FILE[mcpgateway/schemas.py]
    end

    G -.-> T
    S -.-> P
    T -.-> D
    TS -.-> RBAC
    A -.-> D
```
Sources: [mcpgateway/plugins/gateway_plugin_manager.py:68-115](), [mcpgateway/schemas.py:67](), [mcpgateway/plugins/__init__.py:1-50](), [mcpgateway/auth_context.py:1-90](), [mcpgateway/middleware/token_scoping.py:1-130](), [mcpgateway/middleware/rbac.py:1-120](), [mcpgateway/db.py:1-50]()

---

## Summary of Specialized Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **A2A** | Agent-to-Agent protocol support for inter-agent communication and task routes. | [mcpgateway/main.py:98-100]() |
| **DCR** | Dynamic Client Registration for OAuth 2.0 clients and federated SSO. | [CHANGELOG.md:14]() |
| **CPEX** | ContextForge Plugin Framework external package providing middleware and hooks. | [mcpgateway/main.py:50]() |
| **UAID** | User-Agent Identity propagation across federated service hops. | [mcpgateway/main.py:76-90]() |
| **JTI** | JWT ID; a unique identifier used for token revocation and verification checks. | [mcpgateway/auth.py:38-75]() |
| **SSTI** | Server-Side Template Injection; mitigated via secure sandbox environments. | [mcpgateway/schemas.py:67]() |

Sources: [mcpgateway/main.py:98-100](), [CHANGELOG.md:14](), [mcpgateway/main.py:50](), [mcpgateway/main.py:76-90](), [mcpgateway/auth.py:38-75](), [mcpgateway/schemas.py:67]()