<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 6 Neural Network Module (mlx.nn) · fetched 2026-11-19 -->

# Neural Network Module (mlx.nn)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [docs/src/python/nn.rst](docs/src/python/nn.rst)
- [docs/src/python/nn/distributed.rst](docs/src/python/nn/distributed.rst)
- [docs/src/python/nn/functions.rst](docs/src/python/nn/functions.rst)
- [docs/src/python/nn/layers.rst](docs/src/python/nn/layers.rst)
- [mlx/backend/cuda/distributed.cu](mlx/backend/cuda/distributed.cu)
- [mlx/distributed/nccl/nccl.cpp](mlx/distributed/nccl/nccl.cpp)
- [python/mlx/nn/__init__.py](python/mlx/nn/__init__.py)
- [python/mlx/nn/layers/__init__.py](python/mlx/nn/layers/__init__.py)
- [python/mlx/nn/layers/activations.py](python/mlx/nn/layers/activations.py)
- [python/mlx/nn/layers/base.py](python/mlx/nn/layers/base.py)
- [python/mlx/nn/layers/distributed.py](python/mlx/nn/layers/distributed.py)
- [python/mlx/nn/layers/normalization.py](python/mlx/nn/layers/normalization.py)
- [python/mlx/nn/layers/positional_encoding.py](python/mlx/nn/layers/positional_encoding.py)
- [python/mlx/nn/utils.py](python/mlx/nn/utils.py)
- [python/tests/mlx_distributed_tests.py](python/tests/mlx_distributed_tests.py)
- [python/tests/nccl_test_distributed.py](python/tests/nccl_test_distributed.py)
- [python/tests/test_nn.py](python/tests/test_nn.py)

</details>



## Purpose and Scope

The `mlx.nn` module provides a PyTorch-like API for building, training, and evaluating neural networks in MLX. It implements a hierarchical module system where models are composed of reusable layers with automatic parameter tracking, gradient computation support, and weight serialization capabilities. 

As a parent page, this section provides a high-level overview of the neural network subsystem. For detailed technical information, refer to the child pages:
- [Module System and Parameter Management](#6.1) — Base `Module` class, parameter tracking, modes, tree operations, and weight serialization.
- [Layers and Activations](#6.2) — Standard neural network layers, transformers, distributed layers, and activation functions.
- [Losses and Training Loop Utilities](#6.3) — Loss functions, reduction semantics, `nn.utils` helpers (`value_and_grad`, `checkpoint`), and training loop patterns.

---

## Neural Network Subsystem Architecture

The following diagram illustrates the relationship between the high-level neural network components provided by `mlx.nn` and their integration with MLX core primitives:

```mermaid
graph TB
    subgraph "mlx.nn Subsystem"
        Module["nn.Module<br/>python/mlx/nn/layers/base.py"]
        Layers["Layers & Activations<br/>python/mlx/nn/layers/"]
        Utils["Training Utilities<br/>python/mlx/nn/utils.py"]
    end
    
    subgraph "mlx.core Subsystem"
        Arrays["mx.array<br/>Lazy Arrays"]
        Grad["mx.value_and_grad<br/>Automatic Differentiation"]
        Compile["mx.compile<br/>JIT Optimization"]
    end
    
    Module --> Layers
    Module --> Arrays
    Utils --> Module
    Utils --> Grad
    Layers --> Compile
```

**Sources:** [python/mlx/nn/layers/base.py:12-57](), [python/mlx/nn/utils.py:12-72](), [python/mlx/nn/layers/__init__.py:57-106]()

---

## 6.1. Module System and Parameter Management

The foundation of `mlx.nn` is the `Module` class [python/mlx/nn/layers/base.py:12](), which inherits from Python's built-in `dict`. Any `mx.array`, `list`, or `dict` assigned as an attribute to a `Module` is automatically tracked as part of its state [python/mlx/nn/layers/base.py:105-115]().

Key capabilities managed at the module level include:
- **Parameter Extraction**: Methods like `parameters()` and `trainable_parameters()` recursively traverse the module tree to collect arrays.
- **Mode Switching**: The `train()` and `eval()` methods toggle training state (affecting layers like dropout and batch normalization) [python/mlx/nn/layers/base.py:63-69]().
- **Freezing**: Parameters can be frozen or unfrozen via `freeze()` and `unfreeze()` to control which weights receive gradients during optimization [python/mlx/nn/layers/base.py:457-560]().
- **Serialization**: Weights can be easily saved and loaded using NumPy `.npz` or `safetensors` formats via `save_weights()` and `load_weights()` [python/mlx/nn/layers/base.py:123-207]().

For detailed information, see [Module System and Parameter Management](#6.1).

**Sources:** [python/mlx/nn/layers/base.py:12-207](), [python/mlx/nn/layers/base.py:457-560]()

---

## 6.2. Layers and Activations

The `mlx.nn` library provides a rich set of built-in building blocks:
- **Linear & Convolutional Layers**: `Linear`, `Bilinear`, `Conv1d/2d/3d`, and transposed convolutions [python/mlx/nn/layers/__init__.py:59-75]().
- **Normalization**: `LayerNorm`, `RMSNorm`, `BatchNorm`, `GroupNorm`, and `InstanceNorm` [python/mlx/nn/layers/__init__.py:76-82]().
- **Regularization & Embedding**: `Dropout`, `Embedding`, and quantized layer variants [python/mlx/nn/layers/__init__.py:73-74]().
- **Sequence & Attention**: Recurrent layers (`RNN`, `LSTM`, `GRU`), `MultiHeadAttention`, `Transformer`, and positional encodings (`RoPE`, `ALiBi`, `SinusoidalPositionalEncoding`) [python/mlx/nn/layers/__init__.py:91-106]().
- **Distributed Layers**: Sharded linear layers and fully sharded module wrappers for distributed training [python/mlx/nn/layers/__init__.py:65-72]().
- **Activation Functions**: Functional and module-based activations including `relu`, `gelu`, `silu`, `softmax`, and `log_softmax` [python/mlx/nn/layers/activations.py:20-170]().

For detailed documentation, see [Layers and Activations](#6.2).

**Sources:** [python/mlx/nn/layers/__init__.py:3-107](), [python/mlx/nn/layers/activations.py:20-170]()

---

## 6.3. Losses and Training Loop Utilities

To facilitate training models built with `mlx.nn`, the library provides high-level training utilities in `mlx.nn.utils`:
- **Loss Functions**: A collection of standard loss functions with customizable reduction semantics.
- **`nn.utils.value_and_grad`**: Automatically binds a model's trainable parameters to a loss function, wrapping `mx.value_and_grad` for seamless gradient computation [python/mlx/nn/utils.py:12-38]().
- **`nn.utils.checkpoint`**: Performs gradient checkpointing to trade compute for memory during backpropagation [python/mlx/nn/utils.py:41-71]().
- **Distributed Training Helpers**: Utilities such as `average_gradients` for synchronizing gradients across distributed ranks [python/mlx/nn/utils.py:99-138]().

For details on loss definitions, gradient checkpointing, and training loop structure, see [Losses and Training Loop Utilities](#6.3).

**Sources:** [python/mlx/nn/utils.py:12-138](), [python/tests/test_nccl_test_distributed.py:141-179]()

---

