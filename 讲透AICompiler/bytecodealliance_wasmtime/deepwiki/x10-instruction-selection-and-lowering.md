<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Instruction Selection and Lowering · fetched 2026-11-17 -->

# Instruction Selection and Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/ctxhash.rs](cranelift/codegen/src/ctxhash.rs)
- [cranelift/codegen/src/egraph/cost.rs](cranelift/codegen/src/egraph/cost.rs)
- [cranelift/codegen/src/egraph/elaborate.rs](cranelift/codegen/src/egraph/elaborate.rs)
- [cranelift/codegen/src/isa/aarch64/mod.rs](cranelift/codegen/src/isa/aarch64/mod.rs)
- [cranelift/codegen/src/isa/mod.rs](cranelift/codegen/src/isa/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/mod.rs](cranelift/codegen/src/isa/pulley_shared/mod.rs)
- [cranelift/codegen/src/isa/riscv64/mod.rs](cranelift/codegen/src/isa/riscv64/mod.rs)
- [cranelift/codegen/src/isa/s390x/mod.rs](cranelift/codegen/src/isa/s390x/mod.rs)
- [cranelift/codegen/src/isa/x64/mod.rs](cranelift/codegen/src/isa/x64/mod.rs)
- [cranelift/codegen/src/machinst/buffer.rs](cranelift/codegen/src/machinst/buffer.rs)
- [cranelift/codegen/src/machinst/compile.rs](cranelift/codegen/src/machinst/compile.rs)
- [cranelift/codegen/src/machinst/lower.rs](cranelift/codegen/src/machinst/lower.rs)
- [cranelift/codegen/src/machinst/mod.rs](cranelift/codegen/src/machinst/mod.rs)
- [cranelift/codegen/src/machinst/vcode.rs](cranelift/codegen/src/machinst/vcode.rs)
- [cranelift/codegen/src/opts/README.md](cranelift/codegen/src/opts/README.md)
- [cranelift/codegen/src/opts/arithmetic.isle](cranelift/codegen/src/opts/arithmetic.isle)
- [cranelift/codegen/src/opts/bitops.isle](cranelift/codegen/src/opts/bitops.isle)
- [cranelift/codegen/src/opts/cprop.isle](cranelift/codegen/src/opts/cprop.isle)
- [cranelift/codegen/src/opts/extends.isle](cranelift/codegen/src/opts/extends.isle)
- [cranelift/codegen/src/opts/selects.isle](cranelift/codegen/src/opts/selects.isle)
- [cranelift/codegen/src/opts/shifts.isle](cranelift/codegen/src/opts/shifts.isle)
- [cranelift/codegen/src/opts/spaceship.isle](cranelift/codegen/src/opts/spaceship.isle)
- [cranelift/codegen/src/scoped_hash_map.rs](cranelift/codegen/src/scoped_hash_map.rs)
- [cranelift/filetests/filetests/egraph/arithmetic-precise.clif](cranelift/filetests/filetests/egraph/arithmetic-precise.clif)
- [cranelift/filetests/filetests/egraph/arithmetic.clif](cranelift/filetests/filetests/egraph/arithmetic.clif)
- [cranelift/filetests/filetests/egraph/bitops.clif](cranelift/filetests/filetests/egraph/bitops.clif)
- [cranelift/filetests/filetests/egraph/cprop-splat.clif](cranelift/filetests/filetests/egraph/cprop-splat.clif)
- [cranelift/filetests/filetests/egraph/cprop.clif](cranelift/filetests/filetests/egraph/cprop.clif)
- [cranelift/filetests/filetests/egraph/extends.clif](cranelift/filetests/filetests/egraph/extends.clif)
- [cranelift/filetests/filetests/egraph/fold-bitops.clif](cranelift/filetests/filetests/egraph/fold-bitops.clif)
- [cranelift/filetests/filetests/egraph/issue-10409.clif](cranelift/filetests/filetests/egraph/issue-10409.clif)
- [cranelift/filetests/filetests/egraph/issue-7875.clif](cranelift/filetests/filetests/egraph/issue-7875.clif)
- [cranelift/filetests/filetests/egraph/licm.clif](cranelift/filetests/filetests/egraph/licm.clif)
- [cranelift/filetests/filetests/egraph/remat.clif](cranelift/filetests/filetests/egraph/remat.clif)
- [cranelift/filetests/filetests/egraph/select.clif](cranelift/filetests/filetests/egraph/select.clif)
- [cranelift/filetests/filetests/egraph/selects.clif](cranelift/filetests/filetests/egraph/selects.clif)
- [cranelift/filetests/filetests/egraph/shifts.clif](cranelift/filetests/filetests/egraph/shifts.clif)
- [cranelift/filetests/filetests/egraph/skeleton.clif](cranelift/filetests/filetests/egraph/skeleton.clif)
- [cranelift/filetests/filetests/egraph/spaceship.clif](cranelift/filetests/filetests/egraph/spaceship.clif)
- [cranelift/filetests/filetests/isa/aarch64/extr.clif](cranelift/filetests/filetests/isa/aarch64/extr.clif)
- [cranelift/filetests/filetests/runtests/arithmetic.clif](cranelift/filetests/filetests/runtests/arithmetic.clif)
- [cranelift/filetests/filetests/runtests/bitops.clif](cranelift/filetests/filetests/runtests/bitops.clif)
- [cranelift/filetests/filetests/runtests/fold-bitops.clif](cranelift/filetests/filetests/runtests/fold-bitops.clif)
- [cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif](cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif)
- [cranelift/filetests/filetests/runtests/issue-6859.clif](cranelift/filetests/filetests/runtests/issue-6859.clif)
- [cranelift/filetests/filetests/runtests/select.clif](cranelift/filetests/filetests/runtests/select.clif)
- [cranelift/isle/docs/language-reference.md](cranelift/isle/docs/language-reference.md)
- [cranelift/isle/isle/build.rs](cranelift/isle/isle/build.rs)
- [cranelift/isle/isle/isle_examples/run/tuple_variants.isle](cranelift/isle/isle/isle_examples/run/tuple_variants.isle)
- [cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs](cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs)
- [cranelift/isle/isle/src/ast.rs](cranelift/isle/isle/src/ast.rs)
- [cranelift/isle/isle/src/codegen.rs](cranelift/isle/isle/src/codegen.rs)
- [cranelift/isle/isle/src/compile.rs](cranelift/isle/isle/src/compile.rs)
- [cranelift/isle/isle/src/error.rs](cranelift/isle/isle/src/error.rs)
- [cranelift/isle/isle/src/lexer.rs](cranelift/isle/isle/src/lexer.rs)
- [cranelift/isle/isle/src/lib.rs](cranelift/isle/isle/src/lib.rs)
- [cranelift/isle/isle/src/overlap.rs](cranelift/isle/isle/src/overlap.rs)
- [cranelift/isle/isle/src/parser.rs](cranelift/isle/isle/src/parser.rs)
- [cranelift/isle/isle/src/printer.rs](cranelift/isle/isle/src/printer.rs)
- [cranelift/isle/isle/src/sema.rs](cranelift/isle/isle/src/sema.rs)
- [cranelift/isle/isle/src/trie_again.rs](cranelift/isle/isle/src/trie_again.rs)
- [cranelift/isle/isle/tests/run_tests.rs](cranelift/isle/isle/tests/run_tests.rs)
- [cranelift/isle/islec/Cargo.toml](cranelift/isle/islec/Cargo.toml)
- [cranelift/isle/islec/src/main.rs](cranelift/isle/islec/src/main.rs)
- [tests/disas/aarch64-extr.wat](tests/disas/aarch64-extr.wat)
- [tests/disas/i128-cmp.wat](tests/disas/i128-cmp.wat)
- [tests/disas/x64-optimize-vector-types.wat](tests/disas/x64-optimize-vector-types.wat)
- [tests/misc_testsuite/aarch64-extr.wast](tests/misc_testsuite/aarch64-extr.wast)

