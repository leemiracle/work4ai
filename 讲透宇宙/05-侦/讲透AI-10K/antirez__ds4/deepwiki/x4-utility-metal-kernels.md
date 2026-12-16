<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · extra page Utility Metal Kernels · fetched 2026-11-19 -->

# Utility Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metal/dsv4_misc.metal](metal/dsv4_misc.metal)
- [metal/glm53_bf16.metal](metal/glm53_bf16.metal)
- [metal/unary.metal](metal/unary.metal)
- [tests/test_v41_indexer_score.c](tests/test_v41_indexer_score.c)

</details>



Utility kernels provide the fundamental tensor manipulation and mathematical operations required to support the complex logic of attention, Mixture-of-Experts (MoE), and Hyper-Connections. These kernels handle tasks such as normalization, sorting for top-k selection, row gathering/scattering, and elementwise binary/unary operations.

### Data Flow and Coordination

Utility kernels typically operate on 1D or 2D views of tensors. While the core model logic uses specialized fused kernels for performance, these utility kernels maintain the structural integrity of the graph by performing layout conversions and essential mathematical transformations.

**Kernel Operation Categories**
- **Normalization**: RMS normalization of activation rows [metal/norm.metal:16-18]().
- **Indexing/Selection**: Sorting scores for router or indexer heads [metal/argsort.metal:43-44]().
- **Memory Ops**: Gathering embeddings [metal/get_rows.metal:45-47](), scattering KV pairs [metal/set_rows.metal:19-20](), and concatenating tensors [metal/concat.metal:34-41]().
- **Elementwise**: Fused binary ops (add, mul) [metal/bin.metal:35-37]() and unary activations (SiLU, Sigmoid) [metal/unary.metal:104-106]().

Title: "Utility Kernel Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["EmbeddingLookup"]
        B["LayerNormalization"]
        C["ActivationFunction"]
        D["TopkSelection"]
        E["ConceptSteering"]
    end

    subgraph CodeEntitySpace
        A --> F["kernel_get_rows_f32"]
        B --> G["kernel_rms_norm_fuse_impl"]
        C --> H["kernel_unary_impl"]
        D --> I["kernel_argsort_f32_i32"]
        I --> J["kernel_argsort_merge_f32_i32"]
        E --> K["kernel_dsv4_directional_steering_project_f32"]
    end

    F -- "src1" --> F
    G -- "F=2" --> G
    H -- "FC_OP=106" --> H
    J -- "tmp" --> J
    K -- "dot" --> K
```
Sources: [metal/get_rows.metal:45-47](), [metal/norm.metal:16-20](), [metal/unary.metal:104-108](), [metal/argsort.metal:43-46](), [metal/argsort.metal:119-122](), [metal/dsv4_misc.metal:106-110]()

---

### Normalization Kernels (`norm.metal`)

The primary normalization method in DS4 is **RMSNorm**. The implementation supports fusing the learned weight multiplication into the normalization pass to reduce memory bandwidth.

*   **`kernel_rms_norm_fuse_impl`**: Normalizes a row and optionally applies weights (`src1_0`) and biases (`src1_1`) [metal/norm.metal:20-25]().
*   **`kernel_dsv4_qkv_rms_norm_f32_4`**: A specialized kernel that normalizes both the Q-LoRA row and the KV row in a single dispatch, optimized for the attention setup [metal/norm.metal:185-195](). It uses a shared threadgroup reduction to ensure bit-identical results between Q and KV paths [metal/norm.metal:208-223]().
*   **`kernel_rms_norm_scale_f32_4`**: Computes only the row-wise RMS scaling factor, which is later applied during matrix multiplication [metal/norm.metal:137-146]().

**Function Constants for Fusion:**
| Constant `F` | Behavior |
| :--- | :--- |
| `1` | Plain RMSNorm [metal/norm.metal:69-71]() |
| `2` | RMSNorm * Weight [metal/norm.metal:72-74]() |
| `3` | RMSNorm * Weight + Bias [metal/norm.metal:75-77]() |

Sources: [metal/norm.metal:1-240]()

---

### Sorting and Selection (`argsort.metal`, `dsv4_misc.metal`)

DS4 relies on bitonic sorting and merge-sort patterns to identify the top-k experts in MoE layers and the top-k compressed KV rows in ratio-4 attention.

*   **`kernel_argsort_f32_i32`**: Implements a bitonic sort within a threadgroup to produce sorted index runs [metal/argsort.metal:46-54](). It stages score slices in threadgroup memory to replace device gathers [metal/argsort.metal:72-75]().
*   **`kernel_argsort_merge_f32_i32`**: Merges the sorted runs produced by the previous kernel to finalize the top-k selection [metal/argsort.metal:131-138](). It uses a binary-search partition to find merge fronts [metal/argsort.metal:190-211]().
*   **`kernel_dsv4_router_finalize_one`**: A specialized selection kernel for MoE routers that handles bias addition and bitonic sorting for 256 experts [metal/dsv4_misc.metal:224-230]().

Title: "MoE Selection Flow"
```mermaid
graph LR
    subgraph SelectionLogic
        direction TB
        J["RouterLogits"] --> K["kernel_dsv4_router_finalize_one"]
        K -- "Top6Indices" --> L["kernel_dsv4_router_weights_one"]
        L -- "NormalizedWeights" --> M["ExpertDispatch"]
    end

    subgraph CodeEntitySpace
        K -- "finalize" --> N["bitonic_sort"]
        L -- "weights" --> O["softmax_sum_clamp"]
    end
