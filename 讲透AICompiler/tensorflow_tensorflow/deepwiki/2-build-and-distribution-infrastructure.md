<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 2 Build and Distribution Infrastructure · fetched 2026-11-17 -->

# Build and Distribution Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.gitignore](.gitignore)
- [MODULE.bazel](MODULE.bazel)
- [WORKSPACE](WORKSPACE)
- [ci/official/envs/bzlmod](ci/official/envs/bzlmod)
- [tensorflow/compiler/mlir/lite/runlit.site.cfg.py](tensorflow/compiler/mlir/lite/runlit.site.cfg.py)
- [tensorflow/tools/ci_build/Dockerfile.rbe.cuda11.8-cudnn8.6-ubuntu20.04-manylinux2014-multipython](tensorflow/tools/ci_build/Dockerfile.rbe.cuda11.8-cudnn8.6-ubuntu20.04-manylinux2014-multipython)
- [tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.1-cudnn9.1-ubuntu20.04-manylinux2014-multipython](tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.1-cudnn9.1-ubuntu20.04-manylinux2014-multipython)
- [tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.2-cudnn8.9-ubuntu20.04-manylinux2014-multipython](tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.2-cudnn8.9-ubuntu20.04-manylinux2014-multipython)
- [tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.2-cudnn9.1-ubuntu20.04-manylinux2014-multipython](tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.2-cudnn9.1-ubuntu20.04-manylinux2014-multipython)
- [tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.3-cudnn8.9-ubuntu20.04-manylinux2014-multipython](tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.3-cudnn8.9-ubuntu20.04-manylinux2014-multipython)
- [tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.3-cudnn9.1-ubuntu20.04-manylinux2014-multipython](tensorflow/tools/ci_build/Dockerfile.rbe.cuda12.3-cudnn9.1-ubuntu20.04-manylinux2014-multipython)
- [tensorflow/tools/ci_build/install/build_and_install_python.sh](tensorflow/tools/ci_build/install/build_and_install_python.sh)
- [tensorflow/tools/ci_build/install/install_clang_17.sh](tensorflow/tools/ci_build/install/install_clang_17.sh)
- [tensorflow/tools/ci_build/install/install_clang_18.sh](tensorflow/tools/ci_build/install/install_clang_18.sh)
- [tensorflow/tools/ci_build/install/install_pip_packages_by_version.sh](tensorflow/tools/ci_build/install/install_pip_packages_by_version.sh)
- [tensorflow/tools/lib_package/BUILD](tensorflow/tools/lib_package/BUILD)
- [tensorflow/tools/lib_package/libtensorflow_test.sh](tensorflow/tools/lib_package/libtensorflow_test.sh)
- [tensorflow/tools/pip_package/BUILD](tensorflow/tools/pip_package/BUILD)
- [tensorflow/tools/pip_package/build_pip_package.py](tensorflow/tools/pip_package/build_pip_package.py)
- [tensorflow/tools/pip_package/utils/tf_wheel.bzl](tensorflow/tools/pip_package/utils/tf_wheel.bzl)
- [tensorflow/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl](tensorflow/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl)
- [tensorflow/tools/toolchains/remote_config/configs.bzl](tensorflow/tools/toolchains/remote_config/configs.bzl)
- [tensorflow/tools/toolchains/remote_config/containers.bzl](tensorflow/tools/toolchains/remote_config/containers.bzl)
- [tensorflow/tools/toolchains/remote_config/rbe_config.bzl](tensorflow/tools/toolchains/remote_config/rbe_config.bzl)
- [tensorflow/workspace0.bzl](tensorflow/workspace0.bzl)
- [tensorflow/workspace1.bzl](tensorflow/workspace1.bzl)
- [tensorflow/workspace3.bzl](tensorflow/workspace3.bzl)
- [third_party/absl/build_dll.patch](third_party/absl/build_dll.patch)
- [third_party/absl/endian.patch](third_party/absl/endian.patch)
- [third_party/py/BUILD.bazel](third_party/py/BUILD.bazel)
- [third_party/py/python_init_pip.bzl](third_party/py/python_init_pip.bzl)
- [third_party/py/python_init_repositories.bzl](third_party/py/python_init_repositories.bzl)
- [third_party/py/python_init_rules.bzl](third_party/py/python_init_rules.bzl)
- [third_party/py/python_init_toolchains.bzl](third_party/py/python_init_toolchains.bzl)
- [third_party/py/python_repo.bzl](third_party/py/python_repo.bzl)
- [third_party/py/rules_python_freethreaded.patch](third_party/py/rules_python_freethreaded.patch)
- [third_party/py/rules_python_scope.patch](third_party/py/rules_python_scope.patch)
- [third_party/xla/.bazelrc](third_party/xla/.bazelrc)
- [third_party/xla/.github/workflows/ci.yml](third_party/xla/.github/workflows/ci.yml)
- [third_party/xla/MODULE.bazel](third_party/xla/MODULE.bazel)
- [third_party/xla/WORKSPACE](third_party/xla/WORKSPACE)
- [third_party/xla/build_tools/ci/build.py](third_party/xla/build_tools/ci/build.py)
- [third_party/xla/build_tools/ci/golden_commands.txt](third_party/xla/build_tools/ci/golden_commands.txt)
- [third_party/xla/tensorflow.bazelrc](third_party/xla/tensorflow.bazelrc)
- [third_party/xla/third_party/cccl/cccl_extension.bzl](third_party/xla/third_party/cccl/cccl_extension.bzl)
- [third_party/xla/third_party/cython.BUILD](third_party/xla/third_party/cython.BUILD)
- [third_party/xla/third_party/extensions/llvm.bzl](third_party/xla/third_party/extensions/llvm.bzl)
- [third_party/xla/third_party/gpus/crosstool/BUILD.rocm.tpl](third_party/xla/third_party/gpus/crosstool/BUILD.rocm.tpl)
- [third_party/xla/third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_is_not_gcc.tpl](third_party/xla/third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_is_not_gcc.tpl)
- [third_party/xla/third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_rocm.tpl](third_party/xla/third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_rocm.tpl)
- [third_party/xla/third_party/gpus/crosstool/hipcc_cc_toolchain_config.bzl.tpl](third_party/xla/third_party/gpus/crosstool/hipcc_cc_toolchain_config.bzl.tpl)
- [third_party/xla/third_party/gpus/crosstool/windows/msvc_wrapper_for_nvcc.py.tpl](third_party/xla/third_party/gpus/crosstool/windows/msvc_wrapper_for_nvcc.py.tpl)
- [third_party/xla/third_party/gpus/rocm/BUILD.tpl](third_party/xla/third_party/gpus/rocm/BUILD.tpl)
- [third_party/xla/third_party/gpus/rocm/rocm_redist.bzl](third_party/xla/third_party/gpus/rocm/rocm_redist.bzl)
- [third_party/xla/third_party/gpus/rocm_configure.bzl](third_party/xla/third_party/gpus/rocm_configure.bzl)
- [third_party/xla/third_party/llvm/setup.bzl](third_party/xla/third_party/llvm/setup.bzl)
- [third_party/xla/third_party/protobuf/fix_message_lite_incomplete_type.patch](third_party/xla/third_party/protobuf/fix_message_lite_incomplete_type.patch)
- [third_party/xla/third_party/protobuf/fix_python_dist_package.patch](third_party/xla/third_party/protobuf/fix_python_dist_package.patch)
- [third_party/xla/third_party/py/BUILD.bazel](third_party/xla/third_party/py/BUILD.bazel)
- [third_party/xla/third_party/py/python_init_pip.bzl](third_party/xla/third_party/py/python_init_pip.bzl)
- [third_party/xla/third_party/py/python_init_repositories.bzl](third_party/xla/third_party/py/python_init_repositories.bzl)
- [third_party/xla/third_party/py/python_init_rules.bzl](third_party/xla/third_party/py/python_init_rules.bzl)
- [third_party/xla/third_party/py/python_init_toolchains.bzl](third_party/xla/third_party/py/python_init_toolchains.bzl)
- [third_party/xla/third_party/py/python_repo.bzl](third_party/xla/third_party/py/python_repo.bzl)
- [third_party/xla/third_party/py/rules_python_freethreaded.patch](third_party/xla/third_party/py/rules_python_freethreaded.patch)
- [third_party/xla/third_party/py/rules_python_scope.patch](third_party/xla/third_party/py/rules_python_scope.patch)
- [third_party/xla/third_party/py/rules_pywrap/BUILD.bazel](third_party/xla/third_party/py/rules_pywrap/BUILD.bazel)
- [third_party/xla/tools/def_file_filter/def_file_filter_configure.bzl](third_party/xla/tools/def_file_filter/def_file_filter_configure.bzl)
- [third_party/xla/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl](third_party/xla/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl)
- [third_party/xla/tools/toolchains/remote_config/configs.bzl](third_party/xla/tools/toolchains/remote_config/configs.bzl)
- [third_party/xla/tools/toolchains/remote_config/containers.bzl](third_party/xla/tools/toolchains/remote_config/containers.bzl)
- [third_party/xla/tools/toolchains/remote_config/rbe_config.bzl](third_party/xla/tools/toolchains/remote_config/rbe_config.bzl)
- [third_party/xla/workspace0.bzl](third_party/xla/workspace0.bzl)
- [third_party/xla/workspace1.bzl](third_party/xla/workspace1.bzl)
- [third_party/xla/workspace3.bzl](third_party/xla/workspace3.bzl)

