<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 8 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/configs/__init__.py](pix2struct/configs/__init__.py)
- [pix2struct/configs/init/__init__.py](pix2struct/configs/init/__init__.py)
- [pix2struct/configs/models/__init__.py](pix2struct/configs/models/__init__.py)
- [pix2struct/configs/models/pix2struct.gin](pix2struct/configs/models/pix2struct.gin)
- [pix2struct/configs/optimizers/__init__.py](pix2struct/configs/optimizers/__init__.py)
- [pix2struct/configs/runs/__init__.py](pix2struct/configs/runs/__init__.py)
- [pix2struct/configs/schedules/__init__.py](pix2struct/configs/schedules/__init__.py)
- [pix2struct/configs/sizes/__init__.py](pix2struct/configs/sizes/__init__.py)
- [pix2struct/configs/sizes/tiny.gin](pix2struct/configs/sizes/tiny.gin)

</details>



## Purpose and Overview

The Pix2Struct Configuration System provides a flexible, modular approach to configuring models, training runs, and inference processes without modifying code. Based on the Gin configuration framework, it allows researchers and developers to experiment with different model architectures, sizes, and training parameters through simple configuration files. 

This page describes the structure and usage of the configuration system in Pix2Struct. For information on the actual model architecture, see [Model Architecture](#2), and for training procedures, see [Training and Evaluation](#6).

## Configuration System Architecture

The configuration system is organized into a hierarchical structure of specialized configuration files that control different aspects of the model and training process.

```mermaid
graph TD
    subgraph "pix2struct/configs"
        Models["models/*.gin"] 
        Sizes["sizes/*.gin"]
        Runs["runs/*.gin"]
        Init["init/*.gin"]
        Optimizers["optimizers/*.gin"]
        Schedules["schedules/*.gin"]
    end
    
    Models --> |"Defines"| ModelArch["Model Architecture"]
    Sizes --> |"Defines"| ModelParams["Model Size Parameters"]
    Runs --> |"Defines"| RunConfig["Run Configurations"]
    Init --> |"Defines"| WeightInit["Weight Initialization"]
    Optimizers --> |"Defines"| OptConfig["Optimizer Settings"]
    Schedules --> |"Defines"| LRSchedules["Learning Rate Schedules"]
    
    ModelArch --> Training
    ModelParams --> Training
    RunConfig --> Training
    WeightInit --> Training
    OptConfig --> Training
    LRSchedules --> Training
    
    RunConfig --> Inference
    ModelArch --> Inference
    ModelParams --> Inference
```

**Diagram: Configuration System Organization**

Sources: [pix2struct/configs/models/pix2struct.gin](), [pix2struct/configs/sizes/tiny.gin]()

## Gin Configuration Framework

Pix2Struct uses Gin, a lightweight configuration framework for Python, to manage its configuration needs. Gin allows for dependency injection and parameter binding without modifying code.

### Key Features of Gin in Pix2Struct

1. **Modularity**: Configuration files can be combined and included in other configuration files
2. **Variable bindings**: Global variables can be set and reused across the configuration
3. **Factory functions**: Functions that create and configure other objects
4. **Dynamic registration**: Allows referencing Python objects by name

```mermaid
graph LR
    GinConfig["Gin Configuration Files"] --> |"Parsed by"| GinParser["Gin Parser"]
    GinParser --> |"Creates"| ConfiguredObjects["Configured Objects"]
    ConfiguredObjects --> |"Used by"| Training["Training Pipeline"]
    ConfiguredObjects --> |"Used by"| Inference["Inference System"]
    
    subgraph "Configuration Flow"
        GinConfig
        GinParser
        ConfiguredObjects
    end
```

**Diagram: Gin Configuration Flow**

Sources: [pix2struct/configs/models/pix2struct.gin]()

## Configuration Categories

### 1. Model Architecture Configurations (`models/*.gin`)

The model architecture configurations define the structure and components of the Pix2Struct model. The main configuration file is `pix2struct.gin`, which specifies the encoder-decoder architecture used for image-to-text transformation.

Key components defined in model configurations include:
- The `ImageEncoder` for processing images
- The `PatchEmbed` for converting image patches to embeddings
- The `Decoder` for generating text output
- The overall `ImageToTextModel` that connects everything

Example from `models/pix2struct.gin`:

```
models.ImageToTextModel:
  module = @models.ImageEncoderTextDecoder()
  input_vocabulary = @seqio.PassThroughVocabulary()
  output_vocabulary = @seqio.SentencePieceVocabulary()
  optimizer_def = %OPTIMIZER
  z_loss = 0.0001
```

Sources: [pix2struct/configs/models/pix2struct.gin:59-65]()

### 2. Model Size Configurations (`sizes/*.gin`)

Size configurations define the dimensions and capacity of the model, controlling parameters like:
- Number of encoder and decoder layers
- Number of attention heads
- Embedding dimensions
- MLP dimensions

Example from `sizes/tiny.gin`:

```
NUM_ENCODER_LAYERS = 2
NUM_DECODER_LAYERS = 2
NUM_HEADS = 2
HEAD_DIM = 2
MLP_DIM = 2
EMBED_DIM = 2
```

Sources: [pix2struct/configs/sizes/tiny.gin:1-6]()

### 3. Run Configurations (`runs/*.gin`)

Run configurations specify settings for different execution modes including:
- Training configurations
- Evaluation settings
- Inference parameters

These files typically include task specifications, batch sizes, and other runtime parameters.

### 4. Initialization Configurations (`init/*.gin`)

These configurations specify how model weights should be initialized, which can significantly impact training convergence and stability.

### 5. Optimizer Configurations (`optimizers/*.gin`)

Optimizer configurations define which optimization algorithm to use (e.g., Adafactor, Adam) and their associated parameters like learning rate, weight decay, etc.

### 6. Learning Rate Schedule Configurations (`schedules/*.gin`)

These configurations define how learning rates change throughout training, supporting strategies like linear decay, cosine decay, or custom schedules.

## Configuration Composition

Pix2Struct uses Gin's composition capabilities to build complete configurations from individual components. This is done through the `include` directive that allows one configuration file to import another.

Example from `models/pix2struct.gin`:

```
include 'pix2struct/configs/models/t5_1_1_flaxformer.gin'
```

Sources: [pix2struct/configs/models/pix2struct.gin:12]()

This composition allows for a highly modular approach where you can mix and match:
- Different model architectures
- Various model sizes
- Different optimizers
- Custom learning rate schedules

```mermaid
flowchart TD
    subgraph "Example Configuration Composition"
        Run["runs/train.gin"] --> |"includes"| Model["models/pix2struct.gin"]
        Run --> |"includes"| Size["sizes/base.gin"]
        Run --> |"includes"| Opt["optimizers/adafactor.gin"]
        Run --> |"includes"| Schedule["schedules/constant.gin"]
        Model --> |"includes"| Base["models/t5_1_1_flaxformer.gin"]
    end
    
    Run --> |"Creates"| CompleteConfig["Complete Training Configuration"]
    CompleteConfig --> |"Used by"| TrainingJob["Training Job"]
```

**Diagram: Configuration Composition Example**

Sources: [pix2struct/configs/models/pix2struct.gin]()

## Configuration Variables and Parameters

The configuration system uses several types of parameters:

1. **Direct values**: Simple assignments like `NUM_ENCODER_LAYERS = 2`

2. **References to other configurations** using the `@` symbol:
   ```
   MODULE = @models.ImageEncoderTextDecoder()
   ```

3. **Global variables** using the `%` symbol, which can be overridden:
   ```
   dtype = %ACTIVATION_DTYPE
   ```

4. **Factory functions** that create configured objects:
   ```
   token_embedder_factory = @embedding.Embed
   ```

## Using Configurations for Training and Inference

When training or running inference with Pix2Struct, you typically specify one or more configuration files that together define the complete configuration.

### For Training

A typical training command might look like:

```
python -m t5x.train \
  --gin_file=pix2struct/configs/runs/train.gin \
  --gin_file=pix2struct/configs/models/pix2struct.gin \
  --gin_file=pix2struct/configs/sizes/base.gin \
  --gin.MODEL_DIR=/path/to/model/dir
```

### For Inference

Similarly, inference would use a command like:

```
python -m pix2struct.example_inference \
  --gin_file=pix2struct/configs/runs/infer.gin \
  --gin_file=pix2struct/configs/models/pix2struct.gin \
  --gin_file=pix2struct/configs/sizes/base.gin \
  --gin.CHECKPOINT_PATH=/path/to/checkpoint
```

## Configuration Dependencies and Relationships

The following diagram illustrates how different configuration components depend on each other and how they relate to the model objects:

```mermaid
graph TD
    subgraph "Configuration Files"
        ModelConfig["models/pix2struct.gin"]
        SizeConfig["sizes/*.gin"]
        RunConfig["runs/*.gin"]
        OptConfig["optimizers/*.gin"]
        SchedConfig["schedules/*.gin"]
    end
    
    subgraph "Key Parameters"
        Layers["NUM_ENCODER/DECODER_LAYERS"]
        Heads["NUM_HEADS"]
        Dims["EMBED_DIM, MLP_DIM"]
        LR["LEARNING_RATE"]
        Steps["TRAIN_STEPS"]
    end
    
    subgraph "Model Components"
        ImageEncoder["models.ImageEncoder"]
        Decoder["t5_architecture.Decoder"]
        PatchEmbed["models.PatchEmbed"]
        Model["models.ImageToTextModel"]
    end
    
    SizeConfig --> Layers
    SizeConfig --> Heads
    SizeConfig --> Dims
    OptConfig --> LR
    RunConfig --> Steps
    
    Layers --> ImageEncoder
    Layers --> Decoder
    Heads --> ImageEncoder
    Heads --> Decoder
    Dims --> ImageEncoder
    Dims --> Decoder
    Dims --> PatchEmbed
    
    ImageEncoder --> Model
    Decoder --> Model
    PatchEmbed --> ImageEncoder
    
    ModelConfig --> ImageEncoder
    ModelConfig --> Decoder
    ModelConfig --> PatchEmbed
    ModelConfig --> Model
```

**Diagram: Configuration Component Relationships**

Sources: [pix2struct/configs/models/pix2struct.gin](), [pix2struct/configs/sizes/tiny.gin]()

## Summary

The Pix2Struct Configuration System provides a flexible framework for experimenting with different model architectures, sizes, and training parameters. By organizing configurations into specialized categories and leveraging Gin's composition capabilities, it enables researchers and developers to:

1. Create and test different model variants without changing code
2. Reuse common configurations across different experiments
3. Clearly document model parameters and architecture choices
4. Separate model architecture from training parameters

This design allows for rapid experimentation while maintaining reproducibility, a critical feature for research and development in machine learning.

---

