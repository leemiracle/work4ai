<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robotics_transformer · page 6 Technical Reference · fetched 2026-11-24 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/transformer_mixin.gin](configs/transformer_mixin.gin)

</details>



This document provides detailed technical specifications and reference information for the Robotics Transformer (RT-1) system. It covers internal architecture components, configuration parameters, and implementation details intended for developers who need to understand or modify the system at a deeper level. For usage guidelines and deployment information, see [Model Usage](#4).

## System Architecture and Code Mapping

The following diagram maps high-level RT-1 components to specific code implementations:

```mermaid
flowchart TD
    subgraph "RT-1 Core Components"
        transformer["TransformerNetwork<br>Main Model Implementation"]
        imgtoken["Film Efficient Net<br>Image Tokenizer Backbone"]
        toklearn["Token Learner<br>Token Compression Module"]
    end
    
    subgraph "Configuration"
        gin["transformer_mixin.gin<br>Parameter Configuration"]
    end
    
    subgraph "Tokenization"
        action_tok["action_tokenizer<br>Action Processing"]
        image_tok["image_tokenizer<br>Visual Processing"]
    end
    
    subgraph "Model Checkpoints"
        rt1main["trained_checkpoints/rt1main<br>700 Tasks Model"]
        rt1multi["trained_checkpoints/rt1multirobot<br>Multi-robot Model"]
        rt1sim["trained_checkpoints/rt1simreal<br>Sim-Real Model"]
    end
    
    gin --> transformer
    imgtoken --> transformer
    toklearn --> transformer
    action_tok --> transformer
    image_tok --> transformer
    transformer --- rt1main
    transformer --- rt1multi
    transformer --- rt1sim
```

Sources: [README.md:9-14](), [transformer_mixin.gin:10-21]()

## Transformer Network Specifications

The `TransformerNetwork` class forms the core of RT-1, implementing a transformer architecture with the following technical specifications:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_layers` | 8 | Number of transformer layers |
| `layer_size` | 128 | Size of each transformer layer |
| `num_heads` | 8 | Number of attention heads |
| `feed_forward_size` | 512 | Size of feed-forward network |
| `dropout_rate` | 0.1 | Dropout rate for regularization |
| `vocab_size` | 256 | Token vocabulary size |
| `token_embedding_size` | 512 | Embedding dimension for tokens |
| `time_sequence_length` | 6 | Temporal sequence length |
| `use_token_learner` | True | Whether to use token learner module |

The transformer architecture uses the Adam optimizer with a default learning rate of 0.0001 as defined in the configuration.

Sources: [transformer_mixin.gin:10-21](), [transformer_mixin.gin:23-27]()

## Data Flow and Processing Pipeline

The following diagram illustrates the technical data flow through RT-1's components:

```mermaid
flowchart TD
    subgraph "Input Processing"
        img["Image Input (256×320×3)"]
        nlp["Language Instruction"]
        state["Robot State"]
        
        img --> img_proc["image_tokenizer.FilmEfficientNet"]
        img_proc --> tok_learn["TokenLearner"]
        tok_learn --> tokens["Compressed Tokens"]
        nlp --> nlp_embed["Language Embedding"]
        state --> state_process["State Processing"]
    end
    
    subgraph "TransformerNetwork Processing"
        embed["Token Embedding Layer"]
        attn["Multi-Head Attention (num_heads=8)"]
        ff["Feed Forward (feed_forward_size=512)"]
        
        tokens --> embed
        nlp_embed --> embed
        state_process --> embed
        embed --> attn
        attn --> ff
        ff --> output["Output Layer"]
    end
    
    subgraph "Action Generation"
        output --> world_vector["World Vector (xyz)"]
        output --> rotation["Rotation Delta"]
        output --> gripper["Gripper Control"]
        output --> base_movement["Base Movement"]
    end
    
    subgraph "Internal State"
        img_history["Image History Buffer (time_sequence_length=6)"]
        action_history["Action Token History"]
        step_counter["Step Counter"]
        
        img_history --> img_proc
        action_history --> embed
    end
```

Sources: [README.md:11-13](), [transformer_mixin.gin:10-21]()

## Model State Representation

RT-1 maintains internal state during operation, which includes:

1. **Image History Buffer**: Maintains the last 6 images (configurable via `time_sequence_length`)
2. **Action Token History**: Previous actions represented as tokens
3. **Step Counter**: Tracks the current step in the sequence
4. **Timing Variables**: Information about temporal aspects of operation

For more detailed information about model state, see [Model State Specification](#6.1).

## Configuration System

RT-1 uses [Gin](https://github.com/google/gin-config) for configuration management. Key configuration files:

```mermaid
flowchart LR
    configs["configs/"]
    configs --> transformer_mixin["transformer_mixin.gin<br>Core Transformer Parameters"]
    
    subgraph "Key Configuration Groups"
        network_params["Network Parameters<br>- num_layers<br>- layer_size<br>- num_heads"]
        training_params["Training Parameters<br>- LEARNING_RATE_ACTOR<br>- optimizer settings"]
        tokenizer_params["Tokenizer Parameters<br>- CROP_SIZE<br>- ACTION_ORDER"]
    end
    
    transformer_mixin --> network_params
    transformer_mixin --> training_params
    transformer_mixin --> tokenizer_params
```

Configuration parameters can be modified in the gin files to adjust model architecture, training behavior, and tokenization. For detailed configuration options, see [Configuration Options](#6.2).

Sources: [transformer_mixin.gin:1-27]()

## Checkpoint System

The repository includes three pre-trained SavedModel checkpoints:

1. **rt1main**: Trained on 700 tasks - general purpose model
   - Location: `trained_checkpoints/rt1main`
   
2. **rt1multirobot**: Cross-platform model trained on EDR and Kuka data
   - Location: `trained_checkpoints/rt1multirobot`
   
3. **rt1simreal**: Trained jointly on simulation and real data
   - Location: `trained_checkpoints/rt1simreal`

These checkpoints are TensorFlow SavedModel files that can be loaded using standard TensorFlow methods. For information on managing these large files, see [File Management](#6.3).

Sources: [README.md:37-43]()

## Technical Components and Dependencies

```mermaid
flowchart TD
    subgraph "Core RT-1 Components"
        transformer["transformer_network.TransformerNetwork"]
        image_tok["tokenizers.image_tokenizer"]
        action_tok["tokenizers.action_tokenizer"]
    end
    
    subgraph "External Dependencies"
        tf["TensorFlow"]
        bazel["Bazel Build System"]
        gin["Gin Configuration"]
    end
    
    tf --> transformer
    tf --> image_tok
    tf --> action_tok
    gin --> transformer
    bazel --> build["Build System"]
    
    build --> tests["Test Execution<br>bazel test ..."]
```

RT-1 relies on TensorFlow for model implementation and inference, Bazel for building and testing, and Gin for configuration management.

Sources: [README.md:26-35](), [transformer_mixin.gin:1-4]()

## System Requirements and Compatibility

The RT-1 implementation has the following technical requirements:

- Python environment with dependencies specified in `requirements.txt`
- TensorFlow for model execution
- Bazel build system for running tests

For detailed installation instructions and system requirements, see [System Requirements](#1.2).

Sources: [README.md:18-24]()

## Technical Testing Framework

The repository includes testing utilities that can be executed using Bazel:

```bash
bazel test ...
```

A specific test for the action tokenizer can be run with:

```bash
python -m robotics_transformer.tokenizers.action_tokenizer.test
```

These tests verify the correct operation of the RT-1 components and can be used to validate custom modifications.

Sources: [README.md:21-35]()

---

