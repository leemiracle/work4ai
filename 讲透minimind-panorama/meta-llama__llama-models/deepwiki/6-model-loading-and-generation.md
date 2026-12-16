<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 6 Model Loading and Generation · fetched 2026-11-26 -->

# Model Loading and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/checkpoint.py](models/checkpoint.py)
- [models/llama3/quantization/loader.py](models/llama3/quantization/loader.py)
- [models/llama3/tests/api/test_generation.py](models/llama3/tests/api/test_generation.py)
- [models/llama4/generation.py](models/llama4/generation.py)
- [models/llama4/quantization/loader.py](models/llama4/quantization/loader.py)

</details>



This document covers the model loading process, generation APIs, and checkpoint management systems in the llama-models repository. It explains how models are instantiated, loaded from checkpoints, and used for text generation across different Llama model versions.

For information about the underlying transformer architecture, see [Model Architecture](#3). For details about quantization techniques, see [Quantization and Optimization](#5). For command-line usage of generation, see [Command Line Scripts](#7).

## Model Loading Architecture

The model loading system provides a unified interface for instantiating different Llama model versions while handling distributed training setup, checkpoint loading, and optional quantization.

### Loading Process Overview

```mermaid
graph TD
    Build["build()"] --> DistInit["torch.distributed.init_process_group()"]
    DistInit --> MPInit["initialize_model_parallel()"]
    MPInit --> LoadCkpt["Load Checkpoint Files"]
    LoadCkpt --> ParseParams["Parse params.json"]
    ParseParams --> CreateArgs["ModelArgs Creation"]
    CreateArgs --> TokenizerInit["Tokenizer.get_instance()"]
    TokenizerInit --> StateDict["maybe_reshard_state_dict()"]
    StateDict --> QuantCheck{"Quantization\nMode?"}
    QuantCheck -->|"fp8_mixed/int4_mixed"| QuantLoad["convert_to_quantized_model()"]
    QuantCheck -->|"None"| StandardLoad["model.load_state_dict()"]
    QuantLoad --> Instance["Llama3/Llama4 Instance"]
    StandardLoad --> Instance
    Instance --> ChatFormat["ChatFormat Initialization"]
```

**Model Loading Flow**
Sources: [models/llama4/generation.py:38-111](), [models/llama3/tests/api/test_generation.py:32-41]()

### Build Method Interface

Both `Llama3` and `Llama4` classes expose a static `build()` method that serves as the primary entry point for model instantiation:

| Parameter | Type | Description |
|-----------|------|-------------|
| `ckpt_dir` | `str` | Path to checkpoint directory containing `.pth` files and `params.json` |
| `max_seq_len` | `int` | Maximum sequence length for generation |
| `max_batch_size` | `int` | Maximum batch size for inference |
| `world_size` | `Optional[int]` | Model parallel world size (defaults to `WORLD_SIZE` env var) |
| `quantization_mode` | `Optional[QuantizationMode]` | Quantization scheme to apply |
| `seed` | `int` | Random seed for generation (default: 1) |

The build process handles distributed setup automatically by initializing NCCL process groups and model parallelism if not already configured.

Sources: [models/llama4/generation.py:38-52](), [models/llama3/tests/api/test_generation.py:32-41]()

## Checkpoint Management and Resharding

The checkpoint loading system supports dynamic model parallel resharding, allowing checkpoints saved with different parallelism configurations to be loaded in different environments.

### Resharding Process

```mermaid
graph LR
    CkptFiles["Checkpoint Files\n*.pth"] --> MapRanks["map_mp_rank()"]
    MapRanks --> LoadShards["Load State Dicts"]
    LoadShards --> MoEConvert{"MoE Model?"}
    MoEConvert -->|"Yes"| MoEWeights["convert_moe_weights()"]
    MoEConvert -->|"No"| ReshardMP["reshard_mp()"]
    MoEWeights --> ReshardMP
    ReshardMP --> RegexMatch["Weight Key Regex Matching"]
    RegexMatch --> ConcatChunk["concat_or_chunk()"]
    ConcatChunk --> FinalState["Final State Dict"]
```

**Checkpoint Resharding Pipeline**
Sources: [models/checkpoint.py:34-69](), [models/checkpoint.py:100-156]()

### Weight Key Classification

The resharding system classifies model weights into row-parallel and column-parallel categories using regex patterns:

**Row-parallel weights** (`_WEIGHT_ROW_KEY`):
- `feed_forward.w2`
- `attention.wo` 
- `feed_forward.experts.(moe_w_in_eD_F|moe_w_swiglu_eD_F)`

**Column-parallel weights** (`_WEIGHT_COLUMN_KEY`):
- `feed_forward.(w1|w3)`
- `attention.(wk|wq|wv|wqkv).weight`
- `tok_embeddings.weight`
- `output`

This classification determines how tensors are concatenated or chunked during resharding operations.

Sources: [models/checkpoint.py:71-98](), [models/checkpoint.py:117-141]()

## Quantization Loading

The quantization loading system converts standard BFloat16 models to optimized FP8 or INT4 representations for efficient inference.

### Quantization Modes

```mermaid
graph TD
    QuantMode{"quantization_mode"}
    QuantMode -->|"fp8_mixed"| FP8Path["FP8 Quantization Path"]
    QuantMode -->|"int4_mixed"| INT4Path["INT4 Quantization Path"] 
    QuantMode -->|"None"| StandardPath["Standard Loading"]
    
    FP8Path --> FP8Check{"fp8_scales_*.pt\nexists?"}
    FP8Check -->|"Yes"| LoadFP8["load_fp8()"]
    FP8Check -->|"No"| QuantizeFP8["quantize_fp8()"]
    
    INT4Path --> INT4Check{"int4_scales_*.pt\nexists?"}
    INT4Check -->|"Yes"| LoadINT4["load_int4()"]
    INT4Check -->|"No"| QuantizeINT4["quantize_int4()"]
    
    LoadFP8 --> ConvertModel["convert_to_quantized_model()"]
    QuantizeFP8 --> ConvertModel
    LoadINT4 --> ConvertModel  
    QuantizeINT4 --> ConvertModel
```

**Quantization Loading Decision Tree**
Sources: [models/llama4/quantization/loader.py:46-170](), [models/llama3/quantization/loader.py:38-96]()

### Quantization Application

For Llama 4 models with MoE architecture, quantization is applied selectively:

- **MoE experts**: All routed expert weights (`w1`, `w3`, `w2`) are quantized
- **Shared experts**: Quantized only in `int4_mixed` mode
- **Layer selection**: First and last layers are skipped in `fp8_mixed` mode

The system replaces forward methods with optimized quantized implementations like `experts_batched_swiglu_wrapper` and `swiglu_wrapper_no_reduce`.

Sources: [models/llama4/quantization/loader.py:64-74](), [models/llama4/quantization/loader.py:123-156]()

## Generation APIs

The generation system provides three main interfaces for text generation, each optimized for different use cases.

### API Methods

```mermaid
graph LR
    Input["Input Data"] --> APIChoice{"API Selection"}
    APIChoice -->|"Raw Content"| Completion["completion()"]
    APIChoice -->|"Message Dialog"| ChatCompletion["chat_completion()"]  
    APIChoice -->|"LLMInput"| Generate["generate()"]
    
    Completion --> EncodeContent["formatter.encode_content()"]
    ChatCompletion --> EncodeDialog["formatter.encode_dialog_prompt()"]
    EncodeContent --> Generate
    EncodeDialog --> Generate
    
    Generate --> TokenGeneration["Token-by-Token Generation"]
    TokenGeneration --> Results["GenerationResult[]"]
```

**Generation API Flow**
Sources: [models/llama4/generation.py:247-290]()

### Core Generation Method

The `generate()` method implements the core generation logic with the following key features:

| Feature | Implementation |
|---------|---------------|
| **Batching** | Processes multiple inputs simultaneously up to `max_batch_size` |
| **Sampling** | Supports temperature and top-p sampling via `sample_top_p()` |
| **Multimodal** | Handles vision inputs through `MaskedEmbedding` for Llama 4 |
| **Streaming** | Yields `GenerationResult` objects token-by-token |
| **Stop Conditions** | Monitors for EOS tokens and max length limits |

The method maintains token generation state including logprobs, attention masks, and early stopping conditions.

Sources: [models/llama4/generation.py:118-246](), [models/llama4/generation.py:292-314]()

## Generation Pipeline Implementation

The generation pipeline processes inputs through multiple stages from tokenization to final output.

### Token Generation Loop

```mermaid
graph TD
    InitTokens["Initialize Token Matrix\ntorch.full(bsz, total_len, pad_id)"] --> PopulatePrompts["Populate Prompt Tokens"]
    PopulatePrompts --> GenerationLoop["Generation Loop\nfor cur_pos in range(min_prompt_len, total_len)"]
    
    GenerationLoop --> ImageCheck{"Images Present?"}
    ImageCheck -->|"Yes"| VisionEmbed["model.vision_embeddings()"]
    ImageCheck -->|"No"| TransformerInput["TransformerInput Creation"]
    VisionEmbed --> MaskedEmbed["MaskedEmbedding"]
    MaskedEmbed --> TransformerInput
    
    TransformerInput --> ModelForward["model.forward()"]
    ModelForward --> GetLogits["Extract Logits"]
    GetLogits --> SamplingCheck{"temperature > 0?"}
    
    SamplingCheck -->|"Yes"| TopPSample["sample_top_p(probs, top_p)"]
    SamplingCheck -->|"No"| ArgMax["torch.argmax(logits)"]
    TopPSample --> UpdateTokens["Update Token Matrix"]
    ArgMax --> UpdateTokens
    
    UpdateTokens --> ComputeLogprobs["Compute Log Probabilities"]
    ComputeLogprobs --> CheckEOS["Check EOS Tokens"]
    CheckEOS --> YieldResults["Yield GenerationResult[]"]
    YieldResults --> LoopCheck{"All EOS or\nMax Length?"}
    LoopCheck -->|"No"| GenerationLoop
    LoopCheck -->|"Yes"| Complete["Generation Complete"]
```

**Token Generation Pipeline**
Sources: [models/llama4/generation.py:140-246]()

### Generation Result Structure

Each generated token produces a `GenerationResult` containing:

- `token`: Token ID
- `text`: Decoded text representation  
- `source`: Either "input" (echo mode) or "output"
- `logprobs`: Token-level log probabilities (if enabled)
- `batch_idx`: Index in batch
- `finished`: Boolean indicating EOS reached
- `ignore_token`: Skip token in final output

This structure enables streaming generation with fine-grained control over output processing.

Sources: [models/llama4/generation.py:169-180](), [models/llama4/generation.py:228-242]()

### Multimodal Processing

For Llama 4 models, the pipeline supports vision inputs through specialized embedding handling:

1. **Image Detection**: Check for `<|patch|>` tokens in input
2. **Vision Embedding**: Process images via `model.vision_embeddings()`
3. **Masked Integration**: Combine text and vision embeddings using `MaskedEmbedding`
4. **Unified Forward**: Pass combined embeddings through transformer

This allows seamless text and image processing within the generation pipeline.

Sources: [models/llama4/generation.py:185-196]()

---

