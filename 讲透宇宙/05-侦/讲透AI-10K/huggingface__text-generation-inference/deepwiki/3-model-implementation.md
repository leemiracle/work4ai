<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/text-generation-inference · page 3 Model Implementation · fetched 2026-11-19 -->

# Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/supported_models.md](docs/source/supported_models.md)
- [router/src/config.rs](router/src/config.rs)
- [server/tests/models/test_bloom.py](server/tests/models/test_bloom.py)
- [server/tests/models/test_causal_lm.py](server/tests/models/test_causal_lm.py)
- [server/tests/models/test_santacoder.py](server/tests/models/test_santacoder.py)
- [server/tests/models/test_seq2seq_lm.py](server/tests/models/test_seq2seq_lm.py)
- [server/text_generation_server/layers/layernorm.py](server/text_generation_server/layers/layernorm.py)
- [server/text_generation_server/layers/rotary.py](server/text_generation_server/layers/rotary.py)
- [server/text_generation_server/models/__init__.py](server/text_generation_server/models/__init__.py)
- [server/text_generation_server/models/causal_lm.py](server/text_generation_server/models/causal_lm.py)
- [server/text_generation_server/models/flash_causal_lm.py](server/text_generation_server/models/flash_causal_lm.py)
- [server/text_generation_server/models/model.py](server/text_generation_server/models/model.py)
- [server/text_generation_server/models/seq2seq_lm.py](server/text_generation_server/models/seq2seq_lm.py)
- [server/text_generation_server/models/vlm_causal_lm.py](server/text_generation_server/models/vlm_causal_lm.py)
- [server/text_generation_server/server.py](server/text_generation_server/server.py)

</details>



This page provides an overview of how models are implemented, loaded, and executed in TGI. It covers the model class hierarchy, how different model types are instantiated, and how they integrate with the server's request processing pipeline.

