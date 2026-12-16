<!-- source: DeepWiki mcp.deepwiki.com · repo 0xgalz/Virtuailor · page 4 Static Analysis Phase · fetched 2026-11-16 -->

# Static Analysis Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AddBP.py](AddBP.py)
- [Main.py](Main.py)
- [vtableAddress.py](vtableAddress.py)

</details>



## Purpose and Scope

The static analysis phase is the first stage of Virtuailor's vtable reconstruction process. This phase analyzes the target binary statically to identify potential virtual function calls, resolve their vtable addresses, and prepare conditional breakpoints for dynamic execution. The static analysis operates entirely within IDA Pro's database without requiring program execution.

For information about the dynamic execution that follows this phase, see [Dynamic Analysis Phase](#5). For the overall system architecture context, see [Architecture Overview](#3).

## Static Analysis Workflow

The static analysis phase follows a systematic workflow orchestrated by `Main.py` and executed across user-defined address ranges.

### Workflow Overview

```mermaid
flowchart TD
    START["User Executes Main.py"] --> GUI["GUI.VirtuailorBasicGUI"]
    GUI --> RANGE["User Selects Address Range"]
    RANGE --> SCAN["add_bp_to_virtual_calls()"]
    
    SCAN --> DETECT{"Virtual Call Detected?"}
    DETECT -->|"call/BLR with register"| ANALYZE["vtableAddress.write_vtable2file()"]
    DETECT -->|"No"| NEXT["Move to next instruction"]
    
    ANALYZE --> RESOLVE["get_con2_var_or_num()"]
    RESOLVE --> SUCCESS{"Resolution Success?"}
    SUCCESS -->|"Yes"| CONDITION["get_bp_condition()"]
    SUCCESS -->|"No"| NEXT
    
    CONDITION --> BP["AddBP.add()"]
    BP --> NEXT
    NEXT --> MORE{"More instructions?"}
    MORE -->|"Yes"| SCAN
    MORE -->|"No"| END["Analysis Complete"]
```

Sources: [Main.py:29-38](), [Main.py:47-58](), [vtableAddress.py:121-162]()

### Main Orchestration Process

The orchestration begins in `Main.py` with address range selection and systematic instruction scanning:

```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "Main.py"
    participant G as "GUI.VirtuailorBasicGUI"
    participant V as "vtableAddress"
    participant A as "AddBP"
    
    U->>M: "Execute Main.py"
    M->>G: "VirtuailorBasicGUI(set_values, ranges)"
    G->>U: "Display address range dialog"
    U->>G: "Select start/end addresses"
    G->>M: "Return selected range"
    
    loop "For each instruction in range"
        M->>M: "Check instruction mnemonic"
        alt "Virtual call detected"
            M->>V: "write_vtable2file(cur_addr)"
            V->>V: "Analyze vtable address"
            V->>M: "Return condition, bp_address"
            M->>A: "add(bp_address, condition)"
        end
    end
```

Sources: [Main.py:47-58](), [GUI.py](), [Main.py:29-38]()

## Virtual Call Detection

The system identifies virtual function calls by examining instruction mnemonics and operands for register-based indirect calls.

### Detection Criteria

Virtual calls are detected using these criteria in `add_bp_to_virtual_calls()`:

| Architecture | Instruction | Operand Pattern |
|--------------|-------------|-----------------|
| Intel | `call` | Register from `REGISTERS` list |
| ARM64 | `BLR` | Register from `REGISTERS` list |

The `REGISTERS` constant defines supported registers across architectures:

```mermaid
graph TB
    REGS["REGISTERS constant"] --> INTEL32["Intel 32-bit<br/>eax, ebx, ecx, edx"]
    REGS --> INTEL64["Intel 64-bit<br/>rax, rbx, rcx, rdx, rdi, rsi, r8-r15"]
    REGS --> ARM64["ARM64<br/>X0-X31"]
    
    DETECT["Virtual Call Detection"] --> CHECK{"Instruction mnemonic?"}
    CHECK -->|"call"| INTEL_CHECK["Check Intel registers"]
    CHECK -->|"BLR"| ARM_CHECK["Check ARM registers"]
    
    INTEL_CHECK --> MATCH1{"Register match?"}
    ARM_CHECK --> MATCH2{"Register match?"}
    MATCH1 -->|"Yes"| PROCESS["Process as virtual call"]
    MATCH2 -->|"Yes"| PROCESS
```

Sources: [vtableAddress.py:11-13](), [Main.py:33-37]()

## Vtable Address Resolution

The core analysis engine `vtableAddress.py` resolves vtable addresses by tracing register assignments backward from virtual call sites.

### Architecture Detection

The system first determines the target architecture and address size:

```mermaid
flowchart TD
    START["get_processor_architecture()"] --> INFO["idaapi.get_inf_structure()"]
    INFO --> PROC{"procName?"}
    PROC -->|"ARM"| ARM_ARCH["arch = 'ARM'"]
    PROC -->|"Other"| INTEL_ARCH["arch = 'Intel'"]
    
    ARM_ARCH --> BITS{"is_64bit()?"}
    INTEL_ARCH --> BITS
    BITS -->|"Yes"| ARCH64["Return (arch, True)"]
    BITS -->|"No"| ARCH32["Return (arch, False)"]
    ARCH32 --> CHECK_ARM{"ARM 32-bit?"}
    CHECK_ARM -->|"Yes"| ERROR["Return ('Error', False)"]
    CHECK_ARM -->|"No"| ARCH32
```

Sources: [vtableAddress.py:16-26]()

### Register Tracing Algorithm

The `get_con2_var_or_num()` function implements backward tracing to find vtable register assignments:

```mermaid
flowchart TD
    ENTRY["get_con2_var_or_num(register, cur_addr)"] --> INIT["start_addr = function start<br/>cur_addr = prev_head(cur_addr)"]
    INIT --> ARCH["get_arch_dct()"]
    ARCH --> LOOP{"cur_addr >= start_addr?"}
    
    LOOP -->|"Yes"| CHECK_INSN{"Instruction type?"}
    LOOP -->|"No"| FAIL["Return 'out of the function', -1"]
    
    CHECK_INSN -->|"mov/LDR + target register"| PARSE["Parse operand"]
    CHECK_INSN -->|"call (not guard/nullsub)"| WARNING["Print warning<br/>Set cur_addr = start_addr"]
    CHECK_INSN -->|"Other"| CONTINUE["cur_addr = prev_head()"]
    
    PARSE --> SEPARATOR{"Contains separator?"}
    SEPARATOR -->|"Yes"| EXTRACT_OFFSET["Extract register + offset"]
    SEPARATOR -->|"No"| EXTRACT_REG["Extract register only<br/>offset = '0'"]
    
    EXTRACT_OFFSET --> SUCCESS["Return register, offset, addr"]
    EXTRACT_REG --> SUCCESS
    CONTINUE --> LOOP
    WARNING --> LOOP
```

Sources: [vtableAddress.py:56-99]()

### Architecture-Specific Configuration

The `get_arch_dct()` function provides architecture-specific parsing parameters:

| Architecture | Opcode | Separator | Value Offset |
|--------------|--------|-----------|--------------|
| Intel | `mov` | `+` | 1 |
| ARM | `LDR` | `,` | 2 |

Sources: [vtableAddress.py:38-53]()

## Breakpoint Condition Generation

Once vtable addresses are resolved, the system generates architecture-specific breakpoint conditions for dynamic analysis.

### Template System

The `get_bp_condition()` function loads and customizes architecture-specific template files:

```mermaid
graph TB
    INPUT["get_bp_condition(start_addr, register, offset)"] --> ARCH_DETECT["get_processor_architecture()"]
    ARCH_DETECT --> FILE_SELECT{"Architecture?"}
    
    FILE_SELECT -->|"Intel 32-bit"| BP32["BPCond.py"]
    FILE_SELECT -->|"Intel 64-bit"| BP64["BPCond64.py"]
    FILE_SELECT -->|"ARM64"| BPARM["BPCondAarch64.py"]
    
    BP32 --> LOAD["Load template file"]
    BP64 --> LOAD
    BPARM --> LOAD
    
    LOAD --> REPLACE["Template substitution"]
    REPLACE --> SUB1["Replace <<<start_addr>>>"]
    SUB1 --> SUB2["Replace <<<register_vtable>>>"]
    SUB2 --> SUB3["Replace <<<offset>>>"]
    SUB3 --> OUTPUT["Return customized condition"]
```

Sources: [vtableAddress.py:102-118]()

### Template Substitution

The template system performs three key substitutions:

| Placeholder | Replacement | Purpose |
|-------------|-------------|---------|
| `<<<start_addr>>>` | Virtual call address | Identifies call site |
| `<<<register_vtable>>>` | Register name | Specifies vtable register |
| `<<<offset>>>` | Numeric offset | Function index in vtable |

Sources: [vtableAddress.py:114-116]()

## Integration with Breakpoint Management

The static analysis phase concludes by creating conditional breakpoints through the `AddBP` module.

### Breakpoint Creation Flow

```mermaid
sequenceDiagram
    participant M as "Main.py"
    participant V as "vtableAddress"
    participant A as "AddBP"
    participant I as "IDA Pro APIs"
    
    M->>V: "write_vtable2file(addr)"
    V->>V: "Analyze vtable address"
    V->>V: "Generate condition template"
    V->>M: "Return (condition, bp_address)"
    
    alt "Valid condition"
        M->>A: "add(bp_address, condition)"
        A->>A: "Create Condition(7, condition)"
        A->>A: "Create AddBreakPoint(ea, cond)"
        A->>I: "add_bpt(address, BPT_SOFT)"
        A->>I: "update_bpt(condition)"
    end
```

Sources: [Main.py:35-37](), [AddBP.py:91-103](), [AddBP.py:18-27]()

### Condition Object Structure

The `AddBP` module uses a `Condition` class with type-based condition management:

| Type | Purpose | Usage |
|------|---------|--------|
| 0 | get_return_address | Default condition |
| 7 | debug | Custom user conditions |
| Other | Empty condition | Fallback |

Sources: [AddBP.py:33-69]()

## Error Handling and Edge Cases

The static analysis phase includes several error handling mechanisms:

### Architecture Validation
- Unsupported architectures return error messages
- ARM 32-bit is explicitly unsupported
- Invalid processor information is handled gracefully

### Vtable Resolution Failures
- Out-of-function searches return failure codes
- Function calls interrupt vtable tracing with warnings
- Offset parsing handles hexadecimal and decimal formats

### Breakpoint Setting Conditions
- Structure conflicts prevent duplicate breakpoint creation
- Invalid register names are filtered out
- Empty conditions are handled appropriately

Sources: [vtableAddress.py:51-53](), [vtableAddress.py:87-97](), [vtableAddress.py:154-161]()

---

