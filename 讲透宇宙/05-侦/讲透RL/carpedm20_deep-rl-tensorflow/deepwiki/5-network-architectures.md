<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 5 Network Architectures · fetched 2026-12-07 -->

# Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/cnn.py](networks/cnn.py)
- [networks/mlp.py](networks/mlp.py)
- [networks/network.py](networks/network.py)

</details>



This document covers the neural network implementations in the deep-rl-tensorflow framework, including the base Network class, CNN and MLP architectures, and the different output types (normal and dueling networks). For information about how networks integrate with agents during training, see [Deep Q-Network Implementation](#4). For environment-specific network selection, see [Environment Types](#6).

## Overview

The framework implements a modular network architecture system that supports different neural network types and output configurations. All networks inherit from a base `Network` class and implement specific architectures optimized for different environment types.

```mermaid
graph TD
    NetworkBase["Network (Base Class)"] --> MLPSmall["MLPSmall"]
    NetworkBase --> CNN["CNN"]
    
    NetworkBase --> OutputOps["build_output_ops()"]
    OutputOps --> NormalOutput["Normal Output"]
    OutputOps --> DuelingOutput["Dueling Output"]
    
    CNN --> NatureHeader["Nature Header"]
    CNN --> NIPSHeader["NIPS Header"]
    
    MLPSmall --> LinearLayers["Linear Layers"]
    NatureHeader --> Conv2DLayers["Conv2D + Linear"]
    NIPSHeader --> Conv2DLayers
    
    NormalOutput --> QValues["Q-Values"]
    DuelingOutput --> ValueStream["Value Stream"]
    DuelingOutput --> AdvantageStream["Advantage Stream"]
```

Sources: [networks/network.py:5-92](), [networks/cnn.py:7-70](), [networks/mlp.py:6-50]()

## Base Network Class

The `Network` base class provides common functionality for all network implementations, including output layer construction, variable management, and network copying operations.

### Core Components

The base class manages several key components:

- **Variable Storage**: The `var` dictionary stores all trainable parameters for weight copying between networks
- **Output Operations**: Handles both normal and dueling network output types
- **Copy Operations**: Enables parameter copying between prediction and target networks
- **Action Calculation**: Provides methods for computing actions and Q-values

```mermaid
graph LR
    Network["Network"] --> VarDict["var{}"]
    Network --> CopyOp["copy_op"]
    Network --> Inputs["inputs"]
    Network --> Outputs["outputs"]
    
    VarDict --> Weights["Weights & Biases"]
    CopyOp --> TargetUpdate["Target Network Update"]
    Inputs --> Observations["State Observations"]
    Outputs --> Actions["Action Selection"]
    Outputs --> QValues["Q-Value Estimation"]
```

Sources: [networks/network.py:5-11](), [networks/network.py:64-78]()

## Output Types

The framework supports two main output architectures controlled by the `network_output_type` parameter:

### Normal Output

Normal output implements standard Q-learning where the network directly outputs Q-values for each action.

```mermaid
graph LR
    InputLayer["Input Layer"] --> LinearOut["Linear Layer"]
    LinearOut --> QValues["Q-Values [batch_size, num_actions]"]
    QValues --> ActionSelection["argmax() → Selected Action"]
```

The implementation creates a single linear output layer:

Sources: [networks/network.py:16-19]()

### Dueling Network Architecture

Dueling networks decompose Q-values into state value and action advantage streams, following the approach from "Dueling Network Architectures for Deep Reinforcement Learning".

```mermaid
graph TD
    InputLayer["Input Layer"] --> ValueStream["Value Stream"]
    InputLayer --> AdvantageStream["Advantage Stream"]
    
    ValueStream --> ValueHidden["Value Hidden Layers"]
    ValueStream --> StateValue["State Value V(s)"]
    
    AdvantageStream --> AdvantageHidden["Advantage Hidden Layers"]
    AdvantageStream --> ActionAdvantages["Action Advantages A(s,a)"]
    
    StateValue --> Combination["V(s) + A(s,a) - mean(A(s,a))"]
    ActionAdvantages --> Combination
    Combination --> QValues["Final Q-Values"]
```

The dueling implementation uses average dueling combination:
- Q(s,a) = V(s) + A(s,a) - mean(A(s,a))

Sources: [networks/network.py:20-57]()

## CNN Implementation

The `CNN` class implements convolutional neural networks for visual environments like Atari games. It supports two header architectures: Nature and NIPS.

### Network Headers

#### Nature Architecture
The Nature header follows the DQN architecture from "Human-level control through deep reinforcement learning":

| Layer | Type | Filters | Kernel Size | Stride | Output |
|-------|------|---------|-------------|--------|--------|
| l1 | Conv2D | 32 | 8×8 | 4×4 | Feature maps |
| l2 | Conv2D | 64 | 4×4 | 2×2 | Feature maps |
| l3 | Conv2D | 64 | 3×3 | 1×1 | Feature maps |
| l4 | Linear | - | - | - | 512 units |

#### NIPS Architecture
The NIPS header uses a lighter architecture from earlier DQN papers:

| Layer | Type | Filters | Kernel Size | Stride | Output |
|-------|------|---------|-------------|--------|--------|
| l1 | Conv2D | 16 | 8×8 | 4×4 | Feature maps |
| l2 | Conv2D | 32 | 4×4 | 2×2 | Feature maps |
| l3 | Linear | - | - | - | 256 units |

```mermaid
graph TD
    RawInputs["Raw Pixel Inputs [None, H, W, history_length]"] --> Normalize["Divide by 255"]
    Normalize --> HeaderChoice{"network_header_type"}
    
    HeaderChoice -->|"nature"| NaturePath["Nature Architecture"]
    HeaderChoice -->|"nips"| NIPSPath["NIPS Architecture"]
    
    NaturePath --> NatureConv1["Conv2D: 32@8x8/4"]
    NatureConv1 --> NatureConv2["Conv2D: 64@4x4/2"]
    NatureConv2 --> NatureConv3["Conv2D: 64@3x3/1"]
    NatureConv3 --> NatureLinear["Linear: 512 units"]
    
    NIPSPath --> NIPSConv1["Conv2D: 16@8x8/4"]
    NIPSConv1 --> NIPSConv2["Conv2D: 32@4x4/2"] 
    NIPSConv2 --> NIPSLinear["Linear: 256 units"]
    
    NatureLinear --> OutputLayer["Output Layer (Normal/Dueling)"]
    NIPSLinear --> OutputLayer
```

Sources: [networks/cnn.py:38-64]()

### Data Format Support

The CNN supports both NHWC (TensorFlow default) and NCHW (cuDNN optimized) data formats for flexibility across different hardware configurations.

Sources: [networks/cnn.py:25-32]()

## MLP Implementation

The `MLPSmall` class implements multi-layer perceptrons for environments with discrete or low-dimensional state spaces.

### Architecture

The MLP consists of:
- **Input Processing**: Handles both 2D and 3D input tensors with automatic reshaping
- **Hidden Layers**: Configurable number of linear layers with ReLU activation
- **Output Layer**: Supports both normal and dueling output types

```mermaid
graph TD
    InputPlaceholder["Input Placeholder"] --> Reshape["Reshape if needed"]
    Reshape --> HiddenLoop["Hidden Layers Loop"]
    
    HiddenLoop --> Hidden1["Linear Layer 1 (default: 50 units)"]
    Hidden1 --> Hidden2["Linear Layer 2 (default: 50 units)"]
    Hidden2 --> Hidden3["Linear Layer 3 (default: 50 units)"]
    
    Hidden3 --> OutputChoice{"network_output_type"}
    OutputChoice -->|"normal"| NormalOut["Linear Output Layer"]
    OutputChoice -->|"dueling"| DuelingOut["Value + Advantage Streams"]
    
    DuelingOut --> ValueHidden["Value Hidden (25 units)"]
    DuelingOut --> AdvantageHidden["Advantage Hidden (25 units)"]
```

### Default Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `hidden_sizes` | [50, 50, 50] | Three hidden layers with 50 units each |
| `value_hidden_sizes` | [25] | Dueling value stream hidden size |
| `advantage_hidden_sizes` | [25] | Dueling advantage stream hidden size |
| `network_output_type` | 'dueling' | Uses dueling architecture by default |

Sources: [networks/mlp.py:18-21](), [networks/mlp.py:39-49]()

## Network Integration

Networks integrate with the agent system through a consistent interface:

```mermaid
graph LR
    Agent["DeepQ Agent"] --> PredNet["Prediction Network"]
    Agent --> TargetNet["Target Network"]
    
    PredNet --> NetworkType{"Network Type"}
    TargetNet --> NetworkType
    
    NetworkType -->|"Visual Envs"| CNN["CNN (Nature/NIPS)"]
    NetworkType -->|"Simple Envs"| MLP["MLPSmall"]
    
    CNN --> OutputType{"Output Type"}
    MLP --> OutputType
    
    OutputType -->|"normal"| StandardQ["Standard Q-values"]
    OutputType -->|"dueling"| DuelingQ["Dueling Q-values"]
    
    PredNet --> CopyOp["copy_op"]
    CopyOp --> TargetNet
```

### Key Methods

All networks provide these essential methods:
- `calc_actions()`: Compute greedy actions from observations
- `calc_outputs()`: Get Q-values for all actions  
- `calc_max_outputs()`: Get maximum Q-value for each state
- `calc_outputs_with_idx()`: Get Q-values for specific action indices
- `run_copy()`: Copy weights from another network

Sources: [networks/network.py:80-91](), [networks/network.py:64-78]()

---

