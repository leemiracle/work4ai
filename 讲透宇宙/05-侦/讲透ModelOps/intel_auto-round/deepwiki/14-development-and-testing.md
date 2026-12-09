<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 14 Development and Testing · fetched 2026-11-28 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/adapt-new-diffusion-model/SKILL.md](.claude/skills/adapt-new-diffusion-model/SKILL.md)
- [.claude/skills/adapt-new-llm/SKILL.md](.claude/skills/adapt-new-llm/SKILL.md)
- [.claude/skills/add-export-format/SKILL.md](.claude/skills/add-export-format/SKILL.md)
- [.claude/skills/add-quantization-datatype/SKILL.md](.claude/skills/add-quantization-datatype/SKILL.md)
- [.claude/skills/add-vlm-model/SKILL.md](.claude/skills/add-vlm-model/SKILL.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [auto_round_extension/ark/auto_round_kernel/sparse_attention.py](auto_round_extension/ark/auto_round_kernel/sparse_attention.py)
- [test/unit/common/algorithms/test_rotation.py](test/unit/common/algorithms/test_rotation.py)

</details>



This document provides an overview of the development workflow, testing infrastructure, and CI/CD pipeline for contributors to the AutoRound project. It guides you through setting up the development environment, running tests locally and in CI, and following contribution guidelines.

For detailed information about specific topics, refer to the child pages:
- Test infrastructure, fixtures, multi-platform suites, and integration tests: see [Test Infrastructure](#14.1)
- CI/CD pipeline configuration, GPU/HPU/XPU pipelines, AI failure analysis, and release process: see [CI/CD Pipeline](#14.2)

---

## Purpose and Scope

This page is intended as a high-level guide for developers contributing to AutoRound. It covers:

- Development environment setup including linting and formatting.
- Overview of the organized test infrastructure covering multiple hardware backends (CPU, CUDA, HPU, XPU, ARK).
- How continuous integration and delivery pipelines operate.
- Pull request preparation and review process.
- Links to deeper guides in child pages.

Detailed technical and configuration specifics are covered in the linked child pages.

---

## Development Environment Setup

### Linting and Formatting

AutoRound enforces code quality with a standardized set of pre-commit hooks defined in `.pre-commit-config.yaml`. These are triggered automatically before commits to ensure consistency.

| Tool     | Purpose             | Configuration Highlights              |
|----------|---------------------|-------------------------------------|
| `black`  | Code formatting     | Line length set to 120               |
| `ruff`   | Linting             | Selected error codes (E4, E7, E9, F, NPY, FURB) |
| `isort`  | Import sorting      | Profile aligned with `black`         |
| `codespell` | Spelling checks  | Excludes some generated files        |
| `bandit` | Security scanning   | Targets `auto_round/` and extensions |

Local installation of `pre-commit` is recommended to automatically run these checks.

### Installing Dependencies

The project supports CPU-only, HPU, CUDA, and other platforms. Dependency installation varies accordingly. In CI environments, the `uv` utility is used for reliable dependency caching and installation.

**Example: CPU environment setup**
```bash
uv pip install -r requirements.txt
uv pip install -r requirements-cpu.txt
uv pip install .
```

**Example: HPU environment setup**
```bash
pip install build
BUILD_HPU_ONLY=1 python -m build
pip install dist/*.whl
pip install -r test/unit/test_hpu/requirements.txt
```

Refer to `.azure-pipelines/template/ut-template.yml` for CI dependency installation commands.

---

## Test Organization

AutoRound organizes tests to run efficiently across multiple hardware platforms. Tests are divided by backend and type (unit, integration, e2e), allowing selective execution in CI and local setups.

### Test Suites and Helpers Mapping

This diagram shows how testing concepts in natural language map to code entities and directories in the project:

**Test Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TestSuites["Hardware Test Suites"]
        UtilityHelpers["Test Helpers & Fixtures"]
        CICD["CI/CD Pipelines"]
    end

    subgraph "Code Entity Space"
        CPU["test/unit/test_cpu/"]
        CUDA["test/unit/test_cuda/"]
        HPU["test/unit/test_hpu/"]
        XPU["test/unit/test_xpu/"]
        ARK["test/unit/test_ark/"]
        AzureYAML[".azure-pipelines/unit-test.yml"]
        CudaYAML[".azure-pipelines/unit-test-cuda.yml"]
    end

    TestSuites -.-> CPU
    TestSuites -.-> CUDA
    TestSuites -.-> HPU
    TestSuites -.-> XPU
    TestSuites -.-> ARK
    CICD -.-> AzureYAML
    CICD -.-> CudaYAML
```
Sources: [.azure-pipelines/unit-test.yml:23-30](), [.azure-pipelines/unit-test-cuda.yml:10-18](), [.azure-pipelines/unit-test-xpu.yml:10-14](), [.azure-pipelines/unit-test-hpu.yml:10-13]()

### Hardware-specific Test Suites

- **CPU tests** reside in `test/unit/test_cpu/`
- **CUDA tests** reside in `test/unit/test_cuda/`
- **HPU tests** reside in `test/unit/test_hpu/`
- **XPU tests** reside in `test/unit/test_xpu/`
- **ARK special tests** reside in `test/unit/test_ark/`

Test helpers and common pytest fixtures support multi-platform testing and can be found throughout `test/` directories.

### Integration and E2E Tests

Integration tests cover compatibility and functionality across core inference frameworks (e.g., LLM-Compressor, vLLM/SGLang, ARK kernels). These tests ensure end-to-end correctness beyond unit tests.

---

## CI/CD Pipeline

### Pipeline Overview

AutoRound uses Azure Pipelines with specialized YAML configurations and scripts. The pipeline runs on a trigger-per-PR basis and splits work by hardware platform:

**CI/CD Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Azure Pipelines"
        Trigger["PR Trigger"]
        BuildLib["Build auto-round-lib"]
        UT["Unit Test Stage"]
        Cov["Collect Coverage"]
    end

    subgraph "Environment Execution"
        RunUT["run_ut.sh (CPU)"]
        RunCUDA["run_cuda_ut.sh (CUDA)"]
        RunXPU["run_ut_xpu.sh (XPU)"]
        RunHPU["run_ut_hpu.sh (HPU)"]
    end

    Trigger --> BuildLib
    BuildLib --> UT
    UT --> Cov
    
    UT -- "CPU Partition" --> RunUT
    UT -- "CUDA Partition" --> RunCUDA
    UT -- "XPU Partition" --> RunXPU
    UT -- "HPU Partition" --> RunHPU
```
Sources: [.azure-pipelines/unit-test.yml:58-90](), [.azure-pipelines/scripts/ut/run_ut.sh:165-180](), [.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh:56-113](), [.azure-pipelines/scripts/ut/run_ut_xpu.sh:122-134](), [.azure-pipelines/scripts/ut/run_ut_hpu.sh:85-93]()

### Test Execution Optimization

- Change-based filtering scripts detect only relevant tests impacted by a PR, speeding up CI runs [.azure-pipelines/scripts/ut/detect_changed_tests.sh:7]().
- CUDA tests are triggered separately and can be requested via GitHub comments in PRs for efficiency [.github/pull_request_template.md:22-23]().

### Coverage and Performance Testing

- Code coverage is collected and aggregated across platforms, ensuring no coverage regressions.
- Periodic performance testing tracks quantization speed and inference latency under real workloads.

---

## Pull Request Process and Contribution Guidelines

### PR Pre-Submission Checklist

Contributors should ensure:

1. All relevant local tests pass on intended platforms (CPU, CUDA, HPU, XPU).
2. Code passes pre-commit linting and formatting hooks.
3. Adequate test coverage is added for new features or fixes.
4. PR does not significantly reduce coverage or introduce flaky tests.
5. CUDA tests are run by triggering `/azp run Unit-Test-CUDA-AutoRound` if CUDA changes are made.

### PR Review Focus

Reviewers will evaluate based on:

- Hardware compatibility: Changes should not break tests outside the target platform.
- Test adequacy: Each feature or bug fix must be properly tested.
- Resource usage: Tests must be efficient and respect CI environment limits.
- Security and code quality: As enforced by linting and pre-commit checks.

### Contribution Governance

- All contributions must be signed off by the author as per Developer Certificate of Origin in `CONTRIBUTING.md`.
- Contributors agree to abide by the Code of Conduct outlined in `CODE_OF_CONDUCT.md`.
- Security vulnerabilities should be reported as detailed in `SECURITY.md`.

---

## Agent Skills for Development

AutoRound includes modular skill documents that guide contributors on adapting the system for new model architectures or formats, e.g.:

- `adapt-new-llm` skill for integrating new LLMs with custom layers or MoE handling.
- `add-vlm-model` skill for supporting new vision-language models with multimodal calibration.
- `adapt-new-diffusion-model` skill for adding new diffusion architectures handling hybrid AR+DiT pipelines.

These modular skill guides assist developers in extending AutoRound’s architecture safely and effectively.

---

## Summary

This page provided a high-level overview of:

- Development environment setup with quality enforcement tools.
- Structured test infrastructure organizing tests by hardware platform.
- CI/CD pipeline execution flow and optimization for multi-platform tests.
- PR process and contribution guidelines ensuring code quality and security.
- Providing links to detailed child pages and skill guides supporting extensibility.

For in-depth guidance, please refer to the child pages:
- [Test Infrastructure](#14.1)
- [CI/CD Pipeline](#14.2)

---

# References and Sources

- `.azure-pipelines/unit-test.yml`
- `.azure-pipelines/unit-test-cuda.yml`
- `.azure-pipelines/scripts/ut/run_ut.sh`
- `.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh`
- `test/unit/test_cpu/`, `test/unit/test_cuda/`, `test/unit/test_hpu/`, `test/unit/test_xpu/`
- `.pre-commit-config.yaml`
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SECURITY.md`
- `.claude/skills/adapt-new-llm/SKILL.md`
- `.claude/skills/add-vlm-model/SKILL.md`
- `.claude/skills/adapt-new-diffusion-model/SKILL.md`

---

# Development and Testing page completed.

---

