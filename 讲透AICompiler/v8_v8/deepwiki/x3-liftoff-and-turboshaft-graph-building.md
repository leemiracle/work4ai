<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · extra page Liftoff and Turboshaft Graph Building · fetched 2026-11-17 -->

# Liftoff and Turboshaft Graph Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/js-inlining-heuristic.cc](src/compiler/js-inlining-heuristic.cc)
- [src/compiler/js-inlining-heuristic.h](src/compiler/js-inlining-heuristic.h)
- [src/compiler/js-inlining.cc](src/compiler/js-inlining.cc)
- [src/compiler/js-inlining.h](src/compiler/js-inlining.h)
- [src/compiler/pipeline-data-inl.h](src/compiler/pipeline-data-inl.h)
- [src/compiler/turboshaft/assembler.h](src/compiler/turboshaft/assembler.h)
- [src/compiler/turboshaft/graph-builder.cc](src/compiler/turboshaft/graph-builder.cc)
- [src/compiler/turboshaft/machine-lowering-reducer-inl.h](src/compiler/turboshaft/machine-lowering-reducer-inl.h)
- [src/compiler/turboshaft/operations.cc](src/compiler/turboshaft/operations.cc)
- [src/compiler/turboshaft/operations.h](src/compiler/turboshaft/operations.h)
- [src/compiler/turboshaft/wasm-assembler-helpers.h](src/compiler/turboshaft/wasm-assembler-helpers.h)
- [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h](src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h)
- [src/compiler/turboshaft/wasm-lowering-reducer.h](src/compiler/turboshaft/wasm-lowering-reducer.h)
- [src/wasm/baseline/liftoff-compiler.cc](src/wasm/baseline/liftoff-compiler.cc)
- [src/wasm/function-body-decoder-impl.h](src/wasm/function-body-decoder-impl.h)
- [src/wasm/turboshaft-graph-interface.cc](src/wasm/turboshaft-graph-interface.cc)
- [src/wasm/wasm-opcodes.h](src/wasm/wasm-opcodes.h)
- [test/common/wasm/wasm-macro-gen.h](test/common/wasm/wasm-macro-gen.h)
- [test/filecheck/filecheck.status](test/filecheck/filecheck.status)
- [test/filecheck/js-wasm-wrapper-inlining-eager-deopt.js](test/filecheck/js-wasm-wrapper-inlining-eager-deopt.js)
- [test/filecheck/js-wasm-wrapper-inlining-lazy-deopt.js](test/filecheck/js-wasm-wrapper-inlining-lazy-deopt.js)
- [test/filecheck/js-wasm-wrapper-inlining-type-combos.js](test/filecheck/js-wasm-wrapper-inlining-type-combos.js)
- [test/filecheck/wasm-in-js-inlining-turboshaft-stacktrace-api.js](test/filecheck/wasm-in-js-inlining-turboshaft-stacktrace-api.js)
- [test/filecheck/wasm-in-js-inlining-turboshaft.js](test/filecheck/wasm-in-js-inlining-turboshaft.js)
- [test/message/js-wasm-wrapper-inlining-turbolev-32.out](test/message/js-wasm-wrapper-inlining-turbolev-32.out)
- [test/message/js-wasm-wrapper-inlining-turbolev-64.out](test/message/js-wasm-wrapper-inlining-turbolev-64.out)
- [test/message/message.status](test/message/message.status)
- [test/message/wasm-inlining-into-js.out](test/message/wasm-inlining-into-js.out)
- [test/mjsunit/compiler/inlining-exponential.js](test/mjsunit/compiler/inlining-exponential.js)
- [test/mjsunit/compiler/regress-379519287.js](test/mjsunit/compiler/regress-379519287.js)
- [test/mjsunit/regress/wasm/regress-498709150.js](test/mjsunit/regress/wasm/regress-498709150.js)
- [test/mjsunit/wasm/shared-everything/atomic-instructions.js](test/mjsunit/wasm/shared-everything/atomic-instructions.js)
- [test/mjsunit/wasm/wasm-gc-inlining-stacktrace-api.js](test/mjsunit/wasm/wasm-gc-inlining-stacktrace-api.js)
- [test/mjsunit/wasm/wasm-gc-inlining.js](test/mjsunit/wasm/wasm-gc-inlining.js)
- [test/mjsunit/wasm/wasm-module-builder.js](test/mjsunit/wasm/wasm-module-builder.js)
- [test/unittests/wasm/function-body-decoder-unittest.cc](test/unittests/wasm/function-body-decoder-unittest.cc)

</details>



This page covers the two WebAssembly function-body compilers in V8: the **Liftoff** baseline compiler and the **TurboshaftGraphBuildingInterface** used by the optimizing compiler. Both integrate with the shared `WasmFullDecoder` framework that parses Wasm bytecode and drives code generation through interface callbacks.

