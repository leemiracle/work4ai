<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · extra page Maglev Architecture Backends · fetched 2026-11-17 -->

# Maglev Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heap/factory-base.cc](src/heap/factory-base.cc)
- [src/heap/factory-base.h](src/heap/factory-base.h)
- [src/heap/heap-allocator-inl.h](src/heap/heap-allocator-inl.h)
- [src/heap/heap-allocator.cc](src/heap/heap-allocator.cc)
- [src/heap/heap-allocator.h](src/heap/heap-allocator.h)
- [src/heap/heap-write-barrier-inl.h](src/heap/heap-write-barrier-inl.h)
- [src/heap/heap-write-barrier.cc](src/heap/heap-write-barrier.cc)
- [src/heap/heap-write-barrier.h](src/heap/heap-write-barrier.h)
- [src/maglev/arm/maglev-assembler-arm-inl.h](src/maglev/arm/maglev-assembler-arm-inl.h)
- [src/maglev/arm/maglev-assembler-arm.cc](src/maglev/arm/maglev-assembler-arm.cc)
- [src/maglev/arm/maglev-ir-arm.cc](src/maglev/arm/maglev-ir-arm.cc)
- [src/maglev/arm64/maglev-assembler-arm64-inl.h](src/maglev/arm64/maglev-assembler-arm64-inl.h)
- [src/maglev/arm64/maglev-assembler-arm64.cc](src/maglev/arm64/maglev-assembler-arm64.cc)
- [src/maglev/arm64/maglev-ir-arm64.cc](src/maglev/arm64/maglev-ir-arm64.cc)
- [src/maglev/maglev-assembler-inl.h](src/maglev/maglev-assembler-inl.h)
- [src/maglev/maglev-assembler.cc](src/maglev/maglev-assembler.cc)
- [src/maglev/maglev-assembler.h](src/maglev/maglev-assembler.h)
- [src/maglev/ppc/maglev-assembler-ppc-inl.h](src/maglev/ppc/maglev-assembler-ppc-inl.h)
- [src/maglev/ppc/maglev-ir-ppc.cc](src/maglev/ppc/maglev-ir-ppc.cc)
- [src/maglev/riscv/maglev-assembler-riscv-inl.h](src/maglev/riscv/maglev-assembler-riscv-inl.h)
- [src/maglev/riscv/maglev-ir-riscv.cc](src/maglev/riscv/maglev-ir-riscv.cc)
- [src/maglev/s390/maglev-assembler-s390-inl.h](src/maglev/s390/maglev-assembler-s390-inl.h)
- [src/maglev/s390/maglev-ir-s390.cc](src/maglev/s390/maglev-ir-s390.cc)
- [src/maglev/x64/maglev-assembler-x64-inl.h](src/maglev/x64/maglev-assembler-x64-inl.h)
- [src/maglev/x64/maglev-assembler-x64.cc](src/maglev/x64/maglev-assembler-x64.cc)
- [src/maglev/x64/maglev-ir-x64.cc](src/maglev/x64/maglev-ir-x64.cc)
- [test/unittests/heap/write-barrier-unittest.cc](test/unittests/heap/write-barrier-unittest.cc)

</details>



This page documents the architecture-specific backends for the Maglev mid-tier JIT compiler. It covers how each Maglev IR node's `GenerateCode` method emits native machine instructions for each supported CPU architecture, and how the `MaglevAssembler` abstraction layer is specialized per target.

For the overall Maglev compiler pipeline — graph building, optimization passes, register allocation, and code generation orchestration — see the parent page [3.2](). For the general MacroAssembler abstraction layer shared with other compiler tiers, see [4.2]().

---

## Architecture Overview

Maglev supports six CPU architectures, each with a dedicated subdirectory under `src/maglev/`:

| Architecture | IR file | Assembler inline header |
|---|---|---|
| x64 | `src/maglev/x64/maglev-ir-x64.cc` | `src/maglev/x64/maglev-assembler-x64-inl.h` |
| ARM64 | `src/maglev/arm64/maglev-ir-arm64.cc` | `src/maglev/arm64/maglev-assembler-arm64-inl.h` |
| ARM (32-bit) | `src/maglev/arm/maglev-ir-arm.cc` | `src/maglev/arm/maglev-assembler-arm-inl.h` |
| RISC-V | `src/maglev/riscv/maglev-ir-riscv.cc` | `src/maglev/riscv/maglev-assembler-riscv-inl.h` |
| PPC64 | `src/maglev/ppc/maglev-ir-ppc.cc` | `src/maglev/ppc/maglev-assembler-ppc-inl.h` |
| S390X | `src/maglev/s390/maglev-ir-s390.cc` | `src/maglev/s390/maglev-assembler-s390-inl.h` |

