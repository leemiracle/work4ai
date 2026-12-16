<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 11 Testing, Benchmarking & CI/CD · fetched 2026-11-19 -->

# Testing, Benchmarking & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [.github/ISSUE_TEMPLATE/2-feature-request.yml](.github/ISSUE_TEMPLATE/2-feature-request.yml)
- [.github/ISSUE_TEMPLATE/3-documentation.yml](.github/ISSUE_TEMPLATE/3-documentation.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/contributing/ARCHITECTURE.md](.github/contributing/ARCHITECTURE.md)
- [.github/contributing/CODING_CONVENTIONS.md](.github/contributing/CODING_CONVENTIONS.md)
- [.github/contributing/EXAMPLES.md](.github/contributing/EXAMPLES.md)
- [.github/contributing/PULL_REQUESTS.md](.github/contributing/PULL_REQUESTS.md)
- [.github/contributing/TESTING.md](.github/contributing/TESTING.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/alarm.yml](.github/workflows/alarm.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/generic.yml](.github/workflows/generic.yml)
- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/scripts/production_build.sh](.github/workflows/scripts/production_build.sh)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CODING_GUIDELINES.md](CODING_GUIDELINES.md)
- [genesis/utils/usd/usd_bake.py](genesis/utils/usd/usd_bake.py)

</details>



Genesis maintains a rigorous infrastructure for physics validation, performance monitoring, and automated deployment. This ensures that changes to the core `quadrants` kernels or the `Simulator` logic do not introduce physical inaccuracies or performance regressions.

## System Overview

The testing and CI/CD infrastructure is divided into three main layers: local unit testing via `pytest`, performance benchmarking with telemetry, and cloud-based CI/CD orchestration.

### 1. Physics Validation & Test Suite
The core test suite focuses on physical correctness and consistency. It includes automated comparisons against MuJoCo for rigid body dynamics, gradient checks for differentiable simulation, and specialized tests for deformable materials (MPM, SPH, PBD).

For details, see [Physics Validation & Test Suite](#11.1).

Sources: [.github/workflows/generic.yml:148-150]()

### 2. Performance Benchmarking & Alarms
Genesis tracks performance metrics (FPS, Compile Time, Memory) across various robot models and solvers, uploading telemetry to Weights & Biases (W&B) and checking regressions via automated alarm scripts.

For details, see [Performance Benchmarking & Regression Alarms](#11.2).

Sources: [.github/workflows/alarm.yml:84-107]()

### 3. CI/CD Workflows
The CI pipeline is orchestrated via GitHub Actions, utilizing high-performance nodes and container environments for testing.

Sources: [.github/workflows/production.yml:59-67](), [.github/workflows/generic.yml:17-26]()

---

## Code Entity Mapping

The following diagrams illustrate the relationship between workflow definitions, testing scripts, and contribution policy documents.

### CI/CD Orchestration to Code Mapping
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        production_yml[".github/workflows/production.yml"] --> production_build_sh["production_build.sh"]
        alarm_yml[".github/workflows/alarm.yml"] --> alarm_py["alarm.py"]
        generic_yml[".github/workflows/generic.yml"] --> pytest_cli["pytest"]
    end

    subgraph "Testing & Monitoring Space"
        production_build_sh --> pytest_run["pytest (tests/)"]
        pytest_run --> test_rigid_benchmarks["test_rigid_benchmarks.py"]
        pytest_run --> test_rigid_physics["test_rigid_physics.py"]
    end

    subgraph "Metrics & Telemetry"
        test_rigid_benchmarks --> wandb_telemetry["W&B"]
        alarm_py --> wandb_telemetry
        alarm_py --> runtime_fps_csv["runtime_fps.csv"]
    end

    style production_yml stroke-dasharray: 5 5
    style alarm_yml stroke-dasharray: 5 5
    style generic_yml stroke-dasharray: 5 5
```
Sources: [.github/workflows/production.yml:1-10](), [.github/workflows/alarm.yml:94-107](), [.github/workflows/generic.yml:148-151]()

### Contribution and Coding Standards Mapping
```mermaid
graph TD
    subgraph "Policy & Guidelines Space"
        pull_requests_md["PULL_REQUESTS.md"] --> pre_commit["pre-commit"]
        coding_guidelines_md["CODING_GUIDELINES.md"] --> claude_md["CLAUDE.md"]
    end

    subgraph "Validation Space"
        pre_commit --> pytest_suite["pytest"]
        claude_md --> code_quality_checks["code_quality_checks"]
    end

    style pull_requests_md stroke-dasharray: 5 5
    style coding_guidelines_md stroke-dasharray: 5 5
```
Sources: [.github/contributing/PULL_REQUESTS.md:45-60](), [CLAUDE.md:1-48]()

---

## Contribution Guidelines & Coding Conventions

Contributors must adhere to strict guidelines specified in [.github/contributing/PULL_REQUESTS.md]() and `CLAUDE.md`. Key policies include:
- **No `getattr` / `hasattr`**: Use `None` initialization and `isinstance` checks instead [CLAUDE.md:5]().
- **Exact memory allocation**: Preallocation based on max size is prohibited; allocate the exact memory needed [CLAUDE.md:8]().
- **No reallocating quadrants data structures**: Size it once, when everything that determines its size is known [CLAUDE.md:9]().
- **Strongly typed structures**: Plain dicts for packing attributes are prohibited; use dataclasses or `NamedTuples` [CLAUDE.md:10]().
- **Vectorized operations**: Keep interop data as torch tensors or numpy arrays; numpy implementations must be fully vectorized [CLAUDE.md:7]().

Sources: [.github/contributing/PULL_REQUESTS.md:45-75](), [CLAUDE.md:1-36]()

---

## Related Pages
- [Physics Validation & Test Suite](#11.1)
- [Performance Benchmarking & Regression Alarms](#11.2)
- [Getting Started & Installation](#1.1)

---

