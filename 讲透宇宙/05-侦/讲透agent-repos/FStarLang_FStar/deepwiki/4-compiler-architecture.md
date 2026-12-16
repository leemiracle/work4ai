<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 4 Compiler Architecture · fetched 2026-11-19 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/basic/FStarC.Find.fst](src/basic/FStarC.Find.fst)
- [src/basic/FStarC.Find.fsti](src/basic/FStarC.Find.fsti)
- [src/basic/FStarC.Options.fst](src/basic/FStarC.Options.fst)
- [src/basic/FStarC.Options.fsti](src/basic/FStarC.Options.fsti)
- [src/fstar/FStarC.CheckedFiles.fst](src/fstar/FStarC.CheckedFiles.fst)
- [src/fstar/FStarC.CheckedFiles.fsti](src/fstar/FStarC.CheckedFiles.fsti)
- [src/fstar/FStarC.Main.fst](src/fstar/FStarC.Main.fst)
- [src/fstar/FStarC.Universal.fst](src/fstar/FStarC.Universal.fst)
- [src/fstar/FStarC.Universal.fsti](src/fstar/FStarC.Universal.fsti)
- [src/interactive/FStarC.Interactive.CompletionTable.fst](src/interactive/FStarC.Interactive.CompletionTable.fst)
- [src/interactive/FStarC.Interactive.CompletionTable.fsti](src/interactive/FStarC.Interactive.CompletionTable.fsti)
- [src/interactive/FStarC.Interactive.Ide.Types.fst](src/interactive/FStarC.Interactive.Ide.Types.fst)
- [src/interactive/FStarC.Interactive.Ide.Types.fsti](src/interactive/FStarC.Interactive.Ide.Types.fsti)
- [src/interactive/FStarC.Interactive.Ide.fst](src/interactive/FStarC.Interactive.Ide.fst)
- [src/interactive/FStarC.Interactive.Incremental.fst](src/interactive/FStarC.Interactive.Incremental.fst)
- [src/interactive/FStarC.Interactive.Incremental.fsti](src/interactive/FStarC.Interactive.Incremental.fsti)
- [src/interactive/FStarC.Interactive.PushHelper.fst](src/interactive/FStarC.Interactive.PushHelper.fst)
- [src/interactive/FStarC.Interactive.PushHelper.fsti](src/interactive/FStarC.Interactive.PushHelper.fsti)
- [src/parser/FStarC.Parser.Dep.fst](src/parser/FStarC.Parser.Dep.fst)
- [src/parser/FStarC.Parser.Dep.fsti](src/parser/FStarC.Parser.Dep.fsti)
- [src/smtencoding/FStarC.SMTEncoding.Encode.fsti](src/smtencoding/FStarC.SMTEncoding.Encode.fsti)
- [src/syntax/FStarC.Syntax.Syntax.fst](src/syntax/FStarC.Syntax.Syntax.fst)
- [src/syntax/FStarC.Syntax.Syntax.fsti](src/syntax/FStarC.Syntax.Syntax.fsti)
- [src/syntax/FStarC.Syntax.Util.fst](src/syntax/FStarC.Syntax.Util.fst)
- [src/syntax/FStarC.Syntax.Util.fsti](src/syntax/FStarC.Syntax.Util.fsti)
- [src/syntax/FStarC.Syntax.VisitM.fst](src/syntax/FStarC.Syntax.VisitM.fst)
- [src/typechecker/FStarC.TypeChecker.Core.fst](src/typechecker/FStarC.TypeChecker.Core.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fst](src/typechecker/FStarC.TypeChecker.Env.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fsti](src/typechecker/FStarC.TypeChecker.Env.fsti)
- [src/typechecker/FStarC.TypeChecker.Generalize.fst](src/typechecker/FStarC.TypeChecker.Generalize.fst)
- [src/typechecker/FStarC.TypeChecker.NBE.fst](src/typechecker/FStarC.TypeChecker.NBE.fst)
- [src/typechecker/FStarC.TypeChecker.Normalize.fst](src/typechecker/FStarC.TypeChecker.Normalize.fst)
- [src/typechecker/FStarC.TypeChecker.Rel.fst](src/typechecker/FStarC.TypeChecker.Rel.fst)
- [src/typechecker/FStarC.TypeChecker.TcTerm.fst](src/typechecker/FStarC.TypeChecker.TcTerm.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fst](src/typechecker/FStarC.TypeChecker.Util.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fsti](src/typechecker/FStarC.TypeChecker.Util.fsti)
- [tests/bug-reports/closed/BugRecordPoly.fst](tests/bug-reports/closed/BugRecordPoly.fst)
- [ulib/Prims.fst](ulib/Prims.fst)

