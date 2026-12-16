<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 5 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.config.yaml](cspell.config.yaml)
- [include/ArchProcessor.h](include/ArchProcessor.h)
- [include/RegisterRef.h](include/RegisterRef.h)
- [src/arch/arm-generic/ArchProcessor.cpp](src/arch/arm-generic/ArchProcessor.cpp)
- [src/arch/arm-generic/RegisterViewModel.cpp](src/arch/arm-generic/RegisterViewModel.cpp)
- [src/arch/arm-generic/RegisterViewModel.h](src/arch/arm-generic/RegisterViewModel.h)
- [src/arch/x86-generic/ArchProcessor.cpp](src/arch/x86-generic/ArchProcessor.cpp)
- [src/capstone-edb/Instruction.cpp](src/capstone-edb/Instruction.cpp)
- [src/capstone-edb/include/Instruction.h](src/capstone-edb/include/Instruction.h)
- [src/capstone-edb/include/Operand.h](src/capstone-edb/include/Operand.h)
- [src/test/Test.cpp](src/test/Test.cpp)

</details>



This page covers edb's multi-architecture support system, which provides debugging capabilities across different CPU architectures including x86/x86-64 and ARM. The architecture support layer abstracts instruction analysis, register management, and architecture-specific debugging features through a unified interface.

