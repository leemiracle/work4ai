<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 5 Cheat Engine Lua Bridge · fetched 2026-11-16 -->

# Cheat Engine Lua Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/CE_LUA_Documentation.md](AI_Context/CE_LUA_Documentation.md)
- [MCP_Server/ce_mcp_bridge.lua](MCP_Server/ce_mcp_bridge.lua)
- [README.md](README.md)

</details>



This page documents `MCP_Server/ce_mcp_bridge.lua` — the Lua script that runs inside the Cheat Engine process. It creates and operates the named pipe server, dispatches incoming JSON-RPC commands to CE API calls, manages hardware breakpoints and DBVM watches, and ensures clean teardown on reload.

For the Python side of the pipe boundary (how commands are serialized and sent), see page [4](). For reference documentation on each individual tool exposed to the AI agent, see page [6]().

---

## Module-Level Constants and State

The script declares two module-level constants at the top:

[MCP_Server/ce_mcp_bridge.lua:12-13]()

| Name | Value | Purpose |
|---|---|---|
| `PIPE_NAME` | `"CE_MCP_Bridge_v99"` | Name of the Windows named pipe |
| `VERSION` | `"11.4.0"` | Version string included in `ping` responses |

All mutable runtime state is kept in a single table `serverState`:

[MCP_Server/ce_mcp_bridge.lua:16-27]()

| Field | Type | Purpose |
|---|---|---|
| `running` | boolean | Whether the bridge is active |
| `workerThread` | thread handle | Reference to `PipeWorker` thread |
| `workerPipe` | pipe handle | Current pipe instance (used to unblock blocking reads on stop) |
| `connected` | boolean | Whether a client is currently connected |
| `scan_memscan` | MemScan object | Active scan session (or `nil`) |
| `scan_foundlist` | FoundList object | Results of the active scan |
| `breakpoints` | table | Map of `bpId → {address, slot, type}` |
| `breakpoint_hits` | table | Map of `bpId → [{hitData}]` |
| `hw_bp_slots` | table | Map of slot index (1–4) → `{id, address}` |
| `active_watches` | table | Map of hex address string → `{id, physical, mode, start_time}` |

Sources: [MCP_Server/ce_mcp_bridge.lua:12-27]()

---

## Startup and Shutdown

**Startup/Shutdown control diagram:**

