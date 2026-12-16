<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page AArch64 Backend · fetched 2026-11-17 -->

# AArch64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [cranelift/codegen/src/isa/aarch64/abi.rs](cranelift/codegen/src/isa/aarch64/abi.rs)
- [cranelift/codegen/src/isa/aarch64/inst.isle](cranelift/codegen/src/isa/aarch64/inst.isle)
- [cranelift/codegen/src/isa/aarch64/inst/args.rs](cranelift/codegen/src/isa/aarch64/inst/args.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit.rs](cranelift/codegen/src/isa/aarch64/inst/emit.rs)
- [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs](cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/aarch64/inst/imms.rs](cranelift/codegen/src/isa/aarch64/inst/imms.rs)
- [cranelift/codegen/src/isa/aarch64/inst/mod.rs](cranelift/codegen/src/isa/aarch64/inst/mod.rs)
- [cranelift/codegen/src/isa/aarch64/inst/regs.rs](cranelift/codegen/src/isa/aarch64/inst/regs.rs)
- [cranelift/codegen/src/isa/aarch64/lower.isle](cranelift/codegen/src/isa/aarch64/lower.isle)
- [cranelift/codegen/src/isa/aarch64/lower.rs](cranelift/codegen/src/isa/aarch64/lower.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle.rs](cranelift/codegen/src/isa/aarch64/lower/isle.rs)
- [cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/aarch64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/riscv64/abi.rs](cranelift/codegen/src/isa/riscv64/abi.rs)
- [cranelift/codegen/src/isa/s390x/abi.rs](cranelift/codegen/src/isa/s390x/abi.rs)
- [cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs](cranelift/codegen/src/isa/s390x/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isa/x64/abi.rs](cranelift/codegen/src/isa/x64/abi.rs)
- [cranelift/codegen/src/isa/x64/inst.isle](cranelift/codegen/src/isa/x64/inst.isle)
- [cranelift/codegen/src/isa/x64/inst/args.rs](cranelift/codegen/src/isa/x64/inst/args.rs)
- [cranelift/codegen/src/isa/x64/inst/emit.rs](cranelift/codegen/src/isa/x64/inst/emit.rs)
- [cranelift/codegen/src/isa/x64/inst/emit_tests.rs](cranelift/codegen/src/isa/x64/inst/emit_tests.rs)
- [cranelift/codegen/src/isa/x64/inst/mod.rs](cranelift/codegen/src/isa/x64/inst/mod.rs)
- [cranelift/codegen/src/isa/x64/lower.isle](cranelift/codegen/src/isa/x64/lower.isle)
- [cranelift/codegen/src/isa/x64/lower.rs](cranelift/codegen/src/isa/x64/lower.rs)
- [cranelift/codegen/src/isa/x64/lower/isle.rs](cranelift/codegen/src/isa/x64/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isle_prelude.rs](cranelift/codegen/src/isle_prelude.rs)
- [cranelift/codegen/src/machinst/abi.rs](cranelift/codegen/src/machinst/abi.rs)
- [cranelift/codegen/src/machinst/isle.rs](cranelift/codegen/src/machinst/isle.rs)
- [cranelift/codegen/src/prelude.isle](cranelift/codegen/src/prelude.isle)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This page documents the AArch64 (ARM 64-bit) backend for Cranelift's code generator. The AArch64 backend is responsible for translating target-independent Cranelift IR instructions into executable AArch64 machine code. This includes instruction selection, register allocation coordination, code emission, and ABI compliance.

For information about the overall Cranelift architecture, see [Core Architecture and IR](). For instruction selection and lowering concepts, see [Instruction Selection and Lowering](). For other architecture backends, see [x64 Backend]() and [Other Architecture Backends]().

## Backend Architecture Overview

The AArch64 backend follows Cranelift's standard backend structure, with components organized into distinct compilation phases. The main entry point is through the `AArch64Backend` implementing the `LowerBackend` trait.

### AArch64 Lowering Pipeline
The diagram below illustrates the flow from Cranelift IR to final binary machine code, highlighting the roles of ISLE (Instruction Selection Language) and the `MInst` representation.

