<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 7 Testing, CI and Project Governance · fetched 2026-11-16 -->

# Testing, CI and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [retrokit/doctor.py](retrokit/doctor.py)

</details>



## Purpose and Scope

This page provides an overview of the quality gates, test harnesses, continuous integration (CI) workflows, and project governance frameworks established for `retrokit`. The testing and verification subsystem ensures that headless Ghidra orchestration, binary parsing, loader registration, and decompiler analysis remain deterministic and robust across supported platforms (Linux and Windows). 

As a parent page, this section summarizes the validation infrastructure at a high level. Detailed specifications, fixture generation steps, evaluation metrics, and contribution workflows are documented in the respective child pages.

Sources: [.github/workflows/tests.yml:1-88](), [retrokit/doctor.py:1-92]()

---

## 7.1 Test Suite and Fixtures

The testing infrastructure combines standard Python unit tests with end-to-end pipeline integration tests against historical DOS and Win32 executable fixtures. The test suite verifies both the standalone utility modules and the headless Ghidra analysis workflows. The test harness orchestrates fixture building, environment validation via diagnostic checks, and regression profiling.

For details, see [Test Suite and Fixtures](#7.1).

Sources: [.github/workflows/tests.yml:23-81]()

---

## 7.2 Quality Baselines and Evaluation

To prevent regressions in decompiler output quality, symbol recovery, and calling convention detection, `retrokit` utilizes structured performance baselines. Analysis metrics generated during test runs are compared against expected thresholds, tracking metrics such as identified functions, applied data types, and structural signature matches.

For details, see [Quality Baselines and Evaluation](#7.2).

Sources: [.github/workflows/tests.yml:75-79]()

---

## 7.3 CI, Mirroring and Contribution Policy

Continuous integration is managed via GitHub Actions workflows that execute automated unit testing, dependency caching, Ghidra installation, loader compilation, and matrix-based pipeline validation on Ubuntu and Windows runners. Repository operations coordinate synchronization, issue tracking templates, security advisories, and licensing requirements.

For details, see [CI, Mirroring and Contribution Policy](#7.3).

Sources: [.github/workflows/tests.yml:1-88](), [retrokit/doctor.py:1-92]()

---

## Validation and CI Architecture

The following diagram illustrates how natural language verification tasks map to the underlying code entities during continuous integration and local testing (`retrokit doctor`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Environment Validation"] --> B["Loader Installation"]
        B --> C["Pipeline Execution"]
        C --> D["Regression Comparison"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["retrokit/doctor.py:checks()"] --> F["retrokit/ghidra.py:loader_status()"]
        F --> G["tests/run_tests.py"]
        G --> H["tests/baseline.json"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```

*Figure 1: Mapping test verification steps to core code entities.*

Sources: [.github/workflows/tests.yml:67-81](), [retrokit/doctor.py:13-81]()

---

## Diagnostic Pipeline Mapping

The verification workflow leverages automated checks to guarantee that all runtime prerequisites—including Java runtimes, Ghidra installations, Open Watcom specifications, and native tool permissions—are correctly configured before pipeline execution.

```mermaid
graph TD
    subgraph VerificationFlow["Verification Workflow"]
        J1["retrokit doctor"] --> J2["Check Python Version"]
        J1 --> J3["Check Capstone & Pillow"]
        J1 --> J4["Verify Ghidra & Java 21"]
        J1 --> J5["Verify LE/LX Loader & Cspecs"]
        J1 --> J6["Verify Executable Permissions"]
    end

    subgraph ImplementationModules["Implementation Modules"]
        M1["retrokit/doctor.py:checks()"]
        M2["retrokit/ghidra.py:find()"]
        M3["retrokit/ghidra.py:loader_status()"]
        M4["retrokit/paths.py"]
    end

    J2 --> M1
    J3 --> M1
    J4 --> M2
    J5 --> M3
    J6 --> M4
```

*Figure 2: Diagnostic check execution flow and module relationships.*

Sources: [retrokit/doctor.py:13-81]()

---

