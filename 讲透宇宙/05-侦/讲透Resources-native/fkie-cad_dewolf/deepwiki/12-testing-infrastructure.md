<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 12 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/ISSUE_TEMPLATE/question.yaml](.github/ISSUE_TEMPLATE/question.yaml)
- [.github/workflows/extended-pipeline.yml](.github/workflows/extended-pipeline.yml)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.github/workflows/pull_request_board.yml](.github/workflows/pull_request_board.yml)
- [decompiler/frontend/binaryninja/handlers/constants.py](decompiler/frontend/binaryninja/handlers/constants.py)
- [decompiler/frontend/binaryninja/handlers/globals.py](decompiler/frontend/binaryninja/handlers/globals.py)
- [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py](decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py)
- [pytest.ini](pytest.ini)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py](tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py)
- [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py](tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py)
- [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py](tests/pipeline/dataflowanalysis/test_dead-code-elimination.py)
- [tests/structures/ast/test_syntaxforest.py](tests/structures/ast/test_syntaxforest.py)
- [tests/structures/ast/test_syntaxgraph.py](tests/structures/ast/test_syntaxgraph.py)
- [tests/structures/ast/test_syntaxtree.py](tests/structures/ast/test_syntaxtree.py)
- [tests/test_sample_binaries.py](tests/test_sample_binaries.py)

</details>



The `dewolf` testing infrastructure is designed to ensure correctness across multiple layers of the decompilation process, from initial MLIL lifting to final C code generation. The suite combines fine-grained unit tests for individual pipeline stages with large-scale integration tests using real-world binaries.

## Infrastructure Overview

The testing environment is centered around `pytest` and is organized into three primary categories:

1.  **Unit Tests**: Located in `tests/`, these target specific subsystems like the IR, CFG manipulation, and AST restructuring. They often use synthetic graphs or mocked components to isolate logic.
2.  **Integration Tests**: Found in `test_sample_binaries.py` [tests/test_sample_binaries.py:10-21](), these run the full decompiler against specific binaries and verify output properties (e.g., absence of crashes, correct symbol resolution).
3.  **System Tests**: A corpus of C source files (e.g., `coreutils`, `systemtests`) that are compiled into various architectures and optimization levels to verify the decompiler's end-to-end robustness [tests/conftest.py:61-73]().

### Code-to-System Mapping: Test Organization

The following diagram maps the testing code entities to their functional roles in the infrastructure.

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        CON["conftest.py"] -- "Configures" --> PYT["pytest"]
        PYT -- "Executes" --> UNIT["Unit Tests (tests/pipeline/*)"]
        PYT -- "Executes" --> INT["Integration (test_sample_binaries.py)"]
        
        UNIT -- "Uses" --> MOCK["MockDecompilerTask"]
        INT -- "Spawns" --> CLI["decompile.py (Subprocess)"]
    end

    subgraph "Data Sources"
        SRC["C Samples (tests/samples/src)"] -- "Compiled to" --> BIN["Binaries (tests/samples/bin)"]
        BIN -- "Input for" --> INT
        COR["Coreutils (tests/coreutils/binaries)"] -- "Input for" --> INT
    end

    [tests/conftest.py] --> CON
    [tests/test_sample_binaries.py] --> INT
    [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:15-19] --> MOCK
```
Sources: [tests/conftest.py:11-46](), [tests/test_sample_binaries.py:10-21](), [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:15-19]()

---

## Unit and Integration Patterns

`dewolf` utilizes several specialized patterns to test complex pipeline logic without requiring a full Binary Ninja environment for every test case.

*   **Mocking**: The `MockDecompilerTask` [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:15-19]() is frequently used to provide a minimal environment containing only a `ControlFlowGraph` for dataflow analysis tests.
*   **Synthetic Graph Construction**: Tests for restructuring and optimization manually construct `BasicBlock` and `Edge` objects to create specific topological challenges for the decompiler [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py:49-96]().
*   **Regression Tracking**: The `test_sample_binaries.py` suite includes specific tests for reported issues (e.g., `test_issue_70`) and verifies that complex structures like WinAPI IAT entries are handled correctly [tests/test_sample_binaries.py:77-89]().

For details, see [Unit and Integration Test Patterns](#12.1).

---

## CI/CD and Automation

The project uses GitHub Actions to automate testing and releases. The workflows are designed to handle the dependency on Binary Ninja by utilizing a Docker-based execution environment.

### Workflow Execution Flow

The CI system manages the lifecycle from code push to artifact generation.

```mermaid
graph LR
    PUSH["Push / PR"] --> PIPE["pipeline.yml"]
    PIPE --> DOCKER["Build Docker (dewolf)"]
    DOCKER --> FMT["make check-format"]
    DOCKER --> TEST["make (pytest)"]
    TEST -- "Failure" --> ARTI["Upload Crash Reports"]
    
    CRON["Scheduled (Daily)"] --> EXT["extended-pipeline.yml"]
    EXT --> EXTEST["make extendedtests"]
```
Sources: [.github/workflows/pipeline.yml:1-39](), [.github/workflows/extended-pipeline.yml:1-35]()

*   **Standard Pipeline**: Triggered on every push/PR, it runs format checks and the core test suite [.github/workflows/pipeline.yml:3-7]().
*   **Extended Pipeline**: A daily scheduled workflow that runs the decompiler against a larger corpus (e.g., `coreutils`) to find edge-case crashes [.github/workflows/extended-pipeline.yml:4-5]().
*   **Release Automation**: Handles versioning and automated quarterly releases.

For details, see [CI/CD Workflows and Release Automation](#12.2).

---

## Test Configuration

The suite is configured via `pytest.ini` and `conftest.py`. Key features include:
*   **Custom CLI Options**: Options like `--fulltests`, `--systemtests`, and `--coreutils` allow developers to toggle between fast unit tests and slow, exhaustive binary analysis [tests/conftest.py:11-19]().
*   **Dynamic Test Generation**: `pytest_generate_tests` automatically discovers C source files in the `tests/samples` directory, ensuring that new samples are tested across all supported architectures (x86/x64) and optimization levels (O0-O3) [tests/conftest.py:29-41]().

Sources: [tests/conftest.py:11-41](), [pytest.ini](), [requirements.txt:8-9]()

---

