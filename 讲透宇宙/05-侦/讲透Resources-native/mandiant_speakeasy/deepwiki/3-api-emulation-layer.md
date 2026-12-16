<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 3 API Emulation Layer · fetched 2026-11-16 -->

# API Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/__init__.py](speakeasy/winenv/api/kernelmode/__init__.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [speakeasy/winenv/api/usermode/__init__.py](speakeasy/winenv/api/usermode/__init__.py)
- [speakeasy/winenv/api/winapi.py](speakeasy/winenv/api/winapi.py)
- [tests/test_dlls.py](tests/test_dlls.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_get_proc_address.py](tests/test_get_proc_address.py)
- [tests/test_module_name_normalization.py](tests/test_module_name_normalization.py)

</details>



## Purpose and Scope

This page documents the API emulation layer, which provides Windows API emulation for both user-mode and kernel-mode code. This includes the import address table (IAT) patching mechanism, API call interception, and the base handler architecture.

For details on specific API modules (kernel32, ntdll, etc.), see the child pages: [Kernel32 API Handler](#3.1), [C Runtime and System APIs](#3.2), [User32 API Handler](#3.3), [Ntdll API Handler](#3.4), and [Kernel-Mode API Handlers](#3.5).

For information on the hook system more broadly, see [Hooking and Instrumentation](#2.5).

---

## System Overview

The API emulation layer operates by patching the Import Address Table (IAT) of PE files with sentinel values that trigger invalid memory access hooks. When emulated code attempts to call an imported function, the sentinel address triggers a hook, allowing Speakeasy to intercept the call, look up the target API, and dispatch it to the appropriate handler.

### Key Components

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `ApiHandler` | [speakeasy/winenv/api/api.py:18-212]() | Base class for all API handlers, provides utility methods |
| `WindowsApi` | [speakeasy/winenv/api/winapi.py:29-84]() | Manager class that loads and dispatches to specific API handlers |
| `_PeParser` | [speakeasy/windows/common.py:179-409]() | Parses PE files and patches import tables with sentinels |
| `WindowsEmulator` | [speakeasy/windows/winemu.py:45-1868]() | Manages import table and handles API dispatch |
| `IMPORT_HOOK_ADDR` | [speakeasy/windows/common.py:31]() | Starting address for sentinel values (0xFEEDFACE) |

**Sources:** [speakeasy/winenv/api/api.py:1-212](), [speakeasy/winenv/api/winapi.py:1-84](), [speakeasy/windows/common.py:1-409](), [speakeasy/windows/winemu.py:1-1868]()

---

## Import Address Table Patching

### Sentinel Mechanism

Import tables are patched with sequential sentinel values starting from `0xFEEDFACE`. Each sentinel maps to a `(dll_name, func_name)` tuple, stored in the `import_table` dictionary.

```mermaid
flowchart TB
    subgraph "PE Loading"
        PE["PE File on Disk"]
        PARSE["_PeParser<br/>Parse PE Structure"]
        IMPORTS["Extract Import Table<br/>{addr: (dll, func)}"]
    end
    
    subgraph "Sentinel Allocation"
        SENTINEL["Allocate Sentinel<br/>_alloc_sentinel()"]
        IMPTBL["import_table dict<br/>{sentinel: (dll, func)}"]
        NEXT["_next_sentinel<br/>Starts at 0xFEEDFACE"]
    end
    
    subgraph "IAT Patching"
        IAT["IAT Entry at addr"]
        PATCH["Write sentinel to IAT<br/>mapped_image[offset] = sentinel"]
        MAPPED["Patched PE in Memory"]
    end
    
    PE --> PARSE
    PARSE --> IMPORTS
    IMPORTS --> SENTINEL
    NEXT --> SENTINEL
    SENTINEL --> IMPTBL
    SENTINEL --> PATCH
    IAT --> PATCH
    PATCH --> MAPPED
    
    style SENTINEL fill:#f9f9f9
    style IMPTBL fill:#f9f9f9
    style PATCH fill:#f9f9f9
```

**Figure 1: Import Table Patching Process**

### Implementation Details

The `_PeParser` class patches imports during PE loading:

```python
# From _PeParser._patch_imports() in speakeasy/windows/common.py
for addr, imp in self.imports.items():
    tmp = bytearray(self.mapped_image)
    offset = addr - self.base
    tmp[offset : offset + self.ptr_size] = self.imp_id.to_bytes(self.ptr_size, "little")
    self.mapped_image = bytes(tmp)
    
    self.import_table.update({self.imp_id: imp})
    self.imp_id += self.imp_step
```

Each sentinel is allocated sequentially by the emulator:

```python
# From WindowsEmulator._alloc_sentinel() in speakeasy/windows/winemu.py
def _alloc_sentinel(self):
    addr = self._next_sentinel
    self._next_sentinel += self.get_ptr_size()
    return addr
```

**Sources:** [speakeasy/windows/common.py:324-343](), [speakeasy/windows/winemu.py:824-827](), [speakeasy/windows/winemu.py:98]()

---

## API Interception and Dispatch Flow

### Interception Mechanism

When emulated code calls an imported function, it fetches the IAT entry containing the sentinel value and attempts to execute code at that address. Since the sentinel is not mapped memory, this triggers an invalid memory access hook.

```mermaid
sequenceDiagram
    participant CODE as "Emulated Code"
    participant IAT as "Import Address Table"
    participant UC as "Unicorn Engine"
    participant HOOK as "Invalid Memory Hook"
    participant LOOKUP as "Import Table Lookup"
    participant DISPATCH as "API Dispatcher"
    participant HANDLER as "API Handler"
    
    CODE->>IAT: Fetch import entry
    IAT-->>CODE: Return sentinel (0xFEEDFACE+)
    CODE->>UC: Execute at sentinel address
    UC->>HOOK: Trigger invalid memory access
    HOOK->>LOOKUP: Look up sentinel in import_table
    LOOKUP-->>HOOK: Return (dll_name, func_name)
    HOOK->>DISPATCH: Dispatch API call
    DISPATCH->>HANDLER: Call handler.func_name(emu, argv, ctx)
    HANDLER-->>DISPATCH: Return result
    DISPATCH-->>CODE: Set return value, resume
```

**Figure 2: API Call Interception Sequence**

**Sources:** [speakeasy/windows/winemu.py:204-210](), [speakeasy/binemu.py:822-852]()

---

## ApiHandler Base Class

The `ApiHandler` class [speakeasy/winenv/api/api.py:18-212]() provides the foundation for all API emulation modules. It handles the registration of emulated functions and provides helper methods for interacting with the emulated environment.

### Handler Registration

Speakeasy uses an automated loading mechanism to discover API handlers:

```python
# From speakeasy/winenv/api/winapi.py:13-23
def autoload_api_handlers():
    api_handlers = []
    # ... iterates modules in usermode and kernelmode ...
    for clsname, clsobj in inspect.getmembers(modobj, inspect.isclass):
        if clsobj is not api.ApiHandler and issubclass(clsobj, api.ApiHandler):
            api_handlers.append((clsobj.name, clsobj))
    return tuple(api_handlers)
```

```mermaid
classDiagram
    class ApiHandler {
        +str name
        +dict funcs
        +dict data
        +Emulator emu
        +int ptr_size
        +apihook(impname, argc, conv, ordinal) decorator
        +impdata(impname) decorator
        +__init__(emu)
    }
    
    class Ntoskrnl {
        +name = "ntoskrnl"
        +ObfDereferenceObject()
        +ZwClose()
        +DbgPrint()
    }
    
    ApiHandler <|-- Ntoskrnl
```

**Figure 3: ApiHandler Class Hierarchy**

### Function Decoration

Methods are marked as API implementations using the `@apihook` decorator [speakeasy/winenv/api/api.py:25-34]():

```python
# From speakeasy/winenv/api/kernelmode/ntoskrnl.py:114-115
@apihook("ZwClose", argc=1)
def ZwClose(self, emu, argv, ctx: api.ApiContext = None):
    # ... implementation ...
```

The decorator stores metadata in the function's `__apihook__` attribute, which is processed during handler initialization [speakeasy/winenv/api/api.py:66-78]().

**Sources:** [speakeasy/winenv/api/api.py:18-112](), [speakeasy/winenv/api/winapi.py:13-26](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:22-125]()

### Utility Method Categories

The `ApiHandler` base class provides a standard interface for handlers to interact with the core emulator:

| Category | Methods | Purpose |
|----------|---------|---------|
| **Memory Access** | `mem_read`, `mem_write`, `mem_alloc`, `mem_free`, `mem_cast` | Basic memory operations [speakeasy/winenv/api/api.py:146-158]() |
| **String Handling** | `read_ansi_string`, `read_unicode_string`, `write_wide_string` | Helpers for Windows string types [speakeasy/winenv/api/api.py:169-198]() |
| **Execution** | `queue_run` | Schedules new execution contexts (threads/callbacks) [speakeasy/winenv/api/api.py:200-212]() |
| **Allocation** | `heap_alloc`, `pool_alloc` | Wrappers for OS-specific allocators [speakeasy/winenv/api/api.py:140-144]() |

**Sources:** [speakeasy/winenv/api/api.py:114-212]()

---

## Behavioral Profiling

Handlers are responsible for reporting high-level events to the `Profiler` [speakeasy/profiler.py:133-152](). When an API is intercepted, the emulator records an `ApiEvent` containing the function name, arguments, and return value.

```python
# From speakeasy/profiler.py:227-231
def record_api_event(self, run, pos: TracePosition, name, ret, argv):
    """
    Log a call to an OS API. This includes arguments, return address, and return value
    """
    run.num_apis += 1
    # ...
```

Specific handlers may also trigger specialized events like `FILE_OPEN` or `REG_WRITE` [speakeasy/profiler_events.py:12-29]() to provide granular behavioral analysis.

**Sources:** [speakeasy/profiler.py:133-234](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:16-17]()

---

## Summary

The API emulation layer provides transparent interception of Windows API calls through:

1. **IAT Patching**: Sentinel values (0xFEEDFACE+) replace import addresses.
2. **Invalid Memory Hook**: Sentinel access triggers interception via the Unicorn engine.
3. **Import Table Lookup**: Maps sentinel back to the original DLL and function name.
4. **Handler Dispatch**: `WindowsApi` [speakeasy/winenv/api/winapi.py:29]() routes calls to the correct `ApiHandler`.
5. **Event Profiling**: Intercepted calls are recorded by the `Profiler` for report generation.

This architecture allows Speakeasy to emulate complex OS behaviors while maintaining a clean separation between the CPU emulation and the Windows environment logic.

**Sources:** [speakeasy/winenv/api/api.py:18-212](), [speakeasy/winenv/api/winapi.py:29-84](), [speakeasy/windows/winemu.py:45-210](), [speakeasy/profiler.py:133-234]()

---

