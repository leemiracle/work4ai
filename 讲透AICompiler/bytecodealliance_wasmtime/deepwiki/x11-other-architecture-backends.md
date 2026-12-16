<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Other Architecture Backends · fetched 2026-11-17 -->

# Other Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/isa/riscv64/inst.isle](cranelift/codegen/src/isa/riscv64/inst.isle)
- [cranelift/codegen/src/isa/riscv64/inst/args.rs](cranelift/codegen/src/isa/riscv64/inst/args.rs)
- [cranelift/codegen/src/isa/riscv64/inst/emit.rs](cranelift/codegen/src/isa/riscv64/inst/emit.rs)
- [cranelift/codegen/src/isa/riscv64/inst/emit_tests.rs](cranelift/codegen/src/isa/riscv64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/riscv64/inst/encode.rs](cranelift/codegen/src/isa/riscv64/inst/encode.rs)
- [cranelift/codegen/src/isa/riscv64/inst/imms.rs](cranelift/codegen/src/isa/riscv64/inst/imms.rs)
- [cranelift/codegen/src/isa/riscv64/inst/mod.rs](cranelift/codegen/src/isa/riscv64/inst/mod.rs)
- [cranelift/codegen/src/isa/riscv64/inst/vector.rs](cranelift/codegen/src/isa/riscv64/inst/vector.rs)
- [cranelift/codegen/src/isa/riscv64/inst_vector.isle](cranelift/codegen/src/isa/riscv64/inst_vector.isle)
- [cranelift/codegen/src/isa/riscv64/lower.isle](cranelift/codegen/src/isa/riscv64/lower.isle)
- [cranelift/codegen/src/isa/riscv64/lower/isle.rs](cranelift/codegen/src/isa/riscv64/lower/isle.rs)
- [cranelift/codegen/src/isa/s390x/inst.isle](cranelift/codegen/src/isa/s390x/inst.isle)
- [cranelift/codegen/src/isa/s390x/inst/emit.rs](cranelift/codegen/src/isa/s390x/inst/emit.rs)
- [cranelift/codegen/src/isa/s390x/inst/emit_tests.rs](cranelift/codegen/src/isa/s390x/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/s390x/inst/mod.rs](cranelift/codegen/src/isa/s390x/inst/mod.rs)
- [cranelift/codegen/src/isa/s390x/inst/regs.rs](cranelift/codegen/src/isa/s390x/inst/regs.rs)
- [cranelift/codegen/src/isa/s390x/lower.isle](cranelift/codegen/src/isa/s390x/lower.isle)
- [cranelift/codegen/src/isa/s390x/lower/isle.rs](cranelift/codegen/src/isa/s390x/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/inst/regs.rs](cranelift/codegen/src/isa/x64/inst/regs.rs)

</details>



## Purpose and Scope

This page documents the s390x (IBM Z) and RISC-V 64-bit backend implementations in Cranelift, covering architectures beyond the primary x64 and AArch64 targets. These backends provide full instruction selection, register allocation, and code emission for their respective ISAs, though they may have different levels of optimization and feature support. For primary architecture backends, see [x64 Backend]() and [AArch64 Backend](). For general backend concepts, see [Architecture Backends]().

---

## Supported Architectures Overview

Cranelift supports multiple architectures beyond the tier-1 x64 and AArch64 backends:

| Architecture | Base ISA | Target Triple | Primary Use Case | Key Features |
|-------------|----------|---------------|------------------|--------------|
| **s390x** | IBM System z | `s390x-*-linux-gnu` | Mainframes, enterprise | Big-endian, 16 GPRs, 16 FPRs |
| **RISC-V** | RV64GC | `riscv64gc-*-linux-gnu` | Embedded, HPC, general | Modular extensions, vector support |

Both backends implement the standard Cranelift compilation pipeline with architecture-specific instruction selection, ABI handling, and code emission.

**Compilation Pipeline (Shared Structure):**

```mermaid
graph TB
    CLIF["Cranelift IR"]
    ISLELower["ISLE Lowering<br/>(lower.isle)"]
    ABIImpl["ABI Implementation<br/>(abi.rs)"]
    InstFormat["Instruction Format<br/>(inst.isle)"]
    RegAlloc["Register Allocation<br/>(regalloc2)"]
    Emit["Code Emission<br/>(inst/emit.rs)"]
    MachBuffer["MachBuffer<br/>(Machine Code)"]
    
    CLIF --> ISLELower
    ISLELower --> ABIImpl
    ABIImpl --> InstFormat
    InstFormat --> RegAlloc
    RegAlloc --> Emit
    Emit --> MachBuffer
    
    ISAFlags["ISA Flags<br/>(Feature Detection)"]
    ISAFlags --> ISLELower
    ISAFlags --> Emit
```