```mermaid
flowchart TD
    A["StartMCPBridge()"] --> B["StopMCPBridge()"]
    B --> C["workerThread.terminate()"]
    B --> D["workerPipe.destroy()"]
    B --> E["cleanupZombieState()"]
    E --> F["debug_removeBreakpoint() for each bp"]
    E --> G["dbvm_watch_disable() for each watch"]
    E --> H["scan_memscan.destroy()"]
    E --> I["Reset serverState tables"]
    A --> J["serverState.running = true"]
    A --> K["createThread(PipeWorker)"]
    K --> L["PipeWorker thread: blocking I/O loop"]
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2270-2316]()

### `StartMCPBridge()`

[MCP_Server/ce_mcp_bridge.lua:2296-2316]()

1. Calls `StopMCPBridge()` first, which in turn calls `cleanupZombieState()`. This guarantees a clean slate even when the script is re-executed without Cheat Engine being restarted.
2. Sets `serverState.running = true` and `serverState.connected = false`.
3. Calls `createThread(PipeWorker)` and stores the handle in `serverState.workerThread`.
4. The script's final line (`StartMCPBridge()`) auto-starts the bridge when the script is loaded via *File → Execute Script*.

### `StopMCPBridge()`

[MCP_Server/ce_mcp_bridge.lua:2270-2294]()

1. Calls `serverState.workerThread.terminate()`.
2. Calls `serverState.workerPipe.destroy()` to unblock any blocking `pipe.readBytes()` or `pipe.acceptConnection()` calls in the worker thread.
3. Calls `cleanupZombieState()`.

### `cleanupZombieState()`

[MCP_Server/ce_mcp_bridge.lua:136-183]()

Prevents resource leaks when the script is reloaded while breakpoints or watches are active.

- Iterates `serverState.breakpoints` and calls `debug_removeBreakpoint(bp.address)` for each.
- Iterates `serverState.active_watches` and calls `dbvm_watch_disable(watch.id)` for each.
- Calls `serverState.scan_memscan.destroy()` and `serverState.scan_foundlist.destroy()` if they exist.
- Resets all four tracking tables to empty.

---

## Threading Model

The bridge uses two threads: the OS-managed CE main thread (GUI thread) and a dedicated `PipeWorker` background thread. This separation keeps the CE GUI responsive during blocking pipe I/O.

**Threading model diagram:**

```mermaid
sequenceDiagram
    participant W as "PipeWorker Thread"
    participant P as "Named Pipe\n\\\\.\\pipe\\CE_MCP_Bridge_v99"
    participant M as "CE Main Thread"
    participant CE as "CE API / Target"

    W->>P: "createPipe(PIPE_NAME, 65536, 65536)"
    W->>P: "pipe.acceptConnection() [blocking]"
    P-->>W: "Client connected"
    W->>P: "pipe.readBytes(4) [blocking — length header]"
    P-->>W: "4-byte little-endian length"
    W->>P: "pipe.readString(len) [blocking — payload]"
    P-->>W: "JSON-RPC string"
    W->>M: "thread.synchronize(function() response = executeCommand(payload) end)"
    M->>CE: "commandHandlers[method](params)"
    CE-->>M: "result table"
    M-->>W: "response JSON string"
    W->>P: "pipe.writeBytes({b1,b2,b3,b4})"
    W->>P: "pipe.writeString(response)"
    W->>W: "loop: next readBytes(4)"
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2169-2264]()

### `PipeWorker` Thread

[MCP_Server/ce_mcp_bridge.lua:2169-2264]()

The worker runs in a loop:
1. Creates a fresh pipe instance via `createPipe(PIPE_NAME, 65536, 65536)` with 64 KB buffers.
2. Stores the pipe handle in `serverState.workerPipe` so `StopMCPBridge()` can destroy it remotely.
3. Calls `pipe.acceptConnection()` — blocking, waits for the Python client.
4. Once connected, reads the 4-byte little-endian length prefix, then reads that many bytes as the JSON-RPC payload string.
5. Calls `thread.synchronize(...)` to hand execution to the main thread, where `executeCommand(payload)` is called. This is the thread-safety boundary — all CE API calls happen on the main thread.
6. Writes the response back on the worker thread: 4-byte length followed by the JSON string.
7. On disconnect, destroys the pipe and sleeps 50 ms before recreating it to accept the next connection.

The 4-byte framing format is little-endian unsigned integer:

```
byte[0] = len % 256
byte[1] = floor(len / 256) % 256
byte[2] = floor(len / 65536) % 256
byte[3] = floor(len / 16777216) % 256
```

---

## Command Dispatch

### `executeCommand(jsonRequest)`

[MCP_Server/ce_mcp_bridge.lua:2140-2161]()

This function runs on the CE main thread (via `thread.synchronize`):
1. Decodes the JSON string using the embedded `json.decode`.
2. Extracts `method`, `params`, and `id` from the JSON-RPC 2.0 envelope.
3. Looks up `commandHandlers[method]`. If not found, returns a JSON-RPC error with code `-32601`.
4. Calls the handler with `pcall` to catch any Lua errors. On error, returns code `-32603`.
5. Wraps the handler result in `{ jsonrpc = "2.0", result = result, id = id }` and JSON-encodes it.

### `commandHandlers` Table

[MCP_Server/ce_mcp_bridge.lua:2061-2134]()

The dispatch table maps method name strings to handler functions. Several aliases exist:

