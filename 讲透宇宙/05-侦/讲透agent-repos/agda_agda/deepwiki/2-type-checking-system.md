<!-- source: DeepWiki mcp.deepwiki.com · repo agda/agda · page 2 Type Checking System · fetched 2026-11-19 -->

# Type Checking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/full/Agda/Interaction/BasicOps.hs](src/full/Agda/Interaction/BasicOps.hs)
- [src/full/Agda/Interaction/Highlighting/FromAbstract.hs](src/full/Agda/Interaction/Highlighting/FromAbstract.hs)
- [src/full/Agda/Interaction/Options/Errors.hs](src/full/Agda/Interaction/Options/Errors.hs)
- [src/full/Agda/Syntax/Abstract.hs](src/full/Agda/Syntax/Abstract.hs)
- [src/full/Agda/Syntax/Abstract/Views.hs](src/full/Agda/Syntax/Abstract/Views.hs)
- [src/full/Agda/Syntax/Concrete.hs](src/full/Agda/Syntax/Concrete.hs)
- [src/full/Agda/Syntax/Concrete/Definitions.hs](src/full/Agda/Syntax/Concrete/Definitions.hs)
- [src/full/Agda/Syntax/Concrete/Generic.hs](src/full/Agda/Syntax/Concrete/Generic.hs)
- [src/full/Agda/Syntax/Concrete/Pretty.hs](src/full/Agda/Syntax/Concrete/Pretty.hs)
- [src/full/Agda/Syntax/Internal.hs](src/full/Agda/Syntax/Internal.hs)
- [src/full/Agda/Syntax/Internal/Names.hs](src/full/Agda/Syntax/Internal/Names.hs)
- [src/full/Agda/Syntax/Parser/Lexer.x](src/full/Agda/Syntax/Parser/Lexer.x)
- [src/full/Agda/Syntax/Parser/Parser.y](src/full/Agda/Syntax/Parser/Parser.y)
- [src/full/Agda/Syntax/Parser/Tokens.hs](src/full/Agda/Syntax/Parser/Tokens.hs)
- [src/full/Agda/Syntax/Translation/AbstractToConcrete.hs](src/full/Agda/Syntax/Translation/AbstractToConcrete.hs)
- [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs](src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs)
- [src/full/Agda/Syntax/Translation/InternalToAbstract.hs](src/full/Agda/Syntax/Translation/InternalToAbstract.hs)
- [src/full/Agda/TypeChecking/Constraints.hs](src/full/Agda/TypeChecking/Constraints.hs)
- [src/full/Agda/TypeChecking/Conversion.hs](src/full/Agda/TypeChecking/Conversion.hs)
- [src/full/Agda/TypeChecking/Errors.hs](src/full/Agda/TypeChecking/Errors.hs)
- [src/full/Agda/TypeChecking/Errors/Names.hs](src/full/Agda/TypeChecking/Errors/Names.hs)
- [src/full/Agda/TypeChecking/InstanceArguments.hs](src/full/Agda/TypeChecking/InstanceArguments.hs)
- [src/full/Agda/TypeChecking/MetaVars.hs](src/full/Agda/TypeChecking/MetaVars.hs)
- [src/full/Agda/TypeChecking/MetaVars/Mention.hs](src/full/Agda/TypeChecking/MetaVars/Mention.hs)
- [src/full/Agda/TypeChecking/MetaVars/Occurs.hs](src/full/Agda/TypeChecking/MetaVars/Occurs.hs)
- [src/full/Agda/TypeChecking/Monad/Base.hs](src/full/Agda/TypeChecking/Monad/Base.hs)
- [src/full/Agda/TypeChecking/Monad/Constraints.hs](src/full/Agda/TypeChecking/Monad/Constraints.hs)
- [src/full/Agda/TypeChecking/Monad/MetaVars.hs](src/full/Agda/TypeChecking/Monad/MetaVars.hs)
- [src/full/Agda/TypeChecking/Monad/Signature.hs](src/full/Agda/TypeChecking/Monad/Signature.hs)
- [src/full/Agda/TypeChecking/Monad/SizedTypes.hs](src/full/Agda/TypeChecking/Monad/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Pretty.hs](src/full/Agda/TypeChecking/Pretty.hs)
- [src/full/Agda/TypeChecking/Reduce.hs](src/full/Agda/TypeChecking/Reduce.hs)
- [src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs](src/full/Agda/TypeChecking/Rules/Builtin/Coinduction.hs)
- [src/full/Agda/TypeChecking/Rules/Data.hs](src/full/Agda/TypeChecking/Rules/Data.hs)
- [src/full/Agda/TypeChecking/Rules/Decl.hs](src/full/Agda/TypeChecking/Rules/Decl.hs)
- [src/full/Agda/TypeChecking/Rules/Def.hs](src/full/Agda/TypeChecking/Rules/Def.hs)
- [src/full/Agda/TypeChecking/Rules/LHS.hs](src/full/Agda/TypeChecking/Rules/LHS.hs)
- [src/full/Agda/TypeChecking/Rules/Record.hs](src/full/Agda/TypeChecking/Rules/Record.hs)
- [src/full/Agda/TypeChecking/Rules/Term.hs](src/full/Agda/TypeChecking/Rules/Term.hs)
- [src/full/Agda/TypeChecking/Serialise.hs](src/full/Agda/TypeChecking/Serialise.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs](src/full/Agda/TypeChecking/Serialise/Instances/Internal.hs)
- [src/full/Agda/TypeChecking/SizedTypes.hs](src/full/Agda/TypeChecking/SizedTypes.hs)
- [src/full/Agda/TypeChecking/Substitute.hs](src/full/Agda/TypeChecking/Substitute.hs)
- [src/full/Agda/TypeChecking/With.hs](src/full/Agda/TypeChecking/With.hs)
- [test/test-suite-covers-errors.sh](test/test-suite-covers-errors.sh)

