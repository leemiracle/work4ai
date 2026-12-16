<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Register Allocation · fetched 2026-11-17 -->

# Register Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/isa/aarch64/mod.rs](cranelift/codegen/src/isa/aarch64/mod.rs)
- [cranelift/codegen/src/isa/mod.rs](cranelift/codegen/src/isa/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/mod.rs](cranelift/codegen/src/isa/pulley_shared/mod.rs)
- [cranelift/codegen/src/isa/riscv64/mod.rs](cranelift/codegen/src/isa/riscv64/mod.rs)
- [cranelift/codegen/src/isa/s390x/mod.rs](cranelift/codegen/src/isa/s390x/mod.rs)
- [cranelift/codegen/src/isa/x64/mod.rs](cranelift/codegen/src/isa/x64/mod.rs)
- [cranelift/codegen/src/machinst/buffer.rs](cranelift/codegen/src/machinst/buffer.rs)
- [cranelift/codegen/src/machinst/compile.rs](cranelift/codegen/src/machinst/compile.rs)
- [cranelift/codegen/src/machinst/lower.rs](cranelift/codegen/src/machinst/lower.rs)
- [cranelift/codegen/src/machinst/mod.rs](cranelift/codegen/src/machinst/mod.rs)
- [cranelift/codegen/src/machinst/reg.rs](cranelift/codegen/src/machinst/reg.rs)
- [cranelift/codegen/src/machinst/vcode.rs](cranelift/codegen/src/machinst/vcode.rs)

</details>



## Purpose and Scope

This page describes the register allocation phase in Cranelift's code generation pipeline. Register allocation transforms VCode (virtual-register code) with unlimited virtual registers into code that uses only physical machine registers. This involves assigning physical registers to virtual registers, inserting spills and reloads when necessary, and handling register constraints imposed by instruction encodings.

For information about the instruction lowering phase that produces VCode, see [4.1.2 Instruction Selection and Lowering](). For details about the final code emission phase, see [4.1.4 Code Emission and Optimization]().

## Overview

Register allocation in Cranelift is performed by the external `regalloc2` library. The compilation pipeline integrates this by lowering Cranelift IR into `VCode` [cranelift/codegen/src/machinst/vcode.rs:91-91](), which implements the `regalloc2::Function` trait [cranelift/codegen/src/machinst/vcode.rs:1366-1366]().

The process occurs in `compile::compile` [cranelift/codegen/src/machinst/compile.rs:15-15](), which orchestrates:
1.  **Lowering**: Converting IR to `VCode` [cranelift/codegen/src/machinst/compile.rs:32-41]().
2.  **Allocation**: Running the `regalloc2` solver [cranelift/codegen/src/machinst/compile.rs:51-73]().
3.  **Validation**: Optionally checking the allocation for correctness [cranelift/codegen/src/machinst/compile.rs:76-87]().

Sources: [cranelift/codegen/src/machinst/compile.rs:15-90](), [cranelift/codegen/src/machinst/mod.rs:16-44](), [cranelift/codegen/src/machinst/vcode.rs:1-18]()

## Compilation Pipeline with Register Allocation

```mermaid
graph TB
    IR["ir::Function<br/>(SSA IR)"]
    Lower["Lower::lower()<br/>cranelift/codegen/src/machinst/lower.rs"]
    VCode["VCode&lt;I&gt;<br/>cranelift/codegen/src/machinst/vcode.rs"]
    RegallocRun["regalloc2::run_with_ctx()<br/>(External Crate)"]
    Output["regalloc2::Ctx.output<br/>(Assignments & Edits)"]
    Emit["VCode::emit()<br/>cranelift/codegen/src/machinst/vcode.rs"]
    
    IR --> Lower
    Lower --> VCode
    VCode --> RegallocRun
    RegallocRun --> Output
    VCode --> Emit
    Output --> Emit
```
**Diagram: Register Allocation Data Flow**

The `VCode` container holds machine instructions with virtual registers. The `regalloc2::run_with_ctx` function consumes a reference to `VCode` and produces an `Output` structure within the `regalloc2::Ctx` containing the mapping of virtual registers to physical registers or stack slots, along with necessary "edits" (moves/spills).

Sources: [cranelift/codegen/src/machinst/compile.rs:23-90](), [cranelift/codegen/src/machinst/mod.rs:16-45]()

## VCode Preparation for regalloc2

To interface with `regalloc2`, `VCode` maintains several flattened arrays and maps that describe the requirements of the machine instructions.

### VCode Data Structures

| Field | Type | Role |
| :--- | :--- | :--- |
| `insts` | `Vec<I>` | The actual machine instructions (e.g., `x64::Inst`) [cranelift/codegen/src/machinst/vcode.rs:96-96](). |
| `operands` | `Vec<Operand>` | A flattened array of all register operands in the function [cranelift/codegen/src/machinst/vcode.rs:119-119](). |
| `operand_ranges` | `Ranges` | Maps instruction indices to slices of the `operands` array [cranelift/codegen/src/machinst/vcode.rs:124-124](). |
| `clobbers` | `FxHashMap<InsnIndex, PRegSet>` | Sparse map of physical registers destroyed by specific instructions (e.g., calls) [cranelift/codegen/src/machinst/vcode.rs:127-127](). |
| `vreg_types` | `Vec<Type>` | IR-level types for every virtual register, used for spill/reload sizing [cranelift/codegen/src/machinst/vcode.rs:93-93]().

