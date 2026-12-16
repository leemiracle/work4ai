<!-- source: DeepWiki mcp.deepwiki.com · repo illera88/Ponce · page 6 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blacklist.cpp](src/blacklist.cpp)
- [src/ponce_hexrays.cpp](src/ponce_hexrays.cpp)
- [src/ponce_hexrays.hpp](src/ponce_hexrays.hpp)
- [src/symVarTable.cpp](src/symVarTable.cpp)
- [src/symVarTable.hpp](src/symVarTable.hpp)

</details>



This document covers the advanced features of Ponce that extend beyond basic symbolic execution and taint analysis. These features include function blacklisting for optimization, Hex-Rays decompiler integration for enhanced pseudocode analysis, and advanced symbolic variable management with constraint manipulation capabilities.

For information about core symbolic and taint analysis engines, see [Analysis Engines](#4). For basic user interface components, see [User Interface](#5).

## Function Blacklisting System

Ponce implements a sophisticated blacklisting system to optimize analysis performance by skipping functions that typically don't affect the symbolic or taint state in meaningful ways. This system automatically handles library functions and allows customization through user-defined blacklists.

### Built-in Blacklist

The system includes a comprehensive built-in blacklist of common library functions that are typically not relevant for symbolic analysis:

| Category | Examples |
|----------|----------|
| I/O Functions | `printf`, `puts`, `fopen`, `fclose`, `fprintf` |
| Memory Management | `malloc`, `calloc`, `realloc`, `free` |
| System Functions | `sleep`, `exit`, `abort` |
| Network Functions | `recv`, `send`, `closesocket` |
| Windows API | `Sleep`, `HeapAlloc`, `CreateThread` |

### Blacklisting Architecture

```mermaid
graph TD
    subgraph "Blacklist Detection"
        CallInstr["Call Instruction Detection<br/>NN_call, NN_callfi, NN_callni"]
        FuncName["Function Name Resolution<br/>get_func_name()"]
        BlacklistCheck["Blacklist Lookup<br/>builtin_black_functions"]
        UserBlacklist["User Blacklist File<br/>blacklkistedUserFunctions"]
    end
    
    subgraph "Blacklist Actions" 
        SetBP["Set Breakpoint<br/>add_bpt() at next instruction"]
        DisableTrace["Disable Step Trace<br/>disable_step_trace()"]
        Tritonize["Execute Call<br/>tritonize() for return address"]
        DisableTrigger["Disable Runtime Trigger<br/>runtimeTrigger.disable()"]
    end
    
    subgraph "Resume Actions"
        EnableTrigger["Enable Runtime Trigger<br/>runtimeTrigger.enable()"]
        ConcretizeRegs["Concretize Volatile Registers<br/>concretizeAndUntaintVolatileRegisters()"]
        RemoveBP["Remove Temporary Breakpoint"]
    end
    
    CallInstr --> FuncName
    FuncName --> BlacklistCheck
    FuncName --> UserBlacklist
    BlacklistCheck --> SetBP
    UserBlacklist --> SetBP
    SetBP --> DisableTrace
    DisableTrace --> Tritonize
    Tritonize --> DisableTrigger
    
    DisableTrigger -.-> EnableTrigger
    EnableTrigger --> ConcretizeRegs
    ConcretizeRegs --> RemoveBP
```

**Blacklist Processing Flow**

The blacklisting system operates through the `should_blacklist` function which:

1. **Detects Call Instructions**: Identifies call instructions (`NN_call`, `NN_callfi`, `NN_callni`)
2. **Resolves Function Names**: Uses `get_func_name` to determine the target function
3. **Checks Blacklists**: Compares against built-in or user-defined blacklists
4. **Sets Recovery Breakpoint**: Places a breakpoint at the instruction following the call
5. **Suspends Analysis**: Disables step tracing and runtime triggers
6. **Executes Call**: Allows the blacklisted function to execute normally
7. **Resumes Analysis**: Re-enables analysis when the breakpoint is hit

**Sources**: [src/blacklist.cpp:169-220](), [src/blacklist.cpp:30-113]()

### Register State Management

After executing blacklisted functions, Ponce manages register state to maintain analysis accuracy:

```mermaid
graph LR
    subgraph "Register Concretization Strategies"
        Volatile["Volatile Register Strategy<br/>concretizeAndUntaintVolatileRegisters()"]
        All["All Register Strategy<br/>concretizeAndUntaintAllRegisters()"]
    end
    
    subgraph "x86 Volatile Registers"
        EAX["eax/rax"]
        ECX["ecx/rcx"] 
        EDX["edx/rdx"]
        R8["r8-r11 (x64)"]
        XMM["xmm6-xmm15 (x64)"]
    end
    
    subgraph "Operations"
        Concretize["tritonCtx.concretizeRegister()"]
        Untaint["tritonCtx.untaintRegister()"]
    end
    
    Volatile --> EAX
    Volatile --> ECX
    Volatile --> EDX
    Volatile --> R8
    Volatile --> XMM
    
    EAX --> Concretize
    ECX --> Concretize
    EDX --> Concretize
    R8 --> Concretize
    XMM --> Concretize
    
    Concretize --> Untaint
```

**Sources**: [src/blacklist.cpp:116-146](), [src/blacklist.cpp:151-155]()

## Hex-Rays Decompiler Integration

Ponce provides deep integration with the Hex-Rays decompiler to enhance pseudocode analysis by displaying symbolic execution results directly in the decompiled code view.

### Integration Architecture

```mermaid
graph TD
    subgraph "Hex-Rays Event System"
        HexRaysCore["Hex-Rays Decompiler"]
        EventCallback["ponce_hexrays_callback()"]
        FuncPrinted["hxe_func_printed Event"]
    end
    
    subgraph "Address Mapping"
        AddrMap["get_compile_coord_by_ea()"]
        ClosestAddr["find_closest_addr()"]
        LineCoords["find_item_coords()"]
    end
    
    subgraph "Pseudocode Enhancement"
        Comments["Comment Injection<br/>ponce_comments"]
        Colors["Line Coloring<br/>bgcolor assignment"]
        Snapshots["Snapshot Comments<br/>snapshot_comment"]
    end
    
    subgraph "Display Integration"
        PseudoView["Pseudocode View"]
        ColoredLines["Colored Lines"]
        InlineComments["Inline Comments"]
    end
    
    HexRaysCore --> EventCallback
    EventCallback --> FuncPrinted
    FuncPrinted --> AddrMap
    AddrMap --> ClosestAddr
    ClosestAddr --> LineCoords
    
    LineCoords --> Comments
    LineCoords --> Colors
    LineCoords --> Snapshots
    
    Comments --> PseudoView
    Colors --> ColoredLines
    Snapshots --> InlineComments
```

**Sources**: [src/ponce_hexrays.cpp:19-53](), [src/ponce_hexrays.cpp:56-110]()

### Comment and Color Integration

The Hex-Rays integration system processes `ponce_comments` data to enhance pseudocode display:

```mermaid
graph LR
    subgraph "Comment Types"
        RegComment["Regular Comments<br/>insinfo.comment"]
        SnapComment["Snapshot Comments<br/>insinfo.snapshot_comment"]
        ColorInfo["Color Information<br/>insinfo.color"]
    end
    
    subgraph "Processing Logic"
        LineCheck["Already Commented Check<br/>already_commented_lines"]
        CommentFormat["Comment Formatting<br/>COLSTR formatting"]
        ColorApply["Background Color<br/>cfunc->sv[y].bgcolor"]
    end
    
    subgraph "Pseudocode Output"
        InlineComment["// Comment Text"]
        BlockComment["/* Block Comment */"]
        ColoredLine["Colored Line Background"]
    end
    
    RegComment --> LineCheck
    SnapComment --> LineCheck
    LineCheck --> CommentFormat
    CommentFormat --> InlineComment
    SnapComment --> BlockComment
    ColorInfo --> ColorApply
    ColorApply --> ColoredLine
```

**Sources**: [src/ponce_hexrays.cpp:74-102]()

## Symbolic Variable Management

Ponce provides an advanced symbolic variable management system through a comprehensive table interface that allows users to view, manage, and constrain symbolic variables.

### Variable Table Architecture

```mermaid
graph TD
    subgraph "Table Components"
        Chooser["ponce_table_chooser_t<br/>chooser_multi_t"]
        TableData["table_item_list<br/>vector<list_item_t>"]
        Constraints["constrains map<br/>SharedAbstractNode tuples"]
    end
    
    subgraph "Variable Information"
        SymVarId["Symbolic Variable ID"]
        VarName["Variable Name"]
        Address["Memory Address"]
        RegName["Register Name"]
        ConcreteVal["Concrete Value"]
        Comment["User Comment"]
        Constrains["Applied Constraints"]
    end
    
    subgraph "Data Sources"
        TritonVars["tritonCtx.getSymbolicVariables()"]
        MemVars["MEMORY_VARIABLE type"]
        RegVars["REGISTER_VARIABLE type"]
    end
    
    subgraph "Display Columns"
        Col0["SymVarId (8 chars)"]
        Col1["Var Name (12 chars)"]
        Col2["Address (10 chars)"]
        Col3["Reg Name (7 chars)"]
        Col4["Concrete Value (16 chars)"]
        Col5["Comment (16 chars)"]
        Col6["Constrains (25 chars)"]
    end
    
    TritonVars --> TableData
    MemVars --> Address
    RegVars --> RegName
    
    TableData --> SymVarId
    TableData --> VarName
    TableData --> ConcreteVal
    TableData --> Comment
    Constraints --> Constrains
    
    SymVarId --> Col0
    VarName --> Col1
    Address --> Col2
    RegName --> Col3
    ConcreteVal --> Col4
    Comment --> Col5
    Constrains --> Col6
    
    Chooser --> Col0
    Chooser --> Col1
    Chooser --> Col2
    Chooser --> Col3
    Chooser --> Col4
    Chooser --> Col5
    Chooser --> Col6
```

**Sources**: [src/symVarTable.cpp:31-62](), [src/symVarTable.cpp:65-85](), [src/symVarTable.hpp:20-76]()

### Constraint Management System

The symbolic variable table provides sophisticated constraint management through an interactive form system:

```mermaid
graph TD
    subgraph "Constraint Types"
        Custom["Custom Range<br/>User-defined bounds"]
        ASCII["ASCII Characters<br/>0x20-0x7e"]
        Numeric["Numeric Characters<br/>0x30-0x39"]
        Uppercase["Uppercase Letters<br/>0x41-0x5a"]
        Lowercase["Lowercase Letters<br/>0x61-0x7a"]
    end
    
    subgraph "Form Interface"
        ConstraintForm["constrain_form dialog"]
        BoundInputs["Lower/Upper bound inputs"]
        PresetButtons["Preset constraint buttons"]
        FormCallback["check_params_cb()"]
    end
    
    subgraph "Constraint Processing"
        BoundParsing["Bound value parsing<br/>Hex/decimal support"]
        RangeValidation["Range validation logic"]
        ConstraintStorage["Constraint storage<br/>SharedAbstractNode tuples"]
    end
    
    subgraph "Applied Constraints"
        LowerBound["Lower Bound Constraint"]
        UpperBound["Upper Bound Constraint"]
        BothBounds["Combined Range Constraint"]
    end
    
    Custom --> BoundInputs
    ASCII --> PresetButtons
    Numeric --> PresetButtons
    Uppercase --> PresetButtons
    Lowercase --> PresetButtons
    
    BoundInputs --> FormCallback
    PresetButtons --> FormCallback
    FormCallback --> BoundParsing
    BoundParsing --> RangeValidation
    RangeValidation --> ConstraintStorage
    
    ConstraintStorage --> LowerBound
    ConstraintStorage --> UpperBound
    ConstraintStorage --> BothBounds
```

**Constraint Form Interface**

The constraint system uses a sophisticated form callback mechanism (`check_params_cb`) that:

1. **Manages Field States**: Enables/disables input fields based on constraint type selection
2. **Applies Presets**: Automatically fills bounds for common constraint types (ASCII, numeric, etc.)
3. **Validates Input**: Parses hexadecimal (0x prefix) and decimal values
4. **Returns Constraint Type**: Indicates whether lower, upper, or both bounds are set

**Sources**: [src/symVarTable.cpp:125-257](), [src/symVarTable.hpp:81-99]()

### Variable Display and Management

The table system provides comprehensive variable information display:

| Column | Type | Description |
|--------|------|-------------|
| SymVarId | `triton::usize` | Unique symbolic variable identifier |
| Var Name | String | User-friendly variable name |
| Address | `triton::uint64` | Memory address (for memory variables) |
| Reg Name | String | Register name (for register variables) |
| Concrete Value | `triton::uint512` | Current concrete value |
| Comment | String | User-defined comment |
| Constrains | String | Applied constraint descriptions |

The table automatically refreshes when symbolic variables change and maintains constraint information through the analysis session.

**Sources**: [src/symVarTable.cpp:96-121](), [src/symVarTable.hpp:25-35]()

---

