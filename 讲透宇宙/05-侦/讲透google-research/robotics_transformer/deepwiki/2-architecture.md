<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robotics_transformer · page 2 Architecture · fetched 2026-11-24 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/transformer_mixin.gin](configs/transformer_mixin.gin)

</details>



This document provides a comprehensive overview of the Robotics Transformer (RT-1) architecture, explaining how the system is structured and how its components interact to enable end-to-end robotic control. For information about the specific transformer network implementation, see [Transformer Network](#2.1), and for details on input processing, see [Input Processing](#2.2).

## System Architecture Overview

RT-1 is an end-to-end robotic control system that uses a transformer-based architecture to map visual observations and language instructions directly to robot actions. The system follows a three-stage processing pipeline before producing control commands.

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Image Input\n256×320×3"] 
        nlp["Natural Language\nInstruction"]
        state["Robot State"]
    end
    
    subgraph "RT-1 Core Components"
        imgtoken["FilmEfficientNet\nImage Tokenizer"]
        toklearn["TokenLearner"]
        transformer["TransformerNetwork"]
    end
    
    subgraph "Output"
        actions["Robot Control Actions\n- World Vector\n- Rotation Delta\n- Gripper Control\n- Base Movement"]
    end
    
    img --> imgtoken
    nlp --> transformer
    state --> transformer
    imgtoken --> toklearn
    toklearn --> transformer
    transformer --> actions
```

Sources: [README.md:11-13]()

## Core Architectural Components

### Image Tokenizer (FilmEfficientNet)

The image tokenizer serves as the visual backbone of RT-1, converting raw RGB images (256×320×3) into a sequence of visual tokens. This component implements a Film Efficient Net architecture that extracts spatial and visual features from input images, creating a token representation that captures relevant visual information for robotic control.

### Token Learner

The Token Learner module performs a critical compression function, reducing the number of visual tokens produced by the image tokenizer while preserving essential information. This compression significantly improves computational efficiency by reducing the input sequence length for the transformer network.

### Transformer Network

The transformer network forms the core decision-making component of RT-1. It processes the compressed visual tokens alongside language instructions and robot state information using self-attention mechanisms. The network is configured according to parameters defined in the configuration files and outputs control actions for the robot.

```mermaid
flowchart TD
    subgraph "TransformerNetwork Implementation"
        embed["Token Embedding Layer\ntoken_embedding_size=512"]
        layers["8 Transformer Layers\nlayer_size=128"]
        attention["Multi-Head Attention\nnum_heads=8"]
        ff["Feed Forward Network\nfeed_forward_size=512"]
        output["Output Layer\nAction Prediction"]
    end
    
    input["Inputs:\n- Compressed Image Tokens\n- Language Instruction\n- Robot State"]
    actions["Outputs:\n- World Vector\n- Rotation Delta\n- Gripper Control\n- Base Movement"]
    
    input --> embed
    embed --> layers
    layers --> output
    output --> actions
    
    layers --> attention
    attention --> ff
    ff --> layers
```

Sources: [configs/transformer_mixin.gin:10-22]()

## Network Configuration

The transformer network is highly configurable, with parameters defined in configuration files. The default configuration in `transformer_mixin.gin` includes:

| Parameter | Value | Description |
|-----------|-------|-------------|
| num_layers | 8 | Number of transformer layers |
| layer_size | 128 | Size of each layer |
| num_heads | 8 | Number of attention heads |
| feed_forward_size | 512 | Size of feed-forward networks |
| dropout_rate | 0.1 | Dropout rate for regularization |
| vocab_size | 256 | Size of the token vocabulary |
| token_embedding_size | 512 | Size of token embeddings |
| time_sequence_length | 6 | Length of time sequences |
| use_token_learner | True | Whether to use token learner for compression |

Sources: [configs/transformer_mixin.gin:10-22]()

## Data Flow

The RT-1 system processes information through a well-defined data flow path, from input observations to output actions:

```mermaid
flowchart LR
    subgraph "Observation Space"
        image["Image\n256×320×3"]
        language["Natural Language\nInstruction"]
        robot_state["Robot State\n- Position\n- Orientation\n- Gripper State"]
    end
    
    subgraph "Processing Pipeline"
        tokenization["Image Tokenization\nFilmEfficientNet"]
        compression["Token Compression\nTokenLearner"]
        attention["Attention Processing\nTransformerNetwork"]
        prediction["Action Prediction"]
    end
    
    subgraph "Action Space"
        world_vector["World Vector\n3D coordinates"]
        rotation["Rotation Delta\nAngular changes"]
        gripper["Gripper Control\nOpen/close commands"]
        base["Base Movement\nTranslation + rotation"]
    end
    
    image --> tokenization
    tokenization --> compression
    compression --> attention
    language --> attention
    robot_state --> attention
    
    attention --> prediction
    prediction --> world_vector
    prediction --> rotation
    prediction --> gripper
    prediction --> base
```

Sources: [README.md:11-14]()

## Pre-trained Model Variants

RT-1 offers three pre-trained checkpoint variants, each suited for different application scenarios:

```mermaid
flowchart TD
    rt1["TransformerNetwork\nRT-1 Architecture"]
    
    rt1 --> main["rt1main\nCheckpoint"]
    rt1 --> multirobot["rt1multirobot\nCheckpoint"]
    rt1 --> simreal["rt1simreal\nCheckpoint"]
    
    main --> tasks["Trained on 700 Tasks\nGeneral-purpose model"]
    multirobot --> joint["Joint Training\nEDR + Kuka robots"]
    simreal --> bridge["Sim-to-Real Bridge\nSim + Real data"]
```

The variants demonstrate different capabilities:

1. **rt1main**: The most general-purpose model, trained on 700 different tasks
2. **rt1multirobot**: Shows cross-platform capabilities through joint training on different robot platforms
3. **rt1simreal**: Bridges the simulation-to-reality gap with joint training on simulated and real-world data

Sources: [README.md:38-41]()

## Optimizers and Training

The RT-1 system uses the Adam optimizer with a learning rate of 0.0001 for training the actor network. The system is designed to learn over sequences of length 6, allowing it to incorporate temporal information when making decisions.

```mermaid
flowchart LR
    data["Training Data\n- Images\n- Instructions\n- Robot States\n- Actions"]
    network["TransformerNetwork\nRT-1 Model"]
    optimizer["Adam Optimizer\nLearning Rate: 0.0001"]
    loss["Action Prediction Loss"]
    
    data --> network
    network --> loss
    loss --> optimizer
    optimizer --> network
```

Sources: [configs/transformer_mixin.gin:6-24]()

## Implementation Framework

RT-1 is implemented using TensorFlow, with the trained models stored as TensorFlow SavedModel files. The models can be loaded and used for inference according to the TensorFlow SavedModel API.

For information about using the pre-trained models, see [Pre-trained Models](#3). For detailed input/output specifications, see [Input/Output Specification](#4.2).

Sources: [README.md:37-43]()

---