The shared base is `src/maglev/maglev-assembler.h` and `src/maglev/maglev-assembler.cc`, which implement architecture-neutral helper logic. Architecture-specific implementations are pulled in via the `-inl.h` headers.

**Directory layout diagram:**

```mermaid
graph TD
  A["src/maglev/maglev-assembler.h\n(MaglevAssembler base class)"]
  B["src/maglev/maglev-assembler.cc\n(shared helpers)"]
  C["src/maglev/maglev-assembler-inl.h\n(shared inline methods)"]
  X64IR["src/maglev/x64/maglev-ir-x64.cc"]
  X64INL["src/maglev/x64/maglev-assembler-x64-inl.h"]
  ARM64IR["src/maglev/arm64/maglev-ir-arm64.cc"]
  ARM64INL["src/maglev/arm64/maglev-assembler-arm64-inl.h"]
  ARMIR["src/maglev/arm/maglev-ir-arm.cc"]
  ARMINL["src/maglev/arm/maglev-assembler-arm-inl.h"]
  RISCVIR["src/maglev/riscv/maglev-ir-riscv.cc"]
  RISCVINL["src/maglev/riscv/maglev-assembler-riscv-inl.h"]
  PPCIR["src/maglev/ppc/maglev-ir-ppc.cc"]
  PPCINL["src/maglev/ppc/maglev-assembler-ppc-inl.h"]
  S390IR["src/maglev/s390/maglev-ir-s390.cc"]
  S390INL["src/maglev/s390/maglev-assembler-s390-inl.h"]

  A --> B
  A --> C
  C --> X64INL
  C --> ARM64INL
  C --> ARMINL
  C --> RISCVINL
  C --> PPCINL
  C --> S390INL
  X64INL --> X64IR
  ARM64INL --> ARM64IR
  ARMINL --> ARMIR
  RISCVINL --> RISCVIR
  PPCINL --> PPCIR
  S390INL --> S390IR
```

Sources: [src/maglev/maglev-assembler.h:1-10](), [src/maglev/x64/maglev-ir-x64.cc:1-20](), [src/maglev/arm64/maglev-ir-arm64.cc:1-15](), [src/maglev/arm/maglev-ir-arm.cc:1-20](), [src/maglev/riscv/maglev-ir-riscv.cc:1-14](), [src/maglev/ppc/maglev-ir-ppc.cc:1-13](), [src/maglev/s390/maglev-ir-s390.cc:1-13]()

---

## The MaglevAssembler Abstraction

`MaglevAssembler` is declared in [src/maglev/maglev-assembler.h:94-94]() and extends `MacroAssembler`. It provides a common interface for IR node code emission that all architecture backends implement.

The class is instantiated with an `Isolate*`, `Zone*`, and `MaglevCodeGenState*`. The architecture-specific inline header is included at the usage site to pull in the concrete implementations of all `inline` methods.

### Key shared methods (in `maglev-assembler.cc`)

| Method | Description |
|---|---|
| `AllocateHeapNumber` | Allocates a `HeapNumber` and stores a double value |
| `AllocateTwoByteString` | Allocates a `SeqTwoByteString` of given length |
| `LoadSingleCharacterString` | Loads a one-byte char string from the root table |
| `ToBoolean` | Generates boolean coercion for arbitrary values |
| `TestTypeOf` | Generates `typeof` checks for literal type flags |
| `MaterialiseValueNode` | Materialises a constant or spilled value into a register |
| `EnsureWritableFastElements` | Copies-on-write check for fast element arrays |

Sources: [src/maglev/maglev-assembler.cc:20-396]()

### Assembler macro convention

All architecture-specific IR files use the macro:

```c
#define __ masm->
```

This allows emitting instructions as `__ AddS32(out, left, right)` instead of `masm->AddS32(out, left, right)`.

