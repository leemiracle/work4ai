<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 10 Models and Proof Infrastructure · fetched 2026-11-19 -->

# Models and Proof Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/func_interp.cpp](src/model/func_interp.cpp)
- [src/model/func_interp.h](src/model/func_interp.h)
- [src/model/model.cpp](src/model/model.cpp)
- [src/model/model.h](src/model/model.h)
- [src/model/model_core.cpp](src/model/model_core.cpp)
- [src/model/model_core.h](src/model/model_core.h)
- [src/model/model_evaluator.cpp](src/model/model_evaluator.cpp)
- [src/model/model_evaluator.h](src/model/model_evaluator.h)
- [src/model/model_evaluator_params.pyg](src/model/model_evaluator_params.pyg)
- [src/model/model_smt2_pp.h](src/model/model_smt2_pp.h)
- [src/sat/dimacs.cpp](src/sat/dimacs.cpp)
- [src/sat/dimacs.h](src/sat/dimacs.h)
- [src/sat/sat_drat.cpp](src/sat/sat_drat.cpp)
- [src/sat/sat_drat.h](src/sat/sat_drat.h)
- [src/shell/drat_frontend.cpp](src/shell/drat_frontend.cpp)

</details>



This section provides an overview of Z3's infrastructure for representing satisfying assignments (models) and justifying unsatisfiability (proofs). These components bridge the gap between the solver's internal logical state and the external requirements for verifiable results and model-based reasoning.

## Model Representation and Evaluation

Z3 represents a model as a collection of interpretations for uninterpreted constants, functions, and sorts. The core architecture separates the storage of these interpretations from the logic required to evaluate complex expressions against them.

### Key Components
- **`model_core`**: The base class that maintains the mapping from function declarations (`func_decl`) to their interpretations. It manages constant interpretations (stored as `expr*` via `decl2expr`) and function interpretations (stored as `func_interp*` via `decl2finterp`) [[src/model/model_core.h:25-37](), [src/model/model_core.cpp:22-33]()].
- **`model`**: Inherits from `model_core` and adds high-level features such as uninterpreted sort universes (`m_usort2universe`) and a `plugin_manager` for `value_factory` objects, which generate concrete values for different theories like Arithmetic, Bit-vectors, and Arrays [[src/model/model.h:32-42](), [src/model/model.cpp:104-120]()].
- **`func_interp`**: Represents the behavior of a function using a set of discrete entries (`func_entry`) and a default "else" value (`m_else`) [[src/model/func_interp.h:90-104](), [src/model/func_interp.cpp:73-80]()].
- **`model_evaluator`**: A specialized rewriter (implementing `mev::evaluator_cfg`) that reduces an arbitrary expression to a value based on the assignments in a model. It supports "model completion," which assigns arbitrary values to symbols not explicitly present in the model [[src/model/model_evaluator.h:31-40](), [src/model/model_evaluator.cpp:46-68]()].

### Model Structure Diagram

```mermaid
graph TD
    subgraph "Model Storage [model/model.h]"
        Model["class model"] -- "inherits" --> MC["class model_core"]
        MC -- "m_finterp" --> FI["class func_interp"]
        FI -- "m_entries" --> FE["class func_entry"]
    end

    subgraph "Evaluation Logic [model/model_evaluator.cpp]"
        ME["class model_evaluator"] -- "uses" --> MC
        ME -- "configures" --> ECFG["struct evaluator_cfg"]
        ECFG -- "wraps" --> RW["Theory Rewriters (arith_rewriter, bv_rewriter, etc.)"]
    end

    subgraph "Value Generation [model/value_factory.h]"
        Model -- "m_factories" --> VF["class value_factory"]
        VF -- "impl" --> AF["array_factory"]
        VF -- "impl" --> DF["datatype_factory"]
    end
```
Sources: [src/model/model.h:32-60](), [src/model/model_core.h:25-50](), [src/model/model_evaluator.cpp:46-91]()

For details on model reconstruction and optimization, see [Model Representation and Evaluation](#10.1).

---

## Proof Generation and DRAT Checking

When a formula is unsatisfiable, Z3 can produce a proof to justify this claim. Z3's modern proof infrastructure focuses on "Checkable Proofs," utilizing formats like DRAT (Deletion Resolution Asymmetric Tautology) for propositional logic and theory-specific justifications for SMT-level inferences.

### Proof Infrastructure Overview
- **`sat::drat`**: Implements DRAT/DRUP proof generation for the SAT solver. It tracks added and deleted clauses and can output proofs in both text and binary formats [[src/sat/sat_drat.h:36-65](), [src/sat/sat_drat.cpp:29-57]()].
- **`drup_checker`**: A helper class within the `drat_frontend` that validates lemmas by checking if they are propositional DRUP (Delete Reverse Unit Propagation) [[src/shell/drat_frontend.cpp:18-55]()].
- **`dimacs::drat_parser`**: Parses proof logs containing input clauses, theory lemmas, and deletions [[src/sat/dimacs.cpp:162-227]()].
- **`drat_frontend`**: A shell component used to validate proofs against an input DIMACS file or theory-extended proof logs, facilitating external verification [[src/shell/drat_frontend.cpp:67-99]()].

### Proof Validation Workflow

```mermaid
graph LR
    subgraph "Solver Execution [sat/sat_drat.cpp]"
        Z3["sat::solver"] -- "add/del" --> DRAT["sat::drat"]
        DRAT -- "dump" --> ProofLog["Proof Log (DRAT/DRUP)"]
    end

    subgraph "Verification [shell/drat_frontend.cpp]"
        ProofLog -- "parse" --> DP["dimacs::drat_parser"]
        DP -- "records" --> DC["class drup_checker"]
        DC -- "is_drup" --> Result["Validated Proof Status"]
    end

    subgraph "Theory Extension"
        DC -- "add_units" --> Units["sat::literal_vector m_units"]
    end
```
Sources: [src/sat/sat_drat.h:100-143](), [src/shell/drat_frontend.cpp:18-65](), [src/sat/dimacs.cpp:229-266]()

### Proof Formats and Statuses
Z3 uses statuses to distinguish between different types of proof steps in the log:
1. **`input`**: Original clauses from the input problem [[src/sat/dimacs.cpp:248]()].
2. **`deleted`**: Clauses removed during simplification or solver execution [[src/sat/sat_drat.cpp:77-80]()].
3. **`redundant`**: Learned clauses that are justified by resolution or other inferences [[src/sat/sat_drat.cpp:86-89]()].
4. **`th` (Theory)**: Clauses representing theory-specific axioms or lemmas [[src/sat/dimacs.cpp:257]()].

For details on proof formats and the trimming process, see [Proof Generation and DRAT Checking](#10.2).

---

## Related Pages
- [Model Representation and Evaluation](#10.1) — Detailed documentation of the model and evaluator classes.
- [Proof Generation and DRAT Checking](#10.2) — Deep dive into proof production, trimming, and validation.
- [AST and Expression Management](#2.1) — Foundations for the expressions used in models and proofs.
- [SMT Context and Theory Integration](#2.3) — How theories produce the lemmas that require proofs.

---

