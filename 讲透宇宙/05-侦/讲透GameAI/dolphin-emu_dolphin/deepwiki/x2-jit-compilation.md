<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · extra page JIT Compilation · fetched 2026-11-12 -->

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/Arm64Emitter.cpp
- Source/Core/Common/Arm64Emitter.h
- Source/Core/Common/x64ABI.cpp
- Source/Core/Common/x64ABI.h
- Source/Core/Common/x64Emitter.cpp
- Source/Core/Common/x64Emitter.h
- Source/Core/Core/PowerPC/CachedInterpreter/CachedInterpreter.cpp
- Source/Core/Core/PowerPC/CachedInterpreter/CachedInterpreter.h
- Source/Core/Core/PowerPC/Jit64/Jit.cpp
- Source/Core/Core/PowerPC/Jit64/Jit.h
- Source/Core/Core/PowerPC/Jit64/Jit64_Tables.cpp
- Source/Core/Core/PowerPC/Jit64/JitAsm.cpp
- Source/Core/Core/PowerPC/Jit64/JitAsm.h
- Source/Core/Core/PowerPC/Jit64/Jit_Branch.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_FloatingPoint.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStore.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStoreFloating.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_Paired.cpp
- Source/Core/Core/PowerPC/Jit64/Jit_SystemRegisters.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/CachedReg.h
- Source/Core/Core/PowerPC/Jit64/RegCache/FPURegCache.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/FPURegCache.h
- Source/Core/Core/PowerPC/Jit64/RegCache/GPRRegCache.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/GPRRegCache.h
- Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.cpp
- Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.h
- Source/Core/Core/PowerPC/Jit64Common/ConstantPool.cpp
- Source/Core/Core/PowerPC/Jit64Common/ConstantPool.h
- Source/Core/Core/PowerPC/Jit64Common/EmuCodeBlock.cpp
- Source/Core/Core/PowerPC/Jit64Common/EmuCodeBlock.h
- Source/Core/Core/PowerPC/Jit64Common/Jit64AsmCommon.cpp
- Source/Core/Core/PowerPC/Jit64Common/Jit64AsmCommon.h
- Source/Core/Core/PowerPC/JitArm64/Jit.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64_BackPatch.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Branch.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_FloatingPoint.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Integer.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStore.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStoreFloating.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStorePaired.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Paired.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.h
- Source/Core/Core/PowerPC/JitArm64/JitArm64_SystemRegisters.cpp
- Source/Core/Core/PowerPC/JitArm64/JitArm64_Tables.cpp
- Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit_Util.cpp
- Source/Core/Core/PowerPC/JitArm64/Jit_Util.h
- Source/Core/Core/PowerPC/JitArmCommon/BackPatch.h
- Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.cpp
- Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.h
- Source/Core/Core/PowerPC/JitCommon/JitAsmCommon.cpp
- Source/Core/Core/PowerPC/JitCommon/JitAsmCommon.h
- Source/Core/Core/PowerPC/JitCommon/JitBase.cpp
- Source/Core/Core/PowerPC/JitCommon/JitBase.h
- Source/Core/Core/PowerPC/JitCommon/JitCache.cpp
- Source/Core/Core/PowerPC/JitCommon/JitCache.h
- Source/Core/Core/PowerPC/JitInterface.cpp
- Source/Core/Core/PowerPC/JitInterface.h
- Source/UnitTests/Common/x64EmitterTest.cpp
- Source/UnitTests/Core/PageFaultTest.cpp

</details>



This page explains Dolphin's Just-In-Time (JIT) compilation system, which translates PowerPC instructions used by GameCube and Wii into native code for the host CPU (x86-64 or ARM64). This translation process happens at runtime and is crucial for achieving high emulation performance.

