<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 2 Core Architecture · fetched 2026-11-17 -->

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