| Alias | Canonical Handler |
|---|---|
| `read_bytes` | `cmd_read_memory` |
| `pattern_scan` | `cmd_aob_scan` |
| `set_execution_breakpoint` | `cmd_set_breakpoint` |
| `set_write_breakpoint` | `cmd_set_data_breakpoint` |
| `find_what_writes_safe` | `cmd_start_dbvm_watch` |
| `find_what_accesses_safe` | `cmd_start_dbvm_watch` |
| `get_watch_results` | `cmd_stop_dbvm_watch` |

**Complete handler map diagram:**

```mermaid
flowchart LR
    D["commandHandlers\ndispatch table"]

    D --> P["Process & Modules"]
    P --> p1["cmd_get_process_info"]
    P --> p2["cmd_enum_modules"]
    P --> p3["cmd_get_symbol_address"]

    D --> MR["Memory Read"]
    MR --> mr1["cmd_read_memory"]
    MR --> mr2["cmd_read_integer"]
    MR --> mr3["cmd_read_string"]
    MR --> mr4["cmd_read_pointer"]

    D --> MW["Memory Write"]
    MW --> mw1["cmd_write_integer"]
    MW --> mw2["cmd_write_memory"]
    MW --> mw3["cmd_write_string"]

    D --> SC["Scanning"]
    SC --> sc1["cmd_aob_scan"]
    SC --> sc2["cmd_scan_all"]
    SC --> sc3["cmd_next_scan"]
    SC --> sc4["cmd_get_scan_results"]
    SC --> sc5["cmd_search_string"]

    D --> AN["Analysis"]
    AN --> an1["cmd_disassemble"]
    AN --> an2["cmd_get_instruction_info"]
    AN --> an3["cmd_find_function_boundaries"]
    AN --> an4["cmd_analyze_function"]
    AN --> an5["cmd_find_references"]
    AN --> an6["cmd_find_call_references"]
    AN --> an7["cmd_dissect_structure"]
    AN --> an8["cmd_get_rtti_classname"]
    AN --> an9["cmd_generate_signature"]
    AN --> an10["cmd_get_address_info"]
    AN --> an11["cmd_checksum_memory"]

    D --> BP["Breakpoints"]
    BP --> bp1["cmd_set_breakpoint"]
    BP --> bp2["cmd_set_data_breakpoint"]
    BP --> bp3["cmd_get_breakpoint_hits"]
    BP --> bp4["cmd_remove_breakpoint"]
    BP --> bp5["cmd_list_breakpoints"]
    BP --> bp6["cmd_clear_all_breakpoints"]

    D --> DB["DBVM"]
    DB --> db1["cmd_get_physical_address"]
    DB --> db2["cmd_start_dbvm_watch"]
    DB --> db3["cmd_stop_dbvm_watch"]
    DB --> db4["cmd_poll_dbvm_watch"]

    D --> UT["Utility / Misc"]
    UT --> ut1["cmd_ping"]
    UT --> ut2["cmd_evaluate_lua"]
    UT --> ut3["cmd_auto_assemble"]
    UT --> ut4["cmd_get_thread_list"]
    UT --> ut5["cmd_get_memory_regions"]
    UT --> ut6["cmd_enum_memory_regions_full"]
    UT --> ut7["cmd_read_pointer_chain"]
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2061-2134]()

---

## Command Handler Categories

### Utility Functions

Helper functions used across many handlers:

| Function | Purpose |
|---|---|
| `toHex(num)` | Formats a number as `0xADDRESS`, with 32-bit and 64-bit cases |
| `log(msg)` | Prints `[MCP v11.4.0] msg` to CE console |
| `getArchInfo()` | Returns `{is64bit, ptrSize, stackPtr, instPtr}` using `targetIs64Bit()` |
| `captureRegisters()` | Captures all CPU registers (x86 or x64 set) as hex strings |
| `captureStack(depth)` | Reads `depth` pointer-sized values from the current stack pointer |

[MCP_Server/ce_mcp_bridge.lua:33-129]()

### Process and Module Handlers

**`cmd_get_process_info`** ([MCP_Server/ce_mcp_bridge.lua:295-398]()):
- Calls `reinitializeSymbolhandler()` first.
- Calls `enumModules(pid)`, falls back to `enumModules()`.
- If both return empty results, executes an AOB scan for `"4D 5A 90 00 03 00 00 00"` (the MZ PE header signature) and reads module names from each PE's Export Directory at `addr + peOffset + 0x78` (export RVA) and `+ 0x0C` (name RVA). This is the anti-cheat fallback path.

**`cmd_enum_modules`** ([MCP_Server/ce_mcp_bridge.lua:400-478]()): Same dual-path strategy as above. Uses `enumModules()` with optional PID, falls back to MZ AOB scan with export directory name reading.

**`cmd_get_symbol_address`** ([MCP_Server/ce_mcp_bridge.lua:480-489]()): Calls `getAddressSafe(symbol)`.

### Memory Read Handlers

[MCP_Server/ce_mcp_bridge.lua:492-597]()

| Handler | CE API Used |
|---|---|
| `cmd_read_memory` | `readBytes(addr, size, true)` — returns table of bytes |
| `cmd_read_integer` | `readBytes`, `readSmallInteger`, `readInteger`, `readQword`, `readFloat`, `readDouble` depending on `type` param |
| `cmd_read_string` | `readString(addr, maxlen, wide)` with non-printable character sanitization |
| `cmd_read_pointer` | `readPointer(addr)` — automatically selects `readQword` or `readInteger` based on target architecture |

`cmd_read_pointer` ([MCP_Server/ce_mcp_bridge.lua:568-597]()) follows a chain of offsets: for each offset, it reads a pointer at the current address and adds the offset, recording each intermediate address in `path`.

### Memory Write Handlers

[MCP_Server/ce_mcp_bridge.lua:724-789]()

All write handlers use `pcall` to catch write failures and return `{success=false, error=...}` on failure.

| Handler | CE API Used |
|---|---|
| `cmd_write_integer` | `writeByte`, `writeSmallInteger`, `writeInteger`, `writeQword`, `writeFloat`, `writeDouble` |
| `cmd_write_memory` | `writeBytes(addr, bytes)` |
| `cmd_write_string` | `writeString(addr, str, wide)` |

### Scanning Handlers

[MCP_Server/ce_mcp_bridge.lua:601-721]()

**`cmd_scan_all`**: Creates a `createMemScan()` object, calls `ms.firstScan(...)`. The scan is always capped to user-mode space (`0x7FFFFFFFFFFFFFFF`) to prevent BSODs in kernel/guard regions. The scan state is stored in `serverState.scan_memscan` and `serverState.scan_foundlist`.

**`cmd_next_scan`**: Calls `ms.nextScan(...)` on the stored `serverState.scan_memscan`. Replaces `serverState.scan_foundlist` with a fresh `createFoundList(ms)`.

**`cmd_aob_scan`**: Calls `AOBScan(pattern, protection)` and returns up to `limit` addresses from the result's string list. Always calls `.destroy()` on the result to free memory.

**Scan type mapping:**

| `scan_type` param | CE constant |
|---|---|
| `exact` (default) | `soExactValue` |
| `increased` | `soIncreasedValue` |
| `decreased` | `soDecreasedValue` |
| `changed` | `soChanged` |
| `unchanged` | `soUnchanged` |
| `bigger` | `soBiggerThan` |
| `smaller` | `soSmallerThan` |

### Disassembly and Analysis Handlers

[MCP_Server/ce_mcp_bridge.lua:796-1029]()

**`cmd_disassemble`**: Iterates `count` instructions starting at `addr`. For each: calls `disassemble(currentAddr)`, `getInstructionSize(currentAddr)`, and `readBytes` for the raw bytes. Advances `currentAddr` by instruction size.

**`cmd_find_function_boundaries`** and **`cmd_analyze_function`**: Both scan backwards from the query address looking for known function prologues:

| Prologue pattern | Type |
|---|---|
| `55 8B EC` | `x86_standard` (push ebp; mov ebp, esp) |
| `55 48 89 E5` | `x64_standard` (push rbp; mov rbp, rsp) |
| `48 83 EC xx` | `x64_leaf` (sub rsp, imm8) |

`cmd_analyze_function` then walks forward from the detected start, detecting `E8` (relative CALL) and `FF /2` (indirect CALL) instructions, and terminates at `0xC3`/`0xC2` (RET).

**`cmd_find_references`** and **`cmd_find_call_references`**: Both use `AOBScan`. `cmd_find_references` converts the target address to a little-endian byte pattern and scans executable memory. `cmd_find_call_references` scans for `E8 ?? ?? ?? ??` (all relative CALLs), then computes each target via `callAddr + 5 + relOffset` and filters for matches.

**`cmd_dissect_structure`** ([MCP_Server/ce_mcp_bridge.lua:1432-1479]()):
1. Creates a temporary structure via `createStructure("MCP_TempStruct")`.
2. Calls `struct:autoGuess(address, 0, size)`.
3. Reads back `struct.Count` and each `struct.Element[i]` for offset, name, vartype, bytesize, and current value.
4. Calls `struct:removeFromGlobalStructureList()` to clean up.

**`cmd_get_rtti_classname`** ([MCP_Server/ce_mcp_bridge.lua:1636-1660]()): Directly calls `getRTTIClassName(address)`.

**`cmd_generate_signature`** ([MCP_Server/ce_mcp_bridge.lua:1729-1769]()): Calls `getUniqueAOB(addr)`, which returns an AOB string and an offset. Returns a `usage_hint` string describing how to use the signature with `aob_scan`.

### Breakpoint Handlers

[MCP_Server/ce_mcp_bridge.lua:1120-1300]()

Both `cmd_set_breakpoint` and `cmd_set_data_breakpoint` use hardware debug registers (`bpmDebugRegister`). This is the anti-cheat-safe method — no software INT3 bytes are written to the target's memory.

**Hardware slot tracking:**

The bridge tracks 4 available hardware BP slots in `serverState.hw_bp_slots`. Before setting any breakpoint, it scans slots 1–4 for the first free entry. If all four are occupied, it returns an error.

**`cmd_set_breakpoint`** ([MCP_Server/ce_mcp_bridge.lua:1121-1177]()):
```
debug_setBreakpoint(addr, 1, bptExecute, bpmDebugRegister, callback)
```
The callback captures registers via `captureRegisters()`, optionally captures the stack via `captureStack(depth)`, appends to `serverState.breakpoint_hits[bpId]`, then calls `debug_continueFromBreakpoint(co_run)`.

**`cmd_set_data_breakpoint`** ([MCP_Server/ce_mcp_bridge.lua:1179-1235]()):
```
debug_setBreakpoint(addr, size, bpType, bpmDebugRegister, callback)
```
`bpType` mapping: `"w"` → `bptWrite`, `"r"` or `"rw"` → `bptAccess`. The callback also reads the current value at `addr` and disassembles the instruction pointer at hit time.

**`cmd_get_breakpoint_hits`** ([MCP_Server/ce_mcp_bridge.lua:1255-1275]()): Returns all accumulated hits for a given `bpId` (or all breakpoints if `bpId` is omitted). Optionally clears the hit list (`clear` defaults to `true`).

### DBVM Hypervisor Handlers

[MCP_Server/ce_mcp_bridge.lua:1774-2055]()

DBVM tools operate at Ring -1 (hypervisor level), making them invisible to anti-cheat software. They require the DBK kernel driver to be loaded.

**DBVM handler flow diagram:**

```mermaid
flowchart TD
    S["cmd_start_dbvm_watch(params)"]
    S --> C1["dbk_initialized() check"]
    C1 -->|"false"| E1["error: DBK not loaded"]
    C1 -->|"true"| C2["dbvm_initialized() check"]
    C2 -->|"false"| TI["pcall(dbvm_initialize)"]
    TI -->|"still false"| E2["error: DBVM not running"]
    TI -->|"true"| PA
    C2 -->|"true"| PA["dbk_getPhysicalAddress(addr)"]
    PA -->|"nil or 0"| E3["error: page not in RAM"]
    PA -->|"phys addr"| DW["dbvm_watch_writes / dbvm_watch_reads / dbvm_watch_executes"]
    DW --> ST["serverState.active_watches[watchKey] = {id, physical, mode, start_time}"]

    P["cmd_poll_dbvm_watch(params)"]
    P --> LK["lookup serverState.active_watches[watchKey]"]
    LK --> RL["dbvm_watch_retrievelog(watch_id)"]
    RL --> RS["return hits array, watch stays active"]

    X["cmd_stop_dbvm_watch(params)"]
    X --> LK2["lookup serverState.active_watches[watchKey]"]
    LK2 --> RL2["dbvm_watch_retrievelog(watch_id)"]
    RL2 --> DD["dbvm_watch_disable(watch_id)"]
    DD --> CL["serverState.active_watches[watchKey] = nil"]
    CL --> RR["return hits + duration"]