</details>



This page provides a high-level overview of Agda's type checking pipeline, describing how source code flows from parsing through scope checking, type checking, and into internal representation, and how the major type-checking components interact.

For deeper documentation of specific subsystems, see:
- [Type Checking Monad](#2.1) — Document the `TCM` in detail: `TCState`, `TCEnv`, `SessionState`, `PersistentTCState`, and monadic infrastructure.
- [Syntax Translation Pipeline](#2.2) — Describe multi-stage translation: `ToAbstract`, `checkDecls`, `InternalToAbstract`, and `AbstractToConcrete`.
- [Scope Resolution and Operators](#2.3) — Document scope management: `Scope`, `ScopeInfo`, `ScopeM`, name resolution, and mixfix operator parsing.
- [Term Reduction and Normalization](#2.4) — Document reduction mechanisms: WHNF, full normalization, `ReduceM`, metavariables, and `Blocked`.
- [Pattern Matching and Coverage Checking](#2.5) — Document pattern matching and coverage: `coverageCheck`, `SplitTree`, `SplitClause`, and dependent unification.
- [Record Types](#2.6) — Document record handling: `isRecord`, `isRecordType`, eta-expansion/contraction, and projection types.
- [Context Management](#2.7) — Document context handling: `MonadAddContext`, checkpoints, module checkpoints, and `underAbstraction`.
- [Internal Type Checking and Term Abstraction](#2.8) — Document bidirectional internal type checker: `CheckInternal`, `Action`, `checkType`, and `infer`.
- [Variable Generalization](#2.9) — Document variable generalization: `generalizeType`, `generalizeTelescope`, and substitution construction.
- [Cubical Type Theory](#2.10) — Document Cubical Agda primitives: `primTransp`, `primHComp`, Kan operations, and `NamesT`.
- [Metavariables, Constraints, and Instance Search](#2.11) — Document conversion checking, metavariables, constraint solver, instance search, and reflection.
- [Sorts, Levels, Modalities, and Sized Types](#2.12) — Document sort systems, universe levels, modality handling, and sized-types constraint solver.

---

## Syntax Layers and Translation Flow

Agda maintains three primary syntax representations as source code moves through the pipeline:
1. **Concrete Syntax** (`Agda.Syntax.Concrete`): The raw parsed AST, including surface syntax and raw operator applications.
2. **Abstract Syntax** (`Agda.Syntax.Abstract`): Desugared and scope-resolved syntax where names are qualified with unique identifiers and operator precedences are resolved.
3. **Internal Syntax** (`Agda.Syntax.Internal`): The dependently typed core language using De Bruijn indices, explicit substitutions, and metavariables (`MetaV`).

**Title: Type Checking Pipeline — Stages to Code Entities**

```mermaid
flowchart TD
  src["Source .agda file"]
  parser["Syntax.Parser.Parser\nmoduleParser / exprParser"]
  conc["Syntax.Concrete\nC.Declaration / C.Expr"]
  nice["Syntax.Concrete.Definitions\nniceDecls / NiceDeclaration"]
  c2a["Syntax.Translation.ConcreteToAbstract\nToAbstract typeclass / ScopeM"]
  abst["Syntax.Abstract\nA.Declaration / A.Expr"]
  decl["TypeChecking.Rules.Decl\ncheckDecls / checkDecl / checkDeclCached"]
  fundef["TypeChecking.Rules.Def\ncheckFunDef / checkFunDef'"]
  termrule["TypeChecking.Rules.Term\ncheckExpr / isType_"]
  intern["Syntax.Internal\nTerm / Type / Sort / Clause"]
  sig["TypeChecking.Monad.Signature\naddConstant / Signature"]

  src --> parser
  parser --> conc
  conc --> nice
  nice --> c2a
  c2a --> abst
  abst --> decl
  decl --> fundef
  decl --> termrule
  fundef --> termrule
  termrule --> intern
  intern --> sig
```

Sources: [src/full/Agda/Syntax/Concrete.hs:1-50](), [src/full/Agda/Syntax/Abstract.hs:1-50](), [src/full/Agda/Syntax/Internal.hs:1-60](), [src/full/Agda/Syntax/Concrete/Definitions.hs:1-50](), [src/full/Agda/Syntax/Translation/ConcreteToAbstract.hs:6-15](), [src/full/Agda/TypeChecking/Rules/Decl.hs:141-144](), [src/full/Agda/TypeChecking/Rules/Def.hs:89-126](), [src/full/Agda/TypeChecking/Rules/Term.hs:100-113](), [src/full/Agda/TypeChecking/Monad/Signature.hs:157-187]()

---

## Overview of Major Subsystems

### Type Checking Monad
All type-checking operations execute within the Type Checking Monad (`TCM`), which bundles state (`TCState`), read-only environment (`TCEnv`), and error handling (`MonadError TCErr`) [src/full/Agda/TypeChecking/Monad/Base.hs:174-177](). For details, see [Type Checking Monad](#2.1).

Sources: [src/full/Agda/TypeChecking/Monad/Base.hs:174-177]()

### Syntax Translation Pipeline
Source code progresses from concrete text through Alex/Happy parsing, nicification, concrete-to-abstract translation (`ToAbstract`), and abstract-to-internal checking (`checkDecl`) [src/full/Agda/TypeChecking/Rules/Decl.hs:141-148](). The `InternalToAbstract` class is used for reifying internal syntax back to abstract syntax for display purposes [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-177](). For details, see [Syntax Translation Pipeline](#2.2).

Sources: [src/full/Agda/TypeChecking/Rules/Decl.hs:141-148](), [src/full/Agda/Syntax/Translation/InternalToAbstract.hs:168-177]()

### Scope Resolution and Operators
Name resolution, module copying, import directives, and mixfix operator parsing are managed via `ScopeInfo` and the `ScopeM` monad. For details, see [Scope Resolution and Operators](#2.3).

Sources: [src/full/Agda/Syntax/Scope/Base.hs:1-50]()

### Term Reduction and Normalization
Terms are evaluated to weak-head normal form (WHNF) or fully normalized using `ReduceM` while handling metavariable instantiations and blocking conditions (`Blocked`). The `applyTermE` function in `Agda.TypeChecking.Substitute` is central to applying eliminations and reducing terms [src/full/Agda/TypeChecking/Substitute.hs:67-94](). For details, see [Term Reduction and Normalization](#2.4).

Sources: [src/full/Agda/TypeChecking/Substitute.hs:67-94]()

### Pattern Matching and Coverage Checking
Function definitions defined by pattern matching undergo coverage checking (`coverageCheck`), unification of dependent indices (`unifyIndices`), and left-hand side checking (`checkLeftHandSide`) [src/full/Agda/TypeChecking/Rules/LHS.hs:5-13](). The `LHSContext` record holds read-only state for the LHS checker [src/full/Agda/TypeChecking/Rules/LHS.hs:108-112](). For details, see [Pattern Matching and Coverage Checking](#2.5).

Sources: [src/full/Agda/TypeChecking/Rules/LHS.hs:5-13](), [src/full/Agda/TypeChecking/Rules/LHS.hs:108-112]()

### Record Types
Record definitions manage projections, eta-expansion and contraction, singleton record detection, and projection patterns. The `canProject` function in `Agda.TypeChecking.Substitute` is used to retrieve fields from record or constructed values [src/full/Agda/TypeChecking/Substitute.hs:106-121](). For details, see [Record Types](#2.6).

Sources: [src/full/Agda/TypeChecking/Substitute.hs:106-121]()

### Context Management
Local variables, variable bindings, and typing contexts are manipulated via `MonadAddContext` and checkpoint mechanisms for saving and restoring state. For details, see [Context Management](#2.7).

Sources: [src/full/Agda/TypeChecking/Monad/Context.hs:1-50]()

### Internal Type Checking and Term Abstraction
The internal bidirectional type checker (`CheckInternal`) verifies terms directly in internal syntax, supporting rewrite and inspect idioms. The `isType_` function in `Agda.TypeChecking.Rules.Term` is a key entry point for checking if an expression is a type [src/full/Agda/TypeChecking/Rules/Term.hs:112-138](). For details, see [Internal Type Checking and Term Abstraction](#2.8).

Sources: [src/full/Agda/TypeChecking/Rules/Term.hs:112-138]()

### Variable Generalization
Automatic generalization of free variables in declarations is performed via `generalizeType` and `generalizeTelescope`. For details, see [Variable Generalization](#2.9).

Sources: [src/full/Agda/TypeChecking/Generalize.hs:1-50]()

### Cubical Type Theory
Cubical Agda primitive operations like `primTransp`, `primHComp`, and Path types are implemented with context-aware term construction in the `NamesT` monad. For details, see [Cubical Type Theory](#2.10).

Sources: [src/full/Agda/TypeChecking/Primitive/Cubical.hs:1-50]()

### Metavariables, Constraints, and Instance Search
Unsolved holes are represented as metavariables managed by `MonadMetaSolver` [src/full/Agda/TypeChecking/MetaVars.hs:73-104](). The constraint solver handles equality checking (`compareTerm`) [src/full/Agda/TypeChecking/Conversion.hs:141-145]() and instance argument resolution. The `assignTerm` function is crucial for instantiating metavariables [src/full/Agda/TypeChecking/MetaVars.hs:153-156](). For details, see [Metavariables, Constraints, and Instance Search](#2.11).

Sources: [src/full/Agda/TypeChecking/MetaVars.hs:73-104](), [src/full/Agda/TypeChecking/Conversion.hs:141-145](), [src/full/Agda/TypeChecking/MetaVars.hs:153-156]()

### Sorts, Levels, Modalities, and Sized Types
Universe polymorphism, level arithmetic, relevance/modality tracking, and sized types constraints are processed across dedicated checking modules. The `setHardCompileTimeModeIfErased` function in `Agda.TypeChecking.Monad.Signature` demonstrates how modalities influence type checking behavior [src/full/Agda/TypeChecking/Monad/Signature.hs:91-100](). For details, see [Sorts, Levels, Modalities, and Sized Types](#2.12).

Sources: [src/full/Agda/TypeChecking/Sort.hs:1-50](), [src/full/Agda/TypeChecking/Monad/Signature.hs:91-100]()

---

