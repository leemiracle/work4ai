<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · page 2 Core Language System · fetched 2026-11-19 -->

# Core Language System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Init/Control/Basic.lean](src/Init/Control/Basic.lean)
- [src/Init/Core.lean](src/Init/Core.lean)
- [src/Init/Data/String/Basic.lean](src/Init/Data/String/Basic.lean)
- [src/Init/Data/String/Bootstrap.lean](src/Init/Data/String/Bootstrap.lean)
- [src/Init/Data/String/Decode.lean](src/Init/Data/String/Decode.lean)
- [src/Init/Data/String/Extra.lean](src/Init/Data/String/Extra.lean)
- [src/Init/Data/ToString/Name.lean](src/Init/Data/ToString/Name.lean)
- [src/Init/Grind/Ring/CommSolver.lean](src/Init/Grind/Ring/CommSolver.lean)
- [src/Init/Prelude.lean](src/Init/Prelude.lean)
- [src/Init/SimpLemmas.lean](src/Init/SimpLemmas.lean)
- [src/Init/System/FilePath.lean](src/Init/System/FilePath.lean)
- [src/Init/WF.lean](src/Init/WF.lean)
- [src/Lean/Data/Json/Printer.lean](src/Lean/Data/Json/Printer.lean)
- [src/Lean/Data/Name.lean](src/Lean/Data/Name.lean)
- [src/Lean/Data/Trie.lean](src/Lean/Data/Trie.lean)
- [src/Lean/Expr.lean](src/Lean/Expr.lean)
- [src/Lean/Meta/LitValues.lean](src/Lean/Meta/LitValues.lean)
- [src/Lean/Meta/Match/Value.lean](src/Lean/Meta/Match/Value.lean)
- [src/Lean/Meta/Offset.lean](src/Lean/Meta/Offset.lean)
- [src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean](src/Std/Data/Iterators/Lemmas/Equivalence/HetT.lean)
- [src/runtime/utf8.cpp](src/runtime/utf8.cpp)
- [src/runtime/utf8.h](src/runtime/utf8.h)
- [tests/elab/KyleAlg.lean](tests/elab/KyleAlg.lean)
- [tests/elab/match_float.lean](tests/elab/match_float.lean)

</details>



The Core Language System encompasses the fundamental language processing infrastructure that transforms Lean source code into its internal representation and back. This includes parsing surface syntax into syntax trees, elaborating those trees into well-typed expressions, managing the global environment, and converting expressions back to readable syntax.

