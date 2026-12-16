<!-- source: DeepWiki mcp.deepwiki.com · repo flankerhqd/jebmcp · page 3 FastMCP Server · fetched 2026-11-16 -->

# FastMCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



The FastMCP Server is the client-facing component of jebmcp that translates the MCP (Model Context Protocol) stdio-based protocol into HTTP-based JSON-RPC requests to the JEB Pro plugin. It enables AI-powered tools like RooCode, Cline, and Cursor to interact with JEB Pro's decompilation and analysis capabilities through a standardized interface.

This page covers the FastMCP server's architecture, protocol translation mechanism, and execution model. For information about the JEB plugin that receives these requests, see [JEB Pro Plugin (MCP.py)](#2). For detailed instructions on running the server, see [Running the Server](#3.3). For API method documentation, see [API Reference](#4).

---

## Purpose and Role

The FastMCP server serves as a **protocol bridge** between two incompatible communication models:

| Client Side (MCP) | Server Side (JSON-RPC) |
|-------------------|------------------------|
| stdio transport | HTTP transport |
| MCP protocol | JSON-RPC 2.0 protocol |
| Modern Python 3.11+ | Jython 2.7 (JEB plugin) |
| AI assistants (RooCode, Cline, Cursor) | JEB Pro application |

The server is stateless and can be started/stopped independently of the JEB plugin. Each tool invocation results in a fresh HTTP connection to `localhost:16161/mcp`.

Sources: [README.md:1-132](), [jeb-mcp/src/jeb_mcp/server.py:1-92]()

---

## Core Components

### FastMCP Instance

The server creates a single `FastMCP` instance that manages the MCP protocol implementation:

```python
mcp = FastMCP("github.com/flankerhqd/jeb-pro-mcp", log_level="ERROR")
```

**Configuration parameters:**
- **Name**: `"github.com/flankerhqd/jeb-pro-mcp"` - Server identifier visible to clients
- **log_level**: `"ERROR"` - Required for Cline compatibility (see [jeb-mcp/src/jeb_mcp/server.py:9-10]())

The `FastMCP` instance automatically handles:
- stdio transport setup
- MCP protocol message parsing
- Tool discovery and registration
- Request routing to decorated functions

Sources: [jeb-mcp/src/jeb_mcp/server.py:7-10]()

### Tool Registration

All API methods are registered as MCP tools using the `@mcp.tool()` decorator. The server implements two types of tools:

1. **Native tool**: `check_connection()` - Defined directly in [jeb-mcp/src/jeb_mcp/server.py:57-68]()
2. **Generated tools**: 16 tools dynamically loaded from `server_generated.py`

The native `check_connection()` tool provides user-friendly diagnostic messages:

```python
@mcp.tool()
def check_connection() -> str:
    """Check if the JEB plugin is running"""
    try:
        metadata = make_jsonrpc_request("ping")
        return "Successfully connected to JEB Pro"
    except Exception:
        # Returns platform-specific keyboard shortcut hint
        return f"Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP ({shortcut}) to start the server?"
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-68]()

### Dynamic Code Loading

The server dynamically loads tool definitions from `server_generated.py` at startup using Python's `exec()` function:

```python
SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
GENERATED_PY = os.path.join(SCRIPT_DIR, "server_generated.py")

def generate():
    with open(GENERATED_PY, "r", encoding="utf8") as f:
        code = f.read()
        exec(compile(code, GENERATED_PY, "exec"))

generate()  # Called at module level
```

This approach allows the generated tools to access:
- The `mcp` instance for `@mcp.tool()` decoration
- The `make_jsonrpc_request()` function for JSON-RPC calls
- Type annotations from [jeb-mcp/src/jeb_mcp/server_generated.py:3-5]()

**Why exec()**: The generated file contains tool definitions that need access to module-level variables (`mcp`, `make_jsonrpc_request`). Using `exec()` in the module's global namespace makes this possible without explicit imports.

Sources: [jeb-mcp/src/jeb_mcp/server.py:71-82]()

### JSON-RPC Client Bridge

The `make_jsonrpc_request()` function translates MCP tool calls into JSON-RPC 2.0 requests:

```python
def make_jsonrpc_request(method: str, *params):
    """Make a JSON-RPC request to the JEB plugin"""
    global jsonrpc_request_id
    conn = http.client.HTTPConnection("localhost", 16161)
    request = {
        "jsonrpc": "2.0",
        "method": method,
        "params": list(params),
        "id": jsonrpc_request_id,
    }
