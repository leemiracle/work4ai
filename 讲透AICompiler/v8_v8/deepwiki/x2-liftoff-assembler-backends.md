<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · extra page Liftoff Assembler Backends · fetched 2026-11-17 -->

# Liftoff Assembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/riscv/builtins-riscv.cc](src/builtins/riscv/builtins-riscv.cc)
- [src/codegen/riscv/macro-assembler-riscv.cc](src/codegen/riscv/macro-assembler-riscv.cc)
- [src/codegen/riscv/macro-assembler-riscv.h](src/codegen/riscv/macro-assembler-riscv.h)
- [src/codegen/riscv/register-riscv.h](src/codegen/riscv/register-riscv.h)
- [src/compiler/backend/ppc/code-generator-ppc.cc](src/compiler/backend/ppc/code-generator-ppc.cc)
- [src/compiler/backend/ppc/instruction-codes-ppc.h](src/compiler/backend/ppc/instruction-codes-ppc.h)
- [src/compiler/backend/ppc/instruction-scheduler-ppc.cc](src/compiler/backend/ppc/instruction-scheduler-ppc.cc)
- [src/compiler/backend/ppc/instruction-selector-ppc.cc](src/compiler/backend/ppc/instruction-selector-ppc.cc)
- [src/compiler/backend/riscv/code-generator-riscv.cc](src/compiler/backend/riscv/code-generator-riscv.cc)
- [src/compiler/backend/riscv/instruction-codes-riscv.h](src/compiler/backend/riscv/instruction-codes-riscv.h)
- [src/compiler/backend/riscv/instruction-scheduler-riscv.cc](src/compiler/backend/riscv/instruction-scheduler-riscv.cc)
- [src/compiler/backend/riscv/instruction-selector-riscv.h](src/compiler/backend/riscv/instruction-selector-riscv.h)
- [src/compiler/backend/riscv/instruction-selector-riscv32.cc](src/compiler/backend/riscv/instruction-selector-riscv32.cc)
- [src/compiler/backend/riscv/instruction-selector-riscv64.cc](src/compiler/backend/riscv/instruction-selector-riscv64.cc)
- [src/compiler/backend/riscv/register-constraints-riscv.h](src/compiler/backend/riscv/register-constraints-riscv.h)
- [src/compiler/backend/s390/code-generator-s390.cc](src/compiler/backend/s390/code-generator-s390.cc)
- [src/compiler/backend/s390/instruction-selector-s390.cc](src/compiler/backend/s390/instruction-selector-s390.cc)
- [src/maglev/riscv/maglev-assembler-riscv.cc](src/maglev/riscv/maglev-assembler-riscv.cc)
- [src/wasm/baseline/arm/liftoff-assembler-arm-inl.h](src/wasm/baseline/arm/liftoff-assembler-arm-inl.h)
- [src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h](src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h)
- [src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h](src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h)
- [src/wasm/baseline/liftoff-assembler.h](src/wasm/baseline/liftoff-assembler.h)
- [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h](src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h)
- [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h](src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h)
- [src/wasm/baseline/s390/liftoff-assembler-s390-inl.h](src/wasm/baseline/s390/liftoff-assembler-s390-inl.h)
- [src/wasm/baseline/x64/liftoff-assembler-x64-inl.h](src/wasm/baseline/x64/liftoff-assembler-x64-inl.h)
- [test/unittests/compiler/riscv32/turboshaft-instruction-selector-riscv32-unittest.cc](test/unittests/compiler/riscv32/turboshaft-instruction-selector-riscv32-unittest.cc)
- [test/unittests/compiler/riscv64/turboshaft-instruction-selector-riscv64-unittest.cc](test/unittests/compiler/riscv64/turboshaft-instruction-selector-riscv64-unittest.cc)

</details>



## Purpose and Scope

This page documents the architecture-specific inline implementations that back the `LiftoffAssembler` class, V8's single-pass WebAssembly baseline compiler. Each backend provides concrete implementations of frame setup, memory loads and stores, atomic operations, SIMD instructions, tagged pointer handling, and tier-up check emission.

For the Liftoff compiler front-end and its integration with the Wasm bytecode decoder, see [6.2.1](). For the overall Wasm compilation pipeline and code caching, see [6.2.2](). For general MacroAssembler architecture, see [4.2]().

---

## Architecture Overview

