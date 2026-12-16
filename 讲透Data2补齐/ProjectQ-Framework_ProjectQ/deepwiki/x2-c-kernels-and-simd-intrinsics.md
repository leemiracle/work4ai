<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · extra page C++ Kernels and SIMD Intrinsics · fetched 2026-11-22 -->

# C++ Kernels and SIMD Intrinsics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/backends/_sim/_cppkernels/fusion.hpp](projectq/backends/_sim/_cppkernels/fusion.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel1.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel1.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel3.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel3.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel4.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel4.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel5.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel5.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel1.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel1.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel3.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel3.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel4.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel4.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel5.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel5.hpp)

</details>



## Purpose and Scope

The `_cppkernels` module (`projectq/backends/_sim/_cppkernels/`) provides high-performance C++ backend kernels for the ProjectQ state-vector quantum simulator. It implements advanced quantum gate fusion, vectorized SIMD intrinsics (AVX `__m256d`), fallback scalar computation (`nointrin`), memory alignment (`aligned_allocator`), and multi-threaded parallel execution via OpenMP. This page details the architectural design, core classes, data flow, and mathematical kernels that accelerate quantum circuit simulation.

---

## 1. Overview of `_cppkernels` Architecture

The C++ kernel subsystem is designed to minimize memory overhead and maximize instruction-level parallelism (ILP) and thread-level parallelism when updating the quantum state vector $\psi$. Instead of applying individual gate operations sequentially, the simulation pipeline aggregates compatible gates via gate fusion into multi-qubit unitary matrices, which are then dispatched to optimized C++ kernels ranging from 1 to 5 qubits.

Depending on hardware support determined during compilation, the kernel layer selects either scalar loops (`nointrin`) or AVX vector intrinsics (`intrin`), parallelized over amplitude indices using OpenMP directives.

```mermaid
graph TD
    subcode["Code Entity Space"]
    MainEngine["MainEngine / Simulator Backend"] -->|Queue & Fusion| FusionClass["Fusion (fusion.hpp)"]
    FusionClass -->|Generates Fused Unitary Matrix| ItemClass["Item (fusion.hpp)"]
    ItemClass -->|Dispatches Fused Gate & Qubit Indices| KernelDispatcher["kernel() (kernel1.hpp - kernel5.hpp)"]
    KernelDispatcher -->|OpenMP Parallel Loop| OMP["#pragma omp for schedule(static)"]
    OMP -->|Scalar Fallback| NoIntrin["nointrin/kernel_core"]
    OMP -->|AVX Vectorized| Intrin["intrin/kernel_core (__m256d)"]
end
```

**Sources:**
- `projectq/backends/_sim/_cppkernels/fusion.hpp:39-165]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:31-71]()`

---

## 2. Gate Fusion Mechanics (`fusion.hpp`)

Before executing numerical updates on the state vector, the `Fusion` engine accumulates gate operations to reduce memory bandwidth bottlenecks.

### Core Classes

- `Item`: Represents a single unitary matrix operation acting on a specific subset of qubit indices (`projectq/backends/_sim/_cppkernels/fusion.hpp:25-37]`). It stores:
  - `mat_`: A 2D vector of complex numbers (`std::complex<double>`) aligned with 64-byte boundaries (`projectq/backends/_sim/_cppkernels/fusion.hpp:30]()`).
  - `idx_`: An `IndexVector` of active qubit indices (`projectq/backends/_sim/_cppkernels/fusion.hpp:28]()`).
