<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 4 Python MCP Server · fetched 2026-11-16 -->

# Python MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)
- [MCP_Server/requirements.txt](MCP_Server/requirements.txt)
- [README.md](README.md)

</details>



This page documents `MCP_Server/mcp_cheatengine.py` — the Python process that sits between an AI agent and the Cheat Engine Lua bridge. It receives tool calls from the AI agent over stdio (MCP protocol), translates them into JSON-RPC messages, and forwards them to the Lua bridge over a Windows named pipe.

For the Lua side of the named pipe, see [Cheat Engine Lua Bridge](#5). For setup and configuration of the MCP client, see [Setup and Configuration](#3).

---

## Role in the Architecture

`mcp_cheatengine.py` is the middle layer in a three-hop pipeline:

**Diagram: mcp_cheatengine.py in Context**

```mermaid
flowchart LR
    AI["AI Agent\n(Claude / Cursor / Copilot)"]
    PY["mcp_cheatengine.py\n(FastMCP + CEBridgeClient)"]
    PIPE["Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"]
    LUA["ce_mcp_bridge.lua\n(PipeWorker + CE Main Thread)"]

    AI <-->|"JSON-RPC over stdio\n(MCP Protocol)"| PY
    PY <-->|"Length-prefixed JSON-RPC\n(pywin32)"| PIPE
    PIPE <-->|"Blocking I/O"| LUA
```

The file has three distinct responsibilities:
1. **Startup patches** — fix Windows stdio and stdout before anything else runs.
2. **Pipe client** — the `CEBridgeClient` class manages the named pipe connection.
3. **MCP server** — a `FastMCP` instance with 43 registered `@mcp.tool()` handlers.

Sources: [MCP_Server/mcp_cheatengine.py:1-140]()

---

## Startup Sequence and Windows Patches

The file's top section runs several patches before importing `FastMCP`. The order is significant — patches must be applied before the SDK is imported.

**Diagram: Startup Execution Order in mcp_cheatengine.py**

```mermaid
flowchart TD
    A["Module load begins"]
    B["Windows line-ending patch\nmsvcrt.setmode on stdin/stdout\nDefine _patched_stdio_server\nPatch mcp.server.stdio.stdio_server"]
    C["Stdout protection\n_mcp_stdout = sys.stdout\nsys.stdout = sys.stderr"]
    D["Import json, struct, time, traceback\nImport win32file, win32pipe, pywintypes\nImport FastMCP"]
    E["Patch fastmcp_server.stdio_server\n(second reference)"]
    F["Restore sys.stdout = _mcp_stdout"]
    G["Define debug_log, format_result\nDefine PIPE_NAME, MCP_SERVER_NAME\nInstantiate CEBridgeClient\nInstantiate FastMCP\nRegister 43 @mcp.tool() handlers"]
    H["__main__: mcp.run()"]

    A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [MCP_Server/mcp_cheatengine.py:1-238]()

### Windows Line-Ending Fix

MCP communicates with the AI agent over stdio using newline-delimited JSON. On Windows, Python's default `TextIOWrapper` translates `\n` to `\r\n` on output, which causes the MCP SDK to emit `"invalid trailing data at the end of stream"` errors.

The fix is applied in [MCP_Server/mcp_cheatengine.py:12-75]():

1. `msvcrt.setmode` sets `stdin` and `stdout` to binary mode.
2. `_patched_stdio_server` is defined as an `@asynccontextmanager` that wraps `sys.stdin.buffer` and `sys.stdout.buffer` with `TextIOWrapper(encoding="utf-8", newline='\n')`.
3. `mcp_stdio.stdio_server` is replaced with `_patched_stdio_server`.
4. After `FastMCP` is imported, `fastmcp_server.stdio_server` is also patched, because the FastMCP module captures the reference to `stdio_server` at import time.

Both references must be patched because `FastMCP` caches the import separately from `mcp.server.stdio`.

### Stdout Protection

Any `print()` output on `sys.stdout` corrupts the MCP JSON-RPC stream. To prevent this:

- `_mcp_stdout` saves the real stdout before any imports run [MCP_Server/mcp_cheatengine.py:83-86]().
- `sys.stdout` is redirected to `sys.stderr` so stray prints from imported libraries go to logs.
- After imports complete, `sys.stdout` is restored to `_mcp_stdout` for use by the MCP SDK [MCP_Server/mcp_cheatengine.py:112]().

The `debug_log` helper always writes to `sys.stderr`, never to stdout, so it is safe to call at any point [MCP_Server/mcp_cheatengine.py:115-116]().

---

## Configuration Constants

| Constant | Value | Purpose |
|---|---|---|
| `PIPE_NAME` | `\\.\pipe\CE_MCP_Bridge_v99` | Named pipe endpoint, must match Lua bridge |
| `MCP_SERVER_NAME` | `"cheatengine"` | Name passed to `FastMCP()` constructor |

Sources: [MCP_Server/mcp_cheatengine.py:128-134]()

---

## CEBridgeClient

`CEBridgeClient` manages the named pipe connection to the Lua bridge. A single module-level instance `ce_client` is shared by all tool handlers.

**Diagram: CEBridgeClient Methods and Wire Format**

```mermaid
flowchart TD
    subgraph CEBridgeClient["CEBridgeClient (ce_client)"]
        connect["connect()\nwin32file.CreateFile\nOpens PIPE_NAME"]
        send_command["send_command(method, params)\nBuilds JSON-RPC request\nWrites 4-byte LE length header\nWrites JSON body\nReads 4-byte response header\nReads response body\nAuto-reconnects on failure"]
        close["close()\nwin32file.CloseHandle\nSets handle = None"]
    end

    WIRE["Named Pipe Wire Format\n[4-byte LE uint32 length][UTF-8 JSON body]"]
    RESP["JSON-RPC Response\n{jsonrpc, result} or {jsonrpc, error}"]

    send_command --> WIRE
    WIRE --> RESP
    RESP --> send_command
```

### `connect()`

Calls `win32file.CreateFile` with `GENERIC_READ | GENERIC_WRITE` on `PIPE_NAME`. Returns `True` on success, `False` on `pywintypes.error`. Does not raise; callers check the return value [MCP_Server/mcp_cheatengine.py:144-159]().

### `send_command(method, params)`

The main communication method [MCP_Server/mcp_cheatengine.py:161-222]():

1. Calls `connect()` if `self.handle` is `None`.
2. Builds a JSON-RPC 2.0 request dict: `{"jsonrpc": "2.0", "method": method, "params": params, "id": <timestamp_ms>}`.
3. Encodes to UTF-8, packs a 4-byte little-endian length header with `struct.pack('<I', len(req_json))`.
4. Writes header then body via two `win32file.WriteFile` calls.
5. Reads a 4-byte response header, unpacks the response length.
6. Enforces a 16 MB response size limit; closes and raises on overflow.
7. Reads the response body and `json.loads` it.
8. Returns `response['result']` on success or `{"success": False, "error": ...}` on a JSON-RPC error.
9. Retries up to 2 times (`max_retries = 2`) on pipe errors, closing and reconnecting between attempts.

### `close()`

Calls `win32file.CloseHandle` and sets `self.handle = None`. Safe to call when already closed [MCP_Server/mcp_cheatengine.py:224-230]().

---

## FastMCP Server and Tool Registration

`mcp = FastMCP(MCP_SERVER_NAME)` creates the MCP server instance [MCP_Server/mcp_cheatengine.py:238]().

Every tool is a plain Python function decorated with `@mcp.tool()`. The function's name becomes the tool name, its docstring becomes the tool description, and its type-annotated parameters define the tool's input schema. Each handler calls `ce_client.send_command(...)` and wraps the result in `format_result()`.

### `format_result(result)`

Converts the return value of `send_command` to a `str` for the MCP caller [MCP_Server/mcp_cheatengine.py:119-126]():

- `dict` → `json.dumps(result)` (no indentation, `ensure_ascii=False`)
- `str` → returned as-is
- anything else → `json.dumps(result)`

All 43 tools return `str`.

### Tool Categories

**Diagram: @mcp.tool() Handlers by Category**

```mermaid
flowchart TD
    mcp["FastMCP instance\nmcp = FastMCP('cheatengine')"]

    mcp --> PROC["Process & Modules"]
    mcp --> MEMR["Memory Read"]
    mcp --> MEMW["Memory Write"]
    mcp --> SCAN["Scanning"]
    mcp --> ANAL["Analysis"]
    mcp --> DEBUG["Debugging"]
    mcp --> REGION["Memory Regions"]
    mcp --> DBVM["DBVM / Ring-1"]
    mcp --> MISC["Miscellaneous"]

    PROC --> get_process_info
    PROC --> enum_modules
    PROC --> get_thread_list
    PROC --> get_symbol_address
    PROC --> get_address_info
    PROC --> get_rtti_classname

    MEMR --> read_memory
    MEMR --> read_integer
    MEMR --> read_string
    MEMR --> read_pointer
    MEMR --> read_pointer_chain
    MEMR --> checksum_memory

    MEMW --> write_integer
    MEMW --> write_memory
    MEMW --> write_string

    SCAN --> scan_all
    SCAN --> get_scan_results
    SCAN --> next_scan
    SCAN --> aob_scan
    SCAN --> search_string
    SCAN --> generate_signature

    ANAL --> disassemble
    ANAL --> get_instruction_info
    ANAL --> find_function_boundaries
    ANAL --> analyze_function
    ANAL --> find_references
    ANAL --> find_call_references
    ANAL --> dissect_structure

    DEBUG --> set_breakpoint
    DEBUG --> set_data_breakpoint
    DEBUG --> get_breakpoint_hits
    DEBUG --> remove_breakpoint
    DEBUG --> list_breakpoints
    DEBUG --> clear_all_breakpoints

    REGION --> get_memory_regions
    REGION --> enum_memory_regions_full

    DBVM --> get_physical_address
    DBVM --> start_dbvm_watch
    DBVM --> stop_dbvm_watch
    DBVM --> poll_dbvm_watch

    MISC --> evaluate_lua
    MISC --> auto_assemble
    MISC --> ping
```

Sources: [MCP_Server/mcp_cheatengine.py:240-491]()

### Tool Signatures

The table below lists every registered tool, its Python function signature, and the corresponding `send_command` method name it delegates to.

| Function | Key Parameters | `send_command` method |
|---|---|---|
| `get_process_info` | — | `get_process_info` |
| `enum_modules` | — | `enum_modules` |
| `get_thread_list` | — | `get_thread_list` |
| `get_symbol_address` | `symbol: str` | `get_symbol_address` |
| `get_address_info` | `address`, `include_modules`, `include_symbols`, `include_sections` | `get_address_info` |
| `get_rtti_classname` | `address: str` | `get_rtti_classname` |
| `read_memory` | `address: str`, `size: int = 256` | `read_memory` |
| `read_integer` | `address: str`, `type: str = "dword"` | `read_integer` |
| `read_string` | `address: str`, `max_length: int = 256`, `wide: bool = False` | `read_string` |
| `read_pointer` | `address: str`, `offsets: list[int] = None` | `read_pointer_chain` |
| `read_pointer_chain` | `base: str`, `offsets: list[int]` | `read_pointer_chain` |
| `checksum_memory` | `address: str`, `size: int` | `checksum_memory` |
| `scan_all` | `value: str`, `type: str = "exact"`, `protection: str = "+W-C"` | `scan_all` |
| `get_scan_results` | `max: int = 100` | `get_scan_results` |
| `next_scan` | `value: str`, `scan_type: str = "exact"` | `next_scan` |
| `write_integer` | `address: str`, `value: int`, `type: str = "dword"` | `write_integer` |
| `write_memory` | `address: str`, `bytes: list[int]` | `write_memory` |
| `write_string` | `address: str`, `value: str`, `wide: bool = False` | `write_string` |
| `aob_scan` | `pattern: str`, `protection: str = "+X"`, `limit: int = 100` | `aob_scan` |
| `search_string` | `string: str`, `wide: bool = False`, `limit: int = 100` | `search_string` |
| `generate_signature` | `address: str` | `generate_signature` |
| `get_memory_regions` | `max: int = 100` | `get_memory_regions` |
| `enum_memory_regions_full` | `max: int = 500` | `enum_memory_regions_full` |
| `disassemble` | `address: str`, `count: int = 20` | `disassemble` |
| `get_instruction_info` | `address: str` | `get_instruction_info` |
| `find_function_boundaries` | `address: str`, `max_search: int = 4096` | `find_function_boundaries` |
| `analyze_function` | `address: str` | `analyze_function` |
| `find_references` | `address: str`, `limit: int = 50` | `find_references` |
| `find_call_references` | `function_address: str`, `limit: int = 100` | `find_call_references` |
| `dissect_structure` | `address: str`, `size: int = 256` | `dissect_structure` |
| `set_breakpoint` | `address`, `id`, `capture_registers`, `capture_stack`, `stack_depth` | `set_breakpoint` |
| `set_data_breakpoint` | `address`, `id`, `access_type: str = "w"`, `size: int = 4` | `set_data_breakpoint` |
| `remove_breakpoint` | `id: str` | `remove_breakpoint` |
| `list_breakpoints` | — | `list_breakpoints` |
| `clear_all_breakpoints` | — | `clear_all_breakpoints` |
| `get_breakpoint_hits` | `id: str = None`, `clear: bool = False` | `get_breakpoint_hits` |
| `get_physical_address` | `address: str` | `get_physical_address` |
| `start_dbvm_watch` | `address: str`, `mode: str = "w"`, `max_entries: int = 1000` | `start_dbvm_watch` |
| `stop_dbvm_watch` | `address: str` | `stop_dbvm_watch` |
| `poll_dbvm_watch` | `address: str`, `max_results: int = 1000` | `poll_dbvm_watch` |
| `evaluate_lua` | `code: str` | `evaluate_lua` |
| `auto_assemble` | `script: str` | `auto_assemble` |
| `ping` | — | `ping` |

Sources: [MCP_Server/mcp_cheatengine.py:240-491]()

### `read_pointer` vs `read_pointer_chain`

`read_pointer` is a convenience wrapper [MCP_Server/mcp_cheatengine.py:295-301](). When called with no `offsets`, it passes `offsets=[0]` to the `read_pointer_chain` command on the Lua side. When called with offsets, it delegates directly to `read_pointer_chain`. Both tools resolve to the same Lua handler.

---

## Server Startup

The `__main__` block calls `mcp.run()` [MCP_Server/mcp_cheatengine.py:492-498]():

```
if __name__ == "__main__":
    mcp.run()
```

`mcp.run()` is the FastMCP entry point. It starts the patched `_patched_stdio_server` async context, begins listening for JSON-RPC messages on stdin, and dispatches each incoming tool call to the corresponding `@mcp.tool()` function. No explicit event loop setup is needed; FastMCP handles this internally.

Errors are caught and written to `sys.stderr` via `debug_log` and `traceback.print_exc`. The process exits on fatal errors.

Sources: [MCP_Server/mcp_cheatengine.py:492-498]()

---

## Dependencies

| Package | Minimum Version | Role |
|---|---|---|
| `mcp` | `>= 1.0.0` | `FastMCP` server, MCP protocol over stdio |
| `pywin32` | `>= 306` | `win32file`, `win32pipe`, `pywintypes` for named pipe I/O |

Install via:

```
pip install -r MCP_Server/requirements.txt
```

Sources: [MCP_Server/requirements.txt:1-8]()

---

