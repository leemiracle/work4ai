<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · extra page MCP Service Architecture · fetched 2026-11-19 -->

# MCP Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [superset/cli/mcp.py](superset/cli/mcp.py)
- [superset/mcp_service/ARCHITECTURE.md](superset/mcp_service/ARCHITECTURE.md)
- [superset/mcp_service/PRODUCTION.md](superset/mcp_service/PRODUCTION.md)
- [superset/mcp_service/SECURITY.md](superset/mcp_service/SECURITY.md)
- [superset/mcp_service/__init__.py](superset/mcp_service/__init__.py)
- [superset/mcp_service/__main__.py](superset/mcp_service/__main__.py)
- [superset/mcp_service/app.py](superset/mcp_service/app.py)
- [superset/mcp_service/auth.py](superset/mcp_service/auth.py)
- [superset/mcp_service/bin/superset-mcp.js](superset/mcp_service/bin/superset-mcp.js)
- [superset/mcp_service/chart/tool/list_charts.py](superset/mcp_service/chart/tool/list_charts.py)
- [superset/mcp_service/common/__init__.py](superset/mcp_service/common/__init__.py)
- [superset/mcp_service/common/schema_discovery.py](superset/mcp_service/common/schema_discovery.py)
- [superset/mcp_service/composite_token_verifier.py](superset/mcp_service/composite_token_verifier.py)
- [superset/mcp_service/constants.py](superset/mcp_service/constants.py)
- [superset/mcp_service/dashboard/schemas.py](superset/mcp_service/dashboard/schemas.py)
- [superset/mcp_service/dashboard/tool/get_dashboard_info.py](superset/mcp_service/dashboard/tool/get_dashboard_info.py)
- [superset/mcp_service/dashboard/tool/list_dashboards.py](superset/mcp_service/dashboard/tool/list_dashboards.py)
- [superset/mcp_service/dataset/schemas.py](superset/mcp_service/dataset/schemas.py)
- [superset/mcp_service/dataset/tool/get_dataset_info.py](superset/mcp_service/dataset/tool/get_dataset_info.py)
- [superset/mcp_service/dataset/tool/list_datasets.py](superset/mcp_service/dataset/tool/list_datasets.py)
- [superset/mcp_service/jwt_verifier.py](superset/mcp_service/jwt_verifier.py)
- [superset/mcp_service/mcp_config.py](superset/mcp_service/mcp_config.py)
- [superset/mcp_service/mcp_core.py](superset/mcp_service/mcp_core.py)
- [superset/mcp_service/middleware.py](superset/mcp_service/middleware.py)
- [superset/mcp_service/server.py](superset/mcp_service/server.py)
- [superset/mcp_service/system/tool/get_schema.py](superset/mcp_service/system/tool/get_schema.py)
- [superset/mcp_service/utils/token_utils.py](superset/mcp_service/utils/token_utils.py)
- [tests/unit_tests/mcp_service/chart/tool/test_list_charts.py](tests/unit_tests/mcp_service/chart/tool/test_list_charts.py)
- [tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py](tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py](tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py](tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py)
- [tests/unit_tests/mcp_service/system/tool/test_get_schema.py](tests/unit_tests/mcp_service/system/tool/test_get_schema.py)
- [tests/unit_tests/mcp_service/system/tool/test_mcp_core.py](tests/unit_tests/mcp_service/system/tool/test_mcp_core.py)
- [tests/unit_tests/mcp_service/test_auth_api_key.py](tests/unit_tests/mcp_service/test_auth_api_key.py)
- [tests/unit_tests/mcp_service/test_auth_rbac.py](tests/unit_tests/mcp_service/test_auth_rbac.py)
- [tests/unit_tests/mcp_service/test_auth_user_resolution.py](tests/unit_tests/mcp_service/test_auth_user_resolution.py)
- [tests/unit_tests/mcp_service/test_composite_token_verifier.py](tests/unit_tests/mcp_service/test_composite_token_verifier.py)
- [tests/unit_tests/mcp_service/test_jwt_verifier.py](tests/unit_tests/mcp_service/test_jwt_verifier.py)
- [tests/unit_tests/mcp_service/test_jwt_verifier_browser_hello.py](tests/unit_tests/mcp_service/test_jwt_verifier_browser_hello.py)
- [tests/unit_tests/mcp_service/test_mcp_config.py](tests/unit_tests/mcp_service/test_mcp_config.py)
- [tests/unit_tests/mcp_service/test_mcp_e2e_smoke.py](tests/unit_tests/mcp_service/test_mcp_e2e_smoke.py)
- [tests/unit_tests/mcp_service/test_mcp_multi_issuer_identity_binding.py](tests/unit_tests/mcp_service/test_mcp_multi_issuer_identity_binding.py)
- [tests/unit_tests/mcp_service/test_mcp_server.py](tests/unit_tests/mcp_service/test_mcp_server.py)
- [tests/unit_tests/mcp_service/test_middleware.py](tests/unit_tests/mcp_service/test_middleware.py)
- [tests/unit_tests/mcp_service/test_middleware_logging.py](tests/unit_tests/mcp_service/test_middleware_logging.py)
- [tests/unit_tests/mcp_service/test_tool_search_transform.py](tests/unit_tests/mcp_service/test_tool_search_transform.py)
- [tests/unit_tests/mcp_service/utils/test_sanitization_unicode_ordering.py](tests/unit_tests/mcp_service/utils/test_sanitization_unicode_ordering.py)
- [tests/unit_tests/mcp_service/utils/test_token_utils.py](tests/unit_tests/mcp_service/utils/test_token_utils.py)
- [tests/unit_tests/test_mcp_stdio_entrypoint.py](tests/unit_tests/test_mcp_stdio_entrypoint.py)

