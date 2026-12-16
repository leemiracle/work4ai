<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 5 Tools and Testing · fetched 2026-11-12 -->

# Tools and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Samples/Samples.cmake
- Samples/SamplesApp.cpp
- TestFramework/TestFramework.h
- UnitTests/UnitTestFramework.cpp
- UnitTests/UnitTestFramework.h
- UnitTests/doctest.h

</details>



This section covers the testing infrastructure and validation tools included with Jolt Physics. The library includes interactive testing through the `SamplesApp`, automated unit testing via `doctest`, and cross-platform determinism validation through hash comparison. Detailed coverage of each component is in the sub-pages: see page 5.1 for the sample application framework and page 5.2 for testing and determinism validation.

## Purpose and Scope

The testing infrastructure serves three primary purposes:

1.  **Interactive Testing** - Visual verification of physics behavior through the SamplesApp with 130+ physics scenarios.
2.  **Automated Validation** - Unit tests and performance benchmarks that run in CI/CD pipelines.
3.  **Cross-Platform Determinism** - Hash-based verification that identical inputs produce identical outputs across 13+ platform/compiler combinations.

## Testing Infrastructure Overview

```mermaid
graph TB
    subgraph "Interactive Tools"
        SamplesApp["SamplesApp<br/>130+ Interactive Tests"]
        JoltViewer["JoltViewer<br/>Debug Recorder Playback"]
    end
    
    subgraph "Automated Testing"
        UnitTests["UnitTests<br/>ctest Framework"]
        PerfTest["PerformanceTest<br/>Benchmarking + Determinism"]
    end
    
    subgraph "CI/CD Pipeline"
        BuildWorkflow["build.yml<br/>25+ Build Configurations"]
        DetWorkflow["determinism_check.yml<br/>13 Platform Tests"]
        SonarWorkflow["sonar-cloud.yml<br/>Code Quality + Coverage"]
    end
    
    subgraph "Validation Data"
        Snapshots["Snapshot Files<br/>snapshot.bin, *.jor"]
        Hashes["Reference Hashes<br/>0xa7348cad585544bf, etc"]
        DebugRecordings["Debug Recordings<br/>DebugRendererRecorder"]
    end
    
    SamplesApp --> Snapshots
    SamplesApp --> DebugRecordings
    JoltViewer --> DebugRecordings
    
    UnitTests --> BuildWorkflow
    PerfTest --> DetWorkflow
    
    PerfTest --> Hashes
    SamplesApp --> Snapshots
    
    BuildWorkflow --> UnitTests
    DetWorkflow --> PerfTest
    SonarWorkflow --> UnitTests
```

Sources: [Samples/SamplesApp.cpp:1-100](), [UnitTests/UnitTestFramework.cpp:1-50](), [Samples/Samples.cmake:1-100]()

## Testing Components

### Sample Application (SamplesApp)

The `SamplesApp` class provides an interactive testing environment with visual feedback. Located in [Samples/SamplesApp.cpp]() and [Samples/SamplesApp.h](), it serves as the primary tool for manually verifying physics behavior and developing new features. It inherits from the `Application` base class which handles the main loop and windowing.

| Component | Description | Code Reference |
| :--- | :--- | :--- |
| **Test Registration** | Uses RTTI to register and categorize tests | [Samples/SamplesApp.cpp:67-78]() |
| **Interactive UI** | UIManager for test selection and physics settings | [Samples/SamplesApp.h:35-36]() |
| **Debug Rendering** | Uses `DebugRendererImp` for physics primitives | [Samples/SamplesApp.cpp:55-55]() |
| **Determinism Check** | Logic to verify bit-exact simulation results | [Samples/SamplesApp.h:176-178]() |

The application manages the `PhysicsSystem` [Samples/SamplesApp.h:131-131](), a `JobSystem` for multi-threading [Samples/SamplesApp.h:118-119](), and a `TempAllocator` for transient memory [Samples/SamplesApp.h:117-117]().

