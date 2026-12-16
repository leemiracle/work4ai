<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/thrust · page 5 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [ci/axis/cpu.yml](ci/axis/cpu.yml)
- [ci/axis/gpu.yml](ci/axis/gpu.yml)
- [ci/common/build.bash](ci/common/build.bash)
- [ci/common/determine_build_parallelism.bash](ci/common/determine_build_parallelism.bash)
- [ci/common/memmon.py](ci/common/memmon.py)
- [ci/common/memmon_config/procps/toprc](ci/common/memmon_config/procps/toprc)
- [ci/cpu/build.bash](ci/cpu/build.bash)
- [ci/gpu/build.bash](ci/gpu/build.bash)
- [ci/local/build.bash](ci/local/build.bash)
- [cmake/AppendOptionIfAvailable.cmake](cmake/AppendOptionIfAvailable.cmake)
- [cmake/DetectSupportedStandards.cmake](cmake/DetectSupportedStandards.cmake)
- [cmake/PrintCTestRunTimes.cmake](cmake/PrintCTestRunTimes.cmake)
- [cmake/PrintNinjaBuildTimes.cmake](cmake/PrintNinjaBuildTimes.cmake)
- [cmake/ThrustBuildCompilerTargets.cmake](cmake/ThrustBuildCompilerTargets.cmake)
- [cmake/ThrustBuildTargetList.cmake](cmake/ThrustBuildTargetList.cmake)
- [cmake/ThrustCompilerHacks.cmake](cmake/ThrustCompilerHacks.cmake)
- [cmake/ThrustCudaConfig.cmake](cmake/ThrustCudaConfig.cmake)
- [cmake/ThrustFindThrust.cmake](cmake/ThrustFindThrust.cmake)
- [cmake/ThrustMultiConfig.cmake](cmake/ThrustMultiConfig.cmake)
- [cmake/detect_compute_archs.cu](cmake/detect_compute_archs.cu)
- [generate_mk.py](generate_mk.py)
- [internal/benchmark/bench.mk](internal/benchmark/bench.mk)
- [internal/build/common_build.mk](internal/build/common_build.mk)
- [internal/build/common_compiler.mk](internal/build/common_compiler.mk)
- [internal/build/common_detect.mk](internal/build/common_detect.mk)
- [internal/build/generic_example.mk](internal/build/generic_example.mk)
- [internal/build/generic_test.mk](internal/build/generic_test.mk)
- [internal/build/testframework.mk](internal/build/testframework.mk)
- [internal/build/warningstester.mk](internal/build/warningstester.mk)
- [testing/async_reduce.cmake](testing/async_reduce.cmake)
- [testing/cuda/CMakeLists.txt](testing/cuda/CMakeLists.txt)
- [testing/unittest_static_assert.cmake](testing/unittest_static_assert.cmake)
- [thrust/cmake/FindTBB.cmake](thrust/cmake/FindTBB.cmake)
- [thrust/detail/config/deprecated.h](thrust/detail/config/deprecated.h)
- [thrust/detail/dependencies_aware_execution_policy.h](thrust/detail/dependencies_aware_execution_policy.h)

</details>



The Thrust build system is designed to support compiling the Thrust library across multiple backends (CUDA, CPP, OpenMP, TBB), C++ dialects (11, 14, 17, 20), and platforms. This page describes the three main components of the build system: CMake, Makefile, and CI scripts, and explains how they work together to build and test Thrust.

For information about installation, see the project's README file. For details about the testing framework, see [Testing Framework](#6).

## Overview

Thrust's build infrastructure consists of three main components:

```mermaid
graph TD
    subgraph "Thrust Build System"
        A["CMake Build System"] 
        B["Makefile Build System"]
        C["CI Build System"]
    end
    
    A --> D["Multi-Config Support"]
    A --> E["Target Generation"]
    A --> F["CUDA Configuration"]
    
    B --> G["Project Generation"]
    B --> H["Common Build Utilities"]
    
    C --> I["Build Scripts"]
    C --> J["Coverage Plans"]
    C --> K["Memory Monitoring"]
    
    style A stroke-width:2px
    style B stroke-width:1px
    style C stroke-width:2px
```

