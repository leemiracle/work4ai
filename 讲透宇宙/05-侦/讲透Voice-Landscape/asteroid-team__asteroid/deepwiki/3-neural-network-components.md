<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 3 Neural Network Components · fetched 2026-12-09 -->

# Neural Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/complex_nn.py](asteroid/complex_nn.py)
- [asteroid/engine/optimizers.py](asteroid/engine/optimizers.py)
- [asteroid/masknn/__init__.py](asteroid/masknn/__init__.py)
- [asteroid/masknn/activations.py](asteroid/masknn/activations.py)
- [asteroid/masknn/convolutional.py](asteroid/masknn/convolutional.py)
- [asteroid/masknn/norms.py](asteroid/masknn/norms.py)
- [asteroid/masknn/recurrent.py](asteroid/masknn/recurrent.py)
- [asteroid/utils/generic_utils.py](asteroid/utils/generic_utils.py)

</details>



The Asteroid toolkit provides a rich set of neural network building blocks specifically designed for audio source separation tasks. These components serve as the fundamental elements for constructing various source separation architectures. This page documents the core neural network components available in Asteroid, their functionality, and how they can be used together to build separation models.

For information about complete model implementations that use these components, see [Model Implementations](#2.2).

## Component Registry Pattern

Asteroid implements a flexible component registry pattern across different types of neural network components. This pattern allows components to be:

1. Referenced by string identifiers
2. Extended with custom implementations
3. Retrieved through a consistent interface

```mermaid
flowchart TD
    A["User Code"] --> B{"Component Registry"}
    B --> C["get('activation_name')"]
    B --> D["get('norm_name')"]
    B --> E["get('optimizer_name')"]
    
    C --> F["ReLU, PReLU, etc."]
    D --> G["gLN, cLN, bN, etc."]
    E --> H["Adam, SGD, RAdam, etc."]
    
    I["register_activation(custom_act)"] --> B
    J["register_norm(custom_norm)"] --> B
    K["register_optimizer(custom_opt)"] --> B
    
    style B stroke-width:2px
```

The registry pattern is implemented consistently across normalization layers, activation functions, and optimizers. This enables configuration through simple string identifiers, which is especially useful for YAML configuration files.

Example usage:
```python
from asteroid.masknn import norms, activations
from asteroid.engine import optimizers

# Get components by string identifier
norm_layer = norms.get("gLN")
activation = activations.get("prelu")
optimizer_class = optimizers.get("adam")

# Register custom components
norms.register_norm(MyCustomNorm)
activations.register_activation(MyCustomActivation)
optimizers.register_optimizer(MyCustomOptimizer)
```

Sources: [asteroid/masknn/norms.py:140-170](), [asteroid/masknn/activations.py:51-83](), [asteroid/engine/optimizers.py:71-101]()

## Normalization Layers

Asteroid provides several specialized normalization layers for audio processing tasks:

```mermaid
classDiagram
    class _LayerNorm {
        +channel_size
        +gamma
        +beta
        +apply_gain_and_bias()
    }
    
    class GlobLN {
        +forward(x)
    }
    
    class ChanLN {
        +forward(x)
    }
    
    class CumLN {
        +forward(x)
    }
    
    class FeatsGlobLN {
        +forward(x)
    }
    
    class BatchNorm {
        +_check_input_dim()
    }
    
    _LayerNorm <|-- GlobLN
    _LayerNorm <|-- ChanLN
    _LayerNorm <|-- CumLN
    _LayerNorm <|-- FeatsGlobLN
    
    note for GlobLN "Alias: gLN"
    note for ChanLN "Alias: cLN"
    note for CumLN "Alias: cgLN"
    note for FeatsGlobLN "Alias: fgLN"
    note for BatchNorm "Alias: bN"
```

| Normalization | Description | Use Case |
|---------------|-------------|----------|
| `GlobLN` (gLN) | Global Layer Normalization: normalizes across all dimensions except batch | General-purpose normalization for non-causal models |
| `ChanLN` (cLN) | Channel-wise Layer Normalization: normalizes across channel dimension | When independent normalization per channel is needed |
| `CumLN` (cgLN) | Cumulative Global Layer Normalization: cumulative normalization | For causal models (e.g., real-time processing) |
| `FeatsGlobLN` (fgLN) | Feature-wise Global Layer Normalization: normalizes over frames for each channel | Used in specific architectures like TDCNpp |
| `BatchNorm` (bN) | Wrapper for PyTorch BatchNorm1D/2D | Standard batch normalization |

All these normalization classes implement a `forward()` method that applies the respective normalization to the input tensor. The normalization parameters (scale and bias) are learnable.

Sources: [asteroid/masknn/norms.py:13-181]()

## Activation Functions

Asteroid provides common activation functions through a consistent interface:

```mermaid
flowchart LR
    A["activations.get()"] --> B{"Identifier"}
    B -->|"'relu'"| C["nn.ReLU()"]
    B -->|"'prelu'"| D["nn.PReLU()"]
    B -->|"'sigmoid'"| E["nn.Sigmoid()"]
    B -->|"'softmax'"| F["nn.Softmax(dim)"]
    B -->|"'tanh'"| G["nn.Tanh()"]
    B -->|"'gelu'"| H["nn.GELU()"]
    B -->|"'swish'"| I["Swish()"]
    B -->|"'linear'"| J["nn.Identity()"]
    B -->|"'leaky_relu'"| K["nn.LeakyReLU()"]
    
    L["register_activation()"] --> A
    
    style A stroke-width:2px
```

The `activations` module also provides a `get_complex()` function that converts any activation to operate on complex numbers by applying it independently to real and imaginary parts.

Example usage:
```python
from asteroid.masknn import activations

# Get activation by string identifier 
relu_activation = activations.get("relu")
softmax_activation = activations.get("softmax")

# Get complex version of an activation
complex_relu = activations.get_complex("relu")
```

Sources: [asteroid/masknn/activations.py:1-93](), [asteroid/complex_nn.py:38-74]()

## Masking Networks

Masking networks are the core component of most source separation models in Asteroid. These networks estimate masks in time-frequency or time-domain representations that are then applied to separate audio sources.

```mermaid
flowchart TD
    A["Input Mixture"] --> B["Encoder/Filterbank"]
    B --> C["Time-Frequency/Time-Domain Representation"]
    C --> D["Masking Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder/Filterbank"]
    H --> I["Separated Sources"]
    
    subgraph "Masking Network Implementations"
        D1["TDConvNet"]
        D2["DPRNN"]
        D3["SuDORMRF/SuDORMRFImproved"]
        D4["LSTMMasker"]
        D5["DPTransformer"]
    end
    
    D --- D1
    D --- D2
    D --- D3
    D --- D4
    D --- D5
    
    style D stroke-width:2px
```

### Convolutional Masking Networks

#### TDConvNet

The Time-Domain Convolutional Network (`TDConvNet`) is used in Conv-TasNet and consists of:
- A bottleneck layer to reduce dimensions
- A series of dilated 1D convolutional blocks with exponentially increasing dilation
- Skip connections to preserve information flow
- A mask generation layer

```mermaid
flowchart LR
    A["Input"] --> B["Bottleneck\nLayerNorm + Conv1D"]
    B --> C["Conv1DBlock\nDilation=1"]
    C --> D["Conv1DBlock\nDilation=2"]
    D --> E["Conv1DBlock\nDilation=4"]
    E --> F["..."]
    F --> G["Conv1DBlock\nDilation=2^N"]
    
    C --> H["Skip Connection"]
    D --> H
    E --> H
    G --> H
    
    H --> I["Mask Network\nPReLU + Conv1D"]
    I --> J["Output Activation"]
    J --> K["Masks"]
    
    subgraph "Conv1DBlock"
        CB1["In Conv"] --> CB2["PReLU"] --> CB3["Norm"] --> CB4["Depthwise Conv"] --> CB5["PReLU"] --> CB6["Norm"]
        CB6 --> CB7["Out Conv"] --> CB8["Skip Conv"]
    end
```

Sources: [asteroid/masknn/convolutional.py:100-237](), [asteroid/masknn/convolutional.py:29-97]()

#### SuDORMRF

The `SuDORMRF` (Sudo rm -rf) model is an efficient network for universal audio source separation. It uses:
- A group normalization and bottleneck layer
- A sequence of upsampling blocks (UBlocks)
- A 2D convolution for mask generation

`SuDORMRFImproved` is an enhanced version that uses global layer normalization and modified UBlocks (UConvBlocks).

Sources: [asteroid/masknn/convolutional.py:588-883]()

### Recurrent Masking Networks

#### DPRNN

The Dual-Path RNN (`DPRNN`) efficiently processes long sequences by:
1. Chunking the input sequence into smaller segments
2. Processing within each chunk (intra-chunk)
3. Processing across chunks (inter-chunk)
4. Using a series of dual-path blocks

```mermaid
flowchart TD
    A["Input [batch, chan, time]"] --> B["Bottleneck"]
    B --> C["Chunking\n[batch, chan, chunk_size, n_chunks]"]
    C --> D["DPRNN Block 1"]
    D --> E["DPRNN Block 2"]
    E --> F["..."]
    F --> G["DPRNN Block N"]
    G --> H["Mask Network"]
    H --> I["Output Masks"]
    
    subgraph "DPRNN Block"
        DB1["Intra-Chunk RNN\n(Bidirectional)"] --> DB2["Linear + Norm"]
        DB2 --> DB3["Inter-Chunk RNN\n(Unidirectional/Bidirectional)"] --> DB4["Linear + Norm"]
    end
```

Sources: [asteroid/masknn/recurrent.py:232-325](), [asteroid/masknn/recurrent.py:327-497]()

#### LSTMMasker

`LSTMMasker` is a simpler recurrent network for mask estimation, consisting of:
- Normalization (global or cumulative, depending on whether it's bidirectional)
- A multi-layer LSTM network
- A linear layer for mask generation

Sources: [asteroid/masknn/recurrent.py:500-591]()

## Complex Neural Network Components

Audio processing often involves complex-valued operations. Asteroid provides adaptations of standard neural network components to work with complex numbers:

```mermaid
flowchart TD
    A["PyTorch Native Complex Tensors\n(complex64/complex128)"] --> B["Complex Neural Network Components"]
    
    B --> C["OnReIm\nApplies real module to real part\nApplies imag module to imag part"]
    B --> D["ComplexMultiplicationWrapper\nImplements complex multiplication rules"]
    
    C --> E["Complex Activations\nvia activations.get_complex()"]
    D --> F["ComplexConv2d\nComplexConvTranspose2d"]
    D --> G["ComplexSingleRNN\nComplex RNN/LSTM/GRU"]
    
    H["BoundComplexMask\nMagnitude/Phase mask bounding"] --> I["Unbounded (UBD)"]
    H --> J["Sigmoid (BDSS)"]
    H --> K["Tanh (BDT)"]
```

These components allow building networks that directly operate on complex-valued representations, which is often more mathematically appropriate for audio processing tasks like speech enhancement or separation.

Example usage:
```python
# Get complex activation
complex_relu = activations.get_complex("relu")

# Create complex RNN
complex_rnn = ComplexSingleRNN("lstm", input_size=128, hidden_size=256)

# Bound a complex mask
bounded_mask = bound_complex_mask(complex_mask, bound_type="tanh")
```

Sources: [asteroid/complex_nn.py:1-202]()

## Common Building Blocks

Asteroid provides several common neural network building blocks that are used across different masking networks:

### SingleRNN and MulCatRNN

- `SingleRNN`: A wrapper for PyTorch's RNN/LSTM/GRU with convenience features
- `MulCatRNN`: A block with two parallel RNNs whose outputs are multiplied and concatenated with input

```python
# Example of SingleRNN
rnn = SingleRNN(
    rnn_type="lstm", 
    input_size=128, 
    hidden_size=256,
    n_layers=2,
    dropout=0.1,
    bidirectional=True
)
```

Sources: [asteroid/masknn/recurrent.py:14-123]()

### Stacked Residual RNNs

- `StackedResidualRNN`: Stacked RNN with residual connections for unidirectional processing
- `StackedResidualBiRNN`: Stacked RNN with residual connections for bidirectional processing

Sources: [asteroid/masknn/recurrent.py:126-229]()

## Utility Functions

Several utility functions support the neural network components:

- `has_arg()`: Checks if a callable accepts a given keyword argument
- `script_if_tracing()`: Makes functions TorchScript-compatible when tracing
- `pad_x_to_y()`: Pads or trims a tensor to match another tensor's shape

These utilities make it easier to build and combine different neural network components.

Sources: [asteroid/utils/generic_utils.py:6-24]()

## Summary

Asteroid provides a comprehensive set of neural network components designed specifically for audio source separation tasks. The component registry pattern ensures consistency and extensibility across different types of components. The various masking networks implement state-of-the-art architectures for source separation, while the complex neural network components enable direct processing of complex-valued representations.

By combining these components, users can build custom source separation models or use the pre-defined model architectures provided by Asteroid.

---