For platform-specific debugging implementations (Linux, Windows, BSD), see [Platform Support](#4). For details about the plugin system that loads architecture processors, see [Plugin System](#3.2).

## Architecture Abstraction Layer

edb implements architecture support through a base `ArchProcessor` class that provides a common interface for architecture-specific operations. Each supported CPU architecture has its own implementation that handles instruction analysis, register management, and debugging semantics specific to that architecture.

### Architecture Processor Hierarchy

```mermaid
classDiagram
    class ArchProcessor {
        +updateInstructionInfo(address) QStringList
        +canStepOver(inst) bool
        +isFilling(inst) bool
        +isExecuted(inst, state) bool
        +getEffectiveAddress(inst, op, state) Result
        +setupRegisterView()
        +updateRegisterView(region_name, state)
        +registerViewModel() RegisterViewModelBase
        +aboutToResume()
        +reset()
    }
    
    class x86ArchProcessor {
        +resolve_function_parameters()
        +analyze_syscall()
        +analyze_operands()
        +analyze_jump()
        +analyze_call()
        +analyze_return()
        +is_jcc_taken()
        +format_argument()
    }
    
    class ARMArchProcessor {
        +getOperandValueGPR()
        +adjustR15Value()
        +shift()
        +capstoneRegToGPRIndex()
        +is_jcc_taken()
    }
    
    ArchProcessor <|-- x86ArchProcessor
    ArchProcessor <|-- ARMArchProcessor
    
    class RegisterViewModelBase {
        +Model
        +Category
        +SimpleRegister
        +FlagsRegister
    }
    
    x86ArchProcessor --> RegisterViewModelBase
    ARMArchProcessor --> RegisterViewModelBase
```

Sources: [include/ArchProcessor.h:34-66](), [src/arch/x86-generic/ArchProcessor.cpp:19-30](), [src/arch/arm-generic/ArchProcessor.cpp:21-27]()

### Architecture Initialization

The architecture processor system integrates with the Capstone disassembly engine to provide instruction analysis capabilities:

```mermaid
flowchart TD
    edbMain["edb Main Application"] --> ArchInit["Architecture Initialization"]
    ArchInit --> CapstoneInit["CapstoneEDB::init()"]
    CapstoneInit --> ArchSelect{Architecture Selection}
    
    ArchSelect -->|x86| X86Mode["CS_ARCH_X86 + CS_MODE_32"]
    ArchSelect -->|x86-64| X64Mode["CS_ARCH_X86 + CS_MODE_64"] 
    ArchSelect -->|ARM| ARMMode["CS_ARCH_ARM + CS_MODE_ARM"]
    ArchSelect -->|Thumb| ThumbMode["CS_ARCH_ARM + CS_MODE_THUMB"]
    ArchSelect -->|ARM64| ARM64Mode["CS_ARCH_ARM64 + CS_MODE_ARM"]
    
    X86Mode --> ProcessorCreate["Create ArchProcessor Instance"]
    X64Mode --> ProcessorCreate
    ARMMode --> ProcessorCreate 
    ThumbMode --> ProcessorCreate
    ARM64Mode --> ProcessorCreate
    
    ProcessorCreate --> RegisterSetup["Setup Register View Model"]
    RegisterSetup --> Ready["Ready for Debugging"]
```

Sources: [src/capstone-edb/Instruction.cpp:210-248](), [src/capstone-edb/include/Instruction.h:32-38]()

## x86/x86-64 Architecture Support

The x86 architecture processor handles both 32-bit and 64-bit x86 instruction sets, providing comprehensive analysis of instruction semantics, system calls, and function call conventions.

### x86 Instruction Analysis

The x86 `ArchProcessor` provides detailed instruction analysis including operand evaluation, jump prediction, and function parameter resolution:

| Analysis Type | Function | Purpose |
|---------------|----------|---------|
| Operand Analysis | `analyze_operands()` | Evaluates operand values and memory references |
| Jump Analysis | `analyze_jump()` | Predicts conditional jump outcomes |
| Call Analysis | `analyze_call()` | Resolves function calls and parameters |
| Return Analysis | `analyze_return()` | Shows return destinations |
| System Call Analysis | `analyze_syscall()` | Decodes system call parameters |

Sources: [src/arch/x86-generic/ArchProcessor.cpp:662-851](), [src/arch/x86-generic/ArchProcessor.cpp:503-516](), [src/arch/x86-generic/ArchProcessor.cpp:543-620]()

### x86 Register Management

```mermaid
flowchart LR
    subgraph "x86 Register Categories"
        GPR["General Purpose Registers<br/>rAX, rCX, rDX, rBX<br/>rSP, rBP, rSI, rDI<br/>R8-R15 (x64 only)"]
        FLAGS["Status Registers<br/>EFLAGS/RFLAGS<br/>EIP/RIP"]
        SEG["Segment Registers<br/>ES, CS, SS, DS, FS, GS"]
        FPU["FPU Registers<br/>ST0-ST7<br/>Control/Status Words"]
        SSE["SSE/AVX Registers<br/>XMM0-XMM15/31<br/>YMM0-YMM15/31<br/>ZMM0-ZMM31"]
        DEBUG["Debug Registers<br/>DR0-DR7"]
    end
    
    x86ArchProcessor --> GPR
    x86ArchProcessor --> FLAGS  
    x86ArchProcessor --> SEG
    x86ArchProcessor --> FPU
    x86ArchProcessor --> SSE
    x86ArchProcessor --> DEBUG
```

The x86 processor handles register updates through specialized functions:

- `updateGPRs()` - Updates general purpose registers with comments for string detection
- `updateGeneralStatusRegs()` - Updates instruction pointer and flags with symbol resolution
- `updateFPU()` - Updates floating point unit registers and status
- Various SIMD register update functions for XMM/YMM/ZMM registers

Sources: [src/arch/x86-generic/ArchProcessor.cpp:984-1033](), [src/arch/x86-generic/ArchProcessor.cpp:1051-1065]()

### x86 Function Call Analysis

The x86 processor implements sophisticated function call analysis that resolves parameters according to calling conventions:

```mermaid
sequenceDiagram
    participant Inst as "Call Instruction"
    participant Analyzer as "analyze_call()"
    participant ParamResolver as "resolve_function_parameters()"
    participant Prototype as "Function Prototype"
    
    Inst->>Analyzer: Call detected
    Analyzer->>Analyzer: Get effective address
    Analyzer->>Analyzer: Find symbol name
    Analyzer->>ParamResolver: Resolve parameters
    ParamResolver->>Prototype: Get function info
    ParamResolver->>ParamResolver: Read register/stack args
    ParamResolver->>ParamResolver: Format arguments by type
    ParamResolver-->>Analyzer: Formatted parameter list
    Analyzer-->>Inst: Analysis result
```

Sources: [src/arch/x86-generic/ArchProcessor.cpp:327-399](), [src/arch/x86-generic/ArchProcessor.cpp:543-620]()

## ARM Architecture Support

The ARM architecture processor supports both ARM32 and ARM64 instruction sets, handling ARM-specific addressing modes, condition codes, and register semantics.

### ARM Register Management

ARM processors use a different register organization compared to x86:

```mermaid
flowchart TB
    subgraph "ARM Register Layout"
        GPRBlock["General Purpose Registers<br/>R0-R12 (general use)<br/>R13 (SP - Stack Pointer)<br/>R14 (LR - Link Register)<br/>R15 (PC - Program Counter)"]
        
        StatusBlock["Status Registers<br/>CPSR (Current Program Status)<br/>FPSCR (Floating Point Status)"]
        
        VFPBlock["VFP/NEON Registers<br/>S0-S31 (Single precision)<br/>D0-D31 (Double precision)<br/>Q0-Q15 (Quad precision)"]
    end
    
    ARMArchProcessor --> GPRBlock
    ARMArchProcessor --> StatusBlock
    ARMArchProcessor --> VFPBlock
    
    subgraph "CPSR Bit Fields"
        CPSRBITS["N (Negative)<br/>Z (Zero)<br/>C (Carry)<br/>V (Overflow)<br/>Condition codes<br/>Interrupt masks"]
    end
    
    StatusBlock --> CPSRBITS
```

Sources: [src/arch/arm-generic/RegisterViewModel.cpp:25-54](), [src/arch/arm-generic/ArchProcessor.cpp:295-307]()

### ARM Effective Address Calculation

ARM processors have complex addressing modes that require special handling for PC-relative addressing and shifted operands:

```mermaid
flowchart TD
    GetEffAddr["getEffectiveAddress()"] --> OpType{Operand Type}
    
    OpType -->|Register| RegCalc["Direct Register Value"]
    OpType -->|Expression| ExprCalc["Memory Expression"]
    
    RegCalc --> R15Check{Is R15/PC?}
    R15Check -->|Yes| PCAdj["adjustR15Value()"]
    R15Check -->|No| RegValue["Use Register Value"]
    
    ExprCalc --> BaseReg["Get Base Register"]
    BaseReg --> IndexReg["Get Index Register"]
    IndexReg --> ShiftCalc["Apply Shift Operation"]
    ShiftCalc --> AddrCalc["Base + Displacement + Scaled Index"]
    
    PCAdj --> CPUMode{CPU Mode}
    CPUMode -->|ARM32| ARM32Adj["PC = instruction + 8"]
    CPUMode -->|Thumb| ThumbAdj["PC = instruction + 4"]
    
    ARM32Adj --> FinalAddr["Final Address"]
    ThumbAdj --> FinalAddr
    RegValue --> FinalAddr
    AddrCalc --> FinalAddr
```

Sources: [src/arch/arm-generic/ArchProcessor.cpp:173-227](), [src/arch/arm-generic/ArchProcessor.cpp:115-134](), [src/arch/arm-generic/ArchProcessor.cpp:136-168]()

## Instruction Processing with Capstone

edb integrates the Capstone disassembly engine to provide cross-architecture instruction analysis. The `CapstoneEDB` namespace wraps Capstone functionality with edb-specific enhancements.

### Instruction Class Hierarchy

```mermaid
classDiagram
    class Instruction {
        +operation() unsigned int
        +operandCount() size_t
        +byteSize() size_t
        +rva() uint64_t
        +mnemonic() string
        +operator[](n) Operand
        +conditionCode() ConditionCode
        +valid() bool
    }
    
    class Operand {
        +owner() Instruction*
        +index() size_t
        +valid() bool
        +native() op_type*
    }
    
    class Formatter {
        +toString(instruction) string
        +toString(operand) string
        +registerName(reg) string
        +setOptions(options)
        +adjustInstructionText(insn) QString
    }
    
    Instruction --> Operand : contains
    Formatter --> Instruction : formats
    Formatter --> Operand : formats
    
    class ArchitectureEnum {
        <<enumeration>>
        ARCH_X86
        ARCH_AMD64  
        ARCH_ARM32_ARM
        ARCH_ARM32_THUMB
        ARCH_ARM64
    }
```

Sources: [src/capstone-edb/include/Instruction.h:45-171](), [src/capstone-edb/include/Operand.h:16-54](), [src/capstone-edb/Instruction.cpp:42-47]()

### SIMD Instruction Analysis

The Capstone integration includes sophisticated SIMD instruction analysis for x86 architectures:

```mermaid
flowchart TD
    SIMDCheck["is_SIMD_*() Functions"] --> OpCheck{Operand Check}
    
    OpCheck --> PSCheck["is_SIMD_PS()<br/>Packed Single"]
    OpCheck --> PDCheck["is_SIMD_PD()<br/>Packed Double"] 
    OpCheck --> SSCheck["is_SIMD_SS()<br/>Scalar Single"]
    OpCheck --> SDCheck["is_SIMD_SD()<br/>Scalar Double"]
    OpCheck --> SICheck["is_SIMD_SI()<br/>Signed Integer"]
    OpCheck --> USICheck["is_SIMD_USI()<br/>Unsigned Integer"]
    
    PSCheck --> InstList1["ADDPS, MULPS, MOVAPS<br/>VADDPS, VMULPS, etc."]
    PDCheck --> InstList2["ADDPD, MULPD, MOVAPD<br/>VADDPD, VMULPD, etc."]
    SSCheck --> InstList3["ADDSS, MULSS, MOVSS<br/>VADDSS, VMULSS, etc."]
    SDCheck --> InstList4["ADDSD, MULSD, MOVSD<br/>VADDSD, VMULSD, etc."]
    
    InstList1 --> FormatPS["Format as packed float array"]
    InstList2 --> FormatPD["Format as packed double array"] 
    InstList3 --> FormatSS["Format as single float"]
    InstList4 --> FormatSD["Format as single double"]
```

Sources: [src/capstone-edb/Instruction.cpp:567-760](), [src/capstone-edb/Instruction.cpp:762-945](), [src/capstone-edb/Instruction.cpp:947-1040]()

## Architecture-Specific Analysis Features

Each architecture processor implements specialized analysis features tailored to the architecture's characteristics.

### Condition Code Analysis

Both x86 and ARM processors implement condition code analysis for predicting branch behavior:

| Architecture | Function | Condition Types |
|--------------|----------|-----------------|
| x86 | `is_jcc_taken()` | CF, PF, ZF, SF, OF flags |
| ARM | `is_jcc_taken()` | N, Z, C, V flags |

The condition code analysis examines processor flags to determine whether conditional instructions will be executed:

```mermaid
flowchart LR
    Flags["Processor Flags"] --> CondCheck["Condition Check"]
    CondCheck --> x86Conds["x86: O, NO, B, AE, E, NE<br/>BE, A, S, NS, P, NP<br/>L, GE, LE, G"]
    CondCheck --> ARMConds["ARM: EQ, NE, HS, LO<br/>MI, PL, VS, VC<br/>HI, LS, GE, LT<br/>GT, LE, AL"]
    
    x86Conds --> BranchPred["Branch Prediction"]
    ARMConds --> BranchPred
    BranchPred --> UserInfo["Display to User"]
```

Sources: [src/arch/x86-generic/ArchProcessor.cpp:405-472](), [src/arch/arm-generic/ArchProcessor.cpp:309-347]()

### System Call Analysis

The x86 architecture processor includes comprehensive system call analysis that decodes system call numbers and parameters:

```mermaid
sequenceDiagram
    participant Syscall as "System Call Instruction"
    participant Analyzer as "analyze_syscall()"
    participant XML as "syscalls.xml"
    participant Formatter as "format_argument()"
    
    Syscall->>Analyzer: SYSCALL/SYSENTER detected
    Analyzer->>XML: Query syscall by number
    XML-->>Analyzer: Syscall definition
    Analyzer->>Analyzer: Extract register values
    loop For each argument
        Analyzer->>Formatter: Format argument by type
        Formatter-->>Analyzer: Formatted value
    end
    Analyzer-->>Syscall: Complete syscall description
```

Sources: [src/arch/x86-generic/ArchProcessor.cpp:886-966](), [src/arch/x86-generic/ArchProcessor.cpp:265-325]()

This architecture support system provides edb with the flexibility to debug programs across multiple CPU architectures while maintaining a consistent debugging interface and feature set.

---

