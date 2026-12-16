<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 5 Build and Test Infrastructure · fetched 2026-11-17 -->

# Build and Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/pytorch/build.sh](.ci/pytorch/build.sh)
- [.ci/pytorch/common.sh](.ci/pytorch/common.sh)
- [.ci/pytorch/common_utils.sh](.ci/pytorch/common_utils.sh)
- [.ci/pytorch/test.sh](.ci/pytorch/test.sh)
- [.github/ci_commit_pins/torchcomms.txt](.github/ci_commit_pins/torchcomms.txt)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [aten/src/ATen/CMakeLists.txt](aten/src/ATen/CMakeLists.txt)
- [aten/src/ATen/ROCmCKSDPAConfig.h.in](aten/src/ATen/ROCmCKSDPAConfig.h.in)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/CMakeLists.txt](aten/src/ATen/native/transformers/hip/flash_attn/ck/CMakeLists.txt)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/CMakeLists.txt](aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/CMakeLists.txt)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/codegen_compat.py](aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/codegen_compat.py)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/generate_compat.py](aten/src/ATen/native/transformers/hip/flash_attn/ck/generate_compat.py)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/launch_kernel_pt.hpp](aten/src/ATen/native/transformers/hip/flash_attn/ck/launch_kernel_pt.hpp)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_bwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_bwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_fwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_fwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_bwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_bwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_fwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_fwd_ck.hip)
- [cmake/Dependencies.cmake](cmake/Dependencies.cmake)
- [cmake/EnvVarForwarding.cmake](cmake/EnvVarForwarding.cmake)
- [cmake/External/nccl_ep.cmake](cmake/External/nccl_ep.cmake)
- [cmake/FileMirroring.cmake](cmake/FileMirroring.cmake)
- [cmake/PackageData.cmake](cmake/PackageData.cmake)
- [cmake/Summary.cmake](cmake/Summary.cmake)
- [cmake/bolt_profiles/README.md](cmake/bolt_profiles/README.md)
- [cmake/bolt_profiles/torch.tar.zst](cmake/bolt_profiles/torch.tar.zst)
- [cmake/public/cuda.cmake](cmake/public/cuda.cmake)
- [cmake/public/utils.cmake](cmake/public/utils.cmake)
- [defs.bzl](defs.bzl)
- [docker.Makefile](docker.Makefile)
- [docs/source/_static/img/pytorch-logo-light.png](docs/source/_static/img/pytorch-logo-light.png)
- [test/distributed/test_token_switch.py](test/distributed/test_token_switch.py)
- [tools/native_aot/__init__.py](tools/native_aot/__init__.py)
- [tools/native_aot/build_stage2.py](tools/native_aot/build_stage2.py)
- [tools/native_aot/cutedsl_warmup.py](tools/native_aot/cutedsl_warmup.py)
- [tools/native_aot/decl.py](tools/native_aot/decl.py)
- [tools/native_aot/export.py](tools/native_aot/export.py)
- [tools/native_aot/gen_aot_lib.py](tools/native_aot/gen_aot_lib.py)
- [tools/native_aot/toolchains.py](tools/native_aot/toolchains.py)
- [tools/test/test_native_aot_tools.py](tools/test/test_native_aot_tools.py)
- [torch/CMakeLists.txt](torch/CMakeLists.txt)
- [torch/_inductor/kernel/templates/cutedsl_mm_grouped.py.jinja](torch/_inductor/kernel/templates/cutedsl_mm_grouped.py.jinja)
- [torch/csrc/distributed/c10d/cuda/cutlass/gemm/kernel/persistent_async_input_scheduler.cuh](torch/csrc/distributed/c10d/cuda/cutlass/gemm/kernel/persistent_async_input_scheduler.cuh)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep.cu](torch/csrc/distributed/c10d/symm_mem/nccl_ep.cu)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep.hpp](torch/csrc/distributed/c10d/symm_mem/nccl_ep.hpp)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep_pybind.cpp](torch/csrc/distributed/c10d/symm_mem/nccl_ep_pybind.cpp)
- [torch/distributed/_token_switch.py](torch/distributed/_token_switch.py)
- [torchgen/native_aot_decl.py](torchgen/native_aot_decl.py)
- [torchgen/native_aot_spec_grid.py](torchgen/native_aot_spec_grid.py)

</details>



This page covers PyTorch's build system, CI/CD automation, Docker image management, test orchestration, binary release pipeline, developer tooling, and performance benchmarking suites. The scope spans the tooling that builds, validates, and packages PyTorch rather than the runtime library APIs themselves.