### Register Representation
Cranelift uses a `Reg` type that can represent virtual registers, physical registers, or spill slots [cranelift/codegen/src/machinst/reg.rs:47-49]().
*   **Pinned VRegs**: The first 192 virtual registers are "pinned" to physical registers [cranelift/codegen/src/machinst/reg.rs:16-16]().
*   **User VRegs**: Registers generated during lowering start after the pinned range [cranelift/codegen/src/machinst/reg.rs:34-40]().

Sources: [cranelift/codegen/src/machinst/vcode.rs:91-175](), [cranelift/codegen/src/machinst/reg.rs:1-132]()

## Operand Collection and Constraints

The `regalloc2` library requires precise knowledge of how each instruction uses registers. This is gathered via the `MachInst::get_operands` trait method [cranelift/codegen/src/machinst/mod.rs:96-96]().

### Operand Visitor Pattern

```mermaid
graph TD
    VCodeBuilder["VCodeBuilder::push()"]
    GetOps["MachInst::get_operands()"]
    Collector["OperandCollector (Internal)"]
    VCodeOps["VCode.operands (Vec&lt;Operand&gt;)"]
    
    VCodeBuilder --> GetOps
    GetOps --> Collector
    Collector --> VCodeOps
```
**Diagram: Operand Collection Mechanism**

When an instruction is added to `VCode`, the backend's `get_operands` implementation is called. It uses an `OperandVisitor` to report every register use, definition, or modification, along with constraints like `FixedReg` or `Reuse` [cranelift/codegen/src/machinst/vcode.rs:517-564]().

Sources: [cranelift/codegen/src/machinst/mod.rs:96-96](), [cranelift/codegen/src/machinst/vcode.rs:517-564]()

## Allocation Algorithms: Ion and FastAlloc

Wasmtime exposes two algorithms from `regalloc2` via the `RegallocAlgorithm` setting [cranelift/codegen/src/machinst/compile.rs:60-63]().

### 1. Ion (Backtracking)
*   **Purpose**: High-quality code generation.
*   **Mechanism**: A backtracking allocator that performs live-range splitting and priority-based eviction.
*   **Selection**: Mapped from `RegallocAlgorithm::Backtracking` [cranelift/codegen/src/machinst/compile.rs:61-61]().

### 2. FastAlloc (Single-Pass)
*   **Purpose**: Maximum compilation speed.
*   **Mechanism**: A single-pass, greedy allocator that does not backtrack.
*   **Selection**: Mapped from `RegallocAlgorithm::SinglePass` [cranelift/codegen/src/machinst/compile.rs:62-62]().

Sources: [cranelift/codegen/src/machinst/compile.rs:51-73](), [cranelift/codegen/src/settings.rs:1-100]() (inferred from `RegallocAlgorithm` usage).

## Spilling Strategies and Stack Frame Integration

When the number of live virtual registers exceeds the available physical registers, `regalloc2` designates certain virtual registers to reside in "spill slots" on the stack.

### Spill Handling
*   **Spill Slots**: Allocated as `SpillSlot` indices in the `regalloc2::Output` [cranelift/codegen/src/machinst/reg.rs:104-110]().
*   **Edits**: The allocator produces a list of `Edit` operations (Move, Spill, or Reload) that must be inserted into the instruction stream [cranelift/codegen/src/machinst/vcode.rs:1016-1050]().
*   **Stack Map**: `VCode` tracks `user_stack_maps` for safepoints to ensure the garbage collector can find references even if they are spilled [cranelift/codegen/src/machinst/vcode.rs:98-104]().

### Frame Layout Finalization
Once allocation is complete, the `VCode` computes the final clobber set and function call metadata [cranelift/codegen/src/machinst/vcode.rs:687-687](). This information is passed to the ABI machine spec (e.g., `X64ABIMachineSpec`) to finalize the stack frame, including space for the spill slots calculated by the allocator [cranelift/codegen/src/machinst/vcode.rs:792-806]().

Sources: [cranelift/codegen/src/machinst/vcode.rs:687-806](), [cranelift/codegen/src/machinst/reg.rs:104-110]()

## Integration with Architecture Backends

Every architecture backend (x64, AArch64, s390x, RISC-V, Pulley) follows the same pattern for register allocation integration.

| Backend | Implementation Entry Point |
| :--- | :--- |
| **x64** | `X64Backend::compile_vcode` [cranelift/codegen/src/isa/x64/mod.rs:60-72]() |
| **AArch64** | `AArch64Backend::compile_vcode` [cranelift/codegen/src/isa/aarch64/mod.rs:54-64]() |
| **s390x** | `S390xBackend::compile_vcode` [cranelift/codegen/src/isa/s390x/mod.rs:52-62]() |
| **RISC-V** | `Riscv64Backend::compile_vcode` [cranelift/codegen/src/isa/riscv64/mod.rs:53-63]() |
| **Pulley** | `PulleyBackend::compile_vcode` [cranelift/codegen/src/isa/pulley_shared/mod.rs:121-145]() |

These backends call the generic `compile::compile` function, passing their specific `LowerBackend` and `TargetIsa` implementations.

Sources: [cranelift/codegen/src/isa/x64/mod.rs:60-72](), [cranelift/codegen/src/isa/aarch64/mod.rs:54-64](), [cranelift/codegen/src/isa/s390x/mod.rs:52-62](), [cranelift/codegen/src/isa/riscv64/mod.rs:53-63](), [cranelift/codegen/src/isa/pulley_shared/mod.rs:121-145]()

---

