<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 16 Release and Deployment Automation · fetched 2026-11-22 -->

# Release and Deployment Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/ci-workflow-guide/SKILL.md](.agents/skills/ci-workflow-guide/SKILL.md)
- [.agents/skills/rerun-test/SKILL.md](.agents/skills/rerun-test/SKILL.md)
- [.github/FOLDER_README.md](.github/FOLDER_README.md)
- [.github/actions/setup-amd-ci/action.yml](.github/actions/setup-amd-ci/action.yml)
- [.github/workflows/_pr-test-stage.yml](.github/workflows/_pr-test-stage.yml)
- [.github/workflows/nightly-test-nvidia.yml](.github/workflows/nightly-test-nvidia.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/release-whl-deepgemm.yml](.github/workflows/release-whl-deepgemm.yml)
- [.github/workflows/rerun-test.yml](.github/workflows/rerun-test.yml)
- [.github/workflows/run-cpu-ci.yml](.github/workflows/run-cpu-ci.yml)
- [.github/workflows/slash-command-handler.yml](.github/workflows/slash-command-handler.yml)
- [docs/docs/developer_guide/contribution_guide.mdx](docs/docs/developer_guide/contribution_guide.mdx)
- [python/sglang/test/ascend/disaggregation_utils.py](python/sglang/test/ascend/disaggregation_utils.py)
- [python/sglang/test/ascend/e2e/__init__.py](python/sglang/test/ascend/e2e/__init__.py)
- [python/sglang/test/muse_spark_utils.py](python/sglang/test/muse_spark_utils.py)
- [scripts/ci/amd_suites.py](scripts/ci/amd_suites.py)
- [scripts/ci/opt_in_ci_tiers.json](scripts/ci/opt_in_ci_tiers.json)
- [scripts/ci/partition_rerun_tests.py](scripts/ci/partition_rerun_tests.py)
- [scripts/ci/run_rerun_tests.sh](scripts/ci/run_rerun_tests.sh)
- [scripts/ci/utils/slash_command_handler.py](scripts/ci/utils/slash_command_handler.py)
- [scripts/ci/utils/update_rerun_test_status.py](scripts/ci/utils/update_rerun_test_status.py)
- [scripts/lint/check_opt_in_ci_tiers.py](scripts/lint/check_opt_in_ci_tiers.py)
- [test/registered/e2e/models/test_beam_10_b200_pd.py](test/registered/e2e/models/test_beam_10_b200_pd.py)
- [test/registered/e2e/models/test_muse_spark_12_b300_pd.py](test/registered/e2e/models/test_muse_spark_12_b300_pd.py)
- [test/registered/e2e/models/test_muse_spark_unified_memory.py](test/registered/e2e/models/test_muse_spark_unified_memory.py)

</details>



## Purpose and scope

This parent page provides a high-level overview of the release automation and deployment pipelines for Python wheels, deep-extension packages (such as DeepGEMM), and Docker images within SGLang. The infrastructure relies on GitHub Actions workflows—such as [.github/workflows/release-whl-deepgemm.yml]()—and container specifications to package custom kernels, core runtimes, and optimized execution environments.

For installation and local deployment procedures, see [Installation and Deployment](#2).

Sources: [.github/workflows/release-whl-deepgemm.yml:1-45](), [docker/Dockerfile:1-35]()

---

## Overview

Release automation separates artifact compilation from publishing. Build workflows compile target-specific binaries across architecture and Python version matrices (such as `x86_64` and `aarch64` architectures), run validation test suites on specialized GPU runners via jobs like `test-cu130`, and upload verified artifacts to PyPI or GitHub release assets.

Container deployment pipelines complement wheel automation by building multi-stage Docker images tailored for specific hardware configurations using tools like `uv` for isolated package environments.

### Release Architecture Overview
```mermaid
flowchart LR
    WorkflowTrigger["WorkflowDispatch"] --> KernelWorkflow[".github/workflows/release-whl-deepgemm.yml"]
    KernelWorkflow --> BuildMatrix["build-cu130-matrix"]
    BuildMatrix --> BuildScript["build_sgl_deep_gemm.sh"]
    BuildMatrix --> TestJob["test-cu130"]
    TestJob --> PyPIUpload["PyPIAndGitHubRelease"]
```
Sources: [.github/workflows/release-whl-deepgemm.yml:1-105]()

---

## Wheel Build and Release Pipeline

SGLang builds and releases multiple wheel packages, including the core framework (`sglang`), `sgl-kernel`, and extension packages like `sgl-deep-gemm`. The build scripts handle compiler flags, architecture targeting (e.g., `sm90`, `sm100`), and PyTorch ABI linking as defined in configuration files like `python/pyproject.toml` [python/pyproject.toml:1-10]().

For detailed documentation on the sgl-kernel wheel builds, platform matrices, and release workflows, see [Wheel Build and Release Pipeline](#16.1).

| Configuration / Script | Target Component | Purpose |
|---|---|---|
| `python/pyproject.toml` | Core `sglang` | Metadata, project dependencies, and build-system definitions [python/pyproject.toml:1-15]() |
| `.github/workflows/release-whl-deepgemm.yml` | `sgl-deep-gemm` | Compilation and test-gated release workflow for DeepGEMM custom CUDA kernels [.github/workflows/release-whl-deepgemm.yml:1-50]() |

Sources: [python/pyproject.toml:1-15](), [.github/workflows/release-whl-deepgemm.yml:1-50]()

---

## Docker Build and Release Pipeline

Container image generation uses multi-stage Dockerfiles to isolate build toolchains from runtime environments. These pipelines ensure that dependencies such as `torch`, `flashinfer`, and custom kernels are correctly pinned and compiled against matching CUDA driver versions, leveraging BuildKit parallel builder stages.

For detailed documentation on container variants, multi-stage build scripts, and cross-platform publishing, see [Docker Build and Release Pipeline](#16.2).

### Docker Build Pipeline Scope
```mermaid
flowchart LR
    DockerContext["ContainerSource"] --> DockerBase["docker/Dockerfile"]
    DockerBase --> ParallelStages["ParallelBuilderStages"]
    ParallelStages --> RuntimeArtifact["RuntimeContainerImage"]
```
Sources: [docker/Dockerfile:1-40]()

---

## Version Management

Version synchronization across packages relies on centralized version configuration and release coordination scripts. For extension modules and core packages, version strings are dynamically derived or updated during branch cutting and tagging operations (e.g., writing target versions into files like `DeepGEMM/sgl_deep_gemm/VERSION`) [.github/workflows/release-whl-deepgemm.yml:81-85]().

For detailed explanations of version numbering schemes, branch cutting policies, and update scripts, see [Version Management](#16.3).

### Version Coordination Flow
```mermaid
flowchart LR
    GitTag["GitVersionTag"] --> VersionScript["VersionUpdateScript"]
    VersionScript --> VersionFile["VersionMetadataFiles"]
    VersionFile --> PackageRelease["PackageDistribution"]
```
Sources: [python/pyproject.toml:11-15](), [.github/workflows/release-whl-deepgemm.yml:81-85]()

---

## Summary

Release and deployment automation coordinates multi-architecture wheel compilation, rigorous GPU-backed test gating, multi-stage Docker image builds, and version lifecycle management. 

For deep dives into each subsystem, refer to the child pages:
- [Wheel Build and Release Pipeline](#16.1)
- [Docker Build and Release Pipeline](#16.2)
- [Version Management](#16.3)

Sources: [python/pyproject.toml:1-15](), [docker/Dockerfile:1-40](), [.github/workflows/release-whl-deepgemm.yml:1-105]()

---

