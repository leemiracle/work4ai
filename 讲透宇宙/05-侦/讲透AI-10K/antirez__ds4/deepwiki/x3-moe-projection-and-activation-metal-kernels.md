<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · extra page MoE, Projection and Activation Metal Kernels · fetched 2026-11-19 -->

# MoE, Projection and Activation Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/QWEN38_FLASH_NEXT.md](docs/QWEN38_FLASH_NEXT.md)
- [docs/QWEN38_Q4_REGISTER_REUSE.md](docs/QWEN38_Q4_REGISTER_REUSE.md)
- [docs/SERVER.md](docs/SERVER.md)
- [ds4_deepseek41_cuda.cuh](ds4_deepseek41_cuda.cuh)
- [ds4_deepseek41_gpu.h](ds4_deepseek41_gpu.h)
- [ds4_qwen4_cuda.cuh](ds4_qwen4_cuda.cuh)
- [metal/cpy.metal](metal/cpy.metal)
- [metal/dense.metal](metal/dense.metal)
- [metal/dsv41.metal](metal/dsv41.metal)
- [metal/dsv4_hc.metal](metal/dsv4_hc.metal)
- [metal/dsv4_rope.metal](metal/dsv4_rope.metal)
- [metal/flash_attn.metal](metal/flash_attn.metal)
- [metal/moe.metal](metal/moe.metal)
- [metal/norm.metal](metal/norm.metal)
- [metal/qwen4.metal](metal/qwen4.metal)
- [tests/test_deepseek41_metal.c](tests/test_deepseek41_metal.c)
- [tests/test_qwen4_kernels.c](tests/test_qwen4_kernels.c)

</details>



This leaf page details the Metal GPU kernels responsible for Feed-Forward Networks (FFN), Mixture-of-Experts (MoE) routing, quantized expert matvecs, dense projections, SwiGLU activations, DeepSeek-V4 Hyper-Connection (HC) Sinkhorn kernels, Qwen3.8-Flash-Next specific kernels (`qwen4.metal`), and DeepSeek V4.1 specific kernels (`dsv41.metal`).

## Mixture-of-Experts (MoE) and Router Kernels (`moe.metal`)

The MoE implementation in `[metal/moe.metal:1-9928]()` handles routed-expert matvecs and router selection. It supports multiple low-bit quantization formats, balancing VRAM footprint and model quality.

### Quantization Formats & Row Processing
Expert weights are quantized using formats such as `IQ2_XXS`, `Q2_K`, `Q4_K`, and `MXFP4`. Each format defines specialized row unrolling constants (`N_R0_*`) to optimize threadgroup execution and register file usage [metal/moe.metal:3-17]().

- **MXFP4 (`N_R0_MXFP4`)**: Uses microscaling FP4 format combining E8M0 exponent bytes (`ds4_metal_e8m0_to_f32`) with E2M1 codes [metal/moe.metal:24-27](). Dequantization is accelerated via a pre-generated half-precision lookup table `ds4_metal_mxfp4_half_lut` [metal/moe.metal:32-32]().

### System-to-Code Mapping: MoE & Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MOERT["RouterSelection"]
        MOEMV["RoutedExpertMatVec"]
        MXFP["MXFP4Dequantization"]
    end

    subgraph "CodeEntitySpace"
        KROUT["kernel_dsv4_router_select_one"]
        KMOE["kernel_moe_mul_mv_id_q4_k"]
        KMXLUT["ds4_metal_mxfp4_half_lut"]
    end

    MOERT --> KROUT
    MOEMV --> KMOE
    MXFP --> KMXLUT
