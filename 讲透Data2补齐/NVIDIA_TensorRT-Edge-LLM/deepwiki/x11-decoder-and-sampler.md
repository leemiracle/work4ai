<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Decoder and Sampler · fetched 2026-11-22 -->

# Decoder and Sampler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



## Purpose and Scope

This document explains the **Decoder** and **Sampler** components, which form the core of the autoregressive token generation pipeline in the TensorRT-Edge-LLM runtime. The decoder manages the inference loop that produces logits from the language model backbone, while the sampler implements token selection strategies to convert raw logits into output tokens. 

These components interact using a consumer-producer design pattern built upon the `Tensor` class for memory management. The architecture supports advanced execution paths, including KV cache management, streaming output, and a pluggable `DecodingStrategy` interface that handles specialized speculative decoding (EAGLE, DFlash, DSpark) and multi-token prediction (MTP) variants. Strategy selection and capability detection are driven by configuration utilities such as `configRevealsSpecDecode` defined in `[cpp/common/specDecodeConfigUtils.h:27-44]()`.

Sources: `[cpp/common/specDecodeConfigUtils.h:27-44]()`, `[cpp/common/tensor.h:221-222]()`

---

## Decoder Architecture and Strategy Configuration

The decoder manages the autoregressive inference loop, orchestrating the transition between processing the initial prompt (Context Phase) and generating subsequent tokens (Generation Phase). To accommodate different decoding modalities, the runtime inspects configuration JSON objects to determine whether speculative or multi-token prediction mechanisms are active.

The helper function `configRevealsSpecDecode` inspects top-level flags and builder configurations to detect features like EAGLE, MTP, DFlash, and DSpark:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigJSON["Engine Configuration JSON"]
        SpecCheck["Speculative Decoding Detection"]
    end
    
    subgraph "CodeEntitySpace"
        Utils["cpp/common/specDecodeConfigUtils.h"]
        Func["trt_edgellm::configRevealsSpecDecode"]
        Flags["Flags: eagle_base, mtp_base, dflash_base, dspark_base"]
    end
    
    ConfigJSON --> SpecCheck
    SpecCheck --> Utils
    Utils --> Func
    Func --> Flags
```

**Diagram: Strategy Configuration Detection**

Sources: `[cpp/common/specDecodeConfigUtils.h:27-44]()`

---

## Pluggable DecodingStrategy Interface

The execution behavior of the decoder is abstracted through the `DecodingStrategy` interface, allowing specialized execution loops for different model types.

| Strategy | Implementation Class / Reference | Use Case |
| :--- | :--- | :--- |
| **Standard** | `VanillaDecoder` | Standard autoregressive generation. |
| **Speculative** | `EagleDecoder` | Uses a draft model to predict multiple tokens, validated by the target model. |
| **Multi-Token** | `MTPDecoder` | Parallel prediction of multiple future tokens in a single forward pass. |
| **DFlash** | `DFlashDecoder` | Specialized speculative decoding using DDTree for Qwen3/3.5 hybrid models. |
| **DSpark** | `DSparkDecoder` | Speculative decoding with DDTree drafting for DSpark models. |
| **Diffusion** | `BlockDiffusionDecoder` | Non-autoregressive decoding for BlockDiffusion models. |
| **Gemma4** | `Gemma4MTPDecoder` | Unified MTP strategy for Gemma4 multimodal architectures. |

Supported engine markers detected by `configRevealsSpecDecode` include fields such as `eagle_base`, `is_eagle3_draft`, `mtp_base`, `is_mtp_draft`, `dflash_base`, `dflash_tree_base`, `is_dflash_draft`, `dspark_base`, `is_dspark_draft`, `gemma4_mtp_base`, and `gemma4_mtp_draft` [cpp/common/specDecodeConfigUtils.h:29-32]().

Sources: `[cpp/common/specDecodeConfigUtils.h:27-44]()`

---

## KV Cache Management and Paged Memory

The decoder maintains cross-step states using a Key-Value (KV) cache. The runtime utilizes a paged-KV layout with a fixed page size (`kTOKENS_PER_PAGE`) of 128 tokens [cpp/common/pagedKvTypes.h:27-27]().

For RoPE-based attention mechanisms, head dimensions and rotation parameters are managed via utility functions that support partial RoPE, LongRoPE, and Proportional RoPE variants [cpp/common/ropeUtils.h:50-63](). The maximum KV cache capacity is bounded by `kMAX_KV_CACHE_CAPACITY` to ensure page-aligned allocations fit within standard 32-bit integer addressing constraints [cpp/common/pagedKvTypes.h:37-37]().

Sources: `[cpp/common/pagedKvTypes.h:27-37]`, `[cpp/common/ropeUtils.h:50-63]()`

---

## Sampler Component and Token Selection

The sampler consumes raw logits produced by the decoder backbone and converts them into discrete token identifiers via GPU-accelerated sampling routines.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RawLogits["Raw Model Logits"]
        FilteredTokens["Selected Output Token IDs"]
    end
    
    subgraph "CodeEntitySpace"
        TensorClass["trt_edgellm::rt::Tensor"]
        SamplerLogic["Sampler Execution Pipeline"]
        HashUtil["trt_edgellm::hashCombine"]
    end
    
    RawLogits --> TensorClass
    TensorClass --> SamplerLogic
    SamplerLogic --> HashUtil
    HashUtil --> FilteredTokens
```

**Diagram: Logit Processing and Sampler Pipeline**

Sources: `[cpp/common/tensor.h:221-233]()`, `[cpp/common/hashUtils.h:41-45]()`

---

## Consumer-Producer Tensor Interaction

The Decoder and Sampler communicate via the `trt_edgellm::rt::Tensor` class [cpp/common/tensor.h:221-233](). The decoder acts as the **Producer**, populating tensor buffers with logits generated by the TensorRT execution engine. The sampler acts as the **Consumer**, reading these buffers to execute sampling kernels and generate token IDs.

```mermaid
sequenceDiagram
    participant Decoder as "Decoder (Producer)"
    participant TensorObj as "trt_edgellm::rt::Tensor"
    participant Sampler as "Sampler (Consumer)"
    
    Decoder->>TensorObj: "Allocate and write output logits (GPU)"
    Note over TensorObj: "Logits buffer ready for consumption"
    Sampler->>TensorObj: "Access via data() / getByteData()"
    Sampler->>Sampler: "Execute multinomial / top-k / top-p sampling"
    Sampler-->>Decoder: "Return sampled token IDs for next iteration"
```

**Diagram: Producer-Consumer Sequence**

Sources: `[cpp/common/tensor.h:221-233]()`

---

