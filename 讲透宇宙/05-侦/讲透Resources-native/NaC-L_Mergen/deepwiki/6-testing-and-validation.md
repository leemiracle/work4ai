<!-- source: DeepWiki mcp.deepwiki.com · repo NaC-L/Mergen · page 6 Testing and Validation · fetched 2026-11-16 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VMP_TESTING_NOTES.md](VMP_TESTING_NOTES.md)
- [lifter/core/AbiCallContract.hpp](lifter/core/AbiCallContract.hpp)
- [lifter/core/FunctionSignatures.hpp](lifter/core/FunctionSignatures.hpp)
- [lifter/test/Tester.hpp](lifter/test/Tester.hpp)
- [lifter/test/test_vectors/golden_ir_hashes.json](lifter/test/test_vectors/golden_ir_hashes.json)
- [scripts/dev/profile_simple_vmp.ps1](scripts/dev/profile_simple_vmp.ps1)
- [scripts/rewrite/instruction_microtests.json](scripts/rewrite/instruction_microtests.json)
- [test.py](test.py)

</details>



Mergen employs a multi-tiered testing and validation infrastructure to ensure the correctness of lifted LLVM IR. This ranges from low-level instruction microtests that verify individual opcode semantics against a ground-truth oracle, to high-level semantic validation of complex code shapes (loops, branches, and VM dispatchers) using symbolic execution and concrete emulation.

### Testing Architecture Overview

The testing framework is orchestrated primarily through `test.py`, which provides a unified interface for running various test suites and maintaining regression baselines [test.py:1-20]().

| Test Tier | Scope | Mechanism |
| :--- | :--- | :--- |
| **Instruction Microtests** | Individual x86-64 opcodes | C++ `Tester.hpp` framework comparing `lifterConcolic` output against expected states [lifter/test/Tester.hpp:19-41](). |
| **Semantic Validation** | Full functions and control flow | Python-based validation of lifted IR against oracle vectors generated from a Sleigh-based ground truth [test.py:20-21](). |
| **Golden IR Hashes** | Regression testing | SHA-256 fingerprinting of generated `.ll` files to detect unintended changes in lifting logic [test.py:124-135](). |
| **VMP / Smoke Samples** | Integration testing | Lifting complex protected binaries and verifying block completion and diagnostic health [VMP_TESTING_NOTES.md:1-15](). |

#### System Component Mapping
The following diagram illustrates how the testing scripts bridge the gap between high-level validation logic and the core C++ lifting entities.

```mermaid
graph TD
    subgraph "Natural Language Space (Validation Concepts)"
        A["Instruction Correctness"]
        B["Control Flow Integrity"]
        C["Regression Baseline"]
    end

    subgraph "Code Entity Space (Implementation)"
        D["test.py (Orchestrator)"]
        E["Tester.hpp / TestInstructions.cpp"]
        F["lifterConcolic class"]
        G["check_semantic.py"]
        H["golden_ir_hashes.json"]
        I["instruction_microtests.json"]
    end

    A --> E
    E --> F
    B --> G
    G --> I
    C --> H
    D --> E
    D --> G
    D --> H
```
Sources: [test.py:14-21](), [lifter/test/Tester.hpp:19-41](), [scripts/rewrite/instruction_microtests.json:1-10]()

---

## 6.1 Test Infrastructure and Tester Framework
The core C++ testing logic resides in the `Tester.hpp` framework. It utilizes the `lifterConcolic` class to lift specific byte sequences and compares the resulting LLVM constants or instructions against `InstructionTestCase` definitions [lifter/test/Tester.hpp:19-41]().

The framework supports:
*   **Register State Verification**: Asserting that registers contain specific `APInt` values after lifting [lifter/test/Tester.hpp:23-26]().
*   **Flag Status Verification**: Validating CPU flags (CF, ZF, etc.) if `checkFlags` is enabled [lifter/test/Tester.hpp:28-31]().
*   **ABI Contract Tests**: Ensuring that volatile registers are correctly handled (clobbered or preserved) based on the `CallModelMode` (Strict vs. Compat) [lifter/test/Tester.hpp:180-205]().

