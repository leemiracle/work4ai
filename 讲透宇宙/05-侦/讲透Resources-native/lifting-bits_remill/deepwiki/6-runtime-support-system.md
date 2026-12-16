<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 6 Runtime Support System · fetched 2026-11-16 -->

# Runtime Support System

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
- [include/remill/Arch/Runtime/Intrinsics.h](include/remill/Arch/Runtime/Intrinsics.h)
- [include/remill/Arch/Runtime/Operators.h](include/remill/Arch/Runtime/Operators.h)
- [include/remill/BC/IntrinsicTable.h](include/remill/BC/IntrinsicTable.h)
- [lib/Arch/X86/Semantics/CONVERT.cpp](lib/Arch/X86/Semantics/CONVERT.cpp)
- [lib/Arch/X86/Semantics/DATAXFER.cpp](lib/Arch/X86/Semantics/DATAXFER.cpp)
- [lib/BC/IntrinsicTable.cpp](lib/BC/IntrinsicTable.cpp)
- [tests/X86/DATAXFER/LDDQU.S](tests/X86/DATAXFER/LDDQU.S)

</details>



The Runtime Support System provides the infrastructure that supports lifted code execution. It consists of intrinsic function declarations, a memory access model, and support structures. The system intentionally leaves implementation details undefined, allowing downstream tools to implement intrinsics according to their needs (symbolic execution, concrete execution, static analysis, etc.).

