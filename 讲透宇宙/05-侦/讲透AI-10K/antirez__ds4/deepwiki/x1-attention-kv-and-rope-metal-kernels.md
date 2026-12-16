<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · extra page Attention, KV and RoPE Metal Kernels · fetched 2026-11-19 -->

# Attention, KV and RoPE Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metal/argsort.metal](metal/argsort.metal)
- [metal/dsv4_kv.metal](metal/dsv4_kv.metal)
- [metal/dsv4_rope.metal](metal/dsv4_rope.metal)
- [metal/flash_attn.metal](metal/flash_attn.metal)
- [metal/moe.metal](metal/moe.metal)
- [rocm/ds4_rocm_compressor.cuh](rocm/ds4_rocm_compressor.cuh)

</details>



## Purpose and scope

This page documents the Metal shader code shown for attention support, KV transformations, rotary embeddings, top-k sorting, and tensor copies. It focuses on the visible implementations and their data layouts; the provided excerpts do not include the full `flash_attn.metal`, `dsv4_kv.metal`, or `dsv4_rope.metal` files, so behavior beyond those excerpts is not described here. [metal/flash_attn.metal:1-219](), [metal/dsv4_kv.metal:1-205](), [metal/dsv4_rope.metal:1-186]()

Sources: [metal/flash_attn.metal:1-219](), [metal/dsv4_kv.metal:1-205](), [metal/dsv4_rope.metal:1-186]()

## 1. FlashAttention support (`metal/flash_attn.metal`)

The visible portion of `flash_attn.metal` defines argument structures for padding, block scanning, and two attention-kernel families: the general `ds4_metal_args_flash_attn_ext` and the vector-oriented `ds4_metal_args_flash_attn_ext_vec`. The excerpts show the padding and block-scan kernels, but do not include the attention-kernel bodies or host dispatch logic. [metal/flash_attn.metal:31-132](), [metal/flash_attn.metal:137-219]()

Sources: [metal/flash_attn.metal:31-132](), [metal/flash_attn.metal:137-219]()

### Padding and block scanning

`kernel_flash_attn_ext_pad` copies K/V cache rows into a padded layout. Its `FC_flash_attn_ext_pad_ncpsg` function constant sets the padding chunk width `C`; the kernel computes the final partial chunk from `ne11 % C`. For rows beyond that partial chunk, it writes zero bytes to K and V. When the mask function constant is enabled, it copies valid mask entries and fills padding entries with `-MAXHALF`. [metal/flash_attn.metal:134-156](), [metal/flash_attn.metal:161-200]()

`kernel_flash_attn_ext_blk` is identified in its comment as a mask scan that marks blocks for the non-vector attention kernel to skip when entirely masked or zero. The visible excerpt begins its implementation and defines threadgroup sizing constants, but does not show the full scan or output format. [metal/flash_attn.metal:203-219]()

Sources: [metal/flash_attn.metal:134-200](), [metal/flash_attn.metal:203-219]()

### Attention argument layouts

The general and vector argument structures carry query, key, value, mask, and output dimensions/strides, along with attention parameters such as `scale`, `max_bias`, `m0`, `m1`, `n_head_log2`, and `logit_softcap`. The visible declarations establish separate parameter structures for the general and vector paths, but do not by themselves establish which raw, compressed, indexed, or mixed-KV execution paths are dispatched. [metal/flash_attn.metal:60-128]()

Sources: [metal/flash_attn.metal:60-128]()

### Code entity map: attention preparation

**Diagram: FlashAttention padding and block-scan entities**

```mermaid
flowchart LR
    K["K cache"] --> PAD["kernel_flash_attn_ext_pad"]
    V["V cache"] --> PAD
    MASK["mask"] --> PAD
    PAD --> KP["K padded"]
    PAD --> VP["V padded"]
    PAD --> MP["mask padded"]
    MASK --> BLK["kernel_flash_attn_ext_blk"]
    BLK --> MARK["block skip marks"]
    KP --> VEC["ds4_metal_args_flash_attn_ext_vec"]
    VP --> VEC
    MP --> VEC
```

Sources: [metal/flash_attn.metal:60-128](), [metal/flash_attn.metal:134-219]()

## 2. KV quantization and compressor support (`metal/dsv4_kv.metal`)

The visible KV shader code defines argument structures for FP8 KV quantization, KV storage, indexer activation processing, ratio-4 shifting, compressor packing, and compressor row storage. Of these paths, the supplied excerpt includes the FP8 quantization kernel and the beginning of the indexer Hadamard/FP4 kernel; it does not show the implementations of the compressor or storage kernels. [metal/dsv4_kv.metal:12-56](), [metal/dsv4_kv.metal:108-205]()

