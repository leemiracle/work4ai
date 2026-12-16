<!-- source: DeepWiki mcp.deepwiki.com · repo miscusi-peek/cheatengine-mcp-bridge · page 7 Cheat Engine Lua API Reference · fetched 2026-11-16 -->

# Cheat Engine Lua API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AI_Context/CE_LUA_Documentation.md](AI_Context/CE_LUA_Documentation.md)
- [MCP_Server/ce_mcp_bridge.lua](MCP_Server/ce_mcp_bridge.lua)

</details>



This page documents the Cheat Engine Lua global functions, constants, and classes that are directly invoked by `MCP_Server/ce_mcp_bridge.lua`. The primary source for the full CE Lua API is `AI_Context/CE_LUA_Documentation.md`. Only the subset actively used by the bridge is covered in depth here.

- For the MCP tool layer that drives these calls, see [MCP Tool Reference](#6).
- For how the bridge dispatches commands and manages its state, see [Cheat Engine Lua Bridge](#5).
- For the DBVM tool behavior (which maps directly onto the `dbvm_*` functions below), see [DBVM Hypervisor Tools](#6.6).

---

## Command Handler to CE API Mapping

This diagram maps each group of command handler functions in `ce_mcp_bridge.lua` to the CE Lua API functions they invoke.

**CE Lua API Coverage by Command Handler Group**

```mermaid
flowchart LR
    subgraph H["ce_mcp_bridge.lua Command Handlers"]
        h1["cmd_get_process_info<br/>cmd_enum_modules<br/>cmd_get_address_info<br/>cmd_get_symbol_address"]
        h2["cmd_read_memory<br/>cmd_read_integer<br/>cmd_read_string<br/>cmd_read_pointer<br/>cmd_read_pointer_chain"]
        h3["cmd_write_integer<br/>cmd_write_memory<br/>cmd_write_string"]
        h4["cmd_scan_all<br/>cmd_next_scan<br/>cmd_aob_scan<br/>cmd_get_scan_results<br/>cmd_search_string"]
        h5["cmd_disassemble<br/>cmd_get_instruction_info<br/>cmd_analyze_function<br/>cmd_find_function_boundaries"]
        h6["cmd_set_breakpoint<br/>cmd_set_data_breakpoint<br/>cmd_remove_breakpoint<br/>cmd_clear_all_breakpoints"]
        h7["cmd_get_physical_address<br/>cmd_start_dbvm_watch<br/>cmd_stop_dbvm_watch<br/>cmd_poll_dbvm_watch"]
        h8["cmd_dissect_structure<br/>cmd_get_rtti_classname<br/>cmd_generate_signature<br/>cmd_checksum_memory"]
    end
    subgraph A["CE Lua Global API"]
        a1["enumModules()<br/>getOpenedProcessID()<br/>getAddressSafe()<br/>getNameFromAddress()<br/>reinitializeSymbolhandler()"]
        a2["readBytes()<br/>readInteger()<br/>readQword()<br/>readPointer()<br/>readFloat()<br/>readDouble()<br/>readString()"]
        a3["writeBytes()<br/>writeInteger()<br/>writeQword()<br/>writeFloat()<br/>writeDouble()<br/>writeString()"]
        a4["createMemScan()<br/>createFoundList()<br/>AOBScan()"]
        a5["disassemble()<br/>getInstructionSize()<br/>getPreviousOpcode()"]
        a6["debug_setBreakpoint()<br/>debug_removeBreakpoint()<br/>debug_continueFromBreakpoint()"]
        a7["dbk_getPhysicalAddress()<br/>dbvm_watch_writes()<br/>dbvm_watch_reads()<br/>dbvm_watch_retrievelog()<br/>dbvm_watch_disable()"]
        a8["createStructure()<br/>getRTTIClassName()<br/>getUniqueAOB()<br/>md5memory()"]
    end
    h1 --> a1
    h2 --> a2
    h3 --> a3
    h4 --> a4
    h5 --> a5
    h6 --> a6
    h7 --> a7
    h8 --> a8
```

Sources: [MCP_Server/ce_mcp_bridge.lua:2061-2134](), [AI_Context/CE_LUA_Documentation.md:1-200]()

---

## Global Variables

### Process Variable

| Variable | Type | Description |
|---|---|---|
| `process` | `string` | Main module name of the currently attached process. Empty string if no process is open or if the process name is hidden by anti-cheat. |

The bridge checks `(process ~= "" and process)` as a fallback when reporting the process name ([MCP_Server/ce_mcp_bridge.lua:386]()).

### Debug Register Globals

When a breakpoint callback fires, CE populates these globals with the CPU register state at the point of the break. They are readable and writable inside the callback.

**32-bit targets:** `EAX`, `EBX`, `ECX`, `EDX`, `ESI`, `EDI`, `EBP`, `ESP`, `EIP`, `EFLAGS`

**64-bit targets:** `RAX`, `RBX`, `RCX`, `RDX`, `RSI`, `RDI`, `RBP`, `RSP`, `RIP`, `R8`, `R9`, `R10`, `R11`, `R12`, `R13`, `R14`, `R15`, `EFLAGS`

The `captureRegisters()` helper in the bridge reads these globals and serializes them into a table keyed by register name, branching on `targetIs64Bit()` ([MCP_Server/ce_mcp_bridge.lua:71-110]()).

Sources: [AI_Context/CE_LUA_Documentation.md:2-4](), [AI_Context/CE_LUA_Documentation.md:790-793](), [MCP_Server/ce_mcp_bridge.lua:57-110]()

---

## Memory Read Functions

All functions read from the currently attached target process. Addresses may be integers or symbol name strings (CE resolves them via the symbol handler). All functions return `nil` on failure.

| Function | Return | Description |
|---|---|---|
| `readBytes(addr, count, true)` | `{integer,...}` | Returns a 0-indexed Lua table of byte values when the third argument is `true` |
| `readSmallInteger(addr)` | `integer` | 16-bit signed read |
| `readInteger(addr)` | `integer` | 32-bit read |
| `readQword(addr)` | `integer` | 64-bit read |
| `readPointer(addr)` | `integer` | 32/64-bit aware: calls `readQword` on 64-bit targets, `readInteger` on 32-bit |
| `readFloat(addr)` | `number` | IEEE 754 single-precision float |
| `readDouble(addr)` | `number` | IEEE 754 double-precision float |
| `readString(addr, maxlen, wide)` | `string` | Reads until a null terminator; set `wide=true` for UTF-16 (wide char) strings |

`readPointer` is the preferred function in the bridge for any pointer-following operation, removing the need for 32/64-bit branching in pointer chain traversal ([MCP_Server/ce_mcp_bridge.lua:580-589](), [MCP_Server/ce_mcp_bridge.lua:1597-1609]()).

Sources: [AI_Context/CE_LUA_Documentation.md:54-67](), [MCP_Server/ce_mcp_bridge.lua:495-597]()

---

## Memory Write Functions

| Function | Description |
|---|---|
| `writeBytes(addr, {byte,...})` | Writes a Lua table of bytes to the target process |
| `writeByte(addr, value)` | 8-bit write |
| `writeSmallInteger(addr, value)` | 16-bit write |
| `writeInteger(addr, value)` | 32-bit write |
| `writeQword(addr, value)` | 64-bit write |
| `writeFloat(addr, value)` | Single-precision float write |
| `writeDouble(addr, value)` | Double-precision float write |
| `writeString(addr, text, wide)` | Null-terminated string write; `wide=true` for UTF-16 |

All write functions return `true` on success. The bridge wraps every write in `pcall` to catch access violations without crashing the script ([MCP_Server/ce_mcp_bridge.lua:732-753]()).

Sources: [AI_Context/CE_LUA_Documentation.md:57-75](), [MCP_Server/ce_mcp_bridge.lua:724-789]()

---

## Process, Symbol, and Module Functions

| Function | Return | Description |
|---|---|---|
| `getOpenedProcessID()` | `integer` | PID of the attached process; `0` if none |
| `targetIs64Bit()` | `boolean` | `true` if the target is a 64-bit process |
| `enumModules(pid)` | `{Module,...}` | Table of loaded modules. Each entry has `.Name`, `.Address`, `.Size`, `.Is64Bit`, `.PathToFile` |
| `getAddressSafe(symbol)` | `integer` or `nil` | Resolves a symbol name or address expression; returns `nil` if not found (no error raised) |
| `getNameFromAddress(addr, modules, symbols, sections)` | `string` | Converts an address to a symbolic string like `"L2.exe+0x1234"` |
| `getRTTIClassName(addr)` | `string` or `nil` | Reads C++ RTTI metadata from the vtable pointer at `addr`; returns the class name or `nil` |
| `inModule(addr)` | `boolean` | Returns `true` if the address falls within a loaded module |
| `reinitializeSymbolhandler()` | — | Forces CE to re-enumerate modules and reload their symbols |

The bridge always uses `getAddressSafe` rather than `getAddress` to avoid fatal Lua errors on bad or anti-cheat-hidden addresses ([MCP_Server/ce_mcp_bridge.lua:484]()).

When `enumModules()` returns empty (anti-cheat environment), the bridge falls back to `AOBScan("4D 5A 90 00 03 00 00 00")` to detect PE headers by their MZ signature and reads module names from the PE export directory ([MCP_Server/ce_mcp_bridge.lua:327-380]()).

Sources: [AI_Context/CE_LUA_Documentation.md:156-195](), [MCP_Server/ce_mcp_bridge.lua:295-489]()

---

## Memory Scanning API

The scanning API involves two CE objects — `MemScan` and `FoundList` — obtained from factory functions.

### MemScan and FoundList Object Lifecycle

**MemScan / FoundList Lifecycle in serverState**

```mermaid
flowchart TD
    S["cmd_scan_all called"] --> CM["createMemScan()<br/>stored as serverState.scan_memscan"]
    CM --> FS["ms.firstScan(<br/>  scanOption, varType, rtRounded,<br/>  value, nil,<br/>  0, 0x7FFFFFFFFFFFFFFF,<br/>  protection, fsmNotAligned, '1',<br/>  false, false, false, false<br/>)"]
    FS --> WT1["ms.waitTillDone()"]
    WT1 --> CFL["createFoundList(ms)<br/>stored as serverState.scan_foundlist"]
    CFL --> FI["fl.initialize()"]
    FI --> FC["fl.getCount()"]
    FC --> RES["cmd_get_scan_results:<br/>fl.getAddress(i)<br/>fl.getValue(i)"]
    FC --> NS["cmd_next_scan:<br/>fl.destroy() then<br/>ms.nextScan(scanOpt, rtRounded,<br/>  value, nil, false x5)<br/>ms.waitTillDone()"]
    NS --> CFL2["createFoundList(ms) again"]
    CFL2 --> FI
    FC --> STOP["StopMCPBridge / cleanupZombieState:<br/>scan_foundlist.destroy()<br/>scan_memscan.destroy()"]
```

The bridge stores `ms` and `fl` across MCP calls to allow `cmd_next_scan` and `cmd_get_scan_results` to operate on the same session ([MCP_Server/ce_mcp_bridge.lua:651-653]()). Cleanup is handled in `cleanupZombieState()` ([MCP_Server/ce_mcp_bridge.lua:160-168]()).

### Scan Option Constants (`soXxx`)

| Constant | Used when `scan_type` is |
|---|---|
| `soExactValue` | `"exact"` (default) |
| `soIncreasedValue` | `"increased"` |
| `soDecreasedValue` | `"decreased"` |
| `soChanged` | `"changed"` |
| `soUnchanged` | `"unchanged"` |
| `soBiggerThan` | `"bigger"` |
| `soSmallerThan` | `"smaller"` |

### Variable Type Constants (`vtXxx`)

| Constant | Width | Used when `type` parameter is |
|---|---|---|
| `vtByte` | 8-bit | `"byte"` |
| `vtWord` | 16-bit | `"word"` |
| `vtDword` | 32-bit | `"dword"` (default) |
| `vtQword` | 64-bit | `"qword"` |
| `vtSingle` | float | `"float"` |
| `vtDouble` | double | `"double"` |
| `vtString` | string | `"string"` |

### Other Scan Constants

| Constant | Meaning |
|---|---|
| `rtRounded` | Use rounded comparison rather than exact bit equality |
| `fsmNotAligned` | No address alignment constraint |

### AOBScan

`AOBScan(pattern, protection)` scans the attached process for a byte pattern.

- **Pattern format:** space-separated hex bytes, e.g. `"E8 ?? ?? ?? ??"`. Any token that is not a two-digit hex value is treated as a wildcard.
- **Protection flags:** a string like `"+W-C"` (writable, not copy-on-write) or `"+X"` (executable). `*` means "don't care".
- **Return value:** a StringList-like object with `.Count` (integer) and `.getString(i)` (returns hex address string). **Must call `.destroy()` after use.**

The bridge uses `AOBScan` both for `cmd_aob_scan` and as a fallback module enumerator when `enumModules` fails ([MCP_Server/ce_mcp_bridge.lua:603-625](), [MCP_Server/ce_mcp_bridge.lua:424-476]()).

Sources: [AI_Context/CE_LUA_Documentation.md:125](), [AI_Context/CE_LUA_Documentation.md:600-605](), [AI_Context/CE_LUA_Documentation.md:768-783](), [MCP_Server/ce_mcp_bridge.lua:627-722]()

---

## Disassembly Functions

| Function | Return | Description |
|---|---|---|
| `disassemble(addr)` | `string` | Returns `"address - bytes - opcode : extra"` format |
| `getInstructionSize(addr)` | `integer` | Byte count of the instruction at `addr` |
| `getPreviousOpcode(addr)` | `integer` | Estimated address of the preceding instruction (heuristic) |

`disassemble` is called both for building instruction listings ([MCP_Server/ce_mcp_bridge.lua:806-826]()) and from inside DBVM watch result parsing to decode instructions at captured `RIP` values ([MCP_Server/ce_mcp_bridge.lua:2019]()). `getInstructionSize` drives the loop in `cmd_analyze_function` that walks forward through function bodies ([MCP_Server/ce_mcp_bridge.lua:981]()).

Sources: [AI_Context/CE_LUA_Documentation.md:659-663](), [MCP_Server/ce_mcp_bridge.lua:796-855](), [MCP_Server/ce_mcp_bridge.lua:926-1029]()

---

## Structure and Type Analysis

### Structure Object (`createStructure`)

`createStructure(name)` returns a `Structure` object. The bridge creates one named `"MCP_TempStruct"` as a scratch object, uses it, then removes it from the global list ([MCP_Server/ce_mcp_bridge.lua:1440-1478]()).

| Member | Type | Description |
|---|---|---|
| `struct:autoGuess(addr, startOffset, size)` | method | Scans `size` bytes at `addr` and populates the structure with guessed typed elements |
| `struct.Count` | integer | Number of guessed elements |
| `struct.Element[i]` | object | 0-indexed element access |
| `elem.Offset` | integer | Byte offset of this element within the structure |
| `elem.Name` | string | Guessed field name |
| `elem.Vartype` | integer | Variable type constant (`vtByte`, etc.) |
| `elem.Bytesize` | integer | Size in bytes |
| `elem:getValue(baseAddr)` | any | Reads the current value at `baseAddr + elem.Offset` |
| `struct:removeFromGlobalStructureList()` | method | Removes from CE's global structure registry (cleanup) |

Note: `struct:autoGuess(address, offset, size)` is a **method on the Structure object**, distinct from the global function `autoGuess(address)` which only returns a single type guess for one address.

### Type Identification Functions

| Function | Return | Description |
|---|---|---|
| `getRTTIClassName(addr)` | `string` or `nil` | Reads C++ RTTI at the vtable pointer; returns the demangled class name |
| `getUniqueAOB(addr)` | `AOBString, Offset` | Returns a unique byte pattern and the offset within the pattern that corresponds to `addr` |
| `md5memory(addr, size)` | `string` | MD5 hash hex string of the memory region |
| `autoGuess(addr)` | valuetype constant | Global function; CE's heuristic guess of the variable type at a single address |

Sources: [AI_Context/CE_LUA_Documentation.md:166](), [AI_Context/CE_LUA_Documentation.md:187](), [AI_Context/CE_LUA_Documentation.md:384](), [AI_Context/CE_LUA_Documentation.md:583](), [MCP_Server/ce_mcp_bridge.lua:1432-1769]()

---

## Debugger and Breakpoint API

### `debug_setBreakpoint` Signature

```
debug_setBreakpoint(address, size, trigger, method, callbackFn)
```

The bridge always passes `bpmDebugRegister` as the `method` argument, which uses hardware debug registers (DR0–DR3) rather than INT3 software breakpoints. This avoids modifying game memory and is harder for anti-cheat to detect ([MCP_Server/ce_mcp_bridge.lua:1153](), [MCP_Server/ce_mcp_bridge.lua:1211]()).

### Trigger Type Constants

| Constant | Meaning | Bridge Usage |
|---|---|---|
| `bptExecute` | Break when `address` is executed | `cmd_set_breakpoint` (size ignored) |
| `bptWrite` | Break on write to `address` | `cmd_set_data_breakpoint` with `access_type = "w"` |
| `bptAccess` | Break on read or write | `cmd_set_data_breakpoint` with `access_type = "r"` or `"rw"` |

### Breakpoint Method Constants

| Constant | Meaning |
|---|---|
| `bpmDebugRegister` | Use x86/x64 hardware debug registers DR0–DR3. Maximum 4 concurrent breakpoints. |

### Continue Method Constants

| Constant | Meaning |
|---|---|
| `co_run` | Resume execution normally |
| `co_stepinto` | Step into a CALL instruction |
| `co_stepover` | Step over a CALL instruction |

The bridge always passes `co_run` to `debug_continueFromBreakpoint` ([MCP_Server/ce_mcp_bridge.lua:1170](), [MCP_Server/ce_mcp_bridge.lua:1227]()).

### Other Breakpoint Functions

| Function | Description |
|---|---|
| `debug_removeBreakpoint(addr)` | Removes the breakpoint covering `addr` |
| `debug_continueFromBreakpoint(method)` | Must be called from within the breakpoint callback; resumes the stopped thread |

### Breakpoint Callback Contract

The callback passed to `debug_setBreakpoint`:
1. Fires on the CE main thread when the breakpoint is hit.
2. At this point, the debug register globals (`EAX`, `RIP`, etc.) are populated with the thread context.
3. Must call `debug_continueFromBreakpoint(co_run)` and return `1` to suppress the CE debugger UI and continue execution.

The bridge's `captureRegisters()` ([MCP_Server/ce_mcp_bridge.lua:71-110]()) and `captureStack()` ([MCP_Server/ce_mcp_bridge.lua:113-129]()) helpers are called inside these callbacks to build hit records stored in `serverState.breakpoint_hits`.

### Hardware Slot Tracking

The bridge tracks active debug registers in `serverState.hw_bp_slots`, a table indexed 1–4. Setting a fifth breakpoint before clearing one returns an error: `"No free hardware breakpoint slots (max 4 debug registers)"` ([MCP_Server/ce_mcp_bridge.lua:1133-1144]()).

Sources: [AI_Context/CE_LUA_Documentation.md:796-832](), [MCP_Server/ce_mcp_bridge.lua:1119-1300]()

---

## Memory Region API

| Function | Return | Description |
|---|---|---|
| `getMemoryProtection(addr)` | `{r:bool, w:bool, x:bool}` | Returns read/write/execute flags for the page containing `addr` |
| `enumMemoryRegions()` | `{Region,...}` | Returns all memory regions in the process; each has `BaseAddress`, `AllocationBase`, `RegionSize`, `State`, `Protect`, `Type` |

### `enumMemoryRegions` Region Fields

| Field | Type | Description |
|---|---|---|
| `BaseAddress` | integer | Start of the region |
| `RegionSize` | integer | Size in bytes |
| `State` | integer | `0x1000` = committed, `0x2000` = reserved, `0x10000` = free |
| `Protect` | integer | Windows `PAGE_*` protection constant |
| `Type` | integer | Memory type flags |

### Common `Protect` Values

| Value | String | Meaning |
|---|---|---|
| `0x10` | `X` | Execute only |
| `0x20` | `RX` | Read + Execute |
| `0x40` | `RWX` | Read + Write + Execute |
| `0x02` | `R` | Read only |
| `0x04` | `RW` | Read + Write |

The bridge decodes these in `cmd_enum_memory_regions_full` ([MCP_Server/ce_mcp_bridge.lua:1551-1570]()).

Sources: [AI_Context/CE_LUA_Documentation.md:22-23](), [AI_Context/CE_LUA_Documentation.md:125](), [MCP_Server/ce_mcp_bridge.lua:1323-1583]()

---

## DBVM Hypervisor API

These functions require the DBK kernel driver and an active DBVM hypervisor session. See [DBVM Hypervisor Tools](#6.6) for the MCP tool layer built on top of these.

### Prerequisite Check Functions

| Function | Return | Description |
|---|---|---|
| `dbk_initialized()` | `boolean` | `true` if the DBK kernel driver is loaded |
| `dbvm_initialized()` | `boolean` | `true` if the DBVM hypervisor is running |
| `dbvm_initialize()` | — | Attempts to activate DBVM; call only when `dbvm_initialized()` returns `false` |

### Address Translation

| Function | Return | Description |
|---|---|---|
| `dbk_getPhysicalAddress(virtualAddr)` | `integer` | Returns the physical RAM address for a virtual address. Returns `0` or `nil` if the page is not currently resident. |

DBVM monitors physical addresses, so this translation must be performed before starting any watch ([MCP_Server/ce_mcp_bridge.lua:1839-1846]()).

### Watch Functions

| Function | Return | Description |
|---|---|---|
| `dbvm_watch_writes(physAddr, size, options, maxEntries)` | `watch_id` | Begin monitoring writes at the physical address |
| `dbvm_watch_reads(physAddr, size, options, maxEntries)` | `watch_id` | Begin monitoring reads |
| `dbvm_watch_executes(physAddr, size, options, maxEntries)` | `watch_id` | Begin monitoring execution (not available on all CE builds) |
| `dbvm_watch_retrievelog(watch_id)` | `{entry,...}` | Retrieves accumulated log entries without stopping the watch |
| `dbvm_watch_disable(watch_id)` | — | Stops and frees the watch |

Each log entry contains fields `RIP`, `RAX`, `RBX`, `RCX`, `RDX`, `RSI`, `RDI`, `RBP`, `RSP` (integers).

### Options Bitmask

The bridge uses `options = 1 + 2 + 8 = 11` ([MCP_Server/ce_mcp_bridge.lua:1863]()):

| Bit value | Effect |
|---|---|
| `1` | Log multiple accesses, not just the first |
| `2` | Ignore size parameter; log the entire containing page |
| `4` | Include FPU registers in log entries |
| `8` | Include stack pointer context |

### Active Watch Tracking

Active watches are stored in `serverState.active_watches`, keyed by hex virtual address string. Each entry holds `{id, physical, mode, start_time}`. `cleanupZombieState()` calls `dbvm_watch_disable` on all entries when the bridge is stopped or reloaded ([MCP_Server/ce_mcp_bridge.lua:151-157]()).

Sources: [MCP_Server/ce_mcp_bridge.lua:1771-2055](), [MCP_Server/ce_mcp_bridge.lua:136-183]()

---

## Threading and Named Pipe API

The bridge uses CE's threading extensions to decouple blocking pipe I/O (worker thread) from CE API execution (main thread). See [Lua Bridge Threading Model](#2.2) for the architectural context.

**PipeWorker Thread: createThread, createPipe, and synchronize Interactions**

```mermaid
sequenceDiagram
    participant MT as "CE Main Thread (StartMCPBridge)"
    participant WT as "PipeWorker Thread"
    participant P as "Pipe Object (createPipe)"
    MT->>WT: "createThread(PipeWorker)"
    WT->>P: "createPipe(PIPE_NAME, 65536, 65536)"
    WT->>P: "pipe.acceptConnection() — blocking"
    Note over WT,P: "Waits until Python client connects"
    P-->>WT: "pipe.Connected == true"
    loop "per JSON-RPC request"
        WT->>P: "pipe.readBytes(4) — 4-byte LE length header"
        P-->>WT: "length header bytes"
        WT->>P: "pipe.readString(len) — JSON payload"
        P-->>WT: "JSON string"
        WT->>MT: "thread.synchronize(fn)"
        Note over MT: "executeCommand(payload) runs here"
        MT-->>WT: "JSON response string"
        WT->>P: "pipe.writeBytes({b1,b2,b3,b4})"
        WT->>P: "pipe.writeString(response)"
    end
    Note over MT: "StopMCPBridge() called"
    MT->>WT: "serverState.workerThread.terminate()"
    MT->>P: "serverState.workerPipe.destroy()"
    Note over WT: "thread.Terminated == true — loop exits"
```

### Threading Functions

| Function / Property | Description |
|---|---|
| `createThread(fn)` | Spawns a background OS thread; calls `fn(thread)` where `thread` is the thread handle passed as first argument |
| `thread.synchronize(fn)` | Executes `fn` on the CE main thread, blocking the worker thread until it completes. Used to safely call CE API functions. |
| `thread.terminate()` | Signals the thread to stop; sets `thread.Terminated = true` |
| `thread.Terminated` | `boolean`; the `PipeWorker` `while` loop checks this on each iteration |
| `sleep(ms)` | Pauses the calling thread for `ms` milliseconds; used between reconnection attempts |
| `synchronize(fn, ...)` | Global alternative to `thread.synchronize`; calls `fn` from the main thread |

### Named Pipe Functions

These are CE-specific Lua extensions for Windows named pipe server objects:

| Function / Property | Description |
|---|---|
| `createPipe(name, readBufSize, writeBufSize)` | Creates a named pipe server. The pipe name becomes `\\.\pipe\<name>`. Returns a pipe object. |
| `pipe.acceptConnection()` | Blocking call; waits for a client to connect to the pipe |
| `pipe.Connected` | `boolean`; `true` while a client is connected |
| `pipe.readBytes(count)` | Blocking read; returns a Lua table of `count` bytes |
| `pipe.readString(len)` | Reads exactly `len` bytes as a string |
| `pipe.writeBytes({...})` | Writes a byte table to the pipe |
| `pipe.writeString(str)` | Writes a string to the pipe |
| `pipe.destroy()` | Closes and frees the pipe. Also unblocks any pending `readBytes` or `acceptConnection`. |

The current pipe object is stored in `serverState.workerPipe` so that `StopMCPBridge()` can call `pipe.destroy()` to interrupt a blocking worker thread ([MCP_Server/ce_mcp_bridge.lua:2276-2279]()).

Sources: [AI_Context/CE_LUA_Documentation.md:396](), [AI_Context/CE_LUA_Documentation.md:497-499](), [MCP_Server/ce_mcp_bridge.lua:2169-2264](), [MCP_Server/ce_mcp_bridge.lua:2270-2316]()

---

## Utility Functions

| Function | Return | Description |
|---|---|---|
| `autoAssemble(script)` | `success, disableInfo` | Executes a CE Auto Assembler script. `disableInfo` contains alloc and symbol tables. |
| `createStringlist()` | `StringList` | Creates a string list object with `.Count`, `[]` index access, and `.destroy()` |
| `getThreadlist(list)` | — | Fills a `StringList` with hex thread IDs of all threads in the attached process |
| `loadstring(code)` | `fn, err` | Standard Lua; compiles a string to a function. Returns `nil, errormsg` on syntax error. |
| `md5memory(addr, size)` | `string` | Hex MD5 hash of the memory region at `addr` for `size` bytes |
| `pcall(fn, ...)` | `ok, result` | Standard Lua protected call; returns `false, errormsg` on error instead of raising |
| `print(msg)` | — | Outputs to the CE Lua console |
| `os.time()` | `integer` | Current Unix timestamp; used for breakpoint hit timestamps |

The `cmd_evaluate_lua` handler uses `loadstring` + `pcall` to safely execute arbitrary Lua within the CE process ([MCP_Server/ce_mcp_bridge.lua:1306-1317]()). The `cmd_get_thread_list` handler uses `createStringlist()` + `getThreadlist(list)` then iterates with `list.Count` and `list[i]` ([MCP_Server/ce_mcp_bridge.lua:1483-1502]()).

Sources: [AI_Context/CE_LUA_Documentation.md:214-216](), [AI_Context/CE_LUA_Documentation.md:396](), [AI_Context/CE_LUA_Documentation.md:1127-1129](), [AI_Context/CE_LUA_Documentation.md:404](), [MCP_Server/ce_mcp_bridge.lua:1304-1532]()

---

