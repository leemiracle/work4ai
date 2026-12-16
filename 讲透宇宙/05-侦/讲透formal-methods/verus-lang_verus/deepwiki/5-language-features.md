<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 5 Language Features · fetched 2026-11-19 -->

# Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/external.rs](source/rust_verify/src/external.rs)
- [source/rust_verify_test/tests/consts.rs](source/rust_verify_test/tests/consts.rs)
- [source/rust_verify_test/tests/exec_closures.rs](source/rust_verify_test/tests/exec_closures.rs)
- [source/rust_verify_test/tests/modes.rs](source/rust_verify_test/tests/modes.rs)
- [source/rust_verify_test/tests/mut_refs_modes.rs](source/rust_verify_test/tests/mut_refs_modes.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of Verus-specific language features and their verification semantics. Verus extends Rust with constructs designed for formal verification while maintaining compatibility with the Rust type system and execution model. 

As a **PARENT** page, this document outlines core feature categories and links to detailed child pages. For deep technical descriptions, AST definitions, and translation algorithms, consult the respective child pages.

**Verus Feature Overview:**
- **[Three-Mode System (Spec/Proof/Exec)](#5.1)**: Computation modes (`spec`, `proof`, `exec`), mode checking, external item declarations, and ghost code erasure [source/rust_verify_test/tests/modes.rs:1-43]().
- **[Algebraic Data Types and Datatypes](#5.2)**: Struct and enum translations, datatype well-foundedness, type invariants, and recursive type handling [source/rust_verify_test/tests/modes.rs:26-43]().
- **[Builtin Types and Verus Items](#5.3)**: `Ghost`, `Tracked`, specification clauses (`requires`, `ensures`), arithmetic types (`int`, `nat`), and special constructs [source/rust_verify_test/tests/consts.rs:26-41]().
- **[Loop Verification](#5.4)**: Loop invariants, `loop_isolation`, termination measures (`decreases`), and break handling [source/rust_verify_test/tests/exec_closures.rs:126-141]().

Sources: [source/rust_verify_test/tests/modes.rs:1-43](), [source/rust_verify_test/tests/consts.rs:26-41](), [source/rust_verify_test/tests/exec_closures.rs:126-141]()

---

## 5.1 Three-Mode System (Spec/Proof/Exec)

Verus classifies every expression, function, and variable into one of three **modes**:
1. **Spec Mode**: Pure mathematical logic used strictly for specifications (`spec fn`, `Ghost<T>`). Erased during compilation.
2. **Proof Mode**: Logical reasoning and proof steps (`proof fn`, `Tracked<T>`). Used to establish correctness obligations; erased during compilation.
3. **Exec Mode**: Executable Rust code that runs at runtime (`fn`). Subject to standard Rust compilation and execution.

Mode checking enforces strict isolation: executable code cannot read spec-mode local variables directly without unwrapping `Ghost` or `Tracked` containers, and spec expressions cannot have side effects [source/rust_verify_test/tests/mut_refs_modes.rs:26-43](). The verifier also categorizes crate items as verus-aware or external via source traversal [source/rust_verify/src/external.rs:1-37]().

**Diagram: Mode System Mapping to Code Entities**

```mermaid
graph TB
    subgraph NaturalLanguage["Concept Space"]
        SpecConcept["Pure Specifications"]
        ProofConcept["Logical Deduction"]
        ExecConcept["Runtime Execution"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SpecEntity["spec fn / Ghost<T><br/>(modes.rs)"]
        ProofEntity["proof fn / Tracked<T><br/>(mut_refs_modes.rs)"]
        ExecEntity["fn / exec code<br/>(exec_closures.rs)"]
    end

    SpecConcept --> SpecEntity
    ProofConcept --> ProofEntity
    ExecConcept --> ExecEntity
```

For details, see [Three-Mode System (Spec/Proof/Exec)](#5.1).

Sources: [source/rust_verify_test/tests/mut_refs_modes.rs:26-43](), [source/rust_verify/src/external.rs:1-37]()

---

## 5.2 Algebraic Data Types and Datatypes

Verus supports verifying standard Rust structs and enums, enriching them with verification capabilities such as type invariants, ghost fields, and recursive definitions. Datatypes can hold `Ghost<T>` or `Tracked<T>` fields to carry specification state or resource permissions alongside runtime data [source/rust_verify_test/tests/modes.rs:26-43]().

The verification pipeline checks datatype well-foundedness to ensure recursive structures terminate or are well-scoped in pure logic, preventing paradoxes in the SMT solver.

**Diagram: Datatype Layout in Code**

```mermaid
graph TB
    subgraph DatatypeTypes["Datatype Categories"]
        Struct["Struct with Ghost/Tracked Fields<br/>(modes.rs:28)"]
        Enum["Enum / Datatype Variants<br/>(consts.rs:8)"]
    end

    subgraph VerificationSemantics["Verification Handling"]
        WellFounded["Well-foundedness Check"]
        Invariants["Type Invariants"]
    end

    Struct --> WellFounded
    Enum --> Invariants
```

For details, see [Algebraic Data Types and Datatypes](#5.2).

Sources: [source/rust_verify_test/tests/modes.rs:26-43](), [source/rust_verify_test/tests/consts.rs:8-14]()

---

## 5.3 Builtin Types and Verus Items

To interface specification logic with executable code, Verus provides container types like `Ghost<T>` and `Tracked<T>` [source/rust_verify_test/tests/modes.rs:26-43](). Function contracts are specified using builtin annotation blocks such as `requires` (preconditions) and `ensures` (postconditions) [source/rust_verify_test/tests/exec_closures.rs:13-26]().

Additionally, Verus extends primitive types with arbitrary-precision mathematical integers (`int`), natural numbers (`nat`), and specification constants (`spec const`) [source/rust_verify_test/tests/consts.rs:26-41]().

**Diagram: Verus Builtin Items and Attributes**

```mermaid
graph TB
    subgraph BuiltinFeatures["Verus Builtin Constructs"]
        Wrappers["Ghost<T> / Tracked<T><br/>(modes.rs)"]
        Contracts["requires / ensures<br/>(exec_closures.rs)"]
        Constants["spec const / exec const<br/>(consts.rs)"]
    end

    subgraph VerificationEngine["Verification Pipeline"]
        SMTSolver["SMT Translation & Solver"]
    end

    Wrappers --> SMTSolver
    Contracts --> SMTSolver
    Constants --> SMTSolver
```

For details, see [Builtin Types and Verus Items](#5.3).

Sources: [source/rust_verify_test/tests/modes.rs:26-43](), [source/rust_verify_test/tests/exec_closures.rs:13-26](), [source/rust_verify_test/tests/consts.rs:26-41]()

---

## 5.4 Loop Verification

Loops in Verus require explicit inductive loop invariants to prove safety and functional correctness properties across iterations. Verus supports loop invariants via dedicated verification syntax, alongside `decreases` clauses to guarantee loop termination [source/rust_verify_test/tests/exec_closures.rs:126-141]().

The verification engine isolates loop bodies when requested via attributes (`loop_isolation`), checking that invariants hold initially, are preserved by arbitrary iterations, and establish the post-loop properties upon exit.

**Diagram: Loop Verification Flow**

```mermaid
graph TB
    subgraph LoopConstructs["Loop Constructs in Code"]
        LoopBody["loop { ... }<br/>(exec_closures.rs:134)"]
        Invariants["Loop Invariants & Decreases"]
    end

    subgraph VerificationSteps["Verification Semantics"]
        BaseCase["Base Case (Pre-loop)"]
        InductiveStep["Inductive Step (Preservation)"]
        Termination["Termination Check"]
    end

    LoopBody --> Invariants
    Invariants --> BaseCase
    Invariants --> InductiveStep
    Invariants --> Termination
```

For details, see [Loop Verification](#5.4).

Sources: [source/rust_verify_test/tests/exec_closures.rs:126-141]()

---

