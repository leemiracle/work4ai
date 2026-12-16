<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 6 Building and Testing · fetched 2026-11-16 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CTestConfig.cmake](CTestConfig.cmake)
- [api/docs/bt.dox](api/docs/bt.dox)
- [api/docs/intro.dox](api/docs/intro.dox)
- [api/docs/release.dox](api/docs/release.dox)
- [api/docs/samples.dox](api/docs/samples.dox)
- [api/samples/CMakeLists.txt](api/samples/CMakeLists.txt)
- [api/samples/ssljack.c](api/samples/ssljack.c)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [make/DynamoRIOConfig.cmake.in](make/DynamoRIOConfig.cmake.in)
- [make/copy.bat](make/copy.bat)
- [make/package.cmake](make/package.cmake)
- [make/policies.cmake](make/policies.cmake)
- [make/utils.cmake](make/utils.cmake)
- [make/utils_exposed.cmake](make/utils_exposed.cmake)
- [suite/nightly.cmake](suite/nightly.cmake)
- [suite/runsuite.cmake](suite/runsuite.cmake)
- [suite/runsuite_common_post.cmake](suite/runsuite_common_post.cmake)
- [suite/runsuite_common_pre.cmake](suite/runsuite_common_pre.cmake)
- [suite/runsuite_wrapper.pl](suite/runsuite_wrapper.pl)
- [suite/tests/CMakeLists.txt](suite/tests/CMakeLists.txt)

</details>



This page describes DynamoRIO's CMake-based build system and test infrastructure. It covers how the project is configured, compiled, tested, and packaged for distribution across multiple platforms and architectures.

For information about using DynamoRIO in your own projects, see the client API documentation. For information about the CI/CD pipeline configuration files themselves (.yml files), see the repository root.

## Overview

DynamoRIO uses CMake (minimum version 3.14) as its build system generator and CTest for test execution [CMakeLists.txt:48-50](). The build system supports multiple platforms (Windows, Linux, macOS, Android) and architectures (x86, x64, ARM, AArch64, RISC-V) [api/docs/intro.dox:43-53]().

The test infrastructure is organized around `runsuite.cmake`, which orchestrates multiple build configurations and test runs [suite/runsuite.cmake:34-43](). For continuous integration, `runsuite_wrapper.pl` wraps the test suite and provides additional CI-specific functionality like output parsing and failure analysis [suite/runsuite_wrapper.pl:33-44]().

**Key Components:**
- **CMakeLists.txt**: Root build configuration [CMakeLists.txt:1-120]()
- **suite/runsuite.cmake**: Test suite orchestration [suite/runsuite.cmake:1-100]()
- **suite/runsuite_wrapper.pl**: CI wrapper script [suite/runsuite_wrapper.pl:1-100]()
- **make/package.cmake**: Package generation [make/package.cmake:1-50]()
- **make/DynamoRIOConfig.cmake.in**: Exported configuration for clients [make/DynamoRIOConfig.cmake.in:1-110]()

## CMake Build System Architecture

```mermaid
graph TB
    subgraph "Build System Entry Points"
        ROOT["CMakeLists.txt<br/>Root configuration"]
        CORE_CMAKE["core/CMakeLists.txt<br/>Core library"]
        SAMPLES_CMAKE["api/samples/CMakeLists.txt<br/>Sample clients"]
    end
    
    subgraph "Configuration and Utilities"
        POLICIES["make/policies.cmake<br/>CMake policy settings"]
        UTILS["make/utils.cmake<br/>Build utilities"]
        UTILS_EXPOSED["make/utils_exposed.cmake<br/>Exported utilities"]
    end
    
    subgraph "Generated Files"
        CONFIG_H["configure.h<br/>C preprocessor config"]
        DR_CONFIG["DynamoRIOConfig.cmake<br/>Export configuration"]
        AARCH64_GEN["AArch64 codec headers<br/>dr_ir_opcodes_aarch64.h"]
        RISCV64_GEN["RISC-V codec headers<br/>dr_ir_opcodes_riscv64.h"]
    end
    
    subgraph "Build Outputs"
        DYNAMORIO_LIB["dynamorio.dll/so<br/>Core library"]
        DRRUN["drrun<br/>Launcher tool"]
        SAMPLES["Sample clients<br/>bbcount, memtrace, etc"]
    end
    
    ROOT -->|includes| POLICIES
    ROOT -->|includes| UTILS
    ROOT -->|adds subdirectory| CORE_CMAKE
    
    CORE_CMAKE -->|builds| DYNAMORIO_LIB
    CORE_CMAKE -->|generates| AARCH64_GEN
    CORE_CMAKE -->|generates| RISCV64_GEN
    
    SAMPLES_CMAKE -->|builds| SAMPLES
    
    ROOT -->|exports| DR_CONFIG
    DR_CONFIG -->|includes| UTILS_EXPOSED
```

