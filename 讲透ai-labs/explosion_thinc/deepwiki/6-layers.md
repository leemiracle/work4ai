<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 6 Layers · fetched 2026-11-19 -->

# Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/api.py](thinc/api.py)
- [thinc/layers/__init__.py](thinc/layers/__init__.py)
- [thinc/layers/embed.py](thinc/layers/embed.py)
- [thinc/layers/hashembed.py](thinc/layers/hashembed.py)
- [thinc/layers/linear.py](thinc/layers/linear.py)
- [thinc/layers/lstm.py](thinc/layers/lstm.py)
- [thinc/layers/maxout.py](thinc/layers/maxout.py)
- [thinc/layers/mish.py](thinc/layers/mish.py)
- [thinc/layers/relu.py](thinc/layers/relu.py)
- [thinc/layers/remap_ids.py](thinc/layers/remap_ids.py)
- [thinc/layers/softmax.py](thinc/layers/softmax.py)
- [thinc/tests/layers/test_layers_api.py](thinc/tests/layers/test_layers_api.py)
- [website/docs/api-layers.md](website/docs/api-layers.md)

</details>



This page covers the `thinc.layers` package: the general pattern by which all layers are constructed, the five major layer categories, and how they integrate with the rest of the system. Detailed documentation for each category lives in the subsections:

- Weight-bearing dense layers → [Weight Layers](#6.1)
- Lookup and hash-based embeddings → [Embedding Layers](#6.2)
- Sequential recurrent models → [Recurrent Layers](#6.3)
- Model composition functions → [Combinators](#6.4)
- Pooling and data-shape adapters → [Reduction and Data Transformation Layers](#6.5)

For the `Model` class itself (the object every layer returns) see [The Model Class](#3.1). For external-framework wrappers such as `PyTorchWrapper` and `TensorFlowWrapper`, see [External Framework Integration](#8).

---

## Package Structure

All layers are implemented as individual modules under `thinc/layers/` and re-exported through `thinc/layers/__init__.py` [thinc/layers/__init__.py:1-170](). The entire collection is then re-exported again through `thinc/api.py` [thinc/api.py:23-105](), making `from thinc.api import <LayerName>` the standard import pattern.

**Layer category overview**

| Category | Representative functions | Subsection |
|---|---|---|
| Weight layers | `Linear`, `Relu`, `Mish`, `Maxout`, `Softmax`, `Gelu`, `Dish`, `LayerNorm`, `Dropout` | [6.1](#6.1) |
| Embedding layers | `Embed`, `HashEmbed` | [6.2](#6.2) |
| Recurrent layers | `LSTM`, `PyTorchLSTM` | [6.3](#6.3) |
| Combinators | `chain`, `concatenate`, `add`, `clone`, `residual`, `bidirectional`, `map_list`, `tuplify`, `expand_window` | [6.4](#6.4) |
| Reduction & transforms | `reduce_mean`, `reduce_max`, `reduce_sum`, `reduce_first`, `reduce_last`, `with_array`, `with_padded`, `with_ragged`, `strings2arrays`, `remap_ids`, `SparseLinear` | [6.5](#6.5) |
| Framework wrappers | `PyTorchWrapper`, `TensorFlowWrapper`, `MXNetWrapper`, `TorchScriptWrapper_v1` | [8](#8) |

---

## The Layer-Creation Pattern

Every layer in `thinc.layers` follows the same three-function structure:

**Layer structure diagram**

```mermaid
graph TD
    subgraph "thinc/layers/linear.py (example)"
        A["Linear() - creation function\n@registry.layers('Linear.v1')"]
        B["forward(model, X, is_train)\n→ Tuple[OutT, Callable]"]
        C["init(init_W, init_b, model, X, Y)\n→ None"]
    end

    A -->|"constructs Model with\nforward=forward\ninit=partial(init,...)"| D["Model[Floats2d, Floats2d]"]
    B -->|"closes over intermediate values\nfor use in backprop"| E["backprop(dY) → InT"]
    C -->|"calls model.set_dim()\nmodel.set_param()"| D
    D -->|"registered under"| F["registry.layers"]
```

Sources: [thinc/layers/linear.py:1-62](), [thinc/layers/relu.py:1-71](), [thinc/layers/mish.py:1-77](), [thinc/layers/maxout.py:1-83]()

### Creation function

Each public function (e.g. `Linear`, `Relu`, `Mish`) is decorated with `@registry.layers("Name.vN")`. It:
1. Resolves any `None` defaults for `init_W` and `init_b` to standard initializers.
2. Constructs and returns a `Model` instance via `Model(name, forward, init=..., dims={...}, params={...}, attrs={...})`.
3. Optionally wraps the result in `chain(...)` to append `LayerNorm` or `Dropout` when the `normalize` or `dropout` arguments are provided.

### Forward function

The `forward` function has the signature `forward(model, X, is_train) -> Tuple[output, backprop_fn]`. It:
- Reads parameters with `model.get_param(...)`.
- Computes the output using `model.ops.*` methods (e.g. `model.ops.gemm`, `model.ops.affine`, `model.ops.relu`).
- Defines and returns a `backprop` closure that accumulates gradients via `model.inc_grad(...)`.

### Init function

The `init` function has the signature `init(model, X=None, Y=None)` (often partially applied with initializer callables). It:
- Infers missing dimensions from sample data using `get_width(X)` / `get_width(Y)`.
- Allocates parameters by calling `model.set_param("W", init_W(model.ops, shape))`.

---

## Layer Anatomy: Detailed Data Flow

**Forward and backward pass data flow**

```mermaid
graph LR
    X["X\n(input array)"] --> FWD["forward(model, X, is_train)"]
    FWD --> Y["Y\n(output array)"]
    FWD --> BP["backprop(dY) closure\n(captures X, Y, W, mask, etc.)"]
    dY["dY\n(upstream gradient)"] --> BP
    BP --> dX["dX\n(input gradient)"]
    BP -->|"model.inc_grad('W', dW)"| GRAD["model._grads\n(accumulated gradients)"]
    PARAMS["model._params\n(W, b, E, LSTM, ...)"] -->|"model.get_param('W')"| FWD
```

Sources: [thinc/layers/linear.py:35-46](), [thinc/layers/relu.py:44-56](), [thinc/layers/lstm.py:118-156]()

---

## Registry Integration

Every creation function is registered under `registry.layers` from [thinc/config.py](#5.1), using versioned names. This enables layers to be instantiated from config files.

```toml
# Config file example
[model]
@layers = "Linear.v1"
nO = 128
nI = 64
```

The versioning convention (`v1`, `v2`) allows breaking changes to a layer's interface without removing the original. For example, `Softmax.v1` and `Softmax_v2` (registered as `"Softmax.v2"`) exist side by side in [thinc/layers/softmax.py]() [thinc/layers/softmax.py:13-60]().

---

## Layer Dependency Map

**Module-level import topology for thinc.layers**

```mermaid
graph TD
    API["thinc.api"] -->|"re-exports all"| INIT["thinc/layers/__init__.py"]

    INIT --> WL["Weight layers\nlinear.py  relu.py  mish.py\nmaxout.py  softmax.py  gelu.py\ndish.py  swish.py  layernorm.py\ndropout.py  sigmoid.py  clipped_linear.py\nhard_swish.py  hard_swish_mobilenet.py"]

    INIT --> EL["Embedding layers\nembed.py  hashembed.py"]

    INIT --> RL["Recurrent layers\nlstm.py"]

    INIT --> CB["Combinators\nchain.py  add.py  clone.py\nconcatenate.py  residual.py\nbidirectional.py  map_list.py\ntuplify.py  expand_window.py"]

    INIT --> DT["Reduction & transforms\nreduce_mean.py  reduce_max.py\nreduce_sum.py  reduce_first.py  reduce_last.py\nwith_array.py  with_padded.py  with_ragged.py\nstrings2arrays.py  remap_ids.py\nsparselinear.py  list2ragged.py  ragged2list.py\nlist2padded.py  padded2list.py"]

    INIT --> FW["Framework wrappers\npytorchwrapper.py  tensorflowwrapper.py\nmxnetwrapper.py  torchscriptwrapper.py\nlstm.py (PyTorchLSTM)"]

    WL --> MODEL["thinc.model.Model"]
    EL --> MODEL
    RL --> MODEL
    CB --> MODEL
    DT --> MODEL
    FW --> MODEL
    FW --> SHIMS["thinc.shims\n(PyTorchShim, TensorFlowShim, ...)"]
```

Sources: [thinc/layers/__init__.py:1-170](), [thinc/api.py:23-105]()

---

## Common Parameters

Many weight-bearing layers share a consistent set of constructor parameters:

| Parameter | Type | Description |
|---|---|---|
| `nO` | `Optional[int]` | Output vector width. Inferred from data if `None`. |
| `nI` | `Optional[int]` | Input vector width. Inferred from data if `None`. |
| `init_W` | `Optional[Callable]` | Initializer for the weights matrix `W`. Defaults vary by activation. |
| `init_b` | `Optional[Callable]` | Initializer for the bias vector `b`. Defaults to `zero_init`. |
| `dropout` | `Optional[float]` | When set, appends a `Dropout` layer via `chain`. |
| `normalize` | `bool` | When `True`, appends a `LayerNorm` layer via `chain`. |

The `normalize` and `dropout` parameters are present on `Relu`, `Mish`, `Maxout`, `Gelu`, `Swish`, `Dish`, and related activation layers. When both are set, the chain becomes: `[core layer] >> LayerNorm >> Dropout`.

Sources: [thinc/layers/relu.py:17-41](), [thinc/layers/mish.py:17-44](), [thinc/layers/maxout.py:17-42]()

---

## Dimension Inference

Dimensions (`nO`, `nI`) can be left as `None` at construction time and filled in lazily during `model.initialize(X, Y)`. The `init` function receives sample `X` and `Y` values and calls `model.set_dim("nI", get_width(X))` and `model.set_dim("nO", get_width(Y))` to populate them.

This means the following is valid:

```python
# nO and nI resolved from X and Y during initialize()
model = chain(Linear(), Relu(), Softmax())
model.initialize(X=sample_X, Y=sample_Y)
```

Combinators such as `chain` propagate dimension information between layers during initialization. See [Combinators](#6.4) for details.

Sources: [thinc/layers/linear.py:49-61](), [thinc/layers/relu.py:59-71](), [thinc/layers/maxout.py:69-82]()

---