`LiftoffAssembler` is declared in `src/wasm/baseline/liftoff-assembler.h` [src/wasm/baseline/liftoff-assembler.h:42-45]() and extends the platform `MacroAssembler`. Per-architecture behavior is not resolved via virtual dispatch. Instead, each backend supplies a platform-specific `*-inl.h` header file that is included into the `LiftoffAssembler` translation unit at compile time.

### Supported Backends

| Architecture | Backend File |
|---|---|
| x64 | `src/wasm/baseline/x64/liftoff-assembler-x64-inl.h` |
| ARM64 | `src/wasm/baseline/arm64/liftoff-assembler-arm64-inl.h` |
| ARM (32-bit) | `src/wasm/baseline/arm/liftoff-assembler-arm-inl.h` |
| IA32 | `src/wasm/baseline/ia32/liftoff-assembler-ia32-inl.h` |
| RISC-V 64 | `src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h` |
| RISC-V 32 | `src/wasm/baseline/riscv/liftoff-assembler-riscv32-inl.h` |
| RISC-V shared | `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h` |
| PPC64 | `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h` |
| S390X | `src/wasm/baseline/s390/liftoff-assembler-s390-inl.h` |
| LoongArch64 | `src/wasm/baseline/loong64/liftoff-assembler-loong64-inl.h` |
| MIPS64 | `src/wasm/baseline/mips64/liftoff-assembler-mips64-inl.h` |

The RISC-V port is split across two levels: `liftoff-assembler-riscv-inl.h` holds operations shared between RV32 and RV64 (frame setup, tier-up check, tail calls), while the word-size-specific files provide memory loads, stores, and arithmetic.

---

**Diagram: Backend file structure**

```mermaid
graph TD
  LA["LiftoffAssembler\n(liftoff-assembler.h)"]
  MA["MacroAssembler (per-arch)"]
  LA -->|"extends"| MA

  LA -->|"#include x64"| X64["liftoff-assembler-x64-inl.h"]
  LA -->|"#include arm64"| ARM64["liftoff-assembler-arm64-inl.h"]
  LA -->|"#include arm"| ARM["liftoff-assembler-arm-inl.h"]
  LA -->|"#include ia32"| IA32["liftoff-assembler-ia32-inl.h"]
  LA -->|"#include ppc"| PPC["liftoff-assembler-ppc-inl.h"]
  LA -->|"#include s390"| S390["liftoff-assembler-s390-inl.h"]
  LA -->|"#include loong64"| LA64["liftoff-assembler-loong64-inl.h"]
  LA -->|"#include mips64"| MIPS["liftoff-assembler-mips64-inl.h"]
  LA -->|"#include riscv64"| RV64["liftoff-assembler-riscv64-inl.h"]
  LA -->|"#include riscv32"| RV32["liftoff-assembler-riscv32-inl.h"]
```

Sources: `src/wasm/baseline/liftoff-assembler.h`

---

## Wasm Liftoff Stack Frame Layout

All backends build a frame that follows a common structure. Frame constants are defined in `WasmLiftoffFrameConstants`. `GetStackSlot(offset)` returns a `MemOperand` for `fp - offset` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:85-87]().

**Diagram: Wasm Liftoff stack frame (representative layout)**

