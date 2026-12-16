<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · page 6 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/CMakeLists.txt](lib/core/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



CoBRA maintains a comprehensive testing infrastructure comprising numerous granular unit tests, large-scale dataset benchmarks, and specialized forensic tools to ensure the correctness, robustness, and performance of its MBA simplification engine [test/CMakeLists.txt:1-134](). The suite is built on the **GoogleTest** framework and integrated directly into the CMake build system via `cobra_add_test` and `gtest_discover_tests` [test/CMakeLists.txt:1-8]().

This is a parent page providing a high-level overview. For deep dives into specific testing subsystems, consult the child pages:
- [Unit Tests](#6.1)
- [Dataset Benchmarks](#6.2)
- [Forensic and Diagnostic Tools](#6.3)

---

### Testing Architecture Overview

The following diagram illustrates how different testing layers interact with the core library target `cobra-core` [lib/core/CMakeLists.txt:1-1](), verification modules, and external CMake/CTest runners [test/CMakeLists.txt:1-134]().

**Testing System Hierarchy**
```mermaid
graph TD
    subgraph "External Tooling"
        CT["ctest"]
        GTest["GoogleTest Framework"]
    end

    subgraph "CoBRA Testing Infrastructure"
        UT["Unit Tests<br/>(test_expr, test_simplifier, etc.)"]
        DB["Dataset Benchmarks<br/>(test_dataset_benchmarks)"]
        FT["Forensic Tools<br/>(test_qsynth_diagnostic, test_z3_verifier)"]
    end

    subgraph "Target Codebase"
        CC["cobra-core<br/>(Simplifier, Orchestrator)"]
        CV["cobra-verify<br/>(Z3 Integration)"]
    end

    CT --> GTest
    GTest --> UT
    GTest --> DB
    GTest --> FT

    UT --> CC
    DB --> CC
    FT --> CC
    FT --> CV
    DB -.-> CV
```
Sources: [test/CMakeLists.txt:1-134](), [lib/core/CMakeLists.txt:1-1]()

---

### Unit Tests

The unit test suite provides fine-grained validation of internal components, ranging from abstract syntax tree (`Expr`) nodes and bitwidth arithmetic to specific transformation passes and semantic classifiers [test/CMakeLists.txt:10-56](). Each major subsystem has a dedicated test binary defined via `cobra_add_test` [test/CMakeLists.txt:4-8]().

**Key Unit Test Binaries:**
*   `test_expr`: Validates AST construction and cost calculation helpers [test/CMakeLists.txt:14-14]().
*   `test_simplifier`: High-level integration tests for the core `Simplify()` entry point [test/CMakeLists.txt:21-21]().
*   `test_orchestrator_types`: Validates worklist state machine transitions and priority banding [test/CMakeLists.txt:58-60]().
*   `test_template_decomposer`: Exercises SIMD-accelerated meet-in-the-middle search mechanisms [test/CMakeLists.txt:47-47]().

For details, see [Unit Tests](#6.1).

Sources: [test/CMakeLists.txt:10-90]()

---

### Dataset Benchmarks

CoBRA includes large-scale benchmark executables designed to evaluate simplification power and prevent regressions across standard MBA expression corpora [test/CMakeLists.txt:100-122](). The primary benchmark binary `test_dataset_benchmarks` parses expressions from disk, invokes the simplification pipeline, and verifies correctness and cost reduction against ground-truth expectations [test/CMakeLists.txt:100-108]().

**Benchmark Workflow**
```mermaid
graph LR
    subgraph "Input Corpora"
        DS["test/datasets Files"]
    end

    subgraph "test_dataset_benchmarks"
        P["ExprParser"] --> S["Simplify()"]
        S --> V["FullWidthCheckEval"]
        V --> C["Cost Comparison"]
    end

    subgraph "Verification"
        Z3["test_dataset_z3<br/>(Z3 Bitvector Solver)"]
    end

    DS --> P
    S --> Z3
```
Sources: [test/CMakeLists.txt:100-122]()

For details, see [Dataset Benchmarks](#6.2).

Sources: [test/CMakeLists.txt:100-122]()

---

### Forensic and Diagnostic Tools

When a simplification fails, exhausts its expansion limit, or encounters verification issues, CoBRA provides specialized forensic executables and microbenchmarks [test/CMakeLists.txt:125-134](). These tools allow developers to trace orchestrator telemetry, inspect solver states, and run targeted diagnostics.

**Diagnostic Binaries:**
*   `test_qsynth_diagnostic`: Traces specialized QSynth test cases [test/CMakeLists.txt:125-128]().
*   `test_z3_verifier`: Formal equivalence verification using Z3 bitvectors [test/CMakeLists.txt:93-97]().

For details, see [Forensic and Diagnostic Tools](#6.3).

Sources: [test/CMakeLists.txt:91-97](), [test/CMakeLists.txt:125-134]()

---

### Summary of Testing Resources

| Category | Primary Test Target / Tool | Purpose |
| :--- | :--- | :--- |
| **Unit Tests** | `test_expr`, `test_simplifier`, `test_orchestrator_types` | Verify individual pass logic, AST transformations, and orchestrator state machine. |
| **Dataset Benchmarks** | `test_dataset_benchmarks`, `test_dataset_z3` | Validate end-to-end performance and algebraic correctness against large expression corpora. |
| **Forensic Tools** | `test_z3_verifier`, `test_qsynth_diagnostic` | Debug specific simplification failures using rich telemetry and formal solvers. |

Sources: [test/CMakeLists.txt:10-134]()

---

