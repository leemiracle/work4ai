# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/impl_details.md](g3doc/impl_details.md)
- [hwy/base.h](hwy/base.h)
- [hwy/detect_compiler_arch.h](hwy/detect_compiler_arch.h)
- [hwy/detect_targets.h](hwy/detect_targets.h)
- [hwy/foreach_target.h](hwy/foreach_target.h)
- [hwy/highway.h](hwy/highway.h)
- [hwy/ops/set_macros-inl.h](hwy/ops/set_macros-inl.h)
- [hwy/ops/shared-inl.h](hwy/ops/shared-inl.h)
- [hwy/targets.cc](hwy/targets.cc)
- [hwy/targets.h](hwy/targets.h)
- [hwy/targets_test.cc](hwy/targets_test.cc)
- [hwy/tests/list_targets.cc](hwy/tests/list_targets.cc)

</details>



This document explains the fundamental design and organization of the Highway SIMD library. It covers the core abstractions, component relationships, and key mechanisms that allow Highway to provide a unified, efficient interface for SIMD programming across diverse CPU architectures.

## Overview of Highway Architecture

Highway is designed as a portable SIMD abstraction layer that allows writing vector code once and running it efficiently across multiple architectures and instruction sets. The architecture consists of several key components that work together to provide a unified interface while maintaining performance comparable to hand-written architecture-specific code.

Highway Core Architecture Overview

```mermaid
graph TD
    subgraph "Highway Core Architecture"
        SimdTag["Simd<T, N, kPow2><br/>Zero-sized tag types"] --> VFromD["VFromD<D><br/>Vec types from tags"]
        SimdTag --> Operations["Vector Operations<br/>Load, Store, Add, etc."]
        
        VFromD --> Operations
        
        Operations --> HWY_DYNAMIC_DISPATCH["HWY_DYNAMIC_DISPATCH<br/>Runtime target selection"]
        Operations --> HWY_STATIC_DISPATCH["HWY_STATIC_DISPATCH<br/>Compile-time target"]
        
        HWY_TARGETS["HWY_TARGETS macro<br/>Target selection"] --> HWY_STATIC_DISPATCH
        HWY_TARGETS --> HWY_DYNAMIC_DISPATCH
        
        SupportedTargets["SupportedTargets()<br/>CPU capability detection"] --> HWY_DYNAMIC_DISPATCH
    end
```

Sources: 
- [hwy/base.h:38-46]()
- [hwy/highway.h:68-132]()
- [g3doc/impl_details.md:1-40]()

## Tag-Based Design

The key to Highway's architecture is its tag-based design, which separates the selection of vector operations from the vector data itself. This approach enables the use of built-in vector types on platforms like SVE and RISC-V while providing a consistent API.

Highway Tag System Class Hierarchy

```mermaid
classDiagram
    class Simd~T_N_kPow2~ {
        +typename T
        +size_t kPrivateLanes
        +int kPrivatePow2
        +MaxLanes() size_t
        +MaxBytes() size_t
        +template~NewT~ Rebind
        +template~NewT~ Repartition
        +Half, Twice
    }
    
    class ScalableTag~T_kPow2~ {
        "ScalableTagChecker::type"
    }
    class CappedTag~T_kCap_kPow2~ {
        "CappedTagChecker::type"
    }
    class FixedTag~T_kNumLanes~ {
        "FixedTagChecker::type"
    }
    
    Simd~T_N_kPow2~ <|-- ScalableTag~T_kPow2~
    Simd~T_N_kPow2~ <|-- CappedTag~T_kCap_kPow2~
    Simd~T_N_kPow2~ <|-- FixedTag~T_kNumLanes~
    
    ScalableTag~T_kPow2~ --> VFromD : "VFromD<D>"
    ScalableTag~T_kPow2~ --> Operations : "Load(d, ptr)"
    
    class VFromD~D~ {
        "decltype(Zero(D()))"
    }
    
    class MFromD~D~ {
        "decltype(MaskFromVec(Zero(D())))"
    }
```

### Tag Types

Highway uses zero-sized tag types to select the appropriate vector operations:

1.  **ScalableTag**: `ScalableTag<T[, kPow2=0]>` - For vectors that utilize all available lanes. [hwy/ops/shared-inl.h:382-387]()
2.  **CappedTag**: `CappedTag<T, kCap>` - For vectors where no more than `kCap` lanes have observable effects. [hwy/ops/shared-inl.h:394-401]()
3.  **FixedTag**: `FixedTag<T, kCount>` - For vectors where exactly `kCount` lanes have observable effects. [hwy/ops/shared-inl.h:417-423]()

These tag types are instances of the `Simd<T, N, kPow2>` template class defined in [hwy/ops/shared-inl.h:213-336](), which helps select the appropriate vector operations but doesn't store any data itself. For details, see [Type System and Tags](#2.1).

### Vector Types

The actual vector data is represented by the `VFromD<D>` type alias defined in [hwy/ops/shared-inl.h:200]():

```cpp
template <class D>
using VFromD = decltype(Zero(D()));
```

This allows Highway to use different underlying implementations depending on the target. On x86, vectors are typically wrapper classes like `Vec128<T, N>`, while on ARM SVE or RISC-V RVV, they are the built-in sizeless types directly [hwy/ops/shared-inl.h:55-75]().

Sources:
- [hwy/ops/shared-inl.h:199-336]()
- [hwy/highway.h:41-60]()
- [g3doc/impl_details.md:9-40]()

## Target and Dispatch System

Highway's target and dispatch system allows the same code to run efficiently on different CPU architectures and instruction sets.

Highway Target and Dispatch System

```mermaid
flowchart TD
    subgraph "Compile Time"
        src["Source Code"] --> |"HWY_STATIC_DISPATCH"| static["Single Target Code"]
        src --> |"HWY_DYNAMIC_DISPATCH"| foreach["foreach_target.h"]
        foreach --> multi_target["Multiple HWY_NAMESPACE implementations"]
    end
    
    subgraph "Runtime"
        app["Application"] --> |"HWY_DYNAMIC_DISPATCH(func)"| dispatch["Dynamic Dispatch"]
        dispatch --> SupportedTargets["SupportedTargets()"]
        SupportedTargets --> GetChosenTarget["GetChosenTarget()"]
        GetChosenTarget --> exec["Execute Target-Specific Code"]
        
        static --> |"Direct call"| exec
    end
    
    subgraph "Target Implementations"
        exec --> HWY_AVX3["N_AVX3::func"]
        exec --> HWY_AVX2["N_AVX2::func"]
        exec --> HWY_SVE["N_SVE::func"]
        exec --> HWY_NEON["N_NEON::func"]
        exec --> HWY_RVV["N_RVV::func"]
    end
```

### Target Definition

Highway defines a set of target macros in [hwy/detect_targets.h:48-143](), each representing a specific instruction set (e.g., `HWY_AVX3`, `HWY_NEON`, `HWY_RVV`). Each target has a unique bit value, and lower values indicate "better" targets within an architecture group.

### Dispatch Mechanisms

Highway supports two primary dispatch mechanisms:

1.  **Static Dispatch**: Uses `HWY_STATIC_DISPATCH` to call the implementation for the best target known at compile time [hwy/highway.h:134-136]().
2.  **Dynamic Dispatch**: Uses `HWY_DYNAMIC_DISPATCH` to select the best available implementation at runtime based on CPU detection [hwy/targets.h:195-210]().

