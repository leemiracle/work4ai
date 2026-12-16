<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 10 Testing and Simulation · fetched 2026-11-19 -->

# Testing and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/windows-boost-test.yml](.github/workflows/windows-boost-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/c/test/unit/third_party/CMakeLists.txt](bindings/c/test/unit/third_party/CMakeLists.txt)
- [cmake/AddFdbTest.cmake](cmake/AddFdbTest.cmake)
- [cmake/CompileBoost.cmake](cmake/CompileBoost.cmake)
- [cmake/CompileRocksDB.cmake](cmake/CompileRocksDB.cmake)
- [cmake/CompileZstd.cmake](cmake/CompileZstd.cmake)
- [cmake/ConfigureCompiler.cmake](cmake/ConfigureCompiler.cmake)
- [cmake/FDBComponents.cmake](cmake/FDBComponents.cmake)
- [cmake/FindRocksDB.cmake](cmake/FindRocksDB.cmake)
- [cmake/GetFmt.cmake](cmake/GetFmt.cmake)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [cmake/user-config.jam.cmake](cmake/user-config.jam.cmake)
- [contrib/boost_zstd/zstd.cpp](contrib/boost_zstd/zstd.cpp)
- [fdbbackup/FileConverter.cpp](fdbbackup/FileConverter.cpp)
- [fdbclient/BackupContainerLocalDirectory.cpp](fdbclient/BackupContainerLocalDirectory.cpp)
- [fdbclient/CMakeLists.txt](fdbclient/CMakeLists.txt)
- [fdbrpc/CMakeLists.txt](fdbrpc/CMakeLists.txt)
- [fdbrpc/include/fdbrpc/simulator.h](fdbrpc/include/fdbrpc/simulator.h)
- [fdbrpc/sim2.cpp](fdbrpc/sim2.cpp)
- [fdbserver/CMakeLists.txt](fdbserver/CMakeLists.txt)
- [fdbserver/SimulatedCluster.cpp](fdbserver/SimulatedCluster.cpp)
- [fdbserver/consistencyscan/ConsistencyScan.cpp](fdbserver/consistencyscan/ConsistencyScan.cpp)
- [fdbserver/core/FDBSimulationPolicy.cpp](fdbserver/core/FDBSimulationPolicy.cpp)
- [fdbserver/core/QuietDatabase.cpp](fdbserver/core/QuietDatabase.cpp)
- [fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h](fdbserver/core/include/fdbserver/core/FDBSimulationPolicy.h)
- [fdbserver/logrouter/CMakeLists.txt](fdbserver/logrouter/CMakeLists.txt)
- [fdbserver/tester/CMakeLists.txt](fdbserver/tester/CMakeLists.txt)
- [fdbserver/workloads/SaveAndKill.cpp](fdbserver/workloads/SaveAndKill.cpp)
- [flow/CMakeLists.txt](flow/CMakeLists.txt)
- [flow/CompressionUtils.cpp](flow/CompressionUtils.cpp)
- [flow/config.h.cmake](flow/config.h.cmake)
- [flow/include/flow/WatchFile.h](flow/include/flow/WatchFile.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



FoundationDB's testing and simulation infrastructure plays a critical role in verifying the correctness of this distributed database system. The simulation framework allows deterministic testing of complex distributed scenarios by controlling time, network conditions, and injecting various types of failures.

The testing infrastructure consists of several key components:
- The simulation framework (`ISimulator` and its implementation)
- The test workload system
- The test runner and configuration system
- Fault injection mechanisms
- Unit testing framework

For detailed information about the underlying simulation engine, see [Simulation Framework](#10.1). For details on the execution environment, see [Test System](#10.2). For information about specific test workloads, see [Test Workloads](#10.3).

## Overview of the Simulation Framework

FoundationDB's testing approach is centered around simulation. Rather than testing with real machines and networks, FoundationDB's simulation framework creates a virtual environment where entire distributed systems run within a single process. This enables complete control over the environment, including the ability to manipulate time, inject failures, and create deterministic test scenarios.

The simulator creates a virtual network that differs from a real network in several key ways:
- All communication and disk operations can be controlled.
- Network delays can be adjusted and failures can be injected via `g_clogging` [fdbrpc/simulator.h:47]().
- Time is simulated and can be accelerated or slowed as needed.
- Random behavior is deterministic with controlled seeds via `SEED` [tests/AddFdbTest.cmake:142]().

This approach allows FoundationDB to test complex distributed system behaviors that would be nearly impossible to test reliably in a real network, such as precise timing of failures and race conditions.

### Simulation Architecture

```mermaid
flowchart TD
    classDef primary stroke-width:2
    classDef secondary stroke-width:1

    TestRunner["run_test_runner.py"] -->|"Launches"| fdbserver["fdbserver -r simulation"]
    fdbserver -->|"Creates"| SimulatedEnv["g_simulator (ISimulator)"]
    SimulatedEnv -->|"Creates"| SimCluster["SimulatedCluster"]
    SimCluster -->|"Contains"| SimMachines["SimulatedMachine"]
    SimMachines -->|"Run"| SimProcesses["ProcessInfo"]
    SimProcesses -->|"Execute"| WorkloadTests["TestWorkload"]
    
    SimCluster -->|"Controls"| VirtualNetworks["FlowTransport (simulated)"]
    SimCluster -->|"Controls"| VirtualDisks["Sim2FileSystem"]
    SimCluster -->|"Controls"| FaultInjector["simulator_should_inject_fault()"]
    SimCluster -->|"Controls"| TimeControl["now() (simulated time)"]
    
    FaultInjector -->|"Injects"| NetworkFaults["ClogMode"]
    FaultInjector -->|"Injects"| MachineCrashes["killProcess()"]
    
    class SimCluster,WorkloadTests primary
    class SimMachines,SimProcesses,FaultInjector,TimeControl secondary
```

Sources: [fdbrpc/simulator.h:98-155](), [fdbserver/SimulatedCluster.cpp:1-50](), [tests/CMakeLists.txt:40-42]()

## Components of the Simulation System

The simulation system consists of several key components that work together to create a controlled testing environment.

### ISimulator and Process Management

`ISimulator` is the interface that defines the simulation capabilities, inheriting from `INetwork` [fdbrpc/simulator.h:98-99](). The main implementation is responsible for managing `ProcessInfo` [fdbrpc/simulator.h:102]() and `MachineInfo` [fdbrpc/simulator.h:103](). The global variable `g_simulator` points to the active simulator instance.

```mermaid
classDiagram
    class ISimulator {
        +ProcessInfo* getCurrentProcess()
        +Future~Void~ onProcess(ProcessInfo*, TaskPriority)
        +ProcessInfo* newProcess(char* name, IPAddress, uint16_t port...)
        +void killProcess(ProcessInfo*, KillType)
        +void rebootProcess(ProcessInfo*, KillType)
        +void killInterface(NetworkAddress, KillType)
        +bool killMachine(Optional~Standalone~StringRef~~, KillType...)
        +bool killZone(Optional~Standalone~StringRef~~, KillType...)
        +bool killDataCenter(Optional~Standalone~StringRef~~, KillType...)
    }
    
    class ISimulationPolicy {
        +bool shouldProtectNewProcess(ProcessInfo)
        +bool isAvailable(vector~ProcessInfo*~, vector~ProcessInfo*~, vector~ProcessInfo*~)
        +bool datacenterDead(Optional~Standalone~StringRef~~, vector~ProcessInfo*~)
        +bool shouldRunVersionValidation()
        +bool hasCapability(Capability)
    }

    ISimulator <|-- sim2
    ISimulationPolicy <|-- FDBSimulationPolicy
```

Sources: [fdbrpc/simulator.h:59-96](), [fdbrpc/simulator.h:98-155]()

## The Test Framework

FoundationDB's test framework is built on top of the simulation infrastructure and provides a structured way to define and run tests.

### TestWorkload

The `TestWorkload` class is the base for all test workloads. A workload is a set of operations that simulate a specific usage pattern or test case. Workloads are executed by the `tester` role in the FoundationDB server.

| Method | Purpose |
| :--- | :--- |
| `setup` | Initialize the workload (establish database connections, create initial data). |
| `start` | Run the workload (perform operations against the database). |
| `check` | Verify the results (ensure the database is in the expected state). |
| `getMetrics` | Return performance metrics collected during the test. |

Sources: [fdbserver/tester/CMakeLists.txt:1-10](), [fdbserver/CMakeLists.txt:44-47]()

## Running Tests

Tests in FoundationDB are defined in TOML or txt configuration files. The test framework reads these files and executes the specified workloads. The build system uses `add_fdb_test` to register these with CTest [cmake/AddFdbTest.cmake:58-62]().

### Test Configuration and Execution

Test configurations specify the workloads to run, their parameters, and the simulation environment settings. The `TestRunner` script [tests/CMakeLists.txt:40]() is used to execute these tests.

```mermaid
flowchart TD
    classDef primary stroke-width:2
    classDef secondary stroke-width:1

    CTest["ctest"] -->|"Invokes"| TestRunnerPy["run_test_runner.py"]
    TestRunnerPy -->|"Launches"| fdbserver["fdbserver -r simulation"]
    
    fdbserver -->|"Initializes"| SimCluster["SimulatedCluster"]
    SimCluster -->|"Loads"| Workloads["Workload Factories"]
    
    subgraph "Failure Injection"
        Buggify["ENABLE_BUGGIFY"] -->|"Option -B"| fdbserver
        Valgrind["USE_VALGRIND_FOR_CTEST"] -->|"Option --use-valgrind"| fdbserver
    end
    
    fdbserver -->|"Runs"| WorkloadLifeCycle["setup -> start -> check"]
    
    class CTest,TestRunnerPy,fdbserver primary
    class SimCluster,Workloads,Buggify,Valgrind secondary
```

Sources: [cmake/AddFdbTest.cmake:121-147](), [tests/CMakeLists.txt:1-13]()

## Buggify (Randomized Testing)

FoundationDB uses a mechanism called "buggify" to introduce controlled randomness into the testing process. Buggify allows certain code paths to be randomly enabled or disabled during testing. This is controlled via the `ENABLE_BUGGIFY` CMake option [tests/CMakeLists.txt:4]().

When enabled, the `-B` flag is passed to the test runner [cmake/AddFdbTest.cmake:121-123](). This system helps discover edge cases by:
- Introducing random delays.
- Changing timing of operations.
- Choosing alternative code paths.

Sources: [tests/CMakeLists.txt:4](), [cmake/AddFdbTest.cmake:121-123]()

## Build System Integration

The testing infrastructure is tightly integrated with the CMake build system.

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `ENABLE_BUGGIFY` | `ON` | Enable randomized code path testing [tests/CMakeLists.txt:4](). |
| `ENABLE_SIMULATION_TESTS` | `OFF` | Enable local simulation tests [tests/CMakeLists.txt:5](). |
| `TEST_LOG_FORMAT` | `xml` | Format for trace files (xml, json) [tests/CMakeLists.txt:10](). |
| `USE_VALGRIND_FOR_CTEST` | `OFF` | Run tests under Valgrind [cmake/ConfigureCompiler.cmake:6](). |
| `USE_ASAN` | `OFF` | Enable Address Sanitizer [cmake/ConfigureCompiler.cmake:8](). |

Sources: [tests/CMakeLists.txt:1-12](), [cmake/ConfigureCompiler.cmake:1-12]()

---

