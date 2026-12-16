<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · page 7 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/sample.go](tests/fixtures/sample.go)
- [tests/fixtures/sample.kt](tests/fixtures/sample.kt)
- [tests/fixtures/sample.php](tests/fixtures/sample.php)
- [tests/fixtures/sample.rs](tests/fixtures/sample.rs)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_backend_env_isolation.py](tests/test_backend_env_isolation.py)
- [tests/test_backend_opt_in.py](tests/test_backend_opt_in.py)
- [tests/test_home_sandbox.py](tests/test_home_sandbox.py)
- [tests/test_image_vision.py](tests/test_image_vision.py)

</details>



The Graphify test suite is designed to ensure the robustness and correctness of the codebase across its multi-language extraction capabilities, semantic LLM pipeline, graph assembly, and CLI. The testing infrastructure is built upon `pytest` combined with a rich fixture library covering 36+ programming languages, making it possible to confidently validate complex parsing, resolution, and incremental graph updates [tests/test_languages.py:1-13](), [tests/test_extract.py:31-50]().

---

### Testing Architecture Overview

At a high level, the test suite comprises:

- **Unit tests** verifying individual modules and functions (e.g., deterministic ID generation and node disambiguation in `[tests/test_extract.py:15-28]()`).
- **Integration tests** exercising larger parts of the extraction and graph assembly pipeline.
- **Fixture-driven tests** validating the correctness of language-specific parsing by running extractors on representative source files (`[tests/test_languages.py:90-112]()`).
- **End-to-end CLI and extraction tests** ensuring the core functions and commands work correctly and produce expected results (`[tests/test_extract.py:76-81]()`).

The entire test asset collection resides under the top-level `tests/` directory. This setup enables isolated testing of extractors, graph builders, and helper utilities.

**Figure 1: Test Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Test Artifacts)"
        A_pytest_spec["pytest Specification Files"]
        B_fixtures["Fixture Files (tests/fixtures/sample.go, tests/fixtures/sample.rs, etc.)"]
    end

    subgraph "Code Entity Space (Testing Logic)"
        C_test_langs["tests/test_languages.py"]
        D_test_extract["tests/test_extract.py"]
    end

    subgraph "System Under Test"
        F_extract_py["graphify/extract.py"]
        G_engine_py["graphify/extractors/engine.py"]
        H_dicts["Node/Edge Dicts"]
    end

    A_pytest_spec --> C_test_langs
    B_fixtures --> F_extract_py
    C_test_langs --> F_extract_py
    D_test_extract --> F_extract_py
    F_extract_py --> G_engine_py
    G_engine_py --> H_dicts
```
Sources: [tests/test_languages.py:1-13](), [tests/test_extract.py:15-50](), [graphify/extract.py:1-35](), [graphify/extractors/engine.py:1-25]()

---

### Language Matrix and Fixture Library

Testing the multi-language extraction capability is critical due to Graphify’s support for over three dozen languages.

- Language extractors are tested against representative sample files located under `tests/fixtures/`, such as Rust (`[tests/fixtures/sample.rs:1-68]()`), Go (`[tests/fixtures/sample.go:1-55]()`), PHP (`[tests/fixtures/sample.php:1-79]()`), and Swift (`[tests/fixtures/sample.swift:1-83]()`).
- Tests assert that key structural elements (classes, methods, calls, inheritance) are extracted with correct labels, relationships, and extraction confidence levels.
- Environment isolation and fixtures like `_sandbox_home` (`[tests/conftest.py:50-66]()`) and `_cold_stat_index` (`[tests/conftest.py:80-99]`) ensure clean test states across runs.

This fixture-driven approach enables regression tests for all languages and facilitates adding new language extractors with high confidence.

For full detail on fixture organization, language-specific testing patterns, and pytest idioms, see [Test Suite & Fixtures](#7.1).

Sources: [tests/test_languages.py:1-194](), [tests/fixtures/sample.rs:1-68](), [tests/fixtures/sample.go:1-55](), [tests/conftest.py:50-99]()

---

### Integration and CLI Testing

Beyond unit and language tests, the suite validates pipeline merging, cross-file references, and disambiguation contracts.

- **Pipeline integration tests** ensure multiple extracted files merge correctly, preserving graph connectivity and handling incremental updates (`[tests/test_extract.py:76-81]()`). They test cross-file resolution, duplicate node ID disambiguation based on source path (`[tests/test_extract.py:83-122]()`), and stub separation (`[tests/test_extract.py:124-154]()`).
- **Cross-file resolution tests** check that same-named entities in different files do not collide, and references correctly point to canonical definitions to avoid duplication (`[tests/test_extract.py:155-166]()`).
- **Environment and backend isolation tests** (e.g. `[tests/test_backend_env_isolation.py:19-37]()`, `[tests/test_backend_opt_in.py:25-50]()`) verify that LLM configuration options and ambient keys do not interfere with deterministic test executions.

This layer of testing confirms that independent components compose correctly into a working system.

For comprehensive coverage of pipeline-level tests, CLI export, case-sensitivity contracts, and benchmarking, see [Integration & End-to-End Tests](#7.2).

Sources: [tests/test_extract.py:76-166](), [tests/test_backend_env_isolation.py:1-51](), [tests/test_backend_opt_in.py:1-78]()

---

### Continuous Integration (CI) and Automation

Graphify employs automated workflows to maintain code quality, correctness, and security across multiple Python versions and test targets.

**Figure 2: Test Suite Execution Flow**
```mermaid
graph LR
    subgraph "CI & Local Test Runner"
        CLI_Pytest["pytest Execution"]
        Lang_Matrix["tests/test_languages.py Matrix"]
        Extract_Tests["tests/test_extract.py Unit Tests"]
    end

    subgraph "Target Modules"
        Extract_Py["graphify/extract.py"]
        Engine_Py["graphify/extractors/engine.py"]
    end

    CLI_Pytest --> Lang_Matrix
    CLI_Pytest --> Extract_Tests
    Lang_Matrix --> Extract_Py
    Extract_Tests --> Extract_Py
    Extract_Py --> Engine_Py
```
This test workflow guarantees that changes pass tests across environments, generated files are in sync, and regressions are caught early.

Sources: [tests/test_languages.py:1-47](), [tests/test_extract.py:1-50](), [graphify/extract.py:1-35]()

---

### Child Pages

* **[Test Suite & Fixtures](#7.1)**: A deep dive into the test suite organization, including the layout of fixture directories for language pairs, the language matrix tests, and pytest conventions used throughout.
* **[Integration & End-to-End Tests](#7.2)**: Focused coverage of the pipeline-level and CLI integration tests, CLI export validation, hook installation verification, benchmarks, and resolution contract testing.

---

This high-level overview introduces the testing infrastructure components and their interactions ensuring reliability in Graphify’s complex multi-language and multi-stage extraction system.

Sources: [tests/test_languages.py:1-47](), [tests/test_extract.py:1-50](), [graphify/extract.py:1-35]()

---

