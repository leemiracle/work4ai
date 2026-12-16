<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 4 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [tests/end_to_end/asm-arith/test-flags.txt](tests/end_to_end/asm-arith/test-flags.txt)
- [tests/end_to_end/asm-arith/test-out.c](tests/end_to_end/asm-arith/test-out.c)
- [tests/end_to_end/asm-arith/test.s](tests/end_to_end/asm-arith/test.s)

</details>



This page provides an overview of m2c's multi-architecture support system and the abstractions that enable decompilation of MIPS, ARM, and PowerPC assembly code. It describes the plugin-style architecture system, common interfaces that each backend implements, and architecture-specific considerations.

For detailed information about individual architecture backends, see [MIPS Backend](#4.1), [ARM Backend](#4.2), and [PowerPC Backend](#4.3). For information about the overall decompilation pipeline that uses these backends, see [Decompilation Pipeline](#3.1).

## Architecture Abstraction Hierarchy

m2c uses a layered inheritance hierarchy to organize architecture-specific functionality. Each layer adds progressively more complex capabilities, from basic assembly parsing through control flow analysis to final IR translation.

**Architecture Abstraction Layers**

```mermaid
graph TB
    ArchAsmParsing["ArchAsmParsing<br/>asm_instruction.py<br/>- all_regs<br/>- aliased_regs<br/>- normalize_instruction()"]
    ArchAsm["ArchAsm<br/>instruction.py<br/>+ arch enum<br/>+ re_comment<br/>+ register sets<br/>+ missing_return()<br/>+ parse()"]
    ArchFlowGraph["ArchFlowGraph<br/>flow_graph.py<br/>+ asm_patterns<br/>+ simplify_ir()"]
    Arch["Arch<br/>translate.py<br/>+ home_space_size<br/>+ base_return_regs<br/>+ function_abi()<br/>+ function_return()<br/>+ ir_patterns"]
    
    MipsArch["MipsArch<br/>arch_mips.py"]
    ArmArch["ArmArch<br/>arch_arm.py"]
    PpcArch["PpcArch<br/>arch_ppc.py"]
    
    ArchAsmParsing --> ArchAsm
    ArchAsm --> ArchFlowGraph
    ArchFlowGraph --> Arch
    
    Arch --> MipsArch
    Arch --> ArmArch
    Arch --> PpcArch
    
    style ArchAsmParsing fill:#f9f9f9
    style ArchAsm fill:#f9f9f9
    style ArchFlowGraph fill:#f9f9f9
    style Arch fill:#f9f9f9
```

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-42](), [m2c/translate.py:79-123]()

### Layer Responsibilities

| Layer | Primary Responsibility | Key Methods/Attributes |
|-------|----------------------|----------------------|
| `ArchAsmParsing` | Basic instruction parsing and register aliasing | `normalize_instruction()`, `all_regs`, `aliased_regs`, `supports_dollar_regs` |
| `ArchAsm` | Architecture identification and instruction creation | `parse()`, `missing_return()`, `arch`, `re_comment`, register sets |
| `ArchFlowGraph` | Control flow and pattern simplification | `asm_patterns`, `simplify_ir()` |
| `Arch` | ABI, calling conventions, and IR translation | `function_abi()`, `function_return()`, `home_space_size`, `ir_patterns` |

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-42](), [m2c/translate.py:79-123]()

## Core Components Each Backend Implements

Each architecture backend (MIPS, ARM, PowerPC) must provide implementations for several critical components that enable the decompiler to understand and translate architecture-specific assembly code.

**Architecture Backend Components**