Sources: [src/maglev/x64/maglev-ir-x64.cc:25-25](), [src/maglev/arm64/maglev-ir-arm64.cc:23-23](), [src/maglev/riscv/maglev-ir-riscv.cc:22-22](), [src/maglev/s390/maglev-ir-s390.cc:19-19]()

---

## Two-Phase IR Node Code Generation

Every IR node that has architecture-specific behavior implements two methods:

### `SetValueLocationConstraints()`

Declares how the register allocator should handle the node's inputs and outputs. Constraint-setting methods include:

| Constraint method | Meaning |
|---|---|
| `UseRegister(input)` | Input must be in a general-purpose register |
| `UseAny(input)` | Input may be a register, constant, or stack slot |
| `UseAndClobberRegister(input)` | Input is in a register; the node may destroy it |
| `UseFixed(input, reg)` | Input must be in the specific register `reg` |
| `DefineAsRegister(node)` | Output is placed in a new register |
| `DefineSameAsFirst(node)` | Output reuses the first input register |
| `set_temporaries_needed(n)` | Declares `n` integer scratch registers needed |
| `set_double_temporaries_needed(n)` | Declares `n` FP scratch registers needed |

### `GenerateCode(MaglevAssembler* masm, const ProcessingState& state)`

Called during the code generation pass. At this point, register allocation is complete and `ToRegister(input)` and `ToDoubleRegister(input)` return the allocated physical registers.

**Code generation flow diagram:**

```mermaid
sequenceDiagram
  participant RAlloc as "Register Allocator"
  participant Node as "IR Node"
  participant Asm as "MaglevAssembler"
  participant MAC as "MacroAssembler (arch)"

  RAlloc->>Node: "SetValueLocationConstraints()"
  RAlloc->>RAlloc: "assign physical registers"
  RAlloc->>Node: "GenerateCode(masm, state)"
  Node->>Asm: "ToRegister(input) / ToDoubleRegister(input)"
  Node->>Asm: "__ Instruction(...)"
  Asm->>MAC: "emit native opcode bytes"
```

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:53-74](), [src/maglev/x64/maglev-ir-x64.cc:31-45](), [src/maglev/riscv/maglev-ir-riscv.cc:33-61](), [src/maglev/s390/maglev-ir-s390.cc:21-42]()

---

## TemporaryRegisterScope

Each architecture defines `MaglevAssembler::TemporaryRegisterScope` as a nested class inside its `-inl.h`. This scope manages scratch registers that are not tracked by the register allocator but are needed transiently during code generation.

Key interface (common across architectures):

| Method | Description |
|---|---|
| `AcquireScratch()` | Returns an available general-purpose scratch register |
| `AcquireScratchDouble()` | Returns an available FP scratch register |
| `IncludeScratch(reg)` | Returns a previously acquired scratch register |
| `CopyForDefer()` | Creates a `SavedData` snapshot for deferred code blocks |
| `ResetToDefaultImpl()` | Restores the scope's default available scratch set |

The scratch register pools differ by architecture:

- **x64**: `kScratchRegister` and `kScratchDoubleReg` are the single dedicated scratch registers; the scope tracks availability via boolean flags. [src/maglev/x64/maglev-assembler-x64-inl.h:61-114]()
- **ARM64**: Uses `UseScratchRegisterScope` from the ARM64 MacroAssembler with `AcquireX()` and `AcquireD()`. [src/maglev/arm64/maglev-assembler-arm64-inl.h:43-89]()
- **ARM**: Uses `UseScratchRegisterScope` with an additional `kMaglevExtraScratchRegister` added when no parent scope exists. [src/maglev/arm/maglev-assembler-arm-inl.h:43-95]()
- **RISC-V**: Includes `kMaglevExtraScratchRegister` via `scratch_scope_.Include(kMaglevExtraScratchRegister)` if no previous scope exists. [src/maglev/riscv/maglev-assembler-riscv-inl.h:76-81]()
- **PPC64 / S390X**: Similar pattern using `UseScratchRegisterScope`. [src/maglev/ppc/maglev-assembler-ppc-inl.h:44-90](), [src/maglev/s390/maglev-assembler-s390-inl.h:44-95]()

