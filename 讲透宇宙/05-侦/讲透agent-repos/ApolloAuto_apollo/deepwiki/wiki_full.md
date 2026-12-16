# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [collect_pre.sh](collect_pre.sh)
- [docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md](docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md)
- [docs/02_Quick Start/apollo_8_0_quick_start.md](docs/02_Quick Start/apollo_8_0_quick_start.md)
- [docs/02_Quick Start/demo_guide/images/Apollo_8_0.png](docs/02_Quick Start/demo_guide/images/Apollo_8_0.png)
- [docs/02_Quick Start/demo_guide/images/Apollo_Roadmap_8_0.png](docs/02_Quick Start/demo_guide/images/Apollo_Roadmap_8_0.png)
- [docs/03_Package Management/apollo_buildtool.md](docs/03_Package Management/apollo_buildtool.md)
- [docs/03_Package Management/apollo_env_manager.md](docs/03_Package Management/apollo_env_manager.md)
- [docs/03_Package Management/introduction_to_package_of_apollo.md](docs/03_Package Management/introduction_to_package_of_apollo.md)
- [docs/03_Package Management/launch_and_run_apollo_package_method.md](docs/03_Package Management/launch_and_run_apollo_package_method.md)
- [docs/README.md](docs/README.md)

</details>



## Purpose and Scope

Apollo is a comprehensive open-source autonomous driving platform that provides a complete development, testing, and deployment framework for autonomous vehicles. This document provides an architectural overview of the entire Apollo system, covering its core components, development workflows, and system organization.

The platform accelerates autonomous vehicle development through a modular, package-based architecture that enables developers to work on specific components while leveraging a robust foundation of proven algorithms and infrastructure.

For specific subsystem details:
- Build system and development environment setup: see [Build and Development Environment](#2)
- Real-time framework and communication: see [Core Runtime Framework (Cyber RT)](#3)  
- Individual autonomous driving modules: see [Prediction System](#4), [Planning System](#5), [Control System](#6)
- Visualization and debugging tools: see [Dreamview Visualization System](#7)

## System Architecture Overview

Apollo employs a layered architecture with clear separation between development infrastructure, runtime framework, and autonomous driving algorithms.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Development Infrastructure"
        DOCKER["Docker Environment<br/>dev_start.sh<br/>Container Management"]
        APOLLO_SH["Apollo Orchestration<br/>apollo.sh<br/>Build & Runtime Control"]
        BAZEL["Bazel Build System<br/>WORKSPACE<br/>Cross-platform Compilation"]
        PACKAGE["Package Management<br/>cyberfile.xml<br/>Modular Dependencies"]
    end
    
    subgraph "Runtime Framework"
        CYBER["CyberRT Framework<br/>Real-time Communication<br/>Task Scheduling"]
        MONITOR["Monitor Module<br/>System Health<br/>Resource Tracking"]
    end
    
    subgraph "Autonomous Driving Stack"
        PERCEPTION["Perception Module<br/>Sensor Processing<br/>Environment Detection"]
        PREDICTION["Prediction Module<br/>Behavior Forecasting<br/>Trajectory Estimation"]
        PLANNING["Planning Module<br/>Path Generation<br/>Decision Making"]
        CONTROL["Control Module<br/>Vehicle Actuation<br/>Feedback Control"]
        LOCALIZATION["Localization Module<br/>Position Estimation<br/>Map Alignment"]
    end
    
    subgraph "User Interface & Tools"
        DREAMVIEW["Dreamview<br/>Visualization & Debugging<br/>Web-based Interface"]
        HMI["HMI System<br/>Human-Machine Interface<br/>System Control"]
    end
    
    DOCKER --> APOLLO_SH
    APOLLO_SH --> BAZEL
    BAZEL --> PACKAGE
    PACKAGE --> CYBER
    
    CYBER --> PERCEPTION
    CYBER --> PREDICTION  
    CYBER --> PLANNING
    CYBER --> CONTROL
    CYBER --> LOCALIZATION
    CYBER --> MONITOR
    
    PERCEPTION --> PREDICTION
    PREDICTION --> PLANNING
    PLANNING --> CONTROL
    
    CYBER --> DREAMVIEW
    CYBER --> HMI
    DREAMVIEW --> HMI
```

Sources: [README.md:1-274](), [RELEASE.md:1-293](), [docs/README.md:1-31]()

### Development and Runtime Data Flow

```mermaid
graph LR
    subgraph "Development Phase"
        DEV["Developer<br/>Source Code"]
        AEM["apollo-neo-env-manager-dev<br/>Container Management"]
        BUILDTOOL["buildtool<br/>Package Compilation"]
        WORKSPACE_DIR["Workspace<br/>cyberfile.xml<br/>BUILD files"]
    end
    
    subgraph "Build System"
        BAZEL_BUILD["Bazel Compiler<br/>Cross-platform Build"]
        DEPS["Dependency Resolution<br/>Package Downloads"]
        ARTIFACTS["Build Artifacts<br/>/opt/apollo/neo/packages"]
    end
    
    subgraph "Runtime Environment"
        MAINBOARD["mainboard<br/>Process Launcher"]
        DAG_FILES["DAG Files<br/>Component Configuration"]
        CYBER_SCHED["Cyber Scheduler<br/>Real-time Task Management"]
        CHANNELS["Cyber Channels<br/>Inter-process Communication"]
    end
    
    DEV --> AEM
    AEM --> WORKSPACE_DIR
    WORKSPACE_DIR --> BUILDTOOL
    BUILDTOOL --> BAZEL_BUILD
    BAZEL_BUILD --> DEPS
    DEPS --> ARTIFACTS
    
    ARTIFACTS --> MAINBOARD
    DAG_FILES --> MAINBOARD
    MAINBOARD --> CYBER_SCHED
    CYBER_SCHED --> CHANNELS
```

Sources: [docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md:1-110](), [docs/03_Package Management/apollo_buildtool.md:1-436](), [docs/03_Package Management/apollo_env_manager.md:1-150]()

## Core System Components

### Package Management Architecture

Apollo uses a sophisticated package management system that organizes functionality into reusable, composable modules.

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `cyberfile.xml` | Package metadata and dependencies | Module root directories |
| `BUILD` files | Bazel build configuration | Throughout source tree |
| `buildtool` | Package compilation and installation | Container environment |
| `aem` | Environment and container management | Host system |

### Runtime Communication Framework

The CyberRT framework provides the foundation for all inter-module communication and task scheduling:

```mermaid
graph TB
    subgraph "CyberRT Core"
        SCHEDULER["Scheduler<br/>choreography_scheduler<br/>classic_scheduler"]
        TRANSPORT["Transport Layer<br/>Shared Memory<br/>Message Passing"]
        COMPONENT["Component Framework<br/>Timer Components<br/>Event-driven Components"]
    end
    
    subgraph "Module Integration"
        NODES["Cyber Nodes<br/>Module Containers"]
        CHANNELS_MSG["Channels<br/>Message Topics"]
        SERVICES["Services<br/>Request-Response"]
    end
    
    SCHEDULER --> COMPONENT
    TRANSPORT --> CHANNELS_MSG
    COMPONENT --> NODES
    NODES --> CHANNELS_MSG
    CHANNELS_MSG --> SERVICES
```

Sources: [docs/04_CyberRT/README.md](), [RELEASE.md:9-10]()

### Development Environment Stack

Apollo provides a comprehensive containerized development environment:

```mermaid
graph TB
    subgraph "Host System"
        UBUNTU["Ubuntu 18.04/20.04/22.04<br/>NVIDIA Driver >= 520.61.05<br/>Docker-CE >= 19.03"]
        NVIDIA_TOOLKIT["NVIDIA Container Toolkit<br/>GPU Support"]
    end
    
    subgraph "Container Images"
        BASE_IMG["apollo-env-base<br/>Ubuntu + Dependencies"]
        CYBER_IMG["apollo-env-cyber<br/>CyberRT Framework"]
        DEV_IMG["apollo-env-dev<br/>Development Tools"]
        GPU_IMG["apollo-env-gpu<br/>CUDA/ROCm Support"]
    end
    
    subgraph "Development Tools"
        DEV_START["dev_start.sh<br/>Container Launcher"]
        APOLLO_SCRIPT["apollo.sh<br/>Build Orchestration"]
        AEM_TOOL["aem<br/>Environment Manager"]
    end
    
    UBUNTU --> NVIDIA_TOOLKIT
    NVIDIA_TOOLKIT --> BASE_IMG
    BASE_IMG --> CYBER_IMG
    CYBER_IMG --> DEV_IMG
    DEV_IMG --> GPU_IMG
    
    GPU_IMG --> DEV_START
    GPU_IMG --> APOLLO_SCRIPT  
    GPU_IMG --> AEM_TOOL
```

Sources: [README.md:36-78](), [docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md:24-110]()

## System Evolution and Versions

Apollo has evolved through multiple major releases, each adding significant capabilities:

### Version Progression Overview

| Version | Key Focus | Major Features |
|---------|-----------|----------------|
| Apollo 1.0-2.5 | Basic autonomous driving | GPS waypoint following, lane keeping, highway driving |
| Apollo 3.0-5.5 | Urban road capabilities | Complex scenarios, 360° visibility, curb-to-curb driving |
| Apollo 6.0-7.0 | Deep learning integration | New ML models, data pipelines, Apollo Studio |
| Apollo 8.0 | Package architecture | Modular packages, extensible framework |
| Apollo 9.0 | Developer experience | Dreamview Plus, package management v2.0 |
| Apollo 10.0 | Production readiness | Performance optimization, safety framework, ecosystem expansion |

### Current Architecture (Apollo 10.0)

Apollo 10.0 represents the current state-of-the-art with focus on production deployment:

- **Performance**: 10x improvement in CyberRT framework performance with microsecond-level latency
- **Safety**: ISO 26262 and ISO 21448 compliant functional safety framework  
- **Ecosystem**: Support for 73+ hardware devices from 32+ manufacturers
- **Development**: Enhanced package management, ROS integration, ARM architecture support

Sources: [README.md:82-171](), [RELEASE.md:1-23]()

### Module Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment Options"
        SOURCE["Source Installation<br/>Full Development<br/>Custom Modifications"]
        PACKAGE["Package Installation<br/>Binary Deployment<br/>Production Use"]
        HYBRID["Hybrid Installation<br/>Binary + Source<br/>Selective Development"]
    end
    
    subgraph "Installation Methods"
        AEM_INSTALL["aem install<br/>Package Installation"]
        BUILDTOOL_BUILD["buildtool build<br/>Source Compilation"]
        APT_INSTALL["apt install<br/>System Packages"]
    end
    
    subgraph "Runtime Configurations"
        LAUNCH_FILES["Launch Files<br/>.launch Configuration"]
        DAG_CONFIG["DAG Files<br/>Component Topology"]
        PARAM_FILES["Parameter Files<br/>Module Configuration"]
    end
    
    SOURCE --> BUILDTOOL_BUILD
    PACKAGE --> AEM_INSTALL
    PACKAGE --> APT_INSTALL
    HYBRID --> BUILDTOOL_BUILD
    HYBRID --> AEM_INSTALL
    
    BUILDTOOL_BUILD --> LAUNCH_FILES
    AEM_INSTALL --> DAG_CONFIG
    APT_INSTALL --> PARAM_FILES
```

Sources: [docs/03_Package Management/launch_and_run_apollo_package_method.md:1-198](), [docs/02_Quick Start/apollo_8_0_quick_start.md:1-589]()

Apollo's architecture enables rapid development and deployment of autonomous driving systems through its modular design, comprehensive tooling, and flexible installation options. The system scales from research and development environments to production-ready deployments while maintaining consistency across the development lifecycle.

---

# Page: Build and Development Environment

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

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.bazelrc](.bazelrc)
- [BUILD](BUILD)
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
- [scripts/BUILD](scripts/BUILD)
- [scripts/apollo_release.sh](scripts/apollo_release.sh)
- [scripts/docker_start_user.sh](scripts/docker_start_user.sh)
- [scripts/ota.sh](scripts/ota.sh)
- [third_party/libtorch/3rd-libtorch-gpu.BUILD](third_party/libtorch/3rd-libtorch-gpu.BUILD)

</details>



This page details the Docker-based development environment for the Apollo Autonomous Driving Platform. The Docker environment is designed to provide a reproducible, isolated, and hardware-aware workspace for building, testing, and running Apollo.

## Overview

Apollo uses Docker containers to encapsulate all dependencies, libraries, and tools required for development and runtime. This approach ensures that all developers and CI systems use a consistent environment, regardless of host OS or hardware.

### High-Level Docker Environment Flow

```mermaid
flowchart TD
    DevStartSh["docker/scripts/dev_start.sh"] --> AemStart["${AEM} start"]
    DevIntoSh["docker/scripts/dev_into.sh"] --> AemEnter["${AEM} enter"]
    AemStart --> DockerRun["docker run"]
    AemStart --> DockerStartUser["scripts/docker_start_user.sh"]
    DockerStartUser --> CreateUserAccount["_create_user_account()"]
    DockerStartUser --> GrantDevicePermissions["grant_device_permissions()"]
    AemEnter --> DockerExec["docker exec"]
    DockerExec --> ContainerShell["Container Shell"]
    ContainerShell --> ApolloSh["apollo.sh build/test/start"]
```

This flow shows that both `dev_start.sh` and `dev_into.sh` are simple wrappers that delegate to the Apollo Environment Manager (`aem`) located at `aem/aem`. The `aem start` command handles container creation and user setup, while `aem enter` provides shell access to the running container.

Sources: [docker/scripts/dev_start.sh:18-26](), [docker/scripts/dev_into.sh:18-26](), [scripts/docker_start_user.sh:109-127]()

## Docker Image Architecture

Apollo's Docker images are organized in a layered hierarchy, supporting multiple hardware architectures and GPU vendors.

### Docker Image Hierarchy

```mermaid
flowchart TD
    NvidiaCuda["nvidia/cuda:11.1-devel-ubuntu18.04"] --> BaseNvidia["apolloauto/apollo:cuda11.1-cudnn8-trt7-devel-18.04-x86_64-nvidia"]
    RocmUbuntu["rocm/dev-ubuntu-18.04:5.1.1-complete"] --> BaseAmd["AMD Base Image"]
    BaseNvidia --> CyberNvidia["apolloauto/apollo:cyber-x86_64-nvidia-18.04-{timestamp}"]
    BaseAmd --> CyberAmd["apolloauto/apollo:cyber-x86_64-amd-18.04-{timestamp}"]
    CyberNvidia --> DevNvidia["apolloauto/apollo:dev-x86_64-nvidia-18.04-{timestamp}"]
    CyberAmd --> DevAmd["apolloauto/apollo:dev-x86_64-amd-18.04-{timestamp}"]
    DevNvidia --> RuntimeNvidia["apolloauto/apollo:runtime-x86_64-nvidia-18.04-{timestamp}"]
    RuntimeNvidia --> StandaloneNvidia["apolloauto/apollo:standalone-x86_64-nvidia-18.04-{timestamp}"]
```

The build system supports multiple target architectures (`SUPPORTED_ARCHS`: `x86_64`, `aarch64`) and GPU vendors (`SUPPORTED_GPUS`: `nvidia`, `amd`). Image naming follows the pattern: `{stage}-{arch}-{gpu}-{ubuntu_version}-{timestamp}`.

Sources: [docker/build/build_docker.sh:7-22](), [docker/build/build_docker.sh:184-295]()

#### Image Types

| Image Type   | Description                                      | Typical Usage                |
|--------------|--------------------------------------------------|------------------------------|
| Base         | OS + GPU drivers                                 | Not used directly            |
| Cyber        | Adds Cyber RT framework                          | For Cyber RT development     |
| Dev          | Full development environment (default for devs)  | Main development image       |
| Runtime      | Minimal runtime for deployment                   | Production deployment        |
| Standalone   | All-in-one, includes models and binaries         | Simplified deployment        |

Sources: [docker/build/build_docker.sh:83-118](), [docker/build/runtime.x86_64.dockerfile.sample:1-86](), [docker/build/standalone.x86_64.dockerfile:1-30]()

## Starting and Using the Docker Environment

The main entry points for working with Apollo's Docker environment are the scripts `dev_start.sh` and `dev_into.sh`, which both invoke the Apollo Environment Manager (`aem`).

### Prerequisites

- Docker (with experimental features enabled)
- NVIDIA or AMD GPU drivers (if using GPU features)
- Sufficient system memory (minimum 2GB recommended)

### Starting the Container

To start the Apollo development container:

```bash
./docker/scripts/dev_start.sh
```

This script invokes `aem start`, which creates and configures the container, sets up user accounts, mounts volumes, and configures device access.

To enter the running container:

```bash
./docker/scripts/dev_into.sh
```

This script invokes `aem enter`, attaching your shell to the running container with your user credentials.

Sources: [docker/scripts/dev_start.sh:1-27](), [docker/scripts/dev_into.sh:1-27]()

## Container Management and Configuration

The Apollo Docker container is designed to provide a consistent environment with correct user permissions, device access, and hardware support.

### User and Device Setup

When the container starts, it creates a user account matching the host user's UID and GID, sets up the user's environment, and configures device permissions.

#### User and Device Setup Flow

```mermaid
flowchart TD
    "dev_start.sh"["docker/scripts/dev_start.sh"] --> "docker_start_user.sh:_create_user_account"["_create_user_account()"]
    "docker_start_user.sh:_create_user_account" --> "docker_start_user.sh:setup_user_bashrc"["setup_user_bashrc()"]
    "docker_start_user.sh:_create_user_account" --> "docker_start_user.sh:grant_device_permissions"["grant_device_permissions()"]
    "docker_start_user.sh:_create_user_account" --> "docker_start_user.sh:setup_apollo_directories"["setup_apollo_directories()"]
```

Sources: [docker/scripts/docker_start_user.sh:20-125]()

### GPU Hardware Detection

Apollo's Docker environment automatically detects available GPU hardware (NVIDIA or AMD) and configures the environment accordingly.

#### GPU Detection Logic

```mermaid
flowchart TD
    "installer_base.sh:determine_gpu_use_host"["determine_gpu_use_host()"] --> "NVIDIA"["nvidia-smi"]
    "installer_base.sh:determine_gpu_use_host" --> "AMD"["rocm-smi"]
    "nvidia-smi" --> "USE_NVIDIA_GPU"
    "rocm-smi" --> "USE_AMD_GPU"
```

The detection logic is implemented in `determine_gpu_use_host()` and sets environment variables to enable the correct GPU support.

Sources: [docker/build/installers/installer_base.sh:198-224]()

## Building Custom Docker Images

Apollo provides a flexible build system for creating custom Docker images, supporting different architectures, GPU vendors, and regional optimizations.

### Docker Image Build Process

```mermaid
flowchart TD
    "build_docker.sh"["docker/build/build_docker.sh"] --> "parse_arguments()"["parse_arguments()"]
    "parse_arguments()" --> "determine_target_arch_and_stage()"["determine_target_arch_and_stage()"]
    "determine_target_arch_and_stage()" --> "determine_images_in_out()"["determine_images_in_out()"]
    "determine_images_in_out()" --> "docker_build_run()"["docker_build_run()"]
    "docker_build_run()" --> "docker build"
```

Sources: [docker/build/build_docker.sh:324-470]()

### Build Options

| Option         | Description                                              | Default    |
|----------------|---------------------------------------------------------|------------|
| `-f`           | Dockerfile path (required)                              | None       |
| `-m`           | Install mode: `build` or `download`                     | `download` |
| `-g`           | Geographic location: `cn` or `us`                       | `us`       |
| `-c`           | Clean build (use `--no-cache=true`)                     | Use cache  |
| `-d`           | Distribution: `stable` or `testing`                     | `stable`   |
| `-t`           | Previous image timestamp (format: `yyyymmdd_hhmm`)      | Auto       |
| `--dry`        | Dry run only (print configuration)                      | Execute    |

The build script automatically determines target architecture and stage from the dockerfile name pattern: `{stage}.{arch}.{gpu}.dockerfile`. For example: `dev.x86_64.nvidia.dockerfile`.

Sources: [docker/build/build_docker.sh:298-375](), [docker/build/build_docker.sh:93-119]()

## Installed Components and Dependencies

Apollo Docker images include all required libraries and tools for development and runtime.

### Core Libraries and Tools

| Component         | Purpose                                 | Installation Location         |
|-------------------|-----------------------------------------|------------------------------|
| CUDA/cuDNN        | NVIDIA GPU support                      | System/`/usr/local/cuda`     |
| ROCm              | AMD GPU support                         | System/`/opt/rocm`           |
| LibTorch          | Deep learning inference                 | `/usr/local/libtorch_*`      |
| Fast-RTPS         | Cyber RT communication                  | `/usr/local/fast-rtps`       |
| Bazel             | Build system                            | System                       |
| Qt, OpenGL        | Visualization/UI                        | `/usr/local/qt5`             |
| Other libraries   | Perception, planning, control, etc.     | `/opt/apollo/sysroot`        |

#### Component Installation Flow

```mermaid
flowchart TD
    InstallerBase["installer_base.sh"] --> ApolloEnvironSetup["apollo_environ_setup()"]
    ApolloEnvironSetup --> PkgsDir["PKGS_DIR: /opt/apollo/pkgs"]
    ApolloEnvironSetup --> SysrootDir["SYSROOT_DIR: /opt/apollo/sysroot"]
    ApolloEnvironSetup --> ApolloLdFile["APOLLO_LD_FILE: /etc/ld.so.conf.d/apollo.conf"]
    
    InstallLibtorch["install_libtorch.sh"] --> DetermineGpuUseHost["determine_gpu_use_host()"]
    DetermineGpuUseHost --> UseNvidiaGpu["USE_NVIDIA_GPU"]
    DetermineGpuUseHost --> UseAmdGpu["USE_AMD_GPU"]
    UseNvidiaGpu --> LibtorchGpu["/usr/local/libtorch_gpu"]
    InstallLibtorch --> LibtorchCpu["/usr/local/libtorch_cpu"]
    
    InstallMinimalEnv["install_minimal_environment.sh"] --> AptGetUpdateAndInstall["apt_get_update_and_install()"]
    InstallFastRtps["install_fast-rtps.sh"] --> FastRtpsDir["/usr/local/fast-rtps"]
    
    ApolloLdFile --> Ldconfig["ldconfig"]
```

The installer system uses a common base (`installer_base.sh`) that sets up Apollo-specific directories and environment variables. Individual installers like `install_libtorch.sh` and `install_fast-rtps.sh` handle specific components and automatically detect GPU capabilities.

Sources: [docker/build/installers/installer_base.sh:73-97](), [docker/build/installers/install_libtorch.sh:75-121](), [docker/build/installers/install_fast-rtps.sh:44-86]()

Sources: [docker/build/installers/install_libtorch.sh:17-121](), [docker/build/installers/installer_base.sh:74-96](), [docker/build/installers/install_minimal_environment.sh:53-139]()

### Library Management

- System libraries are installed via APT.
- Custom-built libraries are installed to `/usr/local`.
- Apollo-specific libraries are installed to `/opt/apollo/sysroot`.
- The file `/etc/ld.so.conf.d/apollo.conf` (`APOLLO_LD_FILE`) is used to ensure all required library paths are available at runtime.

Sources: [docker/build/installers/installer_base.sh:74-96]()

## Runtime and Standalone Environments

Apollo provides specialized Docker images for deployment and production use.

### Runtime Images

- Derived from development images, but with only the components required to run Apollo.
- Reduced size by removing build tools and development dependencies.
- Based on NVIDIA CUDA runtime images or equivalent for the target GPU.

Sources: [docker/build/runtime.x86_64.dockerfile.sample:1-86]()

### Standalone Images

- All-in-one images for simplified deployment.
- Contain the runtime environment, pre-built Apollo binaries, and pre-trained models.
- Useful for demonstration, testing, or deployment without external dependencies.

#### Standalone Image Construction

```mermaid
flowchart TD
    RuntimeImage["runtime-x86_64-18.04-{timestamp}"] --> StandaloneDockerfile["standalone.x86_64.dockerfile"]
    
    ApolloOutput["output/ (from apollo.sh release)"] --> CopyOutput["COPY output /apollo"]
    AudioVolume["apollo_audio_volume"] --> CopyAudio["COPY --from=apollo_audio_volume /apollo/modules/audio"]
    Yolov4Volume["apollo_yolov4_volume"] --> CopyYolov4["COPY --from=apollo_yolov4_volume .../yolov4"]
    FasterRcnnVolume["apollo_faster_rcnn_volume"] --> CopyFasterRcnn["COPY --from=apollo_faster_rcnn_volume .../traffic_light_detection"]
    SmokeVolume["apollo_smoke_volume"] --> CopySmokeVolume["COPY --from=apollo_smoke_volume .../yolo_obstacle_detector"]
    
    StandaloneDockerfile --> CopyOutput
    StandaloneDockerfile --> CopyAudio
    StandaloneDockerfile --> CopyYolov4
    StandaloneDockerfile --> CopyFasterRcnn
    StandaloneDockerfile --> CopySmokeVolume
    
    CopyOutput --> StandaloneImage["standalone-x86_64-18.04-{timestamp}"]
```

The standalone build process combines a runtime image with pre-built Apollo binaries (`output/`) and pre-trained ML models from separate data volumes. The build script `standalone.x86_64.sh` orchestrates this process.

Sources: [docker/build/standalone.x86_64.dockerfile:1-30](), [docker/build/standalone.x86_64.sh:25-56]()

Sources: [docker/build/standalone.x86_64.dockerfile:1-30](), [docker/build/standalone.x86_64.sh:1-62]()

## Geographic Optimizations

Apollo's Docker environment supports region-specific optimizations for improved download speed and reliability.

- APT sources are switched based on the `-g` (geo) flag (e.g., Tsinghua mirrors for China).
- PyPI mirrors are configured for Python package installation.
- Large binary dependencies are downloaded from region-optimized URLs.

Sources: [docker/build/installers/install_minimal_environment.sh:30-51](), [docker/build/installers/install_geo_adjustment.sh:25-55]()

## Troubleshooting

### Common Issues

| Issue                        | Resolution                                                                 |
|------------------------------|----------------------------------------------------------------------------|
| GPU not detected             | Ensure correct drivers are installed. Check `nvidia-smi` or `rocm-smi`.    |
| Docker experimental required | Add `{"experimental": true}` to `/etc/docker/daemon.json` and restart Docker. |
| Permission issues            | Ensure container user matches host UID/GID. Check shared volume permissions. |

Sources: [docker/build/build_docker.sh:44-58](), [docker/scripts/docker_start_user.sh:109-125]()

## Conclusion

The Apollo Docker environment provides a flexible, consistent platform for developing and deploying autonomous driving software. By abstracting away system dependencies and configuration details, it allows developers to focus on the core functionality of the autonomous driving stack.

---

# Page: Apollo Build System

# Apollo Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apollo.doxygen](apollo.doxygen)
- [apollo.sh](apollo.sh)
- [modules/dreamview/backend/teleop/teleop.cc](modules/dreamview/backend/teleop/teleop.cc)
- [modules/dreamview/backend/teleop/teleop_test.cc](modules/dreamview/backend/teleop/teleop_test.cc)
- [scripts/apollo.bashrc](scripts/apollo.bashrc)
- [scripts/apollo_base.sh](scripts/apollo_base.sh)
- [scripts/apollo_buildify.sh](scripts/apollo_buildify.sh)
- [scripts/apollo_ci.sh](scripts/apollo_ci.sh)
- [scripts/apollo_clean.sh](scripts/apollo_clean.sh)
- [scripts/apollo_config.sh](scripts/apollo_config.sh)
- [scripts/apollo_coverage.sh](scripts/apollo_coverage.sh)
- [scripts/apollo_docs.sh](scripts/apollo_docs.sh)
- [scripts/apollo_lint.sh](scripts/apollo_lint.sh)
- [scripts/install_dv_plugins.sh](scripts/install_dv_plugins.sh)
- [tools/bootstrap.py](tools/bootstrap.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

The Apollo Build System is the primary orchestration layer for building, testing, and maintaining the Apollo autonomous driving platform. This system provides a unified interface through the `apollo.sh` script that coordinates environment setup, dependency management, and build execution using Bazel as the underlying build tool.

This document covers the main build orchestration system including command-line interfaces, environment configuration, and Bazel integration. For Docker-based development environment setup, see [Docker Environment](#2.1). For detailed Bazel workspace configuration and GPU setup, see [Workspace and GPU Configuration](#2.3).

## Main Entry Point and Command Interface

The Apollo build system is accessed through the main `apollo.sh` script, which serves as the primary entry point for all build operations. This script provides a comprehensive command interface that abstracts the complexity of the underlying build infrastructure.

### Command Flow Architecture

```mermaid
graph TD
    apollo_sh["apollo.sh main()"] --> env_setup["apollo_env_setup()"]
    env_setup --> check_arch["check_architecture_support()"]
    env_setup --> setup_gpu["setup_gpu_support()"]
    env_setup --> determine_esdcan["determine_esdcan_use()"]
    
    apollo_sh --> cmd_dispatch["Command Dispatch"]
    cmd_dispatch --> config_cmd["config → apollo_config.sh"]
    cmd_dispatch --> build_cmd["build → apollo_action.sh --build"]
    cmd_dispatch --> test_cmd["test → apollo_action.sh --test"]
    cmd_dispatch --> coverage_cmd["coverage → apollo_coverage.sh"]
    cmd_dispatch --> lint_cmd["lint → apollo_lint.sh"]
    cmd_dispatch --> clean_cmd["clean → apollo_clean.sh"]
    cmd_dispatch --> buildify_cmd["buildify → apollo_buildify.sh"]
    
    build_cmd --> apollo_base["apollo_base.sh"]
    apollo_base --> parse_args["parse_cmdline_arguments()"]
    apollo_base --> run_bazel_func["run_bazel()"]
    run_bazel_func --> determine_targets_func["determine_targets()"]
    run_bazel_func --> bazel_cmd["bazel build/test"]
```

Sources: [apollo.sh:158-261](), [scripts/apollo_base.sh:430-721]()

### Available Build Commands

The system supports multiple build variants and operational modes:

| Command | Description | Bazel Config |
|---------|-------------|--------------|
| `build` | Standard build | Default |
| `build_opt` | Optimized build | `--config=opt` |
| `build_dbg` | Debug build | `--config=dbg` |
| `build_cpu` | CPU-only build | `--config=cpu` |
| `build_gpu` | GPU-enabled build | `--config=gpu` |
| `build_opt_gpu` | Optimized GPU build | `--config=opt --config=gpu` |
| `test` | Run unit tests | `--config=unit_test` |
| `coverage` | Generate coverage reports | Coverage analysis |
| `lint` | Code style checking | Static analysis |

Sources: [apollo.sh:15-16](), [apollo.sh:173-233]()

## Environment Setup and Configuration

### Environment Initialization Process

```mermaid
graph TD
    start["apollo.sh execution"] --> source_bashrc["source apollo.bashrc"]
    source_bashrc --> apollo_env_setup["apollo_env_setup()"]
    
    apollo_env_setup --> checks["System Validation"]
    checks --> check_arch["check_architecture_support()"]
    checks --> check_platform["check_platform_support()"]
    checks --> check_memory["check_minimal_memory_requirement()"]
    
    apollo_env_setup --> gpu_setup["setup_gpu_support()"]
    gpu_setup --> determine_gpu["determine_gpu_use_target()"]
    determine_gpu --> gpu_detection["GPU Platform Detection"]
    gpu_detection --> nvidia_check["nvidia-smi check"]
    gpu_detection --> amd_check["rocm-smi check"]
    
    apollo_env_setup --> can_setup["determine_esdcan_use()"]
    apollo_env_setup --> version_check["check_apollo_version()"]
    
    apollo_env_setup --> env_export["Export APOLLO_ENV variables"]
    env_export --> cyber_setup["source cyber/setup.bash"]
```

Sources: [apollo.sh:66-100](), [scripts/apollo.bashrc:107-168](), [scripts/apollo.bashrc:328-348]()

### Configuration Management

The build system uses a two-phase configuration approach:

1. **Interactive Configuration** via `apollo_config.sh` which calls `tools/bootstrap.py`
2. **Runtime Environment Setup** via `apollo.bashrc` and related scripts

The configuration process sets up:
- Python environment and library paths
- GPU support detection (NVIDIA CUDA or AMD ROCm)
- Bazel workspace configuration through `.apollo.bazelrc`
- Third-party dependency paths

Sources: [scripts/apollo_config.sh:25-74](), [tools/bootstrap.py:231-341]()

## Bazel Integration Layer

### Build Target Resolution

The build system dynamically determines build targets and applies platform-specific filters:

```mermaid
graph TD
    parse_args["parse_cmdline_arguments()"] --> target_determination["Target Resolution"]
    target_determination --> determine_targets["determine_targets()"]
    determine_targets --> module_targets["Module-specific targets"]
    determine_targets --> cyber_targets["//cyber/... union //modules/tools/visualizer/..."]
    determine_targets --> all_targets["//modules/... union //cyber/..."]
    
    target_determination --> determine_disabled["determine_disabled_targets()"]
    determine_disabled --> driver_disabled["_determine_drivers_disabled()"]
    determine_disabled --> perception_disabled["_determine_perception_disabled()"]
    determine_disabled --> localization_disabled["_determine_localization_disabled()"]
    determine_disabled --> planning_disabled["_determine_planning_disabled()"]
    
    target_determination --> format_targets["format_bazel_targets()"]
    format_targets --> bazel_execution["bazel build/test command"]
```

Sources: [scripts/apollo_base.sh:577-606](), [scripts/apollo_base.sh:541-575](), [scripts/apollo_base.sh:608-613]()

### Hardware-Specific Build Configuration

The system automatically detects hardware capabilities and configures builds accordingly:

- **GPU Detection**: Automatically detects NVIDIA or AMD GPUs and sets appropriate build flags
- **Architecture Support**: Validates x86_64 and aarch64 platforms with architecture-specific optimizations
- **Memory Validation**: Checks system memory requirements (minimum 2GB)
- **CAN Hardware**: Detects ESD CAN hardware availability

Sources: [apollo.sh:18-54](), [scripts/apollo.bashrc:107-168]()

## Core Build Execution

### Bazel Command Construction

The `run_bazel()` function in `apollo_base.sh` constructs and executes Bazel commands with appropriate flags:

```mermaid
graph LR
    run_bazel["run_bazel()"] --> cpu_gpu_check["determine_cpu_or_gpu()"]
    cpu_gpu_check --> cmdline_opts["CMDLINE_OPTIONS assembly"]
    cmdline_opts --> job_args["Job arguments (CPU cores, RAM)"]
    job_args --> bazel_exec["bazel build/test execution"]
    
    cmdline_opts --> gpu_flags["GPU-specific flags"]
    cmdline_opts --> profiler_flags["Profiler flags"]
    cmdline_opts --> esd_can_flags["ESD CAN flags"]
```

The system dynamically sets:
- Job parallelism based on CPU core count: `--jobs=${count}`
- Memory limits: `--local_ram_resources=HOST_RAM*0.7`
- Architecture optimizations: `--copt=-mavx2` (x86_64) or `--copt=-march=native` (aarch64)
- GPU platform flags: `--config=nvidia` or `--config=amd`

Sources: [scripts/apollo_base.sh:615-721]()

## Supporting Scripts and Tools

### Specialized Operations

The build system includes specialized scripts for various development tasks:

| Script | Purpose | Key Functions |
|--------|---------|---------------|
| `apollo_lint.sh` | Code quality checking | `run_cpp_lint()`, `run_py_lint()`, `run_sh_lint()` |
| `apollo_coverage.sh` | Test coverage analysis | Coverage report generation |
| `apollo_clean.sh` | Build artifact cleanup | `_clean_bazel_cache()`, `_clean_config()` |
| `apollo_buildify.sh` | Bazel file formatting | `buildifier` execution |
| `apollo_docs.sh` | Documentation generation | Doxygen integration |

Sources: [scripts/apollo_lint.sh:32-106](), [scripts/apollo_coverage.sh:32-40](), [scripts/apollo_clean.sh:31-149]()

### Environment Variable Management

Key environment variables managed by the build system:

- `APOLLO_ROOT_DIR`: Project root directory
- `APOLLO_IN_DOCKER`: Docker environment detection
- `USE_GPU_TARGET`: GPU build enablement
- `GPU_PLATFORM`: GPU vendor (NVIDIA/AMD)
- `APOLLO_ENV`: Combined environment configuration string

Sources: [scripts/apollo.bashrc:19-46](), [apollo.sh:75-90]()

## Build Workflow Integration

### Complete Build Pipeline

The Apollo build system integrates with the broader development workflow through several key integration points:

1. **Container Integration**: Seamless operation within Docker environments
2. **CI/CD Integration**: Automated builds via `apollo_ci.sh`
3. **Development Tools**: Linting, formatting, and documentation generation
4. **Testing Framework**: Comprehensive unit and integration testing support

The system ensures consistency across different development environments while providing flexibility for various build configurations and target platforms.

Sources: [apollo.sh:1-261](), [scripts/apollo_base.sh:1-722](), [scripts/apollo_ci.sh:32-67]()

---

# Page: Workspace and GPU Configuration

# Workspace and GPU Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [third_party/gpus/BUILD](third_party/gpus/BUILD)
- [third_party/gpus/common.bzl](third_party/gpus/common.bzl)
- [third_party/gpus/compress_find_cuda_config.py](third_party/gpus/compress_find_cuda_config.py)
- [third_party/gpus/compress_find_rocm_config.py](third_party/gpus/compress_find_rocm_config.py)
- [third_party/gpus/crosstool/BUILD.rocm.tpl](third_party/gpus/crosstool/BUILD.rocm.tpl)
- [third_party/gpus/crosstool/BUILD.tpl](third_party/gpus/crosstool/BUILD.tpl)
- [third_party/gpus/crosstool/cc_toolchain_config.bzl.tpl](third_party/gpus/crosstool/cc_toolchain_config.bzl.tpl)
- [third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_is_clang_for_hip.tpl](third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_is_clang_for_hip.tpl)
- [third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_is_not_gcc.tpl](third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_is_not_gcc.tpl)
- [third_party/gpus/crosstool/hipcc_cc_toolchain_config.bzl.tpl](third_party/gpus/crosstool/hipcc_cc_toolchain_config.bzl.tpl)
- [third_party/gpus/cuda/BUILD.tpl](third_party/gpus/cuda/BUILD.tpl)
- [third_party/gpus/cuda/build_defs.bzl.tpl](third_party/gpus/cuda/build_defs.bzl.tpl)
- [third_party/gpus/cuda/cuda_config.h.tpl](third_party/gpus/cuda/cuda_config.h.tpl)
- [third_party/gpus/cuda_configure.bzl](third_party/gpus/cuda_configure.bzl)
- [third_party/gpus/find_cuda_config.py](third_party/gpus/find_cuda_config.py)
- [third_party/gpus/find_cuda_config.py.gz.base64](third_party/gpus/find_cuda_config.py.gz.base64)
- [third_party/gpus/find_rocm_config.py](third_party/gpus/find_rocm_config.py)
- [third_party/gpus/find_rocm_config.py.gz.base64](third_party/gpus/find_rocm_config.py.gz.base64)
- [third_party/gpus/rocm/BUILD](third_party/gpus/rocm/BUILD)
- [third_party/gpus/rocm/BUILD.tpl](third_party/gpus/rocm/BUILD.tpl)
- [third_party/gpus/rocm/build_defs.bzl.tpl](third_party/gpus/rocm/build_defs.bzl.tpl)
- [third_party/gpus/rocm/rocm_config.h.tpl](third_party/gpus/rocm/rocm_config.h.tpl)
- [third_party/gpus/rocm/rocm_config.py.tpl](third_party/gpus/rocm/rocm_config.py.tpl)
- [third_party/gpus/rocm_configure.bzl](third_party/gpus/rocm_configure.bzl)
- [third_party/tensorrt/BUILD.tpl](third_party/tensorrt/BUILD.tpl)
- [third_party/tensorrt/tensorrt_configure.bzl](third_party/tensorrt/tensorrt_configure.bzl)
- [tools/platform/common.bzl](tools/platform/common.bzl)
- [tools/workspace.bzl](tools/workspace.bzl)

</details>



This document describes Apollo's Bazel workspace configuration, including third-party dependency management and GPU integration. It covers the WORKSPACE file structure, dependency loading mechanisms, and how CUDA/ROCm GPU support is integrated into the build system.

## Workspace Configuration Overview

Apollo uses Bazel for build management with a central `WORKSPACE` file that defines external dependencies and repositories. The workspace configuration includes:

- **Third-party dependencies**: Libraries like Eigen, gRPC, Protocol Buffers, and OpenCV
- **GPU toolchain configuration**: CUDA and ROCm support through repository rules
- **Platform-specific configurations**: Cross-compilation and toolchain setup

### Diagram: Apollo Workspace Structure

```mermaid
flowchart TB
    subgraph "Workspace Configuration"
        A["WORKSPACE"] --> B["apollo_repositories()"]
        B --> C["initialize_third_party()"]
        B --> D["cuda_configure()"]
        B --> E["rocm_configure()"]
        B --> F["tensorrt_configure()"]
        C --> G["Third-party Libraries"]
        D --> H["@local_config_cuda"]
        E --> I["@local_config_rocm"]
        F --> J["@local_config_tensorrt"]
        G --> K["@eigen, @glog, @gflags, @protobuf, @grpc"]
        H --> L["CUDA Build Rules"]
        I --> M["ROCm Build Rules"]
        J --> N["TensorRT Build Rules"]
    end
```
**Sources:**  
- [WORKSPACE:1-113]()  
- [tools/workspace.bzl:1-101]()  
- [third_party/gpus/cuda_configure.bzl:1-30]()  
- [third_party/gpus/rocm_configure.bzl:1-44]()

## WORKSPACE File Structure

The main `WORKSPACE` file defines Apollo's build environment and loads all external dependencies. Key components include:

- **Workspace name**: Set to `"apollo"` via `workspace(name = "apollo")`
- **Core build rules**: `rules_foreign_cc`, `rules_cc`, `bazel_skylib`, `rules_proto`, `rules_python`
- **Third-party libraries**: Loaded through `apollo_repositories()` function
- **GPU configuration**: Automatic detection and setup for CUDA/ROCm

### Diagram: WORKSPACE File Dependency Loading

```mermaid
flowchart TD
    A["WORKSPACE"] --> B["workspace(name = 'apollo')"]
    A --> C["http_archive('rules_foreign_cc')"]
    A --> D["http_archive('rules_cc')"]
    A --> E["http_archive('bazel_skylib')"]
    A --> F["apollo_repositories()"]
    F --> G["cuda_configure(name = 'local_config_cuda')"]
    F --> H["rocm_configure(name = 'local_config_rocm')"]
    F --> I["initialize_third_party()"]
    I --> J["absl(), boost(), eigen(), glog()"]
    I --> K["protobuf(), grpc(), opencv()"]
    I --> L["osqp(), libtorch_cpu(), libtorch_gpu()"]
```
**Sources:**  
- [WORKSPACE:1-28]()
- [WORKSPACE:30-112]()
- [tools/workspace.bzl:92-100]()
- [tools/workspace.bzl:50-90]()

## Third-Party Dependency Management

Apollo manages over 40 third-party dependencies through the `initialize_third_party()` function in `tools/workspace.bzl`. Dependencies are organized by category:

### Core Libraries
| Library | Purpose | Configuration Function |
|---------|---------|------------------------|
| `absl` | Abseil C++ library | `absl()` |
| `boost` | Boost C++ libraries | `boost()` |
| `eigen` | Linear algebra library | `eigen()` |
| `glog` | Google logging library | `glog()` |
| `gflags` | Command-line flags | `gflags()` |

### Communication and Serialization
| Library | Purpose | Configuration Function |
|---------|---------|------------------------|
| `protobuf` | Protocol Buffers | `protobuf()` |
| `fastdds` | Fast DDS communication | `fastdds()` |

### Machine Learning
| Library | Purpose | Configuration Function |
|---------|---------|------------------------|
| `libtorch_cpu` | PyTorch CPU | `libtorch_cpu()` |
| `libtorch_gpu` | PyTorch GPU | `libtorch_gpu()` |
| `paddleinference` | PaddlePaddle inference | `paddleinference()` |

### Math and Optimization
| Library | Purpose | Configuration Function |
|---------|---------|------------------------|
| `osqp` | Quadratic programming solver | `osqp()` |
| `ipopt` | Nonlinear optimization | `ipopt()` |

**Sources:**  
- [tools/workspace.bzl:1-40]()
- [tools/workspace.bzl:50-90]()

## GPU Configuration Integration

GPU support is integrated into the workspace through repository rules that detect hardware and configure build toolchains. The configuration process uses environment variables and system detection.

### CUDA Configuration Process

The `cuda_configure` repository rule performs the following steps:

1. **Environment detection**: Checks `TF_NEED_CUDA` environment variable
2. **Toolkit discovery**: Locates CUDA installation via `find_cuda_config.py`
3. **Library verification**: Validates CUDA libraries and versions
4. **Toolchain setup**: Configures cross-compilation toolchain
5. **Template generation**: Creates build definition files

### Diagram: CUDA Configuration Flow

```mermaid
flowchart TD
    A["cuda_configure()"] --> B["enable_cuda()"]
    B --> C["find_cuda_config()"]
    C --> D["_exec_find_cuda_config()"]
    D --> E["find_cuda_config.py.gz.base64"]
    E --> F["CUDA Discovery"]
    F --> G["_get_cuda_config()"]
    G --> H["_create_local_cuda_repository()"]
    H --> I["cuda/build_defs.bzl.tpl"]
    H --> J["cuda/BUILD.tpl"]
    H --> K["crosstool/BUILD.tpl"]
```
**Sources:**  
- [third_party/gpus/cuda_configure.bzl:231-233]()
- [third_party/gpus/cuda_configure.bzl:517-524]()
- [third_party/gpus/cuda_configure.bzl:763-815]()

### ROCm Configuration Process

The `rocm_configure` repository rule follows a similar pattern:

1. **Environment detection**: Checks `TF_NEED_ROCM` and `ROCM_PATH`
2. **ROCm discovery**: Uses `find_rocm_config.py` for detection
3. **AMDGPU targets**: Auto-detects or uses specified GPU architectures
4. **Toolchain creation**: Sets up HIP compiler toolchain
5. **Template instantiation**: Generates ROCm build files

### Environment Variables for GPU Configuration

#### CUDA (NVIDIA) Variables
| Variable | Description | Default | Source |
|----------|-------------|---------|---------|
| `TF_NEED_CUDA` | Enable CUDA support | `0` | [cuda_configure.bzl:5]() |
| `CUDA_TOOLKIT_PATH` | CUDA installation path | `/usr/local/cuda` | [cuda_configure.bzl:13-14]() |
| `TF_CUDA_VERSION` | CUDA version | Auto-detected | [cuda_configure.bzl:15-16]() |
| `TF_CUDA_COMPUTE_CAPABILITIES` | GPU architectures | `compute_52,compute_60` | [cuda_configure.bzl:20-21]() |

#### ROCm (AMD) Variables  
| Variable | Description | Default | Source |
|----------|-------------|---------|---------|
| `TF_NEED_ROCM` | Enable ROCm support | `0` | [rocm_configure.bzl:5-6]() |
| `ROCM_PATH` | ROCm installation path | `/opt/rocm` | [rocm_configure.bzl:7-8]() |
| `TF_ROCM_AMDGPU_TARGETS` | GPU targets | Auto-detected | [rocm_configure.bzl:8-9]() |

**Sources:**  
- [third_party/gpus/cuda_configure.bzl:1-58]()
- [third_party/gpus/rocm_configure.bzl:1-36]()

## Workspace Setup Process

The workspace configuration follows a specific initialization sequence that ensures proper dependency resolution and GPU detection.

### Diagram: Workspace Initialization Sequence

```mermaid
sequenceDiagram
    participant W as "WORKSPACE"
    participant WS as "tools/workspace.bzl"
    participant TP as "Third-party configs"
    participant GPU as "GPU configure rules"
    
    W->>WS: "apollo_repositories()"
    WS->>GPU: "cuda_configure(name='local_config_cuda')"
    WS->>GPU: "rocm_configure(name='local_config_rocm')"
    WS->>GPU: "tensorrt_configure(name='local_config_tensorrt')"
    WS->>TP: "initialize_third_party()"
    TP->>TP: "Load 40+ dependencies"
    GPU->>GPU: "Environment detection"
    GPU->>GPU: "Hardware discovery"
    GPU->>W: "Repository rules created"
    TP->>W: "Dependencies loaded"
```
**Sources:**  
- [WORKSPACE:28]()
- [tools/workspace.bzl:93-100]()
- [tools/workspace.bzl:50-90]()

### Configuration Files and Templates

Apollo uses template files (`.tpl`) that are processed during workspace setup to generate build configuration:

| Template File | Generated File | Purpose |
|---------------|----------------|---------|
| `cuda/build_defs.bzl.tpl` | `cuda/build_defs.bzl` | CUDA build macros |
| `cuda/BUILD.tpl` | `cuda/BUILD` | CUDA library targets |
| `rocm/build_defs.bzl.tpl` | `rocm/build_defs.bzl` | ROCm build macros |
| `rocm/BUILD.tpl` | `rocm/BUILD` | ROCm library targets |
| `crosstool/BUILD.tpl` | `crosstool/BUILD` | GPU toolchain definition |

**Sources:**  
- [third_party/gpus/cuda/build_defs.bzl.tpl:1-114]()
- [third_party/gpus/cuda/BUILD.tpl:1-236]()
- [third_party/gpus/rocm/build_defs.bzl.tpl:1-34]()
- [third_party/gpus/rocm/BUILD.tpl:1-223]()

## Build Macros and Integration

The workspace configuration provides build macros that modules use for conditional compilation and GPU acceleration. These macros are generated from template files during workspace setup.

### GPU Detection Macros

Apollo provides several macros for conditional GPU compilation:

| Macro | Purpose | Source |
|-------|---------|---------|
| `if_gpu()` | Any GPU support available | [common.bzl:6-15]() |
| `if_cuda()` | NVIDIA CUDA available | [common.bzl:17-22]() |
| `if_rocm()` | AMD ROCm available | [common.bzl:24-28]() |
| `cuda_is_configured()` | CUDA configuration status | [cuda/build_defs.bzl.tpl:60-62]() |

### GPU Library Rules

| Rule | Purpose | Parameters |
|------|---------|------------|
| `gpu_library()` | Cross-platform GPU library | `copts`, `linkstatic` |
| `cuda_library()` | CUDA-specific library | `copts`, `linkstatic` |
| `cuda_header_library()` | CUDA headers with includes | `hdrs`, `include_prefix` |

### Diagram: Build Macro Usage Pattern

```mermaid
flowchart LR
    A["Module BUILD file"] --> B["load('//third_party/gpus:common.bzl', 'if_cuda', 'gpu_library')"]
    B --> C["gpu_library(name='module', srcs=['base.cc'] + if_cuda(['cuda.cu']))"]
    C --> D["@local_config_cuda//cuda"]
    C --> E["@local_config_rocm//rocm"]
    D --> F["CUDA runtime libs"]
    E --> G["ROCm runtime libs"]
```
**Sources:**  
- [third_party/gpus/common.bzl:66-73]()
- [third_party/gpus/cuda/build_defs.bzl.tpl:107-112]()
- [third_party/gpus/cuda/build_defs.bzl.tpl:78-105]()

## Third-Party Repository Configuration

Each third-party dependency has its own configuration function that handles version detection, library discovery, and build rule generation. The configuration follows a standard pattern:

### Diagram: Third-Party Configuration Pattern

```mermaid
flowchart TD
    A["third_party/library/workspace.bzl"] --> B["repo() function"]
    B --> C["Environment detection"]
    C --> D["Version checking"]
    D --> E["Library discovery"]
    E --> F["Build file generation"]
    F --> G["External repository"]
    G --> H["@library"]
```
**Sources:**  
- [tools/workspace.bzl:1-40]()
- [third_party/gpus/cuda_configure.bzl:526-597]()
- [third_party/gpus/rocm_configure.bzl:337-368]()

## Workspace Configuration Examples

### Enabling GPU Support

To enable GPU support in the workspace, set environment variables before building:

```bash
# For NVIDIA CUDA
export TF_NEED_CUDA=1
export CUDA_TOOLKIT_PATH=/usr/local/cuda

# For AMD ROCm  
export TF_NEED_ROCM=1
export ROCM_PATH=/opt/rocm

# Build with GPU configuration
./apollo.sh build
```

### Using GPU Libraries in BUILD Files

Apollo modules can use GPU acceleration through workspace-provided macros:

```python
load("//third_party/gpus:common.bzl", "if_cuda", "gpu_library")

gpu_library(
    name = "perception_inference",
    srcs = ["inference.cc"] + if_cuda(["inference_cuda.cu"]),
    hdrs = ["inference.h"],
    copts = if_cuda(["-DWITH_CUDA"]),
    deps = [
        "//modules/perception/base",
        "@eigen",
    ] + if_cuda(["@local_config_cuda//cuda"]),
)
```

### Conditional Dependency Loading

Workspace configuration supports conditional loading based on availability:

```python
cc_library(
    name = "math_utils",
    deps = [
        "@osqp",  # Always available
        "@eigen", # Always available  
    ] + if_cuda([
        "@local_config_cuda//cuda:cublas",
        "@local_config_cuda//cuda:cusolver",
    ]) + if_rocm([
        "@local_config_rocm//rocm:rocblas",
        "@local_config_rocm//rocm:hipblas",
    ]),
)
```

**Sources:**  
- [third_party/gpus/common.bzl:6-73]()
- [third_party/gpus/cuda/BUILD.tpl:118-206]()
- [third_party/gpus/rocm/BUILD.tpl:174-184]()

## Troubleshooting GPU Configuration

### Common Issues and Solutions

| Issue | Example Error | Solution |
|-------|---------------|----------|
| CUDA/ROCm not found | `Could not find CUDA toolkit at /usr/local/cuda` | Install toolkit or set correct path in environment variable |
| Incompatible GPU architecture | `Unsupported GPU architecture: sm_30` | Set `TF_CUDA_COMPUTE_CAPABILITIES` to match your GPU |
| Missing libraries | `Cannot find libcudnn.so` | Install missing libraries or update library paths |

**Sources:**  
- [third_party/gpus/cuda_configure.bzl:192-196]()  
- [third_party/gpus/rocm_configure.bzl:145-149]()

## Conclusion

Apollo's GPU support provides significant acceleration for computationally intensive tasks like perception and prediction. By properly configuring the GPU environment, you can enable these optimizations based on your specific hardware.

For additional information on:
- Building Apollo, see [Build System](#2.2)
- Docker environment with GPU support, see [Docker Environment](#2.1)

---

# Page: Core Runtime Framework (Cyber RT)

# Core Runtime Framework (Cyber RT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cyber/scheduler/policy/scheduler_choreography.cc](cyber/scheduler/policy/scheduler_choreography.cc)
- [cyber/scheduler/policy/scheduler_choreography.h](cyber/scheduler/policy/scheduler_choreography.h)
- [cyber/scheduler/policy/scheduler_classic.cc](cyber/scheduler/policy/scheduler_classic.cc)
- [cyber/scheduler/policy/scheduler_classic.h](cyber/scheduler/policy/scheduler_classic.h)
- [cyber/scheduler/processor.cc](cyber/scheduler/processor.cc)
- [cyber/scheduler/processor.h](cyber/scheduler/processor.h)
- [cyber/scheduler/processor_context.cc](cyber/scheduler/processor_context.cc)
- [cyber/scheduler/processor_context.h](cyber/scheduler/processor_context.h)
- [cyber/scheduler/scheduler.cc](cyber/scheduler/scheduler.cc)
- [cyber/scheduler/scheduler.h](cyber/scheduler/scheduler.h)
- [cyber/scheduler/scheduler_test.cc](cyber/scheduler/scheduler_test.cc)

</details>



Apollo's Cyber RT is a real-time framework that provides task scheduling, inter-process communication, and resource management capabilities for autonomous driving components. It serves as the foundation for all Apollo modules, managing the execution of tasks (called CRoutines) across multiple processors with configurable scheduling policies.

This document covers the core scheduling and task execution infrastructure. For specific scheduling policies, see [Task Scheduler](#3.1). For broader system integration details, see [Overview](#1).

## Architecture Overview

Cyber RT implements a multi-layered architecture with pluggable scheduling policies, processor pools, and task management capabilities.

```mermaid
graph TB
    subgraph "Application Layer"
        APP1["Module A"]
        APP2["Module B"] 
        APP3["Module C"]
    end
    
    subgraph "Cyber RT Framework"
        SCHED["Scheduler"]
        FACTORY["SchedulerFactory"]
        
        subgraph "Scheduling Policies"
            CHOREO["SchedulerChoreography"]
            CLASSIC["SchedulerClassic"]
        end
        
        subgraph "Execution Layer"
            PROC1["Processor 1"]
            PROC2["Processor 2"]
            PROC3["Processor N"]
        end
        
        subgraph "Context Layer"
            CTX1["ChoreographyContext"]
            CTX2["ClassicContext"]
        end
        
        subgraph "Task Layer"
            CR1["CRoutine 1"]
            CR2["CRoutine 2"]
            CR3["CRoutine N"]
        end
    end
    
    APP1 --> SCHED
    APP2 --> SCHED
    APP3 --> SCHED
    
    FACTORY --> CHOREO
    FACTORY --> CLASSIC
    
    SCHED --> CHOREO
    SCHED --> CLASSIC
    
    CHOREO --> PROC1
    CLASSIC --> PROC2
    CLASSIC --> PROC3
    
    PROC1 --> CTX1
    PROC2 --> CTX2
    PROC3 --> CTX2
    
    CTX1 --> CR1
    CTX2 --> CR2
    CTX2 --> CR3
```

Sources: [cyber/scheduler/scheduler.h:58-104](), [cyber/scheduler/policy/scheduler_choreography.h:36-62](), [cyber/scheduler/policy/scheduler_classic.h:37-53]()

## Core Components

### Scheduler Base Class

The `Scheduler` class provides the foundational interface for task management and execution control. It maintains collections of processors and processor contexts while abstracting scheduling policy details.

| Component | Type | Purpose |
|-----------|------|---------|
| `id_cr_` | `std::unordered_map<uint64_t, std::shared_ptr<CRoutine>>` | Maps task IDs to CRoutine instances |
| `processors_` | `std::vector<std::shared_ptr<Processor>>` | Collection of execution processors |
| `pctxs_` | `std::vector<std::shared_ptr<ProcessorContext>>` | Processor execution contexts |
| `inner_thr_confs_` | `std::unordered_map<std::string, InnerThread>` | Thread configuration mappings |

Key operations include:

- **Task Creation**: `CreateTask()` converts functions into `CRoutine` objects and dispatches them
- **Task Notification**: `NotifyTask()` signals processors when tasks become ready
- **Resource Control**: `ProcessLevelResourceControl()` manages CPU affinity and scheduling policies

Sources: [cyber/scheduler/scheduler.h:58-104](), [cyber/scheduler/scheduler.cc:37-70]()

### Processor Execution Model

The `Processor` class implements the core execution loop that continuously pulls and executes tasks from its associated context.

```mermaid
graph TB
    START["Processor::Run()"]
    CHECK_RUNNING{"running_.load()"}
    CHECK_CONTEXT{"context_ != nullptr"}
    GET_ROUTINE["context_->NextRoutine()"]
    CHECK_ROUTINE{"croutine available?"}
    EXEC_START["Record execute_start_time"]
    RESUME["croutine->Resume()"]
    RELEASE["croutine->Release()"]
    CLEAR_TIME["Clear execute_start_time"]
    WAIT["context_->Wait()"]
    WAIT_CTX["Wait for context binding"]
    
    START --> CHECK_RUNNING
    CHECK_RUNNING -->|true| CHECK_CONTEXT
    CHECK_RUNNING -->|false| END["Exit"]
    CHECK_CONTEXT -->|true| GET_ROUTINE
    CHECK_CONTEXT -->|false| WAIT_CTX
    GET_ROUTINE --> CHECK_ROUTINE
    CHECK_ROUTINE -->|true| EXEC_START
    CHECK_ROUTINE -->|false| CLEAR_TIME
    EXEC_START --> RESUME
    RESUME --> RELEASE
    RELEASE --> CHECK_RUNNING
    CLEAR_TIME --> WAIT
    WAIT --> CHECK_RUNNING
    WAIT_CTX --> CHECK_RUNNING
```

Each processor maintains execution snapshots through the `Snapshot` structure for monitoring and debugging:

```cpp
struct Snapshot {
  std::atomic<uint64_t> execute_start_time = {0};
  std::atomic<pid_t> processor_id = {0};
  std::string routine_name;
};
```

Sources: [cyber/scheduler/processor.cc:40-62](), [cyber/scheduler/processor.h:39-43]()

### ProcessorContext Interface

`ProcessorContext` defines the abstract interface for task scheduling contexts. Different scheduling policies implement this interface to provide their specific task selection and waiting behaviors.

```mermaid
classDiagram
    class ProcessorContext {
        <<abstract>>
        +NextRoutine() std::shared_ptr~CRoutine~
        +Wait() void
        +Shutdown() void
        #stop_ atomic~bool~
    }
    
    class ChoreographyContext {
        +NextRoutine() std::shared_ptr~CRoutine~
        +Wait() void
        +Enqueue(cr) void
        +RemoveCRoutine(crid) bool
        +Notify() void
    }
    
    class ClassicContext {
        +NextRoutine() std::shared_ptr~CRoutine~
        +Wait() void
        +static cr_group_ map~string,vector~
        +static rq_locks_ map~string,vector~
        +static Notify(group_name) void
        +static RemoveCRoutine(cr) bool
    }
    
    ProcessorContext <|-- ChoreographyContext
    ProcessorContext <|-- ClassicContext
```

Sources: [cyber/scheduler/processor_context.h:33-41](), [cyber/scheduler/policy/scheduler_choreography.cc:99-100](), [cyber/scheduler/policy/scheduler_classic.cc:99]()

## Scheduling Policies

### Choreography Scheduler

`SchedulerChoreography` implements a hybrid scheduling approach that combines dedicated choreography processors with a shared task pool. This policy is designed for deterministic real-time execution.

**Configuration Structure**:
- **Choreography Processors**: Dedicated processors for specific high-priority tasks
- **Pool Processors**: Shared processors using classic priority scheduling
- **Task Assignment**: Tasks can be pinned to specific choreography processors

**Processor Creation**:
```cpp
// Choreography processors with ChoreographyContext
for (uint32_t i = 0; i < proc_num_; i++) {
  auto proc = std::make_shared<Processor>();
  auto ctx = std::make_shared<ChoreographyContext>();
  proc->BindContext(ctx);
}

// Pool processors with ClassicContext  
for (uint32_t i = 0; i < task_pool_size_; i++) {
  auto proc = std::make_shared<Processor>();
  auto ctx = std::make_shared<ClassicContext>();
  proc->BindContext(ctx);
}
```

**Task Dispatch Logic**:
- Tasks with `processor_id < proc_num_` go to choreography processors
- Other tasks go to the priority-based pool with classic scheduling

Sources: [cyber/scheduler/policy/scheduler_choreography.cc:96-121](), [cyber/scheduler/policy/scheduler_choreography.cc:123-180]()

### Classic Scheduler

`SchedulerClassic` implements a traditional priority-based scheduling system organized by task groups. Each group can have multiple processors and priority levels.

**Task Organization**:
- Tasks are organized into named groups (e.g., "perception", "planning")
- Each group has configurable processor count and policies
- Priority-based task selection within groups

**Configuration Example**:
```cpp
// Group configuration from classic_conf
for (auto& group : classic_conf_.groups()) {
  auto& group_name = group.name();
  auto proc_num = group.processor_num();
  // Create processors for this group
}
```

Sources: [cyber/scheduler/policy/scheduler_classic.cc:84-110](), [cyber/scheduler/policy/scheduler_classic.cc:112-161]()

## Task Lifecycle Management

### Task Creation and Dispatch

Task creation follows a consistent pattern across both scheduling policies:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Sched as "Scheduler"
    participant CR as "CRoutine"
    participant Proc as "Processor"
    participant Ctx as "ProcessorContext"
    
    App->>Sched: CreateTask(func, name)
    Sched->>CR: Create CRoutine
    Sched->>Sched: DispatchTask(cr)
    Sched->>Ctx: Enqueue/Add to runqueue
    Sched->>Proc: Notify processor
    Proc->>Ctx: NextRoutine()
    Ctx-->>Proc: Return CRoutine
    Proc->>CR: Resume()
    CR->>CR: Execute function
    CR-->>Proc: Yield/Complete
    Proc->>CR: Release()
```

### Task Removal and Cleanup

Task removal involves coordinating between the scheduler's global task registry and the specific scheduling context:

1. **Lookup**: Find task by ID in `id_cr_` mapping
2. **Stop**: Mark `CRoutine` as stopped 
3. **Remove from Registry**: Remove from global `id_cr_` map
4. **Context Cleanup**: Remove from specific scheduling context (choreography queue or classic runqueue)

Sources: [cyber/scheduler/scheduler.cc:37-70](), [cyber/scheduler/policy/scheduler_choreography.cc:191-228](), [cyber/scheduler/policy/scheduler_classic.cc:193-220]()

## Configuration and Resource Management

### CPU Affinity and Scheduling Policies

Cyber RT provides extensive control over processor affinity and kernel scheduling policies:

```cpp
// Process-level CPU affinity
void ProcessLevelResourceControl() {
  std::vector<int> cpus;
  ParseCpuset(process_level_cpuset_, &cpus);
  cpu_set_t set;
  CPU_ZERO(&set);
  for (const auto cpu : cpus) {
    CPU_SET(cpu, &set);
  }
  pthread_setaffinity_np(pthread_self(), sizeof(set), &set);
}
```

**Thread Configuration Options**:
- **CPU Sets**: Pin threads to specific CPU cores
- **Scheduling Policies**: SCHED_FIFO, SCHED_RR, SCHED_OTHER
- **Priorities**: Kernel-level thread priorities
- **Affinity Types**: Range-based or specific core assignment

### Configuration File Structure

Scheduler behavior is controlled through protocol buffer configuration files:

- **Choreography Configuration**: `choreography_conf` with processor assignments and task mappings
- **Classic Configuration**: `classic_conf` with group definitions and processor pools
- **Thread Configuration**: `threads` array with per-thread CPU and priority settings

Sources: [cyber/scheduler/scheduler.cc:79-100](), [cyber/scheduler/policy/scheduler_choreography.cc:43-94](), [cyber/scheduler/policy/scheduler_classic.cc:41-82]()

## Monitoring and Diagnostics

### Execution Snapshots

The framework provides real-time execution monitoring through processor snapshots:

```cpp
void CheckSchedStatus() {
  auto now = Time::Now().ToNanosecond();
  for (auto processor : processors_) {
    auto snap = processor->ProcSnapshot();
    if (snap->execute_start_time.load()) {
      auto execute_time = (now - snap->execute_start_time.load()) / 1000000;
      // Log processor_id:routine_name:execute_time
    }
  }
}
```

**Snapshot Data**:
- `execute_start_time`: Timestamp when current task started
- `processor_id`: Processor thread ID  
- `routine_name`: Name of currently executing task

This enables detection of long-running tasks and performance analysis.

Sources: [cyber/scheduler/scheduler.cc:102-123](), [cyber/scheduler/processor.h:39-43]()

---

# Page: Task Scheduler

# Task Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cyber/scheduler/policy/scheduler_choreography.cc](cyber/scheduler/policy/scheduler_choreography.cc)
- [cyber/scheduler/policy/scheduler_choreography.h](cyber/scheduler/policy/scheduler_choreography.h)
- [cyber/scheduler/policy/scheduler_classic.cc](cyber/scheduler/policy/scheduler_classic.cc)
- [cyber/scheduler/policy/scheduler_classic.h](cyber/scheduler/policy/scheduler_classic.h)
- [cyber/scheduler/processor.cc](cyber/scheduler/processor.cc)
- [cyber/scheduler/processor.h](cyber/scheduler/processor.h)
- [cyber/scheduler/processor_context.cc](cyber/scheduler/processor_context.cc)
- [cyber/scheduler/processor_context.h](cyber/scheduler/processor_context.h)
- [cyber/scheduler/scheduler.cc](cyber/scheduler/scheduler.cc)
- [cyber/scheduler/scheduler.h](cyber/scheduler/scheduler.h)
- [cyber/scheduler/scheduler_test.cc](cyber/scheduler/scheduler_test.cc)

</details>



## Purpose and Scope

The Task Scheduler is the core component of Apollo's Cyber RT framework responsible for managing the execution of tasks (coroutines) across multiple threads and processors. It provides two main scheduling policies: classic priority-based scheduling and choreography-based scheduling with deterministic processor assignment. The scheduler handles task creation, lifecycle management, processor allocation, CPU affinity configuration, and real-time scheduling policies.

For information about the broader Cyber RT framework, see [Core Runtime Framework (Cyber RT)](#3). For details about inter-process communication within Cyber RT, refer to other Cyber RT subsystems.

## Architecture Overview

The Task Scheduler follows a layered architecture with pluggable scheduling policies, dedicated processors for task execution, and configurable resource management.

### Core Components

```mermaid
graph TB
    subgraph "Scheduler Layer"
        SCHED_BASE["Scheduler<br/>(Base Class)"]
        SCHED_CLASSIC["SchedulerClassic"]
        SCHED_CHOREO["SchedulerChoreography"]
    end
    
    subgraph "Processor Layer"
        PROC1["Processor<br/>(Thread 1)"]
        PROC2["Processor<br/>(Thread 2)"]
        PROCN["Processor<br/>(Thread N)"]
    end
    
    subgraph "Context Layer"
        CTX_CLASSIC["ClassicContext<br/>(Priority Queues)"]
        CTX_CHOREO["ChoreographyContext<br/>(Dedicated Queues)"]
    end
    
    subgraph "Task Layer"
        CR1["CRoutine<br/>(Task 1)"]
        CR2["CRoutine<br/>(Task 2)"]
        CRN["CRoutine<br/>(Task N)"]
    end
    
    SCHED_BASE --> SCHED_CLASSIC
    SCHED_BASE --> SCHED_CHOREO
    
    SCHED_CLASSIC --> PROC1
    SCHED_CLASSIC --> PROC2
    SCHED_CHOREO --> PROC1
    SCHED_CHOREO --> PROCN
    
    PROC1 --> CTX_CLASSIC
    PROC2 --> CTX_CLASSIC
    PROCN --> CTX_CHOREO
    
    CTX_CLASSIC --> CR1
    CTX_CLASSIC --> CR2
    CTX_CHOREO --> CRN
```

Sources: [cyber/scheduler/scheduler.h:58-104](), [cyber/scheduler/policy/scheduler_classic.h:37-53](), [cyber/scheduler/policy/scheduler_choreography.h:36-62](), [cyber/scheduler/processor.h:45-70]()

### Scheduler Singleton and Factory Pattern

The scheduler system uses a singleton pattern with a factory method to instantiate the appropriate scheduling policy based on configuration.

```mermaid
graph LR
    subgraph "Application Layer"
        APP["Application Code"]
        TASK_FACTORY["RoutineFactory"]
    end
    
    subgraph "Scheduler Interface"
        INSTANCE["Scheduler::Instance()"]
        CREATE_TASK["CreateTask()"]
        NOTIFY_TASK["NotifyTask()"]
        REMOVE_TASK["RemoveTask()"]
    end
    
    subgraph "Implementation Selection"
        FACTORY["SchedulerFactory"]
        CONFIG["CyberConfig"]
    end
    
    APP --> TASK_FACTORY
    TASK_FACTORY --> CREATE_TASK
    APP --> NOTIFY_TASK
    APP --> REMOVE_TASK
    
    CREATE_TASK --> INSTANCE
    INSTANCE --> FACTORY
    FACTORY --> CONFIG
```

Sources: [cyber/scheduler/scheduler.cc:37-70](), [cyber/scheduler/scheduler.h:61-68]()

## Scheduling Policies

The Task Scheduler implements two distinct scheduling policies, each optimized for different use cases and performance requirements.

### Classic Scheduling Policy

The `SchedulerClassic` implements a traditional priority-based scheduling system with task groups and shared processor pools.

#### Classic Scheduler Architecture

```mermaid
graph TB
    subgraph "Classic Scheduler Configuration"
        CLASSIC_CONF["ClassicConf"]
        GROUPS["Groups[]"]
        TASKS["ClassicTask[]"]
    end
    
    subgraph "Task Groups"
        DEFAULT_GROUP["DEFAULT_GROUP_NAME"]
        CUSTOM_GROUP["Custom Groups"]
    end
    
    subgraph "Priority Queues"
        PRIO_0["Priority 0<br/>(Highest)"]
        PRIO_1["Priority 1"]
        PRIO_MAX["Priority MAX-1<br/>(Lowest)"]
    end
    
    subgraph "Shared Processor Pool"
        CLASSIC_PROC1["ClassicContext<br/>Processor 1"]
        CLASSIC_PROC2["ClassicContext<br/>Processor 2"]
        CLASSIC_PROCN["ClassicContext<br/>Processor N"]
    end
    
    CLASSIC_CONF --> GROUPS
    GROUPS --> TASKS
    TASKS --> DEFAULT_GROUP
    TASKS --> CUSTOM_GROUP
    
    DEFAULT_GROUP --> PRIO_0
    DEFAULT_GROUP --> PRIO_1
    DEFAULT_GROUP --> PRIO_MAX
    
    PRIO_0 --> CLASSIC_PROC1
    PRIO_1 --> CLASSIC_PROC2
    PRIO_MAX --> CLASSIC_PROCN
```

Sources: [cyber/scheduler/policy/scheduler_classic.cc:41-82](), [cyber/scheduler/policy/scheduler_classic.cc:84-110](), [cyber/scheduler/policy/scheduler_classic.cc:112-161]()

### Choreography Scheduling Policy

The `SchedulerChoreography` provides deterministic task-to-processor assignment for real-time performance with dedicated choreography processors and a shared task pool.

#### Choreography Scheduler Architecture

```mermaid
graph TB
    subgraph "Choreography Configuration"
        CHOREO_CONF["ChoreographyConf"]
        CHOREO_TASKS["ChoreographyTask[]"]
        PROCESSOR_CONFIG["Processor Configuration"]
    end
    
    subgraph "Dedicated Choreography Processors"
        CHOREO_PROC0["ChoreographyContext<br/>Processor 0"]
        CHOREO_PROC1["ChoreographyContext<br/>Processor 1"]
        CHOREO_PROCN["ChoreographyContext<br/>Processor N"]
    end
    
    subgraph "Shared Task Pool"
        POOL_PROC1["ClassicContext<br/>Pool Processor 1"]
        POOL_PROC2["ClassicContext<br/>Pool Processor 2"]
        POOL_PROCM["ClassicContext<br/>Pool Processor M"]
    end
    
    subgraph "Task Assignment Logic"
        DISPATCH["DispatchTask()"]
        PROCESSOR_ID_CHECK["processor_id < proc_num_"]
        CHOREO_QUEUE["Choreography Queue"]
        POOL_QUEUE["Pool Priority Queue"]
    end
    
    CHOREO_CONF --> CHOREO_TASKS
    CHOREO_CONF --> PROCESSOR_CONFIG
    
    CHOREO_TASKS --> DISPATCH
    DISPATCH --> PROCESSOR_ID_CHECK
    PROCESSOR_ID_CHECK -->|"Yes"| CHOREO_QUEUE
    PROCESSOR_ID_CHECK -->|"No"| POOL_QUEUE
    
    CHOREO_QUEUE --> CHOREO_PROC0
    CHOREO_QUEUE --> CHOREO_PROC1
    CHOREO_QUEUE --> CHOREO_PROCN
    
    POOL_QUEUE --> POOL_PROC1
    POOL_QUEUE --> POOL_PROC2
    POOL_QUEUE --> POOL_PROCM
```

Sources: [cyber/scheduler/policy/scheduler_choreography.cc:43-94](), [cyber/scheduler/policy/scheduler_choreography.cc:96-121](), [cyber/scheduler/policy/scheduler_choreography.cc:123-180]()

## Task Lifecycle Management

The scheduler manages the complete lifecycle of tasks from creation through execution to removal, with thread-safe operations and state management.

### Task Creation and Dispatch Flow

```mermaid
graph TB
    subgraph "Task Creation"
        CREATE_TASK["CreateTask(func, name, visitor)"]
        GENERATE_ID["GlobalData::RegisterTaskName()"]
        CREATE_CROUTINE["CRoutine::create()"]
        SET_ATTRIBUTES["Set ID, Name, Priority"]
    end
    
    subgraph "Task Configuration"
        TASK_LOOKUP["cr_confs_[task.name()]"]
        SET_PRIORITY["cr->set_priority()"]
        SET_PROCESSOR["cr->set_processor_id()"]
        SET_GROUP["cr->set_group_name()"]
    end
    
    subgraph "Dispatch Logic"
        DISPATCH_TASK["DispatchTask()"]
        MUTEX_LOCK["MutexWrapper Lock"]
        ID_CR_MAP["id_cr_[crid] = cr"]
        ENQUEUE_TASK["Enqueue to Processor"]
    end
    
    subgraph "Notification Setup"
        DATA_VISITOR["DataVisitorBase"]
        REGISTER_CALLBACK["RegisterNotifyCallback()"]
        NOTIFY_PROCESSOR["NotifyProcessor()"]
    end
    
    CREATE_TASK --> GENERATE_ID
    GENERATE_ID --> CREATE_CROUTINE
    CREATE_CROUTINE --> SET_ATTRIBUTES
    SET_ATTRIBUTES --> TASK_LOOKUP
    
    TASK_LOOKUP --> SET_PRIORITY
    TASK_LOOKUP --> SET_PROCESSOR
    TASK_LOOKUP --> SET_GROUP
    
    SET_GROUP --> DISPATCH_TASK
    DISPATCH_TASK --> MUTEX_LOCK
    MUTEX_LOCK --> ID_CR_MAP
    ID_CR_MAP --> ENQUEUE_TASK
    
    CREATE_TASK --> DATA_VISITOR
    DATA_VISITOR --> REGISTER_CALLBACK
    REGISTER_CALLBACK --> NOTIFY_PROCESSOR
```

Sources: [cyber/scheduler/scheduler.cc:37-70](), [cyber/scheduler/policy/scheduler_choreography.cc:123-180](), [cyber/scheduler/policy/scheduler_classic.cc:112-161]()

### Task State Management

```mermaid
stateDiagram-v2
    [*] --> READY: CreateTask()
    READY --> RUNNING: Processor::NextRoutine()
    RUNNING --> DATA_WAIT: Waiting for data
    RUNNING --> IO_WAIT: Waiting for I/O
    RUNNING --> READY: Resume()
    DATA_WAIT --> READY: NotifyProcessor()
    IO_WAIT --> READY: NotifyProcessor()
    READY --> [*]: RemoveTask()
    RUNNING --> [*]: Stop()
    DATA_WAIT --> [*]: Stop()
    IO_WAIT --> [*]: Stop()
```

Sources: [cyber/scheduler/scheduler.cc:72-77](), [cyber/scheduler/policy/scheduler_choreography.cc:230-261](), [cyber/croutine/croutine.h]()

## Processor Management

Processors are the execution units that run tasks on dedicated threads with configurable CPU affinity and scheduling policies.

### Processor Execution Loop

```mermaid
graph TB
    subgraph "Processor Thread"
        PROC_RUN["Processor::Run()"]
        GET_TID["syscall(SYS_gettid)"]
        UPDATE_SNAPSHOT["Update snap_shot_"]
    end
    
    subgraph "Main Loop"
        RUNNING_CHECK["running_.load()"]
        NEXT_ROUTINE["context_->NextRoutine()"]
        HAS_ROUTINE{"Has CRoutine?"}
        EXECUTE_TASK["croutine->Resume()"]
        RELEASE_TASK["croutine->Release()"]
        CONTEXT_WAIT["context_->Wait()"]
    end
    
    subgraph "Monitoring"
        START_TIME["execute_start_time"]
        ROUTINE_NAME["routine_name"]
        SNAPSHOT["Snapshot Update"]
    end
    
    PROC_RUN --> GET_TID
    GET_TID --> UPDATE_SNAPSHOT
    UPDATE_SNAPSHOT --> RUNNING_CHECK
    
    RUNNING_CHECK -->|"true"| NEXT_ROUTINE
    NEXT_ROUTINE --> HAS_ROUTINE
    HAS_ROUTINE -->|"Yes"| START_TIME
    START_TIME --> ROUTINE_NAME
    ROUTINE_NAME --> EXECUTE_TASK
    EXECUTE_TASK --> RELEASE_TASK
    RELEASE_TASK --> RUNNING_CHECK
    
    HAS_ROUTINE -->|"No"| CONTEXT_WAIT
    CONTEXT_WAIT --> RUNNING_CHECK
    
    RUNNING_CHECK -->|"false"| [*]
```

Sources: [cyber/scheduler/processor.cc:40-62](), [cyber/scheduler/processor.h:39-43]()

### Processor Configuration and Binding

| Configuration Type | Classic Scheduler | Choreography Scheduler |
|-------------------|------------------|----------------------|
| **Thread Affinity** | `group.affinity()` | `choreography_affinity_` / `pool_affinity_` |
| **CPU Set** | `group.cpuset()` | `choreography_cpuset_` / `pool_cpuset_` |
| **Scheduling Policy** | `group.processor_policy()` | `choreography_processor_policy_` / `pool_processor_policy_` |
| **Priority** | `group.processor_prio()` | `choreography_processor_prio_` / `pool_processor_prio_` |
| **Context Type** | `ClassicContext` | `ChoreographyContext` / `ClassicContext` |

Sources: [cyber/scheduler/policy/scheduler_classic.cc:84-110](), [cyber/scheduler/policy/scheduler_choreography.cc:96-121]()

## Configuration and Resource Control

The scheduler system provides extensive configuration options for CPU affinity, scheduling policies, and resource management through Protocol Buffer configuration files.

### Configuration Loading Process

```mermaid
graph TB
    subgraph "Configuration Sources"
        PROCESS_GROUP["GlobalData::ProcessGroup()"]
        CONFIG_FILE["conf/{process_group}.conf"]
        GLOBAL_CONFIG["GlobalData::Config()"]
        DEFAULT_VALUES["Default Values"]
    end
    
    subgraph "Configuration Parsing"
        CYBER_CONFIG["CyberConfig"]
        SCHEDULER_CONF["scheduler_conf()"]
        POLICY_CONF["classic_conf() / choreography_conf()"]
        THREAD_CONF["threads()"]
    end
    
    subgraph "Resource Control"
        PROCESS_CPUSET["process_level_cpuset"]
        THREAD_AFFINITY["SetSchedAffinity()"]
        SCHED_POLICY["SetSchedPolicy()"]
        PRIORITY_SETTING["Priority Assignment"]
    end
    
    PROCESS_GROUP --> CONFIG_FILE
    CONFIG_FILE --> CYBER_CONFIG
    GLOBAL_CONFIG --> CYBER_CONFIG
    
    CYBER_CONFIG --> SCHEDULER_CONF
    SCHEDULER_CONF --> POLICY_CONF
    SCHEDULER_CONF --> THREAD_CONF
    SCHEDULER_CONF --> PROCESS_CPUSET
    
    PROCESS_CPUSET --> THREAD_AFFINITY
    THREAD_CONF --> SCHED_POLICY
    POLICY_CONF --> PRIORITY_SETTING
    
    CONFIG_FILE -->|"Not Found"| DEFAULT_VALUES
    DEFAULT_VALUES --> SCHEDULER_CONF
```

Sources: [cyber/scheduler/policy/scheduler_classic.cc:41-82](), [cyber/scheduler/policy/scheduler_choreography.cc:43-94](), [cyber/scheduler/scheduler.cc:79-100]()

### Resource Control Implementation

The scheduler implements process-level and thread-level resource control through Linux scheduling APIs:

```mermaid
graph LR
    subgraph "Process Level Control"
        PROCESS_CPUSET["process_level_cpuset_"]
        PARSE_CPUSET["ParseCpuset()"]
        CPU_SET["cpu_set_t"]
        PTHREAD_AFFINITY["pthread_setaffinity_np()"]
    end
    
    subgraph "Thread Level Control"
        INNER_THREAD_CONF["inner_thr_confs_"]
        THREAD_CPUSET["Thread CPU Set"]
        SCHED_POLICY_SET["SetSchedPolicy()"]
        SCHED_AFFINITY_SET["SetSchedAffinity()"]
    end
    
    PROCESS_CPUSET --> PARSE_CPUSET
    PARSE_CPUSET --> CPU_SET
    CPU_SET --> PTHREAD_AFFINITY
    
    INNER_THREAD_CONF --> THREAD_CPUSET
    THREAD_CPUSET --> SCHED_AFFINITY_SET
    INNER_THREAD_CONF --> SCHED_POLICY_SET
```

Sources: [cyber/scheduler/scheduler.cc:79-100](), [cyber/scheduler/common/pin_thread.h]()

---

# Page: Prediction System

# Prediction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/prediction/common/junction_analyzer.cc](modules/prediction/common/junction_analyzer.cc)
- [modules/prediction/common/junction_analyzer.h](modules/prediction/common/junction_analyzer.h)
- [modules/prediction/common/junction_analyzer_test.cc](modules/prediction/common/junction_analyzer_test.cc)
- [modules/prediction/common/message_process.cc](modules/prediction/common/message_process.cc)
- [modules/prediction/common/message_process.h](modules/prediction/common/message_process.h)
- [modules/prediction/common/prediction_constants.h](modules/prediction/common/prediction_constants.h)
- [modules/prediction/common/prediction_gflags.cc](modules/prediction/common/prediction_gflags.cc)
- [modules/prediction/common/prediction_gflags.h](modules/prediction/common/prediction_gflags.h)
- [modules/prediction/conf/prediction_conf.pb.txt](modules/prediction/conf/prediction_conf.pb.txt)
- [modules/prediction/container/obstacles/obstacle.cc](modules/prediction/container/obstacles/obstacle.cc)
- [modules/prediction/container/obstacles/obstacle.h](modules/prediction/container/obstacles/obstacle.h)
- [modules/prediction/container/obstacles/obstacles_container.cc](modules/prediction/container/obstacles/obstacles_container.cc)
- [modules/prediction/container/obstacles/obstacles_container.h](modules/prediction/container/obstacles/obstacles_container.h)
- [modules/prediction/data/jointly_prediction_planning_vehicle_cpu_model.pt](modules/prediction/data/jointly_prediction_planning_vehicle_cpu_model.pt)
- [modules/prediction/data/jointly_prediction_planning_vehicle_model.pt](modules/prediction/data/jointly_prediction_planning_vehicle_model.pt)
- [modules/prediction/data/pedestrian_interaction_position_embedding.pt](modules/prediction/data/pedestrian_interaction_position_embedding.pt)
- [modules/prediction/data/pedestrian_interaction_prediction_layer.pt](modules/prediction/data/pedestrian_interaction_prediction_layer.pt)
- [modules/prediction/data/pedestrian_interaction_single_lstm.pt](modules/prediction/data/pedestrian_interaction_single_lstm.pt)
- [modules/prediction/data/pedestrian_interaction_social_embedding.pt](modules/prediction/data/pedestrian_interaction_social_embedding.pt)
- [modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.cc](modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.cc)
- [modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.h](modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.h)
- [modules/prediction/evaluator/evaluator.h](modules/prediction/evaluator/evaluator.h)
- [modules/prediction/evaluator/evaluator_manager.cc](modules/prediction/evaluator/evaluator_manager.cc)
- [modules/prediction/evaluator/evaluator_manager.h](modules/prediction/evaluator/evaluator_manager.h)
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc](modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc)
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h](modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h)
- [modules/prediction/evaluator/vehicle/cost_evaluator.cc](modules/prediction/evaluator/vehicle/cost_evaluator.cc)
- [modules/prediction/evaluator/vehicle/cost_evaluator.h](modules/prediction/evaluator/vehicle/cost_evaluator.h)
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc](modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h](modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.cc](modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.cc)
- [modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.h](modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_map_evaluator.cc](modules/prediction/evaluator/vehicle/junction_map_evaluator.cc)
- [modules/prediction/evaluator/vehicle/junction_map_evaluator.h](modules/prediction/evaluator/vehicle/junction_map_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc](modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h](modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator_test.cc](modules/prediction/evaluator/vehicle/junction_mlp_evaluator_test.cc)
- [modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc](modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc)
- [modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.h](modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.h)
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc](modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc)
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h](modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h)
- [modules/prediction/evaluator/vehicle/mlp_evaluator.cc](modules/prediction/evaluator/vehicle/mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/mlp_evaluator.h](modules/prediction/evaluator/vehicle/mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc](modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc)
- [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.h](modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.h)
- [modules/prediction/prediction_component.cc](modules/prediction/prediction_component.cc)
- [modules/prediction/prediction_component.h](modules/prediction/prediction_component.h)
- [modules/prediction/predictor/junction/junction_predictor_test.cc](modules/prediction/predictor/junction/junction_predictor_test.cc)
- [modules/prediction/predictor/move_sequence/move_sequence_predictor.cc](modules/prediction/predictor/move_sequence/move_sequence_predictor.cc)
- [modules/prediction/predictor/move_sequence/move_sequence_predictor.h](modules/prediction/predictor/move_sequence/move_sequence_predictor.h)
- [modules/prediction/predictor/predictor_manager.cc](modules/prediction/predictor/predictor_manager.cc)
- [modules/prediction/predictor/predictor_manager.h](modules/prediction/predictor/predictor_manager.h)
- [modules/prediction/predictor/predictor_manager_test.cc](modules/prediction/predictor/predictor_manager_test.cc)
- [modules/prediction/proto/prediction_conf.proto](modules/prediction/proto/prediction_conf.proto)
- [modules/prediction/submodules/evaluator_submodule.cc](modules/prediction/submodules/evaluator_submodule.cc)
- [modules/prediction/submodules/evaluator_submodule.h](modules/prediction/submodules/evaluator_submodule.h)
- [modules/prediction/submodules/predictor_submodule.cc](modules/prediction/submodules/predictor_submodule.cc)
- [modules/prediction/submodules/predictor_submodule.h](modules/prediction/submodules/predictor_submodule.h)
- [modules/prediction/submodules/submodule_output.cc](modules/prediction/submodules/submodule_output.cc)
- [modules/prediction/submodules/submodule_output.h](modules/prediction/submodules/submodule_output.h)
- [modules/tools/prediction/data_pipelines/scripts/records_to_dump_records.sh](modules/tools/prediction/data_pipelines/scripts/records_to_dump_records.sh)

</details>



The Prediction System forecasts the future trajectories and behaviors of detected obstacles in the autonomous vehicle's environment. This system processes perception data to generate probabilistic predictions of where vehicles, pedestrians, and other dynamic objects will move over the next several seconds, enabling the planning system to make informed decisions about the ego vehicle's path.

For information about perception obstacle detection, see [Perception System](#3). For trajectory planning that uses these predictions, see [Planning System](#5).

## System Architecture

The Prediction System operates as a key component in Apollo's perception-planning pipeline, transforming detected obstacles into predicted future trajectories through a multi-stage evaluation and prediction process.

```mermaid
graph TB
    subgraph "Input Sources"
        PERCEPTION[("PerceptionObstacles<br/>obstacle positions, velocities")]
        LOCALIZATION[("LocalizationEstimate<br/>ego vehicle pose")]
        PLANNING_TRAJ[("ADCTrajectory<br/>planned ego trajectory")]
        STORYTELLING[("Stories<br/>scenario context")]
    end
    
    subgraph "Core Processing Pipeline"
        PRED_COMPONENT["PredictionComponent<br/>main entry point"]
        OBSTACLES_CONTAINER["ObstaclesContainer<br/>obstacle lifecycle management"]
        SCENARIO_MANAGER["ScenarioManager<br/>context classification"]
        
        subgraph "Evaluation Stage"
            EVALUATOR_MGR["EvaluatorManager<br/>behavior assessment"]
            CRUISE_EVAL["CruiseMLPEvaluator<br/>highway scenarios"]
            JUNCTION_EVAL["JunctionMLPEvaluator<br/>intersection scenarios"]
            SEMANTIC_EVAL["SemanticLSTMEvaluator<br/>map-aware evaluation"]
            VECTORNET_EVAL["VectornetEvaluator<br/>graph neural networks"]
        end
        
        subgraph "Prediction Stage"
            PREDICTOR_MGR["PredictorManager<br/>trajectory generation"]
            LANE_SEQ_PRED["LaneSequencePredictor<br/>lane-following paths"]
            MOVE_SEQ_PRED["MoveSequencePredictor<br/>lane-change maneuvers"]
            FREE_MOVE_PRED["FreeMovePredictorr<br/>off-road movement"]
        end
    end
    
    subgraph "Output"
        PREDICTION_OBS[("PredictionObstacles<br/>trajectory probabilities")]
    end
    
    PERCEPTION --> PRED_COMPONENT
    LOCALIZATION --> PRED_COMPONENT  
    PLANNING_TRAJ --> PRED_COMPONENT
    STORYTELLING --> PRED_COMPONENT
    
    PRED_COMPONENT --> OBSTACLES_CONTAINER
    OBSTACLES_CONTAINER --> SCENARIO_MANAGER
    SCENARIO_MANAGER --> EVALUATOR_MGR
    
    EVALUATOR_MGR --> CRUISE_EVAL
    EVALUATOR_MGR --> JUNCTION_EVAL
    EVALUATOR_MGR --> SEMANTIC_EVAL
    EVALUATOR_MGR --> VECTORNET_EVAL
    
    EVALUATOR_MGR --> PREDICTOR_MGR
    PREDICTOR_MGR --> LANE_SEQ_PRED
    PREDICTOR_MGR --> MOVE_SEQ_PRED
    PREDICTOR_MGR --> FREE_MOVE_PRED
    
    PREDICTOR_MGR --> PREDICTION_OBS
```

**Sources:** [modules/prediction/prediction_component.cc:1-320](), [modules/prediction/evaluator/evaluator_manager.cc:1-543](), [modules/prediction/predictor/predictor_manager.cc:1-400]()

## Data Processing Flow

The prediction system processes incoming data through a structured pipeline that transforms raw perception data into probabilistic trajectory forecasts.

```mermaid
graph LR
    subgraph "Message Processing"
        MSG_PROC["MessageProcess::OnPerception<br/>coordinate data ingestion"]
        CONTAINER_PROC["ContainerProcess<br/>obstacle lifecycle management"]
    end
    
    subgraph "Obstacle Analysis"
        PRIORITIZER["ObstaclesPrioritizer<br/>assign priority levels"]
        INTERACTION_FILTER["InteractionFilter<br/>detect interactive obstacles"]
        LANE_GRAPH["BuildLaneGraph<br/>analyze lane relationships"]
        JUNCTION_FEATURE["BuildJunctionFeature<br/>junction-specific analysis"]
    end
    
    subgraph "Prediction Pipeline"
        EVALUATOR_RUN["EvaluatorManager::Run<br/>assess obstacle behaviors"]
        PREDICTOR_RUN["PredictorManager::Run<br/>generate trajectories"]
        VALIDATION["ValidationChecker<br/>verify trajectory validity"]
    end
    
    MSG_PROC --> CONTAINER_PROC
    CONTAINER_PROC --> PRIORITIZER
    PRIORITIZER --> INTERACTION_FILTER
    INTERACTION_FILTER --> LANE_GRAPH
    LANE_GRAPH --> JUNCTION_FEATURE
    JUNCTION_FEATURE --> EVALUATOR_RUN
    EVALUATOR_RUN --> PREDICTOR_RUN
    PREDICTOR_RUN --> VALIDATION
```

**Sources:** [modules/prediction/common/message_process.cc:186-257](), [modules/prediction/common/message_process.cc:97-184]()

## Obstacle Management System

The `ObstaclesContainer` manages the complete lifecycle of detected obstacles, maintaining historical data and spatial relationships essential for accurate prediction.

### Obstacle Data Structure

The `Obstacle` class represents individual tracked objects with comprehensive state information:

| Field | Type | Purpose |
|-------|------|---------|
| `id_` | int | Unique identifier from perception |
| `type_` | PerceptionObstacle::Type | VEHICLE, PEDESTRIAN, BICYCLE, etc. |
| `feature_history_` | deque<Feature> | Temporal sequence of observed states |
| `current_lanes_` | vector<LaneInfo> | Associated lane segments |
| `obstacle_conf_` | ObstacleConf | Evaluator/predictor configuration |

**Sources:** [modules/prediction/container/obstacles/obstacle.h:52-353](), [modules/prediction/container/obstacles/obstacle.cc:54-100]()

### Container Operations

```mermaid
graph TB
    subgraph "Obstacle Lifecycle"
        INSERT["Insert<br/>add new perception data"]
        UPDATE["InsertPerceptionObstacle<br/>update existing obstacle"]
        LANE_ANALYSIS["SetCurrentLanes<br/>analyze lane relationships"]
        MOTION_STATUS["SetMotionStatus<br/>classify movement patterns"]
        HISTORY_TRIM["DiscardOutdatedHistory<br/>maintain sliding window"]
    end
    
    subgraph "Spatial Analysis"  
        LANE_GRAPH_BUILD["BuildLaneGraph<br/>construct lane sequences"]
        JUNCTION_BUILD["BuildJunctionFeature<br/>analyze intersection context"]
        NEARBY_OBS["SetNearbyObstacles<br/>identify spatial relationships"]
    end
    
    INSERT --> UPDATE
    UPDATE --> LANE_ANALYSIS
    LANE_ANALYSIS --> MOTION_STATUS
    MOTION_STATUS --> HISTORY_TRIM
    HISTORY_TRIM --> LANE_GRAPH_BUILD
    LANE_GRAPH_BUILD --> JUNCTION_BUILD
    JUNCTION_BUILD --> NEARBY_OBS
```

**Sources:** [modules/prediction/container/obstacles/obstacles_container.cc:220-259](), [modules/prediction/container/obstacles/obstacle.cc:630-704](), [modules/prediction/container/obstacles/obstacle.cc:804-906]()

### Obstacle Classification

The system categorizes obstacles into priority levels and interaction types to optimize computational resources:

```mermaid
graph LR
    subgraph "Priority Classification"
        IGNORE["IGNORE<br/>static or irrelevant"]
        NORMAL["NORMAL<br/>standard processing"]
        CAUTION["CAUTION<br/>high-priority threats"]
    end
    
    subgraph "Interaction Analysis"
        INTERACTIVE["Interactive<br/>affects ego trajectory"]
        NON_INTERACTIVE["Non-interactive<br/>independent movement"]
    end
    
    subgraph "Scenario Context"
        ON_LANE["ON_LANE<br/>following road structure"]
        IN_JUNCTION["IN_JUNCTION<br/>intersection behavior"]
        OFF_LANE["OFF_LANE<br/>unconstrained movement"]
    end
```

**Sources:** [modules/prediction/container/obstacles/obstacle.cc:123-128](), [modules/prediction/scenario/prioritization/obstacles_prioritizer.h:1-100]()

## Trajectory Evaluation Framework

The `EvaluatorManager` coordinates multiple specialized evaluators that assess obstacle behavior patterns and assign probabilities to potential future actions.

### Evaluator Selection Logic

```mermaid
graph TB
    subgraph "Vehicle Evaluation"
        VEHICLE_CHECK{"obstacle->type() == VEHICLE"}
        CAUTION_CHECK{"obstacle->IsCaution()"}
        JUNCTION_CHECK{"obstacle->IsNearJunction()"}
        LANE_CHECK{"obstacle->IsOnLane()"}
        
        VECTORNET["VectornetEvaluator<br/>caution vehicles"]
        CRUISE_MLP["CruiseMLPEvaluator<br/>highway scenarios"]
        JUNCTION_MLP["JunctionMLPEvaluator<br/>intersection scenarios"]
        LANE_SCANNING["LaneScanningEvaluator<br/>multi-lane analysis"]
    end
    
    subgraph "Pedestrian Evaluation"
        PED_CHECK{"obstacle->type() == PEDESTRIAN"}
        SEMANTIC_LSTM["SemanticLSTMEvaluator<br/>map-aware prediction"]
        MULTI_AGENT["MultiAgentEvaluator<br/>interaction modeling"]
    end
    
    VEHICLE_CHECK -->|Yes| CAUTION_CHECK
    CAUTION_CHECK -->|Yes| JUNCTION_CHECK
    JUNCTION_CHECK -->|Yes| VECTORNET
    JUNCTION_CHECK -->|No| VECTORNET
    CAUTION_CHECK -->|No| LANE_CHECK
    LANE_CHECK -->|Yes| CRUISE_MLP
    LANE_CHECK -->|No| JUNCTION_MLP
    
    PED_CHECK -->|Yes| SEMANTIC_LSTM
    SEMANTIC_LSTM --> MULTI_AGENT
```

**Sources:** [modules/prediction/evaluator/evaluator_manager.cc:269-369](), [modules/prediction/conf/prediction_conf.pb.txt:70-130]()

### Machine Learning Models

The evaluators employ various neural network architectures optimized for different prediction scenarios:

| Evaluator | Model Type | Input Features | Use Case |
|-----------|------------|----------------|----------|
| `CruiseMLPEvaluator` | Multi-layer Perceptron | Historical positions, lane features | Highway driving |
| `JunctionMLPEvaluator` | MLP with directional encoding | Position history, junction geometry | Intersection navigation |
| `SemanticLSTMEvaluator` | LSTM with CNN feature extraction | RGB semantic maps, position history | Complex urban scenarios |
| `VectornetEvaluator` | Graph Neural Network | Vectorized road network, agent states | High-priority threats |

**Sources:** [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:47-140](), [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:58-162](), [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc:34-150]()

### Feature Extraction Pipeline

```mermaid
graph LR
    subgraph "Obstacle Features"
        POS_HIST["Position History<br/>trajectory sequence"]
        VEL_FEAT["Velocity Features<br/>speed, heading, acceleration"]
        LANE_FEAT["Lane Features<br/>lane position, angle difference"]
    end
    
    subgraph "Environmental Features"
        LANE_GRAPH["Lane Graph<br/>possible lane sequences"]
        JUNCTION_FEAT["Junction Features<br/>exit points, distances"]
        SEMANTIC_MAP["Semantic Map<br/>RGB feature images"]
    end
    
    subgraph "Interaction Features"
        EGO_REL["Ego Vehicle Relations<br/>relative position, velocity"]
        NEARBY_OBS["Nearby Obstacles<br/>spatial density, interactions"]
    end
    
    POS_HIST --> VEL_FEAT
    VEL_FEAT --> LANE_FEAT
    LANE_GRAPH --> JUNCTION_FEAT
    JUNCTION_FEAT --> SEMANTIC_MAP
    EGO_REL --> NEARBY_OBS
```

**Sources:** [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:177-298](), [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:208-360]()

## Trajectory Prediction Generation

The `PredictorManager` generates concrete trajectory sequences based on evaluator assessments, producing probabilistic paths for each obstacle.

### Predictor Architecture

```mermaid
graph TB
    subgraph "Predictor Selection"
        PRED_SELECT["PredictorManager::PredictObstacle<br/>select appropriate predictor"]
        STATIC_CHECK{"obstacle->IsStill()"}
        IGNORE_CHECK{"obstacle->ToIgnore()"}
        SCENARIO_CHECK{"scenario analysis"}
    end
    
    subgraph "Trajectory Generators"
        EMPTY_PRED["EmptyPredictor<br/>no prediction needed"]
        LANE_SEQ["LaneSequencePredictor<br/>follow lane structure"]
        MOVE_SEQ["MoveSequencePredictor<br/>lane changing maneuvers"]
        FREE_MOVE["FreeMovePredictorr<br/>unconstrained movement"]
        JUNCTION_PRED["JunctionPredictor<br/>intersection behavior"]
    end
    
    subgraph "Output Generation"
        TRAJ_POINTS["Generate TrajectoryPoints<br/>position, velocity, time"]
        PROB_ASSIGN["Assign Probabilities<br/>likelihood weights"]
        VALIDATION_CHECK["Validate Trajectories<br/>physics constraints"]
    end
    
    PRED_SELECT --> STATIC_CHECK
    STATIC_CHECK -->|Yes| EMPTY_PRED
    STATIC_CHECK -->|No| IGNORE_CHECK
    IGNORE_CHECK -->|Yes| EMPTY_PRED
    IGNORE_CHECK -->|No| SCENARIO_CHECK
    
    SCENARIO_CHECK --> LANE_SEQ
    SCENARIO_CHECK --> MOVE_SEQ
    SCENARIO_CHECK --> FREE_MOVE
    SCENARIO_CHECK --> JUNCTION_PRED
    
    LANE_SEQ --> TRAJ_POINTS
    MOVE_SEQ --> TRAJ_POINTS
    FREE_MOVE --> TRAJ_POINTS
    JUNCTION_PRED --> TRAJ_POINTS
    
    TRAJ_POINTS --> PROB_ASSIGN
    PROB_ASSIGN --> VALIDATION_CHECK
```

**Sources:** [modules/prediction/predictor/predictor_manager.cc:232-290](), [modules/prediction/predictor/predictor_manager.cc:145-178]()

### Lane Sequence Prediction

The `LaneSequencePredictor` generates trajectories that follow road structure, incorporating lane-changing possibilities and traffic rule compliance.

**Key Parameters:**
- `FLAGS_prediction_trajectory_time_length`: Prediction horizon (6.0 seconds)
- `FLAGS_prediction_trajectory_time_resolution`: Time step resolution (0.1 seconds)
- `FLAGS_lane_change_dist`: Distance threshold for lane changes (10.0 meters)

**Sources:** [modules/prediction/common/prediction_gflags.cc:24-29](), [modules/prediction/predictor/lane_sequence/lane_sequence_predictor.cc:1-400]()

### Move Sequence Prediction

The `MoveSequencePredictor` models complex maneuvers like lane changes, incorporating polynomial trajectory generation for smooth path planning.

```mermaid
graph LR
    subgraph "Maneuver Planning"
        LANE_ANALYZE["Analyze Current Lane<br/>position, heading, curvature"]
        TARGET_SELECT["Select Target Lane<br/>feasibility assessment"]
        TIMING_OPT["Optimize Timing<br/>time to lane center"]
    end
    
    subgraph "Trajectory Generation"
        POLY_GEN["Polynomial Generation<br/>quintic trajectory curves"]
        LATERAL_PROF["Lateral Profile<br/>smooth lane transition"]
        LONGITUDINAL_PROF["Longitudinal Profile<br/>speed adaptation"]
    end
    
    subgraph "Validation"
        PHYSICS_CHECK["Physics Constraints<br/>acceleration limits"]
        COMFORT_CHECK["Comfort Metrics<br/>jerk minimization"]
        COLLISION_CHECK["Collision Avoidance<br/>safety verification"]
    end
    
    LANE_ANALYZE --> TARGET_SELECT
    TARGET_SELECT --> TIMING_OPT
    TIMING_OPT --> POLY_GEN
    POLY_GEN --> LATERAL_PROF
    LATERAL_PROF --> LONGITUDINAL_PROF
    LONGITUDINAL_PROF --> PHYSICS_CHECK
    PHYSICS_CHECK --> COMFORT_CHECK
    COMFORT_CHECK --> COLLISION_CHECK
```

**Sources:** [modules/prediction/predictor/move_sequence/move_sequence_predictor.cc:38-114](), [modules/prediction/predictor/move_sequence/move_sequence_predictor.cc:116-300]()

## Configuration and Model Management

The system supports configurable evaluator and predictor selection through protobuf configurations and manages multiple machine learning models for different scenarios.

### Configuration Structure

The `PredictionConf` protocol buffer defines obstacle-specific evaluation and prediction strategies:

```protobuf
obstacle_conf {
  obstacle_type: VEHICLE
  obstacle_status: ON_LANE
  priority_type: CAUTION
  evaluator_type: VECTORNET_EVALUATOR
  predictor_type: EXTRAPOLATION_PREDICTOR
}

obstacle_conf {
  obstacle_type: VEHICLE
  obstacle_status: IN_JUNCTION
  priority_type: NORMAL
  evaluator_type: JUNCTION_MLP_EVALUATOR
  predictor_type: LANE_SEQUENCE_PREDICTOR
}
```

**Sources:** [modules/prediction/conf/prediction_conf.pb.txt:70-97](), [modules/prediction/proto/prediction_conf.proto:8-55]()

### Model File Management

The system manages PyTorch model files for different evaluation scenarios:

| Model File | Evaluator | Device Support |
|------------|-----------|----------------|
| `torch_vehicle_cruise_go_file` | CruiseMLPEvaluator | GPU/CPU |
| `torch_vehicle_junction_mlp_file` | JunctionMLPEvaluator | GPU/CPU |
| `torch_vehicle_semantic_lstm_file` | SemanticLSTMEvaluator | GPU/CPU |
| `torch_vehicle_vectornet_file` | VectornetEvaluator | GPU/CPU |

**Sources:** [modules/prediction/common/prediction_gflags.cc:197-211](), [modules/prediction/evaluator/evaluator_manager.cc:477-534]()

### Runtime Configuration Flags

Key system parameters controlled through gflags:

| Flag | Default | Purpose |
|------|---------|---------|
| `enable_semantic_map` | true | Enable semantic map features |
| `enable_multi_thread` | varies | Parallel processing control |
| `max_num_obstacles` | 300 | Container capacity limit |
| `prediction_trajectory_time_length` | 6.0 | Prediction time horizon |

**Sources:** [modules/prediction/common/prediction_gflags.cc:21-386]()

---

# Page: Obstacle Management

# Obstacle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/prediction/common/junction_analyzer.cc](modules/prediction/common/junction_analyzer.cc)
- [modules/prediction/common/junction_analyzer.h](modules/prediction/common/junction_analyzer.h)
- [modules/prediction/common/junction_analyzer_test.cc](modules/prediction/common/junction_analyzer_test.cc)
- [modules/prediction/common/message_process.cc](modules/prediction/common/message_process.cc)
- [modules/prediction/common/message_process.h](modules/prediction/common/message_process.h)
- [modules/prediction/common/prediction_constants.h](modules/prediction/common/prediction_constants.h)
- [modules/prediction/common/prediction_gflags.cc](modules/prediction/common/prediction_gflags.cc)
- [modules/prediction/common/prediction_gflags.h](modules/prediction/common/prediction_gflags.h)
- [modules/prediction/conf/prediction_conf.pb.txt](modules/prediction/conf/prediction_conf.pb.txt)
- [modules/prediction/container/obstacles/obstacle.cc](modules/prediction/container/obstacles/obstacle.cc)
- [modules/prediction/container/obstacles/obstacle.h](modules/prediction/container/obstacles/obstacle.h)
- [modules/prediction/container/obstacles/obstacles_container.cc](modules/prediction/container/obstacles/obstacles_container.cc)
- [modules/prediction/container/obstacles/obstacles_container.h](modules/prediction/container/obstacles/obstacles_container.h)
- [modules/prediction/evaluator/evaluator_manager.cc](modules/prediction/evaluator/evaluator_manager.cc)
- [modules/prediction/evaluator/evaluator_manager.h](modules/prediction/evaluator/evaluator_manager.h)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator_test.cc](modules/prediction/evaluator/vehicle/junction_mlp_evaluator_test.cc)
- [modules/prediction/prediction_component.cc](modules/prediction/prediction_component.cc)
- [modules/prediction/prediction_component.h](modules/prediction/prediction_component.h)
- [modules/prediction/predictor/junction/junction_predictor_test.cc](modules/prediction/predictor/junction/junction_predictor_test.cc)
- [modules/prediction/predictor/move_sequence/move_sequence_predictor.cc](modules/prediction/predictor/move_sequence/move_sequence_predictor.cc)
- [modules/prediction/predictor/move_sequence/move_sequence_predictor.h](modules/prediction/predictor/move_sequence/move_sequence_predictor.h)
- [modules/prediction/predictor/predictor_manager.cc](modules/prediction/predictor/predictor_manager.cc)
- [modules/prediction/predictor/predictor_manager.h](modules/prediction/predictor/predictor_manager.h)
- [modules/prediction/predictor/predictor_manager_test.cc](modules/prediction/predictor/predictor_manager_test.cc)
- [modules/prediction/proto/prediction_conf.proto](modules/prediction/proto/prediction_conf.proto)
- [modules/prediction/submodules/evaluator_submodule.cc](modules/prediction/submodules/evaluator_submodule.cc)
- [modules/prediction/submodules/evaluator_submodule.h](modules/prediction/submodules/evaluator_submodule.h)
- [modules/prediction/submodules/predictor_submodule.cc](modules/prediction/submodules/predictor_submodule.cc)
- [modules/prediction/submodules/predictor_submodule.h](modules/prediction/submodules/predictor_submodule.h)
- [modules/prediction/submodules/submodule_output.cc](modules/prediction/submodules/submodule_output.cc)
- [modules/prediction/submodules/submodule_output.h](modules/prediction/submodules/submodule_output.h)
- [modules/tools/prediction/data_pipelines/scripts/records_to_dump_records.sh](modules/tools/prediction/data_pipelines/scripts/records_to_dump_records.sh)

</details>



## Purpose and Scope

This document details the Obstacle Management subsystem within Apollo's Prediction System. Obstacle Management is responsible for representing, tracking, and managing obstacles as they are detected by the Perception module and processed for trajectory prediction. It provides the data structures and logic to:

- Represent obstacles and their time-varying features
- Efficiently manage collections of obstacles across frames
- Extract and update obstacle features, including lane and junction associations
- Support downstream evaluation and prediction modules

This page focuses on the representation, lifecycle, and management of obstacles. For details on how obstacles are evaluated for trajectory prediction, see page [4.2].

Sources:
- modules/prediction/container/obstacles/obstacle.h
- modules/prediction/container/obstacles/obstacles_container.h

## System Architecture

### High-Level Overview

**Diagram: Obstacle Management Entities and Data Flow**

```mermaid
graph TD
    "PerceptionObstacles"["PerceptionObstacles (perception output)"]
    "ObstaclesContainer"["ObstaclesContainer (modules/prediction/container/obstacles/obstacles_container.h)"]
    "Obstacle"["Obstacle (modules/prediction/container/obstacles/obstacle.h)"]
    "ObstacleClusters"["ObstacleClusters (modules/prediction/container/obstacles/obstacle_clusters.h)"]
    "JunctionAnalyzer"["JunctionAnalyzer (modules/prediction/common/junction_analyzer.h)"]
    "EvaluatorManager"["EvaluatorManager (modules/prediction/evaluator/evaluator_manager.h)"]
    "PredictorManager"["PredictorManager (modules/prediction/predictor/predictor_manager.h)"]

    "PerceptionObstacles" -->|"Insert()"| "ObstaclesContainer"
    "ObstaclesContainer" -->|"GetObstacle(), InsertPerceptionObstacle()"| "Obstacle"
    "Obstacle" -->|"Uses"| "ObstacleClusters"
    "Obstacle" -->|"Uses"| "JunctionAnalyzer"
    "ObstaclesContainer" -->|"BuildLaneGraph(), BuildJunctionFeature()"| "Obstacle"
    "ObstaclesContainer" -->|"curr_frame_considered_obstacle_ids()"| "EvaluatorManager"
    "EvaluatorManager" -->|"Run(), EvaluateObstacle()"| "Obstacle"
    "EvaluatorManager" -->|"Triggers"| "PredictorManager"
```

This diagram shows the main code entities involved in obstacle management and their relationships. The `ObstaclesContainer` is the central manager, holding and updating `Obstacle` instances. Each `Obstacle` maintains its own feature history and uses `ObstacleClusters` and `JunctionAnalyzer` for lane and junction context. The `EvaluatorManager` and `PredictorManager` operate on obstacles for downstream prediction.

Sources:
- modules/prediction/container/obstacles/obstacle.h
- modules/prediction/container/obstacles/obstacles_container.h
- modules/prediction/prediction_component.cc

### Obstacle Processing Flow

**Diagram: Obstacle Data Processing Sequence**

```mermaid
sequenceDiagram
    participant "PerceptionModule" as "Perception Module"
    participant "PredictionComponent" as "PredictionComponent"
    participant "ObstaclesContainer" as "ObstaclesContainer"
    participant "Obstacle" as "Obstacle"
    participant "EvaluatorManager" as "EvaluatorManager"
    participant "PredictorManager" as "PredictorManager"

    "PerceptionModule"->>"PredictionComponent": "PerceptionObstacles"
    "PredictionComponent"->>"ObstaclesContainer": "Insert(PerceptionObstacles)"
    loop "For each PerceptionObstacle"
        "ObstaclesContainer"->>"ObstaclesContainer": "InsertPerceptionObstacle()"
        "ObstaclesContainer"->>"Obstacle": "Create or Update"
        "Obstacle"->>"Obstacle": "Insert(perception_obstacle, timestamp, id)"
        "Obstacle"->>"Obstacle": "SetStatus, SetType, SetCurrentLanes, etc."
    end
    "ObstaclesContainer"->>"ObstaclesContainer": "BuildLaneGraph()"
    "ObstaclesContainer"->>"ObstaclesContainer": "BuildJunctionFeature()"
    "PredictionComponent"->>"EvaluatorManager": "Run(obstacles_container)"
    "EvaluatorManager"->>"Obstacle": "EvaluateObstacle()"
    "PredictionComponent"->>"PredictorManager": "Run(obstacles_container)"
    "PredictorManager"->>"Obstacle": "PredictObstacle()"
```

This sequence shows how perception data is ingested, obstacles are created or updated, and features such as lane graphs and junction features are built before evaluation and prediction.

Sources:
- modules/prediction/prediction_component.cc
- modules/prediction/common/message_process.cc
- modules/prediction/container/obstacles/obstacles_container.cc

## Core Classes and Data Structures

### Obstacle Class (`modules/prediction/container/obstacles/obstacle.h`)

The `Obstacle` class represents a single tracked obstacle, maintaining its state history and providing methods for feature extraction, lane/junction association, and status checks.

**Diagram: Obstacle Class Structure**

```mermaid
classDiagram
    class "Obstacle" {
        - int id_
        - PerceptionObstacle::Type type_
        - std::deque<Feature> feature_history_
        - std::vector<std::shared_ptr<const LaneInfo>> current_lanes_
        - ObstacleClusters* clusters_ptr_
        - JunctionAnalyzer* junction_analyzer_
        + bool Insert(const PerceptionObstacle&, double, int)
        + bool InsertFeature(const Feature&)
        + const Feature& latest_feature() const
        + void BuildLaneGraph()
        + void BuildJunctionFeature()
        + bool IsOnLane() const
        + bool IsNearJunction()
        + bool IsPedestrian() const
        + bool IsStill()
        + bool IsSlow()
        + bool ToIgnore()
        + size_t history_size() const
    }
```

Key responsibilities:
- Maintains a history of `Feature` objects (one per frame)
- Associates with current and nearby lanes
- Associates with junctions if applicable
- Provides status checks (still, slow, on lane, near junction, etc.)
- Supports feature extraction and update

Sources:
- modules/prediction/container/obstacles/obstacle.h:52-353
- modules/prediction/container/obstacles/obstacle.cc:30-338

### ObstaclesContainer Class (`modules/prediction/container/obstacles/obstacles_container.h`)

The `ObstaclesContainer` class manages all obstacles detected in the current and recent frames. It provides efficient access, insertion, and lifecycle management for obstacles.

**Diagram: ObstaclesContainer Class Structure**

```mermaid
classDiagram
    class "ObstaclesContainer" {
        - double timestamp_
        - LRUCache<int, std::unique_ptr<Obstacle>> ptr_obstacles_
        - std::vector<int> curr_frame_movable_obstacle_ids_
        - std::vector<int> curr_frame_unmovable_obstacle_ids_
        - std::vector<int> curr_frame_considered_obstacle_ids_
        - std::unique_ptr<ObstacleClusters> clusters_
        - JunctionAnalyzer junction_analyzer_
        + void Insert(const ::google::protobuf::Message&)
        + void InsertPerceptionObstacle(const PerceptionObstacle&, double)
        + Obstacle* GetObstacle(int)
        + void BuildLaneGraph()
        + void BuildJunctionFeature()
        + const std::vector<int>& curr_frame_movable_obstacle_ids()
        + const std::vector<int>& curr_frame_considered_obstacle_ids()
        + void SetConsideredObstacleIds()
    }
```

Key points:
- Uses an LRU cache to manage memory and limit the number of tracked obstacles
- Maintains separate lists for movable, unmovable, and considered obstacles
- Responsible for inserting new perception data and updating obstacles
- Triggers lane graph and junction feature building for all considered obstacles

Sources:
- modules/prediction/container/obstacles/obstacles_container.h:39-170
- modules/prediction/container/obstacles/obstacles_container.cc:35-380

## Obstacle Processing

### Obstacle Creation and Update

When new perception data arrives, the following process is used to create or update obstacles:

1. `ObstaclesContainer::Insert` receives a `PerceptionObstacles` message.
2. For each `PerceptionObstacle`:
   - Determine if the obstacle is movable (`IsMovable`).
   - If movable, call `InsertPerceptionObstacle` to create or update the corresponding `Obstacle` object.
   - If the obstacle already exists, update its feature history; otherwise, create a new `Obstacle`.
3. After all obstacles are processed, `SetConsideredObstacleIds` is called to update the list of obstacles to be considered for prediction.

**Relevant code logic:**
- [modules/prediction/container/obstacles/obstacles_container.cc:73-157]()
- [modules/prediction/container/obstacles/obstacles_container.cc:220-258]()

Sources:
- modules/prediction/container/obstacles/obstacles_container.cc:73-157
- modules/prediction/container/obstacles/obstacles_container.cc:220-258

### Feature Extraction and Management

Each `Obstacle` maintains a history of `Feature` objects, each representing the obstacle's state at a specific timestamp. When a new perception update is inserted:

1. A new `Feature` is created.
2. The following properties are set:
   - ID (`SetId`)
   - Type (`SetType`)
   - Status (`SetStatus`), which includes:
     - Timestamp (`SetTimestamp`)
     - Polygon points (`SetPolygonPoints`)
     - Position (`SetPosition`)
     - Velocity (`SetVelocity`)
     - Acceleration (`SetAcceleration`)
     - Heading (`SetTheta`)
     - Dimensions (`SetLengthWidthHeight`)
     - Near-junction flag (`SetIsNearJunction`)
3. Lane and junction associations are updated.
4. The new feature is added to the front of the `feature_history_` deque.

The history size is trimmed to avoid excessive memory usage.

**Diagram: Feature Extraction Call Hierarchy**

```mermaid
graph TD
    "Insert()" --> "SetId()"
    "Insert()" --> "SetType()"
    "Insert()" --> "SetStatus()"
    "SetStatus()" --> "SetTimestamp()"
    "SetStatus()" --> "SetPolygonPoints()"
    "SetStatus()" --> "SetPosition()"
    "SetStatus()" --> "SetVelocity()"
    "SetStatus()" --> "SetAcceleration()"
    "SetStatus()" --> "SetTheta()"
    "SetStatus()" --> "SetLengthWidthHeight()"
    "SetStatus()" --> "SetIsNearJunction()"
```

Sources:
- modules/prediction/container/obstacles/obstacle.cc:140-196
- modules/prediction/container/obstacles/obstacle.cc:334-620

## Lane and Junction Association

A core function of obstacle management is associating obstacles with lanes and junctions, which is essential for accurate trajectory prediction.

### Lane Graph Building

The lane graph represents all possible future paths for an obstacle based on the current road topology. The process is handled by `Obstacle::BuildLaneGraph()`.

**Diagram: Lane Graph Building Logic**

```mermaid
flowchart TD
    "BuildLaneGraph()" --> "Check if obstacle is still"
    "Check if obstacle is still" -- "If still" --> "Skip lane graph building"
    "Check if obstacle is still" -- "Else" --> "For each current lane"
    "For each current lane" --> "GetLaneGraph() from ObstacleClusters"
    "GetLaneGraph() from ObstacleClusters" --> "Add LaneSequence to Feature"
    "For each current lane" --> "For each nearby lane"
    "For each nearby lane" --> "GetLaneGraph() from ObstacleClusters"
    "GetLaneGraph() from ObstacleClusters" --> "Add LaneSequence to Feature"
    "Add LaneSequence to Feature" --> "SetLanePoints()"
    "SetLanePoints()" --> "SetLaneSequencePath()"
```

Key steps:
1. Skip lane graph building for still obstacles.
2. For each current and nearby lane, build a lane graph using `ObstacleClusters`.
3. Add resulting lane sequences to the obstacle's feature.
4. Set lane points and sequence paths for downstream use.

Sources:
- modules/prediction/container/obstacles/obstacle.cc:804-906

### Junction Feature Building

For obstacles located in junctions, the system builds junction-specific features using `Obstacle::BuildJunctionFeature()`.

**Diagram: Junction Feature Building Logic**

```mermaid
flowchart TD
    "IsInJunction(junction_id)" -->|"True"| "BuildJunctionFeature()"
    "BuildJunctionFeature()" --> "Check feature history"
    "Check feature history" --> "If has enter lane" --> "SetJunctionFeatureWithEnterLane()"
    "Check feature history" --> "Else" --> "SetJunctionFeatureWithoutEnterLane()"
    "SetJunctionFeatureWithoutEnterLane()" --> "Get current and nearby lanes"
    "Get current and nearby lanes" --> "GetJunctionFeature() from JunctionAnalyzer"
```

Key steps:
1. Check if the obstacle is in a junction.
2. If so, determine if an "enter lane" is available in the history.
3. Set junction features accordingly, using either the enter lane or the current/nearby lanes.

Sources:
- modules/prediction/container/obstacles/obstacle.cc:242-332
- modules/prediction/container/obstacles/obstacles_container.cc:282-310

## Obstacle Classification and Prioritization

Obstacle management classifies obstacles to determine their relevance for prediction.

### Movable vs. Unmovable

Movable obstacles are those that can change position (e.g., vehicles, pedestrians). Unmovable obstacles (e.g., barriers) are not predicted.

```cpp
bool ObstaclesContainer::IsMovable(const PerceptionObstacle& perception_obstacle) {
  if (!perception_obstacle.has_type() ||
      perception_obstacle.type() == PerceptionObstacle::UNKNOWN_UNMOVABLE) {
    return false;
  }
  return true;
}
```
[modules/prediction/container/obstacles/obstacles_container.cc:330-337]()

### Obstacle Types

Obstacle types are determined by perception and include:
- VEHICLE
- PEDESTRIAN
- BICYCLE
- UNKNOWN
- UNKNOWN_MOVABLE
- UNKNOWN_UNMOVABLE

Each type may be processed differently by evaluators and predictors.

### Obstacle Status

Status methods in `Obstacle` include:
- `IsStill()`: Stationary check
- `IsSlow()`: Slow-moving check
- `IsOnLane()`: Lane association
- `IsNearJunction()`: Proximity to junction
- `IsInJunction()`: Inside junction

These status checks affect prioritization and prediction logic.

Sources:
- modules/prediction/container/obstacles/obstacle.cc:95-138
- modules/prediction/evaluator/evaluator_manager.cc:269-369

## Configuration Parameters

Obstacle management behavior is controlled by configuration parameters defined in `prediction_gflags.cc` and `prediction_gflags.h`.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `FLAGS_max_num_obstacles` | Maximum number of obstacles stored | 300 |
| `FLAGS_max_history_time` | Maximum historical time for obstacles | 7.0 seconds |
| `FLAGS_still_obstacle_speed_threshold` | Speed threshold for still obstacles | 0.99 m/s |
| `FLAGS_max_lane_angle_diff` | Maximum angle difference for lane association | π/3 |
| `FLAGS_lane_search_radius` | Search radius for candidate lanes | 3.0 meters |
| `FLAGS_junction_search_radius` | Search radius for junctions | 1.0 meter |

These parameters can be tuned for performance and accuracy.

Sources:
- modules/prediction/common/prediction_gflags.cc:22-386
- modules/prediction/common/prediction_gflags.h:21-204

## Integration with Prediction System

Obstacle management is foundational to the prediction pipeline. It provides the data structures and APIs for downstream evaluation and prediction.

**Diagram: Prediction Pipeline Integration**

```mermaid
flowchart TD
    "PredictionComponent::Proc()" --> "MessageProcess::OnPerception()"
    "MessageProcess::OnPerception()" --> "ContainerProcess()"
    "ContainerProcess()" --> "ObstaclesContainer::Insert()"
    "ObstaclesContainer::Insert()" --> "Obstacle::Insert()"
    "ContainerProcess()" --> "ObstaclesContainer::BuildLaneGraph()"
    "ContainerProcess()" --> "ObstaclesContainer::BuildJunctionFeature()"
    "MessageProcess::OnPerception()" --> "EvaluatorManager::Run()"
    "EvaluatorManager::Run()" --> "Obstacle"
    "MessageProcess::OnPerception()" --> "PredictorManager::Run()"
    "PredictorManager::Run()" --> "Obstacle"
```

This flow shows how obstacle management is invoked and used by the prediction system.

Sources:
- modules/prediction/prediction_component.cc:118-316
- modules/prediction/common/message_process.cc:186-257

## Summary

The Obstacle Management system in Apollo's prediction module:
1. Provides data structures for representing and tracking obstacles
2. Processes perception data to extract obstacle features
3. Associates obstacles with lanes and junctions
4. Classifies obstacles based on type, movability, and status
5. Serves as the foundation for obstacle evaluation and trajectory prediction

Its robust design balances accuracy with performance, using an LRU cache to manage memory while maintaining sufficient history for effective prediction.

---

# Page: Trajectory Evaluators

# Trajectory Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/prediction/data/jointly_prediction_planning_vehicle_cpu_model.pt](modules/prediction/data/jointly_prediction_planning_vehicle_cpu_model.pt)
- [modules/prediction/data/jointly_prediction_planning_vehicle_model.pt](modules/prediction/data/jointly_prediction_planning_vehicle_model.pt)
- [modules/prediction/data/pedestrian_interaction_position_embedding.pt](modules/prediction/data/pedestrian_interaction_position_embedding.pt)
- [modules/prediction/data/pedestrian_interaction_prediction_layer.pt](modules/prediction/data/pedestrian_interaction_prediction_layer.pt)
- [modules/prediction/data/pedestrian_interaction_single_lstm.pt](modules/prediction/data/pedestrian_interaction_single_lstm.pt)
- [modules/prediction/data/pedestrian_interaction_social_embedding.pt](modules/prediction/data/pedestrian_interaction_social_embedding.pt)
- [modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.cc](modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.cc)
- [modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.h](modules/prediction/evaluator/cyclist/cyclist_keep_lane_evaluator.h)
- [modules/prediction/evaluator/evaluator.h](modules/prediction/evaluator/evaluator.h)
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc](modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc)
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h](modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h)
- [modules/prediction/evaluator/vehicle/cost_evaluator.cc](modules/prediction/evaluator/vehicle/cost_evaluator.cc)
- [modules/prediction/evaluator/vehicle/cost_evaluator.h](modules/prediction/evaluator/vehicle/cost_evaluator.h)
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc](modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h](modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.cc](modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.cc)
- [modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.h](modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_map_evaluator.cc](modules/prediction/evaluator/vehicle/junction_map_evaluator.cc)
- [modules/prediction/evaluator/vehicle/junction_map_evaluator.h](modules/prediction/evaluator/vehicle/junction_map_evaluator.h)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc](modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h](modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc](modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc)
- [modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.h](modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.h)
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc](modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc)
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h](modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h)
- [modules/prediction/evaluator/vehicle/mlp_evaluator.cc](modules/prediction/evaluator/vehicle/mlp_evaluator.cc)
- [modules/prediction/evaluator/vehicle/mlp_evaluator.h](modules/prediction/evaluator/vehicle/mlp_evaluator.h)
- [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc](modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc)
- [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.h](modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.h)

</details>



## Purpose

Trajectory Evaluators in Apollo's prediction system are responsible for analyzing the likely future behaviors of detected obstacles (vehicles, pedestrians, cyclists) by assigning probabilities to their possible future trajectories. These probabilities are used by the prediction system to generate trajectory hypotheses, which are then consumed by the planning system to make driving decisions.

This page documents the architecture, workflow, and code structure of the trajectory evaluators, including how they are selected, how they process features, and how they interface with machine learning models. For details on how predicted trajectories are used downstream, see page [5] (Planning System).

Sources:
- [modules/prediction/evaluator/evaluator_manager.cc]()
- [modules/prediction/evaluator/evaluator_manager.h]()
- [modules/prediction/common/message_process.cc]()

## System Architecture and Code Mapping

### Trajectory Evaluator System Flow

```mermaid
%% Diagram: Trajectory Evaluator System Flow and Code Entities
flowchart TD
    "PerceptionObstacles"["PerceptionObstacles (protobuf)"] -->|"Insert"| "ObstaclesContainer::Insert"[/"ObstaclesContainer::Insert"/]
    "ObstaclesContainer::Insert" -->|"Obstacle objects"| "ObstaclesContainer"
    "ObstaclesContainer" -->|"curr_frame_considered_obstacle_ids()"| "EvaluatorManager::Run"
    "EvaluatorManager::Run" -->|"EvaluateObstacle()"| "EvaluatorManager::EvaluateObstacle"
    "EvaluatorManager::EvaluateObstacle" -->|"GetEvaluator()"| "Evaluator"
    "Evaluator" -->|"Evaluate()"| "Obstacle"
    "EvaluatorManager" -->|"RegisterEvaluators()"| "Evaluator"
    "EvaluatorManager" -->|"GetEvaluator()"| "Evaluator"
    "Evaluator" -->|"SetEvaluatorType()"| "Obstacle"
    "Evaluator" -->|"Set trajectory probabilities"| "Obstacle"
    "EvaluatorManager" -->|"Pass evaluated obstacles"| "PredictorManager"
```

Sources:
- [modules/prediction/evaluator/evaluator_manager.cc:100-369]()
- [modules/prediction/container/obstacles/obstacles_container.cc:73-159]()
- [modules/prediction/container/obstacles/obstacle.h]()

### Evaluator Class Hierarchy

All trajectory evaluators inherit from the `Evaluator` base class, which defines the interface for evaluation. The key method is `Evaluate(Obstacle*, ObstaclesContainer*)`.

```mermaid
%% Diagram: Evaluator Class Hierarchy and Key Methods
classDiagram
    class "Evaluator" {
        +ObstacleConf::EvaluatorType evaluator_type_
        +virtual bool Evaluate(Obstacle*, ObstaclesContainer*)
        +virtual std::string GetName()
    }
    "Evaluator" <|-- "CruiseMLPEvaluator"
    "Evaluator" <|-- "JunctionMLPEvaluator"
    "Evaluator" <|-- "LaneScanningEvaluator"
    "Evaluator" <|-- "PedestrianInteractionEvaluator"
    "Evaluator" <|-- "LaneAggregatingEvaluator"
    "Evaluator" <|-- "SemanticLSTMEvaluator"
    "Evaluator" <|-- "JunctionMapEvaluator"
    "Evaluator" <|-- "CyclistKeepLaneEvaluator"

    class "CruiseMLPEvaluator" {
        +bool Evaluate(Obstacle*, ObstaclesContainer*)
        +void ExtractFeatureValues()
        +void SetObstacleFeatureValues()
        +void SetLaneFeatureValues()
        +void SetInteractionFeatureValues()
        +void LoadModels()
    }
    class "JunctionMLPEvaluator" {
        +bool Evaluate(Obstacle*, ObstaclesContainer*)
        +void ExtractFeatureValues()
        +void SetObstacleFeatureValues()
        +void SetEgoVehicleFeatureValues()
        +void SetJunctionFeatureValues()
        +void LoadModel()
    }
```

Sources:
- [modules/prediction/evaluator/evaluator.h]()
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h:31-113]()
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h:32-120]()

## Evaluation Workflow

### Sequence of Operations

```mermaid
%% Diagram: Trajectory Evaluator Workflow (Code Entities)
sequenceDiagram
    participant "EvaluatorManager" as "EvaluatorManager"
    participant "Evaluator" as "Evaluator"
    participant "MLModel" as "TorchScript Model"
    participant "Obstacle" as "Obstacle"

    "EvaluatorManager"->>"Evaluator": EvaluateObstacle(obstacle_ptr, obstacles_container)
    "Evaluator"->>"Obstacle": Extract features (obstacle, environment, interaction)
    "Evaluator"->>"MLModel": Forward(features)
    "MLModel"->>"Evaluator": Output probabilities/trajectories
    "Evaluator"->>"Obstacle": Set evaluator_type, set trajectory probabilities
    "Evaluator"->>"EvaluatorManager": Return evaluation result
```

Sources:
- [modules/prediction/evaluator/evaluator_manager.cc:269-369]()
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:65-162]()
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:54-139]()
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc:82-250]()

## Vehicle Trajectory Evaluators

### JunctionMLPEvaluator

The `JunctionMLPEvaluator` predicts the probability of a vehicle taking each possible exit at a junction using a Multi-Layer Perceptron (MLP) model. It extracts features from the obstacle, the ego vehicle, and the junction geometry.

- Uses TorchScript model (`torch_model_`)
- Feature extraction includes:
  - Obstacle features (position, speed, acceleration, history)
  - Ego vehicle features (relative position/velocity)
  - Junction features (up to 12 exits)
- Assigns probabilities to junction exits and maps them to lane sequences

```mermaid
%% Diagram: "JunctionMLPEvaluator" Data Flow and Code Entities
flowchart TD
    "JunctionMLPEvaluator::Evaluate"["JunctionMLPEvaluator::Evaluate"] -->|"ExtractFeatureValues()"| "JunctionMLPEvaluator::ExtractFeatureValues"
    "JunctionMLPEvaluator::ExtractFeatureValues" -->|"SetObstacleFeatureValues()"| "JunctionMLPEvaluator::SetObstacleFeatureValues"
    "JunctionMLPEvaluator::ExtractFeatureValues" -->|"SetEgoVehicleFeatureValues()"| "JunctionMLPEvaluator::SetEgoVehicleFeatureValues"
    "JunctionMLPEvaluator::ExtractFeatureValues" -->|"SetJunctionFeatureValues()"| "JunctionMLPEvaluator::SetJunctionFeatureValues"
    "JunctionMLPEvaluator::Evaluate" -->|"Forward pass"| "torch_model_"
    "JunctionMLPEvaluator::Evaluate" -->|"Assign probabilities"| "LaneSequence"
```

Sources:
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h:31-113]()
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:58-379]()

### CruiseMLPEvaluator

The `CruiseMLPEvaluator` predicts vehicle lane-following and lane-changing behavior using two TorchScript models: one for vehicles already in a lane (`torch_go_model_`), and one for vehicles cutting into a lane (`torch_cutin_model_`).

- Extracts obstacle features (position, velocity, acceleration, history)
- Extracts lane features (relative position, curvature, etc.)
- Optionally extracts interaction features (nearby obstacles)
- Assigns probabilities to lane sequences

```mermaid
%% Diagram: "CruiseMLPEvaluator" Data Flow and Code Entities
flowchart TD
    "CruiseMLPEvaluator::Evaluate"["CruiseMLPEvaluator::Evaluate"] -->|"ExtractFeatureValues()"| "CruiseMLPEvaluator::ExtractFeatureValues"
    "CruiseMLPEvaluator::ExtractFeatureValues" -->|"SetObstacleFeatureValues()"| "CruiseMLPEvaluator::SetObstacleFeatureValues"
    "CruiseMLPEvaluator::ExtractFeatureValues" -->|"SetLaneFeatureValues()"| "CruiseMLPEvaluator::SetLaneFeatureValues"
    "CruiseMLPEvaluator::ExtractFeatureValues" -->|"SetInteractionFeatureValues()"| "CruiseMLPEvaluator::SetInteractionFeatureValues"
    "CruiseMLPEvaluator::Evaluate" -->|"Select model"| "torch_go_model_"
    "CruiseMLPEvaluator::Evaluate" -->|"Select model"| "torch_cutin_model_"
    "CruiseMLPEvaluator::Evaluate" -->|"Assign probability"| "LaneSequence"
```

Sources:
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h:32-120]()
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:47-571]()

### LaneScanningEvaluator

The `LaneScanningEvaluator` generates short-term trajectory predictions for vehicles by scanning detailed lane points and constructing a feature representation for model inference.

- Extracts up to 100 forward and 50 backward lane points
- Converts points to the obstacle's coordinate system
- Outputs short-term trajectory points directly
- Used primarily for straight road scenarios

```mermaid
%% Diagram: "LaneScanningEvaluator" Data Flow and Code Entities
flowchart TD
    "LaneScanningEvaluator::Evaluate"["LaneScanningEvaluator::Evaluate"] -->|"ExtractFeatures()"| "LaneScanningEvaluator::ExtractFeatures"
    "LaneScanningEvaluator::ExtractFeatures" -->|"ExtractObstacleFeatures()"| "LaneScanningEvaluator::ExtractObstacleFeatures"
    "LaneScanningEvaluator::ExtractFeatures" -->|"ExtractStaticEnvFeatures()"| "LaneScanningEvaluator::ExtractStaticEnvFeatures"
    "LaneScanningEvaluator::ExtractFeatures" -->|"ExtractStringFeatures()"| "LaneScanningEvaluator::ExtractStringFeatures"
    "LaneScanningEvaluator::Evaluate" -->|"Forward pass"| "torch_lane_scanning_model_"
    "LaneScanningEvaluator::Evaluate" -->|"Generate trajectory"| "Obstacle"
```

Sources:
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h:31-116]()
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc:39-474]()

### Other Vehicle Evaluators

- **SemanticLSTMEvaluator**: Uses semantic map and LSTM models for trajectory prediction ([modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc]()).
- **JunctionMapEvaluator**: Uses semantic map features for junction exit prediction ([modules/prediction/evaluator/vehicle/junction_map_evaluator.cc]()).
- **LaneAggregatingEvaluator**: Aggregates multiple lane encodings for prediction ([modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc]()).
- **JointlyPredictionPlanningEvaluator**: Jointly considers prediction and planning ([modules/prediction/evaluator/vehicle/jointly_prediction_planning_evaluator.h]()).

Sources:
- [modules/prediction/evaluator/vehicle/semantic_lstm_evaluator.cc]()
- [modules/prediction/evaluator/vehicle/junction_map_evaluator.cc]()
- [modules/prediction/evaluator/vehicle/lane_aggregating_evaluator.cc]()

## Pedestrian Trajectory Evaluators

### PedestrianInteractionEvaluator

The `PedestrianInteractionEvaluator` predicts pedestrian trajectories by modeling both individual motion and social interactions using LSTM-based models.

- Uses multiple TorchScript modules:
  - Position embedding
  - Social embedding
  - LSTM
  - Prediction layer
- Maintains LSTM state per obstacle
- Generates short-term trajectories
- Updates LSTM state every 4 frames

```mermaid
%% Diagram: "PedestrianInteractionEvaluator" Data Flow and Code Entities
flowchart TD
    "PedestrianInteractionEvaluator::Evaluate"["PedestrianInteractionEvaluator::Evaluate"] -->|"ExtractFeatures()"| "PedestrianInteractionEvaluator::ExtractFeatures"
    "PedestrianInteractionEvaluator::Evaluate" -->|"GetSocialPooling()"| "PedestrianInteractionEvaluator::GetSocialPooling"
    "PedestrianInteractionEvaluator::Evaluate" -->|"Forward pass"| "torch_position_embedding_"
    "PedestrianInteractionEvaluator::Evaluate" -->|"Forward pass"| "torch_social_embedding_"
    "PedestrianInteractionEvaluator::Evaluate" -->|"Forward pass"| "torch_single_lstm_"
    "PedestrianInteractionEvaluator::Evaluate" -->|"Forward pass"| "torch_prediction_layer_"
    "PedestrianInteractionEvaluator::Evaluate" -->|"Update LSTM state"| "obstacle_id_lstm_state_map_"
    "PedestrianInteractionEvaluator::Evaluate" -->|"Generate trajectory"| "Obstacle"
```

Sources:
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h:40-94]()
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.cc:35-271]()

## Feature Extraction

All evaluators extract features to feed into their machine learning models. Feature extraction is typically divided into:

- **Obstacle Features**: Position, velocity, acceleration, heading, size, and history
- **Environment Features**: Lane geometry, junction exits, semantic map
- **Interaction Features**: Ego vehicle state, nearby obstacles, social pooling

```mermaid
%% Diagram: Feature Extraction Categories
flowchart TD
    subgraph "FeatureExtraction"
        "ObstacleFeatures"["Obstacle Features"] -->|"Position, Velocity, Acceleration, Heading, Size, History"| "ML Model"
        "EnvironmentFeatures"["Environment Features"] -->|"Lane, Junction, Map"| "ML Model"
        "InteractionFeatures"["Interaction Features"] -->|"Ego Vehicle, Nearby Obstacles, Social Pooling"| "ML Model"
    end
```

Feature vector dimensions vary by evaluator:

| Evaluator                  | Obstacle Features | Ego/Interaction | Environment Features         |
|----------------------------|-------------------|-----------------|-----------------------------|
| JunctionMLPEvaluator       | 4 + 2×5           | 4               | 12×8 (junction exits)       |
| CruiseMLPEvaluator         | 23 + 5×9          | 8               | 4×20 (lane features)        |
| LaneScanningEvaluator      | 20×(9+40)         | -               | 4×150 (lane features)       |

Sources:
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:208-286]()
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:177-409]()
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc:176-298]()

## Model Inference Implementation

Apollo's trajectory evaluators use PyTorch models exported as TorchScript for C++ inference. Models are loaded at evaluator initialization and used for forward passes during evaluation.

```mermaid
%% Diagram: Model Inference Pipeline in Evaluators
flowchart TD
    "FeatureVector"["Feature Vector"] -->|"Convert to torch::Tensor"| "Tensor"
    "Tensor" -->|"Forward pass"| "TorchScript Model"
    "TorchScript Model" -->|"Output tensor"| "Post-processing"
    "Post-processing" -->|"Assign probabilities/trajectories"| "Obstacle"
```

Implementation details:
- Models are loaded at startup (`LoadModel` or `LoadModels`)
- Input features are normalized as needed
- GPU acceleration is used if enabled (`FLAGS_use_cuda`)
- Models are "warmed up" to avoid slow first inference
- Output is typically probabilities or trajectory points

Sources:
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.cc:362-379]()
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.cc:536-570]()
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.cc:442-450]()

## Evaluator Selection and Configuration

The `EvaluatorManager` selects the appropriate evaluator for each obstacle based on:

- Obstacle type (vehicle, pedestrian, cyclist)
- Obstacle status (on lane, in junction, etc.)
- Priority (caution, normal)
- Configuration in `prediction_conf.pb.txt` and gflags

Configuration parameters include:
- Model file paths (TorchScript)
- Feature extraction settings
- Evaluation thresholds
- GPU usage (`FLAGS_use_cuda`)

```mermaid
%% Diagram: Evaluator Selection Logic (Code Entities)
flowchart TD
    "EvaluatorManager::Init"["EvaluatorManager::Init"] -->|"RegisterEvaluators()"| "EvaluatorManager"
    "EvaluatorManager::EvaluateObstacle"["EvaluatorManager::EvaluateObstacle"] -->|"GetEvaluator()"| "Evaluator"
    "prediction_conf.pb.txt"["prediction_conf.pb.txt"] -->|"Defines obstacle_conf"| "EvaluatorManager"
    "prediction_gflags.h"["prediction_gflags.h"] -->|"Defines gflags"| "EvaluatorManager"
```

Sources:
- [modules/prediction/evaluator/evaluator_manager.cc:100-202]()
- [modules/prediction/conf/prediction_conf.pb.txt]()
- [modules/prediction/common/prediction_gflags.h]()

## Evaluator Characteristics Table

| Evaluator                      | Target      | Scenario           | Output                        | Key Features                                 |
|------------------------------- |------------ |-------------------|-------------------------------|----------------------------------------------|
| JunctionMLPEvaluator           | Vehicles    | Intersections      | Junction exit probabilities   | 12-exit discretization, MLP, lane mapping    |
| CruiseMLPEvaluator             | Vehicles    | Lane following     | Lane sequence probabilities   | Separate go/cut-in models, lane features     |
| LaneScanningEvaluator          | Vehicles    | Lane-based roads   | Trajectory points             | Scans 100 forward, 50 backward lane points   |
| SemanticLSTMEvaluator          | Vehicles    | Complex scenes     | Trajectory with uncertainty   | Semantic map, LSTM                          |
| PedestrianInteractionEvaluator | Pedestrians | All scenarios      | Short-term trajectory         | LSTM, social pooling                        |
| LaneAggregatingEvaluator       | Vehicles    | Multi-lane scenes  | Lane probabilities            | Aggregates lane encodings                   |
| JunctionMapEvaluator           | Vehicles    | Intersections      | Junction exit probabilities   | Semantic map input                          |
| MLPEvaluator                   | Vehicles    | Basic scenarios    | Lane sequence probabilities   | Simpler feature set                         |
| CyclistKeepLaneEvaluator       | Cyclists    | Lane-following     | Lane sequence probabilities   | Specialized for cyclists                    |

Sources:
- [modules/prediction/evaluator/vehicle/junction_mlp_evaluator.h:31-113]()
- [modules/prediction/evaluator/vehicle/cruise_mlp_evaluator.h:32-120]()
- [modules/prediction/evaluator/pedestrian/pedestrian_interaction_evaluator.h:40-94]()
- [modules/prediction/evaluator/vehicle/lane_scanning_evaluator.h:31-116]()

## Conclusion

Trajectory Evaluators are a critical component of Apollo's prediction system, using machine learning models to assess the probable future paths of obstacles. Different evaluators specialize in different road users and scenarios, with a common pattern of feature extraction, model inference, and probability assignment. The evaluator outputs are then used by the prediction system to generate final trajectory predictions, which are subsequently used by the planning system to make safe and efficient driving decisions.

---

# Page: Obstacle Prioritization

# Obstacle Prioritization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/prediction/common/environment_features.cc](modules/prediction/common/environment_features.cc)
- [modules/prediction/common/environment_features.h](modules/prediction/common/environment_features.h)
- [modules/prediction/common/environment_features_test.cc](modules/prediction/common/environment_features_test.cc)
- [modules/prediction/common/prediction_map.cc](modules/prediction/common/prediction_map.cc)
- [modules/prediction/common/prediction_map.h](modules/prediction/common/prediction_map.h)
- [modules/prediction/common/road_graph.cc](modules/prediction/common/road_graph.cc)
- [modules/prediction/common/road_graph.h](modules/prediction/common/road_graph.h)
- [modules/prediction/container/adc_trajectory/adc_trajectory_container.cc](modules/prediction/container/adc_trajectory/adc_trajectory_container.cc)
- [modules/prediction/container/adc_trajectory/adc_trajectory_container.h](modules/prediction/container/adc_trajectory/adc_trajectory_container.h)
- [modules/prediction/container/obstacles/obstacle_clusters.cc](modules/prediction/container/obstacles/obstacle_clusters.cc)
- [modules/prediction/container/obstacles/obstacle_clusters.h](modules/prediction/container/obstacles/obstacle_clusters.h)
- [modules/prediction/container/obstacles/obstacle_clusters_test.cc](modules/prediction/container/obstacles/obstacle_clusters_test.cc)
- [modules/prediction/network/net_layer.cc](modules/prediction/network/net_layer.cc)
- [modules/prediction/network/net_layer.h](modules/prediction/network/net_layer.h)
- [modules/prediction/network/net_util.cc](modules/prediction/network/net_util.cc)
- [modules/prediction/network/net_util.h](modules/prediction/network/net_util.h)
- [modules/prediction/network/rnn_model/rnn_model.h](modules/prediction/network/rnn_model/rnn_model.h)
- [modules/prediction/predictor/extrapolation/extrapolation_predictor.cc](modules/prediction/predictor/extrapolation/extrapolation_predictor.cc)
- [modules/prediction/predictor/extrapolation/extrapolation_predictor.h](modules/prediction/predictor/extrapolation/extrapolation_predictor.h)
- [modules/prediction/proto/network_layers.proto](modules/prediction/proto/network_layers.proto)
- [modules/prediction/proto/network_model.proto](modules/prediction/proto/network_model.proto)
- [modules/prediction/scenario/feature_extractor/feature_extractor.cc](modules/prediction/scenario/feature_extractor/feature_extractor.cc)
- [modules/prediction/scenario/feature_extractor/feature_extractor.h](modules/prediction/scenario/feature_extractor/feature_extractor.h)
- [modules/prediction/scenario/feature_extractor/feature_extractor_test.cc](modules/prediction/scenario/feature_extractor/feature_extractor_test.cc)
- [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc](modules/prediction/scenario/prioritization/obstacles_prioritizer.cc)
- [modules/prediction/scenario/prioritization/obstacles_prioritizer.h](modules/prediction/scenario/prioritization/obstacles_prioritizer.h)

</details>



## Purpose and Scope

The Obstacle Prioritization system is a component within Apollo's prediction module that determines the relevance and threat level of detected obstacles relative to the autonomous vehicle (ADC). This system assigns priority levels to obstacles to optimize computational resources and focus prediction algorithms on the most critical objects in the driving environment.

This document covers the priority assignment algorithms, threat assessment criteria, and integration with the broader prediction pipeline. For information about obstacle detection and tracking, see [Obstacle Management](#4.1). For trajectory prediction algorithms that consume prioritized obstacles, see [Trajectory Evaluators](#4.2).

## System Overview

The obstacle prioritization system operates as a filter and classifier within the prediction pipeline, processing obstacles from perception and assigning them priority levels based on spatial relationship to the ego vehicle, driving context, and potential threat assessment.

```mermaid
graph TB
    subgraph "Input Sources"
        OBSTACLES["ObstaclesContainer<br/>Perception obstacles"]
        EGO_TRAJ["ADCTrajectoryContainer<br/>Ego vehicle trajectory"]
        POSE["PoseContainer<br/>Ego vehicle pose"]
        STORY["StoryTellingContainer<br/>Driving scenario context"]
    end
    
    subgraph "ObstaclesPrioritizer"
        IGNORE_LEVEL["AssignIgnoreLevel()<br/>Initial filtering"]
        CAUTION_LEVEL["AssignCautionLevel()<br/>Threat assessment"]
        
        subgraph "Priority Assignment Methods"
            JUNCTION["AssignCautionLevelInJunction()"]
            KEEP_LANE["AssignCautionLevelCruiseKeepLane()"]
            CHANGE_LANE["AssignCautionLevelCruiseChangeLane()"]
            REF_LINE["AssignCautionLevelByEgoReferenceLine()"]
            PEDESTRIAN["AssignCautionLevelPedestrianByEgoReferenceLine()"]
            RANKING["RankingCautionLevelObstacles()"]
        end
    end
    
    subgraph "Output"
        PRIORITIZED["Prioritized Obstacles<br/>IGNORE/NORMAL/CAUTION"]
    end
    
    OBSTACLES --> IGNORE_LEVEL
    EGO_TRAJ --> IGNORE_LEVEL
    POSE --> IGNORE_LEVEL
    STORY --> CAUTION_LEVEL
    
    IGNORE_LEVEL --> CAUTION_LEVEL
    CAUTION_LEVEL --> JUNCTION
    CAUTION_LEVEL --> KEEP_LANE
    CAUTION_LEVEL --> CHANGE_LANE
    CAUTION_LEVEL --> REF_LINE
    CAUTION_LEVEL --> PEDESTRIAN
    CAUTION_LEVEL --> RANKING
    
    JUNCTION --> PRIORITIZED
    KEEP_LANE --> PRIORITIZED
    CHANGE_LANE --> PRIORITIZED
    REF_LINE --> PRIORITIZED
    PEDESTRIAN --> PRIORITIZED
    RANKING --> PRIORITIZED
```

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:91-209](), [modules/prediction/scenario/prioritization/obstacles_prioritizer.h:34-98]()

## Priority Levels and Assignment Logic

The system assigns three priority levels to obstacles through a two-stage process:

| Priority Level | Description | Assignment Criteria |
|----------------|-------------|-------------------|
| `IGNORE` | Obstacles irrelevant to ego vehicle | Outside scan area, not on lanes, far from junctions |
| `NORMAL` | Standard priority obstacles | Default for considered obstacles |
| `CAUTION` | High-priority obstacles requiring immediate attention | Close to ego, on reference line, in junction |

### Ignore Level Assignment

The initial filtering stage determines which obstacles can be safely ignored based on spatial and contextual criteria:

```mermaid
graph TD
    START["AssignIgnoreLevel()"]
    GET_EGO["Get ego vehicle pose<br/>ego_x, ego_y, ego_theta"]
    BUILD_SCAN["Build rectangular scan area<br/>Box2d scan_box"]
    
    subgraph "For each obstacle"
        CHECK_SCAN["In scan area?<br/>scan_box.IsPointIn()"]
        CHECK_LANE["On lane?<br/>obstacle_ptr->IsOnLane()"]
        CHECK_JUNCTION["Near junction?<br/>obstacle_ptr->IsNearJunction()"]
        CHECK_PED["Pedestrian-like in front<br/>near lanes?"]
        
        NEED_CONSIDER{"need_consider = <br/>is_in_scan_area OR<br/>is_on_lane OR<br/>is_near_junction OR<br/>is_pedestrian_like_in_front_near_lanes"}
        
        SET_IGNORE["Set priority to IGNORE"]
        SET_NORMAL["Set priority to NORMAL"]
    end
    
    START --> GET_EGO
    GET_EGO --> BUILD_SCAN
    BUILD_SCAN --> CHECK_SCAN
    CHECK_SCAN --> CHECK_LANE
    CHECK_LANE --> CHECK_JUNCTION
    CHECK_JUNCTION --> CHECK_PED
    CHECK_PED --> NEED_CONSIDER
    NEED_CONSIDER -->|false| SET_IGNORE
    NEED_CONSIDER -->|true| SET_NORMAL
```

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:95-170]()

### Caution Level Assignment

The second stage elevates obstacles to `CAUTION` priority based on threat assessment across multiple driving scenarios:

```mermaid
graph TB
    START["AssignCautionLevel()"]
    CHECK_JUNCTION["Check if near junction<br/>ADCDistanceToJunction() < threshold"]
    
    subgraph "Caution Assignment Methods"
        JUNCTION_CAUTION["AssignCautionLevelInJunction()<br/>Obstacles in same junction"]
        KEEP_LANE_CAUTION["AssignCautionLevelCruiseKeepLane()<br/>Nearest front obstacle per lane sequence"]
        CHANGE_LANE_CAUTION["AssignCautionLevelCruiseChangeLane()<br/>Front/back obstacles on target lanes"]
        REF_LINE_CAUTION["AssignCautionLevelByEgoReferenceLine()<br/>Obstacles on ego reference line"]
        PED_REF_CAUTION["AssignCautionLevelPedestrianByEgoReferenceLine()<br/>Pedestrians crossing reference line"]
        PED_FRONT_CAUTION["AssignCautionLevelPedestrianInFront()<br/>All pedestrians ahead of ego"]
        RANKING_CAUTION["RankingCautionLevelObstacles()<br/>Limit caution obstacles by distance"]
    end
    
    START --> CHECK_JUNCTION
    CHECK_JUNCTION -->|true| JUNCTION_CAUTION
    CHECK_JUNCTION --> KEEP_LANE_CAUTION
    KEEP_LANE_CAUTION --> CHANGE_LANE_CAUTION
    CHANGE_LANE_CAUTION --> REF_LINE_CAUTION
    REF_LINE_CAUTION --> PED_REF_CAUTION
    PED_REF_CAUTION --> PED_FRONT_CAUTION
    PED_FRONT_CAUTION --> RANKING_CAUTION
```

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:172-209]()

## Key Components and Algorithms

### Spatial Filtering with Scan Area

The system constructs a rectangular scan area around the ego vehicle to perform initial spatial filtering:

```cpp
Box2d scan_box({ego_x + FLAGS_scan_length / 2.0 * std::cos(ego_theta),
                ego_y + FLAGS_scan_length / 2.0 * std::sin(ego_theta)},
               ego_theta, FLAGS_scan_length, FLAGS_scan_width);
```

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:118-120]()

### Lane Sequence Analysis

The prioritizer analyzes obstacles relative to lane sequences using helper functions to find the nearest obstacles:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `NearestFrontObstacleIdOnLaneSequence()` | Find closest obstacle ahead on lane | Obstacle ID or invalid |
| `NearestBackwardObstacleIdOnLaneSequence()` | Find closest obstacle behind on lane | Obstacle ID or invalid |
| `IsLaneSequenceInReferenceLine()` | Check if lane sequence overlaps ego trajectory | Boolean |

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:45-87]()

### Junction-Based Prioritization

When the ego vehicle approaches a junction, the system identifies obstacles within the same junction polygon and assigns caution priority if they're within a distance threshold:

```mermaid
graph LR
    JUNCTION_CHECK["Check if obstacle<br/>IsInJunction(junction_id)"]
    DISTANCE_CHECK["Check distance to ego<br/>SetCautionIfCloseToEgo()"]
    SET_CAUTION["Set CAUTION priority<br/>obstacle_ptr->SetCaution()"]
    
    JUNCTION_CHECK -->|true| DISTANCE_CHECK
    DISTANCE_CHECK -->|distance < threshold| SET_CAUTION
```

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:211-228]()

### Reference Line Integration

The system integrates with the ADC trajectory container to identify obstacles on or near the ego vehicle's planned reference line:

```mermaid
graph TD
    GET_LANES["Get ADC target lane sequence<br/>adc_trajectory_container->GetADCTargetLaneIDSequence()"]
    FIND_EGO_LANE["Find ego vehicle lane position<br/>PredictionMap::GetProjection()"]
    
    subgraph "For each reference lane"
        CHECK_MERGE["AssignCautionByMerge()<br/>Check merge scenarios"]
        CHECK_OVERLAP["AssignCautionByOverlap()<br/>Check lane overlaps"]
        SET_BACKWARD["SetCautionBackward()<br/>Search predecessor lanes"]
    end
    
    GET_LANES --> FIND_EGO_LANE
    FIND_EGO_LANE --> CHECK_MERGE
    CHECK_MERGE --> CHECK_OVERLAP
    CHECK_OVERLAP --> SET_BACKWARD
```

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:299-375]()

## Integration with Prediction Pipeline

The obstacle prioritization system serves as a critical component in the prediction module's data flow:

```mermaid
graph LR
    subgraph "Container Management"
        CONTAINER_MGR["ContainerManager"]
        OBSTACLES_CONTAINER["ObstaclesContainer"]
        ADC_CONTAINER["ADCTrajectoryContainer"]
        POSE_CONTAINER["PoseContainer"]
        STORY_CONTAINER["StoryTellingContainer"]
    end
    
    subgraph "Prioritization Core"
        PRIORITIZER["ObstaclesPrioritizer"]
        IGNORE_ASSIGN["AssignIgnoreLevel()"]
        CAUTION_ASSIGN["AssignCautionLevel()"]
    end
    
    subgraph "Map Services"
        PREDICTION_MAP["PredictionMap"]
        LANE_INFO["LaneInfo queries"]
        JUNCTION_INFO["JunctionInfo queries"]
    end
    
    CONTAINER_MGR --> PRIORITIZER
    OBSTACLES_CONTAINER --> IGNORE_ASSIGN
    ADC_CONTAINER --> CAUTION_ASSIGN
    POSE_CONTAINER --> IGNORE_ASSIGN
    STORY_CONTAINER --> CAUTION_ASSIGN
    
    PRIORITIZER --> PREDICTION_MAP
    PREDICTION_MAP --> LANE_INFO
    PREDICTION_MAP --> JUNCTION_INFO
    
    CAUTION_ASSIGN --> OBSTACLES_CONTAINER
```

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:91-98](), [modules/prediction/scenario/prioritization/obstacles_prioritizer.h:91-97]()

### Configuration Parameters

The system behavior is controlled by several configuration flags:

| Parameter | Purpose | Usage |
|-----------|---------|-------|
| `FLAGS_scan_length` | Scan area length | Spatial filtering |
| `FLAGS_scan_width` | Scan area width | Spatial filtering |  
| `FLAGS_caution_distance_threshold` | Distance for caution assignment | Threat assessment |
| `FLAGS_caution_search_distance_ahead` | Forward search distance | Lane sequence analysis |
| `FLAGS_caution_search_distance_backward` | Backward search distance | Lane sequence analysis |
| `FLAGS_caution_obs_max_nums` | Maximum caution obstacles | Resource management |

**Sources:** [modules/prediction/scenario/prioritization/obstacles_prioritizer.cc:62,78,194,224,371,495]()

The prioritized obstacles are then consumed by downstream prediction algorithms, with `CAUTION` level obstacles receiving more sophisticated trajectory prediction models while `IGNORE` level obstacles are filtered out of further processing.

---

# Page: Semantic Map

# Semantic Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/map/relative_map/proto/BUILD](modules/map/relative_map/proto/BUILD)
- [modules/prediction/common/feature_output.cc](modules/prediction/common/feature_output.cc)
- [modules/prediction/common/feature_output.h](modules/prediction/common/feature_output.h)
- [modules/prediction/common/prediction_system_gflags.cc](modules/prediction/common/prediction_system_gflags.cc)
- [modules/prediction/common/prediction_system_gflags.h](modules/prediction/common/prediction_system_gflags.h)
- [modules/prediction/common/prediction_thread_pool.cc](modules/prediction/common/prediction_thread_pool.cc)
- [modules/prediction/common/prediction_thread_pool.h](modules/prediction/common/prediction_thread_pool.h)
- [modules/prediction/common/prediction_thread_pool_test.cc](modules/prediction/common/prediction_thread_pool_test.cc)
- [modules/prediction/common/semantic_map.cc](modules/prediction/common/semantic_map.cc)
- [modules/prediction/common/semantic_map.h](modules/prediction/common/semantic_map.h)
- [modules/prediction/conf/prediction.conf](modules/prediction/conf/prediction.conf)
- [modules/prediction/data/vectornet_vehicle_cpu_model.pt](modules/prediction/data/vectornet_vehicle_cpu_model.pt)
- [modules/prediction/data/vectornet_vehicle_model.pt](modules/prediction/data/vectornet_vehicle_model.pt)
- [modules/prediction/evaluator/vehicle/vectornet_evaluator.cc](modules/prediction/evaluator/vehicle/vectornet_evaluator.cc)
- [modules/prediction/evaluator/vehicle/vectornet_evaluator.h](modules/prediction/evaluator/vehicle/vectornet_evaluator.h)
- [modules/prediction/pipeline/vector_net.cc](modules/prediction/pipeline/vector_net.cc)
- [modules/prediction/pipeline/vector_net.h](modules/prediction/pipeline/vector_net.h)
- [modules/prediction/pipeline/vector_net_feature.cc](modules/prediction/pipeline/vector_net_feature.cc)
- [modules/prediction/proto/BUILD](modules/prediction/proto/BUILD)
- [modules/prediction/proto/offline_features.proto](modules/prediction/proto/offline_features.proto)
- [modules/prediction/proto/vector_net.proto](modules/prediction/proto/vector_net.proto)
- [modules/tools/prediction/data_pipelines/scripts/vector_net.sh](modules/tools/prediction/data_pipelines/scripts/vector_net.sh)

</details>



The Semantic Map is a core subsystem in Apollo's Prediction module. It generates a semantic, top-down representation of the driving environment by combining static HD map data (roads, lanes, junctions, crosswalks) with dynamic obstacle and ego vehicle information. This representation is used for both feature extraction for machine learning-based trajectory prediction and for visualization/debugging.

## System Overview and Code Structure

The Semantic Map is implemented primarily in the `SemanticMap` class, which is responsible for:

- Rendering static map elements (roads, lanes, junctions, crosswalks) into a base image.
- Overlaying dynamic elements (obstacle histories, ego vehicle trajectory) onto the current frame.
- Providing cropped, obstacle-centric semantic map images for use by prediction models (e.g., VectorNet).
- Supporting visualization for debugging and demonstration.

### Diagram: Semantic Map System and Code Entities

```mermaid
flowchart TD
    "SemanticMap"["SemanticMap (modules/prediction/common/semantic_map.h)"]
    "DrawBaseMap()"["DrawBaseMap()"]
    "DrawRoads()"["DrawRoads()"]
    "DrawLanes()"["DrawLanes()"]
    "DrawJunctions()"["DrawJunctions()"]
    "DrawCrosswalks()"["DrawCrosswalks()"]
    "DrawHistory()"["DrawHistory()"]
    "DrawADCTrajectory()"["DrawADCTrajectory()"]
    "CropArea()"["CropArea()"]
    "CropByHistory()"["CropByHistory()"]
    "GetMapById()"["GetMapById()"]

    "SemanticMap" --> "DrawBaseMap()"
    "DrawBaseMap()" --> "DrawRoads()"
    "DrawBaseMap()" --> "DrawLanes()"
    "DrawBaseMap()" --> "DrawJunctions()"
    "DrawBaseMap()" --> "DrawCrosswalks()"
    "SemanticMap" --> "DrawHistory()"
    "SemanticMap" --> "DrawADCTrajectory()"
    "SemanticMap" --> "CropArea()"
    "SemanticMap" --> "CropByHistory()"
    "SemanticMap" --> "GetMapById()"
```

Sources:
- [modules/prediction/common/semantic_map.h:34-119]()
- [modules/prediction/common/semantic_map.cc:57-62]()

## Key Components and Data Structures

The Semantic Map uses OpenCV matrices and several internal data structures to represent the environment:

| Data Member | Description |
|-------------|-------------|
| `cv::Mat base_img_` | Static base image with roads, lanes, junctions, crosswalks |
| `cv::Mat curr_img_` | Current frame image with dynamic overlays |
| `double base_x_, base_y_` | Origin of the base image in world coordinates |
| `double curr_base_x_, curr_base_y_` | Origin of the current image in world coordinates |
| `std::unordered_map<int, ObstacleHistory> obstacle_id_history_map_` | Obstacle histories for drawing and cropping |
| `Feature ego_feature_` | Latest ego vehicle feature for centering and orientation |

### Diagram: SemanticMap Class and Related Data Structures

```mermaid
classDiagram
    class "SemanticMap" {
        - cv::Mat base_img_
        - cv::Mat curr_img_
        - double base_x_
        - double base_y_
        - double curr_base_x_
        - double curr_base_y_
        - unordered_map<int, ObstacleHistory> obstacle_id_history_map_
        - Feature ego_feature_
        + Init()
        + RunCurrFrame(obstacle_id_history_map)
        + GetMapById(obstacle_id, feature_map)
        - DrawBaseMap(x, y, base_x, base_y)
        - DrawBaseMapThread()
        - DrawRoads(center_point, base_x, base_y, color)
        - DrawJunctions(center_point, base_x, base_y, color)
        - DrawCrosswalks(center_point, base_x, base_y, color)
        - DrawLanes(center_point, base_x, base_y, color)
        - DrawHistory(history, color, base_x, base_y, img)
        - DrawADCTrajectory(color, base_x, base_y, img)
        - DrawRect(feature, color, base_x, base_y, img)
        - DrawPoly(feature, color, base_x, base_y, img)
        - CropArea(input_img, center_point, heading)
        - CropByHistory(history, color, base_x, base_y)
    }
    class "ObstacleHistory" {
        + repeated Feature feature
    }
    class "Feature" {
        + Position position
        + double theta
        + double length
        + double width
        + repeated TrajectoryPoint adc_trajectory_point
        + repeated PolygonPoint polygon_point
    }
    "SemanticMap" --> "ObstacleHistory" : uses
    "ObstacleHistory" --> "Feature" : contains
```

Sources:
- [modules/prediction/common/semantic_map.h:96-114]()
- [modules/prediction/common/semantic_map.cc:57-62]()

## Operating Process

The Semantic Map operates in the following sequence:

1. **Initialization**: Prepares image buffers and clears state.
2. **Base Map Generation**: Draws static map elements (roads, lanes, junctions, crosswalks) into `base_img_`.
3. **Current Frame Processing**: Overlays dynamic elements (obstacle histories, ego trajectory) onto `curr_img_`.
4. **Feature Extraction**: Crops and returns semantic map images centered on specific obstacles for use by prediction models.

### Initialization and Base Map Generation

- The `Init()` method sets up a blank 2000x2000 pixel image and clears obstacle history.
- On ARM64 platforms, a specialized affine transformer is initialized for efficient image rotation.

Static map elements are drawn using:

- `DrawRoads()`
- `DrawLanes()`
- `DrawJunctions()`
- `DrawCrosswalks()`

These are called from `DrawBaseMap()`.

**Sources:**
- [modules/prediction/common/semantic_map.cc:59-65]()
- [modules/prediction/common/semantic_map.cc:119-127]()

### Current Frame Processing

The `RunCurrFrame()` method is called each frame with the latest obstacle histories. It:

- Updates the ego vehicle's feature and recenters the map.
- Optionally draws the base map asynchronously (if `enable_async_draw_base_image` is set).
- Overlays the ego vehicle's trajectory (`DrawADCTrajectory()`) if enabled.
- Draws the history of all tracked obstacles (`DrawHistory()`).
- Optionally displays the semantic map in a window for debugging.

#### Diagram: Semantic Map Frame Update Sequence

```mermaid
sequenceDiagram
    participant "PredictionComponent"
    participant "SemanticMap"
    participant "HDMap"
    "PredictionComponent"->>"SemanticMap": RunCurrFrame(obstacle_id_history_map)
    alt "enable_async_draw_base_image"
        "SemanticMap"->>"SemanticMap": Copy base_img_ to curr_img_
        "SemanticMap"->>"SemanticMap": Launch DrawBaseMapThread()
    else
        "SemanticMap"->>"SemanticMap": Calculate center coordinates
        "SemanticMap"->>"HDMap": Query map data
        "SemanticMap"->>"SemanticMap": DrawBaseMap()
        "SemanticMap"->>"SemanticMap": Copy base_img_ to curr_img_
    end
    alt "enable_draw_adc_trajectory"
        "SemanticMap"->>"SemanticMap": DrawADCTrajectory()
    end
    loop "for each obstacle"
        "SemanticMap"->>"SemanticMap": DrawHistory()
    end
    "SemanticMap"->>"SemanticMap": Update obstacle_id_history_map_
    alt "img_show_semantic_map"
        "SemanticMap"->>"SemanticMap": GetMapById(ego_vehicle_id)
        "SemanticMap"->>"SemanticMap": Display visualization
    end
```

Sources:
- [modules/prediction/common/semantic_map.cc:67-117]()
- [modules/prediction/common/prediction_system_gflags.cc:64-65]()

### Feature Extraction for Prediction

The `GetMapById()` method provides a cropped, obstacle-centric semantic map image for a given obstacle ID. The process:

1. Looks up the obstacle's history.
2. Validates the history is within the current map region.
3. Crops and rotates the map around the obstacle's position and heading using `CropByHistory()` and `CropArea()`.
4. Returns a 224x224 pixel image suitable for input to neural network models.

**Sources:**
- [modules/prediction/common/semantic_map.cc:396-412]()
- [modules/prediction/common/semantic_map.cc:367-383]()

## Integration with the Prediction System

The Semantic Map is used by the Prediction system as a feature provider for neural network-based evaluators, most notably the `VectornetEvaluator`. It is also used for visualization and debugging.

### Diagram: Prediction System Integration with SemanticMap

```mermaid
flowchart TD
    "PredictionComponent"["PredictionComponent"]
    "ObstaclesContainer"["ObstaclesContainer"]
    "SemanticMap"["SemanticMap"]
    "VectornetEvaluator"["VectornetEvaluator"]
    "HDMap"["HDMap"]
    "PerceptionObstacles"["PerceptionObstacles"]

    "PredictionComponent" --> "SemanticMap"
    "PredictionComponent" --> "ObstaclesContainer"
    "HDMap" --> "SemanticMap"
    "PerceptionObstacles" --> "ObstaclesContainer"
    "SemanticMap" -.-> "VectornetEvaluator"
    "ObstaclesContainer" --> "VectornetEvaluator"
    "VectornetEvaluator" --> "PredictionResults"
```

- `VectornetEvaluator` calls `SemanticMap::GetMapById()` to obtain semantic map images for each obstacle.
- The semantic map images are used as input features for the neural network model.
- The same images can be visualized for debugging.

**Sources:**
- [modules/prediction/evaluator/vehicle/vectornet_evaluator.cc:191-387]()
- [modules/prediction/pipeline/vector_net.cc:104-115]()

## Configuration Options

The behavior of the Semantic Map can be controlled via several configuration flags:

| Flag | Description | Default |
|------|-------------|---------|
| `enable_async_draw_base_image` | Draw base image in a separate thread | true |
| `img_show_semantic_map` | Show semantic map visualization window | false |
| `base_image_half_range` | Half range of the base image (meters) | 100 |
| `enable_draw_adc_trajectory` | Draw ego vehicle trajectory | false |
| `ego_vehicle_id` | ID of the ego vehicle | 0 |

**Sources:**
- [modules/prediction/common/prediction_system_gflags.cc:64-66]()
- [modules/prediction/conf/prediction.conf:1-23]()

## Example Output

The Semantic Map produces a top-down, bird's-eye view image of the environment centered on the ego vehicle. The image encodes:

- Roads: polygons
- Lanes: boundaries and centerlines
- Junctions: polygons
- Crosswalks: polygons
- Obstacles: polygons (with fading for history)
- Ego vehicle: rectangle
- Ego trajectory: polyline (if enabled)

For feature extraction, the image is cropped to 224x224 pixels around the obstacle of interest, aligned with its heading.

**Sources:**
- [modules/prediction/common/semantic_map.cc:270-291]()
- [modules/prediction/common/semantic_map.cc:335-365]()
- [modules/prediction/common/semantic_map.cc:379-382]()

## Performance Considerations

Key performance features of the Semantic Map:

- **Asynchronous Drawing**: The base map can be drawn in a background thread to avoid blocking frame updates.
- **Selective Drawing**: Dynamic elements (e.g., ego trajectory) are only drawn if enabled.
- **Platform-Specific Optimizations**: ARM64 platforms use a custom affine transformer for efficient image rotation.
- **Region Cropping**: Only the relevant region around each obstacle is processed for feature extraction, reducing computation.

**Sources:**
- [modules/prediction/common/semantic_map.cc:67-92]()
- [modules/prediction/common/semantic_map.cc:371-377]()

## Conclusion

The Semantic Map is a versatile component in Apollo's Prediction system that bridges the gap between raw sensor data/HD Map information and high-level prediction models. By providing a visual and semantic representation of the environment, it enables both human-readable debugging information and machine-readable features for neural network models like VectorNet.

Through its integration with other Prediction components, particularly the VectornetEvaluator, the Semantic Map contributes to Apollo's ability to predict the trajectories of surrounding obstacles accurately, which is essential for safe autonomous driving.

---

# Page: Planning System

# Planning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cyber/conf/example_sched_choreography.conf](cyber/conf/example_sched_choreography.conf)
- [cyber/conf/example_sched_classic.conf](cyber/conf/example_sched_classic.conf)
- [modules/planning/scenarios/lane_follow/BUILD](modules/planning/scenarios/lane_follow/BUILD)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc](modules/planning/scenarios/lane_follow/lane_follow_scenario.cc)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario.h](modules/planning/scenarios/lane_follow/lane_follow_scenario.h)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc](modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc)

</details>



## Purpose and Scope

The Planning System is responsible for generating safe and feasible trajectories for autonomous vehicle navigation. It processes environmental context from the Prediction System and vehicle state information to produce path and speed profiles that the Control System can execute. The planning system operates through a scenario-based architecture, dynamically selecting appropriate planning strategies based on current driving conditions.

For information about trajectory prediction and obstacle behavior forecasting, see [Prediction System](#4). For vehicle control implementation details, see [Control System](#6).

## System Architecture

The Planning System operates as a central component in Apollo's autonomous driving pipeline, receiving inputs from multiple sources and coordinating with downstream control systems.

### Planning System Overview

```mermaid
graph TB
    subgraph "Input Sources"
        PRED["Prediction System<br/>Obstacle trajectories<br/>Behavior forecasts"]
        LOC["Localization<br/>Vehicle state<br/>Position data"]
        MAP["HD Map<br/>Lane geometry<br/>Traffic rules"]
    end
    
    subgraph "Planning Core"
        FRAME["Frame<br/>Current context<br/>Environment state"]
        SCENARIO_MGR["Scenario Manager<br/>LaneFollowScenario<br/>Scenario selection"]
        REF_LINE["Reference Line Info<br/>Lane geometry<br/>Drivable boundaries"]
    end
    
    subgraph "Decision Components"
        PATH_BOUNDS["Path Bounds Decider<br/>Drivable area<br/>Obstacle constraints"]
        SPEED_BOUNDS["Speed Bounds Decider<br/>Speed limits<br/>ST boundaries"]
        TRAJECTORY_GEN["Trajectory Generation<br/>Path planning<br/>Speed profiling"]
    end
    
    subgraph "Output"
        CONTROL_CMD["Control Commands<br/>Path points<br/>Speed profiles"]
    end
    
    PRED --> FRAME
    LOC --> FRAME
    MAP --> REF_LINE
    
    FRAME --> SCENARIO_MGR
    REF_LINE --> SCENARIO_MGR
    
    SCENARIO_MGR --> PATH_BOUNDS
    PATH_BOUNDS --> SPEED_BOUNDS
    SPEED_BOUNDS --> TRAJECTORY_GEN
    
    TRAJECTORY_GEN --> CONTROL_CMD
```

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:30-35](), [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc:29-41]()

## Core Components

### Frame Management

The `Frame` class serves as the central data structure that aggregates all relevant information for a single planning cycle, including vehicle state, environmental context, and reference line information.

### Scenario-Based Planning

The planning system uses a scenario-based architecture where different planning strategies are applied based on current driving conditions. The `Scenario` base class provides the interface for scenario implementations.

### Scenario Manager Implementation

```mermaid
graph TB
    subgraph "Scenario Framework"
        SCENARIO_BASE["Scenario (Base Class)<br/>planning_interface_base"]
        LANE_FOLLOW["LaneFollowScenario<br/>modules/planning/scenarios/lane_follow"]
        OTHER_SCENARIOS["Other Scenarios<br/>Side pass, Park and go"]
    end
    
    subgraph "Scenario Selection Logic"
        TRANSFERABLE["IsTransferable()<br/>Scenario transition logic<br/>Planning command validation"]
        CONTEXT["ScenarioContext<br/>State management<br/>Configuration data"]
    end
    
    subgraph "Plugin System"
        PLUGIN_MGR["CYBER_PLUGIN_MANAGER<br/>Dynamic loading<br/>Scenario registration"]
        FACTORY["Scenario Factory<br/>Runtime instantiation"]
    end
    
    SCENARIO_BASE --> LANE_FOLLOW
    SCENARIO_BASE --> OTHER_SCENARIOS
    
    LANE_FOLLOW --> TRANSFERABLE
    TRANSFERABLE --> CONTEXT
    
    PLUGIN_MGR --> FACTORY
    FACTORY --> LANE_FOLLOW
```

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:40-49](), [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:51-52]()

## Lane Follow Scenario

The `LaneFollowScenario` class represents the most common driving scenario where the vehicle follows lane markings and maintains proper lane positioning.

### Scenario Transferability Logic

The scenario system uses transferability logic to determine when to switch between different planning scenarios:

```mermaid
graph LR
    subgraph "Transfer Conditions"
        CMD_CHECK["Planning Command Check<br/>lane_follow_command()"]
        REF_LINE_CHECK["Reference Line Validation<br/>reference_line_info().empty()"]
        SCENARIO_CHECK["Previous Scenario<br/>other_scenario == nullptr"]
    end
    
    subgraph "LaneFollowScenario::IsTransferable()"
        VALIDATION["Validation Logic<br/>All conditions must pass"]
        RESULT["Transfer Decision<br/>true/false"]
    end
    
    CMD_CHECK --> VALIDATION
    REF_LINE_CHECK --> VALIDATION
    SCENARIO_CHECK --> VALIDATION
    VALIDATION --> RESULT
```

The `IsTransferable` method in `LaneFollowScenario` implements specific logic for determining when the lane follow scenario should be active:

- Validates presence of `lane_follow_command` in the planning command
- Ensures reference line information is available 
- Allows transfer from any previous scenario when conditions are met

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc:29-41]()

### Plugin Architecture Integration

The planning system leverages Apollo's plugin architecture for dynamic scenario loading:

```mermaid
graph TB
    subgraph "Build System"
        APOLLO_PLUGIN["apollo_plugin<br/>liblane_follow_scenario.so"]
        BUILD_DEPS["Build Dependencies<br/>planning_interface_base<br/>common utilities"]
    end
    
    subgraph "Runtime Loading"
        CYBER_PLUGIN["CYBER_PLUGIN_MANAGER_REGISTER_PLUGIN<br/>LaneFollowScenario registration"]
        SCENARIO_FACTORY["Scenario Factory<br/>Dynamic instantiation"]
    end
    
    subgraph "Core Dependencies"
        FRAME_DEP["Frame & ReferenceLineInfo<br/>pnc_point.pb.h<br/>planning.pb.h"]
        STATUS["Common Status<br/>Error handling"]
    end
    
    APOLLO_PLUGIN --> CYBER_PLUGIN
    CYBER_PLUGIN --> SCENARIO_FACTORY
    BUILD_DEPS --> FRAME_DEP
    FRAME_DEP --> STATUS
```

Sources: [modules/planning/scenarios/lane_follow/BUILD:15-40](), [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:51-52]()

## Integration with Cyber RT Framework

The Planning System integrates with Cyber RT's scheduling system to ensure real-time performance and proper task prioritization.

### Scheduler Configuration for Planning Tasks

```mermaid
graph TB
    subgraph "Classic Scheduler Policy"
        CLASSIC_GROUPS["Task Groups<br/>group1, group2"]
        PROCESSOR_CONFIG["Processor Configuration<br/>SCHED_OTHER, SCHED_FIFO<br/>CPU affinity settings"]
        TASK_PRIO["Task Priorities<br/>0-3 priority levels"]
    end
    
    subgraph "Choreography Scheduler Policy"
        CHOREO_PROC["Choreography Processors<br/>SCHED_FIFO priority<br/>Dedicated CPU cores"]
        POOL_PROC["Pool Processors<br/>SCHED_OTHER<br/>General purpose tasks"]
        TASK_ASSIGNMENT["Task Assignment<br/>Processor-specific tasks"]
    end
    
    subgraph "Planning Task Integration"
        PLANNING_TASKS["Planning Tasks<br/>Scenario execution<br/>Trajectory generation"]
        RT_CONSTRAINTS["Real-time Constraints<br/>Deadline guarantees"]
    end
    
    CLASSIC_GROUPS --> PLANNING_TASKS
    CHOREO_PROC --> PLANNING_TASKS
    PLANNING_TASKS --> RT_CONSTRAINTS
```

Sources: [cyber/conf/example_sched_classic.conf:17-56](), [cyber/conf/example_sched_choreography.conf:17-56]()

## Testing and Validation

The planning system includes comprehensive testing infrastructure to validate scenario behavior and integration:

### Test Framework Structure

```mermaid
graph LR
    subgraph "Test Infrastructure"
        TEST_BASE["LaneFollowScenarioTest<br/>::testing::Test base"]
        SETUP["SetUp() method<br/>Test initialization"]
        SCENARIO_INSTANCE["scenario_ member<br/>std::unique_ptr<LaneFollowScenario>"]
    end
    
    subgraph "Test Cases"
        INIT_TEST["Init() test<br/>Dependency injection<br/>Name validation"]
        INTEGRATION["Integration tests<br/>Frame processing<br/>Scenario transitions"]
    end
    
    subgraph "Test Dependencies"
        GTEST["Google Test framework<br/>@com_google_googletest"]
        PLANNING_GFLAGS["Planning GFlags<br/>Configuration validation"]
        DEPENDENCY_INJ["DependencyInjector<br/>Test isolation"]
    end
    
    TEST_BASE --> INIT_TEST
    SETUP --> SCENARIO_INSTANCE
    SCENARIO_INSTANCE --> INIT_TEST
    INIT_TEST --> DEPENDENCY_INJ
    PLANNING_GFLAGS --> INTEGRATION
```

Sources: [modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc:31-44](), [modules/planning/scenarios/lane_follow/BUILD:42-52]()

## Summary

The Planning System provides a robust, scenario-based architecture for autonomous vehicle trajectory planning. The `LaneFollowScenario` serves as the primary planning strategy for normal driving conditions, with extensibility for additional scenarios through the plugin architecture. Integration with Cyber RT ensures real-time performance, while comprehensive testing validates system behavior across different driving conditions.

---

# Page: Path and Speed Deciders

# Path and Speed Deciders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cyber/conf/example_sched_choreography.conf](cyber/conf/example_sched_choreography.conf)
- [cyber/conf/example_sched_classic.conf](cyber/conf/example_sched_classic.conf)
- [modules/planning/scenarios/lane_follow/BUILD](modules/planning/scenarios/lane_follow/BUILD)

</details>



## Purpose and Scope

Path and Speed Deciders are modular components within Apollo's Planning System that determine feasible navigation constraints for autonomous vehicles. Path Deciders establish spatial boundaries and assess candidate paths, while Speed Deciders determine temporal constraints and speed limits based on road conditions, obstacles, and traffic rules.

Together, these deciders provide structured inputs to trajectory optimizers by establishing both spatial (path) and temporal (speed) feasibility boundaries. This document details the main Path and Speed Decider modules, their roles, and their integration within the planning pipeline. For the overall planning system, see [5]. For scenario-specific logic, see [5.2].

Sources:  
- modules/planning/scenarios/lane_follow/BUILD:1-57

## Path and Speed Deciders in Planning Architecture

Path and Speed Deciders are implemented as task modules within the planning pipeline. They are invoked by scenario logic (such as Lane Follow or Park and Go) and provide constraints to downstream optimizers. Path Deciders establish spatial boundaries, while Speed Deciders determine temporal constraints for safe and efficient navigation.

### Diagram: Planning System Integration with Path and Speed Deciders

```mermaid
graph TD
    PlanningComponent["PlanningComponent"] --> ScenarioManager["ScenarioManager"]
    ScenarioManager --> LaneFollowScenario["LaneFollowScenario"]
    ScenarioManager --> ParkAndGoScenario["ParkAndGoScenario"]
    
    LaneFollowScenario --> PathBoundsDecider["PathBoundsDecider"]
    LaneFollowScenario --> SpeedBoundsDecider["SpeedBoundsDecider"]
    LaneFollowScenario --> PathAssessmentDecider["PathAssessmentDecider"]
    LaneFollowScenario --> LaneChangeDecider["LaneChangeDecider"]
    
    ParkAndGoScenario --> OpenSpaceROIDecider["OpenSpaceROIDecider"]
    ParkAndGoScenario --> OpenSpaceSpeedDecider["OpenSpaceSpeedDecider"]
    
    PathBoundsDecider --> PathOptimizer["PathOptimizer"]
    SpeedBoundsDecider --> SpeedOptimizer["SpeedOptimizer"]
    PathAssessmentDecider --> PathOptimizer
    LaneChangeDecider --> PathBoundsDecider
    
    PathOptimizer --> SpeedOptimizer
    SpeedOptimizer --> FinalTrajectory["FinalTrajectory"]
```

Sources:  
- modules/planning/scenarios/lane_follow/BUILD:1-57
- modules/planning/scenarios/park_and_go/BUILD:1-77

## Key Path and Speed Decider Components

The following are the main Path and Speed Decider modules and their responsibilities:

### Path Deciders

| Decider Name            | Main Role                                                                 | Typical Scenario Usage         | Key Code Entities / Files |
|-------------------------|--------------------------------------------------------------------------|-------------------------------|---------------------------|
| `PathBoundsDecider`     | Computes drivable path boundaries based on lanes, road edges, obstacles  | Lane Follow, Lane Change      | lane_follow_stage.cc      |
| `PathAssessmentDecider` | Evaluates candidate paths within boundaries for safety and feasibility    | Lane Follow                   | lane_follow_stage.cc      |
| `LaneChangeDecider`     | Determines feasibility and timing of lane changes                        | Lane Change                   | lane_follow_stage.cc      |
| `OpenSpaceROIDecider`   | Defines region of interest for open space planning (e.g., parking)       | Park and Go, Parking          | park_and_go_scenario.cc   |

### Speed Deciders

| Decider Name              | Main Role                                                               | Typical Scenario Usage         | Key Code Entities / Files |
|---------------------------|------------------------------------------------------------------------|-------------------------------|---------------------------|
| `SpeedBoundsDecider`      | Computes speed limits based on road rules, curvature, and obstacles   | Lane Follow, Lane Change      | lane_follow_stage.cc      |
| `STBoundaryDecider`       | Creates space-time boundaries for obstacle avoidance in speed domain  | Lane Follow                   | lane_follow_stage.cc      |
| `SpeedLimitDecider`       | Applies regulatory speed limits and traffic sign constraints          | All scenarios                 | lane_follow_stage.cc      |
| `OpenSpaceSpeedDecider`   | Determines speed constraints for open space maneuvering              | Park and Go, Parking          | park_and_go_scenario.cc   |

### Diagram: Path and Speed Decider Data Flow and Code Entities

```mermaid
graph TD
    Frame["Frame (modules/planning/planning_base/common/frame.h)"] --> LaneChangeDecider["LaneChangeDecider"]
    Frame --> PathBoundsDecider["PathBoundsDecider"]
    Frame --> SpeedBoundsDecider["SpeedBoundsDecider"]
    Frame --> STBoundaryDecider["STBoundaryDecider"]
    
    LaneChangeDecider --> PathBoundsDecider
    PathBoundsDecider --> PathAssessmentDecider["PathAssessmentDecider"]
    SpeedBoundsDecider --> STBoundaryDecider
    STBoundaryDecider --> SpeedLimitDecider["SpeedLimitDecider"]
    
    PathAssessmentDecider --> PathOptimizer["PathOptimizer"]
    SpeedLimitDecider --> SpeedOptimizer["SpeedOptimizer"]
    
    OpenSpaceROIDecider["OpenSpaceROIDecider"] -.-> PathOptimizer
    OpenSpaceSpeedDecider["OpenSpaceSpeedDecider"] -.-> SpeedOptimizer
    
    PathOptimizer --> SpeedOptimizer
    SpeedOptimizer --> FinalTrajectory["FinalTrajectory"]
```

Sources:  
- modules/planning/scenarios/lane_follow/lane_follow_stage.cc:1-100  
- modules/planning/scenarios/park_and_go/park_and_go_scenario.cc:1-122

## Path and Speed Decision Process

The following sequence diagram shows the invocation order and data flow between Path and Speed Deciders and related modules during a planning cycle:

### Diagram: Path and Speed Decider Sequence in Planning Cycle

```mermaid
sequenceDiagram
    participant PlanningComponent
    participant Scenario as "Scenario (e.g., LaneFollowScenario)"
    participant LaneChangeDecider
    participant PathBoundsDecider
    participant SpeedBoundsDecider
    participant PathAssessmentDecider
    participant STBoundaryDecider
    participant PathOptimizer
    participant SpeedOptimizer

    PlanningComponent->>Scenario: "Process()"
    
    Note over Scenario: Path Decision Phase
    Scenario->>LaneChangeDecider: "Process()"
    LaneChangeDecider-->>Scenario: "Lane Change Decision"
    Scenario->>PathBoundsDecider: "Process()"
    PathBoundsDecider-->>Scenario: "Path Boundaries"
    Scenario->>PathAssessmentDecider: "Process()"
    PathAssessmentDecider-->>Scenario: "Best Path"
    
    Note over Scenario: Speed Decision Phase
    Scenario->>SpeedBoundsDecider: "Process()"
    SpeedBoundsDecider-->>Scenario: "Speed Boundaries"
    Scenario->>STBoundaryDecider: "Process()"
    STBoundaryDecider-->>Scenario: "ST Boundaries"
    
    Note over Scenario: Optimization Phase
    Scenario->>PathOptimizer: "Optimize Path"
    PathOptimizer-->>Scenario: "Optimized Path"
    Scenario->>SpeedOptimizer: "Optimize Speed"
    SpeedOptimizer-->>Scenario: "Optimized Trajectory"
    
    Scenario-->>PlanningComponent: "Planning Result"
```

Sources:  
- modules/planning/scenarios/lane_follow/lane_follow_stage.cc:1-100

## Implementation Details

Path and Speed Deciders are implemented as subclasses of the `Stage` base class and are registered as plugins. Each scenario (such as Lane Follow or Park and Go) instantiates and schedules the relevant deciders as part of its stage pipeline.

Key characteristics:

- **Modular Design**: Both path and speed deciders are reusable across scenarios.
- **Configurable**: Parameters are scenario-specific and can be tuned independently for path and speed constraints.
- **Separation of Concerns**: Deciders handle decision logic; optimizers handle mathematical trajectory generation.
- **Coordinated Decision Making**: Path and speed deciders work together to ensure consistent spatial and temporal constraints.
- **Debugging Support**: Deciders provide status and diagnostic information for visualization and debugging.

### Path and Speed Constraint Coordination

Path and Speed Deciders must coordinate to ensure feasible trajectories:

| Constraint Type | Path Decider Output | Speed Decider Input | Speed Decider Output |
|-----------------|-------------------|-------------------|-------------------|
| Lane Boundaries | Lateral bounds | Path curvature | Curvature speed limits |
| Obstacle Avoidance | Spatial boundaries | ST boundaries | Temporal speed adjustments |
| Traffic Rules | Lane change feasibility | Speed limit signs | Regulatory speed bounds |
| Vehicle Dynamics | Path smoothness | Path geometry | Dynamic speed limits |

Example code entities:
- `ParkAndGoStageCheck` ([modules/planning/scenarios/park_and_go/stage_check.h:32-43]())
- `ParkAndGoStageAdjust` ([modules/planning/scenarios/park_and_go/stage_adjust.h:27-36]())
- `ParkAndGoStagePreCruise` ([modules/planning/scenarios/park_and_go/stage_pre_cruise.h:27-34]())
- `ParkAndGoStageCruise` ([modules/planning/scenarios/park_and_go/stage_cruise.h:27-45]())

Sources:  
- modules/planning/scenarios/park_and_go/stage_check.h:32-43  
- modules/planning/scenarios/park_and_go/stage_adjust.h:27-36  
- modules/planning/scenarios/park_and_go/stage_pre_cruise.h:27-34  
- modules/planning/scenarios/park_and_go/stage_cruise.h:27-45

## Integration with Other Planning Components

Path and Speed Deciders interact with other planning modules as follows:

1. **Inputs**: Receive obstacle data from Perception, predicted trajectories from Prediction, and map information.
2. **Scenario Collaboration**: Each scenario (e.g., Lane Follow, Park and Go) schedules relevant path and speed deciders.
3. **Outputs**: Provide spatial boundaries (path) and temporal constraints (speed) to trajectory optimizers.
4. **Cross-Decider Communication**: Path deciders provide geometric constraints to speed deciders for curvature-based speed limiting.

### Diagram: Planning Data Flow with Code Entities

```mermaid
graph LR
    Perception["Perception (Obstacles)"] --> Prediction["Prediction (Predicted Trajectories)"]
    MapData["Map Data (HD Map)"] --> PathDeciders["PathDeciders (PathBoundsDecider, LaneChangeDecider)"]
    MapData --> SpeedDeciders["SpeedDeciders (SpeedBoundsDecider, STBoundaryDecider)"]
    
    Prediction --> PathDeciders
    Prediction --> SpeedDeciders
    
    Scenarios["Scenarios (LaneFollowScenario, ParkAndGoScenario)"] --> PathDeciders
    Scenarios --> SpeedDeciders
    
    PathDeciders --> PathOptimizers["PathOptimizers"]
    SpeedDeciders --> SpeedOptimizers["SpeedOptimizers"]
    PathDeciders --> SpeedDeciders
    
    PathOptimizers --> SpeedOptimizers
    SpeedOptimizers --> FinalTrajectory["FinalTrajectory"]
    FinalTrajectory --> Control["Control Module"]
```

Sources:  
- modules/planning/scenarios/lane_follow/BUILD:1-57  
- modules/planning/scenarios/lane_follow/lane_follow_scenario.h:1-55

## Conclusion

Path Deciders are essential components in Apollo's planning system that determine the feasible path boundaries and evaluate path options. They work together to ensure that the vehicle can navigate safely and efficiently through various driving scenarios.

By separating the decision-making logic from mathematical optimization, Apollo achieves a modular and extensible planning architecture that can handle diverse driving situations.

---

# Page: Planning Scenarios

# Planning Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc](modules/planning/scenarios/lane_follow/lane_follow_scenario.cc)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario.h](modules/planning/scenarios/lane_follow/lane_follow_scenario.h)
- [modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc](modules/planning/scenarios/lane_follow/lane_follow_scenario_test.cc)
- [modules/planning/scenarios/lane_follow/lane_follow_stage.cc](modules/planning/scenarios/lane_follow/lane_follow_stage.cc)
- [modules/planning/scenarios/lane_follow/lane_follow_stage.h](modules/planning/scenarios/lane_follow/lane_follow_stage.h)
- [modules/planning/scenarios/park_and_go/BUILD](modules/planning/scenarios/park_and_go/BUILD)
- [modules/planning/scenarios/park_and_go/park_and_go_scenario.cc](modules/planning/scenarios/park_and_go/park_and_go_scenario.cc)
- [modules/planning/scenarios/park_and_go/park_and_go_scenario.h](modules/planning/scenarios/park_and_go/park_and_go_scenario.h)
- [modules/planning/scenarios/park_and_go/park_and_go_scenario_test.cc](modules/planning/scenarios/park_and_go/park_and_go_scenario_test.cc)
- [modules/planning/scenarios/park_and_go/stage_adjust.cc](modules/planning/scenarios/park_and_go/stage_adjust.cc)
- [modules/planning/scenarios/park_and_go/stage_adjust.h](modules/planning/scenarios/park_and_go/stage_adjust.h)
- [modules/planning/scenarios/park_and_go/stage_check.cc](modules/planning/scenarios/park_and_go/stage_check.cc)
- [modules/planning/scenarios/park_and_go/stage_check.h](modules/planning/scenarios/park_and_go/stage_check.h)
- [modules/planning/scenarios/park_and_go/stage_cruise.cc](modules/planning/scenarios/park_and_go/stage_cruise.cc)
- [modules/planning/scenarios/park_and_go/stage_cruise.h](modules/planning/scenarios/park_and_go/stage_cruise.h)
- [modules/planning/scenarios/park_and_go/stage_pre_cruise.cc](modules/planning/scenarios/park_and_go/stage_pre_cruise.cc)
- [modules/planning/scenarios/park_and_go/stage_pre_cruise.h](modules/planning/scenarios/park_and_go/stage_pre_cruise.h)
- [modules/planning/scenarios/park_and_go/stage_pre_cruise_test.cc](modules/planning/scenarios/park_and_go/stage_pre_cruise_test.cc)

</details>



## Purpose and Scope

The Planning Scenarios system implements scenario-based planning for autonomous vehicle navigation, providing specialized planning behaviors for different driving situations. This system manages trajectory planning through distinct scenarios like lane following and parking maneuvers, each with their own stages and decision-making logic.

For information about the overall planning system architecture, see [Planning System](#5). For path and speed decision-making components, see [Path and Speed Deciders](#5.1). For open space planning used in parking scenarios, see [Open Space Planning](#5.3).

## Scenario Architecture

The planning scenarios system is built around a hierarchical architecture where scenarios contain multiple stages, and each stage executes a sequence of planning tasks.

```mermaid
graph TB
    subgraph "Scenario Management"
        ScenarioManager["Scenario Manager"]
        CurrentScenario["Current Scenario"]
    end
    
    subgraph "Available Scenarios"
        LaneFollowScenario["LaneFollowScenario"]
        ParkAndGoScenario["ParkAndGoScenario"]
    end
    
    subgraph "Scenario Base Classes"
        Scenario["Scenario"]
        Stage["Stage"]
        StageResult["StageResult"]
    end
    
    subgraph "Lane Follow Implementation"
        LaneFollowStage["LaneFollowStage"]
        TaskList["task_list_"]
        ReferenceLineInfo["ReferenceLineInfo"]
    end
    
    subgraph "Park and Go Stages"
        StageCheck["ParkAndGoStageCheck"]
        StageAdjust["ParkAndGoStageAdjust"]
        StagePreCruise["ParkAndGoStagePreCruise"]
        StageCruise["ParkAndGoStageCruise"]
    end
    
    ScenarioManager --> CurrentScenario
    CurrentScenario --> LaneFollowScenario
    CurrentScenario --> ParkAndGoScenario
    
    LaneFollowScenario --> Scenario
    ParkAndGoScenario --> Scenario
    
    LaneFollowScenario --> LaneFollowStage
    LaneFollowStage --> Stage
    LaneFollowStage --> TaskList
    LaneFollowStage --> ReferenceLineInfo
    
    ParkAndGoScenario --> StageCheck
    ParkAndGoScenario --> StageAdjust
    ParkAndGoScenario --> StagePreCruise
    ParkAndGoScenario --> StageCruise
    
    StageCheck --> Stage
    StageAdjust --> Stage
    StagePreCruise --> Stage
    StageCruise --> Stage
```

**Sources:** [modules/planning/scenarios/lane_follow/lane_follow_scenario.h:40-49](), [modules/planning/scenarios/park_and_go/park_and_go_scenario.h:32-48](), [modules/planning/scenarios/lane_follow/lane_follow_stage.h:39-56]()

## Lane Follow Scenario

The `LaneFollowScenario` is the primary scenario for normal driving operations, handling standard lane following, lane changes, and traffic navigation.

### Scenario Transferability

The lane follow scenario becomes active when specific conditions are met:

```mermaid
graph TD
    TransferCheck["LaneFollowScenario::IsTransferable()"]
    HasLaneFollowCommand["frame.local_view().planning_command->has_lane_follow_command()"]
    HasReferenceLines["!frame.reference_line_info().empty()"]
    OtherScenario["other_scenario == nullptr"]
    
    TransferCheck --> HasLaneFollowCommand
    HasLaneFollowCommand -->|"true"| HasReferenceLines
    HasLaneFollowCommand -->|"false"| ReturnFalse["return false"]
    HasReferenceLines -->|"true"| OtherScenario
    HasReferenceLines -->|"false"| ReturnFalse
    OtherScenario --> ReturnTrue["return true"]
```

**Sources:** [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc:29-41]()

### Lane Follow Stage Processing

The `LaneFollowStage` handles the core planning logic through its `Process()` method:

| Processing Step | Method | Description |
|----------------|---------|-------------|
| Reference Line Iteration | `Process()` | Iterates through all available reference lines |
| Planning Execution | `PlanOnReferenceLine()` | Executes planning tasks on each reference line |
| Task Execution | Task iteration loop | Runs each task in `task_list_` |
| Trajectory Combination | `CombinePathAndSpeedProfile()` | Combines path and speed profiles into final trajectory |
| Validation | `ConstraintChecker::ValidTrajectory()` | Validates the resulting trajectory |

The stage manages multiple reference lines and handles lane change scenarios by evaluating costs:

- **Straight forward cost**: `kStraightForwardLineCost = 10.0` for non-lane-change paths
- **Lane change evaluation**: Paths with cost < `kStraightForwardLineCost` are considered successful
- **Static obstacle cost**: `kReferenceLineStaticObsCost = 1e3` added for static obstacles

**Sources:** [modules/planning/scenarios/lane_follow/lane_follow_stage.cc:82-134](), [modules/planning/scenarios/lane_follow/lane_follow_stage.cc:136-257]()

## Park and Go Scenario

The `ParkAndGoScenario` handles complex parking and maneuvering situations when the vehicle is stationary and needs to navigate to a lane for normal driving.

### Scenario Activation Conditions

The park and go scenario activates when all these conditions are met:

```mermaid
flowchart TD
    Start["ParkAndGoScenario::IsTransferable()"]
    HasLaneFollow["has_lane_follow_command()"]
    HasRefLine["!reference_line_info().empty()"]
    VehicleStatic["abs(adc_speed) < max_abs_speed_when_stopped"]
    DistanceCheck["adc_distance_to_dest > min_dist_to_dest()"]
    OffLaneOrNotCity["!is_ego_on_lane || !is_lane_type_city_driving"]
    
    Start --> HasLaneFollow
    HasLaneFollow -->|"false"| ReturnFalse["return false"]
    HasLaneFollow -->|"true"| HasRefLine
    HasRefLine -->|"false"| ReturnFalse
    HasRefLine -->|"true"| VehicleStatic
    VehicleStatic -->|"false"| ReturnFalse
    VehicleStatic -->|"true"| DistanceCheck
    DistanceCheck -->|"false"| ReturnFalse
    DistanceCheck -->|"true"| OffLaneOrNotCity
    OffLaneOrNotCity -->|"false"| ReturnFalse
    OffLaneOrNotCity -->|"true"| ReturnTrue["return true"]
```

**Sources:** [modules/planning/scenarios/park_and_go/park_and_go_scenario.cc:53-118]()

### Park and Go Stage Flow

The park and go scenario consists of four stages that execute in sequence:

```mermaid
stateDiagram-v2
    [*] --> PARK_AND_GO_CHECK
    
    PARK_AND_GO_CHECK --> PARK_AND_GO_CRUISE : ready_to_cruise == true
    PARK_AND_GO_CHECK --> PARK_AND_GO_ADJUST : ready_to_cruise == false
    
    PARK_AND_GO_ADJUST --> PARK_AND_GO_CRUISE : steering_percentage < max_steering_percentage
    PARK_AND_GO_ADJUST --> PARK_AND_GO_PRE_CRUISE : steering_percentage >= max_steering_percentage
    
    PARK_AND_GO_PRE_CRUISE --> PARK_AND_GO_CRUISE : steering_percentage < max_steering_percentage && ready_to_cruise
    
    PARK_AND_GO_CRUISE --> [*] : abs(adc_position_sl.l()) < kLBuffer
```

### Stage Responsibilities

| Stage | Class | Primary Function | Key Methods |
|-------|-------|-----------------|-------------|
| Check | `ParkAndGoStageCheck` | Initialize ADC status and verify readiness | `ADCInitStatus()`, `CheckADCReadyToCruise()` |
| Adjust | `ParkAndGoStageAdjust` | Fine-tune vehicle position for cruising | `CheckADCReadyToCruise()`, `ResetInitPosition()` |
| Pre-Cruise | `ParkAndGoStagePreCruise` | Prepare for normal driving | Steering percentage validation |
| Cruise | `ParkAndGoStageCruise` | Execute cruise until aligned with lane | `CheckADCParkAndGoCruiseCompleted()` |

Each stage uses `ExecuteTaskOnOpenSpace()` for open space planning except the cruise stage which uses `ExecuteTaskOnReferenceLine()`.

**Sources:** [modules/planning/scenarios/park_and_go/stage_check.cc:29-76](), [modules/planning/scenarios/park_and_go/stage_adjust.cc:30-87](), [modules/planning/scenarios/park_and_go/stage_pre_cruise.cc:32-66](), [modules/planning/scenarios/park_and_go/stage_cruise.cc:30-91]()

## Scenario Selection and Transitions

The planning system manages scenario transitions through the `IsTransferable()` method implemented by each scenario class. This method evaluates the current frame state and determines if the scenario should become active.

### Key Transfer Criteria

| Scenario | Primary Conditions | Implementation |
|----------|-------------------|----------------|
| Lane Follow | Has lane follow command + reference lines available | `LaneFollowScenario::IsTransferable()` |
| Park and Go | Vehicle static + off-lane/non-city + sufficient distance to destination | `ParkAndGoScenario::IsTransferable()` |

The system ensures smooth transitions by maintaining scenario context and state information, allowing vehicles to switch between normal driving and specialized maneuvering behaviors based on environmental conditions and vehicle status.

**Sources:** [modules/planning/scenarios/lane_follow/lane_follow_scenario.cc:29-41](), [modules/planning/scenarios/park_and_go/park_and_go_scenario.cc:53-118]()

---

# Page: Open Space Planning

# Open Space Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/common_msgs/task_manager_msgs/task_manager.proto](modules/common_msgs/task_manager_msgs/task_manager.proto)
- [modules/routing/proto/BUILD](modules/routing/proto/BUILD)
- [modules/task_manager/BUILD](modules/task_manager/BUILD)
- [modules/task_manager/common/task_manager_gflags.cc](modules/task_manager/common/task_manager_gflags.cc)
- [modules/task_manager/common/task_manager_gflags.h](modules/task_manager/common/task_manager_gflags.h)
- [modules/task_manager/conf/task_manager.conf](modules/task_manager/conf/task_manager.conf)
- [modules/task_manager/conf/task_manager_config.pb.txt](modules/task_manager/conf/task_manager_config.pb.txt)
- [modules/task_manager/cycle_routing_manager.cc](modules/task_manager/cycle_routing_manager.cc)
- [modules/task_manager/cycle_routing_manager.h](modules/task_manager/cycle_routing_manager.h)
- [modules/task_manager/dag/task_manager.dag](modules/task_manager/dag/task_manager.dag)
- [modules/task_manager/parking_routing_manager.cc](modules/task_manager/parking_routing_manager.cc)
- [modules/task_manager/parking_routing_manager.h](modules/task_manager/parking_routing_manager.h)
- [modules/task_manager/proto/BUILD](modules/task_manager/proto/BUILD)
- [modules/task_manager/proto/task_manager_config.proto](modules/task_manager/proto/task_manager_config.proto)
- [modules/task_manager/task_manager_component.cc](modules/task_manager/task_manager_component.cc)
- [modules/task_manager/task_manager_component.h](modules/task_manager/task_manager_component.h)
- [modules/tools/open_space_visualization/auto_param_tuning.py](modules/tools/open_space_visualization/auto_param_tuning.py)

</details>



Open Space Planning is a specialized planning subsystem within Apollo's autonomous driving platform that handles navigation in constrained environments with limited maneuverability, primarily focused on parking scenarios and open space navigation. This system employs Hybrid A* search algorithms combined with trajectory optimization techniques to generate feasible paths in environments where traditional lane-following approaches are insufficient.

For information about general path and trajectory planning, see [Path and Speed Deciders](#5.1). For scenario-based planning including lane following and side pass maneuvers, see [Planning Scenarios](#5.2).

## System Architecture

Open Space Planning integrates with Apollo's task management system and operates within specific planning scenarios, particularly the Park and Go scenario. The system consists of three main components: coarse trajectory generation using Hybrid A*, trajectory smoothing through distance approach optimization, and integration with parking routing management.

```mermaid
graph TB
    subgraph "Task Management Layer"
        TaskManager["TaskManagerComponent"]
        ParkingManager["ParkingRoutingManager"]
        CycleManager["CycleRoutingManager"]
    end
    
    subgraph "Open Space Planning Core"
        HybridAStar["Hybrid A* Planner<br/>Coarse trajectory generation"]
        DistanceApproach["Distance Approach Optimizer<br/>Trajectory smoothing"]
        ParamTuner["Parameter Tuning System<br/>auto_param_tuning.py"]
    end
    
    subgraph "Scenario Management"
        ParkGoScenario["Park and Go Scenario<br/>Open space navigation"]
        ParkingSpace["Parking Space Detection<br/>HDMap integration"]
    end
    
    subgraph "Visualization Tools"
        HybridVisualizer["hybrid_a_star_visualizer"]
        DistanceVisualizer["distance_approach_visualizer"]
    end
    
    TaskManager --> ParkingManager
    ParkingManager --> ParkingSpace
    ParkingSpace --> ParkGoScenario
    ParkGoScenario --> HybridAStar
    HybridAStar --> DistanceApproach
    
    ParamTuner --> HybridAStar
    ParamTuner --> DistanceApproach
    
    HybridAStar --> HybridVisualizer
    DistanceApproach --> DistanceVisualizer
```

Sources: [modules/task_manager/task_manager_component.h:37-62](), [modules/task_manager/parking_routing_manager.h:33-55](), [modules/tools/open_space_visualization/auto_param_tuning.py:27-42]()

## Hybrid A* Coarse Trajectory Generation

The Hybrid A* algorithm serves as the foundation for open space planning, generating initial feasible trajectories that respect vehicle kinematic constraints and obstacle boundaries. The algorithm uses a node-based search approach with continuous state representation to handle the vehicle's non-holonomic constraints.

### Configuration Parameters

The Hybrid A* planner is configured through the `warm_start_config` section with the following key parameters:

| Parameter | Purpose | Tuning Range |
|-----------|---------|--------------|
| `traj_forward_penalty` | Penalty for forward motion | ±2.0 from default |
| `traj_back_penalty` | Penalty for reverse motion | ±2.0 from default |
| `traj_gear_switch_penalty` | Cost for gear changes | ±2.0 from default |
| `traj_steer_penalty` | Steering angle penalty | ±3.0 from default |
| `traj_steer_change_penalty` | Steering rate penalty | ±2.0 from default |

```mermaid
graph LR
    subgraph "Hybrid A* Process"
        StartState["Start State<br/>Vehicle pose"]
        GoalState["Goal State<br/>Parking target"]
        NodeExpansion["Node Expansion<br/>Kinematic constraints"]
        PathSearch["A* Search<br/>Cost optimization"]
        CoarseTrajectory["Coarse Trajectory<br/>Waypoint sequence"]
    end
    
    StartState --> NodeExpansion
    GoalState --> NodeExpansion
    NodeExpansion --> PathSearch
    PathSearch --> CoarseTrajectory
```

Sources: [modules/tools/open_space_visualization/auto_param_tuning.py:47-57](), [modules/tools/open_space_visualization/auto_param_tuning.py:113-118]()

## Distance Approach Trajectory Optimization

The distance approach optimizer refines the coarse trajectory generated by Hybrid A* to produce smooth, dynamically feasible paths. This component uses numerical optimization techniques to minimize a multi-objective cost function while maintaining kinematic and dynamic constraints.

### Optimization Parameters

The distance approach configuration includes weight parameters for various trajectory aspects:

| Weight Parameter | Component | Optimization Target |
|------------------|-----------|-------------------|
| `weight_steer` | Steering control | Minimize steering effort |
| `weight_a` | Acceleration | Smooth acceleration profile |
| `weight_steer_rate` | Steering rate | Reduce steering jerk |
| `weight_a_rate` | Acceleration rate | Minimize jerk |
| `weight_x`, `weight_y` | Position | Path accuracy |
| `weight_phi` | Heading | Orientation smoothness |
| `weight_v` | Velocity | Speed profile optimization |

```mermaid
graph TB
    subgraph "Trajectory Optimization Pipeline"
        CoarseInput["Coarse Trajectory Input<br/>From Hybrid A*"]
        CostFunction["Multi-objective Cost Function<br/>Weighted sum optimization"]
        Constraints["Constraint Handling<br/>Kinematic + Dynamic limits"]
        OptSolver["Numerical Solver<br/>Gradient-based optimization"]
        SmoothTraj["Smooth Trajectory Output<br/>Continuous path"]
    end
    
    CoarseInput --> CostFunction
    CostFunction --> Constraints
    Constraints --> OptSolver
    OptSolver --> SmoothTraj
    
    subgraph "Weight Configuration"
        SteerWeights["Steering Weights<br/>weight_steer<br/>weight_steer_rate"]
        AccelWeights["Acceleration Weights<br/>weight_a<br/>weight_a_rate"]
        StateWeights["State Weights<br/>weight_x, weight_y<br/>weight_phi, weight_v"]
    end
    
    SteerWeights --> CostFunction
    AccelWeights --> CostFunction
    StateWeights --> CostFunction
```

Sources: [modules/tools/open_space_visualization/auto_param_tuning.py:58-83](), [modules/tools/open_space_visualization/auto_param_tuning.py:119-126]()

## Parking Routing Integration

The `ParkingRoutingManager` provides the interface between high-level task management and open space planning, handling parking space detection and routing request construction. It integrates with Apollo's HDMap system to identify and characterize parking spaces.

### Parking Space Classification

The system classifies parking spaces into two primary types based on geometric analysis:

```mermaid
graph TB
    subgraph "Parking Space Detection"
        HDMapQuery["HDMap Query<br/>GetParkingSpaceById"]
        SpaceGeometry["Parking Space Geometry<br/>Polygon corner points"]
        LaneAnalysis["Nearest Lane Analysis<br/>GetNearestLane"]
        HeadingCalc["Heading Difference<br/>AngleDiff calculation"]
    end
    
    subgraph "Classification Logic"
        AngleCheck{"Heading Difference<br/>< π/3 radians?"}
        ParallelParking["PARALLEL_PARKING<br/>Along lane direction"]
        VerticalParking["VERTICAL_PLOT<br/>Perpendicular to lane"]
    end
    
    HDMapQuery --> SpaceGeometry
    SpaceGeometry --> LaneAnalysis
    LaneAnalysis --> HeadingCalc
    HeadingCalc --> AngleCheck
    AngleCheck -->|Yes| ParallelParking
    AngleCheck -->|No| VerticalParking
```

Sources: [modules/task_manager/parking_routing_manager.cc:42-134](), [modules/task_manager/parking_routing_manager.cc:74-82](), [modules/task_manager/parking_routing_manager.cc:95-98]()

### Routing Request Construction

The `ConstructParkingRoutingRequest` method processes parking space information and generates routing requests with extended waypoints to ensure proper reference line generation:

- **Center Point Calculation**: Computes parking space center from polygon vertices [modules/task_manager/parking_routing_manager.cc:59-63]()
- **Corner Point Assignment**: Maps polygon points to routing request structure [modules/task_manager/parking_routing_manager.cc:83-94]()
- **Waypoint Extension**: Adds extended waypoint beyond parking area to prevent reference line failures [modules/task_manager/parking_routing_manager.cc:113-132]()

## Parameter Tuning and Optimization

The automated parameter tuning system provides systematic optimization of open space planning parameters through random sampling and performance evaluation. The `auto_param_tuning.py` script implements a Monte Carlo approach to parameter optimization.

### Tuning Process

```mermaid
graph LR
    subgraph "Parameter Tuning Pipeline"
        OriginalParams["Original Parameters<br/>planner_open_space_config.pb.txt"]
        ParamSampling["Random Sampling<br/>RandSampling function<br/>1000 iterations"]
        Evaluation["Performance Evaluation<br/>ParamEvaluation"]
        Optimization["Optimal Selection<br/>GetOptimalParams"]
        OptimalConfig["Optimal Configuration<br/>optimal_planner_open_space_config"]
    end
    
    OriginalParams --> ParamSampling
    ParamSampling --> Evaluation
    Evaluation --> Optimization
    Optimization --> OptimalConfig
    
    subgraph "Evaluation Metrics"
        CoarseMetric["Coarse Trajectory<br/>Planning time"]
        SmoothMetric["Smooth Trajectory<br/>Planning time"]
    end
    
    Evaluation --> CoarseMetric
    Evaluation --> SmoothMetric
```

Sources: [modules/tools/open_space_visualization/auto_param_tuning.py:86-98](), [modules/tools/open_space_visualization/auto_param_tuning.py:101-127](), [modules/tools/open_space_visualization/auto_param_tuning.py:129-138]()

### Performance Metrics

The system evaluates parameter configurations based on planning time performance:
- **Success Rate**: Binary success/failure of trajectory generation
- **Planning Time**: Computational time required for trajectory generation
- **Optimization Target**: Minimize planning time while maintaining success rate

## Task Management Integration

Open space planning operates within Apollo's task management framework, specifically handling `PARKING_ROUTING` task types through the `TaskManagerComponent`. The system coordinates between different routing managers based on task requirements.

### Task Execution Flow

```mermaid
sequenceDiagram
    participant TM as "TaskManagerComponent"
    participant PRM as "ParkingRoutingManager"
    participant OS as "Open Space Planner"
    participant LOC as "Localization"
    participant PLAN as "Planning"
    
    TM->>PRM: Init(ParkingRoutingTask)
    PRM->>PRM: ConstructParkingRoutingRequest
    TM->>LOC: Subscribe to localization
    TM->>PLAN: Subscribe to planning_command
    
    loop "Task Execution"
        LOC->>TM: LocalizationEstimate
        TM->>OS: Trigger planning
        OS->>PLAN: ADCTrajectory
    end
```

Sources: [modules/task_manager/task_manager_component.cc:34-62](), [modules/task_manager/task_manager_component.cc:65-105](), [modules/task_manager/parking_routing_manager.cc:37-40]()

The `TaskManagerComponent` manages the lifecycle of parking routing tasks, coordinating between localization data, planning commands, and routing requests to ensure proper execution of open space planning scenarios.

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh](modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh)
- [modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh](modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh)

</details>



## Purpose and Scope

The Data Pipeline system provides offline data processing capabilities for Apollo's planning system, specifically focused on converting recorded driving data into machine learning training datasets and evaluating trajectory performance. This system enables offline analysis and machine learning model training by processing recorded vehicle data bags and generating structured learning datasets.

For real-time planning algorithms and scenario management, see [Planning Scenarios](#5.2). For online trajectory optimization, see [Path and Speed Deciders](#5.1).

## Overview

The planning data pipeline consists of two primary components that operate on recorded vehicle data to support machine learning and performance analysis workflows:

| Component | Purpose | Input | Output |
|-----------|---------|-------|--------|
| Record to Learning Data | Convert recorded bags to ML training data | Vehicle data bags | Structured learning datasets |
| Trajectory Evaluation | Analyze trajectory performance | Processed planning data | Performance metrics |

## Data Processing Architecture

### Pipeline Components

```mermaid
graph TB
    subgraph "Input Data Sources"
        BAGS["Vehicle Data Bags<br/>Raw sensor and planning data"]
        MAP_DATA["Map Data<br/>/apollo/modules/map/data/"]
    end
    
    subgraph "Processing Binaries"
        RECORD_TO_LEARNING["record_to_learning_data<br/>modules/planning/planning_base/pipeline/"]
        EVALUATE_TRAJ["evaluate_trajectory<br/>modules/planning/planning_base/pipeline/"]
    end
    
    subgraph "Configuration"
        PLANNING_CONF["planning.conf<br/>modules/planning/planning_component/conf/"]
        OFFLINE_FLAGS["Offline Learning Flags<br/>--planning_offline_learning=true"]
    end
    
    subgraph "Output Data"
        LEARNING_DATA["Structured Learning Data<br/>ML training features"]
        EVAL_RESULTS["Trajectory Evaluation Results<br/>Performance metrics"]
    end
    
    BAGS --> RECORD_TO_LEARNING
    MAP_DATA --> RECORD_TO_LEARNING
    PLANNING_CONF --> RECORD_TO_LEARNING
    PLANNING_CONF --> EVALUATE_TRAJ
    OFFLINE_FLAGS --> RECORD_TO_LEARNING
    OFFLINE_FLAGS --> EVALUATE_TRAJ
    
    RECORD_TO_LEARNING --> LEARNING_DATA
    LEARNING_DATA --> EVALUATE_TRAJ
    EVALUATE_TRAJ --> EVAL_RESULTS
```

**Sources:** [modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh:35-40](), [modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh:29-33]()

### Script Wrapper Architecture

```mermaid
graph TB
    subgraph "Shell Script Layer"
        RECORD_SCRIPT["record_to_learning_data.sh<br/>modules/tools/planning/data_pipelines/scripts/"]
        EVAL_SCRIPT["evaluate_trajectory.sh<br/>modules/tools/planning/data_pipelines/scripts/"]
    end
    
    subgraph "Apollo Environment"
        APOLLO_BASE["apollo_base.sh<br/>/apollo/scripts/"]
        CYBER_SETUP["setup.bash<br/>/apollo/cyber/"]
    end
    
    subgraph "Binary Executables"
        RECORD_BIN["/apollo/bazel-bin/modules/planning/planning_base/pipeline/record_to_learning_data"]
        EVAL_BIN["/apollo/bazel-bin/modules/planning/planning_base/pipeline/evaluate_trajectory"]
    end
    
    subgraph "Parameters"
        SRC_DIR["Source Directory<br/>Input data location"]
        TARGET_DIR["Target Directory<br/>Output data location"]
        MAP_DIR["Map Directory<br/>Default: sunnyvale_with_two_offices"]
    end
    
    RECORD_SCRIPT --> APOLLO_BASE
    EVAL_SCRIPT --> APOLLO_BASE
    RECORD_SCRIPT --> CYBER_SETUP
    EVAL_SCRIPT --> CYBER_SETUP
    
    RECORD_SCRIPT --> RECORD_BIN
    EVAL_SCRIPT --> EVAL_BIN
    
    SRC_DIR --> RECORD_SCRIPT
    TARGET_DIR --> RECORD_SCRIPT
    MAP_DIR --> RECORD_SCRIPT
    
    SRC_DIR --> EVAL_SCRIPT
    TARGET_DIR --> EVAL_SCRIPT
```

**Sources:** [modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh:19-20](), [modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh:24-25](), [modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh:19-20](), [modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh:24-25]()

## Record to Learning Data Pipeline

The `record_to_learning_data.sh` script converts recorded vehicle data bags into structured learning datasets suitable for machine learning model training.

### Script Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `SRC_DIR` | Required | Source directory containing vehicle data bags | - |
| `TARGET_DIR` | Required | Target directory for generated learning data | - |
| `MAP_DIR` | Optional | Map directory name under `/apollo/modules/map/data/` | `sunnyvale_with_two_offices` |

### Configuration Flags

The script uses the following configuration flags when invoking the binary:

- `--flagfile=/apollo/modules/planning/planning_component/conf/planning.conf` - Planning system configuration
- `--map_dir=/apollo/modules/map/data/${MAP_DIR}` - Map data directory
- `--planning_offline_learning=true` - Enable offline learning mode
- `--planning_offline_bags=${SRC_DIR}` - Input bag directory
- `--planning_data_dir=${TARGET_DIR}` - Output data directory

**Sources:** [modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh:35-40]()

## Trajectory Evaluation Pipeline

The `evaluate_trajectory.sh` script analyzes trajectory performance by processing previously generated learning data and producing evaluation metrics.

### Script Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `SRC_DIR` | Required | Source directory containing processed planning data |
| `TARGET_DIR` | Required | Target directory for evaluation results |

### Configuration Flags

The evaluation script uses these configuration flags:

- `--flagfile=/apollo/modules/planning/planning_component/conf/planning.conf` - Planning system configuration
- `--planning_offline_learning=true` - Enable offline learning mode
- `--planning_source_dirs=${SRC_DIR}` - Input data directories
- `--planning_data_dir=${TARGET_DIR}` - Output directory for evaluation results

**Sources:** [modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh:29-33]()

## Environment Setup

Both scripts require proper Apollo environment initialization:

1. **Apollo Base Environment**: Scripts source `/apollo/scripts/apollo_base.sh` to set up the base Apollo environment
2. **Cyber RT Setup**: Scripts source `/apollo/cyber/setup.bash` to initialize the Cyber RT framework
3. **Directory Creation**: Target directories are created with `sudo mkdir -p ${TARGET_DIR}` to ensure proper permissions

**Sources:** [modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh:24-27](), [modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh:24-27]()

## Usage Workflow

The typical data pipeline workflow follows this sequence:

1. **Data Collection**: Record vehicle operation data using Apollo's data recording capabilities
2. **Learning Data Generation**: Use `record_to_learning_data.sh` to convert recorded bags to structured learning data
3. **Trajectory Evaluation**: Use `evaluate_trajectory.sh` to analyze trajectory performance and generate metrics
4. **Model Training**: Use the generated learning data for machine learning model training and validation

The pipeline supports offline analysis and machine learning workflows by providing standardized data conversion and evaluation capabilities independent of real-time vehicle operation.

**Sources:** [modules/tools/planning/data_pipelines/scripts/record_to_learning_data.sh:1-41](), [modules/tools/planning/data_pipelines/scripts/evaluate_trajectory.sh:1-34]()

---

# Page: Control System

# Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/build/installers/install_osqp.sh](docker/build/installers/install_osqp.sh)
- [modules/common/math/BUILD](modules/common/math/BUILD)
- [modules/common/math/hermite_spline.h](modules/common/math/hermite_spline.h)
- [modules/common/math/mpc_osqp.cc](modules/common/math/mpc_osqp.cc)
- [modules/common/math/mpc_osqp.h](modules/common/math/mpc_osqp.h)
- [modules/common/math/mpc_osqp_test.cc](modules/common/math/mpc_osqp_test.cc)

</details>



## Purpose and Scope

The Control System module implements vehicle control algorithms for autonomous driving, focusing on converting planned trajectories into actionable vehicle commands. This system bridges the gap between high-level path planning and low-level vehicle actuation through Model Predictive Control (MPC) optimization techniques.

The system primarily handles lateral control (steering) and longitudinal control (acceleration/braking) using mathematical optimization to ensure smooth, safe vehicle operation while following planned trajectories. For information about trajectory generation, see [Planning System](#5). For information about the runtime framework that orchestrates control execution, see [Core Runtime Framework (Cyber RT)](#3).

## System Architecture

The Control System operates as a real-time optimization engine that takes planned trajectories as input and produces vehicle control commands as output.

```mermaid
graph TB
    subgraph "Planning System Interface"
        TRAJ_IN["Planned Trajectory Input"]
        REF_STATE["Reference State Vector"]
    end
    
    subgraph "Control System Core"
        MPC_CONTROLLER["MpcOsqp Controller<br/>modules/common/math/mpc_osqp.h"]
        STATE_ESTIMATOR["Vehicle State Estimation"]
        CONSTRAINT_MGR["Constraint Management"]
    end
    
    subgraph "Mathematical Optimization"
        OSQP_SOLVER["OSQP Quadratic Program Solver<br/>External Library"]
        MATRIX_OPS["Matrix Operations<br/>modules/common/math/matrix_operations.h"]
        KERNEL_CALC["Kernel Calculation<br/>CalculateKernel()"]
        CONSTRAINT_CALC["Constraint Calculation<br/>CalculateEqualityConstraint()"]
    end
    
    subgraph "Trajectory Processing"
        HERMITE_SPLINE["HermiteSpline<br/>modules/common/math/hermite_spline.h"]
        INTERPOLATION["Linear Interpolation<br/>modules/common/math/linear_interpolation.h"]
    end
    
    subgraph "Vehicle Interface"
        CONTROL_CMD["Control Commands Vector"]
        LATERAL_CMD["Lateral Control (Steering)"]
        LONGITUDINAL_CMD["Longitudinal Control (Throttle/Brake)"]
    end
    
    TRAJ_IN --> MPC_CONTROLLER
    REF_STATE --> MPC_CONTROLLER
    STATE_ESTIMATOR --> MPC_CONTROLLER
    
    MPC_CONTROLLER --> KERNEL_CALC
    MPC_CONTROLLER --> CONSTRAINT_CALC
    MPC_CONTROLLER --> CONSTRAINT_MGR
    
    KERNEL_CALC --> OSQP_SOLVER
    CONSTRAINT_CALC --> OSQP_SOLVER
    CONSTRAINT_MGR --> OSQP_SOLVER
    
    OSQP_SOLVER --> MATRIX_OPS
    MATRIX_OPS --> MPC_CONTROLLER
    
    HERMITE_SPLINE --> MPC_CONTROLLER
    INTERPOLATION --> MPC_CONTROLLER
    
    MPC_CONTROLLER --> CONTROL_CMD
    CONTROL_CMD --> LATERAL_CMD
    CONTROL_CMD --> LONGITUDINAL_CMD
```

**Sources:** [modules/common/math/mpc_osqp.h:33-99](), [modules/common/math/hermite_spline.h:34-52](), [modules/common/math/BUILD:4-60]()

## Model Predictive Control Implementation

The core of the Control System is implemented through the `MpcOsqp` class, which provides a discrete-time model predictive control solution using quadratic programming optimization.

### MpcOsqp Class Structure

```mermaid
classDiagram
    class MpcOsqp {
        -Eigen::MatrixXd matrix_a_
        -Eigen::MatrixXd matrix_b_
        -Eigen::MatrixXd matrix_q_
        -Eigen::MatrixXd matrix_r_
        -Eigen::MatrixXd matrix_initial_x_
        -Eigen::MatrixXd matrix_u_lower_
        -Eigen::MatrixXd matrix_u_upper_
        -Eigen::MatrixXd matrix_x_lower_
        -Eigen::MatrixXd matrix_x_upper_
        -int max_iteration_
        -size_t horizon_
        -double eps_abs_
        +MpcOsqp(matrix_a, matrix_b, matrix_q, matrix_r, ...)
        +bool Solve(control_cmd)
        -void CalculateKernel(P_data, P_indices, P_indptr)
        -void CalculateEqualityConstraint(A_data, A_indices, A_indptr)
        -void CalculateGradient()
        -void CalculateConstraintVectors()
        -OSQPSettings* Settings()
        -OSQPData* Data()
    }
    
    class OSQPWorkspace {
        +OSQPInfo* info
        +OSQPSolution* solution
    }
    
    class OSQPData {
        +c_int n
        +c_int m
        +csc* P
        +c_float* q
        +csc* A
        +c_float* l
        +c_float* u
    }
    
    MpcOsqp --> OSQPWorkspace : "uses"
    MpcOsqp --> OSQPData : "configures"
```

**Sources:** [modules/common/math/mpc_osqp.h:33-99](), [modules/common/math/mpc_osqp.cc:22-51]()

### Control Problem Formulation

The MPC controller solves the following optimization problem at each time step:

| Matrix | Description | Usage in Code |
|--------|-------------|---------------|
| `matrix_a_` | System dynamics matrix | State transition model |
| `matrix_b_` | Control input matrix | Control influence on states |
| `matrix_q_` | State cost matrix | Penalizes deviation from reference |
| `matrix_r_` | Control cost matrix | Penalizes control effort |
| `matrix_x_ref_` | Reference state trajectory | Target states to track |

The controller constructs and solves a quadratic program over a prediction horizon to find optimal control inputs while respecting system constraints.

**Sources:** [modules/common/math/mpc_osqp.cc:22-51](), [modules/common/math/mpc_osqp.cc:95-105]()

## OSQP Solver Integration

The system integrates the OSQP (Operator Splitting Quadratic Program) solver for efficient optimization. OSQP is specifically chosen for its robustness in real-time applications and ability to handle large-scale quadratic programs.

### Optimization Pipeline

```mermaid
graph LR
    subgraph "Problem Setup"
        MATRICES["System Matrices<br/>A, B, Q, R"]
        CONSTRAINTS["Constraint Bounds<br/>u_lower, u_upper, x_lower, x_upper"]
        INITIAL["Initial State<br/>matrix_initial_x_"]
    end
    
    subgraph "OSQP Problem Construction"
        KERNEL["CalculateKernel()<br/>Builds P matrix"]
        GRADIENT["CalculateGradient()<br/>Builds q vector"]
        EQUALITY["CalculateEqualityConstraint()<br/>Builds A matrix"]
        BOUNDS["CalculateConstraintVectors()<br/>Builds l, u vectors"]
    end
    
    subgraph "OSQP Execution"
        OSQP_SETUP["osqp_setup()"]
        OSQP_SOLVE["osqp_solve()"]
        SOLUTION["Extract control_cmd"]
    end
    
    MATRICES --> KERNEL
    MATRICES --> GRADIENT
    MATRICES --> EQUALITY
    CONSTRAINTS --> BOUNDS
    INITIAL --> EQUALITY
    
    KERNEL --> OSQP_SETUP
    GRADIENT --> OSQP_SETUP
    EQUALITY --> OSQP_SETUP
    BOUNDS --> OSQP_SETUP
    
    OSQP_SETUP --> OSQP_SOLVE
    OSQP_SOLVE --> SOLUTION
```

**Sources:** [modules/common/math/mpc_osqp.cc:281-340](), [modules/common/math/mpc_osqp.cc:53-92](), [modules/common/math/mpc_osqp.cc:107-178]()

### Solver Configuration

The OSQP solver is configured through the `Settings()` method with parameters optimized for real-time control:

- `max_iteration_`: Maximum solver iterations
- `eps_abs_`: Absolute tolerance for convergence
- `polish`: Enables solution polishing for accuracy
- `scaled_termination`: Uses scaled termination criteria

**Sources:** [modules/common/math/mpc_osqp.cc:219-234](), [docker/build/installers/install_osqp.sh:25-60]()

## Mathematical Foundation

### System Dynamics Model

The control system operates on a discrete-time state-space model:

```
x(k+1) = A * x(k) + B * u(k)
```

Where:
- `x(k)` represents the vehicle state vector at time step k
- `u(k)` represents the control input vector
- `A` and `B` are the system dynamics matrices

This formulation is implemented in the `CalculateEqualityConstraint()` method, which builds the constraint matrix for the optimization problem.

**Sources:** [modules/common/math/mpc_osqp.cc:107-178]()

### Cost Function

The quadratic cost function minimizes tracking error and control effort:

```
J = Σ(||x(k) - x_ref(k)||²_Q + ||u(k)||²_R)
```

This is constructed in the `CalculateKernel()` and `CalculateGradient()` methods, which build the Hessian matrix P and gradient vector q for the OSQP solver.

**Sources:** [modules/common/math/mpc_osqp.cc:53-92](), [modules/common/math/mpc_osqp.cc:95-105]()

## Supporting Utilities

### Hermite Spline Interpolation

The `HermiteSpline` template class provides smooth trajectory interpolation for both 1D and 2D spaces, supporting cubic (N=3) and quintic (N=5) splines.

```mermaid
graph TB
    subgraph "HermiteSpline Template"
        SPLINE_3["HermiteSpline<T,3><br/>Cubic Spline"]
        SPLINE_5["HermiteSpline<T,5><br/>Quintic Spline"]
    end
    
    subgraph "Evaluation Orders"
        ORDER_0["Position (order=0)"]
        ORDER_1["Velocity (order=1)"]
        ORDER_2["Acceleration (order=2)"]
        ORDER_3["Jerk (order=3)"]
    end
    
    subgraph "Data Types"
        DOUBLE["double values"]
        EIGEN_VEC["Eigen::Vector2d"]
    end
    
    SPLINE_3 --> ORDER_0
    SPLINE_3 --> ORDER_1
    SPLINE_3 --> ORDER_2
    SPLINE_3 --> ORDER_3
    
    SPLINE_5 --> ORDER_0
    SPLINE_5 --> ORDER_1
    SPLINE_5 --> ORDER_2
    SPLINE_5 --> ORDER_3
    
    DOUBLE --> SPLINE_3
    DOUBLE --> SPLINE_5
    EIGEN_VEC --> SPLINE_3
    EIGEN_VEC --> SPLINE_5
```

The splines are used for smooth trajectory generation and interpolation between control points, ensuring continuous derivatives up to the desired order.

**Sources:** [modules/common/math/hermite_spline.h:34-201]()

### Build Configuration

The Control System dependencies are managed through Bazel build configuration, including critical external libraries:

| Dependency | Purpose | Version |
|------------|---------|---------|
| `@osqp` | Quadratic programming solver | 0.5.0 |
| `@eigen` | Linear algebra operations | Latest |
| `//modules/common/math/qp_solver` | Additional QP utilities | Internal |

**Sources:** [modules/common/math/BUILD:50-60](), [docker/build/installers/install_osqp.sh:25-31]()

---

# Page: MPC Controller

# MPC Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/build/installers/install_osqp.sh](docker/build/installers/install_osqp.sh)
- [modules/common/math/BUILD](modules/common/math/BUILD)
- [modules/common/math/hermite_spline.h](modules/common/math/hermite_spline.h)
- [modules/common/math/mpc_osqp.cc](modules/common/math/mpc_osqp.cc)
- [modules/common/math/mpc_osqp.h](modules/common/math/mpc_osqp.h)
- [modules/common/math/mpc_osqp_test.cc](modules/common/math/mpc_osqp_test.cc)

</details>



The Model Predictive Control (MPC) Controller is a subsystem of the Apollo Control System ([see 6](#6)). It generates optimal control commands by solving a constrained optimization problem that predicts future vehicle states over a finite time horizon. This page documents the implementation, mathematical formulation, and integration of the MPC Controller in Apollo.

For information about other controllers, such as the Lateral Controller, see [6.1].

## System Context and Role

The MPC Controller is one of several controller options in Apollo's Control module. It is responsible for generating control commands (such as steering, throttle, and brake) by solving a quadratic program at each control cycle.

Below is a diagram showing the relationship between the MPC Controller and other key code entities in the control pipeline:

**Diagram: "MPC Controller Integration in Apollo Control System"**
```mermaid
graph TD
    subgraph "modules/control"
        ControlComponent["ControlComponent"]
        Controller["Controller"]
        MPCController["MPCController"]
        LatController["LatController"]
        LonController["LonController"]
    end
    subgraph "modules/common/math"
        MpcOsqp["MpcOsqp (mpc_osqp.h)"]
    end
    Planning["Planning (ADCTrajectory)"] --> ControlComponent
    Localization["Localization (LocalizationEstimate)"] --> ControlComponent
    ControlComponent --> Controller
    Controller --> MPCController
    Controller --> LatController
    Controller --> LonController
    MPCController --> MpcOsqp
    LatController --> MpcOsqp
    MPCController -->|"control_cmd"| VehicleInterface["Vehicle Interface"]
    LatController -->|"steering_cmd"| VehicleInterface
    LonController -->|"throttle/brake_cmd"| VehicleInterface
    VehicleInterface -->|"ControlCommand"| Chassis["Vehicle Chassis"]
```
Sources: [modules/common/math/mpc_osqp.h](), [modules/common/math/mpc_osqp.cc]()


## Mathematical Formulation

The MPC Controller formulates the control problem as a quadratic program (QP) with the following structure:

### System Model

The vehicle dynamics are modeled as a discrete-time linear system:

```
x(k+1) = A·x(k) + B·u(k)
```
- `x(k)`: State vector at time step k
- `u(k)`: Control input at time step k
- `A`: State transition matrix
- `B`: Control input matrix

### Cost Function

The objective is to minimize the following cost over a prediction horizon N:

```
J = Σ[k=0 to N-1] [ (x(k) - x_ref)ᵀ Q (x(k) - x_ref) + u(k)ᵀ R u(k) ]
```
- `Q`: State cost matrix (penalizes deviation from reference)
- `R`: Control cost matrix (penalizes control effort)
- `x_ref`: Reference state

### Constraints

The optimization is subject to:
- System dynamics: `x(k+1) = A·x(k) + B·u(k)`
- Control input bounds: `u_lower ≤ u(k) ≤ u_upper`
- State bounds: `x_lower ≤ x(k) ≤ x_upper`

**Diagram: "MPC Optimization Problem Structure"**
```mermaid
flowchart TD
    A["System Model [x(k+1) = A·x(k) + B·u(k)]"]
    B["Cost Function [J = Σ(x-x_ref)'Q(x-x_ref) + u'Ru]"]
    C["Constraints [u_lower ≤ u ≤ u_upper; x_lower ≤ x ≤ x_upper]"]
    D["OSQP Solver"]
    E["Optimal Control Sequence"]

    A --> D
    B --> D
    C --> D
    D --> E
```
Sources: [modules/common/math/mpc_osqp.cc:94-102](), [modules/common/math/mpc_osqp.cc:107-110](), [modules/common/math/mpc_osqp.cc:180-216]()


## Implementation Details

The core implementation of the MPC Controller is provided by the `MpcOsqp` class in [modules/common/math/mpc_osqp.h](). This class encapsulates the setup and solution of the MPC problem using the OSQP solver.

### Main Code Entities

**Diagram: "MPC Controller Code Structure"**
```mermaid
classDiagram
    class "MpcOsqp" {
        +MpcOsqp(matrix_a, matrix_b, matrix_q, matrix_r, matrix_initial_x, matrix_u_lower, matrix_u_upper, matrix_x_lower, matrix_x_upper, matrix_x_ref, max_iter, horizon, eps_abs)
        +bool Solve(control_cmd)
        -CalculateKernel()
        -CalculateEqualityConstraint()
        -CalculateGradient()
        -CalculateConstraintVectors()
        -Settings()
        -Data()
        -FreeData()
    }
    class "OSQPData"
    class "OSQPSettings"
    class "OSQPWorkspace"
    "MpcOsqp" --> "OSQPData"
    "MpcOsqp" --> "OSQPSettings"
    "MpcOsqp" --> "OSQPWorkspace"
```
Sources: [modules/common/math/mpc_osqp.h:33-99](), [modules/common/math/mpc_osqp.cc]()

### Key Methods

| Method | Description |
|--------|-------------|
| `MpcOsqp::MpcOsqp(...)` | Constructor. Initializes the MPC problem with system matrices, constraints, and parameters. |
| `bool MpcOsqp::Solve(std::vector<double> *control_cmd)` | Main entry point. Solves the MPC optimization problem and outputs the optimal control command. |
| `CalculateKernel` | Sets up the quadratic cost matrix for OSQP. |
| `CalculateGradient` | Computes the linear term of the objective function. |
| `CalculateEqualityConstraint` | Formulates system dynamics constraints. |
| `CalculateConstraintVectors` | Sets up state and control bounds. |
| `Settings` | Configures OSQP solver settings. |
| `Data` | Prepares the OSQP problem data structures. |
| `FreeData` | Cleans up allocated OSQP data. |

Sources: [modules/common/math/mpc_osqp.h:33-99](), [modules/common/math/mpc_osqp.cc]()

### Execution Workflow

**Diagram: "MpcOsqp::Solve() Execution Flow"**
```mermaid
sequenceDiagram
    participant "Controller" as "ControlComponent"
    participant "MpcOsqp" as "MpcOsqp"
    participant "OSQP" as "OSQP Solver"
    "Controller"->>"MpcOsqp": Initialize with system matrices and constraints
    "Controller"->>"MpcOsqp": Call Solve()
    "MpcOsqp"->>"MpcOsqp": CalculateGradient()
    "MpcOsqp"->>"MpcOsqp": CalculateConstraintVectors()
    "MpcOsqp"->>"MpcOsqp": Data()
    "MpcOsqp"->>"MpcOsqp": Settings()
    "MpcOsqp"->>"OSQP": osqp_setup()
    "MpcOsqp"->>"OSQP": osqp_solve()
    "OSQP"->>"MpcOsqp": Solution
    "MpcOsqp"->>"MpcOsqp": Extract control_cmd
    "MpcOsqp"->>"MpcOsqp": FreeData()
    "MpcOsqp"->>"Controller": Return control_cmd
```
Sources: [modules/common/math/mpc_osqp.cc:281-340]()


## OSQP Solver Integration

The MPC Controller uses the OSQP (Operator Splitting Quadratic Program) solver to solve the quadratic program at each control cycle. OSQP is an open-source solver designed for large, sparse QPs and is integrated into Apollo as a third-party dependency.

### OSQP Problem Formulation

The MPC problem is mapped to the following standard OSQP form:

```
minimize    0.5 xᵀ P x + qᵀ x
subject to  l ≤ A x ≤ u
```
- `P`: Quadratic cost matrix (sparse)
- `q`: Linear cost vector
- `A`: Constraint matrix (sparse)
- `l`, `u`: Lower and upper bounds

The `MpcOsqp` class prepares these matrices and vectors using its internal methods, then calls the OSQP API to solve the problem.

### OSQP Integration Details

- OSQP is installed and built as part of the Apollo development environment ([docker/build/installers/install_osqp.sh]()).
- The `MpcOsqp` class uses OSQP C API types (`OSQPData`, `OSQPSettings`, `OSQPWorkspace`) directly.
- Solver settings such as maximum iterations and convergence tolerance are configurable via the `Settings()` method.
- The problem data is constructed in sparse format for efficiency.

Sources: [modules/common/math/mpc_osqp.cc:219-275](), [docker/build/installers/install_osqp.sh]()


## Example Usage Pattern

The typical usage of the MPC Controller in Apollo involves the following steps:

1. Define system matrices (`A`, `B`) for the vehicle model.
2. Define cost matrices (`Q`, `R`) for state and control penalties.
3. Specify state and control constraints.
4. Initialize the `MpcOsqp` controller with these parameters.
5. Call `Solve()` to compute the optimal control command.

This pattern is demonstrated in the test cases in [modules/common/math/mpc_osqp_test.cc:32-175]().

| Parameter                | Description                        | Example/Test Values         |
|--------------------------|------------------------------------|----------------------------|
| `matrix_a`               | System dynamics matrix             | State transition model      |
| `matrix_b`               | Control matrix                     | Control input effect        |
| `matrix_q`               | State cost matrix                  | Diagonal, state weights    |
| `matrix_r`               | Control cost matrix                | Diagonal, control weights  |
| `matrix_initial_x`       | Initial state                      | Current vehicle state      |
| `matrix_u_lower`/`upper` | Control input bounds               | Actuator min/max           |
| `matrix_x_lower`/`upper` | State bounds                       | State min/max              |
| `matrix_x_ref`           | Reference state                    | Desired trajectory         |
| `max_iter`               | Max solver iterations              | 100-500                    |
| `horizon`                | Prediction horizon                 | 10-50 steps                |
| `eps_abs`                | Convergence tolerance              | 0.001-0.01                 |

Sources: [modules/common/math/mpc_osqp_test.cc:32-82]()


## Performance and Robustness

The MPC Controller is designed for real-time operation and robustness:

- **Efficiency**: OSQP is optimized for large, sparse QPs, enabling fast solution times.
- **Convergence Control**: Solver parameters such as maximum iterations and tolerance are configurable.
- **Robustness**: The implementation handles edge cases such as non-full rank matrices and null matrices.

Test cases in [modules/common/math/mpc_osqp_test.cc:83-175]() demonstrate:
- Computation time measurement (`ComputationTimeTest`)
- Handling of non-full rank matrices (`NonFullRankMatrix`)
- Behavior with null/zero matrices (`NullMatrix`)

Sources: [modules/common/math/mpc_osqp_test.cc:83-175]()


## Integration with Apollo Control System

The MPC Controller is one of several control strategies available in the Apollo control system. It works alongside other controllers like the lateral controller to manage vehicle motion.

### Control Flow

1. The Control module receives a planned trajectory from the Planning module
2. Localization information provides the current vehicle state
3. The Control module selects appropriate controllers based on the driving scenario
4. The MPC Controller calculates optimal control commands when selected
5. The commands are sent to the vehicle chassis

By providing robust, predictive control capabilities, the MPC Controller enables Apollo to handle complex driving scenarios with stability and precision.

Sources: [modules/common/math/mpc_osqp.h:33-53]()

---

# Page: Dreamview Visualization System

# Dreamview Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/dreamview/backend/BUILD](modules/dreamview/backend/BUILD)
- [modules/dreamview/backend/common/dreamview_gflags.cc](modules/dreamview/backend/common/dreamview_gflags.cc)
- [modules/dreamview/backend/common/dreamview_gflags.h](modules/dreamview/backend/common/dreamview_gflags.h)
- [modules/dreamview/backend/dreamview.cc](modules/dreamview/backend/dreamview.cc)
- [modules/dreamview/backend/dreamview.h](modules/dreamview/backend/dreamview.h)
- [modules/dreamview/backend/hmi/hmi.cc](modules/dreamview/backend/hmi/hmi.cc)
- [modules/dreamview/backend/hmi/hmi.h](modules/dreamview/backend/hmi/hmi.h)
- [modules/dreamview/backend/hmi/hmi_worker.cc](modules/dreamview/backend/hmi/hmi_worker.cc)
- [modules/dreamview/backend/hmi/hmi_worker.h](modules/dreamview/backend/hmi/hmi_worker.h)
- [modules/dreamview/frontend/dist/app.bundle.js](modules/dreamview/frontend/dist/app.bundle.js)
- [modules/dreamview/frontend/dist/app.bundle.js.map](modules/dreamview/frontend/dist/app.bundle.js.map)
- [modules/dreamview/frontend/dist/parameters.bundle.js](modules/dreamview/frontend/dist/parameters.bundle.js)
- [modules/dreamview/frontend/dist/worker.bundle.js](modules/dreamview/frontend/dist/worker.bundle.js)
- [modules/dreamview/frontend/dist/worker.bundle.js.map](modules/dreamview/frontend/dist/worker.bundle.js.map)
- [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json](modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json)
- [modules/dreamview/proto/BUILD](modules/dreamview/proto/BUILD)

</details>



The Dreamview Visualization System is Apollo's web-based human-machine interface that provides real-time visualization of autonomous vehicle data and system control capabilities. It serves as the primary interface for developers and operators to monitor vehicle state, perception data, planning trajectories, and control the autonomous driving system.

This document covers the core visualization and HMI components. For information about the underlying communication framework, see [Core Runtime Framework (Cyber RT)](#3). For planning system details that Dreamview visualizes, see [Planning System](#5).

## System Architecture

The Dreamview system follows a client-server architecture with WebSocket-based real-time communication between a C++ backend and a React-based frontend.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Apollo System Modules"
        PERCEPTION["Perception Module"]
        PREDICTION["Prediction Module"] 
        PLANNING["Planning Module"]
        CONTROL["Control Module"]
        LOCALIZATION["Localization Module"]
        CHASSIS["Chassis Module"]
    end
    
    subgraph "Dreamview Backend"
        DREAMVIEW["Dreamview::Init()"]
        SIM_WORLD_UPDATER["SimulationWorldUpdater"]
        SIM_WORLD_SERVICE["SimulationWorldService"]
        HMI_WORKER["HMIWorker"]
        WEBSOCKET_HANDLER["WebSocketHandler"]
    end
    
    subgraph "Frontend"
        REACT_APP["React Application"]
        PROTO_BUNDLE["sim_world_proto_bundle.json"]
        WEBSOCKET_CLIENT["WebSocket Client"]
    end
    
    subgraph "User Interface"
        BROWSER["Web Browser"]
        USER["User"]
    end
    
    PERCEPTION --> SIM_WORLD_UPDATER
    PREDICTION --> SIM_WORLD_UPDATER
    PLANNING --> SIM_WORLD_UPDATER
    CONTROL --> SIM_WORLD_UPDATER
    LOCALIZATION --> SIM_WORLD_UPDATER
    CHASSIS --> HMI_WORKER
    
    SIM_WORLD_UPDATER --> SIM_WORLD_SERVICE
    SIM_WORLD_SERVICE --> WEBSOCKET_HANDLER
    HMI_WORKER --> WEBSOCKET_HANDLER
    
    WEBSOCKET_HANDLER --> WEBSOCKET_CLIENT
    WEBSOCKET_CLIENT --> REACT_APP
    REACT_APP --> PROTO_BUNDLE
    
    REACT_APP --> BROWSER
    BROWSER --> USER
    USER --> BROWSER
    BROWSER --> WEBSOCKET_CLIENT
```

Sources: [modules/dreamview/backend/dreamview.h:46-85](), [modules/dreamview/backend/dreamview.cc:40-157]()

### Core Backend Components

The backend is organized around several key components that handle data aggregation, processing, and communication:

```mermaid
graph TB
    subgraph "Dreamview Backend Architecture"
        DREAMVIEW_MAIN["Dreamview"]
        
        subgraph "Data Processing"
            SIM_WORLD_UPDATER["SimulationWorldUpdater"]
            SIM_WORLD_SERVICE["SimulationWorldService"]
            POINT_CLOUD_UPDATER["PointCloudUpdater"]
            PERCEPTION_CAMERA_UPDATER["PerceptionCameraUpdater"]
        end
        
        subgraph "Communication Layer"
            WEBSOCKET_HANDLER["WebSocketHandler"]
            MAP_WS["map_ws_"]
            POINT_CLOUD_WS["point_cloud_ws_"]
            CAMERA_WS["camera_ws_"]
            PLUGIN_WS["plugin_ws_"]
        end
        
        subgraph "Human Machine Interface"
            HMI["HMI"]
            HMI_WORKER["HMIWorker"]
        end
        
        subgraph "Services"
            MAP_SERVICE["MapService"]
            IMAGE_HANDLER["ImageHandler"]
            PLUGIN_MANAGER["PluginManager"]
        end
    end
    
    DREAMVIEW_MAIN --> SIM_WORLD_UPDATER
    DREAMVIEW_MAIN --> HMI
    DREAMVIEW_MAIN --> MAP_SERVICE
    
    SIM_WORLD_UPDATER --> SIM_WORLD_SERVICE
    SIM_WORLD_UPDATER --> WEBSOCKET_HANDLER
    
    HMI --> HMI_WORKER
    HMI_WORKER --> WEBSOCKET_HANDLER
    
    WEBSOCKET_HANDLER --> MAP_WS
    WEBSOCKET_HANDLER --> POINT_CLOUD_WS
    WEBSOCKET_HANDLER --> CAMERA_WS
    WEBSOCKET_HANDLER --> PLUGIN_WS
```

Sources: [modules/dreamview/backend/dreamview.h:64-81](), [modules/dreamview/backend/BUILD:24-44]()

## Frontend Architecture

The frontend is a React-based web application that communicates with the backend via WebSocket connections and renders real-time autonomous driving data.

### Frontend Component Structure

```mermaid
graph TB
    subgraph "Frontend Application Bundle"
        APP_BUNDLE["app.bundle.js"]
        WORKER_BUNDLE["worker.bundle.js"]
        PROTO_BUNDLE["sim_world_proto_bundle.json"]
    end
    
    subgraph "WebSocket Connections"
        SIMWORLD_WS["SimWorld WebSocket"]
        MAP_WS["Map WebSocket"]
        POINTCLOUD_WS["PointCloud WebSocket"]
        CAMERA_WS["Camera WebSocket"]
        PLUGIN_WS["Plugin WebSocket"]
    end
    
    subgraph "Data Processing"
        PROTO_PARSER["Protocol Buffer Parser"]
        DATA_TRANSFORMER["Data Transformer"]
        REAL_TIME_UPDATER["Real-time Data Updater"]
    end
    
    subgraph "Visualization Components"
        MAP_RENDERER["Map Renderer"]
        OBJECT_RENDERER["Object Renderer"]
        TRAJECTORY_RENDERER["Trajectory Renderer"]
        POINTCLOUD_RENDERER["Point Cloud Renderer"]
        HMI_CONTROLS["HMI Controls"]
    end
    
    APP_BUNDLE --> SIMWORLD_WS
    APP_BUNDLE --> MAP_WS
    APP_BUNDLE --> POINTCLOUD_WS
    APP_BUNDLE --> CAMERA_WS
    APP_BUNDLE --> PLUGIN_WS
    
    PROTO_BUNDLE --> PROTO_PARSER
    SIMWORLD_WS --> PROTO_PARSER
    PROTO_PARSER --> DATA_TRANSFORMER
    DATA_TRANSFORMER --> REAL_TIME_UPDATER
    
    REAL_TIME_UPDATER --> MAP_RENDERER
    REAL_TIME_UPDATER --> OBJECT_RENDERER
    REAL_TIME_UPDATER --> TRAJECTORY_RENDERER
    REAL_TIME_UPDATER --> POINTCLOUD_RENDERER
    REAL_TIME_UPDATER --> HMI_CONTROLS
```

Sources: [modules/dreamview/frontend/dist/app.bundle.js:1-10](), [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json:1-50]()

## HMI System

The Human Machine Interface (HMI) system provides comprehensive control capabilities for the autonomous driving system, handling mode changes, module control, and system configuration.

### HMI Architecture

```mermaid
graph TB
    subgraph "HMI Frontend"
        WEB_UI["Web UI Controls"]
        ACTION_HANDLER["HMI Action Handler"]
        STATUS_DISPLAY["Status Display"]
    end
    
    subgraph "HMI Backend"
        HMI_CLASS["HMI"]
        HMI_WORKER["HMIWorker"]
        STATUS_UPDATE_HANDLER["StatusUpdateHandler"]
    end
    
    subgraph "HMI Worker Functions"
        TRIGGER_ACTION["Trigger(HMIAction)"]
        CHANGE_MODE["ChangeMode()"]
        START_MODULE["StartModule()"]
        STOP_MODULE["StopModule()"]
        CHANGE_MAP["ChangeMap()"]
        CHANGE_VEHICLE["ChangeVehicle()"]
    end
    
    subgraph "System Integration"
        CYBER_NODES["Cyber RT Nodes"]
        MODULE_MANAGERS["Module Managers"]
        SYSTEM_STATUS["SystemStatus Reader"]
    end
    
    WEB_UI --> ACTION_HANDLER
    ACTION_HANDLER --> HMI_CLASS
    HMI_CLASS --> HMI_WORKER
    
    HMI_WORKER --> TRIGGER_ACTION
    TRIGGER_ACTION --> CHANGE_MODE
    TRIGGER_ACTION --> START_MODULE
    TRIGGER_ACTION --> STOP_MODULE
    TRIGGER_ACTION --> CHANGE_MAP
    TRIGGER_ACTION --> CHANGE_VEHICLE
    
    HMI_WORKER --> STATUS_UPDATE_HANDLER
    STATUS_UPDATE_HANDLER --> STATUS_DISPLAY
    
    HMI_WORKER --> SYSTEM_STATUS
    SYSTEM_STATUS --> CYBER_NODES
    START_MODULE --> MODULE_MANAGERS
    STOP_MODULE --> MODULE_MANAGERS
```

Sources: [modules/dreamview/backend/hmi/hmi_worker.h:56-185](), [modules/dreamview/backend/hmi/hmi_worker.cc:94-118]()

### HMI Action Processing

The HMI system supports various actions for system control. The key action types and their processing are:

| HMI Action | Purpose | Handler Method |
|------------|---------|----------------|
| `CHANGE_MODE` | Switch between different driving modes | `HMIWorker::ChangeMode()` |
| `START_MODULE` | Start a specific Apollo module | `HMIWorker::StartModule()` |
| `STOP_MODULE` | Stop a specific Apollo module | `HMIWorker::StopModule()` |
| `CHANGE_MAP` | Load a different HD map | `HMIWorker::ChangeMap()` |
| `CHANGE_VEHICLE` | Switch vehicle configuration | `HMIWorker::ChangeVehicle()` |
| `SETUP_MODE` | Initialize current mode | `HMIWorker::SetupMode()` |
| `RESET_MODE` | Reset current mode | `HMIWorker::ResetMode()` |

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:276-356]()

## Simulation World Service

The Simulation World Service is the core component that aggregates data from various Apollo modules and provides a unified view of the autonomous vehicle's world model.

### Data Aggregation Flow

```mermaid
graph LR
    subgraph "Input Data Sources"
        CHASSIS_DATA["Chassis Data"]
        LOCALIZATION_DATA["Localization Data"]
        PERCEPTION_DATA["Perception Data"]
        PREDICTION_DATA["Prediction Data"]
        PLANNING_DATA["Planning Data"]
        CONTROL_DATA["Control Data"]
        ROUTING_DATA["Routing Data"]
    end
    
    subgraph "Simulation World Service"
        SIM_WORLD_SERVICE["SimulationWorldService"]
        DATA_AGGREGATOR["Data Aggregator"]
        OBJECT_PROCESSOR["Object Processor"]
        TRAJECTORY_PROCESSOR["Trajectory Processor"]
    end
    
    subgraph "Output Data"
        SIM_WORLD_PROTO["SimWorld Proto"]
        WEBSOCKET_DATA["WebSocket Data"]
        JSON_OUTPUT["JSON Output"]
    end
    
    CHASSIS_DATA --> SIM_WORLD_SERVICE
    LOCALIZATION_DATA --> SIM_WORLD_SERVICE
    PERCEPTION_DATA --> SIM_WORLD_SERVICE
    PREDICTION_DATA --> SIM_WORLD_SERVICE
    PLANNING_DATA --> SIM_WORLD_SERVICE
    CONTROL_DATA --> SIM_WORLD_SERVICE
    ROUTING_DATA --> SIM_WORLD_SERVICE
    
    SIM_WORLD_SERVICE --> DATA_AGGREGATOR
    DATA_AGGREGATOR --> OBJECT_PROCESSOR
    DATA_AGGREGATOR --> TRAJECTORY_PROCESSOR
    
    OBJECT_PROCESSOR --> SIM_WORLD_PROTO
    TRAJECTORY_PROCESSOR --> SIM_WORLD_PROTO
    SIM_WORLD_PROTO --> WEBSOCKET_DATA
    WEBSOCKET_DATA --> JSON_OUTPUT
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.h:1-50](), [modules/dreamview/backend/simulation_world/simulation_world_updater.h:1-50]()

### Protocol Buffer Data Schema

The frontend uses a comprehensive Protocol Buffer schema to handle real-time data from the backend:

```mermaid
graph TB
    subgraph "Core Data Types"
        POLYGON_POINT["PolygonPoint"]
        OBJECT["Object"]
        PREDICTION["Prediction"]
        DECISION["Decision"]
    end
    
    subgraph "Object Properties"
        ID["id: string"]
        POSITION["positionX, positionY"]
        HEADING["heading: double"]
        SPEED["speed: double"]
        DIMENSIONS["length, width, height"]
        TYPE["type: Type"]
        SUBTYPE["subType: SubType"]
    end
    
    subgraph "Prediction Data"
        PROBABILITY["probability: double"]
        TRAJECTORY["predictedTrajectory[]"]
    end
    
    subgraph "Decision Data"
        DECISION_TYPE["type: IGNORE|STOP|NUDGE|YIELD|OVERTAKE|FOLLOW|SIDEPASS"]
        STOP_REASON["stopReason: StopReasonCode"]
        POLYGON_POINTS["polygonPoint[]"]
    end
    
    OBJECT --> ID
    OBJECT --> POSITION
    OBJECT --> HEADING
    OBJECT --> SPEED
    OBJECT --> DIMENSIONS
    OBJECT --> TYPE
    OBJECT --> SUBTYPE
    
    PREDICTION --> PROBABILITY
    PREDICTION --> TRAJECTORY
    TRAJECTORY --> POLYGON_POINT
    
    DECISION --> DECISION_TYPE
    DECISION --> STOP_REASON
    DECISION --> POLYGON_POINTS
    POLYGON_POINTS --> POLYGON_POINT
```

Sources: [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json:137-346]()

## WebSocket Communication

Dreamview uses multiple WebSocket connections for real-time data streaming between backend and frontend components.

### WebSocket Handler Architecture

```mermaid
graph TB
    subgraph "WebSocket Handlers"
        MAIN_WS["WebSocketHandler('SimWorld')"]
        MAP_WS["WebSocketHandler('Map')"]
        POINT_CLOUD_WS["WebSocketHandler('PointCloud')"]
        CAMERA_WS["WebSocketHandler('Camera')"]
        PLUGIN_WS["WebSocketHandler('Plugin')"]
    end
    
    subgraph "Backend Services"
        SIM_WORLD_UPDATER["SimulationWorldUpdater"]
        MAP_SERVICE["MapService"]
        POINT_CLOUD_UPDATER["PointCloudUpdater"]
        PERCEPTION_CAMERA_UPDATER["PerceptionCameraUpdater"]
        PLUGIN_MANAGER["PluginManager"]
        HMI["HMI"]
    end
    
    subgraph "CivetServer"
        SERVER["CivetServer"]
        WEBSOCKET_ENDPOINTS["/websocket<br/>/map<br/>/pointcloud<br/>/camera<br/>/plugin"]
    end
    
    SIM_WORLD_UPDATER --> MAIN_WS
    MAP_SERVICE --> MAP_WS
    POINT_CLOUD_UPDATER --> POINT_CLOUD_WS
    PERCEPTION_CAMERA_UPDATER --> CAMERA_WS
    PLUGIN_MANAGER --> PLUGIN_WS
    HMI --> MAIN_WS
    
    MAIN_WS --> SERVER
    MAP_WS --> SERVER
    POINT_CLOUD_WS --> SERVER
    CAMERA_WS --> SERVER
    PLUGIN_WS --> SERVER
    
    SERVER --> WEBSOCKET_ENDPOINTS
```

Sources: [modules/dreamview/backend/dreamview.cc:87-114](), [modules/dreamview/backend/common/dreamview_gflags.h:27-37]()

### Message Flow and Data Types

The WebSocket communication handles various types of real-time data:

| WebSocket Channel | Data Type | Update Frequency | Purpose |
|------------------|-----------|------------------|---------|
| `/websocket` | SimWorld JSON | High (10-30 Hz) | Main simulation data, objects, trajectories |
| `/map` | Map data | On-demand | HD map tiles and routing information |
| `/pointcloud` | Point cloud data | Medium (5-10 Hz) | LiDAR point cloud visualization |
| `/camera` | Camera images | Medium (5-15 Hz) | Camera feed and perception results |
| `/plugin` | Plugin data | Variable | Extension data from plugins |

Sources: [modules/dreamview/backend/common/dreamview_gflags.cc:49-51](), [modules/dreamview/backend/dreamview.cc:110-114]()

## Configuration and Deployment

### Static File Serving

Dreamview serves static frontend assets through CivetServer configuration:

```mermaid
graph LR
    subgraph "Static Assets"
        FRONTEND_DIST["modules/dreamview/frontend/dist/"]
        APP_BUNDLE["app.bundle.js"]
        WORKER_BUNDLE["worker.bundle.js"]
        PARAMETERS_BUNDLE["parameters.bundle.js"]
        HTML_FILES["HTML files"]
        CSS_FILES["CSS files"]
    end
    
    subgraph "CivetServer Configuration"
        DOCUMENT_ROOT["document_root: FLAGS_static_file_dir"]
        LISTENING_PORTS["listening_ports: FLAGS_server_ports"]
        SSL_CERT["ssl_certificate: FLAGS_ssl_certificate"]
        TIMEOUT_CONFIG["websocket_timeout_ms<br/>request_timeout_ms"]
    end
    
    subgraph "Server Options"
        KEEP_ALIVE["enable_keep_alive: yes"]
        TCP_NODELAY["tcp_nodelay: 1"]
        KEEP_ALIVE_TIMEOUT["keep_alive_timeout_ms: 500"]
    end
    
    FRONTEND_DIST --> DOCUMENT_ROOT
    APP_BUNDLE --> FRONTEND_DIST
    WORKER_BUNDLE --> FRONTEND_DIST
    PARAMETERS_BUNDLE --> FRONTEND_DIST
    HTML_FILES --> FRONTEND_DIST
    CSS_FILES --> FRONTEND_DIST
    
    DOCUMENT_ROOT --> LISTENING_PORTS
    LISTENING_PORTS --> SSL_CERT
    SSL_CERT --> TIMEOUT_CONFIG
    TIMEOUT_CONFIG --> KEEP_ALIVE
    KEEP_ALIVE --> TCP_NODELAY
    TCP_NODELAY --> KEEP_ALIVE_TIMEOUT
```

Sources: [modules/dreamview/backend/dreamview.cc:72-87](), [modules/dreamview/backend/common/dreamview_gflags.cc:28-30]()

### Key Configuration Flags

The system behavior is controlled by various configuration flags:

| Flag | Default Value | Purpose |
|------|---------------|---------|
| `FLAGS_static_file_dir` | `"modules/dreamview/frontend/dist"` | Frontend asset directory |
| `FLAGS_server_ports` | `"8899"` | HTTP/WebSocket server ports |
| `FLAGS_websocket_timeout_ms` | `"36000000"` | WebSocket connection timeout |
| `FLAGS_sim_map_radius` | Various | Simulation map loading radius |
| `FLAGS_dreamview_worker_num` | Various | Number of worker threads |

Sources: [modules/dreamview/backend/common/dreamview_gflags.cc:28-98](), [modules/dreamview/backend/common/dreamview_gflags.h:27-58]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/dreamview/frontend/assets/images/icons/download.png](modules/dreamview/frontend/assets/images/icons/download.png)
- [modules/dreamview/frontend/assets/images/icons/loading.png](modules/dreamview/frontend/assets/images/icons/loading.png)
- [modules/dreamview/frontend/dist/app.bundle.js](modules/dreamview/frontend/dist/app.bundle.js)
- [modules/dreamview/frontend/dist/app.bundle.js.map](modules/dreamview/frontend/dist/app.bundle.js.map)
- [modules/dreamview/frontend/dist/parameters.bundle.js](modules/dreamview/frontend/dist/parameters.bundle.js)
- [modules/dreamview/frontend/dist/worker.bundle.js](modules/dreamview/frontend/dist/worker.bundle.js)
- [modules/dreamview/frontend/dist/worker.bundle.js.map](modules/dreamview/frontend/dist/worker.bundle.js.map)
- [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json](modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json)
- [modules/dreamview/frontend/src/components/DataProfile/LocalDynamicModelsItem.js](modules/dreamview/frontend/src/components/DataProfile/LocalDynamicModelsItem.js)
- [modules/dreamview/frontend/src/components/DataProfile/LocalRecordItem.js](modules/dreamview/frontend/src/components/DataProfile/LocalRecordItem.js)
- [modules/dreamview/frontend/src/components/DataProfile/RemoteResourseItem.js](modules/dreamview/frontend/src/components/DataProfile/RemoteResourseItem.js)
- [modules/dreamview/frontend/src/components/DataProfile/RemoteResourseItemStatus.js](modules/dreamview/frontend/src/components/DataProfile/RemoteResourseItemStatus.js)
- [modules/dreamview/frontend/src/components/DataProfile/V2xList.js](modules/dreamview/frontend/src/components/DataProfile/V2xList.js)
- [modules/dreamview/frontend/src/components/DataProfile/VehicleListItem.js](modules/dreamview/frontend/src/components/DataProfile/VehicleListItem.js)
- [modules/dreamview/frontend/src/components/DataProfile/index.js](modules/dreamview/frontend/src/components/DataProfile/index.js)
- [modules/dreamview/frontend/src/components/Layouts/MainView.js](modules/dreamview/frontend/src/components/Layouts/MainView.js)
- [modules/dreamview/frontend/src/store/studio_connector.js](modules/dreamview/frontend/src/store/studio_connector.js)
- [modules/dreamview/frontend/src/store/websocket/websocket_camera.js](modules/dreamview/frontend/src/store/websocket/websocket_camera.js)
- [modules/dreamview/frontend/src/store/websocket/websocket_plugin.js](modules/dreamview/frontend/src/store/websocket/websocket_plugin.js)
- [modules/dreamview/frontend/src/styles/main.scss](modules/dreamview/frontend/src/styles/main.scss)
- [modules/dreamview/frontend/src/utils/vehicleInfoMap.js](modules/dreamview/frontend/src/utils/vehicleInfoMap.js)
- [tools/bazel.rc](tools/bazel.rc)
- [tools/platform/BUILD](tools/platform/BUILD)
- [tools/platform/build_defs.bzl](tools/platform/build_defs.bzl)

</details>



This document describes the frontend architecture of Apollo's Dreamview visualization system. Dreamview is a React-based web application that provides real-time visualization and control interfaces for the Apollo autonomous driving platform. It handles real-time data streams, user interactions, and provides a comprehensive dashboard for monitoring and controlling autonomous vehicle operations.

For information about the backend services that provide data to this frontend, see [Dreamview Visualization System](#7). For details about the human-machine interface backend, see [HMI System](#7.2).

## Overview and Technology Stack

The Dreamview frontend is built as a modern single-page application using React and MobX for state management. The architecture emphasizes real-time data processing, modular component design, and efficient WebSocket-based communication with Apollo's backend services.

```mermaid
graph TB
    subgraph "Frontend Application"
        APP["app.bundle.js<br/>Main React Application"]
        WORKER["worker.bundle.js<br/>Web Worker"]
        PARAMS["parameters.bundle.js<br/>Configuration Parameters"]
    end
    
    subgraph "Data Layer"
        PROTO["sim_world_proto_bundle.json<br/>Protocol Buffer Definitions"]
        WS_MAIN["WebSocket Main<br/>Core data stream"]
        WS_PLUGIN["PluginWebSocketEndpoint<br/>Plugin communications"]
        WS_CAMERA["CameraDataWebSocketEndpoint<br/>Camera data stream"]
    end
    
    subgraph "UI Components"
        DATA_PROFILE["DataProfile<br/>Resource management"]
        MAIN_VIEW["MainView<br/>Primary visualization"]
        LAYOUTS["Layout Components<br/>UI structure"]
    end
    
    subgraph "State Management"
        STORE["MobX Store<br/>Application state"]
        STUDIO["StudioConnector<br/>Remote resource state"]
    end
    
    APP --> WORKER
    APP --> DATA_PROFILE
    APP --> MAIN_VIEW
    APP --> LAYOUTS
    
    WORKER --> PROTO
    WS_MAIN --> STORE
    WS_PLUGIN --> STUDIO
    WS_CAMERA --> STORE
    
    DATA_PROFILE --> WS_PLUGIN
    MAIN_VIEW --> STORE
```

**Frontend Technology Stack**
- **Framework**: React with MobX for reactive state management
- **Build System**: Webpack with multiple bundle outputs
- **Styling**: SCSS with responsive design patterns
- **Data Format**: Protocol Buffers for structured data exchange
- **Communication**: WebSocket connections for real-time data streams
- **Worker Threads**: Web Workers for background data processing

Sources: [modules/dreamview/frontend/dist/app.bundle.js:1](), [modules/dreamview/frontend/dist/worker.bundle.js:1](), [modules/dreamview/frontend/src/components/DataProfile/index.js:1-52](), [modules/dreamview/frontend/src/store/websocket/websocket_plugin.js:1-11]()

## Core Application Structure

The frontend is organized into distinct bundles and modules, each serving specific architectural purposes:

```mermaid
graph LR
    subgraph "Entry Points"
        APP_BUNDLE["app.bundle.js<br/>Main application<br/>React components<br/>UI logic"]
        WORKER_BUNDLE["worker.bundle.js<br/>Background processing<br/>Protocol buffer handling<br/>Data transformation"]
        PARAMS_BUNDLE["parameters.bundle.js<br/>Configuration<br/>System parameters"]
    end
    
    subgraph "Data Processing"
        PROTO_DEFS["sim_world_proto_bundle.json<br/>PolygonPoint<br/>Prediction<br/>Decision<br/>Object<br/>SimulationWorld"]
        WEBWORKER["Web Worker<br/>postMessage API<br/>Protocol buffer parsing"]
    end
    
    subgraph "Communication Layer" 
        WS_ENDPOINTS["WebSocket Endpoints<br/>websocket_plugin.js<br/>websocket_camera.js<br/>Real-time data streams"]
    end
    
    APP_BUNDLE --> WEBWORKER
    WORKER_BUNDLE --> PROTO_DEFS
    WEBWORKER --> WS_ENDPOINTS
    WS_ENDPOINTS --> PROTO_DEFS
```

**Bundle Architecture**:
- **`app.bundle.js`**: Contains the main React application, UI components, and user interaction logic
- **`worker.bundle.js`**: Handles background data processing, protocol buffer parsing, and heavy computational tasks
- **`parameters.bundle.js`**: Manages configuration parameters and system settings

**Data Model Structure**: The frontend uses Protocol Buffer definitions for structured data exchange, with key message types including:
- `PolygonPoint`: Geometric point data with Gaussian information
- `Prediction`: Trajectory predictions with probability values  
- `Decision`: Planning decisions with position and heading data
- `Object`: Vehicle and obstacle representations
- `SimulationWorld`: Complete world state container

Sources: [modules/dreamview/frontend/dist/app.bundle.js:1](), [modules/dreamview/frontend/dist/worker.bundle.js:1](), [modules/dreamview/frontend/proto_bundle/sim_world_proto_bundle.json:1-50](), [modules/dreamview/frontend/src/store/websocket/websocket_camera.js:1-12]()

## WebSocket Communication Architecture

The frontend establishes multiple WebSocket connections to handle different data streams and maintain real-time communication with Apollo's backend services:

```mermaid
graph TB
    subgraph "WebSocket Endpoints"
        WS_PLUGIN["PluginWebSocketEndpoint<br/>serverAddr<br/>websocket<br/>worker"]
        WS_CAMERA["CameraDataWebSocketEndpoint<br/>serverAddr<br/>websocket<br/>cameraDataUpdatePeriodMs"]
        WS_MAIN["Main WebSocket<br/>Core data stream"]
    end
    
    subgraph "Message Processing"
        WORKER["Web Worker<br/>postMessage<br/>Protocol buffer parsing"]
        MSG_HANDLER["Message Handlers<br/>StudioConnectorCertStatus<br/>GetScenarioSetListSuccess<br/>DownloadScenarioSet<br/>CameraData"]
    end
    
    subgraph "State Updates"
        STORE_MAIN["STORE<br/>Main application state"]
        STUDIO_CONN["StudioConnector<br/>Remote resource management<br/>Certificate validation"]
        CAMERA_DATA["CameraData<br/>Image processing<br/>Coordinate transformation"]
    end
    
    WS_PLUGIN --> WORKER
    WS_CAMERA --> WORKER
    WORKER --> MSG_HANDLER
    
    MSG_HANDLER --> STORE_MAIN
    MSG_HANDLER --> STUDIO_CONN
    MSG_HANDLER --> CAMERA_DATA
    
    WS_PLUGIN -.->|"checkWsConnection()<br/>initialize()"| WS_PLUGIN
    WS_CAMERA -.->|"startCamera()<br/>stopCamera()"| WS_CAMERA
```

**WebSocket Connection Management**:

**PluginWebSocketEndpoint** [`modules/dreamview/frontend/src/store/websocket/websocket_plugin.js:5-11`]():
- Manages connections to plugin services
- Handles certificate validation and authentication
- Processes scenario set and dynamic model data
- Implements automatic reconnection logic

**CameraDataWebSocketEndpoint** [`modules/dreamview/frontend/src/store/websocket/websocket_camera.js:6-12`]():
- Dedicated camera data stream with 100ms update intervals
- Integrates with renderer coordinate systems
- Supports camera view toggling based on user preferences

**Message Flow**: All WebSocket endpoints utilize Web Workers for message processing, ensuring UI responsiveness during heavy data operations. Messages are typed and routed to appropriate state management handlers.

Sources: [modules/dreamview/frontend/src/store/websocket/websocket_plugin.js:12-48](), [modules/dreamview/frontend/src/store/websocket/websocket_camera.js:14-48](), [modules/dreamview/frontend/src/store/websocket/websocket_camera.js:50-69]()

## Component Architecture and Data Flow

The frontend implements a modular component architecture with clear separation between presentation and data management layers:

```mermaid
graph TB
    subgraph "Main Application Components"
        DATA_PROFILE["DataProfile<br/>@inject('store')<br/>@observer<br/>Resource management interface"]
        MAIN_VIEW["MainView<br/>Primary visualization<br/>Scene rendering<br/>Navigation controls"]
        LAYOUTS["Layout Components<br/>Header<br/>Pane containers<br/>Responsive design"]
    end
    
    subgraph "Data Profile Sub-Components"
        LOCAL_SCENARIO["LocalScenarioSetItem<br/>Local scenario management"]
        LOCAL_RECORD["LocalRecordItem<br/>Record playback controls<br/>Download status<br/>Delete operations"]
        LOCAL_DYNAMIC["LocalDynamicModelsItem<br/>Dynamic model selection"]
        REMOTE_RESOURCE["RemoteResourseItem<br/>Cloud resource management<br/>Download operations"]
        VEHICLE_LIST["VehicleListItem<br/>Vehicle registration<br/>Status management"]
        V2X_LIST["V2xList<br/>V2X device management<br/>Configuration upload"]
    end
    
    subgraph "State Management"
        MOBX_STORE["MobX Store<br/>Observable state<br/>Reactive updates"]
        STUDIO_CONNECTOR["StudioConnector<br/>@observable scenarioSet<br/>@observable remoteScenarioSetList<br/>@observable vehicleInfoList"]
    end
    
    DATA_PROFILE --> LOCAL_SCENARIO
    DATA_PROFILE --> LOCAL_RECORD
    DATA_PROFILE --> LOCAL_DYNAMIC
    DATA_PROFILE --> REMOTE_RESOURCE
    DATA_PROFILE --> VEHICLE_LIST
    DATA_PROFILE --> V2X_LIST
    
    LOCAL_RECORD --> MOBX_STORE
    REMOTE_RESOURCE --> STUDIO_CONNECTOR
    VEHICLE_LIST --> STUDIO_CONNECTOR
    
    MOBX_STORE -.->|"@observer<br/>Reactive updates"| DATA_PROFILE
    STUDIO_CONNECTOR -.->|"@inject('store')<br/>Dependency injection"| DATA_PROFILE
```

**Component Hierarchy and Responsibilities**:

**DataProfile Component** [`modules/dreamview/frontend/src/components/DataProfile/index.js:22-52`](): 
- Root component for resource management interface
- Manages tab-based navigation between different resource types
- Implements throttled update mechanisms for data synchronization
- Integrates with both main WebSocket and plugin WebSocket endpoints

**Local Resource Components**:
- **LocalRecordItem** [`modules/dreamview/frontend/src/components/DataProfile/LocalRecordItem.js:29-38`](): Handles record playback, download status tracking, and deletion operations
- **LocalDynamicModelsItem** [`modules/dreamview/frontend/src/components/DataProfile/LocalDynamicModelsItem.js:22-26`](): Manages dynamic model selection and deletion
- **LocalScenarioSetItem**: Provides local scenario set management capabilities

**Remote Resource Components**:
- **RemoteResourseItem** [`modules/dreamview/frontend/src/components/DataProfile/RemoteResourseItem.js:20-22`](): Manages cloud-based resource downloads and status tracking
- **VehicleListItem** [`modules/dreamview/frontend/src/components/DataProfile/VehicleListItem.js:12-22`](): Handles vehicle registration and status management
- **V2xList** [`modules/dreamview/frontend/src/components/DataProfile/V2xList.js:14-37`](): Manages V2X device configuration and communication

Sources: [modules/dreamview/frontend/src/components/DataProfile/index.js:54-68](), [modules/dreamview/frontend/src/components/DataProfile/LocalRecordItem.js:29-38](), [modules/dreamview/frontend/src/components/DataProfile/RemoteResourseItem.js:20-35](), [modules/dreamview/frontend/src/components/Layouts/MainView.js:1-16]()

## State Management and Data Stores

The frontend employs MobX for reactive state management, with specialized store classes handling different aspects of application state:

```mermaid
graph TB
    subgraph "State Management Architecture"
        MAIN_STORE["Main MobX Store<br/>Central application state<br/>Options and preferences<br/>HMI state"]
        
        STUDIO_CONNECTOR["StudioConnector<br/>@observable scenarioSet<br/>@observable currentScenarioSetId<br/>@observable remoteScenarioSetList<br/>@observable vehicleInfoList<br/>@observable certificateStatus"]
        
        CAMERA_DATA["CameraData Store<br/>Image processing<br/>Coordinate transformation<br/>Renderer integration"]
        
        HMI_STATE["HMI State<br/>@observable currentRecordId<br/>@observable records<br/>@observable dynamicModels<br/>@observable currentDynamicModel"]
    end
    
    subgraph "State Actions"
        CERT_VALIDATION["Certificate Validation<br/>@action checkCertificate<br/>Status management"]
        RESOURCE_MGMT["Resource Management<br/>@action updateRemoteScenarioSetList<br/>@action updateRemoteScenarioSetStatus<br/>@action updateVehicleInfo"]
        DOWNLOAD_MGMT["Download Management<br/>Status tracking<br/>Progress monitoring<br/>Error handling"]
    end
    
    subgraph "WebSocket Integration"
        WS_PLUGIN_STORE["Plugin WebSocket<br/>STORE.studioConnector updates<br/>Certificate status<br/>Resource synchronization"]
        WS_CAMERA_STORE["Camera WebSocket<br/>STORE.cameraData updates<br/>Real-time image data"]
    end
    
    MAIN_STORE --> STUDIO_CONNECTOR
    MAIN_STORE --> CAMERA_DATA
    MAIN_STORE --> HMI_STATE
    
    STUDIO_CONNECTOR --> CERT_VALIDATION
    STUDIO_CONNECTOR --> RESOURCE_MGMT
    STUDIO_CONNECTOR --> DOWNLOAD_MGMT
    
    WS_PLUGIN_STORE --> STUDIO_CONNECTOR
    WS_CAMERA_STORE --> CAMERA_DATA
```

**Store Structure and Observables**:

**StudioConnector** [`modules/dreamview/frontend/src/store/studio_connector.js:3-18`]():
- `@observable scenarioSet`: Local scenario collections
- `@observable currentScenarioSetId`: Active scenario selection
- `@observable remoteScenarioSetList`: Cloud-based resources
- `@observable vehicleInfoList`: Vehicle registration data
- `@observable certificateStatus`: Authentication state

**State Update Patterns**:
The stores implement reactive patterns where WebSocket message handlers trigger `@action` methods that update observable properties. Components decorated with `@observer` automatically re-render when relevant observables change.

**Certificate and Authentication Flow** [`modules/dreamview/frontend/src/store/websocket/websocket_plugin.js:50-58`]():
```
checkCertificate() → StudioConnectorCertStatus message → 
STORE.studioConnector.checkCertificate(status) → 
Conditional resource loading (getScenarioSetList, getDynamicsModelList, getRecordList)
```

**Resource Management Actions**:
- `updateRemoteScenarioSetList()`: Synchronizes cloud resource availability
- `updateRemoteScenarioSetStatus()`: Tracks download progress and completion
- `updateVehicleInfo()`: Manages vehicle registration and status updates

Sources: [modules/dreamview/frontend/src/store/studio_connector.js:1-18](), [modules/dreamview/frontend/src/store/websocket/websocket_plugin.js:44-78](), [modules/dreamview/frontend/src/store/websocket/websocket_camera.js:31-43]()

## Styling and Responsive Design System

The frontend implements a comprehensive SCSS-based styling system with responsive design patterns and theming support:

```mermaid
graph TB
    subgraph "SCSS Architecture"
        MAIN_SCSS["main.scss<br/>Primary stylesheet<br/>Layout definitions<br/>Component styles"]
        
        MEDIA_QUERIES["@import media-queries<br/>Responsive breakpoints<br/>small-screen mixins"]
        
        COMMON["@import common<br/>Shared utilities<br/>Common patterns"]
        
        VARIABLES["SCSS Variables<br/>$min-main-view-width: 600<br/>$side-bar-width: (small: 80, large: 90)<br/>$header-height: (small: 55, large: 60)"]
    end
    
    subgraph "Layout System"
        HEADER["Header Layout<br/>.header<br/>.apollo-logo<br/>.header-button"]
        
        PANE_CONTAINER["Pane Container<br/>.pane-container<br/>.left-pane<br/>.right-pane"]
        
        MAIN_VIEW_LAYOUT["Main View<br/>.dreamview-body<br/>.main-view<br/>min-width constraints"]
        
        RESPONSIVE["Responsive Components<br/>@include small-screen<br/>Adaptive sizing<br/>Mobile optimization"]
    end
    
    subgraph "UI Components"
        MONITOR_ITEMS["Monitor Items<br/>@mixin monitor-item-common-properties<br/>.icon, .text, .time<br/>.alert, .warn"]
        
        SCROLLBARS["Custom Scrollbars<br/>::-webkit-scrollbar<br/>::-webkit-scrollbar-track<br/>::-webkit-scrollbar-thumb"]
        
        SELECTORS["Form Elements<br/>.selector<br/>.arrow<br/>Custom dropdown styling"]
    end
    
    MAIN_SCSS --> MEDIA_QUERIES
    MAIN_SCSS --> COMMON
    MAIN_SCSS --> VARIABLES
    
    VARIABLES --> HEADER
    VARIABLES --> PANE_CONTAINER
    VARIABLES --> MAIN_VIEW_LAYOUT
    
    HEADER --> RESPONSIVE
    PANE_CONTAINER --> RESPONSIVE
    MAIN_VIEW_LAYOUT --> RESPONSIVE
    
    MAIN_SCSS --> MONITOR_ITEMS
    MAIN_SCSS --> SCROLLBARS
    MAIN_SCSS --> SELECTORS
```

**Design System Variables** [`modules/dreamview/frontend/src/styles/main.scss:4-14`]():
```scss
$min-main-view-width: 600;
$side-bar-width: ('small': 80, 'large': 90);
$header-height: ('small': 55, 'large': 60);
```

**Responsive Design Patterns**:
- **Small Screen Adaptations**: Font size reduction from 16px to 14px, layout adjustments for mobile devices
- **Flexible Layout System**: CSS Grid and Flexbox for adaptive component positioning
- **Breakpoint Management**: Centralized media query system for consistent responsive behavior

**Component Styling Patterns**:
- **Monitor Item Mixin** [`modules/dreamview/frontend/src/styles/main.scss:16-69`](): Standardized styling for status display components with icon, text, and timestamp layouts
- **Custom Scrollbar Styling** [`modules/dreamview/frontend/src/styles/main.scss:96-115`](): Webkit-specific scrollbar customization for consistent visual experience
- **Form Element Customization** [`modules/dreamview/frontend/src/styles/main.scss:162-211`](): Custom dropdown and selector styling with Apollo branding

**Color System and Theming**:
- **Background**: `#14171A` (primary), `#1D2226` (secondary)
- **Accent Colors**: `#30A5FF` (primary blue), `#D7466F` (alert red), `#A3842D` (warning yellow)
- **Text Colors**: `#FFFFFF` (primary), `#666666` (secondary)

Sources: [modules/dreamview/frontend/src/styles/main.scss:1-14](), [modules/dreamview/frontend/src/styles/main.scss:16-69](), [modules/dreamview/frontend/src/styles/main.scss:117-230](), [modules/dreamview/frontend/src/styles/main.scss:232-285]()

---

# Page: HMI System

# HMI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/dreamview/backend/BUILD](modules/dreamview/backend/BUILD)
- [modules/dreamview/backend/common/dreamview_gflags.cc](modules/dreamview/backend/common/dreamview_gflags.cc)
- [modules/dreamview/backend/common/dreamview_gflags.h](modules/dreamview/backend/common/dreamview_gflags.h)
- [modules/dreamview/backend/dreamview.cc](modules/dreamview/backend/dreamview.cc)
- [modules/dreamview/backend/dreamview.h](modules/dreamview/backend/dreamview.h)
- [modules/dreamview/backend/hmi/hmi.cc](modules/dreamview/backend/hmi/hmi.cc)
- [modules/dreamview/backend/hmi/hmi.h](modules/dreamview/backend/hmi/hmi.h)
- [modules/dreamview/backend/hmi/hmi_worker.cc](modules/dreamview/backend/hmi/hmi_worker.cc)
- [modules/dreamview/backend/hmi/hmi_worker.h](modules/dreamview/backend/hmi/hmi_worker.h)
- [modules/dreamview/proto/BUILD](modules/dreamview/proto/BUILD)

</details>



The HMI (Human-Machine Interface) System provides the backend interface for controlling and monitoring Apollo's autonomous driving system through the Dreamview web interface. It handles user actions, system status management, and coordination between different Apollo modules. For frontend visualization components, see [Frontend Architecture](#7.1). For backend data aggregation services, see [Simulation World Service](#7.3).

## Architecture Overview

The HMI System consists of two main components working together to provide a comprehensive interface for system control and monitoring.

### Core Components

```mermaid
graph TB
    subgraph "HMI System"
        HMI["HMI<br/>modules/dreamview/backend/hmi/hmi.cc"]
        HMIWorker["HMIWorker<br/>modules/dreamview/backend/hmi/hmi_worker.cc"]
    end
    
    subgraph "Communication Layer"
        WebSocket["WebSocketHandler<br/>WebSocket communication"]
        StatusWriter["status_writer_<br/>Cyber RT Publisher"]
    end
    
    subgraph "External Systems"
        MapService["MapService<br/>Map management"]
        SimControl["SimControlManager<br/>Simulation control"]
        CyberRT["Cyber RT Framework<br/>Inter-module communication"]
    end
    
    subgraph "System Components"
        Chassis["Chassis Reader<br/>Vehicle state"]
        SystemStatus["SystemStatus Reader<br/>Component monitoring"]
        Localization["Localization Reader<br/>Position data"]
    end
    
    HMI --> HMIWorker
    HMI --> WebSocket
    HMIWorker --> StatusWriter
    HMIWorker --> CyberRT
    HMI --> MapService
    HMIWorker --> SimControl
    
    CyberRT --> Chassis
    CyberRT --> SystemStatus
    CyberRT --> Localization
```

Sources: [modules/dreamview/backend/hmi/hmi.h:34-62](), [modules/dreamview/backend/hmi/hmi_worker.h:56-214](), [modules/dreamview/backend/dreamview.cc:100-106]()

### Class Relationships

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `HMI` | Main interface coordinator | `Start()`, `RegisterMessageHandlers()`, `SendStatus()` |
| `HMIWorker` | Core functionality provider | `Trigger()`, `ChangeMode()`, `ChangeMap()`, `ChangeVehicle()` |
| `WebSocketHandler` | Client communication | Message routing and broadcasting |
| `DvCallback` | Integration callback | Handles SimControl and plugin interactions |

Sources: [modules/dreamview/backend/hmi/hmi.cc:42-50](), [modules/dreamview/backend/hmi/hmi_worker.cc:94-98]()

## Action Handling System

The HMI System processes user actions through a structured trigger mechanism that coordinates system-wide changes.

### Action Processing Flow

```mermaid
graph TD
    ClientRequest["Client WebSocket Request<br/>HMIAction message"]
    MessageHandler["RegisterMessageHandler<br/>HMIAction"]
    ActionParser["HMIAction_Parse<br/>String to enum conversion"]
    TriggerMethod["HMIWorker::Trigger<br/>Action execution"]
    
    subgraph "Action Types"
        SimpleActions["SETUP_MODE<br/>RESET_MODE<br/>ENTER_AUTO_MODE<br/>DISENGAGE"]
        ValueActions["CHANGE_MODE<br/>CHANGE_MAP<br/>CHANGE_VEHICLE<br/>START_MODULE<br/>STOP_MODULE"]
        ScenarioActions["CHANGE_SCENARIO_SET<br/>CHANGE_SCENARIO<br/>CHANGE_DYNAMIC_MODEL"]
    end
    
    subgraph "Execution Handlers"
        ModeHandler["ChangeMode()<br/>ResetMode()<br/>SetupMode()"]
        MapHandler["ChangeMap()<br/>Map service integration"]
        VehicleHandler["ChangeVehicle()<br/>Vehicle configuration"]
        ScenarioHandler["ChangeScenario()<br/>Simulation management"]
    end
    
    ClientRequest --> MessageHandler
    MessageHandler --> ActionParser
    ActionParser --> TriggerMethod
    
    TriggerMethod --> SimpleActions
    TriggerMethod --> ValueActions
    TriggerMethod --> ScenarioActions
    
    SimpleActions --> ModeHandler
    ValueActions --> MapHandler
    ValueActions --> VehicleHandler
    ScenarioActions --> ScenarioHandler
```

Sources: [modules/dreamview/backend/hmi/hmi.cc:81-113](), [modules/dreamview/backend/hmi/hmi_worker.cc:276-356]()

### Key Action Methods

The `HMIWorker` class provides two main trigger methods for handling different types of actions:

- `Trigger(const HMIAction action)` - For actions without parameters
- `Trigger(const HMIAction action, const std::string& value)` - For actions with string parameters

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:276-308](), [modules/dreamview/backend/hmi/hmi_worker.cc:310-356]()

## Status Management

The HMI System maintains comprehensive system status information and broadcasts updates to connected clients.

### Status Update Architecture

```mermaid
graph TB
    subgraph "Status Sources"
        SystemStatusReader["SystemStatus Reader<br/>/apollo/monitor/system_status"]
        ChassisReader["Chassis Reader<br/>/apollo/canbus/chassis"]
        ComponentStatus["Component Status<br/>Module health monitoring"]
    end
    
    subgraph "Status Processing"
        StatusUpdateThread["StatusUpdateThreadLoop<br/>200ms update cycle"]
        StatusMutex["status_mutex_<br/>Thread-safe access"]
        StatusChanged["status_changed_<br/>Change detection"]
    end
    
    subgraph "Status Distribution"
        StatusHandlers["StatusUpdateHandler<br/>Registered callbacks"]
        StatusWriter["status_writer_<br/>Cyber RT publication"]
        WebSocketBroadcast["WebSocket broadcast<br/>HMIStatus JSON"]
    end
    
    subgraph "Status Components"
        CurrentMode["current_mode<br/>Active system mode"]
        CurrentMap["current_map<br/>Selected map"]
        CurrentVehicle["current_vehicle<br/>Vehicle configuration"]
        ModuleStatus["modules<br/>Running module states"]
        MonitoredComponents["monitored_components<br/>Component health"]
    end
    
    SystemStatusReader --> StatusUpdateThread
    ChassisReader --> StatusUpdateThread
    ComponentStatus --> StatusUpdateThread
    
    StatusUpdateThread --> StatusMutex
    StatusMutex --> StatusChanged
    StatusChanged --> StatusHandlers
    StatusHandlers --> StatusWriter
    StatusHandlers --> WebSocketBroadcast
    
    StatusUpdateThread --> CurrentMode
    StatusUpdateThread --> CurrentMap
    StatusUpdateThread --> CurrentVehicle
    StatusUpdateThread --> ModuleStatus
    StatusUpdateThread --> MonitoredComponents
```

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:699-758](), [modules/dreamview/backend/hmi/hmi_worker.cc:207-258]()

### Status Publication Pattern

The status update system uses a publisher-subscriber pattern with the following key elements:

- **Update Frequency**: 200ms loop cycle with change detection
- **Thread Safety**: `boost::shared_mutex` for concurrent access
- **Change Detection**: Fingerprint-based change detection using `MessageFingerprint()`
- **Broadcasting**: JSON-formatted status sent via WebSocket to all connected clients

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:700-726](), [modules/dreamview/backend/hmi/hmi.cc:57-72]()

## Integration Points

The HMI System integrates with multiple Apollo subsystems through well-defined interfaces and callback mechanisms.

### Cyber RT Integration

```mermaid
graph LR
    subgraph "HMI Cyber Clients/Writers"
        ActionClient["action_command_client_<br/>ActionCommand service"]
        LaneFollowClient["lane_follow_command_client_<br/>LaneFollowCommand service"]
        AudioWriter["audio_event_writer_<br/>AudioEvent publisher"]
        DriveEventWriter["drive_event_writer_<br/>DriveEvent publisher"]
        StatusWriter["status_writer_<br/>HMIStatus publisher"]
    end
    
    subgraph "Cyber RT Readers"
        SystemReader["SystemStatus reader<br/>Component monitoring"]
        ChassisReader["Chassis reader<br/>Vehicle state"]
        LocalizationReader["LocalizationEstimate reader<br/>Position data"]
    end
    
    subgraph "External Systems"
        ControlSystem["Control System<br/>Driving mode changes"]
        MonitorSystem["Monitor System<br/>System health"]
        AudioSystem["Audio System<br/>Event reporting"]
        LocalizationSystem["Localization System<br/>Position tracking"]
    end
    
    ActionClient --> ControlSystem
    LaneFollowClient --> ControlSystem
    AudioWriter --> AudioSystem
    DriveEventWriter --> MonitorSystem
    StatusWriter --> MonitorSystem
    
    SystemReader --> MonitorSystem
    ChassisReader --> ControlSystem
    LocalizationReader --> LocalizationSystem
```

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:195-274](), [modules/dreamview/backend/hmi/hmi_worker.h:196-213]()

### Callback System

The HMI System uses a callback architecture to integrate with Dreamview's main orchestration layer:

| Callback Type | Purpose | Implementation |
|---------------|---------|----------------|
| `DvCallback` | SimControl integration | Map reloading, dynamic model management |
| `StatusUpdateHandler` | Status broadcasting | WebSocket and Cyber RT publishing |
| Connection handlers | Client management | Vehicle param and status sending |

Sources: [modules/dreamview/backend/hmi/hmi_worker.h:58-59](), [modules/dreamview/backend/dreamview.cc:129-134]()

## Configuration Management

### System Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        HMIConfig["HMIConfig<br/>modules/dreamview/conf/hmi_modes"]
        VehicleConfig["Vehicle configurations<br/>modules/calibration/data"]
        MapConfig["Map configurations<br/>modules/map/data"]
        ModeConfigs["Individual mode configs<br/>.pb.txt files"]
    end
    
    subgraph "Configuration Loading"
        ConfigLoader["util::HMIUtil::LoadConfig<br/>Configuration parser"]
        ModeLoader["util::HMIUtil::LoadMode<br/>Mode-specific loading"]
        VehicleLoader["LoadVehicleDefinedMode<br/>Vehicle-specific overrides"]
    end
    
    subgraph "Runtime Configuration"
        CurrentMode["current_mode_<br/>Active mode configuration"]
        StatusConfig["status_<br/>Runtime status state"]
        KVDB["KVDB<br/>Persistent mode storage"]
    end
    
    HMIConfig --> ConfigLoader
    VehicleConfig --> VehicleLoader
    MapConfig --> ConfigLoader
    ModeConfigs --> ModeLoader
    
    ConfigLoader --> CurrentMode
    ModeLoader --> CurrentMode
    VehicleLoader --> CurrentMode
    
    CurrentMode --> StatusConfig
    StatusConfig --> KVDB
```

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:94-98](), [modules/dreamview/backend/hmi/hmi_worker.cc:138-193](), [modules/dreamview/backend/hmi/hmi_worker.cc:120-136]()

### Mode and Vehicle Management

The configuration system supports hierarchical configuration with vehicle-specific overrides:

- **Base Configuration**: System-wide HMI modes and settings
- **Vehicle Overrides**: Vehicle-specific module and monitoring configurations
- **Runtime Persistence**: Current mode stored in KVDB for session persistence
- **Dynamic Loading**: Configuration changes applied without system restart

Sources: [modules/dreamview/backend/hmi/hmi_worker.cc:565-589](), [modules/dreamview/backend/hmi/hmi_worker.cc:600-647]()

---

# Page: Simulation World Service

# Simulation World Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/dreamview/backend/simulation_world/simulation_world_service.cc](modules/dreamview/backend/simulation_world/simulation_world_service.cc)
- [modules/dreamview/backend/simulation_world/simulation_world_service.h](modules/dreamview/backend/simulation_world/simulation_world_service.h)
- [modules/dreamview/backend/simulation_world/simulation_world_service_test.cc](modules/dreamview/backend/simulation_world/simulation_world_service_test.cc)
- [modules/dreamview/frontend/dist/parameters.json](modules/dreamview/frontend/dist/parameters.json)
- [modules/dreamview/frontend/src/components/PNCMonitor/LatencyMonitor.js](modules/dreamview/frontend/src/components/PNCMonitor/LatencyMonitor.js)
- [modules/dreamview/frontend/src/components/StatusBar/Electricity.js](modules/dreamview/frontend/src/components/StatusBar/Electricity.js)
- [modules/dreamview/frontend/src/components/StatusBar/Gears.js](modules/dreamview/frontend/src/components/StatusBar/Gears.js)
- [modules/dreamview/frontend/src/components/StatusBar/index.js](modules/dreamview/frontend/src/components/StatusBar/index.js)
- [modules/dreamview/frontend/src/renderer/obstacles.js](modules/dreamview/frontend/src/renderer/obstacles.js)
- [modules/dreamview/frontend/src/store/config/LatencyGraph.yml](modules/dreamview/frontend/src/store/config/LatencyGraph.yml)
- [modules/dreamview/frontend/src/store/config/MenuData.js](modules/dreamview/frontend/src/store/config/MenuData.js)
- [modules/dreamview/frontend/src/store/config/parameters.yml](modules/dreamview/frontend/src/store/config/parameters.yml)
- [modules/dreamview/frontend/src/store/meters.js](modules/dreamview/frontend/src/store/meters.js)
- [modules/dreamview/frontend/src/utils/draw.js](modules/dreamview/frontend/src/utils/draw.js)

</details>



## Purpose and Scope

The Simulation World Service is a core backend component of the Dreamview visualization system that aggregates real-time data from all Apollo autonomous driving modules into a unified simulation world representation. This service acts as the central data hub that collects, processes, and serves vehicle state, perception obstacles, planning trajectories, control commands, and other system information to the Dreamview frontend for visualization and monitoring.

For information about the frontend visualization components, see [Frontend Architecture](#7.1). For details about the HMI control interface, see [HMI System](#7.2).

## Architecture Overview

The `SimulationWorldService` class serves as the central orchestrator that maintains a `SimulationWorld` protobuf object containing the complete state of the autonomous driving system at any given moment.

```mermaid
graph TB
    subgraph "External Apollo Modules"
        CHASSIS["Chassis Module"]
        LOCALIZATION["Localization Module"] 
        PERCEPTION["Perception Module"]
        PREDICTION["Prediction Module"]
        PLANNING["Planning Module"]
        CONTROL["Control Module"]
        MONITOR["Monitor Module"]
    end
    
    subgraph "Simulation World Service"
        SWS["SimulationWorldService"]
        READERS["Cyber Readers"]
        WORLD["SimulationWorld Object"]
        OBJMAP["obj_map_"]
        
        READERS --> SWS
        SWS --> WORLD
        SWS --> OBJMAP
    end
    
    subgraph "Output Interfaces"
        JSON["JSON API"]
        BINARY["Binary Wire Format"]
        WEBSOCKET["WebSocket Updates"]
    end
    
    CHASSIS --> READERS
    LOCALIZATION --> READERS
    PERCEPTION --> READERS
    PREDICTION --> READERS
    PLANNING --> READERS
    CONTROL --> READERS
    MONITOR --> READERS
    
    WORLD --> JSON
    WORLD --> BINARY
    WORLD --> WEBSOCKET
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.h:79-440](), [modules/dreamview/backend/simulation_world/simulation_world_service.cc:305-447]()

## Data Aggregation Process

The service implements a publisher-subscriber pattern using Apollo's Cyber RT framework to collect data from various modules and transform it into a unified representation.

### Reader Initialization

The service initializes Cyber readers for each data source in the `InitReaders()` method:

```mermaid
graph LR
    subgraph "Cyber Readers"
        CHASSIS_R["chassis_reader_"]
        LOC_R["localization_reader_"]
        PERC_R["perception_obstacle_reader_"]
        PRED_R["prediction_obstacle_reader_"]
        PLAN_R["planning_reader_"]
        CTRL_R["control_command_reader_"]
        MON_R["monitor_reader_"]
    end
    
    subgraph "Cyber Topics"
        CHASSIS_T["/apollo/canbus/chassis"]
        LOC_T["/apollo/localization/pose"]
        PERC_T["/apollo/perception/obstacles"]
        PRED_T["/apollo/prediction"]
        PLAN_T["/apollo/planning"]
        CTRL_T["/apollo/control"]
        MON_T["/apollo/monitor"]
    end
    
    CHASSIS_T --> CHASSIS_R
    LOC_T --> LOC_R
    PERC_T --> PERC_R
    PRED_T --> PRED_R
    PLAN_T --> PLAN_R
    CTRL_T --> CTRL_R
    MON_T --> MON_R
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:326-374]()

### Update Cycle

The main `Update()` method orchestrates the data collection and processing cycle:

| Step | Method | Purpose |
|------|--------|---------|
| 1 | `node_->Observe()` | Collect latest messages from all readers |
| 2 | `UpdateWithLatestObserved()` | Process each message type |
| 3 | `UpdateDelays()` | Calculate module delays |
| 4 | `UpdateLatencies()` | Calculate processing latencies |
| 5 | `world_.set_sequence_num()` | Increment sequence counter |
| 6 | `world_.set_timestamp()` | Set current timestamp |

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:393-447]()

## Core Data Processing

### Vehicle State Processing

The service processes chassis and localization data to maintain the autonomous driving car state:

```mermaid
graph TD
    CHASSIS["Chassis Message"] --> UPDATE_CHASSIS["UpdateSimulationWorld(chassis)"]
    LOCALIZATION["LocalizationEstimate"] --> UPDATE_LOC["UpdateSimulationWorld(localization)"]
    GPS["GPS Message"] --> UPDATE_GPS["UpdateSimulationWorld(gps)"]
    
    UPDATE_CHASSIS --> ADC["auto_driving_car object"]
    UPDATE_LOC --> ADC
    UPDATE_GPS --> GPS_OBJ["gps object"]
    
    ADC --> SPEED["speed, throttle, brake"]
    ADC --> POSITION["position_x, position_y, heading"]
    ADC --> SIGNALS["turn signals, gear"]
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:567-601](), [modules/dreamview/backend/simulation_world/simulation_world_service.cc:516-537]()

### Obstacle Management

The service maintains an obstacle map (`obj_map_`) that tracks all perceived and predicted objects:

```mermaid
graph TB
    PERCEPTION["PerceptionObstacles"] --> CREATE_OBJ["CreateWorldObjectIfAbsent()"]
    PREDICTION["PredictionObstacles"] --> UPDATE_PRED["Update Predictions"]
    
    CREATE_OBJ --> OBJ_MAP["obj_map_<string, Object>"]
    UPDATE_PRED --> OBJ_MAP
    
    OBJ_MAP --> OBSTACLE_INFO["SetObstacleInfo()"]
    OBJ_MAP --> POLYGON["SetObstaclePolygon()"] 
    OBJ_MAP --> SENSORS["SetObstacleSensorMeasurements()"]
    OBJ_MAP --> SOURCE["SetObstacleSource()"]
    
    OBSTACLE_INFO --> FINAL["world_.object()"]
    POLYGON --> FINAL
    SENSORS --> FINAL
    SOURCE --> FINAL
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:625-639](), [modules/dreamview/backend/simulation_world/simulation_world_service.cc:653-723]()

### Planning Data Integration

Planning trajectories and decisions are processed and added to the simulation world:

```mermaid
graph LR
    PLANNING["ADCTrajectory"] --> TRAJ["UpdatePlanningTrajectory()"]
    DECISIONS["DecisionResult"] --> DEC["UpdateDecision()"]
    
    TRAJ --> PLAN_TRAJ["planning_trajectory"]
    DEC --> MAIN_DEC["main_decision"]
    DEC --> OBJ_DEC["object decisions"]
    
    PLAN_TRAJ --> WORLD["SimulationWorld"]
    MAIN_DEC --> WORLD
    OBJ_DEC --> WORLD
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:752-777](), [modules/dreamview/backend/simulation_world/simulation_world_service.cc:905-985]()

## Output Interfaces

The service provides multiple interfaces for accessing the simulation world data:

### JSON API

The `GetUpdateAsJson()` method converts the protobuf data to JSON format for web consumption:

```mermaid
graph LR
    WORLD["SimulationWorld protobuf"] --> JSON_CONVERT["MessageToJsonString()"]
    JSON_CONVERT --> JSON_UPDATE["JSON Update Object"]
    JSON_UPDATE --> TIMESTAMP["timestamp"]
    JSON_UPDATE --> TYPE["type: SimWorldUpdate"]
    JSON_UPDATE --> WORLD_DATA["world: JSON string"]
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:482-492]()

### Binary Wire Format

The `GetWireFormatString()` method provides binary serialization for efficient data transfer:

```mermaid
graph TD
    RADIUS["Search Radius"] --> MAP_INFO["PopulateMapInfo()"]
    MAP_INFO --> WORLD["SimulationWorld"]
    
    WORLD --> WITH_PLANNING["SerializeToString()"]
    WORLD --> CLEAR_PLANNING["clear_planning_data()"]
    CLEAR_PLANNING --> WITHOUT_PLANNING["SerializeToString()"]
    
    WITH_PLANNING --> FULL_DATA["sim_world_with_planning_data"]
    WITHOUT_PLANNING --> BASIC_DATA["sim_world"]
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:471-480]()

## Real-time Performance Monitoring

The service tracks system performance through delay and latency measurements:

### Delay Calculation

Module delays are calculated based on message reception timing:

| Module | Metric | Calculation |
|--------|--------|-------------|
| Chassis | `delays.chassis` | `chassis_reader_->GetDelaySec()` |
| Localization | `delays.localization` | `localization_reader_->GetDelaySec()` |
| Perception | `delays.perception_obstacle` | `perception_obstacle_reader_->GetDelaySec()` |
| Planning | `delays.planning` | `planning_reader_->GetDelaySec()` |
| Prediction | `delays.prediction` | `prediction_obstacle_reader_->GetDelaySec()` |
| Control | `delays.control` | `control_command_reader_->GetDelaySec()` |

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:449-460]()

### Latency Tracking

Processing latencies measure sensor-to-output timing:

```mermaid
graph LR
    SENSOR["Sensor Timestamp"] --> PUBLISH["Publish Timestamp"]
    PUBLISH --> LATENCY["total_time_ms = (publish - sensor) * 1000"]
    LATENCY --> WORLD_LATENCY["world_.latency()[module_name]"]
```

Sources: [modules/dreamview/backend/simulation_world/simulation_world_service.cc:282-300]()

## Frontend Integration

The Dreamview frontend consumes simulation world data for visualization through WebSocket connections and HTTP APIs. The data flows to various frontend components for rendering:

```mermaid
graph TB
    SWS["SimulationWorldService"] --> JSON_API["JSON API"]
    SWS --> WEBSOCKET["WebSocket Updates"]
    
    JSON_API --> FRONTEND["Dreamview Frontend"]
    WEBSOCKET --> FRONTEND
    
    FRONTEND --> OBSTACLES["PerceptionObstacles.js"]
    FRONTEND --> METERS["Meters.js"]
    FRONTEND --> STATUS["StatusBar Components"]
    
    OBSTACLES --> RENDERING["3D Scene Rendering"]
    METERS --> GAUGES["Vehicle Gauges"]
    STATUS --> INDICATORS["Status Indicators"]
```

Sources: [modules/dreamview/frontend/src/renderer/obstacles.js:59-66](), [modules/dreamview/frontend/src/store/meters.js:59-104]()