```mermaid
graph TD
    CLIF["Cranelift IR<br/>IRInst"]
    LowerBackend["AArch64Backend::lower()<br/>LowerBackend trait"]
    ISLEGen["generated_code::constructor_lower()<br/>ISLE-generated"]
    ISLECtx["IsleContext<br/>Context trait impl"]
    
    LowerISLE["lower.isle<br/>ISLE rules"]
    LowerRS["lower.rs<br/>get_as_extended_value<br/>lower_condcode"]
    
    InstDef["inst/mod.rs<br/>MInst enum"]
    InstISLE["inst.isle<br/>Instruction formats"]
    
    VCode["VCode<MInst><br/>Instruction sequence"]
    RegAlloc2["regalloc2<br/>Register allocation"]
    
    Emit["inst/emit.rs<br/>emit()<br/>mem_finalize()"]
    Binary["Machine Code<br/>u32 encodings"]
    
    CLIF --> LowerBackend
    LowerBackend --> ISLEGen
    ISLEGen --> ISLECtx
    ISLECtx --> LowerISLE
    ISLECtx --> LowerRS
    LowerISLE --> InstDef
    InstDef --> InstISLE
    InstDef --> VCode
    VCode --> RegAlloc2
    RegAlloc2 --> Emit
    Emit --> Binary
    
    ABI["abi.rs<br/>AArch64MachineDeps"]
    Args["inst/args.rs<br/>AMode<br/>ExtendOp"]
    
    ABI -.-> VCode
    Args -.-> InstDef
```

**Sources:** [cranelift/codegen/src/isa/aarch64/lower.rs:112-131](), [cranelift/codegen/src/isa/aarch64/inst/mod.rs:1-32](), [cranelift/codegen/src/isa/aarch64/inst.isle:1-4]()

## Instruction Representation and MInst Enum

The AArch64 backend defines machine instructions through the `MInst` enum, which is defined in ISLE and projected into Rust. Each variant corresponds to a specific AArch64 instruction format with precise operand types.

### MInst Architecture and Categories
This diagram maps the high-level instruction categories to the specific code entities defined in the ISLE specification.

```mermaid
graph TB
    MInst["MInst enum<br/>inst.isle:2-300"]
    
    ALU["ALU Instructions<br/>AluRRR: ALUOp OperandSize<br/>AluRRImm12: Imm12<br/>AluRRImmLogic: ImmLogic<br/>AluRRRShift: ShiftOpAndAmt<br/>AluRRRExtend: ExtendOp"]
    
    LoadStore["Memory Instructions<br/>ULoad8/16/32/64: AMode MemFlags<br/>Store8/16/32/64: AMode MemFlags<br/>LoadP64/StoreP64: PairAMode"]
    
    Branch["Control Flow<br/>CondBr: Cond BranchTarget<br/>Br: BranchTarget<br/>Ret/AuthenticatedRet<br/>ReturnCall: ReturnCallInfo"]
    
    FPU["FP/Vector ALU<br/>FpuRR: FPUOp1 VectorSize<br/>FpuRRR: FPUOp2 VectorSize<br/>FpuToInt: FpuToIntOp<br/>IntToFpu: IntToFpuOp"]
    
    SIMD["SIMD/Vector Ops<br/>VecRRR: VecALUOp VectorSize<br/>VecDup: VectorSize<br/>VecExtract: ScalarSize"]
    
    Special["Special/Move<br/>MovWide: MoveWideOp MoveWideConst<br/>MovK: MoveWideConst OperandSize<br/>Extend: ExtendOp<br/>CSel: Cond<br/>AtomicRMWLoop: AtomicRMWLoopOp"]
    
    MInst --> ALU
    MInst --> LoadStore
    MInst --> Branch
    MInst --> FPU
    MInst --> SIMD
    MInst --> Special
```

The `MInst` type is defined in ISLE at [cranelift/codegen/src/isa/aarch64/inst.isle:2-300]() with variants representing different instruction formats:

| Instruction Format | Purpose | Example |
|-------------------|---------|---------|
| `AluRRR` | Three-register ALU ops | `add x1, x2, x3` |
| `AluRRImm12` | Register + 12-bit immediate | `add x1, x2, #42` |
| `AluRRImmLogic` | Logical ops with bitmask immediate | `and x1, x2, #0xff` |
| `AluRRRShift` | Register with shifted operand | `add x1, x2, x3, lsl #2` |
| `AluRRRExtend` | Register with extended operand | `add x1, x2, w3, uxtw` |
| `ULoad8/16/32/64` | Unsigned loads | `ldrb w1, [x2]` |
| `Store8/16/32/64` | Stores | `str x1, [x2, #8]` |
| `LoadP64/StoreP64` | Pair loads/stores | `ldp x1, x2, [x3]` |

**Sources:** [cranelift/codegen/src/isa/aarch64/inst.isle:2-300](), [cranelift/codegen/src/isa/aarch64/inst/mod.rs:36-41]()

### Key Instruction Construction Helpers

The `Inst` type in [cranelift/codegen/src/isa/aarch64/inst/mod.rs]() provides static methods for instruction construction:

