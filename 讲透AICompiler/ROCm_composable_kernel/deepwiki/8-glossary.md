<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/Contributors_Guide.rst](docs/Contributors_Guide.rst)
- [docs/conceptual/CK-Tile-intra-inter-wave.rst](docs/conceptual/CK-Tile-intra-inter-wave.rst)
- [docs/conceptual/ck_tile/buffer_views.rst](docs/conceptual/ck_tile/buffer_views.rst)
- [docs/conceptual/ck_tile/convolution_example.rst](docs/conceptual/ck_tile/convolution_example.rst)
- [docs/conceptual/ck_tile/coordinate_movement.rst](docs/conceptual/ck_tile/coordinate_movement.rst)
- [docs/conceptual/ck_tile/index.rst](docs/conceptual/ck_tile/index.rst)
- [docs/conceptual/ck_tile/introduction_motivation.rst](docs/conceptual/ck_tile/introduction_motivation.rst)
- [docs/conceptual/ck_tile/terminology.rst](docs/conceptual/ck_tile/terminology.rst)
- [docs/conf.py](docs/conf.py)
- [docs/data/reference/precision-support.yaml](docs/data/reference/precision-support.yaml)
- [docs/index.rst](docs/index.rst)
- [docs/install/Composable-Kernel-build.rst](docs/install/Composable-Kernel-build.rst)
- [docs/install/Composable-Kernel-install.rst](docs/install/Composable-Kernel-install.rst)
- [docs/reference/Composable-Kernel-Glossary.rst](docs/reference/Composable-Kernel-Glossary.rst)
- [docs/reference/Composable-Kernel-wrapper.rst](docs/reference/Composable-Kernel-wrapper.rst)
- [docs/reference/Composable_Kernel_custom_types.rst](docs/reference/Composable_Kernel_custom_types.rst)
- [docs/reference/Composable_Kernel_data_type_support.rst](docs/reference/Composable_Kernel_data_type_support.rst)
- [docs/reference/Composable_Kernel_supported_scalar_types.rst](docs/reference/Composable_Kernel_supported_scalar_types.rst)
- [docs/reference/Composable_Kernel_vector_utilities.rst](docs/reference/Composable_Kernel_vector_utilities.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/sphinx/requirements.txt](docs/sphinx/requirements.txt)
- [docs/tutorial/Composable-Kernel-examples.rst](docs/tutorial/Composable-Kernel-examples.rst)
- [include/ck/ck.hpp](include/ck/ck.hpp)
- [include/ck/host_utility/device_prop.hpp](include/ck/host_utility/device_prop.hpp)
- [include/ck/utility/amd_buffer_addressing.hpp](include/ck/utility/amd_buffer_addressing.hpp)
- [include/ck/utility/amd_buffer_addressing_builtins.hpp](include/ck/utility/amd_buffer_addressing_builtins.hpp)
- [include/ck/utility/amd_inline_asm.hpp](include/ck/utility/amd_inline_asm.hpp)
- [include/ck/utility/amd_transpose_load.hpp](include/ck/utility/amd_transpose_load.hpp)
- [include/ck/utility/dynamic_buffer.hpp](include/ck/utility/dynamic_buffer.hpp)
- [include/ck_tile/core.hpp](include/ck_tile/core.hpp)
- [include/ck_tile/core/arch/amd_buffer_addressing.hpp](include/ck_tile/core/arch/amd_buffer_addressing.hpp)
- [include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp](include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp)
- [include/ck_tile/core/arch/arch.hpp](include/ck_tile/core/arch/arch.hpp)
- [include/ck_tile/core/arch/utility.hpp](include/ck_tile/core/arch/utility.hpp)
- [include/ck_tile/core/config.hpp](include/ck_tile/core/config.hpp)
- [include/ck_tile/core/numeric/mxfp_scale.hpp](include/ck_tile/core/numeric/mxfp_scale.hpp)
- [include/ck_tile/core/numeric/pk_int4.hpp](include/ck_tile/core/numeric/pk_int4.hpp)
- [include/ck_tile/core/numeric/vector_type.hpp](include/ck_tile/core/numeric/vector_type.hpp)
- [include/ck_tile/core/tensor/buffer_view.hpp](include/ck_tile/core/tensor/buffer_view.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm.hpp](include/ck_tile/ops/gemm/warp/warp_gemm.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_16bit_traits.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_16bit_traits.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_8bit_traits.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_8bit_traits.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_base_traits.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_base_traits.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_impl.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_impl.hpp)
- [include/ck_tile/ops/gemm/warp/warp_wmma_gemm.hpp](include/ck_tile/ops/gemm/warp/warp_wmma_gemm.hpp)
- [test/ck_tile/gemm_mx/CMakeLists.txt](test/ck_tile/gemm_mx/CMakeLists.txt)
- [test/ck_tile/warp_gemm/CMakeLists.txt](test/ck_tile/warp_gemm/CMakeLists.txt)
- [test/ck_tile/warp_gemm/test_f32_16x16x128_fp4.cpp](test/ck_tile/warp_gemm/test_f32_16x16x128_fp4.cpp)
- [test/ck_tile/warp_gemm/test_f32_32x16x128_fp4.cpp](test/ck_tile/warp_gemm/test_f32_32x16x128_fp4.cpp)
- [test/ck_tile/warp_gemm/test_f64_16x16x4_mfma.cpp](test/ck_tile/warp_gemm/test_f64_16x16x4_mfma.cpp)
- [test/ck_tile/warp_gemm/test_fp8_bf8_mfma_asymmetric_access.cpp](test/ck_tile/warp_gemm/test_fp8_bf8_mfma_asymmetric_access.cpp)
- [test/ck_tile/warp_gemm/test_gemm_util.hpp](test/ck_tile/warp_gemm/test_gemm_util.hpp)
- [test/ck_tile/warp_gemm/test_wmma_bf16f32_16x16x32.cpp](test/ck_tile/warp_gemm/test_wmma_bf16f32_16x16x32.cpp)
- [test/s_prefetch_op/CMakeLists.txt](test/s_prefetch_op/CMakeLists.txt)
- [test/s_prefetch_op/s_prefetch_op.cpp](test/s_prefetch_op/s_prefetch_op.cpp)
- [test/s_prefetch_op/s_prefetch_op_util.hpp](test/s_prefetch_op/s_prefetch_op_util.hpp)
- [test_data/requirements.txt](test_data/requirements.txt)

