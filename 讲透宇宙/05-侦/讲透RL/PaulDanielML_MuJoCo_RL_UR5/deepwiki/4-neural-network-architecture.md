<!-- source: DeepWiki mcp.deepwiki.com · repo PaulDanielML/MuJoCo_RL_UR5 · page 4 Neural Network Architecture · fetched 2026-12-07 -->

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules.py](Modules.py)

</details>



This document details the neural network architectures used for reinforcement learning in the MuJoCo_RL_UR5 robotic grasping system. It covers the core network designs, their components, and how they're structured to process visual input and determine optimal grasping actions.

For information about how these networks are used within specific reinforcement learning agents, see [Reinforcement Learning Agents](#5).

## 1. Architecture Overview

The system employs a specialized neural network architecture inspired by ResNet, adapted specifically for visual-based robotic grasping. The architecture follows a modular design with two main components:

1. **Perception Module**: Processes RGB-D images to extract high-level visual features
2. **Grasping Module**: Transforms these features into action predictions (pixel coordinates and rotation)

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input: RGB-D Image<br>(4 channels)"] --> PM["Perception_Module"]
        PM --> GM["Grasping_Module"]
        GM --> Output["Output: Action Map<br>(pixel coordinates + rotation)"]
    end
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
    style PM fill:white,stroke:black
    style GM fill:white,stroke:black
```

The architecture has three main variants, each serving different purposes within the reinforcement learning system:

| Network Variant | Purpose | Output Type |
|----------------|---------|-------------|
| `RESNET()` | Standard Q-Network | Sigmoid activation (0-1 values) |
| `POLICY_RESNET()` | Policy network | Raw values (no activation) |
| `MULTIDISCRETE_RESNET(n)` | Multi-discrete action space | Multiple action channels |

Sources: [Modules.py:300-311]()

## 2. Perception Module

The Perception Module is responsible for extracting meaningful features from the input RGB-D images. It progressively reduces spatial dimensions while increasing the feature channels, effectively compressing the visual information into a rich feature representation.

```mermaid
flowchart LR
    Input["RGB-D<br>Input"] --> C1["Conv 3×3<br>(4→64)"]
    C1 --> MP1["MaxPool<br>3×3"]
    MP1 --> RB1["ResBlock<br>(64→128)"]
    RB1 --> MP2["MaxPool<br>3×3"]
    MP2 --> RB2["ResBlock<br>(128→256)"]
    RB2 --> RB3["ResBlock<br>(256→512)"]
    RB3 --> Output["Feature Map<br>(512 channels)"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

### Implementation Details

The Perception Module consists of:
- An initial 3×3 convolutional layer that expands the 4-channel input (RGB-D) to 64 feature channels
- Max pooling layers to reduce spatial dimensions
- Three residual blocks that progressively increase the feature depth from 64 to 512 channels

Sources: [Modules.py:159-193]()

## 3. Grasping Module

The Grasping Module transforms the feature representation from the Perception Module into action predictions. It expands the spatial dimensions back to a resolution suitable for pixel-wise prediction while reducing the feature depth.

### Standard Grasping Module

```mermaid
flowchart LR
    Input["Feature Map<br>(512 channels)"] --> RB1["ResBlock<br>(512→256)"]
    RB1 --> RB2["ResBlock<br>(256→128)"]
    RB2 --> UP1["Upsample<br>(2×)"]
    UP1 --> RB3["ResBlock<br>(128→64)"]
    RB3 --> UP2["Upsample<br>(2×)"]
    UP2 --> C1["Conv 1×1<br>(64→1)"]
    C1 --> SIG["Sigmoid<br>(optional)"]
    SIG --> Output["Action Map<br>(1 channel)"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

This module takes the dense feature representation (512 channels) and:
- Gradually reduces feature depth through residual blocks
- Increases spatial dimensions with bilinear upsampling
- Produces a single-channel output map that represents grasp quality scores for each pixel
- Optionally applies sigmoid activation to constrain values between 0 and 1

Sources: [Modules.py:196-240]()

### Multi-Discrete Grasping Module

The multi-discrete variant is similar to the standard module but produces multiple output channels to handle discrete action spaces for different grasp parameters:

```mermaid
flowchart LR
    Input["Feature Map<br>(512 channels)"] --> RB1["ResBlock<br>(512→256)"]
    RB1 --> RB2["ResBlock<br>(256→128)"]
    RB2 --> UP1["Upsample<br>(2×)"]
    UP1 --> RB3["ResBlock<br>(128→64)"]
    RB3 --> UP2["Upsample<br>(2×)"]
    UP2 --> C1["Conv 1×1<br>(64→N)"]
    C1 --> SIG["Sigmoid<br>(optional)"]
    SIG --> Output["Action Maps<br>(N channels)"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

The key difference is that the final convolutional layer outputs N channels instead of 1, where N corresponds to the number of discrete action dimensions (e.g., different rotation angles).

Sources: [Modules.py:243-298]()

## 4. Residual Block Implementation

Both the Perception and Grasping Modules utilize residual blocks based on the ResNet architecture. These blocks help with training deeper networks by allowing gradient flow through skip connections.

```mermaid
flowchart LR
    Input["Input"] --> |"Main Path"| C1["Conv 3×3"]
    C1 --> BN1["BatchNorm"]
    BN1 --> RELU1["ReLU"]
    RELU1 --> C2["Conv 3×3"]
    C2 --> BN2["BatchNorm"]
    
    Input --> |"Skip Path"| SKP{"inplanes != planes?"}
    SKP -->|"Yes"| C3["Conv 1×1"]
    SKP -->|"No"| ID["Identity"]
    
    C3 --> ADD["Addition"]
    ID --> ADD
    BN2 --> ADD
    
    ADD --> RELU2["ReLU"]
    RELU2 --> Output["Output"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

Each BasicBlock consists of:
- Two 3×3 convolutional layers with batch normalization and ReLU activation
- A skip connection that either passes the input directly or transforms it with a 1×1 convolution when the number of channels changes
- Addition of the main path and skip path followed by ReLU activation

Sources: [Modules.py:92-142](), [Modules.py:145-156]()

## 5. Network Variants and Factory Functions

The codebase provides three factory functions that assemble complete networks from the modular components:

### Relationship to Code Components

```mermaid
classDiagram
    class Perception_Module {
        +C1: Conv2d(4, 64)
        +MP1: MaxPool2d
        +RB1: BasicBlock(64, 128)
        +MP2: MaxPool2d
        +RB2: BasicBlock(128, 256)
        +RB3: BasicBlock(256, 512)
        +forward(x, verbose)
    }
    
    class Grasping_Module {
        +RB1: BasicBlock(512, 256)
        +RB2: BasicBlock(256, 128)
        +UP1: UpsamplingBilinear2d
        +RB3: BasicBlock(128, 64)
        +UP2: UpsamplingBilinear2d
        +C1: Conv2d(64, 1)
        +forward(x, verbose)
    }
    
    class Grasping_Module_multidiscrete {
        +RB1: BasicBlock(512, 256)
        +RB2: BasicBlock(256, 128)
        +UP1: UpsamplingBilinear2d
        +RB3: BasicBlock(128, 64)
        +UP2: UpsamplingBilinear2d
        +C1: Conv2d(64, act_dim_2)
        +forward(x, verbose)
    }
    
    class FactoryFunctions {
        +RESNET()
        +POLICY_RESNET()
        +MULTIDISCRETE_RESNET(n)
    }
    
    FactoryFunctions --> Perception_Module : uses
    FactoryFunctions --> Grasping_Module : uses
    FactoryFunctions --> Grasping_Module_multidiscrete : uses
```

The factory functions provide a convenient way to instantiate complete network architectures:

1. **RESNET()**: Creates a network with sigmoid activation for Q-learning
   ```python
   def RESNET():
       return nn.Sequential(Perception_Module(), Grasping_Module())
   ```

2. **POLICY_RESNET()**: Creates a network without sigmoid activation for policy gradient methods
   ```python
   def POLICY_RESNET():
       return nn.Sequential(Perception_Module(), Grasping_Module(output_activation=None))
   ```

3. **MULTIDISCRETE_RESNET(n)**: Creates a network with multiple output channels for multi-discrete action spaces
   ```python
   def MULTIDISCRETE_RESNET(number_actions_dim_2):
       return nn.Sequential(
           Perception_Module(), 
           Grasping_Module_multidiscrete(act_dim_2=number_actions_dim_2)
       )
   ```

Sources: [Modules.py:300-311]()

## 6. Processing Pipeline

The neural networks in this system transform a 4-channel RGB-D image into action predictions through a series of data transformations:

```mermaid
flowchart TD
    Input["RGB-D Image<br>(H×W×4)"] --> Norm["Normalize<br>(Transform_Image)"]
    Norm --> PM["Perception_Module"]
    PM --> FM["Feature Map<br>(H/4×W/4×512)"]
    FM --> GM["Grasping_Module"]
    GM --> Out["Action Map<br>(H×W×N)"]
    Out --> Act["Action Selection<br>(argmax or sampling)"]
    Act --> XYR["(x, y, rotation)<br>coordinates"]
    
    style Input fill:white,stroke:black
    style XYR fill:white,stroke:black
```

The full pipeline includes:
1. Image normalization using precalculated means and standard deviations
2. Feature extraction by the Perception Module
3. Action prediction by the Grasping Module
4. Action selection based on the predicted quality map

Sources: [Modules.py:16-17](), [Modules.py:20-25]()

## 7. Network Parameters and Size

The neural network architecture is relatively lightweight for a vision-based system but still contains millions of parameters. The `count_parameters` utility function provides a breakdown of parameters per module:

```python
def count_parameters(model):
    table = PrettyTable(["Modules", "Parameters"])
    total_params = 0
    for name, parameter in model.named_parameters():
        if not parameter.requires_grad:
            continue
        param = parameter.numel()
        table.add_row([name, param])
        total_params += param
    print(table)
    print(f"Total Trainable Params: {total_params} ({total_params/1000000:.2f}M)")
```

A typical RESNET() model contains approximately 6-8 million trainable parameters, with most parameters concentrated in the residual blocks of the Perception Module.

Sources: [Modules.py:314-324]()

## 8. Relationship with RL Agents

These neural network architectures serve as function approximators within the reinforcement learning agents. The specific network variant used depends on the RL algorithm:

| Agent Type | Network Used | Purpose |
|------------|--------------|---------|
| DQN Agent | RESNET() | Approximates Q-values for state-action pairs |
| REINFORCE Agent | POLICY_RESNET() | Represents policy for selecting actions |
| Multidiscrete Agent | MULTIDISCRETE_RESNET(n) | Handles multiple discrete action dimensions |

For more details on how these networks are integrated into the respective RL agents, see [Reinforcement Learning Agents](#5).

Sources: [Modules.py:300-311]()

---

