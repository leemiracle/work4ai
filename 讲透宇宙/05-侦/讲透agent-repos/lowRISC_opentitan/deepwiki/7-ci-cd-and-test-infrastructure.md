<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 7 CI/CD and Test Infrastructure · fetched 2026-11-19 -->

# CI/CD and Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-env/action.yml](.github/actions/prepare-env/action.yml)
- [.github/actions/prepare-nix/action.yml](.github/actions/prepare-nix/action.yml)
- [.github/actions/publish-bazel-test-results/action.yml](.github/actions/publish-bazel-test-results/action.yml)
- [.github/workflows/bitstream.yml](.github/workflows/bitstream.yml)
- [.github/workflows/cherrypick.yml](.github/workflows/cherrypick.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/fpga.yml](.github/workflows/fpga.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/nix-cache.yml](.github/workflows/nix-cache.yml)
- [.github/workflows/pr_change_check.yml](.github/workflows/pr_change_check.yml)
- [BUILD.bazel](BUILD.bazel)
- [ci/jobs/quick-lint.sh](ci/jobs/quick-lint.sh)
- [ci/jobs/slow-lint.sh](ci/jobs/slow-lint.sh)
- [ci/lint/lib.sh](ci/lint/lib.sh)
- [ci/lint/ruff-ci.toml](ci/lint/ruff-ci.toml)
- [ci/lint/run.sh](ci/lint/run.sh)
- [ci/scripts/exec-check.sh](ci/scripts/exec-check.sh)
- [ci/scripts/sanitize-xml.py](ci/scripts/sanitize-xml.py)
- [ci/scripts/slang-lint.sh](ci/scripts/slang-lint.sh)
- [ci/scripts/validate_testplans.sh](ci/scripts/validate_testplans.sh)
- [hw/tool_requirements.py](hw/tool_requirements.py)
- [third_party/README.md](third_party/README.md)
- [util/get_workspace_status.sh](util/get_workspace_status.sh)
- [util/sh/scripts/run-shellcheck.sh](util/sh/scripts/run-shellcheck.sh)

</details>



## Purpose and Scope

This document provides a high-level overview of the continuous integration, linting, bitstream caching, and test pipelines used in the OpenTitan project. The CI/CD infrastructure is designed to balance developer iteration speed with rigorous validation across multiple execution targets, including software simulators, Verilator models, and physical FPGA hardware (such as CW310 and CW340 boards).

