<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 8 External Framework Integration · fetched 2026-11-19 -->

# External Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/_cupy_allocators.py](thinc/backends/_cupy_allocators.py)
- [thinc/layers/mxnetwrapper.py](thinc/layers/mxnetwrapper.py)
- [thinc/layers/pytorchwrapper.py](thinc/layers/pytorchwrapper.py)
- [thinc/layers/tensorflowwrapper.py](thinc/layers/tensorflowwrapper.py)
- [thinc/shims/mxnet.py](thinc/shims/mxnet.py)
- [thinc/shims/pytorch.py](thinc/shims/pytorch.py)
- [thinc/shims/pytorch_grad_scaler.py](thinc/shims/pytorch_grad_scaler.py)
- [thinc/shims/shim.py](thinc/shims/shim.py)
- [thinc/shims/tensorflow.py](thinc/shims/tensorflow.py)
- [thinc/tests/layers/test_mxnet_wrapper.py](thinc/tests/layers/test_mxnet_wrapper.py)
- [thinc/tests/layers/test_pytorch_wrapper.py](thinc/tests/layers/test_pytorch_wrapper.py)
- [thinc/tests/layers/test_tensorflow_wrapper.py](thinc/tests/layers/test_tensorflow_wrapper.py)
- [thinc/tests/shims/__init__.py](thinc/tests/shims/__init__.py)
- [thinc/tests/shims/test_pytorch_grad_scaler.py](thinc/tests/shims/test_pytorch_grad_scaler.py)

</details>



