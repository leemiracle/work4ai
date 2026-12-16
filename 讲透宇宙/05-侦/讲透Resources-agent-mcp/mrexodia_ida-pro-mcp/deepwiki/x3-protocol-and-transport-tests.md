<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · extra page Protocol and Transport Tests · fetched 2026-11-16 -->

# Protocol and Transport Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis_internals.py](src/ida_pro_mcp/ida_mcp/tests/test_api_analysis_internals.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_http.py](src/ida_pro_mcp/ida_mcp/tests/test_http.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_server.py](src/ida_pro_mcp/ida_mcp/tests/test_server.py)
- [src/ida_pro_mcp/ida_mcp/zeromcp/__init__.py](src/ida_pro_mcp/ida_mcp/zeromcp/__init__.py)
- [tests/_mcp_spec_support.py](tests/_mcp_spec_support.py)
- [tests/test_browser_transport_guards.py](tests/test_browser_transport_guards.py)
- [tests/test_mcp_spec_endpoints.py](tests/test_mcp_spec_endpoints.py)
- [tests/test_mcp_spec_envelope.py](tests/test_mcp_spec_envelope.py)
- [tests/test_mcp_spec_http_e2e.py](tests/test_mcp_spec_http_e2e.py)
- [tests/test_mcp_spec_schema_generation.py](tests/test_mcp_spec_schema_generation.py)
- [tests/test_mcp_spec_tools_list.py](tests/test_mcp_spec_tools_list.py)
- [tests/test_mcp_spec_truncation.py](tests/test_mcp_spec_truncation.py)
- [tests/test_no_protocol_stdout_prints.py](tests/test_no_protocol_stdout_prints.py)
- [tests/test_server_transport.py](tests/test_server_transport.py)

</details>



This wiki page covers section 5.7.2 of the documentation, detailing the test suites located under `tests/` and `src/ida_pro_mcp/ida_mcp/tests/` that validate Model Context Protocol (MCP) spec conformance, HTTP end-to-end integration, browser transport security guards, payload truncation invariants, instance discovery, and supervisor/proxy routing behavior.

---

## 1. MCP Specification Conformance and Wire Validation

The test suite enforces rigorous adherence to the JSON-RPC 2.0 and Model Context Protocol specifications. Using the `jsonschema` library with Draft 2020-12 validators, conformance tests verify that wire formats for `tools/list`, `tools/call`, initialization, and resource listing conform strictly to expected schemas [tests/_mcp_spec_support.py:28-170]().

The test suite validates output schema shapes, ensuring that primitive return types (e.g., `int`, `str`, `bool`) and union-of-TypedDict types correctly project root `type: "object"` definitions on the wire [tests/test_mcp_spec_schema_generation.py:90-196]().

```mermaid
title "MCP Specification Conformance Verification"
graph TD
    A["McpServer"] -->| "tools/list" | B["_mcp_spec_support.py:call_rpc"]
    B --> C["tools/test_mcp_spec_tools_list.py"]
    C --> D["Draft202012Validator"]
    D -->| "TOOL_SCHEMA" | E["JSON Schema Validation"]
    D -->| "TOOLS_LIST_RESULT_SCHEMA" | E
    D -->| "CALL_TOOL_RESULT_SCHEMA" | E
```
Sources: `tests/_mcp_spec_support.py:28-170()`, `tests/test_mcp_spec_tools_list.py:115-178()`, `tests/test_mcp_spec_schema_generation.py:90-196()`

---

## 2. HTTP End-to-End and Session Management

End-to-end tests instantiate real HTTP servers on local ports via `McpHttpTestServer` [tests/_mcp_spec_support.py:191-207]() to test streamable HTTP semantics, initialize handshakes, ping loops, and session tracking.

When an MCP client connects over HTTP, the server issues an `Mcp-Session-Id` header during the `initialize` handshake [src/ida_pro_mcp/ida_mcp/tests/test_server.py:79-108](). HTTP session registries enforce maximum capacity constraints and expire stale sessions based on time-to-live (`http_session_ttl_sec`) [tests/test_mcp_spec_http_e2e.py:119-135]().

