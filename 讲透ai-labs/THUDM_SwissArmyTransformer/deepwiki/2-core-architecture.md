<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGE_LOG.md](CHANGE_LOG.md)
- [README.md](README.md)
- [sat/__init__.py](sat/__init__.py)
- [sat/arguments.py](sat/arguments.py)
- [sat/helpers.py](sat/helpers.py)
- [sat/model/base_model.py](sat/model/base_model.py)
- [sat/model/finetune/lora2.py](sat/model/finetune/lora2.py)
- [sat/model/transformer.py](sat/model/transformer.py)
- [sat/training/deepspeed_training.py](sat/training/deepspeed_training.py)
- [sat/training/model_io.py](sat/training/model_io.py)
- [sat/training/utils.py](sat/training/utils.py)
- [sat/transformer_defaults.py](sat/transformer_defaults.py)
- [setup.py](setup.py)

</details>



This document explains the foundational architecture of SwissArmyTransformer (SAT), focusing on the core components and their relationships. SAT is designed as a flexible framework for building various transformer models with a unified architecture but customizable behaviors. For training-specific aspects, see [Training System](#3), and for model implementations see [Model Implementations](#5).

## Overview

SwissArmyTransformer is built around the concept of a modular transformer architecture with a mixin system that allows for customization and extension. The core architecture consists of a `BaseModel` class, a mixin system, and a transformer implementation.

```mermaid
graph TD
    subgraph "Core Architecture"
        BaseModel["BaseModel"] --> Transformer["BaseTransformer"]
        BaseModel --> MixinSystem["Mixin System"]
        MixinSystem --> HookSystem["Hook System"]
        
        BaseModel --> ModelIO["Model Loading/Saving"]
        BaseModel --> AutoModel["AutoModel"]
        
        Transformer --> Layers["Transformer Layers"]
        Layers --> SelfAttention["SelfAttention"]
        Layers --> CrossAttention["CrossAttention"]
        Layers --> MLP["MLP"]
        
        Transformer --> Embeddings["Embeddings"]
        Embeddings --> WordEmb["Word Embeddings"]
        Embeddings --> PosEmb["Position Embeddings"]
    end

    subgraph "Model Extensions"
        MixinSystem --> CustomMixins["Custom Mixins"]
        CustomMixins --> PrefixTuning["PrefixTuningMixin"]
        CustomMixins --> LoraMixin["LoraMixin"]
        CustomMixins --> CachedAutoregressive["CachedAutoregressiveMixin"]
    end
```

Sources: [sat/model/base_model.py:79-140](sat/model/base_model.py), [sat/model/transformer.py:34-113](sat/model/transformer.py)

## BaseModel & Mixin System

The core of SAT is the `BaseModel` class, which serves as the foundation for all transformer models in the framework. It manages a collection of "mixins" that can modify or extend the model's behavior.

### BaseModel

`BaseModel` is the primary class responsible for:
- Managing transformer configuration
- Handling the mixin system
- Providing model instantiation and loading utilities
- Managing the hook system that enables extension points

```mermaid
classDiagram
    class BaseModel {
        +transformer: BaseTransformer
        +mixins: ModuleDict
        +hooks: dict
        +__init__(args, transformer=None)
        +add_mixin(name, mixin, reinit=False)
        +del_mixin(name)
        +get_mixin(name)
        +forward(*args, **kwargs)
        +collect_hooks_()
        +from_pretrained(name, args)
    }
    
    class BaseMixin {
        +non_conflict: decorator
        +replacable: decorator
        +__init__()
        +reinit(parent_model)
    }
    
    BaseModel "1" *-- "0..*" BaseMixin: contains
```

Sources: [sat/model/base_model.py:79-140](sat/model/base_model.py), [sat/model/base_model.py:48-77](sat/model/base_model.py)

### The Mixin System

The mixin system is a key innovation in SAT that allows for modular, composable model extensions. Each mixin can:

1. Add new parameters and behaviors to a model
2. Override or extend specific functions through the hook system
3. Be added or removed dynamically

Mixins are organized in a `ModuleDict` called `mixins` within the `BaseModel`. Each mixin is a subclass of `BaseMixin` and can define hook functions to modify model behavior.

```python
# Example from README.md
model = SomeModel(args)
model.add_mixin('prefix-tuning', PrefixTuningMixin(args.num_layers, args.hidden_size // args.num_attention_heads, args.num_attention_heads, args.prefix_len))
```

Sources: [sat/model/base_model.py:48-77](sat/model/base_model.py), [sat/model/base_model.py:111-124](sat/model/base_model.py)

### Hook System

The hook system is the mechanism that allows mixins to modify the behavior of the transformer. Hooks are named functions that override default behaviors:

- **Default Hooks**: Provided by `HOOKS_DEFAULT` in `transformer_defaults.py`
- **Replacable Hooks**: Can be completely replaced by a mixin
- **Non-conflict Hooks**: Can augment existing functionality without replacing it

```mermaid
flowchart TD
    subgraph "Hook Resolution"
        start["model.forward() called"] --> collectHooks["collect_hooks_()"]
        collectHooks --> checkModel["Check if hook exists in model"]
        checkModel -->|"Yes"| useModelHook["Use model's hook implementation"]
        checkModel -->|"No"| checkMixins["Check hooks in mixins"]
        
        checkMixins -->|"Has non_conflict hook"| augmentHook["Augment existing hook\n(preserves original behavior)"]
        checkMixins -->|"Has replacable hook"| replaceHook["Replace existing hook"]
        checkMixins -->|"No hooks found"| useDefault["Use default hook from\nHOOKS_DEFAULT"]
        
        useModelHook --> applyHook["Apply hook during forward pass"]
        augmentHook --> applyHook
        replaceHook --> applyHook
        useDefault --> applyHook
    end
```

The hook collection is performed in the `collect_hooks_` method:

```python
# Simplified from BaseModel.collect_hooks_
def collect_hooks_(self):
    hooks = {}
    # Check hooks in model
    for name in HOOKS_DEFAULT.keys():
        if hasattr(self, name):
            hooks[name] = getattr(self, name)
    
    # Check hooks in mixins
    for mixin_name, mixin in self.mixins.items():
        if hasattr(mixin, name):
            # Apply non_conflict or replacable logic
            # ...
            hooks[name] = getattr(mixin, name)
    
    self.hooks = hooks
    return hooks
```

Sources: [sat/model/base_model.py:140-176](sat/model/base_model.py), [sat/transformer_defaults.py:296-306](sat/transformer_defaults.py)

## Transformer Architecture

The core transformer architecture is implemented in `BaseTransformer`, which follows a modular design with configurable components.

### BaseTransformer Structure

```mermaid
graph TD
    subgraph "BaseTransformer Structure"
        BT["BaseTransformer"] --> Emb["Embeddings"]
        Emb --> WE["Word Embeddings\n(VocabParallelEmbedding)"]
        Emb --> PE["Position Embeddings"]
        
        BT --> TransLayers["Transformer Layers"]
        TransLayers --> Layer["TransformerLayer"]
        
        Layer --> InputLN["Input LayerNorm"]
        Layer --> Attn["Self Attention"]
        Layer --> PostLN["Post Attention LayerNorm"]
        Layer --> MLP["MLP Block"]
        
        Attn --> QKV["Query-Key-Value\n(ColumnParallelLinear)"]
        Attn --> AttnOut["Attention Output\n(RowParallelLinear)"]
        
        MLP --> FFUp["Feed Forward Up\n(ColumnParallelLinear)"]
        MLP --> FFDown["Feed Forward Down\n(RowParallelLinear)"]
        
        BT --> FinalLN["Final LayerNorm"]
    end
```

The transformer architecture supports multiple configurations:

- Different layer normalization orders (pre, post, sandwich)
- Decoder with cross-attention layers
- Model parallelism for distributed training
- Configurable attention mechanisms (including multi-query attention)
- Customizable MLP activations and sizes

Sources: [sat/model/transformer.py:313-394](sat/model/transformer.py), [sat/transformer_defaults.py:226-293](sat/transformer_defaults.py)

### Layer Components

The transformer layer consists of key components:

1. **Self-Attention**: Implements multi-head attention with optional rotary embeddings
2. **Cross-Attention**: Optional component for decoder-style transformers
3. **MLP**: Feed-forward network with customizable activation functions, optionally gated
4. **LayerNorm**: Applied in different positions based on configuration

Attention implementation includes model-parallel optimizations through `ColumnParallelLinear` and `RowParallelLinear`.

Sources: [sat/model/transformer.py:34-113](sat/model/transformer.py), [sat/model/transformer.py:201-311](sat/model/transformer.py)

## Model Instantiation and Loading

SAT provides a flexible system for creating and loading models.

### Model Creation

Models are instantiated through the `get_model` function, which:
1. Creates an instance of the specified model class
2. Configures the model based on provided arguments
3. Initializes model parameters
4. Handles model parallelism setup

For efficiency with large models, SAT supports:
- Zero-stage optimizations (DeepSpeed)
- Various precision options (fp16/bf16)
- GPU-based initialization

```mermaid
flowchart TD
    subgraph "Model Creation Flow"
        start["get_model(args, model_cls)"] --> checkZero3["Check if ZeRO-3 enabled"]
        
        checkZero3 -->|"Yes"| initZero3["Initialize with deepspeed.zero.Init()"]
        checkZero3 -->|"No"| normalInit["Normal initialization"]
        
        initZero3 --> createModel["Create model instance\nmodel_cls(args)"]
        normalInit --> createModel
        
        createModel --> setPrecision["Set precision (fp16/bf16)"]
        setPrecision --> moveDevice["Move to device (CPU/GPU)"]
        moveDevice --> returnModel["Return model"]
    end
```

Sources: [sat/model/base_model.py:396-439](sat/model/base_model.py)

### Model Loading

Models can be loaded from pretrained checkpoints using:
- `BaseModel.from_pretrained`: Load a specific model class with pretrained weights
- `AutoModel.from_pretrained`: Automatically select the appropriate model class

The loading process involves:
1. Finding or downloading the checkpoint
2. Loading model configuration from `model_config.json`
3. Creating the model structure
4. Loading model weights from the checkpoint
5. Handling model parallelism if necessary

Sources: [sat/model/base_model.py:186-269](sat/model/base_model.py), [sat/training/model_io.py:260-355](sat/training/model_io.py)

## Model Parallelism

SAT implements tensor model parallelism to distribute large models across multiple GPUs.

```mermaid
graph TD
    subgraph "Model Parallelism Architecture"
        MP["Model Parallelism"] --> TP["Tensor Parallelism"]
        TP --> CPL["ColumnParallelLinear"]
        TP --> RPL["RowParallelLinear"]
        TP --> VPE["VocabParallelEmbedding"]
        
        CPL --> Input["Input Split Across Devices"]
        RPL --> Output["Output Gathered Across Devices"]
        VPE --> VocabSplit["Vocabulary Split Across Devices"]
        
        MP --> Ops["Parallel Operations"]
        Ops --> Gather["gather_from_model_parallel_region"]
        Ops --> Scatter["scatter_to_model_parallel_region"]
        Ops --> Reduce["reduce_from_model_parallel_region"]
    end
```

Key model parallelism components:
- `VocabParallelEmbedding`: Splits embedding table across devices
- `ColumnParallelLinear`: Splits weights along output dimension
- `RowParallelLinear`: Splits weights along input dimension
- Communication primitives for synchronizing across devices

This approach allows SAT to train and deploy very large models (billions of parameters) efficiently across multiple GPUs.

Sources: [sat/model/transformer.py:201-311](sat/model/transformer.py), [sat/arguments.py:504-558](sat/arguments.py)

## Model Class Hierarchy

The model class hierarchy in SAT enables a flexible and extensible framework:

```mermaid
classDiagram
    class BaseModel {
        +transformer: BaseTransformer
        +mixins: ModuleDict
        +hooks: dict
    }
    
    class BaseMixin {
        +non_conflict: decorator
        +replacable: decorator
    }
    
    class BaseTransformer {
        +word_embeddings
        +position_embeddings
        +layers: List[BaseTransformerLayer]
        +final_layernorm
    }
    
    class SelfAttention {
        +query_key_value
        +dense
    }
    
    class CrossAttention {
        +query
        +key_value
        +dense
    }
    
    class MLP {
        +dense_h_to_4h
        +dense_4h_to_h
    }
    
    class BaseTransformerLayer {
        +attention: SelfAttention
        +cross_attention: CrossAttention
        +mlp: MLP
    }
    
    BaseModel *-- BaseTransformer
    BaseModel o-- BaseMixin
    BaseTransformer *-- BaseTransformerLayer
    BaseTransformerLayer *-- SelfAttention
    BaseTransformerLayer *-- CrossAttention
    BaseTransformerLayer *-- MLP
```

Sources: [sat/model/base_model.py:79-140](sat/model/base_model.py), [sat/model/transformer.py:313-394](sat/model/transformer.py)

## Default Hooks System

SAT uses a comprehensive hook system defined in `transformer_defaults.py` to standardize model behavior while allowing for customization. Key default hooks include:

| Hook Name | Purpose |
|-----------|---------|
| `attention_fn` | Implements attention calculation |
| `attention_forward` | Processes attention inputs and outputs |
| `cross_attention_forward` | Implements cross-attention |
| `mlp_forward` | Implements MLP forward pass |
| `word_embedding_forward` | Processes word embeddings |
| `position_embedding_forward` | Processes position embeddings |
| `layer_forward` | Implements a full transformer layer |
| `final_forward` | Produces final logits |

These hooks provide the default implementation for each operation, which can be overridden or extended by mixins to create custom behaviors without modifying the core architecture.

Sources: [sat/transformer_defaults.py:296-306](sat/transformer_defaults.py), [sat/transformer_defaults.py:19-293](sat/transformer_defaults.py)

## Summary

The core architecture of SwissArmyTransformer provides:

1. A unified transformer implementation (`BaseTransformer`)
2. A flexible extension system through `BaseMixin` and the hook mechanism
3. Comprehensive support for model parallelism for large scale models
4. A standardized but customizable interface through the default hooks system
5. Efficient model loading and management capabilities

This design allows for rapid development of new transformer variants while maintaining high performance and scalability.

Sources: [sat/model/base_model.py](sat/model/base_model.py), [sat/model/transformer.py](sat/model/transformer.py), [sat/transformer_defaults.py](sat/transformer_defaults.py)

---

