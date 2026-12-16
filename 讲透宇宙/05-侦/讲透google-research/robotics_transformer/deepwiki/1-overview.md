<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robotics_transformer · page 1 Overview · fetched 2026-11-24 -->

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