```mermaid
title "HTTP Transport and Session Architecture"
classDiagram
    class McpHttpTestServer {
        +McpServer server
        +int port
        +str base_url
        +__enter__()
        +__exit__()
        +post_jsonrpc()
    }
    class McpServer {
        +dict _http_sessions
        +int http_session_max_count
        +float http_session_ttl_sec
        +serve(host, port)
        +has_http_session(session_id)
        +register_http_session(session_id)
    }
    class McpHttpRequestHandler {
        +_check_api_request()
        +handle_post()
    }
    McpHttpTestServer --> McpServer : "wraps"
    McpServer --> McpHttpRequestHandler : "dispatches"
```
Sources: `tests/_mcp_spec_support.py:191-207()`, `tests/test_mcp_spec_http_e2e.py:87-135()`, `src/ida_pro_mcp/ida_mcp/tests/test_server.py:79-108()`

---

## 3. Transport Security and Browser Guards

To prevent DNS rebinding attacks and unauthorized cross-origin browser requests (e.g., rogue web pages interacting with local IDA Pro instances), the transport layer implements strict Host header verification and CORS origin validation [tests/test_browser_transport_guards.py:1-224]().

The helper `_host_header_allowed_for_bind()` rejects non-loopback domains when bound to loopback addresses [tests/test_browser_transport_guards.py:67-78](). Additionally, `_check_api_request()` intercepts incoming HTTP requests in `McpHttpRequestHandler`, returning HTTP 403 on invalid hosts or origins [tests/test_browser_transport_guards.py:89-146]().

```mermaid
title "Browser Transport Guard Verification Flow"
graph TD
    A["Incoming HTTP Request"] --> B["McpHttpRequestHandler._check_api_request"]
    B --> C{"Host Header Valid?"}
    C -- "No" --> D["HTTP 403 Invalid Host"]
    C -- "Yes" --> E{"Origin Policy Check"}
    E -- "Cross-Origin / Invalid" --> F["HTTP 403 Invalid Origin"]
    E -- "Allowed / None" --> G["Proceed to JSON-RPC Dispatch"]
```
Sources: `tests/test_browser_transport_guards.py:1-225()`

---

## 4. Output Truncation Middleware Invariants

When tool responses exceed character thresholds, truncation middleware intercepts the payload [tests/test_mcp_spec_truncation.py:40-51](). Tests guarantee that:
1. Truncated `structuredContent` continues to validate successfully against the tool's original `outputSchema` [tests/test_mcp_spec_truncation.py:75-78]().
2. Truncation metadata (such as `output_truncated` flags and `download_url`) is placed strictly under `_meta`, preventing leakage into `structuredContent` [tests/test_mcp_spec_truncation.py:72-74]().
3. Download URLs correctly respect proxy prefix forwarding headers (`X-Forwarded-Prefix`, `Forwarded`) [tests/test_mcp_spec_truncation.py:136-186]().

Sources: `tests/test_mcp_spec_truncation.py:1-299()`

---

## 5. Proxy Transport and Error Propagation

Proxy routing tests under `tests/test_server_transport.py` verify that client requests directed through the top-level stdio proxy (`server.py`) correctly forward session IDs, extension query parameters (`?ext=dbg`), and external base headers (`X-IDA-MCP-External-Base`) [tests/test_server_transport.py:70-94]().

Furthermore, `dispatch_proxy()` ensures that post-send errors (such as read timeouts, connection refusions, and `HTTP 503 Service Unavailable` responses) are captured, wrapped in JSON-RPC error envelopes, and explicitly *not* retried automatically to prevent cascading failures [tests/test_server_transport.py:114-150]().

Sources: `tests/test_server_transport.py:1-153()`, `src/ida_pro_mcp/ida_mcp/tests/test_server.py:79-181()`

---

## 6. Decorator and Extension Gating Tests

The decorator test suite evaluates real runtime registries (`MCP_SERVER`, `MCP_UNSAFE`, and `MCP_EXTENSIONS`) populated at import time [src/ida_pro_mcp/ida_mcp/tests/test_http.py:1-104](). 
- Verifies that unsafe operations (like `py_eval`, `py_exec_file`, and debugger sub-tools) are correctly registered in `MCP_UNSAFE` and are distinct from safe core analysis routines [src/ida_pro_mcp/ida_mcp/tests/test_http.py:22-38]().
- Ensures extension groups (such as `dbg`) remain hidden from `tools/list` unless explicitly requested via query parameters [src/ida_pro_mcp/ida_mcp/tests/test_http.py:61-86]().

Sources: `src/ida_pro_mcp/ida_mcp/tests/test_http.py:1-105()`

---