</details>



This page defines key technical terms, jargon, abbreviations, and domain-specific concepts used throughout the Composable Kernel (CK) codebase. It details their implementation aspects, data flow roles, and points to relevant code files and line ranges for in-depth inspection. This glossary is aimed at developers and technical integrators familiar with GPU programming, particularly on AMD architectures.

---

## XDL (eXtended Data Layout)

**Definition:**  
XDL is a tiled data layout abstraction and kernel design methodology used in CK for mapping matrices onto GPU threads and waves. It forms the foundation of many optimized GEMM and convolution kernels by arranging data in chunked tiles for efficient vectorized and multi-level memory access.

**Implementation and Role:**  
- The XDL layout enables decomposition of matrix multiplications into multiple tile operations, leveraging thread- and wave-level parallelism.  
- XDL layouts are heavily involved in shuffle (`cshuffle`) operations to improve memory coalescing and data reuse.  
- The legacy gridwise GEMM implementations embody XDL logic and variants like preshuffle optimizations.

**Code pointers:**  
- `include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_mx.hpp:1-250` ()  
- `include/ck_tile/core/arch/arch.hpp:35-52` ()  

Sources: `include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_mx.hpp:1-250`(), `include/ck_tile/core/arch/arch.hpp:35-52`()

---

## MFMA (Matrix Fused Multiply-Add)

**Definition:**  
MFMA is an AMD GPU hardware instruction for highly efficient matrix multiplication fused with addition at the wavefront level. It operates on packed operands to deliver high throughput FP16/BF16/FP32 computations.

**Implementation and Role:**  
- Warp-level GEMM kernels dispatch MFMA instructions for matrix multiply-accumulate operations.  
- `WarpGemmAttributeMfmaImpl*` classes define the traits and dispatch logic for various MFMA instantiations.  
- The MFMA pipeline is managed via `warp_gemm.hpp` and `warp_gemm_dispatcher.hpp` which select instruction versions based on data types and problem sizes.  
- Inline assembly macros like `DISPATCH_MFMA_` execute the instruction on vectors.

**Code pointers:**  
- `include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:68-180` ()  
- `include/ck_tile/ops/gemm/warp/warp_gemm.hpp:4-90` ()  
- `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-110` ()  

Sources: `include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:68-180`(), `include/ck_tile/ops/gemm/warp/warp_gemm.hpp:4-90`(), `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-110`()

---

## WMMA (Wave Matrix Multiply-Accumulate)

**Definition:**  
WMMA is AMD's newer wave-level matrix multiply-accumulate instruction optimized for newer GFX11+ architectures, supporting mixed precision and larger tile sizes. It differs from MFMA mainly in opcode and register layout.

