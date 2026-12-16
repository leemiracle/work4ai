<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/text-generation-inference · page 4 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/openapi.json](docs/openapi.json)
- [docs/source/basic_tutorials/gated_model_access.md](docs/source/basic_tutorials/gated_model_access.md)
- [docs/source/conceptual/quantization.md](docs/source/conceptual/quantization.md)
- [docs/source/installation_amd.md](docs/source/installation_amd.md)
- [docs/source/installation_intel.md](docs/source/installation_intel.md)
- [docs/source/installation_nvidia.md](docs/source/installation_nvidia.md)
- [docs/source/quicktour.md](docs/source/quicktour.md)
- [docs/source/reference/api_reference.md](docs/source/reference/api_reference.md)
- [launcher/src/main.rs](launcher/src/main.rs)
- [router/Cargo.toml](router/Cargo.toml)
- [router/src/lib.rs](router/src/lib.rs)
- [router/src/server.rs](router/src/server.rs)
- [router/src/validation.rs](router/src/validation.rs)

</details>



## Purpose and Scope

This document provides an overview of the advanced optimization and feature systems available in Text Generation Inference (TGI). These features enable production-grade performance, memory efficiency, and controlled generation for large language models. The content covers:

- **Quantization techniques** for memory reduction (detailed in [4.1](#4.1))
- **Attention mechanism optimizations** for computational efficiency (detailed in [4.2](#4.2))
- **Structured generation systems** for constrained output (detailed in [4.3](#4.3))
- **Additional performance optimizations** including speculative decoding and CUDA graphs

For model implementation details, see [Model Implementation](#3). For deployment configuration, see [Configuration and CLI](#6.2).

---

## Quantization Overview

TGI supports multiple quantization schemes that reduce model memory footprint while maintaining inference quality. Quantization methods fall into two categories:

### Pre-Quantized vs On-The-Fly Quantization

| Method | Type | Precision | Calibration Required | Performance Impact |
|--------|------|-----------|---------------------|-------------------|
| **GPTQ** | Pre-quantized | 4-bit | Yes (dataset) | Low latency |
| **AWQ** | Pre-quantized | 4-bit | Yes (activation-aware) | Low latency |
| **Marlin** | Pre-quantized | 4-bit | Yes | Lowest latency (optimized kernels) |
| **EXL2** | Pre-quantized | Variable (2-8 bit) | Yes | Medium latency |
| **bitsandbytes** | On-the-fly | 8-bit / 4-bit (NF4/FP4) | No | Higher latency |
| **EETQ** | On-the-fly | 8-bit | No | Medium latency |
| **FP8** | On-the-fly | 8-bit (E4M3/E5M2) | No | Low latency (H100+) |

### Quantization Configuration Flow

```mermaid
graph TB
    CLI["text-generation-launcher CLI<br/>(launcher/src/main.rs:580-643)"]
    QuantEnum["Quantization Enum<br/>(launcher/src/main.rs:405-447)"]
    EnvVar["Environment Variable<br/>--quantize flag"]
    
    Server["Python Model Server<br/>(text_generation_server)"]
    ModelInit["Model Initialization<br/>(models/__init__.py)"]
    
    PreQuant["Pre-Quantized Weights<br/>(GPTQ/AWQ/Marlin/EXL2)"]
    OnFlyQuant["On-The-Fly Quantization<br/>(bitsandbytes/EETQ/FP8)"]
    
    LoadWeights["Load Safetensors<br/>from HF Hub or Local"]
    QuantizeLayer["Quantize Layers<br/>During Model Load"]
    
    CLI --> EnvVar
    EnvVar --> QuantEnum
    QuantEnum --> Server
    
    Server --> ModelInit
    ModelInit --> PreQuant
    ModelInit --> OnFlyQuant
    
    PreQuant --> LoadWeights
    OnFlyQuant --> QuantizeLayer
    
    LoadWeights --> InferenceReady["Inference Ready"]
    QuantizeLayer --> InferenceReady
```

**Sources:** [launcher/src/main.rs:405-487](), [README.md:48-54](), [docs/source/conceptual/quantization.md:1-73]()

### Quantization Enum Definition

The launcher defines supported quantization methods in the `Quantization` enum:

```
launcher/src/main.rs:405-447
```

Key quantization options:
- **AWQ**: 4-bit quantization with best latency for compatible models
- **GPTQ**: 4-bit quantization with broad model support, uses exllama or triton kernels
- **Marlin**: Optimized 4-bit format for GPTQ/AWQ with fastest kernels
- **bitsandbytes-nf4/fp4**: On-the-fly 4-bit quantization, no pre-processing needed
- **EETQ**: On-the-fly 8-bit quantization, drop-in replacement for bitsandbytes
- **FP8**: Native 8-bit float format for H100+ GPUs (E4M3/E5M2)

### Usage Examples

Pre-quantized model deployment:
```bash
# GPTQ quantized model
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id TheBloke/Llama-2-7B-GPTQ --quantize gptq

# AWQ quantized model  
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id TheBloke/Llama-2-7B-AWQ --quantize awq
```

On-the-fly quantization:
```bash
# 4-bit NF4 quantization
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id meta-llama/Llama-2-7b-hf --quantize bitsandbytes-nf4

# FP8 quantization (H100+)
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id meta-llama/Llama-2-7b-hf --quantize fp8
```

**Sources:** [launcher/src/main.rs:619-620](), [docs/source/conceptual/quantization.md:14-36](), [docs/source/quicktour.md:98-99]()

---

## Attention Mechanism Optimizations

TGI implements multiple attention optimization strategies that significantly reduce memory usage and computational cost during inference. See [Attention Mechanisms](#4.2) for detailed implementation.

### Attention Backend Selection

```mermaid
graph TB
    LauncherConfig["Launcher Configuration<br/>(launcher/src/main.rs:131-200)"]
    
    ComputeCap["GPU Compute Capability<br/>get_cuda_capability()"]
    ModelConfig["Model Config<br/>head_dim, model_type"]
    LoRAFlag["LoRA Adapters Flag"]
    VisionFlag["Vision Model Flag"]
    
    AttentionEnv["ATTENTION Environment Variable<br/>(flashinfer/paged/flashdecoding)"]
    PrefixCacheEnv["PREFIX_CACHING Environment Variable"]
    
    FlashInfer["FlashInfer Attention<br/>(Default for head_dim 64/128/256)"]
    PagedAttn["Paged Attention<br/>(Fallback for unsupported configs)"]
    FlashDecoding["Flash Decoding<br/>(SM 8.0+, large batches)"]
    
    PrefixCache["Prefix Caching Enabled<br/>(RadixAllocator)"]
    NoPrefixCache["Prefix Caching Disabled"]
    
    LauncherConfig --> ComputeCap
    LauncherConfig --> ModelConfig
    LauncherConfig --> LoRAFlag
    LauncherConfig --> VisionFlag
    
    ComputeCap --> AttentionEnv
    ModelConfig --> AttentionEnv
    AttentionEnv --> FlashInfer
    AttentionEnv --> PagedAttn
    AttentionEnv --> FlashDecoding
    
    ModelConfig --> PrefixCacheEnv
    LoRAFlag --> PrefixCacheEnv
    VisionFlag --> PrefixCacheEnv
    
    PrefixCacheEnv --> PrefixCache
    PrefixCacheEnv --> NoPrefixCache
```

**Sources:** [launcher/src/main.rs:131-200]()

### Attention Methods Comparison

| Method | Memory Pattern | Use Case | KV Cache | Prefix Reuse |
|--------|----------------|----------|----------|--------------|
| **Flash Attention v1/v2** | Memory-efficient block-wise | Default for modern GPUs | In SRAM/registers | No |
| **Paged Attention** | Block-based virtual memory | Long contexts, dynamic batching | Paged blocks | Yes (with RadixAllocator) |
| **Flash Decoding** | Optimized for decode phase | Large batch decoding | In SRAM/registers | No |
| **FlashInfer** | Combined prefill/decode | Default (SM 8.0+) | Optimized layout | Yes |

### Attention Backend Logic

The launcher automatically selects the appropriate attention backend based on model configuration:

```
launcher/src/main.rs:131-200 - resolve_attention()
```

Key decision factors:
1. **Head dimension**: FlashInfer requires head_dim of 64, 128, or 256
2. **Model type**: Some models (falcon, deepseek_v2) force paged attention
3. **Compute capability**: SM 8.0+ enables flash decoding fallback
4. **Vision models**: Disable prefix caching for VLM architectures
5. **Encoder-decoder**: Disable prefix caching for seq2seq models

**Sources:** [launcher/src/main.rs:131-200](), [README.md:47]()

---

## Structured Generation and Grammar Constraints

TGI provides grammar-constrained generation to ensure outputs conform to specific formats. This enables reliable tool calling, JSON output, and pattern-matched text generation. See [Chat Templates and Structured Generation](#4.3) for details.

### Grammar Types and Validation Pipeline

```mermaid
graph TB
    ClientRequest["Client Request<br/>GenerateRequest"]
    GrammarParam["parameters.grammar field<br/>(router/src/lib.rs:425-428)"]
    
    GrammarType["GrammarType Enum<br/>(router/src/lib.rs:238-258)"]
    
    JSONType["Json(serde_json::Value)<br/>JSON Schema object"]
    RegexType["Regex(String)<br/>Regular expression pattern"]
    JSONSchemaType["JsonSchema(JsonSchemaConfig)<br/>Named schema with metadata"]
    
    ValidationLayer["Validation Layer<br/>(router/src/validation.rs:347-392)"]
    
    DisableCheck["Check disable_grammar_support<br/>(validation.rs:100)"]
    JSONValidation["JSON Schema Validation<br/>jsonschema crate"]
    RegexValidation["Regex Compilation<br/>regex crate"]
    OutlinesCore["outlines_core::json_schema_to_regex<br/>(validation.rs:10)"]
    
    ServerGrammar["Server Grammar String<br/>Passed to Python server"]
    FSMCompiler["FSM Compiler<br/>(Python: outlines integration)"]
    ConstrainedSampling["Constrained Token Sampling<br/>During generation"]
    
    ClientRequest --> GrammarParam
    GrammarParam --> GrammarType
    
    GrammarType --> JSONType
    GrammarType --> RegexType
    GrammarType --> JSONSchemaType
    
    JSONType --> ValidationLayer
    RegexType --> ValidationLayer
    JSONSchemaType --> ValidationLayer
    
    ValidationLayer --> DisableCheck
    DisableCheck -->|Enabled| JSONValidation
    DisableCheck -->|Enabled| RegexValidation
    
    JSONValidation --> OutlinesCore
    RegexValidation --> ServerGrammar
    OutlinesCore --> ServerGrammar
    
    ServerGrammar --> FSMCompiler
    FSMCompiler --> ConstrainedSampling
```

**Sources:** [router/src/lib.rs:238-258](), [router/src/validation.rs:347-392]()

### Grammar Type Definitions

TGI defines three grammar types in the router:

```
router/src/lib.rs:238-258 - GrammarType enum
```

Grammar types:
- **Json**: Direct JSON Schema value for simple object constraints
- **Regex**: Regular expression pattern for text matching
- **JsonSchema**: Named JSON Schema with optional strict mode flag

### Grammar Validation Implementation

Validation occurs in the router before requests are sent to the model server:

```
router/src/validation.rs:347-392 - Grammar validation logic
```

Validation steps:
1. Check if grammar support is disabled (`disable_grammar_support` flag)
2. For JSON grammars:
   - Validate JSON schema structure using `jsonschema` crate
   - Convert schema to regex using `outlines_core::json_schema_to_regex`
3. For Regex grammars:
   - Validate regex pattern compilation
   - Pass directly to server
4. Return validated grammar string to be compiled into FSM by Python server

**Sources:** [router/src/validation.rs:347-392](), [router/Cargo.toml:26]()

### Usage Example: JSON Schema Constraint

```bash
curl localhost:8080/generate \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{
      "inputs": "Generate a person record:",
      "parameters": {
        "max_new_tokens": 100,
        "grammar": {
          "type": "json_schema",
          "value": {
            "name": "Person",
            "schema": {
              "type": "object",
              "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
                "email": {"type": "string", "format": "email"}
              },
              "required": ["name", "age"]
            }
          }
        }
      }
    }'
```

**Sources:** [router/src/lib.rs:252-257](), [README.md:61]()

---

## Additional Performance Optimizations

### Speculative Decoding

Speculative decoding uses a smaller "draft" model to predict multiple tokens ahead, which are then verified by the main model in parallel. This can provide ~2x latency improvement for compatible models.

Configuration:
```bash
text-generation-launcher --model-id meta-llama/Llama-2-70b-hf --speculate 2
```

The `--speculate N` flag sets the number of tokens to speculate. For Medusa models, speculation heads are automatically detected from the model configuration.

**Sources:** [launcher/src/main.rs:622-627](), [README.md:60]()

### CUDA Graphs

CUDA graphs reduce kernel launch overhead by capturing and replaying sequences of GPU operations. This is particularly effective for decode operations with fixed batch sizes.

Configuration in launcher:
```
launcher/src/main.rs:766 - cuda_graphs parameter
```

Default batch sizes for CUDA graphs: `[1, 2, 4, 8, 16, 32]`

Disable CUDA graphs:
```bash
text-generation-launcher --model-id mistralai/Mistral-7B-v0.1 --cuda-graphs 0
```

**Sources:** [launcher/src/main.rs:762-766]()

### Prefix Caching with RadixAllocator

Prefix caching stores and reuses KV cache values for common prompt prefixes, reducing redundant computation. The `RadixAllocator` implements a radix trie with LRU eviction to manage cached prefixes efficiently.

Prefix caching is automatically enabled based on model compatibility:
- **Enabled by default** for standard causal LMs with supported head dimensions
- **Disabled automatically** for vision-language models, encoder-decoder models, and LoRA adapters
- **Disabled automatically** when using paged attention backend

Environment variable override:
```bash
PREFIX_CACHING=1  # Force enable
PREFIX_CACHING=0  # Force disable
```

The launcher's `resolve_attention()` function determines prefix caching availability:

```
launcher/src/main.rs:133-198
```

**Sources:** [launcher/src/main.rs:133-198](), [README.md:47]()

### KV Cache Dtype Quantization

TGI supports quantizing the key-value cache to FP8 format, reducing memory usage during inference with minimal quality impact on H100+ GPUs.

```bash
text-generation-launcher --model-id meta-llama/Llama-2-7b-hf --kv-cache-dtype fp8_e4m3fn
```

Supported KV cache dtypes:
```
launcher/src/main.rs:511-530 - KVCacheDtype enum
```

Options:
- `fp8_e4m3fn`: FP8 with 4-bit mantissa (higher precision)
- `fp8_e5m2`: FP8 with 2-bit mantissa (wider range)

**Sources:** [launcher/src/main.rs:511-530](), [launcher/src/main.rs:636-637]()

### Continuous Batching

Continuous batching dynamically adds and removes requests from active batches without waiting for full batch completion. This maximizes GPU utilization and reduces latency for concurrent requests.

Key parameters controlling batching behavior:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_concurrent_requests` | 128 | Maximum number of concurrent requests |
| `max_batch_total_tokens` | Auto-inferred | Total token budget across batch |
| `max_batch_prefill_tokens` | `max_input_tokens + 50` | Prefill operation token limit |
| `waiting_served_ratio` | 0.3 | Ratio for pausing running queries to include waiting ones |
| `max_waiting_tokens` | 20 | Tokens to decode before considering new prefill |

Configuration:
```
launcher/src/main.rs:645-755
```

**Sources:** [launcher/src/main.rs:645-755](), [README.md:45]()

---

## Feature Configuration Summary

### Launcher CLI Parameters

The following table summarizes key advanced feature flags available through `text-generation-launcher`:

| Flag | Type | Purpose | Default |
|------|------|---------|---------|
| `--quantize` | Enum | Quantization method | None |
| `--speculate` | usize | Speculation token count | None |
| `--kv-cache-dtype` | Enum | KV cache quantization | Model dtype |
| `--cuda-graphs` | Vec<usize> | CUDA graph batch sizes | `[1,2,4,8,16,32]` |
| `--max-batch-total-tokens` | u32 | Batch token budget | Auto-inferred |
| `--max-concurrent-requests` | usize | Request concurrency limit | 128 |
| `--disable-custom-kernels` | bool | Disable optimized kernels | false |

### Environment Variables

| Variable | Values | Purpose |
|----------|--------|---------|
| `ATTENTION` | `flashinfer`, `paged`, `flashdecoding` | Override attention backend |
| `PREFIX_CACHING` | `0`, `1`, `true`, `false` | Control prefix caching |
| `PYTORCH_TUNABLEOP_ENABLED` | `0`, `1` | Enable TunableOp (ROCm) |
| `ROCM_USE_FLASH_ATTN_V2_TRITON` | `0`, `1` | Use Triton FA (ROCm) |
| `ROCM_USE_CUSTOM_PAGED_ATTN` | `0`, `1` | Use custom paged attn (ROCm) |

**Sources:** [launcher/src/main.rs:580-850](), [docs/source/installation_amd.md:20-39]()

---