- `Fusion`: Manages a collection of `Item` instances and global control qubits (`projectq/backends/_sim/_cppkernels/fusion.hpp:39-165]`). Key methods include:
  - `insert()`: Adds a gate matrix and its target/control indices to the fusion queue (`projectq/backends/_sim/_cppkernels/fusion.hpp:56-63]`).
  - `handle_controls()` and `add_controls()`: Dynamically incorporate control qubits into the matrix representation when control masks change across queued gates (`projectq/backends/_sim/_cppkernels/fusion.hpp:112-160]`).
  - `perform_fusion()`: Combines all queued items into a single overarching unitary matrix `fused_matrix` spanning all involved qubits (`projectq/backends/_sim/_cppkernels/fusion.hpp:65-109]`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    InsertCall["Fusion::insert(Matrix, IndexVector, ctrl_list)"] --> HandleCtrls["Fusion::handle_controls()"]
    HandleCtrls -->|Expands Matrix Dimensions| AddCtrls["Fusion::add_controls()"]
    HandleCtrls --> StoreItem["Item(Matrix, IndexVector) pushed to items_"]
    StoreItem --> PerformFusion["Fusion::perform_fusion()"]
    PerformFusion --> BuildMatrix["Constructs fused_matrix (1UL << N)"]
end
```

**Sources:**
- `projectq/backends/_sim/_cppkernels/fusion.hpp:25-165]()`

---

## 3. Non-Intrinsified Kernels (`nointrin`)

When SIMD instructions are disabled or unavailable, the `nointrin` directory provides standard C++ template implementations for kernel dimensions 1 through 5.

### Implementation Details

Each kernel file (`kernel1.hpp` through `kernel5.hpp`) defines two main templates:
1. `kernel_core()`: Performs the matrix-vector multiplication for a block of amplitudes determined by bit strides (`d0`, `d1`, etc.) (`projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:15-29]`).
2. `kernel()`: Iterates over the state vector `psi` using OpenMP parallel loops with static scheduling (`projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]`).

For example, in 2-qubit non-intrinsified kernels:
```cpp
template <class V, class M>
void kernel(V &psi, unsigned id1, unsigned id0, M const& m, std::size_t ctrlmask)
{
    std::size_t n = psi.size();
    std::size_t d0 = 1UL << id0;
    std::size_t d1 = 1UL << id1;
    std::size_t dsorted[] = {d0 , d1};
    std::sort(dsorted, dsorted + 2, std::greater<std::size_t>());

    if (ctrlmask == 0){
        #pragma omp for collapse(LOOP_COLLAPSE2) schedule(static)
        for (std::size_t i0 = 0; i0 < n; i0 += 2 * dsorted[0]){
            for (std::size_t i1 = 0; i1 < dsorted[0]; i1 += 2 * dsorted[1]){
                for (std::size_t i2 = 0; i2 < dsorted[1]; ++i2){
                    kernel_core(psi, i0 + i1 + i2, d0, d1, m);
                }
            }
        }
    }
    // ... control mask handling ...
}
```
*(Cited from `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62()`)*

**Sources:**
- `projectq/backends/_sim/_cppkernels/nointrin/kernel1.hpp:15-53]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:15-62]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel3.hpp:15-87]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel4.hpp:15-93]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel5.hpp:15-85]()`

---

## 4. AVX/SIMD Intrinsified Kernels (`intrin`)

For x86_64 architectures supporting AVX, the `intrin` kernels utilize 256-bit vector registers (`__m256d`) packing pairs of double-precision complex numbers (real and imaginary parts).

### Key Intrinsics and Transformations
- **Loading & Storing**: Uses `load()`, `load2()`, and `_mm256_storeu2_m128d()` to load and store complex amplitudes efficiently across non-contiguous memory strides (`projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:18-28]`).
- **Matrix Transformation (`mmt`)**: Precomputes transposed and sign-permuted matrix representations (`mmt`) using `_mm256_permute_pd` and `_mm256_mul_pd` to streamline complex multiplication inside the kernel core (`projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:38-45]`).

```cpp
template <class V, class M>
inline void kernel_core(V &psi, std::size_t I, std::size_t d0, std::size_t d1, M const& m, M const& mt)
{
    __m256d v[4];

    v[0] = load2(&psi[I]);
    v[1] = load2(&psi[I + d0]);
    v[2] = load2(&psi[I + d1]);
    v[3] = load2(&psi[I + d0 + d1]);

    _mm256_storeu2_m128d((double*)&psi[I + d0], (double*)&psi[I], add(mul(v[0], m[0], mt[0]), add(mul(v[1], m[1], mt[1]), add(mul(v[2], m[2], mt[2]), mul(v[3], m[3], mt[3])))));
    _mm256_storeu2_m128d((double*)&psi[I + d0 + d1], (double*)&psi[I + d1], add(mul(v[0], m[4], mt[4]), add(mul(v[1], m[5], mt[5]), add(mul(v[2], m[6], mt[6]), mul(v[3], m[7], mt[7])))));
}
```
*(Cited from `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:15-28()`)*

**Sources:**
- `projectq/backends/_sim/_cppkernels/intrin/kernel1.hpp:15-62]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:15-71]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel3.hpp:15-90]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel4.hpp:15-89]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel5.hpp:15-81]()`

---

## 5. Alignment and OpenMP Parallelization

### Memory Alignment
To support vector load/store instructions and prevent unaligned access penalties, dynamic structures and matrices rely on `aligned_allocator` configured with 64-byte alignment (`projectq/backends/_sim/_cppkernels/fusion.hpp:23-30]`).

### OpenMP Loop Scheduling
Kernel loops partition the state vector space across available CPU threads using OpenMP (`#pragma omp for schedule(static)`). Index bit strides are sorted in descending order (`std::sort(dsorted, ...)`) to ensure cache-friendly memory access patterns and correct loop collapse dimensionality (`LOOP_COLLAPSE1` through `LOOP_COLLAPSE3`) (`projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]`).

**Sources:**
- `projectq/backends/_sim/_cppkernels/fusion.hpp:23-30]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:31-71]()`

---

