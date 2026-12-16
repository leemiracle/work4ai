<!-- source: DeepWiki mcp.deepwiki.com · repo FStarLang/FStar · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.scripts/bin-install.sh](.scripts/bin-install.sh)
- [.scripts/make_fstar_version.sh](.scripts/make_fstar_version.sh)
- [.scripts/mk-package.sh](.scripts/mk-package.sh)
- [.scripts/src-install.sh](.scripts/src-install.sh)
- [Makefile](Makefile)
- [doc/ref/cherry.md](doc/ref/cherry.md)
- [doc/ref/custard.md](doc/ref/custard.md)
- [mk/generic-0.mk](mk/generic-0.mk)
- [mk/generic-1.mk](mk/generic-1.mk)
- [mk/src_package_mk.mk](mk/src_package_mk.mk)
- [mk/stage.mk](mk/stage.mk)
- [mk/tests-1.mk](mk/tests-1.mk)
- [mk/tests-2.mk](mk/tests-2.mk)
- [pulse/mk/generic.mk](pulse/mk/generic.mk)
- [pulse/src/checker/Pulse.Checker.Abs.fst](pulse/src/checker/Pulse.Checker.Abs.fst)
- [pulse/src/checker/Pulse.Checker.Admit.fst](pulse/src/checker/Pulse.Checker.Admit.fst)
- [pulse/src/checker/Pulse.Checker.AssertWithBinders.fst](pulse/src/checker/Pulse.Checker.AssertWithBinders.fst)
- [pulse/src/checker/Pulse.Checker.Base.fst](pulse/src/checker/Pulse.Checker.Base.fst)
- [pulse/src/checker/Pulse.Checker.Base.fsti](pulse/src/checker/Pulse.Checker.Base.fsti)
- [pulse/src/checker/Pulse.Checker.Bind.fst](pulse/src/checker/Pulse.Checker.Bind.fst)
- [pulse/src/checker/Pulse.Checker.Exists.fst](pulse/src/checker/Pulse.Checker.Exists.fst)
- [pulse/src/checker/Pulse.Checker.If.fst](pulse/src/checker/Pulse.Checker.If.fst)
- [pulse/src/checker/Pulse.Checker.IntroPure.fst](pulse/src/checker/Pulse.Checker.IntroPure.fst)
- [pulse/src/checker/Pulse.Checker.Match.fst](pulse/src/checker/Pulse.Checker.Match.fst)
- [pulse/src/checker/Pulse.Checker.Prover.fst](pulse/src/checker/Pulse.Checker.Prover.fst)
- [pulse/src/checker/Pulse.Checker.Pure.fst](pulse/src/checker/Pulse.Checker.Pure.fst)
- [pulse/src/checker/Pulse.Checker.Pure.fsti](pulse/src/checker/Pulse.Checker.Pure.fsti)
- [pulse/src/checker/Pulse.Checker.Return.fst](pulse/src/checker/Pulse.Checker.Return.fst)
- [pulse/src/checker/Pulse.Checker.Rewrite.fst](pulse/src/checker/Pulse.Checker.Rewrite.fst)
- [pulse/src/checker/Pulse.Checker.While.fst](pulse/src/checker/Pulse.Checker.While.fst)
- [pulse/src/checker/Pulse.Checker.WithLocal.fst](pulse/src/checker/Pulse.Checker.WithLocal.fst)
- [pulse/src/checker/Pulse.Checker.WithLocalArray.fst](pulse/src/checker/Pulse.Checker.WithLocalArray.fst)
- [pulse/src/checker/Pulse.Checker.fst](pulse/src/checker/Pulse.Checker.fst)
- [pulse/src/checker/Pulse.JoinComp.fst](pulse/src/checker/Pulse.JoinComp.fst)
- [pulse/src/checker/Pulse.JoinComp.fsti](pulse/src/checker/Pulse.JoinComp.fsti)
- [pulse/src/checker/Pulse.Typing.Combinators.fst](pulse/src/checker/Pulse.Typing.Combinators.fst)
- [pulse/src/checker/Pulse.Typing.Combinators.fsti](pulse/src/checker/Pulse.Typing.Combinators.fsti)
- [pulse/test/JoinBranchPost.fst](pulse/test/JoinBranchPost.fst)
- [pulse/test/JoinPostSuite.fst](pulse/test/JoinPostSuite.fst)
- [src/custard/FStarC.Custard.Builtins.fst](src/custard/FStarC.Custard.Builtins.fst)
- [src/custard/FStarC.Custard.Cherry.fst](src/custard/FStarC.Custard.Cherry.fst)
- [src/custard/FStarC.Custard.Driver.fst](src/custard/FStarC.Custard.Driver.fst)
- [src/custard/FStarC.Custard.Extract.fst](src/custard/FStarC.Custard.Extract.fst)
- [src/custard/FStarC.Custard.Mono.fst](src/custard/FStarC.Custard.Mono.fst)
- [src/custard/FStarC.Custard.Mono.fsti](src/custard/FStarC.Custard.Mono.fsti)
- [src/custard/FStarC.Custard.PrintC.fst](src/custard/FStarC.Custard.PrintC.fst)
- [src/custard/FStarC.Custard.PrintKrml.fst](src/custard/FStarC.Custard.PrintKrml.fst)
- [src/custard/FStarC.Custard.PrintOCaml.fst](src/custard/FStarC.Custard.PrintOCaml.fst)
- [src/custard/FStarC.Custard.Simplify.fst](src/custard/FStarC.Custard.Simplify.fst)
- [src/custard/FStarC.Custard.Syntax.fst](src/custard/FStarC.Custard.Syntax.fst)
- [src/custard/FStarC.Custard.Syntax.fsti](src/custard/FStarC.Custard.Syntax.fsti)
- [src/syntax/FStarC.Syntax.Syntax.fst](src/syntax/FStarC.Syntax.Syntax.fst)
- [src/syntax/FStarC.Syntax.Syntax.fsti](src/syntax/FStarC.Syntax.Syntax.fsti)
- [src/syntax/FStarC.Syntax.Util.fst](src/syntax/FStarC.Syntax.Util.fst)
- [src/syntax/FStarC.Syntax.Util.fsti](src/syntax/FStarC.Syntax.Util.fsti)
- [src/syntax/FStarC.Syntax.VisitM.fst](src/syntax/FStarC.Syntax.VisitM.fst)
- [src/typechecker/FStarC.TypeChecker.Core.fst](src/typechecker/FStarC.TypeChecker.Core.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fst](src/typechecker/FStarC.TypeChecker.Env.fst)
- [src/typechecker/FStarC.TypeChecker.Env.fsti](src/typechecker/FStarC.TypeChecker.Env.fsti)
- [src/typechecker/FStarC.TypeChecker.NBE.fst](src/typechecker/FStarC.TypeChecker.NBE.fst)
- [src/typechecker/FStarC.TypeChecker.Normalize.fst](src/typechecker/FStarC.TypeChecker.Normalize.fst)
- [src/typechecker/FStarC.TypeChecker.Rel.fst](src/typechecker/FStarC.TypeChecker.Rel.fst)
- [src/typechecker/FStarC.TypeChecker.TcTerm.fst](src/typechecker/FStarC.TypeChecker.TcTerm.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fst](src/typechecker/FStarC.TypeChecker.Util.fst)
- [src/typechecker/FStarC.TypeChecker.Util.fsti](src/typechecker/FStarC.TypeChecker.Util.fsti)
- [stage1/.gitignore](stage1/.gitignore)
- [stage1/dune/fstar-guts/make_fstar_version.sh](stage1/dune/fstar-guts/make_fstar_version.sh)
- [stage2/.gitignore](stage2/.gitignore)
- [stage2/dune/fstar-guts/make_fstar_version.sh](stage2/dune/fstar-guts/make_fstar_version.sh)
- [tests/bug-reports/closed/BugRecordPoly.fst](tests/bug-reports/closed/BugRecordPoly.fst)
- [tests/custard/CherryEdge.fst](tests/custard/CherryEdge.fst)
- [tests/custard/CherryGuards.fst](tests/custard/CherryGuards.fst)
- [tests/custard/CherryInt.fst](tests/custard/CherryInt.fst)
- [tests/custard/CherryString.fst](tests/custard/CherryString.fst)
- [tests/custard/Makefile](tests/custard/Makefile)
- [tests/custard/pulse/ArrInit.fst](tests/custard/pulse/ArrInit.fst)
- [tests/custard/pulse/Makefile](tests/custard/pulse/Makefile)
- [ulib/c/cherry.c](ulib/c/cherry.c)
- [ulib/c/cherry.h](ulib/c/cherry.h)
- [ulib/fstar.include](ulib/fstar.include)

