<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page JIT Compilation and Recompilation · fetched 2026-11-12 -->

# JIT Compilation and Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/pine/pine_server.h
- Utilities/JIT.h
- Utilities/JITASM.cpp
- Utilities/JITLLVM.cpp
- rpcs3/Emu/CPU/CPUTranslator.cpp
- rpcs3/Emu/CPU/CPUTranslator.h
- rpcs3/Emu/Cell/Common.h
- rpcs3/Emu/Cell/PPUFunction.cpp
- rpcs3/Emu/Cell/PPUInterpreter.cpp
- rpcs3/Emu/Cell/PPUTranslator.cpp
- rpcs3/Emu/Cell/PPUTranslator.h
- rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp
- rpcs3/Emu/Cell/SPUCommonRecompiler.cpp
- rpcs3/Emu/Cell/SPUInterpreter.cpp
- rpcs3/Emu/Cell/SPULLVMRecompiler.cpp
- rpcs3/Emu/Cell/SPURecompiler.h
- rpcs3/Emu/IPC_config.h
- rpcs3/Emu/Memory/vm.cpp
- rpcs3/Emu/Memory/vm_locking.h
- rpcs3/Emu/RSX/Common/BufferUtils.cpp
- rpcs3/Emu/RSX/Common/BufferUtils.h
- rpcs3/main.cpp
- rpcs3/util/simd.hpp
- rpcs3/util/sysinfo.cpp
- rpcs3/util/sysinfo.hpp
- rpcs3/util/vm.hpp
- rpcs3/util/vm_native.cpp

</details>



## Purpose and Scope

This document describes RPCS3's Just-In-Time (JIT) compilation and recompilation systems for both PowerPC Processor Unit (PPU) and Synergistic Processor Unit (SPU) emulation. It covers the compilation pipelines, optimization strategies, caching mechanisms, and runtime code management using LLVM and ASMJIT.

For general CPU emulation architecture, see [CPU Emulation](). For thread-specific execution details, see [PPU Thread Emulation]() and [SPU Thread Emulation]().

---

## JIT Architecture Overview

RPCS3 employs distinct JIT compilation strategies for PPU and SPU code, reflecting their different architectural characteristics and performance requirements.

### Compilation Strategy Selection

The system supports multiple decoder modes configured via system settings:
- **LLVM**: Full optimization with LLVM backend, translating guest code to LLVM IR.
- **ASMJIT**: Fast compilation using the ASMJIT library for direct machine code emission (primarily SPU).
- **Interpreter**: No compilation; instructions are executed via a software loop [rpcs3/Emu/Cell/PPUInterpreter.cpp:142-155](), [rpcs3/Emu/Cell/SPUInterpreter.cpp:1-20]().

```mermaid
graph TD
    START["Guest Code Entry"]
    
    PPU_CHECK{"PPU or SPU?"}
    
    PPU_MODE{"PPU Decoder Mode"}
    PPU_LLVM["PPUTranslator<br/>(LLVM Backend)"]
    PPU_INTERP["ppu_interpreter<br/>(Software Loop)"]
    
    SPU_MODE{"SPU Decoder Mode"}
    SPU_LLVM["spu_llvm_recompiler<br/>(LLVM Backend)"]
    SPU_ASMJIT["spu_recompiler<br/>(ASMJIT Backend)"]
    SPU_INTERP["spu_interpreter<br/>(Software Loop)"]
    
    EXEC["Native Execution"]
    
    START --> PPU_CHECK
    PPU_CHECK -->|"PPU"| PPU_MODE
    PPU_CHECK -->|"SPU"| SPU_MODE
    
    PPU_MODE -->|"llvm"| PPU_LLVM
    PPU_MODE -->|"interpreter"| PPU_INTERP
    
    SPU_MODE -->|"llvm"| SPU_LLVM
    SPU_MODE -->|"asmjit"| SPU_ASMJIT
    SPU_MODE -->|"interpreter"| SPU_INTERP
    
    PPU_LLVM --> EXEC
    SPU_LLVM --> EXEC
    SPU_ASMJIT --> EXEC
```

**Sources:** [rpcs3/Emu/Cell/PPUTranslator.cpp:31-38](), [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77-80](), [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:27-30](), [rpcs3/Emu/Cell/PPUInterpreter.cpp:142-155]()

---

## PPU JIT Compilation

The PPU JIT uses LLVM to translate PowerPC instructions into optimized native code.

### PPUTranslator Class Structure

The `PPUTranslator` class inherits from `cpu_translator` [rpcs3/Emu/Cell/PPUTranslator.cpp:32]() and manages the mapping between the PS3's PowerPC state and LLVM's Intermediate Representation (IR).