</details>



## Purpose and Scope

This document describes the instruction selection and lowering phase in Cranelift's compilation pipeline. During this phase, high-level Cranelift IR instructions are transformed into low-level machine instructions (**VCode**) with virtual registers. The lowering process uses pattern-matching rules written in **ISLE** (Instruction Selection Lowering Expressions) to select efficient instruction sequences for each target architecture.

For information about the Cranelift IR structure that serves as input to this phase, see [Core Architecture and IR](4.1.1). For information about what happens after lowering (register allocation and code emission), see [Register Allocation](4.1.3) and [Code Emission and Optimization](4.1.4).

## Lowering Pipeline Overview

The compilation backend pipeline starts from optimized IR and ends in binary emission. The `compile` function in `cranelift/codegen/src/machinst/compile.rs` orchestrates this flow.

```mermaid
graph TB
    CLIF["Cranelift IR<br/>(SSA form)"]
    Lower["Lower Context<br/>Lower&lt;MInst&gt;"]
    ISLE["ISLE Pattern Matching<br/>generated_code::lower()"]
    VCode["VCode<br/>(Virtual Registers)"]
    
    CLIF --> Lower
    Lower --> ISLE
    ISLE --> VCode
    
    subgraph "Per Backend"
        X64_Lower["X64Backend::compile_vcode()"]
        AArch64_Lower["AArch64Backend::compile_vcode()"]
        ISLE_Rules["ISLE Rules<br/>.isle files"]
        
        ISLE --> X64_Lower
        ISLE --> AArch64_Lower
        ISLE_Rules -.compiles to.-> ISLE
    end
    
    subgraph "Supporting Infrastructure"
        Amode["Address Mode Selection<br/>to_amode()"]
        Immediates["Immediate Handling<br/>imm12_from_value()"]
        Extends["Extension Folding<br/>extended_value_from_value()"]
        
        ISLE --> Amode
        ISLE --> Immediates
        ISLE --> Extends
    end
    
    VCode --> RegAlloc["Register Allocation<br/>regalloc2::run()"]
```

