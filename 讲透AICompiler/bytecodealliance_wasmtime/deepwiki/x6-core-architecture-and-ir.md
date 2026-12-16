<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Core Architecture and IR · fetched 2026-11-17 -->

# Core Architecture and IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/build.rs](cranelift/codegen/build.rs)
- [cranelift/codegen/meta/src/cdsl/formats.rs](cranelift/codegen/meta/src/cdsl/formats.rs)
- [cranelift/codegen/meta/src/cdsl/instructions.rs](cranelift/codegen/meta/src/cdsl/instructions.rs)
- [cranelift/codegen/meta/src/cdsl/operands.rs](cranelift/codegen/meta/src/cdsl/operands.rs)
- [cranelift/codegen/meta/src/cdsl/settings.rs](cranelift/codegen/meta/src/cdsl/settings.rs)
- [cranelift/codegen/meta/src/cdsl/types.rs](cranelift/codegen/meta/src/cdsl/types.rs)
- [cranelift/codegen/meta/src/cdsl/typevar.rs](cranelift/codegen/meta/src/cdsl/typevar.rs)
- [cranelift/codegen/meta/src/gen_inst.rs](cranelift/codegen/meta/src/gen_inst.rs)
- [cranelift/codegen/meta/src/gen_settings.rs](cranelift/codegen/meta/src/gen_settings.rs)
- [cranelift/codegen/meta/src/gen_types.rs](cranelift/codegen/meta/src/gen_types.rs)
- [cranelift/codegen/meta/src/isa/mod.rs](cranelift/codegen/meta/src/isa/mod.rs)
- [cranelift/codegen/meta/src/lib.rs](cranelift/codegen/meta/src/lib.rs)
- [cranelift/codegen/meta/src/shared/entities.rs](cranelift/codegen/meta/src/shared/entities.rs)
- [cranelift/codegen/meta/src/shared/formats.rs](cranelift/codegen/meta/src/shared/formats.rs)
- [cranelift/codegen/meta/src/shared/immediates.rs](cranelift/codegen/meta/src/shared/immediates.rs)
- [cranelift/codegen/meta/src/shared/mod.rs](cranelift/codegen/meta/src/shared/mod.rs)
- [cranelift/codegen/meta/src/shared/types.rs](cranelift/codegen/meta/src/shared/types.rs)
- [cranelift/codegen/meta/src/unique_table.rs](cranelift/codegen/meta/src/unique_table.rs)
- [cranelift/codegen/src/alias_analysis.rs](cranelift/codegen/src/alias_analysis.rs)
- [cranelift/codegen/src/context.rs](cranelift/codegen/src/context.rs)
- [cranelift/codegen/src/dominator_tree.rs](cranelift/codegen/src/dominator_tree.rs)
- [cranelift/codegen/src/egraph/mod.rs](cranelift/codegen/src/egraph/mod.rs)
- [cranelift/codegen/src/flowgraph.rs](cranelift/codegen/src/flowgraph.rs)
- [cranelift/codegen/src/incremental_cache.rs](cranelift/codegen/src/incremental_cache.rs)
- [cranelift/codegen/src/inst_predicates.rs](cranelift/codegen/src/inst_predicates.rs)
- [cranelift/codegen/src/ir/constant.rs](cranelift/codegen/src/ir/constant.rs)
- [cranelift/codegen/src/ir/dfg.rs](cranelift/codegen/src/ir/dfg.rs)
- [cranelift/codegen/src/ir/entities.rs](cranelift/codegen/src/ir/entities.rs)
- [cranelift/codegen/src/ir/extfunc.rs](cranelift/codegen/src/ir/extfunc.rs)
- [cranelift/codegen/src/ir/function.rs](cranelift/codegen/src/ir/function.rs)
- [cranelift/codegen/src/ir/globalvalue.rs](cranelift/codegen/src/ir/globalvalue.rs)
- [cranelift/codegen/src/ir/instructions.rs](cranelift/codegen/src/ir/instructions.rs)
- [cranelift/codegen/src/ir/jumptable.rs](cranelift/codegen/src/ir/jumptable.rs)
- [cranelift/codegen/src/ir/layout.rs](cranelift/codegen/src/ir/layout.rs)
- [cranelift/codegen/src/ir/mod.rs](cranelift/codegen/src/ir/mod.rs)
- [cranelift/codegen/src/ir/stackslot.rs](cranelift/codegen/src/ir/stackslot.rs)
- [cranelift/codegen/src/ir/types.rs](cranelift/codegen/src/ir/types.rs)
- [cranelift/codegen/src/lib.rs](cranelift/codegen/src/lib.rs)
- [cranelift/codegen/src/machinst/blockorder.rs](cranelift/codegen/src/machinst/blockorder.rs)
- [cranelift/codegen/src/opts.rs](cranelift/codegen/src/opts.rs)
- [cranelift/codegen/src/post_dominator_tree.rs](cranelift/codegen/src/post_dominator_tree.rs)
- [cranelift/codegen/src/prelude_opt.isle](cranelift/codegen/src/prelude_opt.isle)
- [cranelift/codegen/src/remove_constant_phis.rs](cranelift/codegen/src/remove_constant_phis.rs)
- [cranelift/codegen/src/timing.rs](cranelift/codegen/src/timing.rs)
- [cranelift/codegen/src/unreachable_code.rs](cranelift/codegen/src/unreachable_code.rs)
- [cranelift/codegen/src/verifier/mod.rs](cranelift/codegen/src/verifier/mod.rs)
- [cranelift/codegen/src/write.rs](cranelift/codegen/src/write.rs)
- [cranelift/docs/add-a-clif-instruction.md](cranelift/docs/add-a-clif-instruction.md)
- [cranelift/docs/compare-llvm.md](cranelift/docs/compare-llvm.md)
- [cranelift/docs/ir.md](cranelift/docs/ir.md)
- [cranelift/docs/isle-integration.md](cranelift/docs/isle-integration.md)
- [cranelift/docs/testing.md](cranelift/docs/testing.md)
- [cranelift/filetests/filetests/alias/control-flow-join-lossy.clif](cranelift/filetests/filetests/alias/control-flow-join-lossy.clif)
- [cranelift/filetests/filetests/alias/idempotent-store.clif](cranelift/filetests/filetests/alias/idempotent-store.clif)
- [cranelift/filetests/filetests/alias/not-dead-atomic-store-before-trap.clif](cranelift/filetests/filetests/alias/not-dead-atomic-store-before-trap.clif)
- [cranelift/filetests/filetests/egraph/i128-opts.clif](cranelift/filetests/filetests/egraph/i128-opts.clif)
- [cranelift/filetests/filetests/egraph/issue-13365.clif](cranelift/filetests/filetests/egraph/issue-13365.clif)
- [cranelift/filetests/filetests/isa/riscv64/issue-12811.clif](cranelift/filetests/filetests/isa/riscv64/issue-12811.clif)
- [cranelift/filetests/src/test_alias_analysis.rs](cranelift/filetests/src/test_alias_analysis.rs)
- [cranelift/frontend/src/frontend.rs](cranelift/frontend/src/frontend.rs)
- [cranelift/frontend/src/frontend/safepoints.rs](cranelift/frontend/src/frontend/safepoints.rs)
- [cranelift/frontend/src/lib.rs](cranelift/frontend/src/lib.rs)
- [cranelift/frontend/src/ssa.rs](cranelift/frontend/src/ssa.rs)
- [cranelift/frontend/src/switch.rs](cranelift/frontend/src/switch.rs)
- [cranelift/frontend/src/variable.rs](cranelift/frontend/src/variable.rs)
- [cranelift/reader/src/lexer.rs](cranelift/reader/src/lexer.rs)
- [cranelift/reader/src/parser.rs](cranelift/reader/src/parser.rs)
- [cranelift/umbrella/src/lib.rs](cranelift/umbrella/src/lib.rs)
- [tests/disas/idempotent-store.wat](tests/disas/idempotent-store.wat)
- [tests/misc_testsuite/gc/issue-13480.wast](tests/misc_testsuite/gc/issue-13480.wast)

