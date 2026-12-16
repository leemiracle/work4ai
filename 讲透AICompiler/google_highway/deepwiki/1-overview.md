<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [g3doc/design_philosophy.md](g3doc/design_philosophy.md)
- [g3doc/quick_reference.md](g3doc/quick_reference.md)
- [hwy/contrib/sort/BUILD](hwy/contrib/sort/BUILD)
- [hwy/stats.cc](hwy/stats.cc)
- [hwy/stats.h](hwy/stats.h)

</details>



Highway is a C++ library providing portable SIMD/vector intrinsics that enable efficient, hardware-accelerated code across multiple CPU architectures. Highway is a collection of 'ops': platform-agnostic pure functions that operate on tuples (multiple values of the same type), implemented using platform-specific intrinsics that map to SIMD/vector instructions [g3doc/quick_reference.md:3-12]().

## Purpose and Design Philosophy

Highway makes SIMD/vector programming practical and workable according to these guiding principles:

- **Does what you expect**: Highway functions map well to CPU instructions without extensive compiler transformations, making the resulting code predictable and robust to changes [README.md:27-30]().
- **Works on widely-used platforms**: Highway supports seven architectures with the same application code targeting various instruction sets, including 'scalable' vectors where the size is unknown at compile time [README.md:32-37]().
- **Flexible to deploy**: Applications can run on heterogeneous environments, choosing the best available instruction set at runtime via `HWY_DYNAMIC_DISPATCH`, or target a single instruction set via `HWY_STATIC_DISPATCH` without runtime overhead [README.md:38-44]().
- **Suitable for a variety of domains**: Highway provides extensive operations for image processing, compression, video analysis, linear algebra, cryptography, sorting, and random generation [README.md:46-51]().
- **Rewards data-parallel design**: Highway provides tools like `Gather`, `MaskedLoad`, and `FixedTag` to enable speedups, with the biggest gains coming from structure-of-array layouts and aligned/padded allocations [README.md:53-58]().

Sources: [g3doc/quick_reference.md:3-12](), [README.md:24-58](), [g3doc/design_philosophy.md:1-24]()

## Highway Library Architecture

Highway's architecture consists of several key layers that work together to provide portable SIMD operations:

**System Architecture and Code Entity Mapping**
```mermaid
graph TB
    subgraph "User Application Layer"
        UA["User Application Code"]
        API["Highway Public API<br/>hwy/highway.h"]
    end
    
    subgraph "Core Highway System"
        subgraph "Dispatch Layer"
            SD["HWY_STATIC_DISPATCH<br/>hwy/highway.h"]
            DD["HWY_DYNAMIC_DISPATCH<br/>hwy/targets.h"]
            TD["GetChosenTarget()<br/>hwy/targets.cc"]
        end
        
        subgraph "Abstraction Layer"
            NS["HWY_NAMESPACE<br/>hwy/highway.h"]
            VT["Vector Types<br/>Vec&lt;D&gt;"]
            TT["Type Tags<br/>ScalableTag, CappedTag, FixedTag"]
        end
        
        subgraph "Target Implementations"
            X86["x86 Implementations<br/>hwy/ops/x86_128-inl.h<br/>hwy/ops/x86_256-inl.h<br/>hwy/ops/x86_512-inl.h"]
            ARM["ARM Implementations<br/>hwy/ops/arm_neon-inl.h<br/>hwy/ops/arm_sve-inl.h"]
            RV["RISC-V Implementation<br/>hwy/ops/rvv-inl.h"]
            OTHER["Fallback/Generic<br/>hwy/ops/scalar-inl.h<br/>hwy/ops/emu128-inl.h"]
        end
    end
    
    subgraph "Infrastructure Layer"
        BUILD["Build System<br/>CMakeLists.txt, BUILD"]
        TEST["Testing Framework<br/>hwy/tests/test_util-inl.h"]
        MEM["Memory Management<br/>hwy/aligned_allocator.h"]
    end
    
    subgraph "Contrib Libraries"
        SORT["VQSort<br/>hwy/contrib/sort/vqsort.h"]
        MATH["Math Functions<br/>hwy/contrib/math/math-inl.h"]
        TP["Thread Pool<br/>hwy/contrib/thread_pool/thread_pool.h"]
    end
    
    UA --> API
    API --> SD
    API --> DD
    
    SD --> NS
    DD --> TD
    TD --> NS
    
    NS --> VT
    NS --> TT
    
    VT --> X86
    VT --> ARM
    VT --> RV
    VT --> OTHER
    
    BUILD --> NS
    TEST --> NS
    MEM --> VT
    
    SORT --> NS
    MATH --> NS
    TP --> MEM
```

The architecture operates through several key mechanisms:

- **Abstraction Layer**: `HWY_NAMESPACE` provides unified SIMD operations that work across all targets [g3doc/quick_reference.md:122-130]().
- **Dispatch Layer**: Selects the appropriate implementation either at compile-time (`HWY_STATIC_DISPATCH`) or runtime (`HWY_DYNAMIC_DISPATCH`) [g3doc/quick_reference.md:13-33]().
- **Target Implementations**: Platform-specific code in files like `hwy/ops/x86_128-inl.h`, `hwy/ops/arm_neon-inl.h`, and `hwy/ops/rvv-inl.h` [BUILD:175-186]().
- **Type System**: Tag-based approach using `ScalableTag`, `CappedTag`, and `FixedTag` to create appropriate vector types [g3doc/quick_reference.md:157-175]().

