<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · extra page Arithmetic & Logical Builders · fetched 2026-11-16 -->

# Arithmetic & Logical Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page documents the instruction builders responsible for translating PowerPC integer arithmetic and bitwise logical operations into C++ code for the ReXGlue SDK static recompiler. These builders handle the full range of integer arithmetic (addition, subtraction, multiplication, division), bitwise operations (AND, OR, XOR, NOT, NAND, NOR, EQV), rotate and shift instructions, and condition register updates associated with record-form instructions.

**Scope:** This page focuses exclusively on integer arithmetic and logical instructions, including how updates to CR0 (condition register field 0) are handled in record form. For floating-point and vector SIMD arithmetic, see [Floating Point & Vector Builders (2.4.4)](2.4.4). For memory operations, see [Memory & Load/Store Builders (2.4.1)](2.4.1). For control flow instructions, see [Control Flow & Branch Builders (2.4.2)](2.4.2).

---

## Builder Architecture and Dispatch

Each PowerPC arithmetic or logical instruction handled during recompilation has a matching builder function of the form:

```cpp
bool build_<instruction>(BuilderContext& ctx);
```

These builders are registered in a static dispatch table within `instruction_dispatch.cpp`, mapping PPC instruction IDs (e.g. `PPC_INST_ADD`, `PPC_INST_AND`) to builder functions (`build_add`, `build_and`, etc.).

When recompiling an instruction, `DispatchInstruction(id, ctx)` looks up and runs the appropriate builder.

The builders use the `BuilderContext` to:

- Access operands and registers.
- Emit C++ code into the output stream.
- Track local variables and MMIO base flags.
- Detect if an instruction is record form (denoted by a trailing '.' in the opcode).
- Emit condition register (CR0) updates if required.

### Dispatch Table Snippet for Arithmetic and Logical Instructions

```mermaid
graph LR
    subgraph "PowerPC Instruction IDs (src/ppc-inst.h)"
        ADD["PPC_INST_ADD"]
        SUBF["PPC_INST_SUBF"]
        MULHW["PPC_INST_MULHW"]
        DIVD["PPC_INST_DIVD"]
        AND["PPC_INST_AND"]
        OR["PPC_INST_OR"]
        XOR["PPC_INST_XOR"]
        ROTLW["PPC_INST_ROTLW"]
        SRAD["PPC_INST_SRAD"]
        CRAND["PPC_INST_CRAND"]
    end

    subgraph "Builder Functions (src/codegen/builders.h)"
        BUILD_ADD["build_add()"]
        BUILD_SUBF["build_subf()"]
        BUILD_MULHW["build_mulhw()"]
        BUILD_DIVD["build_divd()"]
        BUILD_AND["build_and()"]
        BUILD_OR["build_or()"]
        BUILD_XOR["build_xor()"]
        BUILD_ROTLW["build_rotlw()"]
        BUILD_SRAD["build_srad()"]
        BUILD_CRAND["build_crand()"]
    end
    
    ADD --> BUILD_ADD
    SUBF --> BUILD_SUBF
    MULHW --> BUILD_MULHW
    DIVD --> BUILD_DIVD
    AND --> BUILD_AND
    OR --> BUILD_OR
    XOR --> BUILD_XOR
    ROTLW --> BUILD_ROTLW
    SRAD --> BUILD_SRAD
    CRAND --> BUILD_CRAND
```

**Sources:** [src/codegen/instruction_dispatch.cpp:29-105](), [src/codegen/builders.h:40-150]()

---

## Register and Operand Access

Builders uniformly access operands and registers via `BuilderContext` methods to abstract variations in local variable storage and to facilitate optimization.

| Accessor          | Description                                             |
|-------------------|---------------------------------------------------------|
| `ctx.r(index)`    | General-purpose register (GPR) accessed as 64-bit value |
| `ctx.f(index)`    | Floating-point register (FPR) (for floating point builders) |
| `ctx.v(index)`    | VMX vector registers (VMX128)                            |
| `ctx.cr(index)`   | Condition register field (bitfields representing CR0..CR7) |
| `ctx.ctr()`       | Count Register                                           |
| `ctx.xer()`       | Fixed-point Exception Register (carry/overflow bits)    |
| `ctx.temp()`      | Temporary scalar variable reserved for intermediate calculations |

These accessors insert the appropriate variable names or struct accessors into emitted C++ source code.

**Sources:** [src/codegen/builders/context.cpp:33-112]() (not shown here but relevant), [src/codegen/builders/builder_context.h:40-150]()