The `SavedData` struct carried by `CopyForDefer()` preserves the scratch register availability state so that deferred code blocks (which execute out-of-line) correctly restore scratch availability.

---

## MapCompare Helper

Each architecture also provides an inline implementation of `MapCompare`, a helper class that manages map-comparison sequences.

`MapCompare` is declared in `src/maglev/maglev-assembler.h` and implemented in each `-inl.h`:

```cpp
MapCompare(MaglevAssembler* masm, Register object, size_t map_count)
```

- Constructor loads the object's map into a scratch register. On RISC-V, this uses `LoadCompressedMap` or `LoadMap` based on pointer compression flags [src/maglev/riscv/maglev-assembler-riscv-inl.h:124-128]().
- `Generate(Handle<Map>, Condition, Label*)` emits a tagged comparison and conditional branch.
- `GetMap()` returns the register holding the (possibly decompressed) map.
- `TemporaryCount(size_t map_count)` returns the number of scratch registers needed.

On x64, when `map_count == 1`, the comparison is performed directly against the map field without loading into an intermediate register, saving one scratch slot. [src/maglev/x64/maglev-assembler-x64-inl.h:116-150]()

On ARM64 and RISC-V, when pointer compression is enabled, `LoadCompressedMap` is used, and `GetMap()` calls `DecompressTagged` on demand. [src/maglev/arm64/maglev-assembler-arm64-inl.h:91-121](), [src/maglev/riscv/maglev-assembler-riscv-inl.h:120-154]()

---

## Integer Arithmetic Node Implementations

Integer arithmetic nodes follow the same structural pattern across all backends. The variations are in how overflow is detected.

### Int32 Overflow Detection by Architecture

```mermaid
graph LR
  subgraph "x64"
    X64OVF["IMUL + JO (overflow flag)"]
  end
  subgraph "ARM64"
    ARM64OVF["Adds/Subs + EmitEagerDeoptIf(vs)"]
  end
  subgraph "ARM32"
    ARMOVF["add/sub with SetCC + EmitEagerDeoptIf(vs)"]
  end
  subgraph "RISC-V"
    RISCVOVF["Add32 into scratch, check scratch < input; no hw overflow flag"]
  end
  subgraph "PPC64"
    PPCOVF["add with SetOE + MoveToCrFromXer(cr0) + overflow32"]
  end
  subgraph "S390X"
    S390OVF["AddS32 + EmitEagerDeoptIf(overflow)"]
  end
```

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:115-139](), [src/maglev/arm/maglev-ir-arm.cc:83-92](), [src/maglev/riscv/maglev-ir-riscv.cc:96-114](), [src/maglev/ppc/maglev-ir-ppc.cc:92-106](), [src/maglev/s390/maglev-ir-s390.cc:79-95]()

**Detail: RISC-V overflow detection** — RISC-V has no hardware overflow flag. `Int32IncrementWithOverflow` computes a 32-bit `Add32` into a scratch register and branches if the scratch result is less than the original input value [src/maglev/riscv/maglev-ir-riscv.cc:103-108]().

**Detail: PPC64 overflow detection** — PPC's `add` instruction accepts `SetOE` to capture overflow into the XER register; `MoveToCrFromXer(cr0)` copies that to the condition register for subsequent branching using `overflow32` [src/maglev/ppc/maglev-ir-ppc.cc:97-103]().

### Multiply Overflow

`Int32MultiplyWithOverflow` has particularly architecture-specific implementations:

| Architecture | Technique |
|---|---|
| x64 | `imull` sets overflow flag directly |
| ARM64 | `Smull` into 64-bit reg; check that `w` alias equals `x` alias |
| ARM | `smull` produces 64-bit result; check upper 32 bits == sign-extension |
| RISC-V | `MulOverflow32` into scratch, check scratch == zero |
| PPC64 | `mullw` + `mulhw`; check `mulhw` == sign-extension of `mullw` result |
| S390X | `MulS32` with optional `MISC_INSTR_EXT2` path; compare 64-bit result |

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:329-362](), [src/maglev/riscv/maglev-ir-riscv.cc:446-505](), [src/maglev/ppc/maglev-ir-ppc.cc:410-475](), [src/maglev/s390/maglev-ir-s390.cc:391-438]()

---

## Floating-Point Arithmetic Node Implementations

