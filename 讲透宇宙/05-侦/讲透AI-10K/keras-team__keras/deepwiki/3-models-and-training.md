<!-- source: DeepWiki mcp.deepwiki.com · repo keras-team/keras · page 3 Models and Training · fetched 2026-11-19 -->

# Models and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [keras/api/_tf_keras/keras/dtype_policies/__init__.py](keras/api/_tf_keras/keras/dtype_policies/__init__.py)
- [keras/api/_tf_keras/keras/quantizers/__init__.py](keras/api/_tf_keras/keras/quantizers/__init__.py)
- [keras/api/dtype_policies/__init__.py](keras/api/dtype_policies/__init__.py)
- [keras/api/quantizers/__init__.py](keras/api/quantizers/__init__.py)
- [keras/src/dtype_policies/__init__.py](keras/src/dtype_policies/__init__.py)
- [keras/src/dtype_policies/dtype_policy.py](keras/src/dtype_policies/dtype_policy.py)
- [keras/src/dtype_policies/dtype_policy_map.py](keras/src/dtype_policies/dtype_policy_map.py)
- [keras/src/dtype_policies/dtype_policy_map_test.py](keras/src/dtype_policies/dtype_policy_map_test.py)
- [keras/src/dtype_policies/dtype_policy_test.py](keras/src/dtype_policies/dtype_policy_test.py)
- [keras/src/layers/core/dense.py](keras/src/layers/core/dense.py)
- [keras/src/layers/core/dense_test.py](keras/src/layers/core/dense_test.py)
- [keras/src/layers/core/einsum_dense.py](keras/src/layers/core/einsum_dense.py)
- [keras/src/layers/core/einsum_dense_test.py](keras/src/layers/core/einsum_dense_test.py)
- [keras/src/layers/core/embedding.py](keras/src/layers/core/embedding.py)
- [keras/src/layers/core/embedding_test.py](keras/src/layers/core/embedding_test.py)
- [keras/src/layers/core/reversible_embedding.py](keras/src/layers/core/reversible_embedding.py)
- [keras/src/layers/core/reversible_embedding_test.py](keras/src/layers/core/reversible_embedding_test.py)
- [keras/src/layers/layer.py](keras/src/layers/layer.py)
- [keras/src/layers/layer_test.py](keras/src/layers/layer_test.py)
- [keras/src/ops/operation.py](keras/src/ops/operation.py)
- [keras/src/ops/operation_test.py](keras/src/ops/operation_test.py)
- [keras/src/quantizers/__init__.py](keras/src/quantizers/__init__.py)
- [keras/src/quantizers/quantization_config.py](keras/src/quantizers/quantization_config.py)
- [keras/src/quantizers/quantization_config_test.py](keras/src/quantizers/quantization_config_test.py)
- [keras/src/quantizers/quantizers.py](keras/src/quantizers/quantizers.py)
- [keras/src/quantizers/quantizers_test.py](keras/src/quantizers/quantizers_test.py)

</details>



This section documents how Keras 3 models are structured, how layers are built and composed, and how training is performed across backends. It covers the class hierarchy from `Operation` through `Layer` to concrete implementations like `Dense`, `EinsumDense`, `Embedding`, and `ReversibleEmbedding`, as well as quantization support and the standard training workflow.

