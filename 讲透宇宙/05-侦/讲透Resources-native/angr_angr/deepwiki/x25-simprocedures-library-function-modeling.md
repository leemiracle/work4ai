<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page SimProcedures: Library Function Modeling · fetched 2026-11-16 -->

# SimProcedures: Library Function Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/__init__.py](angr/analyses/cfg/__init__.py)
- [angr/analyses/purity/engine.py](angr/analyses/purity/engine.py)
- [angr/engines/ail/engine_light.py](angr/engines/ail/engine_light.py)
- [angr/misc/autoimport.py](angr/misc/autoimport.py)
- [angr/procedures/definitions/__init__.py](angr/procedures/definitions/__init__.py)
- [angr/procedures/definitions/cgc.py](angr/procedures/definitions/cgc.py)
- [angr/procedures/definitions/glibc_decls.txt](angr/procedures/definitions/glibc_decls.txt)
- [angr/procedures/definitions/gnulib.py](angr/procedures/definitions/gnulib.py)
- [angr/procedures/definitions/libstdcpp.py](angr/procedures/definitions/libstdcpp.py)
- [angr/procedures/definitions/linux_kernel.py](angr/procedures/definitions/linux_kernel.py)
- [angr/procedures/definitions/linux_loader.py](angr/procedures/definitions/linux_loader.py)
- [angr/procedures/definitions/parse_glibc.py](angr/procedures/definitions/parse_glibc.py)
- [angr/procedures/definitions/parse_syscalls_from_local_system.py](angr/procedures/definitions/parse_syscalls_from_local_system.py)
- [angr/procedures/definitions/parse_win32json.py](angr/procedures/definitions/parse_win32json.py)
- [angr/procedures/gnulib/__init__.py](angr/procedures/gnulib/__init__.py)
- [angr/procedures/gnulib/xalloc_die.py](angr/procedures/gnulib/xalloc_die.py)
- [angr/procedures/gnulib/xstrtol_fatal.py](angr/procedures/gnulib/xstrtol_fatal.py)
- [angr/procedures/libc/atoi.py](angr/procedures/libc/atoi.py)
- [angr/procedures/libc/fflush.py](angr/procedures/libc/fflush.py)
- [angr/procedures/libc/fgetc.py](angr/procedures/libc/fgetc.py)
- [angr/procedures/libc/fscanf.py](angr/procedures/libc/fscanf.py)
- [angr/procedures/libc/getchar.py](angr/procedures/libc/getchar.py)
- [angr/procedures/libc/memcmp.py](angr/procedures/libc/memcmp.py)
- [angr/procedures/libc/memcpy.py](angr/procedures/libc/memcpy.py)
- [angr/procedures/libc/memset.py](angr/procedures/libc/memset.py)
- [angr/procedures/libc/puts.py](angr/procedures/libc/puts.py)
- [angr/procedures/libc/scanf.py](angr/procedures/libc/scanf.py)
- [angr/procedures/libc/sscanf.py](angr/procedures/libc/sscanf.py)
- [angr/procedures/libc/strcat.py](angr/procedures/libc/strcat.py)
- [angr/procedures/libc/system.py](angr/procedures/libc/system.py)
- [angr/procedures/libstdcpp/__init__.py](angr/procedures/libstdcpp/__init__.py)
- [angr/procedures/libstdcpp/std____throw_length_error.py](angr/procedures/libstdcpp/std____throw_length_error.py)
- [angr/procedures/libstdcpp/std____throw_logic_error.py](angr/procedures/libstdcpp/std____throw_logic_error.py)
- [angr/procedures/libstdcpp/std__terminate.py](angr/procedures/libstdcpp/std__terminate.py)
- [angr/procedures/procedure_dict.py](angr/procedures/procedure_dict.py)
- [angr/procedures/stubs/format_parser.py](angr/procedures/stubs/format_parser.py)
- [angr/procedures/win32/ExitProcess.py](angr/procedures/win32/ExitProcess.py)
- [angr/procedures/win32/GetModuleHandle.py](angr/procedures/win32/GetModuleHandle.py)
- [angr/procedures/win32/VirtualAlloc.py](angr/procedures/win32/VirtualAlloc.py)
- [angr/procedures/win32/VirtualProtect.py](angr/procedures/win32/VirtualProtect.py)
- [angr/procedures/win32/dynamic_loading.py](angr/procedures/win32/dynamic_loading.py)
- [angr/procedures/win32/system_paths.py](angr/procedures/win32/system_paths.py)
- [angr/procedures/win_user32/__init__.py](angr/procedures/win_user32/__init__.py)
- [angr/procedures/win_user32/chars.py](angr/procedures/win_user32/chars.py)
- [angr/procedures/win_user32/messagebox.py](angr/procedures/win_user32/messagebox.py)
- [angr/sim_procedure.py](angr/sim_procedure.py)
- [tests/sim/test_ail_exec.py](tests/sim/test_ail_exec.py)
- [tests/types/test_simtypefunction.py](tests/types/test_simtypefunction.py)

