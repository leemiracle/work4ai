<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · page 3 Metaprogramming Infrastructure · fetched 2026-11-19 -->

# Metaprogramming Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/MetaTypes.lean](src/Init/MetaTypes.lean)
- [src/Init/Simproc.lean](src/Init/Simproc.lean)
- [src/Lean/Elab/Tactic/Conv/Pattern.lean](src/Lean/Elab/Tactic/Conv/Pattern.lean)
- [src/Lean/Elab/Tactic/Simp.lean](src/Lean/Elab/Tactic/Simp.lean)
- [src/Lean/Elab/Tactic/Simproc.lean](src/Lean/Elab/Tactic/Simproc.lean)
- [src/Lean/LocalContext.lean](src/Lean/LocalContext.lean)
- [src/Lean/Meta/Basic.lean](src/Lean/Meta/Basic.lean)
- [src/Lean/Meta/DiscrTree.lean](src/Lean/Meta/DiscrTree.lean)
- [src/Lean/Meta/ExprDefEq.lean](src/Lean/Meta/ExprDefEq.lean)
- [src/Lean/Meta/GetUnfoldableConst.lean](src/Lean/Meta/GetUnfoldableConst.lean)
- [src/Lean/Meta/Instances.lean](src/Lean/Meta/Instances.lean)
- [src/Lean/Meta/SynthInstance.lean](src/Lean/Meta/SynthInstance.lean)
- [src/Lean/Meta/Tactic/Acyclic.lean](src/Lean/Meta/Tactic/Acyclic.lean)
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
- [tests/elab/isDefEqCheckAssignmentBug.lean.out.expected](tests/elab/isDefEqCheckAssignmentBug.lean.out.expected)
- [tests/elab/keyedConfig.lean](tests/elab/keyedConfig.lean)
- [tests/elab/synthPendingClassMVars.lean](tests/elab/synthPendingClassMVars.lean)
- [tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean](tests/elab_bench/whnfMatcherImplicitTransparencyCaching.lean)

</details>



The metaprogramming infrastructure provides the foundational machinery for manipulating and reasoning about Lean expressions programmatically. This layer sits between the core kernel and the elaboration system, providing essential services for type checking, unification, type class resolution, and expression reduction. The central component is the `MetaM` monad, which provides stateful access to metavariables, local contexts, and caching mechanisms.

