<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · extra page Floating Point & Vector Builders · fetched 2026-11-16 -->

# Floating Point & Vector Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ppc/altivec_instructions.pdf](docs/ppc/altivec_instructions.pdf)
- [docs/ppc/core_instructions.pdf](docs/ppc/core_instructions.pdf)
- [docs/ppc/vmx128.txt](docs/ppc/vmx128.txt)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)

</details>



## Purpose and Scope

This page documents the **floating point and vector instruction builders** responsible for translating PowerPC floating-point (`fp`) and VMX128 SIMD instructions into portable C++ code using SIMD intrinsics via the [simde](https://github.com/simd-everywhere/simde) library. It details core builders such as `build_fadd`, `build_fmadd`, and `build_vaddfp`, the use of specialized lookup tables like `FrsqrteLUT` for reciprocal square root estimates, management of the CSR flush mode for floating point and vector instructions, and tables like `VectorMaskL`/`VectorMaskR` supporting vector boolean masking.

This page covers implementation details, data flow through the recompilation pipeline, key functions, and architectural interactions.

Related Pages:
- [Memory & Load/Store Builders](src/codegen/builders/memory.cpp)
- [Control Flow & Branch Builders](src/codegen/builders/control_flow.cpp)
- [Arithmetic & Logical Builders](src/codegen/builders/arithmetic.cpp)
- [Instruction Dispatch System](src/codegen/instruction_dispatch.cpp)

---

## System Architecture

### Integration within the Static Recompilation Pipeline

The floating point and vector instruction builders are invoked by the core dispatch system when encountering PPC instructions related to scalar floating point or vector (VMX128) operations. The dispatch employs an opcode-to-builder mapping which binds each PowerPC instruction to its corresponding builder function receiving a `BuilderContext` parameter. This context encapsulates the current instruction, emitting streams, and relevant runtime state such as the current CSR (Control/Status Register) flush mode.

```mermaid
graph TB
    subgraph "Instruction Dispatch"
        Dispatch["DispatchInstruction()<br/>src/codegen/builders.h:25"]
        Table["Static Dispatch Table<br/>src/codegen/instruction_dispatch.cpp:26-198"]
    end

    subgraph "Builder Context"
        BuilderCtx["BuilderContext<br/>src/codegen/builders/builder_context.h:28-160"]
        Locals["RecompilerLocalVariables<br/>src/codegen/builders/builder_context.h:28-55"]
        CSRState["CSRState (enum class)<br/>src/codegen/builders/builder_context.h:57-68"]
        EmitCtx["EmitContext (code emission utilities)<br/>src/codegen/builders/builder_context.cpp"]
    end

    subgraph "Floating Point Builders"
        FPSign["build_fabs, build_fneg, build_fnabs<br/>src/codegen/builders/floating_point.cpp:21-40"]
        FPArith["build_fadd, build_fmul, build_fdiv, build_fsub<br/>src/codegen/builders/floating_point.cpp:128-186"]
        FPConv["build_fcfid, build_fctid, build_fctidz<br/>src/codegen/builders/floating_point.cpp:52-75"]
        FPFMA["build_fmadd, build_fmsub, build_fnmadd<br/>src/codegen/builders/floating_point.cpp"]
    end

    subgraph "Vector Builders"
        VecFP["build_vaddfp, build_vmulfp128, build_vmaddfp, build_vnmsubfp<br/>src/codegen/builders/vector.cpp:75-114"]
        VecDotProd["build_vmsum3fp128, build_vdotfp128<br/>src/codegen/builders/vector.cpp"]
        VecMaskTables["VectorMaskL / VectorMaskR lookup tables<br/>src/codegen/builders/vector.cpp"]
        FrsqrteLUT["FrsqrteLUT Lookup Table<br/>src/codegen/builders/vector.cpp"]
    end

    subgraph "Helpers & Modes"
        FlushMode["emit_set_flush_mode() — manages CSRState flush mode<br/>src/codegen/builders/context.cpp:302-311"]
        RecordForm["Helpers: isRecordForm(), emitRecordFormCompare() for '.' instructions<br/>src/codegen/builders/helpers.h:63-84"]
    end
    
    subgraph "Output"
        CppCode["Generated C++ Code using simde SIMD intrinsics"]
    end

    Dispatch --> Table
    Table --> BuilderCtx

    BuilderCtx --> CSRState
    BuilderCtx --> Locals
    BuilderCtx --> EmitCtx

    BuilderCtx --> FPSign
    BuilderCtx --> FPArith
    BuilderCtx --> FPConv
    BuilderCtx --> FPFMA

    BuilderCtx --> VecFP
    BuilderCtx --> VecDotProd
    BuilderCtx --> VecMaskTables
    BuilderCtx --> FrsqrteLUT

    FPSign --> FlushMode
    FPArith --> FlushMode
    FPFMA --> FlushMode
    VecFP --> FlushMode

    FlushMode --> CppCode
    RecordForm --> CppCode
```

**Sources:**  
[src/codegen/instruction_dispatch.cpp:26-198](),  
[src/codegen/builders/builder_context.h:28-160](),  
[src/codegen/builders/floating_point.cpp:21-190](),  
[src/codegen/builders/vector.cpp:1-141](),  
[src/codegen/builders/context.cpp:302-311](),  
[src/codegen/builders/helpers.h:63-84]()

---

## Floating Point Builders

### Overview

Floating point builders translate PowerPC scalar floating-point instructions into portable C++ floating point arithmetic or conversion code. They access the instruction operands from the `BuilderContext` and emit corresponding C++ expressions involving double-precision (`f64`) or single-precision (`f32`) floating-point member access to registers.

Builders like `build_fadd`, `build_fmul`, and `build_fdiv` perform straightforward C++ arithmetic expressions, while others like `build_fctid` or `build_fctidz` handle corner cases like NaN and bounds checks.

Builders consistently invoke `emit_set_flush_mode(false)` early to set CSR flush mode to **FPU mode**, which disables flush-to-zero. This preserves denormals during scalar FP operations, matching PPC FP semantics.

Example: `build_fadd` emits the addition pattern:

```cpp
ctx.emit_set_flush_mode(false);
ctx.println("\t{}.f64 = {}.f64 + {}.f64;", ctx.f(ctx.insn.operands[0]),
            ctx.f(ctx.insn.operands[1]), ctx.f(ctx.insn.operands[2]));
```

### Floating Point Categories

| Category           | Example Functions                                 | Typical PPC Instructions           |
|--------------------|-------------------------------------------------|----------------------------------|
| Sign Manipulation   | `build_fabs`, `build_fneg`, `build_fnabs`         | `fabs`, `fneg`, `fnabs`            |
| Move & Conversion   | `build_fmr`, `build_fcfid`, `build_fctid`, `build_fctidz` | `fmr`, `fcfid`, `fctid`, `fctidz` |
| Comparison         | `build_fcmpu`, `build_fcmpo`                       | `fcmpu`, `fcmpo`                   |
| Basic Arithmetic    | `build_fadd`, `build_fsub`, `build_fmul`, `build_fdiv` | `fadd`, `fsub`, `fmul`, `fdiv`     |
| Fused Multiply-Add | `build_fmadd`, `build_fmsub`, `build_fnmadd`        | `fmadd`, `fmsub`, `fnmadd`         |

### CSR Flush Mode Management for Floating Point

The `BuilderContext` tracks CSR flush mode using an enum class:

```cpp
enum class CSRState {
  Unknown,   // Initial or after function call; uncertain state
  FPU,       // Flush-to-zero disabled (denormals preserved)
  VMX        // Flush-to-zero enabled (for vector instructions)
};
```

- Scalar FP instructions set flush mode to FPU mode (`emit_set_flush_mode(false)`).
- The state machine avoids redundant CSR changes by emitting mode switch code only when the mode really changes.

The CSR flush mode state transitions:

```mermaid
stateDiagram-v2
    [*] --> Unknown : Function start
    Unknown --> FPU : set_flush_mode(false) (conditional emit)
    Unknown --> VMX : set_flush_mode(true) (conditional emit)
    FPU --> VMX : set_flush_mode(true) (emit mode change)
    VMX --> FPU : set_flush_mode(false) (emit mode change)
    FPU --> Unknown: after function call (CSRs may be modified)
    VMX --> Unknown: after function call (CSRs may be modified)
    FPU --> FPU : no emit (already in FPU)
    VMX --> VMX : no emit (already in VMX)
```

This flush mode management optimizes for minimal CSR state instructions in generated code, improving runtime performance and correctness.

### Conversion and Special Cases

Builders for conversions add explicit handling of floating-point edge cases to match PPC semantics:

- `build_fctid` handles NaN inputs by returning `0x8000000000000000ULL` and clamps to `LLONG_MAX`.
- `build_fctiwz` similarly manages single-precision integer conversion with truncation and saturation.
- `build_frsp` forces rounding to single precision by casting to `float` and back to `double`.

---

## Vector Builders

### Overview of VMX128 Vector ISA

The Xbox 360’s VMX128 extension expands the PowerPC vector unit from 32 to 128 vector registers (`v0` through `v127`). These vectors are 16-byte wide and are used heavily in graphics and multimedia code. 

The builders translate VMX128 instructions into calls to the simde library, which provides portable SIMD intrinsics abstraction over x86 SSE and other architectures.

### Core Vector Floating Point Builders

Builders such as `build_vaddfp`, `build_vmulfp128`, `build_vmaddfp`, and `build_vnmsubfp` emit C++ code utilizing simde’s SSE intrinsics:

- They call `emit_set_flush_mode(true)` to set the CSR flush mode to **VMX mode**, enabling flush-to-zero for denormals in vector FP.
- Unary and binary vector operators are emitted using helper methods in `BuilderContext`.

Example `build_vaddfp` use:

```cpp
bool build_vaddfp(BuilderContext& ctx) {
  ctx.emit_set_flush_mode(true);
  ctx.emit_vec_fp_binary("add"); // emits simde_mm_add_ps for vectors
  return true;
}
```

The `build_vmaddfp` builder emits a fused multiply-add pattern:

```cpp
ctx.emit_set_flush_mode(true);
ctx.println(
    "\tsimde_mm_store_ps({}.f32, simde_mm_add_ps(simde_mm_mul_ps(simde_mm_load_ps({}.f32), "
    "simde_mm_load_ps({}.f32)), simde_mm_load_ps({}.f32)));",
    ctx.v(ctx.insn.operands[0]), ctx.v(ctx.insn.operands[1]), ctx.v(ctx.insn.operands[2]),
    ctx.v(ctx.insn.operands[3]));
```

### Vector Mask Lookup Tables

The VMX128 instruction set sometimes requires lookup tables for boolean masks in vector operations:

- `VectorMaskL` and `VectorMaskR` are precomputed lookup tables mapping bit indices to masks.
- These masks are used in instructions controlling lane-wise operations or boolean selections.

These tables help generate fast constant masks without runtime computation.

### FrsqrteLUT: Reciprocal Square Root Estimate LUT

The reciprocal square root estimate (`frsqrte`) instruction is used to rapidly approximate 1/sqrt(x) in PPC vector code.

- `FrsqrteLUT` is a lookup table used by builders emulating this instruction to produce hardware-accurate approximations.
- This LUT is incorporated into generated code or runtime data.

### Special Vector Instruction Builders: Dot Product

VMX128 supports specialized 3- and 4-element vector dot product instructions.

- Masks control which elements to multiply and where to store the results in the destination vector.
- For example, mask `0xEF` encodes multiplication of elements `y, z, w` with a broadcast of the result.
- The builder emits `simde_mm_dp_ps` calls with appropriate masks.

Example excerpt for 3-element dot product builder:

```cpp
// 0xEF mask: dot product of y,z,w elements, broadcast result
simde_mm_store_ps(vD.f32, simde_mm_dp_ps(simde_mm_load_ps(vA.f32), simde_mm_load_ps(vB.f32), 0xEF));
```

This masking matches the VMX128 bit mappings and simde intrinsic semantics.

### CSR Flush Mode for Vector Instructions

VMX128 vector builders set flush mode to **true** (VMX mode), differing from scalar FP builders. This ensures vector FP behavior matches PPC hardware by enabling flush-to-zero (denormals flushed):

```cpp
ctx.emit_set_flush_mode(true);
```

---

## Implementation Patterns and Helpers

### Record Form Detection for Vector Compare Instructions

Some PPC instructions have "record" forms, indicated by a `.` suffix (e.g., `vmaxfp.`), which cause them to update condition register bits (typically CR6).

- The helper `isRecordForm(const ppc_insn& insn)` checks if the opcode contains a '.' (indicating record form).
- `emitRecordFormCompare(BuilderContext&)` emits condition register update code when applicable.
- This pattern is important in vector comparisons where flags are set based on element-wise results.

### Helper Methods for Code Emission

Common builder helper methods in `BuilderContext` and helpers.h include:

| Helper                         | Purpose                                             |
|-----------------------------|--------------------------------------------------|
| `emit_set_flush_mode(bool vmx_mode)` | Emits code to set CSR flush-to-zero mode, skipping if unchanged |
| `emit_vec_fp_binary(string op)` | Emits vector floating point binary operation (add, sub, mul, etc.) via simde intrinsics |
| `emit_vec_fp_unary_expr(string expr)` | Emits a unary vector floating point expression |
| `isRecordForm(insn)`             | Checks if an instruction is a record form (ends with '.') for condition register updates |
| `emitRecordFormCompare(ctx)`     | Emits C++ code to update CR6 condition register on record form vector compares |

These helpers abstract common patterns simplifying individual builder functions.

---

## SIMD Constants Reference

The vector builder code makes use of key hard-coded constants reflecting IEEE 754 encoding and SSE semantics:

| Constant    | Value       | Semantic Meaning                                       | Reference Lines          |
|-------------|-------------|-------------------------------------------------------|-------------------------|
| `0x80000000`| Sign bit mask | IEEE 754 sign bit for 32-bit floating point          | vector.cpp:44           |
| `0x7F800000`| Exponent mask | IEEE 754 exponent bits for 32-bit floating point     | vector.cpp:48           |
| `0x40400000`| Encoding for 3.0f| D3D NormShort encoding bias (used in vector ops)   | vector.cpp:51           |
| `0xEF`      | Dot product mask | Vector dot product mask for y,z,w elements with broadcast | vector.cpp:39            |
| `0xFF`      | Dot product mask | Full 4-element dot product mask broadcast            | vector.cpp:41           |
| `0x7C00`    | Half-float exponent mask | FP16 exponent bits for half to single conversion | vector.cpp:54           |

These constants support efficient generation of vector intrinsics without runtime bit manipulations.

---

## Summary

This page has detailed the floating point and vector instruction builders in the ReXGlue SDK static recompilation framework. We covered:

- Scalar floating-point instruction builders that emit C++ arithmetic/conversion code with precise CSR flush mode control.
- VMX128 vector builders leveraging simde SIMD intrinsics to implement vector arithmetic, fused multiply-add, reciprocal square root estimates, and dot products.
- CSR flush mode management via `BuilderContext` to switch between scalar FPU and vector VMX floating point modes, optimizing generated code.
- Lookup tables (`VectorMaskL`, `VectorMaskR`, `FrsqrteLUT`) and special handling for vector boolean masks and scalar approximations.
- Common builder helpers for record form detection and condition register updates.

Together, these builders implement the PPC floating point and VMX128 instruction semantics in a portable, optimized manner using portable SIMD intrinsics in the generated C++ code.

---

## References to Code Locations

| Topic                                    | File & Lines                                      |
|------------------------------------------|--------------------------------------------------|
| Instruction dispatch table (FP & vector) | `src/codegen/instruction_dispatch.cpp:26-198`    |
| Floating point instruction builders      | `src/codegen/builders/floating_point.cpp:21-190` |
| Vector instruction builders and utilities | `src/codegen/builders/vector.cpp:1-141`           |
| BuilderContext and CSR flush mode state  | `src/codegen/builders/builder_context.h:28-160`  |
| CSR flush mode emission                   | `src/codegen/builders/context.cpp:302-311`        |
| Helpers (record form detection, CR ops) | `src/codegen/builders/helpers.h:63-84`            |

**Sources:**  
[src/codegen/instruction_dispatch.cpp:26-198](),  
[src/codegen/builders/builder_context.h:28-160](),  
[src/codegen/builders/floating_point.cpp:21-190](),  
[src/codegen/builders/vector.cpp:1-141](),  
[src/codegen/builders/context.cpp:302-311](),  
[src/codegen/builders/helpers.h:63-84]()

---

