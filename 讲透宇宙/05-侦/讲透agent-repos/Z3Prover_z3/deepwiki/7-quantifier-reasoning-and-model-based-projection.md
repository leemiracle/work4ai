<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 7 Quantifier Reasoning and Model-Based Projection · fetched 2026-11-19 -->

# Quantifier Reasoning and Model-Based Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/euf/euf_mam.cpp](src/ast/euf/euf_mam.cpp)
- [src/ast/euf/euf_mam.h](src/ast/euf/euf_mam.h)
- [src/ast/rewriter/term_enumeration.cpp](src/ast/rewriter/term_enumeration.cpp)
- [src/ast/rewriter/term_enumeration.h](src/ast/rewriter/term_enumeration.h)
- [src/model/model_macro_solver.cpp](src/model/model_macro_solver.cpp)
- [src/sat/smt/q_clause.cpp](src/sat/smt/q_clause.cpp)
- [src/sat/smt/q_clause.h](src/sat/smt/q_clause.h)
- [src/sat/smt/q_ematch.cpp](src/sat/smt/q_ematch.cpp)
- [src/sat/smt/q_ematch.h](src/sat/smt/q_ematch.h)
- [src/sat/smt/q_eval.cpp](src/sat/smt/q_eval.cpp)
- [src/sat/smt/q_eval.h](src/sat/smt/q_eval.h)
- [src/sat/smt/q_mbi.cpp](src/sat/smt/q_mbi.cpp)
- [src/sat/smt/q_mbi.h](src/sat/smt/q_mbi.h)
- [src/sat/smt/q_queue.cpp](src/sat/smt/q_queue.cpp)
- [src/sat/smt/q_solver.cpp](src/sat/smt/q_solver.cpp)
- [src/sat/smt/q_solver.h](src/sat/smt/q_solver.h)
- [src/smt/fingerprints.cpp](src/smt/fingerprints.cpp)
- [src/smt/fingerprints.h](src/smt/fingerprints.h)
- [src/smt/mam.cpp](src/smt/mam.cpp)
- [src/smt/qi_queue.cpp](src/smt/qi_queue.cpp)
- [src/smt/smt_case_split_queue.cpp](src/smt/smt_case_split_queue.cpp)
- [src/smt/smt_case_split_queue.h](src/smt/smt_case_split_queue.h)
- [src/smt/smt_enode.cpp](src/smt/smt_enode.cpp)
- [src/smt/smt_enode.h](src/smt/smt_enode.h)
- [src/smt/smt_model_checker.cpp](src/smt/smt_model_checker.cpp)
- [src/smt/smt_model_checker.h](src/smt/smt_model_checker.h)
- [src/smt/smt_model_finder.cpp](src/smt/smt_model_finder.cpp)
- [src/smt/smt_model_finder.h](src/smt/smt_model_finder.h)
- [src/smt/smt_quantifier.cpp](src/smt/smt_quantifier.cpp)
- [src/smt/smt_quantifier.h](src/smt/smt_quantifier.h)
- [src/test/deep_api_bugs.cpp](src/test/deep_api_bugs.cpp)
- [src/test/term_enumeration.cpp](src/test/term_enumeration.cpp)

</details>



Z3 provides a comprehensive suite of engines for reasoning about first-order logic quantifiers. These range from heuristic instantiation methods like E-matching to complete procedures for specific fragments via Model-Based Quantifier Instantiation (MBQI) and Quantifier Elimination (QE).

## Architecture Overview

Quantifier reasoning is distributed across several subsystems depending on the solver engine being used: the legacy SMT solver (`smt::context`) or the new SAT/SMT engine (`euf::solver`). The high-level flow typically involves detecting universal quantifiers and attempting to find ground instances that constrain the search space or refute the current model.

### System Components and Code Entities
The following diagram maps the logical components of quantifier reasoning to their primary implementation classes in the Z3 codebase.

**Quantifier Reasoning Architecture**
```mermaid
graph TD
    subgraph "Quantifier Management"
        QS["q::solver [src/sat/smt/q_solver.cpp]"]
        QM["smt::quantifier_manager [src/smt/smt_quantifier.cpp]"]
    end

    subgraph "Instantiation Engines"
        EM["q::ematch [src/sat/smt/q_ematch.cpp]"]
        MBI["q::mbqi [src/sat/smt/q_mbi.cpp]"]
        MAM["euf::mam [src/smt/mam.cpp]"]
        QI["smt::qi_queue [src/smt/qi_queue.cpp]"]
    end

    subgraph "Model Checking & Projection"
        MC["smt::model_checker [src/smt/smt_model_checker.cpp]"]
        MF["smt::model_finder [src/smt/smt_model_finder.cpp]"]
        MBP["mbp::project_plugin [src/sat/smt/q_mbi.cpp]"]
    end

    QM --> MAM
    QM --> MC
    QM --> QI
    QS --> EM
    QS --> MBI
    MC --> MF
    MBI --> MBP
```
**Sources:** [src/sat/smt/q_solver.cpp:32-39](), [src/smt/smt_quantifier.cpp:129-148](), [src/sat/smt/q_mbi.cpp:34-46](), [src/smt/smt_model_checker.cpp:41-53]()

---

## E-Matching and Quantifier Instantiation

E-matching is a heuristic technique used to instantiate universal quantifiers by finding terms in the current E-graph that match the "patterns" (or triggers) associated with the quantifier.

