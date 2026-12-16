<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Observation Processing · fetched 2026-12-07 -->

# Observation Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter3_obs/chapter3_homework.pdf](chapter3_obs/chapter3_homework.pdf)
- [chapter3_obs/chapter3_supp_ppg.pdf](chapter3_obs/chapter3_supp_ppg.pdf)
- [chapter3_obs/chapter3_supp_representation.pdf](chapter3_obs/chapter3_supp_representation.pdf)
- [chapter3_obs/encoding.py](chapter3_obs/encoding.py)
- [chapter3_obs/encoding_zh.py](chapter3_obs/encoding_zh.py)
- [chapter3_obs/gradient.py](chapter3_obs/gradient.py)
- [chapter3_obs/gradient_zh.py](chapter3_obs/gradient_zh.py)
- [chapter3_obs/mario_wrapper.py](chapter3_obs/mario_wrapper.py)
- [chapter3_obs/mario_wrapper_zh.py](chapter3_obs/mario_wrapper_zh.py)
- [common/notation.pdf](common/notation.pdf)

</details>



This page documents the observation processing systems in PPOxFamily, covering methods for encoding observations, gradient calculation, and environment wrappers. Observation processing is a critical step in reinforcement learning where raw environment data is transformed into representations suitable for neural network processing.

## Overview

Observation processing bridges the gap between raw environment data and the input format required by neural networks. In reinforcement learning, observations from the environment need to be encoded, normalized, and possibly augmented before being fed to policy or value networks.

```mermaid
flowchart LR
    A["Environment"] --> B["Raw Observations"]
    B --> C["Environment Wrappers"]
    C --> D["Preprocessed Observations"]
    D --> E["Encoding Methods"]
    E --> F["Encoded Observations"]
    F --> G["Neural Networks"]
```

Sources: [chapter3_obs/encoding.py](), [chapter3_obs/mario_wrapper.py]()

## Encoding Methods

Encoding methods convert raw observation data into formats suitable for neural networks. The PPOxFamily implements several encoding approaches.

### One-Hot Encoding

One-hot encoding converts categorical data into a binary vector where the position corresponding to the category is marked with 1 and all others are 0.

PPOxFamily provides two implementations of one-hot encoding:

1. **Using scatter operation**: Implemented in `one_hot()` function, which uses the `torch.Tensor.scatter_` method
2. **Using nn.Embedding**: Implemented in `get_one_hot_encoding()` function, which creates an embedding layer with a frozen identity matrix as weights

```mermaid
flowchart TD
    A["raw index"] --> B["one_hot(val, num)"]
    A --> C["get_one_hot_encoding(num)"]
    B --> D["one-hot vector [0,1,0,0...]"]
    C --> D
    
    subgraph "one_hot()"
        B1["reshape"] --> B2["initialize zeros"] --> B3["scatter 1s"] --> B4["reshape back"]
    end
    
    subgraph "get_one_hot_encoding()"
        C1["create identity matrix"] --> C2["create frozen embedding"]
    end
```

Sources: [chapter3_obs/encoding.py:15-30](), [chapter3_obs/encoding.py:34-41]()

### Binary Encoding

Binary encoding represents categories as binary numbers, which is more space-efficient than one-hot encoding for large categorical spaces.

```python
def get_binary_encoding(bit_num: int):
    # Generate a matrix with shape 2^B × B where B is the bit_num
    # Each row with index n contains the binary representation of n
    location_embedding = []
    for n in range(2 ** bit_num):
        s = '0' * (bit_num - len(bin(n)[2:])) + bin(n)[2:]
        location_embedding.append(list(int(i) for i in s))
    mat = torch.FloatTensor(location_embedding)
    # Use the generated matrix as transformation weights
    return torch.nn.Embedding.from_pretrained(mat, freeze=True, padding_idx=None)
```

The binary encoding implementation in `get_binary_encoding()` creates an embedding layer with a matrix of binary representations.

Sources: [chapter3_obs/encoding.py:45-58]()

### Encoding Comparison

| Encoding Method | Memory Usage | Representation Power | Use Case |
|-----------------|--------------|---------------------|----------|
| One-Hot         | O(n)         | Direct mapping      | Small categorical spaces |
| Binary          | O(log n)     | Compact mapping     | Large categorical spaces |

Sources: [chapter3_obs/encoding.py]()

## Gradient Calculation

Gradient calculation is essential for training neural networks that process observations. PPOxFamily demonstrates both manual and automatic gradient calculation.

### Automatic Differentiation

PyTorch provides automatic differentiation through its autograd system. The example in `gradient.py` shows how to use this system for a simple function:

```mermaid
flowchart TD
    A["Input Tensors (x,y,z)"] --> B["Forward Computation: c = sum(x*y + z)"]
    B --> C["c.backward()"]
    C --> D["Gradients Available (x.grad, y.grad, z.grad)"]
```

