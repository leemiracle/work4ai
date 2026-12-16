<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.gitignore](.gitignore)
- [MODULE.bazel](MODULE.bazel)
- [WORKSPACE](WORKSPACE)
- [ci/official/envs/bzlmod](ci/official/envs/bzlmod)
- [tensorflow/BUILD](tensorflow/BUILD)
- [tensorflow/compiler/jit/ops/BUILD](tensorflow/compiler/jit/ops/BUILD)
- [tensorflow/core/public/version.h](tensorflow/core/public/version.h)
- [tensorflow/python/BUILD](tensorflow/python/BUILD)
- [tensorflow/python/__init__.py](tensorflow/python/__init__.py)
- [tensorflow/python/compat/compat.py](tensorflow/python/compat/compat.py)
- [tensorflow/python/keras/__init__.py](tensorflow/python/keras/__init__.py)
- [tensorflow/python/keras/activations.py](tensorflow/python/keras/activations.py)
- [tensorflow/python/keras/backend_config.py](tensorflow/python/keras/backend_config.py)
- [tensorflow/python/keras/mixed_precision/policy.py](tensorflow/python/keras/mixed_precision/policy.py)
- [tensorflow/python/keras/utils/data_utils.py](tensorflow/python/keras/utils/data_utils.py)
- [tensorflow/python/keras/utils/io_utils.py](tensorflow/python/keras/utils/io_utils.py)
- [tensorflow/python/modules_with_exports.py](tensorflow/python/modules_with_exports.py)
- [tensorflow/python/ops/BUILD](tensorflow/python/ops/BUILD)
- [tensorflow/python/ops/gradients_impl.py](tensorflow/python/ops/gradients_impl.py)
- [tensorflow/python/ops/state_ops.py](tensorflow/python/ops/state_ops.py)
- [tensorflow/python/saved_model/registration/tf_registration_test.py](tensorflow/python/saved_model/registration/tf_registration_test.py)
- [tensorflow/python/tools/api/generator/doc_srcs.py](tensorflow/python/tools/api/generator/doc_srcs.py)
- [tensorflow/python/tpu/ops/tpu_ops.py](tensorflow/python/tpu/ops/tpu_ops.py)
- [tensorflow/python/training/experimental/mixed_precision.py](tensorflow/python/training/experimental/mixed_precision.py)
- [tensorflow/python/training/experimental/mixed_precision_test.py](tensorflow/python/training/experimental/mixed_precision_test.py)
- [tensorflow/tensorflow.bzl](tensorflow/tensorflow.bzl)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.mixed_precision.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.mixed_precision.pbtxt)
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
- [tensorflow/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl](tensorflow/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl)
- [tensorflow/tools/toolchains/remote_config/configs.bzl](tensorflow/tools/toolchains/remote_config/configs.bzl)
- [tensorflow/tools/toolchains/remote_config/containers.bzl](tensorflow/tools/toolchains/remote_config/containers.bzl)
- [tensorflow/tools/toolchains/remote_config/rbe_config.bzl](tensorflow/tools/toolchains/remote_config/rbe_config.bzl)
- [tensorflow/workspace0.bzl](tensorflow/workspace0.bzl)
- [tensorflow/workspace1.bzl](tensorflow/workspace1.bzl)
- [tensorflow/workspace3.bzl](tensorflow/workspace3.bzl)
- [third_party/absl/build_dll.patch](third_party/absl/build_dll.patch)
- [third_party/absl/endian.patch](third_party/absl/endian.patch)
- [third_party/xla/.bazelrc](third_party/xla/.bazelrc)
- [third_party/xla/.github/workflows/ci.yml](third_party/xla/.github/workflows/ci.yml)
- [third_party/xla/MODULE.bazel](third_party/xla/MODULE.bazel)
- [third_party/xla/WORKSPACE](third_party/xla/WORKSPACE)
- [third_party/xla/build_tools/ci/build.py](third_party/xla/build_tools/ci/build.py)
- [third_party/xla/build_tools/ci/golden_commands.txt](third_party/xla/build_tools/ci/golden_commands.txt)
- [third_party/xla/tensorflow.bazelrc](third_party/xla/tensorflow.bazelrc)
- [third_party/xla/third_party/cccl/cccl_extension.bzl](third_party/xla/third_party/cccl/cccl_extension.bzl)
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
- [third_party/xla/tools/def_file_filter/def_file_filter_configure.bzl](third_party/xla/tools/def_file_filter/def_file_filter_configure.bzl)
- [third_party/xla/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl](third_party/xla/tools/toolchains/cpus/aarch64/aarch64_compiler_configure.bzl)
- [third_party/xla/tools/toolchains/remote_config/configs.bzl](third_party/xla/tools/toolchains/remote_config/configs.bzl)
- [third_party/xla/tools/toolchains/remote_config/containers.bzl](third_party/xla/tools/toolchains/remote_config/containers.bzl)
- [third_party/xla/tools/toolchains/remote_config/rbe_config.bzl](third_party/xla/tools/toolchains/remote_config/rbe_config.bzl)
- [third_party/xla/workspace0.bzl](third_party/xla/workspace0.bzl)
- [third_party/xla/workspace1.bzl](third_party/xla/workspace1.bzl)
- [third_party/xla/workspace3.bzl](third_party/xla/workspace3.bzl)