**Implementation and Role:**  
- WMMA kernels are designed for newer AMD GPUs with 16x16x4 tiles and various transposition modes.  
- Implemented via associated dispatcher specializations in `warp_gemm_dispatcher.hpp`.  
- The `Dispatcher` template struct specialized with `WmmaTag` manages WMMA usage.

**Code pointers:**  
- `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:70-105` ()  

Sources: `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:70-105`()

---

## MX (Microscaling)

**Definition:**  
Microscaling (MX) is a precision scaling framework in CK for quantized/mixed precision computations such as fp4, bf16, or fp8 data types. It offers utilities for type conversion, scaling, and accumulation with reduced precision.

**Implementation and Role:**  
- MX utilities are implemented across core type and scaling files.  
- Provides runtime type conversion functions and scaling operators used in GEMM and FMHA kernels for quantization-aware computations.  
- Combined with XDL and MFMA to enable efficient mixed-precision operations.

**Code pointers:**  
- `include/ck_tile/core.hpp:74-97` ()  

Sources: `include/ck_tile/core.hpp:74-97`()

---

## LDS (Local Data Store)

**Definition:**  
LDS is the fast on-chip scratchpad memory on AMD GPUs used for inter-thread communication within a compute unit. Kernels utilize LDS to stage tiles when performing cooperative operations like matrix multiplications or convolution.

**Implementation and Role:**  
- Managed implicitly via buffer and tensor abstractions.  
- Buffer resource and addressing use AMD-specific inline assembly buffer load/store instructions targeting LDS address space.  
- The constructs `buffer_resource` and `make_wave_buffer_resource` abstract resource handles for LDS buffers.  
- LDS-specific addressing and atomic operations are implemented for synchronization of partial results.

**Code pointers:**  
- `include/ck_tile/core/arch/amd_buffer_addressing.hpp:52-88` ()  
- `include/ck_tile/core/config.hpp:61-74` ()  

Sources: `include/ck_tile/core/arch/amd_buffer_addressing.hpp:52-88`(), `include/ck_tile/core/config.hpp:61-74`()

---

## P/Y/X/R/D Spaces (Tensor Coordinate Spaces)

**Definition:**  
These labels represent multi-dimensional index spaces in convolutional and tensor computations:  
- P: Output spatial height×width (or general position)  
- Y: Filter spatial height  
- X: Filter spatial width  
- R: Input spatial height  
- D: Input spatial width  

**Implementation and Role:**  
- Used primarily in convolution to GEMM transformations where convolution tensors are reinterpreted or rearranged as matrices.  
- Coordinate transformation utilities in CK (`coordinate_transform.hpp`) provide mapping between these spaces and tensor views.  
- Tile distributions and window abstractions support slicing these logical spaces for tiled compute kernels.

**Code pointers:**  
- `include/ck_tile/core.hpp:6-8` ()  

Sources: `include/ck_tile/core.hpp:6-8`()

---

## cshuffle (Coordinate Shuffle)

**Definition:**  
A data shuffle technique where tensor coordinates are permuted to match warp/wave/vector layouts, optimizing memory accesses and vectorization.

**Implementation and Role:**  
- Enables reshuffling of operand indices to improve cache and LDS usage.  
- Used in XDL-based GEMM to efficiently map data tiles from global memory into registers and LDS with minimal overhead.

**Code pointers:**  
- `include/ck_tile/core/tensor/shuffle_tile.hpp:1-20` ()  

Sources: `include/ck_tile/core/tensor/shuffle_tile.hpp:1-20`()

---

## preshuffle

**Definition:**  
A preprocessing step where input data (typically the B matrix) is rearranged and shuffled in advance (offline or kernel startup) to enhance access locality and simplify runtime indexing.

**Implementation and Role:**  
- Used in optimized GEMM implementations for batching and memory coalescing.  
- Enables kernels to load the B matrix efficiently using precomputed offsets.

**Code pointers:**  
- `include/ck_tile/core.hpp:1-145` ()  

Sources: `include/ck_tile/core.hpp:1-145`()

---

## flatmm

**Definition:**  
Flat Matrix-Matrix multiplication is a GEMM optimization where one operand (usually weights/B) is pre-transformed (flattened and preshuffled) to maximize throughput and reduce instruction overhead.

**Implementation and Role:**  
- Integrated with preshuffle concepts to enable efficient batched GEMM operations.  
- Improves memory hierarchy utilization for large recurrent matrix multiplications.

**Code pointers:**  
- `include/ck_tile/core.hpp:1-145` ()  

Sources: `include/ck_tile/core.hpp:1-145`()

---

## StreamK

**Definition:**  
A tiled GEMM scheduling strategy where the K dimension is split and processed over multiple blocks (split-K), with partial results streamed and reduced asynchronously.

