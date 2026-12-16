# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGE_LOG.md](CHANGE_LOG.md)
- [README.md](README.md)
- [sat/__init__.py](sat/__init__.py)
- [setup.py](setup.py)

</details>



## Introduction to SwissArmyTransformer

SwissArmyTransformer (SAT) is a flexible and powerful library designed for developing custom Transformer variants. The framework is named after the "swiss army knife", emphasizing its versatility in supporting multiple model architectures with a shared backbone. SAT provides a modular approach to transformer models, enabling efficient development, training, and fine-tuning of large-scale models (100M~20B parameters).

SAT's primary goal is to make fine-tuning transformer models easy and efficient, as stated in its description: "A transformer-based framework with finetuning as the first class citizen" [setup.py:20]().

For detailed information about specific components, refer to:
- Core Architecture [#2](#2)
- Training System [#3](#3)
- Text Generation System [#4](#4)
- Model Implementations [#5](#5)

Sources: [README.md:2-6](), [setup.py:18-20]()

## Core Design Philosophy

The SwissArmyTransformer framework is built on three fundamental principles:

1. **Unified Backbone**: All model architectures (BERT, GPT, T5, GLM, CogView, ViT, etc.) share the same core code, reducing redundancy and enabling innovations to benefit all models simultaneously.

2. **Modular Extension via Mixins**: Models are customized through lightweight mixins, allowing focused implementation of only the differentiating components without modifying the base architecture.

3. **Training Optimization**: Integration with DeepSpeed and model parallelism techniques facilitates efficient training of large models across multiple GPUs and nodes.

Sources: [README.md:4-6](), [README.md:13-77]()

## Framework Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Components"
        BaseModel["BaseModel"] --> BaseMixin["BaseMixin System"]
        BaseModel --> ModelIO["Model Loading/Saving"]
        BaseModel --> ModelParallel["Model Parallelism"]
        
        AutoModel["AutoModel"] --> ModelIO
        TrainingPipeline["training_main"] --> DeepSpeed["DeepSpeed Integration"]
        TrainingPipeline --> DataLoading["Data Loading Pipeline"]
    end
    
    subgraph "Model Extensions"
        BaseMixin --> RotaryMixin["RotaryEmbedding Mixin"]
        BaseMixin --> MLPHeadMixin["Classification Head"]
        BaseMixin --> PrefixTuningMixin["Prefix Tuning"]
        BaseMixin --> AdapterMixin["Adapter Layers"]
        BaseMixin --> LoraMixin["LoRA Fine-tuning"]
        BaseMixin --> CachedAutoMixin["Cached Autoregressive"]
    end
    
    subgraph "Model Implementations"
        BaseModel --> ChatGLM["ChatGLM/ChatGLM2"]
        BaseModel --> BERT["BERT"]
        BaseModel --> ViT["Vision Transformer"]
        BaseModel --> LLaMA["LLaMA"]
        BaseModel --> T5["T5"]
        BaseModel --> RoBERTa["RoBERTa"]
    end
    
    subgraph "Utilities"
        ModelIO --> ModelRegistry["MODEL_URLS Registry"]
        ParamConversion["Parameter Transformation"]
        ResourceDownload["Resource Download"]
        
        ModelRegistry --> ResourceDownload
        BaseModel --> ParamConversion
    end
```

The SwissArmyTransformer architecture centers around the `BaseModel` class, which provides the foundation for all transformer implementations. The framework can be divided into several key components:

1. **Core Components**: 
   - `BaseModel`: The central class that implements the transformer architecture
   - Mixin system: Allows extending model functionality without modifying the base code
   - Model I/O: Handles loading and saving model checkpoints
   - Model parallelism: Enables distributed training across multiple GPUs

2. **Training Pipeline**:
   - DeepSpeed integration for efficient distributed training
   - Data loading pipeline supporting multiple dataset formats
   - Optimizer and learning rate scheduling

3. **Model Implementations**:
   - Various model architectures built on top of the BaseModel
   - Each implementation focuses only on the differences from the standard transformer

4. **Utilities**:
   - Model registry for managing and downloading pretrained models
   - Parameter conversion utilities for compatibility with other frameworks

Sources: [README.md:81-101](), [README.md:142-161](), [sat/__init__.py:1-13]()

## Modular Design with Mixins

```mermaid
graph TD
    subgraph "Model Customization Flow"
        BaseTransformer["BaseModel"] -->|"add_mixin('prefix-tuning', ...)"| CustomModel1["Model with Prefix Tuning"]
        BaseTransformer -->|"add_mixin('classification_head', ...)"| CustomModel2["Classification Model"]
        BaseTransformer -->|"add_mixin('auto-regressive', ...)"| CustomModel3["Autoregressive Model"]
        
        CustomModel1 --> CustomModel4["Multi-Feature Model"]
        CustomModel2 --> CustomModel4
    end
    
    subgraph "Mixin Hook System"
        BaseMixin["BaseMixin"] --> |"Define Hook Methods"| CustomMixin["Custom Mixin"]
        CustomMixin --> |"Forward Passes"| HookPoints["Hook Points:
        - attention_fn
        - position_embedding_forward
        - word_embedding_forward
        - mlp_forward
        - etc."]
    end
```

One of SAT's core innovations is its mixin system, which allows for modular model customization:

1. **BaseMixin**: The foundation for all mixins, allowing developers to define hook methods that replace default transformer functionality.

2. **Model Extension**: The `add_mixin()` method allows attaching new capabilities to any model:
   ```python
   model.add_mixin('classification_head', MLPHeadMixin(args.hidden_size, 2048, 1))
   model.add_mixin('prefix-tuning', PrefixTuningMixin(...))
   ```

3. **Common Mixins**:
   - **PrefixTuningMixin**: Implements prefix-tuning for efficient fine-tuning
   - **MLPHeadMixin**: Adds classification capabilities
   - **CachedAutoregressiveMixin**: Optimizes autoregressive generation
   - **RotaryEmbeddingMixin**: Implements rotary position embeddings
   - **LoraMixin/AdapterMixin**: Implements parameter-efficient fine-tuning methods

This design allows developers to focus only on the specific component they want to modify or extend, while reusing the rest of the transformer architecture.

Sources: [README.md:14-38](), [README.md:146-161]()

## Training and Inference Capabilities

SAT provides comprehensive support for both training and inference:

### Training Pipeline

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["training_main"] --> B["get_args"]
        A --> C["initialize_distributed"]
        A --> D["get_model"]
        D --> D1["BaseModel/AutoModel"]
        D --> D2["load_checkpoint"]
        A --> E["make_loaders"]
        E --> E1["create_dataset_function"]
        A --> F["train"]
        F --> F1["forward_step"]
        F --> F2["backward_step"]
        F --> F3["optimizer.step"]
        A --> G["evaluate"]
        A --> H["save_checkpoint"]
    end
    
    subgraph "User Defined Components"
        UserModel["Model Definition"] --> D1
        UserForward["forward_step_function"] --> F1
        UserDataset["create_dataset_function"] --> E1
    end
    
    subgraph "DeepSpeed Integration"
        DS["DeepSpeed"] --> F
        DS --> F2
        DS --> F3
    end
```

The training system is designed to simplify the development of training pipelines:

1. **One-Line Training**: The `training_main()` function handles the entire training process with minimal user code.
2. **User-Defined Components**: Users only need to define:
   - A model (or use `AutoModel.from_pretrained()`)
   - A `forward_step_function` that computes loss
   - A `create_dataset_function` that provides data
3. **Distributed Training**: Automatic support for multi-GPU and multi-node training
4. **DeepSpeed Integration**: Efficient large-scale training with ZeRO optimization

### Inference and Generation

The framework provides optimized inference capabilities, particularly for autoregressive generation:

1. **CachedAutoregressiveMixin**: Optimizes inference by caching previous key-value pairs
2. **Sampling Strategies**: Various text generation methods including:
   - Beam Search
   - Top-K/Top-P Sampling
   - Repetition penalty
3. **Memory Efficiency**: Optimizations for handling large models during inference

Sources: [README.md:119-142](), [CHANGE_LOG.md:129-131]()

## Supported Models and Applications

SAT supports a wide range of transformer architectures and applications:

### Model Implementations

1. **Language Models**:
   - ChatGLM/ChatGLM2/GLM4V
   - LLaMA
   - BERT and RoBERTa
   - T5

2. **Vision Models**:
   - Vision Transformer (ViT)
   - EVA
   - CLIP

3. **Multimodal Models**:
   - CogView
   - CogVideo

### Applications

SAT has been successfully used for various applications:

1. **Chatbots and Conversational AI**: Using models like ChatGLM
2. **Image Generation and Understanding**: Using ViT and related architectures
3. **Text Classification**: Using BERT, RoBERTa, etc.
4. **Parameter-Efficient Fine-tuning**: Using LoRA, Adapter layers, Prefix tuning

Sources: [README.md:72-76](), [CHANGE_LOG.md:122-127]()

## Getting Started

The simplest way to use SAT for inference:

```python
from sat import get_args, get_tokenizer, AutoModel

# Parse args, initialize the environment
args = get_args() 

# Automatically download and load model
model, args = AutoModel.from_pretrained('bert-base-uncased', args) 

# Get the tokenizer according to args.tokenizer_type
tokenizer = get_tokenizer(args) 

# Use the model
```

To run this code:
```bash
SAT_HOME=/path/to/download python your_script.py --mode inference
```

For fine-tuning, you can modify the model with mixins and use the training_main function:

```python
from sat import get_args, get_tokenizer, AutoModel, training_main
from sat.model.mixins import MLPHeadMixin

# Define dataset and forward functions
def create_dataset_function(path, args):
    # Create and return your dataset
    pass

def forward_step(data_iterator, model, args, timers):
    inputs = next(data_iterator)
    loss, *others = model(inputs)
    return loss
    
# Initialize and modify the model
args = get_args() 
model, args = AutoModel.from_pretrained('bert-base-uncased', args) 
model.add_mixin('classification_head', MLPHeadMixin(args.hidden_size, 2048, 1))

# Start training
training_main(args, 
    model_cls=model, 
    forward_step_function=forward_step,
    create_dataset_function=create_dataset_function
)
```

Sources: [README.md:81-142]()

## Version History

SAT has evolved significantly since its initial release. The current version is 0.4.12 [setup.py:19](), with major developments including:

- Better model parallelism support
- Integration with PyTorch 2.0's attention mechanisms
- Support for efficient quantization
- Addition of new model architectures (ChatGLM2, LLaMA)
- Enhanced parameter-efficient fine-tuning methods (QLoRA, LoRA)
- Memory-efficient attention with xFormers

For detailed changelog, see the CHANGE_LOG.md file.

Sources: [setup.py:19](), [CHANGE_LOG.md:121-155](), [sat/__init__.py:13]()

---

# Page: Core Architecture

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

# Page: Model Parallelism

# Model Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/llama/split_model.py](examples/llama/split_model.py)
- [sat/model/official/bert_model.py](sat/model/official/bert_model.py)
- [sat/model/registry.py](sat/model/registry.py)
- [sat/mpu/__init__.py](sat/mpu/__init__.py)
- [sat/mpu/layers.py](sat/mpu/layers.py)
- [sat/mpu/operation.py](sat/mpu/operation.py)
- [sat/resources/download.py](sat/resources/download.py)
- [tests/test_model_parallel.py](tests/test_model_parallel.py)

</details>



The Model Parallelism system in SwissArmyTransformer (SAT) enables training and inference for large models across multiple GPUs by partitioning model parameters. Unlike data parallelism which replicates the entire model across devices, model parallelism splits parameters across devices, allowing models too large to fit on a single GPU to be efficiently processed.

This page explains the architecture and implementation of model parallelism in SAT. For information about distributed training with these partitioned models, see [Training System](#3).

## Architecture Overview

SAT implements tensor model parallelism that partitions model parameters and their computations across multiple GPUs with specialized parallel layers and communication operations.

```mermaid
graph TD
    subgraph "Model Parallelism System"
        A["initialize_model_parallel"] --> B["Process Groups"]
        B --> C["Model Parallel Ranks"]
        
        A --> D["Parallel Layers"]
        D --> E["VocabParallelEmbedding"]
        D --> F["ColumnParallelLinear"]
        D --> G["RowParallelLinear"]
        
        A --> H["Communication Ops"]
        H --> I["scatter_to_model_parallel_region"]
        H --> J["gather_from_model_parallel_region"]
        H --> K["reduce_from_model_parallel_region"]
        H --> L["copy_to_model_parallel_region"]
        
        M["Model Operations"] --> N["mp_split_model"]
        N --> O["mp_split_model_rank0"]
        N --> P["mp_split_model_receive"]
    end
```

Sources: [sat/mpu/__init__.py:17-54](), [sat/mpu/layers.py:33-34](), [sat/mpu/operation.py:26-125]()

## Model Parallel Initialization

The model parallelism system is initialized with the `initialize_model_parallel` function, which sets up process groups and assigns ranks. Each process receives two key ranks:

- **Model Parallel Rank**: Determines which portion of model parameters this process handles (0 to model_parallel_size-1)
- **Data Parallel Rank**: Used when combining with data parallelism (0 to world_size/model_parallel_size-1)

```mermaid
graph TD
    subgraph "Process Assignment (8 GPUs, mp_size=4)"
        subgraph "Data Parallel Group 0"
            A["GPU 0: mp_rank=0, dp_rank=0"] --- B["GPU 1: mp_rank=1, dp_rank=0"]
            B --- C["GPU 2: mp_rank=2, dp_rank=0"]
            C --- D["GPU 3: mp_rank=3, dp_rank=0"]
        end
        
        subgraph "Data Parallel Group 1"
            E["GPU 4: mp_rank=0, dp_rank=1"] --- F["GPU 5: mp_rank=1, dp_rank=1"]
            F --- G["GPU 6: mp_rank=2, dp_rank=1"]
            G --- H["GPU 7: mp_rank=3, dp_rank=1"]
        end
        
        A -.- E
        B -.- F
        C -.- G
        D -.- H
    end
```

Sources: [sat/mpu/__init__.py:22-32]()

## Parallel Layer Implementations

SAT implements three specialized parallel layers for distributing model computations:

### VocabParallelEmbedding

The `VocabParallelEmbedding` layer partitions the embedding table along the vocabulary dimension, with each GPU storing only a subset of the vocabulary's embedding vectors.

```mermaid
graph LR
    subgraph "Vocabulary Partitioning"
        A["Full Vocabulary (V tokens)"] --> B["GPU 0: Tokens 0 to V/4"]
        A --> C["GPU 1: Tokens V/4 to V/2"]
        A --> D["GPU 2: Tokens V/2 to 3V/4"]
        A --> E["GPU 3: Tokens 3V/4 to V"]
    end
```

During the forward pass:
1. Each GPU masks input tokens outside its vocabulary range
2. Each GPU processes only the tokens in its range
3. Results are reduced (summed) across all GPUs to get complete embeddings

This significantly reduces memory requirements for models with large vocabularies.

Sources: [sat/mpu/layers.py:70-169]()

### ColumnParallelLinear

The `ColumnParallelLinear` layer partitions the weight matrix along the output dimension (columns). If the full weight matrix is `[input_size, output_size]`, each GPU stores a slice of shape `[input_size, output_size/mp_size]`.

```mermaid
graph TD
    subgraph "Column Partitioning"
        A["Weight Matrix [I × O]"] --> B["GPU 0: [I × O/4]"]
        A --> C["GPU 1: [I × O/4]"]
        A --> D["GPU 2: [I × O/4]"]
        A --> E["GPU 3: [I × O/4]"]
    end
```

Key operations:
1. Input is copied to all GPUs using `copy_to_model_parallel_region`
2. Each GPU computes its portion of the output
3. Outputs can be gathered across GPUs or kept separate

This approach is effective for layers with large output dimensions, such as the intermediate layer in MLP blocks.

Sources: [sat/mpu/layers.py:171-360]()

### RowParallelLinear

The `RowParallelLinear` layer partitions the weight matrix along the input dimension (rows). If the full weight matrix is `[input_size, output_size]`, each GPU stores a slice of shape `[input_size/mp_size, output_size]`.

```mermaid
graph TD
    subgraph "Row Partitioning"
        A["Weight Matrix [I × O]"] --> B["GPU 0: [I/4 × O]"]
        A --> C["GPU 1: [I/4 × O]"]
        A --> D["GPU 2: [I/4 × O]"]
        A --> E["GPU 3: [I/4 × O]"]
    end
```

Key operations:
1. Input is scattered across GPUs using `scatter_to_model_parallel_region`
2. Each GPU computes using its portion of the weight matrix
3. Results are reduced (summed) across all GPUs
4. Bias is added to the final output

This approach works well for layers with large input dimensions, such as the output projection in MLP blocks.

Sources: [sat/mpu/layers.py:362-485]()

## Composing Parallel Layers

The parallel layers are designed to be composed together to form a fully parallelized model. Here's how they typically connect in a transformer block:

```mermaid
graph TD
    A["Input"] --> B["VocabParallelEmbedding"]
    B --> C["ColumnParallelLinear (QKV Projections)"]
    C --> D["Attention Computation"]
    D --> E["RowParallelLinear (Attention Output)"]
    E --> F["ColumnParallelLinear (MLP Intermediate)"]
    F --> G["RowParallelLinear (MLP Output)"]
    G --> H["Next Layer or Output"]
```

This composition pattern minimizes communication between GPUs while ensuring a balanced workload.

Sources: [sat/mpu/layers.py]()

## Communication Operations

Model parallelism requires efficient communication between GPUs. SAT implements four core communication operations:

| Operation | Purpose | Used By |
|-----------|---------|---------|
| `copy_to_model_parallel_region` | Copies same data to all GPUs | ColumnParallelLinear |
| `gather_from_model_parallel_region` | Collects and concatenates data from all GPUs | ColumnParallelLinear (optional) |
| `reduce_from_model_parallel_region` | Sums data across all GPUs | RowParallelLinear, VocabParallelEmbedding |
| `scatter_to_model_parallel_region` | Distributes data by splitting across GPUs | RowParallelLinear |

```mermaid
graph TD
    subgraph "Communication Primitives"
        A["Input Tensor"] --> B["copy_to_model_parallel_region"]
        B --> C["Same tensor on all GPUs"]
        
        D["Different tensors per GPU"] --> E["gather_from_model_parallel_region"]
        E --> F["Concatenated tensor"]
        
        G["Different tensors per GPU"] --> H["reduce_from_model_parallel_region"]
        H --> I["Reduced (summed) tensor"]
        
        J["Single tensor"] --> K["scatter_to_model_parallel_region"]
        K --> L["Split tensor across GPUs"]
    end
```

Sources: [sat/mpu/layers.py:30-33]()

## Model Splitting and Merging

SAT provides functions to split and merge models across GPUs:

### In-place Splitting

`mp_split_model` splits an existing model across GPUs in-place:

```mermaid
graph TD
    subgraph "mp_split_model Process"
        A["Loaded Model (on rank 0)"] --> B["destroy_model_parallel"]
        B --> C["initialize_model_parallel"]
        C --> D["Iterate through all layers"]
        D --> E["Call repartition() on parallel layers"]
        E --> F["Model distributed across GPUs"]
    end
```

This approach is memory-efficient for smaller models that can initially fit on a single GPU.

Sources: [sat/mpu/operation.py:26-41]()

### Large Model Loading

For very large models that don't fit on a single GPU, SAT provides two complementary functions:

- `mp_split_model_rank0`: Loads and partitions a model on rank 0, then sends each partition to the appropriate GPU
- `mp_split_model_receive`: Receives model partitions on non-rank-0 GPUs

```mermaid
graph LR
    subgraph "Rank 0"
        A["Full Model"] --> B["Partition Model"]
        B --> C["Send Partitions"]
    end
    
    subgraph "Other Ranks"
        D["mp_split_model_receive"] --> E["Receive Parameters"]
    end
    
    C --> E
```

This approach enables working with models too large to fit in the memory of any single GPU.

Sources: [sat/mpu/operation.py:46-91]()

## Example Usage

Here's an example of using model parallelism for a large language model:

```python
import torch
from sat import AutoModel
from transformers import LlamaTokenizer
from sat.model.mixins import CachedAutoregressiveMixin
from sat.generation.autoregressive_sampling import filling_sequence
from sat.generation.sampling_strategies import BaseStrategy

# Load model with model parallelism (model_parallel_size=2)
model, model_args = AutoModel.from_pretrained('llama', argparse.Namespace(
    fp16=True,
    skip_init=True,
    use_gpu_initialization=True
), url='local', overwrite_args={'model_parallel_size': 2})

# Add mixin for efficient generation
model.add_mixin('auto-regressive', CachedAutoregressiveMixin())

# Prepare input
tokenizer = LlamaTokenizer.from_pretrained('path/to/tokenizer')
prompt = "What is the capital of China?"
inputs = tokenizer([prompt], return_tensors="pt").to(model.parameters().__next__().device)['input_ids'][0]

# Create sequence with padding for generation
max_length = 256
seq = torch.cat([inputs, torch.tensor([-1]*(max_length-len(inputs)), device=inputs.device)], dim=0)

# Set up sampling strategy
strategy = BaseStrategy(temperature=0.8, top_p=0.95)

# Generate text (model parallelism is handled automatically)
output = filling_sequence(model, seq, batch_size=1, strategy=strategy)[0]

# Process output
response = tokenizer.decode(output[0])
```

Sources: [examples/llama/split_model.py:10-68]()

## Implementation Details

Each parallel layer in SAT implements several key methods for parameter management:

- **repartition**: Redistributes parameters in-place during model splitting
- **partition**: Creates new weight tensors for a specified model parallel size
- **merge**: Combines distributed parameters back into a single tensor

The implementation carefully handles edge cases like bias terms and stride patterns for attention heads.

| Parallel Layer | Parameter Storage | Forward Pass Communication |
|----------------|------------------|---------------------------|
| VocabParallelEmbedding | Each GPU stores a subset of vocabulary | Reduction across GPUs |
| ColumnParallelLinear | Each GPU stores a subset of output features | Input copied to all GPUs |
| RowParallelLinear | Each GPU stores a subset of input features | Output reduced across GPUs |

Sources: [sat/mpu/layers.py:40-485]()

The model parallelism system in SAT enables training and inference with models that would otherwise be too large to fit on a single GPU, making it possible to work with state-of-the-art large language models and other transformer-based architectures.

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eva2/README.md](examples/eva2/README.md)
- [examples/eva2/inference_eva2.py](examples/eva2/inference_eva2.py)
- [examples/eva2/transform_param.py](examples/eva2/transform_param.py)
- [examples/glm4v/blip2_img_processor.py](examples/glm4v/blip2_img_processor.py)
- [examples/glm4v/chat_sat.py](examples/glm4v/chat_sat.py)
- [examples/glm4v/chat_utils.py](examples/glm4v/chat_utils.py)
- [examples/glm4v/chatglm4_chat.py](examples/glm4v/chatglm4_chat.py)
- [examples/glm4v/cli_demo.py](examples/glm4v/cli_demo.py)
- [sat/model/official/__init__.py](sat/model/official/__init__.py)
- [sat/model/official/chatglm4_model.py](sat/model/official/chatglm4_model.py)
- [sat/model/official/glm4v_model.py](sat/model/official/glm4v_model.py)
- [sat/resources/urls.py](sat/resources/urls.py)

</details>



This document explains how SwissArmyTransformer (SAT) manages model resources, including how models are registered, downloaded, stored, and loaded. This system enables easy access to pre-trained models from various sources with minimal configuration.

## Overview

The Resource Management system in SAT provides a centralized mechanism for:

1. Registering model URLs in a central registry
2. Downloading model resources on demand
3. Storing downloaded models in a consistent location
4. Loading models through a unified interface

```mermaid
flowchart TD
    subgraph "Resource Management Flow"
        A["Model Name"] --> B["MODEL_URLS Registry"]
        B --> C["Resource Download"]
        C --> D["Local Storage"]
        D --> E["Model Loading"]
        E --> F["Initialized Model"]
    end

    subgraph "Related Components"
        G["from_pretrained()"]
        H["auto_create()"]
        I["SAT_HOME Environment"]
    end

    C -.-> H
    D -.-> I
    E -.-> G
```

Sources: [sat/resources/urls.py:1-52](), [examples/glm4v/cli_demo.py:27-31]()

## Model Registry

The core of the resource management system is a centralized registry of model URLs. This registry maps model identifiers to their download URLs, allowing SAT to locate and download model resources on demand.

The registry is implemented as a Python dictionary called `MODEL_URLS` in `sat/resources/urls.py`:

```mermaid
classDiagram
    class "MODEL_URLS Dictionary" {
        +String bert-base-uncased
        +String bert-large-uncased
        +String roberta-base
        +String chatglm-6b
        +String chatglm2-6b
        +String chatglm3-6b
        +String glm4v-9b-chat
        +String llama-7b
        +String llama-13b
        +String clip
        ...
    }
```

The `MODEL_URLS` dictionary contains URLs for various model types including:

- Language models (BERT, RoBERTa, LLaMA, etc.)
- Multimodal models (CLIP, ViT, etc.)
- Chat models (ChatGLM family)
- Vision models (EVA, YOLOS, etc.)

The URLs point to different sources, including:
- Cloud storage URLs (`https://cloud.tsinghua.edu.cn/...`)
- R2 storage URLs (`r2://...`)
- Other storage platforms (`https://lfs.aminer.cn/...`)

Sources: [sat/resources/urls.py:1-52]()

## Download Mechanism

When a model is requested but not found locally, SAT automatically downloads it using the `auto_create` function from the `sat.resources.download` module.

### Download Flow

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant M as "Model Loading Function"
    participant A as "auto_create()"
    participant R as "MODEL_URLS Registry"
    participant F as "Local File System"
    
    U->>M: from_pretrained("model-name")
    M->>F: Check if model exists locally
    
    alt Model doesn't exist locally
        M->>A: auto_create("model-name")
        A->>R: Look up URL in MODEL_URLS
        A->>F: Download model files
        A->>F: Extract if necessary
        A-->>M: Return local path
    else Model exists locally
        F-->>M: Return local path
    end
    
    M->>U: Return initialized model
```

The model download process is demonstrated in the GLM4V CLI demo:

```python
if os.path.exists(args.from_pretrained) and os.path.isdir(args.from_pretrained):
    model_path = args.from_pretrained
else:
    model_path = auto_create(args.from_pretrained, url='local')
```

This code checks if the specified model exists locally, and if not, it uses `auto_create` to download it. The `url='local'` parameter indicates that the URL should be determined from the local registry.

Sources: [examples/glm4v/cli_demo.py:27-31](), [examples/glm4v/chat_utils.py:47-67]()

## Storage Location

Downloaded models are stored in a consistent location determined by the `SAT_HOME` environment variable. If not explicitly set, SAT will typically default to a reasonable location (like `~/.sat` or similar).

```mermaid
flowchart LR
    subgraph "Storage Structure"
        A["SAT_HOME Environment Variable"] --> B["Base Storage Directory"]
        B --> C["Model Directory 1"]
        B --> D["Model Directory 2"]
        B --> E["Model Directory 3"]
        
        C --> C1["model_config.json"]
        C --> C2["mp_rank_xx/"]
        C --> C3["tokenizer/"]
        
        C2 --> C21["model_optim_rng.pt"]
    end
```

This structure can be seen in code references like:

```python
url = os.path.join(os.getenv("SAT_HOME"), 'eva-clip-4b-14-x-drop-last-layer')
```

Sources: [sat/model/official/glm4v_model.py:93-94]()

## Loading Models

SAT provides a unified interface for loading models through the `from_pretrained` class method available on model classes. This method handles:

1. Finding the model locally or downloading it if needed
2. Loading the model configuration
3. Initializing the model with the correct parameters
4. Loading the model weights

```mermaid
flowchart TD
    subgraph "Model Loading Process"
        A["from_pretrained(model_name, args)"] --> B["Find/Download Model"]
        B --> C["Load Configuration"]
        C --> D["Initialize Model Structure"]
        D --> E["Load Model Weights"]
        E --> F["Return Model and Args"]
    end
    
    subgraph "Supporting Components"
        G["Model-specific Args"]
        H["Distributed Settings"]
        I["Device Configuration"]
    end
    
    G --> C
    H --> D
    I --> E
```

The model loading process is consistent across different model types, as shown in these examples:

For EVA2 model:
```python
model, args = AutoModel.from_pretrained(model_type, args, layernorm_epsilon=1e-6)
```

For GLM4V model:
```python
model, model_args = GLM4VModel.from_pretrained(
    args.from_pretrained,
    args=argparse.Namespace(...),
    url='local',
    overwrite_args=overwrite_args
)
```

For ChatGLM model:
```python
model, model_args = GLM4VModel.from_pretrained('glm4v-9b-chat', args=argparse.Namespace(...))
```

Sources: [examples/eva2/inference_eva2.py:9](), [examples/glm4v/cli_demo.py:37-51](), [examples/glm4v/chat_sat.py:74-87]()

## Model Registry Entries

The following table shows a subset of the model entries available in the `MODEL_URLS` registry:

| Model ID | Type | Source URL |
|----------|------|------------|
| bert-base-uncased | Text | Cloud Tsinghua |
| bert-large-uncased | Text | Cloud Tsinghua |
| roberta-base | Text | Cloud Tsinghua |
| chatglm-6b | Chat | R2 Storage |
| chatglm2-6b | Chat | R2 Storage |
| chatglm3-6b | Chat | R2 Storage |
| glm4v-9b-chat | Multimodal | R2 Storage |
| llama-7b | Text | Cloud Tsinghua |
| llama-13b | Text | Cloud Tsinghua |
| clip | Multimodal | Cloud Tsinghua |
| eva02_L_pt_m38m_p14 | Vision | Cloud Tsinghua |
| vit-base-patch16-224-in21k | Vision | Cloud Tsinghua |

Sources: [sat/resources/urls.py:1-52]()

## Supported Model Types

SAT resource management supports a wide range of model types as shown by the imports in the official model module:

```mermaid
classDiagram
    direction TB
    BaseModel <|-- GLMModel
    BaseModel <|-- T5Model
    BaseModel <|-- ViTModel
    BaseModel <|-- BertModel
    BaseModel <|-- RobertaModel
    BaseModel <|-- MAE
    BaseModel <|-- DistillModel
    BaseModel <|-- GLM130B
    BaseModel <|-- CLIP
    BaseModel <|-- GPTNeoModel
    BaseModel <|-- DPRQuestionEncoder
    BaseModel <|-- DPRContextEncoder
    BaseModel <|-- DPRReader
    BaseModel <|-- GPT2Model
    BaseModel <|-- ChatGLMModel
    BaseModel <|-- EVA2Model
    BaseModel <|-- LLaMAModel
    BaseModel <|-- ChatGLM2Model
    BaseModel <|-- ChatGLM3Model
    BaseModel <|-- ChatGLM4Model
    BaseModel <|-- GLM4VModel
    BaseModel <|-- MixtralModel
    BaseModel <|-- EVA2CLIPModel
    
    class BaseModel {
        +from_pretrained()
    }
```

This wide range of supported model types demonstrates the flexibility of the SAT resource management system.

Sources: [sat/model/official/__init__.py:1-24]()

## URL Types and Hosting

The resource management system supports multiple URL types for different hosting providers:

1. **Cloud Tsinghua URLs**: `https://cloud.tsinghua.edu.cn/d/.../?p=%2F...&dl=1`
2. **R2 Storage URLs**: `r2://model-name`
3. **LFS Aminer URLs**: `https://lfs.aminer.cn/misc/...`

This variety of URL types allows SAT to interface with different storage providers while maintaining a consistent interface for users.

Sources: [sat/resources/urls.py:1-52]()

## Integration with Model Applications

The resource management system is tightly integrated with model applications. For example, in GLM4V chat applications, the resource management system works seamlessly to load models, process images, and generate responses.

```mermaid
flowchart LR
    subgraph "Resource Management Integration"
        A["CLI Demo/Chat Application"] --> B["Model Loading (from_pretrained)"]
        B --> C["Model Configuration"]
        C --> D["Tokenizer Loading"]
        D --> E["Image Processor"]
        E --> F["Chat Loop"]
    end
```

This integration allows applications to focus on their specific tasks while relying on the resource management system to handle model loading and configuration.

Sources: [examples/glm4v/cli_demo.py:9-158](), [examples/glm4v/chat_sat.py:1-100](), [examples/glm4v/chat_utils.py:1-151]()

## Conclusion

The resource management system in SwissArmyTransformer provides a comprehensive solution for model registration, downloading, storage, and loading. By centralizing these functions, SAT makes it easy for users to work with a wide variety of models without having to worry about the details of resource management.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cogview/scripts/large_scale_select.sh](examples/cogview/scripts/large_scale_select.sh)
- [examples/cogview/scripts/pretrain_multiple_nodes.sh](examples/cogview/scripts/pretrain_multiple_nodes.sh)
- [sat/arguments.py](sat/arguments.py)
- [sat/helpers.py](sat/helpers.py)
- [sat/model/base_model.py](sat/model/base_model.py)
- [sat/model/finetune/lora2.py](sat/model/finetune/lora2.py)
- [sat/model/transformer.py](sat/model/transformer.py)
- [sat/training/deepspeed_training.py](sat/training/deepspeed_training.py)
- [sat/training/model_io.py](sat/training/model_io.py)
- [sat/training/utils.py](sat/training/utils.py)
- [sat/transformer_defaults.py](sat/transformer_defaults.py)

</details>



This page documents the training system within the SwissArmyTransformer (SAT) framework. It covers the distributed training pipeline, integration with DeepSpeed, data loading and processing, optimizer configuration, and checkpoint management. For information about the core model architecture, see [Core Architecture](#2).

## Overview of the Training Pipeline

The training system in SAT is built around a centralized training pipeline that integrates with DeepSpeed for efficient distributed training. The system is designed to handle large language models and other transformer architectures with support for various optimization techniques.

```mermaid
flowchart TD
    subgraph "Training Pipeline Overview"
        A["training_main()"] --> B["Setup Environment"]
        B --> C["Data Setup"]
        C --> D["Model/Optimizer Setup"]
        D --> E["Training Loop"]
        E --> F["Checkpointing"]
        
        C --> |"make_loaders()"| C1["Training Data"]
        C --> |"make_loaders()"| C2["Validation Data"]
        C --> |"make_loaders()"| C3["Test Data"]
        
        E --> |"train()"| E1["Forward Step"]
        E --> |"train()"| E2["Backward Step"]
        E --> |"train()"| E3["Optimizer Step"]
        E --> |"train()"| E4["LR Scheduling"]
        
        E --> |"evaluate_and_print_results()"| G["Evaluation"]
    end
```

Sources: [sat/training/deepspeed_training.py:49-175](). [sat/data_utils/__init__.py]()

## Entry Point: `training_main`

The central entry point for the training system is the `training_main` function, which orchestrates the entire training process. It accepts various hooks that customize different aspects of training.

```mermaid
flowchart LR
    subgraph "training_main Function"
        A["training_main()"] --> B["Register hooks"]
        B --> C["Initialize timers"]
        C --> D["Setup experiment name"]
        D --> E["Create data loaders"]
        E --> F["Build model"]
        F --> G["Load checkpoint (if provided)"]
        G --> H["Initialize model hook"]
        
        H --> I["Setup model & optimizer"]
        I --> J["Initialize LR scheduler"]
        J --> K["Setup logging & wandb"]
        
        K --> L["Training loop"]
        L --> M["Final checkpoint save"]
        M --> N["Final testing"]
    end
```

Sources: [sat/training/deepspeed_training.py:49-175]()

The `training_main` function accepts several key hooks that allow for customization:

| Hook Name | Purpose |
|-----------|---------|
| `forward_step_function` | Customizes the forward pass logic |
| `create_dataset_function` | Creates dataset for training/evaluation |
| `handle_metrics_function` | Processes and formats metrics |
| `init_function` | Performs additional initialization |
| `forward_step_eval` | Customizes evaluation forward pass (optional) |

Sources: [sat/training/deepspeed_training.py:49-57]()

## Model and Optimizer Configuration

The training system sets up the model and optimizer with careful attention to distributed training requirements.

```mermaid
flowchart TD
    subgraph "Model & Optimizer Setup"
        A["setup_model_untrainable_params_and_optimizer()"] --> B["Mark trainable parameters"]
        B --> C["Create parameter groups"]
        C --> D["Sync parameters across ranks"]
        
        D --> E{"DeepSpeed enabled?"}
        E -->|"Yes"| F["Initialize DeepSpeed"]
        F --> G["DeepSpeed creates optimizer"]
        F --> H["DeepSpeed handles model parallelism"]
        
        E -->|"No"| I["Error: Only DeepSpeed supported"]
    end
```

Sources: [sat/training/deepspeed_training.py:178-241]()

### Parameter Groups and Weight Decay

SAT carefully manages parameter groups to apply weight decay selectively:

```mermaid
flowchart TD
    subgraph "Parameter Group Organization"
        A["get_optimizer_param_groups()"] --> B["get_params_for_weight_decay_optimization()"]
        
        B --> C["Create weight_decay_params dict"]
        B --> D["Create no_weight_decay_params dict"]
        
        C --> E["Group parameters by LR scale"]
        D --> F["Group parameters by LR scale"]
        
        E --> G["Add model_parallel attribute"]
        F --> G
    end
```

Sources: [sat/training/deepspeed_training.py:244-296]()

The system automatically excludes certain types of parameters from weight decay:
- LayerNorm weights and biases
- Bias parameters
- Parameters explicitly marked with `no_weight_decay`

Sources: [sat/transformer_defaults.py:334-336](), [sat/training/deepspeed_training.py:252-276]()

## Learning Rate Scheduling

SAT implements flexible learning rate scheduling using the `AnnealingLR` class:

```mermaid
flowchart TD
    subgraph "Learning Rate Scheduling"
        A["get_learning_rate_scheduler()"] --> B["Determine iterations"]
        B --> C["Setup auto-warmup"]
        C --> D["Create AnnealingLR scheduler"]
        
        D --> E["Supports multiple decay styles"]
        E --> E1["constant"]
        E --> E2["linear"]
        E --> E3["cosine"]
        E --> E4["exponential"]
    end
```

Sources: [sat/training/deepspeed_training.py:299-327](), [sat/training/learning_rates.py]()

## Training Loop

The main training loop is implemented in the `train` function, which iterates through batches and updates the model.

```mermaid
flowchart TD
    subgraph "Training Loop Process"
        A["train()"] --> B["Create data iterators"]
        B --> C["Set model to training mode"]
        C --> D["Initialize loss tracking"]
        D --> E["Start timers"]
        
        E --> F["Main iteration loop"]
        F --> |"Each iteration"| G["train_step()"]
        G --> G1["Forward step"]
        G1 --> G2["Backward step"]
        G2 --> G3["Optimizer step"]
        G3 --> G4["LR scheduler step"]
        
        F --> H["Log metrics"]
        F --> I["Checkpoint if needed"]
        F --> J["Evaluate if needed"]
    end
```

Sources: [sat/training/deepspeed_training.py:330-429]()

### Single Training Step

Each training step follows a careful sequence to ensure correct distributed operations:

```mermaid
flowchart TD
    subgraph "Single Training Step"
        A["train_step()"] --> B["Forward pass"]
        B --> |"Custom forward_step function"| C["Calculate loss"]
        C --> D["All-reduce loss & metrics"]
        D --> E["Check for NaN/Inf values"]
        
        E --> F["Backward pass"]
        F --> G["DeepSpeed backward"]
        
        G --> H["Update parameters"]
        H --> I{"Gradient accumulation boundary?"}
        I -->|"Yes"| J["DeepSpeed optimizer step"]
        J --> K["LR scheduler step"]
        I -->|"No"| L["Continue accumulating"]
    end
```

Sources: [sat/training/deepspeed_training.py:432-529]()

## Evaluation Process

The training system includes a robust evaluation process to track model performance:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["evaluate()"] --> B["Set model to eval mode"]
        B --> C["Initialize tracking variables"]
        
        C --> D["Iterate through eval_iters"]
        D --> E["Run forward_step_eval"]
        E --> F["Handle activation checkpointing"]
        F --> G["Gather metrics across ranks"]
        
        G --> H["Process & handle metrics"]
        H --> I["Return processed metrics"]
    end
```

Sources: [sat/training/deepspeed_training.py:548-622]()

The evaluation results are printed and optionally logged to TensorBoard and Weights & Biases (wandb):

```mermaid
flowchart LR
    subgraph "Metrics Reporting"
        A["report_evaluate_metrics()"] --> B["Format metrics string"]
        B --> C["Print formatted metrics"]
        
        C --> D{"TensorBoard available?"}
        D -->|"Yes"| E["Log metrics to TensorBoard"]
        
        C --> F{"wandb enabled?"}
        F -->|"Yes"| G["Log metrics to wandb"]
    end
```

Sources: [sat/training/deepspeed_training.py:624-687]()

## DeepSpeed Integration

SAT relies heavily on DeepSpeed for efficient distributed training. The integration provides several key benefits:

```mermaid
flowchart TD
    subgraph "DeepSpeed Integration"
        A["DeepSpeed Features"] --> B["Model Parallelism"]
        A --> C["Zero Redundancy Optimizer (ZeRO)"]
        A --> D["Mixed Precision Training"]
        A --> E["Gradient Accumulation"]
        A --> F["Activation Checkpointing"]
        
        C --> C1["Stage 1: Optimizer State Partitioning"]
        C --> C2["Stage 2: Gradient Partitioning"]
        C --> C3["Stage 3: Parameter Partitioning"]
        
        E --> E1["Effective batch size increase"]
        F --> F1["Memory savings for large models"]
    end
```

Sources: [sat/training/deepspeed_training.py:49-175](), [sat/arguments.py:405-457]()

### DeepSpeed Configuration

SAT provides default DeepSpeed configurations that can be overridden:

```mermaid
flowchart LR
    subgraph "DeepSpeed Configuration Process"
        A["Arguments Processing"] --> B["Check for custom config"]
        B -->|"Not specified"| C["Use default Zero-N config"]
        B -->|"Specified"| D["Use custom config"]
        
        C --> E["Override with args values"]
        D --> F["Override args with config values"]
        
        E --> G["Final DeepSpeed config"]
        F --> G
    end
```

Sources: [sat/arguments.py:399-457]()

The DeepSpeed configuration includes parameters for precision (FP16/BF16), batch size, gradient accumulation, optimizer settings, and ZeRO stage configuration.

## Checkpoint Management

SAT provides a robust checkpoint system for saving and loading model states:

```mermaid
flowchart TD
    subgraph "Checkpoint System"
        A["save_checkpoint()"] --> B{"DeepSpeed enabled?"}
        B -->|"Yes"| C["save_ds_checkpoint()"]
        B -->|"No (inference)"| D["Basic torch.save"]
        
        C --> E["Save model state"]
        C --> F["Save optimizer state"]
        C --> G["Save LR scheduler"]
        C --> H["Save RNG states"]
        
        A --> I["Update latest tracker"]
        A --> J["Save model_config.json"]
        
        K["load_checkpoint()"] --> L["Get checkpoint iteration"]
        L --> M["Load state dict"]
        M --> N["Load model weights"]
        N --> O["Check missing/unexpected keys"]
        O --> P["Handle RNG states"]
    end
```

Sources: [sat/training/model_io.py:159-355]()

For ZeRO Stage 3, special handling is required for saving and loading sharded parameters:

```mermaid
flowchart TD
    subgraph "ZeRO-3 Checkpoint Handling"
        A["save_ds_checkpoint_no_optim()"] --> B{"ZeRO stage 3?"}
        B -->|"Yes"| C["Use zero3_state_dict()"]
        B -->|"No"| D["Regular DeepSpeed save"]
        
        C --> E["Handle partitioned parameters"]
        E --> F["Save wrapped state dict"]
        
        G["load_checkpoint()"] --> H["Handle zero3 loading"]
        H --> I["Specialized parameter loading"]
    end
```

Sources: [sat/training/model_io.py:177-258](), [sat/training/model_io.py:357-617]()

## Command Line Arguments

The training system uses a comprehensive argument parser to configure training:

```mermaid
flowchart TD
    subgraph "Training Arguments System"
        A["get_args()"] --> B["Parse training arguments"]
        B --> C["Adjust vocab size"]
        C --> D["Setup DeepSpeed config"]
        D --> E{"Override config?"}
        E -->|"Yes"| F["Config overrides args"]
        E -->|"No"| G["Args override config"]
        
        G --> H["Initialize distributed"]
        H --> I["Set random seed"]
    end
```

Sources: [sat/arguments.py:101-465]()

Key training arguments include:

| Argument | Purpose |
|----------|---------|
| `--train-iters` | Total training iterations |
| `--batch-size` | Per-GPU batch size |
| `--lr` | Initial learning rate |
| `--mode` | Training mode (pretrain/finetune/inference) |
| `--gradient-accumulation-steps` | Steps before optimizer update |
| `--fp16`/`--bf16` | Enable mixed precision training |
| `--zero-stage` | DeepSpeed ZeRO optimization level |
| `--checkpoint-activations` | Enable activation checkpointing |
| `--warmup` | LR warmup percentage |
| `--weight-decay` | L2 regularization coefficient |
| `--lr-decay-style` | Learning rate schedule type |

Sources: [sat/arguments.py:101-457]()

## Data Loading Pipeline

The training system interfaces with SAT's data loading pipeline through the `make_loaders` function. For detailed information about the data loading system, see [Data Loading Pipeline](#3.1).

```mermaid
flowchart LR
    subgraph "Data Pipeline Integration"
        A["training_main()"] --> B["make_loaders()"]
        B --> C["Create train_data loader"]
        B --> D["Create val_data loader"]
        B --> E["Create test_data loader"]
        
        C --> F["Configure batch sampler"]
        F --> G["Support resumable training"]
        
        H["train()"] --> I["Get data from iterators"]
        I --> J["Process in forward_step"]
    end
```

Sources: [sat/training/deepspeed_training.py:73-79](), [sat/data_utils/__init__.py]()

## Fine-tuning Support

The training system supports efficient fine-tuning through parameter-efficient techniques:

```mermaid
flowchart TD
    subgraph "Fine-tuning Support"
        A["load_checkpoint()"] --> B["Check for missing keys"]
        B --> C{"Mode == finetune?"}
        C -->|"Yes"| D["Reset iteration to 0"]
        C -->|"No"| E["Continue from checkpoint iter"]
        
        F["Missing parameters check"] --> G{"Mixin parameters?"}
        G -->|"Yes"| H["Initialize mixins"]
        G -->|"No"| I["Verify parameters are supported"]
    end
```

Sources: [sat/training/model_io.py:260-348](), [sat/model/finetune/lora2.py:174-248]()

## Distributed Training Setup

SAT provides utilities for distributed training initialization:

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        A["initialize_distributed()"] --> B{"torch.distributed initialized?"}
        B -->|"Yes"| C["Check model parallel consistency"]
        B -->|"No"| D["Set CUDA device"]
        
        D --> E["Setup process group"]
        E --> F["Initialize model parallel"]
        F --> G["Initialize DeepSpeed distributed"]
        G --> H["Configure activation checkpointing"]
    end
```

Sources: [sat/arguments.py:504-558]()

## Usage Example

A typical training script using SAT's training system looks like this:

```python
# Define custom forward_step_function
def forward_step(data_iterator, model, args, timers):
    """Forward step."""
    # Get the batch.
    inputs = get_batch(data_iterator, args, timers)
    # Forward model.
    output = model(**inputs)
    # Return loss and metrics
    return output['loss'], output['metrics']

# Define dataset creation function
def create_dataset_function(path, args):
    """Create dataset."""
    # Return your dataset implementation
    return MyDataset(path, args)

# Call the training system
import torch.distributed as dist
from sat.training.deepspeed_training import training_main
from sat.model.official import BertModel

if __name__ == "__main__":
    # Initialize distributed
    dist.init_process_group("nccl")
    
    # Train the model
    training_main(
        args=args,
        model_cls=BertModel,
        forward_step_function=forward_step,
        create_dataset_function=create_dataset_function
    )
```

Sources: [sat/training/deepspeed_training.py:49-175](), [examples/cogview/scripts/pretrain_multiple_nodes.sh:51-53]()

## Integration with Model System

The training system is designed to work with SAT's model architecture, particularly integrating with the base model and mixin system:

```mermaid
flowchart TD
    subgraph "Training and Model Integration"
        A["training_main()"] --> B["get_model()"]
        B --> C["BaseModel constructor"]
        C --> D["Initialize BaseTransformer"]
        D --> E["Setup hooks system"]
        
        F["Mixins & Custom Models"] --> G["Add custom forward steps"]
        G --> H["Override hooks in transformer"]
        
        F --> I["Customize training behavior"]
        I --> J["Parameter-efficient fine-tuning"]
    end
```

Sources: [sat/training/deepspeed_training.py:81-94](), [sat/model/base_model.py:79-175]()

## Conclusion

The training system in SwissArmyTransformer provides a complete solution for training transformer models with distributed computing support. It integrates tightly with DeepSpeed to enable training of large models efficiently across multiple GPUs and nodes. The system's flexibility allows for customization of various training aspects through hooks, while providing sensible defaults for common use cases.

---

# Page: Data Loading Pipeline

# Data Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [sat/data_utils/configure_data.py](sat/data_utils/configure_data.py)
- [sat/data_utils/datasets.py](sat/data_utils/datasets.py)
- [sat/data_utils/jsonlds.py](sat/data_utils/jsonlds.py)
- [sat/data_utils/webds.py](sat/data_utils/webds.py)
- [sat/training/learning_rates.py](sat/training/learning_rates.py)
- [tests/test_jsonlds.py](tests/test_jsonlds.py)
- [tests/test_multi_webds.py](tests/test_multi_webds.py)
- [tutorials/model_usage.md](tutorials/model_usage.md)

</details>



This document details the data loading pipeline in SwissArmyTransformer (SAT), which provides efficient mechanisms for loading, processing, and distributing data for training and evaluation of transformer models. The pipeline supports various dataset formats and is optimized for distributed training environments.

## Pipeline Overview

The SAT data loading pipeline is designed to efficiently handle various data sources and prepare them for training large transformer models in distributed environments. The pipeline supports both indexed datasets (that can be randomly accessed) and streaming/iterable datasets (that are processed sequentially).

```mermaid
flowchart TD
    subgraph "Data Loading Pipeline"
        A["Dataset Sources"] --> |"make_dataset_full"| B["Dataset Creation"]
        B --> C["Dataset Processing"]
        C --> |"make_data_loader"| D["DataLoader Creation"]
        D --> E["Training Loop"]
        
        subgraph "Dataset Sources"
            A1["LMDB Datasets"]
            A2["Binary Datasets"]
            A3["TSV Datasets"]
            A4["WebDatasets"]
            A5["JSONL Datasets"]
        end
        
        subgraph "Dataset Processing"
            C1["Splitting (train/val/test)"]
            C2["Concatenation"]
            C3["Reweighting"]
            C4["Random Mapping"]
        end
        
        subgraph "DataLoader Creation"
            D1["Batch Sampling"]
            D2["Distributed Sharding"]
            D3["Collation"]
        end
    end
```

Sources: [sat/data_utils/configure_data.py:168-231](), [sat/data_utils/datasets.py:1-93]()

## Main Components

The data loading pipeline consists of several key components that work together:

### 1. Dataset Types

SAT supports multiple dataset formats to accommodate different data storage needs:

```mermaid
classDiagram
    class Dataset {
        <<interface>>
        __len__()
        __getitem__()
    }
    
    class IterableDataset {
        <<interface>>
        __iter__()
    }
    
    class LMDBDataset {
        env
        process_fn
        __len__()
        __getitem__()
    }
    
    class BinaryDataset {
        bin
        process_fn
        length_per_sample
        __len__()
        __getitem__()
    }
    
    class TSVDataset {
        items
        heads
        process_fn
        __len__()
        __getitem__()
    }
    
    class WebDataset {
        ConfiguredResampledShards
        process_fn
    }
    
    class JsonlIterableDataset {
        ConfiguredResampledShards
        process_fn
    }
    
    Dataset <|-- LMDBDataset
    Dataset <|-- BinaryDataset
    Dataset <|-- TSVDataset
    IterableDataset <|-- WebDataset
    IterableDataset <|-- JsonlIterableDataset
```

Sources: [sat/data_utils/datasets.py:22-84](), [sat/data_utils/webds.py:74-88](), [sat/data_utils/jsonlds.py:14-49]()

#### Indexed Datasets
- **LMDBDataset**: For LMDB format databases with key-value storage
- **BinaryDataset**: For binary files with fixed-size records
- **TSVDataset**: For tab-separated value files

#### Iterable Datasets
- **SimpleDistributedWebDataset**: For streaming datasets using WebDataset format
- **MetaDistributedWebDataset**: Extended WebDataset with metadata support
- **JsonlIterableDataset**: For streaming JSONL files

Sources: [sat/data_utils/datasets.py:22-84](), [sat/data_utils/webds.py:74-88](), [sat/data_utils/webds.py:233-279](), [sat/data_utils/jsonlds.py:14-49]()

### 2. Dataset Operations

The pipeline provides several operations to transform and combine datasets:

```mermaid
flowchart LR
    subgraph "Dataset Operations"
        direction TB
        A["Original Datasets"] --> B["ConcatDataset"]
        A --> C["RandomMappingDataset"]
        A --> D["BlockedRandomSplitDataset"]
        A --> E["AlterDataset"]
        
        B["ConcatDataset\n(Weighted Combination)"]
        C["RandomMappingDataset\n(Random Sampling)"]
        D["BlockedRandomSplitDataset\n(Train/Val/Test Split)"]
        E["AlterDataset\n(Alternating Samples)"]
    end
```

Sources: [sat/data_utils/configure_data.py:98-166](), [sat/data_utils/configure_data.py:303-444]()

#### Key Operations

- **Concatenation**: `ConcatDataset` combines multiple datasets with optional weighting
- **Random Mapping**: `RandomMappingDataset` and `RandomDataset` provide efficient random sampling
- **Dataset Splitting**: `split_ds` and `BlockedRandomSplitDataset` create train/validation/test splits
- **Alternating Datasets**: `AlterDataset` alternates between multiple iterable datasets according to specified weights

Sources: [sat/data_utils/configure_data.py:303-344](), [sat/data_utils/configure_data.py:345-377](), [sat/data_utils/configure_data.py:379-399](), [sat/data_utils/configure_data.py:401-446]()

### 3. Data Loaders

The `make_data_loader` function creates PyTorch DataLoader objects that handle:

- Batch creation
- Data distribution across workers
- Shuffling
- Handling of the last batch in distributed environments

```mermaid
flowchart TD
    subgraph "Data Loader Creation"
        A["make_data_loader"] --> B{Is IterableDataset?}
        B -->|Yes| C["Create Direct DataLoader"]
        B -->|No| D["Create Distributed DataLoader"]
        
        D --> E["Create Batch Sampler"]
        E --> F["Handle Last Batch Logic"]
        F --> G["Store Last Shape & Drop Number"]
        
        C --> H["Configure Prefetching"]
        G --> H
        
        H --> I["Return DataLoader"]
    end
```

Sources: [sat/data_utils/configure_data.py:28-95]()

## Distributed Training Support

A key strength of the SAT data loading pipeline is its integration with distributed training:

```mermaid
flowchart LR
    subgraph "Distributed Training Integration"
        A["Data Sources"] --> B["Data Sharding"]
        B --> C["Model Parallel Groups"]
        B --> D["Data Parallel Groups"]
        
        C --> E["Disable Shuffle for Model Parallel"]
        D --> F["DistributedBatchSampler"]
        
        E --> G["Forward Pass"]
        F --> G
    end
```

Sources: [sat/data_utils/configure_data.py:28-95](), [sat/data_utils/webds.py:20-52](), [sat/data_utils/webds.py:56-72]()

### Key Features for Distributed Training

1. **Data Parallel Sharding**: Distributes data across data parallel workers
2. **Model Parallel Handling**: Special handling for model parallel configurations
3. **Worker Seeding**: Consistent random seeding across distributed workers
4. **Last Batch Handling**: Special logic for the last batch to ensure correct distributed processing

Sources: [sat/data_utils/configure_data.py:53-87](), [sat/data_utils/webds.py:56-72]()

## Complete Data Pipeline Flow

The complete flow from data sources to model training:

```mermaid
flowchart TD
    A["Data Sources\n(Files, URLs, etc.)"] --> B["make_loaders"]
    
    subgraph "make_loaders Function"
        B --> C["make_dataset_full"]
        C --> D{Iterable Dataset?}
        D -->|Yes| E["WebDataset/JSONL\nProcessing"]
        D -->|No| F["Indexed Dataset\nProcessing"]
        
        E --> G["Dataset Operations"]
        F --> G
        
        G --> H["make_data_loader"]
        H --> I["DataLoader Creation"]
    end
    
    I --> J["Training Loop"]
    
    subgraph "Data Processing"
        K["User-Defined\nprocess_fn"]
    end
    
    E --> K
    F --> K
```

Sources: [sat/data_utils/configure_data.py:168-231](), [sat/data_utils/configure_data.py:98-166]()

## Usage Example

### Basic Usage Pattern

1. Define a processing function that transforms raw data into model inputs
2. Create a dataset creation function that instantiates the appropriate dataset type
3. Use `make_loaders` to create data loaders for training, validation, and testing

```python
# 1. Define processing function
def process_fn(sample):
    # Transform raw data into model inputs
    return processed_sample

# 2. Create dataset function
def create_dataset_function(path, args):
    if path.endswith('.tar'):
        return SimpleDistributedWebDataset(path, process_fn, args.seed)
    elif path.endswith('.jsonl'):
        return JsonlIterableDataset(path, process_fn, args.seed)
    # ...other dataset types

# 3. Create data loaders
train_loader, valid_loader, test_loader = make_loaders(
    args,
    create_dataset_function=create_dataset_function
)
```

Sources: [tests/test_jsonlds.py:1-51](), [tests/test_multi_webds.py:1-33]()

## Special Features

### WebDataset Integration

SAT provides enhanced support for WebDataset with features such as:

1. **Distributed Sampling**: ConfiguredResampledShards ensures proper sharding across distributed workers
2. **Metadata Handling**: MetaDistributedWebDataset supports metadata files alongside tar archives
3. **Remote Storage**: Support for rclone and boto3 (S3) access to datasets

Sources: [sat/data_utils/webds.py:56-72](), [sat/data_utils/webds.py:233-279](), [sat/data_utils/webds.py:282-359]()

### JSONL Dataset Support

JsonlIterableDataset provides streaming access to JSONL files with:

1. Directory expansion: Can process all JSONL files in directories
2. Brace expansion: Supports brace expansion patterns in paths
3. Distributed-aware shuffling: Automatically disables shuffling in model parallel setups

Sources: [sat/data_utils/jsonlds.py:14-49]()

## Implementation Details

### Dataset Weighting and Mixing

When combining multiple datasets, SAT allows specifying weights to control the sampling probability from each dataset:

- For indexed datasets, `ConcatDataset` uses weights to determine the proportion of samples from each dataset
- For iterable datasets, `AlterDataset` uses weights to control the probability of sampling from each dataset

Sources: [sat/data_utils/configure_data.py:303-344](), [sat/data_utils/configure_data.py:401-446]()

### Dataset Scaling and Epochs

The pipeline provides mechanisms to ensure sufficient data for long training runs:

- `RandomMappingDataset` and `RandomDataset` can scale a dataset by resampling it
- The scaling factor can be automatically calculated based on training iterations, batch size, and world size

Sources: [sat/data_utils/configure_data.py:345-377]()

This ensures that the data pipeline can provide sufficient samples for training without exhausting the dataset, which is particularly important for large-scale distributed training.

---

# Page: Optimizers and Learning Rates

# Optimizers and Learning Rates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sat/arguments.py](sat/arguments.py)
- [sat/helpers.py](sat/helpers.py)
- [sat/model/base_model.py](sat/model/base_model.py)
- [sat/model/finetune/lora2.py](sat/model/finetune/lora2.py)
- [sat/model/transformer.py](sat/model/transformer.py)
- [sat/ops/csrc/adam/fused_ema_adam_frontend.cpp](sat/ops/csrc/adam/fused_ema_adam_frontend.cpp)
- [sat/ops/csrc/adam/multi_tensor_apply.cuh](sat/ops/csrc/adam/multi_tensor_apply.cuh)
- [sat/ops/csrc/adam/multi_tensor_ema_adam.cu](sat/ops/csrc/adam/multi_tensor_ema_adam.cu)
- [sat/ops/csrc/includes/compat.h](sat/ops/csrc/includes/compat.h)
- [sat/ops/csrc/includes/type_shim.h](sat/ops/csrc/includes/type_shim.h)
- [sat/ops/fused_ema_adam.py](sat/ops/fused_ema_adam.py)
- [sat/ops/ops_builder/builder.py](sat/ops/ops_builder/builder.py)
- [sat/ops/ops_builder/fused_ema_adam.py](sat/ops/ops_builder/fused_ema_adam.py)
- [sat/training/deepspeed_training.py](sat/training/deepspeed_training.py)
- [sat/training/model_io.py](sat/training/model_io.py)
- [sat/training/utils.py](sat/training/utils.py)
- [sat/transformer_defaults.py](sat/transformer_defaults.py)

</details>



This document explains how the SwissArmyTransformer (SAT) framework handles optimizers and learning rate scheduling. It covers the parameter grouping strategy, learning rate scheduling mechanisms, and custom optimizer implementations that enable efficient training of large models.

For information about the training pipeline as a whole, see [Training System](#3), and for data loading details, see [Data Loading Pipeline](#3.1).

## Optimizer Architecture Overview

SwissArmyTransformer integrates deeply with DeepSpeed for optimization. The framework provides:

1. Sophisticated parameter grouping for weight decay
2. Support for parameter-specific learning rates
3. Various learning rate schedules with warmup
4. Custom optimizers such as FusedEmaAdam

```mermaid
flowchart TD
    subgraph "Optimizer Initialization Process"
        A["training_main"] --> B["setup_model_untrainable_params_and_optimizer"]
        B --> C["get_optimizer_param_groups"]
        C --> D["get_params_for_weight_decay_optimization"]
        D --> E["weight_decay_params"]
        D --> F["no_weight_decay_params"]
        E --> G["Create param groups"]
        F --> G
        G --> H["DeepSpeed Initialize"]
        H --> I["Optimizer (Adam/AdamW)"]
        B --> J["get_learning_rate_scheduler"]
        J --> K["AnnealingLR"]
    end
```

Sources: [sat/training/deepspeed_training.py:178-241](), [sat/training/deepspeed_training.py:283-294](), [sat/training/deepspeed_training.py:252-280]()

## Parameter Grouping

SAT implements sophisticated parameter grouping for optimization to apply different strategies to different parts of the model.

### Weight Decay Management

Not all parameters should have weight decay applied. The grouping logic is implemented in `get_params_for_weight_decay_optimization`:

```mermaid
flowchart TD
    A["Model Parameters"] --> B{"Is LayerNorm/RMSNorm?"}
    B -->|Yes| C["No Weight Decay"]
    B -->|No| D{"Is bias parameter?"}
    D -->|Yes| C
    D -->|No| E{"Has no_weight_decay\nattribute?"}
    E -->|Yes| C
    E -->|No| F["Apply Weight Decay"]
    
    C --> G["Grouped by lr_scale"]
    F --> G
    G --> H["Final Parameter Groups"]
```

The system specifically excludes these parameter types from weight decay:
- LayerNorm and RMSNorm parameters
- Bias parameters
- Parameters with a `no_weight_decay` attribute set to True

Sources: [sat/training/deepspeed_training.py:252-280](), [sat/transformer_defaults.py:333-334]()

### Parameter-Specific Learning Rates

SAT allows different parameter groups to have different learning rates by setting a `lr_scale` attribute on parameters:

```mermaid
flowchart LR
    A["add_param_by_lr Function"] --> B{"Parameter has\nlr_scale attribute?"}
    B -->|No| C["Add to default group"]
    B -->|Yes| D{"lr_scale already\nhas a group?"}
    D -->|No| E["Create new group\nwith scaled lr"]
    D -->|Yes| F["Add to existing\nlr_scale group"]
    E --> G["Parameter Groups"]
    F --> G
    C --> G
```

This enables advanced optimization techniques like LoRA where different components may need different learning rates.

Sources: [sat/training/deepspeed_training.py:244-250]()

## Learning Rate Scheduling

SAT uses the `AnnealingLR` scheduler which supports several decay strategies and warmup.

### AnnealingLR Features

```mermaid
flowchart LR
    subgraph "AnnealingLR Scheduler"
        A["Initialization"] --> B["Set start_lr, warmup_iter,\nnum_iters, decay_style"]
        B --> C["Step Method"]
        C --> D{"In warmup phase?"}
        D -->|Yes| E["Linear warmup\nof learning rate"]
        D -->|No| F{"Decay style?"}
        F -->|"constant"| G["Maintain constant lr"]
        F -->|"linear"| H["Linear decay to min_lr"]
        F -->|"cosine"| I["Cosine decay to min_lr"]
        F -->|"exponential"| J["Exponential decay\nby decay_ratio"]
        E --> K["Updated optimizer\nlearning rates"]
        G --> K
        H --> K
        I --> K
        J --> K
    end
```

The scheduler is configured through several parameters:
- `start_lr`: Initial learning rate
- `warmup_iter`: Number of iterations for warmup
- `num_iters`: Total number of iterations
- `decay_style`: One of 'constant', 'linear', 'cosine', or 'exponential'
- `auto_warmup_steps`: Special warmup for resumed training

Sources: [sat/training/deepspeed_training.py:299-327](), [sat/arguments.py:156-167]()

### Auto-Warmup Mechanism

When resuming training, SAT provides an auto-warmup feature that temporarily reduces the learning rate for a smoother transition:

```python
# If init_step <= current_steps <= init_step + auto_warmup_steps,
# lr = auto_warmup_rate * args.lr.
# This overrides other rules.
```

This is especially useful when continuing training from a checkpoint.

Sources: [sat/training/deepspeed_training.py:309-314]()

## Custom Optimizers

### FusedEmaAdam

SAT includes a CUDA-optimized Adam implementation with Exponential Moving Average (EMA) functionality called `FusedEmaAdam`.

```mermaid
flowchart TD
    subgraph "FusedEmaAdam Optimizer"
        A["Initialize"] --> B["Configure: lr, betas,\nema_decay"]
        B --> C["step() Method"]
        C --> D["Process parameter groups"]
        D --> E["CUDA kernel: multi_tensor_ema_adam"]
        E --> F["Update momentum (m)"]
        F --> G["Update variance (v)"]
        G --> H["Apply weight decay"]
        H --> I["Update parameters"]
        I --> J["Update EMA shadow weights"]
    end
```

Key features:
- EMA shadow weights for more stable evaluation
- CUDA-optimized implementation for speed
- Support for fp16, bf16, and fp32
- Compatible with ZeRO optimization in DeepSpeed

Sources: [sat/ops/fused_ema_adam.py:8-237]()

### Custom Optimizer Registration

SAT allows using custom optimizers through the DeepSpeed configuration:

```python
# From deepspeed_training.py
optimizer_name = args.deepspeed_config.get('optimizer',{}).get('type', '')
if optimizer_name.startswith('sat.'):
    # Import and configure the custom optimizer
    optimizer_callable = getattr(import_module(optimizer_name.rsplit('.', maxsplit=1)[0]), 
                                optimizer_name.split('.')[-1])
```

This makes it easy to register and use optimizers defined in the SAT framework.

Sources: [sat/training/deepspeed_training.py:214-222]()

## Integration with DeepSpeed

SAT relies on DeepSpeed for distributed training and optimization. The optimizer setup integrates seamlessly with DeepSpeed's mechanisms:

```mermaid
flowchart LR
    A["SAT Parameter\nGrouping"] --> B["DeepSpeed Initialize"]
    B --> C["ZeRO Optimization\n(Optional)"]
    C --> D["FP16/BF16 Precision\n(Optional)"]
    D --> E["Gradient Accumulation\n(Optional)"]
    E --> F["Optimizer State\nPartitioning"]
```

This integration allows SAT to leverage DeepSpeed's capabilities for efficient large-scale training.

Sources: [sat/training/deepspeed_training.py:225-237](), [sat/arguments.py:402-457]()

## Configuration Options

SAT provides various command-line arguments to configure optimizer behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--lr` | Initial learning rate | 1.0e-4 |
| `--lr-decay-style` | Learning rate decay function | 'linear' |
| `--lr-decay-iters` | Iterations to decay LR over | None (uses train_iters) |
| `--lr-decay-ratio` | Ratio for exponential decay | 0.1 |
| `--warmup` | Percentage of data to warmup on | 0.01 (1%) |
| `--weight-decay` | Weight decay coefficient | 0.01 |
| `--zero-stage` | DeepSpeed ZeRO optimization level | 0 |

These parameters can be set directly or through a DeepSpeed configuration file.

Sources: [sat/arguments.py:114-169](), [sat/arguments.py:125-125]()

## Usage in Training Loop

During training, the learning rate scheduler is updated after each optimizer step:

```python
# In train_step function
if model.is_gradient_accumulation_boundary():
    model.step()
    complete = True
    if not (args.fp16 and optimizer.overflow):
        lr_scheduler.step()
    else:
        skipped_iter = 1
```

The scheduler is only stepped when the model completes an effective optimization step (after gradient accumulation).

Sources: [sat/training/deepspeed_training.py:510-517]()

## Parameter-Efficient Fine-tuning Support

SAT supports parameter-efficient fine-tuning methods like LoRA, which can influence how parameters are grouped and optimized. In LoRA, only a small set of adapter parameters are trained while the main model is frozen.

```mermaid
flowchart TD
    A["LoraMixin"] --> B["Replace layers with\nLoraLinear variants"]
    B --> C["Mark adapter parameters\nfor training"]
    C --> D["Original model parameters\nfrozen"]
    D --> E["Only adapter parameters\nin optimizer groups"]
```

This ensures that during fine-tuning, only the efficient adapter parameters receive gradient updates.

Sources: [sat/model/finetune/lora2.py:174-248]()

## Conclusion

SAT provides a comprehensive system for model optimization that leverages DeepSpeed for efficiency. The framework's parameter grouping, learning rate scheduling, and custom optimizers enable effective training across various model architectures and sizes.

---

# Page: Text Generation System

# Text Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm2/README.md](examples/chatglm2/README.md)
- [examples/chatglm2/chat.py](examples/chatglm2/chat.py)
- [examples/chatglm2/chat_model.py](examples/chatglm2/chat_model.py)
- [examples/chatglm2/chat_sat.py](examples/chatglm2/chat_sat.py)
- [sat/generation/autoregressive_sampling.py](sat/generation/autoregressive_sampling.py)
- [sat/model/cached_autoregressive_model.py](sat/model/cached_autoregressive_model.py)

</details>



This page documents the autoregressive text generation system in the SwissArmyTransformer (SAT) framework. The system provides efficient mechanisms for generating text with transformer models, including core functionality for sequence filling, memory caching, and streaming token generation.

For information about specific sampling strategies used during generation, see [Sampling Strategies](#4.1).

## Overview

The text generation system in SAT is designed for efficient autoregressive generation with transformer models, focusing on optimizing both memory usage and computational efficiency during the token-by-token generation process.

```mermaid
flowchart TD
    subgraph "Text Generation System"
        A["Input Sequence"] --> B["Tokenizer"]
        B --> C["Processed Input"]
        C --> D["filling_sequence()"]
        
        D --> E["Model Forward Pass"]
        E --> F["Sampling Strategy"]
        F --> G["Generated Token"]
        G -->|Add to Sequence| D
        
        D --> H["Final Output"]
        
        subgraph "Memory Optimization"
            I["CachedAutoregressiveMixin"]
            J["update_mems()"]
        end
        
        E --> I
        I --> J
        J --> E
    end
```

Sources: [sat/generation/autoregressive_sampling.py:52-132](), [sat/model/cached_autoregressive_model.py:19-45]()

## Core Generation Functions

The text generation system centers around two main functions:

1. `filling_sequence`: The primary function for performing autoregressive text generation
2. `stream_filling_sequence`: A streaming variant that yields tokens as they're generated

### Sequence Filling

The `filling_sequence` function is the central component for text generation. It takes a model, starting sequence, and generates completions step by step.

```mermaid
sequenceDiagram
    participant User
    participant FS as "filling_sequence"
    participant Model
    participant Strategy as "Sampling Strategy"
    participant Mems as "Memory Cache"
    
    User->>FS: Call with model, sequence, strategy
    FS->>FS: Process context tokens
    loop For each position to fill
        FS->>Model: Forward pass with current tokens
        Model->>FS: Return logits
        FS->>Mems: Update memory cache
        FS->>Strategy: Forward logits for sampling
        Strategy->>FS: Return selected tokens
        alt Generation complete
            Strategy->>FS: Signal completion
        end
    end
    FS->>User: Return final tokens and mems
```

Key parameters of `filling_sequence`:
- `model`: The transformer model
- `seq`: Input sequence with `-1` in positions to be generated
- `batch_size`: Number of sequences to generate in parallel
- `strategy`: Sampling strategy object (defaults to `BaseStrategy`)
- `max_memory_length`: Maximum length of key-value cache
- `mems`: Optional precomputed memory (for multi-phase generation)

Sources: [sat/generation/autoregressive_sampling.py:52-132]()

### Streaming Generation

The `stream_filling_sequence` function provides the same functionality as `filling_sequence`, but yields tokens and memory state at each step. This enables real-time processing of generated tokens, useful for applications like interactive chatbots.

```python
filling_stream = stream_filling_sequence(
    model, seq,
    batch_size=1,
    strategy=strategy
)
for tokens, mems in filling_stream:
    # Process tokens in real-time
    pass
```

Sources: [sat/generation/autoregressive_sampling.py:135-223](), [examples/chatglm2/chat_sat.py:17-28]()

## Memory Management

The generation system includes sophisticated memory management to optimize autoregressive generation.

### Memory Caching

The `update_mems` function manages the key-value cache for efficient generation:

```mermaid
flowchart LR
    subgraph "Memory Management"
        A["Hidden States"] --> B["update_mems()"]
        C["Current Memory"] --> B
        B --> D["Updated Memory"]
        
        subgraph "Memory Structure"
            E["Layer 1 KV Cache"]
            F["Layer 2 KV Cache"]
            G["Layer n KV Cache"]
        end
        
        D --> E
        D --> F
        D --> G
    end
```

Key features of memory management:
- Maintains key-value pairs from previous generation steps
- Controlled by `max_memory_length` to manage memory usage
- Efficiently concatenates new hidden states with existing memory

Sources: [sat/generation/autoregressive_sampling.py:29-49]()

## Cached Autoregressive Generation

The `CachedAutoregressiveMixin` provides optimizations for autoregressive text generation by caching attention key-value pairs.

```mermaid
flowchart TD
    subgraph "CachedAutoregressiveMixin"
        A["Model with CachedAutoregressiveMixin"] --> B["attention_fn()"]
        B --> C{"Cross Attention?"}
        
        C -->|No| D["Cache KV pairs"]
        C -->|Yes| E["Use cross cache"]
        
        D --> F["Combine with previous KV"]
        F --> G["Standard attention computation"]
        E --> G
    end
```

Key operations:
1. Caches key-value pairs for each layer
2. Reuses cached values in subsequent forward passes
3. Significantly reduces computation by avoiding redundant processing of unchanged input

Sources: [sat/model/cached_autoregressive_model.py:19-45]()

## Generation Process Flow

The full generation process combines all these components in a step-by-step flow:

```mermaid
flowchart TD
    subgraph "Complete Generation Process"
        A["Input Sequence"] --> B["Initialize context"]
        B --> C["Get masks and position IDs"]
        
        C --> D["Start generation loop"]
        
        D --> E{"Provided token?"}
        E -->|Yes| F["Use provided token"]
        E -->|No| G["Model forward pass"]
        
        G --> H["Update memory cache"]
        H --> I["Apply sampling strategy"]
        I --> J["Add token to sequence"]
        
        J --> K{"Generation done?"}
        K -->|No| D
        K -->|Yes| L["Return final sequence"]
        
        F --> J
    end
```

Sources: [sat/generation/autoregressive_sampling.py:52-132]()

## Integration with Models

The generation system is designed to be model-agnostic within the SAT framework. A model can be enhanced with caching capabilities by adding the `CachedAutoregressiveMixin`:

```python
model.add_mixin('auto-regressive', CachedAutoregressiveMixin())
```

Sources: [examples/chatglm2/chat_sat.py:53]()

## Example: ChatGLM2 Generation

Here's how the text generation system is used with the ChatGLM2 model:

```mermaid
flowchart LR
    subgraph "ChatGLM2 Generation Example"
        A["ChatGLM2 Model"] --> B["Add CachedAutoregressiveMixin"]
        B --> C["Prepare Input Sequence"]
        C --> D["Create Sampling Strategy"]
        D --> E["Call stream_filling_sequence"]
        E --> F["Process Streaming Tokens"]
        F --> G["Finalize Generation"]
    end
```

The chat function processes tokens in real-time, demonstrating the streaming capability:

```python
# Process stream of tokens
filling_stream = stream_filling_sequence(model, seq, batch_size=1, strategy=strategy)
for tokens, mems in filling_stream:
    tmp_response = tokenizer.decode(tokens[0])
    if tmp_response[-1] != "�":
        print(tmp_response[offset:], end='')
        offset = len(tmp_response)
```

Sources: [examples/chatglm2/chat_sat.py:1-54]()

## Advanced Usage: Perplexity Evaluation

The system also provides functionality for evaluating model performance through the `evaluate_perplexity` function:

```mermaid
flowchart LR
    subgraph "Perplexity Evaluation"
        A["Input Tokens"] --> B["Model Forward Pass"]
        B --> C["Calculate Log Probabilities"]
        C --> D["Gather Target Token Probabilities"]
        D --> E["Apply Loss Mask"]
        E --> F["Compute Final Score"]
    end
```

Sources: [sat/generation/autoregressive_sampling.py:227-256]()

## System Interfaces

The text generation system interfaces with other components of the SAT framework:

1. **Core Model Architecture** (see [Core Architecture](#2)): The generation system works with any model built on the `BaseModel` class.

2. **Sampling Strategies** (see [Sampling Strategies](#4.1)): The generation system leverages different sampling strategies for token selection.

3. **Model Implementations** (see [Model Implementations](#5)): Various model implementations can utilize the generation system.

Sources: [sat/generation/autoregressive_sampling.py:15](), [sat/model/cached_autoregressive_model.py:16]()

## Performance Considerations

For optimal performance when using the text generation system:

1. **Memory Management**: Adjust `max_memory_length` based on available GPU memory and required context length.

2. **Batch Size**: Set appropriate batch size for parallel generation.

3. **Caching**: Always use the `CachedAutoregressiveMixin` for significant speed improvements during generation.

4. **Streaming**: Use `stream_filling_sequence` for applications requiring real-time output.

Sources: [sat/generation/autoregressive_sampling.py:52-132](), [sat/generation/autoregressive_sampling.py:135-223](), [sat/model/cached_autoregressive_model.py:19-45]()

---

# Page: Sampling Strategies

# Sampling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sat/generation/sampling_strategies/base_strategy.py](sat/generation/sampling_strategies/base_strategy.py)
- [sat/generation/sampling_strategies/beam_search_strategy.py](sat/generation/sampling_strategies/beam_search_strategy.py)
- [sat/mpu/initialize.py](sat/mpu/initialize.py)
- [tests/sbatch_launch.sh](tests/sbatch_launch.sh)
- [tests/single_launch.sh](tests/single_launch.sh)

</details>



## Overview

This document covers the text generation sampling strategies available in the SwissArmyTransformer (SAT) framework. Sampling strategies control how a language model selects the next token during autoregressive text generation, balancing between deterministic outputs and creative diversity. They are a critical component of the text generation system described in [Text Generation System](#4).

Sources: [sat/generation/sampling_strategies/base_strategy.py](), [sat/generation/sampling_strategies/beam_search_strategy.py]()

## Sampling Strategy Architecture

```mermaid
flowchart TD
    subgraph "Sampling Strategies System"
        logits["Model Logits"] --> SamplingStrategy["Sampling Strategy"]
        SamplingStrategy --> NextToken["Selected Next Token"]
        
        subgraph "Strategy Implementations"
            BaseStrat["BaseStrategy"] --> TKTPS["Top-K/Top-P Sampling"]
            BaseStrat --> Beam["BeamSearchStrategy"]
        end
        
        SamplingStrategy --- BaseStrat
    end
    
    subgraph "External Systems"
        Generation["Text Generation System"] --> logits
        NextToken --> TokenHandling["Token Processing"]
    end
```

Sources: [sat/generation/sampling_strategies/base_strategy.py](), [sat/generation/sampling_strategies/beam_search_strategy.py]()

## Base Sampling Strategy

The `BaseStrategy` class implements a basic sampling approach that includes support for:

- Temperature-controlled sampling
- Top-K filtering
- Top-P (nucleus) sampling
- Repetition penalty
- Invalid token filtering

The strategy takes raw logits from the model, applies various transformations to control the sampling behavior, and returns the selected next token.

```mermaid
flowchart LR
    logits["Raw Logits"] --> RepPenalty["Apply Repetition Penalty"]
    RepPenalty --> FilterInvalid["Filter Invalid Tokens"]
    FilterInvalid --> ApplyTemp["Apply Temperature"]
    ApplyTemp --> TopKTopP["Apply Top-K/Top-P Filtering"]
    TopKTopP --> Softmax["Softmax"]
    Softmax --> Sample["Multinomial Sampling"]
    Sample --> token["Selected Token"]
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `temperature` | Controls randomness. Higher values increase diversity, lower values make sampling more deterministic. | 1.0 |
| `top_k` | Limits sampling to the top k most likely tokens. | 200 |
| `top_p` | Nucleus sampling parameter. Only tokens with cumulative probability < top_p are considered. | 0.0 |
| `repetition_penalty` | Penalizes tokens that have already appeared in the generated text. | 1.0 |
| `invalid_slices` | Token ranges to exclude from sampling. | [] |
| `end_tokens` | Tokens that signal the end of generation. | [] |

Sources: [sat/generation/sampling_strategies/base_strategy.py:53-65]()

### Top-K and Top-P Filtering

The `top_k_logits` function is a core component that implements both top-K and top-P (nucleus) sampling:

- **Top-K**: Restricts the possible next tokens to the K most likely ones
- **Top-P**: Restricts the possible tokens to the smallest set whose cumulative probability exceeds P

This function is used by both the `BaseStrategy` and `BeamSearchStrategy` classes.

Sources: [sat/generation/sampling_strategies/base_strategy.py:18-50]()

### Implementation Details

The `forward` method of `BaseStrategy` processes logits and selects the next token:

1. Applies repetition penalty to tokens that already appeared in the generated sequence
2. Filters out invalid tokens
3. Applies temperature scaling
4. Performs top-K and top-P filtering
5. Samples the next token using multinomial sampling
6. Broadcasts the selected token in distributed settings

Sources: [sat/generation/sampling_strategies/base_strategy.py:71-99]()

## Beam Search Strategy

The `BeamSearchStrategy` implements beam search, a more sophisticated sampling method that:

- Maintains multiple candidate sequences (beams) at each step
- Scores each candidate based on its cumulative log probability
- Can apply length normalization and repetition penalties
- Supports n-gram repetition blocking
- Can terminate early when the best beams remain unchanged for several iterations

```mermaid
flowchart TD
    logits["Raw Logits"] --> FilterAndScore["Filter and Score Continuations"]
    FilterAndScore --> SelectTop["Select Top Continuations"]
    SelectTop --> SplitContinuations{"Is End Token?"}
    SplitContinuations -->|"Yes"| AddEndBeam["Add to End Beams"]
    SplitContinuations -->|"No"| AddContinueBeam["Add to Continue Beams"]
    AddEndBeam --> CheckDone["Check if Done"]
    AddContinueBeam --> PrepareForNext["Prepare for Next Iteration"]
    
    subgraph "Internal Bookkeeping"
        EndBeams["End Beams Cache"]
        EndScores["End Beam Scores"]
        ContinueBeams["Continue Beams"]
        ContinueScores["Continue Scores"]
        NGramBans["N-gram Ban Cache"]
    end
    
    AddEndBeam --> EndBeams
    AddEndBeam --> EndScores
    AddContinueBeam --> ContinueBeams
    AddContinueBeam --> ContinueScores
    AddContinueBeam --> NGramBans
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_beams` | Number of beams to maintain during search | Required |
| `length_penalty` | Penalty factor for sequence length | 1.0 |
| `temperature` | Controls randomness in scoring | 1.0 |
| `top_k` | Limits sampling to the top k most likely tokens | 0 |
| `top_p` | Nucleus sampling parameter | 0.0 |
| `consider_end` | Whether to consider end beams in final output | True |
| `end_tokens` | Tokens that signal the end of generation | [] |
| `invalid_slices` | Token ranges to exclude from sampling | [] |
| `no_repeat_ngram_size` | Size of n-grams that shouldn't repeat | 0 |
| `repetition_penalty` | Penalizes tokens that have already appeared | 1.0 |
| `stop_n_iter_unchanged` | Stop if best beams unchanged for this many iterations | 10 |

Sources: [sat/generation/sampling_strategies/beam_search_strategy.py:15-39]()

### Beam Management

The `BeamSearchStrategy` maintains two sets of beams:

1. **Continue beams**: Active sequences still being extended
2. **End beams**: Completed sequences that have generated an end token

Beams are scored based on their log probability, with adjustments for length using the `length_penalty` parameter. The `_add_end_beams` method manages the addition of completed sequences to the end beams cache, maintaining them in sorted order by score.

Sources: [sat/generation/sampling_strategies/beam_search_strategy.py:50-73]()

### Implementation Details

The `forward` method of `BeamSearchStrategy` implements the beam search algorithm:

1. Processes logits with repetition penalties and filters invalid tokens
2. Computes scores for all possible next tokens
3. Selects the highest-scoring continuations
4. Separates continuations into end beams and continue beams
5. Updates internal state for the next iteration
6. Checks if the search should terminate

The `finalize` method returns the best sequences when generation is complete, either returning the highest-scoring end beams (if `consider_end=True`) or the active beams.

Sources: [sat/generation/sampling_strategies/beam_search_strategy.py:75-173]()

## Integration with Model Parallelism

Both sampling strategies integrate with SAT's model parallelism system:

- They use `get_model_parallel_world_size()`, `get_model_parallel_src_rank()`, and `get_model_parallel_group()` to coordinate sampling across multiple devices
- In distributed settings, the sampled tokens are broadcast from the source rank to ensure consistency across all devices

This integration allows the sampling strategies to work efficiently in distributed training and inference scenarios.

Sources: [sat/generation/sampling_strategies/base_strategy.py:94-95](), [sat/generation/sampling_strategies/beam_search_strategy.py:114-115](), [sat/mpu/initialize.py:130-155]()

## Usage in the Generation Pipeline

```mermaid
flowchart LR
    subgraph "Text Generation Pipeline"
        Input["Input Prompt"] --> Model["Forward Pass"]
        Model --> Logits["Raw Logits"]
        Logits --> Strategy["Sampling Strategy"]
        Strategy --> NextToken["Next Token"]
        NextToken --> Update["Update Sequence"]
        Update -->|"Loop until done"| Model
    end
    
    subgraph "Strategy Selection"
        SimpleGen["Simple Generation"] --> BaseStrategy["BaseStrategy"]
        HighQualityGen["High-quality Generation"] --> BeamSearch["BeamSearchStrategy"]
    end
    
    Strategy --- Strategy Selection
```

The sampling strategies are used in the autoregressive generation process:

1. The model produces logits for the next token based on the current sequence
2. The sampling strategy selects the next token based on those logits
3. The selected token is appended to the sequence
4. This process repeats until an end condition is met (end token, max length, etc.)

The choice of sampling strategy depends on the generation requirements:
- `BaseStrategy` provides a simpler, faster approach suitable for interactive or creative generation
- `BeamSearchStrategy` provides higher quality output at the cost of increased computation, suitable for applications requiring more coherent or precise text

Sources: [sat/generation/sampling_strategies/base_strategy.py](), [sat/generation/sampling_strategies/beam_search_strategy.py]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm/chat_sat.py](examples/chatglm/chat_sat.py)
- [examples/gpt2/README.md](examples/gpt2/README.md)
- [examples/gpt2/inference_gpt2.py](examples/gpt2/inference_gpt2.py)
- [examples/gpt2/transform_param.py](examples/gpt2/transform_param.py)
- [examples/llama/README.md](examples/llama/README.md)
- [examples/llama/chat_sat.py](examples/llama/chat_sat.py)
- [examples/llama/transform_param.py](examples/llama/transform_param.py)
- [sat/model/official/chatglm_model.py](sat/model/official/chatglm_model.py)
- [sat/model/official/gpt2_model.py](sat/model/official/gpt2_model.py)
- [sat/model/official/llama_model.py](sat/model/official/llama_model.py)

</details>



This page documents the various model architectures implemented in the SwissArmyTransformer (SAT) framework. It focuses on how specific model families are implemented using the base architecture and mixin system described in the [Core Architecture](#2) section.

## Model Implementation Pattern

SAT implements different model architectures by extending the `BaseModel` class and applying model-specific mixins. This pattern allows for flexible implementation of various model families while reusing common transformer components.

```mermaid
graph TD
    subgraph "Base Architecture"
        BaseModel["BaseModel"]
        BaseMixin["BaseMixin"]
    end
    
    subgraph "Model Implementations"
        LLaMAModel["LLaMAModel"] --> BaseModel
        ChatGLMModel["ChatGLMModel"] --> BaseModel
        GPT2Model["GPT2Model"] --> BaseModel
        VisionModels["Vision Models"] --> BaseModel
        OtherModels["Other Models"] --> BaseModel
    end
    
    subgraph "Model-Specific Mixins"
        RotaryMixin["RotaryMixin"] --> BaseMixin
        LMMixin["LMMixin"] --> BaseMixin
        LLaMAMlpMixin["LLaMAMlpMixin"] --> BaseMixin
        ChatGLMFinalMixin["ChatGLMFinalMixin"] --> BaseMixin
        ChatGLMAttnMixin["ChatGLMAttnMixin"] --> BaseMixin
        ChatGLMLayerMixin["ChatGLMLayerMixin"] --> BaseMixin
        GPT2FinalMixin["GPT2FinalMixin"] --> BaseMixin
    end
    
    LLaMAModel --> RotaryMixin
    LLaMAModel --> LMMixin
    LLaMAModel --> LLaMAMlpMixin
    
    ChatGLMModel --> ChatGLMFinalMixin
    ChatGLMModel --> ChatGLMAttnMixin
    ChatGLMModel --> ChatGLMLayerMixin
    
    GPT2Model --> GPT2FinalMixin
```

Sources: 
- [sat/model/official/llama_model.py:91-113]()
- [sat/model/official/chatglm_model.py:165-178]()
- [sat/model/official/gpt2_model.py:19-24]()

## LLaMA Models

The LLaMA model implementation in SAT follows the architecture of Meta's LLaMA large language models (v1 and v2).

### Architecture Components

LLaMAModel extends BaseModel with the following key components:

1. **RotaryMixin**: Implements rotary position embeddings for attention
2. **LMMixin**: Adds a language modeling head via ColumnParallelLinear
3. **LLaMAMlpMixin**: Implements the gated MLP architecture in LLaMA

```mermaid
flowchart TD
    subgraph "LLaMAModel Initialization"
        init["LLaMAModel.__init__"]
        baseInit["BaseModel.__init__"]
        addRotary["add_mixin('rotary', RotaryMixin)"]
        addLM["add_mixin('lm', LMMixin)"]
        addMLP["add_mixin('mlp', LLaMAMlpMixin)"]
        
        init --> baseInit
        init --> addRotary
        init --> addLM
        init --> addMLP
    end
    
    subgraph "RotaryMixin"
        rotaryEmb["FastRotaryEmbedding"]
        attForward["attention_forward"]
        
        rotaryEmb --> attForward
    end
    
    subgraph "LMMixin"
        lmHead["lm_head (ColumnParallelLinear)"]
        finalForward["final_forward"]
        
        lmHead --> finalForward
    end
    
    subgraph "LLaMAMlpMixin"
        gateProj["gate_proj (ColumnParallelLinear)"]
        mlpForward["mlp_forward"]
        
        gateProj --> mlpForward
    end
    
    init --> rotaryEmb
    init --> lmHead
    init --> gateProj
```

Sources:
- [sat/model/official/llama_model.py:12-45]() (RotaryMixin)
- [sat/model/official/llama_model.py:47-68]() (LLaMAMlpMixin)
- [sat/model/official/llama_model.py:70-87]() (LMMixin)
- [sat/model/official/llama_model.py:91-113]() (LLaMAModel)

### Key Features

1. **RMSNorm Layer Normalization**: Uses RMSNorm instead of traditional LayerNorm
2. **SiLU Activation Function**: Uses SiLU (Sigmoid Linear Unit) as the activation function
3. **Rotary Position Embeddings**: Implements rotary position embeddings for better handling of positional information
4. **Gated MLP**: Implements the gated MLP architecture used in LLaMA

### LLaMA Loading Example

The SAT framework provides utilities for loading LLaMA models from HuggingFace-compatible formats:

```python
model, model_args = AutoModel.from_pretrained('llama-7b', args=argparse.Namespace(
    fp16=True,
    skip_init=True,
    use_gpu_initialization=True,
))
```

Sources:
- [examples/llama/chat_sat.py:43-47]()
- [examples/llama/transform_param.py:1-104]() (parameter transformation utilities)

## ChatGLM Models

The ChatGLM implementation in SAT supports the series of bilingual (Chinese-English) chat models developed by THUDM.

### Architecture Components

ChatGLMModel extends BaseModel with the following key components:

1. **ChatGLMFinalMixin**: Adds a language modeling head
2. **ChatGLMAttnMixin**: Implements attention with rotary embeddings
3. **ChatGLMLayerMixin**: Implements layer-specific behavior

```mermaid
flowchart TD
    subgraph "ChatGLMModel Initialization"
        init["ChatGLMModel.__init__"]
        baseInit["BaseModel.__init__"]
        addFinal["add_mixin('chatglm-final', ChatGLMFinalMixin)"]
        addAttn["add_mixin('chatglm-attn', ChatGLMAttnMixin)"]
        addLayer["add_mixin('chatglm-layer', ChatGLMLayerMixin)"]
        
        init --> baseInit
        init --> addFinal
        init --> addAttn
        init --> addLayer
    end
    
    subgraph "ChatGLMAttnMixin"
        rotaryEmb["RotaryEmbedding"]
        attForward["attention_forward"]
        applyRotary["apply_rotary_pos_emb_index"]
        
        rotaryEmb --> attForward
        attForward --> applyRotary
    end
    
    subgraph "ChatGLMFinalMixin"
        lmHead["lm_head (ColumnParallelLinear)"]
        finalForward["final_forward"]
        
        lmHead --> finalForward
    end
    
    subgraph "ChatGLMLayerMixin"
        layerForward["layer_forward"]
        inputLayerNorm["input_layernorm"]
        attentionBlock["attention"]
        postAttentionLayerNorm["post_attention_layernorm"]
        mlpBlock["mlp"]
        
        layerForward --> inputLayerNorm
        layerForward --> attentionBlock
        layerForward --> postAttentionLayerNorm
        layerForward --> mlpBlock
    end
    
    init --> rotaryEmb
    init --> lmHead
    init --> layerForward
```

Sources:
- [sat/model/official/chatglm_model.py:22-39]() (ChatGLMFinalMixin)
- [sat/model/official/chatglm_model.py:41-106]() (ChatGLMAttnMixin)
- [sat/model/official/chatglm_model.py:108-163]() (ChatGLMLayerMixin)
- [sat/model/official/chatglm_model.py:165-178]() (ChatGLMModel)

### Key Features

1. **Custom Attention Mechanism**: Implements specialized attention with rotary position embeddings
2. **Two-dimensional Position IDs**: Uses 2D position IDs for better handling of context and response positions
3. **Specialized Masking Logic**: Implements custom masking for dialog generation
4. **GELU Activation**: Uses the GELU activation function

### ChatGLM Usage Example

```python
# Load and initialize ChatGLM model
model, model_args = AutoModel.from_pretrained('chatglm-6b', args=argparse.Namespace(
    fp16=True,
    skip_init=True,
    use_gpu_initialization=True,
))
model = model.eval()
model.add_mixin('auto-regressive', CachedAutoregressiveMixin())

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
```

Sources:
- [examples/chatglm/chat_sat.py:133-141]()

## GPT-2 Model

SAT also implements the GPT-2 architecture, which is a widely used causal language model.

### Architecture Components

GPT2Model extends BaseModel with:

1. **GPT2FinalMixin**: Adds a language modeling head
2. **Standard Position Embeddings**: Uses the base position embeddings from BaseModel

```mermaid
flowchart TD
    subgraph "GPT2Model Initialization"
        init["GPT2Model.__init__"]
        baseInit["BaseModel.__init__"]
        addFinal["add_mixin('gpt2-final', GPT2FinalMixin)"]
        
        init --> baseInit
        init --> addFinal
    end
    
    subgraph "GPT2FinalMixin"
        lmHead["lm_head (Linear)"]
        finalForward["final_forward"]
        
        lmHead --> finalForward
    end
    
    subgraph "BaseModel Components"
        wordEmb["word_embeddings"]
        posEmb["position_embeddings"]
        attention["attention"]
        mlp["mlp"]
        
        wordEmb --> attention
        posEmb --> attention
        attention --> mlp
    end
    
    init --> lmHead
    baseInit --> wordEmb
    baseInit --> posEmb
    baseInit --> attention
    baseInit --> mlp
```

Sources:
- [sat/model/official/gpt2_model.py:11-17]() (GPT2FinalMixin)
- [sat/model/official/gpt2_model.py:19-24]() (GPT2Model)

### Key Features

1. **Standard Self-attention**: Uses standard self-attention mechanism
2. **GELU New Activation**: Uses the "new" GELU activation function
3. **Simple Architecture**: Simpler than newer models like LLaMA and ChatGLM

## Model Parameter Transformation

SAT provides utilities for transforming model parameters from other frameworks (like HuggingFace Transformers) to the SAT format.

```mermaid
flowchart LR
    subgraph "Parameter Transformation Process"
        huggingModel["HuggingFace Model"]
        swissModel["SAT Model"]
        transformFunc["transform_weight()"]
        copyFunc["copy_layer_param()"]
        
        huggingModel -->|"weights"| transformFunc
        transformFunc -->|"transformed weights"| swissModel
        transformFunc -->|"calls"| copyFunc
        copyFunc -->|"copy weights layer by layer"| swissModel
    end
    
    subgraph "Model Components"
        wordEmb["word_embeddings"]
        posEmb["position_embeddings"]
        attention["attention.query_key_value"]
        dense["attention.dense"]
        mlp["mlp layers"]
        lmHead["lm_head"]
        
        wordEmb --> attention
        posEmb --> attention
        attention --> dense
        dense --> mlp
        mlp --> lmHead
    end
    
    transformFunc --> wordEmb
    transformFunc --> posEmb
    transformFunc --> attention
    transformFunc --> dense
    transformFunc --> mlp
    transformFunc --> lmHead
```

The transformation process typically involves:

1. Creating an appropriately configured SAT model
2. Creating a HuggingFace model of the same architecture
3. Copying weights from the HuggingFace model to the SAT model, with appropriate reshaping
4. Validating the transformation by comparing outputs

### Example transformation utilities

For LLaMA:
```python
def copy_transformer_layer(src, dst):
    new_weight = torch.cat([src.self_attn.q_proj.weight.data, src.self_attn.k_proj.weight.data, src.self_attn.v_proj.weight.data], 0)
    dst.attention.query_key_value.weight.data = new_weight
    copy_layer_param(src.self_attn.o_proj, dst.attention.dense)
    copy_layer_param(src.mlp.up_proj, dst.mlp.dense_h_to_4h)
    copy_layer_param(src.mlp.gate_proj, dst.mlp.dense_h_to_4h_gate)
    copy_layer_param(src.mlp.down_proj, dst.mlp.dense_4h_to_h)
    copy_layer_param(src.input_layernorm, dst.input_layernorm)
    copy_layer_param(src.post_attention_layernorm, dst.post_attention_layernorm)
```

For GPT-2:
```python
def copy_transformer_layer_wo_ln(src, dst):
    new_weight = src.attn.c_attn.weight.data.transpose(0, 1)
    dst.attention.query_key_value.weight.data = new_weight
    new_bias = src.attn.c_attn.bias.data
    dst.attention.query_key_value.bias.data = new_bias
    copy_linear_to_conv1d(src.attn.c_proj, dst.attention.dense)
    copy_linear_to_conv1d(src.mlp.c_fc, dst.mlp.dense_h_to_4h)
    copy_linear_to_conv1d(src.mlp.c_proj, dst.mlp.dense_4h_to_h)
```

Sources:
- [examples/llama/transform_param.py:54-85]() (LLaMA parameter transformation)
- [examples/gpt2/transform_param.py:61-110]() (GPT-2 parameter transformation)

## Model Usage Patterns

All model implementations in SAT follow a common usage pattern for inference and generation:

1. **Load the model**: Use `AutoModel.from_pretrained()` to load a model
2. **Add mixins if needed**: Add mixins like `CachedAutoregressiveMixin` for efficient generation
3. **Prepare inputs**: Tokenize input text and prepare position IDs and attention masks
4. **Run inference**: Pass the prepared inputs to the model
5. **Post-process outputs**: Decode the model outputs if needed

### Summary of Supported Model Architectures

| Model Family | Description | Key Features |
|--------------|-------------|--------------|
| LLaMA | Meta's LLaMA v1/v2 models | Rotary position embeddings, SiLU activation, RMSNorm |
| ChatGLM | Bilingual chat models | 2D position IDs, specialized masking, rotary embeddings |
| GPT-2 | Standard causal language model | Simple architecture, GELU activation |
| Vision Models | Vision Transformer models | Vision-specific architectures |
| Other Text Models | BERT, RoBERTa, T5, etc. | Various encoder and encoder-decoder architectures |

Sources:
- [examples/llama/chat_sat.py:8-55]() (LLaMA usage example)
- [examples/chatglm/chat_sat.py:70-120]() (ChatGLM usage example)
- [examples/gpt2/inference_gpt2.py:6-30]() (GPT-2 usage example)

---

# Page: ChatGLM Family

# ChatGLM Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm/README.md](examples/chatglm/README.md)
- [examples/chatglm/chat.py](examples/chatglm/chat.py)
- [examples/chatglm/chat_model.py](examples/chatglm/chat_model.py)
- [examples/chatglm/finetune_chatglm.py](examples/chatglm/finetune_chatglm.py)
- [examples/chatglm/inference_adgen.py](examples/chatglm/inference_adgen.py)
- [examples/chatglm/inference_chatglm.py](examples/chatglm/inference_chatglm.py)
- [examples/chatglm/scripts/finetune_adgen_lora.sh](examples/chatglm/scripts/finetune_adgen_lora.sh)
- [examples/chatglm/scripts/finetune_adgen_ptuning.sh](examples/chatglm/scripts/finetune_adgen_ptuning.sh)
- [examples/chatglm/transform_param.py](examples/chatglm/transform_param.py)
- [examples/chatglm2/transform_param_newmlp.py](examples/chatglm2/transform_param_newmlp.py)
- [examples/chatglm3/README.md](examples/chatglm3/README.md)
- [examples/chatglm3/chat_sat.py](examples/chatglm3/chat_sat.py)
- [examples/chatglm3/transform_param.py](examples/chatglm3/transform_param.py)
- [sat/model/official/chatglm2_model.py](sat/model/official/chatglm2_model.py)
- [sat/model/official/chatglm3_model.py](sat/model/official/chatglm3_model.py)
- [sat/model/position_embedding/rotary_embeddings_original.py](sat/model/position_embedding/rotary_embeddings_original.py)

</details>



This page provides an overview of the ChatGLM family of models implemented in the SwissArmyTransformer (SAT) framework. The ChatGLM family consists of a series of large language models developed by THUDM, featuring specialized architectures and optimizations for chat applications. This document covers the implementation details, architecture, and usage patterns within SAT.

For information about other model implementations in SAT, see [Model Implementations](#5) and for specific details about fine-tuning these models, see [Fine-tuning Approaches](#7).

## Model Versions

The ChatGLM family in SAT includes the following versions:

| Model | Description | Key Features |
|-------|-------------|--------------|
| ChatGLM | Original model with 6B parameters | GLM architecture, bi-directional attention |
| ChatGLM2 | Second-generation with improved performance | SwiGLU activation, RMSNorm, interleaved rotary embeddings |
| ChatGLM3 | Third-generation with extended capabilities | Similar to ChatGLM2 with enhanced context length, configurable rotary base scale |

Sources: [sat/model/official/chatglm2_model.py:86-96](), [sat/model/official/chatglm3_model.py:86-93](), [examples/chatglm/README.md]()

## Architecture Overview

The ChatGLM models follow a transformer-based architecture with specialized components optimized for chat and instruction-following capabilities.

```mermaid
graph TD
    subgraph "ChatGLM Model Architecture"
        Input["Input Tokens"] --> Embeddings["Word Embeddings"]
        Embeddings --> TransformerBlock["Transformer Blocks"]
        TransformerBlock --> LMHead["LM Head\n(ChatGLMFinalMixin)"]
        LMHead --> Output["Output Logits"]
        
        subgraph "Transformer Block Details"
            Attn["Attention\n(ChatGLMAttnMixin)"] --> AttnOut["Attention Output"]
            AttnOut --> LayerNorm1["LayerNorm/RMSNorm"]
            LayerNorm1 --> MLP["MLP\n(SwiGLUMixin)"]
            MLP --> LayerNorm2["LayerNorm/RMSNorm"]
        end
        
        TransformerBlock -.- Attn
    end
    
    subgraph "Attention Components"
        QKV["QKV Projection"] --> Q["Query"]
        QKV --> K["Key"]
        QKV --> V["Value"]
        
        Q --> RotaryEmb["Rotary Position Embeddings"]
        K --> RotaryEmb
        
        RotaryEmb --> AttentionScores["Attention Scores"]
        V --> AttentionOut["Attention Output"]
        AttentionScores --> AttentionOut
    end
```

Sources: [sat/model/official/chatglm2_model.py:12-57](), [sat/model/official/chatglm3_model.py:12-57]()

## Key Components

### ChatGLM Attention

ChatGLM models utilize a specialized attention mechanism with rotary positional embeddings, implemented through the `ChatGLM2AttnMixin` and `ChatGLM3AttnMixin` classes.

```mermaid
flowchart LR
    subgraph "ChatGLM Attention Mechanism"
        Hidden["Hidden States"] --> QKV["query_key_value Projection"]
        QKV --> Split["Split into Q, K, V"]
        Split --> |"Query"| Rotary["Rotary Embeddings\n(FastRotaryEmbedding)"]
        Split --> |"Key"| Rotary
        Split --> |"Value"| AttentionFn
        
        Rotary --> AttentionFn["attention_fn"]
        
        AttentionFn --> Combine["Combine Attention Outputs"]
        Combine --> Dense["Dense Projection"]
        Dense --> Output["Output"]
        
        PastKV["past_key_values\n(for generation)"] -.-> AttentionFn
        Mask["Attention Mask"] -.-> AttentionFn
    end
```

Key features:
- QKV projection with a single linear layer
- Rotary positional embeddings applied to query and key
- Support for caching past key/values for efficient generation
- Flexible attention mask handling for auto-regressive generation

Sources: [sat/model/official/chatglm2_model.py:12-57](), [sat/model/official/chatglm3_model.py:12-57](), [sat/model/position_embedding/rotary_embeddings_original.py:4-89]()

### SwiGLU Activation

ChatGLM2 and ChatGLM3 use the SwiGLU activation function in their MLP layers, which is implemented through the `SwiGLUMixin` class.

```mermaid
flowchart LR
    subgraph "SwiGLU Implementation"
        Input["Hidden States"] --> Linear1["dense_h_to_4h\n(Linear Projection 1)"]
        Input --> Linear2["dense_h_to_4h_gate\n(Linear Projection 2)"]
        
        Linear1 --> Activation["SiLU Activation\n(F.silu)"]
        Linear2 --> Multiplication["Element-wise Multiplication"]
        Activation --> Multiplication
        
        Multiplication --> LinearOut["dense_4h_to_h\n(Output Projection)"]
        LinearOut --> Output["Output"]
    end
```

Key features:
- Two parallel linear projections
- SiLU activation function (F.silu)
- Element-wise multiplication of the two paths
- Output projection back to hidden dimension

Sources: [sat/model/official/chatglm2_model.py:59-82](), [sat/model/official/chatglm3_model.py:59-82]()

### Model Configuration Differences

The table below highlights the key differences in the configuration of the ChatGLM model variants:

| Feature | ChatGLM | ChatGLM2 | ChatGLM3 |
|---------|---------|----------|----------|
| Normalization | LayerNorm | RMSNorm | RMSNorm |
| Position Embeddings | Learnable | Rotary only | Rotary only |
| Activation | GELU | SiLU | SiLU |
| MLP Implementation | Standard | SwiGLU | SwiGLU |
| LayerNorm Order | Post | Pre | Pre |
| Rotary Base Scale | Fixed | Fixed | Configurable |

Sources: [sat/model/official/chatglm2_model.py:86-96](), [sat/model/official/chatglm3_model.py:86-93]()

## Chat Interface and Generation

The ChatGLM models are designed for conversational AI applications and include specialized chat interfaces and generation functions.

```mermaid
flowchart TD
    subgraph "ChatGLM Generation Pipeline"
        Input["User Input"] --> Tokenization["Tokenization\n(AutoTokenizer)"]
        Tokenization --> Prompt["Process Prompt + History"]
        Prompt --> ModelForward["Model Forward Pass\n(with attention caching)"]
        ModelForward --> Generation["Auto-regressive Generation\n(filling_sequence)"]
        Generation --> SamplingStrategy["Sampling Strategy\n(Top-p, Temperature)"]
        SamplingStrategy --> OutputTokens["Output Tokens"]
        OutputTokens --> Detokenization["Detokenization"]
        Detokenization --> FormatResponse["Format Response"]
        FormatResponse --> FinalOutput["Final Output"]
    end
```

Key components:
- ChatModel class implementing the Hugging Face GenerationMixin
- Support for conversation history management
- Flexible sampling strategies (top-p, temperature, etc.)
- Response processing for formatting and cleanup

Sources: [examples/chatglm/chat_model.py:29-189](), [examples/chatglm3/chat_sat.py:10-75]()

## Fine-tuning Capabilities

The ChatGLM family supports various parameter-efficient fine-tuning techniques to adapt the models to specific tasks with minimal computational resources.

```mermaid
flowchart LR
    subgraph "ChatGLM Fine-tuning Options"
        ChatGLM["ChatGLM Base Model"] --> PTuning["P-Tuning v2\n(PTuningV2Mixin)"]
        ChatGLM --> LoRA["LoRA\n(LoraMixin)"]
        ChatGLM --> FullFT["Full Fine-tuning"]
        
        PTuning --> TrainingLoop["Training Loop\n(training_main)"]
        LoRA --> TrainingLoop
        FullFT --> TrainingLoop
        
        TrainingLoop --> FTModel["Fine-tuned Model"]
        FTModel --> Inference["Inference\n(generate)"]
    end
```

Key fine-tuning approaches:
- P-Tuning v2: Adds trainable prefix tokens with a small number of parameters
- LoRA: Low-rank adaptation of weight matrices in attention and MLP layers
- Full Fine-tuning: Updates all model parameters

Sources: [examples/chatglm/finetune_chatglm.py:14-29](), [examples/chatglm/README.md:19-83]()

## Code Integration

The following diagram shows how the ChatGLM family integrates with the broader SAT framework:

```mermaid
graph TD
    subgraph "SAT Framework Integration"
        BaseModel["BaseModel"] --> ChatGLMModel["ChatGLMModel"]
        BaseModel --> ChatGLM2Model["ChatGLM2Model"]
        BaseModel --> ChatGLM3Model["ChatGLM3Model"]
        
        subgraph "Mixins"
            BaseMixin["BaseMixin"] --> ChatGLMFinalMixin["ChatGLMFinalMixin"]
            BaseMixin --> ChatGLM2AttnMixin["ChatGLM2AttnMixin"]
            BaseMixin --> ChatGLM3AttnMixin["ChatGLM3AttnMixin"]
            BaseMixin --> SwiGLUMixin["SwiGLUMixin"]
        end
        
        ChatGLMModel --> ChatModel["ChatModel (Generation Interface)"]
        ChatGLM2Model --> ChatModel
        ChatGLM3Model --> ChatModel
        
        ChatGLMModel --> FineTuneModel["FineTuneModel"]
        FineTuneModel --> PTuningV2Mixin["PTuningV2Mixin"]
        FineTuneModel --> LoraMixin["LoraMixin"]
    end
```

Sources: [sat/model/official/chatglm2_model.py:86-96](), [sat/model/official/chatglm3_model.py:86-93](), [examples/chatglm/chat_model.py:29-48](), [examples/chatglm/finetune_chatglm.py:14-29]()

## Usage Examples

### Basic Chat Interaction

```python
from sat import AutoModel
from transformers import AutoTokenizer
from sat.model.mixins import CachedAutoregressiveMixin

# Load model and tokenizer
model, args = AutoModel.from_pretrained('chatglm-6b', args=args)
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)

# Add caching for efficient generation
model.add_mixin('auto-regressive', CachedAutoregressiveMixin())

# Chat interaction
response, history = model.chat(tokenizer, "你好", history=[])
print(response)
```

Sources: [examples/chatglm/chat.py:10-22]()

### Fine-tuning with LoRA

```python
# Define fine-tuning model
class FineTuneModel(ChatGLMModel):
    def __init__(self, args, transformer=None, **kw_args):
        super().__init__(args, transformer=transformer, **kw_args)
        if args.use_lora:
            self.add_mixin("lora", LoraMixin(args.num_layers, args.lora_rank), reinit=True)

# Load and prepare for fine-tuning
model, args = FineTuneChat.from_pretrained("chatglm-6b", args, FineTuneModel)
model.disable_untrainable_params()  # Freeze base model parameters
```

Sources: [examples/chatglm/finetune_chatglm.py:14-46](), [examples/chatglm/scripts/finetune_adgen_lora.sh:1-59]()

## Model Conversion

SAT provides utilities for converting Hugging Face ChatGLM models to the SAT format:

```python
# Convert Hugging Face model to SAT format
def transform_weight(hugging_model, swiss_model):
    # Copy embeddings
    copy_layer_param(hugging_model.transformer.word_embeddings, swiss_model.transformer.word_embeddings)
    
    # Copy transformer layers
    for src_l, dst_l in zip(hugging_model.transformer.layers, swiss_model.transformer.layers):
        copy_transformer_layer_wo_ln(src_l, dst_l)
    
    # Copy final layer norm and LM head
    copy_layer_norm(hugging_model, swiss_model)
    copy_layer_param(hugging_model.lm_head, model.mixins['chatglm-final'].lm_head)
```

Sources: [examples/chatglm/transform_param.py:60-104](), [examples/chatglm2/transform_param_newmlp.py:39-72](), [examples/chatglm3/transform_param.py:41-74]()

---

# Page: Vision Models

# Vision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clip/README.md](examples/clip/README.md)
- [examples/clip/clip_finetune_model.py](examples/clip/clip_finetune_model.py)
- [examples/clip/finetune_clip_cifar10wp.py](examples/clip/finetune_clip_cifar10wp.py)
- [examples/clip/scripts/finetune_cifar10wp.sh](examples/clip/scripts/finetune_cifar10wp.sh)
- [examples/vit/README.md](examples/vit/README.md)
- [examples/vit/config/vit_base_config.py](examples/vit/config/vit_base_config.py)
- [examples/vit/finetune_vit_cifar10.py](examples/vit/finetune_vit_cifar10.py)
- [examples/vit/scripts/finetune_cifar10.sh](examples/vit/scripts/finetune_cifar10.sh)
- [examples/vit/transform_param.py](examples/vit/transform_param.py)
- [examples/vit/vit_ft_model.py](examples/vit/vit_ft_model.py)
- [sat/model/official/vit_model.py](sat/model/official/vit_model.py)

</details>



This document provides an overview of the vision models implemented in the SwissArmyTransformer (SAT) framework, including their architectures, implementation details, and usage patterns. This page focuses specifically on transformer-based computer vision models such as Vision Transformer (ViT) and CLIP. For information about text-based models, see [Text Models](#5.3).

## Overview of Vision Models in SAT

SAT implements several vision transformer models that follow a similar architectural pattern with specific adaptations for different use cases. The primary vision models in the framework include:

1. **Vision Transformer (ViT)** - A pure transformer architecture for image classification
2. **CLIP (Contrastive Language-Image Pre-training)** - A model that aligns visual and textual representations

Vision models in SAT are built on the same `BaseModel` foundation as other models in the framework, making them easily extensible through the mixin system.

Sources: [sat/model/official/vit_model.py](), [examples/clip/clip_finetune_model.py]()

## Vision Transformer (ViT) Architecture

The Vision Transformer segments an image into patches, processes them through a transformer encoder, and uses a classification token ([CLS]) for image classification tasks.

```mermaid
graph TD
    subgraph "ViT Model Architecture"
        InputImage["Input Image\n(B, C, H, W)"] --> PatchEmbedding["Patch Embedding\nImagePatchEmbeddingMixin"]
        PatchEmbedding --> TokensConcatenation["Concatenate with\n[CLS] token"]
        TokensConcatenation --> PosEmb["Position Embedding\nInterpolatedPositionEmbeddingMixin"]
        PosEmb --> TransformerLayers["Transformer Encoder\nLayers"]
        TransformerLayers --> CLSToken["Extract CLS Token\nRepresentation"]
        CLSToken --> ClassificationHead["Classification Head\nClsMixin"]
        ClassificationHead --> OutputLogits["Output Logits"]
    end
```

### Key Components of ViT

| Component | Description | Implementation Class |
|-----------|-------------|----------------------|
| Property Management | Stores image size, patch size, and sequence length | `ViTProperty` |
| Patch Embedding | Converts image patches to embeddings | `ImagePatchEmbeddingMixin` |
| Position Embedding | Provides position information to the model | `InterpolatedPositionEmbeddingMixin` |
| Classification | Processes [CLS] token for classification | `ClsMixin` |

The `ViTModel` class ties these components together, creating a complete vision transformer.

Sources: [sat/model/official/vit_model.py:105-126](), [sat/model/official/vit_model.py:24-102]()

### ViT Implementation Details

```mermaid
classDiagram
    class BaseModel{
        +forward()
        +get_mixin()
        +add_mixin()
    }
    class ViTModel{
        +transformer
        +property: ViTProperty
    }
    class ViTProperty{
        +image_size
        +patch_size
        +grid_size
        +num_patches
        +pre_len
        +post_len
        +seq_len
    }
    class ImagePatchEmbeddingMixin{
        +proj: Conv2d
        +word_embedding_forward()
    }
    class InterpolatedPositionEmbeddingMixin{
        +position_embedding_forward()
        +reinit()
    }
    class ClsMixin{
        +classifier: Linear
        +final_forward()
    }
    
    BaseModel <|-- ViTModel
    ViTModel *-- ViTProperty
    ViTModel o-- ImagePatchEmbeddingMixin
    ViTModel o-- InterpolatedPositionEmbeddingMixin
    ViTModel o-- ClsMixin
```

The ViT implementation contains several noteworthy features:

1. **Patch Embedding**: The `ImagePatchEmbeddingMixin` converts images into patches using a convolutional layer with kernel size and stride equal to the patch size.

2. **Position Embedding**: The `InterpolatedPositionEmbeddingMixin` supports two modes:
   - Offline mode: Position embeddings are pre-computed
   - Online mode: Position embeddings are interpolated during forward pass

3. **Resolution Adaptation**: The `reinit()` method in the position embedding mixin allows adaptation to different image resolutions through interpolation.

Sources: [sat/model/official/vit_model.py:40-59](), [sat/model/official/vit_model.py:62-93]()

## CLIP Model

CLIP (Contrastive Language-Image Pre-training) consists of two encoders—one for images and one for text—that are trained to align visual and textual representations in a shared embedding space.

```mermaid
graph TD
    subgraph "CLIP Architecture"
        ImageInput["Image Input"] --> ImageEncoder["Image Encoder\n(ViT-based)"]
        TextInput["Text Input"] --> TextEncoder["Text Encoder\n(Transformer-based)"]
        
        ImageEncoder --> ImageEmb["Image Embeddings"]
        TextEncoder --> TextEmb["Text Embeddings"]
        
        ImageEmb --> Normalize1["L2 Normalize"]
        TextEmb --> Normalize2["L2 Normalize"]
        
        Normalize1 --> SimilarityMatrix["Compute Similarity Matrix"]
        Normalize2 --> SimilarityMatrix
        
        SimilarityMatrix --> ScaledLogits["Scale Logits"]
        ScaledLogits --> ContrastiveLoss["Contrastive Loss"]
    end
```

For fine-tuning purposes, SAT provides specialized CLIP implementations:

1. `CLIP_finetune`: A wrapper that adds a classification head to the CLIP image encoder
2. `CLIP_wp`: A version of CLIP that freezes certain parameters while fine-tuning with text prompts

Sources: [examples/clip/clip_finetune_model.py:4-33]()

## Using Vision Models

### Loading Pre-trained Models

SAT includes utilities to transform pre-trained weights from other frameworks (like timm for ViT or Hugging Face for CLIP) into the SAT format.

```mermaid
flowchart LR
    subgraph "Pre-trained Model Loading"
        ExternalWeights["External Pre-trained\nWeights (timm, HF)"] --> TransformParams["Transform Parameters\n(transform_param.py)"]
        TransformParams --> SATModel["SAT Vision Model"]
    end
```

The transformation process involves:
1. Creating a SAT model instance
2. Loading weights from the external format
3. Mapping weights to the SAT model structure
4. Verifying correctness through test runs
5. Saving the transformed model

Sources: [examples/vit/transform_param.py](), [examples/clip/README.md:5-11]()

### Fine-tuning Vision Models

SAT provides a flexible pipeline for fine-tuning vision models on downstream tasks:

```mermaid
flowchart TD
    subgraph "Vision Model Fine-tuning Pipeline"
        PretrainedModel["Load Pre-trained\nModel"] --> CustomHead["Add/Replace\nClassification Head"]
        CustomHead --> DataLoading["Setup Data\nPipeline"]
        DataLoading --> Training["Train with\nDeepSpeed"]
        Training --> Evaluation["Evaluate\nAccuracy"]
        Evaluation --> SaveModel["Save\nCheckpoint"]
    end
```

Key files for fine-tuning include:
- For ViT: `finetune_vit_cifar10.py`
- For CLIP: `finetune_clip_cifar10wp.py`

These files demonstrate:
1. How to load pre-trained vision models
2. How to modify models for fine-tuning (e.g., adding new classification heads)
3. How to prepare vision data for training
4. How to train efficiently with DeepSpeed

Sources: [examples/vit/finetune_vit_cifar10.py](), [examples/clip/finetune_clip_cifar10wp.py]()

### Example: Fine-tuning ViT on CIFAR-10

The SAT repository includes a complete example of fine-tuning ViT on the CIFAR-10 dataset:

```mermaid
flowchart LR
    subgraph "ViT Fine-tuning on CIFAR-10"
        LoadPretrainedViT["Load Pre-trained\nViT-Base-Patch16"] --> AddFinetuneHead["Replace Classification\nHead (ViTFinetuneModel)"]
        AddFinetuneHead --> ResolutionAdapt["Adapt to New\nResolution (384x384)"]
        ResolutionAdapt --> PrepareCIFAR["Prepare CIFAR-10\nDataset"]
        PrepareCIFAR --> TrainModel["Train with\nDeepSpeed"]
        TrainModel --> EvaluateModel["Evaluate\n(98.38% Accuracy)"]
    end
```

This fine-tuning process is implemented in `finetune_vit_cifar10.py` and uses the `ViTFinetuneModel` class, which extends the base `ViTModel` with a new classification head for the target dataset.

The `init_function` in the fine-tuning script handles resolution adaptation through the `reinit` method of the position embedding mixin.

Sources: [examples/vit/finetune_vit_cifar10.py:77-82](), [examples/vit/vit_ft_model.py:6-17](), [examples/vit/README.md:7-13]()

### Example: Fine-tuning CLIP on CIFAR-10

SAT also provides examples for fine-tuning CLIP on classification tasks:

1. **Fine-tuning Image Encoder Only**: Traditional approach focused on the image encoder
2. **Fine-tuning with Prompts (WP)**: Using text prompts as class names

```mermaid
flowchart TD
    subgraph "CLIP WP Fine-tuning"
        LoadCLIP["Load Pre-trained\nCLIP"] --> FreezeText["Freeze Text Encoder\nParameters"]
        FreezeText --> PreparePrompts["Prepare Text Prompts\n(Class Names)"]
        PreparePrompts --> PrepareCIFAR["Prepare CIFAR-10\nImages"]
        PrepareCIFAR --> ForwardPass["Forward Pass Through\nBoth Encoders"]
        ForwardPass --> ComputeSimilarity["Compute Image-Text\nSimilarity"]
        ComputeSimilarity --> Train["Train with\nCross-Entropy Loss"]
    end
```

The whole-prompt (WP) approach leverages CLIP's ability to align image and text representations, using class names as text prompts. This often yields better results than fine-tuning the image encoder alone.

Sources: [examples/clip/finetune_clip_cifar10wp.py:76-79](), [examples/clip/clip_finetune_model.py:22-28](), [examples/clip/README.md:33-41]()

## Vision Model Performance

SAT's vision models achieve strong performance on standard benchmarks:

| Model | Dataset | Resolution | Accuracy |
|-------|---------|------------|----------|
| ViT-Base-Patch16-224-21k | CIFAR-10 | 384×384 | 98.38% |
| ViT-Base-Patch16-224-21k | ImageNet-1k | 224×224 | 79.95% |
| CLIP (Image Encoder) | CIFAR-10 | 224×224 | 94.02% |
| CLIP (Whole Prompt) | CIFAR-10 | 224×224 | 95.68% |

Sources: [examples/vit/README.md:13-16](), [examples/clip/README.md:31-41]()

## Implementation Notes

### Position Embedding Adaptation

The `InterpolatedPositionEmbeddingMixin` provides a key capability for working with various image resolutions. When adapting a pre-trained model to a new resolution:

1. The position embeddings for image patches are reshaped to a 2D grid
2. Bicubic interpolation is applied to resize to the new grid dimensions
3. The resized embeddings are flattened back to the sequence dimension
4. The embeddings are inserted between the prefix and suffix embeddings

This allows models pre-trained at one resolution to be used effectively at different resolutions.

Sources: [sat/model/official/vit_model.py:62-93]()

### Batch Processing for Vision Models

Vision models in SAT use a specific batch processing pattern:

1. Load image data and labels
2. Process images through patch embedding
3. Generate position IDs for the sequence
4. Create attention masks
5. Handle mixed precision if needed

This pattern is exemplified in the `get_batch` functions in fine-tuning scripts.

Sources: [examples/vit/finetune_vit_cifar10.py:17-49](), [examples/clip/finetune_clip_cifar10wp.py:15-63]()

## Conclusion

SAT provides comprehensive support for vision transformer models, including ViT and CLIP. These models can be efficiently loaded, fine-tuned, and deployed for various computer vision tasks, leveraging the flexibility and extensibility of the SwissArmyTransformer framework.

The mixin-based architecture allows for easy customization and adaptation of vision models, while the integrated DeepSpeed support facilitates efficient training on large datasets and models.

---

# Page: Text Models

# Text Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/bert/README.md](examples/bert/README.md)
- [examples/bert/finetune_bert_adapter_boolq.py](examples/bert/finetune_bert_adapter_boolq.py)
- [examples/bert/finetune_bert_boolq.py](examples/bert/finetune_bert_boolq.py)
- [examples/bert/inference_bert.py](examples/bert/inference_bert.py)
- [examples/bert/scripts/finetune_adapter_boolq.sh](examples/bert/scripts/finetune_adapter_boolq.sh)
- [examples/bert/scripts/finetune_boolq.sh](examples/bert/scripts/finetune_boolq.sh)
- [examples/bert/scripts/inference_bert.sh](examples/bert/scripts/inference_bert.sh)
- [examples/bert/transform_param.py](examples/bert/transform_param.py)
- [examples/roberta/README.md](examples/roberta/README.md)
- [examples/roberta/config/model_roberta_base.sh](examples/roberta/config/model_roberta_base.sh)
- [examples/roberta/config/model_roberta_large.sh](examples/roberta/config/model_roberta_large.sh)
- [examples/roberta/finetune_roberta_boolq.py](examples/roberta/finetune_roberta_boolq.py)
- [examples/roberta/inference_roberta.py](examples/roberta/inference_roberta.py)
- [examples/roberta/scripts/ds_config_ft.json](examples/roberta/scripts/ds_config_ft.json)
- [examples/roberta/scripts/finetune_superglue.sh](examples/roberta/scripts/finetune_superglue.sh)
- [examples/roberta/scripts/inference_roberta.sh](examples/roberta/scripts/inference_roberta.sh)
- [examples/roberta/transform_param.py](examples/roberta/transform_param.py)
- [examples/t5/config/config_t5_large.json](examples/t5/config/config_t5_large.json)
- [examples/t5/config/model_t5_large.sh](examples/t5/config/model_t5_large.sh)
- [examples/t5/finetune_t5.py](examples/t5/finetune_t5.py)
- [examples/t5/inference_t5.py](examples/t5/inference_t5.py)
- [examples/t5/scripts/config_t5_tmp.json](examples/t5/scripts/config_t5_tmp.json)
- [examples/t5/scripts/finetune_t5.sh](examples/t5/scripts/finetune_t5.sh)
- [examples/t5/scripts/generate_t5.sh](examples/t5/scripts/generate_t5.sh)
- [examples/t5/test_t5.py](examples/t5/test_t5.py)

</details>



This document provides an overview of the text-based transformer models available in the SwissArmyTransformer (SAT) framework. It covers BERT, RoBERTa, and T5 models, explaining their architectures, configuration parameters, parameter transformation process, and fine-tuning approaches. For information about vision models, see [Vision Models](#5.2).

## Overview of Text Models in SAT

The SwissArmyTransformer framework implements several popular text model architectures that serve as a foundation for various natural language processing tasks.

### Text Model Hierarchy

```mermaid
graph TD
    BaseModel["BaseModel"] --> BERT["BERT Models"]
    BaseModel --> RoBERTa["RoBERTa Models"]
    BaseModel --> T5["T5 Models"]
    
    BERT --> BERTBase["bert-base-uncased"]
    BERT --> BERTLarge["bert-large-uncased"]
    
    RoBERTa --> RoBERTaBase["roberta-base"]
    RoBERTa --> RoBERTaLarge["roberta-large"]
    
    T5 --> T5Large["t5-large"]
```

Sources: [examples/bert/transform_param.py](), [examples/roberta/transform_param.py](), [examples/t5/config/model_t5_large.sh]()

### Model Configuration Parameters

The following table summarizes the key configuration parameters for the text models implemented in SAT:

| Model | Layers | Hidden Size | Attention Heads | Vocab Size | Max Sequence Length |
|-------|--------|-------------|-----------------|------------|-------------------|
| bert-base-uncased | 12 | 768 | 12 | 30522 | 512 |
| bert-large-uncased | 24 | 1024 | 16 | 30522 | 512 |
| roberta-base | 12 | 768 | 12 | 50265 | 514 |
| roberta-large | 24 | 1024 | 16 | 50265 | 514 |
| t5-large | 24 | 1024 | 16 | 32128 | 513 |

Sources: [examples/bert/transform_param.py:12-49](), [examples/roberta/transform_param.py:12-49](), [examples/t5/config/model_t5_large.sh:1-14]()

## BERT Models

BERT (Bidirectional Encoder Representations from Transformers) is a transformer-based model designed to pre-train deep bidirectional representations from unlabeled text.

### BERT Architecture

```mermaid
graph TD
    InputTokens["Input Tokens"] --> Embeddings["Word + Position + Type Embeddings"]
    Embeddings --> Encoder["Transformer Encoder"]
    Encoder --> Output["Output Representations"]
    Output --> TaskHead["Task-specific Head"]
    
    subgraph TransformerLayer["Transformer Layer"]
        Attention["Self-Attention"] --> LayerNorm1["LayerNorm"]
        LayerNorm1 --> FFN["Feed-forward Network"]
        FFN --> LayerNorm2["LayerNorm"]
    end
```

Sources: [examples/bert/transform_param.py:65-66]()

### BERT Model Class

In SAT, BERT models are implemented through the `BertModel` class, which extends the base `BaseModel` class. The model includes:

- Token embeddings (`word_embeddings`)
- Position embeddings (`position_embeddings`)
- Token type embeddings (through `BertTypeMixin`)
- A transformer stack
- Output layer normalization
- Output head (through `BertFinalMixin`)

Sources: [examples/bert/transform_param.py:65-66](), [examples/bert/transform_param.py:107-116]()

### Parameter Transformation from Hugging Face

SAT implements custom functions to transform pre-trained Hugging Face BERT parameters into the SAT model format. The key transformation functions include:

```mermaid
flowchart LR
    subgraph HF["HuggingFace BERT"]
        HF_Word["word_embeddings"]
        HF_Pos["position_embeddings"]
        HF_Type["token_type_embeddings"]
        HF_Q["query.weight/bias"]
        HF_K["key.weight/bias"]
        HF_V["value.weight/bias"]
        HF_FFN["intermediate.dense + output.dense"]
        HF_LN["LayerNorm parameters"]
    end

    subgraph SAT["SAT BERT"]
        SAT_Word["transformer.word_embeddings"]
        SAT_Pos["transformer.position_embeddings"]
        SAT_Type["mixins['bert-type'].type_embeddings"]
        SAT_QKV["attention.query_key_value.weight/bias"]
        SAT_FFN["mlp.dense_h_to_4h + mlp.dense_4h_to_h"]
        SAT_LN["LayerNorm parameters"]
    end

    HF_Word --> |"copy_layer_param"| SAT_Word
    HF_Pos --> |"copy_layer_param"| SAT_Pos
    HF_Type --> |"copy_layer_param"| SAT_Type
    HF_Q --> |"concatenate"| SAT_QKV
    HF_K --> |"concatenate"| SAT_QKV
    HF_V --> |"concatenate"| SAT_QKV
    HF_FFN --> |"copy_transformer_layer_wo_ln"| SAT_FFN
    HF_LN --> |"copy_layer_norm"| SAT_LN
```

The key transformation occurs in the attention modules, where SAT combines the separate query, key, and value matrices from Hugging Face into a single `query_key_value` parameter.

Sources: [examples/bert/transform_param.py:68-116]()

### BERT Usage Example

Example of inference using BERT in SAT:

```python
# Load the model
model_type = 'bert-base-uncased'
model, args = AutoModel.from_pretrained(model_type, args)

# Prepare inputs
text = [["This is a piece of text.", "Another piece of text."]]
encoded_input = tokenizer(text, return_tensors='pt', padding=True)
position_ids = torch.arange(encoded_input['input_ids'].size(1)).unsqueeze(0).expand_as(encoded_input['input_ids'])

# Run inference
output = model(
    input_ids=encoded_input['input_ids'].cuda(),
    position_ids=position_ids.cuda(),
    token_type_ids=encoded_input['token_type_ids'].cuda(),
    attention_mask=encoded_input['attention_mask'][:, None, None, :].cuda()
)[0]
```

Sources: [examples/bert/inference_bert.py:10-31]()

## RoBERTa Models

RoBERTa (Robustly Optimized BERT Pretraining Approach) is an optimized version of BERT with improved training methodology.

### RoBERTa Architecture

RoBERTa follows a similar architecture to BERT but with a few differences:
- Uses byte-level BPE tokenizer with a larger vocabulary (50265 vs. 30522)
- Does not use token type IDs (segment IDs) for input
- Uses a different position embedding scheme
- Has special handling for padding tokens

Sources: [examples/roberta/transform_param.py:65-66](), [examples/roberta/transform_param.py:107-117]()

### Parameter Transformation for RoBERTa

The parameter transformation process for RoBERTa is similar to BERT, with some model-specific adjustments:

```mermaid
flowchart TD
    LoadHF["Load HuggingFace RoBERTa"] --> InitSAT["Initialize SAT RobertaModel"]
    InitSAT --> CopyEmbeds["Copy Word & Position Embeddings"]
    CopyEmbeds --> TransformAttention["Transform Attention (concat Q,K,V)"]
    TransformAttention --> CopyFFN["Copy Feed-Forward Networks"]
    CopyFFN --> CopyLN["Copy LayerNorm Parameters"]
    CopyLN --> CopyLMHead["Copy LM Head Parameters"]
    CopyLMHead --> ValidateOutput["Validate Output Matches"]
    
    subgraph Functions["Key Functions"]
        copy_layer_param["copy_layer_param()"]
        copy_layer_norm["copy_layer_norm()"]
        copy_transformer_layer_wo_ln["copy_transformer_layer_wo_ln()"]
        transform_weight["transform_weight()"]
    end
```

Sources: [examples/roberta/transform_param.py:68-117]()

### RoBERTa Performance

Performance of RoBERTa models on SuperGLUE benchmark tasks:

| Model | BoolQ | CB | COPA | MultiRC | ReCoRD | RTE | WSC | WIC |
|-------|-------|-----|------|---------|--------|-----|-----|-----|
| roberta-large (Original) | 86.9 | 98.2 | 94.0 | 85.7 | 89.0 | 86.6 | 89.0 | 75.6 |
| roberta-large (SAT) | 85.6 | 97.2 | 93.7 | 85.2 | 90.7 | 87.1 | 84.6 | 74.2 |
| roberta-large + prefix tuning | 86.8 | 96.4 | 95.8 | 84.7 | 90.8 | 87.1 | 84.6 | 75.8 |

Sources: [examples/roberta/README.md:18-26]()

## T5 Models

T5 (Text-to-Text Transfer Transformer) is an encoder-decoder model that frames all NLP tasks as text-to-text problems.

### T5 Architecture

```mermaid
graph TD
    Input["Input Text"] --> Encoder["T5 Encoder"]
    Encoder --> SharedRep["Shared Representations"]
    SharedRep --> Decoder["T5 Decoder"]
    Decoder --> Output["Output Text"]
    
    subgraph T5Components["T5 Components"]
        RelativePositionBias["Relative Position Bias"]
        EncoderBlock["Encoder Block"]
        DecoderBlock["Decoder Block"]
        CrossAttention["Cross-Attention"]
    end
    
    Encoder --> EncoderBlock
    Decoder --> DecoderBlock
    DecoderBlock --> CrossAttention
    RelativePositionBias --> EncoderBlock
    RelativePositionBias --> DecoderBlock
```

Sources: [examples/t5/inference_t5.py:38-39](), [examples/t5/config/model_t5_large.sh:1-14]()

### T5 Model Configuration

T5-large in SAT has the following key configuration parameters:
- 24 layers
- 1024 hidden size
- 4096 inner hidden size (feed-forward)
- 16 attention heads
- 32128 vocabulary size
- 32 relative attention buckets
- LayerNorm epsilon of 1e-6

Sources: [examples/t5/config/model_t5_large.sh:1-14]()

### T5 Usage Example

Example of inference with T5 in SAT:

```python
# Initialize model
model = T5Model(args)
model = model.to(args.device)

# Prepare inputs
input_ids = tokenizer.EncodeAsIds("The <extra_id_0> walks in <extra_id_1> park").tokenization
input_ids = input_ids + [tokenizer.get_command("eos").Id]
input_ids = torch.tensor(input_ids, device='cuda', dtype=torch.long)

decoder_input_ids = tokenizer.EncodeAsIds('<extra_id_0> cute dog <extra_id_1> the <extra_id_2>').tokenization
decoder_input_ids = decoder_input_ids + [tokenizer.get_command("eos").Id]
decoder_input_ids = torch.tensor(decoder_input_ids, device='cuda', dtype=torch.long)

# Get masks and positions
input_ids, _mask, enc_position_ids = get_masks_and_position_ids_default(input_ids)
decoder_input_ids, dec_attention_mask, dec_position_ids = get_masks_and_position_ids_default(decoder_input_ids)

# Run inference
encoder_outputs, decoder_outputs, *mems = model(
    enc_input_ids=input_ids,
    dec_input_ids=decoder_input_ids, 
    dec_attention_mask=dec_attention_mask
)
```

Sources: [examples/t5/inference_t5.py:37-63]()

## Fine-tuning Approaches

SAT supports multiple fine-tuning approaches for text models, providing flexibility for different resource constraints and tasks.

### Fine-tuning Methods Overview

```mermaid
graph TD
    PretrainedModel["Pre-trained Text Model"] --> FullFT["Full Fine-tuning"]
    PretrainedModel --> AdapterFT["Adapter Fine-tuning"]
    PretrainedModel --> PrefixFT["Prefix Tuning"]
    
    subgraph Methods["Method Characteristics"]
        FullFT --> AllParams["Update All Parameters\n(High Resource Need)"]
        AdapterFT --> SmallModules["Add Small Adapter Modules\n(Parameter-Efficient)"]
        PrefixFT --> TrainableTokens["Add Trainable Prefix Tokens\n(Parameter-Efficient)"]
    end
    
    subgraph Implementation["SAT Implementation"]
        AllParams --> ClassificationModel["ClassificationModel"]
        SmallModules --> AdapterModel["AdapterMixin"]
        TrainableTokens --> PrefixModel["PrefixTuningMixin"]
    end
```

Sources: [examples/bert/finetune_bert_boolq.py](), [examples/bert/finetune_bert_adapter_boolq.py:15-39](), [examples/roberta/finetune_roberta_boolq.py:12-22]()

### Full Fine-tuning

This approach updates all model parameters during training:

```python
model, args = ClassificationModel.from_pretrained(args.md_type, args)
```

Sources: [examples/bert/finetune_bert_boolq.py:89]()

### Adapter-based Fine-tuning

Adapters are small modules inserted into the model, while freezing most of the pre-trained parameters:

```python
class AdapterModel(BertModel):
    def __init__(self, args, transformer=None, layernorm_epsilon=1e-12, **kwargs):
        super().__init__(args, transformer=transformer, layernorm_epsilon=layernorm_epsilon, **kwargs)
        self.del_mixin('bert-final')
        self.add_mixin('classification_head', MLPHeadMixin(args.hidden_size, 2048, 1))
        self.add_mixin('adapter', AdapterMixin(args.num_layers, args.hidden_size, args.adapter_hidden))
    
    def disable_untrainable_params(self):
        enable = ['layernorm', 'adapter', 'classification_head']
        for n, p in self.named_parameters():
            flag = False
            for e in enable:
                if e in n.lower():
                    flag = True
                    break
            if not flag:
                p.requires_grad_(False)
```

Sources: [examples/bert/finetune_bert_adapter_boolq.py:15-32]()

### Prefix Tuning

Prefix tuning prepends trainable tokens to the input while freezing the original model parameters:

```python
class ClassificationModel(RobertaModel):
    def __init__(self, args, transformer=None):
        super().__init__(args, transformer=transformer)
        self.del_mixin('roberta-final')
        self.add_mixin('classification_head', MLPHeadMixin(args.hidden_size, 2048, 1))
        self.add_mixin('prefix-tuning', PrefixTuningMixin(args.num_layers, 
                                                          args.hidden_size // args.num_attention_heads, 
                                                          args.num_attention_heads, 
                                                          args.prefix_len))
```

Sources: [examples/roberta/finetune_roberta_boolq.py:12-17]()

## Example: Fine-tuning on BoolQ

The BoolQ task (Boolean Questions) is a question answering task that requires the model to predict a boolean answer (yes/no) given a passage and a question.

### Data Preparation

```python
def _encode(text, text_pair):
    tokenizer = get_tokenizer()
    encoded_input = tokenizer(text, text_pair, max_length=args.sample_length, padding='max_length', truncation='only_first')
    seq_len = len(encoded_input['input_ids'])
    position_ids = torch.arange(seq_len)
    return dict(input_ids=encoded_input['input_ids'], 
                position_ids=position_ids.numpy(), 
                token_type_ids=encoded_input['token_type_ids'], 
                attention_mask=encoded_input['attention_mask'])

def create_dataset_function(path, args):
    def process_fn(row):
        pack, label = _encode(row['passage'], row['question']), int(row['label'])
        return {
            'input_ids': np.array(pack['input_ids'], dtype=np.int64),
            'position_ids': np.array(pack['position_ids'], dtype=np.int64),
            'attention_mask': np.array(pack['attention_mask'], dtype=np.int64),
            'token_type_ids': np.array(pack['token_type_ids'], dtype=np.int64),
            'label': label
        }
    return load_hf_dataset(path, process_fn, columns=["input_ids", "position_ids", "token_type_ids", "attention_mask", "label"], 
                           cache_dir=args.data_root, offline=False, transformer_name="boolq_transformer")
```

Sources: [examples/bert/finetune_bert_boolq.py:58-76]()

### Forward Pass Implementation

```python
def forward_step(data_iterator, model, args, timers):
    # Get the batch
    tokens, labels, attention_mask, position_ids, token_type_ids, loss_mask = get_batch(
        data_iterator, args, timers)
    
    # Model forward pass
    logits, *mems = model(input_ids=tokens, 
                          position_ids=position_ids, 
                          attention_mask=attention_mask, 
                          token_type_ids=token_type_ids)
    
    # Calculate loss and metrics
    pred = logits.contiguous().float().squeeze(-1)[..., 0]
    loss = torch.nn.functional.binary_cross_entropy_with_logits(
        pred,
        labels.float()
    )
    acc = ((pred > 0.).long() == labels).sum() / labels.numel()
    return loss, {'acc': acc}
```

Sources: [examples/bert/finetune_bert_boolq.py:38-85]()

## Conclusion

The SwissArmyTransformer framework provides implementations of popular text models (BERT, RoBERTa, and T5) with a flexible architecture that supports various fine-tuning approaches. The framework maintains compatibility with Hugging Face pre-trained models through parameter transformation functions while offering additional capabilities like efficient parameter management and fine-tuning techniques.

Sources: [examples/bert/README.md](), [examples/roberta/README.md]()

---

# Page: Position Embeddings and Attention

# Position Embeddings and Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sat/model/position_embedding/__init__.py](sat/model/position_embedding/__init__.py)
- [sat/model/position_embedding/triton_rotary.py](sat/model/position_embedding/triton_rotary.py)
- [sat/model/position_embedding/triton_rotary_embeddings.py](sat/model/position_embedding/triton_rotary_embeddings.py)
- [tests/test_triton_rotary_embedding.py](tests/test_triton_rotary_embedding.py)

</details>



This page documents the position embedding implementations in SwissArmyTransformer (SAT), with a special focus on Rotary Position Embeddings (RoPE), which is a key technique used in many state-of-the-art transformer models. Position embeddings are crucial for transformer architectures as they provide information about token positions, allowing the model to understand sequence order.

## Position Embeddings in Transformers

Position embeddings provide sequence order information to transformer models, which otherwise would be invariant to token permutation due to their self-attention mechanism.

```mermaid
flowchart TD
    subgraph "Transformer Architecture"
        input["Input Tokens"] --> emb["Token Embeddings"]
        emb --> add1["Add"]
        pos["Position Embeddings"] --> add1
        add1 --> transformer["Transformer Layers"]
        transformer --> output["Output"]
    end
```

Sources: [sat/model/position_embedding/__init__.py]()

SAT implements several types of position embeddings:

1. **Sinusoidal Embeddings**: Traditional absolute position encodings from the original Transformer paper
2. **Learned Embeddings**: Trainable position embeddings
3. **2D Sinusoidal Embeddings**: For handling 2D inputs like images
4. **Rotary Position Embeddings (RoPE)**: Relative position encodings implemented efficiently

## Rotary Position Embeddings (RoPE)

Rotary Position Embeddings (RoPE) is a technique that encodes relative position information by rotating pairs of elements in query and key vectors. This approach provides several advantages:

- Preserves sequence length extrapolation capabilities
- Naturally captures relative position dependencies
- Allows for efficient implementation

```mermaid
flowchart LR
    subgraph "RoPE Application Process"
        q["Query (q)"] --> rotate["Apply Rotation"]
        k["Key (k)"] --> rotate
        cos["Cos Cache"] --> rotate
        sin["Sin Cache"] --> rotate
        position_id["Position IDs"] --> rotate
        rotate --> q_out["Rotated Query"]
        rotate --> k_out["Rotated Key"]
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:74-105]()

### Mathematical Formulation

In RoPE, each element in the query/key vectors is rotated based on its position and frequency:

- For each position `m` and dimension `i`
- Rotation is applied using sine and cosine values
- The rotation matrices are a function of frequency and position

## FastRotaryEmbedding Implementation

SAT implements an efficient version of RoPE using the `FastRotaryEmbedding` class with Triton optimizations:

```mermaid
classDiagram
    class FastRotaryEmbedding {
        +int dim
        +float base
        +bool interleaved
        +float scale_base
        +bool pos_idx_in_fp32
        +int shift
        +_compute_inv_freq()
        +_update_cos_sin_cache()
        +forward(q, k, position_id, max_seqlen, layer_id)
    }
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:115-267]()

The `FastRotaryEmbedding` class handles both GPT-NeoX style (non-interleaved) and GPT-J style (interleaved) rotary embeddings:

1. **Non-interleaved mode**: Rotates the first half and second half of the embedding dimensions separately.
2. **Interleaved mode**: Rotates pairs of even and odd dimensions.

Key components of the implementation:

- **Inverse Frequency Calculation**: Computes the frequency to be used for rotation based on the dimension and base parameters.
- **Cos/Sin Cache**: Pre-computes and caches cos and sin values for efficiency.
- **XPos Support**: Optionally implements XPos (Sun et al.) with scale base for improved performance on longer sequences.

```mermaid
flowchart TD
    subgraph "FastRotaryEmbedding Workflow"
        init["Initialize with dim, base, interleaved"]
        compute["Compute inverse frequencies"]
        cache["Cache cos/sin values"]
        rotate["Apply rotation to q/k"]
        
        init --> compute
        compute --> cache
        cache --> rotate
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:133-180]()

## Optimized Implementation with Triton

SAT uses Triton to optimize the rotary embedding computation for better performance:

```mermaid
flowchart LR
    subgraph "Rotary Application Flow"
        direction LR
        apply_func["apply_rotary_emb_func"] --> ApplyRotaryEmb["ApplyRotaryEmb autograd.Function"]
        ApplyRotaryEmb --> triton_kernel["triton rotary_kernel"]
        triton_kernel --> memory["GPU Memory"]
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:12-71](), [sat/model/position_embedding/triton_rotary.py:10-140]()

The implementation uses a custom CUDA kernel via Triton that:

1. Efficiently handles both interleaved and non-interleaved cases
2. Implements proper backward pass for autograd
3. Supports sequence length offsets for use with KV caching in inference
4. Achieves significant speedups compared to PyTorch implementations

### Core function: apply_rotary

The `apply_rotary` function is the low-level implementation that directly uses the Triton kernel:

```
apply_rotary(
    x,                  # Input tensor (batch, nheads, seqlen, headdim)
    cos,                # Cosine values (seqlen_ro, rotary_dim/2)
    sin,                # Sine values (seqlen_ro, rotary_dim/2)
    position_ids,       # Position IDs (batch, seqlen)
    seqlen_offsets,     # Integer or tensor of size (batch,)
    cu_seqlens,         # Optional (batch+1,) tensor for variable lengths
    max_seqlen,         # Maximum sequence length
    interleaved,        # Whether to use interleaved rotation
    inplace,            # Whether to perform operation in-place
    conjugate           # Whether to use conjugate (for backward pass)
)
```

Sources: [sat/model/position_embedding/triton_rotary.py:141-241]()

## Performance Comparison

The Triton-based implementation provides significant speedups compared to the reference implementations:

| Implementation | Model Type | Speedup |
|----------------|------------|---------|
| FastRotaryEmbedding | LLaMA-style | 2-4x |
| FastRotaryEmbedding | ChatGLM-style | 2-5x |

The implementation maintains numerical accuracy while providing these performance improvements.

Sources: [tests/test_triton_rotary_embedding.py:180-231]()

## Usage in SAT Models

To use rotary embeddings in a model:

1. Initialize the `FastRotaryEmbedding` with the appropriate dimension:

```python
rotary = FastRotaryEmbedding(
    dim=head_dim,           # For non-interleaved (LLaMA style) this is head_dim
                            # For interleaved (ChatGLM style) this is head_dim/2
    interleaved=False,      # Set to True for GPT-J/ChatGLM style
    base=10000,             # Base for frequency calculation
    device=device
)
```

2. In the forward pass, apply rotary embeddings to queries and keys:

```python
q_rot, k_rot = rotary(
    q,                      # Query tensor
    k,                      # Key tensor
    position_ids,           # Position IDs
    max_seqlen=max_seqlen   # Maximum sequence length
)
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:226-267](), [tests/test_triton_rotary_embedding.py:97-118](), [tests/test_triton_rotary_embedding.py:160-162]()

## Integration with Attention Mechanism

After applying rotary position embeddings, the rotated query and key tensors are used in the standard attention mechanism:

```mermaid
flowchart TD
    subgraph "Attention with RoPE"
        q["Query Matrix"] --> rotary["FastRotaryEmbedding"]
        k["Key Matrix"] --> rotary
        position_ids["Position IDs"] --> rotary
        
        rotary --> q_rotated["Rotated Query"]
        rotary --> k_rotated["Rotated Key"]
        
        q_rotated --> attn["Q·K^T / sqrt(d_k)"]
        k_rotated --> attn
        
        attn --> softmax["Softmax"]
        v["Value Matrix"] --> dot["Matrix Multiplication"]
        softmax --> dot
        
        dot --> output["Attention Output"]
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:226-267]()

## Conclusion

SAT provides an efficient implementation of rotary position embeddings that can be used with various transformer architectures. The implementation is highly optimized using Triton kernels, resulting in significant performance improvements while maintaining numerical accuracy. The flexibility of the implementation supports both interleaved and non-interleaved rotary embeddings, making it compatible with different model types like LLaMA and ChatGLM.

---

# Page: Layer Normalization

# Layer Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm2/transform_param.py](examples/chatglm2/transform_param.py)
- [sat/ops/layernorm.py](sat/ops/layernorm.py)

</details>



## Overview and Purpose

This page documents the Layer Normalization implementations available in the SwissArmyTransformer (SAT) framework. Layer normalization is a critical component in transformer architectures that helps stabilize training by normalizing activations across the feature dimension. SAT provides optimized implementations of both standard LayerNorm and RMSNorm (Root Mean Square Normalization) for various model architectures.

## Implementation Details

The SAT framework implements two primary types of layer normalization, located in the `layernorm.py` file:

1. `LayerNorm` - A standard layer normalization with optimized fallback options
2. `RMSNorm` - A computationally efficient variant used in some modern models

### LayerNorm Implementation

The `LayerNorm` class attempts to use NVIDIA Apex's `FusedLayerNorm` for improved performance but falls back to PyTorch's native implementation if Apex is not available.

```mermaid
flowchart TD
    subgraph "SAT LayerNorm Implementation"
        Import["Attempt to import FusedLayerNorm"]
        Import -->|Success| FusedLN["Use FusedLayerNorm with performance optimizations"]
        Import -->|Failure| TorchLN["Fall back to torch.nn.LayerNorm with special handling"]
        FusedLN -->|pb_relax=True| PbRelax["Apply pb_relax scaling: x / (x.abs().max() / 8)"]
        FusedLN -->|pb_relax=False| Normal["Normal FusedLayerNorm behavior"]
        TorchLN --> CPUCheck["Check if on CPU with float16/bfloat16"]
        CPUCheck -->|Yes| Float32["Calculate in float32 then convert back"]
        CPUCheck -->|No| Standard["Use standard torch.nn.LayerNorm"]
    end
```

Sources: [sat/ops/layernorm.py:1-24]()

Special features of the `LayerNorm` implementation:

1. **Performance-optimized**: Preferentially uses Apex's fused implementation for better speed.
2. **pb_relax option**: When enabled, applies a scaling factor to prevent extreme values.
3. **CPU float16 handling**: When executed on CPU with half-precision formats, calculations are performed in float32 for numerical stability and then converted back.

### RMSNorm Implementation

`RMSNorm` is a simplified version of layer normalization that normalizes by the root mean square of the activations without centering (subtracting the mean). It's equivalent to T5LayerNorm and is used in several modern transformer architectures.

```mermaid
flowchart LR
    subgraph "RMSNorm Computation"
        Input["Input tensor\n(hidden_states)"] --> SaveDtype["Save input dtype"]
        SaveDtype --> ConvertFloat["Convert to float32"]
        ConvertFloat --> Square["Square elements"]
        Square --> Mean["Mean across last dimension"]
        Mean --> AddEps["Add epsilon for stability"]
        AddEps --> Sqrt["Calculate inverse square root"]
        Sqrt --> Scale["Scale input by inverse square root"]
        Scale --> ApplyWeight["Apply learnable weight parameter"]
        ApplyWeight --> Convert["Convert back to input dtype"]
        Convert --> Output["Output normalized tensor"]
    end
```

Sources: [sat/ops/layernorm.py:26-42]()

Key characteristics of `RMSNorm`:
- Only has a scale parameter (`weight`), no bias parameter
- Computationally more efficient than standard LayerNorm
- Performs normalization using only the standard deviation (not the mean)
- Preserves the input's data type through type conversions

## Layer Normalization in Transformer Architecture

In transformer-based models within SAT, layer normalization is applied at several critical points in each layer:

```mermaid
flowchart TD
    subgraph "Transformer Layer with Layer Normalization"
        Input["Layer Input"] --> PreLN["Input LayerNorm"]
        PreLN --> Attention["Self-Attention"]
        Attention --> ResConn1["Residual Connection"]
        ResConn1 --> PostLN["Post-Attention LayerNorm"]
        PostLN --> MLP["MLP/FFN"]
        MLP --> ResConn2["Residual Connection"]
        ResConn2 --> Output["Layer Output"]
    end

    subgraph "Pre-LN vs Post-LN Architectures"
        direction LR
        PreLNArch["Pre-LN:\nNorm → Attention → Add\nNorm → MLP → Add"]
        PostLNArch["Post-LN:\nAttention → Add → Norm\nMLP → Add → Norm"]
    end
```

Sources: [examples/chatglm2/transform_param.py:53-64](), [examples/chatglm2/transform_param.py:66-71]()

SAT supports both Pre-LN and Post-LN architectures through the `layernorm_order` configuration parameter:
- **Pre-LN**: Normalization is applied before attention and MLP blocks (`layernorm_order='pre'`)
- **Post-LN**: Normalization is applied after attention and MLP blocks

The ChatGLM2 model, for example, uses the Pre-LN architecture as indicated by `layernorm_order='pre'` in its configuration.

## Normalization Parameters

Layer normalization in transformer models typically has several configurable parameters:

| Parameter | Description | Example Value (ChatGLM2) |
|-----------|-------------|--------------------------|
| `layernorm_epsilon` | Small constant for numerical stability | From config.layernorm_epsilon |
| `hidden_size` | Dimension over which normalization is applied | config.hidden_size |
| `layernorm_order` | Whether to apply normalization before or after blocks | 'pre' |
| `pb_relax` | Whether to apply scaling relaxation | False (default) |

Sources: [examples/chatglm2/transform_param.py:9-34]()

## Layer Normalization in Model Components

Layer normalization appears in several critical components of transformer models in SAT:

```mermaid
flowchart TD
    subgraph "Layer Normalization Locations"
        TF["Transformer"] --> InputLN["input_layernorm\n(Before attention)"]
        TF --> PostAttLN["post_attention_layernorm\n(Between attention and MLP)"]
        TF --> FinalLN["final_layernorm\n(After last transformer layer)"]
    end
```

Sources: [examples/chatglm2/transform_param.py:63-64](), [examples/chatglm2/transform_param.py:70]()

During model parameter transformation (e.g., when converting from Hugging Face models to SAT models), the layer normalization parameters are copied directly from the source model to ensure consistent behavior.

## Practical Considerations

When working with layer normalization in SAT, consider the following:

1. **Performance optimization**: Use of Apex's `FusedLayerNorm` can significantly improve performance, especially for large models.
2. **Numerical precision**: The implementation handles mixed-precision training and inference scenarios carefully, particularly on CPU.
3. **Choice of normalization**: While standard `LayerNorm` is more commonly used, `RMSNorm` can offer computational benefits with similar or better training stability.
4. **Architecture choice**: The position of layer normalization (Pre-LN vs Post-LN) can significantly affect training dynamics, with Pre-LN generally being more stable for very deep models.

## Related Pages

For more information about position embeddings and other attention-related components, see [Position Embeddings and Attention](#6).

For details about specific model implementations and how they use layer normalization, see [Model Implementations](#5).

---

# Page: Fine-tuning Approaches

# Fine-tuning Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/bert/README.md](examples/bert/README.md)
- [examples/bert/finetune_bert_adapter_boolq.py](examples/bert/finetune_bert_adapter_boolq.py)
- [examples/bert/finetune_bert_boolq.py](examples/bert/finetune_bert_boolq.py)
- [examples/bert/inference_bert.py](examples/bert/inference_bert.py)
- [examples/bert/scripts/finetune_adapter_boolq.sh](examples/bert/scripts/finetune_adapter_boolq.sh)
- [examples/bert/scripts/finetune_boolq.sh](examples/bert/scripts/finetune_boolq.sh)
- [examples/bert/scripts/inference_bert.sh](examples/bert/scripts/inference_bert.sh)
- [examples/bert/transform_param.py](examples/bert/transform_param.py)
- [examples/chatglm/README.md](examples/chatglm/README.md)
- [examples/chatglm/chat.py](examples/chatglm/chat.py)
- [examples/chatglm/chat_model.py](examples/chatglm/chat_model.py)
- [examples/chatglm/finetune_chatglm.py](examples/chatglm/finetune_chatglm.py)
- [examples/chatglm/inference_adgen.py](examples/chatglm/inference_adgen.py)
- [examples/chatglm/inference_chatglm.py](examples/chatglm/inference_chatglm.py)
- [examples/chatglm/scripts/finetune_adgen_lora.sh](examples/chatglm/scripts/finetune_adgen_lora.sh)
- [examples/chatglm/scripts/finetune_adgen_ptuning.sh](examples/chatglm/scripts/finetune_adgen_ptuning.sh)
- [examples/chatglm/transform_param.py](examples/chatglm/transform_param.py)

</details>



This document provides an overview of the various fine-tuning approaches available in the SwissArmyTransformer (SAT) framework. SAT offers both traditional full-parameter fine-tuning and parameter-efficient fine-tuning methods that allow for adaptation of large models with limited computational resources. For more information about specific model implementations that can be fine-tuned, see [Model Implementations](#5).

## Fine-tuning Architecture in SAT

The SwissArmyTransformer framework has been designed with flexibility in mind, particularly when it comes to fine-tuning pre-trained models for downstream tasks. The core architecture leverages a mixin system that allows for easily extending model functionality without modifying the base implementation.

```mermaid
flowchart TD
    BaseModel["BaseModel"] --> FT["Fine-tuning Process"]
    
    subgraph "Model Extension via Mixins"
        BaseMixin["BaseMixin"] --> PEFTMixins["Parameter-Efficient Fine-tuning Mixins"]
        BaseMixin --> TaskMixins["Task-specific Mixins"]
        
        PEFTMixins --> PTuningMixin["PTuningV2Mixin"]
        PEFTMixins --> LoraMixin["LoraMixin"]
        PEFTMixins --> AdapterMixin["AdapterMixin"]
        
        TaskMixins --> MLPHeadMixin["MLPHeadMixin for Classification"]
    end
    
    subgraph "Training Pipeline"
        FT --> TrainingMain["training_main"]
        TrainingMain --> ForwardStep["forward_step_function"]
        TrainingMain --> DatasetFunction["create_dataset_function"]
        TrainingMain --> Optimization["Optimizers & Learning Rates"]
    end
    
    BaseModel --> BaseMixin
```

Sources: [examples/chatglm/finetune_chatglm.py:14-28](), [examples/bert/finetune_bert_adapter_boolq.py:15-39]()

## Standard Full Model Fine-tuning

The most straightforward approach is to fine-tune all parameters of a pre-trained model. SAT supports this traditional method through its training pipeline, which handles data loading, optimization, and distributed training through DeepSpeed integration.

```mermaid
flowchart LR
    subgraph "Full Fine-tuning Process"
        PretrainedModel["Pretrained Model"] --> DownstreamTask["Task-specific Head"]
        DownstreamTask --> TrainingLoop["Update All Parameters"]
    end
    
    subgraph "Implementation Components"
        Model["BaseModel"] --> ForwardStep["Task-specific forward_step"]
        Model --> CreateDataset["create_dataset_function"]
        ForwardStep --> Loss["Task Loss Computation"]
        CreateDataset --> Batching["Batch Creation"]
    end
```

Sources: [examples/bert/finetune_bert_boolq.py:38-55](), [examples/bert/scripts/finetune_boolq.sh:28-52]()

### Example of Full Fine-tuning BERT

For classification tasks, such as the BoolQ dataset example, a typical implementation involves:

1. Extending the base model with a classification head
2. Defining a forward step function that computes task-specific loss
3. Creating a dataset processing function
4. Running the training pipeline with appropriate arguments

The following example shows how BERT is fine-tuned for the BoolQ task:

```mermaid
flowchart TD
    subgraph "BERT Fine-tuning Process"
        Input["Input Text + Question"] --> Tokenizer["Tokenizer"]
        Tokenizer --> TokenizedInput["input_ids, position_ids, token_type_ids, attention_mask"]
        TokenizedInput --> BertModel["BertModel"]
        BertModel --> ClassificationHead["Classification Head"]
        ClassificationHead --> BinaryCrossEntropy["Binary Cross Entropy Loss"]
    end
```

Sources: [examples/bert/finetune_bert_boolq.py:38-55](), [examples/bert/scripts/finetune_boolq.sh:28-52]()

## Parameter-Efficient Fine-tuning Methods

Parameter-Efficient Fine-Tuning (PEFT) methods allow adaptation of large pre-trained models with significantly fewer trainable parameters, reducing computational and storage requirements.

### P-tuning v2

P-tuning v2 inserts trainable continuous prompt vectors into the transformer layers while keeping most of the model frozen.

```mermaid
flowchart TD
    subgraph "P-tuning v2 Architecture"
        Input["Input Tokens"] --> PromptEncoder["Prompt Encoder"]
        Input --> Transformer["Transformer Layers"]
        PromptEncoder --> TrainablePrompts["Trainable Prompts"]
        TrainablePrompts --> Transformer
        Transformer --> Output["Model Output"]
    end
    
    subgraph "Implementation"
        PTuningMixin["PTuningV2Mixin"] --> PreSeqLen["pre_seq_len (Length of Prompt Tokens)"]
        PTuningMixin --> PromptEmbedding["Prompt Embedding Parameters"]
        PromptEmbedding --> Prefix["Inserted as Prefix to Input"]
    end
```

Sources: [examples/chatglm/finetune_chatglm.py:18](), [examples/chatglm/scripts/finetune_adgen_ptuning.sh:10-14]()

### LoRA (Low-Rank Adaptation)

LoRA injects trainable low-rank matrices into transformer layers, enabling efficient parameter updates while maintaining model quality.

```mermaid
flowchart TD
    subgraph "LoRA Architecture"
        OriginalWeight["Original Weight Matrix W"] --> FrozenPath["Frozen Path"]
        Input["Input"] --> FrozenPath
        Input --> LoRAPath["LoRA Path"]
        LoRAPath --> MatrixA["Low-rank Matrix A"]
        MatrixA --> MatrixB["Low-rank Matrix B"]
        MatrixB --> ScalingFactor["Scaling Factor"]
        ScalingFactor --> Addition["+"]
        FrozenPath --> Addition
        Addition --> Output["Output"]
    end
    
    subgraph "Implementation"
        LoraMixin["LoraMixin"] --> NumLayers["num_layers"]
        LoraMixin --> LoRArank["lora_rank (Rank of Low-rank Matrices)"]
        LoraMixin --> MatrixPairs["Creates Matrix A & B Pairs"]
    end
```

Sources: [examples/chatglm/finetune_chatglm.py:20](), [examples/chatglm/scripts/finetune_adgen_lora.sh:10-14]()

### Adapter Layers

Adapter layers insert small bottleneck architectures into transformer blocks, training only these additional components while keeping the original model frozen.

```mermaid
flowchart TD
    subgraph "Adapter Architecture"
        TransformerOutput["Transformer Layer Output"] --> Residual["Residual Connection"]
        TransformerOutput --> DownProject["Down Projection"]
        DownProject --> Activation["Activation Function"]
        Activation --> UpProject["Up Projection"]
        UpProject --> AddResidual["+"]
        Residual --> AddResidual
        AddResidual --> NextLayer["Next Layer Input"]
    end
    
    subgraph "Implementation"
        AdapterMixin["AdapterMixin"] --> NumLayers["num_layers"]
        AdapterMixin --> HiddenSize["hidden_size"]
        AdapterMixin --> AdapterHidden["adapter_hidden (Bottleneck Dimension)"]
    end
```

Sources: [examples/bert/finetune_bert_adapter_boolq.py:20](), [examples/bert/scripts/finetune_adapter_boolq.sh:28-54]()

## Selective Parameter Freezing 

A key implementation detail in SAT's fine-tuning approach is the ability to selectively freeze parameters. This is typically done through a `disable_untrainable_params` method that marks parameters not involved in fine-tuning as non-trainable.

```mermaid
flowchart LR
    subgraph "Parameter Selection Process"
        Model["Extended Model"] --> DisableParams["disable_untrainable_params()"]
        DisableParams --> CheckParam["For each parameter"]
        CheckParam --> IsTarget{"Is in target components?"}
        IsTarget -->|Yes| KeepTrainable["Keep trainable"]
        IsTarget -->|No| Freeze["Set requires_grad_(False)"]
    end
```

For example, when fine-tuning with adapters:

```python
def disable_untrainable_params(self):
    enable = ['layernorm', 'adapter', 'classification_head']
    for n, p in self.named_parameters():
        flag = False
        for e in enable:
            if e in n.lower():
                flag = True
                break
        if not flag:
            p.requires_grad_(False)
```

Sources: [examples/bert/finetune_bert_adapter_boolq.py:23-32](), [examples/chatglm/finetune_chatglm.py:33-46]()

## Fine-tuning Examples

### Fine-tuning BERT for Classification

The SAT framework provides examples for fine-tuning BERT on classification tasks like BoolQ:

```mermaid
flowchart TD
    subgraph "BERT Fine-tuning Process"
        Start["Define ClassificationModel"] --> LoadModel["Load Pretrained Model"]
        LoadModel --> CreateDataset["Create Dataset Function"]
        CreateDataset --> ForwardStep["Define Forward Step"]
        ForwardStep --> TrainingMain["Call training_main"]
    end
    
    subgraph "Components"
        GetBatch["get_batch()"] --> Tokens["input_ids, position_ids, token_type_ids"]
        ForwardFunc["forward_step()"] --> ModelOutput["Model Logits"]
        ModelOutput --> LossComputation["Binary Cross Entropy Loss"]
        LossComputation --> Metrics["Return loss, accuracy"]
    end
```

Example shell script command for standard fine-tuning:

```bash
deepspeed finetune_bert_boolq.py \
    --experiment-name finetune-bert-base-uncased-boolq \
    --train-data hf://super_glue/boolq/train \
    --valid-data hf://super_glue/boolq/validation \
    --lr 0.00002 \
    --batch-size 8 \
    --train-iters 1000
```

Sources: [examples/bert/finetune_bert_boolq.py:79-95](), [examples/bert/scripts/finetune_boolq.sh:28-58]()

### Fine-tuning BERT with Adapters

For adapter-based fine-tuning, the implementation includes:

1. Defining an `AdapterModel` that extends the base BERT model
2. Adding adapter and classification head mixins
3. Disabling parameters not in adapters or layernorms
4. Running the training pipeline

```mermaid
flowchart TD
    subgraph "Adapter Fine-tuning"
        BaseModel["BertModel"] --> AddMixins["Add Classification Head & Adapter Mixins"]
        AddMixins --> DisableParams["Disable Non-adapter Parameters"]
        DisableParams --> Training["Training Loop"]
    end
```

Sources: [examples/bert/finetune_bert_adapter_boolq.py:15-39](), [examples/bert/scripts/finetune_adapter_boolq.sh:28-60]()

### Fine-tuning ChatGLM

SAT also supports fine-tuning generative models like ChatGLM, with examples using P-tuning and LoRA:

```mermaid
flowchart TD
    subgraph "ChatGLM Fine-tuning"
        ChatGLMModel["ChatGLMModel"] --> FineTuneModel["FineTuneModel (Extends ChatGLMModel)"]
        FineTuneModel --> AddMixins["Add P-tuning or LoRA Mixin"]
        AddMixins --> ProcessData["Process Dataset (prompt/response pairs)"]
        ProcessData --> TrainingLoop["Training Loop with Generation"]
    end
    
    subgraph "Evaluation"
        Inference["Generation During Eval"] --> ComputeMetrics["ROUGE & BLEU Metrics"]
    end
```

Configuration for P-tuning:

```bash
--pre_seq_len 8 --use_ptuning --lr 0.01
```

Configuration for LoRA:

```bash
--lora_rank 10 --use_lora --lr 0.0001
```

Sources: [examples/chatglm/finetune_chatglm.py:14-28](), [examples/chatglm/finetune_chatglm.py:146-215](), [examples/chatglm/scripts/finetune_adgen_ptuning.sh:10-49](), [examples/chatglm/scripts/finetune_adgen_lora.sh:10-49]()

## Comparative Analysis of Fine-tuning Methods

The following table summarizes the key characteristics of different fine-tuning approaches in SAT:

| Method | Trainable Parameters | Memory Usage | Training Speed | Performance | Implementation Class |
|--------|---------------------|--------------|----------------|-------------|---------------------|
| Full Fine-tuning | All model parameters | High | Slower | Typically best | `ClassificationModel` |
| P-tuning v2 | Only prompt vectors | Low | Fast | Good for NLU tasks | `PTuningV2Mixin` |
| LoRA | Low-rank matrices | Low | Fast | Strong for many tasks | `LoraMixin` |
| Adapter Layers | Adapter modules | Medium | Medium | Good for classification | `AdapterMixin` |

Based on the ChatGLM examples in the SAT framework, LoRA seems to perform better than P-tuning at retaining the model's general knowledge while adapting to specific tasks:

```
It seems that lora forgets less about what it has learned than ptuning.
```

Sources: [examples/chatglm/README.md:19-82](), [examples/bert/README.md:21-29]()

## Conclusion

SAT provides a flexible framework for fine-tuning transformer models with support for both traditional full-parameter methods and parameter-efficient approaches. The mixin architecture makes it easy to implement and combine different fine-tuning techniques, while the integration with DeepSpeed enables efficient training on various hardware configurations.

For specific implementation details about parameter-efficient fine-tuning methods, see [Parameter-Efficient Fine-tuning](#7.1).

---

# Page: Parameter-Efficient Fine-tuning

# Parameter-Efficient Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm/README.md](examples/chatglm/README.md)
- [examples/chatglm/chat.py](examples/chatglm/chat.py)
- [examples/chatglm/chat_model.py](examples/chatglm/chat_model.py)
- [examples/chatglm/finetune_chatglm.py](examples/chatglm/finetune_chatglm.py)
- [examples/chatglm/inference_adgen.py](examples/chatglm/inference_adgen.py)
- [examples/chatglm/inference_chatglm.py](examples/chatglm/inference_chatglm.py)
- [examples/chatglm/scripts/finetune_adgen_lora.sh](examples/chatglm/scripts/finetune_adgen_lora.sh)
- [examples/chatglm/scripts/finetune_adgen_ptuning.sh](examples/chatglm/scripts/finetune_adgen_ptuning.sh)
- [examples/chatglm/transform_param.py](examples/chatglm/transform_param.py)
- [sat/arguments.py](sat/arguments.py)
- [sat/helpers.py](sat/helpers.py)
- [sat/model/base_model.py](sat/model/base_model.py)
- [sat/model/finetune/lora2.py](sat/model/finetune/lora2.py)
- [sat/model/transformer.py](sat/model/transformer.py)
- [sat/training/deepspeed_training.py](sat/training/deepspeed_training.py)
- [sat/training/model_io.py](sat/training/model_io.py)
- [sat/training/utils.py](sat/training/utils.py)
- [sat/transformer_defaults.py](sat/transformer_defaults.py)

</details>



This page covers parameter-efficient fine-tuning techniques implemented in the SwissArmyTransformer (SAT) framework. Parameter-efficient fine-tuning methods allow for adapting pre-trained models to specific tasks while updating only a small subset of parameters. These techniques significantly reduce memory requirements and computational costs while often achieving performance comparable to full fine-tuning.

## Overview

Parameter-efficient fine-tuning (PEFT) has become increasingly important as the size of transformer models continues to grow. SAT provides several PEFT implementations that leverage its mixin architecture to add specialized fine-tuning capabilities to any model. The main techniques currently supported include:

1. **LoRA** (Low-Rank Adaptation): Adds trainable low-rank matrices to existing weights
2. **P-Tuning v2**: Adds trainable continuous prompt embeddings

```mermaid
flowchart TD
    subgraph "Parameter-Efficient Fine-tuning Techniques"
        direction LR
        PT["P-Tuning v2"] --> |"adds trainable tokens"| PE["Prompt Embeddings"]
        LORA["LoRA"] --> |"adds low-rank matrices"| ATT["Attention Layers"]
        LORA --> |"adds low-rank matrices"| FF["Feed-Forward Layers"]
    end
    
    subgraph "Full Model Parameters"
        WE["Word Embeddings"] --> Tr["Transformer Layers"]
        Tr --> LN["Layer Norms"]
        Tr --> AM["Attention Modules"]
        Tr --> FM["Feed-Forward Modules"]
        Tr --> OM["Output Modules"]
    end
    
    PTM["Parameter-Efficient Methods"] -.-> |"only train"| PE
    PTM -.-> |"only train"| ATT
    PTM -.-> |"only train"| FF
    
    FT["Full Fine-tuning"] -.-> |"trains all parameters"| WE
    FT -.-> |"trains all parameters"| Tr

    style PE fill:#f9f9f9,stroke:#333
    style ATT fill:#f9f9f9,stroke:#333
    style FF fill:#f9f9f9,stroke:#333
```

Sources: [sat/model/finetune/lora2.py:174-248](sat/model/finetune/lora2.py:174-248), [examples/chatglm/finetune_chatglm.py:14-28](examples/chatglm/finetune_chatglm.py:14-28)

## SAT's Mixin Architecture for Parameter-Efficient Fine-tuning

SAT uses a flexible mixin architecture that makes it easy to add parameter-efficient fine-tuning capabilities to any model. The `BaseMixin` class serves as the foundation for all mixins, allowing for modular addition of functionality.

```mermaid
classDiagram
    class BaseMixin {
        +__init__()
        +reinit(parent_model)
        +non_conflict
        +replacable
    }
    
    class BaseModel {
        +__init__(args, transformer)
        +add_mixin(name, mixin, reinit)
        +del_mixin(name)
        +get_mixin(name)
        +disable_untrainable_params()
        +collect_hooks_()
    }
    
    class PTuningV2Mixin {
        +pre_seq_len
        +hidden_size
        +n_layer
        +n_heads
    }
    
    class LoraMixin {
        +r: lora_rank
        +lora_alpha
        +lora_dropout
        +layer_range
        +reinit(parent_model)
        +merge_lora()
    }
    
    BaseMixin <|-- PTuningV2Mixin
    BaseMixin <|-- LoraMixin
    BaseModel "1" *-- "many" BaseMixin : contains
```

When fine-tuning a model with parameter-efficient methods:

1. Create a model class that inherits from the base model
2. Add the appropriate mixin using `add_mixin()`
3. Call `disable_untrainable_params()` to freeze original model parameters
4. Train only the parameters added by the mixin

Example from ChatGLM fine-tuning:

```python
class FineTuneModel(ChatGLMModel):
    def __init__(self, args, transformer=None, **kw_args):
        super().__init__(args, transformer=transformer, **kw_args)
        if args.use_ptuning:
            self.add_mixin("ptuning", PTuningV2Mixin(args.num_layers, 
                                                   args.hidden_size // args.num_attention_heads, 
                                                   args.num_attention_heads, 
                                                   args.pre_seq_len))
        if args.use_lora:
            self.add_mixin("lora", LoraMixin(args.num_layers, args.lora_rank), reinit=True)
```

Sources: [sat/model/base_model.py:48-76](sat/model/base_model.py:48-76), [sat/model/base_model.py:114-124](sat/model/base_model.py:114-124), [examples/chatglm/finetune_chatglm.py:14-20](examples/chatglm/finetune_chatglm.py:14-20)

## LoRA Implementation

LoRA (Low-Rank Adaptation) works by inserting pairs of rank-decomposition matrices into the model's layers. Instead of fine-tuning all weights in a pre-trained model, LoRA freezes the original model weights and injects trainable low-rank matrices into each layer, greatly reducing the number of trainable parameters.

### LoRA Architecture

```mermaid
flowchart LR
    X["Input x"] --> ORG["Frozen Original Weights
    W ∈ ℝᵈˣᵏ"]
    X --> A["Low-rank Matrix A
    A ∈ ℝʳˣᵈ"]
    A --> B["Low-rank Matrix B
    B ∈ ℝᵏˣʳ"]
    ORG --> |"Wx"| OUT["Output"]
    B --> |"BA·x·(α/r)"| OUT
```

In SAT, LoRA is implemented through the `LoraMixin` class and `LoraLinear` modules that replace standard linear layers.

### Key Components of LoRA in SAT

1. **LoraMixin**: The main class that adds LoRA functionality to models
   - Configurable rank (`r`), alpha scaling (`lora_alpha`), and dropout
   - Support for QLoRA (quantized LoRA) with 4-bit precision 
   - Selective application to specific layers via `layer_range`

2. **LoraLinear**: Replaces standard linear layers with LoRA-enabled versions
   - Keeps the original weights frozen
   - Adds trainable low-rank matrices A and B
   - Calculates output as `original_output + (x @ A.T @ B.T) * scaling`

3. **Support Functions**:
   - `replace_linear_with_lora`: Replaces linear layers with LoRA-enabled versions
   - `merge_linear_lora`: Merges LoRA weights back into the original weights

### Implementation Details

In SAT's implementation, LoRA is applied to the attention modules (query-key-value projections and output projections) and optionally to cross-attention modules:

```python
def reinit(self, parent_model):
    for i in self.layer_range:
        print_rank0(f'replacing layer {i} attention with lora')
        parent_model.transformer.layers[i].attention.dense = replace_linear_with_lora(
            parent_model.transformer.layers[i].attention.dense, 1, self.r, self.lora_alpha, 
            self.lora_dropout, qlora=self.qlora)
        parent_model.transformer.layers[i].attention.query_key_value = replace_linear_with_lora(
            parent_model.transformer.layers[i].attention.query_key_value, 
            parent_model.transformer.layers[i].attention.stride, self.r, self.lora_alpha, 
            self.lora_dropout, qlora=self.qlora)
```

LoRA can also be applied with 4-bit quantization (QLoRA) to further reduce memory requirements:

```python
if self.qlora:
    print_rank0('replacing linear layer with 4bit')
    def replace_linear_with_nf4(model, name=None, cache={}):
        if type(model) in (nn.Linear, RowParallelLinear, ColumnParallelLinear):
            out_dim, in_dim = model.weight.shape
            bias = model.bias is not None
            new_linear = HackLinearNF4(in_dim, out_dim, bias=bias)
            new_linear.weight.data.copy_(model.weight.data.detach().clone())
            if bias:
                new_linear.bias.data.copy_(model.bias.data.detach().clone())
            return new_linear
        # ...
```

Sources: [sat/model/finetune/lora2.py:64-135](sat/model/finetune/lora2.py:64-135), [sat/model/finetune/lora2.py:174-248](sat/model/finetune/lora2.py:174-248), [sat/model/finetune/lora2.py:137-150](sat/model/finetune/lora2.py:137-150)

## Controlling Trainable Parameters

A crucial part of parameter-efficient fine-tuning is properly controlling which parameters are trainable. SAT achieves this through the `disable_untrainable_params` method, which selectively enables gradients only for the parameters added by the PEFT method:

```python
def disable_untrainable_params(self):
    enable = []
    if self.args.use_ptuning:
        enable.extend(['ptuning'])
    if self.args.use_lora:
        enable.extend(['matrix_A', 'matrix_B'])
    for n, p in self.named_parameters():
        flag = False
        for e in enable:
            if e.lower() in n.lower():
                flag = True
                break
        if not flag:
            p.requires_grad_(False)
```

The parameter handling also integrates with DeepSpeed's optimizer setup in `sat/training/deepspeed_training.py`, which considers parameter-specific learning rates and weight decay settings:

```python
def get_params_for_weight_decay_optimization(module):
    weight_decay_params = {None: {'params': [], 'lr': 1.}}
    no_weight_decay_params = {None: {'params': [], 'weight_decay': 0.0, 'lr': 1.}}
    # ...
    for module_ in module.modules():
        # ...
        for n, p in module_._parameters.items():
            if p is not None and p.requires_grad:
                # ...
```

Sources: [examples/chatglm/finetune_chatglm.py:32-46](examples/chatglm/finetune_chatglm.py:32-46), [sat/training/deepspeed_training.py:252-273](sat/training/deepspeed_training.py:252-273)

## Training Process for Parameter-Efficient Fine-tuning

The training process for parameter-efficient fine-tuning integrates with SAT's standard training pipeline, with specific modifications to handle the specialized parameters.

```mermaid
flowchart TD
    subgraph "Parameter-Efficient Fine-tuning Process"
        A["Create Model with PEFT Mixin"] --> B["Initialize PEFT Parameters"]
        B --> C["Disable Gradients for Original Parameters"]
        C --> D["Setup DeepSpeed Optimizer"]
        D --> E["Training Loop"]
        E --> F["Forward Pass"]
        F --> G["Calculate Loss"]
        G --> H["Backward Pass"]
        H --> I["Update PEFT Parameters Only"]
        I --> |"Next Batch"| E
    end
    
    subgraph "Parameter Groups for Optimization"
        PG1["Original Model Params
        requires_grad=False"]
        PG2["PEFT Parameters
        requires_grad=True"]
    end
    
    C -.-> PG1
    C -.-> PG2
    I -.-> PG2
    
    subgraph "DeepSpeed Integration"
        DS1["ZeRO Optimizer"]
        DS2["Mixed Precision Training"]
        DS3["Gradient Accumulation"]
    end
    
    D -.-> DS1
    D -.-> DS2
    D -.-> DS3
```

Sources: [sat/training/deepspeed_training.py:49-175](sat/training/deepspeed_training.py:49-175), [examples/chatglm/finetune_chatglm.py:219-243](examples/chatglm/finetune_chatglm.py:219-243)

### Configuration Options for Parameter-Efficient Fine-tuning

SAT exposes various command-line arguments for configuring parameter-efficient fine-tuning:

| Argument | Description | Default |
|----------|-------------|---------|
| `--use_ptuning` | Enable P-Tuning v2 | False |
| `--pre_seq_len` | Number of trainable prefix tokens for P-Tuning | 8 |
| `--use_lora` | Enable LoRA fine-tuning | False |
| `--lora_rank` | Rank of LoRA matrices | 10 |
| `--lr` | Learning rate (typically higher for P-Tuning, lower for LoRA) | 0.0001 |
| `--fp16` | Enable mixed precision training | False |
| `--zero-stage` | DeepSpeed ZeRO optimization stage | 0 |

Example configurations can be found in the example scripts:

1. P-Tuning configuration:
```bash
--pre_seq_len 8 \
--use_ptuning \
--lr 0.01
```

2. LoRA configuration:
```bash
--lora_rank 10 \
--use_lora \
--lr 0.0001
```

Sources: [examples/chatglm/scripts/finetune_adgen_ptuning.sh:8-49](examples/chatglm/scripts/finetune_adgen_ptuning.sh:8-49), [examples/chatglm/scripts/finetune_adgen_lora.sh:8-49](examples/chatglm/scripts/finetune_adgen_lora.sh:8-49), [examples/chatglm/finetune_chatglm.py:20-28](examples/chatglm/finetune_chatglm.py:20-28)

## Practical Examples: Fine-tuning ChatGLM

The ChatGLM example in the codebase demonstrates practical implementation of parameter-efficient fine-tuning with both LoRA and P-Tuning:

```mermaid
flowchart LR
    subgraph "Setup Phase"
        A["Load Pre-trained ChatGLM"] --> B["Add PEFT Mixin"]
        B --> C["Disable Untrainable Parameters"]
        C --> D["Configure DeepSpeed"]
    end
    
    subgraph "Training Phase"
        D --> E["Process Input Data"]
        E --> F["Forward Pass"]
        F --> G["Compute Loss"]
        G --> H["Backward & Update"]
    end
    
    subgraph "Inference Phase"
        I["Load Fine-tuned Model"] --> J["Generate Responses"]
    end
    
    H --> I
```

Example results from `examples/chatglm/README.md` show the difference between LoRA and P-Tuning:

- **LoRA fine-tuned model** tends to better preserve general model capabilities while adapting to the specific task, maintaining its conversational abilities for general questions alongside task-specific responses.

- **P-Tuning fine-tuned model** can exhibit stronger specialization on the target task but may show more degradation on general knowledge queries.

Sources: [examples/chatglm/README.md:19-82](examples/chatglm/README.md:19-82), [examples/chatglm/finetune_chatglm.py:145-207](examples/chatglm/finetune_chatglm.py:145-207)

## Comparison of Parameter-Efficient Fine-tuning Methods

| Method | Parameters | Memory Usage | Training Speed | Performance | Use Case |
|--------|------------|--------------|----------------|-------------|----------|
| **LoRA** | Low (rank * in_dim * out_dim) | Low | Fast | Good | General fine-tuning, preserving most original capabilities |
| **QLoRA** | Low (rank * in_dim * out_dim) | Very Low | Medium | Good | When memory is severely constrained |
| **P-Tuning v2** | Low (pre_seq_len * hidden_dim) | Low | Fast | Task-dependent | Task-specific specialization |
| **Full Fine-tuning** | High (all model parameters) | High | Slow | Best | When maximum performance is needed regardless of cost |

### When to Use Each Method

- **LoRA**: Good default choice for most fine-tuning needs; balances performance, memory usage, and preservation of model capabilities
  
- **QLoRA**: When memory is extremely limited but you still want LoRA's benefits

- **P-Tuning v2**: For tasks requiring specialized responses; may forget some general capabilities

- **Full Fine-tuning**: When you have ample computational resources and need maximum performance

Sources: [examples/chatglm/README.md:19-82](examples/chatglm/README.md:19-82), [sat/model/finetune/lora2.py:174-248](sat/model/finetune/lora2.py:174-248)

## Integration with DeepSpeed and Distributed Training

Parameter-efficient fine-tuning in SAT integrates with DeepSpeed for distributed training and optimization:

```mermaid
flowchart TD
    subgraph "DeepSpeed Integration"
        A["training_main"] --> B["setup_model_untrainable_params_and_optimizer"]
        B --> C["get_optimizer_param_groups"]
        C --> D["DeepSpeed Initialization"]
        D --> E["ZeRO Optimization"]
        D --> F["Mixed Precision Training"]
        D --> G["Gradient Accumulation"]
    end
    
    subgraph "PEFT-specific Handling"
        H["disable_untrainable_params"]
        I["Parameter Groups by LR"]
        J["Weight Decay Settings"]
    end
    
    H --> C
    I --> C
    J --> C
```

The integration ensures that:

1. Only PEFT parameters receive gradients and updates
2. Optimizers are properly configured with appropriate learning rates
3. Memory optimizations like ZeRO partitioning are applied
4. Mixed precision training can be used to further reduce memory usage

Sources: [sat/training/deepspeed_training.py:178-241](sat/training/deepspeed_training.py:178-241), [sat/training/deepspeed_training.py:252-273](sat/training/deepspeed_training.py:252-273), [examples/chatglm/finetune_chatglm.py:219-243](examples/chatglm/finetune_chatglm.py:219-243)

## Summary

Parameter-efficient fine-tuning in SwissArmyTransformer provides an effective solution for adapting large language models to specific tasks with minimal computational resources. Through its flexible mixin architecture, SAT makes it easy to implement and combine different PEFT techniques like LoRA and P-Tuning v2. The integration with DeepSpeed further enhances efficiency through distributed training and memory optimizations.

For training with these methods, refer to the example scripts in the ChatGLM directory, which demonstrate practical applications of both LoRA and P-Tuning for fine-tuning large language models.

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm/README.md](examples/chatglm/README.md)
- [examples/chatglm/chat.py](examples/chatglm/chat.py)
- [examples/chatglm/chat_model.py](examples/chatglm/chat_model.py)
- [examples/chatglm/finetune_chatglm.py](examples/chatglm/finetune_chatglm.py)
- [examples/chatglm/inference_adgen.py](examples/chatglm/inference_adgen.py)
- [examples/chatglm/inference_chatglm.py](examples/chatglm/inference_chatglm.py)
- [examples/chatglm/scripts/finetune_adgen_lora.sh](examples/chatglm/scripts/finetune_adgen_lora.sh)
- [examples/chatglm/scripts/finetune_adgen_ptuning.sh](examples/chatglm/scripts/finetune_adgen_ptuning.sh)
- [examples/chatglm/transform_param.py](examples/chatglm/transform_param.py)
- [examples/cogview/inference_cogview.py](examples/cogview/inference_cogview.py)
- [examples/cogview/inference_cogview_caps.py](examples/cogview/inference_cogview_caps.py)
- [examples/cogview/scripts/text2image_cogview.sh](examples/cogview/scripts/text2image_cogview.sh)
- [examples/glm/inference_glm.py](examples/glm/inference_glm.py)
- [examples/glm/scripts/generate_glm.sh](examples/glm/scripts/generate_glm.sh)

</details>



This page showcases practical applications built using the SwissArmyTransformer (SAT) framework. It demonstrates how to implement and use different types of applications with various models supported by SAT, from text generation and conversations to multimodal applications and fine-tuning methods. For information about model implementations, see [Model Implementations](#5), and for fine-tuning approaches in detail, see [Fine-tuning Approaches](#7).

## Application Types Overview

SAT provides a flexible framework for building various applications with transformer-based models. Below is an overview of the main types of applications that can be created using SAT.

```mermaid
flowchart TD
    subgraph "SAT Example Applications"
        A["Example Applications"] --> B["Conversational Applications"]
        A --> C["Text Generation"]
        A --> D["Multimodal Applications"]
        A --> E["Fine-tuning Applications"]
        
        B --> B1["ChatGLM Chatbot"]
        B --> B2["Batch Inference"]
        
        C --> C1["GLM Text Generation"]
        
        D --> D1["CogView Text-to-Image"]
        D --> D2["Image Captioning"]
        
        E --> E1["P-Tuning"]
        E --> E2["LoRA Fine-tuning"]
    end
```

Sources: [examples/chatglm/README.md](), [examples/glm/inference_glm.py](), [examples/cogview/inference_cogview.py](), [examples/chatglm/finetune_chatglm.py]()

## Conversational Applications

SAT enables building conversational AI systems, primarily through the ChatGLM model family. These applications can process queries and generate coherent, contextually relevant responses, maintaining conversation history for contextual understanding.

### ChatGLM Chatbot

The ChatGLM chatbot application provides a conversational interface using the ChatGLM-6B model. It processes user inputs, maintains conversation history, and generates relevant responses.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "ChatModel" as chatmodel
    participant "SAT BaseModel" as satmodel
    participant "Tokenizer" as tokenizer
    
    user->>chatmodel: query (text)
    chatmodel->>chatmodel: format query with history
    chatmodel->>tokenizer: tokenize query
    tokenizer->>chatmodel: input_ids
    chatmodel->>satmodel: generate(input_ids)
    satmodel->>chatmodel: output_tokens
    chatmodel->>tokenizer: decode(output_tokens)
    tokenizer->>chatmodel: response text
    chatmodel->>chatmodel: process_response
    chatmodel->>user: formatted response
```

Key components of the ChatGLM chatbot:

1. `ChatModel` class: Integrates with the SAT model and provides generation capabilities
2. Conversation formatting: Maintains history and structures multi-turn conversations
3. Response processing: Cleans and formats generated responses

Example usage of the ChatGLM chatbot:

```python
# Initialize the model
model = ChatModel(args)
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)

# Chat with history tracking
response, history = model.chat(tokenizer, "你好", history=[])
response, history = model.chat(tokenizer, "晚上睡不着应该怎么办", history=history)
```

Sources: [examples/chatglm/chat_model.py:29-189](), [examples/chatglm/chat.py:1-24]()

### Batch Generation

For applications requiring processing of multiple inputs at once, SAT provides batch generation capabilities through the `batch_generate` method in the `ChatModel` class.

```python
# Process multiple queries in a single batch
predictions = model.batch_generate(tokenizer, ["今天天气怎么样？", "你好"])
```

This is useful for:
- Processing multiple user inputs efficiently
- API services that need to handle concurrent requests
- Evaluation scenarios requiring multiple generations

Sources: [examples/chatglm/chat_model.py:191-200]()

## Text Generation Applications

SAT supports general text generation applications through models like GLM, enabling tasks such as creative writing, completion, summarization, and more.

### GLM Text Generation

The GLM text generation application uses GLM models to generate coherent text completions based on prompts. It supports different generation strategies and controls over the generation process.

```mermaid
flowchart TD
    subgraph "GLM Text Generation Pipeline"
        A["Input Text"] --> B["Tokenization"]
        B --> C["Add Mask Token"]
        C --> D["Model Processing"]
        D --> E["filling_sequence"]
        E --> F["Sampling Strategy"]
        F --> G["Generated Output"]
        
        F --> F1["BaseStrategy"]
        F --> F2["BeamSearchStrategy"]
        
        E --> E1["get_masks_and_position_ids_glm"]
    end
```

The GLM text generation system offers:

1. Flexible masking: Supports different masking tokens including `[MASK]`, `[gMASK]`, and `[sMASK]`
2. Multiple sampling strategies: Includes beam search and temperature-based sampling
3. Controllable generation parameters: Allows adjusting temperature, top-k/top-p, and other parameters

Example script for running GLM text generation:

```bash
# Generate text using GLM with beam search
python inference_glm.py \
       --mode inference \
       --fp16 \
       --out-seq-length 200 \
       --input-source ./input.txt \
       --sampling-strategy BeamSearchStrategy
```

Sources: [examples/glm/inference_glm.py:33-146](), [examples/glm/scripts/generate_glm.sh]()

## Multimodal Applications

SAT extends beyond text-only applications to multimodal domains, particularly through the CogView model which enables text-to-image generation.

### CogView Text-to-Image Generation

The CogView application allows generating images from textual descriptions using the CogView model. This enables creative visual content generation based on natural language input.

```mermaid
flowchart TD
    subgraph "CogView Text-to-Image Generation"
        A["Text Description"] --> B["Tokenizer.parse_query"]
        B --> C["Text Tokens + Image Mask Tokens"]
        C --> D["filling_sequence with CachedAutoregressiveModel"]
        D --> E["BaseStrategy with Temperature/TopK"]
        E --> F["Generated Image Tokens"]
        F --> G["Tokenizer.DecodeIds"]
        G --> H["Generated Image"]
    end
```

The text-to-image generation system offers:

1. Text conditional image generation: Generate images based on text descriptions
2. Controllable sampling: Adjust temperature and top-k for different creative outputs
3. Batch processing: Generate multiple images for a single prompt

Example usage:

```bash
# Generate images from text descriptions
python inference_cogview.py \
       --tokenizer-type cogview \
       --mode inference \
       --fp16 \
       --temperature 1.03 \
       --top_k 200 \
       --input-source ./input.txt \
       --output-path samples_text2image
```

Sources: [examples/cogview/inference_cogview.py:25-84](), [examples/cogview/scripts/text2image_cogview.sh]()

### Image Captioning

SAT also supports the reverse direction - generating text descriptions for images. This can be done using the CogView model for image captioning tasks.

Sources: [examples/cogview/inference_cogview_caps.py]()

## Fine-tuning Applications

SAT provides powerful fine-tuning capabilities to adapt pre-trained models for specific tasks while being computationally efficient.

### Advertisement Generation Fine-tuning Example

One practical application showcased in the repository is fine-tuning ChatGLM for advertisement generation (AdGen), demonstrating how to adapt language models for specific commercial applications.

```mermaid
flowchart TD
    subgraph "Parameter-Efficient Fine-tuning Pipeline"
        A["Pre-trained ChatGLM Model"] --> B["Add Fine-tuning Mixin"]
        B --> C["P-Tuning / LoRA"]
        C --> D["Fine-tune on AdvertiseGen Dataset"]
        D --> E["Inference with Fine-tuned Model"]
        E --> F["Generated Advertisements"]
        
        C --> C1["P-Tuning (Prefix Tokens)"]
        C --> C2["LoRA (Low-Rank Adaptation)"]
    end
```

The SAT framework supports two primary parameter-efficient fine-tuning methods:

1. **P-Tuning**: Adds trainable prefix tokens while keeping the base model frozen
   - Implemented via `PTuningV2Mixin` class
   - Requires fewer parameters than full fine-tuning
   - Example configuration in [examples/chatglm/scripts/finetune_adgen_ptuning.sh]()

2. **LoRA Fine-tuning**: Low-rank adaptation of model weights
   - Implemented via `LoraMixin` class
   - Modifies only a small subset of model parameters
   - Example configuration in [examples/chatglm/scripts/finetune_adgen_lora.sh]()

Key components of the fine-tuning application:

```python
# Fine-tuning model definition
class FineTuneModel(ChatGLMModel):
    def __init__(self, args, transformer=None, **kw_args):
        super().__init__(args, transformer=transformer, **kw_args)
        if args.use_ptuning:
            self.add_mixin("ptuning", PTuningV2Mixin(args.num_layers, args.hidden_size // args.num_attention_heads, args.num_attention_heads, args.pre_seq_len))
        if args.use_lora:
            self.add_mixin("lora", LoraMixin(args.num_layers, args.lora_rank), reinit=True)
```

For inference with the fine-tuned model:

```python
# Load fine-tuned model
model, args = ChatModel.from_pretrained(model_path, args, FineTuneModel, prefix='model.')

# Generate advertisements from prompts
tokens = tokenizer(summary, return_tensors='pt')['input_ids'].cuda()
outputs = model.generate(input_ids=tokens, **gen_kwargs)
preds = tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

Sources: [examples/chatglm/finetune_chatglm.py:14-29](), [examples/chatglm/inference_adgen.py](), [examples/chatglm/README.md:19-82]()

## Application Integration

SAT applications can be integrated into larger systems or used as standalone utilities. The following diagram illustrates how SAT applications can be integrated into different environments:

```mermaid
flowchart LR
    subgraph "Application Integration"
        A["SAT Model"] --> B["Python Applications"]
        A --> C["Web Services"]
        A --> D["CLI Tools"]
        
        B --> B1["Jupyter Notebooks"]
        B --> B2["Python Scripts"]
        
        C --> C1["API Endpoints"]
        C --> C2["Chat Interfaces"]
        
        D --> D1["Text Generation CLI"]
        D --> D2["Image Generation CLI"]
    end
```

Key integration patterns:

1. **Python Integration**: Import SAT models and utilities directly in Python applications
2. **CLI Applications**: Use script-based interfaces for text and image generation
3. **Web Services**: Wrap SAT models in API endpoints for remote access

Sources: [examples/chatglm/chat.py](), [examples/glm/inference_glm.py](), [examples/cogview/inference_cogview.py]()

## Performance Considerations

When deploying SAT applications, several performance considerations should be addressed:

| Feature | Description | Relevant Files |
|---------|-------------|----------------|
| Memory Efficiency | Use half-precision (FP16) for inference | [examples/glm/inference_glm.py:52-53]() |
| Batch Processing | Process multiple inputs in parallel | [examples/chatglm/chat_model.py:191-200]() |
| Model Parallelism | Distribute large models across multiple GPUs | [examples/chatglm/transform_param.py:54]() |
| Generation Caching | Use `CachedAutoregressiveMixin` for memory-efficient generation | [examples/glm/inference_glm.py:165]() |

Sources: [examples/glm/inference_glm.py](), [examples/chatglm/chat_model.py](), [examples/chatglm/transform_param.py]()

## Summary

The SAT framework provides a rich set of example applications that demonstrate its versatility and power. From conversational AI and text generation to multimodal applications and efficient fine-tuning, SAT supports a wide range of use cases. These examples serve as building blocks for creating custom applications tailored to specific needs, leveraging the framework's flexibility and extensibility.

---

# Page: Chatbots and Conversation

# Chatbots and Conversation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm/README.md](examples/chatglm/README.md)
- [examples/chatglm/chat.py](examples/chatglm/chat.py)
- [examples/chatglm/chat_model.py](examples/chatglm/chat_model.py)
- [examples/chatglm/finetune_chatglm.py](examples/chatglm/finetune_chatglm.py)
- [examples/chatglm/inference_adgen.py](examples/chatglm/inference_adgen.py)
- [examples/chatglm/inference_chatglm.py](examples/chatglm/inference_chatglm.py)
- [examples/chatglm/scripts/finetune_adgen_lora.sh](examples/chatglm/scripts/finetune_adgen_lora.sh)
- [examples/chatglm/scripts/finetune_adgen_ptuning.sh](examples/chatglm/scripts/finetune_adgen_ptuning.sh)
- [examples/chatglm/transform_param.py](examples/chatglm/transform_param.py)

</details>



## Purpose and Scope

This document describes how to build and use conversational agents (chatbots) using the SwissArmyTransformer (SAT) framework. The focus is on the `ChatModel` class and related utilities that enable natural language conversation with large language models. For information about fine-tuning approaches that can be used with these chatbots, see [Fine-tuning Approaches](#7) and [Parameter-Efficient Fine-tuning](#7.1).

## Overview of the Conversation System

The SAT framework provides a specialized interface for building conversational agents, primarily through the `ChatModel` class which wraps SAT models with conversation capabilities.

```mermaid
graph TD
    subgraph "Chatbot Architecture"
        User["User Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> ChatModel["ChatModel Class"]
        ChatModel --> BaseModel["SAT BaseModel"]
        BaseModel --> Generation["Generation System"]
        Generation --> Decoder["Response Decoding"]
        Decoder --> Response["Generated Response"]
        
        ConversationHistory["Conversation History"] --- ChatModel
    end
```

Sources: [examples/chatglm/chat_model.py](), [examples/chatglm/chat.py]()

## ChatModel Implementation

The `ChatModel` class serves as the primary interface for conversation and builds on SAT's model architecture with additional conversation-specific functionality.

```mermaid
classDiagram
    class ChatModel {
        +model: BaseModel
        +device: torch.device
        +config: AutoConfig
        +generation_config: GenerationConfig
        +from_pretrained(name, args)
        +chat(tokenizer, query, history)
        +batch_generate(tokenizer, queries)
        +process_response(response)
        +can_generate()
        -_update_model_kwargs_for_generation()
        -prepare_inputs_for_generation()
        -_reorder_cache()
    }
    
    ChatModel --|> nn.Module: extends
    ChatModel --|> GenerationMixin: implements
    
    class BaseModel {
        +parameters()
        +forward()
    }
    
    ChatModel o-- BaseModel: contains
```

The `ChatModel` class inherits from PyTorch's `nn.Module` and Hugging Face's `GenerationMixin`, combining SAT's transformer models with generation capabilities. The class provides methods for:

1. **Initialization** - Loading a pretrained model
2. **Conversation** - Managing dialog with history tracking
3. **Text Generation** - Handling the generation pipeline
4. **Response Processing** - Post-processing generated responses

Sources: [examples/chatglm/chat_model.py:29-130]()

### Key Components

- **Model Initialization**: The class can load any SAT model, with ChatGLM being the default
- **Generation Config**: Controls parameters like temperature and top-p sampling
- **Input Processing**: Handles tokenization and formatting of conversation history
- **Response Generation**: Manages the text generation process
- **History Tracking**: Maintains conversation context across multiple turns

## Using Chatbots

### Basic Conversation

To create a simple chatbot with SAT, you need to initialize a `ChatModel` and tokenizer, then use the `chat` method for conversation:

```mermaid
sequenceDiagram
    participant User
    participant ChatModel
    participant Tokenizer
    participant Model as "SAT Model"
    
    User->>ChatModel: chat(tokenizer, "Hello", history=[])
    ChatModel->>Tokenizer: tokenize prompt
    Tokenizer->>ChatModel: input_ids
    ChatModel->>Model: generate(input_ids)
    Model->>ChatModel: outputs
    ChatModel->>Tokenizer: decode(outputs)
    Tokenizer->>ChatModel: response_text
    ChatModel->>ChatModel: process_response(response_text)
    ChatModel->>User: response, updated_history
```

Sources: [examples/chatglm/chat.py:11-20](), [examples/chatglm/chat_model.py:165-189]()

### Code Example for Basic Usage

A basic example of using the `ChatModel` class:

1. Initialize the model and tokenizer
2. Start a conversation with an empty history
3. Continue the conversation, passing the history to maintain context

Sources: [examples/chatglm/chat.py:11-22]()

## Conversation Pipeline

The conversation pipeline in SAT consists of several key steps that handle the transformation of user queries into model responses:

```mermaid
flowchart LR
    subgraph "Conversation Pipeline"
        A["Query Text"] --> B["Format with History"]
        B --> C["Tokenize Input"]
        C --> D["Model Forward Pass"]
        D --> E["Token Generation"]
        E --> F["Response Decoding"]
        F --> G["Response Processing"]
        G --> H["Update History"]
    end
```

Sources: [examples/chatglm/chat_model.py:165-189]()

### History Management

The `chat` method manages conversation history as a list of query-response pairs:

1. For a new conversation, an empty history list is created
2. Each turn appends a new (query, response) tuple to the history
3. When formatting prompts, history is included in a structured format

```
[Round 0]
问：{first_query}
答：{first_response}
[Round 1]
问：{second_query}
答：{second_response}
...
[Round N]
问：{current_query}
答：
```

Sources: [examples/chatglm/chat_model.py:176-181]()

### Response Generation

The response generation process relies on the underlying model's capabilities, enhanced with specific generation parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| max_length | Maximum response length | 2048 |
| num_beams | Number of beams for beam search | 1 |
| do_sample | Whether to use sampling | True |
| top_p | Nucleus sampling parameter | 0.7 |
| temperature | Sampling temperature | 0.95 |

Sources: [examples/chatglm/chat_model.py:173-174]()

## Fine-tuning Chatbots

SAT provides methods for fine-tuning conversation models to improve their performance on specific tasks or domains.

```mermaid
graph TD
    subgraph "Chatbot Fine-tuning"
        BaseModel["ChatGLM Base Model"] --> FineTuneModel["FineTuneModel"]
        FineTuneModel --> PTuningMixin["PTuningV2Mixin"]
        FineTuneModel --> LoraMixin["LoraMixin"]
        
        Dataset["Conversation Dataset"] --> Preprocess["Preprocess Function"]
        Preprocess --> TrainingData["Training Data"]
        
        FineTuneModel --> ForwardStep["Forward Step"]
        TrainingData --> ForwardStep
        
        ForwardStep --> Loss["Calculate Loss"]
        Loss --> Update["Update Parameters"]
        
        FineTuneModel --> FineTuneChat["FineTuneChat"]
        FineTuneChat --> ChatModel["ChatModel"]
    end
```

Sources: [examples/chatglm/finetune_chatglm.py:14-46]()

### Parameter-Efficient Fine-tuning

SAT supports multiple parameter-efficient fine-tuning methods for chatbots:

1. **P-Tuning v2**: Adds trainable prompt tokens to the model
   - Controlled via `pre_seq_len` parameter
   - Only updates a small set of parameters

2. **LoRA**: Adds low-rank adaptation matrices to attention layers
   - Controlled via `lora_rank` parameter
   - Efficient for adaptation to new domains

Sources: [examples/chatglm/finetune_chatglm.py:17-20](), [examples/chatglm/scripts/finetune_adgen_ptuning.sh](), [examples/chatglm/scripts/finetune_adgen_lora.sh]()

### Fine-tuning Process

The fine-tuning process involves:

1. Creating a `FineTuneModel` that adds P-Tuning or LoRA mixins to the base model
2. Wrapping it in a `FineTuneChat` class that inherits from `ChatModel`
3. Processing conversation data into suitable input-output pairs
4. Training with a custom forward step that calculates language modeling loss
5. Evaluating using metrics like ROUGE and BLEU scores

Sources: [examples/chatglm/finetune_chatglm.py:121-143](), [examples/chatglm/finetune_chatglm.py:75-107]()

## Batch Generation

For scenarios requiring responses to multiple queries, SAT provides batch generation capabilities through the `batch_generate` method:

```mermaid
flowchart LR
    subgraph "Batch Generation Process"
        A["Multiple Queries"] --> B["Tokenize with Padding"]
        B --> C["Transfer to Device"]
        C --> D["Model Generate"]
        D --> E["Batch Decode"]
        E --> F["Return Responses"]
    end
```

This allows efficient processing of multiple conversation turns in parallel, useful for applications like:
- Processing conversation logs
- Evaluation on test sets
- Serving multiple users in applications

Sources: [examples/chatglm/chat_model.py:191-200](), [examples/chatglm/chat.py:21-22]()

## Advanced Usage

### Custom Response Processing

The `process_response` method provides post-processing for generated text, handling:
- Whitespace and formatting
- Special token replacement
- Punctuation normalization for Chinese text

Sources: [examples/chatglm/chat_model.py:150-163]()

### Integration with Applications

The ChatModel can be integrated into various applications by:
1. Loading a saved model (including fine-tuned versions)
2. Creating an API around the `chat` and `batch_generate` methods
3. Managing conversation state between requests

Sources: [examples/chatglm/inference_adgen.py:19-31]()

---

# Page: Visual Understanding

# Visual Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clip/README.md](examples/clip/README.md)
- [examples/clip/clip_finetune_model.py](examples/clip/clip_finetune_model.py)
- [examples/clip/finetune_clip_cifar10wp.py](examples/clip/finetune_clip_cifar10wp.py)
- [examples/clip/scripts/finetune_cifar10wp.sh](examples/clip/scripts/finetune_cifar10wp.sh)
- [examples/vit/README.md](examples/vit/README.md)
- [examples/vit/config/vit_base_config.py](examples/vit/config/vit_base_config.py)
- [examples/vit/finetune_vit_cifar10.py](examples/vit/finetune_vit_cifar10.py)
- [examples/vit/scripts/finetune_cifar10.sh](examples/vit/scripts/finetune_cifar10.sh)
- [examples/vit/transform_param.py](examples/vit/transform_param.py)
- [examples/vit/vit_ft_model.py](examples/vit/vit_ft_model.py)
- [sat/model/official/vit_model.py](sat/model/official/vit_model.py)

</details>



## Purpose and Scope

This document details the visual understanding capabilities in the SwissArmyTransformer (SAT) framework. It covers vision transformer models, image processing pipelines, fine-tuning techniques for visual tasks, and example applications. For text generation and language understanding, see [Text Generation System](#4) and [Text Models](#5.3).

## Vision Models Architecture

SAT provides implementations of various vision models, with Vision Transformer (ViT) and CLIP being the primary architectures.

### Vision Transformer (ViT)

ViT is a transformer-based architecture for image classification that treats image patches as tokens, similar to how text is processed in NLP transformers.

```mermaid
graph TD
    subgraph "ViT Architecture"
        image["Input Image"] --> patches["Image Patches"]
        patches --> embeddings["Patch Embeddings"]
        embeddings --> transformer["Transformer Encoder"]
        transformer --> cls["CLS Token Representation"]
        cls --> prediction["Class Prediction"]
        
        subgraph "ViTModel Components"
            patch_emb["ImagePatchEmbeddingMixin"] --> emb["Patch Embedding Logic"]
            pos_emb["InterpolatedPositionEmbeddingMixin"] --> pos["Position Embedding"]
            classifier["ClsMixin"] --> final["Classification Head"]
        end
    end
```

Sources: [sat/model/official/vit_model.py](), [examples/vit/vit_ft_model.py]()

#### ViT Implementation in SAT

The `ViTModel` class is the core implementation, with several key components:

```mermaid
classDiagram
    class BaseModel {
        <<parent class>>
    }
    class ViTModel {
        +ViTProperty property
        +add_mixin()
    }
    class ViTProperty {
        +image_size
        +patch_size
        +grid_size
        +num_patches
        +pre_len
        +post_len
        +seq_len
    }
    class ImagePatchEmbeddingMixin {
        +proj
        +word_embedding_forward()
    }
    class InterpolatedPositionEmbeddingMixin {
        +position_embedding_forward()
        +reinit()
    }
    class ClsMixin {
        +classifier
        +final_forward()
    }
    
    BaseModel <|-- ViTModel
    ViTModel *-- ViTProperty
    ViTModel o-- ImagePatchEmbeddingMixin
    ViTModel o-- InterpolatedPositionEmbeddingMixin
    ViTModel o-- ClsMixin
```

Sources: [sat/model/official/vit_model.py:104-126]()

### CLIP (Contrastive Language-Image Pre-training)

CLIP is a multi-modal model that learns visual concepts from natural language supervision, enabling zero-shot visual classification.

```mermaid
graph TD
    subgraph "CLIP Architecture"
        image["Image Input"] --> image_encoder["Image Encoder"]
        text["Text Input"] --> text_encoder["Text Encoder"]
        image_encoder --> image_features["Image Features"]
        text_encoder --> text_features["Text Features"]
        image_features --> similarity["Cosine Similarity"]
        text_features --> similarity
        similarity --> contrastive_loss["Contrastive Loss"]
    end
```

Sources: [examples/clip/clip_finetune_model.py]()

## Image Processing Pipeline

### Patch Embedding

Images are divided into fixed-size patches, which are then projected to the embedding dimension:

```mermaid
graph LR
    subgraph "Patch Embedding Process"
        img["Input Image (B,C,H,W)"] --> conv["Conv2d (patch_size kernel)"]
        conv --> reshape["Reshape to Sequence"]
        reshape --> cat["Concatenate with CLS Token"]
    end
```

The `ImagePatchEmbeddingMixin` implements this process:

1. Projects image patches using a convolutional layer
2. Flattens the patches into a sequence
3. Concatenates with special tokens (CLS, etc.)

Sources: [sat/model/official/vit_model.py:40-59]()

### Position Embedding Interpolation

SAT provides a flexible position embedding system that can adapt to different image resolutions:

```mermaid
flowchart TD
    subgraph "Position Embedding Interpolation"
        original["Original Position Embeddings"] --> split["Split into Pre/Image/Post Parts"]
        split --> reshape["Reshape Image Embeddings to 2D Grid"]
        reshape --> interpolate["Interpolate to New Resolution"]
        interpolate --> flatten["Flatten Back to Sequence"]
        flatten --> merge["Merge with Pre/Post Embeddings"]
        merge --> new["New Position Embeddings"]
    end
```

The `InterpolatedPositionEmbeddingMixin` supports:
- Offline mode: Pre-computed embeddings for a specific resolution
- Online mode: Dynamic interpolation during forward pass
- Resolution adjustment via the `reinit` method

Sources: [sat/model/official/vit_model.py:62-93]()

## Fine-tuning for Visual Tasks

SAT provides mechanisms for fine-tuning vision models on specific tasks.

### ViT Fine-tuning for Image Classification

The framework allows fine-tuning ViT models on image classification datasets:

```mermaid
flowchart TD
    subgraph "ViT Fine-tuning Pipeline"
        pretrained["Pretrained ViT Model"] --> modify["Modify Classification Head"]
        modify --> finetune["Fine-tune on Target Dataset"]
        finetune --> eval["Evaluate Performance"]
    end
```

Key components for ViT fine-tuning:
- `ViTFinetuneModel`: Extends the base ViT model for fine-tuning
- Custom classification head via `ClsMixin`
- Resolution adjustment support

Sources: [examples/vit/vit_ft_model.py](), [examples/vit/finetune_vit_cifar10.py]()

### CLIP Fine-tuning Approaches

CLIP can be fine-tuned in different ways:

1. **Image encoder fine-tuning**: Update only the image encoder for classification tasks
2. **Prompt-based fine-tuning**: Using text prompts for classification while keeping most parameters frozen

```mermaid
flowchart TD
    subgraph "CLIP Fine-tuning Variants"
        clip["CLIP Model"] --> img_only["Image Encoder Fine-tuning"]
        clip --> prompt["Prompt-based Fine-tuning"]
        
        img_only --> freeze_text["Freeze Text Encoder"]
        img_only --> new_classifier["Add Classification Head"]
        
        prompt --> template["Create Text Templates"]
        prompt --> zero_shot["Zero-shot Classification"]
    end
```

The `CLIP_finetune` and `CLIP_wp` classes manage these fine-tuning approaches by controlling which parameters are frozen and which are updated.

Sources: [examples/clip/clip_finetune_model.py](), [examples/clip/finetune_clip_cifar10wp.py]()

## Example Applications

### Image Classification with ViT

Fine-tuning ViT on CIFAR-10 dataset:

```mermaid
flowchart LR
    subgraph "ViT CIFAR-10 Fine-tuning"
        load["Load Pretrained ViT"] --> resize["Resize Images to New Resolution"]
        resize --> batch["Batch Processing Logic"]
        batch --> forward["Forward Pass & Loss Calculation"]
        forward --> optimize["Optimization Step"]
        optimize --> eval["Evaluate Accuracy"]
    end
```

The fine-tuning process includes:
1. Data loading and augmentation
2. Model initialization with adjusted resolution
3. Forward step with image patch processing
4. Classification loss calculation
5. Evaluation using classification accuracy

Sources: [examples/vit/finetune_vit_cifar10.py](), [examples/vit/scripts/finetune_cifar10.sh]()

### Classification with CLIP Prompts

Using CLIP for classification via prompt engineering:

```mermaid
flowchart TD
    subgraph "CLIP Prompt-based Classification"
        image["Input Image"] --> img_encode["Image Encoder"]
        prompts["Text Prompts"] --> txt_encode["Text Encoder"]
        img_encode --> img_feat["Image Feature"]
        txt_encode --> txt_feat["Text Features"]
        img_feat --> similarity["Calculate Similarity Scores"]
        txt_feat --> similarity
        similarity --> classify["Choose Highest Score"]
    end
```

This approach involves:
1. Creating text prompts for each class ("a photo of a [class]")
2. Encoding both image and text prompts
3. Computing similarity between image and text features
4. Classifying based on highest similarity score

Sources: [examples/clip/finetune_clip_cifar10wp.py](), [examples/clip/scripts/finetune_cifar10wp.sh]()

## Performance and Results

The SAT implementation achieves strong performance on various computer vision tasks:

| Model | Dataset | Accuracy | Training Iterations |
|-------|---------|----------|---------------------|
| ViT-Base-224-16-21k | CIFAR-10 | 98.38% | 1000 |
| ViT-Base-224-16-21k | ImageNet-1k | 79.95% | 1000 |
| CLIP | CIFAR-10 | 94.02% | 1000 |
| CLIP (with prompts) | CIFAR-10 | 95.68% | 100 |

Sources: [examples/vit/README.md](), [examples/clip/README.md]()

## Implementation Details

### Model Parameter Transformation

SAT provides utilities to transform pretrained vision model weights from other frameworks:

```mermaid
flowchart LR
    subgraph "Parameter Transformation Pipeline"
        external["External Model Parameters"] --> extract["Extract Layer Weights"]
        extract --> remap["Remap to SAT Structure"]
        remap --> validate["Validate Transformation"]
        validate --> save["Save SAT Checkpoint"]
    end
```

The transformation process handles:
- Patch embedding projection weights
- Position embeddings with proper grid reshaping
- Attention and MLP layer weights
- Classification head weights

Sources: [examples/vit/transform_param.py]()

This comprehensive system enables SwissArmyTransformer to support various visual understanding tasks with state-of-the-art performance.

---

# Page: Training Utilities

# Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cogview/scripts/large_scale_select.sh](examples/cogview/scripts/large_scale_select.sh)
- [examples/cogview/scripts/pretrain_multiple_nodes.sh](examples/cogview/scripts/pretrain_multiple_nodes.sh)
- [tutorials/inference.md](tutorials/inference.md)
- [tutorials/training.md](tutorials/training.md)

</details>



## Purpose and Overview

This page documents the training utilities provided by the SwissArmyTransformer (SAT) framework. These utilities are designed to streamline the process of training transformer models by providing flexible APIs for dataset loading, training loops, forward/backward passes, and model saving/loading. For information about the overall training system architecture, see [Training System](#3), and for specifics about the data loading pipeline, see [Data Loading Pipeline](#3.1).

The training utilities in SAT are built to:
- Support both pretraining and fine-tuning of various model architectures
- Integrate with DeepSpeed for efficient distributed training
- Provide customizable training loops through function injection
- Handle dataset processing, distribution, and caching
- Simplify hyperparameter management and checkpoint handling

Sources: [tutorials/training.md:1-17]()

## Training API Overview

The core of SAT's training utilities is the `training_main()` function, which provides a simple yet powerful API for training any PyTorch model. 

```mermaid
flowchart TD
    subgraph "SAT Training API"
        A["get_args()"] --> B["training_main()"]
        B --> C["model_cls"]
        B --> D["forward_step_function"]
        B --> E["create_dataset_function"]
        B --> F["handle_metrics_function"]
        B --> G["init_function"]
        
        C --> C1["BaseModel or PyTorch model"]
        D --> D1["Custom forward computation"]
        E --> E1["Dataset creation and processing"]
        F --> F1["Metrics handling during evaluation"]
        G --> G1["Model initialization hook"]
    end
```

The `training_main()` function requires the following parameters:
- `model_cls`: A PyTorch module class or instance to be trained
- `forward_step_function`: A function that handles a single forward step
- `create_dataset_function`: A function that creates and returns a PyTorch dataset
- `handle_metrics_function` (optional): For custom metrics processing during evaluation
- `init_function` (optional): A hook for model modifications just before training starts

Sources: [tutorials/training.md:3-27]()

## Dataset Handling

The training utilities provide flexible mechanisms for handling datasets during training.

```mermaid
flowchart LR
    subgraph "Dataset Handling Flow"
        A["create_dataset_function"] --> B{"Dataset Source"}
        B --> C["Custom Dataset"]
        B --> D["Hugging Face Dataset"]
        
        C --> E["torch.utils.data.Dataset"]
        D --> F["load_hf_dataset()"]
        F --> E
        
        E --> G["SAT Data Processing"]
        G --> H["Dataset Splitting"]
        G --> I["Worker Distribution"]
        G --> J["Shuffling"]
        G --> K["Duplication to match train_iters"]
    end
```

Key dataset handling features:
- The `create_dataset_function` takes `path` and `args` parameters
- Returns a standard PyTorch dataset object
- SAT automatically handles:
  - Splitting the dataset across workers
  - Random shuffling without storing large mapping lists
  - Dataset duplication to ensure enough data for the specified training iterations
- Dataset splitting with `--split` argument (e.g., `--split 95,5,5` splits into 95% train, 5% valid, 5% test)
- Hugging Face dataset integration via `load_hf_dataset()` with built-in caching

Sources: [tutorials/training.md:31-45]()

## Forward Step Customization

The forward step function is a crucial customization point that defines how the model processes data and computes losses during training.

```mermaid
flowchart TD
    subgraph "Forward Step Process"
        A["data_iterator.next()"] --> B["Raw Inputs"]
        B --> C["Input Processing"]
        C --> D["model(inputs)"]
        D --> E["Model Outputs"]
        E --> F["Loss Computation"]
        F --> G["Metrics Calculation"]
        
        H["forward_step_function"] --> B
        H --> C
        H --> D
        H --> F
        H --> G
        
        F --> I["return loss, metrics_dict"]
    end
```

A typical forward step function:
1. Retrieves the next batch from the data iterator
2. Processes inputs (e.g., converts to fp16 if needed)
3. Passes inputs to the model
4. Computes loss from model outputs
5. Calculates additional metrics
6. Returns the loss and a dictionary of metrics

The function signature is: `forward_step(data_iterator, model, args, timers)`

Sources: [tutorials/training.md:47-74]()

## Hyperparameter Management

SAT provides extensive hyperparameter management utilities for controlling various aspects of the training process.

| Category | Key Hyperparameters | Description |
|----------|---------------------|-------------|
| Training Loop | `--train-iters` | Total number of training iterations |
| | `--eval-interval` | Frequency of evaluation |
| | `--save-interval` | Frequency of checkpoint saving |
| Optimization | `--lr` | Learning rate |
| | `--warmup` | Warmup ratio for learning rate |
| | `--lr-decay-style` | Style of learning rate decay (e.g., cosine) |
| Batch Processing | `--batch-size` | Batch size per GPU |
| | `--gradient-accumulation-steps` | Number of steps for gradient accumulation |
| Resource Management | `--fp16` | Enable mixed precision training |
| | `--checkpoint-activations` | Enable activation checkpointing to save memory |
| | `--zero-stage` | DeepSpeed ZeRO optimization stage |
| Distributed Training | `--model-parallel-size` | Degree of model parallelism |
| | `--distributed-backend` | Backend for distributed communication (e.g., nccl) |

These hyperparameters can be specified via command-line arguments and are managed by the `get_args()` function.

Sources: [tutorials/training.md:77-81](), [examples/cogview/scripts/pretrain_multiple_nodes.sh:20-43]()

## Model Checkpoints

SAT provides utilities for saving and loading model checkpoints during training.

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        A["training_main()"] --> B["Training Loop"]
        B --> C{"args.save_interval iterations?"}
        C -->|Yes| D["Save Checkpoint"]
        D --> E["Model State Dict"]
        E --> F["Disk Storage at args.save path"]
        
        G["Model.from_pretrained()"] --> H["Load Checkpoint"]
        H --> I["Create Model Instance"]
        I --> J["Load State Dict"]
        J --> K["Ready for Inference/Fine-tuning"]
    end
```

Key checkpoint features:
- Controlled by `--save-interval` (iterations between saves) and `--save` (directory path)
- Checkpoints store model weights but not optimizer states (to save disk space)
- Loading pretrained models is done via `ModelClass.from_pretrained(name, args, url=None, home_path=None)`
- The framework supports both pretraining from scratch and fine-tuning from existing checkpoints

Sources: [tutorials/training.md:83-93]()

## DeepSpeed Integration

SAT seamlessly integrates with DeepSpeed for efficient distributed training across multiple GPUs and nodes.

```mermaid
flowchart LR
    subgraph "DeepSpeed Integration"
        A["training_main()"] --> B["DeepSpeed Engine"]
        B --> C["ZeRO Optimization"]
        B --> D["Mixed Precision Training"]
        B --> E["Gradient Accumulation"]
        B --> F["Model Parallelism"]
        B --> G["Distributed Training"]
        
        H["DeepSpeed Config JSON"] --> B
        I["Command Line Args"] --> B
    end
```

To enable DeepSpeed:
1. Add `--deepspeed` flag to command line arguments
2. Specify DeepSpeed configuration with `--deepspeed_config [config_file.json]`
3. Set relevant parameters like `--zero-stage`, `--fp16`, etc.

Key DeepSpeed features utilized by SAT:
- ZeRO optimizer for memory-efficient distributed training
- Mixed precision training with FP16
- Gradient accumulation across multiple steps
- Efficient communication through NCCL backend
- Activation checkpointing to save GPU memory

Sources: [examples/cogview/scripts/pretrain_multiple_nodes.sh:44-48](), [examples/cogview/scripts/pretrain_multiple_nodes.sh:1-17]()

## Training Script Examples

SAT provides example training scripts that demonstrate how to use the training utilities in practice. Here are some common patterns:

### Multi-Node Pretraining

```mermaid
flowchart TD
    subgraph "Multi-Node Training Process"
        A["Script Configuration"] --> B["Set Environment Variables"]
        B --> C["Define Model Parameters"]
        C --> D["Define Training Parameters"]
        D --> E["Create DeepSpeed Config"]
        E --> F["Launch with deepspeed Command"]
        F --> G["Execute training_main()"]
    end
```

Example script components:
- Environment configuration (`NCCL_DEBUG`, `NCCL_IB_DISABLE`, etc.)
- Node/GPU configuration (number of workers, GPUs per worker)
- Model configuration (layers, hidden size, attention heads)
- Training parameters (sequence length, learning rate, warmup, batch size)
- DeepSpeed configuration (ZeRO stage, optimization settings)
- Launch command using `deepspeed --num_nodes X --num_gpus Y --hostfile [path]`

Sources: [examples/cogview/scripts/pretrain_multiple_nodes.sh:1-56]()

### Inference Scripts

While focused on training, the utilities also support inference mode with appropriate configuration:

```mermaid
flowchart TD
    subgraph "Inference Process"
        A["Load Pretrained Model"] --> B["Set Inference Mode"]
        B --> C["Configure Sampling Parameters"]
        C --> D["Define Input Source"]
        D --> E["Execute Inference"]
        E --> F["Save Results"]
    end
```

Key inference parameters:
- `--mode inference` to set inference mode
- Model loading from checkpoint path
- Sampling parameters (temperature, top_k)
- Batch size configuration
- Input/output path specification

Sources: [examples/cogview/scripts/large_scale_select.sh:26-46]()

## Integration with the Overall Training System

The training utilities are a key component of SAT's overall training system, providing the interface between the high-level training logic and the low-level model operations.

```mermaid
flowchart TD
    subgraph "SAT Training System Integration"
        A["Command Line Arguments"] --> B["get_args()"]
        B --> C["training_main()"]
        
        C --> D["initialize_distributed()"]
        C --> E["get_model()"]
        C --> F["make_loaders()"]
        C --> G["Training Loop"]
        
        E --> E1["BaseModel"]
        E --> E2["Model Mixins"]
        E --> E3["Load Checkpoint"]
        
        F --> F1["create_dataset_function"]
        F --> F2["DataLoader Distribution"]
        
        G --> G1["forward_step()"]
        G --> G2["backward_step()"]
        G --> G3["optimization"]
        G --> G4["evaluation"]
        G --> G5["save_checkpoint()"]
        
        H["DeepSpeed"] --> C
        H --> G1
        H --> G2
        H --> G3
    end
```

The training utilities integrate with:
- The BaseModel system and model mixins ([Core Architecture](#2))
- The data loading pipeline ([Data Loading Pipeline](#3.1))
- The model parallelism system ([Model Parallelism](#2.1))
- DeepSpeed for distributed training optimization
- Resource management for model loading/saving ([Resource Management](#2.2))

Sources: [tutorials/training.md:1-93]()

This comprehensive set of training utilities makes SAT a powerful and flexible framework for training transformer models across diverse scenarios, from single-GPU fine-tuning to large-scale distributed pretraining.