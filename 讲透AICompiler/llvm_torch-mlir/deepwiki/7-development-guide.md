<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/torch-mlir · page 7 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/request_permissions.yml](.github/ISSUE_TEMPLATE/request_permissions.yml)
- [README.md](README.md)
- [build_tools/write_env_file.sh](build_tools/write_env_file.sh)
- [docs/adding_an_e2e_test.md](docs/adding_an_e2e_test.md)
- [docs/code_owners.md](docs/code_owners.md)
- [docs/development.md](docs/development.md)

</details>



This document provides a comprehensive guide for developers working on torch-mlir, covering environment setup, build processes, testing frameworks, and contribution workflows. It focuses on the practical aspects of developing, debugging, and contributing to the torch-mlir codebase.

For information about the overall architecture and design principles, see [Architecture](#2). For details about specific conversion pipelines, see [Conversion Pipelines](#4). For end-to-end testing specifics, see [End-to-End Testing](#5).

## Development Environment Setup

### Repository Setup and Dependencies

The torch-mlir development environment requires several key components to be properly configured:

```mermaid
graph LR
    subgraph "Repository Setup"
        A["git clone llvm/torch-mlir"]
        B["git submodule update --init"]
        C["externals/llvm-project"]
        D["externals/stablehlo"]
    end
    
    subgraph "Python Environment" 
        E["python3 -m venv mlir_venv"]
        F["pip install requirements.txt"]
        G["pip install torchvision-requirements.txt"]
        H["pip install pre-commit"]
    end
    
    subgraph "Build Dependencies"
        I["cmake"]
        J["ninja"]
        K["clang/clang++ (optional)"]
        L["ccache (optional)"]
        M["lld (optional)"]
    end
    
    A --> B
    B --> C
    B --> D
    E --> F
    F --> G
    G --> H
```

The repository structure includes critical submodules that must be initialized. The `externals/llvm-project` submodule contains the LLVM and MLIR infrastructure, while `externals/stablehlo` provides StableHLO support.

**Sources:** [docs/development.md:6-17](), [docs/development.md:20-48]()

### Pre-commit Hooks and Code Quality

Code quality is enforced through automated pre-commit hooks that run linting and formatting:

```mermaid
graph TD
    subgraph "Pre-commit Workflow"
        A["Developer makes changes"]
        B["pre-commit run"]
        C["Formatting checks"]
        D["Linting checks"] 
        E["Commit accepted"]
        F["Fix issues"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    C --> F
    D --> E
    D --> F
    F --> B
```

The pre-commit configuration automatically formats code and catches common issues before they reach CI.

**Sources:** [docs/development.md:50-73]()

## Build System Architecture

### CMake Configuration Options

The torch-mlir build system supports multiple configuration modes optimized for different development workflows:

```mermaid
graph TD
    subgraph "Build Configurations"
        A["cmake -GNinja -Bbuild"]
        B["In-tree LLVM Build"]
        C["Out-of-tree LLVM Build"]
        D["Development Options"]
        E["Release Options"]
    end
    
    subgraph "Key CMake Variables"
        F["DCMAKE_BUILD_TYPE=RelWithDebInfo"]
        G["DLLVM_ENABLE_ASSERTIONS=ON"]
        H["DMLIR_ENABLE_BINDINGS_PYTHON=ON"]
        I["DTORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS=ON"]
        J["DTORCH_MLIR_ENABLE_JIT_IR_IMPORTER=ON"]
    end
    
    subgraph "Optional Performance"
        K["DCMAKE_C_COMPILER=clang"]
        L["DCMAKE_CXX_COMPILER=clang++"]
        M["DCMAKE_C_COMPILER_LAUNCHER=ccache"]
        N["DCMAKE_CXX_COMPILER_LAUNCHER=ccache"]
        O["DCMAKE_LINKER_TYPE=lld"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
    D --> O
```

**In-tree builds** compile LLVM and torch-mlir together, while **out-of-tree builds** use a pre-built LLVM installation. Development builds enable assertions and debug information for easier debugging.

**Sources:** [docs/development.md:96-161](), [build_tools/ci/build_posix.sh:40-54]()

### Build Targets and Commands

The build system provides granular control over what components are built and tested:

| Target | Command | Purpose |
|--------|---------|----------|
| `tools/torch-mlir/all` | `cmake --build build --target tools/torch-mlir/all` | Build torch-mlir without LLVM |
| `check-torch-mlir` | `cmake --build build --target check-torch-mlir` | Run unit tests |
| `check-torch-mlir-python` | `cmake --build build --target check-torch-mlir-python` | Run Python regression tests |
| `check-torch-mlir-all` | `cmake --build build --target check-torch-mlir-all` | Run all tests |

**Sources:** [docs/development.md:167-193](), [build_tools/ci/build_posix.sh:57-62]()

### Docker Build Environment

For reproducible builds and CI compatibility, torch-mlir supports containerized development:

```mermaid
graph LR
    subgraph "Docker Build Types"
        A["TM_PACKAGES=in-tree"]
        B["TM_PACKAGES=out-of-tree"] 
        C["TM_PACKAGES=torch-mlir"]
    end
    
    subgraph "Build Script"
        D["build_linux_packages.sh"]
        E["Docker Image Management"]
        F["Cache Management"]
    end
    
    subgraph "Environment Variables"
        G["TM_CI_DOCKER_IMAGE"]
        H["TM_RELEASE_DOCKER_IMAGE"]
        I["TM_PYTHON_VERSIONS"]
        J["TM_OUTPUT_DIR"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    E --> G
    E --> H
    F --> I
    F --> J
```

**Sources:** [docs/development.md:327-435]()

## Testing Framework Architecture

### Test Categories and Organization

torch-mlir employs a multi-layered testing strategy with different test types serving specific validation purposes:

```mermaid
graph TD
    subgraph "Test Types"
        A["End-to-End Tests"]
        B["Unit Tests (lit)"]
        C["Python API Tests"]
        D["Integration Tests"]
    end
    
    subgraph "E2E Test Framework"
        E["torch_mlir_e2e_test/framework.py"]
        F["test_suite/__init__.py"]
        G["Backend Configurations"]
        H["TestUtils"]
    end
    
    subgraph "Unit Test Framework"
        I["LLVM lit"]
        J["FileCheck"]
        K["torch-mlir-opt"]
        L["test/ directory structure"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    B --> I
    B --> J
    B --> K
    B --> L
```

**End-to-end tests** compile and execute complete programs, comparing results against native PyTorch execution. **Unit tests** use LLVM's `lit` framework to test individual passes and transformations using `FileCheck` pattern matching.

**Sources:** [docs/development.md:461-477](), [docs/adding_an_e2e_test.md:1-11]()

### Test Execution Workflows

```mermaid
graph LR
    subgraph "E2E Test Execution"
        A["./tools/e2e_test.sh"]
        B["--filter Conv2d"]
        C["--config tosa"]
        D["--verbose"]
        E["Backend Selection"]
    end
    
    subgraph "Unit Test Execution"
        F["ninja check-torch-mlir"]
        G["llvm-lit"]
        H["FileCheck validation"]
        I["test/ directory"]
    end
    
    subgraph "Python Test Execution"
        J["ninja check-torch-mlir-python"]
        K["Python test runner"]
        L["pytest framework"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    F --> G
    G --> H
    G --> I
    J --> K
    K --> L
```

**Sources:** [docs/development.md:479-549](), [build_tools/ci/test_posix.sh:9-45]()

### Test Configuration and Environment

Test behavior is controlled through environment variables and configuration files:

```mermaid
graph TD
    subgraph "Test Configuration"
        A["TORCH_MLIR_TEST_CONCURRENCY"]
        B["TORCH_MLIR_TEST_VERBOSE"]
        C["PYTHONPATH setup"]
        D["lit.local.cfg files"]
    end
    
    subgraph "Conditional Test Execution"
        E["PyTorch version checks"]
        F["Platform compatibility"]
        G["Feature availability"]
        H["config.unsupported flags"]
    end
    
    A --> C
    B --> C
    D --> E
    D --> F
    D --> G
    D --> H
```

Test configuration files like `lit.local.cfg` control which tests run based on PyTorch version, platform, and available features.

**Sources:** [docs/development.md:507-515](), [test/python/fx_importer/v2.3/lit.local.cfg:1-10](), [test/python/fx_importer/sparsity/lit.local.cfg:1-11]()

## Development Workflows

### Code Modification and Testing Cycle

```mermaid
graph LR
    subgraph "Development Cycle"
        A["Code changes"]
        B["Build torch-mlir"]
        C["Run unit tests"]
        D["Run e2e tests"]
        E["Debug failures"]
        F["Update tests"]
    end
    
    subgraph "Build Commands"
        G["cmake --build build --target tools/torch-mlir/all"]
        H["PYTHONPATH setup"]
        I["Environment validation"]
    end
    
    subgraph "Testing Commands"
        J["ninja check-torch-mlir"]
        K["./tools/e2e_test.sh --filter OpName"]
        L["python test/python/fx_importer/basic_test.py"]
    end
    
    A --> B
    B --> G
    G --> H
    H --> I
    B --> C
    C --> J
    C --> D
    D --> K
    D --> L
    E --> F
    F --> A
```

**Sources:** [docs/development.md:195-222](), [docs/development.md:534-546]()

### Environment File Management

The `write_env_file.sh` script generates `.env` files that configure the Python environment for development tools:

```mermaid
graph TD
    subgraph "Environment Setup"
        A["build_tools/write_env_file.sh"]
        B["TORCH_MLIR_BUILD_DIR detection"]
        C["python_packages_dir resolution"]
        D[".env file generation"]
    end
    
    subgraph "Path Configuration"
        E["build/tools/torch-mlir/python_packages"]
        F["PYTHONPATH setup"]
        G["VSCode integration"]
        H["Interactive debugging"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```

**Sources:** [docs/development.md:262-268](), [build_tools/write_env_file.sh:1-27]()

## Advanced Development Topics

### LLVM Submodule Updates

torch-mlir regularly updates its LLVM dependencies to incorporate upstream improvements and fixes:

```mermaid
graph TD
    subgraph "Update Process"
        A["Weekly green commit tracking"]
        B["GitHub issue #1178"]
        C["llvm-project submodule update"]
        D["stablehlo submodule update"]
        E["Build and test"]
        F["Fix API breakages"]
        G["Update abstract interp library"]
    end
    
    subgraph "Update Script"
        H["update_abstract_interp_lib.sh"]
        I["torch_transforms_cpp_dir"]
        J["TORCH_MLIR_EXT_MODULES"]
        K["abstract_interp_lib_gen"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
```

The update process follows green commits that pass all configuration tests, ensuring stability across different build configurations.

**Sources:** [docs/development.md:560-613](), [build_tools/update_abstract_interp_lib.sh:1-51]()

### PyTorch Source Builds

For development requiring PyTorch modifications, torch-mlir supports building against PyTorch source:

| CMake Option | Purpose |
|--------------|---------|
| `TORCH_MLIR_USE_INSTALLED_PYTORCH=OFF` | Build from PyTorch source |
| `TORCH_MLIR_SRC_PYTORCH_REPO` | Specify PyTorch repository |
| `TORCH_MLIR_SRC_PYTORCH_BRANCH` | Specify PyTorch branch |

**Sources:** [docs/development.md:550-558]()

### Debugging and Profiling

torch-mlir supports Address Sanitizer (ASan) for memory debugging:

```mermaid
graph LR
    subgraph "ASan Setup"
        A["DLLVM_USE_SANITIZER=Address"]
        B["libclang_rt.asan preload"]
        C["LD_PRELOAD configuration"]
        D["Python script execution"]
    end
    
    A --> B
    B --> C
    C --> D
```

**Sources:** [docs/development.md:620-632]()

### Custom Operator Support

The framework supports custom PyTorch operators through extension modules:

```mermaid
graph TD
    subgraph "Custom Operator Flow"
        A["TORCH_MLIR_EXT_MODULES"]
        B["TORCH_MLIR_EXT_PYTHONPATH"]
        C["abstract_interp_lib_gen"]
        D["Custom operator registration"]
    end
    
    A --> C
    B --> C
    C --> D
```

**Sources:** [build_tools/update_abstract_interp_lib.sh:6-11](), [build_tools/update_abstract_interp_lib.sh:34-50]()