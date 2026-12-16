<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 6 Web Transport and HTTP API · fetched 2026-11-16 -->

# Web Transport and HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/__init__.py](reversecore_mcp/tools/__init__.py)
- [reversecore_mcp/tools/malware/__init__.py](reversecore_mcp/tools/malware/__init__.py)
- [reversecore_mcp/web/auth.py](reversecore_mcp/web/auth.py)
- [reversecore_mcp/web/endpoints.py](reversecore_mcp/web/endpoints.py)
- [reversecore_mcp/web/middleware.py](reversecore_mcp/web/middleware.py)
- [tests/unit/core/test_auth_endpoints.py](tests/unit/core/test_auth_endpoints.py)
- [tests/unit/core/test_server_main.py](tests/unit/core/test_server_main.py)

</details>



## Purpose and Scope

The web transport layer of `Reversecore_MCP` provides robust, production-grade HTTP/SSE endpoints, ASGI security middleware, authentication mechanisms, and secure file upload handling [reversecore_mcp/web/endpoints.py:1-15, reversecore_mcp/web/auth.py:12-20, reversecore_mcp/web/middleware.py:1-20](). Built on top of FastAPI, Starlette, and FastMCP, this subsystem enables both containerized deployments (exposing health checks, metrics, and MCP protocol transport) and local developer workflows.

As a parent page, this section introduces the high-level architecture of the web transport layer and links to detailed child pages for specific implementations:
- **HTTP Endpoints, Health Checks, and File Upload**: Detailed coverage of FastAPI routes (`/health`, `/health/details`, `/health/live`, `/health/ready`, `/metrics`, `/upload`) and transport modes (`stdio`, `http`, `sse`, `streamable-http`). For details, see [HTTP Endpoints, Health Checks, and File Upload](#6.1).
- **Authentication and Security Middleware**: Detailed coverage of `APIKeyAuthMiddleware`, `LoopbackOnlyMiddleware`, `SecurityHeadersMiddleware`, request limiters, and rate limiting. For details, see [Authentication and Security Middleware](#6.2).

Sources: `reversecore_mcp/web/endpoints.py:1-28`, `reversecore_mcp/web/auth.py:1-20`, `reversecore_mcp/web/middleware.py:1-20`

---

## Architectural Overview of Web Transport

When `Reversecore_MCP` is initialized in HTTP or SSE transport modes [tests/unit/core/test_server_main.py:47-56](), FastAPI applications are wrapped with ASGI middleware to enforce security headers, loopback constraints, and API key authentication before requests reach application route handlers or the FastMCP engine.

### Diagram: Request Processing and ASGI Middleware Pipeline

```mermaid
graph TD
    Client["ClientRequest"] --> SecurityHeaders["SecurityHeadersMiddleware\n(reversecore_mcp/web/middleware.py)"]
    SecurityHeaders --> LoopbackCheck["LoopbackOnlyMiddleware\n(reversecore_mcp/web/middleware.py)"]
    LoopbackCheck --> AuthMiddleware["APIKeyAuthMiddleware\n(reversecore_mcp/web/auth.py)"]
    AuthMiddleware --> FastAPIApp["FastAPI Router\n(reversecore_mcp/web/endpoints.py)"]
    FastAPIApp --> FastMCPCore["FastMCP Server & Tool Handlers"]
```
*Figure 1: ASGI Middleware execution order for incoming HTTP and SSE transport requests.*

Sources: `reversecore_mcp/web/auth.py:12-63`, `reversecore_mcp/web/middleware.py:17-99`, `reversecore_mcp/web/endpoints.py:27-28`

### Transport Selection and Secure Binding

The server runner inspects configuration parameters (`MCP_TRANSPORT` environment variable) to select between standard I/O (`stdio`), HTTP REST/SSE, and streamable HTTP transports [tests/unit/core/test_server_main.py:10-46](). To protect unauthenticated deployments, a safe bind address fallback mechanism automatically forces external bindings (`0.0.0.0`) to bind exclusively to loopback (`127.0.0.1`) if `MCP_API_KEY` is unset [tests/unit/core/test_auth_endpoints.py:94-145]().

### Diagram: Transport Mode Dispatch

```mermaid
graph TD
    MainEntry["server.main()\n(reversecore_mcp/server.py)"] --> CheckTransport{"MCP_TRANSPORT"}
    CheckTransport -->|stdio| StdioRun["mcp.run('stdio')"]
    CheckTransport -->|http/sse| CheckAPIKey{"MCP_API_KEY Configured?"}
    CheckAPIKey -->|No| ForceLoopback["Override Host to 127.0.0.1\n(LoopbackOnlyMiddleware)"]
    CheckAPIKey -->|Yes| BindExternal["Bind Configured Host/Port\n(Uvicorn)"]
    ForceLoopback --> StartUvicorn["uvicorn.run()"]
    BindExternal --> StartUvicorn
```
*Figure 2: Transport selection and automatic safe-binding logic.*

Sources: `tests/unit/core/test_server_main.py:10-98`, `tests/unit/core/test_auth_endpoints.py:94-145`

---

## 6.1 HTTP Endpoints, Health Checks, and File Upload

The FastAPI router defined in `reversecore_mcp/web/endpoints.py` provides crucial operational endpoints:
- **Liveness and Readiness Probes**: `/health`, `/health/live`, and `/health/ready` support container orchestration platforms (Kubernetes) by validating workspace accessibility and external dependencies like `radare2` [reversecore_mcp/web/endpoints.py:109-214]().
- **Detailed Health**: `/health/details` reports package version metadata, Python environment details, and binary tool availability (`radare2`, `java`, `graphviz`, `yara`, `binwalk`) [reversecore_mcp/web/endpoints.py:115-191]().
- **Metrics**: `/metrics` exports system performance indicators via `metrics_collector` [reversecore_mcp/web/endpoints.py:217-218]().
- **File Upload**: `/upload` handles artifact ingestion with robust magic-number validation and header inspection to reject disguised executable code [reversecore_mcp/web/endpoints.py:39-107]().

For deep technical details, endpoint specifications, and code implementations, see [HTTP Endpoints, Health Checks, and File Upload](#6.1).

Sources: `reversecore_mcp/web/endpoints.py:39-218`

---

## 6.2 Authentication and Security Middleware

Security is enforced at the ASGI boundary to protect all non-exempt routes:
- **API Key Authentication**: `APIKeyAuthMiddleware` validates incoming requests via the `X-API-Key` header or `Authorization: Bearer <token>` using constant-time comparison (`secrets.compare_digest`) [reversecore_mcp/web/auth.py:12-62]().
- **Loopback Enforcement**: `LoopbackOnlyMiddleware` restricts unauthenticated requests to loopback addresses (`127.0.0.1`, `::1`), preserving public access solely for health check endpoints [reversecore_mcp/web/middleware.py:53-98]().
- **Security Headers**: `SecurityHeadersMiddleware` injects standard hardening headers into all HTTP responses (such as `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options`, and `Content-Security-Policy`) [reversecore_mcp/web/middleware.py:17-50]().
- **Rate Limiting**: Integrated rate limiting via `slowapi` prevents denial-of-service attempts against compute-intensive reverse engineering tools.

For deep technical details, middleware execution flows, and unit test validations, see [Authentication and Security Middleware](#6.2).

Sources: `reversecore_mcp/web/auth.py:12-63`, `reversecore_mcp/web/middleware.py:17-99`, `tests/unit/core/test_auth_endpoints.py:14-93`

---