Sources: [metal/dsv4_kv.metal:12-56](), [metal/dsv4_kv.metal:108-205]()

### FP8 E4M3FN quantization

`kernel_dsv4_fp8_kv_quantize_f32` processes rows across the tensor’s `ne01`, `ne02`, and `ne03` dimensions. It separates the non-RoPE portion, whose length is `ne00 - n_rot`, into chunks of 64 values. For each chunk, the threadgroup reduces absolute values to an `amax`, floors the scale input at `1.0e-4`, and chooses a power-of-two scale using `exp2(ceil(log2(amax / 448.0f)))`. Each non-RoPE value is clamped to the E4M3FN range, quantized and dequantized, then written back as a float; the remaining RoPE portion is copied without this quantization step. [metal/dsv4_kv.metal:108-159]()

The E4M3FN helpers define a value table for exponent scaling and implement dequantization by finding the nearest representable magnitude, with a tie-breaking rule. The kernel’s comments describe the float output as preserving FP8 KV-cache semantics while keeping the Metal graph’s cache buffers float-addressable. [metal/dsv4_kv.metal:1-6](), [metal/dsv4_kv.metal:58-90](), [metal/dsv4_kv.metal:108-111]()

Sources: [metal/dsv4_kv.metal:1-6](), [metal/dsv4_kv.metal:58-90](), [metal/dsv4_kv.metal:108-159]()

### Indexer Hadamard and FP4 activation simulation

`kernel_dsv4_indexer_hadamard_fp4_f32` operates only when `head_dim` is 128 and the thread index is below 128. It loads a row into threadgroup scratch, performs a staged Hadamard transform, scales the result, and begins a per-32-value absolute-maximum reduction. The provided excerpt ends during that reduction, so the later activation-simulation and writeback details are not specified here. [metal/dsv4_kv.metal:161-205]()

Sources: [metal/dsv4_kv.metal:161-205]()

### Code entity map: KV and indexer paths

**Diagram: Visible KV transformation flow**

```mermaid
flowchart TD
    SRC["KV source row"] --> Q["kernel_dsv4_fp8_kv_quantize_f32"]
    Q --> SPLIT["non-RoPE and RoPE regions"]
    SPLIT --> FP8["E4M3FN round-trip for non-RoPE"]
    SPLIT --> COPY["direct copy of RoPE region"]
    FP8 --> DST["float-addressable KV output"]
    COPY --> DST
    IDX["indexer row, head_dim 128"] --> HAD["kernel_dsv4_indexer_hadamard_fp4_f32"]
    HAD --> SCRATCH["threadgroup Hadamard and reduction scratch"]
```

Sources: [metal/dsv4_kv.metal:108-159](), [metal/dsv4_kv.metal:161-205]()

### Compressor argument structures

The visible declarations include `ds4_metal_args_dsv4_ratio4_shift`, `ds4_metal_args_dsv4_compressor_pack_ratio4`, and `ds4_metal_args_dsv4_compressor_store_one`. Their fields expose width, head dimension, compressor count, replay state, thread count, ratio, position, and APE type. The corresponding kernel bodies are not present in the supplied excerpt, so their operational data flow cannot be detailed from the available content. [metal/dsv4_kv.metal:40-56]()

Sources: [metal/dsv4_kv.metal:40-56]()

## 3. Rotary embeddings (`metal/dsv4_rope.metal`)

`kernel_dsv4_rope_tail_f32` implements partial RoPE: the prefix of each row is copied, and only the tail selected by `n_dims` is rotated. The kernel reads position values from `src1`, uses tensor strides from `ds4_metal_args_dsv4_rope_tail`, and supports an optional per-frequency factor from `src2`. [metal/dsv4_rope.metal:1-25](), [metal/dsv4_rope.metal:99-136](), [metal/dsv4_rope.metal:138-185]()

Sources: [metal/dsv4_rope.metal:1-25](), [metal/dsv4_rope.metal:99-136](), [metal/dsv4_rope.metal:138-185]()

### Partial rotation and pairing modes

The kernel computes `n_nope = ne00 - n_dims`. Indices below `n_nope` are copied directly from source to destination. For the tail, `mode == 2` selects the NeoX pairing layout: paired values are drawn from two halves of the rotary region. Otherwise, the shown branch processes even tail offsets as adjacent pairs. Both branches compute sine and cosine factors and apply the rotation; `inverse` negates the sine term. [metal/dsv4_rope.metal:115-136](), [metal/dsv4_rope.metal:138-185]()

Sources: [metal/dsv4_rope.metal:115-136](), [metal/dsv4_rope.metal:138-185]()