Sources: [chapter3_obs/gradient.py:94-129]()

### Custom Differentiable Functions

For more complex operations, PPOxFamily shows how to define custom differentiable functions by extending `torch.autograd.Function`. This is demonstrated by the `LinearFunction` class that implements a differentiable linear transformation.

```mermaid
classDiagram
    class Function {
        +static forward(ctx, *args)
        +static backward(ctx, *grad_outputs)
    }
    class LinearFunction {
        +static forward(ctx, input, weight, bias)
        +static backward(ctx, grad_output)
    }
    Function <|-- LinearFunction
```

The `forward` method computes the output, while the `backward` method defines how gradients should be propagated during backpropagation.

Sources: [chapter3_obs/gradient.py:20-59]()

## Environment Wrappers

Environment wrappers transform observations before they reach the agent. PPOxFamily provides several wrappers for preprocessing observations.

### Optical Flow Wrapper

The `OpticalFlowWrapper` adds optical flow information to observations, which can help capture motion between consecutive frames. Optical flow is calculated using OpenCV's `calcOpticalFlowFarneback` function.

```mermaid
flowchart TD
    A["Environment"] --> B["Raw Frame t"]
    A --> C["Raw Frame t-1"]
    B --> D["OpticalFlowWrapper"]
    C --> D
    D --> E["Frame with Optical Flow"]
    
    subgraph "OpticalFlowWrapper processing"
        D1["Calculate optical flow between frames"] --> D2["Normalize and clip values"] --> D3["Concatenate with original frame"]
    end
```

Sources: [chapter3_obs/mario_wrapper.py:16-79]()

### Mario Environment Wrappers

PPOxFamily demonstrates the use of multiple wrappers combined to preprocess observations from the Super Mario Bros environment:

```mermaid
flowchart LR
    A["Original Mario Env"] --> B["JoypadSpace\n(Action Space Restriction)"]
    B --> C["MaxAndSkipWrapper\n(Temporal Max-Pooling)"]
    C --> D["WarpFrameWrapper\n(Resize to 84x84, Grayscale)"]
    D --> E["OpticalFlowWrapper or FrameStackWrapper"]
    E --> F["ScaledFloatFrameWrapper\n(Normalize to [0,1])"]
    F --> G["EvalEpisodeReturnEnv\n(Return Calculation)"]
```

The `wrapped_mario_env()` function creates an environment with frame stacking, while `wrapped_mario_env_optical()` creates one with optical flow.

Sources: [chapter3_obs/mario_wrapper.py:83-135]()

### Wrapper Categories

| Wrapper Type | Purpose | Example |
|--------------|---------|---------|
| Observation Transformation | Modify observation format | WarpFrameWrapper, ScaledFloatFrameWrapper |
| Temporal Information | Add time-related information | FrameStackWrapper, OpticalFlowWrapper |
| Action Space Modification | Restrict or expand actions | JoypadSpace |
| Performance Monitoring | Track metrics | EvalEpisodeReturnEnv |

Sources: [chapter3_obs/mario_wrapper.py]()

## Integration

The observation processing components work together in a reinforcement learning pipeline:

```mermaid
flowchart TB
    A["Environment State"] --> B["Environment Wrappers"]
    B --> C["Preprocessed Observation"]
    C --> D1["Encoding Methods"] & D2["Optional Gradient Processing"]
    D1 --> E["Neural Network Input"]
    D2 --> E
    E --> F["Policy Network"]
    F --> G["Action"]
    G --> H["Environment State"]
```

This pipeline ensures that the raw observations from the environment are properly transformed and encoded before being processed by the policy network.

Sources: [chapter3_obs/encoding.py](), [chapter3_obs/gradient.py](), [chapter3_obs/mario_wrapper.py]()

## Practical Examples

### Frame Stacking vs Optical Flow

PPOxFamily provides two approaches for capturing temporal information:

1. **Frame Stacking**: Combines multiple consecutive frames into a single observation
   - Implementation: `FrameStackWrapper` in the `wrapped_mario_env()` function
   - Result: Observation shape `(4, 84, 84)` - 4 stacked frames

2. **Optical Flow**: Extracts motion information between consecutive frames
   - Implementation: `OpticalFlowWrapper` in the `wrapped_mario_env_optical()` function
   - Result: Observation shape `(3, 84, 84)` - 1 current frame + 2 optical flow channels

The choice between these methods depends on the specific requirements of the reinforcement learning task and the computational resources available.

Sources: [chapter3_obs/mario_wrapper.py:83-135](), [chapter3_obs/mario_wrapper.py:139-151]()

## Conclusion

Observation processing is a critical component of reinforcement learning systems. PPOxFamily provides a comprehensive set of tools for encoding observations, calculating gradients, and preprocessing environment data. These components can be combined and customized to meet the specific needs of different reinforcement learning tasks.

For information on action spaces in reinforcement learning, see [Action Spaces](#3).

---