Most floating-point binary operations (`Float64Add`, `Float64Subtract`, `Float64Multiply`, `Float64Divide`) map directly to a single native FP instruction on each architecture:

| IR Node | x64 | ARM64 | RISC-V | S390X | PPC64 |
|---|---|---|---|---|---|
| `Float64Add` | `addsd` | `Fadd` | `fadd_d` | `AddF64` | `fadd` |
| `Float64Subtract` | `subsd` | `Fsub` | `fsub_d` | `SubF64` | `fsub` |
| `Float64Multiply` | `mulsd` | `Fmul` | `fmul_d` | `MulF64` | `fmul` |
| `Float64Divide` | `divsd` | `Fdiv` | `fdiv_d` | `DivF64` | `fdiv` |

Sources: [src/maglev/arm64/maglev-ir-arm64.cc:650-715](), [src/maglev/riscv/maglev-ir-riscv.cc:746-800](), [src/maglev/s390/maglev-ir-s390.cc:666-720](), [src/maglev/ppc/maglev-ir-ppc.cc:695-745]()

### IEEE 754 Transcendental Functions

`Float64Modulus`, `Float64Exponentiate`, and `Float64Ieee754Unary` / `Float64Ieee754Binary` are too complex for inline native instructions. They call out to C via `CallCFunction`:

- Arguments are placed in fixed FP argument registers (e.g., `fa0`/`fa1` on RISC-V, `d0`/`d2` on S390X and PPC).
- `PrepareCallCFunction` reserves the required stack alignment.
- `CallCFunction(ExternalReference::mod_two_doubles_operation(), ...)` performs the call.

Sources: [src/maglev/riscv/maglev-ir-riscv.cc:802-815](), [src/maglev/s390/maglev-ir-s390.cc:727-734](), [src/maglev/ppc/maglev-ir-ppc.cc:755-764]()

---

## Deferred Code Pattern

Many nodes contain exception-path logic that is unlikely to execute. Maglev moves such code out-of-line using two mechanisms:

### `JumpToDeferredIf`

Emits a conditional branch to a lambda that is collected and emitted after the hot path. Captures by-value copies of all referenced local variables.

```cpp
__ JumpToDeferredIf(
    le,
    [](MaglevAssembler* masm, ZoneLabelRef done, Register right, ...) {
      // out-of-line logic
      __ b(*done);
    },
    done, right, left, out);
```

### `MakeDeferredCode`

Creates a deferred code block and returns a `Label*` pointing to it. The lambda is invoked if control reaches that label.

### `ZoneLabelRef`

A zone-allocated `Label*` wrapper that can be safely captured by deferred code lambdas (unlike a raw `Label*` on the stack).

**Deferred code flow:**

```mermaid
sequenceDiagram
  participant HotPath as "Hot path code"
  participant Deferred as "Deferred code block (emitted after hot path)"
  participant Deopt as "Deoptimization epilogue"

  HotPath->>HotPath: "check condition"
  HotPath->>Deferred: "JumpToDeferredIf(cond, ...)"
  HotPath->>HotPath: "continue normal path"
  Deferred->>Deferred: "handle edge case"
  Deferred->>Deopt: "EmitEagerDeopt / JumpToDeopt"
```

Sources: [src/maglev/s390/maglev-ir-s390.cc:323-348](), [src/maglev/riscv/maglev-ir-riscv.cc:522-549](), [src/maglev/ppc/maglev-ir-ppc.cc:333-367]()

---

## Architecture-Specific Helper Methods

Beyond IR node implementations, the `maglev-assembler-{arch}-inl.h` files implement all `inline` methods declared in `MaglevAssembler`. These cover:

### Memory Access

| Method | Description |
|---|---|
| `LoadSignedField(result, operand, size)` | Signed load of 1, 2, or 4 bytes |
| `LoadUnsignedField(result, operand, size)` | Unsigned load of 1, 2, or 4 bytes |
| `StoreField(operand, value, size)` | Store of 1, 2, or 4 bytes |
| `LoadTaggedField(result, object, offset)` | Loads a tagged (possibly compressed) field |
| `LoadFixedArrayElement(result, array, index)` | Indexed load from a `FixedArray` |
| `LoadFixedDoubleArrayElement(result, array, index)` | Indexed double load from `FixedDoubleArray` |