</details>



The Model Context Protocol (MCP) service in Apache Superset enables AI agents to interact programmatically with Superset's core entities, including dashboards, charts, datasets, and SQL Lab. Built on the `FastMCP` framework, the service integrates tightly with Superset's Flask backend, security manager (`security_manager`), and database abstraction layers.

## System Overview

The MCP service acts as a bridge between the natural language space of LLMs and the code entity space of Superset. It uses an application factory pattern to initialize a server that can execute either in a standalone process (`__main__.py`) or embedded within containerized deployments.

### High-Level Component Interaction

The diagram below illustrates how requests flow from an MCP client through the middleware and authentication pipelines down to Superset backend code entities.

**Figure 1: MCP Request Flow and Code Entities**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["MCPClient (e.g., Claude Desktop)"]
    end

    subgraph "MCP_Service_Layer"
        B["FastMCP (superset/mcp_service/app.py)"]
        C["MiddlewarePipeline (superset/mcp_service/middleware.py)"]
        D["AuthHandler (superset/mcp_service/auth.py)"]
    end

    subgraph "Code_Entity_Space"
        E["ToolFunctions (@mcp.tool decorators)"]
        F["SecurityManager (FAB validate_api_key)"]
        G["FlaskAppContext (_get_app_context_manager)"]
        H["DatabaseEngine (BaseEngineSpec)"]
    end

    A -- "JSON-RPC via stdio or Streamable-HTTP" --> B
    B --> C
    C -- "check_tool_permission()" --> D
    D -- "validate_api_key() / JWTVerifier" --> F
    C --> E
    E -- "push app context" --> G
    E -- "query execution" --> H
