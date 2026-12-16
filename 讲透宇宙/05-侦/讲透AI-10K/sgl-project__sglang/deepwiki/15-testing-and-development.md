<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 15 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/download-rust-ext/action.yml](.github/actions/download-rust-ext/action.yml)
- [.github/workflows/_pr-test-check-changes.yml](.github/workflows/_pr-test-check-changes.yml)
- [.github/workflows/_pr-test-rust-ext-build.yml](.github/workflows/_pr-test-rust-ext-build.yml)
- [.github/workflows/_pr-test-stage-cpu.yml](.github/workflows/_pr-test-stage-cpu.yml)
- [.github/workflows/pr-test-extra.yml](.github/workflows/pr-test-extra.yml)
- [.github/workflows/pr-test-jit-kernel.yml](.github/workflows/pr-test-jit-kernel.yml)
- [.github/workflows/pr-test-multimodal-gen.yml](.github/workflows/pr-test-multimodal-gen.yml)
- [.github/workflows/pr-test-sgl-kernel.yml](.github/workflows/pr-test-sgl-kernel.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/seed-rust-ext-cache.yml](.github/workflows/seed-rust-ext-cache.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [python/sglang/kernels/jit/csrc/elementwise/pos_enc.cuh](python/sglang/kernels/jit/csrc/elementwise/pos_enc.cuh)
- [python/sglang/kernels/jit/csrc/elementwise/rope.cuh](python/sglang/kernels/jit/csrc/elementwise/rope.cuh)
- [python/sglang/kernels/ops/attention/rope.py](python/sglang/kernels/ops/attention/rope.py)
- [python/sglang/multimodal_gen/test/server/consistency_thresholds/h100.json](python/sglang/multimodal_gen/test/server/consistency_thresholds/h100.json)
- [python/sglang/multimodal_gen/test/unit/test_consistency_metrics.py](python/sglang/multimodal_gen/test/unit/test_consistency_metrics.py)
- [python/sglang/srt/layers/attention/linear/short_conv_backend.py](python/sglang/srt/layers/attention/linear/short_conv_backend.py)
- [python/sglang/srt/mem_cache/rust_tree_core/extension.py](python/sglang/srt/mem_cache/rust_tree_core/extension.py)
- [python/sglang/srt/models/inkling_common/kernels/sconv.py](python/sglang/srt/models/inkling_common/kernels/sconv.py)
- [python/sglang/srt/rust_extensions/torch_build.py](python/sglang/srt/rust_extensions/torch_build.py)
- [python/sglang/test/ci/ci_utils.py](python/sglang/test/ci/ci_utils.py)
- [python/sglang/test/ci/fork_test_worker.py](python/sglang/test/ci/fork_test_worker.py)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/sglang-mm/pyproject.toml](rust/sglang-mm/pyproject.toml)
- [rust/sglang-radix-tree/.gitignore](rust/sglang-radix-tree/.gitignore)
- [rust/sglang-radix-tree/Cargo.lock](rust/sglang-radix-tree/Cargo.lock)
- [rust/sglang-radix-tree/Cargo.toml](rust/sglang-radix-tree/Cargo.toml)
- [rust/sglang-radix-tree/README.md](rust/sglang-radix-tree/README.md)
- [rust/sglang-server/pyproject.toml](rust/sglang-server/pyproject.toml)
- [scripts/ci/cuda/ci_install_dependency.sh](scripts/ci/cuda/ci_install_dependency.sh)
- [scripts/ci/test_diffusion_rust_gate.py](scripts/ci/test_diffusion_rust_gate.py)
- [scripts/ci/update_est_time.py](scripts/ci/update_est_time.py)
- [scripts/ci/utils/compute_partitions.py](scripts/ci/utils/compute_partitions.py)
- [scripts/ci/utils/ensure_zstd.sh](scripts/ci/utils/ensure_zstd.sh)
- [scripts/ci/utils/git_clone_with_retry.sh](scripts/ci/utils/git_clone_with_retry.sh)
- [scripts/ci/utils/install_rustup.sh](scripts/ci/utils/install_rustup.sh)
- [scripts/ci/utils/stage_rust_ext_modules.sh](scripts/ci/utils/stage_rust_ext_modules.sh)
- [scripts/lint/check_dockerfile_wheel_pins.py](scripts/lint/check_dockerfile_wheel_pins.py)
- [scripts/lint/check_registered_tests.py](scripts/lint/check_registered_tests.py)
- [scripts/lint/sort_cookbook_sidebar.py](scripts/lint/sort_cookbook_sidebar.py)
- [test/registered/kernels/ops/attention/test_rope.py](test/registered/kernels/ops/attention/test_rope.py)
- [test/registered/kernels/ops/mamba/test_sconv_extend_metadata.py](test/registered/kernels/ops/mamba/test_sconv_extend_metadata.py)
- [test/registered/kernels/ops/quantization/test_hadamard_jit.py](test/registered/kernels/ops/quantization/test_hadamard_jit.py)
- [test/registered/rust/test_rust_extension.py](test/registered/rust/test_rust_extension.py)
- [test/registered/unit/mem_cache/test_mamba_path_state_cap.py](test/registered/unit/mem_cache/test_mamba_path_state_cap.py)
- [test/registered/unit/mem_cache/test_tree_core_registry.py](test/registered/unit/mem_cache/test_tree_core_registry.py)