1. **CMake Build System** - The primary modern build system, providing a flexible way to build Thrust libraries, tests, examples, and benchmarks.
2. **Makefile Build System** - A legacy build system maintained for compatibility with existing workflows.
3. **CI Build System** - Scripts used for automated testing in continuous integration pipelines.

Sources: [CMakeLists.txt](), [Makefile](), [ci/common/build.bash]()

## CMake Build System

### Project Configuration

The top-level CMakeLists.txt defines the project and provides various configuration options:

```mermaid
graph TD
    subgraph "CMake Configuration Options"
        A["THRUST_ENABLE_HEADER_TESTING"] --> A1["Test that all public headers compile"]
        B["THRUST_ENABLE_TESTING"] --> B1["Build Thrust testing suite"]
        C["THRUST_ENABLE_EXAMPLES"] --> C1["Build Thrust examples"]
        D["THRUST_ENABLE_BENCHMARKS"] --> D1["Build Thrust runtime benchmarks"]
        E["THRUST_INCLUDE_CUB_CMAKE"] --> E1["Build CUB tests and examples (requires CUDA)"]
        F["THRUST_ENABLE_INSTALL_RULES"] --> F1["Enable installation of Thrust"]
    end
```

Key options include:

- `THRUST_ENABLE_HEADER_TESTING` - Test that all public headers compile (default: ON)
- `THRUST_ENABLE_TESTING` - Build Thrust testing suite (default: ON)
- `THRUST_ENABLE_EXAMPLES` - Build Thrust examples (default: ON)
- `THRUST_ENABLE_BENCHMARKS` - Build Thrust runtime benchmarks (default: OFF)
- `THRUST_INCLUDE_CUB_CMAKE` - Build CUB tests and examples (default: OFF)

The CMake build system first determines whether Thrust is the top-level project or a subproject:

```cmake
if ("${CMAKE_SOURCE_DIR}" STREQUAL "${CMAKE_CURRENT_LIST_DIR}")
  set(THRUST_TOPLEVEL_PROJECT ON)
else()
  set(THRUST_TOPLEVEL_PROJECT OFF)
endif()
```

This affects the default behavior of some options, such as whether to install Thrust:

```cmake
option(THRUST_ENABLE_INSTALL_RULES "Enable installation of Thrust" ${THRUST_TOPLEVEL_PROJECT})
```

Sources: [CMakeLists.txt:1-86]()

### Multi-Configuration Support

Thrust supports building multiple configurations simultaneously, controlled by the `THRUST_ENABLE_MULTICONFIG` option:

```mermaid
graph TD
    subgraph "Multi-Configuration System"
        A["Host Systems"] --> A1["CPP"]
        A --> A2["TBB"]
        A --> A3["OMP"]
        
        B["Device Systems"] --> B1["CUDA"]
        B --> B2["CPP"]
        B --> B3["TBB"]
        B --> B4["OMP"]
        
        C["C++ Dialects"] --> C1["C++11"]
        C --> C2["C++14"]
        C --> C3["C++17"]
        C --> C4["C++20"]
        
        D["Workload Types"] --> D1["SMALL (3 configs)"]
        D --> D2["MEDIUM (6 configs)"]
        D --> D3["LARGE (8 configs)"]
        D --> D4["FULL (12 configs)"]
    end
```

When multi-configuration is enabled, you can specify:

1. **Host Systems** - The systems that control execution
   ```cmake
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_CPP "Generate build configurations that use CPP." ON)
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_TBB "Generate build configurations that use TBB." OFF)
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_OMP "Generate build configurations that use OpenMP." OFF)
   ```

2. **Device Systems** - The systems that execute code
   ```cmake
   option(THRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA "Generate build configurations that use CUDA." ON)
   ```