</details>



Cranelift is designed as a modular compilation infrastructure with clear boundaries between crates and compilation stages. The core architecture revolves around the `cranelift-codegen` crate, which provides the intermediate representation (IR), optimization passes, and code generation pipeline.

The Cranelift IR is a Static Single Assignment (SSA) form representation that serves as the central data structure for representing programs during compilation. The IR is largely generated from meta-language definitions in `cranelift-codegen-meta`, which produces Rust code for instruction formats, opcodes, and type constraints during the build process.

## Cranelift Crate Ecosystem

Cranelift is organized into several focused crates that work together:

### Core Crates

| Crate | Purpose | Key Types |
|-------|---------|-----------|
| `cranelift-codegen` | Core IR, optimization, code generation | `Function`, `DataFlowGraph`, `TargetIsa` |
| `cranelift-frontend` | IR builder with SSA construction | `FunctionBuilder`, `FunctionBuilderContext` |
| `cranelift-entity` | Entity reference system | `PrimaryMap`, `SecondaryMap`, `EntityRef` |
| `cranelift-reader` | Parser for textual IR (.clif files) | `parse_functions`, `TestFile` |

Sources: [cranelift/codegen/src/ir/function.rs:1-30](), [cranelift/frontend/src/frontend.rs:1-40](), [cranelift/entity/src/lib.rs:1-20](), [cranelift/reader/src/parser.rs:1-30]()