</details>



## Purpose and Scope

This page provides definitions, architectural contexts, and precise code pointers for codebase-specific terms, jargon, acronyms, and subsystem names across the F* compiler (`FStarC`), its standard library (`ulib`), the Pulse concurrent separation logic DSL (`pulse`), and the Custard/Cherry code generation subsystem (`src/custard/`). 

---

## Compiler Infrastructure and Bootstrap

### stage0, stage1, stage2, stage3
* **Definition:** F*'s multi-stage self-hosting bootstrap pipeline. F* is written in F* and compiled by itself. 
* **Implementation & Flow:**
  - `stage0`: A pre-built, trusted external F* compiler binary (`stage0/out/bin/fstar.exe`) used as the bootstrap root `[Makefile:68]`.
  - `stage1`: Built by extracting and compiling compiler sources using `stage0` (`stage1/dune/_build/default/fstarc-full/fstarc1_full.exe`) `[Makefile:79]`.
  - `stage2`: Built using `stage1` to compile the compiler sources again, verifying self-hosting correctness (`stage2/dune/_build/default/fstarc-full/fstarc2_full.exe`) `[Makefile:81]`.
  - `stage3`: Stage 2 extended with the Pulse subsystem (`stage3/dune/_build/default/fstarc-full/fstarc3_full.exe`) `[Makefile:84]`.