For information about the tactics framework and proof automation, see [Proof Automation and Tactics](#4). For details about the compiler backend and code generation, see [Compiler Backend](#6).

## System Architecture

The Core Language System forms the foundation of Lean's language processing pipeline, consisting of primary subsystems that work together to process Lean code:

```mermaid
graph TD
    subgraph "Core Language System"
        Parser["Parser System<br/>(src/Lean/Parser/)"]
        Syntax["Syntax Trees<br/>(TSyntax, Syntax)"]
        Elab["Elaboration System<br/>(src/Lean/Elab/)"]
        Expr["Expression System<br/>(src/Lean/Expr.lean)"]
        PrettyPrint["Pretty Printer<br/>(src/Lean/PrettyPrinter/)"]
        Env["Environment<br/>(src/Lean/Environment.lean)"]
    end
    
    Input["Source Code"] --> Parser
    Parser --> Syntax
    Syntax --> Elab
    Elab --> Expr
    Expr --> Env
    Expr --> PrettyPrint
    PrettyPrint --> Output["Formatted Output"]
    
    Elab --> Syntax
    PrettyPrint --> Syntax
```

**Core Language Processing Pipeline**

Sources: [src/Lean/Expr.lean:15-132](), [src/Init/Prelude.lean:17-22]()

## Parser and Syntax

The Parser system transforms raw text into a `Syntax` tree. This is an extensible system where new syntax rules can be added dynamically. For details, see [Parser and Syntax](#2.1).

Sources: [src/Init/Prelude.lean:20-22]()

## Expression System and Kernel

The `Expr` type serves as Lean's core internal representation for all terms, types, and proofs. It provides a kernel-compatible representation that the type checker and other core systems operate on.

```mermaid
graph TD
    subgraph "Expr Constructors [src/Lean/Expr.lean]"
        BVar["bvar<br/>de Bruijn indices"]
        FVar["fvar<br/>free variables"]
        MVar["mvar<br/>metavariables"]
        Sort["sort<br/>Type, Prop"]
        Const["const<br/>constants"]
        App["app<br/>function application"]
        Lam["lam<br/>lambda abstraction"]
        ForallE["forallE<br/>dependent products"]
        LetE["letE<br/>let expressions"]
        Lit["lit<br/>literals"]
        MData["mdata<br/>metadata"]
        Proj["proj<br/>projections"]
    end
    
    subgraph "Supporting Types"
        Literal["Literal<br/>natVal, strVal"]
        BinderInfo["BinderInfo<br/>implicit/explicit"]
        Level["Level<br/>universe levels"]
        Name["Name<br/>hierarchical names"]
    end
    
    Expr --> BVar
    Expr --> FVar
    Expr --> MVar
    Expr --> Sort
    Expr --> Const
    Expr --> App
    Expr --> Lam
    Expr --> ForallE
    Expr --> LetE
    Expr --> Lit
    Expr --> MData
    Expr --> Proj
    
    Sort --> Level
    Const --> Level
    Const --> Name
    Lam --> BinderInfo
    ForallE --> BinderInfo
    Lit --> Literal
```

**Expression Type Hierarchy**

The expression system provides constant-time queries for important properties through cached data in `Expr.Data` [src/Lean/Expr.lean:132-160]():
- `hasFVar`, `hasExprMVar`, `hasLevelMVar` - containment checks.
- `looseBVarRange` - scope analysis for bound variables.
- `approxDepth` - structural depth for optimization.

For details, see [Expression System and Kernel](#2.2).

Sources: [src/Lean/Expr.lean:17-80](), [src/Lean/Expr.lean:132-160](), [src/Lean/Expr.lean:201-220]()

## Elaboration Pipeline

The elaboration system transforms surface syntax into well-typed expressions through bidirectional type checking. It handles implicit arguments, metavariable inference, and complex language constructs. For details, see [Elaboration Pipeline](#2.3).

Sources: [src/Lean/Meta/LitValues.lean:11-21]()

## Pretty Printer and Delaboration

The pretty printer (delaborator) converts internal `Expr` representations back to readable `Syntax`, serving as the inverse of elaboration. It uses the `DelabM` monad to manage formatting options and sub-expression tracking. For details, see [Pretty Printer and Delaboration](#2.4).

Sources: [src/Lean/Data/Name.lean:206-210]()

## Incremental Compilation

Lean 4 supports incremental elaboration to enable efficient interactive development. It uses a snapshot system to reuse results from previous elaboration runs when a file is edited. For details, see [Incremental Compilation](#2.5).

Sources: [src/Lean/Expr.lean:119-130]()

## Built-in Literal Support

The Core Language System includes specialized functions for recognizing and evaluating literal values (simprocs). These allow the system to treat complex encoded terms (like `OfNat.ofNat`) as primitive values during simplification and reduction.

| Literal Type | Recognition Function | Code Pointer |
| :--- | :--- | :--- |
| **Natural** | `getNatValue?` | [src/Lean/Meta/LitValues.lean:38-43]() |
| **Integer** | `getIntValue?` | [src/Lean/Meta/LitValues.lean:46-51]() |
| **String** | `getStringValue?` | [src/Lean/Meta/LitValues.lean:79-82]() |
| **BitVector** | `getBitVecValue?` | [src/Lean/Meta/LitValues.lean:99-112]() |
| **Float** | `getFloatValue?` | [src/Lean/Meta/LitValues.lean:156-161]() |

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserVal["User Literal<br/>'42' or 'true'"]
    end

    subgraph "Code Entity Space"
        LitVal["Lean.Literal<br/>(src/Lean/Expr.lean)"]
        GetVal["Lean.Meta.getNatValue?<br/>(src/Lean/Meta/LitValues.lean)"]
        ExprLit["Lean.Expr.lit<br/>(src/Lean/Expr.lean)"]
    end

    UserVal --> LitVal
    LitVal --> ExprLit
    ExprLit --> GetVal
```

**Literal Processing: From User Input to Meta-level Recognition**

Sources: [src/Lean/Meta/LitValues.lean:23-177](), [src/Lean/Expr.lean:17-23]()

---

