<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 9 Neural Networks and Training · fetched 2026-11-17 -->

# Neural Networks and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/abstractions3.py](docs/abstractions3.py)
- [docs/tensor/creation.md](docs/tensor/creation.md)
- [docs/tensor/elementwise.md](docs/tensor/elementwise.md)
- [docs/tensor/movement.md](docs/tensor/movement.md)
- [docs/tensor/ops.md](docs/tensor/ops.md)
- [docs/tensor/properties.md](docs/tensor/properties.md)
- [examples/beautiful_mnist.py](examples/beautiful_mnist.py)
- [tinygrad/nn/__init__.py](tinygrad/nn/__init__.py)
- [tinygrad/nn/optim.py](tinygrad/nn/optim.py)

</details>



`tinygrad.nn` provides a high-level framework for defining neural network modules, managing model state, training with various optimizers, and loading data. Unlike frameworks that require subclassing a specific base module class, tinygrad models are plain Python classes with `Tensor` attributes, where parameters and buffers are discovered dynamically by introspection through functions like `get_parameters()` and `get_state_dict()` [tinygrad/nn/state.py:89-126]().

This page offers a high-level overview of the neural network modules, training infrastructure, and model persistence strategies. For detailed technical information, see the linked child pages that specialize in model state management, training loops and optimizers, data loading pipelines, and the built-in LLM server.

---

## Module Structure and NN Components

The `tinygrad.nn` package centralizes essential pieces for neural network construction and training:

- **Core layer implementations:** Convolutional layers (1d, 2d, transposed), linear layers, various normalization layers (BatchNorm, LayerNorm, RMSNorm), and embedding layers [tinygrad/nn/__init__.py:8-364]().
- **Training helpers:** Optimizers for gradient updates, schedulers for learning rate adjustment [tinygrad/nn/optim.py:7-179]().
- **State handling:** Save/load model checkpoints including interoperability with SafeTensors, PyTorch `.pth`, and GGUF formats [tinygrad/nn/state.py:51-184]().
- **Data loading utilities:** Multiprocessed loaders and dataset transformations [tinygrad/nn/datasets.py:6]().
- **LLM Server:** A built-in server for transformer-based large language model inference with tokenization and streaming [tinygrad/llm/:27]().

### Neural Network Layers

Modules in `tinygrad.nn` are mostly lightweight Python classes exposing parameters as `Tensor` attributes marked `is_param=True`. For example:

- **BatchNorm:** Implements batch normalization with running stats tracking and affine transforms, controlling behavior based on global `TRAINING` mode [tinygrad/nn/__init__.py:8-60]().
- **Conv1d and Conv2d:** Standard convolutional layers with padding options including `"same"` padding. Use `Tensor.conv2d` internally [tinygrad/nn/__init__.py:62-109]().
- **ConvTranspose layers:** Spatial transpose convolutions for 1d and 2d input [tinygrad/nn/__init__.py:111-153]().
- **Linear:** Fully connected layers performing linear transformations [tinygrad/nn/__init__.py:156-178]().
- **Normalization layers:** Includes GroupNorm, InstanceNorm, LayerNorm, RMSNorm supporting various axes and affine parameters [tinygrad/nn/__init__.py:191-258]().
- **Embedding:** Embedding layers optimized for lookup speed and gradient accumulation, with atomic operations support if enabled [tinygrad/nn/__init__.py:307-364]().

Modules respect the global training flag (`Context(TRAINING=1)`), which toggles behaviors like batchstats update or inference mode in normalization layers [tinygrad/nn/__init__.py:5-5](), [tinygrad/nn/optim.py:45-47]().

### NN Entity Mapping

```mermaid
graph TD
  NN["tinygrad/nn/__init__.py"] --> BatchNorm["BatchNorm / BatchNorm2d / BatchNorm3d"]
  NN --> Conv["Conv1d / Conv2d"]
  NN --> ConvTrans["ConvTranspose1d / ConvTranspose2d"]
  NN --> Linear["Linear"]
  NN --> Norms["GroupNorm / InstanceNorm / LayerNorm / RMSNorm"]
  NN --> Embedding["Embedding"]
```