* **Sources:** `Makefile:67-88`, `mk/stage.mk`

### Checked File and Link Unit (`.cui`)
* **Definition:** Serialized binary cache files storing typechecked module interfaces (`.cui`), implementations (`.checked`), and dependency hashes.
* **Implementation & Flow:** When a module `.fst` is typechecked, F* emits a checked file via `FStarC.CheckedFiles` (`[doc/ref/custard.md:72]()`). Subsequent compilation passes load these files via `load_module_from_cache` to bypass re-verification of unchanged dependencies.
* **Sources:** `src/fstar/FStarC.CheckedFiles.fsti`, `doc/ref/custard.md:71-74`

### fly-deps
* **Definition:** Fast, lightweight dependency analysis mode used by the interactive IDE protocol (`src/interactive`) to compute module dependency graphs on the fly without running full batch typechecking.
* **Sources:** `src/parser/FStarC.Parser.Dep.fst`, `src/interactive/`

### Z3 Hints
* **Definition:** Replay records (`.hints`) generated during SMT solver interaction that record successful instantiations and term alignments, enabling deterministic SMT query replay across compiler runs without re-searching proofs.
* **Sources:** `src/smtencoding/`, `src/typechecker/`

---

## Typechecking, Unification, and Normalization

### uvar (Unification Variable)
* **Definition:** A metavariable (`ctx_uvar`) representing an unknown term or type (`Tm_uvar`) that the typechecker infers via subtyping and unification constraints `[src/typechecker/FStarC.TypeChecker.Rel.fst:103-106]()`.
* **Implementation & Flow:** Uvars are managed via unionfind (`FStarC.Syntax.Unionfind`) `[src/typechecker/FStarC.TypeChecker.Rel.fst:54]`. When unification succeeds, the uvar is bound in the unionfind graph. Unconstrained uvars trigger `Error_UnconstrainedUnificationVar` diagnostics `[src/typechecker/FStarC.TypeChecker.Util.fst:94-105]()`.
* **Sources:** `src/syntax/FStarC.Syntax.Syntax.fst`, `src/typechecker/FStarC.TypeChecker.Rel.fst:103-128`

