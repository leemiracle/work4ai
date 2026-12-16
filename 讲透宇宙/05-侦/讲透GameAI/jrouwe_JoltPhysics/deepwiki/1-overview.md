<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build/CMakeLists.txt
- Build/README.md
- Docs/APIChanges.md
- Docs/Architecture.md
- Docs/PerformanceTest.md
- Docs/ProjectsUsingJolt.md
- Docs/ReleaseNotes.md
- Docs/Samples.md
- Doxyfile
- HelloWorld/HelloWorld.cmake
- HelloWorld/HelloWorld.cpp
- Jolt/Core/Core.h
- Jolt/Core/Factory.cpp
- Jolt/Core/Factory.h
- Jolt/Jolt.cmake
- Jolt/Physics/Hair/RegisterHair.cpp
- Jolt/Physics/Hair/RegisterHair.h
- Jolt/RegisterTypes.cpp
- Jolt/RegisterTypes.h
- Jolt/Skeleton/SkeletalAnimation.cpp
- Jolt/Skeleton/SkeletalAnimation.h
- README.md
- Samples/Tests/Hair/HairTest.cpp
- UnitTests/UnitTests.cmake
- doxygen-awesome.css
- run_doxygen.bat

</details>



This page introduces the Jolt Physics library, its design philosophy, core capabilities, and high-level architecture. For detailed information about specific subsystems, see [Core Architecture](#2), [Specialized Physics Systems](#3), [Integration and Usage](#4), [Tools and Testing](#5), [Building and Configuration](#6), and [Advanced Topics](#7).

## What is Jolt Physics?

Jolt Physics is a multi-core friendly rigid body physics and collision detection library designed for games and VR applications. It emphasizes concurrent access to physics data, deterministic simulation, and high performance through SIMD optimization and parallel constraint solving. It is notably used in high-profile titles such as *Horizon Forbidden West* and *Death Stranding 2: On the Beach* [README.md:10-13]().

The library is written in C++17 [Jolt/Jolt.cmake:2]() without RTTI or exceptions by default [Build/CMakeLists.txt:44-49](), and supports numerous platforms including Windows, Linux, macOS, iOS, Android, and WebAssembly [README.md:101-109]().

**Sources:** [README.md:8-13](), [README.md:120-125](), [Docs/Architecture.md:1-11](), [Jolt/Jolt.cmake:1-5]()

## Design Philosophy

Jolt was created to address specific issues with existing physics engines:

### Concurrent Access Outside Simulation

The library emphasizes accessing physics data from multiple threads outside the main simulation update:

- **Batch operations** can prepare bodies on background threads using `BodyInterface::AddBodiesPrepare` without locking or affecting the simulation [Docs/Architecture.md:37-44]().
- **Collision queries** can run parallel to adding/removing/updating bodies with consistent before-or-after state visibility [README.md:27]().
- **Long-running processes** like navigation mesh generation can be spread across multiple frames through coarse broad phase checks followed by background narrow phase queries [README.md:28]().

### Intentional Wake-Up Control

Bodies do not automatically wake up when created, and neighboring bodies are not automatically woken when bodies are removed. This prevents accidental performance problems during content streaming [README.md:29]().

### Deterministic Simulation

The simulation runs deterministically when configured with `CROSS_PLATFORM_DETERMINISTIC` [Build/CMakeLists.txt:21](). Inputs to the simulation can be replicated to remote clients to reproduce the same results [README.md:30]().

**Sources:** [README.md:23-31](), [Docs/Architecture.md:23-29](), [Build/CMakeLists.txt:20-22]()

## Key Capabilities

```mermaid
graph TB
    subgraph "Core Simulation"
        RigidBodies["Rigid Body Simulation<br/>Body, MotionProperties"]
        Shapes["12+ Shape Types<br/>Sphere, Box, Convex, Mesh, etc."]
        Collision["Collision Detection<br/>BroadPhase, NarrowPhase"]
        Constraints["Constraint System<br/>ContactConstraint, User Constraints"]
    end
    
    subgraph "Advanced Features"
        Characters["Character Controllers<br/>Character, CharacterVirtual"]
        Vehicles["Vehicle Physics<br/>WheeledVehicle, TrackedVehicle"]
        SoftBodies["Soft Bodies<br/>SoftBodyMotionProperties"]
        Ragdolls["Ragdolls<br/>Skeleton mapping, Motors"]
        Hair["GPU Hair Simulation<br/>Cosserat Rods"]
    end
    
    subgraph "Performance"
        MultiCore["Multi-Core Scaling<br/>JobSystem, IslandBuilder"]
        SIMD["SIMD Optimizations<br/>SSE/AVX/NEON/RVV"]
        Determinism["Cross-Platform Determinism<br/>JPH_CROSS_PLATFORM_DETERMINISTIC"]
    end
    
    RigidBodies --> Collision
    Shapes --> Collision
    Collision --> Constraints
    Constraints --> MultiCore
    
    RigidBodies --> Characters
    RigidBodies --> Vehicles
    RigidBodies --> SoftBodies
    RigidBodies --> Ragdolls
    
    MultiCore --> SIMD
    SIMD --> Determinism
```

**Diagram: Jolt Physics Capability Map**

### Rigid Body Simulation

The library simulates rigid bodies with various motion types defined in `EMotionType` [Docs/Architecture.md:20-22]():
- **Static**: Not moving or simulating [Docs/Architecture.md:20]().
- **Dynamic**: Moved by forces [Docs/Architecture.md:21]().
- **Kinematic**: Moved by velocities only [Docs/Architecture.md:22]().

Dynamic bodies use `MotionProperties` to store mass, inertia, and velocity [Docs/Architecture.md:24]().

### Shape System

Jolt provides 12+ collision shape types [Docs/Architecture.md:92-119]():

| Shape Type | Class | Use Case |
|------------|-------|----------|
| Sphere | `SphereShape` | Simplest, fastest [Docs/Architecture.md:92]() |
| Box | `BoxShape` | Common primitive [Docs/Architecture.md:93]() |
| Capsule | `CapsuleShape` | Character collision [Docs/Architecture.md:94]() |
| Convex Hull | `ConvexHullShape` | Arbitrary convex objects [Docs/Architecture.md:104]() |
| Mesh | `MeshShape` | Static geometry up to 110M triangles [Docs/APIChanges.md:34]() |
| Height Field | `HeightFieldShape` | Terrain [Docs/Architecture.md:106]() |
| Compound | `StaticCompoundShape`, `MutableCompoundShape` | Complex objects [Docs/Architecture.md:107-108]() |

### Specialized Systems

- **Character Controllers**: Supports `Character` (rigid body-backed) and `CharacterVirtual` (collision-query-backed) [README.md:72-74]().
- **Soft Bodies**: Simulates cloth and soft objects using edge, bend, and volume constraints [README.md:79-88]().
- **Vehicles**: Includes `WheeledVehicleController`, `TrackedVehicleController`, and `MotorcycleController` [README.md:75-78]().
- **GPU Hair**: Strand-based simulation using Cosserat rods running on DX12, Vulkan, or Metal via the `ComputeSystem` interface [Docs/ReleaseNotes.md:9-17]().

**Sources:** [README.md:35-98](), [Docs/Architecture.md:17-119](), [Docs/ReleaseNotes.md:9-20]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        BI["BodyInterface<br/>Thread-Safe Body Access"]
    end
    
    subgraph "Physics System Core"
        PS["PhysicsSystem<br/>Main Orchestrator"]
        BM["BodyManager<br/>Body Storage & Lifecycle"]
        BP["BroadPhaseQuadTree<br/>Spatial Indexing"]
        NP["NarrowPhaseQuery<br/>Precise Collision"]
        CCM["ContactConstraintManager<br/>Contact Response"]
        CM["ConstraintManager<br/>User Constraints"]
        IB["IslandBuilder<br/>Parallel Solving"]
    end
    
    subgraph "Foundation"
        Jobs["JobSystemThreadPool<br/>Multi-Threading"]
        Memory["TempAllocatorImpl<br/>Memory Management"]
        Math["Vec3, Quat, Mat44<br/>SIMD Math"]
    end
    
    App --> BI
    BI --> PS
    PS --> BM
    PS --> BP
    PS --> NP
    PS --> CCM
    PS --> CM
    PS --> IB
    
    PS --> Jobs
    PS --> Memory
    PS --> Math
    
    BM --> Memory
    BP --> Memory
```

**Diagram: High-Level System Architecture with Code Entities**

### PhysicsSystem

`PhysicsSystem` is the main entry point [Jolt/Physics/PhysicsSystem.h]():
- Coordinates the simulation via `PhysicsSystem::Update()` [Docs/Architecture.md:81]().
- Manages the transition between broad phase and narrow phase collision detection.
- Provides access to the `BodyInterface` for body manipulation [Docs/Architecture.md:28]().

### Body Management

Bodies are accessed via `BodyID` handles [Docs/Architecture.md:52](). The `BodyInterface` provides two variants:
- **Locking Interface**: Uses a `MutexArray` to allow safe concurrent access [Docs/Architecture.md:50]().
- **Non-locking Interface**: For single-threaded access or when the user manages synchronization [Docs/Architecture.md:50]().

### Collision Pipeline

1. **Broad Phase**: Uses `BroadPhaseQuadTree` to quickly find potentially colliding pairs [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h]().
2. **Narrow Phase**: Uses `NarrowPhaseQuery` to perform precise shape-vs-shape tests [Jolt/Physics/Collision/NarrowPhaseQuery.h]().

**Sources:** [Docs/Architecture.md:13-87](), [Jolt/Physics/PhysicsSystem.h](), [README.md:25-28]()

## Version and Feature Encoding

```mermaid
graph LR
    Version["JPH_VERSION_ID<br/>64-bit identifier"]
    
    subgraph "Bits 0-23: Version"
        Major["Bits 16-23:<br/>Major (5)"]
        Minor["Bits 8-15:<br/>Minor (6)"]
        Patch["Bits 0-7:<br/>Patch (1)"]
    end
    
    subgraph "Bits 24-63: Features"
        F1["Bit 24: JPH_DOUBLE_PRECISION"]
        F2["Bit 25: JPH_CROSS_PLATFORM_DETERMINISTIC"]
        F3["Bit 26: JPH_FLOATING_POINT_EXCEPTIONS_ENABLED"]
        F4["Bit 27: JPH_PROFILE_ENABLED"]
        F5["Bit 28: JPH_EXTERNAL_PROFILE"]
        F6["Bit 29: JPH_DEBUG_RENDERER"]
        F7["Bit 30: JPH_DISABLE_TEMP_ALLOCATOR"]
        F8["Bit 31: JPH_DISABLE_CUSTOM_ALLOCATOR"]
        F9["Bit 32: JPH_OBJECT_LAYER_BITS==32"]
        F10["Bit 33: JPH_ENABLE_ASSERTS"]
        F11["Bit 34: JPH_OBJECT_STREAM"]
    end
    
    Version --> Major
    Version --> Minor
    Version --> Patch
    Version --> F1
    Version --> F2
    Version --> F3
    Version --> F4
    Version --> F5
    Version --> F6
    Version --> F7
    Version --> F8
    Version --> F9
    Version --> F10
    Version --> F11
```

**Diagram: Version ID Encoding (JPH_VERSION_ID)**

Jolt encodes its version and 11 feature flags into a single 64-bit `JPH_VERSION_ID` [Jolt/Core/Core.h:71](). This ensures that the application is linked against a library with compatible compile-time settings.

| CMake Option | Preprocessor Macro | Description |
|--------------|--------------------|-------------|
| `DOUBLE_PRECISION` | `JPH_DOUBLE_PRECISION` | Use double precision for positions [Build/CMakeLists.txt:9]() |
| `CROSS_PLATFORM_DETERMINISTIC` | `JPH_CROSS_PLATFORM_DETERMINISTIC` | Keep simulation deterministic across platforms [Build/CMakeLists.txt:21]() |
| `USE_ASSERTS` | `JPH_ENABLE_ASSERTS` | Enable runtime assertions [Build/CMakeLists.txt:6]() |
| `DEBUG_RENDERER_IN_DEBUG_AND_RELEASE` | `JPH_DEBUG_RENDERER` | Enable debug visualization [Build/CMakeLists.txt:85]() |

**Sources:** [Jolt/Core/Core.h:8-71](), [Build/CMakeLists.txt:6-110](), [Build/README.md:22-47]()

## Platform and CPU Support

Jolt supports a wide array of platforms and architectures:

- **Windows**: Desktop and UWP (x86, x64, ARM64) [README.md:101]().
- **Linux**: Various architectures including x64, ARM, RISC-V, LoongArch, and PowerPC [README.md:102]().
- **Mobile**: Android and iOS (ARM32, ARM64) [README.md:104, 107]().
- **Web**: WebAssembly (32-bit and 64-bit) [README.md:109]().

### CPU Instruction Sets
- **x86/x64**: Requires SSE2. Supports SSE4.1, SSE4.2, AVX, AVX2, AVX512 [README.md:113]().
- **ARM**: Uses NEON and FP16 [README.md:114]().
- **RISC-V**: Supports RVV (RISC-V Vector extension) [Docs/ReleaseNotes.md:21]().

**Sources:** [README.md:101-115](), [Build/CMakeLists.txt:53-70](), [Docs/ReleaseNotes.md:21]()

## Performance and Scaling

Jolt is designed for high-performance multi-core environments:
- **JobSystem**: Work is divided into jobs and executed by a `JobSystemThreadPool` [Jolt/Core/JobSystemThreadPool.h]().
- **Island Building**: `IslandBuilder` identifies independent groups of bodies that can be simulated in parallel [Jolt/Physics/IslandBuilder.h]().
- **SIMD**: Core math types like `Vec3`, `Vec4`, and `Mat44` are heavily optimized with SIMD (SSE, AVX, NEON, RVV) [Jolt/Math/MathTypes.h]().
- **Custom Allocators**: Uses a `TempAllocator` for fast per-frame allocations [Jolt/Core/TempAllocator.h]().
- **GPU Acceleration**: Version 5.6.0 introduced a `ComputeSystem` for GPU-accelerated hair simulation [Docs/ReleaseNotes.md:9-10]().

**Sources:** [README.md:25-28](), [Jolt/Core/Core.h:120-212](), [Docs/Architecture.md:48-51](), [Docs/ReleaseNotes.md:9-10]()

---