TGI supports multiple model architectures through a unified interface, with specialized implementations for causal language models ([§3.2](#3.2)), vision-language models ([§3.3](#3.3)), and custom architectures ([§3.4](#3.4)). The token generation process ([§3.5](#3.5)) and model initialization ([§3.1](#3.1)) are covered in dedicated sections.

## Model Class Hierarchy

TGI implements a flexible model architecture centered around the abstract `Model` base class defined in [server/text_generation_server/models/model.py:29-182](). All model implementations inherit from this base and implement the core `generate_token` method for inference.

**Class Hierarchy Diagram**

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +model: torch.nn.Module
        +tokenizer: PreTrainedTokenizerBase
        +batch_type: Type[B]
        +generate_token(batch) Tuple[List[Generation], Optional[B], Tuple[int, int]]*
        +warmup(batch, max_input_tokens, max_total_tokens)
        +decode_token(all_input_ids, prefix_offset, read_offset)
        +info: InfoResponse
    }
    
    class CausalLM {
        +batch_class: Type[CausalLMBatch]
        +forward(input_ids, attention_mask, position_ids, past_key_values)
        +generate_token(batch)
        +fallback(model_id, revision, quantize, dtype)
    }
    
    class Seq2SeqLM {
        +batch_type: Type[Seq2SeqLMBatch]
        +forward(input_ids, attention_mask, decoder_input_ids, encoder_last_hidden_state, past_key_values)
        +generate_token(batch)
    }
    
    class FlashCausalLM {
        +batch_type: Type[FlashCausalLMBatch]
        +forward(batch)
        +generate_token(batch)
        +cuda_graph: Optional[CUDAGraph]
    }
    
    class VlmCausalLM {
        +processor: AutoProcessor
        +batch_type: Type[VlmCausalLMBatch]
        +embed_tokens_with_images(input_ids, inputs_embeds, image_inputs)
    }
    
    class IdeficsCausalLM {
        +batch_type: Type[IdeficsCausalLMBatch]
    }
    
    class MllamaCausalLM {
        +batch_type: Type[MllamaCausalLMBatch]
    }
    
    class Mamba {
        +batch_type: Type[MambaBatch]
        +forward(input_ids, cache_params)
    }
    
    Model <|-- CausalLM
    Model <|-- Seq2SeqLM
    Model <|-- Mamba
    Model <|-- FlashCausalLM
    FlashCausalLM <|-- VlmCausalLM
    FlashCausalLM <|-- IdeficsCausalLM
    FlashCausalLM <|-- MllamaCausalLM
```

Sources:
- [server/text_generation_server/models/model.py:29-182]()
- [server/text_generation_server/models/causal_lm.py:500-657]()
- [server/text_generation_server/models/seq2seq_lm.py:35-662]()
- [server/text_generation_server/models/flash_causal_lm.py:126-1399]()
- [server/text_generation_server/models/vlm_causal_lm.py:1-700]()
- [server/text_generation_server/models/__init__.py:23-202]()

## Model Selection and Instantiation

TGI uses a factory pattern in the `get_model` function [server/text_generation_server/models/__init__.py:425-1470]() to instantiate the appropriate model implementation. The function examines the model configuration from Hugging Face Hub and selects the optimized implementation based on `model_type`, hardware capabilities, and quantization settings. Detailed model loading is covered in [Model Loading and Initialization](#3.1).

**Model Selection Flow**

```mermaid
flowchart TD
    A["get_model(model_id, lora_adapter_ids, revision, ...)"] --> B["PretrainedConfig.get_config_dict(model_id, revision)"]
    B --> C["Extract model_type from config"]
    C --> D["Check quantization_config"]
    D --> E["Auto-detect quantize method (gptq, awq, fp8, etc)"]
    E --> F{"model_type?"}
    
    F -->|"DEEPSEEK_V2"| G{"FLASH_ATTENTION?"}
    F -->|"DEEPSEEK_V3"| G
    F -->|"MAMBA"| H["Mamba(model_id, revision, quantize, dtype)"]
    F -->|"LLAMA, PHI3, GRANITE"| I{"FLASH_ATTENTION?"}
    F -->|"MISTRAL"| I
    F -->|"MIXTRAL"| I
    F -->|"QWEN2"| I
    F -->|"LLAMA4"| J["TransformersLlama4VlmCausalLM.fallback()"]
    F -->|"IDEFICS2"| K["IdeficsCausalLM()"]
    F -->|"IDEFICS3"| K
    F -->|"LLAVA_NEXT"| L["VlmCausalLM()"]
    F -->|"PALIGEMMA"| L
    F -->|"QWEN2_VL"| L
    F -->|"QWEN2_5_VL"| L
    F -->|"T5"| M["Seq2SeqLM()"]
    F -->|"GALACTICA"| N["CausalLM with OPTForCausalLM"]
    
    G -->|"Yes"| O["FlashCausalLM(model_class=FlashDeepseekV2/V3ForCausalLM)"]
    G -->|"No"| P["CausalLM.fallback()"]
    
    I -->|"Yes"| Q["FlashCausalLM(model_class=FlashLlamaForCausalLM, etc)"]
    I -->|"No, FLASH_TRANSFORMERS_BACKEND"| R["TransformersFlashCausalLM.fallback()"]
    I -->|"No fallback"| P
```

Sources:
- [server/text_generation_server/models/__init__.py:425-1470]()
- [server/text_generation_server/models/__init__.py:217-422]() (ModelType enum)

## Integration with Server Architecture

Models are instantiated by the `serve` function in [server/text_generation_server/server.py:229-326]() and wrapped in the `TextGenerationService` class [server/text_generation_server/server.py:56-227](). The service handles gRPC calls from the router for `Prefill` and `Decode` operations.

**Server-Model Integration**

```mermaid
flowchart LR
    Router["Router (Rust)<br/>HTTP/gRPC Server"] -->|"gRPC Prefill/Decode"| Service["TextGenerationService<br/>(Python)"]
    Service --> Model["Model Instance<br/>(FlashCausalLM, VlmCausalLM, etc)"]
    Service --> Cache["Cache<br/>(stores batches)"]
    
    Model --> PyTorchModel["model: torch.nn.Module<br/>(FlashLlamaForCausalLM, etc)"]
    Model --> Tokenizer["tokenizer: PreTrainedTokenizerBase"]
    
    subgraph "Model.generate_token(batch)"
        GenToken["1. Prepare batch tensors<br/>2. Forward pass<br/>3. Sample tokens<br/>4. Update batch state"]
    end
    
    Model --> GenToken
```

Sources:
- [server/text_generation_server/server.py:56-227]()
- [server/text_generation_server/server.py:229-326]()

## Batch Processing

Each model implementation has a corresponding batch class that manages the tensor state for multiple concurrent requests. Batch classes handle attention masks, input IDs, position IDs, and key-value caches. The batch abstraction enables [continuous batching](2.4) by supporting filtering and concatenation operations.

**Batch Class Hierarchy**

```mermaid
classDiagram
    class Batch {
        <<abstract>>
        +batch_id: int
        +requests: List[generate_pb2.Request]
        +requests_idx_mapping: Dict[int, int]
        +to_pb() generate_pb2.CachedBatch*
        +from_pb(pb, tokenizer, dtype, device)*
        +filter(request_ids) Batch*
        +concatenate(batches) Batch*
    }
    
    class CausalLMBatch {
        +input_ids: torch.Tensor
        +attention_mask: torch.Tensor
        +position_ids: torch.Tensor
        +past_key_values: Optional[List[Tuple]]
        +all_input_ids: List[torch.Tensor]
        +input_lengths: List[int]
        +next_token_choosers: List[NextTokenChooser]
        +stopping_criterias: List[StoppingCriteria]
    }
    
    class FlashCausalLMBatch {
        +input_ids: Union[torch.Tensor, List[List[int]]]
        +position_ids: Optional[torch.Tensor]
        +slot_indices: Optional[torch.Tensor]
        +block_tables: List[List[int]]
        +block_tables_tensor: torch.Tensor
        +slots: torch.Tensor
        +cu_seqlen_prefill: Optional[torch.Tensor]
        +prefilling: bool
        +cache_lengths: List[int]
        +next_token_chooser: HeterogeneousNextTokenChooser
    }
    
    class Seq2SeqLMBatch {
        +input_ids: Optional[torch.Tensor]
        +attention_mask: torch.Tensor
        +decoder_input_ids: torch.Tensor
        +decoder_attention_mask: Optional[torch.Tensor]
        +encoder_last_hidden_state: Optional[torch.Tensor]
        +past_key_values: Optional[List[Tuple]]
    }
    
    class VlmCausalLMBatch {
        +image_inputs: Optional[List[List[Dict]]]
        +image_positions: Optional[List[List[ImagePositions]]]
        +encoder_cache: Optional[List[Dict[int, torch.Tensor]]]
        +pixel_values: Optional[List[torch.Tensor]]
        +pixel_attention_mask: Optional[List[torch.Tensor]]
        +image_sizes: Optional[List[Tuple[int, int]]]
        +batch_tokenized_inputs(requests, tokenizer, processor, config)
        +from_pb_processor(pb, tokenizer, processor, config, dtype, device)
    }
    
    class IdeficsCausalLMBatch {
        +pixel_values: List[torch.Tensor]
        +pixel_attention_mask: List[torch.Tensor]
        +image_sizes: List[Tuple[int, int]]
    }
    
    class MllamaCausalLMBatch {
        +pixel_values: torch.Tensor
        +aspect_ratio_ids: torch.Tensor
        +aspect_ratio_mask: torch.Tensor
    }
    
    Batch <|-- CausalLMBatch
    Batch <|-- FlashCausalLMBatch
    Batch <|-- Seq2SeqLMBatch
    FlashCausalLMBatch <|-- VlmCausalLMBatch
    FlashCausalLMBatch <|-- IdeficsCausalLMBatch
    FlashCausalLMBatch <|-- MllamaCausalLMBatch
```

Key batch operations:
- `from_pb()`: Creates batch from protobuf request
- `filter(request_ids)`: Removes completed requests
- `concatenate(batches)`: Merges multiple batches for continuous batching
- `to_pb()`: Serializes batch state for caching

Sources:
- [server/text_generation_server/models/causal_lm.py:37-499]()
- [server/text_generation_server/models/flash_causal_lm.py:126-688]()
- [server/text_generation_server/models/seq2seq_lm.py:36-179]()
- [server/text_generation_server/models/vlm_causal_lm.py:301-377]()

## Token Generation Overview

The token generation process is the core of TGI inference. Each model's `generate_token` method orchestrates the forward pass, sampling, and state management. The process differs between prefill (processing all input tokens) and decode (generating one token at a time). See [Token Generation Logic](#3.5) for detailed coverage.

**High-Level Generation Flow**

```mermaid
sequenceDiagram
    participant Service as "TextGenerationService"
    participant Model as "Model.generate_token()"
    participant Forward as "model.forward()"
    participant Sampler as "next_token_chooser"
    
    Service->>Model: generate_token(batch)
    
    alt Prefill Phase
        Model->>Model: batch.prepare_for_prefill()
        Model->>Forward: forward(batch.input_ids, batch.position_ids, ...)
        Forward-->>Model: logits
        Note over Model: Cache KV states in block_tables
    else Decode Phase
        Model->>Forward: forward(batch.input_ids, past_key_values=cached)
        Forward-->>Model: logits
    end
    
    Model->>Sampler: sample(logits, top_k, top_p, temperature)
    Sampler-->>Model: next_token_ids
    
    Model->>Model: Check stopping_criterias
    
    alt All requests complete
        Model-->>Service: (generations, None, timings)
    else Some continue
        Model->>Model: batch.filter(incomplete_requests)
        Model-->>Service: (generations, next_batch, timings)
    end
```

The `FlashCausalLM.generate_token` implementation in [server/text_generation_server/models/flash_causal_lm.py:1406-1584]() shows the core logic. For causal models without flash attention, see [server/text_generation_server/models/causal_lm.py:685-814]().

Sources:
- [server/text_generation_server/models/flash_causal_lm.py:1406-1584]()
- [server/text_generation_server/models/causal_lm.py:685-814]()
- [server/text_generation_server/server.py:151-192]() (Prefill endpoint)
- [server/text_generation_server/server.py:193-226]() (Decode endpoint)

## Model Categories

TGI supports four main categories of models, each with specialized implementations:

### Causal Language Models
Standard decoder-only transformer models that generate text autoregressively. See [Causal Language Models](#3.2).

**Base implementations:**
- `CausalLM` [server/text_generation_server/models/causal_lm.py:500-657](): Basic implementation with standard PyTorch attention
- `FlashCausalLM` [server/text_generation_server/models/flash_causal_lm.py:1401-2183](): Optimized with Flash Attention and paged KV cache

**Supported architectures:** Llama, Mistral, Mixtral, Phi, Qwen2, Gemma, GPT-2, GPT-NeoX, Falcon, Baichuan, StarCoder2

### Vision-Language Models
Multimodal models that process both images and text. See [Vision-Language Models](#3.3).

**Base implementations:**
- `VlmCausalLM` [server/text_generation_server/models/vlm_causal_lm.py:1-700](): Generic VLM support
- `IdeficsCausalLM`: Specialized for Idefics/Idefics2
- `MllamaCausalLM`: Specialized for Mllama (Llama 3.2 Vision)

**Supported architectures:** Llava-Next, Idefics2, Idefics3, PaliGemma, Qwen2-VL, Qwen2.5-VL, Mllama, Gemma3, Llama4

### Sequence-to-Sequence Models
Encoder-decoder transformer models for conditional generation.

**Implementation:** `Seq2SeqLM` [server/text_generation_server/models/seq2seq_lm.py:35-662]()

**Supported architectures:** T5, FLAN-T5

### Specialized Architectures
Models with non-standard architectures. See [Custom Model Implementations](#3.4).

**Examples:**
- `Mamba`: State Space Models with selective attention
- `FlashDeepseekV2ForCausalLM` / `FlashDeepseekV3ForCausalLM`: MoE with custom attention

Sources:
- [server/text_generation_server/models/__init__.py:86-200]() (imports)
- [server/text_generation_server/models/__init__.py:217-422]() (ModelType enum)
- [docs/source/supported_models.md:1-62]()

## Model Type Detection

The router component needs to understand model structure for proper request validation and image token calculation. Model type detection happens in two places:

1. **Python (server)**: The `get_model` factory function detects model type from `config.json` and instantiates the appropriate model class
2. **Rust (router)**: The `Config` enum [router/src/config.rs:378-422]() parses model configuration for image token calculation and validation

**Router Config Types for VLMs**

```mermaid
graph TD
    ConfigEnum["Config enum (Rust)"] --> LlavaNext["LlavaNext<br/>image_grid_pinpoints"]
    ConfigEnum --> Idefics2["Idefics2<br/>Fixed 64 features"]
    ConfigEnum --> Idefics3["Idefics3<br/>Fixed 169 features"]
    ConfigEnum --> Paligemma["Paligemma<br/>num_image_tokens"]
    ConfigEnum --> Qwen2Vl["Qwen2Vl<br/>patch_size calculation"]
    ConfigEnum --> Qwen2_5Vl["Qwen2_5Vl<br/>spatial_patch_size"]
    ConfigEnum --> Llama4["Llama4<br/>aspect_ratios"]
    ConfigEnum --> Gemma3["Gemma3<br/>Fixed soft tokens"]
    
    LlavaNext --> CalcFeats["get_number_of_features(height, width)"]
    Qwen2Vl --> CalcFeats
    Qwen2_5Vl --> CalcFeats
```

The router uses these calculations in [router/src/validation.rs]() to validate that requests don't exceed maximum token limits when images are included.

Sources:
- [router/src/config.rs:7-434]()
- [server/text_generation_server/models/vlm_causal_lm.py:113-183]() (image_text_replacement)

## Batch Processing and Dynamic Shapes

TGI implements sophisticated batch handling with dynamic tensor shapes to efficiently process multiple requests at different generation stages:

1. Batches can be filtered to remove completed generations
2. Multiple batches can be concatenated for efficient processing
3. Input tensors and KV caches are dynamically reshaped

```mermaid
flowchart TD
    A["Incoming Requests"] --> B["Create Batch"]
    B --> C["Prefill (First Forward Pass)"]
    C --> D["Store in Cache"]
    D --> E["Process More Batches"]
    
    F["Cached Batch 1"] --> G["Concatenate Batches"]
    E --> G
    G --> H["Generate Tokens for Combined Batch"]
    H --> I["Some Requests Complete?"]
    I -->|"Yes"| J["Filter Batch"]
    I -->|"No"| K["Continue Generation"]
    J --> K
    K --> L["Return Completed Generations"]
```

Sources:
- [server/text_generation_server/models/flash_causal_lm.py:484-688]()
- [server/text_generation_server/models/causal_lm.py:278-489]()
- [server/text_generation_server/models/seq2seq_lm.py:294-570]()

## Rotary Position Embeddings

TGI implements several position embedding schemes, with a major focus on Rotary Position Embeddings (RoPE) that are crucial for many modern LLMs. The implementation includes various scaling strategies to handle context extension.

```mermaid
flowchart TD
    A["PositionRotaryEmbedding"] --> B{"rope_scaling type?"}
    B -->|"linear"| C["Linear RoPE Scaling"]
    B -->|"dynamic"| D["DynamicPositionRotaryEmbedding"]
    B -->|"yarn"| E["YarnPositionRotaryEmbedding"]
    B -->|"llama3"| F["Apply Llama3 Specific Scaling"]
    B -->|"su/longrope"| G["SuRotaryEmbedding"]
    
    C --> H["Apply to Query/Key"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources:
- [server/text_generation_server/layers/rotary.py:34-249]()

## Supported Models

TGI supports a wide range of model architectures. The model implementation system is designed to easily add support for new architectures.

| Model Family | Examples | Features |
|--------------|----------|----------|
| Causal LMs | Llama, Mistral, Mixtral, Phi, GPT-2 | Token-by-token generation |
| Multimodal LMs | Llava, Idefics, PaliGemma, Qwen-VL | Image + text processing |
| Seq2Seq Models | T5, FLAN-T5 | Encoder-decoder architecture |
| MoE Models | Mixtral, Phi-3.5-MoE | Mixture of Experts routing |
| State Space Models | Mamba | SSM-based architecture |

Sources:
- [docs/source/supported_models.md:1-62]()
- [server/text_generation_server/models/__init__.py:220-421]()

## Conclusion

The model implementation in TGI provides a flexible and efficient framework for serving a wide variety of language models. The architecture balances abstraction (through the common `Model` interface) with model-specific optimizations to deliver high-performance text generation.

---

