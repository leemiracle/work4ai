<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64ModernRuntime · page 6 Third-Party Dependencies · fetched 2026-11-16 -->

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [librecomp/src/heap.cpp](librecomp/src/heap.cpp)
- [thirdparty/concurrentqueue/blockingconcurrentqueue.h](thirdparty/concurrentqueue/blockingconcurrentqueue.h)
- [thirdparty/concurrentqueue/concurrentqueue.h](thirdparty/concurrentqueue/concurrentqueue.h)
- [thirdparty/concurrentqueue/lightweightsemaphore.h](thirdparty/concurrentqueue/lightweightsemaphore.h)
- [thirdparty/json/json.hpp](thirdparty/json/json.hpp)
- [thirdparty/sse2neon/sse2neon.h](thirdparty/sse2neon/sse2neon.h)

</details>



The `N64ModernRuntime` relies on a curated set of third-party libraries to handle low-level concerns such as lock-free concurrency, deterministic memory allocation, data integrity, and cross-platform SIMD support. These dependencies are primarily located within the `thirdparty/` directory and are integrated into the build system via CMake `add_subdirectory` or direct inclusion.

### Dependency Architecture Overview

The following diagram illustrates how third-party libraries are distributed between the `ultramodern` (OS emulation) and `librecomp` (bridge/runtime) layers.

**Third-Party Integration Map**
```mermaid
graph TD
    subgraph "Third-Party Space"
        moodycamel["moodycamel::BlockingConcurrentQueue"]
        o1heap["o1heap"]
        xxHash["xxHash (XXH3)"]
        miniz["miniz"]
        nlohmann["nlohmann/json"]
        sse2neon["sse2neon"]
    end

    subgraph "Code Entity Space: ultramodern"
        UM_Events["Event System"]
        UM_Audio["Audio Pipeline"]
        UM_Events --> moodycamel
    end

    subgraph "Code Entity Space: librecomp"
        LR_Heap["recomp::init_heap"]
        LR_ROM["ROM Validation"]
        LR_Mods["Mod Loader"]
        LR_Config["recomp::GraphicsConfig"]
        
        LR_Heap --> o1heap
        LR_ROM --> xxHash
        LR_Mods --> miniz
        LR_Config --> nlohmann
    end

    sse2neon -.->|"ARM64 Builds"| UM_Events
```
**Sources:** [.gitmodules:1-13](), [librecomp/src/heap.cpp:1-43](), [.github/workflows/validate.yml:18-32]()

---

### 6.1 Concurrency Primitives (moodycamel)
The runtime utilizes the `moodycamel` library for high-performance, lock-free synchronization. This is critical for maintaining the real-time constraints of the N64 game loop while interacting with asynchronous host systems (like audio buffers or save file I/O).

*   **`BlockingConcurrentQueue`**: Used as the primary `action_queue` in `ultramodern` to dispatch hardware interrupts and OS events without blocking the main emulation thread.
*   **`LightweightSemaphore`**: Provides efficient thread signaling for the `UltraThreadContext` and the asynchronous save pipeline.

For implementation details on how these facilitate lock-free communication, see [Concurrency Primitives (moodycamel)](#6.1).

**Sources:** [thirdparty/concurrentqueue/blockingconcurrentqueue.h:1-25](), [thirdparty/concurrentqueue/lightweightsemaphore.h:1-40]()

---

### 6.2 Other Libraries: o1heap, miniz, xxHash, nlohmann/json, sse2neon
This section covers specialized utilities that handle specific runtime tasks, from memory management to cross-platform compatibility.

| Library | Primary Use Case | Code Reference |
| :--- | :--- | :--- |
| **o1heap** | Deterministic O(1) allocator for the N64 RDRAM heap. | [librecomp/src/heap.cpp:42-50]() |
| **miniz** | Reading and decompressing `.nrm` mod archives and ZIP files. | [.gitmodules:4-6]() |
| **xxHash** | Using `XXH3_64bits` for rapid ROM integrity and version verification. | [.gitmodules:1-3]() |
| **nlohmann/json** | Serialization of mod manifests and graphics configuration. | [thirdparty/json/json.hpp:1-71]() |
| **sse2neon** | Translating x86 SSE intrinsics to ARM NEON for Apple Silicon and ARM Linux. | [thirdparty/sse2neon/sse2neon.h:1-29]() |

#### Memory and Performance Mapping
The runtime maps these libraries to specific N64 architectural requirements:

**Library Role Mapping**
```mermaid
graph LR
    subgraph "Runtime Requirement"
        R1["Deterministic RDRAM Alloc"]
        R2["ROM Hashing"]
        R3["Mod Extraction"]
        R4["ARM64 Performance"]
    end

    subgraph "Code Entity"
        E1["recomp::alloc"]
        E2["recomp::validate_rom"]
        E3["recomp::load_mods"]
        E4["SIMD Wrappers"]
    end

    subgraph "Dependency"
        D1["o1heapAllocate"]
        D2["XXH3_64bits"]
        D3["mz_zip_reader"]
        D4["sse2neon.h"]
    end

    R1 --> E1 --> D1
    R2 --> E2 --> D2
    R3 --> E3 --> D3
    R4 --> E4 --> D4
```

For details on the integration of these utilities, see [Other Libraries: o1heap, miniz, xxHash, nlohmann/json, sse2neon](#6.2).

**Sources:** [librecomp/src/heap.cpp:1-51](), [thirdparty/sse2neon/sse2neon.h:28-55](), [.gitmodules:1-13]()

---

