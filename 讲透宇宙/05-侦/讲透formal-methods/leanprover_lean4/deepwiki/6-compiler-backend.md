<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · page 6 Compiler Backend · fetched 2026-11-19 -->

# Compiler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Compiler/ImplementedByAttr.lean](src/Lean/Compiler/ImplementedByAttr.lean)
- [src/Lean/Compiler/LCNF.lean](src/Lean/Compiler/LCNF.lean)
- [src/Lean/Compiler/LCNF/Check.lean](src/Lean/Compiler/LCNF/Check.lean)
- [src/Lean/Compiler/LCNF/Main.lean](src/Lean/Compiler/LCNF/Main.lean)
- [src/Lean/Compiler/LCNF/OtherDecl.lean](src/Lean/Compiler/LCNF/OtherDecl.lean)
- [src/Lean/Compiler/LCNF/PassManager.lean](src/Lean/Compiler/LCNF/PassManager.lean)
- [src/Lean/Compiler/LCNF/SplitSCC.lean](src/Lean/Compiler/LCNF/SplitSCC.lean)
- [src/Lean/Compiler/LCNF/ToDecl.lean](src/Lean/Compiler/LCNF/ToDecl.lean)
- [src/Lean/Compiler/LCNF/ToImpureType.lean](src/Lean/Compiler/LCNF/ToImpureType.lean)
- [src/Lean/Compiler/LCNF/Toposort.lean](src/Lean/Compiler/LCNF/Toposort.lean)
- [src/Lean/Compiler/LCNF/Visibility.lean](src/Lean/Compiler/LCNF/Visibility.lean)
- [src/Lean/Compiler/Old.lean](src/Lean/Compiler/Old.lean)
- [src/Lean/Compiler/Options.lean](src/Lean/Compiler/Options.lean)
- [src/Lean/Elab/BuiltinEvalCommand.lean](src/Lean/Elab/BuiltinEvalCommand.lean)
- [src/Lean/Elab/ComputedFields.lean](src/Lean/Elab/ComputedFields.lean)
- [src/Lean/LoadDynlib.lean](src/Lean/LoadDynlib.lean)
- [src/library/dynlib.cpp](src/library/dynlib.cpp)
- [tests/elab/compiler_disable_borrow_annotations.lean](tests/elab/compiler_disable_borrow_annotations.lean)
- [tests/elab/lcnf_export_borrow_error.lean](tests/elab/lcnf_export_borrow_error.lean)
- [tests/pkg/user_plugin/run_test.sh](tests/pkg/user_plugin/run_test.sh)

</details>



## Purpose and Scope

The Compiler Backend transforms elaborated Lean expressions into native machine code. It converts type-checked `Expr` terms into **LCNF** (Lean Compiler Normal Form), applies a series of optimization passes, and generates C code (or LLVM IR) for the runtime. This page documents the intermediate representation, optimization pipeline, and code generation.