**Lowering Pipeline Flow**

The lowering process begins with Cranelift IR instructions and produces VCode (virtual-register machine code). The `Lower` context provides utilities for querying the IR and tracking lowering state, while ISLE-generated pattern matchers select optimal instruction sequences.

Sources: [cranelift/codegen/src/machinst/lower.rs:1-20](), [cranelift/codegen/src/machinst/compile.rs:15-41](), [cranelift/codegen/src/isa/x64/mod.rs:60-72]()

## The Lower Context

The `Lower<I: VCodeInst>` struct provides the primary interface for instruction lowering. It encapsulates the state needed during lowering and provides methods for querying the IR and emitting machine instructions.

```mermaid
graph LR
    Lower["Lower&lt;I&gt;"]
    
    subgraph "Key Methods"
        put_input["put_input_in_regs()<br/>Get value in register(s)"]
        get_input["get_input_as_source_or_const()<br/>Query value source"]
        emit["emit()<br/>Emit machine instruction"]
        alloc_tmp["alloc_tmp()<br/>Allocate temp register"]
        sink["sink_inst()<br/>Mark instruction as merged"]
    end
    
    subgraph "State"
        DFG["DataFlowGraph<br/>IR queries"]
        VCodeBuilder["VCodeBuilder<br/>Output accumulator"]
        Sigs["SigSet<br/>Signature set"]
    end
    
    Lower --> put_input
    Lower --> get_input
    Lower --> emit
    Lower --> alloc_tmp
    Lower --> sink
    
    Lower --> DFG
    Lower --> VCodeBuilder
    Lower --> Sigs
```

**Lower Context Structure**

The `Lower` context provides both IR query capabilities and output accumulation. Key methods include `put_input_in_regs()` for materializing values in registers and `emit()` for generating machine instructions into the `VCodeBuilder`.

**Key Data Structures:**