For information about the overall module compilation pipeline and code management, see [WebAssembly Compilation Pipeline](). For the architecture-specific `LiftoffAssembler` backends, see [Liftoff Assembler Backends](). For Turboshaft's general compiler infrastructure, see [Turboshaft Optimizing Compiler]().

---

## WasmFullDecoder and the Interface Pattern

Both compilers share a common driver: `WasmFullDecoder`, defined in [src/wasm/function-body-decoder-impl.h:208-209](). This is a template class parameterized over a `ValidationTag` and an `Interface` type:

```cpp
WasmFullDecoder<ValidationTag, Interface>
```

The decoder reads Wasm binary bytecode sequentially, validates (or skips validation) based on the tag, and calls methods on the `Interface` instance for each construct encountered — constants, locals, control flow, memory ops, GC ops, and so on. The interface is not called in the sense of a virtual dispatch; the whole system is monomorphized at compile time for performance.

Each interface defines:
- `Value` — a stack value type carrying compiler state (e.g., `OpIndex` for Turboshaft [src/wasm/turboshaft-graph-interface.cc:175-187](), or `ValueBase` for Liftoff [src/wasm/baseline/liftoff-compiler.cc:175-185]()).
- `Control` — a control-flow frame type (e.g., holding merge blocks or cache states).
- `FullDecoder` — a `using` alias for the instantiated decoder type [src/wasm/turboshaft-graph-interface.cc:208-209]().
- Required callback methods: `StartFunction`, `NextInstruction`, `Block`, `Loop`, `If`, `BrOrRet`, `BinOp`, `UnOp`, `MemoryLoad`, `StructGet`, etc.

**Compiler instantiation diagram:**

```mermaid
classDiagram
    class "WasmFullDecoder" {
        <<template>>
        +ValidationTag
        +Interface
        +Decode()
        +control_at(depth)
        +stack_value(index)
    }
    class "LiftoffCompiler" {
        +ValidationTag = NoValidationTag
        +Value : ValueBase
        +Control : ControlBase
        +StartFunction()
        +Block()
        +Loop()
        +BinOp()
        +MemoryLoad()
    }
    class "TurboshaftGraphBuildingInterface" {
        +ValidationTag = NoValidationTag
        +Value : OpIndex
        +Control : TSBlock ptrs
        +StartFunction()
        +Block()
        +Loop()
        +BinOp()
        +MemoryLoad()
    }
    "WasmFullDecoder" --> "LiftoffCompiler" : "drives (Liftoff path)"
    "WasmFullDecoder" --> "TurboshaftGraphBuildingInterface" : "drives (Turboshaft path)"
```

Sources: [src/wasm/function-body-decoder-impl.h:208-209](), [src/wasm/baseline/liftoff-compiler.cc:175-185](), [src/wasm/turboshaft-graph-interface.cc:175-209]()

---

## Liftoff Compiler

`LiftoffCompiler` is the baseline compiler for WebAssembly. It is a fast, single-pass compiler that generates native code directly without building an intermediate graph. It is designed for minimal compile-time latency.

### Core Architecture

| Component | Description |
|---|---|
| `LiftoffAssembler` | Wraps an arch-specific assembler; manages the register cache and stack frame [src/wasm/baseline/liftoff-compiler.cc:45](). |
| `CacheState` | Tracks which values are in registers, on the stack, or are integer constants [src/wasm/baseline/liftoff-compiler.cc:54](). |
| `VarState` | Represents a single value: `kRegister`, `kIntConst`, or `kStack` [src/wasm/baseline/liftoff-compiler.cc:45-48](). |
| `Control` | Per-control-frame state: label, `ElseState`, `TryInfo`, cache state snapshot [src/wasm/baseline/liftoff-compiler.cc:175-185](). |
| `OutOfLineCode` | Records deferred traps, stack checks, and tier-up checks emitted after the main body [src/wasm/baseline/liftoff-compiler.cc:60](). |

**Liftoff control flow and state management:**

```mermaid
flowchart TD
    fd["WasmFullDecoder::Decode()"]
    si["LiftoffCompiler::NextInstruction()"]
    cs["LiftoffAssembler::CacheState"]
    vs["VarState(kRegister|kIntConst|kStack)"]
    lbl["MovableLabel (per Control)"]
    asm["LiftoffAssembler (arch-specific)"]

    fd --> si
    si --> asm
    asm --> cs
    cs --> vs
    si --> lbl
```

Sources: [src/wasm/baseline/liftoff-compiler.cc:45-61](), [src/wasm/baseline/liftoff-compiler.cc:144-166](), [src/wasm/baseline/liftoff-compiler.cc:175-185]()