For details, see [Test Infrastructure and Tester Framework](#6.1).
Sources: [lifter/test/Tester.hpp:19-41](), [lifter/test/Tester.hpp:180-205](), [lifter/core/AbiCallContract.hpp:21-28]()

---

## 6.2 Oracle Vectors and Semantic Validation
Semantic validation ensures that the "meaning" of the lifted IR matches the original binary. This is achieved by comparing the IR execution (via LLVM interpretation or analysis) against **Oracle Vectors**.

*   **Generation**: Vectors are derived from ground-truth sources like Ghidra's Sleigh engine or concrete emulation.
*   **Microtest Patterns**: The `instruction_microtests.json` file defines patterns (e.g., `mul i32`, `select i1`) and expected semantic outcomes for various input sets (e.g., `RCX=5`) [scripts/rewrite/instruction_microtests.json:1-18]().
*   **Validation**: The `check_semantic.py` script executes these tests, feeding inputs into the lifted IR and verifying the outputs [test.py:20-21]().

For details, see [Oracle Vectors and Semantic Validation](#6.2).
Sources: [scripts/rewrite/instruction_microtests.json:1-18](), [test.py:20-21]()

---

## 6.3 Golden IR Hashes and Coverage Reporting
To prevent regressions, Mergen maintains a `golden_ir_hashes.json` file. This file contains SHA-256 hashes of the optimized and unoptimized IR for a set of stable test cases [lifter/test/test_vectors/golden_ir_hashes.json:1-10]().

*   **Determinism**: The system enforces that lifting the same binary must produce the exact same IR hash, excluding toolchain-dependent samples like C-compiled code [test.py:37-49]().
*   **Workflow**: Developers use `python test.py update-golden` to update the baseline when intentional changes are made to the lifter's output [test.py:176-184]().
*   **Strict Gate**: The CI pipeline runs `check_determinism` to ensure no PR introduces unexpected IR changes [test.py:137-150]().

For details, see [Golden IR Hashes and Coverage Reporting](#6.3).
Sources: [lifter/test/test_vectors/golden_ir_hashes.json:1-44](), [test.py:124-150](), [test.py:176-190]()

---

## 6.4 Test Cases and Smoke Samples
The `testcases/` directory contains a variety of samples used for integration testing:
*   **Assembly Samples**: Hand-written assembly (e.g., `branch`, `bitchain`) that targets specific lifter features like jump table resolution or bitwise chains [scripts/rewrite/instruction_microtests.json:4-168]().
*   **VMP Samples**: Protected binaries (VMP 3.8.x) used to validate the lifter's performance and ability to handle complex virtualized code [VMP_TESTING_NOTES.md:7-12]().
*   **Diagnostics**: The `profile_simple_vmp.ps1` script tracks metrics such as `blocks_completed` vs `blocks_attempted` to ensure high coverage on complex targets [scripts/dev/profile_simple_vmp.ps1:140-151]().

The following diagram maps the smoke test samples to the validation scripts.

```mermaid
graph LR
    subgraph "Test Data"
        TC1["rewrite_smoke/*.c"]
        TC2["protected381/*.exe"]
        TC3["instruction_microtests.json"]
    end

    subgraph "Validation Scripts"
        S1["test.py (baseline)"]
        S2["profile_simple_vmp.ps1"]
        S3["check_semantic.py"]
    end

    TC1 --> S1
    TC2 --> S2
    TC3 --> S3
    S1 -->|"Verifies"| H["golden_ir_hashes.json"]
    S2 -->|"Reports"| D["output_diagnostics.json"]
```

For details, see [Test Cases and Smoke Samples](#6.4).
Sources: [scripts/rewrite/instruction_microtests.json:1-170](), [VMP_TESTING_NOTES.md:7-12](), [scripts/dev/profile_simple_vmp.ps1:140-151]()

---

