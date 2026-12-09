<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 12 API Reference · fetched 2026-11-28 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/api_ref_modules.rst](docs/source/api_ref_modules.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [tests/torchtune/modules/test_common_utils.py](tests/torchtune/modules/test_common_utils.py)
- [tests/torchtune/modules/test_early_exit_loss.py](tests/torchtune/modules/test_early_exit_loss.py)
- [tests/torchtune/modules/test_embedding_utils.py](tests/torchtune/modules/test_embedding_utils.py)
- [tests/torchtune/modules/test_layer_dropout.py](tests/torchtune/modules/test_layer_dropout.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)
- [torchtune/modules/__init__.py](torchtune/modules/__init__.py)
- [torchtune/modules/early_exit_loss.py](torchtune/modules/early_exit_loss.py)
- [torchtune/modules/embedding_utils.py](torchtune/modules/embedding_utils.py)
- [torchtune/modules/layer_dropout.py](torchtune/modules/layer_dropout.py)

</details>



## Purpose and Scope

This page provides comprehensive API documentation for all public classes, functions, and modules in torchtune. The API is organized by functional area to facilitate discovering the components you need for fine-tuning workflows.

For conceptual explanations of how these components work together, see [Core Concepts](#3). For practical usage examples, see [Getting Started](#2) and individual recipe documentation in [Training Recipes](#4).

## API Organization

The torchtune API is organized into five main categories:

| Category | Description | Page |
|----------|-------------|------|
| **Recipe APIs** | Training and evaluation recipe classes that orchestrate the fine-tuning workflow | [Recipe APIs](#12.1) |
| **Model APIs** | Model architectures, transformer components, and model builders | [Model APIs](#12.2) |
| **PEFT APIs** | Parameter-efficient fine-tuning modules (LoRA, QLoRA, DoRA) | [PEFT APIs](#12.3) |
| **Checkpointing APIs** | State management, checkpoint loading/saving, and format conversion | [Checkpointing APIs](#12.4) |
| **Distributed Training APIs** | Parallelism utilities, FSDP integration, and metric logging | [Distributed Training APIs](#12.5) |

Sources: [torchtune/_recipe_registry.py:11-23](), [docs/source/api_ref_models.rst:1-10]()

## API Component Relationships

### High-Level Module Structure

The diagram below illustrates the relationship between the high-level package structure and the core modeling components.

```mermaid
graph TB
    subgraph "torchtune Package Structure"
        recipes["recipes/<br/>Recipe Scripts"]
        models["torchtune.models<br/>Model Builders & Components"]
        modules["torchtune.modules<br/>Core Building Blocks"]
        training["torchtune.training<br/>Training Infrastructure"]
        datasets["torchtune.datasets<br/>Dataset Handlers"]
        config["torchtune.config<br/>Configuration System"]
    end
    
    subgraph "Core Modules (torchtune.modules)"
        transformer["TransformerDecoder"]
        attention["MultiHeadAttention"]
        kvcache["KVCache"]
        peft["LoRALinear<br/>QATLoRALinear<br/>AdapterModule"]
        layers["TransformerSelfAttentionLayer<br/>TransformerCrossAttentionLayer"]
        fusion["DeepFusionModel<br/>EarlyFusionModel"]
    end
    
    subgraph "Training Infrastructure (torchtune.training)"
        checkpointers["FullModelHFCheckpointer<br/>FullModelMetaCheckpointer<br/>DistributedCheckpointer"]
        loggers["MetricLoggerInterface<br/>WandBLogger<br/>TensorBoardLogger"]
        distributed["ParallelDims<br/>shard_model<br/>prepare_mha_for_tp"]
    end
    
    subgraph "Model Builders (torchtune.models.*)"
        llama_builders["llama3_8b<br/>lora_llama3_8b<br/>qlora_llama3_8b"]
        llama4_builders["llama4_scout_17b_16e<br/>llama4_maverick_17b_128e"]
        other_builders["gemma2_9b<br/>mistral_7b<br/>phi4_14b<br/>qwen3_8b"]
    end
    
    recipes --> config
    recipes --> models
    recipes --> training
    recipes --> datasets
    
    models --> modules
    llama_builders --> transformer
    llama_builders --> peft
    llama4_builders --> fusion
    other_builders --> transformer
    
    transformer --> layers
    layers --> attention
    attention --> kvcache
    
    training --> checkpointers
    training --> loggers
    training --> distributed
```

Sources: [torchtune/modules/__init__.py:7-66](), [docs/source/api_ref_models.rst:32-41](), [docs/source/api_ref_modules.rst:10-29]()

### Recipe to API Component Flow

Recipes act as the glue code, orchestrating the interaction between models, datasets, and distributed infrastructure.

```mermaid
graph LR
    subgraph "Recipe Initialization"
        recipe_class["Recipe Class<br/>(e.g. LoRAFinetuneRecipeDistributed)"]
        config_parse["@config.parse decorator"]
        setup_method["setup() method"]
    end
    
    subgraph "Component Instantiation"
        model_builder["Model Builder<br/>(e.g. lora_llama3_8b)"]
        checkpointer["Checkpointer<br/>(e.g. FullModelHFCheckpointer)"]
        optimizer["Optimizer<br/>(e.g. AdamW)"]
        dataset["Dataset<br/>(e.g. chat_dataset)"]
    end
    
    subgraph "Core Components"
        transformer["TransformerDecoder"]
        lora_modules["LoRALinear modules"]
        parallel["ParallelDims<br/>shard_model"]
    end
    
    subgraph "Training Loop"
        forward["model.forward()"]
        backward["loss.backward()"]
        checkpoint_save["checkpointer.save_checkpoint()"]
        log_metrics["metric_logger.log()"]
    end
    
    config_parse --> recipe_class
    recipe_class --> setup_method
    setup_method --> model_builder
    setup_method --> checkpointer
    setup_method --> optimizer
    setup_method --> dataset
    
    model_builder --> transformer
    model_builder --> lora_modules
    setup_method --> parallel
    
    recipe_class --> forward
    forward --> backward
    backward --> checkpoint_save
    backward --> log_metrics
```

Sources: [torchtune/_recipe_registry.py:24-43](), [torchtune/modules/embedding_utils.py:25-54]()

## API Categories Overview

### Recipe APIs (Page 12.1)

Recipe APIs define the training workflow orchestration. Each recipe class implements the complete training lifecycle including setup, training loop, checkpointing, and cleanup. Recent additions include support for **Llama4** and **Qwen3** architectures.

**Key Classes:**
- `FullFinetuneRecipeDistributed` - Full parameter fine-tuning with FSDP.
- `LoRAFinetuneRecipeDistributed` - LoRA fine-tuning with FSDP.
- `GRPOFullFinetuneRecipeDistributed` - Group Relative Policy Optimization for RL.
- `QATRecipeDistributed` - Quantization-aware training.
- `KDRecipeSingleDevice` - Knowledge distillation on a single GPU.

See [Recipe APIs](#12.1) for detailed documentation.

Sources: [torchtune/_recipe_registry.py:132-178](), [README.md:13-20]()

### Model APIs (Page 12.2)

Model APIs provide pre-built model architectures and their constituent components. This includes transformer decoders, attention mechanisms, and model builders for popular LLM families including Llama 3.3, Llama 4 (Scout/Maverick), and Qwen 2.5/3.

**Key Components:**
- `TransformerDecoder`: Main decoder architecture with token embeddings, layer stack, and output projection [torchtune/modules/transformer.py:32]().
- `MultiHeadAttention`: Multi-head attention with support for MHA, GQA, and MQA [torchtune/modules/attention.py:14]().
- `KVCache`: Key-value cache for efficient autoregressive inference [torchtune/modules/kv_cache.py:19]().
- `EarlyFusionModel`: Base class for multimodal fusion [torchtune/modules/model_fusion.py]().
- `VisionTransformer`: Encoder for vision-language tasks [torchtune/modules/vision_transformer.py:35]().

See [Model APIs](#12.2) for detailed documentation.

Sources: [docs/source/api_ref_models.rst:42-62](), [torchtune/modules/__init__.py:39-66]()

### PEFT APIs (Page 12.3)

PEFT (Parameter-Efficient Fine-Tuning) APIs implement memory-efficient fine-tuning techniques that freeze base model weights and train small adapter modules.

**Key Classes:**
- `LoRALinear`: LoRA-augmented linear layer with low-rank adapters [torchtune/modules/peft.py]().
- `DoRALinear`: Weight-decomposed LoRA variant [torchtune/modules/peft.py]().
- `FrozenNF4Linear`: Linear layer using 4-bit NormalFloat for QLoRA [torchtune/modules/low_precision.py:22]().
- `AdapterModule`: Base class for all adapter-based modules.

See [PEFT APIs](#12.3) for detailed documentation.

Sources: [docs/source/api_ref_modules.rst:81-96](), [torchtune/modules/__init__.py:22-22]()

### Checkpointing APIs (Page 12.4)

Checkpointing APIs handle model state persistence, format conversion, and checkpoint loading/saving across different formats (HuggingFace, Meta, TorchTune).

**Key Classes:**
- `FullModelHFCheckpointer`: Load/save HuggingFace safetensors format.
- `FullModelMetaCheckpointer`: Load/save Meta .pth format.
- `DistributedCheckpointer`: Distributed checkpointing using PyTorch DCP.
- `CheckpointClient`: Orchestrates checkpoint operations.

See [Checkpointing APIs](#12.4) for detailed documentation.

Sources: [README.md:142-152](), [torchtune/training/]()

### Distributed Training APIs (Page 12.5)

Distributed Training APIs enable multi-GPU and multi-node training through parallelism strategies, model sharding, and distributed logging.

**Key Components:**
- `ParallelDims`: Configure data parallel, tensor parallel, and context parallel dimensions.
- `shard_model()`: Apply FSDP sharding to model layers.
- `MetricLoggerInterface`: Base interface for metric loggers (WandB, TensorBoard, MLFlow).
- `gather_cpu_state_dict()`: Collect sharded state dicts to rank 0 [tests/torchtune/modules/test_embedding_utils.py:24]().

See [Distributed Training APIs](#12.5) for detailed documentation.

Sources: [README.md:15-17](), [torchtune/training/]()

## API Usage Patterns

### Typical Import Patterns

```python
# Model builders
from torchtune.models.llama3_2 import llama3_2, lora_llama3_2

# Core modules
from torchtune.modules import TransformerDecoder, MultiHeadAttention, KVCache
from torchtune.modules.embedding_utils import resize_token_embeddings

# Training infrastructure
from torchtune.training import FullModelHFCheckpointer
from torchtune.training.distributed import ParallelDims
```

### Component Instantiation via Config

All components can be instantiated via the configuration system using the `_component_` field. The `config.instantiate()` function converts these configurations into Python objects at runtime.

Sources: [torchtune/modules/embedding_utils.py:25-48](), [torchtune/modules/early_exit_loss.py:67-95]()

## Cross-Reference to Detailed API Documentation

For detailed class signatures, method documentation, and parameter descriptions, see the sub-pages:

- **[Recipe APIs](#12.1)** — All recipe class documentation.
- **[Model APIs](#12.2)** — TransformerDecoder, MultiHeadAttention, KVCache, and model builders.
- **[PEFT APIs](#12.3)** — LoRALinear, QATLoRALinear, adapter utilities.
- **[Checkpointing APIs](#12.4)** — All checkpointer classes and checkpoint utilities.
- **[Distributed Training APIs](#12.5)** — ParallelDims, FSDP utilities, metric loggers.

Sources: [docs/source/api_ref_models.rst:1-10](), [docs/source/api_ref_modules.rst:1-10]()

---