```

**Key characteristics:**
- Creates a fresh HTTP connection for each request (no connection pooling)
- Increments `jsonrpc_request_id` for request tracking
- POST requests to `/mcp` endpoint
- Returns `"success"` for `None` results (LLM compatibility - see [jeb-mcp/src/jeb_mcp/server.py:47-49]())
- Formats errors with code, message, and optional data fields

For detailed documentation of error handling and response formatting, see [JSON-RPC Client](#3.2).

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph "Client Process"
        CLIENT["AI Assistant<br/>(RooCode/Cline/Cursor)"]
    end
    
    subgraph "server.py Process"
        FASTMCP["FastMCP Instance<br/>log_level='ERROR'"]
        CHECK["check_connection()<br/>@mcp.tool"]
        GENERATED["server_generated.py<br/>16 @mcp.tool functions"]
        JSONRPC["make_jsonrpc_request()<br/>HTTP client"]
        
        FASTMCP -->|"manages"| CHECK
        FASTMCP -->|"manages"| GENERATED
        CHECK -->|"calls"| JSONRPC
        GENERATED -->|"calls"| JSONRPC
    end
    
    subgraph "JEB Pro Process"
        PLUGIN["MCP.py Plugin<br/>JSON-RPC Server<br/>127.0.0.1:16161"]
    end
    
    CLIENT <-->|"stdio<br/>MCP protocol"| FASTMCP
    JSONRPC -->|"HTTP POST /mcp<br/>JSON-RPC 2.0"| PLUGIN
    PLUGIN -->|"JSON response"| JSONRPC
    
    EXEC["exec(server_generated.py)<br/>at module load"]
    EXEC -.->|"defines"| GENERATED
```

**Component descriptions:**

| Component | Type | Purpose |
|-----------|------|---------|
| `FastMCP` | Library instance | Manages MCP protocol, tool registration, stdio transport |
| `check_connection()` | Native tool | Verifies JEB plugin availability with helpful error messages |
| `server_generated.py` | Generated code | Defines 16 API tools with type annotations and documentation |
| `make_jsonrpc_request()` | Bridge function | Translates tool calls to JSON-RPC requests |
| `exec()` | Dynamic loader | Loads generated tools into module namespace at startup |

Sources: [jeb-mcp/src/jeb_mcp/server.py:1-92](), [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

---

## Request Flow

**Typical request flow for a tool invocation:**

```mermaid
sequenceDiagram
    participant Client as "AI Assistant"
    participant FastMCP as "FastMCP Instance"
    participant Tool as "Tool Function<br/>(server_generated.py)"
    participant JSONRPC as "make_jsonrpc_request()"
    participant HTTP as "HTTPConnection<br/>localhost:16161"
    participant Plugin as "MCP.py Plugin"
    
    Client->>FastMCP: "MCP request via stdin<br/>get_method_decompiled_code(...)"
    activate FastMCP
    
    FastMCP->>FastMCP: "Parse MCP message"
    FastMCP->>Tool: "Route to @mcp.tool function"
    activate Tool
    
    Tool->>JSONRPC: "make_jsonrpc_request('get_method_decompiled_code', filepath, sig)"
    activate JSONRPC
    
    JSONRPC->>JSONRPC: "Increment request ID"
    JSONRPC->>HTTP: "Create HTTPConnection"
    activate HTTP
    
    JSONRPC->>HTTP: "POST /mcp<br/>{jsonrpc: '2.0', method: ..., params: ..., id: N}"
    HTTP->>Plugin: "HTTP request"
    activate Plugin
    
    Plugin->>Plugin: "Process request"
    Plugin-->>HTTP: "JSON response<br/>{result: '...decompiled code...'}"
    deactivate Plugin
    
    HTTP-->>JSONRPC: "HTTP response"
    deactivate HTTP
    
    JSONRPC->>JSONRPC: "Parse JSON<br/>Check for errors"
    JSONRPC-->>Tool: "Return result string"
    deactivate JSONRPC
    
    Tool-->>FastMCP: "Return result"
    deactivate Tool
    
    FastMCP->>FastMCP: "Format MCP response"
    FastMCP-->>Client: "MCP response via stdout"
    deactivate FastMCP
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

---

## Server Entry Point

The server provides a standard Python entry point:

```python
def main():
    argparse.ArgumentParser(description="JEB Pro MCP Server")
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
```

**Execution characteristics:**
- **Transport**: `"stdio"` - Reads MCP requests from stdin, writes responses to stdout
- **Blocking**: `mcp.run()` blocks indefinitely until stdin is closed
- **No CLI arguments**: The `ArgumentParser` is created but not used (likely for future extensions)
- **Process model**: One server process per client connection

**Launch mechanism** (configured in client configs):
```bash
uv --directory jeb-mcp/src/jeb_mcp run server.py
```

The `uv` package manager:
1. Resolves dependencies from `pyproject.toml`
2. Creates/activates virtual environment
3. Executes `server.py` in the correct directory context

Sources: [jeb-mcp/src/jeb_mcp/server.py:85-91](), [README.md:56-106]()

---

## Key Features

### LLM-Friendly Response Handling

The server converts `None` results to `"success"` strings to improve LLM comprehension:

```python
result = data["result"]
# NOTE: LLMs do not respond well to empty responses
if result is None:
    result = "success"
return result
```

This ensures that write operations (like `rename_class_name`) return meaningful text instead of null values.

Sources: [jeb-mcp/src/jeb_mcp/server.py:46-50]()

### Enhanced Error Messages

Error responses from the JEB plugin are reformatted for clarity:

```python
if "error" in data:
    error = data["error"]
    code = error["code"]
    message = error["message"]
    pretty = f"JSON-RPC error {code}: {message}"
    if "data" in error:
        pretty += "\n" + error["data"]
    raise Exception(pretty)
```

This provides a single, formatted exception message that includes the error code, message, and optional stack trace or additional context.

Sources: [jeb-mcp/src/jeb_mcp/server.py:37-44]()

### Platform-Specific Help Messages

The `check_connection()` tool detects the operating system to provide accurate keyboard shortcuts:

```python
if sys.platform == "darwin":
    shortcut = "Ctrl+Option+M"
else:
    shortcut = "Ctrl+Alt+M"
return f"Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP ({shortcut}) to start the server?"
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:64-68]()

