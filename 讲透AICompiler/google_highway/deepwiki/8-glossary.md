<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 8 Glossary · fetched 2026-11-17 -->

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