</details>



## Purpose and scope

This parent page maps SGLang’s testing and development topics to the main workflows and code entities visible in the repository. The GitHub Actions configuration includes pull-request, scheduled, rerun, JIT-kernel, and multimodal-generation test paths [.github/workflows/pr-test.yml:1-14](), [.github/workflows/pr-test-extra.yml:1-21](), [.github/workflows/_pr-test-check-changes.yml:1-19](), [.github/workflows/pr-test-jit-kernel.yml:1-11](), [.github/workflows/pr-test-multimodal-gen.yml:1-15](). Details of test orchestration, benchmarking, test runners, debugging tools, and the simulator belong on the designated child pages [.agents/skills/ci-workflow-guide/SKILL.md:1-12](), [docs/docs/developer_guide/contribution_guide.mdx:38-79]().

Sources: [.github/workflows/pr-test.yml:1-14](), [.github/workflows/pr-test-extra.yml:1-21](), [.github/workflows/_pr-test-check-changes.yml:1-19](), [.github/workflows/pr-test-jit-kernel.yml:1-11](), [.github/workflows/pr-test-multimodal-gen.yml:1-15](), [.agents/skills/ci-workflow-guide/SKILL.md:1-12](), [docs/docs/developer_guide/contribution_guide.mdx:38-79]()

## CI pipeline and orchestration code mapping

The main PR workflow starts with change detection and can invoke extra test workflows or gate checks; reusable stage workflows receive test partitions and runner configuration [.github/workflows/pr-test.yml:72-88](), [.github/workflows/_pr-test-stage-cpu.yml:1-35](), [.github/workflows/pr-test-extra.yml:77-108](). Scheduled and parallel test dispatches use similar reusable patterns [.github/workflows/pr-test.yml:10-48](), while change filters dynamically size partitions via backend registration utils [python/sglang/test/ci/ci_utils.py:1-25](), [scripts/ci/utils/compute_partitions.py:1-15]().

**Diagram: Pull-request testing concepts mapped to workflow entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        PR["Pull request test request"]
        Changes["Change detection"]
        Stage["Runner-specific test stage"]
        Suite["Test suite execution"]
    end
    subgraph CodeEntities["Code Entity Space"]
        PRYML[".github/workflows/pr-test.yml"]
        ChangesYML[".github/workflows/_pr-test-check-changes.yml"]
        StageYML[".github/workflows/_pr-test-stage-cpu.yml"]
        SuiteRunner["test/run_suite.py"]
    end
    PR --> Changes --> Stage --> Suite
    PR -.-> PRYML
    Changes -.-> ChangesYML
    Stage -.-> StageYML
    Suite -.-> SuiteRunner
