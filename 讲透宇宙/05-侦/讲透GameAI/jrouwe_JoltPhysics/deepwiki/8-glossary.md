<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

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
- Jolt/Core/ARMNeon.h
- Jolt/Core/Core.h
- Jolt/Core/RISCVVector.h
- Jolt/Jolt.cmake
- Jolt/Jolt.h
- Jolt/Math/DMat44.inl
- Jolt/Math/DVec3.inl
- Jolt/Math/Mat44.inl
- Jolt/Math/UVec4.inl
- Jolt/Math/Vec3.inl
- Jolt/Math/Vec4.inl
- Jolt/Physics/Constraints/ContactConstraintManager.cpp
- Jolt/Physics/Constraints/ContactConstraintManager.h
- Jolt/Physics/PhysicsSystem.cpp
- Jolt/Physics/PhysicsSystem.h
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.h
- Jolt/Physics/SoftBody/SoftBodySharedSettings.cpp
- Jolt/Physics/SoftBody/SoftBodySharedSettings.h
- README.md
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.h
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.h
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.h
- Samples/Utils/SoftBodyCreator.cpp
- Samples/Utils/SoftBodyCreator.h
- UnitTests/Math/DVec3Tests.cpp
- UnitTests/Math/UVec4Tests.cpp
- UnitTests/Math/Vec3Tests.cpp
- UnitTests/Math/Vec4Tests.cpp
- UnitTests/Physics/ActiveEdgesTests.cpp
- UnitTests/Physics/PhysicsTests.cpp
- UnitTests/UnitTests.cmake
- doxygen-awesome.css
- run_doxygen.bat

</details>



This glossary defines codebase-specific terminology, architectural jargon, and mathematical abbreviations used throughout the **Jolt Physics** library. It is intended to orient onboarding engineers with the specific implementation details and naming conventions found in the source.

## Core Physics Concepts

### Simulation Island
A group of bodies and constraints that are in contact or connected, which can be simulated independently from other groups. Jolt uses an `IslandBuilder` to identify these groups to allow for parallel constraint solving.
*   **Implementation**: `IslandBuilder` uses a union-find algorithm to group `BodyID`s and `Constraint`s.
*   **Code Pointers**: [Jolt/Physics/IslandBuilder.h](), [Jolt/Physics/PhysicsSystem.cpp:98-99](), [Jolt/Physics/PhysicsSystem.cpp:53-55]().

### Broad Phase
The first stage of collision detection that uses bounding volumes to quickly rule out pairs of objects that cannot possibly collide. Jolt defaults to a QuadTree implementation.
*   **Implementation**: `BroadPhaseQuadTree` manages bodies across `BroadPhaseLayer`s.
*   **Code Pointers**: [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h](), [Jolt/Physics/PhysicsSystem.cpp:91-93]().

### Narrow Phase
The second stage of collision detection where the exact geometry of two shapes is tested for intersection. This produces `ContactManifold`s.
*   **Implementation**: Dispatched via `CollisionDispatch` using algorithms like GJK and EPA.
*   **Code Pointers**: [Jolt/Physics/Collision/CollisionDispatch.h](), [Jolt/Physics/Collision/NarrowPhaseQuery.h]().

### SubShapeID
A bit-packed identifier used to refer to a specific part of a complex shape (e.g., a specific triangle in a `MeshShape` or a child in a `CompoundShape`).
*   **Code Pointers**: [Jolt/Physics/Collision/Shape/SubShapeID.h](), [Jolt/Physics/Collision/Shape/Shape.h]().

### Friction Model (v5.6.0+)
As of version 5.6.0, Jolt uses a simplified friction model that applies friction at the average contact point of a manifold rather than every point. It uses 2 linear and 1 angular constraint.
*   **Implementation**: `ContactConstraintManager` calculates linear and angular friction impulses based on the sum of contact impulses.
*   **Code Pointers**: [Docs/ReleaseNotes.md:18-18](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:140-141]().

---

## Jolt Architecture Terms

### BodyID
A 32-bit handle used to refer to a `Body`. It contains an index into the body array and a sequence number to detect use-after-free scenarios.
*   **Code Pointers**: [Jolt/Physics/Body/BodyID.h](), [Jolt/Physics/Body/BodyManager.cpp:89-89]().

### MotionProperties
A structure containing the dynamic state of a body (velocity, mass, damping, etc.). Static bodies do not have this structure to save memory.
*   **Implementation**: `BodyWithMotionProperties` inherits from `Body` and embeds `MotionProperties`.
*   **Code Pointers**: [Jolt/Physics/Body/MotionProperties.h](), [Docs/Architecture.md:22-22]().

### ObjectLayer & BroadPhaseLayer
*   **ObjectLayer**: A user-defined 16-bit or 32-bit integer used for collision filtering.
*   **BroadPhaseLayer**: A mapping of `ObjectLayer`s into a smaller set of layers used by the broad phase (e.g., "Static", "Moving").
*   **Code Pointers**: [Jolt/Physics/Collision/ObjectLayer.h](), [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h]().

### Activation
The process of putting a body into the "Active" state where it participates in the simulation. Bodies that haven't moved for a while "go to sleep" (Deactivation) to save CPU.
*   **Code Pointers**: [Jolt/Physics/Body/Body.h](), [Jolt/Physics/Body/BodyActivationListener.h]().

