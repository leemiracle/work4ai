<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/ddisasm · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cpack-config.cmake](cpack-config.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/gtirb-decoder/CMakeLists.txt](src/gtirb-decoder/CMakeLists.txt)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/tests/CMakeLists.txt](src/tests/CMakeLists.txt)

</details>



This comprehensive guide covers building, testing, and contributing to ddisasm. It provides detailed information about the build system, dependency management, testing infrastructure, and continuous integration pipeline. For information about using ddisasm as an application, see [Getting Started](#2). For details about the core analysis system, see [Analysis Engine](#3).

## Development Environment Setup

ddisasm requires a C++17 compiler and several key dependencies. The project uses CMake for build configuration and supports multiple development workflows through Docker containers, Conan package management, and native builds.

### Required Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Souffle | 2.4+ | Datalog analysis engine |
| GTIRB | 2.2.0+ | Intermediate representation |
| gtirb-pprinter | 2.0.0+ | Assembly code generation |
| LIEF | 0.16.6+ | Binary parsing |
| Capstone | 5.0.1+ | Instruction disassembly |
| Boost | 1.67+ | Utilities and system libraries |

The build system automatically detects architecture-specific requirements and generates appropriate Souffle code for each supported platform.

Sources: [CMakeLists.txt:225-358]()

## Build System Architecture

ddisasm uses a sophisticated CMake-based build system that generates architecture-specific Souffle code and manages complex multi-library dependencies. The system supports both single-file and multi-file Souffle code generation strategies.

### Souffle Code Generation Pipeline

```mermaid
flowchart TD
    DL_SRC["Datalog Sources<br/>datalog/*.dl files"] --> SOUFFLE_BIN["souffle binary"]
    
    ARCH_CONFIG["Architecture Configuration<br/>DDISASM_ARM_32, DDISASM_X86_64, etc."] --> GEN_FUNC["Code Generation Functions"]
    
    GEN_FUNC --> SINGLE["GENERATE_ARCH_CPP_SINGLE<br/>-g single .cpp file"]
    GEN_FUNC --> MANY["GENERATE_ARCH_CPP_MANY<br/>-G multiple files"]
    
    SINGLE --> STATIC_LIB["ddisasm_datalog_${ARCH}<br/>Static Library"]
    MANY --> STATIC_LIB
    
    SOUFFLE_BIN --> SINGLE
    SOUFFLE_BIN --> MANY
    DL_SRC --> SINGLE
    DL_SRC --> MANY
    
    STATIC_LIB --> DDISASM_EXE["ddisasm executable<br/>Final linking"]
    STATIC_LIB --> TEST_EXE["TestDdisasm<br/>Unit tests"]
    
    CMAKE_OPTIONS["Build Options<br/>DDISASM_GENERATE_MANY<br/>DDISASM_SOUFFLE_PROFILING"] --> GEN_FUNC
```

The build system generates separate static libraries for each supported architecture using the `GENERATE_ARCH_STATIC_LIB` function. Each library contains compiled Souffle code specific to that architecture's analysis rules.

Sources: [src/CMakeLists.txt:173-292](), [src/CMakeLists.txt:301-420]()

### CMake Build Configuration

The main CMake configuration supports extensive customization through build options:

```mermaid
graph TB
    CMAKE_CONFIG["CMakeLists.txt<br/>Main Configuration"] --> ARCH_OPTIONS["Architecture Options<br/>DDISASM_ARM_32, DDISASM_X86_64, etc."]
    CMAKE_CONFIG --> BUILD_OPTIONS["Build Options<br/>DDISASM_GENERATE_MANY<br/>DDISASM_SOUFFLE_PROFILING"]
    CMAKE_CONFIG --> DEP_MANAGEMENT["Dependency Management<br/>ENABLE_CONAN<br/>DDISASM_USE_SYSTEM_BOOST"]
    
    ARCH_OPTIONS --> DATALOG_GEN["Datalog Code Generation<br/>Architecture-specific rules"]
    BUILD_OPTIONS --> COMPILE_FLAGS["Compilation Flags<br/>-fopenmp, -O3, etc."]
    DEP_MANAGEMENT --> FIND_PACKAGE["find_package calls<br/>GTIRB, Capstone, Boost"]
    
    DATALOG_GEN --> STATIC_LIBS["Static Libraries<br/>ddisasm_datalog_arm64<br/>ddisasm_datalog_x86_64"]
    COMPILE_FLAGS --> TARGET_CONFIG["Target Configuration<br/>Compiler-specific settings"]
    FIND_PACKAGE --> LINK_CONFIG["Library Linking<br/>target_link_libraries"]
    
    STATIC_LIBS --> FINAL_TARGETS["Final Targets<br/>ddisasm, funinfer"]
    TARGET_CONFIG --> FINAL_TARGETS
    LINK_CONFIG --> FINAL_TARGETS
```

Sources: [CMakeLists.txt:30-71](), [CMakeLists.txt:135-220](), [src/CMakeLists.txt:468-590]()

## Testing Infrastructure

ddisasm employs a comprehensive testing strategy combining unit tests, integration tests, and end-to-end validation across multiple platforms and configurations.

### Test Framework Architecture

```mermaid
flowchart LR
    subgraph UNIT_TESTS["Unit Tests"]
        GTEST["GoogleTest Framework<br/>TestDdisasm executable"]
        TEST_SOURCES["Test Sources<br/>*.Test.cpp files"]
        TEST_COMPONENTS["Component Tests<br/>SccPass, NoReturnPass<br/>ElfReader, DatalogIO"]
    end
    
    subgraph INTEGRATION_TESTS["Integration Tests"]
        PYTHON_TESTS["Python Test Suite<br/>python -m unittest"]
        END2END["end2end_test.py<br/>Disassemble-reassemble"]
        CFG_TESTS["cfg_test.py<br/>Control flow validation"]
        MISC_TESTS["misc_test.py<br/>Feature validation"]
    end
    
    subgraph CI_TESTS["CI Test Matrix"]
        UBUNTU_TESTS["Ubuntu 20.04<br/>gcc, clang builds"]
        WINDOWS_TESTS["Windows<br/>MSVC x86/x64"]
        STATIC_TESTS["Static builds<br/>Self-contained binaries"]
        PACKAGE_TESTS["Package tests<br/>Debian, Conan validation"]
    end
    
    GTEST --> TEST_SOURCES
    TEST_SOURCES --> TEST_COMPONENTS
    PYTHON_TESTS --> END2END
    PYTHON_TESTS --> CFG_TESTS
    PYTHON_TESTS --> MISC_TESTS
    
    UNIT_TESTS --> CI_TESTS
    INTEGRATION_TESTS --> CI_TESTS
```

The testing framework validates both the internal components and the complete disassembly pipeline across different binary formats and architectures.

Sources: [src/tests/CMakeLists.txt:11-89](), [CMakeLists.txt:416-424](), [.ci/gitlab-ci.yml:480-488]()

## CI/CD Pipeline

The GitLab CI pipeline orchestrates building, testing, and deployment across multiple platforms and configurations through a sophisticated multi-stage workflow.

### Pipeline Architecture

```mermaid
flowchart TD
    subgraph PIPELINE_STAGES["GitLab CI Pipeline Stages"]
        BUILD_IMAGES["build-images<br/>Docker image creation"]
        PREBUILD["prebuild<br/>Format checking, setup"]
        BUILD["build<br/>Multi-platform compilation"]
        BUILD_PACKAGES["build-packages<br/>Package creation"]
        TEST_AND_TAG["test-and-tag<br/>Test execution"]
        PACKAGE_TESTS["package-tests<br/>Installation validation"]
        DEPLOY["deploy<br/>Registry uploads"]
    end
    
    subgraph BUILD_MATRIX["Build Matrix"]
        UBUNTU_GCC["build-ubuntu20-gcc<br/>RelWithDebInfo"]
        UBUNTU_CLANG["build-ubuntu20-clang-debug<br/>Debug build"]
        WINDOWS_VS["conan-windows-release<br/>MSVC builds"]
        PYTHON_WHEEL["python-manylinux-2010-release<br/>Python packaging"]
        STATIC_BUILD["build-static<br/>Self-contained binary"]
    end
    
    subgraph PACKAGE_OUTPUTS["Package Outputs"]
        DEB_PACKAGES["Debian packages<br/>ddisasm, ddisasm-dbg"]
        CONAN_PACKAGES["Conan packages<br/>Cross-platform builds"]
        PYTHON_WHEELS["Python wheels<br/>PyPI distribution"]
        DOCKER_IMAGES["Docker images<br/>grammatech/ddisasm"]
        WINDOWS_ZIP["Windows ZIP<br/>Runtime package"]
    end
    
    BUILD_IMAGES --> PREBUILD
    PREBUILD --> BUILD
    BUILD --> BUILD_MATRIX
    BUILD_MATRIX --> BUILD_PACKAGES
    BUILD_PACKAGES --> TEST_AND_TAG
    TEST_AND_TAG --> PACKAGE_TESTS
    PACKAGE_TESTS --> DEPLOY
    DEPLOY --> PACKAGE_OUTPUTS
```

The pipeline supports both unstable (main branch) and stable (release branch) deployment workflows, with automatic package version management and multi-registry distribution.

Sources: [.ci/gitlab-ci.yml:29-41](), [.ci/gitlab-ci.yml:490-590](), [.ci/gitlab-ci.yml:852-885]()

### Key CI Jobs

| Job Category | Purpose | Key Jobs |
|--------------|---------|----------|
| Build Images | Docker container preparation | `build-ci-image-ubuntu20`, `build-ci-image-conan-ubuntu20` |
| Code Quality | Format and style checking | `check-format` (pre-commit hooks) |
| Native Builds | Platform-specific compilation | `build-ubuntu20-gcc`, `build-ubuntu20-clang-debug` |
| Package Builds | Distribution package creation | `build-ubuntu20-packages`, `conan-windows-release-package` |
| Testing | Validation and verification | `run-ubuntu20-gcc`, `test-ubuntu20-ddisasm-package` |
| Deployment | Registry and repository uploads | `conan-gcc9-release-publish`, `python-manylinux-2010-publish-internal` |

Sources: [.ci/gitlab-ci.yml:148-152](), [.ci/gitlab-ci.yml:459-478](), [.ci/gitlab-ci.yml:724-743]()

## Development Workflow

### Building from Source

1. **Configure Build Environment**:
```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo \
         -DDDISASM_GENERATE_MANY=ON \
         -DBUILD_FUNINFER=1
```

2. **Compile with Parallel Jobs**:
```bash
make -j8
```

3. **Run Tests**:
```bash
ctest -V
```

The build system automatically detects available architectures and generates appropriate Souffle code. Use `DDISASM_GENERATE_MANY=OFF` for faster builds during development.

### Conan Development Workflow

For dependency management and cross-platform builds:

1. **Setup Conan Environment**:
```bash
pip install conan~=1.59
conan profile new default --detect
conan remote add gitlab ${CI_API_V4_URL}/packages/conan
```

2. **Build with Conan**:
```bash
conan install . --build=missing
cmake .. -DENABLE_CONAN=ON
cmake --build . --parallel
```

Sources: [.ci/gitlab-ci.yml:83-90](), [.ci/gitlab-ci.yml:192-199]()

### Code Quality Standards

The project enforces code quality through automated tools configured in the CI pipeline:

- **clang-format**: C++ code formatting
- **black**: Python code formatting  
- **flake8**: Python linting
- **cmake-format**: CMake file formatting

All formatting checks run via `pre-commit run --all-files` in the `check-format` CI job.

Sources: [.ci/gitlab-ci.yml:148-152]()

---