3. **C++ Dialects** - The C++ standards to use
   ```cmake
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_ALL "Generate build configurations for all C++ standards supported by the configured compilers." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_LATEST "Generate a single build configuration for the most recent C++ standard supported by the configured compilers." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP11 "Generate C++11 build configurations." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP14 "Generate C++14 build configurations." ON)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP17 "Generate C++17 build configurations." OFF)
   option(THRUST_MULTICONFIG_ENABLE_DIALECT_CPP20 "Generate C++20 build configurations." OFF)
   ```

4. **Workload Type** - Controls how many host/device combinations are built
   ```cmake
   set(THRUST_MULTICONFIG_WORKLOAD SMALL CACHE STRING
     "Limit host/device configs: SMALL (up to 3 h/d combos per dialect), MEDIUM(6), LARGE(8), FULL(12)"
   )
   ```

Sources: [cmake/ThrustMultiConfig.cmake:1-129]()

### Target Generation

Targets are generated for each enabled configuration using the `thrust_build_target_list()` function defined in `cmake/ThrustBuildTargetList.cmake`. This function:

1. Initializes the `THRUST_TARGETS` list
2. For each valid combination of host system, device system, and C++ dialect:
   - Creates a target with the name format `thrust.<host>.<device>.cpp<dialect>`
   - Sets properties on the target to record its configuration
   - Adds the target to the `THRUST_TARGETS` list

```mermaid
graph TD
    A["thrust_build_target_list()"] --> B["Initialize THRUST_TARGETS list"]
    
    B --> C["Check if THRUST_ENABLE_MULTICONFIG is enabled"]
    
    C --"Yes"--> D["_thrust_build_target_list_multiconfig()"]
    D --> D1["For each Host System"]
    D1 --> D2["For each Device System"]
    D2 --> D3["For each C++ Dialect"]
    D3 --> D4["Check if configuration is valid"]
    D4 --> D5["Create target: thrust.host.device.cppdialect"]
    D5 --> D6["Add target to THRUST_TARGETS list"]
    
    C --"No"--> E["_thrust_build_target_list_singleconfig()"]
    E --> E1["Create single target: thrust"]
    E1 --> E2["Add target to THRUST_TARGETS list"]
```

For example, with CPP host, CUDA device, and C++14, the following target would be created:
```
thrust.cpp.cuda.cpp14
```

Sources: [cmake/ThrustBuildTargetList.cmake:1-339]()

### CUDA Configuration

CUDA-specific configuration is handled in `cmake/ThrustCudaConfig.cmake`, which:

1. Enables CUDA as a language
2. Defines known compute architectures (SM versions)
3. Splits CUDA flags into base flags and flags for Relocatable Device Code (RDC) and non-RDC builds
4. Auto-detects compute architectures on the current system if requested
5. Sets up compiler-specific CUDA flags

```mermaid
graph TD
    A["ThrustCudaConfig.cmake"] --> B["Enable CUDA language"]
    B --> C["Define known compute architectures (SM versions)"]
    C --> D["Split CUDA flags for RDC and non-RDC builds"]
    
    D --> E["Auto-detect compute architectures if requested"]
    E --> F["Enable/disable specific compute architectures"]
    
    F --> G["Configure RDC options for tests and examples"]
    G --> H["Set final CUDA flags"]
```

For each compute architecture, an option is added to enable or disable it:

```cmake
option(THRUST_ENABLE_COMPUTE_50 "Enable code generation for sm_50" ON)
option(THRUST_ENABLE_COMPUTE_60 "Enable code generation for sm_60" ON)
# ...
```

Options are also provided to control RDC (Relocatable Device Code) usage:

```cmake
option(THRUST_ENABLE_TESTS_WITH_RDC
  "Build all Thrust tests with RDC; tests that require RDC are not affected by this option."
  ${option_init}
)
```

Sources: [cmake/ThrustCudaConfig.cmake:1-200]()

### Compiler Configuration

Compiler-specific configuration is handled in `cmake/ThrustBuildCompilerTargets.cmake`, which:

1. Creates compiler interface targets with appropriate compiler flags
2. Sets up warning flags and options for different compilers
3. Configures dialect-specific compiler options

```cmake
function(thrust_build_compiler_targets)
  # ... Set up compiler flags based on compiler ID ...
  
  add_library(thrust.compiler_interface INTERFACE)
  # ... Add compiler flags to the interface target ...
  
  add_library(thrust.promote_cudafe_warnings INTERFACE)
  # ... Add CUDA-specific warning flags ...
  
  add_library(thrust.silence_unreachable_code_warnings INTERFACE)
  # ... Add flags to silence unreachable code warnings ...
  
  add_library(thrust.compiler_interface_cpp11 INTERFACE)
  add_library(thrust.compiler_interface_cpp14 INTERFACE)
  # ... Add dialect-specific compiler flags ...
endfunction()
```

Sources: [cmake/ThrustBuildCompilerTargets.cmake:1-191]()

## Makefile Build System

### Overview

The Makefile-based build system is an alternative to the CMake system, primarily used for compatibility with existing build systems and workflows.

```mermaid
graph TD
    A["Top-level Makefile"] --> B["generate_mk.py"]
    B --> C["Generate individual makefiles"]
    C --> C1["Test makefiles (*.mk)"]
    C --> C2["Example makefiles (*.mk)"]
    C --> C3["testing.mk/examples.mk/dependencies.mk"]
    
    A --> D["Common Build Utilities"]
    D --> D1["common_build.mk"]
    D --> D2["common_compiler.mk"]
    D --> D3["common_detect.mk"]
    
    C1 --> E["generic_test.mk"]
    C2 --> F["generic_example.mk"]
    
    E --> G["common_build.mk"]
    F --> G
```

The top-level `Makefile` defines the project and sets up various options:

```makefile
# Force C++11 mode. NVCC will ignore it if the host compiler doesn't support it.
export CXX_STD := c++11

export CCCL_ENABLE_DEPRECATIONS := 1

export VERBOSE := 1
```

It also sets up environment variables to control what gets built:

```makefile
# Use these environment variables to control what gets built:
#
#   TEST_ALL
#   TEST_UNITTESTS
#   TEST_EXAMPLES
#   TEST_BENCH
#   TEST_OTHER
```

Sources: [Makefile:1-160]()

### Project Generation

The Makefile system uses `generate_mk.py` to generate build files for tests and examples. This script:

1. Scans through unit tests and examples in the Thrust source directory
2. Generates a makefile for each test and example
3. Also generates `testing.mk`, `examples.mk`, and `dependencies.mk`

```python
def generate_test_mk(mk_path, test_path, group, TEST_DIR):
    print('Generating makefiles in "'+mk_path+'" for tests in "'+test_path+'"')
    src_cu  = Glob("*.cu",  test_path, ".*testframework.cu$")
    src_cxx = Glob("*.cpp", test_path)
    src_cu.sort();
    src_cxx.sort();
    src_all = src_cu + src_cxx;
    tests_all = []
    dependencies_all = []
    for s in src_all:
        fn = os.path.splitext(os.path.basename(s));
        t = "thrust."+group+"."+fn[0]
        e = fn[1]
        mkfile = test_template % {"TEST_SRC" : s,  "TEST_NAME" : t}
        f = open(os.path.join(mk_path,t+".mk"), 'w')
        f.write(mkfile)
        f.close()
        tests_all.append(os.path.join(mk_path,t))
        dependencies_all.append(t+": testframework")
    return [tests_all, dependencies_all]
```

Sources: [generate_mk.py:1-146]()

### Common Build Utilities

Common build configurations are defined in:
- `internal/build/common_build.mk` - Common build rules
- `internal/build/common_compiler.mk` - Compiler-specific flags
- `internal/build/common_detect.mk` - Platform detection

These files handle compiler detection, flag configuration, and platform-specific settings.

Sources: [internal/build/common_build.mk:1-89](), [internal/build/common_compiler.mk:1-160](), [internal/build/common_detect.mk:1-15]()

## CI Build System