Sources: [tinygrad/nn/__init__.py:8-364]()

---

## Training Infrastructure

Training in tinygrad builds on the core Tensor autograd system and the `Optimizer` hierarchy found in `tinygrad/nn/optim.py`. For comprehensive details on optimizers, gradient accumulation, and learning rate schedulers, see [Training Infrastructure](#9.2).

### Optimizer Base Class

- The `Optimizer` base class manages trainable parameters (`Tensor` objects with `is_param=True`) and associated buffers [tinygrad/nn/optim.py:7-15]().
- Supports fused optimization (`FUSE_OPTIM`), where parameters are concatenated into one tensor to minimize kernel dispatch overhead [tinygrad/nn/optim.py:18-22](), [tinygrad/nn/optim.py:48-53]().
- Exposes `step()` and `zero_grad()` methods controlling the update lifecycle [tinygrad/nn/optim.py:29-40]().
- Ensures `TRAINING` mode is enabled before allowing optimizer steps to occur [tinygrad/nn/optim.py:45-47]().

### Common Optimizers

- **SGD:** Standard stochastic gradient descent, optionally with momentum, weight decay, nesterov and classic momentum styles [tinygrad/nn/optim.py:74-80]().
- **Muon:** SGD with Newton-Schulz iterations and post-momentum weight decay for improved convergence [tinygrad/nn/optim.py:82-93]().
- **LARS:** Layer-wise adaptive rate scaling, useful for large batch sizes and large models [tinygrad/nn/optim.py:95-129]().
- **AdamW:** Decoupled weight decay Adam variant commonly used for transformer training [tinygrad/nn/optim.py:132-158]().

### Training Loop Integration

The typical training workflow involves calculating gradients via `Tensor.backward()` or `Tensor.gradient()` and updating parameters via an optimizer [test/unit/test_gradient.py:8-12](), [test/backend/test_tensor.py:48-144]().

1. Zero gradients (`opt.zero_grad()`) [tinygrad/nn/optim.py:29-33]().
2. Forward pass to compute loss.
3. Backward pass (`loss.backward()`) [test/backend/test_tensor.py:144-144]().
4. Call `opt.schedule_step()` to prepare the update, then `Tensor.realize()` to execute the updates [tinygrad/nn/optim.py:35-41]().

### Training Flow and Code Entities

```mermaid
graph TB
  subgraph TrainingInfrastructure ["Training Infrastructure Space"]
    Optimizer["Optimizer (tinygrad/nn/optim.py)"]
    AdamW["AdamW (tinygrad/nn/optim.py)"]
    Muon["Muon (tinygrad/nn/optim.py)"]
    LARS["LARS (tinygrad/nn/optim.py)"]
  end

  subgraph ExecutionFlow ["Execution Flow Space"]
    ZeroGrad["opt.zero_grad()"]
    Backward["loss.backward()"]
    ScheduleStep["opt.schedule_step()"]
    Realize["Tensor.realize()"]
  end

  Optimizer --> ZeroGrad
  ZeroGrad --> Backward
  Backward --> ScheduleStep
  ScheduleStep --> Realize
  AdamW -- "inherits" --> Optimizer
  LARS -- "inherits" --> Optimizer
  Muon -- "calls LARS" --> LARS
```

Sources: [tinygrad/nn/optim.py:7-158](), [test/unit/test_gradient.py:8-12](), [test/backend/test_tensor.py:48-144]()

---

## Model State Management and Persistence

Managing model persistence and interoperability with other frameworks is handled in `tinygrad/nn/state.py`. For details, see [Model State and Checkpointing](#9.1).

Key capabilities include:

- Recursive retrieval and setting of model parameters and buffers from nested Python objects [tinygrad/nn/state.py:89-112]().
- Support for saving and loading checkpoints using SafeTensors format, ensuring safety and efficiency [tinygrad/nn/state.py:51-86]().
- Loading of PyTorch `.pth` format weights, enabling interoperability with mainstream PyTorch models [test/unit/test_disk_tensor.py:30-48]().
- GGUF format support for quantized models commonly used in LLMs, handled by cooperation with `tinygrad/llm/gguf.py` [tinygrad/llm/gguf.py:4](), [test/unit/test_gguf.py:46-51]().

Sources: [tinygrad/nn/state.py:51-184](), [test/unit/test_disk_tensor.py:30-48]()

---

## Data Loading and Preprocessing

Data ingestion and preprocessing are implemented in `tinygrad/nn/datasets.py` with multiprocessed data loaders and shared memory optimizations for performance. These utilities are designed to simplify dataset preparation for training and evaluation. For comprehensive details, see [Data Loading](#9.3).

Sources: [tinygrad/nn/datasets.py:6]()

---

## Built-in LLM Server for Inference

tinygrad includes an integrated server for serving large language models (`tinygrad/llm/`), facilitating:

- Tokenization with the `SimpleTokenizer` component for human-readable text to token sequences [tinygrad/llm/tokenizer.py]().
- Model definitions specialized for GGUF quantized weights with MoE (Mixture-of-Experts) and MLA (Multi-Head Attention) implementations optimized for AMD GPUs [tinygrad/llm/model.py](), [tinygrad/llm/gguf.py:4]().
- Custom kernel support in `tinygrad/llm/kernels/` to accelerate inference.
- HTTP server interfaces supporting OpenAI-compatible streaming API and a web-based chat UI [tinygrad/llm/serve.py](), [tinygrad/llm/cli.py]().

For details, see [Built-in LLM Server](#9.4).

### LLM System Entities and Flow

```mermaid
graph LR
  subgraph LLMCode ["LLM Code Space"]
    Cli["cli.py"]
    Serve["serve.py"]
    Model["model.py"]
    Tokenizer["tokenizer.py: SimpleTokenizer"]
    GGUFLoader["gguf.py: gguf_load"]
    Kernels["kernels/"]
  end

  subgraph LLMLogic ["LLM Inference Flow"]
    HTTPServer["HTTP API Server"]
    QuantLoad["Quantized Weight Loading"]
    TokenStream["Token Streaming API"]
  end

  Cli --> HTTPServer
  Cli --> Tokenizer
  Serve --> HTTPServer
  Model --> GGUFLoader
  Model --> Kernels
  GGUFLoader --> QuantLoad
  HTTPServer --> TokenStream
```

Sources: [tinygrad/llm/gguf.py:4](), [tinygrad/llm/tokenizer.py](), [tinygrad/llm/model.py](), [tinygrad/llm/serve.py](), [tinygrad/llm/cli.py]()

---

## Summary

The tinygrad neural network and training system comprise:

- Lightweight neural network layers implemented as plain classes wrapping `Tensor` operations [tinygrad/nn/__init__.py]().
- Flexible optimizer formalism that supports fused updates and cutting-edge optimizers like Muon [tinygrad/nn/optim.py]().
- Robust checkpoint and state dict management compatible with SafeTensors, PyTorch, and GGUF [tinygrad/nn/state.py]().
- Multiprocessing data loaders with batch preprocessing pipelines [tinygrad/nn/datasets.py:6]().
- A built-in transformer inference server targeting LLM workflows with custom kernels and streaming support [tinygrad/llm/:27]().

Together, these components provide a minimalist yet powerful framework for building, training, and deploying neural network models.

---

### Related Documentation

- **[Model State and Checkpointing](#9.1)** — State dict management and GGUF/SafeTensors support.
- **[Training Infrastructure](#9.2)** — Optimizers, schedulers, and gradient accumulation.
- **[Data Loading](#9.3)** — Multiprocessing data loaders and shared memory.
- **[Built-in LLM Server](#9.4)** — HTTP inference server and tokenization.

Sources:  
[tinygrad/nn/__init__.py:1-364](), [tinygrad/nn/optim.py:1-179](), [test/unit/test_gradient.py:8-12](), [test/backend/test_tensor.py:48-144](), [tinygrad/nn/state.py:1-184](), [tinygrad/nn/datasets.py:6](), [tinygrad/llm/gguf.py:4](), [tinygrad/llm/tokenizer.py](), [tinygrad/llm/model.py](), [tinygrad/llm/serve.py](), [tinygrad/llm/cli.py]()

---

