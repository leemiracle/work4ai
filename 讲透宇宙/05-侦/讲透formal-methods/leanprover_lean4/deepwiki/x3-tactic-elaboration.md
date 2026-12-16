<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · extra page Tactic Elaboration · fetched 2026-11-19 -->

# Tactic Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/Try.lean](src/Init/Try.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/RecommendedSpelling.lean](src/Lean/Elab/RecommendedSpelling.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Doc.lean](src/Lean/Elab/Tactic/Doc.lean)
- [src/Lean/Elab/Tactic/ElabTerm.lean](src/Lean/Elab/Tactic/ElabTerm.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Tactic/Try.lean](src/Lean/Elab/Tactic/Try.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Elab/Util.lean](src/Lean/Elab/Util.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/KeyedDeclsAttribute.lean](src/Lean/KeyedDeclsAttribute.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/Coe.lean](src/Lean/Meta/Coe.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Meta/Tactic/FunIndCollect.lean](src/Lean/Meta/Tactic/FunIndCollect.lean)
- [src/Lean/Meta/Tactic/Try.lean](src/Lean/Meta/Tactic/Try.lean)
- [src/Lean/Meta/Tactic/Try/Collect.lean](src/Lean/Meta/Tactic/Try/Collect.lean)
- [src/Lean/Parser/Attr.lean](src/Lean/Parser/Attr.lean)
- [src/Lean/Parser/Level.lean](src/Lean/Parser/Level.lean)
- [src/Lean/Parser/Tactic.lean](src/Lean/Parser/Tactic.lean)
- [src/Lean/Parser/Tactic/Doc.lean](src/Lean/Parser/Tactic/Doc.lean)
- [src/Lean/Parser/Term/Doc.lean](src/Lean/Parser/Term/Doc.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This document explains how tactic syntax is elaborated into proof terms in Lean 4. It covers the `TacticM` monad, goal management, and the integration of tactics with the term elaboration system. For information about term elaboration more broadly, see [Term Elaboration](2.3.1). For automation tactics like `simp` and `grind`, see [Simplification System](4.2) and [Grind Automated Prover](4.3).

Tactic elaboration is the process by which tactic scripts (syntax nodes in the `tactic` category) are converted into proof terms (`Expr`). This happens when elaborating terms of the form `by tacticSeq`, where the tactics manipulate a proof state consisting of goals (metavariables with associated local contexts).

## The TacticM Monad

### Monad Stack

The `TacticM` monad is part of a stack of increasingly powerful monads used throughout Lean's elaboration system:

Title: Tactic Elaboration Monad Hierarchy
```mermaid
graph TB
    CoreM["CoreM<br/>Environment, Options,<br/>Name Generation"]
    MetaM["MetaM<br/>Type Inference, WHNF,<br/>isDefEq, TC Resolution"]
    TermElabM["TermElabM<br/>Term Elaboration,<br/>Postponed Constraints"]
    TacticM["TacticM<br/>Goal Management,<br/>Tactic Execution"]
    
    TacticM -->|"builds on"| TermElabM
    TermElabM -->|"builds on"| MetaM
    MetaM -->|"builds on"| CoreM
    
    subgraph "State Management"
        Goals["Goals: List MVarId"]
        InfoTrees["InfoTree Collection"]
        Postponed["Postponed Elaborations"]
    end
    
    TacticM -.maintains.-> Goals
    TacticM -.uses.-> InfoTrees
    TermElabM -.maintains.-> Postponed
```

**TacticM Definition and Core Operations**

`TacticM` is defined as a monad that extends `TermElabM` with tactic-specific state. The key operations include:

- `getGoals : TacticM (List MVarId)` - retrieve current goals.
- `setGoals : List MVarId → TacticM Unit` - set the goal list.
- `withMainContext : TacticM α → TacticM α` - execute within the main goal's context.
- `closeMainGoal : Expr → TacticM Unit` - solve the main goal with a proof term.
- `liftMetaTactic : (MVarId → MetaM (List MVarId)) → TacticM Unit` - apply a tactic to the main goal.

Sources: [src/Lean/Elab/Tactic/Basic.lean:1-300](), [src/Lean/Elab/Tactic/ElabTerm.lean:1-50]()

### Tactic Type Alias

The fundamental type for tactic elaborators is:

```lean
Tactic := Syntax → TacticM Unit
```

A tactic elaborator takes syntax representing the tactic invocation and produces a `TacticM` action that modifies the proof state (typically by manipulating the goal list).

Sources: [src/Lean/Elab/Tactic/Basic.lean:50-100]()

## Tactic Syntax and the `by` Term

### The `by` Term Parser

Tactic scripts are introduced via the `by` keyword in term position:

Title: Elaboration of 'by' Term
```mermaid
graph LR
    Term["by tac1; tac2; tac3"]
    Parse["Parser.Term.byTactic"]
    ElabBy["elabByTactic"]
    TacSeq["Tactic Sequence<br/>Elaboration"]
    ProofTerm["Proof Expr"]
    
    Term --> Parse
    Parse --> ElabBy
    ElabBy --> TacSeq
    TacSeq --> ProofTerm
    
    subgraph "Tactic State"
        InitGoal["Initial: [?m]"]
        Tac1["After tac1: [?m1, ?m2]"]
        Tac2["After tac2: [?m3]"]
        Done["After tac3: []"]
    end
    
    ElabBy -.creates.-> InitGoal
    TacSeq -.evolves.-> Tac1
    TacSeq -.evolves.-> Tac2
    TacSeq -.checks.-> Done
```

The `by` term is parsed by `Parser.Term.byTactic` and elaborated by creating an initial goal (metavariable) with the expected type, then running the tactic sequence. If all goals are solved, the proof is the instantiated metavariable.

Sources: [src/Lean/Elab/Tactic/Basic.lean:200-250](), [src/Lean/Parser/Tactic.lean:1-50]()

### Tactic Sequence Elaboration

Tactic sequences are processed sequentially. Lean 4 supports incremental elaboration of tactic scripts to improve IDE responsiveness.

Title: Tactic Sequence Processing and Incrementality
```mermaid
graph TB
    TacSeq["tacticSeq"]
    EvalSep["evalSepTactics"]
    EvalTac["evalTactic"]
    
    subgraph "Per Tactic"
        Lookup["Lookup Elaborator<br/>tacticElabAttribute"]
        Execute["Execute TacticM<br/>Modify Goal State"]
        Info["Store InfoTree"]
    end
    
    subgraph "Incrementality"
        CheckReuse["Check Syntax Reuse"]
        OldSnap["Restore Old Snapshot?"]
        NewSnap["Create New Snapshot"]
    end
    
    TacSeq --> EvalSep
    EvalSep --> EvalTac
    EvalTac --> Lookup
    Lookup --> Execute
    Execute --> Info
    
    EvalSep -.uses.-> CheckReuse
    CheckReuse -->|"unchanged"| OldSnap
    CheckReuse -->|"changed"| NewSnap
```

`evalSepTactics` iterates through a sequence of tactics. It utilizes `SnapshotBundle` to compare current syntax with previous versions. If a tactic is unchanged and its state was successfully saved in a `TacticParsedSnapshot`, the state is restored, skipping execution.

Sources: [src/Lean/Elab/Tactic/BuiltinTactic.lean:31-151](), [src/Lean/Language/Lean/Types.lean:1-100]()

## Goal Management

### Goals as Metavariables

Goals in Lean are represented as metavariables (`MVarId`). Each goal has an associated `MetavarDecl` containing its type and local context.

Title: Goal Representation and Operations
```mermaid
graph TB
    subgraph "Goal Structure"
        MVarId["MVarId<br/>(unique identifier)"]
        MDecl["MetavarDecl"]
        LCtx["LocalContext<br/>hypotheses"]
        Type["Target Type"]
        Assign["Assignment?<br/>(Expr if solved)"]
    end
    
    MVarId --> MDecl
    MDecl --> LCtx
    MDecl --> Type
    MVarId -.may have.-> Assign
    
    subgraph "Goal List Operations"
        Get["getGoals"]
        Set["setGoals"]
        WithMain["withMainContext"]
        Replace["replaceMainGoal"]
    end
    
    TacticM["TacticM State"]
    TacticM --> Get
    TacticM --> Set
    Get -.returns.-> Goals["List MVarId"]
    Set -.updates.-> Goals
```

**Core Goal Operations:**

| Operation | Type | Purpose |
|-----------|------|---------|
| `getGoals` | `TacticM (List MVarId)` | Retrieve current goal list |
| `setGoals` | `List MVarId → TacticM Unit` | Replace goal list |
| `getMainGoal` | `TacticM MVarId` | Get first goal (fails if empty) |
| `withMainContext` | `TacticM α → TacticM α` | Run action in main goal's context |
| `replaceMainGoal` | `List MVarId → TacticM Unit` | Replace main goal with new goals |
| `appendGoals` | `List MVarId → TacticM Unit` | Add goals to end of list |
| `closeMainGoal` | `Expr → TacticM Unit` | Assign proof to main goal |

Sources: [src/Lean/Elab/Tactic/Basic.lean:100-200](), [src/Lean/Meta/Tactic.lean:1-50]()

## Tactic Elaborator Registration

### The `builtin_tactic` Attribute

Tactic elaborators are registered using the `builtin_tactic` attribute. This maps a syntax kind to a function of type `Tactic`.

Title: Tactic Elaborator Registry
```mermaid
graph LR
    Syntax["Tactic Syntax<br/>Parser.Tactic.intro"]
    Attr["@[builtin_tactic intro]"]
    Elab["evalIntro : Tactic"]
    Registry["tacticElabAttribute<br/>Extension"]
    
    Attr --> Elab
    Elab --> Registry
    
    subgraph "Elaboration Time"
        Match["Match Syntax Kind"]
        Lookup["Lookup in Registry"]
        Execute["Execute Elaborator"]
    end
    
    Syntax --> Match
    Match --> Lookup
    Registry -.provides.-> Lookup
    Lookup --> Execute
```

Sources: [src/Lean/Elab/Tactic/Basic.lean:300-400](), [src/Init/Tactics.lean:50-110]()

### Built-in Tactic Examples

Common built-in tactics and their implementations:

| Tactic | Syntax | Elaborator | Purpose |
|--------|--------|-----------|---------|
| `intro` | `intro x y` | `evalIntro` | Introduce hypotheses [src/Init/Tactics.lean:50]() |
| `apply` | `apply e` | `evalApply` | Apply term to goal [src/Lean/Elab/Tactic/ElabTerm.lean:50]() |
| `exact` | `exact e` | `evalExact` | Provide exact proof [src/Lean/Elab/Tactic/ElabTerm.lean:60]() |
| `assumption` | `assumption` | `evalAssumption` | Find matching hypothesis [src/Init/Tactics.lean:182]() |
| `cases` | `cases e` | `evalCases` | Case split on term [src/Lean/Elab/Tactic/Induction.lean:1-100]() |
| `induction` | `induction e` | `evalInduction` | Induction on term [src/Lean/Elab/Tactic/Induction.lean:165]() |

Sources: [src/Init/Tactics.lean:1-500](), [src/Lean/Elab/Tactic/BuiltinTactic.lean:1-1000]()

## Tactic Elaboration Flow

### High-Level Flow

The process starts with a `by` term and iterates through tactics until goals are closed or an error occurs.

Title: Tactic Elaboration Lifecycle
```mermaid
graph TB
    Start["Term with 'by'"]
    CreateGoal["Create Metavar<br/>for Expected Type"]
    ParseTacs["Parse Tactic Sequence"]
    ElabTac["For Each Tactic"]
    
    subgraph "Per-Tactic Elaboration"
        MatchSyntax["Match Syntax Kind"]
        FindElab["Find Elaborator"]
        RunElab["Run TacticM Action"]
        UpdateGoals["Update Goal State"]
    end
    
    CheckDone["All Goals Solved?"]
    InstantiateMVar["Instantiate Main MVar"]
    ProofTerm["Return Proof Expr"]
    Error["Error: Unsolved Goals"]
    
    Start --> CreateGoal
    CreateGoal --> ParseTacs
    ParseTacs --> ElabTac
    ElabTac --> MatchSyntax
    MatchSyntax --> FindElab
    FindElab --> RunElab
    RunElab --> UpdateGoals
    UpdateGoals -->|"more tactics"| ElabTac
    UpdateGoals -->|"done"| CheckDone
    CheckDone -->|"yes"| InstantiateMVar
    CheckDone -->|"no"| Error
    InstantiateMVar --> ProofTerm
```

Sources: [src/Lean/Elab/Tactic/Basic.lean:200-350]()

### Example: The `induction` Tactic

The `induction` tactic uses `ElimApp.mkElimApp` to construct an application of an eliminator (recursor).

1. **ElimApp.mkElimApp**: Construct the eliminator application by matching targets against expected types [src/Lean/Elab/Tactic/Induction.lean:165-185]().
2. **evalAlt**: Elaborates each alternative (`| case => ...`) by focusing on the corresponding subgoal [src/Lean/Elab/Tactic/Induction.lean:83-108]().

Sources: [src/Lean/Elab/Tactic/Induction.lean:33-200]()

## Integration with Term Elaboration

`TacticM` is built on top of `TermElabM`. This allows tactics to use term elaboration primitives like `elabTerm` to process proof terms provided by the user (e.g., in `exact e`).

- **Synthetic Metavariables**: Goals are usually synthetic metavariables that should not be assigned by standard unification until the tactic provides a proof [src/Lean/Elab/Tactic/Basic.lean:200-250]().
- **Postponing**: Tactics can postpone elaboration if type information is missing, although most core tactics resolve terms immediately within the goal context.

Sources: [src/Lean/Elab/Term.lean:1-70](), [src/Lean/Elab/Tactic/ElabTerm.lean:1-100]()

## Incremental Tactic Elaboration

Lean 4 implements incremental elaboration for tactic sequences in `evalSepTactics`.

1. **Snapshot Chains**: Each tactic step can produce a snapshot. `goEven` creates three promises: `finished` (tactic done), `inner` (incremental reporting inside tactic), and `next` (next tactic in sequence) [src/Lean/Elab/Tactic/BuiltinTactic.lean:52-65]().
2. **Reuse Logic**: `withNarrowedTacticReuse` compares the syntax of the current tactic with the syntax stored in the previous run's snapshot. If they match, the `finished` state (including the resulting environment and goal state) is reused [src/Lean/Elab/Tactic/BuiltinTactic.lean:73-87]().

Sources: [src/Lean/Elab/Tactic/BuiltinTactic.lean:31-151](), [src/Lean/Language/Lean.lean:81-127]()

## Tactic Suggestion and Try Machinery

The `try?` tactic and related machinery provide suggestions by executing multiple tactics in parallel or sequence and checking which ones solve the goal.

- `Try.checkTactic`: Validates a suggested tactic by restoring a saved state and attempting `evalTactic` [src/Lean/Elab/Tactic/Try.lean:65-72]().
- `LibrarySearch`: Used by `exact?` to find proofs in the environment [src/Lean/Elab/Tactic/Try.lean:73-91]().

Sources: [src/Lean/Elab/Tactic/Try.lean:1-100]()

---