| Component | Type | Purpose |
|-----------|------|---------|
| `Lower<I>` | Generic context | Main lowering coordinator [cranelift/codegen/src/machinst/lower.rs:155-200]() |
| `InputSourceInst` | Enum | Represents value source: `UniqueUse`, `Use`, or `None` [cranelift/codegen/src/machinst/lower.rs:90-104]() |
| `NonRegInput` | Struct | Describes a value available as a constant or instruction [cranelift/codegen/src/machinst/lower.rs:70-83]() |
| `InstOutput` | Type | Vector of `ValueRegs`, representing instruction outputs [cranelift/codegen/src/machinst/lower.rs:33-33]() |

Sources: [cranelift/codegen/src/machinst/lower.rs:155-200](), [cranelift/codegen/src/machinst/lower.rs:70-116]()

## ISLE: Instruction Selection Language

ISLE is a domain-specific language for expressing instruction selection rules. Rules are written declaratively and compiled into Rust code that performs pattern matching on the IR.

```mermaid
graph TB
    subgraph "ISLE Source Files"
        InstIsle["inst.isle<br/>MInst type definitions"]
        LowerIsle["lower.isle<br/>Lowering rules"]
        ArithmeticIsle["arithmetic.isle<br/>Arithmetic rewrites"]
        BitopsIsle["bitops.isle<br/>Bitwise operation rewrites"]
        CpropIsle["cprop.isle<br/>Constant propagation"]
        ExtendsIsle["extends.isle<br/>Extension rewrites"]
        SelectsIsle["selects.isle<br/>Select rewrites"]
        ShiftsIsle["shifts.isle<br/>Shift rewrites"]
    end
    
    subgraph "ISLE Compiler (islec)"
        Parser["Parser (parser.rs)"]
        Sema["Semantic Analysis (sema.rs)"]
        Codegen["Rust Codegen (codegen.rs)"]
        Parser --> Sema
        Sema --> Codegen
    end
    
    subgraph "Generated Code"
        GeneratedCode["generated_code.rs<br/>Pattern matchers"]
        Constructors["constructor_lower()"]
        Extractors["Extractor functions"]
        
        GeneratedCode --> Constructors
        GeneratedCode --> Extractors
    end
    
    InstIsle --> Parser
    LowerIsle --> Parser
    ArithmeticIsle --> Parser
    BitopsIsle --> Parser
    CpropIsle --> Parser
    ExtendsIsle --> Parser
    SelectsIsle --> Parser
    ShiftsIsle --> Parser
    
    Codegen --> GeneratedCode
    
    subgraph "Runtime Integration"
        IsleContext["IsleContext trait"]
        BackendMethods["Backend-specific helpers"]
        
        Constructors --> IsleContext
        IsleContext --> BackendMethods
    end
```

**ISLE Architecture**

ISLE rules are compiled into Rust code that implements pattern matching. The ISLE compiler (`islec`) performs semantic analysis via `TypeEnv` and `TermEnv` before generating Rust source code. The `islec` tool is defined in [cranelift/isle/islec/src/main.rs]().

**Key ISLE Components:**

| Component | Role | File |
|-----------|------|------|
| `TypeEnv` | Manages ISLE types (Builtin, Enum, Primitive) | [cranelift/isle/isle/src/sema.rs:60-82]() |
| `TermEnv` | Manages ISLE terms and rewrite rules | [cranelift/isle/isle/src/sema.rs:44-50]() |
| `Codegen` | Generates Rust `match` arms and control flow | [cranelift/isle/isle/src/codegen.rs:68-73]() |
| `RuleSet` | A collection of rules for a specific term | [cranelift/isle/isle/src/trie_again.rs:9-9]() |
| `ast` | Abstract Syntax Tree for ISLE | [cranelift/isle/isle/src/ast.rs]() |
| `parser` | Parses ISLE source into AST | [cranelift/isle/isle/src/parser.rs]() |
| `lexer` | Lexical analysis for ISLE | [cranelift/isle/isle/src/lexer.rs]() |

Sources: [cranelift/isle/isle/src/sema.rs:1-15](), [cranelift/isle/isle/src/codegen.rs:1-12](), [cranelift/isle/docs/language-reference.md:14-51](), [cranelift/isle/islec/src/main.rs]()

## Pattern Matching and Rule Priority

ISLE uses a priority-based system where multiple rules can match the same pattern. Rules are assigned numeric priorities (defaulting to 0), and the highest-priority matching rule is selected.

