<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robotics_transformer · page 3 Pre-trained Models · fetched 2026-11-24 -->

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

