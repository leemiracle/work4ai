<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · extra page Term Elaboration · fetched 2026-11-19 -->

# Term Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Elab/App.lean](src/Lean/Elab/App.lean)
- [src/Lean/Elab/BuiltinTerm.lean](src/Lean/Elab/BuiltinTerm.lean)
- [src/Lean/Elab/Coinductive.lean](src/Lean/Elab/Coinductive.lean)
- [src/Lean/Elab/DeclModifiers.lean](src/Lean/Elab/DeclModifiers.lean)
- [src/Lean/Elab/Declaration.lean](src/Lean/Elab/Declaration.lean)
- [src/Lean/Elab/DefView.lean](src/Lean/Elab/DefView.lean)
- [src/Lean/Elab/Deriving/Basic.lean](src/Lean/Elab/Deriving/Basic.lean)
- [src/Lean/Elab/Inductive.lean](src/Lean/Elab/Inductive.lean)
- [src/Lean/Elab/LetRec.lean](src/Lean/Elab/LetRec.lean)
- [src/Lean/Elab/MutualInductive.lean](src/Lean/Elab/MutualInductive.lean)
- [src/Lean/Elab/RecommendedSpelling.lean](src/Lean/Elab/RecommendedSpelling.lean)
- [src/Lean/Elab/StructInst.lean](src/Lean/Elab/StructInst.lean)
- [src/Lean/Elab/Structure.lean](src/Lean/Elab/Structure.lean)
- [src/Lean/Elab/Tactic/Doc.lean](src/Lean/Elab/Tactic/Doc.lean)
- [src/Lean/Elab/Tactic/ElabTerm.lean](src/Lean/Elab/Tactic/ElabTerm.lean)
- [src/Lean/Elab/Term/TermElabM.lean](src/Lean/Elab/Term/TermElabM.lean)
- [src/Lean/Elab/Util.lean](src/Lean/Elab/Util.lean)
- [src/Lean/IdentifierSuggestion.lean](src/Lean/IdentifierSuggestion.lean)
- [src/Lean/KeyedDeclsAttribute.lean](src/Lean/KeyedDeclsAttribute.lean)
- [src/Lean/Meta/AbstractNestedProofs.lean](src/Lean/Meta/AbstractNestedProofs.lean)
- [src/Lean/Meta/Closure.lean](src/Lean/Meta/Closure.lean)
- [src/Lean/Meta/Coe.lean](src/Lean/Meta/Coe.lean)
- [src/Lean/Meta/Structure.lean](src/Lean/Meta/Structure.lean)
- [src/Lean/Meta/Tactic/NormCast.lean](src/Lean/Meta/Tactic/NormCast.lean)
- [src/Lean/Meta/WrapInstance.lean](src/Lean/Meta/WrapInstance.lean)
- [src/Lean/MonadEnv.lean](src/Lean/MonadEnv.lean)
- [src/Lean/Parser/Attr.lean](src/Lean/Parser/Attr.lean)
- [src/Lean/Parser/Level.lean](src/Lean/Parser/Level.lean)
- [src/Lean/Parser/Tactic.lean](src/Lean/Parser/Tactic.lean)
- [src/Lean/Parser/Tactic/Doc.lean](src/Lean/Parser/Tactic/Doc.lean)
- [src/Lean/Parser/Term/Doc.lean](src/Lean/Parser/Term/Doc.lean)
- [src/Lean/Structure.lean](src/Lean/Structure.lean)
- [tests/elab/12897.lean](tests/elab/12897.lean)
- [tests/elab/13043.lean](tests/elab/13043.lean)
- [tests/elab/derivingDelta.lean](tests/elab/derivingDelta.lean)
- [tests/elab/deriving_diamond_defeq.lean](tests/elab/deriving_diamond_defeq.lean)
- [tests/elab/extraModUses.lean](tests/elab/extraModUses.lean)
- [tests/elab/inferInstanceAs.lean](tests/elab/inferInstanceAs.lean)
- [tests/elab/privateDeclExpose.lean](tests/elab/privateDeclExpose.lean)
- [tests/elab/structWithAlgTCSynth.lean.out.expected](tests/elab/structWithAlgTCSynth.lean.out.expected)
- [tests/elab/versoDocCoinductive.lean](tests/elab/versoDocCoinductive.lean)

</details>



## Purpose and Scope

Term elaboration is the process of converting parsed syntax trees into fully typed expressions (`Expr`). This involves type inference, unification, implicit argument resolution, type class instance synthesis, and metavariable management. Term elaboration is the foundation of Lean's type checking and runs within the `TermElabM` monad.