```

**`cmd_get_physical_address`** ([MCP_Server/ce_mcp_bridge.lua:1781-1811]()): Calls `dbk_getPhysicalAddress(addr)`. Fails gracefully if the DBK driver is not loaded.

**`cmd_start_dbvm_watch`** ([MCP_Server/ce_mcp_bridge.lua:1817-1920]()):
- Safety checks: `dbk_initialized()`, `dbvm_initialized()` (attempts `dbvm_initialize` if needed).
- Resolves the physical address via `dbk_getPhysicalAddress`.
- Sets watch options bitmask: `1` (log multiple) + `2` (whole page) + `8` (stack context) = `11`.
- Calls one of `dbvm_watch_writes`, `dbvm_watch_reads`, or `dbvm_watch_executes` based on `mode` param.
- Stores the returned `watch_id` in `serverState.active_watches`.

**`cmd_poll_dbvm_watch`** ([MCP_Server/ce_mcp_bridge.lua:1924-1987]()): Calls `dbvm_watch_retrievelog(watch_id)` without disabling the watch. Returns register snapshots from each log entry. Used for continuous monitoring.

**`cmd_stop_dbvm_watch`** ([MCP_Server/ce_mcp_bridge.lua:1991-2055]()): Calls `dbvm_watch_retrievelog`, then `dbvm_watch_disable`, then removes the entry from `serverState.active_watches`. Returns all hits with disassembled instruction text.

### Miscellaneous Handlers

| Handler | CE API | Notes |
|---|---|---|
| `cmd_ping` | `getOpenedProcessID()`, `os.time()` | Returns version, timestamp, PID |
| `cmd_evaluate_lua` | `loadstring(code)` + `pcall` | Compiles and runs arbitrary Lua in CE context |
| `cmd_auto_assemble` | `autoAssemble(script)` | Runs CE Auto Assembler scripts |
| `cmd_get_thread_list` | `createStringlist()`, `getThreadlist(list)` | Returns thread IDs |
| `cmd_get_memory_regions` | `getMemoryProtection(addr)` | Samples specific base addresses + MZ scan results |
| `cmd_enum_memory_regions_full` | `enumMemoryRegions()` | Full VirtualQuery-style enumeration |
| `cmd_checksum_memory` | `md5memory(address, size)` | Returns MD5 hash of a memory region |
| `cmd_read_pointer_chain` | `readPointer(addr)` | Follows multi-level pointer chain, records each step |
| `cmd_get_address_info` | `getNameFromAddress(...)`, `inModule(addr)` | Symbolic name (e.g. `game.exe+0x1000`) for raw address |
| `cmd_search_string` | Converts to hex, calls `AOBScan` | Supports wide-char by appending `00` after each byte |

Sources: [MCP_Server/ce_mcp_bridge.lua:1385-1425](), [MCP_Server/ce_mcp_bridge.lua:1504-1583]()

---

## Embedded JSON Library

[MCP_Server/ce_mcp_bridge.lua:188-289]()

The script includes a complete pure-Lua JSON encoder/decoder in the `json` table (`json.encode`, `json.decode`). This avoids any external dependency inside CE's Lua environment. The encoder handles `nil` → `null`, tables as arrays or objects, strings with escape sequences, and numbers (NaN/infinity → `null`). The decoder handles all JSON value types including nested structures.

---

## CE API Reference Summary

The following CE global functions and constants are used directly by `ce_mcp_bridge.lua`:

| CE API Symbol | Used by |
|---|---|
| `targetIs64Bit()` | `getArchInfo`, `captureRegisters`, multiple handlers |
| `readBytes`, `readInteger`, `readQword`, `readFloat`, `readDouble`, `readString`, `readSmallInteger`, `readPointer` | memory read handlers |
| `writeBytes`, `writeInteger`, `writeQword`, `writeFloat`, `writeDouble`, `writeString`, `writeByte`, `writeSmallInteger` | memory write handlers |
| `AOBScan(pattern, flags)` | `cmd_aob_scan`, `cmd_find_references`, `cmd_find_call_references`, `cmd_search_string`, enum fallbacks |
| `disassemble(addr)`, `getInstructionSize(addr)`, `getPreviousOpcode(addr)` | disassembly handlers |
| `createMemScan()`, `createFoundList(ms)` | `cmd_scan_all`, `cmd_next_scan` |
| `enumModules(pid)`, `enumMemoryRegions()` | module/region handlers |
| `getOpenedProcessID()`, `reinitializeSymbolhandler()` | `cmd_get_process_info`, `cmd_ping` |
| `getAddressSafe(string)`, `getNameFromAddress(...)`, `inModule(addr)` | address resolution |
| `getRTTIClassName(addr)` | `cmd_get_rtti_classname` |
| `createStructure(name)`, `struct:autoGuess(addr, 0, size)` | `cmd_dissect_structure` |
| `getUniqueAOB(addr)` | `cmd_generate_signature` |
| `md5memory(addr, size)` | `cmd_checksum_memory` |
| `getMemoryProtection(addr)`, `getMemoryProtection(addr)` | `cmd_get_memory_regions` |
| `autoAssemble(script)` | `cmd_auto_assemble` |
| `debug_setBreakpoint(addr, size, trigger, method, fn)` | breakpoint handlers |
| `debug_removeBreakpoint(addr)` | `cmd_remove_breakpoint`, `cleanupZombieState` |
| `debug_continueFromBreakpoint(co_run)` | breakpoint callbacks |
| `bpmDebugRegister`, `bptExecute`, `bptWrite`, `bptAccess` | breakpoint constants |
| `dbk_initialized()`, `dbk_getPhysicalAddress(addr)` | DBVM handlers |
| `dbvm_initialized()`, `dbvm_initialize()` | DBVM handlers |
| `dbvm_watch_writes(phys, 1, opts, max)`, `dbvm_watch_reads`, `dbvm_watch_executes` | `cmd_start_dbvm_watch` |
| `dbvm_watch_retrievelog(id)` | `cmd_poll_dbvm_watch`, `cmd_stop_dbvm_watch` |
| `dbvm_watch_disable(id)` | `cmd_stop_dbvm_watch`, `cleanupZombieState` |
| `createThread(fn)`, `thread.synchronize(fn)`, `thread.terminate()` | `PipeWorker`, `StartMCPBridge`, `StopMCPBridge` |
| `createPipe(name, rbuf, wbuf)` | `PipeWorker` |
| `createStringlist()`, `getThreadlist(list)` | `cmd_get_thread_list` |
| `EAX`…`R15`, `RSP`, `RIP`, `EFLAGS` | `captureRegisters` (CE debug globals) |

Sources: [MCP_Server/ce_mcp_bridge.lua:1-2316](), [AI_Context/CE_LUA_Documentation.md:54-128](), [AI_Context/CE_LUA_Documentation.md:786-848]()

---

