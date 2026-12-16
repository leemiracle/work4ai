<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · extra page Memory & Load/Store Builders · fetched 2026-11-16 -->

# Memory & Load/Store Builders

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
- [src/system/mmio_handler.cpp](src/system/mmio_handler.cpp)

</details>



This page describes the PowerPC memory operation builders responsible for generating C++ code that replicates load, store, atomic, and MMIO operations from Xbox 360 binaries. These builders cover byte, halfword, word, and doubleword integer and floating-point memory accesses, vector loads/stores, atomic primitives, and hardware register (MMIO) detection integrated into the code generation.

For related information on instruction dispatching invoking these builders, refer to [Instruction Dispatch System (2.3)]. Control flow and branch builders are documented separately in [Control Flow & Branch Builders (2.4.2)], and vector computational builders in [Floating Point & Vector Builders (2.4.4)].

---

## Builder Architecture

Memory builders are primarily implemented in `src/codegen/builders/memory.cpp` following the functional interface `bool build_<instruction>(BuilderContext& ctx)` [src/codegen/builders.h:30-310](). These builder functions generate C++ code snippets that precisely model the semantics of each PowerPC load/store instruction variant.

The recompiler uses macros such as `REX_LOAD_*` and `REX_STORE_*` in emitted code to abstract endian behavior and memory access; vector register and local variables are accessed through the `BuilderContext` interface.

The architecture includes explicit differentiation between two core memory addressing forms supported by PowerPC:

- **D-form (displacement) addressing:** Effective Address (EA) = rA + displacement (a signed 16-bit immediate)
- **X-form (indexed) addressing:** EA = rA + rB (two registers)

Builders also accommodate update forms, which modify a base register after memory operations (e.g., `lwzu`, `stwux`).

The system integrates MMIO detection and routes memory accesses targeting hardware registers to appropriate macros.

### High-Level Builder Organization

```mermaid
graph TB
    subgraph "Instruction Dispatch System"
        Dispatch["DispatchInstruction<br/>(instruction dispatch table)"]
    end
    
    subgraph "Memory Builders [memory.cpp]"
        LoadImm["Load Immediate: build_li, build_lis"]
        IntLoads["Integer Loads: lbz, lhz, lwz, ld<br/>and variants with update/index forms"]
        IntStores["Integer Stores: stb, sth, stw, std<br/>and variants"]
        FPLoads["Floating-Point Loads: lfd, lfs, etc."]
        FPStores["Floating-Point Stores: stfd, stfs, stfiwx"]
        VecLoads["Vector Loads: lvx, lvlx, lvrx, lvsl, lvsr"]
        VecStores["Vector Stores: stvx, stvlx, stvrx, stvehx, stvewx"]
        AtomicOps["Atomic Load-Reserve / Store-Conditional: lwarx, ldarx, stwcx., stdcx."]
    end
    
    subgraph "Helpers & MMIO Detection [helpers.h & builder_context.cpp]"
        MMIOHelper["isMMIOUpperBits(), mmio_check_d_form(), mmio_check_x_form()"]
        LoadHelpers["emitLoadWithUpdate(), emitLoadXFormWithUpdate()"]
        StoreHelpers["emitStoreWithUpdate(), emitStoreXFormWithUpdate()"]
        AtomicHelpers["emitAtomicLoadReserve(), emitAtomicStoreConditional()"]
    end
    
    subgraph "Generated C++ Code"
        PPCMacros["REX_LOAD_U8/U16/U32/U64<br/>REX_STORE_U8/U16/U32/U64<br/>REX_MM_LOAD_*/REX_MM_STORE_*"]
        RegAccessors["ctx.r(N), ctx.f(N), ctx.v(N), locals, EA local variable"]
    end
    
    Dispatch --> LoadImm
    Dispatch --> IntLoads
    Dispatch --> IntStores
    Dispatch --> FPLoads
    Dispatch --> FPStores
    Dispatch --> VecLoads
    Dispatch --> VecStores
    Dispatch --> AtomicOps
    
    IntLoads --> LoadHelpers
    IntStores --> StoreHelpers
    AtomicOps --> AtomicHelpers
    
    LoadImm --> MMIOHelper
    IntLoads --> MMIOHelper
    IntStores --> MMIOHelper
    FPLoads --> MMIOHelper
    FPStores --> MMIOHelper
    
    LoadHelpers --> PPCMacros
    StoreHelpers --> PPCMacros
    AtomicHelpers --> PPCMacros
    
    LoadImm --> RegAccessors
    IntLoads --> RegAccessors
    IntStores --> RegAccessors
    FPLoads --> RegAccessors
    FPStores --> RegAccessors
    VecLoads --> RegAccessors
    VecStores --> RegAccessors
    AtomicOps --> RegAccessors
```