For elaboration of top-level declarations (definitions, inductives, structures), see [Command and Declaration Elaboration](#2.3.2). For elaboration within tactic proofs, see [Tactic Elaboration](#2.3.4).

Sources: [src/Lean/Elab/App.lean:20-53](), [src/Lean/Elab/BuiltinTerm.lean:18-40]()

## The TermElabM Monad

```mermaid
graph TB
    TermElabM["TermElabM<br/>(Term Elaboration Monad)"]
    MetaM["MetaM<br/>(Type Inference & Unification)"]
    CoreM["CoreM<br/>(Environment Access)"]
    
    TermElabM -->|"extends"| MetaM
    MetaM -->|"extends"| CoreM
    
    Context["Term.Context<br/>• expectedType?<br/>• errToSorry<br/>• holesAsSyntheticOpaque"]
    State["Term.State<br/>• syntheticMVars<br/>• pendingMVars<br/>• mvarErrorInfos"]
    
    TermElabM -.->|"reads"| Context
    TermElabM -.->|"modifies"| State
    
    MVarCtx["MetavarContext<br/>• Metavariable declarations<br/>• Assignments<br/>• findUserName?"]
    LocalCtx["LocalContext<br/>• Local hypotheses<br/>• Free variables"]
    
    MetaM -.-> MVarCtx
    MetaM -.-> LocalCtx
```

**The TermElabM Monad Hierarchy**

The `TermElabM` monad is defined as a stack of reader and state monads extending `MetaM`. The key components are:

| Component | Purpose | Location |
|-------------|---------|----------------|
| `Term.Context` | Read-only configuration (expected type, error flags) | [src/Lean/Elab/Term/TermElabM.lean:46-54]() |
| `Term.State` | Mutable state (metavariables, level names, info trees) | [src/Lean/Elab/Term/TermElabM.lean:180-200]() |
| `SyntheticMVarDecl` | Data for placeholders pending elaboration steps | [src/Lean/Elab/Term/TermElabM.lean:107-110]() |
| `MVarErrorInfo` | Context for reporting errors on unassigned metavariables | [src/Lean/Elab/Term/TermElabM.lean:135-139]() |

The monad provides:
- **Expected type propagation**: Terms are elaborated with an optional expected type to guide inference.
- **Metavariable management**: Tracking and synthesis of implicit arguments and type class instances via `syntheticMVars`.
- **Postponement**: Deferring elaboration of terms when type information is insufficient using `SyntheticMVarKind.postponed`.
- **Error recovery**: Converting errors to synthetic `sorry` expressions when `errToSorry` is enabled.

Sources: [src/Lean/Elab/Term/TermElabM.lean:46-200](), [src/Lean/Elab/App.lean:54-63]()

## Core Term Elaboration Process

```mermaid
graph TB
    Syntax["Syntax Tree<br/>(Parsed Term)"]
    elabTerm["elabTerm<br/>(Main Entry Point)"]
    
    Syntax --> elabTerm
    
    elabTerm --> Dispatch{{"Syntax Kind?"}}
    
    Dispatch -->|"application"| ElabApp["elabAppArgs<br/>(Application Elaboration)"]
    Dispatch -->|"identifier"| ElabIdent["elabIdent<br/>(Name Resolution)"]
    Dispatch -->|"structInst"| ElabStruct["elabStructInst<br/>(Structure Instance)"]
    Dispatch -->|"hole"| ElabHole["elabHole<br/>(Create Metavariable)"]
    Dispatch -->|"syntheticHole"| ElabSynthHole["elabSyntheticHole<br/>(?name)"]
    
    ElabApp --> TypeInfer["inferType<br/>(Compute Type)"]
    
    TypeInfer --> Unify["isDefEq<br/>(Unification)"]
    
    Unify --> CheckType{{"Type Matches<br/>Expected?"}}
    
    CheckType -->|"yes"| Result["Expr<br/>(Typed Expression)"]
    CheckType -->|"no"| Coercion["ensureHasType<br/>(Attempt Coercion)"]
    
    Coercion -->|"success"| Result
    Coercion -->|"failure"| Error["throwTypeMismatchError"]
    
    ElabHole --> MVar["mkFreshExprMVar<br/>(Create Metavariable)"]
    MVar --> Register["registerMVarErrorHoleInfo"]
```

**The elabTerm Function**

The central function is `elabTerm` which dispatches to specific elaborators based on the syntax kind. Elaborators are registered using the `@[builtin_term_elab kind]` attribute.

The elaboration process:
1. **Dispatch**: Based on the syntax kind, select an appropriate elaborator (e.g., `elabProp` for `Prop`).
2. **Elaborate subterms**: Recursively elaborate components with propagated expected types.
3. **Type inference**: Compute the type of the elaborated expression using `inferType`.
4. **Unification**: Check that the inferred type matches the expected type using `isDefEq` within `ensureHasType`.
5. **Coercion**: If types don't match, attempt to insert a coercion function.
6. **Result**: Return the fully elaborated and type-checked expression.

Sources: [src/Lean/Elab/BuiltinTerm.lean:21-70](), [src/Lean/Elab/App.lean:54-73]()

## Application Elaboration

Application elaboration is handled by the `ElabAppArgs` namespace. It manages the complexity of function applications with explicit, implicit, and named arguments.

**Application Elaboration Context and State**

The `ElabAppArgs.Context` and `State` track the progress of applying arguments to a function:

| Field | Purpose |
|-------|---------|
| `f : Expr` | The function being applied (grows as arguments are processed). |
| `fType : Expr` | The current type of `f` (updated via `forallTelescopeReducing`). |
| `explicit : Bool` | Whether the `@` modifier was used. |
| `namedArgs : List NamedArg` | Arguments provided by name (e.g., `(x := 1)`). |
| `instMVars : Array MVarId` | Collected type class instance metavariables to be synthesized later. |

**Key Features**

1. **Implicit Arguments**: When a function binder is implicit (`{}` or `[]`), the elaborator automatically creates a metavariable via `mkFreshExprMVar` and registers it for synthesis.
2. **Named Arguments**: When `(binderName := val)` is used, the elaborator searches for the corresponding binder. If the name is a deprecated alias, it emits a warning using `findDeprecatedBinderName?`.
3. **OutParam Support**: If the result type is an `outParam` of a local instance, `synthesizeSyntheticMVarsUsingDefault` is triggered to resolve dependencies early.
4. **Argument Type Verification**: `ensureArgType` ensures that the elaborated argument matches the expected binder type, catching exceptions and optionally converting them to `sorry`.

Sources: [src/Lean/Elab/App.lean:75-172](), [src/Lean/Elab/App.lean:92-115]()

## Metavariable Management and Synthesis

Lean uses synthetic metavariables as placeholders for pending elaboration steps.

```mermaid
graph TB
    subgraph "SyntheticMVarKind"
        TypeClass["typeClass<br/>(TC Resolution)"]
        Coe["coe<br/>(Coercion)"]
        Tactic["tactic<br/>(by ...)"]
        Postponed["postponed<br/>(Deferred Elab)"]
    end

    subgraph "Synthesis Loop"
        Synth["synthesizeAppInstMVars"]
        SynthCore["synthesizeInstMVarCore"]
        Register["registerSyntheticMVarWithCurrRef"]
        
        Synth --> SynthCore
        SynthCore -->|"failure"| Register
    end
```

**Synthesis Procedures**

1. **Type Class Resolution**: `synthesizeAppInstMVars` attempts to solve instance metavariables. If resolution fails, they are registered as synthetic metavariables to be retried later.
2. **Postponement**: If elaboration cannot proceed due to missing type information, the term is wrapped in a `postponed` synthetic metavariable, saving the `SavedContext` (options, open declarations, etc.).
3. **Tactic Execution**: Metavariables arising from `by ...` blocks are handled by `SyntheticMVarKind.tactic`, which stores the `tacticCode` and context.

Sources: [src/Lean/Elab/Term/TermElabM.lean:65-92](), [src/Lean/Elab/App.lean:75-80]()

## Structure and Inductive Elaboration Integration

Term elaboration is tightly integrated with the elaboration of structures and inductives.

**Structure Instances**
Structure instances (`{ x := 1 }`) are elaborated by `Lean.Elab.Term.StructInst`. This process involves:
- **Expansion**: Macros like `expandStructInstFields` desugar field abbreviations and equations.
- **Source Resolution**: `getStructSources` processes the `with` clause to identify base structures for field inheritance.
- **Default Values**: The elaborator handles default values for missing fields, which may involve complex dependencies between fields.

**Inductive Types**
Elaboration of inductive types uses the `InductiveView` to track constructors (`CtorView`) and computed fields.
- **Constructor Reordering**: `reorderCtorArgs` moves implicit arguments to the front to improve the effectiveness of index-to-parameter promotion.
- **Universe Checking**: The framework ensures that the resulting universe level is valid, potentially reporting errors if a type can only eliminate into `Prop`.

Sources: [src/Lean/Elab/StructInst.lean:70-132](), [src/Lean/Elab/MutualInductive.lean:89-120](), [src/Lean/Elab/Inductive.lean:154-170]()

## Tactic Term Elaboration

Tactics often need to elaborate terms within the current goal's context.

1. **runTermElab**: The primary wrapper for running `TermElabM` within `TacticM`. It ensures that synthetic metavariables are synthesized after the elaboration block.
2. **elabTermEnsuringType**: Elaborates a term and then uses `isDefEq` to verify it matches the goal's target type, specifically allowing `withAssignableSyntheticOpaque` to permit assigning goals.
3. **Metavariable Collection**: `collectFreshMVars` tracks new metavariables created during elaboration, which are then typically converted into new subgoals for the tactic.

Sources: [src/Lean/Elab/Tactic/ElabTerm.lean:29-60](), [src/Lean/Elab/Tactic/ElabTerm.lean:119-132]()

---