```

Sources: [.github/workflows/pr-test.yml:72-88](), [.github/workflows/_pr-test-stage-cpu.yml:1-35](), [python/sglang/test/ci/ci_utils.py:1-25](), [scripts/ci/utils/compute_partitions.py:1-15]()

| Testing concern | Repository entry point | Scope on this parent page |
|---|---|---|
| PR and scheduled test flows | `pr-test.yml`, `pr-test-extra.yml` | Overview and child-page link [.github/workflows/pr-test.yml:1-14](), [.github/workflows/pr-test-extra.yml:1-21]() |
| Change detection and partitioning | `_pr-test-check-changes.yml`, `compute_partitions.py` | Pipeline filtering overview [.github/workflows/_pr-test-check-changes.yml:1-35](), [scripts/ci/utils/compute_partitions.py:1-15]() |
| Test-suite stages | `_pr-test-stage-cpu.yml` | Reusable stage overview [.github/workflows/_pr-test-stage-cpu.yml:1-35]() |
| Kernel and multimodal test paths | `pr-test-jit-kernel.yml`, `pr-test-multimodal-gen.yml` | Specialized workflow overview [.github/workflows/pr-test-jit-kernel.yml:1-11](), [.github/workflows/pr-test-multimodal-gen.yml:1-15]() |

Sources: [.github/workflows/pr-test.yml:1-14](), [.github/workflows/pr-test-extra.yml:1-21](), [.github/workflows/_pr-test-check-changes.yml:1-35](), [.github/workflows/_pr-test-stage-cpu.yml:1-35](), [scripts/ci/utils/compute_partitions.py:1-15](), [.github/workflows/pr-test-jit-kernel.yml:1-11](), [.github/workflows/pr-test-multimodal-gen.yml:1-15]()

## Test infrastructure and CI/CD

The PR workflow supports pull requests, scheduled runs, and manual dispatch [.github/workflows/pr-test.yml:10-47](). Its change-detection job is followed by conditional test workflows and gating checks [.github/workflows/pr-test.yml:72-88](), [.github/workflows/pr-test-extra.yml:77-108](). The reusable stage workflow defines runner configuration, partition inputs, and timeout values [.github/workflows/_pr-test-stage-cpu.yml:10-35](). Dependency installation and environment configuration are managed by dedicated scripts like `ci_install_dependency.sh` [scripts/ci/cuda/ci_install_dependency.sh:1-35]().

For details on test orchestration, CI registration, platform workflows, permissions, and monitoring, see [Test Infrastructure and CI/CD](#15.1).

Sources: [.github/workflows/pr-test.yml:10-47](), [.github/workflows/pr-test.yml:72-88](), [.github/workflows/_pr-test-stage-cpu.yml:10-35](), [.github/workflows/pr-test-extra.yml:77-108](), [scripts/ci/cuda/ci_install_dependency.sh:1-35]()

## Benchmarking and performance measurement

The workflow excerpts include JIT-kernel test matrices with benchmark-named suites as well as dedicated scripts for diffusion and serving benchmarks [.github/workflows/pr-test-jit-kernel.yml:47-81](), [.github/workflows/pr-test-multimodal-gen.yml:141-153](). These pipelines collect performance telemetry during test suite execution.

For benchmarking tools, profiling utilities, and the `benchmark/` directory, see [Benchmarking and Performance Measurement](#15.2).

Sources: [.github/workflows/pr-test-jit-kernel.yml:47-81](), [.github/workflows/pr-test-multimodal-gen.yml:141-153]()

## Test runners and model comparison

Model testing utilizes specialized test harnesses and evaluation tools to ensure accuracy across engine revisions [docs/docs/developer_guide/contribution_guide.mdx:85-103](). Evaluation scripts interface directly with running SGLang servers to check output correctness against known benchmarks [docs/docs/developer_guide/contribution_guide.mdx:85-97]().

For `HFRunner` vs `SRTRunner`, accuracy testing, test kits, and output comparison, see [Test Runners and Model Comparison](#15.3).

**Diagram: Model evaluation concepts mapped to test entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        ServerTest["Server-backed model test"]
        Evaluation["Model evaluation"]
        Result["Metrics and assertions"]
    end
    subgraph CodeEntities["Code Entity Space"]
        TestClass["DefaultServerBase"]
        EvalCall["run_sgl_eval"]
        ScoreCheck["gsm8k"]
    end
    ServerTest --> Evaluation --> Result
    ServerTest -.-> TestClass
    Evaluation -.-> EvalCall
    Result -.-> ScoreCheck
```