For information on the overall CPU emulation architecture, see [CPU Emulation](#2.2).

## Overview of JIT Compilation

JIT compilation accelerates emulation by translating blocks of PowerPC code into native host instructions that can run directly on the CPU, avoiding the overhead of instruction-by-instruction interpretation. Dolphin has two JIT implementations:

1.  **Jit64**: For x86-64 hosts (Windows, macOS on Intel, Linux on x86-64). It uses `XEmitter` for code generation [Source/Core/Core/PowerPC/Jit64/Jit.h:24]().
2.  **JitArm64**: For ARM64 hosts (macOS on Apple Silicon, Android, iOS). It uses `ARM64XEmitter` for code generation [Source/Core/Core/PowerPC/JitArm64/Jit.h:10]().

Both JIT implementations share the same high-level architecture but generate different native code.

### JIT Data Flow and Code Entities

The following diagram maps the logical flow of JIT compilation to specific code entities within the Dolphin codebase.

```mermaid
graph TD
    subgraph "Translation Space"
        PPC_INST["UGeckoInstruction"] --> ANALYST["PPCAnalyst::CodeBlock"]
        ANALYST --> COMPILER["JitBase::Jit()"]
    end

    subgraph "Code Generation Space"
        COMPILER -->|x64| X64_EMIT["Gen::XEmitter"]
        COMPILER -->|ARM64| ARM_EMIT["Arm64Gen::ARM64XEmitter"]
        X64_EMIT -->|Writes to| NEAR_CODE["EmuCodeBlock (Near)"]
        ARM_EMIT -->|Writes to| NEAR_CODE_ARM["ARM64CodeBlock (Near)"]
    end

    subgraph "Storage Space"
        NEAR_CODE --> BLOCK_CACHE["JitBaseBlockCache"]
        NEAR_CODE_ARM --> BLOCK_CACHE
        BLOCK_CACHE -->|Lookup| DISPATCHER["JitBase::Dispatch()"]
    end
```

Sources: [Source/Core/Core/PowerPC/Jit64/Jit.h:24-43](), [Source/Core/Core/PowerPC/JitArm64/Jit.h:23-50](), [Source/Core/Core/PowerPC/JitCommon/JitBase.h:35-100]()

## JIT Compilation Process

### 1. Code Analysis
Before compilation, the `PPCAnalyst` analyzes the PowerPC instruction stream. It identifies basic block boundaries and determines register usage to inform the register allocator [Source/Core/Core/PowerPC/PPCAnalyst.h](). Key options include `OPTION_CONDITIONAL_CONTINUE`, `OPTION_CARRY_MERGE`, and `OPTION_BRANCH_FOLLOW` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:103-105]().

### 2. Code Generation with Emitters
Dolphin uses custom emitters to generate machine code.
*   **XEmitter (x64)**: Provides methods like `ADD`, `MOV`, and `TEST` that write x86-64 opcodes directly into a buffer [Source/Core/Common/x64Emitter.cpp:22-38]().
*   **ARM64XEmitter (ARM64)**: Provides methods like `ADDI2R`, `LDR`, and `STR` for AArch64 [Source/Core/Common/Arm64Emitter.cpp:112-123]().

### 3. Register Management
Register allocation is handled by `JitRegCache` (x64) and `JitArm64_RegCache` (ARM64). These classes track which PowerPC registers are currently mapped to host registers and handle "spilling" (writing a host register back to the `PPCState` structure) when a host register is needed for another purpose [Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.cpp](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.cpp]().

Sources: [Source/Core/Core/PowerPC/Jit64/RegCache/JitRegCache.h](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_RegCache.h]()

## JIT Implementation Details

### Jit64 (x86-64)
The `Jit64` class inherits from `JitBase` and `QuantizedMemoryRoutines` [Source/Core/Core/PowerPC/Jit64/Jit.h:43](). It manages several memory regions for generated code:
*   **Near Code**: The primary buffer for compiled blocks.
*   **Far Code**: Used for "slow paths" (e.g., complex memory accesses or exception handling) to keep the primary execution path compact and cache-friendly [Source/Core/Core/PowerPC/Jit64Common/FarCodeCache.h]().

#### Integer and Floating Point Translation
Integer operations often use `regimmop` to handle combinations of registers and immediates [Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp:270-272](). Floating point operations utilize `SetFPRFIfNeeded` to update the PowerPC Floating-Point Result Flags only when required by the guest program [Source/Core/Core/PowerPC/Jit64/Jit_FloatingPoint.cpp:33-38]().

Sources: [Source/Core/Core/PowerPC/Jit64/Jit.cpp](), [Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp](), [Source/Core/Core/PowerPC/Jit64/Jit_FloatingPoint.cpp]()

### JitArm64 (ARM64)
The `JitArm64` class manages a total code space divided into `m_far_code_0`, `m_near_code_0`, `m_near_code_1`, and `m_far_code_1` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:66-73]().