See also: [Intrinsics and Memory Access](#6.1), [State Structures](#6.2), [Operators and Helpers](#6.3)

## Overview

The runtime system is composed of three main components:

**Core Components Diagram**

```mermaid
graph TD
    subgraph "Runtime System"
        IntrinsicTable["IntrinsicTable<br/>(lib/BC/IntrinsicTable.cpp)"]
        IntrinsicsH["Intrinsics.h<br/>Function Declarations"]
        OperatorsH["Operators.h<br/>Convenience Wrappers"]
        StateStruct["State Structure<br/>(Arch-specific)"]
    end
    
    subgraph "Used By"
        SemImpl["Instruction Semantics<br/>(DEF_SEM functions)"]
        LiftedCode["Lifted LLVM IR<br/>(__remill_basic_block)"]
    end
    
    IntrinsicTable -->|"Initializes"| IntrinsicsH
    OperatorsH -->|"Wraps"| IntrinsicsH
    SemImpl -->|"Calls"| OperatorsH
    SemImpl -->|"Accesses"| StateStruct
    LiftedCode -->|"Contains calls to"| IntrinsicsH
    LiftedCode -->|"Receives pointer to"| StateStruct
```

Sources: [lib/BC/IntrinsicTable.cpp:56-147](), [include/remill/Arch/Runtime/Intrinsics.h:1-398](), [include/remill/Arch/Runtime/Operators.h:1-100]()

**Key Design Principles:**

1. **Deferral of Implementation**: Intrinsics are declared but not defined, allowing consumers to provide implementations suited to their use case
2. **Explicit Memory Ordering**: Memory operations thread a `Memory*` pointer to enforce ordering constraints
3. **Transparency**: Runtime memory (State structure, local variables) is distinct from program memory
4. **Architecture Neutrality**: Operators provide a uniform interface across architectures

Sources: [docs/DESIGN.md:3-8](), [docs/LIFE_OF_AN_INSTRUCTION.md:212-240]()

## Memory Model

Remill distinguishes between two types of memory:

1. **Program Memory**: Memory accessed by the lifted program (accessed via intrinsics)
2. **Runtime Memory**: Memory used by the lifting infrastructure (State structure, local variables, accessed via LLVM `load`/`store`)

This separation enables transparency: downstream tools can track program memory accesses without confusing them with lifter infrastructure accesses.

**Memory Access Model Diagram**

```mermaid
graph TB
    subgraph "Lifted Function"
        BBFunc["__remill_basic_block(State*, addr_t, Memory*)"]
        LocalVars["Local variables (alloca)"]
        SemanticCall["Semantic function call"]
    end
    
    subgraph "Runtime Memory (LLVM load/store)"
        StateAccess["State structure access<br/>(load/store to State*)"]
        LocalAccess["Local variable access<br/>(alloca'd space)"]
    end
    
    subgraph "Program Memory (Intrinsics)"
        ReadIntrin["__remill_read_memory_8/16/32/64<br/>__remill_read_memory_f32/f64/f80/f128"]
        WriteIntrin["__remill_write_memory_8/16/32/64<br/>__remill_write_memory_f32/f64/f80/f128"]
    end
    
    BBFunc --> LocalVars
    BBFunc --> StateAccess
    SemanticCall --> ReadIntrin
    SemanticCall --> WriteIntrin
    ReadIntrin -->|"Returns value"| SemanticCall
    WriteIntrin -->|"Returns Memory*"| SemanticCall
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:212-240](), [docs/DESIGN.md:29-34]()

### Memory Access Intrinsics

All program memory operations use intrinsics declared in [include/remill/Arch/Runtime/Intrinsics.h:24-64](). These appear as external function declarations in the LLVM module but have no implementation in Remill itself.

**Memory Intrinsic Categories:**

| Category | Intrinsics | Initialized In |
|----------|-----------|----------------|
| Integer Reads | `__remill_read_memory_{8,16,32,64}` | [lib/BC/IntrinsicTable.cpp:70-73]() |
| Integer Writes | `__remill_write_memory_{8,16,32,64}` | [lib/BC/IntrinsicTable.cpp:75-78]() |
| Float Reads | `__remill_read_memory_{f32,f64,f80,f128}` | [lib/BC/IntrinsicTable.cpp:80-83]() |
| Float Writes | `__remill_write_memory_{f32,f64,f80,f128}` | [lib/BC/IntrinsicTable.cpp:85-89]() |

Sources: [include/remill/Arch/Runtime/Intrinsics.h:24-64](), [lib/BC/IntrinsicTable.cpp:69-89]()

### Memory Ordering and Threading

The `Memory*` pointer enforces ordering:

```c++
// Memory pointer is threaded through operations
Memory *__remill_write_memory_32(Memory *mem, addr_t addr, uint32_t val);
```

Write intrinsics return a new `Memory*` pointer, creating a dependency chain that prevents reordering:

```c++
// Example from lifted code (conceptual):
memory = __remill_write_memory_32(memory, addr1, val1);  // Write 1
memory = __remill_write_memory_32(memory, addr2, val2);  // Write 2 (depends on Write 1)
```

This threading maintains:
- **Total order** across all memory writes
- **Partial order** between memory reads and writes

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:219-222]()

### Memory Barriers

Memory barriers provide fine-grained control over reordering. These are declared in [include/remill/Arch/Runtime/Intrinsics.h:140-152]() and initialized in [lib/BC/IntrinsicTable.cpp:91-103]():

| Barrier Intrinsic | Ordering Constraint |
|-------------------|---------------------|
| `__remill_barrier_load_load` | Loads before barrier ≺ loads after |
| `__remill_barrier_load_store` | Loads before barrier ≺ stores after (acquire) |
| `__remill_barrier_store_load` | Stores before barrier ≺ loads after |
| `__remill_barrier_store_store` | Stores before barrier ≺ stores after (release) |

**Atomic Operations:**

Atomic regions are delimited by `__remill_atomic_begin` and `__remill_atomic_end`, declared at [include/remill/Arch/Runtime/Intrinsics.h:156-158]().

Sources: [include/remill/Arch/Runtime/Intrinsics.h:140-164](), [lib/BC/IntrinsicTable.cpp:91-103]()

## Intrinsic Functions

Intrinsic functions are external declarations without implementations, forming the interface between lifted code and the execution environment. The `IntrinsicTable` class (defined in [include/remill/BC/IntrinsicTable.h]()) manages these intrinsics.

**IntrinsicTable Structure:**

```mermaid
graph TD
    subgraph "IntrinsicTable Fields"
        Error["error"]
        
        subgraph "Control Flow"
            FnCall["function_call"]
            FnRet["function_return"]
            Jump["jump"]
            MissingBlock["missing_block"]
        end
        
        subgraph "OS Interaction"
            SyncHC["sync_hyper_call"]
            AsyncHC["async_hyper_call"]
        end
        
        subgraph "Memory"
            Read8["read_memory_8/16/32/64"]
            Write8["write_memory_8/16/32/64"]
            ReadF["read_memory_f32/f64/f80/f128"]
            WriteF["write_memory_f32/f64/f80/f128"]
        end
        
        subgraph "Memory Barriers"
            BarrierLL["barrier_load_load"]
            BarrierLS["barrier_load_store"]
            BarrierSL["barrier_store_load"]
            BarrierSS["barrier_store_store"]
            AtomicB["atomic_begin"]
            AtomicE["atomic_end"]
        end
        
        subgraph "Undefined Values"
            Undef8["undefined_8/16/32/64"]
            UndefF["undefined_f32/f64/f80"]
        end
        
        subgraph "Flag Computation"
            FlagZ["flag_computation_zero"]
            FlagS["flag_computation_sign"]
            FlagO["flag_computation_overflow"]
            FlagC["flag_computation_carry"]
        end
    end
    
    Module["LLVM Module"] -->|"FindIntrinsic()"| Error
    Module -->|"FindIntrinsic()"| FnCall
    Module -->|"FindIntrinsic()"| SyncHC
    Module -->|"FindIntrinsic()"| Read8
    Module -->|"FindIntrinsic()"| BarrierLL
    Module -->|"FindIntrinsic()"| Undef8
    Module -->|"FindIntrinsic()"| FlagZ
```

Sources: [include/remill/BC/IntrinsicTable.h:32-106](), [lib/BC/IntrinsicTable.cpp:56-147]()

### Intrinsic Categories

**1. Control Flow Intrinsics** ([lib/BC/IntrinsicTable.cpp:60-63]())

| Intrinsic | Purpose | Signature |
|-----------|---------|-----------|
| `__remill_function_call` | Function call (direct/indirect) | `Memory*(State&, addr_t, Memory*)` |
| `__remill_function_return` | Function return | `Memory*(State&, addr_t, Memory*)` |
| `__remill_jump` | Unconditional jump | `Memory*(State&, addr_t, Memory*)` |
| `__remill_missing_block` | Target block not lifted | `Memory*(State&, addr_t, Memory*)` |

**2. OS Interaction Intrinsics** ([lib/BC/IntrinsicTable.cpp:66-67]())

| Intrinsic | Purpose | Usage Example |
|-----------|---------|---------------|
| `__remill_sync_hyper_call` | Synchronous system interaction | CPUID, RDTSC, segment register updates |
| `__remill_async_hyper_call` | Asynchronous control flow change | Interrupts (`int 0x80`), system calls |

**3. Undefined Value Intrinsics** ([lib/BC/IntrinsicTable.cpp:112-118]())

These intrinsics represent values that are architecturally undefined (e.g., undefined flags after certain operations). They enable optimization passes to treat these as arbitrary values:

- `__remill_undefined_{8,16,32,64}`
- `__remill_undefined_{f32,f64,f80}`

**4. Flag Computation Intrinsics** ([lib/BC/IntrinsicTable.cpp:121-133]())

Used for lazy flag evaluation and optimization:

- `__remill_flag_computation_{zero,sign,overflow,carry}`
- Comparison intrinsics: `__remill_compare_{sle,slt,sge,sgt,ule,ult,ugt,uge,eq,neq}`

Sources: [include/remill/Arch/Runtime/Intrinsics.h:22-110](), [lib/BC/IntrinsicTable.cpp:56-147]()

### Intrinsic Initialization

The `IntrinsicTable` constructor ([lib/BC/IntrinsicTable.cpp:56-147]()) calls `FindIntrinsic()` for each intrinsic:

```c++
static llvm::Function *FindIntrinsic(llvm::Module *module, const char *name) {
  auto function = FindFunction(module, name);
  CHECK(nullptr != function) << "Unable to find intrinsic: " << name;
  
  function->addFnAttr(llvm::Attribute::NoDuplicate);
  InitFunctionAttributes(function);
  function->setLinkage(llvm::GlobalValue::ExternalLinkage);
  
  // Prevent inlining
  function->removeFnAttr(llvm::Attribute::AlwaysInline);
  function->removeFnAttr(llvm::Attribute::InlineHint);
  function->addFnAttr(llvm::Attribute::OptimizeNone);
  function->addFnAttr(llvm::Attribute::NoInline);
  
  return function;
}
```

Key attributes:
- `NoDuplicate`: Prevents duplication (important for side effects)
- `ExternalLinkage`: Makes intrinsic visible to linker
- `NoInline`: Prevents inlining during optimization

Sources: [lib/BC/IntrinsicTable.cpp:34-52]()

### Implementation Flexibility

Intrinsics are intentionally unimplemented, allowing consumers to:

- **Symbolic Execution**: Treat memory intrinsics as symbolic operations
- **Concrete Execution**: Implement as actual memory accesses
- **Static Analysis**: Build abstract representations
- **Tracing**: Log all memory operations
- **Instrumentation**: Insert custom behavior

Example from test harness ([tests/X86/Run.cpp]()): `__remill_sync_hyper_call` is used to virtualize CPUID instructions by reading from a pre-filled state structure.

Sources: [docs/INTRINSICS.md:1-9](), [docs/DESIGN.md:5-10]()

## HyperCall Mechanism

HyperCalls model operations that require OS or hardware interaction. They are categorized as synchronous (immediate, no control flow change) or asynchronous (control flow change).

**HyperCall Types and Usage:**

```mermaid
graph TB
    subgraph "Synchronous HyperCalls"
        SyncEnum["SyncHyperCall::Name<br/>(enum in HyperCall.h)"]
        SyncIntrin["__remill_sync_hyper_call(State&, Memory*, SyncHyperCall::Name)"]
        
        SyncExamples["Examples:<br/>kX86CPUID<br/>kX86ReadTSC<br/>kX86SetSegmentES/SS/DS/FS/GS<br/>kX86SetControlReg0/1/2/3/4"]
    end
    
    subgraph "Asynchronous HyperCalls"
        AsyncEnum["AsyncHyperCall::Name<br/>(enum in HyperCall.h)"]
        AsyncIntrin["__remill_async_hyper_call(State&, addr_t, Memory*)"]
        StateField["state.hyper_call = AsyncHyperCall::Name"]
        
        AsyncExamples["Examples:<br/>kX86IntN (int 0x80)<br/>kX86SysCall<br/>kX86SysRet<br/>kX86IRet"]
    end
    
    SyncIntrin -->|"Calls with"| SyncEnum
    SyncEnum --> SyncExamples
    
    AsyncIntrin -->|"Reads from"| StateField
    StateField -->|"Set by semantic"| AsyncEnum
    AsyncEnum --> AsyncExamples
    
    Semantic["Instruction Semantic<br/>(e.g., INT, SYSCALL)"] --> StateField
    Semantic --> AsyncIntrin
```

Sources: [include/remill/Arch/Runtime/HyperCall.h:21-153]()

### Synchronous HyperCalls

Synchronous hypercalls execute immediately and return control to the lifted code. They are invoked by passing a `SyncHyperCall::Name` enum value to `__remill_sync_hyper_call`.

**Common Synchronous HyperCalls** (from [include/remill/Arch/Runtime/HyperCall.h:21-99]()):

| HyperCall | Purpose | X86 Instructions |
|-----------|---------|------------------|
| `kX86CPUID` | Get CPU capabilities | `CPUID` |
| `kX86ReadTSC` | Read timestamp counter | `RDTSC`, `RDTSCP` |
| `kX86SetSegmentES/SS/DS/FS/GS` | Set segment register | `MOV segreg, ...` |
| `kX86SetControlReg{0,1,2,3,4}` | Set control register | `MOV CR0-CR4, ...` |
| `kX86ReadControlReg{0,1,2,3,4,8}` | Read control register | `MOV ..., CR0-CR8` |

Example usage in semantics ([lib/Arch/X86/Semantics/DATAXFER.cpp:672-676]()):

```c++
template <typename T>
DEF_SEM(MOV_ES, R16W dst, T src) {
  Write(dst, Read(src));
  return __remill_sync_hyper_call(state, memory,
                                  SyncHyperCall::kX86SetSegmentES);
}
```

Sources: [include/remill/Arch/Runtime/HyperCall.h:21-99](), [lib/Arch/X86/Semantics/DATAXFER.cpp:669-724]()

### Asynchronous HyperCalls

Asynchronous hypercalls involve control flow changes (interrupts, exceptions, far jumps). The semantic sets `state.hyper_call` field, then calls `__remill_async_hyper_call`.

**Common Asynchronous HyperCalls** (from [include/remill/Arch/Runtime/HyperCall.h:102-153]()):

| HyperCall | Purpose | X86 Instructions |
|-----------|---------|------------------|
| `kX86IntN` | Software interrupt | `INT imm8` |
| `kX86Int1` | Debug exception | `INT1`/`ICEBP` |
| `kX86Int3` | Breakpoint | `INT3` |
| `kX86Into` | Interrupt on overflow | `INTO` |
| `kX86IRet` | Return from interrupt | `IRET` |
| `kX86SysCall` | System call | `SYSCALL` |
| `kX86SysRet` | Return from system call | `SYSRET` |

Example from [docs/LIFE_OF_AN_INSTRUCTION.md:154-180]() (optimized `int 0x80`):

```c++
// int 0x80
state.hyper_call = AsyncHyperCall::kX86IntN;
state.interrupt_vector = 0x80;
EIP = pc + 12;
return __remill_async_hyper_call(state, EIP, memory)
```

Sources: [include/remill/Arch/Runtime/HyperCall.h:102-153](), [docs/LIFE_OF_AN_INSTRUCTION.md:173-179]()

## State Structure

The `State` structure represents all architectural state (registers, flags, special registers). It is architecture-specific and carefully designed to maintain semantic fidelity. See [State Structures](#6.2) for detailed information.

**State Structure Role in Runtime:**

```mermaid
graph TD
    subgraph "State Structure"
        GPR["General Purpose Registers"]
        FPR["Floating Point / SIMD Registers"]
        Flags["Flags/Status Registers"]
        PC["Program Counter"]
        Hyper["Hypercall Fields<br/>(hyper_call, interrupt_vector)"]
    end
    
    subgraph "__remill_basic_block"
        FuncSig["(State* state, addr_t pc, Memory* memory)"]
        LocalRefs["Local variables (references):<br/>auto& EAX = state->gpr.rax.dword<br/>auto& EBX = state->gpr.rbx.dword"]
    end
    
    subgraph "Semantic Functions"
        ReadState["Read(EAX) // reads from state"]
        WriteState["Write(EAX, val) // writes to state"]
    end
    
    FuncSig -->|"Receives pointer to"| GPR
    FuncSig -->|"Receives pointer to"| FPR
    LocalRefs -->|"Reference fields in"| GPR
    ReadState -->|"Via local refs"| GPR
    WriteState -->|"Via local refs"| GPR
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:42-85]()

