<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 7 Client Integration and Examples · fetched 2026-11-16 -->

# Client Integration and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_CN.md](docs/README_CN.md)
- [examples/dump_demo.py](examples/dump_demo.py)
- [src/communication/MCPHttpServer.cpp](src/communication/MCPHttpServer.cpp)

</details>



This page provides a technical guide for external clients—such as AI agents, IDEs, and Python scripts—to integrate with the x64dbg-mcp server. It details the communication protocols, message formats, and provides concrete implementation examples.

## Communication Flow

The x64dbg-mcp server primarily uses a hybrid **HTTP + SSE (Server-Sent Events)** transport mechanism to facilitate both request-response cycles and real-time debugger notifications.

### Connection Lifecycle

1.  **Handshake**: The client initiates a connection to the configured address (default `127.0.0.1:3000`) [docs/README_CN.md:205-206]().
2.  **SSE Subscription**: To receive asynchronous events (like breakpoints or exceptions), the client opens a GET request to `/sse` [src/communication/MCPHttpServer.cpp:263-267]().
3.  **JSON-RPC Requests**: The client sends debugger commands via POST requests to `/rpc` (or `/message` depending on the client implementation) [src/communication/MCPHttpServer.cpp:254-258]().
4.  **Keep-Alive**: The server sends periodic ping comments over the SSE stream to prevent socket timeouts [src/communication/MCPHttpServer.cpp:320-325]().

### Protocol Stack Diagram
The following diagram illustrates how a Python client interacts with the internal C++ components of the plugin.

**Client-to-Server Data Flow**
```mermaid
sequenceDiagram
    participant C as Python/AI Client
    participant S as MCPHttpServer
    participant D as MethodDispatcher
    participant H as Handler (e.g., DebugHandler)
    participant B as Business Logic (e.g., DebugController)

    Note over C, S: HTTP POST /rpc
    C->>S: JSON-RPC 2.0 Request
    S->>D: Dispatch(json_request)
    D->>H: Invoke Method (params)
    H->>B: Execute SDK Call
    B-->>H: Return Data
    H-->>D: Serialize Response
    D-->>S: JSON Result
    S-->>C: HTTP 200 OK (JSON)

    Note over C, S: SSE GET /sse
    C->>S: Establish Stream
    S-->>C: event: message\ndata: { "method": "notifications/initialized" }
```
**Sources:** [src/communication/MCPHttpServer.cpp:245-260](), [src/core/MethodDispatcher.cpp:45-60](), [docs/README_CN.md:236-280]()

---

## JSON-RPC 2.0 Format

All interactions follow the JSON-RPC 2.0 specification.

### Request Format
Requests must include `jsonrpc`, `method`, `params`, and a unique `id`.
```json
{
  "jsonrpc": "2.0",
  "method": "memory.read",
  "params": {
    "address": "0x401000",
    "size": 16,
    "encoding": "hex"
  },
  "id": 1
}
```

### Response Format
Successful responses return a `result` object, while failures return an `error` object with a code and message.
```json
{
  "jsonrpc": "2.0",
  "result": {
    "data": "48895C240848896C2410",
    "address": "0x401000",
    "size": 16
  },
  "id": 1
}
```
**Sources:** [src/core/JSONRPCParser.cpp:15-30](), [docs/README_CN.md:246-251]()

---

## Python Integration Examples

The repository provides reference implementations in Python to demonstrate complex workflows like automated unpacking and state analysis.

### Automated Unpacking (dump_demo.py)
The `X64DBGDumpClient` class in `examples/dump_demo.py` demonstrates how to orchestrate multiple MCP tools to perform binary de-obfuscation.

| Function | MCP Tool Called | Description |
| :--- | :--- | :--- |
| `analyze_module` | `dump.analyze_module` | Checks for packers and calculates entropy [examples/dump_demo.py:159-183](). |
| `detect_oep` | `dump.detect_oep` | Uses heuristics to find the Original Entry Point [examples/dump_demo.py:185-206](). |
| `auto_unpack` | `dump.auto_unpack` | Executes an iterative loop to reach OEP and dump the module [examples/dump_demo.py:125-157](). |

### Code Entity Mapping
This diagram maps the Python helper methods to the underlying C++ Handlers and Business Logic managers.

**Dump Pipeline Mapping**
```mermaid
graph LR
    subgraph "Python Client (examples/dump_demo.py)"
        PY_AU["auto_unpack()"]
        PY_DM["dump_module()"]
    end

    subgraph "C++ Handler Layer (handlers/)"
        H_DUMP["DumpHandler"]
    end

    subgraph "C++ Business Layer (business/)"
        B_DUMP["DumpManager"]
        B_PE["PEAnalyzer"]
    end

    PY_AU -- "RPC: dump.auto_unpack" --> H_DUMP
    PY_DM -- "RPC: dump.module" --> H_DUMP
    H_DUMP -- "calls" --> B_DUMP
    B_DUMP -- "uses" --> B_PE
```
**Sources:** [examples/dump_demo.py:11-157](), [src/handlers/DumpHandler.cpp:10-50](), [src/business/DumpManager.cpp:20-100]()

---

## AI Agent Integration (Claude / VSCode)

The MCP server is designed to be consumed by LLMs to provide "agentic" debugging capabilities.

### Claude Desktop Integration
To use x64dbg-mcp with Claude, add the following to your `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "x64dbg": {
      "url": "http://127.0.0.1:3000/sse",
      "transport": "sse"
    }
  }
}
```
**Sources:** [docs/README_CN.md:282-295]()

### Integration Workflow
1.  **Initialization**: The agent calls `initialize` to negotiate capabilities [docs/README_CN.md:274]().
2.  **Tool Discovery**: The agent calls `tools/list` to see the 69 available debugger functions [docs/README_CN.md:12]().
3.  **Context Injection**: The agent uses `prompts/get` (e.g., `crash_analysis`) to receive a pre-defined set of instructions and initial commands for the specific debugging task [docs/README_CN.md:14, 36-41]().

## Integration Tips

1.  **Address Parsing**: The server is flexible with address formats. You can send addresses as hex strings (`"0x401000"`), decimal strings (`"4198400"`), or even module-relative offsets if supported by the specific tool [src/utils/StringUtils.h:150-180]().
2.  **Encoding**: For large memory reads, use `base64` encoding in the `params` to reduce JSON overhead and avoid UTF-8 character escaping issues [src/handlers/MemoryHandler.cpp:45-60]().
3.  **Timeout Management**: Long-running operations like `dump.auto_unpack` may exceed standard HTTP timeouts. Ensure your client handles long-lived connections or check the `config.json` `timeout` settings [docs/README_CN.md:209-230]().
4.  **Permission Gating**: If a request returns an error code related to permissions, check the `permissions` block in `config.json`. Operations like `memory.write` or `script.execute` are often disabled by default for security [docs/README_CN.md:218-223]().

**Sources:** [src/communication/MCPHttpServer.cpp:100-140](), [src/core/PermissionChecker.cpp:20-45](), [examples/dump_demo.py:29-35]()

---

