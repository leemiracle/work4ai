<!-- source: DeepWiki mcp.deepwiki.com · repo ATRAPSLLC/dotscope · page 3 Static Analysis and SSA · fetched 2026-11-16 -->

# Static Analysis and SSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/analysis/mod.rs](dotscope/src/analysis/mod.rs)
- [dotscope/src/analysis/ssa/builder.rs](dotscope/src/analysis/ssa/builder.rs)
- [dotscope/src/analysis/ssa/converter.rs](dotscope/src/analysis/ssa/converter.rs)
- [dotscope/src/analysis/ssa/decompose.rs](dotscope/src/analysis/ssa/decompose.rs)
- [dotscope/src/analysis/ssa/mod.rs](dotscope/src/analysis/ssa/mod.rs)
- [dotscope/src/compiler/codegen/mod.rs](dotscope/src/compiler/codegen/mod.rs)
- [dotscope/src/compiler/passes/constants/tests.rs](dotscope/src/compiler/passes/constants/tests.rs)
- [dotscope/tests/ssa.rs](dotscope/tests/ssa.rs)

</details>



## Purpose and Scope

This section covers the program analysis infrastructure within `dotscope`, which bridges raw Common Intermediate Language (CIL) bytecode and high-level optimizations or deobfuscation passes. The analysis subsystem parses method bodies into control flow graphs (CFGs), lifts stack-based CIL instructions into Static Single Assignment (SSA) form using algorithms adapted from Cytron et al., performs symbolic evaluation, and handles native x86 assembly for mixed-mode or virtualized binaries.

As a parent page, this document provides a high-level architectural overview of the analysis pipeline. For detailed breakdowns of specific modules, refer to the child pages linked throughout this section.

Sources: `dotscope/src/analysis/mod.rs:1-121`, `dotscope/src/analysis/ssa/mod.rs:1-76`

---

## Static Analysis Pipeline Architecture

The static analysis pipeline transforms unstructured bytecode streams into queryable, optimized intermediate representations. The following diagram illustrates how natural language analysis concepts map to concrete Rust code entities within the workspace.

### Diagram: Analysis Pipeline Entity Map
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Method Bytecode"] --> B["Control Flow Graph"]
        B --> C["SSA Intermediate Form"]
        C --> D["Symbolic Evaluation"]
        C --> E["Native x86 Stubs"]
    end

    subgraph "CodeEntitySpace"
        A_CODE["MethodBodyBuilder / decode_blocks"] --> B_CODE["ControlFlowGraph"]
        B_CODE --> C_CODE["SsaConverter"]
        C_CODE --> D_CODE["SymbolicEvaluator"]
        E --> E_CODE["X86ToSsaTranslator"]
    end

    A --> A_CODE
    B --> B_CODE
    C --> C_CODE
    D --> D_CODE
    E --> E_CODE
```
Sources: `dotscope/src/analysis/mod.rs:50-70`, `dotscope/src/analysis/ssa/converter.rs:17-35`, `dotscope/src/analysis/ssa/mod.rs:126-132`

---

## 3.1 CIL to SSA Conversion

CIL is an evaluation-stack-based instruction set, whereas SSA representations require explicit variable definitions where each variable is assigned exactly once. The CIL-to-SSA conversion engine bridges this gap by executing a three-phase transformation: stack simulation to materialize implicit stack slots as explicit variables, dominance frontier computation to place `PhiNode` instructions at control flow merge points, and variable renaming via dominator tree traversal.

The conversion logic is driven by `SsaConverter` alongside instruction decomposers (`decompose_instruction`) that map raw CIL opcodes into explicit `SsaOp` variants (such as arithmetic, memory access, and branching operations). Special consideration is given to address-taken variables (`ldloca`, `ldarga`) and exception-aware flow control regions.

For detailed information on stack simulation, phi placement algorithms, and instruction decomposition, see [CIL to SSA Conversion](#3.1).

Sources: `dotscope/src/analysis/ssa/converter.rs:1-54`, `dotscope/src/analysis/ssa/decompose.rs:1-40`, `dotscope/src/analysis/ssa/mod.rs:1-35`

---

## 3.2 Control Flow Graph and Semantics

Before lifting bytecode to SSA, methods are decoded into basic blocks to construct the `ControlFlowGraph`. This structure tracks basic block boundaries, edge kinds (`CfgEdgeKind`), dominance trees via `analyssa`, and loop hierarchies (`LoopAnalyzer`, `LoopForest`, `LoopInfo`). 

Block roles are classified to assist downstream deobfuscation passes in identifying dispatcher loops, switch-based control flow flattening patterns, and opaque predicates.

For detailed information on basic block construction, dominator calculations, and loop semantics recovery, see [Control Flow Graph and Semantics](#3.2).

Sources: `dotscope/src/analysis/mod.rs:9-14`, `dotscope/src/analysis/cfg.rs:1-50`

---

## 3.3 Symbolic Evaluation and Value Analysis

Building upon the SSA representation, `dotscope` provides symbolic execution and abstract interpretation engines. The `SymbolicEvaluator` computes symbolic expressions over SSA variables, while `ConstEvaluator` and Sparse Conditional Constant Propagation (`ConstantPropagation`) resolve constant values across branches and loops.

Where complex constraints arise—such as in obfuscated constant decryptions—optional integration with the Z3 theorem prover (`Z3Solver`) is available under the `z3` feature flag. Types and method signatures are resolved using the `CilTarget` abstraction and `TypeProvider` trait implementations.

For detailed information on the symbolic solver, value lattices, and type providers, see [Symbolic Evaluation and Value Analysis](#3.3).

Sources: `dotscope/src/analysis/mod.rs:89-121`, `dotscope/src/analysis/ssa/mod.rs:129-138`

---

## 3.4 Native x86 Analysis

Certain advanced .NET protectors (such as native method virtualizers or mixed-mode obfuscators) embed native x86 machine code inside PE sections or call native stubs via P/Invoke and internal unmanaged wrappers. When the `x86` feature flag is enabled, `dotscope` decodes native functions using `iced-x86`.

The native subsystem reconstructs control flow for x86 blocks (`X86BasicBlock`), detects prologues and epilogues, and translates native instructions into SSA form via `X86ToSsaTranslator` to analyze anti-tamper logic and string decryption stubs uniformly alongside CIL.

For detailed information on the x86 decoder, native CFG construction, and native SSA lifting, see [Native x86 Analysis](#3.4).

Sources: `dotscope/src/analysis/mod.rs:37-48`, `dotscope/src/analysis/mod.rs:126-132`

---

### Diagram: SSA Intermediate Representation Structure
```mermaid
graph TD
    subgraph "SsaFunction Containers"
        F["SsaFunction"] --> B["SsaBlock"]
        B --> P["PhiNode"]
        B --> I["SsaInstruction"]
        I --> O["SsaOp"]
        F --> V["SsaVariable"]
    end
```
Sources: `dotscope/src/analysis/ssa/mod.rs:96-126`, `dotscope/src/analysis/ssa/mod.rs:139-144`

---