### CharacterVirtual
A character controller that does not use a rigid body but instead moves by performing collision queries against the world.
*   **Code Pointers**: [Jolt/Physics/Character/CharacterVirtual.h](), [Docs/APIChanges.md:10-10]().

---

## Code Entity Mapping

The following diagram maps high-level simulation concepts to their specific C++ class implementations and file locations.

**Simulation to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physics World"]
        B["Rigid Object"]
        C["Geometry"]
        D["Joint/Link"]
        E["Worker Threads"]
        F["GPU Compute"]
    end

    subgraph "Code Entity Space"
        A1["PhysicsSystem"]
        B1["Body"]
        B2["MotionProperties"]
        C1["Shape"]
        D1["Constraint"]
        E1["JobSystem"]
        F1["ComputeSystem"]
    end

    A --> A1
    B --> B1
    B --> B2
    C --> C1
    D --> D1
    E --> E1
    F --> F1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style F1 stroke-dasharray: 5 5
```
**Sources**: [Jolt/Physics/PhysicsSystem.h](), [Jolt/Physics/Body/Body.h](), [Jolt/Physics/Collision/Shape/Shape.h](), [Jolt/Core/JobSystem.h](), [Jolt/Compute/ComputeSystem.h]().

---

## Math & SIMD Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Vec3 / Vec4** | SIMD accelerated 3D/4D vectors. 4th component of Vec3 is usually undefined or matches 3rd. | [Jolt/Math/Vec3.h](), [Jolt/Math/Vec4.h]() |
| **RVec3** | "Real" Vector. Uses `double` for positions if `JPH_DOUBLE_PRECISION` is defined, otherwise `float`. | [Jolt/Math/Real.h](), [Jolt/Math/DVec3.inl]() |
| **Mat44** | 4x4 Matrix, used for transforms. | [Jolt/Math/Mat44.h]() |
| **Quat** | Quaternion used for rotations. | [Jolt/Math/Quat.h]() |
| **UVec4** | 4-component unsigned integer vector, often used for SIMD comparison masks. | [Jolt/Math/UVec4.h]() |

**Math Data Flow**
```mermaid
graph LR
    subgraph "Input Space"
        InputPos["RVec3 (World Position)"]
        InputRot["Quat (Rotation)"]
    end

    subgraph "Internal Simulation"
        COM["GetCenterOfMassPosition()"]
        LocalTransform["GetCenterOfMassTransform()"]
    end

    subgraph "SIMD Math Ops"
        SIMD_FixW["Vec3::sFixW"]
        SIMD_Mul["Mat44::Multiply3x3"]
    end

    InputPos --> COM
    InputRot --> LocalTransform
    COM --> SIMD_FixW
    LocalTransform --> SIMD_Mul
```
**Sources**: [Jolt/Physics/Body/Body.h](), [Jolt/Math/Vec3.inl:26-50](), [Jolt/Math/Mat44.inl]().

---

## Build System & Feature Flags

Definitions for the primary CMake and Preprocessor macros:

*   **JPH_DOUBLE_PRECISION**: Enables 64-bit floating point for world positions to support large-scale environments.
    *   **Source**: [Build/CMakeLists.txt:9](), [Jolt/Core/Core.h:13-17]().
*   **JPH_CROSS_PLATFORM_DETERMINISTIC**: Disables optimizations (like FMA) that cause divergence between different CPU architectures.
    *   **Source**: [Build/CMakeLists.txt:20-21](), [Jolt/Core/Core.h:18-22]().
*   **JPH_DEBUG_RENDERER**: Compiles in the `DebugRenderer` class for visual debugging of shapes and constraints.
    *   **Source**: [Build/CMakeLists.txt:84-90](), [Jolt/Core/Core.h:38-42]().
*   **JPH_PROFILE_ENABLED**: Enables the internal instrumentation profiler.
    *   **Source**: [Jolt/Core/Core.h:28-32]().
*   **JPH_OBJECT_LAYER_BITS**: Defines if `ObjectLayer` is 16 or 32 bits.
    *   **Source**: [Build/CMakeLists.txt:50-51]().
*   **JPH_USE_DX12 / VK / MTL**: Enables specific GPU compute backends.
    *   **Source**: [Build/CMakeLists.txt:121-125](), [Docs/ReleaseNotes.md:9-9]().

---

## API Naming Conventions

*   **`s` Prefix**: Static member functions (e.g., `Vec3::sZero()`).
*   **`m` Prefix**: Member variables (e.g., `Body::mID`).
*   **`in` / `out` / `io` Prefix**: Function parameters indicating "input", "output", or "input/output" (e.g., `inDeltaTime`).
*   **`Arg` Suffix**: Used for passing math types by value or const reference depending on the platform's SIMD calling convention (e.g., `Vec3Arg`).
    *   **Source**: [Jolt/Math/MathTypes.h]().
*   **`Ref` / `RefConst`**: Smart pointers for reference-counted objects.
    *   **Source**: [Jolt/Core/Reference.h]().

**Sources**: [Docs/ReleaseNotes.md](), [Build/CMakeLists.txt](), [Docs/Architecture.md](), [Docs/APIChanges.md](), [Jolt/Core/Core.h](), [Jolt/Physics/PhysicsSystem.cpp](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp](), [Jolt/Math/Vec3.inl](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp]().