This page describes the design pattern thinc uses to wrap models from external deep learning frameworks—PyTorch, TensorFlow (Keras), and MXNet—so they participate in the standard thinc `Model` lifecycle. The two-layer structure (a **Shim** class and a **Wrapper** factory function) is explained here. For full per-framework details, see the child pages: PyTorch ([8.1](#8.1)), TensorFlow ([8.2](#8.2)), and MXNet ([8.3](#8.3)).

For general information about the `Model` class lifecycle, see [3.1](#3.1). For information about array type utilities used during conversion, see [9](#9).

---

## The Problem Being Solved

thinc's `Model` class manages parameter storage, gradient tracking, serialization, and device placement using its own abstractions. External frameworks (PyTorch, TensorFlow, MXNet) have their own parameter and gradient systems. Directly subclassing `Model` for each framework would duplicate a large amount of interface code and couple the core thinc API to each framework's internals.

Instead, thinc introduces the **Shim** pattern: a thin adapter object that speaks the thinc protocol on one side and the framework's native API on the other. A lightweight **Wrapper** factory function then constructs a standard `Model` instance that holds the shim as a member.

---

## The `Shim` Base Class

**File:** [thinc/shims/shim.py]()

`Shim` is an abstract base class that defines the protocol any framework adapter must implement. It is **not** a subclass of `Model`.

### Required interface

| Method | Signature | Purpose |
|---|---|---|
| `__call__` | `(inputs, is_train) -> (output, backprop_fn)` | Dispatch to `begin_update` or `predict` |
| `predict` | `(fwd_args) -> output` | Inference-only forward pass |
| `begin_update` | `(fwd_args) -> (output, backprop_fn)` | Training forward pass, returns backprop callback |
| `finish_update` | `(optimizer)` | Apply accumulated gradients via thinc `Optimizer` |
| `to_device` | `(device_type, device_id)` | Move wrapped model to CPU or GPU |
| `to_bytes` | `() -> bytes` | Serialize the wrapped model's state |
| `from_bytes` | `(bytes_data) -> Shim` | Deserialize into this shim |

### Default implementations

| Method | Default behavior |
|---|---|
| `use_params(params)` | Context manager; base implementation is a no-op |
| `copy()` | `copy.deepcopy(self)` |
| `to_disk(path)` | Calls `to_bytes()`, writes to file |
| `from_disk(path)` | Reads file, calls `from_bytes()` |

### Identity tracking

Each `Shim` instance is assigned a unique integer `id` at construction via a thread-safe class-level counter (`global_id`, `global_id_lock`). This id is used as part of the optimizer key when updating parameters, e.g. `(self.id, "parameter_name")`.

[thinc/shims/shim.py:1-75]()

---

## Two-Layer Architecture

The integration of any external framework requires two components working together:

**Diagram: Shim and Wrapper Architecture**

```mermaid
graph TD
    UserCode["User Code"]
    WrapperFn["Wrapper factory function\n(e.g. PyTorchWrapper)"]
    ThincModel["Model instance\n(standard thinc.model.Model)"]
    ShimInstance["Shim instance\n(e.g. PyTorchShim)\nstored in Model.shims[0]"]
    ExtModel["External model\n(e.g. torch.nn.Module)\nstored in Shim._model"]
    ConvertInputs["convert_inputs attr\nxp array -> framework tensor"]
    ConvertOutputs["convert_outputs attr\nframework tensor -> xp array"]
    Optimizer["thinc Optimizer\nused in finish_update"]

    UserCode -->|"calls"| WrapperFn
    WrapperFn -->|"constructs"| ThincModel
    WrapperFn -->|"constructs"| ShimInstance
    ThincModel -->|"Model.shims[0]"| ShimInstance
    ShimInstance -->|"Shim._model"| ExtModel
    ThincModel -->|"Model.attrs"| ConvertInputs
    ThincModel -->|"Model.attrs"| ConvertOutputs
    ConvertInputs -->|"used in forward()"| ShimInstance
    ConvertOutputs -->|"used in forward()"| ShimInstance
    ShimInstance -->|"calls"| Optimizer
```

Sources: [thinc/shims/shim.py](), [thinc/layers/pytorchwrapper.py](), [thinc/layers/tensorflowwrapper.py](), [thinc/layers/mxnetwrapper.py]()

---

## Concrete Shim Implementations

All three concrete shims follow the same structural pattern, adapting to each framework's autograd system.

**Diagram: Shim class hierarchy and module locations**

```mermaid
graph TD
    Shim["Shim\nthinc/shims/shim.py"]
    PyTorchShim["PyTorchShim\nthinc/shims/pytorch.py"]
    TensorFlowShim["TensorFlowShim\nthinc/shims/tensorflow.py"]
    MXNetShim["MXNetShim\nthinc/shims/mxnet.py"]
    PyTorchGradScaler["PyTorchGradScaler\nthinc/shims/pytorch_grad_scaler.py"]

    Shim --> PyTorchShim
    Shim --> TensorFlowShim
    Shim --> MXNetShim
    PyTorchShim -->|"uses"| PyTorchGradScaler
```

Sources: [thinc/shims/shim.py](), [thinc/shims/pytorch.py](), [thinc/shims/tensorflow.py](), [thinc/shims/mxnet.py]()

| Shim class | Wrapped type | Autograd mechanism | Gradient apply |
|---|---|---|---|
| `PyTorchShim` | `torch.nn.Module` | `torch.autograd.backward` | `optimizer(key, param, grad)` per named parameter |
| `TensorFlowShim` | `tf.keras.Model` | `tf.GradientTape` | `optimizer(key, flat_params, flat_grads)` for all variables |
| `MXNetShim` | Gluon model | `mx.autograd.backward` | `optimizer(key, flat_params, flat_grads)` for all params |

---

## Wrapper Factory Functions

Each framework has a corresponding factory function in `thinc/layers/` that accepts the native model object and returns a standard `Model`. These are registered in `registry.layers` so they can be referenced from config files.

| Factory function | Registry name | File |
|---|---|---|
| `PyTorchWrapper` | `PyTorchWrapper.v1` | `thinc/layers/pytorchwrapper.py` |
| `PyTorchWrapper_v2` | `PyTorchWrapper.v2` | `thinc/layers/pytorchwrapper.py` |
| `PyTorchWrapper_v3` | `PyTorchWrapper.v3` | `thinc/layers/pytorchwrapper.py` |
| `TensorFlowWrapper` | — | `thinc/layers/tensorflowwrapper.py` |
| `MXNetWrapper` | `MXNetWrapper.v1` | `thinc/layers/mxnetwrapper.py` |

Each wrapper stores:
- The shim in `Model.shims[0]`
- `convert_inputs` and `convert_outputs` callables in `Model.attrs`

[thinc/layers/pytorchwrapper.py:39-76](), [thinc/layers/tensorflowwrapper.py:88-114](), [thinc/layers/mxnetwrapper.py:10-48]()

---

## The Forward Pass Pattern

All three wrapper forward functions follow the same protocol, defined by the `forward` function in each layer module:

**Diagram: Forward and backward data flow through a wrapper**

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant forward as "forward() in wrapper layer"
    participant convert_inputs as "convert_inputs()"
    participant shim as "Shim.__call__()"
    participant ext as "External Model"
    participant convert_outputs as "convert_outputs()"

    Caller->>forward: "X (xp array), is_train"
    forward->>convert_inputs: "model, X, is_train"
    convert_inputs-->>forward: "X_framework (ArgsKwargs), get_dX"
    forward->>shim: "X_framework, is_train"
    shim->>ext: "forward pass"
    ext-->>shim: "Y_framework"
    shim-->>forward: "Y_framework, backprop_fn"
    forward->>convert_outputs: "model, Y_framework, is_train"
    convert_outputs-->>forward: "Y (xp array), get_dY_framework"
    forward-->>Caller: "Y, backprop closure"

    Note over Caller,convert_outputs: "Backward pass (called later)"
    Caller->>forward: "backprop(dY)"
    forward->>convert_outputs: "get_dY_framework(dY)"
    convert_outputs-->>forward: "dY_framework"
    forward->>shim: "backprop_fn(dY_framework)"
    shim->>ext: "autograd backward"
    ext-->>shim: "dX_framework"
    shim-->>forward: "dX_framework (ArgsKwargs)"
    forward->>convert_inputs: "get_dX(dX_framework)"
    convert_inputs-->>forward: "dX (xp array)"
    forward-->>Caller: "dX"
```

Sources: [thinc/layers/pytorchwrapper.py:217-234](), [thinc/layers/tensorflowwrapper.py:117-136](), [thinc/layers/mxnetwrapper.py:51-68]()

### The `ArgsKwargs` contract

The shims expect inputs packaged as `ArgsKwargs` (see [3.2](#3.2)). The default `convert_inputs` functions handle four input shapes automatically:

| Input type | Converted to `ArgsKwargs` as |
|---|---|
| Single array | `ArgsKwargs(args=(array,), kwargs={})` |
| `list` or `tuple` | `ArgsKwargs(args=tuple(arrays), kwargs={})` |
| `dict` | `ArgsKwargs(args=(), kwargs=dict)` |
| `ArgsKwargs` | passed through unchanged |

The `ArgsKwargs` is unpacked directly into the external model's forward method as `model(*args, **kwargs)`.

[thinc/layers/pytorchwrapper.py:240-272](), [thinc/layers/tensorflowwrapper.py:145-174](), [thinc/layers/mxnetwrapper.py:74-105]()

---

## The `finish_update` Protocol

After backpropagation, the thinc training loop calls `model.finish_update(optimizer)` on the wrapper `Model`. The `Model` class delegates this call to each shim in `model.shims`. Inside the shim's `finish_update`, the parameters and gradients from the external framework are extracted, passed to the thinc `Optimizer`, and the updated parameters are written back.

**For `PyTorchShim`:** iterates `model.named_parameters()`, calls `optimizer((shim_id, name), param, grad)` per parameter, writes the result back via `xp2torch`. ([thinc/shims/pytorch.py:172-188]())

**For `TensorFlowShim`:** concatenates all trainable variable parameters and gradients into flat arrays, calls `optimizer((shim_id, "tensorflow-shim"), flat_params, flat_grads)`, then writes slices back to each variable. ([thinc/shims/tensorflow.py:133-162]())

**For `MXNetShim`:** same flat concatenation approach as TensorFlow, using `mxnet.current_context()` to gather parameters. ([thinc/shims/mxnet.py:61-84]())

---

## Serialization

The `Model` class treats shims differently from regular sublayers. Rather than msgpack-serializing shim state, it calls `shim.to_bytes()` / `shim.from_bytes()`.

| Shim | Serialization approach |
|---|---|
| `PyTorchShim` | `torch.save(model.state_dict(), BytesIO())`, wrapped in msgpack with config. Supports custom `serialize_model` / `deserialize_model` callbacks (v3). |
| `TensorFlowShim` | Attempts `model.save(h5py_file, save_format="h5")`; falls back to a catalogue-name + weights tuple for subclassed models. |
| `MXNetShim` | Uses `model.save_parameters(tempfile)`, reads bytes, wraps in msgpack. |

The default PyTorch serialize/deserialize functions are `default_serialize_torch_model` and `default_deserialize_torch_model` in [thinc/shims/pytorch.py:228-263]().

---

## GPU Memory Sharing

When both thinc's `CupyOps` backend and a framework are used together on GPU, they each maintain separate memory pools, which can cause out-of-memory errors. thinc solves this with custom CuPy allocators in [thinc/backends/_cupy_allocators.py]():

| Allocator function | Delegates allocation to |
|---|---|
| `cupy_pytorch_allocator` | PyTorch (`torch.zeros` on GPU) |
| `cupy_tensorflow_allocator` | TensorFlow (`tensorflow.zeros`, converted via dlpack) |

`PyTorchShim.__init__` automatically activates `cupy_pytorch_allocator` via `set_gpu_allocator("pytorch")` when both CuPy and PyTorch are detected. [thinc/shims/pytorch.py:85-91]()

---

## `use_params` Context Manager

Each shim implements `use_params(params)`, which temporarily swaps in a different set of parameters (typically optimizer averages) during the context, then restores the originals:

- `PyTorchShim.use_params`: loads a filtered subset of `params` dict into `model.state_dict()`, restores on exit. [thinc/shims/pytorch.py:190-203]()
- `TensorFlowShim.use_params`: uses `layer.set_weights()` / `_create_state_dict()`. [thinc/shims/tensorflow.py:184-204]()
- `MXNetShim`: inherits the no-op from `Shim` base.

---

## Summary of Module Locations

| Component | Module |
|---|---|
| `Shim` base class | `thinc/shims/shim.py` |
| `PyTorchShim` | `thinc/shims/pytorch.py` |
| `PyTorchGradScaler` | `thinc/shims/pytorch_grad_scaler.py` |
| `TensorFlowShim` | `thinc/shims/tensorflow.py` |
| `MXNetShim` | `thinc/shims/mxnet.py` |
| `PyTorchWrapper` / `PyTorchWrapper_v2` / `PyTorchWrapper_v3` | `thinc/layers/pytorchwrapper.py` |
| `TensorFlowWrapper` / `keras_subclass` | `thinc/layers/tensorflowwrapper.py` |
| `MXNetWrapper` | `thinc/layers/mxnetwrapper.py` |
| CuPy memory allocators | `thinc/backends/_cupy_allocators.py` |
| Framework availability flags | `thinc/compat.py` (see [2.3](#2.3)) |

---