### Tier-Up and Out-of-Line Code

Liftoff emits periodic tier-up checks at function entries and loop back-edges. These are implemented as `OutOfLineCode` entries that call `Builtin::kWasmTriggerTierUp`. Two cost constants control the check frequency:

- `kTierUpCostForCheck = 20` — cost of each check itself [src/wasm/baseline/liftoff-compiler.cc:132]().
- `kTierUpCostForFunctionEntry = 40` — cost of the function prologue [src/wasm/baseline/liftoff-compiler.cc:132]().

Stack-guard checks (for growable stacks) similarly emit `Builtin::kWasmStackGuard` or `Builtin::kWasmGrowableStackGuard` OOL code.

### Control Flow

Liftoff implements control flow by maintaining per-frame cache-state snapshots and labels:

- **Block**: creates a `MovableLabel` for the end of the block; at `PopControl`, merges the cache state [src/wasm/baseline/liftoff-compiler.cc:144-166]().
- **Loop**: emits a loop header label; at the back-edge, restores the snapshot from loop entry. Tier-up checks are inserted at loop headers.
- **If/Else**: saves `ElseState` at the `if`; at `Else`, restores the cache state and jumps to the merge point.
- **Try/Catch**: saves `TryInfo::catch_state`; exception landing pads are emitted as OOL code.

The `FreezeCacheState` RAII witness enforces that the cache state is not modified inside conditionally-executed code paths [src/wasm/baseline/liftoff-compiler.cc:54-61]().

---

## Turboshaft Graph Building Interface

`TurboshaftGraphBuildingInterface` translates Wasm bytecode into a Turboshaft IR graph by implementing the decoder interface and emitting Turboshaft operations through an `Assembler`.

### Assembler Configuration

The Turboshaft assembler used for Wasm graph building is instantiated with three reducers in its chain:

```cpp
using Assembler = compiler::turboshaft::Assembler<
    compiler::turboshaft::SelectLoweringReducer,
    compiler::turboshaft::DataViewLoweringReducer,
    compiler::turboshaft::VariableReducer>;
```

[src/wasm/turboshaft-graph-interface.cc:203-206]()

`VariableReducer` is important for SSA construction during graph building, particularly for loop phi insertion [src/compiler/turboshaft/operations.h:75-81]().

### Key Data Structures

| Field | Type | Purpose |
|---|---|---|
| `ssa_env_` | `ZoneVector<OpIndex>` | SSA values for locals; indexed by local slot. |
| `block_phis_` | `BlockPhis` | Tracks pending phi inputs for each block [src/wasm/turboshaft-graph-interface.cc:210](). |
| `instance_cache_` | `InstanceCache` | Caches frequently accessed `WasmTrustedInstanceData` fields [src/wasm/turboshaft-graph-interface.cc:211](). |
| `mode_` | `Mode` | Whether this is a root function or an inlined callee [src/wasm/turboshaft-graph-interface.cc:212-217](). |

### Compilation Modes

`TurboshaftGraphBuildingInterface` supports four modes for handling inlining:

| Mode | Description |
|---|---|
| `kRegular` | Top-level Wasm function; emits standard prologue and parameters. |
| `kInlinedUnhandled` | Inlined callee with no catch; exceptions propagate to caller. |
| `kInlinedWithCatch` | Inlined callee within a try-catch; exceptions go to a catch block. |
| `kInlinedTailCall` | Inlined tail call; no return block, jumps to caller's return. |

[src/wasm/turboshaft-graph-interface.cc:212-217]()

### SSA Environment and Phi Construction

The `ssa_env_` vector maps local variable indices to `OpIndex` values. When a local is written (`LocalSet`, `LocalTee`), the SSA environment is updated. When a block merge point is reached, phi nodes are constructed from all incoming edges.

Block phi management uses the `BlockPhis` inner class and `SetupControlFlowEdge` / `BindBlockAndGeneratePhis` helpers:

- **`NewBlockWithPhis`** — allocates a new Turboshaft block and registers it for phi insertion.
- **`SetupControlFlowEdge`** — records SSA env values and stack values as potential phi inputs when branching to a block.
- **`BindBlockAndGeneratePhis`** — when a block is finally bound, materializes the phis from all recorded inputs.

```mermaid
sequenceDiagram
    participant "WasmFullDecoder" as dec
    participant "TurboshaftGraphBuildingInterface" as iface
    participant "Assembler" as asm

    dec->>iface: "Block()"
    iface->>asm: "NewBlock() → merge_block"
    dec->>iface: "NextInstruction()"
    iface->>iface: "BrOrRet(depth)"
    iface->>asm: "Goto(merge_block)"
    dec->>iface: "PopControl()"
    iface->>asm: "Phi([inputs...])"
```

