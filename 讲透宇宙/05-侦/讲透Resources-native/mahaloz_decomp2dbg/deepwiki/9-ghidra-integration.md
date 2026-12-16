<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 9 Ghidra Integration · fetched 2026-11-16 -->

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java)

</details>



This page documents the decomp2dbg integration with Ghidra, the most architecturally complex decompiler backend in the project. The Ghidra implementation is Java-based and consists of a plugin system, XML-RPC server, and extensive caching infrastructure.

For general server interface documentation, see [Decompiler Server Interface](#6). For installation instructions, see [Installing Decompiler Plugins](#2.2). For building the Ghidra extension from source, see [Building Ghidra Extension](#9.3).

## Architecture Overview

The Ghidra integration consists of three primary components working together to provide decompilation services to the GDB client:

```mermaid
graph TB
    subgraph "Ghidra Process"
        D2DPlugin["D2DPlugin<br/>(ProgramPlugin)"]
        D2DGhidraServer["D2DGhidraServer<br/>(XML-RPC Server)"]
        D2DGhidraServerAPI["D2DGhidraServerAPI<br/>(RPC Method Handler)"]
        
        subgraph "Cache Layer"
            decompileCache["decompileCache<br/>Map<Long, DecompileResults>"]
            funcSymCache["funcSymCache<br/>Map<String, Object>"]
            funcDataCache["funcDataCache<br/>Map<Integer, Object>"]
            gVarCache["gVarCache<br/>Map<String, Object>"]
            structCache["structCache<br/>Map<String, Object>"]
            typeAliasCache["typeAliasCache<br/>Map<String, Object>"]
            unionCache["unionCache<br/>Map<String, Object>"]
            enumCache["enumCache<br/>Map<String, Object>"]
            elfInfoCache["elfInfoCache<br/>Map<String, Object>"]
        end
        
        subgraph "Ghidra APIs"
            DecompInterface["DecompInterface"]
            FunctionManager["FunctionManager"]
            SymbolTable["SymbolTable"]
            DataTypeManager["DataTypeManager"]
            PrettyPrinter["PrettyPrinter"]
            GoToService["GoToService"]
        end
        
        D2DPlugin -->|"hosts"| D2DGhidraServer
        D2DGhidraServer -->|"delegates to"| D2DGhidraServerAPI
        D2DGhidraServerAPI -->|"reads/writes"| decompileCache
        D2DGhidraServerAPI -->|"reads/writes"| funcSymCache
        D2DGhidraServerAPI -->|"reads/writes"| funcDataCache
        D2DGhidraServerAPI -->|"reads/writes"| gVarCache
        D2DGhidraServerAPI -->|"reads/writes"| structCache
        D2DGhidraServerAPI -->|"reads/writes"| typeAliasCache
        D2DGhidraServerAPI -->|"reads/writes"| unionCache
        D2DGhidraServerAPI -->|"reads/writes"| enumCache
        D2DGhidraServerAPI -->|"reads/writes"| elfInfoCache
        
        D2DPlugin -->|"manages"| decompileCache
        D2DPlugin -->|"uses"| DecompInterface
        D2DPlugin -->|"uses"| FunctionManager
        D2DGhidraServerAPI -->|"uses"| PrettyPrinter
        D2DPlugin -->|"uses"| GoToService
        D2DGhidraServerAPI -->|"queries"| SymbolTable
        D2DGhidraServerAPI -->|"queries"| DataTypeManager
    end
    
    subgraph "Network"
        XMLRPC["XML-RPC<br/>Port 3662"]
    end
    
    subgraph "GDB Client"
        GDBDecompilerClient["GDBDecompilerClient"]
    end
    
    D2DGhidraServer <-->|"XML-RPC calls"| XMLRPC
    XMLRPC <--> GDBDecompilerClient
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:1-412](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:1-384]()

## Component Roles

### D2DPlugin

`D2DPlugin` extends Ghidra's `ProgramPlugin` and implements `DomainObjectListener`. It serves as the main integration point with the Ghidra framework.

**Key responsibilities:**
- Creates and manages the GUI configuration dialog
- Initializes and owns all cache `Map` instances
- Registers as a listener for program change events
- Provides utility methods for address rebasing and decompilation
- Implements the menu action (Tools → Configure decomp2dbg)

The plugin is activated via keyboard shortcut `Ctrl+Shift+D` or through the Tools menu. When configured, it instantiates `D2DGhidraServer` with user-provided host and port settings.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:42-84](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:95-157]()

### D2DGhidraServer

`D2DGhidraServer` is the XML-RPC server implementation (not shown in provided files, but referenced). It:
- Listens on the configured network port (default 3662)
- Routes incoming RPC calls to `D2DGhidraServerAPI`
- Maintains a reference to the parent `D2DPlugin`

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:21-25]()

### D2DGhidraServerAPI

`D2DGhidraServerAPI` implements all XML-RPC methods defined by the server template. It acts as a stateless handler that delegates to `D2DPlugin` for actual work and cache access.

**Implemented RPC methods:**
- `ping()` - Connection test
- `stop()` - Stop the server
- `decompile(addr)` - Decompile function and find current line
- `function_data(addr)` - Extract function variables
- `function_headers()` - List all functions
- `global_vars()` - List global variables
- `structs()` - Export structure definitions
- `type_aliases()` - Export typedef information
- `unions()` - Export union definitions
- `enums()` - Export enum definitions
- `binary_path()` - Get executable path
- `versions()` - Get version information
- `focus_address(addr)` - Navigate GUI to address
- `elf_info()` - Extract ELF header metadata

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:31-383]()

## Cache Architecture

The Ghidra implementation employs nine distinct caches to minimize redundant API calls to Ghidra's decompiler and database. This is critical for performance, as Ghidra's decompilation and type system queries can be expensive.

| Cache Name | Key Type | Value Type | Invalidation Triggers |
|------------|----------|------------|----------------------|
| `decompileCache` | `Long` (func addr) | `DecompileResults` | Function body/signature changes |
| `funcSymCache` | `String` (hex addr) | Function metadata | Function rename/addition |
| `funcDataCache` | `Integer` (addr) | Variables dict | Function changes, var ref changes |
| `gVarCache` | `String` (hex addr) | Global var metadata | Symbol added/renamed/removed |
| `structCache` | `String` | Structure definitions | Data type events |
| `typeAliasCache` | `String` | Typedef information | Data type events |
| `unionCache` | `String` | Union definitions | Data type events |
| `enumCache` | `String` | Enum definitions | Data type events |
| `elfInfoCache` | `String` | ELF header data | Never (per-program constant) |

### Cache Invalidation Strategy

```mermaid
graph LR
    subgraph "Program Events"
        FUNC_CHANGE["FUNCTION_CHANGED<br/>FUNCTION_BODY_CHANGED"]
        SYM_ADD["SYMBOL_ADDED<br/>SYMBOL_RENAMED"]
        SYM_DEL["SYMBOL_REMOVED"]
        TYPE_CHANGE["DATA_TYPE_*<br/>(7 event types)"]
    end
    
    subgraph "Cache Invalidation"
        InvalidateFunc["Clear funcDataCache[addr]<br/>Clear decompileCache[addr]"]
        InvalidateSym["Update funcSymCache[addr]<br/>Update gVarCache[addr]"]
        InvalidateGVar["Remove gVarCache[addr]"]
        InvalidateTypes["Clear all type caches<br/>(struct/union/enum/alias)"]
    end
    
    FUNC_CHANGE -->|"ProgramChangeRecord"| InvalidateFunc
    SYM_ADD -->|"Check symbol type"| InvalidateSym
    SYM_DEL -->|"Extract address"| InvalidateGVar
    TYPE_CHANGE -->|"Bulk clear"| InvalidateTypes
```

The plugin's `domainObjectChanged()` method listens for program modification events and selectively invalidates cache entries. For type-related changes, all type caches are cleared wholesale, as fine-grained tracking is impractical.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:279-410]()

## Address Rebasing

Ghidra loads binaries at their configured image base address. To communicate with GDB, which uses runtime addresses (affected by ASLR), the implementation must rebase addresses bidirectionally.

### Rebasing Logic

The `rebaseAddr()` method in `D2DPlugin` performs bidirectional rebasing:

```mermaid
graph TB
    Input["Input: addr, rebaseDown"]
    GetBase["base = program.getImageBase().getOffset()"]
    CheckDirection{"rebaseDown?"}
    RebaseDown["rebasedAddr = addr - base"]
    CheckNeedsUp{"addr < base?"}
    RebaseUp["rebasedAddr = addr + base"]
    NoRebase["rebasedAddr = addr"]
    StrToAddr["Convert to Address object"]
    Return["Return Address"]
    
    Input --> GetBase
    GetBase --> CheckDirection
    CheckDirection -->|"true"| RebaseDown
    CheckDirection -->|"false"| CheckNeedsUp
    CheckNeedsUp -->|"true"| RebaseUp
    CheckNeedsUp -->|"false"| NoRebase
    RebaseDown --> StrToAddr
    RebaseUp --> StrToAddr
    NoRebase --> StrToAddr
    StrToAddr --> Return
```

**When `rebaseDown=true`:** Converts GDB runtime addresses to Ghidra's image-base-relative addresses (used when GDB sends addresses to Ghidra).

**When `rebaseDown=false`:** Converts Ghidra addresses to GDB runtime addresses (used when Ghidra returns addresses to GDB).

The method at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:167-179]() handles both cases with conditional logic.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:167-179](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:52-59](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:133-134]()

## Decompilation Workflow

The `decompile()` RPC method is the most complex operation, requiring line-level precision to highlight the current instruction in the decompiler output.

### Decompilation Steps

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant API as D2DGhidraServerAPI
    participant Plugin as D2DPlugin
    participant Cache as decompileCache
    participant Ghidra as DecompInterface
    participant PP as PrettyPrinter
    
    Client->>API: decompile(addr)
    API->>Plugin: rebaseAddr(addr, false)
    Plugin-->>API: rebasedAddr
    API->>Plugin: getNearestFunction(rebasedAddr)
    Plugin->>Plugin: funcManager.getFunctionContaining()
    Plugin-->>API: Function
    
    API->>Plugin: decompileFunc(func)
    Plugin->>Cache: Check cache[func.entryPoint]
    alt Cache hit
        Cache-->>Plugin: DecompileResults
    else Cache miss
        Plugin->>Ghidra: decompileFunction(func)
        Ghidra-->>Plugin: DecompileResults
        Plugin->>Cache: Store results
    end
    Plugin-->>API: DecompileResults
    
    API->>API: Split decompilation into lines
    API->>PP: new PrettyPrinter(func, codeMarkup)
    PP-->>API: ArrayList<ClangLine>
    
    API->>API: Iterate lines and tokens
    loop For each ClangLine
        loop For each token
            API->>API: Check if rebasedAddr in [tokenMin, tokenMax]
            alt Address found
                API->>API: lineNumber = line.getLineNumber()
            end
        end
    end
    
    API-->>Client: {decompilation, curr_line, func_name}
```

The key challenge is identifying which line of decompiled output corresponds to the provided address. This is solved using `PrettyPrinter` and `ClangLine`:

1. `PrettyPrinter` generates a list of `ClangLine` objects with token-level address annotations
2. Each `ClangLine` contains tokens with `getMinAddress()` and `getMaxAddress()` ranges
3. The algorithm at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:77-96]() iterates through lines and tokens to find an address match
4. The matching line number is returned as `curr_line` (0-indexed)

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:46-104](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:194-207]()