```
Sources: [metal/dsv4_misc.metal:224-230](), [metal/dsv4_misc.metal:201-219](), [metal/argsort.metal:46-108]()

---

### Memory and Layout Kernels (`get_rows.metal`, `set_rows.metal`, `cpy.metal`, `concat.metal`, `repeat.metal`, `bin.metal`)

These kernels manage the movement and organization of data between different stages of the transformer.

*   **Gather/Scatter**:
    *   **`kernel_get_rows_f`**: Gathers rows from a table (e.g., embeddings) based on an index tensor [metal/get_rows.metal:48-55](). It supports F32, F16, and I32 source tables [metal/get_rows.metal:79-81]().
    *   **`kernel_get_rows_q8_0_f32`**: Specialized gather for Q8_0 quantized embedding tables [metal/get_rows.metal:83-90]().
    *   **`kernel_get_rows_q4_0_f32`**: Gather for Q4_0 quantized tables, unpacking nibbles to F32 [metal/get_rows.metal:115-122]().
    *   **`kernel_get_rows_q4_K_f32`**: Gather for Q4_K quantized tables, applying scales and minimums [metal/get_rows.metal:150-157]().
    *   **`kernel_set_rows_f`**: Scatters rows into a destination (e.g., KV cache) based on position [metal/set_rows.metal:22-29](). This is critical for updating the KV cache during decode [metal/set_rows.metal:19-20]().
*   **Copy/Conversion**:
    *   **`kernel_cpy_t_t`**: Handles typed copies and precision conversions (F32 to F16, etc.) [metal/cpy.metal:25-31](). Used for layout materialization at graph boundaries [metal/cpy.metal:21-23]().
    *   **`kernel_cpy_contig_f32_f16_4`**: Vectorized contiguous copy from F32 to F16 [metal/cpy.metal:65-69]().
    *   **`kernel_dsv4_flash_kv_stage_f16`**: Fused gather-copy that packs logical raw-cache ring buffers and compressed F16 caches into a contiguous scratch space for FlashAttention [metal/cpy.metal:151-158]().
*   **Layout Manipulation**:
    *   **`kernel_concat`**: Joins two tensors along a specified dimension [metal/concat.metal:34-41]().
    *   **`kernel_repeat`**: Repeats source rows into a larger dimension, used for Hyper-Connection embedding expansion [metal/repeat.metal:25-31]().

Sources: [metal/get_rows.metal:1-186](), [metal/set_rows.metal:1-55](), [metal/cpy.metal:1-247](), [metal/concat.metal:1-62](), [metal/repeat.metal:1-52]()

---

### Hyper-Connection Kernels (`dsv4_hc.metal`)

DeepSeek V4 Flash uses Hyper-Connections (HC) to stabilize deep residual flows. These kernels implement the fused Sinkhorn normalization and weighted combination of HC mixer channels.

*   **`kernel_dsv4_hc_split_sinkhorn`**: Splits an HC mixer row into pre-weights, post-gates, and a combination matrix, applying a fused Sinkhorn iteration to ensure the combination matrix is doubly stochastic [metal/dsv4_hc.metal:113-122]().
*   **`ds4_hc_sigmoid`**: A numerically stable sigmoid implementation using `tanh` to prevent overflow for large negative inputs [metal/dsv4_hc.metal:97-102]().
*   **`kernel_dsv4_hc_expand`**: Expands the HC embeddings by repeating and adding residuals, forming the multi-channel input for the transformer block [metal/dsv4_hc.metal:540-547]().
*   **`kernel_dsv4_hc_weighted_sum`**: Performs the weighted summation of the HC channels using the Sinkhorn-normalized weights [metal/dsv4_hc.metal:328-335]().

Sources: [metal/dsv4_hc.metal:1-600]()

---

### Elementwise Operations (`bin.metal`, `unary.metal`, `sum_rows.metal`, `softmax.metal`)

Generic kernels specialized via function constants for high-performance elementwise math.

*   **`kernel_bin_fuse_impl`**: Supports broadcasted binary operations: Add, Sub, Mul, Div [metal/bin.metal:38-46](). It can handle row-wise or element-wise broadcasting via `FC_bin_rb` and `FC_bin_cb` constants [metal/bin.metal:52-106]().
*   **`kernel_unary_impl`**: Implements over 20 unary operations including `SiLU`, `GELU`, `Sigmoid`, `Sqrt`, and `Clamp` [metal/unary.metal:107-210]().
*   **`kernel_sum_rows_impl`**: Reduces activation rows to a single sum or mean value, primarily used in compressor pooling [metal/sum_rows.metal:40-49]().
*   **`kernel_soft_max`**: Standard row-wise softmax, used in the fallback path for score normalization [metal/softmax.metal:31-42](). A vectorized `kernel_soft_max_4` is provided for contiguous score rows [metal/softmax.metal:133-144]().

Sources: [metal/bin.metal:1-193](), [metal/unary.metal:1-240](), [metal/sum_rows.metal:1-102](), [metal/softmax.metal:1-216]()

---

### Miscellaneous DS4 Operations (`dsv4_misc.metal`)

This file contains operations highly specific to the DeepSeek V4 architecture, particularly for the Ratio-4 Indexer and activation steering.

*   **`kernel_dsv4_indexer_score_one_direct`**: A decode-only kernel that computes indexer scores. It avoids materializing large intermediate matrices by staging compressed rows in threadgroup memory and performing a fused dot-product and weighted sum over indexer heads [metal/dsv4_misc.metal:142-152]().
*   **`kernel_dsv4_router_weights_one`**: Performs post-processing on MoE router weights, including normalization, clamping the denominator to `6.103515625e-5f`, and applying the DS4 expert-weight scale (1.5x) [metal/dsv4_misc.metal:201-219]().
*   **`kernel_dsv4_directional_steering_project_f32`**: Implements runtime activation steering. It computes the projection of a token row onto a concept direction vector and subtracts the scaled projection in-place to amplify or suppress specific model behaviors [metal/dsv4_misc.metal:106-135]().
*   **`kernel_glm_kv_lora_rms_norm`**: Specialized RMS normalization for GLM-style KV LoRA rows [metal/dsv4_misc.metal:289-293]().
*   **`ds4_metal_args_dsv4_topk_mask`**: Structure defining arguments for a top-k masking operation [metal/dsv4_misc.metal:1-10]().
*   **`ds4_metal_args_dsv4_indexer_weighted_sum`**: Arguments for a weighted sum operation within the indexer [metal/dsv4_misc.metal:12-28]().
*   **`ds4_metal_args_dsv4_softmax_pool`**: Arguments for a softmax pooling operation [metal/dsv4_misc.metal:30-44]().
*   **`ds4_metal_args_dsv4_softmax_pool_ratio4_direct`**: Arguments for a direct ratio-4 softmax pooling operation [metal/dsv4_misc.metal:46-52]().
*   **`ds4_metal_args_dsv4_compressor_score_ape`**: Arguments for scoring the compressor's attention pattern [metal/dsv4_misc.metal:54-59]().
*   **`ds4_metal_args_dsv4_indexed_attention`**: Arguments for indexed attention, including parameters for token strides, head strides, and windowing [metal/dsv4_misc.metal:61-82]().
*   **`ds4_metal_args_dsv4_indexer_scores_fused`**: Arguments for fused indexer score computation [metal/dsv4_misc.metal:84-97]().
*   **`ds4_metal_args_dsv4_router_select_one`**: Arguments for selecting a single router expert [metal/dsv4_misc.metal:99-105]().
*   **`ds4_metal_args_dsv4_router_select_visual`**: Arguments for visual router selection [metal/dsv4_misc.metal:107-113]().
*   **`ds4_metal_args_glm_router_select_one`**: Arguments for GLM router expert selection [metal/dsv4_misc.metal:115-120]().
*   **`ds4_metal_args_glm_k_b_project`**: Arguments for GLM K/B projection [metal/dsv4_misc.metal:129-138]().
*   **`ds4_metal_args_glm_build_kv_cache`**: Arguments for building the GLM KV cache, including RoPE parameters [metal/dsv4_misc.metal:140-159]().
*   **`ds4_metal_args_glm_store_compact_kv`**: Arguments for storing compact GLM KV cache [metal/dsv4_misc.metal:161-170]().
*   **`ds4_metal_args_glm_qkv_norm_store_compact_kv`**: Arguments for QKV normalization and compact KV cache storage in GLM [metal/dsv4_misc.metal:172-185]().
*   **`ds4_metal_args_glm_store_indexer_k`**: Arguments for storing indexer K values in GLM [metal/dsv4_misc.metal:187-204]().
*   **`ds4_metal_args_glm53_indexer_pool_update`**: Arguments for updating the GLM 5.3 indexer pool [metal/dsv4_misc.metal:206-215]().
*   **`ds4_metal_args_glm_attention_full`**: Arguments for full GLM attention [metal/dsv4_misc.metal:217-230]().
*   **`ds4_metal_args_glm_fill_selected_range`**: Arguments for filling a selected range in GLM [metal/dsv4_misc.metal:232-234]().
*   **`ds4_metal_args_glm_fill_selected_range_batch`**: Arguments for batch filling a selected range in GLM [metal/dsv4_misc.metal:236-241]().
*   **`ds4_metal_args_glm53_expand_pool_selection`**: Arguments for expanding GLM 5.3 pool selection [metal/dsv4_misc.metal:243-250]().
*   **`ds4_metal_args_glm_indexer_rope_tail`**: Arguments for GLM indexer RoPE tail computation [metal/dsv4_misc.metal:252-266]().
*   **`ds4_metal_args_glm_indexer_score_one`**: Arguments for scoring a single GLM indexer entry [metal/dsv4_misc.metal:268-274]().
*   **`ds4_metal_args_dsv41_index_keys_bf16`**: Arguments for indexing BF16 keys in DSV4.1 [metal/dsv4_misc.metal:276-279]().
*   **`ds4_metal_args_glm_indexer_scores_batch`**: Arguments for batch scoring GLM indexer entries [metal/dsv4_misc.metal:281-284]().

Sources: [metal/dsv4_misc.metal:1-284](), [metal/dsv4_misc.metal:106-135](), [metal/dsv4_misc.metal:142-195](), [metal/dsv4_misc.metal:201-219](), [metal/dsv4_misc.metal:289-308]()

---

### GLM 5.3 BF16 Kernels (`glm53_bf16.metal`)

This file contains kernels specifically designed for handling BF16 (BFloat16) model weights in the GLM-5.3 Flash architecture. BF16 is used for its balance of numerical range and memory efficiency.

*   **`glm53_bf16_to_f32`**: An inline function to convert a `ushort` (representing BF16) to a `float` [metal/glm53_bf16.metal:3-5]().
*   **`glm53_bf16_matmul_args`**: A structure defining common arguments for BF16 matrix multiplication operations, including input dimension, output dimension, and number of rows [metal/glm53_bf16.metal:7-11]().
*   **`kernel_glm53_embedding_bf16`**: Performs an embedding lookup, converting BF16 weights to F32 for the output. It handles token indexing and bounds checking [metal/glm53_bf16.metal:13-27]().
*   **`glm53_mul_mv_bf16_f32_row`**: An inline function that performs a matrix-vector multiplication for a single output row, converting BF16 weights to F32 on the fly. It uses `fma` for efficient accumulation and `simd_sum` for reduction [metal/glm53_bf16.metal:29-77]().
*   **`kernel_glm53_mul_mv_bf16_f32`**: A kernel that dispatches `glm53_mul_mv_bf16_f32_row` to compute matrix-vector products for multiple output rows. Each simdgroup processes one output row [metal/glm53_bf16.metal:81-92]().
*   **`kernel_glm53_mul_mv_bf16_f32_qkv`**: A specialized kernel for QKV (Query, Key, Value) projections. It uses `tgpig.z` to select between `weights_q`, `weights_k`, and `weights_v` and dispatches to `glm53_mul_mv_bf16_f32_row` [metal/glm53_bf16.metal:94-113]().
*   **`glm53_bf16_block16`**: A structure representing a block of 16 BF16 values, used for dequantization [metal/glm53_bf16.metal:115-118]().
*   **`glm53_dequantize_bf16`**: A template function to dequantize a block of BF16 values into a `type4x4` (e.g., `float4x4`) [metal/glm53_bf16.metal:120-130]().
*   **`kernel_glm53_mul_mm_bf16_f32`**: A templated kernel for matrix-matrix multiplication with BF16 weights, using `glm53_dequantize_bf16` for on-the-fly conversion [metal/glm53_bf16.metal:138-143]().

Title: "GLM 5.3 BF16 Matmul Flow"
```mermaid
graph TD
    subgraph BF16_Processing
        A[("BF16 Weights (ushort)")] --> B{{"glm53_bf16_to_f32"}}
        C[("Input Vector (float)")] --> D{{"glm53_mul_mv_bf16_f32_row"}}
        B --> D
        D --> E[("Output Vector (float)")]
    end

    subgraph QKV_Projection
        F[("Q Weights (ushort)")]
        G[("K Weights (ushort)")]
        H[("V Weights (ushort)")]
        I[("Input (float)")]
        F,G,H,I --> J{{"kernel_glm53_mul_mv_bf16_f32_qkv"}}
        J --> K[("Output Q (float)")]
        J --> L[("Output K (float)")]
        J --> M[("Output V (float)")]
    end

    subgraph Embedding_Lookup
        N[("Embedding Weights (ushort)")]
        O[("Tokens (int)")]
        N,O --> P{{"kernel_glm53_embedding_bf16"}}
        P --> Q[("Embeddings (float)")]
    end