**Sources:** [CMakeLists.txt:48-140](), [core/CMakeLists.txt:66-114](), [make/DynamoRIOConfig.cmake.in:32-110]()

### Root CMakeLists.txt Configuration

The root `CMakeLists.txt` handles project-wide configuration, including policy setup via `make/policies.cmake` [CMakeLists.txt:52](). It manages architecture detection and sets global variables like `X64` or `DEBUG` [CMakeLists.txt:122-130]().

**Key Variables Set:**
- `X64`: Set if building for 64-bit architectures [make/utils.cmake:126-128]().
- `DEBUG`: Enables assertions and logging [CMakeLists.txt:69-73]().
- `CMAKE_BUILD_TYPE`: Standard CMake build type (Debug, Release, RelWithDebInfo) [CMakeLists.txt:114-120]().

**Sources:** [CMakeLists.txt:48-131](), [make/utils.cmake:114-131]()

### Build Options and Configuration

The build system exposes numerous options through CMake cache variables:

**Major Options:**
- `BUILD_PACKAGE`: Build for packaging purposes, performing glibc checks [CMakeLists.txt:163]().
- `DISABLE_FORMAT_CHECKS`: Disable clang-format and style checks [CMakeLists.txt:124-131]().
- `OPTIMIZE_SAMPLES`: Build samples with optimizations to increase clean call inlining [api/samples/CMakeLists.txt:112-115]().

**Sources:** [CMakeLists.txt:124-163](), [api/samples/CMakeLists.txt:112-120]()

### Generated Files and Code Generation

Several files are generated during the build configuration:

1. **AArch64 Codec Files**: Opcode and ISA feature headers generated via `make/CMake_aarch64_gen_codec.cmake` [core/CMakeLists.txt:66-89]().
2. **RISC-V Codec Files**: Opcode and macro headers generated via `make/CMake_riscv64_gen_codec.cmake` [core/CMakeLists.txt:91-114]().
3. **Windows Event Files**: Generated via `make/CMake_events.cmake` [core/CMakeLists.txt:47-58]().
4. **Export Configuration**: `DynamoRIOConfig.cmake` is generated from a template to support `find_package()` [make/DynamoRIOConfig.cmake.in:32-56]().

**Sources:** [core/CMakeLists.txt:47-114](), [make/DynamoRIOConfig.cmake.in:32-56]()

## Test Suite Infrastructure

The test suite is built on CTest and uses a multi-layered script approach for flexibility and reusability.

