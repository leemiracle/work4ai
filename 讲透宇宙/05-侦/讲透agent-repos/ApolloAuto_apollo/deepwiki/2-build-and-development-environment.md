<!-- source: DeepWiki mcp.deepwiki.com · repo ApolloAuto/apollo · page 2 Build and Development Environment · fetched 2026-11-19 -->

# Build and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.bazelrc](.bazelrc)
- [.gitignore](.gitignore)
- [BUILD](BUILD)
- [apollo.doxygen](apollo.doxygen)
- [apollo.sh](apollo.sh)
- [cyber/.release.bash](cyber/.release.bash)
- [docker/build/.dockerignore](docker/build/.dockerignore)
- [docker/build/build_docker.sh](docker/build/build_docker.sh)
- [docker/build/installers/FastRTPS_1.5.0.patch](docker/build/installers/FastRTPS_1.5.0.patch)
- [docker/build/installers/install_adv_plat.sh](docker/build/installers/install_adv_plat.sh)
- [docker/build/installers/install_cmake.sh](docker/build/installers/install_cmake.sh)
- [docker/build/installers/install_deviceQuery.sh](docker/build/installers/install_deviceQuery.sh)
- [docker/build/installers/install_fast-rtps.sh](docker/build/installers/install_fast-rtps.sh)
- [docker/build/installers/install_geo_adjustment.sh](docker/build/installers/install_geo_adjustment.sh)
- [docker/build/installers/install_libtorch.sh](docker/build/installers/install_libtorch.sh)
- [docker/build/installers/install_llvm_clang.sh](docker/build/installers/install_llvm_clang.sh)
- [docker/build/installers/install_magma.sh](docker/build/installers/install_magma.sh)
- [docker/build/installers/install_minimal_environment.sh](docker/build/installers/install_minimal_environment.sh)
- [docker/build/installers/install_mkl.sh](docker/build/installers/install_mkl.sh)
- [docker/build/installers/install_openh264.sh](docker/build/installers/install_openh264.sh)
- [docker/build/installers/install_qt.sh](docker/build/installers/install_qt.sh)
- [docker/build/installers/install_qt5_qtbase.sh](docker/build/installers/install_qt5_qtbase.sh)
- [docker/build/installers/install_visualizer_deps.sh](docker/build/installers/install_visualizer_deps.sh)
- [docker/build/installers/installer_base.sh](docker/build/installers/installer_base.sh)
- [docker/build/installers/post_install.sh](docker/build/installers/post_install.sh)
- [docker/build/rcfiles/sources.list.cn.aarch64](docker/build/rcfiles/sources.list.cn.aarch64)
- [docker/build/runtime.x86_64.dockerfile.sample](docker/build/runtime.x86_64.dockerfile.sample)
- [docker/build/standalone.x86_64.dockerfile](docker/build/standalone.x86_64.dockerfile)
- [docker/build/standalone.x86_64.sh](docker/build/standalone.x86_64.sh)
- [docker/scripts/BUILD](docker/scripts/BUILD)
- [docker/scripts/dev_into.sh](docker/scripts/dev_into.sh)
- [docker/scripts/dev_start.sh](docker/scripts/dev_start.sh)
- [modules/calibration/BUILD](modules/calibration/BUILD)
- [modules/dreamview/backend/teleop/teleop.cc](modules/dreamview/backend/teleop/teleop.cc)
- [modules/dreamview/backend/teleop/teleop_test.cc](modules/dreamview/backend/teleop/teleop_test.cc)
- [scripts/BUILD](scripts/BUILD)
- [scripts/apollo.bashrc](scripts/apollo.bashrc)
- [scripts/apollo_base.sh](scripts/apollo_base.sh)
- [scripts/apollo_buildify.sh](scripts/apollo_buildify.sh)
- [scripts/apollo_ci.sh](scripts/apollo_ci.sh)
- [scripts/apollo_clean.sh](scripts/apollo_clean.sh)
- [scripts/apollo_config.sh](scripts/apollo_config.sh)
- [scripts/apollo_coverage.sh](scripts/apollo_coverage.sh)
- [scripts/apollo_docs.sh](scripts/apollo_docs.sh)
- [scripts/apollo_lint.sh](scripts/apollo_lint.sh)
- [scripts/apollo_release.sh](scripts/apollo_release.sh)
- [scripts/docker_start_user.sh](scripts/docker_start_user.sh)
- [scripts/install_dv_plugins.sh](scripts/install_dv_plugins.sh)
- [scripts/ota.sh](scripts/ota.sh)
- [third_party/libtorch/3rd-libtorch-gpu.BUILD](third_party/libtorch/3rd-libtorch-gpu.BUILD)
- [tools/bootstrap.py](tools/bootstrap.py)
- [tox.ini](tox.ini)