</details>



## Purpose and Scope

SimProcedures provide symbolic summaries of library functions, allowing angr to model the behavior of external functions without needing to analyze their binary implementations. When a binary calls functions like `malloc`, `printf`, or `memset`, SimProcedures replace these calls with Python-based implementations that manipulate symbolic state. This page documents the `SimProcedure` class, the registration and hooking mechanism, and the `SimLibrary` infrastructure used for symbol resolution.

For information about function prototypes and calling conventions, see [Calling Conventions (SimCC)](4.3.2). For execution engine integration, see [Execution Engines](5.3).

## Overview

A `SimProcedure` is a Python class that describes a procedure to run on a `SimState` [angr/sim_procedure.py:35-37](). It serves two primary purposes:
1.  **Library function modeling**: Providing symbolic semantics for standard library functions (libc, kernel32.dll, etc.).
2.  **User instrumentation**: Allowing users to hook arbitrary code locations with custom logic.

The system automatically resolves import symbols during binary loading and replaces them with appropriate SimProcedures. Users can also manually hook addresses or symbols for instrumentation.

**SimProcedure Hook Architecture**

```mermaid
graph TB
    subgraph "Project Initialization"
        Loader["CLE Loader<br/>Binary Loading"]
        RegisterObj["_register_object()<br/>Symbol Resolution"]
    end
    
    subgraph "SimProcedure Storage"
        SimProcDict["_sim_procedures: dict<br/>{addr → SimProcedure}"]
    end
    
    subgraph "Hook Registration"
        Hook["hook(addr, proc)<br/>Manual Hook"]
        HookSymbol["hook_symbol(name, proc)<br/>Symbol Hook"]
        AutoReg["Automatic Registration<br/>During Load"]
    end
    
    subgraph "Hook Execution"
        Snippet["factory.snippet(addr)<br/>Code Node Generation"]
        HookNode["HookNode<br/>Procedure Wrapper"]
        ProcEngine["ProcedureEngine<br/>Execution"]
    end
    
    subgraph "SimLibrary Infrastructure"
        SimLibs["SIM_LIBRARIES<br/>{lib_name → [SimLibrary]}"]
        SimProcs["SIM_PROCEDURES<br/>{category → {name → class}}"]
        GetProc["SimLibrary.get()<br/>Retrieve Procedure"]
    end
    
    Loader --> RegisterObj
    RegisterObj --> SimLibs
    SimLibs --> GetProc
    GetProc --> AutoReg
    
    Hook --> SimProcDict
    HookSymbol --> Hook
    AutoReg --> Hook
    
    Snippet --> SimProcDict
    SimProcDict --> HookNode
    HookNode --> ProcEngine
```

Sources: [angr/sim_procedure.py:35-115](), [angr/procedures/definitions/__init__.py:28-31](), [angr/procedures/procedure_dict.py:13-34]()

## The SimProcedure Class

The `SimProcedure` class is the base for all function models. It tracks metadata such as the calling convention (`cc`), the function prototype, and whether the function returns [angr/sim_procedure.py:44-58]().

### Key Attributes and Flags

| Attribute | Description |
|-----------|-------------|
| `NO_RET` | Set to `True` if control flow never returns (e.g., `exit`) [angr/sim_procedure.py:61](). |
| `ADDS_EXITS` | Set to `True` if the procedure performs custom control flow (not just returning) [angr/sim_procedure.py:64](). |
| `IS_FUNCTION` | Boolean indicating if this procedure simulates a function (default `True`) [angr/sim_procedure.py:65](). |
| `state` | The `SimState` being mutated during execution [angr/sim_procedure.py:100](). |
| `arguments` | Function arguments deserialized from the state via the calling convention [angr/sim_procedure.py:102](). |

### Implementation Pattern

Developers implement a SimProcedure by subclassing and overriding the `run()` method [angr/sim_procedure.py:39-40]().

```python
class memset(angr.SimProcedure):
    def run(self, dst_addr, char, num):
        # Implementation logic using self.state
        # ...
        return dst_addr
```
Sources: [angr/procedures/libc/memset.py:11-41](), [angr/sim_procedure.py:119-146]()

## SimLibraries and Type Collections

Angr organizes SimProcedures and their associated metadata using `SimLibrary` and `SimTypeCollection` objects.

### SimTypeCollection
A `SimTypeCollection` acts as a repository for type definitions, often loaded from JSON or parsed from C headers [angr/procedures/definitions/__init__.py:32-40]().
- **`get(name)`**: Retrieves a `SimType` by name [angr/procedures/definitions/__init__.py:60-68]().
- **`add(name, t)`**: Adds a new type to the collection [angr/procedures/definitions/__init__.py:50-56]().