```mermaid
graph LR
    subgraph "Assembly Level"
        A1["Register Definitions<br/>all_regs, saved_regs, temp_regs"]
        A2["Instruction Normalization<br/>normalize_instruction()"]
        A3["Instruction Parsing<br/>parse()"]
    end
    
    subgraph "Control Flow Level"
        B1["ASM Pattern Matching<br/>asm_patterns list"]
        B2["IR Simplification<br/>simplify_ir()"]
    end
    
    subgraph "Translation Level"
        C1["Calling Convention<br/>function_abi()"]
        C2["Return Values<br/>function_return()"]
        C3["Instruction Translation<br/>eval_fn implementations"]
    end
    
    A1 --> A3
    A2 --> A3
    A3 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> C3
    C2 --> C3
```

Sources: [m2c/arch_mips.py:1-100](), [m2c/arch_arm.py:974-1006](), [m2c/arch_ppc.py:421-500]()

### Register Definitions

Each backend defines its register sets to guide type inference and register allocation during decompilation:

```mermaid
graph TD
    AllRegs["all_regs<br/>Complete register set"]
    ArgRegs["argument_regs<br/>Function parameters"]
    SavedRegs["saved_regs<br/>Callee-saved"]
    TempRegs["temp_regs<br/>Caller-saved"]
    ReturnRegs["all_return_regs<br/>Return values"]
    SimpleTemp["simple_temp_regs<br/>Scratch registers"]
    
    AllRegs --> ArgRegs
    AllRegs --> SavedRegs
    AllRegs --> TempRegs
    AllRegs --> ReturnRegs
    TempRegs --> SimpleTemp
```

**Example: ARM Register Definitions**

| Register Set | Registers | Purpose |
|-------------|-----------|---------|
| `argument_regs` | r0-r3 | Function arguments |
| `saved_regs` | r4-r11, lr | Callee-saved registers |
| `simple_temp_regs` | r12 | Scratch register |
| `all_return_regs` | r0, r1 | Return values |
| `stack_pointer_reg` | sp | Stack pointer |
| `return_address_reg` | lr | Link register |

Sources: [m2c/arch_arm.py:982-1006](), [m2c/arch_mips.py:564-605](), [m2c/arch_ppc.py:429-510]()

### Instruction Normalization

The `normalize_instruction()` method standardizes instruction formats before parsing. This handles:
- Architecture-specific syntax variations (e.g., UAL vs pre-UAL on ARM)
- Pseudo-instructions expansion
- Instruction simplification

**Example: ARM Normalization Steps**

1. Strip `.n` and `.w` width specifiers: `adds.w` → `adds`
2. Handle pre-UAL to UAL conversion for Thumb instructions
3. Expand pseudo-instructions: `cpy` → `mov`, `neg` → `rsb`
4. Normalize multi-operand instructions to three-operand form
5. Expand load/store with writeback into separate instructions

Sources: [m2c/arch_arm.py:1039-1120](), [m2c/arch_mips.py:638-671](), [m2c/arch_ppc.py:685-755]()

### Pattern Matching Systems

Each backend defines two types of patterns to recognize and simplify code sequences:

**Pattern Types**

```mermaid
graph LR
    ASM["ASM Patterns<br/>asm_patterns<br/>Match at parse time"]
    IR["IR Patterns<br/>ir_patterns<br/>Match using dataflow"]
    
    ASM --> NormAsm["Normalized Assembly"]
    IR --> FlowGraph["Flow Graph with<br/>dependency analysis"]
    
    NormAsm --> Simplified["Simplified Assembly"]
    FlowGraph --> Simplified
```

**ASM Patterns** (defined in `asm_patterns` list):
- Match consecutive assembly instructions
- Applied during initial parsing
- Used for compiler-specific idioms and optimizations
- Example: ARM's `ConditionalInstrPattern` converts conditional execution to branches

**IR Patterns** (defined in `ir_patterns` list):
- Match based on register dependencies across instructions
- Applied after control flow analysis
- Can match reordered/interleaved instructions
- Example: PowerPC's `FloatishToSintIrPattern` recognizes float-to-int conversions

