<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 7 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Core/ARMNeon.h
- Jolt/Core/Atomics.h
- Jolt/Core/JobSystem.h
- Jolt/Core/JobSystem.inl
- Jolt/Core/JobSystemThreadPool.cpp
- Jolt/Core/JobSystemThreadPool.h
- Jolt/Core/JobSystemWithBarrier.cpp
- Jolt/Core/JobSystemWithBarrier.h
- Jolt/Core/RISCVVector.h
- Jolt/Core/Reference.h
- Jolt/Core/Semaphore.cpp
- Jolt/Core/Semaphore.h
- Jolt/Core/TickCounter.cpp
- Jolt/Jolt.h
- Jolt/Math/DMat44.inl
- Jolt/Math/DVec3.inl
- Jolt/Math/Mat44.inl
- Jolt/Math/UVec4.inl
- Jolt/Math/Vec3.inl
- Jolt/Math/Vec4.inl
- Jolt/Physics/PhysicsUpdateContext.cpp
- UnitTests/Math/DVec3Tests.cpp
- UnitTests/Math/UVec4Tests.cpp
- UnitTests/Math/Vec3Tests.cpp
- UnitTests/Math/Vec4Tests.cpp
- UnitTests/Physics/ActiveEdgesTests.cpp

</details>



This section covers threading, performance internals, and the low-level math library for developers who need fine-grained control over Jolt Physics. It assumes familiarity with the Core Architecture (page 2) and Integration and Usage (page 4) sections.

