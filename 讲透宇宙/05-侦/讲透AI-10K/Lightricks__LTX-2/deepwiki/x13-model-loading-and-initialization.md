<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Model Loading and Initialization · fetched 2026-11-19 -->

# Model Loading and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/model_loader.py](packages/ltx-trainer/src/ltx_trainer/model_loader.py)

</details>



This page documents the model loading and initialization system within the `LtxvTrainer` class. It covers how the transformer, VAE, text encoder, embeddings processor, and other model components are loaded from checkpoints, frozen/unfrozen based on training mode, and prepared for distributed training with Accelerate.

For information about the training loop itself, see [Training Loop Architecture](5.4.1). For distributed training configuration, see [Distributed Training](5.4.3). For checkpoint saving, see [Checkpoint Management](5.4.5).

## Overview

Model initialization in `LtxvTrainer` follows a multi-stage pipeline executed during trainer construction [packages/ltx-trainer/src/ltx_trainer/trainer.py:94-113](). The process separates text encoding (which is only needed for validation prompt caching) from the main model components (transformer, VAE, etc.) to minimize GPU memory usage during training.

### Initialization Sequence

```mermaid
graph TB
    Init["LtxvTrainer.__init__()"]
    
    Init --> S1["1. ValidationRunner Initialization"]
    S1 --> S1a["Load Gemma text encoder to GPU"]
    S1 --> S1b["Load VAE for conditioning media"]
    S1 --> S1c["Cache validation prompt embeddings"]
    S1 --> S1d["Unload encoders from GPU"]
    
    Init --> S2["2. _load_models()"]
    S2 --> S2a["Load LTX transformer to CPU"]
    S2 --> S2b["Load Video VAE decoder to CPU"]
    S2 --> S2c["Load Audio VAE + Vocoder to CPU"]
    S2 --> S2d["Apply quantization (if LoRA)"]
    S2 --> S2e["Freeze all model parameters"]
    
    Init --> S3["3. _setup_accelerator()"]
    S3 --> S3a["Create Accelerator instance"]
    S3 --> S3b["Configure distributed settings"]
    
    Init --> S4["4. _collect_trainable_params()"]
    S4 --> S4a["LoRA: _setup_lora() via PEFT"]
    S4 --> S4b["Full: Unfreeze transformer"]
    S4a --> S4c["Collect trainable params list"]
    S4b --> S4c
    
    Init --> S5["5. _load_checkpoint()"]
    S5 --> S5a["Find checkpoint file"]
    S5 --> S5b["Load LoRA or full weights"]
    
    Init --> S6["6. _prepare_models_for_training()"]
    S6 --> S6a["FSDP+LoRA: cast to FP32"]
    S6 --> S6b["Enable gradient checkpointing"]
    S6 --> S6c["Move frozen models to CPU"]
    S6 --> S6d["Wrap transformer with Accelerate"]
    
    S6 --> Ready["Ready for Training"]
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:94-113]()

---

## Text Encoder Isolation Pattern

The text encoder loading process is separated from other model loading to enable efficient memory management. The `GemmaTextEncoder` is only needed to compute embeddings for validation prompts during initialization, after which it is unloaded to reclaim VRAM for the main transformer [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103]().

### Loading and Caching Process

The `ValidationRunner` manages the text encoder lifecycle:

1. **Load Gemma Text Encoder**: Loads the Gemma LLM backbone to GPU. It supports 8-bit quantization via `bitsandbytes` to reduce memory footprint [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:26-84]().
2. **Load Embeddings Processor**: Loads the feature extractor and embedding connectors [packages/ltx-trainer/src/ltx_trainer/model_loader.py:216-241](). The loader handles both legacy monoliths and LTX-2.5 split packs by resolving weight paths via `embedding_weight_paths` [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-116]().
3. **Cache Validation Embeddings**: Computes and caches embeddings for prompts defined in the configuration [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103]().
4. **Unload Encoders**: Once caching is complete, the `ValidationRunner` unloads the encoders from the GPU [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-97]().

```mermaid
graph LR
    subgraph "Phase 1: ValidationRunner Setup"
        Gemma["GemmaTextEncoder<br/>(8-bit optional)"]
        EmbedProc["EmbeddingsProcessor<br/>(connectors)"]
    end
    
    subgraph "Phase 2: Cache & Purge"
        Encode["text_encoder.encode()"]
        Encode --> Cache["Cached Embeddings<br/>(CPU)"]
        Cache --> Unload["Unload Gemma<br/>from GPU"]
    end
    
    Gemma --> Encode
    EmbedProc --> Encode
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-103](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:26-84](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-116](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:216-241]()

---

## Core Model Components Loading

The `_load_models()` method loads all LTX-2 model components except the text encoder [packages/ltx-trainer/src/ltx_trainer/trainer.py:406-467](). Components are initially loaded to CPU to minimize GPU memory usage during initialization.