For detailed technical explanations, implementation specifics, and runner configurations, refer to the following child pages:
- [GitHub Actions Workflows](#7.1)
- [Bitstream Management and Caching](#7.2)
- [FPGA Testing Pipeline](#7.3)

Sources: [.github/workflows/ci.yml:1-178](), [.github/workflows/nightly.yml:1-179]()

---

## CI/CD Workflow Architecture

The OpenTitan continuous integration system relies on GitHub Actions workflows (`.github/workflows/ci.yml` and `.github/workflows/nightly.yml`) supported by reusable composite actions (`.github/actions/prepare-env/action.yml`, `.github/actions/prepare-nix/action.yml`, and `.github/actions/publish-bazel-test-results/action.yml`). Pull requests run fast lint hygiene and code style checks (`quick_lint`), while merge queues and nightly schedules execute resource-intensive hardware builds and extensive test suites.

### CI Actions and Workflows Overview

```mermaid
graph TB
    subgraph "Workflow Space"
        CI_YML[".github/workflows/ci.yml"]
        NIGHTLY_YML[".github/workflows/nightly.yml"]
        FPGA_YML[".github/workflows/fpga.yml"]
        BITSTREAM_YML[".github/workflows/bitstream.yml"]
    end
    
    subgraph "Action Space"
        PREP_ENV[".github/actions/prepare-env/action.yml"]
        PREP_NIX[".github/actions/prepare-nix/action.yml"]
        PUBLISH_RES[".github/actions/publish-bazel-test-results/action.yml"]
    end
    
    CI_YML --> PREP_NIX
    CI_YML --> PREP_ENV
    NIGHTLY_YML --> FPGA_YML
    BITSTREAM_YML --> PREP_ENV
    FPGA_YML --> PUBLISH_RES
```

For details, see [GitHub Actions Workflows](#7.1).

Sources: [.github/workflows/ci.yml:1-178](), [.github/workflows/nightly.yml:1-179](), [.github/actions/prepare-env/action.yml:1-150](), [.github/actions/publish-bazel-test-results/action.yml:1-75]()

---

## Bitstream Management and Caching

Because FPGA synthesis with Vivado is computationally expensive and time-consuming, OpenTitan employs a centralized GCP bucket caching mechanism managed by `rules/scripts/bitstreams_workspace.py` and invoked via `.github/workflows/bitstream.yml`. The build strategy selector (`ci/scripts/get-bitstream-strategy.sh`) inspects git diffs to decide whether hardware-relevant files have changed. If no relevant changes are detected, a pre-compiled bitstream archive is fetched from the cache, bypassing hours of Vivado synthesis.

### Bitstream Strategy and Caching Pipeline

```mermaid
graph LR
    subgraph "Cache Logic"
        BITSTREAM_YAML[".github/workflows/bitstream.yml"]
        STRATEGY_SCRIPT["ci/scripts/get-bitstream-strategy.sh"]
        WORKSPACE_PY["rules/scripts/bitstreams_workspace.py"]
    end
    
    subgraph "Build Targets"
        VIVADO_BUILD["Vivado Synthesis"]
        GCS_BUCKET["GCS Bucket Cache"]
    end
    
    BITSTREAM_YAML --> STRATEGY_SCRIPT
    STRATEGY_SCRIPT -->|Check Diffs| WORKSPACE_PY
    WORKSPACE_PY -->|Cache Hit| GCS_BUCKET
    WORKSPACE_PY -->|Cache Miss| VIVADO_BUILD
```

For details, see [Bitstream Management and Caching](#7.2).

Sources: [.github/workflows/bitstream.yml:1-118](), [rules/scripts/bitstreams_workspace.py:1-63](), [ci/scripts/get-bitstream-strategy.sh:1-40]()

---

## FPGA Testing Pipeline

The FPGA testing pipeline is orchestrated by `.github/workflows/fpga.yml` and driven by helper scripts such as `ci/scripts/run-fpga-tests.sh` and `ci/scripts/run-bazel-test-query.sh`. Tests are selected using Bazel tag filters (`tag_filters`) corresponding to test suites like `cw310_test_rom`, `cw340_rom`, `cw340_sival`, and manufacturing tests. Interfacing with physical hardware boards relies heavily on `//sw/host/opentitantool` to handle device programming, console logging, and transport management.

### FPGA Test Execution Architecture

```mermaid
graph TB
    subgraph "Orchestration Space"
        FPGA_YML[".github/workflows/fpga.yml"]
        RUN_TESTS["ci/scripts/run-fpga-tests.sh"]
        QUERY_SCRIPT["ci/scripts/run-bazel-test-query.sh"]
    end
    
    subgraph "Execution & Reporting"
        OPENTITANTOOL["//sw/host/opentitantool"]
        PUBLISH_ACTION[".github/actions/publish-bazel-test-results/action.yml"]
    end
    
    FPGA_YML --> QUERY_SCRIPT
    FPGA_YML --> RUN_TESTS
    RUN_TESTS --> OPENTITANTOOL
    RUN_TESTS --> PUBLISH_ACTION
```

For details, see [FPGA Testing Pipeline](#7.3).

Sources: [.github/workflows/fpga.yml:1-171](), [ci/scripts/run-fpga-tests.sh:1-59](), [.github/actions/publish-bazel-test-results/action.yml:1-75]()

---