## Function Variable Extraction

The `function_data()` method extracts local variables (stack and register) from a function's decompiled representation.

### Variable Extraction Process

```mermaid
graph TB
    Start["function_data(addr)"]
    CheckCache{"funcDataCache<br/>contains addr?"}
    CacheHit["Return cached result"]
    Rebase["rebaseAddr(addr, false)"]
    GetFunc["getNearestFunction(rebasedAddr)"]
    Decompile["decompileFunc(func)"]
    GetSymMap["dec.getHighFunction()<br/>.getLocalSymbolMap()<br/>.getSymbols()"]
    
    subgraph "Symbol Processing"
        IterSyms["Iterate HighSymbol objects"]
        CheckStorage{"Storage type?"}
        IsStack["isStackStorage()"]
        IsReg["isRegisterStorage()"]
        ExtractStack["Extract:<br/>- name<br/>- type<br/>- from_frame (offset)"]
        ExtractReg["Extract:<br/>- name<br/>- type<br/>- reg_name"]
        AddStack["Add to stack_vars[]"]
        AddReg["Add to reg_vars[]"]
    end
    
    BuildResp["Build response:<br/>{stack_vars, reg_vars}"]
    StoreCache["funcDataCache[addr] = resp"]
    Return["Return response"]
    
    Start --> CheckCache
    CheckCache -->|"Yes"| CacheHit
    CheckCache -->|"No"| Rebase
    Rebase --> GetFunc
    GetFunc --> Decompile
    Decompile --> GetSymMap
    GetSymMap --> IterSyms
    IterSyms --> CheckStorage
    CheckStorage --> IsStack
    CheckStorage --> IsReg
    IsStack --> ExtractStack
    IsReg --> ExtractReg
    ExtractStack --> AddStack
    ExtractReg --> AddReg
    AddStack --> BuildResp
    AddReg --> BuildResp
    BuildResp --> StoreCache
    StoreCache --> Return
```