```
Sources: [metal/moe.metal:1-32]()

---

## Dense Projections and Quantized MatVecs (`dense.metal`)

Dense projections (`dense.metal`) handle shared experts, output heads, and linear transformations using `Q8_0` or `F16` weight tensors. It also includes utilities for bfloat16 rounding.

### Bfloat16 Rounding
The `ds4_bf16_round` function rounds a float or float4 value to the nearest bfloat16 representation, storing it in f32 format. This is crucial for models like DeepSeek V4.1 which maintain bfloat16 precision between operators [metal/dense.metal:8-18]().

### Q8_0 Matrix-Vector Multiply
The `kernel_mul_mv_q8_0_f32` kernel performs decode-time matrix-vector multiplications for `Q8_0` weights. It leverages the `helper_mv_reduce_and_write` template to perform SIMD-group reductions and write final float sums [metal/dense.metal:87-126]().

### RoPE Folded Matvec
The `helper_mv_reduce_and_write_rope` function integrates RoPE (Rotary Positional Embedding) directly into the matvec reduction and write process. It applies rotation to the last 64 columns of every `width`-wide head at a given `start` position, rounding outputs to bfloat16 [metal/dense.metal:139-195]().

### HC Expand Folded Matvec
The `helper_mv_reduce_and_write_hc_expand4` function folds the Hyper-Connection (HC) expand operation into the matvec write. This applies the `kernel_dsv4_hc_expand4` logic to each bfloat16 output, joining an `add` value and spreading into four streams with per-stream accumulation [metal/dense.metal:207-233]().

### System-to-Code Mapping: Dense Projections
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DENSEMV["Q8_0MatrixVectorMultiply"]
        REDUCE["SIMDGroupReduction"]
        BF16ROUND["BFloat16Rounding"]
        ROPEMV["RoPEFoldedMatVec"]
        HCEXPANDMV["HCFoldedMatVec"]
    end

    subgraph "CodeEntitySpace"
        KMV["kernel_mul_mv_q8_0_f32"]
        HREDUCE["helper_mv_reduce_and_write"]
        BF16F["ds4_bf16_round"]
        HROPEMV["helper_mv_reduce_and_write_rope"]
        HHCEXPANDMV["helper_mv_reduce_and_write_hc_expand4"]
    end

    DENSEMV --> KMV
    REDUCE --> HREDUCE
    BF16ROUND --> BF16F
    ROPEMV --> HROPEMV
    HCEXPANDMV --> HHCEXPANDMV
```
Sources: [metal/dense.metal:8-18](), [metal/dense.metal:87-126](), [metal/dense.metal:139-195](), [metal/dense.metal:207-233]()

---

## Activation and SwiGLU Kernels (`glu.metal`)

Activation kernels apply nonlinearities such as SwiGLU (`silu(gate) * up`) combining gate and up-projection outputs.

Sources: [metal/glu.metal:1-63]()

---

## Hyper-Connection and Sinkhorn Kernels (`dsv4_hc.metal`)

DeepSeek-V4 Hyper-Connections mix hidden states across channel dimensions using Sinkhorn-normalized combination matrices [metal/dsv4_hc.metal:1-200]().

### Sinkhorn Normalization & Stable Sigmoid
`kernel_dsv4_hc_split_sinkhorn` splits mixer rows into pre-weights, post-gates, and combination matrices, running iterative Sinkhorn normalization [metal/dsv4_hc.metal:113-200](). To prevent overflow during large negative activations, a conditional stable sigmoid formulation using `tanh` is available via `DS4_METAL_HC_STABLE` [metal/dsv4_hc.metal:97-108]().

### System-to-Code Mapping: Hyper-Connections
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SINKHORN["SinkhornNormalization"]
        STABLESIG["StableSigmoid"]
    end

    subgraph "CodeEntitySpace"
        KSINK["kernel_dsv4_hc_split_sinkhorn"]
        HSIG["ds4_hc_sigmoid"]
    end

    SINKHORN --> KSINK
    STABLESIG --> HSIG
```
Sources: [metal/dsv4_hc.metal:97-200]()

---

## Qwen3.8-Flash-Next Kernels (`qwen4.metal`)

`qwen4.metal` provides specialized GPU kernels for Qwen3.8-Flash-Next architectures, covering hyper-connection mix/combine operations, gated delta nets, n-gram gates with dilated convolutions, softmax top-k routers, and QSA indexers [metal/qwen4.metal:1-7]().

### Gated RMSNorm and Injection
`kernel_qwen4_hc_norm` computes grouped RMSNorm across stream chunks and accumulates partial dot products for state injection [metal/qwen4.metal:70-122](). Weight readers support multiple precisions (`qwen4_w_f16`, `qwen4_w_f32`, `qwen4_w_q8`) [metal/qwen4.metal:46-63](). A variant `kernel_qwen4_hc_norm_reuse` is optimized for large batches, reusing the stream RMS computation across all eight chunks [metal/qwen4.metal:136-162]().

### System-to-Code Mapping: Qwen4 Kernels
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        QWENHCM["GroupedRMSNormAndInjection"]
        WREADERS["WeightReaders"]
        QWENHCMREUSE["GroupedRMSNormReuse"]
    end

    subgraph "CodeEntitySpace"
        KHCNORM["kernel_qwen4_hc_norm"]
        WF16["qwen4_w_f16"]
        WQ8["qwen4_w_q8"]
        KHCNORMREUSE["kernel_qwen4_hc_norm_reuse"]
    end

    QWENHCM --> KHCNORM
    WREADERS --> WF16
    WREADERS --> WQ8
    QWENHCMREUSE --> KHCNORMREUSE
```
Sources: [metal/qwen4.metal:46-130](), [metal/qwen4.metal:136-162]()