Sources: [m2c/arch_arm.py:448-867](), [m2c/arch_ppc.py:98-418](), [m2c/arch_mips.py:175-531](), [m2c/asm_pattern.py:1-50](), [m2c/ir_pattern.py:42-100]()

## Target Selection and Configuration

Architecture backends are selected using the `--target` command-line flag with a target triple format: `architecture-compiler-language`.

**Target Triple Components**

```mermaid
graph LR
    Triple["Target Triple<br/>--target=arch-compiler-lang"]
    
    Arch["Architecture<br/>mips, arm, ppc"]
    Compiler["Compiler<br/>ido, gcc, mwcc, armcc"]
    Lang["Language<br/>c, c++"]
    
    Triple --> Arch
    Triple --> Compiler
    Triple --> Lang
    
    Arch --> Select["Selected Backend<br/>MipsArch / ArmArch / PpcArch"]
    Compiler --> Patterns["Compiler-specific<br/>patterns & behavior"]
    Lang --> Demangling["Name demangling<br/>for C++"]
```

**Supported Target Triples**

| Architecture | Compilers | Example Targets |
|-------------|-----------|----------------|
| MIPS | ido, gcc | `mips-ido-c`, `mips-gcc-c++` |
| ARM | gcc, armcc | `arm-gcc-c`, `arm-armcc-c++` |
| PowerPC | mwcc, gcc | `ppc-mwcc-c++`, `ppc-gcc-c` |

Sources: [m2c/options.py:80-150](), [m2c/arch_mips.py:532-563](), [m2c/arch_arm.py:974-981](), [m2c/arch_ppc.py:421-428]()

## Architecture-Specific Features

Different architectures have unique characteristics that require specialized handling in the decompiler.

**Architecture Distinguishing Features**

```mermaid
graph TB
    subgraph "MIPS Features"
        M1["Delay Slots<br/>has_delay_slot=True"]
        M2["Branch Likely<br/>is_branch_likely=True"]
        M3["Hi/Lo Registers<br/>MULT_HI, MULTU_HI"]
    end
    
    subgraph "ARM Features"
        A1["Conditional Execution<br/>Instruction suffixes"]
        A2["Barrel Shifter<br/>Inline shift operations"]
        A3["Unified Assembly<br/>UAL vs pre-UAL syntax"]
    end
    
    subgraph "PowerPC Features"
        P1["Link Register<br/>Function calls via lr"]
        P2["Condition Register<br/>cr0_lt, cr0_gt, cr0_eq"]
        P3["Paired Singles<br/>psq_st, psq_l"]
    end
```

Sources: [m2c/arch_mips.py:1-100](), [m2c/arch_arm.py:1-200](), [m2c/arch_ppc.py:1-100]()

### MIPS-Specific Handling

**Delay Slots**: MIPS branch and jump instructions execute their following instruction (delay slot) before the branch takes effect. m2c handles this by:
- Marking instructions with `has_delay_slot=True`
- Ensuring delay slot instructions are parsed with the branch
- Normalizing branch-likely patterns where delay slot is conditional

**Division Patterns**: MIPS lacks native integer division instructions. Compilers emit complex patterns with checks for division by zero and overflow. m2c recognizes patterns like `DivPattern`, `DivuPattern`, `ModP2Pattern` to simplify these back to division operations.

Sources: [m2c/arch_mips.py:175-304](), [m2c/flow_graph.py:211-277]()

### ARM-Specific Handling

**Conditional Execution**: Most ARM instructions can be conditionally executed based on condition flags (eq, ne, cs, etc.). The `ConditionalInstrPattern` converts sequences of conditional instructions into structured if/else blocks:

```mermaid
graph LR
    Cond["movne r0, #1<br/>moveq r0, #0"]
    Branch["bne .label<br/>mov r0, #0<br/>.label:<br/>mov r0, #1"]
    
    Cond -->|ConditionalInstrPattern| Branch
```