```mermaid
graph TD
  HIGH["(high memory / caller)"]
  PN["parameter n (above fp)"]
  PDOTS["..."]
  P0["parameter 0"]
  RADDR["result address or parameter 0"]
  RA["return address (ra / lr)"]
  PREVFP["previous frame pointer (fp)"]
  FP_MARK["<--- frame pointer fp"]
  MARKER["StackFrame::WASM marker"]
  INSTANCE["WasmTrustedInstanceData ptr (kInstanceDataOffset)"]
  FBVEC["feedback vector"]
  SEP["--- spill slots grow downward ---"]
  SLOT0["slot 0"]
  SLOT1["slot 1"]
  SLOTDOTS["..."]
  SP_MARK["<--- stack pointer sp"]

  HIGH --> PN --> PDOTS --> P0 --> RADDR --> RA --> PREVFP --> FP_MARK --> MARKER --> INSTANCE --> FBVEC --> SEP --> SLOT0 --> SLOT1 --> SLOTDOTS --> SP_MARK
```

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:22-48`, `src/wasm/baseline/liftoff-assembler.h:42-50`

---

## Key Operations

### Frame Setup: Two-Phase Pattern

Frame allocation uses a placeholder-and-patch approach because the total spill slot count is unknown when the function prologue is emitted.

**Phase 1 — `PrepareStackFrame()`:** Emits a fixed-size placeholder instruction and returns its code-buffer offset [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:139-143](). On PPC, this emits an `addi(sp, sp, 0)`. For RISC-V, it emits `addi(sp, sp, 0)` and `nop()` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:34-35]().

**Phase 2 — `PatchPrepareStackFrame(int offset, ...)`:** Called after the full function body is compiled. Overwrites the placeholder with the actual frame-size decrement [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:189-200](). For RISC-V, if the frame size is less than 4KB, it patches with `AddWord(sp, sp, Operand(-frame_size))` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:170-171](). If larger, it generates out-of-line code for an extended stack check [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:175-180]().

**`CallFrameSetupStub(int declared_function_index)`** is called to push the common frame and set up interpreter metadata. It calls `Builtin::kWasmLiftoffFrameSetup` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:145-161]().

**Diagram: Natural Language Space to Code Entity Space (Frame Lifecycle)**

```mermaid
graph LR
    subgraph "Logic Flow"
    P1["Prologue Emission"] --> P2["Function Body Compilation"]
    P2 --> P3["Epilogue/Finalization"]
    end

    subgraph "Code Entities"
    P1 --- Prep["LiftoffAssembler::PrepareStackFrame()"]
    P2 --- Body["LiftoffCompiler::ProcessInstructions()"]
    P3 --- Patch["LiftoffAssembler::PatchPrepareStackFrame()"]
    Prep --- Instr1PPC["addi sp, sp, 0 (PPC)"]
    Prep --- Instr1RISCV["addi sp, sp, 0; nop (RISC-V)"]
    Patch --- Instr2PPC["addi sp, sp, -frame_size (PPC)"]
    Patch --- Instr2RISCV["AddWord sp, sp, -frame_size (RISC-V)"]
    end
```

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h`, `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h`, `src/wasm/baseline/liftoff-compiler.cc`

---

### Memory Loads and Stores

**`GetMemOp()`** constructs the platform `MemOperand` for a Wasm memory access.

```cpp
inline MemOperand GetMemOp(LiftoffAssembler* assm, Register addr,
                           Register offset, uintptr_t offset_imm,
                           Register scratch, bool i64_offset = false,
                           unsigned shift_amount = 0)
```

Key behaviors in PPC [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:55-83]():
- If `offset` is valid and not `i64_offset`, it extracts bits [0:31] without sign extension [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:65-66]().
- It calculates a scaled address using `ShiftLeftU64` if `shift_amount != 0` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:69-69]().
- Large `offset_imm` values that don't fit in 31 bits are loaded into a scratch register [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:79-81]().

For RISC-V 64, `GetMemOp` handles `i64_offset` by extracting bits [0:31] without sign extension if `i64_offset` is false [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:54-56](). It uses `CalcScaledAddress` for shifted offsets and `li` for large immediate offsets [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:58-72]().

**`Load()`** and **`Store()`** are inline helper functions that dispatch to the appropriate `MacroAssembler` load/store instructions based on `ValueKind` [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:75-136](). For SIMD128 (`kS128`), RISC-V uses vector load/store instructions (`vl`, `vs`) after setting the vector unit's element width (`VU.SetSimd128(E8)`) [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:93-98]().

**`StoreToMemory()`** dispatches based on the source state (constant, register, or stack) [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:93-135](), [src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h:168-230](). It handles different value kinds including `kI32`, `kI64`, `kF32`, `kF64`, and `kS128`.

**Diagram: Memory Access Code Mapping**