### Overview

The CI build system consists of scripts that are used in automated testing pipelines:

```mermaid
graph TD
    A["ci/common/build.bash"] --> B["Configure Build Environment"]
    B --> C["Determine Build Parallelism (determine_build_parallelism.bash)"]
    C --> D["Configure CMake"]
    D --> E["Start Memory Monitoring (memmon.py)"]
    E --> F["Build Code"]
    F --> G["Stop Memory Monitoring"]
    G --> H["Run Tests"]
    H --> I["Check Memory Monitoring Results"]
    I --> J["Report Build/Test Results"]
    
    K["Coverage Plan (Exhaustive/Thorough/Minimal)"] --> D
    L["Build Type (CPU/GPU)"] --> D
    M["Compiler Type (gcc, clang, nvcxx)"] --> D
```

The main build script is `ci/common/build.bash`, which:

1. Configures the build environment
2. Determines build parallelism
3. Configures CMake with appropriate flags
4. Builds the code
5. Runs the tests
6. Reports results

```bash
source ${WORKSPACE}/ci/common/determine_build_parallelism.bash ${DETERMINE_PARALLELISM_FLAGS}
echo_and_run_timed "Configure" cmake .. --log-level=VERBOSE ${CMAKE_FLAGS}
echo_and_run_timed "Build" cmake --build . ${CMAKE_BUILD_FLAGS} -j ${PARALLEL_LEVEL}
echo_and_run_timed "Test" ctest ${CTEST_FLAGS}
```

Sources: [ci/common/build.bash:1-439]()

### Coverage Plans

The CI system supports different coverage plans which control how many configurations are built and tested:

- **Exhaustive** - Builds and tests all configurations
- **Thorough** - Builds and tests a subset of configurations
- **Minimal** - Builds and tests a minimal set of configurations

```bash
case "${COVERAGE_PLAN}" in
  Exhaustive)
    append CMAKE_FLAGS "-DTHRUST_ENABLE_MULTICONFIG=ON"
    append CMAKE_FLAGS "-DTHRUST_IGNORE_DEPRECATED_CPP_11=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_DIALECT_ALL=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_CPP=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_TBB=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_OMP=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_ENABLE_SYSTEM_CUDA=ON"
    append CMAKE_FLAGS "-DTHRUST_INCLUDE_CUB_CMAKE=ON"
    append CMAKE_FLAGS "-DTHRUST_MULTICONFIG_WORKLOAD=LARGE"
    ;;
  # ... other plans ...
esac
```

The coverage plan is determined automatically based on the build type and mode:

```bash
if [[ -z "${COVERAGE_PLAN}" ]]; then
  if [[ "${CXX_TYPE}" == "nvcxx" ]]; then
    COVERAGE_PLAN="Minimal"
  elif [[ "${BUILD_TYPE}" == "cpu" ]] && [[ "${BUILD_MODE}" == "branch" ]]; then
    COVERAGE_PLAN="Exhaustive"
  elif [[ "${BUILD_TYPE}" == "cpu" ]]; then
    COVERAGE_PLAN="Thorough"
  elif [[ "${BUILD_TYPE}" == "gpu" ]]; then
    COVERAGE_PLAN="Minimal"
  fi
fi
```

Sources: [ci/common/build.bash:178-251]()

### Memory Monitoring

The CI system monitors memory usage during the build using `memmon.py` to ensure that no build step exceeds a specified memory threshold:

```bash
# Monitor memory usage. Thresholds in GiB:
python3 ${WORKSPACE}/ci/common/memmon.py \
  --log-threshold 0.0 \
  --fail-threshold ${MIN_MEMORY_PER_THREAD} \
  --log-file ${MEMMON_LOG} \
  &
memmon_pid=$!
```

The script monitors memory usage of all processes and logs if any exceeds the threshold:

```python
if mem >= args.fail_threshold:
    # Print a notice immediately -- this helps identify the failures
    # as they happen, since `com` may not provide enough info.
    print("memmon.py failure: Build step exceed memory threshold:\n"
          "  - Threshold: %3.1f GiB\n"
          "  - Usage:     %3.1f GiB\n"
          "  - Command:   %s" % (args.fail_threshold, mem, com))
```