**Sources:** [src/codegen/builders/memory.cpp:1-15](), [src/codegen/builders.h:30-310](), [src/codegen/instruction_dispatch.cpp:29-200]()

---

## Addressing Modes in Memory Builders

PowerPC load/store instructions use two main addressing modes with variations for updates:

### 1. D-Form (Displacement Addressing)

- Effective Address (EA) is computed as `EA = rA + signed_displacement`
- Displacement is a 16-bit immediate embedded in the instruction encoding
- Used in instructions like `lbz`, `lwz`, `stw`, `ld`, etc.
- Builders generate code computing the EA, then calling memory access macros
- Update forms (e.g., `lwzu`, `stwu`) write EA back into `rA` after load/store

**D-Form Load Example (simplified):**

```cpp
ctx.println("\t{}.u64 = REX_LOAD_U32({}.u32 + {});", ctx.r(rD), ctx.r(rA), displacement);
```

### 2. X-Form (Indexed Addressing)

- Effective Address (EA) is computed as `EA = rA + rB`
- If `rA == 0`, the base register is treated as zero, i.e., EA = rB only
- Used in instructions like `lwzx`, `stwx`, `lhax`, etc.
- Update forms with 'x' and 'u' suffixes combine indexed addressing and base register update semantics
- Builders emit a conditional pattern choosing between `rA + rB` or `rB` only

**X-Form Load Example:**

```cpp
if (rA != 0)
  ctx.println("\t{}.u64 = REX_LOAD_U32({}.u32 + {}.u32);", ctx.r(rD), ctx.r(rA), ctx.r(rB));
else
  ctx.println("\t{}.u64 = REX_LOAD_U32({}.u32);", ctx.r(rD), ctx.r(rB));
```

### Update Forms

- Update forms write the computed EA back into the base register `rA` after the load or store completes
- Helper functions such as `emitLoadWithUpdate()` and `emitStoreWithUpdate()` encapsulate the standard pattern:
  1. Compute EA
  2. Perform memory access with load/store macros
  3. Write EA back into base register

**Update Form Pattern Mermaid Diagram:**

```mermaid
graph LR
  subgraph Load_With_Update
    Displacement["EA = displacement + ctx.rA.u32"]
    Load["ctx.rD.u64 = REX_LOAD(EA)"]
    UpdateBase["ctx.rA.u32 = EA"]
    Displacement --> Load --> UpdateBase
  end
  
  subgraph Store_With_Update
    DisplacementS["EA = displacement + ctx.rA.u32"]
    Store["REX_STORE(EA, ctx.rD.u64)"]
    UpdateBaseS["ctx.rA.u32 = EA"]
    DisplacementS --> Store --> UpdateBaseS
  end
```

**Sources:** [src/codegen/builders/memory.cpp:47-98](), [src/codegen/builders/helpers.h:175-192](), [src/codegen/builders/memory.cpp:303-350]()

---

## Load Operations

Memory load builders generate C++ code that loads data from memory into PowerPC registers. They cover:

- **Integer loads:** signed/unsigned byte, halfword, word, doubleword
- **Sign-extended algebraic loads**
- **Floating-point loads (single and double precision)**
- **Vector loads (VMX)**
- **Atomic load and reserve (LWARX, LDARX) primitives**

### Integer Loads

- Use macros like `REX_LOAD_U8`, `REX_LOAD_U16`, `REX_LOAD_U32`, `REX_LOAD_U64`
- Byte order and endian byte-swapping are handled inside these macros transparently
- Loaded data is zero-extended to 64-bit registers unless instruction semantics demand sign-extension
- Implementations vary based on addressing mode (D-form or X-form) and update presence

Examples:

- `lbz` loads a zero-extended byte
- `lha` loads a halfword and sign extends to 64-bit
- `lwz` loads a word zero-extended to 64-bit
- `ld` loads a 64-bit doubleword

Example snippet for byte load (D-form):

```cpp
bool build_lbz(BuilderContext& ctx) {
  ctx.emit_load_d_form("REX_LOAD_U8", "u64");
  return true;
}
```

### Sign-Extending Loads (Algebraic)

- Handles instructions like `lha`, `lhax` (load halfword algebraic)
- Use helper functions `emitSignExtendLoadDForm()` and `emitSignExtendLoadXForm()` which explicitly cast loaded unsigned values to signed types (`int16_t` or `int32_t`) before assigning to `.s64` fields for widening

Example:

```cpp
void emitSignExtendLoadDForm(BuilderContext& ctx, const char* ctype, const char* macro) {
  ctx.println("\t{}.s64 = {}({}({}));", ctx.r(ctx.insn.operands[0]), ctype, macro, ctx.ea());
}
```

### Floating-Point Loads

- Instructions such as `lfd` (load floating double) and `lfs` (load floating single) load 64-bit or 32-bit floating point values
- `lfs` loads a single-precision float and the builder converts it to double precision in emitted code (`double(float(...))`)
- The floating-point flush mode for denormals is set to false (preserving denormal behavior of PPC FPU)
- Load macros reflect size, e.g., `REX_LOAD_U64` for `lfd`

Example:

```cpp
bool build_lfd(BuilderContext& ctx) {
  ctx.emit_set_flush_mode(false);
  ctx.println("\t{}.u64 = REX_LOAD_U64({});", ctx.f(ctx.insn.operands[0]), ctx.ea());
  return true;
}
```

### Atomic Load and Reserve Instructions

- `lwarx` and `ldarx` are atomic load-reserve instructions forming the first half of a synchronization primitive with paired conditional stores
- These instructions load from memory and establish a reservation for a later atomic store
- The builder emits code invoking `emitAtomicLoadReserve()` helper which performs load with appropriate byte swapping and type handling

**Sources:** [src/codegen/builders/memory.cpp:46-210](), [src/codegen/builders/helpers.h:173-240]()

---

## Store Operations

Store builders generate C++ code emitting memory writes from registers to computed addresses, supporting:

- Integer stores (byte, halfword, word, doubleword)
- Floating-point stores
- Vector stores
- Atomic store-conditional instructions (`stwcx.`, `stdcx.`)

These builders also respect MMIO detection and emit special macros for hardware register access.

### Integer Stores

- Use macros `REX_STORE_U8`, `REX_STORE_U16`, `REX_STORE_U32`, `REX_STORE_U64` for normal memory
- For MMIO detected addresses, `REX_MM_STORE_*` variants are emitted instead
- Addressing modes follow D-form or X-form conventions mirrored from loads
- Update store forms compute EA and update base register similarly to load update forms

Example D-form store:

```cpp
bool build_stw(BuilderContext& ctx) {
  ctx.emit_store_d_form("REX_STORE_U32");
  return true;
}
```

### Atomic Store-Conditional Instructions

- `stwcx.` and `stdcx.` attempt to store conditionally if the earlier reservation set by `lwarx`/`ldarx` remains valid
- Use `emitAtomicStoreConditional()` helper emitting calls with correct types and byte swapping as needed for 32-bit or 64-bit atomic stores