## IR Data Structures

Cranelift IR is built around several key data structures that work together to represent program semantics:

**IR Component Hierarchy**

```mermaid
graph TB
    Function["Function (ir::function::Function)"]
    FunctionStencil["FunctionStencil (ir::function::FunctionStencil)"]
    FunctionParameters["FunctionParameters (ir::function::FunctionParameters)"]
    DataFlowGraph["DataFlowGraph (ir::dfg::DataFlowGraph)"]
    Layout["Layout (ir::layout::Layout)"]
    
    Insts["insts: PrimaryMap<Inst, InstructionData>"]
    Blocks["blocks: Blocks (PrimaryMap<Block, BlockData>)"]
    results["results: SecondaryMap<Inst, ValueList>"]
    value_lists["value_lists: ValueListPool"]
    
    block_insts["block_insts: SecondaryMap<Block, InstNode>"]
    inst_blocks["inst_blocks: SecondaryMap<Inst, BlockNode>"]
    
    InstructionData["InstructionData (ir::instructions::InstructionData)"]
    Opcode["Opcode (ir::instructions::Opcode)"]
    
    Function --> FunctionStencil
    Function --> FunctionParameters
    FunctionStencil --> DataFlowGraph
    FunctionStencil --> Layout
    
    DataFlowGraph --> Insts
    DataFlowGraph --> Blocks
    DataFlowGraph --> results
    DataFlowGraph --> value_lists
    
    Layout --> block_insts
    Layout --> inst_blocks
    
    Insts --> InstructionData
    InstructionData --> Opcode
```

Sources: [cranelift/codegen/src/ir/function.rs:152-180](), [cranelift/codegen/src/ir/dfg.rs:108-167](), [cranelift/codegen/src/ir/layout.rs:1-50]()

### Function Structure
The `Function` struct is the top-level container for Cranelift IR. It manages the function's name, signature, and the actual code body via the `FunctionStencil`.
- `signature: Signature` - The function's calling convention and parameters [cranelift/codegen/src/ir/function.rs:165-165]().
- `dfg: DataFlowGraph` - Data flow information including instructions and values [cranelift/codegen/src/ir/function.rs:177-177]().
- `layout: Layout` - The physical ordering of blocks and instructions [cranelift/codegen/src/ir/function.rs:180-180]().

### DataFlowGraph (DFG)
The `DataFlowGraph` tracks data dependencies and SSA values. Key fields from [cranelift/codegen/src/ir/dfg.rs:110-167]():
- `insts: Insts` - A `PrimaryMap` of all instructions in the function [cranelift/codegen/src/ir/dfg.rs:113-113]().
- `blocks: Blocks` - A `PrimaryMap` of all basic blocks [cranelift/codegen/src/ir/dfg.rs:128-128]().
- `value_lists: ValueListPool` - A memory pool for variable-length argument lists, used when instructions have more operands than can fit in the 16-byte `InstructionData` [cranelift/codegen/src/ir/instructions.rs:28-34]().
- `signatures: PrimaryMap<SigRef, Signature>` - Signatures for indirect calls and external functions [cranelift/codegen/src/ir/dfg.rs:148-148]().

## Meta-Generated IR Components

Much of Cranelift's IR is generated at build time from meta-language definitions in `cranelift-codegen-meta`. This ensures that instruction formats and opcodes are consistent across the compiler.

**Build-Time Code Generation Pipeline**

```mermaid
graph LR
    meta_src["cranelift-codegen/meta/src/gen_inst.rs"]
    cdsl_inst["cranelift-codegen/meta/src/cdsl/instructions.rs"]
    cdsl_fmt["cranelift-codegen/meta/src/cdsl/formats.rs"]
    build_rs["cranelift-codegen/build.rs"]
    out_dir["OUT_DIR/opcodes.rs, instructions.rs, etc."]
    codegen_ir["cranelift-codegen/src/ir/"]
    
    build_rs -- "invokes meta::generate" --> meta_src
    meta_src -- "reads definitions from" --> cdsl_inst
    meta_src -- "reads definitions from" --> cdsl_fmt
    meta_src -- "generates Rust code into" --> out_dir
    out_dir -- "included by" --> codegen_ir
```

