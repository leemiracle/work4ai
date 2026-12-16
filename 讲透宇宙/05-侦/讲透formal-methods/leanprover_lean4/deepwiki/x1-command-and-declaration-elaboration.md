<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · extra page Command and Declaration Elaboration · fetched 2026-11-19 -->

# Command and Declaration Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [src/Init.lean](src/Init.lean)
- [src/Init/Conv.lean](src/Init/Conv.lean)
- [src/Init/Notation.lean](src/Init/Notation.lean)
- [src/Init/NotationExtra.lean](src/Init/NotationExtra.lean)
- [src/Init/Tactics.lean](src/Init/Tactics.lean)
- [src/Init/WFComputable.lean](src/Init/WFComputable.lean)
- [src/Lean/AddDecl.lean](src/Lean/AddDecl.lean)
- [src/Lean/AuxRecursor.lean](src/Lean/AuxRecursor.lean)
- [src/Lean/CoreM.lean](src/Lean/CoreM.lean)
- [src/Lean/Data/Array.lean](src/Lean/Data/Array.lean)
- [src/Lean/Elab/Binders.lean](src/Lean/Elab/Binders.lean)
- [src/Lean/Elab/BuiltinCommand.lean](src/Lean/Elab/BuiltinCommand.lean)
- [src/Lean/Elab/BuiltinNotation.lean](src/Lean/Elab/BuiltinNotation.lean)
- [src/Lean/Elab/Calc.lean](src/Lean/Elab/Calc.lean)
- [src/Lean/Elab/CheckTactic.lean](src/Lean/Elab/CheckTactic.lean)
- [src/Lean/Elab/Command.lean](src/Lean/Elab/Command.lean)
- [src/Lean/Elab/Deriving/BEq.lean](src/Lean/Elab/Deriving/BEq.lean)
- [src/Lean/Elab/Deriving/DecEq.lean](src/Lean/Elab/Deriving/DecEq.lean)
- [src/Lean/Elab/Deriving/Hashable.lean](src/Lean/Elab/Deriving/Hashable.lean)
- [src/Lean/Elab/Deriving/Inhabited.lean](src/Lean/Elab/Deriving/Inhabited.lean)
- [src/Lean/Elab/Deriving/Nonempty.lean](src/Lean/Elab/Deriving/Nonempty.lean)
- [src/Lean/Elab/Deriving/Ord.lean](src/Lean/Elab/Deriving/Ord.lean)
- [src/Lean/Elab/Deriving/Repr.lean](src/Lean/Elab/Deriving/Repr.lean)
- [src/Lean/Elab/Deriving/Util.lean](src/Lean/Elab/Deriving/Util.lean)
- [src/Lean/Elab/Do.lean](src/Lean/Elab/Do.lean)
- [src/Lean/Elab/ErrorExplanation.lean](src/Lean/Elab/ErrorExplanation.lean)
- [src/Lean/Elab/Frontend.lean](src/Lean/Elab/Frontend.lean)
- [src/Lean/Elab/GuardMsgs.lean](src/Lean/Elab/GuardMsgs.lean)
- [src/Lean/Elab/MatchAltView.lean](src/Lean/Elab/MatchAltView.lean)
- [src/Lean/Elab/MatchExpr.lean](src/Lean/Elab/MatchExpr.lean)
- [src/Lean/Elab/MutualDef.lean](src/Lean/Elab/MutualDef.lean)
- [src/Lean/Elab/PatternVar.lean](src/Lean/Elab/PatternVar.lean)
- [src/Lean/Elab/PreDefinition/Basic.lean](src/Lean/Elab/PreDefinition/Basic.lean)
- [src/Lean/Elab/PreDefinition/Main.lean](src/Lean/Elab/PreDefinition/Main.lean)
- [src/Lean/Elab/PreDefinition/Mutual.lean](src/Lean/Elab/PreDefinition/Mutual.lean)
- [src/Lean/Elab/PreDefinition/PartialFixpoint/Induction.lean](src/Lean/Elab/PreDefinition/PartialFixpoint/Induction.lean)
- [src/Lean/Elab/PreDefinition/PartialFixpoint/Main.lean](src/Lean/Elab/PreDefinition/PartialFixpoint/Main.lean)
- [src/Lean/Elab/PreDefinition/Structural/BRecOn.lean](src/Lean/Elab/PreDefinition/Structural/BRecOn.lean)
- [src/Lean/Elab/PreDefinition/Structural/Basic.lean](src/Lean/Elab/PreDefinition/Structural/Basic.lean)
- [src/Lean/Elab/PreDefinition/Structural/FindRecArg.lean](src/Lean/Elab/PreDefinition/Structural/FindRecArg.lean)
- [src/Lean/Elab/PreDefinition/Structural/IndGroupInfo.lean](src/Lean/Elab/PreDefinition/Structural/IndGroupInfo.lean)
- [src/Lean/Elab/PreDefinition/Structural/IndPred.lean](src/Lean/Elab/PreDefinition/Structural/IndPred.lean)
- [src/Lean/Elab/PreDefinition/Structural/Main.lean](src/Lean/Elab/PreDefinition/Structural/Main.lean)
- [src/Lean/Elab/PreDefinition/Structural/RecArgInfo.lean](src/Lean/Elab/PreDefinition/Structural/RecArgInfo.lean)
- [src/Lean/Elab/PreDefinition/TerminationHint.lean](src/Lean/Elab/PreDefinition/TerminationHint.lean)
- [src/Lean/Elab/PreDefinition/WF/Fix.lean](src/Lean/Elab/PreDefinition/WF/Fix.lean)
- [src/Lean/Elab/PreDefinition/WF/GuessLex.lean](src/Lean/Elab/PreDefinition/WF/GuessLex.lean)
- [src/Lean/Elab/PreDefinition/WF/Main.lean](src/Lean/Elab/PreDefinition/WF/Main.lean)
- [src/Lean/Elab/PreDefinition/WF/Rel.lean](src/Lean/Elab/PreDefinition/WF/Rel.lean)
- [src/Lean/Elab/Tactic.lean](src/Lean/Elab/Tactic.lean)
- [src/Lean/Elab/Tactic/Basic.lean](src/Lean/Elab/Tactic/Basic.lean)
- [src/Lean/Elab/Tactic/BuiltinTactic.lean](src/Lean/Elab/Tactic/BuiltinTactic.lean)
- [src/Lean/Elab/Tactic/Calc.lean](src/Lean/Elab/Tactic/Calc.lean)
- [src/Lean/Elab/Tactic/Conv.lean](src/Lean/Elab/Tactic/Conv.lean)
- [src/Lean/Elab/Tactic/Conv/Cbv.lean](src/Lean/Elab/Tactic/Conv/Cbv.lean)
- [src/Lean/Elab/Tactic/Conv/Congr.lean](src/Lean/Elab/Tactic/Conv/Congr.lean)
- [src/Lean/Elab/Tactic/Induction.lean](src/Lean/Elab/Tactic/Induction.lean)
- [src/Lean/Elab/Term.lean](src/Lean/Elab/Term.lean)
- [src/Lean/Environment.lean](src/Lean/Environment.lean)
- [src/Lean/Language/Basic.lean](src/Lean/Language/Basic.lean)
- [src/Lean/Language/Lean.lean](src/Lean/Language/Lean.lean)
- [src/Lean/Language/Lean/Types.lean](src/Lean/Language/Lean/Types.lean)
- [src/Lean/Meta/Constructions/BRecOn.lean](src/Lean/Meta/Constructions/BRecOn.lean)
- [src/Lean/Meta/Constructions/CasesOnSameCtor.lean](src/Lean/Meta/Constructions/CasesOnSameCtor.lean)
- [src/Lean/Meta/Match/MatcherApp/Basic.lean](src/Lean/Meta/Match/MatcherApp/Basic.lean)
- [src/Lean/Meta/Order.lean](src/Lean/Meta/Order.lean)
- [src/Lean/Meta/PProdN.lean](src/Lean/Meta/PProdN.lean)
- [src/Lean/Meta/Tactic.lean](src/Lean/Meta/Tactic.lean)
- [src/Lean/Meta/Tactic/ElimInfo.lean](src/Lean/Meta/Tactic/ElimInfo.lean)
- [src/Lean/Parser/Command.lean](src/Lean/Parser/Command.lean)
- [src/Lean/Parser/Term.lean](src/Lean/Parser/Term.lean)
- [src/Lean/PrettyPrinter/Delaborator/Basic.lean](src/Lean/PrettyPrinter/Delaborator/Basic.lean)
- [src/Lean/PrettyPrinter/Delaborator/Builtins.lean](src/Lean/PrettyPrinter/Delaborator/Builtins.lean)
- [src/Lean/PrettyPrinter/Delaborator/Options.lean](src/Lean/PrettyPrinter/Delaborator/Options.lean)
- [src/Lean/Server/CodeActions.lean](src/Lean/Server/CodeActions.lean)
- [src/Lean/Server/CodeActions/Attr.lean](src/Lean/Server/CodeActions/Attr.lean)
- [src/Lean/Server/CodeActions/Provider.lean](src/Lean/Server/CodeActions/Provider.lean)
- [src/Lean/Server/Test/Cancel.lean](src/Lean/Server/Test/Cancel.lean)
- [src/Lean/Setup.lean](src/Lean/Setup.lean)
- [src/lake/Lake/Load/Lean/Elab.lean](src/lake/Lake/Load/Lean/Elab.lean)
- [tests/elab/13929.lean](tests/elab/13929.lean)
- [tests/elab/9463.lean](tests/elab/9463.lean)
- [tests/elab/derivingInhabited.lean](tests/elab/derivingInhabited.lean)
- [tests/elab/partial_fixpoint_f91b.lean](tests/elab/partial_fixpoint_f91b.lean)
- [tests/elab/wfirred.lean](tests/elab/wfirred.lean)
- [tests/pkg/setup/setup.json](tests/pkg/setup/setup.json)

