<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 3 Instruction Lifting System · fetched 2026-11-16 -->

# Instruction Lifting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADD_AN_INSTRUCTION.md](docs/ADD_AN_INSTRUCTION.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/INTRINSICS.md](docs/INTRINSICS.md)
- [docs/LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md)
- [docs/OPERATORS.md](docs/OPERATORS.md)
- [docs/README.md](docs/README.md)
- [docs/XED/xed.txt](docs/XED/xed.txt)
- [docs/images/instruction_life_block.png](docs/images/instruction_life_block.png)
- [include/remill/Arch/Arch.h](include/remill/Arch/Arch.h)
- [include/remill/BC/Util.h](include/remill/BC/Util.h)
- [lib/Arch/AArch64/Arch.cpp](lib/Arch/AArch64/Arch.cpp)
- [lib/Arch/Arch.cpp](lib/Arch/Arch.cpp)
- [lib/Arch/SPARC32/Arch.cpp](lib/Arch/SPARC32/Arch.cpp)
- [lib/Arch/SPARC64/Arch.cpp](lib/Arch/SPARC64/Arch.cpp)
- [lib/Arch/X86/Arch.cpp](lib/Arch/X86/Arch.cpp)
- [lib/BC/InstructionLifter.cpp](lib/BC/InstructionLifter.cpp)
- [lib/BC/InstructionLifter.h](lib/BC/InstructionLifter.h)
- [lib/BC/TraceLifter.cpp](lib/BC/TraceLifter.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)

</details>



## Purpose and Scope

The Instruction Lifting System is the core translation engine of Remill that converts decoded machine code instructions into LLVM bitcode. This system bridges the gap between architecture-specific instruction representations and architecture-neutral LLVM IR, enabling binary translation and analysis.

