<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 6 MCP Tool Reference · fetched 2026-11-16 -->

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/MCP_Bridge_Command_Reference.md](AI_Context/MCP_Bridge_Command_Reference.md)
- [MCP_Server/mcp_cheatengine.py](MCP_Server/mcp_cheatengine.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This page is the top-level index for all 43 MCP tools exposed by the Cheat Engine MCP Bridge. Each tool is a Python function registered with the `@mcp.tool()` decorator in `MCP_Server/mcp_cheatengine.py`. When an AI agent calls a tool, the function serializes the call and forwards it through `CEBridgeClient.send_command()` to the Lua bridge running inside Cheat Engine.

This page provides a categorized summary table of all 43 tools with one-line descriptions and key parameter notes. Detailed parameter documentation, return field schemas, and behavioral notes are in the sub-pages below.

- For how tools are registered and dispatched at the Python layer, see [Python MCP Server](#4).
- For how the Lua bridge handles each command method name, see [Cheat Engine Lua Bridge](#5).
- For communication protocol and wire format details, see [Communication Protocol](#2.1).

---

## Tool Dispatch Architecture

Every MCP tool follows the same dispatch path. The function name used in Python (e.g., `read_memory`) becomes the `method` field in the JSON-RPC request sent over the named pipe.

**Diagram: From AI Tool Call to CE API — Code Entity Path**

```mermaid
flowchart LR
    AGENT["AI Agent"] -->|"MCP JSON-RPC over stdio"| FastMCP

    subgraph py["MCP_Server/mcp_cheatengine.py"]
        FastMCP["FastMCP('cheatengine')\nline 238"]
        handler["@mcp.tool() handler fn\ne.g. read_memory(address, size)"]
        fmt["format_result()\nline 119-126"]
        send_cmd["CEBridgeClient.send_command(method, params)\nline 161-222"]
        FastMCP -->|"routes call"| handler
        handler --> fmt
        fmt --> send_cmd
    end

    send_cmd -->|"4-byte length header + JSON body\n\\\\.\\pipe\\CE_MCP_Bridge_v99"| commandHandlers

    subgraph lua["MCP_Server/ce_mcp_bridge.lua"]
        commandHandlers["commandHandlers[method](params)"]
    end
```

Sources: [MCP_Server/mcp_cheatengine.py:119-126](), [MCP_Server/mcp_cheatengine.py:140-222](), [MCP_Server/mcp_cheatengine.py:238]()

---

## Tool Taxonomy

All 43 `@mcp.tool()` function names, organized by category and sub-page reference.

**Diagram: 43 @mcp.tool() Functions by Category**

```mermaid
flowchart TD
    TOOLS["43 @mcp.tool() handlers\nmcp_cheatengine.py"]

    TOOLS --> UTIL["Utility and Process — §6.1"]
    TOOLS --> MEMRW["Memory Read and Write — §6.2"]
    TOOLS --> SCAN["Scanning — §6.3"]
    TOOLS --> ANAL["Analysis and Disassembly — §6.4"]
    TOOLS --> DEBUG["Debugging and Breakpoints — §6.5"]
    TOOLS --> DBVM["DBVM Hypervisor — §6.6"]

    UTIL --> ping
    UTIL --> evaluate_lua
    UTIL --> auto_assemble
    UTIL --> get_process_info
    UTIL --> enum_modules
    UTIL --> get_thread_list
    UTIL --> get_symbol_address
    UTIL --> get_address_info

    MEMRW --> read_memory
    MEMRW --> read_integer
    MEMRW --> read_string
    MEMRW --> read_pointer
    MEMRW --> read_pointer_chain
    MEMRW --> checksum_memory
    MEMRW --> write_integer
    MEMRW --> write_memory
    MEMRW --> write_string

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
    ANAL --> get_rtti_classname
    ANAL --> get_memory_regions
    ANAL --> enum_memory_regions_full

    DEBUG --> set_breakpoint
    DEBUG --> set_data_breakpoint
    DEBUG --> get_breakpoint_hits
    DEBUG --> remove_breakpoint
    DEBUG --> list_breakpoints
    DEBUG --> clear_all_breakpoints

    DBVM --> get_physical_address
    DBVM --> start_dbvm_watch
    DBVM --> stop_dbvm_watch
    DBVM --> poll_dbvm_watch
```

Sources: [MCP_Server/mcp_cheatengine.py:242-491](), [AI_Context/MCP_Bridge_Command_Reference.md:1-50]()

---

## Tool Summary Tables

### Utility and Process Tools — [Section 6.1](#6.1)

These tools handle connectivity verification, process inspection, symbol resolution, and scripting.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `ping` | — | Verify bridge connectivity; returns version string |
| `get_process_info` | — | Returns process name, PID, main module address, module list; falls back to PE Export Directory scan if `enumModules()` is blocked |
| `enum_modules` | — | Lists all loaded modules with base addresses and sizes |
| `get_thread_list` | — | Returns IDs of all threads in the attached process |
| `get_symbol_address` | `symbol: str` | Resolves a symbol name (e.g., `"kernel32.GetProcAddress"`) to an address |
| `get_address_info` | `address`, `include_modules`, `include_symbols`, `include_sections` | Reverse of `get_symbol_address`; returns symbolic name for a raw address |
| `evaluate_lua` | `code: str` | Executes arbitrary Lua code inside Cheat Engine; returns the result as a string |
| `auto_assemble` | `script: str` | Runs a Cheat Engine Auto Assembler script (code caves, patches, hooks) |

Sources: [MCP_Server/mcp_cheatengine.py:242-270](), [MCP_Server/mcp_cheatengine.py:477-491](), [AI_Context/MCP_Bridge_Command_Reference.md:26-106]()

---

### Memory Read and Write Tools — [Section 6.2](#6.2)

Read and write operations on target process memory. Pointer operations use the CE `readPointer()` API, which automatically selects 4-byte or 8-byte reads based on the target's architecture.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `read_memory` | `address`, `size=256` | Reads raw bytes; returns hex string and byte array. Max size 65536 bytes |
| `read_integer` | `address`, `type="dword"` | Reads a numeric value. Types: `byte`, `word`, `dword`, `qword`, `float`, `double` |
| `read_string` | `address`, `max_length=256`, `wide=False` | Reads null-terminated ASCII or UTF-16 string |
| `read_pointer` | `address`, `offsets=None` | Reads a pointer (4 or 8 bytes). With offsets, delegates to `read_pointer_chain` |
| `read_pointer_chain` | `base`, `offsets: list[int]` | Follows a multi-level pointer chain; returns each step in the chain |
| `checksum_memory` | `address`, `size` | Returns MD5 hash of a memory region; useful for detecting code modification |
| `write_integer` | `address`, `value`, `type="dword"` | Writes a numeric value. Same types as `read_integer`, plus `float` and `double` |
| `write_memory` | `address`, `bytes: list[int]` | Writes a raw byte array to memory |
| `write_string` | `address`, `value: str`, `wide=False` | Writes an ASCII or UTF-16 string to memory |

Sources: [MCP_Server/mcp_cheatengine.py:279-342](), [AI_Context/MCP_Bridge_Command_Reference.md:109-268]()

---

### Scanning Tools — [Section 6.3](#6.3)

Value-based and pattern-based memory scanning. `scan_all` and `next_scan` operate on CE's internal scan state; results persist between calls. Scanning kernel memory without the proper settings can cause BSODs — see [Setup and Configuration](#3).

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `scan_all` | `value: str`, `type="exact"`, `protection="+W-C"` | Initiates a memory scan. Types: `exact`, `string`, `array`. Scans writable, non-copy-on-write pages by default |
| `get_scan_results` | `max=100` | Returns addresses from the most recent `scan_all` |
| `next_scan` | `value: str`, `scan_type="exact"` | Filters the existing scan. Types: `exact`, `increased`, `decreased`, `changed`, `unchanged`, `bigger`, `smaller` |
| `aob_scan` | `pattern: str`, `protection="+X"`, `limit=100` | Scans for an Array of Bytes pattern. Use `??` as a wildcard (e.g., `"48 89 5C ?? 24"`) |
| `search_string` | `string: str`, `wide=False`, `limit=100` | Searches for a text string in memory |
| `generate_signature` | `address: str` | Calls `getUniqueAOB()` to generate a unique AOB pattern for the address. **Warning: can take several minutes** |

Sources: [MCP_Server/mcp_cheatengine.py:315-358](), [AI_Context/MCP_Bridge_Command_Reference.md:271-363]()

---

### Analysis and Disassembly Tools — [Section 6.4](#6.4)

Code analysis, disassembly, cross-reference resolution, structure introspection, and memory region enumeration.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `disassemble` | `address`, `count=20` | Disassembles `count` instructions starting at `address`; returns address, bytes, mnemonic, and size per instruction |
| `get_instruction_info` | `address` | Returns detailed info for one instruction: mnemonic, size, `is_call`, `is_jump`, `is_ret` flags |
| `find_function_boundaries` | `address`, `max_search=4096` | Walks backward and forward from an address to find the enclosing function's start and end |
| `analyze_function` | `address` | Disassembles a function and collects all CALL instructions (direct E8 and indirect FF/2) |
| `find_references` | `address`, `limit=50` | Finds all instructions in memory that reference the given address |
| `find_call_references` | `function_address`, `limit=100` | Finds all CALL sites that target a specific function |
| `dissect_structure` | `address`, `size=256` | Runs CE's `autoGuess()` on a memory region to infer field types (pointer, int, float, etc.) |
| `get_rtti_classname` | `address` | Reads C++ RTTI metadata from an object pointer to identify the class name |
| `get_memory_regions` | `max=100` | Returns nearby readable memory regions using page protection sampling |
| `enum_memory_regions_full` | `max=500` | Full process memory map via CE's native `EnumMemoryRegions`; includes `state`, `protect`, `type` fields |

Sources: [MCP_Server/mcp_cheatengine.py:361-405](), [AI_Context/MCP_Bridge_Command_Reference.md:388-739]()

---

### Debugging and Breakpoint Tools — [Section 6.5](#6.5)

All breakpoints use hardware debug registers (`DR0`–`DR3`). This makes them non-intrusive and invisible to software-based anti-cheat. The CPU enforces a maximum of 4 concurrent hardware breakpoints.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `set_breakpoint` | `address`, `id=None`, `capture_registers=True`, `capture_stack=False`, `stack_depth=16` | Sets a hardware execution breakpoint; logs hits without suspending the process |
| `set_data_breakpoint` | `address`, `id=None`, `access_type="w"`, `size=4` | Sets a hardware watchpoint. `access_type`: `"r"`, `"w"`, or `"rw"`. `size`: 1, 2, or 4 bytes |
| `get_breakpoint_hits` | `id=None`, `clear=False` | Returns logged hits for a specific breakpoint ID, or all breakpoints if `id` is omitted |
| `remove_breakpoint` | `id: str` | Removes one breakpoint by ID and frees its debug register slot |
| `list_breakpoints` | — | Returns all active breakpoints with their IDs, addresses, types, and slot numbers |
| `clear_all_breakpoints` | — | Removes every active breakpoint and frees all debug register slots |

Sources: [MCP_Server/mcp_cheatengine.py:409-448](), [AI_Context/MCP_Bridge_Command_Reference.md:554-684]()

---

### DBVM Hypervisor Tools — [Section 6.6](#6.6)

These tools operate at Ring -1 via the DBVM hypervisor and the DBK kernel driver. Memory access monitoring performed at this level is invisible to the guest OS and anti-cheat software. DBVM must be enabled in Cheat Engine settings before calling these tools.

| Tool | Key Parameters | Description |
|------|----------------|-------------|
| `get_physical_address` | `address: str` | Translates a virtual memory address to its physical RAM address |
| `start_dbvm_watch` | `address`, `mode="w"`, `max_entries=1000` | Begins hypervisor-level monitoring on an address. `mode`: `"r"`, `"w"`, `"rw"`, `"x"` |
| `stop_dbvm_watch` | `address: str` | Stops monitoring and returns all logged accesses (instruction address, disassembly, register state) |
| `poll_dbvm_watch` | `address`, `max_results=1000` | Reads current watch log **without** stopping the watch; returns register state at each hit |

Sources: [MCP_Server/mcp_cheatengine.py:452-473](), [AI_Context/MCP_Bridge_Command_Reference.md:956-1041]()

---

## Common Response Format

Every tool returns a JSON string produced by `format_result()` ([MCP_Server/mcp_cheatengine.py:119-126]()). The JSON always contains a `success` field.

**On success:**
```json
{ "success": true, ...tool-specific fields... }
```

**On failure:**
```json
{ "success": false, "error": "description of failure" }
```

| Error String | Meaning |
|---|---|
| `"Invalid address"` | Address string could not be parsed |
| `"Failed to read at 0x..."` | Memory at that address is not readable |
| `"No free hardware breakpoint slots"` | All 4 DR0–DR3 registers are in use |
| `"DBK driver not loaded"` | DBVM/DBK kernel driver is not initialized |
| `"DBVM watch returned nil"` | DBVM is not activated in CE settings |

`CEBridgeClient.send_command()` enforces a 16 MB maximum response size ([MCP_Server/mcp_cheatengine.py:193]()). Responses exceeding this limit raise a `ConnectionError` in the Python layer before the result reaches the AI agent.

Sources: [MCP_Server/mcp_cheatengine.py:119-126](), [MCP_Server/mcp_cheatengine.py:193](), [AI_Context/MCP_Bridge_Command_Reference.md:1083-1100]()

---