### Key Design Properties

From [docs/DESIGN.md:17-26]():

1. **Optimization Prevention**: "Tear fields" prevent load/store coalescing
2. **Uniform Size**: Same size across architecture variants (AVX/non-AVX, 32/64-bit)
3. **Architectural Accuracy**: Fully represents machine state
4. **Conversion Ease**: Easy mapping to/from native machine state

### State Access Pattern

Lifted functions receive a `State*` pointer and create local variable references:

```c++
// From conceptual lifted code (docs/LIFE_OF_AN_INSTRUCTION.md:92-97)
Memory *__remill_basic_block_804b7a3(State *state, addr_t pc, Memory *memory) {
  auto &EIP = state.gpr.rip.dword;
  auto &EAX = state.gpr.rax.dword;
  auto &EBX = state.gpr.rbx.dword;
  auto &ESP = state.gpr.rsp.dword;
  // ...
}
```

This creates a bridge between architecture-specific decoders (which reference register names like "EBX") and architecture-neutral lifting code (which operates on references created in `__remill_basic_block`).

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:70-85]()

## Runtime Integration with Lifting

The runtime support system is tightly integrated with the instruction lifting process. Here's how the components interact during lifting:

```mermaid
graph TD
    subgraph "Instruction Lifting Process"
        direction LR
        
        Decode["Decoding<br>Machine Code → Instruction"]
        Lift["Lifting<br>Instruction → LLVM IR"]
        
        subgraph "Runtime Integration"
            BBFunc["Define __remill_basic_block"]
            StateRefs["Create State References"]
            AddSem["Add Instruction Semantics"]
            MemIntrs["Insert Memory Intrinsics"]
            CtrlIntrs["Insert Control Flow Intrinsics"]
        end
    end
    
    Decode --> Lift
    Lift --> BBFunc
    BBFunc --> StateRefs
    StateRefs --> AddSem
    AddSem --> MemIntrs
    AddSem --> CtrlIntrs
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:11-85](), [docs/LIFE_OF_AN_INSTRUCTION.md:154-180]()

### Basic Block Definition

The lifting process starts by defining a `__remill_basic_block` function, which takes three arguments:
1. A pointer to the `State` structure
2. The program counter (address) of the block
3. A pointer to the `Memory` structure

This function contains local variables that reference fields in the `State` structure, making it easier to access register state in the lifted code.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:42-69]()

### Semantic Function Invocation

For each instruction, the lifter invokes the corresponding semantic function, which operates on the state references and uses memory intrinsics for memory operations. These semantic functions define the actual behavior of the instructions.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:119-142](), [docs/ADD_AN_INSTRUCTION.md:134-142]()

### Control Flow Integration

Control flow operations, such as jumps, calls, and returns, are modeled using control flow intrinsics. These intrinsics allow the runtime to handle the control flow in a way that is appropriate for the specific use case.

For example, an `int 0x80` instruction (system call on Linux) is modeled as an `__remill_async_hyper_call` intrinsic, deferring the actual implementation of the system call to the consumer of the IR.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:223-232](), [lib/Arch/X86/Semantics/SYSCALL.cpp]()

## Conclusion

The Runtime Support System forms the foundation of Remill's approach to binary translation. By providing a set of intrinsics and a well-defined memory model, it creates a clean separation between the binary translation process and the execution environment.

This separation allows Remill to be used in various contexts, from static analysis to dynamic translation, while maintaining the semantic fidelity of the translated code. The runtime system's design emphasizes explicitness about control flows, memory ordering, and memory accesses, ensuring that the translated code accurately models the behavior of the original binary.

Sources: [docs/DESIGN.md](), [docs/LIFE_OF_AN_INSTRUCTION.md:234-240]()

---