This page covers the lifting pipeline architecture, the interaction between major lifting components, and how decoded instructions are transformed into executable bitcode. For details on the instruction data structures that serve as input to this system, see [Instruction Representation](#3.1). For implementation details of individual lifters, see [Instruction Lifter](#3.2), [Trace Lifter](#3.3), and [Sleigh Lifter](#3.4).

## Lifting Pipeline Overview

The instruction lifting system operates as a multi-stage pipeline that transforms raw machine code bytes into semantically equivalent LLVM bitcode:

```mermaid
graph LR
    BYTES["Machine Code Bytes"]
    DECODE["Instruction Decoder"]
    INST["Instruction Object"]
    ILIFTER["InstructionLifter"]
    SEMANTICS["Semantic Function"]
    LLVMIR["LLVM IR in BasicBlock"]
    
    BYTES --> DECODE
    DECODE --> INST
    INST --> ILIFTER
    ILIFTER --> SEMANTICS
    SEMANTICS --> LLVMIR
    
    style ILIFTER fill:#f9f
    style SEMANTICS fill:#ff9
```

**Sources:** [docs/LIFE_OF_AN_INSTRUCTION.md:1-211](), [lib/BC/InstructionLifter.cpp:1-868]()

The lifting process is architecture-neutral on the LLVM side. Architecture-specific knowledge is isolated to:
- Instruction decoders (which produce `Instruction` objects)
- Semantic functions (which implement instruction behavior)
- State structure definitions (which define register layouts)

## Core Components

The lifting system consists of three primary components that work together to translate machine code:

```mermaid
graph TB
    subgraph "Client Code"
        CLIENT["Binary Analysis Tool"]
    end
    
    subgraph "Trace Management"
        TLIFTER["TraceLifter"]
        TMANAGER["TraceManager"]
    end
    
    subgraph "Instruction Translation"
        ILIFTER["InstructionLifter"]
        OPLIFTER["OperandLifter"]
    end
    
    subgraph "Architecture Backend"
        ARCH["Arch::DecodeInstruction()"]
        SEMANTICS_MODULE["Semantics Module (bitcode)"]
    end
    
    subgraph "LLVM Integration"
        INTRINSICS["IntrinsicTable"]
        MODULE["LLVM Module"]
        FUNCTION["llvm::Function"]
        BLOCK["llvm::BasicBlock"]
    end
    
    CLIENT --> TLIFTER
    CLIENT --> TMANAGER
    
    TLIFTER --> TMANAGER
    TLIFTER --> ILIFTER
    TLIFTER --> ARCH
    
    ILIFTER --> OPLIFTER
    ILIFTER --> INTRINSICS
    ILIFTER --> SEMANTICS_MODULE
    
    ILIFTER --> BLOCK
    BLOCK --> FUNCTION
    FUNCTION --> MODULE
    
    ARCH --> ILIFTER
    SEMANTICS_MODULE --> MODULE
    INTRINSICS --> MODULE
    
    style TLIFTER fill:#f9f
    style ILIFTER fill:#f9f
```

**Sources:** [lib/BC/TraceLifter.cpp:1-518](), [lib/BC/InstructionLifter.cpp:1-868](), [include/remill/BC/InstructionLifter.h:1-86]()

### InstructionLifter

The `InstructionLifter` class is responsible for translating individual decoded `Instruction` objects into LLVM IR. It operates at the single-instruction level and handles:

- Loading the appropriate semantic function for each instruction
- Converting instruction operands to LLVM values
- Inserting calls to semantic functions with proper arguments
- Managing atomic regions and delay slots
- Maintaining a cache of register pointers for efficiency

Key method: `InstructionLifter::LiftIntoBlock(Instruction&, llvm::BasicBlock*, llvm::Value*, bool)`

**Sources:** [lib/BC/InstructionLifter.cpp:69-225](), [lib/BC/InstructionLifter.h:56-86]()

### TraceLifter

The `TraceLifter` class manages the lifting of instruction sequences (traces) into complete LLVM functions. It handles:

- Managing work lists of addresses to lift
- Creating and organizing basic blocks
- Handling control flow between instructions
- Calling `InstructionLifter` for each instruction
- Integrating with `TraceManager` for trace discovery

Key method: `TraceLifter::Lift(uint64_t, std::function<void(uint64_t, llvm::Function*)>)`

**Sources:** [lib/BC/TraceLifter.cpp:68-518]()

### TraceManager

The `TraceManager` interface allows client code to customize trace lifting behavior:

- Providing names for lifted traces
- Tracking already-lifted traces
- Devirtualizing indirect control flow targets

**Sources:** [lib/BC/TraceLifter.cpp:32-60]()

## The __remill_basic_block Function Template

All lifted code is placed into cloned variants of the `__remill_basic_block` function. This function serves as a template that defines the architecture-neutral interface for lifted code:

```mermaid
graph TB
    BBF["__remill_basic_block Function Signature"]
    PARAMS["Parameters: State*, addr_t, Memory*"]
    LOCALS["Local Variables"]
    REGS["Register Aliases (EAX, EBX, etc)"]
    CONTROL["Control Variables (PC, NEXT_PC, etc)"]
    LIFTED["Lifted Instruction Code"]
    RETURN["Return Memory*"]
    
    BBF --> PARAMS
    BBF --> LOCALS
    LOCALS --> REGS
    LOCALS --> CONTROL
    BBF --> LIFTED
    BBF --> RETURN
    
    REGS -.->|"References into State structure"| PARAMS
    CONTROL -.->|"References into State structure"| PARAMS
```

**Sources:** [docs/LIFE_OF_AN_INSTRUCTION.md:44-71](), [lib/Arch/Arch.cpp:708-881]()

The function structure ensures:
- Consistent ABI across all lifted functions (State pointer, PC, Memory pointer)
- Easy access to registers via pre-defined local variables
- Architecture-neutral variable naming (e.g., `EAX` on X86, `X0` on AArch64)

### Variable Name Correspondence

The lifting system relies on a critical design principle: **register names in decoded instructions must correspond to variable names in `__remill_basic_block`**. This provides the "common language" between architecture-specific decoders and architecture-neutral lifting code.

For example, when decoding `push ebx` on X86:
1. Decoder sets `Operand::Register::name = "EBX"`
2. `InstructionLifter` looks up variable `"EBX"` in the function
3. The variable was pre-created as `auto &EBX = state.gpr.rbx.dword;`

**Sources:** [docs/LIFE_OF_AN_INSTRUCTION.md:43-86](), [lib/Arch/Arch.cpp:708-881]()

## Instruction Lifting Process

The detailed process of lifting a single instruction involves several stages:

```mermaid
sequenceDiagram
    participant TL as TraceLifter
    participant IL as InstructionLifter
    participant Arch as Architecture
    participant SM as Semantics Module
    participant IR as LLVM IRBuilder
    
    TL->>Arch: DecodeInstruction(bytes)
    Arch-->>TL: Instruction object
    
    TL->>IL: LiftIntoBlock(inst, block, state_ptr)
    
    IL->>IL: Load memory_ptr_ref
    IL->>IL: Load pc_ref, next_pc_ref
    
    alt is_delayed
        IL->>IR: Call __remill_delay_slot_begin
    end
    
    IL->>IR: Store PC = NEXT_PC
    IL->>IR: Store NEXT_PC = PC + inst.size
    
    alt is_atomic
        IL->>IR: Call __remill_atomic_begin
    end
    
    loop For each operand
        IL->>IL: LiftOperand(operand)
        IL-->>IL: LLVM Value
    end
    
    IL->>SM: Find semantic function
    SM-->>IL: llvm::Function*
    
    IL->>IR: CreateCall(semantic_func, args)
    IR->>IR: Store result to memory_ptr_ref
    
    alt is_atomic
        IL->>IR: Call __remill_atomic_end
    end
    
    alt is_delayed
        IL->>IR: Call __remill_delay_slot_end
    end
    
    IL-->>TL: LiftStatus
```

**Sources:** [lib/BC/InstructionLifter.cpp:86-225]()

### Operand Lifting

The `InstructionLifter::LiftOperand()` method converts instruction operands into LLVM values:

| Operand Type | Lifting Strategy |
|-------------|------------------|
| `kTypeRegister` | Load from/store to pre-computed GEP into State structure |
| `kTypeImmediate` | Create `llvm::ConstantInt` with appropriate sign extension |
| `kTypeAddress` | Compute effective address from base + index*scale + displacement |
| `kTypeShiftRegister` | Load register, apply extract/extend, apply shift operation |
| `kTypeExpression` | Recursively lift sub-operands and combine (Sleigh-specific) |

**Sources:** [lib/BC/InstructionLifter.cpp:504-868]()

The lifting process handles special cases:
- **PC-relative addressing**: Base register name is replaced with `"NEXT_PC"`
- **Zero registers**: Read as zero constant, writes are to `"IGNORE_WRITE_TO_*"`
- **Stack pointer special case**: `POP [XSP]` uses post-increment value
- **Shift/extend registers**: Complex transformation pipeline for ARM operands

**Sources:** [lib/BC/InstructionLifter.cpp:374-868](), [lib/Arch/X86/Arch.cpp:426-516](), [lib/Arch/AArch64/Arch.cpp:373-503]()

## Semantics Function Integration

The lifting system bridges decoded instructions to their semantic implementations through the ISEL (instruction selection) mechanism:

```mermaid
graph TB
    subgraph "Decoded Instruction"
        INST["Instruction object"]
        FUNC_NAME["function = 'MOV_GPRv_MEMv_32'"]
    end
    
    subgraph "Semantics Module"
        ISEL_VAR["Global: ISEL_MOV_GPRv_MEMv_32"]
        SEM_FUNC["Function: MOV&lt;R32W, M32&gt;"]
    end
    
    subgraph "Lifting Process"
        LOOKUP["GetInstructionFunction()"]
        CALL["CreateCall(sem_func, args)"]
    end
    
    subgraph "Operand Matching"
        OP1["Operand 0: REG_32 EBX (WRITE)"]
        OP2["Operand 1: ADDR_32 [ESP+8] (READ)"]
        ARG1["Argument 0: Memory*"]
        ARG2["Argument 1: State*"]
        ARG3["Argument 2: R32W dst"]
        ARG4["Argument 3: M32 src"]
    end
    
    FUNC_NAME --> LOOKUP
    LOOKUP --> ISEL_VAR
    ISEL_VAR --> SEM_FUNC
    SEM_FUNC --> CALL
    
    OP1 --> ARG3
    OP2 --> ARG4
    ARG1 -.->|"Implicit"| CALL
    ARG2 -.->|"Implicit"| CALL
    
    style LOOKUP fill:#f9f
    style CALL fill:#ff9
```

**Sources:** [lib/BC/InstructionLifter.cpp:23-42](), [docs/LIFE_OF_AN_INSTRUCTION.md:113-151]()

The semantic function lookup process:
1. `Instruction::function` contains ISEL name (e.g., `"MOV_GPRv_MEMv_32"`)
2. Lifter looks for global variable `"ISEL_" + function` in semantics module
3. Global's initializer points to the actual semantic function
4. If not found, falls back to `UNIMPLEMENTED_INSTRUCTION` or `INVALID_INSTRUCTION`

**Sources:** [lib/BC/InstructionLifter.cpp:23-67]()

### Argument Mapping

Semantic functions always have this signature:
```cpp
template <typename D, typename S1, typename S2, ...>
DEF_SEM(NAME, D dst, S1 src1, S2 src2, ...) {
  // First argument (Memory*) is implicit
  // Second argument (State*) is implicit
  return memory;
}
```

The lifter constructs the argument list as:
1. `args[0]` = Current value of memory pointer (from `memory_ptr_ref`)
2. `args[1]` = State pointer
3. `args[2..N]` = One LLVM value per **explicit** instruction operand

**Suppressed operands** (like `RFLAGS` in many X86 instructions) do **not** get explicit arguments. They are accessed directly within the semantic function via the State pointer.

**Sources:** [lib/BC/InstructionLifter.cpp:162-196](), [docs/LIFE_OF_AN_INSTRUCTION.md:113-151]()

## Memory Pointer Threading

The lifting system maintains explicit memory ordering through the memory pointer:

```mermaid
graph LR
    ENTRY["Function Entry"]
    LOAD_MEM["Load memory_ptr"]
    CALL1["Call semantic_func"]
    STORE1["Store result to memory_ptr"]
    CALL2["Call next semantic_func"]
    STORE2["Store result to memory_ptr"]
    EXIT["Return memory_ptr"]
    
    ENTRY --> LOAD_MEM
    LOAD_MEM --> CALL1
    CALL1 --> STORE1
    STORE1 --> CALL2
    CALL2 --> STORE2
    STORE2 --> EXIT
```

**Sources:** [lib/BC/InstructionLifter.cpp:143-196](), [docs/LIFE_OF_AN_INSTRUCTION.md:212-222]()

This threading pattern ensures:
- Memory operations maintain sequential consistency
- Downstream tools can track data flow through memory
- Optimization passes can analyze memory dependencies

The memory pointer is stored in and loaded from `memory_ptr_ref`, a local variable (alloca) in `__remill_basic_block`.

**Sources:** [lib/BC/InstructionLifter.cpp:119-127]()

## Register Access Caching

To optimize repeated register accesses within a function, `InstructionLifter` maintains a cache:

```mermaid
graph TB
    CACHE["reg_ptr_cache"]
    LOOKUP["LoadRegAddress(reg_name)"]
    
    subgraph "Cache Hit"
        HIT["Return cached pointer"]
    end
    
    subgraph "Cache Miss"
        FIND_VAR["FindVarInFunction()"]
        REG_LOOKUP["arch->RegisterByName()"]
        GEP["Generate GEP into State"]
        STORE_CACHE["Store in cache"]
    end
    
    LOOKUP --> CACHE
    CACHE -->|"Hit"| HIT
    CACHE -->|"Miss"| FIND_VAR
    FIND_VAR -->|"Found"| STORE_CACHE
    FIND_VAR -->|"Not found"| REG_LOOKUP
    REG_LOOKUP --> GEP
    GEP --> STORE_CACHE
```

**Sources:** [lib/BC/InstructionLifter.cpp:228-328](), [lib/BC/InstructionLifter.h:56-86]()

The cache is invalidated when lifting into a different function. This avoids generating redundant GEP instructions for the same register within a single function, improving both lifting performance and IR quality.

**Sources:** [lib/BC/InstructionLifter.cpp:96-102](), [lib/BC/InstructionLifter.cpp:236-240]()

## Control Flow Handling

The `TraceLifter` manages control flow between instructions using a work-list algorithm:

```mermaid
graph TB
    START["Start with entry address"]
    TWORK["trace_work_list"]
    IWORK["inst_work_list"]
    
    subgraph "Outer Loop"
        POP_TRACE["Pop trace address"]
        CREATE_FUNC["Create/get function"]
        CLEAR_BLOCKS["Clear block map"]
        ADD_ENTRY["Add entry address to inst_work_list"]
    end
    
    subgraph "Inner Loop"
        POP_INST["Pop instruction address"]
        CHECK_BLOCK["Block already lifted?"]
        DECODE["Decode instruction"]
        LIFT["Lift instruction"]
        
        subgraph "Add Successors"
            BRANCH_TAKEN["Add branch_taken_pc"]
            BRANCH_NOT_TAKEN["Add branch_not_taken_pc"]
            NEXT_PC["Add next_pc"]
        end
    end
    
    START --> TWORK
    TWORK --> POP_TRACE
    POP_TRACE --> CREATE_FUNC
    CREATE_FUNC --> CLEAR_BLOCKS
    CLEAR_BLOCKS --> ADD_ENTRY
    ADD_ENTRY --> IWORK
    
    IWORK --> POP_INST
    POP_INST --> CHECK_BLOCK
    CHECK_BLOCK -->|"No"| DECODE
    DECODE --> LIFT
    LIFT --> BRANCH_TAKEN
    LIFT --> BRANCH_NOT_TAKEN
    LIFT --> NEXT_PC
    
    BRANCH_TAKEN --> IWORK
    BRANCH_NOT_TAKEN --> IWORK
    NEXT_PC --> IWORK
```

**Sources:** [lib/BC/TraceLifter.cpp:182-413]()

For each instruction category, the lifter adds appropriate control flow:

| Category | Terminator | Successors Added |
|----------|-----------|------------------|
| `kCategoryNormal` | None (fall-through) | `next_pc` |
| `kCategoryDirectJump` | Tail call or terminator | `branch_taken_pc` |
| `kCategoryConditionalBranch` | Conditional branch | `branch_taken_pc`, `branch_not_taken_pc` |
| `kCategoryDirectFunctionCall` | Call + fall-through | `branch_taken_pc`, `next_pc` |
| `kCategoryIndirectJump/Call` | Indirect branch via intrinsic | Resolved via `TraceManager` |
| `kCategoryFunctionReturn` | Return intrinsic | None (control flow exits) |

**Sources:** [lib/BC/TraceLifter.cpp:286-403]()

## Atomic and Delay Slot Regions

The lifting system explicitly marks atomic operations and delay slots using intrinsics:

### Atomic Regions

For instructions marked with `is_atomic_read_modify_write` (e.g., X86 LOCK prefix):

```cpp
memory = __remill_atomic_begin(memory);
// ... lifted instruction semantics ...
memory = __remill_atomic_end(memory);
```

**Sources:** [lib/BC/InstructionLifter.cpp:155-160](), [lib/BC/InstructionLifter.cpp:198-204]()

### Delay Slots

For architectures with delay slots (SPARC, MIPS), when `is_delayed` is true:

```cpp
memory = __remill_delay_slot_begin(memory);
// ... lifted delay slot instruction ...
memory = __remill_delay_slot_end(memory);
```

The PC management is special for delay slots: the lifter assumes that `PC` contains the branch target and `NEXT_PC` contains the delay slot instruction's address on entry.

**Sources:** [lib/BC/InstructionLifter.cpp:127-152](), [lib/BC/InstructionLifter.cpp:206-222]()

## Integration with Architecture Backends

Each architecture implementation provides its own decoder and semantics:

```mermaid
graph LR
    subgraph "Architecture Backend"
        ARCH_CLASS["X86Arch / AArch64Arch / etc"]
        DECODE_IMPL["DecodeInstruction() override"]
        SEM_MODULE["Semantics bitcode (X86.bc / AArch64.bc)"]
    end
    
    subgraph "Lifting System"
        ILIFTER["InstructionLifter"]
        SEMANTICS_LOOKUP["GetInstructionFunction()"]
    end
    
    ARCH_CLASS --> DECODE_IMPL
    DECODE_IMPL -.->|"Produces"| INST["Instruction object"]
    INST --> ILIFTER
    
    ARCH_CLASS -.->|"Provides"| SEM_MODULE
    SEM_MODULE --> SEMANTICS_LOOKUP
    SEMANTICS_LOOKUP --> ILIFTER
```

**Sources:** [lib/Arch/X86/Arch.cpp:1-1201](), [lib/Arch/AArch64/Arch.cpp:1-2276](), [lib/BC/Util.cpp:398-425]()

The architecture backend is responsible for:
1. Implementing `Arch::DecodeInstruction()` to populate `Instruction` objects
2. Setting `Instruction::function` to the correct ISEL name
3. Creating operands with correct sizes, types, and register names
4. Determining instruction categories for control flow

The lifting system remains architecture-neutral by only operating on the `Instruction` interface.

**Sources:** [lib/BC/InstructionLifter.cpp:86-225]()

## Error Handling

The lifting system handles errors through fallback semantic functions:

```mermaid
graph TB
    LOOKUP["Lookup semantic function"]
    FOUND{"Found?"}
    VALID{"Instruction valid?"}
    
    NORMAL["Use found semantic"]
    UNSUPPORTED["Use UNIMPLEMENTED_INSTRUCTION"]
    INVALID["Use INVALID_INSTRUCTION"]
    
    LIFT["Lift instruction"]
    
    LOOKUP --> VALID
    VALID -->|"Yes"| FOUND
    VALID -->|"No"| INVALID
    
    FOUND -->|"Yes"| NORMAL
    FOUND -->|"No"| UNSUPPORTED
    
    NORMAL --> LIFT
    UNSUPPORTED --> LIFT
    INVALID --> LIFT
```

**Sources:** [lib/BC/InstructionLifter.cpp:104-116]()

The status returned by `LiftIntoBlock` indicates what happened:
- `kLiftedInstruction`: Successfully lifted
- `kLiftedInvalidInstruction`: Used `INVALID_INSTRUCTION` semantic
- `kLiftedUnsupportedInstruction`: Used `UNIMPLEMENTED_INSTRUCTION` semantic
- `kLiftedMismatchedISEL`: Operand count doesn't match semantic function

**Sources:** [lib/BC/InstructionLifter.cpp:93-116](), [include/remill/BC/InstructionLifter.h:1-86]()

---