</details>



This document covers Apollo's comprehensive build and development environment system, including Docker-based containerization, the main build orchestration system, workspace configuration, and GPU integration. The system provides a standardized, reproducible development environment that supports both CPU and GPU builds across x86_64 and aarch64 architectures.

For information about the Core Runtime Framework that manages inter-process communication and task scheduling, see [Core Runtime Framework (Cyber RT)](#3). For details about individual system modules like Planning and Prediction, see their respective documentation sections.

## Architecture Overview

Apollo's build environment is structured as a multi-layered system that provides consistent development and build capabilities across different platforms and hardware configurations.

```mermaid
graph TB
    subgraph "Developer Interface"
        APOLLO_SH["apollo.sh<br/>Main entry point"]
        DEV_START["dev_start.sh<br/>Container startup"]
    end
    
    subgraph "Build Orchestration"
        APOLLO_BASE["apollo_base.sh<br/>Core build functions"]
        APOLLO_ACTION["apollo_action.sh<br/>Build execution"]
        APOLLO_CONFIG["apollo_config.sh<br/>Configuration management"]
    end
    
    subgraph "Environment Management"
        APOLLO_BASHRC["apollo.bashrc<br/>Environment setup"]
        BOOTSTRAP["bootstrap.py<br/>Interactive configuration"]
        AEM["aem<br/>Apollo Environment Manager"]
    end
    
    subgraph "Docker Infrastructure"
        BUILD_DOCKER["build_docker.sh<br/>Image construction"]
        DOCKERFILES["*.dockerfile<br/>Multi-stage builds"]
        INSTALLERS["installers/<br/>Package installation"]
    end
    
    subgraph "Build Backend"
        BAZEL["Bazel Build System"]
        WORKSPACE["WORKSPACE configuration"]
        GPU_CONFIG["GPU detection & setup"]
    end
    
    APOLLO_SH --> APOLLO_BASE
    APOLLO_SH --> APOLLO_CONFIG
    DEV_START --> AEM
    
    APOLLO_BASE --> APOLLO_ACTION
    APOLLO_CONFIG --> BOOTSTRAP
    
    APOLLO_BASHRC --> GPU_CONFIG
    BOOTSTRAP --> WORKSPACE
    
    AEM --> BUILD_DOCKER
    BUILD_DOCKER --> DOCKERFILES
    DOCKERFILES --> INSTALLERS
    
    APOLLO_ACTION --> BAZEL
    WORKSPACE --> BAZEL
```

**Sources:** [apollo.sh:1-262](), [docker/scripts/dev_start.sh:1-27](), [scripts/apollo_base.sh:1-722](), [scripts/apollo.bashrc:1-354]()

## Docker Environment System

Apollo uses a sophisticated Docker-based development environment that provides consistent tooling and dependencies across different host systems. The environment management is handled through the Apollo Environment Manager (AEM) system.

### Container Lifecycle Management

```mermaid
graph TB
    subgraph "Entry Points"
        DEV_START["dev_start.sh"]
        DEV_INTO["dev_into.sh"]
    end
    
    subgraph "AEM Core"
        AEM_BINARY["aem<br/>/aem/aem"]
        AEM_START["aem start"]
        AEM_ENTER["aem enter"]
    end
    
    subgraph "Container Operations"
        CONTAINER_START["Container Creation<br/>apollo_dev_$USER"]
        CONTAINER_ATTACH["Container Attachment<br/>Existing session"]
        USER_SETUP["docker_start_user.sh<br/>User account creation"]
    end
    
    subgraph "Environment Setup"
        APOLLO_BASHRC_SETUP["apollo.bashrc sourcing"]
        GPU_DETECTION["determine_gpu_use_target()"]
        PATH_SETUP["Library path configuration"]
    end
    
    DEV_START --> AEM_BINARY
    DEV_INTO --> AEM_BINARY
    
    AEM_BINARY --> AEM_START
    AEM_BINARY --> AEM_ENTER
    
    AEM_START --> CONTAINER_START
    AEM_ENTER --> CONTAINER_ATTACH
    
    CONTAINER_START --> USER_SETUP
    CONTAINER_ATTACH --> APOLLO_BASHRC_SETUP
    
    USER_SETUP --> APOLLO_BASHRC_SETUP
    APOLLO_BASHRC_SETUP --> GPU_DETECTION
    APOLLO_BASHRC_SETUP --> PATH_SETUP
```

**Sources:** [docker/scripts/dev_start.sh:18-26](), [docker/scripts/dev_into.sh:18-26](), [scripts/docker_start_user.sh:20-127](), [scripts/apollo.bashrc:107-168]()

### Docker Image Build Pipeline

The Docker build system supports multi-stage builds with different target configurations for various hardware architectures and GPU platforms.

```mermaid
graph LR
    subgraph "Build Stages"
        BASE["base<br/>CUDA/ROCm foundation"]
        CYBER["cyber<br/>Fast-RTPS + minimal deps"]
        DEV["dev<br/>Full development tools"]
        RUNTIME["runtime<br/>Production libraries"]
    end
    
    subgraph "Architecture Support"
        X86_64["x86_64<br/>Intel/AMD"]
        AARCH64["aarch64<br/>ARM64/Jetson"]
    end
    
    subgraph "GPU Variants"
        NVIDIA_GPU["nvidia<br/>CUDA support"]
        AMD_GPU["amd<br/>ROCm support"]
    end
    
    subgraph "Build Script"
        BUILD_DOCKER_SH["build_docker.sh<br/>determine_target_arch_and_stage()<br/>determine_images_in_out()"]
    end
    
    BASE --> CYBER
    CYBER --> DEV
    CYBER --> RUNTIME
    
    BUILD_DOCKER_SH --> BASE
    BUILD_DOCKER_SH --> X86_64
    BUILD_DOCKER_SH --> AARCH64
    BUILD_DOCKER_SH --> NVIDIA_GPU
    BUILD_DOCKER_SH --> AMD_GPU
```

**Sources:** [docker/build/build_docker.sh:93-296](), [docker/build/build_docker.sh:184-245](), [docker/build/build_docker.sh:247-279]()

## Build System Architecture

Apollo's build system is orchestrated through `apollo.sh`, which provides a unified interface for all build, test, and development operations. The system integrates with Bazel for actual compilation while providing Apollo-specific configurations and optimizations.

### Main Build Flow

```mermaid
graph TB
    subgraph "apollo.sh Command Processing"
        APOLLO_SH_MAIN["main()<br/>Command dispatch"]
        APOLLO_ENV_SETUP["apollo_env_setup()<br/>Environment validation"]
        CHECK_FUNCTIONS["check_architecture_support()<br/>check_platform_support()<br/>check_minimal_memory_requirement()"]
    end
    
    subgraph "Build Execution"
        APOLLO_ACTION["apollo_action.sh<br/>--build flag processing"]
        APOLLO_BASE_FUNCTIONS["run_bazel()<br/>determine_cpu_or_gpu()<br/>determine_targets()"]
        BAZEL_EXECUTION["bazel build/test<br/>with computed options"]
    end
    
    subgraph "Configuration Management"
        CMDLINE_OPTIONS["CMDLINE_OPTIONS<br/>--config=cpu/gpu/opt"]
        SHORTHAND_TARGETS["SHORTHAND_TARGETS<br/>Module selection"]
        DISABLED_TARGETS["DISABLED_TARGETS<br/>Platform exclusions"]
    end
    
    APOLLO_SH_MAIN --> APOLLO_ENV_SETUP
    APOLLO_ENV_SETUP --> CHECK_FUNCTIONS
    CHECK_FUNCTIONS --> APOLLO_ACTION
    
    APOLLO_ACTION --> APOLLO_BASE_FUNCTIONS
    APOLLO_BASE_FUNCTIONS --> CMDLINE_OPTIONS
    APOLLO_BASE_FUNCTIONS --> SHORTHAND_TARGETS
    APOLLO_BASE_FUNCTIONS --> DISABLED_TARGETS
    
    CMDLINE_OPTIONS --> BAZEL_EXECUTION
    SHORTHAND_TARGETS --> BAZEL_EXECUTION
    DISABLED_TARGETS --> BAZEL_EXECUTION
```

**Sources:** [apollo.sh:158-261](), [apollo.sh:66-100](), [scripts/apollo_base.sh:648-721](), [scripts/apollo_base.sh:577-606]()

### Target Determination and Filtering

The build system automatically determines which components to build based on the specified modules and applies platform-specific filtering to exclude unsupported targets.

```mermaid
graph TB
    subgraph "Target Resolution"
        DETERMINE_TARGETS["determine_targets()<br/>Module to Bazel target mapping"]
        COMPONENT_CHECK["Component directory validation<br/>//modules/${component}/..."]
        CYBER_SPECIAL["Cyber special case<br/>//cyber/... union //modules/tools/visualizer/..."]
    end
    
    subgraph "Platform Filtering"
        DETERMINE_DISABLED["determine_disabled_targets()<br/>Platform-specific exclusions"]
        DRIVERS_DISABLED["_determine_drivers_disabled()<br/>ESD CAN library check"]
        PERCEPTION_DISABLED["_determine_perception_disabled()<br/>GPU/TensorRT availability"]
        LOCALIZATION_DISABLED["_determine_localization_disabled()<br/>x86_64 MSF requirement"]
    end
    
    subgraph "Final Processing"
        FORMAT_TARGETS["format_bazel_targets()<br/>union/except to space/minus"]
        BAZEL_QUERY["Final Bazel target list"]
    end
    
    DETERMINE_TARGETS --> COMPONENT_CHECK
    COMPONENT_CHECK --> CYBER_SPECIAL
    
    DETERMINE_DISABLED --> DRIVERS_DISABLED
    DETERMINE_DISABLED --> PERCEPTION_DISABLED
    DETERMINE_DISABLED --> LOCALIZATION_DISABLED
    
    CYBER_SPECIAL --> FORMAT_TARGETS
    DRIVERS_DISABLED --> FORMAT_TARGETS
    PERCEPTION_DISABLED --> FORMAT_TARGETS
    LOCALIZATION_DISABLED --> FORMAT_TARGETS
    
    FORMAT_TARGETS --> BAZEL_QUERY
```

**Sources:** [scripts/apollo_base.sh:577-606](), [scripts/apollo_base.sh:541-575](), [scripts/apollo_base.sh:508-540](), [scripts/apollo_base.sh:608-613]()

## Configuration System

Apollo uses a sophisticated configuration management system that handles both interactive and non-interactive setup of build parameters, Python environments, and hardware-specific options.

### Configuration Bootstrap Process

```mermaid
graph TB
    subgraph "Configuration Entry"
        APOLLO_CONFIG_SH["apollo_config.sh<br/>Configuration orchestrator"]
        INTERACTIVE_MODE["--interactive<br/>User prompts"]
        NONINTERACTIVE_MODE["--noninteractive<br/>Default values"]
    end
    
    subgraph "Bootstrap Core"
        BOOTSTRAP_PY["bootstrap.py<br/>run_bootstrap()"]
        SETUP_COMMON_DIRS["setup_common_dirs()<br/>Cache and dist directories"]
        SETUP_PYTHON["setup_python()<br/>Python path configuration"]
        SETUP_CUDA_ROCM["setup_cuda() / setup_rocm()<br/>GPU configuration"]
    end
    
    subgraph "Output Generation"
        APOLLO_BAZELRC[".apollo.bazelrc<br/>Generated configuration"]
        WRITE_ACTION_ENV["write_action_env_to_bazelrc()"]
        WRITE_BUILD_VAR["write_build_var_to_bazelrc()"]
    end
    
    APOLLO_CONFIG_SH --> INTERACTIVE_MODE
    APOLLO_CONFIG_SH --> NONINTERACTIVE_MODE
    
    INTERACTIVE_MODE --> BOOTSTRAP_PY
    NONINTERACTIVE_MODE --> BOOTSTRAP_PY
    
    BOOTSTRAP_PY --> SETUP_COMMON_DIRS
    BOOTSTRAP_PY --> SETUP_PYTHON
    BOOTSTRAP_PY --> SETUP_CUDA_ROCM
    
    SETUP_COMMON_DIRS --> APOLLO_BAZELRC
    SETUP_PYTHON --> WRITE_ACTION_ENV
    SETUP_CUDA_ROCM --> WRITE_BUILD_VAR
    
    WRITE_ACTION_ENV --> APOLLO_BAZELRC
    WRITE_BUILD_VAR --> APOLLO_BAZELRC
```

**Sources:** [scripts/apollo_config.sh:25-74](), [tools/bootstrap.py:212-229](), [tools/bootstrap.py:231-341](), [tools/bootstrap.py:141-160]()

## GPU Support and Hardware Detection

Apollo's build system includes comprehensive GPU detection and configuration support for both NVIDIA CUDA and AMD ROCm platforms, with automatic hardware capability detection.

### GPU Detection and Setup

```mermaid
graph TB
    subgraph "GPU Detection"
        DETERMINE_GPU_USE["determine_gpu_use_target()<br/>Hardware detection"]
        NVIDIA_CHECK["nvidia-smi availability<br/>NVIDIA GPU detection"]
        ROCM_CHECK["rocm-smi availability<br/>AMD GPU detection"]
        CROSS_PLATFORM["/.cross-platform<br/>Force GPU mode"]
    end
    
    subgraph "Platform Configuration"
        USE_GPU_TARGET["USE_GPU_TARGET<br/>0=CPU, 1=GPU"]
        GPU_PLATFORM["GPU_PLATFORM<br/>NVIDIA/AMD/UNKNOWN"]
        TF_NEED_CUDA["TF_NEED_CUDA export"]
        TF_NEED_ROCM["TF_NEED_ROCM export"]
    end
    
    subgraph "Build Integration"
        SETUP_GPU_SUPPORT["setup_gpu_support()<br/>Environment setup"]
        DETERMINE_CPU_OR_GPU["determine_cpu_or_gpu()<br/>Build mode selection"]
        CMDLINE_OPTIONS_GPU["--config=gpu/cpu<br/>Bazel configuration"]
    end
    
    DETERMINE_GPU_USE --> NVIDIA_CHECK
    DETERMINE_GPU_USE --> ROCM_CHECK
    DETERMINE_GPU_USE --> CROSS_PLATFORM
    
    NVIDIA_CHECK --> USE_GPU_TARGET
    ROCM_CHECK --> GPU_PLATFORM
    CROSS_PLATFORM --> TF_NEED_CUDA
    
    USE_GPU_TARGET --> TF_NEED_ROCM
    GPU_PLATFORM --> SETUP_GPU_SUPPORT
    
    SETUP_GPU_SUPPORT --> DETERMINE_CPU_OR_GPU
    DETERMINE_CPU_OR_GPU --> CMDLINE_OPTIONS_GPU
```

**Sources:** [scripts/apollo.bashrc:107-168](), [scripts/apollo.bashrc:328-345](), [scripts/apollo_base.sh:615-646]()

### Hardware Architecture Support Matrix

The build system supports multiple hardware architectures with specific optimizations and library configurations for each platform.

| Architecture | GPU Support | Special Considerations |
|--------------|-------------|----------------------|
| `x86_64` | NVIDIA CUDA, AMD ROCm | Full feature support, AVX2 optimizations |
| `aarch64` | NVIDIA CUDA (Jetson) | Limited ROCm support, ARM-specific builds |

**Sources:** [scripts/apollo_base.sh:711-715](), [apollo.sh:18-34](), [scripts/apollo.bashrc:119-162]()

## Environment Variables and Path Management

Apollo's environment setup involves comprehensive path management, library configuration, and environment variable setup to ensure consistent build and runtime behavior.

### Environment Setup Flow

```mermaid
graph TB
    subgraph "Initial Setup"
        APOLLO_BASHRC_SOURCE["apollo.bashrc sourcing"]
        APOLLO_ROOT_DIR["APOLLO_ROOT_DIR<br/>Repository root"]
        APOLLO_IN_DOCKER["APOLLO_IN_DOCKER<br/>Container detection"]
    end
    
    subgraph "Path Configuration"
        APOLLO_CACHE_DIR["APOLLO_CACHE_DIR<br/>Build cache location"]
        APOLLO_BAZEL_DIST_DIR["APOLLO_BAZEL_DIST_DIR<br/>Bazel distribution cache"]
        APOLLO_SYSROOT_DIR["APOLLO_SYSROOT_DIR<br/>/opt/apollo/sysroot"]
    end
    
    subgraph "Library Paths"
        SET_LIB_PATH["set_lib_path()<br/>Python and library paths"]
        PYTHONPATH_SETUP["PYTHONPATH configuration<br/>modules/tools, modules/teleop"]
        LD_LIBRARY_PATH["LD_LIBRARY_PATH<br/>libtorch_cpu/gpu"]
    end
    
    subgraph "GPU Environment"
        PATHPREPEND_CUDA["/usr/local/cuda/bin<br/>CUDA tools"]
        TORCH_PATH_SETUP["libtorch_cpu/gpu selection<br/>Based on USE_GPU_TARGET"]
    end
    
    APOLLO_BASHRC_SOURCE --> APOLLO_ROOT_DIR
    APOLLO_ROOT_DIR --> APOLLO_IN_DOCKER
    
    APOLLO_IN_DOCKER --> APOLLO_CACHE_DIR
    APOLLO_CACHE_DIR --> APOLLO_BAZEL_DIST_DIR
    APOLLO_BAZEL_DIST_DIR --> APOLLO_SYSROOT_DIR
    
    APOLLO_SYSROOT_DIR --> SET_LIB_PATH
    SET_LIB_PATH --> PYTHONPATH_SETUP
    PYTHONPATH_SETUP --> LD_LIBRARY_PATH
    
    LD_LIBRARY_PATH --> PATHPREPEND_CUDA
    PATHPREPEND_CUDA --> TORCH_PATH_SETUP
```

**Sources:** [scripts/apollo.bashrc:28-46](), [scripts/apollo_base.sh:45-51](), [scripts/apollo.bashrc:328-353]()

## Build Commands and Options

Apollo provides a comprehensive set of build commands through `apollo.sh` with various configuration options for different build types and target selections.

### Available Build Commands

| Command | Description | Configuration |
|---------|-------------|---------------|
| `build` | Standard build | Default configuration |
| `build_opt` | Optimized build | `--config=opt` |
| `build_dbg` | Debug build | `--config=dbg` |
| `build_cpu` | CPU-only build | `--config=cpu` |
| `build_gpu` | GPU-enabled build | `--config=gpu` |
| `build_opt_gpu` | Optimized GPU build | `--config=opt --config=gpu` |
| `test` | Run unit tests | `--config=unit_test` |
| `coverage` | Coverage analysis | Coverage reporting enabled |
| `lint` | Code style checks | `cpplint`, `flake8`, `shellcheck` |

**Sources:** [apollo.sh:15-16](), [apollo.sh:173-233]()

### Build Job Configuration

The build system automatically configures job parallelism and resource allocation based on the target architecture and available system resources.

```mermaid
graph LR
    subgraph "Job Configuration"
        NPROC["nproc<br/>CPU count detection"]
        X86_64_OPTS["x86_64<br/>--copt=-mavx2 --host_copt=-mavx2"]
        AARCH64_OPTS["aarch64<br/>--copt=-march=native --copt=-fPIC"]
        MEMORY_LIMIT["--local_ram_resources=HOST_RAM*0.7"]
    end
    
    subgraph "Coverage Mode"
        COVERAGE_JOBS["Coverage jobs<br/>nproc / 2"]
        COVERAGE_SPACES["Coverage spacing<br/>Adjusted formatting"]
    end
    
    NPROC --> X86_64_OPTS
    NPROC --> AARCH64_OPTS
    X86_64_OPTS --> MEMORY_LIMIT
    AARCH64_OPTS --> MEMORY_LIMIT
    
    NPROC --> COVERAGE_JOBS
    COVERAGE_JOBS --> COVERAGE_SPACES
```

**Sources:** [scripts/apollo_base.sh:711-716](), [scripts/apollo_base.sh:684-687]()

---