For information about the underlying backend dispatch system that executes operations at runtime, see [Operations](#4). For saving and loading trained models, see [Model Export and Deployment](#5).

---

## Layer Architecture and DType Policies

### The Operation–Layer Hierarchy

All computation in Keras 3 starts with the `Operation` base class in [keras/src/ops/operation.py](), which provides the symbolic/eager dispatch mechanism. `Layer` in [keras/src/layers/layer.py]() extends `Operation` and adds state management (weights, build lifecycle, masking, regularization, and RNG seed tracking).

**`Layer` class hierarchy:**

```mermaid
graph TD
    KerasSaveable["KerasSaveable"]
    Operation["Operation\n(keras/src/ops/operation.py)\nname, symbolic_call,\ncompute_output_spec, get_config"]
    BackendLayer["BackendLayer\n(backend-specific mixin)\ne.g. TFLayer, JaxLayer, TorchLayer"]
    Layer["Layer\n(keras/src/layers/layer.py)\nweights, build, call,\ndtype_policy, add_weight"]
    Dense["Dense\n(layers/core/dense.py)"]
    EinsumDense["EinsumDense\n(layers/core/einsum_dense.py)"]
    Embedding["Embedding\n(layers/core/embedding.py)"]
    ReversibleEmbedding["ReversibleEmbedding\n(layers/core/reversible_embedding.py)"]

    KerasSaveable --> Operation
    Operation --> Layer
    BackendLayer --> Layer
    Layer --> Dense
    Layer --> EinsumDense
    Layer --> Embedding
    Embedding --> ReversibleEmbedding
```

Sources: [keras/src/ops/operation.py:1-50](), [keras/src/layers/layer.py:55-75]()

---

### The `Operation` Base Class

`Operation` ([keras/src/ops/operation.py:18-330]()) provides two execution paths, selected by `any_symbolic_tensors()`:

| Path | Condition | What happens |
|------|-----------|-------------|
| **Symbolic** | Input is a `KerasTensor` | Calls `symbolic_call()` → `compute_output_spec()` → records a `Node`, returns a `KerasTensor` with shape/dtype only |
| **Eager** | Input is a real tensor | Calls `call()` (or `quantized_call()` / rematerialized variant) directly on the backend |

The `Node` object wired in `symbolic_call` builds the computation graph used by the Functional API.

Sources: [keras/src/ops/operation.py:32-92]()

---

### The `Layer` Class

`Layer` ([keras/src/layers/layer.py:72-]()) adds the following on top of `Operation`:

- **Weight management** via `add_weight()` / `add_variable()`, which create `backend.Variable` instances and register them in an internal `Tracker`
- **Deferred build**: `build(input_shape)` is called automatically on the first `__call__()` if not already built; the `build_wrapper` ([keras/src/layers/layer.py:226-242]()) sets `built = True` and locks state afterward
- **Trainability**: `trainable` property propagates to all sublayers and variables
- **Dtype autocasting**: inputs are cast to `compute_dtype` before `call()` is invoked
- **Masking**: `compute_mask()` and `supports_masking` propagate masks through the graph
- **Add-loss API**: `add_loss()` attaches auxiliary losses (used by regularizers and activity regularizers)
- **Backend mixin**: one of `TFLayer`, `JaxLayer`, `TorchLayer`, `NumpyLayer`, or `OpenvinoLayer` is selected at import time

**Key `Layer.__call__()` steps** ([keras/src/layers/layer.py:829-]())

```mermaid
flowchart TD
    Call["Layer.__call__(*args, **kwargs)"]
    Convert["1. Convert inputs to compute_dtype\n(maybe_convert via dtype_policy)"]
    InputCheck["2. Enforce positional args are tensors"]
    Build["3. _maybe_build(call_spec)\n→ calls build(input_shape) if not built"]
    Training["4. Resolve training argument\nfrom call context or signature default"]
    Mask["5. Populate mask argument(s)\nfrom _keras_mask metadata"]
    Execute["6. call(*args, **kwargs)\nor quantized_call / rematerialized_call"]
    PostProcess["7. Set _keras_mask on outputs\nCollect losses, record Node"]

    Call --> Convert --> InputCheck --> Build --> Training --> Mask --> Execute --> PostProcess
```

Sources: [keras/src/layers/layer.py:829-1000]()

---

### DType Policies

Every layer holds a `_dtype_policy` that is an instance of `DTypePolicy` or `DTypePolicyMap`, defined in [keras/src/dtype_policies/dtype_policy.py]() and [keras/src/dtype_policies/dtype_policy_map.py]().

**`DTypePolicy`** separates two concerns:

| Property | Meaning |
|----------|---------|
| `variable_dtype` | Storage dtype of layer weights |
| `compute_dtype` | Dtype inputs are cast to before computation |

**Named policies:**

| Policy name | `compute_dtype` | `variable_dtype` |
|-------------|-----------------|------------------|
| `"float32"` | float32 | float32 |
| `"mixed_float16"` | float16 | float32 |
| `"mixed_bfloat16"` | bfloat16 | float32 |
| `"int8_from_float32"` | float32 | int8 (quantized) |

The global policy is set via `keras.config.set_dtype_policy()`. Layers inherit the global policy unless overridden by passing `dtype=` to the constructor.

**`DTypePolicyMap`** ([keras/src/dtype_policies/dtype_policy_map.py:10-]()) is a `MutableMapping` subclass of `DTypePolicy`. It maps layer paths (e.g. `"model/dense"`) to per-layer `DTypePolicy` objects, enabling mixed-precision or per-layer quantization configurations across a model.

Quantization modes recognized by `DTypePolicy` are defined in [keras/src/dtype_policies/dtype_policy.py:6]() as `QUANTIZATION_MODES = ("int8", "float8", "int4", "gptq", "awq")`.

Sources: [keras/src/dtype_policies/dtype_policy.py:1-200](), [keras/src/dtype_policies/dtype_policy_map.py:1-50](), [keras/src/dtype_policies/__init__.py]()

---

## Concrete Layer Implementations

### Dense

`Dense` ([keras/src/layers/core/dense.py:21-]()) implements `output = activation(inputs @ kernel + bias)`.

**Key parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `units` | required | Output dimensionality |
| `activation` | `None` | Element-wise activation function |
| `use_bias` | `True` | Whether to add a bias term |
| `kernel_initializer` | `"glorot_uniform"` | Initializer for the weight matrix |
| `lora_rank` | `None` | Enables LoRA adaptation when set |
| `lora_alpha` | `None` | Scales the LoRA delta by `lora_alpha / lora_rank` |

**Build behavior** ([keras/src/layers/core/dense.py:124-156]()): On the first call, `build(input_shape)` creates `_kernel` with shape `(input_shape[-1], units)` and optionally `bias` with shape `(units,)`. When quantization is active, `quantized_build()` creates dtype-appropriate weight variables instead.

**`call()` path** ([keras/src/layers/core/dense.py:216-222]()):

```
x = ops.matmul(inputs, self.kernel)
x = ops.add(x, self.bias)           # if use_bias
x = self.activation(x)              # if activation
```

**LoRA** (`enable_lora(rank)`): Freezes `_kernel` and adds two low-rank matrices `lora_kernel_a` `(input_dim, rank)` and `lora_kernel_b` `(rank, units)`. The effective kernel becomes `_kernel + (lora_alpha/rank) * lora_kernel_a @ lora_kernel_b`.

Sources: [keras/src/layers/core/dense.py:1-390]()

---

### EinsumDense

`EinsumDense` ([keras/src/layers/core/einsum_dense.py:26-]()) performs arbitrary tensor contractions using Einstein summation notation. It is the building block for attention projections and other multi-dimensional linear transforms.

**Key parameters:**

| Parameter | Description |
|-----------|-------------|
| `equation` | An einsum string, e.g. `"abc,cd->abd"` |
| `output_shape` | Expected output shape (excluding batch) |
| `bias_axes` | Which output axes to add a bias term to |
| `lora_rank` | Enables LoRA adaptation |

**`call()` path** ([keras/src/layers/core/einsum_dense.py:276-282]()):

```
x = ops.einsum(self.equation, inputs, self.kernel)
x = ops.add(x, self.bias)     # if bias_axes set
x = self.activation(x)        # if activation set
```

The kernel shape is derived by `_analyze_einsum_string()` from the equation, `bias_axes`, `input_shape`, and `partial_output_shape`.

Sources: [keras/src/layers/core/einsum_dense.py:26-515]()

---

### Embedding

`Embedding` ([keras/src/layers/core/embedding.py:21-]()) maps non-negative integer indices to dense vectors.

**Key parameters:**

| Parameter | Description |
|-----------|-------------|
| `input_dim` | Vocabulary size (max index + 1) |
| `output_dim` | Embedding vector dimension |
| `mask_zero` | Whether index 0 is a padding token |
| `lora_rank` | Enables LoRA adaptation |

**`call()` path** ([keras/src/layers/core/embedding.py:166-170]()):

```
outputs = ops.take(self.embeddings, inputs, axis=0)
return ops.cast(outputs, dtype=self.compute_dtype)
```

Note that `Embedding` sets `autocast = False` — index inputs are always integer and should not be cast to the compute dtype.

### ReversibleEmbedding

`ReversibleEmbedding` ([keras/src/layers/core/reversible_embedding.py:17-]()) extends `Embedding` for language model output projection. When called with `reverse=True`, it projects from `output_dim` back to `input_dim` using the transposed embedding matrix (weight tying by default). This avoids storing a separate output projection matrix.

**Additional parameters:**

| Parameter | Description |
|-----------|-------------|
| `tie_weights` | Use transposed embedding matrix for reverse (default `True`) |
| `reverse_dtype` | Cast dtype for the reverse projection |
| `logit_soft_cap` | Optional soft cap applied to logits |

Sources: [keras/src/layers/core/embedding.py:1-280](), [keras/src/layers/core/reversible_embedding.py:1-100]()

---

### Layer Comparison

```mermaid
graph LR
    subgraph "Core Layers"
        Dense["Dense\nMatmul + bias + activation\nkernel: (in, out)"]
        EinsumDense["EinsumDense\nEinsum + bias + activation\nFlexible kernel shape"]
        Embedding["Embedding\nInteger index lookup\nembeddings: (vocab, dim)"]
        ReversibleEmbedding["ReversibleEmbedding\nForward: index lookup\nReverse: linear projection"]
    end

    Dense -->|"extends"| Layer["Layer\n(layer.py)"]
    EinsumDense -->|"extends"| Layer
    Embedding -->|"extends"| Layer
    ReversibleEmbedding -->|"extends"| Embedding
```

Sources: [keras/src/layers/core/dense.py](), [keras/src/layers/core/einsum_dense.py](), [keras/src/layers/core/embedding.py](), [keras/src/layers/core/reversible_embedding.py]()

---

## Model Building APIs

### KerasTensor and Symbolic Computation

During model construction with the Functional API, layer inputs are `KerasTensor` objects — lightweight placeholders that carry shape and dtype metadata but no actual data. The `any_symbolic_tensors()` check in `Operation.__call__()` routes to `symbolic_call()` when `KerasTensor`s are present.

When a layer receives `KerasTensor` inputs:
1. `compute_output_spec()` is called to compute output shapes/dtypes
2. A `Node` object is created, wiring input and output tensors into the computation graph
3. The returned `KerasTensor` carries `_keras_history` pointing back to the layer and node

This graph is what the Functional `Model` traverses during forward and backward passes.

### Sequential API

`Sequential` ([keras/src/models/sequential.py]()) accepts a flat list of layers and connects them one after another. Each layer's output becomes the next layer's input. Suitable for simple feed-forward stacks.

### Functional API

The Functional API uses `keras.Input()` to create a named `KerasTensor`, then layers are called on it to build a directed acyclic graph. A `Model` is instantiated with `inputs=` and `outputs=` pointing to the terminal tensors.

**Graph construction flow:**

```mermaid
sequenceDiagram
    participant User
    participant Input as "keras.Input()"
    participant Layer as "Layer.__call__()"
    participant Node as "Node"
    participant Model as "Model(inputs, outputs)"

    User->>Input: create KerasTensor x
    User->>Layer: layer(x) → symbolic call
    Layer->>Node: Node(op=layer, inputs=x, outputs=y)
    Node-->>Layer: wire _inbound_nodes / _outbound_nodes
    Layer-->>User: return KerasTensor y
    User->>Model: Model(inputs=x, outputs=y)
    Model->>Model: traverse Node graph to determine execution order
```

Sources: [keras/src/ops/operation.py:79-91](), [keras/src/layers/layer.py:825-828]()

---

## Training and Evaluation

### Standard Training Workflow

Once a model is built, the standard interface is:

| Method | Purpose |
|--------|---------|
| `model.compile(optimizer, loss, metrics)` | Configure training |
| `model.fit(x, y, ...)` | Run training loop |
| `model.evaluate(x, y, ...)` | Compute loss and metrics on data |
| `model.predict(x, ...)` | Run inference only |

`model.fit()` iterates over batches, calls the forward pass, computes the loss (including any `add_loss()` terms from layers), runs backpropagation through the backend's autodiff, and applies the optimizer update.

### Native Training Loop Compatibility

Keras models can be used inside native training loops without `model.fit()`:

- **JAX**: A Keras model is callable as a JAX function. Gradients can be computed with `jax.grad` or `jax.value_and_grad`.
- **TensorFlow**: A Keras model is a `tf.Module`. `tf.GradientTape` can record the forward pass.
- **PyTorch**: The `TorchLayer` mixin ([keras/src/layers/layer.py:59-60]()) makes each layer a `torch.nn.Module`, so Keras models integrate with PyTorch optimizers and `DataLoader`.

### Data Pipeline Compatibility

Keras accepts training data from multiple sources regardless of backend:

- `tf.data.Dataset` — works with all backends
- PyTorch `DataLoader` — works with all backends
- NumPy arrays — works with all backends

Sources: [README.md:118-120](), [keras/src/layers/layer.py:55-68]()

---

## Quantization

Keras 3 provides built-in quantization support through a configuration-driven system. The `.quantize(mode, config=None)` method is available on `Dense`, `EinsumDense`, `Embedding`, and `ReversibleEmbedding`.

### Quantization Modes

| Mode | Description | Supported Layers |
|------|-------------|------------------|
| `"int8"` | Symmetric 8-bit quantization | Dense, EinsumDense, Embedding |
| `"int4"` | 4-bit quantization (packed into int8 storage) | Dense, EinsumDense, Embedding |
| `"float8"` | Float8 (e4m3fn / e5m2) training | Dense, EinsumDense |
| `"gptq"` | GPTQ post-training quantization | Dense, EinsumDense |
| `"awq"` | AWQ activation-aware weight quantization | Dense, EinsumDense |

### QuantizationConfig Classes

All quantization configuration lives in [keras/src/quantizers/quantization_config.py]():

| Class | Mode | Description |
|-------|------|-------------|
| `QuantizationConfig` | base | Abstract base; holds `weight_quantizer` and `activation_quantizer` |
| `Int8QuantizationConfig` | `"int8"` | Configures int8 weight + optional activation quantizer |
| `Int4QuantizationConfig` | `"int4"` | Configures int4 with optional `block_size` for sub-channel grouping |
| `Float8QuantizationConfig` | `"float8"` | Float8 training configuration |

### AbsMaxQuantizer and abs_max_quantize

`AbsMaxQuantizer` ([keras/src/quantizers/quantizers.py:69-]()) is the primary quantizer implementation. It scales inputs so the maximum absolute value maps to the maximum representable integer (127 for int8).

The underlying function `abs_max_quantize()` ([keras/src/quantizers/quantizers.py:69-120]()):

1. Computes `scale = value_range[1] / (max(|inputs|) + epsilon)` along the specified axis
2. Multiplies inputs by scale
3. Clips and rounds to the target integer dtype
4. Returns `(quantized_tensor, scale)`

When `to_numpy=True`, the computation is performed on the host CPU via NumPy to save device memory during model conversion.

### Quantized Build Process

**Diagram: Quantization activation path**

```mermaid
flowchart TD
    Build["layer.build(input_shape)"]
    CheckMode{"quantization_mode\nnot None?"}
    QuantBuild["quantized_build(kernel_shape, mode, config)\n→ _int8_build / _int4_build / _float8_build\n/ _gptq_build / _awq_build"]
    NormalBuild["add_weight('kernel', dtype=float32)"]
    QuantKernel["add_weight('kernel', dtype=int8)\nadd_weight('kernel_scale', dtype=float32)"]
    Call["layer.call(inputs)"]
    QuantCall["_int8_call / _int4_call\n→ quantize inputs with AbsMaxQuantizer\n→ int8 matmul\n→ dequantize output"]

    Build --> CheckMode
    CheckMode -->|"Yes"| QuantBuild --> QuantKernel --> Call --> QuantCall
    CheckMode -->|"No"| NormalBuild --> Call
```

Sources: [keras/src/layers/core/dense.py:443-477](), [keras/src/layers/core/einsum_dense.py:501-514](), [keras/src/quantizers/quantizers.py:69-120](), [keras/src/quantizers/quantization_config.py:1-120]()

### Int4 Storage Format

Int4 values are packed two per byte into an `int8` tensor. The kernel shape stored on disk is `(input_dim, ceil(units/2))` for `Dense`, or a corresponding flattened shape for `EinsumDense`. The `pack_int4()` / `unpack_int4()` functions ([keras/src/quantizers/quantizers.py]()) handle the packing/unpacking transparently via the `kernel` property.

### Quantization and DType Policy Integration

Quantization integrates with the dtype policy system. Calling `layer.quantize("int8")` sets `layer._dtype_policy` to a `QuantizedDTypePolicy` instance with `quantization_mode = "int8"`. Setting `layer.dtype_policy = "int8_from_float32"` also triggers quantization if the layer is already built ([keras/src/layers/layer.py:762-773]()).

The GPTQ mode (`"gptq"`) is the exception: it cannot be activated by setting `dtype_policy` directly and requires explicit `.quantize("gptq", config=GPTQConfig(...))` with a calibration dataset.

Sources: [keras/src/layers/layer.py:750-773](), [keras/src/dtype_policies/dtype_policy.py:6]()

---

## Distributed Training

Keras 3 supports multi-device training through backend-native mechanisms:

- **JAX**: Uses JAX's `Mesh` and `NamedSharding` to describe data and model parallelism. Keras variable layout maps to JAX sharding specs.
- **PyTorch**: The `TorchLayer` mixin integrates with `torch.nn.Module`, enabling use of PyTorch's `DistributedDataParallel`.
- **TensorFlow**: `tf.distribute.Strategy` wraps the Keras training loop in the standard way.

The `aggregation` argument to `add_weight()` ([keras/src/layers/layer.py:556-558]()) annotates variables with multi-replica aggregation semantics (`"none"`, `"mean"`, `"sum"`, `"only_first_replica"`), allowing custom data-parallel loops to behave correctly.

Sources: [keras/src/layers/layer.py:518-593](), [README.md:119-120]()

---

## Summary: Key Classes and Files

```mermaid
graph TD
    subgraph "keras/src/ops/"
        OperationPy["operation.py\nOperation\n.__call__, symbolic_call,\ncompute_output_spec"]
    end

    subgraph "keras/src/layers/"
        LayerPy["layer.py\nLayer\n.add_weight, .build, .call,\n.quantize, .trainable"]
        DensePy["core/dense.py\nDense"]
        EinsumPy["core/einsum_dense.py\nEinsumDense"]
        EmbedPy["core/embedding.py\nEmbedding"]
        RembedPy["core/reversible_embedding.py\nReversibleEmbedding"]
    end

    subgraph "keras/src/dtype_policies/"
        PolicyPy["dtype_policy.py\nDTypePolicy\nFloatDTypePolicy\nQuantizedDTypePolicy\nInt4DTypePolicy\nGPTQDTypePolicy\nAWQDTypePolicy"]
        PolicyMapPy["dtype_policy_map.py\nDTypePolicyMap"]
    end

    subgraph "keras/src/quantizers/"
        QuantizersPy["quantizers.py\nQuantizer\nAbsMaxQuantizer\nabs_max_quantize\npack_int4 / unpack_int4"]
        QConfigPy["quantization_config.py\nQuantizationConfig\nInt8QuantizationConfig\nInt4QuantizationConfig\nFloat8QuantizationConfig"]
    end

    OperationPy --> LayerPy
    LayerPy --> DensePy
    LayerPy --> EinsumPy
    LayerPy --> EmbedPy
    EmbedPy --> RembedPy
    LayerPy --> PolicyPy
    PolicyPy --> PolicyMapPy
    DensePy --> QConfigPy
    EinsumPy --> QConfigPy
    EmbedPy --> QConfigPy
    QConfigPy --> QuantizersPy
```

Sources: [keras/src/ops/operation.py](), [keras/src/layers/layer.py](), [keras/src/layers/core/dense.py](), [keras/src/layers/core/einsum_dense.py](), [keras/src/layers/core/embedding.py](), [keras/src/layers/core/reversible_embedding.py](), [keras/src/dtype_policies/dtype_policy.py](), [keras/src/dtype_policies/dtype_policy_map.py](), [keras/src/quantizers/quantizers.py](), [keras/src/quantizers/quantization_config.py]()

---