Sources: [docs/docs/developer_guide/contribution_guide.mdx:85-97]()

## Development tools and debugging

The PR, rerun, and multimodal generation workflows configure environment variables such as `SGLANG_CUDA_COREDUMP` to capture debugging information [.github/workflows/pr-test.yml:57-64](), [.github/workflows/pr-test-multimodal-gen.yml:41-47](). Pre-commit hooks (`.pre-commit-config.yaml`) enforce formatting, linting, and structural rules across code and workflow files [.pre-commit-config.yaml:1-45]().

For tensor dumps, dump comparison, debugging utilities, and internal playbooks, see [Development Tools and Debugging](#15.4).

Sources: [.github/workflows/pr-test.yml:57-64](), [.github/workflows/pr-test-multimodal-gen.yml:41-47](), [.pre-commit-config.yaml:1-45]()

## SGLang Simulator (`tools/sglang-simulator`)

The simulator is tested through dedicated CPU and GPU workflows defined in extra test pipelines [.github/workflows/pr-test-extra.yml:143-153](). It reuses SGLang's scheduler and cache logic while replacing model forward passes with latency predictors [.agents/skills/ci-workflow-guide/SKILL.md:1-12]().

For simulator architecture, trace replay, workload generation, predictor modes, and metrics, see [SGLang Simulator (tools/sglang-simulator)](#15.5).

**Diagram: Simulator CI concept mapped to workflow entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        SimulatorCheck["Simulator test job"]
        CPUPath["CPU workflow path"]
    end
    subgraph CodeEntities["Code Entity Space"]
        ExtraWorkflow[".github/workflows/pr-test-extra.yml"]
        SimulatorJob["simulator-test-cpu"]
        SimulatorWorkflow[".github/workflows/_pr-test-simulator-cpu.yml"]
    end
    SimulatorCheck --> CPUPath
    SimulatorCheck -.-> ExtraWorkflow
    SimulatorCheck -.-> SimulatorJob
    CPUPath -.-> SimulatorWorkflow
```

Sources: [.github/workflows/pr-test.yml:1-14](), [.github/workflows/pr-test-extra.yml:143-153](), [.agents/skills/ci-workflow-guide/SKILL.md:1-12]()

## Child pages

- [Test Infrastructure and CI/CD](#15.1) — Test orchestration, CI registration, workflows, permissions, and monitoring.
- [Benchmarking and Performance Measurement](#15.2) — Benchmark tools, profiling utilities, and benchmark assets.
- [Test Runners and Model Comparison](#15.3) — Runner types, accuracy tests, test kits, and output comparison.
- [Development Tools and Debugging](#15.4) — Tensor dumps, debugging utilities, coredumps, and development playbooks.
- [SGLang Simulator (tools/sglang-simulator)](#15.5) — Simulator architecture, trace replay, workload generation, predictor modes, and metrics.

Sources: [.github/workflows/pr-test.yml:1-14](), [.github/workflows/pr-test-extra.yml:143-153](), [.github/workflows/_pr-test-stage-cpu.yml:1-35](), [docs/docs/developer_guide/contribution_guide.mdx:85-97]()

---