</details>



## Purpose and Scope

This page describes how Lean elaborates top-level commands and declarations, including definitions (`def`, `theorem`, `abbrev`, `opaque`), inductive types (`inductive`, `coinductive`), and structures (`structure`, `class`). It covers the infrastructure that dispatches command syntax to specialized elaborators, the two-phase elaboration process (headers then bodies), handling of mutual definitions, and the modifier/attribute system.

For elaboration of terms and expressions within declarations, see [Term Elaboration](#2.3.1). For elaboration of proof scripts and tactic blocks, see [Structure Instance Elaboration](#2.3.3). For parsing of command syntax, see [Parser and Syntax](#2.1).

## Command Elaboration Infrastructure

Commands are the top-level constructs in Lean source files. The command elaboration system uses an extensible attribute-based dispatch mechanism to route parsed command syntax to appropriate handlers.

### Command Elaborator Registration

Command elaborators are registered using the `@[builtin_command_elab]` or `@[command_elab]` attributes. Each elaborator is a function of type `CommandElab`, which is defined as `Syntax → CommandElabM Unit` [src/Lean/Elab/Command.lean:70-71]().

```mermaid
graph TD
    Syntax["Command Syntax"] --> Dispatch["elabCommand dispatcher"]
    Dispatch --> Lookup["Look up elaborator by syntax kind"]
    Lookup --> Builtin["@[builtin_command_elab]<br/>registered elaborators"]
    Lookup --> User["@[command_elab]<br/>registered elaborators"]
    Builtin --> Execute["Execute CommandElab function"]
    User --> Execute
    Execute --> Result["Updated CommandState"]
    
    Declaration["declaration syntax<br/>(def, theorem, etc)"] -.registered for.-> DeclElab["elabDeclaration"]
    Namespace["namespace syntax"] -.registered for.-> NSElab["elabNamespace"]
    Section["section syntax"] -.registered for.-> SecElab["elabSection"]
```

**Diagram: Command Elaboration Dispatch**

Sources: [src/Lean/Elab/Command.lean:150-185](), [src/Lean/Elab/Command.lean:70-71]()

### The CommandElab Type and CommandElabM Monad

The `CommandElabM` monad is defined as `ReaderT Context $ StateRefT State $ EIO Exception` [src/Lean/Elab/Command.lean:70-70](). It provides access to the command state, including:
- The current environment (`env`) [src/Lean/Elab/Command.lean:28-28]()
- The scope stack (`scopes`) [src/Lean/Elab/Command.lean:30-30]()
- Message logging (`messages`) [src/Lean/Elab/Command.lean:29-29]()
- Name generation (`ngen` and `auxDeclNGen`) [src/Lean/Elab/Command.lean:34-35]()

The `State` also tracks `snapshotTasks` for incremental elaboration [src/Lean/Elab/Command.lean:38-38](). The `Context` includes a `snap?` field for incremental reuse, which typically holds a `HeadersParsedSnapshot` for mutual definitions [src/Lean/Elab/Command.lean:52-61]().

Sources: [src/Lean/Elab/Command.lean:27-71]()

### Namespace and Section Management

The `namespace` and `section` commands create scopes that affect name resolution and declaration processing. The `State` initializes with a default scope [src/Lean/Elab/Command.lean:30-30]().

```mermaid
graph TB
    subgraph "Scope Stack"
        Top["Top Scope<br/>(always present)"]
        NS1["namespace Foo<br/>currNamespace: Foo<br/>isNewNamespace: true"]
        Sec1["section<br/>currNamespace: Foo<br/>vars: {α : Type}"]
        NS2["namespace Bar<br/>currNamespace: Foo.Bar<br/>isNewNamespace: true"]
    end
    
    Top --> NS1
    NS1 --> Sec1
    Sec1 --> NS2
    
    Decl["def baz := ..."] --> Resolve["Resolve to Foo.Bar.baz"]
    Var["Use variable α"] --> Context["α available from section"]
```

**Diagram: Namespace and Section Scope Stack**

When a `namespace` is opened, it becomes the new `currNamespace`. The `auxDeclNGen` in the `State` is initialized with a module-specific prefix based on the environment [src/Lean/Elab/Command.lean:147-147]().

Sources: [src/Lean/Elab/Command.lean:27-40](), [src/Lean/Elab/Command.lean:141-148]()

## Declaration Processing Pipeline

The `declaration` command syntax encompasses all declaration types. The system routes these to specific elaborators based on the `declKind`.

### Declaration Syntax to Elaborator Routing

```mermaid
graph TB
    DeclStx["declaration syntax<br/>[modifiers] [declKind] ..."]
    
    DeclStx --> CheckKind{"Check declaration kind"}
    
    CheckKind -->|"def/theorem/abbrev<br/>opaque/example<br/>instance"| DefLike["isDefLike → true"]
    CheckKind -->|"inductive/coinductive"| IndLike["Inductive types"]
    CheckKind -->|"structure/class"| StructLike["Structure types"]
    
    DefLike --> MutualDef["elabMutualDef<br/>(src/Lean/Elab/MutualDef.lean)"]
    IndLike --> ElabInd["elabInductive"]
    StructLike --> ElabStruct["elabStructure"]
```

**Diagram: Declaration Kind Dispatch**

Sources: [src/Lean/Parser/Command.lean:100-121](), [src/Lean/Elab/MutualDef.lean:12-14]()

### Declaration Modifiers

Declaration modifiers are processed before the main elaboration. The `Modifiers` structure is used to validate consistency in mutual blocks [src/Lean/Elab/MutualDef.lean:75-82]().

| Modifier | Check (Mutual) | Logic |
|----------|-------|--------|
| `unsafe` | `isUnsafe` | Cannot mix safe and unsafe [src/Lean/Elab/MutualDef.lean:76-77]() |
| `noncomputable` | `isNoncomputable` | Cannot mix computable and non-computable [src/Lean/Elab/MutualDef.lean:78-79]() |
| `partial` | `isPartial` | Cannot mix partial and non-partial [src/Lean/Elab/MutualDef.lean:80-81]() |
| `theorem` | `kind.isTheorem` | Cannot mix theorems and definitions [src/Lean/Elab/MutualDef.lean:87-88]() |

The system also enforces that `unsafe` theorems are disallowed, as are `partial` or `meta` theorems [src/Lean/Elab/MutualDef.lean:90-95]().

Sources: [src/Lean/Elab/MutualDef.lean:75-114](), [src/Lean/Parser/Command.lean:68-99]()

## Mutual Definitions

Lean supports mutually recursive definitions using a two-phase elaboration process: headers (types) are elaborated first, followed by bodies (values).

### Two-Phase Elaboration: Headers then Bodies

```mermaid
graph TD
    subgraph "Phase 1: Header Elaboration"
        Input["Array of DefView"] --> ElabHeaders["elabHeaders"]
        ElabHeaders --> H1["Elaborate type of def₁"]
        ElabHeaders --> H2["Elaborate type of def₂"]
        
        H1 --> Synth1["synthesizeSyntheticMVars"]
        H2 --> Synth1
        
        Synth1 --> Headers["Array DefViewElabHeader<br/>(types are now known)"]
    end
    
    subgraph "Phase 2: Body Elaboration"
        Headers --> AddFVars["withFunLocalDecls<br/>Add fvars for all functions"]
        AddFVars --> ElabBodies["elabFunValues"]
        ElabBodies --> B1["Elaborate body of def₁"]
        ElabBodies --> B2["Elaborate body of def₂"]
    end
    
    B1 --> PreDefs["Array PreDefinition"]
    B2 --> PreDefs
```

**Diagram: Two-Phase Mutual Definition Elaboration**

The `DefViewElabHeader` structure stores elaborated information and snapshots for incremental processing:
- `tacSnap?`: Snapshot for incremental processing of top-level tactic blocks [src/Lean/Elab/MutualDef.lean:62-62]().
- `bodySnap?`: Snapshot for incremental processing of the definition body [src/Lean/Elab/MutualDef.lean:69-69]().

Sources: [src/Lean/Elab/MutualDef.lean:55-70](), [src/Lean/Elab/MutualDef.lean:89-114]()

### Section Variables and Definitional Equality

During elaboration, the system handles section variables. For theorems, the system ensures that parameter types and holes in the header are resolved before the proof is processed [src/Lean/Elab/MutualDef.lean:173-175]().

Sources: [src/Lean/Elab/MutualDef.lean:169-175]()

### Incremental Elaboration with Snapshots

The elaborator uses `SnapshotBundle` to track if reuse is possible. If a bundle's `old?` is set, the state up to that point is unchanged, allowing the system to skip re-elaboration [src/Lean/Elab/MutualDef.lean:59-61]().

Elaborators can be marked as supporting incrementality using the `[incremental]` or `[builtin_incremental]` attributes [src/Lean/Elab/Term.lean:37-52](). The function `isIncrementalElab` checks for these annotations [src/Lean/Elab/Term.lean:60-62]().

Sources: [src/Lean/Elab/MutualDef.lean:55-70](), [src/Lean/Elab/Term.lean:30-62]()

## Attributes and Environment Management

Attributes are registered globally and can be applied during elaboration.

### Special Attributes for Definitions

| Attribute | Effect | Implementation |
|-----------|--------|----------------|
| `@[expose]` | Makes bodies available to importing modules [src/Lean/Elab/MutualDef.lean:21-26]() | Registered in `MutualDef.lean` [src/Lean/Elab/MutualDef.lean:28-35]() |
| `@[no_expose]` | Negates a previous `@[expose]` [src/Lean/Elab/MutualDef.lean:37-43]() | Registered in `MutualDef.lean` [src/Lean/Elab/MutualDef.lean:45-52]() |

The `Environment` itself supports branching via `addConstAsync`, allowing multiple declarations to be elaborated concurrently [src/Lean/Environment.lean:33-48]().

Sources: [src/Lean/Elab/MutualDef.lean:21-52](), [src/Lean/Environment.lean:33-73]()

## Error Handling and Recovery

The declaration elaborator includes specialized error reporting for common failure modes.

### Failed Type Inference Errors

When Lean fails to infer the type of a definition or theorem, it registers a custom error associated with the metavariable:

- **Error Name**: `lean.inferDefTypeFailed` [src/Lean/Elab/MutualDef.lean:121-121]().
- **Logic**: The function `registerFailedToInferDefTypeInfo` tags the error with the declaration name (or keyword for anonymous examples) and the specific error name [src/Lean/Elab/MutualDef.lean:123-137]().

If multiple constants are declared in a single `opaque` declaration (e.g., `opaque a b c : Nat`), the system provides a specific note explaining that this is interpreted as parameters [src/Lean/Elab/MutualDef.lean:170-172]().

Sources: [src/Lean/Elab/MutualDef.lean:115-175]()

---

