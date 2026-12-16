<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 3 CPU Emulation (zakuro-cpu) · fetched 2026-11-16 -->

# CPU Emulation (zakuro-cpu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/idle.rs](crates/zakuro-core/src/idle.rs)
- [crates/zakuro-core/src/memory/mod.rs](crates/zakuro-core/src/memory/mod.rs)
- [crates/zakuro-cpu/src/arm/mod.rs](crates/zakuro-cpu/src/arm/mod.rs)
- [crates/zakuro-cpu/src/lib.rs](crates/zakuro-cpu/src/lib.rs)

</details>



The `zakuro-cpu` crate implements an ARM11 MPCore (ARMv6K) CPU emulator [crates/zakuro-cpu/src/lib.rs:1-8], providing both an interpreter for instruction execution and the interface required for Ahead-Of-Time (AOT) recompiled code integration. It models the CPU registers, banked registers for exception modes, the Program Status Registers (CPSR/SPSR), the CP15 system control coprocessor, and the VFPv2 floating-point unit.

For details on individual sub-topics, see the respective child pages:
- ARM & Thumb Instruction Decoding: See [ARM & Thumb Instruction Decoding](#3.1)
- VFP Floating Point: See [VFP Floating Point](#3.2)
- CPU Test Suite: See [CPU Test Suite](#3.3)
- AOT Recompiled Code Integration: See [AOT Recompiled Code Integration](#3.4)

---

## 3.1. ARM & Thumb Instruction Decoding

Instruction emulation is divided into ARM-state and Thumb-state decoders. The ARM state decoder [crates/zakuro-cpu/src/arm/mod.rs:1-164] handles condition code checking via `zakuro_cpu::psr::check_condition` and dispatches instructions to specialized submodules: `alu`, `dataproc`, `loadstore`, `multiply`, `media`, `misc`, and `shifter`. Similarly, `thumb.rs` handles 16-bit and 32-bit Thumb/Thumb-2 instructions. 

The core state struct `zakuro_cpu::Cpu` [crates/zakuro-cpu/src/lib.rs:56-82] maintains the general-purpose registers `regs`, status registers `cpsr` and `spsr`, banked registers, VFP context, and CP15 state. Interactions with memory and external devices occur via the `zakuro_cpu::Bus` trait [crates/zakuro-cpu/src/lib.rs:14-33], which defines read, write, and instruction fetch primitives.

```mermaid
graph TD
    BusTrait["zakuro_cpu::Bus"] --> CpuStruct["zakuro_cpu::Cpu"]
    CpuStruct --> ArmExec["zakuro_cpu::arm::execute"]
    ArmExec --> DataProc["zakuro_cpu::arm::dataproc"]
    ArmExec --> LoadStore["zakuro_cpu::arm::loadstore"]
    ArmExec --> Multiply["zakuro_cpu::arm::multiply"]
    ArmExec --> Misc["zakuro_cpu::arm::misc"]
    ArmExec --> Shifter["zakuro_cpu::arm::shifter"]
    CpuStruct --> ThumbExec["zakuro_cpu::thumb::execute"]
```
*Sources: [crates/zakuro-cpu/src/lib.rs:14-33](), [crates/zakuro-cpu/src/lib.rs:56-82](), [crates/zakuro-cpu/src/arm/mod.rs:1-49]()*

For deep technical details on decoding logic, shift operations, PSR modifications, and CP15 register handling, refer to [ARM & Thumb Instruction Decoding](#3.1).

---

## 3.2. VFP Floating Point

The VFP submodule (`vfp.rs`) models the Vector Floating-Point coprocessor (VFPv2) present on the ARM11 MPCore. It maintains a dedicated 32-entry register file, the Floating-Point Status and Control Register (`fpscr`), and the Floating-Point Exception Control Register (`fpexc`) [crates/zakuro-cpu/src/lib.rs:127-130]. It processes single-precision and double-precision data-processing operations, register transfers, and coprocessor load/store instructions [crates/zakuro-cpu/src/arm/mod.rs:38-45].

For information on VFP register banking, vector modes, instruction handlers, and specific floating-point test vectors, refer to [VFP Floating Point](#3.2).

*Sources: [crates/zakuro-cpu/src/lib.rs:69](), [crates/zakuro-cpu/src/lib.rs:127-130](), [crates/zakuro-cpu/src/arm/mod.rs:38-45]*

---

## 3.3. CPU Test Suite

To ensure high fidelity in instruction emulation, `zakuro-cpu` relies on an extensive test suite located under the `tests/` directory (`tests/arm.rs`, `tests/thumb.rs`). These tests validate individual instruction semantics, flag generation, and edge cases against expected CPU snapshots.

For details on the common test harness, verification procedures, and instructions on how to contribute new instruction tests, refer to [CPU Test Suite](#3.3).

*Sources: [crates/zakuro-cpu/src/lib.rs:1-8]*

---

## 3.4. AOT Recompiled Code Integration

Beyond the interpreter, `zakuro-cpu` provides the ABI boundaries and linkage structures necessary for Ahead-Of-Time (AOT) recompiled code integration (`recompiled.rs`). This allows translated guest functions to execute with direct host native performance while interfacing with the interpreter state, memory bus, and exception handling routines via the `recomp-abi`.

For details on library loading, hot-swapping recompiled modules, linked code execution, and stale-code detection mechanisms, refer to [AOT Recompiled Code Integration](#3.4).

*Sources: [crates/zakuro-cpu/src/lib.rs:1-8]*

---