```mermaid
graph TD
    subgraph "Wasm Operation"
    WLoad["i32.load offset=100"]
    end

    subgraph "Liftoff Backend (PPC)"
    GMO_PPC["liftoff::GetMemOp() (PPC)"]
    L_PPC["liftoff::Load() (PPC)"]
    LW_PPC["MacroAssembler::LoadU32() (PPC)"]
    end

    subgraph "Liftoff Backend (RISC-V)"
    GMO_RISCV["liftoff::GetMemOp() (RISC-V)"]
    L_RISCV["liftoff::Load() (RISC-V)"]
    LW_RISCV["MacroAssembler::Lw() (RISC-V)"]
    end

    WLoad --> GMO_PPC
    GMO_PPC -->|"returns MemOperand(addr, 100)"| L_PPC
    L_PPC --> LW_PPC

    WLoad --> GMO_RISCV
    GMO_RISCV -->|"returns MemOperand(addr, 100)"| L_RISCV
    L_RISCV --> LW_RISCV
```

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h`, `src/wasm/baseline/riscv/liftoff-assembler-riscv64-inl.h`

---

### Atomic Operations and Memory Ordering

WebAssembly atomic operations are implemented per-architecture. In the Turboshaft backend (often used for tiering up from Liftoff), `AtomicRMWOp` handles operations like `Add`, `Sub`, `And`, `Or`, `Xor`, `Exchange`, and `CompareExchange` [src/compiler/turboshaft/operations.h:1445-1454]().

In the PPC backend, `AssembleArchAtomicBinop` and `AssembleArchAtomicExchange` handle the generation of atomic sequences, typically using `lwarx/stwcx` or `ldarx/stdcx` loops [src/compiler/backend/ppc/code-generator-ppc.cc:11-21]().
For RISC-V, atomic operations are handled by the `CodeGenerator` and `InstructionSelector` for Turbofan/Turboshaft, which would be used for optimized Wasm code. For example, `kRiscvWord32AtomicLoad` and `kRiscvWord64AtomicLoad` are defined in `src/compiler/backend/riscv/instruction-codes-riscv.h` and implemented in `src/compiler/backend/riscv/code-generator-riscv.cc` using instructions like `lr.w` and `sc.w` [src/compiler/backend/riscv/code-generator-riscv.cc:11-19]().

Sources: `src/compiler/backend/ppc/code-generator-ppc.cc`, `src/compiler/backend/riscv/code-generator-riscv.cc`, `src/compiler/backend/riscv/instruction-codes-riscv.h`

---

### Tagged Pointer Handling

Liftoff backends handle tagged pointers (for Wasm GC) by ensuring proper decompression when `V8_COMPRESS_POINTERS` is enabled.

In S390 and PPC, `OutOfLineVerifySkippedWriteBarrier` and `OutOfLineRecordWrite` handle the write barrier for tagged fields [src/compiler/backend/ppc/code-generator-ppc.cc:132-180](), [src/compiler/backend/s390/code-generator-s390.cc:168-204](). These OOL stubs decompress the value if pointer compression is active [src/compiler/backend/ppc/code-generator-ppc.cc:146-148]().
For RISC-V, the `MacroAssembler::LoadRoot` and `MacroAssembler::LoadTaggedRoot` methods handle loading root values, potentially decompressing them if `V8_COMPRESS_POINTERS` is enabled [src/codegen/riscv/macro-assembler-riscv.cc:175-180](), [src/codegen/riscv/macro-assembler-riscv.cc:189-194]().

Sources: `src/compiler/backend/ppc/code-generator-ppc.cc`, `src/compiler/backend/s390/code-generator-s390.cc`, `src/codegen/riscv/macro-assembler-riscv.cc`

---

### Tail Calls (`PrepareTailCall`)

`PrepareTailCall` re-uses the current activation frame for the callee by shifting stack content in-place.

**Steps (PPC)** [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:163-185]():
1. Shift the return address and frame pointer to complete the new stack frame [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:167-171]().
2. Shift the whole frame upwards by `stack_param_delta` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:174-179]().
3. Set the new `sp` and `fp`, then pop the return address into `lr` using `mtlr` [src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:182-184]().

**Steps (RISC-V)** [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:40-65]():
1. Push the return address and frame pointer to complete the stack frame [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:46-49]().
2. Shift the whole frame upwards by `stack_param_delta` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:51-57]().
3. Set the new `sp` and `fp`, then pop `ra` and `fp` [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:60-61](). If `V8_ENABLE_RISCV_SHADOW_STACK` is defined, `sspopchk_ra()` is called [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:62-64]().

Sources: `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h`, `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h`

---

### Tier-Up Check Emission

Liftoff tracks execution budget to decide when to tier up to an optimizing compiler. This is done via `CheckTierUp`.

**General Pattern**:
1. Load the `tiering_budget` from the `WasmTrustedInstanceData`.
2. Decrement the budget based on the instruction weight.
3. If the budget reaches zero or less, branch to an out-of-line label (`ool_label`) which will trigger the tier-up.

For RISC-V, `CheckTierUp` loads the `kTieringBudgetArrayOffset` from the `WasmTrustedInstanceData`, decrements the budget, stores it back, and branches to `ool_label` if the budget is less than 0 [src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h:72-95]().

Sources: `src/wasm/baseline/liftoff-compiler.cc:68-75](), `src/wasm/baseline/ppc/liftoff-assembler-ppc-inl.h:89-91](), `src/wasm/baseline/riscv/liftoff-assembler-riscv-inl.h`

---