- **Matching Abstract Machine (MAM):** Z3 uses a specialized virtual machine to efficiently find matches in the E-graph. It uses instructions like `BIND`, `CHECK`, and `YIELD` to navigate equivalence classes [src/smt/mam.cpp:112-121]().
- **Trigger Inference:** If patterns are not provided by the user, Z3 automatically infers them using `pattern_inference_rw` based on the structure of the quantifier body [src/sat/smt/q_ematch.h:77-78]().
- **Instantiation Queue:** Found matches are placed in a priority queue (`qi_queue`) and throttled based on a cost function involving "generations" to prevent "matching loops" that lead to infinite instantiations [src/smt/qi_queue.cpp:46-64](), [src/smt/smt_quantifier.cpp:131-133]().
- **SAT/SMT Integration:** The newer `q::ematch` plugin integrates with the `euf::solver` to handle quantifier instantiation within the CDCL(T) loop [src/sat/smt/q_ematch.cpp:52-80]().

For details, see [E-Matching and Quantifier Instantiation](#7.1).

**Sources:** [src/smt/mam.cpp:112-121](), [src/sat/smt/q_ematch.cpp:52-80](), [src/smt/smt_quantifier.cpp:129-148](), [src/smt/qi_queue.cpp:46-64]()

---

## Model-Based Quantifier Instantiation (MBQI)

MBQI is a more exhaustive approach than E-matching. When the solver finds a candidate model for the ground part of the formula, it uses a Model Checker to verify if the model satisfies the universal quantifiers.

- **Model Checking:** The `smt::model_checker` attempts to find a counter-example to a quantifier by asserting the negation of the quantifier body under the current model interpretation [src/smt/smt_model_checker.cpp:165-195]().
- **Instantiation Sets:** The `smt::mf::instantiation_set` manages the sets of terms used to build finite interpretations for quantifiers [src/smt/smt_model_finder.cpp:70-82]().
- **Counter-example Guided Refinement:** In the SAT/SMT engine, `q::mbqi` specializes the quantifier body and uses a sub-solver to find counter-examples. If one is found, it adds a new instance (lemma) to the main solver [src/sat/smt/q_mbi.cpp:48-83]().
- **Completeness:** For certain fragments, such as those with finite universes or specific arithmetic structures, MBQI provides a complete decision procedure.

For details, see [E-Matching and Quantifier Instantiation](#7.1).

**Sources:** [src/smt/smt_model_checker.cpp:165-195](), [src/sat/smt/q_mbi.cpp:48-83](), [src/smt/smt_model_finder.cpp:70-82]()

---

## Quantifier Elimination and Model-Based Projection

Quantifier Elimination (QE) transforms a formula with quantifiers into an equivalent quantifier-free formula. Model-Based Projection (MBP) is a specialized form of QE that computes a projection of a formula relative to a specific model.

### Subsystems and Plugins
The `q::mbqi` class utilizes various theory-specific projection plugins to eliminate variables while preserving satisfiability under the current model [src/sat/smt/q_mbi.cpp:34-46]().

| Theory | Implementation Class | File |
| :--- | :--- | :--- |
| Arithmetic | `mbp::arith_project_plugin` | [src/qe/mbp/mbp_arith.h]() |
| Arrays | `mbp::array_project_plugin` | [src/qe/mbp/mbp_arrays.h]() |
| Datatypes | `mbp::datatype_project_plugin` | [src/qe/mbp/mbp_datatypes.h]() |

### Projection Workflow
When a counter-example is found, Z3 uses MBP to generalize the counter-example into a lemma that rules out a larger class of invalid models.

**Projection Logic Flow**
```mermaid
graph LR
    subgraph "Input"
        F["Quantified Formula (q)"]
        M["Candidate Model (mdl)"]
    end

    subgraph "Processing [src/sat/smt/q_mbi.cpp]"
        MBQI_EXEC["mbqi::check_forall"]
        PROJ["solver_project"]
        PLUGINS["Theory Plugins (Arith, Array, DT)"]
    end

    subgraph "Output"
        INST["Instantiation Lemma"]
    end

    F --> MBQI_EXEC
    M --> MBQI_EXEC
    MBQI_EXEC --> PROJ
    PROJ <--> PLUGINS
    PROJ --> INST
```
**Sources:** [src/sat/smt/q_mbi.cpp:153-194](), [src/sat/smt/q_mbi.cpp:34-46](), [src/sat/smt/q_solver.cpp:122-141]()

For details, see [Quantifier Elimination and Model-Based Projection](#7.2).

---

## Quantifier Preprocessing and Flattening

Before instantiation, quantifiers often undergo transformation to simplify the reasoning task.

- **Flattening:** The `q::solver::flatten` method pulls quantifiers out and simplifies injective axioms to ensure the core engines work on a canonical representation [src/sat/smt/q_solver.cpp:179-206]().
- **Skolemization:** Existential quantifiers (or universal quantifiers under negation) are replaced by Skolem constants or functions using `q::solver::skolemize` [src/sat/smt/q_solver.cpp:143-148]().
- **NNF Transformation:** The `nnf` and `defined_names` classes are used to convert formulas to Negation Normal Form, which is a prerequisite for many quantifier reasoning tactics [src/sat/smt/q_ematch.cpp:147-162]().

**Sources:** [src/sat/smt/q_solver.cpp:143-206](), [src/sat/smt/q_ematch.cpp:147-162]()

---