The dynamic dispatch system relies on [hwy/foreach_target.h]() to re-include translation units for multiple targets. For details, see [Dispatch Mechanism](#2.2).

Sources:
- [hwy/detect_targets.h:48-143]()
- [hwy/foreach_target.h:1-254]()
- [hwy/highway.h:68-154]()

## Implementation Strategy

Highway implements vector operations in a target-specific way while providing a consistent API across all supported platforms.

Highway Implementation Architecture

```mermaid
graph LR
    subgraph "API Interface Layer"
        gen["generic_ops-inl.h<br/>Target-independent ops"]
        shared["shared-inl.h<br/>Common definitions"]
    end
    
    subgraph "Target-Specific Headers"
        x86_512["x86_512-inl.h"]
        x86_256["x86_256-inl.h"]
        arm_sve["arm_sve-inl.h"]
        arm_neon["arm_neon-inl.h"]
        rvv["rvv-inl.h"]
        scalar["scalar-inl.h"]
    end
    
    gen --> x86_512
    gen --> arm_sve
    gen --> rvv
    shared --> gen
```

### Implementation Patterns

Highway uses several patterns to implement target-specific operations:

1.  **Target-specific header files**: Each architecture (e.g., `arm_sve-inl.h`, `rvv-inl.h`) implements the core SIMD API for its specific instruction set.
2.  **Shared generic operations**: Common operations or emulations are implemented in `generic_ops-inl.h` [g3doc/impl_details.md:119-129]().
3.  **Target-specific macros**: Backends use macros like `HWY_SVE_FOREACH_*` [hwy/ops/arm_sve-inl.h:105-112]() or `HWY_RVV_FOREACH_*` [hwy/ops/rvv-inl.h:375-400]() to reduce repetition across lane types and register groups.

For details on the operations provided by this layer, see [Vector Operations API](#2.3).

Sources:
- [hwy/ops/shared-inl.h:1-177]()
- [hwy/ops/set_macros-inl.h:1-140]()
- [g3doc/impl_details.md:94-129]()

## Target Detection and CPU Capabilities

A crucial part of Highway's architecture is its ability to detect CPU capabilities at runtime.

### CPU Feature Detection

Highway detects CPU capabilities using architecture-specific methods in [hwy/targets.cc]():
- **x86**: Uses `Cpuid` to query feature flags [hwy/targets.cc:185-237]().
- **ARM/RISC-V/PPC**: Often uses `getauxval()` on Linux to check hardware capabilities [hwy/targets.cc:30-40]().

### Target Selection

The `SupportedTargets()` function returns a bitfield of targets supported by the current CPU [hwy/targets.h:43](). This bitfield is used by the `GetChosenTarget()` mechanism to initialize the dispatch table for dynamic dispatch [hwy/targets_test.cc:91-95]().

Sources:
- [hwy/targets.cc:117-237]()
- [hwy/targets.h:36-67]()
- [hwy/detect_targets.h:148-192]()

---

# Page: Type System and Tags

# Type System and Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/quick_reference.md](g3doc/quick_reference.md)
- [hwy/base.h](hwy/base.h)
- [hwy/ops/shared-inl.h](hwy/ops/shared-inl.h)

</details>



This document covers Highway's type system, which provides a portable abstraction layer over different SIMD instruction sets through a tag-based dispatch mechanism. The type system enables writing vector-length-agnostic code that works across x86, ARM, RISC-V, and other architectures.

For information about the dispatch mechanism that selects implementations at compile-time or runtime, see [Dispatch Mechanism](#2.2). For details on specific vector operations, see [Vector Operations API](#2.3).

## Core Tag System

Highway uses zero-sized tag types to select overloaded functions rather than relying on vector types directly. The fundamental tag type is `Simd<T, N, kPow2>`, which encodes the lane type, vector size constraints, and scaling factors.

### Simd Template Parameters

```mermaid
graph TB
    subgraph "Simd<T, N, kPow2>"
        T["T (Lane Type)<br/>uint8_t, int32_t, float, etc."]
        N["N (Base Lane Count)<br/>Power of 2, ≤ HWY_MAX_N"]
        kPow2["kPow2 (Scaling Factor)<br/>-3 to +3 typically"]
    end
    
    T --> Constraints["Lane Type Constraints<br/>• sizeof(T) ≤ 8<br/>• Integer, float, or special float<br/>• No const/volatile/reference"]
    N --> VectorSize["Determines Base Vector Size<br/>• N = HWY_LANES(T) for full vectors<br/>• May be fractional encoding"]
    kPow2 --> Scaling["Scaling Factor<br/>• 0: full vector<br/>• -1: half lanes<br/>• +1: double lanes"]
    
    Constraints --> Result["Final Lane Count<br/>ScaleByPower(N, kPow2)"]
    VectorSize --> Result
    Scaling --> Result
```

**Core Tag Type Definition**

Sources: [hwy/ops/shared-inl.h:179-211](), [hwy/ops/shared-inl.h:213-336]()

The `Simd` template is the foundation of Highway's type system. It encodes three pieces of information:
- **T (Lane)**: The element type stored in each vector lane.
- **N**: The base number of lanes, typically `HWY_LANES(T)` for full vectors. [hwy/ops/shared-inl.h:183-186]()
- **kPow2**: A scaling factor where $2^{kPow2}$ adjusts the lane count. 0 means a full vector, -1 means half, and positive values (1, 2, 3) indicate multiple vectors ganged together. [hwy/ops/shared-inl.h:187-189]()

The final lane count is calculated via `ScaleByPower(N, kPow2)`. [hwy/ops/shared-inl.h:148-153]()

### Tag Type Relationships

```mermaid
graph LR
    subgraph "Tag Creation"
        ST["ScalableTag<T>"] --> Simd1["Simd<T, HWY_LANES(T), 0>"]
        CT["CappedTag<T, kLimit>"] --> Simd2["Simd<T, min(kLimit, HWY_LANES(T)), 0>"]
        FT["FixedTag<T, kCount>"] --> Simd3["Simd<T, kCount, 0>"]
    end
    
    subgraph "Type Transformations"
        Simd1 --> Rebind["Rebind<NewT, D><br/>Change lane type"]
        Simd1 --> Repartition["Repartition<NewT, D><br/>Change total size"]
        Simd1 --> Half["Half<D><br/>Halve lanes"]
        Simd1 --> Twice["Twice<D><br/>Double lanes"]
    end
    
    subgraph "Derived Types"
        Rebind --> VFromD["VFromD<D><br/>Vector type"]
        Repartition --> MFromD["MFromD<D><br/>Mask type"]
        Half --> TFromD["TFromD<D><br/>Lane type"]
    end
```

Sources: [hwy/ops/shared-inl.h:382-423](), [hwy/ops/shared-inl.h:494-526]()

## Lane Type System

Highway supports a constrained set of lane types that map to native SIMD instruction capabilities across different architectures.

### Supported Lane Types

| Category | Types | Size | Notes |
|----------|-------|------|-------|
| Signed Integers | `int8_t`, `int16_t`, `int32_t`, `int64_t` | 1-8 bytes | Standard signed integers |
| Unsigned Integers | `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` | 1-8 bytes | Standard unsigned integers |
| IEEE Floats | `float` (`float32_t`), `double` (`float64_t`) | 4-8 bytes | Standard IEEE 754 |
| Special Floats | `hwy::float16_t`, `hwy::bfloat16_t` | 2 bytes | Wrapper structs for compatibility [hwy/ops/shared-inl.h:83-98]() |

### Lane Type Constraints

```mermaid
graph TB
    subgraph "Lane Type Validation"
        Input["Lane Type T"] --> SizeCheck{"sizeof(T) ≤ 8?"}
        SizeCheck -->|No| Error1["Compile Error"]
        SizeCheck -->|Yes| TypeCheck{"Valid Type?"}
        
        TypeCheck --> Integer["IsIntegerLaneType<T>()"]
        TypeCheck --> Float["IsFloat<T>()"]  
        TypeCheck --> Special["IsSpecialFloat<T>()"]
        
        Integer -->|True| Valid["Valid Lane Type"]
        Float -->|True| Valid
        Special -->|True| Valid
        Integer -->|False| NextCheck1["Check Float"]
        Float -->|False| NextCheck2["Check Special"]
        Special -->|False| Error2["Compile Error"]
        
        Valid --> NoQualifiers{"No const/volatile/<br/>reference qualifiers?"}
        NoQualifiers -->|No| Error3["Compile Error"]
        NoQualifiers -->|Yes| Success["Lane Type OK"]
    end
```

Sources: [hwy/ops/shared-inl.h:219-226](), [hwy/base.h:170-178]()

### Special Float Wrappers
Highway defines `float16_t` and `bfloat16_t` to handle 16-bit floating point types portably. The `NativeLaneType<T>` trait is used to map these to the appropriate compiler-specific intrinsic types (e.g., `__bf16` or `_Float16`) or fallback to `uint16_t` if native support is missing. [hwy/ops/shared-inl.h:79-104]()

## Vector and Mask Types

Highway vectors and masks are platform-specific types that are accessed through the tag system rather than used directly.

### Type Derivation Pattern

```mermaid
graph LR
    subgraph "From Tag to Types"
        Tag["Tag D = Simd<T, N, kPow2>"] --> VFromD["VFromD<D><br/>Vector Type"]
        Tag --> MFromD["MFromD<D><br/>Mask Type"]  
        Tag --> TFromD["TFromD<D><br/>Lane Type T"]
    end
    
    subgraph "Reverse Direction"
        Vec["Vector V"] --> DFromV["DFromV<V><br/>Derive Tag"]
        Mask["Mask M"] --> DFromM["DFromM<M><br/>Derive Tag"]
    end
```

Sources: [hwy/ops/shared-inl.h:338-344](), [hwy/ops/shared-inl.h:352-358]()

### Argument Passing
Due to differing ABIs across platforms (especially SVE and RISC-V), Highway provides the `VecArg<V>` alias. On some platforms like Windows/aarch64 with GCC, this resolves to `const V&` to avoid compiler bugs, while on others it passes by value. [hwy/ops/shared-inl.h:55-75]()

## Tag Aliases and Usage Patterns

Highway provides three primary tag aliases that cover different use cases for vector-length-agnostic programming.

### Tag Alias Hierarchy

```mermaid
graph TB
    subgraph "Primary Tag Aliases"
        Scalable["ScalableTag<T, kPow2=0>"]
        Capped["CappedTag<T, kLimit, kPow2=0>"]
        Fixed["FixedTag<T, kNumLanes>"]
    end
    
    subgraph "Use Cases"
        Scalable --> UC1["Vector-length agnostic loops<br/>Adapts to hardware capability"]
        Capped --> UC2["Application-defined limits<br/>e.g., 8x8 DCT blocks"]
        Fixed --> UC3["Exact lane count required<br/>Legacy 128-bit code"]
    end
    
    subgraph "Lane Count Behavior"
        UC1 --> Lanes1["Lanes(d) = hardware maximum"]
        UC2 --> Lanes2["Lanes(d) ≤ kLimit"]
        UC3 --> Lanes3["Lanes(d) = kNumLanes exactly"]
    end
```

Sources: [hwy/ops/shared-inl.h:382-423]()

### Recommended Usage Patterns

```cpp
// Recommended: Vector-length agnostic
const ScalableTag<float> d;
const size_t N = Lanes(d);  // Runtime value [hwy/ops/shared-inl.h:465-491]

// Conditional: When application has limits  
const CappedTag<uint8_t, 64> d;  // Up to 64 lanes [hwy/ops/shared-inl.h:403-412]

// Discouraged: Only for legacy/compatibility
const FixedTag<int32_t, 4> d;  // Exactly 4 lanes [hwy/ops/shared-inl.h:414-423]
```

## Type Relationships and Conversions

Highway provides systematic ways to derive related tag types for different operations like type promotion, size changes, and lane manipulations.

### Type Transformation Operations

```mermaid
graph LR
    subgraph "Starting Tag"
        D["D = Simd<T, N, kPow2>"]
    end
    
    subgraph "Lane Type Changes"
        D --> Rebind["Rebind<NewT, D><br/>Same lanes, new type"]
        D --> RebindSigned["RebindToSigned<D><br/>To signed integer"]
        D --> RebindUnsigned["RebindToUnsigned<D><br/>To unsigned integer"]
        D --> RebindFloat["RebindToFloat<D><br/>To floating point"]
    end
    
    subgraph "Size Changes"
        D --> Repartition["Repartition<NewT, D><br/>Same bytes, new type"]
        D --> RepartitionWide["RepartitionToWide<D><br/>Double element size"]
        D --> RepartitionNarrow["RepartitionToNarrow<D><br/>Half element size"]
    end
    
    subgraph "Lane Count Changes"
        D --> Half["Half<D><br/>Half the lanes"]
        D --> Twice["Twice<D><br/>Double the lanes"]
    end
```

Sources: [hwy/ops/shared-inl.h:494-526]()

## Platform Specializations

Different platforms require specialized implementations of the tag system due to varying SIMD capabilities and type systems.

### Scalable Vector Challenges

Scalable vectors (SVE, RVV) require special handling because their size is not known at compile time. Highway handles this by making `Lanes(d)` a runtime call on these platforms while keeping it a `constexpr` on fixed-size targets. [hwy/ops/shared-inl.h:465-491]()

### Memory Poisoning Helpers
Highway provides `MaybePoison` and `MaybeUnpoison` wrappers around MSAN (Memory Sanitizer) primitives to help detect uninitialized memory access in SIMD code, which is particularly useful for handling partial vector loads/stores. [hwy/ops/shared-inl.h:156-175]()

Sources: [hwy/ops/shared-inl.h:36-38](), [hwy/ops/shared-inl.h:156-175]()

---

# Page: Dispatch Mechanism

# Dispatch Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/impl_details.md](g3doc/impl_details.md)
- [hwy/detect_compiler_arch.h](hwy/detect_compiler_arch.h)
- [hwy/detect_targets.h](hwy/detect_targets.h)
- [hwy/foreach_target.h](hwy/foreach_target.h)
- [hwy/highway.h](hwy/highway.h)
- [hwy/ops/set_macros-inl.h](hwy/ops/set_macros-inl.h)
- [hwy/per_target.cc](hwy/per_target.cc)
- [hwy/per_target.h](hwy/per_target.h)
- [hwy/targets.cc](hwy/targets.cc)
- [hwy/targets.h](hwy/targets.h)
- [hwy/targets_test.cc](hwy/targets_test.cc)
- [hwy/tests/list_targets.cc](hwy/tests/list_targets.cc)

</details>



This document explains Highway's dispatch mechanism, which allows SIMD code to run optimally across different CPU architectures and instruction sets. The dispatch system enables a single binary to contain multiple implementations of the same algorithm, automatically selecting the best one at runtime based on CPU capabilities.

## Static vs Dynamic Dispatch

Highway supports two dispatch mechanisms: static dispatch for single-target compilation and dynamic dispatch for multi-target binaries.

**Static Dispatch** compiles code for a single instruction set determined by compiler flags. This produces smaller binaries with no runtime overhead but cannot adapt to different CPUs.

**Dynamic Dispatch** compiles the same code multiple times for different instruction sets, then selects the best implementation at runtime based on CPU feature detection.

```mermaid
graph TB
    subgraph "Static Dispatch"
        SC["Source Code"] --> C1["Compiler with -mavx2"]
        C1 --> B1["Binary with AVX2 only"]
    end
    
    subgraph "Dynamic Dispatch" 
        SC2["Source Code"] --> FT["foreach_target.h"]
        FT --> C2A["Compile for SSE2"]
        FT --> C2B["Compile for AVX2"] 
        FT --> C2C["Compile for AVX3"]
        C2A --> B2["Multi-target Binary"]
        C2B --> B2
        C2C --> B2
        B2 --> RT["Runtime Selection"]
        RT --> BEST["Best Implementation"]
    end
```

Sources: [hwy/highway.h:64-73](), [hwy/foreach_target.h:19-21]()

## Static Dispatch Implementation

Static dispatch uses `HWY_STATIC_DISPATCH` to call functions directly without runtime overhead. The target is determined by `HWY_STATIC_TARGET`, which represents the best baseline instruction set.

```mermaid
graph LR
    APP["Application Code"] --> SDF["HWY_STATIC_DISPATCH(func)"]
    SDF --> NS["HWY_STATIC_NAMESPACE::func"]
    NS --> IMPL["Direct Implementation Call"]
    
    COMP["Compiler Flags"] --> ST["HWY_STATIC_TARGET"]
    ST --> NS
```

The static namespace is determined at compile time based on the `HWY_STATIC_TARGET` value:

| Target | Namespace | 
|--------|-----------|
| `HWY_AVX3` | `N_AVX3` |
| `HWY_AVX2` | `N_AVX2` |
| `HWY_SSE4` | `N_SSE4` |
| `HWY_NEON` | `N_NEON` |
| `HWY_SCALAR` | `N_SCALAR` |

Sources: [hwy/highway.h:76-132](), [hwy/highway.h:135-136]()

## Dynamic Dispatch Mechanism

Dynamic dispatch uses a three-part system: `HWY_EXPORT` for function registration, `foreach_target.h` for multi-compilation, and `HWY_DYNAMIC_DISPATCH` for runtime selection.

### Export and Re-compilation Process

The core of the multi-target system is the `foreach_target.h` header. It uses the preprocessor to re-include the user's source file multiple times, once for each target specified in `HWY_TARGETS`.

```mermaid
graph TD
    SOURCE["my_algorithm.cc"] --> TI["#define HWY_TARGET_INCLUDE \"my_algorithm.cc\""]
    TI --> FT["#include \"hwy/foreach_target.h\""]
    
    FT --> T1["HWY_TARGET = HWY_SSE2<br/>Compile Implementation"]
    FT --> T2["HWY_TARGET = HWY_AVX2<br/>Compile Implementation"] 
    FT --> T3["HWY_TARGET = HWY_AVX3<br/>Compile Implementation"]
    
    T1 --> NS1["N_SSE2::MyAlgorithm()"]
    T2 --> NS2["N_AVX2::MyAlgorithm()"]
    T3 --> NS3["N_AVX3::MyAlgorithm()"]
    
    EXPORT["HWY_EXPORT(MyAlgorithm)"] --> TABLE["Function Pointer Table"]
    NS1 --> TABLE
    NS2 --> TABLE
    NS3 --> TABLE
```

The `HWY_EXPORT` macro creates a dispatch table containing function pointers to all compiled implementations. At runtime, `HWY_DYNAMIC_DISPATCH` resolves to the most appropriate version.

```mermaid
graph LR
    EXPORT["HWY_EXPORT(MyAlgorithm)"] --> DT["DispatchTable"]
    DT --> FP1["&N_SSE2::MyAlgorithm"]
    DT --> FP2["&N_AVX2::MyAlgorithm"] 
    DT --> FP3["&N_AVX3::MyAlgorithm"]
    
    DD["HWY_DYNAMIC_DISPATCH(MyAlgorithm)"] --> SEL["ChosenTarget::Update()"]
    SEL --> DT
    DT --> CALL["Call Selected Function"]
```

Sources: [hwy/foreach_target.h:19-50](), [hwy/highway.h:195-250](), [hwy/targets_test.cc:74-85]()

### Target Selection Process

At runtime, Highway detects CPU capabilities and selects the best available implementation. This is typically done lazily during the first call to a dynamic dispatch function.

```mermaid
graph TB
    START["First Dynamic Dispatch Call"] --> DETECT["SupportedTargets()"]
    DETECT --> CPU["CPU Feature Detection"]
    
    subgraph "Feature Detection"
        CPU --> CPUID["Cpuid() (x86)"]
        CPU --> AUXV["getauxval() (Linux/ARM/RVV)"]
        CPU --> SYSCTL["sysctlbyname() (Apple)"]
    end
    
    CPUID --> FEATURES["FlagsFromCPUID()"]
    AUXV --> FEATURES
    SYSCTL --> FEATURES
    
    FEATURES --> MASK["Apply DisableTargets() Mask"]
    MASK --> BEST["Select Best Target"]
    BEST --> CACHE["ChosenTarget::Update()"]
    CACHE --> CALL["Call Implementation"]
```

Sources: [hwy/targets.cc:185-237](), [hwy/targets.cc:43-47](), [hwy/targets.h:43-60]()

## Target Detection Implementation

Highway's target detection varies by architecture and uses different platform-specific mechanisms.

### x86 Target Detection
On x86, Highway uses the `CPUID` instruction to query feature bits and `ReadXCR0()` to ensure the operating system supports saving the extended register state (e.g., YMM/ZMM registers).

```mermaid
graph TD
    START["x86::FlagsFromCPUID()"] --> BASIC["Cpuid(1, 0, abcd)"]
    BASIC --> FEATURES["Query Standard Features"]
    
    FEATURES --> SSE2["SSE2: EDX bit 26"]
    FEATURES --> AVX["AVX: ECX bit 28"]
    
    START --> EXTENDED["Cpuid(7, 0, abcd)"]
    EXTENDED --> AVX2["AVX2: EBX bit 5"]
    EXTENDED --> AVX512["AVX512F: EBX bit 16"]
    
    AVX --> XCR0["ReadXCR0() Check"]
    AVX512 --> XCR0
    XCR0 --> OS_OK["OS Support Verified"]
```

Sources: [hwy/targets.cc:117-132](), [hwy/targets.cc:185-237]()

### Apple and Linux Target Detection
On Apple platforms, Highway uses `sysctlbyname` to query hardware features. On Linux, it uses `getauxval` (AT_HWCAP) to read architecture-specific capability bits.

Sources: [hwy/targets.cc:51-58](), [hwy/targets.cc:38-40]()

## Dispatch Table Management

Highway maintains dispatch tables using function pointers organized by target priority. The priority is defined by the bit position in `hwy/detect_targets.h`, where lower bit values generally indicate "better" (wider or more feature-rich) targets.

```mermaid
graph LR
    subgraph "Target Priority"
        T1["HWY_AVX3 (Bit 8)"]
        T2["HWY_AVX2 (Bit 9)"]
        T3["HWY_SSE4 (Bit 11)"]
    end
    
    T1 --> BEST["Highest Priority"]
    T2 --> MID["Medium Priority"]
    T3 --> LOW["Lowest Priority"]
```

The `ChosenTarget` class manages the cached selection. It includes an `Update()` method to refresh the selected target if capabilities change or targets are disabled at runtime.

Sources: [hwy/detect_targets.h:50-86](), [hwy/targets_test.cc:91-95]()

## Configuration and Control

Highway provides several mechanisms to control dispatch behavior:

### Compile-time Configuration

| Macro | Purpose |
|-------|---------|
| `HWY_BASELINE_TARGETS` | Override the default baseline determined from macros. |
| `HWY_BROKEN_TARGETS` | Exclude targets due to known compiler issues. |
| `HWY_DISABLED_TARGETS` | Definitely avoid generating specific target(s). |
| `HWY_COMPILE_ONLY_SCALAR` | Force scalar-only mode. |

Sources: [hwy/detect_targets.h:25-45](), [hwy/detect_targets.h:152-163]()

### Runtime Control

| Function | Purpose |
|----------|---------|
| `SupportedTargets()` | Returns bitfield of enabled targets supported on this CPU. |
| `DisableTargets(mask)` | Prevents specific targets from being returned by `SupportedTargets()`. |
| `SetSupportedTargetsForTest(mask)` | Mocks the CPU support for testing all targets. |
| `TargetName(target)` | Returns a string representation of the target (e.g., "AVX2"). |

Sources: [hwy/targets.h:43-66](), [hwy/targets.h:88-163]()

---

# Page: Vector Operations API

# Vector Operations API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/quick_reference.md](g3doc/quick_reference.md)
- [hwy/base.h](hwy/base.h)
- [hwy/cache_control.h](hwy/cache_control.h)
- [hwy/ops/generic_ops-inl.h](hwy/ops/generic_ops-inl.h)
- [hwy/ops/ppc_vsx-inl.h](hwy/ops/ppc_vsx-inl.h)
- [hwy/ops/shared-inl.h](hwy/ops/shared-inl.h)

</details>



This page covers Highway's comprehensive vector operations API - the core interface for SIMD programming. For information about the type system and vector tags, see [Type System and Tags](2.1). For details about target dispatch mechanisms, see [Dispatch Mechanism](2.2).

## Purpose and Scope

The Vector Operations API provides a unified, portable interface for SIMD operations across different CPU architectures. It abstracts platform-specific intrinsics into a single API that automatically adapts to the available instruction sets (SSE2, AVX2, AVX-512, NEON, SVE, RVV, etc.).

The API consists of:
- Vector initialization and creation operations.
- Arithmetic operations (addition, multiplication, etc.).
- Logical operations (AND, OR, XOR, etc.).
- Memory operations (load, store, gather, scatter).
- Comparison operations and mask manipulation.
- Type conversion and promotion/demotion.
- Lane manipulation and shuffling operations.
- Reduction operations (sum, min, max across lanes).

## Architecture Overview

Highway Vector Operations Architecture

```mermaid
graph TB
    subgraph "User_Code_Layer"
        UC["User SIMD Code<br/>Uses Vector Operations"]
    end
    
    subgraph "Highway_API_Layer"
        INIT["Initialization Ops<br/>Zero, Set, Iota"]
        ARITH["Arithmetic Ops<br/>Add, Mul, Sub"]
        LOGIC["Logical Ops<br/>And, Or, Xor"]
        MEM["Memory Ops<br/>Load, Store"]
        COMP["Comparison Ops<br/>Eq, Lt, Gt"]
        CONV["Conversion Ops<br/>PromoteTo, DemoteTo"]
        SHUFFLE["Shuffle Ops<br/>Reverse, InterleaveLower"]
        REDUCE["Reduction Ops<br/>SumOfLanes, MinOfLanes"]
    end
    
    subgraph "Target_Implementation_Layer"
        X86["x86 Implementations<br/>SSE2, AVX2, AVX-512"]
        ARM["ARM Implementations<br/>NEON, SVE"]
        RVV["RISC-V Implementation<br/>RVV"]
        PPC["PowerPC Implementation<br/>VSX"]
        SCALAR["Scalar Fallback"]
    end
    
    UC --> INIT
    UC --> ARITH
    UC --> LOGIC
    UC --> MEM
    UC --> COMP
    UC --> CONV
    UC --> SHUFFLE
    UC --> REDUCE
    
    INIT --> X86
    INIT --> ARM
    INIT --> RVV
    INIT --> PPC
    INIT --> SCALAR
    
    ARITH --> X86
    ARITH --> ARM
    ARITH --> RVV
    ARITH --> PPC
    ARITH --> SCALAR
    
    LOGIC --> X86
    LOGIC --> ARM
    LOGIC --> RVV
    INIT --> PPC
    LOGIC --> SCALAR
    
    MEM --> X86
    MEM --> ARM
    MEM --> RVV
    MEM --> PPC
    MEM --> SCALAR
```

Sources: [g3doc/quick_reference.md:5-11](), [hwy/ops/generic_ops-inl.h:39-54](), [hwy/ops/ppc_vsx-inl.h:122-158]()

## Core Operation Categories

Highway's vector operations are organized into logical categories, each serving specific purposes in SIMD programming:

| Category | Purpose | Key Operations | Example Usage |
|----------|---------|----------------|---------------|
| **Initialization** | Create vectors with specific values | `Zero`, `Set`, `Iota`, `Undefined` | Creating constants, counters |
| **Arithmetic** | Mathematical operations | `Add`, `Sub`, `Mul`, `Div`, `Neg`, `Abs` | Core computation |
| **Logical** | Bitwise operations | `And`, `Or`, `Xor`, `Not`, `AndNot` | Bit manipulation, masking |
| **Memory** | Load/store operations | `Load`, `Store`, `LoadU`, `StoreU` | Data transfer |
| **Comparison** | Element comparison | `Eq`, `Lt`, `Gt`, `Le`, `Ge`, `Ne` | Conditional processing |
| **Conversion** | Type/size conversion | `PromoteTo`, `DemoteTo`, `ConvertTo` | Mixed-precision code |
| **Shuffle** | Lane reordering | `Reverse`, `InterleaveLower`, `Broadcast` | Data reorganization |
| **Reduction** | Cross-lane operations | `SumOfLanes`, `MinOfLanes`, `ReduceSum` | Aggregation |

Sources: [g3doc/quick_reference.md:424-2000](), [hwy/ops/generic_ops-inl.h:57-115]()

## Vector Operation Patterns

Vector Operation Flow and Dispatch

```mermaid
graph LR
    subgraph "Operation_Flow"
        INPUT["Input Vectors<br/>Vec&lt;D&gt;"]
        OP["Vector Operation<br/>Add, Mul, etc."]
        OUTPUT["Output Vector<br/>Vec&lt;D&gt;"]
        
        INPUT --> OP
        OP --> OUTPUT
    end
    
    subgraph "Tag_Based_Dispatch"
        TAG["Vector Tag<br/>Simd&lt;T, N, kPow2&gt;"]
        FUNC["Function Overload<br/>Add(D d, Vec&lt;D&gt; a, Vec&lt;D&gt; b)"]
        IMPL["Target Implementation<br/>vec_add (PPC)<br/>vadd.vv (RVV)<br/>_mm_add_ps (SSE)"]
        
        TAG --> FUNC
        FUNC --> IMPL
    end
    
    subgraph "Mask_Operations"
        MASK["Mask<br/>Mask&lt;D&gt;"]
        COND["Conditional Op<br/>IfThenElse"]
        RESULT["Masked Result<br/>Vec&lt;D&gt;"]
        
        MASK --> COND
        COND --> RESULT
    end
```

Sources: [hwy/ops/generic_ops-inl.h:40-54](), [hwy/ops/ppc_vsx-inl.h:171-201](), [hwy/ops/shared-inl.h:179-198]()

## Initialization Operations

Vector initialization operations create vectors with specific patterns or values. These form the foundation for most SIMD computations.

### Basic Initialization

| Operation | Description | Implementation Detail |
|-----------|-------------|-----------------------|
| `Zero(d)` | All lanes set to 0 | Uses `vec_splats(0)` on PPC [hwy/ops/ppc_vsx-inl.h:191-197]() |
| `Set(d, value)` | All lanes set to same value | Broadcasts a scalar to all lanes |
| `Iota(d, start)` | Incrementing sequence | Creates a vector `[start, start+1, ...]` |
| `Undefined(d)` | Uninitialized vector | Used for performance when values will be overwritten |

### Advanced Initialization

Special initialization functions include:
- `SignBit(d)`: Returns lanes with the most significant bit set and all other bits zero [hwy/ops/generic_ops-inl.h:76-80]().
- `NaN(d)`: Returns a quiet NaN for floating-point types [hwy/ops/generic_ops-inl.h:83-89]().
- `Inf(d)`: Returns positive infinity [hwy/ops/generic_ops-inl.h:92-99]().
- `MaskedSet(d, m, a)`: Returns a vector where lanes are `a` if mask `m` is true, else 0 [hwy/ops/generic_ops-inl.h:110-113]().

Sources: [hwy/ops/generic_ops-inl.h:76-113](), [hwy/ops/ppc_vsx-inl.h:188-198]()

## Arithmetic Operations

Arithmetic operations form the computational core of SIMD processing. Highway provides both basic and advanced arithmetic operations with consistent semantics across targets.

### Basic Arithmetic

| Operation | Description |
|-----------|-------------|
| `Add(a, b)` | Element-wise addition |
| `Sub(a, b)` | Element-wise subtraction |
| `Mul(a, b)` | Element-wise multiplication |
| `Div(a, b)` | Element-wise division (floating-point only) |
| `Neg(v)` | Element-wise negation |
| `Abs(v)` | Element-wise absolute value |

### Saturated Arithmetic

Highway provides saturated arithmetic for integer types, which clamps results to the representable range instead of wrapping:
- `SaturatedAdd(a, b)`: Addition with saturation.
- `SaturatedSub(a, b)`: Subtraction with saturation.

### Specialized Operations

- `Clamp(v, lo, hi)`: Returns the closest value to `v` within the range `[lo, hi]` [hwy/ops/generic_ops-inl.h:57-60]().
- `MulAdd(a, b, c)`: Fused multiply-add: `(a * b) + c`.
- `AbsDiff(a, b)`: Absolute difference: `|a - b|`.

Sources: [hwy/ops/generic_ops-inl.h:57-60](), [hwy/ops/ppc_vsx-inl.h:132-155]()

## Logical Operations

Logical operations perform bitwise operations on vector elements.

| Operation | Description | Equivalent |
|-----------|-------------|------------|
| `And(a, b)` | Bitwise AND | `a & b` |
| `Or(a, b)` | Bitwise OR | `a | b` |
| `Xor(a, b)` | Bitwise XOR | `a ^ b` |
| `Not(a)` | Bitwise NOT | `~a` |
| `AndNot(a, b)` | AND with NOT | `(~a) & b` |

Sources: [hwy/ops/ppc_vsx-inl.h:147-155](), [g3doc/quick_reference.md:778-800]()

## Memory Operations

Memory operations handle loading and storing vector data. Highway provides both aligned and unaligned operations.

### Alignment and Caching

Highway provides utilities to control memory behavior and caching:
- `Prefetch(p)`: Optionally begins loading the cache line containing `p` to reduce latency [hwy/cache_control.h:97-110]().
- `FlushStream()`: Ensures values written by previous `Stream` calls are visible on the current core [hwy/cache_control.h:89-93]().
- `Pause()`: Hints that the CPU is in a spin loop to reduce power and coherency traffic [hwy/cache_control.h:125-139]().

### Memory Operation Types

| Category | Aligned | Unaligned |
|----------|---------|-----------|
| **Load** | `Load(d, ptr)` | `LoadU(d, ptr)` |
| **Store** | `Store(vec, d, ptr)` | `StoreU(vec, d, ptr)` |

Sources: [hwy/cache_control.h:89-139](), [g3doc/quick_reference.md:100-105]()

## Type Conversion Operations

Type conversion operations handle promotion, demotion, and type casting between different vector element types.

- `BitCast(d, v)`: Reinterprets the bits of vector `v` as type `D` without changing the bit pattern [hwy/ops/ppc_vsx-inl.h:205-212]().
- `ZeroExtendResizeBitCast(d_to, d_from, v)`: Resizes a vector and zero-extends if the destination is larger [hwy/ops/generic_ops-inl.h:178-181]().
- `PromoteTo(d, narrow)`: Widens elements (e.g., 16-bit to 32-bit).
- `DemoteTo(d, wide)`: Narrows elements (e.g., 32-bit to 16-bit).

Sources: [hwy/ops/generic_ops-inl.h:125-181](), [hwy/ops/ppc_vsx-inl.h:205-212]()

## Shuffle and Swizzle Operations

Shuffle operations rearrange vector lanes.

- `CombineShiftRightLanes<kLanes>(d, hi, lo)`: Concatenates `hi` and `lo` and shifts right by `kLanes` [hwy/ops/generic_ops-inl.h:66-71]().
- `InterleaveLower(d, a, b)`: Interleaves the lower halves of vectors `a` and `b`.
- `Reverse2(d, v)`: Reverses pairs of lanes.

Sources: [hwy/ops/generic_ops-inl.h:66-71](), [g3doc/quick_reference.md:1600-1700]()

## Reduction Operations

Reductions combine all lanes of a vector into a single value.

- `SumOfLanes(d, v)`: Sums all lanes and returns a vector with the result in all lanes.
- `MinOfLanes(d, v)`: Finds the minimum across all lanes.
- `MaxOfLanes(d, v)`: Finds the maximum across all lanes.

Sources: [g3doc/quick_reference.md:2000-2100](), [hwy/ops/generic_ops-inl.h:970-1000]()

## Implementation Details

### PPC VSX Implementation
On PowerPC, vectors are represented by the `Vec128` class, which wraps the raw Altivec/VSX `__vector` types [hwy/ops/ppc_vsx-inl.h:122-158](). Masks are handled via `Mask128`, which wraps `__bool` vector types [hwy/ops/ppc_vsx-inl.h:171-176]().

### MSAN Integration
Highway includes support for MemorySanitizer (MSAN) to detect use of uninitialized memory in SIMD code:
- `MaybePoison(ptr, count)`: Informs MSAN that memory is uninitialized [hwy/ops/shared-inl.h:156-163]().
- `MaybeUnpoison(ptr, count)`: Informs MSAN that memory is initialized (useful for working around MSAN limitations in complex SIMD ops) [hwy/ops/shared-inl.h:167-175]().

Sources: [hwy/ops/ppc_vsx-inl.h:122-176](), [hwy/ops/shared-inl.h:156-175]()

---

# Page: Platform-Specific Implementations

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/ops/arm_neon-inl.h](hwy/ops/arm_neon-inl.h)
- [hwy/ops/arm_sve-inl.h](hwy/ops/arm_sve-inl.h)
- [hwy/ops/generic_ops-inl.h](hwy/ops/generic_ops-inl.h)
- [hwy/ops/ppc_vsx-inl.h](hwy/ops/ppc_vsx-inl.h)
- [hwy/ops/rvv-inl.h](hwy/ops/rvv-inl.h)
- [hwy/ops/wasm_128-inl.h](hwy/ops/wasm_128-inl.h)
- [hwy/ops/x86_128-inl.h](hwy/ops/x86_128-inl.h)
- [hwy/ops/x86_256-inl.h](hwy/ops/x86_256-inl.h)

</details>



This document covers Highway's platform-specific SIMD implementations and how the library abstracts vector operations across different CPU architectures. It explains the target system, dispatch mechanism, and the structure of platform-specific code.

For information about the dispatch mechanism and target detection, see [Dispatch Mechanism](#2.2). For details about specific SIMD operations, see [Vector Operations API](#2.3).

## Overview

Highway implements SIMD operations across multiple CPU architectures by defining "targets" - specific instruction set combinations that represent different SIMD capabilities. Each target maps to platform-specific implementation files that provide the same unified API using native intrinsics for that architecture.

The library supports the following major architectures:
- **x86/x64**: SSE2, SSSE3, SSE4, AVX2, AVX-512, and AVX10 variants.
- **ARM**: NEON (with/without AES), SVE, SVE2.
- **RISC-V**: RVV (RISC-V Vector extension).
- **PowerPC**: VSX (Power8/9/10).
- **IBM Z**: Z14, Z15.
- **WebAssembly**: WASM SIMD, WASM_EMU256.
- **Fallback**: EMU128, SCALAR.

## Target Architecture

The following diagram illustrates the hierarchy of targets within major architecture families.

### Target Hierarchy and Feature Inheritance
```mermaid
graph TB
    subgraph "Target Hierarchy"
        subgraph "x86 Targets"
            SSE2["HWY_SSE2<br/>sse2"]
            SSSE3["HWY_SSSE3<br/>sse2,ssse3"]  
            SSE4["HWY_SSE4<br/>+sse4.1,sse4.2,aes,pclmul"]
            AVX2["HWY_AVX2<br/>+avx,avx2,bmi,bmi2,fma"]
            AVX3["HWY_AVX3<br/>+avx512f,avx512cd,avx512vl,avx512dq,avx512bw"]
            AVX3_DL["HWY_AVX3_DL<br/>+vpclmulqdq,avx512vbmi,avx512vbmi2,vaes,avx512vnni"]
            AVX3_ZEN4["HWY_AVX3_ZEN4<br/>+avx512bf16"]
            AVX10_2["HWY_AVX10_2<br/>+avx10.2 ops"]
        end
        
        subgraph "ARM Targets"
            NEON_NO_AES["HWY_NEON_WITHOUT_AES"]
            NEON["HWY_NEON<br/>+AES support"]
            NEON_BF16["HWY_NEON_BF16<br/>+fp16/dot/bf16"]
            SVE["HWY_SVE<br/>Scalable Vector Extension"]
            SVE2["HWY_SVE2<br/>SVE2 instructions"]
            SVE2_128["HWY_SVE2_128<br/>Specialized for 128-bit"]
        end
        
        subgraph "Other Architectures"
            RVV["HWY_RVV<br/>RISC-V Vector"]
            PPC8["HWY_PPC8<br/>Power8 VSX"]
            PPC9["HWY_PPC9<br/>Power9 VSX"]
            PPC10["HWY_PPC10<br/>Power10 VSX"]
            WASM["HWY_WASM<br/>WebAssembly SIMD"]
            WASM_EMU256["HWY_WASM_EMU256<br/>Emulated 256-bit"]
        end
        
        subgraph "Fallbacks"
            EMU128["HWY_EMU128<br/>Emulated 128-bit vectors"]
            SCALAR["HWY_SCALAR<br/>Single-lane fallback"]
        end
    end
    
    SSE2 --> SSSE3
    SSSE3 --> SSE4  
    SSE4 --> AVX2
    AVX2 --> AVX3
    AVX3 --> AVX3_DL
    AVX3_DL --> AVX3_ZEN4
    AVX3_ZEN4 --> AVX10_2
    
    NEON_NO_AES --> NEON
    NEON --> NEON_BF16
    SVE --> SVE2
    
    PPC8 --> PPC9
    PPC9 --> PPC10
```

Sources: [hwy/ops/x86_128-inl.h:34-41](), [hwy/ops/x86_256-inl.h:50-76](), [hwy/ops/arm_sve-inl.h:31-35](), [hwy/ops/ppc_vsx-inl.h:50-68]()

## Implementation File Structure

Each target is implemented through specific header files in the `hwy/ops/` directory. These files provide platform-specific intrinsic implementations behind Highway's unified API.

### Target to Code Entity Mapping
```mermaid
graph LR
    subgraph "Target to Implementation Mapping"
        subgraph "x86 Targets"
            X86_128[HWY_SSSE3/HWY_SSE4] --> X86_128_FILE["hwy/ops/x86_128-inl.h"]
            X86_256[HWY_AVX2] --> X86_256_FILE["hwy/ops/x86_256-inl.h"] 
            X86_512[HWY_AVX3*] --> X86_512_FILE["hwy/ops/x86_512-inl.h"]
        end
        
        subgraph "ARM Targets"
            ARM_NEON[HWY_NEON*] --> ARM_NEON_FILE["hwy/ops/arm_neon-inl.h"]
            ARM_SVE[HWY_SVE*] --> ARM_SVE_FILE["hwy/ops/arm_sve-inl.h"]
        end
        
        subgraph "Other Platforms"
            RVV_TARGET[HWY_RVV] --> RVV_FILE["hwy/ops/rvv-inl.h"]
            PPC_TARGET[HWY_PPC*] --> PPC_FILE["hwy/ops/ppc_vsx-inl.h"]
            WASM_TARGET[HWY_WASM*] --> WASM_FILE["hwy/ops/wasm_128-inl.h"]
        end
        
        subgraph "Shared Components"
            GENERIC[All Targets] --> GENERIC_FILE["hwy/ops/generic_ops-inl.h"]
            SHARED[All Targets] --> SHARED_FILE["hwy/ops/shared-inl.h"]
        end
    end
```

Sources: [hwy/ops/x86_128-inl.h:43](), [hwy/ops/x86_256-inl.h:82-84](), [hwy/ops/arm_neon-inl.h:25](), [hwy/ops/arm_sve-inl.h:22](), [hwy/ops/rvv-inl.h:34](), [hwy/ops/ppc_vsx-inl.h:43](), [hwy/ops/wasm_128-inl.h:22](), [hwy/ops/generic_ops-inl.h:19-25]()

## x86 Implementation

The x86 implementations are split across three main files based on vector width.
- `x86_128-inl.h`: Implements `Vec128` using SSE2 through SSE4 intrinsics. It defines `Raw128` structures to map Highway types to `__m128i`, `__m128`, and `__m128d` [hwy/ops/x86_128-inl.h:82-101]().
- `x86_256-inl.h`: Implements `Vec256` using AVX2. It handles `__m256i`, `__m256`, and `__m256d` [hwy/ops/x86_256-inl.h:91-109]().
- `x86_512-inl.h`: Implements `Vec512` using AVX-512.

These files also handle the transition to AVX-512 masking (opmask registers `__mmask8` to `__mmask64`) when the target is `HWY_AVX3` or higher [hwy/ops/x86_128-inl.h:152-176]().

For details, see [x86 Implementation](#3.1).

## ARM Implementation

The ARM implementation covers both fixed-size NEON vectors and scalable SVE vectors.
- **NEON**: Uses `Vec128` and extensive macros like `HWY_NEON_DEF_FUNCTION` to wrap `arm_neon.h` intrinsics for various lane sizes [hwy/ops/arm_neon-inl.h:79-143]().
- **SVE**: Supports scalable vectors where the length is not known at compile time. It uses `svptrue_b*` for predicates and `svld1_*` for loads [hwy/ops/arm_sve-inl.h:17-20]().

For details, see [ARM Implementation](#3.2).

## RISC-V and Other Architectures

- **RISC-V (RVV)**: Implements scalable vectors using the RISC-V Vector extension. It uses a `kPow2` parameter in the `Simd` tag to determine the `LMUL` (Vector Length Multiplier), allowing vectors to span multiple registers [hwy/ops/rvv-inl.h:55-61]().
- **PowerPC (VSX)**: Implements 128-bit vectors using Altivec/VSX intrinsics. It defines `Raw128` to map to `__vector` types [hwy/ops/ppc_vsx-inl.h:89-120]().
- **WebAssembly**: Implements 128-bit SIMD using `wasm_simd128.h`. It also supports an emulated 256-bit target (`HWY_WASM_EMU256`) [hwy/ops/wasm_128-inl.h:19-54]().

For details, see [RISC-V and Other Architectures](#3.3).

## Fallback Implementations

When native SIMD is unavailable, Highway provides fallback targets:
- `HWY_SCALAR`: Implements a single-lane "vector" (`Vec1`).
- `HWY_EMU128`: Provides a 128-bit vector implementation using raw arrays, ensuring code remains portable even on non-SIMD platforms.
- **Generic Synthesis**: Many complex operations are synthesized in `generic_ops-inl.h` using more basic primitives. For example, `Clamp` is implemented using `Min` and `Max` [hwy/ops/generic_ops-inl.h:57-60]().

For details, see [Fallback Implementations](#3.4).

Sources: [hwy/ops/x86_128-inl.h](), [hwy/ops/x86_256-inl.h](), [hwy/ops/arm_neon-inl.h](), [hwy/ops/arm_sve-inl.h](), [hwy/ops/rvv-inl.h](), [hwy/ops/ppc_vsx-inl.h](), [hwy/ops/wasm_128-inl.h](), [hwy/ops/generic_ops-inl.h]()

---

# Page: x86 Implementation

# x86 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/ops/x86_128-inl.h](hwy/ops/x86_128-inl.h)
- [hwy/ops/x86_256-inl.h](hwy/ops/x86_256-inl.h)
- [hwy/ops/x86_512-inl.h](hwy/ops/x86_512-inl.h)
- [hwy/ops/x86_avx3-inl.h](hwy/ops/x86_avx3-inl.h)

</details>



This document covers Highway's x86/x64 SIMD implementations, including support for SSE2, SSSE3, SSE4, AVX2, and AVX-512 instruction sets. It explains how Highway provides a unified interface across different x86 vector widths (128-bit, 256-bit, and 512-bit) and instruction set levels while maintaining high performance.

For information about dispatch mechanisms that select between these implementations, see [Dispatch Mechanism](#2.2). For other architecture implementations, see [ARM Implementation](#3.2) and [RISC-V and Other Architectures](#3.3).

## Target Selection and Instruction Sets

Highway's x86 implementation uses a hierarchical target system where each target corresponds to a specific instruction set level and vector width combination.

```mermaid
graph TB
    subgraph "x86 Target Hierarchy"
        SSE2["HWY_SSE2<br/>128-bit vectors<br/>SSE2 instructions"]
        SSSE3["HWY_SSSE3<br/>128-bit vectors<br/>SSSE3 instructions"]
        SSE4["HWY_SSE4<br/>128-bit vectors<br/>SSE4.1/4.2 instructions"]
        AVX2["HWY_AVX2<br/>256-bit vectors<br/>AVX2 instructions"]
        AVX3["HWY_AVX3<br/>512-bit vectors<br/>AVX-512 instructions"]
        AVX3_DL["HWY_AVX3_DL<br/>512-bit vectors<br/>AVX-512 + VBMI/VPOPCNT"]
        AVX10_2["HWY_AVX10_2<br/>AVX10.2 instructions"]
    end
    
    subgraph "Implementation Files"
        X86_128["hwy/ops/x86_128-inl.h<br/>Vec128 class"]
        X86_256["hwy/ops/x86_256-inl.h<br/>Vec256 class"]
        X86_512["hwy/ops/x86_512-inl.h<br/>Vec512 class"]
        X86_AVX3["hwy/ops/x86_avx3-inl.h<br/>AVX3/AVX10 specific"]
    end
    
    SSE2 --> X86_128
    SSSE3 --> X86_128  
    SSE4 --> X86_128
    AVX2 --> X86_256
    AVX3 --> X86_512
    AVX3_DL --> X86_512
    AVX10_2 --> X86_AVX3
    X86_512 --> X86_AVX3
```

The target selection uses compile-time constants defined by `HWY_TARGET` to enable appropriate instruction sets. Higher-numbered targets include capabilities of lower-numbered ones. AVX-512 targets are handled by `x86_512-inl.h` and `x86_avx3-inl.h`.

Sources: [hwy/ops/x86_128-inl.h:34-41](), [hwy/ops/x86_256-inl.h:50-76](), [hwy/ops/x86_512-inl.h:16-20](), [hwy/ops/x86_avx3-inl.h:18-23]()

## Vector Types and Raw Types

Highway's x86 implementation uses a two-level type system: high-level vector classes (`Vec128`, `Vec256`, `Vec512`) that provide the unified API, and low-level raw types that map directly to compiler intrinsic types.

```mermaid
graph TB
    subgraph "Vector Class Mapping"
        Vec128["Vec128&lt;T, N&gt;"]
        Vec256["Vec256&lt;T&gt;"]
        Vec512["Vec512&lt;T&gt;"]
        
        Raw128["detail::Raw128&lt;T&gt;::type"]
        Raw256["detail::Raw256&lt;T&gt;::type"]
        Raw512["detail::Raw512&lt;T&gt;::type"]
        
        M128["__m128i / __m128 / __m128d"]
        M256["__m256i / __m256 / __m256d"]
        M512["__m512i / __m512 / __m512d"]
    end
    
    Vec128 -- "stores" --> Raw128
    Vec256 -- "stores" --> Raw256
    Vec512 -- "stores" --> Raw512
    
    Raw128 --> M128
    Raw256 --> M256
    Raw512 --> M512
```

The `Vec` classes store their data in a `raw` member of the appropriate intrinsic type. Template specialization in `Raw128`, `Raw256`, and `Raw512` structs maps element types to the correct intrinsic types (e.g., `__m512h` for `float16_t` if supported).

Sources: [hwy/ops/x86_128-inl.h:82-101](), [hwy/ops/x86_128-inl.h:138-138](), [hwy/ops/x86_256-inl.h:91-110](), [hwy/ops/x86_256-inl.h:147-147](), [hwy/ops/x86_512-inl.h:92-110](), [hwy/ops/x86_512-inl.h:168-168]()

## Mask Representation

Highway uses different mask representations depending on the target instruction set. AVX-512 and AVX10 targets use dedicated opmask registers, while earlier targets use vector registers.

### AVX-512 Mask Types

```mermaid
graph LR
    subgraph "AVX-512 Masks (HWY_TARGET <= HWY_AVX3)"
        Mask128["Mask128&lt;T, N&gt;"]
        Mask256["Mask256&lt;T&gt;"]
        Mask512["Mask512&lt;T&gt;"]
        
        RawM128["detail::RawMask128T&lt;sz&gt;::type"]
        RawM256["detail::RawMask256T&lt;sz&gt;::type"]
        RawM512["detail::RawMask512&lt;sz&gt;::type"]
        
        mmask8["__mmask8"]
        mmask16["__mmask16"]
        mmask32["__mmask32"]
        mmask64["__mmask64"]
    end
    
    Mask128 --> RawM128
    Mask256 --> RawM256
    Mask512 --> RawM512
    
    RawM128 --> mmask8
    RawM128 --> mmask16
    
    RawM256 --> mmask8
    RawM256 --> mmask16
    RawM256 --> mmask32
    
    RawM512 --> mmask8
    RawM512 --> mmask16
    RawM512 --> mmask32
    RawM512 --> mmask64
```

AVX-512 masks use dedicated mask registers (`__mmask8` to `__mmask64`) with one bit per element. Pre-AVX-512 masks (`HWY_TARGET > HWY_AVX3`) use the same raw vector type as the data, where lanes are either all-ones or all-zeros.

Sources: [hwy/ops/x86_128-inl.h:152-184](), [hwy/ops/x86_256-inl.h:152-184](), [hwy/ops/x86_512-inl.h:111-130](), [hwy/ops/x86_512-inl.h:172-180]()

## Core Operations Implementation

### Ternary Logic and VBMI

On AVX-512 targets, Highway leverages `_mm512_ternarylogic_epi32` (VPTERNLOG) to implement complex logical operations. It also uses VBMI/VBMI2 instructions for efficient byte-level permutations and compression when `HWY_AVX3_DL` is available.

| Operation | AVX-512/AVX10 | AVX2 / SSE |
|-----------|---------------|------------|
| `Not` | `_mm512_ternarylogic_epi32` (0x55) | `Xor` with all-ones |
| `Compress` | `_mm512_maskz_compress_epi8` (VBMI2) | Emulated via generic ops |
| `ShiftLeft` (u8) | `detail::GaloisAffine` (GFNI) | Emulated |

Sources: [hwy/ops/x86_avx3-inl.h:43-51](), [hwy/ops/x86_avx3-inl.h:127-140](), [hwy/ops/x86_512-inl.h:189-198]()

### Memory Operations

Highway provides aligned and unaligned load/store operations mapping to target-specific intrinsics. For AVX-512, it includes masked loads and stores.

| Operation | 128-bit | 256-bit | 512-bit |
|-----------|---------|---------|---------|
| `Load` | `_mm_loadu_si128` | `_mm256_loadu_si256` | `_mm512_loadu_si512` |
| `Store` | `_mm_storeu_si128` | `_mm256_storeu_si256` | `_mm512_storeu_si512` |
| `BlendedStore` | `_mm_mask_storeu_epi32` | `_mm256_mask_storeu_epi32` | `_mm512_mask_storeu_epi32` |

Sources: [hwy/ops/x86_128-inl.h:217-237](), [hwy/ops/x86_256-inl.h:210-233](), [hwy/ops/x86_512-inl.h:350-375]()

## AVX10 and Zen4/SPR Optimizations

Highway includes specific optimizations for modern x86 microarchitectures. For example, `HWY_X86_SLOW_COMPRESS_STORE` is defined for `HWY_AVX3_ZEN4` and `HWY_AVX3_SPR` because native masked compress stores can be slower than manual compression followed by a store on these platforms.

```cpp
#if HWY_TARGET == HWY_AVX3_ZEN4 || HWY_TARGET == HWY_AVX3_SPR
#define HWY_X86_SLOW_COMPRESS_STORE 1
#else
#define HWY_X86_SLOW_COMPRESS_STORE 0
#endif
```

Sources: [hwy/ops/x86_avx3-inl.h:108-113](), [hwy/ops/x86_avx3-inl.h:159-176]()

## Conditional Compilation and Feature Detection

Highway uses macros to detect compiler support for specific x86 extensions like AVX10.2 or AVX512-BF16.

| Macro | Condition |
|-------|-----------|
| `HWY_X86_HAVE_AVX10_2_OPS` | GCC >= 15.01 or Clang >= 20.0 |
| `HWY_AVX3_HAVE_F32_TO_BF16C` | GCC >= 10, Clang >= 9, and BF16 enabled |
| `HWY_X86_GCC_INLINE_ASM_VEC_CONSTRAINT` | "v" for AVX-512, "x" for SSE |

Sources: [hwy/ops/x86_128-inl.h:57-80]()

---

# Page: ARM Implementation

# ARM Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/ops/arm_neon-inl.h](hwy/ops/arm_neon-inl.h)
- [hwy/ops/arm_sve-inl.h](hwy/ops/arm_sve-inl.h)
- [hwy/ops/rvv-inl.h](hwy/ops/rvv-inl.h)
- [hwy/ops/wasm_128-inl.h](hwy/ops/wasm_128-inl.h)

</details>



This document explains Highway's ARM SIMD implementation, focusing on both the NEON and SVE instruction set support. It covers the vector data structures, operation mappings, and ARM-specific optimizations used to provide portable SIMD functionality across ARM processors.

For x86 implementations, see [x86 Implementation](#3.1). For RISC-V and other architecture implementations, see [RISC-V and Other Architectures](#3.3).

## Overview

Highway's ARM implementation targets two primary instruction sets:
- **NEON**: Available on ARMv7 and AArch64. It provides fixed-width 64-bit and 128-bit vector operations. [hwy/ops/arm_neon-inl.h:18-22]()
- **SVE/SVE2**: Scalable Vector Extensions where vector length is not known at compile time but is always a power of two. [hwy/ops/arm_sve-inl.h:17-28]()

The implementation provides a unified interface that abstracts underlying intrinsics while maintaining high performance through direct instruction mapping and macro-based dispatch.

Sources: [hwy/ops/arm_neon-inl.h:1-30](), [hwy/ops/arm_sve-inl.h:1-35]()

## NEON Vector Architecture

### Core Vector Classes

Highway's NEON implementation uses template-based vector classes that map directly to NEON register types. The `Vec128` class is the primary container for both 128-bit and sub-128-bit vectors.

```mermaid
graph TD
    Vec128["Vec128&lt;T, N&gt;<br/>hwy/ops/arm_neon-inl.h"] --> Raw128["detail::Raw128&lt;T&gt;::type<br/>Register Mapping"]
    Vec128 --> Mask128["Mask128&lt;T, N&gt;<br/>Boolean Predicates"]
    
    Raw128 --> uint8x16_t["uint8x16_t"]
    Raw128 --> int16x8_t["int16x8_t"]
    Raw128 --> float32x4_t["float32x4_t"]
    
    subgraph "Aliases"
        Vec64["Vec64&lt;T&gt;"]
        Vec32["Vec32&lt;T&gt;"]
    end
    
    Vec128 -.-> Vec64
    Vec128 -.-> Vec32
```

The `Raw128` struct handles the mapping from C++ types to NEON intrinsic types. For example, `float` maps to `float32x4_t` [hwy/ops/arm_neon-inl.h:648-650](), while integer types map to their corresponding `uint*` or `int*` variants [hwy/ops/arm_neon-inl.h:608-645]().

Sources: [hwy/ops/arm_neon-inl.h:608-700](), [hwy/ops/arm_neon-inl.h:806-883]()

### Tuple Types for Interleaved Operations

NEON supports interleaved load/store operations (e.g., RGB pixel data) through tuple types. Highway wraps these in `Tuple` structures:

| Highway Class | NEON Underlying Type | Capacity |
|---|---|---|
| `Tuple2<T, N>` | `type##x##size##x2_t` | 2 Vectors |
| `Tuple3<T, N>` | `type##x##size##x3_t` | 3 Vectors |
| `Tuple4<T, N>` | `type##x##size##x4_t` | 4 Vectors |

Sources: [hwy/ops/arm_neon-inl.h:348-605]()

## SVE Implementation (Scalable Vectors)

Scalable Vector Extension (SVE) implementation differs from NEON as the number of lanes (`N`) is not a compile-time constant. Highway uses the `sv` prefix intrinsics and scalable types like `svuint32_t`.

### SVE Type Dispatch

SVE uses X-macros to generate overloads for all scalable types.

```mermaid
graph LR
    subgraph "SVE Type System"
        svuint8_t["svuint8_t"]
        svint16_t["svint16_t"]
        svfloat32_t["svfloat32_t"]
    end

    subgraph "Highway Dispatch"
        HWY_SVE_FOREACH["HWY_SVE_FOREACH(X_MACRO, NAME, OP)"]
        DFromV["DFromV&lt;V&gt;<br/>Get Descriptor from Vector"]
    end

    HWY_SVE_FOREACH --> svuint8_t
    HWY_SVE_FOREACH --> svint16_t
    HWY_SVE_FOREACH --> svfloat32_t
```

SVE vectors in Highway are identified by their `sv` intrinsic types, and the `DFromV` helper allows retrieving the SIMD descriptor (tag) from a vector instance. [hwy/ops/arm_sve-inl.h:60-63]()

Sources: [hwy/ops/arm_sve-inl.h:73-182](), [hwy/ops/arm_sve-inl.h:203-240]()

## Operation Implementation Strategy

### Macro-Based Code Generation (NEON)

Highway uses a multi-level macro system to define operations like `Add`, `Sub`, and `Mul` across all NEON types to reduce boilerplate.

- `HWY_NEON_DEF_FUNCTION`: Defines a single function mapping a Highway op to a NEON intrinsic. [hwy/ops/arm_neon-inl.h:79-86]()
- `HWY_NEON_EVAL`: Delays macro expansion to handle intrinsic names that are themselves macros. [hwy/ops/arm_neon-inl.h:73-74]()
- Type-specific group macros (e.g., `HWY_NEON_DEF_FUNCTION_UINT_8`) define the op for all possible widths of a base type. [hwy/ops/arm_neon-inl.h:94-99]()

Sources: [hwy/ops/arm_neon-inl.h:42-144]()

### Predicated Operations (SVE)

Unlike NEON, SVE operations are typically predicated using a mask (governed by `svbool_t`). Highway's SVE implementation handles this by:
1. Using `svptrue` to generate an all-true predicate for unmasked ops.
2. Mapping Highway `Mask` types to `svbool_t`.

Sources: [hwy/ops/arm_sve-inl.h:320-350]()

## ARM Architecture Compatibility

### ARMv7 Emulation Layer

AArch64 introduced several instructions that are not present in ARMv7. Highway provides emulation for these to maintain a consistent API:

- **UZP/ZIP Emulation**: `vuzp1q_u8` and similar are emulated on ARMv7 using the `vuzp` intrinsic which returns a struct of two vectors. [hwy/ops/arm_neon-inl.h:286-310]()
- **64-bit Negation**: On ARMv7, 64-bit negation is emulated by subtracting from zero. [hwy/ops/arm_neon-inl.h:2176-2182]()

Sources: [hwy/ops/arm_neon-inl.h:286-343](), [hwy/ops/arm_neon-inl.h:2176-2190]()

### Feature Detection

The implementation uses specific feature flags to enable hardware-accelerated paths:
- `HWY_NEON_HAVE_BFLOAT16`: Enables native `bf16` support. [hwy/ops/arm_neon-inl.h:146-154]()
- `HWY_SVE_HAVE_2`: Detects SVE2 targets for advanced string and crypto ops. [hwy/ops/arm_sve-inl.h:31-35]()

Sources: [hwy/ops/arm_neon-inl.h:177-197](), [hwy/ops/arm_sve-inl.h:39-55]()

## Memory Operations

### Load and Store

Highway maps its memory API to NEON `vld` and `vst` instructions.

| Highway Operation | NEON Intrinsic | SVE Intrinsic |
|---|---|---|
| `Load` | `vld1q_*` | `svld1_*` |
| `Store` | `vst1q_*` | `svst1_*` |
| `LoadInterleaved2` | `vld2q_*` | `svld2_*` |
| `StoreInterleaved4` | `vst4q_*` | `svst4_*` |

Sources: [hwy/ops/arm_neon-inl.h:1555-1632](), [hwy/ops/arm_sve-inl.h:1100-1150]()

### BitCast and Type Conversion

Highway provides zero-overhead bitcasting between types of the same width. In NEON, this is often a no-op or uses `vreinterpret`. [hwy/ops/arm_neon-inl.h:1053-1120]()

In SVE, `BitCast` is implemented via `svreinterpret` intrinsics generated through macros. [hwy/ops/arm_sve-inl.h:400-450]()

Sources: [hwy/ops/arm_neon-inl.h:1053-1120](), [hwy/ops/arm_sve-inl.h:380-450]()

---

# Page: RISC-V and Other Architectures

# RISC-V and Other Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/ops/arm_sve-inl.h](hwy/ops/arm_sve-inl.h)
- [hwy/ops/generic_ops-inl.h](hwy/ops/generic_ops-inl.h)
- [hwy/ops/loongarch_lasx-inl.h](hwy/ops/loongarch_lasx-inl.h)
- [hwy/ops/loongarch_lsx-inl.h](hwy/ops/loongarch_lsx-inl.h)
- [hwy/ops/ppc_vsx-inl.h](hwy/ops/ppc_vsx-inl.h)
- [hwy/ops/rvv-inl.h](hwy/ops/rvv-inl.h)

</details>



This document covers Highway's SIMD implementations for RISC-V and other non-mainstream architectures, including PowerPC, IBM Z systems, LoongArch, and WebAssembly. These implementations provide portable SIMD acceleration across diverse computing platforms by mapping Highway's generic API to architecture-specific intrinsics and features like RISC-V's variable-length vectors.

## RISC-V Vector Extension (RVV)

Highway's RISC-V implementation leverages the RISC-V Vector (RVV) extension, which provides variable-length SIMD operations. Unlike fixed-width SIMD architectures, RVV allows vectors to adapt to the underlying hardware's vector length at runtime.

### RVV Architecture Mapping

```mermaid
graph TB
    subgraph "RISC-V Vector Implementation [hwy/ops/rvv-inl.h]"
        HWY_RVV["HWY_RVV Target"]
        
        subgraph "Vector Configuration Entities"
            VLEN["vsetvl / vsetvlmax"]
            LMUL["LMUL (Length Multiplier)"]
            SEW["SEW (Element Width)"]
            MLenFromD["MLenFromD (Mask Divisor)"]
        end
        
        subgraph "Code Entities: Types"
            RVV_VECTORS["vuint8m1_t, vfloat32m2_t, etc."]
            RVV_MASKS["vbool8_t, vbool16_t, etc."]
            SIMD_TAG["Simd<T, N, kPow2>"]
            ADJUST_TAG["AdjustSimdTagToMinVecPow2"]
        end
        
        subgraph "Code Entities: Ops"
            ARITHMETIC["__riscv_vadd_vv, __riscv_vfmul_vv"]
            MEMORY["__riscv_vle_v, __riscv_vse_v"]
            REDUCE["__riscv_vfredusum_vs"]
        end
    end
    
    HWY_RVV --> VLEN
    VLEN --> LMUL
    LMUL --> SEW
    SEW --> MLenFromD
    
    MLenFromD --> SIMD_TAG
    SIMD_TAG --> ADJUST_TAG
    ADJUST_TAG --> RVV_VECTORS
    RVV_VECTORS --> RVV_MASKS
    
    RVV_MASKS --> ARITHMETIC
    ARITHMETIC --> MEMORY
    MEMORY --> REDUCE
```

### Vector Length and LMUL Configuration
RVV uses LMUL (Length Multiplier) to control register grouping. Highway supports LMUL values from 1/8 to 8, allowing vectors to use multiple registers for increased throughput. The implementation uses `MLenFromD` to calculate the mask register divisor based on the type bits and LMUL [hwy/ops/rvv-inl.h:55-61]().

Key RVV implementation features:
- **Fractional LMUL**: Supports values like `mf8` (1/8) for narrow vectors [hwy/ops/rvv-inl.h:118-123]().
- **Tag Adjustment**: `AdjustSimdTagToMinVecPow2` ensures the SIMD tag respects the minimum vector power of 2 for the architecture [hwy/ops/rvv-inl.h:68-80]().
- **Dynamic Dispatch Workaround**: For Clang 20, Highway includes specific logic to ensure all `vsetvl` macros are defined even when the baseline is SCALAR [hwy/ops/rvv-inl.h:24-30]().

Sources: [hwy/ops/rvv-inl.h:16-32](), [hwy/ops/rvv-inl.h:55-85](), [hwy/ops/rvv-inl.h:117-161]()

## PowerPC VSX and IBM Z (S390X)

Highway provides 128-bit vector support for PowerPC via VSX (Vector Scalar eXtension) and for IBM Z (Z14/Z15) using the same core implementation file, as both utilize similar 128-bit vector logic.

### VSX and Z Implementation Structure

```mermaid
graph TB
    subgraph "PPC/Z14 Implementation [hwy/ops/ppc_vsx-inl.h]"
        subgraph "Target Detection"
            HWY_PPC9["HWY_PPC_HAVE_9"]
            HWY_PPC10["HWY_PPC_HAVE_10"]
            HWY_Z14["HWY_S390X_HAVE_Z14"]
            HWY_Z15["HWY_S390X_HAVE_Z15"]
        end

        subgraph "Code Entities: Data Types"
            RAW128["detail::Raw128<T>"]
            VEC128["Vec128<T, N>"]
            MASK128["Mask128<T, N>"]
        end

        subgraph "Intrinsics Mapping"
            ALTIVEC["<altivec.h>"]
            VECINTRIN["<vecintrin.h> (S390X)"]
            V_ZERO["vec_splats(0)"]
        end
    end

    HWY_Z14 --> VECINTRIN
    HWY_PPC9 --> ALTIVEC
    
    RAW128 --> VEC128
    VEC128 --> MASK128
    
    MASK128 --> V_ZERO
    V_ZERO --> Zero["Zero(D d)"]
```

The `Raw128` struct is the core abstraction, mapping C++ types to `__vector` types (e.g., `__vector signed int`) [hwy/ops/ppc_vsx-inl.h:89-111](). It also defines `AlignedRawVec` and `UnalignedRawVec` with appropriate attributes for compiler-optimized memory access [hwy/ops/ppc_vsx-inl.h:95-98]().

Sources: [hwy/ops/ppc_vsx-inl.h:19-37](), [hwy/ops/ppc_vsx-inl.h:73-120](), [hwy/ops/ppc_vsx-inl.h:189-197]()

## LoongArch Implementation (LSX/LASX)

Highway supports Loongson's 128-bit LSX and 256-bit LASX instruction sets.

- **LSX (128-bit)**: Defined in `hwy/ops/loongarch_lsx-inl.h`. It uses `__m128i`, `__m128`, and `__m128d` as raw types [hwy/ops/loongarch_lsx-inl.h:51-63]().
- **LASX (256-bit)**: Defined in `hwy/ops/loongarch_lasx-inl.h`, extending LSX logic to 256-bit vectors using `__m256i`, `__m256`, and `__m256d` [hwy/ops/loongarch_lasx-inl.h:45-56]().

Both implementations use `HWY_PUSH_ATTRIBUTES` to enable the specific instruction sets for runtime dispatch even if the baseline compiler flags do not include them [hwy/ops/loongarch_lsx-inl.h:29-35](), [hwy/ops/loongarch_lasx-inl.h:29-35]().

Sources: [hwy/ops/loongarch_lsx-inl.h:18-38](), [hwy/ops/loongarch_lsx-inl.h:66-102](), [hwy/ops/loongarch_lasx-inl.h:15-38](), [hwy/ops/loongarch_lasx-inl.h:60-96]()

## Generic Operations Layer

Highway provides a synthesis layer in `hwy/ops/generic_ops-inl.h` that defines target-independent functions. These functions are used when a specific architecture does not provide a native optimized version.

### Generic Synthesis Flow

| Function | Logic / Implementation |
| :--- | :--- |
| `Clamp(v, lo, hi)` | `Min(Max(lo, v), hi)` [hwy/ops/generic_ops-inl.h:58-60]() |
| `SignBit(d)` | BitCast of `SignMask<T>` [hwy/ops/generic_ops-inl.h:77-80]() |
| `NaN(d)` | BitCast of `LimitsMax` for signed integers [hwy/ops/generic_ops-inl.h:84-89]() |
| `Inf(d)` | Derived from `MaxExponentTimes2` [hwy/ops/generic_ops-inl.h:93-99]() |
| `MaskedSet(d, m, a)` | `IfThenElseZero(m, Set(d, a))` [hwy/ops/generic_ops-inl.h:112-114]() |

### ZeroExtendResizeBitCast
This critical helper handles resizing vectors (e.g., from 128-bit to 256-bit) while zero-extending.
- **Scalable Targets**: Uses `FirstN` to mask and zero the upper bytes that were not present in the source [hwy/ops/generic_ops-inl.h:126-135]().
- **Fixed Targets**: Uses `ZeroExtendVector` if the size doubles, or a combination of `FirstN` and `ResizeBitCast` for larger jumps [hwy/ops/generic_ops-inl.h:149-172]().

Sources: [hwy/ops/generic_ops-inl.h:39-54](), [hwy/ops/generic_ops-inl.h:105-114](), [hwy/ops/generic_ops-inl.h:124-181]()

## Comparison of Architecture Capabilities

| Feature | RISC-V (RVV) | PowerPC (VSX) | LoongArch (LASX) | Generic Layer |
| :--- | :--- | :--- | :--- | :--- |
| **Vector Width** | Scalable (VLEN) | 128-bit | 256-bit | N/A |
| **Predication** | Native Masking | Emulated/Limited | Limited | IfThenElse |
| **LMUL Support** | Yes (1/8 to 8) | No | No | No |
| **Header File** | `rvv-inl.h` | `ppc_vsx-inl.h` | `loongarch_lasx-inl.h` | `generic_ops-inl.h` |

Sources: [hwy/ops/rvv-inl.h:16-20](), [hwy/ops/ppc_vsx-inl.h:16-18](), [hwy/ops/loongarch_lasx-inl.h:15-18](), [hwy/ops/generic_ops-inl.h:19-23]()

---

# Page: Fallback Implementations

# Fallback Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/ops/emu128-inl.h](hwy/ops/emu128-inl.h)
- [hwy/ops/scalar-inl.h](hwy/ops/scalar-inl.h)
- [hwy/ops/wasm_256-inl.h](hwy/ops/wasm_256-inl.h)

</details>



This page describes Highway's fallback implementations that provide SIMD functionality when native hardware acceleration is unavailable. These implementations ensure Highway code can run on any platform, providing functional compatibility even without specialized vector instructions.

For information about native SIMD implementations, see [x86 Implementation](#3.1), [ARM Implementation](#3.2), and [RISC-V and Other Architectures](#3.3). For details on target selection and dispatch mechanisms, see [2.2 Dispatch Mechanism]().

## Overview

Highway provides three primary fallback or composition implementations that guarantee universal compatibility and experimental expansion:

```mermaid
graph TD
    subgraph "Application Layer"
        APP["User SIMD Code"]
    end
    
    subgraph "Highway API Layer"
        API["Vector Operations API"]
    end
    
    subgraph "Target Selection"
        DETECT["Target Detection"]
    end
    
    subgraph "Native Implementations"
        X86["x86 SSE/AVX"]
        ARM["ARM NEON/SVE"]
        RVV["RISC-V Vector"]
        OTHER["PowerPC, WASM"]
    end
    
    subgraph "Fallback & Composition"
        WASM256["WASM_256<br/>Experimental Composition"]
        EMU128["HWY_EMU128<br/>Emulated 128-bit"]
        SCALAR["HWY_SCALAR<br/>Single Element"]
    end
    
    APP --> API
    API --> DETECT
    DETECT --> X86
    DETECT --> ARM
    DETECT --> RVV
    DETECT --> OTHER
    DETECT --> WASM256
    DETECT --> EMU128
    DETECT --> SCALAR
    
    style EMU128 fill:#fff3e0
    style SCALAR fill:#fff3e0
    style WASM256 fill:#fff3e0
```

*   **Scalar Implementation**: Operates on single elements, serving as the ultimate fallback.
*   **Emulated 128-bit Implementation**: Provides full 128-bit vector functionality using array-based storage and loops.
*   **WASM 256-bit Composition**: An experimental target that composes 256-bit vectors using two 128-bit WASM SIMD vectors.

Sources: [hwy/ops/scalar-inl.h:16-32](), [hwy/ops/emu128-inl.h:16-32](), [hwy/ops/wasm_256-inl.h:16-24]()

## Scalar Implementation (HWY_SCALAR)

The scalar implementation provides single-element vector operations that serve as the ultimate fallback when no vector hardware is available.

### Core Data Structures

The scalar target uses specialized single-element containers:

| Component | Type | Purpose |
|-----------|------|---------|
| Vector | `Vec1<T>` | Single-element vector wrapper [hwy/ops/scalar-inl.h:36-71]() |
| Mask | `Mask1<T>` | Single-element mask with boolean semantics [hwy/ops/scalar-inl.h:75-88]() |
| Descriptor | `Sisd<T>` | Single Instruction, Single Data tag [hwy/ops/scalar-inl.h:32-32]() |

```mermaid
graph TB
    subgraph "Scalar Vector System"
        VEC1["Vec1&lt;T&gt;<br/>{T raw}"]
        MASK1["Mask1&lt;T&gt;<br/>{Raw bits}"]
        SISD["Sisd&lt;T&gt;<br/>typedef Simd&lt;T, 1, 0&gt;"]
    end
    
    subgraph "Operations Implementation"
        ARITHMETIC["Arithmetic Ops<br/>operator+, operator*"]
        LOGICAL["Logical Ops<br/>And, Or, Xor"]
        COMPARE["Comparison Ops<br/>operator==, operator&lt;"]
        MEMORY["Memory Ops<br/>Load, Store"]
    end
    
    VEC1 --> ARITHMETIC
    VEC1 --> LOGICAL
    VEC1 --> COMPARE
    VEC1 --> MEMORY
    
    MASK1 --> LOGICAL
    MASK1 --> COMPARE
```

Sources: [hwy/ops/scalar-inl.h:31-71](), [hwy/ops/scalar-inl.h:74-88]()

### Operation Implementation Pattern

All scalar operations work directly on the single `raw` member:

```mermaid
flowchart LR
    INPUT_A["Vec1&lt;T&gt; a<br/>{raw: value_a}"]
    INPUT_B["Vec1&lt;T&gt; b<br/>{raw: value_b}"]
    OPERATION["Scalar Operation<br/>a.raw op b.raw"]
    OUTPUT["Vec1&lt;T&gt; result<br/>{raw: result_value}"]
    
    INPUT_A --> OPERATION
    INPUT_B --> OPERATION
    OPERATION --> OUTPUT
```

*   **Arithmetic Operations**: Direct scalar arithmetic on `raw` values [hwy/ops/scalar-inl.h:433-460]().
*   **Logical Operations**: Bitcast to unsigned types for bitwise operations [hwy/ops/scalar-inl.h:200-213]().
*   **Comparison Operations**: Create masks using `Mask1<T>::FromBool()` [hwy/ops/scalar-inl.h:81-85]().

Sources: [hwy/ops/scalar-inl.h:200-213](), [hwy/ops/scalar-inl.h:433-460](), [hwy/ops/scalar-inl.h:81-85]()

## Emulated 128-bit Implementation (HWY_EMU128)

The emulated implementation provides full 128-bit vector functionality using array-based storage and loop-based operations.

### Core Data Structures

The emulated target uses array-based containers that mimic native vector behavior:

```mermaid
graph TB
    subgraph "Vec128 Structure"
        VEC128["Vec128&lt;T, N&gt;"]
        RAW_ARRAY["T raw[16/sizeof(T)] = {}"]
        PRIVATE_T["PrivateT = T"]
        PRIVATE_N["kPrivateN = N"]
    end
    
    subgraph "Mask128 Structure"  
        MASK128["Mask128&lt;T, N&gt;"]
        BITS_ARRAY["Raw bits[16/sizeof(T)] = {}"]
        MASK_PRIVATE_T["PrivateT = T"]
        MASK_PRIVATE_N["kPrivateN = N"]
    end
    
    VEC128 --> RAW_ARRAY
    VEC128 --> PRIVATE_T
    VEC128 --> PRIVATE_N
    
    MASK128 --> BITS_ARRAY
    MASK128 --> MASK_PRIVATE_T
    MASK128 --> MASK_PRIVATE_N
```

*   **Array Storage**: Fixed-size arrays that always hold 128 bits worth of data [hwy/ops/emu128-inl.h:74-74]().
*   **Template Parameters**: `T` is element type, `N` is number of active elements [hwy/ops/emu128-inl.h:35-35]().
*   **Zero Initialization**: Arrays are zero-initialized to provide defined behavior [hwy/ops/emu128-inl.h:74-74]().

Sources: [hwy/ops/emu128-inl.h:35-91]()

### Operation Implementation Strategy

Emulated operations use loops to process array elements:

```mermaid
flowchart TD
    INPUT["Vec128&lt;T, N&gt; inputs"]
    LOOP_START["for (size_t i = 0; i < MaxLanes(d); ++i)"]
    ELEMENT_OP["result.raw[i] = op(a.raw[i], b.raw[i])"]
    LOOP_END["End Loop"]
    OUTPUT["Vec128&lt;T, N&gt; result"]
    
    INPUT --> LOOP_START
    LOOP_START --> ELEMENT_OP
    ELEMENT_OP --> ELEMENT_OP
    ELEMENT_OP --> LOOP_END
    LOOP_END --> OUTPUT
```

*   **Loop-Based Processing**: Operations iterate over `MaxLanes(d)` [hwy/ops/emu128-inl.h:158-160]().
*   **Element-wise Operations**: Each array element is processed independently, often delegating to `ConvertScalarTo` or standard operators.

Sources: [hwy/ops/emu128-inl.h:155-162](), [hwy/ops/emu128-inl.h:34-75]()

## WASM 256-bit Composition (Experimental)

Highway provides an experimental `WASM_256` target that composes 256-bit vectors using two 128-bit WASM SIMD vectors. This allows for wider vector processing on WASM platforms that only natively support 128-bit vectors.

### Data Composition

```mermaid
classDiagram
    class Vec256 {
      +Vec128 v0
      +Vec128 v1
    }
    class Mask256 {
      +Mask128 m0
      +Mask128 m1
    }
    Vec256 *-- Vec128
    Mask256 *-- Mask128
```

The `Vec256` class contains two `Vec128` members (`v0` and `v1`), effectively doubling the lane count [hwy/ops/wasm_256-inl.h:27-61]().

### Operation Delegation

Most operations are implemented by applying the corresponding 128-bit operation to both halves:

```cpp
template <typename T>
HWY_API Vec256<T> operator+(Vec256<T> a, const Vec256<T> b) {
  a.v0 += b.v0;
  a.v1 += b.v1;
  return a;
}
```
[hwy/ops/wasm_256-inl.h:178-182]()

Sources: [hwy/ops/wasm_256-inl.h:27-70](), [hwy/ops/wasm_256-inl.h:177-182]()

## Memory Operations and Data Movement

Fallback implementations provide comprehensive memory operation support using standard C++ memory functions.

### Load/Store Implementation

| Target | Mechanism | Code Reference |
|--------|-----------|----------------|
| **Scalar** | `CopyBytes<sizeof(T)>` | [hwy/ops/scalar-inl.h:1087-1110]() |
| **Emu128** | `CopyBytes<kCopyByteLen>` | [hwy/ops/emu128-inl.h:138-138]() |
| **WASM256** | Half-vector Load/Store | [hwy/ops/wasm_256-inl.h:84-91]() |

**Direct Memory Copy**: Both implementations use `CopyBytes` for efficient transfer.
**Partial Operations**: `LoadN`/`StoreN` handle partial vector loads/stores by iterating up to the specified lane count.

Sources: [hwy/ops/scalar-inl.h:1087-1110](), [hwy/ops/emu128-inl.h:126-138](), [hwy/ops/wasm_256-inl.h:84-91]()

## Performance Characteristics

The fallback implementations prioritize correctness and compatibility over raw performance.

### Comparison of Fallback Strategies

| Aspect | HWY_SCALAR | HWY_EMU128 | WASM_256 |
|--------|------------|------------|----------|
| **Lane Count** | 1 | 16 / sizeof(T) | 32 / sizeof(T) |
| **Storage** | Single member | Raw array | Two 128-bit vectors |
| **Execution** | Scalar instructions | Loop over array | Two SIMD instructions |
| **Alignment** | Natural T alignment | Natural T alignment | Target-specific (16-byte) |

Sources: [hwy/ops/scalar-inl.h:36-71](), [hwy/ops/emu128-inl.h:35-75](), [hwy/ops/wasm_256-inl.h:27-61]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/highway_test.cc](hwy/highway_test.cc)
- [hwy/tests/arithmetic_test.cc](hwy/tests/arithmetic_test.cc)
- [hwy/tests/convert_test.cc](hwy/tests/convert_test.cc)
- [hwy/tests/swizzle_test.cc](hwy/tests/swizzle_test.cc)
- [hwy/tests/test_util-inl.h](hwy/tests/test_util-inl.h)
- [hwy/tests/test_util.h](hwy/tests/test_util.h)

</details>



Highway's testing framework provides comprehensive verification of SIMD operations across all supported architectures and vector widths. The framework ensures that Highway's portable API produces correct results on x86, ARM, RISC-V, and other platforms, handling the complexity of multi-target compilation and cross-platform validation.

For detailed information about test utilities and assertion macros, see [Test Infrastructure](#4.1). For specifics on how arithmetic, conversion, and other operations are verified, see [Operation Verification](#4.2).

## Test Architecture Overview

Highway's testing system is built around multi-target compilation, where each test is compiled multiple times for different SIMD instruction sets. The framework automatically handles target selection, vector size iteration, and result validation.

### Multi-Target Test Compilation Flow

```mermaid
graph TB
    subgraph "Source_Files"
        TestCC["arithmetic_test.cc<br/>convert_test.cc<br/>swizzle_test.cc"]
        TestUtil["test_util-inl.h"]
        HwyGTest["hwy_gtest.h"]
    end
    
    subgraph "Compilation_Process"
        ForeachTarget["foreach_target.h<br/>HWY_TARGET_INCLUDE"]
        MultiComp["Multiple Compilations<br/>Per Target"]
        TargetSelect["Target Selection<br/>HWY_STATIC_DISPATCH<br/>HWY_DYNAMIC_DISPATCH"]
    end
    
    subgraph "Generated_Test_Executables"
        TestBinary["Test Executable<br/>Contains all targets"]
        Runtime["Runtime Target<br/>Selection & Execution"]
    end
    
    subgraph "Test_Execution"
        TypeIter["Type Iteration<br/>ForAllTypes()"]
        VecIter["Vector Size Iteration<br/>ForPartialVectors()"]
        TestFunc["Test Functors<br/>TestPlusMinus<br/>TestAverage"]
        Assert["Assertions<br/>HWY_ASSERT_VEC_EQ"]
    end
    
    TestCC --> ForeachTarget
    TestUtil --> MultiComp
    HwyGTest --> MultiComp
    ForeachTarget --> MultiComp
    MultiComp --> TargetSelect
    TargetSelect --> TestBinary
    TestBinary --> Runtime
    Runtime --> TypeIter
    TypeIter --> VecIter
    VecIter --> TestFunc
    TestFunc --> Assert
```

Sources: [hwy/tests/arithmetic_test.cc:19-24](), [hwy/tests/test_util-inl.h:24-30](), [hwy/foreach_target.h]()

### Test Infrastructure Components

```mermaid
graph TB
    subgraph "Test_Utilities"
        TestUtil["test_util-inl.h"]
        AssertVecEqual["AssertVecEqual()<br/>AssertMaskEqual()"]
        TestMacros["HWY_ASSERT_VEC_EQ<br/>HWY_ASSERT_MASK_EQ"]
    end
    
    subgraph "Type_&_Size_Iteration"
        ForAllTypes["ForAllTypes()<br/>ForFloatTypes()<br/>ForIntegerTypes()"]
        ForPartialVectors["ForPartialVectors<T><br/>ForExtendableVectors<T><br/>ForShrinkableVectors<T>"]
        ForeachCappedR["ForeachCappedR<br/>Template Recursion"]
    end
    
    subgraph "Test_Structure"
        TestStruct["Test Functors<br/>struct TestPlusMinus"]
        OperatorCall["operator()(T, D)<br/>Template Methods"]
        VectorOps["SIMD Operations<br/>Add(), Sub(), Mul()"]
    end
    
    subgraph "Export/Import_System"
        HwyExport["HWY_EXPORT_AND_TEST_P"]
        HwyBefore["HWY_BEFORE_NAMESPACE"]
        TestMain["HWY_TEST_MAIN()"]
    end
    
    TestUtil --> AssertVecEqual
    AssertVecEqual --> TestMacros
    
    ForAllTypes --> ForPartialVectors
    ForPartialVectors --> ForeachCappedR
    
    TestStruct --> OperatorCall
    OperatorCall --> VectorOps
    VectorOps --> TestMacros
    
    TestStruct --> HwyExport
    HwyExport --> HwyBefore
    HwyBefore --> TestMain
```

Sources: [hwy/tests/test_util-inl.h:132-167](), [hwy/tests/test_util-inl.h:617-638](), [hwy/tests/arithmetic_test.cc:27-33]()

## Test Functor Pattern

Highway tests use a consistent functor pattern where test logic is encapsulated in structs with templated `operator()` methods. This allows the same test to run across all supported types and vector sizes.

```mermaid
graph LR
    subgraph "Test_Functor"
        TestStruct["struct TestPlusMinus"]
        OperatorT["operator()(T, D d)"]
        TestLogic["SIMD Test Logic<br/>Add(), Sub()"]
    end
    
    subgraph "Type_Iteration"
        ForAllTypes["ForAllTypes()"]
        TypeList["int8_t, int16_t, int32_t<br/>float, double, etc."]
    end
    
    subgraph "Vector_Size_Iteration"
        ForPartialVectors["ForPartialVectors<TestPlusMinus>"]
        VectorSizes["1, 2, 4, 8, 16+ lanes<br/>All supported widths"]
    end
    
    TestStruct --> OperatorT
    OperatorT --> TestLogic
    ForAllTypes --> TypeList
    TypeList --> ForPartialVectors
    ForPartialVectors --> VectorSizes
    VectorSizes --> OperatorT
```

Sources: [hwy/tests/arithmetic_test.cc:31-57](), [hwy/tests/test_util-inl.h:617-638]()

## Vector and Mask Assertions

The testing framework provides specialized assertion functions that handle the complexity of comparing SIMD vectors and masks across different architectures.

| Assertion Macro | Purpose | Key Features |
|----------------|---------|--------------|
| `HWY_ASSERT_VEC_EQ(d, expected, actual)` | Compare vectors | Handles all lane types via `AssertVecEqual` [hwy/tests/test_util-inl.h:132-161]() |
| `HWY_ASSERT_MASK_EQ(d, expected, actual)` | Compare masks | Validates mask bits and `CountTrue` [hwy/tests/test_util-inl.h:164-177]() |
| `HWY_ASSERT_EQ(expected, actual)` | Compare scalars | Standard equality with target context |
| `HWY_ASSERT_ARRAY_EQ(expected, actual, count)` | Compare arrays | Element-by-element comparison via `AssertArrayEqual` [hwy/tests/test_util.h:168-172]() |

The `AssertVecEqual` function stores vectors to aligned memory using `Store` [hwy/tests/test_util-inl.h:138]() and compares element-by-element, providing detailed error messages including target name and source location.

Sources: [hwy/tests/test_util-inl.h:132-180](), [hwy/tests/test_util.h:168-172]()

## Type and Size Iteration System

Highway's testing system uses a sophisticated template-based approach to iterate over all supported data types and vector sizes. The system ensures comprehensive coverage while maintaining type safety.

### Vector Size Adapters

```mermaid
graph TB
    subgraph "Size_Adapter_Classes"
        ForPartialVectors["ForPartialVectors<Test><br/>All supported sizes"]
        ForExtendableVectors["ForExtendableVectors<Test><br/>Sizes that can be extended"]
        ForShrinkableVectors["ForShrinkableVectors<Test><br/>Sizes that can be shrunk"]
        ForGEVectors["ForGEVectors<MinBits, Test><br/>Sizes >= MinBits"]
    end
    
    subgraph "Implementation_Details"
        ForeachCappedR["ForeachCappedR<T, kMul, kMinArg><br/>Recursive template"]
        CappedTag["CappedTag<T, N, kPow2><br/>Fixed-size vectors"]
        ScalableTag["ScalableTag<T, kPow2><br/>Scalable vectors (RVV/SVE)"]
    end
    
    subgraph "Target-Specific_Logic"
        HwyScalar["HWY_SCALAR: 1 lane only"]
        HwyScalable["HWY_HAVE_SCALABLE<br/>RVV/SVE support"]
        HwyFixed["Fixed-width targets<br/>x86, ARM NEON"]
    end
    
    ForPartialVectors --> ForeachCappedR
    ForExtendableVectors --> ForeachCappedR
    ForShrinkableVectors --> ForeachCappedR
    ForGEVectors --> ForeachCappedR
    
    ForeachCappedR --> CappedTag
    ForeachCappedR --> ScalableTag
    
    CappedTag --> HwyFixed
    ScalableTag --> HwyScalable
    ForeachCappedR --> HwyScalar
```

Sources: [hwy/tests/test_util-inl.h:255-341](), [hwy/tests/test_util-inl.h:617-638](), [hwy/highway_test.cc:105-116]()

### Type Iteration Functions

The framework provides type-specific iteration functions that group related types:

| Function | Types Covered | Usage |
|----------|---------------|--------|
| `ForAllTypes()` | All integer and float types | General operations [hwy/tests/test_util-inl.h:748-755]() |
| `ForIntegerTypes()` | Signed and unsigned integers | Integer-specific operations [hwy/tests/test_util-inl.h:736-742]() |
| `ForFloatTypes()` | float16, float, double | Floating-point operations [hwy/tests/test_util-inl.h:723-728]() |
| `ForSignedTypes()` | int8_t, int16_t, int32_t, int64_t | Signed integer operations [hwy/tests/test_util-inl.h:702-707]() |
| `ForSpecialTypes()` | float16_t, bfloat16_t | Special floating-point types [hwy/tests/test_util-inl.h:710-714]() |

Sources: [hwy/tests/test_util-inl.h:678-782]()

## Export and Test Registration

Highway uses a macro-based system to export tests and register them with the test framework. This system handles the complexity of multi-target compilation and ensures tests run on all supported instruction sets.

The export pattern typically follows this structure in `*_test.cc` files:
1. `HWY_BEFORE_NAMESPACE()` - Macro to handle namespace requirements [hwy/tests/arithmetic_test.cc:27]().
2. `HWY_NAMESPACE` - Target-specific namespace where test logic resides [hwy/tests/arithmetic_test.cc:29]().
3. `HWY_TARGET_INCLUDE` - Defines the source file for multi-target inclusion [hwy/tests/arithmetic_test.cc:20]().

Sources: [hwy/tests/arithmetic_test.cc:19-33](), [hwy/tests/convert_test.cc:18-29]()

## Randomization and Utilities

The framework includes `RandomState`, a 64-bit random generator (Xorshift128+) used to generate test data [hwy/tests/test_util.h:68-86](). It also provides `RandomFiniteValue` to generate valid inputs for floating-point tests [hwy/tests/test_util.h:105-124]().

Loop trip counts in tests are adjusted via `AdjustedReps` to ensure tests run efficiently across different platforms and build types (e.g., debug vs. release) [hwy/tests/test_util.h:38-50]().

Sources: [hwy/tests/test_util.h:38-124]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/contrib/hash/hash-inl.h](hwy/contrib/hash/hash-inl.h)
- [hwy/contrib/hash/hash_bench.cc](hwy/contrib/hash/hash_bench.cc)
- [hwy/contrib/hash/hash_eval.cc](hwy/contrib/hash/hash_eval.cc)
- [hwy/contrib/hash/hash_test.cc](hwy/contrib/hash/hash_test.cc)
- [hwy/tests/arithmetic_test.cc](hwy/tests/arithmetic_test.cc)
- [hwy/tests/convert_test.cc](hwy/tests/convert_test.cc)
- [hwy/tests/hwy_gtest.h](hwy/tests/hwy_gtest.h)
- [hwy/tests/swizzle_test.cc](hwy/tests/swizzle_test.cc)
- [hwy/tests/test_util-inl.h](hwy/tests/test_util-inl.h)
- [hwy/tests/test_util.cc](hwy/tests/test_util.cc)
- [hwy/tests/test_util.h](hwy/tests/test_util.h)
- [hwy/tests/test_util_test.cc](hwy/tests/test_util_test.cc)
- [hwy_tests.bzl](hwy_tests.bzl)
- [libhwy-test.pc.in](libhwy-test.pc.in)

</details>



This document covers Highway's comprehensive test infrastructure that enables cross-platform SIMD testing across multiple architectures and vector sizes. The test system provides utilities for writing portable SIMD tests, assertion mechanisms for vector operations, and frameworks for systematic testing across different data types and vector configurations.

For information about the actual SIMD operations being tested, see [Vector Operations API](#2.3). For details about the build system that compiles these tests, see [Build Configuration](#5.1).

## Test Framework Architecture

Highway's test infrastructure is built around a multi-target compilation system that allows the same test code to run on different SIMD instruction sets. The core framework handles test registration, execution, and cross-platform compatibility.

### Test Registration and Execution Flow

```mermaid
graph TD
    TestFile["Test File (.cc)"] --> HWY_TARGET_INCLUDE["HWY_TARGET_INCLUDE macro"]
    HWY_TARGET_INCLUDE --> ForeachTarget["hwy/foreach_target.h"]
    ForeachTarget --> MultiCompile["Multi-target Compilation"]
    
    MultiCompile --> TestStruct["Test Struct with operator()"]
    TestStruct --> HWY_EXPORT["HWY_EXPORT_AND_TEST_P"]
    
    HWY_EXPORT --> TestRegistry["Test Registry"]
    TestRegistry --> HWY_TEST_MAIN["HWY_TEST_MAIN()"]
    
    HWY_TEST_MAIN --> TargetLoop["For Each Target"]
    TargetLoop --> TestExecution["Execute Test Function"]
    TestExecution --> Assertions["HWY_ASSERT_* macros"]
```

### Multi-Target Test Compilation

```mermaid
graph LR
    subgraph "Test Source"
        TestCode["Test Logic in HWY_NAMESPACE"]
        TestMacros["HWY_EXPORT_AND_TEST_P macros"]
    end
    
    subgraph "Compilation Targets"
        SSE2["SSE2 Target"]
        AVX2["AVX2 Target"] 
        AVX512["AVX-512 Target"]
        NEON["ARM NEON Target"]
        SVE["ARM SVE Target"]
        RVV["RISC-V Vector Target"]
        Scalar["Scalar Target"]
    end
    
    TestCode --> SSE2
    TestCode --> AVX2
    TestCode --> AVX512
    TestCode --> NEON
    TestCode --> SVE
    TestCode --> RVV
    TestCode --> Scalar
    
    TestMacros --> TestDispatch["Target-specific Test Functions"]
```

Sources: [hwy/tests/arithmetic_test.cc:19-21](), [hwy/tests/convert_test.cc:20-22](), [hwy/tests/test_util-inl.h:37-46]()

## Core Test Utilities

The test infrastructure provides essential utilities for SIMD vector testing, including assertion macros, memory management, and cross-platform compatibility helpers.

### Assertion and Verification System

Highway provides specialized macros and functions to compare SIMD results against expected values, handling the complexities of different vector lengths and floating-point precision.

```mermaid
graph TD
    subgraph "Vector Assertions"
        HWY_ASSERT_VEC_EQ["HWY_ASSERT_VEC_EQ(d, expected, actual)"]
        AssertVecEqual["AssertVecEqual(d, expected, actual, file, line)"]
        VecToArray["Store vectors to arrays"]
        ArrayCompare["hwy::detail::AssertArrayEqual"]
    end
    
    subgraph "Mask Assertions" 
        HWY_ASSERT_MASK_EQ["HWY_ASSERT_MASK_EQ(d, expected, actual)"]
        AssertMaskEqual["AssertMaskEqual(d, a, b, file, line)"]
        MaskToBits["StoreMaskBits comparison"]
        MaskProps["CountTrue, AllTrue, AllFalse checks"]
    end
    
    subgraph "Scalar Assertions"
        HWY_ASSERT_EQ["HWY_ASSERT_EQ(expected, actual)"]
        HWY_ASSERT_ARRAY_EQ["HWY_ASSERT_ARRAY_EQ(expected, actual, count)"]
        AssertEqual["hwy::AssertEqual"]
    end
    
    HWY_ASSERT_VEC_EQ --> AssertVecEqual
    AssertVecEqual --> VecToArray
    VecToArray --> ArrayCompare
    
    HWY_ASSERT_MASK_EQ --> AssertMaskEqual
    AssertMaskEqual --> MaskToBits
    AssertMaskEqual --> MaskProps
    
    HWY_ASSERT_EQ --> AssertEqual
    HWY_ASSERT_ARRAY_EQ --> AssertEqual
```

Sources: [hwy/tests/test_util-inl.h:132-144](), [hwy/tests/test_util-inl.h:147-161](), [hwy/tests/test_util-inl.h:164-211](), [hwy/tests/test_util.cc:95-115]()

### Type and Vector Size Iteration Framework

Highway provides a comprehensive system for testing operations across different data types and vector sizes through template-based iteration utilities. These helpers ensure that every operation is tested on all supported lane types (u8 to f64) and all possible vector lengths (from 1 lane to the full hardware width).

```mermaid
graph TD
    subgraph "Type Iteration"
        ForAllTypes["ForAllTypes(func)"]
        ForIntegerTypes["ForIntegerTypes(func)"] 
        ForFloatTypes["ForFloatTypes(func)"]
    end
    
    subgraph "Vector Size Iteration"
        ForPartialVectors["ForPartialVectors<Test>()"]
        ForExtendableVectors["ForExtendableVectors<Test>()"]
        ForShrinkableVectors["ForShrinkableVectors<Test>()"]
        ForPromoteVectors["ForPromoteVectors<Test>()"]
    end
    
    subgraph "Implementation Entities"
        TestRebind["TestRebind struct"]
        TestPromoteTo["TestPromoteTo struct"]
        AdjustedReps["AdjustedReps function"]
    end
    
    ForAllTypes --> ForPartialVectors
    ForIntegerTypes --> ForExtendableVectors
    ForFloatTypes --> ForShrinkableVectors
    
    ForPartialVectors --> TestRebind
    ForPromoteVectors --> TestPromoteTo
    TestRebind --> AdjustedReps
```

Sources: [hwy/tests/convert_test.cc:54-66](), [hwy/tests/convert_test.cc:94-147](), [hwy/tests/arithmetic_test.cc:75-78](), [hwy/tests/test_util.h:38-50]()

## Test Organization Patterns

Highway tests follow consistent structural patterns that enable systematic verification of SIMD operations across different targets and configurations.

### Standard Test Structure

```mermaid
graph TD
    subgraph "Test File Structure"
        Includes["#include statements"]
        TargetInclude["#undef HWY_TARGET_INCLUDE<br/>#define HWY_TARGET_INCLUDE"]
        ForeachTarget["#include hwy/foreach_target.h"]
        Namespace["HWY_BEFORE_NAMESPACE()"]
    end
    
    subgraph "Test Implementation"
        TestStruct["struct TestOperationName"]
        TemplateOperator["template<class T, class D><br/>operator()(T, D d)"]
        TestLogic["Test implementation using<br/>HWY_ASSERT_VEC_EQ, etc."]
        TestAllFunc["TestAllOperationName() function"]
    end
    
    subgraph "Test Registration"
        HWY_ONCE["#if HWY_ONCE"]
        TestClass["HWY_BEFORE_TEST(TestClassName)"]
        ExportTest["HWY_EXPORT_AND_TEST_P(TestClassName, TestAllFunc)"]
        TestMain["HWY_TEST_MAIN()"]
    end
    
    Includes --> TargetInclude
    TargetInclude --> ForeachTarget  
    ForeachTarget --> Namespace
    Namespace --> TestStruct
    TestStruct --> TemplateOperator
    TemplateOperator --> TestLogic
    TestLogic --> TestAllFunc
    TestAllFunc --> HWY_ONCE
    HWY_ONCE --> TestClass
    TestClass --> ExportTest
    ExportTest --> TestMain
```

### Test Execution Flow for Arithmetic Operations

```mermaid
graph LR
    subgraph "TestPlusMinus Example"
        TestStruct["struct TestPlusMinus"]
        Operator["operator()(T, D d)"]
        SetupVectors["v2 = Iota(d, ...)<br/>v3 = Iota(d, ...)<br/>v4 = Iota(d, ...)"]
        Allocate["lanes = AllocateAligned<T>(N)"]
        TestAdd["HWY_ASSERT_VEC_EQ(d, lanes.get(), Add(v2, v3))"]
        TestSub["HWY_ASSERT_VEC_EQ(d, Set(d, 2), Sub(v4, v2))"]
    end
    
    subgraph "Test Registration"
        TestAll["TestAllPlusMinus()"]
        ForAllTypes["ForAllTypes(ForPartialVectors<TestPlusMinus>())"]
        Export["HWY_EXPORT_AND_TEST_P(HwyArithmeticTest, TestAllPlusMinus)"]
    end
    
    TestStruct --> Operator
    Operator --> SetupVectors
    SetupVectors --> Allocate
    Allocate --> TestAdd
    TestAdd --> TestSub
    
    TestAll --> ForAllTypes
    ForAllTypes --> Export
```

Sources: [hwy/tests/arithmetic_test.cc:31-57](), [hwy/tests/arithmetic_test.cc:75-78](), [hwy/tests/test_util_test.cc:106-115]()

## Memory Management and Test Data

The test infrastructure provides specialized memory allocation and test data generation utilities optimized for SIMD vector operations.

### Test Memory Allocation

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `AllocateAligned<T>(N)` | Allocate aligned memory for N elements of type T | `auto lanes = AllocateAligned<T>(Lanes(d))` |
| `Iota(d, first)` | Generate sequential values starting from `first` | `const auto v = Iota(d, 1)` |
| `IotaForSpecial(d, first)` | Generate sequential values, supports bfloat16/float16 | `const auto v = IotaForSpecial(d, 1)` |
| `PositiveIota(d, first)` | Generate positive sequential values (avoids overflow) | `const auto v = PositiveIota(d, 1)` |

Sources: [hwy/tests/test_util-inl.h:54-120](), [hwy/tests/arithmetic_test.cc:39-40](), [hwy/tests/convert_test.cc:76-78]()

### Random Test Data Generation

To ensure robustness, Highway tests often use pseudo-random data. The `RandomState` class provides a deterministic Xorshift128+ generator that is safe for SIMD testing environments.

```mermaid
graph TD
    subgraph "Random Data Generation"
        RandomState["RandomState rng"]
        Random32["Random32(&rng)"]
        Random64["Random64(&rng)"]
        AdjustedReps["AdjustedReps(count)"]
    end
    
    subgraph "Test Data Patterns"
        FiniteValues["RandomFiniteValue<T>(&rng)"]
        BitPatterns["CopyBytes<sizeof(T)>(&bits, &value)"]
    end
    
    subgraph "Test Execution Control"
        RepLoop["for (size_t rep = 0; rep < AdjustedReps(200); ++rep)"]
        DataLoop["for (size_t i = 0; i < N; ++i)"] 
        Verification["HWY_ASSERT_VEC_EQ validation"]
    end
    
    RandomState --> Random32
    RandomState --> Random64
    Random32 --> FiniteValues
    Random64 --> BitPatterns
    
    AdjustedReps --> RepLoop
    RepLoop --> DataLoop
    DataLoop --> Verification
```

Sources: [hwy/tests/test_util.h:38-50](), [hwy/tests/test_util.h:68-97](), [hwy/tests/test_util.h:105-130](), [hwy/tests/convert_test.cc:81-90]()

## Specialized Testing Components

### GTest Integration

Highway provides a `TestWithParamTarget` class that integrates with GoogleTest to run the same test suite across all hardware targets supported by the current binary.

| Macro | Description |
|-------|-------------|
| `HWY_TARGET_INSTANTIATE_TEST_SUITE_P(suite)` | Registers a test suite to run on all available SIMD targets. |
| `HWY_EXPORT_AND_TEST_P(suite, func)` | Exports a function for dynamic dispatch and registers it as a GTest. |
| `HWY_TEST_MAIN()` | Standard entry point for Highway test binaries. |

Sources: [hwy/tests/hwy_gtest.h:89-118](), [hwy/tests/hwy_gtest.h:182-185](), [hwy/tests/test_util_test.cc:115]()

### Vectorized Hash Evaluation

The `hwy/contrib/hash` module includes infrastructure for evaluating the quality and performance of SIMD hash functions.

```mermaid
graph TD
    subgraph "Hash Evaluation Space"
        Triple32["Triple32 class"]
        Speck32["Speck32 class"]
        Feistel4Mul2["Feistel4Mul2 class"]
    end
    
    subgraph "Code Entities"
        ComputeHashes["ComputeHashes function"]
        EvalCtx["EvalCtx struct"]
        IndexRangePartition["IndexRangePartition class"]
    end
    
    Triple32 --> ComputeHashes
    Speck32 --> ComputeHashes
    Feistel4Mul2 --> ComputeHashes
    ComputeHashes --> EvalCtx
    EvalCtx --> IndexRangePartition
```

Sources: [hwy/contrib/hash/hash-inl.h:62-120](), [hwy/contrib/hash/hash-inl.h:123-156](), [hwy/contrib/hash/hash_eval.cc:161-191](), [hwy/contrib/hash/hash_eval.cc:197-210]()

## Build System Integration

Highway tests are integrated into both Bazel and CMake build systems. The `hwy_tests.bzl` file defines the standard set of tests that are run across all architectures.

Sources: [hwy_tests.bzl:129-217](), [libhwy-test.pc.in:6-11]()

---

# Page: Operation Verification

# Operation Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/tests/arithmetic_test.cc](hwy/tests/arithmetic_test.cc)
- [hwy/tests/compare_test.cc](hwy/tests/compare_test.cc)
- [hwy/tests/compress_test.cc](hwy/tests/compress_test.cc)
- [hwy/tests/convert_test.cc](hwy/tests/convert_test.cc)
- [hwy/tests/crypto_test.cc](hwy/tests/crypto_test.cc)
- [hwy/tests/logical_test.cc](hwy/tests/logical_test.cc)
- [hwy/tests/mask_test.cc](hwy/tests/mask_test.cc)
- [hwy/tests/memory_test.cc](hwy/tests/memory_test.cc)
- [hwy/tests/swizzle_test.cc](hwy/tests/swizzle_test.cc)
- [hwy/tests/test_util-inl.h](hwy/tests/test_util-inl.h)

</details>



This document explains Highway's comprehensive testing framework for verifying the correctness of SIMD operations across all supported platforms, data types, and vector configurations. Operation verification ensures that every arithmetic, conversion, swizzle, mask, and memory operation produces mathematically correct results regardless of the underlying hardware implementation.

For information about the broader testing infrastructure and CI/CD pipeline, see [Test Infrastructure](#4.1). For details about build system configuration and cross-platform compilation, see [Build Configuration](#5.1).

## Purpose and Scope

Highway's operation verification system validates that SIMD operations behave identically to their scalar equivalents across:
- All supported data types (integers, floating-point, special types like `float16_t` and `bfloat16_t`) [hwy/tests/test_util-inl.h:71-113]()
- All vector sizes (from 1 lane to maximum hardware capacity, including scalable vectors) [hwy/tests/test_util-inl.h:135-144]()
- All target architectures (x86, ARM, RISC-V, scalar fallback) [hwy/tests/test_util-inl.h:141-143]()
- Edge cases including overflow, underflow, and non-finite values [hwy/tests/arithmetic_test.cc:59-73]()

The verification framework systematically tests several primary operation categories: arithmetic, logical, memory, mask, type conversion, and swizzle operations.

## Test Infrastructure Architecture

The verification system is built around a layered architecture that separates test utilities, operation-specific tests, and cross-platform execution logic.

### Core Testing Framework

```mermaid
graph TB
    subgraph "Test Execution Layer"
        HWY_EXPORT_AND_TEST_P["HWY_EXPORT_AND_TEST_P"]
        ForAllTypes["ForAllTypes"]
        ForPartialVectors["ForPartialVectors"]
    end
    
    subgraph "Verification Utilities"
        AssertVecEqual["AssertVecEqual"]
        AssertMaskEqual["AssertMaskEqual"] 
        AssertArrayEqual["hwy::detail::AssertArrayEqual"]
    end
    
    subgraph "Test Adapters"
        ForExtendableVectors["ForExtendableVectors"]
        ForShrinkableVectors["ForShrinkableVectors"] 
        ForPromoteVectors["ForPromoteVectors"]
    end
    
    subgraph "Operation Test Functions"
        TestPlusMinus["TestPlusMinus"]
        TestPromoteTo["TestPromoteTo"]
        TestExtractLane["TestExtractLane"]
    end
    
    HWY_EXPORT_AND_TEST_P --> ForAllTypes
    ForAllTypes --> ForPartialVectors
    ForPartialVectors --> TestPlusMinus
    TestPlusMinus --> AssertVecEqual
    AssertVecEqual --> AssertArrayEqual
    
    ForPromoteVectors --> TestPromoteTo
    ForExtendableVectors --> TestExtractLane
```

**Sources**: [hwy/tests/test_util-inl.h:132-144](), [hwy/tests/arithmetic_test.cc:31-57](), [hwy/tests/convert_test.cc:69-92]()

### Vector Comparison Infrastructure

The verification system relies on precise vector comparison utilities that handle different data types and special values. The primary entry point is `AssertVecEqual`, which loads vector lanes into memory for element-wise comparison.

```mermaid
graph LR
    subgraph "Comparison Flow"
        ActualVec["Vec<D> actual"]
        ExpectedVec["Vec<D> expected"]
        
        ActualVec --> Store1["Store(actual, d, actual_lanes)"]
        ExpectedVec --> Store2["Store(expected, d, expected_lanes)"]
        
        Store1 --> ArrayCompare["hwy::detail::AssertArrayEqual"]
        Store2 --> ArrayCompare
        
        ArrayCompare --> TypeInfo["hwy::detail::MakeTypeInfo<T>"]
        ArrayCompare --> TargetName["hwy::TargetName(HWY_TARGET)"]
        
        TypeInfo --> ErrorReport["Detailed error report"]
        TargetName --> ErrorReport
    end
```

**Sources**: [hwy/tests/test_util-inl.h:132-144](), [hwy/tests/test_util-inl.h:148-161]()

## Arithmetic and Logical Verification

Arithmetic operations are verified through systematic testing of edge cases, overflow behavior, and mathematical correctness across all numeric types.

### Addition and Subtraction Testing
The `TestPlusMinus` struct verifies `Add` and `Sub` by generating inputs with `Iota` and comparing results against scalar-calculated lanes. `TestPlusMinusOverflow` specifically checks that operations on `LimitsMax<T>` and `LimitsMin<T>` do not trigger undefined behavior.

**Sources**: [hwy/tests/arithmetic_test.cc:31-73]()

### Logical and Masked Operations
Logical tests in `logical_test.cc` verify bitwise operations (`And`, `Or`, `Xor`, `Not`) and complex ternary operations like `Or3`, `Xor3`, and `AndXor`. Masked logical operations, such as `MaskedOr`, verify that the operation only affects lanes where the mask is true, while other lanes remain unchanged or zeroed depending on the API.

**Sources**: [hwy/tests/logical_test.cc:48-132](), [hwy/tests/logical_test.cc:169-185]()

## Memory and Mask Verification

### Load/Store and Scatter/Gather
Memory tests verify aligned/unaligned loads (`Load`, `LoadU`) and stores (`Store`, `StoreU`). For advanced memory ops, `TestScatter` generates random offsets and values, then compares the result of a `Scatter` operation against a scalar loop that writes to the same memory locations.

**Sources**: [hwy/tests/memory_test.cc:43-89](), [hwy/tests/memory_test.cc:207-230]()

### Mask Operations
Mask verification includes testing the round-trip between masks and vectors (`VecFromMask`, `MaskFromVec`), counting true lanes (`CountTrue`), and finding the index of the first true lane (`FindFirstTrue`).

**Sources**: [hwy/tests/mask_test.cc:34-49](), [hwy/tests/mask_test.cc:170-197](), [hwy/tests/mask_test.cc:203-218]()

## Type Conversion Verification

Type conversion operations handle precision loss, saturation behavior, and cross-platform differences in rounding modes.

### Promotion and Demotion Testing
The `TestPromoteTo` struct generates random values in a narrow type and verifies that `PromoteTo` correctly expands them to a wider type. Similarly, demotion tests verify `DemoteTo` and `OrderedDemote2To`.

**Sources**: [hwy/tests/convert_test.cc:69-92](), [hwy/tests/convert_test.cc:285-305]()

### Float-to-Integer Conversion
Tests like `TestConvert` verify conversions between floating-point and integer types. These tests are rigorous about handling values at the edge of the integer range to ensure correct saturation or truncation behavior.

**Sources**: [hwy/tests/convert_test.cc:607-630]()

## Swizzle Operation Verification

Swizzle operations manipulate lane positions, requiring verification that data moves to correct positions without corruption.

### Lane Access and Permutation
- **Extract/Insert**: `TestExtractLane` and `TestInsertLane` verify that individual lanes can be read from or written to a vector at any valid index. [hwy/tests/swizzle_test.cc:43-107](), [hwy/tests/swizzle_test.cc:113-188]()
- **Compression**: `TestCompress` verifies that `Compress` and `CompressStore` correctly pack lanes where a mask is true to the front of the vector or memory buffer. [hwy/tests/compress_test.cc:66-170]()

## Target-Specific Verification

Each target architecture implements identical SIMD operations but may have different hardware paths. The verification system ensures consistency across all:

```mermaid
graph LR
    subgraph "Multi-Target Testing"
        HWY_EXPORT["HWY_EXPORT_AND_TEST_P"]
        
        HWY_EXPORT --> X86["x86 (SSE4/AVX2/AVX3)"]
        HWY_EXPORT --> ARM["ARM (NEON/SVE)"] 
        HWY_EXPORT --> RVV["RISC-V (RVV)"]
        HWY_EXPORT --> SCALAR["Scalar fallback"]
        
        X86 --> Results1["Vec Results"]
        ARM --> Results2["Vec Results"] 
        RVV --> Results3["Vec Results"]
        SCALAR --> Results4["Vec Results"]
        
        Results1 --> CrossValidate["AssertVecEqual validation"]
        Results2 --> CrossValidate
        Results3 --> CrossValidate
        Results4 --> CrossValidate
    end
```

**Sources**: [hwy/tests/test_util-inl.h:132-144](), [hwy/tests/arithmetic_test.cc:516-527]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_test.yml](.github/workflows/build_test.yml)
- [.github/workflows/meson_build_test.yml](.github/workflows/meson_build_test.yml)
- [.github/workflows/multiarch.yml](.github/workflows/multiarch.yml)
- [.gitignore](.gitignore)
- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [hwy/contrib/sort/BUILD](hwy/contrib/sort/BUILD)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [subprojects/gtest.wrap](subprojects/gtest.wrap)

</details>



This document covers Highway's multi-platform build infrastructure and continuous integration system. It explains the primary build systems (CMake, Bazel, Meson), configuration options, multi-target compilation strategy, and the comprehensive CI/CD pipeline that validates the library across dozens of compiler and architecture combinations.

For information about the runtime dispatch mechanism and target detection, see [Core Architecture](#2). For platform-specific build considerations, see [Platform-Specific Implementations](#3).

## Overview

Highway uses a sophisticated build system designed to support:
- **Multi-target SIMD compilation**: Single source generates optimized code for all available instruction sets.
- **Cross-platform compatibility**: Native builds on x86, ARM, RISC-V, PowerPC, and WebAssembly.
- **Multiple build systems**: CMake (primary), Bazel (secondary), Meson (alternative).
- **Comprehensive testing**: Automated CI across 50+ compiler/architecture combinations.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Build Systems"
        CMAKE["CMakeLists.txt<br/>Primary build system"]
        BAZEL["BUILD<br/>Bazel for Google integration"] 
        MESON["meson.build<br/>Fast alternative builds"]
    end
    
    subgraph "Target Configuration"
        DETECT["hwy/detect_targets.h<br/>Compile-time target detection"]
        DISPATCH["hwy/highway.h<br/>HWY_EXPORT/HWY_DYNAMIC_DISPATCH"]
        FOREACH["hwy/foreach_target.h<br/>Multi-target compilation"]
    end
    
    subgraph "Platform Outputs"
        X86_OUT["x86 Libraries<br/>SSE2, AVX2, AVX3 variants"]
        ARM_OUT["ARM Libraries<br/>NEON, SVE variants"] 
        RVV_OUT["RISC-V Libraries<br/>RVV support"]
        OTHER_OUT["Other Platforms<br/>PPC, WASM, Scalar"]
    end
    
    CMAKE --> DETECT
    BAZEL --> DETECT
    MESON --> DETECT
    
    DETECT --> DISPATCH
    DISPATCH --> FOREACH
    
    FOREACH --> X86_OUT
    FOREACH --> ARM_OUT
    FOREACH --> RVV_OUT
    FOREACH --> OTHER_OUT
```

Sources: [CMakeLists.txt:18-89](), [BUILD:140-198](), [meson.build:1-15](), [hwy/highway.h:1-20]()

## CMake Build System

CMake serves as the primary build system, providing comprehensive platform detection, compiler configuration, and target management.

**Core Build Targets**

| Target | Purpose | Definition |
|--------|---------|-----------|
| `hwy` | Main SIMD library | [BUILD:140-198]() |
| `hwy_contrib` | Additional algorithms | [CMakeLists.txt:215-225]() |
| `nanobenchmark` | Micro-benchmarking | [BUILD:235-250]() |
| `stats` | Statistical utilities | [BUILD:201-207]() |

**Key Configuration Options**

```cmake
# Architecture-specific options
HWY_CMAKE_ARM7         # Enable Armv7 with NEON (requires vfpv4)
HWY_CMAKE_SSE2         # Set SSE2 baseline for 32-bit x86  
HWY_CMAKE_RVV          # Enable RISC-V Vector extension

# Build configuration
HWY_WARNINGS_ARE_ERRORS    # Treat warnings as errors
HWY_CMAKE_HEADER_ONLY      # Experimental header-only mode
HWY_ENABLE_CONTRIB         # Include contrib/ libraries
HWY_ENABLE_TESTS          # Build test suite
HWY_TEST_STANDALONE       # Disable GoogleTest dependency
```

**Compiler Flag Management**

The build system applies target-specific compiler flags based on the detected architecture and compiler. For example, RISC-V builds utilize specific `-march` and `-menable-experimental-extensions` flags [BUILD:113-116]().

Sources: [CMakeLists.txt:69-94](), [BUILD:106-120]()

## Multi-Target Compilation Strategy

Highway's build system generates optimized code for multiple SIMD instruction sets from a single source file using the `HWY_EXPORT` and `HWY_DYNAMIC_DISPATCH` mechanism.

**Target Selection Process**

```mermaid
graph TD
    subgraph "Source Code"
        SRC["user_function.cc<br/>Contains HWY_NAMESPACE code"]
        EXPORT["HWY_EXPORT(MyFunction)<br/>Creates dispatch table"]
    end
    
    subgraph "Compilation Process"  
        FOREACH["hwy/foreach_target.h<br/>Multi-target compilation"]
        DETECT["HWY_TARGETS detection<br/>Compile-time flags"]
        NAMESPACES["Target Namespaces<br/>N_SSE2, N_AVX2, N_NEON"]
    end
    
    subgraph "Runtime Dispatch"
        TABLE["Function Pointer Table<br/>HWY_DISPATCH_TABLE(MyFunction)"]
        CHOOSE["ChooseAndCall<br/>CPU feature detection"]
        CALL["HWY_DYNAMIC_DISPATCH(MyFunction)<br/>Optimal target selection"]
    end
    
    SRC --> EXPORT
    EXPORT --> FOREACH
    FOREACH --> DETECT
    DETECT --> NAMESPACES
    NAMESPACES --> TABLE
    TABLE --> CHOOSE
    CHOOSE --> CALL
```

**Supported Target Matrix**

| Architecture | Implementation Files |
|--------------|---------|
| x86/x64 | `x86_128-inl.h`, `x86_256-inl.h`, `x86_512-inl.h`, `x86_avx3-inl.h` |
| ARM | `arm_neon-inl.h`, `arm_sve-inl.h` |
| RISC-V | `rvv-inl.h` |  
| WebAssembly | `wasm_128-inl.h`, `wasm_256-inl.h` |
| Fallback | `scalar-inl.h`, `emu128-inl.h` |

Sources: [BUILD:175-197](), [meson.build:87-104]()

## Bazel Build System

Bazel provides an alternative build system optimized for Google's internal infrastructure and supports hermetic, reproducible builds.

**Compiler Configuration Selection**

```mermaid
graph LR
    subgraph "Compiler Detection"
        CLANG_CONFIG[":compiler_clang"]
        GCC_CONFIG[":compiler_gcc"] 
        MSVC_CONFIG[":compiler_msvc"]
        EMSCRIPTEN_CONFIG[":compiler_emscripten"]
    end
    
    subgraph "Flag Sets"
        CLANG_FLAGS["CLANG_ONLY_COPTS<br/>-Wthread-safety-analysis"]
        GCC_FLAGS["CLANG_GCC_COPTS<br/>-Wunused, -Wextra-semi"]
        MSVC_FLAGS["No additional warnings"]
        WASM_FLAGS["-march=rv64gcv1p0<br/>-menable-experimental-extensions"]
    end
    
    subgraph "Output Libraries"
        HWY_LIB["//:hwy"]
    end
    
    CLANG_CONFIG --> CLANG_FLAGS
    GCC_CONFIG --> GCC_FLAGS  
    MSVC_CONFIG --> MSVC_FLAGS
    EMSCRIPTEN_CONFIG --> WASM_FLAGS
    
    CLANG_FLAGS --> HWY_LIB
    GCC_FLAGS --> HWY_LIB
    MSVC_FLAGS --> HWY_LIB
    WASM_FLAGS --> HWY_LIB
```

Sources: [BUILD:25-68](), [BUILD:71-119]()

## Continuous Integration Pipeline

Highway's CI system validates builds across a comprehensive matrix of compilers, architectures, and build systems using GitHub Actions.

**CI/CD Workflow Architecture**  

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["git push"]
        PR["Pull Request"]
    end
    
    subgraph "Build Matrix Jobs"
        CMAKE_JOB["cmake workflow<br/>build_test.yml"]
        MULTIARCH_JOB["multiarch workflow<br/>multiarch.yml"]
        MESON_JOB["meson workflow<br/>meson_build_test.yml"]
    end
    
    subgraph "Test Environments"
        UBUNTU_22["Ubuntu 22.04<br/>GCC 9-12, Clang 11-15"]
        UBUNTU_24["Ubuntu 24.04<br/>GCC 14, Clang 16-19"]
        FOREIGN_ARCH["Foreign Architectures<br/>ARM, PPC, RISC-V, LoongArch"]
        WINDOWS["Windows<br/>Clang-cl"]
    end
    
    PUSH --> CMAKE_JOB
    PR --> CMAKE_JOB
    
    CMAKE_JOB --> UBUNTU_22
    CMAKE_JOB --> UBUNTU_24  
    MULTIARCH_JOB --> FOREIGN_ARCH
    MESON_JOB --> WINDOWS
```

**Compiler Matrix Testing**

The main build workflow tests multiple compiler versions with different C++ standards. For instance, it disables certain AVX3 targets on Clang 16+ to work around specific compiler crashes [.github/workflows/build_test.yml:156-161]().

**Multi-Architecture Testing**

| Runner | Architectures | Method |
|--------|---------------|--------|
| `ubuntu-22.04` | `armv7`, `ppc64le` | `run-on-arch-action` (QEMU) |
| `ubuntu-24.04-arm` | `aarch64` | Native Execution |
| `ubuntu-24.04` | `loongarch64` | Cross-tools + `qemu-loongarch64` |

Sources: [.github/workflows/build_test.yml:23-199](), [.github/workflows/multiarch.yml:13-126](), [.github/workflows/meson_build_test.yml:11-175]()

## Test Infrastructure Integration

The build system integrates with Highway's comprehensive test suite, supporting both GoogleTest-based and standalone testing modes.

**Test Utilities**

| File | Purpose |
|------|---------|
| `hwy/tests/hwy_gtest.h` | Integration with GoogleTest |
| `hwy/tests/test_util-inl.h` | SIMD-specific test helpers |
| `hwy/tests/test_util.cc` | Common test implementation logic |

**Test Execution**

In CI, tests are executed via `ctest` [.github/workflows/build_test.yml:144]() or `meson test` [.github/workflows/meson_build_test.yml:62](). For foreign architectures like LoongArch64, a `CMAKE_CROSSCOMPILING_EMULATOR` (QEMU) is used to run the binaries [.github/workflows/multiarch.yml:123]().

Sources: [meson.build:188-196](), [.github/workflows/multiarch.yml:123-125]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakeLists.txt.in](CMakeLists.txt.in)
- [WORKSPACE](WORKSPACE)
- [hwy/contrib/sort/BUILD](hwy/contrib/sort/BUILD)
- [hwy/contrib/thread_pool/futex.h](hwy/contrib/thread_pool/futex.h)
- [libhwy-contrib.pc.in](libhwy-contrib.pc.in)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [subprojects/gtest.wrap](subprojects/gtest.wrap)

</details>



This document explains Highway's build system configuration, covering the primary CMake build system, secondary Bazel support, and the Meson alternative. It details the `HWY_EXPORT` compilation mechanism, target detection, and packaging infrastructure.

## Build System Overview

Highway supports multiple build systems with CMake as the primary system. Bazel provides integration for Google-ecosystem projects, and Meson offers a modern alternative with strict dependency management. The build systems handle target detection, compiler flag management, and library configuration across diverse architectures.

```mermaid
graph TD
    subgraph "Build Systems"
        CMAKE["CMake<br/>(Primary)"]
        BAZEL["Bazel<br/>(Secondary)"] 
        MESON["Meson<br/>(Alternative)"]
    end
    
    subgraph "Configuration Sources"
        CMAKELISTS["CMakeLists.txt"]
        BUILDFILE["BUILD"]
        MESONFILE["meson.build"]
        PKGCONFIG["*.pc.in files"]
    end
    
    subgraph "Output Libraries"
        LIBHWY["libhwy<br/>(Core SIMD)"]
        LIBCONTRIB["libhwy_contrib<br/>(Algorithms)"]
        LIBTEST["libhwy_test<br/>(Test utilities)"]
    end
    
    subgraph "Target Configuration"
        HWYTARGETS["HWY_TARGETS<br/>Compile-time selection"]
        FOREACH["foreach_target.h<br/>Multi-compilation"]
        EXPORT["HWY_EXPORT<br/>Dynamic dispatch"]
    end
    
    CMAKE --> CMAKELISTS
    BAZEL --> BUILDFILE
    MESON --> MESONFILE
    CMAKE --> PKGCONFIG
    
    CMAKELISTS --> LIBHWY
    CMAKELISTS --> LIBCONTRIB  
    CMAKELISTS --> LIBTEST
    
    HWYTARGETS --> FOREACH
    FOREACH --> EXPORT
    EXPORT --> LIBHWY
    
    BUILDFILE --> LIBHWY
    BUILDFILE --> LIBCONTRIB
    
    MESONFILE --> LIBHWY
    MESONFILE --> LIBCONTRIB
```

Sources: [CMakeLists.txt:18-89](), [BUILD:140-198](), [meson.build:1-15]()

## Primary Build System (CMake)

### Core Configuration Options

Highway's CMake build provides extensive configuration through cache variables that control compilation, features, and target platforms.

| Option | Default | Description |
|--------|---------|-------------|
| `HWY_WARNINGS_ARE_ERRORS` | `OFF` | Add `-Werror` flag for CI/testing [CMakeLists.txt:80]() |
| `HWY_CMAKE_HEADER_ONLY` | `OFF` | Enable header-only build mode [CMakeLists.txt:83]() |
| `HWY_ENABLE_CONTRIB` | `ON` | Include contrib algorithms library [CMakeLists.txt:85]() |
| `HWY_ENABLE_EXAMPLES` | `ON` | Build example programs [CMakeLists.txt:86]() |
| `HWY_ENABLE_INSTALL` | `ON` | Install library and headers [CMakeLists.txt:87]() |
| `HWY_ENABLE_TESTS` | `ON` | Enable test building [CMakeLists.txt:88]() |
| `HWY_TEST_STANDALONE` | MSVC? ON : OFF | Disable GoogleTest dependency [CMakeLists.txt:90-94]() |

### Architecture-Specific Options

Highway provides targeted compiler flag configuration for different architectures, particularly important for enabling SIMD instruction sets.

```mermaid
graph LR
    subgraph "Architecture Options"
        ARM7["HWY_CMAKE_ARM7<br/>ARMv7 + NEON"]
        SSE2["HWY_CMAKE_SSE2<br/>32-bit x86 baseline"]  
        RVV["HWY_CMAKE_RVV<br/>RISC-V Vector"]
    end
    
    subgraph "Generated Flags"
        ARMFLAGS["-march=armv7-a<br/>-mfpu=neon-vfpv4<br/>-mfloat-abi=hard"]
        X86FLAGS["-msse2<br/>-mfpmath=sse"]
        RVVFLAGS["-march=rv64gcv1p0<br/>-menable-experimental-extensions"]
    end
    
    ARM7 --> ARMFLAGS
    SSE2 --> X86FLAGS
    RVV --> RVVFLAGS
```

Sources: [CMakeLists.txt:69-77](), [BUILD:113-116]()

## Secondary Build System (Bazel)

### Compiler Detection and Configuration

Bazel build configuration uses `config_setting` rules to detect compilers and platforms, enabling conditional compilation flags.

```mermaid
graph TD
    subgraph "Compiler Detection"
        CLANG["compiler_clang"]
        CLANGCL["compiler_clangcl"] 
        MSVC["compiler_msvc"]
        GCC["compiler_gcc"]
        EMSCRIPTEN["compiler_emscripten"]
    end
    
    subgraph "Flag Selection"
        CLANGFLAGS["CLANG_ONLY_COPTS"]
        CLANGCLFLAGS["CLANG_OR_CLANGCL_OPTS"]
        GCCFLAGS["CLANG_GCC_COPTS"]
        MSVCFLAGS["[] (minimal)"]
    end
    
    subgraph "Platform Flags"
        RISCVFLAGS["-march=rv64gcv1p0<br/>-menable-experimental-extensions"]
    end
    
    CLANG --> CLANGFLAGS
    CLANGCL --> CLANGCLFLAGS
    GCC --> GCCFLAGS
    MSVC --> MSVCFLAGS
    
    EMSCRIPTEN --> RISCVFLAGS
```

Sources: [BUILD:25-68](), [BUILD:106-119]()

### Target Configuration and Textual Headers

Bazel organizes Highway into libraries with conditional inclusion of platform-specific headers. Many SIMD implementation files are marked as `textual_hdrs` because they are included multiple times by `foreach_target.h` or are influenced by configuration macros.

The main `hwy` library includes:
- **`srcs`**: [hwy/abort.cc](), [hwy/aligned_allocator.cc](), [hwy/per_target.cc](), [hwy/print.cc](), [hwy/targets.cc]() [BUILD:142-148]()
- **`textual_hdrs`**: Includes architecture-specific files like `hwy/ops/arm_neon-inl.h`, `hwy/ops/x86_avx3-inl.h`, and `hwy/ops/rvv-inl.h` [BUILD:163-197]()

## Meson Build System

The Meson build provides a modern alternative, with configuration options defined in `meson_options.txt`.

### Key Meson Options
- `contrib`: Include `hwy/contrib/` [meson_options.txt:1]()
- `tests`: Enable HWY tests [meson_options.txt:3]()
- `disable_futex`: Disable futex for `thread_pool` [meson_options.txt:7]()

### Dependency Handling
Meson automatically detects requirements such as `threads` and `atomic`. For RISC-V, it checks for `__riscv_xlen` to determine the architecture width [meson.build:46-72]().

## HWY_EXPORT Compilation System

Highway's `HWY_EXPORT` mechanism enables dynamic dispatch by compiling functions multiple times for different SIMD targets.

```mermaid
graph TD
    subgraph "Source Code"
        USERCODE["User Function<br/>in HWY_NAMESPACE"]
        EXPORT["HWY_EXPORT(FunctionName)"]
        DISPATCH["HWY_DYNAMIC_DISPATCH(FunctionName)"]
    end
    
    subgraph "Compilation Process"
        FOREACH["foreach_target.h<br/>Multi-target compilation"]
        TARGETS["HWY_TARGETS<br/>Target selection"]
        NAMESPACES["Target-specific namespaces<br/>N_SSE2, N_AVX2, N_AVX3, etc."]
    end
    
    subgraph "Runtime Dispatch"
        TABLE["Function Pointer Table<br/>HighwayDispatchTable"]
        CHOOSE["ChooseAndCall<br/>Runtime target selection"]
    end
    
    subgraph "Generated Code"
        SSE2FUNC["N_SSE2::FunctionName"]
        AVX2FUNC["N_AVX2::FunctionName"] 
        AVX3FUNC["N_AVX3::FunctionName"]
        FALLBACK["Fallback implementation"]
    end
    
    USERCODE --> FOREACH
    EXPORT --> TABLE
    DISPATCH --> CHOOSE
    
    FOREACH --> TARGETS
    TARGETS --> NAMESPACES
    
    NAMESPACES --> SSE2FUNC
    NAMESPACES --> AVX2FUNC
    NAMESPACES --> AVX3FUNC
    NAMESPACES --> FALLBACK
    
    TABLE --> SSE2FUNC
    TABLE --> AVX2FUNC
    TABLE --> AVX3FUNC
    TABLE --> FALLBACK
```

Sources: [BUILD:168-174](), [hwy/contrib/thread_pool/futex.h:151-202]()

## Threading and Futex Configuration

Highway's `thread_pool` and other contrib modules rely on synchronization primitives. The build system detects the availability of `WaitOnAddress` on Windows or `SYS_futex` on Linux.

- **Windows Synchronization**: If `WaitOnAddress` is available, `HWY_HAVE_WIN32_SYNCHRONIZATION_LIB` is set [CMakeLists.txt:133-155]().
- **Futex Support**: Can be manually disabled via `HWY_DISABLE_FUTEX` [CMakeLists.txt:158-163]().
- **Fallback**: If futexes are unavailable, the system falls back to `NanoSleep` or C++20 `std::atomic::wait` [hwy/contrib/thread_pool/futex.h:23-25]().

## Installation and Packaging

### pkg-config Integration

Highway generates `.pc` files for dependency management:
- `libhwy.pc`: Core SIMD library.
- `libhwy-contrib.pc`: Additions like dot product, image, math, and sort [libhwy-contrib.pc.in:6-11]().

These files communicate required thread flags and library links (e.g., `-lhwy_contrib @HWY_THREAD_LIBS@`) to consumers [libhwy-contrib.pc.in:9-10]().

### Versioning
The project version is defined as `1.4.0` [CMakeLists.txt:39](), [meson.build:4]().

Sources: [CMakeLists.txt:39-45](), [meson.build:1-6](), [libhwy-contrib.pc.in:1-11]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_test.yml](.github/workflows/build_test.yml)
- [.github/workflows/docs_pages_workflow.yml](.github/workflows/docs_pages_workflow.yml)
- [.github/workflows/meson_build_test.yml](.github/workflows/meson_build_test.yml)
- [.github/workflows/multiarch.yml](.github/workflows/multiarch.yml)
- [docs/buildDocs.sh](docs/buildDocs.sh)
- [g3doc/release_testing_process.md](g3doc/release_testing_process.md)
- [run_tests.bat](run_tests.bat)
- [run_tests.sh](run_tests.sh)

</details>



This document describes Highway's continuous integration (CI) infrastructure, which automatically builds and tests the library across multiple platforms, architectures, compilers, and build systems. The CI system ensures code quality and compatibility across Highway's supported targets before changes are merged.

For information about build system configuration options, see [Build Configuration](#5.1). For details about the testing framework used within CI, see [Testing Framework](#4).

## CI Architecture Overview

Highway's CI infrastructure consists of multiple GitHub Actions workflows that provide comprehensive testing coverage across different dimensions:

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        BT["build_test.yml<br/>Main CI Workflow"]
        MA["multiarch.yml<br/>Foreign Architecture Testing"]
        MB["meson_build_test.yml<br/>Alternative Build System"]
        DP["docs_pages_workflow.yml<br/>Documentation CI"]
    end
    
    subgraph "Local Testing Scripts"
        RS["run_tests.sh<br/>Comprehensive Linux Testing"]
        RB["run_tests.bat<br/>Windows Testing"]
    end
    
    subgraph "Testing Dimensions"
        COMP["Compilers<br/>Clang 11-19, GCC 9-14"]
        ARCH["Architectures<br/>x86, ARM, PPC, RISC-V, s390x, LoongArch64"]
        OS["Operating Systems<br/>Ubuntu 22.04/24.04, Windows"]
        STD["C++ Standards<br/>C++11, C++17, C++20, C++23"]
        BUILD["Build Systems<br/>CMake, Bazel, Meson"]
    end
    
    subgraph "Execution Environments"
        NATIVE["Native Runners<br/>x86_64, AArch64"]
        QEMU["QEMU Emulation<br/>Cross-architecture"]
        DOCKER["Docker Containers<br/>Multi-distro testing"]
    end
    
    BT --> COMP
    BT --> OS
    BT --> STD
    BT --> BUILD
    
    MA --> ARCH
    MA --> QEMU
    MA --> DOCKER
    
    MB --> BUILD
    MB --> NATIVE
    
    DP --> DOCKER
    
    RS --> COMP
    RS --> ARCH
    RS --> QEMU
    
    RB --> OS
    
    style BT fill:#f9f9f9
    style MA fill:#f9f9f9
    style MB fill:#f9f9f9
```

Sources: [.github/workflows/build_test.yml](), [.github/workflows/multiarch.yml](), [.github/workflows/meson_build_test.yml](), [.github/workflows/docs_pages_workflow.yml](), [run_tests.sh](), [run_tests.bat]()

## Main CI Workflow

The primary CI workflow is defined in `build_test.yml` and runs on every push and pull request. It provides the core testing matrix:

### Compiler and Platform Matrix

```mermaid
graph TD
    subgraph "Ubuntu 22.04 Matrix"
        U2204["ubuntu-22.04"]
        
        subgraph "Clang Versions"
            C11["Clang-11<br/>C++17"]
            C12["Clang-12<br/>C++17"] 
            C13["Clang-13<br/>C++17"]
            C14["Clang-14<br/>C++17"]
            C15["Clang-15<br/>C++17"]
            C15_20["Clang-15<br/>C++20"]
            C15_32["Clang-15<br/>x86_32"]
        end
        
        subgraph "GCC Versions"
            G9["GCC-9<br/>C++17 -ftrapv"]
            G10["GCC-10<br/>C++17 -ftrapv"]
            G11["GCC-11<br/>C++17 -ftrapv"]
            G11_20["GCC-11<br/>C++20 -ftrapv"]
            G12["GCC-12<br/>C++11 -ftrapv"]
            G12_20["GCC-12<br/>C++20 -ftrapv"]
            G12_32["GCC-12<br/>x86_32 -ftrapv"]
        end
    end
    
    subgraph "Ubuntu 24.04 Matrix"
        U2404["ubuntu-24.04"]
        
        subgraph "Newer Versions"
            C16["Clang-16<br/>C++17"]
            C17["Clang-17<br/>C++17"]
            C18["Clang-18<br/>C++17"]
            C18_23["Clang-18<br/>C++23"]
            C19["Clang-19<br/>C++17"]
            G13["GCC-13<br/>C++17 -ftrapv"]
            G13_23["GCC-13<br/>C++23 -ftrapv"]
            G14["GCC-14<br/>C++17 -ftrapv"]
        end
    end
    
    subgraph "Build Configuration"
        CMAKE["CMAKE_BUILD_PARALLEL_LEVEL=2"]
        CTEST["CTEST_PARALLEL_LEVEL=2"]
        WERROR["HWY_WARNINGS_ARE_ERRORS=ON"]
    end
    
    U2204 --> C11
    U2204 --> C15_32
    U2204 --> G9
    U2204 --> G12_32
    
    U2404 --> C16
    U2404 --> C19
    U2404 --> G13
    U2404 --> G14
    
    CMAKE --> WERROR
    CTEST --> WERROR
```

The workflow includes specific compiler flags and workarounds:
- **x86_32 builds**: Use `-m32 -DHWY_DISABLED_TARGETS=0x1FF -DHWY_BROKEN_TARGETS=0x1FF` to disable AVX3 targets [build_test.yml:70-71, 123-124]().
- **GCC builds**: Include `-ftrapv` flag to catch integer overflow [build_test.yml:78, 85, 92, 99, 106, 115, 123]().
- **Clang 16+ builds**: Disable `AVX3_SPR/AVX3_ZEN4` targets with `-DHWY_DISABLED_TARGETS=0x58` to work around compiler crashes [build_test.yml:160, 171, 182, 193]().

Sources: [.github/workflows/build_test.yml:23-226]()

### Bazel Support

The workflow also includes Bazel build verification using `bazelisk`:

```mermaid
graph LR
    BAZEL_JOB["bazel job"]
    SETUP["setup-bazelisk@v3.0.0"]
    CACHE["actions/cache Bazel cache"]
    BUILD["bazel build //..."]
    
    BAZEL_JOB --> SETUP
    SETUP --> CACHE
    CACHE --> BUILD
```

Sources: [.github/workflows/build_test.yml:227-244]()

## Multi-Architecture Testing

The `multiarch.yml` workflow handles testing on foreign architectures using emulation and native runners:

### Architecture Testing Matrix

```mermaid
graph TB
    subgraph "QEMU Emulated Architectures"
        QEMU_ARCH["uraimo/run-on-arch-action@v3.1.0"]
        
        subgraph "Emulated Targets"
            ARMv7["armv7<br/>ubuntu_latest<br/>-Wno-psabi<br/>-DHWY_CMAKE_ARM7:BOOL=ON"]
            PPC64LE["ppc64le<br/>ubuntu_latest"]
        end
    end
    
    subgraph "Native ARM64 Runners"
        ARM64_NATIVE["ubuntu-24.04-arm"]
        
        subgraph "Native ARM64 Matrix"
            ARM64_CLANG["Clang-18<br/>C++17"]
            ARM64_GCC["GCC-14<br/>C++17 -ftrapv"]
        end
    end
    
    subgraph "LoongArch64 Cross-compilation"
        LOONG_CROSS["LoongArch64 cross-tools"]
        LOONG_ENV["/opt/cross-tools"]
        LOONG_QEMU["qemu-loongarch64 -cpu max"]
    end
    
    subgraph "Build System"
        NINJA["Ninja generator"]
        SYSTEM_GTEST["HWY_SYSTEM_GTEST=ON"]
        PARALLEL["CMAKE_BUILD_PARALLEL_LEVEL=2"]
    end
    
    QEMU_ARCH --> ARMv7
    QEMU_ARCH --> PPC64LE
    
    ARM64_NATIVE --> ARM64_CLANG  
    ARM64_NATIVE --> ARM64_GCC
    
    LOONG_CROSS --> LOONG_ENV
    LOONG_ENV --> LOONG_QEMU
    
    ARMv7 --> NINJA
    PPC64LE --> NINJA
    ARM64_CLANG --> SYSTEM_GTEST
    ARM64_GCC --> SYSTEM_GTEST
    LOONG_QEMU --> PARALLEL
```

Sources: [.github/workflows/multiarch.yml:13-126]()

## Meson Build System Testing

The `meson_build_test.yml` workflow validates the alternative Meson build system across multiple platforms:

### Meson Testing Strategy

```mermaid
graph TB
    subgraph "Ubuntu 22.04 Jammy"
        JAMMY["ubuntu-22.04"]
        JAMMY_SETUP["pipx install meson"]
        
        subgraph "Jammy Matrix"
            JAMMY_CLANG["Clang-15 C++17<br/>-DHWY_DISABLED_TARGETS=0x59d8"]
            JAMMY_GCC["GCC-12 C++17<br/>-ftrapv -DHWY_DISABLED_TARGETS=0x59d8"]
        end
    end
    
    subgraph "Ubuntu 24.04 Noble"
        NOBLE["ubuntu-24.04"]
        
        subgraph "Noble Matrix"
            NOBLE_CLANG["Clang-18 C++17<br/>-DHWY_DISABLED_TARGETS=0x59d8"]
            NOBLE_GCC["GCC-14 C++17<br/>-ftrapv -DHWY_DISABLED_TARGETS=0x59d8"]
        end
        
        subgraph "Noble ARM64"
            ARM64["ubuntu-24.04-arm"]
            ARM64_GCC14["GCC-14 C++17<br/>-DHWY_DISABLED_TARGETS=0x318c0000"]
        end
    end
    
    subgraph "Windows"
        WIN2022["windows-2022"]
        WIN_CLANG["LLVM clang-cl C++20<br/>/DHWY_DISABLED_TARGETS=0x59d8"]
        WIN_VSENV["-Dvsenv=true"]
    end
    
    subgraph "Meson Configuration"
        MESON_ARGS["-Dwarning_level=2<br/>-Dbuildtype=debugoptimized"]
        TARGET_LIST["hwy_list_targets executable"]
        TEST_PARALLEL["meson test -j 2 --print-errorlogs"]
    end
    
    JAMMY --> JAMMY_SETUP
    JAMMY_SETUP --> JAMMY_CLANG
    JAMMY_SETUP --> JAMMY_GCC
    
    NOBLE --> NOBLE_CLANG
    NOBLE --> NOBLE_GCC
    
    ARM64 --> ARM64_GCC14
    
    WIN2022 --> WIN_CLANG
    WIN_CLANG --> WIN_VSENV
    
    MESON_ARGS --> TARGET_LIST
    TARGET_LIST --> TEST_PARALLEL
```

Sources: [.github/workflows/meson_build_test.yml:11-205]()

## Local Testing Scripts

### Comprehensive Linux Testing

The `run_tests.sh` script provides extensive local testing across multiple configurations, including cross-compilation for various architectures:

```mermaid
graph TD
    subgraph "Native x86_64 Testing"
        RELEASE["Release Build<br/>CMAKE_BUILD_TYPE=Release"]
        DEBUG_CLANG["Debug Clang 17<br/>CMAKE_BUILD_TYPE=Debug"]
        X86_32["32-bit GCC<br/>i686-linux-gnu-gcc"]
        GCC_LOOP["GCC versions 11, 12, 13<br/>Release builds"]
    end
    
    subgraph "Cross-Compilation Matrix"
        ARM7["Armv7 GCC-11<br/>-DHWY_CMAKE_ARM7:BOOL=ON"]
        ARM8["Armv8 GCC-11<br/>aarch64-linux-gnu-gcc"]
        PPC_GCC["POWER GCC-12<br/>powerpc64le-linux-gnu-gcc"]
        PPC_CLANG["POWER Clang-17<br/>-Wno-error=pass-failed"]
        PPC_BE["POWER Big Endian GCC-11<br/>powerpc64-linux-gnu"]
        S390_Z14["IBM Z14<br/>-march=z14 -mzvector"]
        S390_Z15["IBM Z15<br/>-march=z15 -mzvector"]
        RVV["RISC-V GCC-15<br/>riscv64-linux-gnu-gcc"]
    end
    
    subgraph "QEMU Environment"
        QEMU_LD["QEMU_LD_PREFIX"]
        QEMU_EMU["DCMAKE_CROSSCOMPILING_EMULATOR"]
    end
    
    RELEASE --> DEBUG_CLANG
    DEBUG_CLANG --> X86_32
    X86_32 --> GCC_LOOP
    
    GCC_LOOP --> ARM7
    ARM7 --> ARM8
    ARM8 --> PPC_GCC
    PPC_GCC --> PPC_CLANG
    PPC_CLANG --> PPC_BE
    PPC_BE --> S390_Z14
    S390_Z14 --> S390_Z15
    S390_Z15 --> RVV
    
    ARM7 --> QEMU_LD
    PPC_GCC --> QEMU_EMU
    S390_Z15 --> QEMU_EMU
    RVV --> QEMU_EMU
```

Key configuration details in `run_tests.sh`:
- **Z14/Z15**: Disables specific targets to force static compilation of the target under test: `-DHWY_DISABLED_TARGETS="(HWY_SCALAR|HWY_EMU128|HWY_Z15)"` [run_tests.sh:77, 84]().
- **RISC-V**: Uses QEMU CPU `max` for full RVV support [run_tests.sh:91]().
- **QEMU Prefix**: Sets `QEMU_LD_PREFIX` for various architectures to locate shared libraries [run_tests.sh:38, 45, 52, 60, 68, 75, 82, 89]().

Sources: [run_tests.sh:1-96]()

### Windows Testing

The `run_tests.bat` script provides a simple build and test loop for Windows environments using the Ninja generator [run_tests.bat:8]().

Sources: [run_tests.bat:1-21]()

## Release Testing Process

The release testing process involves both automated CI and manual verification steps before a release is signed and published.

### Release Testing Flow

```mermaid
graph TD
    subgraph "Verification Steps"
        CI_PASS["All CI workflows pass"]
        MANUAL_WIN["run_tests.bat on Windows host"]
        MANUAL_LINUX["run_tests.sh on Linux host"]
        WASM_TEST["Manual WASM/WASM_EMU256 testing"]
        LIBJXL["Check libjxl build actions"]
    end
    
    subgraph "Version Updates"
        VERSION_FILES["Update version in:<br/>base.h, CMakeLists.txt,<br/>meson.build, MODULE.bazel"]
        DEBIAN_LOG["Prepend to debian/changelog"]
    end
    
    subgraph "Release Signing"
        GIT_ARCHIVE["git archive --prefix=highway-X.Y.Z/"]
        GPG_SIGN["gpg --armor --detach-sign"]
        RELEASE_ATTACH["Attach .tar.gz and .asc to release"]
    end
    
    CI_PASS --> MANUAL_WIN
    MANUAL_WIN --> MANUAL_LINUX
    MANUAL_LINUX --> WASM_TEST
    WASM_TEST --> LIBJXL
    
    LIBJXL --> VERSION_FILES
    VERSION_FILES --> DEBIAN_LOG
    
    DEBIAN_LOG --> GIT_ARCHIVE
    GIT_ARCHIVE --> GPG_SIGN
    GPG_SIGN --> RELEASE_ATTACH
```

The process includes checking integration with downstream projects like `libjxl` [g3doc/release_testing_process.md:17-18](). Version numbers must be updated in multiple build system files: `CMakeLists.txt`, `meson.build`, and `MODULE.bazel` [g3doc/release_testing_process.md:25-27]().

Sources: [g3doc/release_testing_process.md:1-38]()

## Documentation CI

Highway uses a dedicated workflow `docs_pages_workflow.yml` to build and deploy documentation to GitHub Pages.

- **Environment**: Runs in a `debian:bookworm-slim` container [docs_pages_workflow.yml:14]().
- **Build Script**: Executes `docs/buildDocs.sh` [docs_pages_workflow.yml:30]().
- **Mechanism**: Uses Sphinx to build HTML from multiple branches and pushes the result to the `gh-pages` branch [docs/buildDocs.sh:86, 110, 152]().

Sources: [.github/workflows/docs_pages_workflow.yml:1-32](), [docs/buildDocs.sh:1-158]()

---

# Page: Utility Libraries

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [hwy/contrib/math/fast_math-inl.h](hwy/contrib/math/fast_math-inl.h)
- [hwy/contrib/math/math-inl.h](hwy/contrib/math/math-inl.h)
- [hwy/contrib/math/math_hyper_test.cc](hwy/contrib/math/math_hyper_test.cc)
- [hwy/contrib/math/math_test.cc](hwy/contrib/math/math_test.cc)
- [hwy/contrib/math/math_trig_test.cc](hwy/contrib/math/math_trig_test.cc)
- [hwy/contrib/sort/BUILD](hwy/contrib/sort/BUILD)
- [hwy/contrib/sort/sort_test.cc](hwy/contrib/sort/sort_test.cc)
- [hwy/contrib/sort/vqsort-inl.h](hwy/contrib/sort/vqsort-inl.h)

</details>



Highway provides a set of high-performance libraries and contrib modules built on top of its core SIMD abstraction. These utilities enable developers to leverage SIMD acceleration for complex algorithms—such as sorting, transcendental math, and parallel task distribution—without implementing architecture-specific logic from scratch.

## Relationship to Core Highway

Highway's utility libraries sit above the core SIMD layer. While the core focuses on providing a unified API for vector operations (e.g., `Add`, `Mul`, `TableLookup`), the utility libraries apply these operations to solve higher-level computational problems. Many of these utilities are located in the `hwy/contrib/` directory and are conditionally included based on build configuration.

Sources: [CMakeLists.txt:215-224](), [BUILD:140-198]()

## Highway Utility Library Architecture

The following diagram illustrates how the utility libraries bridge the gap between low-level SIMD intrinsics and high-level application logic.

**Utility Library Component Hierarchy**
```mermaid
flowchart TB
    subgraph "Application Layer"
        APP["User Application"]
    end

    subgraph "Utility & Contrib Layer"
        VQSORT["VQSort Library<br/>(hwy/contrib/sort)"]
        MATH["SIMD Math<br/>(hwy/contrib/math)"]
        TPOOL["ThreadPool<br/>(hwy/contrib/thread_pool)"]
        ALGO["Contrib Algorithms<br/>(hwy/contrib/algo)"]
    end

    subgraph "Highway Core SIMD Layer"
        HWY_OPS["Vector Operations API<br/>(hwy/ops/*)"]
        HWY_DISPATCH["Dispatch Mechanism<br/>(HWY_DYNAMIC_DISPATCH)"]
        HWY_MEM["Memory Management<br/>(AlignedAllocator)"]
    end

    APP --> VQSORT & MATH & TPOOL & ALGO
    VQSORT --> HWY_OPS & HWY_DISPATCH
    MATH --> HWY_OPS
    TPOOL --> HWY_MEM
    ALGO --> HWY_OPS
```
Sources: [hwy/contrib/sort/vqsort-inl.h:100-106](), [hwy/contrib/math/math-inl.h:28-32](), [hwy/contrib/sort/sort_test.cc:27-43]()

## Core Utility Libraries

### [Vectorized QuickSort (VQSort)](#6.1)
VQSort is a high-performance sorting library that uses SIMD partitioning and sorting networks. It supports various data types including 16-bit to 128-bit integers and floats, as well as Key-Value pairs. It combines a vectorized quicksort with a heap-sort fallback for worst-case O(n log n) performance.

**Key Code Entities:**
- `hwy::VQSort`: Main entry point for sorting.
- `hwy::detail::BaseCase`: Uses sorting networks for small sub-arrays [hwy/contrib/sort/vqsort-inl.h:102-105]().
- `hwy::detail::HeapSort`: Fallback algorithm for guaranteed complexity [hwy/contrib/sort/vqsort-inl.h:161-189]().

For details, see [Vectorized QuickSort (VQSort)](#6.1).

### [SIMD Math Functions](#6.2)
This library provides vectorized versions of standard transcendental functions. It includes both high-accuracy implementations (typically < 2-4 ULP) and fast approximations.

**Key Code Entities:**
- `hwy::HWY_NAMESPACE::Exp`, `Log`, `Sin`, `Cos`: Vectorized math operations [hwy/contrib/math/math-inl.h:160-232]().
- `hwy::HWY_NAMESPACE::FastLogRangeReduction`: Internal helper for fast approximations [hwy/contrib/math/fast_math-inl.h:64-109]().

For details, see [SIMD Math Functions](#6.2).

### [Thread Pool](#6.3)
The `ThreadPool` utility provides a work-stealing parallel execution framework. It is designed to minimize synchronization overhead when distributing SIMD workloads across multiple CPU cores.

**Key Code Entities:**
- `hwy::ThreadPool`: Manages worker threads and task distribution.
- `hwy::ThreadPool::Run`: Parallel-for equivalent that executes closures across the pool.

For details, see [Thread Pool](#6.3).

### [Memory Management](#6.4)
Highway provides utilities for managing SIMD-aligned memory, which is critical for performance on many architectures.

**Key Code Entities:**
- `hwy::AlignedAllocator`: STL-compatible allocator that ensures `HWY_ALIGNMENT` [hwy/aligned_allocator.h:27-40]().
- `hwy::AllocateAligned`: Function for manual aligned allocations.

For details, see [Memory Management](#6.4).

### [Loop Unrolling Framework](#6.5)
The `Unroller` system provides a structured way to write vectorized loops that handle tail processing and masking automatically, reducing boilerplate in performance-critical code.

For details, see [Loop Unrolling Framework](#6.5).

### [Environment Detection](#6.6)
Utilities for detecting the compiler, OS, and hardware features (like CPUID on x86) to enable target-specific optimizations.

**Key Code Entities:**
- `hwy::SupportedTargets`: Returns the bitmask of targets supported by the current CPU.
- `hwy::x86_cpuid.h`: Low-level x86 feature detection [hwy/x86_cpuid.h:1-20]().

For details, see [Environment Detection](#6.6).

### [Additional Contrib Algorithms](#6.7)
A collection of miscellaneous vectorized algorithms including bit packing, dot products, and image processing helpers.

**Key Modules:**
- `hwy/contrib/bit_pack`: SIMD-accelerated bit packing/unpacking [CMakeLists.txt:220]().
- `hwy/contrib/dot`: Vectorized dot product implementations [CMakeLists.txt:221]().
- `hwy/contrib/image`: SIMD-optimized image buffers and conversions [CMakeLists.txt:222]().

For details, see [Additional Contrib Algorithms](#6.7).

## Component Association Diagram

This diagram maps high-level utility concepts to specific code files and entities.

**Conceptual to Code Mapping**
```mermaid
graph LR
    subgraph "Utility Concept"
        SORT["Vectorized Sorting"]
        TRIG["Trigonometry"]
        ALLOC["Aligned Memory"]
        PAR["Parallelism"]
    end

    subgraph "Code Entity"
        VQS["vqsort-inl.h<br/>VQSort()"]
        MATH_INL["math-inl.h<br/>Sin(), Cos()"]
        AL_ALOC["aligned_allocator.h<br/>AlignedAllocator"]
        TP_H["thread_pool.h<br/>ThreadPool"]
    end

    SORT --- VQS
    TRIG --- MATH_INL
    ALLOC --- AL_ALOC
    PAR --- TP_H
```
Sources: [hwy/contrib/sort/vqsort-inl.h:19-50](), [hwy/contrib/math/math-inl.h:160-172](), [hwy/aligned_allocator.h:27-35](), [hwy/contrib/sort/sort_test.cc:27-31]()

## Feature Support Matrix

| Utility | SIMD Required | Dynamic Dispatch | Contrib Module |
| :--- | :---: | :---: | :---: |
| **VQSort** | Yes | Yes | Yes |
| **Math Functions** | Yes | Yes | Yes |
| **ThreadPool** | No | No | Yes |
| **AlignedAllocator** | Recommended | No | No (Core) |
| **Bit Packing** | Yes | Yes | Yes |

Sources: [CMakeLists.txt:215-230](), [BUILD:140-207]()

---

# Page: Vectorized QuickSort (VQSort)

# Vectorized QuickSort (VQSort)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/contrib/sort/README.md](hwy/contrib/sort/README.md)
- [hwy/contrib/sort/algo-inl.h](hwy/contrib/sort/algo-inl.h)
- [hwy/contrib/sort/bench_parallel.cc](hwy/contrib/sort/bench_parallel.cc)
- [hwy/contrib/sort/bench_sort.cc](hwy/contrib/sort/bench_sort.cc)
- [hwy/contrib/sort/result-inl.h](hwy/contrib/sort/result-inl.h)
- [hwy/contrib/sort/shared-inl.h](hwy/contrib/sort/shared-inl.h)
- [hwy/contrib/sort/sort_test.cc](hwy/contrib/sort/sort_test.cc)
- [hwy/contrib/sort/sorting_networks-inl.h](hwy/contrib/sort/sorting_networks-inl.h)
- [hwy/contrib/sort/traits-inl.h](hwy/contrib/sort/traits-inl.h)
- [hwy/contrib/sort/traits128-inl.h](hwy/contrib/sort/traits128-inl.h)
- [hwy/contrib/sort/vqsort-inl.h](hwy/contrib/sort/vqsort-inl.h)
- [hwy/contrib/sort/vqsort.cc](hwy/contrib/sort/vqsort.cc)
- [hwy/contrib/sort/vqsort.h](hwy/contrib/sort/vqsort.h)
- [hwy/contrib/sort/vqsort_128a.cc](hwy/contrib/sort/vqsort_128a.cc)
- [hwy/contrib/sort/vqsort_128d.cc](hwy/contrib/sort/vqsort_128d.cc)
- [hwy/contrib/sort/vqsort_f32a.cc](hwy/contrib/sort/vqsort_f32a.cc)
- [hwy/contrib/sort/vqsort_f32d.cc](hwy/contrib/sort/vqsort_f32d.cc)
- [hwy/contrib/sort/vqsort_f64a.cc](hwy/contrib/sort/vqsort_f64a.cc)
- [hwy/contrib/sort/vqsort_f64d.cc](hwy/contrib/sort/vqsort_f64d.cc)
- [hwy/contrib/sort/vqsort_i32a.cc](hwy/contrib/sort/vqsort_i32a.cc)
- [hwy/contrib/sort/vqsort_i32d.cc](hwy/contrib/sort/vqsort_i32d.cc)
- [hwy/contrib/sort/vqsort_i64a.cc](hwy/contrib/sort/vqsort_i64a.cc)
- [hwy/contrib/sort/vqsort_i64d.cc](hwy/contrib/sort/vqsort_i64d.cc)
- [hwy/contrib/sort/vqsort_kv128a.cc](hwy/contrib/sort/vqsort_kv128a.cc)
- [hwy/contrib/sort/vqsort_kv128d.cc](hwy/contrib/sort/vqsort_kv128d.cc)

</details>



VQSort is a high-performance, SIMD-accelerated sorting library built on Highway's portable SIMD abstractions. It implements an optimized quicksort variant that achieves efficient sorting across x86, ARM, and RISC-V architectures through vectorized operations and specialized algorithms for different data characteristics.

## Purpose and Overview

VQSort provides three core sorting functions (`VQSort`, `VQPartialSort`, `VQSelect`) with extensive optimization for different data types and array sizes. The implementation combines:

- **Adaptive algorithm selection** - sorting networks for small arrays, vectorized quicksort for large arrays. [hwy/contrib/sort/vqsort-inl.h:1883-2041]()
- **Comprehensive type support** - integers, floats, key-value pairs, and 128-bit keys. [hwy/contrib/sort/vqsort.h:43-98]()
- **Multiple operation modes** - full sort, partial sort (first k elements), and selection (nth element). [hwy/contrib/sort/algo-inl.h:210-223]()
- **Benchmarking infrastructure** - performance measurement and algorithm comparison framework. [hwy/contrib/sort/bench_sort.cc:69-136]()
- **Traits-based abstraction** - unified interface across different data types and sort orders. [hwy/contrib/sort/traits-inl.h:38-61]()

VQSort integrates with Highway's dispatch system to automatically select optimal SIMD implementations for the target architecture. [hwy/contrib/sort/vqsort-inl.h:108-110]()

Sources: [hwy/contrib/sort/vqsort-inl.h:17-85](), [hwy/contrib/sort/algo-inl.h:176-207](), [hwy/contrib/sort/vqsort.h:20-25]()

## Algorithm Design

VQSort combines several techniques to achieve high performance across different data sizes and distributions:

1. **Sorting networks** for small arrays (very efficient for fixed-size sorting). [hwy/contrib/sort/vqsort-inl.h:244-559]()
2. **Vectorized partitioning** for larger arrays (core of the algorithm). [hwy/contrib/sort/vqsort-inl.h:617-924]()
3. **Special case detection** for arrays with few unique values. [hwy/contrib/sort/vqsort-inl.h:928-978]()
4. **HeapSort fallback** for certain edge cases (to avoid worst-case behavior). [hwy/contrib/sort/vqsort-inl.h:130-189]()

### VQSort Algorithm Workflow

```mermaid
flowchart TD
    VQSortEntry["VQSort(keys, num_keys, order)"] --> HandleSpecialCases["HandleSpecialCases()"]
    HandleSpecialCases --> |"num_keys <= 1"| Return1["Return immediately"]
    HandleSpecialCases --> |"small array"| BaseCase["BaseCase(d, st, keys, num_lanes, buf)"]
    HandleSpecialCases --> |"large array"| MaybePartitionTwoValue["MaybePartitionTwoValue()"]
    
    MaybePartitionTwoValue --> |"two-value detected"| TwoValuePartition["Partition and recurse"]
    MaybePartitionTwoValue --> |"normal case"| DrawSamples["DrawSamples(d, st, keys, num_lanes, buf, state)"]
    
    DrawSamples --> SortSamples["SortSamples(d, st, buf)"]
    SortSamples --> ChoosePivotByRank["ChoosePivotByRank(d, st, buf)"]
    ChoosePivotByRank --> Partition["Partition(d, st, keys, num, pivot, buf)"]
    
    Partition --> RecurseLeft["Recurse(left_partition)"]
    Partition --> RecurseRight["Recurse(right_partition)"]
    
    RecurseLeft --> HandleSpecialCases
    RecurseRight --> HandleSpecialCases
    
    BaseCase --> SortingNetworks["Sort2To2, Sort3To4, Sort8Rows, Sort16Rows"]
    
    Return1 --> End([End])
    TwoValuePartition --> End
    SortingNetworks --> End
```
Sources: [hwy/contrib/sort/vqsort-inl.h:1883-2041](), [hwy/contrib/sort/vqsort-inl.h:572-607](), [hwy/contrib/sort/vqsort-inl.h:1406-1471]()

## Core Components Architecture

VQSort implements a modular architecture with distinct components for different sorting scenarios.

### Component Interaction Diagram
```mermaid
classDiagram
    class VQSortFunctions {
        +VQSort(keys, num_keys, order)
        +VQPartialSort(keys, num_keys, k_keys, order)
        +VQSelect(keys, num_keys, k_keys, order)
    }
    
    class BaseCase {
        +BaseCase(d, st, keys, num_lanes, buf)
        +Sort2To2(), Sort3To4()
        +Sort8Rows(), Sort16Rows()
    }
    
    class PartitioningSystem {
        +Partition(d, st, keys, num, pivot, buf)
        +PartitionRightmost()
        +StoreLeftRight(), StoreRightAndBuf()
    }
    
    class HeapSortFallbacks {
        +HeapSort(st, lanes, num_lanes)
        +HeapPartialSort(), HeapSelect()
        +SiftDown()
    }
    
    class SamplingAndPivots {
        +DrawSamples(d, st, keys, num_lanes, buf, state)
        +SortSamples(d, st, buf)
        +ChoosePivotByRank(d, st, buf)
    }
    
    class TraitsSystem {
        +SharedTraits~Traits~
        +TraitsLane~Order~, Traits128~Order~
        +Compare(), SetKey(), Swap()
    }
    
    VQSortFunctions --> BaseCase: "small arrays"
    VQSortFunctions --> PartitioningSystem: "large arrays" 
    VQSortFunctions --> HeapSortFallbacks: "fallback cases"
    PartitioningSystem --> SamplingAndPivots: "pivot selection"
    VQSortFunctions --> TraitsSystem: "type abstraction"
    BaseCase --> TraitsSystem: "type abstraction"
    PartitioningSystem --> TraitsSystem: "type abstraction"
```
Sources: [hwy/contrib/sort/vqsort-inl.h:130-238](), [hwy/contrib/sort/vqsort-inl.h:609-924](), [hwy/contrib/sort/traits-inl.h:38-61](), [hwy/contrib/sort/vqsort-inl.h:1406-1471]()

## Traits System

The traits system provides a unified interface for different data types and sort orders through template specialization. It abstracts the difference between single-lane keys (e.g., `uint32_t`) and multi-lane keys (e.g., `uint128_t`).

| Trait Class | Purpose | Key Methods |
|-------------|---------|-------------|
| `SharedTraits<Traits>` | Base abstraction for common logic | `SortPairsDistance2()`, `SortPairsReverse8()` [hwy/contrib/sort/sorting_networks-inl.h:43-74]() |
| `TraitsLane<Order>` | Single-lane keys (8/16/32/64-bit) | `LanesPerKey() = 1` [hwy/contrib/sort/traits-inl.h:159-160]() |
| `Traits128<Order>` | 128-bit keys or Key-Value pairs | `LanesPerKey() = 2` [hwy/contrib/sort/traits128-inl.h:45]() |
| `OrderAscending<T>` | Ascending sort order | `Compare(a, b)` [hwy/contrib/sort/traits-inl.h:207]() |
| `OrderDescending<T>` | Descending sort order | `Compare(a, b)` [hwy/contrib/sort/traits-inl.h:234]() |

### Traits Usage Pattern
```mermaid
graph TD
    UserCall["VQSort(int64_t* keys, n, SortAscending())"] --> MakeTraits["detail::MakeTraits~int64_t, SortAscending~"]
    MakeTraits --> SharedTraits["detail::SharedTraits~TraitsLane~OrderAscending~int64_t~~~"]
    SharedTraits --> LanesPerKey["st.LanesPerKey() returns 1"]
    SharedTraits --> Compare["st.Compare(d, a, b) calls OrderAscending::Compare"]
    SharedTraits --> SetKey["st.SetKey(d, ptr) loads vector from ptr"]
```
Sources: [hwy/contrib/sort/traits-inl.h:38-250](), [hwy/contrib/sort/traits128-inl.h:43-126](), [hwy/contrib/sort/sorting_networks-inl.h:42-74]()

### Sorting Networks

Sorting networks are fixed comparison sequences that efficiently sort small arrays. VQSort implements optimized SIMD sorting networks for arrays of different sizes by treating the input as a matrix of rows and columns. [hwy/contrib/sort/vqsort-inl.h:244-559]()

- `Sort2`, `Sort4`, `Sort8`, `Sort16`: Standard networks for independent columns. [hwy/contrib/sort/sorting_networks-inl.h:81-189]()
- `Merge8x2`, `Merge8x4`, `Merge16x2`, `Merge16x4`: Hybrid bitonic/odd-even merging networks. [hwy/contrib/sort/sorting_networks-inl.h:202-217]()

Sources: [hwy/contrib/sort/sorting_networks-inl.h:81-217](), [hwy/contrib/sort/vqsort-inl.h:345-559]()

### Vectorized Partitioning Implementation

The `Partition` function implements the core quicksort operation using SIMD-optimized techniques to divide arrays around a pivot value. It uses `kPartitionUnroll = 4` to process multiple vectors per loop iteration. [hwy/contrib/sort/shared-inl.h:73]()

### Partition Algorithm Flow
```mermaid
flowchart TD
    PartitionEntry["Partition(d, st, keys, num, pivot, buf)"] --> PartitionRightmost["PartitionRightmost(d, st, keys, num, pivot, bufL, writeR, buf)"]
    PartitionRightmost --> ProcessVectors["Process vectors from right:\nCompressStore left/right elements"]
    ProcessVectors --> SetupMainLoop["Setup main loop indices:\nwriteL=0, remaining=writeR-writeL"]
    
    SetupMainLoop --> MainLoop["Main partition loop:\nwhile(readL != readR)"]
    MainLoop --> CapacityCheck["Check capacityL vs kUnroll*N"]
    CapacityCheck --> |"capacityL > kUnroll*N"| LoadFromRight["Load 4 vectors from readR\nreadR -= kUnroll*N"]
    CapacityCheck --> |"capacityL <= kUnroll*N"| LoadFromLeft["Load 4 vectors from readL\nreadL += kUnroll*N"]
    
    LoadFromRight --> StoreLeftRight4["StoreLeftRight4(d, st, v0,v1,v2,v3, pivot, keys, writeL, remaining)"]
    LoadFromLeft --> StoreLeftRight4
    StoreLeftRight4 --> MainLoop
    
    MainLoop --> |"Loop complete"| FinalVectors["Process final 4 vectors:\nStoreLeftRight + StoreRightAndBuf"]
    FinalVectors --> CopyBuffer["CopyBytes(buf, keys+writeL, bufL*sizeof(T))"]
    CopyBuffer --> ReturnPartitionPoint["Return writeL + bufL"]
```
Sources: [hwy/contrib/sort/vqsort-inl.h:617-924](), [hwy/contrib/sort/vqsort-inl.h:930-1174](), [hwy/contrib/sort/shared-inl.h:73-94]()

### Pivot Selection and Randomness

VQSort uses a sampling approach to choose a pivot, which helps avoid $O(N^2)$ worst-case performance on pre-sorted data. [hwy/contrib/sort/vqsort-inl.h:1406-1471]()

- **Secure Seeding**: Uses `getrandom` (Linux) or `CryptGenRandom` (Windows) to initialize the random generator state. [hwy/contrib/sort/vqsort.cc:93-112]()
- **Random Generator**: Implements a fast 64-bit random generator (`RandomBits`) based on SFC. [hwy/contrib/sort/shared-inl.h:29-39]()
- **Pivot Selection**: `DrawSamples` pulls samples into a buffer, `SortSamples` sorts them via a network, and `ChoosePivotByRank` selects the median. [hwy/contrib/sort/vqsort-inl.h:1406-1471]()

Sources: [hwy/contrib/sort/vqsort.cc:93-112](), [hwy/contrib/sort/shared-inl.h:29-39](), [hwy/contrib/sort/vqsort-inl.h:1406-1471]()

## Benchmarking Framework

VQSort includes a comprehensive benchmarking system for performance analysis and algorithm comparison across various data distributions.

### Benchmark Components
| Component | Function | Purpose |
|-----------|----------|---------|
| `AlgoForBench()` | Returns algorithms | Compare VQSort vs `IPS4O`, `PDQ`, `StdSort`, etc. [hwy/contrib/sort/algo-inl.h:234-266]() |
| `GenerateInput()` | Create test data | Test on `kUniform8`, `kUniform16`, `kUniform32`. [hwy/contrib/sort/algo-inl.h:109-114]() |
| `SummarizeMeasurements()` | Process timing data | Calculates trimmed mean of sort times. [hwy/contrib/sort/result-inl.h:39-49]() |
| `BenchAllColdSort()` | Cold-start benchmarks | Measures performance with flushed caches. [hwy/contrib/sort/bench_sort.cc:69-136]() |
| `BenchPartition()` | Micro-benchmark | Measures raw partitioning throughput. [hwy/contrib/sort/bench_sort.cc:140-185]() |

Sources: [hwy/contrib/sort/bench_sort.cc:69-185](), [hwy/contrib/sort/algo-inl.h:109-266](), [hwy/contrib/sort/result-inl.h:39-83]()

## Testing and Verification Framework

VQSort includes rigorous verification to ensure SIMD results match reference scalar algorithms.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TestSortIota` | Identity test | Verifies sort on already ordered sequences. [hwy/contrib/sort/sort_test.cc:64-78]() |
| `ReferenceSortVerifier` | Equivalence check | Compares VQSort output against `std::sort` or `pdqsort`. [hwy/contrib/sort/result-inl.h:103-193]() |
| `SortOrderVerifier` | Property check | Verifies $a[i] \le a[i+1]$ and checksum/min/max consistency. [hwy/contrib/sort/result-inl.h:203-284]() |
| `InputStats` | Integrity check | Detects duplicated or lost values via bit-sum and min/max. [hwy/contrib/sort/algo-inl.h:129-175]() |

Sources: [hwy/contrib/sort/sort_test.cc:64-166](), [hwy/contrib/sort/result-inl.h:103-284](), [hwy/contrib/sort/algo-inl.h:129-175]()

## Usage Examples

VQSort provides a simple interface while managing dynamic dispatch internally. [hwy/contrib/sort/vqsort.h:43-98]()

```cpp
#include "hwy/contrib/sort/vqsort.h"

void Example(uint32_t* data, size_t n) {
  // Full sort (Ascending)
  hwy::VQSort(data, n, hwy::SortAscending());

  // Partial sort (First 100 elements)
  hwy::VQPartialSort(data, n, 100, hwy::SortAscending());

  // Selection (Find 50th percentile / median element)
  hwy::VQSelect(data, n, n/2, hwy::SortAscending());
}
```

Sources: [hwy/contrib/sort/vqsort.h:43-150](), [hwy/contrib/sort/sort_test.cc:64-78]()

---

# Page: SIMD Math Functions

# SIMD Math Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/bit_set.h](hwy/bit_set.h)
- [hwy/bit_set_test.cc](hwy/bit_set_test.cc)
- [hwy/contrib/math/fast_math-inl.h](hwy/contrib/math/fast_math-inl.h)
- [hwy/contrib/math/math-inl.h](hwy/contrib/math/math-inl.h)
- [hwy/contrib/math/math_hyper_test.cc](hwy/contrib/math/math_hyper_test.cc)
- [hwy/contrib/math/math_tan_test.cc](hwy/contrib/math/math_tan_test.cc)
- [hwy/contrib/math/math_test.cc](hwy/contrib/math/math_test.cc)
- [hwy/contrib/math/math_trig_test.cc](hwy/contrib/math/math_trig_test.cc)
- [hwy/contrib/sort/print_network.cc](hwy/contrib/sort/print_network.cc)
- [hwy/contrib/sort/sort_unit_test.cc](hwy/contrib/sort/sort_unit_test.cc)

</details>



This document covers Highway's vectorized mathematical functions library, which provides SIMD implementations of transcendental and other mathematical operations with specified accuracy guarantees. These functions are located in the `hwy/contrib/math/` directory and offer vectorized alternatives to standard library math functions like `std::exp`, `std::sin`, `std::log`, etc.

For information about the core Highway SIMD operations API, see [Vector Operations API](#2.3). For details about Highway's testing framework, see [Test Infrastructure](#4.1).

## Function Categories and Interface

Highway's math library provides vectorized implementations across several mathematical function categories, each with documented accuracy bounds measured in Units in the Last Place (ULP).

### Transcendental Function Categories

```mermaid
graph TB
    subgraph "Exponential Functions"
        EXP["Exp<br/>e^x<br/>ULP ≤ 1"]
        EXP2["Exp2<br/>2^x<br/>ULP ≤ 2"]  
        EXPM1["Expm1<br/>e^x - 1<br/>ULP ≤ 4"]
    end
    
    subgraph "Logarithmic Functions"
        LOG["Log<br/>ln(x)<br/>ULP ≤ 4"]
        LOG10["Log10<br/>log₁₀(x)<br/>ULP ≤ 2"]
        LOG2["Log2<br/>log₂(x)<br/>ULP ≤ 2"]
        LOG1P["Log1p<br/>ln(1+x)<br/>ULP ≤ 2"]
    end
    
    subgraph "Trigonometric Functions"
        SIN["Sin<br/>sin(x)<br/>ULP ≤ 3"]
        COS["Cos<br/>cos(x)<br/>ULP ≤ 3"]
        TAN["Tan<br/>tan(x)<br/>ULP ≤ 3"]
        SINCOS["SinCos<br/>sin(x), cos(x)<br/>ULP ≤ 1"]
        ATAN["Atan<br/>arctan(x)<br/>ULP ≤ 3"]
        ATAN2["Atan2<br/>atan2(y,x)<br/>Handles edge cases"]
        ASIN["Asin<br/>arcsin(x)<br/>ULP ≤ 2"]
        ACOS["Acos<br/>arccos(x)<br/>ULP ≤ 2"]
    end
    
    subgraph "Hyperbolic Functions"
        SINH["Sinh<br/>sinh(x)<br/>ULP ≤ 4"]
        TANH["Tanh<br/>tanh(x)<br/>ULP ≤ 4"]
        ASINH["Asinh<br/>arcsinh(x)<br/>ULP ≤ 3"]
        ACOSH["Acosh<br/>arccosh(x)<br/>ULP ≤ 3"]
        ATANH["Atanh<br/>arctanh(x)<br/>ULP ≤ 3"]
    end
    
    subgraph "Other Functions"
        HYPOT["Hypot<br/>√(a² + b²)<br/>ULP ≤ 4"]
        CBRT["Cbrt<br/>∛x<br/>ULP ≤ 6"]
    end
```

Sources: [hwy/contrib/math/math-inl.h:34-367]()

### Function Template Interface

All math functions follow a consistent template interface pattern, typically providing both an `HWY_INLINE` version for production and an `HWY_NOINLINE` `Call*` variant to prevent compiler folding during microbenchmarks.

```mermaid
graph LR
    subgraph "Function Interface Pattern"
        TEMPLATE["template&lt;class D, class V&gt;<br/>HWY_INLINE V FunctionName(D d, V x)"]
        CALL["template&lt;class D, class V&gt;<br/>HWY_NOINLINE V CallFunctionName(const D d, VecArg&lt;V&gt; x)"]
        
        TEMPLATE --> CALL
        CALL --> |"Prevents inlining<br/>for benchmarking"| IMPL["Implementation"]
    end
    
    subgraph "Example: Exp Function"
        EXP_DECL["Exp(D d, V x)<br/>Lines 182-183"]
        EXP_CALL["CallExp(const D d, VecArg&lt;V&gt; x)<br/>Lines 184-187"]
    end
```

Sources: [hwy/contrib/math/math-inl.h:42-47](), [hwy/contrib/math/math-inl.h:182-187]()

## Implementation Architecture

The math functions are implemented using a layered architecture with specialized implementations for different floating-point precisions and polynomial approximation methods.

### Implementation Structure

```mermaid
graph TB
    subgraph "Public API Layer"
        PUBLIC["Public Functions<br/>Exp, Sin, Log, etc."]
    end
    
    subgraph "Implementation Layer"
        IMPL_NS["impl namespace"]
        ESTRIN["Estrin Polynomial<br/>Evaluation"]
        
        subgraph "Type-Specific Implementations"
            FLOAT_IMPL["Float32 Implementations<br/>FastExpImpl&lt;float&gt;<br/>Lines 119-160"]
            DOUBLE_IMPL["Float64 Implementations<br/>FastExpImpl&lt;double&gt;<br/>Lines 163-205"]
        end
    end
    
    subgraph "Fast Math Layer"
        FAST["fast_math-inl.h<br/>Approximations"]
        RED["FastLogRangeReduction<br/>Lines 64-109"]
    end
    
    PUBLIC --> IMPL_NS
    IMPL_NS --> ESTRIN
    IMPL_NS --> FLOAT_IMPL
    IMPL_NS --> DOUBLE_IMPL
    IMPL_NS --> FAST
    FAST --> RED
```

Sources: [hwy/contrib/math/fast_math-inl.h:64-205](), [hwy/contrib/math/math-inl.h:372-1304]()

### Fast Math Approximations

Highway provides a "fast math" subset in `fast_math-inl.h` that prioritizes speed over strict ULP guarantees. These often use simplified range reduction or lower-degree polynomials.

*   **FastLogRangeReduction**: Normalizes input `x` to `y` in `[0.707, 1.414]` and extracts the exponent. It includes optional subnormal handling [hwy/contrib/math/fast_math-inl.h:64-109]().
*   **ReduceAngleTan**: Port of SIMD angle reduction for tangent functions [hwy/contrib/math/fast_math-inl.h:36-58]().

Sources: [hwy/contrib/math/fast_math-inl.h:36-109]()

## Range Reduction and Reconstruction

Many transcendental functions use range reduction to map inputs to a smaller domain where polynomial approximation is more accurate.

### Exponential Function Implementation Pattern

```mermaid
graph LR
    subgraph "Exp Function Flow"
        INPUT["Input x"]
        REDUCE["Range Reduction<br/>x = q*ln(2) + r"]
        POLY["Polynomial Approx<br/>exp(r) ≈ P(r)"]
        RECON["Reconstruction<br/>exp(x) = 2^q * exp(r)"]
        OUTPUT["Vector Result"]
        
        INPUT --> REDUCE
        REDUCE --> POLY
        POLY --> RECON
        RECON --> OUTPUT
    end
    
    subgraph "Implementation Entities"
        F_EXP["FastExpImpl&lt;T&gt;"]
        POW2I["Pow2I<br/>Computes 2^x (int)<br/>Lines 128-132"]
        EXP_RED["ExpReduce<br/>Extended precision ln2<br/>Lines 144-151"]
    end
```

Sources: [hwy/contrib/math/fast_math-inl.h:128-151](), [hwy/contrib/math/math-inl.h:818-972]()

## Testing and Accuracy Verification

Highway's math functions undergo rigorous accuracy testing with ULP (Units in the Last Place) error measurement.

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Framework Structure"
        TEST_MAIN["math_test.cc<br/>Main test file"]
        TEST_MATH["TestMath Template<br/>Lines 76-151"]
        ULP_CALC["ComputeUlpDelta<br/>Line 138"]
    end
    
    subgraph "Target Specific Handling"
        EXCESS["HWY_MATH_TEST_EXCESS_PRECISION<br/>Handles x87 80-bit issues<br/>Lines 49-74"]
        ARM_V7["ARMv7 Subnormal Flush<br/>Line 132"]
    end
    
    TEST_MAIN --> TEST_MATH
    TEST_MATH --> ULP_CALC
    TEST_MATH --> EXCESS
    TEST_MATH --> ARM_V7
```

Sources: [hwy/contrib/math/math_test.cc:49-151]()

### Test Parameters and Ranges

The library tests functions against a scalar reference (typically `std::` math functions) over specified ranges:

| Function | Type | Min Range | Max Range | Max ULP |
| :--- | :--- | :--- | :--- | :--- |
| `Exp` | f32 | `-FLT_MAX` | `104` | 1 |
| `Log` | f32 | `0` | `FLT_MAX` | 4 |
| `Cos` | f64 | `-39000` | `39000` | 3 (23 on MinGW) |
| `Tan` | f32 | `-1e4` | `1e4` | 3 |

Sources: [hwy/contrib/math/math_test.cc:159-181](), [hwy/contrib/math/math_trig_test.cc:160-166](), [hwy/contrib/math/math_tan_test.cc:74-139]()

### Relative Error Testing
For functions where ULP is not the primary metric (like fast approximations), `TestMathRelative` is used to measure the maximum relative error percentage [hwy/contrib/math/math_tan_test.cc:141-185]().

## Usage Patterns and Integration

### Typical Usage Example
Math functions are designed to be called within a `HWY_NAMESPACE`.

```cpp
#include "hwy/highway.h"
#include "hwy/contrib/math/math-inl.h"

HWY_BEFORE_NAMESPACE();
namespace project {
namespace HWY_NAMESPACE {
namespace hn = hwy::HWY_NAMESPACE;

void Compute(const float* HWY_RESTRICT in, float* HWY_RESTRICT out, size_t count) {
  const hn::ScalableTag<float> d;
  for (size_t i = 0; i < count; i += hn::Lanes(d)) {
    auto v = hn::Load(d, in + i);
    auto res = hn::Exp(d, v); // Vectorized exp
    hn::Store(res, d, out + i);
  }
}
}
}
HWY_AFTER_NAMESPACE();
```

Sources: [hwy/contrib/math/math-inl.h:182-183](), [hwy/contrib/math/math_test.cc:32-42]()

### Performance Considerations
*   **Subnormal Handling**: Functions like `Log` and `Cbrt` have a `kHandleSubnormals` template parameter. Setting this to `false` can improve performance if inputs are known to be normalized [hwy/contrib/math/math-inl.h:152-153]().
*   **Estrin Evaluation**: The library uses Estrin's method for polynomial evaluation, which increases instruction-level parallelism compared to Horner's method [hwy/contrib/math/math-inl.h:374-560]().

Sources: [hwy/contrib/math/math-inl.h:152-560]()

---

# Page: Thread Pool

# Thread Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt.in](CMakeLists.txt.in)
- [hwy/auto_tune.h](hwy/auto_tune.h)
- [hwy/auto_tune_test.cc](hwy/auto_tune_test.cc)
- [hwy/contrib/thread_pool/futex.h](hwy/contrib/thread_pool/futex.h)
- [hwy/contrib/thread_pool/spin.h](hwy/contrib/thread_pool/spin.h)
- [hwy/contrib/thread_pool/spin_test.cc](hwy/contrib/thread_pool/spin_test.cc)
- [hwy/contrib/thread_pool/thread_pool.cc](hwy/contrib/thread_pool/thread_pool.cc)
- [hwy/contrib/thread_pool/thread_pool.h](hwy/contrib/thread_pool/thread_pool.h)
- [hwy/contrib/thread_pool/thread_pool_test.cc](hwy/contrib/thread_pool/thread_pool_test.cc)
- [hwy/contrib/thread_pool/topology.cc](hwy/contrib/thread_pool/topology.cc)
- [hwy/contrib/thread_pool/topology.h](hwy/contrib/thread_pool/topology.h)
- [hwy/contrib/thread_pool/topology_test.cc](hwy/contrib/thread_pool/topology_test.cc)
- [hwy/perf_counters_test.cc](hwy/perf_counters_test.cc)
- [hwy/tests/complex_arithmetic_test.cc](hwy/tests/complex_arithmetic_test.cc)
- [hwy/x86_cpuid.h](hwy/x86_cpuid.h)
- [libhwy-contrib.pc.in](libhwy-contrib.pc.in)

</details>



The Thread Pool in Highway provides a highly efficient parallel-for implementation designed for workloads with thousands of fork-join operations. It focuses on minimizing scheduling overhead and reducing latency in parallel processing, making it particularly well-suited for SIMD workloads that benefit from multi-threading. The implementation emphasizes efficiency, avoiding locks, minimizing atomic operations, eliminating false sharing, and utilizing sophisticated work-stealing algorithms.

## Overview and Architecture

The thread pool is designed around a minimal set of components that work together to provide efficient parallel execution. At its core, it allows running user-defined tasks across a configurable number of worker threads, with automatic load balancing.

**Thread Pool Architecture**

```mermaid
classDiagram
    class ThreadPool {
        -pool_Worker* workers_
        -pool_Tasks tasks_
        -pool_Config config_
        -std_vector_thread threads_
        -AutoTuneT auto_tune_[2]
        -PoolWaitMode wait_mode_
        +ThreadPool(size_t num_threads)
        +Run(uint64_t begin, uint64_t end, closure)
        +SetWaitMode(PoolWaitMode mode)
        +NumWorkers() size_t
        +MaxThreads() size_t
    }
    
    class poolWorker["pool::Worker"] {
        -atomic_uint64_t my_begin_
        -atomic_uint64_t my_end_
        -atomic_uint32_t wait_epoch_
        -atomic_uint32_t barrier_epoch_
        -array_uint32_t_kMaxVictims victims_
        -Config next_config_
        -uint32_t worker_epoch_
        +WorkerReserveTask() uint64_t
        +SetRange(uint64_t begin, uint64_t end)
        +AdvanceWorkerEpoch() uint32_t
    }
    
    class poolTasks["pool::Tasks"] {
        -atomic_uint64_t begin_
        -atomic_uint64_t end_
        -atomic_RunFunc func_
        -atomic_const_void_ptr opaque_
        +Set(uint64_t begin, uint64_t end, closure)
        +WorkerRun(Worker* worker)
        +DivideRangeAmongWorkers()
    }
    
    class poolConfig["pool::Config"] {
        +SpinType spin_type
        +WaitType wait_type
        +AllCandidates(PoolWaitMode) vector_Config
        +ToString() string
    }
    
    class poolShuffledIota["pool::ShuffledIota"] {
        -uint32_t coprime_
        +Next(uint32_t current, Divisor64) uint32_t
        +CoprimeNonzero(uint32_t a, uint32_t b) bool
        +FindAnotherCoprime(uint32_t size, uint32_t start) uint32_t
    }
    
    ThreadPool "1" *-- "n+1" poolWorker : contains
    ThreadPool "1" *-- "1" poolTasks : contains
    ThreadPool "1" *-- "1" poolConfig : uses
    poolWorker "n" -- "1" poolShuffledIota : uses_for_work_stealing
    poolWorker "n" -- "1" poolTasks : executes
```

Sources: [hwy/contrib/thread_pool/thread_pool.h:682-1017](), [hwy/contrib/thread_pool/thread_pool.h:239-353](), [hwy/contrib/thread_pool/thread_pool.h:394-527](), [hwy/contrib/thread_pool/thread_pool.h:190-235](), [hwy/contrib/thread_pool/thread_pool.h:95-155]()

## Core Components

### 1. ThreadPool

The main class that orchestrates parallel execution. It creates and manages worker threads, distributes tasks, and handles synchronization.

Key responsibilities:
- Creating and managing worker threads using `pool::WorkerLifecycle` [hwy/contrib/thread_pool/thread_pool.h:1101-1162]()
- Auto-tuning wait strategies using `AutoTune<pool::Config>` [hwy/contrib/thread_pool/thread_pool.h:823-870]()
- Distributing tasks among workers via `pool::Tasks` [hwy/contrib/thread_pool/thread_pool.h:425-442]()
- Managing different `PoolWaitMode` configurations (spin vs block) [hwy/contrib/thread_pool/thread_pool.h:82-82]()

```mermaid
flowchart TD
    subgraph "ThreadPool Lifecycle"
        Init["Constructor:\nWorkerLifecycle::Init()\nSpawn std::thread instances"]
        Run["Run(begin, end, closure):\nAuto-tune or RunWithoutAutotune"]
        SetWait["SetWaitMode(mode):\nUpdate auto_tune_ and SendConfig"]
        Destroy["Destructor:\nSend exit signal via Run\nthread.join() all threads"]
    end
    
    Init --> Run
    Run --> Run
    Run --> SetWait
    SetWait --> Run
    Run --> Destroy
```

Sources: [hwy/contrib/thread_pool/thread_pool.h:748-771](), [hwy/contrib/thread_pool/thread_pool.h:823-870](), [hwy/contrib/thread_pool/thread_pool.h:804-808](), [hwy/contrib/thread_pool/thread_pool.h:774-789]()

### 2. pool::Worker

Represents the state of a worker thread, including its assigned work range and synchronization primitives.

Each worker:
- Maintains atomic work range (`my_begin_`, `my_end_`) for task assignment [hwy/contrib/thread_pool/thread_pool.h:245-246]()
- Contains epoch counters for synchronization (`wait_epoch_`, `barrier_epoch_`) [hwy/contrib/thread_pool/thread_pool.h:247-248]()
- Stores a randomized `victims_` array for work stealing using `ShuffledIota` [hwy/contrib/thread_pool/thread_pool.h:254-266]()
- Aligned to `HWY_ALIGNMENT` to avoid false sharing [hwy/contrib/thread_pool/thread_pool.h:240-240]()

Sources: [hwy/contrib/thread_pool/thread_pool.h:239-353]()

### 3. pool::Tasks

Manages the function to be executed and the range of tasks using atomic storage for lock-free access.

Key responsibilities:
- Stores function pointer (`func_`) and closure (`opaque_`) atomically [hwy/contrib/thread_pool/thread_pool.h:516-517]()
- Divides work via `DivideRangeAmongWorkers()` static method [hwy/contrib/thread_pool/thread_pool.h:425-442]()
- Implements work execution in `WorkerRun()` with stealing logic [hwy/contrib/thread_pool/thread_pool.h:450-474]()
- Uses `CallClosure<Closure>` template for type-erased function calls [hwy/contrib/thread_pool/thread_pool.h:402-409]()

Sources: [hwy/contrib/thread_pool/thread_pool.h:394-527]()

### 4. Synchronization and Low-Latency Spin Locks

Highway provides advanced synchronization primitives in `spin.h` and `futex.h`.

**Synchronization Code Entity Map**

```mermaid
graph LR
    subgraph "Code Entities"
        TP["ThreadPool::Run"]
        BBR["pool::Barrier"]
        WTP["pool::WaitType"]
        SPN["hwy::SpinPause"]
        SMX["hwy::SpinMonitorX"]
        SUM["hwy::SpinUMonitor"]
        FTX["hwy::BlockUntilDifferent"]
    end

    TP -->|Uses| BBR
    BBR -->|Configured by| WTP
    WTP -->|Selects| SPN
    WTP -->|Selects| SMX
    WTP -->|Selects| SUM
    WTP -->|Selects| FTX
```

- **Futex-based blocking**: `BlockUntilDifferent` provides cross-platform kernel-level waiting (Linux `SYS_futex`, Windows `WaitOnAddress`, Apple `__ulock_wait`) [hwy/contrib/thread_pool/futex.h:151-224]().
- **Advanced Spinning**: `spin.h` implements power-efficient spin locks using modern CPU instructions:
    - `SpinMonitorX`: Uses AMD Zen2+ `monitorx`/`mwaitx` for C1-state waiting [hwy/contrib/thread_pool/spin.h:150-206]().
    - `SpinUMonitor`: Uses Intel SPR+ `umonitor`/`umwait` for C0.2-state waiting [hwy/contrib/thread_pool/spin.h:215-272]().
    - `SpinPause`: Standard fallback using the `pause` instruction [hwy/contrib/thread_pool/spin.h:119-142]().

Sources: [hwy/contrib/thread_pool/spin.h:19-27](), [hwy/contrib/thread_pool/spin.h:72-112](), [hwy/contrib/thread_pool/futex.h:19-25]()

## Topology and CPU Detection

The thread pool is topology-aware, allowing it to optimize for cache locality.

- **Topology Detection**: `topology.cc` detects packages, clusters (cliques of cores sharing cache), and NUMA nodes [hwy/contrib/thread_pool/topology.h:63-104]().
- **Thread Affinity**: Supports pinning threads to specific logical processors via `SetThreadAffinity` [hwy/contrib/thread_pool/topology.h:46-55]().
- **Cache Information**: `DataCaches()` provides detailed L1/L2/L3 parameters including associativity and sharing [hwy/contrib/thread_pool/topology.h:114-137]().

Sources: [hwy/contrib/thread_pool/topology.cc:200-230](), [hwy/contrib/thread_pool/topology.h:63-104]()

## Wait Modes and Configuration

The thread pool offers configurable wait strategies through `pool::Config` and auto-tuning:

### Wait Modes (`PoolWaitMode`)

1. **Block Mode (`kBlock`)**: Uses `WaitBlock` policy with futex for blocking, reducing CPU usage but higher wake latency [hwy/contrib/thread_pool/thread_pool.h:82-82]().
2. **Spin Mode (`kSpin`)**: Uses spin-wait policies (`WaitSpin1`, `WaitSpinSeparate`) for lower latency but higher CPU consumption [hwy/contrib/thread_pool/thread_pool.h:82-82]().

### Configuration Auto-Tuning

The `AutoTune<pool::Config>` system automatically selects optimal configurations using `CostDistribution` to estimate the central tendency of execution times while mitigating noise and outliers via Winsorization [hwy/auto_tune.h:50-104]().

Sources: [hwy/contrib/thread_pool/thread_pool.h:78-79](), [hwy/contrib/thread_pool/thread_pool.h:160-181](), [hwy/auto_tune.h:72-98]()

## Execution Flow

The thread pool executes tasks in parallel using the following flow:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Workers as "Worker Threads"
    
    Main->>Main: Create ThreadPool
    Main->>Workers: Spawn worker threads
    Workers->>Workers: Initialize and wait
    
    loop For each parallel section
        Main->>Main: Set up task closure
        Main->>Tasks: Set(begin, end, closure)
        Main->>Workers: Divide work among workers
        Main->>Workers: Wake workers
        Workers->>Workers: Process tasks + steal work
        Main->>Main: Process tasks on main thread
        Workers->>Main: Notify completion (barrier)
        Main->>Main: Continue to next section
    end
    
    Main->>Workers: Send exit signal
    Workers->>Workers: Exit thread function
    Main->>Main: Join threads
```

Sources: [hwy/contrib/thread_pool/thread_pool.h:1101-1162](), [hwy/contrib/thread_pool/thread_pool.h:942-976]()

## Work Stealing

Load balancing is achieved through work stealing implemented in `Tasks::WorkerRunWithStealing()` using `pool::ShuffledIota` for victim selection [hwy/contrib/thread_pool/thread_pool.h:479-506]().

### pool::ShuffledIota Algorithm

Work stealing uses `ShuffledIota` to generate pseudorandom victim permutations:

1. Each `Worker` stores a `victims_` array populated during construction [hwy/contrib/thread_pool/thread_pool.h:254-266]().
2. `ShuffledIota::FindAnotherCoprime()` generates unique coprime values per worker [hwy/contrib/thread_pool/thread_pool.h:184-199]().
3. `Next()` method uses LCG-like generator: `(coprime * i + current) % size` [hwy/contrib/thread_pool/thread_pool.h:148-152]().

Sources: [hwy/contrib/thread_pool/thread_pool.h:479-506](), [hwy/contrib/thread_pool/thread_pool.h:95-155](), [hwy/contrib/thread_pool/thread_pool.h:254-266]()

## Usage Examples

### Creating a Thread Pool

```cpp
// Create a thread pool with N additional worker threads
size_t num_threads = 7;  
hwy::ThreadPool pool(num_threads);

// Query maximum threads available
size_t max_threads = hwy::ThreadPool::MaxThreads(); 
```

### Running Tasks in Parallel

```cpp
pool.Run(0, 1000, [&](uint64_t task, size_t worker) {
    // Process task 'task' on worker 'worker'
    DoWork(task);
});
```

Sources: [hwy/contrib/thread_pool/thread_pool.h:686-694](), [hwy/contrib/thread_pool/thread_pool_test.cc:314-378]()

## Implementation Considerations

### Memory Layout and Cache Efficiency

The thread pool uses careful alignment to avoid false sharing:

- `pool::Worker` objects are `alignas(HWY_ALIGNMENT)` and exactly `HWY_ALIGNMENT` bytes [hwy/contrib/thread_pool/thread_pool.h:240-240]().
- `pool::Tasks` is aligned to 8 bytes for atomic operations [hwy/contrib/thread_pool/thread_pool.h:391-394]().

### Epoch-Based Synchronization

Synchronization uses epoch counters to avoid expensive atomic read-modify-write operations:

1. Each `pool::Worker` maintains `worker_epoch_`, `wait_epoch_`, `barrier_epoch_` counters [hwy/contrib/thread_pool/thread_pool.h:247-248]().
2. Main thread calls `worker.AdvanceWorkerEpoch()` [hwy/contrib/thread_pool/thread_pool.h:286-287]().
3. Workers call `barrier.WorkerReached(worker, epoch)` after completing tasks [hwy/contrib/thread_pool/thread_pool.h:636-659]().

Sources: [hwy/contrib/thread_pool/thread_pool.h:286-287](), [hwy/contrib/thread_pool/thread_pool.h:636-659](), [hwy/contrib/thread_pool/thread_pool.h:894-925]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/aligned_allocator.cc](hwy/aligned_allocator.cc)
- [hwy/aligned_allocator.h](hwy/aligned_allocator.h)
- [hwy/aligned_allocator_test.cc](hwy/aligned_allocator_test.cc)
- [hwy/cache_control.h](hwy/cache_control.h)
- [hwy/contrib/image/image.cc](hwy/contrib/image/image.cc)
- [hwy/contrib/image/image.h](hwy/contrib/image/image.h)
- [hwy/contrib/image/image_test.cc](hwy/contrib/image/image_test.cc)
- [hwy/highway_export.h](hwy/highway_export.h)

</details>



This document covers Highway's aligned memory management system, which provides SIMD-friendly memory allocation with guaranteed alignment requirements. The system includes low-level allocation functions, STL-compatible allocators, smart pointers, cache control utilities, and specialized data structures like image buffers.

For information about the core SIMD operations that utilize this memory system, see [Vector Operations API](#2.3). For details about the thread pool that coordinates with memory management, see [Thread Pool](#6.3).

## Architecture Overview

The memory management system is built in layers, from low-level allocation primitives to high-level RAII containers and specialized structures like image buffers:

```mermaid
graph TB
    subgraph "Specialized Data Structures"
        Image["Image&lt;T&gt;<br/>Planar image with row accessors"]
        ImageBase["ImageBase<br/>Type-independent image logic"]
    end

    subgraph "High-Level Containers"
        AlignedVector["AlignedVector&lt;T&gt;<br/>STL vector with aligned allocator"]
        AlignedNDArray["AlignedNDArray&lt;T,N&gt;<br/>Multi-dimensional aligned arrays"]
    end
    
    subgraph "Smart Pointers & RAII"
        AlignedUniquePtr["AlignedUniquePtr&lt;T&gt;<br/>Aligned smart pointer with destructors"]
        AlignedFreeUniquePtr["AlignedFreeUniquePtr&lt;T&gt;<br/>Aligned smart pointer for POD types"]
        MakeUniqueAligned["MakeUniqueAligned functions<br/>Factory functions with construction"]
    end
    
    subgraph "STL Compatibility"
        AlignedAllocator["AlignedAllocator&lt;T&gt;<br/>STL-compatible allocator"]
        AlignedDeleter["AlignedDeleter<br/>Custom deleter for destructors"]
        AlignedFreer["AlignedFreer<br/>Custom deleter for POD types"]
    end
    
    subgraph "Low-Level Allocation & Cache"
        AllocateAlignedBytes["AllocateAlignedBytes()<br/>Core allocation function"]
        FreeAlignedBytes["FreeAlignedBytes()<br/>Core deallocation function"]
        CacheControl["Prefetch/Flush/Pause<br/>Cache control utilities"]
    end
    
    Image --> ImageBase
    ImageBase --> AlignedFreeUniquePtr
    AlignedVector --> AlignedAllocator
    AlignedNDArray --> AlignedFreeUniquePtr
    AlignedUniquePtr --> AlignedDeleter
    AlignedFreeUniquePtr --> AlignedFreer
    MakeUniqueAligned --> AllocateAlignedBytes
    
    AlignedAllocator --> AllocateAlignedBytes
    AlignedDeleter --> FreeAlignedBytes
    AlignedFreer --> FreeAlignedBytes
```

**Sources:** [hwy/aligned_allocator.h:16-427](), [hwy/aligned_allocator.cc:27-156](), [hwy/contrib/image/image.h:32-154](), [hwy/cache_control.h:50-140]()

## Alignment Requirements

Highway enforces strict alignment requirements to ensure optimal SIMD performance across different architectures. The default alignment is 128 bytes to prevent false sharing and accommodate large vector registers.

| Architecture | Base Alignment | Special Considerations |
|--------------|----------------|----------------------|
| All | 128 bytes (`HWY_ALIGNMENT`) | L1 cache line size, usually 64, but 128 on M1/Power8 [hwy/aligned_allocator.h:41]() |
| x86/x64 | 128 bytes + anti-aliasing | Uses `kAlias` (1024 bytes) to prevent 2K aliasing [hwy/aligned_allocator.cc:44]() |
| RISC-V | Up to 4096 bytes | Prevents crossing 4K boundaries (relevant on Andes) [hwy/aligned_allocator.cc:34]() |

The alignment system uses a header-based approach where allocation metadata is stored immediately before the aligned payload:

```mermaid
graph LR
    subgraph "Memory Layout"
        allocated["Raw malloc() memory"]
        misalign["Misalignment padding<br/>&lt;= kAlias bytes"]
        unused["Unused space<br/>offset bytes"]
        header["AllocationHeader<br/>- allocated pointer<br/>- payload_size"]
        payload["Aligned payload<br/>User data"]
    end
    
    allocated --> misalign
    misalign --> unused
    unused --> header
    header --> payload
```

**Sources:** [hwy/aligned_allocator.h:37-41](), [hwy/aligned_allocator.cc:30-48](), [hwy/aligned_allocator.cc:79-114]()

## Core Allocation Functions

The foundation of the memory system consists of two primary functions that handle aligned allocation and deallocation:

### AllocateAlignedBytes
[hwy/aligned_allocator.h:58-60]()
```cpp
void* AllocateAlignedBytes(size_t payload_size,
                          AllocPtr alloc_ptr = nullptr,
                          void* opaque_ptr = nullptr);
```
This function allocates memory aligned to `HWY_ALIGNMENT` or larger. On x86, it implements a "random" (cyclical) offset to reduce the chance of allocations being equal mod 2K, which prevents cache bank conflicts [hwy/aligned_allocator.cc:57-65]().

### FreeAlignedBytes
[hwy/aligned_allocator.h:66-67]()
```cpp
void FreeAlignedBytes(const void* aligned_pointer,
                     FreePtr free_ptr, void* opaque_ptr);
```
Safely deallocates memory. It retrieves the original pointer from the `AllocationHeader` stored just before the `aligned_pointer` [hwy/aligned_allocator.cc:123-130]().

**Sources:** [hwy/aligned_allocator.cc:69-115](), [hwy/aligned_allocator.cc:117-131](), [hwy/aligned_allocator.cc:50-54]()

## Image Buffers

Highway provides a specialized `Image<T>` class for planar image representation. This is optimized for SIMD by ensuring rows are aligned and padded [hwy/contrib/image/image.h:132-152]().

### Image Layout and Padding
The `ImageBase` class handles the logic for row strides and padding:
- **Vector Alignment**: Each row is aligned to `VectorSize()` or `HWY_ALIGNMENT`, whichever is larger [hwy/contrib/image/image.cc:53]().
- **False Dependency Avoidance**: Row sizes are adjusted so they are not multiples of 2 KiB to avoid false read-after-write dependencies in CPU load/store units [hwy/contrib/image/image.cc:58-62]().
- **MSAN Support**: `InitializePadding` zeroes out padding areas to prevent false positives in MemorySanitizer when loading full vectors at row boundaries [hwy/contrib/image/image.cc:107-135]().

```mermaid
graph TD
    subgraph "Image Memory Structure"
        row0["Row 0 (Aligned)"]
        pad0["Padding"]
        row1["Row 1 (Aligned)"]
        pad1["Padding"]
    end
    
    ImageBase_ctor["ImageBase(xsize, ysize, sizeof_t)"]
    BytesPerRow["BytesPerRow(xsize, sizeof_t)"]
    Alloc["AllocateAligned&lt;uint8_t&gt;"]
    
    ImageBase_ctor --> BytesPerRow
    BytesPerRow --> Alloc
    Alloc --> row0
```

**Sources:** [hwy/contrib/image/image.h:32-130](), [hwy/contrib/image/image.cc:29-92]()

## Cache Control Utilities

Highway provides cross-platform utilities for explicit cache management, crucial for performance in memory-bound SIMD loops.

- **Prefetch**: `Prefetch(p)` hints the CPU to load a cache line into L1 [hwy/cache_control.h:97-110]().
- **Stream**: `StreamCacheLine` performs non-temporal stores to bypass the cache, preventing "read-for-ownership" overhead when overwriting data [hwy/cache_control.h:72-83]().
- **Fences**: `LoadFence()` and `FlushStream()` (sfence on x86) ensure memory visibility [hwy/cache_control.h:61-65](), [hwy/cache_control.h:89-93]().
- **Pause**: `Pause()` hints that the CPU is in a spin-loop, reducing power and coherency traffic [hwy/cache_control.h:125-139]().

**Sources:** [hwy/cache_control.h:16-143]()

## Smart Pointers and RAII

Highway provides RAII wrappers to manage aligned memory lifecycle:

### AlignedUniquePtr and AlignedDeleter
Used for objects that require destructor calls. `AlignedDeleter` explicitly calls the destructor for each element in an array before freeing the memory [hwy/aligned_allocator.h:86-93]().
- `MakeUniqueAligned<T>(args...)`: Equivalent to `std::make_unique` for aligned memory [hwy/aligned_allocator.h:142-159]().

### AlignedFreeUniquePtr and AlignedFreer
Used for POD (Plain Old Data) types where destructors are unnecessary. `AlignedFreer` simply calls `FreeAlignedBytes` [hwy/aligned_allocator.h:215-223]().
- `AllocateAligned<T>(items)`: Allocates an aligned array of POD types [hwy/aligned_allocator.h:258-267]().

```mermaid
graph LR
    subgraph "Code Entities"
        AU_Ptr["AlignedUniquePtr&lt;T&gt;"]
        AF_Ptr["AlignedFreeUniquePtr&lt;T&gt;"]
        AD_Del["AlignedDeleter"]
        AF_Fre["AlignedFreer"]
    end

    subgraph "Implementation"
        T_Dtor["T::~T()"]
        FAB["FreeAlignedBytes()"]
    end

    AU_Ptr --> AD_Del
    AD_Del --> T_Dtor
    AD_Del --> FAB
    AF_Ptr --> AF_Fre
    AF_Fre --> FAB
```

**Sources:** [hwy/aligned_allocator.h:73-112](), [hwy/aligned_allocator.h:203-231]()

## STL Integration

The `AlignedAllocator<T>` struct provides an STL-compatible allocator interface [hwy/aligned_allocator.h:162-201]().

```cpp
// Example usage with std::vector
template <class T>
using AlignedVector = std::vector<T, AlignedAllocator<T>>;
```

It ensures that `allocate(n)` calls `AllocateAlignedBytes` with the correct byte count and handles potential overflow checks during size calculation [hwy/aligned_allocator.h:171-183]().

**Sources:** [hwy/aligned_allocator.h:162-201](), [hwy/aligned_allocator_test.cc:418-422]()

---

# Page: Loop Unrolling Framework

# Loop Unrolling Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/contrib/unroller/README.md](hwy/contrib/unroller/README.md)
- [hwy/contrib/unroller/unroller-inl.h](hwy/contrib/unroller/unroller-inl.h)
- [hwy/contrib/unroller/unroller_test.cc](hwy/contrib/unroller/unroller_test.cc)
- [hwy/tests/float_test.cc](hwy/tests/float_test.cc)

</details>



The Loop Unrolling Framework provides a high-performance, vectorized approach to executing repetitive operations over arrays of data using Highway SIMD operations. This framework automatically implements common optimizations—unrolling, reordering, hoisting, and tail-handling (URHT)—that are usually handled by compilers for scalar code but often missed when using SIMD intrinsics.

For information about general SIMD operations, see [Vector Operations API](#2.3). For thread-based parallelization, see [Thread Pool](#6.3).

## Architecture Overview

The Loop Unrolling Framework uses a CRTP (Curiously Recurring Template Pattern) design to provide compile-time polymorphism for different operation types. The framework consists of base classes that define the interface and execution patterns, while derived classes implement specific operations.

```mermaid
graph TB
    subgraph "Framework Core [hwy/contrib/unroller/unroller-inl.h]"
        UnrollerUnit["UnrollerUnit&lt;DERIVED, IN_T, OUT_T&gt;"]
        UnrollerUnit2D["UnrollerUnit2D&lt;DERIVED, IN0_T, IN1_T, OUT_T&gt;"]
        UnrollerFunc["Unroller() Functions"]
    end
    
    subgraph "User Implementations [hwy/contrib/unroller/unroller_test.cc]"
        MultiplyUnit["MultiplyUnit&lt;T&gt;"]
        ConvertUnit["ConvertUnit&lt;FROM_T, TO_T&gt;"]
        FindUnit["FindUnit&lt;T&gt;"]
        AccumulateUnit["AccumulateUnit&lt;T&gt;"]
        MinUnit["MinUnit&lt;T&gt;"]
        DotUnit["DotUnit&lt;T&gt;"]
    end
    
    subgraph "Execution Engine [hwy/contrib/unroller/unroller-inl.h]"
        LoadOps["Load Operations:<br/>LoadImpl, MaskLoadImpl"]
        ComputeOps["Compute Operations:<br/>Func()"]
        StoreOps["Store Operations:<br/>StoreAndShortCircuitImpl, MaskStoreImpl"]
        ReduceOps["Reduction Operations:<br/>ReduceImpl"]
    end
    
    UnrollerUnit --> MultiplyUnit
    UnrollerUnit --> ConvertUnit
    UnrollerUnit --> FindUnit
    UnrollerUnit --> AccumulateUnit
    UnrollerUnit --> MinUnit
    
    UnrollerUnit2D --> DotUnit
    
    UnrollerFunc --> LoadOps
    UnrollerFunc --> ComputeOps
    UnrollerFunc --> StoreOps
    UnrollerFunc --> ReduceOps
    
    MultiplyUnit --> ComputeOps
    ConvertUnit --> ComputeOps
    FindUnit --> ComputeOps
    AccumulateUnit --> ReduceOps
    MinUnit --> ReduceOps
    DotUnit --> ComputeOps
```

Sources: [hwy/contrib/unroller/unroller-inl.h:34-142](), [hwy/contrib/unroller/unroller-inl.h:144-287](), [hwy/contrib/unroller/unroller_test.cc:65-324]()

## Core Components

### UnrollerUnit Base Class

The `UnrollerUnit` template serves as the foundation for single-input operations, providing common functionality for loading, processing, and storing vector data. It determines vector sizes based on the larger of the input and output types to ensure alignment across different lane widths.

| Method | Purpose | Default Behavior |
|--------|---------|------------------|
| `Func()` | Main computation operation | Must be implemented by derived class [hwy/contrib/unroller/unroller-inl.h:54-56]() |
| `LoadImpl()` | Load unaligned vector data | Uses `hn::LoadU()` [hwy/contrib/unroller/unroller-inl.h:70-72]() |
| `MaskLoadImpl()` | Load partial vectors with masking | Uses `hn::FirstN()` and `hn::MaskedLoad()` [hwy/contrib/unroller/unroller-inl.h:85-94]() |
| `StoreAndShortCircuitImpl()` | Store result and optionally exit early | Uses `hn::StoreU()`, returns true [hwy/contrib/unroller/unroller-inl.h:100-103]() |
| `MaskStoreImpl()` | Store partial vectors with masking | Uses `hn::BlendedStore()` [hwy/contrib/unroller/unroller-inl.h:110-120]() |
| `ReduceImpl()` | Reduce vector to scalar | Default does nothing [hwy/contrib/unroller/unroller-inl.h:124-129]() |

```mermaid
graph LR
    subgraph "UnrollerUnit Class [hwy/contrib/unroller/unroller-inl.h]"
        Func["Func(idx, x, y)"]
        Load["LoadImpl(idx, from)"]
        MaskLoad["MaskLoadImpl(idx, from, places)"]
        Store["StoreAndShortCircuitImpl(idx, to, x)"]
        MaskStore["MaskStoreImpl(idx, to, x, places)"]
        Reduce["ReduceImpl(x, to)"]
    end
    
    subgraph "Type Traits & Tags"
        LargerT["LargerT = SignedFromSize&lt;kMaxTSize&gt;"]
        LargerD["LargerD = CappedTag&lt;LargerT, MaxUnitLanes()&gt;"]
        IT["IT = Rebind&lt;IN_T, LargerD&gt;"]
        OT["OT = Rebind&lt;OUT_T, LargerD&gt;"]
    end
    
    LargerT --> LargerD
    LargerD --> IT
    LargerD --> OT
    IT --> Load
    OT --> Store
```

Sources: [hwy/contrib/unroller/unroller-inl.h:34-142]()

### UnrollerUnit2D Base Class

The `UnrollerUnit2D` template extends the framework to support operations with two input vectors, such as dot products or element-wise binary operations. It follows the same CRTP pattern as `UnrollerUnit`.

Sources: [hwy/contrib/unroller/unroller-inl.h:144-287]()

## Unroller Execution Engine

The `Unroller()` functions implement the core execution logic, featuring automatic loop unrolling, vectorized operations, and boundary handling.

### Execution Flow

The unroller selects an execution path based on the array size `n` relative to the vector lane count.

```mermaid
graph TD
    Start["Unroller(f, x, y, n) [hwy/contrib/unroller/unroller-inl.h:289]"]
    
    CheckSmall{"n < actual_lanes?"}
    SmallPath["Handle small arrays:<br/>MaskLoadImpl / MaskStoreImpl"]
    
    CheckLarge{"n > 4 * actual_lanes?"}
    LargePath["4x Unrolled Loop [hwy/contrib/unroller/unroller-inl.h:324]:<br/>Process 4 vectors per iteration"]
    RegularPath["Regular Loop [hwy/contrib/unroller/unroller-inl.h:342]:<br/>Process 1 vector per iteration"]
    
    Remainder["Handle remainder [hwy/contrib/unroller/unroller-inl.h:357]:<br/>MaskLoadImpl / MaskStoreImpl"]
    FinalReduce["Final Reduce()"]
    End["End"]
    
    Start --> CheckSmall
    CheckSmall -->|Yes| SmallPath
    CheckSmall -->|No| CheckLarge
    
    CheckLarge -->|Yes| LargePath
    CheckLarge -->|No| RegularPath
    
    SmallPath --> End
    LargePath --> RegularPath
    RegularPath --> Remainder
    Remainder --> FinalReduce
    FinalReduce --> End
```

Sources: [hwy/contrib/unroller/unroller-inl.h:289-369]()

### Memory Access Patterns

The framework handles different memory access patterns to optimize performance and handle boundary conditions. `MaskLoad` and `MaskStore` support "places" which can be positive (load from top) or negative (load from bottom).

| Access Type | Purpose | Implementation |
|-------------|---------|----------------|
| Regular Load | Full vector loads | `hn::LoadU()` [hwy/contrib/unroller/unroller-inl.h:71]() |
| Mask Load (Positive) | Load first N elements | `hn::FirstN(d, places)` [hwy/contrib/unroller/unroller-inl.h:87]() |
| Mask Load (Negative) | Load last N elements | `hn::Not(hn::FirstN(...))` [hwy/contrib/unroller/unroller-inl.h:88-90]() |
| Blended Store | Masked partial stores | `hn::BlendedStore()` [hwy/contrib/unroller/unroller-inl.h:118]() |

Sources: [hwy/contrib/unroller/unroller-inl.h:80-94](), [hwy/contrib/unroller/unroller-inl.h:105-120]()

## Operation Types and Examples

### Element-wise Operations

Element-wise operations process corresponding elements from input arrays to produce output arrays.

**MultiplyUnit Implementation:**
- Inherits from `UnrollerUnit2D<MultiplyUnit<T>, T, T, T>` [hwy/contrib/unroller/unroller_test.cc:65]()
- `Func()` method: `return hn::Mul(x0, x1);` [hwy/contrib/unroller/unroller_test.cc:71]()

### Type Conversion Operations

The `ConvertUnit` demonstrates how to handle type conversions with automatic promotion/demotion logic using SFINAE helpers like `hwy::EnableIf`.

```mermaid
graph TB
    subgraph "ConvertUnit Logic [hwy/contrib/unroller/unroller_test.cc:84-101]"
        CheckSize{"sizeof(FROM) vs sizeof(TO)"}
        Promote["PromoteTo(d, v)<br/>FROM < TO"]
        Convert["ConvertTo(d, v)<br/>FROM == TO"]
        Demote["DemoteTo(d, v)<br/>FROM > TO"]
    end
    
    CheckSize -->|"<"| Promote
    CheckSize -->|"=="| Convert
    CheckSize -->|">"| Demote
```

Sources: [hwy/contrib/unroller/unroller_test.cc:75-110]()

### Search Operations

The `FindUnit` shows how to implement search operations with early termination.

**Key Features:**
- Custom initialization with `X0InitImpl()` and `YInitImpl()` [hwy/contrib/unroller/unroller_test.cc:148-150]()
- Early termination via `StoreAndShortCircuitImpl()`: returns `false` if the target is found to stop the unroller [hwy/contrib/unroller/unroller_test.cc:171]()
- Custom masking behavior for boundary conditions [hwy/contrib/unroller/unroller_test.cc:152-161]()

Sources: [hwy/contrib/unroller/unroller_test.cc:124-183]()

### Reduction Operations

Reduction operations accumulate values across the entire input array, producing a single scalar result.

**Common Reduction Implementations:**
- `AccumulateUnit`: Sum all elements using `hn::ReduceSum()` [hwy/contrib/unroller/unroller_test.cc:214]()
- `MinUnit`: Find minimum using `hn::MinOfLanes()` [hwy/contrib/unroller/unroller_test.cc:261]()
- `DotUnit`: Dot product using `hn::MulAdd()` and `hn::ReduceSum()` [hwy/contrib/unroller/unroller_test.cc:290-324]()

Sources: [hwy/contrib/unroller/unroller_test.cc:186-324]()

## Usage Patterns

### Basic Usage

```cpp
// Single input operation
MultiplyUnit<float> multiply_op;
Unroller(multiply_op, input_a, input_b, output, array_size);

// Reduction operation
AccumulateUnit<float> sum_op;
float result;
Unroller(sum_op, input_array, &result, array_size);
```

### Performance Considerations

The framework automatically optimizes performance through:

- **4x Loop Unrolling:** When `n > 4 * actual_lanes`, processes 4 vectors per iteration to saturate the instruction pipeline [hwy/contrib/unroller/unroller-inl.h:324]().
- **Boundary Optimization:** Uses masked operations for partial vectors at the start or end of the array [hwy/contrib/unroller/unroller-inl.h:357]().
- **Short-Circuiting:** Allows algorithms like `find` to stop as soon as a result is found [hwy/contrib/unroller/unroller-inl.h:335]().

Sources: [hwy/contrib/unroller/unroller-inl.h:319-353](), [hwy/contrib/unroller/unroller-inl.h:296-314]()

---

# Page: Environment Detection

# Environment Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/auto_tune.h](hwy/auto_tune.h)
- [hwy/auto_tune_test.cc](hwy/auto_tune_test.cc)
- [hwy/contrib/thread_pool/spin.h](hwy/contrib/thread_pool/spin.h)
- [hwy/contrib/thread_pool/spin_test.cc](hwy/contrib/thread_pool/spin_test.cc)
- [hwy/detect_compiler_arch.h](hwy/detect_compiler_arch.h)
- [hwy/detect_targets.h](hwy/detect_targets.h)
- [hwy/ops/set_macros-inl.h](hwy/ops/set_macros-inl.h)
- [hwy/per_target.cc](hwy/per_target.cc)
- [hwy/per_target.h](hwy/per_target.h)
- [hwy/targets.cc](hwy/targets.cc)
- [hwy/tests/list_targets.cc](hwy/tests/list_targets.cc)
- [hwy/x86_cpuid.h](hwy/x86_cpuid.h)

</details>



This system provides compile-time and runtime detection of compiler, architecture, operating system, and hardware features. The detection is implemented through preprocessor macros and runtime CPUID/auxv queries that enable conditional compilation and architecture-specific optimizations throughout the Highway SIMD library.

## Overview

Environment detection in Highway is implemented across several key files:
- **`hwy/detect_compiler_arch.h`**: Preprocessor macros for compilers, architectures, and OS [hwy/detect_compiler_arch.h:16-420]().
- **`hwy/detect_targets.h`**: Defines specific SIMD instruction set targets (e.g., AVX3, NEON) based on architecture [hwy/detect_targets.h:48-145]().
- **`hwy/ops/set_macros-inl.h`**: Translates the current `HWY_TARGET` into feature-specific flags like `HWY_HAVE_FLOAT16` [hwy/ops/set_macros-inl.h:43-107]().
- **`hwy/targets.cc` / `hwy/x86_cpuid.h`**: Implements runtime detection for dynamic dispatch [hwy/targets.cc:116-240](), [hwy/x86_cpuid.h:33-78]().

## Compiler Detection Architecture

Highway supports multiple compiler families, handling version-specific feature detection and compatibility layers (like Clang masquerading as MSVC).

```mermaid
graph TD
    subgraph "Compiler Detection Logic"
        START["detect_compiler_arch.h"]
        
        subgraph "Primary Identification"
            MSVC["HWY_COMPILER_MSVC<br/>_MSC_VER && !__clang__"]
            CLANGCL["HWY_COMPILER_CLANGCL<br/>_MSC_VER && __clang__"]
            CLANG["HWY_COMPILER_CLANG<br/>__clang__"]
            GCC["HWY_COMPILER_GCC_ACTUAL<br/>__GNUC__ && !__clang__"]
            ICX["HWY_COMPILER_ICX<br/>__INTEL_LLVM_COMPILER"]
        end
        
        subgraph "Feature Probing"
            BUILTIN["HWY_HAS_BUILTIN<br/>__has_builtin"]
            ATTR["HWY_HAS_ATTRIBUTE<br/>__has_attribute"]
            VER["Version Deduction<br/>Major * 100 + Minor"]
        end
    end
    
    START --> MSVC
    START --> CLANGCL
    START --> CLANG
    START --> GCC
    START --> ICX
    
    CLANG --> BUILTIN
    GCC --> ATTR
    MSVC --> VER
```

**Sources:** [hwy/detect_compiler_arch.h:37-158]()

## Target and Architecture Detection

Highway maps architectures to specific SIMD targets. Each target is represented by a unique bit in a 64-bit mask, allowing for sets of "attainable" or "enabled" targets.

### Architecture Matrix
| Architecture Macro | Identification Logic |
|-------------------|----------------------|
| `HWY_ARCH_X86` | `__i386__ \|\| _M_IX86 \|\| __x86_64__ \|\| _M_X64` [hwy/detect_compiler_arch.h:224-242]() |
| `HWY_ARCH_ARM` | `__arm__ \|\| _M_ARM \|\| __aarch64__ \|\| _M_ARM64` [hwy/detect_compiler_arch.h:245-276]() |
| `HWY_ARCH_RISCV` | `__riscv` [hwy/detect_compiler_arch.h:286-302]() |
| `HWY_ARCH_PPC` | `__powerpc__ \|\| __ppc__ \|\| _M_PPC` [hwy/detect_compiler_arch.h:305-321]() |

### Target Bit Definitions
Targets are assigned bits in [hwy/detect_targets.h](). Lower bits generally represent "better" (wider/newer) targets within a family.

```mermaid
graph LR
    subgraph "Target Bit Assignments (detect_targets.h)"
        X86["x86 Bits 0..14"]
        ARM["ARM Bits 15..29"]
        RVV["RISC-V Bit 37"]
        PPC["PPC Bits 43..51"]
        EMU["Emulation Bits 61..62"]
    end
    
    X86 --> AVX10["HWY_AVX10_2 (1LL << 3)"]
    X86 --> AVX3["HWY_AVX3 (1LL << 8)"]
    X86 --> SSE2["HWY_SSE2 (1LL << 14)"]
    
    ARM --> SVE2["HWY_SVE2 (1LL << 23)"]
    ARM --> NEON["HWY_NEON (1LL << 28)"]
    
    EMU --> SCALAR["HWY_SCALAR (1LL << 62)"]
```

**Sources:** [hwy/detect_targets.h:62-145]()

## Runtime CPU Detection

For dynamic dispatch, Highway queries the hardware at runtime to determine the best available target.

### x86 Runtime Detection
On x86, this involves calling `CPUID` and checking `XCR0` for OS support of extended registers (e.g., AVX-512).
- **`Cpuid`**: Wrapper for the `cpuid` instruction [hwy/x86_cpuid.h:38-57]().
- **`FlagsFromCPUID`**: Maps CPUID bits to an internal `FeatureIndex` enum [hwy/targets.cc:185-237]().
- **`ReadXCR0`**: Checks if the OS supports saving YMM/ZMM state [hwy/targets.cc:121-132]().

### Non-x86 Runtime Detection
On Linux systems (ARM, RISC-V, PPC), Highway uses the auxiliary vector (`getauxval`) and `asm/hwcap.h` to detect features [hwy/targets.cc:30-41](). On macOS, it utilizes `sysctlbyname` [hwy/targets.cc:52-58]().

## Per-Target Capability Querying

The `per_target.h` interface provides functions that are dispatched to the currently active SIMD target. This allows code to query target-specific properties (like vector size) that might change if targets are disabled at runtime.

| Function | Implementation Detail |
|----------|-----------------------|
| `DispatchedTarget()` | Returns the `HWY_TARGET` currently in use [hwy/per_target.cc:56-58](). |
| `VectorBytes()` | Returns `Lanes(ScalableTag<uint8_t>())` for the target [hwy/per_target.cc:60-62](). |
| `HaveFloat16()` | Returns `true` if the target supports `float16_t` [hwy/per_target.cc:68-70](). |

**Sources:** [hwy/per_target.h:27-47](), [hwy/per_target.cc:31-76]()

## Environment-Specific Utilities

### Spin Lock Detection
Highway detects power-efficient spin mechanisms (like AMD's `MONITORX` or Intel's `UMONITOR`) to optimize synchronization in the thread pool.
- **`DetectSpin()`**: Determines if the CPU supports specialized wait instructions [hwy/contrib/thread_pool/spin.h:84-93]().
- **`SpinMonitorX` / `SpinUMonitor`**: Implementations using `monitorx/mwaitx` or `umonitor/umwait` [hwy/contrib/thread_pool/spin.h:150-206]().

### Auto-Tuning and Cost Estimation
The `auto_tune.h` system uses environment detection to choose optimal parameters at runtime. It includes a `CostDistribution` class that uses Winsorization and online variance estimation to filter noise from timing measurements [hwy/auto_tune.h:50-104]().

**Sources:** [hwy/contrib/thread_pool/spin.h:28-67](), [hwy/auto_tune.h:43-184]()

---

# Page: Additional Contrib Algorithms

# Additional Contrib Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy.gni](hwy.gni)
- [hwy/contrib/algo/copy-inl.h](hwy/contrib/algo/copy-inl.h)
- [hwy/contrib/algo/copy_test.cc](hwy/contrib/algo/copy_test.cc)
- [hwy/contrib/algo/count-inl.h](hwy/contrib/algo/count-inl.h)
- [hwy/contrib/algo/count_value_test.cc](hwy/contrib/algo/count_value_test.cc)
- [hwy/contrib/algo/find_test.cc](hwy/contrib/algo/find_test.cc)
- [hwy/contrib/algo/minmax-inl.h](hwy/contrib/algo/minmax-inl.h)
- [hwy/contrib/algo/minmax_value_test.cc](hwy/contrib/algo/minmax_value_test.cc)
- [hwy/contrib/algo/transform-inl.h](hwy/contrib/algo/transform-inl.h)
- [hwy/contrib/algo/transform_test.cc](hwy/contrib/algo/transform_test.cc)
- [hwy/contrib/bit_pack/bit_pack-inl.h](hwy/contrib/bit_pack/bit_pack-inl.h)
- [hwy/contrib/bit_pack/bit_pack_test.cc](hwy/contrib/bit_pack/bit_pack_test.cc)
- [hwy/contrib/dot/dot-inl.h](hwy/contrib/dot/dot-inl.h)
- [hwy/contrib/dot/dot_test.cc](hwy/contrib/dot/dot_test.cc)
- [hwy/contrib/hash/hash-inl.h](hwy/contrib/hash/hash-inl.h)
- [hwy/contrib/hash/hash_bench.cc](hwy/contrib/hash/hash_bench.cc)
- [hwy/contrib/hash/hash_eval.cc](hwy/contrib/hash/hash_eval.cc)
- [hwy/contrib/hash/hash_test.cc](hwy/contrib/hash/hash_test.cc)
- [hwy/contrib/matvec/matvec-inl.h](hwy/contrib/matvec/matvec-inl.h)
- [hwy/contrib/matvec/matvec_test.cc](hwy/contrib/matvec/matvec_test.cc)
- [hwy/contrib/random/random-inl.h](hwy/contrib/random/random-inl.h)
- [hwy/contrib/random/random_test.cc](hwy/contrib/random/random_test.cc)
- [hwy/tests/fma_test.cc](hwy/tests/fma_test.cc)
- [hwy/tests/masked_arithmetic_test.cc](hwy/tests/masked_arithmetic_test.cc)
- [hwy/tests/masked_minmax_test.cc](hwy/tests/masked_minmax_test.cc)
- [hwy/tests/minmax_number_test.cc](hwy/tests/minmax_number_test.cc)
- [hwy/tests/minmax_test.cc](hwy/tests/minmax_test.cc)
- [hwy/tests/tuple_test.cc](hwy/tests/tuple_test.cc)
- [hwy_tests.bzl](hwy_tests.bzl)

</details>



The `hwy/contrib` directory contains high-level SIMD algorithms and utilities built using the Highway core API. These modules provide optimized implementations for common computational patterns, including data transformation, linear algebra, bit manipulation, and random number generation, which are often more efficient than standard library equivalents due to manual vectorization and unrolling.

## Vectorized Algorithms (`algo`)

The `hwy/contrib/algo` directory provides SIMD-accelerated versions of common C++ algorithms. These functions handle unaligned memory and remainder loops internally.

### Transform and Foreach
The transform module provides a functional interface for applying operations to arrays.

*   **`Generate`**: Fills an output array with values generated by a functor that receives vector indices [hwy/contrib/algo/transform-inl.h:52-73]().
*   **`Foreach`**: Applies a functor to each vector of an input array [hwy/contrib/algo/transform-inl.h:78-97]().
*   **`Transform`**: Replaces `inout[i]` with `func(inout[i])` [hwy/contrib/algo/transform-inl.h:101-120]().
*   **`Transform1` / `Transform2`**: Binary and ternary versions of transform (e.g., `out[i] = func(in1[i], in2[i])`) [hwy/contrib/algo/transform-inl.h:125-175]().

### Find and Search
*   **`Find(d, value, in, count)`**: Returns the index of the first element equal to `value`. It uses `Eq` and `FirstTrue` to locate matches within 8-vector chunks [hwy/contrib/algo/find-inl.h:34-112]().
*   **`FindIf(d, in, count, func)`**: Returns the index of the first element for which the predicate `func` returns a non-zero mask [hwy/contrib/algo/find-inl.h:115-184]().

### Count and MinMax
*   **`Count(d, value, in, count)`**: Efficiently counts occurrences of a value. For small types (8-bit/16-bit), it uses `SatWidenMulPairwiseAdd` to accumulate counts into wider registers to prevent overflow [hwy/contrib/algo/count-inl.h:35-158]().
*   **`MinMax`**: Vectorized search for the minimum and maximum values in an array.

### Copy
*   **`Copy(d, in, count, out)`**: Vectorized memory copy using `LoadU`/`StoreU` and `StoreN` for remainders [hwy/contrib/algo/copy-inl.h:34-58]().

**Algorithm Data Flow (Find/Count)**
```mermaid
graph TD
    "Input_Ptr" --> "Chunk_8xV"["Load 8 Vectors"]
    "Chunk_8xV" --> "Compare"["Compare vs Value (Eq)"]
    "Compare" --> "Mask_Check"{"Any True?"}
    "Mask_Check" -- "Yes" --> "FirstTrue"["Find Lane Index"]
    "FirstTrue" --> "Return_Index"
    "Mask_Check" -- "No" --> "Next_Chunk"["Advance 8*N"]
    "Next_Chunk" --> "Chunk_8xV"
```
Sources: [hwy/contrib/algo/find-inl.h:34-112](), [hwy/contrib/algo/count-inl.h:35-158]()

## Linear Algebra (`dot`, `matvec`)

### Dot Product
The `Dot` module computes $\sum (a_i \times b_i)$.
*   **Implementation**: Uses `MulAdd` (FMA) across four independent accumulators (`sum0` to `sum3`) to hide instruction latency [hwy/contrib/dot/dot-inl.h:93-116]().
*   **Assumptions**: Users can provide hints via `Dot::Assumptions` (e.g., `kPaddedToVector`, `kMultipleOfVector`) to bypass remainder handling and improve performance [hwy/contrib/dot/dot-inl.h:40-50]().
*   **Mixed Precision**: Supports `f32 * bf16` accumulation into `f32` [hwy/contrib/dot/dot-inl.h:155-210]().

### Matrix-Vector Multiplication
Provides `MatVec<T>` for computing $y = Ax$ or $y = Ax + b$.
*   **Threading**: Integrates with `hwy::ThreadPool` to parallelize across rows [hwy/contrib/matvec/matvec-inl.h:200-250]().
*   **Optimization**: Implements row-major multiplication where each thread processes a subset of rows using vectorized dot products [hwy/contrib/matvec/matvec_test.cc:49-75]().

Sources: [hwy/contrib/dot/dot-inl.h:36-152](), [hwy/contrib/matvec/matvec-inl.h:30-100]()

## Bit Packing (`bit_pack`)

The `bit_pack` module provides utilities to pack/unpack integers with bit-widths from 1 to 31 into contiguous memory.

*   **`Pack8<kBits>` / `Pack16<kBits>`**: Specialized templates for different input lane widths [hwy/contrib/bit_pack/bit_pack-inl.h:42-46]().
*   **Mechanism**: Uses `ShiftLeft` and `Or`/`Xor3` to combine bits from multiple raw vectors into a single packed vector [hwy/contrib/bit_pack/bit_pack-inl.h:65-68]().
*   **Unpacking**: Uses `And` with a bitmask and `ShiftRight` to extract individual values [hwy/contrib/bit_pack/bit_pack-inl.h:82-104]().

**Bit Packing Entity Mapping**
```mermaid
classDiagram
    class Pack8_1 {
        +Pack(d8, raw, packed_out)
        +Unpack(d8, packed_in, raw)
    }
    class Pack16_k {
        +Pack(d16, raw, packed_out)
        +Unpack(d16, packed_in, raw)
    }
    Pack8_1 ..> "RepartitionToWide" : uses d16 for shifts
    Pack8_1 ..> "Xor3" : merges bits
    Pack16_k ..> "ShiftRight" : extracts bits
```
Sources: [hwy/contrib/bit_pack/bit_pack-inl.h:48-106](), [hwy/contrib/bit_pack/bit_pack-inl.h:109-169]()

## Random Number Generation (`random`)

Highway provides a SIMD implementation of the **Xoshiro256++** and **Xoshiro256*** generators.

*   **`internal::Xoshiro`**: Scalar reference implementation [hwy/contrib/random/random-inl.h:75-171]().
*   **`VectorXoshiro`**: The vectorized generator. It maintains multiple independent streams (one per SIMD lane) [hwy/contrib/random/random-inl.h:175-230]().
*   **`Jump()` / `LongJump()`**: Used to initialize streams with non-overlapping sequences, allowing parallel generation across lanes and threads [hwy/contrib/random/random-inl.h:118-124]().
*   **Distributions**: Includes `Uniform()` for generating doubles in the range $[0, 1)$ [hwy/contrib/random/random-inl.h:234-245]().

Sources: [hwy/contrib/random/random-inl.h:175-260](), [hwy/contrib/random/random_test.cc:32-50]()

## Hash Functions (`hash`)

The `hwy/contrib/hash` module implements vectorized hashing algorithms.

*   **`Hash64`**: Computes 64-bit hashes for vector lanes.
*   **Implementation**: Typically involves a series of `Mul`, `Xor`, and `Rotate` operations (e.g., using `Xor3` and `ShiftRight` for bit mixing) [hwy/contrib/hash/hash-inl.h:20-50]().

Sources: [hwy/contrib/hash/hash-inl.h:17-60]()

## Infrastructure and Testing

### Auto-tuning and Benchmarking
The contrib algorithms utilize `hwy/nanobenchmark.h` for performance verification.
*   **`MeasureClosure`**: Used in tests to measure the throughput (GB/s) of algorithms like bit-packing [hwy/contrib/bit_pack/bit_pack_test.cc:119-149]().

### Masked Arithmetic
While not a standalone "algorithm", the contrib tests extensively verify Highway's masked arithmetic operations (e.g., `MaskedAddOr`, `MaskedSatSubOr`), which are the building blocks for complex algorithms like `Count` [hwy/tests/masked_arithmetic_test.cc:29-80]().

Sources: [hwy/contrib/bit_pack/bit_pack_test.cc:103-150](), [hwy/tests/masked_arithmetic_test.cc:87-134]()

---

# Page: Examples and Benchmarking

# Examples and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/contrib/math/math_benchmark.cc](hwy/contrib/math/math_benchmark.cc)
- [hwy/examples/README.md](hwy/examples/README.md)
- [hwy/examples/benchmark.cc](hwy/examples/benchmark.cc)
- [hwy/examples/ctf_aes.cc](hwy/examples/ctf_aes.cc)
- [hwy/examples/masks_and_logic.cc](hwy/examples/masks_and_logic.cc)
- [hwy/examples/matrix_transpose_scatter_gather.cc](hwy/examples/matrix_transpose_scatter_gather.cc)
- [hwy/examples/profiler_example.cc](hwy/examples/profiler_example.cc)
- [hwy/examples/skeleton.cc](hwy/examples/skeleton.cc)
- [hwy/examples/skeleton_test.cc](hwy/examples/skeleton_test.cc)
- [hwy/examples/sum_array_advanced.cc](hwy/examples/sum_array_advanced.cc)
- [hwy/examples/sum_array_simple.cc](hwy/examples/sum_array_simple.cc)
- [hwy/nanobenchmark.cc](hwy/nanobenchmark.cc)
- [hwy/nanobenchmark.h](hwy/nanobenchmark.h)
- [hwy/nanobenchmark_test.cc](hwy/nanobenchmark_test.cc)
- [hwy/profiler.cc](hwy/profiler.cc)
- [hwy/profiler.h](hwy/profiler.h)

</details>



This section provides a guide to Highway's example programs and its specialized benchmarking infrastructure. Highway includes a variety of example implementations ranging from basic array summation to advanced cryptographic and matrix operations. To ensure these SIMD implementations perform optimally across diverse architectures, Highway provides `nanobenchmark` for high-precision micro-benchmarking and a low-overhead `Profiler` for instrumentation.

## Example Programs

Highway provides a collection of example programs that serve as both tutorials and templates for new projects. These examples demonstrate essential patterns such as dynamic dispatch, loop unrolling, and tail handling.

### Project Structure and Skeleton
The `skeleton.cc` and `skeleton.h` files provide a recommended template for structuring a Highway-based project. They demonstrate:
*   **Dynamic Dispatch**: Using `HWY_EXPORT` and `HWY_DYNAMIC_DISPATCH` to select the best instruction set at runtime [hwy/examples/skeleton.cc:106-118]().
*   **Target Namespaces**: Wrapping SIMD code in `namespace HWY_NAMESPACE` to allow multiple target implementations to coexist [hwy/examples/skeleton.cc:42-43]().
*   **Type Promotion**: Converting between different lane types (e.g., `uint8_t` to `float`) using `PromoteTo` and `DemoteTo` [hwy/examples/skeleton.cc:58-61]().

### Included Examples
| Example | Key Techniques Demonstrated |
| :--- | :--- |
| `sum_array_simple.cc` | Basic array summation with scalar fallback for remainders [hwy/examples/sum_array_simple.cc:35-52](). |
| `sum_array_advanced.cc` | Loop unrolling (4x) and `LoadN` for precise tail handling [hwy/examples/sum_array_advanced.cc:54-90](). |
| `dot_product_unroll` | Manual unrolling to hide FMA latency and reduction trees [hwy/examples/benchmark.cc:113-145](). |
| `masks_and_logic.cc` | Branching and masking within registers using `IfThenElse` and `AndNot` [hwy/examples/README.md:17-24](). |
| `ctf_aes.cc` | Hardware-accelerated AES rounds via `hn::AESRound` [hwy/examples/README.md:26-30](). |
| `matrix_transpose` | Parallel transposition using `GatherIndex` and `ScatterIndex` [hwy/examples/README.md:32-37](). |

For details, see [Example Programs](#7.1).

**Sources:** [hwy/examples/skeleton.cc:1-131](), [hwy/examples/sum_array_simple.cc:1-79](), [hwy/examples/sum_array_advanced.cc:1-176](), [hwy/examples/README.md:1-93](), [hwy/examples/benchmark.cc:107-165]().

---

## Nanobenchmark and Profiling

Performance measurement in Highway is handled by two distinct systems: `nanobenchmark` for micro-benchmarking specific functions and the `Profiler` for instrumenting larger code blocks.

### Nanobenchmark
`nanobenchmark` is designed to measure functions that take as little as 40 CPU cycles. Unlike standard benchmarks that repeat the same input, `nanobenchmark` varies inputs according to a distribution to provide realistic branch prediction results [hwy/nanobenchmark.h:19-47]().

*   **Robust Statistics**: It uses the "half sample mode" via `robust_statistics::Mode` to provide estimates that are resistant to outliers and skewed data [hwy/nanobenchmark.cc:74-79]().
*   **Stability Detection**: The `SampleUntilStable` function repeatedly samples until the relative median absolute deviation (`rel_mad`) is below a target threshold (default 0.2%) [hwy/nanobenchmark.cc:41-97]().
*   **Elision Prevention**: Uses `Unpredictable1()` and `PreventElision()` to ensure the compiler does not optimize away the code under test [hwy/nanobenchmark.h:57-64]().

### Profiler
The `Profiler` provides high-precision, low-overhead time measurements for user-defined 'zones' (scopes) [hwy/profiler.h:28-33]().

*   **Overhead Compensation**: Upon initialization, the profiler automatically detects and subtracts its own instrumentation overhead (`DetectSelfOverhead` and `DetectChildOverhead`) to ensure accurate results [hwy/profiler.cc:43-102]().
*   **RAII Zones**: Measurements are captured using `PROFILER_ZONE` or `PROFILER_FUNC` macros which use RAII to record start and end timestamps [hwy/profiler.h:31-33]().
*   **Thread Safety**: Supports multi-threaded profiling with a `PerWorker` structure that prevents contention between threads [hwy/profiler.h:165-180]().

For details, see [Nanobenchmark and Profiling](#7.2).

### Benchmarking System Architecture

The following diagram illustrates the relationship between the benchmarking infrastructure and the code under test.

**Benchmarking Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Micro-benchmark Loop"]
        B["Instrumentation Zone"]
        C["Statistical Filter"]
    end

    subgraph "Code Entity Space"
        A --- D["hwy::MeasureClosure"]
        D --> E["hwy::SampleUntilStable"]
        E --> F["hwy::timer::Start/Stop"]
        
        B --- G["PROFILER_ZONE"]
        G --> H["hwy::profiler::Zone"]
        H --> I["hwy::profiler::PerWorker"]
        
        C --- J["hwy::robust_statistics::Mode"]
        J --> K["hwy::nanobenchmark::Result"]
    end
```

**Nanobenchmark Execution Logic**
```mermaid
graph TD
    "Start" --> "hwy::Measure"
    "hwy::Measure" --> "UniqueInputs"
    "UniqueInputs" --> "NumSkip"["hwy::NumSkip (Determine Repetitions)"]
    "NumSkip" --> "SampleLoop"["SampleUntilStable Loop"]
    "SampleLoop" --> "Func"["User Function (FuncInput)"]
    "Func" --> "robust_statistics::Mode"
    "robust_statistics::Mode" --> "hwy::Result"
```

**Sources:** [hwy/nanobenchmark.h:1-163](), [hwy/nanobenchmark.cc:1-105](), [hwy/profiler.h:1-180](), [hwy/profiler.cc:1-147](), [hwy/timer.h:1-50]().

---

# Page: Example Programs

# Example Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/examples/README.md](hwy/examples/README.md)
- [hwy/examples/ctf_aes.cc](hwy/examples/ctf_aes.cc)
- [hwy/examples/dot_product_unroll.cc](hwy/examples/dot_product_unroll.cc)
- [hwy/examples/masks_and_logic.cc](hwy/examples/masks_and_logic.cc)
- [hwy/examples/matrix_transpose_scatter_gather.cc](hwy/examples/matrix_transpose_scatter_gather.cc)
- [hwy/examples/skeleton-inl.h](hwy/examples/skeleton-inl.h)
- [hwy/examples/skeleton.cc](hwy/examples/skeleton.cc)
- [hwy/examples/skeleton.h](hwy/examples/skeleton.h)
- [hwy/examples/skeleton_test.cc](hwy/examples/skeleton_test.cc)
- [hwy/examples/sum_array_advanced.cc](hwy/examples/sum_array_advanced.cc)
- [hwy/examples/sum_array_simple.cc](hwy/examples/sum_array_simple.cc)
- [hwy/print-inl.h](hwy/print-inl.h)

</details>



This page provides a technical walkthrough of the example programs included in the Highway library. These examples demonstrate the recommended project structure, dynamic dispatch patterns, and the usage of various SIMD operations ranging from simple arithmetic to hardware-accelerated cryptography.

## Project Structure and Skeleton

The `skeleton` example provides a template for structuring a Highway-based project that supports multiple SIMD targets through dynamic dispatch.

### Implementation Pattern
Highway projects typically consist of three file types:
1.  **Header (`.h`)**: Defines the public interface using standard C++ types. [hwy/examples/skeleton.h:19-38]().
2.  **Implementation (`.cc`)**: Contains the SIMD code wrapped in `HWY_NAMESPACE` and uses `HWY_EXPORT` to manage dispatch tables. [hwy/examples/skeleton.cc:38-131]().
3.  **Inlined Header (`-inl.h`)**: (Optional) Contains type-agnostic SIMD logic that can be shared across multiple translation units or targets while remaining inlineable. [hwy/examples/skeleton-inl.h:25-64]().

### Skeleton Components Diagram
The following diagram illustrates how the `skeleton` example bridges high-level API calls to target-specific SIMD implementations.

"Skeleton Code Entity Space"
```mermaid
graph TD
    subgraph "Public Interface (skeleton.h)"
        API["CallFloorLog2()"]
    end

    subgraph "Dynamic Dispatch (skeleton.cc)"
        HWY_EXPORT["HWY_EXPORT(FloorLog2)"]
        DISPATCH["HWY_DYNAMIC_DISPATCH(FloorLog2)"]
    end

    subgraph "Target-Specific Implementation (HWY_NAMESPACE)"
        IMPL["FloorLog2()"]
        OP["OneFloorLog2()"]
    end

    API --> DISPATCH
    DISPATCH --> HWY_EXPORT
    HWY_EXPORT -.-> IMPL
    IMPL --> OP
```
Sources: [hwy/examples/skeleton.h:26-36](), [hwy/examples/skeleton.cc:42-118]()

### Key Functions
*   `OneFloorLog2`: Demonstrates type conversion using `Rebind` tags and `PromoteTo`/`DemoteTo` ops. [hwy/examples/skeleton.cc:49-62]().
*   `MulAddLoop`: Located in `skeleton-inl.h`, it shows a width-agnostic loop using `hn::Lanes(d)`. [hwy/examples/skeleton-inl.h:46-57]().

---

## Array Summation (Simple vs. Advanced)

The `sum_array` examples demonstrate the evolution from basic SIMD loops to high-performance unrolled implementations.

### Comparison of Approaches

| Feature | `sum_array_simple.cc` | `sum_array_advanced.cc` |
| :--- | :--- | :--- |
| **Loop Style** | Single vector stride | 4x Unrolled [hwy/examples/sum_array_advanced.cc:54-62]() |
| **Alignment** | Unaligned (`LoadU`) | Aligned (`Load`) [hwy/examples/sum_array_advanced.cc:57]() |
| **Remainder** | Scalar loop [hwy/examples/sum_array_simple.cc:48-50]() | `LoadN` (Masked) [hwy/examples/sum_array_advanced.cc:83-90]() |
| **Reduction** | `ReduceSum` once | `ReduceSum` after merging unrolled sums [hwy/examples/sum_array_advanced.cc:92-95]() |

Sources: [hwy/examples/sum_array_simple.cc:35-52](), [hwy/examples/sum_array_advanced.cc:35-96]()

---

## Dot Product with Unrolling

The `dot_product_unroll.cc` example demonstrates using Fused Multiply-Add (`MulAdd`) to calculate dot products while masking instruction latency through unrolling.

### Execution Flow
1.  **Initialization**: Four accumulator vectors (`sum0` to `sum3`) are initialized to zero. [hwy/examples/dot_product_unroll.cc:47-50]().
2.  **Main Loop**: Processes 4x `Lanes(d)` elements per iteration. It uses `hn::MulAdd` to perform `a * b + sum` in a single step. [hwy/examples/dot_product_unroll.cc:58-69]().
3.  **Tail Handling**: Uses a switch-fallthrough pattern to handle remaining full vectors, followed by `LoadN` for the final partial vector. [hwy/examples/dot_product_unroll.cc:71-99]().

Sources: [hwy/examples/dot_product_unroll.cc:36-105]()

---

## Matrix Transpose (Scatter/Gather)

This example demonstrates non-contiguous memory access using index-based SIMD operations.

### Implementation Strategies
*   **Transpose via Scatter**: Loads a contiguous row from the input and uses `ScatterIndex` with a precomputed stride vector to write to columns in the output. [hwy/examples/matrix_transpose_scatter_gather.cc:67-102]().
*   **Transpose via Gather**: Uses `GatherIndex` to collect elements from a column in the input and uses `StoreU` to write them contiguously as a row in the output. [hwy/examples/matrix_transpose_scatter_gather.cc:105-140]().

### Index Generation
Both methods utilize `hn::Iota` multiplied by the matrix stride to generate the `stride_indices` vector. [hwy/examples/matrix_transpose_scatter_gather.cc:79](), [hwy/examples/matrix_transpose_scatter_gather.cc:117]().

---

## Masks and Logic

The `masks_and_logic.cc` example simulates an ASCII art renderer, demonstrating conditional branching within SIMD registers.

### Logic Flow Diagram
"Masking and Selection Logic"
```mermaid
graph LR
    subgraph "Input Space"
        VX["v_x (Iota)"]
        VY["y (Scalar)"]
    end

    subgraph "Mask Generation"
        M1["mask1 (Box1)"]
        M2["mask2 (Box2)"]
    end

    subgraph "Boolean Logic"
        MB["mask_both (And)"]
        M1O["mask1_only (AndNot)"]
        M2O["mask2_only (AndNot)"]
    end

    subgraph "Selection (IfThenElse)"
        PX["v_pixels"]
    end

    VX --> M1
    VY --> M1
    VX --> M2
    VY --> M2
    M1 --> MB
    M2 --> MB
    M1 --> M1O
    M2 --> M1O
    MB --> PX
    M1O --> PX
    M2O --> PX
```
Sources: [hwy/examples/masks_and_logic.cc:80-131]()

### Key Concepts
*   **RebindMask**: Converts a mask generated from `float` comparisons to be compatible with `int32_t` selection operations. [hwy/examples/masks_and_logic.cc:118-120]().
*   **IfThenElse Chaining**: Simulates nested `if/else if/else` blocks. The order of operations determines the priority of pixel characters ('X' vs '1' vs '2'). [hwy/examples/masks_and_logic.cc:125-128]().

---

## AES Cryptography

The `ctf_aes.cc` example provides a tutorial on hardware-accelerated block cipher operations.

### Implementation Details
*   **Fixed Width**: Uses `FixedTag<uint8_t, 16>` to ensure the vector is exactly 128 bits, matching the AES block size. [hwy/examples/ctf_aes.cc:95-97]().
*   **AESRound**: Performs a single round of AES encryption on a counter block and a candidate key to generate a keystream. [hwy/examples/ctf_aes.cc:120]().
*   **Masked Comparison**: Uses `FirstN(d, 5)` to create a mask for the first 5 bytes and `MaskedEq` to verify if the decrypted block starts with "GG EZ ". [hwy/examples/ctf_aes.cc:108-126]().

Sources: [hwy/examples/ctf_aes.cc:92-135]()

---

# Page: Nanobenchmark and Profiling

# Nanobenchmark and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/contrib/algo/find-inl.h](hwy/contrib/algo/find-inl.h)
- [hwy/contrib/math/math_benchmark.cc](hwy/contrib/math/math_benchmark.cc)
- [hwy/examples/benchmark.cc](hwy/examples/benchmark.cc)
- [hwy/examples/profiler_example.cc](hwy/examples/profiler_example.cc)
- [hwy/nanobenchmark.cc](hwy/nanobenchmark.cc)
- [hwy/nanobenchmark.h](hwy/nanobenchmark.h)
- [hwy/nanobenchmark_test.cc](hwy/nanobenchmark_test.cc)
- [hwy/perf_counters.cc](hwy/perf_counters.cc)
- [hwy/perf_counters.h](hwy/perf_counters.h)
- [hwy/profiler.cc](hwy/profiler.cc)
- [hwy/profiler.h](hwy/profiler.h)
- [hwy/robust_statistics.h](hwy/robust_statistics.h)
- [hwy/timer-inl.h](hwy/timer-inl.h)
- [hwy/timer.cc](hwy/timer.cc)
- [hwy/timer.h](hwy/timer.h)

</details>



This page details Highway's performance measurement infrastructure, which includes the `nanobenchmark` utility for high-precision micro-benchmarking and a hierarchical `profiler` for instrumenting complex code regions. These tools are designed to provide stable, reproducible measurements for SIMD code where branch prediction and instruction reordering significantly impact performance.

## Nanobenchmark Utility

The `nanobenchmark` utility provides high-precision measurements of short functions (often taking only tens of cycles). Unlike traditional benchmarks that repeat a function thousands of times with the same input, `nanobenchmark` varies inputs to prevent the CPU from perfectly predicting branches, providing a more realistic "warm cache" performance estimate [hwy/nanobenchmark.h:25-46]().

### Core Implementation Logic

The utility uses a sophisticated sampling strategy to find the central tendency of execution times while filtering out noise from system interrupts or frequency scaling.

1.  **Input Shuffling**: Inputs are replicated and shuffled to ensure the branch predictor cannot "learn" the sequence [hwy/nanobenchmark.cc:147-163]().
2.  **Adaptive Sampling**: The `SampleUntilStable` function increases the number of samples until the Median Absolute Deviation (MAD) falls below a target threshold [hwy/nanobenchmark.cc:40-97]().
3.  **Robust Statistics**: It uses the "Half Sample Mode" estimator, which is more robust to outliers and skewed distributions than a simple mean or median [hwy/robust_statistics.h:80-102]().
4.  **Timer Fences**: It utilizes CPU-specific fences (like `LFENCE` and `RDTSCP` on x86) to prevent instruction reordering from leaking into the measured region [hwy/timer.h:108-145]().

### Data Flow: Measurement Lifecycle

The following diagram illustrates how a closure is measured, from input distribution to final result.

**Nanobenchmark Data Flow**
```mermaid
graph TD
    subgraph "Preparation Phase"
        Input["FuncInput Array"] --> Unique["UniqueInputs()"]
        Unique --> NSkip["NumSkip() Estimates Resolution"]
        NSkip --> Rep["ReplicateInputs() Shuffled"]
    end

    subgraph "Execution Loop"
        Rep --> Closure["MeasureClosure() Loop"]
        Closure --> TStart["timer::Start()"]
        TStart --> Exec["Execute Lambda"]
        Exec --> TStop["timer::Stop()"]
        TStop --> Samples["Collect Samples"]
    end

    subgraph "Statistical Analysis"
        Samples --> Mode["robust_statistics::Mode()"]
        Mode --> MAD["MedianAbsoluteDeviation()"]
        MAD --> Result["hwy::Result {ticks, variability}"]
    end
```
Sources: [hwy/nanobenchmark.cc:109-144](), [hwy/nanobenchmark.cc:40-97](), [hwy/nanobenchmark.h:108-116]().

## Timer Infrastructure

Highway provides a cross-platform timer abstraction in `hwy/timer.h` that accesses high-resolution hardware counters.

### Key Functions and Entities
*   `hwy::timer::Ticks`: A 64-bit unsigned integer representing platform-specific timer values (e.g., CPU cycles on x86) [hwy/timer.h:100-102]().
*   `hwy::timer::Start()`: Captures a starting timestamp using appropriate memory fences [hwy/timer.h:155-180]().
*   `hwy::timer::Stop()`: Captures an ending timestamp, ensuring all prior instructions in the measured region have completed [hwy/timer.h:193-214]().
*   `platform::InvariantTicksPerSecond()`: Estimates the frequency of the hardware clock to allow conversion of ticks to seconds [hwy/timer.cc:138-158]().

### Hardware Implementation Table

| Architecture | Implementation | Mechanism |
| :--- | :--- | :--- |
| **x86** | `LFENCE` + `RDTSC` / `RDTSCP` | Hardware cycle counter with serializing fences [hwy/timer.h:162-180](). |
| **ARM A64** | `mrs cntvct_el0` | Virtual count register [hwy/timer.h:159-161](). |
| **PowerPC** | `mfspr 268` | Time Base Register [hwy/timer.h:157-158](). |
| **Windows** | `QueryPerformanceCounter` | OS-level high-resolution timer [hwy/timer.cc:146-149](). |

Sources: [hwy/timer.h:155-214](), [hwy/timer.cc:138-158]().

## Hierarchical Profiler

The `Profiler` class provides low-overhead instrumentation for code regions (Zones). It is designed for multi-threaded applications and calculates both self-time and inclusive time for nested zones [hwy/profiler.h:28-46]().

### System Components

**Profiler Code Entity Map**
```mermaid
classDiagram
    class Profiler {
        +Get()$ Profiler
        +PrintResults()
        -workers_ : PerWorker[kMaxWorkers]
        -string_table_ : StringTable
    }
    class PerWorker {
        +EnterZone(ZoneHandle)
        +ExitZone()
        -stack_ : uint64_t[kMaxDepth]
        -accumulators_ : Accumulator[kMaxZones]
    }
    class Zone {
        <<RAII>>
        +Zone(Profiler, global_idx, ZoneHandle)
    }
    class ZoneHandle {
        +ZoneIdx()
        +Flags()
    }
    
    Profiler "1" *-- "256" PerWorker : manages
    PerWorker "1" -- "128" Accumulator : stores results
    Zone ..> PerWorker : calls Enter/Exit
```
Sources: [hwy/profiler.h:160-250](), [hwy/profiler.h:431-480]().

### Features and Implementation
*   **Zero-Overhead when Disabled**: If `PROFILER_ENABLED` is 0, all macros expand to empty statements or mock objects [hwy/profiler.h:48-51]().
*   **Overhead Compensation**: Upon initialization, the profiler measures its own internal overhead (timer latency and state updates) and subtracts these from subsequent measurements [hwy/profiler.cc:43-102]().
*   **String Table**: Zone names are stored in a thread-safe, lock-free string table to minimize impact on the critical path [hwy/profiler.h:81-148]().
*   **Inclusive vs. Self Time**: Using `ProfilerFlags::kInclusive` allows a zone to report total time including children; otherwise, child zone time is subtracted from the parent's self-time [hwy/profiler.h:71-76]().

### Usage Macros
*   `PROFILER_ZONE(name)`: Creates an RAII zone for the current scope [hwy/profiler.h:31-32]().
*   `PROFILER_FUNC`: Automatically names the zone after the current function [hwy/profiler.h:32-33]().

Sources: [hwy/profiler.h:28-46](), [hwy/profiler.cc:104-136]().

## Performance Counters

Highway includes a `PerfCounters` class (primarily for Linux) that interfaces with the kernel `perf_event_open` API. This allows measuring hardware events such as:
*   `kCycles`: CPU cycles.
*   `kInstructions`: Retired instructions.
*   `kL1Resources`: Cache misses or accesses.

This is particularly useful for calculating **Instructions Per Cycle (IPC)** to determine if SIMD code is compute-bound or memory-bound.

Sources: [hwy/perf_counters.h:28-50](), [hwy/perf_counters.cc:110-150]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODULE.bazel](MODULE.bazel)
- [debian/changelog](debian/changelog)
- [g3doc/faq.md](g3doc/faq.md)
- [g3doc/impl_details.md](g3doc/impl_details.md)
- [g3doc/quick_reference.md](g3doc/quick_reference.md)
- [hwy/base.h](hwy/base.h)
- [hwy/detect_compiler_arch.h](hwy/detect_compiler_arch.h)
- [hwy/detect_targets.h](hwy/detect_targets.h)
- [hwy/foreach_target.h](hwy/foreach_target.h)
- [hwy/highway.h](hwy/highway.h)
- [hwy/ops/arm_sve-inl.h](hwy/ops/arm_sve-inl.h)
- [hwy/ops/rvv-inl.h](hwy/ops/rvv-inl.h)
- [hwy/ops/set_macros-inl.h](hwy/ops/set_macros-inl.h)
- [hwy/ops/shared-inl.h](hwy/ops/shared-inl.h)
- [hwy/ops/x86_128-inl.h](hwy/ops/x86_128-inl.h)
- [hwy/ops/x86_256-inl.h](hwy/ops/x86_256-inl.h)
- [hwy/targets.cc](hwy/targets.cc)
- [hwy/targets.h](hwy/targets.h)
- [hwy/targets_test.cc](hwy/targets_test.cc)
- [hwy/tests/list_targets.cc](hwy/tests/list_targets.cc)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the Highway SIMD library.

## Purpose and Scope

Highway is a C++ library providing platform-agnostic SIMD "ops" that map to platform-specific intrinsics [g3doc/quick_reference.md:5-7](). This glossary serves as a technical reference for engineers to understand the internal nomenclature, type system descriptors, and dispatch mechanisms used to achieve performance portability across x86, ARM, RISC-V, and other architectures.

---

## A

### ABI (Application Binary Interface)
The set of rules determining how functions are called and how data is passed in registers or on the stack. Highway recommends avoiding passing vector arguments to top-level dispatch functions due to differing ABIs across platforms [g3doc/quick_reference.md:63-66]().

### AlignedAllocator
A utility for allocating memory with alignment suitable for SIMD `Load` and `Store` operations [g3doc/quick_reference.md:100-101]().
*   **Source:** [hwy/aligned_allocator.h:1-]()

---

## B

### Baseline Target
The instruction set enabled by the compiler flags (e.g., `-mavx2`). Highway uses this as a minimum guaranteed target for static dispatch [g3doc/quick_reference.md:18-22]().

### BF16 (BFloat16)
A 16-bit floating-point format with the same dynamic range as `float32` but reduced precision. Highway provides `bfloat16_t` and corresponding SIMD operations even on platforms where it must be emulated [hwy/base.h:92-98](), [hwy/ops/shared-inl.h:92-98]().

---

## C

### CappedTag
A descriptor for a vector that has a maximum lane count. It is defined as `CappedTag<T, N>` [hwy/highway.h:59-59](). It is used when an algorithm needs to limit the vector width regardless of the hardware's maximum capability.

---

## D

### D (Descriptor / Tag)
In Highway code, `D` (or `d`) usually refers to an instance of the `Simd<T, N, kPow2>` class [hwy/ops/shared-inl.h:179-180](). This is a zero-sized tag used to select the correct function overload for a specific lane type and vector length [hwy/ops/shared-inl.h:180-192]().

### Dynamic Dispatch
The process of choosing the best available SIMD implementation at runtime based on the host CPU's features [g3doc/quick_reference.md:24-25](). This is facilitated by the `HWY_DYNAMIC_DISPATCH` macro [g3doc/quick_reference.md:32-33]().

### DFromV / DFromM
Type traits used to recover the descriptor (Tag) type from a Vector (`V`) or Mask (`M`) type [hwy/ops/x86_128-inl.h:204-208]().

### System Architecture: Dispatch Data Flow
The following diagram illustrates how Highway bridges natural language target requests to specific code entities during dynamic dispatch.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Run my_func on best SIMD'"]
    end

    subgraph "Code Entity Space (hwy/highway.h)"
        HD["HWY_DYNAMIC_DISPATCH(my_func)"]
        HT["HWY_TARGETS (Bitmask)"]
        GT["GetChosenTarget()"]
    end

    subgraph "Target-Specific Namespaces (hwy/ops/*)"
        NAVX2["N_AVX2::my_func"]
        NNEON["N_NEON::my_func"]
        NRVV["N_RVV::my_func"]
    end

    UserReq --> HD
    HD --> GT
    GT -- "Matches Bitmask" --> HT
    HT -- "Dispatches to" --> NAVX2
    HT -- "Dispatches to" --> NNEON
    HT -- "Dispatches to" --> NRVV
```
**Sources:** [hwy/highway.h:62-132](), [g3doc/quick_reference.md:24-60]()

---

## F

### ForeachTarget
A mechanism using `hwy/foreach_target.h` to re-include a translation unit multiple times, once for each enabled target, to generate multiple versions of the same algorithm [g3doc/quick_reference.md:96-98]().

---

## H

### HWY_ATTR
A macro used to apply the necessary compiler pragmas/attributes to a function or lambda so that it can contain SIMD intrinsics [g3doc/quick_reference.md:132-135]().

### HWY_NAMESPACE
A namespace that changes its name for every compilation pass (e.g., `N_AVX2`, `N_SSE4`). This prevents One Definition Rule (ODR) violations when the same source is compiled for multiple targets [g3doc/quick_reference.md:137-139]().

---

## K

### kPow2
A template parameter in `Simd<T, N, kPow2>` representing a scaling factor for the vector length [hwy/ops/shared-inl.h:187-192]().
*   `0`: Full vector.
*   `-1`: Half vector.
*   `1`: Two full vectors ganged together (e.g., for RVV LMUL=2).

---

## L

### Lane
An individual element within a SIMD vector [g3doc/quick_reference.md:143-144](). For example, a 128-bit vector of `int32_t` has 4 lanes.

### LMUL (Length Multiplier)
A concept from RISC-V Vector (RVV) extension where multiple architectural registers are grouped to form a longer vector. Highway maps this to the `kPow2` parameter [hwy/ops/rvv-inl.h:55-61](), [hwy/ops/shared-inl.h:188-189]().

---

## M

### Mask
A special vector type (e.g., `Mask128`, `Mask256`) containing boolean values, typically used for conditional operations (predication) [hwy/ops/x86_128-inl.h:186-202]().

---

## O

### Ops
Platform-agnostic pure functions (e.g., `Add`, `Load`, `Store`) provided by Highway that operate on vector types [g3doc/quick_reference.md:5-7]().

---

## R

### Raw128 / Raw256 / Raw512
Internal structs used to map Highway vector classes to underlying hardware intrinsic types (e.g., `__m128i`, `__m256`, `svint32_t`) [hwy/ops/x86_128-inl.h:82-101](), [hwy/ops/x86_256-inl.h:91-110]().

---

## S

### Scalable Vector
Vectors whose length is not known at compile time (e.g., ARM SVE, RISC-V RVV) [hwy/ops/arm_sve-inl.h:17-18](), [hwy/ops/rvv-inl.h:16-17]().

### ScalableTag
A descriptor for a vector that uses the full hardware width, even if that width is unknown at compile time. Defined as `ScalableTag<T>` [hwy/highway.h:47-47]().

### Simd (The Tag Type)
The core template class `Simd<T, N, kPow2>` used throughout the library as a "tag" to dispatch to the correct SIMD implementation [hwy/ops/shared-inl.h:179-192]().

### SIMD Type Mapping
This diagram bridges the natural language concept of a "Vector" to the specific C++ entities used in the Highway implementation.

```mermaid
graph LR
    subgraph "Natural Language"
        VType["'32-bit Integer Vector'"]
        TagType["'Full Width Descriptor'"]
    end

    subgraph "Code Entities (hwy/ops/x86_128-inl.h)"
        SimdTag["Simd<int32_t, 4, 0>"]
        VecClass["Vec128<int32_t>"]
        RawType["__m128i"]
    end

    subgraph "Internal Logic"
        ZeroFn["Zero(SimdTag)"]
    end

    VType --> VecClass
    TagType --> SimdTag
    VecClass -- "Wraps" --> RawType
    SimdTag -- "Passed to" --> ZeroFn
    ZeroFn -- "Returns" --> VecClass
```
**Sources:** [hwy/ops/x86_128-inl.h:103-139](), [hwy/ops/shared-inl.h:179-200]()

---

## T

### Target
A specific instruction set architecture (ISA) or extension (e.g., `HWY_AVX3`, `HWY_NEON`, `HWY_RVV`). Each target is assigned a unique bit value [hwy/detect_targets.h:50-145]().

### TFromD
A type trait that extracts the lane type `T` from a descriptor `D` (e.g., `TFromD<Simd<int32_t, 4, 0>>` is `int32_t`) [hwy/ops/shared-inl.h:203-204]().

---

## V

### Vec128 / Vec256 / Vec512
Platform-specific vector wrapper classes for fixed-size SIMD registers [hwy/ops/x86_128-inl.h:103-139](), [hwy/ops/x86_256-inl.h:112-148]().

### VFromD
A type trait that returns the Vector type associated with a Descriptor `D`. For example, `VFromD<Simd<float, 4, 0>>` on SSE4 would be `Vec128<float>` [hwy/ops/shared-inl.h:215-217]().