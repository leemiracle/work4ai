<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · page 4 Proof Automation and Tactics · fetched 2026-11-19 -->

# Proof Automation and Tactics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Meta/Tactic/Simp/Main.lean](src/Lean/Meta/Tactic/Simp/Main.lean)
- [src/Lean/Meta/Tactic/Simp/Rewrite.lean](src/Lean/Meta/Tactic/Simp/Rewrite.lean)
- [src/Lean/Meta/Tactic/Simp/SimpAll.lean](src/Lean/Meta/Tactic/Simp/SimpAll.lean)
- [src/Lean/Meta/Tactic/Simp/SimpTheorems.lean](src/Lean/Meta/Tactic/Simp/SimpTheorems.lean)
- [src/Lean/Meta/Tactic/Simp/Simproc.lean](src/Lean/Meta/Tactic/Simp/Simproc.lean)
- [src/Lean/Meta/Tactic/Simp/Types.lean](src/Lean/Meta/Tactic/Simp/Types.lean)
- [src/Lean/Meta/Tactic/Split.lean](src/Lean/Meta/Tactic/Split.lean)
- [src/Lean/Meta/Tactic/SplitIf.lean](src/Lean/Meta/Tactic/SplitIf.lean)
- [src/Lean/Meta/Tactic/Unfold.lean](src/Lean/Meta/Tactic/Unfold.lean)
- [src/Lean/Meta/Transform.lean](src/Lean/Meta/Transform.lean)
- [src/Lean/Meta/UnificationHint.lean](src/Lean/Meta/UnificationHint.lean)
- [src/Lean/Meta/WHNF.lean](src/Lean/Meta/WHNF.lean)
- [src/Lean/MetavarContext.lean](src/Lean/MetavarContext.lean)
- [src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean](src/Lean/PrettyPrinter/Delaborator/TopDownAnalyze.lean)
- [src/Lean/ScopedEnvExtension.lean](src/Lean/ScopedEnvExtension.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This page provides an overview of Lean 4's proof automation and tactic system. It describes the infrastructure that supports interactive theorem proving, including the tactic monad stack, core proof manipulation tactics, and automated proof procedures. This page focuses on the architectural organization and key abstractions; for detailed information about specific subsystems, see:

- **Tactic Infrastructure**: [Tactic Infrastructure](#4.1) for `TacticM` monad, goal management, and core tactics.
- **Simplification**: [Simplification System](#4.2) for the `simp` tactic and rewriting.
- **Grind Prover**: [Grind Automated Prover](#4.3) for E-matching and SMT-style reasoning.
- **Specialized Solvers**: [Arithmetic and Bit-Vector Solvers](#4.4) for `omega`, `lia`, and `bv_decide`.

The tactic system sits above the metaprogramming layer (see [Metaprogramming Infrastructure](#3)) and below the user-facing elaboration layer (see [Elaboration Pipeline](#2.3)).

---

## System Architecture

The tactic system is organized into three layers: **infrastructure** (monad and goal management), **core tactics** (basic proof steps), and **automation** (powerful proof search procedures).

### Tactic Monad Hierarchy

```mermaid
graph TB
    MetaM["MetaM<br/>(Lean.Meta.MetaM)"]
    TermElabM["TermElabM<br/>(Lean.Elab.Term.TermElabM)"]
    TacticM["TacticM<br/>(Lean.Elab.Tactic.TacticM)"]
    SimpM["SimpM<br/>(Lean.Meta.Simp.SimpM)"]
    GrindM["GrindM<br/>(Lean.Meta.Grind.GrindM)"]
    
    MetaM --> TermElabM
    TermElabM --> TacticM
    MetaM --> SimpM
    MetaM --> GrindM
    
    TacticM -.runs in.-> TermElabM
    SimpM -.uses.-> MetaM
    GrindM -.uses.-> MetaM
```

**Tactic Monad Hierarchy**

Sources: [src/Lean/Meta/Basic.lean:28-29](), [src/Lean/Elab/Term.lean:64-64](), [src/Lean/Meta/Tactic/Simp/Main.lean:46-46](), [src/Lean/Meta/Basic.lean:106-176]()

The tactic system extends the monad hierarchy with specialized state for proof construction. `MetaM` provides the fundamental goodies: weak head normal form (WHNF), definitional equality checking (isDefEq), type inference, and type class resolution [src/Lean/Meta/Basic.lean:21-29]().

| Monad | Purpose | Key State |
|-------|---------|-----------|
| `TacticM` | Basic tactic execution | Goal stack (`MVarId` list), tactic metadata |
| `SimpM` | Simplification | `Simp.State` (used theorems, cache), `Simp.Context` (config, simp theorems) |
| `GrindM` | Automated proving | `Goal` (E-graph nodes, congruence table, solver state) |

---

## Core Tactic Infrastructure

### Goal Representation

Goals in the tactic system are represented as metavariables (`MVarId`) with associated local contexts. Tactics operate by assigning these metavariables with proof terms.

```mermaid
graph LR
    MVarId["MVarId<br/>(Lean.MVarId)"]
    LocalContext["LocalContext<br/>(Lean.LocalContext)"]
    Type["Target Type<br/>(Lean.Expr)"]
    
    MVarId --> LocalContext
    MVarId --> Type
    
    LocalContext --> Hyp1["h₁ : P"]
    LocalContext --> Hyp2["h₂ : Q"]
    LocalContext --> Hyp3["x : Nat"]
    
    Type --> Goal["⊢ R"]
```

**Goal Structure in TacticM**

Sources: [src/Lean/Environment.lean:15-15](), [src/Lean/Meta/Basic.lean:97-105]()

### Tactic Operations

Core tactic operations manipulate the goal stack and local context. For example, `intro` introduces hypotheses from the goal's target type [src/Init/Tactics.lean:50-50](), while `subst` performs substitution based on local equalities [src/Init/Tactics.lean:171-171]().

| Operation | Syntax/Function | Purpose |
|-----------|----------------|---------|
| `intro` | `intro x` | Introduce hypothesis [src/Init/Tactics.lean:50-50]() |
| `intros` | `intros` | Repeatedly introduce hypotheses [src/Init/Tactics.lean:109-109]() |
| `revert` | `revert x` | Inverse of intro [src/Init/Tactics.lean:121-121]() |
| `clear` | `clear x` | Remove hypothesis [src/Init/Tactics.lean:127-127]() |
| `subst` | `subst x` | Substitute hypothesis [src/Init/Tactics.lean:171-171]() |
| `assumption` | `assumption` | Solve via hypothesis [src/Init/Tactics.lean:183-183]() |

---

## Automation Systems Overview

### 1. Simplification Engine (`simp`)

The `simp` tactic performs equational rewriting. It uses `SimpTheorems` stored in discrimination trees for efficient matching [src/Lean/Meta/Tactic/Simp/Rewrite.lean:115-154]().

- **SimpM**: A monad specialized for simplification tasks [src/Lean/Meta/Tactic/Simp/Main.lean:46-46]().
- **Rewriting**: The core loop tries to apply theorems until no further progress is made [src/Lean/Meta/Tactic/Simp/Rewrite.lean:115-160]().
- **Simprocs**: Custom procedures that can be triggered by specific patterns [src/Lean/Meta/Tactic/Simp/Main.lean:130-133]().

Sources: [src/Lean/Meta/Tactic/Simp/Main.lean:18-55](), [src/Lean/Meta/Tactic/Simp/Rewrite.lean:115-154]()

### 2. Grind Automated Prover

The `grind` system provides SMT-style automated reasoning. It manages an E-graph to track equalities and uses E-matching to instantiate theorems.

- **GrindM**: The monad managing the prover state.
- **E-graph**: Tracks congruence closure and equivalence classes.
- **Smart Unfolding**: Uses auxiliary definitions (suffix `_sunfold`) to handle structural recursion efficiently during reduction [src/Lean/Meta/WHNF.lean:48-59]().

Sources: [src/Lean/Meta/WHNF.lean:48-74]()

### 3. Specialized Decision Procedures

Lean includes tactics for specific domains like linear arithmetic and bit-vectors.

- **Arithmetic**: The `omega` and `lia` solvers handle linear integer arithmetic [src/Lean/Meta/ExprDefEq.lean:157-157]().
- **Bit-Vectors**: The `bv_decide` tactic uses bit-blasting to transform bit-vector goals into SAT problems.

---

## Integration with Elaboration

Tactics are integrated into the elaboration pipeline. When the elaborator encounters a `by` block, it invokes the tactic engine to produce a proof term (`Expr`) that fills the metavariable associated with the goal.

```mermaid
graph TB
    UserTactic["User Proof<br/>(by intro x; ...)"]
    TacticSyntax["Syntax<br/>(Lean.Parser.Tactic)"]
    TacticElab["Tactic Elaboration<br/>(Lean.Elab.Tactic.evalTactic)"]
    MetaOps["Meta Operations<br/>(Lean.Meta.isDefEq)"]
    ProofTerm["Proof Term<br/>(Lean.Expr)"]
    
    UserTactic --> TacticSyntax
    TacticSyntax --> TacticElab
    TacticElab --> MetaOps
    MetaOps --> ProofTerm
```

**Tactic Execution in Elaboration**

Sources: [src/Init/Tactics.lean:11-18](), [src/Lean/Meta/Basic.lean:21-29](), [src/Lean/Elab/Tactic/Induction.lean:83-108]()

### Incremental Elaboration
Lean 4 supports incremental elaboration for tactics, marked by the `[incremental]` attribute [src/Lean/Elab/Term.lean:37-41](). This allows the system to reuse previous results for tactic blocks if the preceding state remains unchanged [src/Lean/Elab/Command.lean:52-61]().

Sources: [src/Lean/Elab/Term.lean:37-62](), [src/Lean/Elab/Command.lean:52-61]()

---

## Proof Construction and Reduction

Tactics build proofs by manipulating `Expr` objects. The `MetaM` monad provides the logic for reduction and equality checking:

- **WHNF (Weak Head Normal Form)**: Reducing terms to their head normal form while respecting transparency levels (reducible, instances, default) [src/Lean/Meta/Basic.lean:159-163]().
- **isDefEq**: Checking if two terms are definitionally equal, which is central to theorem application [src/Lean/Meta/ExprDefEq.lean:47-51]().
- **Structure Eta**: `isDefEq` supports eta-reduction for structures, allowing `s =?= { field1 := s.1, ... }` [src/Lean/Meta/ExprDefEq.lean:129-160]().

Sources: [src/Lean/Meta/Basic.lean:159-176](), [src/Lean/Meta/ExprDefEq.lean:16-83](), [src/Lean/Meta/WHNF.lean:178-187]()

---

## Performance and Configuration

Tactic behavior is controlled via `Options`. Key performance-related options include:
- `maxHeartbeats`: Limits the computation per command to prevent hangs [src/Lean/CoreM.lean:30-33]().
- `smartUnfolding`: Enables optimized unfolding for recursive functions [src/Lean/Meta/WHNF.lean:56-59]().
- `backward.isDefEq.respectTransparency`: Controls transparency behavior during implicit argument unification to balance performance and user intuition [src/Lean/Meta/ExprDefEq.lean:47-51]().

Sources: [src/Lean/CoreM.lean:30-33](), [src/Lean/Meta/WHNF.lean:56-59](), [src/Lean/Meta/ExprDefEq.lean:47-83]()

---