</details>



## Purpose and Scope

This document provides a high-level introduction to the TensorFlow repository architecture, covering its major subsystems, compilation pipelines, and build infrastructure. It serves as an entry point for understanding how the codebase is organized and how different components interact.

For detailed information about specific child topics:
- **Repository Layout**: Map the top-level directory structure, explaining what lives where and how the TF and XLA trees relate. See [Repository Layout](#1.1).
- **Getting Started and Developer Workflow**: Configure, build, and test TensorFlow locally using Bazel, `configure.py`, and test targets. See [Getting Started and Developer Workflow](#1.2).

For broader subsystems:
- Build system and dependency management: see [Build and Distribution Infrastructure](#2)
- Versioning and API compatibility: see [Versioning and Compatibility](#3)
- Language bindings and eager execution: see [Eager Execution and Language Bindings](#4)
- MLIR compiler infrastructure: see [MLIR Compiler Infrastructure](#5)
- XLA compilation and runtime: see [XLA Compiler and Runtime](#6)
- Mobile and edge deployment: see [TensorFlow Lite](#7)

Sources: [tensorflow/BUILD:1-140](), [tensorflow/python/BUILD:1-113]()

## Repository Organization

The TensorFlow repository is structured into major directories that isolate the C++ runtime, Python bindings, compiler stacks, and edge runtimes. For a complete map of top-level directories (`tensorflow/core`, `tensorflow/python`, `tensorflow/compiler`, `tensorflow/lite`, `third_party/xla`, `ci/`, and `.github/`), see [Repository Layout](#1.1).

Title: Repository Architecture Overview
```mermaid
graph TB
    subgraph "RepositoryRoot"
        TF_Core["tensorflow/core"]
        TF_Python["tensorflow/python"]
        TF_Compiler["tensorflow/compiler"]
        TF_Lite["tensorflow/lite"]
        XLA["third_party/xla"]
        TSL["third_party/tsl"]
        Tools["tensorflow/tools"]
    end
    
    TF_Python --> TF_Core
    TF_Compiler --> XLA
    TF_Compiler --> TF_Core
    XLA --> TSL
    TF_Lite --> TF_Core
    Tools --> TF_Core
```

Sources: [tensorflow/BUILD:1-140](), [tensorflow/python/BUILD:1-113]()

## Core Subsystems Architecture

The following diagram maps TensorFlow's major subsystems to their primary code locations and entry points:

Title: Subsystems Architecture Map
```mermaid
graph TB
    subgraph "UserAPIs"
        PyAPI["PythonAPI"]
        TFLiteAPI["TFLiteAPI"]
        C_API["StableCAPI"]
    end
    
    subgraph "ExecutionLayer"
        EagerPy["EagerExecution"]
        TFSession["SessionGraph"]
    end
    
    subgraph "GraphRepresentation"
        GraphDef["GraphDefProto"]
        MLIRDialects["MLIRDialects"]
    end
    
    subgraph "Compilation"
        XLACompiler["XLACompiler"]
        TFLiteCompiler["TFLiteConverter"]
    end
    
    subgraph "RuntimeExecution"
        KernelFramework["OpKernelFramework"]
        TFLiteInterp["TFLiteInterpreter"]
    end
    
    PyAPI --> EagerPy
    PyAPI --> C_API
    TFLiteAPI --> TFLiteCompiler
    EagerPy --> C_API
    C_API --> GraphDef
    GraphDef --> MLIRDialects
    MLIRDialects --> XLACompiler
    MLIRDialects --> TFLiteCompiler
    C_API --> KernelFramework
    TFLiteCompiler --> TFLiteInterp
```

Sources: [tensorflow/python/BUILD:141-189](), [tensorflow/core/public/version.h:24-96](), [tensorflow/python/__init__.py:1-10](), [tensorflow/python/ops/BUILD:1-40]()

## Version Management System

TensorFlow uses a multi-layered versioning system defined in `tensorflow/core/public/version.h`:

| Version Component | Definition | Current Value | Purpose |
|------------------|------------|---------------|---------|
| `TF_GRAPH_DEF_VERSION` | Producer version for GraphDef serialization | 2474 | Graph compatibility checking [tensorflow/core/public/version.h:96]() |
| `TF_CHECKPOINT_VERSION` | Checkpoint format version | 1 | Checkpoint backward compatibility [tensorflow/core/public/version.h:110]() |
| `VERSION` | Semantic package version | Defined in `tensorflow/tensorflow.bzl` | User-facing release versioning [tensorflow/tensorflow.bzl:119]() |

The compatibility system uses three primary mechanisms:
1. **Producer/Consumer Versions**: [tensorflow/core/public/version.h:24-35]() defines logic where a consumer executes a graph only if its version is at least the graph's `min_consumer`.
2. **Forward Compatibility Horizon**: [tensorflow/python/compat/compat.py:68-125]() implements `tf.compat.forward_compatible(year, month, day)`, allowing developers to gate new features until a specific date when consumers are expected to be updated. The internal `_FORWARD_COMPATIBILITY_HORIZON` [tensorflow/python/compat/compat.py:32]() is updated daily.
3. **API Versioning**: TensorFlow maintains separate v1 and v2 API initialization files, such as `TENSORFLOW_API_INIT_FILES_V1` and `TENSORFLOW_API_INIT_FILES_V2` [tensorflow/BUILD:219-220]().

Sources: [tensorflow/core/public/version.h:1-112](), [tensorflow/python/compat/compat.py:32-125](), [tensorflow/tensorflow.bzl:119-120](), [tensorflow/BUILD:219-220]()

## Developer Workflow and Build Configuration

Configuring, building, and testing TensorFlow locally involves utilizing Bazel, `.bazelrc` profiles, `configure.py`, and official script trees under `ci/`. For detailed instructions on running Python and C++ test targets, setting up CUDA/ROCm, and managing workspace configurations, see [Getting Started and Developer Workflow](#1.2).

The build process is heavily configured via `.bazelrc` files, such as `tensorflow/.bazelrc` [tensorflow/.bazelrc:1-155]() and `third_party/xla/.bazelrc` [third_party/xla/.bazelrc:1-45](), which import `tensorflow.bazelrc` [third_party/xla/.bazelrc:36](). These files define common options, compiler flags, and remote build execution (RBE) settings. Continuous Integration (CI) builds, such as those for XLA, use scripts like `third_party/xla/build_tools/ci/build.py` [third_party/xla/build_tools/ci/build.py:1-179]() to orchestrate Bazel commands with specific configurations and target patterns.

Title: Build and Dependency Flow
```mermaid
graph LR
    subgraph "Configuration"
        Configure["configure.py"]
        BazelRC_TF[".bazelrc (tensorflow)"]
        BazelRC_XLA[".bazelrc (xla)"]
    end
    
    subgraph "DependencyManagement"
        Workspaces["MODULE.bazel / WORKSPACE"]
        TFRT["TF Runtime (@tf_runtime)"]
        XLA_DEP["XLA (@xla)"]
        ExternalDeps["External Dependencies (e.g., @com_google_absl)"]
    end
    
    subgraph "BuildSystem"
        Bazel["Bazel"]
        Compilation["C++ Compilation"]
        PythonPackage["Python Package Generation"]
    end
    
    subgraph "CI/CD"
        CI_Scripts["ci/official/*"]
        XLA_CI_Build["third_party/xla/build_tools/ci/build.py"]
    end

    Configure --> BazelRC_TF
    BazelRC_TF --> Bazel
    BazelRC_XLA --> Bazel
    BazelRC_XLA --> BazelRC_TF
    Workspaces --> TFRT
    Workspaces --> XLA_DEP
    Workspaces --> ExternalDeps
    TFRT --> Bazel
    XLA_DEP --> Bazel
    ExternalDeps --> Bazel
    Bazel --> Compilation
    Bazel --> PythonPackage
    CI_Scripts --> Bazel
    XLA_CI_Build --> Bazel

    style BazelRC_TF fill:#f9f,stroke:#333,stroke-width:2px
    style BazelRC_XLA fill:#f9f,stroke:#333,stroke-width:2px
    style Workspaces fill:#f9f,stroke:#333,stroke-width:2px
    style XLA_CI_Build fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [tensorflow/.bazelrc:1-155](), [third_party/xla/.bazelrc:1-45](), [third_party/xla/build_tools/ci/build.py:1-179](), [third_party/xla/.bazelrc:36]()

## Key Entry Points

For developers working with specific subsystems, these are the primary entry points:

| Subsystem | Entry Point | Description |
|-----------|-------------|-------------|
| **Python API** | `tensorflow/python/__init__.py` | Main Python module and package initialization [tensorflow/python/BUILD:94-96](). |
| **C Stable ABI** | `tensorflow/c/c_api.h` | Primary C API for session management and graph construction [tensorflow/c/BUILD:73-75](). |
| **Kernel Registration** | `tensorflow/c/kernels.h` | C API for registering custom op kernels. |
| **TFLite Subgraph** | `tensorflow/lite/core/subgraph.h` | Core execution engine for mobile and edge inference [tensorflow/lite/core/subgraph.h:74-95](). |
| **Version Info** | `tensorflow/core/public/version.h` | Central source of truth for GraphDef and Checkpoint versions [tensorflow/core/public/version.h:1-112](). |

Sources: [tensorflow/python/BUILD:94-96](), [tensorflow/python/__init__.py:1-10](), [tensorflow/python/ops/BUILD:1-40](), [tensorflow/core/public/version.h:1-112]()

---