```
Sources: [metal/glm53_bf16.metal:3-5](), [metal/glm53_bf16.metal:7-11](), [metal/glm53_bf16.metal:13-27](), [metal/glm53_bf16.metal:29-77](), [metal/glm53_bf16.metal:81-92](), [metal/glm53_bf16.metal:94-113](), [metal/glm53_bf16.metal:115-118](), [metal/glm53_bf16.metal:120-130](), [metal/glm53_bf16.metal:138-143]()

---

### Dispatch and Argument Structures (`dsv4_misc.metal`, `unary.metal`)

The `dsv4_misc.metal` and `unary.metal` files define numerous argument structures (`ds4_metal_args_*`) that are passed to Metal kernels. These structures encapsulate the necessary dimensions, strides, scales, and other parameters for the GPU computations.

For example, `ds4_metal_args_unary` [metal/unary.metal:36-59]() defines parameters like `ne00`, `nb00` for tensor dimensions and byte strides, along with operation-specific values like `slope`, `scale`, `bias`, `val`, `min`, and `max`. These arguments allow a single generic kernel, such as `kernel_unary_impl` [metal/unary.metal:107-114](), to perform a wide range of operations based on function constants (`FC_unary_op`) and runtime arguments.

The `dsv4_misc.metal` file contains a large collection of such argument structures, each tailored to specific DeepSeek V4 or GLM operations, such as `ds4_metal_args_dsv4_indexed_attention` [metal/dsv4_misc.metal:61-82]() for indexed attention or `ds4_metal_args_glm_build_kv_cache` [metal/dsv4_misc.metal:140-159]() for GLM KV cache construction. These structures are crucial for passing complex configuration data efficiently to the GPU.

Sources: [metal/dsv4_misc.metal:1-284](), [metal/unary.metal:36-59](), [metal/unary.metal:107-114]()

---