| Component | Description | Implementation Pointer |
|-----------|-------------|------------------------|
| **Context Type** | Defines the `context_t` struct matching `ppu_thread` layout | [rpcs3/Emu/Cell/PPUTranslator.cpp:81-102]() |
| **Relocations** | Handles relocatable PPU modules (PRX) via `m_relocs` | [rpcs3/Emu/Cell/PPUTranslator.cpp:112-162]() |
| **Instruction Decoding** | Uses `ppu_decoder` to dispatch opcode handlers | [rpcs3/Emu/Cell/PPUTranslator.cpp:207-220]() |
| **Register Mapping** | Maps GPRs, FPRs, and VRs to LLVM values | [rpcs3/Emu/Cell/PPUTranslator.cpp:88-91]() |
| **AArch64 Fixups** | Handles GHC frame preservation for ARM64 hosts | [rpcs3/Emu/Cell/PPUTranslator.cpp:42-76]() |

### PPU Translation Pipeline

```mermaid
graph LR
    PPU_OP["PPU Opcode"]
    DEC["ppu_decoder::decode"]
    IRB["llvm::IRBuilder"]
    MOD["llvm::Module"]
    EE["llvm::ExecutionEngine"]
    NAT["Native Code"]

    PPU_OP --> DEC
    DEC -->|"Translate()"| IRB
    IRB -->|"Generate IR"| MOD
    MOD -->|"Compile"| EE
    EE --> NAT
```

**Sources:** [rpcs3/Emu/Cell/PPUTranslator.cpp:185-225](), [rpcs3/Emu/Cell/PPUTranslator.cpp:31-38]()

---

## SPU JIT Compilation

The SPU architecture is highly vectorized and uses two different JIT backends.

### SPU LLVM Recompiler
The `spu_llvm_recompiler` class [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77]() handles complex SPU programs. It utilizes an analyzer to build a Control Flow Graph (CFG) of `block_info` structures.

**Key Optimization Features:**
- **SSA Construction**: Uses `llvm::PHINode` to merge register states across basic block boundaries [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:168]().
- **Store Elimination**: Tracks `store_context_ctr` to eliminate redundant register writebacks to the thread context [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:175-184]().
- **ARM64 Retries**: If LLVM fails to compile with TBL2/TBX2 due to register scavenging errors, the system retries without these features [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:129-170]().

### SPU ASMJIT Recompiler
For faster compilation at the cost of less optimization, the `spu_recompiler` uses the ASMJIT library [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:99-105](). It emits x86 instructions directly using registers like `r13` for the CPU context and `rbp` for the Local Store [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:117-118]().

### SPU Caching Strategy
1. **Deduplication**: Functions are hashed via SHA-1 to identify duplicates before compilation [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:80-90]().
2. **Persistence**: The `spu_cache` class handles saving compiled data to disk [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:74-77]().
3. **Verification**: If `spu_verification` is enabled, the recompiler checks if the guest code has changed before executing the JIT version [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:251-279]().

---

## CPUTranslator Base Class

The `cpu_translator` class [rpcs3/Emu/CPU/CPUTranslator.h:24]() provides the shared infrastructure for LLVM-based translation.

**Core Responsibilities:**
- **Intrinsic Management**: Provides a registry for architecture-specific intrinsics like `x86_pshufb` [rpcs3/Emu/CPU/CPUTranslator.cpp:29-83]().
- **Feature Detection**: Detects host CPU capabilities (AVX-512, FMA, GFNI) to enable specialized code generation paths [rpcs3/Emu/CPU/CPUTranslator.cpp:99-204]().
- **Bitcasting**: Provides safe type conversion utilities for LLVM values with size validation [rpcs3/Emu/CPU/CPUTranslator.cpp:224-260]().

**Sources:** [rpcs3/Emu/CPU/CPUTranslator.h:24-40](), [rpcs3/Emu/CPU/CPUTranslator.cpp:90-222]()

---

## Runtime Dispatch and Trampolines

To move between the C++ environment and the JIT-generated code, RPCS3 uses trampolines that adhere to the **GHC (Glasgow Haskell Compiler) Calling Convention**, which maximizes register usage for arguments [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:173-192]().

### SPU Runtime Entity Space

```mermaid
graph TD
    subgraph "Native Code Space"
        BASE["spu_recompiler_base::dispatch"]
        INT["spu_interpreter::exec"]
    end

    subgraph "JIT Runtime Space (Utilities/JIT.h)"
        TR_DISP["spu_runtime::tr_dispatch"]
        TR_BR["spu_runtime::tr_branch"]
    end

    subgraph "Code Entities"
        TH["spu_thread"]
        LS["Local Store Pointer"]
    end

    TR_DISP -->|"Trampoline"| BASE
    TR_BR -->|"Trampoline"| BASE
    BASE -->|"Access"| TH
    BASE -->|"Access"| LS
```

**Sources:** [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:208-234](), [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:236-240](), [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:117-118]()

### Memory and JIT Integration
JIT code execution requires specific memory protections. RPCS3 uses `utils::memory_reserve` with `can_be_jit` flags to ensure executable regions are correctly mapped [rpcs3/util/vm_native.cpp:225-266](). On macOS, this involves `MAP_JIT` [rpcs3/util/vm_native.cpp:258]().

**Sources:** [rpcs3/util/vm_native.cpp:225-266](), [rpcs3/Emu/Memory/vm.cpp:43-52](), [rpcs3/Utilities/JIT.h:85-105]()

---