### YaRN frequency scaling

`rope_yarn_ramp` generates a clamped ramp used to blend interpolated and extrapolated frequencies. `rope_yarn_corr_factor` and `rope_yarn_corr_dims` derive correction dimensions from `n_dims`, `n_ctx_orig`, `freq_base`, `beta_fast`, and `beta_slow`. `rope_yarn` computes the blended angle when `ext_factor` is nonzero and applies magnitude scaling before producing cosine and sine values. [metal/dsv4_rope.metal:61-97]()

Sources: [metal/dsv4_rope.metal:61-97]()

### Code entity map: RoPE flow

**Diagram: Partial RoPE input-to-output mapping**

```mermaid
flowchart LR
    QK["src0 Q or K"] --> ROPE["kernel_dsv4_rope_tail_f32"]
    POS["src1 positions"] --> ROPE
    FREQ["optional src2 frequency factors"] --> ROPE
    ROPE --> PREFIX["copy no-position prefix"]
    ROPE --> TAIL["rotate selected tail"]
    TAIL --> YARN["rope_yarn"]
    YARN --> RAMP["rope_yarn_ramp"]
    YARN --> CORR["rope_yarn_corr_dims"]
    PREFIX --> DST["dst"]
    TAIL --> DST
```

Sources: [metal/dsv4_rope.metal:61-97](), [metal/dsv4_rope.metal:99-185]()

## 4. Top-k sorting (`metal/argsort.metal`)

`kernel_argsort_f32_i32` sorts a float row into an index row using a bitonic sorting network. Its descending host-visible variants include non-causal, causal, and causal-with-shuffle forms. The causal variant limits the active width according to `causal_start` and `causal_ratio`; output is restricted to the requested `top_k` indices. [metal/argsort.metal:49-72](), [metal/argsort.metal:139-152]()

The kernel stages each block’s scores in threadgroup memory and maintains indices through the comparison network. The optional shuffle path uses SIMD shuffle operations for part of the network. `kernel_argsort_merge_f32_i32` is described as merging sorted index runs to finish top-k selection over score rows, including router or compressed-attention score rows. [metal/argsort.metal:79-137](), [metal/argsort.metal:163-170]()

Sources: [metal/argsort.metal:49-72](), [metal/argsort.metal:79-152](), [metal/argsort.metal:163-170]()

## 5. Copy and KV staging helpers (`metal/cpy.metal`)

`kernel_cpy_t_t` provides typed tensor copies and conversions for F32/F16 combinations. It uses source and destination dimensions and byte strides to map each logical element between layouts. Host-visible instantiations cover F32→F32, F32→F16, F16→F32, and F16→F16. [metal/cpy.metal:1-19](), [metal/cpy.metal:21-58]()

For contiguous buffers, `kernel_cpy_contig_f32_f16_4` and `kernel_cpy_contig_f16_f32_4` process groups of four values with a scalar tail. `kernel_cpy_contig_f16_f16_bits_4` copies binary16 encodings through `ushort` so bit patterns, including NaN payloads, are preserved. [metal/cpy.metal:60-107](), [metal/cpy.metal:109-130]()

`kernel_dsv4_flash_kv_stage_f16` stages a logical raw-cache ring followed by an already-F16 compressed cache into contiguous F16 FlashAttention scratch. It maps logical raw rows through `raw_start` and wraps at `raw_cap`, then copies compressed data after the raw region. The visible excerpt also begins an optional padding path, but does not show its full implementation. [metal/cpy.metal:132-184]()

Sources: [metal/cpy.metal:1-58](), [metal/cpy.metal:60-130](), [metal/cpy.metal:132-184]()

### Code entity map: copy and staging paths

**Diagram: Tensor conversion and gathered KV staging**

```mermaid
flowchart TD
    TENSOR["strided tensor"] --> COPY["kernel_cpy_t_t"]
    COPY --> CONVERT["F32 and F16 typed conversion"]
    F32["contiguous F32"] --> F32F16["kernel_cpy_contig_f32_f16_4"]
    F16["contiguous F16"] --> F16F32["kernel_cpy_contig_f16_f32_4"]
    F16 --> BITS["kernel_cpy_contig_f16_f16_bits_4"]
    RAW["raw KV ring"] --> STAGE["kernel_dsv4_flash_kv_stage_f16"]
    COMP["compressed F16 KV"] --> STAGE
    STAGE --> SCRATCH["contiguous F16 FlashAttention scratch"]
```

Sources: [metal/cpy.metal:21-58](), [metal/cpy.metal:60-130](), [metal/cpy.metal:132-184]()

---

