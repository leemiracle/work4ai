<!-- source: DeepWiki mcp.deepwiki.com · repo bulletphysics/bullet3 · page 9 LinearMath Utilities · fetched 2026-11-13 -->

# LinearMath Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [setup.py](setup.py)
- [src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h](src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h)
- [src/BulletCollision/CollisionShapes/btCompoundShape.cpp](src/BulletCollision/CollisionShapes/btCompoundShape.cpp)
- [src/BulletCollision/CollisionShapes/btCompoundShape.h](src/BulletCollision/CollisionShapes/btCompoundShape.h)
- [src/LinearMath/btAlignedAllocator.cpp](src/LinearMath/btAlignedAllocator.cpp)
- [src/LinearMath/btAlignedAllocator.h](src/LinearMath/btAlignedAllocator.h)
- [src/LinearMath/btMatrix3x3.h](src/LinearMath/btMatrix3x3.h)
- [src/LinearMath/btQuadWord.h](src/LinearMath/btQuadWord.h)
- [src/LinearMath/btQuaternion.h](src/LinearMath/btQuaternion.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)
- [src/LinearMath/btTransform.h](src/LinearMath/btTransform.h)
- [src/LinearMath/btTransformUtil.h](src/LinearMath/btTransformUtil.h)
- [src/LinearMath/btVector3.h](src/LinearMath/btVector3.h)
- [src/btBulletDynamicsCommon.h](src/btBulletDynamicsCommon.h)

</details>



The `LinearMath` library serves as the foundational mathematical and utility layer for the entire Bullet Physics SDK. It provides SIMD-optimized data structures for linear algebra, custom memory allocators for alignment-sensitive hardware, and cross-platform profiling tools. Because it is used by `BulletCollision`, `BulletDynamics`, and `BulletSoftBody`, it is designed to be lightweight and have minimal external dependencies.

### Core Math Types and SIMD

At the heart of `LinearMath` are the geometric primitives used to represent 3D state. These types are designed to leverage SIMD intrinsics (SSE, NEON) to accelerate vector and matrix operations.

*   **`btScalar`**: A global type definition that can be toggled between `float` and `double` precision via the `USE_DOUBLE_PRECISION` CMake option [CMakeLists.txt:26-26]().
*   **`btVector3`**: A 3-component vector, though it is often padded to 4 components (`btScalar m_floats[4]`) to ensure 16-byte alignment for SIMD registers [src/LinearMath/btVector3.h:87-113]().
*   **`btMatrix3x3`**: Primarily used for rotations and inertia tensors, stored as an array of three `btVector3` rows [src/LinearMath/btMatrix3x3.h:52-52]().
*   **`btQuaternion`**: Inherits from `btQuadWord` to provide 4-element rotation representations [src/LinearMath/btQuaternion.h:49-50]().
*   **`btTransform`**: Combines a `btMatrix3x3` basis and a `btVector3` origin to represent a full rigid body pose.

For details on geometric types and SIMD implementation, see **[Math Primitives](#9.1)**.

### Utility and Infrastructure

`LinearMath` also contains the infrastructure required for the engine to run efficiently on diverse hardware.

*   **Memory Management**: The `btAlignedAllocator` ensures that data structures are allocated on boundaries required by SIMD instructions (e.g., 16 or 64 bytes) [src/LinearMath/btScalar.h:78-80]().
*   **Containers**: Optimized versions of standard containers, such as `btAlignedObjectArray` and `btHashMap`, are provided to maintain memory alignment and performance [src/LinearMath/btSerializer.h:20-20]().
*   **Profiling and Threading**: Includes `btQuickprof` for real-time hierarchical profiling and `btThreads` for managing task-based multithreading.

For details on memory alignment and performance utilities, see **[Memory Management and Profiling](#9.2)**.

### System Mapping: Data Structures

The following diagram maps the high-level mathematical concepts to their specific implementations within the `LinearMath` directory.

**LinearMath Entity Mapping**
```mermaid
graph TD
    subgraph "LinearMath Core"
        SC["btScalar (Precision Toggle)"]
        AL["btAlignedAllocator"]
        QW["btQuadWord (Base Type)"]
    end

    subgraph "Geometric Entities"
        V3["btVector3"]
        MTX["btMatrix3x3"]
        QT["btQuaternion"]
        TR["btTransform"]
    end

    subgraph "Hardware Acceleration"
        SSE["BT_USE_SSE"]
        NEON["BT_USE_NEON"]
    end

    SC --> V3
    QW --> V3
    QW --> QT
    V3 --> MTX
    MTX --> TR
    V3 --> TR
    
    SSE -.-> V3
    NEON -.-> V3
    AL -.-> V3
```
**Sources:** [src/LinearMath/btScalar.h:112-123](), [src/LinearMath/btVector3.h:76-82](), [src/LinearMath/btQuadWord.h:25-34](), [src/LinearMath/btMatrix3x3.h:48-53]()

### Serialization and DNA

`LinearMath` provides the core logic for Bullet's binary serialization system. This system uses a "DNA" approach (inspired by Blender) to maintain forward and backward compatibility by embedding structure definitions within the `.bullet` file.

*   **`btSerializer`**: Abstract interface for writing data chunks [src/LinearMath/btSerializer.h:65-66]().
*   **`btDefaultSerializer`**: Implementation that manages the buffer and the `sBulletDNAstr` which defines the structure offsets for different architectures (32-bit vs 64-bit) [src/LinearMath/btSerializer.h:156-157](), [src/LinearMath/btSerializer.h:27-30]().

**Serialization Workflow**
```mermaid
sequenceDiagram
    participant App as Application
    participant Ser as btDefaultSerializer
    participant DNA as sBulletDNAstr
    participant File as .bullet File

    App->>Ser: startSerialization()
    Ser->>DNA: Load structure definitions
    App->>Ser: allocate(size, numElements)
    Ser-->>App: btChunk*
    App->>Ser: finalizeChunk(chunk, structType, ...)
    Ser->>File: Write Header + Chunks
    Ser->>File: writeDNA()
    App->>Ser: finishSerialization()
```
**Sources:** [src/LinearMath/btSerializer.h:47-55](), [src/LinearMath/btSerializer.h:156-197]()

---

### Child Pages
*   **[Math Primitives](#9.1)** — Document the core math types: `btVector3`, `btMatrix3x3`, `btQuaternion`, `btTransform`, `btScalar`, and SIMD intrinsics.
*   **[Memory Management and Profiling](#9.2)** — Explain `btAlignedAllocator`, `btQuickprof`, and multithreading support via `btThreads`.

**Sources:** [setup.py:112-112](), [CMakeLists.txt:26-42](), [src/LinearMath/btScalar.h:35-42](), [src/LinearMath/btSerializer.h:154-156]()

---