For information about how this infrastructure is used during elaboration, see [Elaboration Pipeline](#2.3). For details about the tactics that build on this infrastructure, see [Proof Automation and Tactics](#4).

## Purpose and Scope

This infrastructure enables:
- **Type inference**: Computing the type of any well-formed expression.
- **Expression reduction**: Reducing expressions to weak head normal form (WHNF).
- **Definitional equality**: Checking whether two expressions are definitionally equal, possibly assigning metavariables.
- **Type class synthesis**: Automatically finding type class instances using tabled resolution.
- **Metavariable management**: Creating, assigning, and tracking unification variables.
- **Context management**: Maintaining local contexts of free variables and type class instances.

The infrastructure is designed to support interactive elaboration, where typing constraints are solved incrementally and type class instances are synthesized on demand.

## MetaM Monad Architecture

```mermaid
graph TB
    subgraph "Monad Hierarchy"
        IO["IO Monad<br/>Basic IO operations"]
        CoreM["CoreM Monad<br/>Environment, MessageLog, NameGen"]
        MetaM["MetaM Monad<br/>+ MetavarContext<br/>+ LocalContext<br/>+ Caches"]
        TermElabM["TermElabM<br/>+ Synthetic MVars<br/>+ Info Trees"]
        CommandElabM["CommandElabM<br/>+ Command State<br/>+ Scopes"]
        TacticM["TacticM<br/>+ Goal Management"]
    end
    
    subgraph "MetaM Components"
        Context["Context<br/>Config, LCtx, LocalInstances"]
        State["State<br/>MCtx, Cache, Postponed"]
        Config["Config<br/>Transparency, Beta/Zeta/Iota"]
    end
    
    IO --> CoreM
    CoreM --> MetaM
    MetaM --> TermElabM
    MetaM --> CommandElabM
    TermElabM --> TacticM
    
    MetaM -.uses.-> Context
    MetaM -.uses.-> State
    Context -.contains.-> Config
```

**MetaM Monad Design**

Sources: [src/Lean/Meta/Basic.lean:21-29](), [src/Lean/Meta/Basic.lean:560-611]()

The `MetaM` monad is the primary environment for metaprogramming. It is built on top of `CoreM` and adds state for metavariables and local contexts.
- **Context**: Read-only configuration including `TransparencyMode`, `LocalContext`, and `LocalInstances` [src/Lean/Meta/Basic.lean:460-517]().
- **State**: Mutable state containing the `MetavarContext`, caches for `whnf` and `inferType`, and postponed constraints [src/Lean/Meta/Basic.lean:434-442]().
- **Config**: Fine-grained control over reduction and unification behavior [src/Lean/Meta/Basic.lean:106-192]().

For details, see [MetaM Monad and Core Operations](#3.1).

## Core Operations

```mermaid
graph LR
    subgraph "MetaM Core Operations"
        inferType["inferType<br/>Lean.Meta.inferType"]
        whnf["whnf<br/>Lean.Meta.whnf"]
        isDefEq["isDefEq<br/>Lean.Meta.isExprDefEqAux"]
        synthInstance["synthInstance<br/>Lean.Meta.synthInstance"]
    end
    
    subgraph "State Components"
        MCtx["MetavarContext<br/>mctx: MetavarContext"]
        LCtx["LocalContext<br/>lctx: LocalContext"]
        Cache["Caches<br/>inferType, whnf, isDefEq"]
    end
    
    subgraph "Context Components"
        Transparency["TransparencyMode<br/>config.transparency"]
        LocalInsts["LocalInstances<br/>localInstances"]
    end
    
    inferType --> Cache
    whnf --> Cache
    isDefEq --> Cache
    
    inferType -.reads.-> MCtx
    inferType -.reads.-> LCtx
    
    whnf -.uses.-> Transparency
    whnf -.may assign.-> MCtx
    
    isDefEq -.uses.-> whnf
    isDefEq -.uses.-> inferType
    isDefEq -.assigns.-> MCtx
    
    synthInstance -.uses.-> isDefEq
    synthInstance -.uses.-> LocalInsts
    synthInstance -.creates.-> MCtx
```

**Core MetaM Operations and Dependencies**

Sources: [src/Lean/Meta/Basic.lean:22-26](), [src/Lean/Meta/WHNF.lean:89-117](), [src/Lean/Meta/ExprDefEq.lean:129-160](), [src/Lean/Meta/SynthInstance.lean:186-210]()

### Type Inference and WHNF

Type inference (`inferType`) computes the type of an expression by traversing its structure and looking up constants in the environment. Weak Head Normal Form (`whnf`) reduces expressions to a form where the head is a constant, constructor, or lambda that cannot be further reduced under the current `TransparencyMode` [src/Lean/Meta/WHNF.lean:375-500]().

For details, see [Type Inference and WHNF](#3.2).

### Definitional Equality

The `isDefEq` operation implements Lean's unification algorithm. It checks if two terms are equivalent modulo the conversion rules of the logic. It handles metavariable assignment, higher-order pattern unification, and approximations like `foApprox` (first-order) or `ctxApprox` [src/Lean/Meta/Basic.lean:106-140]().

For details, see [Definitional Equality](#3.3).

### Type Class Resolution

The `synthInstance` system uses tabled resolution to synthesize terms for type class goals. It maintains a `generatorStack` and `resumeStack` to efficiently explore the search space and handle diamond inheritance [src/Lean/Meta/SynthInstance.lean:186-192]().

For details, see [Type Class Resolution](#3.4).

## Environment and Metavariable Context

### Environment and Module System

The `Environment` stores all globally visible declarations, including definitions, theorems, and axioms. It manages the mapping from `Name` to `ConstantInfo` and handles module imports and extensions [src/Lean/Meta/Basic.lean:89-103]().

For details, see [Environment and Module System](#3.5).

### Metavariable Context

The `MetavarContext` manages metavariables (`MVarId`), which represent "holes" in expressions. It tracks their declarations (type and local context) and assignments [src/Lean/MetavarContext.lean:21-155](). It supports "delayed assignments" to handle abstraction over free variables [src/Lean/MetavarContext.lean:132-146]().

For details, see [Metavariable Context](#3.6).

## Transparency and Reduction Control

Sources: [src/Init/MetaTypes.lean:27-133](), [src/Lean/Meta/Basic.lean:36-43]()

`TransparencyMode` determines which constants `whnf` and `isDefEq` are allowed to unfold. This hierarchy prevents performance bottlenecks in speculative proof automation:

| Mode | Description | Typical Usage |
| :--- | :--- | :--- |
| `.reducible` | Only unfolds `[reducible]` definitions. | `simp` indexing, TC resolution. |
| `.instances` | Unfolds `[reducible]` and `[instance_reducible]`. | Type class synthesis. |
| `.implicit` | Unfolds `[reducible]`, `[instance_reducible]`, and `[implicit_reducible]`. | Unifying implicit arguments. |
| `.default` | Unfolds everything except `[irreducible]`. | Elaboration of user terms. |
| `.all` | Unfolds everything, including `[irreducible]`. | Kernel type checking. |

Sources: [src/Init/MetaTypes.lean:113-133](), [src/Lean/Meta/Basic.lean:161-163]()

## Local Context and Instances

The `LocalContext` tracks free variables (`FVarId`) available in the current scope [src/Lean/LocalContext.lean:11-20](). Each entry stores the variable's name, type, and binder information. `LocalInstances` specifically tracks which of these free variables are available for type class synthesis [src/Lean/Meta/Basic.lean:460-517]().

Sources: [src/Lean/LocalContext.lean:11-20](), [src/Lean/Meta/Basic.lean:468-472]()

---

