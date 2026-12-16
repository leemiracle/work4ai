<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 6 Testing · fetched 2026-11-22 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/special_sanity/__init__.py](tests/special_sanity/__init__.py)

</details>



The RL-Insight test suite ensures the reliability of the performance analysis pipeline and maintains high code quality standards through automated checks. The suite is divided into three primary categories: unit tests for individual modules, end-to-end (E2E) integration tests using real fixture data, and sanity checks for repository health and CI/CD compliance.

For details on specific test suites, see the child pages:
- [Parser, Visualizer, and Monitor Unit Tests](#6.1)
- [End-to-End Tests](#6.2)
- [Sanity and CI Checks](#6.3)

---

## Test Suite Structure

The testing infrastructure is built on `pytest`, utilizing a modular directory structure under `tests/` to separate functional tests from maintenance scripts.

| Category | Directory | Primary Tool | Description |
|:---|:---|:---|:---|
| **Parser & Visualizer Unit Tests** | `tests/recipe/parser/`, `tests/recipe/data/` | `pytest` | Validates individual components like `MstxClusterParser`, `TorchClusterParser`, `MemoryClusterParser`, and `DataChecker`. |
| **Monitor Unit Tests** | `tests/monitor/ut/` | `pytest` | Validates the online monitoring stack including `MetricRegistry`, `MonitorHubActor`, and `OpenTelemetryTraceCollector`. |
| **End-to-End Tests** | `tests/recipe/special_e2e/` | `pytest` | Validates the full `recipe.main` execution flow using static data fixtures (MSTX, Torch, NVTX, GMM, Memory). |
| **Sanity & CI** | `tests/special_sanity/` | Custom Scripts | Validates PR titles, descriptions, and license headers. |

### Component Mapping
The following diagram illustrates how the test entities relate to the core system components across both the offline Recipe and online Monitoring subsystems, bridging natural language intent to code entities.

**Test-to-System Mapping**
```mermaid
graph TD
    subgraph "TestSpace"
        T1["TestMstxClusterParser"]
        T2["TestMemoryClusterParser"]
        T3["test_metric_registry"]
        T4["test_apply_event"]
        T5["test_record_span"]
        T6["test_mstx_e2e"]
        T7["SanityScripts"]
    end

    subgraph "CodeEntitySpace"
        C1["MstxClusterParser"]
        C2["MemoryClusterParser"]
        C3["MetricRegistry"]
        C4["MonitorHubActor"]
        C5["OpenTelemetryTraceCollector"]
        C6["recipe.main.main"]
        C7["GitHubActions"]
    end

    T1 -.->|tests| C1
    T2 -.->|tests| C2
    T3 -.->|tests| C3
    T4 -.->|tests| C4
    T5 -.->|tests| C5
    T6 -.->|invokes| C6
    T7 -.->|validates| C7
```
Sources: [tests/__init__.py:1-13]()

---

## Parser, Visualizer, and Monitor Unit Tests

These tests focus on the data processing integrity of the `recipe.parser`, `recipe.visualizer`, and `recipe.data` modules, as well as the core components of the online monitoring stack. They utilize complex fixtures to simulate profiler outputs and verify system behavior.

*   **Recipe Unit Tests**: These tests, located in `tests/recipe/parser/` and `tests/recipe/data/`, validate that `MstxClusterParser`, `TorchClusterParser`, `NvtxClusterParser`, `MemoryClusterParser`, and `GmmParser` correctly interpret profiler outputs and extract event timings. They also cover the `DataChecker` and `ValidationRule` logic, and the static image generation of `RLTimelinePNGVisualizer`.
*   **Monitor Unit Tests**: The `tests/monitor/ut/` suite ensures the reliability of the online observability stack. This includes verifying `MetricRegistry`, `MonitorHubActor`, `OpenTelemetryTraceCollector`, and client communication. Public API functions and context managers are validated for telemetry state and tracing.
*   **Monitor Stress Testing**: The `tests/monitor/test_monitor_stress.py` script evaluates the system under high concurrency to measure latency and throughput ceilings. The findings from these tests are documented in `stress_test_report.md`.

For details, see [Parser, Visualizer, and Monitor Unit Tests](#6.1).

Sources: [tests/__init__.py:1-13]()

---

## End-to-End Tests

The `special_e2e` suite performs integration smoke tests by invoking the full pipeline. Unlike unit tests that use mocks, these tests point the `main()` function to real data fixtures.

*   **Recipe End-to-End Tests**: Located in `tests/recipe/special_e2e/`, these tests invoke the full `recipe.main.main` function, which initializes the `OfflineInsightPipeline`. They utilize real-world profiler and tensor dump directory structures for MSTX, Torch, NVTX, GMM, and Memory stored in `data/recipe/`. The suite verifies that the final output files, such as `rl_timeline.html`, `gmm_heatmap.png`, or `memory_timeline_*.html`, are successfully generated in the output directory.
*   **Monitor Smoke Test**: A basic smoke test in `tests/monitor/special_e2e/test_monitor_smoke.py` ensures the online stack can initialize and receive events in a real environment. This test involves installing and starting the `rl-insight` server services (Prometheus, Tempo, Grafana) and then verifying their readiness before running the smoke test.

For details, see [End-to-End Tests](#6.2).

Sources: [tests/__init__.py:1-13]()

---

## Sanity and CI Checks

Specialized scripts and workflows ensure project conventions and maintain repository health.

*   **Sanity Checks**: The `tests/special_sanity/` directory [tests/special_sanity/__init__.py:1-13]() contains scripts like `check_pr_title.py` which validates Pull Request titles against a regex for allowed modules and types (e.g., `feat`, `fix`), `check_pr_description.py` which ensures that the PR body has been updated from the default template, and `check_license.py` for license header validation.
*   **Documentation Checks**: `tests/doc/test_docs_urls.py` ensures that all documentation links remain valid.
*   **Pre-commit Hooks**: The project uses `ruff` for linting/formatting, `mypy` for type checking, and `check-license` as part of its pre-commit hook set. These hooks help maintain code quality before commits are made.

For details, see [Sanity and CI Checks](#6.3).

Sources: [tests/__init__.py:1-13](), [tests/special_sanity/__init__.py:1-13]()

---

## Execution Flow

The test execution logic bridges developer intent to execution registries across subsystems.

**Execution Logic Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL["RunMonitorTests"]
    end

    subgraph "CodeEntitySpace"
        CE1["pytest"]
        CE2["rl_insight.api"]
        CE3["MonitorRayClient"]
        CE4["MonitorHubActor"]
        CE5["MetricRegistry"]
    end

    NL --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5
```
Sources: [tests/__init__.py:1-13]()

---

## Running Tests

To run the full suite locally, ensure the project is installed in editable mode and test dependencies from `tests/requirements.txt` are satisfied [tests/requirements.txt:1-3]().

```bash
# Install dependencies
pip install -e ".[recipe,test]"

# Run recipe parser unit tests
pytest -s -x tests/recipe/parser

# Run recipe data checker unit tests
pytest -s -x tests/recipe/data

# Run recipe e2e tests
pytest -s -x tests/recipe/special_e2e

# Run monitor unit tests
pytest -s -x tests/monitor/ut

# Run monitor smoke test (requires server installation and start)
# rl-insight server install
# rl-insight server start --detach
pytest -s -v tests/monitor/special_e2e/test_monitor_smoke.py

# Run monitor stress test
python tests/monitor/test_monitor_stress.py
```
Sources: [tests/requirements.txt:1-3](), [tests/__init__.py:1-13](), [tests/special_sanity/__init__.py:1-13]()

---

