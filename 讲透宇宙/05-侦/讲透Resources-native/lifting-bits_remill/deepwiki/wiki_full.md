# Page: Overview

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

# Page: Architecture System

# Architecture System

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



The Architecture System in Remill provides the foundation for handling different CPU architectures within the binary translation framework. This system defines abstractions for working with various instruction set architectures (ISAs) like x86, AMD64, AArch64, and SPARC, enabling the translation of machine code to LLVM IR in an architecture-independent way.

For information about instruction lifting mechanisms, see [Instruction Lifting System](#3).

## Architecture Abstraction Overview

The Architecture System uses a hierarchy of classes to represent different CPU architectures with a common interface, while allowing architecture-specific customizations.

```mermaid
classDiagram
    class Arch {
        +OSName os_name
        +ArchName arch_name
        +unsigned address_size
        +llvm::LLVMContext* context
        +Build(context, os, arch_name) ArchPtr
        +Get(context, os, arch_name) ArchPtr
        +DecodeInstruction(address, bytes, inst, context)
        +PopulateRegisterTable()
        +RegisterByName(name) Register*
        +IsX86(), IsAMD64(), IsAArch64() bool
    }

    class ArchBase {
        +RegisterTable registers
        +state_type
        +AddRegister(name, type, offset, parent)
        +RegisterAtStateOffset(offset) Register*
        +ForEachRegister(callback)
        +InitFromSemanticsModule(module)
    }

    class DefaultContextAndLifter {
        +ArchDecodeInstruction(address, bytes, inst)
        +DefaultLifter(intrinsics)
        +CreateInitialContext()
        +FillInFlowFromCategoryAndDefaultContext(inst)
    }

    class X86Arch {
        +X86-specific state
        +X86-specific decoding
    }

    class AArch64Arch {
        +AArch64-specific state
        +AArch64-specific decoding
    }

    class SPARC32Arch {
        +SPARC32-specific state
        +SPARC32-specific decoding
    }

    Arch <|-- ArchBase
    ArchBase <|-- DefaultContextAndLifter
    DefaultContextAndLifter <|-- X86Arch
    DefaultContextAndLifter <|-- AArch64Arch
    DefaultContextAndLifter <|-- SPARC32Arch
```

Sources: [lib/Arch/Arch.cpp:74-85](), [include/remill/Arch/Arch.h:170-170](), [lib/Arch/X86/Arch.cpp](), [lib/Arch/AArch64/Arch.cpp:110-143](), [lib/Arch/SPARC32/Arch.cpp:128-144]()

## Architecture Identification and Selection

Remill uses enumeration values to identify supported architectures, with a factory pattern to instantiate the appropriate architecture implementation.

```mermaid
flowchart TD
    A["Arch::Build/Get"] --> B{"GetArchByName"}
    B -->|"kArchX86/AMD64"| C["GetX86"]
    B -->|"kArchAArch64"| D["GetAArch64"]
    B -->|"kArchAArch32"| E["GetAArch32"]
    B -->|"kArchSparc32"| F["GetSPARC32"]
    B -->|"kArchSparc64"| G["GetSPARC64"]
    B -->|"kArchPPC"| H["GetSleighPPC"]
    B -->|"*_SLEIGH"| I["GetSleigh* variants"]
    
    C --> X["X86Arch instance"]
    D --> Y["AArch64Arch instance"]
    E --> Z["AArch32Arch instance"]
    F --> S32["SPARC32Arch instance"]
    G --> S64["SPARC64Arch instance"]
    H --> P["PPCArch instance"]
    I --> SL["Sleigh-based Arch instances"]
    
    X --> R["Return ArchPtr"]
    Y --> R
    Z --> R
    S32 --> R
    S64 --> R
    P --> R
    SL --> R
```

Sources: [lib/Arch/Arch.cpp:160-254](), [lib/Arch/Name.cpp:37-87](), [include/remill/Arch/Name.h:100-124]()

## Register Management

The Architecture System provides a register abstraction layer to handle different register sets across architectures. Each register is defined with its name, size, offset in the state structure, and relationship to other registers.

```mermaid
classDiagram
    class Register {
        +std::string name
        +uint64_t offset
        +uint64_t size
        +llvm::Type* type
        +llvm::Constant* constant_name
        +Register* parent
        +vector<Register*> children
        +AddressOf(state_ptr, ir) llvm::Value*
        +EnclosingRegister() Register*
        +EnclosedRegisters() vector<Register*>
    }

    class ArchBase {
        +vector<std::unique_ptr<Register>> registers
        +map<std::string, Register*> reg_by_name
        +vector<Register*> reg_by_offset
        +AddRegister(name, type, offset, parent)
        +RegisterByName(name) Register*
        +PopulateRegisterTable()
    }

    ArchBase --> Register : creates and owns
```

The register system handles:
- Register hierarchies (e.g., RAX contains EAX, which contains AX, etc.)
- Register addressing in the state structure
- Register name lookups
- Architecture-specific register characteristics

Sources: [lib/Arch/Arch.cpp:465-682](), [include/remill/Arch/Arch.h:108-168]()

## CPU State Representation

Each architecture defines a state structure that represents the CPU state, including general-purpose registers, floating-point registers, and special-purpose registers.

| Architecture | State Structure | Register Types | Notable Features |
|--------------|----------------|----------------|------------------|
| X86/AMD64    | `X86State`     | General purpose (EAX/RAX, etc.), FPU, XMM/YMM/ZMM | Segment registers, x87 FPU stack |
| AArch64      | `AArch64State` | General purpose (X0-X31), SIMD (V0-V31) | NZCV flags, FP control registers |
| SPARC        | `SPARC32State`/`SPARC64State` | Integer (g/o/l/i registers), FP | Register windows |
| AArch32      | `AArch32State` | General purpose (R0-R15), SIMD | Mode-specific registers |

Example from AArch64:

```mermaid
classDiagram
    class AArch64State {
        +SIMD simd
        +GPR gpr
        +NZCV nzcv
        +FPCR fpcr
        +FPSR fpsr
        +SR sr
    }
    
    class GPR {
        +Reg x0-x30
        +Reg sp
        +Reg pc
    }
    
    class SIMD {
        +vec128_t v[32]
    }
    
    class NZCV {
        +n: bit 31
        +z: bit 30
        +c: bit 29
        +v: bit 28
    }
    
    AArch64State --> GPR
    AArch64State --> SIMD
    AArch64State --> NZCV
```

Sources: [include/remill/Arch/AArch64/Runtime/State.h:307-335](), [lib/Arch/SPARC64/Arch.cpp:110-347](), [lib/Arch/X86/Arch.cpp]()

## The Instruction Decoding Process

Architecture implementations provide methods to decode machine code bytes into a generic `Instruction` structure. The decoding process varies by architecture but follows a common pattern:

```mermaid
flowchart TD
    A["DecodeInstruction(address, bytes, inst, context)"] --> B["Architecture-specific decoder"]
    B -->|"X86"| C["XED-based decoding"]
    B -->|"AArch64"| D["AArch64 custom decoder"]
    B -->|"SPARC"| E["SPARC custom decoder"]
    B -->|"*_SLEIGH"| F["SLEIGH-based decoding"]
    
    C --> G["Populate Instruction fields"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Determine instruction category"]
    H --> I["Set up instruction flow information"]
    I --> J["Create operands"]
    J --> K["Return decoded instruction"]
```

Each architecture implements specialized decoding logic:
- X86/AMD64 uses XED (the X86 Encoder Decoder)
- AArch64 and SPARC use custom decoders
- Sleigh-based architectures use the SLEIGH decompiler from Ghidra

Sources: [lib/Arch/X86/Arch.cpp:356-378](), [lib/Arch/AArch64/Arch.cpp:118-186](), [lib/Arch/SPARC32/Arch.cpp:146-186](), [lib/Arch/Sleigh/AArch64Arch.cpp:54-73]()

## Architecture Factory System

The `Arch` class provides static factory methods for creating architecture instances:

```mermaid
sequenceDiagram
    participant Client
    participant Arch
    participant ArchImpl
    
    Client->>Arch: Get(context, os, arch_name)
    Arch->>Arch: Build(context, os, arch_name)
    Arch->>Arch: GetArchByName(context, os, arch_name)
    
    alt arch_name is X86/AMD64
        Arch->>Arch: GetX86(context, os, arch_name)
        Arch->>ArchImpl: new X86Arch(context, os, arch_name)
    else arch_name is AArch64
        Arch->>Arch: GetAArch64(context, os, arch_name)
        Arch->>ArchImpl: new AArch64Arch(context, os, arch_name)
    else arch_name is SPARC
        Arch->>Arch: GetSPARC32/64(context, os, arch_name)
        Arch->>ArchImpl: new SPARC32/64Arch(context, os, arch_name)
    end
    
    Arch->>ArchImpl: PopulateRegisterTable()
    Arch-->>Client: return ArchPtr
```

This factory system ensures:
1. Architecture-appropriate implementations
2. Proper initialization of register tables
3. Consistent interfaces across architectures

Sources: [lib/Arch/Arch.cpp:255-278](), [lib/Arch/Name.cpp:20-35]()

## Architecture-Specific Features

Different architectures expose features specific to their design:

| Architecture | Specific Features | Methods |
|--------------|-------------------|---------|
| X86/AMD64    | x87 FPU, AVX/AVX512 | `IsX86()`, `IsAMD64()` |
| AArch64      | NEON, ARM features | `IsAArch64()` |
| SPARC        | Register windows, delay slots | `IsSPARC32()`, `IsSPARC64()`, `MayHaveDelaySlot()` |
| PPC          | PowerPC features | `IsPPC()` |

### Architecture Detection and Feature Identification

```mermaid
flowchart TD
    A["Client Code"] --> B["Arch::Get()"]
    B --> C["Architecture Instance"]
    C --> D{"Feature Detection"}
    D -->|"IsX86()"| E["X86-specific handling"]
    D -->|"IsAArch64()"| F["AArch64-specific handling"]
    D -->|"IsSPARC*()"| G["SPARC-specific handling"]
    D -->|"MemoryAccessIsLittleEndian()"| H["Endianness handling"]
    D -->|"MayHaveDelaySlot()"| I["Delay slot handling"]
```

Sources: [lib/Arch/Arch.cpp:391-445](), [lib/Arch/SPARC64/Arch.cpp:94-107]()

## Module Preparation and Function Lifting

The Architecture System provides methods to prepare LLVM modules for binary translation and define lifted functions:

```mermaid
flowchart TD
    A["Arch::PrepareModule()"] --> B["PrepareModuleDataLayout()"]
    B --> C["Set target triple and data layout"]
    C --> D["Remove unwanted attributes"]
    
    E["Arch::DeclareLiftedFunction()"] --> F["Create function declaration"]
    F --> G["Set up function arguments"]
    G --> H["Configure function attributes"]
    
    I["Arch::DefineLiftedFunction()"] --> J["DeclareLiftedFunction()"]
    J --> K["InitializeEmptyLiftedFunction()"]
    K --> L["Add state and local variables"]
    L --> M["FinishLiftedFunctionInitialization()"]
```

The Architecture System ensures that:
1. LLVM modules have correct data layout and target triple
2. Lifted functions have the correct signature and calling convention
3. Architecture-specific initialization is performed

Sources: [lib/Arch/Arch.cpp:684-776]()

## Extending Remill with New Architectures

To add support for a new architecture, one must:

1. Define a new architecture name in `ArchName` enum
2. Create an architecture-specific state structure
3. Implement a new architecture class derived from `ArchBase`
4. Add factory methods to `Arch::GetArchByName`
5. Implement instruction decoding
6. Register the architecture in the build system

This extensibility allows Remill to support a wide range of architectures while maintaining a consistent interface for binary translation.

Sources: [lib/Arch/Arch.cpp:160-254](), [lib/Arch/CMakeLists.txt:15-52]()

---

# Page: X86 Architecture

# X86 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document describes the X86 architecture implementation in Remill, which provides the foundation for translating X86 and AMD64 machine code into LLVM IR. The X86 architecture module handles instruction decoding, register management, and semantic interpretation for both 32-bit (X86) and 64-bit (AMD64) instruction sets, including extended feature sets like AVX and AVX512.

For information about AArch64 architecture implementation, see [AArch64 Architecture](#2.2).

## Architecture Class Structure

The X86 architecture in Remill is implemented through a hierarchy of classes that provide increasing levels of specialization.

```mermaid
classDiagram
    class Arch {
        <<Abstract>>
        +OSName os_name
        +ArchName arch_name
        +unsigned address_size
        +LLVMContext* context
        +DecodeInstruction()
        +PopulateRegisterTable()
        +FinishLiftedFunctionInitialization()
    }
    
    class ArchBase {
        -std::vector~Register*~ reg_by_offset
        -std::unordered_map~std::string, Register*~ reg_by_name
        +llvm::StructType* StateStructType()
        +const Register* RegisterByName()
        +AddRegister()
    }
    
    class X86ArchBase {
        +std::string_view StackPointerRegisterName()
        +std::string_view ProgramCounterRegisterName()
        +llvm::Triple Triple()
        +llvm::DataLayout DataLayout()
    }
    
    class X86Arch {
        -xed_state_t xed_state_
        +ArchDecodeInstruction()
        -DecodeXEDInstruction()
    }
    
    Arch <|-- ArchBase
    ArchBase <|-- X86ArchBase
    X86ArchBase <|-- X86Arch
```

The `X86Arch` class implements X86-specific instruction decoding and register management. It leverages the Intel XED library for instruction decoding and provides facilities for translating decoded instructions into Remill's internal representation.

Sources: [lib/Arch/X86/Arch.cpp:125-148](), [include/remill/Arch/Arch.h:170-450]()

## X86 Variants and Feature Sets

Remill supports multiple variants of the X86 architecture, differentiated by addressing mode and feature set support:

| Architecture Name | Address Size | Key Features |
|-------------------|--------------|--------------|
| kArchX86          | 32-bit       | Base X86 instruction set |
| kArchX86_AVX      | 32-bit       | AVX instruction set extensions |
| kArchX86_AVX512   | 32-bit       | AVX512 instruction set extensions |
| kArchAMD64        | 64-bit       | Base AMD64 instruction set |
| kArchAMD64_AVX    | 64-bit       | AVX instruction set extensions |
| kArchAMD64_AVX512 | 64-bit       | AVX512 instruction set extensions |

The architecture variant affects instruction decoding, register name resolution, and determines which semantic implementations are used for instruction lifting.

Sources: [lib/Arch/Arch.cpp:48-68](), [lib/Arch/Arch.cpp:190-228]()

## Instruction Decoding Process

X86 instruction decoding in Remill relies on Intel's XED library, which provides comprehensive support for the X86 instruction set. The decoding process converts raw bytes into structured instruction representations.

```mermaid
flowchart TD
    A["Machine Code Bytes"] --> B["XED Decoder"]
    B --> C["XED Instruction Representation"]
    
    C --> D["Instruction Category Detection"]
    C --> E["Operand Extraction"]
    C --> F["Function Name Determination"]
    
    D --> G["Remill Instruction Object"]
    E --> G
    F --> G
    
    subgraph "Intel XED Library"
        B
        C
    end
    
    subgraph "Remill X86Arch Implementation"
        D
        E
        F
        G
    end
```

The decoding process involves:

1. **Initialization**: Setting up the XED decoder with the appropriate mode (32-bit or 64-bit)
2. **Instruction Decoding**: Using XED to decode the raw bytes into an instruction representation
3. **Category Classification**: Determining the instruction's category (branch, call, return, etc.)
4. **Operand Extraction**: Converting XED operands to Remill operands
5. **Function Name Generation**: Creating a unique function name that will be used for instruction semantics

Sources: [lib/Arch/X86/Arch.cpp:357-378](), [lib/Arch/X86/Arch.cpp:918-1042]()

## Instruction Categorization

Remill categorizes instructions to guide the lifting process, especially for control flow instructions. The X86 implementation uses XED instruction class information to determine categories:

| Instruction Category | Description | X86 Examples |
|----------------------|-------------|-------------|
| kCategoryNormal | Standard, non-branching instructions | MOV, ADD, SUB |
| kCategoryDirectJump | Direct unconditional branches | JMP rel32 |
| kCategoryIndirectJump | Indirect unconditional branches | JMP r/m32 |
| kCategoryDirectFunctionCall | Direct function calls | CALL rel32 |
| kCategoryIndirectFunctionCall | Indirect function calls | CALL r/m32 |
| kCategoryFunctionReturn | Function return instructions | RET |
| kCategoryConditionalBranch | Conditional branches | JZ, JNZ, JG, etc. |
| kCategoryAsyncHyperCall | System/privileged instructions | SYSCALL, INT |

The categorization is performed in `CreateCategory()` function by examining the XED instruction class and operands to determine the appropriate Remill category.

Sources: [lib/Arch/X86/Arch.cpp:193-247]()

## Operand Handling

X86 operands are decoded from XED representations into Remill's standardized operand format. The X86 architecture supports various operand types that require specialized handling:

```mermaid
flowchart TD
    A["XED Operand"] --> B{Operand Type}
    
    B -->|"Memory (MEM0/MEM1)"| C["DecodeMemory()"]
    C --> C1["Base Register"]
    C --> C2["Index Register"]
    C --> C3["Scale"]
    C --> C4["Displacement"]
    C --> C5["Segment"]
    
    B -->|"Register (REG0-8)"| D["DecodeRegister()"]
    D --> D1["Register Name"]
    D --> D2["Register Size"]
    
    B -->|"Immediate (IMM0/IMM1)"| E["DecodeImmediate()"]
    E --> E1["Immediate Value"]
    E --> E2["Signedness"]
    
    B -->|"Relative Branch (RELBR)"| F["DecodeRelativeBranch()"]
    F --> F1["Target Calculation"]
    
    C1 --> G["Remill Operand"]
    C2 --> G
    C3 --> G
    C4 --> G
    C5 --> G
    D1 --> G
    D2 --> G
    E1 --> G
    E2 --> G
    F1 --> G
```

Key aspects of operand handling:

1. **Memory Operands**: Decoded with base, index, scale, and displacement components, plus segment information
2. **Register Operands**: Mapped to architecture-specific register names with appropriate sizes
3. **Immediate Operands**: Handled as signed or unsigned values based on instruction semantics
4. **PC-Relative Operands**: Special handling for RIP-relative addressing in 64-bit mode

Special cases include:
- Lock prefixes are removed during decoding and handled by wrapper semantics
- PC-relative addressing is handled by using a special "NEXT_PC" register name
- Segment register overrides have specific handling for different addressing modes

Sources: [lib/Arch/X86/Arch.cpp:414-765]()

## Register Management

The X86 architecture implementation defines a complex register system with various sizes and overlapping regions. Registers are represented in a hierarchical structure where larger registers can contain smaller ones.

```mermaid
flowchart TD
    subgraph "General Purpose Registers"
        RAX["RAX (64-bit)"] --- EAX["EAX (32-bit)"]
        EAX --- AX["AX (16-bit)"]
        AX --- AL["AL (8-bit)"]
        AX --- AH["AH (8-bit)"]
    end
    
    subgraph "Vector Registers"
        ZMM0["ZMM0 (512-bit)"] --- YMM0["YMM0 (256-bit)"]
        YMM0 --- XMM0["XMM0 (128-bit)"]
    end
    
    subgraph "Special Registers"
        RIP["RIP/EIP (Program Counter)"]
        RFLAGS["RFLAGS/EFLAGS (Flags)"]
        RSP["RSP/ESP (Stack Pointer)"]
    end
    
    subgraph "X87 FPU Registers"
        ST0["ST0 (80-bit)"]
        ST1["ST1 (80-bit)"]
        ST7["ST7 (80-bit)"]
    end
```

Remill handles register aliasing by:
1. Creating a table of register information with parent-child relationships
2. Mapping register names to their locations in the State structure
3. Providing methods to find registers by name or offset
4. Supporting access to enclosed registers

Register naming follows standard X86 conventions, with special handling for:
- Zero registers (XZR, WZR)
- Stack pointer registers (SP, ESP)
- Segment registers (CS, DS, etc.)
- SIMD registers with different width interpretations (XMM/YMM/ZMM)

Sources: [lib/Arch/X86/Arch.cpp:381-403](), [lib/Arch/Arch.cpp:465-505]()

## Unique X86 Features

The X86 architecture implementation includes several unique features to handle X86-specific characteristics:

### LOCK Prefix Handling

The LOCK prefix for atomic memory operations is handled by:
1. Removing the LOCK prefix during decoding
2. Mapping the instruction form to its non-LOCK variant
3. Using a lookup table to find the corresponding unlocked instruction form
4. Surrounding the instruction semantics with atomic begin/end intrinsics at the lifting stage

Sources: [lib/Arch/X86/Arch.cpp:249-315](), [lib/Arch/X86/Arch.cpp:317-354]()

### X87 Floating Point Support

X87 floating-point instructions have special handling due to their stack-based register model and 80-bit precision. Key aspects include:

1. Stack manipulation operations (PUSH_X87_STACK, POP_X87_STACK)
2. Tracking of the top-of-stack pointer in the status word
3. Special handling for floating-point exceptions
4. Implementation of complex transcendental functions

Sources: [lib/Arch/X86/Semantics/X87.cpp:20-52](), [lib/Arch/X86/Semantics/X87.cpp:76-108]()

### Instruction Fusing

Some instruction sequences can be recognized and fused together:
- `CALL` followed by `POP` (create a position-independent reference)
- `SETHI` and `OR` in SPARC architectures

This allows for better semantic representation of certain instruction idioms.

Sources: [lib/Arch/X86/Arch.cpp:918-1042]()

## Integration with Lifting System

The X86 architecture implementation provides the foundation for instruction lifting, which converts machine code to LLVM IR:

```mermaid
flowchart LR
    A["X86Arch"] --> B["Instruction Decoding"]
    B --> C["Instruction Object"]
    C --> D["InstructionLifter"]
    D --> E["Function Name Determination"]
    E --> F["Semantic Function Lookup"]
    F --> G["Instruction Semantics"]
    G --> H["LLVM IR Generation"]
    
    subgraph "Arch Layer (X86)"
        A
        B
        C
    end
    
    subgraph "Lifting Layer"
        D
        E
        F
        G
        H
    end
```

The X86Arch class provides the necessary information for the lifting process:
1. Decoded instruction with category and operands
2. Register access information
3. Stack and program counter register identification
4. Function name for semantic implementation lookup
5. Architecture-specific LLVM module preparation

Sources: [lib/Arch/X86/Arch.cpp:918-1042](), [lib/Arch/Arch.cpp:684-737]()

## Conclusion

The X86 architecture implementation in Remill provides a comprehensive system for decoding and representing X86 and AMD64 instructions for the purpose of lifting them to LLVM IR. It handles the complexity of the X86 instruction set through careful integration with the XED decoder library, detailed operand modeling, and thorough register management. This architecture-specific implementation enables Remill to accurately translate X86 binary code to LLVM IR for analysis and transformation.

---

# Page: AArch64 Architecture

# AArch64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S](tests/AArch64/BINARY/FMADD_t_FLOATDP3.S)
- [tests/AArch64/Tests.S](tests/AArch64/Tests.S)

</details>



## Purpose and Scope

This document details the AArch64-specific architecture implementation in Remill, including instruction decoding, register management, and state representation. The AArch64 architecture module is responsible for translating AArch64 (ARM 64-bit) machine code instructions into LLVM IR through Remill's lifting process.

For information about AArch64 instruction semantics implementation, see [AArch64 Semantics](#4.2).

## Architecture Overview

Remill supports AArch64 as one of its core architectures, implementing it through both a native decoder and a Sleigh-based decoder (leveraging Ghidra's Sleigh disassembler). The architecture implementation follows Remill's general architecture abstraction pattern while providing AArch64-specific functionality.

```mermaid
flowchart TB
    subgraph "AArch64 Architecture System"
        AArch64Base["AArch64ArchBase<br>Base class for AArch64"]
        AArch64Arch["AArch64Arch<br>Sleigh-based implementation"]
        AArch64State["AArch64State<br>Register state"]
        
        AArch64Decoder["SleighAArch64Decoder<br>Instruction decoder"]
        
        AArch64Tests["AArch64 Tests<br>Instruction test suite"]
    end
    
    subgraph "Remill Core"
        ArchBase["ArchBase<br>Generic architecture interface"]
        Instruction["Instruction<br>Generic instruction representation"]
        SleighDecoder["SleighDecoder<br>Generic Sleigh interface"]
    end
    
    subgraph "Architecture Naming"
        ArchName["ArchName enum<br>kArchAArch64LittleEndian"]
    end
    
    ArchBase --> AArch64Base
    AArch64Base --> AArch64Arch
    SleighDecoder --> AArch64Decoder
    AArch64Arch --> AArch64Decoder
    AArch64Arch --> AArch64State
    AArch64Arch --> Instruction
    ArchName -.-> AArch64Arch
    AArch64Tests -.-> AArch64Arch
```

Sources: [lib/Arch/Sleigh/AArch64Arch.h:1-48](), [lib/Arch/Sleigh/AArch64Arch.cpp:1-113](), [include/remill/Arch/Name.h:100-124]()

## Registration and Identification

AArch64 is registered in Remill's architecture system through the `ArchName` enumeration with these identifiers:

```cpp
kArchAArch64LittleEndian        // Native AArch64 implementation
kArchAArch64LittleEndian_SLEIGH // Sleigh-based AArch64 implementation
```

The architecture system identifies AArch64 through string-based lookup or LLVM Triple identification:

| Identifier String | Mapped Architecture Enum |
|-------------------|--------------------------|
| "aarch64"         | kArchAArch64LittleEndian |
| "aarch64_sleigh"  | kArchAArch64LittleEndian_SLEIGH |

Sources: [lib/Arch/Name.cpp:23-35](), [lib/Arch/Name.cpp:37-87](), [lib/Arch/Name.cpp:89-116]()

## State Representation

The AArch64 architecture state is represented by the `AArch64State` structure, which contains all registers and flags needed to represent the execution state of an AArch64 processor.

```mermaid
classDiagram
    class ArchState {
        <<Base class>>
    }
    
    class AArch64State {
        +SIMD simd
        +GPR gpr
        +NZCV nzcv
        +FPCR fpcr
        +FPSR fpsr
        +SR sr
        +SleighFlagState sleigh_flags
    }
    
    class GPR {
        +Reg x0...x30
        +Reg sp
        +Reg pc
    }
    
    class SIMD {
        +vec128_t v[32]
    }
    
    class NZCV {
        +uint64_t n
        +uint64_t z
        +uint64_t c
        +uint64_t v
    }
    
    class SR {
        +Reg tpidr_el0
        +Reg tpidrro_el0
        +uint8_t n,z,c,v
        +uint8_t ixc,ofc,ufc,idc,ioc
    }
    
    ArchState <|-- AArch64State
    AArch64State *-- GPR
    AArch64State *-- SIMD
    AArch64State *-- NZCV
    AArch64State *-- SR
```

The AArch64 state encompasses:

1. **General-Purpose Registers (GPR)**: 
   - 31 general-purpose registers (X0-X30)
   - Stack pointer (SP)
   - Program counter (PC)

2. **Vector/SIMD Registers**:
   - 32 vector registers (V0-V31), each 128 bits wide

3. **Status and Control Registers**:
   - NZCV (condition flags) 
   - FPCR (floating-point control register)
   - FPSR (floating-point status register)
   - System registers (like thread pointer registers)

4. **Sleigh-specific Flags**:
   - Additional flags needed for the Sleigh decoder

The full register state structure is 1200 bytes in size, carefully aligned and packed to ensure consistent memory layout.

Sources: [include/remill/Arch/AArch64/Runtime/State.h:25-336]()

### General-Purpose Registers

The GPR structure contains all general-purpose registers in AArch64:

```cpp
struct GPR {
  Reg x0;   // First general-purpose register
  // ... (x1 through x29)
  Reg x30;  // Link register (LR)
  Reg sp;   // Stack pointer
  Reg pc;   // Program counter
}
```

Each register is represented by a `Reg` union that can be accessed as a 32-bit or 64-bit value:

```cpp
struct Reg {
  union {
    uint32_t dword;  // 32-bit view (W registers)
    uint64_t qword;  // 64-bit view (X registers)
  }
}
```

Sources: [include/remill/Arch/AArch64/Runtime/State.h:25-111]()

### Condition Flags

The condition flags (N, Z, C, V) are represented in multiple places:

1. In the `NZCV` union which maps to the NZCV register:
   ```cpp
   union NZCV {
     uint64_t flat;
     struct {
       uint64_t v : 1;  // Overflow
       uint64_t c : 1;  // Carry
       uint64_t z : 1;  // Zero
       uint64_t n : 1;  // Negative
     }
   }
   ```

2. In the `SR` structure which contains individual flag bytes:
   ```cpp
   struct SR {
     uint8_t n;  // Negative flag
     uint8_t z;  // Zero flag
     uint8_t c;  // Carry flag
     uint8_t v;  // Overflow flag
     // ...
   }
   ```

Sources: [include/remill/Arch/AArch64/Runtime/State.h:156-166](), [include/remill/Arch/AArch64/Runtime/State.h:242-271]()

### SIMD/Vector Registers

The AArch64 architecture includes 32 vector registers (V0-V31), represented in the SIMD structure:

```cpp
struct SIMD {
  vec128_t v[kNumVecRegisters];  // 32 vector registers
}
```

Each vector register is 128 bits (16 bytes) and can be accessed in various ways according to AArch64 specifications (as byte, halfword, word, doubleword, or quadword elements).

Sources: [include/remill/Arch/AArch64/Runtime/State.h:276-278]()

## Instruction Decoding

Remill provides two AArch64 instruction decoders:

1. **Native Decoder**: Part of the `AArch64ArchBase` class (not fully shown in the provided files)
2. **Sleigh-based Decoder**: Uses Ghidra's Sleigh disassembler for more comprehensive decoding

The Sleigh-based decoder is implemented through the `SleighAArch64Decoder` class, which provides AArch64-specific decoding using the Sleigh specification files.

```mermaid
flowchart LR
    subgraph "Instruction Decoding Flow"
        direction LR
        SleighDecoder["SleighDecoder<br>Generic Sleigh decoder"]
        AArch64Decoder["SleighAArch64Decoder<br>AArch64-specific decoder"]
        AArch64SpecFiles["AARCH64.sla,<br>AARCH64.pspec"]
        
        DecodeInstruction["DecodeInstruction()"]
        MachineCode["AArch64 Machine Code"]
        
        Instruction["Instruction<br>Decoded representation"]
    end
    
    SleighDecoder --> AArch64Decoder
    AArch64SpecFiles --> AArch64Decoder
    
    MachineCode --> DecodeInstruction
    DecodeInstruction --> AArch64Decoder
    AArch64Decoder --> Instruction
```

Key aspects of the AArch64 instruction decoder:

1. **Initialization**:
   - Loads AArch64-specific Sleigh specification files (`AARCH64.sla`, `AARCH64.pspec`)
   - Sets up context for AArch64 instruction decoding

2. **PC Handling**:
   - AArch64 instructions are fixed-width (4 bytes)
   - `LiftPcFromCurrPc` adds 4 to the current PC to get the next PC

3. **Decoding Process**:
   - Takes machine code bytes and address as input
   - Uses Sleigh to decode into Remill's `Instruction` representation
   - Sets architecture-specific fields in the `Instruction` object

Sources: [lib/Arch/Sleigh/AArch64Arch.cpp:25-73](), [lib/Arch/Sleigh/AArch64Arch.h:7-20]()

## Register Management

The register table for AArch64 is populated in `AArch64Arch::PopulateRegisterTable()`, which:

1. Calls the base class implementation (`AArch64ArchBase::PopulateRegisterTable()`)
2. Adds Sleigh-specific registers used in the decoding process

These Sleigh-specific registers include temporary flags and condition code representations used by the Sleigh specification:

```cpp
REG(NG, sleigh_flags.NG, u8);      // Negative flag
REG(ZR, sleigh_flags.ZR, u8);      // Zero flag
REG(CY, sleigh_flags.CY, u8);      // Carry flag
REG(OV, sleigh_flags.OV, u8);      // Overflow flag
REG(SHIFT_CARRY, sleigh_flags.shift_carry, u8);
// ... and temporary versions of these flags
```

Sources: [lib/Arch/Sleigh/AArch64Arch.cpp:79-103]()

## Testing Infrastructure

The AArch64 implementation is extensively tested through a comprehensive test suite in `tests/AArch64/`. The testing framework uses a combination of macros and assembly code to validate that the lifted code produces the same results as native execution.

```mermaid
flowchart TD
    subgraph "AArch64 Test Framework"
        TestTable["__aarch64_test_table<br>Test registration"]
        TestMacros["TEST_BEGIN/TEST_END<br>Test definition macros"]
        TestInputs["TEST_INPUTS<br>Test input data"]
        
        TestPrep["Test preparation<br>Set up registers"]
        TestExec["Native execution"]
        StateCapture["State capture<br>Save register state"]
        
        LiftedExec["Lifted code execution"]
        Comparison["State comparison<br>Native vs. Lifted"]
    end
    
    TestTable --> TestMacros
    TestMacros --> TestInputs
    TestMacros --> TestPrep
    TestPrep --> TestExec
    TestExec --> StateCapture
    StateCapture --> LiftedExec
    LiftedExec --> Comparison
```

Key components of the AArch64 test framework:

1. **Test Registration**:
   - Tests are registered in a special section (`__aarch64_test_table`)
   - Each test includes metadata about the instruction being tested

2. **Test Macros**:
   - `TEST_BEGIN` and `TEST_END` define test cases
   - `TEST_INPUTS` specifies input data for the test

3. **Test Organization**:
   - Tests are organized by instruction category (BINARY, LOGICAL, DATAXFER, etc.)
   - Each category has multiple test files for different instruction types

4. **Test Execution**:
   - Tests run the instruction natively, save the state
   - Then the lifted code is executed
   - Results are compared to verify correctness

Example test structure for an AArch64 instruction (FMADD):

```assembly
TEST_BEGIN(FMADD_S_FLOATDP3, fmadd_s_pos_floatdp3, 2)
TEST_INPUTS(
    0x00000000, 0x00000000,
    0x00000000, 0x00000001,
    // ... more test inputs
)
    fmov s0, ARG1_32
    fmov s1, ARG2_32
    fmov s2, #0x22
    fmadd s3, s0, s1, s2
TEST_END
```

Sources: [tests/AArch64/Tests.S:1-431](), [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:1-97]()

## Integration with Remill

The AArch64 architecture integrates with Remill through the architecture abstraction layer. The key integration points are:

1. **Architecture Factory**:
   - `Arch::GetAArch64Sleigh()` creates an AArch64Arch instance
   - Allows runtime selection of the AArch64 architecture

2. **Instruction Lifting**:
   - `DefaultLifter()` provides AArch64-specific instruction lifting
   - Uses the same `InstructionLifter` as other architectures but with AArch64-specific context

3. **Context Creation**:
   - `CreateInitialContext()` creates an empty decoding context for AArch64
   - Context can be modified for specific decoding scenarios

4. **P-code Processing**:
   - When using the Sleigh decoder, P-code operations are processed into a control flow graph (CFG)
   - This CFG is then translated into LLVM IR

Sources: [lib/Arch/Sleigh/AArch64Arch.cpp:107-110](), [lib/BC/PcodeCFG.cpp:1-187]()

## Supported Instruction Categories

The AArch64 implementation supports a comprehensive set of instruction categories, as evidenced by the test organization:

| Category | Description | Examples |
|----------|-------------|----------|
| BINARY | Arithmetic operations | ADD, SUB, MUL, DIV, FADD |
| LOGICAL | Logical operations | AND, OR, EOR, BIC |
| BITBYTE | Bit manipulation | CLZ, RBIT, REV, SBFM |
| BRANCH | Control flow | B, CBZ, CBNZ, TBZ |
| CONVERT | Type conversion | FCVTZ, SCVTF, UCVTF |
| DATAXFER | Data movement | LDR, STR, MOV, LD1, ST1 |
| SIMD | Vector operations | ADD, SUB, FMOV, DUP |
| SYSTEM | System registers | MRS, MSR (FPSR, FPCR) |
| COND | Conditional execution | CSEL, CSINC, CCMP |

Sources: [tests/AArch64/Tests.S:258-424]()

---

# Page: AArch32 Architecture

# AArch32 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/options.cmake](cmake/options.cmake)
- [include/remill/Arch/AArch32/Runtime/State.h](include/remill/Arch/AArch32/Runtime/State.h)
- [include/remill/BC/ABI.h](include/remill/BC/ABI.h)
- [lib/Arch/AArch32/CMakeLists.txt](lib/Arch/AArch32/CMakeLists.txt)
- [lib/BC/ABI.cpp](lib/BC/ABI.cpp)

</details>



## Purpose and Scope

This document details the AArch32 (32-bit ARM) architecture implementation in Remill. AArch32 refers to the 32-bit execution state of ARM processors, including both ARM and Thumb instruction sets. This page covers the register organization, state structure, and architecture-specific features including NEON SIMD extensions and Thumb mode support.

For instruction semantic implementations specific to AArch32, see [AArch32 Instruction Semantics](#4.3). For details on the 64-bit ARM architecture, see [AArch64 Architecture](#2.2). For general state structure concepts across all architectures, see [State Structures](#6.2).

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:1-177]()

## Architecture Overview

AArch32 in Remill supports the 32-bit ARM execution state with the following key characteristics:

| Feature | Description |
|---------|-------------|
| Register Width | 32-bit general purpose registers |
| Register Count | 16 GPRs (r0-r15) |
| SIMD Support | NEON with 16 128-bit registers (q0-q15) |
| Instruction Sets | ARM (32-bit) and Thumb (16-bit/32-bit) |
| Floating Point | VFPv3/VFPv4 with FPSCR control register |
| Status Flags | NZCV condition flags, cumulative FP flags |
| Decoder | Sleigh-based decoder for comprehensive support |

The AArch32 implementation uses Ghidra's Sleigh processor specification to handle both ARM and Thumb instruction decoding through the Sleigh integration layer.

```mermaid
graph TB
    subgraph "AArch32 Architecture"
        ARCH_IMPL["AArch32Arch Implementation"]
        STATE_DEF["AArch32State Structure"]
        SEMANTICS["AArch32 Semantics"]
    end
    
    subgraph "Sleigh Integration"
        SLEIGH_SPEC["ARM Sleigh Specification"]
        THUMB_SPEC["Thumb Sleigh Specification"]
        SLEIGH_DECODER["Sleigh Decoder"]
        PCODE["P-code Generation"]
    end
    
    subgraph "Remill Core"
        ARCH_BASE["remill::Arch Base Class"]
        SLEIGH_ARCH["SleighArch Implementation"]
        SLEIGH_LIFTER["SleighLifter"]
    end
    
    ARCH_BASE --> SLEIGH_ARCH
    SLEIGH_ARCH --> ARCH_IMPL
    
    ARCH_IMPL --> SLEIGH_DECODER
    ARCH_IMPL --> STATE_DEF
    ARCH_IMPL --> SEMANTICS
    
    SLEIGH_SPEC --> SLEIGH_DECODER
    THUMB_SPEC --> SLEIGH_DECODER
    SLEIGH_DECODER --> PCODE
    PCODE --> SLEIGH_LIFTER
    
    STATE_DEF --> SEMANTICS
```

**Diagram: AArch32 Architecture Integration**

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:162-174](), [cmake/options.cmake:31]()

## Register Organization

### General Purpose Registers

The AArch32 architecture provides 16 general purpose registers (r0-r15), each 32 bits wide. The `GPR` structure defines the register bank with special padding to maintain proper alignment and prevent LLVM optimizations from combining registers.

```mermaid
graph LR
    subgraph "GPR Structure"
        R0["r0 (Reg)"]
        R1["r1 (Reg)"]
        R2["r2 (Reg)"]
        R3["r3 (Reg)"]
        R4["r4 (Reg)"]
        R5["r5 (Reg)"]
        R6["r6 (Reg)"]
        R7["r7 (Reg)"]
        R8["r8 (Reg)"]
        R9["r9 (Reg)"]
        R10["r10 (Reg)"]
        R11["r11 (Reg)"]
        R12["r12 (Reg)"]
        R13["r13 - SP (Reg)"]
        R14["r14 - LR (Reg)"]
        R15["r15 - PC (Reg)"]
    end
    
    subgraph "Special Purpose"
        SP["Stack Pointer"]
        LR["Link Register"]
        PC["Program Counter"]
    end
    
    R13 -.-> SP
    R14 -.-> LR
    R15 -.-> PC
```

**Diagram: General Purpose Register Layout**

Each register is represented by a `Reg` structure containing a single 32-bit value. The `GPR` structure includes volatile padding fields (`_0`, `_1`, etc.) between registers to prevent LLVM from optimizing accesses into larger integer types.

| Register | Alternative Name | Purpose |
|----------|-----------------|---------|
| r0-r12 | - | General purpose |
| r13 | SP | Stack pointer |
| r14 | LR | Link register (return address) |
| r15 | PC | Program counter |

The `Reg` structure is defined as:

```cpp
struct Reg final {
  alignas(4) uint32_t dword;
} __attribute__((packed));
```

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:26-28](), [include/remill/Arch/AArch32/Runtime/State.h:54-97]()

### NEON Register Bank

AArch32 provides NEON SIMD extensions with 16 128-bit registers (q0-q15). Each `NeonReg` can be accessed as a 128-bit quadword, two 64-bit doublewords, or four 32-bit words through a union.

```mermaid
graph TB
    subgraph "NeonReg Union Layout"
        QWORD["qword (uint128_t)<br/>128 bits"]
        
        subgraph "dwords View"
            LOW_DWORD["low_dword (uint64_t)<br/>bits 0-63"]
            HIGH_DWORD["high_dword (uint64_t)<br/>bits 64-127"]
        end
        
        subgraph "words View"
            LL_WORD["ll_word (uint32_t)<br/>bits 0-31"]
            LH_WORD["lh_word (uint32_t)<br/>bits 32-63"]
            HL_WORD["hl_word (uint32_t)<br/>bits 64-95"]
            HH_WORD["hh_word (uint32_t)<br/>bits 96-127"]
        end
    end
    
    QWORD -.->|"same memory"| LOW_DWORD
    QWORD -.->|"same memory"| HIGH_DWORD
    QWORD -.->|"same memory"| LL_WORD
    QWORD -.->|"same memory"| LH_WORD
    QWORD -.->|"same memory"| HL_WORD
    QWORD -.->|"same memory"| HH_WORD
```

**Diagram: NeonReg Union Structure**

The `NeonBank` structure contains all 16 NEON registers:

| Register Range | Description |
|---------------|-------------|
| q0-q15 | 128-bit NEON/SIMD registers |
| d0-d31 | 64-bit views (d0=q0.low, d1=q0.high, etc.) |
| s0-s31 | 32-bit views (single precision floats) |

The alignment and packing are strictly enforced:

```cpp
struct alignas(16) NeonBank {
  NeonReg q0;
  NeonReg q1;
  // ... q2-q14 ...
  NeonReg q15;
} __attribute__((packed));

static_assert(sizeof(uint128_t) * 16 == sizeof(NeonBank),
              "Invalid packing of NeonBank");
```

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:31-48](), [include/remill/Arch/AArch32/Runtime/State.h:139-159]()

### System and Status Registers

The `SR` structure contains system registers and condition flags:

```mermaid
graph TB
    subgraph "SR - System Registers"
        subgraph "Condition Flags"
            N["n - Negative Flag"]
            Z["z - Zero Flag"]
            C["c - Carry Flag"]
            V["v - Overflow Flag"]
        end
        
        subgraph "Cumulative FP Flags"
            IXC["ixc - Inexact"]
            OFC["ofc - Overflow"]
            UFC["ufc - Underflow"]
            IDC["idc - Input Denormal"]
            IOC["ioc - Invalid Operation"]
        end
        
        subgraph "Other Flags"
            Q["q - Sticky Overflow Bit"]
            T["t - Thumb Mode Bit"]
        end
    end
```

**Diagram: System Register Organization**

| Field | Type | Purpose |
|-------|------|---------|
| n | uint8_t | Negative condition flag (bit 31 of result) |
| z | uint8_t | Zero condition flag (result is zero) |
| c | uint8_t | Carry condition flag (carry/borrow) |
| v | uint8_t | Overflow condition flag (signed overflow) |
| ixc | uint8_t | Inexact cumulative flag (FP) |
| ofc | uint8_t | Overflow cumulative flag (FP) |
| ufc | uint8_t | Underflow cumulative flag (FP) |
| idc | uint8_t | Input denormal cumulative flag (FP) |
| ioc | uint8_t | Invalid operation cumulative flag (FP) |
| q | uint8_t | Sticky overflow bit (SIMD saturation) |
| t | uint8_t | Thumb mode indicator (0=ARM, 1=Thumb) |

The T bit is particularly important as it indicates the current instruction set mode:
- `t = 0`: ARM mode (32-bit instructions)
- `t = 1`: Thumb mode (16-bit or 32-bit instructions)

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:100-127]()

### Floating Point Status and Control Register

The `FPSCR` structure maintains compatibility with Ghidra's Sleigh semantics, which uses a 32-bit representation of the Floating Point Status and Control Register:

```cpp
struct FPSCR {
  uint32_t value;
  uint8_t _padding[12];
} __attribute__((packed));

static_assert(16 == sizeof(FPSCR), "Invalid packing of FPSCR");
```

The FPSCR contains floating-point control and status information including rounding modes, exception flags, and denormal handling. It is synchronized with the cumulative flags in the `SR` structure (NG, ZR, CY, OV).

**Note**: NEON instructions are not currently supported in the manual AArch32 semantics, so this register remains untouched by those implementations. Sleigh-based semantics handle NEON operations.

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:130-136]()

## State Structure

The complete AArch32 machine state is defined in the `AArch32State` structure, which inherits from the common `ArchState` base class.

```mermaid
graph TB
    subgraph "AArch32State Structure Layout"
        ARCH_STATE["ArchState (base)<br/>hyper_call, etc."]
        GPR_FIELD["gpr (GPR)<br/>528 bytes<br/>r0-r15 + padding"]
        NEON_FIELD["neon (NeonBank)<br/>256 bytes<br/>q0-q15"]
        FPSCR_FIELD["fpscr (FPSCR)<br/>16 bytes<br/>FP control/status"]
        SR_FIELD["sr (SR)<br/>28 bytes<br/>flags + control bits"]
        PADDING["_0 (uint64_t)<br/>8 bytes padding"]
    end
    
    ARCH_STATE --> GPR_FIELD
    GPR_FIELD --> NEON_FIELD
    NEON_FIELD --> FPSCR_FIELD
    FPSCR_FIELD --> SR_FIELD
    SR_FIELD --> PADDING
```

**Diagram: AArch32State Memory Layout**

The structure is defined as:

```cpp
struct alignas(16) AArch32State : public ArchState {
  GPR gpr;        // 528 bytes
  NeonBank neon;  // 256 bytes
  FPSCR fpscr;    // 16 bytes
  SR sr;          // 28 bytes (including padding)
  uint64_t _0;    // 8 bytes padding
} __attribute__((packed));

struct State : public AArch32State {};
```

### Memory Layout Considerations

| Component | Size | Alignment | Notes |
|-----------|------|-----------|-------|
| ArchState | Variable | 16 | Base class with common fields |
| GPR | 528 bytes | 8 | Padded to prevent register combining |
| NeonBank | 256 bytes | 16 | 16 × 16-byte NEON registers |
| FPSCR | 16 bytes | - | Padded to 16 bytes |
| SR | 28 bytes | 8 | Status and control flags |
| Total padding | ~336 bytes | - | Between GPR fields |

The extensive padding in the `GPR` structure (volatile `uint32_t` fields between each register) serves a critical purpose: it prevents LLVM from optimizing register accesses by combining adjacent registers into larger integer types, which would violate the semantic model.

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:162-174]()

## Instruction Set Modes

AArch32 supports two instruction set modes, distinguished by the T bit in the `SR` structure:

```mermaid
stateDiagram-v2
    [*] --> ARM_Mode
    ARM_Mode --> Thumb_Mode: BX/BLX to odd addr<br/>or Exception entry
    Thumb_Mode --> ARM_Mode: BX/BLX to even addr<br/>or Exception entry
    
    state ARM_Mode {
        [*] --> ARM_32bit
        ARM_32bit: 32-bit ARM instructions
        ARM_32bit: T bit = 0
        ARM_32bit: 4-byte alignment
    }
    
    state Thumb_Mode {
        [*] --> Thumb_16_32bit
        Thumb_16_32bit: 16-bit or 32-bit Thumb instructions
        Thumb_16_32bit: T bit = 1
        Thumb_16_32bit: 2-byte alignment
    }
```

**Diagram: Instruction Set Mode Transitions**

### ARM Mode (T=0)

In ARM mode, all instructions are 32 bits wide and must be 4-byte aligned. This is the traditional ARM instruction set with:
- Fixed 32-bit instruction encoding
- Program counter must be 4-byte aligned (bits [1:0] = 00)
- Full conditional execution on most instructions

### Thumb Mode (T=1)

In Thumb mode, instructions can be either 16 bits or 32 bits (Thumb-2):
- 16-bit instructions for common operations (improved code density)
- 32-bit instructions for complex operations
- Program counter must be 2-byte aligned (bit [0] = 0)
- Limited conditional execution (mostly using IT blocks)

The T bit is set/cleared by:
- Branch exchange instructions (BX, BLX) based on target address LSB
- Exception entry/return
- Direct writes to CPSR (in privileged modes)

### Sleigh Decoder Support

Remill uses Ghidra's Sleigh specifications to decode both ARM and Thumb instructions. The build system includes specific testing support:

```cmake
REMILL_ENABLE_TESTING_SLEIGH_THUMB "Build cross platform sleigh tests thumb"
```

This enables comprehensive testing of Thumb instruction lifting through the Sleigh integration layer, which translates ARM/Thumb instructions to P-code intermediate representation before lifting to LLVM IR.

**Sources**: [include/remill/Arch/AArch32/Runtime/State.h:124](), [cmake/options.cmake:31]()

## Integration with Remill

### Basic Block Function Signature

Like all Remill architectures, AArch32 lifted code follows the standard basic block function signature:

```cpp
Memory *__remill_basic_block(State *state, addr_t pc, Memory *memory)
```

The parameters map to:

| Parameter | Type | Description |
|-----------|------|-------------|
| state | `State*` | Pointer to `AArch32State` structure |
| pc | `addr_t` (uint32_t) | Program counter value |
| memory | `Memory*` | Abstract memory pointer (threaded through) |

**Sources**: [include/remill/BC/ABI.h:27-32]()

### State Access Pattern

Semantic functions access the state structure through the `state` parameter. For example, accessing register r0:

```cpp
// Read r0
uint32_t value = state->gpr.r0.dword;

// Write r1
state->gpr.r1.dword = result;

// Check zero flag
if (state->sr.z) { /* ... */ }

// Update carry flag
state->sr.c = carry_out;
```

### Memory Access

All memory operations use the intrinsic functions defined in [Intrinsics and Memory Access](#6.1), threading the memory pointer:

```cpp
// 32-bit load
auto value = __remill_read_memory_32(memory, address);

// 32-bit store  
memory = __remill_write_memory_32(memory, address, value);

// 128-bit NEON load
auto vec = __remill_read_memory_128(memory, address);
```

### Build Configuration

The AArch32 runtime is built through CMake configuration:

```cmake
# lib/Arch/AArch32/CMakeLists.txt
add_subdirectory(Runtime)
```

This compiles the AArch32 state definitions and semantics into LLVM bitcode, which is then linked into the architecture-specific runtime module that gets loaded by Remill's architecture factory.

**Sources**: [lib/Arch/AArch32/CMakeLists.txt:15](), [lib/BC/ABI.cpp:21-26]()

---

**Document Sources Summary**:
- [include/remill/Arch/AArch32/Runtime/State.h:1-177]()
- [lib/Arch/AArch32/CMakeLists.txt:1-16]()
- [cmake/options.cmake:31]()
- [include/remill/BC/ABI.h:27-44]()
- [lib/BC/ABI.cpp:21-34]()

---

# Page: Sleigh-Based Architectures

# Sleigh-Based Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/remill/Arch/PPC/Runtime/State.h](include/remill/Arch/PPC/Runtime/State.h)
- [lib/Arch/Sleigh/PPCArch.cpp](lib/Arch/Sleigh/PPCArch.cpp)
- [lib/BC/SleighLifter.cpp](lib/BC/SleighLifter.cpp)
- [scripts/replace_pc_relative_disactions/replace_pc_relative_disactions/main.py](scripts/replace_pc_relative_disactions/replace_pc_relative_disactions/main.py)
- [tests/PPC/TestLifting.cpp](tests/PPC/TestLifting.cpp)

</details>



## Purpose and Scope

This document explains how Remill supports additional CPU architectures beyond the native decoders for x86, AArch64, and AArch32 by leveraging Ghidra's Sleigh processor specification language. Sleigh-based architectures use P-code (Ghidra's intermediate representation) as an additional translation layer before generating LLVM IR.

For information about native architecture implementations, see [X86 Architecture](#2.1), [AArch64 Architecture](#2.2), and [AArch32 Architecture](#2.3). For details on the instruction lifting system that applies to all architectures, see [Instruction Lifting System](#3).

## Overview

Sleigh is a domain-specific language developed by the NSA for Ghidra that describes processor instruction sets. Rather than implementing custom decoders and semantics for every architecture, Remill can leverage existing Sleigh specifications (`.sla` and `.pspec` files) to support architectures like PowerPC, SPARC, and others.

The integration works by:
1. Using Sleigh to decode instructions into P-code operations
2. Translating P-code operations into LLVM IR through `SleighLifter`
3. Maintaining architecture-specific state structures compatible with the Sleigh specification

**Sources:** [lib/BC/SleighLifter.cpp:1-51](), [lib/Arch/Sleigh/PPCArch.cpp:1-23]()

## System Architecture

```mermaid
graph TB
    subgraph "Input"
        BYTES["Machine Code Bytes"]
        CONTEXT["DecodingContext<br/>(e.g., VLE mode)"]
    end
    
    subgraph "Sleigh Decoding Layer"
        SLAFILE[".sla File<br/>(Compiled Sleigh Spec)"]
        PSPECFILE[".pspec File<br/>(Processor Spec)"]
        SLEIGHDEC["SleighDecoder<br/>(e.g., SleighPPCDecoder)"]
        SLEIGHCTX["SingleInstructionSleighContext"]
        PCODE["P-code Operations<br/>(VarnodeData, OpCode)"]
    end
    
    subgraph "Lifting Layer"
        SLEIGHLIFTER["SleighLifter"]
        PCODEEMIT["PcodeToLLVMEmitIntoBlock"]
        LLVMIR["LLVM IR Instructions"]
    end
    
    subgraph "Architecture Backend"
        ARCHBASE["SleighArch<br/>(e.g., SleighPPCArch)"]
        STATEDEF["State Structure<br/>(e.g., PPCState)"]
        REGTABLE["Register Table"]
    end
    
    BYTES --> SLEIGHDEC
    CONTEXT --> SLEIGHDEC
    SLAFILE --> SLEIGHDEC
    PSPECFILE --> SLEIGHDEC
    SLEIGHDEC --> SLEIGHCTX
    SLEIGHCTX --> PCODE
    
    PCODE --> SLEIGHLIFTER
    SLEIGHLIFTER --> PCODEEMIT
    PCODEEMIT --> LLVMIR
    
    ARCHBASE --> SLEIGHDEC
    ARCHBASE --> STATEDEF
    ARCHBASE --> REGTABLE
    STATEDEF -.-> PCODEEMIT
    REGTABLE -.-> PCODEEMIT
```

**Sources:** [lib/BC/SleighLifter.cpp:132-623](), [lib/Arch/Sleigh/PPCArch.cpp:29-65]()

## Key Components

### SleighDecoder

The `SleighDecoder` class wraps Ghidra's Sleigh engine to decode instructions. Each supported architecture provides a concrete decoder implementation.

**PowerPC Example:**
```cpp
SleighPPCDecoder::SleighPPCDecoder(const remill::Arch &arch)
    : SleighDecoder(
          arch, "ppc_32_e200_be.sla", "ppc_32.pspec",
          sleigh::ContextRegMappings({{"vle", kPPCVLERegName}}, {{"vle", 1}}),
          {})
```

The decoder:
- Loads `.sla` (compiled Sleigh specification) and `.pspec` (processor specification) files
- Maintains context register mappings for architectural modes
- Provides methods to initialize Sleigh context for each instruction
- Handles PC-relative addressing through custom `LiftPcFromCurrPc` implementations

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:29-53]()

### SleighArch

The architecture class inherits from `ArchBase` and coordinates all architecture-specific behavior:

| Method | Purpose |
|--------|---------|
| `CreateInitialContext()` | Creates default decoding context with initial register values |
| `DecodeInstruction()` | Delegates to `SleighDecoder` to decode instruction bytes |
| `PopulateRegisterTable()` | Maps register names to offsets in the state structure |
| `DefaultLifter()` | Returns the operand lifter for this architecture |
| `MinInstructionSize()` / `MaxInstructionSize()` | Provides instruction size bounds |

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:55-100]()

### SleighLifter and P-code Translation

The `SleighLifter` class contains `PcodeToLLVMEmitIntoBlock`, which translates P-code operations to LLVM IR. This is the core of the Sleigh integration.

```mermaid
graph LR
    subgraph "P-code Operations"
        PCODEOP["OpCode<br/>(CPUI_INT_ADD, etc.)"]
        INVNODE["Input VarnodeData"]
        OUTVNODE["Output VarnodeData"]
    end
    
    subgraph "Translation Process"
        LIFTPARAM["LiftParamPtr()"]
        PARAMETER["Parameter Objects<br/>(RegisterValue, Memory, ConstantValue)"]
        LIFTVALUE["LiftInParam()"]
        LLVMVAL["llvm::Value*"]
        OPERATION["LLVM IRBuilder<br/>(CreateAdd, CreateLoad, etc.)"]
        STORERESULT["StoreIntoParam()"]
    end
    
    subgraph "Address Spaces"
        REGISTER["register space<br/>(mapped to State)"]
        RAM["ram space<br/>(memory intrinsics)"]
        CONST["const space<br/>(constants)"]
        UNIQUE["unique space<br/>(temporaries)"]
    end
    
    INVNODE --> LIFTPARAM
    LIFTPARAM --> PARAMETER
    PARAMETER --> LIFTVALUE
    LIFTVALUE --> LLVMVAL
    PCODEOP --> OPERATION
    LLVMVAL --> OPERATION
    OPERATION --> STORERESULT
    OUTVNODE --> STORERESULT
    
    REGISTER -.-> PARAMETER
    RAM -.-> PARAMETER
    CONST -.-> PARAMETER
    UNIQUE -.-> PARAMETER
```

**Sources:** [lib/BC/SleighLifter.cpp:588-623]()

## P-code to LLVM Translation Details

### VarnodeData and Address Spaces

P-code operations work with `VarnodeData` objects that represent values in different address spaces:

| Address Space | Meaning | Translation |
|---------------|---------|-------------|
| `register` | Architectural register | Maps to offset in `State` structure |
| `ram` | Memory location | Uses `__remill_read_memory_*` / `__remill_write_memory_*` intrinsics |
| `const` | Constant value | Becomes `llvm::ConstantInt` |
| `unique` | Temporary variable | Allocated as local `alloca` in entry block |

**Sources:** [lib/BC/SleighLifter.cpp:588-623]()

### Parameter Abstraction

The lifter uses a polymorphic `Parameter` class hierarchy to handle different value sources:

```mermaid
classDiagram
    class Parameter {
        <<abstract>>
        +LiftAsInParam(IRBuilder, Type) Value*
        +StoreIntoParam(IRBuilder, Value) LiftStatus
    }
    
    class RegisterValue {
        -register_pointer: Value*
        +LiftAsInParam() loads from register
        +StoreIntoParam() stores to register
    }
    
    class Memory {
        -memory_ref_ptr: Value*
        -index: Value*
        -intrinsics: IntrinsicTable*
        +LiftAsInParam() calls LoadFromMemory
        +StoreIntoParam() calls StoreToMemory
    }
    
    class ConstantValue {
        -cst: Value*
        +LiftAsInParam() returns constant
        +StoreIntoParam() error - cannot store to constant
    }
    
    Parameter <|-- RegisterValue
    Parameter <|-- Memory
    Parameter <|-- ConstantValue
```

**Sources:** [lib/BC/SleighLifter.cpp:134-351]()

### OpCode Translation

The lifter implements translation for P-code operations through specialized methods:

**Integer Operations:**
```cpp
static std::map<OpCode, BinaryOperator> INTEGER_BINARY_OPS;
// Maps CPUI_INT_ADD -> IRBuilder::CreateAdd
// Maps CPUI_INT_SUB -> IRBuilder::CreateSub
// Maps CPUI_INT_MULT -> IRBuilder::CreateMul
// etc.
```

**Floating-Point Operations:**
- `CPUI_FLOAT_ADD` → `IRBuilder::CreateFAdd`
- `CPUI_FLOAT_NEG` → `IRBuilder::CreateFNeg`
- `CPUI_FLOAT_SQRT` → `llvm::Intrinsic::sqrt`
- `CPUI_FLOAT_CEIL` → `llvm::Intrinsic::ceil`
- `CPUI_FLOAT_INT2FLOAT` → `IRBuilder::CreateSIToFP`

**Control Flow Operations:**
- `CPUI_BRANCH` / `CPUI_CALL` → Updates next PC, creates branch
- `CPUI_CBRANCH` → Creates conditional branch with `CreateCondBr`
- `CPUI_RETURN` / `CPUI_BRANCHIND` → Indirect control flow through PC update

**Sources:** [lib/BC/SleighLifter.cpp:710-919](), [lib/BC/SleighLifter.cpp:920-1045]()

## Control Flow Structuring

P-code can contain internal branches within a single instruction's semantic definition. Remill structures these using basic blocks:

```mermaid
graph TB
    subgraph "Single Instruction P-code"
        ENTRY["Entry Block"]
        BLOCK1["Internal Block 1"]
        BLOCK2["Internal Block 2"]
        EXIT["Exit Block"]
    end
    
    ENTRY -->|"Conditional"| BLOCK1
    ENTRY -->|"Conditional"| BLOCK2
    BLOCK1 --> EXIT
    BLOCK2 --> EXIT
    EXIT -->|"Next Instruction"| NEXTINSN["Next Instruction"]
```

The `start_index_to_block` map tracks which P-code operation indices start new basic blocks. The `GetOrCreateBlock()` method creates blocks on demand as branching P-code operations are encountered.

**Sources:** [lib/BC/SleighLifter.cpp:460-493](), [lib/BC/SleighLifter.cpp:927-981]()

## Context Registers and Decoding Modes

Sleigh uses context registers to handle architectural modes (e.g., Thumb vs ARM, VLE vs standard PowerPC). These are not architectural registers but rather decoder state.

### Context Register Handling

```mermaid
sequenceDiagram
    participant Client
    participant Arch as SleighPPCArch
    participant Decoder as SleighPPCDecoder
    participant Sleigh as Sleigh Engine
    participant Lifter as PcodeToLLVMEmitIntoBlock
    
    Client->>Arch: CreateInitialContext()
    Arch-->>Client: DecodingContext(VLEReg=0)
    
    Client->>Client: context.UpdateContextReg("VLEReg", 1)
    Client->>Arch: DecodeInstruction(bytes, context)
    
    Arch->>Decoder: DecodeInstruction()
    Decoder->>Decoder: InitializeSleighContext()
    Note over Decoder: Maps VLEReg to Sleigh "vle" register
    Decoder->>Sleigh: Decode with context
    Sleigh-->>Decoder: P-code operations
    
    Decoder->>Lifter: Lift P-code
    Note over Lifter: Context registers available<br/>via DecodingContextConstants
    Lifter-->>Client: LLVM IR
```

The `DecodingContextConstants` class maintains context register values during lifting:

1. **Initialization:** Context registers are allocated in the entry block
2. **Value Loading:** If a context value is specified, it's stored into the allocated register
3. **Lifting:** P-code references to context registers read from these allocations

**Sources:** [lib/BC/SleighLifter.cpp:178-238](), [lib/Arch/Sleigh/PPCArch.cpp:44-53]()

## PowerPC Implementation Example

The PowerPC architecture demonstrates a complete Sleigh-based implementation.

### State Structure

The `PPCState` structure defines the architectural state:

```cpp
struct PPCState : public ArchState {
    GPR gpr;          // 32 general-purpose registers (R0-R31)
    FPR fpr;          // 32 floating-point registers (F0-F31)
    IAR iar;          // Instruction-accessible registers (CR, CTR, LR, XER)
    // ... other register groups
    Reg pc;           // Program counter (Sleigh synthetic register)
    XERFlags xer_flags;  // XER flag bits (SO, OV, CA)
    CRFlags cr_flags;    // Condition register fields (CR0-CR7)
}
```

Each register group uses padding (`volatile uint64_t`) to prevent LLVM from optimizing away the structure and accessing registers as offsets into a single large integer.

**Sources:** [include/remill/Arch/PPC/Runtime/State.h:337-390]()

### Register Table Population

The `PopulateRegisterTable()` method maps Sleigh register names to state structure offsets:

```cpp
REG(state, R0, gpr.r0.qword, u64);
REG(state, R1, gpr.r1.qword, u64);
// ...
SUB_REG(state, _R0, gpr.r0.lo_bits, u32, R0);  // 32-bit sub-register
// ...
REG(state, CR0, cr_flags.cr0, u8);  // Condition register field
```

This enables the lifter to resolve register names like `"R3"` or `"CR0"` to specific memory locations in the state.

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:112-274]()

### VLE Mode Support

PowerPC's Variable Length Encoding (VLE) mode uses shorter instructions. The decoder handles this through context:

```cpp
void SleighPPCDecoder::InitializeSleighContext(
    uint64_t addr, SingleInstructionSleighContext &ctxt,
    const ContextValues &context_values) const {
  sleigh::SetContextRegisterValueInSleigh(
      addr, kPPCVLERegName, "vle", 0, ctxt, context_values);
}
```

If the client sets `context.UpdateContextReg("VLEReg", 1)`, the decoder uses VLE-specific instruction patterns.

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:44-53](), [tests/PPC/TestLifting.cpp:246-260]()

## Special Handling for PC-Relative Addressing

Sleigh specifications often use `inst_start` and `inst_next` to represent the current and next instruction addresses. However, these are disassembly-time constructs that must be converted to runtime values.

The `replace_pc_relative_disactions` script patches Sleigh specification files to:

1. Replace `inst_start` with `(INST_NEXT_PTR - remill_insn_size)`
2. Replace `inst_next` with `INST_NEXT_PTR`
3. Add invisible operands to pass instruction size to the semantic code
4. Use `claim_eq` pseudo-operations to bind computed addresses to P-code constants

This allows P-code that references PC-relative addresses to be correctly lifted to LLVM IR that computes addresses at runtime.

**Sources:** [scripts/replace_pc_relative_disactions/replace_pc_relative_disactions/main.py:49-99]()

## Decoding and Lifting Flow

```mermaid
sequenceDiagram
    participant Client
    participant Arch as SleighPPCArch
    participant Decoder as SleighPPCDecoder
    participant Sleigh as Sleigh Engine
    participant Lifter as SleighLifter
    participant Emitter as PcodeToLLVMEmitIntoBlock
    
    Client->>Arch: DecodeInstruction(addr, bytes, context)
    Arch->>Decoder: DecodeInstruction()
    
    Decoder->>Sleigh: Initialize context (VLE, etc.)
    Decoder->>Sleigh: oneInstruction(bytes, addr)
    Sleigh-->>Decoder: P-code operations (OpCode + VarnodeData[])
    
    Decoder->>Decoder: Build control flow graph
    Note over Decoder: Analyze branches within P-code
    Decoder-->>Arch: Instruction with flows
    Arch-->>Client: Instruction
    
    Client->>Lifter: LiftIntoBlock(instruction, block, state)
    Lifter->>Emitter: Create PcodeToLLVMEmitIntoBlock
    
    loop For each P-code operation
        Emitter->>Emitter: LiftParamPtr(input varnodes)
        Note over Emitter: Creates Parameter objects<br/>for registers, memory, constants
        Emitter->>Emitter: Translate OpCode to LLVM
        Note over Emitter: Uses IRBuilder to create<br/>arithmetic, memory, control flow
        Emitter->>Emitter: StoreIntoParam(output varnode)
    end
    
    Emitter-->>Lifter: LiftStatus
    Lifter-->>Client: LiftStatus
```

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:80-84](), [lib/BC/SleighLifter.cpp:132-513]()

## Memory Operations

Memory accesses in P-code are translated to Remill's memory intrinsics:

```cpp
// Reading from memory (ram space)
auto mem = bldr.CreateLoad(memory_ptr_type, memory_ref_ptr);
auto value = LoadFromMemory(*intrinsics, bldr.GetInsertBlock(), 
                           type, mem, index);

// Writing to memory
auto mem = bldr.CreateLoad(memory_ptr_type, memory_ref_ptr);
auto new_mem = StoreToMemory(*intrinsics, bldr.GetInsertBlock(),
                            value, mem, index);
bldr.CreateStore(new_mem, memory_ref_ptr);
```

The memory pointer is threaded through all operations to maintain memory ordering, consistent with Remill's memory model.

**Sources:** [lib/BC/SleighLifter.cpp:272-323]()

## Unique Register Space

P-code uses a "unique" address space for temporary values within instruction semantics. These are allocated as local variables:

```cpp
llvm::Value *GetUniquePtr(uint64_t offset, uint64_t size, IRBuilder<> &bldr) {
    if (cached_unique_ptrs.find(offset) != cached_unique_ptrs.end()) {
        return cached_unique_ptrs.find(offset)->second;
    }
    
    auto ptr = bldr.CreateAlloca(
        llvm::IntegerType::get(context, 8 * size), 0, nullptr,
        "unique_" + std::to_string(offset));
    cached_unique_ptrs.insert({offset, ptr});
    return ptr;
}
```

Unique registers are allocated once in the entry block and reused throughout the instruction's lifting.

**Sources:** [lib/BC/SleighLifter.cpp:363-386]()

## Testing Sleigh-Based Architectures

Tests for Sleigh architectures follow the same pattern as native architectures but require setting up decoding context:

```cpp
const remill::DecodingContext kVLEContext =
    remill::DecodingContext({{std::string("VLEReg"), 1}});

TEST(PPCVLELifts, PPCVLEAdd) {
    std::string insn_data("\x7C\xA4\x1A\x14", 4);
    TestOutputSpec<PPCState> spec(
        0x12, insn_data, 
        remill::Instruction::Category::kCategoryNormal,
        {{"r4", uint64_t(0xcc)}, {"r3", uint64_t(0xdd)}},  // Input state
        {{"r5", uint64_t(0x1a9)}},                         // Expected output
        reg_to_accessor);
    
    TestSpecRunner<PPCState> runner(curr_context);
    runner.RunTestSpec(spec, kVLEContext);
}
```

The test framework lifts the instruction, executes it, and verifies the resulting state matches expectations.

**Sources:** [tests/PPC/TestLifting.cpp:246-260](), [tests/PPC/TestLifting.cpp:176-235]()

## Limitations and Considerations

1. **P-code Overhead:** Sleigh-based architectures involve an extra translation layer (machine code → P-code → LLVM), which can be slower than native decoders.

2. **Instruction Size:** Some P-code operations require knowing the instruction size at runtime, necessitating invisible operands passed through the lifting process.

3. **Context Complexity:** Architectural modes (like VLE) require careful context management across decoding boundaries.

4. **Register Mapping:** Sleigh register names must be manually mapped to the state structure. Mismatches result in unknown registers being allocated as unique temporaries.

5. **Floating-Point Types:** P-code operations don't always preserve floating-point type information, requiring heuristics to select appropriate LLVM types.

6. **Unknown Operations:** Some P-code operations (like user-defined pcodeops) may not have direct LLVM translations and return `kLiftedUnsupportedInstruction`.

**Sources:** [lib/BC/SleighLifter.cpp:1306-1468](), [lib/BC/SleighLifter.cpp:529-581]()

## Adding New Sleigh-Based Architectures

To add a new architecture:

1. **Obtain Sleigh Specification:** Get the `.sla` and `.pspec` files from Ghidra or create custom specifications.

2. **Create Decoder Class:** Implement a `SleighDecoder` subclass that loads the specification and handles context initialization.

3. **Define State Structure:** Create a state structure matching the architecture's registers, ensuring proper alignment and padding.

4. **Implement Arch Class:** Create an `ArchBase` subclass that:
   - Instantiates the decoder
   - Populates the register table
   - Provides architecture-specific information (instruction sizes, calling convention, etc.)

5. **Register Architecture:** Add factory method to `Arch::Get*()` family.

6. **Write Tests:** Create test cases verifying instruction decoding and lifting correctness.

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:55-309]()

---

# Page: Instruction Lifting System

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

# Page: Instruction Representation

# Instruction Representation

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



## Overview

The `Instruction` class ([include/remill/Arch/Instruction.h:180-506]()) is Remill's architecture-neutral representation of decoded machine code instructions. It serves as the bridge between architecture-specific decoders and the LLVM IR generation process.

This representation captures:
- **Operands**: Registers, immediates, memory addresses with rich type information
- **Control flow**: Categories, branch targets, delay slots
- **Semantics binding**: Name of the C++ function implementing the instruction
- **Metadata**: Raw bytes, program counter, architecture information

Related pages: [Instruction Lifter](#3.2) describes how these structures are translated to LLVM IR, and [Instruction Semantics](#4) covers the semantic functions referenced by `Instruction::function`.

## Instruction Class Structure

**Diagram: Instruction Class Relationships**

```mermaid
classDiagram
    class Instruction {
        +string function
        +string bytes
        +uint64_t pc
        +uint64_t next_pc
        +uint64_t branch_taken_pc
        +ArchName arch_name
        +Category category
        +vector~Operand~ operands
        +bool is_atomic_read_modify_write
        +Serialize() string
    }
    
    class Operand {
        +Type type
        +Action action
        +uint64_t size
        +Register reg
        +Immediate imm
        +Address addr
    }
    
    class Register {
        +string name
        +uint64_t size
    }
    
    class Immediate {
        +uint64_t val
        +bool is_signed
    }
    
    class Address {
        +Register base_reg
        +Register index_reg
        +int64_t displacement
        +Kind kind
    }
    
    Instruction "1" --> "*" Operand
    Operand --> Register
    Operand --> Immediate
    Operand --> Address
```

Sources: [include/remill/Arch/Instruction.h:180-264](), [include/remill/Arch/Instruction.h:54-162]()

### Key Fields

| Field | Type | Purpose |
|-------|------|---------|
| `function` | `string` | Name of semantics function (e.g., `"MOV_GPRv_MEMv_32"`) |
| `bytes` | `string` | Raw instruction bytes for debugging/display |
| `pc` | `uint64_t` | Address of this instruction |
| `next_pc` | `uint64_t` | Address of next sequential instruction |
| `branch_taken_pc` | `uint64_t` | Target if branch taken (0 if not a branch) |
| `operands` | `vector<Operand>` | Instruction operands in order |
| `category` | `Category` | High-level classification for control flow analysis |
| `arch_name` | `ArchName` | Which architecture this instruction belongs to |
| `arch` | `const Arch*` | Decoder that produced this instruction |

The `function` field links to semantic implementations via the `DEF_ISEL` mechanism described in [Instruction Semantics](#4).

Sources: [include/remill/Arch/Instruction.h:180-264](), [lib/Arch/Instruction.cpp:305-340]()

## Instruction Categories

The `Instruction::Category` enum classifies instructions for control flow analysis. Architecture decoders set this field based on the decoded instruction type.

**Diagram: Instruction Category Assignment**

```mermaid
flowchart TD
    DECODE["Architecture Decoder"] --> CAT_CHECK{"Instruction Type?"}
    
    CAT_CHECK -->|"Unconditional jump"| DIRECT_J{"Direct target?"}
    CAT_CHECK -->|"Function call"| DIRECT_C{"Direct target?"}
    CAT_CHECK -->|"Conditional branch"| COND["kCategoryConditionalBranch"]
    CAT_CHECK -->|"Return instruction"| RET["kCategoryFunctionReturn"]
    CAT_CHECK -->|"System call/interrupt"| SYS["kCategoryAsyncHyperCall"]
    CAT_CHECK -->|"Nop/hint"| NOP["kCategoryNoOp"]
    CAT_CHECK -->|"Invalid decode"| INV["kCategoryInvalid"]
    CAT_CHECK -->|"Other"| NORM["kCategoryNormal"]
    
    DIRECT_J -->|"Yes"| DJ["kCategoryDirectJump"]
    DIRECT_J -->|"No"| IJ["kCategoryIndirectJump"]
    DIRECT_C -->|"Yes"| DC["kCategoryDirectFunctionCall"]
    DIRECT_C -->|"No"| IC["kCategoryIndirectFunctionCall"]
```

Example category assignment for x86:
- `jmp 0x1000` → `kCategoryDirectJump`
- `call eax` → `kCategoryIndirectFunctionCall`
- `jz 0x2000` → `kCategoryConditionalBranch`
- `int 0x80` → `kCategoryAsyncHyperCall`

Sources: [include/remill/Arch/Instruction.h:241-258](), [lib/Arch/X86/Arch.cpp:192-247](), [lib/Arch/AArch64/Arch.cpp:64-107]()

### Control Flow Details

The `branch_taken_pc` and `branch_not_taken_pc` fields provide additional control flow information:

| Category | `branch_taken_pc` | `branch_not_taken_pc` |
|----------|-------------------|----------------------|
| `kCategoryNormal` | 0 | 0 |
| `kCategoryDirectJump` | Target address | 0 |
| `kCategoryConditionalBranch` | Taken target | Fall-through address |
| `kCategoryDirectFunctionCall` | Called function | Return address (usually `next_pc`) |
| Other categories | Varies | Varies |

For architectures with delay slots (SPARC, MIPS), additional fields track delay slot behavior:
- `has_branch_taken_delay_slot`: True if taken path has a delay slot
- `has_branch_not_taken_delay_slot`: True if not-taken path has a delay slot
- `in_delay_slot`: True if this instruction itself is in a delay slot

Sources: [include/remill/Arch/Instruction.h:224-239](), [lib/Arch/SPARC64/Arch.cpp:422-444]()

## Operand Types

Each `Operand` in the `operands` vector describes one instruction parameter. The `Operand::type` field determines which union member is active.

**Diagram: Operand Type Structure**

```mermaid
classDiagram
    class Operand {
        +Type type
        +Action action
        +size size
    }
    
    class Register {
        +string name
        +size size
    }
    
    class ShiftRegister {
        +Register reg
        +size shift_size
        +Shift shift_op
    }
    
    class Immediate {
        +uint64_t val
        +bool is_signed
    }
    
    class Address {
        +Register base_reg
        +Register index_reg
        +int64_t scale
        +int64_t displacement
        +Kind kind
    }
    
    Operand --> Register : type=kTypeRegister
    Operand --> ShiftRegister : type=kTypeShiftRegister
    Operand --> Immediate : type=kTypeImmediate
    Operand --> Address : type=kTypeAddress
```

| Type | Used For | Example |
|------|----------|---------|
| `kTypeRegister` | Simple register access | `mov eax, ebx` → `ebx` is register operand |
| `kTypeShiftRegister` | Register with shift (ARM) | `add r0, r1, r2, lsl #2` → `r2, lsl #2` |
| `kTypeImmediate` | Constant value | `mov eax, 0x42` → `0x42` is immediate |
| `kTypeAddress` | Memory reference | `mov eax, [ebp+8]` → `[ebp+8]` is address |

The `action` field indicates operand usage:
- `kActionRead`: Operand is read by the instruction
- `kActionWrite`: Operand is written by the instruction

Sources: [include/remill/Arch/Instruction.h:54-70](), [lib/Arch/Instruction.cpp:87-282]()

### Register Operands

Register operands contain a register name (string) that corresponds to variables in the lifted function. For x86:
- 32-bit: `"EAX"`, `"EBX"`, etc.
- 64-bit: `"RAX"`, `"RBX"`, etc.

The decoder ensures register names match variables declared in `__remill_basic_block` ([lib/Arch/Arch.cpp:726-773]()).

Sources: [include/remill/Arch/Instruction.h:73-78](), [lib/Arch/X86/Arch.cpp:393-414]()

### Address Operands

Address operands represent memory references with:
- `base_reg`: Base register (e.g., `ESP` in `[ESP+8]`)
- `index_reg`: Index register (e.g., `EBX` in `[EAX+EBX*4]`)
- `scale`: Scale factor (1, 2, 4, or 8)
- `displacement`: Constant offset

The `kind` field distinguishes address usage:
- `kMemoryRead`: Memory is read
- `kMemoryWrite`: Memory is written
- `kAddressCalculation`: Address computed but not dereferenced (e.g., `LEA`)

Sources: [include/remill/Arch/Instruction.h:125-145](), [lib/Arch/X86/Arch.cpp:426-516]()

### Shift Register Operands (ARM)

ARM instructions often include shift operations on register operands. The `ShiftRegister` type captures:
- Base register
- Shift operation (LSL, LSR, ASR, ROR)
- Shift amount
- Optional extend operation (sign/zero extension)

Example: `ADD X0, X1, X2, LSL #3` has a shift register operand representing `X2 << 3`.

Sources: [include/remill/Arch/Instruction.h:81-114](), [lib/Arch/AArch64/Arch.cpp:373-387]()

## Linking to Semantics

The `function` field binds an instruction to its semantic implementation. Architecture decoders assign this based on instruction encoding.

**X86 Example**: The instruction `mov eax, [ebp+8]` decodes to `function = "MOV_GPRv_MEMv_32"`. This name corresponds to an ISEL definition:
```cpp
DEF_ISEL(MOV_GPRv_MEMv_32) = MOV<R32W, M32>;
```

The lifter uses `function` to locate the semantic function in the semantics module ([lib/BC/InstructionLifter.cpp:23-42]()).

**Operand Mapping**: Operands in `Instruction::operands` become arguments to the semantic function:
- First operand → first template parameter
- Second operand → second template parameter
- Etc.

For `MOV_GPRv_MEMv_32`:
- Operand 0 (write, register `EAX`) → `R32W` template parameter
- Operand 1 (read, address `[ebp+8]`) → `M32` template parameter

Sources: [include/remill/Arch/Instruction.h:196](), [lib/BC/InstructionLifter.cpp:92-116]()

## Decoding Process

Architecture implementations provide `DecodeInstruction` methods that populate `Instruction` objects from raw bytes.

**Diagram: Decode Pipeline**

```mermaid
flowchart TD
    BYTES["Raw instruction bytes"] --> ARCH_DEC["Arch::DecodeInstruction"]
    ARCH_DEC --> DEC_IMPL{"Which architecture?"}
    
    DEC_IMPL -->|"X86/AMD64"| XED["X86Arch::ArchDecodeInstruction<br>Uses XED library"]
    DEC_IMPL -->|"AArch64"| A64["AArch64Arch::ArchDecodeInstruction<br>Custom decoder"]
    DEC_IMPL -->|"SPARC"| SPARC["SPARCArch::ArchDecodeInstruction<br>Custom decoder"]
    
    XED --> INAME["Determine function name<br>e.g., MOV_GPRv_MEMv_32"]
    A64 --> INAME
    SPARC --> INAME
    
    INAME --> OPS["Populate operands vector"]
    OPS --> CAT["Set category field"]
    CAT --> INST["Completed Instruction object"]
```

### X86 Decoding with XED

X86 uses Intel's XED library ([lib/Arch/X86/Arch.cpp:356-390]()):

1. **Decode bytes**: Call `xed_decode()` to get `xed_decoded_inst_t`
2. **Map IFORM to function name**: XED's IFORM (e.g., `MOV_GPRv_MEMv`) → Remill function name ([lib/Arch/X86/Arch.cpp:317-353]())
3. **Decode operands**: For each XED operand, create corresponding Remill `Operand` ([lib/Arch/X86/Arch.cpp:754-758]())
4. **Determine category**: Based on XED instruction class ([lib/Arch/X86/Arch.cpp:192-246]())

### AArch64 Decoding

AArch64 uses a custom table-driven decoder ([lib/Arch/AArch64/Arch.cpp:1300-1453]()):

1. **Decode instruction bits**: Extract instruction class and operand fields
2. **Map to function name**: Based on instruction form (e.g., `ADD_BINARY_IMM`)
3. **Decode registers**: Handle special cases (zero register, stack pointer) ([lib/Arch/AArch64/Arch.cpp:223-255]())
4. **Build shift/extend info**: For shift register operands ([lib/Arch/AArch64/Arch.cpp:373-387]())

Sources: [lib/Arch/X86/Arch.cpp:356-915](), [lib/Arch/AArch64/Arch.cpp:1300-1514](), [lib/Arch/Arch.cpp:956-969]()

## Architecture-Specific Features

The `Instruction` structure accommodates architecture-specific behaviors through optional fields:

### Atomic Operations (x86)

The `is_atomic_read_modify_write` field marks instructions with the `LOCK` prefix. During lifting, the lifter wraps atomic instructions with `__remill_atomic_begin` and `__remill_atomic_end` intrinsics ([lib/BC/InstructionLifter.cpp:155-160]()).

Example: `lock add [mem], 1` → `is_atomic_read_modify_write = true`

### Delay Slots (SPARC)

SPARC branch instructions have delay slots - the instruction after a branch executes before the branch takes effect. Fields track this:
- `has_branch_taken_delay_slot`: Taken path has delay slot
- `has_branch_not_taken_delay_slot`: Not-taken path has delay slot

The lifter handles delay slots by re-ordering instruction lifting ([lib/BC/InstructionLifter.cpp:127-142]()).

### Segment Bases (x86)

x86 memory operands may reference segment registers. The `Address::segment_base_reg` field holds the segment base register name (e.g., `"FS_BASE"`, `"GS_BASE"`).

Sources: [include/remill/Arch/Instruction.h:224-239](), [lib/Arch/X86/Arch.cpp:446-472](), [lib/Arch/SPARC64/Arch.cpp:422-444]()

## Serialization for Debugging

The `Instruction::Serialize()` method ([lib/Arch/Instruction.cpp:615-724]()) produces human-readable output:

```
0x804b7a3: b8 01 00 00 00    MOV_GPRv_IMMv_32
    (WRITE_OP (REG_32 EAX))
    (READ_OP (IMM_32 0x1))
```

Format components:
- Address in hex
- Raw bytes in hex
- Function name (semantics function)
- Each operand with action, type, and value

This format matches the notation used in [docs/LIFE_OF_AN_INSTRUCTION.md:16-41]() for documentation examples.

Sources: [lib/Arch/Instruction.cpp:615-724]()

## Summary

Remill's instruction representation provides a flexible and powerful abstraction over machine instructions across multiple architectures. This representation:

1. Captures all aspects of an instruction needed for accurate lifting to LLVM IR
2. Abstracts away architecture-specific details while preserving essential semantics
3. Models instruction operands with a rich type system
4. Represents control flow in a structured way
5. Supports extensions for architecture-specific features

This representation serves as the bridge between the architecture-specific decoding process and the architecture-independent LLVM IR generation process.

---

# Page: Instruction Lifter

# Instruction Lifter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Instruction Lifter in Remill is a core component responsible for translating individual machine code instructions into LLVM bitcode. It serves as the bridge between architecture-specific instruction representations and architecture-neutral LLVM IR (Intermediate Representation). While the [Trace Lifter](#3.3) handles sequences of instructions and program flow, the Instruction Lifter focuses solely on lifting single instructions with their operands into semantically equivalent LLVM operations.

## Key Responsibilities

The Instruction Lifter performs several crucial functions in the binary translation process:

1. Converting decoded machine instructions into LLVM IR
2. Finding and calling appropriate semantic functions for each instruction
3. Lifting instruction operands (registers, immediates, memory references)
4. Handling special instruction cases (delay slots, atomic operations)
5. Managing register state during instruction execution

Sources: [include/remill/BC/InstructionLifter.h:42-52]()

## Instruction Lifter Architecture

The Instruction Lifter's design follows a layered approach with interfaces that allow for different implementation strategies.

```mermaid
classDiagram
    class OperandLifter {
        <<interface>>
        +LoadRegAddress()
        +LoadRegValue()
        +GetMemoryType()
        +ClearCache()
    }
    
    class InstructionLifterIntf {
        <<interface>>
        +LiftIntoBlock()
    }
    
    class InstructionLifter {
        -Impl* impl
        +LiftIntoBlock()
        +LoadRegAddress()
        +LoadRegValue()
        +ClearCache()
        #LiftOperand()
        #LiftShiftRegisterOperand()
        #LiftRegisterOperand()
        #LiftImmediateOperand()
        #LiftExpressionOperand()
        #LiftAddressOperand()
    }
    
    class Impl {
        -Arch* arch
        -IntrinsicTable* intrinsics
        -Type* word_type
        -Type* memory_ptr_type
        -unordered_map reg_ptr_cache
        -Function* last_func
        -Module* module
        -Function* invalid_instruction
        -Function* unsupported_instruction
    }
    
    OperandLifter <|-- InstructionLifterIntf
    InstructionLifterIntf <|-- InstructionLifter
    InstructionLifter *-- Impl
```

Sources: [include/remill/BC/InstructionLifter.h:55-87](), [lib/BC/InstructionLifter.h:56-83]()

## Instruction Lifting Process

The lifting process takes a decoded `Instruction` object and transforms it into LLVM IR operations within a specified LLVM `BasicBlock`.

```mermaid
flowchart TD
    A["Decoded Instruction"] --> B["InstructionLifter::LiftIntoBlock()"]
    B --> C{"Is instruction valid?"}
    C -- "Yes" --> D["Find semantic function"]
    C -- "No" --> E["Use invalid_instruction semantics"]
    D -- "Found" --> F["Prepare operands"]
    D -- "Not found" --> G["Use unsupported_instruction semantics"]
    F --> H["Update PC/Next PC"]
    H --> I["Handle special cases (atomic, delay slot)"]
    I --> J["Call semantic function"]
    J --> K["Final state updates"]
    E --> K
    G --> K
    K --> L["Return status"]
```

Sources: [lib/BC/InstructionLifter.cpp:76-225]()

### Semantic Function Resolution

When lifting an instruction, the lifter must find the appropriate semantic function that implements the instruction's behavior:

```mermaid
flowchart TD
    A["Instruction::function"] --> B["GetInstructionFunction()"]
    B --> C["Find global variable 'ISEL_' + function name"]
    C --> D{"Found?"}
    D -- "Yes" --> E["Get initializer"]
    D -- "No" --> F["Return nullptr"]
    E --> G["Strip pointer casts"]
    G --> H["Return as Function*"]
```

Sources: [lib/BC/InstructionLifter.cpp:22-43]()

### Handling Instruction Operands

The Instruction Lifter processes various types of operands through specialized handlers:

| Operand Type | Handler Method | Description |
|--------------|----------------|-------------|
| Register | `LiftRegisterOperand` | Lifts register operands, handling read/write access patterns |
| Immediate | `LiftImmediateOperand` | Converts instruction immediate values to LLVM constants |
| Memory Address | `LiftAddressOperand` | Computes effective addresses for memory operands |
| Expression | `LiftExpressionOperand` | Handles complex operand expressions |
| Shift Register | `LiftShiftRegisterOperand` | Processes shift register operands with extraction and extension |

Sources: [lib/BC/InstructionLifter.cpp:516-560](), [lib/BC/InstructionLifter.cpp:630-660](), [lib/BC/InstructionLifter.cpp:374-511]()

## Register Management

The Instruction Lifter efficiently manages register access during the lifting process:

### Register Addressing and Caching

The lifter maintains a cache of register addresses to improve performance when repeatedly lifting instructions into the same function:

```mermaid
flowchart TD
    A["LoadRegAddress()"] --> B{"Is in cache?"}
    B -- "Yes" --> C["Return cached value"]
    B -- "No" --> D{"Is it a variable in function?"}
    D -- "Yes" --> E["Return variable address"]
    D -- "No" --> F{"Is it a known register?"}
    F -- "Yes" --> G["Add register GEP to entry block"]
    F -- "No" --> H["Try to find as global variable"]
    G --> I["Add to cache"]
    E --> I
    H --> I
    I --> J["Return register address"]
```

Sources: [lib/BC/InstructionLifter.cpp:227-328]()

### Register Value Loading

The lifter provides methods to load register values:

```c++
llvm::Value *InstructionLifter::LoadRegValue(llvm::BasicBlock *block,
                                          llvm::Value *state_ptr,
                                          std::string_view reg_name) const {
  auto [ptr, ptr_ty] = LoadRegAddress(block, state_ptr, reg_name);
  CHECK_NOTNULL(ptr);
  return new llvm::LoadInst(ptr_ty, ptr, llvm::Twine::createNull(), block);
}
```

Sources: [lib/BC/InstructionLifter.cpp:336-343]()

## Interaction with Other Remill Components

The Instruction Lifter interacts with several other Remill components:

```mermaid
flowchart TD
    subgraph "Core Architecture"
        A["Arch"]
        B["Instruction"]
        C["Register"]
    end
    
    subgraph "Instruction Lifting"
        D["InstructionLifter"]
        E["TraceLifter"]
        F["IntrinsicTable"]
    end
    
    subgraph "Semantics"
        G["Semantic Functions (ISEL_*)"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> G
    F --> D
    E --> D
    D --> E
```

Sources: [lib/BC/InstructionLifter.cpp:47-67](), [lib/BC/TraceLifter.cpp:244-347]()

### Relationship with the Trace Lifter

The Trace Lifter uses the Instruction Lifter to translate individual instructions within a trace. A key interaction is seen in the `TraceLifter::Impl::Lift` method where it calls the instruction lifter for each instruction in a trace:

```c++
auto lift_status = inst.GetLifter()->LiftIntoBlock(inst, block, state_ptr);
```

Sources: [lib/BC/TraceLifter.cpp:347]()

## Handling Special Cases

### Delay Slots

Delay slots are instructions that execute after a branch instruction is evaluated but before the branch is taken. The Instruction Lifter handles these with special logic:

```mermaid
flowchart TD
    A["LiftIntoBlock() with is_delayed=true"] --> B["Call delay_slot_begin intrinsic"]
    B --> C["Lift instruction normally"]
    C --> D["Update PC with NEXT_PC"]
    D --> E["Call delay_slot_end intrinsic"]
```

Sources: [lib/BC/InstructionLifter.cpp:134-142](), [lib/BC/InstructionLifter.cpp:208-222]()

### Atomic Instructions

Atomic read-modify-write instructions are surrounded by special intrinsic calls:

```mermaid
flowchart TD
    A["Check inst.is_atomic_read_modify_write"] --> B{"Is atomic?"}
    B -- "Yes" --> C["Call atomic_begin intrinsic"]
    B -- "No" --> D["Proceed normally"]
    C --> E["Lift instruction normally"]
    E --> F["Call atomic_end intrinsic"]
    D --> E
```

Sources: [lib/BC/InstructionLifter.cpp:155-160](), [lib/BC/InstructionLifter.cpp:198-204]()

## Implementation Details

### Instruction Lifter Constructor

The Instruction Lifter is initialized with an architecture instance and an intrinsic table:

```c++
InstructionLifter::InstructionLifter(const Arch *arch_,
                                     const IntrinsicTable *intrinsics_)
    : impl(new Impl(arch_, intrinsics_)) {}
```

The private implementation (`Impl`) stores references to the architecture, intrinsic table, and caches various commonly used data:

```c++
Impl::Impl(const Arch *arch_, const IntrinsicTable *intrinsics_)
    : arch(arch_),
      intrinsics(intrinsics_),
      word_type(
          remill::NthArgument(intrinsics->async_hyper_call, remill::kPCArgNum)
              ->getType()),
      memory_ptr_type(remill::NthArgument(intrinsics->async_hyper_call,
                                          remill::kMemoryPointerArgNum)
                          ->getType()),
      module(intrinsics->async_hyper_call->getParent()),
      invalid_instruction(
          GetInstructionFunction(module, kInvalidInstructionISelName)),
      unsupported_instruction(
          GetInstructionFunction(module, kUnsupportedInstructionISelName)) {}
```

Sources: [lib/BC/InstructionLifter.cpp:71-73](), [lib/BC/InstructionLifter.cpp:46-67]()

### Main Lifting Method

The primary method `LiftIntoBlock` is responsible for translating a single instruction into LLVM IR:

```c++
LiftStatus InstructionLifter::LiftIntoBlock(Instruction &arch_inst,
                                           llvm::BasicBlock *block,
                                           llvm::Value *state_ptr,
                                           bool is_delayed) {
  // Implementation details...
}
```

This method:
1. Identifies the appropriate semantic function
2. Prepares the PC and NEXT_PC registers
3. Handles special cases (atomic operations, delay slots)
4. Prepares operand arguments
5. Creates a call to the semantic function

Sources: [lib/BC/InstructionLifter.cpp:86-225]()

## Usage Example

The Instruction Lifter is primarily used by the Trace Lifter to lift instructions within a trace:

```c++
// Inside TraceLifter::Impl::Lift
auto lift_status = inst.GetLifter()->LiftIntoBlock(inst, block, state_ptr);
if (kLiftedInstruction != lift_status) {
  AddTerminatingTailCall(block, intrinsics->error, *intrinsics);
  continue;
}
```

Sources: [lib/BC/TraceLifter.cpp:346-351]()

It can also be used directly to lift individual instructions:

```c++
InstructionLifter lifter(arch, intrinsics);
LiftStatus status = lifter.LiftIntoBlock(instruction, basic_block, state_pointer);
```

## Relation to the Remill Memory Model

The Instruction Lifter maintains Remill's memory model by using intrinsic functions for memory operations rather than directly generating LLVM load/store instructions. This separation allows downstream tools to handle memory access differently:

```mermaid
flowchart LR
    A["Instruction Operand"] --> B["LiftOperand()"]
    B --> C{"Memory operand?"}
    C -- "Yes" --> D["Use memory intrinsics"]
    C -- "No" --> E["Direct value access"]
    D --> F["__remill_read_memory_*"]
    D --> G["__remill_write_memory_*"]
    E --> H["LLVM load/store for registers"]
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:212-223]()

By focusing on the translation of individual instructions to LLVM IR, the Instruction Lifter provides a critical foundation for Remill's binary translation capabilities, enabling higher-level components to process entire program flows and behaviors.

---

# Page: Trace Lifter

# Trace Lifter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Trace Lifter is responsible for managing the lifting of instruction sequences (traces) into LLVM functions. While the [Instruction Lifter](#3.2) handles individual instruction semantics, the Trace Lifter orchestrates the process of decoding and lifting multiple instructions, managing control flow between basic blocks, and handling architecture-specific features like delay slots.

For information about the representation of individual decoded instructions, see [Instruction Representation](#3.1). For details on how individual instruction semantics are lifted, see [Instruction Lifter](#3.2).

## Core Components

The Trace Lifter system consists of three primary components that work together to lift traces of machine code into LLVM IR.

### TraceLifter Class

The `TraceLifter` class provides the public interface for lifting traces. It is constructed with an architecture specification and a trace manager, and exposes a single primary method for lifting.

```cpp
TraceLifter(const Arch *arch_, TraceManager *manager_)
bool Lift(uint64_t addr, std::function<void(uint64_t, llvm::Function *)> callback)
```

The `Lift` method takes a starting address and a callback function that is invoked for each successfully lifted trace. It returns `true` if lifting was successful.

**Sources:** [lib/BC/TraceLifter.cpp:209-214](), [lib/BC/TraceLifter.cpp:236-239]()

### TraceManager Interface

The `TraceManager` is an abstract base class that must be implemented by users to provide trace management functionality. It serves as a callback interface between the lifter and the client code.

| Method | Purpose |
|--------|---------|
| `GetLiftedTraceDeclaration(uint64_t)` | Return a declaration for an already-lifted trace at the given address |
| `GetLiftedTraceDefinition(uint64_t)` | Return a complete definition for an already-lifted trace |
| `ForEachDevirtualizedTarget(...)` | Enumerate known targets of indirect jumps/calls |
| `TraceName(uint64_t)` | Generate a name for the trace at the given address |
| `TryReadExecutableByte(uint64_t, uint8_t *)` | Read a byte from executable memory |

The default `TraceName` implementation generates names like `sub_<hex_address>` [lib/BC/TraceLifter.cpp:56-60]().

**Sources:** [lib/BC/TraceLifter.cpp:32-60]()

### Internal Implementation Structure

```mermaid
classDiagram
    class TraceLifter {
        +TraceLifter(arch, manager)
        +Lift(addr, callback) bool
        -impl: Impl*
    }
    
    class TraceManager {
        <<interface>>
        +GetLiftedTraceDeclaration(addr) Function*
        +GetLiftedTraceDefinition(addr) Function*
        +ForEachDevirtualizedTarget(inst, callback)
        +TraceName(addr) string
        +TryReadExecutableByte(addr, byte*) bool
    }
    
    class Impl {
        +arch: const Arch*
        +intrinsics: IntrinsicTable*
        +manager: TraceManager&
        +func: Function*
        +block: BasicBlock*
        +inst: Instruction
        +delayed_inst: Instruction
        +trace_work_list: set~uint64_t~
        +inst_work_list: set~uint64_t~
        +blocks: map~uint64_t_BasicBlock*~
        +Lift(addr, callback) bool
        +ReadInstructionBytes(addr) bool
        +GetOrCreateBlock(pc) BasicBlock*
        +PopTraceAddress() uint64_t
        +PopInstructionAddress() uint64_t
    }
    
    TraceLifter --> Impl
    TraceLifter --> TraceManager
    Impl --> TraceManager
```

The `TraceLifter::Impl` class [lib/BC/TraceLifter.cpp:68-150]() maintains the internal state during trace lifting, including work lists for traces and instructions to be processed, and a mapping from instruction addresses to LLVM basic blocks.

**Sources:** [lib/BC/TraceLifter.cpp:68-169]()

## Trace Lifting Algorithm

The trace lifting process is organized around two work lists: one for traces to lift and one for instructions within the current trace.

### Lifting Process Flow

```mermaid
flowchart TB
    Start["Lift(addr, callback)"] --> Init["Initialize:<br/>- Clear work lists<br/>- Reset state<br/>- Add addr to trace_work_list"]
    Init --> TraceLoop{"trace_work_list<br/>empty?"}
    TraceLoop -->|No| PopTrace["PopTraceAddress()"]
    TraceLoop -->|Yes| Done["Return true"]
    
    PopTrace --> CheckLifted{"Already<br/>lifted?"}
    CheckLifted -->|Yes| TraceLoop
    CheckLifted -->|No| CreateFunc["Get or create<br/>llvm::Function"]
    
    CreateFunc --> InitFunc["InitializeEmptyLiftedFunction():<br/>- Add state variables<br/>- Store PC in NEXT_PC<br/>- Branch to first block"]
    InitFunc --> AddFirst["Add trace_addr to<br/>inst_work_list"]
    
    AddFirst --> InstLoop{"inst_work_list<br/>empty?"}
    InstLoop -->|Yes| Callback["callback(trace_addr, func)"]
    InstLoop -->|No| PopInst["PopInstructionAddress()"]
    
    Callback --> TraceLoop
    
    PopInst --> GetBlock["GetOrCreateBlock(inst_addr)"]
    GetBlock --> CheckEmpty{"Block<br/>empty?"}
    CheckEmpty -->|No| InstLoop
    CheckEmpty -->|Yes| CheckTrace{"inst_addr ==<br/>other trace?"}
    
    CheckTrace -->|Yes| TailCall["AddTerminatingTailCall<br/>to other trace"]
    CheckTrace -->|No| ReadBytes["ReadInstructionBytes()"]
    
    TailCall --> InstLoop
    
    ReadBytes --> CheckRead{"Bytes<br/>read?"}
    CheckRead -->|No| ErrorCall["AddTerminatingTailCall<br/>to missing_block"]
    CheckRead -->|Yes| Decode["arch->DecodeInstruction()"]
    
    ErrorCall --> InstLoop
    
    Decode --> Lift["inst.GetLifter()-><br/>LiftIntoBlock()"]
    Lift --> CheckLifted2{"Lift<br/>success?"}
    CheckLifted2 -->|No| ErrorCall2["AddTerminatingTailCall<br/>to error intrinsic"]
    CheckLifted2 -->|Yes| CheckDelay{"MayHaveDelaySlot()?"}
    
    ErrorCall2 --> InstLoop
    
    CheckDelay -->|Yes| DecodeDelay["ReadInstructionBytes<br/>+ DecodeDelayedInstruction"]
    CheckDelay -->|No| HandleCF["Handle control flow<br/>based on inst.category"]
    
    DecodeDelay --> HandleCF
    HandleCF --> InstLoop
```

**Sources:** [lib/BC/TraceLifter.cpp:242-464]()

### Key Lifting Steps

1. **Trace-level loop** [lib/BC/TraceLifter.cpp:268-269](): Process each trace in the work list
   - Check if trace is already lifted [lib/BC/TraceLifter.cpp:272-275]()
   - Create or retrieve function declaration [lib/BC/TraceLifter.cpp:280-285]()
   - Initialize function with architecture-specific variables [lib/BC/TraceLifter.cpp:292]()
   - Set up entry block to branch to first instruction [lib/BC/TraceLifter.cpp:296-307]()

2. **Instruction-level loop** [lib/BC/TraceLifter.cpp:313-314](): Process each instruction in the current trace
   - Get or create basic block for instruction address [lib/BC/TraceLifter.cpp:316-322]()
   - Check if instruction is already lifted [lib/BC/TraceLifter.cpp:320-322]()
   - Check if instruction is the start of another trace [lib/BC/TraceLifter.cpp:327-332]()
   - Read instruction bytes from memory [lib/BC/TraceLifter.cpp:335-338]()
   - Decode instruction [lib/BC/TraceLifter.cpp:343-344]()
   - Lift instruction semantics [lib/BC/TraceLifter.cpp:346-351]()

3. **Delay slot handling** [lib/BC/TraceLifter.cpp:354-366](): If architecture supports delay slots
   - Check if instruction may have delay slot [lib/BC/TraceLifter.cpp:354]()
   - Decode delayed instruction [lib/BC/TraceLifter.cpp:356-365]()
   - Conditionally lift delayed instruction [lib/BC/TraceLifter.cpp:369-383]()

**Sources:** [lib/BC/TraceLifter.cpp:242-464]()

## Control Flow Management

The Trace Lifter handles different instruction categories by creating appropriate control flow structures in the lifted LLVM IR.

### Control Flow Decision Logic

```mermaid
flowchart TB
    Start["HandleControlFlow(inst)"] --> Switch{"inst.category"}
    
    Switch -->|kCategoryInvalid<br/>kCategoryError| Error["AddTerminatingTailCall<br/>to intrinsics->error"]
    
    Switch -->|kCategoryNormal<br/>kCategoryNoOp| Next["BranchInst::Create<br/>to GetOrCreateNextBlock()"]
    
    Switch -->|kCategoryDirectJump| DJmp["try_add_delay_slot(true)<br/>BranchInst::Create<br/>to GetOrCreateBranchTakenBlock()"]
    
    Switch -->|kCategoryIndirectJump| IJmp["try_add_delay_slot(true)<br/>AddTerminatingTailCall<br/>to intrinsics->jump"]
    
    Switch -->|kCategoryConditionalBranch| CBr["try_add_delay_slot for both paths<br/>BranchInst::Create<br/>with LoadBranchTaken condition"]
    
    Switch -->|kCategoryDirectFunctionCall| DCall["try_add_delay_slot(true)<br/>AddCall to target trace<br/>BranchInst to GetOrCreateNextBlock()"]
    
    Switch -->|kCategoryIndirectFunctionCall| ICall["try_add_delay_slot(true)<br/>AddCall to intrinsics->function_call<br/>Check devirtualization targets<br/>Create switch or fall-through"]
    
    Switch -->|kCategoryFunctionReturn| Ret["try_add_delay_slot(true)<br/>AddTerminatingTailCall<br/>to intrinsics->function_return"]
    
    Switch -->|kCategoryAsyncHyperCall<br/>kCategoryConditionalAsyncHyperCall| HCall["AddCall to<br/>intrinsics->async_hyper_call<br/>Check return path"]
```

**Sources:** [lib/BC/TraceLifter.cpp:386-464]()

### Instruction Category Handling

| Category | Control Flow Action | Delay Slot | Next PC Handling |
|----------|-------------------|------------|------------------|
| `kCategoryNormal` | Branch to next block | No | Sequential |
| `kCategoryNoOp` | Branch to next block | No | Sequential |
| `kCategoryDirectJump` | Branch to target block | Yes (taken) | Target address |
| `kCategoryIndirectJump` | Tail call to `jump` intrinsic | Yes (taken) | Runtime determined |
| `kCategoryConditionalBranch` | Conditional branch with both paths | Yes (both paths) | Branch condition |
| `kCategoryDirectFunctionCall` | Call then branch to next | Yes (taken) | After call |
| `kCategoryIndirectFunctionCall` | Call `function_call` intrinsic + devirtualization | Yes (taken) | After call |
| `kCategoryFunctionReturn` | Tail call to `function_return` | Yes (taken) | Runtime determined |
| `kCategoryAsyncHyperCall` | Call `async_hyper_call` + check return | No | After hyper call |

**Sources:** [lib/BC/TraceLifter.cpp:386-464]()

### Direct vs Indirect Control Flow

**Direct control flow** (jumps and calls with known targets):
- Target address is decoded as part of instruction operands
- Create or retrieve LLVM basic block at target address [lib/BC/TraceLifter.cpp:103-105]()
- Add target to instruction work list [lib/BC/TraceLifter.cpp:103]()
- Generate direct LLVM branch or call instruction

**Indirect control flow** (jumps and calls with computed targets):
- Tail call to runtime intrinsic (`jump`, `function_call`, `function_return`)
- Query `TraceManager::ForEachDevirtualizedTarget()` for known targets [lib/BC/TraceLifter.cpp:428-438]()
- Generate switch statement for devirtualized targets [lib/BC/TraceLifter.cpp:441-453]()
- Default case tail-calls to intrinsic for runtime resolution

**Sources:** [lib/BC/TraceLifter.cpp:386-464]()

## Delay Slot Handling

Certain architectures (e.g., SPARC, MIPS) execute instructions in delay slots after control flow instructions. The Trace Lifter supports this through a two-phase approach.

### Delay Slot Mechanism

```mermaid
sequenceDiagram
    participant TL as TraceLifter
    participant Arch as Architecture
    participant IL as InstructionLifter
    participant Block as BasicBlock
    
    TL->>Arch: MayHaveDelaySlot(inst)
    Arch-->>TL: true/false
    
    alt Has potential delay slot
        TL->>TL: ReadInstructionBytes(inst.delayed_pc)
        TL->>Arch: DecodeDelayedInstruction(delayed_pc)
        Arch-->>TL: delayed_inst
        
        TL->>TL: Create try_add_delay_slot lambda
        
        Note over TL: Before creating control flow edge
        
        TL->>TL: try_add_delay_slot(on_branch_taken_path)
        TL->>Arch: NextInstructionIsDelayed(inst, delayed_inst, path)
        Arch-->>TL: true/false
        
        alt Should be delayed
            TL->>IL: LiftIntoBlock(delayed_inst, block, state_ptr, is_delayed=true)
            IL-->>Block: Lifted delay slot semantics
        end
    end
    
    TL->>Block: Create control flow edge
```

The `try_add_delay_slot` lambda [lib/BC/TraceLifter.cpp:369-383]() is invoked before creating control flow edges. It checks with the architecture whether the decoded delayed instruction should execute on the current path (taken or not-taken for branches).

**Key points:**
- Delayed instruction address is stored in `inst.delayed_pc` during decoding
- `DecodeDelayedInstruction` marks instruction with `in_delay_slot = true` [lib/BC/TraceLifter.cpp:357-360]()
- Conditional branches may have delay slots on both taken and not-taken paths [lib/BC/TraceLifter.cpp:415-421]()
- InstructionLifter receives `is_delayed=true` flag to handle special delay slot semantics [lib/BC/TraceLifter.cpp:379]()

**Sources:** [lib/BC/TraceLifter.cpp:354-383](), [lib/BC/TraceLifter.cpp:404-421]()

### Architecture-Specific Delay Slot Decisions

The `Arch::NextInstructionIsDelayed()` method [lib/Arch/Arch.cpp:97-100]() determines whether a specific delayed instruction should be lifted in the delay slot of a control flow instruction. This allows architecture implementations to handle edge cases:

- SPARC may have annulled delay slots that only execute on certain branch paths
- Some instructions may explicitly disable delay slot execution
- Architecture can implement complex delay slot semantics

**Sources:** [lib/Arch/Arch.cpp:91-100](), [lib/Arch/SPARC64/Arch.cpp:99-108]()

## Integration Points

### Interaction with Instruction Lifter

```mermaid
graph LR
    TL["TraceLifter::Impl"] --> IL["InstructionLifter"]
    TL --> Mgr["TraceManager"]
    TL --> Arch["Architecture"]
    
    IL --> IT["IntrinsicTable"]
    IL --> Sem["Semantic Functions"]
    
    Arch --> Dec["DecodeInstruction"]
    Arch --> DS["MayHaveDelaySlot<br/>NextInstructionIsDelayed"]
    
    Mgr --> Mem["TryReadExecutableByte"]
    Mgr --> Trace["GetLiftedTrace*"]
    Mgr --> Dev["ForEachDevirtualizedTarget"]
    
    TL -->|"GetLifter()"| IL
    IL -->|"LiftIntoBlock"| BB["LLVM BasicBlock"]
    TL -->|"Create edges"| BB
```

The Trace Lifter retrieves an `InstructionLifter` instance from each decoded instruction via `inst.GetLifter()` [lib/BC/TraceLifter.cpp:347](), allowing architecture-specific lifting strategies while maintaining a common trace-level interface.

**Data flow:**
1. TraceManager provides instruction bytes [lib/BC/TraceLifter.cpp:217-232]()
2. Architecture decodes bytes into Instruction object [lib/BC/TraceLifter.cpp:343-344]()
3. Instruction provides appropriate lifter instance
4. TraceLifter invokes lifter to generate LLVM IR [lib/BC/TraceLifter.cpp:346-351]()
5. TraceLifter adds control flow edges based on instruction category [lib/BC/TraceLifter.cpp:386-464]()

**Sources:** [lib/BC/TraceLifter.cpp:217-464]()

### Work List Management

The Trace Lifter uses two ordered sets to manage lifting state:

**`trace_work_list`** [lib/BC/TraceLifter.cpp:147](): Set of trace entry addresses to lift
- Populated by initial call to `Lift()` [lib/BC/TraceLifter.cpp:267]()
- May grow as indirect calls/jumps are devirtualized [lib/BC/TraceLifter.cpp:434]()
- Ensures each trace function is lifted exactly once

**`inst_work_list`** [lib/BC/TraceLifter.cpp:148](): Set of instruction addresses within current trace
- Initialized with trace entry address [lib/BC/TraceLifter.cpp:310]()
- Grows as control flow edges are discovered [lib/BC/TraceLifter.cpp:103-116]()
- Instructions lifted in address order (std::set maintains ordering)

Work list operations [lib/BC/TraceLifter.cpp:118-130]():
```cpp
uint64_t PopTraceAddress()    // Remove and return first trace address
uint64_t PopInstructionAddress()  // Remove and return first instruction address
```

**Sources:** [lib/BC/TraceLifter.cpp:94-130](), [lib/BC/TraceLifter.cpp:147-149]()

### Basic Block Management

The `blocks` map [lib/BC/TraceLifter.cpp:149]() maintains a mapping from instruction addresses to LLVM basic blocks within the current trace. Blocks are created lazily on first reference [lib/BC/TraceLifter.cpp:94-100]():

```cpp
llvm::BasicBlock *GetOrCreateBlock(uint64_t block_pc) {
  auto &block = blocks[block_pc];
  if (!block) {
    block = llvm::BasicBlock::Create(context, "", func);
  }
  return block;
}
```

Helper methods add instruction addresses to work list while retrieving blocks:
- `GetOrCreateBranchTakenBlock()` [lib/BC/TraceLifter.cpp:102-105]()
- `GetOrCreateBranchNotTakenBlock()` [lib/BC/TraceLifter.cpp:107-111]()
- `GetOrCreateNextBlock()` [lib/BC/TraceLifter.cpp:113-116]()

**Sources:** [lib/BC/TraceLifter.cpp:94-116](), [lib/BC/TraceLifter.cpp:149]()

---

# Page: Sleigh Lifter

# Sleigh Lifter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/remill/Arch/PPC/Runtime/State.h](include/remill/Arch/PPC/Runtime/State.h)
- [lib/Arch/Sleigh/PPCArch.cpp](lib/Arch/Sleigh/PPCArch.cpp)
- [lib/BC/SleighLifter.cpp](lib/BC/SleighLifter.cpp)
- [scripts/replace_pc_relative_disactions/replace_pc_relative_disactions/main.py](scripts/replace_pc_relative_disactions/replace_pc_relative_disactions/main.py)
- [tests/PPC/TestLifting.cpp](tests/PPC/TestLifting.cpp)

</details>



## Purpose and Scope

The Sleigh Lifter is a component that translates Ghidra's P-code intermediate representation into LLVM IR, enabling Remill to support architectures through Sleigh processor specifications rather than native decoders. This system is primarily used for architectures like PowerPC, where leveraging Ghidra's existing Sleigh specifications is more practical than implementing a custom decoder.

For information about the overall architecture abstraction layer, see [Architecture System](#2). For details on Sleigh-based architecture implementations, see [Sleigh-Based Architectures](#2.4). For the general instruction lifting pipeline, see [Instruction Lifting System](#3).

## System Overview

The Sleigh Lifter bridges Ghidra's Sleigh decompilation framework with Remill's LLVM-based lifting infrastructure. Sleigh specifications define processor semantics as sequences of P-code operations, which are low-level architecture-independent operations similar to LLVM IR but at a different abstraction level.

```mermaid
graph TB
    subgraph "Input"
        BYTES["Machine Code Bytes"]
        SLEIGH_SPEC["Sleigh Specification<br/>.sla + .pspec files"]
        CONTEXT["Decoding Context<br/>e.g., VLE mode"]
    end
    
    subgraph "Sleigh Decoder"
        GHIDRA_DEC["Ghidra Sleigh Engine"]
        PCODE_GEN["P-code Generator"]
        PCODE_OPS["P-code Operations<br/>COPY, INT_ADD, LOAD, etc."]
    end
    
    subgraph "SleighLifter"
        PCODE_CFG["PcodeBlock Structure"]
        PARAM_LIFTER["Parameter Lifting<br/>RegisterValue/Memory/Constant"]
        OP_LIFTER["Operation Lifting<br/>Unary/Binary/Float ops"]
        CF_LIFTER["Control Flow Structuring"]
    end
    
    subgraph "Output"
        LLVM_BB["LLVM BasicBlock"]
        INTRINSICS["Remill Intrinsics<br/>__remill_*"]
        STATE_ACCESS["State Structure Access"]
    end
    
    BYTES --> GHIDRA_DEC
    SLEIGH_SPEC --> GHIDRA_DEC
    CONTEXT --> GHIDRA_DEC
    GHIDRA_DEC --> PCODE_GEN
    PCODE_GEN --> PCODE_OPS
    
    PCODE_OPS --> PCODE_CFG
    PCODE_CFG --> PARAM_LIFTER
    PCODE_CFG --> OP_LIFTER
    PCODE_CFG --> CF_LIFTER
    
    PARAM_LIFTER --> LLVM_BB
    OP_LIFTER --> LLVM_BB
    CF_LIFTER --> LLVM_BB
    
    LLVM_BB --> INTRINSICS
    LLVM_BB --> STATE_ACCESS
```

**Sources:** [lib/BC/SleighLifter.cpp:1-130](), [lib/Arch/Sleigh/PPCArch.cpp:1-43]()

## Core Components

### SleighLifter Class

The `SleighLifter` class inherits from `InstructionLifter` and provides the primary interface for lifting Sleigh-based instructions. It maintains the decoder and intrinsic table, and delegates the actual P-code translation to the internal `PcodeToLLVMEmitIntoBlock` class.

| Component | Type | Purpose |
|-----------|------|---------|
| `decoder` | `SleighDecoder&` | Manages Sleigh engine and P-code generation |
| `intrinsics` | `const IntrinsicTable*` | Provides Remill memory/control flow intrinsics |
| `arch` | `const Arch*` | Architecture-specific information |
| `PcodeToLLVMEmitIntoBlock` | Inner class | Performs actual P-code to LLVM translation |

**Sources:** [lib/BC/SleighLifter.cpp:132-514]()

### PcodeToLLVMEmitIntoBlock

This inner class performs the actual translation work. It processes P-code operations sequentially, lifting parameters and generating corresponding LLVM IR.

```mermaid
graph TB
    subgraph "Core State"
        BLOCK["target_block: llvm::BasicBlock*"]
        STATE["state_pointer: llvm::Value*"]
        PCODE["pcode_block: sleigh::PcodeBlock*"]
        STATUS["status: LiftStatus"]
    end
    
    subgraph "Parameter Management"
        UNIQUES["UniqueRegSpace<br/>Temporary registers"]
        UNKNOWN["unknown_regs<br/>Unhandled registers"]
        REPL_CTX["ConstantReplacementContext<br/>claim_eq support"]
        CTX_REG["DecodingContextConstants<br/>Context registers"]
    end
    
    subgraph "Block Management"
        ENTRY["entry_block<br/>Entry point"]
        EXIT["exit_block<br/>Exit point"]
        BLOCKS["start_index_to_block<br/>Internal blocks"]
    end
    
    PCODE --> PARAM_MGMT["Parameter Lifting"]
    PARAM_MGMT --> UNIQUES
    PARAM_MGMT --> UNKNOWN
    PARAM_MGMT --> REPL_CTX
    PARAM_MGMT --> CTX_REG
    
    PARAM_MGMT --> OP_LIFT["Operation Lifting"]
    OP_LIFT --> BLOCK
    BLOCK --> STATE
    
    OP_LIFT --> CF["Control Flow"]
    CF --> ENTRY
    CF --> EXIT
    CF --> BLOCKS
```

**Sources:** [lib/BC/SleighLifter.cpp:132-514]()

## Parameter Lifting System

The Sleigh Lifter uses a polymorphic parameter system to abstract different P-code operand types. Each parameter type implements the `Parameter` interface, which provides methods for lifting values and storing results.

### Parameter Type Hierarchy

```mermaid
classDiagram
    class Parameter {
        <<abstract>>
        +llvm::Type* vnode_type
        +bool allows_conversions
        +LiftAsInParam(IRBuilder, Type) optional~Value*~
        +LiftAsInParamNoConvert(IRBuilder, Type) optional~Value*~
        +StoreIntoParam(IRBuilder, Value*) LiftStatus
    }
    
    class RegisterValue {
        -llvm::Value* register_pointer
        +LiftAsInParamNoConvert() optional~Value*~
        +StoreIntoParam() LiftStatus
        +CreateRegister() ParamPtr
    }
    
    class Memory {
        -llvm::Value* memory_ref_ptr
        -llvm::Value* index
        -IntrinsicTable* intrinsics
        +LiftAsInParamNoConvert() optional~Value*~
        +StoreIntoParam() LiftStatus
        +CreateMemory() ParamPtr
    }
    
    class ConstantValue {
        -llvm::Value* cst
        +LiftAsInParamNoConvert() optional~Value*~
        +StoreIntoParam() LiftStatus
        +CreatConstant() ParamPtr
    }
    
    Parameter <|-- RegisterValue
    Parameter <|-- Memory
    Parameter <|-- ConstantValue
```

**Sources:** [lib/BC/SleighLifter.cpp:134-351]()

### RegisterValue Parameter

Represents a register in the architecture's state structure. The lifter looks up register names in the architecture's register table and creates pointers into the state structure.

| Method | Purpose |
|--------|---------|
| `LiftAsInParamNoConvert` | Loads register value from state pointer |
| `StoreIntoParam` | Stores value back to register location |
| `CreateRegister` | Factory method creating RegisterValue instance |

**Sources:** [lib/BC/SleighLifter.cpp:241-269]()

### Memory Parameter

Represents a memory access through Remill's memory intrinsics. Memory operations thread the Memory pointer through to maintain ordering.

| Field | Purpose |
|-------|---------|
| `memory_ref_ptr` | Pointer to memory pointer in state |
| `index` | Address to access |
| `intrinsics` | Remill intrinsic table for memory operations |

The `LiftAsInParamNoConvert` method calls `remill::LoadFromMemory`, while `StoreIntoParam` calls `remill::StoreToMemory`, both threading the memory pointer.

**Sources:** [lib/BC/SleighLifter.cpp:272-323]()

### ConstantValue Parameter

Represents immediate constant values embedded in the P-code. These cannot be stored to (returns `kLiftedUnsupportedInstruction`).

**Sources:** [lib/BC/SleighLifter.cpp:325-351]()

## Operation Translation

The Sleigh Lifter translates various P-code operation types to LLVM IR. Operations are categorized by operand count and type.

### Translation Process Flow

```mermaid
sequenceDiagram
    participant Decoder as SleighDecoder
    participant Lifter as PcodeToLLVMEmitIntoBlock
    participant Params as Parameter Lifting
    participant Ops as Operation Lifting
    participant LLVM as LLVM IRBuilder
    
    Decoder->>Lifter: P-code Operations
    
    loop For each P-code op
        Lifter->>Params: LiftParamPtr(vnode)
        Params-->>Lifter: ParamPtr (Register/Memory/Constant)
        
        alt Unary Operation
            Lifter->>Ops: LiftUnaryOp(opcode, outvar, invar)
            Ops->>Params: LiftAsInParam(invar)
            Params-->>Ops: llvm::Value*
            Ops->>LLVM: Create operation
            LLVM-->>Ops: llvm::Value* result
            Ops->>Params: StoreIntoParam(result)
        else Binary Operation
            Lifter->>Ops: LiftBinaryOp(opcode, outvar, lhs, rhs)
            Ops->>Params: LiftAsInParam(lhs)
            Ops->>Params: LiftAsInParam(rhs)
            Ops->>LLVM: Create operation
            Ops->>Params: StoreIntoParam(result)
        else Control Flow
            Lifter->>Ops: LiftControlFlow(opcode, target)
            Ops->>LLVM: CreateBr/CreateCondBr
        end
        
        Lifter->>Lifter: UpdateStatus(status, opcode)
    end
```

**Sources:** [lib/BC/SleighLifter.cpp:796-919](), [lib/BC/SleighLifter.cpp:1020-1067]()

### Integer Operations

The lifter maintains a map of P-code integer operations to LLVM IR builders:

| P-code Operation | LLVM IR Operation | Implementation |
|------------------|-------------------|----------------|
| `CPUI_INT_ADD` | `IRBuilder::CreateAdd` | Addition |
| `CPUI_INT_SUB` | `IRBuilder::CreateSub` | Subtraction |
| `CPUI_INT_MULT` | `IRBuilder::CreateMul` | Multiplication |
| `CPUI_INT_DIV` | `IRBuilder::CreateUDiv` | Unsigned division |
| `CPUI_INT_SDIV` | `IRBuilder::CreateSDiv` | Signed division |
| `CPUI_INT_LEFT` | `IRBuilder::CreateShl` | Left shift |
| `CPUI_INT_RIGHT` | `IRBuilder::CreateLShr` | Logical right shift |
| `CPUI_INT_SRIGHT` | `IRBuilder::CreateAShr` | Arithmetic right shift |
| `CPUI_INT_AND` | `IRBuilder::CreateAnd` | Bitwise AND |
| `CPUI_INT_OR` | `IRBuilder::CreateOr` | Bitwise OR |
| `CPUI_INT_XOR` | `IRBuilder::CreateXor` | Bitwise XOR |

**Sources:** [lib/BC/SleighLifter.cpp:1020-1067](), [lib/BC/SleighLifter.cpp:1485-1522]()

### Floating-Point Operations

Floating-point operations require type conversion between P-code float types and LLVM float types:

```mermaid
graph LR
    PCODE_FLOAT["P-code Float Op<br/>e.g., CPUI_FLOAT_ADD"]
    LIFT_PARAMS["Lift Float Parameters<br/>LiftFloatInParam()"]
    CONVERT["Convert to LLVM Type<br/>GetFloatTypeOfByteSize()"]
    LLVM_OP["LLVM Float Op<br/>CreateFAdd"]
    CAST["Cast Result<br/>CastFloatResult()"]
    STORE["Store to Output<br/>LiftStoreIntoOutParam()"]
    
    PCODE_FLOAT --> LIFT_PARAMS
    LIFT_PARAMS --> CONVERT
    CONVERT --> LLVM_OP
    LLVM_OP --> CAST
    CAST --> STORE
```

Floating-point unary operations use LLVM intrinsics:

| P-code Operation | LLVM Intrinsic |
|------------------|----------------|
| `CPUI_FLOAT_ABS` | `llvm::Intrinsic::fabs` |
| `CPUI_FLOAT_SQRT` | `llvm::Intrinsic::sqrt` |
| `CPUI_FLOAT_CEIL` | `llvm::Intrinsic::ceil` |
| `CPUI_FLOAT_FLOOR` | `llvm::Intrinsic::floor` |
| `CPUI_FLOAT_ROUND` | `llvm::Intrinsic::round` |

**Sources:** [lib/BC/SleighLifter.cpp:672-794](), [lib/BC/SleighLifter.cpp:1225-1289]()

### Comparison Operations

Comparison operations map to LLVM comparison predicates:

| P-code Operation | LLVM Predicate | Signedness |
|------------------|----------------|------------|
| `CPUI_INT_EQUAL` | `ICmpInst::ICMP_EQ` | Unsigned |
| `CPUI_INT_NOTEQUAL` | `ICmpInst::ICMP_NE` | Unsigned |
| `CPUI_INT_LESS` | `ICmpInst::ICMP_ULT` | Unsigned |
| `CPUI_INT_SLESS` | `ICmpInst::ICMP_SLT` | Signed |
| `CPUI_INT_LESSEQUAL` | `ICmpInst::ICMP_ULE` | Unsigned |
| `CPUI_INT_SLESSEQUAL` | `ICmpInst::ICMP_SLE` | Signed |

Results are zero-extended to byte size for compatibility with P-code semantics.

**Sources:** [lib/BC/SleighLifter.cpp:1523-1619]()

## Control Flow Handling

The Sleigh Lifter implements control flow structuring to handle P-code's internal branching within a single instruction.

### Internal Block Structure

P-code for a single instruction may contain internal branches. The lifter creates LLVM basic blocks for each P-code block and connects them appropriately:

```mermaid
graph TB
    subgraph "P-code Instruction Structure"
        PCODE_ENTRY["PcodeBlock 0<br/>Entry operations"]
        PCODE_COND["Conditional Branch"]
        PCODE_TRUE["PcodeBlock 1<br/>True branch"]
        PCODE_FALSE["PcodeBlock 2<br/>False branch"]
        PCODE_EXIT["Exit<br/>Return to Remill"]
    end
    
    subgraph "LLVM Block Structure"
        ENTRY_BB["entry_block<br/>Allocate uniques"]
        BB0["Block 0<br/>Lift ops 0-5"]
        BB1["Block 1<br/>Lift ops 6-8"]
        BB2["Block 2<br/>Lift ops 9-10"]
        EXIT_BB["exit_block<br/>Store PC, return"]
    end
    
    PCODE_ENTRY --> PCODE_COND
    PCODE_COND -->|true| PCODE_TRUE
    PCODE_COND -->|false| PCODE_FALSE
    PCODE_TRUE --> PCODE_EXIT
    PCODE_FALSE --> PCODE_EXIT
    
    ENTRY_BB --> BB0
    BB0 -->|conditional| BB1
    BB0 -->|conditional| BB2
    BB1 --> EXIT_BB
    BB2 --> EXIT_BB
```

**Sources:** [lib/BC/SleighLifter.cpp:474-494](), [lib/BC/SleighLifter.cpp:927-982]()

### Control Flow Operations

| Operation | Handling |
|-----------|----------|
| `CPUI_BRANCH` | Direct jump - update PC and terminate block |
| `CPUI_CBRANCH` | Conditional branch - create condition and conditional terminator |
| `CPUI_BRANCHIND` | Indirect jump - lift target address and update PC |
| `CPUI_CALL` | Function call - treat as direct jump for lifting |
| `CPUI_CALLIND` | Indirect call - lift target and update PC |
| `CPUI_RETURN` | Return - lift return address and update PC |

**Sources:** [lib/BC/SleighLifter.cpp:834-860](), [lib/BC/SleighLifter.cpp:984-1018]()

### Branch Taken Variable

For conditional branches, the lifter handles the optional "branch taken" output variable:

```mermaid
graph LR
    CBRANCH["CPUI_CBRANCH op"]
    LIFT_COND["Lift condition<br/>rhs parameter"]
    TRUNC["Truncate to i1"]
    BRANCH_VAR["Optional branch_taken var"]
    COND_BR["CreateCondBr"]
    UPDATE_PC["Conditionally update PC"]
    
    CBRANCH --> LIFT_COND
    LIFT_COND --> TRUNC
    TRUNC --> BRANCH_VAR
    TRUNC --> COND_BR
    CBRANCH --> UPDATE_PC
    COND_BR --> UPDATE_PC
```

**Sources:** [lib/BC/SleighLifter.cpp:984-1018]()

## Special P-code Extensions

### Unique Registers

P-code uses "unique" space for temporary values within an instruction. The lifter allocates stack variables for these:

```mermaid
graph TB
    UNIQUE_OP["P-code references unique space<br/>e.g., (unique, 0x1000, 4)"]
    CHECK_CACHE["Check cached_unique_ptrs"]
    
    CREATE_ALLOCA["CreateAlloca in entry_block<br/>Type: i32<br/>Name: unique_1000:4"]
    CACHE["Store in cached_unique_ptrs[0x1000]"]
    USE["Use as register pointer"]
    
    UNIQUE_OP --> CHECK_CACHE
    CHECK_CACHE -->|miss| CREATE_ALLOCA
    CHECK_CACHE -->|hit| USE
    CREATE_ALLOCA --> CACHE
    CACHE --> USE
```

**Sources:** [lib/BC/SleighLifter.cpp:363-386]()

### Constant Replacement (claim_eq)

The lifter supports a `claim_eq` mechanism for handling PC-relative addressing and other computed constants:

```mermaid
sequenceDiagram
    participant SLASPEC as Sleigh Specification
    participant Lifter as PcodeToLLVMEmitIntoBlock
    participant Replacer as ConstantReplacementContext
    participant LLVM as LLVM IR
    
    SLASPEC->>Lifter: claim_eq(const_val, expression)
    Lifter->>Replacer: ApplyEqualityClaim(const, expr)
    Replacer->>Replacer: Store mapping[const] = expr_param
    
    Note over SLASPEC,LLVM: Later in same instruction...
    
    SLASPEC->>Lifter: Use const_val in operation
    Lifter->>Replacer: LiftOffsetOrReplace(const)
    Replacer->>Replacer: Check if const in mapping
    Replacer-->>Lifter: Return expr_param value
    Lifter->>LLVM: Use expression instead of constant
```

This mechanism allows Sleigh specifications to declare that a constant value should be replaced with a computed expression, enabling proper PC-relative addressing.

**Sources:** [lib/BC/SleighLifter.cpp:388-445](), [scripts/replace_pc_relative_disactions/replace_pc_relative_disactions/main.py:1-368]()

### Context Registers

Context registers provide decoding context (e.g., ARM Thumb mode, PowerPC VLE mode). These are lifted as special registers:

```mermaid
graph TB
    DECODE_CTX["DecodingContext<br/>context_values map"]
    SLEIGH_MAP["ContextRegMappings<br/>Sleigh name → Remill name"]
    ALLOCA["Allocate context registers<br/>in entry_block"]
    INIT["Initialize from context_values"]
    USE["Use in parameter lifting"]
    
    DECODE_CTX --> SLEIGH_MAP
    SLEIGH_MAP --> ALLOCA
    DECODE_CTX --> INIT
    ALLOCA --> INIT
    INIT --> USE
```

**Sources:** [lib/BC/SleighLifter.cpp:178-238]()

## Integration with Architecture System

### SleighDecoder

Each Sleigh-based architecture provides a `SleighDecoder` implementation:

```mermaid
graph TB
    subgraph "SleighDecoder Base"
        SLEIGH_ENGINE["Ghidra Sleigh Engine"]
        SPECS[".sla / .pspec files"]
        CONTEXT_MAP["ContextRegMappings"]
        STATE_REMAP["StateRegRemappings"]
    end
    
    subgraph "PPC Implementation"
        PPC_DECODER["SleighPPCDecoder"]
        PPC_SPECS["ppc_32_e200_be.sla<br/>ppc_32.pspec"]
        VLE_CTX["VLE Context Register<br/>vle → VLEReg"]
        PPC_REMAP["Register name mapping"]
    end
    
    SLEIGH_ENGINE --> PPC_DECODER
    SPECS --> PPC_SPECS
    CONTEXT_MAP --> VLE_CTX
    STATE_REMAP --> PPC_REMAP
```

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:29-53]()

### Architecture Class Integration

Sleigh architectures inherit from `ArchBase` and delegate decoding to the `SleighDecoder`:

| Method | Implementation |
|--------|----------------|
| `DecodeInstruction` | Calls `decoder.DecodeInstruction()` |
| `DefaultLifter` | Returns `decoder.GetOpLifter()` |
| `CreateInitialContext` | Creates context with default register values |
| `PopulateRegisterTable` | Registers all state structure fields |

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:55-309]()

## Example: PowerPC VLE Lifting

The PowerPC VLE (Variable Length Encoding) architecture demonstrates the complete Sleigh lifting pipeline:

### VLE Context Initialization

```mermaid
sequenceDiagram
    participant Client
    participant Arch as SleighPPCArch
    participant Decoder as SleighPPCDecoder
    participant Sleigh as Ghidra Engine
    
    Client->>Arch: DecodeInstruction(addr, bytes, context)
    Note over Client,Arch: context contains VLEReg=1
    
    Arch->>Decoder: InitializeSleighContext(addr, ctxt, context)
    Decoder->>Decoder: Check context_values for "VLEReg"
    
    alt VLE mode enabled
        Decoder->>Sleigh: Set "vle" context register to 1
    else VLE mode disabled
        Decoder->>Sleigh: Set "vle" context register to 0
    end
    
    Sleigh-->>Decoder: Context configured
    Decoder->>Sleigh: DecodeInstruction()
    Sleigh-->>Decoder: P-code operations
    Decoder-->>Arch: Instruction + P-code
```

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:44-53]()

### Register Mapping

PowerPC registers are mapped from Sleigh names to Remill state structure:

| Sleigh Name | State Structure Field | Type |
|-------------|----------------------|------|
| `R0` - `R31` | `state.gpr.r0.qword` - `state.gpr.r31.qword` | `u64` |
| `_R0` - `_R31` | `state.gpr.r0.lo_bits` - `state.gpr.r31.lo_bits` | `u32` |
| `F0` - `F31` | `state.fpr.f0.qword` - `state.fpr.f31.qword` | `f64` |
| `CR0` - `CR7` | `state.cr_flags.cr0` - `state.cr_flags.cr7` | `u8` |
| `XER_SO` | `state.xer_flags.so` | `u8` |
| `LR` | `state.iar.lr.qword` | `u64` |
| `CTR` | `state.iar.ctr.qword` | `u64` |
| `PC` | `state.pc` | `u64` |

**Sources:** [lib/Arch/Sleigh/PPCArch.cpp:112-274](), [include/remill/Arch/PPC/Runtime/State.h:28-393]()

### VLE Instruction Example

A VLE add instruction demonstrates the complete flow:

```mermaid
graph TB
    INPUT["VLE add r5, r4, r3<br/>Bytes: 7C A4 1A 14"]
    
    DECODE["Sleigh Decode<br/>Context: VLE=1"]
    
    PCODE["P-code Operations:<br/>1. temp = R4<br/>2. result = temp + R3<br/>3. R5 = result"]
    
    LIFT_R4["Lift R4<br/>RegisterValue parameter<br/>Load from state.gpr.r4"]
    
    LIFT_R3["Lift R3<br/>RegisterValue parameter<br/>Load from state.gpr.r3"]
    
    ADD["LLVM CreateAdd<br/>temp = r4_val + r3_val"]
    
    STORE["Store to R5<br/>RegisterValue.StoreIntoParam()<br/>Store to state.gpr.r5"]
    
    UPDATE_PC["Update PC<br/>PC = PC + 4"]
    
    INPUT --> DECODE
    DECODE --> PCODE
    PCODE --> LIFT_R4
    PCODE --> LIFT_R3
    LIFT_R4 --> ADD
    LIFT_R3 --> ADD
    ADD --> STORE
    STORE --> UPDATE_PC
```

**Sources:** [tests/PPC/TestLifting.cpp:250-260]()

### VLE Conditional Branch Example

More complex instructions with internal control flow:

```mermaid
graph TB
    INPUT["e_beq 0xfffffffa<br/>Branch if CR0.EQ set"]
    
    DECODE["Sleigh Decode<br/>P-code with CBRANCH"]
    
    PCODE_0["Block 0:<br/>Load CR0 register"]
    
    PCODE_1["Block 1 (true):<br/>PC = PC - 6"]
    
    PCODE_2["Block 2 (false):<br/>PC = PC + 4"]
    
    LIFT_CR0["Lift CR0 flags<br/>Load byte from state.cr_flags.cr0"]
    
    CHECK["Check EQ bit<br/>test CR0 & 0b10"]
    
    COND_BR["LLVM CreateCondBr"]
    
    TRUE_BB["True Block<br/>Store (PC - 6) to PC"]
    
    FALSE_BB["False Block<br/>Store (PC + 4) to PC"]
    
    EXIT["Exit Block<br/>Return"]
    
    INPUT --> DECODE
    DECODE --> PCODE_0
    PCODE_0 --> LIFT_CR0
    LIFT_CR0 --> CHECK
    CHECK --> COND_BR
    COND_BR -->|true| PCODE_1
    COND_BR -->|false| PCODE_2
    PCODE_1 --> TRUE_BB
    PCODE_2 --> FALSE_BB
    TRUE_BB --> EXIT
    FALSE_BB --> EXIT
```

**Sources:** [tests/PPC/TestLifting.cpp:377-404]()

## Limitations and Error Handling

The Sleigh Lifter tracks lifting status and reports unsupported operations:

| Status | Meaning | Action |
|--------|---------|--------|
| `kLiftedInstruction` | Success | Continue lifting |
| `kLiftedUnsupportedInstruction` | Unsupported P-code op | Log error, mark instruction |
| `kLiftedInvalidInstruction` | Malformed P-code | Log error, mark instruction |

The lifter logs detailed error information including:
- P-code operation name
- Instruction address
- Instruction bytes (hex)
- Failed operation context

**Sources:** [lib/BC/SleighLifter.cpp:465-472]()

### Common Failure Cases

1. **Unsupported P-code operations**: Some P-code ops (e.g., certain user-defined operations) may not have LLVM equivalents
2. **Type mismatches**: P-code and LLVM type systems don't align perfectly
3. **Memory space handling**: Some Sleigh memory spaces may not map cleanly to Remill's memory model
4. **Context register issues**: Missing or incorrect context values can cause decoding failures

**Sources:** [lib/BC/SleighLifter.cpp:790-794](), [lib/BC/SleighLifter.cpp:916-919]()

---

# Page: Instruction Semantics

# Instruction Semantics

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



This document explains how Remill implements the semantics (functional behavior) of machine code instructions. Instruction semantics in Remill are defined as C++ template functions that precisely model how instructions manipulate machine state. This page covers the general approach to semantics implementation across architectures, including the structure of semantic functions, operand handling, and integration with the instruction lifting process. For architecture-specific semantic details, see [X86 Semantics](#4.1) or [AArch64 Semantics](#4.2).

## The Role of Semantics in Remill

Instruction semantics form a crucial layer in Remill's instruction lifting system. While the [Instruction Lifting System](#3) handles the conversion process from machine code to LLVM IR, the semantics themselves define what each instruction actually does.

```mermaid
flowchart TD
    subgraph "Instruction Semantics Flow"
        A["Machine Code Instruction"]
        B["Decoder (Architecture-Specific)"]
        C["Instruction Object"]
        D["InstructionLifter"]
        E["Semantic Function<br>(ISEL_*)"]
        F["LLVM IR"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:11-121](docs/LIFE_OF_AN_INSTRUCTION.md:11-121)

## Semantic Functions: The Core of Instruction Behavior

Semantic functions are C++ template functions that implement the behavior of instructions. They follow a specific pattern and naming convention:

```mermaid
classDiagram
    class "Semantic Function" {
        +DEF_SEM(OP_NAME, operands...)
        +Read operands
        +Perform computation
        +Write results
        +return memory
    }
    
    class "Instruction Selection" {
        +DEF_ISEL(ISEL_NAME) = OP_NAME<type parameters>
    }
    
    "Semantic Function" <-- "Instruction Selection" : instantiates
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:84-148](docs/LIFE_OF_AN_INSTRUCTION.md:84-148), [docs/ADD_AN_INSTRUCTION.md:4-32](docs/ADD_AN_INSTRUCTION.md:4-32)

### Structure of a Semantic Function

A semantic function is defined using the `DEF_SEM` macro and follows this general structure:

1. Template parameters for operand types
2. Function name matching the instruction mnemonic
3. Input/output operands as parameters
4. Body implementing the instruction's behavior

For example, a simplified semantic function for the logical AND operation looks like:

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(AND, D dst, S1 src1, S2 src2) {
  auto lhs = Read(src1);
  auto rhs = Read(src2);
  auto res = UAnd(lhs, rhs);
  WriteZExt(dst, res);
  // SetFlagsLogical(state, lhs, rhs, res);
  return memory;
}
```

The semantic functions always follow a pattern of:
1. Reading source operands
2. Performing computations
3. Writing to destination operands
4. Setting any side effects (like flags)
5. Returning the memory state

Sources: [docs/ADD_AN_INSTRUCTION.md:47-57](docs/ADD_AN_INSTRUCTION.md:47-57), [docs/ADD_AN_INSTRUCTION.md:74-81](docs/ADD_AN_INSTRUCTION.md:74-81)

## Instruction Selection: Connecting Semantics to Encodings

Instruction selection (`ISEL`) maps machine code instruction encodings to semantic functions. This is done using the `DEF_ISEL` macro:

```cpp
DEF_ISEL(AND_GPRv_MEMv_32) = AND<R32W, R32, M32>;
```

This connects the 32-bit encoding of the AND instruction that operates on a general-purpose register and memory to the semantic function `AND` with appropriate type parameters.

For scalable instructions (those that operate on different data widths), multiple `ISEL` definitions are needed:

```cpp
DEF_ISEL(AND_GPRv_MEMv_8) = AND<R8W, R8, M8>;
DEF_ISEL(AND_GPRv_MEMv_16) = AND<R16W, R16, M16>;
DEF_ISEL(AND_GPRv_MEMv_32) = AND<R32W, R32, M32>;
IF_64BIT(DEF_ISEL(AND_GPRv_MEMv_64) = AND<R64W, R64, M64>;)
```

Remill also provides convenience macros for common patterns:

```cpp
DEF_ISEL_RnW_Rn_Mn(AND_GPRv_MEMv, AND);
```

Sources: [docs/ADD_AN_INSTRUCTION.md:82-107](docs/ADD_AN_INSTRUCTION.md:82-107)

## Semantic Implementation Flow

When an instruction is lifted to LLVM IR, its semantic function provides the implementation. The flow of data through this process is as follows:

```mermaid
flowchart LR
    subgraph "Semantic Function Execution Flow"
        A["Instruction Operands"]
        B["Read Operations"]
        C["Computation Logic"]
        D["Write Operations"]
        E["Side Effects (Flags, etc.)"]
        F["Return Memory State"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

The resulting LLVM IR captures both the direct effects of the instruction (modifying registers or memory) and any side effects (such as setting flags).

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:87-117](docs/LIFE_OF_AN_INSTRUCTION.md:87-117)

## Remill Operators

Semantic functions use specialized Remill operators to access and manipulate data. These operators provide a consistent interface across different data types and architectures.

Key operators include:

- `Read(src)`: Read a value from a source operand
- `Write(dst, val)`: Write a value to a destination operand  
- `WriteZExt(dst, val)`: Write a value, zero-extending it if needed
- Arithmetic operators: `UAdd`, `SAdd`, `FAdd`, etc. (unsigned, signed, floating-point variants)
- Logical operators: `UAnd`, `UOr`, `UXor`, etc.
- Vector operators: `UReadV32`, `UWriteV64`, etc.

These operators abstract away the details of data representation and manipulation, allowing semantics to focus on the logical behavior of instructions.

Sources: [docs/OPERATORS.md:1-38](docs/OPERATORS.md:1-38), [docs/ADD_AN_INSTRUCTION.md:74-80](docs/ADD_AN_INSTRUCTION.md:74-80)

## Architecture-Specific Semantics

Each supported architecture has its own set of semantic functions, organized by instruction category. The implementation approach is similar across architectures, but the specific instructions and behaviors vary.

```mermaid
flowchart TD
    subgraph "Instruction Semantics Organization"
        A["Instruction Semantics"]
        B["X86 Semantics"]
        C["AArch64 Semantics"]
        D["Other Architectures"]
        
        E["X87 FPU Semantics"]
        F["MMX/SSE Semantics"]
        G["General Purpose Semantics"]
        
        H["NEON Semantics"]
        I["SVE Semantics"]
        J["General Purpose Semantics"]
        
        A --> B
        A --> C
        A --> D
        
        B --> E
        B --> F
        B --> G
        
        C --> H
        C --> I
        C --> J
    end
```

For example, X86 implementations include semantics for general-purpose instructions, x87 FPU operations, MMX/SSE SIMD instructions, and more. The AArch64 implementation includes semantics for general-purpose and NEON/SVE SIMD instructions.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:71-86](docs/LIFE_OF_AN_INSTRUCTION.md:71-86)

## Vector and SIMD Operations

Vector and SIMD instruction semantics follow the same pattern as scalar operations but use specialized vector operators:

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(PAND, D dst, S1 src1, S2 src2) {
  UWriteV32(dst, UAndV32(UReadV32(src1), UReadV32(src2)));
  return memory;
}
```

The vector operators include:
- `UReadV32`, `FReadV64`: Read a vector of unsigned 32-bit integers or 64-bit floats
- `UWriteV32`, `FWriteV64`: Write a vector of unsigned 32-bit integers or 64-bit floats
- `UAndV32`, etc.: Perform operations on vectors

Sources: [docs/ADD_AN_INSTRUCTION.md:114-117](docs/ADD_AN_INSTRUCTION.md:114-117), [docs/OPERATORS.md:60-67](docs/OPERATORS.md:60-67)

## Testing Instruction Semantics

Remill tests semantics by comparing the behavior of lifted code with native execution. Tests are defined using assembly macros:

```mermaid
flowchart TD
    subgraph "Instruction Testing Flow"
        A["Test Case Definition<br>(TEST_BEGIN, TEST_INPUTS)"]
        B["Native Execution<br>(gNativeState)"]
        C["Lifted Execution<br>(gLiftedState)"]
        D["State Comparison"]
        E["Test Pass/Fail"]
        
        A --> B
        A --> C
        B --> D
        C --> D
        D --> E
    end
```

For each test case, the instruction is executed:
1. Natively, updating `gNativeState`
2. Using the lifted LLVM IR (from semantic functions), updating `gLiftedState`
3. The states are compared to ensure semantic equivalence

Sources: [docs/ADD_AN_INSTRUCTION.md:135-163](docs/ADD_AN_INSTRUCTION.md:135-163), [docs/ADD_AN_INSTRUCTION.md:223-258](docs/ADD_AN_INSTRUCTION.md:223-258)

## From Semantics to LLVM IR

When Remill processes an instruction, it:
1. Decodes the machine code to identify the instruction
2. Looks up the corresponding semantic function
3. Instantiates the semantic function with appropriate types
4. Generates LLVM IR that implements the semantics

The resulting LLVM IR represents the instruction's behavior in terms of operations on the `State` structure, which models the machine's register state, and the `Memory` structure, which models memory access.

```mermaid
flowchart TD
    subgraph "Semantic Function to LLVM IR"
        A["Decoded Instruction"]
        B["Instruction.function<br>(e.g., MOV_GPRv_MEMv_32)"]
        C["Semantic Function<br>(e.g., MOV&lt;R32W, M32&gt;)"]
        D["LLVM IR Generation"]
        E["Final LLVM IR"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

The generated IR includes all the operations defined in the semantic function, translated to equivalent LLVM instructions and intrinsics.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:153-183](docs/LIFE_OF_AN_INSTRUCTION.md:153-183), [docs/DESIGN.md:11-15](docs/DESIGN.md:11-15)

## Memory and Control Flow

Remill semantic functions do not directly implement memory accesses or certain types of control flow. Instead, they use intrinsics that defer these operations to the consumers of the lifted bitcode.

Memory accesses are performed using intrinsics like `__remill_read_memory_8` and `__remill_write_memory_32`, which are wrapped by the semantic operators (`Read`, `Write`, etc.).

Control flow is handled by special intrinsics like `__remill_jump`, `__remill_function_call`, and `__remill_async_hyper_call`.

This approach allows downstream tools to implement these operations as needed for their specific use cases.

Sources: [docs/DESIGN.md:5-9](docs/DESIGN.md:5-9), [docs/INTRINSICS.md:1-9](docs/INTRINSICS.md:1-9)

## Conclusion

Instruction semantics in Remill provide the foundation for lifting machine code to LLVM IR. They precisely define the behavior of instructions across supported architectures, enabling accurate binary translation.

By implementing semantics as C++ template functions and connecting them to instruction encodings, Remill achieves a flexible, extensible system that can support various architectures and instruction sets. The semantic functions, combined with the lifting infrastructure, enable the transformation of machine code into equivalent LLVM bitcode, preserving the original semantics while providing the benefits of LLVM's analysis and optimization capabilities.

---

# Page: X86 Instruction Semantics

# X86 Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/X86/Semantics/MMX.cpp](lib/Arch/X86/Semantics/MMX.cpp)
- [tests/X86/MMX/MISC.S](tests/X86/MMX/MISC.S)
- [tests/X86/MMX/PACKSS.S](tests/X86/MMX/PACKSS.S)
- [tests/X86/MMX/PADD.S](tests/X86/MMX/PADD.S)
- [tests/X86/MMX/PADDU.S](tests/X86/MMX/PADDU.S)
- [tests/X86/MMX/PCMP.S](tests/X86/MMX/PCMP.S)
- [tests/X86/MMX/PMUL.S](tests/X86/MMX/PMUL.S)
- [tests/X86/MMX/PSLL.S](tests/X86/MMX/PSLL.S)
- [tests/X86/MMX/PSRL.S](tests/X86/MMX/PSRL.S)
- [tests/X86/MMX/PSUB.S](tests/X86/MMX/PSUB.S)
- [tests/X86/MMX/PUNPCK.S](tests/X86/MMX/PUNPCK.S)
- [tests/X86/SSE/MAXSD.S](tests/X86/SSE/MAXSD.S)
- [tests/X86/SSE/MAXSS.S](tests/X86/SSE/MAXSS.S)
- [tests/X86/SSE/MINSD.S](tests/X86/SSE/MINSD.S)
- [tests/X86/SSE/MINSS.S](tests/X86/SSE/MINSS.S)
- [tests/X86/SSE/MXCSR.S](tests/X86/SSE/MXCSR.S)
- [tests/X86/SSE/UNPCKHPD.S](tests/X86/SSE/UNPCKHPD.S)
- [tests/X86/SSE/UNPCKLPD.S](tests/X86/SSE/UNPCKLPD.S)
- [tests/X86/SSE/UNPCKLPS.S](tests/X86/SSE/UNPCKLPS.S)

</details>



This page provides an overview of X86/AMD64 instruction semantic implementations in Remill. It covers the organization of semantic definitions, the major instruction categories, and how they are mapped to lifted LLVM IR. For detailed coverage of specific instruction families, see [SSE and AVX Instructions](#4.1.1), [MMX Instructions](#4.1.2), and [X87 FPU Instructions](#4.1.3). For the general semantic definition system, see [Instruction Semantics](#4).

## Organization and Architecture

X86 instruction semantics are organized by functional category into separate source files under [lib/Arch/X86/Semantics/](). Each file contains related instruction families using a templated approach that handles multiple operand sizes and addressing modes.

### Semantic Definition Structure

```mermaid
graph TB
    subgraph "Semantic Definition Files"
        MMX_CPP["MMX.cpp<br/>Packed Integer Operations"]
        SSE_CPP["SSE.cpp<br/>Scalar/Packed FP"]
        AVX_CPP["AVX.cpp<br/>256-bit Vector Ops"]
        X87_CPP["X87.cpp<br/>FPU Operations"]
        BINARY_CPP["BINARY.cpp<br/>General Arithmetic"]
        LOGICAL_CPP["LOGICAL.cpp<br/>Bitwise Operations"]
    end
    
    subgraph "Semantic Template"
        DEF_SEM["DEF_SEM(NAME, dst, src1, src2)"]
        IMPL["Implementation using<br/>Operators.h functions"]
        RETURN["return memory;"]
    end
    
    subgraph "Instruction Selection"
        DEF_ISEL["DEF_ISEL(INSTR_VARIANT)"]
        TEMPLATE_INST["= SEMANTIC<V64W, V64, MV64>"]
        VARIANTS["Multiple variants:<br/>register-register<br/>register-memory<br/>MMX/XMM/YMM sizes"]
    end
    
    subgraph "Operators Layer"
        UREADV["UReadV8/16/32/64"]
        SREADV["SReadV8/16/32/64"]
        UWRITEV["UWriteV8/16/32/64"]
        ARITHMETIC["UAdd/SSub/SMul/etc"]
        EXTRACT["UExtractV/SExtractV"]
        INSERT["UInsertV/SInsertV"]
    end
    
    MMX_CPP --> DEF_SEM
    SSE_CPP --> DEF_SEM
    DEF_SEM --> IMPL
    IMPL --> RETURN
    
    IMPL --> DEF_ISEL
    DEF_ISEL --> TEMPLATE_INST
    TEMPLATE_INST --> VARIANTS
    
    IMPL --> UREADV
    IMPL --> SREADV
    IMPL --> UWRITEV
    IMPL --> ARITHMETIC
    IMPL --> EXTRACT
    IMPL --> INSERT
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:1-1500]()

### Register Size Variants

X86 instruction semantics must handle multiple vector register sizes:

| Register Type | Size | Type Annotations | Example Instructions |
|--------------|------|------------------|---------------------|
| MMX | 64-bit | `V64`, `V64W`, `MV64` | `PADDB_MMXq_MMXq` |
| XMM | 128-bit | `V128`, `V128W`, `MV128` | `PADDB_XMMdq_XMMdq` |
| YMM (AVX) | 256-bit | `V256`, `V256W`, `MV256` | `VPADDB_YMMqq_YMMqq` |
| ZMM (AVX-512) | 512-bit | `V512`, `V512W`, `MV512` | Future support |

The type annotations encode:
- `V*` = Vector read operand
- `V*W` = Vector write operand  
- `MV*` = Memory vector operand
- `VV*` = AVX 3-operand variant (non-destructive)

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:151-186](), [lib/Arch/X86/Semantics/MMX.cpp:226-264]()

## Major Instruction Categories

### Packed Integer Arithmetic

Packed integer arithmetic operates on multiple integer elements in parallel. Semantics are templated to handle different element sizes (byte, word, dword, qword).

```mermaid
graph TB
    subgraph "PADDB Example"
        SEM["DEF_SEM(PADDB, dst, src1, src2)"]
        READ1["src1_vec = UReadV8(src1)"]
        READ2["src2_vec = UReadV8(src2)"]
        ADD["dst_vec = UAddV8(src1_vec, src2_vec)"]
        WRITE["UWriteV8(dst, dst_vec)"]
    end
    
    subgraph "ISEL Variants"
        MMX_R["PADDB_MMXq_MMXq<br/>= PADDB<V64W, V64, V64>"]
        MMX_M["PADDB_MMXq_MEMq<br/>= PADDB<V64W, V64, MV64>"]
        XMM_R["PADDB_XMMdq_XMMdq<br/>= PADDB<V128W, V128, V128>"]
        XMM_M["PADDB_XMMdq_MEMdq<br/>= PADDB<V128W, V128, MV128>"]
        AVX_R["VPADDB_XMMdq_XMMdq_XMMdq<br/>= PADDB<VV128W, V128, V128>"]
        AVX_Y["VPADDB_YMMqq_YMMqq_YMMqq<br/>= PADDB<VV256W, V256, V256>"]
    end
    
    SEM --> READ1
    READ1 --> READ2
    READ2 --> ADD
    ADD --> WRITE
    
    SEM -.-> MMX_R
    SEM -.-> MMX_M
    SEM -.-> XMM_R
    SEM -.-> XMM_M
    SEM -.-> AVX_R
    SEM -.-> AVX_Y
```

**Example semantic implementation:**

[lib/Arch/X86/Semantics/MMX.cpp:192-195]() shows `PADDB`:
```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(PADDB, D dst, S1 src1, S2 src2) {
  UWriteV8(dst, UAddV8(UReadV8(src1), UReadV8(src2)));
  return memory;
}
```

Similar patterns exist for:
- `PADDW` - Word addition [lib/Arch/X86/Semantics/MMX.cpp:198-204]()
- `PADDD` - Dword addition [lib/Arch/X86/Semantics/MMX.cpp:207-213]()
- `PADDQ` - Qword addition [lib/Arch/X86/Semantics/MMX.cpp:216-222]()
- `PSUBB/W/D/Q` - Subtraction variants [lib/Arch/X86/Semantics/MMX.cpp:575-608]()

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:188-264](), [tests/X86/MMX/PADD.S:1-540](), [tests/X86/MMX/PSUB.S:1-282]()

### Saturating Arithmetic

Saturating arithmetic clamps results to the representable range instead of wrapping. This requires more complex logic to detect overflow/underflow.

```mermaid
graph TB
    subgraph "PADDSB - Signed Saturating Add"
        READ["Read src1_vec, src2_vec"]
        LOOP["For each byte element i"]
        EXTEND["v1 = SExt(elem1[i])<br/>v2 = SExt(elem2[i])"]
        LIMITS["max = Maximize(v1)<br/>min = Minimize(v1)"]
        SUM["sum = SAdd(v1, v2)"]
        CLAMP_HI["upper = Select(sum < max, sum, max)"]
        CLAMP_LO["lower = Select(sum >= min, sum, min)"]
        SELECT["result = Select(sum < 0, lower, upper)"]
        INSERT["dst[i] = Trunc(result)"]
    end
    
    READ --> LOOP
    LOOP --> EXTEND
    EXTEND --> LIMITS
    LIMITS --> SUM
    SUM --> CLAMP_HI
    CLAMP_HI --> CLAMP_LO
    CLAMP_LO --> SELECT
    SELECT --> INSERT
```

**Example saturating add implementation:**

[lib/Arch/X86/Semantics/MMX.cpp:285-305]() shows signed saturating byte addition:
```cpp
// Compute signed saturation arithmetic on each byte
for (size_t index = 0; index < NumVectorElems(src1_vec); index++) {
  auto v1 = SExtractV8(src1_vec, index);
  auto v2 = SExtractV8(src2_vec, index);
  auto max = SExt(Maximize(v1));
  auto min = SExt(Minimize(v1));
  auto sum = SAdd(SExt(v1), SExt(v2));
  auto upper_limit = Select(SCmpLt(sum, max), sum, max);
  auto lower_limit = Select(SCmpGte(sum, min), sum, min);
  sum = Select(SCmpLt(sum, decltype(sum)(0)), lower_limit, upper_limit);
  dst_vec = SInsertV8(dst_vec, index, Trunc(sum));
}
```

Variants include:
- `PADDSB/W` - Signed saturating add [lib/Arch/X86/Semantics/MMX.cpp:285-328]()
- `PADDUSB/W` - Unsigned saturating add [lib/Arch/X86/Semantics/MMX.cpp:352-393]()
- `PSUBSB/W` - Signed saturating subtract
- `PSUBUSB/W` - Unsigned saturating subtract [lib/Arch/X86/Semantics/MMX.cpp:650-681]()

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:282-409](), [tests/X86/MMX/PADDU.S:1-318]()

### Horizontal Operations

Horizontal operations combine adjacent elements within a vector rather than across two vectors.

```mermaid
graph TB
    subgraph "PHADDW - Horizontal Add Words"
        INPUT["lhs_vec[0..N], rhs_vec[0..N]"]
        LHS_LOOP["For i in 0..N step 2:<br/>dst[i/2] = lhs[i] + lhs[i+1]"]
        RHS_LOOP["For i in 0..N step 2:<br/>dst[N/2 + i/2] = rhs[i] + rhs[i+1]"]
        LAYOUT["Layout:<br/>[lhs[0+1], lhs[2+3], ..., rhs[0+1], rhs[2+3], ...]"]
    end
    
    INPUT --> LHS_LOOP
    LHS_LOOP --> RHS_LOOP
    RHS_LOOP --> LAYOUT
```

**Example horizontal add:**

[lib/Arch/X86/Semantics/MMX.cpp:414-447]() implements `PHADDW`:
```cpp
// Process left hand side vector
for (size_t index = 0; index < vec_count; index += 2) {
  auto v1 = SExtractV16(lhs_vec, index);
  auto v2 = SExtractV16(lhs_vec, index + 1);
  auto off = (size_t) Select(index < tmp_vec_count, 0, 4);
  auto i = index / 2 + off;
  dst_vec = SInsertV16(dst_vec, i, SAdd(v1, v2));
}

// Process right hand side vector
for (size_t index = 0; index < vec_count; index += 2) {
  auto v1 = SExtractV16(rhs_vec, index);
  auto v2 = SExtractV16(rhs_vec, index + 1);
  size_t off = Select(index < tmp_vec_count, tmp_vec_count, vec_count);
  size_t i = (index + off) / 2;
  dst_vec = SInsertV16(dst_vec, i, SAdd(v1, v2));
}
```

Operations include:
- `PHADDW/D` - Horizontal add [lib/Arch/X86/Semantics/MMX.cpp:414-483]()
- `PHADDSW` - Horizontal add with saturation [lib/Arch/X86/Semantics/MMX.cpp:508-561]()
- `PHSUBW/D` - Horizontal subtract [lib/Arch/X86/Semantics/MMX.cpp:750-789]()

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:412-570](), [tests/X86/MMX/PADD.S:372-510](), [tests/X86/MMX/PSUB.S:225-282]()

### Pack and Unpack Operations

Pack operations compress multiple elements into smaller types, while unpack operations interleave elements from two sources.

```mermaid
graph TB
    subgraph "PUNPCKHBW - Unpack High Bytes"
        SRC1["src1: [a0 a1 a2 a3 a4 a5 a6 a7]"]
        SRC2["src2: [b0 b1 b2 b3 b4 b5 b6 b7]"]
        HIGH["Take high half:<br/>src1[4..7], src2[4..7]"]
        INTERLEAVE["Interleave from end:<br/>[b7 a7 b6 a6 b5 a5 b4 a4]"]
    end
    
    subgraph "PUNPCKLBW - Unpack Low Bytes"
        LOW["Take low half:<br/>src1[0..3], src2[0..3]"]
        INTERLEAVE2["Interleave from start:<br/>[b0 a0 b1 a1 b2 a2 b3 a3]"]
    end
    
    SRC1 --> HIGH
    SRC2 --> HIGH
    HIGH --> INTERLEAVE
    
    SRC1 --> LOW
    SRC2 --> LOW
    LOW --> INTERLEAVE2
```

**Example unpack high implementation:**

[lib/Arch/X86/Semantics/MMX.cpp:22-36]() shows `PUNPCKHBW`:
```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(PUNPCKHBW, D dst, S1 src1, S2 src2) {
  auto src1_vec = UReadV8(src1);
  auto src2_vec = UReadV8(src2);
  auto dst_vec = UClearV8(UReadV8(dst));
  auto num_elems = NumVectorElems(src1_vec);
  
  // Unpack from high end, interleaving src2 and src1
  for (size_t i = 0, j = num_elems; i < (num_elems / 2); ++i, j -= 2) {
    dst_vec = UInsertV8(dst_vec, j - 1, UExtractV8(src2_vec, (num_elems - 1) - i));
    dst_vec = UInsertV8(dst_vec, j - 2, UExtractV8(src1_vec, (num_elems - 1) - i));
  }
  UWriteV8(dst, dst_vec);
  return memory;
}
```

Pack/unpack operations:
- `PUNPCKHBW/WD/DQ/QDQ` - Unpack high [lib/Arch/X86/Semantics/MMX.cpp:22-87]()
- `PUNPCKLBW/WD/DQ/QDQ` - Unpack low [lib/Arch/X86/Semantics/MMX.cpp:90-147]()
- `PACKSSWB/DW` - Pack with signed saturation
- `PACKUSWB` - Pack with unsigned saturation

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:19-186](), [tests/X86/MMX/PUNPCK.S:1-219](), [tests/X86/MMX/PACKSS.S:1-74]()

### Shift and Rotate Operations

Shift operations move bits within vector elements, with variants for logical (unsigned) and arithmetic (signed) shifts.

```mermaid
graph TB
    subgraph "Shift Types"
        PSLLW["PSLLW - Logical Left<br/>Zero fill from right"]
        PSRLW["PSRLW - Logical Right<br/>Zero fill from left"]
        PSRAW["PSRAW - Arithmetic Right<br/>Sign extend from left"]
    end
    
    subgraph "Shift Amount Sources"
        IMM["Immediate byte<br/>psrlw xmm0, 10"]
        REG["Register/Memory<br/>psrlw xmm0, xmm1"]
        NOTE["Note: Shift amount from<br/>low 64 bits only"]
    end
    
    PSLLW -.-> IMM
    PSRLW -.-> IMM
    PSRAW -.-> IMM
    PSLLW -.-> REG
    PSRLW -.-> REG
    PSRAW -.-> REG
```

All shift instructions follow similar patterns across element sizes (word, dword, qword):
- `PSLLW/D/Q` - Logical left shift
- `PSRLW/D/Q` - Logical right shift [tests/X86/MMX/PSRL.S:78-241]()
- `PSRAW/D` - Arithmetic right shift [tests/X86/MMX/PSRL.S:243-324]()

Each has three variants:
1. Register-register (shift amount from register)
2. Register-memory (shift amount from memory)
3. Register-immediate (shift amount from immediate byte)

**Sources:** [tests/X86/MMX/PSLL.S:1-241](), [tests/X86/MMX/PSRL.S:1-324]()

### Comparison Operations

Comparison operations produce all-ones (`0xFF...`) or all-zeros masks for each element based on the comparison result.

| Instruction | Operation | Result When True |
|------------|-----------|------------------|
| `PCMPEQB/W/D/Q` | Element equality | `0xFF...` in element |
| `PCMPGTB/W/D/Q` | Signed greater-than | `0xFF...` in element |
| AVX: `VPCMPEQ*` | 3-operand equality | Mask in destination |
| AVX: `VPCMPGT*` | 3-operand greater | Mask in destination |

**Example comparison semantic:**

The comparison result is used as a mask for conditional operations:
```cpp
// Each element becomes all 1s if equal, all 0s otherwise
pcmpeqb xmm0, xmm1  // Compare bytes for equality
```

**Sources:** [tests/X86/MMX/PCMP.S:1-317]()

### Min/Max Operations

Min/max operations select the minimum or maximum element from two sources.

```mermaid
graph TB
    subgraph "PMAXSW - Max Signed Words"
        COMPARE["For each element i:<br/>max = Select(lhs[i] > rhs[i], lhs[i], rhs[i])"]
        SIGNED["Uses signed comparison"]
    end
    
    subgraph "PMAXUB - Max Unsigned Bytes"
        COMPARE2["For each element i:<br/>max = Select(lhs[i] > rhs[i], lhs[i], rhs[i])"]
        UNSIGNED["Uses unsigned comparison"]
    end
    
    subgraph "SSE Scalar Variants"
        MAXSD["MAXSD - Max scalar double"]
        MAXSS["MAXSS - Max scalar single"]
        SPECIAL["Special NaN handling:<br/>QNaN propagates<br/>SNaN raises exception"]
    end
```

Integer min/max operations:
- `PMAXSW` - Maximum signed words [lib/Arch/X86/Semantics/MMX.cpp:806-820]()
- `PMAXUB` - Maximum unsigned bytes [lib/Arch/X86/Semantics/MMX.cpp:832-846]()
- `PMINSW` - Minimum signed words [lib/Arch/X86/Semantics/MMX.cpp:858-872]()
- `PMINUB` - Minimum unsigned bytes [lib/Arch/X86/Semantics/MMX.cpp:884-899]()

Floating-point scalar min/max:
- `MAXSD/MINSD` - Double-precision [tests/X86/SSE/MAXSD.S:51-86](), [tests/X86/SSE/MINSD.S:51-86]()
- `MAXSS/MINSS` - Single-precision [tests/X86/SSE/MAXSS.S:51-86](), [tests/X86/SSE/MINSS.S:51-86]()

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:803-906](), [tests/X86/MMX/MISC.S:162-276](), [tests/X86/SSE/MAXSD.S:1-86](), [tests/X86/SSE/MINSD.S:1-86]()

### Multiply Operations

Multiply operations come in several variants based on the result size and signedness.

```mermaid
graph TB
    subgraph "Multiply Variants"
        PMULLW["PMULLW<br/>Low 16 bits of result"]
        PMULHW["PMULHW<br/>High 16 bits of result<br/>(signed)"]
        PMULHUW["PMULHUW<br/>High 16 bits of result<br/>(unsigned)"]
        PMULUDQ["PMULUDQ<br/>32x32 -> 64-bit result<br/>(unsigned)"]
        PMULHRSW["PMULHRSW<br/>High 16 bits with rounding<br/>and scaling"]
    end
    
    subgraph "PMADDWD - Multiply and Add"
        STEP1["Multiply adjacent 16-bit pairs"]
        STEP2["Add results to get 32-bit sum"]
        EXAMPLE["[a0*b0 + a1*b1, a2*b2 + a3*b3, ...]"]
    end
    
    STEP1 --> STEP2
    STEP2 --> EXAMPLE
```

**Example multiply-add implementation:**

[lib/Arch/X86/Semantics/MMX.cpp:937-953]() shows `PMADDWD`:
```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(PMADDWD, D dst, S1 src1, S2 src2) {
  auto lhs_vec = SReadV16(src1);
  auto rhs_vec = SReadV16(src2);
  auto dst_vec = SClearV32(SReadV32(dst));
  
  auto vec_count = NumVectorElems(lhs_vec);
  for (size_t i = 0; i < vec_count; i += 2) {
    auto mul1 = SMul(Int32(SExtractV16(lhs_vec, i)), 
                     Int32(SExtractV16(rhs_vec, i)));
    auto mul2 = SMul(Int32(SExtractV16(lhs_vec, i + 1)), 
                     Int32(SExtractV16(rhs_vec, i + 1)));
    dst_vec = SInsertV32(dst_vec, i / 2, SAdd(mul1, mul2));
  }
  SWriteV32(dst, dst_vec);
  return memory;
}
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:911-988](), [tests/X86/MMX/PMUL.S:1-219]()

### Miscellaneous Operations

Additional operations include averaging, absolute value, and byte alignment.

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| `PAVGB/W` | Average with rounding up | `(a + b + 1) >> 1` |
| `PABSB/W/D` | Absolute value | Element-wise `abs()` |
| `PALIGNR` | Byte alignment | Extract bytes from concatenated operands |
| `MASKMOVQ` | Masked move | Conditionally write bytes based on mask |

**Example average implementation:**

[lib/Arch/X86/Semantics/MMX.cpp:698-714]() shows `PAVGB`:
```cpp
for (size_t i = 0; i < vec_count; i++) {
  auto v1 = UExtractV8(lhs_vec, i);
  auto v2 = UExtractV8(rhs_vec, i);
  auto sum_elem = UAdd(ZExt(v1), ZExt(v2));
  auto sum = UAdd(sum_elem, decltype(sum_elem)(1));
  dst_vec = UInsertV8(dst_vec, i, UInt8(UShr(sum, decltype(sum)(1))));
}
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:698-733](), [tests/X86/MMX/MISC.S:1-369]()

## Operator Layer

All semantic implementations use a common operator layer defined in `Operators.h` that provides type-safe vector operations.

```mermaid
graph TB
    subgraph "Vector Read Operations"
        UREADV["UReadV8/16/32/64<br/>Unsigned vector read"]
        SREADV["SReadV8/16/32/64<br/>Signed vector read"]
        FREADV["FReadV32/64<br/>Float vector read"]
    end
    
    subgraph "Vector Write Operations"
        UWRITEV["UWriteV8/16/32/64<br/>Unsigned vector write"]
        SWRITEV["SWriteV8/16/32/64<br/>Signed vector write"]
        FWRITEV["FWriteV32/64<br/>Float vector write"]
        UCLEARV["UClearV*/SClearV*<br/>Zero-initialize vector"]
    end
    
    subgraph "Element Operations"
        EXTRACT["UExtractV*/SExtractV*<br/>Extract element by index"]
        INSERT["UInsertV*/SInsertV*<br/>Insert element at index"]
        NUMELEM["NumVectorElems(vec)<br/>Get element count"]
    end
    
    subgraph "Arithmetic Operations"
        VECTOR_ARITH["UAddV*/SSubV*/etc<br/>Vector-wise arithmetic"]
        ELEMENT_ARITH["UAdd/SSub/SMul/etc<br/>Element-wise arithmetic"]
        SPECIAL["Select/Maximize/Minimize<br/>Conditional operations"]
    end
    
    UREADV -.->|provides data| EXTRACT
    SREADV -.->|provides data| EXTRACT
    EXTRACT -.->|operates on| ELEMENT_ARITH
    ELEMENT_ARITH -.->|result to| INSERT
    INSERT -.->|updates| UWRITEV
```

**Key operator categories:**

1. **Vector Read/Write**: Type-specific accessors for vector operands
2. **Element Access**: Extract and insert individual elements
3. **Vector Arithmetic**: Whole-vector operations like `UAddV8(vec1, vec2)`
4. **Scalar Arithmetic**: Element-wise operations like `UAdd(elem1, elem2)`
5. **Type Conversions**: `ZExt`, `SExt`, `Trunc` for changing element sizes
6. **Comparison**: `UCmpLt`, `SCmpGt`, etc. for conditional logic
7. **Control Flow**: `Select` for ternary conditional selection

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:23-988]()

## AVX Support

AVX instructions are conditionally compiled and use non-destructive 3-operand forms.

```mermaid
graph TB
    subgraph "Legacy SSE - 2 Operand"
        SSE_FORM["paddb xmm0, xmm1<br/>xmm0 = xmm0 + xmm1<br/>(destructive)"]
        SSE_TYPE["DEF_ISEL(...) = PADDB<V128W, V128, V128>"]
    end
    
    subgraph "AVX - 3 Operand"
        AVX_FORM["vpaddb xmm2, xmm0, xmm1<br/>xmm2 = xmm0 + xmm1<br/>(non-destructive)"]
        AVX_TYPE["DEF_ISEL(...) = PADDB<VV128W, V128, V128>"]
        AVX_MACRO["IF_AVX(DEF_ISEL(...))"]
    end
    
    subgraph "AVX 256-bit"
        YMM_FORM["vpaddb ymm2, ymm0, ymm1<br/>256-bit operation"]
        YMM_TYPE["DEF_ISEL(...) = PADDB<VV256W, V256, V256>"]
    end
    
    SSE_FORM -.->|semantic reused| AVX_FORM
    SSE_TYPE -.->|template| AVX_TYPE
    AVX_TYPE --> AVX_MACRO
    AVX_FORM -.->|extended to| YMM_FORM
    AVX_TYPE -.->|scaled to| YMM_TYPE
```

**AVX instruction characteristics:**

1. **Non-destructive operations**: Source operands preserved
2. **Extended to 256-bit**: YMM registers for twice the parallelism
3. **Conditional compilation**: Wrapped in `IF_AVX()` macro
4. **Type prefix**: `VV*` indicates AVX 3-operand form

**Example AVX instruction selection:**

[lib/Arch/X86/Semantics/MMX.cpp:231-234]() shows AVX variants:
```cpp
IF_AVX(DEF_ISEL(VPADDB_XMMdq_XMMdq_XMMdq) = PADDB<VV128W, V128, V128>;)
IF_AVX(DEF_ISEL(VPADDB_XMMdq_XMMdq_MEMdq) = PADDB<VV128W, V128, MV128>;)
IF_AVX(DEF_ISEL(VPADDB_YMMqq_YMMqq_YMMqq) = PADDB<VV256W, V256, V256>;)
IF_AVX(DEF_ISEL(VPADDB_YMMqq_YMMqq_MEMqq) = PADDB<VV256W, V256, MV256>;)
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:231-263](), [tests/X86/MMX/PADD.S:46-73]()

## Testing Strategy

X86 instruction semantics are validated through comprehensive test suites that compare native execution against lifted execution. See [X86 Testing Framework](#5.1) for details.

**Test structure:**

```mermaid
graph LR
    TEST_S["Tests.S<br/>Assembly test cases"]
    TEST_INPUTS["TEST_INPUTS_MMX_2()<br/>Comprehensive inputs"]
    NATIVE_EXEC["Native CPU Execution"]
    LIFTED_EXEC["Lifted Bitcode Execution"]
    STATE_CMP["Register State<br/>Comparison"]
    
    TEST_S --> TEST_INPUTS
    TEST_INPUTS --> NATIVE_EXEC
    TEST_INPUTS --> LIFTED_EXEC
    NATIVE_EXEC --> STATE_CMP
    LIFTED_EXEC --> STATE_CMP
```

**Key test input categories:**

1. **Edge cases**: Zero, max values, boundary conditions
2. **Special values**: NaN, infinity for floating-point
3. **Sign transitions**: Positive/negative, overflow/underflow
4. **Saturation**: Values that trigger saturation logic
5. **All register variants**: MMX, XMM, memory operands

**Sources:** [tests/X86/MMX/PADD.S:17-540](), [tests/X86/MMX/PSUB.S:17-282](), [tests/X86/MMX/PADDU.S:17-318]()

---

# Page: SSE and AVX Instructions

# SSE and AVX Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/X86/Semantics/SSE.cpp](lib/Arch/X86/Semantics/SSE.cpp)
- [lib/Arch/X86/Semantics/X87.cpp](lib/Arch/X86/Semantics/X87.cpp)
- [tests/X86/SSE/ADDSUB.S](tests/X86/SSE/ADDSUB.S)
- [tests/X86/SSE/MAXSD.S](tests/X86/SSE/MAXSD.S)
- [tests/X86/SSE/MAXSS.S](tests/X86/SSE/MAXSS.S)
- [tests/X86/SSE/MINSD.S](tests/X86/SSE/MINSD.S)
- [tests/X86/SSE/MINSS.S](tests/X86/SSE/MINSS.S)
- [tests/X86/SSE/MOVDDUP.S](tests/X86/SSE/MOVDDUP.S)
- [tests/X86/SSE/MOVSHDUP.S](tests/X86/SSE/MOVSHDUP.S)
- [tests/X86/SSE/MOVSLDUP.S](tests/X86/SSE/MOVSLDUP.S)
- [tests/X86/SSE/MXCSR.S](tests/X86/SSE/MXCSR.S)
- [tests/X86/SSE/PMOVSX.S](tests/X86/SSE/PMOVSX.S)
- [tests/X86/SSE/PMOVZX.S](tests/X86/SSE/PMOVZX.S)
- [tests/X86/SSE/UNPCKHPD.S](tests/X86/SSE/UNPCKHPD.S)
- [tests/X86/SSE/UNPCKLPD.S](tests/X86/SSE/UNPCKLPD.S)
- [tests/X86/SSE/UNPCKLPS.S](tests/X86/SSE/UNPCKLPS.S)

</details>



This page documents the implementation of SSE (Streaming SIMD Extensions) and AVX (Advanced Vector Extensions) instruction semantics in Remill's X86 architecture support. These instructions provide packed arithmetic, comparisons, data movement, shuffles, and floating-point operations on vector registers (XMM/YMM/ZMM).

For X87 floating-point stack operations, see [X87 FPU Instructions](#4.1.3). For MMX packed integer operations, see [MMX Instructions](#4.1.2). For an overview of all X86 instruction semantics, see [X86 Instruction Semantics](#4.1).

## Implementation Architecture

The SSE/AVX instruction semantics are implemented in [lib/Arch/X86/Semantics/SSE.cpp](), with semantic functions defined using the `DEF_SEM` macro and instruction selection mappings defined using `DEF_ISEL`. The implementation handles both legacy SSE encodings (2-operand, destructive) and AVX encodings (3-operand, non-destructive).

```mermaid
graph TB
    subgraph "Instruction Decoding"
        XED["XED Decoder"]
        INST["Instruction Object"]
    end
    
    subgraph "SSE.cpp Semantics"
        DEF_SEM["DEF_SEM Macros<br/>Define Behavior"]
        DEF_ISEL["DEF_ISEL Macros<br/>Map Opcodes"]
        
        COMPARE["Comparison Instructions<br/>COMISS, CMPPS, PCMPEQ, etc"]
        SHUFFLE["Shuffle Instructions<br/>SHUFPS, PSHUFD, UNPCKLPS, etc"]
        ARITHMETIC["Arithmetic Instructions<br/>ADDPS, MULPS, MAXPS, etc"]
        MOVE["Data Movement<br/>MOVDDUP, MOVSHDUP, etc"]
        CONVERT["Conversion Instructions<br/>PMOVSX, PMOVZX, CVTPS, etc"]
        STRING["String Instructions<br/>PCMPISTRI, etc"]
    end
    
    subgraph "Operand Types"
        V128["V128 (XMM register)"]
        V256["V256 (YMM register)"]
        MV128["MV128 (128-bit memory)"]
        I8["I8 (immediate byte)"]
    end
    
    subgraph "Helper Functions"
        COMPARE_FLOATS["CompareFloats()<br/>Handles NaN, ordering"]
        VECTOR_OPS["Vector Read/Write<br/>FReadV32, UWriteV64, etc"]
        EXTRACT_INSERT["Extract/Insert<br/>UExtractV32, UInsertV64, etc"]
    end
    
    XED --> INST
    INST --> DEF_ISEL
    DEF_ISEL --> DEF_SEM
    
    DEF_SEM --> COMPARE
    DEF_SEM --> SHUFFLE
    DEF_SEM --> ARITHMETIC
    DEF_SEM --> MOVE
    DEF_SEM --> CONVERT
    DEF_SEM --> STRING
    
    COMPARE --> COMPARE_FLOATS
    SHUFFLE --> VECTOR_OPS
    ARITHMETIC --> VECTOR_OPS
    MOVE --> EXTRACT_INSERT
    CONVERT --> EXTRACT_INSERT
    
    DEF_SEM --> V128
    DEF_SEM --> V256
    DEF_SEM --> MV128
    DEF_SEM --> I8
```

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:1-100]()

## Instruction Categories

SSE and AVX instructions implemented in [lib/Arch/X86/Semantics/SSE.cpp]() are organized into several functional categories:

| Category | Representative Instructions | Purpose |
|----------|----------------------------|---------|
| **Floating-Point Comparisons** | `COMISS`, `COMISD`, `CMPSS`, `CMPSD`, `CMPPS`, `CMPPD` | Compare scalar/packed floating-point values, set flags or vector masks |
| **Integer Comparisons** | `PCMPGTB`, `PCMPGTW`, `PCMPGTD`, `PCMPGTQ`, `PCMPEQB`, `PCMPEQW`, `PCMPEQD`, `PCMPEQQ` | Compare packed integers, generate all-ones or all-zeros masks |
| **Shuffle/Permute** | `SHUFPS`, `SHUFPD`, `PSHUFD`, `PSHUFLW`, `PSHUFHW`, `UNPCKLPS`, `UNPCKLPD` | Rearrange vector elements according to patterns |
| **Data Movement** | `MOVDDUP`, `MOVSHDUP`, `MOVSLDUP` | Duplicate elements within vectors |
| **Conversions** | `PMOVSX*`, `PMOVZX*` | Sign-extend or zero-extend packed integers to wider types |
| **Shifts** | `PSRLDQ`, `VPSRLDQ`, `PSRLW`, `PSRLD`, `PSRLQ` | Shift vector elements or entire vectors |
| **String Operations** | `PCMPISTRI` | Compare strings with implicit length, used for string searching |
| **Control Registers** | `LDMXCSR`, `STMXCSR`, `VLDMXCSR`, `VSTMXCSR` | Load/store MXCSR control register |

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:1-5000]()

## Semantic Function Structure

SSE/AVX instruction semantics follow a consistent pattern:

```mermaid
graph LR
    subgraph "Semantic Function Template"
        TEMPLATE["template&lt;typename D, typename S1, typename S2&gt;<br/>DEF_SEM(INSTRUCTION_NAME, ...)"]
    end
    
    subgraph "Function Body Pattern"
        READ["Read operands<br/>FReadV32(src1)<br/>UReadV64(src2)"]
        CLEAR["Clear destination<br/>UClearV32(dst)"]
        COMPUTE["Compute operation<br/>Loop over elements<br/>Apply operation"]
        WRITE["Write result<br/>FWriteV32(dst, result)"]
        RETURN["return memory;"]
    end
    
    subgraph "Instruction Selection"
        ISEL_SSE["DEF_ISEL(INST_XMMpd_XMMpd) = FUNC&lt;V128W, V128, V128&gt;"]
        ISEL_SSE_MEM["DEF_ISEL(INST_XMMpd_MEMpd) = FUNC&lt;V128W, V128, MV128&gt;"]
        ISEL_AVX["DEF_ISEL(VINST_XMMdq_XMMdq_XMMdq) = FUNC&lt;VV128W, V128, V128&gt;"]
        ISEL_AVX_MEM["DEF_ISEL(VINST_XMMdq_XMMdq_MEMdq) = FUNC&lt;VV128W, V128, MV128&gt;"]
    end
    
    TEMPLATE --> READ
    READ --> CLEAR
    CLEAR --> COMPUTE
    COMPUTE --> WRITE
    WRITE --> RETURN
    
    TEMPLATE --> ISEL_SSE
    TEMPLATE --> ISEL_SSE_MEM
    TEMPLATE --> ISEL_AVX
    TEMPLATE --> ISEL_AVX_MEM
```

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:100-300]()

## Floating-Point Comparison Implementation

Floating-point comparisons are complex due to NaN handling, ordered vs unordered comparisons, and signaling behavior. The implementation uses a `FloatCompareOperator` enum and `CompareFloats` helper function.

### Float Compare Operator Enumeration

[lib/Arch/X86/Semantics/SSE.cpp:24-57]() defines 32 comparison predicates:

```mermaid
graph TB
    subgraph "FloatCompareOperator Enum"
        ORDERED["Ordered Comparisons<br/>kEqOrderedQuiet = 0<br/>kLtOrderedSignal = 1<br/>kLeOrderedSignal = 2<br/>..."]
        UNORDERED["Unordered Comparisons<br/>kUnorderedQuiet = 3<br/>kNeUnorderedQuiet = 4<br/>..."]
        SPECIAL["Special Cases<br/>kFalseOrderedQuiet = 11<br/>kTrueUnorderedQuiet = 15<br/>..."]
    end
    
    COMPARE_FUNC["CompareFloats&lt;T&gt;()<br/>line 60-98"]
    
    ORDERED --> COMPARE_FUNC
    UNORDERED --> COMPARE_FUNC
    SPECIAL --> COMPARE_FUNC
    
    COMPARE_FUNC --> CMPSS["CMPSS (scalar single)<br/>line 497-514"]
    COMPARE_FUNC --> CMPSD["CMPSD (scalar double)<br/>line 517-534"]
    COMPARE_FUNC --> CMPPS["CMPPS (packed single)<br/>line 557-579"]
    COMPARE_FUNC --> CMPPD["CMPPD (packed double)<br/>line 582-604"]
```

The `CompareFloats` function [lib/Arch/X86/Semantics/SSE.cpp:60-98]() implements the comparison logic:

```
CompareFloats(FloatCompareOperator op, T v1, T v2):
  - Check if unordered using __builtin_isunordered(v1, v2)
  - Switch on operator type
  - Return boolean result
  - Handle quiet vs signaling (affects exception behavior)
```

### Scalar Comparison Example: COMISS

The `COMISS` instruction [lib/Arch/X86/Semantics/SSE.cpp:101-133]() compares the low 32-bit floats and sets EFLAGS:

- **Unordered (NaN)**: ZF=1, PF=1, CF=1
- **Greater than**: ZF=0, PF=0, CF=0
- **Less than**: ZF=0, PF=0, CF=1
- **Equal**: ZF=1, PF=0, CF=0

The instruction also checks for signaling NaNs and calls `StopFailure()` if detected.

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:101-193](), [tests/X86/SSE/MAXSD.S](), [tests/X86/SSE/MINSD.S]()

## Shuffle and Permute Instructions

Shuffle instructions rearrange vector elements according to immediate control bytes or patterns. These are essential for data layout transformations.

### SHUFPS Implementation

The `SHUFPS` instruction [lib/Arch/X86/Semantics/SSE.cpp:216-232]() shuffles packed single-precision values:

```mermaid
graph LR
    subgraph "SHUFPS Operation"
        SRC1["src1 (4x float32)<br/>[3][2][1][0]"]
        SRC2["src2 (4x float32)<br/>[3][2][1][0]"]
        IMM["imm8 control byte<br/>bits[1:0] select from src1<br/>bits[3:2] select from src1<br/>bits[5:4] select from src2<br/>bits[7:6] select from src2"]
        DST["dst (4x float32)<br/>[src2[sel3]][src2[sel2]]<br/>[src1[sel1]][src1[sel0]]"]
    end
    
    SRC1 --> DST
    SRC2 --> DST
    IMM --> DST
```

Implementation details from [lib/Arch/X86/Semantics/SSE.cpp:216-232]():
- Reads source vectors using `UReadV32`
- Extracts 2-bit selectors from immediate byte
- For first 2 elements: select from `src1` using bits [1:0] and [3:2]
- For last 2 elements: select from `src2` using bits [5:4] and [7:6]
- Uses `Select(i < 2, src1_vec, src2_vec)` to choose source vector
- Writes result using `UWriteV32`

### PSHUFD Implementation

The `PSHUFD` instruction [lib/Arch/X86/Semantics/SSE.cpp:271-290]() shuffles 32-bit doublewords within 128-bit lanes:

- Operates on 128-bit groups within vectors (for AVX, processes 2 lanes independently)
- Immediate byte contains 4 2-bit selectors (one per output dword)
- Each selector chooses which input dword to place in output position
- Supports both XMM (V128) and YMM (V256) variants

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:216-300](), [tests/X86/SSE/UNPCKLPS.S](), [tests/X86/SSE/UNPCKLPD.S]()

## Packed Integer Comparisons

Packed integer comparisons generate element-wise all-ones (-1) or all-zeros (0) masks based on comparison results. This enables conditional selection and masking operations.

### PCMP Macro Pattern

The implementation uses a macro [lib/Arch/X86/Semantics/SSE.cpp:395-411]() to generate comparison functions:

```
MAKE_PCMP(suffix, size, op):
  - Read signed vectors: SReadVsize(src1), SReadVsize(src2)
  - Clear destination: SClearVsize(dst)
  - Loop over elements:
    - Extract elements: SExtractVsize(src_vec, i)
    - Compare using op: SCmpGt, SCmpEq, etc.
    - Select result: -1 if true, 0 if false
    - Insert into result: SInsertVsize(dst_vec, i, res)
  - Write result: SWriteVsize(dst, dst_vec)
```

Generated comparisons include:
- `PCMPGTQ`, `PCMPGTW`, `PCMPGTB`, `PCMPGTD` (greater than, signed)
- `PCMPEQQ`, `PCMPEQW`, `PCMPEQB`, `PCMPEQD` (equality)

```mermaid
graph TB
    subgraph "Packed Comparison Example: PCMPGTB"
        SRC1["src1: [0x80, 0x10, 0x7F, 0x00]<br/>(signed bytes)"]
        SRC2["src2: [0x00, 0x20, 0x7F, 0xFF]<br/>(signed bytes)"]
        RESULT["result: [0x00, 0x00, 0x00, 0xFF]<br/>(0x80 > 0x00? No → 0x00)<br/>(0x10 > 0x20? No → 0x00)<br/>(0x7F > 0x7F? No → 0x00)<br/>(0x00 > 0xFF? Yes → 0xFF)"]
    end
    
    SRC1 --> COMPARE["Element-wise<br/>Signed Comparison"]
    SRC2 --> COMPARE
    COMPARE --> RESULT
```

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:395-492]()

## String Comparison: PCMPISTRI

The `PCMPISTRI` instruction [lib/Arch/X86/Semantics/SSE.cpp:787-910]() provides hardware-accelerated string searching with implicit null termination. This is one of the most complex SSE instructions.

### Control Byte Structure

The instruction uses a control byte to specify operation parameters:

| Bits | Field | Values |
|------|-------|--------|
| [1:0] | Input Format | 0=uint8, 1=uint16, 2=int8, 3=int16 |
| [3:2] | Aggregation Operation | 0=EqualAny, 1=Ranges, 2=EqualEach, 3=EqualOrdered |
| [5:4] | Polarity | 0=Positive, 1=Negative, 2=MaskedPositive, 3=MaskedNegative |
| [6] | Output Selection | 0=LeastSignificantIndex, 1=MostSignificantIndex |
| [7] | Reserved | Must be 0 |

### Implementation Flow

```mermaid
graph TB
    INPUT["src1 (pattern), src2 (string)<br/>control byte"]
    
    DETERMINE_LEN["Determine Lengths<br/>Scan for null terminators"]
    
    BOOL_RES["Build Boolean Result Matrix<br/>BitMatrix&lt;num_elems, num_elems&gt;<br/>Compare each element"]
    
    AGGREGATE["Aggregate Based on Operation<br/>AggregateEqualAny<br/>AggregateRanges<br/>AggregateEqualEach<br/>AggregateEqualOrdered"]
    
    INT_RES_1["Compute int_res_1<br/>16-bit intermediate result"]
    
    POLARITY["Apply Polarity<br/>Positive/Negative/Masked"]
    
    INT_RES_2["Compute int_res_2<br/>Final comparison result"]
    
    OUTPUT_SEL["Compute Output Index<br/>Find LSB or MSB of result"]
    
    SET_FLAGS["Set Flags<br/>CF = int_res_2 != 0<br/>ZF = src2_len < num_elems<br/>SF = src1_len < num_elems<br/>OF = bit 0 of int_res_2<br/>Write index to RCX"]
    
    INPUT --> DETERMINE_LEN
    DETERMINE_LEN --> BOOL_RES
    BOOL_RES --> AGGREGATE
    AGGREGATE --> INT_RES_1
    INT_RES_1 --> POLARITY
    POLARITY --> INT_RES_2
    INT_RES_2 --> OUTPUT_SEL
    OUTPUT_SEL --> SET_FLAGS
```

The implementation uses helper functions:
- `AggregateEqualAny` [lib/Arch/X86/Semantics/SSE.cpp:690-706](): Character set membership test
- `AggregateRanges` [lib/Arch/X86/Semantics/SSE.cpp:711-730](): Range checks (e.g., [a-z][A-Z])
- `AggregateEqualEach` [lib/Arch/X86/Semantics/SSE.cpp:733-752](): Element-wise equality
- `AggregateEqualOrdered` [lib/Arch/X86/Semantics/SSE.cpp:756-784](): Substring search (`strstr`)

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:630-918]()

## Data Movement and Duplication

### MOVDDUP

The `MOVDDUP` instruction duplicates the low 64 bits of the source across the entire destination:

- For XMM registers (128-bit): `dst[127:64] = src[63:0]`, `dst[63:0] = src[63:0]`
- For YMM registers (256-bit): Each 128-bit lane operates independently

Implementation in semantic form:
```
MOVDDUP(dst, src):
  - Read source as 64-bit vector
  - Duplicate low element to high element
  - Write result
```

### MOVSHDUP and MOVSLDUP

These instructions duplicate odd (high) or even (low) 32-bit elements:

- `MOVSHDUP`: Duplicates elements [1,1,3,3] from source [0,1,2,3]
- `MOVSLDUP`: Duplicates elements [0,0,2,2] from source [0,1,2,3]

Used for complex number processing and data layout conversions.

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp](), [tests/X86/SSE/MOVDDUP.S](), [tests/X86/SSE/MOVSHDUP.S](), [tests/X86/SSE/MOVSLDUP.S]()

## Type Conversions: PMOVSX and PMOVZX

Sign-extension (`PMOVSX*`) and zero-extension (`PMOVZX*`) instructions widen packed integers:

| Instruction | Source | Destination | Operation |
|-------------|--------|-------------|-----------|
| `PMOVSXBW` | 8 × int8 | 8 × int16 | Sign-extend bytes to words |
| `PMOVSXBD` | 4 × int8 | 4 × int32 | Sign-extend bytes to dwords |
| `PMOVSXBQ` | 2 × int8 | 2 × int64 | Sign-extend bytes to qwords |
| `PMOVSXWD` | 4 × int16 | 4 × int32 | Sign-extend words to dwords |
| `PMOVSXWQ` | 2 × int16 | 2 × int64 | Sign-extend words to qwords |
| `PMOVSXDQ` | 2 × int32 | 2 × int64 | Sign-extend dwords to qwords |
| `PMOVZX*` | (same sources) | (same destinations) | Zero-extend instead of sign-extend |

These instructions are critical for efficiently promoting narrower integer types to wider ones in SIMD code.

**Sources:** [tests/X86/SSE/PMOVSX.S](), [tests/X86/SSE/PMOVZX.S]()

## SSE vs AVX Encoding Differences

```mermaid
graph TB
    subgraph "SSE Encoding (2-operand, destructive)"
        SSE_INST["ADDPS xmm0, xmm1"]
        SSE_SEM["ADDPS(dst, src)<br/>dst = dst + src<br/>Modifies dst"]
    end
    
    subgraph "AVX Encoding (3-operand, non-destructive)"
        AVX_INST["VADDPS xmm0, xmm1, xmm2"]
        AVX_SEM["VADDPS(dst, src1, src2)<br/>dst = src1 + src2<br/>Preserves src1 and src2"]
    end
    
    subgraph "Implementation"
        SHARED["template&lt;D, S1, S2&gt;<br/>DEF_SEM(ADDPS, D dst, S1 src1, S2 src2)<br/>Same semantic function"]
        
        ISEL_SSE["DEF_ISEL(ADDPS_XMMps_XMMps)<br/>= ADDPS&lt;V128W, V128, V128&gt;"]
        ISEL_AVX["IF_AVX(<br/>DEF_ISEL(VADDPS_XMMdq_XMMdq_XMMdq)<br/>= ADDPS&lt;VV128W, V128, V128&gt;<br/>)"]
    end
    
    SSE_INST --> SSE_SEM
    AVX_INST --> AVX_SEM
    
    SSE_SEM --> SHARED
    AVX_SEM --> SHARED
    
    SHARED --> ISEL_SSE
    SHARED --> ISEL_AVX
```

Key differences:
- SSE uses 2 operands; first operand is both source and destination
- AVX uses 3 operands (VEX prefix); destination is separate from sources
- AVX enables better register allocation by preserving source operands
- Semantic functions are shared; operand types distinguish encoding
- `IF_AVX` macros conditionally compile AVX variants based on `HAS_FEATURE_AVX`

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:1-5000]()

## Vector Type System

SSE/AVX operations use typed vector operands to ensure type safety and correct code generation:

| Type | Meaning | Size | Usage |
|------|---------|------|-------|
| `V128` | XMM register read | 128 bits | Source operand |
| `V128W` | XMM register write | 128 bits | Destination operand (SSE) |
| `VV128W` | XMM register write (VEX) | 128 bits | Destination operand (AVX) |
| `V256` | YMM register read | 256 bits | Source operand |
| `V256W` | YMM register write | 256 bits | Destination operand (SSE) |
| `VV256W` | YMM register write (VEX) | 256 bits | Destination operand (AVX) |
| `MV128` | 128-bit memory read | 128 bits | Memory source operand |
| `MV256` | 256-bit memory read | 256 bits | Memory source operand |
| `MV32`, `MV64` | Scalar memory read | 32/64 bits | Scalar memory operand |

Vector element access functions:
- `FReadV32`, `FReadV64`: Read as floating-point vectors
- `UReadV8`, `UReadV16`, `UReadV32`, `UReadV64`: Read as unsigned integer vectors
- `SReadV8`, `SReadV16`, `SReadV32`, `SReadV64`: Read as signed integer vectors
- `FExtractV32`, `UExtractV64`: Extract individual elements
- `FInsertV32`, `UInsertV64`: Insert individual elements
- `FWriteV32`, `UWriteV64`: Write entire vectors

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:100-1000]()

## Testing Framework

SSE/AVX instruction tests are located in [tests/X86/SSE/]() and follow consistent patterns:

### Test Structure

Each test file defines:
1. **Input macros**: Define test input values including edge cases
2. **Test cases**: Use `TEST_BEGIN_64` / `TEST_END_64` macros
3. **Instruction variants**: Test both register-register and register-memory forms
4. **AVX variants**: Conditionally test AVX encodings with `#if HAS_FEATURE_AVX`

### Example: MAXSD Tests

From [tests/X86/SSE/MAXSD.S:17-49]():

```
#define MAXSD_INPUTS_64
  - Normal values: 0.0, 1.2, 3.4, 2.3, 5.5
  - NaN values: QNaN, -QNaN, SNaN, -SNaN
  - Special values: inf, -inf, +0.0, -0.0
  - Mixed cases: 1.0 with QNaN, 1.0 with SNaN, 1.0 with inf
```

Test variants:
- `MAXSDv128v128`: Register-to-register form
- `MAXSDv128m64`: Register-to-memory form
- `VMAXSDv128v128v128`: AVX 3-operand register form
- `VMAXSDv128v128m64`: AVX 3-operand with memory

The test framework executes both native and lifted versions, then compares register state to validate semantic correctness. See [Test Execution and State Comparison](#5.3) for details on the comparison process.

**Sources:** [tests/X86/SSE/MAXSD.S](), [tests/X86/SSE/MINSD.S](), [tests/X86/SSE/MAXSS.S](), [tests/X86/SSE/MINSS.S](), [tests/X86/SSE/ADDSUB.S]()

## MXCSR Control Register

The MXCSR register controls SSE/AVX floating-point behavior:

- **Exception masks**: Control which floating-point exceptions are masked
- **Rounding mode**: Round to nearest, toward zero, toward +∞, toward -∞
- **Denormal control**: DAZ (Denormals Are Zero) and FTZ (Flush To Zero) flags
- **Exception flags**: Track which exceptions have occurred

Instructions:
- `LDMXCSR [mem]`: Load MXCSR from 32-bit memory location
- `STMXCSR [mem]`: Store MXCSR to 32-bit memory location
- `VLDMXCSR [mem]`: AVX version of LDMXCSR
- `VSTMXCSR [mem]`: AVX version of STMXCSR

These instructions are tested in [tests/X86/SSE/MXCSR.S]() and allow precise control over floating-point exception handling and rounding behavior.

**Sources:** [tests/X86/SSE/MXCSR.S]()

## Common Implementation Patterns

### Loop Unrolling with Pragmas

Most vector operations use `_Pragma("unroll")` to ensure loops are unrolled at compile time, enabling constant propagation and optimization:

```
_Pragma("unroll") for (std::size_t i = 0; i < num_elems; ++i) {
  // Process element i
}
```

### Element-wise Operations Template

```
template <typename D, typename S1, typename S2>
DEF_SEM(PACKED_OP, D dst, S1 src1, S2 src2) {
  auto src1_vec = ReadVector(src1);      // Read source 1
  auto src2_vec = ReadVector(src2);      // Read source 2
  auto dst_vec = ClearVector(dst);       // Clear destination
  auto num_elems = NumVectorElems(src1_vec);
  
  _Pragma("unroll")
  for (std::size_t i = 0; i < num_elems; ++i) {
    auto elem1 = ExtractElement(src1_vec, i);
    auto elem2 = ExtractElement(src2_vec, i);
    auto result = Operation(elem1, elem2);
    dst_vec = InsertElement(dst_vec, i, result);
  }
  
  WriteVector(dst, dst_vec);
  return memory;
}
```

### Immediate Operand Handling

Instructions with immediate operands check for valid ranges:

```
auto op = Read(src3);
if (op >= 32) {
  StopFailure();  // Invalid immediate value
}
```

This ensures undefined behavior is caught and reported during lifting.

**Sources:** [lib/Arch/X86/Semantics/SSE.cpp:200-1000]()

---

# Page: MMX Instructions

# MMX Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/X86/Semantics/MMX.cpp](lib/Arch/X86/Semantics/MMX.cpp)
- [tests/X86/MMX/MISC.S](tests/X86/MMX/MISC.S)
- [tests/X86/MMX/PACKSS.S](tests/X86/MMX/PACKSS.S)
- [tests/X86/MMX/PADD.S](tests/X86/MMX/PADD.S)
- [tests/X86/MMX/PADDU.S](tests/X86/MMX/PADDU.S)
- [tests/X86/MMX/PCMP.S](tests/X86/MMX/PCMP.S)
- [tests/X86/MMX/PMUL.S](tests/X86/MMX/PMUL.S)
- [tests/X86/MMX/PSLL.S](tests/X86/MMX/PSLL.S)
- [tests/X86/MMX/PSRL.S](tests/X86/MMX/PSRL.S)
- [tests/X86/MMX/PSUB.S](tests/X86/MMX/PSUB.S)
- [tests/X86/MMX/PUNPCK.S](tests/X86/MMX/PUNPCK.S)

</details>



## Overview

This document describes the MMX (MultiMedia eXtension) instruction semantic implementations in Remill. MMX instructions perform Single Instruction Multiple Data (SIMD) operations on packed integer data, enabling parallel processing of multiple integer values within a single register. These semantics are defined in [lib/Arch/X86/Semantics/MMX.cpp]() and support MMX registers (64-bit), XMM registers (128-bit), and AVX extensions (256-bit).

For floating-point SIMD operations, see [SSE and AVX Instructions](#4.1.1). For x87 floating-point stack operations, see [X87 FPU Instructions](#4.1.3).

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:1-17]()

## Instruction Categories

MMX instructions are organized into several functional categories based on the operations they perform:

### Arithmetic Instructions

| Category | Instructions | Element Sizes | Description |
|----------|-------------|---------------|-------------|
| **Basic Addition** | `PADDB`, `PADDW`, `PADDD`, `PADDQ` | 8, 16, 32, 64-bit | Packed integer addition without saturation |
| **Saturating Addition** | `PADDSB`, `PADDSW`, `PADDUSB`, `PADDUSW` | 8, 16-bit | Addition with signed/unsigned saturation |
| **Horizontal Addition** | `PHADDW`, `PHADDD`, `PHADDSW` | 16, 32-bit | Add adjacent element pairs |
| **Basic Subtraction** | `PSUBB`, `PSUBW`, `PSUBD`, `PSUBQ` | 8, 16, 32, 64-bit | Packed integer subtraction |
| **Saturating Subtraction** | `PSUBUSB`, `PSUBUSW` | 8, 16-bit | Subtraction with unsigned saturation |
| **Horizontal Subtraction** | `PHSUBW`, `PHSUBD` | 16, 32-bit | Subtract adjacent element pairs |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:188-638]()

### Multiplication and Composite Operations

| Instructions | Element Sizes | Description |
|-------------|---------------|-------------|
| `PMADDWD` | 16→32-bit | Multiply words, add adjacent products to dwords |
| `PMADDUBSW` | 8×8→16-bit | Multiply unsigned/signed bytes, add with saturation |
| `PMULHRSW` | 16-bit | High multiply with rounding and scaling |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:910-1058]()

### Data Unpacking Instructions

| Instructions | Element Sizes | Description |
|-------------|---------------|-------------|
| `PUNPCKHBW`, `PUNPCKHWD`, `PUNPCKHDQ`, `PUNPCKHQDQ` | 8, 16, 32, 64-bit | Unpack and interleave high elements |
| `PUNPCKLBW`, `PUNPCKLWD`, `PUNPCKLDQ`, `PUNPCKLQDQ` | 8, 16, 32, 64-bit | Unpack and interleave low elements |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:21-147]()

### Comparison and Selection

| Instructions | Element Sizes | Description |
|-------------|---------------|-------------|
| `PAVGB`, `PAVGW` | 8, 16-bit | Average of unsigned elements (with rounding) |
| `PMAXSW`, `PMAXUB` | 16-bit signed, 8-bit unsigned | Maximum of elements |
| `PMINSW`, `PMINUB` | 16-bit signed, 8-bit unsigned | Minimum of elements |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:698-906]()

## Implementation Architecture

### Semantic Function Structure

```mermaid
graph TB
    subgraph "Instruction Variants"
        MMX_INST["PADDB mm, mm"]
        XMM_INST["PADDB xmm, xmm"]
        AVX_INST["VPADDB ymm, ymm, ymm"]
        MEM_INST["PADDB xmm, m128"]
    end
    
    subgraph "DEF_ISEL Mappings"
        ISEL_MMX["DEF_ISEL(PADDB_MMXq_MMXq)"]
        ISEL_XMM["DEF_ISEL(PADDB_XMMdq_XMMdq)"]
        ISEL_AVX["DEF_ISEL(VPADDB_YMMqq_YMMqq_YMMqq)"]
        ISEL_MEM["DEF_ISEL(PADDB_XMMdq_MEMdq)"]
    end
    
    subgraph "Template Semantic Function"
        SEM["DEF_SEM(PADDB, D dst, S1 src1, S2 src2)"]
        READ["UReadV8(src1), UReadV8(src2)"]
        COMPUTE["UAddV8(lhs_vec, rhs_vec)"]
        WRITE["UWriteV8(dst, dst_vec)"]
    end
    
    subgraph "Operand Type Templates"
        V64["V64W, V64, V64"]
        V128["V128W, V128, V128"]
        V256["VV256W, V256, V256"]
        MV128["V128W, V128, MV128"]
    end
    
    MMX_INST --> ISEL_MMX
    XMM_INST --> ISEL_XMM
    AVX_INST --> ISEL_AVX
    MEM_INST --> ISEL_MEM
    
    ISEL_MMX --> V64
    ISEL_XMM --> V128
    ISEL_AVX --> V256
    ISEL_MEM --> MV128
    
    V64 --> SEM
    V128 --> SEM
    V256 --> SEM
    MV128 --> SEM
    
    SEM --> READ
    READ --> COMPUTE
    COMPUTE --> WRITE
```

**Diagram: MMX Instruction Lifting Pipeline** - Shows how instruction variants map through `DEF_ISEL` to templated semantic functions with type-specific operands.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:226-264]()

### Operand Type System

MMX semantic functions use a template-based design to support multiple register sizes and memory operands:

| Operand Type | Description | Register Size | Usage |
|-------------|-------------|---------------|-------|
| `V64` / `V64W` | MMX register read/write | 64-bit | `mm0`-`mm7` |
| `V128` / `V128W` | XMM register read/write | 128-bit | `xmm0`-`xmm15` |
| `V256` / `V256W` | YMM register read/write | 256-bit | `ymm0`-`ymm15` (AVX) |
| `VV128W` / `VV256W` | AVX destination operand | 128/256-bit | Three-operand AVX encoding |
| `MV32` / `MV64` / `MV128` / `MV256` | Memory operand | 32-256 bits | Memory load operations |

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:151-186]()

## Key Semantic Patterns

### Vector Element Operations

MMX semantics use element-wise processing with loop unrolling. The basic pattern is:

```mermaid
graph LR
    subgraph "Vector Processing Pattern"
        READ["Read Vectors<br/>UReadV8/SReadV8/etc"]
        CLEAR["Clear Destination<br/>UClearV8/SClearV8"]
        LOOP["Loop Over Elements<br/>_Pragma('unroll')"]
        EXTRACT["Extract Elements<br/>UExtractV8/SExtractV8"]
        COMPUTE["Compute Result<br/>UAdd/SSub/etc"]
        INSERT["Insert Result<br/>UInsertV8/SInsertV8"]
        WRITE["Write Vector<br/>UWriteV8/SWriteV8"]
    end
    
    READ --> CLEAR
    CLEAR --> LOOP
    LOOP --> EXTRACT
    EXTRACT --> COMPUTE
    COMPUTE --> INSERT
    INSERT --> LOOP
    LOOP --> WRITE
```

**Diagram: Vector Element Processing Loop** - Standard pattern for element-wise operations in MMX semantics.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:192-204]()

### Saturation Arithmetic

Saturation arithmetic prevents overflow/underflow by clamping results to the representable range:

#### Signed Saturation (PADDSB, PADDSW)

The implementation uses a multi-step process:

```mermaid
graph TB
    INPUT["Input: v1, v2"]
    EXTEND["Sign-extend to larger type"]
    ADD["Compute sum"]
    MAX_LIMIT["Compare with max value<br/>Maximize(v1)"]
    MIN_LIMIT["Compare with min value<br/>Minimize(v1)"]
    CLAMP["Clamp to valid range"]
    TRUNC["Truncate to result size"]
    OUTPUT["Output: saturated result"]
    
    INPUT --> EXTEND
    EXTEND --> ADD
    ADD --> MAX_LIMIT
    MAX_LIMIT --> CLAMP
    ADD --> MIN_LIMIT
    MIN_LIMIT --> CLAMP
    CLAMP --> TRUNC
    TRUNC --> OUTPUT
```

**Diagram: Signed Saturation Process** - Shows the clamping logic for signed saturation arithmetic.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:284-328]()

Example implementation from `PADDSB`:

```cpp
auto max = SExt(Maximize(v1));
auto min = SExt(Minimize(v1));
auto sum = SAdd(SExt(v1), SExt(v2));
auto upper_limit = Select(SCmpLt(sum, max), sum, max);
auto lower_limit = Select(SCmpGte(sum, min), sum, min);
sum = Select(SCmpLt(sum, decltype(sum)(0)), lower_limit, upper_limit);
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:295-300]()

#### Unsigned Saturation (PADDUSB, PADDUSW)

Unsigned saturation is simpler, checking only for overflow:

```cpp
uint8_t v_sum = v1 + v2;
v_sum = Select(v_sum < v1, static_cast<uint8_t>(-1), v_sum);
```

If the sum wraps around (becomes less than the first operand), it saturates to the maximum value (`-1` = all bits set).

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:362-367]()

### Horizontal Operations

Horizontal operations (PHADD*, PHSUB*) process adjacent elements within the same vector:

```mermaid
graph TB
    subgraph "Input Vectors"
        SRC1["src1: [a0 a1 a2 a3 a4 a5 a6 a7]"]
        SRC2["src2: [b0 b1 b2 b3 b4 b5 b6 b7]"]
    end
    
    subgraph "PHADDW Operation"
        OP1["a0+a1"]
        OP2["a2+a3"]
        OP3["a4+a5"]
        OP4["a6+a7"]
        OP5["b0+b1"]
        OP6["b2+b3"]
        OP7["b4+b5"]
        OP8["b6+b7"]
    end
    
    subgraph "Result"
        DST["dst: [a0+a1 a2+a3 a4+a5 a6+a7<br/>     b0+b1 b2+b3 b4+b5 b6+b7]"]
    end
    
    SRC1 --> OP1
    SRC1 --> OP2
    SRC1 --> OP3
    SRC1 --> OP4
    SRC2 --> OP5
    SRC2 --> OP6
    SRC2 --> OP7
    SRC2 --> OP8
    
    OP1 --> DST
    OP2 --> DST
    OP3 --> DST
    OP4 --> DST
    OP5 --> DST
    OP6 --> DST
    OP7 --> DST
    OP8 --> DST
```

**Diagram: Horizontal Addition Layout** - Adjacent elements from both source vectors are added and concatenated.

The implementation processes elements in pairs and handles AVX 256-bit operations by treating them as two independent 128-bit halves:

```cpp
auto vec_count = NumVectorElems(lhs_vec);
auto tmp_vec_count = vec_count;
if (vec_count == 16) {  // AVX 256-bit has 16 words
    tmp_vec_count /= 2;  // Process as two 128-bit halves
}
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:414-447](), [lib/Arch/X86/Semantics/MMX.cpp:426-429]()

### Data Unpacking

Unpacking instructions interleave elements from two source operands:

```mermaid
graph TB
    subgraph "PUNPCKLBW - Low Unpack"
        SRC1_L["src1: [a0 a1 a2 a3 a4 a5 a6 a7]"]
        SRC2_L["src2: [b0 b1 b2 b3 b4 b5 b6 b7]"]
        DST_L["dst: [a0 b0 a1 b1 a2 b2 a3 b3]"]
    end
    
    subgraph "PUNPCKHBW - High Unpack"
        SRC1_H["src1: [a0 a1 a2 a3 a4 a5 a6 a7]"]
        SRC2_H["src2: [b0 b1 b2 b3 b4 b5 b6 b7]"]
        DST_H["dst: [a4 b4 a5 b5 a6 b6 a7 b7]"]
    end
    
    SRC1_L -.low half.-> DST_L
    SRC2_L -.low half.-> DST_L
    
    SRC1_H -.high half.-> DST_H
    SRC2_H -.high half.-> DST_H
```

**Diagram: Unpacking Operations** - Low unpack interleaves the lower halves, high unpack interleaves the upper halves.

The `PUNPCKL*` variants interleave starting from index 0:

```cpp
for (size_t i = 0, j = 0; i < (num_elems / 2); ++i, j += 2) {
    dst_vec = UInsertV8(dst_vec, j, UExtractV8(src1_vec, i));
    dst_vec = UInsertV8(dst_vec, j + 1, UExtractV8(src2_vec, i));
}
```

The `PUNPCKH*` variants interleave from the high half:

```cpp
for (size_t i = 0, j = num_elems; i < (num_elems / 2); ++i, j -= 2) {
    dst_vec = UInsertV8(dst_vec, j - 1, UExtractV8(src2_vec, (num_elems - 1) - i));
    dst_vec = UInsertV8(dst_vec, j - 2, UExtractV8(src1_vec, (num_elems - 1) - i));
}
```

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:90-102](), [lib/Arch/X86/Semantics/MMX.cpp:22-36]()

## AVX Extensions

MMX instructions have AVX variants that use non-destructive three-operand encoding:

| Encoding | Example | Description |
|----------|---------|-------------|
| **Legacy MMX** | `paddb mm0, mm1` | Two-operand, modifies destination |
| **SSE** | `paddb xmm0, xmm1` | Two-operand, modifies destination |
| **AVX** | `vpaddb xmm0, xmm1, xmm2` | Three-operand, preserves both sources |

AVX variants are conditionally compiled with `IF_AVX()` macro:

```cpp
IF_AVX(DEF_ISEL(VPADDB_XMMdq_XMMdq_XMMdq) = PADDB<VV128W, V128, V128>;)
IF_AVX(DEF_ISEL(VPADDB_YMMqq_YMMqq_YMMqq) = PADDB<VV256W, V256, V256>;)
```

The `VV128W` and `VV256W` operand types indicate the AVX three-operand destination encoding.

**Sources:** [lib/Arch/X86/Semantics/MMX.cpp:231-234]()

## Test Coverage

MMX instruction semantics are extensively tested in the [tests/X86/MMX/]() directory:

| Test File | Instructions Covered |
|-----------|---------------------|
| `PADD.S` | `PADDB`, `PADDW`, `PADDD`, `PADDQ`, `PADDSB`, `PADDSW`, `PHADDW`, `PHADDD`, `PHADDSW` |
| `PSUB.S` | `PSUBB`, `PSUBW`, `PSUBD`, `PSUBQ`, `PSUBUSB`, `PSUBUSW`, `PHSUBW`, `PHSUBD` |
| `PADDU.S` | `PADDUSB`, `PADDUSW` with multiple register combinations |
| `PMUL.S` | `PMADDUBSW`, `PMADDWD`, `PMULUDQ`, `PMULLW`, `PMULHW`, `PMULHUW`, `PMULHRSW` |
| `PUNPCK.S` | All `PUNPCKH*` and `PUNPCKL*` variants |
| `PSLL.S` | `PSLLW`, `PSLLD`, `PSLLQ` (logical left shift) |
| `PSRL.S` | `PSRLW`, `PSRLD`, `PSRLQ` (logical right shift), `PSRAW`, `PSRAD` (arithmetic right shift) |
| `PCMP.S` | `PCMPEQB/W/D/Q`, `PCMPGTB/W/D/Q` (compare equal, greater than) |
| `MISC.S` | `PAVGB/W`, `PABSB/W/D`, `PMAX*/PMIN*`, `PALIGNR`, `MASKMOVQ` |
| `PACKSS.S` | `PACKSSWB`, `PACKSSDW` (pack with signed saturation) |

Tests use the `TEST_BEGIN_64` / `TEST_END_64` macros and `TEST_INPUTS_MMX_2()` for input generation.

**Sources:** [tests/X86/MMX/PADD.S:1-540](), [tests/X86/MMX/PSUB.S:1-282](), [tests/X86/MMX/PADDU.S:1-318]()

---

# Page: X87 FPU Instructions

# X87 FPU Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/X86/Semantics/SSE.cpp](lib/Arch/X86/Semantics/SSE.cpp)
- [lib/Arch/X86/Semantics/X87.cpp](lib/Arch/X86/Semantics/X87.cpp)
- [tests/X86/CONVERT/CVTSD2SI.S](tests/X86/CONVERT/CVTSD2SI.S)
- [tests/X86/CONVERT/CVTSS2SI.S](tests/X86/CONVERT/CVTSS2SI.S)
- [tests/X86/MMX/POR.S](tests/X86/MMX/POR.S)
- [tests/X86/SSE/ADDSUB.S](tests/X86/SSE/ADDSUB.S)
- [tests/X86/SSE/MOVDDUP.S](tests/X86/SSE/MOVDDUP.S)
- [tests/X86/SSE/MOVSHDUP.S](tests/X86/SSE/MOVSHDUP.S)
- [tests/X86/SSE/MOVSLDUP.S](tests/X86/SSE/MOVSLDUP.S)
- [tests/X86/SSE/PMOVSX.S](tests/X86/SSE/PMOVSX.S)
- [tests/X86/SSE/PMOVZX.S](tests/X86/SSE/PMOVZX.S)
- [tests/X86/X87/FADD.S](tests/X86/X87/FADD.S)
- [tests/X86/X87/FCOM.S](tests/X86/X87/FCOM.S)
- [tests/X86/X87/MISC.S](tests/X86/X87/MISC.S)

</details>



## Purpose and Scope

This document describes the implementation of X87 FPU (Floating-Point Unit) instruction semantics in Remill. The X87 FPU is the legacy floating-point coprocessor architecture for x86 processors, operating on a stack-based register model with eight 80-bit floating-point registers.

This page covers X87-specific instructions and their semantic implementations. For general X86 instruction semantics, see [X86 Instruction Semantics](#4.1). For SSE/AVX floating-point instructions that operate on XMM/YMM registers, see [SSE and AVX Instructions](#4.1.1).

---

## X87 Stack Architecture

The X87 FPU uses a stack-based architecture with eight 80-bit registers (ST0-ST7), where ST0 is the top of stack. The stack operates in a circular fashion, and operations typically work on ST0 and other stack elements.

### Stack Register Model

```mermaid
graph TB
    subgraph "X87 Register Stack"
        ST0["ST(0) - Top of Stack<br/>80-bit float80_t"]
        ST1["ST(1)<br/>80-bit float80_t"]
        ST2["ST(2)<br/>80-bit float80_t"]
        ST3["ST(3)<br/>80-bit float80_t"]
        ST4["ST(4)<br/>80-bit float80_t"]
        ST5["ST(5)<br/>80-bit float80_t"]
        ST6["ST(6)<br/>80-bit float80_t"]
        ST7["ST(7)<br/>80-bit float80_t"]
    end
    
    subgraph "FPU State Structure"
        TOP["state.x87.fxsave.swd.top<br/>(3-bit stack pointer)"]
        STATUS["state.sw<br/>(status word flags)"]
        CONTROL["state.x87.fxsave.cwd<br/>(control word)"]
        TAG["state.x87.fxsave.ftw<br/>(tag word)"]
    end
    
    subgraph "Stack Operations"
        PUSH["PUSH_X87_STACK(x)<br/>Decrements TOP<br/>Shifts registers"]
        POP["POP_X87_STACK()<br/>Increments TOP<br/>Shifts registers"]
    end
    
    ST0 --> PUSH
    ST0 --> POP
    TOP --> PUSH
    TOP --> POP
    PUSH --> ST0
    POP --> ST0
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:20-52]()

---

## Stack Manipulation Macros

The implementation uses two fundamental macros for stack operations:

### PUSH_X87_STACK Macro

The `PUSH_X87_STACK(x)` macro performs the following operations:
1. Rotates all stack registers (ST7 ← ST6 ← ... ← ST1 ← ST0)
2. Writes the new value to ST0
3. Decrements the stack top pointer modulo 8

### POP_X87_STACK Macro

The `POP_X87_STACK()` macro performs:
1. Saves the current ST0 value
2. Rotates all stack registers (ST0 ← ST1 ← ... ← ST6 ← ST7)
3. Increments the stack top pointer modulo 8
4. Returns the saved value

```mermaid
sequenceDiagram
    participant Code as "Instruction"
    participant Macro as "PUSH/POP Macro"
    participant Stack as "state.st.elems[]"
    participant TOP as "state.x87.fxsave.swd.top"
    
    Code->>Macro: PUSH_X87_STACK(value)
    Macro->>Stack: Rotate ST7←ST6←...←ST0
    Macro->>Stack: Write value to ST0
    Macro->>TOP: (top + 7) % 8
    
    Code->>Macro: POP_X87_STACK()
    Macro->>Stack: Save ST0
    Macro->>Stack: Rotate ST0←ST1←...←ST7
    Macro->>TOP: (top + 9) % 8
    Macro-->>Code: Return saved value
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:20-52]()

---

## Instruction Categories

### Load and Store Operations

X87 load operations push values onto the FPU stack, while store operations write values from the stack to memory or registers.

| Instruction | Description | Semantic Function | Source Type |
|------------|-------------|-------------------|-------------|
| `FLD` | Load floating-point | `FLD`, `FLDmem`, `FLDfromstack` | float32, float64, float80, ST(i) |
| `FILD` | Load integer | `FILD` | int16, int32, int64 |
| `FBLD` | Load BCD | `FBLD` | 80-bit BCD |
| `FST` | Store floating-point | `FST`, `FSTmem` | float32, float64, ST(i) |
| `FSTP` | Store and pop | `FSTP`, `FSTPmem` | float32, float64, float80, ST(i) |
| `FIST` | Store integer | `FISTm16`, `FISTm32` | int16, int32 |
| `FISTP` | Store integer and pop | `FISTPm16`, `FISTPm32`, `FISTPm64` | int16, int32, int64 |
| `FISTTP` | Store integer (truncate) and pop | `FISTTPm16`, `FISTTPm32`, `FISTTPm64` | int16, int32, int64 |
| `FBSTP` | Store BCD and pop | `FBSTP` | 80-bit BCD |

#### Load Constant Instructions

The X87 provides instructions to push mathematical constants:

| Instruction | Constant | Value |
|------------|----------|-------|
| `FLD1` | +1.0 | `DoFLD1` |
| `FLDZ` | +0.0 | `DoFLDZ` |
| `FLDPI` | π | `DoFLDPI` |
| `FLDL2E` | log₂(e) | `DoFLDL2E` |
| `FLDL2T` | log₂(10) | `DoFLDL2T` |
| `FLDLG2` | log₁₀(2) | `DoFLDLG2` |
| `FLDLN2` | ln(2) | `DoFLDLN2` |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:76-210](), [lib/Arch/X86/Semantics/X87.cpp:426-444](), [lib/Arch/X86/Semantics/X87.cpp:726-902]()

---

### Arithmetic Operations

X87 arithmetic instructions operate on the FPU stack, typically using ST0 as one operand.

```mermaid
graph TB
    subgraph "Arithmetic Instruction Flow"
        OP["Arithmetic Instruction<br/>(FADD, FSUB, FMUL, FDIV)"]
        SRC1["Source 1<br/>(ST0 or ST(i))"]
        SRC2["Source 2<br/>(ST(i), memory, or integer)"]
        CHECKED["CheckedFloatBinOp()<br/>(Exception handling)"]
        RESULT["Result written to destination"]
        STATE["Update state.sw flags<br/>(exception bits)"]
    end
    
    OP --> SRC1
    OP --> SRC2
    SRC1 --> CHECKED
    SRC2 --> CHECKED
    CHECKED --> STATE
    CHECKED --> RESULT
```

#### Basic Arithmetic

| Operation | Template | Variants | ISEL Mappings |
|-----------|----------|----------|---------------|
| Addition | `FADD`, `FADDmem`, `FADDP`, `FIADD` | ST(0)±mem, ST(i)±ST(0), with/without pop, integer | `FADD_ST0_MEMmem32real`, `FADD_ST0_X87`, `FADDP_X87_ST0`, `FIADD_ST0_MEMmem32int` |
| Subtraction | `FSUB`, `FSUBmem`, `FSUBP`, `FISUB`, `FSUBR`, `FSUBRmem`, `FSUBRP`, `FISUBR` | Forward and reverse | `FSUB_ST0_MEMmem32real`, `FSUBR_ST0_X87`, `FSUBP_X87_ST0` |
| Multiplication | `FMUL`, `FMULmem`, `FMULP`, `FIMUL` | ST(0)×mem, ST(i)×ST(0) | `FMUL_ST0_MEMmem32real`, `FMUL_X87_ST0`, `FMULP_X87_ST0` |
| Division | `FDIV`, `FDIVmem`, `FDIVP`, `FIDIV`, `FDIVR`, `FDIVRmem`, `FDIVRP`, `FIDIVR` | Forward and reverse | `FDIV_ST0_MEMmem32real`, `FDIVR_X87_ST0`, `FDIVP_X87_ST0` |

The "R" variants (reverse) swap the operand order: `FSUBR` computes `src2 - src1` instead of `src1 - src2`.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:461-724]()

---

### Transcendental Functions

X87 provides hardware support for common mathematical functions:

```mermaid
graph LR
    subgraph "Transcendental Function Implementation"
        INPUT["ST(0) input"]
        CHECK["Check for special values<br/>(NaN, Infinity, Denormal)"]
        COMPUTE["Compute function<br/>(FSin80, FCos80, etc.)"]
        FLAGS["Update exception flags<br/>(state.sw.ie, pe, de)"]
        RESULT["Write to ST(0)"]
    end
    
    INPUT --> CHECK
    CHECK --> COMPUTE
    COMPUTE --> FLAGS
    FLAGS --> RESULT
```

#### Trigonometric Functions

| Instruction | Description | Semantic Function | Stack Effect |
|-------------|-------------|-------------------|--------------|
| `FSIN` | Sine | `DoFSIN` | ST(0) ← sin(ST(0)) |
| `FCOS` | Cosine | `DoFCOS` | ST(0) ← cos(ST(0)) |
| `FSINCOS` | Sine and cosine | `DoFSINCOS` | ST(0) ← sin(old ST(0)), push cos(old ST(0)) |
| `FPTAN` | Partial tangent | `DoFPTAN` | ST(0) ← tan(ST(0)), push 1.0 |
| `FPATAN` | Partial arctangent | `DoFPATAN` | ST(1) ← atan(ST(1)/ST(0)), pop |

#### Other Mathematical Functions

| Instruction | Description | Semantic Function | Operation |
|-------------|-------------|-------------------|-----------|
| `FSQRT` | Square root | `DoFSQRT` | ST(0) ← √(ST(0)) |
| `FABS` | Absolute value | `DoFABS` | ST(0) ← \|ST(0)\| |
| `FCHS` | Change sign | `DoFCHS` | ST(0) ← -ST(0) |
| `FRNDINT` | Round to integer | (via test) | ST(0) ← round(ST(0)) |
| `FSCALE` | Scale by power of 2 | `DoFSCALE` | ST(0) ← ST(0) × 2^⌊ST(1)⌋ |
| `F2XM1` | 2^x - 1 | `DoF2XM1` | ST(0) ← 2^ST(0) - 1 |
| `FYL2X` | y × log₂(x) | (via test) | ST(1) ← ST(1) × log₂(ST(0)), pop |
| `FYL2XP1` | y × log₂(x+1) | (via test) | ST(1) ← ST(1) × log₂(ST(0)+1), pop |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:212-364](), [lib/Arch/X86/Semantics/X87.cpp:450-460](), [tests/X86/X87/MISC.S:78-337]()

---

### Remainder Operations

| Instruction | Description | Semantic Function | Operation |
|-------------|-------------|-------------------|-----------|
| `FPREM` | Partial remainder (C-style) | `DoFPREM` | ST(0) ← remainder(ST(0), ST(1)) using fmod |
| `FPREM1` | IEEE partial remainder | `DoFPREM1` | ST(0) ← remainder(ST(0), ST(1)) using IEEE remainder |

Both instructions update condition code bits (C0, C1, C2, C3) with quotient information.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:366-395](), [tests/X86/X87/MISC.S:131-161]()

---

### Comparison Operations

X87 comparison instructions compare ST(0) with another operand and set status flags.

```mermaid
graph TB
    subgraph "Comparison Instruction Types"
        FCOM["FCOM family<br/>Sets FPU status word"]
        FCOMI["FCOMI family<br/>Sets EFLAGS"]
        FTST["FTST<br/>Compare with 0.0"]
        FXAM["FXAM<br/>Examine value type"]
    end
    
    subgraph "Flag Updates"
        FPU_FLAGS["FPU Status Word<br/>(C0, C1, C2, C3)"]
        EFLAGS["EFLAGS<br/>(ZF, PF, CF)"]
    end
    
    FCOM --> FPU_FLAGS
    FCOMI --> EFLAGS
    FTST --> FPU_FLAGS
    FXAM --> FPU_FLAGS
```

#### FCOM Family

| Instruction | Description | Semantic Function | Effect |
|-------------|-------------|-------------------|--------|
| `FCOM` | Compare | `FCOM` | Compare ST(0) with ST(i) or memory |
| `FCOMP` | Compare and pop | `FCOMP` | Compare then pop stack |
| `FCOMPP` | Compare and pop twice | `FCOMPP` | Compare ST(0) with ST(1), pop twice |
| `FUCOM` | Unordered compare | Similar to FCOM | Like FCOM but quieter NaN handling |
| `FUCOMP` | Unordered compare and pop | Similar to FCOMP | Like FCOMP with quiet NaN |
| `FUCOMPP` | Unordered compare and pop twice | Similar to FCOMPP | Like FCOMPP with quiet NaN |

#### FCOMI Family (Pentium Pro+)

These instructions write comparison results directly to EFLAGS:

| Instruction | Description | Effect |
|-------------|-------------|--------|
| `FCOMI` | Compare and set EFLAGS | Compare ST(0) with ST(i), set ZF/PF/CF |
| `FCOMIP` | Compare, set EFLAGS, and pop | Like FCOMI then pop |
| `FUCOMI` | Unordered compare and set EFLAGS | Like FCOMI with quiet NaN |
| `FUCOMIP` | Unordered compare, set EFLAGS, and pop | Like FUCOMI then pop |

#### Other Comparison Operations

| Instruction | Description | Semantic Function |
|-------------|-------------|-------------------|
| `FTST` | Test (compare with 0.0) | (via test file) |
| `FXAM` | Examine ST(0) | (via test file) |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:987-1089](), [tests/X86/X87/FCOM.S:1-101](), [tests/X86/X87/MISC.S:233-305]()

---

### Stack Management Operations

| Instruction | Description | Semantic Function | Effect |
|-------------|-------------|-------------------|--------|
| `FXCH` | Exchange registers | `FXCH` | Swap ST(0) and ST(i) |
| `FINCSTP` | Increment stack pointer | `DoFINCSTP` | Equivalent to POP without reading |
| `FDECSTP` | Decrement stack pointer | `DoFDECSTP` | Equivalent to PUSH without writing |
| `FFREE` | Free register | (via test) | Mark register as empty |
| `FFREEP` | Free register and pop | (via test) | Mark register empty and pop |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:871-902](), [lib/Arch/X86/Semantics/X87.cpp:969-1004](), [tests/X86/X87/MISC.S:29-38]()

---

### State Management Operations

```mermaid
graph TB
    subgraph "FPU State Management"
        FNOP["FNOP<br/>No operation"]
        FWAIT["FWAIT<br/>Wait for FPU"]
        FNCLEX["FNCLEX<br/>Clear exceptions"]
        FINIT["FINIT<br/>Initialize FPU"]
    end
    
    subgraph "State Effects"
        EXCEPTION["Clear exception flags<br/>(state.sw.ie, de, ze, etc.)"]
        CONDITION["Clear condition codes<br/>(state.sw.c0, c1, c2, c3)"]
        WAIT["Check pending exceptions<br/>(__remill_fpu_exception_test)"]
    end
    
    FWAIT --> WAIT
    FNCLEX --> EXCEPTION
    FNCLEX --> CONDITION
    FNOP --> |"No state change"| FNOP
```

| Instruction | Description | Semantic Function | Effect |
|-------------|-------------|-------------------|--------|
| `FNOP` | No operation | `FPU_NOP` | Sets IP/OP only |
| `FWAIT` | Wait for FPU | `DoFWAIT` | Clears any detected exceptions |
| `FNCLEX` | Clear exceptions (no wait) | `DoFNCLEX` | Clears all exception flags and condition codes |
| `FCLEX` | Clear exceptions (with wait) | FWAIT + FNCLEX | Wait then clear exceptions |

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:397-423](), [lib/Arch/X86/Semantics/X87.cpp:445-448](), [tests/X86/X87/MISC.S:24-48]()

---

## Implementation Details

### Semantic Definition Macros

The X87 implementation uses specialized macros for defining instruction semantics:

#### DEF_FPU_SEM Macro

```cpp
#define DEF_FPU_SEM(name, ...) DEF_SEM(name, ##__VA_ARGS__, PC pc, I16 fop)
```

This macro extends `DEF_SEM` to automatically include:
- `PC pc` - Program counter for the current instruction
- `I16 fop` - FPU opcode (11-bit value for FPU instruction pointer tracking)

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:73]()

#### FPU State Update Macros

```cpp
#define SetFPUIpOp() \
  do { \
    state.x87.fxsave.fop = Read(fop); \
    IF_32BIT(state.x87.fxsave32.ip = Read(pc);) \
    IF_32BIT(state.x87.fxsave32.cs.flat = state.seg.cs.flat;) \
    IF_64BIT(state.x87.fxsave64.ip = Read(pc);) \
  } while (false)

#define SetFPUDp(mem) \
  do { \
    IF_32BIT(state.x87.fxsave32.dp = AddressOf(mem);) \
    IF_32BIT(state.x87.fxsave32.ds.flat = state.seg.ds.flat;) \
    IF_64BIT(state.x87.fxsave64.dp = AddressOf(mem);) \
  } while (false)
```

These macros maintain FPU state compatibility with the FXSAVE/FXRSTOR instruction format by tracking:
- Last instruction pointer (IP) and opcode (FOP)
- Last data pointer (DP) for memory operands
- Segment selectors (32-bit mode only)

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:56-71]()

---

### Exception Handling

X87 operations update status word exception flags in `state.sw`:

| Flag | Bit | Meaning | Set By |
|------|-----|---------|--------|
| `ie` | Invalid Exception | Invalid operation (NaN, ∞, etc.) | Most operations on special values |
| `de` | Denormal Exception | Denormalized operand | Load operations |
| `ze` | Zero Divide Exception | Division by zero | Division operations |
| `oe` | Overflow Exception | Result too large | Arithmetic operations |
| `ue` | Underflow Exception | Result too small | Arithmetic operations |
| `pe` | Precision Exception | Inexact result | Rounding operations |

```mermaid
graph TB
    subgraph "Exception Detection Flow"
        INPUT["Input operands"]
        CHECK_NAN["IsSignalingNaN()<br/>IsInfinite()<br/>IsDenormal()"]
        CHECK_RESULT["Check result properties<br/>(overflow, precision)"]
        OPERATION["CheckedFloatBinOp() or<br/>CheckedFloatUnaryOp()"]
        FLAGS["Update state.sw flags"]
        RESULT["Return result"]
    end
    
    INPUT --> CHECK_NAN
    CHECK_NAN --> OPERATION
    OPERATION --> CHECK_RESULT
    CHECK_RESULT --> FLAGS
    FLAGS --> RESULT
```

Example from `DoFSQRT`:

```cpp
state.sw.ie |= IsSignalingNaN(st0) | IsNegative(st0);
state.sw.de |= IsDenormal(st0);
auto res = CheckedFloatUnaryOp(state, FSqrt80, st0);
if (!IsNaN(res)) {
  state.sw.pe = IsImprecise(res);
}
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:309-327](), [lib/Arch/X86/Semantics/X87.cpp:240-263]()

---

### Type Conversion Helpers

The implementation provides helper functions for integer conversions:

#### ConvertToInt Helper

Used by `FIST` and `FISTP` instructions to convert from float80 to integer:

```mermaid
sequenceDiagram
    participant INST as "FIST/FISTP"
    participant HELPER as "ConvertToInt()"
    participant ROUND as "FRoundUsingMode80()"
    participant CAST as "Casting function"
    participant CHECK as "CheckedFloatUnaryOp()"
    participant FLAGS as "Exception Flags"
    
    INST->>HELPER: Input float80_t
    HELPER->>ROUND: Round using current mode
    ROUND-->>HELPER: Rounded value
    HELPER->>CAST: Cast to integer type
    HELPER->>CHECK: Validate conversion
    CHECK->>FLAGS: Set ie/pe if needed
    HELPER-->>INST: Integer result
```

The function checks:
1. Whether the conversion is representable in the target integer type
2. Whether precision was lost during rounding
3. Whether the input was infinity or NaN

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:806-830](), [lib/Arch/X86/Semantics/X87.cpp:832-869]()

#### TruncateToInt Helper

Used by `FISTTP` instructions to convert with truncation (round toward zero):

Similar to `ConvertToInt` but uses `FTruncTowardZero80()` instead of `FRoundUsingMode80()`.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:906-931](), [lib/Arch/X86/Semantics/X87.cpp:933-967]()

---

### BCD Operations

The X87 FPU supports packed Binary-Coded Decimal (BCD) format:

#### FBLD - Load BCD

Decodes an 80-bit packed BCD value into a float80_t:

```cpp
native_float80_t val = 0.0;  // Decoded BCD value
native_float80_t mag = 1.0;  // Magnitude of decimal position

// Iterate through pairs of digits, encoded as bytes
for (addr_t i = 0; i < sizeof(src1_bcd.digit_pairs); i++) {
  auto b = src1_bcd.digit_pairs[i].u8;
  auto lo = b & 0xf;
  auto hi = b >> 4;
  
  // Accumulate positional decimal value
  val += static_cast<native_float80_t>(lo) * mag;
  mag *= 10.0;
  val += static_cast<native_float80_t>(hi) * mag;
  mag *= 10.0;
}

if (src1_bcd.is_negative) {
  val = -val;
}
```

#### FBSTP - Store BCD

Encodes a float80_t into an 80-bit packed BCD value:

```cpp
auto rounded = FRoundUsingMode(read);
auto rounded_abs = FAbs(rounded);

// Range check: max BCD value is 999999999999999999
constexpr native_float80_t max_bcd80_float = 1e18 - 65;
auto out_of_range = rounded_abs > max_bcd80_float;

// Encode as packed BCD
for (uint64_t i = 0; i < sizeof(out_bcd.digit_pairs); i++) {
  out_bcd.digit_pairs[i].pair.lsd = static_cast<uint8_t>(casted % 10);
  casted /= 10;
  out_bcd.digit_pairs[i].pair.msd = static_cast<uint8_t>(casted % 10);
  casted /= 10;
}
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:76-108](), [lib/Arch/X86/Semantics/X87.cpp:727-775]()

---

## FPU State Structure Mapping

```mermaid
graph TB
    subgraph "State Structure"
        STATE["State"]
        ST["state.st.elems[8]<br/>(float80_t registers)"]
        X87["state.x87"]
        SW["state.sw<br/>(status word)"]
    end
    
    subgraph "FPU Status Word (state.sw)"
        IE["ie - Invalid Exception"]
        DE["de - Denormal Exception"]
        ZE["ze - Zero Divide"]
        OE["oe - Overflow"]
        UE["ue - Underflow"]
        PE["pe - Precision"]
        C0["c0 - Condition Code 0"]
        C1["c1 - Condition Code 1"]
        C2["c2 - Condition Code 2"]
        C3["c3 - Condition Code 3"]
    end
    
    subgraph "FXSAVE Structure (state.x87.fxsave)"
        CWD["cwd - Control Word"]
        SWD["swd - Status Word<br/>swd.top (stack pointer)"]
        FTW["ftw - Tag Word"]
        FOP["fop - Last Opcode"]
        IP32["fxsave32.ip/cs (32-bit)"]
        DP32["fxsave32.dp/ds (32-bit)"]
        IP64["fxsave64.ip (64-bit)"]
        DP64["fxsave64.dp (64-bit)"]
    end
    
    STATE --> ST
    STATE --> X87
    STATE --> SW
    X87 --> CWD
    X87 --> SWD
    X87 --> FTW
    X87 --> FOP
    X87 --> IP32
    X87 --> DP32
    X87 --> IP64
    X87 --> DP64
    SW --> IE
    SW --> DE
    SW --> C0
    SW --> C1
    SW --> C2
    SW --> C3
```

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:56-71]()

---

## Testing Framework

X87 instruction tests are organized by functional category:

### Test File Organization

| File | Purpose | Key Instructions Tested |
|------|---------|------------------------|
| `tests/X86/X87/MISC.S` | General operations | FABS, FCHS, FCOS, FSIN, FSQRT, FPREM, FSCALE, F2XM1, FXAM, FTST |
| `tests/X86/X87/FCOM.S` | Comparison operations | FCOM, FCOMP, FCOMPP, FCOMI, FCOMIP |
| `tests/X86/X87/FADD.S` | Addition operations | FADD, FADDP, FIADD |

### Test Input Patterns

Tests use special floating-point values to verify edge case handling:

```cpp
#define SNAN_32 0x7fbfffff  // Signaling NaN (32-bit)
#define SNAN_64 0x7ff0000000000001  // Signaling NaN (64-bit)
#define QNAN_32 0x7fffffff  // Quiet NaN (32-bit)
#define QNAN_64 0x7ff8000000000001  // Quiet NaN (64-bit)

TEST_INPUTS(
    QNAN_64,
    SNAN_64,
    0x7ff0000000000000,  // +inf
    0xfff0000000000000,  // -inf
    0x3fe0000000000000,  // 0.5
    0xbfe0000000000000   // -0.5
)
```

### Test Execution Pattern

Example test structure for FADD:

```asm
TEST_BEGIN_64(FADDst1, 2)
TEST_INPUTS(TEST_INPUTS_MMX_QWORD)
    push ARG1_64           ; Load first operand
    fld QWORD PTR [rsp]    ; Push onto FPU stack (ST0)
    push ARG2_64           ; Load second operand
    fld QWORD PTR [rsp]    ; Push onto FPU stack (now ST0, previous is ST1)
    fadd st(1)             ; Add ST0 and ST1, result in ST0
TEST_END_64
```

**Sources:** [tests/X86/X87/MISC.S:1-338](), [tests/X86/X87/FCOM.S:1-101](), [tests/X86/X87/FADD.S:1-75]()

---

## Instruction Selection (ISEL) Mappings

The semantic functions are connected to specific instruction encodings through `DEF_ISEL` macros:

### Example ISEL Mappings

```cpp
// Load instructions
DEF_ISEL(FILD_ST0_MEMmem16int) = FILD<M16>;
DEF_ISEL(FILD_ST0_MEMmem32int) = FILD<M32>;
DEF_ISEL(FILD_ST0_MEMm64int) = FILD<M64>;

DEF_ISEL(FLD_ST0_MEMmem32real) = FLDmem<MF32>;
DEF_ISEL(FLD_ST0_X87) = FLDfromstack;
DEF_ISEL(FLD_ST0_MEMm64real) = FLDmem<MF64>;
DEF_ISEL(FLD_ST0_MEMmem80real) = FLDmem<MF80>;

// Arithmetic instructions
DEF_ISEL(FADD_ST0_MEMmem32real) = FADDmem<MF32>;
DEF_ISEL(FADD_ST0_X87) = FADD<RF80W>;
DEF_ISEL(FADDP_X87_ST0) = FADDP<RF80W>;
DEF_ISEL(FIADD_ST0_MEMmem32int) = FIADD<M32>;

// Transcendental functions
DEF_ISEL(FABS) = DoFABS;
DEF_ISEL(FCHS) = DoFCHS;
DEF_ISEL(FCOS) = DoFCOS;
DEF_ISEL(FSIN) = DoFSIN;
DEF_ISEL(FSQRT) = DoFSQRT;
```

The ISEL system matches instruction opcodes (decoded by XED) to semantic template instantiations.

**Sources:** [lib/Arch/X86/Semantics/X87.cpp:426-967]()

---

# Page: AArch64 Instruction Semantics

# AArch64 Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/remill/Arch/AArch64/Runtime/State.h](include/remill/Arch/AArch64/Runtime/State.h)
- [include/remill/Arch/Runtime/Float.h](include/remill/Arch/Runtime/Float.h)
- [include/remill/Arch/X86/Runtime/State.h](include/remill/Arch/X86/Runtime/State.h)
- [lib/Arch/AArch64/Semantics/BINARY.cpp](lib/Arch/AArch64/Semantics/BINARY.cpp)
- [lib/Arch/AArch64/Semantics/FLAGS.cpp](lib/Arch/AArch64/Semantics/FLAGS.cpp)
- [lib/Arch/Runtime/Intrinsics.cpp](lib/Arch/Runtime/Intrinsics.cpp)
- [lib/Arch/X86/Semantics/FLAGS.cpp](lib/Arch/X86/Semantics/FLAGS.cpp)
- [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S](tests/AArch64/BINARY/FMADD_t_FLOATDP3.S)
- [tests/AArch64/Run.cpp](tests/AArch64/Run.cpp)
- [tests/AArch64/Tests.S](tests/AArch64/Tests.S)

</details>



## Purpose and Scope

This document details the implementation of AArch64 (ARM 64-bit) instruction semantics in Remill. It covers how individual ARM instructions are translated into LLVM IR through semantic functions defined using the `DEF_SEM` and `DEF_ISEL` macros. This includes arithmetic, logical, floating-point, SIMD vector operations, memory access, and system register manipulation.

For information about the AArch64 architecture support layer (instruction decoding, register tables, architecture-specific features), see [AArch64 Architecture](#2.2). For details on testing semantic implementations, see [AArch64 Testing Framework](#5.2). For general information about how semantic functions work across all architectures, see [Instruction Semantics](#4).

## Semantic Function Organization

AArch64 instruction semantics are organized into multiple source files under [lib/Arch/AArch64/Semantics/](), each handling a different instruction category:

| Category | File | Instruction Examples |
|----------|------|---------------------|
| Binary Arithmetic | `BINARY.cpp` | `ADD`, `SUB`, `MUL`, `DIV`, `MADD`, `MSUB`, floating-point arithmetic (`FADD`, `FSUB`, `FMUL`, `FDIV`, `FMADD`) |
| Bit Manipulation | `BITBYTE.cpp` | `BFM`, `CLZ`, `EXTR`, `RBIT`, `REV`, bitfield operations |
| Branch Instructions | `BRANCH.cpp` | `B`, `CBZ`, `CBNZ`, `TBZ`, `TBNZ`, conditional branches |
| Conversions | `CONVERT.cpp` | `FCVT`, `SCVTF`, `UCVTF`, float/integer conversions |
| Data Transfer | `DATAXFER.cpp` | `LDR`, `STR`, `LDP`, `STP`, `LDXR`, `STLXR`, load/store operations |
| Logical Operations | `LOGICAL.cpp` | `AND`, `ORR`, `EOR`, `BIC`, logical shifts |
| Conditional | `COND.cpp` | `CSEL`, `CSINC`, `CSINV`, `CCMP`, conditional operations |
| SIMD | `SIMD.cpp` | Vector operations on V registers (`ADD`, `SUB`, `ADDV`, etc.) |
| System | `SYSTEM.cpp` | `MRS`, `MSR`, system register access |

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp](), [tests/AArch64/Tests.S:260-424]()

## Semantic Function Definition Pattern

```mermaid
graph TB
    DEF_SEM["DEF_SEM(Name, Operands)"]
    IMPL["Implementation<br/>Function Body"]
    READ["Read(operand)<br/>Extract values"]
    COMPUTE["Perform Computation<br/>UAdd, USub, UMul, etc."]
    WRITE["WriteZExt(dst, result)<br/>Write results"]
    STATE["Mutate state.gpr, state.simd<br/>state.sr flags"]
    INTRINSICS["Call __remill_*<br/>intrinsics"]
    ISEL["DEF_ISEL(ENCODING_NAME)"]
    
    DEF_SEM --> IMPL
    IMPL --> READ
    READ --> COMPUTE
    COMPUTE --> WRITE
    WRITE --> STATE
    READ --> INTRINSICS
    WRITE --> INTRINSICS
    ISEL --> IMPL
    
    style DEF_SEM fill:#fff
    style ISEL fill:#fff
```

**Semantic Function Structure:**

1. **`DEF_SEM`** defines the implementation with typed operands (e.g., `R32`, `R64`, `I32`, `V128W`)
2. Implementation uses `Read()` to extract operand values, performs computation, uses `WriteZExt()` or `Write()` to store results
3. **`DEF_ISEL`** maps ARM instruction encoding names to semantic functions
4. All functions return `Memory*` (typically `memory` or `nullptr`)

**Example - Simple Addition:**

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(ADD, D dst, S1 src1, S2 src2) {
  WriteZExt(dst, UAdd(Read(src1), Read(src2)));
  return memory;
}

DEF_ISEL(ADD_32_ADDSUB_IMM) = ADD<R32W, R32, I32>;
DEF_ISEL(ADD_64_ADDSUB_IMM) = ADD<R64W, R64, I64>;
```

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:19-30]()

## State Structure Interaction

```mermaid
graph TB
    SEM["Semantic Function"]
    GPR["state.gpr<br/>x0-x30, sp, pc<br/>528 bytes"]
    SIMD["state.simd.v[32]<br/>32 × vec128_t<br/>512 bytes"]
    SR["state.sr<br/>n, z, c, v flags<br/>ixc, ofc, ufc<br/>idc, ioc, dzc"]
    NZCV["state.nzcv<br/>Condition flags<br/>8 bytes"]
    FPCR["state.fpcr<br/>FP control<br/>rounding mode"]
    FPSR["state.fpsr<br/>FP status<br/>mirrors sr"]
    
    SEM --> GPR
    SEM --> SIMD
    SEM --> SR
    SEM --> NZCV
    SEM --> FPCR
    SEM --> FPSR
    
    style SEM fill:#fff
```

The `State` structure ([include/remill/Arch/AArch64/Runtime/State.h:314-342]()) defines the architectural state that semantic functions read from and write to:

| Field | Type | Size | Description |
|-------|------|------|-------------|
| `gpr` | `GPR` | 528 bytes | General-purpose registers x0-x30, sp, pc |
| `simd` | `SIMD` | 512 bytes | 32 × 128-bit vector registers (v0-v31) |
| `sr` | `SR` | 56 bytes | Status register: n, z, c, v condition flags; ixc, ofc, ufc, idc, ioc, dzc FP exception flags |
| `nzcv` | `NZCV` | 8 bytes | Negative, Zero, Carry, Overflow condition code register |
| `fpcr` | `FPCR` | 8 bytes | Floating-point control register (rounding mode, flush-to-zero, etc.) |
| `fpsr` | `FPSR` | 8 bytes | Floating-point status register (mirrors `sr` FP exception flags) |
| `sleigh_flags` | `SleighFlagState` | 24 bytes | Additional flags for Sleigh-based implementations |

**Sources:** [include/remill/Arch/AArch64/Runtime/State.h:39-342]()

## Binary Arithmetic Instructions

### Integer Arithmetic

```mermaid
graph TB
    ARITH["Arithmetic Instructions"]
    BASIC["Basic Operations<br/>ADD, SUB"]
    MULTIPLY["Multiply Operations<br/>MADD, MSUB, UMADDL<br/>SMADDL, UMULH, SMULH"]
    DIVIDE["Division Operations<br/>UDIV, SDIV"]
    FLAGS["Flag-Setting Variants<br/>ADDS, SUBS"]
    CARRY["Carry Operations<br/>SBC, SBCS"]
    HELPER["AddWithCarryNZCV()"]
    
    ARITH --> BASIC
    ARITH --> MULTIPLY
    ARITH --> DIVIDE
    ARITH --> FLAGS
    ARITH --> CARRY
    FLAGS --> HELPER
    CARRY --> HELPER
    
    style ARITH fill:#fff
```

**Basic Arithmetic Template:**

The basic arithmetic operations are templated over destination and source operand types:

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(ADD, D dst, S1 src1, S2 src2) {
  WriteZExt(dst, UAdd(Read(src1), Read(src2)));
  return memory;
}

template <typename D, typename S1, typename S2>
DEF_SEM(SUB, D dst, S1 src1, S2 src2) {
  WriteZExt(dst, USub(Read(src1), Read(src2)));
  return memory;
}
```

- `D`, `S1`, `S2` are operand type specifiers (e.g., `R32W`, `R64`, `I32`)
- `Read()` extracts value from operand
- `UAdd()` / `USub()` perform unsigned arithmetic
- `WriteZExt()` zero-extends and writes result to destination

**Flag-Setting Operations:**

The `AddWithCarryNZCV()` helper function ([lib/Arch/AArch64/Semantics/BINARY.cpp:49-59]()) computes all four condition flags for arithmetic operations:

```cpp
template <typename T>
T AddWithCarryNZCV(State &state, T lhs, T rhs, T actual_rhs, T carry) {
  auto unsigned_result = UAdd(UAdd(ZExt(lhs), ZExt(rhs)), ZExt(carry));
  auto signed_result = SAdd(SAdd(SExt(lhs), SExt(rhs)), Signed(ZExt(carry)));
  auto result = TruncTo<T>(unsigned_result);
  FLAG_N = SignFlag(result, lhs, actual_rhs);
  FLAG_Z = ZeroFlag(result, lhs, actual_rhs);
  FLAG_C = UCmpNeq(ZExt(result), unsigned_result);
  FLAG_V = __remill_flag_computation_overflow(...);
  return result;
}
```

This is used by `ADDS`, `SUBS`, and carry-based operations like `SBCS`.

**Instruction Selection Mappings:**

```cpp
DEF_ISEL(ADD_32_ADDSUB_IMM) = ADD<R32W, R32, I32>;
DEF_ISEL(ADD_64_ADDSUB_IMM) = ADD<R64W, R64, I64>;
DEF_ISEL(ADDS_32S_ADDSUB_IMM) = ADDS<R32W, R32, I32>;
DEF_ISEL(SUB_32_ADDSUB_SHIFT) = SUB<R32W, R32, I32>;
DEF_ISEL(SUBS_64S_ADDSUB_EXT) = SUBS<R64W, R64, I64>;
```

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:19-94]()

### Multiply and Divide Operations

| Instruction | Semantic Implementation | Description |
|-------------|------------------------|-------------|
| `MADD` | `UAdd(Read(src3), UMul(Read(src1), Read(src2)))` | Multiply-add: dst = src3 + (src1 × src2) |
| `MSUB` | `USub(Read(src3), UMul(Read(src1), Read(src2)))` | Multiply-subtract: dst = src3 - (src1 × src2) |
| `UMADDL` | Zero-extends 32-bit operands to 64-bit for multiply-add | Long form unsigned multiply-add |
| `SMADDL` | Sign-extends 32-bit operands to 64-bit for multiply-add | Long form signed multiply-add |
| `UMULH` | `Trunc(UShr(UMul(ZExt(src1), ZExt(src2)), 64))` | Upper 64 bits of 64×64→128 unsigned multiply |
| `SMULH` | `Trunc(UShr(Unsigned(SMul(SExt(src1), SExt(src2))), 64))` | Upper 64 bits of 64×64→128 signed multiply |
| `UDIV` | `UDiv(lhs, rhs)` or `0` if `rhs == 0` | Unsigned division, returns 0 on divide-by-zero |
| `SDIV` | `SDiv(lhs, rhs)` or `0` if `rhs == 0` | Signed division, returns 0 on divide-by-zero |

**Division Safety Pattern:**

Division operations explicitly check for division by zero:

```cpp
template <typename D, typename S>
DEF_SEM(UDIV, D dst, S src1, S src2) {
  using T = typename BaseType<S>::BT;
  auto lhs = Read(src1);
  auto rhs = Read(src2);
  if (!rhs) {
    WriteZExt(dst, T(0));  // Division by zero returns 0
  } else {
    WriteZExt(dst, UDiv(lhs, rhs));
  }
  return memory;
}
```

This matches ARM behavior where division by zero does not trap but returns zero.

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:96-183]()

## Floating-Point Operations

### Scalar Floating-Point Arithmetic

```mermaid
graph TB
    FP["Floating-Point Operations"]
    BASIC["Basic Operations<br/>FADD, FSUB, FMUL, FDIV"]
    FUSED["Fused Multiply-Add<br/>FMADD, FMSUB"]
    UNARY["Unary Operations<br/>FABS, FNEG, FSQRT"]
    COMPARE["Comparisons<br/>FCMP, FCMPE"]
    EXTRACT["FExtractV32/V64<br/>Extract from lane 0"]
    CHECKED["CheckedFloatBinOp<br/>Exception handling"]
    WRITE["FWriteV32/V64<br/>Write to vector reg"]
    
    FP --> BASIC
    FP --> FUSED
    FP --> UNARY
    FP --> COMPARE
    BASIC --> EXTRACT
    EXTRACT --> CHECKED
    CHECKED --> WRITE
    
    style FP fill:#fff
```

**Floating-Point Operation Pattern:**

Scalar floating-point operations work on vector register lane 0:

```cpp
DEF_SEM(FADD_Scalar32, V128W dst, V32 src1, V32 src2) {
  auto val1 = FExtractV32(FReadV32(src1), 0);
  auto val2 = FExtractV32(FReadV32(src2), 0);
  auto sum = CheckedFloatBinOp(state, FAdd32, val1, val2);
  FWriteV32(dst, sum);
  return memory;
}
```

1. `FExtractV32()` extracts 32-bit float from vector register lane 0
2. `CheckedFloatBinOp()` wraps the operation with FPU exception handling
3. `FWriteV32()` writes result back to vector register (only lane 0 is updated)

**FPU Exception Handling:**

The `CheckedFloatBinOp()` function ([lib/Arch/AArch64/Semantics/FLAGS.cpp:186-199]()) wraps floating-point operations to capture exceptions:

```cpp
template <typename F, typename T>
ALWAYS_INLINE static auto CheckedFloatBinOp(State &state, F func, T arg1, T arg2)
    -> decltype(func(arg1, arg2)) {
  __remill_fpu_exception_clear(kFPUExceptionAll);
  BarrierReorder();
  auto res = func(arg1, arg2);
  BarrierReorder();
  auto new_except = __remill_fpu_exception_test(kFPUExceptionAll);
  SetFPSRStatusFlags(state, new_except);
  return res;
}
```

The barriers ensure the FPU exception state is captured correctly by preventing reordering.

**FPU Exception Flags (FPSR):**

The `SetFPSRStatusFlags()` function ([lib/Arch/AArch64/Semantics/FLAGS.cpp:161-168]()) updates cumulative exception flags:

| Flag | Bit | Macro | State Field | Description |
|------|-----|-------|-------------|-------------|
| IOC | 0 | `kFPUExceptionInvalid` | `state.sr.ioc` | Invalid operation (NaN operand, invalid conversion) |
| DZC | 1 | `kFPUExceptionDivByZero` | `state.sr.dzc` | Division by zero |
| OFC | 2 | `kFPUExceptionOverflow` | `state.sr.ofc` | Result too large to represent |
| UFC | 3 | `kFPUExceptionUnderflow` | `state.sr.ufc` | Result too small, rounded to zero or denormal |
| IXC | 4 | `kFPUExceptionPrecision` | `state.sr.ixc` | Inexact result (precision lost in rounding) |
| IDC | 7 | `kFPUExceptionDenormal` | `state.sr.idc` | Denormalized operand |

These are cumulative sticky flags that remain set until explicitly cleared.

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:213-258](), [lib/Arch/AArch64/Semantics/FLAGS.cpp:161-199](), [include/remill/Arch/AArch64/Runtime/State.h:193-201]()

### Fused Multiply-Add (FMADD)

```mermaid
graph TB
    FMADD["FMADD Implementation<br/>res = (f1 * f2) + add"]
    EXTRACT["Extract operands<br/>from V registers"]
    CLEAR["__remill_fpu_exception_clear<br/>kFPUExceptionAll"]
    COMPUTE["std::fma(factor1, factor2, add)<br/>Single rounding"]
    TEST["__remill_fpu_exception_test<br/>Check exceptions"]
    UPDATE["SetFPSRStatusFlags<br/>Update state.sr"]
    DENORM["Denormal workaround<br/>Check IsDenormal()"]
    WRITE["FWriteV32/V64<br/>Store result"]
    
    FMADD --> EXTRACT
    EXTRACT --> CLEAR
    CLEAR --> COMPUTE
    COMPUTE --> TEST
    TEST --> UPDATE
    TEST --> DENORM
    DENORM --> WRITE
    
    style FMADD fill:#fff
```

The fused multiply-add is special because it performs the entire computation `(factor1 × factor2) + add` with a single rounding step, providing better precision than separate multiply and add:

```cpp
DEF_SEM(FMADD_S, V128W dst, V32 src1, V32 src2, V32 src3) {
  auto factor1 = FExtractV32(FReadV32(src1), 0);
  auto factor2 = FExtractV32(FReadV32(src2), 0);
  auto add = FExtractV32(FReadV32(src3), 0);
  
  auto old_underflow = state.sr.ufc;
  
  __remill_fpu_exception_clear(kFPUExceptionAll);
  BarrierReorder();
  auto res = std::fma(factor1, factor2, add);
  BarrierReorder();
  auto new_except = __remill_fpu_exception_test(kFPUExceptionAll);
  BarrierReorder();
  SetFPSRStatusFlags(state, new_except);
  
  // Workaround for native hardware behavior difference
  if (state.sr.ufc && !old_underflow) {
    if (IsDenormal(factor1) || IsDenormal(factor2) || IsDenormal(add)) {
      state.sr.ufc = old_underflow;
    }
  }
  
  FWriteV32(dst, res);
  return memory;
}
```

**Denormal Underflow Edge Case:**

The workaround addresses a difference between native ARM hardware and the C standard library's `std::fma()` implementation. When any input is denormal, native hardware does not always set the underflow flag, but `std::fma()` may set it. The test case `(0x3fffffff, 0x1)` exposes this difference ([tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:22]()).

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:268-317](), [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:1-97]()

### Floating-Point Comparisons

```cpp
template <typename S>
void FCompare(State &state, S val1, S val2, bool signal = true) {
  if (std::isnan(val1) || std::isnan(val2)) {
    // NaN comparison result: N=0, Z=0, C=1, V=1
    FLAG_N = 0;
    FLAG_Z = 0;
    FLAG_C = 1;
    FLAG_V = 1;
    if (signal) {
      state.sr.ioc = true;  // Signal invalid operation
    }
  } else {
    if (FCmpEq(val1, val2)) {
      // Equal: N=0, Z=1, C=1, V=0
      FLAG_N = 0; FLAG_Z = 1; FLAG_C = 1; FLAG_V = 0;
    } else if (FCmpLt(val1, val2)) {
      // Less than: N=1, Z=0, C=0, V=0
      FLAG_N = 1; FLAG_Z = 0; FLAG_C = 0; FLAG_V = 0;
    } else {
      // Greater than: N=0, Z=0, C=1, V=0
      FLAG_N = 0; FLAG_Z = 0; FLAG_C = 1; FLAG_V = 0;
    }
  }
}
```

**Comparison Instruction Variants:**

| Instruction | Signaling | Zero Variant | Usage |
|-------------|-----------|--------------|-------|
| `FCMP` | No | `FCMP (zero)` | Non-signaling compare, sets flags but no invalid operation on NaN |
| `FCMPE` | Yes | `FCMPE (zero)` | Signaling compare, sets IOC flag on NaN operand |

The difference is that `FCMPE` raises an invalid operation exception when a NaN is encountered, while `FCMP` does not.

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:327-426]()

## Flag Computation

### Condition Flag Updates

```mermaid
graph TB
    ARITH["Arithmetic Operation<br/>ADD, SUB, etc."]
    COMPUTE["Perform Computation<br/>with extended precision"]
    FLAGS["Update NZCV Flags"]
    N["FLAG_N = SignFlag()<br/>Result is negative"]
    Z["FLAG_Z = ZeroFlag()<br/>Result is zero"]
    C["FLAG_C = Carry::Flag()<br/>Unsigned overflow/borrow"]
    V["FLAG_V = Overflow::Flag()<br/>Signed overflow"]
    INTRINSIC["__remill_flag_computation_*<br/>intrinsics for instrumentation"]
    
    ARITH --> COMPUTE
    COMPUTE --> FLAGS
    FLAGS --> N
    FLAGS --> Z
    FLAGS --> C
    FLAGS --> V
    N --> INTRINSIC
    Z --> INTRINSIC
    C --> INTRINSIC
    V --> INTRINSIC
    
    style ARITH fill:#fff
```

**Flag Computation Helpers:**

```cpp
// Zero flag: result == 0
template <typename T, typename S1, typename S2>
static bool ZeroFlag(T res, S1 lhs, S2 rhs) {
  return __remill_flag_computation_zero(T(0) == res, lhs, rhs, res);
}

// Sign flag: result is negative (high bit set)
template <typename T, typename S1, typename S2>
static bool SignFlag(T res, S1 lhs, S2 rhs) {
  return __remill_flag_computation_sign(0 > Signed(res), lhs, rhs, res);
}
```

The `__remill_flag_computation_*` intrinsics allow downstream tools to intercept flag computations for analysis.

**Addition Overflow Computation:**

```cpp
template <>
struct Overflow<tag_add> {
  template <typename T>
  static bool Flag(T lhs, T rhs, T res) {
    enum { kSignShift = sizeof(T) * 8 - 1 };
    const T sign_lhs = lhs >> kSignShift;
    const T sign_rhs = rhs >> kSignShift;
    const T sign_res = res >> kSignShift;
    return __remill_flag_computation_overflow(
        2 == (sign_lhs ^ sign_res) + (sign_rhs ^ sign_res), lhs, rhs, res);
  }
};
```

Overflow occurs when:
- Adding two positive numbers yields a negative result (sign changed from 0 to 1)
- Adding two negative numbers yields a positive result (sign changed from 1 to 0)

**Subtraction Carry (Borrow):**

```cpp
template <>
struct Carry<tag_sub> {
  template <typename T>
  static bool Flag(T lhs, T rhs, T res) {
    return __remill_flag_computation_carry(lhs < rhs, lhs, rhs, res);
  }
};
```

For subtraction, the carry flag indicates whether a borrow occurred (`lhs < rhs`). In ARM terminology, this is actually "NOT borrow" - the carry flag is set when no borrow occurs.

**Sources:** [lib/Arch/AArch64/Semantics/FLAGS.cpp:17-159]()

## Memory Access Operations

### Load/Store Semantics

Memory operations use the `Read()` and `Write()` operator helpers, which internally call `__remill_read_memory_*` and `__remill_write_memory_*` intrinsics:

```cpp
// Load register (32-bit)
DEF_SEM(LDR_32, R32W dst, MV32 src) {
  WriteZExt(dst, Read(src));
  return memory;
}

// Store register (64-bit)
DEF_SEM(STR_64, MV64 dst, R64 src) {
  Write(dst, Read(src));
  return memory;
}

// Load pair
DEF_SEM(LDP_32, R32W dst1, R32W dst2, MV32 src1, MV32 src2) {
  WriteZExt(dst1, Read(src1));
  WriteZExt(dst2, Read(src2));
  return memory;
}
```

**Load/Store Instruction Categories:**

| Category | Instructions | Semantic Pattern |
|----------|--------------|------------------|
| Basic Load/Store | `LDR`, `STR` | Single register, single memory location |
| Load/Store Pair | `LDP`, `STP` | Two registers, two adjacent memory locations |
| Exclusive Access | `LDXR`, `STLXR` | Atomic operations with acquire/release semantics |
| Byte/Halfword | `LDRB`, `LDRH`, `STRB`, `STRH` | Sub-word access with zero/sign extension |
| Unscaled Offset | `LDUR`, `STUR` | Load/store with unscaled immediate offset |
| Signed Load | `LDRSB`, `LDRSH`, `LDRSW` | Load and sign-extend to register width |

**Addressing Modes:**

The instruction decoder pre-computes effective addresses and provides them as memory operands:
- **Offset:** `[base, #imm]` - Base + immediate offset
- **Pre-indexed:** `[base, #imm]!` - Base + offset, write-back to base
- **Post-indexed:** `[base], #imm` - Use base address, then add offset to base
- **Register offset:** `[base, reg]` - Base + register (possibly shifted)

**Sources:** [tests/AArch64/Tests.S:331-363]()

### Atomic Operations

The test framework ([tests/AArch64/Run.cpp:161-229]()) implements atomic intrinsics using GCC built-ins:

```cpp
Memory *__remill_compare_exchange_memory_64(Memory *memory, addr_t addr,
                                            uint64_t &expected,
                                            uint64_t desired) {
  expected = __sync_val_compare_and_swap(reinterpret_cast<uint64_t *>(addr),
                                         expected, desired);
  return memory;
}

Memory *__remill_fetch_and_add_64(Memory *memory, addr_t addr,
                                   uint64_t &value) {
  value = __sync_fetch_and_add(reinterpret_cast<uint64_t *>(addr), value);
  return memory;
}
```

**Supported Atomic Intrinsics:**

- `__remill_compare_exchange_memory_{8,16,32,64,128}` - Compare-and-swap
- `__remill_fetch_and_add_{8,16,32,64}` - Atomic add
- `__remill_fetch_and_sub_{8,16,32,64}` - Atomic subtract
- `__remill_fetch_and_or_{8,16,32,64}` - Atomic OR
- `__remill_fetch_and_and_{8,16,32,64}` - Atomic AND
- `__remill_fetch_and_xor_{8,16,32,64}` - Atomic XOR

**Sources:** [tests/AArch64/Run.cpp:161-229](), [lib/Arch/Runtime/Intrinsics.cpp:79-109]()

## Vector (SIMD) Operations

### Vector Register Operations

```mermaid
graph TB
    SIMD["SIMD Operations"]
    ARITH["Arithmetic<br/>ADD, SUB, MUL"]
    LOGICAL["Logical<br/>AND, ORR, EOR, BIC"]
    COMPARE["Comparison<br/>CMEQ, CMGT, CMGE"]
    REDUCE["Reductions<br/>ADDV, SMAXV, UMINV"]
    PERMUTE["Permutations<br/>EXT, DUP, INS"]
    MINMAX["Min/Max<br/>SMAX, UMIN, FMAXV"]
    
    SIMD --> ARITH
    SIMD --> LOGICAL
    SIMD --> COMPARE
    SIMD --> REDUCE
    SIMD --> PERMUTE
    SIMD --> MINMAX
    
    style SIMD fill:#fff
```

AArch64 vector operations work on the 32 × 128-bit `v` registers in `state.simd.v[]`. Semantics use vector read/write helpers:

```cpp
// Vector element-wise addition
DEF_SEM(ADD_ASIMDSAME, VnW dst, Vn src1, Vn src2) {
  auto vec1 = ReadV(src1);
  auto vec2 = ReadV(src2);
  auto result = UAddV(vec1, vec2);
  WriteV(dst, result);
  return memory;
}
```

**SIMD Operation Categories:**

| Category | Example Instructions | Semantic Pattern |
|----------|---------------------|------------------|
| Arithmetic | `ADD`, `SUB`, `MUL` | Element-wise arithmetic operations |
| Logical | `AND`, `ORR`, `EOR`, `BIC` | Bitwise operations on vectors |
| Comparison | `CMEQ`, `CMGT`, `CMGE`, `CMLT` | Element-wise comparison, generates all-1s or all-0s mask |
| Reductions | `ADDV`, `SMAXV`, `UMINV` | Reduce vector to scalar (sum, max, min across lanes) |
| Permutations | `EXT`, `DUP`, `INS`, `UMOV` | Rearrange or extract elements |
| Min/Max | `SMAX`, `SMIN`, `UMAX`, `UMIN`, `FMAXV`, `FMINV` | Element-wise or across-vector min/max |

**Vector Element Sizes:**

Vector operations are templated or encoded to operate on different element sizes:
- `8B` / `16B`: 8 × 8-bit or 16 × 8-bit elements
- `4H` / `8H`: 4 × 16-bit or 8 × 16-bit elements (halfword)
- `2S` / `4S`: 2 × 32-bit or 4 × 32-bit elements (single-precision float)
- `2D`: 2 × 64-bit elements (double-precision float)

The first size is for 64-bit vector operations (D register view), the second for 128-bit vector operations (Q register view).

**Sources:** [tests/AArch64/Tests.S:388-418]()

### Vector Load/Store (LD1/ST1)

Multi-structure load/store instructions transfer one or more vectors between memory and SIMD registers:

```cpp
// ST1 - Store single structure, 1 register
DEF_SEM(ST1_ASISDLSE_R1_1V, MVn dst, Vn src) {
  WriteV(dst, ReadV(src));
  return memory;
}

// LD1 - Load multiple structures, 4 registers
DEF_SEM(LD1_ASISDLSE_R4_4V, VnW dst1, VnW dst2, VnW dst3, VnW dst4, MVn src) {
  WriteV(dst1, ReadV(src, 0));
  WriteV(dst2, ReadV(src, 1));
  WriteV(dst3, ReadV(src, 2));
  WriteV(dst4, ReadV(src, 3));
  return memory;
}
```

**Structure Load/Store Variants:**

| Instruction | Registers | Description |
|-------------|-----------|-------------|
| `LD1` / `ST1` | 1, 2, 3, or 4 | Load/store 1-4 consecutive vectors |
| `LD2` / `ST2` | 2 | De-interleave/interleave 2-element structures |
| `LD3` / `ST3` | 3 | De-interleave/interleave 3-element structures |
| `LD4` / `ST4` | 4 | De-interleave/interleave 4-element structures |

The multi-element variants (`LD2`-`LD4`) de-interleave memory data into separate vectors, useful for loading structure-of-arrays data (e.g., separate R, G, B channels from interleaved RGB pixel data).

**Sources:** [tests/AArch64/Tests.S:314-329]()

## Conditional Execution

### Conditional Select Instructions

```mermaid
graph TB
    COND["Condition Code<br/>4 bits"]
    EVAL["Evaluate Condition<br/>CheckCondition(state, cond)"]
    FLAGS["Read state.sr<br/>n, z, c, v"]
    SELECT["Select Operand<br/>Select(cond_holds, src1, src2)"]
    VARIANTS["Instruction Variants"]
    CSEL["CSEL<br/>Select unchanged"]
    CSINC["CSINC<br/>Increment if false"]
    CSINV["CSINV<br/>Invert if false"]
    CSNEG["CSNEG<br/>Negate if false"]
    
    COND --> EVAL
    EVAL --> FLAGS
    EVAL --> SELECT
    SELECT --> VARIANTS
    VARIANTS --> CSEL
    VARIANTS --> CSINC
    VARIANTS --> CSINV
    VARIANTS --> CSNEG
    
    style COND fill:#fff
```

**Conditional Select Pattern:**

```cpp
DEF_SEM(CSEL, RnW dst, Rn src1, Rn src2, COND cond) {
  auto cond_holds = CheckCondition(state, cond);
  auto val = Select(cond_holds, Read(src1), Read(src2));
  Write(dst, val);
  return memory;
}
```

The `CheckCondition()` function evaluates the condition code against the current flag state.

**ARM Condition Codes:**

| Code | Mnemonic | Condition | Flag Test |
|------|----------|-----------|-----------|
| `0000` | `EQ` | Equal | `Z == 1` |
| `0001` | `NE` | Not equal | `Z == 0` |
| `0010` | `CS`/`HS` | Carry set / Unsigned >= | `C == 1` |
| `0011` | `CC`/`LO` | Carry clear / Unsigned < | `C == 0` |
| `0100` | `MI` | Minus / Negative | `N == 1` |
| `0101` | `PL` | Plus / Positive or zero | `N == 0` |
| `0110` | `VS` | Overflow set | `V == 1` |
| `0111` | `VC` | Overflow clear | `V == 0` |
| `1000` | `HI` | Unsigned higher | `C == 1 && Z == 0` |
| `1001` | `LS` | Unsigned lower or same | `C == 0 \|\| Z == 1` |
| `1010` | `GE` | Signed >= | `N == V` |
| `1011` | `LT` | Signed < | `N != V` |
| `1100` | `GT` | Signed > | `Z == 0 && N == V` |
| `1101` | `LE` | Signed <= | `Z == 1 \|\| N != V` |
| `1110` | `AL` | Always | (unconditional) |
| `1111` | `NV` | Never | (reserved, same as AL in practice) |

**Sources:** [tests/AArch64/Tests.S:381-386]()

### Conditional Compare (CCMP/CCMN)

Conditional compare instructions allow building complex condition chains without branching:

```cpp
DEF_SEM(CCMP_IMM, Rn src1, I32 src2, I32 nzcv, COND cond) {
  if (CheckCondition(state, cond)) {
    // Condition true: perform normal comparison, update flags
    auto lhs = Read(src1);
    auto rhs = Read(src2);
    auto result = USub(lhs, rhs);
    FLAG_N = SignFlag(result, lhs, rhs);
    FLAG_Z = ZeroFlag(result, lhs, rhs);
    FLAG_C = Carry<tag_sub>::Flag(lhs, rhs, result);
    FLAG_V = Overflow<tag_sub>::Flag(lhs, rhs, result);
  } else {
    // Condition false: set flags to immediate nzcv value
    auto flags = Read(nzcv);
    FLAG_N = (flags >> 3) & 1;
    FLAG_Z = (flags >> 2) & 1;
    FLAG_C = (flags >> 1) & 1;
    FLAG_V = (flags >> 0) & 1;
  }
  return memory;
}
```

**Usage Example:**

```asm
cmp x0, #10        ; if (x0 == 10)
ccmp x1, #20, #0, EQ  ; && (x1 == 20)
b.eq label         ; goto label
```

This avoids branching for the intermediate condition, improving performance on modern out-of-order processors.

**Sources:** [tests/AArch64/Tests.S:383-386]()

## System Register Access

### MRS/MSR Instructions

System register access instructions read from and write to special-purpose registers:

```cpp
DEF_SEM(MRS_TPIDR_EL0, R64W dst) {
  Write(dst, Read(state.sr.tpidr_el0));
  return memory;
}

DEF_SEM(MSR_TPIDR_EL0, R64 src) {
  Write(state.sr.tpidr_el0, Read(src));
  return memory;
}
```

**Accessible System Registers:**

| Register | State Field | Size | Purpose |
|----------|-------------|------|---------|
| `TPIDR_EL0` | `state.sr.tpidr_el0` | 64 bits | Thread pointer (user read/write) |
| `TPIDRRO_EL0` | `state.sr.tpidrro_el0` | 64 bits | Thread pointer (read-only from userspace) |
| `NZCV` | `state.nzcv` | 64 bits | Condition flags (N, Z, C, V) |
| `FPCR` | `state.fpcr` | 64 bits | FP control register (rounding mode, flush-to-zero, etc.) |
| `FPSR` | `state.fpsr` | 64 bits | FP status register (exception flags, mirrors `state.sr`) |

**Test Example:**

```asm
TEST_BEGIN(MRS_RS_SYSTEMMOVE, mrs_tpidr_el0, 1)
TEST_INPUTS(0)
    mov x0, #0x1122
    msr TPIDR_EL0, x0
    mrs x1, TPIDR_EL0
TEST_END
```

This test writes a value to `TPIDR_EL0` and reads it back, verifying both `MSR` and `MRS` work correctly.

**Sources:** [tests/AArch64/Tests.S:421-423](), [include/remill/Arch/AArch64/Runtime/State.h:247-277]()

## Testing and Validation

### Test Execution Flow

```mermaid
sequenceDiagram
    participant ASM as "Test Case (Assembly)"
    participant Native as "Native Execution<br/>InvokeTestCase()"
    participant Stack as "gLiftedStack"
    participant NativeState as "gNativeState"
    participant Lifted as "Lifted Function<br/>lifted_func()"
    participant LiftedState as "gLiftedState"
    participant Compare as "State Comparison"
    
    ASM->>Native: Execute test
    Note over Native: Sets up registers<br/>from TEST_INPUTS
    Native->>Stack: Executes on gLiftedStack
    Native->>NativeState: Save post-execution state
    Native->>Lifted: Call lifted_func()
    Lifted->>LiftedState: Mutate state
    Lifted->>Stack: Emulate stack via intrinsics
    Lifted->>Compare: Compare states
    Note over Compare: EXPECT_TRUE(lifted == native)
```

**Test Structure (Assembly):**

```asm
TEST_BEGIN(FADD_S_FLOATDP2, fadd_s_floatdp2, 2)
TEST_INPUTS(
    0x3f800000, 0x40000000,  // 1.0, 2.0
    0x7f800000, 0xff800000)  // +inf, -inf

    fmov s0, ARG1_32
    fmov s1, ARG2_32
    fadd s2, s0, s1
TEST_END
```

- `TEST_BEGIN` defines test name, function name, and argument count
- `TEST_INPUTS` specifies input values (2 per test case in this example)
- Test body uses `ARG1_32`, `ARG2_32` macros to load inputs
- `TEST_END` marks the end of the test

**State Comparison:**

The test harness ([tests/AArch64/Run.cpp:782-848]()) compares:

1. **General-purpose registers:** All 31 GPRs (x0-x30), excluding x28 (used for State pointer) and x30 (link register)
2. **Program counter:** `pc` value
3. **Condition flags:** `n`, `z`, `c`, `v` in `state.sr`
4. **FP exception flags:** `ixc`, `ofc`, `ufc`, `idc`, `ioc`, `dzc` in `state.sr`
5. **Stack memory:** Byte-by-byte comparison of `gLiftedStack` vs `gNativeStack`

```cpp
EXPECT_TRUE(lifted_state->gpr == native_state->gpr);
EXPECT_TRUE(gLiftedStack == gNativeStack);
```

**Sources:** [tests/AArch64/Run.cpp:694-864](), [tests/AArch64/Tests.S:54-116]()

### Signal Handling and Fault Recovery

```mermaid
graph TB
    TEST["Execute Test"]
    NATIVE["Native Execution"]
    FAULT["Instruction Faults<br/>SIGSEGV, SIGILL, SIGFPE"]
    HANDLER["RecoverFromError()<br/>Signal Handler"]
    EXTRACT["Extract State from<br/>ucontext_t"]
    SAVE["Save to gNativeState"]
    LONGJMP["siglongjmp(gJmpBuf)"]
    COMPARE["Continue to Comparison"]
    
    TEST --> NATIVE
    NATIVE --> FAULT
    FAULT --> HANDLER
    HANDLER --> EXTRACT
    EXTRACT --> SAVE
    SAVE --> LONGJMP
    LONGJMP --> COMPARE
    
    style FAULT fill:#fff
    style HANDLER fill:#fff
```

The test framework ([tests/AArch64/Run.cpp:906-1021]()) uses signal handlers to gracefully recover from faulting instructions:

```cpp
static void RecoverFromError(int sig_num, siginfo_t *, void *context_) {
  if (gInNativeTest) {
    memcpy(&gNativeState, &gLiftedState, sizeof(State));
    auto context = reinterpret_cast<ucontext_t *>(context_);
    const auto &mcontext = context->uc_mcontext;
    // Extract all registers from signal context
    gpr.x0.qword = mcontext.regs[0];
    gpr.x1.qword = mcontext.regs[1];
    // ... all 31 registers ...
    gpr.pc.qword = mcontext.pc;
    // Extract condition flags from PSTATE
    PSTATE pstate;
    pstate.flat = mcontext.pstate;
    native_state->sr.n = !!pstate.N;
    native_state->sr.z = !!pstate.Z;
    native_state->sr.c = !!pstate.C;
    native_state->sr.v = !!pstate.V;
  }
  siglongjmp(gJmpBuf, 0);
}
```

**Handled Signals:**

| Signal | Description | Usage |
|--------|-------------|-------|
| `SIGSEGV` | Segmentation fault | Memory access violations |
| `SIGBUS` | Bus error | Unaligned access, invalid address |
| `SIGFPE` | Floating-point exception | Division by zero, overflow (rare on ARM) |
| `SIGILL` | Illegal instruction | Unsupported or privileged instructions |
| `SIGTRAP` | Breakpoint trap | Consumed silently for certain test patterns |

This mechanism allows testing:
- Instructions that may fault on certain inputs
- Boundary conditions (e.g., loads from invalid addresses)
- Unsupported instructions (marked with `SIGILL`)

The architectural state is captured at the fault point, allowing comparison of state up to that instruction.

**Sources:** [tests/AArch64/Run.cpp:906-1021]()

## Operand Type System

### Type Specifiers

Semantic functions use a type system to specify operand characteristics and guide the `Read()` / `Write()` operators:

| Type Specifier | Description | Size | Read/Write |
|----------------|-------------|------|------------|
| `R32` | 32-bit GPR (read) | 32 bits | Read |
| `R64` | 64-bit GPR (read) | 64 bits | Read |
| `R32W` | 32-bit GPR (write) | 32 bits | Write |
| `R64W` | 64-bit GPR (write) | 64 bits | Write |
| `I32` | 32-bit immediate | 32 bits | Read |
| `I64` | 64-bit immediate | 64 bits | Read |
| `V32` | 32-bit vector element | 32 bits | Read |
| `V64` | 64-bit vector element | 64 bits | Read |
| `V128` | 128-bit vector (read) | 128 bits | Read |
| `V128W` | 128-bit vector (write) | 128 bits | Write |
| `MV32` | 32-bit memory location | Address | Read/Write |
| `MV64` | 64-bit memory location | Address | Read/Write |

**Usage Pattern:**

```cpp
// 32-bit addition
DEF_SEM(ADD_32, R32W dst, R32 src1, I32 src2) {
  WriteZExt(dst, UAdd(Read(src1), Read(src2)));
  return memory;
}

// Vector operation
DEF_SEM(FADD_V, V128W dst, V128 src1, V128 src2) {
  auto vec1 = ReadV(src1);
  auto vec2 = ReadV(src2);
  WriteV(dst, UAddV(vec1, vec2));
  return memory;
}
```

The type system provides:
1. **Type safety** - Prevents mixing incompatible operand sizes
2. **Intent clarity** - Distinguishes reads from writes (e.g., `R32` vs `R32W`)
3. **Operator overloading** - `Read()` and `Write()` dispatch to appropriate intrinsics based on type

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:19-30]()

## Summary

AArch64 instruction semantics in Remill are:

1. **Organized by instruction category** into separate source files (BINARY, LOGICAL, SIMD, DATAXFER, etc.)
2. **Defined using C++ templates and macros** (`DEF_SEM` for implementation, `DEF_ISEL` for instruction selection)
3. **Templated over operand types** to handle 32-bit, 64-bit, and vector variants
4. **Flag-aware** with helper functions (`AddWithCarryNZCV`, `ZeroFlag`, `SignFlag`, `Overflow::Flag`, `Carry::Flag`) for NZCV condition flag computation
5. **FPU-exception safe** using `CheckedFloatBinOp()` and `CheckedFloatUnaryOp()` wrappers that capture and propagate floating-point exceptions
6. **Thoroughly tested** through dual-execution framework comparing native vs. lifted behavior with signal handling for fault recovery
7. **State-centric** with all operations reading from and writing to the `State` structure fields (`gpr`, `simd`, `sr`, `nzcv`, `fpcr`, `fpsr`)
8. **Type-safe** through operand type specifiers and overloaded `Read()` / `Write()` operators

The semantic implementations prioritize correctness (matching native ARM hardware behavior) while producing clean, analyzable LLVM IR for downstream binary analysis tools.

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp](), [lib/Arch/AArch64/Semantics/FLAGS.cpp](), [include/remill/Arch/AArch64/Runtime/State.h](), [tests/AArch64/Run.cpp](), [tests/AArch64/Tests.S]()

---

# Page: AArch32 Instruction Semantics

# AArch32 Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/options.cmake](cmake/options.cmake)
- [include/remill/Arch/AArch32/Runtime/State.h](include/remill/Arch/AArch32/Runtime/State.h)
- [include/remill/BC/ABI.h](include/remill/BC/ABI.h)
- [lib/Arch/AArch32/CMakeLists.txt](lib/Arch/AArch32/CMakeLists.txt)
- [lib/BC/ABI.cpp](lib/BC/ABI.cpp)

</details>



## Purpose and Scope

This page details the instruction semantic implementations for the AArch32 (32-bit ARM) architecture in Remill. It covers how ARM and Thumb instructions are defined using the `DEF_SEM` and `DEF_ISEL` macro system, the organization of semantic implementations, and ARM-specific features including conditional execution, Thumb instruction sets, and NEON vector operations.

For information about the AArch32 architecture implementation (decoding, register management), see [AArch32 Architecture](#2.3). For general information about how semantics are defined using macros and the templating system, see [Instruction Semantics](#4). For the runtime support and operators used in semantic implementations, see [Operators and Helpers](#6.3).

## AArch32 State Structure

The AArch32 state structure represents the complete architectural state that semantic functions operate on. This structure is central to all instruction semantics as it defines what registers, flags, and special-purpose state is available.

### State Structure Overview

```mermaid
graph TB
    subgraph "AArch32State Structure"
        STATE["AArch32State<br/>(complete CPU state)"]
        
        GPR["GPR<br/>(General Purpose Registers)"]
        NEON["NeonBank<br/>(SIMD Registers)"]
        SR["SR<br/>(System Registers)"]
        FPSCR["FPSCR<br/>(FP Status/Control)"]
    end
    
    subgraph "GPR Details"
        R0_R12["r0 - r12<br/>(General Purpose)"]
        R13["r13 (SP)<br/>(Stack Pointer)"]
        R14["r14 (LR)<br/>(Link Register)"]
        R15["r15 (PC)<br/>(Program Counter)"]
        PADDING["volatile uint32_t padding<br/>(prevents i64 casting)"]
    end
    
    subgraph "SR Details"
        NZCV["n, z, c, v<br/>(Condition Flags)"]
        CUMULATIVE["ixc, ofc, ufc, idc, ioc<br/>(Cumulative Exception Flags)"]
        Q_FLAG["q<br/>(Sticky Overflow)"]
        T_FLAG["t<br/>(Thumb Mode Indicator)"]
    end
    
    subgraph "NeonBank Details"
        Q0_Q15["q0 - q15<br/>(16 x 128-bit registers)"]
        DWORD_ACCESS["dwords.low_dword<br/>dwords.high_dword<br/>(64-bit access)"]
        WORD_ACCESS["words.ll_word, lh_word<br/>words.hl_word, hh_word<br/>(32-bit access)"]
    end
    
    STATE --> GPR
    STATE --> NEON
    STATE --> SR
    STATE --> FPSCR
    
    GPR --> R0_R12
    GPR --> R13
    GPR --> R14
    GPR --> R15
    GPR --> PADDING
    
    SR --> NZCV
    SR --> CUMULATIVE
    SR --> Q_FLAG
    SR --> T_FLAG
    
    NEON --> Q0_Q15
    NEON --> DWORD_ACCESS
    NEON --> WORD_ACCESS
```

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:26-174]()

### Register Structures

The state is composed of several key structures:

| Structure | Size | Purpose | Key Fields |
|-----------|------|---------|------------|
| `Reg` | 4 bytes | Individual 32-bit register | `dword` |
| `NeonReg` | 16 bytes | 128-bit SIMD register | `qword`, `dwords`, `words` |
| `GPR` | 528 bytes | General purpose register bank | `r0`-`r15` with padding |
| `SR` | 24 bytes | System/status registers | `n`, `z`, `c`, `v`, `q`, `t`, cumulative flags |
| `FPSCR` | 16 bytes | Floating-point status/control | `value` |
| `NeonBank` | 256 bytes | SIMD register file | `q0`-`q15` |

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:26-159]()

### GPR Layout and Padding Strategy

The GPR structure uses an important padding strategy to prevent LLVM optimizations from incorrectly treating pairs of registers as 64-bit values:

```mermaid
graph LR
    subgraph "GPR Memory Layout"
        P0["volatile<br/>uint32_t _0"] --> R0["Reg r0<br/>(4 bytes)"]
        R0 --> P1["volatile<br/>uint32_t _1"]
        P1 --> R1["Reg r1<br/>(4 bytes)"]
        R1 --> P2["volatile<br/>uint32_t _2"]
        P2 --> R2["Reg r2<br/>(4 bytes)"]
        R2 --> DOTS["..."]
        DOTS --> R15["Reg r15 (PC)<br/>(4 bytes)"]
    end
    
    NOTE["Each register is separated<br/>by volatile padding to prevent<br/>LLVM from casting to i64"]
    
    R0 -.-> NOTE
```

This design prevents LLVM from casting a `GPR` into an `i64` to access adjacent registers, which would violate the 32-bit semantics of AArch32.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:54-97]()

### Condition Flags and System Registers

The `SR` structure maintains ARM condition codes and status information:

```mermaid
graph TB
    subgraph "System Register (SR) Flags"
        CONDITION["Condition Code Flags"]
        CUMULATIVE_FLAGS["Cumulative Exception Flags"]
        SPECIAL["Special Flags"]
    end
    
    CONDITION --> N["n (Negative)<br/>bit 31 of result"]
    CONDITION --> Z["z (Zero)<br/>result == 0"]
    CONDITION --> C["c (Carry)<br/>unsigned overflow"]
    CONDITION --> V["v (oVerflow)<br/>signed overflow"]
    
    CUMULATIVE_FLAGS --> IXC["ixc (Inexact)"]
    CUMULATIVE_FLAGS --> OFC["ofc (Overflow)"]
    CUMULATIVE_FLAGS --> UFC["ufc (Underflow)"]
    CUMULATIVE_FLAGS --> IDC["idc (Input Denormal)"]
    CUMULATIVE_FLAGS --> IOC["ioc (Invalid Op)"]
    
    SPECIAL --> Q["q (Sticky Overflow)<br/>SIMD saturation"]
    SPECIAL --> T["t (Thumb Mode)<br/>0=ARM, 1=Thumb"]
```

Each flag is stored as a separate `uint8_t` with padding bytes between them, allowing semantic functions to read and write individual flags efficiently.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:100-127]()

### NEON Register Organization

NEON registers provide a flexible view over SIMD data:

```mermaid
graph TB
    subgraph "NeonReg Union (128 bits)"
        QWORD["qword<br/>(uint128_t)"]
        
        DWORDS["dwords union"]
        DLOW["low_dword<br/>(uint64_t)"]
        DHIGH["high_dword<br/>(uint64_t)"]
        
        WORDS["words union"]
        WLL["ll_word<br/>(uint32_t)"]
        WLH["lh_word<br/>(uint32_t)"]
        WHL["hl_word<br/>(uint32_t)"]
        WHH["hh_word<br/>(uint32_t)"]
    end
    
    QWORD -.->|"same memory"| DWORDS
    QWORD -.->|"same memory"| WORDS
    
    DWORDS --> DLOW
    DWORDS --> DHIGH
    
    WORDS --> WLL
    WORDS --> WLH
    WORDS --> WHL
    WORDS --> WHH
    
    WLL -.->|"overlaps"| DLOW
    WLH -.->|"overlaps"| DLOW
    WHL -.->|"overlaps"| DHIGH
    WHH -.->|"overlaps"| DHIGH
```

This union structure allows semantic functions to access NEON data at different granularities (128-bit, 64-bit, or 32-bit) without explicit conversions.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:31-48]()

### Complete State Structure

```mermaid
graph TB
    subgraph "AArch32State Memory Layout"
        BASE["ArchState<br/>(base class)"]
        GPR_FIELD["GPR gpr<br/>(528 bytes)"]
        NEON_FIELD["NeonBank neon<br/>(256 bytes)"]
        FPSCR_FIELD["FPSCR fpscr<br/>(16 bytes)"]
        SR_FIELD["SR sr<br/>(24 bytes)"]
        PADDING_FIELD["uint64_t _0<br/>(padding)"]
    end
    
    BASE --> GPR_FIELD
    GPR_FIELD --> NEON_FIELD
    NEON_FIELD --> FPSCR_FIELD
    FPSCR_FIELD --> SR_FIELD
    SR_FIELD --> PADDING_FIELD
    
    ALIAS["State<br/>(type alias)"] -.->|"typedef"| BASE
```

The complete `AArch32State` structure is carefully packed with `__attribute__((packed))` and aligned to 16-byte boundaries for SIMD operations.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:162-174]()

## Instruction Categories and Organization

AArch32 instruction semantics are organized by instruction set and functional category. The architecture supports both ARM (32-bit fixed-width) and Thumb (16-bit/32-bit variable-width) instruction encodings.

### ARM vs Thumb Instruction Sets

```mermaid
graph TB
    subgraph "AArch32 Instruction Sets"
        AARCH32["AArch32 Architecture"]
        
        ARM_SET["ARM Instruction Set<br/>(32-bit fixed width)"]
        THUMB_SET["Thumb Instruction Set<br/>(16/32-bit variable)"]
    end
    
    subgraph "ARM Characteristics"
        ARM_WIDTH["Always 32-bit encoding"]
        ARM_COND["Most instructions conditionally executable"]
        ARM_FULL["Full feature set"]
    end
    
    subgraph "Thumb Characteristics"
        THUMB_WIDTH["16-bit or 32-bit encoding"]
        THUMB_IT["IT blocks for conditional execution"]
        THUMB_DENSE["Higher code density"]
        THUMB2["Thumb-2 adds 32-bit instructions"]
    end
    
    subgraph "Mode Selection"
        T_BIT["SR.t flag<br/>(Thumb mode indicator)"]
        INTERWORK["BX/BLX instructions<br/>(mode switching)"]
    end
    
    AARCH32 --> ARM_SET
    AARCH32 --> THUMB_SET
    
    ARM_SET --> ARM_WIDTH
    ARM_SET --> ARM_COND
    ARM_SET --> ARM_FULL
    
    THUMB_SET --> THUMB_WIDTH
    THUMB_SET --> THUMB_IT
    THUMB_SET --> THUMB_DENSE
    THUMB_SET --> THUMB2
    
    ARM_SET -.->|"SR.t = 0"| T_BIT
    THUMB_SET -.->|"SR.t = 1"| T_BIT
    
    INTERWORK -.-> ARM_SET
    INTERWORK -.-> THUMB_SET
```

The `SR.t` flag in the system registers structure indicates the current instruction set mode. This flag is checked during instruction decoding and affects how the program counter advances.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:124](), [cmake/options.cmake:31]()

### Semantic Function Categories

AArch32 instruction semantics are typically organized into several functional categories:

```mermaid
graph TB
    subgraph "Instruction Semantic Categories"
        BINARY["BINARY<br/>(Arithmetic/Logical)"]
        BRANCH["BRANCH<br/>(Control Flow)"]
        DATAXFER["DATAXFER<br/>(Loads/Stores)"]
        NEON_CAT["NEON<br/>(SIMD Operations)"]
        FLOAT["FLOAT<br/>(FP Operations)"]
        SYSTEM["SYSTEM<br/>(Special/Status)"]
    end
    
    subgraph "BINARY Examples"
        ADD["ADD, SUB, RSB"]
        LOGIC["AND, ORR, EOR, BIC"]
        SHIFT["LSL, LSR, ASR, ROR"]
        MUL["MUL, MLA, UMULL"]
    end
    
    subgraph "BRANCH Examples"
        B_INSTR["B (branch)"]
        BL_INSTR["BL (branch and link)"]
        BX_INSTR["BX (branch and exchange)"]
        CBZ_INSTR["CBZ/CBNZ (Thumb)"]
    end
    
    subgraph "DATAXFER Examples"
        LDR_STR["LDR, STR"]
        LDM_STM["LDM, STM (multiple)"]
        PUSH_POP["PUSH, POP"]
        LDREX_STREX["LDREX, STREX (exclusive)"]
    end
    
    BINARY --> ADD
    BINARY --> LOGIC
    BINARY --> SHIFT
    BINARY --> MUL
    
    BRANCH --> B_INSTR
    BRANCH --> BL_INSTR
    BRANCH --> BX_INSTR
    BRANCH --> CBZ_INSTR
    
    DATAXFER --> LDR_STR
    DATAXFER --> LDM_STM
    DATAXFER --> PUSH_POP
    DATAXFER --> LDREX_STREX
```

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h]() (inferred from state structure and common ARM organization)

## Conditional Execution

One of the most distinctive features of ARM architecture is that most instructions can be conditionally executed based on condition codes. This is a fundamental aspect of AArch32 semantics.

### Condition Code Evaluation

```mermaid
graph TB
    subgraph "Condition Code System"
        INSTR["Instruction Encoding"]
        COND_FIELD["Condition Field<br/>(bits 31-28)"]
        
        FLAGS["Condition Flags"]
        N["state.sr.n"]
        Z["state.sr.z"]
        C["state.sr.c"]
        V["state.sr.v"]
    end
    
    subgraph "Condition Tests"
        EQ["EQ (0000): Z==1"]
        NE["NE (0001): Z==0"]
        CS["CS (0010): C==1"]
        CC["CC (0011): C==0"]
        MI["MI (0100): N==1"]
        PL["PL (0101): N==0"]
        VS["VS (0110): V==1"]
        VC["VC (0111): V==0"]
        HI["HI (1000): C==1 && Z==0"]
        LS["LS (1001): C==0 || Z==1"]
        GE["GE (1010): N==V"]
        LT["LT (1011): N!=V"]
        GT["GT (1100): Z==0 && N==V"]
        LE["LE (1101): Z==1 || N!=V"]
        AL["AL (1110): always"]
    end
    
    subgraph "Semantic Implementation"
        COND_CHECK["Evaluate condition<br/>at semantic entry"]
        EARLY_EXIT["Early return if false<br/>(ARM mode)"]
        IT_BLOCK["IT state management<br/>(Thumb mode)"]
    end
    
    INSTR --> COND_FIELD
    
    FLAGS --> N
    FLAGS --> Z
    FLAGS --> C
    FLAGS --> V
    
    COND_FIELD --> EQ
    COND_FIELD --> NE
    COND_FIELD --> CS
    COND_FIELD --> HI
    COND_FIELD --> GE
    COND_FIELD --> GT
    
    N --> GE
    V --> GE
    Z --> GT
    Z --> EQ
    C --> CS
    
    COND_CHECK --> EARLY_EXIT
    COND_CHECK --> IT_BLOCK
```

In ARM mode, the condition field is typically part of every instruction encoding. The semantic function evaluates the condition against the current flag state and returns early if the condition is not met, effectively making the instruction a no-op.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:102-109]()

### IT (If-Then) Blocks in Thumb

Thumb mode uses IT (If-Then) instruction blocks for conditional execution:

```mermaid
sequenceDiagram
    participant Decoder
    participant IT_Semantic as "IT Instruction Semantic"
    participant State as "AArch32State"
    participant Following as "Following Instructions"
    
    Decoder->>IT_Semantic: "IT<cond> xxx"
    IT_Semantic->>State: "Set IT state (implicit)"
    
    loop Up to 4 following instructions
        Following->>State: "Check IT state"
        alt Condition matches
            Following->>State: "Execute normally"
        else Condition fails
            Following->>State: "Skip execution"
        end
        Following->>State: "Update IT state"
    end
    
    State->>State: "Clear IT state"
```

The IT instruction establishes a condition that applies to the next 1-4 instructions. Each following instruction checks the IT state and may conditionally execute or skip. This is more complex than ARM's per-instruction condition field.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:124]() (t flag indicates Thumb mode)

## Semantic Implementation Patterns

### Basic Semantic Structure

AArch32 semantic functions follow the standard Remill pattern using `DEF_SEM` and `DEF_ISEL` macros (detailed in [Instruction Semantics](#4)):

```mermaid
graph TB
    subgraph "Semantic Function Definition"
        DEF_SEM["DEF_SEM(InstructionName, args...)"]
        
        READ_OPS["Read operands using<br/>Read() operators"]
        COMPUTE["Perform operation using<br/>typed operators"]
        WRITE_RESULT["Write result using<br/>Write() operators"]
        UPDATE_FLAGS["Update condition flags<br/>if instruction has 'S' suffix"]
    end
    
    subgraph "Instruction Selection"
        DEF_ISEL["DEF_ISEL(InstructionName)<br/>=<br/>EncodingPattern"]
    end
    
    subgraph "Operand Access"
        REG_READ["Read(REG_RN)<br/>→ state.gpr.r[n].dword"]
        IMM_READ["Read(IMM)<br/>→ immediate value"]
        MEM_READ["Read(MEM)<br/>→ __remill_read_memory_*"]
    end
    
    DEF_SEM --> READ_OPS
    READ_OPS --> COMPUTE
    COMPUTE --> WRITE_RESULT
    WRITE_RESULT --> UPDATE_FLAGS
    
    DEF_ISEL -.->|"matches to"| DEF_SEM
    
    READ_OPS --> REG_READ
    READ_OPS --> IMM_READ
    READ_OPS --> MEM_READ
```

**Sources:** [include/remill/BC/ABI.h:26-44]()

### Flag Update Patterns

Instructions with the 'S' suffix update condition flags based on the result:

```mermaid
graph TB
    subgraph "Flag Update for Arithmetic"
        RESULT["Computed Result<br/>(e.g., ADD result)"]
        
        N_UPDATE["state.sr.n = SignBit(result)"]
        Z_UPDATE["state.sr.z = (result == 0)"]
        C_UPDATE["state.sr.c = CarryOut<br/>(unsigned overflow)"]
        V_UPDATE["state.sr.v = Overflow<br/>(signed overflow)"]
    end
    
    subgraph "Flag Update for Logic"
        LOGIC_RESULT["Computed Result<br/>(e.g., AND result)"]
        
        LN_UPDATE["state.sr.n = SignBit(result)"]
        LZ_UPDATE["state.sr.z = (result == 0)"]
        LC_PRESERVE["state.sr.c = unchanged<br/>(or from shifter)"]
        LV_PRESERVE["state.sr.v = unchanged"]
    end
    
    subgraph "Operators Used"
        SIGN_BIT["SignBit() helper"]
        ZERO_CHECK["result == 0"]
        CARRY_CALC["Carry calculation<br/>(architecture specific)"]
        OVERFLOW_CALC["Overflow calculation<br/>(XOR of carries)"]
    end
    
    RESULT --> N_UPDATE
    RESULT --> Z_UPDATE
    RESULT --> C_UPDATE
    RESULT --> V_UPDATE
    
    LOGIC_RESULT --> LN_UPDATE
    LOGIC_RESULT --> LZ_UPDATE
    LOGIC_RESULT --> LC_PRESERVE
    LOGIC_RESULT --> LV_PRESERVE
    
    N_UPDATE --> SIGN_BIT
    Z_UPDATE --> ZERO_CHECK
    C_UPDATE --> CARRY_CALC
    V_UPDATE --> OVERFLOW_CALC
```

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:102-109]()

### Memory Access Patterns

Memory operations use the Remill intrinsic system:

```mermaid
graph TB
    subgraph "Load Operation"
        LOAD["LDR instruction<br/>semantic function"]
        
        CALC_ADDR["Calculate effective address<br/>base + offset/index"]
        READ_MEM["memory = __remill_read_memory_32<br/>(memory, addr, &value)"]
        WRITE_REG["Write(REG_RD, value)"]
        UPDATE_BASE["Update base register<br/>(if writeback)"]
    end
    
    subgraph "Store Operation"
        STORE["STR instruction<br/>semantic function"]
        
        SCALC_ADDR["Calculate effective address<br/>base + offset/index"]
        READ_REG["value = Read(REG_RT)"]
        WRITE_MEM["memory = __remill_write_memory_32<br/>(memory, addr, value)"]
        SUPDATE_BASE["Update base register<br/>(if writeback)"]
    end
    
    subgraph "Multiple Transfer"
        LDM_STM["LDM/STM instructions"]
        
        LOOP["Loop over register list"]
        INCREMENT["Increment address by 4<br/>for each register"]
        LOAD_STORE["Load or store each<br/>register sequentially"]
    end
    
    LOAD --> CALC_ADDR
    CALC_ADDR --> READ_MEM
    READ_MEM --> WRITE_REG
    WRITE_REG --> UPDATE_BASE
    
    STORE --> SCALC_ADDR
    SCALC_ADDR --> READ_REG
    READ_REG --> WRITE_MEM
    WRITE_MEM --> SUPDATE_BASE
    
    LDM_STM --> LOOP
    LOOP --> INCREMENT
    INCREMENT --> LOAD_STORE
```

Memory operations must thread the memory pointer through all operations to maintain proper ordering (see [Intrinsics and Memory Access](#6.1)).

**Sources:** [include/remill/BC/ABI.h:34]()

## NEON/SIMD Instruction Semantics

NEON instructions operate on the SIMD register file and implement packed data operations:

```mermaid
graph TB
    subgraph "NEON Register Access"
        QREG["Q Register (128-bit)<br/>state.neon.q[n]"]
        DREG["D Register (64-bit)<br/>state.neon.q[n/2].dwords.*"]
        SREG["S Register (32-bit)<br/>state.neon.q[n/4].words.*"]
    end
    
    subgraph "NEON Operation Types"
        ARITHMETIC["Arithmetic<br/>VADD, VSUB, VMUL, VDIV"]
        COMPARE["Comparison<br/>VCEQ, VCGT, VCGE"]
        LOGICAL["Logical<br/>VAND, VORR, VEOR, VBIC"]
        SHIFT_VEC["Shifts<br/>VSHL, VSHR, VSRA"]
        CONVERT["Conversion<br/>VCVT, VMOV"]
        LOAD_STORE["Load/Store<br/>VLD1-4, VST1-4"]
    end
    
    subgraph "Element Size Variants"
        SIZE8["8-bit elements<br/>(16 per Q register)"]
        SIZE16["16-bit elements<br/>(8 per Q register)"]
        SIZE32["32-bit elements<br/>(4 per Q register)"]
        SIZE64["64-bit elements<br/>(2 per Q register)"]
    end
    
    QREG -.->|"full access"| ARITHMETIC
    DREG -.->|"64-bit ops"| ARITHMETIC
    SREG -.->|"32-bit ops"| ARITHMETIC
    
    ARITHMETIC --> SIZE8
    ARITHMETIC --> SIZE16
    ARITHMETIC --> SIZE32
    ARITHMETIC --> SIZE64
```

NEON semantics must handle different element sizes and often have multiple variants of the same operation for different data types (integer vs floating-point, signed vs unsigned).

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:31-159]()

### FPSCR Register

The Floating-Point Status and Control Register maintains floating-point exception flags:

```mermaid
graph TB
    subgraph "FPSCR Structure"
        FPSCR_VAL["FPSCR.value<br/>(uint32_t)"]
        
        SYNC["Synced to SR flags<br/>by Ghidra/Sleigh"]
    end
    
    subgraph "Exception Flags (Cumulative)"
        IOC_FLAG["IOC: Invalid Operation"]
        DZC_FLAG["DZC: Divide by Zero"]
        OFC_FLAG["OFC: Overflow"]
        UFC_FLAG["UFC: Underflow"]
        IXC_FLAG["IXC: Inexact"]
        IDC_FLAG["IDC: Input Denormal"]
    end
    
    subgraph "Control Bits"
        RMODE["Rounding Mode"]
        FZ["Flush to Zero"]
        DN["Default NaN"]
        AHP["Alternative Half-Precision"]
    end
    
    FPSCR_VAL --> IOC_FLAG
    FPSCR_VAL --> OFC_FLAG
    FPSCR_VAL --> UFC_FLAG
    FPSCR_VAL --> IXC_FLAG
    FPSCR_VAL --> IDC_FLAG
    
    FPSCR_VAL --> RMODE
    FPSCR_VAL --> FZ
    FPSCR_VAL --> DN
    FPSCR_VAL --> AHP
    
    SYNC -.-> IOC_FLAG
    SYNC -.-> OFC_FLAG
    SYNC -.-> UFC_FLAG
    SYNC -.-> IDC_FLAG
```

The FPSCR is maintained as a 32-bit value that gets synchronized to individual SR cumulative flags. This is particularly important for Sleigh-based semantics which may manipulate FPSCR directly.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:130-136]()

## Special Registers and Cumulative Flags

AArch32 maintains several cumulative exception flags that persist across instructions:

| Flag | Semantic Name | Purpose | Related Instructions |
|------|---------------|---------|---------------------|
| `ixc` | Inexact | Set when FP result not exact | FP arithmetic |
| `ofc` | Overflow | Set when FP overflow occurs | FP arithmetic |
| `ufc` | Underflow | Set when FP underflow occurs | FP arithmetic |
| `idc` | Input Denormal | Set when denormal input detected | FP arithmetic |
| `ioc` | Invalid Operation | Set when invalid FP operation | FP arithmetic, SIMD |
| `q` | Sticky Overflow | Set when SIMD saturation occurs | SIMD saturating ops |

These flags are "sticky" - once set, they remain set until explicitly cleared by software. Semantic functions set these flags as appropriate but never clear them automatically.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:111-122]()

## Relationship to Other Systems

```mermaid
graph TB
    subgraph "Semantic Definition Layer"
        SEM_FILES["AArch32 Semantic Files<br/>(DEF_SEM implementations)"]
        OPERATORS["Operators.h helpers<br/>(Read, Write, UAdd, etc.)"]
    end
    
    subgraph "Architecture Layer"
        AARCH32_ARCH["AArch32Arch class<br/>(decoding, state layout)"]
        INSTRUCTION["Instruction objects<br/>(decoded operands)"]
    end
    
    subgraph "Lifting Layer"
        INSTR_LIFTER["InstructionLifter<br/>(matches ISEL to semantic)"]
        LLVM_IR["LLVM IR generation<br/>(CallInst to semantic func)"]
    end
    
    subgraph "Runtime Layer"
        STATE_STRUCT["AArch32State struct<br/>(runtime state layout)"]
        INTRINSICS["__remill_* intrinsics<br/>(memory, control flow)"]
    end
    
    subgraph "Testing Layer"
        TESTS["Thumb test suite<br/>(TEST_BEGIN macros)"]
        SLEIGH_TESTS["Sleigh Thumb tests<br/>(cross-platform)"]
    end
    
    SEM_FILES --> OPERATORS
    SEM_FILES --> STATE_STRUCT
    OPERATORS --> INTRINSICS
    
    AARCH32_ARCH --> INSTRUCTION
    AARCH32_ARCH --> STATE_STRUCT
    
    INSTRUCTION --> INSTR_LIFTER
    SEM_FILES --> INSTR_LIFTER
    INSTR_LIFTER --> LLVM_IR
    
    LLVM_IR --> TESTS
    STATE_STRUCT --> TESTS
    
    TESTS -.->|"validates"| SEM_FILES
    SLEIGH_TESTS -.->|"validates"| SEM_FILES
```

The AArch32 instruction semantics interact with multiple other Remill systems:

- **Architecture Layer** ([AArch32 Architecture](#2.3)): Provides decoded instructions and state structure definition
- **Lifting System** ([Instruction Lifter](#3.2)): Matches semantic functions to decoded instructions
- **Runtime Support** ([Intrinsics](#6.1), [State Structures](#6.2)): Provides memory model and state layout
- **Testing Framework** ([AArch64 Testing Framework](#5.2)): Validates semantic correctness through dual execution

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h](), [lib/Arch/AArch32/CMakeLists.txt:15](), [cmake/options.cmake:31]()

## Runtime Considerations

### Alignment Requirements

The state structure uses specific alignment requirements:

```mermaid
graph LR
    subgraph "Alignment Specifications"
        AARCH32["AArch32State<br/>alignas(16)"]
        NEON_BANK["NeonBank<br/>alignas(16)"]
        GPR_STRUCT["GPR<br/>alignas(8)"]
        SR_STRUCT["SR<br/>alignas(8)"]
        
        REASON["Required for:<br/>- SIMD load/store<br/>- Efficient access<br/>- ABI compliance"]
    end
    
    AARCH32 --> REASON
    NEON_BANK --> REASON
    GPR_STRUCT -.->|"less strict"| REASON
    SR_STRUCT -.->|"less strict"| REASON
```

The 16-byte alignment for `AArch32State` and `NeonBank` ensures that SIMD load/store operations can be performed efficiently and that the state structure is ABI-compliant.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:54-172]()

### Packed Structures

All AArch32 structures use `__attribute__((packed))` to ensure predictable memory layout:

```mermaid
graph TB
    PACKED["__attribute__((packed))<br/>on all structures"]
    
    PREVENT["Prevents compiler from:<br/>- Adding padding<br/>- Reordering fields<br/>- Optimizing layout"]
    
    ENSURE["Ensures:<br/>- Consistent offsets<br/>- Cross-module compatibility<br/>- Bitcode stability"]
    
    PACKED --> PREVENT
    PREVENT --> ENSURE
```

This is critical because the state structure is shared between the compiled semantic bitcode and runtime code that may be compiled separately.

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:28-172]()

## Integration with Sleigh Decoder

AArch32 semantics can also be generated from Sleigh specifications, particularly for Thumb instructions:

```mermaid
graph TB
    subgraph "Sleigh-Based Thumb Support"
        SLEIGH_SPEC["Ghidra Sleigh<br/>Thumb specification"]
        PCODE["P-code operations"]
        SLEIGH_LIFTER["SleighLifter<br/>(P-code to LLVM IR)"]
    end
    
    subgraph "State Mapping"
        PCODE_STATE["P-code register names"]
        REMILL_STATE["AArch32State<br/>structure fields"]
        MAPPING["Register mapping<br/>configuration"]
    end
    
    subgraph "Testing"
        THUMB_TESTS["REMILL_ENABLE_TESTING_SLEIGH_THUMB"]
        CROSS_PLATFORM["Cross-platform validation"]
    end
    
    SLEIGH_SPEC --> PCODE
    PCODE --> SLEIGH_LIFTER
    
    SLEIGH_LIFTER --> PCODE_STATE
    PCODE_STATE --> MAPPING
    MAPPING --> REMILL_STATE
    
    REMILL_STATE --> THUMB_TESTS
    SLEIGH_LIFTER --> THUMB_TESTS
    THUMB_TESTS --> CROSS_PLATFORM
```

The Sleigh integration allows Remill to support Thumb instructions through Ghidra's processor specifications, providing an alternative to hand-written semantics. The P-code operations are mapped to AArch32State fields and LLVM IR is generated accordingly.

**Sources:** [cmake/options.cmake:31]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S](tests/AArch64/BINARY/FMADD_t_FLOATDP3.S)
- [tests/AArch64/Tests.S](tests/AArch64/Tests.S)
- [tests/X86/Run.cpp](tests/X86/Run.cpp)
- [tests/X86/Tests.S](tests/X86/Tests.S)

</details>



The Testing Framework in Remill provides a mechanism to validate the correctness of instruction lifting by comparing the behavior of natively executed instructions against their lifted counterparts. This page explains how tests are defined, organized, executed, and verified within Remill.

For information about architecture-specific test implementations, see the X86 Testing ([5.1](#5.1)), AArch64 Testing ([5.2](#5.2)), and Thumb Instruction Testing ([5.3](#5.3)) pages.

## Overview

The testing framework operates on a simple principle: execute the same code both natively and in the lifted form (as LLVM IR), then compare the resulting machine states to ensure they match. This approach validates that Remill's translation of machine code to LLVM IR preserves the semantics of the original instructions.

```mermaid
flowchart TD
    subgraph "Test Definition"
        A["Assembly Test Cases<br>(.S files)"]
        B["Test Macros<br>(TEST_BEGIN, TEST_END)"]
        C["Test Inputs"]
    end

    subgraph "Native Execution"
        D["Save Initial State"]
        E["Execute Native Test"]
        F["Save Post-Execution State"]
    end

    subgraph "Lifted Execution"
        G["Reset to Initial State"]
        H["Execute Lifted Code<br>(from LLVM IR)"]
        I["Record Final State"]
    end

    subgraph "Verification"
        J["Compare States<br>(Registers, Flags, Memory)"]
        K["Report Results"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [tests/X86/Run.cpp:112-167](), [tests/X86/Tests.S:41-101]()

## Test Case Definition

Test cases are defined in architecture-specific assembly files using a set of macros. Each test specifies a set of instructions to be tested, along with inputs to be used during testing.

### Test Macros

The core macros for defining tests are:

- `TEST_BEGIN`: Marks the start of a test case, registering it in a test table
- `TEST_END`: Marks the end of a test case
- `TEST_INPUTS`: Specifies the input values to use for testing

```mermaid
classDiagram
    class "TestInfo" {
        +test_begin: Function pointer
        +test_end: Function pointer
        +test_name: String
        +args_begin: Pointer
        +args_end: Pointer
        +num_args: Integer
        +ignored_flags_mask: Integer
    }

    class "Test Assembly" {
        +TEST_BEGIN macro
        +TEST_END macro
        +TEST_INPUTS macro
    }

    "Test Assembly" --> "TestInfo" : Creates
```

Sources: [tests/X86/Tests.S:53-101](), [tests/AArch64/Tests.S:54-104]()

### Example Test Definition

Tests are defined in architecture-specific assembly files:

```
TEST_BEGIN(FMADD_S_FLOATDP3, fmadd_s_pos_floatdp3, 2)
TEST_INPUTS(
    0x00000000, 0x00000000,
    0x00000000, 0x00000001,
    0x3fffffff, 0x3fffffff)
    
    fmov s0, ARG1_32
    fmov s1, ARG2_32
    fmov s2, #0x22
    fmadd s3, s0, s1, s2
TEST_END
```

This defines a test for the AArch64 `fmadd` instruction with floating-point inputs, specifying 2 arguments per test case.

Sources: [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:18-36]()

## Test Infrastructure

The testing framework uses several key components to execute and verify tests.

### Test Registration and Discovery

Tests are registered into architecture-specific tables (e.g., `__x86_test_table`, `__aarch64_test_table`) at compile time. The test runner discovers and loads these tests at runtime.

```mermaid
flowchart TD
    A["Test Definitions<br>(.S files)"] --> B["Compiler"]
    B --> C["Test Binary"]
    C --> D["Test Table Sections<br>(__x86_test_table,<br>__aarch64_test_table)"]
    D --> E["Test Runner"]
    E --> F["Test Discovery<br>(dlopen/dlsym)"]
    F --> G["Test Execution"]
```

Sources: [tests/X86/Run.cpp:1281-1299](), [tests/X86/Tests.S:320-323](), [tests/AArch64/Tests.S:220-221]()

### State Management

The framework manages three key state structures:

- `gLiftedState`: The initial state before testing and the final state after lifted execution
- `gNativeState`: The state after native execution
- `gStackSwitcher`: Used to switch stacks between native and lifted execution

```mermaid
graph TD
    subgraph "Memory Structures"
        A["gLiftedState<br>(Initial & Lifted Final State)"]
        B["gNativeState<br>(Native Final State)"]
        C["gLiftedStack<br>(Stack for Lifted Execution)"]
        D["gNativeStack<br>(Stack for Native Execution)"]
        E["gRandomStack<br>(Initial Random Stack State)"]
    end
    
    subgraph "Execution Flow"
        F["Save Initial State"]
        G["Execute Native Test"]
        H["Save Native State"]
        I["Reset Stack"]
        J["Execute Lifted Test"]
        K["Compare States"]
    end
    
    F --> A
    G --> D
    H --> B
    I --> E
    J --> A
    J --> C
    A --> K
    B --> K
    C --> K
    D --> K
```

Sources: [tests/X86/Run.cpp:62-71](), [tests/X86/Run.cpp:102-103]()

## Test Execution Process

The test execution process follows a fixed sequence:

1. Initialize test environment
2. For each test case:
   - For each input combination:
     - For each flag state:
       - Execute the test natively and record the state
       - Execute the test in lifted form and record the state
       - Compare the states
3. Report test results

```mermaid
sequenceDiagram
    participant TR as TestRunner
    participant NT as NativeTest
    participant LT as LiftedTest
    participant CM as StateComparison
    
    TR->>TR: Initialize environment
    loop For each test case
        loop For each input combination
            loop For each flag state
                TR->>TR: Set up test environment
                TR->>NT: Execute test natively
                NT-->>TR: Return to test runner
                TR->>TR: Save native state
                TR->>TR: Reset to initial state
                TR->>LT: Execute lifted test
                LT-->>TR: Return to test runner
                TR->>CM: Compare states
                CM-->>TR: Report differences
            end
        end
    end
    TR->>TR: Report test results
```

Sources: [tests/X86/Run.cpp:771-815](), [tests/X86/Run.cpp:1112-1167]()

### Native Test Execution

The native test execution flow:

1. Initialize stack and flags
2. Save the initial machine state in `gLiftedState`
3. Switch to the test stack
4. Execute the native test code
5. Save the post-execution state in `gNativeState`
6. Handle any exceptions via signal handlers

Sources: [tests/X86/Run.cpp:201-316](), [tests/X86/Tests.S:199-307]()

### Lifted Test Execution

The lifted test execution flow:

1. Reset to the initial machine state
2. Load the lifted function corresponding to the test
3. Execute the lifted function
4. Compare the resulting state with the native post-execution state

Sources: [tests/X86/Run.cpp:826-840]()

## State Comparison Logic

The framework performs a detailed comparison of machine states to ensure that lifted code behaves identically to native code.

### Components Compared

The comparison includes:

- General-purpose registers
- Floating-point registers
- SIMD registers (MMX, XMM, etc.)
- Flag registers (RFLAGS, EFLAGS)
- Memory state (stack contents)

```mermaid
flowchart TD
    subgraph "State Comparison"
        A["Compare Register States"]
        B["Compare Flag States"]
        C["Compare Memory States"]
        D["Report Differences"]
    end

    subgraph "Register Comparison"
        E["General Purpose Registers"]
        F["Floating Point Registers"]
        G["SIMD Registers"]
    end

    subgraph "Flag Comparison"
        H["Status Flags (CF, PF, ZF, etc.)"]
        I["Control Flags (DF, etc.)"]
    end

    subgraph "Memory Comparison"
        J["Stack Contents"]
    end

    A --> E
    A --> F
    A --> G
    B --> H
    B --> I
    C --> J
    
    E --> D
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
```

Sources: [tests/X86/Run.cpp:964-975](), [tests/X86/Run.cpp:1095-1109]()

### Comparison Tolerance

The framework allows for some flexibility in comparing floating-point values to account for minor precision differences:

```cpp
if (lifted_st != native_st) {
    if (std::abs(lifted_st - native_st) <= 1e-14) {
        lifted_state->st.elems[i].val = native_st;  // Hide the inconsistency.
    }
}
```

Sources: [tests/X86/Run.cpp:957-962]()

## Error Handling and Signal Management

The testing framework includes robust error handling to manage exceptions and signals that may occur during test execution:

1. Signal handlers for SIGSEGV, SIGBUS, SIGFPE, etc.
2. Recovery mechanisms to capture state after exceptions
3. Support for detecting and handling unsupported instructions

```mermaid
flowchart TD
    A["Test Execution"] --> B{"Exception<br>Occurs?"}
    B -->|Yes| C["Signal Handler"]
    B -->|No| D["Complete Execution"]
    C --> E["Recover State"]
    E --> F["Report Error"]
    F --> G["Continue Testing"]
    D --> G
```

Sources: [tests/X86/Run.cpp:1178-1270]()

## Test Configuration and Integration

The testing framework is integrated with the overall build system:

```mermaid
flowchart LR
    A["CMake Configuration"] --> B["Test Compilation"]
    B --> C["Test Discovery"]
    C --> D["Test Execution"]
    D --> E["Test Reporting"]
    
    subgraph "CMake Configuration"
        F["REMILL_ENABLE_TESTING"]
        G["REMILL_ENABLE_TESTING_X86"]
        H["REMILL_ENABLE_TESTING_AARCH64"]
        I["REMILL_ENABLE_TESTING_SLEIGH_THUMB"]
    end
    
    F --> G
    F --> H
    F --> I
```

Sources: [CMakeLists.txt:28-30](), [CMakeLists.txt:351-367]()

## Architecture-Specific Test Infrastructure

The testing framework supports multiple architectures, each with its own test runner and test cases:

| Architecture | Test Directory | Test Runner | Test Cases |
|--------------|---------------|-------------|------------|
| X86/AMD64 | `tests/X86/` | `tests/X86/Run.cpp` | `tests/X86/Tests.S` and subdirectories |
| AArch64 | `tests/AArch64/` | `tests/AArch64/Run.cpp` | `tests/AArch64/Tests.S` and subdirectories |
| AArch32/Thumb | `tests/Thumb/` | `tests/Thumb/Run.cpp` | `tests/Thumb/Tests.S` |
| SPARC | `tests/SPARC/` | N/A | N/A |

Sources: [CMakeLists.txt:358-366]()

## Conclusion

The Remill testing framework provides a comprehensive system for validating the correctness of instruction lifting across multiple architectures. By executing identical code both natively and in lifted form, then comparing the resulting machine states, the framework ensures that Remill's translation preserves the semantics of machine instructions.

This testing approach is critical for maintaining Remill's reliability as a binary translation tool, ensuring that lifted code behaves identically to the original machine code across the wide range of supported instructions and architectures.

---

# Page: X86 Testing Framework

# X86 Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/X86/Run.cpp](tests/X86/Run.cpp)
- [tests/X86/Tests.S](tests/X86/Tests.S)

</details>



## Purpose and Scope

This document describes the X86-specific testing infrastructure that validates instruction semantics by comparing native execution with lifted execution. The framework executes the same test case twice: once natively on the host CPU, and once through lifted bitcode, then compares the resulting architectural state to ensure semantic equivalence.

For information about AArch64-specific testing, see [AArch64 Testing Framework](#5.2). For general test execution mechanics and state comparison algorithms, see [Test Execution and State Comparison](#5.3). For guidance on writing new test cases, see [Writing Test Cases](#5.4).

## Test Definition System

### Test Registration Macros

Tests are defined in assembly using three primary macros that handle registration, test body definition, and input specification.

**TEST_BEGIN Macro**

The `TEST_BEGIN` macro ([tests/X86/Tests.S:53-77]()) defines the start of a test function and registers it into the `__x86_test_table` section. The macro creates:

- A global function symbol with the naming convention `<instr_name>_<num_args>`
- A `TestInfo` structure in the `__x86_test_table` section containing test metadata
- A string constant with the test name in the constant section

```
TEST_BEGIN(instr_name, num_args)
```

The macro expands to generate multiple data entries:
- Pointer to test begin address (`3:` label)
- Pointer to test end address (`6:` label)
- Pointer to test name string (`2:` label)
- Pointer to input arguments (`4:` label)
- Pointer to input arguments end (`5:` label)
- Number of arguments

**TEST_END Macro**

The `TEST_END` macro ([tests/X86/Tests.S:83-101]()) marks the end of a test and returns control to the framework. In non-generator mode, it jumps to `__x86_save_state_after` to capture the native state. In generator mode (when `IN_TEST_GENERATOR` is defined), it generates an undefined instruction (`ud2`) to mark the boundary.

**TEST_INPUTS Macro**

The `TEST_INPUTS` macro ([tests/X86/Tests.S:119-126]()) specifies the input arguments for a test. It places argument values in the data section with 8-byte alignment, followed by three null entries to allow safe overflow when accessing arguments.

```
TEST_INPUTS(value1, value2, value3, ...)
```

**Sources:** [tests/X86/Tests.S:53-126]()

### Test Table Structure

```mermaid
graph TB
    subgraph "Assembly Test Definition"
        TEST_BEGIN["TEST_BEGIN(ADD, 2)"]
        TEST_BODY["Test Assembly Code"]
        TEST_INPUTS_DEF["TEST_INPUTS(0x1, 0x2, ...)"]
        TEST_END["TEST_END"]
    end
    
    subgraph "__x86_test_table Section"
        TABLE_BEGIN["__x86_test_table_begin"]
        ENTRY1["TestInfo Entry 1<br/>.quad test_begin<br/>.quad test_end<br/>.quad test_name<br/>.quad args_begin<br/>.quad args_end<br/>.quad num_args"]
        ENTRY2["TestInfo Entry 2"]
        ENTRYN["TestInfo Entry N"]
        TABLE_END["__x86_test_table_end"]
    end
    
    subgraph "Test Code Section"
        FUNC_START["3: Function Start"]
        FUNC_CODE["Instruction Under Test"]
        FUNC_END["6: Function End"]
    end
    
    subgraph "Data Sections"
        NAME_STR["2: Test Name String"]
        ARGS_DATA["4: Argument Values<br/>5: End Marker"]
    end
    
    TEST_BEGIN --> TABLE_BEGIN
    TEST_BODY --> FUNC_CODE
    TEST_INPUTS_DEF --> ARGS_DATA
    TEST_END --> FUNC_END
    
    ENTRY1 --> FUNC_START
    ENTRY1 --> FUNC_END
    ENTRY1 --> NAME_STR
    ENTRY1 --> ARGS_DATA
    
    TABLE_BEGIN --> ENTRY1
    ENTRY1 --> ENTRY2
    ENTRY2 --> ENTRYN
    ENTRYN --> TABLE_END
```

The test table is bracketed by `__x86_test_table_begin` and `__x86_test_table_end` symbols ([tests/X86/Tests.S:320-324](), [tests/X86/Tests.S:569-571]()). Each entry is 128-byte aligned and contains pointers to all test metadata.

**Sources:** [tests/X86/Tests.S:41-101](), [tests/X86/Tests.S:320-324](), [tests/X86/Tests.S:569-571]()

### Additional Test Macros

**TEST_IGNORE_FLAGS**

The `TEST_IGNORE_FLAGS` macro ([tests/X86/Tests.S:111-114]()) allows tests to specify flags that should be ignored during comparison. This is useful for undefined flag behavior where native and lifted implementations may differ.

**Architecture-Specific Variants**

- `TEST_BEGIN_64` / `TEST_END_64`: Only generates tests for 64-bit mode ([tests/X86/Tests.S:129-139]())
- `TEST_BEGIN_MEM` / `TEST_END_MEM`: Disabled on macOS to avoid memory access issues ([tests/X86/Tests.S:141-155]())

**Sources:** [tests/X86/Tests.S:111-155]()

## Test Execution Architecture

### Execution Flow Overview

```mermaid
sequenceDiagram
    participant GTest as "Google Test Framework"
    participant Runner as "InstrTest::SemanticsMatchNative"
    participant Invoke as "InvokeTestCase"
    participant DoInvoke as "DoInvokeTestCase"
    participant Native as "Native Test Code"
    participant SaveAfter as "__x86_save_state_after"
    participant Lifted as "Lifted Test Function"
    
    GTest->>Runner: Execute test with args
    
    Note over Runner: Initialize gLiftedState
    Note over Runner: Set gTestToRun, gStackSwitcher
    
    Runner->>Invoke: InvokeTestCase(arg1, arg2, arg3)
    
    Note over Invoke: Save caller registers
    
    Invoke->>DoInvoke: Call DoInvokeTestCase
    
    Note over DoInvoke: Initialize FPU (fninit, fldz)
    Note over DoInvoke: Set vector registers
    Note over DoInvoke: Set RFLAGS from gRflagsForTest
    
    DoInvoke->>DoInvoke: Stack switch via gStackSwitcher
    DoInvoke->>DoInvoke: Save state to gLiftedState
    DoInvoke->>Native: Jump to gTestToRun
    
    Native->>Native: Execute instruction
    Native->>SaveAfter: Jump to __x86_save_state_after
    
    SaveAfter->>SaveAfter: Save state to gNativeState
    SaveAfter->>SaveAfter: Stack switch back
    SaveAfter-->>Invoke: Return
    
    Invoke-->>Runner: Return with native state captured
    
    Note over Runner: Copy gNativeStack
    Note over Runner: Reset gLiftedStack
    
    Runner->>Lifted: Call lifted_func(gLiftedState, pc, memory)
    
    Lifted->>Lifted: Execute lifted semantics
    Lifted-->>Runner: Return with modified gLiftedState
    
    Runner->>Runner: Compare gLiftedState vs gNativeState
    Runner->>Runner: Compare gLiftedStack vs gNativeStack
    Runner-->>GTest: Report match/mismatch
```

**Sources:** [tests/X86/Run.cpp:1203-1259](), [tests/X86/Run.cpp:261-308](), [tests/X86/Run.cpp:861-934]()

### InvokeTestCase Mechanism

The `InvokeTestCase` function ([tests/X86/Run.cpp:261-296]()) serves as the entry point for native test execution. It:

1. Saves all general-purpose registers (`rax` through `r15`)
2. Calls `DoInvokeTestCase` which performs the actual test setup and execution
3. Restores all general-purpose registers after test completion
4. Returns control to the test runner

This register preservation ensures that the test infrastructure itself doesn't interfere with the test's register state.

**DoInvokeTestCase Setup**

The `DoInvokeTestCase` function ([tests/X86/Tests.S:202-258]()) performs critical initialization:

1. **FPU Initialization** ([tests/X86/Tests.S:217-229]()): Resets the FPU and fills the FP stack with +0.0, then resets again to clear the tag word. This allows distinguishing between MMX and x87 tests.

2. **Vector Register Initialization** ([tests/X86/Tests.S:233-240]()): Loads vector registers with predefined data from `vec_data` to detect zeroing behavior.

3. **RFLAGS Setup** ([tests/X86/Tests.S:243-244]()): Loads flags from `gRflagsForTest` to test with specific flag combinations.

4. **Stack Switching** ([tests/X86/Tests.S:246]()): Exchanges the stack pointer with `gStackSwitcher` to execute on the recording stack.

5. **State Capture** ([tests/X86/Tests.S:253-255]()): Saves the current machine state to `gLiftedState` by including the generated `SaveState.S` file.

6. **Test Dispatch** ([tests/X86/Tests.S:257]()): Indirect jump to the test code via `gTestToRun`.

**Sources:** [tests/X86/Tests.S:202-258](), [tests/X86/Run.cpp:261-296]()

### Stack Management

The framework uses multiple stack structures to enable dual execution:

```mermaid
graph TB
    subgraph "Stack Structures"
        RANDOM["gRandomStack<br/>Initial random data"]
        LIFTED["gLiftedStack<br/>Lifted execution stack"]
        NATIVE["gNativeStack<br/>Native execution result"]
        SIG["gSigStack<br/>Signal handler stack"]
    end
    
    subgraph "Stack Switching Flow"
        NORMAL["Normal Runtime Stack"]
        SWITCHER["gStackSwitcher<br/>Exchange pointer"]
        RECORDING["Recording Stack<br/>(gLiftedStack)"]
    end
    
    RANDOM -->|"memcpy before test"| LIFTED
    LIFTED -->|"Native execution"| NATIVE
    RANDOM -->|"memcpy before lifted"| LIFTED
    
    NORMAL -->|"xchg RSP, gStackSwitcher"| RECORDING
    RECORDING -->|"xchg RSP, gStackSwitcher"| NORMAL
    
    SIG -.->|"sigaltstack"| NORMAL
```

**Stack Structure Definition**

The `Stack` structure ([tests/X86/Run.cpp:57-61]()) is 128-byte aligned and contains:
- 128-byte redzone before the stack
- Stack bytes (multiple of 128 bytes, size based on `REMILL_SIGSTKSZ`)
- 128-byte redzone after the stack

The stack boundaries are tracked by `gStackBase` and `gStackLimit` ([tests/X86/Run.cpp:76-80]()) for bounds checking in the `AccessMemory` function.

**Sources:** [tests/X86/Run.cpp:57-80](), [tests/X86/Tests.S:246](), [tests/X86/Tests.S:304]()

### Global State Variables

The framework maintains several global variables for test execution:

| Variable | Type | Purpose |
|----------|------|---------|
| `gLiftedState` | `State` | Native state before test, becomes input to lifted code |
| `gNativeState` | `State` | Native state after test execution |
| `gTestToRun` | `uintptr_t` | Address of the native test function to execute |
| `gStackSwitcher` | `uint8_t*` | Pointer for stack switching mechanism |
| `gRflagsForTest` | `Flags` | RFLAGS value to use for the test |
| `gStackSaveSlot` | `uint64_t` | Saves value clobbered by PUSHFQ |
| `gInNativeTest` | `bool` | Tracks whether currently in native or lifted execution |

**Sources:** [tests/X86/Run.cpp:103-129]()

## State Capture and Comparison

### State Structures

The framework uses two `State` structures defined in the X86 runtime:

- `gLiftedState`: Captures machine state before native execution, serves as input to lifted code
- `gNativeState`: Captures machine state after native execution

The `State` structure includes:
- General-purpose registers (`gpr`)
- Vector/SIMD registers (`vec`)
- X87 FPU state (`x87`, `st`)
- MMX registers (`mmx`)
- Segment registers (`seg`)
- Flags registers (`rflag`, `aflag`)
- Status word (`sw`)

**Sources:** [tests/X86/Run.cpp:103-106](), [remill/Arch/X86/Runtime/State.h]()

### State Comparison Process

The `RunWithFlags` function ([tests/X86/Run.cpp:861-1201]()) implements the complete comparison logic:

```mermaid
graph TB
    subgraph "Pre-Execution Setup"
        COPY_STACK["Copy gRandomStack to gLiftedStack"]
        ZERO_STATES["Zero gLiftedState and gNativeState"]
        SET_PARAMS["Set gTestToRun, gStackSwitcher, gRflagsForTest"]
    end
    
    subgraph "Native Execution"
        INVOKE["InvokeTestCase(arg1, arg2, arg3)"]
        IMPORT_X87["ImportX87State(gNativeState)"]
        COPY_NATIVE["Copy gLiftedStack to gNativeStack"]
    end
    
    subgraph "Lifted Execution"
        RESTORE_STACK["Copy gRandomStack to gLiftedStack"]
        CALL_LIFTED["lifted_func(gLiftedState, pc, memory)"]
    end
    
    subgraph "State Normalization"
        CLEAR_XMMS["Clear st/xmm from fxsave (compared via dedicated fields)"]
        CLEAR_FPU_UNUSED["Clear deprecated/untracked FPU fields"]
        CLEAR_FLAGS_MASK["Apply ignored_flags_mask"]
        MARSHAL_AFLAGS["Copy aflag to rflag"]
    end
    
    subgraph "Comparison"
        CMP_VEC["Compare vec[0..15]"]
        CMP_RFLAG["Compare rflag"]
        CMP_SEG["Compare seg"]
        CMP_GPR["Compare gpr"]
        CMP_X87["Compare x87.fxsave.swd"]
        CMP_STACK["Compare gLiftedStack vs gNativeStack"]
    end
    
    COPY_STACK --> ZERO_STATES
    ZERO_STATES --> SET_PARAMS
    SET_PARAMS --> INVOKE
    INVOKE --> IMPORT_X87
    IMPORT_X87 --> COPY_NATIVE
    
    COPY_NATIVE --> RESTORE_STACK
    RESTORE_STACK --> CALL_LIFTED
    
    CALL_LIFTED --> CLEAR_XMMS
    CLEAR_XMMS --> CLEAR_FPU_UNUSED
    CLEAR_FPU_UNUSED --> CLEAR_FLAGS_MASK
    CLEAR_FLAGS_MASK --> MARSHAL_AFLAGS
    
    MARSHAL_AFLAGS --> CMP_VEC
    CMP_VEC --> CMP_RFLAG
    CMP_RFLAG --> CMP_SEG
    CMP_SEG --> CMP_GPR
    CMP_GPR --> CMP_X87
    CMP_X87 --> CMP_STACK
```

**Sources:** [tests/X86/Run.cpp:861-1201]()

### State Normalization

Before comparison, the framework normalizes several state fields that are not reliably tracked or are architecture-dependent ([tests/X86/Run.cpp:935-1042]()):

1. **X87/XMM Duplicate Data** ([tests/X86/Run.cpp:939-943]()): Clears `fxsave.st` array since these are compared via dedicated `st` and `mmx` fields.

2. **Deprecated FPU Fields** ([tests/X86/Run.cpp:946-970]()): On 32-bit systems, clears FCS/FDS if deprecated. Always clears `dp`, `fop`, `ip` as these are inconsistently tracked across CPUs.

3. **Tag Words** ([tests/X86/Run.cpp:972-973]()): Clears FPU tag words as they're difficult to track precisely.

4. **C1 Flag** ([tests/X86/Run.cpp:976-979]()): Clears the C1 condition code flag in both status word forms as it's hard to get right.

5. **Status Word Marshaling** ([tests/X86/Run.cpp:982-994]()): Copies lifted status word fields (C0, C2, C3, exception flags) into the `fxsave.swd` structure.

6. **MXCSR** ([tests/X86/Run.cpp:997-998]()): Currently clears MXCSR as it's not fully supported.

7. **EIP on 32-bit** ([tests/X86/Run.cpp:1004-1007]()): Clears EIP on 32-bit builds since native 64-bit tests may differ from lifted 32-bit code.

8. **Flag Marshaling** ([tests/X86/Run.cpp:1010-1020]()): Copies arithmetic flags from `aflag` to `rflag` for comparison.

9. **Ignored Flags** ([tests/X86/Run.cpp:1023-1028]()): Applies the test-specific `ignored_flags_mask` and masks to only generic flags (0x0ED7).

**Sources:** [tests/X86/Run.cpp:935-1042]()

### X87 State Import

The `ImportX87State` function ([tests/X86/Run.cpp:774-810]()) converts native FPU state into the `State` structure format. It distinguishes between MMX and x87 state:

- **MMX Detection** ([tests/X86/Run.cpp:778-794]()): If all tag word fields are `kFPUAbridgedTagValid` and the infinity field is 0xFFFF, assumes MMX state and copies 64-bit values.

- **X87 Mode** ([tests/X86/Run.cpp:797-803]()): Otherwise, converts `long double` values from `fxsave.st` to `float80_t` and stores in the `st` array.

- **Condition Codes** ([tests/X86/Run.cpp:805-809]()): Copies C0, C2, C3 condition codes from `fxsave.swd` to the `sw` structure.

**Sources:** [tests/X86/Run.cpp:774-810]()

### FPU Tolerance

For floating-point comparisons ([tests/X86/Run.cpp:1045-1053]()), the framework allows a small tolerance (1e-14) for differences in ST registers. This accounts for minor precision differences between native and lifted execution of transcendental functions.

**Sources:** [tests/X86/Run.cpp:1045-1053]()

### Detailed State Comparison

If the states don't match, the framework performs detailed comparison of individual fields ([tests/X86/Run.cpp:1075-1183]()) using the `DIFF` macro to report specific differences in:

- All 16 general-purpose registers
- All flag bits (CF, PF, AF, ZF, SF, DF, OF)
- All ST registers (ST0-ST7)
- All MMX registers (MM0-MM7)
- FPU control and status word fields
- Byte-by-byte comparison with offset reporting

**Sources:** [tests/X86/Run.cpp:1075-1183]()

### Stack Comparison

After state comparison, the framework compares stack memory ([tests/X86/Run.cpp:1186-1200]()):

```cpp
if (gLiftedStack != gNativeStack) {
  // Reports byte-by-byte differences with addresses
}
```

This ensures that stack operations (pushes, pops, local variable manipulation) are semantically equivalent between native and lifted code.

**Sources:** [tests/X86/Run.cpp:1186-1200]()

## Signal Handling

### Fault Recovery Mechanism

The framework uses `siglongjmp`/`sigsetjmp` for non-local control flow to recover from faults during test execution. This allows tests of instructions that may fault (e.g., divide by zero, segmentation violations) without crashing the test harness.

```mermaid
graph TB
    subgraph "Signal Handler Registration"
        SETUP["SetupSignals()"]
        HANDLE_SIGSEGV["HandleSignal(SIGSEGV, RecoverFromError)"]
        HANDLE_SIGBUS["HandleSignal(SIGBUS, RecoverFromError)"]
        HANDLE_SIGFPE["HandleSignal(SIGFPE, RecoverFromError)"]
        HANDLE_SIGTRAP["HandleSignal(SIGTRAP, ConsumeTrap)"]
        HANDLE_SIGILL["HandleSignal(SIGILL, HandleUnsupportedInstruction)"]
    end
    
    subgraph "Test Execution with Fault Handling"
        SETJMP_NATIVE["sigsetjmp(gJmpBuf, true)"]
        NATIVE_EXEC["Native test execution"]
        FAULT["Fault occurs (SIGSEGV/SIGFPE/etc)"]
        RECOVER["RecoverFromError handler"]
        LONGJMP["siglongjmp(gJmpBuf, 0)"]
        CONTINUE["Continue test with fault recorded"]
    end
    
    subgraph "Unsupported Instruction Handling"
        SETJMP_UNSUP["sigsetjmp(gUnsupportedInstrBuf, true)"]
        TEST_ATTEMPT["Attempt test execution"]
        SIGILL["SIGILL raised"]
        UNSUP_HANDLER["HandleUnsupportedInstruction"]
        SKIP["Skip test (return early)"]
    end
    
    SETUP --> HANDLE_SIGSEGV
    SETUP --> HANDLE_SIGBUS
    SETUP --> HANDLE_SIGFPE
    SETUP --> HANDLE_SIGTRAP
    SETUP --> HANDLE_SIGILL
    
    SETJMP_NATIVE --> NATIVE_EXEC
    NATIVE_EXEC --> FAULT
    FAULT --> RECOVER
    RECOVER --> LONGJMP
    LONGJMP --> CONTINUE
    
    SETJMP_UNSUP --> TEST_ATTEMPT
    TEST_ATTEMPT --> SIGILL
    SIGILL --> UNSUP_HANDLER
    UNSUP_HANDLER --> SKIP
```

**Sources:** [tests/X86/Run.cpp:1343-1361](), [tests/X86/Run.cpp:1269-1328]()

### RecoverFromError Handler

The `RecoverFromError` signal handler ([tests/X86/Run.cpp:1269-1322]()) captures the machine state from the signal context when a fault occurs during native test execution:

1. **Check Execution Context** ([tests/X86/Run.cpp:1270]()): Only captures state if `gInNativeTest` is true.

2. **Copy Pre-Fault State** ([tests/X86/Run.cpp:1271]()): Initializes `gNativeState` with `gLiftedState` (the pre-execution state).

3. **Extract Signal Context** ([tests/X86/Run.cpp:1273-1319]()): Extracts register values from the signal context (platform-specific code for macOS vs Linux):
   - All general-purpose registers (RAX through R15)
   - RFLAGS register
   - FPU state via `memcpy` from context

4. **Return via longjmp** ([tests/X86/Run.cpp:1321]()): Uses `siglongjmp(gJmpBuf, 0)` to return to the test runner, which then continues with the recorded fault state.

This allows tests to validate behavior of faulting instructions, ensuring that both native and lifted versions fault in the same way.

**Sources:** [tests/X86/Run.cpp:1269-1322]()

### Unsupported Instruction Handling

The `HandleUnsupportedInstruction` handler ([tests/X86/Run.cpp:1326-1328]()) catches SIGILL (illegal instruction) signals and jumps to `gUnsupportedInstrBuf`. This allows the test framework to gracefully skip tests for instructions not supported on the current CPU.

**Sources:** [tests/X86/Run.cpp:1326-1328](), [tests/X86/Run.cpp:873-876]()

### Signal Stack

The framework uses an alternate signal stack (`gSigStack`) to ensure signal handlers can run even if the main stack is exhausted or corrupted ([tests/X86/Run.cpp:1356-1360]()).

**Sources:** [tests/X86/Run.cpp:70](), [tests/X86/Run.cpp:1356-1360]()

## Memory Access Intrinsics

The test framework implements all `__remill_*` memory intrinsics to enable lifted code execution.

### Memory Read/Write Intrinsics

The framework generates memory access intrinsics using macros ([tests/X86/Run.cpp:156-198]()):

```cpp
MAKE_RW_MEMORY(8)    // __remill_read_memory_8, __remill_write_memory_8
MAKE_RW_MEMORY(16)
MAKE_RW_MEMORY(32)
MAKE_RW_MEMORY(64)

MAKE_RW_FP_MEMORY(32)  // __remill_read_memory_f32, __remill_write_memory_f32
MAKE_RW_FP_MEMORY(64)
MAKE_RW_FP_MEMORY(128)
```

All memory operations use the `AccessMemory<T>` function ([tests/X86/Run.cpp:83-88]()) which:
- Performs bounds checking against `gStackBase` and `gStackLimit`
- Fails the test with `EXPECT_TRUE` if access is out of bounds
- Returns a reference to the memory location

**Float80 Special Case**

80-bit floating-point values use a different signature with output reference parameters ([tests/X86/Run.cpp:188-198]()) due to ABI constraints.

**Sources:** [tests/X86/Run.cpp:83-88](), [tests/X86/Run.cpp:156-198]()

### Atomic Intrinsics

The framework implements atomic operations using compiler intrinsics:

- `__remill_compare_exchange_memory_*` ([tests/X86/Run.cpp:200-259]()): Uses `__sync_val_compare_and_swap`. For 128-bit CAS, uses inline assembly on x86 platforms.

- `__remill_fetch_and_*` ([tests/X86/Run.cpp:261-288]()): Implements fetch-and-add, fetch-and-sub, fetch-and-or, fetch-and-and, fetch-and-xor for 8, 16, 32, and 64-bit sizes.

**Sources:** [tests/X86/Run.cpp:200-288]()

### FPU Control Intrinsics

FPU exception and rounding mode intrinsics ([tests/X86/Run.cpp:290-383]()) map between Remill's FPU flags and the host's C library FPU control:

| Remill FPU Constants | C Library Constants |
|---------------------|---------------------|
| `kFPUExceptionInvalid` | `FE_INVALID` |
| `kFPUExceptionDivByZero` | `FE_DIVBYZERO` |
| `kFPUExceptionOverflow` | `FE_OVERFLOW` |
| `kFPUExceptionUnderflow` | `FE_UNDERFLOW` |
| `kFPUExceptionPrecision` | `FE_INEXACT` |
| `kFPUExceptionDenormal` | `FE_DENORMALOPERAND` (if available) |

Functions implemented:
- `__remill_fpu_exception_test`: Tests exception flags
- `__remill_fpu_exception_clear`: Clears exception flags
- `__remill_fpu_exception_raise`: Raises exceptions
- `__remill_fpu_set_rounding`: Sets rounding mode
- `__remill_fpu_get_rounding`: Gets rounding mode

**Sources:** [tests/X86/Run.cpp:290-383]()

### Stub Intrinsics

Many intrinsics are stubbed with `abort()` ([tests/X86/Run.cpp:385-723]()) as they're not needed for the test framework:
- Control flow intrinsics (`__remill_function_call`, `__remill_jump`, etc.)
- I/O port operations
- Segment register operations
- Control register operations
- Architecture-specific emulation functions

**Sources:** [tests/X86/Run.cpp:385-723]()

## Test Runner Integration

### Google Test Integration

The framework uses Google Test for test execution via the `InstrTest` fixture ([tests/X86/Run.cpp:849]()):

```cpp
class InstrTest : public ::testing::TestWithParam<const test::TestInfo *> {};
```

The parameterized test `TEST_P(InstrTest, SemanticsMatchNative)` ([tests/X86/Run.cpp:1203-1259]()) executes each test case with all combinations of:
- Input arguments (from `TEST_INPUTS`)
- Flag combinations (all 128 combinations of CF, PF, AF, ZF, SF, DF, OF)

**Sources:** [tests/X86/Run.cpp:849](), [tests/X86/Run.cpp:1203-1259]()

### Test Enumeration

The `main` function ([tests/X86/Run.cpp:1363-1402]()) performs test discovery:

1. **Load Test Table** ([tests/X86/Run.cpp:1372-1376]()): Iterates through `__x86_test_table_begin` to `__x86_test_table_end`, populating the `gTests` vector.

2. **Resolve Lifted Functions** ([tests/X86/Run.cpp:1378-1390]()): For each test, uses `dlsym` to find the corresponding lifted function symbol (`<test_name>_lifted`), storing it in the `gTranslatedFuncs` map.

3. **Initialize Random Stack** ([tests/X86/Run.cpp:1393-1396]()): Fills `gRandomStack` with random data to detect uninitialized reads.

**Sources:** [tests/X86/Run.cpp:1363-1402]()

### Test Instantiation

Tests are instantiated using Google Test's parameterized test framework ([tests/X86/Run.cpp:1261-1266]()):

```cpp
INSTANTIATE_TEST_SUITE_P(GeneralInstrTest, InstrTest, 
                         testing::ValuesIn(gTests), NameTest);
```

The `NameTest` function ([tests/X86/Run.cpp:1261-1263]()) extracts the test name from `TestInfo` for display.

**Sources:** [tests/X86/Run.cpp:1261-1266]()

### Flag Iteration

For each test and argument combination, the framework tests all 128 possible flag configurations ([tests/X86/Run.cpp:1236-1257]()):

```cpp
union EFLAGS {
  uint32_t flat;
  struct {
    uint32_t cf : 1;
    uint32_t pf : 1;
    uint32_t af : 1;
    uint32_t zf : 1;
    uint32_t sf : 1;
    uint32_t df : 1;
    uint32_t of : 1;
    uint32_t _0 : 25;
  };
};

for (uint32_t i = 0U; i <= 0x7FU; ++i) {
  // Set up flags, run test
}
```

This exhaustive testing ensures correct behavior across all flag state combinations.

**Sources:** [tests/X86/Run.cpp:1220-1257]()

## Initialization and Environment Setup

### Flag Initialization

The `InitFlags` function ([tests/X86/Run.cpp:733-738]()) captures the initial RFLAGS state using inline assembly:

```cpp
asm("pushfq;"
    "pop %0;"
    :
    : "m"(gRflagsInitial));
```

This baseline is used to reset flags between tests via `ResetFlags` ([tests/X86/Run.cpp:814-816]()).

**Sources:** [tests/X86/Run.cpp:733-738](), [tests/X86/Run.cpp:814-816]()

### MXCSR Bug Workaround

The `FixGlibcMxcsrBug` function ([tests/X86/Run.cpp:831-845]()) works around a glibc bug in versions before 2015 where `std::fesetenv(FE_DFL_ENV)` doesn't properly clear exception flags or set the denormal exception mask. The function:

1. Reads MXCSR via `stmxcsr`
2. Clears all exception flags (bits 0-5)
3. Sets the exception mask (bits 7-12)
4. Writes MXCSR via `ldmxcsr`

**Sources:** [tests/X86/Run.cpp:818-845]()

### FCS/FDS Deprecation Check

On 32-bit systems, the `AreFCSAndFDSDeprecated` function ([tests/X86/Run.cpp:750-768]()) checks CPUID to determine if FCS/FDS fields should be compared. Per Intel SDM, if `CPUID.(EAX=07H,ECX=0H):EBX[bit 13] = 1`, these fields are deprecated and zeroed by FXSAVE.

**Sources:** [tests/X86/Run.cpp:740-770](), [tests/X86/Run.cpp:946-955]()

---

# Page: AArch64 Testing Framework

# AArch64 Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/remill/Arch/AArch64/Runtime/State.h](include/remill/Arch/AArch64/Runtime/State.h)
- [include/remill/Arch/Runtime/Float.h](include/remill/Arch/Runtime/Float.h)
- [include/remill/Arch/X86/Runtime/State.h](include/remill/Arch/X86/Runtime/State.h)
- [lib/Arch/AArch64/Semantics/BINARY.cpp](lib/Arch/AArch64/Semantics/BINARY.cpp)
- [lib/Arch/AArch64/Semantics/FLAGS.cpp](lib/Arch/AArch64/Semantics/FLAGS.cpp)
- [lib/Arch/Runtime/Intrinsics.cpp](lib/Arch/Runtime/Intrinsics.cpp)
- [lib/Arch/X86/Semantics/FLAGS.cpp](lib/Arch/X86/Semantics/FLAGS.cpp)
- [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S](tests/AArch64/BINARY/FMADD_t_FLOATDP3.S)
- [tests/AArch64/Run.cpp](tests/AArch64/Run.cpp)
- [tests/AArch64/Tests.S](tests/AArch64/Tests.S)

</details>



The AArch64 testing framework validates instruction semantics by executing tests in both native and lifted environments, comparing architectural state to ensure correctness. The framework operates through dual execution: native AArch64 instructions run on hardware while their lifted LLVM IR equivalents execute via compiled bitcode, with comprehensive state comparison validating semantic preservation.

## Architecture Overview

The testing system consists of test definitions in assembly, a test runner executable, and runtime intrinsic implementations that enable lifted code execution.

```mermaid
graph TB
    subgraph "Test Definition Layer"
        A["tests/AArch64/Tests.S<br/>TEST_BEGIN/TEST_END macros"]
        B["__aarch64_test_table section<br/>test::TestInfo structs"]
        C["Individual test files<br/>tests/AArch64/*/"]
    end
    
    subgraph "Build Process"
        D["lift-aarch64-tests<br/>Lifts tests to .bc"]
        E["Compiled lifted_func<br/>LLVM IR → native code"]
    end
    
    subgraph "Test Execution (tests/AArch64/Run.cpp)"
        F["main()<br/>Line 1023-1060"]
        G["InvokeTestCase()<br/>Line 147"]
        H["RunWithFlags()<br/>Line 694"]
        I["InstrTest::SemanticsMatchNative<br/>Line 867"]
    end
    
    subgraph "Runtime Support"
        J["__remill_read_memory_N<br/>Line 119-147"]
        K["__remill_write_memory_N<br/>Line 119-147"]
        L["__remill_fpu_exception_*<br/>Line 300-324"]
        M["RecoverFromError<br/>Line 907"]
    end
    
    subgraph "State Management"
        N["gLiftedState<br/>Line 94"]
        O["gNativeState<br/>Line 97"]
        P["gLiftedStack<br/>Line 62"]
        Q["gNativeStack<br/>Line 63"]
    end
    
    A --> B
    C --> A
    B --> D
    D --> E
    
    F --> I
    I --> H
    H --> G
    H --> E
    
    G --> J
    G --> K
    E --> J
    E --> K
    E --> L
    
    G --> N
    G --> O
    G --> P
    E --> P
    
    H --> Q
    
    M --> G
    M --> E
```

**Key Components:**
- `test::TestInfo`: Structure containing test metadata at [tests/AArch64/Test.h:15-26]()
- `__aarch64_test_table_begin/end`: Symbols bracketing test table at [tests/AArch64/Tests.S:220-221]() and [tests/AArch64/Tests.S:429-430]()
- `gTranslatedFuncs`: Map of test addresses to lifted functions at [tests/AArch64/Run.cpp:677]()
- `InvokeTestCase()`: Native test execution wrapper at [tests/AArch64/Run.cpp:147-194]()

Sources: [tests/AArch64/Run.cpp:1-1061](), [tests/AArch64/Tests.S:1-432]()

## Test Definition Framework

Tests are defined using assembly macros that register themselves into a special ELF section for automatic discovery.

**Test Definition Macros**

The macro expansion creates structured test metadata:

```mermaid
graph LR
    subgraph "Macro Structure"
        A["TEST_BEGIN<br/>Line 54-81"]
        B["TEST_INPUTS<br/>Line 109-116"]
        C["Assembly Code<br/>Test instructions"]
        D["TEST_END<br/>Line 88-103"]
    end
    
    subgraph "Generated Sections"
        E[".text section<br/>Executable code"]
        F["__aarch64_test_table<br/>TestInfo metadata"]
        G[".rodata section<br/>Test name strings"]
        H[".data section<br/>Input arrays"]
    end
    
    subgraph "TestInfo Structure"
        I["test_begin (offset 0)<br/>Start address"]
        J["test_end (offset 8)<br/>End address"]
        K["test_name (offset 16)<br/>Name pointer"]
        L["args_begin (offset 24)<br/>Input array start"]
        M["args_end (offset 32)<br/>Input array end"]
        N["num_args (offset 40)<br/>Argument count"]
    end
    
    A --> E
    A --> F
    A --> G
    B --> H
    B --> F
    C --> E
    D --> F
    
    F --> I
    F --> J
    F --> K
    F --> L
    F --> M
    F --> N
```

**TEST_BEGIN Macro Details** at [tests/AArch64/Tests.S:54-81]():
- Creates function symbol `SYMBOL(FUNC_NAME(instr_name, num_args))`
- Emits `TestInfo` structure in `__aarch64_test_table` section
- Injects `TEST_PROLOGUE` code to load `gNativeState` address into x28

**TEST_INPUTS Macro** at [tests/AArch64/Tests.S:109-116]():
- Places test input values in `.data` section
- Adds three trailing zeros for overflow-safe access
- Sets `args_begin` and `args_end` pointers in `TestInfo`

**TEST_END Macro** at [tests/AArch64/Tests.S:88-103]():
- Branches to `__aarch64_save_state_after` 
- Marks test end address for lifted code
- Emits terminating quad-word in test table

Sources: [tests/AArch64/Tests.S:54-116]()

### Test Organization

Tests are organized by instruction category, with each category containing multiple instruction variants. All tests are included from the main [tests/AArch64/Tests.S:258-425]() file.

| Category | Included Files | Key Instructions | Line Range |
|----------|---------------|------------------|------------|
| BINARY | ADDSUB_IMM, ADDSUB_SHIFT, DP_3SRC | ADD, SUB, MADD, MSUB, SDIV, UDIV, FADD, FSUB | 260-292 |
| BITBYTE | BFM, CLZ, EXTR, RBIT, REV, SBFM, UBFM | BFM, CLZ, EXTR, RBIT, REV, SBFM, UBFM | 293-300 |
| BRANCH | CONDBRANCH, COMPBRANCH, TESTBRANCH | B, CBNZ, CBZ, TBNZ, TBZ | 301-306 |
| CONVERT | FCVTZ, FCVT, SCVTF, UCVTF | FCVTZx, FCVT, SCVTF, UCVTF | 307-311 |
| DATAXFER | LD1, LD2, LD3, LD4, LDP, LDR, LDXR, STR, STP | LD1, LDP, LDR, LDRB, LDRH, LDRSW, STR, STRB, STRH | 312-365 |
| LOGICAL | AND, ANDS, BIC, BICS, EOR, EON, ORN, ORR | AND, ANDS, BIC, BICS, EOR, EON, ORN, ORR | 366-378 |
| MISC | NOP | NOP | 379-380 |
| COND | CSEL, CSNEG, CSINC, CSINV, CCMP, CCMN | CSEL, CSNEG, CSINC, CSINV, CCMP, CCMN | 381-387 |
| SIMD | ASIMDSAME, ASIMDMISC, ASIMDALL, ASIMDINS | ADD, ADDP, ADDV, BIC, CMcc, DUP, FMAX, SMAX, UMAX | 388-419 |
| SYSTEM | FPSR, FPCR, TPIDR_EL0 | mrs/msr for fpsr, fpcr, tpidr_el0 | 421-424 |

**Example Test File Structure**: [tests/AArch64/BINARY/ADD_n_ADDSUB_IMM.S]() contains multiple test cases for the ADD instruction with immediate operands, using different operand sizes and flag-setting variants.

Sources: [tests/AArch64/Tests.S:258-425]()

### Test Registration

Tests are registered in a special `__aarch64_test_table` section of the binary, making them discoverable by the test runner. This registration happens automatically via the `TEST_BEGIN` and `TEST_END` macros.

Sources: [tests/AArch64/Tests.S:61-71](), [tests/AArch64/Tests.S:219-222](), [tests/AArch64/Tests.S:427-430]()

## Test Execution Process

Test execution proceeds through initialization, dual execution (native and lifted), and state comparison phases.

```mermaid
graph TB
    subgraph "Initialization (main)"
        A["dlopen(nullptr)<br/>Line 1027"]
        B["Parse __aarch64_test_table<br/>Line 1030-1034"]
        C["dlsym(test_name_lifted)<br/>Line 1038-1041"]
        D["Populate gTranslatedFuncs<br/>Line 1047"]
        E["Fill gRandomStack<br/>Line 1051-1054"]
        F["SetupSignals()<br/>Line 1058"]
    end
    
    subgraph "Per-Test Loop (InstrTest::SemanticsMatchNative)"
        G["Iterate over test inputs<br/>Line 872-874"]
        H["For each NZCV flag combo<br/>Line 886-889"]
        I["Call RunWithFlags()<br/>Line 894"]
    end
    
    subgraph "RunWithFlags() - Line 694"
        J["memcpy gRandomStack → gLiftedStack<br/>Line 704"]
        K["std::fesetenv(FE_DFL_ENV)<br/>Line 712-714"]
        L["sigsetjmp(gJmpBuf)<br/>Line 725"]
        M["gInNativeTest = true<br/>Line 726"]
        N["asm msr nzcv<br/>Line 733"]
        O["InvokeTestCase(arg1, arg2, arg3)<br/>Line 734"]
    end
    
    subgraph "Native Execution (InvokeTestCase - Line 147)"
        P["Clear FPCR/FPSR<br/>Line 149-150"]
        Q["Load vector registers<br/>Line 153-162"]
        R["Save SP to gStackSaveSlots<br/>Line 165-171"]
        S["Swap to gStackSwitcher<br/>Line 174-177"]
        T["Save state to gLiftedState<br/>Line 182-184"]
        U["br x28 (jump to test)<br/>Line 192"]
    end
    
    subgraph "Post-Native"
        V["__aarch64_save_state_after<br/>Line 198"]
        W["Save to gNativeState<br/>Line 203-205"]
        X["Restore SP<br/>Line 208-211"]
        Y["ret<br/>Line 213"]
    end
    
    subgraph "Lifted Execution"
        Z["memcpy gNativeStack → temp<br/>Line 741"]
        AA["Restore gRandomStack → gLiftedStack<br/>Line 742"]
        AB["Set lifted_state->gpr.pc<br/>Line 747"]
        AC["sigsetjmp(gJmpBuf)<br/>Line 753"]
        AD["gInNativeTest = false<br/>Line 759"]
        AE["lifted_func(*lifted_state)<br/>Line 760"]
    end
    
    subgraph "State Comparison"
        AF["Zero unused registers<br/>Line 766-780"]
        AG["EXPECT_TRUE(gpr match)<br/>Line 782"]
        AH["Compare each register<br/>Line 796-839"]
        AI["Compare stack bytes<br/>Line 850-864"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    G --> H
    H --> I
    I --> J
    
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    
    O --> P
    P --> Q
    Q --> R
    R --> S
    S --> T
    T --> U
    U --> V
    V --> W
    W --> X
    X --> Y
    
    Y --> Z
    Z --> AA
    AA --> AB
    AB --> AC
    AC --> AD
    AD --> AE
    
    AE --> AF
    AF --> AG
    AG --> AH
    AH --> AI
```

**Critical Execution Details:**

1. **Native Test Entry**: `InvokeTestCase` at [tests/AArch64/Run.cpp:147]() prepares the environment:
   - Clears floating-point control registers
   - Initializes vector registers Q0-Q7 with test data from `vec_data`
   - Swaps stack pointer to isolated test stack
   - Saves complete machine state to `gLiftedState` using generated SaveState.S

2. **Test Code Execution**: Native test jumps to address in `gTestToRun`, executes instruction sequence, branches to `__aarch64_save_state_after` which saves result state to `gNativeState`

3. **Lifted Code Execution**: Retrieved from `gTranslatedFuncs[test.test_begin]`, called with same initial state as native test

4. **FPU Environment Reset**: Critical for consistent floating-point behavior at [tests/AArch64/Run.cpp:712-714]() and [tests/AArch64/Run.cpp:728-731]()

Sources: [tests/AArch64/Run.cpp:147-194](), [tests/AArch64/Run.cpp:694-897](), [tests/AArch64/Run.cpp:1023-1060]()

### Native Test Execution

1. A random pattern is copied to a dedicated stack area (`gLiftedStack`)
2. The test is executed natively, with results stored in `gNativeState`
3. The stack state after native execution is preserved in `gNativeStack`

The native execution happens via the `InvokeTestCase` function, which:
- Saves the current machine state
- Switches to the test stack
- Executes the test code
- Saves the resulting state

Sources: [tests/AArch64/Run.cpp:146-195](), [tests/AArch64/Run.cpp:633-637]()

### Lifted Test Execution

1. The same random pattern is restored to the stack area
2. The lifted code (generated by Remill) is executed
3. Results are stored in `gLiftedState`

Lifted execution uses the function pointer from `gTranslatedFuncs` that was created during the build process.

Sources: [tests/AArch64/Run.cpp:642-658](), [tests/AArch64/Run.cpp:585-595]()

### State Comparison

State comparison validates semantic equivalence through comprehensive register and memory checks at [tests/AArch64/Run.cpp:782-864]().

**Comparison Process:**

```mermaid
graph TB
    subgraph "Pre-Comparison Normalization"
        A["Zero gpr.x28<br/>Line 769-770"]
        B["Zero gpr.x30 (LR)<br/>Line 773-774"]
        C["Zero hyper_call fields<br/>Line 776-780"]
        D["Zero nzcv/fpcr/fpsr.flat<br/>Line 785-790"]
    end
    
    subgraph "Register Comparison"
        E["EXPECT_TRUE(gpr match)<br/>Line 782"]
        F{gLiftedState == gNativeState?}
        G["DIFF macro for each X0-X30<br/>Line 798-828"]
        H["DIFF FPU exception flags<br/>Line 830-839"]
    end
    
    subgraph "Memory Comparison"
        I["EXPECT_TRUE(stack match)<br/>Line 850"]
        J{gLiftedStack == gNativeStack?}
        K["Log each differing byte<br/>Line 853-861"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|No| G
    F -->|Yes| I
    G --> H
    H --> I
    I --> J
    J -->|No| K
```

**Compared State Fields:**

The `State` structure from [include/remill/Arch/AArch64/Runtime/State.h:314-342]() contains:
- `GPR gpr` (528 bytes): X0-X30, SP, PC at offsets shown in [include/remill/Arch/AArch64/Runtime/State.h:39-111]()
- `SIMD simd` (512 bytes): V0-V31 vector registers
- `SR sr` (56 bytes): System register fields including NZCV flags and FPU exception bits
- `NZCV nzcv`, `FPCR fpcr`, `FPSR fpsr`: Condition and floating-point control/status

**Exclusions from Comparison:**
- `gpr.x28`: Used as scratch register for state pointer
- `gpr.x30`: Link register (return address)
- `gpr.pc`: Set differently for native vs lifted
- `hyper_call` fields: Not used in tests
- `nzcv.flat`, `fpcr.flat`, `fpsr.flat`: Lifted code doesn't update these directly

**Floating-Point Exception Handling:**

FPU exception flags are mirrored in `SR` fields at [include/remill/Arch/AArch64/Runtime/State.h:254-275]():
- `sr.ixc`: Inexact (FE_INEXACT)
- `sr.ofc`: Overflow (FE_OVERFLOW) 
- `sr.ufc`: Underflow (FE_UNDERFLOW)
- `sr.idc`: Input denormal
- `sr.ioc`: Invalid operation (FE_INVALID)
- `sr.dzc`: Divide by zero (FE_DIVBYZERO)

These are populated via `SetFPSRStatusFlags` at [lib/Arch/AArch64/Semantics/FLAGS.cpp:161-168](), which checks bits using the `kFPUException*` constants from [include/remill/Arch/AArch64/Runtime/State.h:193-201]().

Sources: [tests/AArch64/Run.cpp:766-864](), [include/remill/Arch/AArch64/Runtime/State.h:247-342](), [lib/Arch/AArch64/Semantics/FLAGS.cpp:161-168]()

## Memory and State Management

### Stack Isolation

The framework maintains isolated stack regions with guard zones to prevent memory corruption:

```mermaid
graph LR
    subgraph "Stack Structure (Stack type)"
        A["_redzone1[128]<br/>Line 52"]
        B["bytes[REMILL_SIGSTKSZ]<br/>Line 53"]
        C["_redzone2[128]<br/>Line 54"]
    end
    
    subgraph "Stack Instances"
        D["gRandomStack<br/>Line 61"]
        E["gLiftedStack<br/>Line 62"]
        F["gNativeStack<br/>Line 63"]
        G["gSigStack<br/>Line 64"]
    end
    
    subgraph "Stack Usage"
        H["gStackBase<br/>Line 66-67"]
        I["gStackLimit<br/>Line 69-70"]
        J["AccessMemory<T><br/>Line 73-78"]
    end
    
    A --> B
    B --> C
    
    D --> H
    E --> H
    E --> I
    H --> J
    I --> J
```

**Stack Definitions** at [tests/AArch64/Run.cpp:51-70]():

| Variable | Purpose | Size | Initialization |
|----------|---------|------|----------------|
| `gRandomStack` | Template for test initialization | 4096×16 + 256 bytes | Filled with random() at [tests/AArch64/Run.cpp:1051-1054]() |
| `gLiftedStack` | Active stack for both native and lifted tests | 4096×16 + 256 bytes | Copied from gRandomStack before each test |
| `gNativeStack` | Backup of stack after native execution | 4096×16 + 256 bytes | Copied from gLiftedStack at [tests/AArch64/Run.cpp:741]() |
| `gSigStack` | Signal handler stack | 4096×16 + 256 bytes | Configured via sigaltstack at [tests/AArch64/Run.cpp:1016-1020]() |

**Memory Intrinsics** at [tests/AArch64/Run.cpp:118-159]():

All memory accesses go through `__remill_read_memory_N` and `__remill_write_memory_N` intrinsics, which use the `AccessMemory<T>` template:
- Validates address is within `[gStackBase, gStackLimit)` range
- Returns reference to typed memory location
- Triggers test failure on out-of-bounds access

The macros `MAKE_RW_MEMORY` and `MAKE_RW_FP_MEMORY` at [tests/AArch64/Run.cpp:118-148]() generate intrinsics for sizes 8, 16, 32, 64, f32, f64, f80, f128.

### Machine State Structures

**State Storage** at [tests/AArch64/Run.cpp:94-97]():

```cpp
std::aligned_storage<sizeof(State), alignof(State)>::type gLiftedState;
std::aligned_storage<sizeof(State), alignof(State)>::type gNativeState;
```

These are properly aligned storage for `State` structures (1200 bytes each per [include/remill/Arch/AArch64/Runtime/State.h:339]()). The `State` type inherits from `AArch64State` which contains:

- **SIMD**: 32 × 128-bit vector registers (512 bytes)
- **GPR**: 33 general purpose registers (528 bytes) 
- **NZCV**: Condition code register (8 bytes)
- **FPCR/FPSR**: Floating-point control/status (16 bytes)
- **SR**: System registers including FPU exception flags (56 bytes)

Sources: [tests/AArch64/Run.cpp:51-97](), [include/remill/Arch/AArch64/Runtime/State.h:314-342]()

## Signal Handling and Fault Recovery

The test framework installs signal handlers to gracefully handle faults during test execution, enabling recovery and continuation.

```mermaid
graph TB
    subgraph "Signal Handler Installation (SetupSignals - Line 1003)"
        A["HandleSignal(SIGSEGV, RecoverFromError)<br/>Line 1004"]
        B["HandleSignal(SIGBUS, RecoverFromError)<br/>Line 1005"]
        C["HandleSignal(SIGFPE, RecoverFromError)<br/>Line 1006"]
        D["HandleSignal(SIGTRAP, ConsumeTrap)<br/>Line 1007"]
        E["HandleSignal(SIGILL, HandleUnsupportedInstruction)<br/>Line 1008"]
        F["sigaltstack(gSigStack)<br/>Line 1016-1020"]
    end
    
    subgraph "RecoverFromError - Line 907"
        G{gInNativeTest?}
        H["memcpy gLiftedState → gNativeState<br/>Line 909"]
        I["Extract registers from ucontext_t.uc_mcontext<br/>Line 937-971"]
        J["Copy mcontext.regs[0-30] → gpr.x0-x30<br/>Line 938-968"]
        K["Copy mcontext.pc, mcontext.sp<br/>Line 970-971"]
        L["Extract PSTATE flags to sr.n/z/c/v<br/>Line 973-978"]
        M["siglongjmp(gJmpBuf, 0)<br/>Line 981"]
    end
    
    subgraph "HandleUnsupportedInstruction - Line 986"
        N["siglongjmp(gUnsupportedInstrBuf, 0)<br/>Line 987"]
    end
    
    subgraph "ConsumeTrap - Line 984"
        O["No-op, continues execution"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> O
    E --> N
    
    G -->|True| H
    G -->|False| M
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

**Signal Handler Behavior:**

1. **RecoverFromError** at [tests/AArch64/Run.cpp:907-982]():
   - Handles memory access violations (SIGSEGV), bus errors (SIGBUS), and floating-point exceptions (SIGFPE)
   - If in native test (`gInNativeTest == true`):
     - Copies machine state from signal context to `gNativeState`
     - Extracts all 31 general-purpose registers from `mcontext.regs[]` array
     - Extracts PC, SP, and PSTATE flags (N, Z, C, V)
   - Uses `siglongjmp(gJmpBuf)` to return control to test loop

2. **HandleUnsupportedInstruction** at [tests/AArch64/Run.cpp:986-988]():
   - Catches SIGILL for instructions not supported on host CPU
   - Uses separate jump buffer `gUnsupportedInstrBuf`
   - Allows test to skip unsupported instructions

3. **ConsumeTrap** at [tests/AArch64/Run.cpp:984]():
   - Silently handles SIGTRAP signals
   - Allows execution to continue normally

**Signal Context Structure (Linux):**

The `mcontext_t` structure at [tests/AArch64/Run.cpp:925-935]() contains:
```c
struct sigcontext {
    __u64 fault_address;
    __u64 regs[31];      // X0-X30
    __u64 sp;
    __u64 pc;
    __u64 pstate;
    __u8 __reserved[4096];
};
```

**Jump Buffer Usage:**

Two `sigjmp_buf` variables provide recovery points:
- `gJmpBuf` at [tests/AArch64/Run.cpp:81](): Main recovery for faults during test execution
- `gUnsupportedInstrBuf` at [tests/AArch64/Run.cpp:82](): Recovery for unsupported instructions

The `sigsetjmp()` calls at [tests/AArch64/Run.cpp:699]() and [tests/AArch64/Run.cpp:725]() establish recovery points that signal handlers jump back to via `siglongjmp()`.

Sources: [tests/AArch64/Run.cpp:81-82](), [tests/AArch64/Run.cpp:907-988](), [tests/AArch64/Run.cpp:1003-1021]()

### NZCV Flag Enumeration

Tests execute with all 16 combinations of NZCV flags to validate conditional instruction behavior.

**Flag Iteration** at [tests/AArch64/Run.cpp:886-895]():

```cpp
for (uint32_t i = 0; i <= 0xFU; ++i) {
  NZCV flags;
  flags.flat = i << 28;
  
  std::stringstream ss2;
  ss2 << desc << " and N=" << flags.n << ", Z=" << flags.z
      << ", C=" << flags.c << ", V=" << flags.v;
  
  RunWithFlags(info, flags, ss2.str(), args[0], args[1], args[2]);
}
```

The `NZCV` structure from [include/remill/Arch/AArch64/Runtime/State.h:156-166]() places flags in bits 28-31:
- Bit 31: N (negative)
- Bit 30: Z (zero)
- Bit 29: C (carry)
- Bit 28: V (overflow)

**Flag Setting**: Native test sets flags via `asm("msr nzcv, %0" : : "r"(flags))` at [tests/AArch64/Run.cpp:733](). Lifted code receives flags through the initial `state` parameter.

**Testing Coverage**: For a test with 10 input combinations, the framework executes 160 total runs (10 inputs × 16 flag states), ensuring conditional instructions like `CSEL`, `CSNEG`, `B.cond` behave correctly under all condition code states.

Sources: [tests/AArch64/Run.cpp:886-895](), [include/remill/Arch/AArch64/Runtime/State.h:156-166]()

## Build Integration

The AArch64 tests are built using CMake with a two-phase process:

1. `lift-aarch64-tests`: Lifts assembly tests to LLVM IR
   - Compiles test assembly to native code
   - Uses Remill to lift the assembly to LLVM bitcode

2. `run-aarch64-tests`: Validates test correctness
   - Compiles the lifted bitcode back to machine code
   - Links with the test runner
   - Executes tests and reports results

These build targets are integrated with the main Remill test system.

Sources: [tests/AArch64/CMakeLists.txt:28-89]()

## Floating-Point Exception Handling

AArch64 floating-point tests require special handling of exception flags and denormal detection.

**Example: FMADD Test** at [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:18-36]():

```assembly
TEST_BEGIN(FMADD_S_FLOATDP3, fmadd_s_pos_floatdp3, 2)
TEST_INPUTS(
    0x00000000, 0x00000000,
    0x00000000, 0x00000001,
    0x3fffffff, 0x00000001,    // Near-denormal case
    0x3fffffff, 0x3fffffff,
    0x7FFFFFFF, 0x7FFFFFFF,    // NaN case
    0xffffffff, 0xffffffff)

    fmov s0, ARG1_32
    fmov s1, ARG2_32
    fmov s2, #0x22
    fmadd s3, s0, s1, s2
TEST_END
```

**Semantic Implementation** at [lib/Arch/AArch64/Semantics/BINARY.cpp:268-292]():

```cpp
DEF_SEM(FMADD_S, V128W dst, V32 src1, V32 src2, V32 src3) {
  auto factor1 = FExtractV32(FReadV32(src1), 0);
  auto factor2 = FExtractV32(FReadV32(src2), 0);
  auto add = FExtractV32(FReadV32(src3), 0);
  
  auto old_underflow = state.sr.ufc;
  
  __remill_fpu_exception_clear(kFPUExceptionAll);
  BarrierReorder();
  auto res = std::fma(factor1, factor2, add);
  BarrierReorder();
  auto new_except = __remill_fpu_exception_test(kFPUExceptionAll);
  BarrierReorder();
  SetFPSRStatusFlags(state, new_except);
  
  // Special handling for denormal underflow
  if (state.sr.ufc && !old_underflow) {
    if (IsDenormal(factor1) || IsDenormal(factor2) || IsDenormal(add)) {
      state.sr.ufc = old_underflow;
    }
  }
  
  FWriteV32(dst, res);
  return memory;
}
```

**Exception Flow:**

1. **Clear Exceptions**: `__remill_fpu_exception_clear(kFPUExceptionAll)` at [tests/AArch64/Run.cpp:306-309]() clears host FPU state
2. **Execute Operation**: `std::fma()` performs computation, potentially setting host FPU flags
3. **Test Exceptions**: `__remill_fpu_exception_test(kFPUExceptionAll)` at [tests/AArch64/Run.cpp:300-304]() reads host flags
4. **Update State**: `SetFPSRStatusFlags()` at [lib/Arch/AArch64/Semantics/FLAGS.cpp:161-168]() mirrors flags to `SR` fields

**Denormal Handling**: 

The special case at [lib/Arch/AArch64/Semantics/BINARY.cpp:284-288]() prevents spurious underflow flags when multiplying denormal numbers, matching native hardware behavior. The `IsDenormal()` function checks if a floating-point value has zero exponent but non-zero mantissa.

**FPU Environment Setup**:

Before each test execution, the FPU environment is reset at [tests/AArch64/Run.cpp:712-714]():
```cpp
std::fesetenv(FE_DFL_ENV);
std::feclearexcept(FE_ALL_EXCEPT);
std::fesetround(FE_TONEAREST);
```

This ensures consistent rounding mode and exception state between native and lifted execution.

Sources: [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:18-97](), [lib/Arch/AArch64/Semantics/BINARY.cpp:268-317](), [lib/Arch/AArch64/Semantics/FLAGS.cpp:161-168]()

## Writing New Test Cases

New tests follow the established macro structure and should exercise edge cases and special values.

**Test Creation Steps:**

1. **Choose Category**: Place test in appropriate subdirectory:
   - `tests/AArch64/BINARY/` for arithmetic
   - `tests/AArch64/SIMD/` for vector operations
   - `tests/AArch64/DATAXFER/` for loads/stores
   - etc.

2. **Define Test Structure**:
```assembly
TEST_BEGIN(ISEL_NAME, test_function_name, num_args)
TEST_INPUTS(
    arg1_val1, arg2_val1,
    arg1_val2, arg2_val2,
    // Edge cases:
    0x0000000000000000, 0x0000000000000000,  // Zero
    0x7FFFFFFFFFFFFFFF, 0x7FFFFFFFFFFFFFFF,  // Max positive
    0x8000000000000000, 0x8000000000000000,  // Min negative
    0xFFFFFFFFFFFFFFFF, 0xFFFFFFFFFFFFFFFF)  // All bits set

    // Test code using ARG1_64, ARG2_64, etc.
    add x0, x1, x2
TEST_END
```

3. **Include in Tests.S**: Add `#include "tests/AArch64/CATEGORY/FILENAME.S"` at appropriate location in [tests/AArch64/Tests.S]()

4. **Build and Verify**:
```bash
cmake --build build --target lift-aarch64-tests
cmake --build build --target run-aarch64-tests
ctest -R aarch64 --verbose
```

**Test Input Guidelines:**

| Value Type | Example Values | Purpose |
|------------|---------------|---------|
| Zero | 0x0000000000000000 | Test zero handling |
| Small positive | 0x0000000000000001 | Test minimal positive |
| Near-max positive | 0x7FFFFFFFFFFFFFFE | Test overflow edge |
| Max positive | 0x7FFFFFFFFFFFFFFF | Test maximum signed |
| Min negative | 0x8000000000000000 | Test sign bit |
| Small negative | 0xFFFFFFFFFFFFFFFE | Test minimal negative |
| All bits set | 0xFFFFFFFFFFFFFFFF | Test -1 / maximum unsigned |
| Denormal (FP) | 0x0000000000000001 | Test subnormal floats |
| NaN (FP) | 0x7FF8000000000000 | Test not-a-number |
| Infinity (FP) | 0x7FF0000000000000 | Test positive infinity |

**Argument Access Macros** at [tests/AArch64/Tests.S:223-230]():
- `ARG1_64`, `ARG1_32`: First argument (X0/W0)
- `ARG2_64`, `ARG2_32`: Second argument (X1/W1)  
- `ARG3_64`, `ARG3_32`: Third argument (X2/W2)

**Common Pitfalls:**
- Forgetting to update PC after instruction execution
- Not handling condition code flags correctly
- Missing edge cases for NaN/infinity in FP instructions
- Incorrect operand sizes (32-bit vs 64-bit)

Sources: [tests/AArch64/Tests.S:16-26](), [tests/AArch64/Tests.S:54-116](), [tests/AArch64/Tests.S:223-230]()

## Conclusion

The AArch64 testing system is a critical component of Remill that ensures the correctness of instruction lifting. By executing code both natively and in lifted form, then comparing the results, it provides confidence that Remill preserves instruction semantics correctly. This testing approach helps identify bugs or inaccuracies in the lifting process, ensuring that Remill remains a reliable tool for binary translation.

---

# Page: Test Execution and State Comparison

# Test Execution and State Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/remill/Arch/AArch64/Runtime/State.h](include/remill/Arch/AArch64/Runtime/State.h)
- [include/remill/Arch/Runtime/Float.h](include/remill/Arch/Runtime/Float.h)
- [include/remill/Arch/X86/Runtime/State.h](include/remill/Arch/X86/Runtime/State.h)
- [lib/Arch/AArch64/Semantics/BINARY.cpp](lib/Arch/AArch64/Semantics/BINARY.cpp)
- [lib/Arch/AArch64/Semantics/FLAGS.cpp](lib/Arch/AArch64/Semantics/FLAGS.cpp)
- [lib/Arch/Runtime/Intrinsics.cpp](lib/Arch/Runtime/Intrinsics.cpp)
- [lib/Arch/X86/Semantics/FLAGS.cpp](lib/Arch/X86/Semantics/FLAGS.cpp)
- [tests/AArch64/Run.cpp](tests/AArch64/Run.cpp)
- [tests/X86/Run.cpp](tests/X86/Run.cpp)
- [tests/X86/Tests.S](tests/X86/Tests.S)

</details>



## Overview

This document explains how Remill validates the correctness of lifted code by executing test cases in two modes: natively on the host CPU and through lifted LLVM IR. The results are compared to ensure semantic equivalence. This dual-execution model is the core of Remill's correctness verification.

The test execution framework handles fault recovery through signal handlers, normalizes architectural state for comparison, and validates both register state and memory mutations.

Related pages: [X86 Testing Framework](5.1), [AArch64 Testing Framework](5.2), [Writing Test Cases](5.4)

## Dual-Execution Model

Remill's testing framework executes each test case twice: once natively on the real CPU and once through the lifted LLVM IR. This allows direct comparison of the architectural state to verify semantic correctness.

### Test Execution Architecture

```mermaid
graph TB
    subgraph "Test Definition"
        TEST_BEGIN["TEST_BEGIN macro"]
        TEST_INPUTS["TEST_INPUTS macro"]
        TEST_END["TEST_END macro"]
        TEST_TABLE["__x86_test_table<br/>__aarch64_test_table"]
    end
    
    subgraph "Test Runner (InstrTest)"
        PARAM["GetParam()<br/>returns TestInfo*"]
        NATIVE_EXEC["Native Execution"]
        LIFTED_EXEC["Lifted Execution"]
        COMPARE["State Comparison"]
    end
    
    subgraph "Native Path"
        INVOKE["InvokeTestCase(args)"]
        SAVE_STATE_BEFORE["Save to gLiftedState"]
        NATIVE_CODE["Execute native instruction"]
        SAVE_STATE_AFTER["Save to gNativeState"]
        STACK_SWITCH["Stack switching via gStackSwitcher"]
    end
    
    subgraph "Lifted Path"
        LOAD_STATE["Load gLiftedState"]
        LIFTED_FUNC["Execute lifted_func()"]
        MUTATE_STATE["Mutate gLiftedState"]
    end
    
    subgraph "Comparison"
        STATE_CMP["Compare gLiftedState vs gNativeState"]
        STACK_CMP["Compare gLiftedStack vs gNativeStack"]
        NORMALIZE["Normalize state fields"]
    end
    
    TEST_BEGIN --> TEST_TABLE
    TEST_INPUTS --> TEST_TABLE
    TEST_END --> TEST_TABLE
    
    TEST_TABLE --> PARAM
    PARAM --> NATIVE_EXEC
    PARAM --> LIFTED_EXEC
    
    NATIVE_EXEC --> INVOKE
    INVOKE --> SAVE_STATE_BEFORE
    SAVE_STATE_BEFORE --> STACK_SWITCH
    STACK_SWITCH --> NATIVE_CODE
    NATIVE_CODE --> SAVE_STATE_AFTER
    SAVE_STATE_AFTER --> COMPARE
    
    LIFTED_EXEC --> LOAD_STATE
    LOAD_STATE --> LIFTED_FUNC
    LIFTED_FUNC --> MUTATE_STATE
    MUTATE_STATE --> COMPARE
    
    COMPARE --> STATE_CMP
    COMPARE --> STACK_CMP
    STATE_CMP --> NORMALIZE
```

**Diagram: Test Execution Flow**

Sources: [tests/X86/Run.cpp:861-933](), [tests/AArch64/Run.cpp:694-763]()
</thinking>

### Key Data Structures

| Structure | Purpose | Location |
|-----------|---------|----------|
| `gLiftedState` | Stores machine state before native execution, used as input for lifted execution | [tests/X86/Run.cpp:103]() |
| `gNativeState` | Stores machine state after native execution | [tests/X86/Run.cpp:106]() |
| `gLiftedStack` | Stack memory used by lifted code | [tests/X86/Run.cpp:68]() |
| `gNativeStack` | Stack memory used by native code | [tests/X86/Run.cpp:69]() |
| `gTestToRun` | Function pointer to the native test case | [tests/X86/Run.cpp:116]() |
| `gStackSwitcher` | Used to swap between normal stack and test stack | [tests/X86/Run.cpp:121]() |

Sources: [tests/X86/Run.cpp:57-129](), [tests/AArch64/Run.cpp:51-111]()

## Native Test Execution

Native test execution runs the actual machine code on the host CPU to capture the "ground truth" behavior.

### Execution Flow

```mermaid
sequenceDiagram
    participant Test as Test Harness
    participant Invoke as InvokeTestCase
    participant DoInvoke as DoInvokeTestCase
    participant Stack as gLiftedStack
    participant Native as Native Test Code
    participant SaveAfter as __x86_save_state_after
    
    Test->>Invoke: InvokeTestCase(arg1, arg2, arg3)
    Invoke->>Invoke: Push GPRs (rax-r15)
    Invoke->>DoInvoke: call DoInvokeTestCase
    DoInvoke->>DoInvoke: Initialize FPU (fninit, fldz×8)
    DoInvoke->>DoInvoke: Load vector regs (SET_VEC)
    DoInvoke->>DoInvoke: Load RFLAGS from gRflagsForTest
    DoInvoke->>Stack: xchg RSP, [gStackSwitcher]
    DoInvoke->>Stack: Save state to gLiftedState
    DoInvoke->>Native: jmp [gTestToRun]
    Native->>Native: Execute test instruction
    Native->>SaveAfter: jmp __x86_save_state_after
    SaveAfter->>SaveAfter: Save state to gNativeState
    SaveAfter->>Stack: xchg RSP, [gStackSwitcher]
    SaveAfter->>DoInvoke: ret
    DoInvoke->>Invoke: ret
    Invoke->>Invoke: Pop GPRs (r15-rax)
    Invoke->>Test: ret
```

**Diagram: Native Execution Sequence**

Sources: [tests/X86/Tests.S:195-308](), [tests/X86/Run.cpp:896-902]()

### Stack Switching Mechanism

Native tests execute on a special stack (`gLiftedStack`) to enable direct comparison with lifted execution. The `gStackSwitcher` variable holds the address to swap with RSP:

```
Before switch: RSP points to normal call stack
               gStackSwitcher contains &gLiftedStack._redzone2[0]

After switch:  RSP points to &gLiftedStack._redzone2[0]
               gStackSwitcher contains previous RSP value
```

This allows both native and lifted code to operate on the same stack memory, making stack effects directly comparable.

Sources: [tests/X86/Tests.S:246](), [tests/X86/Run.cpp:887]()

## Lifted Test Execution

Lifted execution runs the LLVM IR generated by Remill, using the same initial state captured during native execution.

### Execution Flow

```mermaid
sequenceDiagram
    participant Test as Test Harness
    participant Setup as State Setup
    participant Lifted as lifted_func
    participant Memory as Memory Intrinsics
    participant State as gLiftedState
    
    Test->>Setup: Copy gLiftedState (captured from native)
    Test->>Setup: Reset stack to gRandomStack
    Test->>Setup: Set RIP to test_begin address
    Test->>Setup: std::fesetenv(FE_DFL_ENV)
    Setup->>Lifted: lifted_func(gLiftedState, pc, nullptr)
    
    loop For each instruction operation
        Lifted->>State: Read operands from state
        Lifted->>Memory: __remill_read_memory_N(addr)
        Memory-->>Lifted: Return value
        Lifted->>Lifted: Compute result
        Lifted->>Memory: __remill_write_memory_N(addr, value)
        Lifted->>State: Write result to state
    end
    
    Lifted-->>Test: Return
    Test->>Test: Compare gLiftedState vs gNativeState
```

**Diagram: Lifted Execution Sequence**

Sources: [tests/X86/Run.cpp:916-931](), [tests/AArch64/Run.cpp:744-763]()

### Memory Access Intrinsics

Lifted code accesses memory through intrinsic functions that validate addresses and access the test stack:

```cpp
template <typename T>
NEVER_INLINE static T &AccessMemory(addr_t addr) {
  if (!(addr >= gStackBase && (addr + sizeof(T)) <= gStackLimit)) {
    EXPECT_TRUE(!"Memory access falls outside the valid range of the stack.");
  }
  return *reinterpret_cast<T *>(static_cast<uintptr_t>(addr));
}
```

These intrinsics are implemented for various sizes: `__remill_read_memory_8/16/32/64`, `__remill_write_memory_8/16/32/64`, and floating-point variants.

Sources: [tests/X86/Run.cpp:82-88](), [tests/X86/Run.cpp:156-198]()

## Signal Handling for Fault Recovery

Test execution uses signal handlers to gracefully handle faults (SIGSEGV, SIGILL, SIGFPE, SIGBUS) that may occur during test execution. This allows tests to verify that instructions causing exceptions behave identically in both native and lifted forms.

### Signal Handler Setup

```mermaid
graph TB
    subgraph "Signal Handler Installation"
        MAIN["main() initialization"]
        SETUP["SetupSignalHandlers()"]
        SIGACT["struct sigaction"]
        HANDLER["RecoverFromError handler"]
        ALT_STACK["sigaltstack (gSigStack)"]
    end
    
    subgraph "Fault Occurrence"
        FAULT["Fault during test<br/>(SIGSEGV/SIGILL/etc)"]
        SIGNAL["OS delivers signal"]
        RECOVER["RecoverFromError(sig, info, ctx)"]
    end
    
    subgraph "Recovery Process"
        CHECK["Check gInNativeTest"]
        COPY_NATIVE["Copy gLiftedState → gNativeState"]
        EXTRACT["Extract state from ucontext_t"]
        LONGJMP["siglongjmp(gJmpBuf, 0)"]
        RETURN["Return to setjmp point"]
    end
    
    MAIN --> SETUP
    SETUP --> SIGACT
    SETUP --> HANDLER
    SETUP --> ALT_STACK
    
    FAULT --> SIGNAL
    SIGNAL --> RECOVER
    RECOVER --> CHECK
    CHECK -->|Native| COPY_NATIVE
    CHECK -->|Lifted| EXTRACT
    COPY_NATIVE --> LONGJMP
    EXTRACT --> LONGJMP
    LONGJMP --> RETURN
```

**Diagram: Signal Handler Recovery Flow**

Sources: [tests/X86/Run.cpp:1244-1360](), [tests/AArch64/Run.cpp:906-1015]()

### Signal Context Extraction

When a fault occurs, the signal handler extracts the machine state from the `ucontext_t` structure and saves it to the appropriate state structure:

| Architecture | Context Structure | State Extraction |
|--------------|-------------------|------------------|
| X86-64 | `mcontext->gregs[]` | GPRs mapped via `REG_RAX`, `REG_RBX`, etc. |
| AArch64 | `mcontext.regs[]` | GPRs accessed via array indices |

The handler checks `gInNativeTest` to determine whether to save to `gNativeState` (for native faults) or continue normally (for lifted faults where the state is already in `gLiftedState`).

Sources: [tests/X86/Run.cpp:1271-1358](), [tests/AArch64/Run.cpp:923-1012]()

### setjmp/longjmp Recovery

The test framework uses `sigsetjmp` to establish recovery points:

```cpp
if (!sigsetjmp(gJmpBuf, true)) {
  gInNativeTest = true;
  InvokeTestCase(arg1, arg2, arg3);
} else {
  native_test_faulted = true;
}
```

If a signal occurs, `siglongjmp(gJmpBuf, 0)` returns control to the setjmp point with a non-zero value, allowing the test to detect and handle the fault.

Sources: [tests/X86/Run.cpp:897-902](), [tests/X86/Run.cpp:412]()

## State Comparison Process

After both native and lifted executions complete, the framework compares the resulting states to verify semantic equivalence.

### State Normalization

Before comparison, various state fields are normalized to account for implementation differences:

```mermaid
graph TB
    subgraph "State Normalization Process"
        RAW_STATE["Raw State Structures"]
        
        NORMALIZE_FPU["Normalize FPU State"]
        NORMALIZE_FLAGS["Normalize Flags"]
        NORMALIZE_REGS["Normalize Registers"]
        NORMALIZE_IGNORED["Apply Ignored Flags Mask"]
        
        FPU_DETAILS["• Clear ST registers (compared via MMX/ST)<br/>• Zero dp, fop, ip fields<br/>• Zero tag words<br/>• Zero c1 flag"]
        
        FLAGS_DETAILS["• Copy aflag → rflag<br/>• Apply ignored_flags_mask<br/>• Mask to generic flags (0x0ED7)"]
        
        REG_DETAILS["• Zero hyper_call fields<br/>• Zero _padding fields<br/>• Zero architecture-specific fields"]
        
        COMPARE["memcmp Comparison"]
    end
    
    RAW_STATE --> NORMALIZE_FPU
    RAW_STATE --> NORMALIZE_FLAGS
    RAW_STATE --> NORMALIZE_REGS
    RAW_STATE --> NORMALIZE_IGNORED
    
    NORMALIZE_FPU --> FPU_DETAILS
    NORMALIZE_FLAGS --> FLAGS_DETAILS
    NORMALIZE_REGS --> REG_DETAILS
    
    FPU_DETAILS --> COMPARE
    FLAGS_DETAILS --> COMPARE
    REG_DETAILS --> COMPARE
    NORMALIZE_IGNORED --> COMPARE
```

**Diagram: State Normalization Steps**

Sources: [tests/X86/Run.cpp:938-1042](), [tests/AArch64/Run.cpp:765-848]()

### Architecture-Specific Normalization

#### X86-64 State Normalization

The X86-64 test framework applies extensive normalization:

| Field | Normalization | Reason |
|-------|--------------|---------|
| `x87.fxsave.st[]` | Zeroed | ST registers compared via `st` or `mmx` unions |
| `x87.fxsave.ftw` | Zeroed | Tag word tracking is complex and not fully modeled |
| `x87.fxsave.swd.c1` | Zeroed | C1 flag is difficult to model correctly |
| `x87.fxsave.fop` | Zeroed | Most machines don't record FOP |
| `x87.fxsave.ip` | Zeroed | AMD systems don't set x87 pointer registers |
| `x87.fxsave.dp` | Zeroed | Intel CPUs have stopped tracking this |
| `x87.fxsave.cs/ds` | Zeroed on 32-bit | Deprecated on some CPUs (CPUID.07H.EBX[13]) |
| `x87.fxsave.mxcsr` | Zeroed | Not yet fully supported |
| `rflag` | Masked to 0x0ED7 | Only compare standard arithmetic flags |
| `aflag` | Zeroed | Already copied to rflag |

Sources: [tests/X86/Run.cpp:939-1028]()

#### AArch64 State Normalization

AArch64 normalization is simpler but still includes key steps:

| Field | Normalization | Reason |
|-------|--------------|---------|
| `gpr.x28` | Zeroed | Used as temporary State pointer |
| `gpr.x30` | Zeroed | Link register (return address) |
| `nzcv`, `fpcr`, `fpsr` | Zeroed | Lifted code doesn't update these directly |
| `hyper_call_vector` | Zeroed | Test-specific field |

Sources: [tests/AArch64/Run.cpp:768-790]()

### Comparison Implementation

The framework uses `memcmp` to compare normalized states:

```cpp
if (gLiftedState != gNativeState) {
  EXPECT_TRUE(false) << "States did not match for " << desc;
  // Individual field comparisons for debugging
  DIFF(RAX, gpr.rax.aword);
  DIFF(RBX, gpr.rbx.aword);
  // ... more registers
}
```

If states differ, individual fields are compared to provide detailed failure information.

Sources: [tests/X86/Run.cpp:1075-1177](), [tests/AArch64/Run.cpp:792-848]()

### Special Case: FPU State Comparison

X87 FPU state requires special handling due to precision differences:

```cpp
for (auto i = 0U; i < 8U; ++i) {
  auto lifted_st = lifted_state->st.elems[i].val;
  auto native_st = native_state->st.elems[i].val;
  if (lifted_st != native_st) {
    if (std::abs(lifted_st - native_st) <= 1e-14) {
      lifted_state->st.elems[i].val = native_st;  // Hide the inconsistency
    }
  }
}
```

Floating-point values within a small epsilon (1e-14) are considered equal to account for rounding differences.

Sources: [tests/X86/Run.cpp:1045-1053]()

## Stack Memory Comparison

In addition to register state, the framework compares stack memory to detect incorrect memory operations.

### Stack Comparison Process

```mermaid
graph LR
    subgraph "Stack Structures"
        RANDOM["gRandomStack<br/>(initial random data)"]
        LIFTED["gLiftedStack<br/>(used by lifted code)"]
        NATIVE["gNativeStack<br/>(used by native code)"]
    end
    
    subgraph "Comparison"
        BYTE_COMPARE["Byte-by-byte comparison"]
        REPORT["Report differing offsets"]
    end
    
    RANDOM -->|"Copied before native"| LIFTED
    RANDOM -->|"Copied before lifted"| LIFTED
    
    LIFTED -->|"After native execution"| NATIVE
    LIFTED -->|"After lifted execution"| LIFTED
    
    NATIVE --> BYTE_COMPARE
    LIFTED --> BYTE_COMPARE
    BYTE_COMPARE --> REPORT
```

**Diagram: Stack Memory Comparison**

Sources: [tests/X86/Run.cpp:913-914](), [tests/X86/Run.cpp:1179-1194]()

### Implementation

The comparison iterates through stack bytes and reports differences:

```cpp
if (gLiftedStack != gNativeStack) {
  LOG(ERROR) << "Stacks did not match for " << desc;
  
  for (size_t i = 0; i < sizeof(gLiftedStack.bytes); ++i) {
    if (gLiftedStack.bytes[i] != gNativeStack.bytes[i]) {
      LOG(ERROR) << "Lifted stack at 0x" << std::hex
                 << reinterpret_cast<uintptr_t>(&(gLiftedStack.bytes[i]))
                 << " does not match native stack at 0x" << std::hex
                 << reinterpret_cast<uintptr_t>(&(gNativeStack.bytes[i]));
    }
  }
  
  EXPECT_TRUE(!"Lifted and native stacks did not match.");
}
```

This detailed reporting helps identify the exact location and nature of stack corruption or incorrect memory operations.

Sources: [tests/AArch64/Run.cpp:850-864]()

## Test Parameterization

Tests are parameterized using Google Test's `TestWithParam` feature, allowing the same test logic to run across multiple test cases.

### Test Discovery

```mermaid
graph TB
    subgraph "Test Registration"
        TABLE_BEGIN["__x86_test_table_begin<br/>__aarch64_test_table_begin"]
        TABLE_END["__x86_test_table_end<br/>__aarch64_test_table_end"]
        TEST_INFO["Array of TestInfo structures"]
    end
    
    subgraph "Test Enumeration"
        MAIN_INIT["main() initialization"]
        ITERATE["Iterate table entries"]
        PUSH["gTests.push_back(info)"]
    end
    
    subgraph "Test Execution"
        GTEST["Google Test Framework"]
        INSTANTIATE["INSTANTIATE_TEST_SUITE_P"]
        PARAM["testing::ValuesIn(gTests)"]
        RUN["InstrTest::SemanticsMatchNative"]
    end
    
    TABLE_BEGIN --> TEST_INFO
    TABLE_END --> TEST_INFO
    TEST_INFO --> MAIN_INIT
    
    MAIN_INIT --> ITERATE
    ITERATE --> PUSH
    
    PUSH --> GTEST
    GTEST --> INSTANTIATE
    INSTANTIATE --> PARAM
    PARAM --> RUN
```

**Diagram: Test Discovery and Parameterization**

Sources: [tests/X86/Run.cpp:1362-1383](), [tests/AArch64/Run.cpp:1073-1086]()

### Running Tests with Different Flags

For each test case, the framework runs multiple iterations with different flag combinations:

**X86-64:**
```cpp
for (auto i = 0U; i < 4096U; ++i) {
  Flags flags = {};
  flags.cf = (i & FLAG_CF) ? 1 : 0;
  flags.pf = (i & FLAG_PF) ? 1 : 0;
  flags.af = (i & FLAG_AF) ? 1 : 0;
  flags.zf = (i & FLAG_ZF) ? 1 : 0;
  flags.sf = (i & FLAG_SF) ? 1 : 0;
  flags.df = (i & FLAG_DF) ? 1 : 0;
  flags.of = (i & FLAG_OF) ? 1 : 0;
  
  RunWithFlags(info, flags, ss.str(), args[0], args[1], args[2]);
}
```

**AArch64:**
```cpp
for (uint32_t i = 0; i <= 0xFU; ++i) {
  NZCV flags;
  flags.flat = i << 28;  // N, Z, C, V in bits 31-28
  
  RunWithFlags(info, flags, ss2.str(), args[0], args[1], args[2]);
}
```

This ensures that instructions behave correctly regardless of initial flag state.

Sources: [tests/X86/Run.cpp:1214-1229](), [tests/AArch64/Run.cpp:886-895]()

## FPU Environment Management

Both X86 and AArch64 tests require careful management of the floating-point environment to ensure consistent behavior.

### X86-64 FPU Initialization

The X86 test framework initializes the FPU before each native test:

```cpp
// Reset the FPU, and fill the stack with +0.0
fninit
fldz
fldz
fldz
fldz
fldz
fldz
fldz
fldz
fninit

// Ensure FPU is set to double extended precision
fldcw [RIP + SYMBOL(fpu_cwd)]  // Load 0x37F (default control word)
```

This ensures:
- FPU exceptions are masked (overflow/underflow safe)
- ST registers are cleared and tagged appropriately
- Precision is set to double extended (80-bit)

Sources: [tests/X86/Tests.S:206-229]()

### AArch64 FPU Environment

AArch64 tests explicitly reset the FPU environment before both native and lifted execution:

```cpp
std::fesetenv(FE_DFL_ENV);
std::feclearexcept(FE_ALL_EXCEPT);
std::fesetround(FE_TONEAREST);
```

This establishes a consistent rounding mode and exception state. However, older glibc versions have bugs with MXCSR handling, requiring additional workarounds:

```cpp
static void FixGlibcMxcsrBug() {
  const uint32_t FE_ALL_EXCEPT_X86 = (FE_ALL_EXCEPT | FE_DENORMALOPERAND);
  uint32_t mxcsr = 0;
  asm("stmxcsr %0;" : "=m"(mxcsr));
  
  // Clear exceptions in MXCSR
  mxcsr &= ~FE_ALL_EXCEPT_X86;
  
  // Set the exception mask for future exceptions
  mxcsr |= (FE_ALL_EXCEPT_X86 << 7);
  
  asm("ldmxcsr %0;" : : "m"(mxcsr));
}
```

Sources: [tests/X86/Run.cpp:818-845](), [tests/AArch64/Run.cpp:712-757]()

### Exception Flag Mapping

Tests map between host FPU exceptions and Remill's internal exception representation:

| Remill Flag | X86 Flag | Standard C Flag |
|-------------|----------|-----------------|
| `kFPUExceptionInvalid` | FSW.ie | FE_INVALID |
| `kFPUExceptionDenormal` | FSW.de | FE_DENORMAL(OPERAND) |
| `kFPUExceptionDivByZero` | FSW.ze | FE_DIVBYZERO |
| `kFPUExceptionOverflow` | FSW.oe | FE_OVERFLOW |
| `kFPUExceptionUnderflow` | FSW.ue | FE_UNDERFLOW |
| `kFPUExceptionPrecision` | FSW.pe | FE_INEXACT |

Functions like `MapFpuExceptToFe` and `MapFeToFpuExcept` translate between these representations.

Sources: [tests/X86/Run.cpp:290-336](), [tests/AArch64/Run.cpp:231-277]()

## Conclusion

The Thumb instruction testing framework provides a comprehensive solution for verifying the correctness of Remill's Thumb instruction lifting. By combining randomized testing, regression testing, and targeted test cases, it ensures that all aspects of Thumb instruction behavior are correctly implemented in the lifting process.

The framework accounts for the specialized aspects of Thumb mode, such as different PC calculation, instruction alignment, and execution contexts, ensuring that the LLVM IR generated by Remill accurately represents the semantics of Thumb instructions.

---

# Page: Writing Test Cases

# Writing Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S](tests/AArch64/BINARY/FMADD_t_FLOATDP3.S)
- [tests/AArch64/Tests.S](tests/AArch64/Tests.S)
- [tests/X86/Run.cpp](tests/X86/Run.cpp)
- [tests/X86/Tests.S](tests/X86/Tests.S)

</details>



## Purpose and Scope

This page provides a practical guide for writing new test cases in Remill's testing framework. It covers the macro-based test definition system, input specification, handling of special values, and common patterns for testing instruction semantics. For information about the test framework architecture and how tests are executed, see [Test Execution and State Comparison](#5.3). For architecture-specific framework details, see [X86 Testing Framework](#5.1) and [AArch64 Testing Framework](#5.2).

---

## Test Case Structure

Test cases are written in assembly language and use a macro-based system to register themselves into a special section of the test binary. Each test is self-contained and includes the instruction to test, input values, and metadata.

### Basic Test Anatomy

```mermaid
graph TB
    TEST_BEGIN["TEST_BEGIN(isel_name, instr_name, num_args)"]
    TEST_INPUTS["TEST_INPUTS(val1, val2, ...)"]
    SETUP["Register Setup Code"]
    INSTRUCTION["Instruction to Test"]
    TEST_END["TEST_END"]
    
    TEST_BEGIN --> TEST_INPUTS
    TEST_INPUTS --> SETUP
    SETUP --> INSTRUCTION
    INSTRUCTION --> TEST_END
    
    TEST_BEGIN -.->|"Creates TestInfo entry"| TABLE["__x86_test_table section"]
    TEST_INPUTS -.->|"Populates args_begin/args_end"| TABLE
    TEST_END -.->|"Marks test_end address"| TABLE
```

**Test Registration Flow**

Sources: [tests/X86/Tests.S:53-101](), [tests/AArch64/Tests.S:54-104]()

### The TEST_BEGIN Macro

The `TEST_BEGIN` macro defines the start of a test case and registers it in the test table.

**X86 Signature:**
```assembly
TEST_BEGIN(instr_name, num_args)
```

**AArch64 Signature:**
```assembly
TEST_BEGIN(isel_name, instr_name, num_args)
```

| Parameter | Description |
|-----------|-------------|
| `isel_name` | (AArch64 only) The instruction selection pattern name from semantics |
| `instr_name` | The instruction mnemonic or descriptive name |
| `num_args` | Number of input arguments (0-3) |

The macro generates:
- A globally visible function symbol
- An entry in the `__x86_test_table` or `__aarch64_test_table` section
- A `struct TestInfo` entry containing test metadata

**Example:**
```assembly
TEST_BEGIN(ADD_32_ADDSUB_IMM, add_w_imm, 1)
```

Sources: [tests/X86/Tests.S:53-77](), [tests/AArch64/Tests.S:54-81]()

### The TEST_INPUTS Macro

The `TEST_INPUTS` macro specifies the concrete values to test with. Each test can have multiple input sets, and the test framework will run the test once for each set.

```assembly
TEST_INPUTS(
    arg1_value1, arg2_value1, arg3_value1,
    arg1_value2, arg2_value2, arg3_value2,
    ...
)
```

The macro:
- Places values in the `.data` section at 8-byte alignment
- Adds 3 trailing zeros to allow overflow when num_args < 3
- Sets up `args_begin` and `args_end` pointers in the `TestInfo` structure

**Example with 2 arguments:**
```assembly
TEST_INPUTS(
    0x00000000, 0x00000000,
    0x00000001, 0xFFFFFFFF,
    0x7FFFFFFF, 0x00000001
)
```

Sources: [tests/X86/Tests.S:119-126](), [tests/AArch64/Tests.S:109-116]()

### The TEST_END Macro

The `TEST_END` macro marks the end of the test case. It:
- Records the test end address (before any return/branch)
- Branches to state-saving code (in non-generator mode)
- Terminates the test table entry with a null quad

```assembly
TEST_END
```

Sources: [tests/X86/Tests.S:83-101](), [tests/AArch64/Tests.S:87-104]()

---

## Specifying Test Inputs

### Argument Access in Tests

Input arguments are accessible through architecture-specific macros:

**X86:**
```assembly
ARG1_8, ARG1_16, ARG1_32, ARG1_64  // First argument (rdi/edi/di/dil)
ARG2_8, ARG2_16, ARG2_32, ARG2_64  // Second argument (rsi/esi/si/sil)
ARG3_8, ARG3_16, ARG3_32, ARG3_64  // Third argument (rdx/edx/dx/dl)
```

**AArch64:**
```assembly
ARG1_32  // w0
ARG1_64  // x0
ARG2_32  // w1
ARG2_64  // x1
ARG3_32  // w2
ARG3_64  // x2
```

Sources: [tests/X86/ABI.S](), [tests/AArch64/Tests.S:223-230]()

### Standard Test Input Patterns

```mermaid
graph LR
    subgraph "Common Integer Patterns"
        ZERO["Zero (0x00000000)"]
        ONE["One (0x00000001)"]
        NEG_ONE["Negative One (0xFFFFFFFF)"]
        MAX_POS["Max Positive (0x7FFFFFFF)"]
        MIN_NEG["Min Negative (0x80000000)"]
    end
    
    subgraph "Common FP32 Patterns"
        FP_ZERO["Zero (0x00000000)"]
        FP_DENORM["Denormal (0x00000001)"]
        FP_NEAR_ONE["Near 1.0 (0x3FFFFFFF)"]
        FP_TWO["2.0 (0x40000000)"]
        FP_INF["Infinity (0x7F800000)"]
        FP_NAN["NaN (0x7FC00000)"]
    end
    
    subgraph "Common FP64 Patterns"
        D_ZERO["Zero (0x0000000000000000)"]
        D_DENORM["Denormal (0x0000000000000001)"]
        D_ONE["1.0 (0x3FF0000000000000)"]
        D_TWO["2.0 (0x4000000000000000)"]
        D_INF["Infinity (0x7FF0000000000000)"]
        D_NAN["NaN (0x7FF8000000000000)"]
    end
```

**Predefined FP32 Test Inputs (AArch64):**
```assembly
TEST_INPUTS_FP32
```
Expands to common 32-bit floating-point edge cases.

**Predefined FP64 Test Inputs (AArch64):**
```assembly
TEST_INPUTS_FP64
```
Expands to common 64-bit floating-point edge cases including infinities and NaNs.

Sources: [tests/AArch64/Tests.S:232-255]()

### Handling Special Floating-Point Values

When testing floating-point instructions, include these special values:

| Value | 32-bit Hex | 64-bit Hex | Description |
|-------|-----------|-----------|-------------|
| Positive Zero | 0x00000000 | 0x0000000000000000 | +0.0 |
| Negative Zero | 0x80000000 | 0x8000000000000000 | -0.0 |
| Denormal | 0x00000001 | 0x0000000000000001 | Smallest representable |
| Near One | 0x3FFFFFFF | 0x3FFFFFFFFFFFFFFF | Just below 1.0 (tests rounding) |
| Positive Infinity | 0x7F800000 | 0x7FF0000000000000 | +∞ |
| Negative Infinity | 0xFF800000 | 0xFFF0000000000000 | -∞ |
| Quiet NaN | 0x7FC00000 | 0x7FF8000000000000 | NaN |
| Signaling NaN | 0x7FA00000 | 0x7FF4000000000000 | SNaN |

**Example with comments documenting expected behavior:**
```assembly
TEST_BEGIN(FMADD_D_FLOATDP3, fmadd_d_pos_floatdp3, 2)
TEST_INPUTS(
    0x0000000000000000, 0x0000000000000000, // 0, 0
    0x0000000000000000, 0x0000000000000001, // 0, smallest representable float
    0x3fffffffffffffff, 0x0000000000000001, // 1.999999999999999, small float
    0x7FFFFFFFFFFFFFFF, 0x7FFFFFFFFFFFFFFF, // NaN, NaN
    0xffffffffffffffff, 0xffffffffffffffff) // -NaN, -NaN

    fmov d0, ARG1_64
    fmov d1, ARG2_64
    fmov d2, #0x22
    fmadd d3, d0, d1, d2
TEST_END
```

Sources: [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:59-77]()

---

## Writing the Test Body

### Register Setup Pattern

1. Load input arguments from ARGn macros into appropriate registers
2. Set up any additional state (e.g., vector registers, immediate values)
3. Execute the instruction being tested
4. Let TEST_END handle state capture

**Integer Instruction Example:**
```assembly
TEST_BEGIN(ADD, add_r64_r64, 2)
TEST_INPUTS(
    0, 0,
    1, 1,
    0x7FFFFFFFFFFFFFFF, 1)
    
    mov rax, ARG1_64
    mov rbx, ARG2_64
    add rax, rbx
TEST_END
```

**Floating-Point Instruction Example:**
```assembly
TEST_BEGIN(FADD_D_FLOATDP2, fadd_d, 2)
TEST_INPUTS(TEST_INPUTS_FP64)
    
    fmov d0, ARG1_64
    fmov d1, ARG2_64
    fadd d2, d0, d1
TEST_END
```

**Vector Instruction Example:**
```assembly
TEST_BEGIN(PADDQ, paddq_xmm_xmm, 2)
TEST_INPUTS(
    0x0123456789ABCDEF, 0xFEDCBA9876543210)
    
    movq xmm0, ARG1_64
    movq xmm1, ARG2_64
    paddq xmm0, xmm1
TEST_END
```

Sources: [tests/X86/BINARY/ADD.S](), [tests/AArch64/BINARY/FADD_t_FLOATDP2.S]()

### Memory Operations

For tests involving memory operations, use the stack provided by the test framework:

**X86 Memory Test Pattern:**
```assembly
TEST_BEGIN_MEM(MOV, mov_r64_m64, 1)
TEST_INPUTS(0x1122334455667788)
    
    mov rax, ARG1_64
    push rax
    mov rbx, QWORD PTR [rsp]
    pop rax
TEST_END_MEM
```

**AArch64 Memory Test Pattern:**
```assembly
TEST_BEGIN(LDR_64_LDST_POS, ldr_x_pos, 1)
TEST_INPUTS(0x1122334455667788)
    
    mov x0, ARG1_64
    str x0, [sp, #-16]!
    ldr x1, [sp], #16
TEST_END
```

Sources: [tests/X86/DATAXFER/MOV.S](), [tests/AArch64/DATAXFER/LDR_n_LDST_POS.S]()

---

## Flag Testing

The X86 test framework automatically tests all combinations of arithmetic flags (CF, PF, AF, ZF, SF, DF, OF) for each test input. The test harness iterates through all 128 combinations of these 7 flags.

### Ignoring Undefined Flags

Some instructions leave certain flags in an undefined state. Use `TEST_IGNORE_FLAGS` to mask these:

```assembly
TEST_BEGIN(MUL, mul_r64, 1)
TEST_INPUTS(0x0000000000000002)
TEST_IGNORE_FLAGS(OF | SF | ZF | AF | PF)  // CF is defined, others aren't
    
    mov rax, ARG1_64
    mul rax
TEST_END
```

The macro sets the `ignored_flags_mask` field in the `TestInfo` structure, which is used during state comparison to ignore differences in undefined flags.

Sources: [tests/X86/Tests.S:103-114](), [tests/X86/Run.cpp:1023-1028]()

---

## Common Patterns and Conventions

### Test Naming Convention

```mermaid
graph LR
    MNEMONIC["Instruction Mnemonic"]
    VARIANT["Operand Type Suffix"]
    DESC["Descriptive Qualifier"]
    NUM_ARGS["Number of Arguments"]
    
    MNEMONIC --> VARIANT
    VARIANT --> DESC
    DESC --> NUM_ARGS
    
    MNEMONIC -.->|"Example: ADD"| EX1["add"]
    VARIANT -.->|"_r64, _xmm, _m32"| EX2["add_r64_r64"]
    DESC -.->|"_with_carry"| EX3["add_r64_r64_with_carry"]
    NUM_ARGS -.->|"Append to name"| FINAL["add_r64_r64_with_carry_3"]
```

**Naming Components:**

| Component | Purpose | Examples |
|-----------|---------|----------|
| Base mnemonic | Instruction name | `add`, `mov`, `fadd` |
| Operand types | Register/memory types | `_r64_r64`, `_xmm_m128`, `_w_w` |
| Descriptors | Variants | `_imm`, `_shift`, `_ext` |
| Argument count | Number | `_0`, `_1`, `_2`, `_3` |

**Examples:**
- `add_r64_r64_2` - ADD with two 64-bit register operands, 2 test arguments
- `mov_r32_m32_1` - MOV from memory to 32-bit register, 1 test argument
- `fadd_d_floatdp2_2` - FADD double precision, 2 test arguments

Sources: [tests/X86/Tests.S:38-39](), [tests/AArch64/Tests.S:34-35]()

### Architecture-Specific Variations

**X86 32-bit vs 64-bit Tests:**
```assembly
#if 64 == ADDRESS_SIZE_BITS
# define TEST_BEGIN_64 TEST_BEGIN
# define TEST_END_64 TEST_END
#else
# define TEST_BEGIN_64(instr_name, num_args) \
      .macro IGNORE_ ## instr_name ## __LINE__
# define TEST_END_64 \
      .endm ;
#endif
```

Use `TEST_BEGIN_64`/`TEST_END_64` for tests that only work in 64-bit mode.

**Memory Tests on macOS:**
```assembly
#ifdef __APPLE__
# define TEST_BEGIN_MEM(instr_name, num_args) \
      .macro IGNORE_ ## instr_name ## __LINE__
# define TEST_END_MEM \
      .endm ;
#else
# define TEST_BEGIN_MEM TEST_BEGIN
# define TEST_END_MEM TEST_END
#endif
```

Memory tests are disabled on macOS due to stack handling differences.

Sources: [tests/X86/Tests.S:129-155]()

---

## Debugging Test Failures

### Documenting Known Issues

Use inline comments to document expected failures or platform-specific behavior:

```assembly
TEST_INPUTS(
    0x3fffffff, 0x00000001, // WILL FAIL (Native no underflow, lifted says yes)
    0x3fffffff, 0x3fffffff,
    ...
)
```

This helps distinguish between regressions and known limitations.

Sources: [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:22-23]()

### Common Failure Modes

```mermaid
graph TB
    FAILURE["Test Failure"]
    
    FAILURE --> FLAGS["Flag Mismatch"]
    FAILURE --> REGISTER["Register Mismatch"]
    FAILURE --> MEMORY["Memory Mismatch"]
    FAILURE --> FPU["FPU State Mismatch"]
    
    FLAGS --> FLAGS_UNDEF["Undefined flags not ignored"]
    FLAGS --> FLAGS_WRONG["Incorrect flag calculation"]
    
    REGISTER --> REG_WRITE["Wrong register written"]
    REGISTER --> REG_SIZE["Wrong operand size"]
    
    MEMORY --> MEM_ADDR["Wrong address"]
    MEMORY --> MEM_VALUE["Wrong value"]
    MEMORY --> MEM_SIZE["Wrong access size"]
    
    FPU --> FPU_EXCEPT["Exception flag mismatch"]
    FPU --> FPU_PREC["Precision mismatch"]
    FPU --> FPU_ROUND["Rounding mode issue"]
```

**Failure Analysis Checklist:**

1. **Flag mismatches:** Check if flags are truly defined for this instruction
2. **Floating-point precision:** Native and lifted may differ at the last bit
3. **Exception handling:** Denormals and exceptions may behave differently
4. **Platform differences:** x87 vs SSE, different CPU generations
5. **Undefined behavior:** Operation results in implementation-defined behavior

Sources: [tests/X86/Run.cpp:861-1201]()

---

## Complete Example: Writing a New Test

**Example: Testing the AArch64 FADD instruction**

```assembly
// File: tests/AArch64/BINARY/FADD_t_FLOATDP2.S

// FADD <Dd>, <Dn>, <Dm>
TEST_BEGIN(FADD_D_FLOATDP2, fadd_d_basic, 2)
TEST_INPUTS(
    0x3FF0000000000000, 0x3FF0000000000000,  // 1.0 + 1.0 = 2.0
    0x4000000000000000, 0x3FF0000000000000,  // 2.0 + 1.0 = 3.0
    0x0000000000000000, 0x0000000000000000,  // 0.0 + 0.0 = 0.0
    0x7FF0000000000000, 0x3FF0000000000000,  // inf + 1.0 = inf
    0x7FF8000000000000, 0x3FF0000000000000,  // nan + 1.0 = nan
    0xFFF0000000000000, 0x7FF0000000000000)  // -inf + inf = nan

    fmov d0, ARG1_64
    fmov d1, ARG2_64
    fadd d2, d0, d1
TEST_END

// FADD <Sd>, <Sn>, <Sm>
TEST_BEGIN(FADD_S_FLOATDP2, fadd_s_basic, 2)
TEST_INPUTS(
    0x3F800000, 0x3F800000,  // 1.0 + 1.0 = 2.0
    0x40000000, 0x3F800000,  // 2.0 + 1.0 = 3.0
    0x00000000, 0x00000000,  // 0.0 + 0.0 = 0.0
    0x7F800000, 0x3F800000,  // inf + 1.0 = inf
    0x7FC00000, 0x3F800000)  // nan + 1.0 = nan

    fmov s0, ARG1_32
    fmov s1, ARG2_32
    fadd s2, s0, s1
TEST_END
```

**Key Points:**
1. Two separate tests for double (D) and single (S) precision
2. Test names follow convention: `ISEL_PATTERN, descriptive_name, num_args`
3. Input values include normal numbers, zero, infinity, and NaN
4. Comments document expected behavior
5. Uses appropriate ARG macros for register sizes
6. Clean separation between test cases

Sources: [tests/AArch64/BINARY/FADD_t_FLOATDP2.S](), [tests/AArch64/Tests.S:54-104]()

---

## Test Organization

Tests are organized by instruction category in subdirectories:

```
tests/X86/
├── BINARY/         # Arithmetic operations
├── BITBYTE/        # Bit manipulation
├── CMOV/           # Conditional moves
├── CONVERT/        # Type conversions
├── DATAXFER/       # Data movement
├── LOGICAL/        # Boolean operations
├── MMX/            # MMX instructions
├── ROTATE/         # Rotate operations
├── SHIFT/          # Shift operations
├── SSE/            # SSE/AVX instructions
├── X87/            # x87 FPU instructions
└── Tests.S         # Main test harness
```

Each category file is included from the main `Tests.S` file.

Sources: [tests/X86/Tests.S:333-566](), [tests/AArch64/Tests.S:258-425]()

---

# Page: Runtime Support System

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

# Page: Intrinsics and Memory Access

# Intrinsics and Memory Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/remill/Arch/Runtime/Intrinsics.h](include/remill/Arch/Runtime/Intrinsics.h)
- [include/remill/Arch/Runtime/Operators.h](include/remill/Arch/Runtime/Operators.h)
- [include/remill/BC/IntrinsicTable.h](include/remill/BC/IntrinsicTable.h)
- [lib/Arch/X86/Semantics/CONVERT.cpp](lib/Arch/X86/Semantics/CONVERT.cpp)
- [lib/Arch/X86/Semantics/DATAXFER.cpp](lib/Arch/X86/Semantics/DATAXFER.cpp)
- [lib/BC/IntrinsicTable.cpp](lib/BC/IntrinsicTable.cpp)
- [tests/X86/DATAXFER/LDDQU.S](tests/X86/DATAXFER/LDDQU.S)

</details>



This page documents the intrinsic functions and memory access mechanisms used in Remill's binary translation system. It explains how Remill models memory operations during the lifting process and how intrinsics provide a flexible abstraction layer between the lifted LLVM bitcode and the actual implementation of memory access behaviors.

For information on Hypercalls, which represent OS and special instruction interactions, see [Hypercalls](#6.2).

## Introduction to Remill's Memory Model

Remill takes a unique approach to memory modeling. Rather than directly using LLVM's load and store instructions to represent memory operations in the original binary code, Remill introduces an abstraction layer through memory intrinsics. 

The core of this model is the opaque `Memory` pointer, which represents the program's memory state but defers implementation details to consumers of the lifted code. This approach gives downstream tools the flexibility to implement memory models appropriate for their specific use cases.

```mermaid
graph TD
    subgraph "Remill Memory Model"
        Memory["Memory Pointer<br>(Opaque State)"]
        MemIntrin["Memory Intrinsics<br>__remill_read_memory_*<br>__remill_write_memory_*"]
        BasicBlock["Lifted Basic Block<br>__remill_basic_block"]
        LiftedInst["Lifted Instructions<br>in LLVM IR"]
        
        BasicBlock --> LiftedInst
        LiftedInst --> MemIntrin
        MemIntrin --> Memory
        Memory --> MemIntrin
    end

    subgraph "Downstream Implementation"
        Consumer["Downstream Tool"]
        MemImpl["Memory Implementation<br>(Tool-specific)"]
        
        Consumer --> MemImpl
        MemImpl -.-> Memory
    end

    style Memory fill:#eee,stroke:#333,stroke-width:2px
    style MemIntrin fill:#eee,stroke:#333,stroke-width:2px
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:211-241](), [docs/DESIGN.md:7-11](), [docs/DESIGN.md:28-34]()

## Memory Intrinsics

Memory intrinsics serve as the interface between lifted LLVM bitcode and memory operations. They enable Remill to maintain explicit control over memory access ordering and visibility while allowing downstream tools to determine how memory is actually implemented.

### Core Memory Access Intrinsics

The primary memory intrinsics are categorized into read and write operations of various data widths:

| Type | Intrinsic Functions | Purpose |
|------|---------------------|---------|
| Integer Read | `__remill_read_memory_8/16/32/64` | Read 8/16/32/64-bit integer from memory |
| Integer Write | `__remill_write_memory_8/16/32/64` | Write 8/16/32/64-bit integer to memory |
| Float Read | `__remill_read_memory_f32/f64/f80/f128` | Read 32/64/80/128-bit float from memory |
| Float Write | `__remill_write_memory_f32/f64/f80/f128` | Write 32/64/80/128-bit float to memory |

These intrinsics are declared in the Intrinsics.h header file and referenced in the IntrinsicTable class.

```mermaid
graph LR
    subgraph "Memory Access Flow"
        OrigInst["Original Machine<br>Instruction"]
        SemFunc["Semantic Function<br>(C++ Implementation)"]
        OperRead["Remill Operator<br>e.g., Read(src)"]
        Intrinsic["Memory Intrinsic<br>e.g., __remill_read_memory_32"]
        Memory["Memory Pointer"]
        Result["Result Value"]
        
        OrigInst --> SemFunc
        SemFunc --> OperRead
        OperRead --> Intrinsic
        Intrinsic --> Memory
        Intrinsic --> Result
        Result --> SemFunc
    end
```

Sources: [include/remill/Arch/Runtime/Intrinsics.h:24-64](), [lib/BC/IntrinsicTable.cpp:69-89](), [include/remill/BC/IntrinsicTable.h:48-68](), [docs/LIFE_OF_AN_INSTRUCTION.md:166-178]()

### Memory Order and State

A key design principle in Remill is the explicit ordering of memory operations. The `Memory` pointer serves dual purposes:

1. It represents the current state of the program's memory
2. It enforces a sequential ordering of memory operations

Every memory write intrinsic returns an updated `Memory` pointer, which must be passed to subsequent memory operations. This chain of `Memory` pointer updates creates a happens-before relationship between memory operations and prevents unwanted reordering.

```cpp
// Example of memory operation chaining in bitcode
%1 = call i32 @__remill_read_memory_32(%struct.Memory* %memory, i32 %addr1)
%2 = add i32 %1, 1
%3 = call %struct.Memory* @__remill_write_memory_32(%struct.Memory* %memory, i32 %addr2, i32 %2)
%4 = call i32 @__remill_read_memory_32(%struct.Memory* %3, i32 %addr3)  // Note use of %3, not %memory
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:211-224](), [test_runner_lib/TestRunner.cpp:130-188]()

### Memory Barriers

Remill also provides intrinsics for memory barriers to control memory access ordering:

| Intrinsic | Purpose |
|-----------|---------|
| `__remill_barrier_load_load` | Prevent load-load reordering |
| `__remill_barrier_load_store` | Prevent load-store reordering (Load acquire) |
| `__remill_barrier_store_load` | Prevent store-load reordering |
| `__remill_barrier_store_store` | Prevent store-store reordering (Store release) |
| `__remill_atomic_begin` | Mark beginning of atomic region |
| `__remill_atomic_end` | Mark end of atomic region |

These intrinsics enable modeling of architecture-specific memory consistency semantics.

Sources: [include/remill/Arch/Runtime/Intrinsics.h:140-158](), [lib/BC/IntrinsicTable.cpp:91-101](), [include/remill/BC/IntrinsicTable.h:70-80]()

## Control Flow Intrinsics

In addition to memory access, Remill uses intrinsics to model control flow. These intrinsics allow downstream tools to interpret and potentially modify control flow behavior.

```mermaid
graph TD
    subgraph "Control Flow Intrinsics"
        BasicBlock["__remill_basic_block<br>(Entry Point)"]
        JumpIntr["__remill_jump<br>(Direct Branch)"]
        CallIntr["__remill_function_call<br>(Function Call)"]
        RetIntr["__remill_function_return<br>(Function Return)"]
        MissingIntr["__remill_missing_block<br>(Unlifted Code)"]
        ErrorIntr["__remill_error<br>(Error Condition)"]
        SyncHyper["__remill_sync_hyper_call<br>(Synchronous System Call)"]
        AsyncHyper["__remill_async_hyper_call<br>(Asynchronous Interrupt)"]
        
        BasicBlock --> JumpIntr
        BasicBlock --> CallIntr
        BasicBlock --> RetIntr
        BasicBlock --> MissingIntr
        BasicBlock --> ErrorIntr
        BasicBlock --> SyncHyper
        BasicBlock --> AsyncHyper
    end
```

Control flow intrinsics always take three arguments:
1. A pointer to the `State` structure (register state)
2. The program counter (address)
3. A pointer to the `Memory` structure

Sources: [include/remill/Arch/Runtime/Intrinsics.h:111-127](), [lib/BC/IntrinsicTable.cpp:56-67](), [include/remill/BC/IntrinsicTable.h:38-46](), [docs/LIFE_OF_AN_INSTRUCTION.md:225-232]()

## Optimizations and Undefined Values

Remill provides intrinsics to help with optimization and to represent undefined values:

| Intrinsic | Purpose |
|-----------|---------|
| `__remill_undefined_8/16/32/64` | Return undefined integer of specified width |
| `__remill_undefined_f32/f64/f80` | Return undefined float of specified precision |
| `__remill_flag_computation_*` | Flag computation optimization hints |

These intrinsics allow for better optimization in downstream tools while preserving the semantics of the original code.

Sources: [include/remill/Arch/Runtime/Intrinsics.h:66-80](), [lib/BC/IntrinsicTable.cpp:111-128](), [include/remill/BC/IntrinsicTable.h:82-100]()

## Implementation Considerations

A key aspect of Remill's design is that intrinsics are declared but not defined within Remill itself. This deliberate choice allows downstream tools to provide their own implementations of these intrinsics based on their specific needs.

Typical implementations might include:
- Direct mapping to LLVM load/store operations
- Memory tracing or taint tracking
- Symbolic execution
- Abstract interpretation

The `IntrinsicTable` class helps identify and manipulate these intrinsics in the lifted LLVM module:

```cpp
// Typical intrinsic lookup in downstream tools
auto &memory_read = module->getFunction("__remill_read_memory_32");
// Implement or replace the intrinsic as needed
```

Sources: [lib/BC/IntrinsicTable.cpp:33-52](), [docs/LIFE_OF_AN_INSTRUCTION.md:235-240]()

## Using Memory Intrinsics in Instruction Semantics

Remill doesn't directly use memory intrinsics in instruction semantics implementations. Instead, it provides higher-level operators like `Read` and `Write` that abstract away the details of memory access.

These operators, defined in the `Operators.h` header, call the appropriate memory intrinsics based on the operand types. This abstraction makes it easier to implement instruction semantics without dealing with the low-level details of memory access.

```cpp
// Example of memory access in an instruction semantic function
template <typename D, typename S1, typename S2>
DEF_SEM(MOV, D dst, S1 src1, S2 src2) {
  auto lhs = Read(src1);    // Uses __remill_read_memory_* internally
  auto rhs = Read(src2);    // Uses __remill_read_memory_* internally
  auto res = UAnd(lhs, rhs);
  WriteZExt(dst, res);      // Uses __remill_write_memory_* internally
  return memory;
}
```

Sources: [docs/OPERATORS.md:1-19](), [docs/ADD_AN_INSTRUCTION.md:136-145](), [docs/LIFE_OF_AN_INSTRUCTION.md:100-118]()

## Atomic Operations

Remill also provides intrinsics for atomic memory operations:

| Intrinsic | Purpose |
|-----------|---------|
| `__remill_compare_exchange_memory_*` | Compare-and-swap operation |
| `__remill_fetch_and_add_*` | Atomic fetch-and-add |
| `__remill_fetch_and_sub_*` | Atomic fetch-and-subtract |
| `__remill_fetch_and_and_*` | Atomic fetch-and-AND |
| `__remill_fetch_and_or_*` | Atomic fetch-and-OR |
| `__remill_fetch_and_xor_*` | Atomic fetch-and-XOR |
| `__remill_fetch_and_nand_*` | Atomic fetch-and-NAND |

These intrinsics enable the modeling of architecture-specific atomic operations.

Sources: [include/remill/Arch/Runtime/Intrinsics.h:166-258]()

## Testing Memory Intrinsics

For testing purposes, Remill provides implementations of the memory intrinsics that operate on a memory map. This allows for testing the correctness of instruction semantics without requiring a full-fledged memory model.

```mermaid
graph TD
    subgraph "Memory Testing"
        TestRunner["Test Runner"]
        MemHandler["MemoryHandler<br>(Memory Map Implementation)"]
        ReadIntr["__remill_read_memory_*<br>(Test Implementation)"]
        WriteIntr["__remill_write_memory_*<br>(Test Implementation)"]
        LiftedCode["Lifted Instruction<br>Under Test"]
        NativeInst["Native Instruction<br>Execution"]
        
        TestRunner --> MemHandler
        MemHandler --> ReadIntr
        MemHandler --> WriteIntr
        LiftedCode --> ReadIntr
        LiftedCode --> WriteIntr
        TestRunner --> LiftedCode
        TestRunner --> NativeInst
        TestRunner --> |"Compare Results"| LiftedCode
    end
```

The test implementation maintains a map of memory addresses to values and tracks reads from uninitialized memory.

Sources: [test_runner_lib/TestRunner.cpp:76-188]()

## Summary

Remill's intrinsics and memory access model provides a powerful abstraction that:

1. Maintains explicit control over memory access ordering
2. Distinguishes between program memory and runtime memory
3. Allows downstream tools to implement memory access according to their needs
4. Provides a consistent interface for lifted code

This design makes Remill flexible enough to support a wide range of binary analysis and translation applications while preserving the semantics of the original machine code.

---

# Page: State Structures

# State Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/options.cmake](cmake/options.cmake)
- [include/remill/Arch/AArch32/Runtime/State.h](include/remill/Arch/AArch32/Runtime/State.h)
- [include/remill/Arch/AArch64/Runtime/State.h](include/remill/Arch/AArch64/Runtime/State.h)
- [include/remill/Arch/Runtime/Float.h](include/remill/Arch/Runtime/Float.h)
- [include/remill/Arch/X86/Runtime/State.h](include/remill/Arch/X86/Runtime/State.h)
- [include/remill/BC/ABI.h](include/remill/BC/ABI.h)
- [lib/Arch/AArch32/CMakeLists.txt](lib/Arch/AArch32/CMakeLists.txt)
- [lib/Arch/AArch64/Semantics/BINARY.cpp](lib/Arch/AArch64/Semantics/BINARY.cpp)
- [lib/Arch/AArch64/Semantics/FLAGS.cpp](lib/Arch/AArch64/Semantics/FLAGS.cpp)
- [lib/Arch/Runtime/Intrinsics.cpp](lib/Arch/Runtime/Intrinsics.cpp)
- [lib/Arch/X86/Semantics/FLAGS.cpp](lib/Arch/X86/Semantics/FLAGS.cpp)
- [lib/BC/ABI.cpp](lib/BC/ABI.cpp)
- [tests/AArch64/Run.cpp](tests/AArch64/Run.cpp)

</details>



## Purpose and Scope

State structures define the complete CPU register state layout for each supported architecture. These structures represent the architectural state at instruction boundaries and are passed to lifted instruction semantic functions. Each architecture (X86/AMD64, AArch64, AArch32) has its own state structure that accurately models register layout, flags, floating-point units, and vector extensions.

For information about how state structures are used in intrinsics and memory operations, see [Intrinsics and Memory Access](#6.1). For helper functions that manipulate state, see [Operators and Helpers](#6.3).

## Architecture-Independent Base Class

All architecture-specific state structures inherit from `ArchState`, defined in [include/remill/Arch/Runtime/State.h]():

```cpp
struct ArchState {
  addr_t addr_to_pc;      // Maps address spaces to program counter
  addr_t addr_to_return;  // Return address for function calls
  AsyncHyperCall::Name hyper_call;  // Pending hypercall type
  Memory *hyper_call_vector;        // Hypercall handler pointer
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/Runtime/State.h]()

## X86/AMD64 State Structure Layout

### Register Organization

The X86 state structure (`X86State`) is organized into several major components, totaling 3504 bytes:

**X86State Structure Components**

```mermaid
graph TB
    subgraph "X86State (3504 bytes, 16-byte aligned)"
        ArchState["ArchState<br/>16 bytes"]
        VEC["vec[32]<br/>VectorReg[32]<br/>2048 bytes"]
        ARITH["aflag<br/>ArithFlags<br/>16 bytes"]
        RFLAGS["rflag<br/>Flags<br/>8 bytes"]
        SEG["seg<br/>Segments<br/>24 bytes"]
        ADDR["addr<br/>AddressSpace<br/>96 bytes"]
        GPR["gpr<br/>GPR<br/>272 bytes"]
        ST["st<br/>X87Stack<br/>128 bytes"]
        MMX["mmx<br/>MMX<br/>128 bytes"]
        SW["sw<br/>FPUStatusFlags<br/>24 bytes"]
        XCR0["xcr0<br/>XCR0<br/>8 bytes"]
        FPU["x87<br/>FPU<br/>512 bytes"]
        SEGCACHE["seg_caches<br/>SegmentCaches<br/>96 bytes"]
        KREG["k_reg<br/>K_REG<br/>128 bytes"]
    end
    
    ArchState --> VEC
    VEC --> ARITH
    ARITH --> RFLAGS
    RFLAGS --> SEG
    SEG --> ADDR
    ADDR --> GPR
    GPR --> ST
    ST --> MMX
    MMX --> SW
    SW --> XCR0
    XCR0 --> FPU
    FPU --> SEGCACHE
    SEGCACHE --> KREG
```

**Sources:** [include/remill/Arch/X86/Runtime/State.h:779-804]()

### General Purpose Registers (`GPR`)

The `GPR` structure contains all general-purpose registers with volatile padding to prevent LLVM optimization issues:

```cpp
struct alignas(8) GPR final {
  volatile uint64_t _0;
  Reg rax;
  volatile uint64_t _1;
  Reg rbx;
  // ... continues for all registers
  volatile uint64_t _16;
  Reg rip;  // Program counter
} __attribute__((packed));
```

Each `Reg` is a union allowing access at different granularities:

**Reg Access Modes**

```mermaid
graph LR
    Reg["Reg<br/>8 bytes"]
    Reg --> QWORD["qword<br/>uint64_t<br/>64-bit access"]
    Reg --> DWORD["dword<br/>uint32_t<br/>32-bit access"]
    Reg --> WORD["word<br/>uint16_t<br/>16-bit access"]
    Reg --> BYTE_LOW["byte.low<br/>uint8_t<br/>8-bit low"]
    Reg --> BYTE_HIGH["byte.high<br/>uint8_t<br/>8-bit high"]
```

**Sources:** [include/remill/Arch/X86/Runtime/State.h:641-665](), [include/remill/Arch/X86/Runtime/State.h:706-746]()

### Vector Registers (`VectorReg`)

Vector registers support SSE, AVX, and AVX-512 extensions through a union:

```cpp
union alignas(16) VectorReg final {
  alignas(16) vec128_t xmm;  // SSE: 128 bits
  alignas(16) vec256_t ymm;  // AVX: 256 bits
  alignas(16) vec512_t zmm;  // AVX-512: 512 bits
} __attribute__((packed));
```

The state structure always includes 32 vector registers for consistency across instruction sets.

**Sources:** [include/remill/Arch/X86/Runtime/State.h:667-683]()

### Arithmetic Flags (`ArithFlags`)

Flags are stored in two representations for optimization purposes:

1. **ArithFlags**: Individual boolean flags with volatile padding (16 bytes)
2. **Flags**: Packed RFLAGS register representation (8 bytes)

```cpp
struct alignas(8) ArithFlags final {
  volatile uint8_t _0;
  uint8_t cf;  // Carry flag
  volatile uint8_t _1;
  uint8_t pf;  // Parity flag
  volatile uint8_t _2;
  uint8_t af;  // Auxiliary carry flag
  volatile uint8_t _3;
  uint8_t zf;  // Zero flag
  volatile uint8_t _4;
  uint8_t sf;  // Sign flag
  volatile uint8_t _5;
  uint8_t df;  // Direction flag
  volatile uint8_t _6;
  uint8_t of;  // Overflow flag
  // ... padding
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/X86/Runtime/State.h:425-446]()

### FPU State (`FPU`)

The FPU state is a 512-byte union supporting multiple save formats:

- `fsave`: FSAVE/FRSTOR format
- `fxsave32`: FXSAVE format (32-bit)
- `fxsave64`: FXSAVE64 format (64-bit)

**FPU State Components**

```mermaid
graph TB
    subgraph "FPU Union (512 bytes, 16-byte aligned)"
        FSAVE["fsave<br/>FpuFSAVE<br/>+ padding"]
        FXSAVE32["fxsave32<br/>FpuFXSAVE<br/>+ padding"]
        FXSAVE64["fxsave64<br/>FpuFXSAVE64<br/>+ padding"]
    end
    
    subgraph "FpuFXSAVE64 Components"
        CWD["cwd: FPUControlWord"]
        SWD["swd: FPUStatusWord"]
        FTW["ftw: FPUAbridgedTagWord"]
        FOP["fop: uint16_t"]
        IP["ip: uint64_t"]
        DP["dp: uint64_t"]
        MXCSR["mxcsr: FPUControlStatus"]
        MXCSR_MASK["mxcsr_mask: FPUControlStatus"]
        ST["st[8]: FPUStackElem"]
        XMM["xmm[16]: vec128_t"]
    end
```

**Sources:** [include/remill/Arch/X86/Runtime/State.h:318-350](), [include/remill/Arch/X86/Runtime/State.h:178-203]()

### Segment Registers

Two parallel structures manage segment information:

1. **Segments**: Segment selectors (24 bytes)
2. **SegmentCaches**: Shadow descriptors for each segment (96 bytes)

```cpp
struct alignas(8) Segments final {
  volatile uint16_t _0;
  SegmentSelector ss;
  volatile uint16_t _1;
  SegmentSelector es;
  // ... other segments
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/X86/Runtime/State.h:476-491](), [include/remill/Arch/X86/Runtime/State.h:493-503]()

## AArch64 State Structure Layout

### Overall Organization

The AArch64 state structure is simpler than X86, totaling 1200 bytes:

**AArch64State Structure Components**

```mermaid
graph TB
    subgraph "AArch64State (1200 bytes, 16-byte aligned)"
        ArchState_A["ArchState<br/>16 bytes"]
        SIMD["simd<br/>SIMD<br/>512 bytes"]
        PAD0["_0<br/>uint64_t<br/>8 bytes"]
        GPR_A["gpr<br/>GPR<br/>528 bytes"]
        PAD1["_1<br/>uint64_t<br/>8 bytes"]
        NZCV["nzcv<br/>NZCV<br/>8 bytes"]
        FPCR["fpcr<br/>FPCR<br/>8 bytes"]
        FPSR["fpsr<br/>FPSR<br/>8 bytes"]
        PAD2["_2<br/>uint64_t<br/>8 bytes"]
        SR["sr<br/>SR<br/>56 bytes"]
        PAD3["_3<br/>uint64_t<br/>8 bytes"]
        SLEIGH["sleigh_flags<br/>SleighFlagState<br/>24 bytes"]
        PADDING["padding<br/>8 bytes"]
    end
    
    ArchState_A --> SIMD
    SIMD --> PAD0
    PAD0 --> GPR_A
    GPR_A --> PAD1
    PAD1 --> NZCV
    NZCV --> FPCR
    FPCR --> FPSR
    FPSR --> PAD2
    PAD2 --> SR
    SR --> PAD3
    PAD3 --> SLEIGH
    SLEIGH --> PADDING
```

**Sources:** [include/remill/Arch/AArch64/Runtime/State.h:314-342]()

### General Purpose Registers

AArch64 has 31 general-purpose 64-bit registers, plus stack pointer and program counter:

```cpp
struct alignas(8) GPR final {
  volatile uint64_t _0;
  Reg x0;
  volatile uint64_t _1;
  Reg x1;
  // ... x2 through x29
  volatile uint64_t _30;
  Reg x30;  // Link register
  volatile uint64_t _31;
  Reg sp;   // Stack pointer
  volatile uint64_t _32;
  Reg pc;   // Program counter
} __attribute__((packed));
```

Each `Reg` is a union supporting 32-bit and 64-bit access:

```cpp
struct Reg final {
  union {
    alignas(4) uint32_t dword;  // W register (32-bit)
    alignas(8) uint64_t qword;  // X register (64-bit)
  } __attribute__((packed));
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/AArch64/Runtime/State.h:25-37](), [include/remill/Arch/AArch64/Runtime/State.h:39-111]()

### SIMD Registers

AArch64 provides 32 128-bit SIMD/FP registers:

```cpp
struct alignas(16) SIMD {
  vec128_t v[kNumVecRegisters];  // kNumVecRegisters = 32
};
```

**Sources:** [include/remill/Arch/AArch64/Runtime/State.h:281-287]()

### Condition Flags

Condition codes are stored in multiple locations for efficiency:

1. **NZCV register**: Packed representation (bits 28-31)
2. **SR fields**: Individual byte flags (n, z, c, v)

**NZCV Flag Layout**

```mermaid
graph LR
    subgraph "NZCV (8 bytes)"
        BITS["Bits 63-32: unused<br/>Bit 31: n (Negative)<br/>Bit 30: z (Zero)<br/>Bit 29: c (Carry)<br/>Bit 28: v (Overflow)<br/>Bits 27-0: unused"]
    end
    
    subgraph "SR Fields (individual bytes)"
        N["sr.n: uint8_t"]
        Z["sr.z: uint8_t"]
        C["sr.c: uint8_t"]
        V["sr.v: uint8_t"]
    end
    
    BITS --> N
    BITS --> Z
    BITS --> C
    BITS --> V
```

**Sources:** [include/remill/Arch/AArch64/Runtime/State.h:156-168](), [include/remill/Arch/AArch64/Runtime/State.h:247-279]()

### Floating-Point Control and Status

Two registers control FP behavior:

- **FPCR**: Floating-point control register (rounding mode, flush-to-zero, etc.)
- **FPSR**: Floating-point status register (exception flags, cumulative)

The `SR` structure duplicates FPSR exception flags as individual bytes for efficient access:

```cpp
struct alignas(8) SR final {
  // ... thread pointers
  uint8_t n, z, c, v;  // Condition flags
  uint8_t ixc;  // Inexact (cumulative)
  uint8_t ofc;  // Overflow (cumulative)
  uint8_t ufc;  // Underflow (cumulative)
  uint8_t idc;  // Input denormal (cumulative)
  uint8_t ioc;  // Invalid operation (cumulative)
  uint8_t dzc;  // Divide by zero (cumulative)
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/AArch64/Runtime/State.h:205-218](), [include/remill/Arch/AArch64/Runtime/State.h:224-244](), [include/remill/Arch/AArch64/Runtime/State.h:247-279]()

## AArch32 State Structure Layout

### Register Organization

AArch32 uses 32-bit registers with NEON extensions:

**AArch32State Components**

```mermaid
graph TB
    subgraph "AArch32State (16-byte aligned)"
        ArchState_32["ArchState<br/>16 bytes"]
        GPR_32["gpr<br/>GPR<br/>r0-r15"]
        NEON["neon<br/>NeonBank<br/>16 Q registers"]
        FPSCR_32["fpscr<br/>FPSCR<br/>16 bytes"]
        SR_32["sr<br/>SR<br/>status flags"]
    end
    
    ArchState_32 --> GPR_32
    GPR_32 --> NEON
    NEON --> FPSCR_32
    FPSCR_32 --> SR_32
```

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:162-174]()

### General Purpose Registers

AArch32 has 16 32-bit registers:

```cpp
struct alignas(8) GPR final {
  volatile uint32_t _0;
  Reg r0;
  // ... r1 through r12
  volatile uint32_t _13;
  Reg r13;  // Stack pointer
  volatile uint32_t _14;
  Reg r14;  // Link register
  volatile uint32_t _15;
  Reg r15;  // Program counter
} __attribute__((packed));

struct Reg final {
  alignas(4) uint32_t dword;
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:26-28](), [include/remill/Arch/AArch32/Runtime/State.h:54-97]()

### NEON Registers

NEON provides 16 128-bit Q registers, accessible as double-word (D) or word elements:

```cpp
struct NeonReg final {
  union {
    uint128_t qword;
    struct {
      uint64_t low_dword;
      uint64_t high_dword;
    } dwords;
    struct {
      uint32_t ll_word;
      uint32_t lh_word;
      uint32_t hl_word;
      uint32_t hh_word;
    } words;
  };
} __attribute__((packed));

struct alignas(16) NeonBank {
  NeonReg q0;
  NeonReg q1;
  // ... q2 through q15
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:31-48](), [include/remill/Arch/AArch32/Runtime/State.h:139-159]()

### System Registers

The `SR` structure contains condition flags and FP exception flags:

```cpp
struct alignas(8) SR final {
  uint8_t n;   // Negative
  uint8_t z;   // Zero
  uint8_t c;   // Carry
  uint8_t v;   // Overflow
  uint8_t ixc; // Inexact cumulative
  uint8_t ofc; // Overflow cumulative
  uint8_t ufc; // Underflow cumulative
  uint8_t idc; // Input denormal cumulative
  uint8_t ioc; // Invalid operation cumulative
  uint8_t q;   // Sticky overflow bit
  uint8_t t;   // Thumb state bit
} __attribute__((packed));
```

**Sources:** [include/remill/Arch/AArch32/Runtime/State.h:100-128]()

## Design Principles and Implementation Rules

### Rule 1: Architecture-Independent Types

State structures **must never** use types with architecture-dependent sizes:

| ❌ Prohibited | ✅ Required |
|--------------|------------|
| `long`, `long double` | `int32_t`, `int64_t` |
| Pointers (`void *`) | `addr_t` (typedef) |
| `size_t`, `ptrdiff_t` | Explicit-width integers |

This ensures bitcode compiled for one architecture can have its data layout changed to another architecture without breaking struct layouts.

**Sources:** [include/remill/Arch/X86/Runtime/State.h:19-32]()

### Rule 2: Explicit Padding

Never rely on implicit padding. All padding must be explicit:

```cpp
// ❌ BAD: Compiler-dependent padding
struct Bad {
  uint8_t a;
  uint64_t b;  // Implicit 7 bytes of padding
};

// ✅ GOOD: Explicit padding
struct Good {
  uint8_t a;
  uint8_t _padding[7];
  uint64_t b;
};
```

**Sources:** [include/remill/Arch/X86/Runtime/State.h:19-32]()

### Rule 3: Volatile Padding for Optimization Prevention

Volatile padding between fields prevents LLVM from coalescing loads/stores:

```cpp
struct GPR {
  volatile uint64_t _0;  // Prevents coalescing
  Reg rax;               // Can be accessed independently
  volatile uint64_t _1;  // Prevents coalescing
  Reg rbx;               // Can be accessed independently
};
```

Without volatile padding, LLVM might cast the entire `GPR` structure to `i64` for accessing a single register, creating false dependencies.

**Sources:** [include/remill/Arch/X86/Runtime/State.h:708-709](), [include/remill/Arch/AArch64/Runtime/State.h:41-42]()

### Rule 4: Packed Attributes

All structures use `__attribute__((packed))` to disable compiler-inserted padding:

```cpp
struct Example {
  uint8_t a;
  uint64_t b;
} __attribute__((packed));
```

Combined with explicit padding fields, this guarantees consistent layout across compilers.

**Sources:** [include/remill/Arch/X86/Runtime/State.h:88-89]()

### Rule 5: Alignment Directives

Top-level structures use `alignas` to specify natural alignment:

```cpp
struct alignas(16) X86State : public ArchState {
  // 16-byte aligned for vector operations
};

struct alignas(8) GPR final {
  // 8-byte aligned for efficient access
};
```

**Sources:** [include/remill/Arch/X86/Runtime/State.h:779](), [include/remill/Arch/AArch64/Runtime/State.h:314]()

### Rule 6: Static Assertions

Every structure includes `static_assert` to verify size and field offsets:

```cpp
static_assert(sizeof(X86State) == 3504, 
              "Invalid packing of `struct State`");

static_assert(0 == __builtin_offsetof(Reg, dword),
              "Invalid packing of `Reg::dword`");
```

This catches layout errors at compile time, especially important when Clang's data layout transformations might lie about structure sizes.

**Sources:** [include/remill/Arch/X86/Runtime/State.h:803-804](), [include/remill/Arch/AArch64/Runtime/State.h:339-340]()

## Usage in Lifted Code

### State Pointer Parameter

All lifted instruction semantic functions receive a `State&` parameter:

```cpp
// Semantic function signature
Memory *SEMANTIC_FUNC(State &state, addr_t pc, Memory *memory);
```

The state pointer is passed as the first argument (`kStatePointerArgNum = 0`) to every `__remill_basic_block` function.

**Sources:** [include/remill/BC/ABI.h:26-32](), [lib/BC/ABI.cpp:22-23]()

### State Access in Semantics

Instruction semantics access state through type-safe wrappers (see [Operators and Helpers](#6.3)):

```cpp
// Example from AArch64 ADD instruction
template <typename D, typename S1, typename S2>
DEF_SEM(ADD, D dst, S1 src1, S2 src2) {
  WriteZExt(dst, UAdd(Read(src1), Read(src2)));
  return memory;
}
```

Operand types (e.g., `R32`, `R64`) map to specific register fields in the state structure.

**Sources:** [lib/Arch/AArch64/Semantics/BINARY.cpp:19-29]()

### Flag Updates

Flag computation functions receive state references to update flags:

```cpp
ALWAYS_INLINE static void SetFPSRStatusFlags(State &state, int mask) {
  state.sr.ioc |= static_cast<uint8_t>(0 != (mask & kFPUExceptionInvalid));
  state.sr.dzc |= static_cast<uint8_t>(0 != (mask & kFPUExceptionDivByZero));
  // ... other flags
}
```

**Sources:** [lib/Arch/AArch64/Semantics/FLAGS.cpp:161-168](), [lib/Arch/X86/Semantics/FLAGS.cpp:208-216]()

### Test Harness State Comparison

The test framework compares native and lifted state after instruction execution:

```cpp
// Declare state storage
std::aligned_storage<sizeof(State), alignof(State)>::type gLiftedState;
std::aligned_storage<sizeof(State), alignof(State)>::type gNativeState;

// Compare after execution
if (gLiftedState != gNativeState) {
  DIFF(X0, gpr.x0.qword);
  DIFF(X1, gpr.x1.qword);
  // ... check each field
}
```

The test harness uses `aligned_storage` to ensure proper alignment for both native execution and lifted code state structures.

**Sources:** [tests/AArch64/Run.cpp:94-97](), [tests/AArch64/Run.cpp:782-848]()

## State Structure Memory Layout Diagram

**Complete State Structure Hierarchy**

```mermaid
graph TB
    subgraph "Abstract Base"
        ArchState_Base["ArchState<br/>addr_to_pc<br/>addr_to_return<br/>hyper_call<br/>hyper_call_vector"]
    end
    
    subgraph "X86State (3504 bytes)"
        X86["vec[32]: VectorReg<br/>aflag: ArithFlags<br/>rflag: Flags<br/>seg: Segments<br/>addr: AddressSpace<br/>gpr: GPR<br/>st: X87Stack<br/>mmx: MMX<br/>sw: FPUStatusFlags<br/>xcr0: XCR0<br/>x87: FPU<br/>seg_caches: SegmentCaches<br/>k_reg: K_REG"]
    end
    
    subgraph "AArch64State (1200 bytes)"
        AARCH64["simd: SIMD<br/>gpr: GPR<br/>nzcv: NZCV<br/>fpcr: FPCR<br/>fpsr: FPSR<br/>sr: SR<br/>sleigh_flags: SleighFlagState"]
    end
    
    subgraph "AArch32State"
        AARCH32["gpr: GPR<br/>neon: NeonBank<br/>fpscr: FPSCR<br/>sr: SR"]
    end
    
    ArchState_Base -->|"inherits"| X86
    ArchState_Base -->|"inherits"| AARCH64
    ArchState_Base -->|"inherits"| AARCH32
```

**Sources:** [include/remill/Arch/Runtime/State.h](), [include/remill/Arch/X86/Runtime/State.h:779-806](), [include/remill/Arch/AArch64/Runtime/State.h:314-342](), [include/remill/Arch/AArch32/Runtime/State.h:162-174]()

---

# Page: Operators and Helpers

# Operators and Helpers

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



Remill provides a comprehensive set of operator functions and helper macros in [include/remill/Arch/Runtime/Operators.h]() that simplify writing instruction semantics. These operators wrap Remill's intrinsics (defined in [include/remill/Arch/Runtime/Intrinsics.h]()) and provide type-safe, templated interfaces for reading from and writing to operands, performing arithmetic operations, and accessing memory.

## Overview

When implementing instruction semantics using the `DEF_SEM` macro, developers use operators instead of directly calling intrinsics or manipulating LLVM IR. Operators provide several benefits:

1. **Type Safety**: Templated functions ensure operand types match at compile time
2. **Abstraction**: Hide the complexity of memory pointer threading and state structure access
3. **Consistency**: Uniform interface across different operand types (registers, memory, immediates)
4. **Readability**: Clear, intent-revealing names like `Read()`, `WriteZExt()`, `UAdd()`

The operator system forms a hierarchy: semantic functions use operators, operators use intrinsics, and intrinsics define the interface between lifted code and the execution environment.

```mermaid
graph TB
    subgraph "Semantic Function Layer"
        SEM["DEF_SEM(MOV, dst, src)<br>Instruction Semantics"]
    end
    
    subgraph "Operator Layer"
        READ["Read(src)<br>WriteZExt(dst, val)"]
        ARITH["UAdd, SMul, FDiv<br>Arithmetic Operators"]
        VEC["FReadV32, UWriteV64<br>Vector Operators"]
    end
    
    subgraph "Intrinsic Layer"
        MEM_READ["__remill_read_memory_8/16/32/64<br>__remill_read_memory_f32/f64"]
        MEM_WRITE["__remill_write_memory_8/16/32/64<br>__remill_write_memory_f32/f64"]
        HYPER["__remill_sync_hyper_call<br>__remill_async_hyper_call"]
    end
    
    subgraph "LLVM IR & Runtime"
        IR["LLVM IR Instructions<br>State Structure Access<br>Memory Pointer Threading"]
    end
    
    SEM --> READ
    SEM --> ARITH
    SEM --> VEC
    
    READ --> MEM_READ
    ARITH --> MEM_READ
    VEC --> MEM_READ
    VEC --> MEM_WRITE
    
    MEM_READ --> IR
    MEM_WRITE --> IR
    HYPER --> IR
```

Sources: [include/remill/Arch/Runtime/Operators.h:1-2030](), [docs/LIFE_OF_AN_INSTRUCTION.md:72-86](), [docs/OPERATORS.md:1-151]()

## Operator Architecture

### Operator-Intrinsic Relationship

Operators in [include/remill/Arch/Runtime/Operators.h]() are implemented as inline functions and preprocessor macros that wrap intrinsic calls. The relationship follows a consistent pattern:

```mermaid
graph LR
    subgraph "Semantic Code"
        USE["auto val = Read(src)<br>WriteZExt(dst, val)"]
    end
    
    subgraph "Operators (Types.h wrappers)"
        READ_OP["_Read(Memory*, Operand)<br>template overloads for:<br>Rn, RnW, Mn, MnW, In"]
        WRITE_OP["_Write(Memory*, Operand, Value)<br>template overloads for:<br>RnW, MnW"]
    end
    
    subgraph "Intrinsics (Intrinsics.h)"
        READ_INT["__remill_read_memory_8<br>__remill_read_memory_16<br>__remill_read_memory_32<br>__remill_read_memory_64"]
        WRITE_INT["__remill_write_memory_8<br>__remill_write_memory_16<br>__remill_write_memory_32<br>__remill_write_memory_64"]
    end
    
    subgraph "State & Memory"
        STATE["State structure fields<br>gpr.rax.dword, etc."]
        MEM_PTR["Memory* threading<br>enforces ordering"]
    end
    
    USE --> READ_OP
    USE --> WRITE_OP
    READ_OP --> READ_INT
    READ_OP --> STATE
    WRITE_OP --> WRITE_INT
    WRITE_OP --> STATE
    READ_INT --> MEM_PTR
    WRITE_INT --> MEM_PTR
```

The key insight is that operators handle three distinct operand sources:
- **Immediates (`In<T>`)**: Direct values, no memory access needed
- **Registers (`Rn<T>`, `RnW<T>`)**: Access via State structure fields
- **Memory (`Mn<T>`, `MnW<T>`)**: Route through `__remill_read_memory_*` / `__remill_write_memory_*` intrinsics

Sources: [include/remill/Arch/Runtime/Operators.h:84-234](), [docs/OPERATORS.md:1-151]()

### Memory Pointer Threading

All memory intrinsics follow a threading pattern where the `Memory*` pointer is passed through each operation and potentially modified by writes. This enforces a total order on writes and partial order between reads and writes:

```mermaid
sequenceDiagram
    participant Sem as "Semantic Function"
    participant Op as "Operator"
    participant Int as "Intrinsic"
    participant Mem as "Memory State"
    
    Sem->>Op: Read(mem_operand)
    Op->>Int: __remill_read_memory_N(memory, addr)
    Int->>Mem: Access memory at addr
    Mem-->>Int: Return value
    Int-->>Op: Return value
    Op-->>Sem: Return value
    
    Sem->>Op: Write(mem_operand, value)
    Op->>Int: __remill_write_memory_N(memory, addr, value)
    Int->>Mem: Store value at addr
    Mem-->>Int: Return new Memory*
    Int-->>Op: Return new Memory*
    Op-->>Sem: Return new Memory*
    
    Note over Sem,Mem: Memory pointer threading ensures ordering
```

Each write intrinsic returns a potentially new `Memory*` pointer, which must be captured and used for subsequent operations. This pattern is automatically handled by the operator layer.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:212-223](), [include/remill/Arch/Runtime/Operators.h:149-233]()

## Reading and Writing Operands

### Basic Read and Write Operators

The fundamental operators for accessing operands are `Read()` and `Write()`, along with their variants. These are implemented as overloaded template functions in [include/remill/Arch/Runtime/Operators.h:84-234]():

**Read Operators:**

| Operator | Purpose | Example Usage |
|----------|---------|---------------|
| `_Read(memory, op)` | Read from any operand type | `auto val = Read(src);` |
| Direct value reads | Immediates and registers | `_Read(Memory*, uint32_t val)` returns `val` |
| Memory reads | Route through intrinsics | `_Read(Memory*&, Mn<uint32_t>)` calls `__remill_read_memory_32` |

**Write Operators:**

| Operator | Purpose | Example Usage |
|----------|---------|---------------|
| `Write(dst, val)` | Basic write | `Write(dst, result);` |
| `WriteZExt(dst, val)` | Zero-extend if narrower | `WriteZExt(dst, Read(src));` |
| `WriteSExt(dst, val)` | Sign-extend to double width | `WriteSExt(dst, signed_val);` |
| `WriteTrunc(dst, val)` | Truncate to half width | `WriteTrunc(dst, wide_val);` |

The macro implementations ([include/remill/Arch/Runtime/Operators.h:161-173]()) generate size-specific variants:

```
MAKE_MREAD(8, 8, uint, 8)    → _Read for uint8_t memory operands
MAKE_MREAD(16, 16, uint, 16)  → _Read for uint16_t memory operands
MAKE_MREAD(32, 32, uint, 32)  → _Read for uint32_t memory operands
MAKE_MREAD(64, 64, uint, 64)  → _Read for uint64_t memory operands
```

### Example: MOV Instruction Implementation

The `MOV` instruction in [lib/Arch/X86/Semantics/DATAXFER.cpp:21-25]() demonstrates basic usage:

```cpp
template <typename D, typename S>
DEF_SEM(MOV, D dst, const S src) {
  WriteZExt(dst, Read(src));
  return memory;
}
```

This single templated function works for all MOV variants because:
1. `Read(src)` handles immediate, register, or memory sources
2. `WriteZExt(dst, ...)` handles register or memory destinations with zero-extension
3. Template instantiation creates type-specific versions at compile time

Sources: [include/remill/Arch/Runtime/Operators.h:84-234](), [lib/Arch/X86/Semantics/DATAXFER.cpp:21-25](), [docs/OPERATORS.md:20-42]()

## Arithmetic and Bitwise Operators

Arithmetic operators provide type-safe wrappers around LLVM operations, following LLVM naming conventions with prefixes indicating the type of operation:

### Arithmetic Operator Categories

**Integer Arithmetic:**

| Prefix | Type | Operators | Example |
|--------|------|-----------|---------|
| `U` | Unsigned | `UAdd`, `USub`, `UMul`, `UDiv`, `URem` | `UAdd(lhs, rhs)` |
| `S` | Signed | `SAdd`, `SSub`, `SMul`, `SDiv`, `SRem` | `SMul(a, b)` |
| `F` | Floating | `FAdd`, `FSub`, `FMul`, `FDiv` | `FAdd(x, y)` |

**Bitwise Operations:**

| Operator | Purpose | LLVM Equivalent |
|----------|---------|-----------------|
| `UAnd(a, b)` | Bitwise AND | `and` |
| `UOr(a, b)` | Bitwise OR | `or` |
| `UXor(a, b)` | Bitwise XOR | `xor` |
| `UNot(a)` | Bitwise NOT | `not` |
| `UShl(val, shift)` | Left shift | `shl` |
| `UShr(val, shift)` | Logical right shift | `lshr` |
| `SShr(val, shift)` | Arithmetic right shift | `ashr` |

**Type Conversions:**

| Operator | Purpose |
|----------|---------|
| `ZExt(val)` / `ZExtTo<T>(val)` | Zero extend |
| `SExt(val)` / `SExtTo<T>(val)` | Sign extend |
| `Trunc(val)` / `TruncTo<T>(val)` | Truncate |

### Example: AND Instruction

From [docs/ADD_AN_INSTRUCTION.md:46-56](), the `AND` instruction shows operator usage:

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(AND, D dst, S1 src1, S2 src2) {
  auto lhs = Read(src1);
  auto rhs = Read(src2);
  auto res = UAnd(lhs, rhs);  // Bitwise AND operator
  WriteZExt(dst, res);
  return memory;
}
```

The `UAnd` operator compiles to an LLVM `and` instruction, maintaining type safety and readability.

Sources: [include/remill/Arch/Runtime/Operators.h:1057-1302](), [docs/ADD_AN_INSTRUCTION.md:46-79](), [docs/OPERATORS.md:100-118]()

## Vector Operators

Vector operations work with SIMD registers and follow a naming pattern that includes the element type and size. Vector operators are defined in [include/remill/Arch/Runtime/Operators.h:235-472]().

### Vector Operator Naming Convention

Vector operators follow the pattern: `{Type}{Operation}V{ElementSize}`

| Pattern | Example | Purpose |
|---------|---------|---------|
| `UReadV32` | Read unsigned 32-bit elements | `auto vec = UReadV32(src);` |
| `FWriteV64` | Write float64 elements | `FWriteV64(dst, result);` |
| `SExtractV32` | Extract signed 32-bit element | `auto elem = SExtractV32(vec, 0);` |
| `FInsertV64` | Insert float64 element | `vec = FInsertV64(vec, 1, val);` |
| `UClearV32` | Zero out vector | `auto vec = UClearV32(UReadV32(dst));` |

### Vector Operation Categories

**Reading and Writing Vectors:**

| Operator Type | Register | Memory |
|---------------|----------|--------|
| Read unsigned | `UReadV{8,16,32,64}` | Also works with `MVn<T>` |
| Read signed | `SReadV{8,16,32,64}` | Also works with `MVn<T>` |
| Read float | `FReadV{32,64}` | Also works with `MVn<T>` |
| Write | `UWriteV`, `SWriteV`, `FWriteV` | Works with `VnW<T>` and `MVnW<T>` |

**Element Access:**

| Operation | Operator Pattern | Notes |
|-----------|------------------|-------|
| Extract | `{U,S,F}ExtractV{size}(vec, index)` | Read single element |
| Insert | `{U,S,F}InsertV{size}(vec, index, val)` | Write single element |
| Clear | `{U,S,F}ClearV{size}(vec)` | Zero all elements |

### Example: PAND Vector Instruction

From [docs/ADD_AN_INSTRUCTION.md:112-118](), a vectorized AND operation:

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(PAND, D dst, S1 src1, S2 src2) {
  UWriteV32(dst, UAndV32(UReadV32(src1), UReadV32(src2)));
}
```

This performs element-wise AND on vectors of unsigned 32-bit integers. The `UAndV32` operator ([include/remill/Arch/Runtime/Operators.h:1344-1402]()) generates LLVM IR that operates on all vector elements in parallel.

### Complex Vector Example: CVTDQ2PD

From [lib/Arch/X86/Semantics/CONVERT.cpp:101-111](), converting integer to double precision:

```cpp
template <typename D, typename S1, size_t num_to_convert>
DEF_SEM(CVTDQ2PD, D dst, S1 src) {
  auto src_vec = SReadV32(src);  // Read signed 32-bit vector
  auto dst_vec = FClearV64(FReadV64(dst));  // Clear float64 vector
  _Pragma("unroll") 
  for (size_t i = 0; i < num_to_convert; ++i) {
    auto entry = Float64(SExtractV32(src_vec, i));  // Convert element
    dst_vec = FInsertV64(dst_vec, i, entry);  // Insert into result
  }
  FWriteV64(dst, dst_vec);
  return memory;
}
```

This demonstrates:
1. Reading vectors with type-specific operators
2. Extracting individual elements
3. Type conversion between integer and float
4. Building result vectors element-by-element

Sources: [include/remill/Arch/Runtime/Operators.h:235-472](), [docs/ADD_AN_INSTRUCTION.md:112-127](), [lib/Arch/X86/Semantics/CONVERT.cpp:100-124]()

## Hypercalls and System Interaction

While operators handle normal operand access and arithmetic, hypercalls provide access to system-level operations that cannot be directly modeled in LLVM IR. Hypercalls are invoked through the `__remill_sync_hyper_call` and `__remill_async_hyper_call` intrinsics.

### Hypercall Integration with Operators

```mermaid
graph TB
    subgraph "Instruction Semantic"
        SEM["DEF_SEM(SYSCALL, ...)<br>Instruction implementation"]
    end
    
    subgraph "Operator Usage"
        OPS["Read operands<br>Perform computations<br>Write results"]
    end
    
    subgraph "Hypercall Invocation"
        SYNC["__remill_sync_hyper_call<br>(state, memory, call_type)"]
        ASYNC["__remill_async_hyper_call<br>(state, addr, memory)"]
    end
    
    subgraph "Hypercall Types"
        SYNC_TYPES["SyncHyperCall::Name<br>kX86CPUID<br>kX86SysCall<br>kX86SetSegmentES"]
        ASYNC_TYPES["AsyncHyperCall::Name<br>kX86IntN<br>kX86SysCall"]
    end
    
    subgraph "Runtime Implementation"
        IMPL["Architecture-specific<br>implementations in<br>lib/Arch/Runtime/HyperCall.cpp"]
    end
    
    SEM --> OPS
    OPS --> SYNC
    OPS --> ASYNC
    SYNC --> SYNC_TYPES
    ASYNC --> ASYNC_TYPES
    SYNC_TYPES --> IMPL
    ASYNC_TYPES --> IMPL
```

### Common Hypercall Patterns

**System Calls:**

Operators handle normal operands, hypercalls handle the system interaction:

```cpp
DEF_SEM(DoSYSCALL, ...) {
  // Normal operator usage for setting up state
  Write(REG_XIP, Read(REG_PC));
  
  // Hypercall for actual system interaction
  memory = __remill_sync_hyper_call(state, memory, SyncHyperCall::kX86SysCall);
  HYPER_CALL = AsyncHyperCall::kX86SysCall;
  
  return memory;
}
```

**Segment Register Updates:**

From [lib/Arch/X86/Semantics/DATAXFER.cpp:672-676](), combining operators with hypercalls:

```cpp
template <typename T>
DEF_SEM(MOV_ES, R16W dst, T src) {
  Write(dst, Read(src));  // Operator writes the value
  return __remill_sync_hyper_call(state, memory,
                                  SyncHyperCall::kX86SetSegmentES);
}
```

The operator handles the write, the hypercall notifies the system of the segment change.

Sources: [include/remill/Arch/Runtime/Intrinsics.h:126-138](), [lib/Arch/X86/Semantics/DATAXFER.cpp:669-704](), [docs/INTRINSICS.md:1-10]()

## Hypercall Operation Flow

```mermaid
flowchart TD
    subgraph "Instruction Lifting"
        IL["Machine Instruction<br>Requiring System Interaction"]
        LF["Lifted Function<br>with Hypercall"]
    end

    subgraph "Runtime Execution"
        HC["Hypercall Intrinsic<br>__remill_sync_hyper_call<br>__remill_async_hyper_call"]
        HCD["Hypercall Dispatch<br>Based on enum value"]
    end

    subgraph "Architecture Implementation"
        X86["X86/AMD64<br>Implementation"]
        ARM["ARM/AArch64<br>Implementation"]
        SPARC["SPARC<br>Implementation"]
        PPC["PowerPC<br>Implementation"]
    end

    subgraph "Host System Interaction"
        ASM["Inline Assembly<br>Host Instructions"]
        OS["Operating System<br>Features"]
    end

    IL -->|"Lifts to"| LF
    LF -->|"Calls"| HC
    HC -->|"Dispatches"| HCD
    HCD -->|"X86/AMD64 Hypercall"| X86
    HCD -->|"ARM Hypercall"| ARM
    HCD -->|"SPARC Hypercall"| SPARC
    HCD -->|"PowerPC Hypercall"| PPC
    X86 -->|"Executes"| ASM
    ARM -->|"Executes"| ASM
    SPARC -->|"Executes"| ASM
    PPC -->|"Executes"| ASM
    ASM -->|"Interacts with"| OS
```

Sources: [lib/Arch/Runtime/HyperCall.cpp:48-399](), [include/remill/Arch/Runtime/HyperCall.h:21-154]()

## Conclusion

Hypercalls are a crucial component of Remill's architecture, enabling interactions between lifted code and the host system. They provide a controlled interface for system calls, privileged operations, and architecture-specific features that cannot be directly represented in LLVM IR. By using a unified hypercall mechanism, Remill maintains a consistent approach across different architectures while supporting their unique requirements.

For more information about the overall runtime support system, see [Runtime Support System](#6).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/remillConfig.cmake.in](cmake/remillConfig.cmake.in)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



Remill's build system is based on CMake and manages the compilation of architecture-specific semantics into LLVM bitcode, dependency resolution through vcpkg, and the creation of the main `remill` library. The system supports cross-platform builds on Linux, macOS, and experimentally on Windows.

This page provides an overview of the build system architecture. For detailed information on specific components, see:
- [CMake Configuration](#7.1) - Details on `CMakeLists.txt` structure and build targets
- [Dependency Management](#7.2) - How vcpkg and cxx-common packages are integrated
- [Bitcode Compilation](#7.3) - The `BCCompiler.cmake` system for compiling semantics
- [Docker and CI/CD](#7.4) - Containerized builds and continuous integration

## Overview

The build system orchestrates several key processes:

1. **Dependency Resolution**: Downloads pre-built libraries (LLVM, XED, gflags, glog, Sleigh) via vcpkg
2. **CMake Configuration**: Sets up compiler flags, finds packages, and defines build targets
3. **Bitcode Compilation**: Compiles instruction semantics (`.cpp` files) into LLVM bitcode (`.bc` files)
4. **Library Building**: Creates the `remill` library and associated tools
5. **Testing**: Builds and runs test executables that validate lifted semantics
6. **Installation**: Installs headers, libraries, semantics bitcode, and tools

### Build System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        BuildSh["scripts/build.sh"]
        PresetSh["scripts/build-preset.sh"]
        DockerFile["Dockerfile"]
        DirectCMake["cmake command"]
    end

    subgraph "Dependency Management"
        CxxCommon["cxx-common GitHub Releases"]
        VcpkgToolchain["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        LibraryVersion["LIBRARY_VERSION<br/>(OS + LLVM + Arch)"]
    end

    subgraph "CMake Configuration (CMakeLists.txt)"
        Settings["cmake/settings.cmake<br/>cmake/options.cmake"]
        FindPackages["find_package(LLVM)<br/>find_package(XED)<br/>find_package(glog, gflags)<br/>find_package(sleigh)"]
        RemillSettings["remill_settings<br/>INTERFACE target"]
    end

    subgraph "Build Targets"
        RemillArch["remill_arch<br/>(lib/Arch)"]
        RemillBC["remill_bc<br/>(lib/BC)"]
        RemillOS["remill_os<br/>(lib/OS)"]
        RemillVersion["remill_version<br/>(lib/Version)"]
        RemillTarget["remill<br/>INTERFACE target"]
        Semantics["Architecture Semantics<br/>(.bc files)"]
    end

    subgraph "Build Outputs"
        BCFiles["REMILL_BUILD_SEMANTICS_DIR_*<br/>*.bc files"]
        Headers["include/remill/"]
        RemillLib["remill library"]
        RemillLift["remill-lift tool"]
        Tests["lift-*-tests<br/>run-*-tests"]
    end

    BuildSh --> LibraryVersion
    PresetSh --> VcpkgToolchain
    DockerFile --> BuildSh
    DirectCMake --> VcpkgToolchain
    
    LibraryVersion --> CxxCommon
    CxxCommon --> VcpkgToolchain
    
    VcpkgToolchain --> Settings
    Settings --> FindPackages
    FindPackages --> RemillSettings
    
    RemillSettings --> RemillArch
    RemillSettings --> RemillBC
    RemillSettings --> RemillOS
    RemillSettings --> RemillVersion
    
    RemillArch --> Semantics
    RemillBC --> RemillTarget
    RemillOS --> RemillTarget
    RemillVersion --> RemillTarget
    RemillArch --> RemillTarget
    
    Semantics --> BCFiles
    RemillTarget --> RemillLib
    RemillTarget --> RemillLift
    RemillTarget --> Tests
    RemillLib --> Headers
```

The central file is `CMakeLists.txt`, which:
- Includes configuration from `cmake/settings.cmake` and `cmake/options.cmake`
- Uses `cmake/BCCompiler.cmake` to compile semantics to bitcode
- Creates the `remill_settings` INTERFACE target with common compile flags
- Builds architecture-specific subdirectories (`lib/Arch/X86`, `lib/Arch/AArch64`, etc.)
- Creates the final `remill` INTERFACE target that links all components

Sources: [CMakeLists.txt:15-26](), [CMakeLists.txt:139-213](), [CMakeLists.txt:252-272]()

## Build Entry Points

Remill provides multiple ways to initiate a build, each suited to different use cases.

### scripts/build.sh

The `scripts/build.sh` script is the primary user-friendly entry point. It automates platform detection, dependency downloading, and CMake invocation.

**Key Functions:**

| Function | Purpose | Lines |
|----------|---------|-------|
| `GetOSVersion()` | Detects OS (Ubuntu, macOS, etc.) and sets `OS_VERSION` | [scripts/build.sh:120-150]() |
| `GetArchVersion()` | Detects architecture (amd64, arm64) and sets `ARCH_VERSION` | [scripts/build.sh:62-86]() |
| `DownloadLibraries()` | Computes `LIBRARY_VERSION` and downloads cxx-common package | [scripts/build.sh:154-221]() |
| `Configure()` | Runs `cmake` with appropriate toolchain file | [scripts/build.sh:224-240]() |
| `Build()` | Runs `cmake --build` | [scripts/build.sh:243-257]() |
| `Package()` | Creates installable packages using `cpack` | [scripts/build.sh:273-301]() |

**Command-Line Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--prefix` | `CMAKE_INSTALL_PREFIX` | `/usr/local` |
| `--llvm-version` | LLVM version (15, 16, 17) | 17 |
| `--build-dir` | Build directory | `./remill-build` |
| `--debug` | Sets `CMAKE_BUILD_TYPE=Debug` | Off |
| `--disable-package` | Skips package creation | Off |
| `--install` | Runs install target only | Off |
| `--extra-cmake-args` | Additional CMake flags | None |

**Build Process Flow:**

```mermaid
flowchart TD
    Main["main()"]
    ParseArgs["Parse Arguments<br/>(--prefix, --llvm-version, etc.)"]
    GetOS["GetOSVersion()<br/>Sets OS_VERSION"]
    GetArch["GetArchVersion()<br/>Sets ARCH_VERSION"]
    ComputeLib["Compute LIBRARY_VERSION<br/>vcpkg_{OS}_{LLVM}_{ARCH}"]
    Download["DownloadVcpkgLibraries()<br/>curl from cxx-common<br/>GitHub releases"]
    Configure["Configure()<br/>cmake -DCMAKE_TOOLCHAIN_FILE=<br/>vcpkg.cmake"]
    Build["Build()<br/>cmake --build ."]
    InstallQ{"INSTALL_ONLY?"}
    Install["Install()<br/>cmake --build .<br/>--target install"]
    Package["Package()<br/>cpack -D REMILL_DATA_PATH"]
    
    Main --> ParseArgs
    ParseArgs --> GetOS
    GetOS --> GetArch
    GetArch --> ComputeLib
    ComputeLib --> Download
    Download --> Configure
    Configure --> Build
    Build --> InstallQ
    InstallQ -->|Yes| Install
    InstallQ -->|No| Package
```

Sources: [scripts/build.sh:344-463](), [scripts/build.sh:154-221](), [scripts/build.sh:224-257]()

### scripts/build-preset.sh

The `scripts/build-preset.sh` script uses CMake presets defined in `CMakePresets.json`. It requires the `CMAKE_TOOLCHAIN_FILE` and `INSTALL_DIR` environment variables to be set.

**Usage:**
```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/path/to/install
./scripts/build-preset.sh release
```

The script:
1. Detects architecture (x64 or arm64) via `set_arch()`
2. Detects OS (linux or osx) via `set_os()`
3. Sets `VCPKG_TARGET_TRIPLET` (e.g., `x64-linux-rel`)
4. Runs `cmake --preset vcpkg-${ARCH}-${BUILD_TYPE}`
5. Runs `cmake --build --preset ${ARCH}-${BUILD_TYPE}`
6. Runs `cmake --build --target install`

Sources: [scripts/build-preset.sh:1-160](), [CMakePresets.json:1-131]()

### Direct CMake Invocation

Advanced users can invoke CMake directly for full control:

```bash
cmake -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/usr/local \
  /path/to/remill

cmake --build . --parallel
cmake --build . --target install
```

Sources: [README.md:84-134]()

## Key Build Targets and Outputs

The CMakeLists.txt defines several important targets and builds multiple types of outputs.

### Primary CMake Targets

| Target | Type | Purpose | Defined |
|--------|------|---------|---------|
| `remill_settings` | INTERFACE | Provides common compile flags and include directories | [CMakeLists.txt:139-223]() |
| `remill_arch` | Library | Architecture-specific code (decoders, semantics) | [CMakeLists.txt:252]() |
| `remill_bc` | Library | Bitcode lifting utilities | [CMakeLists.txt:253]() |
| `remill_os` | Library | OS-specific abstractions | [CMakeLists.txt:254]() |
| `remill_version` | Library | Version information | [CMakeLists.txt:255]() |
| `remill` | INTERFACE | Main library combining all components | [CMakeLists.txt:257-272]() |
| `semantics` | Custom | Meta-target for building all architecture semantics | [CMakeLists.txt:286]() |
| `ext_clang` | Install | Installs renamed clang as `remill-clang-${LLVM_VERSION}` | [CMakeLists.txt:280]() |
| `ext_llvmlink` | Install | Installs renamed llvm-link as `remill-llvm-link-${LLVM_VERSION}` | [CMakeLists.txt:282]() |

**Target Dependency Graph:**

```mermaid
graph TB
    RemillSettings["remill_settings<br/>INTERFACE target"]
    
    RemillArch["remill_arch<br/>lib/Arch"]
    RemillBC["remill_bc<br/>lib/BC"]
    RemillOS["remill_os<br/>lib/OS"]
    RemillVersion["remill_version<br/>lib/Version"]
    
    Remill["remill<br/>INTERFACE target"]
    
    LLVM["LLVM libraries<br/>(llvm_libs)"]
    XED["XED::XED"]
    Glog["glog::glog"]
    Gflags["gflags::gflags"]
    Sleigh["sleigh::sla<br/>sleigh::decomp<br/>sleigh::support"]
    
    RemillSettings --> LLVM
    RemillSettings --> XED
    RemillSettings --> Glog
    RemillSettings --> Gflags
    RemillSettings --> Sleigh
    
    RemillArch --> RemillSettings
    RemillBC --> RemillSettings
    RemillOS --> RemillSettings
    RemillVersion --> RemillSettings
    
    Remill --> LLVM
    Remill --> XED
    Remill --> Glog
    Remill --> Gflags
    Remill --> Sleigh
    Remill --> RemillArch
    Remill --> RemillBC
    Remill --> RemillOS
    Remill --> RemillVersion
```

Sources: [CMakeLists.txt:139-272]()

### Build Output Directories

The build system generates several types of outputs in specific directories:

| Output Type | Directory Variable | Example Path |
|-------------|-------------------|--------------|
| X86 Semantics | `REMILL_BUILD_SEMANTICS_DIR_X86` | `build/lib/Arch/X86/Runtime/*.bc` |
| AArch32 Semantics | `REMILL_BUILD_SEMANTICS_DIR_AARCH32` | `build/lib/Arch/AArch32/Runtime/*.bc` |
| AArch64 Semantics | `REMILL_BUILD_SEMANTICS_DIR_AARCH64` | `build/lib/Arch/AArch64/Runtime/*.bc` |
| SPARC32 Semantics | `REMILL_BUILD_SEMANTICS_DIR_SPARC32` | `build/lib/Arch/SPARC32/Runtime/*.bc` |
| SPARC64 Semantics | `REMILL_BUILD_SEMANTICS_DIR_SPARC64` | `build/lib/Arch/SPARC64/Runtime/*.bc` |
| PPC Semantics | `REMILL_BUILD_SEMANTICS_DIR_PPC64_32ADDR` | `build/lib/Arch/PPC/Runtime/*.bc` |
| Install Semantics | `REMILL_INSTALL_SEMANTICS_DIR` | `${PREFIX}/share/remill/${LLVM_VERSION}/semantics/*.bc` |

These directory variables are defined as CMake cache variables and compiled into the remill library, allowing runtime code to locate the semantics bitcode files.

Sources: [CMakeLists.txt:72-78](), [CMakeLists.txt:215-223]()

### Installation Layout

When installed, Remill's files are organized as follows:

```
${CMAKE_INSTALL_PREFIX}/
├── bin/
│   ├── remill-lift-${LLVM_VERSION}
│   ├── remill-clang-${LLVM_VERSION}
│   └── remill-llvm-link-${LLVM_VERSION}
├── include/
│   └── remill/
│       ├── Arch/
│       ├── BC/
│       ├── OS/
│       └── Version/
├── lib/
│   └── cmake/
│       └── remill/
│           ├── remillConfig.cmake
│           └── remillTargets.cmake
└── share/
    └── remill/
        └── ${LLVM_VERSION}/
            └── semantics/
                ├── aarch32.bc
                ├── aarch64.bc
                ├── x86.bc
                ├── x86_avx.bc
                ├── x86_avx512.bc
                ├── sparc32.bc
                ├── sparc64.bc
                └── ppc.bc
```

Sources: [CMakeLists.txt:294-318](), [cmake/remillConfig.cmake.in:1-31]()

## CMake Configuration Details

The CMake configuration is split across several files for organization.

### Compiler and Linker Settings

The `remill_settings` INTERFACE target defines all common compile flags:

**Platform-Specific Flags:**

| Platform | Key Flags | Lines |
|----------|-----------|-------|
| Windows (MSVC) | `/MD`, `/EHsc`, `/wd*` (disable warnings) | [CMakeLists.txt:149-169]() |
| Unix (GCC/Clang) | `-Wall -Wextra`, `-fno-omit-frame-pointer`, `-fvisibility-inlines-hidden` | [CMakeLists.txt:173-185]() |
| Clang-specific | `-Wgnu-*`, `-fno-aligned-allocation` | [CMakeLists.txt:188-194]() |

**Build Type Definitions:**

| Build Type | Flags | Symbols |
|------------|-------|---------|
| Debug | `-g3` | `DEBUG` defined |
| Release/RelWithDebInfo | (optimized) | `NDEBUG` defined |

Sources: [CMakeLists.txt:139-213]()

### Include Directories and Definitions

The `remill_settings` target provides include directories and preprocessor definitions:

```cmake
target_include_directories(remill_settings INTERFACE
  $<BUILD_INTERFACE:${REMILL_INCLUDE_DIR}>        # include/
  $<INSTALL_INTERFACE:include>                    # installed include/
  $<BUILD_INTERFACE:${LLVM_INCLUDE_DIR}>          # LLVM headers
)

target_compile_definitions(remill_settings INTERFACE
  "REMILL_INSTALL_SEMANTICS_DIR=\"${REMILL_INSTALL_SEMANTICS_DIR}\""
  "REMILL_BUILD_SEMANTICS_DIR_X86=\"${REMILL_BUILD_SEMANTICS_DIR_X86}\""
  "REMILL_BUILD_SEMANTICS_DIR_AARCH32=\"${REMILL_BUILD_SEMANTICS_DIR_AARCH32}\""
  "REMILL_BUILD_SEMANTICS_DIR_AARCH64=\"${REMILL_BUILD_SEMANTICS_DIR_AARCH64}\""
  "REMILL_BUILD_SEMANTICS_DIR_SPARC32=\"${REMILL_BUILD_SEMANTICS_DIR_SPARC32}\""
  "REMILL_BUILD_SEMANTICS_DIR_SPARC64=\"${REMILL_BUILD_SEMANTICS_DIR_SPARC64}\""
  "REMILL_BUILD_SEMANTICS_DIR_PPC64_32ADDR=\"${REMILL_BUILD_SEMANTICS_DIR_PPC64_32ADDR}\""
)
```

These definitions allow C++ code to locate semantics bitcode files at runtime using `REMILL_BUILD_SEMANTICS_DIR_*` during development and `REMILL_INSTALL_SEMANTICS_DIR` after installation.

Sources: [CMakeLists.txt:143-147](), [CMakeLists.txt:215-223]()

### External Dependencies

The CMakeLists.txt uses `find_package()` to locate required dependencies:

```cmake
find_package(LLVM CONFIG REQUIRED)          # Line 38
find_package(XED CONFIG REQUIRED)           # Line 84
find_package(glog CONFIG REQUIRED)          # Line 87
find_package(gflags CONFIG REQUIRED)        # Line 91
```

For LLVM, the build system determines which libraries to link:

```cmake
if(LLVM_LINK_LLVM_DYLIB)
  set(llvm_libs LLVM)  # Link against single shared library
else()
  llvm_map_components_to_libnames(llvm_libs
    support core irreader bitreader bitwriter
    passes asmprinter
    aarch64info aarch64desc aarch64codegen aarch64asmparser
    armcodegen armasmparser
    interpreter mcjit nvptxdesc
    x86info x86codegen x86asmparser
    sparccodegen sparcasmparser webassemblydesc)
endif()
```

Sources: [CMakeLists.txt:38-92]()

### Sleigh Integration

Remill uses the Sleigh decompiler from Ghidra for additional architecture support (PowerPC). The build system:

1. Fetches Sleigh via `FetchContent` from GitHub
2. Applies patches from `patches/sleigh/*.patch`
3. Compiles a custom PowerPC `.sla` specification file
4. Links against `sleigh::sla`, `sleigh::decomp`, and `sleigh::support`

```cmake
FetchContent_Declare(sleigh
  GIT_REPOSITORY https://github.com/lifting-bits/sleigh.git
  GIT_TAG 7c6b742
)
FetchContent_MakeAvailable(sleigh)

sleigh_compile(
  TARGET ppc_e200_spec
  COMPILER "${sleigh_compiler}"
  SLASPEC "${ghidrasource_SOURCE_DIR}/Ghidra/Processors/PowerPC/data/languages/ppc_32_e200_be.slaspec"
  OUT_FILE "${sleigh_BINARY_DIR}/specfiles/.../ppc_32_e200_be.sla"
)
```

Sources: [CMakeLists.txt:94-240]()

### Platform Support

| Platform | OS Version | LLVM Version | Toolchain |
|----------|------------|--------------|-----------|
| Ubuntu | 22.04 | 15, 16, 17 | GCC, Clang |
| macOS | 12+ (Monterey, Ventura) | 15, 16, 17 | AppleClang |
| Windows | 10+ | 17 | clang-cl (experimental) |

**Architecture Support:**

| Architecture | Support | Notes |
|--------------|---------|-------|
| x86_64 (amd64) | Full | Primary development platform |
| arm64 (aarch64) | Full | Tested in CI |
| i386 (x86 32-bit) | Partial | For SPARC32 runtime compilation only |

Sources: [scripts/build.sh:36-60](), [scripts/build.sh:156-190](), [README.md:48-50]()

## Docker Build System

The Dockerfile provides a multi-stage build for containerized Remill deployments.

### Docker Build Stages

```mermaid
graph LR
    Base["base stage<br/>ubuntu:{UBUNTU_VERSION}"]
    Deps["deps stage<br/>cxx-common/vcpkg-builder"]
    Build["build stage<br/>Compile Remill"]
    Install["install stage<br/>Minimal runtime image"]
    
    Base --> Deps
    Deps --> Build
    Build --> Install
```

**Stage Breakdown:**

| Stage | Base Image | Purpose | Key Actions |
|-------|------------|---------|-------------|
| `base` | `ubuntu:${UBUNTU_VERSION}` | Runtime dependencies | Minimal Ubuntu base |
| `deps` | `ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2` | Build dependencies | Includes compilers, CMake, vcpkg |
| `build` | `deps` | Compilation | Runs `./scripts/build.sh`, builds tests, installs to `/opt/trailofbits` |
| `install` | `base` | Final image | Copies from `build` stage, sets up entrypoint |

Sources: [Dockerfile:10-47]()

### Docker Build Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `LLVM_VERSION` | 17 | LLVM version to build against |
| `UBUNTU_VERSION` | 22.04 | Ubuntu base version |
| `DISTRO_BASE` | `ubuntu${UBUNTU_VERSION}` | Distribution identifier |
| `BUILD_BASE` | `ubuntu:${UBUNTU_VERSION}` | Base image for compilation |
| `LIBRARIES` | `/opt/trailofbits` | Installation prefix |

**Build Command:**
```bash
docker build . -t remill \
  --build-arg UBUNTU_VERSION=22.04 \
  --build-arg LLVM_VERSION=17
```

Sources: [Dockerfile:1-8]()

### Docker Entrypoint

The installed image uses `scripts/docker-lifter-entrypoint.sh` as its entrypoint, which:
1. Reads the `LLVM_VERSION` environment variable
2. Maps it to the appropriate `remill-lift-${VERSION}` binary
3. Passes all arguments to the lifter tool

**Usage Example:**
```bash
docker run --rm remill \
  --arch amd64 \
  --ir_out /dev/stdout \
  --bytes c704ba01000000
```

Sources: [Dockerfile:49-56](), [scripts/docker-lifter-entrypoint.sh:1-17]()

### Docker Build Process

The `build` stage executes:

```bash
./scripts/build.sh \
    --llvm-version ${LLVM_VERSION} \
    --prefix /opt/trailofbits \
    --extra-cmake-args "-DCMAKE_BUILD_TYPE=Release" \
    --disable-package
```

Then runs tests (on x86_64 only) and installs:

```bash
cd remill-build
cmake --build . --target test_dependencies
CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --target test
cmake --build . --target install
```

Sources: [Dockerfile:34-46]()

## Continuous Integration

Remill uses GitHub Actions for continuous integration, testing the build on various platforms and configurations.

### CI Workflow

The CI workflow:
1. Builds Remill on Linux (Ubuntu 22.04) with multiple compilers
2. Builds Remill on macOS
3. Runs the test suite
4. Creates and publishes Docker images
5. Creates release packages when tags are pushed

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        A["Git Push/PR"]
        B1["Linux Build Job"]
        B2["macOS Build Job"]
        B3["Docker Build Job"]
        C["Release Packages Job"]
    end
    
    subgraph "Linux Build Steps"
        D1["Build with build.sh"]
        D2["Build with build-preset.sh"]
        D3["Run Tests"]
        D4["Create Packages"]
    end
    
    subgraph "macOS Build Steps"
        E1["Build with build.sh"]
        E2["Build with build-preset.sh"]
        E3["Run Tests"]
        E4["Create Packages"]
    end
    
    subgraph "Release Step"
        F["Create GitHub Release"]
    end
    
    A --> B1
    A --> B2
    A --> B3
    B1 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    B2 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    B1 --> C
    B2 --> C
    C --> F
```

The CI workflow tests Remill with multiple compilers (GCC and Clang) and LLVM versions to ensure broad compatibility.

Sources: [.github/workflows/ci.yml:1-257]()

## Build Customization

### CMake Settings

The core CMake settings are defined in `cmake/settings.cmake`, which sets up:

1. Default build type (Release or RelWithDebInfo)
2. Default install prefix
3. C++ standard (C++20)
4. Platform-specific configurations

To customize the build beyond what the `build.sh` script offers, you can:

1. Use the `--extra-cmake-args` option with `build.sh`
2. Invoke CMake directly with your desired options
3. Create a custom build script using the Remill CMake files

Sources: [cmake/settings.cmake:1-54]()

### Compiler Acceleration with ccache

Remill's build system automatically integrates with ccache when available, speeding up repeated builds by caching compiled objects:

```mermaid
flowchart LR
    A["Source Files"] --> B{"ccache<br>Available?"}
    B -->|Yes| C["ccache"]
    B -->|No| D["Direct Compilation"]
    C --> E["Compiler"]
    D --> E
    E --> F["Object Files"]
```

ccache integration is particularly useful for CI environments and development workflows where the same code is compiled multiple times.

Sources: [cmake/ccache.cmake:1-29]()

## Building from Scratch

While most users should use the `build.sh` script or Docker-based build, it's also possible to build Remill directly using CMake:

```bash
mkdir build
cd build
cmake  \
  -DCMAKE_INSTALL_PREFIX="<install_path>" \
  -DCMAKE_TOOLCHAIN_FILE="<cxx-common>/vcpkg/scripts/buildsystems/vcpkg.cmake"  \
  -G Ninja  \
  ..
cmake --build .
cmake --build . --target install
```

This approach gives more control over the build process but requires manually setting up dependencies.

Sources: [README.md:152-166]()

## Common Build Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Missing `bits/c++config.h` | Missing 32-bit development libraries | Install `libc6-dev:i386 libstdc++-XX-dev:i386 g++-multilib` |
| ARM64 build errors | Missing armhf libraries | Install required ARM32 development libraries |
| SPARC32 build issues | Architecture compatibility | Disable with `-DREMILL_BUILD_SPARC32_RUNTIME=False` |

Sources: [README.md:170-190]()

---

# Page: CMake Configuration

# Build Scripts and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [cmake/remillConfig.cmake.in](cmake/remillConfig.cmake.in)
- [scripts/build-preset.sh](scripts/build-preset.sh)

</details>



This page documents Remill's build system, including the main build script, dependency management, and build configuration options. For information about runtime compilation of architecture-specific libraries, see [Runtime Compilation](#7.2), and for details about the CI/CD pipeline, see [CI/CD Pipeline](#7.3).

## Overview of the Build System

Remill uses a combination of shell scripts and CMake to manage its build process. The primary entry point is `scripts/build.sh`, which handles dependency downloading, build configuration, compilation, and packaging. The build system supports multiple platforms (Linux, macOS, and experimental Windows support) and LLVM versions.

```mermaid
flowchart TD
    subgraph "Main Build Process"
        A["scripts/build.sh"] -->|Downloads| B["cxx-common Dependencies"]
        A -->|Configures| C["CMake Build"]
        A -->|Compiles| D["Remill Library"]
        A -->|Packages| E["DEB/RPM/TGZ Packages"]
    end

    subgraph "Alternative Builds"
        F["scripts/build-preset.sh"] -->|Uses| G["CMakePresets.json"]
        H["Dockerfile"] -->|Docker Build| I["Container Image"]
    end

    subgraph "CI Pipeline"
        J[".github/workflows/ci.yml"] -->|Runs| A
        J -->|Tests| K["Test Suite"]
        J -->|Packages| L["Release Artifacts"]
    end

    B -->|Provides| M["LLVM, XED, glog, etc."]
    C -->|Generates| N["Build Files"]
    N -->|Builds| D
    G -->|Configures| C
```

Sources: [scripts/build.sh:1-466](), [.github/workflows/ci.yml:1-274](), [Dockerfile:1-57]()

## Dependencies Management

Remill relies on several external libraries and tools. These dependencies are primarily managed through the [cxx-common](https://github.com/lifting-bits/cxx-common) repository, which provides pre-built versions of required libraries.

### Core Dependencies

| Dependency | Required Version | Purpose |
|------------|------------------|---------|
| LLVM/Clang | 15+ | Core framework for code analysis and transformation |
| Intel XED | Latest | X86 instruction decoder |
| Google Flags | Latest | Command-line flag processing |
| Google Log | Latest | Logging framework |
| Google Test | Latest | Testing framework |
| CMake | 3.14+ | Build system generator |
| Git | Latest | Version control |
| Python | 3.x | Used in build scripts and testing |

### Dependency Download Process

The `DownloadLibraries` function in `build.sh` handles fetching required dependencies based on the platform and architecture:

```mermaid
flowchart TD
    A["DownloadLibraries()"] --> B{"Detect OS"}
    B -->|"macOS"| C["Set macOS Version"]
    B -->|"Linux"| D["GetOSVersion()"]
    C --> E["GetArchVersion()"]
    D --> E
    E --> F{"Architecture?"}
    F -->|"amd64/x86_64"| G["ARCH_VERSION=amd64"]
    F -->|"arm64/aarch64"| H["ARCH_VERSION=arm64"]
    G --> I["Set VCPKG_TARGET_TRIPLET"]
    H --> I
    I --> J["DownloadVcpkgLibraries()"]
    J -->|"curl"| K["Download from GitHub"]
    K --> L["Extract Libraries"]
```

Sources: [scripts/build.sh:88-220]()

The build system uses vcpkg to manage C++ dependencies. The library target triplet is determined based on:
- Operating system (Linux/macOS)
- Architecture (x86_64/arm64)
- Build type (debug/release)

For example, on an x86_64 Linux system, the triplet would be `x64-linux-rel` for a release build.

Sources: [scripts/build.sh:196-209]()

## Main Build Script

The `scripts/build.sh` script is the primary entry point for building Remill. It handles:

1. Detecting the host OS and architecture
2. Downloading dependencies
3. Configuring the CMake build
4. Building the code
5. Creating packages (optional)

### Command-Line Options

The script supports several command-line options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `--prefix` | Installation prefix | `/usr/local` |
| `--llvm-version` | LLVM version (15, 16, or 17) | 17 |
| `--build-dir` | Build directory | `./remill-build` |
| `--download-dir` | Directory for downloaded dependencies | `../lifting-bits-downloads` |
| `--debug` | Enable debug build | Release build |
| `--extra-cmake-args` | Additional CMake arguments | None |
| `--install` | Install only (no packaging) | Package |
| `--disable-package` | Disable package creation | Create packages |

Example usage:
```bash
./scripts/build.sh --llvm-version 17 --prefix /opt/remill --debug
```

Sources: [scripts/build.sh:330-342](), [scripts/build.sh:346-442]()

### Build Stages

The build process consists of four main stages, called sequentially by the `main` function:

1. `DownloadLibraries`: Downloads and extracts necessary dependencies
2. `Configure`: Sets up the CMake build with appropriate flags
3. `Build`: Compiles the code
4. `Package` or `Install`: Either creates distribution packages or installs directly

```mermaid
flowchart TD
    A["main()"] --> B["DownloadLibraries()"]
    B --> C["Configure()"]
    C --> D["Build()"]
    D --> E{"INSTALL_ONLY?"}
    E -->|"Yes"| F["Install()"]
    E -->|"No"| G["Package()"]
    
    subgraph "Configuration Process"
      C --> C1["Set CMAKE_INSTALL_PREFIX"]
      C --> C2["Set CMAKE_VERBOSE_MAKEFILE"]
      C --> C3["Set CMAKE_TOOLCHAIN_FILE"]
      C --> C4["Set VCPKG_TARGET_TRIPLET"]
    end
    
    subgraph "Build Process"
      D --> D1["Determine CPU Count"]
      D --> D2["Execute cmake --build"]
    end
    
    subgraph "Packaging Process"
      G --> G1["Get Version Info"]
      G --> G2["Make Install to DESTDIR"]
      G --> G3["Run cpack"]
    end
```

Sources: [scripts/build.sh:444-465](), [scripts/build.sh:224-241](), [scripts/build.sh:243-257](), [scripts/build.sh:271-301]()

## Alternative Build Methods

### CMake Presets

For more advanced use cases, Remill provides CMake presets defined in `CMakePresets.json` and a corresponding helper script `scripts/build-preset.sh`. This approach offers more explicit control over build configurations.

Key features of the presets-based build:
- Support for different architectures (x86_64, arm64)
- Debug and release configurations
- Custom toolchain files
- Ninja as the default generator

```mermaid
flowchart TD
    A["scripts/build-preset.sh"] --> B{"Parse Arguments"}
    B --> C["Set Architecture"]
    C --> D["Set OS"]
    D --> E["Set VCPKG_TARGET_TRIPLET"]
    E --> F["Run cmake --preset"]
    F --> G["Run cmake --build"]
    G --> H["Run cmake --build --target install"]
    
    subgraph "Available Presets"
      I["vcpkg-x64-dbg"]
      J["vcpkg-x64-rel"]
      K["vcpkg-arm64-dbg"]
      L["vcpkg-arm64-rel"]
    end
    
    F --> I
    F --> J
    F --> K
    F --> L
```

Example usage:
```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/opt/remill
./scripts/build-preset.sh release
```

Sources: [scripts/build-preset.sh:1-160](), [CMakePresets.json:1-131]()

### Docker-based Builds

Remill provides a Dockerfile for containerized builds, which is particularly useful for testing and ensuring consistent build environments.

The Docker build process:
1. Uses the cxx-common container as a base
2. Installs necessary build dependencies
3. Runs the build script with customizable LLVM version
4. Creates a minimal runtime image

Example Docker build commands:
```bash
# Build image with LLVM 17 on Ubuntu 22.04
docker build . -t remill \
     -f Dockerfile \
     --build-arg UBUNTU_VERSION=22.04 \
     --build-arg LLVM_VERSION=17

# Run the container to lift some instructions
docker run --rm -it remill \
     --arch amd64 --ir_out /dev/stdout --bytes c704ba01000000
```

Sources: [Dockerfile:1-57](), [README.md:63-97]()

## Platform-Specific Considerations

### Linux

On Linux systems, the build script detects the distribution and version to determine which pre-built libraries to use. Currently, Ubuntu 22.04 (Jammy) is the primary supported distribution, but other distributions like Debian and Arch Linux will use Ubuntu 22.04 libraries.

For 32-bit support (required for SPARC32 semantics), additional packages need to be installed:
```bash
sudo dpkg --add-architecture i386
sudo apt-get update
sudo apt-get install libc6-dev:i386 libstdc++-10-dev:i386 g++-multilib
```

Sources: [README.md:99-191](), [scripts/build.sh:34-60](), [scripts/build.sh:119-149]()

### macOS

On macOS, the build script supports macOS 12 (Monterey) and above. It determines the system version and uses the appropriate pre-built libraries. 

The macOS build uses specific target triplets, such as `x64-osx-rel` for release builds, and requires Xcode command-line tools to be installed.

Sources: [scripts/build.sh:157-186]()

## Integration with CMake Projects

Remill is designed to be easily integrated into other CMake-based projects. It provides a config file (`remillConfig.cmake.in`) that handles dependency resolution.

When integrating Remill into another project, you can use:
```cmake
find_package(remill CONFIG REQUIRED)
target_link_libraries(your_target PRIVATE remill)
```

The config file automatically handles finding dependencies like LLVM, XED, glog, and sleigh.

Sources: [cmake/remillConfig.cmake.in:1-29]()

## CI/CD Integration

The build system integrates with GitHub Actions for continuous integration. The CI workflow:
1. Builds Remill on multiple platforms (Ubuntu, macOS)
2. Tests with different compilers (GCC, Clang)
3. Builds Docker images
4. Creates release packages

The workflow files use the same build scripts, ensuring consistency between developer builds and CI builds.

Sources: [.github/workflows/ci.yml:1-274]()

## Troubleshooting Common Build Issues

### Missing 32-bit Libraries

Error:
```
fatal error: 'bits/c++config.h' file not found
```

Solution: Install 32-bit development libraries
```bash
sudo dpkg --add-architecture i386
sudo apt-get update
sudo apt-get install libc6-dev:i386 libstdc++-10-dev:i386 g++-multilib
```

### Alternative: Disable SPARC32 Runtime

If you don't need SPARC32 support, you can disable it with:
```bash
./scripts/build.sh --extra-cmake-args "-DREMILL_BUILD_SPARC32_RUNTIME=False"
```

Sources: [README.md:174-190]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/remillConfig.cmake.in](cmake/remillConfig.cmake.in)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



This page documents how Remill manages its external dependencies, including LLVM, XED, glog, gflags, Google Test, and Sleigh. It covers the superbuild system, pre-built library downloads, version resolution, and CMake integration.

For information about the overall CMake configuration and build targets, see [CMake Configuration](#7.1). For details on compiling instruction semantics to bitcode, see [Bitcode Compilation](#7.3).

## Overview

Remill uses two complementary approaches to dependency management:

1. **Superbuild approach**: Builds all dependencies from source using a separate CMake project in the `dependencies/` directory (recommended for development)
2. **Pre-built libraries approach**: Downloads pre-compiled dependencies from [cxx-common](https://github.com/lifting-bits/cxx-common) releases (used in CI/CD and Docker builds)

Both approaches ensure that dependencies are built with compatible compiler flags, LLVM versions, and ABI settings.

**Sources**: [README.md:72-134](), [scripts/build.sh:88-220]()

## Required Dependencies

The following table lists Remill's core dependencies and their version requirements:

| Name | Version | Purpose |
|------|---------|---------|
| [Git](https://git-scm.com/) | Latest | Version control |
| [CMake](https://cmake.org/) | 3.21+ | Build system |
| [Ninja](https://ninja.build) | 1+ | Build executor |
| [Google Flags](https://github.com/gflags/gflags) | `52e94563` | Command-line flag parsing |
| [Google Log](https://github.com/google/glog) | v0.7.1 | Logging framework |
| [Google Test](https://github.com/google/googletest) | v1.17.0 | Testing framework |
| [LLVM](http://llvm.org/) | 15+ | IR generation and optimization |
| [Clang](http://clang.llvm.org/) | 15+ | Bitcode compilation |
| [Intel XED](https://github.com/intelxed/xed) | v2025.06.08 | X86 instruction decoder |
| [Python](https://www.python.org/) | 3+ | Build scripts |
| [Ghidra Sleigh](https://github.com/lifting-bits/sleigh) | `7c6b742` | Additional architecture support |

**Sources**: [README.md:56-69](), [CMakeLists.txt:38-110]()

## Dependency Resolution Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        USER["User configures build"]
        APPROACH{{"Choose approach"}}
    end
    
    subgraph "Superbuild Approach"
        DEP_CMAKE["dependencies/CMakeLists.txt"]
        BUILD_LLVM["Build LLVM from source"]
        BUILD_DEPS["Build glog, gflags, gtest, XED"]
        INSTALL_PREFIX["dependencies/install/"]
    end
    
    subgraph "Pre-built Approach"
        DETECT_OS["Detect OS + LLVM version + Arch"]
        CONSTRUCT_VERSION["Construct LIBRARY_VERSION string"]
        DOWNLOAD["Download .tar.xz from cxx-common"]
        EXTRACT["Extract to DOWNLOAD_DIR"]
        VCPKG_TOOLCHAIN["Use vcpkg CMAKE_TOOLCHAIN_FILE"]
    end
    
    subgraph "Sleigh Integration"
        FETCH_SLEIGH["FetchContent_Declare sleigh"]
        FETCH_GHIDRA["FetchContent GhidraSource"]
        BUILD_SLEIGH["Build sleigh::sla, sleigh::decomp"]
        COMPILE_SPECS["Compile .slaspec to .sla"]
    end
    
    subgraph "Remill Build"
        REMILL_CMAKE["CMakeLists.txt"]
        FIND_DEPS["find_package LLVM, XED, glog, gflags"]
        LINK_DEPS["target_link_libraries remill"]
        INSTALL["Install remill + semantics"]
    end
    
    USER --> APPROACH
    APPROACH -->|"New/Recommended"| DEP_CMAKE
    APPROACH -->|"CI/Docker"| DETECT_OS
    
    DEP_CMAKE --> BUILD_LLVM
    DEP_CMAKE --> BUILD_DEPS
    BUILD_LLVM --> INSTALL_PREFIX
    BUILD_DEPS --> INSTALL_PREFIX
    
    DETECT_OS --> CONSTRUCT_VERSION
    CONSTRUCT_VERSION --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> VCPKG_TOOLCHAIN
    
    INSTALL_PREFIX --> REMILL_CMAKE
    VCPKG_TOOLCHAIN --> REMILL_CMAKE
    
    REMILL_CMAKE --> FETCH_SLEIGH
    FETCH_SLEIGH --> FETCH_GHIDRA
    FETCH_GHIDRA --> BUILD_SLEIGH
    BUILD_SLEIGH --> COMPILE_SPECS
    
    REMILL_CMAKE --> FIND_DEPS
    FIND_DEPS --> LINK_DEPS
    BUILD_SLEIGH --> LINK_DEPS
    LINK_DEPS --> INSTALL
```

**Sources**: [README.md:84-134](), [scripts/build.sh:154-240](), [CMakeLists.txt:38-110]()

## Superbuild System

The superbuild approach builds all dependencies from source in a separate CMake project. This is the recommended method for development and local builds.

### Build Process

```bash
# Step 1: Build dependencies (including LLVM)
cmake -G Ninja -S dependencies -B dependencies/build
cmake --build dependencies/build

# Step 2: Build remill with dependencies
cmake -G Ninja -B build \
  -DCMAKE_PREFIX_PATH:PATH=$(pwd)/dependencies/install \
  -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

The superbuild creates an installation prefix at `dependencies/install/` containing:
- `bin/` - LLVM tools (clang, llvm-link, etc.)
- `lib/` - Static/shared libraries
- `include/` - Header files
- `lib/cmake/` - CMake package configuration files

### External LLVM Support

The superbuild can use a system-provided LLVM installation instead of building from source:

```bash
# macOS with Homebrew LLVM
brew install llvm@17
LLVM_PREFIX=$(brew --prefix llvm@17)
cmake -G Ninja -S dependencies -B dependencies/build \
  -DUSE_EXTERNAL_LLVM=ON \
  "-DCMAKE_PREFIX_PATH:PATH=$LLVM_PREFIX"
```

**Sources**: [README.md:84-134]()

## Pre-built Library Download System

The pre-built library system downloads versioned, pre-compiled dependencies from the [cxx-common](https://github.com/lifting-bits/cxx-common) repository. This approach is used in Docker builds and CI/CD pipelines for faster build times.

### LIBRARY_VERSION Naming Scheme

The `LIBRARY_VERSION` string uniquely identifies a dependency bundle based on platform characteristics:

```mermaid
graph LR
    subgraph "Version Components"
        PREFIX["vcpkg_"]
        OS["OS Version"]
        LLVM["LLVM Version"]
        XCODE["Xcode Version<br/>(macOS only)"]
        ARCH["Architecture"]
    end
    
    subgraph "Linux Example"
        L_RESULT["vcpkg_ubuntu-22.04_llvm-17_amd64"]
    end
    
    subgraph "macOS Example"
        M_RESULT["vcpkg_macos-13_llvm-17_xcode-15.0_arm64"]
    end
    
    PREFIX --> OS
    OS --> LLVM
    LLVM --> XCODE
    XCODE --> ARCH
    ARCH --> L_RESULT
    ARCH --> M_RESULT
```

The version string is constructed in [scripts/build.sh:196-209]():

| Platform | OS Version | LLVM Version | Architecture | Xcode Version |
|----------|------------|--------------|--------------|---------------|
| **Linux** | `ubuntu-22.04` | `llvm-15`, `llvm-16`, `llvm-17` | `amd64`, `arm64` | N/A |
| **macOS** | `macos-12`, `macos-13` | `llvm-15`, `llvm-16`, `llvm-17` | `amd64`, `arm64` | `xcode-15.0` |

### Download and Extraction Process

```mermaid
sequenceDiagram
    participant Script as build.sh
    participant Detect as OS/Arch Detection
    participant Download as curl
    participant GitHub as cxx-common releases
    participant Extract as tar
    participant FS as File System
    
    Script->>Detect: GetOSVersion()
    Detect-->>Script: OS_VERSION (e.g., ubuntu-22.04)
    
    Script->>Detect: GetArchVersion()
    Detect-->>Script: ARCH_VERSION (e.g., amd64)
    
    Script->>Script: Construct LIBRARY_VERSION
    Note over Script: vcpkg_ubuntu-22.04_llvm-17_amd64
    
    Script->>Download: Download ${LIBRARY_VERSION}.tar.xz
    Download->>GitHub: GET release artifact
    GitHub-->>Download: .tar.xz archive
    
    Script->>Extract: tar -xJf ${LIBRARY_VERSION}.tar.xz
    Extract->>FS: Extract to DOWNLOAD_DIR
    
    Script->>FS: touch all files (fix timestamps)
    
    Script->>Script: Set CMAKE_TOOLCHAIN_FILE
    Note over Script: ${DOWNLOAD_DIR}/${LIBRARY_VERSION}/scripts/buildsystems/vcpkg.cmake
```

**Sources**: [scripts/build.sh:88-117](), [scripts/build.sh:154-220]()

### OS Version Detection

The script maps various Linux distributions to supported base versions:

```cpp
// Ubuntu version mapping (scripts/build.sh:36-60)
jammy (22.04)    → ubuntu-22.04  ✓ Supported
kinetic (22.10)  → ubuntu-22.04  (fallback)
lunar (23.04)    → ubuntu-22.04  (fallback)

// Other distros (scripts/build.sh:130-149)
Debian → ubuntu-22.04 (compatible)
Arch   → ubuntu-22.04 (compatible)
Kali   → ubuntu-22.04 (compatible)
```

**Sources**: [scripts/build.sh:36-149]()

### vcpkg Triplet Selection

The downloaded libraries use vcpkg triplets to specify build configuration:

```mermaid
graph TB
    ARCH_VERSION["ARCH_VERSION<br/>(amd64 or arm64)"]
    OS_TYPE{{"OS Type"}}
    
    LINUX_TRIPLET["x64-linux-rel or<br/>arm64-linux-rel"]
    MACOS_TRIPLET["x64-osx-rel or<br/>arm64-osx-rel"]
    
    ARCH_VERSION --> OS_TYPE
    OS_TYPE -->|"Linux"| LINUX_TRIPLET
    OS_TYPE -->|"macOS"| MACOS_TRIPLET
    
    LINUX_TRIPLET --> CMAKE_CONFIG["CMAKE_TOOLCHAIN_FILE<br/>VCPKG_TARGET_TRIPLET"]
    MACOS_TRIPLET --> CMAKE_CONFIG
```

**Sources**: [scripts/build.sh:196-209](), [CMakePresets.json:53-54]()

## Sleigh Integration via FetchContent

Remill uses CMake's `FetchContent` to download and build the Sleigh decoder library directly from source. This is the only dependency that is always built from source, regardless of the chosen dependency management approach.

### FetchContent Configuration

```cmake
# Configure Sleigh build (CMakeLists.txt:93-110)
file(GLOB sleigh_patches "${CMAKE_CURRENT_SOURCE_DIR}/patches/sleigh/*.patch")
set(sleigh_ADDITIONAL_PATCHES "${sleigh_patches}" CACHE STRING "" FORCE)
set(sleigh_ENABLE_TESTS OFF CACHE BOOL "" FORCE)
set(sleigh_RELEASE_TYPE "HEAD" CACHE STRING "" FORCE)
set(sleigh_BUILD_SUPPORT ON CACHE BOOL "" FORCE)
set(sleigh_BUILD_SLEIGHSPECS ON CACHE BOOL "" FORCE)

FetchContent_Declare(sleigh
  GIT_REPOSITORY https://github.com/lifting-bits/sleigh.git
  GIT_TAG 7c6b742
)
FetchContent_MakeAvailable(sleigh)
```

This pins Sleigh to commit `7c6b742`, which corresponds to Ghidra somewhere between v10.2.3 and v10.3.

### Ghidra Source Integration

Sleigh internally fetches the Ghidra source code, which provides processor specifications:

```mermaid
graph TB
    REMILL["remill/CMakeLists.txt"]
    FETCH_SLEIGH["FetchContent_Declare(sleigh)"]
    SLEIGH_CMAKE["sleigh/CMakeLists.txt"]
    FETCH_GHIDRA["FetchContent_Declare(GhidraSource)"]
    GHIDRA_SRC["GhidraSource repository"]
    
    SLASPEC["*.slaspec files<br/>(processor specs)"]
    SLEIGH_COMPILER["sleigh::sleigh compiler"]
    SLA_OUTPUT["*.sla files<br/>(compiled specs)"]
    
    REMILL --> FETCH_SLEIGH
    FETCH_SLEIGH --> SLEIGH_CMAKE
    SLEIGH_CMAKE --> FETCH_GHIDRA
    FETCH_GHIDRA --> GHIDRA_SRC
    
    GHIDRA_SRC --> SLASPEC
    SLEIGH_CMAKE --> SLEIGH_COMPILER
    
    SLASPEC --> SLEIGH_COMPILER
    SLEIGH_COMPILER --> SLA_OUTPUT
    
    style SLA_OUTPUT fill:#f9f9f9
    style SLEIGH_COMPILER fill:#f9f9f9
```

### Custom Sleigh Specifications

Remill compiles custom processor specifications for PowerPC using the `sleigh_compile()` function:

```cmake
# Compile PowerPC e200 specification (CMakeLists.txt:231-237)
sleigh_compile(
  TARGET ppc_e200_spec
  COMPILER "${sleigh_compiler}"
  SLASPEC "${ghidrasource_SOURCE_DIR}/Ghidra/Processors/PowerPC/data/languages/ppc_32_e200_be.slaspec"
  LOG_FILE "${sleigh_BINARY_DIR}/sleighspecs/spec_build_logs/ppc_32_e200_be.sla.log"
  OUT_FILE "${sleigh_BINARY_DIR}/specfiles/Ghidra/Processors/PowerPC/data/languages/ppc_32_e200_be.sla"
)
```

The compiled `.sla` files are installed alongside Remill for runtime use by the [Sleigh-Based Architectures](#2.4).

**Sources**: [CMakeLists.txt:93-110](), [CMakeLists.txt:231-240]()

## CMake Package Discovery

Remill uses `find_package()` to locate dependencies, which searches for CMake package configuration files in standard locations:

### Main Build Dependency Resolution

```cmake
# Find LLVM (CMakeLists.txt:38-70)
find_package(LLVM CONFIG REQUIRED)
llvm_map_components_to_libnames(llvm_libs
  support core irreader bitreader bitwriter passes asmprinter
  aarch64info aarch64desc aarch64codegen aarch64asmparser
  armcodegen armasmparser
  interpreter mcjit nvptxdesc
  x86info x86codegen x86asmparser
  sparccodegen sparcasmparser
  webassemblydesc)

# Find Intel XED (CMakeLists.txt:84)
find_package(XED CONFIG REQUIRED)

# Find glog (CMakeLists.txt:87)
find_package(glog CONFIG REQUIRED)

# Find gflags (CMakeLists.txt:90-91)
set(GFLAGS_USE_TARGET_NAMESPACE ON)
find_package(gflags CONFIG REQUIRED)
```

### Linking Dependencies to Remill

The `remill` INTERFACE target aggregates all dependencies:

```cmake
# Create remill interface target (CMakeLists.txt:257-272)
add_library(remill INTERFACE)
target_link_libraries(remill INTERFACE
  ${LINKER_START_GROUP}
  ${llvm_libs}
  XED::XED
  glog::glog
  gflags::gflags
  sleigh::sla
  sleigh::decomp
  sleigh::support
  remill_bc
  remill_os
  remill_arch
  remill_version
  ${LINKER_END_GROUP}
)
```

The `LINKER_START_GROUP` and `LINKER_END_GROUP` variables are used on Linux to avoid library ordering issues [CMakeLists.txt:118-126]().

**Sources**: [CMakeLists.txt:38-91](), [CMakeLists.txt:257-272]()

## Exported CMake Configuration

When installed, Remill exports a CMake package configuration that downstream projects can use. This configuration automatically finds Remill's dependencies.

### remillConfig.cmake Template

```cmake
# Exported configuration (cmake/remillConfig.cmake.in:15-30)
@PACKAGE_INIT@

set(REMILL_LLVM_VERSION @REMILL_LLVM_VERSION@)
set(GFLAGS_USE_TARGET_NAMESPACE ON)

# External libs
include(CMakeFindDependencyMacro)
find_dependency(XED)
find_dependency(glog)
find_dependency(gflags)
find_dependency(LLVM)
find_dependency(sleigh COMPONENTS Support Specs)

# Exported Targets
include("${CMAKE_CURRENT_LIST_DIR}/remillTargets.cmake")
```

Downstream projects can use Remill with:

```cmake
# In downstream project
find_package(remill REQUIRED)
target_link_libraries(my_tool PRIVATE remill)
```

The `remillTargets.cmake` file is generated by CMake's `export()` command and contains the `remill` INTERFACE target definition.

**Sources**: [cmake/remillConfig.cmake.in:15-30](), [CMakeLists.txt:295-318]()

## Installation Layout

Remill installs components into a versioned directory structure to support multiple LLVM versions:

```mermaid
graph TB
    subgraph "Installation Root"
        BIN["bin/"]
        INCLUDE["include/"]
        LIB["lib/"]
        SHARE["share/"]
    end
    
    subgraph "Binaries"
        LIFT_TOOL["remill-lift-<VERSION>"]
        CLANG["remill-clang-<VERSION>"]
        LLVMLINK["remill-llvm-link-<VERSION>"]
    end
    
    subgraph "Libraries"
        CMAKE_CONFIG["cmake/remill/remillConfig.cmake"]
        REMILL_LIB["libremill_*.a"]
    end
    
    subgraph "Headers"
        REMILL_H["remill/*.h"]
    end
    
    subgraph "Semantics"
        SEMANTICS_DIR["remill/<LLVM_VERSION>/semantics/"]
        X86_BC["X86.bc"]
        AARCH64_BC["AArch64.bc"]
        AARCH32_BC["AArch32.bc"]
        PPC_BC["PPC.bc"]
        SPARC_BC["SPARC32.bc, SPARC64.bc"]
    end
    
    subgraph "Sleigh Specs"
        SLEIGH_SPECS["sleigh/specfiles/"]
        PPC_SLA["Ghidra/Processors/PowerPC/.../ppc_32_e200_be.sla"]
    end
    
    BIN --> LIFT_TOOL
    BIN --> CLANG
    BIN --> LLVMLINK
    
    LIB --> CMAKE_CONFIG
    LIB --> REMILL_LIB
    
    INCLUDE --> REMILL_H
    
    SHARE --> SEMANTICS_DIR
    SEMANTICS_DIR --> X86_BC
    SEMANTICS_DIR --> AARCH64_BC
    SEMANTICS_DIR --> AARCH32_BC
    SEMANTICS_DIR --> PPC_BC
    SEMANTICS_DIR --> SPARC_BC
    
    SHARE --> SLEIGH_SPECS
    SLEIGH_SPECS --> PPC_SLA
```

The semantics directory path is versioned by LLVM major version:

```cmake
# Semantics installation path (CMakeLists.txt:72)
set(REMILL_INSTALL_SEMANTICS_DIR 
  "${CMAKE_INSTALL_PREFIX}/${REMILL_INSTALL_SHARE_DIR}/remill/${REMILL_LLVM_VERSION}/semantics")
```

This allows multiple versions of Remill (built with different LLVM versions) to coexist on the same system.

**Sources**: [CMakeLists.txt:72-78](), [CMakeLists.txt:277-318]()

## Docker Build Integration

The Dockerfile demonstrates the pre-built library approach in a containerized environment:

```dockerfile
# Use cxx-common vcpkg builder image (Dockerfile:15)
FROM ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2:${UBUNTU_VERSION} as deps

# Build using scripts/build.sh (Dockerfile:34-38)
RUN ./scripts/build.sh \
    --llvm-version ${LLVM_VERSION} \
    --prefix /opt/trailofbits \
    --extra-cmake-args "-DCMAKE_BUILD_TYPE=Release" \
    --disable-package
```

The `vcpkg-builder-ubuntu-v2` base image contains pre-installed build tools. The `build.sh` script then downloads the appropriate pre-built dependency bundle based on the `LLVM_VERSION` build argument.

**Sources**: [Dockerfile:15-46]()

## Platform-Specific Considerations

### Linux Library Grouping

On Linux, Remill uses linker groups to avoid library ordering issues with LLVM:

```cmake
# Linux-specific linker flags (CMakeLists.txt:118-126)
if(UNIX AND NOT APPLE)
  set(LINKER_START_GROUP "-Wl,--start-group")
  set(LINKER_END_GROUP "-Wl,--end-group")
else()
  set(LINKER_START_GROUP "")
  set(LINKER_END_GROUP "")
endif()
```

This wraps all LLVM libraries in `--start-group` / `--end-group`, allowing the linker to resolve circular dependencies.

### macOS SDK Configuration

The build script detects macOS versions and maps them to compatible library versions:

```bash
# macOS version detection (scripts/build.sh:166-180)
SYSTEM_VERSION=$(sw_vers -productVersion)
if [[ "${SYSTEM_VERSION}" == "13.*" ]]; then
  OS_VERSION="macos-12"  # Ventura
elif [[ "${SYSTEM_VERSION}" == "12.*" ]]; then
  OS_VERSION="macos-12"  # Monterey
else
  OS_VERSION="macos-13"  # Default
fi
```

Xcode version is hard-coded to match pre-built binaries (`xcode-15.0`).

**Sources**: [CMakeLists.txt:118-126](), [scripts/build.sh:166-180]()

---

# Page: Bitcode Compilation

# Bitcode Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/BCCompiler.cmake](cmake/BCCompiler.cmake)
- [cmake/settings.cmake](cmake/settings.cmake)
- [test_runner_lib/include/test_runner/TestOutputSpec.h](test_runner_lib/include/test_runner/TestOutputSpec.h)
- [tests/AArch64/CMakeLists.txt](tests/AArch64/CMakeLists.txt)
- [tests/X86/CMakeLists.txt](tests/X86/CMakeLists.txt)

</details>



## Purpose and Scope

This document details Remill's bitcode compilation system, which compiles instruction semantics (written in C++) into LLVM bitcode files. These pre-compiled semantics are loaded during the lifting process and used to generate lifted code. This system is defined primarily in [cmake/BCCompiler.cmake]() and is a critical component of Remill's build process.

For information about the overall build system and dependency management, see [CMake Configuration](#7.1) and [Dependency Management](#7.2). For details on how semantics are defined using `DEF_SEM` macros, see [Instruction Semantics](#4).

---

## Overview of the Bitcode Compilation System

Remill's bitcode compilation system serves a specialized purpose: it compiles instruction semantics implementations into LLVM bitcode that can be loaded and used during the lifting process. Unlike normal compilation that produces native machine code, this system produces LLVM intermediate representation (IR) in bitcode format.

The system consists of:
- **Compiler Detection**: Finding a suitable clang++ compiler that can emit LLVM bitcode
- **The `add_runtime()` Function**: A CMake function that orchestrates bitcode compilation
- **Compilation Pipeline**: Individual .cpp files → .bc objects → linked runtime.bc
- **Architecture-Specific Targeting**: Cross-compilation for different target architectures

**Sources**: [cmake/BCCompiler.cmake:1-230]()

---

## Compiler Detection and Configuration

### Compiler Discovery

The BCCompiler system first locates a suitable compiler by finding the `llvm-link` tool and then searching for `clang++` or `clang` in the same directory:

```mermaid
flowchart TD
    A["get_target_property(llvm-link)"] --> B["Extract directory path"]
    B --> C["find_program(clang++ or clang)"]
    C --> D["Test compiler with -emit-llvm"]
    D --> E{"Can emit<br/>bitcode?"}
    E -->|Yes| F["Set CMAKE_BC_COMPILER"]
    E -->|No| G["FATAL_ERROR"]
    F --> H["Set CMAKE_BC_LINKER"]
```

The validation test compiles a simple C++ program with `-emit-llvm` to ensure the compiler can produce bitcode [cmake/BCCompiler.cmake:34-50]().

### Compiler Flags

The `DEFAULT_BC_COMPILER_FLAGS` define a strict compilation environment suitable for cross-compiled, freestanding semantics code:

| Flag Category | Flags | Purpose |
|---------------|-------|---------|
| **LLVM Output** | `-emit-llvm` | Generate LLVM bitcode instead of native code |
| **Sysroot** | `--sysroot=${BC_SYSROOT}`, `-nostdinc++` | Use minimal fake sysroot, avoid host headers |
| **Warnings** | `-Wall`, `-Wshadow`, `-Wconversion`, etc. | Strict warning configuration |
| **Freestanding** | `-ffreestanding`, `-fno-common`, `-fno-builtin` | No standard library dependencies |
| **No Runtime Features** | `-fno-exceptions`, `-fno-rtti`, `-fno-asynchronous-unwind-tables` | Minimize runtime requirements |
| **Optimization Control** | `-fno-vectorize`, `-fno-slp-vectorize` | Prevent automatic vectorization |
| **Language Standard** | `-std=c++17` | C++17 language features |

The fake sysroot at [include/remill/Arch/Runtime/sysroot]() contains minimal headers required to build semantics without depending on the host system's standard library [cmake/BCCompiler.cmake:5-24]().

**Sources**: [cmake/BCCompiler.cmake:5-24]()

---

## The add_runtime() Function

The `add_runtime()` function is the primary interface for compiling semantics into bitcode. It accepts multiple parameters and orchestrates the entire compilation and linking process.

### Function Signature

```
add_runtime(target_name 
    SOURCES <src1 src2 ...>
    ADDRESS_SIZE <32|64>
    ARCH <x86|aarch64|arm|ppc>
    DEFINITIONS <def1 def2 ...>
    BCFLAGS <flag1 flag2 ...>
    LINKERFLAGS <flag1 flag2 ...>
    INCLUDEDIRECTORIES <path1 path2 ...>
    INSTALLDESTINATION <path>
    DEPENDENCIES <dep1 dep2 ...>
)
```

**Sources**: [cmake/BCCompiler.cmake:56-58]()

### Parameter Processing

The function uses a state machine to parse parameters:

```mermaid
flowchart LR
    A["Parse parameter"] --> B{"Keyword?"}
    B -->|SOURCES| C["Switch to SOURCES state"]
    B -->|ADDRESS_SIZE| D["Switch to ADDRESS_SIZE state"]
    B -->|ARCH| E["Switch to ARCH state"]
    B -->|DEFINITIONS| F["Switch to DEFINITIONS state"]
    B -->|Value| G["Append to current state list"]
    C --> A
    D --> A
    E --> A
    F --> A
    G --> A
```

**Sources**: [cmake/BCCompiler.cmake:70-151]()

### Compilation Workflow

```mermaid
sequenceDiagram
    participant CMake
    participant add_runtime
    participant Clang as CMAKE_BC_COMPILER
    participant Link as CMAKE_BC_LINKER
    participant Output as "runtime.bc"

    CMake->>add_runtime: Call with parameters
    add_runtime->>add_runtime: Append HyperCall.cpp to sources
    
    loop For each source file
        add_runtime->>Clang: add_custom_command(compile to .bc)
        Note over Clang: Target: arch-none-elf<br/>Flags: DEFAULT_BC_COMPILER_FLAGS<br/>Define: ADDRESS_SIZE_BITS
        Clang-->>add_runtime: source.cpp.bc
    end
    
    add_runtime->>Link: add_custom_command(link .bc files)
    Note over Link: llvm-link --suppress-warnings
    Link-->>Output: linked runtime.bc
    
    add_runtime->>CMake: add_custom_target(ALL)
    add_runtime->>CMake: install(FILES runtime.bc)
```

**Sources**: [cmake/BCCompiler.cmake:162-229]()

---

## Compilation Process Details

### Per-File Compilation

Each source file is compiled to an individual `.bc` file using a custom command. The command includes:

1. **Target Triple**: Architecture-specific targeting using `-target arch-none-elf` (or `arm-none-eabihf` for ARM32) [cmake/BCCompiler.cmake:186-191]()
2. **Address Size Definition**: `-DADDRESS_SIZE_BITS=32` or `64` [cmake/BCCompiler.cmake:194]()
3. **Include Directories**: Project-specific includes [cmake/BCCompiler.cmake:194]()
4. **Custom Definitions and Flags**: Additional user-specified flags [cmake/BCCompiler.cmake:194]()

```mermaid
flowchart TB
    subgraph "Source File Compilation"
        SRC["Source File<br/>(e.g., BINARY.cpp)"]
        
        COMPILE["Clang++ Command"]
        
        PARAMS["Compilation Parameters"]
        TARGET["-target arch-none-elf"]
        ADDRSIZE["-DADDRESS_SIZE_BITS=N"]
        INCLUDES["-I include directories"]
        FLAGS["DEFAULT_BC_COMPILER_FLAGS"]
        USERFLAGS["User BC flags"]
        
        BC["Object File<br/>(BINARY.cpp.bc)"]
    end
    
    SRC --> COMPILE
    TARGET --> COMPILE
    ADDRSIZE --> COMPILE
    INCLUDES --> COMPILE
    FLAGS --> COMPILE
    USERFLAGS --> COMPILE
    COMPILE --> BC
```

**Sources**: [cmake/BCCompiler.cmake:193-204]()

### HyperCall Integration

The function automatically appends `HyperCall.cpp` to the source list, ensuring that hypercall intrinsics are included in every runtime:

```cpp
set(hyper_call_source "${REMILL_LIB_DIR}/Arch/Runtime/HyperCall.cpp")
list(APPEND source_file_list ${hyper_call_source})
```

**Sources**: [cmake/BCCompiler.cmake:162-163]()

### Linking Phase

After all individual `.bc` files are compiled, `llvm-link` combines them into a single bitcode file:

- **Input**: All individual `.bc` object files
- **Output**: Single `target_name.bc` file
- **Flags**: `--suppress-warnings` to reduce noise from cross-compiled bitcode [cmake/BCCompiler.cmake:206-217]()

The linker suppresses warnings because it's linking cross-compiled bitcode files (compiled for the target architecture) with host-compiled bitcode, which naturally produces warnings.

**Sources**: [cmake/BCCompiler.cmake:206-217]()

---

## Architecture-Specific Compilation

### Target Triple Selection

Different architectures require different target triples:

| Architecture | Target Triple | Special Notes |
|--------------|---------------|---------------|
| `x86` | `x86-none-elf` | 32-bit x86 |
| `amd64` | `amd64-none-elf` | 64-bit x86 |
| `aarch64` | `aarch64-none-elf` | 64-bit ARM |
| `arm` | `arm-none-eabihf` | 32-bit ARM with hard float ABI |
| `ppc` | `ppc-none-elf` | PowerPC |

The ARM32 architecture uses `eabihf` (Embedded ABI Hard Float) instead of `elf` to specify the hard float calling convention [cmake/BCCompiler.cmake:186-191]().

```mermaid
flowchart TD
    ARCH{"Architecture<br/>parameter"}
    
    ARCH -->|"arm"| ARM["Target: arm-none-eabihf<br/>(Hard Float ABI)"]
    ARCH -->|"x86, amd64,<br/>aarch64, ppc"| OTHER["Target: arch-none-elf<br/>(Generic ELF)"]
    
    ARM --> COMPILE["Compilation Command"]
    OTHER --> COMPILE
    
    COMPILE --> BC["Architecture-specific<br/>runtime.bc"]
```

**Sources**: [cmake/BCCompiler.cmake:186-191]()

---

## Integration with Testing Framework

The testing framework uses bitcode compilation in a unique workflow: tests are lifted to bitcode, then that bitcode is compiled back to assembly for execution alongside native code.

### X86 Test Compilation Workflow

```mermaid
flowchart TB
    subgraph "Test Definition"
        TESTS_S["Tests.S<br/>(Assembly test cases)"]
        LIFT_CPP["Lift.cpp<br/>(Test lifter)"]
    end
    
    subgraph "Lift Executable"
        LIFT_EXE["lift-{arch}-tests<br/>(Executable)"]
    end
    
    subgraph "Bitcode Generation"
        TESTS_BC["tests_{arch}.bc<br/>(Lifted bitcode)"]
    end
    
    subgraph "Assembly Generation"
        TESTS_ASM["tests_{arch}.S<br/>(Compiled assembly)"]
    end
    
    subgraph "Run Executable"
        RUN_CPP["Run.cpp<br/>(Test runner)"]
        RUN_EXE["run-{arch}-tests<br/>(Final test executable)"]
    end
    
    TESTS_S --> LIFT_EXE
    LIFT_CPP --> LIFT_EXE
    
    LIFT_EXE -->|"--arch {arch}<br/>--bc_out"| TESTS_BC
    
    TESTS_BC -->|"clang++ -S -O0"| TESTS_ASM
    
    TESTS_S --> RUN_EXE
    TESTS_ASM --> RUN_EXE
    RUN_CPP --> RUN_EXE
```

**Sources**: [tests/X86/CMakeLists.txt:18-75](), [tests/AArch64/CMakeLists.txt:21-82]()

### Test Compilation Commands

For X86 tests:

```cmake
add_custom_command(
  OUTPUT tests_${name}.bc
  COMMAND lift-${name}-tests --arch ${name} --bc_out tests_${name}.bc
  DEPENDS semantics
)

add_custom_command(
  OUTPUT tests_${name}.S
  COMMAND ${CMAKE_BC_COMPILER} -Wno-override-module -S -O0 -g0 
          -c tests_${name}.bc -o tests_${name}.S
  DEPENDS tests_${name}.bc
)
```

The bitcode compiler (`CMAKE_BC_COMPILER`) is reused to compile the lifted bitcode back to assembly with minimal optimization (`-O0`) and no debug info (`-g0`) [tests/X86/CMakeLists.txt:47-57]().

### AArch64 Test Compilation

The AArch64 tests follow a similar pattern with architecture-specific optimization levels:

```cmake
add_custom_command(
  OUTPUT tests_aarch64.S
  COMMAND ${CMAKE_BC_COMPILER}
  -Wno-override-module
  -S -O1 -g0
  -c tests_aarch64.bc
  -o tests_aarch64.S
  DEPENDS tests_aarch64.bc
)
```

Note that AArch64 uses `-O1` instead of `-O0`, providing some optimization while maintaining readability [tests/AArch64/CMakeLists.txt:59-67]().

**Sources**: [tests/X86/CMakeLists.txt:47-57](), [tests/AArch64/CMakeLists.txt:53-67]()

---

## Technical Configuration Details

### Fake Sysroot

The `BC_SYSROOT` at [include/remill/Arch/Runtime/sysroot]() provides a minimal environment for compiling semantics without host system dependencies. This includes:

- Minimal C++ headers (e.g., `cstdint`, `type_traits`)
- Architecture-specific intrinsics
- No standard library implementations

This approach ensures semantics are truly freestanding and can be compiled for any target architecture [cmake/BCCompiler.cmake:5-6]().

### Windows-Specific Configuration

On Windows, an additional flag is added to allow compiler/STL version mismatches:

```cmake
if(WIN32)
  set(additional_windows_settings "-D_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH")
endif()
```

This is necessary because Remill uses two different compilers: the LLVM platform toolset and a separate compiler from the cxx-common tarball for bitcode generation [cmake/BCCompiler.cmake:177-184]().

### Build Artifact Tracking

The system maintains build commands in text files for debugging:

```cmake
file(WRITE "${CMAKE_BINARY_DIR}/runtimes/${target_name}.txt" "${BUILD_COMMANDS}")
```

This creates a `.txt` file containing the exact compilation and linking commands used to build each runtime, useful for troubleshooting compilation issues [cmake/BCCompiler.cmake:219]().

**Sources**: [cmake/BCCompiler.cmake:177-219]()

---

## Installation and Deployment

### Runtime Installation

When `REMILL_ENABLE_INSTALL_TARGET` is enabled, compiled bitcode runtimes are installed to the specified destination:

```cmake
if(REMILL_ENABLE_INSTALL_TARGET)
  if(DEFINED install_destination)
    install(FILES "${absolute_target_path}" DESTINATION "${install_destination}")
  endif()
endif()
```

Typically, runtimes are installed to versioned paths like:
- `share/remill/{LLVM_VERSION}/semantics/runtime_amd64.bc`
- `share/remill/{LLVM_VERSION}/semantics/runtime_aarch64.bc`

This versioning allows multiple LLVM versions to coexist on the same system [cmake/BCCompiler.cmake:225-229]().

### Dependency Management

The `add_runtime()` function respects custom dependencies via the `DEPENDENCIES` parameter. This ensures that if semantics depend on generated headers or other build artifacts, those are built first [cmake/BCCompiler.cmake:145-146](), [cmake/BCCompiler.cmake:173-175]().

**Sources**: [cmake/BCCompiler.cmake:225-229]()

---

## Summary

The bitcode compilation system is a critical component of Remill's architecture, enabling:

1. **Pre-compilation of Semantics**: Instruction semantics are compiled once to bitcode during build time
2. **Cross-Architecture Support**: Target-specific compilation using appropriate target triples
3. **Freestanding Environment**: No dependencies on host system libraries
4. **Testing Integration**: Lifted code can be compiled back to assembly for validation
5. **Flexible Deployment**: Versioned installation supports multiple LLVM versions

The `add_runtime()` function provides a clean interface for defining architecture-specific runtimes, while the underlying system handles the complexities of cross-compilation, linking, and installation.

**Sources**: [cmake/BCCompiler.cmake:1-230]()

---

# Page: Docker and CI/CD

# Docker and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [scripts/build.sh](scripts/build.sh)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



## Purpose and Scope

This page documents Remill's Docker containerization infrastructure and continuous integration/continuous deployment (CI/CD) processes. It covers the multi-stage Docker build system, container usage, and automated testing workflows. For information about the underlying CMake build system, see [CMake Configuration](#7.1). For dependency management details, see [Dependency Management](#7.2).

## Docker Build System

### Multi-Stage Build Architecture

Remill uses a multi-stage Docker build to minimize final image size while maintaining all necessary build-time dependencies. The build is structured into four stages, each serving a specific purpose.

**Docker Build Pipeline**

```mermaid
graph TB
    subgraph "Stage 1: base"
        BASE["ubuntu:22.04<br/>Base Image"]
        BASE_RUNTIME["Runtime Dependencies"]
    end
    
    subgraph "Stage 2: deps"
        VCPKG_BUILDER["ghcr.io/lifting-bits/cxx-common/<br/>vcpkg-builder-ubuntu-v2:22.04"]
        BUILD_DEPS["Build Dependencies:<br/>python3, ninja-build, ccache,<br/>gcc-multilib, etc."]
    end
    
    subgraph "Stage 3: build"
        SOURCE_COPY["COPY Source Code"]
        BUILD_SCRIPT["scripts/build.sh<br/>--llvm-version<br/>--prefix /opt/trailofbits<br/>--disable-package"]
        TEST_DEPS["cmake --build test_dependencies"]
        RUN_TESTS["CTEST_OUTPUT_ON_FAILURE=1<br/>cmake --build test"]
        INSTALL["cmake --build install"]
    end
    
    subgraph "Stage 4: install"
        COPY_INSTALL["COPY --from=build<br/>/opt/trailofbits"]
        ENTRYPOINT["ENTRYPOINT<br/>docker-lifter-entrypoint.sh"]
        FINAL_IMAGE["Minimal Runtime Image"]
    end
    
    BASE --> BASE_RUNTIME
    BASE_RUNTIME --> VCPKG_BUILDER
    VCPKG_BUILDER --> BUILD_DEPS
    
    BUILD_DEPS --> SOURCE_COPY
    SOURCE_COPY --> BUILD_SCRIPT
    BUILD_SCRIPT --> TEST_DEPS
    TEST_DEPS --> RUN_TESTS
    RUN_TESTS --> INSTALL
    
    INSTALL --> COPY_INSTALL
    COPY_INSTALL --> ENTRYPOINT
    ENTRYPOINT --> FINAL_IMAGE
```

**Sources:** [Dockerfile:1-57]()

The Docker build accepts several build arguments that configure the image:

| Build Argument | Default Value | Purpose |
|----------------|---------------|---------|
| `LLVM_VERSION` | `17` | LLVM version to build against |
| `UBUNTU_VERSION` | `22.04` | Ubuntu base image version |
| `DISTRO_BASE` | `ubuntu22.04` | Distribution identifier |
| `BUILD_BASE` | `ubuntu:22.04` | Base image for build |
| `LIBRARIES` | `/opt/trailofbits` | Installation prefix |

**Sources:** [Dockerfile:1-6]()

### Stage 1: Base Runtime Image

The `base` stage uses a minimal Ubuntu image for runtime dependencies. This stage is kept minimal as it forms the foundation of the final image.

**Sources:** [Dockerfile:10]()

### Stage 2: Dependencies Stage

The `deps` stage extends the `cxx-common/vcpkg-builder-ubuntu-v2` image, which provides pre-built vcpkg dependencies including LLVM, XED, gflags, glog, and googletest. Additional build tools are installed:

```
python3, python3-pip, ninja-build, ccache, 
gcc-multilib, g++-multilib (x86_64 only),
build-essential, wget, curl, git, rpm, pixz
```

**Sources:** [Dockerfile:15-23]()

Architecture-specific packages are conditionally installed on x86_64 hosts to support 32-bit builds:

```bash
if [ "$(uname -m)" = "x86_64" ]; then 
    dpkg --add-architecture i386
    apt-get install -qqy gcc-multilib g++-multilib zlib1g-dev:i386
fi
```

**Sources:** [Dockerfile:22]()

### Stage 3: Build Stage

The build stage performs the complete compilation, testing, and installation process.

**Build Stage Flow**

```mermaid
sequenceDiagram
    participant Docker
    participant BuildScript as scripts/build.sh
    participant CMake
    participant CTest
    participant Install
    
    Docker->>Docker: COPY source code to /remill
    Docker->>Docker: Configure git user for build
    Docker->>BuildScript: Execute with args:<br/>--llvm-version<br/>--prefix /opt/trailofbits<br/>--extra-cmake-args<br/>--disable-package
    
    BuildScript->>CMake: Configure build
    BuildScript->>CMake: Build all targets
    
    Docker->>CMake: Build test_dependencies target
    Docker->>CTest: CTEST_OUTPUT_ON_FAILURE=1
    
    alt Architecture is x86_64
        CTest->>CTest: Run full test suite
    else Architecture is not x86_64
        CTest->>CTest: Skip tests (tests only pass on x86_64)
    end
    
    Docker->>Install: cmake --build install
    Install->>Install: Install to /opt/trailofbits
```

**Sources:** [Dockerfile:26-46]()

The build stage executes several key operations:

1. **Git Configuration**: Sets up git user for any build-time operations
   - [Dockerfile:32]()

2. **Build Script Execution**: Calls `scripts/build.sh` with specific arguments:
   - `--llvm-version ${LLVM_VERSION}`: Specifies LLVM version
   - `--prefix /opt/trailofbits`: Sets installation directory
   - `--extra-cmake-args "-DCMAKE_BUILD_TYPE=Release"`: Release build configuration
   - `--disable-package`: Skip package generation
   - [Dockerfile:34-38]()

3. **Python Tool Installation**: Installs the diff_tester_export_insns utility
   - [Dockerfile:40]()

4. **Test Execution**: Runs the test suite with conditional logic:
   ```bash
   cmake --build . --target test_dependencies
   CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --target test || [ "$(uname -m)" != "x86_64" ]
   ```
   Tests only pass on x86_64 architecture at time of writing.
   - [Dockerfile:43-45]()

5. **Installation**: Installs to `/opt/trailofbits`
   - [Dockerfile:46]()

### Stage 4: Installation Image

The final stage creates a minimal runtime image by copying only the installed files from the build stage.

**Installation Stage Components**

```mermaid
graph LR
    BUILD_STAGE["build stage<br/>/opt/trailofbits"]
    ENTRYPOINT_SCRIPT["scripts/<br/>docker-lifter-entrypoint.sh"]
    
    INSTALL_IMAGE["install stage<br/>FROM base"]
    
    OPT_DIR["/opt/trailofbits<br/>(binaries, libraries, semantics)"]
    ENTRYPOINT_COPY["/opt/trailofbits/<br/>docker-lifter-entrypoint.sh"]
    
    ENV_VARS["ENV Variables:<br/>LLVM_VERSION=llvm17<br/>PATH=/opt/trailofbits/bin"]
    
    BUILD_STAGE --> INSTALL_IMAGE
    ENTRYPOINT_SCRIPT --> INSTALL_IMAGE
    
    INSTALL_IMAGE --> OPT_DIR
    INSTALL_IMAGE --> ENTRYPOINT_COPY
    INSTALL_IMAGE --> ENV_VARS
    
    ENTRYPOINT_COPY --> FINAL_ENTRYPOINT["ENTRYPOINT<br/>docker-lifter-entrypoint.sh"]
```

**Sources:** [Dockerfile:49-56]()

The installation image:
- Copies the entire `/opt/trailofbits` directory from the build stage
- Includes the `docker-lifter-entrypoint.sh` script
- Sets environment variables:
  - `LLVM_VERSION=llvm${LLVM_VERSION}`
  - `PATH=/opt/trailofbits/bin`
- Configures the entrypoint script

**Sources:** [Dockerfile:52-56]()

## Docker Entrypoint

The Docker image uses a shell script entrypoint that routes to the appropriate `remill-lift` binary based on LLVM version.

**Entrypoint Routing Logic**

```mermaid
graph TB
    DOCKER_RUN["docker run<br/>remill:latest<br/>args..."]
    ENTRYPOINT["docker-lifter-entrypoint.sh"]
    CHECK_VERSION["Check LLVM_VERSION<br/>environment variable"]
    
    LLVM17["llvm17*"]
    UNKNOWN["Unknown version"]
    
    LIFT17["remill-lift-17 args"]
    ERROR["echo 'Unknown LLVM version'<br/>exit 1"]
    
    DOCKER_RUN --> ENTRYPOINT
    ENTRYPOINT --> CHECK_VERSION
    CHECK_VERSION --> LLVM17
    CHECK_VERSION --> UNKNOWN
    
    LLVM17 --> LIFT17
    UNKNOWN --> ERROR
```

**Sources:** [scripts/docker-lifter-entrypoint.sh:1-17]()

The entrypoint script implementation:

```bash
V=""
case ${LLVM_VERSION} in
  llvm17*)
    V=17
  ;;
  *)
    echo "Unknown LLVM version: ${LLVM_VERSION}"
    exit 1
  ;;
esac

remill-lift-${V} "$@"
```

This design allows the same Docker image to support multiple LLVM versions by simply changing the `LLVM_VERSION` environment variable.

**Sources:** [scripts/docker-lifter-entrypoint.sh:5-16]()

## Build Script Integration

The Docker build leverages `scripts/build.sh`, which provides a unified build interface for both Docker and local builds.

**Build Script Capabilities**

| Feature | Description | Docker Usage |
|---------|-------------|--------------|
| Library Download | Downloads pre-built vcpkg libraries from cxx-common releases | Not used (deps in image) |
| OS Detection | Detects Ubuntu/Debian/Arch/Kali | Used for library selection |
| Architecture Detection | Detects x86_64/aarch64 | Used for library selection |
| LLVM Version Selection | Supports LLVM 15, 16, 17 | Set via `--llvm-version` |
| Build Configuration | Configures CMake with vcpkg toolchain | Used in Docker build |
| Parallel Build | Uses all available CPU cores | Used in Docker build |
| Package Generation | Creates DEB/RPM packages | Disabled via `--disable-package` |

**Sources:** [scripts/build.sh:1-467]()

### Build Script Architecture Detection

The script detects system architecture and maps it to vcpkg triplets:

```bash
function GetArchVersion() {
  local version="$(uname -m)"
  case "${version}" in
    x86_64|x86-64)
      ARCH_VERSION=amd64
      return 0 ;;
    arm64|aarch64)
      ARCH_VERSION=arm64
      return 0 ;;
    *)
      echo "[x] ${version} architecture is not supported."
      return 1 ;;
  esac
}
```

**Sources:** [scripts/build.sh:63-86]()

The architecture is then converted to vcpkg triplet format:

```bash
VCPKG_TARGET_ARCH="${ARCH_VERSION}"
if [[ "${VCPKG_TARGET_ARCH}" == "amd64" ]]; then
  VCPKG_TARGET_ARCH="x64"
fi
```

**Sources:** [scripts/build.sh:196-199]()

### LLVM Version Management

The build script supports multiple LLVM versions through the `GetLLVMVersion` function:

```bash
function GetLLVMVersion() {
  case ${1} in
    15) LLVM_VERSION=llvm-15; return 0 ;;
    16) LLVM_VERSION=llvm-16; return 0 ;;
    17) LLVM_VERSION=llvm-17; return 0 ;;
    *)
      echo "[x] Unknown or unsupported LLVM version ${1}."
      return 1 ;;
  esac
}
```

**Sources:** [scripts/build.sh:305-327]()

## Continuous Integration

Remill uses GitHub Actions for continuous integration, as indicated by the build status badge in the README:

```markdown
[![Build Status](https://img.shields.io/github/actions/workflow/status/lifting-bits/remill/.github/workflows/build.yml)](https://github.com/lifting-bits/remill/actions/workflows/build.yml)
```

**Sources:** [README.md:13]()

### CI/CD Workflow Structure

While the workflow file is not included in the provided sources, the build script and Docker configuration reveal the CI/CD process:

**CI/CD Pipeline**

```mermaid
graph TB
    subgraph "GitHub Actions Trigger"
        PUSH["Push/PR to main"]
        MANUAL["Manual workflow dispatch"]
    end
    
    subgraph "Build Matrix"
        UBUNTU["Ubuntu 22.04<br/>x86_64, aarch64"]
        MACOS["macOS 12/13<br/>x86_64, arm64"]
        LLVM_VERSIONS["LLVM 15, 16, 17"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["Checkout code"]
        DEPS["Download/build dependencies"]
        CONFIGURE["CMake configure"]
        BUILD["CMake build"]
        TEST["Run test suite"]
        PACKAGE["Create packages"]
    end
    
    subgraph "Artifacts"
        DEB["DEB packages"]
        RPM["RPM packages"]
        DOCKER_IMG["Docker image"]
    end
    
    PUSH --> UBUNTU
    PUSH --> MACOS
    MANUAL --> UBUNTU
    MANUAL --> MACOS
    
    UBUNTU --> LLVM_VERSIONS
    MACOS --> LLVM_VERSIONS
    
    LLVM_VERSIONS --> CHECKOUT
    CHECKOUT --> DEPS
    DEPS --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> TEST
    TEST --> PACKAGE
    
    PACKAGE --> DEB
    PACKAGE --> RPM
    PACKAGE --> DOCKER_IMG
```

**Sources:** [README.md:13](), [scripts/build.sh:273-301]()

### Test Execution in CI

The Docker build demonstrates the testing strategy used in CI:

1. **Test Dependency Building**: Build all test prerequisites
   ```bash
   cmake --build . --target test_dependencies -- -j $(nproc)
   ```

2. **Test Execution with Output**: Run tests with full output on failure
   ```bash
   CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --verbose --target test -- -j $(nproc)
   ```

3. **Architecture-Specific Logic**: Skip tests on non-x86_64 platforms
   ```bash
   || [ "$(uname -m)" != "x86_64" ]
   ```

**Sources:** [Dockerfile:43-45]()

## Build Optimization

### ccache Integration

Remill integrates ccache to accelerate rebuilds by caching compilation results. This is particularly valuable in CI/CD environments where similar code is built repeatedly.

**ccache Configuration**

```mermaid
graph TB
    CMAKE["CMakeLists.txt"]
    CCACHE_MODULE["cmake/ccache.cmake"]
    
    FIND["find_program(ccache_path ccache)"]
    CHECK{"ccache found?"}
    
    SET_LAUNCHER["set CMAKE_C_COMPILER_LAUNCHER<br/>set CMAKE_CXX_COMPILER_LAUNCHER"]
    CONFIGURE_DIR["CCACHE_DIR env or<br/>$HOME/.ccache"]
    SKIP["Skip ccache integration"]
    
    CMAKE --> CCACHE_MODULE
    CCACHE_MODULE --> FIND
    FIND --> CHECK
    
    CHECK -->|Yes| SET_LAUNCHER
    CHECK -->|No| SKIP
    
    SET_LAUNCHER --> CONFIGURE_DIR
```

**Sources:** [cmake/ccache.cmake:1-29]()

The ccache integration logic:

```cmake
find_program(ccache_path ccache)
if("${ccache_path}" STREQUAL "ccache_path-NOTFOUND")
  message(STATUS "ccache: Not found")
else()
  set(CMAKE_C_COMPILER_LAUNCHER "${ccache_path}")
  set(CMAKE_CXX_COMPILER_LAUNCHER "${ccache_path}")
  
  set(ccache_dir "$ENV{CCACHE_DIR}")
  if("${ccache_dir}" STREQUAL "")
    set(ccache_dir "$ENV{HOME}/.ccache")
  endif()
  
  message(STATUS "ccache: enabled with '${ccache_path}'. Cache folder: '${ccache_dir}'")
endif()
```

**Sources:** [cmake/ccache.cmake:15-28]()

### Docker Build Cache Optimization

The Dockerfile is structured to maximize Docker layer caching:

1. **Base images are specified first**: Rarely change
2. **Dependencies installed in separate stage**: Cached unless dependency list changes
3. **Source code copied late**: Only invalidates later layers
4. **Multi-stage build**: Final image only contains runtime files

**Sources:** [Dockerfile:1-57]()

## Docker Usage Examples

### Building the Docker Image

```bash
# Build with default LLVM 17
docker build -t remill:latest .

# Build with specific LLVM version
docker build --build-arg LLVM_VERSION=16 -t remill:llvm16 .

# Build with different Ubuntu version
docker build --build-arg UBUNTU_VERSION=22.04 -t remill:ubuntu22.04 .
```

### Running the Container

```bash
# Lift raw bytes
docker run remill:latest \
  --arch amd64 \
  --bytes 48c7c03a000000c3

# Lift with input/output files (requires volume mount)
docker run -v $(pwd):/data remill:latest \
  --arch amd64 \
  --ir_out /data/output.bc \
  --bytes_file /data/input.bin
```

### Interactive Container Access

```bash
# Start interactive shell
docker run -it --entrypoint /bin/bash remill:latest

# Access remill-lift directly
docker run -it remill:latest --help
```

## Platform Support Matrix

Remill's Docker and CI/CD system supports the following configurations:

| Platform | Architecture | LLVM Versions | Status |
|----------|--------------|---------------|--------|
| Ubuntu 22.04 | x86_64 | 15, 16, 17 | Full support with tests |
| Ubuntu 22.04 | aarch64 | 15, 16, 17 | Build only (tests disabled) |
| macOS 12/13 | x86_64 | 15, 16, 17 | Supported via build script |
| macOS 12/13 | arm64 | 15, 16, 17 | Supported via build script |

**Sources:** [README.md:48-52](), [Dockerfile:42-45](), [scripts/build.sh:166-180]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/lift/Lift.cpp](bin/lift/Lift.cpp)
- [docs/ADD_AN_INSTRUCTION.md](docs/ADD_AN_INSTRUCTION.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/INTRINSICS.md](docs/INTRINSICS.md)
- [docs/LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md)
- [docs/OPERATORS.md](docs/OPERATORS.md)
- [docs/README.md](docs/README.md)
- [docs/XED/xed.txt](docs/XED/xed.txt)
- [docs/images/instruction_life_block.png](docs/images/instruction_life_block.png)
- [tests/AArch64/Lift.cpp](tests/AArch64/Lift.cpp)
- [tests/X86/Lift.cpp](tests/X86/Lift.cpp)

</details>



This document covers the command-line tools and utilities provided by Remill for lifting machine code to LLVM bitcode, testing instruction semantics, and developing new instruction support. For information about the core lifting pipeline, see [Instruction Lifting System](#3). For details on testing semantics, see [Testing Framework](#5).

## Overview of Remill Tools

Remill provides several command-line utilities organized by purpose:

| Tool Category | Tools | Purpose |
|--------------|-------|---------|
| **Lifting** | `remill-lift` | Convert machine code bytes to LLVM bitcode |
| **Test Lifting** | `lift-x86-tests`, `lift-aarch64-tests` | Generate bitcode from test definitions |
| **Test Execution** | `run-x86-tests`, `run-aarch64-tests` | Execute and validate lifted code |

```mermaid
graph TB
    subgraph "Production Tools"
        LIFT["remill-lift<br/>Main lifting utility"]
    end
    
    subgraph "Development Tools"
        LIFT_TEST["lift-*-tests<br/>Test lifter"]
        RUN_TEST["run-*-tests<br/>Test runner"]
    end
    
    subgraph "Helper Utilities"
        GENOPMAP["GenOpMap.py<br/>AArch64 code generator"]
        XED["XED tables<br/>X86 reference"]
    end
    
    BYTES["Raw Bytes"] --> LIFT
    LIFT --> BITCODE["LLVM Bitcode"]
    
    TESTS["Test Definitions"] --> LIFT_TEST
    LIFT_TEST --> TEST_BC["Test Bitcode"]
    TEST_BC --> RUN_TEST
    RUN_TEST --> RESULTS["Pass/Fail Results"]
    
    style LIFT fill:#f9f9f9
    style RUN_TEST fill:#f9f9f9
```

**Sources:** [bin/lift/Lift.cpp](), [tests/X86/Lift.cpp](), [tests/AArch64/Lift.cpp]()

## remill-lift Tool

The `remill-lift` tool is Remill's primary command-line interface for lifting raw machine code bytes to LLVM bitcode. It accepts hex-encoded bytes and produces optimized LLVM IR or bitcode.

**Sources:** [bin/lift/Lift.cpp]()

### Command-Line Arguments

#### Required Arguments

- `--bytes` - Hex-encoded byte string to lift (must be even number of nibbles)
- `--arch` - Target architecture: `x86`, `amd64`, `amd64_avx`, `amd64_avx512`, `aarch64`, `aarch32`

#### Address Configuration

- `--address` - Virtual address where bytes are located (default: 0)
- `--entry_address` - Entry point address (default: same as `--address`)
- `--os` - Operating system: `linux`, `macos`, `windows`, `solaris` (default: current OS)

#### Output Configuration

- `--ir_out` - Path for LLVM IR output (human-readable text format)
- `--bc_out` - Path for LLVM bitcode output (binary format)
- `--ir_pre_out` - Path for pre-optimization IR (for debugging)

#### Advanced Options

- `--signature` - Function signature for wrapper generation: `"return_reg(input_reg1, input_reg2, ...)"`
- `--mute_state_escape` - Prevent state pointer escape to enable more aggressive optimizations
- `--symbolic_regs` - Initialize registers with symbolic values for symbolic execution

**Sources:** [bin/lift/Lift.cpp:55-86]()

### Basic Usage Examples

#### Example 1: Simple Instruction Lifting

```bash
# Lift x86-64 mov instruction
remill-lift \
  --arch amd64 \
  --bytes "4889c3" \
  --address 0x400000 \
  --ir_out mov.ll
```

This lifts the instruction `mov rbx, rax` at address 0x400000.

#### Example 2: Lifting Multiple Instructions

```bash
# Lift a basic block
remill-lift \
  --arch amd64 \
  --bytes "b80100000053488b5c2408cd80" \
  --entry_address 0x804b7a3 \
  --ir_out block.ll \
  --bc_out block.bc
```

This lifts the example block from [LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md:8-9)():
```asm
mov eax, 1
push ebx
mov ebx, dword [esp+8]
int 0x80
```

**Sources:** [bin/lift/Lift.cpp:295-326](), [docs/LIFE_OF_AN_INSTRUCTION.md:8-41]()

### Lifting Pipeline Architecture

```mermaid
graph TB
    INPUT["Command-Line Input<br/>--bytes, --arch, etc."]
    UNHEX["UnhexlifyInputBytes()<br/>Parse hex string"]
    ARCH_GET["Arch::Get()<br/>Create architecture"]
    LOAD_SEM["LoadArchSemantics()<br/>Load semantics module"]
    MANAGER["SimpleTraceManager<br/>Memory map & trace management"]
    INTRINSICS["IntrinsicTable<br/>Intrinsic function table"]
    TRACELIFT["TraceLifter::Lift()<br/>Decode and lift instructions"]
    CLEANUP["Cleanup<br/>Remove unused semantics"]
    OPTIMIZE["OptimizeModule()<br/>LLVM optimization passes"]
    TRANSFER["MoveFunctionIntoModule()<br/>Create clean module"]
    WRAPPER["Generate Wrapper<br/>(if --signature provided)"]
    OUTPUT["Output IR/BC Files<br/>StoreModuleToFile()"]
    
    INPUT --> UNHEX
    INPUT --> ARCH_GET
    UNHEX --> MANAGER
    ARCH_GET --> LOAD_SEM
    LOAD_SEM --> INTRINSICS
    LOAD_SEM --> MANAGER
    MANAGER --> TRACELIFT
    INTRINSICS --> TRACELIFT
    TRACELIFT --> CLEANUP
    CLEANUP --> OPTIMIZE
    OPTIMIZE --> TRANSFER
    TRANSFER --> WRAPPER
    WRAPPER --> OUTPUT
    
    style TRACELIFT fill:#f9f9f9
    style OPTIMIZE fill:#f9f9f9
```

**Sources:** [bin/lift/Lift.cpp:295-694]()

### SimpleTraceManager Implementation

The `SimpleTraceManager` class manages the lifting process by providing memory access and trace function management:

```mermaid
graph TB
    MANAGER["SimpleTraceManager"]
    MEMORY["memory<br/>map&lt;uint64_t, uint8_t&gt;"]
    TRACES["traces<br/>map&lt;uint64_t, Function*&gt;"]
    
    MANAGER --> MEMORY
    MANAGER --> TRACES
    
    BYTE_READ["TryReadExecutableByte()<br/>Returns byte at address"]
    SET_TRACE["SetLiftedTraceDefinition()<br/>Store lifted function"]
    GET_DECL["GetLiftedTraceDeclaration()<br/>Get function declaration"]
    GET_DEF["GetLiftedTraceDefinition()<br/>Get or create extern"]
    
    MEMORY --> BYTE_READ
    TRACES --> SET_TRACE
    TRACES --> GET_DECL
    TRACES --> GET_DEF
    
    style MANAGER fill:#f9f9f9
```

Key features [bin/lift/Lift.cpp:128-194]():
- **Entry Point Handling**: Returns `nullptr` for entry address to force lifting
- **External Traces**: Creates declarations for non-entry targets (kept as external calls)
- **Memory Access**: Provides byte-level access via `TryReadExecutableByte()`
- **Trace Tracking**: Maps addresses to lifted `llvm::Function*` objects

**Sources:** [bin/lift/Lift.cpp:128-194]()

### Post-Lifting Cleanup

After lifting, the tool performs several cleanup operations to prepare the module [bin/lift/Lift.cpp:371-427]():

#### 1. Remove Unused Semantics Metadata

```mermaid
graph LR
    MODULE["LLVM Module"]
    COMPILER_USED["llvm.compiler.used<br/>global"]
    ISEL_GLOBALS["ISEL_* globals<br/>semantic function pointers"]
    INTRINSICS_FUNC["__remill_intrinsics<br/>reference function"]
    
    MODULE --> COMPILER_USED
    MODULE --> ISEL_GLOBALS
    MODULE --> INTRINSICS_FUNC
    
    COMPILER_USED -.->|"eraseFromParent()"| REMOVED1[" "]
    ISEL_GLOBALS -.->|"eraseFromParent()"| REMOVED2[" "]
    INTRINSICS_FUNC -.->|"eraseFromParent()"| REMOVED3[" "]
    
    style REMOVED1 fill:#fff,stroke:#fff
    style REMOVED2 fill:#fff,stroke:#fff
    style REMOVED3 fill:#fff,stroke:#fff
```

**Sources:** [bin/lift/Lift.cpp:371-392]()

#### 2. Intrinsic Function Cleanup

The tool sanitizes intrinsic functions [bin/lift/Lift.cpp:394-427]():

- **Replace `__remill_sync_hyper_call`**: Creates declaration-only version to prevent inlining issues
- **Remove `ReadNone` attributes**: Prevents optimizer from making invalid assumptions about intrinsics
- Applies to all functions starting with `__remill_`

**Sources:** [bin/lift/Lift.cpp:394-427]()

#### 3. Optimization

```cpp
remill::OptimizationGuide guide = {};
remill::OptimizeModule(arch, module, manager.traces, guide);
```

Optimization focuses on actually lifted code (functions in `manager.traces`) rather than semantic definitions [bin/lift/Lift.cpp:438-439]().

**Sources:** [bin/lift/Lift.cpp:438-439]()

#### 4. Module Transfer

The tool creates a clean destination module and moves lifted functions [bin/lift/Lift.cpp:444-467]():

- Prepares module with architecture-specific data layout
- Moves only lifted functions (excludes semantic definitions)
- Results in smaller, cleaner module suitable for JIT compilation
- Sets internal linkage and inlining attributes if wrapper will be generated

**Sources:** [bin/lift/Lift.cpp:444-467]()

### Wrapper Function Generation

When `--signature` is provided, `remill-lift` generates a callable wrapper function that provides a clean interface to lifted code.

#### Signature Format

Format: `return_reg(input_reg1, input_reg2, ...)`

Examples:
```bash
# Return RAX, inputs from RDI and RSI
--signature "RAX(RDI, RSI)"

# No return value, inputs from RCX and RDX
--signature "void(RCX, RDX)"

# Memory operand: read from [ESP+8]
--signature "EAX([ESP+8], EBX)"

# Explicit size: 32-bit read from [ESP]
--signature "EAX(32:[ESP], 64:[RBX+16])"
```

Memory operand format [bin/lift/Lift.cpp:239-293]():
- `[REG]` - Memory at register address
- `[REG+offset]` - Memory at register + signed offset (hex with +/- prefix)
- `size:[REG+offset]` - Size in bytes (8, 16, 32, 64) followed by address

**Sources:** [bin/lift/Lift.cpp:239-293](), [bin/lift/Lift.cpp:470-507]()

#### Wrapper Generation Process

```mermaid
graph TB
    PARSE["Parse Signature<br/>Extract return/input regs"]
    FUNC_TYPE["Build Function Type<br/>llvm::FunctionType::get()"]
    CREATE_FUNC["Create Wrapper Function<br/>call_&lt;trace_name&gt;"]
    ALLOC_STATE["Allocate State<br/>ir.CreateAlloca(state_type)"]
    INIT_PC["Store Program Counter<br/>FLAGS_entry_address"]
    SYMBOLIC["Initialize Symbolic Values<br/>__remill_symbolic_* calls"]
    STORE_ARGS["Store Function Args<br/>to State registers"]
    HANDLE_MEM["Handle Memory Args<br/>__remill_write_memory_N"]
    CALL_TRACE["Call Lifted Trace<br/>entry_trace(state, pc, memory)"]
    LOAD_RET["Load Return Register<br/>ir.CreateLoad()"]
    RETURN["Return Value<br/>ir.CreateRet()"]
    
    PARSE --> FUNC_TYPE
    FUNC_TYPE --> CREATE_FUNC
    CREATE_FUNC --> ALLOC_STATE
    ALLOC_STATE --> INIT_PC
    INIT_PC --> SYMBOLIC
    SYMBOLIC --> STORE_ARGS
    STORE_ARGS --> HANDLE_MEM
    HANDLE_MEM --> CALL_TRACE
    CALL_TRACE --> LOAD_RET
    LOAD_RET --> RETURN
    
    style CALL_TRACE fill:#f9f9f9
```

**Sources:** [bin/lift/Lift.cpp:470-676]()

#### Symbolic Register Initialization

When `--symbolic_regs` is enabled, the wrapper calls symbolic functions for each register [bin/lift/Lift.cpp:579-602]():

```cpp
// Example generated calls:
__remill_symbolic_RAX()  // Returns symbolic i64 for RAX
__remill_symbolic_RBX()  // Returns symbolic i64 for RBX
__remill_symbolic_STACK()  // Returns symbolic address for stack pointer
__remill_symbolic_GSBASE()  // Returns symbolic segment base
```

These functions are declared with attributes [bin/lift/Lift.cpp:567-571]():
- `doesNotAccessMemory()` - Pure function
- `doesNotThrow()` - No exceptions
- `willReturn()` - Always returns

This enables symbolic execution engines to hook these functions and return symbolic values.

**Sources:** [bin/lift/Lift.cpp:562-602]()

#### State Escape Optimization

The `--mute_state_escape` flag enables aggressive optimization by preventing the `State*` pointer from escaping [bin/lift/Lift.cpp:655-664]():

```cpp
// Replace state pointer with undef in control-flow intrinsics
MuteStateEscape(&dest_module, "__remill_error");
MuteStateEscape(&dest_module, "__remill_function_call");
MuteStateEscape(&dest_module, "__remill_function_return");
MuteStateEscape(&dest_module, "__remill_jump");
MuteStateEscape(&dest_module, "__remill_missing_block");
```

This allows LLVM's scalar replacement (SROA) and mem2reg passes to eliminate the `State` structure entirely, converting it to SSA registers.

**Note**: This breaks intrinsic implementations, so use only when not implementing helpers.

**Sources:** [bin/lift/Lift.cpp:196-212](), [bin/lift/Lift.cpp:655-664]()

### Address Validation

The tool validates addresses against architecture constraints [bin/lift/Lift.cpp:328-346]():

```cpp
const uint64_t addr_mask = ~0ULL >> (64UL - arch->address_size);

if (FLAGS_address != (FLAGS_address & addr_mask)) {
  std::cerr << "Address does not fit into " << arch->address_size << " bits\n";
  return EXIT_FAILURE;
}
```

Checks performed:
1. `--address` fits in architecture address size (32 or 64 bits)
2. `--entry_address` fits in address space
3. Byte addresses don't overflow when adding offsets

**Sources:** [bin/lift/Lift.cpp:328-346]()

### Tool Output Formats

#### LLVM IR (Text Format)

Generated by `--ir_out`, produces human-readable LLVM assembly:

```llvm
; Function signature: Memory* @sub_400000(State*, i64, Memory*)
define %struct.Memory* @sub_400000(%struct.State* dereferenceable(2688) %state, 
                                    i64 %pc, 
                                    %struct.Memory* %memory) {
  ; Register access via getelementptr
  %1 = getelementptr inbounds %struct.State, %struct.State* %state, i64 0, i32 6, i32 1, i32 0, i32 0
  
  ; Store immediate value
  store i64 42, i64* %1, align 8
  
  ; Return memory pointer
  ret %struct.Memory* %memory
}
```

#### LLVM Bitcode (Binary Format)

Generated by `--bc_out`, compact binary representation suitable for:
- Linking with other LLVM modules
- JIT compilation with LLVM's ORC or MCJIT
- Further optimization passes
- Distribution without source code

#### Pre-Optimization IR

Generated by `--ir_pre_out`, shows IR immediately after lifting [bin/lift/Lift.cpp:430-434]():
- Includes all semantic function calls before inlining
- Shows memory intrinsics explicitly
- Useful for debugging lifting issues
- Demonstrates one-to-one correspondence with instructions

**Sources:** [bin/lift/Lift.cpp:430-434](), [bin/lift/Lift.cpp:680-691]()

## Test Utilities

Remill provides specialized test utilities for validating instruction semantics through dual execution (native vs lifted).

### Test Lifter Architecture

Test lifters are architecture-specific tools that convert test assembly into bitcode:

```mermaid
graph TB
    TEST_S["Tests.S<br/>Assembly test definitions"]
    TEST_TABLE["__test_table<br/>Linker section"]
    TEST_BEGIN["TEST_BEGIN macros<br/>Register tests"]
    
    LIFT_TOOL["lift-*-tests<br/>Test lifter executable"]
    MANAGER["TestTraceManager"]
    MEMORY_MAP["memory map<br/>Test instruction bytes"]
    TRACES_MAP["traces map<br/>Lifted functions"]
    
    ARCH["Arch::Get()"]
    SEMANTICS["LoadArchSemantics()"]
    TRACELIFT["TraceLifter"]
    
    OUTPUT_BC["tests_*.bc<br/>Lifted test bitcode"]
    
    TEST_S --> TEST_TABLE
    TEST_BEGIN --> TEST_TABLE
    TEST_TABLE --> LIFT_TOOL
    
    LIFT_TOOL --> MANAGER
    MANAGER --> MEMORY_MAP
    MANAGER --> TRACES_MAP
    
    LIFT_TOOL --> ARCH
    ARCH --> SEMANTICS
    SEMANTICS --> TRACELIFT
    MANAGER --> TRACELIFT
    
    TRACELIFT --> OUTPUT_BC
    
    style TRACELIFT fill:#f9f9f9
```

**Sources:** [tests/X86/Lift.cpp:102-157](), [tests/AArch64/Lift.cpp:101-156]()

### TestTraceManager Implementation

The `TestTraceManager` provides test-specific memory and trace management [tests/X86/Lift.cpp:63-99]():

```cpp
class TestTraceManager : public remill::TraceManager {
  std::unordered_map<uint64_t, uint8_t> memory;
  std::unordered_map<uint64_t, llvm::Function *> traces;
  
  void SetLiftedTraceDefinition(uint64_t addr, llvm::Function *lifted_func) override;
  llvm::Function *GetLiftedTraceDeclaration(uint64_t addr) override;
  llvm::Function *GetLiftedTraceDefinition(uint64_t addr) override;
  bool TryReadExecutableByte(uint64_t addr, uint8_t *byte) override;
};
```

Key differences from `SimpleTraceManager`:
- Returns same function for both declaration and definition (no external calls)
- Populates memory map from test instruction bytes
- Stores all lifted traces in the same module

**Sources:** [tests/X86/Lift.cpp:63-99](), [tests/AArch64/Lift.cpp:62-98]()

### Test Lifting Process

The test lifter iterates through all tests in the `__test_table` section [tests/X86/Lift.cpp:108-147]():

```cpp
// Iterate through test table
for (auto i = 0U;; ++i) {
  const auto &test = test::__x86_test_table_begin[i];
  if (&test >= &(test::__x86_test_table_end[0])) break;
  
  // Populate memory map with test bytes
  for (auto addr = test->test_begin; addr < test->test_end; ++addr) {
    manager.memory[addr] = *reinterpret_cast<uint8_t *>(addr);
  }
  
  // Lift the test
  if (!trace_lifter.Lift(test->test_begin)) {
    LOG(ERROR) << "Unable to lift test " << test->test_name;
    continue;
  }
  
  // Rename to <test_name>_lifted
  auto lifted_trace = manager.GetLiftedTraceDefinition(test->test_begin);
  lifted_trace->setName(SYMBOL_PREFIX + test->test_name + "_lifted");
}
```

The output bitcode contains all lifted tests as separate functions with standardized names.

**Sources:** [tests/X86/Lift.cpp:108-147](), [tests/AArch64/Lift.cpp:108-146]()

### Test Runner Utilities

For detailed information on test execution and validation, see [Test Execution and State Comparison](#5.3).

The test runner tools (`run-x86-tests`, `run-aarch64-tests`) execute both native and lifted versions of each test and compare results. See [Testing Framework](#5) for complete details.

## Development Workflow Tools

### Building and Running Tests

Build system targets for test development:

```bash
# Build all test dependencies
make test_dependencies

# Run all tests
make test

# Run specific architecture tests
./tests/X86/run-x86-tests
./tests/AArch64/run-aarch64-tests
```

### Rapid Iteration Workflow

When developing new instruction semantics, use this workflow for faster iteration [docs/ADD_AN_INSTRUCTION.md:206-218]():

```bash
#!/bin/bash
# Touch runtime files to force recompilation
touch lib/Arch/AArch64/Runtime/BasicBlock.cpp
touch lib/Arch/AArch64/Runtime/Instructions.cpp

# Remove old test executables
rm -f tests/AArch64/lift-*
rm -f tests/AArch64/run-*

# Rebuild and run tests
make
make test_dependencies
make test
```

This avoids full rebuilds while ensuring test executables are regenerated.

**Sources:** [docs/ADD_AN_INSTRUCTION.md:206-218]()

### Debugging Test Failures with GDB

Set up GDB with state structure aliases [docs/ADD_AN_INSTRUCTION.md:246-266]():

```bash
# Manual GDB setup
gdb ./tests/X86/run-x86-tests
(gdb) set $native = (State *)&gNativeState
(gdb) set $lifted = (State *)&gLiftedState
(gdb) run

# Or automated breakpoint on mismatch
bp_line=$(grep -n "Lifted and native states did not match." tests/X86/Run.cpp | cut -f1 -d:)
gdb ./tests/X86/run-x86-tests \
  -ex "b tests/X86/Run.cpp:$bp_line" \
  -ex "set \$native = (State *)&gNativeState" \
  -ex "set \$lifted = (State *)&gLiftedState" \
  -ex run
```

Then compare register states:

```gdb
(gdb) p/x $native->gpr.rax
$1 = 0x42
(gdb) p/x $lifted->gpr.rax
$2 = 0x0

(gdb) p/x $native->simd.v[3]
# Compare SIMD register contents
```

For complex state structures, copy/paste to [DiffChecker](https://www.diffchecker.com) for visual comparison [docs/ADD_AN_INSTRUCTION.md:296]().

**Sources:** [docs/ADD_AN_INSTRUCTION.md:222-296]()

### Architecture-Specific Development Tools

#### AArch64 Code Generator

`lib/Arch/AArch64/Etc/GenOpMap.py` - Generates instruction extraction and decoding code from ARM XML specifications [docs/ADD_AN_INSTRUCTION.md:184-192]().

Generates:
- `lib/Arch/AArch64/Extract.cpp` - Bit pattern extraction and ISEL selection
- `lib/Arch/AArch64/Decode.cpp` - Operand decoding function skeletons

Developers fill in skeleton functions in `Arch.cpp` to complete instruction support.

**Sources:** [docs/ADD_AN_INSTRUCTION.md:180-192]()

#### X86 Instruction Reference

`docs/XED/xed.txt` - Intel XED instruction tables [docs/ADD_AN_INSTRUCTION.md:14]().

Provides reference information for X86 instruction development:
- Instruction mnemonic and category (determines which file to edit)
- ISEL names (e.g., `AND_GPRv_MEMv`)
- Operand types and access patterns (R, W, RW, IMPLICIT, SUPPRESSED)
- SCALABLE attribute indicating multiple operand sizes

Example XED entry [docs/ADD_AN_INSTRUCTION.md:18-30]():
```text
1191 AND AND_GPRv_MEMv LOGICAL BASE I86 ATTRIBUTES: SCALABLE 
 3
  0 REG0 EXPLICIT RW NT_LOOKUP_FN INVALID GPRV_R
  1 MEM0 EXPLICIT R IMM_CONST INT
  2 REG1 SUPPRESSED W NT_LOOKUP_FN INVALID RFLAGS
```

**Sources:** [docs/ADD_AN_INSTRUCTION.md:12-45]()

## Advanced Usage Patterns

### Pattern 1: Examining Optimization Effects

Compare pre- and post-optimization IR:

```bash
remill-lift \
  --arch amd64 \
  --bytes "b801000000" \
  --ir_pre_out pre.ll \
  --ir_out post.ll
```

`pre.ll` shows full semantic function calls; `post.ll` shows optimized result.

### Pattern 2: Creating JIT-Compilable Functions

Generate a callable function with explicit signature:

```bash
remill-lift \
  --arch amd64 \
  --bytes "4801f8c3" \
  --signature "RAX(RAX,RDI)" \
  --bc_out add_func.bc
```

Link and JIT compile `add_func.bc` with LLVM's ORC or MCJIT:
```cpp
llvm::Function *func = module->getFunction("call_sub_<address>");
// JIT compile func
```

### Pattern 3: Symbolic Execution Preparation

Generate code with symbolic register initialization:

```bash
remill-lift \
  --arch amd64 \
  --bytes "4801f8" \
  --signature "RAX(RAX,RDI)" \
  --symbolic_regs \
  --ir_out symbolic.ll
```

Implement symbolic functions in your execution engine:
```cpp
extern "C" uint64_t __remill_symbolic_RAX() {
  return my_symbolic_engine.create_symbolic_value("RAX", 64);
}
```

### Pattern 4: Aggressive Optimization

Enable maximum optimization by preventing state escape:

```bash
remill-lift \
  --arch amd64 \
  --bytes "4889c348ffc3" \
  --signature "RBX()" \
  --mute_state_escape \
  --ir_out optimized.ll
```

Warning: This breaks control-flow intrinsics, so use only when you don't need them.

**Sources:** [bin/lift/Lift.cpp](), [docs/LIFE_OF_AN_INSTRUCTION.md]()

## Tool Extensibility

### Custom TraceManager

Implement custom trace discovery and memory access by extending `TraceManager`:

```cpp
class CustomTraceManager : public remill::TraceManager {
  std::unique_ptr<MyBinaryLoader> loader;
  
  bool TryReadExecutableByte(uint64_t addr, uint8_t *byte) override {
    // Read from your binary format
    return loader->ReadByte(addr, byte);
  }
  
  llvm::Function *GetLiftedTraceDefinition(uint64_t addr) override {
    // Custom trace discovery logic
    if (is_library_function(addr)) {
      return CreateLibraryStub(addr);
    }
    return nullptr; // Lift normally
  }
};
```

The `SimpleTraceManager` [bin/lift/Lift.cpp:128-194]() demonstrates the minimal implementation.

**Sources:** [bin/lift/Lift.cpp:128-194]()

### Custom Optimization Configuration

Control optimization passes via `OptimizationGuide`:

```cpp
remill::OptimizationGuide guide = {};
guide.slp_vectorize = true;      // Enable SLP vectorization
guide.loop_vectorize = true;     // Enable loop vectorization

remill::OptimizeModule(arch, module, traces, guide);
```

Apply custom passes before or after Remill's optimization.

**Sources:** [bin/lift/Lift.cpp:438-439](), [bin/lift/Lift.cpp:667-675]()

### Custom Intrinsic Implementations

Replace Remill intrinsics with custom implementations:

```cpp
// After lifting, before optimization
auto read_mem = module->getFunction("__remill_read_memory_64");
for (auto user : read_mem->users()) {
  if (auto call = dyn_cast<CallInst>(user)) {
    // Replace with custom implementation
    auto addr = call->getArgOperand(1);
    auto replacement = CreateCustomMemoryRead(addr);
    call->replaceAllUsesWith(replacement);
    call->eraseFromParent();
  }
}
```

This specializes memory model for your use case (e.g., concrete memory, symbolic memory, taint tracking).

**Sources:** [bin/lift/Lift.cpp:394-427]()

## Summary

Remill provides comprehensive tooling for binary lifting and instruction semantic development:

| Capability | Tool | Key Features |
|------------|------|--------------|
| **Production Lifting** | `remill-lift` | Hex bytes → LLVM IR/BC, wrapper generation, optimization |
| **Test Development** | `lift-*-tests` | Assembly tests → bitcode for validation |
| **Test Validation** | `run-*-tests` | Native vs lifted execution comparison |
| **Debug Support** | GDB integration | State comparison, register inspection |
| **Code Generation** | `GenOpMap.py` | Auto-generate AArch64 decoder skeletons |

The tool ecosystem supports:
- Multiple architectures: X86, AMD64 (with AVX variants), AArch64, AArch32
- Multiple output formats: LLVM IR, LLVM bitcode, pre-optimization IR
- Wrapper function generation for testing and JIT compilation
- Symbolic execution preparation
- Custom trace management and intrinsic implementations

For more information:
- Core lifting process: [Instruction Lifting System](#3)
- Instruction semantics: [Instruction Semantics](#4)
- Testing framework: [Testing Framework](#5)
- Development workflow: [Development Workflow](#8.2)

**Sources:** [bin/lift/Lift.cpp](), [tests/X86/Lift.cpp](), [tests/AArch64/Lift.cpp](), [docs/LIFE_OF_AN_INSTRUCTION.md](), [docs/ADD_AN_INSTRUCTION.md](), [docs/CONTRIBUTING.md]()

---

# Page: remill-lift Tool

# Lift Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/lift/Lift.cpp](bin/lift/Lift.cpp)
- [tests/AArch64/Lift.cpp](tests/AArch64/Lift.cpp)
- [tests/X86/Lift.cpp](tests/X86/Lift.cpp)

</details>



## Purpose and Overview

The Lift tool is a command-line utility for translating machine code to LLVM IR (Intermediate Representation) or bitcode. It serves as a practical interface to Remill's binary lifting capabilities, allowing users to convert raw machine code bytes to semantically equivalent LLVM IR. The tool supports multiple architectures including x86, AMD64, AArch64, and others.

For information about related disassembly functionality, see the [Disassembly Tools](#8.2).

Sources: [bin/lift/Lift.cpp:1-16]()

## Command-Line Usage

The Lift tool accepts the following command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--os` | Operating system context (linux, macos, windows, solaris) | System default |
| `--arch` | Architecture (x86, amd64, aarch64, aarch32) | System default |
| `--address` | Virtual address for the code | 0 |
| `--entry_address` | Entry point address | Value of `--address` |
| `--bytes` | Hex-encoded byte string to lift | (Required) |
| `--ir_out` | Output file for LLVM IR | None |
| `--bc_out` | Output file for LLVM bitcode | None |
| `--slice_inputs` | Comma-separated list of input registers for slicing | None |
| `--slice_outputs` | Comma-separated list of output registers for slicing | None |

Example usage:
```
./remill-lift --arch amd64 --os linux --bytes 554889e5c3 --address 0x400000 --ir_out lifted.ll
```

This lifts the x86-64 bytes `554889e5c3` (a simple function prologue and return) to LLVM IR and saves it to `lifted.ll`.

Sources: [bin/lift/Lift.cpp:54-81]()

## Lifting Process

The Lift tool follows a structured process to convert machine code to LLVM IR:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Command Line Arguments"]
        B["Parse Hex Bytes"]
        C["Architecture Selection"]
    end
    
    subgraph "Memory Management"
        D["Map Bytes to Virtual Addresses"]
        E["SimpleTraceManager"]
    end
    
    subgraph "Lifting Process"
        F["TraceLifter"]
        G["Instruction Lifting"]
        H["Semantic Function Execution"]
        I["LLVM IR Generation"]
    end
    
    subgraph "Output Generation"
        J["Move Lifted Code to New Module"]
        K["Optional: Create Slice Function"]
        L["Write Output (IR or Bitcode)"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> F
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    J --> L
```

Sources: [bin/lift/Lift.cpp:222-245](), [bin/lift/Lift.cpp:264-279]()

## Internal Architecture

The Lift tool is built around several key components that work together to perform the binary lifting:

```mermaid
classDiagram
    class "SimpleTraceManager" {
        +Memory& memory
        +traces: map<uint64_t, Function*>
        +SetLiftedTraceDefinition()
        +GetLiftedTraceDeclaration()
        +GetLiftedTraceDefinition()
        +TryReadExecutableByte()
    }
    
    class "TraceLifter" {
        +Lift(entry_address)
    }
    
    class "InstructionLifter" {
        +LiftIntoBlock()
    }
    
    class "Arch" {
        +DefaultLifter()
        +MemoryPointerType()
        +PrepareModuleDataLayout()
    }
    
    "Lift Tool" --> "SimpleTraceManager": uses
    "Lift Tool" --> "TraceLifter": uses
    "TraceLifter" --> "InstructionLifter": uses
    "Lift Tool" --> "Arch": uses
    "SimpleTraceManager" --> "Memory": manages
```

The `SimpleTraceManager` class is a concrete implementation of Remill's `TraceManager` interface, responsible for managing memory and providing access to lifted code traces. It maintains two key data structures:
1. A `memory` map that associates memory addresses with byte values
2. A `traces` map that associates memory addresses with lifted LLVM functions

Sources: [bin/lift/Lift.cpp:124-177]()

## Memory Management

The Lift tool uses a straightforward approach to memory management:

1. It parses the hexadecimal bytes provided via the `--bytes` flag
2. It maps each byte to a virtual address starting from the address specified by `--address`
3. The resulting memory map is used by the `SimpleTraceManager` to provide bytes when requested during the lifting process

```mermaid
flowchart LR
    A["Hex String\n(e.g., '554889e5c3')"] --> B["Unhexlify"]
    B --> C["Memory Map\n(addr → byte)"]
    C --> D["SimpleTraceManager"]
    D --> E["TraceLifter"]
```

The tool performs bounds checking to ensure that the addresses used don't overflow the address space of the target architecture.

Sources: [bin/lift/Lift.cpp:83-122](), [bin/lift/Lift.cpp:248-262]()

## Lifting Execution

The core lifting process is executed by the `TraceLifter` class, which recursively lifts code traces starting from the entry address:

1. `TraceLifter` requests a byte from the `SimpleTraceManager`
2. If the byte exists, it's decoded into an instruction using the appropriate architecture decoder
3. The instruction is lifted to LLVM IR by the architecture's default instruction lifter
4. The lifted code is added to a trace function
5. Control flow is analyzed to discover additional code to lift

After lifting is complete, the module is optimized using Remill's optimization utilities.

Sources: [bin/lift/Lift.cpp:264-284]()

## Output Generation

The Lift tool generates two types of outputs:

1. **LLVM IR**: A human-readable representation of the lifted code
2. **LLVM Bitcode**: A binary representation of the LLVM IR

To minimize the size of the output, the tool:
1. Creates a new, clean LLVM module
2. Moves only the lifted functions from the original module to the new one
3. Writes the new module to the output files

```mermaid
flowchart TD
    A["Original Module\n(with semantics library)"] --> B["Move Lifted Functions"]
    B --> C["New Module\n(only lifted code)"]
    C --> D["Write IR/Bitcode"]
```

Sources: [bin/lift/Lift.cpp:289-314](), [bin/lift/Lift.cpp:442-455]()

## Advanced Feature: Slicing

The Lift tool supports an advanced feature called "slicing" that creates a simplified function interface for the lifted code:

1. Instead of exposing the entire machine state, it creates a function with specific input and output registers
2. Input registers are specified via `--slice_inputs`
3. Output registers are specified via `--slice_outputs`
4. The resulting function is optimized for better readability and performance

```mermaid
flowchart TD
    subgraph "Normal Lifting"
        A["Machine Code"] --> B["Lifted Function"]
        B --> C["Full State Structure"]
    end
    
    subgraph "Slicing"
        D["Machine Code"] --> E["Lifted Function"]
        E --> F["Slice Function"]
        G["Input Registers"] --> F
        F --> H["Output Registers"]
    end
```

This feature is particularly useful when you're only interested in specific register values after code execution, rather than the entire machine state.

Sources: [bin/lift/Lift.cpp:293-440]()

## Example: Creating a Slice

To create a slice that only considers EAX as input and EBX as output:

```
./remill-lift --arch x86 --bytes 89c3c3 --slice_inputs eax --slice_outputs ebx --ir_out slice.ll
```

This would lift the machine code `89c3c3` (which moves EAX to EBX and returns) and create a simplified function with the signature:

```c
memory_pointer_t slice(memory_pointer_t memory, int32_t eax, int32_t *ebx_output);
```

The slice function:
1. Takes the memory pointer and EAX value as inputs
2. Executes the lifted code
3. Stores the final EBX value to the output parameter
4. Returns the updated memory pointer

Sources: [bin/lift/Lift.cpp:331-354](), [bin/lift/Lift.cpp:407-420]()

## Integration with Testing

The Lift tool's functionality is also leveraged in Remill's testing framework:

1. Test files like `tests/X86/Lift.cpp` and `tests/AArch64/Lift.cpp` use similar lifting mechanisms
2. They lift assembly test cases to LLVM IR for verification
3. Instead of lifting hex bytes, they lift actual executable memory from compiled test functions

This integration ensures that Remill's lifting capabilities are thoroughly tested across different architectures.

Sources: [tests/X86/Lift.cpp:100-146](), [tests/AArch64/Lift.cpp:100-146]()

## Limitations

The Lift tool has some limitations to be aware of:

1. It operates on raw bytes without symbolic information, so function boundaries must be determined by the user
2. It doesn't automatically handle indirect jumps or calls to external functions
3. The lifted code operates on Remill's memory model, which is an abstraction of actual system memory
4. For complex code with many external dependencies, additional work is required to create a realistic execution environment

---

# Page: Development Workflow

# Disassembly Tools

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

</details>



## Introduction

This page documents the disassembly tools and components used by Remill to decode machine code instructions. Disassembly is a critical first step in the binary lifting process, as it converts raw machine code bytes into a structured representation that can be processed for translation to LLVM IR. For information about the actual instruction lifting process, see [Instruction Lifting System](#3).

Sources: docs/images/instruction_lifting_process.png

## Disassembly in the Remill Architecture

Disassembly in Remill sits between the raw machine code input and the instruction lifting process. It serves as the bridge that converts binary bytes into structured instruction representations that can be processed by the lifters.

```mermaid
flowchart LR
    subgraph "Input"
        MachineCode["Raw Machine Code"]
        Addr["Instruction Address"]
    end
    
    subgraph "Disassembly Process"
        Decoder["Architecture-specific Decoder"]
        InstDecoding["Instruction Decoding"]
        InstObject["Instruction Object"]
    end
    
    subgraph "Instruction Representation"
        InstRep["Structured Representation"]
        InstBytes["Instruction Bytes"]
        InstAddr["Instruction Address"]
        InstOps["Operands"]
        InstAttrs["Instruction Attributes"]
    end
    
    MachineCode --> Decoder
    Addr --> Decoder
    Decoder --> InstDecoding
    InstDecoding --> InstObject
    InstObject --> InstRep
    InstRep --> InstBytes
    InstRep --> InstAddr
    InstRep --> InstOps
    InstRep --> InstAttrs
```

The above diagram shows the flow of information through the disassembly process. Machine code bytes, along with the address of the instruction, are fed into an architecture-specific decoder, which produces a structured representation of the instruction, including its bytes, operands, and other attributes.

Sources: docs/images/instruction_address_and_bytes.png

## Supported Disassemblers

Remill employs different disassemblers for different architectures. The choice of disassembler is typically based on the feature set and accuracy needed for a specific architecture.

```mermaid
flowchart TD
    subgraph "Architecture Abstraction"
        Arch["Arch Class<br>(Abstract Base)"]
    end
    
    subgraph "Architecture Implementations"
        X86Arch["X86Arch"]
        AArch64Arch["AArch64Arch"]
        AArch32Arch["AArch32Arch"]
        SparcArch["SparcArch"]
    end
    
    subgraph "Disassemblers"
        XED["Intel XED<br>(X86/AMD64)"]
        Sleigh["SLEIGH<br>(Multiple Architectures)"]
        Capstone["Capstone<br>(Multiple Architectures)"]
    end
    
    Arch --> X86Arch
    Arch --> AArch64Arch
    Arch --> AArch32Arch
    Arch --> SparcArch
    
    X86Arch --> XED
    AArch64Arch --> Sleigh
    AArch32Arch --> Sleigh
    SparcArch --> Sleigh
```

This diagram illustrates how different architecture implementations in Remill use different disassemblers. The `Arch` class provides a common interface for all architectures, while each architecture implementation uses a specific disassembler.

Sources: docs/images/instruction_lifting_process.png

### Disassembler Comparison

| Disassembler | Primary Architectures | Strengths | Integration in Remill |
|--------------|----------------------|-----------|----------------------|
| Intel XED    | X86, AMD64           | Highly accurate for x86, official Intel tool | Used by X86Arch for x86 instruction decoding |
| SLEIGH       | Multiple (AArch64, AArch32, SPARC, etc.) | Supports many architectures, used by Ghidra | Used by SleighLifter for multiple architectures |
| Capstone     | Multiple (fallback)  | Lightweight, broad architecture support | Used as a fallback in some cases |

Sources: docs/images/instruction_lifting_process.png

## The Instruction Class

The `Instruction` class serves as the common interface for representing disassembled instructions in Remill. It captures all necessary information about an instruction that is needed for lifting to LLVM IR.

```mermaid
classDiagram
    class Instruction {
        +addr: uint64_t
        +bytes: vector~uint8_t~
        +category: InstructionCategory
        +operands: vector~Operand~
        +next_pc: uint64_t
        +is_valid(): bool
        +is_control_flow(): bool
    }
    
    class Operand {
        +type: OperandType
        +size: size_t
        +action: OperandAction
        +value: variant
    }
    
    Instruction "1" -- "many" Operand: contains
```

Key attributes of the `Instruction` class include:
- `addr`: The address of the instruction
- `bytes`: The raw bytes of the instruction
- `category`: The category of the instruction (e.g., arithmetic, control flow)
- `operands`: The operands of the instruction
- `next_pc`: The address of the next instruction (program counter)

Methods of the `Instruction` class provide information about the instruction, such as whether it's a valid instruction or a control flow instruction.

Sources: docs/images/instruction_address_and_bytes.png

## Disassembly Process

The disassembly process in Remill involves several steps:

1. **Initialize the architecture**: Create an instance of the appropriate architecture class (e.g., `X86Arch`, `AArch64Arch`).
2. **Prepare the machine code**: Load the machine code bytes and the starting address.
3. **Disassemble instructions**: Call the architecture's disassembly method to decode instructions.
4. **Process instruction objects**: Use the resulting `Instruction` objects for lifting or analysis.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant ArchImpl as "Architecture Implementation"
    participant Decoder as "Decoder (XED/SLEIGH)"
    participant Inst as "Instruction Object"
    
    Client->>ArchImpl: CreateInstruction(addr, bytes)
    ArchImpl->>Decoder: DecodeInstruction(addr, bytes)
    Decoder->>Inst: Create and populate
    Decoder-->>ArchImpl: Return populated Instruction
    ArchImpl-->>Client: Return Instruction
```

This sequence diagram shows how a client interacts with the architecture implementation to disassemble an instruction.

Sources: docs/images/instruction_lifting_process.png

## Architecture-Specific Disassembly

Each architecture in Remill has specific disassembly requirements and mechanisms. This section outlines the disassembly approach for major architectures.

### X86/AMD64 Disassembly

X86 and AMD64 instructions are disassembled using Intel's XED library, which provides precise decoding of x86 instructions. The `X86Arch` class encapsulates this functionality.

Key features of X86 disassembly:
- Support for all x86 and AMD64 instruction sets (base, MMX, SSE, AVX, etc.)
- Accurate decoding of complex instructions
- Handling of instruction prefixes and REX prefixes
- Identification of instruction operands and their types

### AArch64 and Other Architectures

For AArch64 and other architectures (AArch32, SPARC), Remill primarily uses the Sleigh disassembler, which is integrated via the `SleighLifter` component.

Key features of Sleigh-based disassembly:
- Support for multiple architectures through a common interface
- Use of Ghidra's Sleigh specifications for instruction decoding
- Consistent representation of instructions across architectures

## Integration with Lifting Process

Disassembly is the first step in the lifting process, providing the structured instruction representation needed for semantic translation.

```mermaid
flowchart LR
    subgraph "Disassembly"
        MachineCode["Machine Code"]
        Addr["Instruction Address"]
        Decoder["Architecture-specific Decoder"]
        Inst["Instruction Object"]
    end
    
    subgraph "Lifting"
        InstLifter["InstructionLifter"]
        TraceLifter["TraceLifter"]
        LLVMIR["LLVM IR"]
    end
    
    MachineCode --> Decoder
    Addr --> Decoder
    Decoder --> Inst
    Inst --> InstLifter
    Inst --> TraceLifter
    InstLifter --> LLVMIR
    TraceLifter --> InstLifter
```

The diagram illustrates how disassembly integrates with the lifting process in Remill. The disassembly phase produces `Instruction` objects that are then processed by the `InstructionLifter` and `TraceLifter` to generate LLVM IR.

Sources: docs/images/instruction_lifting_process.png

## Summary

Remill's disassembly tools are a critical component of the binary translation process, providing the foundation for accurate instruction lifting. The system's modular design enables support for multiple architectures through specialized decoders, with a common `Instruction` representation that bridges the gap between raw machine code and semantic interpretation.

The disassembly tools provide the following capabilities:
- Decoding of raw machine code bytes into structured instruction objects
- Support for multiple architectures through specialized decoders
- Integration with the instruction lifting process
- Detailed instruction information needed for accurate semantic translation

Understanding the disassembly tools is essential for working with Remill, whether you're extending it to support new architectures or using it to analyze binary code.