**Sources:** [src/codegen/builders/memory.cpp:306-428]()

---

## MMIO Detection & Handling

A critical part of memory operation builders is recognizing when an access is targeting **memory-mapped I/O (MMIO)** addresses in the Xbox 360 hardware address space.

### MMIO Detection Mechanism

- During `lis` instruction building (which loads upper 16 bits into a register), the immediate value is checked to see if it falls into known MMIO hardware register address ranges (e.g., upper 16 bits in 0x7F00+)
- If detected, the destination register for `lis` is flagged as an MMIO base register (`mmio_base_regs` bitmask)
- Subsequent loads or stores using that register as a base are specially emitted with `REX_MM_LOAD_*` or `REX_MM_STORE_*` macros instead of normal memory macros
- Additional triggers include checking if the next instruction in the stream is `eieio` (Enforce In-Order Execution of I/O), which often follows MMIO instructions on PowerPC

### MMIO Helper Functions

- `bool isMMIOUpperBits(uint32_t imm)` checks if an immediate used in `lis` likely corresponds to MMIO address range
- `BuilderContext` methods `mmio_check_d_form()` and `mmio_check_x_form()` are used to decide if the current instruction is operating on MMIO by inspecting base/index registers and looking at upcoming instructions

### MMIO Detection Flow Diagram

```mermaid
graph TB
  LIS["build_lis: Load Immediate Shifted"]
  CheckMMIO["isMMIOUpperBits(imm) checks if upper bits in MMIO range"]
  MarkReg["Mark rX as MMIO base in RecompilerLocalVariables"]
  ClearReg["Clear MMIO base mark"]
  
  LoadStore["Memory Load/Store Instructions"]
  DFormMMIOChk["mmio_check_d_form() checks base reg"]
  XFormMMIOChk["mmio_check_x_form() checks base & index regs"]
  NextIsEieio["Next instruction == eieio triggers MMIO detection"]
  
  EmitNormal["Emit normal REX_LOAD_/REX_STORE_ macros"]
  EmitMMIO["Emit REX_MM_LOAD_/REX_MM_STORE_ macros for MMIO"]
  
  LIS --> CheckMMIO
  CheckMMIO -->|true| MarkReg
  CheckMMIO -->|false| ClearReg
  
  LoadStore --> DFormMMIOChk
  LoadStore --> XFormMMIOChk
  LoadStore --> NextIsEieio
  
  DFormMMIOChk -->|true| EmitMMIO
  DFormMMIOChk -->|false| EmitNormal
  XFormMMIOChk -->|true| EmitMMIO
  XFormMMIOChk -->|false| EmitNormal
  NextIsEieio --> EmitMMIO
```

### MMIO Register Flag Management

```cpp
struct RecompilerLocalVariables {
  uint32_t mmio_base_regs = 0;

  void set_mmio_base(size_t reg) {
    if (reg < 32)
      mmio_base_regs |= (1u << reg);
  }
  void clear_mmio_base(size_t reg) {
    if (reg < 32)
      mmio_base_regs &= ~(1u << reg);
  }
  bool is_mmio_base(size_t reg) const {
    return reg < 32 && (mmio_base_regs & (1u << reg));
  }
};
```

This mechanism ensures that subsequent memory operations emit special MMIO macros for hardware special-cased address manipulations.

**Sources:** [src/codegen/builders/memory.cpp:27-40](), [src/codegen/builders/helpers.h:46-54](), [src/codegen/builders/context.cpp:130-160]() (context inferred)

---

## Load Immediate Instructions (L-Form)

Although not memory accesses per se, the `li` and `lis` instructions are grouped here because `lis` plays a pivotal role in MMIO base address range detection.

- **li (Load Immediate)** loads a sign-extended 16-bit immediate into a GPR as 64-bit signed
- **lis (Load Immediate Shifted)** loads an immediate into the upper 16 bits of a GPR and triggers MMIO base tracking if the immediate is within MMIO range 