</details>



This document describes TensorFlow's build system, dependency management, and package distribution pipeline. It covers how the codebase is configured for different platforms and hardware accelerators, how external dependencies are fetched and versioned, and how Python wheels are generated and distributed to PyPI.

For information about runtime version compatibility and API versioning, see [Versioning and Compatibility](#3).

## Overview

The TensorFlow build and distribution infrastructure consists of four major components:
1. **Build Configuration**: Platform-specific setup via `configure.py` and Bazel configuration flags in `.bazelrc` [tensorflow/tensorflow.bzl:1-25](), [.bazelrc:1-45]().
2. **Dependency Management**: External dependency versioning and fetching via `tensorflow/workspace3.bzl`, `third_party/xla/MODULE.bazel`, and `tf_http_archive` [third_party/xla/MODULE.bazel:1-33](), [tensorflow/workspace3.bzl:18-32]().
3. **Python Package Generation**: Compilation and packaging into platform-specific Python wheels via `tensorflow/tools/pip_package/BUILD` [tensorflow/tools/pip_package/BUILD:1-45]().
4. **CI/CD Pipelines**: Continuous integration and delivery infrastructure using GitHub Actions and RBE containers [tensorflow/tools/toolchains/remote_config/configs.bzl:1-30](), [third_party/xla/build_tools/ci/build.py:1-40]().

Sources: [tensorflow/tensorflow.bzl:1-25](), [.bazelrc:1-45](), [third_party/xla/MODULE.bazel:1-33](), [tensorflow/workspace3.bzl:18-32](), [tensorflow/tools/pip_package/BUILD:1-45](), [tensorflow/tools/toolchains/remote_config/configs.bzl:1-30](), [third_party/xla/build_tools/ci/build.py:1-40]()

---

## Build Configuration

The build configuration layer sets up compiler flags, platform-specific defaults, and hardware accelerator support (such as CUDA and ROCm) before invoking Bazel. The configuration process relies on interactive or environment-driven scripts like `configure.py` to write out `.tf_configure.bazelrc` entries, alongside preset flags maintained in `.bazelrc` and `third_party/xla/tensorflow.bazelrc` [tensorflow/tensorflow.bzl:34-126](), [.bazelrc:1-45](), [third_party/xla/tensorflow.bazelrc:1-35]().

Title: Build Configuration Flow
```mermaid
graph TB
    User[/"User runs configure.py"/]
    EnvDetect["Environment Detection<br/>is_linux(), is_macos(), is_windows()"]
    UserInput["Interactive Prompts<br/>CUDA/ROCm, XLA, etc."]
    BazelRC[".tf_configure.bazelrc<br/>Generated Build Flags"]
    PyBinPath["tools/python_bin_path.sh<br/>Python Binary Path"]
    
    User --> EnvDetect
    EnvDetect --> UserInput
    UserInput --> BazelRC
    UserInput --> PyBinPath
    
    BazelRC --> |"--action_env<br/>--config flags"| Bazel["Bazel Build System"]
    PyBinPath --> Bazel
```
Sources: [tensorflow/tensorflow.bzl:61-126](), [.bazelrc:1-45]()

For details on platform configuration, compiler selection, and hardware setup, see [Build Configuration](#2.1).

Sources: [tensorflow/tensorflow.bzl:34-126](), [.bazelrc:1-45](), [third_party/xla/tensorflow.bazelrc:1-35]()

---

## Dependency Management

TensorFlow manages external libraries (such as Abseil, LLVM, StableHLO, Triton, and XNNPACK) using Bazel's `WORKSPACE` ecosystem and the modern Bzlmod module system. Repositories are fetched via `tf_http_archive` with pinned hashes and mirror URLs to guarantee reproducibility across development and release environments [third_party/xla/MODULE.bazel:7-33](), [tensorflow/workspace3.bzl:18-32](). The `tf_vendored` rule is used for vendored dependencies like XLA and TSL [tensorflow/workspace3.bzl:22-23]().

Title: External Dependency Architecture
```mermaid
graph LR
    WORKSPACE_TF["WORKSPACE<br/>(TensorFlow Root)"]
    WORKSPACE_XLA["third_party/xla/WORKSPACE<br/>(XLA Submodule)"]
    MODULE_BAZEL_XLA["third_party/xla/MODULE.bazel<br/>(XLA Bzlmod)"]
    
    TF_HTTP_ARCHIVE["tf_http_archive<br/>(tensorflow/third_party/repo.bzl)"]
    TF_MIRROR_URLS["tf_mirror_urls<br/>(tensorflow/third_party/repo.bzl)"]
    TF_VENDORED["tf_vendored<br/>(tensorflow/third_party/repo.bzl)"]

    XLA_REPO["@xla<br/>(vendored)"]
    TSL_REPO["@tsl<br/>(vendored)"]
    GRPC_REPO["@grpc<br/>(Bazel_dep override)"]
    ABSL_CPP_REPO["@com_google_absl<br/>(Bazel_dep override)"]
    PROTOBUF_REPO["@com_google_protobuf<br/>(Bazel_dep override)"]
    GOOGLETEST_REPO["@com_google_googletest<br/>(archive_override)"]
    RULES_ML_TOOLCHAIN_REPO["@rules_ml_toolchain<br/>(archive_override)"]
    
    WORKSPACE_TF -- "Loads" --> WORKSPACE_XLA
    WORKSPACE_XLA -- "Loads" --> MODULE_BAZEL_XLA
    
    MODULE_BAZEL_XLA -- "bazel_dep" --> GRPC_REPO
    MODULE_BAZEL_XLA -- "bazel_dep" --> ABSL_CPP_REPO
    MODULE_BAZEL_XLA -- "bazel_dep" --> PROTOBUF_REPO
    MODULE_BAZEL_XLA -- "bazel_dep" --> GOOGLETEST_REPO
    MODULE_BAZEL_XLA -- "bazel_dep" --> RULES_ML_TOOLCHAIN_REPO

    MODULE_BAZEL_XLA -- "use_extension third_party_ext" --> TF_HTTP_ARCHIVE
    TF_HTTP_ARCHIVE -- "Uses" --> TF_MIRROR_URLS
    
    TF_HTTP_ARCHIVE -- "Fetches" --> LLVM["@llvm-raw"]
    TF_HTTP_ARCHIVE -- "Fetches" --> StableHLO["@stablehlo"]
    TF_HTTP_ARCHIVE -- "Fetches" --> Triton["@triton"]
    TF_HTTP_ARCHIVE -- "Fetches" --> XNNPACK["@XNNPACK"]

    WORKSPACE_TF -- "tf_vendored" --> XLA_REPO
    WORKSPACE_TF -- "tf_vendored" --> TSL_REPO
```
Sources: [third_party/xla/MODULE.bazel:7-166](), [tensorflow/workspace3.bzl:18-88]()

For details on workspace organization, versioning, and mirror configurations, see [Dependency Management](#2.2).

Sources: [third_party/xla/MODULE.bazel:7-33](), [tensorflow/workspace3.bzl:18-32](), [tensorflow/workspace3.bzl:22-23]()

---

## Python Package Generation

The Python package generation pipeline compiles TensorFlow targets, collects public C++ headers and third-party licenses, and bundles them into standard Python wheel distributions via rules defined in `tensorflow/tools/pip_package/BUILD` [tensorflow/tools/pip_package/BUILD:44-155](). Post-processing steps like `auditwheel` ensure compatibility with Linux `manylinux` standards [tensorflow/tools/pip_package/BUILD:27-29](). The `tf_wheel` rule orchestrates the creation of the wheel, including collecting data files and Python dependencies [tensorflow/tools/pip_package/utils/tf_wheel.bzl:1-10]().

Title: Python Package Build and Assembly Pipeline
```mermaid
graph TB
    subgraph "Build Phase"
        BazelBuild["bazel build<br/>//tensorflow/tools/pip_package:wheel"]
        IncludedHeaders["included_headers<br/>(tensorflow/tools/pip_package/BUILD:60-105)<br/>Public C++ Headers"]
        Licenses["licenses<br/>(tensorflow/tools/pip_package/BUILD:114-154)<br/>Third-party Licenses"]
    end
    
    subgraph "Wheel Assembly (tf_wheel rule)"
        SetupPyTemplate["setup.py.tpl<br/>(Template for setup.py)"]
        CollectDataFiles["collect_data_files<br/>(third_party/py/python_wheel.bzl)<br/>Binary dependencies"]
        TransitivePyDeps["transitive_py_deps<br/>(third_party/py/python_wheel.bzl)<br/>Python dependencies"]
    end
    
    subgraph "Post-Processing"
        AuditwheelCompliance["verify_manylinux_compliance_test<br/>(third_party/py/py_manylinux_compliance_test.bzl)<br/>manylinux compliance"]
        WheelFile["tensorflow-VERSION-<br/>PLATFORM.whl"]
    end
    
    BazelBuild --> IncludedHeaders
    BazelBuild --> Licenses
    
    IncludedHeaders --> CollectDataFiles
    Licenses --> CollectDataFiles
    
    SetupPyTemplate --> BazelBuild
    CollectDataFiles --> BazelBuild
    TransitivePyDeps --> BazelBuild
    
    BazelBuild --> AuditwheelCompliance
    AuditwheelCompliance --> WheelFile
```
Sources: [tensorflow/tools/pip_package/BUILD:44-165](), [tensorflow/tools/pip_package/BUILD:27-29](), [tensorflow/tools/pip_package/utils/tf_wheel.bzl:1-10]()

For details on wheel building scripts, setup templates, and PyPI publishing, see [Python Package Generation](#2.3).

Sources: [tensorflow/tools/pip_package/BUILD:44-155](), [tensorflow/tools/pip_package/BUILD:27-29]()

---

## CI/CD Pipelines

TensorFlow's continuous integration and delivery pipelines automate testing and release validation across multiple operating systems, hardware platforms, and Python versions. Remote Build Execution (RBE) is heavily utilized with pinned container definitions [tensorflow/tools/toolchains/remote_config/configs.bzl:20-37]() and script orchestration frameworks like `third_party/xla/build_tools/ci/build.py` [third_party/xla/build_tools/ci/build.py:91-122](). These scripts define various `BuildType` configurations for different environments and use `bazel-diff` for optimized presubmit checks [third_party/xla/build_tools/ci/build.py:103-179]().

Title: CI/CD Pipeline Overview
```mermaid
graph TD
    GitHubActions["GitHub Actions Workflow<br/>(.github/workflows/ci.yml)"]
    BuildScript["third_party/xla/build_tools/ci/build.py<br/>(Orchestration Script)"]
    BazelBuild["Bazel Build/Test Commands"]
    RBEConfig["tensorflow/tools/toolchains/remote_config/configs.bzl<br/>(RBE Configurations)"]
    RBEContainers["tensorflow/tools/toolchains/remote_config/containers.bzl<br/>(Pinned Docker Images)"]
    TestMatrix["Multi-platform Test Matrix<br/>(CPU, GPU, OS, Python versions)"]
    BazelDiff["bazel-diff<br/>(Target Filtering for Presubmit)"]

    GitHubActions --> BuildScript
    BuildScript --> BazelBuild
    BuildScript --> BazelDiff
    BazelBuild --> RBEConfig
    RBEConfig --> RBEContainers
    BazelBuild --> TestMatrix
```
Sources: [tensorflow/tools/toolchains/remote_config/configs.bzl:1-122](), [third_party/xla/build_tools/ci/build.py:1-185](), [third_party/xla/build_tools/ci/build.py:103-179]()

For details on GitHub Actions workflows, script trees, RBE setups, and test matrices, see [CI/CD Pipelines](#2.4).

Sources: [tensorflow/tools/toolchains/remote_config/configs.bzl:20-37](), [third_party/xla/build_tools/ci/build.py:91-122]()

---