Sources: [cranelift/codegen/meta/src/gen_inst.rs:1-15](), [cranelift/codegen/meta/src/cdsl/instructions.rs:33-78](), [cranelift/codegen/meta/src/cdsl/formats.rs:1-10](), [cranelift/codegen/build.rs:77-82]()

The `InstructionData` enum is generated to be exactly 16 bytes on 64-bit architectures [cranelift/codegen/meta/src/gen_inst.rs:58-62](). If an instruction requires more space, it uses a `ValueList` to store additional operands out-of-line in the DFG's pool [cranelift/codegen/src/ir/instructions.rs:28-31]().

## Entity Reference System

Cranelift uses the `cranelift-entity` crate to implement a type-safe indexing system. Entities like `Value`, `Inst`, and `Block` are newtype wrappers around `u32`.

| Entity Type | Description |
|-------------|-------------|
| `Value` | An SSA value, either an instruction result or a block parameter [cranelift/codegen/src/ir/dfg.rs:102-104](). |
| `Inst` | A reference to an instruction in the `DataFlowGraph` [cranelift/codegen/src/ir/dfg.rs:30-31](). |
| `Block` | A reference to a basic block [cranelift/codegen/src/ir/dfg.rs:51-51](). |
| `SigRef` | A reference to a function signature [cranelift/codegen/src/ir/dfg.rs:148-148](). |

Sources: [cranelift/codegen/src/ir/dfg.rs:1-167](), [cranelift/codegen/src/ir/entities.rs:1-30]()

## Type System

The `Type` struct encodes type information in a 16-bit representation [cranelift/codegen/src/ir/types.rs:24-26](). It supports scalars (integers, floats) and SIMD vectors.

- **Integers**: `I8`, `I16`, `I32`, `I64`, `I128` [cranelift/codegen/src/ir/types.rs:15-15]().
- **Floats**: `F16`, `F32`, `F64`, `F128` [cranelift/codegen/src/ir/types.rs:17-17]().
- **Vectors**: Power-of-two lanes up to 256 [cranelift/codegen/src/ir/types.rs:19-19]().

Key operations include `lane_type()` to extract the scalar type and `as_int()` to find the integer type of equivalent bit-width [cranelift/codegen/src/ir/types.rs:40-46](), [cranelift/codegen/src/ir/types.rs:160-169]().

## IR Construction with FunctionBuilder

The `cranelift-frontend` crate provides `FunctionBuilder` to simplify IR generation and handle SSA construction (phi-node insertion) automatically.

**FunctionBuilder Components**

```mermaid
graph TB
    FunctionBuilder["FunctionBuilder (cranelift_frontend::frontend::FunctionBuilder)"]
    func["func: &mut Function"]
    func_ctx["func_ctx: &mut FunctionBuilderContext"]
    srcloc["srcloc: ir::SourceLoc"]
    position["position: PackedOption<Block>"]
    
    FunctionBuilderContext["FunctionBuilderContext (cranelift_frontend::frontend::FunctionBuilderContext)"]
    ssa["ssa: SSABuilder"]
    status["status: SecondaryMap<Block, BlockStatus>"]
    variables["variables: PrimaryMap<Variable, Type>"]
    safepoints["safepoints: SafepointSpiller"]
    
    SSABuilder["SSABuilder (cranelift_frontend::ssa::SSABuilder)"]
    ssa_variables["variables: SecondaryMap<Variable, SecondaryMap<Block, PackedOption<Value>>>"]
    ssa_ssa_blocks["ssa_blocks: SecondaryMap<Block, SSABlockData>"]
    
    FuncInstBuilder["FuncInstBuilder (cranelift_frontend::frontend::FuncInstBuilder)"]
    
    FunctionBuilder --> func
    FunctionBuilder --> func_ctx
    FunctionBuilder --> srcloc
    FunctionBuilder --> position
    
    func_ctx --> FunctionBuilderContext
    FunctionBuilderContext --> ssa
    FunctionBuilderContext --> status
    FunctionBuilderContext --> variables
    FunctionBuilderContext --> safepoints
    
    ssa --> SSABuilder
    SSABuilder --> ssa_variables
    SSABuilder --> ssa_ssa_blocks
    
    FunctionBuilder -- "ins()" --> FuncInstBuilder
    FunctionBuilder -- "def_var(Variable, Value)" --> ssa
    FunctionBuilder -- "use_var(Variable) -> Value" --> ssa
    FunctionBuilder -- "seal_block(Block)" --> ssa
```