**Implementation and Role:**  
- Enables better load balancing for large matrix multiplications and supports two-stage reduction of partial results.  
- CK Tile implements StreamK using tile partitioners and schedulers managing coherency for asynchronous partial sum accumulation.  
- This permits scaling beyond a single compute unit’s capacity with minimal synchronization overhead.

**Code pointers:**  
- `include/ck_tile/core/arch/amd_tdm_descriptor.hpp:1-50` ()  

Sources: `include/ck_tile/core/arch/amd_tdm_descriptor.hpp:1-50`()

---

## SplitKV

**Definition:**  
An FMHA (Fused Multi-Head Attention) variant where Key and Value tensors are split across batches or heads to facilitate parallelism and memory optimization.

**Implementation and Role:**  
- SplitKV enables per-head or batch partitioned KV storage and kernel scheduling, improving throughput for transformer attention.  

**Code pointers:**  
- `include/ck_tile/core.hpp:1-145` ()  

Sources: `include/ck_tile/core.hpp:1-145`()

---

## PagedKV

**Definition:**  
An FMHA memory management technique that pages Key and Value tensors to optimize memory footprint and access for large attention sequences.

**Implementation and Role:**  
- Supports large sequence attention by dividing KV cache into manageable chunks paged dynamically during execution.  
- Aimed at reducing memory bandwidth and exploiting locality.

**Code pointers:**  
- `include/ck_tile/core.hpp:1-145` ()  

Sources: `include/ck_tile/core.hpp:1-145`()

---

## intrawave / interwave

**Definition:**  
- **Intrawave:** Operations confined within a single wavefront (64 threads on AMD GPUs), leveraging intra-wave synchronization and registers.  
- **Interwave:** Operations spanning multiple wavefronts requiring explicit synchronization and potentially global memory use.

**Implementation and Role:**  
- Intrawave algorithms use registers/LDS cooperatively inside wavefronts with implicit synchronization.  
- Interwave requires barriers and atomic operations to manage cross-wave data passing.  
- Warp-level GEMM and MFMA are intrawave. StreamK reductions or split-K multi-block reductions utilize interwave or inter-block synchronization.

**Code pointers:**  
- `include/ck_tile/core/arch/workgroup_barrier.hpp:1-30` ()  
- `include/ck_tile/core/arch/amd_buffer_coherence.hpp:1-40` ()  

Sources: `include/ck_tile/core/arch/workgroup_barrier.hpp:1-30`(), `include/ck_tile/core/arch/amd_buffer_coherence.hpp:1-40`()

---

## kpack

**Definition:**  
A packaging and dispatch concept used to bundle kernel parameters compactly and allow efficient host-device boundary crossing.

**Implementation and Role:**  
- Uses meta-programming to describe compute pipelines and parameter packs for instance creation and invocation.  
- Facilitates static host-device reflection and tuning configuration embedding.

**Code pointers:**  
- `include/ck_tile/core.hpp:1-145` ()  

Sources: `include/ck_tile/core.hpp:1-145`()

---

## tile_engine

**Definition:**  
A modular kernel instance builder and benchmarking engine managing per-operation kernel instances, tuning configs, and benchmarking harnesses.

**Implementation and Role:**  
- Responsible for creating tile operation instances with tuning parameters, launching benchmark tests, and validating performance.  
- Supports parsing tuning configurations, dynamic kernel selection, and structured API for testing kernel variant sets.

**Code pointers:**  
- `include/ck_tile/core.hpp:1-145` ()  

Sources: `include/ck_tile/core.hpp:1-145`()

---

## dispatcher

**Definition:**  
The unified kernel dispatch framework responsible for selecting, configuring, and launching appropriate kernel instances at runtime based on problem size, architecture, and tuning parameters.

**Implementation and Role:**  
- Consists of compilation scripts producing kernel key-data pairs and architecture filters.  
- Provides bindings and frontends for instance lookup and heuristic model-based selection.  
- Ensures correctness tests and filters kernels by architecture, feature support, and capabilities.  
- Multiple dispatchers exist, e.g., for warp-level GEMM (`warp_gemm_dispatcher.hpp`) and the generic tile dispatcher.

**Code pointers:**  
- `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-120` ()  

Sources: `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-120`()

---

# Diagrams