**Barrel Shifter**: ARM allows the second operand of data processing instructions to be shifted inline. The `ShiftedRegPattern` extracts these into separate shift instructions for clearer decompilation.

Sources: [m2c/arch_arm.py:560-673](), [m2c/arch_arm.py:795-866](), [m2c/asm_instruction.py:13]()

### PowerPC-Specific Handling

**Condition Register**: PowerPC uses a dedicated condition register (CR) with fields like `cr0_lt`, `cr0_gt`, `cr0_eq`. The `FcmpoCrorPattern` recognizes compound floating-point comparisons that use `cror` to combine condition bits.

**Integer-Float Conversions**: PowerPC lacks direct integer-to-float conversion instructions. Compilers use complex patterns involving the stack and magic constants. m2c defines IR patterns like `SintToDoubleIrPattern` and `UintToFloatIrPattern` to recognize and simplify these.

Sources: [m2c/arch_ppc.py:98-121](), [m2c/arch_ppc.py:350-418]()

## Calling Conventions (ABI)

Each architecture backend implements `function_abi()` to define how function parameters and return values are passed. This varies by architecture and compiler.

**ABI Component Flow**

```mermaid
graph TB
    FnSig["Function Signature<br/>from context"]
    LikelyRegs["Likely Register Usage<br/>from flow analysis"]
    
    FnSig --> FnAbi["function_abi()"]
    LikelyRegs --> FnAbi
    
    FnAbi --> ArgSlots["AbiArgSlot List<br/>Parameters"]
    FnAbi --> PossibleRegs["Possible Args<br/>For varargs"]
    
    ArgSlots --> Stack["Stack Locations"]
    ArgSlots --> Regs["Register Locations"]
    
    style FnAbi fill:#f0f0f0
```

**Parameter Passing Example: ARM**

| Parameter | Type | Location |
|-----------|------|----------|
| param1 | int/ptr | r0 |
| param2 | int/ptr | r1 |
| param3 | int/ptr | r2 |
| param4 | int/ptr | r3 |
| param5+ | any | Stack (offset 0, 4, 8...) |
| float/double | varies | Depends on hard/soft float ABI |

**Return Value Handling**

The `function_return()` method maps function call results to registers:

```mermaid
graph LR
    FnCall["Function Call<br/>Expression"]
    
    FnReturn["function_return()"]
    
    FnCall --> FnReturn
    
    FnReturn --> R0["Register r0/r3<br/>Primary return"]
    FnReturn --> R1["Register r1/r4<br/>Secondary (64-bit)"]
    FnReturn --> F1["Float Register<br/>f1/fr1"]
```

Sources: [m2c/arch_arm.py:1508-1587](), [m2c/arch_mips.py:1286-1380](), [m2c/arch_ppc.py:1142-1244](), [m2c/translate.py:86-113]()

## Architecture Registration and Initialization

The architecture backends are instantiated based on the target specification. Each backend is a singleton class that provides all architecture-specific logic.

**Architecture Instantiation**

```mermaid
graph TB
    Options["Options<br/>--target=arch-compiler-lang"]
    Target["Target Object<br/>options.py"]
    
    Options --> Target
    
    Target --> ArchSelect{"Architecture?"}
    
    ArchSelect -->|"MIPS"| MipsArch["MipsArch()<br/>arch_mips.py"]
    ArchSelect -->|"ARM"| ArmArch["ArmArch()<br/>arch_arm.py"]
    ArchSelect -->|"PPC"| PpcArch["PpcArch()<br/>arch_ppc.py"]
    
    MipsArch --> GlobalInfo["GlobalInfo<br/>stores arch instance"]
    ArmArch --> GlobalInfo
    PpcArch --> GlobalInfo
```

The selected architecture instance is stored in `GlobalInfo.arch` and is accessible throughout the decompilation pipeline.

Sources: [m2c/options.py:80-150](), [m2c/translate.py:1955-2008](), [m2c/main.py:1-100]()

---