**Constant Loading:** `Inst::load_constant(rd, value)` [cranelift/codegen/src/isa/aarch64/inst/mod.rs:110-204]() generates an optimal instruction sequence:
- 16-bit immediate → `MovZ` with shift (e.g., `movz x1, #42, lsl #16`).
- Inverted 16-bit immediate → `MovN` with shift (e.g., `movn x1, #42`).
- Logical immediate pattern → `AluRRImmLogic::Orr` using the zero register [cranelift/codegen/src/isa/aarch64/inst/mod.rs:133-139]().
- Complex constants → Multi-instruction sequence using `MovZ` followed by `MovK` [cranelift/codegen/src/isa/aarch64/inst/mod.rs:171-194]().

The algorithm uses `count_zero_half_words` [cranelift/codegen/src/isa/aarch64/inst/mod.rs:95-105]() to determine whether `MovZ` or `MovN` is more efficient as the first instruction in a sequence.

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/mod.rs:95-204]()

## Lowering Pipeline

The lowering process converts Cranelift IR instructions to AArch64 `MInst` sequences through a combination of ISLE pattern matching and Rust helper code.

### ISLE Lowering Rules

The primary lowering logic is expressed in ISLE at [cranelift/codegen/src/isa/aarch64/lower.isle](). Key patterns include:

**Integer Addition:** Multiple rules for `iadd` handle different operand types:
- Base case: `(lower (iadd x y))` → `(add ty x y)` [cranelift/codegen/src/isa/aarch64/lower.isle:54-55]().
- Immediate folding: `(iadd x (imm12_from_value y))` → `(add_imm ty x y)` [cranelift/codegen/src/isa/aarch64/lower.isle:58-59]().
- Negated immediate: `(iadd x y)` with negatable `y` → `(sub_imm ty x imm12_neg)` [cranelift/codegen/src/isa/aarch64/lower.isle:66-68]().
- Extended operand: `(iadd x (extended_value_from_value y))` → `(add_extend ty x y)` [cranelift/codegen/src/isa/aarch64/lower.isle:76-77]().
- Shifted operand: `(iadd x (ishl y (iconst k)))` → `(add_shift ty x y amt)` [cranelift/codegen/src/isa/aarch64/lower.isle:84-87]().
- Multiply-add fusion: `(iadd x (imul y z))` → `(madd ty y z x)` [cranelift/codegen/src/isa/aarch64/lower.isle:95-96]().

**128-bit Operations:** For `i128` addition [cranelift/codegen/src/isa/aarch64/lower.isle:111-126](), the lowering generates a paired sequence using `add_with_flags_paired` (emits `adds`) followed by `adc_paired` (emits `adc`).

**Sources:** [cranelift/codegen/src/isa/aarch64/lower.isle:49-126]()

### Rust Lowering Helpers

The Rust lowering helpers in [cranelift/codegen/src/isa/aarch64/lower.rs]() complement ISLE rules:

**Extended Value Recognition:** `get_as_extended_value(ctx, val)` [cranelift/codegen/src/isa/aarch64/lower.rs:23-52]() pattern-matches `uextend`/`sextend` to fold into ALU extended operands. It maps internal types to `ExtendOp` variants like `SXTB`, `UXTB`, `SXTH`, `UXTH`, `SXTW`, or `UXTW` [cranelift/codegen/src/isa/aarch64/lower.rs:39-47]().

**Condition Code Translation:** 
- `lower_condcode(cc)` [cranelift/codegen/src/isa/aarch64/lower.rs:54-67]() - Maps `IntCC` to `Cond` enum (Eq, Ne, Ge, Gt, Le, Lt, Hs, Hi, Ls, Lo).
- `lower_fp_condcode(cc)` [cranelift/codegen/src/isa/aarch64/lower.rs:69-107]() - Maps `FloatCC` to `Cond` considering NZCV flags set by `FCMP`. For example, `Ordered` maps to `Cond::Vc` (V clear) and `Unordered` maps to `Cond::Vs` (V set) [cranelift/codegen/src/isa/aarch64/lower.rs:79-81]().

**Sources:** [cranelift/codegen/src/isa/aarch64/lower.rs:23-107]()

## Register Architecture and Usage

AArch64 provides 31 general-purpose registers (x0-x30), 32 SIMD/FP registers (v0-v31), and special registers. Register management is defined in [cranelift/codegen/src/isa/aarch64/inst/regs.rs]().