```mermaid
graph TD
    Input["IR Instruction<br/>(iadd x y)"]
    
    subgraph "Rule Selection"
        R1["Rule Priority 0<br/>Base case"]
        R2["Rule Priority 5<br/>Sinkable load right"]
        R3["Rule Priority 10<br/>Immediate folding"]
    end
    
    Input --> Check1{Match R3?}
    Check1 -->|Yes| R3
    Check1 -->|No| Check2{Match R2?}
    Check2 -->|Yes| R2
    Check2 -->|No| Check3{Match R1?}
    Check3 -->|Yes| R1
    Check3 -->|No| Error["No match<br/>Compilation error"]
    
    R3 --> Selected["Selected Rule<br/>Generate Instructions"]
    R2 --> Selected
    R1 --> Selected
```

**Rule Priority Example**

Higher-priority rules are tried first. This allows specialized patterns (like folding an immediate into an `add` instruction) to be selected before more general fallback rules. The ISLE compiler organizes these into a decision tree for efficiency. Examples of such rules can be found in `cranelift/codegen/src/opts/arithmetic.isle` [cranelift/codegen/src/opts/arithmetic.isle:8-11](), `cranelift/codegen/src/opts/bitops.isle` [cranelift/codegen/src/opts/bitops.isle:4-7](), `cranelift/codegen/src/opts/cprop.isle` [cranelift/codegen/src/opts/cprop.isle:4-7](), `cranelift/codegen/src/opts/extends.isle` [cranelift/codegen/src/opts/extends.isle:4-7](), `cranelift/codegen/src/opts/selects.isle` [cranelift/codegen/src/opts/selects.isle:4-7](), and `cranelift/codegen/src/opts/shifts.isle` [cranelift/codegen/src/opts/shifts.isle:4-7]().

Sources: [cranelift/isle/docs/language-reference.md:131-152](), [cranelift/isle/isle/src/trie_again.rs:9-15](), [cranelift/codegen/src/opts/arithmetic.isle:8-11](), [cranelift/codegen/src/opts/bitops.isle:4-7](), [cranelift/codegen/src/opts/cprop.isle:4-7](), [cranelift/codegen/src/opts/extends.isle:4-7](), [cranelift/codegen/src/opts/selects.isle:4-7](), [cranelift/codegen/src/opts/shifts.isle:4-7]()

## VCode: Virtual-Register Machine Code

After lowering, instructions are stored in the `VCode` container. `VCode` is a CFG of basic blocks containing machine instructions (`MachInst`) that still use virtual registers.

```mermaid
graph LR
    VCode["VCode&lt;I&gt;"]
    
    subgraph "Storage"
        insts["insts: Vec&lt;I&gt;"]
        operands["operands: Vec&lt;Operand&gt;"]
        blocks["block_ranges: Ranges"]
    end
    
    subgraph "Metadata"
        srclocs["srclocs: Vec&lt;RelSourceLoc&gt;"]
        stack_maps["user_stack_maps: FxHashMap"]
        debug_tags["debug_tags: FxHashMap"]
    end
    
    VCode --> insts
    VCode --> operands
    VCode --> blocks
    VCode --> srclocs
    VCode --> stack_maps
    VCode --> debug_tags
```

**VCode Structure**

`VCode` maintains a flattened list of instructions and operands. It separates the logical CFG structure (blocks and successors) from the physical instruction storage to facilitate register allocation and binary emission.

**Key VCode Attributes:**
- **Immutable**: Once produced by lowering, the `VCode` itself is not modified by register allocation.
- **Operand Flattening**: Operands are stored in a single flattened array (`operands`) for efficient access by `regalloc2`.
- **Branch Handling**: Blocks must be terminated by unconditional branches, conditional branches (two targets), or returns.

Sources: [cranelift/codegen/src/machinst/vcode.rs:1-18](), [cranelift/codegen/src/machinst/vcode.rs:91-175]()

## Backend Lowering Integration

Each architecture backend implements the `LowerBackend` trait. This trait defines how to lower individual instructions and branches.

