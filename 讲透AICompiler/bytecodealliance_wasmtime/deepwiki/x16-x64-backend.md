<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page x64 Backend · fetched 2026-11-17 -->

# x64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [cranelift/assembler-x64/meta/src/dsl.rs](cranelift/assembler-x64/meta/src/dsl.rs)
- [cranelift/assembler-x64/meta/src/dsl/custom.rs](cranelift/assembler-x64/meta/src/dsl/custom.rs)
- [cranelift/assembler-x64/meta/src/dsl/encoding.rs](cranelift/assembler-x64/meta/src/dsl/encoding.rs)
- [cranelift/assembler-x64/meta/src/dsl/format.rs](cranelift/assembler-x64/meta/src/dsl/format.rs)
- [cranelift/assembler-x64/meta/src/generate.rs](cranelift/assembler-x64/meta/src/generate.rs)
- [cranelift/assembler-x64/meta/src/generate/format.rs](cranelift/assembler-x64/meta/src/generate/format.rs)
- [cranelift/assembler-x64/meta/src/generate/inst.rs](cranelift/assembler-x64/meta/src/generate/inst.rs)
- [cranelift/assembler-x64/meta/src/generate/operand.rs](cranelift/assembler-x64/meta/src/generate/operand.rs)
- [cranelift/assembler-x64/meta/src/instructions.rs](cranelift/assembler-x64/meta/src/instructions.rs)
- [cranelift/assembler-x64/meta/src/instructions/add.rs](cranelift/assembler-x64/meta/src/instructions/add.rs)
- [cranelift/assembler-x64/meta/src/instructions/and.rs](cranelift/assembler-x64/meta/src/instructions/and.rs)
- [cranelift/assembler-x64/meta/src/instructions/cmp.rs](cranelift/assembler-x64/meta/src/instructions/cmp.rs)
- [cranelift/assembler-x64/meta/src/instructions/cvt.rs](cranelift/assembler-x64/meta/src/instructions/cvt.rs)
- [cranelift/assembler-x64/meta/src/instructions/mov.rs](cranelift/assembler-x64/meta/src/instructions/mov.rs)
- [cranelift/assembler-x64/meta/src/instructions/mul.rs](cranelift/assembler-x64/meta/src/instructions/mul.rs)
- [cranelift/assembler-x64/meta/src/instructions/or.rs](cranelift/assembler-x64/meta/src/instructions/or.rs)
- [cranelift/assembler-x64/meta/src/instructions/sub.rs](cranelift/assembler-x64/meta/src/instructions/sub.rs)
- [cranelift/assembler-x64/meta/src/instructions/xor.rs](cranelift/assembler-x64/meta/src/instructions/xor.rs)
- [cranelift/assembler-x64/src/api.rs](cranelift/assembler-x64/src/api.rs)
- [cranelift/assembler-x64/src/custom.rs](cranelift/assembler-x64/src/custom.rs)
- [cranelift/assembler-x64/src/fixed.rs](cranelift/assembler-x64/src/fixed.rs)
- [cranelift/assembler-x64/src/fuzz.rs](cranelift/assembler-x64/src/fuzz.rs)
- [cranelift/assembler-x64/src/gpr.rs](cranelift/assembler-x64/src/gpr.rs)
- [cranelift/assembler-x64/src/imm.rs](cranelift/assembler-x64/src/imm.rs)
- [cranelift/assembler-x64/src/inst.rs](cranelift/assembler-x64/src/inst.rs)
- [cranelift/assembler-x64/src/lib.rs](cranelift/assembler-x64/src/lib.rs)
- [cranelift/assembler-x64/src/mem.rs](cranelift/assembler-x64/src/mem.rs)
- [cranelift/assembler-x64/src/rex.rs](cranelift/assembler-x64/src/rex.rs)
- [cranelift/codegen/meta/src/gen_asm.rs](cranelift/codegen/meta/src/gen_asm.rs)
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
- [cranelift/codegen/src/isa/x64/inst/external.rs](cranelift/codegen/src/isa/x64/inst/external.rs)
- [cranelift/codegen/src/isa/x64/inst/mod.rs](cranelift/codegen/src/isa/x64/inst/mod.rs)
- [cranelift/codegen/src/isa/x64/lower.isle](cranelift/codegen/src/isa/x64/lower.isle)
- [cranelift/codegen/src/isa/x64/lower.rs](cranelift/codegen/src/isa/x64/lower.rs)
- [cranelift/codegen/src/isa/x64/lower/isle.rs](cranelift/codegen/src/isa/x64/lower/isle.rs)
- [cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs](cranelift/codegen/src/isa/x64/lower/isle/generated_code.rs)
- [cranelift/codegen/src/isle_prelude.rs](cranelift/codegen/src/isle_prelude.rs)
- [cranelift/codegen/src/machinst/abi.rs](cranelift/codegen/src/machinst/abi.rs)
- [cranelift/codegen/src/machinst/isle.rs](cranelift/codegen/src/machinst/isle.rs)
- [cranelift/codegen/src/prelude.isle](cranelift/codegen/src/prelude.isle)
- [cranelift/filetests/filetests/isa/x64/fcvt.clif](cranelift/filetests/filetests/isa/x64/fcvt.clif)
- [cranelift/filetests/filetests/isa/x64/simd-bitselect.clif](cranelift/filetests/filetests/isa/x64/simd-bitselect.clif)
- [cranelift/filetests/filetests/isa/x64/simd-comparison-legalize.clif](cranelift/filetests/filetests/isa/x64/simd-comparison-legalize.clif)
- [cranelift/filetests/filetests/isa/x64/simd-logical-compile-avx.clif](cranelift/filetests/filetests/isa/x64/simd-logical-compile-avx.clif)
- [cranelift/filetests/filetests/isa/x64/simd-logical-compile.clif](cranelift/filetests/filetests/isa/x64/simd-logical-compile.clif)
- [crates/test-programs/src/bin/async_readiness.rs](crates/test-programs/src/bin/async_readiness.rs)
- [src/lib.rs](src/lib.rs)
- [tests/all/cli_tests/issue-10353.wat](tests/all/cli_tests/issue-10353.wat)
- [tests/disas/load-store/x64/load_store_dynamic_kind_i64_index_0_guard_no_spectre_i8_access_0xffff0000_offset.wat](tests/disas/load-store/x64/load_store_dynamic_kind_i64_index_0_guard_no_spectre_i8_access_0xffff0000_offset.wat)
- [tests/disas/winch/x64/store/oob.wat](tests/disas/winch/x64/store/oob.wat)
- [tests/misc_testsuite/winch/oob.wast](tests/misc_testsuite/winch/oob.wast)