```
Sources: [superset/mcp_service/app.py:18-23](), [superset/mcp_service/server.py:35-48](), [superset/mcp_service/auth.py:18-45](), [superset/mcp_service/middleware.py:27-48]()

## FastMCP Server Architecture and Flask Singleton Pattern

The service leverages `FastMCP` from the `fastmcp` package to define tools and transport layers. 

### Application Factory and Initialization
The application uses the `create_mcp_app` factory function to construct and configure `FastMCP` instances `[superset/mcp_service/app.py:18-23]()`. Tool modules register their functions via the `@mcp.tool` decorator (`[superset/mcp_service/chart/tool/list_charts.py:67-76]()`), which are subsequently aggregated into the server instance. The lifecycle is coordinated with the Flask application context using a singleton pattern, ensuring that database sessions and security configurations initialized in Superset are shared across asynchronous tool executions.

Sources: [superset/mcp_service/app.py:18-23](), [superset/mcp_service/chart/tool/list_charts.py:67-76]()

## Middleware Pipeline

The MCP service executes an ordered middleware pipeline to handle cross-cutting concerns such as error handling, logging, response size limiting, visibility checks, and developer convenience helpers.

| Middleware | Role / Implementation Details | File Reference |
| :--- | :--- | :--- |
| `LoggingMiddleware` | Intercepts requests/responses, logging execution metrics and duration via Superset's `event_logger`. | [superset/mcp_service/middleware.py:41](), [superset/mcp_service/middleware.py:205-212]() |
| `GlobalErrorHandlerMiddleware` | Catches exceptions, sanitizes sensitive data (credentials, keys) using `_sanitize_error_for_logging`, and classifies user vs system errors. | [superset/mcp_service/middleware.py:44](), [superset/mcp_service/middleware.py:74-142]() |
| `ResponseSizeGuardMiddleware` | Enforces token limits (default `25,000` tokens) to prevent LLM context exhaustion, warning or blocking oversized responses. | [superset/mcp_service/middleware.py:43](), [tests/unit_tests/mcp_service/test_middleware.py:54-78]() |
| `StructuredContentStripperMiddleware` | Strips redundant nested keys from payloads to optimize token consumption. | [superset/mcp_service/server.py:47](), [superset/mcp_service/middleware.py:47]() |
| `RBACToolVisibilityMiddleware` | Filters registered tools dynamically using `is_tool_visible_to_current_user` to hide restricted tools. | [superset/mcp_service/middleware.py:46](), [superset/mcp_service/auth.py:260-262]() |
| `BrowserHelloMiddleware` | Serves an HTML configuration page (`_DEFAULT_HELLO_PAGE_CONFIG`) for browser-based inspection and client configuration snippets. | [superset/mcp_service/jwt_verifier.py:43-50](), [superset/mcp_service/jwt_verifier.py:166-176]() |

Sources: [superset/mcp_service/middleware.py:40-48](), [superset/mcp_service/server.py:35-48](), [superset/mcp_service/jwt_verifier.py:43-50](), [tests/unit_tests/mcp_service/test_middleware.py:54-78]()

## Authentication Mechanisms

Authentication is managed via `get_user_from_request` [superset/mcp_service/auth.py:203-205](), supporting multiple authorization channels:

1.  **JWT Tokens**: Processed by `DetailedJWTVerifier` and `DetailedBearerAuthBackend` [superset/mcp_service/jwt_verifier.py:18-45](). It validates claims, enforces scope restrictions (`_token_scope_allows`), and implements tiered logging (warnings for generic auth failures, debug for token claims).
2.  **API Keys**: Validated via Flask-AppBuilder's `SecurityManager.validate_api_key()` using configurable key prefixes (e.g., `sst_`) [superset/mcp_service/auth.py:35-40](). Keys inherit the underlying user's RBAC roles.
3.  **Development Mode**: Fallback configuration using `MCP_DEV_USERNAME` when authentication sources are omitted [superset/mcp_service/mcp_config.py:51-53]().

### User Context & RBAC Flow

```mermaid
graph TD
    subgraph "Authentication_Inputs"
        A["API Key (sst_...)"]
        B["JWT Access Token"]
        C["Dev Username (MCP_DEV_USERNAME)"]
    end

    subgraph "Auth_Subsystem"
        D["get_user_from_request() (superset/mcp_service/auth.py)"]
        E["DetailedJWTVerifier.load_access_token()"]
        F["SecurityManager.validate_api_key()"]
    end

    subgraph "Security_Context"
        G["load_user_with_relationships()"]
        H["MCPUser (User or GuestUser)"]
        I["Flask g.user & _mcp_user_id_var"]
    end

    A --> D
    B --> D
    C --> D
    D -- "Bearer Token" --> E
    D -- "API Key" --> F
    E --> G
    F --> G
    C --> G
    G --> H
    H --> I
```
Sources: [superset/mcp_service/auth.py:30-45](), [superset/mcp_service/auth.py:148-189](), [superset/mcp_service/jwt_verifier.py:18-45]()

## Configuration

The MCP service behavior is controlled through keys defined in `superset/mcp_service/mcp_config.py`:

*   `MCP_STATELESS_HTTP`: Boolean (default `True`). Determines whether HTTP sessions are ephemeral or tracked across requests via `Mcp-Session-Id` [superset/mcp_service/mcp_config.py:69-85]().
*   `MCP_RBAC_ENABLED`: Boolean (default `True`). Toggles whether tool access is verified against FAB permissions before execution [superset/mcp_service/mcp_config.py:87-89]().
*   `MCP_DISABLED_TOOLS`: Set of strings. Suppresses specific tool registration at startup to avoid namespace collisions [superset/mcp_service/mcp_config.py:91-102]().
*   `MCP_ERROR_HOOK`: Callable hook for external error reporting frameworks (e.g., Sentry) when system-class errors occur [superset/mcp_service/mcp_config.py:104-130]().

Sources: [superset/mcp_service/mcp_config.py:17-130]()

## Deployment Options

The MCP service supports both single-pod and distributed multi-pod topologies.

### Deployment Topologies

| Deployment Mode | Session & Event Management | Storage Architecture |
| :--- | :--- | :--- |
| **Single-Pod (Development)** | In-memory `EventStore` | Local process memory dictionaries |
| **Multi-Pod (Production)** | Redis-backed event store (`_create_redis_store`) | Redis clusters with `mcp_events_` key prefixes |

### Docker and Kubernetes Deployment
In production container environments (Docker Compose and Kubernetes Helm charts), the service runs via `uvicorn` using entrypoints defined in `superset/mcp_service/__main__.py`. For multi-pod Kubernetes setups, `MCP_STATELESS_HTTP = False` requires session-affinity routing configured at the ingress/mesh layer based on the `Mcp-Session-Id` header to ensure stateful continuity across transport reconnection events [superset/mcp_service/mcp_config.py:69-85]().

Sources: [superset/mcp_service/mcp_config.py:69-85](), [superset/mcp_service/server.py:21-51]()

---