For details, see [Sample Application Framework](#5.1).

**Test category registration in `sAllCategories`:**

```mermaid
graph TD
    sAllCategories["sAllCategories[]"] --> General["General (sGeneralTests)"]
    sAllCategories --> Shapes["Shapes (sShapeTests)"]
    sAllCategories --> Constraints["Constraints (sConstraintTests)"]
    sAllCategories --> Character["Character (sCharacterTests)"]
    sAllCategories --> Vehicle["Vehicle (sVehicleTests)"]
    sAllCategories --> SoftBody["Soft Body (sSoftBodyTests)"]

    General --> TestNameAndRTTI["TestNameAndRTTI<br/>{mName, mRTTI}"]
    TestNameAndRTTI --> JPH_DECLARE_RTTI_FOR_FACTORY["JPH_DECLARE_RTTI_FOR_FACTORY<br/>per test class"]
```

Sources: [Samples/SamplesApp.cpp:67-121](), [Samples/SamplesApp.h:115-135]()

### Unit Tests

Unit tests are implemented using the `doctest` library [UnitTests/doctest.h:5-14](), integrated in `UnitTestFramework.cpp`. Tests are compiled into a `UnitTests` executable and run via `ctest`. The framework handles global setup like calling `RegisterDefaultAllocator` [UnitTests/UnitTestFramework.cpp:189-189]() and initializing the `Factory` [UnitTests/UnitTestFramework.cpp:205-205]().

**Cross-platform entry points in `UnitTestFramework.cpp`:**

| Platform | Entry Point | File |
| :--- | :--- | :--- |
| **Windows UWP** | `WinMain` + `App::Run` | [UnitTests/UnitTestFramework.cpp:98-178]() |
| **Linux / macOS / Desktop** | `main(int argc, char** argv)` | [UnitTests/UnitTestFramework.cpp:183-219]() |
| **Android** | `android_main` (via native_app_glue) | [UnitTests/UnitTestFramework.cpp:221-359]() |

The Android implementation uses a custom `LogReporter` to pipe `doctest` results to `__android_log_write` [UnitTests/UnitTestFramework.cpp:224-245]().

For details, see [Testing and Determinism Validation](#5.2).

### Performance Test and Determinism

The `PerformanceTest` tool is used to measure engine performance and validate cross-platform determinism. It relies on `CROSS_PLATFORM_DETERMINISTIC` compile-time flags to ensure consistent floating-point behavior across different instruction sets.

**Determinism Validation Pipeline:**

```mermaid
graph LR
    Build["Build PerformanceTest<br/>(CROSS_PLATFORM_DETERMINISTIC=ON)"] --> Run["Run Physics Scenes<br/>(ConvexVsMesh, Ragdoll, etc)"]
    Run --> Hash["Generate State Hash"]
    Hash --> Compare["Compare with Reference Hashes"]
    Compare --> Result{"Match?"}
    Result -- Yes --> Pass["Pass CI"]
    Result -- No --> Fail["Fail CI"]
```

The CI workflow validates these hashes across a wide range of architectures including x86, ARM, RISC-V, and WASM using QEMU for non-native execution.

Sources: [UnitTests/UnitTestFramework.cpp:186-186](), [UnitTests/UnitTestFramework.h:73-74]()

### JoltViewer

`JoltViewer` is a standalone tool for viewing recorded physics simulations. It uses the `DebugRendererPlayback` class to read binary files containing recorded `DebugRenderer` commands. This allows developers to inspect physics bugs frame-by-frame without running the full simulation.

Sources: [Samples/SamplesApp.h:203-204](), [Samples/SamplesApp.cpp:55-55]()

## Build System Integration

The testing tools are integrated into the CMake build system. The `Samples.cmake` file defines the source structure for all interactive tests [Samples/Samples.cmake:5-137]().

Sources: [Samples/Samples.cmake:1-137]()

---

