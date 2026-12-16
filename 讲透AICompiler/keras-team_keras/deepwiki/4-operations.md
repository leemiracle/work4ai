<!-- source: DeepWiki mcp.deepwiki.com · repo keras-team/keras · page 4 Operations · fetched 2026-11-17 -->

# Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keras/api/_tf_keras/keras/activations/__init__.py](keras/api/_tf_keras/keras/activations/__init__.py)
- [keras/api/_tf_keras/keras/ops/__init__.py](keras/api/_tf_keras/keras/ops/__init__.py)
- [keras/api/_tf_keras/keras/ops/nn/__init__.py](keras/api/_tf_keras/keras/ops/nn/__init__.py)
- [keras/api/_tf_keras/keras/ops/numpy/__init__.py](keras/api/_tf_keras/keras/ops/numpy/__init__.py)
- [keras/api/activations/__init__.py](keras/api/activations/__init__.py)
- [keras/api/ops/__init__.py](keras/api/ops/__init__.py)
- [keras/api/ops/nn/__init__.py](keras/api/ops/nn/__init__.py)
- [keras/api/ops/numpy/__init__.py](keras/api/ops/numpy/__init__.py)
- [keras/src/activations/__init__.py](keras/src/activations/__init__.py)
- [keras/src/activations/activations.py](keras/src/activations/activations.py)
- [keras/src/activations/activations_test.py](keras/src/activations/activations_test.py)
- [keras/src/backend/common/remat_test.py](keras/src/backend/common/remat_test.py)
- [keras/src/backend/jax/__init__.py](keras/src/backend/jax/__init__.py)
- [keras/src/backend/jax/core.py](keras/src/backend/jax/core.py)
- [keras/src/backend/jax/nn.py](keras/src/backend/jax/nn.py)
- [keras/src/backend/jax/numpy.py](keras/src/backend/jax/numpy.py)
- [keras/src/backend/numpy/__init__.py](keras/src/backend/numpy/__init__.py)
- [keras/src/backend/numpy/core.py](keras/src/backend/numpy/core.py)
- [keras/src/backend/numpy/nn.py](keras/src/backend/numpy/nn.py)
- [keras/src/backend/numpy/numpy.py](keras/src/backend/numpy/numpy.py)
- [keras/src/backend/openvino/core.py](keras/src/backend/openvino/core.py)
- [keras/src/backend/openvino/excluded_concrete_tests.txt](keras/src/backend/openvino/excluded_concrete_tests.txt)
- [keras/src/backend/openvino/nn.py](keras/src/backend/openvino/nn.py)
- [keras/src/backend/openvino/numpy.py](keras/src/backend/openvino/numpy.py)
- [keras/src/backend/tensorflow/__init__.py](keras/src/backend/tensorflow/__init__.py)
- [keras/src/backend/tensorflow/core.py](keras/src/backend/tensorflow/core.py)
- [keras/src/backend/tensorflow/nn.py](keras/src/backend/tensorflow/nn.py)
- [keras/src/backend/tensorflow/numpy.py](keras/src/backend/tensorflow/numpy.py)
- [keras/src/backend/tests/device_scope_test.py](keras/src/backend/tests/device_scope_test.py)
- [keras/src/backend/torch/__init__.py](keras/src/backend/torch/__init__.py)
- [keras/src/backend/torch/core.py](keras/src/backend/torch/core.py)
- [keras/src/backend/torch/nn.py](keras/src/backend/torch/nn.py)
- [keras/src/backend/torch/numpy.py](keras/src/backend/torch/numpy.py)
- [keras/src/ops/core.py](keras/src/ops/core.py)
- [keras/src/ops/core_test.py](keras/src/ops/core_test.py)
- [keras/src/ops/nn.py](keras/src/ops/nn.py)
- [keras/src/ops/nn_test.py](keras/src/ops/nn_test.py)
- [keras/src/ops/numpy.py](keras/src/ops/numpy.py)
- [keras/src/ops/numpy_test.py](keras/src/ops/numpy_test.py)

</details>