#### ARM64 Register Mapping
ARM64's large register set allows Dolphin to pin specific host registers for critical state:
*   `PPC_REG` (X19): Points to the `m_ppc_state` structure [Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp:48]().
*   `DISPATCHER_PC` (W20): Holds the current emulated PC during dispatch [Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp:111-117]().

Sources: [Source/Core/Core/PowerPC/JitArm64/Jit.cpp](), [Source/Core/Core/PowerPC/JitArm64/JitAsm.cpp]()

## Instruction Translation Examples

### Integer Addition (addx)
The translation of a PowerPC `add` instruction involves checking for overflow (`OE` bit) and updating the condition register (`Rc` bit).

```mermaid
graph TD
    START["Jit64::addx(inst)"] --> BIND["GPRRegCache::Bind registers"]
    BIND --> OP["XEmitter::ADD(32, Rd, Ra)"]
    OP --> OE_CHECK{inst.OE set?}
    OE_CHECK -->|Yes| GEN_OV["GenerateOverflow()"]
    GEN_OV --> RC_CHECK{inst.Rc set?}
    OE_CHECK -->|No| RC_CHECK
    RC_CHECK -->|Yes| COMP_RC["ComputeRC(inst.RD)"]
    COMP_RC --> END["Finish Instruction"]
    RC_CHECK -->|No| END
```

Sources: [Source/Core/Core/PowerPC/Jit64/Jit_Integer.cpp:445-485](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_Integer.cpp:522-558]()

### Memory Access (lXXx)
Memory instructions like `lwz` (Load Word and Zero) use `SafeLoadToReg`. This function attempts a "fastmem" access (direct host memory access) and relies on the `HandleFault` mechanism if the access hits an invalid or MMIO address [Source/Core/Core/PowerPC/Jit64/Jit_LoadStore.cpp:225](), [Source/Core/Core/PowerPC/Jit64/Jit.cpp:130-161]().

Sources: [Source/Core/Core/PowerPC/Jit64/Jit_LoadStore.cpp:31-233](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_LoadStore.cpp:30-125]()

## Optimization Strategies

### 1. Block Linking
To avoid the overhead of the `Dispatch()` function, the JIT can patch the end of a compiled block to jump directly to the next compiled block. This is enabled via `jo.enableBlocklink` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:96]().

### 2. Constant Propagation
The `ConstantPropagation` class tracks registers that contain known immediate values. If an instruction's operands are all constants, the JIT can perform the operation at compile-time and simply emit a `MOV` of the result [Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.cpp]().

### 3. Fastmem and Backpatching
Fastmem allows the JIT to emit a single host load/store instruction for guest memory access. If the address is an MMIO register, a segmentation fault/access violation occurs. The JIT's `HandleFault` function catches this, identifies the instruction, and "backpatches" it to a slow-path call that handles the I/O [Source/Core/Core/PowerPC/Jit64/Jit.cpp:166-181](), [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:115-167]().

Sources: [Source/Core/Core/PowerPC/Jit64/Jit.h:57-60](), [Source/Core/Core/PowerPC/JitCommon/ConstantPropagation.h](), [Source/Core/Core/PowerPC/JitArm64/JitArm64_BackPatch.cpp]()

## Block Caching

Compiled blocks are stored in a `JitBlockCache`. Blocks are indexed by their guest starting address and a hash of relevant CPU state (e.g., MSR bits) [Source/Core/Core/PowerPC/JitCommon/JitCache.h]().

| Feature | Jit64 Implementation | JitArm64 Implementation |
| :--- | :--- | :--- |
| **Cache Class** | `JitBlockCache` [Source/Core/Core/PowerPC/Jit64Common/BlockCache.h]() | `JitArm64Cache` [Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.h]() |
| **Invalidation** | `ClearCache()` [Source/Core/Core/PowerPC/Jit64/Jit.cpp:218]() | `ClearCache()` [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:169]() |
| **Lookup** | `JitBlockCache::GetBlock()` | `JitArm64Cache::GetBlock()` |

Sources: [Source/Core/Core/PowerPC/JitCommon/JitCache.cpp](), [Source/Core/Core/PowerPC/JitArm64/JitArm64Cache.cpp]()

---

