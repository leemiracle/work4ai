<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page WebGPU Backend · fetched 2026-11-25 -->

# WebGPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-opencl/kernels/rope.cl](ggml/src/ggml-opencl/kernels/rope.cl)
- [ggml/src/ggml-webgpu/CMakeLists.txt](ggml/src/ggml-webgpu/CMakeLists.txt)
- [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp](ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp)
- [ggml/src/ggml-webgpu/ggml-webgpu.cpp](ggml/src/ggml-webgpu/ggml-webgpu.cpp)
- [ggml/src/ggml-webgpu/pre_wgsl.hpp](ggml/src/ggml-webgpu/pre_wgsl.hpp)
- [ggml/src/ggml-webgpu/wgsl-shaders/argmax.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/argmax.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/argsort.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/argsort.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/argsort_merge.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/argsort_merge.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/binary.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/binary.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/concat.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/concat.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/conv2d.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/conv2d.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/cpy.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/cpy.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/cumsum.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/cumsum.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/embed_wgsl.py](ggml/src/ggml-webgpu/wgsl-shaders/embed_wgsl.py)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/get_rows.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/get_rows.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/glu.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/glu.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/memset.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/memset.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_gather.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_gather.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_vec.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_vec.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_q_acc.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_q_acc.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/quantize_q8.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/quantize_q8.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/rope.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/rope.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/scale.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/scale.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/set_rows.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/set_rows.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/set_rows_quant.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/set_rows_quant.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/sum_rows.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/sum_rows.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/unary.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/unary.wgsl)

</details>



The WebGPU backend provides high-performance GPU acceleration for `whisper.cpp` and `ggml` across both web browsers (via WebAssembly and Emscripten) and native environments (via Dawn or wgpu-native). It utilizes WGSL (WebGPU Shading Language) compute shaders, custom register-tiled matrix multiplication kernels, subgroup matrix operations, and an online softmax flash-attention implementation.

---

## 1. Architecture and Memory Management

The WebGPU backend manages tensors by mapping GGML memory spaces to WebGPU storage buffers (`wgpu::Buffer`). Because WebGPU buffers lack native host pointers, the backend implements a fake base pointer (`webgpu_ptr_base`) to compute tensor offsets [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-106]().

Compute graph encoding relies on a slot-based uniform parameter arena (`webgpu_param_arena`) which pre-allocates a large uniform buffer divided into aligned slots. Each encoded kernel receives a unique uniform-buffer slice, and the slot cursor is reset immediately after batch submission [ggml/src/ggml-webgpu/ggml-webgpu.cpp:120-146]().

Diagram: Architecture to Code Entity Mapping for Tensor Addressing and Uniform Arenas
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["GGML Tensor Graph"] --> B["Parameter Arena Allocation"]
        B --> C["Uniform Buffer Slicing"]
    end
    subgraph "Code Entity Space"
        D["ggml_tensor"] --> E["ggml_webgpu_tensor_offset"]
        E --> F["webgpu_param_arena"]
        F --> G["alloc_slot()"]
        G --> H["wgpu::Buffer"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```
Sources: [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-156]()

---

## 2. WGSL Shader Templating and Embedding Pipeline

To bundle compute shaders directly into the compiled library without external file loading dependencies at runtime, the build system uses an automated Python embedding script (`embed_wgsl.py`) driven by CMake custom commands [ggml/src/ggml-webgpu/CMakeLists.txt:20-32]().

Diagram: Shader Embedding Pipeline Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["WGSL Source Files"] --> B["Include Expansion"]
        B --> C["Chunking & Raw String Formatting"]
        C --> D["C++ Shader Library Header"]
    end
    subgraph "Code Entity Space"
        E[".wgsl & .tmpl files"] --> F["embed_wgsl.py"]
        F --> G["generate_shaders"]
        G --> H["ggml-wgsl-shaders.hpp"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

### Shader Preprocessing and Inclusion
The build pipeline scans for `#include "filename"` directives within `.wgsl` and `.tmpl` files, replacing them inline with target file contents [ggml/src/ggml-webgpu/CMakeLists.txt:14-30]().

Sources: [ggml/src/ggml-webgpu/CMakeLists.txt:1-40](), [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp:76-97]()

---

## 3. Matrix Multiplication Shaders

Matrix multiplication and vector operations in the WebGPU backend support both floating-point types (`f16`, `f32`) and quantized formats (`Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0`, `K-quants`) [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp:30-59]().

### Matrix-Vector Multiplication (`mul_mat_vec.wgsl`)
The `mul_mat_vec.wgsl` compute shader handles matrix-vector products across varying quantizations and float layouts, utilizing workgroup reductions and subgroup operations [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl:67-167]().

```cpp
struct MulMatParams {
    offset_src0: u32,
    offset_src1: u32,
    offset_dst: u32,
    m: u32,
    n: u32,
    k: u32,
    stride_01: u32,
    stride_11: u32,
    // ...
};
```
*[ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl:24-41]*

### Quantized Inner Loops
Quantized weight loading is handled via inclusion templates (`mul_mat_decls.tmpl`, `common_decls.tmpl`) which unpack bitfields into half-precision shared memory arrays prior to dot product accumulation [ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl:51-85](), [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl:81-112]().

Sources: [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl:1-167](), [ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl:1-125](), [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl:1-112]()

---

## 4. Flash Attention Optimizations

The WebGPU backend implements Flash Attention to compute scaled dot-product attention without materializing the full $N \times N$ attention matrix. Depending on hardware capabilities, it dispatches specialized shaders:

1. **Subgroup Matrix Attention (`flash_attn.wgsl`)**: Leverages Chromium's experimental subgroup matrix extensions (`chromium_experimental_subgroup_matrix`) to perform hardware-accelerated tile-matrix multiply-accumulate operations [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl:1-50]().
2. **Tile Path (`flash_attn_tile.wgsl`)**: Stages $K$ and $V$ tiles in workgroup shared memory (`kv_shmem`), iterating across query rows with explicit vector dot products [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl:21-118]().
3. **Vector Split Path (`flash_attn_vec_split.wgsl`)**: Optimized for autoregressive generation steps where sequence lengths are small, splitting workgroups across dimensions to maintain high ALU utilization [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl:1-107]().

### Online Softmax Accumulation
All flash attention shaders maintain running row maxima (`row_max_shmem`) and exponential normalization sums (`exp_sum_shmem`) to update running outputs dynamically per KV tile [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl:53-70]().

Sources: [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl:1-170](), [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl:1-172](), [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl:1-176]()

---

## 5. Browser and Native Integration

The WebGPU backend compiles seamlessly for both environments via CMake configuration options [ggml/src/ggml-webgpu/CMakeLists.txt:48-71]():

* **Browser (Emscripten / WASM)**: When compiled with Emscripten (`EMSCRIPTEN`), WebGPU calls map directly to browser-native `navigator.gpu` contexts through `emdawnwebgpu` ports [ggml/src/ggml-webgpu/CMakeLists.txt:48-67]().
* **Native (Dawn / wgpu-native)**: Links against the Google Dawn C++ WebGPU headers (`webgpu/webgpu_cpp.h`), providing cross-platform GPU execution on Vulkan, Metal, and DirectX 12 runtimes [ggml/src/ggml-webgpu/CMakeLists.txt:68-71]().

Sources: [ggml/src/ggml-webgpu/CMakeLists.txt:1-89]()

---