```mermaid
graph TB
    subgraph "Test Suite Entry Points"
        RUNSUITE_WRAPPER["runsuite_wrapper.pl<br/>CI driver script"]
        CTEST_CMD["ctest -S runsuite.cmake"]
    end
    
    subgraph "Core Test Scripts"
        RUNSUITE_CMAKE["runsuite.cmake<br/>Main test orchestration"]
        COMMON_PRE["runsuite_common_pre.cmake<br/>Setup and arg parsing"]
    end
    
    subgraph "Configuration"
        TEST_ARGS["Script arguments:<br/>automated_ci, long, debug_only"]
        BASE_CACHE["Base cache variables:<br/>BUILD_TESTS<br/>TEST_LONG"]
    end
    
    subgraph "Test Execution"
        CTEST_TEST["ctest_test()<br/>Run test suite"]
        MAIN_RUN_LIST["main_run_list<br/>suite/tests/CMakeLists.txt"]
    end
    
    RUNSUITE_WRAPPER -->|executes| CTEST_CMD
    CTEST_CMD -->|includes| COMMON_PRE
    COMMON_PRE -->|processes| TEST_ARGS
    
    RUNSUITE_CMAKE -->|includes| COMMON_PRE
    RUNSUITE_CMAKE -->|configures| MAIN_RUN_LIST
    MAIN_RUN_LIST -->|defines runs| CTEST_TEST
```

**Sources:** [suite/runsuite_wrapper.pl:159-160](), [suite/runsuite.cmake:43-56](), [suite/tests/CMakeLists.txt:102-142]()

### Test Suite Script Arguments

The test scripts accept various arguments to control behavior:

- `automated_ci`: Enable CI-specific behaviors [suite/runsuite.cmake:57-58]().
- `long`: Run extended test suite [suite/runsuite_common_pre.cmake:125-127]().
- `debug_only`: Only build debug configurations [suite/runsuite.cmake:78-79]().
- `32_only` / `64_only`: Limit architecture builds [suite/runsuite_common_pre.cmake:135-140]().

**Sources:** [suite/runsuite.cmake:56-85](), [suite/runsuite_common_pre.cmake:88-144]()

### Runtime Option Testing

DynamoRIO tests are run with various runtime options defined in `suite/tests/CMakeLists.txt`. The `main_run_list` contains combinations such as `-code_api`, `-opt_memory`, and `-thread_private` [suite/tests/CMakeLists.txt:102-135](). Tests are filtered by OS and architecture (e.g., `WIN::`, `LIN::`, `X86::`) [suite/tests/CMakeLists.txt:89-96]().

**Sources:** [suite/tests/CMakeLists.txt:74-142]()

## Continuous Integration Wrapper

The `runsuite_wrapper.pl` script provides CI-specific functionality, acting as a driver for automated CI [suite/runsuite_wrapper.pl:33-35]().

### Wrapper Responsibilities

1. **Output Handling**: Uses a tee mechanism to provide incremental output and avoid CI timeouts [suite/runsuite_wrapper.pl:87-89]().
2. **Package Support**: Can trigger package builds via `make/package.cmake` [suite/runsuite_wrapper.pl:121-147]().
3. **Failure Analysis**: Maintains ignore lists for known flaky tests on different platforms (e.g., AArch64) [suite/runsuite_wrapper.pl:178-200]().

**Sources:** [suite/runsuite_wrapper.pl:87-169]()

## Package Generation

Package generation is handled by `make/package.cmake` and CPack. The distribution includes the core DynamoRIO libraries (debug and release for 32/64-bit), header files, and sample clients [api/docs/release.dox:56-92]().

### Client Build Integration

External projects use `DynamoRIOConfig.cmake` to integrate. The primary functions provided are:
- `configure_DynamoRIO_client()`: For building DR clients [make/DynamoRIOConfig.cmake.in:55]().
- `configure_DynamoRIO_standalone()`: For using DR as a standalone library [make/DynamoRIOConfig.cmake.in:65]().
- `use_DynamoRIO_extension()`: To link with extensions like `drmgr` or `drx` [api/samples/CMakeLists.txt:158-160]().

**Sources:** [make/DynamoRIOConfig.cmake.in:34-124](), [api/samples/CMakeLists.txt:155-170]()

---

For details on the build system, see [CMake Build System](#6.1).
For details on the test suite, see [Test Suite Infrastructure](#6.2).
For details on CI, see [Continuous Integration](#6.3).
For details on packaging, see [Package Generation](#6.4).

---