Sources: [ci/common/memmon.py:1-111]()

### Build Parallelism Detection

The CI system detects available build parallelism using `determine_build_parallelism.bash`, which:

1. Detects the number of logical and physical CPUs
2. Determines the total available memory
3. Calculates the maximum number of build threads based on CPU and memory constraints
4. Sets the `PARALLEL_LEVEL` environment variable

```bash
export CPU_BOUND_THREADS=$(awk "BEGIN { printf \"%.04g\", int(${PHYSICAL_CPUS} * ${MAX_THREADS_PER_CORE}) }")
export MEM_BOUND_THREADS=$(awk "BEGIN { printf \"%.04g\", int(${TOTAL_MEM} / ${MIN_MEMORY_PER_THREAD}) }")

if [[ -z "${PARALLEL_LEVEL}" ]]; then
  # Pick the smaller of the two as the default.
  if [[ "${MEM_BOUND_THREADS}" -lt "${CPU_BOUND_THREADS}" ]]; then
    export PARALLEL_LEVEL=${MEM_BOUND_THREADS}
  else
    export PARALLEL_LEVEL=${CPU_BOUND_THREADS}
  fi
fi
```

Sources: [ci/common/determine_build_parallelism.bash:1-119]()

## Using the Build System

### Building with CMake

To build Thrust using CMake:

```bash
mkdir build && cd build
cmake ..
cmake --build .
```

To run tests:

```bash
ctest
```

To build with specific options:

```bash
cmake .. -DTHRUST_ENABLE_MULTICONFIG=ON -DTHRUST_MULTICONFIG_WORKLOAD=SMALL
cmake --build .
```

### Building with Makefile

To build Thrust using the Makefile system:

```bash
make
```

To build specific components:

```bash
make TEST_UNITTESTS=1 TEST_EXAMPLES=1
```

### Building Locally with CI Scripts

To build Thrust locally using the CI scripts:

```bash
./ci/local/build.bash
```

You can specify build options:

```bash
./ci/local/build.bash --coverage-plan Thorough --cmake-build-type Release
```

## Continuous Integration

Thrust uses GitHub Actions for continuous integration testing. The CI configuration is defined in YAML files in the `ci/axis` directory:

- `ci/axis/cpu.yml` - Configuration for CPU-only builds
- `ci/axis/gpu.yml` - Configuration for GPU builds

These files define the testing matrix, specifying combinations of:
- SDK type and version
- Operating system type and version
- Compiler type and version

```yaml
SDK_TYPE:
  - cuda

SDK_VER:
  - 11.7.0-devel

OS_TYPE:
  - ubuntu

OS_VER:
  - 20.04

CXX_TYPE:
  - gcc

CXX_VER:
  - 9
```

The CI system builds and tests Thrust using the `ci/cpu/build.bash` and `ci/gpu/build.bash` scripts, which are thin wrappers around `ci/common/build.bash`.

Sources: [ci/axis/cpu.yml:1-62](), [ci/axis/gpu.yml:1-23](), [ci/cpu/build.bash:1-15](), [ci/gpu/build.bash:1-15]()

## Summary

The Thrust build system is a comprehensive and flexible system that supports multiple backends, dialects, and platforms. It provides both CMake and Makefile-based build systems, as well as CI scripts for automated testing. The system is designed to be extensible and configurable, allowing for easy addition of new backends and dialects.

Main components:
- CMake Build System - Primary modern build system
- Makefile Build System - Legacy build system for compatibility
- CI Build System - Scripts for automated testing

Key features:
- Multi-configuration support (host systems, device systems, C++ dialects)
- CUDA configuration (compute architectures, RDC support)
- Memory monitoring during builds
- Flexible coverage plans for CI testing

Sources: [CMakeLists.txt](), [Makefile](), [ci/common/build.bash]()

---

