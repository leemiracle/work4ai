<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 6 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pytorch_blade/.bazelrc](pytorch_blade/.bazelrc)
- [pytorch_blade/BUILD.bazel](pytorch_blade/BUILD.bazel)
- [pytorch_blade/WORKSPACE](pytorch_blade/WORKSPACE)
- [pytorch_blade/bazel/build_defs.bzl](pytorch_blade/bazel/build_defs.bzl)
- [pytorch_blade/bazel/torch_mlir/BUILD](pytorch_blade/bazel/torch_mlir/BUILD)
- [pytorch_blade/bazel_build.py](pytorch_blade/bazel_build.py)
- [pytorch_blade/torch_blade_build.py](pytorch_blade/torch_blade_build.py)
- [scripts/python/common_setup.py](scripts/python/common_setup.py)
- [scripts/python/tao_build.py](scripts/python/tao_build.py)
- [tao/BUILD](tao/BUILD)
- [tao/WORKSPACE](tao/WORKSPACE)
- [tao/workspace0.bzl](tao/workspace0.bzl)
- [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl](third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl)
- [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl](third_party/bazel/blade_disc_helper/build_defs.bzl.tpl)
- [third_party/bazel/blade_service_common/blade_service_common_configure.bzl](third_party/bazel/blade_service_common/blade_service_common_configure.bzl)
- [third_party/bazel/onednn/onednn.BUILD.tpl](third_party/bazel/onednn/onednn.BUILD.tpl)
- [third_party/bazel/third_party/blade_gemm.BUILD](third_party/bazel/third_party/blade_gemm.BUILD)

</details>



This page documents BladeDISC's Bazel-based build system, which orchestrates compilation across multiple hardware platforms, programming languages, and build configurations. The build system supports CPU (x86/AArch64), GPU (CUDA/ROCm/DCU), and various optimization backends.