Sources: [cranelift/codegen/src/isa/riscv64/inst/mod.rs:1-35](), [cranelift/codegen/src/isa/s390x/inst/mod.rs:1-35]()

---

## s390x Backend (IBM Z)

The s390x backend targets IBM System z mainframe processors, supporting the z/Architecture ISA. This is a big-endian, 64-bit architecture with 16 general-purpose registers and 16 floating-point registers.

### Architecture Characteristics

**Register Organization:**

```mermaid
graph TB
    GPRs["General Purpose Registers (GPRs)"]
    FPRs["Floating Point Registers (FPRs)"]
    
    R0_R15["r0-r15<br/>(64-bit integer)"]
    F0_F15["f0-f15<br/>(64-bit float)"]
    
    GPRs --> R0_R15
    FPRs --> F0_F15
    
    R15["r15 (Stack Pointer)"]
    R14["r14 (Return Address)"]
    R0["r0 (Volatile Scratch)"]
    R11["r11 (Frame Pointer)"]
    
    R0_R15 --> R15
    R0_R15 --> R14
    R0_R15 --> R0
    R0_R15 --> R11
```

**Key Architectural Features:**

- **Big-endian**: Native byte order is big-endian, handled during lowering [cranelift/codegen/src/isa/s390x/lower.isle:40-47]().
- **Instruction Sets**: Supports baseline z14 features with extensions for z15 (MIE3, VXRS_EXT2) and z17 (MIE4, VXRS_EXT3) [cranelift/codegen/src/isa/s390x/inst/mod.rs:85-98]().
- **Condition Code Register**: Single condition code register sets branching logic via `Cond` [cranelift/codegen/src/isa/s390x/inst/mod.rs:198-217]().

Sources: [cranelift/codegen/src/isa/s390x/inst/mod.rs:85-98](), [cranelift/codegen/src/isa/s390x/lower.isle:1-50]()

### ABI Implementation

The s390x backend uses a caller-provided **Register Save Area (RSA)** of 160 bytes [cranelift/codegen/src/isa/s390x/abi.rs:5]().

**Stack Frame Layout:**

```mermaid
graph TB
    High["Higher Addresses"]
    
    SaveArea["Register Save Area<br/>160 bytes (REG_SAVE_AREA_SIZE)"]
    RetAddr["Return Address (r14)"]
    FP["Frame Pointer (r11)"]
    StackSlots["Stack Slots"]
    OutgoingArgs["Outgoing Arguments"]
    SP["Stack Pointer (r15)"]
    
    Low["Lower Addresses"]
    
    High --> SaveArea
    SaveArea --> RetAddr
    RetAddr --> FP
    FP --> StackSlots
    StackSlots --> OutgoingArgs
    OutgoingArgs --> SP
    SP --> Low
```

The backend handles stack adjustment for standard and tail calls, including copying the backchain if frame pointers are preserved [cranelift/codegen/src/isa/s390x/lower/isle.rs:83-130]().

Sources: [cranelift/codegen/src/isa/s390x/abi.rs:5-10](), [cranelift/codegen/src/isa/s390x/lower/isle.rs:83-130]()

---

## RISC-V Backend

The RISC-V backend targets RV64GC (64-bit base + general extensions + compressed instructions) with additional support for vector (RVV) and bit-manipulation extensions.

### Architecture Overview

The RISC-V backend translates Cranelift IR to RISC-V machine instructions through an ISLE-based lowering system.

```mermaid
graph TB
    CLIF["Cranelift IR"]
    ISLELower["ISLE Lowering Rules<br/>(riscv64/lower.isle)"]
    Context["RV64IsleContext"]
    MInst["MInst Enum<br/>(Instruction Variants)"]
    ExtCheck["Extension Checks<br/>has_zba(), has_v()"]
    Emit["EmitState<br/>(emit.rs)"]
    MachBuffer["MachBuffer"]
    
    CLIF --> ISLELower
    ISLELower --> Context
    Context --> ExtCheck
    Context --> MInst
    MInst --> Emit
    Emit --> MachBuffer
    
    RegClasses["Register Classes<br/>XReg, FReg, VReg"]
    MInst --> RegClasses
```

