<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 6 Action System · fetched 2026-11-16 -->

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/yagiaction.hh](yagi/include/yagiaction.hh)
- [yagi/src/yagiaction.cc](yagi/src/yagiaction.cc)

</details>



The Action System provides an extensible framework for enhancing decompilation through specialized transformations applied during the analysis process. This system allows Yagi to perform variable renaming, type loading, architecture-specific optimizations, and other enhancements that improve the quality and accuracy of decompiled code.

For information about the core decompilation process, see [Core Decompilation Engine](#3). For details about type and symbol resolution, see [Type and Symbol Management](#5).

## Overview

The Action System in Yagi extends Ghidra's action framework with custom actions that integrate IDA Pro's analysis data into the decompilation process. Each action represents a specific transformation or enhancement that can be applied to function data during decompilation.

```mermaid
graph TB
    subgraph "Ghidra Framework"
        Action["Action (Base Class)"]
        ActionGroupList["ActionGroupList"]
        Funcdata["Funcdata"]
    end
    
    subgraph "Yagi Action System"
        ActionSyncStackVar["ActionSyncStackVar"]
        ActionRenameVar["ActionRenameVar"] 
        ActionLoadLocalScope["ActionLoadLocalScope"]
        ActionMIPST9Optimization["ActionMIPST9Optimization"]
        ActionAddeBPFSyscall["ActionAddeBPFSyscall"]
    end
    
    subgraph "Integration Points"
        YagiArchitecture["YagiArchitecture"]
        SymbolDatabase["Symbol Database"]
        TypeManager["TypeManager"]
    end
    
    Action --> ActionSyncStackVar
    Action --> ActionRenameVar
    Action --> ActionLoadLocalScope
    Action --> ActionMIPST9Optimization
    Action --> ActionAddeBPFSyscall
    
    ActionSyncStackVar --> YagiArchitecture
    ActionRenameVar --> YagiArchitecture
    ActionLoadLocalScope --> YagiArchitecture
    ActionMIPST9Optimization --> YagiArchitecture
    ActionAddeBPFSyscall --> YagiArchitecture
    
    YagiArchitecture --> SymbolDatabase
    YagiArchitecture --> TypeManager
    
    ActionGroupList --> Action
    Funcdata --> Action
```

Sources: [yagi/include/yagiaction.hh:1-120](), [yagi/src/yagiaction.cc:1-50]()

## Action Base Framework

All Yagi actions inherit from Ghidra's `Action` base class and implement the standard action interface. Each action is configured to run once per function during decompilation and belongs to a specific action group.

| Action Class | Purpose | Space Target |
|--------------|---------|--------------|
| `ActionSyncStackVar` | Synchronize stack variable names with IDA frame | stack |
| `ActionRenameVar` | Apply variable renames from IDA netnodes | configurable |
| `ActionLoadLocalScope` | Load type information into local scope | configurable |
| `ActionMIPST9Optimization` | Insert T9 register context for MIPS | register |
| `ActionAddeBPFSyscall` | Add eBPF syscall function definitions | syscall |

### Action Interface

Every action implements the core interface methods:

```mermaid
classDiagram
    class Action {
        +apply(Funcdata& data) int4
        +clone(ActionGroupList& grouplist) Action*
        +getGroup() string
    }
    
    class ActionSyncStackVar {
        +ActionSyncStackVar(string& g)
        +apply(Funcdata& data) int4
        +clone(ActionGroupList& grouplist) ActionSyncStackVar*
    }
    
    class ActionRenameVar {
        -m_space: string
        +ActionRenameVar(string& g, string& space)
        +apply(Funcdata& data) int4
        +clone(ActionGroupList& grouplist) ActionRenameVar*
    }
    
    Action <|-- ActionSyncStackVar
    Action <|-- ActionRenameVar
```

Sources: [yagi/include/yagiaction.hh:14-49](), [yagi/src/yagiaction.cc:13-82]()

## Variable Management Actions

### ActionSyncStackVar

This action synchronizes stack variable names between Ghidra's analysis and IDA Pro's frame structure. It iterates through all local scope symbols in the stack space and applies names found in IDA's frame database.

```mermaid
sequenceDiagram
    participant Action as "ActionSyncStackVar"
    participant Funcdata as "Funcdata"
    participant Arch as "YagiArchitecture" 
    participant SymDB as "Symbol Database"
    participant Scope as "Local Scope"
    
    Action->>Arch: get symbol database
    Action->>Funcdata: getScopeLocal()
    Action->>Funcdata: iterate symbols
    
    loop "For each stack symbol"
        Action->>SymDB: findStackVar(offset, size)
        alt "Name found in IDA frame"
            Action->>Funcdata: findHigh(symbol name)
            Action->>Scope: renameSymbol(symbol, new_name)
            Action->>Arch: log rename operation
        end
    end
```

The action processes stack variables by:
1. Finding the function symbol in the database [yagi/src/yagiaction.cc:16]()
2. Iterating through local scope symbols [yagi/src/yagiaction.cc:17-44]()
3. Checking for stack space symbols [yagi/src/yagiaction.cc:21]()
4. Looking up corresponding IDA frame variable names [yagi/src/yagiaction.cc:23-26]()
5. Applying renames when matches are found [yagi/src/yagiaction.cc:34-39]()

Sources: [yagi/src/yagiaction.cc:13-46](), [yagi/include/yagiaction.hh:14-26]()

### ActionRenameVar  

This action applies variable renames stored in IDA netnodes for different address spaces. It supports renaming variables in stack, register, and constant spaces based on operation addresses.

The action operates by:
1. Iterating through all operations in the function [yagi/src/yagiaction.cc:57-59]()
2. Looking up rename information for each operation address [yagi/src/yagiaction.cc:63]()
3. Handling space name mapping (const → stack) [yagi/src/yagiaction.cc:65-69]()
4. Finding symbols at the specified address and use point [yagi/src/yagiaction.cc:71]()
5. Applying renames and setting name locks [yagi/src/yagiaction.cc:74-78]()

Sources: [yagi/src/yagiaction.cc:52-82](), [yagi/include/yagiaction.hh:33-49]()

### ActionLoadLocalScope

This action loads type information from IDA's analysis into Ghidra's local scope, creating properly typed symbols for variables that don't already exist in the scope.

The loading process:
1. Searches for type information at operation addresses [yagi/src/yagiaction.cc:95-96]()
2. Maps address spaces (const → stack for type consistency) [yagi/src/yagiaction.cc:98-102]()
3. Handles different use point strategies for stack vs other spaces [yagi/src/yagiaction.cc:107-111]()
4. Creates new symbols with type information when not present [yagi/src/yagiaction.cc:115-128]()
5. Sets type locks to preserve the loaded information [yagi/src/yagiaction.cc:126]()

Sources: [yagi/src/yagiaction.cc:85-133](), [yagi/include/yagiaction.hh:52-69]()

## Architecture-Specific Actions

### ActionMIPST9Optimization

This MIPS-specific action addresses the T9 register convention where T9 must contain the function address when calling certain functions. The action inserts a COPY operation at the function start to establish this context.

```mermaid
graph LR
    FuncStart["Function Start"] --> NewPcode["CPUI_COPY Operation"]
    NewPcode --> T9["t9 = funcAddr"]
    T9 --> RestOfFunction["Rest of Function"]
    
    subgraph "Operation Details"
        Input["funcAddr (constant)"]
        Output["t9 register"]
        Input --> NewPcode
        NewPcode --> Output
    end
```

Implementation details:
1. Gets function address and architecture address size [yagi/src/yagiaction.cc:139-140]()
2. Finds the first operation in the function [yagi/src/yagiaction.cc:144-145]()
3. Locates the T9 register address [yagi/src/yagiaction.cc:148]()
4. Creates a new COPY operation [yagi/src/yagiaction.cc:154-157]()
5. Inserts the operation at function beginning [yagi/src/yagiaction.cc:158]()

Sources: [yagi/src/yagiaction.cc:136-161](), [yagi/include/yagiaction.hh:72-87]()

### ActionAddeBPFSyscall

This action provides comprehensive eBPF syscall support by adding function definitions for all eBPF helper functions to the syscall address space. It defines over 100 syscall functions with proper prototypes.

```mermaid
graph TB
    subgraph "eBPF Syscall Categories"
        MapOps["Map Operations<br/>bpf_map_lookup_elem<br/>bpf_map_update_elem<br/>bpf_map_push_elem"]
        NetOps["Network Operations<br/>bpf_skb_store_bytes<br/>bpf_skb_load_bytes<br/>bpf_l3_csum_replace"]
        TraceOps["Tracing Operations<br/>bpf_trace_printk<br/>bpf_get_current_pid_tgid<br/>bpf_probe_read"]
        TimeOps["Time Operations<br/>bpf_ktime_get_ns<br/>bpf_jiffies64<br/>bpf_ktime_get_boot_ns"]
    end
    
    subgraph "Type System"
        INT["INT (8-byte)"]
        PTR["PTR (pointer)"] 
        STR["STR (string pointer)"]
        U32["U32 (4-byte unsigned)"]
        U64["U64 (8-byte unsigned)"]
    end
    
    MapOps --> PTR
    NetOps --> U32
    TraceOps --> STR
    TimeOps --> U64
```

The action uses helper macros for type definitions [yagi/src/yagiaction.cc:195-203]() and systematically adds syscalls by:
1. Using the `addSyscall` helper method [yagi/src/yagiaction.cc:164-191]()
2. Creating function symbols in syscall space [yagi/src/yagiaction.cc:176-177]()
3. Setting up function prototypes with parameters [yagi/src/yagiaction.cc:179-190]()
4. Supporting variadic functions where needed [yagi/src/yagiaction.cc:189]()

Major syscall categories include:
- Map operations (lookup, update, delete) [yagi/src/yagiaction.cc:215-229]()
- Network packet manipulation [yagi/src/yagiaction.cc:255-299]()
- System information queries [yagi/src/yagiaction.cc:301-305]()
- Tracing and debugging helpers [yagi/src/yagiaction.cc:231-247]()

Sources: [yagi/src/yagiaction.cc:164-1467](), [yagi/include/yagiaction.hh:90-117]()

## Action Execution Flow

Actions are applied during the decompilation process as part of Ghidra's rule-based transformation system. Each action is configured to run once per function and integrates with the YagiArchitecture to access IDA-specific data.

```mermaid
sequenceDiagram
    participant Decompiler as "GhidraDecompiler"
    participant Architecture as "YagiArchitecture"
    participant ActionSys as "Action System"
    participant Actions as "Individual Actions"
    participant SymDB as "Symbol Database"
    
    Decompiler->>Architecture: performActions()
    Architecture->>ActionSys: execute action group
    
    loop "For each registered action"
        ActionSys->>Actions: apply(Funcdata)
        Actions->>Architecture: getSymbolDatabase()
        Actions->>SymDB: query symbol/type info
        Actions->>Actions: transform function data
        Actions->>Architecture: log changes
    end
    
    ActionSys->>Architecture: actions complete
    Architecture->>Decompiler: transformation results
```

The execution flow ensures that:
1. Actions run in the appropriate phase of decompilation
2. IDA Pro data is properly integrated through the YagiArchitecture
3. Symbol and type information is consistently applied
4. Changes are logged for debugging and verification

Sources: [yagi/src/yagiaction.cc:13-46](), [yagi/src/yagiaction.cc:52-82](), [yagi/src/yagiaction.cc:85-133]()

---