```mermaid
graph TB
    subgraph "Generic Infrastructure"
        LowerBackend["LowerBackend trait"]
        Lower["Lower&lt;MInst&gt;"]
    end
    
    subgraph "X64 Backend"
        X64Backend["X64Backend"]
        X64_lower["X64Backend::lower()"]
        
        X64Backend -.implements.-> LowerBackend
        X64_lower --> X64_isle["ISLE Generated Code"]
    end
    
    subgraph "AArch64 Backend"
        AArch64Backend["AArch64Backend"]
        AArch64_lower["AArch64Backend::lower()"]
        
        AArch64Backend -.implements.-> LowerBackend
        AArch64_lower --> AArch64_isle["ISLE Generated Code"]
    end

    subgraph "S390x Backend"
        S390xBackend["S390xBackend"]
        S390x_lower["S390xBackend::lower()"]
        
        S390xBackend -.implements.-> LowerBackend
        S390x_lower --> S390x_isle["ISLE Generated Code"]
    end

    subgraph "RISCV64 Backend"
        RISCV64Backend["RISCV64Backend"]
        RISCV64_lower["RISCV64Backend::lower()"]
        
        RISCV64Backend -.implements.-> LowerBackend
        RISCV64_lower --> RISCV64_isle["ISLE Generated Code"]
    end
    
    LowerBackend --> Lower
    Lower --> X64_lower
    Lower --> AArch64_lower
    Lower --> S390x_lower
    Lower --> RISCV64_lower
```

**Backend Integration**

The `LowerBackend::lower` method is the primary entry point. It takes a `Lower` context and an IR `Inst`, returning an `Option<InstOutput>`.

**Key Trait Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `lower()` | Lower a single CLIF instruction | `Option<InstOutput>` [cranelift/codegen/src/machinst/lower.rs:132-132]() |
| `lower_branch()` | Lower a block-terminating branch group | `Option<()>` [cranelift/codegen/src/machinst/lower.rs:138-143]() |
| `maybe_pinned_reg()` | Provide fixed register for pinned values | `Option<Reg>` [cranelift/codegen/src/machinst/lower.rs:148-150]() |

Sources: [cranelift/codegen/src/machinst/lower.rs:119-151](), [cranelift/codegen/src/isa/x64/mod.rs:75-100](), [cranelift/codegen/src/isa/aarch64/mod.rs:67-92](), [cranelift/codegen/src/isa/s390x/mod.rs](), [cranelift/codegen/src/isa/riscv64/mod.rs]()

## Branch Optimization and MachBuffer

During the final binary emission, Cranelift uses a `MachBuffer` to handle branch targets, fixups, and peephole optimizations.

```mermaid
graph TD
    VCode_Emit["VCode::emit()"]
    MachBuffer["MachBuffer&lt;Final&gt;"]
    
    subgraph "Peephole Optimizations"
        Branch_Threading["Branch Threading"]
        Cond_Inversion["Condition Inversion"]
        Nop_Removal["Redundant Jump Removal"]
    end
    
    subgraph "Fixups"
        Islands["Constant Islands"]
        Veneers["Branch Veneers"]
    end
    
    VCode_Emit --> MachBuffer
    MachBuffer --> Branch_Threading
    MachBuffer --> Cond_Inversion
    MachBuffer --> Nop_Removal
    
    MachBuffer --> Islands
    MachBuffer --> Veneers
```

**MachBuffer Workflow**

The `MachBuffer` solves three main problems:
1. **Forward Branches**: Targets are not known until code is emitted.
2. **Range Limits**: Many architectures have limited branch ranges (e.g., AArch64 +/- 1MB for conditional branches).
3. **Suboptimal Patterns**: Regalloc can introduce empty blocks or redundant jumps.

The buffer tracks "latest branches" and can truncate/rewrite them if a better pattern is found (e.g., inverting a conditional branch to fall through to the next block).

Sources: [cranelift/codegen/src/machinst/buffer.rs:5-21](), [cranelift/codegen/src/machinst/buffer.rs:23-53](), [cranelift/codegen/src/machinst/buffer.rs:63-107]()

---