This page describes the operations layer in Keras 3: how tensor operations are defined, how they perform shape inference during model construction, and how they dispatch to backend-specific implementations at runtime. For information about how layers use these operations, see [Layer Architecture and DType Policies](#3.1). For how the public API namespaces are assembled, see [Public API Organization](#2.1).

---

## Overview

The operations layer sits between the public API and the backend implementations. Every callable in `keras.ops` follows a two-phase design:

1. **Symbolic phase** — When building a model graph, operations return `KerasTensor` objects that carry shape and dtype information but perform no computation.
2. **Eager phase** — When actual data is present, operations delegate to the active backend's concrete implementation.

This two-phase design is what allows Keras models to be backend-agnostic and to support shape inference without executing any computation.

The operations layer is organized into three namespaces:

| Namespace | Source file | Public API |
|---|---|---|
| NumPy-compatible ops | `keras/src/ops/numpy.py` | `keras.ops` / `keras.ops.numpy` |
| Neural network ops | `keras/src/ops/nn.py` | `keras.ops` / `keras.ops.nn` |
| Core control-flow ops | `keras/src/ops/core.py` | `keras.ops` |
| Linear algebra ops | `keras/src/ops/linalg.py` | `keras.ops.linalg` |
| Math ops | `keras/src/ops/math.py` | `keras.ops` |

---

## The `Operation` Base Class

Every operation is a subclass of `Operation`, defined in `keras/src/ops/operation.py`. Each concrete operation class implements two methods:

- `call(self, *args)` — the eager execution path; calls the corresponding backend function.
- `compute_output_spec(self, *args)` — the symbolic path; computes the output `KerasTensor` shape and dtype without computing values.

**Symbolic vs Eager Dispatch**

The top-level function for each operation uses `any_symbolic_tensors()` to decide which path to take:

```
if any_symbolic_tensors((x1, x2)):
    return Add().symbolic_call(x1, x2)   # → compute_output_spec()
return backend.numpy.add(x1, x2)         # → active backend
```

**Diagram: Operation class structure and dispatch for `add`**

```mermaid
flowchart TD
    A["keras.ops.add(x1, x2)"]
    B{"any_symbolic_tensors?"}
    C["Add().symbolic_call(x1, x2)"]
    D["Add.compute_output_spec(x1, x2)"]
    E["returns KerasTensor\n(shape + dtype only)"]
    F["backend.numpy.add(x1, x2)"]
    G{"KERAS_BACKEND"}
    H["jax/numpy.py: jnp.add"]
    I["tensorflow/numpy.py: tf.add"]
    J["torch/numpy.py: torch.add"]
    K["openvino/numpy.py: ov_opset.add"]
    L["numpy/numpy.py: np.add"]

    A --> B
    B -- "Yes (model build time)" --> C
    C --> D --> E
    B -- "No (execution time)" --> F
    F --> G
    G -- "jax" --> H
    G -- "tensorflow" --> I
    G -- "torch" --> J
    G -- "openvino" --> K
    G -- "numpy" --> L
```

Sources: [keras/src/ops/numpy.py:188-237](), [keras/src/ops/operation.py]()

---

## Namespace Structure

**Diagram: Operations namespace to source file mapping**

```mermaid
graph TD
    subgraph "Public API (keras/api/ops/__init__.py)"
        NS_OPS["keras.ops"]
        NS_NN["keras.ops.nn"]
        NS_NP["keras.ops.numpy"]
    end

    subgraph "Ops Layer (keras/src/ops/)"
        SRC_NP["numpy.py\nAdd, Subtract, Matmul, Einsum,\nMean, Amax, Amin, Rot90,\nBincount, ..."]
        SRC_NN["nn.py\nRelu, Sigmoid, Softmax, Gelu,\nMaxPool, AveragePool, Conv,\nConvTranspose, ..."]
        SRC_CORE["core.py\nMap, Scan, AssociativeScan,\nScatter, Slice, WhileLoop, ..."]
        SRC_LINALG["linalg.py\nCholesky, Det, Eig, Qr, Svd, ..."]
        SRC_MATH["math.py\nFft, Rfft, Stft, LogSumExp,\nSegmentSum, TopK, ..."]
    end

    NS_OPS --> SRC_NP
    NS_OPS --> SRC_NN
    NS_OPS --> SRC_CORE
    NS_OPS --> SRC_LINALG
    NS_OPS --> SRC_MATH
    NS_NN --> SRC_NN
    NS_NP --> SRC_NP
```

Sources: [keras/api/ops/__init__.py](), [keras/src/ops/numpy.py](), [keras/src/ops/nn.py](), [keras/src/ops/core.py]()

---

## NumPy-Compatible Operations

Defined in `keras/src/ops/numpy.py`, these are the primary tensor manipulation operations. Each one mirrors its `numpy` counterpart in signature. Examples include:

| Operation class | Public function | Key behavior |
|---|---|---|
| `Add` | `add(x1, x2)` | Broadcasts, type-promotes inputs |
| `Matmul` | `matmul(x1, x2)` | int8×int8 → int32 on all backends |
| `Einsum` | `einsum(subscripts, *operands)` | Full einsum notation |
| `Mean` | `mean(x, axis, keepdims)` | Promotes integer input to float |
| `Amax` / `Amin` | `amax` / `amin` | Reduces along axis |
| `Rot90` | `rot90(array, k, axes)` | Rotates in specified plane |
| `Bincount` | `bincount(x, weights, minlength)` | Histogram counts |
| `Absolute` | `absolute(x)` / `abs(x)` | Element-wise magnitude |
| `ArgMax` / `ArgMin` | `argmax` / `argmin` | Index of max/min |
| `All` / `Any` | `all` / `any` | Logical reductions |

The `compute_output_spec` method on each class applies NumPy broadcasting rules to determine the output shape from the input `KerasTensor` shapes, using helpers `broadcast_shapes()` and `reduce_shape()` from `keras/src/ops/operation_utils.py`.

A concrete example from `keras/src/ops/numpy.py`:

- `Rot90.compute_output_spec` [keras/src/ops/numpy.py:28-45]() — swaps axis dimensions for the symbolic output shape.
- `Add.compute_output_spec` [keras/src/ops/numpy.py:192-205]() — calls `broadcast_shapes` and `dtypes.result_type` to produce the output `KerasTensor`.

For full documentation of each operation, see [NumPy-Compatible Operations](#4.1).

---

## Neural Network Operations

Defined in `keras/src/ops/nn.py`, these are operations specific to neural network computations. They follow the same `Operation` subclass pattern.

Categories:

| Category | Examples |
|---|---|
| Activation functions | `relu`, `relu6`, `sigmoid`, `tanh`, `gelu`, `silu` (`swish`), `elu`, `selu`, `leaky_relu`, `softmax`, `log_softmax`, `softplus`, `softsign` |
| Shrink/threshold | `soft_shrink`, `hard_shrink`, `hard_tanh`, `threshold`, `sparsemax`, `sparse_plus`, `sparse_sigmoid` |
| Hard approximations | `hard_sigmoid`, `hard_silu` (`hard_swish`) |
| Pooling | `max_pool`, `average_pool`, `adaptive_average_pool`, `adaptive_max_pool` |
| Convolution | `conv`, `conv_transpose`, `depthwise_conv`, `separable_conv` |
| Normalization | `batch_normalization`, `layer_normalization`, `rms_normalization`, `moments`, `normalize` |
| Attention | `dot_product_attention` |
| Loss helpers | `binary_crossentropy`, `categorical_crossentropy`, `sparse_categorical_crossentropy`, `ctc_loss`, `ctc_decode` |
| Misc | `one_hot`, `multi_hot`, `psnr`, `unfold`, `depth_to_space`, `space_to_depth`, `glu`, `polar` |

For full documentation of each operation, see [Neural Network Operations](#4.2).

---

## Core Operations

Defined in `keras/src/ops/core.py`, these handle control flow and tensor manipulation patterns that are not standard NumPy operations but are essential for building neural networks.

| Function | Purpose |
|---|---|
| `convert_to_tensor(x, dtype)` | Converts Python scalars/NumPy arrays to backend tensors |
| `cast(x, dtype)` | Type-casts a tensor |
| `scan(f, init, xs)` | Recurrent fold over a sequence (like `jax.lax.scan`) |
| `associative_scan(f, elems, axis)` | Parallel prefix scan |
| `map(f, xs)` | Applies `f` to each element along axis 0 |
| `vectorized_map(f, xs)` | Vectorized (batched) version of `map` |
| `fori_loop(lower, upper, body, init)` | Loop with integer range |
| `while_loop(cond, body, init)` | Loop with boolean condition |
| `cond(pred, true_fn, false_fn)` | Conditional branching |
| `switch(index, branches, *operands)` | Multi-branch conditional |
| `scatter(indices, values, shape)` | Scatter values into a new tensor |
| `scatter_update(inputs, indices, updates)` | Scatter updates into existing tensor |
| `slice(inputs, start_indices, shape)` | Slice a tensor |
| `slice_update(inputs, start_indices, updates)` | Update a slice in-place |
| `unstack(x, num, axis)` | Split tensor into list along axis |
| `stop_gradient(x)` | Stops gradient flow |
| `shape(x)` | Returns the static or dynamic shape |

For details on how these differ across backends, see [Core Backend Operations](#4.3).

---

## Backend Dispatch

When an operation is called in eager mode, it calls a function in the `backend` module. The active backend is determined by the `KERAS_BACKEND` environment variable (set before importing Keras). See [Backend Configuration](#1.3).

**Diagram: Backend module structure for operation dispatch**

```mermaid
graph LR
    OPS["keras/src/ops/numpy.py\nAdd.call()"]
    BE["keras/src/backend/__init__.py\nbackend.numpy.add()"]

    JAX["keras/src/backend/jax/numpy.py\nadd() → jnp.add()"]
    TF["keras/src/backend/tensorflow/numpy.py\nadd() → tf.add() / tf.nn.bias_add()"]
    TORCH["keras/src/backend/torch/numpy.py\nadd() → torch.add()"]
    OV["keras/src/backend/openvino/numpy.py\nadd() → ov_opset.add()"]
    NP["keras/src/backend/numpy/numpy.py\nadd() → np.add()"]

    OPS --> BE
    BE --> JAX
    BE --> TF
    BE --> TORCH
    BE --> OV
    BE --> NP
```

Sources: [keras/src/ops/numpy.py:188-237](), [keras/src/backend/jax/numpy.py:48-51](), [keras/src/backend/tensorflow/numpy.py:96-131](), [keras/src/backend/torch/numpy.py:67-70](), [keras/src/backend/openvino/numpy.py:23-40](), [keras/src/backend/numpy/numpy.py:26-37]()

### Type Promotion

Each backend follows the same type promotion rules via `dtypes.result_type()` from `keras/src/backend/common/dtypes.py`. Notable cross-backend consistency rules enforced explicitly in every backend's `matmul` and `einsum`:

- `int8 × int8 → int32`: All backends upcast the result to `int32` to match JAX behavior.
- Floating-point inputs are not upcast unless the backend requires it (e.g., PyTorch requires float for CUDA matmul).

### Sparse Tensor Handling

JAX and TensorFlow backends support sparse tensors. JAX uses `jax.experimental.sparse.BCOO` format; the operations in `keras/src/backend/jax/numpy.py` contain `@sparse.elementwise_binary_union` and `@sparse.elementwise_unary` decorators that route sparse inputs through sparsity-aware variants. TensorFlow uses `tf.SparseTensor` and `tf.sparse.*` operations.

OpenVINO and NumPy backends do not support sparse tensors (`SUPPORTS_SPARSE_TENSORS = False` in their `core.py`).

---

## OpenVINO Coverage

The OpenVINO backend constructs an OpenVINO IR graph at forward pass time rather than executing operations eagerly. This means it only supports inference (`model.predict()`). Some operations cannot be expressed as OpenVINO IR nodes, or have unimplemented conversions. These are tracked in:

[keras/src/backend/openvino/excluded_concrete_tests.txt]()

This file lists test cases that are expected to fail on the OpenVINO backend. Coverage gaps include: most control-flow ops (`scan`, `associative_scan`, `fori_loop`, `map`, `switch`), some complex-number ops (`angle`, `view`), quantization-related tests, image ops, and several RNN tests.

For full details on per-backend implementation choices, see [Backend-Specific Implementations](#4.4).

---