**Stack variable offsets:** Ghidra reports stack offsets from the bottom of the frame (near saved return address). The value is negative, so the code at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:237]() negates it: `String.valueOf(-sym.getStorage().getStackOffset())`.

**Register variables:** Register names are converted to lowercase for consistency with GDB register naming conventions.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:209-253](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:107-115]()

## Type System Integration

Ghidra's type system integration provides structure, union, enum, and typedef information to the GDB client. This enables advanced debugging features like structure-aware memory inspection.

### Type Export Methods

| Method | Type System Element | Cache | Key Data Extracted |
|--------|-------------------|-------|-------------------|
| `structs()` | `getAllStructures()` | `structCache` | name, members (name, size, type, offset) |
| `unions()` | Filter `Union` instances | `unionCache` | name, members (name, size, type, offset) |
| `enums()` | Filter `Enum` instances | `enumCache` | name, members (name, value) |
| `type_aliases()` | Filter `TypeDef` instances | `typeAliasCache` | name, underlying type, size |

### Structure Member Handling

The `structs()` implementation at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:165-214]() includes special handling for edge cases:

1. **Large structure filtering:** Structures with >1000 members are skipped to prevent API hangs (line 185-187)
2. **Unnamed field handling:** Fields without names are assigned surrogate names like `"unnamed0"`, `"unnamed1"` to satisfy XML-RPC serialization (lines 192-198)

