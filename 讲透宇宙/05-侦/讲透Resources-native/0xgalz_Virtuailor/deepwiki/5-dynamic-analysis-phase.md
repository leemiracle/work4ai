<!-- source: DeepWiki mcp.deepwiki.com · repo 0xgalz/Virtuailor · page 5 Dynamic Analysis Phase · fetched 2026-11-16 -->

# Dynamic Analysis Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BPCond.py](BPCond.py)
- [BPCond64.py](BPCond64.py)
- [BPCondAarch64.py](BPCondAarch64.py)

</details>



The Dynamic Analysis Phase executes during runtime when conditional breakpoints are triggered, analyzing the actual execution context to reconstruct C++ virtual function tables (vtables) and enhance the IDA Pro database with proper function names, structures, and cross-references.

This phase follows the [Static Analysis Phase](#4), which identifies virtual call locations and sets up the conditional breakpoints. For specific implementation details of individual architecture handlers, see [Intel x86 Handler](#5.1), [Intel x64 Handler](#5.2), and [ARM64 Handler](#5.3).

## Overview

The dynamic analysis operates through architecture-specific breakpoint condition handlers that execute as Python code when virtual function calls are encountered during program execution. These handlers extract runtime register and memory values to resolve vtable addresses and virtual function targets that cannot be determined statically.

## Runtime Execution Flow

```mermaid
sequenceDiagram
    participant Debugger as "IDA Debugger"
    participant BPCond as "BPCond Handler"
    participant RegState as "Register State"
    participant Memory as "Memory"
    participant Database as "IDA Database"
    
    Note over Debugger, Database: Breakpoint Hit Event
    Debugger->>BPCond: "Execute condition code"
    BPCond->>RegState: "get_reg_value(register)"
    RegState-->>BPCond: "Register contents"
    BPCond->>Memory: "read_dbg_*word(address)"
    Memory-->>BPCond: "Vtable/function addresses"
    
    Note over BPCond: Analyze Call Context
    BPCond->>BPCond: "get_vtable_and_vfunc_addr()"
    BPCond->>BPCond: "get_fixed_name_for_object()"
    
    Note over BPCond, Database: Database Enhancement
    BPCond->>Database: "set_name() for functions"
    BPCond->>Database: "set_name() for vtables"
    BPCond->>Database: "add_struc() for vtable layout"
    BPCond->>Database: "add_cref() for cross-references"
```

Sources: [BPCond.py:93-141](), [BPCond64.py:92-141](), [BPCondAarch64.py:111-162]()

## Template System Architecture

The breakpoint condition handlers use a template-based approach where placeholder values are replaced by the static analysis phase:

| Template Variable | Purpose | Example Value |
|---|---|---|
| `<<<start_addr>>>` | Virtual call offset from segment base | `"12345"` |
| `<<<register_vtable>>>` | Register containing vtable pointer | `"rax"`, `"x0"` |
| `<<<offset>>>` | Function offset within vtable | `8`, `"*"` for dynamic |

```mermaid
flowchart LR
    subgraph "Template Processing"
        Template[Template File<br/>BPCond*.py]
        Placeholders["<<<start_addr>>><br/><<<register_vtable>>><br/><<<offset>>>"]
        VtableAddress[vtableAddress.py<br/>Static Analysis]
    end
    
    subgraph "Runtime Execution" 
        Condition[Populated Condition<br/>Code String]
        Debugger[IDA Debugger<br/>Execution Context]
        Handler[Runtime Handler<br/>Functions]
    end
    
    Template --> Placeholders
    VtableAddress --> Placeholders
    Placeholders --> Condition
    Condition --> Debugger
    Debugger --> Handler
```

Sources: [BPCond.py:115-118](), [BPCond64.py:115-118](), [BPCondAarch64.py:136-139]()

## Core Analysis Functions

### Address Resolution

The `get_vtable_and_vfunc_addr()` function extracts vtable and virtual function addresses from runtime register values:

```mermaid
flowchart TD
    subgraph "Address Resolution Logic"
        IsRef{"is_brac == -1<br/>(Reference Call)"}
        DirectReg["p_vtable_addr =<br/>get_reg_value(register)"]
        IndirectReg["p_vtable_addr =<br/>read_dbg_*word(register)"]
        CalcFunc["pv_func_addr =<br/>p_vtable_addr + offset"]
        ReadFunc["v_func_addr =<br/>read_dbg_*word(pv_func_addr)"]
        Return["return p_vtable_addr,<br/>v_func_addr"]
    end
    
    IsRef -->|Yes| DirectReg
    IsRef -->|No| IndirectReg
    DirectReg --> CalcFunc
    IndirectReg --> CalcFunc
    CalcFunc --> ReadFunc
    ReadFunc --> Return
```

Sources: [BPCond.py:25-41](), [BPCond64.py:25-41](), [BPCondAarch64.py:39-55]()

### Name Generation

The `get_fixed_name_for_object()` function generates meaningful names based on segment offsets:

| Input Condition | Generated Name Pattern | Example |
|---|---|---|
| Function name starts with `"sub_"` | `prefix + segment_offset` | `"vfunc_12345"` |
| Function name is empty | `prefix + segment_offset` | `"vtable_67890"` |
| Function has custom name | Keep existing name | `"MyVirtualFunction"` |

Sources: [BPCond.py:9-23](), [BPCond64.py:9-23](), [BPCondAarch64.py:23-37]()

## Database Enhancement Process

### Structure Creation

The dynamic analysis creates IDA structures to represent vtable layouts:

```mermaid
flowchart TD
    subgraph "Vtable Structure Creation"
        CreateStruct["create_vtable_struct()<br/>vtable_name + '_struct'"]
        AddStruc["add_struc(-1, struct_name, 0)"]
        CheckExists{"struct_id ==<br/>BADADDR?"}
        PopulateStruct["add_all_functions_to_struct()"]
        ApplyStruct["op_stroff() to instruction"]
        GetExisting["get_struc_id(struct_name)"]
    end
    
    CreateStruct --> AddStruc
    AddStruc --> CheckExists
    CheckExists -->|New Structure| PopulateStruct
    CheckExists -->|Exists| GetExisting
    PopulateStruct --> ApplyStruct
    GetExisting --> ApplyStruct
```

Sources: [BPCond.py:78-91](), [BPCond64.py:78-90](), [BPCondAarch64.py:97-109]()

### Function Enumeration

The `add_all_functions_to_struct()` function walks the vtable to enumerate all virtual functions:

| Step | Action | Implementation |
|---|---|---|
| 1 | Read vtable entry | `read_dbg_*word(p_vtable_addr + offset)` |
| 2 | Generate function name | `get_fixed_name_for_object(addr, "vfunc_")` |
| 3 | Set function name | `set_name(addr, name, SN_FORCE)` |
| 4 | Add struct member | `add_struc_member(struct_id, name, offset, FF_*WORD, -1, size)` |
| 5 | Add call comment | `set_member_cmt()` for origin tracking |

Sources: [BPCond.py:57-76](), [BPCond64.py:57-75](), [BPCondAarch64.py:71-94]()

## Architecture-Specific Differences

### Register and Memory Handling

| Architecture | Instruction Pointer | Memory Read Function | Pointer Size |
|---|---|---|---|
| Intel 32-bit | `eip` | `get_wide_dword()` | 4 bytes |
| Intel 64-bit | `rip` | `read_dbg_qword()` | 8 bytes |
| ARM64 | `pc` | `read_dbg_qword()` | 8 bytes |

### ARM64 Special Features

The ARM64 handler includes firmware-specific functionality through the `fix_arm_vtable()` function:

```mermaid
flowchart LR
    subgraph "ARM64 Vtable Fixing"
        CheckCode{"is_code(vfunc_addr)"}
        MakeCode["MakeCode(ea)"]
        MakeFunction["MakeFunction(ea)"]
        Success["Function Created"]
    end
    
    CheckCode -->|No| MakeCode
    MakeCode --> MakeFunction
    MakeFunction --> Success
    CheckCode -->|Yes| Success
```

Sources: [BPCondAarch64.py:8-20](), [BPCondAarch64.py:76-79]()

## Cross-Reference Generation

The handlers establish cross-references between virtual call sites and target functions:

| Reference Type | Function | Parameters |
|---|---|---|
| Code Reference | `add_cref()` | `(call_addr, target_addr, XREF_USER)` |
| Structure Reference | `op_stroff()` | `(instruction, operand, struct_id, 0)` |
| Member Comment | `set_member_cmt()` | `(struct_id, offset, comment, 1)` |

The comment system tracks call origins with the pattern: `"Was called from offset: <address>"`.

Sources: [BPCond.py:43-55](), [BPCond.py:110-111](), [BPCond64.py:110-111](), [BPCondAarch64.py:128-132]()

## Error Handling and Logging

Each handler implements error handling for common failure scenarios:

- Function name resolution failures
- Structure creation conflicts  
- Memory access violations
- Cross-reference generation errors

Error messages include context information like breakpoint addresses and hex-formatted values for debugging purposes.

Sources: [BPCond.py:139-141](), [BPCond64.py:139-141](), [BPCondAarch64.py:159-162]()

---

