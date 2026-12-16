<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.compiler](Dockerfile.compiler)
- [Dockerfile.manylinux](Dockerfile.manylinux)
- [Jenkinsfile](Jenkinsfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [dev-requirements.txt](dev-requirements.txt)
- [docs/Contributors_Guide.rst](docs/Contributors_Guide.rst)
- [docs/conceptual/CK-Tile-intra-inter-wave.rst](docs/conceptual/CK-Tile-intra-inter-wave.rst)
- [docs/conceptual/Composable-Kernel-math.rst](docs/conceptual/Composable-Kernel-math.rst)
- [docs/conceptual/Composable-Kernel-structure.rst](docs/conceptual/Composable-Kernel-structure.rst)
- [docs/conceptual/ck_tile/buffer_views.rst](docs/conceptual/ck_tile/buffer_views.rst)
- [docs/conceptual/ck_tile/convolution_example.rst](docs/conceptual/ck_tile/convolution_example.rst)
- [docs/conceptual/ck_tile/coordinate_movement.rst](docs/conceptual/ck_tile/coordinate_movement.rst)
- [docs/conceptual/ck_tile/index.rst](docs/conceptual/ck_tile/index.rst)
- [docs/conceptual/ck_tile/introduction_motivation.rst](docs/conceptual/ck_tile/introduction_motivation.rst)
- [docs/conceptual/ck_tile/terminology.rst](docs/conceptual/ck_tile/terminology.rst)
- [docs/conf.py](docs/conf.py)
- [docs/data/reference/precision-support.yaml](docs/data/reference/precision-support.yaml)
- [docs/index.rst](docs/index.rst)
- [docs/install/Composable-Kernel-build.rst](docs/install/Composable-Kernel-build.rst)
- [docs/install/Composable-Kernel-install.rst](docs/install/Composable-Kernel-install.rst)
- [docs/reference/Composable-Kernel-Glossary.rst](docs/reference/Composable-Kernel-Glossary.rst)
- [docs/reference/Composable-Kernel-wrapper.rst](docs/reference/Composable-Kernel-wrapper.rst)
- [docs/reference/Composable_Kernel_custom_types.rst](docs/reference/Composable_Kernel_custom_types.rst)
- [docs/reference/Composable_Kernel_data_type_support.rst](docs/reference/Composable_Kernel_data_type_support.rst)
- [docs/reference/Composable_Kernel_supported_scalar_types.rst](docs/reference/Composable_Kernel_supported_scalar_types.rst)
- [docs/reference/Composable_Kernel_vector_utilities.rst](docs/reference/Composable_Kernel_vector_utilities.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/sphinx/requirements.txt](docs/sphinx/requirements.txt)
- [docs/tutorial/Composable-Kernel-examples.rst](docs/tutorial/Composable-Kernel-examples.rst)
- [example/CMakeLists.txt](example/CMakeLists.txt)
- [groovy/vars/ck.groovy](groovy/vars/ck.groovy)
- [include/ck/config.h.in](include/ck/config.h.in)
- [library/src/tensor_operation_instance/gpu/CMakeLists.txt](library/src/tensor_operation_instance/gpu/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/gemm_bilinear/device_gemm_bilinear_xdl_c_shuffle_f16_f16_f16_f16_mk_nk_mn_mn_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_bilinear/device_gemm_bilinear_xdl_c_shuffle_f16_f16_f16_f16_mk_nk_mn_mn_instance.cpp)
- [profiler/CMakeLists.txt](profiler/CMakeLists.txt)
- [profiler/src/CMakeLists.txt](profiler/src/CMakeLists.txt)
- [profiler/src/profiler.cpp](profiler/src/profiler.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test_data/requirements.txt](test_data/requirements.txt)

</details>





This page provides an overview of how to begin using the Composable Kernel (CK) library, from initial setup through building and running your first examples. It covers the essential workflow for getting CK operational on your system.

For detailed configuration options, see [Build System and CMake Configuration](#2.1). For system requirements and installation steps, see [Installation and Prerequisites](#2.2). For containerized development, see [Docker and Development Environment](#2.3).

## Purpose and Scope

This guide covers:
- Quick start workflow from clone to execution
- High-level overview of the build system and CMake options
- Verification of installation via examples and tests
- Overview of containerized environments and development tools

For deep technical details, refer to the child sections:
- [Build System and CMake Configuration](#2.1)
- [Installation and Prerequisites](#2.2)
- [Docker and Development Environment](#2.3)

Sources: [README.md:1-264](), [CMakeLists.txt:1-50]()

## Quick Start Workflow

The typical workflow to get started with Composable Kernel involves these high-level steps:

1. Clone the CK GitHub repository to your local machine.
2. Configure the build with CMake, specifying your target GPU architectures.
3. Build the library and associated tools using `make` or `ninja`.
4. Optionally install the built artifacts to your system.
5. Run examples and tests to verify the installation.

This core workflow is enabled by the CK CMake system, which manages kernel instance generation and filtering based on GPU targets and supported data types.

```mermaid
flowchart LR
    Clone["git clone https://github.com/ROCm/composable_kernel.git"] --> Config["cmake configuration"]
    Config --> Build["make / ninja"]
    Build --> Install["make install"]
    Build --> Verify["run examples & tests"]
    
    subgraph "Code Entity Space"
        CMakeLists["CMakeLists.txt"]
        ProfilerOp["profiler/src/profiler.cpp"]
        TestCMake["test/CMakeLists.txt"]
    end
    
    Config -.-> CMakeLists
    Build -.-> ProfilerOp
    Verify -.-> TestCMake
```

Sources: [README.md:65-180](), [CMakeLists.txt:4-46](), [test/CMakeLists.txt:1-60]()

## Sub-Topics Overview

### 2.1. Build System and CMake Configuration

Composable Kernel uses CMake as its primary build system. It supports fine-grained configuration options such as:

- `GPU_TARGETS`: Specify one or multiple AMD GPU architectures to build for (e.g., `gfx908;gfx90a`).
- `DTYPES`: Control which data types (fp16, fp32, fp64, int8, fp8, bf8, bf16) are included in builds.
- Other options for enabling experimental features, disabling certain kernels (XDL, WMMA), and controlling build components like the CK tile engine or dispatcher.

The `cmake/` directory contains helper modules to assist with instance generation and filtering. The instance libraries under `library/src/tensor_operation_instance/gpu/` are pruned based on the selected targets and data types to reduce compile time and binary size.

For all build variables, macros, and filtering behavior, see the detailed [Build System and CMake Configuration](#2.1).

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserConfig["User CMake options (GPU_TARGETS, DTYPES, etc.)"]
        HelperModules["cmake/ helper modules"]
        InstanceFilters["Kernel instance filtering"]
    end
    
    subgraph "Code Entity Space"
        RootCMake["CMakeLists.txt"]
        InstanceLibs["library/src/tensor_operation_instance/gpu/CMakeLists.txt"]
    end
    
    UserConfig --> RootCMake
    RootCMake --> HelperModules
    HelperModules --> InstanceFilters
    InstanceFilters --> InstanceLibs
```

Sources: [CMakeLists.txt:81-145](), [library/src/tensor_operation_instance/gpu/CMakeLists.txt:1-123]()

### 2.2. Installation and Prerequisites

Before building CK, ensure your system meets these prerequisites:

- ROCm installation compatible with the target GPUs.
- A HIP-capable compiler such as `/opt/rocm/bin/hipcc` or clang++.
- CMake version 3.21 or higher.
- Python 3.8 or newer for code generation support.
- Git to clone the repository.

Installation involves cloning the repo, configuring with CMake (usually specifying GPU targets), building, and optionally installing CK to your ROCm prefix or a custom location.

For full details on system requirements, environment variables, and step-by-step build instructions, see the dedicated [Installation and Prerequisites](#2.2).

Sources: [CMakeLists.txt:4-84](), [README.md:27-40]()

### 2.3. Docker and Development Environment

To simplify development and ensure consistent build environments, CK provides Docker-based container configurations:

- `Dockerfile`: Base development image with ROCm, compilers, dependencies, and tools.
- `Dockerfile.compiler`: Extends the base image with compiler build steps and options to build from source or use release compilers.
- `Dockerfile.aiter` (not detailed here): Presumably an iteration image for AI development.

The Docker containers package all necessary tools, libraries, and environment setup needed for building and testing CK seamlessly.

Additional development helper scripts and tooling reside in the `script/tools` directory, including pre-commit hooks for code formatting and Jenkins CI configuration for selective builds.

Refer to [Docker and Development Environment](#2.3) for precise container usage, environment variables, and setup instructions.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        DockerSetup["Docker container images & configuration"]
        DevScripts["Development helper scripts & CI integrations"]
    end
    
    subgraph "Code Entity Space"
        MainDocker["Dockerfile"]
        CompilerDocker["Dockerfile.compiler"]
        JenkinsCI["Jenkinsfile & groovy/vars/ck.groovy"]
    end
    
    DockerSetup --> MainDocker
    DockerSetup --> CompilerDocker
    DevScripts --> JenkinsCI
```

Sources: [Dockerfile:1-109](), [Dockerfile.compiler:1-78](), [Jenkinsfile:1-30]()

---

This page serves as a starting point linking to more detailed guides. For a comprehensive understanding of each sub-topic, follow the respective linked child pages.

---