### Component Loading Logic

The trainer utilizes `load_model` from `model_loader.py` to instantiate components via the `SingleGPUModelBuilder` [packages/ltx-trainer/src/ltx_trainer/model_loader.py:244-307](). It handles split checkpoint packs by explicitly resolving component paths for the Video VAE [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-88]() and Audio VAE [packages/ltx-trainer/src/ltx_trainer/model_loader.py:90-93]().

| Component | Class | Purpose |
|-----------|-------|---------|
| **Transformer** | `LTXModel` | Main diffusion model being trained [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-159]() |
| **Video VAE** | `VideoDecoder` | Decoding latents for validation [packages/ltx-trainer/src/ltx_trainer/model_loader.py:98-118]() |
| **Audio VAE** | `AudioDecoder` | Decoding audio latents for validation [packages/ltx-trainer/src/ltx_trainer/model_loader.py:144-164]() |
| **Vocoder** | `Vocoder` | Converting audio latents to waveforms [packages/ltx-trainer/src/ltx_trainer/model_loader.py:167-187]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:406-467](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-93](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:244-307]()

### Dtype and Quantization Handling

The transformer dtype is determined by the training mode:
- **LoRA Mode**: Typically `torch.bfloat16` [packages/ltx-trainer/src/ltx_trainer/trainer.py:441]().
- **Full Training Mode**: `torch.float32` [packages/ltx-trainer/src/ltx_trainer/trainer.py:443]().

If `config.acceleration.quantization` is enabled, the model is quantized using `quantize_model()`. Note that quantization is only compatible with LoRA training [packages/ltx-trainer/src/ltx_trainer/trainer.py:449-456]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:441-456](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:11-29]()

---

## Training Mode Initialization

The `_collect_trainable_params()` method determines which parameters are optimized based on the `training_mode` [packages/ltx-trainer/src/ltx_trainer/trainer.py:468-485]().

### LoRA Setup

When `training_mode == "lora"`, the trainer invokes `_setup_lora()`, which utilizes the PEFT library's `get_peft_model` to wrap the `LTXModel` [packages/ltx-trainer/src/ltx_trainer/trainer.py:487-500]().

```python
lora_config = LoraConfig(
    r=self._config.lora.rank,
    lora_alpha=self._config.lora.alpha,
    target_modules=self._config.lora.target_modules,
    lora_dropout=self._config.lora.dropout,
    init_lora_weights=True,
)
self._transformer = get_peft_model(self._transformer, lora_config)
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:487-500](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:468-485]()

---

## Preparation for Distributed Training

The `_prepare_models_for_training()` method performs final synchronization and device placement [packages/ltx-trainer/src/ltx_trainer/trainer.py:539-571]().

### FSDP and Dtype Synchronization

Fully Sharded Data Parallel (FSDP) requires uniform dtypes across all parameters in a sharded module. In LoRA mode, where base weights are BF16 and LoRA weights are FP32, the trainer casts the entire transformer to FP32 when FSDP is detected to ensure compatibility [packages/ltx-trainer/src/ltx_trainer/trainer.py:546-549]().

### Gradient Checkpointing and Offloading

1. **Gradient Checkpointing**: Enabled on the base model to reduce VRAM consumption during the backward pass [packages/ltx-trainer/src/ltx_trainer/trainer.py:552-557]().
2. **Component Distribution**: Frozen components (VAE, Audio, Vocoder) are moved to the target device (or kept on CPU depending on configuration) while the trainable transformer is prepared via `accelerator.prepare()` [packages/ltx-trainer/src/ltx_trainer/trainer.py:559-568]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:539-571]()

---

## Model Loading Architecture

This diagram maps the high-level system components to the specific classes and functions used during loading and initialization.

```mermaid
classDiagram
    class SingleGPUModelBuilder {
        +build(device, dtype)
    }
    class LtxvTrainer {
        -_transformer: LTXModel
        -_vae_decoder: VideoDecoder
        -_embeddings_processor: EmbeddingsProcessor
        +_load_models()
        +_setup_lora()
        +_prepare_models_for_training()
    }
    class ModelLoader {
        +load_transformer()
        +load_video_vae_decoder()
        +load_text_encoder()
        +load_model()
        +embedding_weight_paths()
    }
    class Gemma8Bit {
        +load_8bit_gemma()
    }
    
    LtxvTrainer --> ModelLoader : "calls"
    LtxvTrainer --> Gemma8Bit : "calls for 8-bit text encoder"
    ModelLoader --> SingleGPUModelBuilder : "uses"
    SingleGPUModelBuilder --> LTXModel : "instantiates"
    SingleGPUModelBuilder --> VideoDecoder : "instantiates"
    LtxvTrainer --> EmbeddingsProcessor : "manages connectors"
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:94-113](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-159](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-116](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:26-84]()

---

