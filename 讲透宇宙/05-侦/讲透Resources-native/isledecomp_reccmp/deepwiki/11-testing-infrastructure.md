<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 11 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/install.yml](.github/workflows/install.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [reccmp/ghidra/importer/ghidra_helper.py](reccmp/ghidra/importer/ghidra_helper.py)
- [reccmp/ghidra/importer/importer.py](reccmp/ghidra/importer/importer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/ghidra_integration_test_setup.py](tests/ghidra_integration_test_setup.py)
- [tests/helpers.py](tests/helpers.py)

</details>



The **Testing Infrastructure** for `reccmp` ensures the reliability of binary parsing, symbol ingestion, and assembly comparison across multiple platforms and Python versions. It combines standard unit testing, specialized integration tests involving Ghidra and real-world binaries, and an automated CI/CD pipeline.

### Testing Overview

The test suite is built on `pytest` [tests/conftest.py:4](), covering low-level instruction sanitization, PE/NE binary loading [tests/conftest.py:95](), and high-level Ghidra integration workflows [tests/ghidra_integration_test_setup.py:46]().

#### Core Test Components
*   **Unit Tests**: Focused on individual modules like `DecompParser`, `PEImage`, and instruction sanitization.
*   **Integration Tests**: Use real binaries (e.g., `LEGO1.DLL`, `SKI.EXE`) to verify end-to-end workflows via `bin_loader` [tests/conftest.py:54]().
*   **Ghidra Integration Tests**: Utilize `HeadlessPyGhidraLauncher` to launch headless Ghidra instances and verify symbol/type importation via `GhidraTypeTestHelper` and `GhidraFunctionTestHelper` [tests/ghidra_integration_test_setup.py:62,149,171]().
*   **Playwright E2E Tests**: Verify the interactive HTML reports rendered by `reccmp-aggregate` [.github/workflows/playwright.yml:26,45]().

#### Test Execution Flow
The following diagram illustrates how `pytest` interacts with custom fixtures and external binaries during a test run.

**Test System Interaction**
```mermaid
graph TD
    subgraph "PytestEnvironment"
        PY["pytest"]
        CFG["tests/conftest.py"]
        BIN_L["fixture_loader"]
        GH_L["fixture_ghidra_loader"]
    end

    subgraph "ExternalDependencies"
        GH["GhidraHeadless"]
        BF["binfiles"]
    end

    subgraph "TestHelpers"
        GTH["GhidraTypeTestHelper"]
        GFH["GhidraFunctionTestHelper"]
    end

    PY --> CFG
    CFG --> BIN_L
    CFG --> GH_L
    BIN_L -.-> BF
    GH_L -.-> GH
    GH_L --> GTH
    GH_L --> GFH
```
Sources: [tests/conftest.py:33-110](), [tests/ghidra_integration_test_setup.py:149-186]()

---

### Unit Tests and Test Helpers

The unit testing infrastructure relies on custom fixtures and mock objects to simulate binary data, PDB structures, and Ghidra environment states.

*   **Binary Loading and Hashing**: The `bin_loader` fixture in `tests/conftest.py` manages discovery and SHA-256 validation (`check_hash`) for sample binaries [tests/conftest.py:48-85]().
*   **Ghidra Program Fixtures**: The `ghidra_program` and `ghidra` fixtures handle headless initialization, database caching in pytest cache directories, and transaction rollbacks (`transaction.abort()`) to isolate tests [tests/conftest.py:112-151](), [tests/ghidra_integration_test_setup.py:46-147]().
*   **Test Helpers**: `GhidraTypeTestHelper` and `GhidraFunctionTestHelper` supply wrapped parser and compare instances for injecting types and altering function definitions [tests/ghidra_integration_test_setup.py:149-186]().

For details, see [Unit Tests and Test Helpers](#11.1).

Sources: [tests/conftest.py:33-164](), [tests/ghidra_integration_test_setup.py:46-186]()

---

### CI/CD Workflows

The project uses GitHub Actions workflows to enforce code formatting, run linters, and verify cross-platform test coverage.

| Workflow | Tools / Actions | Purpose |
| :--- | :--- | :--- |
| **Format** | `black`, `pylint`, `mypy`, `codespell`, `Biome` | Static analysis, linting, and type-checking for Python and JS [.github/workflows/format.yml:23-70]() |
| **Test** | `pytest`, `actions/cache` | Runs unit tests across Windows/Linux on Python 3.10–3.14 [.github/workflows/unittest.yml:10-47]() |
| **Binfiles** | `binfiles.yml` | Prepares and caches sample binaries for downstream test jobs [.github/workflows/unittest.yml:6-8]() |
| **Playwright** | `Playwright`, `reccmp-aggregate` | Executes end-to-end UI verification against generated HTML reports [.github/workflows/playwright.yml:26-45]() |

#### Workflow Relationship
```mermaid
graph LR
    subgraph "Validation"
        F[".github/workflows/format.yml"]
    end

    subgraph "TestingPipeline"
        B[".github/workflows/binfiles.yml"]
        U[".github/workflows/unittest.yml"]
        P[".github/workflows/playwright.yml"]
    end

    B --> U
    B --> P
    F -.-> U
```
Sources: [.github/workflows/format.yml:1-70](), [.github/workflows/unittest.yml:1-47](), [.github/workflows/playwright.yml:1-52]()

For details, see [CI/CD Workflows](#11.2).

---

### Dependencies

Testing and code quality checks rely on dedicated dependencies alongside the main package requirements.

*   **Format & Lint Tools**: `black`, `pylint`, `mypy`, `codespell` executed in `.github/workflows/format.yml` [.github/workflows/format.yml:23-48]().
*   **Python Range**: Python versions `3.10` through `3.14` are targeted in test matrices [.github/workflows/unittest.yml:18]().
*   **Node.js Tools**: `npm` dependencies, Biome, and Playwright browsers are used for Web UI and E2E validation [.github/workflows/format.yml:57-65](), [.github/workflows/playwright.yml:28-40]().

Sources: [.github/workflows/format.yml:13-65](), [.github/workflows/unittest.yml:15-22](), [.github/workflows/playwright.yml:15-40]()

---