### Enum Value Limitation

Enum values are cast from `long` to `int` at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:318-321]() because Apache XML-RPC does not support `long` transport without extensions. Values exceeding `Integer.MAX_VALUE` are silently dropped.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:165-214](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:216-246](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:248-287](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:289-334]()

## Symbol Synchronization

Symbol caches are populated lazily on first request and updated incrementally via domain object listeners.

### Function Symbol Management

```mermaid
graph TB
    Request["function_headers() request"]
    CheckCache{"funcSymCache<br/>empty?"}
    UseCache["Return cached data"]
    
    subgraph "Initial Population"
        GetFuncMgr["program.getFunctionManager()"]
        IterFuncs["Iterate all functions"]
        BuildEntry["For each function:<br/>- name<br/>- size (body.getNumAddresses())<br/>- rebased address"]
        StoreCache["Store in funcSymCache"]
    end
    
    ReturnData["Return function_headers"]
    
    subgraph "Change Event Handling"
        SymbolEvent["SYMBOL_RENAMED event"]
        CheckSymType{"Symbol is<br/>FunctionSymbol?"}
        UpdateEntry["Update funcSymCache[addr]<br/>with new name"]
        ClearDecomp["Clear decompileCache"]
    end
    
    Request --> CheckCache
    CheckCache -->|"No"| UseCache
    CheckCache -->|"Yes"| GetFuncMgr
    GetFuncMgr --> IterFuncs
    IterFuncs --> BuildEntry
    BuildEntry --> StoreCache
    StoreCache --> ReturnData
    
    SymbolEvent --> CheckSymType
    CheckSymType -->|"Yes"| UpdateEntry
    UpdateEntry --> ClearDecomp
```