### Worklist
* **Definition:** A queue or set of deferred typing/subtyping obligations (`prob`) or extraction tasks managed during typechecking or whole-program extraction `[src/typechecker/FStarC.TypeChecker.Common.fst]()`.
* **Sources:** `src/typechecker/FStarC.TypeChecker.Rel.fst`, `src/custard/FStarC.Custard.Extract.fst`

### Guard (`guard_t`)
* **Definition:** A record (`guard_t`) accumulated during typechecking that encapsulates deferred subtyping constraints, SMT verification conditions (`imps`), and pattern-matching exhaustiveness obligations `[src/typechecker/FStarC.TypeChecker.Common.fst]()`.
* **Implementation & Flow:** Guards are threaded through `TcTerm.fst` computations and discharged at binder boundaries via `close_guard_implicits` `[src/typechecker/FStarC.TypeChecker.Util.fst:74-92]()`.
* **Sources:** `src/typechecker/FStarC.TypeChecker.Common.fst`, `src/typechecker/FStarC.TypeChecker.Util.fst:74-92`

### NBE (Normalization by Evaluation) and KN Machine
* **Definition:** Semantic normalization engines for F* terms. NBE evaluates terms by interpreting them into an OCaml semantic domain, while the **KN machine** (Krivine normalizer) is an explicit abstract machine (`FStarC.TypeChecker.Normalize`) that performs weak head normal form (WHNF) and strong normalization reductions on syntactic terms.
* **Sources:** `src/typechecker/FStarC.TypeChecker.Normalize.fst`, `src/custard/FStarC.Custard.Extract.fst:92-105`

### Squash (`Prims.squash`)
* **Definition:** A proof-irrelevance type constructor (`squash p`) that encapsulates a proposition `p` into a computation-irrelevant type, erasing its runtime witness `[src/typechecker/FStarC.TypeChecker.TcTerm.fst:79-81]()`.
* **Implementation & Flow:** Syntactically recognized via `is_squash_typ` to avoid expensive whnf unfolding during typechecking `[src/typechecker/FStarC.TypeChecker.TcTerm.fst:79-81]()`.
* **Sources:** `src/typechecker/FStarC.TypeChecker.TcTerm.fst:79-81`, `src/syntax/FStarC.Syntax.Util.fst`

### Dv / Tot / GTot
* **Definition:** F*'s core computational effect hierarchy:
  - `Tot` (Total): Pure, terminating computations.
  - `GTot` (Ghost Total): Total computations whose witness is restricted to compile-time ghost contexts.
  - `Dv` (Divergence): Computations permitted to diverge (non-terminating).
* **Sources:** `src/syntax/FStarC.Syntax.Syntax.fst`, `ulib/Prims.fst`

---

## Extraction and Code Generation

### Custard
* **Definition:** F*'s whole-program, demand-driven, monomorphizing extraction pipeline (`src/custard/`) `[doc/ref/custard.md:1-3]()`.
* **Implementation & Flow:** Starting from user-specified entrypoints (`FStarC.Custard.Driver`), Custard computes dependencies on demand (`FStarC.Custard.Loader`), monomorphizes type classes and polymorphic functions (`FStarC.Custard.Extract`), analyzes representations (`FStarC.Custard.Repr`), simplifies via ANF (`FStarC.Custard.Simplify`), and emits Karamel AST, OCaml, or C code `[doc/ref/custard.md:88-109]`.
* **Sources:** `src/custard/`, `doc/ref/custard.md`

### Cherry
* **Definition:** An extension of Custard providing reference-counted types and a direct-to-C11 compilation backend without requiring an OCaml runtime (`ulib/c/cherry.c`, `doc/ref/cherry.h`) `[doc/ref/cherry.md:1-4]()`.
* **Implementation & Flow:** Cherry performs borrow inference (`borrow inference` pass), inserts reference-counting operations (`cherry_inc`, `cherry_dec`), and handles thread-safe atomic reference counts using Lean-inspired single-threaded/multi-threaded sign bit encoding `[doc/ref/cherry.md:16-25]`.
* **Sources:** `ulib/c/cherry.c`, `ulib/c/cherry.h`, `doc/ref/cherry.md`

