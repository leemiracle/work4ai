<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 3 Path System & Hardware Detection · fetched 2026-11-17 -->

# Path System & Hardware Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/build_defs.bzl](ruy/build_defs.bzl)
- [ruy/build_defs.oss.bzl](ruy/build_defs.oss.bzl)
- [ruy/cpuinfo.cc](ruy/cpuinfo.cc)
- [ruy/cpuinfo.h](ruy/cpuinfo.h)
- [ruy/have_built_path_for.h](ruy/have_built_path_for.h)
- [ruy/have_built_path_for_avx.cc](ruy/have_built_path_for_avx.cc)
- [ruy/path.h](ruy/path.h)
- [ruy/platform.h](ruy/platform.h)
- [ruy/profiler/instrumentation.h](ruy/profiler/instrumentation.h)
- [ruy/tune.cc](ruy/tune.cc)
- [ruy/tune.h](ruy/tune.h)
- [ruy/tune_test.cc](ruy/tune_test.cc)

</details>



Ruy uses a sophisticated multi-tiered system to abstract hardware capabilities, allowing a single binary to target multiple instruction set architectures (ISAs) efficiently. This is centered around the `ruy::Path` enum, which represents specific SIMD implementations (e.g., NEON, AVX-512).

The system ensures **ODR-safety** (One Definition Rule) by using template dispatch. Instead of compiling different files with different global compiler flags, ruy defines paths as template parameters. This allows code for multiple ISAs to coexist in the same binary without symbol collisions or undefined behavior [ruy/path.h:47-54]().

### Hardware Abstraction: The Path Enum

The `ruy::Path` enum is a bitmask where each bit represents a specific hardware implementation path [ruy/path.h:55-90]().

| Path | Description | Platform |
| :--- | :--- | :--- |
| `kStandardCpp` | Portable, non-SIMD fallback implementation. | All |
| `kNeon` | Standard ARM NEON (32-bit and 64-bit). | ARM |
| `kNeonDotprod` | ARM NEON with `dotprod` instructions. | ARM |
| `kAvx` | x86 Advanced Vector Extensions. | x86 |
| `kAvx2Fma` | x86 AVX2 with Fused Multiply-Add. | x86 |
| `kAvx512` | x86 AVX-512 (F, VL, CD, BW, DQ). | x86 |

For details on specific values and platform macros, see [Path Enum, Platform Macros & Build Flags](#3.1).

### The Detection Pipeline

Ruy combines compile-time detection (via preprocessor macros) with runtime detection (via the `cpuinfo` library) to select the best possible execution path.

**Path Resolution Logic:**
1.  **Compile-time:** Macros in `ruy/platform.h` detect the host architecture and compiler capabilities [ruy/platform.h:52-81]().
2.  **Runtime:** The `ruy::CpuInfo` class queries the hardware for specific features like `NeonDotprod` or `Avx512` [ruy/cpuinfo.cc:109-128]().
3.  **Dispatch:** Ruy selects the "most significant" path that is both compiled into the binary and supported by the current CPU [ruy/path.h:115-117]().

#### System Entity Mapping: Hardware to Code
The following diagram shows how high-level hardware features map to internal ruy entities.

**Hardware Feature to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Hardware Features"
        HW_NEON["ARM NEON"]
        HW_DOT["Dot Product"]
        HW_AVX512["AVX-512"]
    end

    subgraph "ruy/platform.h (Compile-Time)"
        M_NEON["RUY_PLATFORM_NEON"]
        M_ARM64["RUY_PLATFORM_ARM_64"]
        M_X86["RUY_PLATFORM_X86"]
    end

    subgraph "ruy/path.h (Logic)"
        P_NEON["Path::kNeon"]
        P_DOT["Path::kNeonDotprod"]
        P_AVX512["Path::kAvx512"]
    end

    HW_NEON --> M_NEON
    M_NEON --> P_NEON
    HW_DOT --> P_DOT
    HW_AVX512 --> M_X86
    M_X86 --> P_AVX512
```
**Sources:** [ruy/platform.h:87-100](), [ruy/path.h:71-89]()

### Microarchitecture Tuning

Beyond the ISA-level `Path`, ruy implements "Tuning" to optimize for specific microarchitectural behaviors (e.g., in-order vs. out-of-order execution). Unlike `Path`, which changes data layouts, `Tuning` provides drop-in assembly variations that share the same layout [ruy/tune.h:18-25]().

*   **`kA55ish`**: Optimized for in-order cores like Cortex-A53 and A55 [ruy/tune.h:60-72]().
*   **`kX1`**: Optimized for high-performance Cortex-X1 cores [ruy/tune.h:73-78]().
*   **`kGeneric`**: Default for out-of-order cores [ruy/tune.h:57-59]().

For details on runtime detection and tuning, see [CPU Detection: cpuinfo, Tuning & TuningResolver](#3.2).

### Runtime Detection Architecture
This diagram illustrates the relationship between the `CpuInfo` wrapper and the external `cpuinfo` library.

**Runtime Detection Flow**
```mermaid
sequenceDiagram
    participant Ctx as ruy::Context
    participant TR as ruy::TuningResolver
    participant CI as ruy::CpuInfo
    participant Lib as cpuinfo library

    Ctx->>TR: Resolve(cpuinfo)
    TR->>CI: CurrentCpuIsA55ish()
    CI->>CI: EnsureInitialized()
    CI->>Lib: cpuinfo_initialize()
    CI->>Lib: cpuinfo_get_uarch()
    Lib-->>CI: cpuinfo_uarch_cortex_a55
    CI-->>TR: true
    TR-->>Ctx: Tuning::kA55ish
```
**Sources:** [ruy/tune.cc:25-33](), [ruy/cpuinfo.cc:134-152](), [ruy/cpuinfo.h:24-58]()

### Summary of Child Pages

#### [Path Enum, Platform Macros & Build Flags](#3.1)
Covers the `ruy::Path` bitmask, architecture-specific constants (`kDefaultArchPaths`), and the `RUY_PLATFORM_*` macros used to gate SIMD code. Explains how Bazel/CMake flags interact with these macros.

#### [CPU Detection: cpuinfo, Tuning & TuningResolver](#3.2)
Deep dive into runtime feature detection. Explains how `ruy::CpuInfo` caches results, how `TuningResolver` handles time-based cache expiry (250ms) for core-migration scenarios, and how `CpuCacheParams` are used for tiling decisions.

**Sources:**
- [ruy/path.h:26-54]() (Design philosophy)
- [ruy/platform.h:16-162]() (Platform macros)
- [ruy/cpuinfo.h:21-61]() (CpuInfo class)
- [ruy/tune.h:52-79]() (Tuning enum)
- [ruy/tune.cc:38-50]() (TuningResolver logic)

---

