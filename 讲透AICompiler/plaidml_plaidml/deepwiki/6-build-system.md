<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · page 6 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configure](configure)
- [environment-minimal-restrictive.yml](environment-minimal-restrictive.yml)
- [environment.yml](environment.yml)
- [plaidml/bridge/openvino/ops/unsqueeze.cpp](plaidml/bridge/openvino/ops/unsqueeze.cpp)
- [plaidml/bridge/openvino/plaidml_builder.cpp](plaidml/bridge/openvino/plaidml_builder.cpp)
- [plaidml/bridge/openvino/plaidml_builder.hpp](plaidml/bridge/openvino/plaidml_builder.hpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp)
- [pmlc/tools/pmlc-opt/pmlc-opt.cc](pmlc/tools/pmlc-opt/pmlc-opt.cc)

</details>



This page provides an overview of the PlaidML build infrastructure, detailing how the project is built, configured, and maintained. It covers the core build systems, environment setup, and build processes used throughout the project. For detailed guides on development environment setup, see [Environment Setup](#7.1).

## Overview

PlaidML uses a hybrid build system that integrates both CMake and Bazel, orchestrated through a central Python configuration script. This design supports development across multiple platforms while maintaining a consistent build environment.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CONFIG["configure script"] --> CMAKE["CMake"]
        CONFIG --> BAZEL["Bazel"]
    end
    
    subgraph "Environment Management"
        ENV_YML["environment.yml"]
        CONFIG --> CONDA["Conda Environment"]
        ENV_YML --> CONDA
    end
    
    subgraph "Build Process"
        CMAKE --> BUILD["Build Files"]
        BAZEL --> BUILD
        BUILD --> ARTIFACTS["Artifacts"]
        ARTIFACTS --> LIBS["Libraries"]
        ARTIFACTS --> TOOLS["Tools"]
        ARTIFACTS --> TESTS["Tests"]
    end
    
    subgraph "CI Integration"
        CI["CI System"] --> CONFIG
        CI --> TESTS
    end
```

Sources: [configure:1-310]()

## Build Environment

The build environment is managed primarily through Conda, which handles dependencies and tool versions to ensure consistent builds across platforms. The environment definitions are stored in YAML files.

### Core Environment Files

- `environment.yml` - Standard development environment with all dependencies
- `environment-minimal-restrictive.yml` - Minimal environment with restricted versions

The environment includes essential tools like CMake, Ninja, compilers, and libraries required for building PlaidML.

```mermaid
flowchart LR
    subgraph "Environment Definition"
        ENV_YML["environment.yml"] --> |"defines"| DEPS["Dependencies"]
    end
    
    subgraph "Dependencies"
        DEPS --> BUILD_TOOLS["Build Tools"]
        DEPS --> ML_FRAMEWORKS["ML Frameworks"]
        DEPS --> DEV_TOOLS["Development Tools"]
    end
    
    subgraph "Build Tools"
        BUILD_TOOLS --> CMAKE["cmake"]
        BUILD_TOOLS --> NINJA["ninja"]
        BUILD_TOOLS --> CCACHE["ccache"]
    end
    
    subgraph "ML Frameworks"
        ML_FRAMEWORKS --> TF["tensorflow"]
        ML_FRAMEWORKS --> KERAS["keras"]
        ML_FRAMEWORKS --> THEANO["theano"]
    end
    
    subgraph "Development Tools"
        DEV_TOOLS --> CLANG_FORMAT["clang-format"]
        DEV_TOOLS --> PRE_COMMIT["pre_commit"]
        DEV_TOOLS --> DOXYGEN["doxygen"]
    end
```

Sources: [environment.yml:1-38](), [environment-minimal-restrictive.yml:1-40]()

## Configure Script

The `configure` script is the primary entry point for setting up the build environment. It's a Python script that manages the Conda environment, configures build tools, and prepares the build system.

### Main Responsibilities

1. Checking for and activating Conda 
2. Creating/updating the Conda environment
3. Setting up pre-commit hooks
4. Configuring CMake build
5. Setting compiler options

```mermaid
sequenceDiagram
    participant User
    participant Configure as "configure script"
    participant Conda
    participant CMake
    
    User->>Configure: Run ./configure
    Configure->>Conda: Check for conda/mamba
    
    alt Conda not activated
        Configure->>Conda: Create/update environment
        Configure->>Conda: Activate environment
        Conda-->>Configure: Environment activated
    else Conda already activated
        Conda-->>Configure: Environment already active
    end
    
    Configure->>Configure: Set compiler options
    Configure->>CMake: Configure build
    CMake-->>Configure: Configuration complete
    
    Configure->>User: Display build instructions
```

Sources: [configure:26-93](), [configure:94-165](), [configure:166-224]()

### Command Line Options

The configure script accepts various command-line arguments to customize the build:

| Option | Description |
|--------|-------------|
| `--ci` | Enable CI mode |
| `--skip_conda_update` | Skip updating conda environment |
| `--skip_conda_env` | Skip conda environment creation |
| `--skip_precommit` | Skip precommit configuration |
| `--type` | Build type (Debug, Release, RelWithDebInfo) |
| `--target` | Target architecture (aarch64, x86_64) |
| `--build-prefix` | Build directory prefix |
| `--cc` | Path to C compiler |
| `--cxx` | Path to C++ compiler |
| `--cxx-std` | C++ standard to use |
| `--ld` | Path to linker |

Sources: [configure:226-286]()

## CMake Configuration

The CMake configuration is handled by the configure script, which sets up various CMake options based on command-line arguments.

### Key CMake Options

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        CMAKE_BUILD_TYPE["CMAKE_BUILD_TYPE"]
        CMAKE_CXX_COMPILER["CMAKE_CXX_COMPILER"]
        CMAKE_C_COMPILER["CMAKE_C_COMPILER"]
        LLVM_TARGETS["LLVM_TARGETS_TO_BUILD"]
        FETCHCONTENT["FETCHCONTENT_BASE_DIR"]
    end
    
    subgraph "Configure Script Arguments"
        TYPE["--type"] --> CMAKE_BUILD_TYPE
        CXX["--cxx"] --> CMAKE_CXX_COMPILER
        CC["--cc"] --> CMAKE_C_COMPILER
        TARGET["--target"] --> LLVM_TARGETS
        TEMP_DIR["--temp-dir"] --> FETCHCONTENT
    end
```

The CMake configuration process:

1. Sets build type (Debug, Release, RelWithDebInfo)
2. Configures compiler settings 
3. Sets up LLVM targets
4. Configures dependencies using FetchContent

Sources: [configure:196-223]()

## Build Process

After configuration, the build process uses Ninja to build the project components.

### Build Steps

1. Activate the Conda environment
2. Navigate to the build directory
3. Run Ninja to build the main targets
4. Run additional Ninja targets for specific components

Example build commands:

```
# Building the core components
cd <build_dir>
ninja

# Building plaidbench
ninja plaidbench_py

# Running tests
ninja check-smoke
```

Sources: [configure:62-79]()

## Dependency Management

PlaidML manages dependencies through a combination of Conda packages and git submodules.

### External Dependencies

The primary external dependencies are managed through Conda and include:

- Build tools: CMake, Ninja, ccache
- ML frameworks: TensorFlow, Keras, Theano  
- Development tools: clang-format, pre-commit

### Git Submodules

PlaidML includes git submodules for certain dependencies, such as:

- MLIR-HLO: Located at `vendor/mlir-hlo`

Sources: [.gitmodules:1-4](), [environment.yml:1-38]()

## Build Tools and Utilities

The build system includes several tools and utilities for development and testing:

### PMLC Optimizer

The `pmlc-opt` tool is a modular optimizer driver for PMLC (PlaidML Compiler) that registers all dialects and passes, providing a unified interface for optimization and transformation.

```mermaid
flowchart LR
    subgraph "PMLC Optimizer"
        MAIN["main()"] --> REGISTER["Register Dialects & Passes"]
        REGISTER --> MLIROpt["MLIR Optimizer"]
    end
    
    subgraph "Components"
        MLIROpt --> DIALECTS["All MLIR & PMLC Dialects"]
        MLIROpt --> PASSES["All MLIR & PMLC Passes"]
    end
```

Sources: [pmlc/tools/pmlc-opt/pmlc-opt.cc:1-33]()

## Troubleshooting

The configure script includes error handling and helpful messages for common issues:

- Missing prerequisites or requirements
- Repository checkout issues
- Build configuration problems

For build failures, the script suggests:
1. Trying a minimal environment configuration
2. Ensuring all submodules are properly initialized

Sources: [configure:295-307]()

---