### Diagram: Mapping of Key Concepts to Code Entities
```mermaid
graph TD
  A["XDL"] -->|Implemented in| B["device_gemm_xdl_cshuffle_v3_mx.hpp"]
  B -->|Uses| C["shuffle_tile.hpp"]
  
  F["MFMA"] -->|Warp-level GEMM with| G["warp_gemm_attribute_mfma_impl.hpp"]
  G -->|Dispatched via| H["warp_gemm_dispatcher.hpp"]

  I["WMMA"] -->|Warp-level GEMM via| H

  K["MX (Microscaling)"] -->|Conversion/Scaling| L["core.hpp"]
  L -->|Used in| B
  L -->|Used in| F

  M["LDS (Local Data Store)"] -->|Buffer resources| N["amd_buffer_addressing.hpp"]

  O["dispatcher"] -->|Kernel selection and launch| H
  O -->|Unified kernel dispatch| P["warp_gemm_dispatcher.hpp"]
```
Sources: `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-120`(), `include/ck_tile/core/arch/amd_buffer_addressing.hpp:52-88`()

### Diagram: Relation of GEMM Pipelines in Warp GEMM Dispatcher
```mermaid
graph TD
  warp_gemm_dispatcher["warp_gemm_dispatcher.hpp"]
  warp_gemm_dispatcher -->|Selects| warp_gemm_mfma["warp_gemm_attribute_mfma_impl.hpp"]
  warp_gemm_dispatcher -->|Selects| warp_gemm_wmma["warp_gemm_dispatcher.hpp"]

  warp_gemm_mfma -->|Implements| MFMA_Instructions["MFMA inline asm macros"]
  
  subgraph WarpGemm pipelines
     MFMA_Instructions
  end
```
Sources: `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-120`(), `include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:68-180`()

---

# Summary Table of Terms and Definitions

| Term                  | Description                                                                                                 | Key Code Locations                                           |
|-----------------------|-------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| **XDL**               | Extended tiled data layout for efficient GEMM and convolution operations                                    | `include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_mx.hpp` |
| **MFMA**              | AMD's Matrix FMA hardware instruction for fused multiply-add                                               | `include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp` |
| **WMMA**              | AMD's wave-level matrix multiply-accumulate instruction for newer GPUs                                     | `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp`      |
| **MX (Microscaling)** | Mixed/micro-precision scaling framework for type conversion and quantized compute                           | `include/ck_tile/core.hpp`                                   |
| **LDS**               | Local Data Store, fast on-chip scratchpad memory on AMD GPUs                                               | `include/ck_tile/core/arch/amd_buffer_addressing.hpp`         |
| **P/Y/X/R/D Spaces**   | Tensor coordinate spaces used in convolution tensor transformations                                        | `include/ck_tile/core.hpp`                                   |
| **cshuffle**          | Coordinate shuffle technique optimizing data layout and vectorization                                      | `include/ck_tile/core/tensor/shuffle_tile.hpp`                |
| **preshuffle**        | Preprocessing to rearrange input matrix data for optimized access                                          | `include/ck_tile/core.hpp`                                   |
| **flatmm**            | Flat matrix-matrix multiplication optimization using preshuffle                                           | `include/ck_tile/core.hpp`                                   |
| **StreamK**           | Split-K asynchronous partial sum streaming and reduction for GEMM                                         | `include/ck_tile/core/arch/amd_tdm_descriptor.hpp`            |
| **SplitKV**           | FMHA variant splitting keys and values for parallel attention computation                                  | `include/ck_tile/core.hpp`                                   |
| **PagedKV**           | FMHA memory paging for large Key/Value tensors                                                           | `include/ck_tile/core.hpp`                                   |
| **intrawave**         | Operations confined within a single wavefront (64 threads)                                                | `include/ck_tile/core/arch/workgroup_barrier.hpp`            |
| **interwave**         | Operations spanning multiple waves requiring synchronization                                              | `include/ck_tile/core/arch/amd_buffer_coherence.hpp`          |
| **kpack**             | Kernel parameter pack and dispatch model                                                                  | `include/ck_tile/core.hpp`                                   |
| **tile_engine**        | Kernel instance builder, tuner, and benchmarking engine                                                  | `include/ck_tile/core.hpp`                                   |
| **dispatcher**        | Runtime unified kernel dispatch framework selecting and launching optimized kernels                       | `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp`      |

Sources: `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-120`(), `include/ck_tile/core/arch/amd_buffer_addressing.hpp:52-88`()

---

# References

- `include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_mx.hpp:1-250`  
- `include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:68-180`  
- `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-110`  
- `include/ck_tile/core/arch/amd_buffer_addressing.hpp:52-88`  
- `include/ck_tile/core/config.hpp:61-74`  

Sources: `include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_mx.hpp:1-250`(), `include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:68-180`(), `include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-110`(), `include/ck_tile/core/arch/amd_buffer_addressing.hpp:52-88`(), `include/ck_tile/core/config.hpp:61-74`()