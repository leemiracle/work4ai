<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 9 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/GDDR6_8Gb_x16.ini](configs/GDDR6_8Gb_x16.ini)
- [configs/LPDDR4_8Gb_x16_2400.ini](configs/LPDDR4_8Gb_x16_2400.ini)
- [src/simple_stats.cc](src/simple_stats.cc)
- [src/simple_stats.h](src/simple_stats.h)

</details>



This document provides a detailed overview of the DRAMsim3 build system, explaining how to compile the simulator and describing the various build configurations available. For information about integrating DRAMsim3 with other simulators such as GEM5, SST, and ZSim, please see [Integration with Other Simulators](#9.1).

## Build System Overview

DRAMsim3 primarily uses CMake as its build system, with a minimum required version of 3.0.0. The CMake-based build system provides several advantages, including:

- Cross-platform compatibility
- Flexible configuration options
- Dependency management
- Support for both debug and release builds

For cases where CMake is not available, a basic Makefile is also provided, though it supports only the core functionality.

```mermaid
graph TD
    subgraph "Build System Components"
        CMake["CMakeLists.txt"]
        Makefile["Makefile (alternative)"]
    end

    subgraph "Build Options"
        Release["Release Build (default)"]
        Debug["Debug Build"]
        Thermal["Thermal Module (-DTHERMAL=1)"]
        CmdTrace["Command Trace (-DCMD_TRACE=1)"]
        AddrTrace["Address Trace (-DADDR_TRACE=1)"]
    end

    subgraph "Build Artifacts"
        LibDRAMsim3["libdramsim3.so (shared library)"]
        MainExe["dramsim3main (executable)"]
        TestExe["dramsim3test (tests)"]
        ThermalReplay["thermalreplay (optional)"]
    end

    CMake --> Release
    CMake --> Debug
    CMake --> Thermal
    CMake --> CmdTrace
    CMake --> AddrTrace
    
    Release --> LibDRAMsim3
    Release --> MainExe
    Release --> TestExe
    Debug --> LibDRAMsim3
    Debug --> MainExe
    Debug --> TestExe
    
    Thermal --> ThermalReplay
    Thermal --> LibDRAMsim3
```

Sources: [CMakeLists.txt:1-120]()

## Prerequisites

To build DRAMsim3, you need:

- CMake 3.0.0 or higher
- C++11 compatible compiler
- For thermal modeling (optional):
  - BLAS library
  - OpenMP
  - SuperLU library

## Basic Build Process

The recommended approach is to use out-of-source builds, which keep the build files separate from the source code.

```bash
# Create build directory
mkdir build
cd build

# Configure build
cmake ..

# Compile (using 4 cores)
make -j4
```

This process creates:
1. `libdramsim3.so` - The shared library in the project root directory
2. `dramsim3main` - The main executable in the build directory
3. `dramsim3test` - The test executable (exclude from all, needs to be built separately)

Sources: [README.md:14-42](), [CMakeLists.txt:29-42](), [CMakeLists.txt:90-97]()

## Build Configuration Options

DRAMsim3 supports several build configurations that can be enabled with CMake options:

| Option        | Description                                      | CMake Flag         |
|---------------|--------------------------------------------------|-------------------|
| Build Type    | Sets the build type (Debug/Release)              | `-DCMAKE_BUILD_TYPE=<type>` |
| Thermal       | Enables thermal modeling                        | `-DTHERMAL=1`      |
| Command Trace | Enables command tracing for validation          | `-DCMD_TRACE=1`    |
| Address Trace | Enables address tracing                         | `-DADDR_TRACE=1`   |

Example:
```bash
# Build with thermal module enabled
cmake .. -DTHERMAL=1

# Build with command tracing for validation with Verilog models
cmake .. -DCMD_TRACE=1
```

Sources: [CMakeLists.txt:4-12](), [CMakeLists.txt:44-76]()

## Main Components

```mermaid
classDiagram
    class "CMakeLists.txt" {
        Defines main build configuration
    }
    
    class "libdramsim3.so" {
        DRAMsim3 shared library
        +bankstate
        +channel_state
        +command_queue
        +configuration
        +controller
        +dram_system
        +memory_system
        +etc.
    }
    
    class "dramsim3main" {
        Main executable
        +main.cc
        +cpu.cc
    }
    
    class "dramsim3test" {
        Test executable
        +test_config.cc
        +test_dramsys.cc
        +test_hmcsys.cc
    }
    
    class "External Libraries" {
        Interface libraries
        +inih
        +fmt
        +args
        +json
    }
    
    "CMakeLists.txt" --> "libdramsim3.so" : configures
    "CMakeLists.txt" --> "dramsim3main" : configures
    "CMakeLists.txt" --> "dramsim3test" : configures
    "CMakeLists.txt" --> "External Libraries" : defines
    "libdramsim3.so" ..> "External Libraries" : uses
    "dramsim3main" ..> "libdramsim3.so" : links to
    "dramsim3test" ..> "libdramsim3.so" : links to
```

Sources: [CMakeLists.txt:14-28](), [CMakeLists.txt:29-42](), [CMakeLists.txt:90-97](), [CMakeLists.txt:99-119]()

### 1. DRAMsim3 Library

The core component is the shared library `libdramsim3.so`, which contains all the simulation functionality:

```cpp
add_library(dramsim3 SHARED
    src/bankstate.cc
    src/channel_state.cc
    src/command_queue.cc
    src/common.cc
    src/configuration.cc
    src/controller.cc
    src/dram_system.cc
    src/hmc.cc
    src/refresh.cc
    src/simple_stats.cc
    src/timing.cc
    src/memory_system.cc
)
```

The library includes components for:
- Memory system architecture (memory_system.cc)
- DRAM system implementation (dram_system.cc)
- Memory controller (controller.cc) 
- Command queue and scheduling (command_queue.cc)
- Bank and channel state tracking (bankstate.cc, channel_state.cc)
- Configuration handling (configuration.cc)
- Statistics collection (simple_stats.cc)
- Refresh mechanisms (refresh.cc)
- Hybrid Memory Cube support (hmc.cc)

This library is designed to be used both by the included executable and by external simulators.

Sources: [CMakeLists.txt:29-42](), [CMakeLists.txt:79-87]()

### 2. Main Executable

The `dramsim3main` executable provides a standalone way to run the DRAMsim3 simulator:

```cpp
add_executable(dramsim3main src/main.cc src/cpu.cc)
target_link_libraries(dramsim3main PRIVATE dramsim3 args)
```

It includes:
- A main program loop (main.cc) that handles simulation arguments and time advancement
- CPU models for generating memory requests (cpu.cc)

Sources: [CMakeLists.txt:90-97]()

### 3. Test Executable

The `dramsim3test` executable contains unit tests for the simulator:

```cpp
add_executable(dramsim3test EXCLUDE_FROM_ALL
    tests/test_config.cc
    tests/test_dramsys.cc
    tests/test_hmcsys.cc
)
target_link_libraries(dramsim3test Catch dramsim3)
```

Note that this is excluded from the default build target and must be built explicitly:

```bash
# Build and run tests
make dramsim3test
```

Sources: [CMakeLists.txt:99-119]()

## External Library Dependencies

DRAMsim3 depends on several external libraries, which are included as interface libraries:

| Library | Description | Usage |
|---------|-------------|-------|
| inih    | INI file parser | For reading configuration files |
| fmt     | Formatting library | For output formatting |
| args    | Argument parsing library | For command-line argument handling |
| json    | JSON library | For JSON output of statistics |
| Catch   | Unit testing framework | For test executable |

These libraries are included in the repository as header-only libraries and do not need to be installed separately.

Sources: [CMakeLists.txt:14-28]()

## Thermal Module (Optional)

DRAMsim3 includes an optional thermal modeling component that can be enabled with the `-DTHERMAL=1` CMake option.

When thermal modeling is enabled:

1. Additional dependencies are required:
   - BLAS library
   - OpenMP
   - SuperLU library (must be built separately)

2. Additional source files are compiled:
   - src/thermal.cc
   - src/sp_ienv.c
   - src/thermal_solver.c

3. An additional executable `thermalreplay` is built:
   ```cpp
   add_executable(thermalreplay src/thermal_replay.cc)
   target_link_libraries(thermalreplay dramsim3 inih)
   ```

The thermal module allows simulating the thermal behavior of DRAM systems, which is important for performance and reliability analysis in high-performance scenarios.

Sources: [CMakeLists.txt:44-68]()

## Build Output Configuration

The build process generates several artifacts:

1. The shared library is placed in the project root directory:
   ```cpp
   set_target_properties(dramsim3 PROPERTIES
       LIBRARY_OUTPUT_DIRECTORY ${PROJECT_SOURCE_DIR}
       CXX_STANDARD 11
       CXX_STANDARD_REQUIRED YES
       CXX_EXTENSIONS NO
   )
   ```

2. The main executable and test executable are placed in the build directory.

3. The C++11 standard is required for all components.

Sources: [CMakeLists.txt:82-87](), [CMakeLists.txt:93-97]()

## Runtime Output Configuration

The simulator generates statistics output at runtime. The amount and type of output are controlled by:

1. The `output_level` setting in the configuration file:
   ```ini
   [other]
   output_level = 1
   ```

2. The output formats include:
   - JSON epoch statistics (detailed timestep data)
   - JSON final statistics (summary)
   - Text format statistics

The `SimpleStats` class handles the generation of these statistics, collecting data during simulation and writing them to the appropriate output files.

Sources: [src/simple_stats.cc:107-144](), [configs/LPDDR4_8Gb_x16_2400.ini:65-68](), [configs/GDDR6_8Gb_x16.ini:65-68]()

## Troubleshooting and Common Issues

### SuperLU Dependency for Thermal Module

If building with thermal support (`-DTHERMAL=1`), you need to manually build the SuperLU library:

```bash
# Initialize git submodules to get SuperLU code
git submodule update --init

# Build SuperLU
cd ext/SuperLU_MT_3.1 && make lib
```

### Custom Build Flags

For specialized needs, you can pass additional compiler flags:

```bash
# Example: Add custom flags
cmake .. -DCMAKE_CXX_FLAGS="-fno-omit-frame-pointer -g"
```

### Out-of-Source Build Cleanup

To clean an out-of-source build:

```bash
# Remove build directory
rm -rf build/

# Create new build directory and start fresh
mkdir build
cd build
cmake ..
```

## Conclusion

The DRAMsim3 build system uses CMake to provide a flexible and portable way to compile the simulator. It supports different build configurations, optional components, and integration with other simulators. By using out-of-source builds, the process keeps the source code clean and makes it easy to try different build configurations.

For information about integrating DRAMsim3 with other simulators like GEM5, SST, and ZSim, please refer to the [Integration with Other Simulators](#9.1) wiki page.

---

