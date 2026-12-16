<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 11 Examples and Tutorials · fetched 2026-11-19 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [examples/00_intro_to_thinc.ipynb](examples/00_intro_to_thinc.ipynb)
- [examples/01_intro_model_definition_methods.ipynb](examples/01_intro_model_definition_methods.ipynb)
- [examples/02_transformers_tagger_bert.ipynb](examples/02_transformers_tagger_bert.ipynb)
- [examples/03_pos_tagger_basic_cnn.ipynb](examples/03_pos_tagger_basic_cnn.ipynb)
- [examples/03_textcat_basic_neural_bow.ipynb](examples/03_textcat_basic_neural_bow.ipynb)
- [examples/04_configure_gpu_memory.ipynb](examples/04_configure_gpu_memory.ipynb)
- [examples/05_benchmarking_layers.ipynb](examples/05_benchmarking_layers.ipynb)
- [examples/05_visualizing_models.ipynb](examples/05_visualizing_models.ipynb)
- [examples/06_predicting_like_terms.ipynb](examples/06_predicting_like_terms.ipynb)
- [examples/benchmarks/lstm_tagger.py](examples/benchmarks/lstm_tagger.py)
- [examples/transformers_tagger.py](examples/transformers_tagger.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [thinc/__init__.py](thinc/__init__.py)
- [thinc/layers/strings2arrays.py](thinc/layers/strings2arrays.py)
- [thinc/tests/layers/test_basic_tagger.py](thinc/tests/layers/test_basic_tagger.py)
- [thinc/tests/layers/test_mnist.py](thinc/tests/layers/test_mnist.py)
- [thinc/tests/layers/test_transforms.py](thinc/tests/layers/test_transforms.py)
- [thinc/tests/layers/test_with_debug.py](thinc/tests/layers/test_with_debug.py)
- [website/docs/_quickstart.json](website/docs/_quickstart.json)
- [website/docs/_tutorials.json](website/docs/_tutorials.json)
- [website/docs/_type_links.json](website/docs/_type_links.json)
- [website/docs/index.md](website/docs/index.md)
- [website/docs/install.md](website/docs/install.md)

</details>



This page documents the runnable examples and tutorial notebooks in the `examples/` directory of the thinc repository. Each entry describes what the example demonstrates, which thinc APIs it exercises, and where the relevant source is located. For documentation of the underlying subsystems—`Model`, `Ops`, the config registry, layers, optimizers, and framework integrations—see pages [3](#3), [4](#4), [5](#5), [6](#6), [7](#7), and [8](#8) respectively.

---

## Overview of Available Examples

The `examples/` directory contains Jupyter notebooks (`.ipynb`) and standalone Python scripts (`.py`). They are designed to be run interactively or as scripts. Most notebooks install their own dependencies via `!pip install` cells.

| File | Format | Topic |
|---|---|---|
| `examples/00_intro_to_thinc.ipynb` | Notebook | MNIST model, config system, framework wrappers |
| `examples/01_intro_model_definition_methods.ipynb` | Notebook | `Model` API, combinators, dimension inference |
| `examples/02_transformers_tagger_bert.ipynb` | Notebook | BERT POS tagger via Hugging Face + PyTorch |
| `examples/03_pos_tagger_basic_cnn.ipynb` | Notebook | CNN POS tagger, three config approaches |
| `examples/03_textcat_basic_neural_bow.ipynb` | Notebook | Neural bag-of-words text classifier |
| `examples/04_configure_gpu_memory.ipynb` | Notebook | Shared CuPy + PyTorch/TensorFlow memory pool |
| `examples/04_parallel_training_ray.ipynb` | Notebook | Parallel training with Ray |
| `examples/05_benchmarking_layers.ipynb` | Notebook | Custom `benchmark` layer, execution timing |
| `examples/05_visualizing_models.ipynb` | Notebook | Graphviz/pydot model visualization |
| `examples/06_predicting_like_terms.ipynb` | Notebook | Regression model on math expressions |
| `examples/transformers_tagger.py` | Script | Script version of BERT tagger |
| `examples/benchmarks/lstm_tagger.py` | Script | LSTM vs. PyTorchLSTM speed benchmark |

Sources: [README.md:62-90](), [website/docs/_tutorials.json:1-58]()

---

## Notebook Map: APIs Exercised

The following diagram shows which thinc API components each major example directly exercises.

**Notebook-to-API dependency map**

```mermaid
graph TD
    N00["00_intro_to_thinc"]
    N01["01_intro_model_definition_methods"]
    N02["02_transformers_tagger_bert"]
    N03cnn["03_pos_tagger_basic_cnn"]
    N03bow["03_textcat_basic_neural_bow"]
    N04gpu["04_configure_gpu_memory"]
    N05bench["05_benchmarking_layers"]
    N05viz["05_visualizing_models"]
    N06["06_predicting_like_terms"]

    chain["chain()"]
    Model["Model class"]
    Config["Config / registry"]
    PyTorchWrapper["PyTorchWrapper"]
    prefer_gpu["prefer_gpu / require_gpu"]
    use_pytorch_for_gpu_memory["use_pytorch_for_gpu_memory"]
    Adam["Adam"]
    HashEmbed["HashEmbed"]
    strings2arrays["strings2arrays"]
    with_array["with_array"]
    reduce_mean["reduce_mean / reduce_sum"]
    Embed["Embed"]
    list2ragged["list2ragged"]
    Softmax["Softmax"]
    Relu["Relu"]
    Mish["Mish"]

    N00 --> chain
    N00 --> Config
    N00 --> PyTorchWrapper
    N00 --> prefer_gpu
    N00 --> Adam
    N00 --> Relu
    N00 --> Softmax

    N01 --> Model
    N01 --> chain
    N01 --> Embed
    N01 --> Relu

    N02 --> PyTorchWrapper
    N02 --> Config
    N02 --> prefer_gpu
    N02 --> use_pytorch_for_gpu_memory
    N02 --> with_array
    N02 --> Softmax

    N03cnn --> HashEmbed
    N03cnn --> strings2arrays
    N03cnn --> with_array
    N03cnn --> Config
    N03cnn --> Relu
    N03cnn --> Softmax

    N03bow --> Embed
    N03bow --> list2ragged
    N03bow --> reduce_mean
    N03bow --> Config

    N04gpu --> prefer_gpu
    N04gpu --> use_pytorch_for_gpu_memory

    N05bench --> Model
    N05bench --> chain

    N05viz --> Model
    N05viz --> chain

    N06 --> Embed
    N06 --> Mish
    N06 --> list2ragged
    N06 --> reduce_sum
```

Sources: [examples/00_intro_to_thinc.ipynb:1-400](), [examples/01_intro_model_definition_methods.ipynb:1-230](), [examples/02_transformers_tagger_bert.ipynb:1-500](), [examples/03_pos_tagger_basic_cnn.ipynb:1-394](), [examples/03_textcat_basic_neural_bow.ipynb:1-273](), [examples/04_configure_gpu_memory.ipynb:1-139](), [examples/05_benchmarking_layers.ipynb:1-220](), [examples/05_visualizing_models.ipynb:1-130](), [examples/06_predicting_like_terms.ipynb:1-350]()

---

## `00_intro_to_thinc.ipynb` — Introductory MNIST Tutorial

**File:** [examples/00_intro_to_thinc.ipynb:1-400]()

This is the primary getting-started tutorial. It trains a two-hidden-layer ReLU network on MNIST and covers four topics sequentially.

### 1. Model definition and training loop

Constructs a model using `chain`, `Relu`, and `Softmax` from `thinc.api`. Calls `model.initialize(X=..., Y=...)` to trigger dimension inference, then runs a manual training loop using `model.begin_update`, `model.finish_update`, and `model.predict`. Batching is handled by `model.ops.multibatch`. The optimizer is created with `Adam(0.001)`.

Key methods in the training loop:
- `model.begin_update(X)` → returns `(Yh, backprop)`
- `backprop(Yh - Y)` → computes gradients
- `model.finish_update(optimizer)` → applies weight updates
- `model.predict(X)` → forward pass only

### 2. Operator overloading

Demonstrates `Model.define_operators({">>" : chain})` so that the `>>` infix operator becomes equivalent to `chain`. The same model is expressed as:

```
Relu(...) >> Relu(...) >> Softmax()
```

### 3. Config system

Shows `Config().from_str(CONFIG)` to parse TOML-like config strings, followed by `registry.resolve(config)` to construct all registered objects. Demonstrates:
- `@optimizers = "Adam.v1"` with `learn_rate`
- `@schedules = "warmup_linear.v1"` as a nested block under `optimizer.learn_rate`
- Variable interpolation with `${hyper_params:learn_rate}`
- Positional arguments to `chain` using `[model.*.relu1]` notation

### 4. Custom registry functions and framework wrappers

Registers a custom model factory using `@thinc.registry.layers("MNIST.v1")` and a dataset loader using `@thinc.registry.datasets("mnist_data.v1")`. Also covers wrapping PyTorch, TensorFlow, and MXNet models (using `PyTorchWrapper`, `TensorFlowWrapper`).

Sources: [examples/00_intro_to_thinc.ipynb:160-400]()

---

## `01_intro_model_definition_methods.ipynb` — Model API Reference

**File:** [examples/01_intro_model_definition_methods.ipynb:1-230]()

Focuses on the `Model` class API without full training loops. Topics include:

| Topic | Constructs used |
|---|---|
| Explicit dimension specification | `Linear(nI=16, nO=10)` |
| Dimension inference from data | `model.initialize(X=X, Y=Y)`, `model.get_dim("nI")` |
| Sequential composition | `chain(Linear(128), Linear())` |
| Parallel composition | `concatenate(Linear(n_hidden), Linear(n_hidden))` |
| Deep networks via cloning | `clone(Linear(), 5)`, `model.layers[0].set_dim("nO", n_hidden)` |
| Input/output transformation | `with_array(Linear(4, 2))` |
| Operator overloading | `Model.define_operators({">>" : chain, "|": concatenate, "+": add, "**": clone})` |
| Forward/backward pass | `model.begin_update(X)`, `backprop(dY)` |
| Parameter introspection | `model.get_param("W")`, `model.has_param("W")` |
| Gradient management | `model.get_grad("W")`, `model.inc_grad("W", dW)` |

Sources: [examples/01_intro_model_definition_methods.ipynb:1-230]()

---

## `02_transformers_tagger_bert.ipynb` — BERT Part-of-Speech Tagger

**File:** [examples/02_transformers_tagger_bert.ipynb:1-500]()

**Also available as a script:** [examples/transformers_tagger.py:1-219]()

Trains a POS tagger on the Universal Dependencies AnCora corpus using BERT via Hugging Face `transformers` and thinc's `PyTorchWrapper`. The notebook version uses a revised API with explicit wordpiece alignment; the script version is a simplified standalone.

**Architecture registered as `"TransformersTagger.v1"`:**

```
TransformersTokenizer  →  Transformer  →  with_array(Softmax(n_tags))
List[List[str]]           TokensPlus     List[Floats2d]
```

**Key data structures:**

- `TokensPlus` dataclass: holds `input_ids`, `attention_mask`, `token_type_ids` (PyTorch tensors), and `tok2wp` (alignment from tokens to first wordpiece index).
- `convert_transformer_inputs`: maps `TokensPlus` → `ArgsKwargs` for `PyTorchWrapper`.
- `convert_transformer_outputs`: maps PyTorch outputs → `List[Floats2d]` using `torch2xp`.

**Training specifics:**

- Uses `RAdam.v1` optimizer with `warmup_linear.v1` schedule.
- Separates logical batch size (number of examples) from physical batch size (words per sub-batch) via `minibatch_by_words`.
- Calls `optimizer.step_schedules()` after each outer batch to advance the learning rate schedule.
- Saves checkpoints with `model.to_disk(out_dir / f"{epoch}.bin")`.

**Config structure:**

```ini
[model]
@layers = "TransformersTagger.v1"
starter = "bert-base-multilingual-cased"

[optimizer]
@optimizers = "RAdam.v1"
weight_decay = 1e-8

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.01
warmup_steps = 3000
total_steps = 6000

[training]
batch_size = 128
words_per_subbatch = 2000
n_epoch = 10
```

Sources: [examples/02_transformers_tagger_bert.ipynb:1-500](), [examples/transformers_tagger.py:1-219]()

---

## `03_pos_tagger_basic_cnn.ipynb` — CNN POS Tagger (Three Config Approaches)

**File:** [examples/03_pos_tagger_basic_cnn.ipynb:1-394]()

Trains a CNN-based POS tagger on AnCora. Demonstrates three different ways to define and configure the same model architecture.

**Model architecture:**

```
strings2arrays()  →  with_array(
    HashEmbed(nO=width, nV=vector_width, column=0)
    >> expand_window(window_size=1)
    >> Relu(nO=width, nI=width*3)
    >> Relu(nO=width, nI=width)
    >> Softmax(nO=17, nI=width)
)
```

**Three workflows compared:**

| Approach | Description |
|---|---|
| **Code only** | Model defined directly in Python using `Model.define_operators` and `>>`. |
| **Config only** | Full model tree expressed in config using `[model.*.with_array.layer.*.hashembed]` etc. Not recommended for production. |
| **Code + config (recommended)** | Model definition wrapped in `@thinc.registry.layers("cnn_tagger.v1")`. Config references only top-level hyperparameters. |

The recommended approach registers the model factory function with typed arguments so the config system validates types before calling it:

```python
@thinc.registry.layers("cnn_tagger.v1")
def create_cnn_tagger(width: int, vector_width: int, nr_classes: int = 17):
    ...
```

Sources: [examples/03_pos_tagger_basic_cnn.ipynb:1-394]()

---

## `03_textcat_basic_neural_bow.ipynb` — Bag-of-Words Text Classifier

**File:** [examples/03_textcat_basic_neural_bow.ipynb:1-273]()

Implements a neural text classifier on the DBPedia Ontology dataset using a bag-of-words architecture.

**Registered as `"EmbedPoolTextcat.v1"`:**

```python
with_array(embed) >> list2ragged() >> reduce_mean() >> Softmax()
```

The `embed` argument is a `Model` passed in as a named argument in the config block, and stored as a ref via `model.set_ref("embed", embed)`. After loading data, the embedding's `nV` dimension (vocabulary size) is set dynamically:

```python
model.get_ref("embed").set_dim("nV", len(vocab) + 1)
```

This pattern—using `set_ref` / `get_ref` to expose inner layers for post-hoc configuration—is useful when a dimension depends on runtime data.

Sources: [examples/03_textcat_basic_neural_bow.ipynb:1-273]()

---

## `04_configure_gpu_memory.ipynb` — Shared GPU Memory Pool

**File:** [examples/04_configure_gpu_memory.ipynb:1-139]()

Explains the GPU memory fragmentation problem when combining thinc (CuPy) with PyTorch or TensorFlow, and shows how to resolve it.

**Problem:** Each framework maintains its own memory pool. Using two frameworks together causes unexpected OOM errors.

**Solution:** Route CuPy allocations through PyTorch's allocator.

```python
from thinc.api import require_gpu, use_pytorch_for_gpu_memory
require_gpu()
use_pytorch_for_gpu_memory()
```

After calling `use_pytorch_for_gpu_memory`, all CuPy memory allocations are serviced by PyTorch's memory pool. The notebook demonstrates this by tracking `torch.cuda.max_memory_allocated()` before and after allocating CuPy arrays. A similar mechanism exists for TensorFlow.

The functions used are defined in `thinc/backends/__init__.py` and re-exported from `thinc.api`.

Sources: [examples/04_configure_gpu_memory.ipynb:1-139]()

---

## `05_benchmarking_layers.ipynb` — Custom Benchmark Layer

**File:** [examples/05_benchmarking_layers.ipynb:1-220]()

Shows how to write a debugging wrapper layer that logs the timing of initialization, forward pass, and backward pass for any wrapped layer.

**The `benchmark` function signature:**

```python
def benchmark(layer, name=None) -> Model
```

It constructs a `Model` with a custom `forward` function that:
1. Starts a timer before calling `layer(X, is_train=is_train)`.
2. Stops it and logs the result.
3. Returns a custom backprop callback that also times the backward call.

The `benchmark` layer can be mapped to an operator (e.g. `@`) via `Model.define_operators`:

```python
with Model.define_operators({">>": chain, "@": benchmark}):
    model = (Linear(1) @ "first" >> Linear(1)) @ "outer"
```

This demonstrates operator overloading for a non-combinator function where the right-hand operand is a string (the `name` argument).

Sources: [examples/05_benchmarking_layers.ipynb:1-220]()

---

## `05_visualizing_models.ipynb` — Graphviz Model Visualization

**File:** [examples/05_visualizing_models.ipynb:1-130]()

Shows how to render a thinc `Model` graph using `pydot` and Graphviz. Requires `pydot` and `graphviz` packages (also listed in `requirements.txt`).

**Approach:**

1. Iterate over `model.layers`.
2. For each layer, extract `layer.name`, `layer.get_dim("nO")`, `layer.get_dim("nI")` (using `layer.has_dim` to handle unset dims).
3. Create `pydot.Node` objects and connect them with `pydot.Edge`.
4. Render to SVG with `dot.create_svg()`.

Shape labels only appear after `model.initialize(X=X, Y=Y)` has been called, since uninitialized dims return `None` from `layer.get_dim`.

The function `get_label(layer)` produces strings like `"relu|(32, 784)"`. Node IDs use `layer.id` (the `global_id` counter on `Model`).

Sources: [examples/05_visualizing_models.ipynb:1-130]()

---

## `06_predicting_like_terms.ipynb` — Math Expression Regression

**File:** [examples/06_predicting_like_terms.ipynb:1-350]()

Trains a regression model to count "like terms" in polynomial expressions (e.g. `4x + 2x - x + 7` → 3 like terms). Uses the external `mathy_core` package for problem generation and term counting.

**Input encoding:** Each character in the expression is mapped to a vocabulary index via `encode_input`, producing an `Ints2d` array (one row per character, one column with the index).

**Model (registered as `build_model`):**

```
with_array(Embed(n_hidden, vocab_size, column=0) >> Mish(n_hidden, dropout=0.1))
>> list2ragged()
>> reduce_sum()
>> residual(Mish(n_hidden, normalize=True)) ** 4
>> Mish(1)
```

Output shape is `(batch_size, 1)` — a scalar prediction per input.

Uses `L2Distance` for loss calculation and demonstrates that custom regression tasks can be addressed entirely with thinc's built-in layers.

Sources: [examples/06_predicting_like_terms.ipynb:1-350]()

---

## Script: `examples/transformers_tagger.py`

**File:** [examples/transformers_tagger.py:1-219]()

A self-contained command-line script (uses `typer`) implementing the transformers tagger. It registers:

- `"TransformersTagger.v1"` via `@thinc.registry.layers`
- `"transformers_tokenizer.v1"` via `@thinc.registry.layers`
- `"transformers_model.v1"` via `@thinc.registry.layers`

The `TokensPlus` dataclass [examples/transformers_tagger.py:94-102]() holds tokenizer outputs. The `minibatch_by_words` function [examples/transformers_tagger.py:197-214]() sorts batches by length and groups them by word count to avoid padding waste.

Data is loaded from `ml_datasets.ud_ancora_pos_tags()`. Model output is saved to disk using `model.to_disk`.

Sources: [examples/transformers_tagger.py:1-219]()

---

## Script: `examples/benchmarks/lstm_tagger.py`

**File:** [examples/benchmarks/lstm_tagger.py:1-163]()

Compares LSTM implementations by running forward and forward+backward passes on dummy sequence data.

**Architecture registered as `"LSTMTagger.v1"`:**

```
with_array(embed) → with_padded(encode) → with_array(predict) → list2padded()
```

Where:
- `embed`: `Embed.v1` layer
- `encode`: `LSTM.v1` or `PyTorchLSTM.v1` (swapped by the `--pytorch` flag)
- `predict`: `Linear.v1`

The script accepts `--numpy`, `--pytorch`, and `--generic` flags to select backends and LSTM implementations, and an optional `--gpu-id` to run on GPU. Config is inlined as a string and parsed with `registry.resolve(Config().from_str(CONFIG))`.

Reported results (from the file's docstring): PyTorchLSTM is approximately 3× faster than the NumpyOps LSTM on CPU.

Sources: [examples/benchmarks/lstm_tagger.py:1-163]()

---

## End-to-End Test Coverage

Two test files run integration tests that mirror example notebooks:

**`thinc/tests/layers/test_mnist.py`** [thinc/tests/layers/test_mnist.py:1-123]()

Tests `test_small_end_to_end` with three model variants:
- `create_relu_softmax`: uses `chain(clone(Relu(...), 2), Softmax(...))`
- `create_wrapped_pytorch`: wraps a `torch.nn.Module` via `PyTorchWrapper`
- `create_wrapped_tensorflow`: wraps a Keras `Sequential` via `TensorFlowWrapper`

**`thinc/tests/layers/test_basic_tagger.py`** [thinc/tests/layers/test_basic_tagger.py:1-86]()

Tests `create_embed_relu_relu_softmax` using `strings2arrays`, `with_array`, `HashEmbed`, `expand_window`, `Relu`, `Softmax`, loaded from `ml_datasets.ud_ancora_pos_tags`.

Both tests are marked `@pytest.mark.slow` and require `ml_datasets` to be installed (guarded with `pytest.importorskip`).

---

## Dependency Requirements for Examples

The following packages are needed to run specific examples, beyond the base thinc install:

| Package | Required for |
|---|---|
| `ml_datasets>=0.2.0` | MNIST, AnCora, DBPedia data loading |
| `transformers` | `02_transformers_tagger_bert`, `transformers_tagger.py` |
| `torch` | PyTorch wrapper examples, BERT tagger |
| `cupy` | GPU examples (`04_configure_gpu_memory`) |
| `tensorflow>=2.0` | TensorFlow wrapper examples |
| `pydot`, `graphviz` | `05_visualizing_models` |
| `mathy_core` | `06_predicting_like_terms` |
| `tqdm` | Training loop progress bars |
| `typer` | `transformers_tagger.py`, `benchmarks/lstm_tagger.py` |
| `syntok` | `03_textcat_basic_neural_bow` |

These are captured in [requirements.txt:1-32]() for the dev environment, and some are referenced in [setup.cfg:58-106]() as optional extras.