The implementation distinguishes between three symbol types in change events:
- **`VariableSymbolDB`:** Ignored (stack variables are cached per-function)
- **`CodeSymbol`:** Updates `gVarCache` for global variables and labels
- **`FunctionSymbol`:** Updates `funcSymCache` for function names

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:117-140](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:355-408]()

## GUI Integration

The `focus_address()` method enables bidirectional integration, allowing GDB to control Ghidra's GUI navigation.

### Implementation Details

The method uses Ghidra's `GoToService` to navigate the GUI to a specified address:

```java
var rebasedAddr = this.rebaseAddr(addr, false);
Program prog = this.getCurrentProgram();
ProgramLocation loc = new ProgramLocation(prog, rebasedAddr);
return goToService.goTo(loc, prog);
```

The service is lazily initialized on first use and cached in the plugin. The method returns `false` if the `GoToService` is unavailable.

**Performance note:** Comments at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:265-268]() indicate this operation is "insanely slow" despite using the fastest available `goTo()` overload.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:255-273](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:351-353]()

## ELF Metadata Extraction

The `elf_info()` method provides binary metadata useful for debugging cross-architecture or cross-endian programs.

### Extracted Fields

The implementation at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:355-382]() uses Ghidra's `ElfHeader` parser to extract:

| Field | Source | Purpose |
|-------|--------|---------|
| `flags` | `e_flags()` | Architecture-specific flags |
| `machine` | `e_machine()` | ELF machine type (EM_X86_64, EM_ARM, etc.) |
| `is_big_endian` | `isBigEndian()` | Endianness |
| `is_32_bit` | `is32Bit()` | Pointer size |
| `image_base` | `program.getMinAddress()` | Load address |
| `name` | `program.getName()` | Binary filename |
| `error` | Exception handling | Parse error message if applicable |

The result is cached in `elfInfoCache` as this data is program-invariant. If ELF parsing fails (non-ELF binary), the `error` field contains the exception string.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:355-382]()

## Configuration and Lifecycle

### Server Startup

The server configuration dialog is triggered via:
- Menu: Tools → Configure decomp2dbg...
- Keyboard: `Ctrl+Shift+D`

The dialog prompts for:
- **Host:** Default `"localhost"` (allows remote debugging)
- **Port:** Default `3662` (XML-RPC standard port)

Upon confirmation, the plugin:
1. Creates `D2DGhidraServer` instance
2. Calls `start_server()` to bind to the network port
3. Clears all caches via `clearCache()`
4. Displays success confirmation dialog

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:122-157]()

### Event Listener Registration

The plugin registers as a `DomainObjectListener` when programs are activated:

```java
@Override
protected void programActivated(Program program) {
    program.addListener(this);
}

@Override
protected void programDeactivated(Program program) {
    program.removeListener(this);
}
```

This ensures change events are tracked only for the active program, preventing cache corruption when switching between multiple open binaries.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:85-93]()

## Version Information

The `versions()` method returns diagnostic information useful for troubleshooting compatibility issues:

```java
Map<String, String> res = new HashMap<>();
res.put("name", "ghidra");
res.put("version", Application.getApplicationVersion().toString());
res.put("java", System.getProperty("java.version"));
return res;
```

This allows the GDB client to verify it's communicating with a compatible Ghidra version and Java runtime.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:342-348]()

---