For information about runtime execution contexts, see [Runtime System](#5). For details about development tools and debugging, see [Development Tools](#8).

## Build System Architecture

The BladeDISC build system consists of multiple layers: Python orchestration scripts, Bazel build rules, and platform-specific configuration templates that work together to support cross-compilation and multi-target builds.

```mermaid
graph TB
    subgraph "Build Orchestration Layer"
        TAO_BUILD["tao_build.py<br/>Main Build Script"]
        COMMON_SETUP["common_setup.py<br/>Shared Utilities"]
        BLADE_BUILD["bazel_build.py<br/>PyTorch Blade Build"]
    end
    
    subgraph "Bazel Configuration Layer"
        BAZELRC[".bazelrc<br/>Build Configurations"]
        WORKSPACE["WORKSPACE<br/>Dependencies"]
        BUILD_DEFS["build_defs.bzl<br/>Build Macros"]
        BLADE_DISC_HELPER["blade_disc_helper_configure.bzl<br/>Environment Detection"]
    end
    
    subgraph "Platform Configuration"
        CPU_CONFIG["CPU Configs<br/>x86/AArch64"]
        GPU_CONFIG["GPU Configs<br/>CUDA/ROCm/DCU"]
        MKLDNN_CONFIG["MKLDNN Config<br/>Intel/ARM Compute"]
        TENSORRT_CONFIG["TensorRT Config<br/>Inference Engine"]
    end
    
    subgraph "Build Targets"
        TAO_COMPILER["tao_compiler_main<br/>DISC Compiler"]
        TAO_BRIDGE["libtao_ops.so<br/>TensorFlow Bridge"]
        TORCH_BLADE["libtorch_blade.so<br/>PyTorch Frontend"]
        DISC_TOOLS["disc-opt, disc-transform<br/>MLIR Tools"]
    end
    
    TAO_BUILD --> BAZELRC
    BLADE_BUILD --> BAZELRC
    COMMON_SETUP --> BLADE_DISC_HELPER
    
    BAZELRC --> CPU_CONFIG
    BAZELRC --> GPU_CONFIG
    BUILD_DEFS --> MKLDNN_CONFIG
    WORKSPACE --> TENSORRT_CONFIG
    
    CPU_CONFIG --> TAO_COMPILER
    GPU_CONFIG --> TAO_BRIDGE
    MKLDNN_CONFIG --> TORCH_BLADE
    TENSORRT_CONFIG --> DISC_TOOLS
```

Sources: [scripts/python/tao_build.py:1-923](), [pytorch_blade/bazel_build.py:1-330](), [scripts/python/common_setup.py:1-785]()

## Main Build Scripts

The build system centers around three primary Python scripts that handle different aspects of the compilation process:

### TAO Build Script (`tao_build.py`)

The main orchestration script handles building both the TAO compiler and bridge components with support for multiple hardware backends.

```mermaid
graph LR
    PARSE_ARGS["parse_args()<br/>Argument Processing"]
    PREPARE_ENV["prepare_env()<br/>Environment Setup"]
    CONFIGURE["configure()<br/>Bazel Configuration"]
    BUILD_COMPILER["build_tao_compiler()<br/>DISC Compiler Build"]
    BUILD_BRIDGE["build_tao_bridge()<br/>TAO Bridge Build"]
    TEST_TARGETS["test_tao_compiler()<br/>test_tao_bridge()"]
    PACKAGE["make_package()<br/>SDK Packaging"]
    
    PARSE_ARGS --> PREPARE_ENV
    PREPARE_ENV --> CONFIGURE
    CONFIGURE --> BUILD_COMPILER
    CONFIGURE --> BUILD_BRIDGE
    BUILD_COMPILER --> TEST_TARGETS
    BUILD_BRIDGE --> TEST_TARGETS
    TEST_TARGETS --> PACKAGE
```

Key build stages and their Bazel targets:

| Stage | Primary Targets | Configuration Flags |
|-------|----------------|-------------------|
| Compiler Build | `//decoupling:tao_compiler_main`<br/>`//mlir/disc:disc-opt` | `--config=cuda/dcu/rocm/disc_x86` |
| Bridge Build | `//:libtao_ops.so` | `--config=disc_cuda/disc_dcu` |
| Testing | `//mlir/disc/IR/tests/...`<br/>`//mlir/disc/transforms/tests/...` | `--test_tag_filters=-gpu/-cpu` |

Sources: [scripts/python/tao_build.py:273-341](), [scripts/python/tao_build.py:471-477](), [scripts/python/tao_build.py:344-441]()

### PyTorch Blade Build (`bazel_build.py`)

Specialized build system for the PyTorch frontend that extends the base `TorchBladeBuild` class with Bazel-specific configuration.

```mermaid
graph TB
    TORCH_BUILD_CLASS["TorchBladeBuild<br/>Base Build Class"]
    BAZEL_BUILD_CLASS["BazelBuild<br/>Bazel Extension"]
    
    subgraph "Build Configuration"
        DISC_BASE_OPTS["disc_base_opts[]<br/>Basic Bazel Options"]
        TORCH_EXTRA_OPTS["torch_extra_opts[]<br/>PyTorch-specific Flags"]
        CONFIGS["configs[]<br/>Hardware Configurations"]
    end
    
    subgraph "Build Targets"
        RAL_LIB["libral_base_context.so<br/>Runtime Abstraction"]
        CUSTOM_OPS["libdisc_custom_ops.so<br/>Custom Operations"]
        TORCH_BLADE_LIB["libtorch_blade.so<br/>Main Library"]
        TORCH_BLADE_PY["_torch_blade.so<br/>Python Bindings"]
    end
    
    TORCH_BUILD_CLASS --> BAZEL_BUILD_CLASS
    BAZEL_BUILD_CLASS --> DISC_BASE_OPTS
    BAZEL_BUILD_CLASS --> TORCH_EXTRA_OPTS
    BAZEL_BUILD_CLASS --> CONFIGS
    
    CONFIGS --> RAL_LIB
    CONFIGS --> CUSTOM_OPS
    CONFIGS --> TORCH_BLADE_LIB
    CONFIGS --> TORCH_BLADE_PY
```

Sources: [pytorch_blade/bazel_build.py:51-194](), [pytorch_blade/bazel_build.py:66-74](), [pytorch_blade/torch_blade_build.py:34-174]()

## Bazel Configuration System

The build system uses a hierarchical Bazel configuration approach with platform-specific rules and environment detection.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Root Configuration"
        WORKSPACE_ROOT["WORKSPACE<br/>Dependency Management"]
        BAZELRC_ROOT[".bazelrc<br/>Global Build Settings"]
    end
    
    subgraph "Platform Detection"
        BLADE_DISC_HELPER["blade_disc_helper_configure.bzl<br/>Environment Detection"]
        BUILD_DEFS_TPL["build_defs.bzl.tpl<br/>Configuration Template"]
        GENERATED_DEFS["@local_config_blade_disc_helper<br/>Generated Build Rules"]
    end
    
    subgraph "Hardware-Specific Configs"
        CUDA_CONFIG["--config=torch_cuda<br/>NVIDIA GPU Support"]
        DCU_CONFIG["--config=torch_dcu_rocm<br/>DCU/ROCm Support"]
        CPU_CONFIG["--config=torch_x86/torch_aarch64<br/>CPU Optimizations"]
        TENSORRT_CONFIG["--config=torch_tensorrt<br/>TensorRT Integration"]
    end
    
    WORKSPACE_ROOT --> BLADE_DISC_HELPER
    BAZELRC_ROOT --> BLADE_DISC_HELPER
    BLADE_DISC_HELPER --> BUILD_DEFS_TPL
    BUILD_DEFS_TPL --> GENERATED_DEFS
    
    GENERATED_DEFS --> CUDA_CONFIG
    GENERATED_DEFS --> DCU_CONFIG  
    GENERATED_DEFS --> CPU_CONFIG
    GENERATED_DEFS --> TENSORRT_CONFIG
```

### Environment Variable Detection

The `blade_disc_helper_configure.bzl` rule detects build environment and generates configuration:

| Environment Variable | Template Placeholder | Generated Function |
|---------------------|---------------------|-------------------|
| `CC`, `CXX` | `%{CC_BIN_PATH}`, `%{CXX_BIN_PATH}` | `cc_bin_path()`, `cxx_bin_path()` |
| `NVCC` | `%{NVCC_BIN_PATH}` | `nvcc_bin_path()` |
| `DISC_BUILD_VERSION` | `%{DISC_BUILD_VERSION}` | `disc_build_version()` |
| `BLADE_GEMM_NVCC` | `%{BLADE_GEMM_NVCC}` | `blade_gemm_nvcc()` |

Sources: [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl:26-77](), [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl:1-101]()

## Cross-Platform Support

The build system supports multiple hardware architectures through conditional compilation and platform-specific optimization libraries.

### Platform Configuration Matrix

```mermaid
graph TB
    subgraph "CPU Platforms"
        X86["x86_64<br/>Intel/AMD CPUs"]
        AARCH64["AArch64<br/>ARM64 CPUs"]
    end
    
    subgraph "GPU Platforms"  
        CUDA["CUDA<br/>NVIDIA GPUs"]
        ROCM["ROCm<br/>AMD GPUs"]
        DCU["DCU<br/>Hygon GPUs"]
    end
    
    subgraph "Optimization Libraries"
        MKLDNN["MKLDNN/oneDNN<br/>Intel Math Kernel"]
        ACL["ARM Compute Library<br/>ARM Optimizations"]
        BLADE_GEMM["BladeGEMM<br/>Custom GEMM Kernels"]
        TENSORRT["TensorRT<br/>Inference Engine"]
    end
    
    X86 --> MKLDNN
    AARCH64 --> ACL
    AARCH64 --> MKLDNN
    CUDA --> BLADE_GEMM
    CUDA --> TENSORRT
    ROCM --> BLADE_GEMM
```

### MKLDNN/oneDNN Configuration

The system builds optimized math libraries for both x86 and AArch64 platforms:

```mermaid
graph LR
    CONFIG_MKLDNN["config_mkldnn()<br/>Configuration Setup"]
    DOWNLOAD_MKL["Download MKL<br/>x86 Math Libraries"]
    BUILD_ACL["Build ACL<br/>ARM Compute Library"]
    CMAKE_CONFIG["CMake Configuration<br/>Platform-specific Flags"]
    BUILD_MKLDNN["build_mkldnn()<br/>Library Compilation"]
    
    CONFIG_MKLDNN --> DOWNLOAD_MKL
    CONFIG_MKLDNN --> BUILD_ACL  
    DOWNLOAD_MKL --> CMAKE_CONFIG
    BUILD_ACL --> CMAKE_CONFIG
    CMAKE_CONFIG --> BUILD_MKLDNN
```

Sources: [scripts/python/common_setup.py:269-346](), [pytorch_blade/.bazelrc:22-23](), [third_party/bazel/onednn/onednn.BUILD.tpl:1-55]()

## Build Targets and Dependencies

The build system produces several key artifacts organized into logical components:

### Core Build Targets

```mermaid
graph TB
    subgraph "Compiler Targets"
        TAO_COMPILER_MAIN["//decoupling:tao_compiler_main<br/>Main DISC Compiler Binary"]
        DISC_OPT["//mlir/disc:disc-opt<br/>MLIR Optimization Tool"]
        DISC_REPLAY["//mlir/disc/tools/disc-replay:disc-replay-main<br/>Replay Tool"]
    end
    
    subgraph "Bridge Targets"
        LIBTAO_OPS["//:libtao_ops.so<br/>TensorFlow Operations Library"]
        TAO_BRIDGE_LIB["tao_bridge<br/>Core Bridge Library"]
        VERSION_HEADER["version_header_genrule<br/>Build Version Info"]
    end
    
    subgraph "PyTorch Targets"
        RAL_BASE["@org_disc_compiler//mlir/ral:libral_base_context.so<br/>Runtime Abstraction Layer"]
        DISC_CUSTOM_OPS["@org_disc_compiler//mlir/custom_ops:libdisc_custom_ops.so<br/>Custom Operations"]
        TORCH_BLADE_SO["//pytorch_blade:libtorch_blade.so<br/>Main PyTorch Library"]
        TORCH_BLADE_PY["//pytorch_blade:_torch_blade.so<br/>Python Bindings"]
    end
    
    VERSION_HEADER --> TAO_BRIDGE_LIB
    TAO_BRIDGE_LIB --> LIBTAO_OPS
    RAL_BASE --> TORCH_BLADE_SO
    DISC_CUSTOM_OPS --> TORCH_BLADE_SO
    TORCH_BLADE_SO --> TORCH_BLADE_PY
```

### Dependency Management

The build system uses Bazel workspaces to manage complex dependency relationships:

| Workspace | Purpose | Key Dependencies |
|-----------|---------|------------------|
| `org_tensorflow` | TensorFlow Integration | MLIR, Protocol Buffers, CUDA |
| `org_disc_compiler` | DISC Compiler | LLVM/MLIR, Custom Dialects |
| `org_torch_blade` | PyTorch Frontend | LibTorch, Pybind11, TensorRT |
| `local_config_*` | Platform Configuration | Generated based on environment |

Sources: [pytorch_blade/bazel_build.py:66-74](), [tao/BUILD:48-213](), [pytorch_blade/WORKSPACE:80-179]()

## Environment Configuration and Version Management

The build system generates version information and manages environment-specific settings through template-based configuration.

### Version Header Generation

```mermaid
graph LR
    INPUT_TEMPLATE["tao_bridge/version.h.in<br/>Version Template"]
    ENV_VARS["Environment Variables<br/>DISC_BUILD_*"]
    GENRULE["version_header_genrule<br/>Template Processing"]
    VERSION_HEADER["tao_bridge/version.h<br/>Generated Header"]
    
    INPUT_TEMPLATE --> GENRULE
    ENV_VARS --> GENRULE
    GENRULE --> VERSION_HEADER
```

The build system captures build metadata including:
- `DISC_BUILD_VERSION`: Software version from `VERSION` file
- `DISC_BUILD_GIT_BRANCH` / `DISC_BUILD_GIT_HEAD`: Git commit information  
- `DISC_BUILD_HOST` / `DISC_BUILD_IP`: Build machine details
- `DISC_BUILD_TIME`: Timestamp of compilation

Sources: [tao/BUILD:29-55](), [scripts/python/tao_build.py:212-219](), [scripts/python/tao_build.py:578-586]()

## Testing and CI Integration

The build system includes comprehensive testing infrastructure with hardware-specific test filtering and CI/CD integration.

### Test Organization

```mermaid
graph TB
    subgraph "Compiler Tests"
        DISC_IR_TESTS["//mlir/disc/IR/tests/...<br/>MLIR Dialect Tests"]
        DISC_TRANSFORMS_TESTS["//mlir/disc/transforms/tests/...<br/>Transform Pass Tests"]
        DISC_E2E_TESTS["//mlir/disc/tests/...<br/>End-to-End Tests"]
        DISC_PDLL_TESTS["//mlir/disc/tools/disc-pdll/tests/...<br/>Pattern Language Tests"]
    end
    
    subgraph "Bridge Tests"
        TAO_BRIDGE_CPP["tao_bridge_tests<br/>C++ Unit Tests"]
        TAO_BRIDGE_PY["Python Bridge Tests<br/>test_mlir*.py"]
        TAO_PORT_TESTS["tao_port_tests<br/>TensorFlow Port Tests"]
    end
    
    subgraph "PyTorch Tests"
        TORCH_BLADE_SUITE["//pytorch_blade:torch_blade_test_suite<br/>Core PyTorch Tests"]
        MHLO_TESTS["//tests/mhlo/...<br/>MHLO Conversion Tests"]
        TORCHSCRIPT_TESTS["//tests/torchscript/...<br/>TorchScript Tests"]
    end
    
    subgraph "Test Filtering"
        GPU_FILTER["--test_tag_filters=-cpu<br/>GPU-only Tests"]
        CPU_FILTER["--test_tag_filters=-gpu<br/>CPU-only Tests"]
    end
    
    DISC_IR_TESTS --> GPU_FILTER
    DISC_TRANSFORMS_TESTS --> GPU_FILTER
    TAO_BRIDGE_CPP --> GPU_FILTER
    TORCH_BLADE_SUITE --> CPU_FILTER
```

### CI Build Configuration

The build system adapts to CI environments with optimized settings:

| CI Setting | Configuration | Purpose |
|------------|---------------|---------|
| `running_on_ci()` | `--noshow_loading_progress --show_progress_rate_limit=600` | Reduce CI log verbosity |
| Remote Cache | `--remote_cache=${TF_REMOTE_CACHE}` | Speed up builds |
| Test Output | `--test_output=errors` | Show only failed tests |
| Parallel Jobs | `--jobs=10` (CI) vs `--jobs=30` (local) | Resource management |

Sources: [scripts/python/tao_build.py:344-441](), [pytorch_blade/bazel_build.py:260-306](), [scripts/python/common_setup.py:198-225]()

---

