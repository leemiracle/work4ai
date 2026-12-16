<!-- source: DeepWiki mcp.deepwiki.com · repo Wasdubya/x64dbgMCP · extra page MCP Tool Reference · fetched 2026-11-16 -->

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/x64dbg.py](src/x64dbg.py)

</details>



The `x64dbg.py` module serves as the Python MCP server, exporting over 40 tools decorated with `@mcp.tool()`. These tools act as a high-level abstraction over the x64dbg HTTP API, providing type-safe parameters, automated JSON parsing, and detailed docstrings to guide LLM agents through debugging workflows.

## Tool Execution Architecture

Tools in `x64dbg.py` follow a consistent pattern: they receive parameters from the MCP client, perform data normalization (e.g., converting string addresses to integers), and dispatch requests to the C++ plugin via `safe_get` or `safe_post` helpers.

### Tool Invocation Flow
The following diagram illustrates how a natural language request from a user is transformed into a specific code entity execution within the x64dbg environment.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    User["User Prompt: 'Show me registers'"] --> MCP_Client["MCP Client (e.g. Claude Desktop)"]
    MCP_Client --> Server["x64dbg.py (FastMCP Server)"]
    
    subgraph Python_Space ["Python Space (x64dbg.py)"]
        Server --> Registry["_get_mcp_tools_registry()"]
        Registry --> Invoke["_invoke_tool_by_name('GetRegisters', args)"]
        Invoke --> ToolFunc["GetRegisters() Tool"]
        ToolFunc --> SafeGet["safe_get('/registers')"]
    end

    subgraph CPP_Space ["C++ Space (MCPx64dbg.dp64)"]
        SafeGet --> HTTP["Winsock HTTP Server"]
        HTTP --> Handler["request_handler()"]
        Handler --> SDK["DbgGetRegDump() (x64dbg SDK)"]
    end
    
    SDK --> Result["JSON Register Data"]
    Result --> User
```
Sources: [src/x64dbg.py:79-95](), [src/x64dbg.py:119-148](), [src/x64dbg.py:29-51]()

## Execution Control

These tools manage the debuggee's execution state, allowing the agent to navigate through the code.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `Run` | None | `/run` | Resume execution (F9). |
| `Pause` | None | `/pause` | Pause execution (F12). |
| `StepInto` | None | `/stepinto` | Single step into instructions (F7). |
| `StepOver` | None | `/stepover` | Single step over calls (F8). |
| `RunToUserCode` | None | `/runtouser` | Execute until user-space code is reached (Alt+F9). |
| `ExecCommand` | `cmd`, `offset`, `limit` | `/cmd` | Execute any x64dbg command. Supports Reference View pagination. |

Sources: [src/x64dbg.py:173-193]()

## Registers and Flags

Tools for inspecting and modifying the CPU state.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `GetRegisters` | None | `/registers` | Returns all general-purpose, segment, and instruction pointer registers. |
| `SetRegister` | `reg`, `value` | `/setregister` | Sets a specific register (e.g., `rax`) to a value. |
| `GetFlags` | None | `/flags` | Returns the state of CPU flags (EFLAGS/RFLAGS). |

**Data Flow: Register Access**
```mermaid
sequenceDiagram
    participant Agent as LLM Agent
    participant Py as x64dbg.py
    participant Pl as MCPx64dbg Plugin
    
    Agent->>Py: Call GetRegisters()
    Py->>Pl: GET /registers
    Note over Pl: Calls DbgGetRegDump()
    Pl-->>Py: HTTP 200 { "rax": "0x1", ... }
    Py-->>Agent: JSON Object
```
Sources: [src/x64dbg.py:29-51]()

## Memory and Disassembly

Tools for reading/writing process memory and interpreting machine code.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `ReadMemory` | `address`, `size` | `/readmem` | Reads hex data from a specific address. |
| `WriteMemory` | `address`, `data` | `/writemem` | Writes hex data to a specific address. |
| `GetDisassembly` | `address`, `count` | `/disasm` | Returns disassembled instructions starting at `address`. |
| `GetModules` | None | `/modules` | Lists all loaded modules, their base addresses, and sizes. |
| `FindPattern` | `pattern` | `/findpattern` | Searches memory for a specific byte pattern or string. |

Sources: [src/x64dbg.py:53-76]()

## Breakpoints and Symbols

Management of software/hardware breakpoints and symbol resolution.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `SetBreakpoint` | `address` | `/setbp` | Sets a software breakpoint at the target address. |
| `DeleteBreakpoint` | `address` | `/delbp` | Removes a breakpoint. |
| `GetBreakpoints` | None | `/breakpoints` | Lists all currently active breakpoints. |
| `ResolveSymbol` | `symbol` | `/resolve` | Converts a symbol name (e.g., `ntdll.dll:NtCreateFile`) to an address. |
| `GetSymbols` | `module` | `/symbols` | Lists all exported symbols for a specific module. |

Sources: [src/x64dbg.py:119-148]()

## Stack and Flow Analysis

Tools for inspecting the call stack and cross-references.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `GetStack` | `count` | `/stack` | Returns the top `count` entries of the stack. |
| `GetCallStack` | None | `/callstack` | Returns a backtrace of the current thread. |
| `GetXrefs` | `address` | `/xrefs` | Returns addresses that reference the specified target address. |

Sources: [src/x64dbg.py:29-51]()

## Labels, Comments, and Patches

Tools for manipulating user-defined metadata and binary patches.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `SetLabel` | `address`, `text` | `/setlabel` | Assigns a label to an address. |
| `SetComment` | `address`, `text` | `/setcomment` | Adds a comment to the disassembly at `address`. |
| `GetPatches` | None | `/patches` | Returns a list of all active memory patches. |

Sources: [src/x64dbg.py:53-76]()

## System Handles and Network

Advanced inspection of OS-level objects.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `GetHandles` | None | `/handles` | Lists open handles in the debugged process (Files, Keys, etc.). |
| `GetTCPConnections`| None | `/tcp` | Lists active network connections owned by the process. |

## Internal Registry Logic

The Python server uses a heuristic to discover which functions to expose as tools. It scans the global namespace for callables starting with an uppercase letter.

```python
def _get_mcp_tools_registry() -> Dict[str, Callable[..., Any]]:
    registry: Dict[str, Callable[..., Any]] = {}
    for name, obj in globals().items():
        if not name or not name[0].isupper():
            continue
        if callable(obj):
            # ... validation ...
            registry[name] = obj
    return registry
```
Sources: [src/x64dbg.py:79-95]()

When a tool is invoked via `_invoke_tool_by_name`, the server performs automatic type coercion for `bool` and `int` annotations, allowing the LLM to provide string-based inputs that are correctly translated for the underlying API calls.
Sources: [src/x64dbg.py:119-148]()

---