---

## Integer Addition Builders

PowerPC supports various addition operations, including simple addition, addition with carry, and immediate-based variants. These are implemented as follows.

### Basic Addition (`build_add`)

Emits:

```cpp
rD.u64 = rA.u64 + rB.u64;
```

Followed by condition register update if record form is detected:

```cpp
emitRecordFormCompare(ctx);
```

Which compares the 32-bit signed result to zero and sets CR0 bits appropriately.

```cpp
bool build_add(BuilderContext& ctx) {
  ctx.println("\t{}.u64 = {}.u64 + {}.u64;", ctx.r(ctx.insn.operands[0]),
              ctx.r(ctx.insn.operands[1]), ctx.r(ctx.insn.operands[2]));
  emitRecordFormCompare(ctx);
  return true;
}
```

### Immediate Addition (`build_addi`, `build_addis`)

- `build_addi`: adds signed immediate to a register.

- `build_addis`: adds signed immediate shifted left by 16 bits.

They handle the case where the source register is zero (register 0 treated as zero).

### Carry-aware Additions (`build_addc`, `build_adde`, `build_addze`, `build_addme`)

These use the XER carry bit (`XER.ca`) for multi-word arithmetic:

- `build_addc`: Adds two 32-bit unsigned values, sets carry flag based on overflow, stores result 64-bit.

- `build_adde`: Adds two unsigned 32-bit operands plus the carry flag, updating the carry.

- `build_addze`: Adds register plus carry flag, updates carry.

- `build_addme`: Adds register plus carry minus one (effectively borrow).

These carefully compute overflow using 32-bit unsigned arithmetic and propagate the carry bit exactly similar to PPC semantics.

---

### Addition Builder Summary Diagram

```mermaid
graph TB
    BasicAdd["build_add: rD = rA + rB"]
    AddImmediate["build_addi: rD = rA + SIMM"]
    AddImmediateShifted["build_addis: rD = rA + (SIMM << 16)"]

    CarryAdd["build_addc: rD = rA + rB, sets CA"]
    AddWithCarry["build_adde: rD = rA + rB + CA"]
    AddZeroExtend["build_addze: rD = rA + CA"]
    AddMinusOne["build_addme: rD = rA + CA - 1"]

    XERCarry["XER.ca -- carry flag"]

    BasicAdd -->|simple addition| XERCarry
    AddImmediate -->|immediate addition| XERCarry
    AddImmediateShifted -->|immediate << 16| XERCarry

    CarryAdd --> XERCarry
    AddWithCarry --> XERCarry
    AddZeroExtend --> XERCarry
    AddMinusOne --> XERCarry
```

**Sources:** [src/codegen/builders/arithmetic.cpp:20-82](), [src/codegen/builders/helpers.h:79-84]()

---

## Subtraction Builders

PowerPC subtraction is expressed as "subtract from" instructions (`subf`):

- `build_subf` implements:  
  ```cpp
  rD.u64 = rB.u64 - rA.u64;
  ```
- Carry and record forms set carry/borrow flags (XER.CA) as needed.

- Immediate subtraction with carry (`build_subfic`) subtracts from immediate and sets carry flags based on unsigned overflow conditions.

These builders also call `emitRecordFormCompare(ctx)` when applicable to update CR0.

**Sources:** [src/codegen/builders/arithmetic.cpp:227-260]()

---

## Multiplication Builders

PowerPC multiplication instructions vary by operand size and result part (high/low).

| Instruction | Builder           | Description                        | Output Size   |
|-------------|-------------------|----------------------------------|---------------|
| `mullw`     | `build_mullw`     | Multiply low 32 bits signed       | 64-bit (low)  |
| `mulld`     | `build_mulld`     | Multiply 64-bit low part          | 64-bit        |
| `mulli`     | `build_mulli`     | Multiply immediate                | 64-bit        |
| `mulhw`     | `build_mulhw`     | High 32 bits multiply signed      | 64-bit signed |
| `mulhwu`    | `build_mulhwu`    | High 32 bits multiply unsigned    | 64-bit unsigned|
| `mulhd`     | `build_mulhd`     | High 64 bits multiply signed      | 64-bit signed |
| `mulhdu`    | `build_mulhdu`    | High 64 bits multiply unsigned    | 64-bit unsigned|

For 64-bit high multiplication (`mulhd`, `mulhdu`), the code uses compiler support for 128-bit integers (`__int128`, `__uint128_t`) to compute the full-width product and shift right 64 bits for the high word result:

```cpp
__int128 tmp = __int128(rA.s64) * __int128(rB.s64);
rD.s64 = tmp >> 64;
```

This reflects PPC semantics exactly and is more efficient than emulated wide multiply.

**Sources:** [src/codegen/builders/arithmetic.cpp:153-180](), [src/codegen/builders/arithmetic.cpp:199-209]()

---

## Division Builders and Safety

Division instructions in PPC do not trap on division by zero or signed integer overflow (e.g., `INT_MIN / -1`). The Recompiler generates safe division expressions returning zero in these cases to avoid undefined behavior.

| Instruction   | Builder         | Width    | Safety Handling Details                                       |
|---------------|-----------------|----------|--------------------------------------------------------------|
| `divw`        | `build_divw`    | 32-bit   | Checks divisor != 0 && special case INT32_MIN/-1 returns 0   |
| `divwu`       | `build_divwu`   | 32-bit   | Returns 0 if divisor is zero                                  |
| `divd`        | `build_divd`    | 64-bit   | Checks divisor != 0 && special case INT64_MIN/-1 returns 0   |
| `divdu`       | `build_divdu`   | 64-bit   | Returns 0 if divisor is zero                                  |

Example of safe 64-bit signed division code:

```cpp
rD.s64 = (rB.s64 && !(rA.s64 == INT64_MIN && rB.s64 == -1)) ? rA.s64 / rB.s64 : 0;
```

After the division expression, record-form instructions call `emitRecordFormCompare` to update CR0.

**Sources:** [src/codegen/builders/arithmetic.cpp:100-147]()

---

## Logical and Bitwise Operations

All bitwise logical operations are defined in `builders/logical.cpp`, implementing PPC instructions and associated record-form CR0 updates.

### Supported Logical Operations and Builders

| Operation    | Builder Function | Description                            |
|--------------|------------------|------------------------------------|
| AND          | `build_and`      | `rD = rA & rB`                     |
| AND with complement | `build_andc` | `rD = rA & ~rB`                   |
| AND Immediate| `build_andi`     | `rD = rA & IMM`                    |
| OR           | `build_or`       | `rD = rA | rB`                     |
| OR with complement  | `build_orc`  | `rD = rA | ~rB`                   |
| OR Immediate | `build_ori`      | `rD = rA | IMM`                    |
| XOR          | `build_xor`      | `rD = rA ^ rB`                    |
| XOR Immediate| `build_xori`     | `rD = rA ^ IMM`                   |
| NOT          | `build_not`      | `rD = ~rA`                        |
| NAND         | `build_nand`     | `rD = ~(rA & rB)`                |
| NOR          | `build_nor`      | `rD = ~(rA | rB)`                |
| EQV (XNOR)   | `build_eqv`      | `rD = ~(rA ^ rB)`                |

### Record Form Compare Updates

For most logical instructions that have a record ('.') form, the builder calls:

```cpp
emitRecordFormCompare(ctx);
```

which updates CR0 comparing the 32-bit signed result against zero and propagates summary overflow (SO) from `XER.so`.

### MMIO Base Flag Propagation

Some logical instructions propagate MMIO base flags when operating on registers marked as MMIO base to maintain accurate memory-mapped I/O tracking.

Example for `build_or`:

```cpp
if (ctx.locals.is_mmio_base(rA) || ctx.locals.is_mmio_base(rB))
  ctx.locals.set_mmio_base(rD);
else
  ctx.locals.clear_mmio_base(rD);
```

**Example `build_and` Snippet:**

```cpp
bool build_and(BuilderContext& ctx) {
  ctx.println("\t{}.u64 = {}.u64 & {}.u64;", ctx.r(ctx.insn.operands[0]),
              ctx.r(ctx.insn.operands[1]), ctx.r(ctx.insn.operands[2]));
  emitRecordFormCompare(ctx);
  return true;
}
```

**Sources:** [src/codegen/builders/logical.cpp:20-175]()

---

## Rotate and Shift Instructions

PPC rotate and shift instructions are handled through multiple builders, including:

- `build_rlwinm`, `build_rlwimi` - rotate left word mask instructions
- `build_rotlw`, `build_rotlwi` - rotate left word immediate
- `build_rldcl`, `build_rldcr`, `build_rldic`, `build_rldicl`, `build_rldicr`, `build_rldimi` - rotate left doubleword variants
- `build_sld` - shift left doubleword
- `build_slw` - shift left word
- `build_srad`, `build_sradi`, `build_sraw`, `build_srawi` - shift right algebraic (arithmetic shift right)
- `build_srd`, `build_srw` - shift right logical