| Sub-page | Topic | Key Types |
|----------|-------|-----------|
| 7.1 | [Thread Safety and Locking](#7.1) | `BodyLockRead`, `BodyLockWrite`, `BodyLockMulti`, `JobSystemThreadPool`, `Semaphore` |
| 7.2 | [Performance Optimization](#7.2) | `TempAllocatorImpl`, `HashTable`, `Array`, `AllocateFunction`, `RegisterDefaultAllocator` |
| 7.3 | [Math Foundation](#7.3) | `Vec3`, `Vec4`, `Quat`, `Mat44`, `RVec3`, `RMat44`, `FPControlWord` |
| 7.4 | [GPU Compute System](#7.4) | `ComputeSystem`, `Hair`, `Cosserat`, `HLSLToCPP` |

---

**Advanced topics overview diagram: code entity map**

```mermaid
graph TD
    subgraph "7.1 Thread Safety (Jolt/Physics/Body/, Jolt/Core/)"
        BLR["BodyLockRead"]
        BLW["BodyLockWrite"]
        BLM["BodyLockMulti"]
        JSSTP["JobSystemThreadPool"]
        SEM["Semaphore"]
        MA["MutexArray"]
    end

    subgraph "7.2 Performance (Jolt/Core/)"
        RDA["RegisterDefaultAllocator()"]
        AF["Allocate / Free / AlignedAllocate"]
        TAI["TempAllocatorImpl"]
        TAIMF["TempAllocatorImplWithMallocFallback"]
        HT["HashTable"]
        STLA["STLAllocator"]
        ARR["Array / StaticArray"]
    end

    subgraph "7.3 Math (Jolt/Math/)"
        V3["Vec3 (SSE/NEON/RVV)"]
        V4["Vec4"]
        QT["Quat"]
        M44["Mat44"]
        RV3["RVec3 (double precision)"]
        RM44["RMat44"]
        FPC["FPControlWord / FPExceptionsEnable"]
        TC["GetProcessorTickCount"]
    end

    subgraph "7.4 GPU Compute (Jolt/Compute/)"
        CS["ComputeSystem"]
        H["Hair Simulation"]
        CR["Cosserat Rods"]
        HC["HLSLToCPP.h"]
    end

    BLR --> MA
    BLW --> MA
    BLM --> MA
    JSSTP --> SEM
    RDA --> AF
    TAI --> AF
    TAIMF --> TAI
    STLA --> AF
    HT --> AF
    ARR --> STLA
    V4 --> QT
    V4 --> M44
    V3 --> M44
    V3 --> RV3
    M44 --> RM44
    TC --> FPC
    CS --> H
    H --> CR
    HC --> CS
```

Sources: [Jolt/Core/JobSystemThreadPool.h:1-80](), [Jolt/Core/Semaphore.cpp:1-122](), [Jolt/Math/Vec3.inl:1-100](), [Jolt/Math/Vec4.inl:1-100](), [Jolt/Math/Mat44.inl:1-100](), [Jolt/Core/TickCounter.cpp:1-24](), [Jolt/Core/JobSystem.h:1-133]()

## Thread Safety Architecture

Jolt Physics provides a robust threading model designed for multi-core scaling. Key components include RAII-based body locking via `BodyLockRead` and `BodyLockWrite` which interface with a `MutexArray` to prevent global contention. For parallel execution, the `JobSystemThreadPool` manages worker threads that synchronize using platform-specific `Semaphore` implementations.

**Diagram: Body locking and job system code entities**

```mermaid
graph TB
    subgraph "Body Access (Jolt/Physics/Body/)"
        UserCode["User Code"]
        BI["BodyInterface"]
        BLR["BodyLockRead (RAII SharedMutex acquire)"]
        BLW["BodyLockWrite (RAII SharedMutex acquire)"]
        BLM["BodyLockMulti (Deadlock prevention)"]
        MA["MutexArray (SharedMutex array)"]
    end

    subgraph "Job Execution (Jolt/Core/)"
        JSTP["JobSystemThreadPool"]
        Q["mQueue (atomic Job* ring buffer)"]
        SEM["Semaphore (Win32 / pthreads / GCD / Blue)"]
        TM["ThreadMain(inThreadIndex)"]
        FPE["FPExceptionsEnable (per worker)"]
        BAR["Barrier (WaitForJobs)"]
    end

    UserCode --> BI
    BI --> BLR
    BI --> BLW
    BI --> BLM
    BLR --> MA
    BLW --> MA
    BLM --> MA

    JSTP --> Q
    JSTP --> SEM
    JSTP --> BAR
    SEM --> TM
    TM --> Q
    TM --> FPE
```

Sources: [Jolt/Core/JobSystemThreadPool.cpp:18-105](), [Jolt/Core/JobSystemThreadPool.h:1-80](), [Jolt/Core/Semaphore.cpp:57-119](), [Jolt/Core/JobSystem.h:121-133]()

For details, see [Thread Safety and Locking](#7.1).

## Performance Optimization

Performance is achieved through a combination of custom memory management and SIMD-optimized math. Jolt uses a custom allocator system where `RegisterDefaultAllocator` sets global function pointers for `Allocate` and `Free`. For high-frequency per-frame allocations, `TempAllocatorImpl` provides a stack-like buffer to avoid heap fragmentation.

| Feature | Implementation Detail |
|---------|-----------------------|
| **Memory** | `JPH_OVERRIDE_NEW_DELETE` macro for class-level overrides. [Jolt/Core/JobSystem.h:75-75]() |
| **Containers** | `Array` and `StaticArray` for cache-friendly data layout. [Jolt/Core/JobSystem.h:11-11]() |
| **SIMD** | `Vec3` and `Vec4` mapped to SSE, NEON, or RISC-V Vector instructions. [Jolt/Math/Vec3.inl:29-49](), [Jolt/Core/RISCVVector.h:9-23]() |
| **Job System** | Lock-free job queue using atomic ring buffer. [Jolt/Core/JobSystemThreadPool.cpp:148-192]() |

For details, see [Performance Optimization](#7.2).

## Math Foundation

The math library is the bedrock of the engine, providing SIMD-accelerated types for 3D operations. `Vec3` and `Vec4` use a 16-byte alignment to match hardware registers. `Mat44` provides matrix operations with specific factories for rotations, translations, and perspective projections. For large-scale worlds, `DVec3` and `RMat44` support double-precision world positions.

**SIMD Support Table:**

| ISA | Implementation | Header |
|-----|----------------|--------|
| **SSE** | `_mm_set_ps`, `_mm_add_ps` | [Jolt/Math/Vec3.inl:83-84]() |
| **NEON** | `vcombine_f32`, `vdupq_n_f32` | [Jolt/Math/Vec3.inl:65-68]() |
| **RISC-V** | `__riscv_vle32_v_f32m1` | [Jolt/Math/Vec3.inl:33-38](), [Jolt/Core/RISCVVector.h:11-23]() |
| **AVX** | `_mm256_cvtps_pd` for `DVec3` | [Jolt/Math/DVec3.inl:16-17]() |

The library also manages FPU state via `FPControlWord` and `FPExceptionsEnable` to ensure consistent behavior across worker threads. [Jolt/Core/JobSystemThreadPool.cpp:9-9]()

For details, see [Math Foundation](#7.3).

## GPU Compute System

Introduced in v5.6.0, the `ComputeSystem` interface allows Jolt to leverage GPU acceleration for specialized simulations like Hair (using Cosserat rods). It provides backends for DX12, Vulkan, Metal, and a CPU fallback.

*   **Shader Pipeline:** Compiles HLSL to DXIL/SPIR-V/MSL.
*   **CPU Fallback:** Uses `HLSLToCPP.h` to execute compute logic on the CPU when a GPU is unavailable.
*   **Integration:** Designed to work alongside `PhysicsSystem` for hybrid CPU/GPU workloads.

For details, see [GPU Compute System](#7.4).

---