</details>



## Purpose and Scope

This document provides a high-level overview of the `FStarC` compiler architecture, tracing the compilation pipeline from raw source text (`.fst` or `.fsti`) through dependency analysis, parsing, desugaring, typechecking, unification, normalization, and SMT encoding or code extraction. 

As a **parent page**, this overview summarizes each phase and links to dedicated child pages for deep technical details:
- **Driver, Options, and Dependency Analysis:** See [Driver, Options, and Dependency Analysis](#4.1)
- **Parsing, Desugaring, and Pretty-Printing:** See [Parsing, Desugaring, and Pretty-Printing](#4.2)
- **Typechecking, Unification, and Normalization:** See [Typechecking, Unification, and Normalization](#4.3)
- **SMT Encoding and Solver Interaction:** See [SMT Encoding and Solver Interaction](#4.4)
- **Compiler Infrastructure and Diagnostics:** See [Compiler Infrastructure and Diagnostics](#4.5)

---

## Compiler Pipeline Overview

The compiler pipeline coordinates option management, dependency graphs, syntactic transformations, core type inference, and external solver calls via `FStarC.Main` [src/fstar/FStarC.Main.fst:16-177]() and `FStarC.Universal` [src/fstar/FStarC.Universal.fst:18-163]().

```mermaid
graph TB
    Source["SourceText<br/>\".fst\" or \".fsti\""]
    
    subgraph "Driver & Frontend"
        Main["FStarC.Main<br/>Entrypoint & Dispatch"]
        Dep["FStarC.Parser.Dep<br/>Dependency Analysis"]
        Parse["Parser.Driver<br/>Lexer & Menhir Parser"]
    end
    
    subgraph "Desugaring"
        DsEnv["FStarC.Syntax.DsEnv<br/>Environment"]
        ToSyntax["FStarC.ToSyntax.ToSyntax<br/>AST to Syntax"]
    end
    
    subgraph "Typechecking & Core"
        Universal["FStarC.Universal<br/>Batch Typechecker"]
        TcTerm["FStarC.TypeChecker.TcTerm<br/>Bidirectional Checking"]
        Rel["FStarC.TypeChecker.Rel<br/>Unification & Subtyping"]
        Norm["FStarC.TypeChecker.Normalize<br/>KN Machine & NBE"]
    end
    
    subgraph "Solver & Extraction"
        SMT["FStarC.SMTEncoding.Encode<br/>Z3 SMT Translation"]
        Custard["Custard<br/>Extraction Pipeline"]
    end
    
    Source --> Main
    Main --> Dep
    Dep --> Parse
    Parse --> ToSyntax
    ToSyntax --> DsEnv
    DsEnv --> Universal
    Universal --> TcTerm
    TcTerm --> Rel
    TcTerm --> Norm
    Universal --> SMT
    Universal --> Custard
```

**Sources:** [src/fstar/FStarC.Main.fst:16-177](), [src/fstar/FStarC.Universal.fst:18-163](), [src/parser/FStarC.Parser.Dep.fst:18-25]()

---

## 4.1 Driver, Options, and Dependency Analysis

The compiler driver (`FStarC.Main`) handles command-line argument parsing [src/fstar/FStarC.Main.fst:50-53](), signal handling, and pipeline dispatch. Options management (`FStarC.Options`) maintains a transactional option stack supporting `#push-options` and `#pop-options` pragmas as well as interactive backtracking [src/basic/FStarC.Options.fst:66-164]().

Dependency analysis (`FStarC.Parser.Dep`) scans module declarations, open statements, and file system maps to build directed acyclic dependence graphs [src/parser/FStarC.Parser.Dep.fst:18-25](). Checked-file caching (`FStarC.CheckedFiles`) stores parsing metadata and typechecking results to avoid redundant work across incremental builds [src/fstar/FStarC.CheckedFiles.fst:38-90]().

For detailed information on dispatch logic, path resolution (`Find`), and batch-mode typechecking (`Universal`), see [Driver, Options, and Dependency Analysis](#4.1).

**Sources:** [src/fstar/FStarC.Main.fst:16-177](), [src/basic/FStarC.Options.fst:66-164](), [src/parser/FStarC.Parser.Dep.fst:18-25](), [src/fstar/FStarC.CheckedFiles.fst:38-90]()

---

## 4.2 Parsing, Desugaring, and Pretty-Printing

Lexical analysis uses `sedlex` alongside Menhir-generated grammar parsers to build untyped Abstract Syntax Trees (`FStarC.Parser.AST`). Desugaring (`FStarC.ToSyntax.ToSyntax`) resolves long identifiers against scoped environments (`FStarC.Syntax.DsEnv`) and transforms AST nodes into the internal core `FStarC.Syntax.Syntax` representation. 

This phase also handles pretty-printing (`ToDocument`), well-known symbol registries (`FStarC.Parser.Const`), and syntax extension hooks.

For detailed information on lexing, desugaring rules, and syntax structures, see [Parsing, Desugaring, and Pretty-Printing](#4.2).

**Sources:** [src/syntax/FStarC.Syntax.DsEnv.fst:1-170](), [src/fstar/FStarC.Universal.fst:123-132]()

---

## 4.3 Typechecking, Unification, and Normalization

The core typechecking engine (`FStarC.TypeChecker.Tc`, `TcTerm`, `TcInductive`) implements bidirectional type inference and checking. Subtyping and higher-order unification are managed by a constraint-solving worklist algorithm (`FStarC.TypeChecker.Rel`) [src/typechecker/FStarC.TypeChecker.Rel.fst:16-20](), supported by environment management (`Env`) and core caching (`FStarC.TypeChecker.Core`) [src/typechecker/FStarC.TypeChecker.Core.fst:20-83]().

Terms and types are reduced via the Krivine Abstract Machine (KN machine) or Normalization by Evaluation (NBE) in `FStarC.TypeChecker.Normalize` [src/typechecker/FStarC.TypeChecker.Normalize.fst:77-84]().

For detailed information on the type system rules, guards, overload resolution, and normalizer step configuration, see [Typechecking, Unification, and Normalization](#4.3).

**Sources:** [src/typechecker/FStarC.TypeChecker.Core.fst:20-83](), [src/typechecker/FStarC.TypeChecker.Normalize.fst:77-84](), [src/typechecker/FStarC.TypeChecker.Rel.fst:16-20](), [src/typechecker/FStarC.TypeChecker.TcTerm.fst:1-40]()

---

## 4.4 SMT Encoding and Solver Interaction

Verified pure and ghost terms, along with accumulated verification condition guards, are translated into SMT-LIB syntax by `FStarC.SMTEncoding.Encode`. The solver subsystem manages Z3 process communication, context pruning, relational hints, and query statistics.

For detailed information on term encoding strategies, boxing/unboxing, and solver interaction, see [SMT Encoding and Solver Interaction](#4.4).

**Sources:** [src/fstar/FStarC.Universal.fst:40-45]()

---

## 4.5 Compiler Infrastructure and Diagnostics

Shared infrastructure provides core utilities (`FStarC.Util`), position ranges, debug flag registries, data structures (`src/data`), typeclass abstractions (`src/class`), and issue reporting. 

For detailed information on utility modules, error code formatting, and plugin loading mechanisms, see [Compiler Infrastructure and Diagnostics](#4.5).

**Sources:** [src/basic/FStarC.Options.fst:16-40](), [src/fstar/FStarC.Main.fst:81-118]()

---