These builders use helper functions such as `compute_mask(mstart, mstop)` which computes a 64-bit bitmask appropriate for mask fields in PPC rotate instructions.

Example of the mask computation helper:

```cpp
inline uint64_t compute_mask(uint32_t mstart, uint32_t mstop) {
  mstart &= 0x3F;
  mstop &= 0x3F;
  uint64_t value = (UINT64_MAX >> mstart) ^ ((mstop >= 63) ? 0 : UINT64_MAX >> (mstop + 1));
  return mstart <= mstop ? value : ~value;
}
```

These builders emit appropriately masked rotate and shift operations translating the PPC semantics precisely in portable C++.

**Sources:** [src/codegen/builders/helpers.h:22-40](), [src/codegen/builders/logical.cpp:120-160]() (for related bit operations)

---

## Record-Form Instructions and CR0 Updates

Instructions with a trailing '.' suffix (record form) update the PPC Condition Register field 0 (CR0). This includes many arithmetic and logical instructions.

The common pattern implemented by all record form builders is:

- After computing the instruction result, invoke:

```cpp
emitRecordFormCompare(ctx);
```

- This helper checks for the '.' suffix and emits:

```cpp
cr0.compare<int32_t>(result.s32, 0, XER);
```

which updates the CR0 bits:

| Bit | Meaning           |
|------|-------------------|
| LT   | result < 0        |
| GT   | result > 0        |
| EQ   | result == 0       |
| SO   | Summary overflow (from XER.SO) |

This centralized approach ensures condition flags are correctly managed across all builders.

**Sources:** [src/codegen/builders/helpers.h:63-84]()

---

## Comparison Instruction Builders

Comparison instructions (`cmpd`, `cmpdi`, `cmpld`, `cmplwi`, etc.) set CR fields based on integer register or immediate comparisons.

Two utility helpers are used:

- `emitCompareRegister(ctx, type_name, field)` — emits code comparing two registers.

- `emitCompareImmediate(ctx, type_name, field, sign_extend)` — emits code comparing a register with an immediate.

Comparison builders call these helpers directly to generate code that sets the appropriate CR bits.

Example for signed 64-bit comparison `build_cmpd`:

```cpp
bool build_cmpd(BuilderContext& ctx) {
  emitCompareRegister(ctx, "int64_t", "s64");
  return true;
}
```

**Sources:** [src/codegen/builders/comparison.cpp:20-71](), [src/codegen/builders/helpers.h:130-169]()

---

## Summary Diagram: PowerPC Integer Arithmetic & Logical Instruction Processing Flow

```mermaid
graph TD
  PPC_INS["PowerPC Instruction (PPC_INST_*)"]
  DISPATCH["Instruction Dispatch Table\n(src/codegen/instruction_dispatch.cpp)"]
  BUILDER["Builder Function\n(build_<instruction>)\n(src/codegen/builders/*.cpp)"]
  CTX["BuilderContext (ctx)"]
  REG_ACCESS["Register Accessors\n(ctx.r(), ctx.cr(), ctx.xer(), etc.)\n(src/codegen/builders/context.cpp)"]
  EMIT_CODE["Emit C++ Code\n(e.g., ctx.rD.u64 = ctx.rA.u64 + ctx.rB.u64;)\n(src/codegen/builders/arithmetic.cpp, logical.cpp)"]
  CR0_UPDATE["Record Form CR0 Update\nvia emitRecordFormCompare()\n(src/codegen/builders/helpers.h)"]

  PPC_INS --> DISPATCH
  DISPATCH --> BUILDER
  BUILDER --> CTX
  CTX --> REG_ACCESS
  BUILDER --> EMIT_CODE
  BUILDER --> CR0_UPDATE
```

This diagram illustrates the mapping from a PowerPC instruction through the dispatch system into a builder, which uses `BuilderContext` to access registers and emit the corresponding C++ code that maintains PPC semantics and condition register updates.

---

# References

- `src/codegen/instruction_dispatch.cpp` [24-105]()
- `src/codegen/builders.h` [40-150]()
- `src/codegen/builders/arithmetic.cpp` [1-180]()
- `src/codegen/builders/logical.cpp` [1-175]()
- `src/codegen/builders/helpers.h` [22-84]()
- `src/codegen/builders/comparison.cpp` [20-71]()

---

This completes the detailed technical overview for the Arithmetic & Logical Builders in the ReXGlue SDK code generation pipeline.

---