---

## DeepSeek V4.1 Kernels (`dsv41.metal`)

`dsv41.metal` contains Metal kernels specific to the DeepSeek V4.1 architecture, including activation quantization, router selection, and RoPE application.

### Bfloat16 Conversion
The `dsv41_bf16` function converts a float or float4 to bfloat16 format, used throughout V4.1 kernels to maintain precision [metal/dsv41.metal:9-17](). A linear kernel `kernel_dsv41_bf16_linear` applies this conversion across a buffer [metal/dsv41.metal:25-42]().

### Router Selection
The `kernel_dsv41_router_one` kernel performs one-token router selection for up to 1024 experts. It computes softplus/sqrt probabilities, applies biased top-k selection using a bitonic network, and normalizes weights [metal/dsv41.metal:55-110](). This corresponds to `ds4_gpu_dsv41_router_one` and `ds4_gpu_dsv41_router_rows` in the GPU API [ds4_deepseek41_gpu.h:25-34]().

### RoPE Application
The `kernel_dsv41_rope` kernel applies adjacent-pair, unit-magnitude RoPE with V4.1 frequencies. It can optionally round all input elements to bfloat16 before rotation [metal/dsv41.metal:118-134](). This is exposed via `ds4_gpu_dsv41_rope`, `ds4_gpu_dsv41_rope_bf16`, and `ds4_gpu_dsv41_rope_stride` [ds4_deepseek41_gpu.h:88-96]().

### Activation Quantization
The `kernel_dsv41_quantize` kernel quantizes activations to various formats: `BF16`, `FP8_E8M0`, `FP4_E8M0`, and `FP4_E4M3`. It calculates per-block scales and quantizes values accordingly [metal/dsv41.metal:137-161](). This functionality is exposed through `ds4_gpu_dsv41_quantize` [ds4_deepseek41_gpu.h:38-39]().

### System-to-Code Mapping: DeepSeek V4.1 Kernels
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DSV41BF16["BF16Conversion"]
        DSV41ROUTER["RouterSelection"]
        DSV41ROPE["RoPEApplication"]
        DSV41QUANT["ActivationQuantization"]
    end

    subgraph "CodeEntitySpace"
        KDSV41BF16["kernel_dsv41_bf16_linear"]
        KDSV41ROUTER["kernel_dsv41_router_one"]
        KDSV41ROPE["kernel_dsv41_rope"]
        KDSV41QUANT["kernel_dsv41_quantize"]
        APIROUTERONE["ds4_gpu_dsv41_router_one"]
        APIROUTERROWS["ds4_gpu_dsv41_router_rows"]
        APIROPE["ds4_gpu_dsv41_rope"]
        APIROPEBF16["ds4_gpu_dsv41_rope_bf16"]
        APIROPESTRIDE["ds4_gpu_dsv41_rope_stride"]
        APIQUANT["ds4_gpu_dsv41_quantize"]
    end

    DSV41BF16 --> KDSV41BF16
    DSV41ROUTER --> KDSV41ROUTER
    DSV41ROUTER --> APIROUTERONE
    DSV41ROUTER --> APIROUTERROWS
    DSV41ROPE --> KDSV41ROPE
    DSV41ROPE --> APIROPE
    DSV41ROPE --> APIROPEBF16
    DSV41ROPE --> APIROPESTRIDE
    DSV41QUANT --> KDSV41QUANT
    DSV41QUANT --> APIQUANT
```
Sources: [metal/dsv41.metal:9-17](), [metal/dsv41.metal:25-42](), [metal/dsv41.metal:55-110](), [metal/dsv41.metal:118-134](), [metal/dsv41.metal:137-161](), [ds4_deepseek41_gpu.h:25-34](), [ds4_deepseek41_gpu.h:38-39](), [ds4_deepseek41_gpu.h:88-96]()

---