For technical details on build configurations, see [Build System and Code Generation](#5.1). For Python testing utilities, see [Testing Infrastructure and OpInfo](#5.2). For CI workflows and Docker layouts, see [CI/CD Workflows and Docker Image Builds](#5.3). For release automation, see [Binary Release Pipeline](#5.4). For downstream integrations, see [External Integration: vLLM and TorchTitan CI Pipelines](#5.5). For developer utilities, see [Developer Tooling: Linting, Merge Automation, and Docs](#5.6). For benchmarking frameworks, see [Benchmarking Suites and Performance Tracking](#5.7).

---

## System Overview

The build and test infrastructure integrates several operational subsystems:

* **Build Subsystem**: Configured via CMake (`CMakeLists.txt`) [CMakeLists.txt:1-133]() and orchestrated by build scripts like `.ci/pytorch/build.sh` [.ci/pytorch/build.sh:1-15]() or `setup.py`.
* **Environment Containers**: Hermetic build environments constructed from build scripts and managed across workflows [CONTRIBUTING.md:1-10]().
* **CI/CD Pipelines**: Automated GitHub Actions workflows handling pull requests, trunk pushes, and nightly builds [.github/workflows/nightly.yml:1-35]().
* **Test Orchestration**: Test execution managed via test suites and invocation wrappers like `.ci/pytorch/test.sh` [.ci/pytorch/test.sh:1-75]().

### CI/CD Workflow Entity Mapping

```mermaid
flowchart TD
    subgraph NaturalLanguage["Pipeline Intent"]
        PR["Pull Request / Push / Nightly"]
    end

    subgraph CodeSpace["Code Entities and Workflows"]
        PR --> NightlyYml[".github/workflows/nightly.yml"]
        NightlyYml --> GetLabel["_runner-determinator.yml"]
        NightlyYml --> DocsBuild["_linux-build.yml"]
        NightlyYml --> CommitHash["update-commit-hash"]
        DocsBuild --> TestSh[".ci/pytorch/test.sh"]
    end
```

Sources: [.github/workflows/nightly.yml:1-48](), [.ci/pytorch/test.sh:1-75]()

---

## Build System and Code Generation (5.1)

The native compilation relies on CMake, driven by scikit-build-core or manual `cmake` invocations [CMakeLists.txt:1-6](). Environment variables are forwarded into the cache via configuration modules, while submodules and dependencies are managed in `cmake/Dependencies.cmake` [cmake/Dependencies.cmake:1-30]().

Feature flags control optional capabilities like CUDA [cmake/Dependencies.cmake:22-30](), ROCm, XPU [cmake/Dependencies.cmake:83-93](), and oneDNN CPU kernels [cmake/Dependencies.cmake:168-180](). Code generation steps parse operator specifications and emit ATen C++ and Python binding headers during the build [aten/src/ATen/CMakeLists.txt:1-83]().

For details, see [Build System and Code Generation](#5.1).

### Build System Entity Mapping

```mermaid
flowchart LR
    subgraph Entrypoints
        CMakeMain["CMakeLists.txt"]
        BuildSh[".ci/pytorch/build.sh"]
    end

    subgraph Modules
        CMakeMain --> EnvFwd["cmake/EnvVarForwarding.cmake"]
        CMakeMain --> PreBuild["cmake/PreBuildSteps.cmake"]
        CMakeMain --> Deps["cmake/Dependencies.cmake"]
        Deps --> CudaCmake["cmake/public/cuda.cmake"]
        BuildSh --> AmdBuild["tools/amd_build/build_amd.py"]
    end
```

Sources: [CMakeLists.txt:1-45](), [cmake/Dependencies.cmake:21-30](), [.ci/pytorch/build.sh:1-160]()

---

## Testing Infrastructure and OpInfo (5.2)

Test suites reside under `test/` and are orchestrated by test invocation scripts like `.ci/pytorch/test.sh` [.ci/pytorch/test.sh:1-75](). The OpInfo framework systematically tests operators across devices, dtypes, and shapes using `SampleInput` definitions and reference implementations. Test sharding and expected-failure tracking mechanisms ensure robust distributed CI validation.

For details, see [Testing Infrastructure and OpInfo](#5.2).

Sources: [.ci/pytorch/test.sh:1-100]()

---

## CI/CD Workflows and Docker Image Builds (5.3)

CI workflows use reusable GitHub Actions components (such as `_linux-build.yml` and `_linux-test.yml`) and Action Runner Controller (ARC) runners. Docker images and helper utilities are built via workflows and maintenance scripts. Target determination mechanisms dynamically filter and select test shards per commit.

For details, see [CI/CD Workflows and Docker Image Builds](#5.3).

Sources: [.github/workflows/nightly.yml:1-100](), [.ci/pytorch/common_utils.sh:1-50]()

---

## Binary Release Pipeline (5.4)

Automated pipelines generate platform-specific wheels and libtorch archives. These builds use specialized container configurations, handle wheel repair, support multiple accelerator architectures (CUDA, ROCm, XPU, ARM64), integrate Triton binaries, and run automated smoke tests.

For details, see [Binary Release Pipeline](#5.4).

Sources: [.ci/pytorch/build.sh:1-50]()

---

## External Integration: vLLM and TorchTitan CI Pipelines (5.5)

PyTorch integrates with downstream projects like vLLM and TorchTitan through commit pinning files (e.g., `.github/ci_commit_pins/torchcomms.txt`), specialized build scripts, and test drivers to validate cross-repository compatibility and benchmark workflows.

For details, see [External Integration: vLLM and TorchTitan CI Pipelines](#5.5).

Sources: [.github/ci_commit_pins/torchcomms.txt:1](), [.github/workflows/nightly.yml:137-168]()

---

## Developer Tooling: Linting, Merge Automation, and Docs (5.6)

Developer workflows include `lintrunner` configuration and linter adapters for static analysis, type checking, automated merge and trymerge bots, `CODEOWNERS`, automated dependency and commit hash updates, and Sphinx-based documentation builds.

For details, see [Developer Tooling: Linting, Merge Automation, and Docs](#5.6).

Sources: [.github/workflows/nightly.yml:79-136]()

---

## Benchmarking Suites and Performance Tracking (5.7)

The `benchmarks/` directory hosts accuracy and performance harnesses for TorchBench, Dynamo, expected-accuracy CSVs, PR-time compile-latency trackers, operator microbenchmarks, and instruction-count monitoring tools.

For details, see [Benchmarking Suites and Performance Tracking](#5.7).

Sources: [CONTRIBUTING.md:1-50]()

---