| Register Class | Registers | Purpose |
|---------------|-----------|---------|
| GPR Arguments | x0-x7 | Function arguments, return values [cranelift/codegen/src/isa/aarch64/abi.rs:157]() |
| GPR Temporaries | x9-x15 | Scratch registers |
| GPR Callee-save | x19-x28 | Preserved across calls [cranelift/codegen/src/isa/aarch64/abi.rs:43]() |
| Special | x29 (FP) | Frame pointer [cranelift/codegen/src/isa/aarch64/inst/emit.rs:31]() |
| Special | x30 (LR) | Link register (return address) |
| Special | xzr/wzr | Zero register [cranelift/codegen/src/isa/aarch64/inst/mod.rs:137]() |
| Special | SP | Stack pointer [cranelift/codegen/src/isa/aarch64/inst/emit.rs:30]() |

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/regs.rs](), [cranelift/codegen/src/isa/aarch64/abi.rs:157](), [cranelift/codegen/src/isa/aarch64/inst/emit.rs:30-33]()

## Addressing Modes and Memory Access

The AArch64 backend uses the `AMode` type to represent memory addressing modes. These are finalized during code emission.

**Memory Finalization:** The `mem_finalize()` function [cranelift/codegen/src/isa/aarch64/inst/emit.rs:14-92]() converts virtual addressing modes (SPOffset, FPOffset, SlotOffset, IncomingArg) to concrete modes after stack layout is known. 
- It resolves `IncomingArg` offsets using the `frame_layout` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:35-44]().
- It selects between `Unscaled` (simm9) [cranelift/codegen/src/isa/aarch64/inst/emit.rs:58-60](), `UnsignedOffset` (uimm12) [cranelift/codegen/src/isa/aarch64/inst/emit.rs:61-66](), or `RegExtended` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:68-76]() modes based on the offset's size and the access type.

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/emit.rs:14-92]()

## Code Emission and Binary Encoding

The emission phase translates `MInst` to 32-bit binary instructions via encoding functions in [cranelift/codegen/src/isa/aarch64/inst/emit.rs]().

### Encoding Function Details

- `enc_arith_rrr` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:112-118](): Encodes a 3-register arithmetic instruction by shifting opcode bits and register indices.
- `enc_arith_rr_imm12` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:120-132](): Encodes arithmetic instructions with a 12-bit immediate and an optional shift.
- `enc_conditional_br` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:168-180](): Encodes conditional branches (CBZ, CBNZ, or B.cond) using a 19-bit offset.
- `enc_move_wide` [cranelift/codegen/src/isa/aarch64/inst/emit.rs:204-221](): Encodes MOVZ and MOVN instructions with a 16-bit immediate and a shift amount.

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/emit.rs:112-221]()

## ABI Implementation

The AArch64 ABI implementation in [cranelift/codegen/src/isa/aarch64/abi.rs]() defines how parameters and results are passed between functions.

### Argument Placement
The `compute_arg_locs` function [cranelift/codegen/src/isa/aarch64/abi.rs:110-180]() implements the AAPCS64 parameter passing standard:
- GPRs x0-x7 are used for integer and pointer arguments [cranelift/codegen/src/isa/aarch64/abi.rs:157]().
- VPRs v0-v7 are used for floating-point and vector arguments [cranelift/codegen/src/isa/aarch64/abi.rs:157]().
- The return area pointer is typically passed in x8, but the Winch calling convention uses x0 [cranelift/codegen/src/isa/aarch64/abi.rs:162-176]().

### Stack Frame and Clobbers
The `compute_clobber_size` function [cranelift/codegen/src/isa/aarch64/abi.rs:41-79]() calculates the space needed for callee-saved registers. It ensures 16-byte stack alignment [cranelift/codegen/src/isa/aarch64/abi.rs:59-60](). For the `PreserveAll` ABI, it saves the full 128 bits of vector registers [cranelift/codegen/src/isa/aarch64/abi.rs:61-64](), whereas standard AAPCS64 only requires saving the bottom 8 bytes [cranelift/codegen/src/isa/aarch64/abi.rs:66-76]().

**Sources:** [cranelift/codegen/src/isa/aarch64/abi.rs:41-180]()

## Testing Infrastructure

The AArch64 backend includes comprehensive emission tests in [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs]() that verify correct binary encoding.

Example test for `ret` and `authenticated ret`:
- `Inst::Ret` → `C0035FD6` [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:38]().
- `Inst::AuthenticatedRet` (ASP) → `BF2303D5C0035FD6` [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:39-46]().
- `Inst::AluRRR` (Add w1, w2, w3) → `4100030B` [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:75-84]().

**Sources:** [cranelift/codegen/src/isa/aarch64/inst/emit_tests.rs:38-84]()

---