---

## Tool Categories

The server exposes 17 tools across 7 categories:

| Category | Tool Count | Example Methods |
|----------|-----------|----------------|
| Connectivity | 2 | `ping`, `check_connection` |
| Manifest | 1 | `get_manifest` |
| Activities | 3 | `get_all_exported_activities`, `get_exported_activities_count` |
| Decompilation | 2 | `get_class_decompiled_code`, `get_method_decompiled_code` |
| Analysis | 4 | `get_method_callers`, `get_method_overrides`, `get_superclass` |
| Introspection | 2 | `get_class_methods`, `get_class_fields` |
| Refactoring | 3 | `rename_class_name`, `rename_method_name`, `rename_class_field` |

For complete API documentation, see [API Reference](#4).

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

---

## Stateless Design

The FastMCP server maintains **no persistent state**:

- No cached APK data (caching is handled by the JEB plugin)
- No connection pooling (new HTTP connection per request)
- No session management
- Request ID counter is the only mutable state

This design allows:
- Multiple server instances to connect to the same JEB plugin
- Server restarts without affecting JEB plugin state
- Simple error recovery (just restart the server)

The JEB plugin (see [APK Artifact Management](#2.3)) handles all stateful operations including the 10-APK cache.

Sources: [jeb-mcp/src/jeb_mcp/server.py:12-54]()

---

## Generated Tool Example

Each tool in `server_generated.py` follows a consistent pattern:

```python
@mcp.tool()
def get_method_decompiled_code(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "the method_signature needs to be..."],
) -> str:
    """Get the decompiled code of the given method in the APK file..."""
    return make_jsonrpc_request(
        "get_method_decompiled_code", filepath, method_signature
    )
```

**Pattern components:**
1. `@mcp.tool()` decorator for registration
2. Type-annotated parameters with documentation strings
3. Docstring describing functionality
4. Single-line implementation calling `make_jsonrpc_request()`
5. Method name matches between MCP tool and JSON-RPC call

This pattern enables automatic tool discovery by the FastMCP library and provides rich metadata for AI assistants.

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

---

## Related Components

For more information about the FastMCP server ecosystem:

- **Server Architecture Details**: See [Server Architecture](#3.1)
- **JSON-RPC Implementation**: See [JSON-RPC Client](#3.2)
- **Execution and Troubleshooting**: See [Running the Server](#3.3)
- **JEB Plugin Backend**: See [JEB Pro Plugin (MCP.py)](#2)
- **Client Configuration**: See [Client Configuration](#5)
- **API Methods**: See [API Reference](#4)

---