</details>



This document describes the x64 backend implementation in Cranelift, which translates Cranelift IR (CLIF) into x86-64 machine instructions. For information about other architecture backends, see [Architecture Backends](#4.1.5). For details about the overall Cranelift compilation system, see [Cranelift Compiler](#4.1).

The x64 backend implements the `LowerBackend` trait and is responsible for instruction selection, addressing mode construction, register allocation interface, and binary code emission. It uses ISLE (Instruction Selection Language for Everybody) for most lowering rules while maintaining Rust implementations for complex instruction sequences.

## Backend Architecture

### Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        LowerBackend["X64Backend<br/>implements LowerBackend"]
        lower_fn["lower()"]
        lower_branch_fn["lower_branch()"]
    end
    
    subgraph "ISLE Integration"
        IsleContext["IsleContext"]
        generated_lower["generated_code::constructor_lower()"]
        generated_branch["generated_code::constructor_lower_branch()"]
    end
    
    subgraph "Instruction Components"
        Inst["Inst (MInst)"]
        Amode["Amode<br/>ImmReg | ImmRegRegShift | RipRelative"]
        RegMem["RegMem<br/>Reg | Mem"]
        SyntheticAmode["SyntheticAmode"]
    end
    
    subgraph "Code Generation"
        emit_fn["emit()"]
        MachBuffer["MachBuffer"]
        assembler["cranelift_assembler_x64"]
    end
    
    subgraph "ABI & Register Allocation"
        X64ABIMachineSpec["X64ABIMachineSpec"]
        X64Callee["X64Callee"]
    end
    
    LowerBackend --> lower_fn
    LowerBackend --> lower_branch_fn
    lower_fn --> IsleContext
    lower_branch_fn --> IsleContext
    IsleContext --> generated_lower
    IsleContext --> generated_branch
    generated_lower --> Inst
    generated_branch --> Inst
    
    Inst --> Amode
    Inst --> RegMem
    Amode --> SyntheticAmode
    
    Inst --> emit_fn
    emit_fn --> MachBuffer
    emit_fn --> assembler
    
    X64ABIMachineSpec --> X64Callee
```

**Sources:** [cranelift/codegen/src/isa/x64/lower.rs:322-353](), [cranelift/codegen/src/isa/x64/inst/mod.rs:1-63](), [cranelift/codegen/src/isa/x64/lower/isle.rs:1-29]()

## Instruction Lowering Pipeline

The lowering process transforms CLIF instructions into x64 machine instructions through a multi-stage pipeline:

| Stage | Component | Description |
|-------|-----------|-------------|
| 1. Pattern Matching | ISLE rules in `lower.isle` | Matches CLIF opcodes to x64 instruction patterns |
| 2. Addressing Mode Construction | `lower_to_amode()`, `to_amode` | Constructs efficient addressing modes from memory operations |
| 3. Instruction Creation | Inst constructors | Creates typed x64 instruction instances |
| 4. Register Allocation Interface | `get_operands()` | Provides register use/def information to regalloc2 |
| 5. Emission | `emit()` | Encodes instructions to binary machine code |

### Lowering Entry Points

```mermaid
graph LR
    subgraph "Lower Context"
        Lower["Lower&lt;Inst&gt;"]
    end
    
    subgraph "Backend Implementation"
        X64Backend["X64Backend"]
        isle_lower["isle::lower()"]
        isle_lower_branch["isle::lower_branch()"]
    end
    
    subgraph "ISLE Generated"
        constructor_lower["constructor_lower()"]
        constructor_lower_branch["constructor_lower_branch()"]
        isle_rules["1000+ ISLE rules<br/>lower.isle"]
    end
    
    subgraph "Helper Functions"
        lower_to_amode["lower_to_amode()"]
        is_mergeable_load["is_mergeable_load()"]
        put_input_in_reg["put_input_in_reg()"]
    end
    
    Lower -->|"lower(inst)"| X64Backend
    Lower -->|"lower_branch(inst)"| X64Backend
    X64Backend --> isle_lower
    X64Backend --> isle_lower_branch
    isle_lower --> constructor_lower
    isle_lower_branch --> constructor_lower_branch
    constructor_lower --> isle_rules
    constructor_lower_branch --> isle_rules
    
    isle_rules --> lower_to_amode
    isle_rules --> is_mergeable_load
    isle_rules --> put_input_in_reg
```

**Sources:** [cranelift/codegen/src/isa/x64/lower.rs:322-353](), [cranelift/codegen/src/isa/x64/lower/isle.rs:1-29](), [cranelift/codegen/src/isa/x64/lower.isle:1-20]()

The `X64Backend::lower()` method creates an `IsleContext` and delegates to ISLE-generated code. The ISLE rules in `lower.isle` define pattern-matching rules for each CLIF opcode.

## Addressing Modes

The x64 backend implements sophisticated addressing mode construction to minimize instruction count.

### Amode Enum

```mermaid
graph TD
    Amode["Amode enum"]
    ImmReg["ImmReg<br/>base + simm32<br/>flags: MemFlags"]
    ImmRegRegShift["ImmRegRegShift<br/>base + index*2^shift + simm32<br/>flags: MemFlags"]
    RipRelative["RipRelative<br/>PC-relative to MachLabel"]
    
    Amode --> ImmReg
    Amode --> ImmRegRegShift
    Amode --> RipRelative
    
    ImmReg -->|"example"| ex1["mov [rbx + 42], rax"]
    ImmRegRegShift -->|"example"| ex2["mov [rbx + rcx*8 + 42], rax"]
    RipRelative -->|"example"| ex3["mov [rip + label], rax"]
```

**Sources:** [cranelift/codegen/src/isa/x64/inst.isle:419-437](), [cranelift/codegen/src/isa/x64/inst/args.rs:336-395]()

### Addressing Mode Construction

The `to_amode` and `to_amode_add` functions in ISLE implement sophisticated constant folding and pattern matching. The `lower_to_amode()` function at [cranelift/codegen/src/isa/x64/lower.rs:232-317]() provides Rust-based amode construction with additional optimizations:

- Detects `iadd` patterns and attempts to fold shifts (limited to shift amounts ≤ 3) [cranelift/codegen/src/isa/x64/lower.rs:207-215]()
- Identifies constants through `uextend` operations
- Handles memory flags attachment

**Sources:** [cranelift/codegen/src/isa/x64/lower.isle:880-955](), [cranelift/codegen/src/isa/x64/lower.rs:232-317]()

## Load Sinking and Mergeability

The x64 backend implements load sinking to merge memory operations into ALU instructions:

```mermaid
graph LR
    subgraph "Load Merging Decision"
        is_mergeable_load["is_mergeable_load()"]
        checks["Checks:<br/>- Single use<br/>- Min 32-bit load<br/>- Little-endian<br/>- Load opcode"]
    end
    
    subgraph "Lowering Rules"
        iadd_rule["iadd x (sinkable_load y)"]
        result["x64_add ty x y"]
    end
    
    subgraph "Instruction Forms"
        alu_rr["ALU reg, reg"]
        alu_rm["ALU reg, [mem]"]
    end
    
    is_mergeable_load --> checks
    checks -->|"mergeable"| iadd_rule
    iadd_rule --> result
    result --> alu_rm
    checks -->|"not mergeable"| alu_rr
```

**Sources:** [cranelift/codegen/src/isa/x64/lower.rs:111-157](), [cranelift/codegen/src/isa/x64/lower.isle:100-103]()

The `is_mergeable_load()` function at [cranelift/codegen/src/isa/x64/lower.rs:111-157]() determines if a load can be merged:

1. Verifies single input to the load instruction [cranelift/codegen/src/isa/x64/lower.rs:115-118]()
2. Checks `MergeableLoadSize` constraint (typically `Min32` to prevent partial-page loads) [cranelift/codegen/src/isa/x64/lower.rs:121-127]()
3. Ensures little-endian memory access [cranelift/codegen/src/isa/x64/lower.rs:130-134]()
4. Confirms the instruction is a `Load` opcode [cranelift/codegen/src/isa/x64/lower.rs:139-154]()

## Instruction Representation

### Inst Enum Structure

The `Inst` enum (aliased as `MInst` in ISLE) at [cranelift/codegen/src/isa/x64/inst/mod.rs:39]() represents all x64 machine instructions. Key instruction categories include:

| Category | Examples | Location |
|----------|----------|----------|
| Pseudo-instructions | `CheckedSRemSeq`, `CheckedSRemSeq8` | [cranelift/codegen/src/isa/x64/inst.isle:13-30]() |
| Conditional moves | `XmmCmove` | [cranelift/codegen/src/isa/x64/inst.isle:46-50]() |
| Conversions | `CvtUint64ToFloatSeq`, `CvtFloatToSintSeq` | [cranelift/codegen/src/isa/x64/inst.isle:64-87]() |
| Control flow | `JmpKnown`, `JmpCond`, `CallKnown` | [cranelift/codegen/src/isa/x64/inst.isle:100-171]() |
| Atomics | `AtomicRmwSeq`, `Atomic128RmwSeq` | [cranelift/codegen/src/isa/x64/inst.isle:225-270]() |
| External (assembler) | `External { inst: AssemblerInst }` | [cranelift/codegen/src/isa/x64/inst.isle:327]() |

### Instruction Constructors

Helper constructors in [cranelift/codegen/src/isa/x64/inst/mod.rs:123-373]() provide typed interfaces:

- `Inst::nop(len)` - Variable-length NOP (1-9 bytes) [cranelift/codegen/src/isa/x64/inst/mod.rs:124-139]()
- `Inst::imm(size, value, dst)` - Immediate load with size optimization [cranelift/codegen/src/isa/x64/inst/mod.rs:163-194]()
- `Inst::addq_mi(dst, simm32)` - Signed 32-bit immediate addition [cranelift/codegen/src/isa/x64/inst/mod.rs:141-148]()

**Sources:** [cranelift/codegen/src/isa/x64/inst/mod.rs:39-373](), [cranelift/codegen/src/isa/x64/inst.isle:8-328]()

## Instruction Emission and Encoding

### Emission Pipeline

The emission process converts `Inst` values into binary x64 machine code through a two-layer architecture:

```mermaid
graph TB
    subgraph "Instruction Layer"
        Inst["Inst enum"]
        is_available["is_available()"]
        pseudo["Pseudo-instructions<br/>CheckedSRemSeq<br/>XmmMinMaxSeq<br/>StackProbeLoop"]
        external["External { inst }<br/>Wraps AssemblerInst"]
    end
    
    subgraph "Emission Dispatch"
        emit["emit()"]
        match_inst["match inst"]
    end
    
    subgraph "Cranelift Encoding"
        emit_signed_cvt["emit_signed_cvt()"]
        one_way_jmp["one_way_jmp()"]
        cond_jmp["cond_jmp()"]
        uncond_jmp["uncond_jmp()"]
    end
    
    subgraph "External Assembler"
        asm_inst["cranelift_assembler_x64::Inst"]
        asm_encode["inst.encode()"]
    end
    
    subgraph "Output Buffer"
        MachBuffer["MachBuffer&lt;Inst&gt;"]
        add_reloc["add_reloc()"]
    end
    
    Inst --> is_available
    is_available --> emit
    emit --> match_inst
    match_inst --> pseudo
    match_inst --> external
    
    pseudo --> emit_signed_cvt
    pseudo --> one_way_jmp
    
    external --> asm_inst
    asm_inst --> asm_encode
    
    emit_signed_cvt --> MachBuffer
    one_way_jmp --> MachBuffer
    asm_encode --> MachBuffer
    
    emit --> add_reloc
```

**Sources:** [cranelift/codegen/src/isa/x64/inst/emit.rs:1-162](), [cranelift/codegen/src/isa/x64/inst/mod.rs:66-119]()

The `emit()` function at [cranelift/codegen/src/isa/x64/inst/emit.rs:162]() first validates feature availability via `is_available()` [cranelift/codegen/src/isa/x64/inst/mod.rs:71-118](), then dispatches based on instruction type. Most simple instructions use the external assembler (`cranelift_assembler_x64`), while complex sequences are emitted by Cranelift directly.

### Encoding Helpers

For pseudo-instructions that emit multiple machine instructions, Cranelift provides encoding helpers:

| Helper Function | Purpose | Example Output |
|----------------|---------|----------------|
| `emit_signed_cvt()` | Sign-extending conversions | `cvtsi2sdq %src, %dst` [cranelift/codegen/src/isa/x64/inst/emit.rs:10-29]() |
| `one_way_jmp()` | Conditional jump without fallthrough | `jcc 0f26(<label>)` [cranelift/codegen/src/isa/x64/inst/emit.rs:32-38]() |
| `cond_jmp()` | Branch with explicit taken/not-taken | Uses `add_cond_branch()` [cranelift/codegen/src/isa/x64/inst/emit.rs:42-57]() |
| `uncond_jmp()` | Unconditional jump | `jmp 0f32(<label>)` [cranelift/codegen/src/isa/x64/inst/emit.rs:88-103]() |

### Complex Instruction Sequences

Several pseudo-instructions emit multi-instruction sequences:

| Instruction | Sequence Purpose | Location |
|-------------|------------------|----------|
| `CheckedSRemSeq` | Signed remainder with -1 divisor check | [cranelift/codegen/src/isa/x64/inst.isle:20-25]() |
| `XmmMinMaxSeq` | Min/max with proper NaN handling | [cranelift/codegen/src/isa/x64/inst.isle:91-95]() |
| `StackProbeLoop` | Inline stack probing | [cranelift/codegen/src/isa/x64/inst.isle:56-58]() |
| `JmpTableSeq` | Jump table with PC-relative offsets | [cranelift/codegen/src/isa/x64/inst.isle:167-171]()

**Sources:** [cranelift/codegen/src/isa/x64/inst/emit.rs:9-103](), [cranelift/codegen/src/isa/x64/inst.isle:13-171]()

## Register Types and Operands

### Type-Safe Register Wrappers

The x64 backend uses newtype wrappers to enforce register class invariants at compile time. These are generated via the `newtype_of_reg!` macro [cranelift/codegen/src/isa/x64/inst/args.rs:35-47]().

```mermaid
graph TD
    Reg["Reg<br/>from machinst"]
    
    subgraph "Integer Registers"
        Gpr["Gpr<br/>class == RegClass::Int"]
        WritableGpr["WritableGpr"]
        GprMem["GprMem<br/>Gpr or Amode"]
    end
    
    subgraph "Vector Registers"
        Xmm["Xmm<br/>class == RegClass::Float"]
        WritableXmm["WritableXmm"]
        XmmMem["XmmMem<br/>Xmm or Amode"]
    end
    
    Reg -->|"Gpr::unwrap_new()"| Gpr
    Reg -->|"Xmm::unwrap_new()"| Xmm
    
    Gpr --> WritableGpr
    Gpr --> GprMem
    
    Xmm --> WritableXmm
    Xmm --> XmmMem
```

**Sources:** [cranelift/codegen/src/isa/x64/inst/args.rs:35-137]()

The `Gpr` and `Xmm` wrappers provide type-safe constructors (`new()`, `unwrap_new()`) [cranelift/codegen/src/isa/x64/inst/args.rs:67-88]() and ensure that registers of the wrong class cannot be used in specific instruction fields.

### RegMem and RegMemImm

The `RegMem` and `RegMemImm` types represent instruction operands that can be either registers or memory:

| Type | Variants | Usage |
|------|----------|-------|
| `RegMem` | `Reg`, `Mem { addr }` | Most ALU operations [cranelift/codegen/src/isa/x64/inst/args.rs:171-187]() |
| `RegMemImm` | `Reg`, `Mem { addr }`, `Imm { simm32 }` | Operations allowing immediates |

**Sources:** [cranelift/codegen/src/isa/x64/inst/args.rs:126-292]()

## Assembler Integration

The x64 backend uses a dual-layer approach for instruction encoding: Cranelift-native encoding for pseudo-instructions and external assembler encoding for machine instructions.

### External Instruction Wrapper

The `Inst::External` variant wraps instructions from `cranelift_assembler_x64` [cranelift/codegen/src/isa/x64/inst.isle:327]().

```mermaid
graph LR
    subgraph "Cranelift Layer"
        Inst_enum["Inst enum"]
        External["External { inst: AssemblerInst }"]
    end
    
    subgraph "Assembler Layer"
        AssemblerInst["cranelift_assembler_x64::Inst"]
        movq_mr["movq_mr"]
        addq_mi["addq_mi"]
    end
    
    subgraph "Code Generation"
        AsmCodeSink["external::AsmCodeSink"]
        encode["inst.encode()"]
        MachBuffer["MachBuffer"]
    end
    
    Inst_enum --> External
    External --> AssemblerInst
    
    AssemblerInst --> movq_mr
    AssemblerInst --> addq_mi
    
    External --> AsmCodeSink
    AsmCodeSink --> encode
    encode --> MachBuffer
```

**Sources:** [cranelift/codegen/src/isa/x64/inst/mod.rs:36-39](), [cranelift/codegen/src/isa/x64/inst/emit.rs:80-85]()

### ISLE Lowering Rules

The x64 backend defines its lowering rules in `lower.isle` and `inst.isle`. These rules use a priority-based matching system.

**Example: Integer Addition**
The rules for `iadd` [cranelift/codegen/src/isa/x64/lower.isle:80-153]() demonstrate how different forms are selected:
- Base case for 8/16-bit [cranelift/codegen/src/isa/x64/lower.isle:84-85]()
- `lea` optimization for 32/64-bit [cranelift/codegen/src/isa/x64/lower.isle:94-95]()
- Load sinking into `add` instruction [cranelift/codegen/src/isa/x64/lower.isle:100-103]()

**Sources:** [cranelift/codegen/src/isa/x64/lower.isle:1-153](), [cranelift/codegen/src/isa/x64/inst.isle:1-328]()

---