Sources: [cranelift/codegen/src/isa/riscv64/lower.isle:1-40](), [cranelift/codegen/src/isa/riscv64/inst/mod.rs:1-50]()

### ISA Extensions Support

The backend dynamically checks for ISA extension support. For example, the `Zba` extension allows optimized address arithmetic like `sh1add` [cranelift/codegen/src/isa/riscv64/lower.isle:68-81]().

| Extension | Feature | Check Function |
|-----------|---------|----------------|
| **Zba** | Address Generation | `has_zba()` [cranelift/codegen/src/isa/riscv64/lower.isle:59]() |
| **V** | Vector Extension | `has_v()` [cranelift/codegen/src/isa/riscv64/lower/isle.rs:220]() |
| **F/D/Q** | Floating Point | `has_f()`, `has_d()`, `has_q()` [cranelift/codegen/src/isa/riscv64/lower/isle.rs:219-225]() |

Sources: [cranelift/codegen/src/isa/riscv64/lower.isle:60-81](), [cranelift/codegen/src/isa/riscv64/lower/isle.rs:212-225]()

### Register Classes

The RISC-V backend uses type-safe register wrappers:
- `XReg`: Integer registers (x0-x31) [cranelift/codegen/src/isa/riscv64/inst/args.rs:70]().
- `FReg`: Floating-point registers (f0-f31) [cranelift/codegen/src/isa/riscv64/inst/args.rs:71]().
- `VReg`: Vector registers (v0-v31) [cranelift/codegen/src/isa/riscv64/inst/args.rs:72]().

Special registers include `zero_reg()` (x0) and `stack_reg()` (x2) [cranelift/codegen/src/isa/riscv64/inst/regs.rs:127-130]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/args.rs:69-73]()

### Vector Extension (RVV)

The backend tracks vector state through `VState`. Before emitting vector instructions, the emitter checks if the current vector state (`EmitVState`) matches the expected state. If not, a configuration instruction is emitted [cranelift/codegen/src/isa/riscv64/inst/emit.rs:39-62]().

The `VState` struct encapsulates the vector configuration, including `VType` (element width, LMUL) and `VecAvl` (Application Vector Length) [cranelift/codegen/src/isa/riscv64/inst_vector.isle:56-57](). The `expected_vstate` method in `Inst` determines if a specific vector instruction requires a particular `VState` to be active [cranelift/codegen/src/isa/riscv64/inst/emit.rs:148-220]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/emit.rs:39-62](), [cranelift/codegen/src/isa/riscv64/inst/emit.rs:148-220](), [cranelift/codegen/src/isa/riscv64/inst_vector.isle:56-57]()

---

## Code Emission

The emission process transforms `MInst` instructions into binary machine code.

### Emission Pipeline

```mermaid
graph LR
    MInst["MInst::emit()"]
    CheckVState["Check VState<br/>Inst::expected_vstate()"]
    RegToGPR["reg_to_gpr_num()"]
    MachBuffer["MachBuffer<br/>(Binary Output)"]
    
    MInst --> CheckVState
    CheckVState --> RegToGPR
    RegToGPR --> MachBuffer
```

**EmitState:**
The `EmitState` struct maintains emission context, including `vstate` for vector unit configuration and `frame_layout` for stack management [cranelift/codegen/src/isa/riscv64/inst/emit.rs:48-62]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/emit.rs:28-62]()

---

## Immediate Encoding

RISC-V instructions use 12-bit signed immediates (`Imm12`) or 20-bit upper immediates (`Imm20`). Large 64-bit constants are materialized using `lui` and `addi` sequences, or loaded via `LoadInlineConst` if they cannot be formed by two instructions [cranelift/codegen/src/isa/riscv64/inst/mod.rs:139-188]().

Sources: [cranelift/codegen/src/isa/riscv64/inst/mod.rs:139-188]()

---

## Native Feature Detection

For host-based JIT compilation, Wasmtime detects CPU features at runtime.
- **s390x**: Uses the `stfle` (Store Facility List Extended) instruction to check bits for `mie3`, `mie4`, `vxrs_ext2`, etc [cranelift/native/src/lib.rs:129-157]().
- **RISC-V**: Uses Linux `hwcap` and `cpuinfo` via the `riscv` module [cranelift/native/src/lib.rs:161-171]().

Sources: [cranelift/native/src/lib.rs:129-171]()

---

