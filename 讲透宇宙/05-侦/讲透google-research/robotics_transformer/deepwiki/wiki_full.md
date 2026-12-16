# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Robotics Transformer (RT-1) system, a framework for end-to-end robotic control that maps visual and natural language inputs directly to robot actions. RT-1 represents a significant advancement in robot learning systems by utilizing transformer architecture to process multimodal inputs for robotic control tasks.

For detailed information about specific components, please refer to [Key Components](#1.1) and [Architecture](#2). For installation and system requirements, see [System Requirements](#1.2).

## System Architecture

**System Flow Diagram: RT-1 End-to-End Processing Pipeline**

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Image Input\n256×320×3"] 
        nlp["Natural Language\nInstruction"]
        state["Robot State"]
    end
    
    subgraph "RT-1 Core Components"
        imgtoken["FilmEfficientNet\nImage Tokenizer"]
        toklearn["TokenLearner\nModule"]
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

Sources: [README.md:6-7](), [README.md:11-13]()

The RT-1 system follows a processing pipeline where image inputs (256×320×3 resolution) are first processed through an image tokenizer based on FilmEfficientNet, then compressed via a TokenLearner module. These compressed visual tokens, along with natural language instructions and robot state information, are fed to a transformer network that generates control actions for the robot.

## Core Components

RT-1 consists of three primary components that work together to enable end-to-end robotic control:

1. **Film Efficient Net Image Tokenizer**: Processes visual inputs and converts them into token representations
2. **Token Learner**: Compresses the image tokens to reduce computational complexity while preserving essential information
3. **Transformer Network**: Processes the compressed tokens along with language instructions and robot state to generate robot control actions

**Component Interaction Diagram: RT-1 Code Entity Relationships**

```mermaid
flowchart TD
    subgraph "Input Processing"
        img_input["Image Input"]
        lang_input["Language Instruction"]
        rob_state["Robot State\n- Base Pose\n- Gripper State\n- Orientation\n- Workspace Bounds"]
    end
    
    subgraph "Tokenizer Components"
        film_net["FilmEfficientNet"]
        token_proc["ImageTokenizer"]
    end
    
    subgraph "Token Processing"
        compress["TokenLearner"]
        token_out["CompressedTokens"]
    end
    
    subgraph "TransformerNetwork"
        embed["TokenEmbeddingLayer"]
        attn["MultiHeadAttention"]
        ff["FeedForwardLayers"]
        out["OutputLayer"]
    end
    
    subgraph "ActionGeneration"
        world_vec["WorldVector\n3D position"]
        rot_delta["RotationDelta\n3D rotation"]
        grip_ctrl["GripperControl\n1D command"]
        base_move["BaseMovement\n2D vector + rotation"]
    end
    
    img_input --> film_net
    film_net --> token_proc
    token_proc --> compress
    compress --> token_out
    token_out --> embed
    lang_input --> embed
    rob_state --> embed
    embed --> attn
    attn --> ff
    ff --> out
    out --> world_vec
    out --> rot_delta
    out --> grip_ctrl
    out --> base_move
```

Sources: [README.md:11-13]()

## Pre-trained Models

The repository includes three pre-trained checkpoint models, each designed for specific use cases:

| Model | Description | Location | Use Case |
|-------|-------------|----------|----------|
| `rt1main` | Trained on 700 tasks | trained_checkpoints/rt1main | General-purpose robotic control |
| `rt1multirobot` | Jointly trained on EDR and Kuka data | trained_checkpoints/rt1multirobot | Cross-platform robotic applications |
| `rt1simreal` | Jointly trained on simulation and real data | trained_checkpoints/rt1simreal | Bridging sim-to-real gap |

Sources: [README.md:37-41](), [README.md:43]()

## Installation and Usage

### Installation

To install and set up the Robotics Transformer system:

```bash
git clone https://github.com/google-research/robotics_transformer.git
pip install -r robotics_transformer/requirements.txt
python -m robotics_transformer.tokenizers.action_tokenizer.test
```

### Running Tests

Verify the installation by running the Bazel tests:

```bash
git clone https://github.com/google_research/robotics_transformer.git
cd robotics_transformer
bazel test ...
```

Sources: [README.md:16-35]()

**Model Usage Diagram: RT-1 Checkpoint Loading and Inference Flow**

```mermaid
flowchart LR
    subgraph "CheckpointSelection"
        rt1main["rt1main\n700 Tasks"]
        rt1multirobot["rt1multirobot\nEDR & Kuka"]
        rt1simreal["rt1simreal\nSim & Real"]
    end
    
    subgraph "ModelLoading"
        tf_load["TensorFlow SavedModel\nLoading API"]
    end
    
    subgraph "InferenceProcess"
        policy["RT1Policy"]
        actions["RobotActions"]
    end
    
    rt1main --> tf_load
    rt1multirobot --> tf_load
    rt1simreal --> tf_load
    tf_load --> policy
    policy --> actions
```

Sources: [README.md:37-43]()

## Related Documentation

For more detailed information about specific aspects of the Robotics Transformer system, please refer to the following pages:

- [Key Components](#1.1) - Detailed description of RT-1's main components
- [System Requirements](#1.2) - Installation requirements and dependencies
- [Architecture](#2) - In-depth explanation of the RT-1 architecture
- [Transformer Network](#2.1) - Details about the transformer implementation
- [Input Processing](#2.2) - How image and language inputs are processed
- [Action Generation](#2.3) - How the model generates robot control actions
- [Pre-trained Models](#3) - Information about available checkpoint models
- [Model Usage](#4) - Guide for using RT-1 models for inference

Sources: [README.md:1-14]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_checkpoints/rt1main/ckpt-424760.index](trained_checkpoints/rt1main/ckpt-424760.index)

</details>



This document outlines the primary components of the Robotics Transformer (RT-1) system - an end-to-end robotic control architecture that processes visual inputs and language instructions to generate robot actions. For information on system requirements and installation, see [System Requirements](#1.2), and for detailed architecture information, see [Architecture](#2).

## System Overview

RT-1 consists of three core components that work together to transform sensory inputs into robotic control signals:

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
    imgtoken --> toklearn
    toklearn --> transformer
    nlp --> transformer
    state --> transformer
    transformer --> actions
```

Sources: [README.md:11-14]()

## Image Tokenizer: FilmEfficientNet

The image tokenizer processes visual input and converts it into tokens that can be consumed by the transformer model. RT-1 uses a custom FilmEfficientNet architecture for this purpose.

```mermaid
flowchart LR
    input["Image Input\n256×320×3"]
    backbone["EfficientNet\nBackbone"]
    film["FiLM Layer\nFeature Conditioning"]
    output["Image Tokens"]
    
    input --> backbone
    backbone --> film
    film --> output
```

The FilmEfficientNet has two key components:
1. **EfficientNet Backbone**: Extracts visual features from the input image
2. **FiLM Conditioning**: Applies Feature-wise Linear Modulation to condition the visual features

Sources: [README.md:11]()

## Token Learner

The Token Learner component compresses the image tokens to make the transformer processing more efficient. It performs a form of attention-based compression of the visual tokens.

```mermaid
flowchart LR
    input["Image Tokens from\nFilmEfficientNet"]
    conv["TokenLearner_conv1x1"]
    attn["TokenLearner_spatial_attention"]
    norm["TokenLearner_layernorm"]
    mlp["TokenLearner_mlp"]
    output["Compressed Tokens"]
    
    input --> conv
    conv --> attn
    attn --> norm
    norm --> mlp
    mlp --> output
```

The Token Learner operates through:
1. **1×1 Convolutions**: Projects tokens into a different feature space
2. **Spatial Attention**: Identifies the most relevant spatial features
3. **Layer Normalization**: Normalizes the attended features
4. **MLP Layers**: Further processes the features into compressed tokens

Sources: [README.md:12]()

## Transformer Network

The Transformer Network is the core component responsible for processing the input tokens to generate robot control actions.

```mermaid
flowchart TD
    inputs["Combined Input Tokens"]
    embed["Token Embedding Layer"]
    
    subgraph "TransformerNetwork Layers"
        mha1["Multi-Head Attention\nnum_heads configurable"]
        ff1["Feed Forward Layer 1"]
        mha2["Multi-Head Attention"]
        ff2["Feed Forward Layer 2"]
        mhan["..."]
        ffn["Feed Forward Layer N"]
    end
    
    output["Output Layer"]
    actions["Action Tokens"]
    
    inputs --> embed
    embed --> mha1
    mha1 --> ff1
    ff1 --> mha2
    mha2 --> ff2
    ff2 --> mhan
    mhan --> ffn
    ffn --> output
    output --> actions
```

Key configurations for the transformer:
- Number of transformer layers (`num_layers`)
- Size of each layer (`layer_size`)
- Number of attention heads (`num_heads`)
- Dropout rate for regularization (`dropout_rate`)
- Vocabulary size for tokenization (`vocab_size`)
- Sequence length (`time_sequence_length`)

Sources: [README.md:13]()

## Policy State Information

The RT-1 policy maintains an internal state to track its operations:

```mermaid
flowchart TD
    subgraph "RT-1 Policy State"
        action_tokens["Action Tokens\n6×11×1×1"]
        image_history["Image History\n6×256×320×3"]
        step_counter["Step Counter"]
        time_var["Time Variable"]
    end
    
    policy["RT-1 Policy"]
    
    action_tokens --> policy
    image_history --> policy
    step_counter --> policy
    time_var --> policy
```

The policy state components include:
- **Action Tokens**: Represent current and historical actions
- **Image History**: Buffer of recent camera frames
- **Step Counter**: Tracks progress in the current task
- **Time Variable**: Enables temporal reasoning

Sources: [README.md:11-14]()

## Input/Output Specification

The RT-1 model has specific input and output interfaces for controlling robots:

```mermaid
flowchart LR
    subgraph "Observation Space"
        image["Image\n256×320×3"]
        language["Natural Language\nInstruction"]
        robot_state["Robot State\n- Base Pose\n- Gripper State\n- Orientation\n- Workspace Bounds"]
    end
    
    model["RT-1 TransformerNetwork"]
    
    subgraph "Action Space"
        world_vector["World Vector\n3D, range: [-1,1]"]
        rotation["Rotation Delta\n3D, range: [-π/2,π/2]"]
        gripper["Gripper Control\n1D, range: [-1,1]"]
        base["Base Movement\n2D vector + rotation"]
        terminate["Episode Termination"]
    end
    
    image --> model
    language --> model
    robot_state --> model
    
    model --> world_vector
    model --> rotation
    model --> gripper
    model --> base
    model --> terminate
```

Sources: [README.md:13-14]()

## Pre-trained Model Variants

RT-1 includes three pre-trained model variants with different capabilities:

| Checkpoint | Description | Training Data |
|------------|-------------|---------------|
| `rt1main` | General-purpose model | Trained on 700 tasks |
| `rt1multirobot` | Cross-platform model | Jointly trained on EDR and Kuka robot data |
| `rt1simreal` | Sim-to-real transfer model | Jointly trained on simulation and real-world data |

All models are provided as TensorFlow SavedModel files that can be loaded using standard TensorFlow APIs.

Sources: [README.md:37-43]()

For detailed usage instructions of these pre-trained models, see [Pre-trained Models](#3) and [Model Usage](#4).

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [__init__.py](__init__.py)

</details>



This document outlines the hardware, software, and installation requirements for the Robotics Transformer (RT-1) system. For information about RT-1's components and architecture, see [Key Components](#1.1) and [Architecture](#2).

## Hardware Requirements

RT-1 is a transformer-based model for robotic control that processes image inputs and language instructions. Based on the architecture, the following hardware is recommended:

```mermaid
flowchart TD
    subgraph "Minimum_Hardware_Requirements"
        cpu["CPU: Multi-core processor"]
        ram["RAM: 16GB minimum"]
        gpu["GPU: CUDA-compatible<br>For transformer inference"]
        storage["Storage: 10GB+<br>For codebase and models"]
    end
    
    subgraph "Robot_Hardware"
        robot["Compatible Robot Platform"]
        camera["Camera System<br>For visual input (256×320×3)"]
        controller["Control Interface<br>For executing actions"]
    end
```

Sources: README.md

## Software Dependencies

The RT-1 codebase has the following software requirements:

```mermaid
flowchart LR
    subgraph "Software_Environment"
        python["Python"]
        deps["Dependencies"]
        bazel["Bazel Build System"]
        tf["TensorFlow<br>For SavedModel support"]
    end
    
    python --> deps
    deps --> bazel
    deps --> tf
    deps --> other["Other dependencies<br>Listed in requirements.txt"]
```

Sources: [README.md:19-35]()

## Installation Process

### Basic Installation

Follow these steps to install RT-1:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/google-research/robotics_transformer.git
   ```

2. **Install dependencies**:
   ```bash
   pip install -r robotics_transformer/requirements.txt
   ```

3. **Verify installation**:
   ```bash
   python -m robotics_transformer.tokenizers.action_tokenizer.test
   ```

Sources: [README.md:19-24]()

### Comprehensive Verification

To thoroughly verify the installation:

```bash
git clone https://github.com/google_research/robotics_transformer.git
cd robotics_transformer
bazel test ...
```

This runs all tests in the repository to ensure proper functionality.

Sources: [README.md:27-35]()

## Pre-trained Model Access

RT-1 provides three pre-trained model variants:

| Model | Description | Location | Purpose |
|-------|-------------|----------|---------|
| rt1main | Trained on 700 tasks | trained_checkpoints/rt1main | General-purpose model |
| rt1multirobot | Jointly trained on EDR and Kuka data | trained_checkpoints/rt1multirobot | Cross-platform capabilities |
| rt1simreal | Jointly trained on sim and real data | trained_checkpoints/rt1simreal | Sim-to-real transfer |

These are provided as TensorFlow SavedModel files and can be loaded using the TensorFlow SavedModel API.

Sources: [README.md:37-43]()

## System Architecture Requirements

The RT-1 system integrates several components, each with specific requirements:

```mermaid
flowchart TD
    subgraph "RT-1_System_Components"
        backbone["FilmEfficientNet<br>Image tokenizer backbone"]
        token_learner["TokenLearner<br>Token compression"]
        transformer["Transformer<br>End-to-end control"]
        testing["TestingUtilities<br>Verification tools"]
    end
    
    input["System Inputs<br>- Images (256×320×3)<br>- Language instructions<br>- Robot state"] --> backbone
    backbone --> token_learner
    token_learner --> transformer
    transformer --> output["Control Actions<br>- World vectors<br>- Rotation deltas<br>- Gripper control<br>- Base movement"]
```

Each component operates in sequence to process inputs and generate robot control actions.

Sources: [README.md:9-14]()

## Compatibility Considerations

- RT-1 is a research codebase, not an officially supported product
- Compatibility with specific robot platforms may require additional integration
- The system is designed to work with standard deep learning environments

Sources: [README.md:3]()

## License Information

RT-1 is licensed under the Apache license, which governs usage and modification rights.

Sources: [README.md:51-54]()

## Next Steps

After installing RT-1:
- For system architecture details, see [Architecture](#2)
- For pre-trained model information, see [Pre-trained Models](#3)
- For usage instructions, see [Model Usage](#4)
- For integration specifications, see [Input/Output Specification](#4.2)

---

# Page: Architecture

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

# Page: Transformer Network

# Transformer Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/transformer_mixin.gin](configs/transformer_mixin.gin)
- [trained_checkpoints/rt1main/ckpt-424760.index](trained_checkpoints/rt1main/ckpt-424760.index)

</details>



The Transformer Network is a core component of the Robotics Transformer (RT-1) system that processes tokenized images, natural language instructions, and robot state information to generate robot control actions. This page documents the architecture, configuration, and implementation details of the transformer network used in RT-1. For information about how inputs are processed before reaching the transformer, see [Input Processing](#2.2).

## Architecture Overview

The Transformer Network follows a standard transformer architecture with customizations for robotic control. It consists of an embedding layer, multiple transformer layers, and an output layer that produces robot action tokens.

### Input-Output Flow Diagram

```mermaid
flowchart LR
    img["Image Tokens"] --> transformer["TransformerNetwork"]
    lang["Language Instruction"] --> transformer
    state["Robot State"] --> transformer
    transformer --> actions["Robot Control Actions"]
```

Sources: [configs/transformer_mixin.gin:10-21]()

### Internal Architecture Diagram

```mermaid
flowchart TD
    input["Input Tokens"] --> embed["Token Embedding Layer"]
    embed --> layer1["Transformer Layer 1"]
    layer1 --> layer2["Transformer Layer 2"]
    layer2 --> dots["..."]
    dots --> layer8["Transformer Layer 8"]
    layer8 --> output["Output Layer"]
    output --> actions["Robot Actions:
                       - World Vector
                       - Rotation Delta
                       - Gripper Control
                       - Base Movement"]
```

Sources: [configs/transformer_mixin.gin:10-21]()

## Configuration Parameters

The Transformer Network is highly configurable through parameters defined in the gin configuration files. The default configuration includes:

| Parameter | Value | Description |
|-----------|-------|-------------|
| num_layers | 8 | Number of transformer layers |
| layer_size | 128 | Size of each transformer layer |
| num_heads | 8 | Number of attention heads |
| feed_forward_size | 512 | Size of feed-forward network |
| dropout_rate | 0.1 | Dropout rate for regularization |
| vocab_size | 256 | Size of token vocabulary |
| token_embedding_size | 512 | Dimension of token embeddings |
| time_sequence_length | 6 | Length of time sequence to process |
| crop_size | Variable | Size of image crop |
| action_order | Variable | Order of action tokens |
| use_token_learner | True | Whether to use token learner |

```mermaid
flowchart LR
    p1["num_layers: 8"] --> transformer["TransformerNetwork"]
    p2["layer_size: 128"] --> transformer
    p3["num_heads: 8"] --> transformer
    p4["feed_forward_size: 512"] --> transformer
    p5["dropout_rate: 0.1"] --> transformer
    p6["vocab_size: 256"] --> transformer
    p7["token_embedding_size: 512"] --> transformer
    p8["time_sequence_length: 6"] --> transformer
```

Sources: [configs/transformer_mixin.gin:10-21]()

## Transformer Layer Structure

Each transformer layer in the network follows the standard transformer architecture with multi-head attention and feed-forward networks.

```mermaid
flowchart TD
    input["Layer Input"] --> attention["Multi-Head Attention (8 heads)"]
    attention --> add1["Add & Normalize"]
    add1 --> ff["Feed Forward Network (512 units)"]
    ff --> add2["Add & Normalize"]
    add2 --> output["Layer Output"]
```

Sources: [configs/transformer_mixin.gin:10-21]()

## Code Structure

The Transformer Network is implemented in the `transformer_network.py` file within the robotics_transformer module.

```mermaid
flowchart TD
    file["robotics_transformer/transformer_network.py"] --> class["TransformerNetwork class"]
    class --> method1["__call__ method: Processes inputs and generates actions"]
    class --> method2["get_initial_state method: Initializes transformer state"]
    class --> property["action_specs property: Defines action specifications"]
```

Sources: [configs/transformer_mixin.gin:2]()

## Learning Configuration

The Transformer Network is trained using the Adam optimizer with a learning rate of 0.0001.

```python
LEARNING_RATE_ACTOR = 0.0001
ACTOR_NETWORK = @transformer_network.TransformerNetwork
ACTOR_OPTIMIZER = @actor_optimizer/tf.keras.optimizers.Adam()
```

Sources: [configs/transformer_mixin.gin:6](), [configs/transformer_mixin.gin:23-27]()

## Integration with RT-1 System

The Transformer Network is one of three main components in the RT-1 architecture:

1. Image Tokenizer: Processes visual inputs using a Film Efficient Net
2. Token Learner: Compresses the image tokens 
3. Transformer Network: Processes tokens, language, and state to generate actions

```mermaid
flowchart LR
    subgraph "RT-1 Architecture"
        img["Image Input"] --> imgtoken["Image Tokenizer 
                                       Film Efficient Net"]
        imgtoken --> toklearn["Token Learner"]
        toklearn --> transformer["Transformer Network"]
        
        nlp["Natural Language Instruction"] --> transformer
        state["Robot State"] --> transformer
        
        transformer --> actions["Robot Control Actions"]
    end
```

Sources: [configs/transformer_mixin.gin:21]()

## Policy State

The Transformer Network maintains a policy state that includes:

- Action tokens (6×11×1×1)
- Image history (6×256×320×3)
- Step counter
- Time variable

This state is initialized using the `get_initial_state` method and updated with each call to the transformer.

Sources: [trained_checkpoints/rt1main/ckpt-424760.index:47-71]()

## Performance Considerations

The Transformer Network is designed to be efficient for real-time robotic control:

- Token Learner compresses image tokens to reduce computational requirements
- 8 transformer layers provide a balance between model capacity and efficiency
- Dropout (0.1) is used to prevent overfitting

Sources: [configs/transformer_mixin.gin:10-21]()

---

# Page: Input Processing

# Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_checkpoints/rt1main/policy_specs.pbtxt](trained_checkpoints/rt1main/policy_specs.pbtxt)

</details>



This document details how the Robotics Transformer (RT-1) system processes and tokenizes various input modalities before they are fed into the transformer network. It covers the processing of image data, natural language instructions, and robot state information. For information about how these processed inputs are used to generate robot actions, see [Action Generation](#2.3).

## Input Types Overview

RT-1 processes three primary input types:

1. **Image Input**: RGB images of size 256×320×3 pixels
2. **Natural Language Instructions**: Text commands describing the desired task
3. **Robot State Information**: Current physical state of the robot, including pose, gripper state, and workspace constraints

These inputs are processed through different pathways before being combined in the transformer network.

```mermaid
flowchart TD
    subgraph "Input Processing System"
        subgraph "Raw Inputs"
            img["Image Input
            (256×320×3)"]
            nlp["Natural Language
            Instruction"]
            state["Robot State"]
        end
        
        subgraph "Processing Components"
            imgtoken["Image Tokenizer
            (Film EfficientNet)"]
            toklearn["Token Learner"]
            nlpembed["Language
            Embedding"]
            stateproc["State
            Encoding"]
        end
        
        subgraph "Transformer Input"
            transformer["Transformer
            Network Input Layer"]
        end
        
        img --> imgtoken
        imgtoken --> toklearn
        toklearn --> transformer
        
        nlp --> nlpembed
        nlpembed --> transformer
        
        state --> stateproc
        stateproc --> transformer
    end
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:78-97](), [trained_checkpoints/rt1main/policy_specs.pbtxt:98-121](), [README.md:11-13]()

## Image Input Processing

Images serve as the primary sensory input for the RT-1 system. They are processed through a specialized pipeline to convert raw pixels into meaningful tokens that can be understood by the transformer network.

### Image Specifications and History

- **Input Dimensions**: 256×320×3 (height × width × channels)
- **Data Type**: 8-bit unsigned integers (uint8)
- **Image History**: RT-1 maintains a history of 6 frames in its policy state

The image history allows the model to reason about temporal changes and motion, providing context for the current action.

```mermaid
flowchart LR
    subgraph "Image Processing Pipeline"
        raw["Raw Image
        (256×320×3 uint8)"]
        
        subgraph "Image Tokenizer (Film EfficientNet)"
            backbone["EfficientNet
            Backbone"]
            film["Feature-wise
            Linear Modulation (FiLM)"]
        end
        
        subgraph "Token Learner"
            attn["Attention-based
            Token Selection"]
            comp["Token
            Compression"]
        end
        
        tokens["Compressed Image
        Tokens"]
        
        raw --> backbone
        backbone --> film
        film --> attn
        attn --> comp
        comp --> tokens
    end
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:78-97](), [trained_checkpoints/rt1main/policy_specs.pbtxt:525-544](), [README.md:11]()

### Film EfficientNet

The image tokenizer uses a Film EfficientNet architecture, which consists of:

1. An EfficientNet backbone that extracts hierarchical features from the input image
2. Feature-wise Linear Modulation (FiLM) layers that condition the network on additional context

This architecture efficiently extracts visual features while allowing for conditional processing based on task requirements.

### Token Learner

The Token Learner component compresses the large number of visual tokens produced by the Film EfficientNet into a more manageable set:

1. It uses attention mechanisms to identify the most relevant visual features
2. It selectively compresses these features, reducing the computational load on the transformer
3. The compressed tokens maintain the essential visual information while being more efficient to process

Sources: [README.md:12](), [trained_checkpoints/rt1main/policy_specs.pbtxt:78-97]()

## Natural Language Processing

RT-1 accepts natural language instructions that specify the task to be performed. These instructions are processed in two forms:

1. **Raw Text Instructions**: String data representing the command
2. **Embedded Representations**: 512-dimensional float vectors that encode the semantic meaning

```mermaid
flowchart TD
    subgraph "Natural Language Processing"
        raw["Raw Language
        Instruction (String)"]
        embed["Language Embedding
        (512-dim vector)"]
        
        transformer["Transformer
        Input Layer"]
        
        raw --> |"Text Encoding"| embed
        embed --> transformer
    end
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:98-121]()

### Language Embeddings

The natural language instruction is converted into a 512-dimensional embedding vector that captures the semantic meaning of the command. This embedding serves two purposes:

1. It provides a compact representation of the task instruction
2. It enables the model to understand variations in phrasing for the same command

The embedding process converts variable-length text instructions into fixed-size vectors that can be directly processed by the transformer network.

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:98-110]()

## Robot State Processing

The robot state provides critical information about the current physical configuration of the robot, which influences how actions should be executed.

### Key State Components

| State Variable | Dimensions | Description |
|----------------|------------|-------------|
| base_pose_tool_reached | 7 | Position and orientation of the robot's base and tool |
| gripper_closed | 1 | Current state of the gripper (closed or open) |
| gripper_closedness_commanded | 1 | Last commanded gripper state |
| orientation_start | 4 | Current orientation in camera space |
| workspace_bounds | 3×3 | Physical limits of the robot's workspace |
| vector_to_go | 3 | Desired movement vector |
| rotation_delta_to_go | 3 | Desired rotation |

```mermaid
flowchart LR
    subgraph "Robot State Processing"
        pose["base_pose_tool_reached
        (7-dim)"]
        gripper["gripper_closed &
        gripper_closedness_commanded
        (1-dim each)"]
        orient["orientation_start,
        orientation_box &
        robot_orientation_positions_box"]
        bounds["workspace_bounds
        (3×3)"]
        vectors["vector_to_go &
        rotation_delta_to_go"]
        
        encoder["State
        Encoder"]
        
        transformer["Transformer
        Input Layer"]
        
        pose --> encoder
        gripper --> encoder
        orient --> encoder
        bounds --> encoder
        vectors --> encoder
        
        encoder --> transformer
    end
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:23-229]()

### State Encoding

The robot state variables are encoded in a way that allows the transformer to understand:

1. The current physical configuration of the robot
2. The constraints of the workspace
3. The relation between the robot, the camera view, and the workspace

This encoding ensures that the transformer can generate actions that are physically feasible and appropriate for the current state.

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:23-229]()

## Policy State Management

RT-1 maintains an internal policy state that includes:

1. **Image History**: 6 consecutive frames (6×256×320×3)
2. **Action Tokens**: Previously generated action tokens (6×11×1×1)
3. **Step Counter**: Keeps track of the current step (step_num)
4. **Time Variable**: Temporal tracking variable (t)

This state information allows the model to maintain context across multiple timesteps and generate coherent action sequences.

```mermaid
flowchart TD
    subgraph "Policy State Components"
        img["Image History
        (6×256×320×3)"]
        act["Action Tokens
        (6×11×1×1)"]
        step["Step Counter
        (1×1×1×1)"]
        time["Time Variable
        (1×1×1×1)"]
        
        state["Complete
        Policy State"]
        
        img --> state
        act --> state
        step --> state
        time --> state
    end
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:498-594]()

## Integration with Transformer Network

All processed inputs are combined and fed into the transformer network for final processing and action generation.

```mermaid
flowchart LR
    subgraph "Input Integration"
        img_tokens["Compressed
        Image Tokens"]
        lang_embed["Language
        Embedding"]
        robot_state["Encoded
        Robot State"]
        policy_state["Policy
        State"]
        
        embed["Input
        Embedding Layer"]
        
        attention["Multi-Head
        Attention"]
        
        img_tokens --> embed
        lang_embed --> embed
        robot_state --> embed
        policy_state --> embed
        
        embed --> attention
    end
```

Sources: [README.md:11-13](), [trained_checkpoints/rt1main/policy_specs.pbtxt:498-594]()

### Input Embedding and Context Formation

The transformer network uses an embedding layer that:

1. Converts all input modalities into a common representation space
2. Positions these embeddings in a sequence that preserves their relationships
3. Allows for cross-attention between different input types

This integrated representation allows the transformer to reason about the relationships between visual information, language commands, and robot state to generate appropriate actions.

Sources: [README.md:13]()

## Conclusion

The input processing system of RT-1 transforms raw sensory data, language instructions, and robot state information into a format that can be effectively processed by the transformer network. This preprocessing is crucial for enabling the transformer to generate accurate and contextually appropriate robot control actions.

For information about how these processed inputs are used to generate robot actions, see [Action Generation](#2.3).

---

# Page: Action Generation

# Action Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trained_checkpoints/rt1main/ckpt-424760.index](trained_checkpoints/rt1main/ckpt-424760.index)
- [trained_checkpoints/rt1main/policy_specs.pbtxt](trained_checkpoints/rt1main/policy_specs.pbtxt)

</details>



This document describes how the Robotics Transformer (RT-1) generates robot control actions from processed inputs. It details the transformation pipeline from transformer network outputs to specific robot commands that can be executed on physical hardware. For information about how inputs are initially processed before reaching the action generation stage, see [Input Processing](#2.2).

## Action Space Overview

RT-1 operates with a structured action space that enables precise control over robotic movements. The action space comprises several components defined in the policy specification:

| Action Component | Dimensions | Range | Description |
|------------------|------------|-------|-------------|
| `world_vector` | 3D | [-1, 1] | End-effector movement direction in world coordinates |
| `rotation_delta` | 3D | [-π/2, π/2] | Rotation change for end-effector in radians |
| `gripper_closedness_action` | 1D | [-1, 1] | Control signal for gripper (open/close) |
| `base_displacement_vector` | 2D | [-1, 1] | Movement vector for robot base (x,y) |
| `base_displacement_vertical_rotation` | 1D | [-π, π] | Rotational control for robot base |
| `terminate_episode` | 3D | [0, 1] (int) | Signal to end the current task sequence |

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:237-392]()

## Action Generation Architecture

The action generation process flows from the transformer network output through several processing stages before producing robot commands:

```mermaid
flowchart TD
    subgraph "Transformer Output"
        toutput["Transformer Token Output"]
    end
    
    subgraph "Action Token Generation"
        action_token_emb["Action Token Embedding Layer"]
        token_map["Token Mapping Network"]
    end
    
    subgraph "Policy State"
        action_tokens["Action Tokens\n6×11×1×1"]
        image_history["Image History\n6×256×320×3"]
        step_counter["Step Counter"]
        time_var["Time Variable"]
    end
    
    subgraph "Action Projection"
        world_vector_proj["World Vector Projection"]
        rotation_proj["Rotation Delta Projection"]
        gripper_proj["Gripper Control Projection"]
        base_proj["Base Movement Projection"]
        terminate_proj["Episode Termination Projection"]
    end
    
    subgraph "Robot Action Commands"
        world_vector["World Vector\n3D, [-1,1]"]
        rotation["Rotation Delta\n3D, [-π/2,π/2]"]
        gripper["Gripper Control\n1D, [-1,1]"]
        base["Base Movement\n2D vector + 1D rotation"]
        terminate["Episode Termination\n3D, [0,1]"]
    end
    
    toutput --> action_token_emb
    action_token_emb --> token_map
    token_map --> action_tokens
    
    action_tokens --> world_vector_proj
    action_tokens --> rotation_proj
    action_tokens --> gripper_proj
    action_tokens --> base_proj
    action_tokens --> terminate_proj
    
    world_vector_proj --> world_vector
    rotation_proj --> rotation
    gripper_proj --> gripper
    base_proj --> base
    terminate_proj --> terminate
    
    action_tokens --> Policy State
    image_history --> token_map
    step_counter --> token_map
    time_var --> token_map
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:498-592]()

## Action Token Representation

RT-1 uses a token-based approach to represent actions. The action tokens are stored in a 4D tensor with shape `[6, 11, 1, 1]` as part of the policy state. These tokens encode the necessary information to generate robot control signals.

```mermaid
flowchart LR
    subgraph "Action Token Structure"
        direction TB
        
        subgraph "Temporal Dimension (6)"
            t1["t-5"]
            t2["t-4"]
            t3["t-3"]
            t4["t-2"]
            t5["t-1"]
            t6["Current t"]
        end
        
        subgraph "Action Components (11)"
            direction LR
            a1["World Vector X"]
            a2["World Vector Y"]
            a3["World Vector Z"]
            a4["Rotation X"]
            a5["Rotation Y"]
            a6["Rotation Z"]
            a7["Gripper"]
            a8["Base X"]
            a9["Base Y"]
            a10["Base Rotation"]
            a11["Termination"]
        end
    end
```

The transformer network produces these action tokens through an embedding layer that maps from the transformer's latent space to the action token space. The tokens maintain a temporal structure with 6 time steps, allowing the model to generate actions that account for past motion and current state.

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:502-522]()

## From Tokens to Robot Commands

The action tokens generated by the transformer are processed through projection networks that map them to the appropriate ranges for each component of the action space:

1. **World Vector Projection**: Maps tokens to a 3D vector in the range [-1, 1] representing movement direction in world coordinates
2. **Rotation Delta Projection**: Projects tokens to rotation changes constrained to [-π/2, π/2] radians
3. **Gripper Control Projection**: Maps to a single value in [-1, 1] controlling gripper state
4. **Base Movement Projection**: Generates a 2D movement vector and 1D rotation for robot base movement
5. **Termination Projection**: Produces a binary signal for episode termination

Each of these projections includes appropriate normalization and scaling to ensure the outputs are within the specified ranges for the robot control system.

The action component mapping follows this pattern:

| Token Component | Projection Network | Output Component | Scaling/Normalization |
|-----------------|---------------------|------------------|------------------------|
| Tokens 0-2      | World Vector Network | `world_vector`   | Tanh activation to [-1,1] |
| Tokens 3-5      | Rotation Network    | `rotation_delta` | Scaled to [-π/2, π/2] |
| Token 6         | Gripper Network     | `gripper_closedness_action` | Tanh to [-1,1] |
| Tokens 7-8      | Base Position Network | `base_displacement_vector` | Tanh to [-1,1] |
| Token 9         | Base Rotation Network | `base_displacement_vertical_rotation` | Scaled to [-π, π] |
| Token 10        | Termination Network | `terminate_episode` | Softmax + threshold |

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:237-366]()

## Integration with Policy State

The action generation process both uses and updates the policy state, creating a feedback loop that enables continuous control:

```mermaid
flowchart LR
    subgraph "Policy State Components"
        action_tokens["Action Tokens\n6×11×1×1"]
        image["Image History\n6×256×320×3"]
        step["Step Counter"]
        time["Time Variable"]
    end
    
    subgraph "Action Generation Process"
        observe["New Observation"]
        transformer["Transformer Network"]
        generate["Generate Actions"]
        execute["Execute Robot Commands"]
    end
    
    observe --> transformer
    policy_state --> transformer
    transformer --> generate
    generate --> execute
    generate --> update_tokens
    
    update_tokens --> action_tokens
    observe --> update_image
    update_image --> image
    execute --> increment_step
    increment_step --> step
    execute --> increment_time
    increment_time --> time
    
    action_tokens --> policy_state
    image --> policy_state
    step --> policy_state
    time --> policy_state
```

When new actions are generated:

1. The oldest action tokens are removed from history
2. New action tokens are added to the temporal sequence
3. The step counter and time variable are incremented
4. The image history is updated with the latest observation

This integration with policy state allows RT-1 to maintain temporal continuity in its action generation, enabling smooth and contextually appropriate robot movements that account for past actions and current observations.

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:498-592]()

## Action Execution Flow

The following diagram depicts how natural language instructions flow through the system to generate robot actions:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        instruction["Natural Language Instruction"]
        nl_embed["Language Embedding (512D)"]
    end
    
    subgraph "Transformer Network"
        image_tokens["Image Tokens"]
        token_learner["Token Learner"]
        transformer["Transformer Layers"]
    end
    
    subgraph "Action Token Space"
        action_emb["Action Token Embedding"]
        action_tokens["Action Tokens (6×11×1×1)"]
    end
    
    subgraph "Robot Action Space"
        world_vec["world_vector"]
        rot_delta["rotation_delta"]
        gripper_act["gripper_closedness_action"]
        base_disp["base_displacement_vector"]
        base_rot["base_displacement_vertical_rotation"]
        term_ep["terminate_episode"]
    end
    
    instruction --> nl_embed
    nl_embed --> transformer
    
    image_tokens --> token_learner
    token_learner --> transformer
    
    transformer --> action_emb
    action_emb --> action_tokens
    
    action_tokens --> world_vec
    action_tokens --> rot_delta
    action_tokens --> gripper_act
    action_tokens --> base_disp
    action_tokens --> base_rot
    action_tokens --> term_ep
```

This end-to-end pipeline demonstrates how RT-1 processes natural language instructions into concrete robot actions, bridging the gap between human commands and physical robot movement.

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:98-121](), [trained_checkpoints/rt1main/policy_specs.pbtxt:234-391]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_checkpoints/rt1main/policy_specs.pbtxt](trained_checkpoints/rt1main/policy_specs.pbtxt)

</details>



This document provides an overview of the available pre-trained Robotics Transformer (RT-1) models, their capabilities, and specifications. For details on the model architecture, see [Architecture](#2), and for instructions on using these models, see [Model Usage](#4).

## Overview of Pre-trained Models

The Robotics Transformer repository includes three pre-trained model variants, each with different training characteristics to address specific robotics control scenarios. These models are provided as TensorFlow SavedModel files and share a common internal architecture while differing in their training data.

```mermaid
flowchart TD
    rt1["RT-1 Pre-trained Models"]
    rt1 --> rt1main["rt1main<br>General-purpose Model"]
    rt1 --> rt1multirobot["rt1multirobot<br>Cross-platform Model"]
    rt1 --> rt1simreal["rt1simreal<br>Sim-to-Real Model"]
    
    rt1main --> tasks["Trained on 700 Tasks<br>Most Comprehensive Model"]
    rt1multirobot --> edr["Trained on EDR Robot Data"]
    rt1multirobot --> kuka["Trained on Kuka Robot Data"]
    rt1simreal --> sim["Trained on Simulation Data"]
    rt1simreal --> real["Trained on Real-world Data"]
```

Sources: [README.md:38-41]()

## Model Variants

### RT-1 Main Model (rt1main)

The `rt1main` model is the most general-purpose variant, trained on data from 700 different robotics tasks. This model provides the broadest capabilities and is recommended for most use cases where a single, versatile model is needed.

**Key characteristics:**
- Trained on the largest and most diverse dataset
- Optimized for general-purpose robotic manipulation
- Located in `trained_checkpoints/rt1main` directory

### Multi-Robot Model (rt1multirobot)

The `rt1multirobot` variant demonstrates RT-1's cross-platform capabilities by being jointly trained on data from both Everyday Robots (EDR) and Kuka robot platforms. This model is particularly useful for transfer learning between different robot hardware.

**Key characteristics:**
- Jointly trained on different robot hardware platforms
- Demonstrates cross-platform transfer capabilities
- Located in `trained_checkpoints/rt1multirobot` directory

### Sim-Real Model (rt1simreal)

The `rt1simreal` variant was jointly trained on both simulation and real-world data, addressing the challenging sim-to-real gap in robotics. This model demonstrates RT-1's ability to leverage simulation data for improved real-world performance.

**Key characteristics:**
- Bridges the simulation-to-reality gap
- Useful for applications requiring pre-training in simulation
- Located in `trained_checkpoints/rt1simreal` directory

Sources: [README.md:38-41]()

## Model Specifications

All RT-1 pre-trained models share a common input/output interface and state representation structure. The models accept observations consisting of images, natural language instructions, and robot state information, and output action commands for robot control.

### Input/Output Interface

```mermaid
flowchart LR
    subgraph "Model Inputs"
        img["image<br>256×320×3 pixels"]
        nlp["natural_language_instruction<br>Text string"]
        nlpe["natural_language_embedding<br>512-dimensional vector"]
        state["Robot State<br>Multiple vectors"]
    end
    
    subgraph "RT-1 Policy"
        model["Transformer Model"]
    end
    
    subgraph "Model Outputs"
        wv["world_vector<br>3D vector in [-1,1]"]
        rd["rotation_delta<br>3D vector in [-π/2,π/2]"]
        gc["gripper_closedness_action<br>1D value in [-1,1]"]
        bdv["base_displacement_vector<br>2D vector in [-1,1]"]
        bdr["base_displacement_vertical_rotation<br>1D value in [-π,π]"]
        te["terminate_episode<br>Binary decision"]
    end
    
    img --> model
    nlp --> model
    nlpe --> model
    state --> model
    
    model --> wv
    model --> rd
    model --> gc
    model --> bdv
    model --> bdr
    model --> te
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:20-229](), [trained_checkpoints/rt1main/policy_specs.pbtxt:236-393]()

### Input Observation Space

The models accept the following inputs as defined in the policy specifications:

| Input Field | Data Type | Shape | Description |
|-------------|-----------|-------|-------------|
| `image` | uint8 | [256, 320, 3] | RGB camera image |
| `natural_language_instruction` | string | [] | Text instruction |
| `natural_language_embedding` | float | [512] | Embedded instruction |
| `orientation_start` | float | [4] | Quaternion orientation |
| `workspace_bounds` | float | [3, 3] | Robot workspace limits |
| `vector_to_go` | float | [3] | Target vector |
| `rotation_delta_to_go` | float | [3] | Target rotation |
| `gripper_closed` | float | [1] | Current gripper state |
| `base_pose_tool_reached` | float | [7] | Base pose information |

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:20-229]()

### Output Action Space

The models produce the following action outputs:

| Output Field | Data Type | Shape | Range | Description |
|--------------|-----------|-------|-------|-------------|
| `world_vector` | float | [3] | [-1, 1] | End-effector translation |
| `rotation_delta` | float | [3] | [-π/2, π/2] | End-effector rotation |
| `gripper_closedness_action` | float | [1] | [-1, 1] | Gripper control |
| `base_displacement_vector` | float | [2] | [-1, 1] | Mobile base movement |
| `base_displacement_vertical_rotation` | float | [1] | [-π, π] | Base rotation |
| `terminate_episode` | int32 | [3] | [0, 1] | Episode termination signal |

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:236-393]()

## Policy State Representation

RT-1 models maintain an internal state during operation to track sequential information. The state contains:

```mermaid
flowchart TD
    subgraph "RT-1 Policy State"
        tokens["action_tokens<br>Shape: [6, 11, 1, 1]<br>Type: int32"]
        images["image<br>Shape: [6, 256, 320, 3]<br>Type: uint8"]
        step["step_num<br>Shape: [1, 1, 1, 1]<br>Type: int32"]
        time["t<br>Shape: [1, 1, 1, 1]<br>Type: int32"]
    end
```

The policy state tracks:
- `action_tokens`: Previous action tokens in sequence (6 timesteps)
- `image`: History of images (6 previous frames)
- `step_num`: Current step counter
- `t`: Time variable for temporal tracking

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:498-593]()

## Using Pre-trained Models

The pre-trained models are provided as TensorFlow SavedModel files and can be loaded using standard TensorFlow APIs. For detailed instructions on loading and using these models, see the [Loading Checkpoints](#4.1) page.

Basic usage:
1. Models are located in the `trained_checkpoints/` directory
2. Each is a standard TensorFlow SavedModel
3. Models can be loaded using TensorFlow's SavedModel loading utilities

For complete implementation details, refer to the [TensorFlow SavedModel documentation](https://www.tensorflow.org/guide/saved_model) as mentioned in the repository README.

Sources: [README.md:38-43]()

---

# Page: RT-1 Main Model

# RT-1 Main Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_checkpoints/rt1main/checkpoint](trained_checkpoints/rt1main/checkpoint)
- [trained_checkpoints/rt1main/fingerprint.pb](trained_checkpoints/rt1main/fingerprint.pb)

</details>



This document provides detailed information about the RT-1 Main Model (`rt1main`), one of three pre-trained checkpoint models available in the Robotics Transformer repository. This model is specifically trained on 700 tasks, making it the primary general-purpose model in the collection.

For information about other models in the collection, see:
- [Multi-robot Model](#3.2) - `rt1multirobot` jointly trained on EDR and Kuka robot data
- [Sim-Real Model](#3.3) - `rt1simreal` jointly trained on simulation and real data

## Model Overview

The `rt1main` model implements the Robotics Transformer (RT-1) architecture for end-to-end robotic control. As described in the repository documentation, it consists of the core RT-1 components working together to transform observations into robot control actions.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "RT1ModelVariants"
        rt1["RT-1 Model Collection"]
        rt1 --> main["rt1main<br>(700 tasks)"]
        rt1 --> multi["rt1multirobot<br>(EDR + Kuka)"]
        rt1 --> simreal["rt1simreal<br>(Sim + Real)"]
    end
    
    subgraph "RT1MainImplementation"
        main --> backbone["FilmEfficientNet<br>Image Tokenizer"]
        main --> toklearn["TokenLearner<br>Token Compression"]
        main --> transformer["TransformerNetwork<br>Control Policy"]
    end
```

Sources:
- [README.md:11-13]()
- [README.md:37-41]()

## Model Location and Structure

The `rt1main` model is provided as a TensorFlow `SavedModel` in the `trained_checkpoints/rt1main` directory of the repository.

### Repository Structure

```mermaid
flowchart TD
    repo["robotics_transformer/"]
    checkpoints["trained_checkpoints/"]
    rt1main["rt1main/"]
    checkpoint["checkpoint<br>(Checkpoint Reference)"]
    fingerprint["fingerprint.pb<br>(Model Fingerprint)"]
    savedmodel["SavedModel Files<br>(Used with tf.saved_model.load)"]
    
    repo --> checkpoints
    checkpoints --> rt1main
    rt1main --> checkpoint
    rt1main --> fingerprint
    rt1main --> savedmodel
```

The checkpoint file contains a reference to the specific model checkpoint path:

```
model_checkpoint_path: "/cns/tp-d/home/kanishkarao-brain/kanishkarao/rs=6.3:sl=48M/ttl=12w:gc=0/xm_fractal_experiment_47030250/1/train/policy/000424760/ckpt-424760"
```

Sources:
- [README.md:38-41]()
- [trained_checkpoints/rt1main/checkpoint:1-2]()
- [trained_checkpoints/rt1main/fingerprint.pb]()

## Technical Specifications

The following table summarizes the key characteristics of the `rt1main` model:

| Characteristic | Specification |
|----------------|---------------|
| Model Type     | Robotics Transformer (RT-1) |
| Training Data  | 700 tasks |
| Storage Format | TensorFlow SavedModel |
| Location       | `trained_checkpoints/rt1main/` |
| Purpose        | General-purpose end-to-end robotic control |

Sources:
- [README.md:39]()

## Training Dataset

The `rt1main` model is trained on 700 different tasks, which is the most extensive training dataset among the three available model variants. This broad training makes it suitable for a wide range of robotic manipulation scenarios.

| Training Aspect | Details |
|-----------------|---------|
| Number of Tasks | 700 |
| Model Variant | `rt1main` |
| Training Approach | End-to-end training on diverse robotic manipulation tasks |

Sources:
- [README.md:39]()

## Usage Instructions

The `rt1main` model can be loaded and used as a standard TensorFlow SavedModel. According to the repository documentation, usage instructions are found in the TensorFlow SavedModel Guide.

A typical usage pattern would be:

```python
import tensorflow as tf

# Load the RT-1 Main Model
model_path = "trained_checkpoints/rt1main"
model = tf.saved_model.load(model_path)

# Use the model for inference
# Process inputs and generate robot control actions according to RT-1 specifications
```

For detailed information on input processing and action generation, refer to [Input Processing](#2.2) and [Action Generation](#2.3) respectively.

Sources:
- [README.md:42-43]()

## Comparison with Other RT-1 Models

The `rt1main` model differs from the other available pre-trained models primarily in its training dataset:

| Model | Training Data | Primary Use Case |
|-------|---------------|------------------|
| `rt1main` | 700 tasks | General-purpose robotic control |
| `rt1multirobot` | EDR and Kuka robot data | Cross-platform robot control |
| `rt1simreal` | Simulation and real data | Bridging sim-to-real gap |

This makes the `rt1main` model the most versatile option for general robotics applications, while the other models serve more specialized purposes.

Sources:
- [README.md:39-41]()

---

# Page: Multi-robot Model

# Multi-robot Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides detailed information about the rt1multirobot model, a specialized variant of the Robotics Transformer (RT-1) that has been jointly trained on data from different robot platforms (EDR and Kuka). This model demonstrates cross-platform capabilities, enabling the transfer of robotic skills across different hardware configurations. For information about the main RT-1 model trained on 700 tasks, see [RT-1 Main Model](#3.1). For details about the simulation-to-real model, see [Sim-Real Model](#3.3).

## Model Overview

The multi-robot model is a transformer-based policy model that learns to map visual observations and natural language instructions to robot actions across multiple robot platforms. By training on data from different robot types, the model develops a more generalized understanding of robotic control that can be applied across platforms.

```mermaid
flowchart TD
    subgraph "rt1multirobot Model"
        direction LR
        imgproc["Image Processor<br>Film Efficient Net"]
        toklearn["Token Learner"]
        transformer["Transformer Network"]
        actionhead["Action Heads"]
    end
    
    subgraph "Training Data"
        edr["EDR Robot Data"]
        kuka["Kuka Robot Data"]
    end
    
    subgraph "Input"
        img["Images<br>256×320×3"]
        nlp["Language Instructions"]
        state["Robot State"]
    end
    
    subgraph "Platform-Specific Output"
        edractions["EDR Robot Actions"]
        kukaactions["Kuka Robot Actions"]
    end
    
    edr --> transformer
    kuka --> transformer
    img --> imgproc
    imgproc --> toklearn
    toklearn --> transformer
    nlp --> transformer
    state --> transformer
    transformer --> actionhead
    actionhead --> edractions
    actionhead --> kukaactions
```

Sources: README.md

## Model Architecture

The rt1multirobot model shares the same core architecture as the standard RT-1 model but includes adaptations to handle different robot configurations. The model consists of:

1. **Image Tokenizer**: A Film Efficient Net backbone that processes visual input
2. **Token Learner**: Compresses image tokens for efficient processing
3. **Transformer Network**: Processes all input modalities and generates robot actions
4. **Platform-Specific Action Heads**: Specialized output layers for different robot platforms

The key innovation in this model is its ability to maintain a unified representation across robot platforms while handling platform-specific action spaces appropriately.

```mermaid
flowchart LR
    subgraph "Shared Representation"
        vision["Vision Encoder"]
        language["Language Encoder"]
        transformer["Transformer Layers"]
    end
    
    subgraph "Platform Detection"
        detector["Platform Identifier"]
    end
    
    subgraph "Platform-Specific Components"
        edrhead["EDR Action Head"]
        kukahead["Kuka Action Head"]
    end
    
    input["Observation Input"] --> vision
    input --> language
    input --> detector
    
    vision --> transformer
    language --> transformer
    
    transformer --> edrhead
    transformer --> kukahead
    
    detector --"Platform ID"--> edrhead
    detector --"Platform ID"--> kukahead
    
    edrhead --> edrout["EDR Robot Commands"]
    kukahead --> kukaout["Kuka Robot Commands"]
```

Sources: README.md

## Training Data

The rt1multirobot model is trained on data from two distinct robot platforms:

### EDR (Everyday Robots) Platform
- Arm-based mobile manipulation platform
- Developed by Google's Everyday Robots project
- Features a mobile base with a single arm and gripper

### Kuka Platform
- Industrial robotic arm
- Fixed-base manipulation system
- Precise control for manufacturing and research applications

The joint training process uses a combined dataset that includes demonstrations from both platforms, enabling the model to learn shared representations while respecting the unique characteristics of each robot.

| Robot Platform | Base Type | DOF | Primary Tasks |
|----------------|-----------|-----|---------------|
| EDR            | Mobile    | 7+  | Everyday manipulation, navigation |
| Kuka           | Fixed     | 6   | Precision manipulation, industrial tasks |

Sources: README.md

## Cross-Platform Capabilities

The rt1multirobot model demonstrates the ability to transfer knowledge and skills between different robotic platforms. This cross-platform capability is achieved through:

1. **Shared Feature Representation**: Learning common visual and language features across platforms
2. **Platform-Aware Processing**: Adapting control strategies based on platform identification
3. **Action Space Mapping**: Translating high-level task understanding to platform-specific action spaces

```mermaid
flowchart TD
    subgraph "Knowledge Transfer"
        direction LR
        subgraph "Shared Knowledge"
            visual["Visual Understanding"]
            semantic["Semantic Task Knowledge"]
            physics["Physical Interaction Principles"]
        end
        
        subgraph "Platform-Specific Knowledge"
            edrkinematics["EDR Kinematics"]
            kukakinematics["Kuka Kinematics"]
            edrlimits["EDR Control Limits"]
            kukalimits["Kuka Control Limits"]
        end
    end
    
    task["Task Instruction"] --> semantic
    
    semantic --> edrexecution["EDR Execution"]
    semantic --> kukaexecution["Kuka Execution"]
    
    visual --> edrexecution
    visual --> kukaexecution
    
    physics --> edrexecution
    physics --> kukaexecution
    
    edrkinematics --> edrexecution
    edrlimits --> edrexecution
    
    kukakinematics --> kukaexecution
    kukalimits --> kukaexecution
```

Sources: README.md

## Usage Guide

### Loading the Model

The rt1multirobot checkpoint is stored in the TensorFlow SavedModel format and can be loaded for inference using the standard TensorFlow APIs:

```python
import tensorflow as tf

# Load the multi-robot model
model_path = "trained_checkpoints/rt1multirobot"
model = tf.saved_model.load(model_path)
```

### Input Requirements

The model accepts the following inputs:

1. **Images**: RGB images with resolution 256×320×3
2. **Language Instructions**: Natural language commands describing the task
3. **Robot State**: Current state information of the robot platform (position, orientation, etc.)

### Platform Selection

When using the model, you need to specify which robot platform you're targeting:

```python
# Example of platform-specific inference (pseudo-code)
platform_id = "EDR"  # or "Kuka"
observation = get_observation()
action = model.predict(observation, platform_id=platform_id)
```

Sources: README.md

## Performance Characteristics

The rt1multirobot model demonstrates several key performance characteristics:

1. **Generalization**: Better generalization to new tasks due to diverse training across platforms
2. **Transfer Learning**: Ability to leverage knowledge from one platform to improve performance on another
3. **Robustness**: Increased robustness to variations in task execution due to exposure to different robot embodiments

Compared to single-platform models, the rt1multirobot model may show:
- Slightly lower performance on platform-specific optimization
- Higher adaptability to new platforms not seen during training
- Better performance when fine-tuning for new platforms with limited data

## Implementation Details

The model implementation uses a shared transformer backbone with platform-specific components:

```mermaid
flowchart TD
    subgraph "rt1multirobot Architecture"
        input["Input Processing"]
        backbone["Shared Transformer Backbone"]
        edrhead["EDR-Specific Action Head"]
        kukahead["Kuka-Specific Action Head"]
        
        input --> backbone
        backbone --> edrhead
        backbone --> kukahead
        
        subgraph "Action Space Mapping"
            edrworld["EDR World Vector"]
            edrrot["EDR Rotation Delta"]
            edrgrip["EDR Gripper Control"]
            edrbase["EDR Base Movement"]
            
            kukaworld["Kuka World Vector"]
            kukarot["Kuka Rotation Delta"]
            kukagrip["Kuka Gripper Control"]
        end
        
        edrhead --> edrworld
        edrhead --> edrrot
        edrhead --> edrgrip
        edrhead --> edrbase
        
        kukahead --> kukaworld
        kukahead --> kukarot
        kukahead --> kukagrip
    end
```

Sources: README.md

## Limitations and Considerations

When using the rt1multirobot model, be aware of the following considerations:

1. **Robot Configuration Differences**: Despite joint training, fundamental differences in robot kinematics and capabilities mean that not all tasks can be executed identically across platforms.

2. **Transfer Learning Limitations**: Some specialized capabilities may not transfer well between platforms.

3. **Platform-Specific Calibration**: You may need to adjust action scaling or other parameters when deploying across different platforms.

4. **Hardware Requirements**: Ensure your target hardware meets the minimum requirements for running the model inference.

## Conclusion

The rt1multirobot model represents an important step toward more generalized robotic learning that can transcend specific hardware configurations. By jointly training on EDR and Kuka robot data, this model demonstrates the potential for transfer learning across robotic platforms, paving the way for more adaptable and reusable robotic skills.

Sources: README.md

---

# Page: Sim-Real Model

# Sim-Real Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Sim-Real Model (`rt1simreal`) is a specialized variant of the Robotics Transformer (RT-1) that has been jointly trained on both simulation and real-world robot data. This model specifically addresses the "sim-to-real gap" - a fundamental challenge in robotics where models trained exclusively in simulation often fail to transfer effectively to physical robots due to differences between simulated and real-world environments.

By learning from both domains simultaneously, the model develops representations that generalize across simulation and reality, enabling more effective skill transfer from virtual training to physical deployment.

For information about other pre-trained model variants, see [RT-1 Main Model](#3.1) and [Multi-robot Model](#3.2).

Sources: [README.md:36-41]()

## Model Architecture and Sim-Real Training

### RT-1 Sim-Real Architecture

```mermaid
flowchart TD
    subgraph "Input"
        img["ImageInput\n256×320×3"]
        lang["LanguageInstruction"]
        state["RobotState"]
    end
    
    subgraph "RT-1 Architecture"
        imgenc["FilmEffNetEncoder\n(Image Tokenizer)"]
        toklrn["TokenLearner"]
        transformer["TransformerEncoder"]
        acthead["ActionHead"]
    end
    
    subgraph "Output"
        world["WorldVector\n3D [-1,1]"]
        rot["RotationDelta\n3D [-π/2,π/2]"]
        grip["GripperControl\n1D [-1,1]"]
        base["BaseMovement"]
    end
    
    img --> imgenc
    imgenc --> toklrn
    toklrn --> transformer
    lang --> transformer
    state --> transformer
    transformer --> acthead
    acthead --> world
    acthead --> rot
    acthead --> grip
    acthead --> base
```

The RT-1 Sim-Real Model shares the same core architecture as other RT-1 variants, processing inputs through:

1. **Image Tokenizer**: Film Efficient Net encoder that converts visual inputs into token embeddings
2. **Token Learner**: Compresses visual tokens for computational efficiency
3. **Transformer Encoder**: Processes tokens along with language instructions and robot state
4. **Action Head**: Generates continuous robot control actions

What distinguishes the Sim-Real Model is not its architecture but its training methodology that incorporates both simulation and real-world data.

Sources: [README.md:11-14]()

### Sim-Real Training Pipeline

```mermaid
flowchart LR
    subgraph "Data Sources"
        sim["SimulationData"]
        real["RealWorldData"]
    end
    
    subgraph "Training Process"
        joint["JointTraining"]
        model["RT-1SimRealModel"]
    end
    
    subgraph "Checkpoint"
        ckpt["trained_checkpoints/rt1simreal"]
    end
    
    sim --> joint
    real --> joint
    joint --> model
    model --> ckpt
```

The key characteristics of the Sim-Real training approach:

1. **Joint Dataset Construction**: Combines data from simulation environments and real robot systems
2. **Domain Balancing**: Balances the proportion of simulation and real data during training
3. **Cross-Domain Learning**: Trains the model to develop representations that work effectively across both domains
4. **Domain-Invariant Features**: Encourages the model to learn features that transfer between simulation and reality

By training on both types of data, the model learns to ignore domain-specific artifacts while focusing on task-relevant information, enabling more effective sim-to-real transfer.

Sources: [README.md:41]()

## Technical Specifications

### Input and Output Format

| Component | Format | Description |
|-----------|--------|-------------|
| Image Input | 256×320×3 RGB tensor | Visual input from robot's camera |
| Language Input | Text string | Natural language instruction |
| Robot State | Vector | Current configuration state |
| World Vector Output | 3D vector [-1,1] | Target position in world coordinates |
| Rotation Delta Output | 3D vector [-π/2,π/2] | Rotation changes for end-effector |
| Gripper Control Output | 1D value [-1,1] | Gripper control signal |
| Base Movement Output | Vector | Mobile base control (if applicable) |

### Usage and Integration

The pre-trained Sim-Real Model is available as a TensorFlow SavedModel in the repository:

```mermaid
flowchart TD
    subgraph "Model Loading"
        ckpt["trained_checkpoints/rt1simreal"]
        load["tf.saved_model.load()"]
        model["RT-1SimRealModel"]
    end
    
    subgraph "Inference Pipeline"
        img["ImageInput"]
        lang["LanguageInstruction"]
        state["RobotState"]
        infer["ModelInference"]
        actions["RobotActions"]
    end
    
    ckpt --> load
    load --> model
    img --> infer
    lang --> infer
    state --> infer
    model --> infer
    infer --> actions
```

Basic usage steps:

1. Load the model using `tf.saved_model.load('trained_checkpoints/rt1simreal')`
2. Prepare inputs in the expected format (image, language instruction, robot state)
3. Run inference to obtain action outputs
4. Apply these actions to control the robot

For detailed instructions on using SavedModel files, refer to the [TensorFlow SavedModel documentation](https://www.tensorflow.org/guide/saved_model).

Sources: [README.md:43]()

## Advantages and Use Cases

The Sim-Real Model offers several technical advantages:

1. **Reduced Data Requirements**: Leverages simulation data to reduce the need for extensive real-world data collection
2. **Improved Generalization**: Training across domains helps the model generalize better to new scenarios
3. **Simulation Prototyping**: Enables rapid prototyping in simulation with better transfer to real hardware
4. **Robust Deployment**: Provides more consistent performance when moving from simulation to real-world deployment

This model is particularly valuable for robotics applications where:
- Collecting large amounts of real-world training data is impractical or expensive
- Rapid iteration and development in simulation is necessary
- The final deployment must perform reliably on physical hardware
- Adaptation to varying real-world conditions is required

Sources: [README.md:41]()

---

# Page: Model Usage

# Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_checkpoints/rt1main/saved_model.pb](trained_checkpoints/rt1main/saved_model.pb)

</details>



This page provides instructions on how to practically use the pre-trained Robotics Transformer (RT-1) models for inference and deployment on robotic systems. It covers loading models, understanding input/output specifications, and integrating with robot control systems. For information about the underlying model architecture, see [Architecture](#2).

## Loading Pre-trained Checkpoints

RT-1 provides three pre-trained model checkpoints, each stored as TensorFlow SavedModel formats in the repository. These models can be loaded and used for inference following standard TensorFlow patterns.

```mermaid
flowchart TD
    subgraph "Checkpoint Selection"
        direction LR
        checkpoints["RT-1 Checkpoints"]
        rt1main["rt1main<br>700 tasks<br>General purpose"]
        rt1multirobot["rt1multirobot<br>Cross-platform<br>EDR + Kuka data"]
        rt1simreal["rt1simreal<br>Sim-to-real transfer<br>Simulation + real data"]
        
        checkpoints --> rt1main
        checkpoints --> rt1multirobot
        checkpoints --> rt1simreal
    end
    
    subgraph "Loading Process"
        direction TB
        tf["tf.saved_model.load()"]
        model["Loaded RT-1 Model"]
        
        rt1main --> tf
        rt1multirobot --> tf
        rt1simreal --> tf
        
        tf --> model
    end
```

**Diagram: RT-1 Checkpoint Loading Process**

Sources: [README.md:37-43]()

### Loading Code Example

To load a RT-1 model checkpoint:

```python
import tensorflow as tf

# Select one of the available checkpoints
checkpoint_path = "trained_checkpoints/rt1main"  # Or rt1multirobot, rt1simreal

# Load the model
loaded_model = tf.saved_model.load(checkpoint_path)
```

The checkpoint files are organized in the following structure:

| Checkpoint | Path | Description |
|------------|------|-------------|
| RT-1 Main | trained_checkpoints/rt1main | Trained on 700 tasks, general purpose model |
| Multi-robot | trained_checkpoints/rt1multirobot | Trained on EDR and Kuka data for cross-platform use |
| Sim-Real | trained_checkpoints/rt1simreal | Joint training on simulation and real data |

Sources: [README.md:38-41]()

## Model Inference Workflow

Once loaded, the RT-1 model can be used for inference by providing the appropriate inputs and processing the outputs.

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        direction LR
        obs["Observation Data"]
        preproc["Preprocessing"]
        model["RT-1 Model<br>__call__() method"]
        postproc["Postprocessing"]
        actions["Robot Actions"]
        
        obs --> preproc
        preproc --> model
        model --> postproc
        postproc --> actions
    end
    
    subgraph "Observation Data"
        direction TB
        img["Image<br>256×320×3"]
        lang["Language<br>Instruction"]
        state["Robot State"]
        
        img --> obs
        lang --> obs
        state --> obs
    end
    
    subgraph "Robot Actions"
        direction TB
        world_vec["World Vector"]
        rot["Rotation Delta"]
        grip["Gripper Control"]
        base["Base Movement"]
        
        actions --> world_vec
        actions --> rot
        actions --> grip
        actions --> base
    end
```

**Diagram: RT-1 Inference Workflow**

Sources: [README.md:11-13]()

## Input/Output Specification

Understanding the model's input and output formats is essential for properly integrating RT-1 with robot control systems.

### Input Observation Space

The RT-1 model expects inputs in the following format:

```mermaid
flowchart LR
    subgraph "RT-1 Input Space"
        direction TB
        image["Image Input<br>256×320×3 RGB"]
        language["Language Instruction<br>Natural language text"]
        robot_state["Robot State<br>Joint positions, gripper state,<br>base position, etc."]
        
        image --> transformer["RT-1<br>Transformer<br>Model"]
        language --> transformer
        robot_state --> transformer
    end
```

**Diagram: RT-1 Input Specification**

Sources: [README.md:11-12]()

### Input Format Details

| Input Type | Format | Description |
|------------|--------|-------------|
| Image | 256×320×3 RGB array | Robot camera view, normalized to [0,1] |
| Language | Text string | Natural language instruction (e.g., "pick up the blue cube") |
| Robot State | Vector | Contains gripper state, joint positions, and other robot-specific information |

### Output Action Space

The RT-1 model outputs control actions for the robot:

```mermaid
flowchart LR
    subgraph "RT-1 Output Space"
        direction TB
        transformer["RT-1<br>Transformer<br>Model"]
        
        transformer --> world_vector["World Vector<br>3D coordinates<br>Range: [-1,1]"]
        transformer --> rotation["Rotation Delta<br>3D Euler angles<br>Range: [-π/2,π/2]"]
        transformer --> gripper["Gripper Control<br>1D scalar<br>Range: [-1,1]"]
        transformer --> base["Base Movement<br>2D vector + rotation"]
        transformer --> terminate["Episode Termination<br>Boolean flag"]
    end
```

**Diagram: RT-1 Output Specification**

Sources: [README.md:13]()

### Output Format Details

| Output Type | Format | Description |
|------------|--------|-------------|
| World Vector | 3D vector | Specifies target position in world coordinates, normalized to [-1,1] |
| Rotation Delta | 3D vector | Specifies rotation changes in Euler angles, range [-π/2,π/2] |
| Gripper Control | Scalar | Controls gripper state, from -1 (fully closed) to 1 (fully open) |
| Base Movement | 3D vector | Controls robot base movement (x, y position and rotation) |
| Termination | Boolean | Indicates if current episode should be terminated |

## Integration with Robot Control Systems

To effectively use RT-1 models in a real robotic system, integration with the robot's control framework is necessary.

```mermaid
flowchart TB
    subgraph "Robot Control Integration"
        direction TB
        sensors["Robot Sensors<br>Cameras, encoders, etc."]
        preprocessing["Observation Preprocessing<br>Image resizing<br>State normalization"]
        rt1model["RT-1 Model<br>Inference"]
        action_processing["Action Processing<br>Denormalization<br>Safety checks"]
        controller["Robot Controller<br>Low-level motor control"]
        
        sensors --> preprocessing
        preprocessing --> rt1model
        rt1model --> action_processing
        action_processing --> controller
        controller --> robot["Physical Robot"]
    end
```

**Diagram: RT-1 Robot Control Integration**

Sources: [README.md:6-7]()

### Integration Considerations

1. **Observation Preprocessing**
   - Resize camera images to 256×320 pixels
   - Normalize robot state variables according to model expectations
   - Format language instructions appropriately

2. **Action Postprocessing**
   - Convert normalized model outputs to physical robot commands
   - Implement safety checks and limits
   - Handle action smoothing for stable robot motion

3. **Execution Loop**
   - Maintain proper inference timing for real-time control
   - Implement feedback mechanisms for error correction
   - Handle exceptions and edge cases

## Using RT-1 in Practice

A typical usage pattern for the RT-1 model in a robotic control loop:

```python
import tensorflow as tf
import numpy as np
from robot_interface import RobotInterface  # Your robot interface library

# 1. Load the model
model = tf.saved_model.load("trained_checkpoints/rt1main")

# 2. Initialize robot and sensors
robot = RobotInterface()
camera = robot.get_camera()

# 3. Get language instruction
instruction = "pick up the blue cube"

# 4. Main control loop
while robot.is_active():
    # Get observations
    image = camera.get_image()  # Get and preprocess to 256×320×3
    robot_state = robot.get_state()  # Get current robot state
    
    # Prepare inputs for the model
    inputs = {
        "image": tf.convert_to_tensor(image),
        "language_instruction": instruction,
        "robot_state": tf.convert_to_tensor(robot_state)
    }
    
    # Run inference
    outputs = model(inputs)
    
    # Extract and process actions
    world_vector = outputs["world_vector"].numpy()
    rotation = outputs["rotation"].numpy()
    gripper = outputs["gripper"].numpy()
    base_movement = outputs["base_movement"].numpy()
    
    # Apply actions to robot
    robot.set_target_position(world_vector)
    robot.set_target_rotation(rotation)
    robot.set_gripper(gripper)
    robot.move_base(base_movement)
    
    # Check if task is complete
    if outputs["terminate"]:
        break
```

This example demonstrates a basic integration pattern. The actual implementation will depend on your specific robot interface and requirements.

## Common Issues and Troubleshooting

When using RT-1 models, you might encounter these common issues:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Model loading error | Incorrect checkpoint path | Verify the checkpoint path exists |
| Input shape mismatch | Incorrect image size | Ensure images are resized to 256×320×3 |
| Poor performance | Mismatch between training and deployment environments | Use the appropriate checkpoint (rt1main, rt1multirobot, or rt1simreal) |
| Slow inference | Hardware limitations | Consider using accelerated hardware (GPU/TPU) |
| Unexpected robot behavior | Safety limits not implemented | Implement proper action limits and safety checks |

Sources: [README.md:38-41]()

---

# Page: Loading Checkpoints

# Loading Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_checkpoints/rt1main/checkpoint](trained_checkpoints/rt1main/checkpoint)
- [trained_checkpoints/rt1main/saved_model.pb](trained_checkpoints/rt1main/saved_model.pb)

</details>



This document provides instructions for loading the pre-trained Robotics Transformer (RT-1) model checkpoints for inference. It covers locating and loading the checkpoint files, understanding the different model variants, and preparing them for integration with robot control systems.

For information about the specific capabilities of each pre-trained model, see [Pre-trained Models](#3). For details on how to use the loaded models, see [Input/Output Specification](#4.2).

## Checkpoint Variants Overview

RT-1 provides three pre-trained checkpoint variants, each trained on different datasets for specific use cases:

| Checkpoint | Training Dataset | Purpose |
|------------|------------------|---------|
| rt1main | 700 diverse robotics tasks | General-purpose model |
| rt1multirobot | EDR and Kuka robot data | Cross-platform capabilities |
| rt1simreal | Simulation and real-world data | Bridges sim-to-real gap |

```mermaid
flowchart TD
    rt1["RT-1 Checkpoint Variants"]
    rt1 --> main["rt1main"]
    rt1 --> multi["rt1multirobot"]
    rt1 --> simreal["rt1simreal"]
    
    main --> tasks["700 Tasks<br>General-purpose usage"]
    multi --> platforms["EDR + Kuka Data<br>Cross-platform transfer"]
    simreal --> domains["Sim + Real Data<br>Sim-to-real transfer"]
```

Sources: [README.md:38-42]()

## Checkpoint Location

The pre-trained checkpoints are included in the repository in the `trained_checkpoints/` directory, with each model variant in its own subdirectory:

```
trained_checkpoints/
├── rt1main/
├── rt1multirobot/
└── rt1simreal/
```

Each directory contains TensorFlow SavedModel files that encapsulate the complete model architecture and weights.

Sources: [README.md:38-42](), [trained_checkpoints/rt1main/checkpoint:1-3]()

## Loading Process

### Checkpoint Architecture Integration

The following diagram illustrates how the checkpoint loading process integrates with the RT-1 architecture:

```mermaid
flowchart LR
    subgraph "Checkpoint Loading"
        load["tf.saved_model.load()"]
        validate["Model Validation"]
    end
    
    subgraph "RT-1 Architecture Components"
        direction TB
        imgtoken["Image Tokenizer<br>Film Efficient Net"]
        toklearn["Token Learner"]
        transformer["Transformer Network"]
    end
    
    load --> imgtoken
    load --> toklearn
    load --> transformer
    validate --> deploy["Deploy for Inference"]
```

Sources: [README.md:11-14](), [README.md:43]()

### Basic Loading Instructions

The checkpoints are stored as TensorFlow SavedModel files and can be loaded using TensorFlow's standard model loading utilities:

1. First, ensure you have the repository cloned and dependencies installed:

```bash
git clone https://github.com/google-research/robotics_transformer.git
cd robotics_transformer
pip install -r requirements.txt
```

2. Import the necessary TensorFlow modules and load the SavedModel:

```python
import tensorflow as tf

# Select the desired checkpoint variant
model_path = "trained_checkpoints/rt1main"  # or rt1multirobot or rt1simreal

# Load the model
model = tf.saved_model.load(model_path)
```

Sources: [README.md:18-24](), [README.md:43]()

## Model I/O Flow After Loading

Once loaded, the checkpoint can be used for inference. The diagram below shows the flow of data through the loaded model:

```mermaid
flowchart LR
    subgraph "Model Inputs"
        image["Image<br>(256×320×3)"]
        language["Language Instruction"]
        robot_state["Robot State"]
    end
    
    subgraph "Loaded RT-1 Model"
        direction TB
        backbone["Image Tokenizer"]
        transformer["Transformer Network"]
    end
    
    subgraph "Model Outputs"
        world_vector["World Vector<br>(3D position)"]
        rotation["Rotation Delta"]
        gripper["Gripper Control"]
        base["Base Movement"]
    end
    
    image --> backbone
    language --> transformer
    robot_state --> transformer
    backbone --> transformer
    transformer --> world_vector
    transformer --> rotation
    transformer --> gripper
    transformer --> base
```

Sources: [README.md:11-14]()

## Model Validation

After loading a checkpoint, it's recommended to validate that the model loaded correctly before using it with an actual robot:

```python
# Basic model validation example
def validate_rt1_model(model):
    # Create dummy inputs matching expected shapes
    dummy_image = tf.zeros([1, 256, 320, 3], dtype=tf.float32)
    dummy_instruction = "pick up the blue cube"
    dummy_state = {}  # Specific robot state format depends on your platform
    
    # Try to run inference
    try:
        result = model.predict(
            images=dummy_image,
            language_instruction=dummy_instruction,
            robot_state=dummy_state
        )
        print("Model validation successful")
        return True
    except Exception as e:
        print(f"Model validation failed: {e}")
        return False

# Validate the loaded model
is_valid = validate_rt1_model(model)
```

Sources: [README.md:26-35]()

## Integration With Robot Control Loop

The following diagram illustrates how a loaded checkpoint integrates into a robot control loop:

```mermaid
flowchart TD
    subgraph "Robot Control System"
        observation["Get Observations<br>(Camera + State)"]
        preprocessing["Preprocess Inputs"]
        
        subgraph "RT-1 Loaded Model"
            inference["Run Model Inference"]
        end
        
        action_conversion["Convert Actions<br>to Robot Commands"]
        execution["Execute on Robot"]
    end
    
    start["Start Control Loop"] --> observation
    observation --> preprocessing
    preprocessing --> inference
    inference --> action_conversion
    action_conversion --> execution
    execution --> next{"Task Complete?"}
    next -->|"No"| observation
    next -->|"Yes"| end["End Control Loop"]
```

A basic implementation for integrating the loaded model might look like:

```python
def robot_control_loop(model, robot_interface, instruction):
    while not task_complete():
        # Get observations
        image = robot_interface.get_camera_image()  # 256×320×3 RGB image
        robot_state = robot_interface.get_robot_state()
        
        # Run inference with loaded model
        action = model.predict(
            images=image,
            language_instruction=instruction,
            robot_state=robot_state
        )
        
        # Convert model outputs to robot commands
        robot_commands = convert_actions_to_commands(action)
        
        # Execute on robot
        robot_interface.execute_commands(robot_commands)
```

Sources: [README.md:11-14]()

## Troubleshooting

If you encounter issues when loading checkpoints, consider the following:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Model not found | Incorrect path to checkpoint | Verify the path to `trained_checkpoints/` directory |
| Loading error | TensorFlow version mismatch | Ensure you're using the version specified in requirements.txt |
| Memory errors | Model too large for available memory | Use a machine with more RAM or enable GPU acceleration |
| Input shape errors | Incorrect input formats | Ensure image dimensions are 256×320×3 and other inputs match expected formats |

Sources: [README.md:43]()

## TensorFlow SavedModel Interface

The provided checkpoints use TensorFlow's SavedModel format, which preserves the complete model architecture and weights. The SavedModel contains:

1. The model architecture definition
2. All learned weights and parameters
3. Input/output signature information
4. Associated metadata

For more detailed information on working with SavedModel files, refer to the TensorFlow documentation referenced in the README.

Sources: [README.md:43]()

## Conclusion

This document has covered the process of loading RT-1 pre-trained checkpoints for inference. You should now be able to:
- Identify and select the appropriate checkpoint variant for your use case
- Load the checkpoint using TensorFlow's SavedModel API
- Validate the loaded model before deployment
- Integrate the model into a robot control system

For information about the specific capabilities of each model variant, see [Pre-trained Models](#3). For details about the input/output specification, see [Input/Output Specification](#4.2).

---

# Page: Input/Output Specification

# Input/Output Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trained_checkpoints/rt1main/policy_specs.pbtxt](trained_checkpoints/rt1main/policy_specs.pbtxt)

</details>



This document provides a comprehensive specification of the input and output interfaces for the Robotics Transformer (RT-1) policy model. These specifications are essential for developers integrating RT-1 with robot systems, ensuring proper data formatting for model inference and correct interpretation of action outputs. For information about loading model checkpoints, see [Loading Checkpoints](#4.1).

## Overview of Input/Output Flow

The RT-1 system processes inputs from three main sources and produces control actions to drive robot movement.

```mermaid
flowchart LR
    subgraph "Observation Space"
        img["Image (256×320×3)"]
        nlp["Natural Language Instruction"]
        state["Robot State"]
    end
    
    subgraph "RT-1 Policy Model"
        transformer["TransformerNetwork"]
    end
    
    subgraph "Action Space"
        world["world_vector (3D)"]
        rot["rotation_delta (3D)"]
        grip["gripper_closedness_action (1D)"]
        base_v["base_displacement_vector (2D)"]
        base_r["base_displacement_vertical_rotation (1D)"]
        term["terminate_episode (3D)"]
    end
    
    img --> transformer
    nlp --> transformer
    state --> transformer
    
    transformer --> world
    transformer --> rot
    transformer --> grip
    transformer --> base_v
    transformer --> base_r
    transformer --> term
```

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:1-596]()

## Observation Space (Inputs)

The RT-1 policy accepts a structured observation dictionary containing visual data, language instructions, and robot state information.

### Visual Input

```mermaid
flowchart LR
    subgraph "Image Input"
        camera["Camera Feed"] --> img["image Tensor<br>Shape: 256×320×3<br>Type: UINT8"]
    end
    
    img --> rt1["RT-1 Model"]
```

The primary visual input is a single RGB image with dimensions 256×320×3 (height×width×channels).

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:79-96]()

### Language Input

```mermaid
flowchart LR
    subgraph "Language Input"
        text["natural_language_instruction<br>Type: STRING"] --> embed["natural_language_embedding<br>Shape: 512<br>Type: FLOAT"]
    end
    
    text --> rt1["RT-1 Model"]
    embed --> rt1
```

The language input consists of:
- A natural language instruction as a string
- A pre-computed language embedding vector (512-dimensional)

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:98-122]()

### Robot State Input

The robot state input contains multiple tensors representing the current state of the robot:

| Input Name | Shape | Type | Description |
|------------|-------|------|-------------|
| base_pose_tool_reached | 7 | FLOAT | Base pose and tool state |
| gripper_closed | 1 | FLOAT | Binary indicator of gripper state |
| gripper_closedness_commanded | 1 | FLOAT | Last commanded gripper position |
| height_to_bottom | 1 | FLOAT | Distance to surface below |
| orientation_box | 2×3 | FLOAT | Orientation constraints |
| orientation_start | 4 | FLOAT | Current orientation in camera space |
| robot_orientation_positions_box | 3×3 | FLOAT | Robot orientation and position constraints |
| rotation_delta_to_go | 3 | FLOAT | Remaining rotation to target |
| src_rotation | 4 | FLOAT | Camera to robot transform |
| vector_to_go | 3 | FLOAT | Vector to target position |
| workspace_bounds | 3×3 | FLOAT | Allowed workspace boundaries |

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:22-229]()

## Action Space (Outputs)

The model outputs a dictionary of action tensors that control different aspects of robot movement.

```mermaid
flowchart TD
    rt1["RT-1 Policy"] --> actions["Action Dictionary"]
    
    actions --> world["world_vector<br>Shape: 3<br>Range: [-1.0, 1.0]"]
    actions --> rot["rotation_delta<br>Shape: 3<br>Range: [-π/2, π/2]"]
    actions --> grip["gripper_closedness_action<br>Shape: 1<br>Range: [-1.0, 1.0]"]
    actions --> base["Base Movement"]
    actions --> term["terminate_episode<br>Shape: 3<br>Range: [0, 1]"]
    
    base --> base_v["base_displacement_vector<br>Shape: 2<br>Range: [-1.0, 1.0]"]
    base --> base_r["base_displacement_vertical_rotation<br>Shape: 1<br>Range: [-π, π]"]
```

### Action Specifications

| Action Name | Shape | Data Type | Range | Description |
|-------------|-------|-----------|-------|-------------|
| world_vector | 3 | FLOAT | [-1.0, 1.0] | 3D displacement vector in world coordinates |
| rotation_delta | 3 | FLOAT | [-π/2, π/2] | Rotation change along each axis |
| gripper_closedness_action | 1 | FLOAT | [-1.0, 1.0] | Gripper control (-1: open, 1: close) |
| base_displacement_vector | 2 | FLOAT | [-1.0, 1.0] | 2D movement vector for mobile base |
| base_displacement_vertical_rotation | 1 | FLOAT | [-π, π] | Yaw rotation for mobile base |
| terminate_episode | 3 | INT32 | [0, 1] | Binary signals to terminate the episode |

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:234-392]()

## Policy State Specification

The RT-1 model maintains an internal state between inference steps, comprising:

```mermaid
flowchart LR
    subgraph "Policy State"
        tokens["action_tokens<br>Shape: 6×11×1×1<br>Type: INT32"]
        images["image history<br>Shape: 6×256×320×3<br>Type: UINT8"]
        step["step_num<br>Shape: 1×1×1×1<br>Type: INT32"]
        time["t<br>Shape: 1×1×1×1<br>Type: INT32"]
    end
    
    state_in["Previous State"] --> policy["RT-1 Policy"]
    policy --> state_out["Updated State"]
    
    state_in -.-> tokens
    state_in -.-> images
    state_in -.-> step
    state_in -.-> time
```

The policy state must be maintained and passed between consecutive inference calls:

| State Component | Shape | Type | Description |
|-----------------|-------|------|-------------|
| action_tokens | 6×11×1×1 | INT32 | Token sequences representing prior actions |
| image | 6×256×320×3 | UINT8 | History of previous 6 images |
| step_num | 1×1×1×1 | INT32 | Current step counter |
| t | 1×1×1×1 | INT32 | Time variable for sequence modeling |

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:498-593]()

## Integration Requirements

When integrating RT-1 with a robot system, ensure:

1. All inputs follow the exact tensor shapes and data types specified above
2. Policy state is properly maintained between inference steps
3. Output actions are appropriately scaled and transformed to match the robot's control system

A typical integration workflow involves:

1. Capturing camera image and formatting to 256×320×3
2. Generating or retrieving language embedding for the instruction
3. Gathering current robot state information
4. Running model inference to get action outputs
5. Converting the normalized action outputs to physical robot commands
6. Updating and storing the policy state for the next inference step

Sources: [trained_checkpoints/rt1main/policy_specs.pbtxt:1-596]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides comprehensive information for developers who want to contribute to the Robotics Transformer (RT-1) project. It covers the contribution process, code style requirements, licensing, and best practices for development. For information about using pre-trained models, see [Model Usage](#4).

## Contribution Process

Contributing to RT-1 involves several steps, from setting up your development environment to submitting your changes for review. The project follows standard GitHub workflows for open source contributions.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["Address Feedback"]
    J --> K["Changes Merged"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

Sources: [CONTRIBUTING.md:20-24]()

### Setting Up Development Environment

Before contributing, set up your development environment:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up pre-commit hooks (if applicable)

## Code Style Guidelines

RT-1 follows the Google Python Style Guide. The project uses pylint for code style enforcement with a custom configuration.

### Pylint Configuration

The project includes a comprehensive `.pylintrc` configuration file that enforces code quality and style consistency.

Key style requirements:

| Style Rule | Configuration |
|------------|---------------|
| Line Length | 80 characters maximum |
| Indentation | 2 spaces |
| Naming Convention | snake_case for functions and variables |
| | CamelCase for classes |
| Import Order | Standard library, then third-party, then project imports |
| Docstrings | Required for public functions and classes |
| Quote Consistency | Enforced within modules |

```mermaid
flowchart LR
    A["Development"] --> B["Linting Check"]
    B --> C{"Passes?"}
    C -->|"Yes"| D["Commit"]
    C -->|"No"| E["Fix Issues"]
    E --> B
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [.pylintrc:1-7](), [.pylintrc:270-286]()

### Function and Class Naming

The project enforces specific naming patterns for different code elements:

| Code Element | Pattern | Example |
|--------------|---------|---------|
| Functions | snake_case | `process_image()` |
| Classes | CamelCase | `TransformerNetwork` |
| Methods | snake_case or camelCase | `get_token()` or `getToken()` |
| Constants | UPPER_CASE | `MAX_TOKENS` |
| Variables | snake_case | `image_tokens` |

Sources: [.pylintrc:205-232]()

## Contributor License Agreement

All contributions to RT-1 must be accompanied by a Contributor License Agreement (CLA).

```mermaid
flowchart TD
    A["Start Contributing"] --> B{"CLA Signed?"}
    B -->|"Yes"| C["Proceed with Contribution"]
    B -->|"No"| D["Sign CLA"]
    D --> E["https://cla.developers.google.com/"]
    E --> C
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Important CLA notes:
- You retain copyright to your contribution
- The CLA gives permission to use and redistribute your contributions
- Generally only needs to be submitted once, even across different Google projects

Sources: [CONTRIBUTING.md:6-17]()

## Code Review Process

All submissions to RT-1, including those from project maintainers, require code review through GitHub pull requests.

### Code Review Workflow

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant R as "Reviewer"
    participant M as "Maintainer"
    
    C->>R: Submit Pull Request
    R->>C: Provide Feedback
    C->>R: Address Feedback
    R->>M: Approve Changes
    M->>C: Merge Contribution
    
    Note over C,M: Multiple review cycles may be needed
```

Sources: [CONTRIBUTING.md:20-24]()

## Community Guidelines

The RT-1 project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). Contributors are expected to adhere to these guidelines in all interactions related to the project.

Sources: [CONTRIBUTING.md:26-29]()

## Testing Guidelines

When contributing to RT-1, ensure your changes include appropriate tests:

1. Run existing tests to verify your changes don't break functionality:
   ```bash
   bazel test //...
   ```
2. Add new tests for any new functionality
3. Ensure tests pass before submitting a pull request

## Code Organization

Understanding the RT-1 codebase structure is essential for effective contribution:

```mermaid
graph TD
    A["robotics_transformer/"] --> B["data/"]
    A --> C["models/"]
    C --> D["transformer_network.py<br>Core transformer architecture"]
    C --> E["film_efficientnet.py<br>Image tokenizer backbone"]
    C --> F["token_learner.py<br>Token compression"]
    A --> G["train/"]
    G --> H["train_lib.py<br>Training utilities"]
    A --> I["config/"]
    I --> J["rt1_model_config.py<br>Model configuration"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
```

When contributing, ensure your changes align with the existing code organization pattern.

## Best Practices for RT-1 Development

When developing for RT-1, follow these best practices:

1. **Modular Design**: Keep components modular and focused on a single responsibility
2. **Comprehensive Documentation**: Add docstrings to all public functions and classes
3. **Type Annotations**: Use Python type annotations for better code clarity
4. **Backward Compatibility**: Maintain compatibility with existing checkpoints when possible
5. **Performance Considerations**: Consider performance implications, especially for inference path
6. **Error Handling**: Implement proper error handling and logging

## Conclusion

Contributing to the RT-1 project involves adhering to specific code style guidelines, following the contribution workflow, and participating in the code review process. By following these guidelines, you can help improve the Robotics Transformer project while maintaining high code quality standards.

For more detailed information about the technical implementation, please refer to the [Technical Reference](#6) section.

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose

This document outlines the process and requirements for contributing to the Robotics Transformer (RT-1) repository. It covers the necessary steps for submitting contributions, licensing requirements, code review process, and community guidelines. For information on code style and formatting standards, see [Code Style and Linting](#5.2). For details about licensing, see [License Information](#5.3).

Sources: [CONTRIBUTING.md:1-4]()

## Contribution Process Overview

The RT-1 project welcomes contributions from the community. Before submitting your code, please familiarize yourself with the contribution workflow and requirements outlined below.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Your Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Sign CLA"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I["Address Feedback"]
    I --> J["PR Merged"]
    
    style A stroke-width:2px
    style J stroke-width:2px
```

Title: RT-1 Contribution Workflow

Sources: [CONTRIBUTING.md:1-29]()

## Contributor License Agreement

All contributions to the RT-1 project must be accompanied by a Contributor License Agreement (CLA). This is a legal document that confirms you're giving permission to use your contribution in the RT-1 project.

### CLA Process

```mermaid
flowchart LR
    A["Prepare Contribution"] --> B["Check CLA Status"]
    B --> C{"Have Valid CLA?"}
    C -->|"No"| D["Sign CLA at https://cla.developers.google.com/"]
    C -->|"Yes"| E["Submit Contribution"]
    D --> E
```

Title: Contributor License Agreement Process

Key points about the CLA:
- You or your employer retain copyright to your contribution
- The CLA simply provides permission to use and redistribute your contributions
- If you've already submitted a CLA for another Google project, you typically don't need to submit a new one

Sources: [CONTRIBUTING.md:6-17]()

## Code Review Process

All submissions to the RT-1 repository, including those from project members, require code review. The project uses GitHub pull requests for this purpose.

### Review Workflow

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant R as "Reviewer"
    participant CI as "CI System"
    
    C->>C: Create Pull Request
    C->>R: Request Review
    activate R
    R->>C: Request Changes/Approve
    deactivate R
    
    C->>C: Address Feedback
    
    C->>CI: Automated Tests Run
    CI->>C: Test Results
    
    R->>C: Final Approval
    C->>C: Merge PR
```

Title: RT-1 Code Review Workflow

Sources: [CONTRIBUTING.md:19-24]()

## Setting Up Your Development Environment

Before contributing, set up your development environment appropriately to ensure smooth contribution process.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Set Up Build Environment"]
    C --> D["Run Tests"]
    D --> E["Create Feature Branch"]
    
    A --> |"git clone https://github.com/google-research/robotics_transformer.git"| A1["Local Repository"]
    B --> |"pip install -r requirements.txt"| B1["Dependencies Installed"]
    C --> |"Install Bazel"| C1["Build Environment Ready"]
    D --> |"bazel test //robotics_transformer/..."| D1["Tests Pass"]
```

Title: RT-1 Development Environment Setup

Sources: [CONTRIBUTING.md:1-29]()

## Pull Request Guidelines

When submitting a pull request to the RT-1 repository, please follow these guidelines:

| Aspect | Guidelines |
|--------|------------|
| **PR Title** | Clear, concise description of the change |
| **Description** | Detailed explanation of changes and motivation |
| **Tests** | Include appropriate tests for new functionality |
| **Documentation** | Update relevant documentation |
| **Commits** | Logical, atomic commits with clear messages |
| **Code Style** | Adhere to project's coding standards |
| **Dependencies** | Minimize new dependencies |

Sources: [CONTRIBUTING.md:19-24]()

## Community Guidelines

The RT-1 project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). These guidelines promote a respectful and productive environment for all contributors.

Key principles include:
- Being respectful and constructive in communications
- Welcoming contributions from everyone
- Focusing on what is best for the community
- Showing empathy towards other community members

```mermaid
mindmap
    root("RT-1 Community Values")
        ("Respectful Communication")
            ("Constructive Feedback")
            ("Clear Documentation")
        ("Inclusive Environment")
            ("Welcoming New Contributors")
            ("Diverse Perspectives")
        ("Technical Excellence")
            ("Code Quality")
            ("Testing Standards")
        ("Collaboration")
            ("Open Discussion")
            ("Shared Goals")
```

Title: RT-1 Community Values and Guidelines

Sources: [CONTRIBUTING.md:26-29]()

## Contribution Best Practices

To ensure your contributions are accepted smoothly, follow these best practices:

1. **Start Small**: Begin with small, focused contributions to familiarize yourself with the codebase and contribution process

2. **Discuss First**: For significant changes, open an issue to discuss your approach before investing substantial time

3. **Test Thoroughly**: Ensure your changes include appropriate tests and don't break existing functionality

4. **Document Changes**: Provide clear documentation for any new features or changes to existing behavior

5. **Follow Existing Patterns**: Maintain consistency with the existing code structure and design patterns

```mermaid
flowchart LR
    A["Identify Issue/Feature"] --> B["Discuss in GitHub Issue"]
    B --> C["Implement Solution"]
    C --> D["Write Tests"]
    D --> E["Update Documentation"]
    E --> F["Submit Pull Request"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Title: Effective Contribution Process

Sources: [CONTRIBUTING.md:1-29]()

## Mapping Between Repository Structure and Contribution Areas

The following diagram illustrates the main components of the RT-1 system and potential areas for contribution:

```mermaid
flowchart TD
    subgraph "RT-1 Repository Structure"
        A["robotics_transformer/"] --> B["train/"]
        A --> C["models/"]
        A --> D["data/"]
        A --> E["inference/"]
        
        B --> B1["training_utils.py"]
        B --> B2["train.py"]
        
        C --> C1["film_efficientnet/"]
        C --> C2["transformer/"]
        C --> C3["tokenizers/"]
        
        D --> D1["tokenizers/"]
        D --> D2["dataset.py"]
        
        E --> E1["policy.py"]
        E --> E2["inference_utils.py"]
    end
    
    style A stroke-width:2px
```

Title: RT-1 Repository Structure for Contributors

This diagram shows the main areas where contributions can be made:
- Training infrastructure (train/)
- Model architectures (models/)
- Data processing and tokenization (data/)
- Inference components (inference/)

Sources: [CONTRIBUTING.md:1-29]()

## Getting Help

If you need assistance with your contribution, there are several avenues for getting help:

1. **GitHub Issues**: For discussing features or reporting bugs
2. **Pull Request Comments**: For specific feedback on your implementation
3. **Project Documentation**: Refer to the wiki and in-code documentation

Remember that clear communication is key when seeking assistance. Provide detailed context and specific questions to help others help you effectively.

Sources: [CONTRIBUTING.md:1-29]()

---

# Page: Code Style and Linting

# Code Style and Linting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)

</details>



## Purpose

This document outlines the code style guidelines and linting configurations used in the Robotics Transformer (RT-1) codebase. Adhering to these standards ensures consistency, readability, and maintainability across the project. For information about how to contribute to the project, see [Contribution Guidelines](#5.1).

## Google Python Style Guide

The RT-1 codebase follows the Google Python Style Guide for code organization, formatting, and documentation practices. The repository includes a custom `.pylintrc` file derived from the canonical Google style guide configuration.

```mermaid
flowchart TD
    A["Developer writes code"] --> B["Run pylint with .pylintrc"]
    B --> C{"Passes linting checks?"}
    C -->|"Yes"| D["Commit code"]
    C -->|"No"| E["Fix style issues"]
    E --> B
```

**Linting Process Flow**

Sources: [.pylintrc:1-7]()

## Pylint Configuration

The repository uses a comprehensive Pylint configuration to enforce code style standards while accommodating project-specific requirements.

```mermaid
flowchart LR
    subgraph "Pylint Configuration"
        direction TB
        config[".pylintrc file"]
        rules["Linting Rules"]
        format["Formatting Rules"]
        naming["Naming Conventions"]
        disabled["Disabled Checks"]
    end
    
    subgraph "Code Entities"
        tf["transformer_network.py"]
        class["class TransformerNetwork"]
        method["def process_tokens()"]
        var["token_learner"]
    end
    
    config --> rules
    config --> format
    config --> naming
    config --> disabled
    
    format --> tf
    format --> class
    format --> method
    naming --> class
    naming --> method
    naming --> var
    disabled --> tf
```

**Pylint Configuration to Code Entity Relationships**

Sources: [.pylintrc:8-35](), [.pylintrc:271-307]()

## Key Configuration Settings

The table below summarizes the most important configuration settings:

| Setting | Value | Description |
|---------|-------|-------------|
| max-line-length | 80 | Maximum characters per line |
| indent-string | '  ' | Uses 2 spaces for indentation |
| indent-after-paren | 4 | Spaces inside hanging lines |
| check-quote-consistency | yes | Enforces consistent quote usage within modules |
| jobs | 4 | Number of parallel processes for linting |

Sources: [.pylintrc:26](), [.pylintrc:271-307](), [.pylintrc:316-321]()

## Naming Conventions

The RT-1 codebase enforces specific naming patterns through regular expressions defined in the pylint configuration:

```mermaid
flowchart TD
    subgraph "RT-1 Naming Conventions"
        M["Module Names"] --> M1["module_name.py"]
        C["Class Names"] --> C1["TransformerNetwork"]
        F["Function Names"] --> F1["process_image()"]
        F --> F2["getActionTokens()"]
        V["Variable Names"] --> V1["token_learner"]
        A["Attribute Names"] --> A1["_internal_state"]
        CONST["Constants"] --> CONST1["MAX_TOKENS"]
    end
```

**RT-1 Naming Convention Examples**

### Module Names
- Pattern: `^(_?[a-z][a-z0-9_]*|__init__)$`
- Example: `rt_transformer.py`, `token_learner.py`

### Class Names
- Pattern: `^_?[A-Z][a-zA-Z0-9]*$`
- Example: `TransformerNetwork`, `TokenLearner`

### Function and Method Names
- Snake case pattern: `process_image()`, `tokenize_input()`
- Camel case allowed: `getActionTokens()`, `processFrame()`
- Special exemptions for test methods

### Variable Names
- Pattern: `^[a-z][a-z0-9_]*$`
- Example: `token_learner`, `image_tokens`

Sources: [.pylintrc:185-240]()

## Disabled Checks

The RT-1 project disables numerous pylint checks to accommodate the project's specific needs. Key disabled checks include:

- too-many-arguments
- too-many-instance-attributes
- too-many-locals
- too-many-branches
- missing-function-docstring (for certain functions)

This allows for complex transformer implementations without excessive warnings.

Sources: [.pylintrc:38-154]()

## Line Length and Formatting

Code lines are limited to 80 characters, with exceptions for:
- URLs
- Import statements
- Type annotation comments

The project uses 2-space indentation throughout, which differs from the PEP 8 standard of 4 spaces but conforms with many Google open-source projects like TensorFlow.

Sources: [.pylintrc:271-307]()

## Docstring Requirements

Docstrings are required for functions and classes with the following exceptions:
- Functions matching the pattern: `(__.*__|main|test.*|.*test|.*Test)$`
- Very short functions (under the docstring-min-length threshold of 10 lines)

Sources: [.pylintrc:236-240]()

## Import Order and Organization

The codebase follows specific import organization rules:

1. Standard library imports first
2. Third-party imports (including absl) second
3. Project-specific imports last

Each import group should be separated by a blank line and sorted alphabetically within its group.

The configuration also specifies deprecated modules that should be avoided.

Sources: [.pylintrc:384-415]()

## Running the Linter

To verify code conformance with the project's style guide, run pylint using the repository's configuration file:

```
pylint --rcfile=.pylintrc your_file.py
```

This ensures consistency across the codebase and helps maintain code quality.

Sources: [.pylintrc:8-26]()

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides a detailed overview of the licensing terms that govern the Robotics Transformer (RT-1) codebase. Understanding these terms is essential for anyone who intends to use, modify, or distribute the RT-1 software and its components.

## License Overview

The Robotics Transformer (RT-1) codebase is licensed under the Apache License, Version 2.0 (the "License"). This is an open-source license that provides users with significant freedoms while establishing clear requirements for usage, modification, and distribution.

```mermaid
flowchart TD
    subgraph "License Structure"
        license["Apache License 2.0"]
        license --> permissions["Permissions"]
        license --> conditions["Conditions"]
        license --> limitations["Limitations"]
    end
    
    subgraph "Permissions"
        permissions --> commercial["Commercial Use"]
        permissions --> modification["Modification"]
        permissions --> distribution["Distribution"]
        permissions --> patent["Patent Use"]
        permissions --> private["Private Use"]
    end
    
    subgraph "Conditions"
        conditions --> licnotice["License Notice"]
        conditions --> copyright["Copyright Notice"]
        conditions --> changes["State Changes"]
    end
    
    subgraph "Limitations"
        limitations --> trademark["No Trademark Rights"]
        limitations --> liability["No Liability"]
        limitations --> warranty["No Warranty"]
    end
```

Sources: [LICENSE:1-202]()

## License Scope and Coverage

The Apache License 2.0 covers all components within the Robotics Transformer repository, including:

1. Source code files
2. Configuration files
3. Documentation
4. Model architectures and implementations
5. Pre-trained model checkpoints (when available)

```mermaid
flowchart LR
    subgraph "RT-1 Repository Components"
        source["Source Code"]
        config["Configuration Files"]
        docs["Documentation"]
        models["Model Architectures"]
        checkpoints["Pre-trained Checkpoints"]
    end
    
    license["Apache License 2.0"] --> source
    license --> config
    license --> docs
    license --> models
    license --> checkpoints
    
    subgraph "Key Protected Files"
        transformer["transformer_network.py"]
        tokenizer["tokenizer.py"]
        policy["rt1_model.py"]
        configs["configs/*.py"]
    end
```

Sources: [LICENSE:9-47]()

## Key License Terms

The following table summarizes the key terms of the Apache License 2.0 as applied to the RT-1 codebase:

| Term | Description |
|------|-------------|
| **Copyright License** | Perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable license to reproduce, modify, display, perform, sublicense, and distribute the Work and Derivative Works |
| **Patent License** | Perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable license to make, use, offer to sell, sell, import, and transfer the Work |
| **Redistribution Requirements** | Include a copy of the License, mark modified files, retain copyright notices, and include attribution notices |
| **Contributions** | Unless explicitly stated otherwise, contributions to the Work are made under the terms of the License |
| **Trademarks** | The License does not grant permission to use trade names or trademarks of the Licensor |
| **Warranty & Liability** | Work is provided "AS IS" without warranties or conditions of any kind; no contributor is liable for damages |

Sources: [LICENSE:67-173]()

## License Compliance Workflow

When using the RT-1 codebase, users must follow certain steps to comply with the Apache License 2.0:

```mermaid
flowchart TD
    start["User Action"] --> use["Use RT-1 Code"]
    use --> modify{{"Modify Code?"}}
    
    modify -->|"No"| redistribute{{"Redistribute?"}}
    modify -->|"Yes"| mark["Mark Changes in Files"]
    mark --> retain["Retain Original Copyright Notices"]
    retain --> redistribute
    
    redistribute -->|"No"| done["No Further Action Required"]
    redistribute -->|"Yes"| include["Include License Copy"]
    include --> notice["Include NOTICE File (if exists)"]
    notice --> attribution["Include Attribution"]
    attribution --> done2["License Compliance Complete"]
```

Sources: [LICENSE:90-129]()

## Code Integration and License Compliance

When integrating RT-1 into your projects, you must adhere to specific requirements:

```mermaid
flowchart LR
    subgraph "RT-1 Components"
        rt1["RT-1 Repository"]
        rt1 --> core["Core Code<br>transformer_network.py"]
        rt1 --> models["Pre-trained Models"]
        rt1 --> configs["Configuration Files"]
    end
    
    subgraph "User Project"
        project["User Project"]
        project --> code["User Code"]
        project --> license_copy["License Copy"]
        project --> notices["Attribution Notices"]
    end
    
    core --> code
    models --> code
    configs --> code
    
    rt1 -.-> license_copy
```

Sources: [LICENSE:90-129]()

## Copyright and Attribution

All copyright notices must be preserved when using or redistributing the RT-1 codebase. The copyright belongs to the original authors of the Robotics Transformer project. No explicit copyright holder is specified in the license file itself, but as the repository is under the Google Research organization, copyright would primarily belong to Google.

## Disclaimer of Warranty and Liability

The Apache License 2.0 includes important disclaimers regarding warranty and liability:

1. **No Warranty**: The RT-1 codebase is provided "AS IS" without warranties of any kind, whether express or implied.
2. **No Liability**: Contributors are not liable for damages arising from the use of the codebase.

These limitations are standard for open-source licenses and users should be aware of them when incorporating RT-1 into critical systems.

Sources: [LICENSE:144-173]()

## Patent Grant and Termination

The Apache License 2.0 includes a specific patent grant that terminates if you initiate patent litigation against any entity alleging that the RT-1 codebase constitutes patent infringement. This provision is designed to discourage patent litigation among users of the codebase.

Sources: [LICENSE:74-88]()

## Contributing to RT-1

When contributing to the RT-1 project, your contributions are automatically licensed under the Apache License 2.0 unless you explicitly state otherwise. This ensures that all contributions to the project remain under the same open-source license.

For more information about the contribution process, see [Contribution Guidelines](#5.1).

Sources: [LICENSE:131-137]()

## Summary

The Robotics Transformer (RT-1) codebase is available under the permissive Apache License 2.0, which allows for broad usage, modification, and distribution rights. Users must comply with the license terms, particularly regarding attribution, copyright notices, and marking changes when redistributing the code or derivative works.

The license provides users with legal protection while encouraging open collaboration and innovation. For the complete license text, refer to the LICENSE file in the root directory of the repository.

Sources: [LICENSE:1-202]()

---

# Page: Technical Reference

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

# Page: Model State Specification

# Model State Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trained_checkpoints/rt1main/variables/variables.data-00000-of-00001](trained_checkpoints/rt1main/variables/variables.data-00000-of-00001)
- [trained_checkpoints/rt1main/variables/variables.index](trained_checkpoints/rt1main/variables/variables.index)

</details>



This document describes the internal state representation maintained by Robotics Transformer (RT-1) models during execution. It covers how state is structured, updated, and utilized within the policy execution framework. For information about model configuration options, see [Configuration Options](#6.2).

## Overview of Model State

The RT-1 policy maintains an internal state that persists across time steps when executing a sequence of actions. This state enables the model to consider historical context when determining the next action, which is crucial for executing complex multi-step tasks based on language instructions.

```mermaid
flowchart TD
    subgraph "RT-1 Policy State"
        direction LR
        action_history["Action History<br>6×11×1×1"]
        image_history["Image History<br>6×256×320×3"]
        step_counter["Step Counter"]
        time_variable["Time Variable"]
        workspace_bounds["Workspace Bounds"]
        gripper_state["Gripper State"]
    end

    subgraph "External Inputs"
        new_image["New Image"]
        language_instruction["Language Instruction"]
        robot_sensors["Robot Sensor Data"]
    end

    subgraph "Policy Execution"
        transformer["Transformer Network"]
        action_generation["Action Generation"]
    end

    external_inputs --> policy_state
    policy_state --> transformer
    transformer --> action_generation
    action_generation --> update_state
    update_state --> policy_state
```

Sources: trained_checkpoints/rt1main/variables/variables.index

## State Components

The RT-1 model state consists of several key components that work together to provide temporal context for decision making:

| Component | Description | Dimensions | Purpose |
|-----------|-------------|------------|---------|
| Action History | Record of previous actions | 6×11×1×1 | Enables action sequence coherence |
| Image History | Buffer of recent images | 6×256×320×3 | Provides visual context over time |
| Step Counter | Current step in episode | Scalar | Tracks temporal progression |
| Time Variables | Timing information | Scalar | Manages time-dependent behaviors |
| Workspace Bounds | Robot workspace limits | Vector | Constrains actions to valid space |
| Gripper State | Current gripper position | Scalar/Vector | Tracks end effector state |

Sources: trained_checkpoints/rt1main/variables/variables.index

## State Lifecycle

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> Initialize
    Initialize --> Execute
    Execute --> Update
    Update --> Execute
    Update --> Terminate
    Terminate --> [*]
    
    state Initialize {
        direction LR
        init_action_history["Initialize<br>Action History"]
        init_image_history["Initialize<br>Image History"]
        init_counters["Reset Counters"]
        init_action_history --> init_image_history
        init_image_history --> init_counters
    }
    
    state Execute {
        direction LR
        process_inputs["Process Inputs"]
        generate_action["Generate Action"]
        process_inputs --> generate_action
    }
    
    state Update {
        direction LR
        update_action_history["Update<br>Action History"]
        update_image_history["Update<br>Image History"]
        increment_counters["Increment<br>Counters"]
        update_action_history --> update_image_history
        update_image_history --> increment_counters
    }
```

Sources: trained_checkpoints/rt1main/variables/variables.index

### State Initialization

When a new task begins, the model state is initialized:
- Action history is set to a default or empty sequence
- Image history buffer is filled with initial observations or zeros
- Step counter is reset to zero
- Time variables are initialized based on the current time or to zero
- Workspace bounds and gripper state are set to current robot configuration

### State Update

After each action execution, the state is updated:
1. The executed action is appended to the action history (oldest action may be discarded)
2. The new observation is added to the image history buffer
3. Step counter is incremented
4. Time variables are updated based on elapsed time
5. Workspace bounds and gripper state are updated if necessary

## State Structure in RT-1 Implementation

The following diagram shows how the model state components map to the implementation in the RT-1 codebase:

```mermaid
classDiagram
    class PolicyState {
        +action_tokens: Tensor[6×11×1×1]
        +image_history: Tensor[6×256×320×3]
        +step_counter: int
        +time_variable: float
        +workspace_bounds: Vector
        +gripper_state: float or Vector
        +initialize()
        +update(new_observation, executed_action)
    }
    
    class TransformerNetwork {
        +process_inputs(observation, instruction, state)
        +generate_action()
    }
    
    class TokenLearner {
        +process_tokens(image_tokens)
    }
    
    class FilmEfficientNet {
        +encode_image(image)
    }
    
    PolicyState --> TransformerNetwork: provides context
    TransformerNetwork --> TokenLearner: processes tokens
    TokenLearner --> FilmEfficientNet: encodes images
```

Sources: trained_checkpoints/rt1main/variables/variables.index

## State Data Flow During Inference

```mermaid
flowchart LR
    subgraph "Input Processing"
        image["Current Image<br>256×320×3"]
        instruction["Language Instruction"]
        robot_state["Current Robot State"]
    end
    
    subgraph "Policy State"
        direction TB
        action_history["Action History"]
        image_history["Image History"]
        counters["Counters & Timing"]
    end
    
    subgraph "Model Components"
        direction TB
        encoder["Image Encoder<br>FilmEfficientNet"]
        token_learner["Token Learner"]
        transformer["Transformer Network"]
    end
    
    subgraph "Action Output"
        world_vector["World Vector<br>3D, range: [-1,1]"]
        rotation["Rotation Delta<br>3D, range: [-π/2,π/2]"]
        gripper["Gripper Control<br>1D, range: [-1,1]"]
        base["Base Movement<br>2D vector + rotation"]
    end
    
    image --> encoder
    encoder --> token_learner
    token_learner --> transformer
    instruction --> transformer
    robot_state --> transformer
    
    policy_state --> transformer
    transformer --> action_output
    
    action_output --> update["Update State"]
    update --> policy_state
```

Sources: trained_checkpoints/rt1main/variables/variables.index

## State Usage During Training vs Inference

The model state serves different purposes during training compared to inference:

| Phase | State Usage | State Persistence |
|-------|-------------|------------------|
| Training | State is used to capture temporal dependencies and enable learning of sequential patterns | Reset at episode boundaries; may be artificially manipulated for data augmentation |
| Inference | State provides continuous context for the deployed model to execute coherent action sequences | Maintained throughout task execution; only reset when starting a new task |

Sources: trained_checkpoints/rt1main/variables/variables.index

## Checkpoint State Loading

When loading a pre-trained checkpoint, the model state variables are initialized from the checkpoint file. This ensures that the model starts with the weights learned during training, but the runtime state (action history, image history, etc.) is still initialized fresh for each new task.

```mermaid
flowchart TD
    subgraph "Checkpoint Loading"
        checkpoint["Checkpoint File<br>(variables.data + variables.index)"]
        model_weights["Model Weights"]
        initial_state["Initial State Template"]
    end
    
    subgraph "Runtime Initialization"
        new_policy_state["New Policy State"]
        first_observation["First Observation"]
        language_instruction["Language Instruction"]
    end
    
    checkpoint --> model_weights
    checkpoint --> initial_state
    model_weights --> new_policy_state
    initial_state --"Structure Only"--> new_policy_state
    first_observation --> new_policy_state
    language_instruction --> new_policy_state
```

Sources: trained_checkpoints/rt1main/variables/variables.index

## Implementation Notes

- The model state is implemented in TensorFlow and consists of variable tensors that are updated during execution
- The state is maintained by the policy class and passed to the transformer network during forward passes
- Checkpoints store the learned parameters but not the runtime state values
- The state dimensions (e.g., 6×256×320×3 for image history) indicate that RT-1 typically maintains context for 6 time steps

Sources: trained_checkpoints/rt1main/variables/variables.index

## Integration with Input Processing

The model state interacts closely with the input processing pipeline:

```mermaid
flowchart LR
    subgraph "State Components"
        action_history["Action History"]
        image_history["Image History"]
        step_counter["Step Counter"]
    end
    
    subgraph "Input Processing Pipeline"
        image_tokenizer["Image Tokenizer"]
        token_compressor["Token Compressor"]
        instruction_processor["Instruction Processor"]
    end
    
    subgraph "Transformer Network"
        attention_mechanism["Attention Mechanism"]
        feed_forward["Feed Forward Layers"]
        output_layer["Output Layer"]
    end
    
    image_history --> image_tokenizer
    image_tokenizer --> token_compressor
    token_compressor --> attention_mechanism
    
    instruction_processor --> attention_mechanism
    action_history --> attention_mechanism
    step_counter --> attention_mechanism
    
    attention_mechanism --> feed_forward
    feed_forward --> output_layer
    output_layer --> new_action["New Action"]
    new_action --> action_history
```

Sources: trained_checkpoints/rt1main/variables/variables.index

## Conclusion

The RT-1 model state specification defines how temporal context is maintained during policy execution. This state is crucial for enabling the model to execute complex, multi-step tasks based on language instructions by maintaining awareness of the history of observations and actions. The state is maintained across time steps and provides the transformer network with the context needed to generate coherent action sequences.

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/transformer_mixin.gin](configs/transformer_mixin.gin)

</details>



This document details the various configuration options available for the Robotics Transformer (RT-1) system. These settings determine the architecture, capacity, and behavior of the transformer network that forms the core of RT-1. For information about the model's internal state representation, see [Model State Specification](#6.1).

## Gin Configuration Framework

RT-1 utilizes Gin, a lightweight dependency injection framework for Python, to configure its components. Gin allows for the specification of parameters for Python classes and functions via configuration files.

```mermaid
flowchart TD
    subgraph "Configuration System"
        gin["Gin Configuration Framework"] --> files["Configuration Files (.gin)"]
        files --> transformerConfig["transformer_mixin.gin<br>Core transformer settings"]
        files --> otherConfigs["Other Configuration Files<br>(Model variants, environments, etc.)"]
    end
    
    transformerConfig --> params["Parameters Injection"]
    otherConfigs --> params
    
    params --> model["RT-1 Model Instantiation"]
```

Sources: [configs/transformer_mixin.gin:1-4]()

## TransformerNetwork Configuration Parameters

The primary configuration file for RT-1's transformer network is `transformer_mixin.gin`. This file defines the parameters for the `TransformerNetwork` class, which is the central component responsible for processing tokenized inputs and generating robot control actions.

### Core Architecture Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_layers` | 8 | Number of transformer layers in the network |
| `layer_size` | 128 | Dimensionality of each transformer layer |
| `num_heads` | 8 | Number of attention heads in each transformer layer |
| `feed_forward_size` | 512 | Size of the feed-forward networks within transformer layers |
| `dropout_rate` | 0.1 | Dropout rate applied for regularization during training |
| `vocab_size` | 256 | Size of the vocabulary for tokenization |
| `token_embedding_size` | 512 | Dimension of the token embeddings |
| `time_sequence_length` | 6 | Length of the temporal sequence processed by the model |
| `crop_size` | Variable | Size of the image crop for processing (defined in other configs) |
| `action_order` | Variable | Order of actions for the robot (defined in other configs) |
| `use_token_learner` | True | Whether to use the token learner component |

Sources: [configs/transformer_mixin.gin:10-22]()

## Optimizer Configuration

RT-1 uses the Adam optimizer for training the transformer network with the following parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `learning_rate` | 0.0001 | Learning rate for the actor network |

Sources: [configs/transformer_mixin.gin:6-6](), [configs/transformer_mixin.gin:23-24]()

## Configuration-to-Code Entity Mapping

The following diagram illustrates how configuration parameters from the Gin config file map to code entities in the RT-1 codebase:

```mermaid
flowchart LR
    subgraph "Gin Configuration"
        config["configs/transformer_mixin.gin"]
    end
    
    subgraph "Code Entities"
        tn["robotics_transformer.transformer_network.TransformerNetwork"]
        adam["tf.keras.optimizers.Adam"]
        
        subgraph "Global Constants"
            seq["SEQUENCE_LENGTH = 6"]
            lr["LEARNING_RATE_ACTOR = 0.0001"]
        end
        
        subgraph "Network References"
            actor["ACTOR_NETWORK"]
            optimizer["ACTOR_OPTIMIZER"]
        end
    end
    
    config --> tn
    config --> adam
    config --> seq
    config --> lr
    
    tn --> actor
    adam --> optimizer
    seq --> tn
    lr --> adam
```

Sources: [configs/transformer_mixin.gin:1-28]()

## Integration with RT-1 Architecture

This diagram shows how the configured components integrate with the RT-1 system architecture:

```mermaid
flowchart TD
    subgraph "Inputs"
        img["Image Input<br>256×320×3"] 
        nlp["Natural Language<br>Instruction"]
        state["Robot State"]
    end
    
    subgraph "RT-1 Core Components"
        imgtoken["Image Tokenizer<br>Film Efficient Net"]
        
        subgraph "Token Learner (use_token_learner: True)"
            toklearn["Token Compression"]
        end
        
        subgraph "TransformerNetwork"
            layers["num_layers: 8"]
            size["layer_size: 128"]
            heads["num_heads: 8"]
            ff["feed_forward_size: 512"]
            drop["dropout_rate: 0.1"]
            vocab["vocab_size: 256"]
            embed["token_embedding_size: 512"]
            seq["time_sequence_length: 6"]
        end
    end
    
    subgraph "Output"
        actions["Robot Control Actions"]
    end
    
    img --> imgtoken
    imgtoken --> toklearn
    toklearn --> layers
    nlp --> layers
    state --> layers
    
    layers --> size --> heads --> ff --> drop --> vocab --> embed --> seq --> actions
```

Sources: [configs/transformer_mixin.gin:10-22]()

## Parameter Modification Guidelines

### Architecture Sizing

The transformer network's capacity can be adjusted through several parameters:

- `num_layers`: More layers increase model depth and capacity to learn complex patterns
- `layer_size`: Larger layer size provides more representational capacity
- `num_heads`: More attention heads allow the model to focus on different aspects of the input
- `feed_forward_size`: Larger feed-forward networks improve the model's ability to process information

Increasing these values generally results in a more powerful model but requires more computational resources and training data.

### Regularization Control

- `dropout_rate`: Controls the amount of regularization during training
  - Higher values (e.g., 0.2-0.3) provide stronger regularization against overfitting
  - Lower values allow the model to make more use of all parameters

### Sequence Processing

- `time_sequence_length`: Set to 6 by default, determines how many timesteps the model considers
  - Longer sequences provide more temporal context but increase computational requirements
  - This value should be adjusted based on the temporal dependencies in your robotic tasks

### Token Learning

- `use_token_learner`: When set to `True`, enables the Token Learner module
  - This component compresses tokens from the image tokenizer for more efficient processing
  - Setting to `False` would bypass token compression but might preserve more visual information

## Actor-Critic Structure

The configuration defines the transformer network as the `ACTOR_NETWORK` with an Adam optimizer as the `ACTOR_OPTIMIZER`, indicating that RT-1 uses an actor-based approach for robot control.

```mermaid
flowchart LR
    subgraph "RT-1 Policy Components"
        actor["ACTOR_NETWORK<br>TransformerNetwork"]
        optimizer["ACTOR_OPTIMIZER<br>Adam(learning_rate=0.0001)"]
    end
    
    actor --> policy["Robot Policy"]
    optimizer --> training["Training Process"]
    
    policy --> actions["Robot Control Actions"]
    training --> actor
```

Sources: [configs/transformer_mixin.gin:26-27]()

## External References

Some configuration parameters reference values defined in other files:

- `crop_size`: Referenced as `%CROP_SIZE`
- `action_order`: Referenced as `%ACTION_ORDER`

These values are defined in other configuration files specific to different model variants or deployment environments.

Sources: [configs/transformer_mixin.gin:19-20]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [trained_checkpoints/rt1main/assets/metadata.textproto](trained_checkpoints/rt1main/assets/metadata.textproto)

</details>



This document explains how large model files and other data assets are managed within the Robotics Transformer (RT-1) repository. It covers the Git Large File Storage (LFS) configuration, checkpoint file organization, and best practices for working with the large model files necessary for robot control.

## Git Large File Storage Configuration

The RT-1 repository uses Git Large File Storage (LFS) to efficiently manage large files, primarily model checkpoints that can exceed several gigabytes in size. Git LFS replaces large files with text pointers in the Git repository while storing the actual file contents on a remote server.

### Git LFS Architecture for RT-1

```mermaid
flowchart TD
    subgraph "RT1_Repository_Structure"
        gitattributes[".gitattributes"]
        lfs_pointers["LFS Pointer Files<br>*.data*"]
        trained_checkpoints["trained_checkpoints/"]
    end
    
    subgraph "LFS_Storage_Server"
        rt1main_data["rt1main/variables/variables.data-*"]
        rt1multirobot_data["rt1multirobot/variables/variables.data-*"]
        rt1simreal_data["rt1simreal/variables/variables.data-*"]
    end
    
    gitattributes -- "Configures" --> lfs_pointers
    lfs_pointers -- "Points to" --> rt1main_data
    lfs_pointers -- "Points to" --> rt1multirobot_data
    lfs_pointers -- "Points to" --> rt1simreal_data
    
    trained_checkpoints -- "Contains" --> lfs_pointers
```

The repository's `.gitattributes` file specifies that files with the `.data*` extension should be handled by Git LFS:

```
*.data* filter=lfs diff=lfs merge=lfs -text
```

This configuration ensures that large model checkpoint files are stored outside the main Git repository while maintaining version control capabilities.

Sources: [.gitattributes:1-2]()

## Checkpoint File Structure

RT-1 provides three pre-trained model variants, each stored following the TensorFlow SavedModel format. Each checkpoint is organized in a structured directory hierarchy:

### RT-1 Checkpoint Directory Structure

```mermaid
flowchart TD
    root["trained_checkpoints/"]
    
    root --> rt1main["rt1main/"]
    root --> rt1multirobot["rt1multirobot/"]
    root --> rt1simreal["rt1simreal/"]
    
    rt1main --> assets_main["assets/"]
    rt1main --> variables_main["variables/"]
    rt1main --> saved_model_main["saved_model.pb"]
    
    assets_main --> metadata_main["metadata.textproto"]
    
    variables_main --> variables_data["variables.data-00000-of-00001<br>(LFS-managed)"]
    variables_main --> variables_index["variables.index"]
    
    rt1multirobot --> assets_multi["assets/"]
    rt1multirobot --> variables_multi["variables/"]
    rt1multirobot --> saved_model_multi["saved_model.pb"]
    
    rt1simreal --> assets_sim["assets/"]
    rt1simreal --> variables_sim["variables/"]
    rt1simreal --> saved_model_sim["saved_model.pb"]
```

Each model checkpoint directory contains:
- `assets/metadata.textproto`: Contains metadata about the model training
- `variables/variables.data-*`: Large binary files containing model weights (LFS-tracked)
- `variables/variables.index`: Index file for the variables
- `saved_model.pb`: Serialized TensorFlow model graph definition

Sources: [trained_checkpoints/rt1main/assets/metadata.textproto:1-3]()

## Checkpoint Metadata

Each trained checkpoint includes metadata in the `assets/metadata.textproto` file:

```
xmanager_id: 47030250
xmanager_wid: 1
```

This metadata provides tracking information for the model's training run. The `xmanager_id` and `xmanager_wid` fields reference Google's internal experiment tracking system entries.

Sources: [trained_checkpoints/rt1main/assets/metadata.textproto:1-3]()

## Working with LFS-Managed Files

When working with the Robotics Transformer repository, follow these recommended practices for handling the large model files:

### RT-1 File Management Workflow

```mermaid
flowchart LR
    subgraph "RT1_File_Management_Workflow"
        install["Install Git LFS<br>git lfs install"]
        clone["Clone Repository<br>git clone https://github.com/google-research/robotics_transformer"]
        fetch["Fetch Specific Model<br>git lfs fetch --include='trained_checkpoints/rt1main/**'"]
        checkout["Check Out Files<br>git checkout trained_checkpoints/rt1main"]
    end
    
    install --> clone --> fetch --> checkout
```

### Git LFS Commands for RT-1

| Command | Purpose | Example |
|---------|---------|---------|
| `git lfs install` | Set up Git LFS | `git lfs install` |
| `git clone` | Clone the repository | `git clone https://github.com/google-research/robotics_transformer` |
| `git lfs fetch` | Download LFS files | `git lfs fetch --include="trained_checkpoints/rt1main/**/*.data*"` |
| `git lfs pull` | Update LFS files | `git lfs pull` |
| `git lfs ls-files` | List LFS-tracked files | `git lfs ls-files` |

By selectively fetching only the needed checkpoint files, you can minimize bandwidth and storage requirements when working with the RT-1 repository.

Sources: [.gitattributes:1-2]()

## Checkpoint Loading Process

When using RT-1 for inference, you need to ensure the LFS-managed model files are properly fetched before loading the checkpoint. The general workflow is:

1. Install Git LFS if not already available
2. Clone the repository
3. Fetch the specific checkpoint files you need (e.g., rt1main)
4. Load the checkpoint using TensorFlow's SavedModel API

This process ensures you have all necessary model files locally without downloading all available checkpoints, which can save significant disk space when you only need to work with one specific model variant.

Sources: [.gitattributes:1-2](), [trained_checkpoints/rt1main/assets/metadata.textproto:1-3]()