### Plugin
* **Definition:** Native OCaml dynamic library modules compiled from F* code and loaded into the compiler (`--load`) to execute user-defined metaprograms and tactics at compile time.
* **Sources:** `src/tactics/`, `Makefile`

### Splice (`%splice[...]`)
* **Definition:** A metaprogramming syntactic construct that executes a tactic or quotation returning an F* syntax tree and splices the resulting AST directly into the compilation stream.
* **Sources:** `src/syntax/`, `src/tactics/`

---

## Pulse Subsystem

### slprop (Separation Logic Proposition)
* **Definition:** Separation logic assertions (`slprop`) in Pulse that describe heap resource ownership, points-to relations, pure constraints (`Pure`), existential quantifiers (`Exists`), and separating conjunctions (`*`) `[pulse/src/checker/Pulse.Checker.Prover.fst:45-51]()`.
* **Sources:** `pulse/src/checker/Pulse.Checker.Prover.fst`, `pulse/src/syntax/Pulse.Syntax.Base.fst`

### PCM (Partial Commutative Monoid)
* **Definition:** The algebraic structure underlying fractional permissions, ghost resources, and shared invariants in Pulse's separation logic memory model.
* **Sources:** `pulse/src/`

### Post Hint
* **Definition:** A heuristic mechanism in the Pulse checker that records postcondition templates to guide branch joining, entailment proofs, and automatic frame inference during st_term verification.
* **Sources:** `pulse/src/checker/`

---

## Architectural Mapping

The following diagram illustrates how natural language domain concepts map to core code entities across the F* compiler repository.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Stage["Compiler Bootstrap Stages"]
        NL_Extraction["Whole-Program Extraction"]
        NL_RefCounts["Reference Counting & C Backend"]
        NL_Types["Unification & Subtyping"]
        NL_SepLogic["Separation Logic Assertions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Makefile["Makefile & mk/stage.mk"]
        CE_Custard["FStarC.Custard.Extract.fst"]
        CE_Cherry["ulib/c/cherry.c & Cherry.fst"]
        CE_Rel["FStarC.TypeChecker.Rel.fst"]
        CE_PulseProver["Pulse.Checker.Prover.fst"]
    end

    NL_Stage -->|"implemented in"| CE_Makefile
    NL_Extraction -->|"drives worklist in"| CE_Custard
    NL_RefCounts -->|"emits runtime in"| CE_Cherry
    NL_Types -->|"solves uvars in"| CE_Rel
    NL_SepLogic -->|"inspects slprops in"| CE_PulseProver
```
*Sources: `Makefile`, `src/custard/FStarC.Custard.Extract.fst`, `ulib/c/cherry.c`, `src/typechecker/FStarC.TypeChecker.Rel.fst`, `pulse/src/checker/Pulse.Checker.Prover.fst`*

---

### Verification and Checker Subsystems

```mermaid
graph TD
    subgraph VerificationConcepts["Verification Concepts"]
        V_Guard["Guard (Deferred Constraints)"]
        V_NBE["Normalization by Evaluation / KN"]
        V_Squash["Squash / Proof Irrelevance"]
        V_Checked["Link Unit / Checked File (.cui)"]
    end

    subgraph CompilerModules["Compiler Modules"]
        CM_Common["FStarC.TypeChecker.Common.fst"]
        CM_Norm["FStarC.TypeChecker.Normalize.fst"]
        CM_TcTerm["FStarC.TypeChecker.TcTerm.fst"]
        CM_Cache["FStarC.CheckedFiles.fsti"]
    end

    V_Guard -->|"accumulated in"| CM_Common
    V_NBE -->|"computed by"| CM_Norm
    V_Squash -->|"checked in"| CM_TcTerm
    V_Checked -->|"serialized in"| CM_Cache
```
*Sources: `src/typechecker/FStarC.TypeChecker.Common.fst`, `src/typechecker/FStarC.TypeChecker.Normalize.fst`, `src/typechecker/FStarC.TypeChecker.TcTerm.fst`, `src/fstar/FStarC.CheckedFiles.fsti`*