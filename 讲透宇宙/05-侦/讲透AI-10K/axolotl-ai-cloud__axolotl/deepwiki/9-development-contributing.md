<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 9 Development & Contributing · fetched 2026-11-19 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [cicd/cicd.sh](cicd/cicd.sh)
- [cicd/cicd_cuda_kernels.sh](cicd/cicd_cuda_kernels.sh)
- [cicd/multigpu.sh](cicd/multigpu.sh)

</details>



This page serves as a high-level guide for developers contributing to Axolotl. It outlines the foundational development practices, quality checks, continuous integration pipelines, testing architectures, and telemetry utilities. 

For detailed information on specific topics, refer to the following child pages:
- **[Development Workflow](#9.1)** — Detailed environment setup, pre-commit hooks, linting with `ruff`, type checking with `mypy`, bandit security scanning, debugging, and agent-docs for AI-assisted development.
- **[CI/CD Pipeline](#9.2)** — GitHub Actions workflows, Docker image builds, test matrix configurations, PyPI release process, nightly builds, and codecov integration.
- **[Testing Framework](#9.3)** — Test organization (unit, integration, E2E, patched, solo), Modal GPU runners, multi-GPU test scenarios, HuggingFace cache CDN extraction, and test fixtures.
- **[Telemetry & Benchmarking](#9.4)** — `TelemetryManager` event tracking, opt-out flags, whitelists, runtime metrics callbacks, and GPU memory benchmarking utilities.

---

## Development Workflow Overview

Axolotl uses modern tooling like `uv` for fast dependency management and virtual environment creation [.github/CONTRIBUTING.md:37-40](). Contributors are expected to install the package in editable mode with development and testing dependencies, and configure `pre-commit` hooks to enforce styling, typing, and security standards before submitting changes [.github/CONTRIBUTING.md:38-41]().

AI-assisted contributions and copilots are supported under strict guidelines requiring human review of the complete diff and transparent disclosure of tools used [.github/CONTRIBUTING.md:102-112](). 

### Development Infrastructure Map

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Environment Setup"
        "Code Linting"
        "Security Scanning"
    end

    subgraph "Code_Entity_Space"
        uv_venv["uv venv"]
        ruff_bin["ruff"]
        bandit_bin["bandit"]
        mypy_bin["mypy"]
    end

    "Environment Setup" --- uv_venv
    "Code Linting" --- ruff_bin
    "Code Linting" --- mypy_bin
    "Security Scanning" --- bandit_bin
```

For details, see [Development Workflow](#9.1).

Sources: [.github/CONTRIBUTING.md:33-45](), [.github/CONTRIBUTING.md:102-112]()

---

## CI/CD Pipeline Overview

The CI/CD pipeline validates every pull request across a matrix of Python and PyTorch versions [url: .github/CONTRIBUTING.md](). Automated scripts such as `cicd/cicd.sh` and `cicd/multigpu.sh` orchestrate single-GPU, multi-GPU, kernel parity, and integration test suites, uploading code coverage metrics to Codecov [cicd/cicd.sh:16-72](), [cicd/multigpu.sh:26-64]().

Docker image builds and scheduled nightly releases ensure that cloud runners have pre-built environments containing necessary CUDA extensions and HuggingFace assets.

For details, see [CI/CD Pipeline](#9.2).

Sources: [cicd/cicd.sh:1-72](), [cicd/multigpu.sh:1-64]()

---

## Testing Framework Overview

Axolotl organizes tests into clear boundaries: unit tests, patched model tests, integration tests, E2E single-GPU runs, and multi-GPU scenarios. GPU-dependent tests are isolated using pytest markers (e.g., `@pytest.mark.gpu`) and executed on specialized runners [.github/CONTRIBUTING.md:47-87]().

Shared HuggingFace model caches are fetched via CDN scripts to accelerate remote CI runners without redundant network overhead [cicd/multigpu.sh:7-22]().

### Testing Architecture Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Unit Test Suite"
        "GPU Integration"
        "Multi-GPU Scenario"
    end

    subgraph "Code_Entity_Space"
        pytest_unit["pytest tests/ (CPU/General)"]
        pytest_e2e["pytest tests/e2e/"]
        multigpu_script["cicd/multigpu.sh"]
    end

    "Unit Test Suite" --- pytest_unit
    "GPU Integration" --- pytest_e2e
    "Multi-GPU Scenario" --- multigpu_script
```

For details, see [Testing Framework](#9.3).

Sources: [.github/CONTRIBUTING.md:47-87](), [cicd/cicd.sh:16-70](), [cicd/multigpu.sh:26-64]()

---

## Telemetry & Benchmarking Overview

Axolotl incorporates telemetry tracking to understand usage patterns and diagnose performance bottlenecks across training runs. The `TelemetryManager` records event metrics while respecting user opt-out flags and whitelists. In addition, benchmarking utilities monitor GPU memory usage and throughput during intensive fine-tuning jobs.

For details, see [Telemetry & Benchmarking](#9.4).

Sources: [AGENTS.md:29-47]()

---