For information about the frontend (parsing, elaboration, type checking), see [Core Language System](#2). For build system and tooling, see [Build System and Tooling](#7).

---

## Compilation Pipeline Overview

```mermaid
graph LR
    Expr["Elaborated Expr<br/>(from elaborator)"]
    ToLCNF["ToLCNF.toLCNF<br/>Expr → Code"]
    ToDecl["toDecl<br/>Code → Decl"]
    BasePhase["Base Phase<br/>simp, cse, specialize<br/>findJoinPoints"]
    SaveBase["saveBase"]
    ToMono["toMono<br/>Polymorphism → Monomorphic"]
    MonoPhase["Mono Phase<br/>simp, lambdaLifting<br/>elimDeadBranches"]
    SaveMono["saveMono"]
    ToIR["IR.toIR<br/>Decl → IR.Decl"]
    Compile["IR.compile<br/>IR.Decl → C"]
    
    Expr --> ToLCNF
    ToLCNF --> ToDecl
    ToDecl --> BasePhase
    BasePhase --> SaveBase
    SaveBase --> ToMono
    ToMono --> MonoPhase
    MonoPhase --> SaveMono
    SaveMono --> ToIR
    ToIR --> Compile
```

**Sources:** [src/Lean/Compiler/LCNF/Main.lean:122-171](), [src/Lean/Compiler/LCNF/ToDecl.lean:125-168](), [src/Lean/Compiler/LCNF/Passes.lean:74-128]()

The compilation pipeline has three major stages:

1. **Conversion to LCNF**: The `toDecl` function ([src/Lean/Compiler/LCNF/ToDecl.lean:125-168]()) converts environment declarations into LCNF `Decl`. It handles eta-expansion, `macro_inline` attributes ([src/Lean/Compiler/LCNF/ToDecl.lean:22-27]()), and matcher inlining ([src/Lean/Compiler/LCNF/ToDecl.lean:44-80]()).
2. **Optimization Passes**: Managed by `PassManager.run` ([src/Lean/Compiler/LCNF/Main.lean:122-171]()), which executes phases defined in the `PassManager` structure ([src/Lean/Compiler/LCNF/PassManager.lean:103-115]()):
   - **Base phase**: `Phase.base` ([src/Lean/Compiler/LCNF/PassManager.lean:18]()) preserves types and polymorphism.
   - **Mono phase**: `Phase.mono` ([src/Lean/Compiler/LCNF/PassManager.lean:19]()) eliminates polymorphism.
   - **Impure phase**: `Phase.impure` ([src/Lean/Compiler/LCNF/PassManager.lean:20]()) handles low-level IR details.
3. **Code Generation**: Final LCNF is lowered to the `IR` (Intermediate Representation) module and then to C code.

---

## LCNF Intermediate Representation

### Core Data Types

LCNF is an A-normal form IR where all non-trivial computations are bound to variables.

| Type | Description | Location |
|------|-------------|----------|
| `Decl` | Top-level declaration containing parameters, type, and value | [src/Lean/Compiler/LCNF/ToDecl.lean:125-168]() |
| `Code` | Sequential instructions (let, fun, jp, cases, return, jmp) | [src/Lean/Compiler/LCNF/Visibility.lean:19-27]() |
| `Phase` | Enum representing `.base`, `.mono`, or `.impure` | [src/Lean/Compiler/LCNF/PassManager.lean:17-20]() |

For details, see [LCNF Intermediate Representation](#6.1).

### Visibility and Phase Distinction

The compiler enforces strict phase distinction and visibility rules. For instance, `meta` declarations must only refer to other `meta` declarations unless relaxed checks are enabled ([src/Lean/Compiler/LCNF/Visibility.lean:62-112]()). The compiler also infers whether a declaration should be public/exported based on its size and attributes ([src/Lean/Compiler/LCNF/Visibility.lean:34-43]()).

**Sources:** [src/Lean/Compiler/LCNF/Visibility.lean:48-60](), [src/Lean/Compiler/Options.lean:26-37]()

---

## Pass Manager and Optimization Passes

The `PassManager` coordinates the execution of various transformations.

```mermaid
graph TB
    PM["PassManager.run"]
    Split["splitScc<br/>(Split Strongly Connected Components)"]
    Check["checkpoint<br/>(Trace & Validation)"]
    Pass["Pass.run<br/>(Transformation)"]
    
    PM --> Split
    Split --> Pass
    Pass --> Check
    Check --> PM
```

**Sources:** [src/Lean/Compiler/LCNF/Main.lean:122-171](), [src/Lean/Compiler/LCNF/SplitSCC.lean:34-43]()

### Key Optimization Categories

1. **Simplification (simp)**: Fixed-point iteration of beta reduction, inlining, and projection reduction.
2. **Specialization**: Creating specialized versions of functions for specific type class instances or higher-order arguments.
3. **Join Point Detection**: Converting local functions to join points (`jp`) for efficient tail-call optimization.
4. **SCC Splitting**: Breaking down mutual recursion groups into smaller components to improve optimization locality ([src/Lean/Compiler/LCNF/SplitSCC.lean:34-43]()).

For details, see [Optimization Passes](#6.2).

---

## Code Generation and Monomorphization

### Monomorphization (toMono)

During the transition from `Phase.base` to `Phase.mono`, the compiler performs monomorphization. This involves:
- Erasing type parameters and universe levels.
- Specializing polymorphic calls.
- Mapping high-level types like `Decidable` to low-level representations like `Bool`.

### Lowering to C

The final stage lowers LCNF to the `IR` module. This process includes:
- **Lambda Lifting**: Moving nested functions to the top level.
- **Boxing/Unboxing**: Handling the representation of primitive types vs. heap-allocated objects.
- **C Code Generation**: Emitting C code that links against the Lean runtime.

For details, see [Code Generation](#6.3).

---

## Compiler Options and Debugging

The compiler provides several options for debugging and controlling the backend behavior:

| Option | Description | File |
|--------|-------------|------|
| `compiler.check` | Type check LCNF after each pass | [src/Lean/Compiler/Options.lean:15-18]() |
| `compiler.checkMeta` | Verify `meta` phase distinction | [src/Lean/Compiler/Options.lean:26-31]() |
| `compiler.postponeCompile` | Toggle separate compilation for `leanir` | [src/Lean/Compiler/Options.lean:44-47]() |
| `trace.Compiler.step` | View LCNF after each compiler pass | [src/Lean/Compiler/LCNF/Main.lean:52-55]() |

**Sources:** [src/Lean/Compiler/Options.lean:15-52](), [src/Lean/Compiler/LCNF/Main.lean:56-68]()

---

## Special Features

### Computed Fields
Lean supports "computed fields" for inductive types, which are recursive functions whose values are stored in constructors for constant-time access ([src/Lean/Elab/ComputedFields.lean:19-32]()). The compiler implements this using `implemented_by` to replace the function calls with direct field access ([src/Lean/Elab/ComputedFields.lean:152-171]()).

### ImplementedBy Attribute
The `@[implemented_by]` attribute allows replacing a Lean function's implementation with another (usually unsafe or optimized) function ([src/Lean/Compiler/ImplementedByAttr.lean:16-44]()). The compiler backend uses this to substitute calls during the LCNF transformation ([src/Lean/Compiler/LCNF/Main.lean:141-155]()).

**Sources:** [src/Lean/Elab/ComputedFields.lean:19-61](), [src/Lean/Compiler/ImplementedByAttr.lean:46-68]()

---

