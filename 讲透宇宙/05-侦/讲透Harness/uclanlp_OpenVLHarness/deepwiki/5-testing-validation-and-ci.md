<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · page 5 Testing, Validation, and CI · fetched 2026-11-13 -->

# Testing, Validation, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/README.md](tests/README.md)
- [tests/fixtures/README.md](tests/fixtures/README.md)
- [tests/test_config_validation.py](tests/test_config_validation.py)
- [tests/test_local_tools.py](tests/test_local_tools.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the quality infrastructure, test suites, regression testing, and Continuous Integration (CI) pipelines for `OpenVLHarness`. The testing system ensures that agent configurations, tool backends, model protocol adapters, and evaluation runners maintain strict correctness, backward compatibility, and offline test execution guarantees.

For deep technical details, consult the following child pages:
- [Test Suite Layout and Fixtures](#5.1) — Covers the `tests/` directory layout, `conftest.py` rules, offline execution guards, release-contract fixtures, and configuration validation tests.
- [Regression and Reporting Tests](#5.2) — Covers review regressions, grounding score evaluation modes, per-example sidecars, raw trace reporting, and inference retry semantics.
- [Perception Validation Harness and Demo Endpoint](#5.3) — Covers `validation/` scripts, sample reviews, `docs/validation.md`, the demo endpoint documentation, and the GitHub Actions CI workflow.

---

## 5.1. Test Suite Layout and Fixtures

The test infrastructure is partitioned into core unit tests under `tests/` and benchmark evaluation tests under `tests/evaluation/` [tests/README.md:1-8()]. The test suite is designed to execute entirely offline without requiring live GPUs, remote model servers, or external API keys [tests/README.md:15-18()]. This is enforced by `conftest.py`, which strips provider credentials and proxy variables from the environment and blocks non-loopback network connections [tests/README.md:15-18()].

Configuration validation is handled rigorously; every invalid mutation of an agent configuration yields a precise, actionable error message naming the offending option [tests/test_config_validation.py:1-3()]. Frozen reference outputs (`tests/fixtures/`) store captured research outputs (such as old release memory behaviors, capability responses, and protocol formats) to prevent regressions against published paper baselines [tests/fixtures/README.md:1-11()].

```mermaid
graph TD
    A["Test Execution Entrypoint"] --> B["conftest.py (Offline Guard)"]
    B --> C["tests/test_config_validation.py"]
    B --> D["tests/test_local_tools.py"]
    B --> E["tests/fixtures/ (Frozen Reference Outputs)"]
    C --> F["load_agent_config()"]
    D --> G["Zoom_In_Tool & interpret_camera_trajectory"]
    E --> H["memory_old_release.json & capabilities/"]

    sub5.1["For details, see Test Suite Layout and Fixtures (#5.1)"]
    style sub5.1 fill:none,stroke:none
```
*Diagram 1: Test Suite Layout and Fixture Architecture bridging test runners to configuration validation and reference files.*

Sources: `tests/README.md:1-18()`, `tests/test_config_validation.py:1-83()`, `tests/fixtures/README.md:1-22()`, `tests/test_local_tools.py:1-13()`

For details, see [Test Suite Layout and Fixtures](#5.1).

---

## 5.2. Regression and Reporting Tests

Regression tests monitor agent reasoning quality, grounding accuracy, tool failure recovery, and trace serialization consistency. Because `OpenVLHarness` supports complex multi-turn execution loops with multimodal memory updates, test suites validate that intermediate visual states (`input_image_N`, `tool_generated_image_N`) and VirtualCall records do not drift across updates.

Additionally, reporting utilities and per-example sidecars capture raw execution traces, facilitating post-hoc analysis of agent failures, retry behaviors, and API degradation metrics.

```mermaid
graph TD
    A["Evaluation Runner"] --> B["Per-Example Sidecars"]
    A --> C["Raw Trace Exporter"]
    B --> D["Grounding Score Modes"]
    C --> E["Inference Retry Behavior"]
    D --> F["Review Regression Check"]

    sub5.2["For details, see Regression and Reporting Tests (#5.2)"]
    style sub5.2 fill:none,stroke:none
```
*Diagram 2: Regression Testing and Reporting Flow associating runtime artifacts with validation metrics.*

Sources: `tests/README.md:1-8()`

For details, see [Regression and Reporting Tests](#5.2).

---

## 5.3. Perception Validation Harness and Demo Endpoint

Automated continuous integration is managed via GitHub Actions `.github/workflows/tests.yml`, which executes linting via `ruff` and runs pytest across a matrix of Python versions (`3.10`, `3.11`, `3.12`, `3.13`) using different optional dependency bundles (`test`, `test,server,eval`) [.github/workflows/tests.yml:1-49()]. 

Beyond core unit tests, the repository includes a perception validation harness (`validation/`), sample review documentation (`docs/validation.md`), and demonstration endpoint guides that verify GPU-backed perception services (such as SAM3, GroundingDINO, and OCR) against standardized visual queries.

```mermaid
graph TD
    A["GitHub Actions Workflow (.github/workflows/tests.yml)"] --> B["Lint Job (ruff check)"]
    A --> C["Test Matrix (Python 3.10-3.13)"]
    C --> D["Optional Extras (test, server, eval)"]
    C --> E["Perception Validation Harness (validation/)"]
    E --> F["Demo Endpoint Documentation (docs/validation.md)"]

    sub5.3["For details, see Perception Validation Harness and Demo Endpoint (#5.3)"]
    style sub5.3 fill:none,stroke:none
```
*Diagram 3: CI Pipeline and Validation Infrastructure mapping GitHub Actions workflows to code entity checks.*

Sources: `.github/workflows/tests.yml:1-49()`

For details, see [Perception Validation Harness and Demo Endpoint](#5.3).

---