Example `li` builder snippet:

```cpp
bool build_li(BuilderContext& ctx) {
  ctx.println("\t{}.s64 = {};", ctx.r(ctx.insn.operands[0]),
              static_cast<int32_t>(ctx.insn.operands[1]));
  return true;
}
```

Example `lis` builder snippet with MMIO detection:

```cpp
bool build_lis(BuilderContext& ctx) {
  uint32_t imm = static_cast<uint32_t>(ctx.insn.operands[1]);
  size_t dest_reg = ctx.insn.operands[0];

  ctx.println("\t{}.s64 = {};", ctx.r(dest_reg), static_cast<int32_t>(imm << 16));

  if (isMMIOUpperBits(imm)) {
    ctx.locals.set_mmio_base(dest_reg);
  } else {
    ctx.locals.clear_mmio_base(dest_reg);
  }

  return true;
}
```

**Sources:** [src/codegen/builders/memory.cpp:21-40]()

---

## BuilderContext Memory API Summary

The `BuilderContext` class exposes methods and access patterns used by memory builders:

| API / Method                            | Description                                                      |
|---------------------------------------|------------------------------------------------------------------|
| `ctx.r(reg_index)`                     | Returns a string representing GPR access (`rN` or `ctx.rN`)     |
| `ctx.f(reg_index)`                     | Returns string for floating-point register access                |
| `ctx.v(reg_index)`                     | Returns string for vector register access                        |
| `ctx.ea()`                            | Returns string for effective address local variable name         |
| `ctx.mmio_check_d_form()`              | Returns true if D-form base register or next insn indicates MMIO |
| `ctx.mmio_check_x_form()`              | Returns true if X-form base or index register or next insn indicates MMIO |
| `ctx.emit_load_d_form(macro, type)`   | Emits D-form load using specified macro and type string          |
| `ctx.emit_load_x_form(macro, type)`   | Emits X-form load using specified macro and type string          |
| `emitLoadWithUpdate(ctx, macro)`      | Emits D-form load with base register update (update forms)       |
| `emitLoadXFormWithUpdate(ctx, macro)` | Emits X-form load with base register update                       |
| `emitAtomicLoadReserve(ctx, ctype, bswap, type)` | Emits atomic load-reserve code                            |
| `emit_store_d_form(macro)`             | Emits D-form store with normal/MMIO detection                     |
| `emit_store_x_form(macro)`             | Emits X-form store similarly                                     |
| `emitStoreWithUpdate(ctx, macro)`     | Emits store with D-form update                                    |
| `emitStoreXFormWithUpdate(ctx, macro)`| Emits store with X-form update                                    |
| `emitAtomicStoreConditional(ctx, ctype, bswap, type)` | Emits atomic store conditional                               |

These helper functions encapsulate common code emission patterns for memory instructions, including MMIO detection branching logic inside the store/load macros.

---

# Summary

This page detailed the implementation of PowerPC memory and load/store instruction builders in the ReXGlue SDK, with focus on:

- D-form and X-form addressing mode handling with update variants
- Integer, floating-point, vector, and atomic load/store instruction builders
- MMIO detection via range checks on `lis` immediates and instruction pattern heuristics
- Use of macros such as `REX_LOAD_*`, `REX_STORE_*`, and their MMIO variants for endian-correct memory operations
- The role of the `BuilderContext` class to provide register access and emission context for load/store builders

These components collectively form a robust foundation to recompile Xbox 360 binary memory operations into safe, efficient, and accurate C++ code that interfaces correctly with both normal RAM and hardware register address ranges.

---

**Sources:**

- [src/codegen/builders/memory.cpp:1-215]()
- [src/codegen/builders/helpers.h:46-160]()
- [src/codegen/builders/context.cpp:130-160]() (inferred from usage)
- [src/codegen/builders.h:30-310]()
- [src/codegen/instruction_dispatch.cpp:29-200]()

---