### Smi and Tagged Value Operations

| Method | Description |
|---|---|
| `TrySmiTagInt32(dst, src)` | Attempts Smi tagging, returns overflow condition |
| `CheckInt32IsSmi(maybe_smi, fail, scratch)` | Defers to `fail` if value cannot be Smi-tagged |
| `SmiAddConstant` / `SmiSubConstant` | Tagged arithmetic with overflow check |

Sources: [src/maglev/riscv/maglev-assembler-riscv-inl.h:490-720](), [src/maglev/s390/maglev-assembler-s390-inl.h:306-540](), [src/maglev/arm64/maglev-assembler-arm64-inl.h:124-600]()

---

## Condition Code Conventions

The abstract `Condition` type used in `MaglevAssembler` must be mapped to each architecture's native condition encoding. Each `-inl.h` defines:

```cpp
constexpr Condition ConditionForFloat64(Operation operation);
```

On x64, float comparisons require NaN-aware conditions (`parity_even` for NaN), exposed via:

```cpp
constexpr Condition ConditionForNaN() { return parity_even; }
```

Sources: [src/maglev/x64/maglev-assembler-x64-inl.h:26-44]()

On ARM64 and ARM, `ConditionForNaN()` returns `vs` (overflow/unordered).
Sources: [src/maglev/arm64/maglev-assembler-arm64-inl.h:26-26](), [src/maglev/arm/maglev-assembler-arm-inl.h:26-26]()

RISC-V has no hardware condition-flag register; instead, a dedicated `kMaglevFlagsRegister` (excluded from the allocatable set) stores comparison results. Methods like `CompareRoot`, `CmpTagged`, and `Assert` all write their result into this register. 

Sources: [src/maglev/riscv/maglev-assembler-riscv-inl.h:107-113]()

---

## Interrupt Budget and Tiering

The S390X and RISC-V backends include `ReduceInterruptBudget` node implementations that handle interrupt checks and tiering decisions during loop backedges and function returns. The pattern:

1. Decrement the interrupt budget counter in the feedback vector.
2. If the budget drops to zero or below, enter a deferred block.
3. In the deferred block, check the stack limit for real stack overflows vs. interrupt requests.
4. Call `Runtime::kBytecodeBudgetInterruptWithStackCheck_Maglev` or `Runtime::kBytecodeBudgetInterrupt_Maglev`.

Sources: [src/maglev/s390/maglev-ir-s390.cc:982-1080](), [src/maglev/riscv/maglev-ir-riscv.cc:828-935]()

---

## Code Generation Entity Map

This diagram maps the conceptual roles to the concrete C++ entities used during IR-to-native-code lowering.

```mermaid
graph LR
  subgraph "IR Layer"
    IRNode["IR Node\n(e.g. Int32AddWithOverflow)"]
    SVC["SetValueLocationConstraints()"]
    GC["GenerateCode(MaglevAssembler*, ProcessingState&)"]
  end

  subgraph "Assembler Layer"
    MA["MaglevAssembler\n(src/maglev/maglev-assembler.h)"]
    TRS["MaglevAssembler::TemporaryRegisterScope\n(arch-inl.h)"]
    MC["MapCompare\n(arch-inl.h)"]
    ZLR["ZoneLabelRef\n(maglev-assembler.h)"]
  end

  subgraph "Platform Layer"
    MacroAsm["MacroAssembler\n(src/codegen/macro-assembler.h)"]
    Regs["Register / DoubleRegister\n(codegen/register.h)"]
  end

  subgraph "Deopt Support"
    EEDI["EmitEagerDeoptIf(cond, reason, node)"]
    GDL["GetDeoptLabel(node, reason)"]
    JTD["JumpToDeferredIf(cond, lambda, args...)"]
  end

  IRNode --> SVC
  IRNode --> GC
  GC --> MA
  MA --> TRS
  MA --> MC
  MA --> ZLR
  MA --> MacroAsm
  MacroAsm --> Regs
  GC --> EEDI
  GC --> GDL
  GC --> JTD
  EEDI --> GDL
```

Sources: [src/maglev/maglev-assembler.h:48-96](), [src/maglev/x64/maglev-assembler-x64-inl.h:61-150](), [src/maglev/arm64/maglev-ir-arm64.cc:53-73]()

---

