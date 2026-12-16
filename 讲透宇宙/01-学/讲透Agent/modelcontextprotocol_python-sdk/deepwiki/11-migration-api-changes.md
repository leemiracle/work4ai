<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 11 Migration & API Changes · fetched 2026-11-13 -->

# Migration & API Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/migration.md](docs/migration.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document covers breaking changes between major versions of the MCP Python SDK and provides migration guidance for upgrading existing code. Each section describes what changed, why it changed, and how to update your code.

For information about specific SDK features and their current APIs, see the relevant feature pages: [FastMCP / MCPServer Framework](#2), [Client Framework](#3), [Transport Layer](#4), [Protocol & Types System](#5), and [Low-Level Server API](#6).

## High-Level Migration Strategy

Version 2 of the MCP Python SDK is a major rework to support the [2026-07-28 MCP specification](https://modelcontextprotocol.io/specification/latest) and resolve architectural debt.

For a detailed step-by-step walkthrough of all breaking changes, see **[v1 to v2 Migration Guide](#11.1)**.
For a catalog of deprecated APIs and their modern alternatives, see **[Deprecated Patterns & Replacements](#11.2)**.

### Quick Migration Checklist
1. **Dependency Floors:** v2 raises minimum versions for `anyio` (>=4.9), `pydantic` (>=2.12), and `sse-starlette` (>=3.0.0). It adds `mcp-types` and `httpx2` as new requirements.
2. **Package Structure:** `mcp.types` has moved to the standalone `mcp-types` package.
3. **Renames:** `FastMCP` is now `MCPServer`. `McpError` is now `MCPError`.
4. **Snake Case:** All protocol fields have transitioned from `camelCase` to `snake_case` for Python attribute access.

**Sources:** [docs/migration.md:1-27](), [docs/migration.md:57-73](), [README.md:16-21]()

## Key Breaking Changes in v2.0

### Transport Layer Changes

#### streamable_http_client Configuration
The `streamablehttp_client` function has been removed in favor of `streamable_http_client`. Configuration now happens via a required `httpx.AsyncClient` instance rather than individual parameters.

**Migration:** Move `headers`, `timeout`, and `auth` to the `httpx.AsyncClient` constructor.

**Sources:** [docs/migration.md:465-498](), [docs/migration.md:500-519]()

```mermaid
graph TB
    subgraph "v1_API_Pattern" ["v1 API Pattern"]
        V1_FUNC["streamablehttp_client()"]
        V1_PARAMS["headers, timeout, sse_read_timeout, auth"]
        V1_RETURN["(read, write, get_session_id)"]
        
        V1_PARAMS --> V1_FUNC
        V1_FUNC --> V1_RETURN
    end
    
    subgraph "v2_API_Pattern" ["v2 API Pattern"]
        V2_HTTP["httpx2.AsyncClient"]
        V2_CONFIG["headers, timeout, auth"]
        V2_FUNC["streamable_http_client()"]
        V2_HTTP_PARAM["http_client param"]
        V2_RETURN["(read, write)"]
        V2_HOOKS["event_hooks for session_id"]
        
        V2_CONFIG --> V2_HTTP
        V2_HTTP --> V2_HTTP_PARAM
        V2_HTTP_PARAM --> V2_FUNC
        V2_FUNC --> V2_RETURN
        V2_HOOKS -.->|optional| V2_HTTP
    end
```

**Diagram: Transport Client API Migration Pattern**

**Sources:** [docs/migration.md:465-542]()

### Type System & Protocol Changes

#### Field Renaming (camelCase to snake_case)
All Pydantic model fields in `mcp_types` now use `snake_case` names for Python attribute access (e.g., `inputSchema` becomes `input_schema`). Serialization still uses `camelCase` via aliases for wire compatibility.

**Sources:** [docs/migration.md:134-170](), [src/mcp/server/lowlevel/server.py:48-48]()

#### Removed Type Aliases
Several aliases were removed to improve type safety:
- `Content` → `ContentBlock`
- `ResourceReference` → `ResourceTemplateReference`
- `Cursor` → `str`

**Sources:** [docs/migration.md:104-127]()

```mermaid
graph LR
    subgraph "v1_Validation_Pattern" ["v1 Validation Pattern"]
        V1_DATA["Raw Dict"]
        V1_ROOT["RootModel Instance"]
        V1_VAL["request.root"]
        V1_TYPE["Actual Request Type"]
        
        V1_DATA -->|".model_validate()"| V1_ROOT
        V1_ROOT -->|".root"| V1_VAL
        V1_VAL --> V1_TYPE
    end
    
    subgraph "v2_Validation_Pattern" ["v2 Validation Pattern"]
        V2_DATA["Raw Dict"]
        V2_ADAPT["TypeAdapter Instance"]
        V2_TYPE["Actual Request Type"]
        
        V2_DATA -->|"adapter.validate_python()"| V2_ADAPT
        V2_ADAPT --> V2_TYPE
    end
```

**Diagram: Union Type Validation Migration**

**Sources:** [docs/migration.md:322-374]()

### Server Architecture Changes

#### MCPServer (formerly FastMCP)
The high-level server now requires explicit `Context` injection for accessing server capabilities like logging or progress. The `get_context()` method has been removed.

**Sources:** [docs/migration.md:204-222](), [docs/migration.md:291-321]()

#### Low-Level Server Registration
The `Server` class has replaced decorator-based handlers (`@server.list_tools()`) with `on_*` constructor parameters. Handlers now receive a unified `(ctx, params)` signature.

**Sources:** [src/mcp/server/lowlevel/server.py:128-233](), [docs/migration.md:556-635]()

```mermaid
graph TB
    subgraph "v1_Handler_Registration" ["v1 Handler Registration"]
        V1_SERVER["Server('name')"]
        V1_DEC1["@server.list_tools()"]
        V1_FUNC1["def handle() -> list[Tool]"]
        
        V1_SERVER --> V1_DEC1
        V1_DEC1 --> V1_FUNC1
    end
    
    subgraph "v2_Handler_Registration" ["v2 Handler Registration"]
        V2_FUNC1["async def handle_list_tools(ctx, params) -> ListToolsResult"]
        V2_SERVER["Server('name', on_list_tools=handle_list_tools)"]
        
        V2_FUNC1 --> V2_SERVER
    end
```

**Diagram: Low-Level Server Handler Registration Migration**

**Sources:** [docs/migration.md:556-635]()

## Deprecated Patterns

### SEP-2577: Server-to-Client Capability Deprecation
The following methods are deprecated and will be removed in a future release as part of the transition to client-driven protocol patterns:
- `roots/list` (Server-initiated sampling)
- `sampling/createMessage`
- `logging/setLevel`

For recommended alternatives and rationale, see **[Deprecated Patterns & Replacements](#11.2)**.

**Sources:** [docs/migration.md:688-745](), [src/mcp/server/connection.py:46-46]()

---