Sources: [src/wasm/turboshaft-graph-interface.cc:175-199](), [src/compiler/turboshaft/graph-builder.cc:120-140]()

### Loop Handling

Loops use `PendingLoopPhi` nodes as placeholders for backedge values, which are resolved when `PopControl` processes the loop:

1. `Loop()` is called: a loop header block is created; `PendingLoopPhi` operations are emitted for each assigned local and stack value [src/compiler/turboshaft/operations.h:82]().
2. On backedge: `BindBlockAndGeneratePhis` resolves the merge block values; a `Goto` to the loop header replaces each `PendingLoopPhi` with a proper `PhiOp` with two inputs (entry value and backedge value) [src/compiler/turboshaft/graph-builder.cc:126-140]().

---

## Wasm-Specific Operations in the Turboshaft IR

The Turboshaft IR has a dedicated set of Wasm operations, all defined in `TURBOSHAFT_WASM_OPERATION_LIST` in [src/compiler/turboshaft/operations.h:119-147](). These are high-level nodes emitted by `TurboshaftGraphBuildingInterface`.

| Operation | Purpose |
|---|---|
| `WasmStackCheck` | Stack/loop safety check (tier-up or grow stack) [src/compiler/turboshaft/operations.h:120](). |
| `GlobalGet` / `GlobalSet` | Access Wasm module globals via `WasmTrustedInstanceData` [src/compiler/turboshaft/operations.h:122-123](). |
| `Null` / `IsNull` / `AssertNotNull` | Null reference handling [src/compiler/turboshaft/operations.h:126-128](). |
| `RttCanon` | Canonical RTT (runtime type) lookup for GC type checks [src/compiler/turboshaft/operations.h:129](). |
| `WasmTypeCheck` / `WasmTypeCast` | GC subtype checks and casts [src/compiler/turboshaft/operations.h:130-131](). |
| `StructGet` / `StructSet` | WasmGC struct field access [src/compiler/turboshaft/operations.h:135-136](). |
| `ArrayGet` / `ArraySet` / `ArrayLength` | WasmGC array operations [src/compiler/turboshaft/operations.h:138-141](). |
| `WasmAllocateArray` / `WasmAllocateStruct` | GC object allocation [src/compiler/turboshaft/operations.h:142-143](). |

---

## WasmLoweringReducer

`WasmLoweringReducer` (defined in [src/compiler/turboshaft/wasm-lowering-reducer.h:27]()) is the Turboshaft reducer that converts Wasm-specific IR operations into machine-level operations.

Key lowerings:

- **`GlobalGet` / `GlobalSet`**: loads the global's offset from `WasmTrustedInstanceData`, then emits a `Load` or `Store` [src/compiler/turboshaft/wasm-lowering-reducer.h:31-40]().
- **`RootConstant`**: emits a load from the root register using `IsolateData::root_slot_offset` [src/compiler/turboshaft/wasm-lowering-reducer.h:42-47]().
- **`Null`**: reduces to `RootConstant(kWasmNull)` or `RootConstant(kNullValue)` [src/compiler/turboshaft/wasm-lowering-reducer.h:60-64]().
- **`AssertNotNull`**: emits an explicit null check via `TrapIf(IsNull(...))` or a trap-on-null memory load [src/compiler/turboshaft/wasm-lowering-reducer.h:72-99]().
- **`WasmTypeCheck` / `WasmTypeCast`**: complex lowerings walking the supertype chain or using RTT for instance checks [src/compiler/turboshaft/wasm-lowering-reducer.h:109-125]().

Sources: [src/compiler/turboshaft/wasm-lowering-reducer.h:27-125](), [src/compiler/turboshaft/machine-lowering-reducer-inl.h:50]()

---

## WasmInJSInliningReducer

`WasmInJSInliningReducer` (defined in [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:41]()) intercepts `Call` operations in JavaScript that target Wasm functions and replaces them with inlined Wasm body graphs.

It uses `TryInlineJSWasmCallWrapperAndBody` for full JS-to-Wasm wrapper inlining (currently implemented for the Turbolev frontend) [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:101-138]().

```mermaid
sequenceDiagram
    participant "JS Turboshaft Pipeline" as js
    participant "WasmInJSInliningReducer" as red
    participant "WasmFullDecoder" as dec

    js->>red: "REDUCE(Call) with js_wasm_call_parameters"
    red->>dec: "Decode Wasm function body"
    dec-->>red: "Wasm body Ops emitted into JS graph"
    red-->>js: "returns inlined result OpIndex"
```

Sources: [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:41-151](), [src/compiler/turboshaft/wasm-in-js-inlining-reducer-inl.h:66-81]()

---