### SimLibrary
A `SimLibrary` describes a dynamic library's API, including its functions, non-returning status, and default calling conventions [angr/procedures/definitions/__init__.py:131-142]().
- **`procedures`**: A mapping of function names to `SimProcedure` classes [angr/procedures/definitions/__init__.py:146]().
- **`prototypes`**: A mapping of function names to `SimTypeFunction` objects [angr/procedures/definitions/__init__.py:148]().
- **`non_returning`**: A set of function names that do not return [angr/procedures/definitions/__init__.py:147]().

Sources: [angr/procedures/definitions/__init__.py:32-126](), [angr/procedures/definitions/__init__.py:131-176]()

## Automatic Symbol Resolution

During project initialization, angr's loader identifies imported symbols. The framework then attempts to "hook" these symbols with SimProcedures by searching through `SIM_LIBRARIES`.

**Library Resolution Logic**

```mermaid
graph LR
    subgraph "Registry"
        SimProcs["SIM_PROCEDURES<br/>Global Dict"]
        AutoImp["auto_import_packages()<br/>Dynamic Discovery"]
    end
    
    subgraph "Resolution"
        GetItem["_SimProcedures.__getitem__"]
        Filter["filter_module()<br/>Subclass Check"]
    end
    
    AutoImp --> SimProcs
    SimProcs --> GetItem
    Filter -->|Is SimProcedure| SimProcs
```

Sources: [angr/procedures/procedure_dict.py:13-34](), [angr/misc/autoimport.py:12-37]()

### SimProcedure Discovery
Angr uses `autoimport` to scan the `angr.procedures` package. It groups discovered classes by their package name (e.g., `libc`, `posix`) and stores them in the `SIM_PROCEDURES` dictionary [angr/procedures/procedure_dict.py:13-28](). If a class defines `ALT_NAMES`, it is registered under multiple keys [angr/procedures/procedure_dict.py:29-31]().

## Specialized Modeling: Format Strings

Functions like `printf` and `scanf` require complex modeling due to variadic arguments and format specifiers. Angr provides a `FormatString` parser to handle these [angr/procedures/stubs/format_parser.py:21-28]().

### Scanf Parsing Logic
The `interpret` method in `FormatString` implements `scanf` logic by:
1. Extracting data from a file descriptor or memory [angr/procedures/stubs/format_parser.py:117-128]().
2. Creating symbolic variables for parsed values (e.g., `scanf_%s`) [angr/procedures/stubs/format_parser.py:161-163]().
3. Applying constraints to the state to ensure the symbolic data matches the format (e.g., ensuring no delimiters in a string) [angr/procedures/stubs/format_parser.py:141-142]().

Example implementation in `fscanf`:
```python
class fscanf(ScanfFormatParser):
    def run(self, file_ptr, fmt):
        # ... resolve fd ...
        fmt_str = self._parse(fmt)
        return fmt_str.interpret(self.va_arg, simfd=simfd)
```
Sources: [angr/procedures/stubs/format_parser.py:117-165](), [angr/procedures/libc/fscanf.py:7-21]()

## AIL Execution and SimProcedures

SimProcedures are not limited to VEX-based symbolic execution; they are also integrated into the AIL (Angr Intermediate Language) execution engine.

### SimEngineAILSimState
The AIL engine (`SimEngineAILSimState`) uses SimProcedures to handle calls within decompiled or lifted AIL code [angr/engines/ail/engine_light.py:34-46]().
- **Argument Handoff**: When entering a function, the engine processes `passed_args` from the `AILCallStack` and assigns them to virtual variables [angr/engines/ail/engine_light.py:54-70]().
- **Call State Setup**: `ail_call_state` initializes a `SimState` specifically for AIL execution, setting up the `AILCallStack` and registering the `lifter` [angr/engines/ail/setup.py:19-57]().

**AIL Execution Data Flow**

```mermaid
graph TD
    subgraph "State Setup"
        AILState["ail_call_state()"]
        Stack["AILCallStack"]
    end
    
    subgraph "Engine Processing"
        Engine["SimEngineAILSimState"]
        Process["process()"]
        Assign["_do_assign()"]
    end
    
    subgraph "SimProcedure Bridge"
        CallExpr["CallExpression"]
        CCall["VEXCCallExpression"]
    end
    
    AILState --> Stack
    Stack --> Engine
    Engine --> Process
    Process -->|Entry Args| Assign
    Process -->|VEX CC| CCall
```

Sources: [angr/engines/ail/engine_light.py:48-80](), [angr/engines/ail/setup.py:19-57](), [tests/sim/test_ail_exec.py:46-56]()

### VEX CCalls in AIL
The engine supports `VEXCCallExpression`, which allows AIL to invoke complex helpers (like condition flag calculations) that are modeled as SimProcedures or internal helpers [tests/sim/test_ail_exec.py:85-90]().

Sources: [angr/engines/ail/engine_light.py:14-16](), [tests/sim/test_ail_exec.py:68-90]()

---

