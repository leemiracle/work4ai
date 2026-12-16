<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [docs/ADD_AN_INSTRUCTION.md](docs/ADD_AN_INSTRUCTION.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/INTRINSICS.md](docs/INTRINSICS.md)
- [docs/LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md)
- [docs/OPERATORS.md](docs/OPERATORS.md)
- [docs/README.md](docs/README.md)
- [docs/XED/xed.txt](docs/XED/xed.txt)
- [docs/images/instruction_life_block.png](docs/images/instruction_life_block.png)
- [scripts/build.sh](scripts/build.sh)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



Remill is a static binary translator that translates machine code instructions into LLVM bitcode. It is designed as a **library**, not a standalone tool, providing APIs for other tools to lift binary code into LLVM IR. Notable users include [McSema](https://github.com/lifting-bits/mcsema) for whole-program binary translation and various program analysis frameworks.

Remill supports multiple architectures:
- **x86 and AMD64** (including SSE, AVX, AVX512)
- **AArch64** (64-bit ARM)
- **AArch32** (32-bit ARM)
- **PowerPC** (via Sleigh)
- **SPARC32 and SPARC64**

This document provides a high-level overview of Remill's architecture and how its components work together. For implementation details, see the architecture-specific pages (sections 2.x), the instruction lifting system (section 3), and instruction semantics (section 4).

Sources: [README.md:7-9](), [docs/DESIGN.md:1-3]()

## Core Architecture

Remill's architecture consists of three main layers: architecture backends, the lifting engine, and runtime support.

**Overall System Architecture**

```mermaid
graph TB
    subgraph "Input"
        BIN["Machine Code Bytes"]
        ARCH_SPEC["Architecture Name<br>(e.g., 'amd64', 'aarch64')"]
    end

    subgraph "Architecture Layer"
        ARCH_BASE["remill::Arch<br>(abstract base)"]
        X86["X86Arch<br>lib/Arch/X86/Arch.cpp"]
        AARCH64["AArch64Arch<br>lib/Arch/AArch64/Arch.cpp"]
        SLEIGH["SleighArch<br>lib/Arch/Sleigh/Arch.cpp"]
    end

    subgraph "Lifting Engine"
        DECODER["DecodeInstruction()<br>returns Instruction"]
        TRACE_LIFTER["TraceLifter<br>lib/BC/TraceLifter.cpp"]
        INST_LIFTER["InstructionLifter<br>lib/BC/InstructionLifter.cpp"]
        SEMANTICS["Semantic Functions<br>DEF_SEM/DEF_ISEL"]
    end

    subgraph "Runtime Layer"
        STATE["State Structure<br>include/remill/Arch/*/Runtime/State.h"]
        INTRINSICS["Intrinsics<br>__remill_*"]
        MEMORY["Memory*<br>(opaque pointer)"]
    end

    subgraph "Output"
        LLVM_IR["LLVM Module<br>with lifted functions"]
    end

    BIN --> DECODER
    ARCH_SPEC --> ARCH_BASE
    
    ARCH_BASE --> X86
    ARCH_BASE --> AARCH64
    ARCH_BASE --> SLEIGH
    
    X86 --> DECODER
    AARCH64 --> DECODER
    SLEIGH --> DECODER
    
    DECODER --> TRACE_LIFTER
    TRACE_LIFTER --> INST_LIFTER
    INST_LIFTER --> SEMANTICS
    
    SEMANTICS --> STATE
    SEMANTICS --> INTRINSICS
    SEMANTICS --> MEMORY
    
    INST_LIFTER --> LLVM_IR
```

Sources: [lib/Arch/Arch.cpp:75-96](), [lib/BC/InstructionLifter.cpp:86-225](), [lib/BC/TraceLifter.cpp:50-150]()

### The Arch Class

The `remill::Arch` class is the foundational abstraction that provides a uniform interface for all CPU architectures. Clients obtain an architecture instance via the factory method `Arch::Build()` or `Arch::Get()`.

**Arch Class Interface**

```mermaid
classDiagram
    class Arch {
        <<abstract>>
        +OSName os_name
        +ArchName arch_name
        +unsigned address_size
        +LLVMContext* context
        +DecodeInstruction(addr, bytes, inst) bool
        +PrepareModule(module) void
        +PrepareModuleDataLayout(module) void
        +StateStructType() llvm::StructType*
        +RegisterByName(name) const Register*
        +static Get(os, arch_name) Arch*
        +static Build(context, os, arch_name) Arch*
    }
    
    class X86Arch {
        +ArchDecodeInstruction() bool
        +PopulateRegisterTable() void
        -xed_state_t xed
    }
    
    class AArch64Arch {
        +ArchDecodeInstruction() bool
        +PopulateRegisterTable() void
    }
    
    class AArch32Arch {
        +ArchDecodeInstruction() bool
        +PopulateRegisterTable() void
    }
    
    class SleighArch {
        +ArchDecodeInstruction() bool
        +PopulateRegisterTable() void
        -SleighDecoder decoder
    }
    
    Arch <|-- X86Arch
    Arch <|-- AArch64Arch
    Arch <|-- AArch32Arch
    Arch <|-- SleighArch
    SleighArch <|-- PPCArch
```

Key responsibilities:
1. **Instruction Decoding**: `DecodeInstruction()` converts raw bytes into an `Instruction` object with operands
2. **State Structure**: `StateStructType()` returns the LLVM type for the architecture's register state
3. **Register Lookup**: `RegisterByName()` retrieves register definitions by name
4. **Module Preparation**: `PrepareModule()` injects architecture semantics into LLVM modules

Sources: [lib/Arch/Arch.cpp:75-96](), [include/remill/Arch/Arch.h:60-150](), [lib/Arch/X86/Arch.cpp:80-120](), [lib/Arch/AArch64/Arch.cpp:50-80]()

## Instruction Lifting Pipeline

The core functionality of Remill is translating machine code into LLVM bitcode. This is a multi-stage pipeline coordinated by `TraceLifter` and `InstructionLifter`.

**Lifting Pipeline Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant Arch
    participant TraceLifter
    participant InstrLifter as InstructionLifter
    participant Semantics as Semantic Functions
    participant LLVM as LLVM IRBuilder

    Client->>Arch: Get(os, arch_name)
    Arch-->>Client: Arch instance
    
    Client->>Arch: LoadArchSemantics(module)
    Arch-->>Client: Module with semantics
    
    Client->>TraceLifter: Lift(entry_address)
    
    loop For each instruction
        TraceLifter->>Arch: DecodeInstruction(addr, bytes)
        Arch-->>TraceLifter: Instruction object
        
        TraceLifter->>InstrLifter: LiftIntoBlock(inst, block, is_delayed)
        
        InstrLifter->>Semantics: GetInstructionFunction(module, inst)
        Semantics-->>InstrLifter: llvm::Function* (e.g., ADD_GPRv_IMMz_32)
        
        InstrLifter->>LLVM: CreateCall(sem_func, [state, pc, memory])
        LLVM-->>InstrLifter: CallInst
        
        InstrLifter->>InstrLifter: LiftOperands(inst, call)
        
        InstrLifter-->>TraceLifter: next_pc or control flow intrinsic
    end
    
    TraceLifter-->>Client: Lifted llvm::Function*
```

Key classes and methods:
- `TraceLifter::Lift()` ([lib/BC/TraceLifter.cpp:50-150]()) - Main entry point for lifting
- `InstructionLifter::LiftIntoBlock()` ([lib/BC/InstructionLifter.cpp:130-200]()) - Lifts a single instruction
- `InstructionLifter::LiftOperand()` ([lib/BC/InstructionLifter.cpp:250-350]()) - Converts operands to LLVM values
- `Arch::DecodeInstruction()` - Architecture-specific decoding

Sources: [lib/BC/TraceLifter.cpp:50-150](), [lib/BC/InstructionLifter.cpp:86-225](), [docs/LIFE_OF_AN_INSTRUCTION.md:1-100]()

### Instruction Decoding

Each architecture implements `ArchDecodeInstruction()` to parse raw bytes:

**X86**: Uses Intel XED library ([lib/Arch/X86/Decode.cpp:100-250]())
**AArch64**: Custom decoder using switch statements ([lib/Arch/AArch64/Decode.cpp:50-200]())
**Sleigh**: Uses Ghidra's SLEIGH language processor ([lib/Arch/Sleigh/Arch.cpp:80-150]())

The result is an `Instruction` object ([include/remill/Arch/Instruction.h:40-80]()) containing:
- `function`: Semantic function name (e.g., `"ADD_GPRv_IMMz_32"`)
- `operands`: Vector of operands (registers, immediates, memory addresses)
- `bytes`: Raw instruction bytes
- `arch_name`, `sub_arch_name`: Architecture identifiers

### Semantic Functions

Instruction semantics are implemented using the `DEF_SEM` and `DEF_ISEL` macro system:

```cpp
// Define generic semantic behavior (lib/Arch/X86/Semantics/BINARY.cpp)
template <typename D, typename S1, typename S2>
DEF_SEM(ADD, D dst, S1 src1, S2 src2) {
  auto lhs = Read(src1);
  auto rhs = Read(src2);
  auto res = UAdd(lhs, rhs);
  WriteZExt(dst, res);
  return memory;
}

// Map instruction encodings to semantics
DEF_ISEL(ADD_GPRv_IMMz_32) = ADD<R32W, R32, I32>;
DEF_ISEL(ADD_GPRv_MEMv_32) = ADD<R32W, R32, M32>;
```

The `DEF_ISEL` creates a function named `ADD_GPRv_IMMz_32` that `InstructionLifter` calls at runtime.

### Lifted Function Structure

Each lifted basic block becomes an LLVM function with signature:
```cpp
Memory *__remill_basic_block(State &state, addr_t pc, Memory *memory);
```

- `State &state`: Pointer to architecture state structure (registers, flags)
- `addr_t pc`: Program counter at block entry
- `Memory *memory`: Opaque memory pointer (threaded through all operations)

The function returns an updated `Memory*` pointer. Control flow is handled via intrinsics like `__remill_jump` or `__remill_function_call`.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:42-70](), [include/remill/Arch/Runtime/Intrinsics.h:40-100](), [lib/BC/InstructionLifter.cpp:130-200]()

## Runtime Model: State and Memory

Remill's runtime model consists of two key abstractions: the `State` structure and the `Memory` pointer.

**State Structure Layout**

```mermaid
graph TB
    subgraph "X86State (include/remill/Arch/X86/Runtime/State.h)"
        X86_HYPER["hyper_call: AsyncHyperCall"]
        X86_GPR["gpr: GPR (RAX, RBX, RCX, ...)"]
        X86_SEG["seg: Segments (CS, DS, ES, ...)"]
        X86_ADDR["addr: SegmentCaches"]
        X86_FLAGS["rflag: ArithFlags (CF, PF, AF, ZF, SF, OF)"]
        X86_X87["st: X87Stack"]
        X86_MMX["mmx: MMXRegs"]
        X86_XMM["vec[32]: VectorReg (XMM/YMM/ZMM)"]
    end
    
    subgraph "AArch64State (include/remill/Arch/AArch64/Runtime/State.h)"
        ARM_HYPER["hyper_call: AsyncHyperCall"]
        ARM_GPR["gpr: GPR (X0-X30, SP, PC, XZR)"]
        ARM_SIMD["simd.v[32]: Vec128 (V0-V31)"]
        ARM_SR["sr: StatusRegister (N, Z, C, V)"]
    end
    
    subgraph "Memory Model"
        MEM_PTR["Memory* (opaque pointer)"]
        MEM_READ["__remill_read_memory_8/16/32/64"]
        MEM_WRITE["__remill_write_memory_8/16/32/64"]
        MEM_ATOMIC["__remill_compare_exchange_memory_*"]
    end
    
    X86_GPR --> MEM_READ
    X86_GPR --> MEM_WRITE
    ARM_GPR --> MEM_READ
    ARM_GPR --> MEM_WRITE
    
    MEM_PTR --> MEM_READ
    MEM_PTR --> MEM_WRITE
    MEM_PTR --> MEM_ATOMIC
```

**Key Design Principles**:

1. **Fixed Size**: State structures are sized to accommodate the largest variant (e.g., AVX-512 for x86)
2. **Tear Fields**: Special padding fields prevent compiler optimizations that would break semantics ([include/remill/Arch/X86/Runtime/State.h:698]())
3. **Memory Threading**: The `Memory*` pointer is passed through all operations to enforce ordering
4. **Intrinsic Abstraction**: Memory accesses use `__remill_read_memory_*` / `__remill_write_memory_*`, allowing downstream tools to implement them however they want

Sources: [include/remill/Arch/X86/Runtime/State.h:40-700](), [include/remill/Arch/AArch64/Runtime/State.h:40-300](), [include/remill/Arch/Runtime/Intrinsics.h:40-150](), [docs/DESIGN.md:15-35]()

## Build System and Dependencies

Remill uses CMake with vcpkg for dependency management. The build process compiles both the Remill library and architecture-specific semantics into LLVM bitcode.

**Build System Flow**

```mermaid
graph TB
    subgraph "Entry Points"
        BUILD_SH["scripts/build.sh<br>--llvm-version 17<br>--prefix /usr/local"]
        CMAKE_DIRECT["cmake -G Ninja -B build"]
    end
    
    subgraph "Dependency Resolution"
        VCPKG_HELPER["cmake/vcpkg_helper.cmake<br>DownloadVcpkgLibraries()"]
        LIBRARY_VERSION["vcpkg_OS_LLVM_ARCH<br>(e.g., vcpkg_ubuntu-22.04_llvm-17_amd64)"]
        CXX_COMMON["GitHub: lifting-bits/cxx-common<br>Pre-built: LLVM, XED, gflags, glog, gtest"]
    end
    
    subgraph "CMake Configuration"
        ROOT_CMAKE["CMakeLists.txt"]
        BC_COMPILER["cmake/BCCompiler.cmake<br>add_runtime() function"]
        SETTINGS["cmake/settings.cmake"]
    end
    
    subgraph "Compilation"
        SEMANTICS_CPP["lib/Arch/*/Semantics/*.cpp"]
        CLANG_BC["clang++ -emit-llvm -c → .bc files"]
        LLVM_LINK["llvm-link → semantics.bc"]
        REMILL_LIB["libremill.a / libremill.so"]
    end
    
    subgraph "Installation"
        INSTALL["make install"]
        SHARE["share/remill/{version}/semantics/*.bc"]
        BIN["bin/remill-lift-{version}"]
        INCLUDE["include/remill/"]
    end
    
    BUILD_SH --> VCPKG_HELPER
    CMAKE_DIRECT --> VCPKG_HELPER
    
    VCPKG_HELPER --> LIBRARY_VERSION
    LIBRARY_VERSION --> CXX_COMMON
    
    CXX_COMMON --> ROOT_CMAKE
    ROOT_CMAKE --> BC_COMPILER
    ROOT_CMAKE --> SETTINGS
    
    BC_COMPILER --> SEMANTICS_CPP
    SEMANTICS_CPP --> CLANG_BC
    CLANG_BC --> LLVM_LINK
    
    ROOT_CMAKE --> REMILL_LIB
    
    LLVM_LINK --> INSTALL
    REMILL_LIB --> INSTALL
    
    INSTALL --> SHARE
    INSTALL --> BIN
    INSTALL --> INCLUDE
```

**Key Build Components**:

| Component | Purpose | Location |
|-----------|---------|----------|
| `scripts/build.sh` | Convenience wrapper for building Remill | [scripts/build.sh:1-467]() |
| `vcpkg_helper.cmake` | Downloads pre-built dependencies from cxx-common | [cmake/vcpkg_helper.cmake]() (implied) |
| `BCCompiler.cmake` | Compiles semantics to LLVM bitcode | [cmake/BCCompiler.cmake]() (implied) |
| `LIBRARY_VERSION` | Naming scheme: `vcpkg_{OS}_{LLVM_VERSION}_{ARCH}` | [scripts/build.sh:201-210]() |

**LLVM Version Support**: Remill supports LLVM 15, 16, and 17. The build script determines which pre-built dependencies to download based on OS, LLVM version, and architecture.

Sources: [scripts/build.sh:88-221](), [README.md:71-135](), [Dockerfile:26-46]()

## Testing Framework

Remill validates semantic correctness by comparing native execution against lifted execution. Tests are defined in assembly using macros and executed via Google Test.

**Testing Architecture**

```mermaid
graph TB
    subgraph "Test Definition (tests/X86/Tests.S)"
        TEST_S["test_file.S"]
        TEST_BEGIN["TEST_BEGIN(TestName, num_args)"]
        TEST_INPUTS["TEST_INPUTS(val1, val2, ...)"]
        TEST_END["TEST_END"]
        TEST_TABLE["__test_table section<br>(test metadata)"]
    end
    
    subgraph "Test Compilation"
        LIFT_EXEC["lift-x86-tests executable<br>(uses remill-lift)"]
        BC_OUTPUT["tests_x86.bc"]
        COMPILE_BC["clang -c tests_x86.bc"]
        FINAL_ASM["tests_x86.o"]
    end
    
    subgraph "Test Execution (tests/X86/Run.cpp)"
        GTEST["GoogleTest main()"]
        RUN_TEST["InstrTest::SemanticsMatchNative"]
        INVOKE_NATIVE["InvokeTestCase()<br>Execute on real CPU"]
        LIFTED_FUNC["Execute lifted_test()"]
        SAVE_NATIVE["gNativeState"]
        SAVE_LIFTED["gLiftedState"]
    end
    
    subgraph "Verification"
        COMPARE["CompareStates()"]
        EXPECT["EXPECT_EQ(native.reg, lifted.reg)"]
        SIGNAL["Signal Handler<br>(SIGSEGV/SIGILL recovery)"]
    end
    
    TEST_S --> TEST_BEGIN
    TEST_BEGIN --> TEST_INPUTS
    TEST_INPUTS --> TEST_END
    TEST_END --> TEST_TABLE
    
    TEST_TABLE --> LIFT_EXEC
    LIFT_EXEC --> BC_OUTPUT
    BC_OUTPUT --> COMPILE_BC
    COMPILE_BC --> FINAL_ASM
    
    FINAL_ASM --> GTEST
    GTEST --> RUN_TEST
    
    RUN_TEST --> INVOKE_NATIVE
    RUN_TEST --> LIFTED_FUNC
    
    INVOKE_NATIVE --> SAVE_NATIVE
    LIFTED_FUNC --> SAVE_LIFTED
    
    SAVE_NATIVE --> COMPARE
    SAVE_LIFTED --> COMPARE
    
    COMPARE --> EXPECT
    INVOKE_NATIVE --> SIGNAL
```

**Test Example** (from [tests/X86/Tests.S]() or [tests/AArch64/Tests.S]()):

```asm
TEST_BEGIN(ADDr32i32, 2)
TEST_IGNORE_FLAGS(AF)
TEST_INPUTS(
    0, 0,
    1, 0,
    0xFFFFFFFF, 1,
    0x7FFFFFFF, 1)
    
    add ARG1_32, ARG2_32
TEST_END
```

This generates:
1. Native test function that executes `add` directly
2. Lifted test function from `remill-lift`
3. Test runner that compares `gNativeState` vs `gLiftedState`

**Test Macros**:
- `TEST_BEGIN(name, num_args)`: Declares a test with N input arguments
- `TEST_INPUTS(...)`: Specifies input values (executed with all flag permutations)
- `TEST_IGNORE_FLAGS(...)`: Marks undefined flags (e.g., AF for ADD)
- `TEST_END`: Finalizes test definition

Sources: [docs/ADD_AN_INSTRUCTION.md:128-175](), [Dockerfile:42-45](), [README.md:11-14]()

## Key Concepts

### Intrinsics

Remill defines intrinsics as abstract operations that downstream tools implement. All intrinsics are declared in [include/remill/Arch/Runtime/Intrinsics.h:40-200]() but have no implementation in Remill itself.

| Category | Intrinsics | Purpose |
|----------|-----------|---------|
| **Memory Access** | `__remill_read_memory_8/16/32/64/f32/f64`<br>`__remill_write_memory_8/16/32/64/f32/f64` | Read/write program memory (not State or stack) |
| **Control Flow** | `__remill_function_call`<br>`__remill_function_return`<br>`__remill_jump`<br>`__remill_missing_block` | Indicate indirect control flow |
| **Hypercalls** | `__remill_sync_hyper_call`<br>`__remill_async_hyper_call` | System calls, interrupts, exceptions |
| **Atomic Ops** | `__remill_compare_exchange_memory_*`<br>`__remill_fetch_and_add/sub/or/and/xor` | Atomic read-modify-write |
| **Barriers** | `__remill_barrier_load`<br>`__remill_barrier_store`<br>`__remill_atomic_begin/end` | Memory ordering and atomic regions |

**Why Intrinsics?** They allow Remill to be semantically accurate without dictating implementation. A user might:
- Replace intrinsics with LLVM `load`/`store` for concrete execution
- Implement symbolic memory for symbolic execution
- Trace memory accesses for dynamic analysis

Sources: [include/remill/Arch/Runtime/Intrinsics.h:40-200](), [docs/INTRINSICS.md:1-10](), [docs/DESIGN.md:5-11]()

### Operators

Semantic functions use operators defined in [include/remill/Arch/Runtime/Operators.h:40-800](). These wrap intrinsics and provide type-safe operations:

**Common Operators**:
- `Read(src)`, `Write(dst, val)`, `WriteZExt(dst, val)`, `WriteSExt(dst, val)`, `WriteTrunc(dst, val)`
- Arithmetic: `UAdd`, `USub`, `UMul`, `UDiv`, `SAdd`, `SSub`, `FAdd`, `FSub`
- Bitwise: `UAnd`, `UOr`, `UXor`, `UNot`, `UShl`, `UShr`, `SShr`
- Vector: `UReadV32`, `UWriteV32`, `UExtractV32`, `UInsertV32`, `UClearV`

Operators handle:
1. Type conversions (e.g., zero-extension when writing to wider registers)
2. Memory pointer threading
3. Vector element access

**Example Semantic Function**:

```cpp
// lib/Arch/AArch64/Semantics/BINARY.cpp
template <typename D, typename S1, typename S2>
DEF_SEM(ORN, D dst, S1 src1, S2 src2) {
  WriteZExt(dst, UOr(Read(src1), UNot(Read(src2))));
  return memory;
}

// Instruction selection
DEF_ISEL(ORN_32_LOG_SHIFT) = ORN<R32W, R32, R32>;
DEF_ISEL(ORN_64_LOG_SHIFT) = ORN<R64W, R64, R64>;
```

This templated approach allows one semantic implementation to handle multiple instruction encodings (different operand sizes, types, and addressing modes).

Sources: [include/remill/Arch/Runtime/Operators.h:40-800](), [docs/OPERATORS.md:1-150](), [docs/ADD_AN_INSTRUCTION.md:46-80]()

## Conclusion

Remill provides a powerful framework for binary translation, lifting machine code from multiple architectures into a unified LLVM bitcode representation. Its architecture-neutral approach, combined with accurate instruction semantics and testing, makes it suitable as a foundation for more complex binary analysis and transformation tools.

For more detailed information on specific aspects of Remill, refer to:
- [How instructions are lifted](#3.1) for details on the lifting process
- [How to add an instruction](#4.1) for extending Remill with new instructions
- [Design and architecture](#7) for deeper architectural concepts

---