Sources: [cranelift/frontend/src/frontend.rs:30-50](), [cranelift/frontend/src/ssa.rs:33-60]()

### SSA Construction
The `SSABuilder` manages the mapping between high-level variables and SSA values.
- `def_var`: Assigns a `Value` to a `Variable` within a specific `Block` [cranelift/frontend/src/ssa.rs:36-38]().
- `use_var`: Retrieves the `Value` for a `Variable`. If the variable was defined in a predecessor block, `SSABuilder` automatically inserts block parameters (phi nodes) [cranelift/frontend/src/ssa.rs:41-43]().
- `seal_block`: Notifies the builder that all predecessors for a block have been discovered, allowing it to finalize phi nodes [cranelift/frontend/src/ssa.rs:30-32]().

## Compilation Pipeline Stages

The compilation process in Cranelift, managed by the `Context` struct, involves several distinct stages. These stages transform the initial Cranelift IR into optimized machine code.

**Cranelift Compilation Pipeline**

```mermaid
graph TD
    A[Initial CLIF IR] --> B{Context::optimize()};
    B --> B1[nan_canonicalization (if enabled)];
    B1 --> B2[verify_if];
    B2 --> B3[compute_cfg];
    B3 --> B4[compute_domtree];
    B4 --> B5[eliminate_unreachable_code];
    B5 --> B6[remove_constant_phis];
    B6 --> B7[resolve_all_aliases];
    B7 --> B8[egraph_pass (if opt_level != None)];
    B8 --> C{TargetIsa::compile_function()};
    C --> C1[Instruction Selection (ISLE)];
    C1 --> C2[Register Allocation (regalloc2)];
    C2 --> C3[Code Emission];
    C3 --> D[CompiledCode];

    subgraph Context::compile_stencil
        B --> C
    end
```

Sources: [cranelift/codegen/src/context.rs:131-153](), [cranelift/codegen/src/context.rs:159-198]()

1.  **Initial CLIF IR**: The function starts as Cranelift IR, typically built using `FunctionBuilder`.
2.  **`Context::optimize()`**: This phase performs various IR-level optimizations:
    *   `nan_canonicalization`: Ensures NaN values are canonicalized if enabled by flags [cranelift/codegen/src/context.rs:181-183]().
    *   `verify_if`: Verifies the IR's correctness [cranelift/codegen/src/context.rs:185-185]().
    *   `compute_cfg`: Computes the Control Flow Graph [cranelift/codegen/src/context.rs:187-187]().
    *   `compute_domtree`: Computes the Dominator Tree [cranelift/codegen/src/context.rs:188-188]().
    *   `eliminate_unreachable_code`: Removes code that cannot be reached [cranelift/codegen/src/context.rs:189-189]().
    *   `remove_constant_phis`: Optimizes phi nodes with constant arguments [cranelift/codegen/src/context.rs:190-190]().
    *   `resolve_all_aliases`: Resolves memory aliases [cranelift/codegen/src/context.rs:192-192]().
    *   `egraph_pass`: Applies e-graph based optimizations if the optimization level is not `None` [cranelift/codegen/src/context.rs:194-196]().
3.  **`TargetIsa::compile_function()`**: This is the backend-specific code generation phase:
    *   **Instruction Selection**: Transforms Cranelift IR instructions into machine-specific instructions, often using ISLE (Instruction Selection Logic Engine).
    *   **Register Allocation**: Assigns physical registers to virtual registers using `regalloc2` [cranelift/codegen/src/context.rs:146-146]().
    *   **Code Emission**: Generates the final binary machine code.
4.  **CompiledCode**: The output is `CompiledCode`, containing the machine code and associated metadata.

## Verification System

Cranelift includes a `verifier` to ensure the IR is well-formed before and after optimization passes. It checks:
- **Block Integrity**: Every block ends in a terminator [cranelift/codegen/src/verifier/mod.rs:8-9]().
- **SSA Form**: Values used by an instruction must dominate that instruction [cranelift/codegen/src/verifier/mod.rs:23-24]().
- **Type Checking**: Operands must match the opcode's type constraints [cranelift/codegen/src/verifier/mod.rs:33-35]().
- **CFG Integrity**: Branches and jumps must match the Control Flow Graph [cranelift/codegen/src/verifier/mod.rs:27-28]().

Sources: [cranelift/codegen/src/verifier/mod.rs:1-65]()

---