Sources: [g3doc/quick_reference.md:87-108](), [BUILD:140-198](), [g3doc/quick_reference.md:13-33]()

### Type System and Tags

Highway uses a tag-based type system where zero-sized tag types (often abbreviated as `D` or `d`) select the appropriate vector implementation based on lane type and count [g3doc/design_philosophy.md:93-98]().

| Tag Type | Description | Example |
|----------|-------------|---------|
| `ScalableTag<T>` | Uses all available lanes for full vectors | `ScalableTag<float> d;` |
| `CappedTag<T, kCap>` | Uses at most `kCap` lanes (power of 2) | `CappedTag<float, 4> d;` |
| `FixedTag<T, kCount>` | Uses exactly `kCount` lanes | `FixedTag<float, 4> d;` |

The tag instances are used with functions like `Zero(d)`, `Set(d, value)`, and `Load(d, ptr)` to create and manipulate vectors [g3doc/quick_reference.md:178-190](). The actual lane count is obtained via `Lanes(d)`, which may vary at runtime for scalable targets like SVE or RVV [g3doc/quick_reference.md:200-210]().

Sources: [g3doc/quick_reference.md:157-279](), [g3doc/design_philosophy.md:91-98]()

### Dispatch Mechanism

Highway provides two dispatch methods for selecting SIMD implementations:

#### Static Dispatch
Static dispatch targets a single instruction set, typically the best one enabled by compiler flags. It has no runtime overhead but is limited by the baseline CPU architecture specified during compilation [g3doc/quick_reference.md:18-22]().

#### Dynamic Dispatch  
Dynamic dispatch compiles code multiple times and chooses the best implementation at runtime. This requires including `hwy/foreach_target.h` and defining `HWY_TARGET_INCLUDE` [g3doc/quick_reference.md:24-33]().

**Data Flow: Dynamic Dispatch Resolution**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Dispatch as "HWY_DYNAMIC_DISPATCH"
    participant Table as "Function Table (targets.cc)"
    participant Detect as "CPU Detection (GetChosenTarget)"
    participant Target as "Target-Specific Implementation"

    User->>Dispatch: Call function
    Dispatch->>Table: Lookup function pointer
    alt First Call
        Table->>Detect: Check CPU Capabilities
        Detect->>Table: Update Chosen Target Index
    end
    Table->>Target: Execute implementation (e.g., N_AVX2::Func)
    Target->>User: Return result
```

Sources: [g3doc/quick_reference.md:13-83](), [hwy/targets.cc:1-100]()

## Supported Targets

Highway supports numerous targets across multiple architectures, grouped into clusters to manage code size [g3doc/design_philosophy.md:67-70]().

| Platform | Targets | Notes |
|----------|---------|-------|
| **x86** | `SSE2`, `SSSE3`, `SSE4`, `AVX2`, `AVX3`, `AVX10_2` | Includes AVX-512 variants [BUILD:183-186]() |
| **ARM** | `NEON`, `SVE`, `SVE2` | Supports scalable vectors [BUILD:175-176]() |
| **RISC-V** | `RVV` | Version 1.0 [BUILD:195]() |
| **WASM** | `WASM`, `WASM_256` | WebAssembly SIMD [BUILD:189-192]() |
| **Generic** | `EMU128`, `SCALAR` | Fallback for any CPU [BUILD:177,180]() |

Sources: [BUILD:175-198](), [README.md:154-181]()

## Getting Started with Highway

Highway code follows a structured pattern to ensure compatibility with the dispatch system and namespace isolation.

### Basic Usage Pattern

```cpp
#include "hwy/highway.h"

HWY_BEFORE_NAMESPACE();  // Required for compiler pragmas [g3doc/quick_reference.md:120]
namespace project {
namespace HWY_NAMESPACE { // Prevents ODR violations [g3doc/quick_reference.md:137]

namespace hn = hwy::HWY_NAMESPACE;

HWY_ATTR void MultiplyByTwo(const float* input, float* output, size_t count) {
  const hn::ScalableTag<float> d;
  for (size_t i = 0; i < count; i += hn::Lanes(d)) {
    auto v = hn::Load(d, input + i);
    auto res = hn::Mul(v, hn::Set(d, 2.0f));
    hn::Store(res, d, output + i);
  }
}

}  // namespace HWY_NAMESPACE  
}  // namespace project
HWY_AFTER_NAMESPACE();
```

### Build Configuration

Highway supports multiple build systems. In CMake, it can be configured using various options such as `HWY_ENABLE_CONTRIB` or `HWY_ENABLE_TESTS` [CMakeLists.txt:85-88](). For Bazel, the library is partitioned into targets like `:hwy`, `:nanobenchmark`, and `:stats` [BUILD:140, 201, 235]().

Sources: [g3doc/quick_reference.md:114-138](), [CMakeLists.txt:1-100](), [BUILD:140-250]()

---

