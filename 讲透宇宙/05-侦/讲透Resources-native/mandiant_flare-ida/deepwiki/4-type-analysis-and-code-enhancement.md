<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 4 Type Analysis and Code Enhancement · fetched 2026-11-16 -->

# Type Analysis and Code Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/flare/apply_callee_type.py](python/flare/apply_callee_type.py)
- [python/flare/argtracker.py](python/flare/argtracker.py)
- [python/flare/struct_typer.py](python/flare/struct_typer.py)

</details>



This document covers the FLARE toolkit's type analysis and code enhancement systems, which provide automated methods for applying type information, analyzing function arguments, and improving code readability in IDA Pro. These tools address common reverse engineering challenges by leveraging IDA's type system, external emulation frameworks, and heuristic analysis to enhance disassembly output.

The three core systems covered are indirect call type application, automated structure member typing, and function argument tracking. For string recovery and emulation-based analysis, see [String Recovery and Analysis](#3). For code preparation and emulation infrastructure, see [Code Emulation and Preparation](#5).

## System Architecture

The type analysis system consists of three primary components that work independently but share common utility libraries and IDA Pro integration patterns:

```mermaid
graph TB
    subgraph "IDA Pro Integration Layer"
        IDA_API["IDA Pro API"]
        IDA_TYPES["IDA Type System"]
        IDA_STRUCTS["IDA Structures"]
        IDA_UI["PyQt5 Dialogs"]
    end
    
    subgraph "Core Type Analysis Components"
        APPLY_CALLEE["ApplyCalleeTypeRunner"]
        STRUCT_TYPER["StructTypeRunner"]  
        ARG_TRACKER["ArgTracker"]
    end
    
    subgraph "External Analysis Engines"
        VIVISECT["Vivisect Framework"]
        VIV_EMU["vivisect.impemu"]
        VIV_MONITOR["EmulationMonitor"]
    end
    
    subgraph "Utility Libraries"
        JAYUTILS["jayutils"]
        CTYPES_WRAPPERS["Ctypes IDA Wrappers"]
    end
    
    IDA_API --> APPLY_CALLEE
    IDA_API --> STRUCT_TYPER
    IDA_API --> ARG_TRACKER
    
    IDA_TYPES --> APPLY_CALLEE
    IDA_STRUCTS --> STRUCT_TYPER
    IDA_UI --> APPLY_CALLEE
    IDA_UI --> STRUCT_TYPER
    
    VIVISECT --> ARG_TRACKER
    VIV_EMU --> ARG_TRACKER
    VIV_MONITOR --> ARG_TRACKER
    
    JAYUTILS --> APPLY_CALLEE
    JAYUTILS --> STRUCT_TYPER
    JAYUTILS --> ARG_TRACKER
    
    CTYPES_WRAPPERS --> APPLY_CALLEE
    CTYPES_WRAPPERS --> STRUCT_TYPER
```

Sources: [python/flare/apply_callee_type.py:1-355](), [python/flare/struct_typer.py:1-389](), [python/flare/argtracker.py:1-444]()

## Type Application Workflow

The type analysis tools follow a common pattern of user interaction, type resolution, and IDA database modification:

```mermaid
graph LR
    subgraph "User Input Phase"
        USER_SELECT["User Selection"]
        DIALOG_INPUT["Dialog Input"]
        TYPE_CHOICE["Type Choice"]
    end
    
    subgraph "Type Resolution Phase"
        PARSE_DECL["idaapi.parse_decl()"]
        CHOOSE_NAMED["idaapi.choose_named_type()"]
        GET_NAMED["idaapi.get_named_type()"]
        DESERIALIZE["tinfo.deserialize()"]
    end
    
    subgraph "Application Phase"
        APPLY_CALLEE_TINFO["idaapi.apply_callee_tinfo()"]
        SET_OP_TINFO["idaapi.set_op_tinfo()"]
        SET_MEMBER_TINFO["idaapi.set_member_tinfo()"]
    end
    
    USER_SELECT --> DIALOG_INPUT
    DIALOG_INPUT --> TYPE_CHOICE
    
    TYPE_CHOICE --> PARSE_DECL
    TYPE_CHOICE --> CHOOSE_NAMED
    TYPE_CHOICE --> GET_NAMED
    
    PARSE_DECL --> DESERIALIZE
    CHOOSE_NAMED --> DESERIALIZE
    GET_NAMED --> DESERIALIZE
    
    DESERIALIZE --> APPLY_CALLEE_TINFO
    DESERIALIZE --> SET_OP_TINFO
    DESERIALIZE --> SET_MEMBER_TINFO
```

Sources: [python/flare/apply_callee_type.py:77-302](), [python/flare/struct_typer.py:289-377]()

## ApplyCalleeType - Indirect Call Type Application

The `ApplyCalleeTypeRunner` class provides functionality for applying function prototype information to indirect calls where IDA Pro's automatic analysis has failed to determine the correct calling convention or stack cleanup.

### Core Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ApplyCalleeTypeRunner` | Main orchestration class | `run()`, `getUserDeclType()`, `getBuiltinGlobalType()` |
| `ApplyCalleeTypeWidget` | PyQt5 dialog interface | `onStandardPress()`, `onLocalPress()`, `getUserText()` |

### Type Resolution Methods

The system supports three methods for obtaining type information:

1. **User Declaration Parsing**: Direct C-style function declarations via `getUserDeclType()`
2. **Global Type Selection**: Built-in IDA type libraries via `getBuiltinGlobalType()`  
3. **Local Type Selection**: User-defined local types via `getLocalType()`

```mermaid
graph TD
    subgraph "Type Input Sources"
        USER_DECL["User C Declaration"]
        GLOBAL_TYPE["Global IDA Types"]
        LOCAL_TYPE["Local IDA Types"]
    end
    
    subgraph "Processing Methods"
        PARSE_DECL["getUserDeclType()"]
        GET_GLOBAL["getBuiltinGlobalType()"]
        GET_LOCAL["getLocalType()"]
    end
    
    subgraph "Type Conversion"
        TINFO_T["idaapi.tinfo_t()"]
        CREATE_PTR["tinfo.create_ptr()"]
        CONVERT_MSDN["convertUserType()"]
    end
    
    subgraph "Application"
        APPLY_CALLEE["apply_callee_tinfo()"]
        SET_OP_TYPE["set_op_tinfo()"]
    end
    
    USER_DECL --> CONVERT_MSDN
    CONVERT_MSDN --> PARSE_DECL
    GLOBAL_TYPE --> GET_GLOBAL
    LOCAL_TYPE --> GET_LOCAL
    
    PARSE_DECL --> TINFO_T
    GET_GLOBAL --> TINFO_T
    GET_LOCAL --> TINFO_T
    
    TINFO_T --> CREATE_PTR
    CREATE_PTR --> APPLY_CALLEE
    CREATE_PTR --> SET_OP_TYPE
```

The system handles IDA version compatibility through `using_ida7api` checks and provides fallback implementations using ctypes for accessing unexposed SDK functions.

Sources: [python/flare/apply_callee_type.py:73-306](), [python/flare/apply_callee_type.py:129-230]()

## StructTyper - Automated Structure Typing

The `StructTypeRunner` class automatically applies type information to structure members by matching member names against IDA's type libraries, significantly reducing manual typing effort for large structures.

### Structure Processing Workflow

```mermaid
graph TB
    subgraph "Structure Selection"
        LOAD_STRUCTS["loadStructs()"]
        USER_CHOICE["User Structure Selection"]
        STACK_FRAME["Stack Frame Option"]
    end
    
    subgraph "Member Analysis"
        LOAD_MEMBERS["loadMembers()"]
        FILTER_NAME["filterName()"]
        STRIP_NUMBERED["stripNumberedName()"]
    end
    
    subgraph "Type Matching"
        GET_NAMED_TYPE["get_named_type()"]
        TYPE_VALIDATION["Function Type Check"]
        TINFO_CREATION["tinfo_t Creation"]
    end
    
    subgraph "Type Application"
        SET_MEMBER_TINFO["set_member_tinfo()"]
        ANALYZE_AREA["Function Reanalysis"]
    end
    
    LOAD_STRUCTS --> USER_CHOICE
    USER_CHOICE --> STACK_FRAME
    USER_CHOICE --> LOAD_MEMBERS
    STACK_FRAME --> LOAD_MEMBERS
    
    LOAD_MEMBERS --> FILTER_NAME
    FILTER_NAME --> STRIP_NUMBERED
    STRIP_NUMBERED --> GET_NAMED_TYPE
    
    GET_NAMED_TYPE --> TYPE_VALIDATION
    TYPE_VALIDATION --> TINFO_CREATION
    TINFO_CREATION --> SET_MEMBER_TINFO
    
    SET_MEMBER_TINFO --> ANALYZE_AREA
```

### Member Name Processing

The system includes sophisticated name filtering to handle IDA's automatic naming conventions:

- **Prefix Stripping**: Configurable regex patterns for removing common prefixes like `field_.*_`
- **Numbered Name Handling**: `stripNumberedName()` removes IDA's uniqueness suffixes (e.g., `_1`, `_2`)
- **Function Type Validation**: Ensures matched types are actually function pointers before application

Key processing functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `loadMembers()` | Extract structure member information | [python/flare/struct_typer.py:122-155]() |
| `stripNumberedName()` | Remove IDA uniqueness suffixes | [python/flare/struct_typer.py:101-119]() |
| `filterName()` | Apply regex prefix filtering | [python/flare/struct_typer.py:276-287]() |

Sources: [python/flare/struct_typer.py:199-377](), [python/flare/struct_typer.py:170-196]()

## ArgTracker - Function Argument Analysis

The `ArgTracker` class uses Vivisect emulation to track function arguments by analyzing data flow backwards from call sites, identifying both register and stack-based parameter values.

### Emulation Architecture

```mermaid
graph TB
    subgraph "Vivisect Integration"
        VW_WORKSPACE["Vivisect Workspace"]
        VW_EMULATOR["Vivisect Emulator"]
        VW_PATHCORE["Path Analysis"]
    end
    
    subgraph "Monitoring Infrastructure"
        REG_MONITOR["RegMonitor"]
        EMU_MONITOR["EmulationMonitor"]
        WRITE_LOG["Write Log Tracking"]
        READ_LOG["Read Log Tracking"]
    end
    
    subgraph "Tracking State"
        TRACKER_STATE["TrackerState"]
        TEMP_MAPPING["Temporary Mappings"]
        RESULT_ARGS["Result Arguments"]
    end
    
    subgraph "Analysis Methods"
        PROCESS_WRITELOG["processWriteLog()"]
        PROCESS_REGMON["processRegMon()"]
        TRANSFORM_ENTRY["transformWriteLogEntry()"]
    end
    
    VW_WORKSPACE --> VW_EMULATOR
    VW_EMULATOR --> REG_MONITOR
    VW_EMULATOR --> EMU_MONITOR
    VW_EMULATOR --> VW_PATHCORE
    
    REG_MONITOR --> WRITE_LOG
    REG_MONITOR --> READ_LOG
    
    WRITE_LOG --> TRACKER_STATE
    READ_LOG --> TRACKER_STATE
    TRACKER_STATE --> TEMP_MAPPING
    TRACKER_STATE --> RESULT_ARGS
    
    TRACKER_STATE --> PROCESS_WRITELOG
    TRACKER_STATE --> PROCESS_REGMON
    PROCESS_WRITELOG --> TRANSFORM_ENTRY
```

### Argument Tracking Process

The `ArgTracker.getPushArgs()` method implements a sophisticated backward data flow analysis:

1. **Emulation Setup**: Creates Vivisect emulator with `RegMonitor` for the target function
2. **State Initialization**: `TrackerState` tracks desired arguments and temporary mappings
3. **Backward Analysis**: BFS traversal through code references, processing write/read logs
4. **Data Flow Tracking**: Follows register moves, stack operations, and memory references

Key classes and their responsibilities:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `ArgTracker` | Main coordination and caching | `va_write_map`, `va_read_map`, `regMon` |
| `TrackerState` | Per-analysis-path state tracking | `resultArgs`, `tempMapping`, `desiredState` |
| `RegMonitor` | Register modification tracking | `reg_map`, `prehook()`, `posthook()` |

The system handles complex scenarios including:
- Register-to-register moves (`mov` instructions)
- Stack push/pop operations
- Memory-based argument passing
- Multiple execution paths to the same call site

Sources: [python/flare/argtracker.py:301-412](), [python/flare/argtracker.py:128-300](), [python/flare/argtracker.py:50-82]()

## Integration Patterns

### Cross-Component Utilities

All three systems share common integration patterns with IDA Pro:

```mermaid
graph LR
    subgraph "Common Utilities"
        JAYUTILS_CONFIG["jayutils.configLogger()"]
        JAYUTILS_GETLOGGER["jayutils.getLogger()"]
        IDA_VERSION_CHECK["using_ida7api"]
        CTYPES_FALLBACK["Ctypes SDK Access"]
    end
    
    subgraph "UI Patterns"
        PYQT5_DIALOGS["PyQt5.QtWidgets.QDialog"]
        SCRIPT_TIMEOUT["idaapi.set_script_timeout()"]
        DIALOG_ACCEPTANCE["QDialog.Accepted/Rejected"]
    end
    
    subgraph "IDA Integration"
        HERE_LOCATION["idc.here()"]
        FUNCTION_ANALYSIS["Function Boundary Detection"]
        TYPE_SYSTEM["IDA Type System Access"]
    end
    
    JAYUTILS_CONFIG --> JAYUTILS_GETLOGGER
    IDA_VERSION_CHECK --> CTYPES_FALLBACK
    
    PYQT5_DIALOGS --> SCRIPT_TIMEOUT
    SCRIPT_TIMEOUT --> DIALOG_ACCEPTANCE
    
    HERE_LOCATION --> FUNCTION_ANALYSIS
    FUNCTION_ANALYSIS --> TYPE_SYSTEM
```

### Error Handling and Compatibility

The codebase implements consistent error handling and version compatibility:

- **IDA Version Detection**: `ida_major, ida_minor = list(map(int, idaapi.get_kernel_version().split(".")))`
- **Ctypes Fallback**: Dynamic library loading for accessing unexposed SDK functions
- **Exception Logging**: Comprehensive logging via `jayutils.configLogger()`

Sources: [python/flare/apply_callee_type.py:48-50](), [python/flare/struct_typer.py:43-59](), [python/flare/argtracker.py:37-43]()

---

