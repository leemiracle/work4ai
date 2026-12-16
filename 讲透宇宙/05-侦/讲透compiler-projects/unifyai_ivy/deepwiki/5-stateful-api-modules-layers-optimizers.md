<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 5 Stateful API: Modules, Layers & Optimizers · fetched 2026-11-19 -->

# Stateful API: Modules, Layers & Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/conversions.py](ivy/data_classes/array/conversions.py)
- [ivy/functional/backends/jax/module.py](ivy/functional/backends/jax/module.py)
- [ivy/functional/backends/mxnet/module.py](ivy/functional/backends/mxnet/module.py)
- [ivy/functional/backends/numpy/module.py](ivy/functional/backends/numpy/module.py)
- [ivy/functional/backends/paddle/module.py](ivy/functional/backends/paddle/module.py)
- [ivy/functional/backends/tensorflow/module.py](ivy/functional/backends/tensorflow/module.py)
- [ivy/functional/frontends/jax/numpy/fft.py](ivy/functional/frontends/jax/numpy/fft.py)
- [ivy/functional/frontends/torch/nn/modules/module.py](ivy/functional/frontends/torch/nn/modules/module.py)
- [ivy/stateful/__init__.py](ivy/stateful/__init__.py)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/converters.py](ivy/stateful/converters.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/losses.py](ivy/stateful/losses.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy/stateful/utilities.py](ivy/stateful/utilities.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_converters.py](ivy_tests/test_ivy/test_stateful/test_converters.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_losses.py](ivy_tests/test_ivy/test_stateful/test_losses.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)

</details>



The Stateful API in Ivy provides an object-oriented layer built on top of the functional API. It allows developers to define neural network architectures using high-level abstractions like `ivy.Module`, which manage internal state (trainable variables and non-trainable buffers) while maintaining compatibility with Ivy's unified functional operations.

### System Overview: Functional to Stateful Mapping

The following diagram illustrates how the high-level Stateful API entities map to the underlying functional infrastructure and backend implementations.

**Stateful Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Neural Network Model"]
        B["Trainable Weights"]
        C["Non-trainable State"]
        D["Update Rule"]
    end

    subgraph "Code Entity Space"
        A --> Module["ivy.Module [ivy/stateful/module.py:39]"]
        B --> Variables["ivy.Container (v) [ivy/data_classes/container.py]"]
        C --> Buffers["ivy.Container (buffers) [ivy/stateful/module.py:101]"]
        D --> Optimizer["ivy.Optimizer [ivy/stateful/optimizers.py]"]
        
        Module --> Forward["_forward() [ivy/stateful/module.py:465]"]
        Forward --> FuncAPI["ivy.functional.ivy [ivy/functional/ivy]"]
        
        Variables --> Grad["execute_with_gradients [ivy/functional/ivy/gradients.py]"]
    end
```
*Sources: [ivy/stateful/module.py:39-101](), [ivy/stateful/module.py:465-470]()*

---

## 5.1 ivy.Module Base Class
The `ivy.Module` class is the foundational building block for all stateful components. It automates the discovery of variables, handles initialization across different backends, and supports functional execution by allowing an external variable container (`v`) to be passed during the forward call [ivy/stateful/module.py:39-56]().

Key features include:
*   **Build Modes**: Supports `on_init`, `explicit`, and `on_call` initialization to accommodate different framework behaviors [ivy/stateful/module.py:91-93]().
*   **Variable Discovery**: Automatically finds sub-modules and variables defined in `__init__` via `_find_variables` [ivy/stateful/module.py:393-410]().
*   **State Management**: Separates trainable `v` from non-trainable `buffers` [ivy/stateful/module.py:97-101]().

For details, see [ivy.Module Base Class](#5.1).

*Sources: [ivy/stateful/module.py:39-112](), [ivy/stateful/module.py:393-410]()*

---

## 5.2 Built-in Layers, Activations, Norms & Optimizers
Ivy provides a comprehensive suite of pre-defined stateful components that wrap unified functional calls into reusable objects. These components are designed to be backend-agnostic, meaning a `Linear` layer created in Ivy will work identically whether the backend is PyTorch, JAX, or TensorFlow.

| Category | Key Classes | File Reference |
| :--- | :--- | :--- |
| **Layers** | `Linear`, `Conv2D`, `LSTM`, `MultiHeadAttention` | [ivy/stateful/layers.py:1-205]() |
| **Activations** | `GELU`, `ReLU`, `Softmax`, `LeakyReLU` | [ivy/stateful/activations.py:9-234]() |
| **Norms** | `BatchNorm`, `LayerNorm` | [ivy/stateful/norms.py:1-50]() |
| **Optimizers** | `SGD`, `Adam`, `LAMB`, `LARS` | [ivy/stateful/optimizers.py:1-100]() |

These classes inherit from `ivy.Module` and typically implement `_create_variables` to initialize weights and `_forward` to define the computation graph [ivy/stateful/layers.py:68-118]().

For details, see [Built-in Layers, Activations, Norms & Optimizers](#5.2).

*Sources: [ivy/stateful/layers.py:17-118](), [ivy/stateful/activations.py:9-234](), [ivy/stateful/optimizers.py:15-250]()*

---

## 5.3 Cross-Framework Module Conversion & Synchronization
A core strength of the Stateful API is the ability to convert native modules (e.g., a `torch.nn.Module` or a `tf.keras.Layer`) into an `ivy.Module`. This is facilitated by `to_ivy_module` and specialized converters [ivy/stateful/converters.py:15-61]().

**Module Conversion Flow**
```mermaid
graph LR
    Native["Native Module (Torch/TF/JAX)"] --> Conv["to_ivy_module [ivy/stateful/converters.py:15]"]
    Conv --> IvyMod["ivy.Module"]
    IvyMod --> Backend["Backend-Specific Implementation [ivy/functional/backends]"]
    
    subgraph "Synchronization"
        Sync["sync_models_torch_and_jax [ivy/stateful/utilities.py:134]"]
        Trans["transpose_weights_pt_to_tf_jax [ivy/stateful/utilities.py:65]"]
    end
    
    IvyMod -.-> Sync
```
*Sources: [ivy/stateful/converters.py:15-61](), [ivy/stateful/utilities.py:65-134]()*

Ivy also provides utilities to synchronize weights between frameworks, handling differences in weight layout (e.g., transposing convolution kernels between PyTorch's `OIHW` and TensorFlow's `HWIO`) [ivy/stateful/utilities.py:65-97]().

For details, see [Cross-Framework Module Conversion & Synchronization](#5.3).

*Sources: [ivy/stateful/converters.py:15-61](), [ivy/stateful/utilities.py:65-146](), [ivy/functional/frontends/torch/nn/modules/module.py:15-35]()*

---

