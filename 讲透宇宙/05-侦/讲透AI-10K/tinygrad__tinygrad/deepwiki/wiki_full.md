# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/developer/am.md](docs/developer/am.md)
- [docs/developer/developer.md](docs/developer/developer.md)
- [docs/developer/uop.md](docs/developer/uop.md)
- [docs/tinygpu.md](docs/tinygpu.md)
- [extra/gemm/triton_nv_matmul.py](extra/gemm/triton_nv_matmul.py)
- [mkdocs.yml](mkdocs.yml)
- [sz.py](sz.py)
- [test/external/external_benchmark_multitensor_allreduce.py](test/external/external_benchmark_multitensor_allreduce.py)
- [test/external/external_llm_eval.py](test/external/external_llm_eval.py)
- [test/external/external_test_simple_tokenizer.py](test/external/external_test_simple_tokenizer.py)
- [test/external/process_replay/README.md](test/external/process_replay/README.md)
- [test/external/process_replay/local.sh](test/external/process_replay/local.sh)
- [test/external/process_replay/reset.py](test/external/process_replay/reset.py)
- [test/null/test_schedule.py](test/null/test_schedule.py)
- [test/null/test_tensor_uop_mixin.py](test/null/test_tensor_uop_mixin.py)
- [tinygrad/mixin/__init__.py](tinygrad/mixin/__init__.py)
- [tinygrad/mixin/elementwise.py](tinygrad/mixin/elementwise.py)
- [tinygrad/mixin/rand.py](tinygrad/mixin/rand.py)
- [tinygrad/tensor.py](tinygrad/tensor.py)

</details>



This page introduces tinygrad: its purpose as a minimal neural network framework, its central design philosophy of lazy evaluation via a unified UOp graph, and a map of all major subsystems. Detailed documentation for each area is covered in child pages. For walkthrough usage and environment setup, see [Quick Start Guide](#1.1). For the compilation pipeline in depth, see [System Architecture](#1.2).

---

## What is tinygrad?

tinygrad is an end-to-end deep learning stack. It provides a `Tensor` library with autograd, an intermediate representation (IR) and compiler that fuse and lower kernels, JIT graph execution, and standard neural network primitives such as `nn`, `optim`, and `datasets`. The project emphasizes being minimal and hackable, focusing on reducing complexity and enhancing readability.

The primary entry point for users is the `Tensor` class implemented in `tinygrad/tensor.py`. The `Tensor` class offers a multi-dimensional matrix abstraction with support for lazy evaluation and automatic differentiation [tinygrad/tensor.py:44-146]().

Supported accelerators and devices are implemented with modularity, allowing easy backend addition. Common devices include:

| Device  | Backend file                       | Description                    |
|---------|----------------------------------|--------------------------------|
| METAL   | `tinygrad/runtime/ops_metal.py`  | Apple GPU support              |
| AMD     | `tinygrad/runtime/ops_amd.py`    | AMD GPUs via KFD               |
| NV      | `tinygrad/runtime/ops_nv.py`     | NVIDIA user-space driver       |
| CUDA    | `tinygrad/runtime/ops_cuda.py`   | CUDA runtime                  |
| CPU     | `tinygrad/runtime/ops_cpu.py`    | Reference CPU implementation  |
| WEBGPU  | `tinygrad/runtime/ops_webgpu.py` | WebGPU support                |

Sources: [tinygrad/tensor.py:44-146](), [tinygrad/uop/ops.py:1-123]()

---

## Core Design: Lazy Evaluation via Unified Operation Graph (UOp)

tinygrad’s computations are **lazy**: tensor operations like addition and matrix multiplication build an internal computation graph instead of running immediately.

At the core is the **UOp (Unified Operation)** graph node. Each `Tensor` contains a reference to a `UOp` describing its computation in a compact, immutable DAG [tinygrad/tensor.py:15-33](). This allows fusion, optimization, and delayed execution.

### UOp Node Structure

| Field   | Description                                                        |
|---------|-------------------------------------------------------------------|
| `op`    | Operation kind (from `Ops` enum, e.g., `ADD`, `SINK`, `CONST`) [tinygrad/uop/ops.py:5-40]() |
| `dtype` | Data type of the output                                           |
| `src`   | Tuple of input `UOp` nodes forming the inputs                     |
| `arg`   | Operation-specific metadata or constants                          |

UOps are interned and deduplicated to enable structural sharing and efficient rewriting.

### Pattern Matching and Graph Rewrites

tinygrad features a powerful **pattern matcher** (`PatternMatcher`) and graph rewrite engine (`graph_rewrite`) over UOps. These tools perform:

- Algebraic simplifications [tinygrad/uop/symbolic.py:10-110]()
- Device-specific lowering and kernel fusion [tinygrad/schedule/rangeify.py:1-139]()

This unified IR and rewriting system underpin core compiler optimizations.

For full details, see the [UOp Graph System](#3).

Sources: [tinygrad/tensor.py:15-33](), [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:10-110](), [tinygrad/schedule/rangeify.py:1-139]()

---

## System Architecture

tinygrad’s architecture is layered to clearly separate user-facing APIs, graph IR, compilation, execution, and device backends:

Diagram: "System Architecture Layering"
```mermaid
graph TD
    subgraph "User Interface Layer"
        Tensor["Tensor\n(tinygrad/tensor.py)"]
        NN["Neural Networks\n(tinygrad/nn/)"]
        Optim["Optimizers\n(tinygrad/nn/optim.py)"]
    end
    
    subgraph "Computation Graph Layer"
        UOp["UOp IR\n(tinygrad/uop/ops.py)"]
    end
    
    subgraph "Compilation Pipeline"
        Schedule["Schedule Creation\n(tinygrad/schedule/)"]
        Rangeify["Rangeify\n(tinygrad/schedule/rangeify.py)"]
    end
    
    subgraph "Execution & Realization Layer"
        RunLinear["run_linear()\n(tinygrad/engine/realize.py)"]
        Buffer["Buffer\n(tinygrad/device.py)"]
    end
    
    subgraph "Hardware Backend Layer"
        Compiled["Compiled Device\n(tinygrad/device.py)"]
    end
    
    Tensor --> NN
    Tensor --> Optim
    Tensor -- "builds" --> UOp
    
    UOp -- "transformed by" --> Schedule
    Schedule -- "lowers to" --> Rangeify
    
    RunLinear -- "dispatches to" --> Buffer
    Buffer -- "allocated on" --> Compiled
```

Highlights:

- **User Layer**: The `Tensor` API with neural nets and optimizers provides familiar front-end Python interfaces [tinygrad/tensor.py:44-146]().

- **Graph Layer**: `UOp` IR captures lazy computations as DAGs of operations [tinygrad/uop/ops.py:10-120]().

- **Compilation Layer**: `Schedule` partitions the UOp graph into kernels; `Rangeify` transforms higher-level ops into loops and memory ops [tinygrad/schedule/rangeify.py:1-154]().

- **Execution Layer**: `run_linear` executes compiled kernels; `Buffer` manages device memory [tinygrad/engine/realize.py:10-50](), [tinygrad/device.py:1-40]().

- **Hardware Layer**: Abstracts devices and runtimes to execute device-specific code.

For more details, see the [System Architecture](#1.2) page.

Sources: [tinygrad/tensor.py:44-146](), [tinygrad/uop/ops.py:10-120](), [tinygrad/schedule/rangeify.py:1-154](), [tinygrad/engine/realize.py:10-50](), [tinygrad/device.py:1-40]()

---

## End-to-End Data Flow

When evaluating a tensor, tinygrad executes this pipeline:

Diagram: "Tensor Realization Data Flow"
```mermaid
flowchart TD
    A["Tensor.realize()\n(tinygrad/tensor.py)"] --> B["create_linear_with_vars()\n(tinygrad/schedule/)"];
    B --> C["run_linear()\n(tinygrad/engine/realize.py)"];
    C --> D["Device-specific Kernel Execution\n(tinygrad/runtime/)"];

    subgraph "tinygrad/tensor.py"
        A
    end

    subgraph "tinygrad/schedule/"
        B["create_linear_with_vars\n(tinygrad/schedule/)"]
    end

    subgraph "tinygrad/engine/realize.py"
        C["run_linear\n(tinygrad/engine/realize.py)"]
    end

    subgraph "tinygrad/runtime/"
        D["Runtime Execution\n(ops_*.py)"]
    end
```

1. **Realize**: Calling `Tensor.realize()` triggers the evaluation of the lazy `UOp` graph.

2. **Scheduling**: `create_linear_with_vars()` breaks the computation graph into kernel-sized units, managing dependencies and memory.

3. **Rangeify and Indexing**: Tensor operations are lowered into explicit loops and buffer accesses.

4. **Execution**: `run_linear()` dispatches compiled kernels to the hardware backend for execution.

This pipeline efficiently bridges user-level code to optimized hardware kernels.

Sources: [tinygrad/tensor.py:15-33](), [tinygrad/schedule/__init__.py:1-80](), [tinygrad/engine/realize.py:10-50]()

---

## Major Subsystems Overview

| Subsystem           | Location                            | Role                                               |
|---------------------|-----------------------------------|--------------------------------------------------|
| Tensor API          | `tinygrad/tensor.py`               | Multi-dimensional tensors, autograd               |
| UOp Graph IR       | `tinygrad/uop/`                   | Core intermediate representation                   |
| Scheduling         | `tinygrad/schedule/`              | Dependency analysis, kernel grouping               |
| Codegen            | `tinygrad/codegen/`               | Translating UOps to device source/machine code     |
| Symbolic Optimizer  | `tinygrad/uop/symbolic.py`        | Algebraic simplification and rewriting             |
| Neural Networks     | `tinygrad/nn/`                    | Layers, loss functions, training infrastructure     |
| Runtime Backends    | `tinygrad/runtime/`               | Device-specific kernel execution and memory        |
| JIT Compilation    | `tinygrad/function.py`, `tinygrad/engine/realize.py` | JIT kernel capture and optimized dispatch           |

Further subdivisions, tests, and tools are detailed in the child pages.

---

## Getting Started and Architecture Details

- **[Quick Start Guide](#1.1)** — Step-by-step usage examples to create tensors, run operations, and understand lazy evaluation.

- **[System Architecture](#1.2)** — Deep dive into the compilation pipeline: from `Tensor` graphs to hardware executable kernels.

---

This overview acts as a roadmap for new contributors and users to understand tinygrad’s fundamental architecture, design decisions, and major components. For practical usage and deep technical insights, please explore the corresponding child pages.

---

Sources: [tinygrad/tensor.py:44-146](), [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:10-110](), [tinygrad/schedule/rangeify.py:1-154](), [tinygrad/engine/realize.py:10-50](), [tinygrad/device.py:1-40](), [docs/developer/developer.md:1-42]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/abstractions3.py](docs/abstractions3.py)
- [docs/mnist.md](docs/mnist.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/tensor/creation.md](docs/tensor/creation.md)
- [docs/tensor/elementwise.md](docs/tensor/elementwise.md)
- [docs/tensor/movement.md](docs/tensor/movement.md)
- [docs/tensor/ops.md](docs/tensor/ops.md)
- [docs/tensor/properties.md](docs/tensor/properties.md)
- [examples/beautiful_cifar.py](examples/beautiful_cifar.py)
- [examples/beautiful_mnist.py](examples/beautiful_mnist.py)
- [examples/beautiful_mnist_multigpu.py](examples/beautiful_mnist_multigpu.py)
- [examples/gradaccum_mnist.py](examples/gradaccum_mnist.py)
- [examples/llm.c/train_gpt2.py](examples/llm.c/train_gpt2.py)
- [examples/mnist_gan.py](examples/mnist_gan.py)
- [examples/vgg7.py](examples/vgg7.py)
- [extra/lr_scheduler.py](extra/lr_scheduler.py)
- [test/external/external_benchmark_llama_schedule.py](test/external/external_benchmark_llama_schedule.py)
- [tinygrad/nn/__init__.py](tinygrad/nn/__init__.py)
- [tinygrad/nn/optim.py](tinygrad/nn/optim.py)

</details>



This page provides a hands-on introduction to using tinygrad for basic tensor operations, device placement, and automatic differentiation. It covers creating tensors, performing computations, understanding the lazy evaluation model, running simple models, and includes a sample training loop.

For details on the internal compilation pipeline and system architecture, see [System Architecture](1.2). For advanced neural network training infrastructure, see [Training Infrastructure](9.2).

---

## Purpose and Scope

This guide demonstrates:

- Creating `Tensor` objects from various data sources (Python, NumPy, factory methods).
- Performing mathematical, reduction, and movement operations.
- Working with different devices and data types.
- Computing gradients with autograd via `.backward()`.
- Extracting data for inspection using `.numpy()` or `.item()`.
- Understanding the lazy evaluation model with `UOp` graphs.
- Running a simple neural network model on MNIST including training with optimizers.
- Leveraging the `TinyJit` decorator for just-in-time compilation.

Sources: [docs/quickstart.md:1-13](), [docs/mnist.md:1-60](), [examples/beautiful_mnist.py:1-48]()

---

## Installation and Importing

```python
from tinygrad import Tensor, dtypes, Device, TinyJit
import numpy as np
```

The core `Tensor` class [tinygrad/tensor.py:56-90]() is the primary interface for all tensor operations. Unlike PyTorch, tinygrad models are usually plain Python classes with `__call__` implementations rather than inheriting from `nn.Module` [tinygrad/nn/__init__.py:8-59]().

---

## Creating Tensors

### From Python Data

You can create `Tensor` objects directly from Python scalars, lists, tuples, or bytes:

```python
# Scalars
t_int = Tensor(42)          # uses default int dtype
t_float = Tensor(3.14)      # uses default float dtype

# Lists
t_1d = Tensor([1, 2, 3, 4, 5])
```

Internally, the constructor converts this Python data into the tinygrad `UOp` graph representing a tensor operation node. Scalars become constant `UOp.const` objects which are lazy operation nodes waiting for realization at runtime [tinygrad/tensor.py:56-90](). This lazy `UOp` graph supports device agnostic computation and delayed evaluation.

Creation Flow Diagram:

```mermaid
flowchart TB
    PyData["Python Data<br/>(int/float/list/bytes)"]
    TensorInit["Tensor.__init__<br/>tinygrad/tensor.py:56"]
    FromPy["UOp.const() or UOp.load_buffer()<br/>tinygrad/uop/ops.py"]
    UOpNode["UOp Object (Lazy eval)"]
    TensorObj["Tensor object holding .uop lazy graph"]

    PyData --> TensorInit
    TensorInit --> FromPy
    FromPy --> UOpNode
    UOpNode --> TensorObj
```
Sources: [tinygrad/tensor.py:56-90]()

### From NumPy Arrays

```python
import numpy as np
na = np.array([1, 2, 3, 4, 5])
t2 = Tensor(na)
```

NumPy arrays are seamlessly converted using `_from_np_dtype` mapping to tinygrad data types, then wrapped as lazy `Tensor` objects [tinygrad/tensor.py:56-90]().

Sources: [tinygrad/tensor.py:56-90]()

### Factory Methods

Tinygrad provides common tensor creation factory methods in mixins like `RandMixin`. Examples:

| Method                | Description                      | Source                           |
|-----------------------|--------------------------------|---------------------------------|
| `Tensor.rand(*shape)` | Random uniform in [0,1)         | [docs/tensor/creation.md:22]()  |
| `Tensor.randn(*shape)`| Normal distribution N(0,1)      | [docs/tensor/creation.md:24]()  |
| `Tensor.randint(*shape)`| Random integers                | [docs/tensor/creation.md:26]()  |
| `Tensor.arange(stop)` | Sequential integers             | [docs/tensor/creation.md:7]()   |

Sources: [docs/tensor/creation.md:1-33]()

---

## Data Types and Devices

### Specifying Data Types

All tensor creation methods accept a `dtype` argument. Supported data types are defined in `tinygrad.dtype`:

```python
from tinygrad import dtypes
t_int = Tensor([1, 2, 3], dtype=dtypes.int32)
t_float = Tensor([1.0, 2.0, 3.0], dtype=dtypes.float32)
```

Sources: [docs/quickstart.md:55-61]()

### Device Placement

Tensors are lazily assigned to devices such as CPU, METAL, CUDA, AMD, etc. You can specify device at creation:

```python
t_gpu = Tensor.zeros(2, 3, device="METAL")
```

Tinygrad normalizes device identifiers internally via `canonicalize_device()` ensuring consistent naming.

Device Canonicalization Flow:

```mermaid
flowchart LR
    UserInput["User Device Input (string)"]
    Canonicalize["canonicalize_device()<br/>tinygrad/device.py"]
    DeviceName["Standardized Device Name<br/>(e.g. 'METAL:0', 'CPU')"]

    UserInput --> Canonicalize --> DeviceName
```
Sources: [tinygrad/device.py:1-100]()

---

## Operations and Lazy Evaluation

### Lazy Evaluation Model

tinygrad builds a computation graph of `UOp` objects representing operations on tensors, but defers execution until `.realize()` or `.numpy()` is called.

Example:

```python
t1 = Tensor([1, 2, 3])
t2 = (t1 + 1) * 2  # builds UOp graph, no immediate calculation
print(t2.numpy())  # triggers realization and computes the result
```

The lazy evaluation lets the engine optimize whole graphs end-to-end before device execution [docs/quickstart.md:70-73]().

Sources: [docs/quickstart.md:70-76]()

### Math, Reduction, and Movement Operations

Tensors support wide categories of operations:

| Category         | Examples                                             | Docs Reference                          |
|------------------|-----------------------------------------------------|---------------------------------------|
| Elementwise Ops  | `add`, `sub`, `mul`, `div`, `relu`, `neg`           | [docs/tensor/elementwise.md:1-95]()   |
| Reduction Ops    | `sum`, `mean`, `max`, `min`, `any`                   | [docs/tensor/ops.md:1-21]()            |
| Movement Ops     | `reshape`, `permute`, `expand`, `pad`, `flatten`    | [docs/tensor/movement.md:1-32]()       |

Example usage:

```python
a = Tensor.ones(3, 3)
b = Tensor.eye(3)
c = a + b
d = c.sum(axis=1).relu()
```

Sources: [docs/tensor/elementwise.md:1-95](), [docs/tensor/ops.md:1-21](), [docs/tensor/movement.md:1-32]()

---

## Automatic Differentiation

Tinygrad supports automatic differentiation with `.backward()` which traverses the lazy graph to calculate gradients.

Example:

```python
x = Tensor([2.0, 3.0], requires_grad=True)
z = (x * 2).sum()
z.backward()
print(x.grad.numpy())  # prints: [2.0, 2.0]
```

The backward call triggers gradient graph traversal on the `UOp` graph producing `.grad` tensors:

```mermaid
flowchart TB
    Backward["Tensor.backward()"]
    UOpGraph["UOp graph differentiation"]
    GradTensor["Gradient Tensor (.grad attribute)"]

    Backward --> UOpGraph --> GradTensor
```
Sources: [docs/tensor/properties.md:1-39]()

---

## Simple Model Example

tinygrad neural network modules such as `nn.Conv2d`, `nn.BatchNorm`, `nn.Linear` are composed as lists of layer callables. The example below is adapted from `examples/beautiful_mnist.py` showing a convolutional classifier model.

```python
from tinygrad import Tensor, nn, function

class Model:
  def __init__(self):
    self.layers = [
      nn.Conv2d(1, 32, 5), Tensor.relu,
      nn.Conv2d(32, 32, 5), Tensor.relu,
      nn.BatchNorm(32), Tensor.max_pool2d,
      nn.Conv2d(32, 64, 3), Tensor.relu,
      nn.Conv2d(64, 64, 3), Tensor.relu,
      nn.BatchNorm(64), Tensor.max_pool2d,
      lambda x: x.flatten(1), nn.Linear(576, 10)]

  @function
  def __call__(self, x: Tensor) -> Tensor:
    return x.sequential(self.layers)
```

Model Invocation Flow:

```mermaid
flowchart LR
    Input["Input Tensor x"]
    Conv1["nn.Conv2d(1,32,5)"]
    ReLU1["Tensor.relu"]
    Conv2["nn.Conv2d(32,32,5)"]
    ReLU2["Tensor.relu"]
    BatchNorm1["nn.BatchNorm(32)"]
    MaxPool1["Tensor.max_pool2d"]
    Conv3["nn.Conv2d(32,64,3)"]
    ReLU3["Tensor.relu"]
    Conv4["nn.Conv2d(64,64,3)"]
    ReLU4["Tensor.relu"]
    BatchNorm2["nn.BatchNorm(64)"]
    MaxPool2["Tensor.max_pool2d"]
    Flatten["x.flatten(1)"]
    Linear["nn.Linear(576,10)"]
    Output["Output Tensor"]

    Input --> Conv1 --> ReLU1 --> Conv2 --> ReLU2 --> BatchNorm1 --> MaxPool1 --> Conv3 --> ReLU3 --> Conv4 --> ReLU4 --> BatchNorm2 --> MaxPool2 --> Flatten --> Linear --> Output
```
Sources: [examples/beautiful_mnist.py:7-20](), [tinygrad/nn/__init__.py:8-110]()

---

## Training a Model on MNIST

This example demonstrates a training loop using the above model, an optimizer, and the MNIST dataset:

```python
from tinygrad import Tensor, TinyJit, nn, GlobalCounters, function, Context
from tinygrad.helpers import getenv, trange
from tinygrad.nn.datasets import mnist

X_train, Y_train, X_test, Y_test = mnist(fashion=getenv("FASHION"))

model = Model()
opt = (nn.optim.Muon if getenv("MUON") else nn.optim.SGD if getenv("SGD") else nn.optim.Adam)(nn.state.get_parameters(model))

@TinyJit
@Context(TRAINING=1)
def train_step(X_train: Tensor, Y_train: Tensor) -> Tensor:
  opt.zero_grad()
  samples = Tensor.randint(getenv("BS", 512), high=X_train.shape[0])
  loss = model(X_train[samples]).sparse_categorical_crossentropy(Y_train[samples]).backward()
  return loss.realize(*opt.schedule_step())

@TinyJit
def get_test_acc(X_test: Tensor, Y_test: Tensor) -> Tensor:
  pred = model(X_test).argmax(axis=1)
  return (pred == Y_test).mean() * 100

test_acc = float('nan')
for i in (t := trange(getenv("STEPS", 70))):
  GlobalCounters.reset()            # reset performance counters for debugging
  loss = train_step(X_train, Y_train)
  if i % 10 == 9:
    test_acc = get_test_acc(X_test, Y_test).item()
  t.set_description(f"loss: {loss.item():6.2f} test_accuracy: {test_acc:5.2f}%")
```

Training Loop Flow Diagram:

```mermaid
graph TD
    A[Start Training]
    B{Load MNIST Dataset}
    C[Initialize Model and Optimizer]
    D{For each training step}
    E[Reset GlobalCounters]
    F[Call train_step JIT decorated]
    G[Zero optimizer gradients]
    H[Sample batch indices]
    I[Forward pass: model X_train samples]
    J[Compute loss against Y_train samples]
    K[Backward pass]
    L[Realize loss and apply optimizer schedule_step]
    M[Every 10 steps?]
    N[Call get_test_acc JIT to compute accuracy]
    O[Update training status display]
    P[End Training]

    A --> B --> C --> D
    D --> E --> F
    F --> G --> H --> I --> J --> K --> L --> M
    M -- yes --> N --> O --> D
    M -- no --> O --> D
    D --> P
```

The `@TinyJit` decorator compiles the training and evaluation steps to more efficient kernels, improving performance after warmup [examples/beautiful_mnist.py:21-43]().

Sources: [examples/beautiful_mnist.py:1-48](), [tinygrad/nn/optim.py:7-40]()

---

## Summary Table of Key Operations and Concepts

| Feature                  | Description                                                    | Source Examples                  |
|--------------------------|----------------------------------------------------------------|---------------------------------|
| Tensor Creation          | From Python, NumPy, factories, with dtype and device support  | [docs/quickstart.md:20-51]()    |
| Lazy Evaluation          | Computation represented as `UOp` graph, executed on `.realize()` | [docs/quickstart.md:64-76]()    |
| Operations               | Elementwise, reduction, movement ops with broadcasting support | [docs/tensor/elementwise.md]()  |
| Automatic Differentiation| `.backward()` calculates gradients on lazy graph              | [docs/tensor/properties.md]()   |
| Neural Network Modules   | `nn.Conv2d`, `nn.BatchNorm`, `nn.Linear`, composed in classes | [examples/beautiful_mnist.py]() |
| Training Loop            | Model training with optimizer and batch sampling               | [examples/beautiful_mnist.py]() |

Sources: [docs/quickstart.md:1-76](), [docs/tensor/elementwise.md:1-95](), [examples/beautiful_mnist.py:1-48]()

---

## References

- **Tensor class and UOp graph**: `tinygrad/tensor.py` [56-90]()
- **nn module (Conv2d, BatchNorm, Linear)**: `tinygrad/nn/__init__.py` [8-59]()
- **Optimizer usage example**: `nn.optim` classes (Adam, SGD, Muon) [tinygrad/nn/optim.py:1-130]()
- **MNIST dataset loading**: `tinygrad/nn/datasets.py` [docs/mnist.md:1-60]()
- **TinyJit decorator**: `examples/beautiful_mnist.py` [21-31]()

Sources: [tinygrad/tensor.py:56-90](), [tinygrad/nn/__init__.py:8-59](), [tinygrad/nn/optim.py:1-130](), [examples/beautiful_mnist.py:21-31]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/am.md](docs/developer/am.md)
- [docs/developer/developer.md](docs/developer/developer.md)
- [docs/developer/uop.md](docs/developer/uop.md)
- [docs/tinygpu.md](docs/tinygpu.md)
- [extra/gemm/triton_nv_matmul.py](extra/gemm/triton_nv_matmul.py)
- [mkdocs.yml](mkdocs.yml)
- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [sz.py](sz.py)
- [test/external/external_benchmark_multitensor_allreduce.py](test/external/external_benchmark_multitensor_allreduce.py)
- [test/external/external_llm_eval.py](test/external/external_llm_eval.py)
- [test/external/external_test_simple_tokenizer.py](test/external/external_test_simple_tokenizer.py)
- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of tinygrad's compilation pipeline, detailing the transformation from high-level `Tensor` operations down to hardware-executable code. It covers the principal architectural components and the data flow between them, emphasizing the core Intermediate Representation (IR), major subsystems, and their interconnections.

tinygrad’s architecture revolves around a unified abstraction: the **Unified Operation (UOp)** graph IR, which encapsulates computations uniformly across all compilation stages. This consistent IR enables extensive, flexible optimizations and supports generation for multiple backend hardware devices.

Sources: [tinygrad/uop/ops.py:1-13]()

---

## Compilation Pipeline Overview

At a high level, the compilation pipeline transforms user-level tensor operations to low-level hardware execution through the following major stages:

```
Tensor API → UOp Graph → Schedule Creation → Rangeify & Indexing → Optimization & Full Rewrite → Code Generation → Runtime & Kernel Execution
```

Each stage progressively lowers or optimizes the representation, maintaining semantic correctness via the extensive `PatternMatcher` rewriting framework. The modular structure aids backend portability and optimizations targeting hardware specifics.

Sources: [tinygrad/codegen/__init__.py:1-32](), [tinygrad/uop/ops.py:116-130]()

---

## Pipeline Stages

### Stage 1: Tensor Operations to UOp Graph

- The lazy computation graph starts from high-level `Tensor` operations exposed by tinygrad's API.
- Each Tensor operation creates immutable `UOp` instances representing elemental operations and dependencies.
- A `UOp` encapsulates:
  - `op`: An operation code from the `Ops` enum representing the specific computation or control command.
  - `dtype`: The data type of the result.
  - `src`: A tuple of input `UOp` nodes.
  - `arg`: Operation-specific arguments (constants, parameters, shapes).
- `UOpMetaClass` provides deduplication and canonicalization of UOp instances, maximizing reuse and enabling efficient graph analyses.

**Code Entity Map: Tensor to UOp**

```mermaid
graph LR
    User["User Code<br/>-- calls -->"]
    Tensor["class Tensor<br/> (tinygrad/tensor.py)"]
    UOp["class UOp<br/> (tinygrad/uop/ops.py)"]
    UOpMeta["class UOpMetaClass<br/> (tinygrad/uop/ops.py)"]
    Ops["enum Ops<br/> (tinygrad/uop/__init__.py)"]

    User --> Tensor
    Tensor --> UOp
    UOp --> UOpMeta
    UOpMeta --> Ops
```

Sources: [tinygrad/uop/ops.py:1-13](), [tinygrad/uop/__init__.py:13-102]()

---

### Stage 2: Schedule Creation and JIT Capture

- A schedule determines the linear order and grouping of kernel execution reflecting data dependencies.
- Functions like `create_schedule` generate an ordered `LINEAR` UOp node encapsulating sequenced kernel calls [tinygrad/schedule/__init__.py:31-79]().
- The `jit_lower` process substitutes actual data buffers with `PARAM` nodes to enable efficient compilation and execution [tinygrad/schedule/__init__.py:100-112]().
- Memory planning rewrites optimize buffer lifetimes and allocations to minimize memory usage [tinygrad/schedule/__init__.py:81]().
- Kernel batching merges multiple kernels into single invocations using constructs such as `CUSTOM_FUNCTION` [tinygrad/uop/ops.py:90]().

**Schedule and JIT Capture Relationship**

```mermaid
graph TB
    Sink["Ops.SINK<br/> (Computation Root)"]
    Scheduler["create_schedule()<br/> (tinygrad/schedule/__init__.py)"]
    Linear["Ops.LINEAR<br/> (Ordered kernel list)"]
    MemPlan["memory_plan_rewrite()<br/> (tinygrad/schedule/memory.py)"]

    Sink --> Scheduler
    Scheduler --> Linear
    Linear --> MemPlan
```

Sources: [tinygrad/schedule/__init__.py:31-81]()

---

### Stage 3: Rangeify and Indexing

- This phase converts implicit tensor-level semantics into explicit loops and indexing expressions.
- The critical function `run_rangeify()` inserts loop index operations (`Ops.RANGE`) with hierarchical axis types (`LOOP`, `LOCAL`, `GLOBAL`, etc.) representing hardware parallelism and loop nests [tinygrad/uop/ops.py:17-23]().
- Explicit multidimensional indexing operations (`Ops.INDEX`) are inserted referencing buffer offsets [tinygrad/schedule/indexing.py:71-93]().
- Common tensor movement operations like `RESHAPE`, `PERMUTE`, `PAD`, `SHRINK` translate to adjustments in indexing expressions [tinygrad/schedule/prepare.py:76-88]().
- The `IndexingContext` tracks range mappings and manages insertion of these loop and indexing nodes [tinygrad/schedule/indexing.py:10-21]().
- PatternMatchers such as `pm_mops` and `pm_apply_rangeify` systematically rewrite tensor ops into explicit indexed form by applying recognized movement and loop patterns [tinygrad/schedule/indexing.py:128-139](), [tinygrad/schedule/prepare.py:76-88]().

**Indexing and Rangeify Flow**

```mermaid
graph LR
    TensorOps["Tensor Operations (UOps)"]
    Rangeify["run_rangeify()<br/> (tinygrad/schedule/rangeify.py)"]
    IndexCtx["IndexingContext<br/> (tinygrad/schedule/indexing.py)"]
    LoopsIndex["Ops.RANGE & Ops.INDEX Nodes"]

    TensorOps --> Rangeify
    Rangeify --> IndexCtx
    IndexCtx --> LoopsIndex
```

Sources: [tinygrad/schedule/indexing.py:10-21](), [tinygrad/schedule/indexing.py:76-106](), [tinygrad/schedule/indexing.py:134-139](), [tinygrad/uop/ops.py:17-23]()

---

### Stage 4: Optimization and Full Rewrite

- Several rewriting passes optimize the IR post-rangeify for efficiency:
  - Symbolic algebraic simplifications fold constants, simplify expressions, and linearize indexing [tinygrad/codegen/__init__.py:15-23]().
  - Invalid value propagation and gated conditions ensure correctness and avoid unnecessary work [tinygrad/codegen/__init__.py:15]().
  - Specialized expansions handle complex operations like tensor core (WMMA) utilization and reduction decompositions [tinygrad/codegen/__init__.py:47-83]().
  - Hardware Command Queue (HCQ) optimizations map the graph to efficient hardware packet representations [tinygrad/uop/ops.py:39-41]().

Sources: [tinygrad/codegen/__init__.py:13-32]()

---

### Stage 5: Code Generation and Rendering

- The optimized UOp graph is linearized into a sequence for smooth backend code emission via `linearize` [tinygrad/codegen/late/linearizer.py:26]().
- The `Renderer` abstract class and its subclasses produce device- and language-specific kernel source code (LLVM, PTX, WGSL, C-style, etc.) [tinygrad/codegen/__init__.py:9-10]().
- Late passes perform device-specific optimizations including vectorization, coalescing, register allocation via `LinearScanRegallocContext`, and GPU dimension assignment via `gpudims.py` [tinygrad/codegen/__init__.py:14-28]().

**Code Generation Flow**

```mermaid
graph TB
    LineUOps["List[UOp] (Linearized)"]
    Linearizer["linearize()<br/> (tinygrad/codegen/late/linearizer.py)"]
    Renderer["Renderer.render()<br/> (tinygrad/renderer/)"]
    Runtime["get_runtime()<br/> (tinygrad/engine/realize.py)"]
    Hardware["Hardware Execution"]

    LineUOps --> Linearizer
    Linearizer --> Renderer
    Renderer --> Runtime
    Runtime --> Hardware
```

Sources: [tinygrad/codegen/__init__.py:9-28]()

---

### Stage 6: Execution and Kernel Dispatch

- The `run_linear()` function executes the compiled kernels according to the linearized schedule [tinygrad/engine/realize.py]().
- The runtime tracks execution statistics such as GFLOPS and memory bandwidth.
- Fully featured hardware command queues support direct hardware command buffering and multi-device synchronization, enabling fine-grained control over execution order and parallelism.

Sources: [tinygrad/uop/ops.py:39-41]()

---

## Key Data Structures and Components

| Component             | Description                                                            | Key Files / Classes                    |
|-----------------------|------------------------------------------------------------------------|--------------------------------------|
| **UOp (Unified Operation)** | Immutable IR node representing typed operations with symbolic info. | `tinygrad/uop/ops.py` — `UOp`, `Ops` |
| **PatternMatcher & UPat**   | Core graph rewriting system for optimizations and canonicalization. | `tinygrad/uop/ops.py` and related modules |
| **Tensor API**              | Lazy user-facing abstraction building the UOp graph.                  | `tinygrad/tensor.py`                  |
| **IndexingContext**         | Manages range allocation and buffer indexing during rangeify.         | `tinygrad/schedule/indexing.py`      |
| **Rangeify and Indexing**   | Converts tensor semantics to explicit loops and indices.              | `tinygrad/schedule/indexing.py`, `tinygrad/schedule/rangeify.py` |
| **Symbolic Algebra**        | Simplifies expressions, folds constants, handles invalids.             | `tinygrad/uop/symbolic.py`            |
| **Runtime & Executor**      | Runs compiled kernels, manages synchronization, and collects profiling.| `tinygrad/engine/realize.py`          |

---

## Summary Diagram: From Tensor API to Executable Kernel

```mermaid
graph LR
  T["Tensor API<br/>(tinygrad/tensor.py)"]
  U["UOp Graph<br/>(tinygrad/uop/ops.py)"]
  S["create_schedule<br/>(tinygrad/schedule/__init__.py)"]
  R["run_rangeify<br/>(tinygrad/schedule/rangeify.py)"]
  O["expander / symbolic simplifications<br/>(tinygrad/codegen/__init__.py)"]
  L["Renderer.render<br/>(tinygrad/renderer/)"]
  C["get_runtime<br/>(tinygrad/engine/realize.py)"]
  E["run_linear<br/>(tinygrad/engine/realize.py)"]

  T --> |Lazy graph build| U
  U --> S
  S --> R
  R --> O
  O --> L
  L --> C
  C --> E
```

Sources: [tinygrad/schedule/__init__.py:31-79](), [tinygrad/codegen/__init__.py:76-83]()

---

## Summary Diagram: Key Code Entities Mapped to Pipeline Components

```mermaid
graph TD
  subgraph IR_Layer
    UOpClass["UOp (tinygrad/uop/ops.py)"]
    OpsEnum["Ops Enum (tinygrad/uop/__init__.py)"]
    PatternMatcher["PatternMatcher (tinygrad/uop/ops.py)"]
  end

  subgraph Scheduler_Layer
    linear_func["create_schedule (tinygrad/schedule/__init__.py)"]
    run_linear_func["run_linear (tinygrad/engine/realize.py)"]
  end

  subgraph Rangeify_Layer
    run_rangeify_func["run_rangeify (tinygrad/schedule/rangeify.py)"]
    pm_mops["pm_mops (tinygrad/schedule/prepare.py)"]
    IndexingCtx["IndexingContext (tinygrad/schedule/indexing.py)"]
  end

  subgraph Codegen_Layer
    RendererClass["Renderer (tinygrad/renderer/__init__.py)"]
    expander["expander (tinygrad/codegen/__init__.py)"]
    linearize_func["linearize (tinygrad/codegen/late/linearizer.py)"]
  end

  subgraph Runtime_Layer
    get_runtime_func["get_runtime (tinygrad/engine/realize.py)"]
  end

  UOpClass --> OpsEnum
  expander --> PatternMatcher
  linear_func --> run_rangeify_func
  run_rangeify_func --> pm_mops
  pm_mops --> IndexingCtx
  IndexingCtx --> linearize_func
  linearize_func --> RendererClass
  RendererClass --> get_runtime_func
  get_runtime_func --> run_linear_func
```

Sources: [tinygrad/schedule/__init__.py:31-79](), [tinygrad/schedule/prepare.py:76-88](), [tinygrad/schedule/indexing.py:10-21]()

---

## Formal Specification Reference: `spec/tinyspec.tex`

- The formal specification in `spec/tinyspec.tex` documents the semantics of the UOp IR nodes and their expected behavior.
- It describes source ops such as `BUFFER`, `ALLOC`, `PARAM`, `CONST`, movement ops (`RESHAPE`, `PERMUTE`, `PAD`, `SHRINK`, etc.), reduction ops, load/store ops, and ordering ops with precise rules.
- This document serves as a rigorous foundational definition of the IR semantics that the compilation pipeline implements.

Sources: [spec/tinyspec.tex:1-143]()

---

## Sources

- [tinygrad/uop/ops.py:1-13]()
- [tinygrad/uop/__init__.py:13-102]()
- [tinygrad/codegen/__init__.py:1-32]()
- [tinygrad/codegen/__init__.py:33-40]()
- [tinygrad/schedule/rangeify.py:1-13]()
- [tinygrad/schedule/indexing.py:10-21]()
- [tinygrad/schedule/indexing.py:76-106]()
- [tinygrad/schedule/indexing.py:134-139]()
- [tinygrad/schedule/__init__.py:31-81]()
- [tinygrad/schedule/prepare.py:76-88]()
- [spec/tinyspec.tex:1-143]()

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/null/test_schedule.py](test/null/test_schedule.py)
- [test/null/test_tensor_uop_mixin.py](test/null/test_tensor_uop_mixin.py)
- [tinygrad/mixin/__init__.py](tinygrad/mixin/__init__.py)
- [tinygrad/mixin/elementwise.py](tinygrad/mixin/elementwise.py)
- [tinygrad/mixin/rand.py](tinygrad/mixin/rand.py)
- [tinygrad/tensor.py](tinygrad/tensor.py)

</details>



## Purpose and Scope

This page provides a high-level overview of tinygrad's core `Tensor` abstraction. It explains what a `Tensor` is, its architecture, construction, lazy evaluation model, and the mixin-based design that composes its rich functionality. Details on specific tensor operations, data types, and shape management are delegated to child pages:
- [Tensor Operations and Autograd](#2.1) — Mathematical operations, broadcasting, and gradient computation.
- [Data Types and Quantization](#2.2) — DType system, type promotion lattice, and quantized formats.
- [Shape Management and Movement Ops](#2.3) — Shape manipulation via `MovementMixin`, broadcasting, and device placement.

Sources: [tinygrad/tensor.py:44-112](), [tinygrad/mixin/elementwise.py:15-18]()

---

## What Is a Tensor?

A `Tensor` in tinygrad is the fundamental multi-dimensional array abstraction representing data and computation. However, unlike eager tensor implementations, it **does not own data directly**. Instead, each `Tensor` references a `UOp` node, which is a lazy computation graph node encoding how to produce its values [tinygrad/tensor.py:44-112](), [tinygrad/uop/ops.py:1-12]().

Operations on `Tensor` objects build and combine `UOp` graphs without immediately performing any computation. Computation is triggered explicitly through the `.realize()` method (or implicitly when accessing data via `.numpy()` or `.item()`), which schedules, compiles, and runs optimized kernels to produce device buffers corresponding to the lazy graph.

The `Tensor` class maintains minimal key state:

| Attribute  | Type                  | Description                                                         |
|------------|-----------------------|---------------------------------------------------------------------|
| `uop`      | `UOp`                 | The lazy computation graph node representing this tensor's data    |
| `is_param` | `bool`                | Indicates if the tensor is a model parameter for gradient tracking  |
| `grad`     | `Tensor | None`       | Tensor holding accumulated gradients after backpropagation         |

```mermaid
flowchart LR
  A["Tensor State"] --> B["Tensor.uop: UOp node (tinygrad/tensor.py)"]
  A --> C["Tensor.is_param: bool flag"]
  A --> D["Tensor.grad: Tensor or None"]
  B -. "lazy evaluation graph node" .-> E["UOp: computation graph node"]
  D -. "gradient stored as Tensor" .-> F["Tensor"]
```

Sources: [tinygrad/tensor.py:44-112](), [tinygrad/uop/ops.py:1-12]()

---

## Tensor Class Architecture

tinygrad uses a **mixin-based design** to compose `Tensor` functionality. The `Tensor` class inherits from mixins such as `RandMixin` [tinygrad/tensor.py:10-44](), which themselves include operation definitions. This modular design ensures implementations are reusable and shared between `Tensor` and backend `UOp` objects, enabling a unified interface where calls on `Tensor` map naturally to `UOp` operations, and tests confirm that `Tensor().func().uop == UOp.func()` [test/null/test_tensor_uop_mixin.py:19-21]().

Key mixins include:
- **CreationMixin**: Static and instance methods for tensor creation (`zeros()`, `ones()`, `full()`, `arange()`, `eye()`).
- **DTypeMixin**: Data type conversions, casting, and properties (`cast()`, `bitcast()`).
- **MovementMixin**: Shape and indexing operations (`reshape()`, `expand()`, `permute()`, `pad()`, `shrink()`).
- **ElementwiseMixin**: Arithmetic, logical, and bitwise operators (`add()`, `mul()`, `bitwise_and()`, `lt()`, etc.) [tinygrad/mixin/elementwise.py:15-18]().
- **ReduceMixin**: Reduction operations on axes (`sum()`, `max()`, `mean()`).
- **RandMixin**: Random tensor generation (`rand()`, `randn()`, `randint()`) [tinygrad/mixin/rand.py:10-137]().

```mermaid
classDiagram
  class "Tensor" {
    +uop: UOp
    +is_param: bool
    +grad: Tensor|None
    +realize()
    +backward()
    +assign(x)
    +numpy()
  }
  class "RandMixin" {
    <<mixin>>
    +rand()
    +randn()
    +randint()
  }
  class "OpMixin" {
    <<mixin>>
    +data()
    +item()
    +__getitem__()
  }
  class "CreationMixin" {
    <<mixin>>
    +const()
    +full()
    +zeros()
    +ones()
  }
  class "ElementwiseMixin" {
    <<mixin>>
    +alu(op, *src)
    +add(x)
    +mul(x)
    +bitwise_and(x)
  }
  class "ReduceMixin" {
    <<mixin>>
    +sum(axis)
    +max(axis)
  }
  class "MovementMixin" {
    <<mixin>>
    +reshape(shape)
    +expand(shape)
    +permute(order)
  }
  class "UOp" {
    +op: Ops
    +dtype: DType
    +src: tuple[UOp,...]
    +arg: Any
  }
  class "DType" {
    +priority: int
    +bitsize: int
    +name: str
  }
  "Tensor" --|> "RandMixin"
  "RandMixin" --|> "OpMixin"
  "OpMixin" --|> "CreationMixin"
  "CreationMixin" --|> "ElementwiseMixin"
  "CreationMixin" --|> "ReduceMixin"
  "OpMixin" --|> "MovementMixin"
  "Tensor" --> "UOp" : wraps
  "UOp" --> "DType" : typed by
```

Sources: [tinygrad/tensor.py:10-115](), [tinygrad/mixin/elementwise.py:15-18](), [tinygrad/mixin/rand.py:10-137](), [test/null/test_tensor_uop_mixin.py:19-21]()

---

## Tensor Construction and Initialization

`Tensor` construction is versatile, accepting inputs such as:
- A `UOp` node, representing an existing lazy computation graph.
- `None`, which creates a tensor initialized to zero constant.
- Python scalars (`int`, `float`, `bool`) converted into constant `UOp`s.
- `numpy.ndarray`s, transformed internally into `UOp` buffers.
- `pathlib.Path` objects mapped to disk-based buffers with `Ops.BUFFER` on a `DISK` device [tinygrad/tensor.py:56-88]().

The constructor canonicalizes the device representation (e.g., normalizes device specifiers like `"DISK:..."`) [tinygrad/tensor.py:57-94](). If the input `UOp` resides on a different device than requested, it performs device copy via `copy_to_device` [tinygrad/tensor.py:90-96]().

```mermaid
flowchart TD
  input["Input data (various types)"]
  check_uop{"Is input a UOp?"}
  input --> check_uop
  check_uop -- no --> infer["Infer DType (via dtypes.from_py)"]
  infer --> const["Create UOp.const or buffer"]
  check_uop -- yes --> dev_can["Canonicalize device"]
  const --> dev_can
  dev_can --> check_dev{"Device mismatch?"}
  check_dev -- yes --> copy_op["Create copy_to_device to target device"]
  copy_op --> assign["Assign to Tensor.uop"]
  check_dev -- no --> assign
```

Sources: [tinygrad/tensor.py:56-96](), [tinygrad/dtype.py:20-40]()

---

## Lazy Evaluation and Realization Model

tinygrad employs a **lazy evaluation** strategy. Operations on `Tensor` do not compute immediately; instead, they produce new `UOp` nodes describing the computation.

The `.realize()` method triggers execution:
- The system collects all tensors in scope [tinygrad/tensor.py:17-34]().
- Applies pattern rewrite optimizations to the `UOp` graph (via `graph_rewrite` and `PatternMatcher`) [tinygrad/tensor.py:9-13]().
- Converts the optimized expression into an executable schedule [tinygrad/tensor.py:11-13]().
- Compiles and runs the schedule on the specified device, allocating buffers as needed [tinygrad/tensor.py:13]().

Sources: [tinygrad/tensor.py:17-34](), [tinygrad/tensor.py:90-110]()

---

## Automatic Differentiation and Gradient System

tinygrad implements automatic differentiation by associating each `Tensor` with a `UOp` computation graph node.
- Calling `.backward()` on a scalar output tensor triggers gradient computation.
- The `UOp.gradient()` method symbolically computes gradients of expressions [test/null/test_tensor_uop_mixin.py:69-75]() mirroring `Tensor.gradient()`.
- Calculated gradients are stored in the `.grad` attribute of tensors [tinygrad/tensor.py:66]().

For details, see [Tensor Operations and Autograd](#2.1).

Sources: [tinygrad/tensor.py:66-70](), [test/null/test_tensor_uop_mixin.py:69-75]()

---

## Data Types and Shape Management

### Data Types and Quantization
Tensors have a strongly typed data system implemented via the `DType` abstraction, which governs precision, bit size, and type promotion. Operations compute the least upper type (promotion lattice) between inputs to find the compatible output type [tinygrad/mixin/elementwise.py:27-34](). tinygrad supports weak types that allow for deferred precision resolution (`weakint`, `weakfloat`) and supports quantization formats (`int8`, `nf4`, `fp8`, `MXFP4/8`).

For details, see [Data Types and Quantization](#2.2).

### Shape Management and Movement Ops
Shape and dimension management is provided by `MovementMixin`. It handles reshaping, expanding, permuting tensor axes, advanced indexing, slicing, broadcasting rules, and shape inference.

For details, see [Shape Management and Movement Ops](#2.3).

Sources: [tinygrad/mixin/elementwise.py:27-34](), [tinygrad/mixin/rand.py:10-38]()

---

## Summary

The `Tensor` system is a thin wrapper around a Unified Operation (`UOp`) graph. By using a flexible and modular mixin architecture, tinygrad provides a rich, PyTorch-like API while maintaining a clear abstraction between the user-facing frontend and the lazily compiled backend.

- [Tensor Operations and Autograd](#2.1) — Mathematical operations and automatic differentiation.
- [Data Types and Quantization](#2.2) — DType system and support for quantization formats.
- [Shape Management and Movement Ops](#2.3) — Advanced shape manipulations and indexing.

Sources: [tinygrad/tensor.py:1-130](), [tinygrad/dtype.py:1-135](), [tinygrad/mixin/elementwise.py:15-60](), [test/null/test_tensor_uop_mixin.py:15-126]()

---

# Page: Tensor Operations and Autograd

# Tensor Operations and Autograd

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [test/null/test_randomness.py](test/null/test_randomness.py)
- [test/null/test_schedule.py](test/null/test_schedule.py)
- [test/null/test_tensor_uop_mixin.py](test/null/test_tensor_uop_mixin.py)
- [test/runtime/test_arange.py](test/runtime/test_arange.py)
- [test/runtime/test_asm_gemm.py](test/runtime/test_asm_gemm.py)
- [test/runtime/test_attention.py](test/runtime/test_attention.py)
- [test/runtime/test_gguf.py](test/runtime/test_gguf.py)
- [test/runtime/test_linalg.py](test/runtime/test_linalg.py)
- [test/runtime/test_llm_server.py](test/runtime/test_llm_server.py)
- [test/runtime/test_randomness.py](test/runtime/test_randomness.py)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/__init__.py](tinygrad/mixin/__init__.py)
- [tinygrad/mixin/elementwise.py](tinygrad/mixin/elementwise.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/mixin/rand.py](tinygrad/mixin/rand.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)
- [tinygrad/tensor.py](tinygrad/tensor.py)

</details>



This page documents the mathematical operations implemented on `Tensor`s, the broadcasting rules employed, the automatic differentiation system powered by gradient mixins, and the precompiled function system realized in `tinygrad/function.py` and `tinygrad/mixin/gradient.py`. These core functionalities are implemented across the `Tensor` class, modular mixin systems, the `UOp` graph IR underlying lazy execution, and autograd gradient rules.

---

## Tensor Operations and Broadcasting

### Overview

The main interface for tensor operations is the `Tensor` class `[tinygrad/tensor.py:43-156]()`, which internally stores and manipulates a `UOp` (Unified Operation) graph representing the lazy computation. Operations on tensors are implemented through a modular mixin system:

- **Elementwise operations (`ElementwiseMixin`)**: Implements standard arithmetic (`add`, `sub`, `mul`, `div`), bitwise, logical, and comparison operators with automatic type promotion and broadcasting `[tinygrad/mixin/elementwise.py:15-177]()`.
- **Movement operations (`MovementMixin`)**: Shape and dimension manipulations including `reshape`, `permute`, `expand`, `pad`, `shrink`, `flip`, and advanced indexing.
- **Reduction operations (`ReduceMixin`)**: Summations, means, min/max, and other reductions along specified axes.
- **Tensor creation (`CreationMixin`)**: Utilities for initializing tensors like `full`, `zeros`, `ones`, `arange`.
- **Randomness (`RandMixin`)**: Random tensor generation facilities (`rand`, `randn`, `randint`, etc.) inherited by `Tensor` `[tinygrad/tensor.py:43]()`.

These mixins provide syntactic sugar and user-friendly APIs that call down into `UOp` nodes to build computation graphs lazily.

### Elementwise Operations and Broadcasting

Elementwise operations implement type promotion and broadcasting per NumPy-like semantics. The key method `_broadcasted` in `ElementwiseMixin` ensures both input tensors share a compatible shape and dtype while keeping weak constants weak or lifting them appropriately:

```python
def _broadcasted(self, y: 'Self|ConstType|UOp', reverse: bool = False) -> tuple[Self, Self]:
  y = self.ufix(y)
  x, y = (self, y) if not reverse else (y, self)
  out_dtype = least_upper_dtype(x.dtype, y.dtype)
  # keep weak CONST weak, might lift weakint -> weakfloat
  def promote(t):
    if t._uop.base.is_invalid: return t  # invalid bool is weak const
    if t.dtype in dtypes.weaks and t._uop.base.op is Ops.CONST:
      return t if t.dtype == (dt:=weak_dtype(out_dtype)) else t._wrap_uop(remint(t._uop, dt))
    return t.cast(out_dtype)
  return promote(x), promote(y)
```
`[tinygrad/mixin/elementwise.py:24-34]()`

Binary elementwise operations like addition dispatch to `_binop`, which handles broadcasting:

```python
def add(self, x: Self | ConstType, reverse: bool = False) -> Self:
  return self._binop(Ops.ADD, x, reverse)
```
`[tinygrad/mixin/elementwise.py:83-100]()`

Internally, this calls `alu(op, rhs)` which constructs a new `UOp` representing the operation and type casts `[tinygrad/mixin/elementwise.py:16-38]()`. The `alu` method in the `Tensor` class uses a helper `_apply_uop` to create and wrap the new `UOp` node `[tinygrad/tensor.py:103-114]()`.

### Indexing and Advanced Slicing (`OpMixin`)

Indexing methods (`__getitem__`) parse complex Python indexing expressions (integers, slices, `None` dimensions, `Ellipsis`, and tensor arrays) and transform them into lazy view and advanced indexing operations on `UOp` graphs `[test/null/test_tensor_uop_mixin.py:76-149]()`.

---

### Code Entity Map: Tensor Operations and Broadcasting

```mermaid
flowchart TD
  N_Add["Tensor addition: a + b"]
  N_Reshape["Tensor reshape: t.reshape((2,3))"]
  T["Tensor class tinygrad/tensor.py"]
  EM["ElementwiseMixin tinygrad/mixin/elementwise.py"]
  UOp["UOp tinygrad/uop/ops.py"]
  Ops_ADD["Ops.ADD"]
  Ops_RESHAPE["Ops.RESHAPE"]
  Ops_EXPAND["Ops.EXPAND"]

  N_Add --> T
  N_Reshape --> T
  T -->|inherits| EM
  EM -->|calls alu| Ops_ADD
  Ops_ADD -->|defined in| UOp
  Ops_RESHAPE -->|defined in| UOp
  Ops_EXPAND -->|defined in| UOp
```

Sources:  
`[tinygrad/tensor.py:43-156]()`, `[tinygrad/mixin/elementwise.py:15-38]()`, `[tinygrad/mixin/elementwise.py:83-100]()`, `[tinygrad/uop/ops.py:1-127]()`  

---

## Autograd: Gradient Computation and Backpropagation

### Overview

Automatic differentiation in tinygrad is implemented as symbolic differentiation over the `UOp` computation graph. The autograd core resides in the gradient mixin at `tinygrad/mixin/gradient.py`. Gradients are computed by traversing the `UOp` graph backward (reverse-mode autodiff) using `compute_gradient`. Each operation (`Ops` enum) has an associated symbolic gradient rule declared in a `PatternMatcher` called `pm_gradient` `[tinygrad/mixin/gradient.py:65-103]()`.

### Gradient Computation Flow (`compute_gradient`)

The high-level flow of gradient computation is:

1. **Topological Sorting**: Starting from the target scalar output's `UOp`, the nodes are topologically sorted with respect to dependencies.
2. **Initialization**: The gradient at the output is seeded with the initial gradient (generally an all-ones tensor).
3. **Backward Iteration**: The graph is traversed in reverse order producing gradients for inputs from the gradient(s) of outputs `[tinygrad/mixin/gradient.py:8-19]()`.
4. **Gradient Rules**: Each `UOp` node invokes pattern-matched gradient functions in `pm_gradient`. For composite operations like function calls (`Ops.CALL`), gradient propagation delegates to `call_gradient` which unpacks the function's backward pass `[tinygrad/mixin/gradient.py:20-50]()`.
5. **Accumulation**: If multiple paths flow to the same tensor, gradients accumulate via elementwise addition.

### Gradient Rules (`pm_gradient`)

The `pm_gradient` `PatternMatcher` captures all differentiation rules for operations like `Ops.CAST`, `Ops.RECIP`, `Ops.SIN`, `Ops.LOG2`, `Ops.EXP2`, `Ops.SQRT`, `Ops.POW`, `Ops.MAX`, `Ops.MUL`, `Ops.WHERE`, and `Ops.REDUCE`, performing symbolic chain rule applications and broadcasting adjustments `[tinygrad/mixin/gradient.py:65-103]()`.

### Gradient Storage in Tensors

Gradients for `Tensor` objects are tensor graphs themselves (also `UOp`s). They are computed lazily and stored in the `.grad` attribute of the `Tensor` object `[tinygrad/tensor.py:54-66]()`.

Sources:  
`[tinygrad/mixin/gradient.py:7-138]()`, `[tinygrad/tensor.py:54-66]()`, `[tinygrad/mixin/elementwise.py:43-47]()`

---

## Precompiled Function System (`tinygrad/function.py`)

### Purpose

The `@function` decorator wraps Python functions that operate on `Tensor`s, capturing their computation graph and compiling it into a precompiled kernel represented as an `Ops.CALL` node `[tinygrad/function.py:39-113]()`. This enables:

- JIT-like compilation for frequently called functions.
- Detection of implicit caller-owned global buffers or parameters inside functions via `pm_ctx` `[tinygrad/function.py:15-25]()`.
- Binding custom backward functions (`grad_fxn`).
- Efficient execution by caching precompiled kernels.

### Function Wrapper: `_function` Class

The `_function` class wraps user-provided Python functions:

- On call, it extracts all `Tensor` inputs, deduplicates underlying `UOp`s, and replaces actual tensors with `Ops.PARAM` placeholders `[tinygrad/function.py:50-76]()`.
- Performs graph rewriting to identify and capture implicit storage references using `pm_ctx` `[tinygrad/function.py:79-80]()`.
- Replaces invalid output buffers with allocated buffers having unique slots via `renumber_invalid_outputs` `[tinygrad/function.py:33-37, 81]()`.
- Creates an `Ops.CALL` node by invoking `UOp.call_with_outputs` `[tinygrad/function.py:89-90]()`.

```python
class _function(Generic[ReturnType]):
  def __call__(self, *args, **kwargs) -> ReturnType:
    # Capture graph with deduplicated unique params
    ...
    # Detect implicit buffers in graph body using pm_ctx
    ...
    # Construct new callable Ops.CALL UOp node capturing inputs and body
    ...
```
`[tinygrad/function.py:39-99]()`

### Implicit Storage Detection: `pm_ctx` PatternMatcher

`pm_ctx` rewrites the graph to capture any buffers or allocations used inside the function without explicit argument passing, marking them as implicit inputs to the call `[tinygrad/function.py:15-25]()`.

---

### Diagram: Precompiled Function and Callify Architecture

```mermaid
flowchart TB
  UserFxn["User-defined Python function def f(a): ..."]
  FuncWrapper["_function tinygrad/function.py"]
  pm_ctx["pm_ctx PatternMatcher tinygrad/function.py"]
  transform_to_call["create_schedule tinygrad/schedule/__init__.py"]
  Ops_CALL["Ops.CALL tinygrad/uop/ops.py"]
  Execution["Runtime Execution"]

  UserFxn --> FuncWrapper
  FuncWrapper -->|captures UOp graph| pm_ctx
  pm_ctx -->|detects implicit inputs| transform_to_call
  transform_to_call --> Ops_CALL
  Ops_CALL --> Execution
```

Sources:  
`[tinygrad/function.py:9-113]()`, `[tinygrad/schedule/__init__.py:31-79]()`, `[tinygrad/uop/ops.py:1-127]()`

---

## Advanced Autograd Features

### Detach and Contiguous Backward

- **detach()**: Creates an `Ops.DETACH` node to block gradient flow past this point in the computation graph `[tinygrad/mixin/elementwise.py:43-47]()`.
- **contiguous_backward()**: Inserts an `Ops.CONTIGUOUS_BACKWARD` operation in the backward pass to enforce contiguous memory layouts for gradient computations `[tinygrad/mixin/elementwise.py:67-72]()`.

### Custom Kernel Support and Weak DTypes

- **Custom Kernels**: Users can implement custom low-level kernels by building explicit `UOp` graphs, with hooks for custom backward gradient functions.
- **Weak DTypes**: Weak dtype system (`dtypes.weaks`) supports type flexibility for untyped Python literals, deferring type resolution until combined with typed tensors `[tinygrad/mixin/elementwise.py:28-34]()`.

Sources:  
`[tinygrad/mixin/elementwise.py:28-72]()`, `[tinygrad/dtype.py:1-100]()`

# Additional References

- `tinygrad/tensor.py` — `Tensor` class and apply map operations  
- `tinygrad/mixin/elementwise.py` — Elementwise operations, type promotion, broadcasting  
- `tinygrad/mixin/gradient.py` — Autograd gradient patterns and compute_gradient implementation  
- `tinygrad/function.py` — Precompiled function decorator, graph capture, and implicit input detection  
- `tinygrad/uop/ops.py` — Core UOp Node definitions and Ops enum  

---

Sources:  
`[tinygrad/tensor.py:43-156]()`, `[tinygrad/mixin/elementwise.py:15-177]()`, `[tinygrad/mixin/gradient.py:7-138]()`, `[tinygrad/function.py:1-113]()`, `[tinygrad/uop/ops.py:1-127]()`

---

# Page: Data Types and Quantization

# Data Types and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/null/test_attention.py](test/null/test_attention.py)
- [test/null/test_dtype_spec.py](test/null/test_dtype_spec.py)
- [test/null/test_linearizer_rewrite.py](test/null/test_linearizer_rewrite.py)
- [test/null/test_tensor.py](test/null/test_tensor.py)
- [tinygrad/codegen/decomp/dtype.py](tinygrad/codegen/decomp/dtype.py)
- [tinygrad/dtype.py](tinygrad/dtype.py)
- [tinygrad/mixin/dtype.py](tinygrad/mixin/dtype.py)
- [tinygrad/uop/weak.py](tinygrad/uop/weak.py)

</details>



This page documents tinygrad's data type (`DType`) system and quantization support, explaining the detailed implementation, key classes, and functions involved. It covers the singleton `DType` system, the type promotion lattice, weak dtypes for lazy concretization, quantized numeric formats such as int8, nf4, fp8, MXFP4/8, GGUF file format support for efficient LLM model weight loading, and the specialized `ImageDType` and `PtrDType` abstractions for GPU memory management and texture handling.

---

## Overview and Core Concepts

tinygrad’s data type system is centralized around the `DType` class, which captures the essential properties of data types used in tensor computations and hardware operations. Key architectural elements include:

- **Singleton DTypes:** Creation of `DType` instances is controlled by the `DTypeMetaClass` metaclass that caches instances keyed by constructor arguments [tinygrad/dtype.py:44-49](). This ensures canonical representation, quick identity comparison, and memory efficiency.
- **Core Types:** Supports fundamental scalar types such as signed and unsigned integers (`i8`, `u8`, ..., `i64`, `u64`), standard floats (`f16`, `bf16`, `f32`, `f64`), booleans (`bool`), and `void` for invalid or missing data [tinygrad/dtype.py:119-138]().
- **Weak Types:** `weakint` and `weakfloat` represent lazy data types that act as placeholders until the actual concrete dtype is deduced during UOp graph compilation [tinygrad/dtype.py:120-130]().
- **Quantized Formats:** Specialized fp8 variants (`fp8e4m3`, `fp8e5m2`, `fp8e4m3fnuz`, `fp8e5m2fnuz`), quantized integer formats, and GGUF/GGML packed weights for LLM execution [test/null/test_attention.py:37-43]().
- **Type Promotion:** The integer `priority` attribute orders dtypes in a lattice for promotion and casting during mixed operations [tinygrad/dtype.py:58]().

Sources: [tinygrad/dtype.py:44-138](), [test/null/test_attention.py:37-43]()

---

## Core DType Attributes and Classes

The main `DType` class and related entities define data types with explicit structural attributes:

| Attribute  | Description                                                                                  |
|------------|----------------------------------------------------------------------------------------------|
| `priority` | Integer rank in the promotion lattice; larger values mean higher order types [tinygrad/dtype.py:58]() |
| `bitsize`  | Width of the datatype in bits [tinygrad/dtype.py:59]()                                     |
| `name`     | String identifier for the dtype (e.g., `"f32"`, `"i32"`) [tinygrad/dtype.py:60]()            |
| `fmt`      | Python struct format character used for packing/unpacking (e.g., `'f'` for float32) [tinygrad/dtype.py:61]() |
| `itemsize` | Bytes per element (computed as `(bitsize + 7) // 8`) [tinygrad/dtype.py:63]()                |

Additional helper methods on `DType`:
- `min` and `max`: Lazy evaluation of value ranges, handling normal floating-point bounds and integer limits [tinygrad/dtype.py:70-78]().
- `const(val)`: Converts Python scalar values to canonical internal representations, wrapping floats in `ConstFloat` to distinguish `-0.0` from `0.0` and handle NaNs [tinygrad/dtype.py:79-85]().

### Class Hierarchy and Natural-to-Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        ScalarTypes["Scalar Types (int, float, bool)"]
        PointerTypes["Memory Pointers with Address Space"]
        GPUTextures["GPU Hardware Textures / Images"]
    end

    subgraph "Code Entity Space"
        DTypeClass["DType (tinygrad/dtype.py:57)"]
        PtrDTypeClass["PtrDType (tinygrad/dtype.py:203)"]
        ImageDTypeClass["ImageDType (tinygrad/dtype.py:229)"]
        DTypeMeta["DTypeMetaClass (tinygrad/dtype.py:44)"]
        AddrSpaceEnum["AddrSpace (tinygrad/dtype.py:51)"]
    end

    ScalarTypes --> DTypeClass
    PointerTypes --> PtrDTypeClass
    GPUTextures --> ImageDTypeClass
    DTypeMeta -- "caches instances" --> DTypeClass
    DTypeClass -- "parent of" --> PtrDTypeClass
    PtrDTypeClass -- "parent of" --> ImageDTypeClass
    PtrDTypeClass -- "uses" --> AddrSpaceEnum
```

Sources: [tinygrad/dtype.py:44-86](), [tinygrad/dtype.py:203-238]()

---

## Standard and Specialized Types

### Numeric Types

tinygrad defines standard numeric dtypes with distinct priorities and struct formatting characters:
- **Floating Point:** `f16` (`'e'`), `bf16` (`None`), `f32` (`'f'`), `f64` (`'d'`) [tinygrad/dtype.py:135-138]()
- **Signed Integers:** `i8` (`'b'`), `i16` (`'h'`), `i32` (`'i'`), `i64` (`'q'`) [tinygrad/dtype.py:122-128]()
- **Unsigned Integers:** `u8` (`'B'`), `u16` (`'H'`), `u32` (`'I'`), `u64` (`'Q'`) [tinygrad/dtype.py:123-129]()
- **Boolean:** `bool` (`'?'`) [tinygrad/dtype.py:121]()

### FP8 Variants

tinygrad supports several 8-bit floating point formats used in modern LLM quantization and training workloads:
- `fp8e4m3` and `fp8e5m2`: Standard IEEE-like 8-bit floats [tinygrad/dtype.py:131-132]()
- `fp8e4m3fnuz` and `fp8e5m2fnuz`: "fnuz" variants featuring no unsigned zero and specialized NaN behaviors [tinygrad/dtype.py:133-134]()

Sources: [tinygrad/dtype.py:121-138]()

---

## Type Promotion Lattice

The `priority` field in `DType` orders types in a strict partial order lattice to determine type promotion during mixed operations. Higher priority types win promotion during binary operations and reductions.

```mermaid
graph TD
    bool_0["dtypes.bool / weakint (priority 0)"]
    i8_1["dtypes.i8 (priority 1)"]
    i32_5["dtypes.i32 (priority 5)"]
    weakfloat_9["dtypes.weakfloat (priority 9)"]
    f16_12["dtypes.f16 (priority 12)"]
    f32_14["dtypes.f32 (priority 14)"]
    f64_15["dtypes.f64 (priority 15)"]

    bool_0 --> i8_1 --> i32_5 --> weakfloat_9 --> f16_12 --> f32_14 --> f64_15
```

Sources: [tinygrad/dtype.py:58](), [tinygrad/dtype.py:120-138]()

---

## Weak DTypes and Concretization

tinygrad uses a system of "weak" dtypes (`weakint` and `weakfloat`) for lazy type resolution in the UOp graph before final lowering:
- **Inference:** `dtypes.from_py(x)` inspects Python literals and assigns `weakint` or `weakfloat` depending on the input type [tinygrad/dtype.py:101-105]().
- **Commitment Pass:** The `tinygrad.uop.weak` module provides pattern matchers (`pm_commit_weak`, `pm_lower_weak`) that progressively resolve weak types to concrete types based on operation requirements and consumer bounds [tinygrad/uop/weak.py:36-86]().
- **Casting and Source Absorption:** Functions like `commit_srcs_at` and `absorb_weak_src` force weak constants and operations into concrete storage representations once sufficient context is available [tinygrad/uop/weak.py:17-52]().

Sources: [tinygrad/dtype.py:101-112](), [tinygrad/uop/weak.py:1-86]()

---

## Quantized Formats and GGUF Support

tinygrad supports loading and execution of quantized formats, particularly for large language model (LLM) inference:
- **GGUF / GGML Integration:** `tinygrad/llm/gguf.py` converts packed GGUF weight formats into usable tensors via helper functions like `ggml_data_to_tensor` [test/null/test_attention.py:37-43]().
- **Quantized Linear Layers:** Specialized implementations in `tinygrad/llm/kernels/amd.py` and model architectures unpack quantized weights (such as `Q4_K`, `Q5_K`, `Q6_K`) into custom hardware kernels or on-the-fly dequantization routines.

Sources: [test/null/test_attention.py:37-43]()

---

## ImageDType and PtrDType for Hardware Memory

- **PtrDType:** Extends base `DType` to represent memory pointers associated with an `AddrSpace` (`GLOBAL`, `LOCAL`, `REG`, `ALU`) [tinygrad/dtype.py:51-54]().
- **ImageDType:** Specialized pointer type modeling GPU hardware textures and images [tinygrad/dtype.py:229-238](). It holds multi-dimensional shape information and computes pitch alignments required by GPU texture fetch units.

Sources: [tinygrad/dtype.py:51-54]()

---

## Type Casting and Bitcasting

tinygrad provides explicit separation between numeric casting (`cast`) and bit reinterpretation (`bitcast`):
- **`cast` (`Ops.CAST`):** Converts numeric values from one type to another (e.g., float to int), changing both the underlying bit representation and the mathematical value [tinygrad/mixin/dtype.py:19-37]().
- **`bitcast` (`Ops.BITCAST`):** Reinterprets the identical bit pattern under a new data type without modifying stored bits [tinygrad/mixin/dtype.py:38-53](). Bitcasting requires concrete dtypes and automatically rescales the final dimension if item sizes differ [tinygrad/mixin/dtype.py:51-53]().

Sources: [tinygrad/mixin/dtype.py:19-53]()

---

## Summary Diagram: Data Type Flow and Concretization

```mermaid
graph TD
    subgraph "Natural Language Space"
        PythonInput["Python Scalars / Lists"]
        TensorOps["Tensor Operations & Mixins"]
        FinalHardware["Compiled Kernel Execution"]
    end

    subgraph "Code Entity Space"
        FromPy["dtypes.from_py (tinygrad/dtype.py:101)"]
        WeakTypes["weakint / weakfloat (tinygrad/dtype.py:120)"]
        PmWeak["pm_commit_weak / pm_lower_weak (tinygrad/uop/weak.py:36)"]
        ConcreteTypes["Concrete DTypes i32/f32 (tinygrad/dtype.py:126)"]
        CastBitcast["cast / bitcast (tinygrad/mixin/dtype.py:19)"]
    end

    PythonInput --> FromPy --> WeakTypes --> PmWeak --> ConcreteTypes --> CastBitcast --> TensorOps --> FinalHardware
```

Sources: [tinygrad/dtype.py:101-138](), [tinygrad/uop/weak.py:36-86](), [tinygrad/mixin/dtype.py:19-53]()

---

## References

- `tinygrad/dtype.py`: Core `DType`, `DTypeMetaClass`, and singleton dtype definitions [tinygrad/dtype.py:1-142]()
- `tinygrad/uop/weak.py`: Weak type commitment, resolution rules, and pattern matchers [tinygrad/uop/weak.py:1-106]()
- `tinygrad/mixin/dtype.py`: `DTypeMixin`, casting, and bitcasting methods [tinygrad/mixin/dtype.py:1-142]()
- `test/null/test_dtype_spec.py`: Unit tests verifying data type ranges, conversions, and helpers [test/null/test_dtype_spec.py:1-162]()
- `test/null/test_attention.py`: Tests for GGUF weight loading and quantized linear layers [test/null/test_attention.py:36-44]()

Sources: [tinygrad/dtype.py:1-142](), [tinygrad/uop/weak.py:1-106](), [tinygrad/mixin/dtype.py:1-142](), [test/null/test_dtype_spec.py:1-162](), [test/null/test_attention.py:36-44]()

---

# Page: Shape Management and Movement Ops

# Shape Management and Movement Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark_onnx.py](examples/benchmark_onnx.py)
- [examples/compile_tensorflow.py](examples/compile_tensorflow.py)
- [examples/test_onnx_imagenet.py](examples/test_onnx_imagenet.py)
- [examples/yolov8-onnx.py](examples/yolov8-onnx.py)
- [extra/huggingface_onnx/run_models.py](extra/huggingface_onnx/run_models.py)
- [extra/onnx_helpers.py](extra/onnx_helpers.py)
- [test/amd/hw/test_rdna4_fp8.py](test/amd/hw/test_rdna4_fp8.py)
- [test/external/external_model_benchmark.py](test/external/external_model_benchmark.py)
- [test/external/external_test_onnx_backend.py](test/external/external_test_onnx_backend.py)
- [test/external/external_test_onnx_ops.py](test/external/external_test_onnx_ops.py)
- [test/external/external_test_onnx_runner.py](test/external/external_test_onnx_runner.py)
- [test/models/test_onnx.py](test/models/test_onnx.py)
- [test/runtime/test_flip.py](test/runtime/test_flip.py)
- [test/runtime/test_llm_tp.py](test/runtime/test_llm_tp.py)
- [test/runtime/test_multitensor.py](test/runtime/test_multitensor.py)
- [test/runtime/test_ops.py](test/runtime/test_ops.py)
- [test/runtime/test_transcendental.py](test/runtime/test_transcendental.py)
- [tinygrad/codegen/decomp/transcendental.py](tinygrad/codegen/decomp/transcendental.py)
- [tinygrad/mixin/creation.py](tinygrad/mixin/creation.py)
- [tinygrad/mixin/movement.py](tinygrad/mixin/movement.py)
- [tinygrad/mixin/op.py](tinygrad/mixin/op.py)
- [tinygrad/nn/onnx.py](tinygrad/nn/onnx.py)
- [tinygrad/schedule/allreduce.py](tinygrad/schedule/allreduce.py)

</details>



This page details the design, implementation, and data flow for shape manipulation in tinygrad. It covers the core `MovementMixin` interface for shape-changing operations (`reshape`, `expand`, `permute`, `pad`, `shrink`, `flip`), broadcasting rules, indexing pipelines, creation/dtype mixins, and how tensors are placed on devices including multi-device sharding. The interplay between the tensor abstraction, the UOp IR, and the mixin architecture under `tinygrad/mixin/` is explained in full technical detail.

---

## Shape Representation and Mixin Architecture

Tinygrad embraces a **mixin-based architecture** to separate concerns and share behavior across its core abstractions such as `Tensor` (user-facing) and `UOp` (lazy IR).

### The `MovementMixin`

The fundamental class for shape management is `MovementMixin` defined in `tinygrad/mixin/movement.py` [tinygrad/mixin/movement.py:12-24]().

- Declares an abstract method `_mop(self, op: Ops, arg)` which implements the actual movement operation for a given operator `op` and argument `arg` [tinygrad/mixin/movement.py:14-15]().
- Declares a `shape` property which returns a tuple of symbolic integers (`sint`) representing the tensor's shape [tinygrad/mixin/movement.py:17-19]().
- Implements convenience properties and methods:
  - `ndim`: returns `len(self.shape)` [tinygrad/mixin/movement.py:27-36]().
  - `numel()`: returns total element count, the product of all dimensions in `shape` [tinygrad/mixin/movement.py:38-47]().
  - `_normalize_indices(indices)`: helper for parsing indexing expressions, handling `Ellipsis`, negative indices, and verifying indexing validity [tinygrad/mixin/movement.py:73-79]().
  - `_resolve_dim(dim, extra=False)`: resolves and validates dimension indices, supporting negative indexing relative to tensor dimensionality [tinygrad/mixin/movement.py:81-86]().

Both `Tensor` [tinygrad/tensor.py:44-156]() and `UOp` implement `MovementMixin`, allowing shape movement operations to be defined once and used transparently in eager and lazy contexts.

---

### Natural Language to Code Entity Mapping for Shape Properties

```mermaid
graph TD
    subgraph "Natural Language Space"
        Dim["Number of Dimensions"]
        Size["Total Elements"]
        Indexing["Dimension Indexing"]
        Normalization["Index Normalization"]
    end

    subgraph "Code Entity Space"
        ndim["ndim property tinygrad/mixin/movement.py:27-36"]
        numel["numel() method tinygrad/mixin/movement.py:38-47"]
        resolve_dim["_resolve_dim() method tinygrad/mixin/movement.py:81-86"]
        normalize_indices["_normalize_indices() method tinygrad/mixin/movement.py:73-79"]
    end

    Dim --> ndim
    Size --> numel
    Indexing --> resolve_dim
    Normalization --> normalize_indices
```

Sources: [tinygrad/mixin/movement.py:12-86]()

---

## Movement Operations

Movement operations lazily encode shape transformations as metadata in the `UOp` IR. They are implemented via the abstract `_mop` method which constructs new `UOp` nodes for the operation applied to the tensor.

### Supported Movement Operations

| Operation       | `Ops` Enum      | Arguments           | Description                                       | Implementation Lines                    |
|-----------------|-----------------|---------------------|-------------------------------------------------|----------------------------------------|
| `reshape(shape)`| `RESHAPE`       | target shape tuple  | Changes shape without changing data layout       | [tinygrad/mixin/movement.py:171-192]()|
| `expand(shape)` | `EXPAND`        | target shape        | Broadcasts singleton dimensions to larger ones   | [tinygrad/mixin/movement.py:141-156]()|
| `permute(order)`| `PERMUTE`       | new dim order tuple | Reorders tensor dimension order                   | [tinygrad/mixin/movement.py:221-239]()|
| `shrink(ranges)`| `SHRINK`        | tuple of (start,end)| Slices tensor along each dimension                | [tinygrad/mixin/movement.py:199-219]()|
| `pad(pads)`     | `PAD`           | tuple of (before,after)| Pads dimensions with `Invalid` (zero padding)  | [tinygrad/mixin/movement.py:193-198]()|
| `flip(axes)`    | `FLIP`          | axis indices        | Reverses tensor elements along given axes         | [tinygrad/mixin/movement.py:241-249]()|
| `stride(strides)`| `STRIDE`       | strides per dim     | Applies strided stepping in each dimension        | [tinygrad/mixin/movement.py:264-266]()|

Each operation returns a new tensor object wrapping a `UOp` node representing the lazy transformation. This supports efficient chaining of shape manipulations without immediate data movement.

---

### MovementMixin Operation Dispatching

```mermaid
graph LR
  MovementMixin["_mop(self, op: Ops, arg) tinygrad/mixin/movement.py:14-15"] -->|Ops.EXPAND| expand["expand(shape) tinygrad/mixin/movement.py:141-156"]
  MovementMixin -->|Ops.RESHAPE| reshape["reshape(shape) tinygrad/mixin/movement.py:171-192"]
  MovementMixin -->|Ops.PAD| pad["pad(pads) tinygrad/mixin/movement.py:193-198"]
  MovementMixin -->|Ops.SHRINK| shrink["shrink(ranges) tinygrad/mixin/movement.py:199-219"]
  MovementMixin -->|Ops.PERMUTE| permute["permute(order) tinygrad/mixin/movement.py:221-239"]
  MovementMixin -->|Ops.FLIP| flip["flip(axes) tinygrad/mixin/movement.py:241-249"]
  MovementMixin -->|Ops.STRIDE| stride["stride(strides) tinygrad/mixin/movement.py:264-266"]
```

Sources: [tinygrad/mixin/movement.py:141-266]()

---

## Broadcasting Rules

Broadcasting in tinygrad follows NumPy semantics, realized lazily using shape alignment and `expand()` via `Ops.EXPAND`. The key utilities come from `tinygrad/uop/ops.py`:

- `_align_left`: Left-aligns shapes for broadcasting, padding the smaller shape with ones on the left.
- `_broadcast_shape`: Computes the output shape by taking elementwise maximum after alignment.
- `broadcast_axes`: Identifies which axes require expansion (singleton dimensions needing broadcast).

In `MovementMixin`, the `_broadcast_to(new_shape)` method performs:

- Short-circuit if current shape equals `new_shape`.
- Raises errors if attempting to broadcast to fewer dimensions or incompatible shapes.
- Figures out expansion axes.
- Constructs `Ops.EXPAND` movement op with the appropriate expansion shape arguments.

This lazy approach supports efficient broadcasting without immediate data duplication or copy.

Sources: [tinygrad/mixin/movement.py:128-144](), [tinygrad/uop/ops.py:6-10]()

---

## Indexing and the View Pipeline

Tinygrad implements complex tensor indexing by normalizing indices, parsing them into view operations, and then applying these views lazily.

### Core Indexing Components

- `__getitem__`: Entry point that transparently dispatches to `_getitem` [tinygrad/mixin/op.py:57-95]().
- `_normalize_indices(indices)`: Expands ellipsis (`...`) into full slices, validates the number of indices, and prepares for parsing [tinygrad/mixin/movement.py:73-79]().
- `_parse_view_index(index, size)`: Converts each index element (int, slice, `None`) into a dictionary of `size`, `boundary`, `stride`, and `collapse_dim` [tinygrad/mixin/movement.py:86-113]().
- `_apply_view_ops(mops)`: Sequentially applies parsed view operations (`shrink`, `flip`, `stride`) to the tensor [tinygrad/mixin/movement.py:115-127]().

### Advanced Indexing

Advanced indexing (using tensors as indices):

1. Converts indices to broadcasted tensors.
2. Creates per-axis one-hot index masks via `_one_hot_along_dim`.
3. Combines masks with logical AND (`uprod`) to produce selection masks.
4. Uses `where` and sum reduction to extract the selected elements.
5. Optimizes consecutive tensor indices by converting multi-dimensional indices to linear indices to reduce overhead.

This allows very flexible and rich indexing patterns similar to NumPy/PyTorch.

Sources: [tinygrad/mixin/op.py:57-141](), [tinygrad/mixin/movement.py:73-127]()

---

## Creation and DType Mixins Integration

- Shape manipulation interplays with creation and dtype mixins such as `CreationMixin` and `ElementwiseMixin`.
- Creation mixins enforce shape validation and dtype handling, e.g., in `Tensor.empty()` and `Tensor.full()` which validate shapes, dtypes, and handle multi-device sharding [tinygrad/mixin/creation.py:10-95]().
- Elementwise mixins perform broadcasting, promotion of dtypes using `least_upper_dtype`, and invoke movement operations like expand implicitly [tinygrad/mixin/elementwise.py:1-35]().
- These integrations ensure consistent tensor semantics across creation, dtype promotion, and shape movement.

Sources: [tinygrad/mixin/elementwise.py:1-35](), [tinygrad/mixin/creation.py:10-95]()

---

## Device Placement and Multi-Device Support

### Device Association

Tensors associate with devices via names (strings or tuples). Upon creation, devices are canonicalized for consistency using `canonicalize_device` [tinygrad/mixin/creation.py:36-40]().

### Multi-Device Sharding and Unsharding

Tinygrad supports sharded tensors distributed across multiple devices for parallelism.

- The `Ops.UNSHARD` operator merges tensor shards logically, used to combine fragmented parts into a unified tensor.
- `multi_pm`: A pattern matcher in `tinygrad/schedule/multi.py` orchestrates optimization and transformation of multi-device movement ops.
- `contiguous_mops_to_view`: Uses `multi_pm` to fold movement ops on shards into simple view operations to avoid unnecessary data copies [tinygrad/tensor.py:21-45]().

---

### Multi-Device Sharding and Buffer Routing Flow

```mermaid
graph LR
  Tensor["Tensor instance"]
  Buffer["Buffer tinygrad/device.py"]
  Unshard["Ops.UNSHARD tinygrad/uop/ops.py"]
  MultiPM["multi_pm PatternMatcher tinygrad/schedule/multi.py"]

  Tensor --> Buffer
  Tensor --> Unshard
  Unshard --> MultiPM
```

Sources: [tinygrad/tensor.py:15-93](), [tinygrad/schedule/multi.py:1-35]()

---

## Contiguous Views and Buffer Mapping

To optimize memory aliases, tinygrad distinguishes between physical buffers and logical views generated by movement ops.

- `contiguous_mops_to_view` examines the movement ops on a tensor, checking if they collapse to a contiguous range over a `BUFFER` or `UNSHARD` base.
- If so, it rewrites the movement ops to a `SHRINK` (view slice) plus a `BITCAST` (reinterpreted shape) to provide a zero-copy view [tinygrad/tensor.py:29-45]().
- `CallifyCtx` is a graph transformation context that maps virtual views to underlying physical buffers to assist in graph rewriting [tinygrad/tensor.py:21-28]().

This mechanism enables memory-efficient views and avoids unnecessary data copies during shape operations.

Sources: [tinygrad/tensor.py:21-93]()

---

# Summary

Tinygrad's shape management centers on the `MovementMixin` interface, which abstracts core shape transformations implemented by both `Tensor` and lazy `UOp`. These include reshaping, broadcasting, permuting, padding, shrinking, flipping, and striding. Broadcasting rules respect NumPy semantics and use lazy expansion.

Indexing is implemented by parsing and normalizing user input into compound movement operations, with advanced indexing efficiently realized by selection masks.

Device placement is integrated closely with movement ops, especially in the case of sharded tensors distributed across multiple devices. Optimizations such as `contiguous_mops_to_view` reduce unnecessary copies by rewriting sequences of view ops to efficient zero-copy buffer views.

This modular, lazy, and symbolic design enables flexible and efficient high-level tensor operations in tinygrad, serving as a foundation for computation graphs, automatic differentiation, and compilation pipelines.

---

Sources:  
[tinygrad/mixin/movement.py:12-640](),  
[tinygrad/mixin/op.py:19-141](),  
[tinygrad/mixin/elementwise.py:1-35](),  
[tinygrad/mixin/creation.py:10-95](),  
[tinygrad/tensor.py:15-94](),  
[tinygrad/schedule/multi.py:1-35]()

---

# Page: UOp Graph System

# UOp Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



## Purpose and Scope

The UOp (Unified Operation) Graph System is the central intermediate representation (IR) in tinygrad, encompassing all computations—from high-level tensor operations to low-level device instructions—modeled as an immutable, deduplicated directed acyclic graph (DAG) [tinygrad/uop/ops.py:1-120](). This design enables flexible, architecture-neutral optimizations and transformations using a declarative graph rewrite framework.

This page provides a high-level overview of the UOp graph IR, the pattern matching infrastructure for graph transformations, and symbolic simplification techniques used during optimization and lowering phases.

For detailed technical specifics and concrete examples, refer to the child pages:
- [UOp Types and Construction](#3.1) — covers UOp categories like ALU, LOAD/STORE, REDUCE, RANGE, WMMA, CALL, PROGRAM; graph building; deduplication with `UOpMetaClass`; the pattern language `UPat`; spec verification; and Z3 bounds validation.
- [Pattern Matching and Graph Rewrites](#3.2) — details the `PatternMatcher` system, `graph_rewrite` engine, symbolic simplification rules, and compiled pattern (`UPat`) usage.
- [Visualization and Debugging](#3.3) — documents visual graph inspection interfaces, profiling timelines, UOp rewrite tracing, CFG views, and hardware profiling integration.

Sources: [tinygrad/uop/ops.py:1-120]()

---

## UOp Core Architecture

At the heart of the system lies the `UOp` class, each instance representing a single immutable node in the computation graph. A `UOp` stores:
- `op`: an operation code defined by the `Ops` enum, indicating the operator or instruction.
- `dtype`: the data type of the operation's output.
- `src`: a tuple of source `UOp` dependencies (inputs).
- `arg`: an opaque auxiliary argument holding metadata or parameters, often of type `ParamArg`.

This structure ensures structural deduplication and efficient reuse of shared sub-expressions [tinygrad/uop/ops.py:23-46](), [tinygrad/uop/__init__.py:13-102]().

### Mapping Natural Language Concepts to Code Entities (UOp Nodes)

Diagram: UOp Core Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Operation["Mathematical Operation or Control Flow"]
        DataType["Output Data Type"]
        Operands["Input Operands & Dependencies"]
        Metadata["Auxiliary Node Metadata"]
    end

    subgraph "Code_Entity_Space"
        UOpClass["UOp"]
        OpsEnum["Ops"]
        DTypeClass["DType"]
        ParamArgClass["ParamArg"]
    end

    Operation -.-> OpsEnum
    DataType -.-> DTypeClass
    Operands -.-> UOpClass
    Metadata -.-> ParamArgClass

    UOpClass -->|"op"| OpsEnum
    UOpClass -->|"dtype"| DTypeClass
    UOpClass -->|"src"| UOpClass
    UOpClass -->|"arg"| ParamArgClass
```
Sources: [tinygrad/uop/ops.py:23-46](), [tinygrad/uop/__init__.py:13-102]()

---

## Pattern Matching and Graph Rewrites

Tinygrad uses a declarative and extensible pattern matching system for automated graph transformation and optimization. This infrastructure is implemented primarily with `PatternMatcher` and `UPat` classes, residing in `tinygrad/uop/ops.py` and `tinygrad/uop/upat.py`.

- **Patterns (`UPat`)** describe graph subtrees or node structures to match.
- **PatternMatcher** holds pairs of such patterns with replacement or transformation functions.
- The **`graph_rewrite`** engine traverses UOp graphs, repeatedly applying these patterns until no further rewrites are possible, enabling powerful optimization pipelines [tinygrad/uop/ops.py:5-6]().

### Mapping Natural Language Patterns to Code Entities

Diagram: Pattern Matching Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        StructuralPattern["Graph Subtree Pattern"]
        RewriteAction["Transformation Function"]
        RewriteEngine["Iterative Rewriting Engine"]
    end

    subgraph "Code_Entity_Space"
        UPatClass["UPat"]
        PatternMatcherClass["PatternMatcher"]
        GraphRewriteFunc["graph_rewrite"]
    end

    StructuralPattern -.-> UPatClass
    RewriteAction -.-> PatternMatcherClass
    RewriteEngine -.-> GraphRewriteFunc

    PatternMatcherClass -->|"uses"| UPatClass
    GraphRewriteFunc -->|"applies"| PatternMatcherClass
```
Sources: [tinygrad/uop/ops.py:5-6]()

For detailed semantics of patterns, rule compilation, and examples of graph rewrites, see [Pattern Matching and Graph Rewrites](#3.2).

---

## Symbolic Simplification and Verification

Before lower-level compilation, tinygrad performs symbolic simplifications and formal verification passes to ensure correctness and optimize the graph.

- **Type Verification:** The function `type_verify` traverses UOps to confirm opcode, operand, dtype consistency according to the specification in `tinygrad/uop/spec.py` [tinygrad/uop/spec.py:10-38]().
- **Index Bounds Checking:** The `validate_index` function uses deterministic bounds (`vmin`, `vmax`) and, optionally, SMT solving via the Z3 theorem prover (`validate_index_with_z3`) to prevent out-of-bounds memory access at runtime [tinygrad/uop/spec.py:12-28]().
- **Symbolic Evaluation:** The helper `sym_infer` evaluates symbolic variables and expressions to concrete integers during JIT compilation and scheduling [tinygrad/uop/ops.py:94]().

These safeguards ensure generated device code is safe and efficient.

For construction rules, metadata semantics, and detailed validation logic, see [UOp Types and Construction](#3.1).

Sources: [tinygrad/uop/spec.py:10-38](), [tinygrad/uop/ops.py:94]()

---

## Visualization and Debugging

To facilitate development and troubleshooting of UOp graphs, tinygrad includes comprehensive visualization and debugging tools:

- **VIZ Server:** An interactive web-based viewer rendering graph structure and kernel timeline profiles [tinygrad/helpers.py:12]().
- **Rewrite Tracing:** Detailed logging of pattern matching statistics and applied rewrites with match tracking flags enables diagnosis of optimization passes.
- **Control Flow and Profiling Views:** Inspection of generated assembly control flow graphs (CFGs) and integration with AMD SQTT and NVIDIA PMA hardware profilers supports low-level performance analysis.

These facilities are critical for verifying graph correctness and tuning backends.

For full coverage of visual debugging and profiling workflows, see [Visualization and Debugging](#3.3).

Sources: [tinygrad/helpers.py:12]()

---

# Summary

The UOp Graph System is a flexible, unified IR in tinygrad embodying computations as immutable, deduplicated DAGs. With a robust pattern matching engine and symbolic simplification framework, it safely transforms high-level tensor operations into efficient, device-specific programs.

For a comprehensive technical view and implementation details, consult the related child pages:  
- [UOp Types and Construction](#3.1)  
- [Pattern Matching and Graph Rewrites](#3.2)  
- [Visualization and Debugging](#3.3)

Sources:  
[tinygrad/uop/ops.py:1-120](), [tinygrad/uop/__init__.py:13-102](), [tinygrad/uop/spec.py:10-38](), [tinygrad/helpers.py:12]()

---

# Page: UOp Types and Construction

# UOp Types and Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/null/test_upat_compile.py](test/null/test_upat_compile.py)
- [test/null/test_validate_oob.py](test/null/test_validate_oob.py)
- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)
- [tinygrad/uop/upat.py](tinygrad/uop/upat.py)
- [tinygrad/uop/validate.py](tinygrad/uop/validate.py)

</details>



This page documents the UOp (Unified Operation) type system and construction mechanisms in tinygrad. UOps form the core intermediate representation (IR), describing computations from high-level tensor operations down to low-level device interactions.

The page covers different UOp types, graph building, the `UOpMetaClass` deduplication system, the `UPat` pattern language and its compiled implementation in `tinygrad/uop/upat.py`, spec verification in `tinygrad/uop/spec.py`, and Z3-based bounds validation in `tinygrad/uop/validate.py`.

---

## UOp System Overview

The `UOp` system provides a unified, single intermediate representation (IR) spanning tinygrad's compilation pipeline. It models all operations—arithmetic, memory accesses, view transformations, control flow, and device-specific instructions—as immutable graph nodes with explicit dependencies.

- **Single IR Class:** The entire IR is composed of `UOp` instances identified by an `Ops` enum specifying the operation type [tinygrad/uop/__init__.py:13-102]().
- **Directed Acyclic Graph (DAG):** Each `UOp` depends on source UOps (`src` tuple), forming the computation graph [tinygrad/uop/ops.py:124-135]().
- **Deduplication Cache:** A global weak-reference cache in the metaclass ensures that identical UOps are reused, supporting structural sharing and efficient equality checks [tinygrad/uop/ops.py:93-110]().
- **Extensible Ops:** New operations can be added uniformly via the `Ops` enum [tinygrad/uop/__init__.py:13-102]().

Sources: [tinygrad/uop/__init__.py:13-102](), [tinygrad/uop/ops.py:93-135]()

---

## The UOp Data Structure and Deduplication

### The `UOp` Class

Defined as a frozen dataclass with slots for memory efficiency, the `UOp` class encapsulates each node in the computation graph. Important fields include `op` (`Ops`), `dtype` (`DType`), `src` (`tuple[UOp, ...]`), and `arg` (`Any`) [tinygrad/uop/ops.py:124-135](). Each `UOp` is immutable once created for thread-safe graph manipulations and memoization.

### UOp Construction and Deduplication (`UOpMetaClass`)

The `UOp` class uses a metaclass `UOpMetaClass` that intercepts instance creation to implement deduplication. The cache stores weak references keyed by the tuple `(op, dtype, src, arg)` so that repeated constructions share the same instance [tinygrad/uop/ops.py:93-110]().

Diagram: UOp Construction and Deduplication Flow
```mermaid
graph TB
    Call["UOpMetaClass.__call__"]
    Key["Key_tuple = (op, dtype, src, arg)"]
    Check["ucache.get(key)"]
    WeakRef["Get weakref from ucache"]
    Valid["Is weakref alive?"]
    ReturnCached["Return cached UOp instance"]
    CreateNew["Create new UOp instance"]
    CacheAdd["Store weakref in ucache"]
    BufferMap["Assign hardware Buffer to Ops.BUFFER"]

    Call --> Key
    Key --> Check
    Check -- "Yes" --> WeakRef
    WeakRef --> Valid
    Valid -- "Yes" --> ReturnCached
    Valid -- "No" --> CreateNew
    Check -- "No" --> CreateNew
    CreateNew --> CacheAdd
    CacheAdd --> BufferMap
    BufferMap --> ReturnCached
```
Sources: [tinygrad/uop/ops.py:93-135]()

---

## The `Ops` Enum: UOp Types

The central opcodes of UOps are defined by the `Ops` enum, which also influences the toposort order of graph nodes [tinygrad/uop/__init__.py:13-102]().

| Category | Examples | Description |
|---|---|---|
| **Defines/Special** | `PARAM`, `BUFFER`, `SPECIAL`, `ALLOC` | Variable bindings, buffer allocation, and special nodes [tinygrad/uop/__init__.py:17-20]() |
| **Load/Store Ops** | `INDEX`, `SHRINK`, `LOAD`, `STORE` | Pointer arithmetic and memory load/store operations [tinygrad/uop/__init__.py:46-49]() |
| **Arithmetic (ALU)** | `ADD`, `MUL`, `MAX`, `CMPLT`, `WHERE` | Unary, binary, and ternary arithmetic/logic operations [tinygrad/uop/__init__.py:57-68]() |
| **Tensor Core Ops** | `WMMA` | GPU tensor core matrix multiply-accumulate ops [tinygrad/uop/__init__.py:54]() |
| **Control Flow Ops** | `RANGE`, `IF`, `BARRIER`, `END`, `BACKEDGE` | Loop ranges, conditionals, and synchronization [tinygrad/uop/__init__.py:72-73]() |
| **Movement Ops** | `RESHAPE`, `PERMUTE`, `PAD`, `EXPAND`, `SHRINK` | Shape and view transformations (tensor graph specific) [tinygrad/uop/__init__.py:92-94]() |
| **Reduction Ops** | `REDUCE`, `ALLREDUCE` | Reduction and collective operations [tinygrad/uop/__init__.py:97]() |
| **Pipeline & Execution** | `GROUP`, `AFTER`, `SINK`, `NOOP`, `PROGRAM` | Execution ordering and grouping of UOps [tinygrad/uop/__init__.py:25-35]() |

### Semantic Classifications: `GroupOp`

The `GroupOp` class defines sets of ops useful for pattern matching and rewriting [tinygrad/uop/__init__.py:103-134]():
- `GroupOp.Unary`, `GroupOp.Binary`, `GroupOp.Ternary`, `GroupOp.ALU` [tinygrad/uop/__init__.py:104-108]()
- `GroupOp.Elementwise`, `GroupOp.Defines`, `GroupOp.Irreducible` [tinygrad/uop/__init__.py:112-116]()
- `GroupOp.Movement`, `GroupOp.Commutative`, `GroupOp.Associative`, `GroupOp.Reduce` [tinygrad/uop/__init__.py:117-129]()

Sources: [tinygrad/uop/__init__.py:13-134]()

---

## UPat: Pattern Language and Compilation (`tinygrad/uop/upat.py`)

`UPat` enables declarative pattern matching on `UOp` graphs, allowing flexible graph rewrites and spec enforcement [tinygrad/uop/ops.py:1017-1067]().

For performance-sensitive rewriters, `UPat` patterns are compiled into native Python predicate functions via `tinygrad/uop/upat.py`:
- `_get_clause`: Recursively builds condition clauses capturing pattern constraints [tinygrad/uop/upat.py:17-62]().
- `do_process_and`: Simplifies and combines clauses into efficient boolean expressions [tinygrad/uop/upat.py:66-112]().
- `pm_renderer`: Renders pattern IR into Python code strings [tinygrad/uop/upat.py:121-131]().

Sources: [tinygrad/uop/upat.py:1-155](), [tinygrad/uop/ops.py:1017-1067]()

---

## Spec Verification (`tinygrad/uop/spec.py`)

Formal structural and typing invariants of UOp graphs are checked using `type_verify` and `spec_shared` patterns defined in `tinygrad/uop/spec.py`:
- `type_verify`: Iterates through the toposort of a `UOp` graph and applies specification matchers [tinygrad/uop/spec.py:34-43]().
- `spec_shared`: Enforces rules for `SINK`, `CONST`, `STACK`, ALUs, `CAST`, `RANGE`, `INDEX`, `END`, `BACKEDGE`, `PARAM`, and `AFTER` [tinygrad/uop/spec.py:48-115]().

Sources: [tinygrad/uop/spec.py:1-115]()

---

## Z3-Based Bounds Validation (`tinygrad/uop/validate.py`)

Tinygrad guarantees safe buffer memory accesses through symbolic bounds checks combining fast heuristics with SMT solving via `tinygrad/uop/validate.py`.

### Validation Workflow ([tinygrad/uop/validate.py:83-105]())

1. **Fast checks:** Use `vmin`/`vmax` symbolic bounds on `UOp`s representing buffer indices. If the min/max fall inside buffer sizes, accept immediately [tinygrad/uop/spec.py:10-22]().
2. **Fallback SMT Check:** When bounds are insufficient, invoke `validate_index_with_z3` [tinygrad/uop/validate.py:94-105]() which translates UOps to Z3 expressions via `uops_to_z3` [tinygrad/uop/validate.py:83-92]() and queries the Z3 solver for out-of-bounds satisfiability [tinygrad/uop/validate.py:98-102]().

Diagram: Z3 Bounds Validation Flow
```mermaid
graph TB
    UOpGraph["UOpGraph: (index expression, gating condition)"]
    Translate["uops_to_z3 converts UOp to z3.ExprRef"]
    Solver["z3.Solver with added constraints & mask"]
    Check["solver.check((idx < 0) or (sz <= idx))"]
    Unsat["z3.unsat: index access is valid"]
    Sat["z3.sat/unknown: out-of-bounds or uncertain"]

    UOpGraph --> Translate
    Translate --> Solver
    Solver --> Check
    Check -- "unsat" --> Unsat
    Check -- "sat/unknown" --> Sat
```
Sources: [tinygrad/uop/validate.py:1-105](), [tinygrad/uop/spec.py:10-34]()

---

## Graph Building and Construction Pipeline

The construction pipeline bridges tensor semantics and low-level device code via explicit UOp graphs and range expansion.

Diagram: Construction Pipeline Code Mapping
```mermaid
graph LR
    subgraph NaturalLanguageSpace["User / Tensor Conceptual Layer"]
        TensorOps["Tensor Operations API"]
        Indexing["Indexing & Range Constructs"]
    end

    subgraph CodeEntitySpace["tinygrad Code Entities"]
        UOpClass["tinygrad/uop/ops.py: UOp class & Ops enum"]
        RangeifyPass["tinygrad/schedule/rangeify.py: cleanup_dead_axes & remove_bufferize"]
        IndexingCtx["tinygrad/schedule/indexing.py: IndexingContext & run_rangeify"]
        Linearizer["tinygrad/codegen/late/linearizer.py: linearize"]
    end

    TensorOps -- "Builds UOp DAG" --> UOpClass
    UOpClass -- "Lowers to Ranges & Indexing" --> RangeifyPass
    RangeifyPass -- "Uses IndexingContext" --> IndexingCtx
    IndexingCtx -- "Prepares for codegen" --> Linearizer
```

- **Rangeify Pipeline:** `run_rangeify` in `tinygrad/schedule/indexing.py` and cleanup passes in `tinygrad/schedule/rangeify.py` convert tensor-level operations into explicit loop ranges (`RANGE`), bufferization (`STAGE`), and pointer arithmetic (`INDEX`) [tinygrad/schedule/rangeify.py:21-124](), [tinygrad/schedule/indexing.py:10-144]().
- **Indexing Context:** `IndexingContext` manages range generation, realization maps, and non-removable buffer tracking [tinygrad/schedule/indexing.py:10-22]().

Sources: [tinygrad/schedule/rangeify.py:1-154](), [tinygrad/schedule/indexing.py:1-146](), [tinygrad/codegen/__init__.py:1-138]()

---

# Page: Pattern Matching and Graph Rewrites

# Pattern Matching and Graph Rewrites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/external/external_uop_gc.py](test/external/external_uop_gc.py)
- [test/null/test_const_folding.py](test/null/test_const_folding.py)
- [test/null/test_graph_rewrite.py](test/null/test_graph_rewrite.py)
- [test/null/test_pattern_matcher.py](test/null/test_pattern_matcher.py)
- [test/null/test_simplify_valid_idx.py](test/null/test_simplify_valid_idx.py)
- [test/null/test_uop_graph.py](test/null/test_uop_graph.py)
- [test/null/test_uop_symbolic.py](test/null/test_uop_symbolic.py)
- [test/null/test_uop_vmin_vmax.py](test/null/test_uop_vmin_vmax.py)
- [test/null/test_uops.py](test/null/test_uops.py)
- [test/null/test_upat_compile.py](test/null/test_upat_compile.py)
- [tinygrad/codegen/decomp/op.py](tinygrad/codegen/decomp/op.py)
- [tinygrad/codegen/simplify.py](tinygrad/codegen/simplify.py)
- [tinygrad/uop/divandmod.py](tinygrad/uop/divandmod.py)
- [tinygrad/uop/render.py](tinygrad/uop/render.py)
- [tinygrad/uop/symbolic.py](tinygrad/uop/symbolic.py)
- [tinygrad/uop/upat.py](tinygrad/uop/upat.py)

</details>



## Purpose and Scope

This page documents tinygrad's **PatternMatcher** system, a rule-based graph transformation engine that transforms Unified Operation (**UOp**) graphs. This system is central to implementing symbolic simplification, algebraic rewriting, constant folding, domain-specific optimization rules, and the lowering of the UOp intermediate representation to device-specific code.

Key components and their locations include:

- `tinygrad/uop/ops.py`: Core UOp IR, the `PatternMatcher` engine, and `graph_rewrite()` function.  
- `tinygrad/uop/symbolic.py`: Symbolic simplification rules, invalid value propagation, and algebraic rewrites. [tinygrad/uop/symbolic.py:1-113]()  
- `tinygrad/uop/upat.py`: Compiled `UPat` pattern matching implementation for optimized matching.  
- `tinygrad/uop/divandmod.py`: Folding and reasoning about integer division and modulus operations. [tinygrad/uop/divandmod.py:1-109]()  

Sources: [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:1-113](), [tinygrad/uop/divandmod.py:1-109](), [tinygrad/uop/upat.py:1-150]()

---

## Overview

tinygrad uses a graph-based intermediate representation called **UOp graphs**. Nodes in these graphs represent primitive operations including arithmetic, memory access, loops, and control flow constructs. To optimize and canonicalize these graphs, the **PatternMatcher** framework applies rewrite rules that match subgraphs and replace them with simpler or more efficient equivalents.

### Rewrite Engine Workflow

1. **Pattern Specification**: Rewrites are defined as pairs `(pattern, rewrite_fn)`, where `pattern` is a `UPat` instance describing a subtree shape and semantic constraints, and `rewrite_fn` produces a replacement UOp graph from matched variables.  
2. **PatternMatcher**: An ordered set of these rewrite pairs applied until a pattern matches or all fail.  
3. **Graph Traversal (`graph_rewrite`)**: Recursively traverses the UOp graph bottom-up, rewriting children first, then applying the patterns to the parent node with memoization to avoid duplicate work.  
4. **Rewrite Application**: When a pattern matches, the corresponding rewrite function generates a replacement subtree.  
5. **Fixpoint Iteration**: `graph_rewrite` can be called repeatedly or recursively until no further rewrites apply, ensuring maximum simplification.  

### Data Flow of Pattern Matching and Graph Rewriting

```mermaid
graph TD
    UOpGraph["UOp Graph (tinygrad/uop/ops.py)"]
    GraphRewrite["graph_rewrite Function (tinygrad/uop/ops.py)"]
    PatternMatcherEngine["PatternMatcher Engine (tinygrad/uop/ops.py)"]
    PatternMatch["UPat.match (tinygrad/uop/ops.py / upat.py)"]
    RewriteFn["Rewrite function (e.g., simplify_pow in symbolic.py)"]
    NewGraph["Rewritten UOp Subgraph"]
    Memoization["Memo Cache"]
    Iteration["Iterate until fixpoint"]

    UOpGraph --> GraphRewrite
    GraphRewrite --> PatternMatcherEngine
    PatternMatcherEngine --> PatternMatch
    PatternMatch -->|Match| RewriteFn
    RewriteFn --> NewGraph
    NewGraph --> Memoization
    Memoization --> GraphRewrite
    GraphRewrite --> Iteration
    Iteration -->|No more rewrites| NewGraph
```
Sources: [tinygrad/uop/ops.py:1110-1160](), [tinygrad/uop/symbolic.py:18-18](), [tinygrad/codegen/simplify.py:1-6]()

---

## The UPat Pattern Language

`UPat` (Unified Pattern) is a declarative DSL and composable pattern specification for matching UOp graph nodes based on their operation, operand structure, data types, and semantic predicates.

### Key Features of UPat

- **Operation Matching:** Specify one or multiple operations or groups (`Ops`, `GroupOp`). For example, `UPat(Ops.ADD)` matches an add operation; `UPat(GroupOp.Binary)` matches any binary ALU op.  
- **Type Constraints:** Patterns can require exact or weak type matches, or can filter on dtypes.  
- **Recursive Source Matching:** Child/source operands can be matched explicitly, including variable length (`allow_any_len=True`). [tinygrad/uop/symbolic.py:90-90]()  
- **Named Variables:** Patterns can capture subcomponents as named variables accessible in rewrite lambdas.  
- **Fluent Construction:** Supports Python operator overloading for building patterns naturally (`+`, `*`, `.where()`, `.load()`).  

### Example Pattern in `symbolic.py`

Normalizing `where` expressions that contain invalid values:

```python
(UPat.var("cond").where(invalid_pat, UPat.var("val")), lambda cond, i, val: cond.logical_not().where(val, i))
```
[tinygrad/uop/symbolic.py:95-95]()

Here, an invalid branch is detected and swapped with its complement for optimization.

### Constant and Variable Patterns

- `UPat.var("x")`: Matches any UOp, captures as `"x"`.  
- `UPat.cvar("c")`: Matches exactly constant nodes (`Ops.CONST`), captures as `"c"`. [tinygrad/codegen/simplify.py:72-72]()

Sources: [tinygrad/uop/ops.py:1100-1135](), [tinygrad/uop/symbolic.py:63-102](), [tinygrad/uop/ops.py:103-134]()

---

## PatternMatcher Engine

`PatternMatcher` bundles pairs of `(UPat pattern, rewrite function)` and tries them sequentially on each node:

### Responsibilities

- Attempt matching each pattern against the given UOp node.  
- Upon the first successful match, invoke the rewrite handler with the captured subtrees.  
- Return the rewritten node or return `None` to indicate no match.  
- Supports composition of multiple pattern matchers by merging patterns. [tinygrad/codegen/simplify.py:97-97]()  
- Optimized matcher code generation for performance in `tinygrad/uop/upat.py`.  

### Execution Flow

```mermaid
graph TD
    Input["UOp Node uop"]
    Matcher["PatternMatcher.rewrite(uop, ctx)"]
    Pattern1["Try Pattern 1 (UPat)"]
    PatternN["Try Next Pattern"]
    Success["Pattern matched"]
    Fail["No match"]
    RewriteFn["Call rewrite_fn(**captures)"]
    Output["Return rewritten UOp"]
    Continue["Continue to next pattern"]

    Input --> Matcher
    Matcher --> Pattern1
    Pattern1 -->|No| PatternN
    Pattern1 -->|Yes| Success
    Success --> RewriteFn
    RewriteFn --> Output
    PatternN -->|No| Fail
    Fail --> Output
    PatternN -->|Yes| Success
```
Sources: [tinygrad/uop/ops.py:1100-1150](), [tinygrad/uop/upat.py:1-150]()

---

## Symbolic Simplification System

The symbolic simplification engine provides algebraic transformations, constant folding, and careful invalid value handling.

### Key Simplifications in `symbolic.py`

- **Constant Folding:** If all children are constants, compute the ALU operation eager and replace by a constant (`fold_const_alu`). [tinygrad/uop/symbolic.py:30-30]()  
- **Power Simplifications:** Special rules for power operations, e.g. splitting powers into multiplications or square roots (`simplify_pow`). [tinygrad/uop/symbolic.py:16-22]()  
- **Invalid Value Propagation:** The pattern matcher `pm_data_invalid` captures and correctly propagates `Invalid` values, ensuring that invalid inputs poison the entire expression in a controlled way (avoiding overly aggressive optimizations like `0*Invalid -> 0`). [tinygrad/uop/symbolic.py:62-105]()  
- **Division and Modulus Recombination:** The matcher `fold_add_divmod_recombine` looks for expressions like `(base%div)*mul + (base//div)*(div*mul)` which can combine back to `base*mul`. [tinygrad/uop/symbolic.py:44-60]()  
- **Bitcast Folding:** Fold bitcast operations under constant operands to canonicalize constant representations (`fold_bitcast`). [tinygrad/uop/symbolic.py:24-28]()  
- **Range and Reduction Simplifications:** Some algebraic reductions on `REDUCE` and `RANGE` nodes remove unreferenced iteration ranges or lift operations out of reductions when safe. [tinygrad/codegen/simplify.py:81-95]()  

### Div/Mod Folding in `divandmod.py`

Handles integer division and modulus simplification with constant and symbolic denominators:

- **Constant denominator rules:** Simplify nested divisions or mod expressions, factor out GCDs, and apply modular arithmetic properties. [tinygrad/uop/divandmod.py:21-70]()  
- **Variable denominator rules:** When denominator is variable, attempt to factor common gcd and simplify accordingly. [tinygrad/uop/divandmod.py:72-96]()  
- Encodes the complex rules in a dedicated `PatternMatcher`, `div_and_mod_symbolic`. [tinygrad/uop/divandmod.py:98-109]()  

### Helpers in `codegen/simplify.py`

- Flattening nested ranges, merging adjacent iteration ranges. [tinygrad/codegen/simplify.py:8-38]()  
- Lifting out operations over reductions to reduce overhead. [tinygrad/codegen/simplify.py:97-119]()  

Sources: [tinygrad/uop/symbolic.py:16-102](), [tinygrad/uop/divandmod.py:7-97](), [tinygrad/codegen/simplify.py:8-130](), [tinygrad/uop/ops.py:57-58]()

---

## The Compiled UPat System

To improve performance of pattern matching, tinygrad compiles `UPat` patterns into optimized Python code. This is implemented in `tinygrad/uop/upat.py`. Key points:

- **UPat Compilation**: Translates a `UPat` declarative pattern into a matching Python function that can quickly test if a UOp node satisfies the pattern and extract bindings. This reduces overhead of interpretive matching for large Matcher sets.  
- **Efficient Tree Traversal**: By compiling hierarchical patterns, matching only descends into relevant children and enforces predicate constraints early.  
- This compiled matcher replaces or complements the pure Python pattern matching in `PatternMatcher`, leading to faster `graph_rewrite` passes.  

Sources: [tinygrad/uop/upat.py:1-150]()

---

## Interaction with the Graph Rewrite Engine

The `graph_rewrite()` function in `tinygrad/uop/ops.py` is the central driver that applies rewrites to the UOp graph using a given `PatternMatcher`. It is responsible for recursively rewriting all operands before attempting to rewrite the current node, memoizing results for efficiency.

It supports:

- **Contextual Substitutions:** Allow passes to keep track of replacements for valid ranges or known simplifications. [tinygrad/codegen/simplify.py:51-56]()  
- **Iterative Simplification:** Repeatedly applies rewrites until no changes occur (fixpoint).  

Sources: [tinygrad/uop/ops.py:1100-1160]()

---

## Summary Diagram: From Natural Language to Code Entities

```mermaid
graph TD
  subgraph NaturalLanguage["Conceptual System"]
    PatternMatcherSys["PatternMatcher System"]
    GraphRewriteEng["graph_rewrite Engine"]
    SymbolicSimplify["Symbolic Simplification Rules"]
    UPatCompiled["Compiled UPat Matching"]
  end

  subgraph CodeEntities["Codebase Components"]
    OpsMod["tinygrad/uop/ops.py"]
    SymbolicMod["tinygrad/uop/symbolic.py"]
    DivModMod["tinygrad/uop/divandmod.py"]
    UPatMod["tinygrad/uop/upat.py"]
  end

  PatternMatcherSys --> OpsMod
  GraphRewriteEng --> OpsMod
  SymbolicSimplify --> SymbolicMod
  SymbolicSimplify --> DivModMod
  UPatCompiled --> UPatMod

  OpsMod -->|[defines]| PatternMatcher
  OpsMod -->|[defines]| graph_rewrite
  OpsMod -->|[uses]| UPat
  SymbolicMod -->|[defines]| symbolic_rules_pm_data_invalid
  DivModMod -->|[defines]| div_and_mod_symbolic
  UPatMod -->|[defines]| compiled_pattern_matcher
```
Sources: [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:1-113](), [tinygrad/uop/divandmod.py:1-109](), [tinygrad/uop/upat.py:1-150]()

---

## Example: Symbolic Rewrite Rule Snippet from `symbolic.py`

```python
pm_data_invalid = PatternMatcher([
  (invalid_pat.broadcast(name="s"), lambda i,s: i.expand(s.shape)),
  (UPat(GroupOp.Unary|{Ops.CAST, Ops.BITCAST}, src=(invalid_pat,)), lambda i: i),
  (UPat(GroupOp.Unary|{Ops.CAST, Ops.BITCAST}, src=(invalid_gate,), name="op"),
   lambda cond,x,op,i: cond.where(op.replace(src=(x,)), i)),
  (UPat(GroupOp.Binary, src=(invalid_gate, UPat.var("y")), name="alu"), lambda cond,x,y,alu,i: cond.where(x.alu(alu.op,y), i)),
  # ... many other invalid value patterns ...
])
```
[tinygrad/uop/symbolic.py:81-88]()

This demonstrates how invalid data is propagated through unary, cast, binary, and gate operations, preserving correctness and enabling simplification of expressions involving invalid or masked data.

Sources: [tinygrad/uop/symbolic.py:63-102]()

---

## Pattern Matching and Rewrite Usage in Tests

The correctness and identity of rewrites via `graph_rewrite` are verified extensively in tests such as `test/null/test_uop_symbolic.py` [test/null/test_uop_symbolic.py:31-45]() and `test/null/test_uop_graph.py` [test/null/test_uop_graph.py:101-122](). These tests assure that symbolic simplification behaves as expected and that rewrites preserve equivalences, often using SMT (Z3) solving to prove semantic equality [test/null/test_uop_symbolic.py:32-35]().

Sources: [test/null/test_uop_symbolic.py:1-145](), [test/null/test_uop_graph.py:1-182]()

---

## Summary Table: Core Entities and Files

| Entity               | Role                                                        | Primary File(s)                        |
|:---------------------|:------------------------------------------------------------|:-------------------------------------|
| `UOp`                | The fundamental node of the UOp expression graph.           | [tinygrad/uop/ops.py:1-123]()        |
| `UPat`               | Declarative pattern language for matching UOp subgraphs.    | [tinygrad/uop/ops.py:1100-1135]()    |
| `PatternMatcher`     | Container and engine for iterating and applying rewrite rules.| [tinygrad/uop/ops.py:1100-1105]()    |
| `graph_rewrite`      | Recursively rewrites UOp graphs using a PatternMatcher.     | [tinygrad/uop/ops.py:1110-1160]()    |
| `symbolic`           | Core symbolic simplification PatternMatcher instance.       | [tinygrad/uop/symbolic.py:1-113]()   |
| `div_and_mod_symbolic`| Specialized div/mod simplification rules.                  | [tinygrad/uop/divandmod.py:98-109]() |
| `UPatCompiled`       | Compiled optimized matching for UPat patterns.              | [tinygrad/uop/upat.py:1-150]()       |

Sources: Various as above.

---

# End of 3.2 Pattern Matching and Graph Rewrites

---

# Page: Visualization and Debugging

# Visualization and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [extra/sqtt/README.md](extra/sqtt/README.md)
- [extra/sqtt/examples/gfx950/profile_empty_run_0.pkl](extra/sqtt/examples/gfx950/profile_empty_run_0.pkl)
- [extra/sqtt/examples/gfx950/profile_empty_run_1.pkl](extra/sqtt/examples/gfx950/profile_empty_run_1.pkl)
- [extra/sqtt/examples/gfx950/profile_gemm_run_0.pkl](extra/sqtt/examples/gfx950/profile_gemm_run_0.pkl)
- [extra/sqtt/examples/gfx950/profile_gemm_run_1.pkl](extra/sqtt/examples/gfx950/profile_gemm_run_1.pkl)
- [extra/sqtt/examples/gfx950/profile_plus_run_0.pkl](extra/sqtt/examples/gfx950/profile_plus_run_0.pkl)
- [extra/sqtt/examples/gfx950/profile_plus_run_1.pkl](extra/sqtt/examples/gfx950/profile_plus_run_1.pkl)
- [extra/sqtt/install_rocprof_decoder.py](extra/sqtt/install_rocprof_decoder.py)
- [extra/sqtt/rgptool.py](extra/sqtt/rgptool.py)
- [extra/sqtt/roc.py](extra/sqtt/roc.py)
- [extra/sqtt/sqtt.h](extra/sqtt/sqtt.h)
- [test/amd/test_sqtt_examples.py](test/amd/test_sqtt_examples.py)
- [test/amd/test_sqtt_profiler.py](test/amd/test_sqtt_profiler.py)
- [test/amd/test_sqttmap.py](test/amd/test_sqttmap.py)
- [test/null/test_viz.py](test/null/test_viz.py)
- [tinygrad/renderer/amd/sqtt.py](tinygrad/renderer/amd/sqtt.py)
- [tinygrad/runtime/autogen/sqtt.py](tinygrad/runtime/autogen/sqtt.py)
- [tinygrad/viz/README.md](tinygrad/viz/README.md)
- [tinygrad/viz/cli.py](tinygrad/viz/cli.py)
- [tinygrad/viz/index.html](tinygrad/viz/index.html)
- [tinygrad/viz/js/index.js](tinygrad/viz/js/index.js)
- [tinygrad/viz/js/worker.js](tinygrad/viz/js/worker.js)
- [tinygrad/viz/serve.py](tinygrad/viz/serve.py)

</details>



This page documents tinygrad's visualization and debugging infrastructure. It enables developers to inspect UOp graph transformations, trace rewrite passes, debug compilation workflows, and profile kernel execution both at a high level and with detailed hardware event data. The system integrates multiple components to provide a comprehensive view into the internal workings of tinygrad, facilitating debugging, performance tuning, and an in-depth understanding of the compilation and execution pipeline.

Key components covered here include:
- **Visual Graph Inspection via the VIZ Server**: An interactive HTTP server serving rewrite traces, UOp graphs, source code, assembly, and profiling timelines.
- **Profiling Timelines and Memory Tracking**: Visualization of kernel execution intervals, memory allocations, and hardware events on an interactive canvas.
- **UOp Rewrite Tracing and Assembly CFG Views**: Detailed views of each graph rewrite step with diff highlighting and control flow graph layouts of the kernel assembly.
- **AMD SQTT / NVIDIA PMA Hardware Profiling Integration**: Kernel-level profiling using AMD's SQ Thread Trace (SQTT) and NVIDIA's PMA hardware event capture, decoded and presented alongside software-level profiling.

---

## Visualization Server Architecture

The visualization server is implemented as a standalone HTTP server in `tinygrad/viz/serve.py` [tinygrad/viz/serve.py:1-20](). It exposes JSON endpoints that serve data for kernel rewrite traces, UOp graphs, code source, disassembly, and profiling timeline events. The server uses a custom TCP server subclass `TCPServerWithReuse` allowing rapid port reuse on restart [tinygrad/viz/serve.py:16-20](). It also supports Server-Sent Events (SSE) streams for real-time updates [tinygrad/viz/serve.py:29-40]().

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "Rewrite Capture & Profiling"
      A["TrackedPatternMatcher + rewrite_group<br/>(tinygrad/uop/ops.py)"]
      B["RewriteTrace instance<br/>(tinygrad/uop/ops.py)"]
      C["ProfileEvent lists<br/>(tinygrad/helpers.py)"]
    end

    subgraph "VIZ HTTP Server<br/>tinygrad/viz/serve.py"
      D["HTTPRequestHandler.do_GET()"]
      E["/ctxs endpoint<br/>list_items()"]
      F["/graph-rewrites endpoint<br/>get_full_rewrite()"]
      G["/get_profile endpoint<br/>get_profile()"]
      H["Static views (/uops, /code, /asm)"]
    end

    subgraph "Data Processing"
      I["uop_to_json(data:VizData, x:UOp)<br/>Serialize UOp graphs w/ filtering"]
      J["timeline_layout()<br/>Encode profile timeline events"]
      K["sqtt_timeline()<br/>AMD SQTT event decode"]
      L["amd_decode()<br/>Disassemble AMD kernel ELF"]
    end

    subgraph "Frontend<br/>index.html + JS"
      M[".ctx-list UI<br/>List rewrite kernel runs"]
      N["#graph-svg<br/>D3 + dagre graph layout"]
      O["#profiler canvas<br/>Timeline + memory visualization"]
      P[".metadata pane<br/>Detail view of selection"]
    end

    A --> B
    B --> E
    B --> F
    C --> G

    D --> E
    D --> F
    D --> G
    D --> H

    F --> I
    G --> J
    G --> K
    H --> L

    E --> M
    I --> N
    J --> O
    N --> P
    O --> P
```

Sources: [tinygrad/viz/serve.py:16-40](), [tinygrad/viz/serve.py:68-94](), [tinygrad/viz/serve.py:109-130]()

The server keeps all rewrite traces and profiling data in a `VizData` instance in memory for quick access [tinygrad/viz/serve.py:69-76](). Initialization happens in `load_rewrites` which prepares contextual metadata for each kernel rewrite and step. Each step has associated metadata such as rewrite location, name, stack trace (on first step), and links to source or assembly views [tinygrad/viz/serve.py:68-88]().

Requests to `/ctxs` return a JSON list of kernel context rewrite groups with their steps. `/graph-rewrites` returns the full UOp graph corresponding to a selected rewrite step. `/get_profile` provides timeline profiling data for UI rendering. Static endpoints `/uops`, `/code`, `/asm` provide text or source code views.

---

## Graph Visualization and Debugging

tinygrad provides detailed inspection of the Unified Operation (UOp) graph IR at every rewrite step, helping developers understand kernel transformations and debug the compilation pipeline.

### UOp Serialization to JSON

The function `uop_to_json(data:VizData, x:UOp)` serializes the entire UOp subgraph reachable from the node `x` into JSON [tinygrad/viz/serve.py:114-126](). It uses heuristics to declutter the graph, filtering out intermediate or trivial nodes:
- Excludes all `Ops.CONST` nodes except the target node, to reduce noise [tinygrad/viz/serve.py:119-120]().
- Omits empty `Ops.STACK` nodes [tinygrad/viz/serve.py:121]().
- Removes broadcast operations like `RESHAPE`, `EXPAND` that only propagate constant values [tinygrad/viz/serve.py:123]().
- Removes some `GroupOp.Movement` operations which propagate stack constants [tinygrad/viz/serve.py:124]().
- Arguments are converted to readable strings with `shape_to_str` and `mask_to_str` helpers [tinygrad/viz/serve.py:99-101]().
- Nodes are annotated with color codes based on the `AddrSpace` of their data (e.g., ALU, REGISTER, GLOBAL) using `addrspace_colors` [tinygrad/viz/serve.py:46-50]().

### Interactive Graph Layout

Graph layout is delegated to a Web Worker running `tinygrad/viz/js/worker.js` which uses the `dagre` library for auto-layout of graphs [tinygrad/viz/js/worker.js:14-16]().
- The worker listens for messages with JSON graph data and computes node positions [tinygrad/viz/js/worker.js:11-21]().
- `layoutUOp()` arranges UOp nodes horizontally with ranks left-to-right. It supports collapsing sources for CALL and PROGRAM nodes for clarity by toggling edges and node display [tinygrad/viz/js/worker.js:54-140]().
- `layoutCfg()` organizes assembly control flow graphs vertically top-down, preparing blocks and paths [tinygrad/viz/js/worker.js:24-52]().

Frontend JavaScript, loaded via `index.html` and implemented in `tinygrad/viz/js/index.js`, handles interactivity [tinygrad/viz/js/index.js:3-94](). Nodes can be clicked to highlight ancestors, descendants, and connected edges [tinygrad/viz/js/index.js:80-94]().

Sources: [tinygrad/viz/serve.py:110-130](), [tinygrad/viz/js/worker.js:10-140](), [tinygrad/viz/js/index.js:70-90]()

---

## AMD SQTT and NVIDIA PMA Hardware Profiling Integration

tinygrad integrates hardware profiling from AMD’s SQ Thread Trace (SQTT) and NVIDIA's PMA profiling into the visualization infrastructure, exposing detailed kernel execution timing, stalls, occupancy, and instruction-level events.

### AMD SQTT Packet Decoding

The AMD SQTT trace is decoded in two phases:
- A lightweight nibble-based decoder implemented in `tinygrad/renderer/amd/sqtt.py` parses raw SQTT blobs into typed packet classes representing wave start, wave end, instruction packets, and timestamps [tinygrad/renderer/amd/sqtt.py:1-210]().
- Higher-level decoding and integration uses the `rocprof-trace-decoder` library accessed via `extra/sqtt/roc.py`. This library provides callbacks to decode occupancy and wave execution events, returning structured `WaveExec` objects containing raw instruction blobs with timing information [extra/sqtt/roc.py:31-77]().

The `_ROCParseCtx` class manages the state of decoding, dispatches callbacks for occupancy and wave events, and helps unpack instruction-level execution details [extra/sqtt/roc.py:50-76](). The `isa_cb` callback hooks into the decoder to provide disassembly strings for instructions, leveraging `test.amd.disasm` and kernel ELF mappings [extra/sqtt/roc.py:103-116]().

### Integration with tinygrad Visualization

Once decoded, these hardware events are converted into profile timeline events consumed by the VIZ server and UI components to display kernel execution, stalls, and wavefront occupancy in the interactive timeline view [tinygrad/viz/serve.py:107-130]().

```mermaid
graph LR
    subgraph AMD Hardware Profiling
      SQTTEvents["ProfileSQTTEvent<br/>tinygrad/runtime/ops_amd.py"]
    end

    subgraph ROCPROF Decoder Wrapper
      ROCParseCtx["_ROCParseCtx<br/>event and wave state"]
      Decode["decode(sqtt_evs, disasms)"]
      TraceCB["trace_cb() to handle occupancy & wave records"]
      IsaCB["isa_cb() disassembles instructions"]
    end

    subgraph Output
      WaveExec["WaveExec objects<br/>begin_time, end_time, insts (bytecode)"]
      InstExec["InstExec<br/>PC, stall, duration, time"]
    end

    SQTTEvents --> Decode
    Decode --> ROCParseCtx
    ROCParseCtx --> TraceCB
    ROCParseCtx --> IsaCB
    ROCParseCtx --> WaveExec
    WaveExec --> InstExec
```

Sources: [tinygrad/renderer/amd/sqtt.py:35-210](), [extra/sqtt/roc.py:40-130](), [tinygrad/viz/serve.py:107-130]()

---

## Profiler Timeline and Memory Tracking

tinygrad profiles kernel execution and memory allocation events at runtime to visualize performance characteristics and resource usage.

### Timeline Binary Format and CLI Inspection

The profiling timeline encodes intervals and events in a compact binary format. The CLI tool in `tinygrad/viz/cli.py` includes `decode_profile()`, which parses this binary layout into a structured dictionary representing kernels, memory events, and frequency samples [tinygrad/viz/cli.py:13-49]().
- Kernel execution intervals are represented by `ProfileRangeEvent`s carrying start time and duration [tinygrad/viz/cli.py:9-36]().
- Memory allocation and free events are recorded with buffer keys and dtype/size metadata [tinygrad/viz/cli.py:45-48]().
- The CLI's `print_step()` facility can show rewrite steps and optionally print associated UOp graphs or diffs, aiding headless debugging [tinygrad/viz/cli.py:87-98]().

The CLI also supports colorized printing of SQTT packet data where available, showing clock cycles, operation types, duration, and delay columns for hardware event timing [tinygrad/viz/cli.py:111-131]().

Sources: [tinygrad/viz/cli.py:13-49](), [tinygrad/viz/cli.py:82-98](), [tinygrad/viz/cli.py:111-131]()

---

## Debugging Support and Unit Tests

The entire visualization, rewrite tracing, and profiling infrastructure is thoroughly tested in `test/null/test_viz.py` and `test/amd/test_sqtt_profiler.py`.
- The `save_viz` context manager sets up a clean state capturing rewrites and profile events with the VIZ flag enabled [test/null/test_viz.py:40-50]().
- `exec_rewrite` is a helper rewrite runner that applies tracked pattern matchers and records every transformation in the rewrite trace [test/null/test_viz.py:17-21]().
- Tests verify the accuracy and completeness of rewrite step naming, location tracking, exception capturing during rewrites, and nested rewrite group handling [test/null/test_viz.py:53-162]().
- Additional tests in the AMD suite validate SQTT profiling data correctness, instruction tracing, and hardware synchronization [test/amd/test_sqtt_profiler.py:15-178]().

Sources: [test/null/test_viz.py:17-162](), [test/amd/test_sqtt_profiler.py:15-178]()

---

# Page: Scheduling and Memory Planning

# Scheduling and Memory Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the tinygrad scheduling and memory planning subsystem. This layer is responsible for transforming a lazy UOp computation graph into an ordered, memory-optimized sequence of executable units. The process involves lowering high-level tensor operations into kernel graphs, dependency analysis, topological sorting, and buffer allocation planning.

- For details on building the execution schedule and dependency tracking, see [Schedule Creation and Kernel Grouping](#4.1).
- For buffer lifetime analysis and allocation strategies, see [Memory Planning and Buffer Management](#4.2).
- For the conversion of tensor-level operations to loop-based kernel graphs, see [Rangeify and Indexing Pipeline](#4.3).

---

## Role in the System

Scheduling is the bridge between the **Lazy UOp Graph** (built by `Tensor` operations) and the **Hardware Execution** layer. When a tensor is realized, the scheduler traverses the computation graph, identifies kernel boundaries, determines a correct execution order respecting data dependencies, and plans memory usage to minimize peak allocation.

### High-level position of the scheduler

```mermaid
graph LR
  subgraph "Frontend (Natural Language Space)"
    T["Tensor / Lazy UOp Graph"]
  end
  subgraph "Scheduling Subsystem (Code Entity Space)"
    R["run_rangeify / IndexingContext\n(tinygrad/schedule/indexing.py)"]
    S["create_schedule / Kahn's Algorithm\n(tinygrad/schedule/__init__.py)"]
    M["memory_plan_rewrite\n(tinygrad/schedule/memory.py)"]
  end
  subgraph "Backend"
    E["Ops.LINEAR / Ops.CALL"]
    J["run_linear / get_runtime\n(tinygrad/engine/realize.py)"]
  end

  T --> R
  R --> S
  S --> M
  M --> E
  E --> J
```

Sources: [tinygrad/schedule/indexing.py:11-21](), [tinygrad/schedule/__init__.py:31-79](), [tinygrad/schedule/memory.py:6-35](), [tinygrad/engine/realize.py:6-7]()

---

## Scheduling Pipeline Overview

The scheduling process transforms a "big sink" UOp representing all output computations into a linear sequence of kernels executable on target hardware. It involves lowering high-level tensor movement operations into loop-based kernel graphs and then ordering the resulting kernels with dependency tracking.

### Scheduling Flow and Code Entities

```mermaid
flowchart TD
  Sink["Ops.SINK (big_sink)"] --> Sched["graph_rewrite\n(pm_generate_realize_map)"]
  Sched --> LG["lower_sink_to_linear\n(tinygrad/schedule/__init__.py)"]
  LG --> RK["run_rangeify\n(tinygrad/schedule/indexing.py)"]
  RK --> CS["create_schedule\n(Kahn's Algorithm)"]
  CS --> Lin["Ops.LINEAR (UOp sequence)"]
  Lin --> MP["memory_plan_rewrite\n(tinygrad/schedule/memory.py)"]
  MP --> Result["Linear Schedule + var_vals"]
```

Sources: [tinygrad/schedule/indexing.py:45-54](), [tinygrad/schedule/__init__.py:31-79](), [tinygrad/schedule/memory.py:10-32]()

---

## Key Components

### 1. Schedule Creation and Topological Sort

The scheduler constructs a kernel dependency graph from the UOp graph by identifying producer-consumer relationships along the graph edges. It uses Kahn's algorithm to perform a topological sort, producing an `Ops.LINEAR` UOp that sequences kernel executions correctly. Kernels are represented as `Ops.CALL` units within this linear schedule.

This ordering ensures data dependencies are respected while enabling kernel fusion and kernel groupings that improve performance.

- For detailed implementation and algorithmic approach, see [Schedule Creation and Kernel Grouping](#4.1).

Sources: [tinygrad/schedule/__init__.py:31-79]()

---

### 2. Memory Planning and Buffer Allocation

After the schedule is fixed, the system carries out buffer lifetime analysis by tracking the first and last kernel usages of each buffer. This information guides physical memory allocation using strategies like TLSF allocators to minimize peak memory usage through buffer reuse and suballocation.

The memory planner also supports features such as local and global address spaces and applies optimizations like the `memory_plan_rewrite` pass.

- For comprehensive explanations and code references, see [Memory Planning and Buffer Management](#4.2).

Sources: [tinygrad/schedule/memory.py:6-35]()

---

### 3. Rangeify and Indexing

Before scheduling, the graph is transformed with `run_rangeify` to decompose high-level tensor operations (e.g., `Ops.RESHAPE`, `Ops.PAD`, `Ops.PERMUTE`) into a loop-based kernel graph. This pass introduces explicit `Ops.RANGE` UOps that represent loop iteration spaces and indexing logic via `Ops.INDEX`.

The `IndexingContext` tracks range indices and their association with UOps, enabling consistent index calculation and buffer accesses within kernels.

This transformation is critical for efficient kernel code generation and enabling downstream optimizations.

- For an in-depth walkthrough, see [Rangeify and Indexing Pipeline](#4.3).

Sources: [tinygrad/schedule/rangeify.py:18-154](), [tinygrad/schedule/indexing.py:10-100]()

---

## Execution Units and Buffers

The final output of the scheduler is an `Ops.LINEAR` UOp containing an ordered collection of kernel calls and possibly data transfer instructions. These units are passed to the backend for compilation and execution.

| Code Entity | Description |
| :--- | :--- |
| `Ops.LINEAR` | A linear sequence UOp node containing connected kernel calls or operations to execute in order. |
| `Ops.CALL` | Represents a single kernel invocation, including its computation and side effects. |
| `Buffer` | An object representing a physical memory allocation backing UOps marked as `Ops.BUFFER`. |
| `ParamArg` | Argument metadata holding buffer slot, dtype, and associated buffer. |
| `IndexingContext` | Holds state for range and buffer indexing during the rangeify pass. |

### Multi-Device and Sharding

For multi-device execution, tinygrad uses specialized UOps such as `Ops.MSELECT` and `Ops.MSTACK` to manage sharding of data and parallel execution across devices. The `multi_pm` pattern matcher rewrites and coordinates these multi-device operations, enabling distributed buffer management and kernel dispatch.

This supports scaling across GPUs and accelerators with synchronized scheduling and memory planning.

Sources: [tinygrad/schedule/multi.py:3-104]()

---

## Schedule Caching and JIT Integration

To improve performance, tinygrad caches the generated linear schedule on JIT compilation. Repeated executions of the same compiled function reuse this cached schedule, updating variable bindings and buffer pointers as needed.

This avoids repeated dependency analysis and graph rewriting overhead, facilitating efficient runtime execution with accelerated backends.

Sources: [tinygrad/schedule/__init__.py:121-130](), [tinygrad/function.py:45-98]()

---

# Summary Diagram: From Natural Language to Code Entities

This diagram bridges the conceptual user-level tensor operations to the code entities involved in scheduling and memory planning.

```mermaid
graph TD
  subgraph "Tensor / User Ops (Natural Language Space)"
    T["Tensor operations\n(e.g. matmul, pad, reduce)"]
  end
  subgraph "UOp Graph & Scheduling Subsystem (Code Entity Space)"
    R["run_rangeify / IndexingContext\n(tinygrad/schedule/indexing.py)"]
    S["create_schedule / Kahn's Algorithm\n(tinygrad/schedule/__init__.py)"]
    M["memory_plan_rewrite\n(tinygrad/schedule/memory.py)"]
  end
  subgraph "Kernel Invocation and Execution"
    L["Ops.LINEAR (Linear Schedule)"]
    C["Ops.CALL (Kernel Calls)"]
    B["Buffer objects\n(tinygrad/uop/ops.py)"]
  end

  T --> R
  R --> S
  S --> M
  M --> L
  L --> C
  C --> B
```

Sources: [tinygrad/schedule/indexing.py:11-21](), [tinygrad/schedule/__init__.py:31-79](), [tinygrad/schedule/memory.py:6-35]()

---

# Summary Diagram: Scheduling and Memory Planning Code Entities

This diagram outlines the core code entities comprising the scheduling and memory planning subsystem and their relationships.

```mermaid
classDiagram
  class UOp {
    <<UOp>>
    +op: Ops
    +dtype: DType
    +src: tuple[UOp]
    +arg: Any
  }

  class IndexingContext {
    +realize_map: dict
    +range_map: dict
    +new_range()
  }

  class ParamArg {
    +slot: int
    +dtype: DType
    +buffer: Buffer
  }

  class Buffer {
    +device: str
    +size: int
  }

  UOp "1" -- "1" ParamArg : arg
  ParamArg "1" -- "0..1" Buffer : references
  UOp "Ops.LINEAR" o-- "n" UOp : contains Ops.CALL
  IndexingContext ..> UOp : manages ranges for
```

Sources: [tinygrad/uop/ops.py:24-52](), [tinygrad/schedule/indexing.py:11-21]()

---

For more detailed explanations and code examples, explore the child pages:

- [Schedule Creation and Kernel Grouping](#4.1)
- [Memory Planning and Buffer Management](#4.2)
- [Rangeify and Indexing Pipeline](#4.3)

---

# Page: Schedule Creation and Kernel Grouping

# Schedule Creation and Kernel Grouping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [test/external/external_benchmark_schedule.py](test/external/external_benchmark_schedule.py)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)

</details>



This page documents the mechanisms in tinygrad that transform a Unified Operation (`UOp`) graph representing tensor computations into an executable schedule. It details dependency tracking, kernel grouping, topological sorting, and schedule caching fundamental to building a linear execution plan that respects data dependencies and device constraints.

---

## Purpose and Scope

Schedule creation builds an ordered execution plan from the `UOp` graph, ensuring correctness and efficiency. Key goals include:

- Constructing dependency graphs between kernels.
- Grouping kernels where possible for fusion and multi-output support.
- Employing topological sorting (Kahn's algorithm) to produce a valid linear schedule (`Ops.LINEAR`).
- Managing implicit inputs and invalid outputs in function abstractions.
- Leveraging in-memory and disk caches (`schedule_cache`) to reuse schedules for repeated computations.
- Providing an interface between the Tensor-level graph and compiled kernel execution.

This page covers the core functioning of:

- `create_schedule` (performs dependency analysis and topological sorting).
- `get_kernel_graph` (constructs kernel dependency graphs from rangeified graphs).
- `lower_sink_to_linear` and the schedule cache mechanism.
- Function wrapping and implicit buffer capture (`tinygrad/function.py`).
- Multi-device scheduling and multi-output rewrites (`tinygrad/schedule/multi.py`).

These topics primarily involve the files:

- `tinygrad/schedule/__init__.py` [tinygrad/schedule/__init__.py:1-296]()
- `tinygrad/schedule/prepare.py` [tinygrad/schedule/prepare.py:1-264]()
- `tinygrad/schedule/rangeify.py` [tinygrad/schedule/rangeify.py:1-97]()
- `tinygrad/schedule/multi.py` [tinygrad/schedule/multi.py:1-303]()
- `tinygrad/function.py` [tinygrad/function.py:1-113]()

---

## Data Flow Overview: From Tensor Graph to Linear Schedule

The transformation stages and key code entities are illustrated below, mapping natural language concepts to code implementations.

```mermaid
graph TD
  T["Tensor Graph (Ops.SINK)"]
  LSL["lower_sink_to_linear\n(tinygrad/schedule/__init__.py)"]
  SC["schedule_cache\n(tinygrad/schedule/__init__.py)"]
  PR["prepare_rangeify\n(tinygrad/schedule/prepare.py)"]
  GK["get_kernel_graph\n(tinygrad/schedule/rangeify.py)"]
  CS["create_schedule\n(tinygrad/schedule/__init__.py)"]
  RLC["resolve_linear_call\n(tinygrad/schedule/__init__.py)"]
  LIN["Ops.LINEAR (Final UOp)"]

  T --> LSL["Check/Update Schedule Cache"]
  LSL --> SC["schedule_cache lookup"]
  LSL --> PR["Prepare and Rangeify pipeline"]
  PR --> GK["get_kernel_graph"]
  GK --> CS["create_schedule"]
  CS --> RLC["resolve_linear_call"]
  RLC --> LIN
```

**Figure**: High-level `UOp` graph to final linear schedule transformation.

Sources:  
[tinygrad/schedule/__init__.py:31-117]()  
[tinygrad/schedule/prepare.py:1-40]()  
[tinygrad/schedule/rangeify.py:1-80]()  

---

## Schedule Cache

To optimize repeated schedule creation for the same kernel graph and symbolic variable bindings, tinygrad maintains a global schedule cache:

- `schedule_cache` is a dictionary keyed by the sink UOp's `key` (unique hash) [tinygrad/schedule/__init__.py:119]().
- `lower_sink_to_linear` checks `schedule_cache` and optionally `diskcache_get` when `SCACHE >= 2` [tinygrad/schedule/__init__.py:121-128]().
- Cached schedules bypass graph rewriting, rangeification, and topological sorting, returning an `Ops.LINEAR` UOp directly.

```python
schedule_cache: dict[bytes, UOp] = {}
```

Sources:  
[tinygrad/schedule/__init__.py:119-129]()

---

## Function Abstractions and Implicit Inputs

The `@function` decorator in `tinygrad/function.py` wraps tensor kernel computations and manages inputs and outputs as `UOp` graphs.

- Implicit inputs (buffers outside explicit parameters) are identified and captured via `pm_ctx` [tinygrad/function.py:19-25]().
- `invalid_outputs` detects write-only scratch buffers containing invalid data so they are not treated as inputs [tinygrad/function.py:27-31]().
- `renumber_invalid_outputs` renumbers these scratch allocations [tinygrad/function.py:33-36]().
- The function returns a `CALL` UOp with its inputs and outputs.

```python
def invalid_outputs(uret:UOp) -> set[UOp]:
  return {u.src[0].buf_uop for u in uret.backward_slice_with_self
          if u.op is Ops.STORE and u.src[1].base.is_invalid and not u.src[0].buf_uop.is_realized}
```

Sources:  
[tinygrad/function.py:9-37]()  

---

## Kernel Graph Construction and Dependency Tracking (`get_kernel_graph`)

`tinygrad/schedule/rangeify.py` features `get_kernel_graph`, which builds a structured representation of kernels with associated dependencies:

- Analyzes `Ops.SINK` nodes and identifies kernels (`Ops.CALL`) that produce them.
- Tracks buffer states via `Ops.AFTER` UOps that delineate data dependencies.
- Supports grouping kernels per device and handling multi-output kernels.

Sources:  
[tinygrad/schedule/rangeify.py:1-80]()  
[tinygrad/schedule/__init__.py:31-79]()

---

## Topological Sorting and Schedule Creation (`create_schedule`)

The core of scheduling is implemented in `create_schedule` (defined in `tinygrad/schedule/__init__.py`) [tinygrad/schedule/__init__.py:31-79]():

- **Dependency graph construction**: Builds `children` (consumers) and `in_degree` (number of unsatisfied dependencies) dictionaries keyed by kernel UOps.
- **Read-after-write (RAW) and Write-after-read (WAR) dependencies**: Ensured by tracking reads and writes on buffer states (`_states`, `_unwrap_src`).
- **Queue-based traversal**: Implements Kahn's algorithm using a `deque` queue initialized with zero-dependency kernels [tinygrad/schedule/__init__.py:67-78]().
- **Cycle detection**: If any kernel remains with unsatisfied dependencies, a `RuntimeError` is raised [tinygrad/schedule/__init__.py:78]().

```mermaid
graph TD
    CS["create_schedule\n(tinygrad/schedule/__init__.py)"] --> ID["Calculate in_degree and children dictionaries"]
    ID --> Q["Initialize deque queue with zero-in-degree rk"]
    Q --> POP["Pop left rk from queue"]
    POP --> APP["Append linearized CALL to linearized list"]
    APP --> DEC["Decrement in-degree for dependent children"]
    DEC --> CHK{"in_degree[x] == 0?"}
    CHK -->|Yes| ENQ["queue.append(x)"]
    CHK -->|No| POP
    ENQ --> POP
    POP -->|Queue Empty| LIN["Return UOp(Ops.LINEAR, src=tuple(linearized))"]
```

**Figure**: Kahn's algorithm implementation inside `create_schedule` using code entities from `tinygrad/schedule/__init__.py`.

Sources:  
[tinygrad/schedule/__init__.py:31-80]()  

---

## Final Linear Schedule Resolution — `resolve_linear_call`

After topological sorting, `resolve_linear_call` and `pm_post_sched_cache` resolve positional parameters and allocate fresh buffers for `Ops.ALLOC` nodes [tinygrad/schedule/__init__.py:89-117]():

- `create_new_buffer` binds `Ops.ALLOC` nodes to fresh hardware buffers on the appropriate device [tinygrad/schedule/__init__.py:89-91]().
- Nested `LINEAR` calls are unrolled as lexical scopes, shadowing positional parameters appropriately [tinygrad/schedule/__init__.py:100-112]().

Sources:  
[tinygrad/schedule/__init__.py:81-117]()

---

## Handling Multi-Output Kernels and Multi-Device Scheduling

Tinygrad supports user-defined multi-output kernels and multi-device sharding:

- Multi-output kernels produce a `GroupOp` containing multiple `Ops.STORE` UOps.
- Multi-device execution leverages `Ops.MSTACK` and `Ops.MSELECT` to represent sharded buffers and selective device data.
- In `tinygrad/schedule/multi.py`, `replace_allreduce` and `multi_pm` rewrite multi-device operations (e.g., moving `SHRINK` before `MSTACK`, folding broadcast copies, and handling `ALLREDUCE`) [tinygrad/schedule/multi.py:29-51]().

```mermaid
graph TD
    MP["multi_pm / replace_allreduce\n(tinygrad/schedule/multi.py)"] --> LBC["lower_broadcast_copy\n(tinygrad/schedule/multi.py)"]
    MP --> MSEL["MSELECT / MSTACK rewrite rules"]
    MP --> SHR["mstack_early_shrink\n(tinygrad/schedule/multi.py)"]
    MP --> AR["handle_allreduce\n(tinygrad/schedule/allreduce.py)"]
```

Sources:  
[tinygrad/schedule/multi.py:1-51]()  
[tinygrad/schedule/allreduce.py:1-30]()  

---

## Summary Table: Key Components in Scheduling and Kernel Grouping

| Name | Location | Role |
|-------|----------|------|
| `create_schedule` | `tinygrad/schedule/__init__.py` | Builds dependency graph and applies topological sort to order kernels. |
| `resolve_linear_call` | `tinygrad/schedule/__init__.py` | Resolves parameters to buffers and processes nested linear scopes. |
| `schedule_cache` | `tinygrad/schedule/__init__.py` | Global cache to avoid redoing schedule creation for identical inputs. |
| `get_kernel_graph` | `tinygrad/schedule/rangeify.py` | Constructs kernel dependency graph from rangeified UOp graph. |
| `replace_allreduce` | `tinygrad/schedule/multi.py` | Pattern matcher for multi-device broadcasts, mselect/mstack, and allreduce. |
| `pm_ctx` | `tinygrad/function.py` | Pattern matcher for identifying implicit kernel inputs in function bodies. |

Sources:  
[tinygrad/schedule/__init__.py:31-129]()  
[tinygrad/schedule/rangeify.py:1-97]()  
[tinygrad/schedule/multi.py:29-51]()  
[tinygrad/function.py:18-25]()  

---

# References

- `tinygrad/schedule/__init__.py`: Schedule creation, topological sort, and cache management [tinygrad/schedule/__init__.py:1-296]()
- `tinygrad/schedule/prepare.py`: Preparation passes and movement op handling [tinygrad/schedule/prepare.py:1-264]()
- `tinygrad/schedule/rangeify.py`: Kernel graph construction and kernel grouping [tinygrad/schedule/rangeify.py:1-97]()
- `tinygrad/schedule/multi.py`: Multi-device kernel rewrites and grouping optimizations [tinygrad/schedule/multi.py:1-303]()
- `tinygrad/function.py`: Handling implicit inputs, invalid outputs, and function wrapping [tinygrad/function.py:1-113]()

---

# Page: Memory Planning and Buffer Management

# Memory Planning and Buffer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/amdpci/am_smi.py](extra/amdpci/am_smi.py)
- [extra/amdpci/setup_python_cap.sh](extra/amdpci/setup_python_cap.sh)
- [extra/hcqfuzz/.gitignore](extra/hcqfuzz/.gitignore)
- [extra/hcqfuzz/fuzzer.py](extra/hcqfuzz/fuzzer.py)
- [extra/hcqfuzz/readme](extra/hcqfuzz/readme)
- [extra/hcqfuzz/spec.py](extra/hcqfuzz/spec.py)
- [extra/hcqfuzz/tests/allocator.py](extra/hcqfuzz/tests/allocator.py)
- [extra/hcqfuzz/tests/allreduce.py](extra/hcqfuzz/tests/allreduce.py)
- [extra/hcqfuzz/tests/hcq.py](extra/hcqfuzz/tests/hcq.py)
- [extra/hcqfuzz/tests/resnet.py](extra/hcqfuzz/tests/resnet.py)
- [extra/hcqfuzz/tools.py](extra/hcqfuzz/tools.py)
- [test/external/external_fuzz_ampt.py](test/external/external_fuzz_ampt.py)
- [test/external/external_fuzz_hcq_signals.py](test/external/external_fuzz_hcq_signals.py)
- [test/external/external_fuzz_tlsf.py](test/external/external_fuzz_tlsf.py)
- [test/external/external_test_am.py](test/external/external_test_am.py)
- [test/external/external_test_tlsf.py](test/external/external_test_tlsf.py)
- [tinygrad/runtime/autogen/am/__init__.py](tinygrad/runtime/autogen/am/__init__.py)
- [tinygrad/runtime/autogen/am/fw.py](tinygrad/runtime/autogen/am/fw.py)
- [tinygrad/runtime/autogen/am/pmc.py](tinygrad/runtime/autogen/am/pmc.py)
- [tinygrad/runtime/autogen/am/regs.py](tinygrad/runtime/autogen/am/regs.py)
- [tinygrad/runtime/support/am/amdev.py](tinygrad/runtime/support/am/amdev.py)
- [tinygrad/runtime/support/am/ip.py](tinygrad/runtime/support/am/ip.py)
- [tinygrad/runtime/support/amd.py](tinygrad/runtime/support/amd.py)
- [tinygrad/runtime/support/memory.py](tinygrad/runtime/support/memory.py)

</details>



This page provides an in-depth technical overview of memory allocation strategies in tinygrad, focusing on buffer lifetime analysis, suballocation methods, and memory planning optimizations. It explains the use of the TLSF allocator for dynamic buffer packing, the management of buffers within execution schedules, and the `memory_plan_rewrite` optimization that transforms UOp graphs to reduce memory footprint. This content primarily covers the implementation details in `tinygrad/schedule/memory.py` and `tinygrad/runtime/support/memory.py`.

---

## Purpose and Scope

Memory planning and buffer management are critical to tinygrad's efficient execution and resource utilization across heterogeneous devices. During JIT compilation and execution scheduling, buffers representing intermediate tensor storage must be allocated with minimal fragmentation and overhead. This page details:

- Analysis of buffer lifetimes within scheduled operations.
- The TLSF (Two-Level Segregated Fit) allocator implementation for suballocation.
- The process of transforming linear UOp schedules into memory-optimized versions.
- How these mechanisms enable memory reuse without sacrificing correctness.

Sources: [tinygrad/schedule/memory.py:1-61](), [tinygrad/runtime/support/memory.py:23-108]()

---

## 1. Buffer Lifetime Analysis and Collection

Memory planning starts by analyzing a linearized execution schedule composed of UOp nodes (typically from `Ops.LINEAR`). From this schedule, all internal buffers eligible for planning are collected and their lifetimes are computed.

### Key Concepts

- **Internal buffers**: Buffers allocated within the computation graph and not marked as held externally.
- **Lifetime interval**: Defined by the first and last use index of a buffer in the schedule.
- **Exclusions**: Buffers marked as held (pinned) or residing on devices like DISK, OpenCL, or WEBGPU are excluded from planning because of device constraints or external management.

### Implementation Highlights

- The helper function `_collect_bufs(u: UOp)` recursively traverses a UOp DAG starting from the schedule to extract buffers (`Ops.BUFFER`) and buffers under multi-select (`Ops.MSELECT`) or multi-stack (`Ops.MSTACK`) UOps [tinygrad/schedule/memory.py:7-10]().

- In `memory_plan_rewrite`, the lifetime of each eligible buffer is computed by locating its first and last appearances across schedule steps [tinygrad/schedule/memory.py:24-34]().

- Buffers involved in copy operations (`Ops.STORE`) are tracked to distinguish copy buffers from compute buffers for correct lane assignment.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        LS["Linear Execution Schedule"] --> COL["Collect Eligible Buffers"]
        COL --> LT["Compute Lifetime Intervals"]
    end

    subgraph "Code Entity Space"
        LS_UOP["UOp (Ops.LINEAR)"] --> COLL_FUNC["_collect_bufs(u: UOp)"]
        COLL_FUNC --> BUF_COL["Collected Buffers (UOp:BUFFER)"]
        BUF_COL --> PLAN_FUNC["memory_plan_rewrite(...)"]
    end

    LS --> LS_UOP
    COL --> COLL_FUNC
    LT --> PLAN_FUNC
```
*Figure 1: Bridging natural language buffer collection concepts to code entities in tinygrad/schedule/memory.py.*

Sources: [tinygrad/schedule/memory.py:7-34]()

---

## 2. TLSF Allocator: Suballocation Strategy

Tinygrad uses a Two-Level Segregated Fit (TLSF) allocator to efficiently suballocate memory within larger contiguous arenas. This allocator supports fast, approximately O(1) allocation and deallocation for blocks of varying sizes, thus enabling dynamic and compact memory usage in GPU and CPU buffers.

### TLSF Algorithm Overview

- Utilizes a two-level bitmap indexing scheme: 
  - The **first level (FL)** identifies a size class.
  - The **second level (SL)** divides each size class into smaller sub-classes.

- On allocation, the allocator selects the smallest sufficiently large free block by quickly navigating these bitmaps.

- On deallocation, it merges adjacent free blocks to reduce fragmentation.

### Implementation Details (`tinygrad/runtime/support/memory.py`)

- The `TLSFAllocator` class manages allocation regions, blocks, and metadata, maintaining free lists per size class [tinygrad/runtime/support/memory.py:33-108](). 

- It supports methods:
  - `alloc(req_size: int, align: int) -> int`: Allocates a block of requested size aligned to block size [tinygrad/runtime/support/memory.py:62-90]().
  - `free(start: int)`: Frees a previously allocated block at the given address [tinygrad/runtime/support/memory.py:92-107]().

- The allocator is initialized with a total memory size and a block size (minimum allocation unit) [tinygrad/runtime/support/memory.py:33-40]().

- `TLSFAllocator` is leveraged in memory planning for per-device arenas (`memory_plan_rewrite`) and hardware runtimes managing device-specific memory allocations [tinygrad/schedule/memory.py:40-52](), [tinygrad/runtime/support/memory.py:23-31]().

```mermaid
classDiagram
  class TLSFAllocator {
    +int size
    +int base
    +int block_size
    +int l2_cnt
    +list storage
    +list lv1_entries
    +dict blocks
    +lv(size: int) tuple
    +_set_free(start: int, size: int, free: bool)
    +_split_block(start: int, size: int, new_size: int)
    +alloc(req_size: int, align: int) int
    +free(start: int)
  }
```
*Figure 2: TLSFAllocator class definition in tinygrad/runtime/support/memory.py.*

Sources: [tinygrad/runtime/support/memory.py:23-108]()

---

## 3. Memory Planning Rewrite (`memory_plan_rewrite`)

The `memory_plan_rewrite` function is the core memory planner that takes a linearized computation schedule and rewrites it to reuse memory buffers efficiently by packing them into shared arenas using the TLSF allocator.

### High-Level Workflow

1. **Initial Setup**  
   If memory planning is disabled (`NO_MEMORY_PLANNER` flag), the linear schedule is returned as is.

2. **Collect Buffers and Lifetimes**  
   - Buffers eligible for planning are collected from each schedule step.
   - First and last appearances are recorded.
   - Copy buffers (`STORE` buffers) are separately tracked.

3. **Lane Assignment**  
   Buffers are divided into two "lanes":
   - Copy buffers (usually temporary buffers holding copied data).
   - Compute buffers.
   
   This separation avoids introducing complex interdependencies in scheduling.

4. **Event Timeline Creation**  
   Construct a list of open (alloc) and close (free) events sorted by time, including hold times for copy buffers to delay freeing.

5. **TLSF Allocation Simulation**  
   For each lane/device combo, a separate `TLSFAllocator` is created with sufficient arena size (roughly twice total buffer size, rounded up).

6. **Allocation/Deallocation Loop**  
   The events are processed in chronological order:
   - On opening event, allocate memory for the buffer via TLSF.
   - On closing event, free the allocated space.
   - Track peak utilized memory to set arena size.

7. **Arena and Suballocation Buffer Creation**  
   For each lane, allocate one large arena buffer (`Ops.BUFFER`) with the computed peak size.

8. **Rewrite Buffers to Arena Slices**  
   Replace every buffer reference with a slice into the arena buffer covering the allocated offset and size, also bitcasting to the original dtype.

9. **Return Updated Schedule**  
   The entire schedule is rewritten with these substitutions transparently.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        IN["Input Schedule"] --> SIM["Simulate Allocations"]
        SIM --> ARENA_CREATION["Create Arenas"]
        ARENA_CREATION --> REWRITE_BUFS["Rewrite Buffer Slices"]
    end

    subgraph "Code Entity Space"
        SCHED["memory_plan_rewrite(linear: UOp)"] --> ALLOC["TLSFAllocator.alloc()"]
        ALLOC --> BUF_OPS["Ops.BUFFER"]
        BUF_OPS --> SUBVIEW_OPS["Ops.SHRINK / Ops.BITCAST"]
    end

    IN --> SCHED
    SIM --> ALLOC
    ARENA_CREATION --> BUF_OPS
    REWRITE_BUFS --> SUBVIEW_OPS
```
*Figure 3: Mapping high-level memory planning phases to underlying code components.*

Sources: [tinygrad/schedule/memory.py:20-61](), [tinygrad/runtime/support/memory.py:62-90]()

---

## 4. Buffer Suballocation and Subviews

The planner's rewriting creates **arena buffers** and replaces individual small buffer allocations with **subviews** (slices) inside the arena, retaining semantic equivalence while achieving buffer reuse.

- **Arena Buffers**: Large `BUFFER` UOps representing contiguous memory spanning the peak usage of buffer lifetimes.

- **Suballocation Slices**: Implemented as `SHRINK` (vector slice) and `BITCAST` UOps that map buffer usage to a view into the arena at an offset, preserving the original data type.

- This pattern supports overlapping lifetimes being allocated distinct offsets and non-overlapping lifetimes sharing the same memory region.

```mermaid
graph TD
  Suballoc["Buffer Suballocation"] --> ArenaBuf["Arena BUFFER UOp"]
  ArenaBuf --> Slice["SHRINK/BITCAST Subview"]
  Slice --> User["Original Buffer Usage replaced by Slice"]
```

Sources: [tinygrad/schedule/memory.py:55-61]()

---

## 5. Data Flow and Key Functions

### `memory_plan_rewrite(linear: UOp, held_bufs: set[UOp]|None = None) -> UOp`

- Accepts a linear schedule of kernel calls (`Ops.LINEAR`), analyzes buffer lifetimes, performs TLSF-based allocation simulation, and rewrites the schedule with suballocated buffer slices [tinygrad/schedule/memory.py:20-61]().

- Excludes buffers in `held_bufs` to avoid planning pinned or external buffers.

- Returns a new linear schedule with arena buffer substitution.

### Supporting Functions in `tinygrad/schedule/memory.py`:

- `_collect_bufs(u: UOp) -> list[UOp]`: Recursively collects internal buffer UOps from UOp graphs [tinygrad/schedule/memory.py:7-10]().

- `_can_plan(buffer: UOp, held_bufs: set[UOp]) -> bool`: Checks if a buffer is eligible for planning (device constraints and not pinned) [tinygrad/schedule/memory.py:12-18]().

Sources: [tinygrad/schedule/memory.py:7-61]()

---

## 6. Testing Buffer Management: `test/null/test_memory_planner.py`

The `test_memory_planner.py` module extensively tests buffer lifetime analysis, buffer offset handling, pinned buffer exclusion, and correct arena assignment. It constructs synthetic UOp buffer graphs and applies `memory_plan_rewrite` to verify:

- Buffers with non-overlapping lifetimes are allocated shared arenas.
- Pinned buffers are excluded from planning.
- Copy buffers are separated onto different allocation lanes.
- No overlapping memory regions for live buffers.
- Offset and base buffer suballocation is handled correctly.

This test code utilizes helper functions to create buffers with parameters like base buffer, offset, and pinning, then verifies absence of memory overlap dynamically [test/null/test_memory_planner.py:6-201]().

Sources: [test/null/test_memory_planner.py:6-201]()

---

## 7. Integration with JIT Compilation

- The memory planner is invoked inside the JIT compilation lowering pipeline (`jit_lower`) to optimize memory layout before final code generation [tinygrad/engine/jit.py:66-76]().

- The planner interacts with the dependency schedules and linear graphs to minimize physical allocations transparently.

- Held buffers passed into the planner represent persistent buffers excluded from memory reuse.

Sources: [tinygrad/engine/jit.py:66-76](), [tinygrad/schedule/memory.py:20-61]()

---

## 8. Summary Diagram: Memory Management and Buffer Planning in tinygrad

```mermaid
graph TD
  subgraph "Scheduling & Compilation"
    JIT_LOWER["jit_lower (engine/jit.py)"]
    MEMPLAN["memory_plan_rewrite (schedule/memory.py)"]
    LINEAR["Ops.LINEAR UOp Schedule"]
  end

  subgraph "Buffer Management"
    BUFFER["Buffer UOp (Ops.BUFFER)"]
    ARENA["Arena Buffer UOps"]
    SUBVIEW["SHRINK/BITCAST Slice SubViews"]
  end

  subgraph "Allocator"
    TLSF["TLSFAllocator\n(runtime/support/memory.py)"]
  end

  LINEAR --> JIT_LOWER --> MEMPLAN
  MEMPLAN --> TLSF
  MEMPLAN --> ARENA
  BUFFER --> SUBVIEW
  SUBVIEW --> ARENA
```
*Figure 4: End-to-end flow of memory planning and buffer suballocation.*

Sources:  
- [tinygrad/engine/jit.py:66-76]()  
- [tinygrad/schedule/memory.py:20-61]()  
- [tinygrad/runtime/support/memory.py:23-108]()  
- [test/null/test_memory_planner.py:6-201]()

---

## Summary

The memory planning and buffer management subsystem in tinygrad implements an efficient, dynamic suballocation strategy based on buffer lifetime analysis and TLSF arenas. By rewriting kernel execution schedules to replace ephemeral buffers with slices into shared arenas, tinygrad minimizes memory consumption and fragmentation across devices. The tight integration with JIT compilation ensures that these optimizations occur transparently, enabling scalable and memory-efficient tensor computation.

Sources: [tinygrad/schedule/memory.py:1-61](), [tinygrad/runtime/support/memory.py:23-108]()

---

## References

- `tinygrad/schedule/memory.py` — memory_plan_rewrite and buffer lifetime analysis  
- `tinygrad/runtime/support/memory.py` — TLSFAllocator implementation  
- `test/null/test_memory_planner.py` — tests for memory plan correctness and buffer reuse  
- `tinygrad/engine/jit.py` — JIT lowering and memory plan invocation

---

# Page: Rangeify and Indexing Pipeline

# Rangeify and Indexing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



## Purpose and Scope

The **Rangeify and Indexing pipeline** in tinygrad is the primary lowering phase converting high-level Tensor-level operations, represented as *Unified Operations* (`UOp`), into explicit loop-based kernel graphs. This pipeline bridges the tensor abstraction and hardware kernel generation by transforming symbolic shapes and tensor operations into explicit iteration domains (`Ops.RANGE`) and pointer arithmetic/indexing operations (`Ops.INDEX`).

The pipeline is primarily implemented in two modules:
- `tinygrad/schedule/rangeify.py`: responsible for cleanup, folding, and removal of redundant buffers during rangeify lowering.
- `tinygrad/schedule/indexing.py`: implements the `IndexingContext`, the core state and logic for range creation, bufferization, and indexing.

The entry point coordinating the pipeline is implemented via `run_rangeify()` and associated pattern matchers defined in `schedule/indexing.py` and `schedule/rangeify.py`.

Sources: [tinygrad/uop/__init__.py:70-98](), [tinygrad/uop/ops.py:17-23](), [tinygrad/schedule/indexing.py:10-22](), [tinygrad/schedule/rangeify.py:1-154]()

---

## Pipeline Overview and Data Flow

This pipeline lowers a high-level tensor graph represented by UOps down to a kernel graph with explicit loop ranges and buffer access. It successively applies:

1. **Range creation:** Loop domains are created using `Ops.RANGE` nodes tagged with an `AxisType` describing the nature of the iteration (e.g. `LOOP`, `UPCAST`).
2. **Indexing:** Tensor coordinates are converted into explicit pointer arithmetic via `Ops.INDEX` nodes referencing buffers and range indices.
3. **Bufferization:** Abstract tensor values are materialized into buffers via `Ops.STAGE` wrapped with `BufferizeOpts` options, inserting stages where needed.
4. **Cleanup and Removal:** The pipeline uses cost-based heuristics to remove unnecessary intermediate bufferizations and folds constant buffers.

### Diagram: High-Level Lowering Flow from Tensor to Kernel Graph

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    User["User calls .realize() or model execution"]
    Schedule["Scheduler creates topological execution schedule"]
    KernelGraph["Kernel graph: ops with explicit loops and buffers"]
    Linearize["Linearize UOp graph and generate code"]
  end

  subgraph "Code_Entity_Space"
    TensorRealize["Tensor.realize()"]
    CreateSchedule["create_schedule(sink)"]
    RunRangeify["run_rangeify(scheduled_UOp_graph)"]
    IndexCtx["IndexingContext"]
    KernelUOp["Kernel Graph (UOp with Ops.RANGE, Ops.INDEX, Ops.STAGE)"]
    LinearizeFn["linearize(kernel_graph)"]
  end

  User --> TensorRealize
  TensorRealize --> CreateSchedule
  CreateSchedule --> RunRangeify
  RunRangeify --> IndexCtx
  RunRangeify --> KernelUOp
  KernelUOp --> LinearizeFn
```

Sources: [tinygrad/schedule/indexing.py:10-22](), [tinygrad/codegen/__init__.py:26-26](), [tinygrad/schedule/rangeify.py:1-12]()

---

## Key Classes and Data Structures

### `IndexingContext`

Defined in `tinygrad/schedule/indexing.py` as a dataclass storing the state needed during indexing and rangeify lowering [tinygrad/schedule/indexing.py:10-22]():

- **`realize_map`**: Maps `UOp` nodes to either `None` (immediate realization requested) or to a list of integer indices reflecting iteration domain realization. It records which UOps need to be realized into buffers (materialized).
- **`non_removable`**: Marks UOps as non-removable to prevent erroneous optimization passes from removing critical buffers [tinygrad/schedule/indexing.py:13-13]().
- **`range_map`**: Maps every UOp to a tuple `(open_ranges, closed_ranges)` where each is a tuple of `Ops.RANGE` UOps defining loop boundaries [tinygrad/schedule/indexing.py:14-14]().
- **`range_idx`**: An iterator used to generate unique axis IDs for newly created `Ops.RANGE` nodes [tinygrad/schedule/indexing.py:17-17]().
- **`new_range(s: sint)`**: Factory method creating an `Ops.RANGE` UOp for symbolic size `s`. When `s == 1`, returns a constant 0 to represent trivial iteration; otherwise creates a new `Ops.RANGE` tagged with a new axis ID [tinygrad/schedule/indexing.py:18-21]().

### `BufferizeOpts`

A frozen dataclass used during bufferization in indexing that encapsulates buffer memory options [tinygrad/schedule/indexing.py:54-59]():

- **`device`**: Device identifier or a tuple of device strings [tinygrad/schedule/indexing.py:56-56]().
- **`addrspace`**: Address space of the buffer (e.g., `GLOBAL`, `LOCAL`) [tinygrad/schedule/indexing.py:57-57]().
- **`removable`**: A flag indicating if this buffer can be removed by optimization passes [tinygrad/schedule/indexing.py:58-58]().

Sources: [tinygrad/schedule/indexing.py:10-22](), [tinygrad/schedule/indexing.py:54-59]()

---

## Detailed Transformations and Processing

### 1. Realization Decisions

The pipeline first decides which UOps in the graph should be *realized* into buffers (materialized) by matching patterns in `pm_generate_realize_map` [tinygrad/schedule/indexing.py:43-52]():

- `Ops.STORE` nodes are always realized because they correspond to write operations to memory [tinygrad/schedule/indexing.py:47-47]().
- For `Ops.STORE`, the source is sometimes realized if it appears in hazards such as write-after-read (WAR) dependencies. This prevents data races in compound assignments [tinygrad/schedule/indexing.py:32-34]().
- Calls to custom kernels (`Ops.CALL`) realize their input tensors as well to guarantee correctness [tinygrad/schedule/indexing.py:36-41]().
- Buffers and parameters (`Ops.BUFFER`, `Ops.PARAM`) typically belong to the `ALWAYS_CONTIGUOUS` set; they do not require explicit realization [tinygrad/schedule/indexing.py:24-24]().

### 2. Creation of Loop Domains (`Ops.RANGE`) and Axis Types

Loop domains are made explicit by inserting `Ops.RANGE` operations. Each `Ops.RANGE` holds:
- The `AxisType`: describes the nature of the loop, e.g. `LOOP` (normal loop), `REDUCE` (reduction axis), `UPCAST` (for vectorization), or `DEVICE` (for multi-device execution) [tinygrad/uop/ops.py:17-23]().
- Unique axis IDs used for disambiguation in nested loops.

Below is a representative table of `AxisType`s used in rangeify:

| AxisType    | Description                                |
|-------------|--------------------------------------------|
| `LOOP`      | Standard iteration loop axis               |
| `REDUCE`    | Reduction operation axis                   |
| `UPCAST`    | Vectorization axis for threading/tiling    |
| `DEVICE`    | Device (GPU) batch execution axis          |
| `WEAK`      | Weak or auxiliary axes for optimizations   |

Each symbolic dimension `s` is mapped to either a trivial constant zero if `s == 1` (no iteration), or a new `Ops.RANGE(s, axis_id)` node otherwise [tinygrad/schedule/indexing.py:18-21]().

### 3. Bufferize and Index Generation

For each UOp, the pipeline constructs new sources that are appropriately bufferized and indexed using `create_bufferize_and_index_srcs` [tinygrad/schedule/indexing.py:71-93]():

- Data source UOps (like `PARAM`, `BUFFER`, `ALLOC`, etc.) are wrapped inside an `Ops.STAGE` node that inserts explicit bufferization [tinygrad/schedule/indexing.py:78-91]().
- Indexing into these buffers is done by creating `Ops.INDEX` nodes using the open and closed ranges from `range_map` and applying broadcasting rules [tinygrad/schedule/indexing.py:77-91]().
- If an input is recognized as always contiguous or removable, indexing may be elided or replaced with simpler operations [tinygrad/schedule/indexing.py:24-24]().
- Store nodes wrap their inputs in `Ops.END` nodes once indices are finalized to signify loop/domain termination for correctness [tinygrad/schedule/indexing.py:83-86]().

### 4. Simplification and Removal of Redundant Buffers

The `rangeify.py` module implements optimization rules to remove redundant or noop bufferizations [tinygrad/schedule/rangeify.py:43-97]():

- **`remove_bufferize`** applies a cost-based heuristic to decide if a `STAGE` (bufferize) node can be removed safely, checking if the buffer is only accessed by a small number of sources and not involved in reduces [tinygrad/schedule/rangeify.py:48-97]().
- **`cleanup_dead_axes`** prunes dead or constant axes from buffers that are removable and not involved in important computations to reduce memory strain [tinygrad/schedule/rangeify.py:22-41]().
- These removals preserve correctness while improving memory locality and kernel performance [tinygrad/schedule/rangeify.py:48-97]().
- The `pm_const_buffer_folding` pattern matcher performs constant folding and buffer simplification on deviceless node stacks and `Ops.INDEX` over constants [tinygrad/schedule/rangeify.py:110-124]().

### 5. Special Case Handling of Invalid Data and Pads

To represent masked or invalid tensor regions (e.g., due to padding), `Ops.CONST` nodes with `Invalid` are used [tinygrad/dtype.py]().

- Indexing into an `Ops.AFTER` node with all invalid stores results in a constant `Invalid` output to efficiently mask computations [tinygrad/schedule/rangeify.py:103-120]().
- Padding operations (`Ops.PAD`) are converted to `WHERE` expressions surrounding a validity mask that uses the iteration ranges to select valid data [tinygrad/schedule/indexing.py:98-102]().

Sources: [tinygrad/schedule/indexing.py:24-52](), [tinygrad/schedule/indexing.py:71-102](), [tinygrad/schedule/rangeify.py:22-124](), [tinygrad/uop/ops.py:17-23]()

---

## Major PatternMatchers and Transform Passes

| Name                     | Responsibility                                                        | Location                          |
|--------------------------|---------------------------------------------------------------------|---------------------------------|
| `pm_generate_realize_map` | Discovers which UOps need buffer realization                         | `schedule/indexing.py:43-52`    |
| `pm_apply_rangeify`       | Applies rangeify lowering: converts tensor ops into indexed kernels | `schedule/indexing.py:128-139`  |
| `pm_const_buffer_folding`| Constant folding and buffer-index simplifications                    | `schedule/rangeify.py:110-124`  |
| `pm_remove_bufferize`     | Removes noop or redundant bufferizations based on cost heuristics    | `schedule/rangeify.py:126-133`  |

Sources: [tinygrad/schedule/indexing.py:43-52](), [tinygrad/schedule/indexing.py:128-139](), [tinygrad/schedule/rangeify.py:110-133]()

---

## Pipeline Data Flow Diagram

```mermaid
flowchart TB
  subgraph "Indexing_Pipeline"
    RR["run_rangeify()"] -->|creates| IC["IndexingContext"]
    IC --> Ranges["Insert Ops.RANGE loop domains"]
    Ranges --> Indexing["Insert Ops.INDEX pointer arithmetic"]
    Indexing --> Bufferize["Insert Ops.STAGE buffers BufferizeOpts"]
    Bufferize --> KernelGraph["Kernel Graph with Ops.STORE, Ops.END"]
  end

  subgraph "Rangeify_Optimizations"
    REM["remove_bufferize: Cost-based buffer removal"]
    DEAD["cleanup_dead_axes: Prune dead dimensions"]
    FOLD["pm_const_buffer_folding: Constant and buffer folding"]
  end

  RR --> REM
  REM --> DEAD
  KernelGraph --> FOLD
```

Sources: [tinygrad/schedule/rangeify.py:22-124](), [tinygrad/schedule/indexing.py:10-93]()

---

## Important UOp Types in Rangeify and Indexing

| UOp            | Description                                               | Role in Pipeline                                              |
|----------------|-----------------------------------------------------------|--------------------------------------------------------------|
| `Ops.RANGE`    | Defines explicit loop ranges with axis type and axis ID   | Core loop iteration domain representation                     |
| `Ops.INDEX`    | Converts symbolic tensor indices to buffer offsets        | Enables pointer arithmetic into buffers                       |
| `Ops.STAGE`    | Materializes a computation into a buffer with options     | Marks bufferization boundaries for memory and kernel planning|
| `Ops.STORE`    | Writes buffer data, triggers realization                  | Realization point locking buffers in place                    |
| `Ops.END`      | Marks end of a bounded loop or range                      | Closes iteration domains, manages memory lifetime             |
| `Ops.AFTER`    | Enforces ordering dependency between operations           | Ensures correct scheduling of dependent kernels               |
| `Ops.CONST`    | Represents literal constants or invalid mask values       | Used for masking and trivial axes                             |

Sources: [tinygrad/uop/__init__.py:13-102](), [tinygrad/schedule/indexing.py:71-93]()

---

## Core Functions

### `run_rangeify`

The main driver of indexing and rangeify lowering [tinygrad/schedule/indexing.py:12-22](). It applies a series of transformations including:
- Creating ranges for all symbolic dimensions.
- Inserting indexing operations into the UOp graph.
- Wrapping buffers with `STAGE` ops using bufferization options.
- Applying cleanup transformations and rangeify pattern matchers.

Returns a kernel graph composed of indexed, bufferized UOps ready for final lowering and code generation.

### `create_bufferize_and_index_srcs`

This helper takes an `IndexingContext` and a UOp node and creates a list of new source UOps where data nodes are realized with `Ops.STAGE` buffer nodes when needed, indexed into via `Ops.INDEX` operations using ranges from the context, or passed through untouched if always contiguous or removable [tinygrad/schedule/indexing.py:71-93]().

### `convert_stack_to_where`

Lowers explicit concatenation (via `Ops.STACK`) into conditional selection operations (`Ops.WHERE`) guarded by range indices from `range_map` [tinygrad/schedule/indexing.py:118-124]().

Sources: [tinygrad/schedule/indexing.py:11-22](), [tinygrad/schedule/indexing.py:71-93](), [tinygrad/schedule/indexing.py:118-124]()

---

# Summary

The Rangeify and Indexing pipeline is a crucial stage that transforms high-level tensor semantics with symbolic shapes into concrete kernels characterized by explicit loops and buffered memory accesses. It consumes the scheduled UOp graph, creates iteration domains as `Ops.RANGE` nodes, inserts pointer arithmetic with `Ops.INDEX`, inserts bufferization with `Ops.STAGE`, and prunes unnecessary buffers and axes to prepare the graph for code generation.

Sources: [tinygrad/schedule/indexing.py:10-144](), [tinygrad/schedule/rangeify.py:1-154]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



The compilation pipeline is responsible for transforming high-level `UOp` graphs—produced after scheduling and memory planning—into optimized, device-specific executable code. This process involves a series of rewriting passes, symbolic simplifications, kernel optimizations, lowering, and code generation that culminate in backend-specific source or binary emission.

The core orchestration of this pipeline hinges on progressively lowering scheduled `UOp` graphs to executable device kernels using systematic passes defined across modules like `tinygrad/codegen/__init__.py` [tinygrad/codegen/__init__.py:1-31]() and `tinygrad/uop/ops.py` [tinygrad/uop/ops.py:1-123]().

For background on how `UOp` graphs are constructed, refer to the [UOp Graph System](#3), and for memory and scheduling preparation see [Scheduling and Memory Planning](#4).

---

## Pipeline Overview

The compilation pipeline progresses through ordered phases that lower the scheduled `UOp` graph into hardware-executable code.

Title: "Compilation Pipeline Flow and Code Entities"
```mermaid
flowchart TD
    Sink["Ops.SINK\n(Scheduled UOp Graph)"] --> Opt["Kernel Optimization\n(tinygrad/codegen/opt/postrange.py)"]
    Opt --> Lower["Lowering & Transformation\n(tinygrad/codegen/__init__.py)"]
    Lower --> Linear["Linearization\n(tinygrad/codegen/late/linearizer.py)"]
    Linear --> Render["Code Generation\n(tinygrad/renderer/)"]
    Render --> Compile["Binary Compilation\n(tinygrad/device.py)"]

    Opt -.->|"Search & Heuristics"| BeamSearch["BEAM Search\ntinygrad/codegen/opt/search.py"]
    Opt -.->|"Heuristics"| HandCoded["Hand-Coded Optimizations\napply_opts"]

    Lower --> Expander["Expander\nexpander PatternMatcher"]
    Lower --> Devectorizer["Devectorizer\ndevectorizer2"]
    Lower --> Decomposition["Decomposition\ntinygrad/codegen/decomp/"]
```

- **Input:** The pipeline starts with the scheduled `UOp` graph, represented as an `Ops.SINK` node [tinygrad/uop/__init__.py:34-34]().
- **Kernel Optimization:** Applies loop transformations, tiling, unrolling, and axis grouping using `Scheduler` and `apply_opts` [tinygrad/codegen/opt/postrange.py:17-42]().
- **Lowering:** Converts abstract operations into explicit loops (`expander`), vectorized transformations (`devectorizer`), and arithmetic decompositions [tinygrad/codegen/__init__.py:76-81]().
- **Linearization:** Flattens the graph into a strict instruction list with control flow constructs introduced [tinygrad/codegen/late/linearizer.py]().
- **Code Generation:** Backend-specific `Renderer` subclasses translate linear `UOps` to source code or assembly [tinygrad/renderer/__init__.py:63-87]().
- **Compilation:** Emits executable binaries via compiler drivers [tinygrad/renderer/__init__.py:79-79]().

Sources: [tinygrad/codegen/__init__.py:13-31](), [tinygrad/codegen/opt/postrange.py:17-126](), [tinygrad/renderer/__init__.py:63-87]()

---

## Phase 1: Symbolic Simplification

Symbolic simplification serves as the mathematical and algebraic optimizer within the pipeline, focusing on reducing complex symbolic expressions and index calculations to simpler forms.

Key aspects include:
- **Constant Folding & Algebraic Simplifications:** Basic rewrites like `x + 0 → x`, folding constant arithmetic, and moving casts are handled primarily via pattern matchers in `tinygrad/uop/symbolic.py` [tinygrad/uop/symbolic.py:1-112]().
- **Div and Mod Combination:** Specialized logic to handle floor division and modulo optimizations [tinygrad/uop/divandmod.py]().
- **Invalid Propagation:** The pipeline uses invalid propagation rules to poison computations that reach out-of-bounds or invalid states safely [tinygrad/uop/symbolic.py:79-102]().

These passes form the baseline refinement that prepares the graph for higher-level kernel transformations.

For comprehensive details, see the child page: [Symbolic Simplification](#5.1).

Sources: [tinygrad/uop/symbolic.py:1-112](), [tinygrad/uop/ops.py:60-91]()

---

## Phase 2: Kernel Optimization

Kernel optimization applies loop transformations, reordering, tiling, and device-specific axis classification to shape kernel execution efficiently.

Highlights include:
- **Scheduler Class:** Central to optimization by managing ranges (`rngs`) and classifying axes into `GLOBAL`, `LOCAL`, `UPCAST`, and `LOOP` types [tinygrad/codegen/opt/postrange.py:17-42]().
- **OptOps:** Operations that enable splitting ranges and applying heuristics including vectorization and tensor core eligibility [tinygrad/codegen/opt/postrange.py:120-126]().
- **Tensor Core Usage:** Support for `WMMA` tensor core instructions via detection and optimized lowering [tinygrad/codegen/opt/postrange.py:77-83]().

Heuristics and advanced search (`BEAM` search) improve the quality of kernel transformations during this phase [tinygrad/codegen/opt/search.py]().

For a comprehensive explanation, consult the child page: [Kernel Optimization](#5.2).

Sources: [tinygrad/codegen/opt/postrange.py:17-126](), [tinygrad/codegen/__init__.py:21-23]()

---

## Phase 3: Late Compilation Passes

This phase prepares code for final emission by applying low-level rewrites, linearizing control flow, and optimizing registers and indexing.

Tasks include:
- **Expansion:** Unrolls and expands `REDUCE`, vectorizes `WMMA` instructions into device-friendly operations [tinygrad/codegen/__init__.py:49-83]().
- **Devectorization:** Converts vector stacks into scalar groups if required by the backend [tinygrad/codegen/__init__.py:137-140]().
- **Linearization:** Orders `UOps` topologically, introduces control flow ops such as `Ops.IF`, `Ops.RANGE`, and `Ops.END` to represent loops and conditions [tinygrad/uop/spec.py:80-88]().
- **GPU Dimension Mapping:** Assigns special `UOps` to GPU internal indices like thread and block identifiers via `gpudims.py` [tinygrad/codegen/gpudims.py:1-50]().

These passes finalize control flow and resource usage for efficient device runtimes.

For implementation specifics, see the child page: [Late Compilation Passes](#5.3).

Sources: [tinygrad/codegen/__init__.py:49-83](), [tinygrad/codegen/__init__.py:137-140](), [tinygrad/uop/spec.py:80-88](), [tinygrad/codegen/gpudims.py:1-50]()

---

## Phase 4: Code Generation and Rendering

This final stage translates linearized `UOps` into device-specific code or assembly language.

Title: "Renderer Subsystem and Code Entities"
```mermaid
classDiagram
    class Renderer {
        +target: Target
        +render(uops: list[UOp]) -> str
        +asm(prg: UOp, lin: UOp) -> bytes
    }
    class CStyleLanguage {
        +base_rewrite: PatternMatcher
        +render_cast(UOp, str) -> str
    }
    class LLVMRenderer {
        +render_wmma_amd(UOp) -> str
    }
    class PTXRenderer {
        +asm_for_op: dict[Ops, Callable]
        +render_wmma(UOp) -> Iterator[str]
    }
    class NIRRenderer {
        +nimm(b: mesa.nir_builder, x, dtype: DType) -> mesa.nir_def
        +nalu(b: mesa.nir_builder, op:str, *srcs: mesa.nir_def) -> mesa.nir_def
    }

    Renderer <|-- CStyleLanguage
    Renderer <|-- LLVMRenderer
    Renderer <|-- PTXRenderer
    Renderer <|-- NIRRenderer
```

- **C-Style Language Renderers:** Generate kernel source code targeting CUDA, HIP, Metal, etc., via `base_rewrite` pattern matches [tinygrad/renderer/cstyle.py:11-75]().
- **LLVM Renderer:** Emits LLVM IR including AMD-specific instructions like `MFMA` / `wmma` using functions like `render_wmma_amd` [tinygrad/renderer/llvmir.py:38-67]().
- **PTX Renderer:** Produces NVIDIA PTX assembly, mapping `Ops` to instructions per the `asm_for_op` table [tinygrad/renderer/ptx.py:18-36]().
- **NIR Renderer:** Generates Mesa NIR intermediate representation for graphics drivers, with methods for immediate values and ALU operations [tinygrad/renderer/nir.py:38-78]().

Details on code generation internals can be found in the child page: [Code Generation and Rendering](#5.4).

Sources: [tinygrad/renderer/cstyle.py:11-75](), [tinygrad/renderer/llvmir.py:38-67](), [tinygrad/renderer/ptx.py:18-36](), [tinygrad/renderer/nir.py:38-78]()

---

## Python Emulation Support

Tinygrad provides a pure Python emulator of `UOps` to validate the correctness of kernel execution.

- **Execution Model:** Iterates over a list of `UOps`, managing execution masks for control flow (e.g., `Ops.IF`) and loop backedges (`Ops.END`) [tinygrad/runtime/ops_python.py:55-79]().
- **Memory Modeling:** Simulates `LOAD` and `STORE` using low-level memoryview buffers with support for different address spaces [tinygrad/runtime/ops_python.py:84-124]().
- **Tensor Core Emulation:** Supports software emulation of `WMMA` tensor core operations by interpreting fragments and warp sizes [tinygrad/runtime/ops_python.py:35-46]().

This enables kernel development and debugging without hardware dependencies.

Sources: [tinygrad/runtime/ops_python.py:35-124]()

---

## Summary

The compilation pipeline lowers scheduled `UOp` graphs through the following stages:

| Phase | Description | Core Modules / Files |
|---|---|---|
| Symbolic Simplification | Algebraic and constant folding optimizations | `tinygrad/uop/symbolic.py`, `divandmod.py` |
| Kernel Optimization | Loop transformations, tiling, and unrolling | `codegen/opt/postrange.py`, `search.py` |
| Late Compilation Passes | Vectorization handling, linearization, GPU dim mapping | `codegen/__init__.py`, `uop/spec.py`, `codegen/gpudims.py` |
| Code Generation & Rendering | Translation of linearized `UOps` to source or assembly | `renderer/cstyle.py`, `renderer/llvmir.py`, `renderer/ptx.py`, `renderer/nir.py` |
| Emulation | Pure Python hand-simulated execution | `runtime/ops_python.py` |

For detailed technical insights, consult the dedicated child pages:
- [Symbolic Simplification](#5.1)
- [Kernel Optimization](#5.2)
- [Late Compilation Passes](#5.3)
- [Code Generation and Rendering](#5.4)

Sources: [tinygrad/codegen/__init__.py:1-31](), [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:1-112](), [tinygrad/codegen/opt/postrange.py:17-126](), [tinygrad/renderer/cstyle.py:11-75](), [tinygrad/renderer/llvmir.py:38-67](), [tinygrad/renderer/ptx.py:18-36](), [tinygrad/runtime/ops_python.py:35-124](), [tinygrad/renderer/nir.py:38-78]()

---

# Page: Symbolic Simplification

# Symbolic Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/external/external_uop_gc.py](test/external/external_uop_gc.py)
- [test/external/fuzz_fast_idiv.py](test/external/fuzz_fast_idiv.py)
- [test/external/fuzz_symbolic.py](test/external/fuzz_symbolic.py)
- [test/null/test_const_folding.py](test/null/test_const_folding.py)
- [test/null/test_graph_rewrite.py](test/null/test_graph_rewrite.py)
- [test/null/test_pattern_matcher.py](test/null/test_pattern_matcher.py)
- [test/null/test_simplify_valid_idx.py](test/null/test_simplify_valid_idx.py)
- [test/null/test_transcendental_helpers.py](test/null/test_transcendental_helpers.py)
- [test/null/test_uop_graph.py](test/null/test_uop_graph.py)
- [test/null/test_uop_symbolic.py](test/null/test_uop_symbolic.py)
- [test/null/test_uop_vmin_vmax.py](test/null/test_uop_vmin_vmax.py)
- [test/null/test_uops.py](test/null/test_uops.py)
- [tinygrad/codegen/decomp/op.py](tinygrad/codegen/decomp/op.py)
- [tinygrad/codegen/simplify.py](tinygrad/codegen/simplify.py)
- [tinygrad/uop/divandmod.py](tinygrad/uop/divandmod.py)
- [tinygrad/uop/render.py](tinygrad/uop/render.py)
- [tinygrad/uop/symbolic.py](tinygrad/uop/symbolic.py)

</details>



## Purpose and Scope

Symbolic Simplification in tinygrad is a core phase in the compilation pipeline responsible for mathematical optimization and algebraic simplification of expressions represented as **UOp (Unified Operation)** graphs. This process reduces complexity in expressions that govern index calculations, loop bounds, and kernel computations, producing canonical and performant forms suitable for scheduling and code generation.

This subsystem integrates several specialized modules and pattern matchers:

- **`tinygrad/uop/symbolic.py`**: Implements core symbolic simplification rules including constant folding, algebraic identities, propagation of `Invalid` values (`pm_data_invalid`, `pm_remove_invalid`), and power/bitcast folds [tinygrad/uop/symbolic.py:1-113]().
- **`tinygrad/uop/divandmod.py`**: Provides advanced integer division and modulo rewriting (`fold_divmod_general`, `div_and_mod_symbolic`), including quotient-remainder recombination, gcd factoring, and nested modular arithmetic [tinygrad/uop/divandmod.py:7-109]().
- **`tinygrad/codegen/simplify.py`**: Optimizes kernel iteration domains (`RANGE`, `REDUCE`, `INDEX`), handling range flattening (`pm_flatten_range`), range merging/splitting, and reduction collapse (`pm_reduce_collapse`) [tinygrad/codegen/simplify.py:1-130]().
- **`tinygrad/codegen/decomp/op.py`**: Implements integer division decomposition (`fast_idiv`), floor division/modulo transformations, and power-of-two shift rewrites [tinygrad/codegen/decomp/op.py:1-118]().

Sources:  
[tinygrad/uop/symbolic.py:1-113]()  
[tinygrad/uop/divandmod.py:7-109]()  
[tinygrad/codegen/simplify.py:1-130]()  
[tinygrad/codegen/decomp/op.py:1-118]()

---

## Simplification Pipeline and Code Entity Mapping

Symbolic simplification applies layered `PatternMatcher` instances via `graph_rewrite` to transform UOp graphs. The following diagram bridges conceptual optimization goals to concrete code entities in the codebase.

```mermaid
graph TD
    subgraph Conceptual Space
        C1["Algebraic Identities and Constants"]
        C2["Integer Division and Modulo"]
        C3["Iteration Domain and Ranges"]
        C4["Invalid Value Propagation"]
        C5["Pow and Div Decomposition"]
    end

    subgraph Code Entity Space
        E1[symbolic_simple]
        E2[symbolic]
        E3[div_and_mod_symbolic]
        E4[pm_flatten_range]
        E5[pm_simplify_ranges]
        E6[pm_reduce_collapse]
        E7[pm_data_invalid]
        E8[pm_remove_invalid]
        E9[get_simplifying_rewrite_patterns]
    end

    C1 --> E1
    C1 --> E2
    C2 --> E3
    C3 --> E4
    C3 --> E5
    C3 --> E6
    C4 --> E7
    C4 --> E8
    C5 --> E9
```

Sources:  
[tinygrad/uop/symbolic.py:14-112]()  
[tinygrad/uop/divandmod.py:98-109]()  
[tinygrad/codegen/simplify.py:14-120]()  
[tinygrad/codegen/decomp/op.py:65-78]()

---

## Phase 1: Basic Simplification and Invalid Propagation

### Invalid Sentinel Poisoning
The symbolic simplifier treats `Invalid` values as poison that propagates safely through operations until reaching `LOAD` or `STORE` instructions where they can be resolved or gated:
- `invalid_pat` identifies `CONST` nodes carrying the `Invalid` sentinel [tinygrad/uop/symbolic.py:64]().
- `pm_data_invalid` propagates `Invalid` through unary/binary operators and movement operations like broadcasts [tinygrad/uop/symbolic.py:81-105]().
- `pm_remove_invalid` replaces `Invalid` inside `STACK` and `WHERE` statements with neutral literals (e.g., zero) to preserve type verification and backend correctness [tinygrad/uop/symbolic.py:107-111]().

### Constant Folding and Basic Arithmetic
- `fold_const_alu` evaluates arithmetic expressions on constant arguments via `exec_alu` [tinygrad/uop/symbolic.py:30]().
- `simplify_pow` handles exponents (e.g., $x^0 = 1$, negative exponents, square root extractions) [tinygrad/uop/symbolic.py:16-22]().
- `fold_bitcast` checks item sizes and reinterprets bits [tinygrad/uop/symbolic.py:24-27]().

Sources:  
[tinygrad/uop/symbolic.py:16-111]()  
[test/null/test_uops.py:53-74]()

---

## Phase 2: Advanced Symbolic and Integer Arithmetic (`symbolic`, `divandmod.py`)

### Commutativity and Normalization
Expressions involving associative and commutative operators are canonicalized using `tuplize` orderings, ensuring deterministic operand positioning (constants placed last) [test/null/test_uop_graph.py:178-185]().

### Integer Division and Modulo Rewrites
`fold_divmod_general` handles general integer division and modulo operations (`Ops.DIV`, `Ops.MOD`), applying several reduction rules:
- **Constant Denominators**: When divisors are positive constants, it applies congruence folding, greatest common divisor (`gcd`) extraction (`_quotient_base`, `fold_add_divmod_recombine`), and nested division peeling [tinygrad/uop/divandmod.py:8-71]().
- **Variable Denominators**: Falls back to `divide_by_gcd` and linear factor cancellation when bounds permit [tinygrad/uop/divandmod.py:72-96]().
- **Bit Shifts**: Power-of-two divisions are lowered to bitwise shifts (`SHR`, `AND`) in `get_simplifying_rewrite_patterns` [tinygrad/codegen/decomp/op.py:64-75]().

Sources:  
[tinygrad/uop/symbolic.py:31-60]()  
[tinygrad/uop/divandmod.py:8-109]()  
[tinygrad/codegen/decomp/op.py:64-78]()

---

## Phase 3: Range and Kernel Domain Simplification (`simplify.py`)

Kernel iteration domains (`RANGE`, `REDUCE`, `INDEX`) are optimized through dedicated pattern matchers:
- **Range Flattening (`pm_flatten_range`)**: Flattens nested iteration scopes inside `REDUCE` and `END` operators [tinygrad/codegen/simplify.py:8-17]().
- **Range Merging (`simplify_merge_adjacent`)**: Combines adjacent iteration ranges sharing axis types when division/modulo complexity does not increase [tinygrad/codegen/simplify.py:21-38]().
- **Range Splitting (`pm_split_ranges`)**: Divides continuous ranges using modulo and division factors to assist with tiling strategies [tinygrad/codegen/simplify.py:66-75]().
- **Reduction Collapsing (`pm_reduce_collapse`, `reduce_unparented`)**: Removes unreferenced reduction ranges, scales identity elements, and lifts independent expressions out of reductions [tinygrad/codegen/simplify.py:81-119]().

Sources:  
[tinygrad/codegen/simplify.py:1-130]()

---

## End-to-End Data Flow

The following diagram details the sequence of transformations a UOp expression undergoes across the symbolic simplification subsystems.

```mermaid
graph TD
    A["Raw UOp Graph"] --> B["pm_data_invalid / pm_remove_invalid (tinygrad/uop/symbolic.py)"]
    B --> C["symbolic_simple / symbolic (tinygrad/uop/symbolic.py)"]
    C --> D["div_and_mod_symbolic (tinygrad/uop/divandmod.py)"]
    D --> E["pm_flatten_range (tinygrad/codegen/simplify.py)"]
    E --> F["pm_simplify_ranges (tinygrad/codegen/simplify.py)"]
    F --> G["pm_reduce_collapse (tinygrad/codegen/simplify.py)"]
    G --> H["Canonical Optimized UOp Graph"]
```

Sources:  
[tinygrad/uop/symbolic.py:81-111]()  
[tinygrad/uop/divandmod.py:98-109]()  
[tinygrad/codegen/simplify.py:14-120]()

---

# Page: Kernel Optimization

# Kernel Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mlperf/lr_schedulers.py](examples/mlperf/lr_schedulers.py)
- [extra/gemm/max_matmul.py](extra/gemm/max_matmul.py)
- [extra/gemm/tinygrad_nv_matmul.py](extra/gemm/tinygrad_nv_matmul.py)
- [extra/optimization/test_beam_search.py](extra/optimization/test_beam_search.py)
- [test/external/external_benchmark_resnet.py](test/external/external_benchmark_resnet.py)
- [test/external/external_test_lr_schedule.py](test/external/external_test_lr_schedule.py)
- [test/external/external_test_opt.py](test/external/external_test_opt.py)
- [test/external/external_test_optim.py](test/external/external_test_optim.py)
- [test/external/mlperf_bert/external_benchmark_bert.py](test/external/mlperf_bert/external_benchmark_bert.py)
- [test/external/mlperf_resnet/lars_optimizer.py](test/external/mlperf_resnet/lars_optimizer.py)
- [test/null/test_gpudims.py](test/null/test_gpudims.py)
- [test/null/test_uops_stats.py](test/null/test_uops_stats.py)
- [test/testextra/test_lr_scheduler.py](test/testextra/test_lr_scheduler.py)
- [tinygrad/codegen/gpudims.py](tinygrad/codegen/gpudims.py)
- [tinygrad/codegen/opt/__init__.py](tinygrad/codegen/opt/__init__.py)
- [tinygrad/codegen/opt/heuristic.py](tinygrad/codegen/opt/heuristic.py)
- [tinygrad/codegen/opt/postrange.py](tinygrad/codegen/opt/postrange.py)
- [tinygrad/codegen/opt/search.py](tinygrad/codegen/opt/search.py)
- [tinygrad/renderer/tc.py](tinygrad/renderer/tc.py)

</details>



Kernel optimization in tinygrad centers on transforming and tuning loop nests and buffer manipulations represented in the Unified Operation (`UOp`) graph to maximize hardware efficiency. This process involves loop transformations like tiling, splitting, upcasting (vectorization), unrolling, hierarchical memory mapping (global, local, thread), and device-specific optimizations such as Tensor Core utilization on modern GPUs.

This page details the key components that enable kernel optimization in tinygrad, including the foundational `Scheduler` class [tinygrad/codegen/opt/postrange.py:17](), heuristic hand-coded optimizations [tinygrad/codegen/opt/heuristic.py:8](), automated BEAM search for tuning [tinygrad/codegen/opt/search.py:105](), and the Tensor Core selection and fragment layout subsystem [tinygrad/renderer/tc.py:6]().

---

## 1. The `Scheduler` Class and Kernel Loop Transformations

The `Scheduler` class (defined in [tinygrad/codegen/opt/postrange.py:17]()) forms the core kernel optimization abstraction. It wraps a `UOp` graph representing the kernel and provides sophisticated loop transformations and optimizations.

### Core Responsibilities and Data Flow

- **Initialization**:  
  The `Scheduler` is initialized with a kernel UOp abstract syntax tree and a `Renderer` describing the compilation target and hardware environment. It pre-applies a flattening graph rewrite (`graph_rewrite` with `pm_flatten_range`) to simplify nested ranges and initializes state trackers such as `applied_opts` (the list of optimizations performed so far). Loop axis IDs and ranges are also computed during initialization [tinygrad/codegen/opt/postrange.py:17-21]().

- **Loop Axis Extraction and Management**:  
  The `rngs` property returns all valid index ranges (`Ops.RANGE` UOps) representing the outer loops of the kernel. It filters out device launch axes (`AxisType.DEVICE`) and void axes, sorting axes so that reduction axes remain at the end to respect reduction dependencies. Additional properties like `full_shape` report symbolic sizes of all loop axes after simplification, and `axis_types` returns corresponding `AxisType` values (`GLOBAL`, `LOCAL`, `UPCAST`, `WEAK`, etc.) [tinygrad/codegen/opt/postrange.py:23-36]().

- **Loop Splitting and Transformation (`shift_to`)**:  
  The primary loop transformation mechanism is `shift_to`. Given a range `rng`, a split factor `amount`, and a new axis type (e.g., `UPCAST` for vectorization or `LOCAL` for threading), `shift_to` verifies that the loop extent is divisible by `amount`, then rewrites the UOp graph to replace the original loop with a two-dimensional tiled loop. The new tiled expression represents the original loop as an outer loop iterating over chunks and an inner loop iterating over the chunk size. This substitution uses symbolic math simplifications (`pm_flatten_range`) to fold and flatten range expressions [tinygrad/codegen/opt/postrange.py:65-73]().

- **Applying Optimizations (`apply_opt`)**:  
  The `apply_opt` method is the high-level API for applying a specific optimization transformation represented by an `Opt` object [tinygrad/codegen/opt/__init__.py:11](). This supports operations like:
  - **SPLIT**: Splitting a loop axis into tiled dimensions with specified size and axis type. It enforces constraints on axis types and validates limits such as shared memory usage.
  - **TC (Tensor Core)**: Marks the kernel for Tensor Core optimization, enforcing that it be the first optimization and that the axis is valid for TC usage [tinygrad/codegen/opt/postrange.py:87-119]().
  - Additional operations include `PADTO` (padding) and `SWAP` (swapping axes).

- **Consolidating and Retrieving Optimized Kernel AST**:  
  After applying transformations, `get_optimized_ast` returns the finalized optimized kernel UOp graph annotated with kernel metadata (`KernelInfo`) including the name and applied options. This decorated AST is ready for late-stage compilation and code generation [tinygrad/codegen/opt/postrange.py:43-50]().

### Scheduler Class Structure and Key Methods

```mermaid
classDiagram
  class Scheduler {
    +ast: UOp
    +ren: Renderer
    +applied_opts: list[Opt]
    +rngs(): list[UOp]
    +full_shape(): list[UOp]
    +axis_types(): list[AxisType]
    +shift_to(rng:UOp, amount:int, new_type:AxisType, top:bool=False, input_new_rng:UOp|None=None): tuple[UOp,UOp]
    +apply_opt(opt: Opt): None
    +get_optimized_ast(name_override:str|None=None): UOp
  }
  Scheduler --> UOp : "manipulate kernel AST"
  Scheduler --> Opt : "accepts kernel optimization options"
  Scheduler --> Renderer : "target info for constraints"
```
Sources: [tinygrad/codegen/opt/postrange.py:17-119]()

### Loop Transformation Flow

```mermaid
flowchart TD
  Init["Scheduler.__init__(ast, ren)"] --> ExtractRanges["Collect loop ranges (Ops.RANGE) into rngs"]
  ExtractRanges --> AnalyzeAxes["Analyze axis types and shapes"]
  AnalyzeAxes --> ApplyOpt["apply_opt(Opt)"]
  ApplyOpt --> ShiftTo["shift_to: split/ tile loops if valid"]
  ShiftTo --> Substitute["Substitute in UOp AST with tiled loops"]
  Substitute --> UpdateAST["Update Scheduler AST with new loops"]
  UpdateAST --> GetOptimizedAST["get_optimized_ast()"]
```
Sources: [tinygrad/codegen/opt/postrange.py:17-119]()

---

## 2. Hand-Coded Heuristic Optimizations

Kernel optimization proceeds with heuristic, hand-coded strategies implemented in `hand_coded_optimizations` within [tinygrad/codegen/opt/heuristic.py:8](). These heuristics apply targeted kernel transformations based on known patterns and hardware capabilities to quickly yield good performance without exhaustive search.

### Key Components and Behavior

- **Tensor Core Optimization**:  
  When enabled (`USE_TC > 0`) and the kernel matches criteria (e.g., single reduction axis or relaxed criteria via `TC_OPT`), the heuristic tries to apply tensor core-specific optimizations by calling `apply_opt` with `OptOps.TC`. If successful, it then applies loop splitting and upcasting on M and N dimensions attempting to match tensor core tile sizes while respecting shared memory capacity [tinygrad/codegen/opt/heuristic.py:8-44]().

- **Image Vectorization**:  
  For kernels processing image data (detected via `IMAGE` flag and valid image-supported dtypes/dimensions), it applies 4-element vectorization (`UPCAST` of size 4) to promote coalesced memory loads and stores for float4 data types [tinygrad/codegen/opt/heuristic.py:50-59]().

- **MatVec Blocking Optimization**:  
  Detects matrix-vector multiplication kernels, applying loop splits based on `MV_BLOCKSIZE`, `MV_THREADS_PER_ROW`, and `MV_ROWS_PER_THREAD` environment parameters to optimize parallelism and memory coalescing using `LOCAL` and `UPCAST` axis types [tinygrad/codegen/opt/heuristic.py:61-79]().

- **Group Reduce Heuristic**:  
  For kernels with grouping in their reduction axes, attempts to apply a grouped local split of size 16 (respecting local memory limits) to improve parallel reduction efficiency [tinygrad/codegen/opt/heuristic.py:81-87]().

### Hand-Coded Optimization Decision Flow

```mermaid
graph TD
  HC["hand_coded_optimizations(k)"] -->|Tensor Cores Enabled?| TC_ROI{"USE_TC > 0 and (Single Reduce Axis or TC_OPT ≥ 1)"}
  TC_ROI -->|Yes| TC_APPLY["Apply Tensor Core OptOps.TC and loop splits"]
  TC_ROI -->|No| NEXT1["Continue Heuristics"]

  NEXT1 -->|If IMAGE Enabled| IMG_CHECK{"Is IMAGE enabled?"}
  IMG_CHECK -->|Yes| IMG_UPCAST["Apply 4x UPCAST on float4 images"]
  IMG_CHECK -->|No| MV_DETECT["Detect MatVec kernels"]

  MV_DETECT -->|Yes| MV_OPT["Apply MatVec Splits and Local Blocking"]
  MV_DETECT -->|No| GROUP_CHECK["Check and apply grouped reduce optimization"]
```
Sources: [tinygrad/codegen/opt/heuristic.py:8-87]()

---

## 3. BEAM Search for Automated Kernel Optimization

Beyond heuristics, tinygrad employs an automated optimization search called BEAM search implemented in [tinygrad/codegen/opt/search.py:105](). This method systematically explores the kernel optimization action space to find performant configurations through iterative trial, compilation, and benchmarking.

### BEAM Search Architecture

- **Action Space Definition**:  
  The global list `actions` enumerates optimization operations considered in the search, including `SPLIT` with various factor sizes for `UPCAST` and `LOCAL` axes, `PADTO` for padding loops, `TC` for tensor core triggering, and `SWAP` for axis permutation [tinygrad/codegen/opt/search.py:14-23]().

- **Action Candidate Generation (`get_kernel_actions`)**:  
  For a given `Scheduler` instance, this function enumerates valid and beneficial actions, filtering based on dimension divisibility, maximum allowed upcast sizes (`BEAM_UPCAST_MAX`), and local size constraints (`BEAM_LOCAL_MAX`) [tinygrad/codegen/opt/search.py:84-102]().

- **Compilation and Timing of Candidates (`_try_compile` and `_time_program`)**:  
  Each candidate scheduler is compiled into a program via late-stage codegen (`to_program`) and timed on-device with `time_call` to measure execution performance [tinygrad/codegen/opt/search.py:34-77]().

- **Search Loop (`beam_search`)**:  
  Maintains a priority beam list of candidate schedulers sorted by best observed runtime. It successively expands the beam by applying valid actions, compiles and benchmarks new candidates in parallel, and prunes candidates exceeding compute cost or resource limits [tinygrad/codegen/opt/search.py:105-136]().

### BEAM Search Workflow Diagram

```mermaid
flowchart TD
  Start["Start BEAM Search with initial Scheduler"] --> CacheCheck{"Is result cached?"}
  CacheCheck -->|Yes| ReturnCached["Return cached optimized kernel"]
  CacheCheck -->|No| InitBeam["Initialize beam list with input Scheduler"]
  
  InitBeam --> Loop["Repeat until completion or timeout"]
  Loop --> Expand["Generate candidate actions per Scheduler"]
  Expand --> Compile["Compile candidates (parallel)"]
  Compile --> Benchmark["Run kernel benchmark for each candidate"]
  Benchmark --> Prune["Prune candidates exceeding limits"]
  Prune --> UpdateBeam["Update beam with top candidates"]
  UpdateBeam --> Loop
  
  Loop --> Result["Selected optimized Scheduler"]
  Result --> ReturnResult["Return optimized kernel AST"]
```
Sources: [tinygrad/codegen/opt/search.py:105-136]()

---

## 4. Tensor Core Selection and Representation

Tensor Core optimizations in tinygrad are represented and managed via the `TensorCore` dataclass in [tinygrad/renderer/tc.py:6](). This module defines tensor core fragments and layouts for different hardware backends.

### Tensor Core Definition and Fragment Layout

- **TensorCore Dataclass**:  
  Represents a tensor core instruction shape with input (`dtype_in`) and output (`dtype_out`) data types, along with bit-level fragment layouts for operands A, B, and accumulator C (`frag_a`, `frag_b`, `frag_c`). This encoding defines how threads within a warp map to matrix tiles in M, N, and K dimensions [tinygrad/renderer/tc.py:6-47]().

- **Predefined Architectures**:  
  Tensor core variants are defined for NVIDIA (`cuda_sm75`, `cuda_sm80`, `cuda_sm89`) and AMD (`amd_rdna3`, `amd_rdna4`, `amd_cdna3`, `amd_cdna4`) architectures with specific fragment layouts and dimensions (e.g., 16x16x16 tiles) [tinygrad/renderer/tc.py:52-99]().

- **Pattern Matching Validation**:  
  `pm_validate_wmma_rdna3` validates WMMA (Warp Matrix Multiply Accumulate) UOps for RDNA3-style tensor cores during AST transformations [tinygrad/renderer/tc.py:101-107]().

### Tensor Core Class and Relation Diagram

```mermaid
classDiagram
  class TensorCore {
    +dtype_in: DType
    +dtype_out: DType
    +frag_a: tuple[tuple[str,...],tuple[str,...]]
    +frag_b: tuple[tuple[str,...],tuple[str,...]]
    +frag_c: tuple[tuple[str,...],tuple[str,...]]
    +axis_coords(): list[str]
    +dims(): tuple[int,int,int]
    +threads(): int
  }
  TensorCore <.. "NVIDIA/AMD variants" : "factory created"
  TensorCore --> DType : "input/output datatypes"
```
Sources: [tinygrad/renderer/tc.py:3-107]()

---

## 5. Kernel Optimization System Entity Mapping

These components interrelate to perform kernel optimization in tinygrad as follows:

```mermaid
classDiagram
  class Scheduler {
    +ast: UOp
    +applied_opts: list[Opt]
    +apply_opt(opt: Opt)
    +shift_to(rng, amt, type)
    +get_optimized_ast()
  }
  class Opt {
    +op: OptOps
    +axis: int
    +arg: Any
  }
  class OptOps {
    <<enumeration>>
    TC
    SPLIT
    PADTO
    SWAP
  }
  class HandCodedOpt {
    +hand_coded_optimizations(k: Scheduler): Scheduler
  }
  class BeamSearch {
    +beam_search(s: Scheduler, bufs, vars, amt): Scheduler
    +get_kernel_actions(s: Scheduler): dict
  }
  class TensorCore {
    +dtype_in
    +dtype_out
    +frag_a
    +frag_b
    +frag_c
  }

  Scheduler --> Opt : "accepts"
  Scheduler --> HandCodedOpt : "uses heuristics"
  Scheduler --> BeamSearch : "invokes automated search"
  Scheduler --> TensorCore : "considers tensor core mappings"
```
Sources: [tinygrad/codegen/opt/postrange.py:17](), [tinygrad/codegen/opt/__init__.py:6](), [tinygrad/codegen/opt/heuristic.py:8](), [tinygrad/codegen/opt/search.py:105](), [tinygrad/renderer/tc.py:6]()

### Kernel Optimization Data Flow Summary

```mermaid
flowchart LR
  InputGraph["Input UOp AST"] --> Scheduler
  Scheduler --> Heuristics["hand_coded_optimizations"]
  Scheduler --> BEAM["beam_search"]
  
  Heuristics --> OptimizedScheduler
  BEAM --> OptimizedScheduler
  
  OptimizedScheduler --> FinalAST["get_optimized_ast()"]
  FinalAST --> CodeGen["Late compilation and code generation"]
```
Sources: [tinygrad/codegen/opt/postrange.py:17](), [tinygrad/codegen/opt/heuristic.py:8](), [tinygrad/codegen/opt/search.py:105]()

---

## Sources
- [tinygrad/codegen/opt/postrange.py]()
- [tinygrad/codegen/gpudims.py]()
- [tinygrad/codegen/opt/heuristic.py]()
- [tinygrad/codegen/opt/search.py]()
- [tinygrad/codegen/opt/__init__.py]()
- [tinygrad/renderer/tc.py]()

---

# Page: Late Compilation Passes

# Late Compilation Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [test/device/cpu/test_cpu.py](test/device/cpu/test_cpu.py)
- [test/null/test_encodings.py](test/null/test_encodings.py)
- [test/null/test_isel.py](test/null/test_isel.py)
- [test/null/test_linearizer.py](test/null/test_linearizer.py)
- [test/runtime/test_dtype_alu.py](test/runtime/test_dtype_alu.py)
- [test/runtime/test_jit.py](test/runtime/test_jit.py)
- [test/runtime/test_linearizer.py](test/runtime/test_linearizer.py)
- [tinygrad/codegen/late/coalesce.py](tinygrad/codegen/late/coalesce.py)
- [tinygrad/codegen/late/gater.py](tinygrad/codegen/late/gater.py)
- [tinygrad/codegen/late/linearizer.py](tinygrad/codegen/late/linearizer.py)
- [tinygrad/codegen/late/regalloc.py](tinygrad/codegen/late/regalloc.py)
- [tinygrad/renderer/x86.py](tinygrad/renderer/x86.py)

</details>



## Purpose and Scope

Late compilation passes are the final transformations applied in the tinygrad compilation pipeline, focused on preparing the kernel for efficient execution on the hardware target. These passes operate on the UOp graph after optimization and simplification, finalizing aspects such as:

- Vectorization expansion (handling `UNROLL` and `CONTRACT`).
- GPU dimension assignment (mapping logical dimensions to hardware indices).
- Memory coalescing and devectorization to optimize memory access patterns.
- Linearizing the UOp graph into a prioritized, linear instruction list.
- Register allocation for ISA-based backends via linear scan.

This late stage ensures the kernel is fully lowered, structurally linearized, register-allocated, and dimension-mapped, ready for backend codegen and rendering.

Sources: [tinygrad/codegen/gpudims.py:1-90](), [tinygrad/codegen/late/linearizer.py:1-51]()

---

## Position in the Compilation Pipeline

Late compilation passes occur after kernel optimization and symbolic simplification, completing the linear IR that is finally emitted as device-specific code.

Title: Late Compilation Pipeline Position
```mermaid
graph TD
    subgraph "Optimization Stage"
        A["Optimized UOp Graph<br/>(from apply_opts)"]
    end

    subgraph "Late Passes (codegen/late/)"
        B["GPU Dims<br/>(tinygrad/codegen/gpudims.py)"] --> C["Devectorizer & Coalescing<br/>(tinygrad/codegen/late/coalesce.py)"]
        C --> D["Gater Lowering<br/>(tinygrad/codegen/late/gater.py)"]
        D --> E["Linearizer Toposort<br/>(tinygrad/codegen/late/linearizer.py)"]
        E --> F["Register Allocator<br/>(tinygrad/codegen/late/regalloc.py)"]
    end

    subgraph "Final Output"
        F --> G["LINEAR UOp List"]
        G --> H["Renderer Subclasses<br/>(CStyle/LLVM/PTX/ISA)"]
    end
```

Sources: [tinygrad/codegen/gpudims.py:1-90](), [tinygrad/codegen/late/linearizer.py:1-51](), [tinygrad/codegen/late/coalesce.py:109-125]()

---

## 1. GPU Dimension Assignment (`gpudims.py`)

This pass converts logical launch dimensions represented by `RANGE` ops in the UOp graph into mapped hardware thread indices, setting up global indices (`gidx`) and local indices (`lidx`) to match the GPU's thread block and grid configuration.

### Dimension Grouping and Splitting
- **Grouping** combines adjacent dimensions if their product fits within hardware limits [tinygrad/codegen/gpudims.py:9-50]().
- **Splitting** factors oversized dimensions into smaller parts using `get_grouped_dims` [tinygrad/codegen/gpudims.py:9-50]().

### Index Reconstruction and Device Axes
- Flattened thread indices are created as ranges within hardware limits.
- Multi-dimensional indices are recovered using division and modulo operations.
- `AxisType.DEVICE` ranges are lowered into a `_device_num` variable injected into the kernel [tinygrad/codegen/gpudims.py:51-90]().

Title: GPU Dimensions Assignment Architecture
```mermaid
graph LR
    RANGES["RANGE UOps (GLOBAL & LOCAL Axes)"] --> GROUP_SPLIT["get_grouped_dims()<br/>tinygrad/codegen/gpudims.py"]
    GROUP_SPLIT --> INDEX_RECON["Index Reconstruction via Division/Modulo"]
    INDEX_RECON --> SPECIALS["SPECIAL Ops (gidx/lidx)"]
    SPECIALS --> STORE_MASK["Gated Store Masking"]
    STORE_MASK --> DEVICE_VAR["_device_num Variable Lowering"]
    DEVICE_VAR --> OUTPUT["Updated UOp Graph"]
```

Sources: [tinygrad/codegen/gpudims.py:1-90]()

---

## 2. Devectorizer and Memory Coalescing (`late/coalesce.py`)

This pass optimizes memory access patterns for target hardware through several rewriting rules and pattern matchers.

### Memory Coalescing (`memory_coalescing`)
- Inspects `LOAD` and `STORE` operations and their underlying `INDEX` nodes [tinygrad/codegen/late/coalesce.py:109-125]().
- Combines consecutive access sequences into vectorized loads and stores when alignment and layout permit.

### Image Memory Transformation (`transform_to_image`)
- For image-enabled backends (e.g. QCOM, OpenCL), 1D buffer views are converted into 2D image coordinates [tinygrad/codegen/late/coalesce.py:74-96]().
- Evaluates image validity dimensions via `image_valid_dims` to minimize padding and validity checks [tinygrad/codegen/late/coalesce.py:66-73]().

### Valid Mask Simplification (`indexing_simplify`)
- Simplifies `valid` mask conditions on indices, dropping redundant predicates via `_drop_valid_stmts` [tinygrad/codegen/late/coalesce.py:12-40]().

Sources: [tinygrad/codegen/late/coalesce.py:1-168]()

---

## 3. Gating Lowering (`late/gater.py`)

The `gater` pass is an intermediate step that moves conditional `where` gates out of indexing expressions and directly into memory operations (`load`/`store`) [tinygrad/codegen/late/gater.py:1-17]().

- Rewrites `index(where(i, Invalid))` into gated operations where validity is tracked explicitly [tinygrad/codegen/late/gater.py:9-17]().
- Simplifies downstream code generation by separating array indexing arithmetic from boundary gating conditions.

Sources: [tinygrad/codegen/late/gater.py:1-17]()

---

## 4. Linearizer: Priority-Based Toposort (`late/linearizer.py`)

The `linearize()` function flattens the UOp graph into a linear instruction list while respecting data dependencies and loop nesting constraints [tinygrad/codegen/late/linearizer.py:8-51]().

### Priority Assignment
- Computes execution counts (`run_count`) and loop nesting depths [tinygrad/codegen/late/linearizer.py:16-33]().
- Assigns specific priority constants to core operation types: `PARAM` (-20), `BUFFER`/`ALLOC` (-18/-17), `LOAD` (-1), `STORE` (1), `RANGE` (5), and `END`/`BACKEDGE` (-5) [tinygrad/codegen/late/linearizer.py:24-33]().

### Control Flow and CFGContext
- The `CFGContext` class analyzes the nesting relationships among `RANGE`, `END`, and `BACKEDGE` operations [tinygrad/codegen/late/linearizer.py:53-82]().
- Adds control-flow ordering edges via `pm_add_control_flow` [tinygrad/codegen/late/linearizer.py:83-86]().
- Splits multi-range `END` nodes into sequential single-range terminations via `do_split_ends` [tinygrad/codegen/late/linearizer.py:87-97]().

Title: Linearizer Code Entity Space Bridge
```mermaid
graph LR
    subgraph "linearizer.py Code Entities"
        LIN["linearize(sink:UOp)<br/>tinygrad/codegen/late/linearizer.py:8-51"]
        CFG["CFGContext(sink:UOp)<br/>tinygrad/codegen/late/linearizer.py:53-82"]
        PMC["pm_add_control_flow<br/>tinygrad/codegen/late/linearizer.py:83-86"]
        SPLIT["do_split_ends(e:UOp)<br/>tinygrad/codegen/late/linearizer.py:87-97"]
    end

    subgraph "Functional Operations"
        LIN --> TOPOSORT["Priority-based Topological Sort"]
        CFG --> CONTROL["Control Flow & Nesting Analysis"]
        PMC --> EDGES["Implicit Ordering Edges"]
        SPLIT --> ENDS["Range End Splitting"]
    end
```

Sources: [tinygrad/codegen/late/linearizer.py:1-97]()

---

## 5. Register Allocation (`late/regalloc.py`)

After the linearized instruction list is created, `LinearScanRegallocContext` assigns virtual registers (`Register`) to physical hardware registers or spill locations [tinygrad/codegen/late/regalloc.py:10-98]().

- **Live Range Analysis**: Computes live intervals for each virtual register across instruction indices, taking loops and back-edges into account [tinygrad/codegen/late/regalloc.py:18-30]().
- **Allocation & Spilling**: Uses a linear scan algorithm (`alloc` and `fill`) to pick the best physical register or allocate stack spill slots via `ctx.assign_spill_slot` [tinygrad/codegen/late/regalloc.py:38-52]().
- **Rewriting**: The `regalloc_rewrite` function and `pm_regalloc_rewrite` pattern matcher inject necessary fill and spill operations before and after instructions [tinygrad/codegen/late/regalloc.py:99-124]().

Title: Register Allocator Architecture
```mermaid
graph TD
    UOPS["Linearized UOp List"] --> LIVE["Live Range Computation<br/>LinearScanRegallocContext"]
    LIVE --> ALLOC["Linear Scan Allocation<br/>alloc() / fill()"]
    ALLOC --> SPILL["Spill Slot Assignment & Stack Offset"]
    SPILL --> REWRITE["regalloc_rewrite()<br/>pm_regalloc_rewrite"]
    REWRITE --> OUT["Register-Allocated UOps"]
```

Sources: [tinygrad/codegen/late/regalloc.py:1-124](), [tinygrad/renderer/x86.py:10-57]()

---

## Summary of Late Passes

| Pass | Input | Output | Main File |
| :--- | :--- | :--- | :--- |
| **GPU Dims** | Logical `RANGE` indices | `SPECIAL` (`gidx`/`lidx`) indices | `tinygrad/codegen/gpudims.py` [1-90]() |
| **Coalescing** | Flat indices | Vectorized/Image accesses | `tinygrad/codegen/late/coalesce.py` [109-169]() |
| **Gater** | `index(where(i, Invalid))` | Gated `load`/`store` ops | `tinygrad/codegen/late/gater.py` [1-17]() |
| **Linearizer** | UOp DAG | Linearized `list[UOp]` | `tinygrad/codegen/late/linearizer.py` [8-51]() |
| **Regalloc** | Linearized `list[UOp]` | Register-allocated `list[UOp]` | `tinygrad/codegen/late/regalloc.py` [10-125]() |

Sources: [tinygrad/codegen/gpudims.py:1-90](), [tinygrad/codegen/late/coalesce.py:109-168](), [tinygrad/codegen/late/gater.py:1-17](), [tinygrad/codegen/late/linearizer.py:8-51](), [tinygrad/codegen/late/regalloc.py:10-124]()

---

# Page: Code Generation and Rendering

# Code Generation and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/gemm/gemm_mxfp4.py](extra/gemm/gemm_mxfp4.py)
- [test/amd/hw/helpers.py](test/amd/hw/helpers.py)
- [test/amd/hw/test_cdna_ds.py](test/amd/hw/test_cdna_ds.py)
- [test/amd/hw/test_cdna_sdwa.py](test/amd/hw/test_cdna_sdwa.py)
- [test/amd/hw/test_cdna_vop3.py](test/amd/hw/test_cdna_vop3.py)
- [test/amd/hw/test_dpp.py](test/amd/hw/test_dpp.py)
- [test/amd/hw/test_flat.py](test/amd/hw/test_flat.py)
- [test/amd/hw/test_global.py](test/amd/hw/test_global.py)
- [test/amd/hw/test_rdna4_permlane_var.py](test/amd/hw/test_rdna4_permlane_var.py)
- [test/amd/hw/test_scratch.py](test/amd/hw/test_scratch.py)
- [test/amd/hw/test_smem.py](test/amd/hw/test_smem.py)
- [test/amd/hw/test_vop1.py](test/amd/hw/test_vop1.py)
- [test/amd/test_formats.py](test/amd/test_formats.py)
- [test/amd/test_handwritten.py](test/amd/test_handwritten.py)
- [test/amd/test_pdf.py](test/amd/test_pdf.py)
- [test/runtime/test_dtype.py](test/runtime/test_dtype.py)
- [test/runtime/test_gradient.py](test/runtime/test_gradient.py)
- [tinygrad/renderer/__init__.py](tinygrad/renderer/__init__.py)
- [tinygrad/renderer/amd/__init__.py](tinygrad/renderer/amd/__init__.py)
- [tinygrad/renderer/amd/dsl.py](tinygrad/renderer/amd/dsl.py)
- [tinygrad/renderer/amd/elf.py](tinygrad/renderer/amd/elf.py)
- [tinygrad/renderer/amd/generate.py](tinygrad/renderer/amd/generate.py)
- [tinygrad/renderer/cstyle.py](tinygrad/renderer/cstyle.py)
- [tinygrad/renderer/llvmir.py](tinygrad/renderer/llvmir.py)
- [tinygrad/renderer/nir.py](tinygrad/renderer/nir.py)
- [tinygrad/renderer/ptx.py](tinygrad/renderer/ptx.py)
- [tinygrad/renderer/wgsl.py](tinygrad/renderer/wgsl.py)
- [tinygrad/runtime/autogen/amd/cdna/ins.py](tinygrad/runtime/autogen/amd/cdna/ins.py)
- [tinygrad/runtime/autogen/amd/cdna/str_pcode.py](tinygrad/runtime/autogen/amd/cdna/str_pcode.py)
- [tinygrad/runtime/autogen/amd/rdna3/str_pcode.py](tinygrad/runtime/autogen/amd/rdna3/str_pcode.py)
- [tinygrad/runtime/autogen/amd/rdna4/str_pcode.py](tinygrad/runtime/autogen/amd/rdna4/str_pcode.py)
- [tinygrad/runtime/ops_python.py](tinygrad/runtime/ops_python.py)

</details>



This page describes the final stage of tinygrad's compilation pipeline: **code generation** and **rendering**. After UOp graphs have been optimized through graph rewrites, symbolic simplification, and linearization, they are translated into device-specific source code or executables for hardware execution. This page covers the `Renderer` abstraction and its key subclasses, including `CStyleLanguage` and its derivatives (Clang, OpenCL, Metal, CUDA, HIP), `LLVMRenderer`, `PTXRenderer`, `WGSLRenderer`, `NIRRenderer`, `PythonProgram` emulator, the AMD DSL/ELF renderer in `renderer/amd/`, and ISA/x86 native codegen.

---

## Renderer Architecture

The core abstraction for code generation is the `Renderer` class. It defines a common interface for translating linearized UOp instruction graphs into backend-compatible code for various hardware devices [tinygrad/renderer/__init__.py:63-84]().

### Renderer Class Overview

- **Purpose**: Converts UOp lists into source code strings or binaries to be compiled/run on target devices, abstracting device-specific code emission details [tinygrad/renderer/__init__.py:63-84]().
- **Kernel Estimates**: The nested `Estimates` class analyzes UOp graphs to estimate FLOPS (`ops`), load/store bytes (`lds`), and total memory accesses (`mem`) of a kernel, which is useful for profiling and optimization [tinygrad/renderer/__init__.py:15-61]().
- **Tensor Core Support**: Maintains a list of supported hardware tensor cores as `TensorCore` objects, enabling accelerated matrix multiply instructions [tinygrad/renderer/__init__.py:75]().
- **Pattern Matching**: Uses `PatternMatcher` objects and a dictionary `code_for_op` to progressively rewrite UOps into source code strings or assembly instructions during rendering [tinygrad/renderer/__init__.py:76-77]().
- **Device Limits**: Defines hardware-specific limits (such as max global/local group dimensions and shared memory bytes) to guide code generation [tinygrad/renderer/__init__.py:71-74]().

### Renderer Subclass Hierarchy

```mermaid
graph TB
    Renderer["Renderer (tinygrad/renderer/__init__.py)"]

    CStyleLanguage["CStyleLanguage (tinygrad/renderer/cstyle.py)"]
    PTXRenderer["PTXRenderer (tinygrad/renderer/ptx.py)"]
    LLVMRenderer["LLVMRenderer (tinygrad/renderer/llvmir.py)"]
    WGSLRenderer["WGSLRenderer (tinygrad/renderer/wgsl.py)"]
    NIRRenderer["NIRRenderer (tinygrad/renderer/nir.py)"]
    PythonProgram["PythonProgram (tinygrad/runtime/ops_python.py)"]
    ISARenderer["ISARenderer (tinygrad/renderer/isa/__init__.py)"]

    Renderer --> CStyleLanguage
    Renderer --> PTXRenderer
    Renderer --> LLVMRenderer
    Renderer --> NIRRenderer
    Renderer --> PythonProgram
    Renderer --> ISARenderer

    CStyleLanguage --> WGSLRenderer
    ISARenderer --> X86Renderer["X86Renderer (tinygrad/renderer/isa/x86.py)"]
```

Sources: [tinygrad/renderer/__init__.py:63-84](), [tinygrad/renderer/cstyle.py:11-75](), [tinygrad/renderer/ptx.py:18-36](), [tinygrad/renderer/llvmir.py:3-4](), [tinygrad/renderer/wgsl.py:56-96](), [tinygrad/renderer/nir.py:4-6](), [tinygrad/runtime/ops_python.py:47-51]()

---

## Pattern-Based Code Generation

Tinygrad leverages `PatternMatcher` systems throughout its rendering pipeline for rewriting UOp graphs into device-specific source code or assembly instructions.

### CStyleLanguage Pattern Rewriting

`CStyleLanguage` uses the `base_rewrite` `PatternMatcher` to convert UOps into C-style source code strings. This matcher defines how each UOp corresponds to C or C-like syntax, such as loops, conditions, constants, and memory accesses [tinygrad/renderer/cstyle.py:11-77]().

Key pattern examples:

- **`Ops.RANGE`** is rendered as for-loops, e.g., `for (dtype var = 0; var < limit; var++) {` [tinygrad/renderer/cstyle.py:17-19]().
- **`Ops.IF` / `Ops.ENDIF`** pair emit conditional branching blocks `{ if (...) { ... } }` [tinygrad/renderer/cstyle.py:21-22]().
- **`Ops.CONST`** constants are formatted with proper casts and suffixes (`f` for floats, `ul` for unsigned long, etc.) [tinygrad/renderer/cstyle.py:25-37]().
- **`Ops.LOAD` / `Ops.STORE`** generate buffer access and assignments, optionally gated by conditionals [tinygrad/renderer/cstyle.py:57-60]().
- **`Ops.BARRIER`** emits synchronization calls like `threadgroupBarrier()` or `__syncthreads()` depending on the backend [tinygrad/renderer/cstyle.py:46]().
- **Arithmetic and Bitwise ALU ops** are rendered via `ctx.code_for_op` functions with controlled parenthesization [tinygrad/renderer/cstyle.py:64-65]().

```mermaid
flowchart TD
    UOps["Input: Linearized UOps"]
    loop_for["Iterate through UOps"]
    pattern_match["Invoke base_rewrite.match(u)"]
    matched{"Match found?"}
    render_str["Generate source string"]
    add_code["Append to kernel source"]
    continue_loop["Next UOp"]

    UOps --> loop_for --> pattern_match --> matched
    matched -- Yes --> render_str --> add_code --> continue_loop
    matched -- No --> add_code --> continue_loop
    continue_loop --> loop_for
```

Sources: [tinygrad/renderer/cstyle.py:11-77]()

---

## Device-Specific Renderers

### PTX Renderer (NVIDIA CUDA Assembly)

The `PTXRenderer` generates assembly code for NVIDIA GPUs in PTX format, an intermediate assembly language for CUDA [tinygrad/renderer/ptx.py:1-92]().

- **Instruction Mapping**: Uses a dictionary `asm_for_op` to map UOps to PTX mnemonics and templates for instructions like `rcp.approx`, `ex2.approx`, `add`, `mul`, and `setp` [tinygrad/renderer/ptx.py:18-36]().
- **Boolean Predicates**: Converts boolean comparisons and logic operations to predicate instructions suited for PTX's predicated execution [tinygrad/renderer/ptx.py:41-44]().
- **WMMA Support**: Emits `mma.sync.aligned` instructions for NVIDIA tensor cores with correct register operands [tinygrad/renderer/ptx.py:61-73]().
- **Register and Type Handling**: Uses `ctx.r` and `ctx.types` dictionaries to track registers and type suffixes [tinygrad/renderer/ptx.py:78-92]().
- **Pattern Matching**: Additional patterns upcast some unsupported half-precision ops to float32 for PTX compatibility [tinygrad/renderer/ptx.py:45-47], and handle special cases like load/stores for boolean types [tinygrad/renderer/ptx.py:48-53]().

Sources: [tinygrad/renderer/ptx.py:18-92]()

### LLVM IR Renderer

The `LLVMRenderer` outputs LLVM Intermediate Representation suited for CPUs and AMD devices [tinygrad/renderer/llvmir.py:3-107]().

- **Instruction Mapping**: Defines instruction mappings for integer, float, and comparison ops in the `lop` dictionary (e.g., `fadd`, `icmp slt`) [tinygrad/renderer/llvmir.py:70-77]().
- **AMD WMMA/MFMA**: Provides `render_wmma_amd` to emit AMD GPU specific matrix instructions, supporting different architectures like CDNA and RDNA4 and handling argument formatting [tinygrad/renderer/llvmir.py:39-68]().
- **Memory Access**: Uses `getelementptr` to compute pointers for indexed loads and stores, with proper LLVM addressing [tinygrad/renderer/llvmir.py:83-84]().
- **Conditional Loads**: Implements `Ops.LOAD` with gating masks by emitting LLVM PHI nodes to select between loaded and alternative values conditionally [tinygrad/renderer/llvmir.py:90-97]().

Sources: [tinygrad/renderer/llvmir.py:38-107]()

### WGSL Renderer (WebGPU Shading Language)

The `WGSLRenderer` emits code compliant with the WebGPU shading language, inheriting from `CStyleLanguage` [tinygrad/renderer/wgsl.py:56-124]().

- **Packed Data Support**: Since WGSL requires strict alignment and does not natively support smaller types packed in arrays, `packed_load` and `packed_store` implement load-modify-write loops on 32-bit words with atomic masking [tinygrad/renderer/wgsl.py:15-30]().
- **Atomic Operations**: Uses `atomicAnd` and `atomicAdd` to simulate safe modifies on packed bytes in shared or workgroup memory [tinygrad/renderer/wgsl.py:89-91]().
- **Type Mapping**: Maps tinygrad's `DType` system to WGSL types, handling booleans, integers, floats, and half precision [tinygrad/renderer/wgsl.py:65-66]().

Sources: [tinygrad/renderer/wgsl.py:15-99]()

### NIR Renderer (Mesa GPU IR)

The `NIRRenderer` leverages Mesa's `nir` library via ctypes to produce driver-level GPU intermediate representations [tinygrad/renderer/nir.py:4-91]().

- **Binding to Mesa**: Uses ctypes wrappers around Mesa's NIR builder API for instruction creation and manipulation [tinygrad/renderer/nir.py:11-59]().
- **ALU Ops**: Maps tinygrad's UOps to NIR ALU opcodes like `iadd`, `fmul`, or comparison ops [tinygrad/renderer/nir.py:19-24]().
- **Memory Intrinsics**: Emits `nir_intrinsic_load_global` or `nir_intrinsic_store_shared` instructions depending on address space [tinygrad/renderer/nir.py:84-91]().

Sources: [tinygrad/renderer/nir.py:4-91]()

---

## Native ISA Renderers and AMD DSL/ELF Pipeline

### AMD DSL/ELF Renderer

For AMD GPUs, native assembly code can be generated using a Domain Specific Language (DSL) and compiled into ELF executables via `assemble_linear` [tinygrad/renderer/amd/elf.py:15-116]().

- **Python DSL for Assembly**: Modules such as `tinygrad.renderer.amd.dsl` define types like `Reg` and instructions enabling programmatic assembly generation [extra/gemm/gemm_mxfp4.py:2-22]().
- **Kernel Descriptor Packing**: `assemble_linear` scans the program sink for metadata, counts maximum VGPRs/SGPRs/AccVGPRs, calculates LDS and scratch sizes, and packs the HSA kernel descriptor (`llvm_amdhsa_kernel_descriptor_t`) with appropriate resource registers (`compute_pgm_rsrc1`, `compute_pgm_rsrc2`, `compute_pgm_rsrc3`) [tinygrad/renderer/amd/elf.py:18-86]().
- **ELF Packaging**: Packs `.text`, `.rodata`, and `.strtab` sections into an ELF binary using `libc.Elf64_Ehdr` and `libc.Elf64_Shdr` structures [tinygrad/renderer/amd/elf.py:88-116]().

```mermaid
flowchart TD
    DSL["AMD DSL (tinygrad.renderer.amd.dsl)"]
    Scan["Scan Sink for Metadata & Regs"]
    KdPack["Pack HSA Kernel Descriptor"]
    ElfPack["Pack ELF Binary (.text, .rodata)"]
    HW["AMD GPU Execution"]

    DSL --> Scan --> KdPack --> ElfPack --> HW
```

Sources: [tinygrad/renderer/amd/elf.py:15-116](), [extra/gemm/gemm_mxfp4.py:2-22]()

---

## Python Emulator (`PythonProgram`)

The `PythonProgram` class implements a reference emulator for UOps to test correctness and verify semantics [tinygrad/runtime/ops_python.py:47-121]().

- **Initialization**: Parses ELF binaries or accepts raw lists of UOps [tinygrad/runtime/ops_python.py:48-52]().
- **SIMT Warp Simulation**: Iterates over warp threads and global index ranges, simulating execution masks for conditional control flow (`IF`, `ENDIF`, `BACKEDGE`, `END`) [tinygrad/runtime/ops_python.py:54-81]().
- **Memory Model**: Uses Python `bytearray` and `memoryview` objects to simulate device buffers, handling element bitcasting and scalar conversions on load/store [tinygrad/runtime/ops_python.py:17-33, 97-110]().
- **Tensor Core Emulation**: Supports tensor core operations by mapping fragments to multi-thread matrix multiplication [tinygrad/runtime/ops_python.py:34-46]().

```mermaid
flowchart TD
    Init["Load UOps or ELF (PythonProgram.__init__)"]
    WarpSim["Loop over warp threads and global indices"]
    ExecLoop["Instruction dispatch per UOp"]
    LoadStore["Memory load/store with bounds/bitcast checks"]
    ALUExec["Execute ALU operations"]
    ControlFlow["IF/ENDIF, END, BACKEDGE handling"]
    TensorCore["Tensor Core fragment emulation"]
    Result["Return results to caller"]

    Init --> WarpSim --> ExecLoop
    ExecLoop --> LoadStore
    ExecLoop --> ALUExec
    ExecLoop --> ControlFlow
    ExecLoop --> TensorCore
    ExecLoop --> WarpSim
    WarpSim --> Result
```

Sources: [tinygrad/runtime/ops_python.py:47-121]()

---

## Technical Summary Table

| Renderer Class | Target Output | Key Mechanism | Special Features |
| :--- | :--- | :--- | :--- |
| `CStyleLanguage` | C-like Source (OpenCL, CUDA, Metal, Clang) | PatternMatcher `base_rewrite` | Broad backend support via subclasses |
| `PTXRenderer` | NVIDIA PTX Assembly | `asm_for_op` dict and pattern matcher | Predicated execution & WMMA support |
| `LLVMRenderer` | LLVM IR | Instruction map and patterns | AMD MFMA/WMMA intrinsic calls |
| `WGSLRenderer` | WebGPU Shading Language | Packed memory ops and atomics | Packed bytes/hword writes with `atomicAnd` |
| `NIRRenderer` | Mesa NIR IR | ctypes bindings to `mesa` | Integrates with Linux GPU driver pipelines |
| `PythonProgram` | Python emulation | Interpreter loop on UOps | Warp SIMT execution for testing and debugging |
| `ISARenderer` (AMD/x86) | Native Machine Code / ELF | Python DSL & ELF packager | Direct hardware instructions & kernel descriptors |

Sources: [tinygrad/renderer/__init__.py:63-84](), [tinygrad/renderer/cstyle.py:11-77](), [tinygrad/renderer/ptx.py:18-92](), [tinygrad/renderer/llvmir.py:38-107](), [tinygrad/renderer/wgsl.py:15-99](), [tinygrad/renderer/nir.py:4-91](), [tinygrad/runtime/ops_python.py:47-121](), [tinygrad/renderer/amd/elf.py:15-116]()

---

# Page: JIT Compilation and Execution

# JIT Compilation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)

</details>



The Just-In-Time (JIT) compilation and execution system in tinygrad is designed to efficiently capture sequences of tensor operations during Python function calls, enabling replay of precompiled computation graphs directly on hardware backends. This reduces Python overhead by recording kernel launches (as UOps) during execution and replaying them without repeating graph construction, compilation, and scheduling steps.

This page provides a high-level overview of the JIT processes: capturing, batching, execution, and support for dynamic, symbolic shapes. Details of each component are available in the dedicated child pages linked below.

---

## The JIT Lifecycle

tinygrad’s JIT system revolves around the `TinyJit` decorator, which manages a three-phase lifecycle to amortize compilation overhead and optimize execution:

| Phase    | `cnt` Value | Description                                                                                   |
|----------|-------------|-----------------------------------------------------------------------------------------------|
| **Warmup** | 0           | The decorated function runs normally; kernels compile as needed and cache without graph capture. |
| **Capture**| 1           | The system sets `capturing=True` to intercept kernel launches, appending kernel UOps to the JIT cache (`_jit_cache`). |
| **Replay** | ≥ 2          | The cached graph replays on subsequent calls through the `GraphRunner`, updating buffer pointers and symbolic parameters without recompiling. |

At capture time, kernel launches recorded via `run_linear()` are collected into the JIT cache. This cached graph is then linked and optimized by the `jit_lower()` lowering function [tinygrad/engine/jit.py:25-37](). Replay reuses this graph directly, eliminating both kernel compilation and graph scheduling overhead.

### JIT Lifecycle Diagram: Mapping Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Python Function Call"]
        B["Tracing & Capture (capturing=True)"]
        C["Graph Batching & Replay (cnt≥2)"]
        D["Hardware Kernel Execution"]
    end

    subgraph "Code Entity Space"
        A --> TJ["_TinyJit.__call__()"]
        TJ -->|cnt=1| CAP["capturing context in tinygrad/engine/realize.py"]
        CAP --> RL["run_linear(): append kernels to cache"]
        RL --> JC["CapturedJit instance stored in _TinyJit.captured"]

        JC -->|cnt≥2| JL["jit_lower() replaces linear graph with PARAMS"]
        JL --> GC["compile_linear() compiles lowered graph"]
        GC --> GR["CapturedJit.__call__() runs linear graph"]
        GR --> HW["Device runtime launches kernels on hardware"]
    end
```

Sources: [tinygrad/engine/realize.py:7-13](), [tinygrad/engine/jit.py:24-37](), [tinygrad/engine/jit.py:66-78]()

---

## Graph Batching and Optimization

tinygrad batches consecutive kernels into device-native execution graphs to reduce overhead and improve throughput during JIT replay:

- **Batching Process:** After capture, kernels are iterated and grouped by device and kernel compatibility. Batching limits are controlled by flags like `JIT` and `JITBEAM`.
- **Device-Specific Graph Backends:** These batched graphs are rendered or executed using device-native command libraries:
  - **MetalGraph**: Uses Apple's Indirect Command Buffers (ICB) on Metal [tinygrad/runtime/ops_metal.py:102-108]().
  - **CUDAGraph**: Leverages CUDA Graphs on NVIDIA GPUs [tinygrad/runtime/ops_cuda.py:24-45]().
  - **HCQGraph & Queues**: The HCQ2 framework batches commands directly for AMD (via `AMDComputeQueue` [tinygrad/runtime/ops_amd.py:87-107]()) and Qualcomm (`QCOMComputeQueue` [tinygrad/runtime/ops_qcom.py:58-74]()) hardware, plus NVIDIA (`NVQueue` [tinygrad/runtime/ops_nv.py:103-115]()).
- **Dependency Tracking:** The runtime tracks buffer dependencies via command queues and fences to correctly order commands and avoid conflicts during batched execution [tinygrad/runtime/support/hcq2.py:7-13]().

This staging reduces the overhead of multiple small kernel dispatches, enabling bulk submission to hardware, which can improve performance significantly.

### Graph Batching Flowchart: Kernel Iteration and Batch Formation

```mermaid
flowchart TD
    L["Input: linear UOp list (captured kernels)"] --> I["Iterate over calls in linear.src"]
    I --> CHK["Is kernel graphable? (Prog/Copy on same device)"]
    CHK -- No --> APP["Append kernel directly to execution queue"]
    CHK -- Yes --> BCHK["Can kernel be added to current batch?"]
    BCHK -- No --> FLUSH["flush_batch(): finalize current batch execution call"]
    BCHK -- Yes --> ADDB["Add kernel to current batch"]
    FLUSH --> I
    ADDB --> I
    I --> ENDFLUSH["flush last batch after loop"]
    ENDFLUSH --> OUT["Return replaced linear UOp with batched kernels"]
```

Sources: [tinygrad/runtime/ops_nv.py:103-115](), [tinygrad/runtime/ops_cuda.py:24-45](), [tinygrad/runtime/support/hcq2.py:7-13](), [tinygrad/runtime/ops_amd.py:87-107](), [tinygrad/runtime/ops_qcom.py:58-74]()

---

## The Runner System

The execution abstraction layer consists of runners responsible for:

- **Executing the JIT Graph:** `CapturedJit.__call__()` drives the replay of a captured and lowered kernel graph [tinygrad/engine/jit.py:66-78](). It manages runtimes per call, handles input buffers, applies substitutions for symbolic parameters, and executes via `run_linear()` [tinygrad/engine/jit.py:76-76]().
- **Device Runtimes:** The system utilizes different runtime classes per hardware:
  - For CPUs: `CPUProgram` handles native execution of compiled LLVM or JITed code [tinygrad/runtime/ops_cpu.py:15-54]().
  - For GPUs: Queues such as `CUDAQueue` [tinygrad/runtime/ops_cuda.py:32-59](), `AMDComputeQueue` [tinygrad/runtime/ops_amd.py:87-107](), `NVQueue` [tinygrad/runtime/ops_nv.py:103-115](), and `QCOMComputeQueue` [tinygrad/runtime/ops_qcom.py:58-74]() manage kernel submission and synchronization.
- **Memory Optimization:** The `memory_plan_rewrite()` pass optimizes buffer allocation for minimized memory footprint across JIT runs [tinygrad/engine/jit.py:32-32]().

Through this layered abstraction, tinygrad achieves backend-agnostic kernel execution with hardware-specific optimizations encapsulated in device runtimes and queues.

### Runner System Class Diagram: Components and Relationships

```mermaid
classDiagram
    class CapturedJit {
      +ret: Any
      +_linear: UOp
      +expected_names: list
      +__call__(input_uops, var_vals)
      +free_intermediates()
    }
    class AMDComputeQueue {
      +pkt3(cmd, *vals)
      +wreg(reg, *args, **kwargs)
    }
    class NVQueue {
      +nvm(subc, mthd, *vals, typ)
      +sem(addr, value, **flags)
      +wait(signal, value)
      +signal(signal, value)
    }
    class QCOMComputeQueue {
      +cmd(opcode, *vals)
      +reg(reg, *vals)
      +signal(signal, value)
      +wait(signal, value)
    }
    class CUDAQueue {
      +stream: UOp
    }
    class CPUProgram {
      +_load(lib, base)
      +__init__(dev, obj)
      +__call__(*args, global_size, local_size, wait, timeout)
    }

    HWQueue <|-- AMDComputeQueue
    HWQueue <|-- NVQueue
    HWQueue <|-- QCOMComputeQueue
    HWQueue <|-- CUDAQueue
    Program <|-- CPUProgram
```

Sources: [tinygrad/engine/jit.py:50-78](), [tinygrad/runtime/ops_cpu.py:15-54](), [tinygrad/runtime/ops_cuda.py:32-59](), [tinygrad/runtime/ops_amd.py:87-107](), [tinygrad/runtime/ops_nv.py:103-115](), [tinygrad/runtime/ops_qcom.py:58-74]()

---

## Dynamic Shapes and Symbolic Variables

tinygrad’s JIT supports dynamic input shapes using symbolic variables (`Variable` objects), enabling reuse of captured graphs for inputs that vary in size:

- **Symbolic Variable Binding:** Variables track symbolic expressions representing variable dimensions, bound to concrete integers via the `var_vals` mapping supplied at runtime [tinygrad/engine/jit.py:66-76]().
- **Parametrization in Lowering:** During lowering (`jit_lower()`), input buffers are replaced by `Ops.PARAM` nodes indexed by slot, enabling the kernel graph to refer to input buffers abstractly rather than concretely [tinygrad/engine/jit.py:28-29]().
- **Unbinding Variables:** Input variables that change every call are unbound so they can be read dynamically from `var_vals` at every JIT invocation [tinygrad/engine/jit.py:30-31]().
- **Symbolic Expression Resolution:** The `sym_infer()` function resolves symbolic expressions into integer values using the current environment, facilitating execution dimension calculations [tinygrad/engine/realize.py:41-41]().

This infrastructure allows tinygrad’s JIT to efficiently run models with varying batch sizes and shapes without recompiling or recapturing kernels repeatedly.

Sources: [tinygrad/engine/jit.py:28-31](), [tinygrad/engine/jit.py:66-76](), [tinygrad/engine/realize.py:41-41]()

---

## Performance Tuning and Debugging

tinygrad exposes several environment variables and debugging flags for controlling and inspecting the JIT compilation and execution pipeline:

| Variable       | Purpose                                                                                        |
|----------------|------------------------------------------------------------------------------------------------|
| `JIT`          | Controls JIT execution and capturing behavior.                                                 |
| `JITBEAM`      | Enables BEAM search for kernel-level optimization during JIT lowering [tinygrad/engine/jit.py:35-35]() |
| `DEBUG`        | Logging verbosity; values `>= 2` show detailed JIT execution and kernel timing info [tinygrad/engine/realize.py:69-70]() |
| `PROFILE`      | Enables detailed profiling of JIT kernel execution, including timing and memory stats [tinygrad/engine/realize.py:69-70]() |

Profiling events collected during JIT replay allow analysis of kernel run times, memory bandwidth, and execution order, facilitating tuning and performance troubleshooting.

Sources: [tinygrad/engine/jit.py:35-35](), [tinygrad/engine/realize.py:62-101]()

---

# See Also

- [TinyJit Decorator](#6.1) — Detailed three-phase JIT lifecycle: warmup, capture, optimized execution, including `CapturedJit`, `jit_lower`, and the precompiled function system in `tinygrad/function.py`.
- [Graph Batching and Optimization](#6.2) — Techniques for batching kernels into device-native graphs to reduce overhead and improve performance. Covers MetalGraph, CUDAGraph, HCQ batching, and cross-device coordination.
- [Runner System](#6.3) — Execution abstraction in `tinygrad/engine/realize.py`: `compile_linear`, `link_linear`, `run_linear`, `ExecContext`, buffer copies, transfers, and timing.
- [Dynamic Shapes and Symbolic Variables](#6.4) — Handling of variable tensor dimensions and symbolic expressions in the JIT system via `Variable`, `sym_infer`, and symbolic ops. Includes testing and schedule caching.

---

This high-level overview presents the core flow and components of tinygrad’s JIT compilation and execution, illustrating how kernels are captured in Python, lowered into parametric graphs, batched for device-specific execution, and replayed efficiently with shape dynamism. For implementation details and usage patterns, the linked child pages provide comprehensive coverage.

Sources:  
[tinygrad/engine/jit.py:1-183](), [tinygrad/engine/realize.py:1-299](), [tinygrad/runtime/support/hcq2.py:1-559]()

---

# Page: TinyJit Decorator

# TinyJit Decorator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)

</details>



The TinyJit decorator implements a specialized just-in-time (JIT) compilation lifecycle that enables efficient capturing, optimizing, and execution of computational graphs within tinygrad. It manages a **three-phase JIT lifecycle** — *warmup*, *capture*, and *optimized execution* — to progressively build and reuse precompiled kernels, minimizing runtime overhead through graph transformations and buffer management.

This page provides a comprehensive technical explanation of the TinyJit decorator, focusing on:
- The lifecycle phases and their data flow
- The `CapturedJit` class that represents the captured and optimized JIT graph (`tinygrad/engine/jit.py`)
- The `jit_lower` function that transforms the captured graph for lowered compilation (`tinygrad/engine/jit.py`)
- The integration and role of the precompiled function system located in `tinygrad/function.py`

---

## Three-Phase JIT Lifecycle

The core of TinyJit's design is a controlled transition over multiple calls to the decorated function, tracked by an internal `cnt` counter in `_TinyJit` [tinygrad/engine/jit.py:102-122](). The lifecycle phases are:

| Phase       | Call Count | Internal State (`cnt`) | Behavior                                              | Purpose                                                  |
|-------------|------------|-----------------------|-------------------------------------------------------|----------------------------------------------------------|
| **Warmup**  | 1          | 0                     | Run function normally with kernel optimization configuration | Allow kernel resource allocation without capturing kernels |
| **Capture** | 2          | 1                     | Run with kernel launches intercepted and collected, tracking inputs, pruning kernels, and running memory planning optimizations | Capture kernel calls as UOp linear graphs, build parameter substitution maps |
| **Replay**  | 3+         | ≥2                    | Run precompiled captured graph using the `CapturedJit` object for fast replay with input buffer remapping | Fast kernel replay avoiding re-compilation and scheduling |

### Lifecycle State Diagram

```mermaid
stateDiagram-v2
    [*] --> Warmup: "cnt=0 (first call)"

    state Warmup {
        [*] --> ExecuteFunction: "Run user function normally"
        ExecuteFunction --> RealizeParams: "Realize parameters"
        RealizeParams --> [*]
    }
    
    Warmup --> Capture: "cnt=1 (second call)"

    state Capture {
        [*] --> RunAndCapture: "Run function & record UOp linear graph"
        RunAndCapture --> ExtractInputs: "Track input UOps via _prepare_jit_inputs"
        ExtractInputs --> MemoryPlanRewrite: "Apply memory_plan_rewrite optimization"
        MemoryPlanRewrite --> CompileLinear: "Compile linear via jit_lower"
        CompileLinear --> [*]
    }

    Capture --> Replay: "cnt≥2 (subsequent calls)"

    state Replay {
        [*] --> ValidateExpectedInputs: "Validate inputs match expected"
        ValidateExpectedInputs --> UpdateInputBuffers: "Handle aliased inputs / staging copies"
        UpdateInputBuffers --> RunLinear: "Run cached CapturedJit via run_linear"
        RunLinear --> [*]
    }

    Replay --> Replay: "Fast repeated execution without capture"
```

Sources: [tinygrad/engine/jit.py:1-122](), [tinygrad/engine/realize.py:1-12]()

---

## The TinyJit Class and CapturedJit

The main decorator class `_TinyJit` orchestrates the three-phase lifecycle transparently for the wrapped Python function. It tracks kernel launches, manages input/output buffers, and caches optimized kernel graphs [tinygrad/engine/jit.py:102-122]().

### Key Classes and Methods

- `_TinyJit`: Manages invocation counts (`cnt`), stores `captured` state (`CapturedJit`), and handles fallback execution or replay [tinygrad/engine/jit.py:102-122]().
- `CapturedJit`: Holds the optimized `_linear` UOp graph, expected names, input info, and aliased linears cache [tinygrad/engine/jit.py:50-80]().
- `__call__`: Handles aliased input detection, staging buffer creation, and invocation of `run_linear` [tinygrad/engine/jit.py:66-78]().

### Relationships and Code Entity Mapping

```mermaid
classDiagram
    class "_TinyJit" {
        +fxn: Callable
        +captured: CapturedJit | None
        +cnt: int
        +prune: bool
        +__call__(*args, **kwargs)
        +reset()
    }

    class "CapturedJit" {
        +ret: Any
        +_linear: UOp
        +expected_names: list[int|str]
        +expected_input_info: list
        +_linears: dict
        +__call__(input_uops, var_vals)
        +free_intermediates()
    }

    class "jit_lower" {
        +jit_lower(linear, held_bufs, input_uops, input_vars) UOp
    }

    class "run_linear" {
        +run_linear(linear, var_vals, input_uops, jit)
    }

    _TinyJit --> CapturedJit: "creates during capture (cnt=1)"
    CapturedJit --> jit_lower: "lowers via jit_lower() in jit.py"
    CapturedJit --> run_linear: "executes via run_linear() in realize.py"
```

Sources: [tinygrad/engine/jit.py:24-80](), [tinygrad/engine/jit.py:102-122]()

---

## JIT Lowering: The `jit_lower` Function

`jit_lower(linear:UOp, held_bufs:set[UOp], input_uops:list[UOp], input_vars:dict[str, int]) -> UOp` transforms the captured JIT UOp graph into device-executable form [tinygrad/engine/jit.py:24-37]() and performs:

- **Parameter parametrization**: Maps each input buffer UOp to a `PARAM` UOp with the correct slot index [tinygrad/engine/jit.py:28-29]().
- **Variable unbinding**: Unbinds input variables so they can change every call and be read from `var_vals` [tinygrad/engine/jit.py:30-31]().
- **Memory Planning**: Applies `memory_plan_rewrite()` to optimize buffer allocation and reuse [tinygrad/engine/jit.py:32]().
- **Scratch allocation**: Replaces unheld buffers with scratch allocations [tinygrad/engine/jit.py:33-34]().
- **Compilation**: Lowers and compiles via `compile_linear()` [tinygrad/engine/jit.py:35]().

Sources: [tinygrad/engine/jit.py:24-37]()

---

## Precompiled Function System in `tinygrad/function.py`

In addition to `TinyJit`, tinygrad provides a function-level precompiled system (`@function`) to capture and optimize UOp graphs for explicit function calls [tinygrad/function.py:39-113]().

### Overview and Data Flow

- Functions are decorated with `@function`, which wraps execution to record a UOp computation graph [tinygrad/function.py:50-72]().
- Implicit inputs (caller-owned storage buffers accessed during function execution) are detected using a `PatternMatcher` (`pm_ctx`) and added to the parameter list [tinygrad/function.py:9-25]().
- `renumber_invalid_outputs` cleans up scratch buffers [tinygrad/function.py:33-36]().
- The graph is finalized via `UOp.call_with_outputs` with `precompile=True` [tinygrad/function.py:89-90]().

### Precompiled Function Pipeline

```mermaid
graph TD
    A["_function.__call__"] --> B["Execute wrapped fxn"]
    B --> C["Extract return Tensor UOp (uret)"]
    C --> D["Substitute explicit parameters"]
    D --> E["pm_ctx PatternMatcher detects implicit storage"]
    E --> F["renumber_invalid_outputs"]
    F --> G["UOp.call_with_outputs(precompile=True)"]
```

Sources: [tinygrad/function.py:9-113]()

---

## Summary Diagram: Code Entity Mapping

```mermaid
graph TD
    "UserFunction"["User Python Function"] -->|"decorated with"| "_TinyJit (engine/jit.py)"
    "_TinyJit" -->|"captures and lowers via"| "jit_lower (engine/jit.py)"
    "jit_lower" -->|"calls"| "compile_linear (engine/realize.py)"
    "_TinyJit" -->|"returns"| "CapturedJit (engine/jit.py)"
    "CapturedJit" -->|"executes via"| "run_linear (engine/realize.py)"
    "UserFunctionAlt"["User Function"] -->|"decorated with"| "function (function.py)"
    "function" -->|"uses"| "pm_ctx (function.py)"
    "function" -->|"calls"| "UOp.call_with_outputs"
```

Sources: [tinygrad/engine/jit.py:24-78](), [tinygrad/engine/jit.py:102-122](), [tinygrad/function.py:9-113]()

---

# Page: Graph Batching and Optimization

# Graph Batching and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/hcq1/__init__.py](extra/hcq1/__init__.py)
- [extra/hcq1/graph.py](extra/hcq1/graph.py)
- [extra/hcq1/hcq.py](extra/hcq1/hcq.py)
- [extra/hcq1/ops_amd_old.py](extra/hcq1/ops_amd_old.py)
- [extra/hcq1/ops_rdma.py](extra/hcq1/ops_rdma.py)
- [extra/hcq1/remote.py](extra/hcq1/remote.py)
- [extra/hcq1/test_hcq_graph.py](extra/hcq1/test_hcq_graph.py)
- [extra/perfetto/to_perfetto.py](extra/perfetto/to_perfetto.py)
- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)

</details>



Graph batching and optimization in tinygrad consolidates multiple kernel executions and data transfers into device-native command buffers and hardware queues (`HWQueue`), minimizing host-to-device interaction overhead and maximizing throughput [tinygrad/runtime/support/hcq2.py:58-86](). This system captures, lowers, and replays sequences of operations as single execution units across backends such as Metal, CUDA, AMD, and Qualcomm.

---

## Purpose and Overview

Executing kernels individually introduces significant host driver overhead, latency, and missed scheduling opportunities on modern accelerators. Graph batching and command queue submission bundle multiple dispatches into a single command buffer or submission packet. 

Key capabilities include:
- **Reduced Launch Overhead:** Batching kernel dispatches into hardware queues (`HWQueue`) or indirect command buffers reduces host-driver roundtrips [tinygrad/runtime/support/hcq2.py:58-86]().
- **Hardware-Level Scheduling:** Submitting structured instruction packets (e.g., PM4 packets on AMD [tinygrad/runtime/ops_amd.py:96](), Type-7 packets on Qualcomm [tinygrad/runtime/ops_qcom.py:60](), or method rings on NVIDIA [tinygrad/runtime/ops_nv.py:109]()) lets the GPU scheduler optimize execution order.
- **Symbolic Argument Patching:** JIT-compiled graphs patch buffer addresses and kernel arguments dynamically without requiring full re-compilation [tinygrad/runtime/support/hcq2.py:98-110]().
- **Multi-Device Coordination:** Synchronization primitives like timeline semaphores and fences coordinate work across multi-GPU or distributed hardware setups [tinygrad/runtime/support/hcq2.py:50-86]().

Sources: [tinygrad/runtime/support/hcq2.py:50-86](), [tinygrad/runtime/ops_amd.py:96](), [tinygrad/runtime/ops_nv.py:109](), [tinygrad/runtime/ops_qcom.py:60]()

---

## Graph and Queue Lowering Pipeline

### JIT Lowering and Queue Encoding

During JIT capture and lowering, linear sequences of operations are processed through `jit_lower` in `tinygrad/engine/jit.py:25-37`, where input buffers and variables are parameterized, memory planning is applied, and the program graph is compiled [tinygrad/engine/jit.py:25-37]().

For backends utilizing Hardware Command Queues (`HCQ`), submit sinks are matched via pattern matchers (such as `Compiled.pm_encode` in `tinygrad/runtime/ops_null.py:59-62` or backend-specific equivalents) to encode high-level queue operations into low-level command buffers.

**Graph Lowering & Queue Encoding Flow**

```mermaid
graph TB
  JL["jit_lower()<br/>(tinygrad/engine/jit.py:25)"] --> Subsitute["Substitute params & unbind vars<br/>(tinygrad/engine/jit.py:28-31)"]
  Subsitute --> MemPlan["memory_plan_rewrite()<br/>(tinygrad/engine/jit.py:32)"]
  MemPlan --> Compile["compile_linear()<br/>(tinygrad/engine/jit.py:35)"]
  Compile --> Encode["HCQ / HWQueue Encode<br/>(tinygrad/runtime/support/hcq2.py:58)"]
  Encode --> Submit["Device Submit / Ring Push"]
```

Sources: [tinygrad/engine/jit.py:25-37](), [tinygrad/runtime/support/hcq2.py:58-62](), [tinygrad/runtime/ops_null.py:59-62]()

---

## Hardware Command Queues (HCQ) Framework

The core abstraction for direct hardware control is implemented in `tinygrad/runtime/support/hcq2.py` via `HWQueue` and related command helpers [tinygrad/runtime/support/hcq2.py:58-86]().

### Key HCQ Classes and Functions

- `HCQInfo` [tinygrad/runtime/support/hcq2.py:17-26](): Dataclass holding device specifications, kernel lists, estimates, and execution slots for HCQ batches.
- `make_submit` [tinygrad/runtime/support/hcq2.py:58-61](): Constructs a submission UOp binding a queue instance to specific commands and dependency UOps.
- `timeline` and `timeline_value` [tinygrad/runtime/support/hcq2.py:50-51](): Allocates and reads timeline semaphore counters used for synchronization across queues.
- `patch` [tinygrad/runtime/support/hcq2.py:98-110](): Patches runtime buffer addresses and variable values directly into command buffer memory views.

**HCQ Timeline & Fencing Architecture**

```mermaid
graph LR
  subgraph "Queue Execution"
    Submit["make_submit() (hcq2.py:58)"] --> TimelineBump["timeline().index(1).store(val) (hcq2.py:84)"]
    TimelineBump --> Fence["hcq_fence() Polling Loop (hcq2.py:71)"]
  end
  Fence --> Rearm["Rearm Queue Slots (hcq2.py:80)"]
```

Sources: [tinygrad/runtime/support/hcq2.py:17-110]()

---

## Device-Specific Queue Implementations

Different hardware backends subclass `HWQueue` and implement device-specific packet generation and submission logic.

### 1. AMD (`AMDComputeQueue`)
Implemented in `tinygrad/runtime/ops_amd.py:87-107`, `AMDComputeQueue` pushes PM4 packet streams into a ring buffer. It manages shader registers (`wreg`), packet-3 dispatches (`dispatch_packet`), and doorbell ringing via `amd_push` [tinygrad/runtime/ops_amd.py:54-61]().

### 2. NVIDIA (`NVQueue`)
Implemented in `tinygrad/runtime/ops_nv.py:103-115`, `NVQueue` issues pushbuffer methods (`nvm`) and manages semaphore wait/signal operations (`sem`, `wait`, `signal`) for CUDA/NV drivers [tinygrad/runtime/ops_nv.py:109-115]().

### 3. Qualcomm (`QCOMComputeQueue`)
Implemented in `tinygrad/runtime/ops_qcom.py:58-91`, `QCOMComputeQueue` issues CP Type-7 (`cmd`) and Type-4 (`reg`) packets, handles adreno register configuration (`qreg`), cache flushes, and kernel argument layout [tinygrad/runtime/ops_qcom.py:60-91]().

### 4. Metal (`MetalQueue`)
Implemented in `tinygrad/runtime/ops_metal.py:89-108`, Metal uses indirect command buffers (`ICB`) and Objective-C message dispatch (`mtl_msg`, `mtl_send`) to encode and run command sequences [tinygrad/runtime/ops_metal.py:93-108]().

**Backend Dispatch Entity Mapping**

```mermaid
graph TB
  subgraph "Unified HCQ / JIT Layer"
    GR["GraphRunner / JIT Execution<br/>(tinygrad/engine/jit.py)"]
  end

  subgraph "Device-Specific HWQueue Implementations"
    AMD["AMDComputeQueue<br/>(tinygrad/runtime/ops_amd.py:87)"]
    NV["NVQueue<br/>(tinygrad/runtime/ops_nv.py:103)"]
    QCOM["QCOMComputeQueue<br/>(tinygrad/runtime/ops_qcom.py:58)"]
    MTL["MetalQueue<br/>(tinygrad/runtime/ops_metal.py)"]
  end

  GR --> AMD
  GR --> NV
  GR --> QCOM
  GR --> MTL
```

Sources: [tinygrad/runtime/ops_amd.py:87-107](), [tinygrad/runtime/ops_nv.py:103-115](), [tinygrad/runtime/ops_qcom.py:58-91](), [tinygrad/runtime/ops_metal.py:89-108]()

---

## Summary of Key Classes and Functions

| System Name | Code Entity | Role / Description |
|---|---|---|
| HCQ Submitter | `make_submit` [tinygrad/runtime/support/hcq2.py:58]() | Creates command submission UOp bound to a queue |
| Address Patcher | `patch` [tinygrad/runtime/support/hcq2.py:98]() | Patches runtime buffer addresses and values into command blobs |
| AMD Queue | `AMDComputeQueue` [tinygrad/runtime/ops_amd.py:87]() | Manages PM4 packets, ring pointers, and doorbells on AMD |
| NVIDIA Queue | `NVQueue` [tinygrad/runtime/ops_nv.py:103]() | Manages pushbuffer methods and semaphores on NVIDIA |
| Qualcomm Queue | `QCOMComputeQueue` [tinygrad/runtime/ops_qcom.py:58]() | Manages CP Type-7/4 packets on Adreno GPUs |
| Metal Queue | `mtl_run` [tinygrad/runtime/ops_metal.py:101]() | Executes indirect command buffers on Metal |

Sources: [tinygrad/runtime/support/hcq2.py:58](), [tinygrad/runtime/support/hcq2.py:98](), [tinygrad/runtime/ops_amd.py:87](), [tinygrad/runtime/ops_nv.py:103](), [tinygrad/runtime/ops_qcom.py:58](), [tinygrad/runtime/ops_metal.py:101]()

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/llama_kernels/fused_ce/__init__.py](extra/llama_kernels/fused_ce/__init__.py)
- [test/runtime/test_assign.py](test/runtime/test_assign.py)
- [test/runtime/test_edgecases.py](test/runtime/test_edgecases.py)
- [test/runtime/test_llama_kernels.py](test/runtime/test_llama_kernels.py)
- [test/runtime/test_setitem.py](test/runtime/test_setitem.py)
- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)

</details>



## Purpose and Scope

The Runner System in tinygrad is the execution abstraction layer responsible for transforming scheduled computation graphs (`Ops.LINEAR`) into concrete hardware execution commands [tinygrad/engine/realize.py:1-12](). It manages the entire runtime lifecycle—including kernel compilation, graph linking, device queue dispatch, buffer copies and view unwrapping, execution timing, and statistics tracking across multiple device backends (such as AMD, NVIDIA, Qualcomm, Metal, CPU, and others).

This page details the implementation, data structures, and data flow found in `tinygrad/engine/realize.py`, `tinygrad/engine/jit.py`, and `tinygrad/runtime/support/hcq2.py`.

---

## 1. Core Lifecycle Functions: compile_linear, link_linear, and run_linear

The realization and execution of computation graphs flow through three primary stages: compilation, linking, and running.

### 1.1 compile_linear
- **Compilation Entrypoint**: Transforms a high-level linear graph (`Ops.LINEAR`) into compiled programs ready for hardware execution [tinygrad/engine/jit.py:35-35]().
- **Parameterization**: Replaces input buffers with parameter nodes (`Ops.PARAM`) and prepares memory plans [tinygrad/engine/jit.py:28-34]().
- **Lowering**: Uses `to_program()` and caching mechanisms to generate target-specific executables [tinygrad/engine/realize.py:11-11]().

### 1.2 link_linear
- **Linking**: Prepares and links compiled kernels and staging buffers, handling aliased inputs and staging allocations before execution [tinygrad/engine/jit.py:70-72]().
- **Auxiliary Handling**: Resolves `HCQInfo` structures and multi-device coordination metadata [tinygrad/runtime/support/hcq2.py:17-26]().

### 1.3 run_linear
- **Execution**: Dispatches the linked linear graph using an `ExecContext` to manage runtime state, input variables, and dynamic shape bindings [tinygrad/engine/realize.py:61-102]().
- **Dispatch & Tracking**: Resolves kernel arguments via `get_call_kernel_args()` [tinygrad/engine/realize.py:17-22](), dispatches commands to device queues, and updates profiling statistics via `track_stats()` [tinygrad/engine/realize.py:61-68]().

### Diagram: Lifecycle Flow Entity Mapping

```mermaid
graph TD
    subgraph "Code Entity Space"
        Linear["UOp(Ops.LINEAR)"]
        Compile["compile_linear(linear, beam, input_uops, cache)"]
        Link["link_linear(linear)"]
        Run["run_linear(linear, var_vals, input_uops, jit)"]
        Ctx["ExecContext"]
        KernelArgs["get_call_kernel_args(call, prg, devs)"]
        Stats["track_stats(ctx, call, st, ets)"]

        Linear --> Compile
        Compile --> Link
        Link --> Run
        Run --> Ctx
        Run --> KernelArgs
        Run --> Stats
    end
```
Sources: [tinygrad/engine/realize.py:16-102](), [tinygrad/engine/jit.py:29-76]()

---

## 2. Execution Context (`ExecContext`)

During execution, `run_linear()` relies on an execution context (`ExecContext`) to maintain state across kernel launches [tinygrad/engine/realize.py:61-102]().

- **Variable Bindings**: Maps symbolic variable expressions (`var_vals`) to concrete integer values [tinygrad/engine/realize.py:66-90]().
- **Input Tracking**: Manages `input_uops` representing real underlying `Buffer` allocations [tinygrad/engine/realize.py:72-77]().
- **Statistics & Counters**: Coordinates with `GlobalCounters` to accumulate operation counts, memory traffic, and execution time [tinygrad/engine/realize.py:62-68]().
- **Profiling Integration**: Emits `ProfilePointEvent` records when `PROFILE` is enabled, synchronizing CPU timestamps with device execution ranges [tinygrad/engine/realize.py:79-82]().

Sources: [tinygrad/engine/realize.py:61-102]()

---

## 3. Buffer Copies, Transfers, and Views

Data movement between buffers and memory regions is modeled using `Ops.STORE` and specialized copy operations [tinygrad/engine/realize.py:28-46]().

- **Argument Extraction**: `get_call_arg_uops()` extracts source and destination operands from call UOps [tinygrad/engine/realize.py:16-16]().
- **Staging and Transfers**: When devices differ or memory cannot be accessed directly, staging buffers or asynchronous DMA queues handle the transfer [tinygrad/engine/jit.py:70-71]().
- **View Unwrapping**: `unwrap_view()` strips away wrapper nodes like `Ops.BITCAST`, `Ops.AFTER`, and `Ops.SHRINK` to retrieve the underlying base buffer and byte offset [tinygrad/runtime/support/hcq2.py:37-41]().
- **Lane Selects**: `unwrap_lane()` additionally handles `Ops.MSELECT` for distributed or sharded multi-device tensors [tinygrad/runtime/support/hcq2.py:43-46]().

### Diagram: Buffer View and Transfer Flow

```mermaid
graph TD
    subgraph "Buffer Ops and Views"
        StoreOp["Ops.STORE / Buffer Copy"]
        GetCallArgs["get_call_arg_uops(call)"]
        UnwrapView["unwrap_view(v) -> (base, byte_off)"]
        UnwrapLane["unwrap_lane(v) -> (base, lane, byte_off)"]
        BufferAlloc["Buffer / BufferStorage"]

        StoreOp --> GetCallArgs
        GetCallArgs --> UnwrapView
        UnwrapView --> UnwrapLane
        UnwrapLane --> BufferAlloc
    end
```
Sources: [tinygrad/engine/realize.py:16-29](), [tinygrad/runtime/support/hcq2.py:37-46]()

---

## 4. Kernel Compilation, Caching, and Dispatch

The runner system compiles and caches kernels to eliminate runtime overhead [tinygrad/engine/realize.py:105-106]().

- **Program Creation**: `to_program()` and `to_program_cache()` lower UOp graphs into device source or binaries [tinygrad/engine/realize.py:11-11]().
- **Runtime Lookup**: `get_runtime(device, ast)` caches compiled runtime objects keyed by the AST and device target [tinygrad/engine/realize.py:105-106]().
- **Hardware Queues**: Realized programs are dispatched via `HWQueue` implementations (such as `AMDComputeQueue`, `NVQueue`, or `NullQueue`) which encode command buffers and submit them to device runtimes [tinygrad/runtime/ops_amd.py:87-107](), [tinygrad/runtime/ops_nv.py:103-110](), [tinygrad/runtime/ops_null.py:28-40]().

### Diagram: Compilation to Dispatch Pipeline

```mermaid
graph TD
    subgraph "Compilation and Dispatch Pipeline"
        UOpAST["UOp Graph AST"]
        ToPrg["to_program(ast, renderer)"]
        GetRuntime["get_runtime(device, ast)"]
        RunLin["run_linear(...)"]
        HWQ["HWQueue Subclass"]

        UOpAST --> ToPrg
        ToPrg --> GetRuntime
        GetRuntime --> RunLin
        RunLin --> HWQ
    end
```
Sources: [tinygrad/engine/realize.py:11-106](), [tinygrad/runtime/support/hcq2.py:53-62]()

---

## 5. Timing, Statistics, and Profiling

Profiling and metrics collection are integrated directly into `run_linear()` and `track_stats()` [tinygrad/engine/realize.py:61-102]().

- **Performance Estimation**: `estimate_uop(call)` calculates estimated GFLOPS, memory bandwidth, and LDS bandwidth [tinygrad/engine/realize.py:52-58]().
- **Global Counters**: Updates `GlobalCounters.kernel_count`, `GlobalCounters.global_ops`, and `GlobalCounters.time_sum_s` [tinygrad/engine/realize.py:64-68]().
- **Verbose Output**: When `DEBUG >= 2`, execution time, FLOPS, and memory throughput are printed per kernel [tinygrad/engine/realize.py:69-101]().
- **Timeline Events**: Records `ProfilePointEvent` and `ProfileGraphEvent` instances when profiling is active for visualization tools [tinygrad/engine/realize.py:79-82](), [tinygrad/runtime/ops_null.py:50-50]().

Sources: [tinygrad/engine/realize.py:52-102]()

---

## References

- Runner system realization implementation and statistics: `tinygrad/engine/realize.py` [1-109]()
- JIT integration and graph lowering: `tinygrad/engine/jit.py` [14-78]()
- Buffer view unwrapping and HCQ command generation: `tinygrad/runtime/support/hcq2.py` [17-110]()
- Device queue implementations: `tinygrad/runtime/ops_amd.py` [87-107](), `tinygrad/runtime/ops_nv.py` [103-110](), `tinygrad/runtime/ops_null.py` [28-40]()
- Device and buffer specifications: `tinygrad/device.py` [89-128]()

Sources: [tinygrad/engine/realize.py:1-109](), [tinygrad/engine/jit.py:14-78](), [tinygrad/runtime/support/hcq2.py:17-110](), [tinygrad/runtime/ops_amd.py:87-107](), [tinygrad/runtime/ops_nv.py:103-110](), [tinygrad/runtime/ops_null.py:28-40](), [tinygrad/device.py:89-128]()

---

# Page: Dynamic Shapes and Symbolic Variables

# Dynamic Shapes and Symbolic Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/external/external_uop_gc.py](test/external/external_uop_gc.py)
- [test/null/test_const_folding.py](test/null/test_const_folding.py)
- [test/null/test_graph_rewrite.py](test/null/test_graph_rewrite.py)
- [test/null/test_pattern_matcher.py](test/null/test_pattern_matcher.py)
- [test/null/test_schedule.py](test/null/test_schedule.py)
- [test/null/test_simplify_valid_idx.py](test/null/test_simplify_valid_idx.py)
- [test/null/test_tensor_uop_mixin.py](test/null/test_tensor_uop_mixin.py)
- [test/null/test_uop_graph.py](test/null/test_uop_graph.py)
- [test/null/test_uop_symbolic.py](test/null/test_uop_symbolic.py)
- [test/null/test_uop_vmin_vmax.py](test/null/test_uop_vmin_vmax.py)
- [test/null/test_uops.py](test/null/test_uops.py)
- [tinygrad/codegen/decomp/op.py](tinygrad/codegen/decomp/op.py)
- [tinygrad/codegen/simplify.py](tinygrad/codegen/simplify.py)
- [tinygrad/mixin/__init__.py](tinygrad/mixin/__init__.py)
- [tinygrad/mixin/elementwise.py](tinygrad/mixin/elementwise.py)
- [tinygrad/mixin/rand.py](tinygrad/mixin/rand.py)
- [tinygrad/tensor.py](tinygrad/tensor.py)
- [tinygrad/uop/divandmod.py](tinygrad/uop/divandmod.py)
- [tinygrad/uop/render.py](tinygrad/uop/render.py)
- [tinygrad/uop/symbolic.py](tinygrad/uop/symbolic.py)

</details>



This page documents tinygrad's system for handling variable dimensions and symbolic expressions. It focuses on the integration of symbolic variables and expressions into the JIT compilation pipeline using `Variable`, symbolic inference (`sym_infer`), and the symbolic operations system. It also explains typical usage and patterns found in tests like `test_tensor_variable` and describes schedule caching.

For the high-level JIT capture process, see **6.1 TinyJit Decorator**. For the underlying UOp graph IR, see **3.1 UOp Types and Construction**. For symbolic simplification passes during compilation, see **5.1 Symbolic Simplification**.

---

## The Problem: Dynamic Shapes in a Compiled Framework

Many deep learning models, such as large language models (LLMs) with variable sequence lengths, require the ability to handle tensor dimensions which are not statically known at graph compile time. Without support for symbolic shapes, tinygrad would need to compile a new kernel for every unique input shape, causing excessive compilation overhead and inefficiency.

To solve this, tinygrad employs symbolic variables and expressions that abstract unknown dimensions with known bounds, enabling kernels to be JIT-compiled once and executed for different concrete shapes by dynamically binding values.

Key ideas:

- **Abstraction**: Define named symbolic variables with specified minimum and maximum bounds.
- **Parametrization**: Use these symbolic variables in UOp graphs to represent tensor shapes, index ranges, and control flow.
- **Late Binding**: Bind concrete runtime values to symbolic variables during kernel execution to avoid recompilation.

---

## Core Types and Symbolic Operations

### `sint` and `Variable`

- `sint` is a type alias representing symbolic integers used in shapes, strides, and indices throughout tinygrad. It is defined as either a Python `int` or a symbolic `UOp` representing an integer expression [tinygrad/uop/ops.py:70-71]().

- A symbolic integer variable (`Variable`) is created as a `UOp` node via the `variable` factory method, with a name, minimum and maximum value, and typically `weakint` dtype to support symbolic range inference. This enables the compiler to perform range analysis and optimize loops and index arithmetic accordingly [test/null/test_uop_symbolic.py:18-19]().

### Symbolic Utility Functions

| Function            | Description                                                                  | Location                      |
|---------------------|------------------------------------------------------------------------------|-------------------------------|
| `smax(*lst)`        | Computes symbolic maximum, partitions inputs between symbolic UOps and constants and returns simplified result | [tinygrad/uop/ops.py:70]()    |
| `smin(*lst)`        | Computes symbolic minimum like `smax`                                         | [tinygrad/uop/ops.py:71]()    |
| `resolve(uop)`      | Attempts to resolve a symbolic boolean UOp to a concrete `bool` by checking bounds | [tinygrad/uop/ops.py:60-64]() |
| `sym_infer(uop, var_vals)` | Evaluates a symbolic UOp to a concrete integer given a map of variable names to values | [tinygrad/uop/ops.py:91]()   |
| `ssimplify(uop)`    | Helper to trigger simplification on symbolic UOps                            | [tinygrad/uop/ops.py:90]()     |

### `Ops.BIND` Operation for Late Binding

To provide concrete runtime values for symbolic variables in the graph, `Ops.BIND` nodes (instances of `UOp`) combine a symbolic `DEFINE_VAR` UOp with a concrete `CONST` UOp, allowing kernels to reference both the abstract symbolic variable and the actual execution value.

This binding is critical in indexing, shapes, and loop dimension expressions, enabling one compiled kernel graph to adapt dynamically for different input sizes without recompilation.

```mermaid
flowchart TD
    V["UOp(Ops.DEFINE_VAR, name='a')"]
    C["UOp(Ops.CONST, val=concrete_value)"]
    B["UOp(Ops.BIND, src=(V, C))"]

    B -->|"Shapes/Indices use"| S["shape_to_shape_arg(arg)"]
    B -->|"Runtime evaluation by"| SI["sym_infer(uop, var_vals)"]
    SI -->|"Calls"| SV["UOp.sym_infer()"]

    style V stroke-dasharray: 5 5
    style C stroke-dasharray: 0
```

Sources: [tinygrad/uop/ops.py:60-91](), [test/null/test_uop_symbolic.py:18-19]()

---

## Symbolic Data Flow in tinygrad's Pipeline

Symbolic variables and expressions propagate throughout the tinygrad front-end, compilation, and execution pipeline to allow flexible handling of dynamic shapes.

### 1. Shape and Index Management

- When tensors with symbolic shapes interact, their shapes are merged with broadcasting rules implemented via symbolic max (`smax`), minimum (`smin`), and alignment helpers. These maintain symbolic expressions representing tensor shapes [tinygrad/uop/ops.py:73-84]().

- Index arithmetic on tensors uses symbolic expressions extensively. The `IndexingContext` manages the creation of symbolic `RANGE` UOps representing loop indices and tracks symbolic realizations during compilation [tinygrad/schedule/indexing.py:11-21]().

### 2. Compilation Pipeline Integration

- Translation from the Tensor API to UOp graph representation generates symbolic expressions for shapes and indices.

- Compiler passes include:

  - `symbolic`: The primary symbolic simplification PatternMatcher rewriting UOp graphs [tinygrad/uop/symbolic.py:8]().
  - `pm_simplify_ranges`: Merges adjacent or nested symbolic ranges to optimize looping structures [tinygrad/codegen/simplify.py:53]().
  - `pm_flatten_range`: Flattens nested symbolic ranges during codegen [tinygrad/codegen/simplify.py:16-19]().

- The `Scheduler` inspects symbolic loop ranges to determine kernel launch dimensions.

- Symbolic parameters marked by `Ops.PARAM` correspond to kernel arguments which get values bound at runtime [tinygrad/uop/render.py:35]().

### 3. JIT and Runner Integration

- At JIT capture time, shapes stay symbolic, allowing captured kernels to generalize to a range of input sizes.

- At kernel launch, concrete values bind to symbolic parameters using `Ops.BIND` nodes, enabling kernel reuse without recompilation.

```mermaid
flowchart TD
    subgraph JIT_and_Scheduling ["JIT and Scheduling Space"]
        S["IndexingContext (symbolic range manager)"]
        R["new_range(s, axistype)"]
    end

    subgraph Compilation_Pipeline ["Compilation Pipeline"]
        CR["graph_rewrite(sink, pm_flatten_range)"]
        SY["tinygrad.uop.symbolic.symbolic"]
        RS["pm_simplify_ranges"]
    end

    R -->|"Supplies ranges for"| S
    S -->|"Simplified by"| SY
    SY -->|"Lowered and simplified"| RS
    RS -->|"Creates optimized graph"| CR
```

Sources: [tinygrad/uop/render.py:35](), [tinygrad/schedule/indexing.py:11-21](), [tinygrad/codegen/simplify.py:16-19](), [tinygrad/codegen/simplify.py:53](), [tinygrad/uop/symbolic.py:8]()

---

## Symbolic Simplification Engine

The symbolic simplification engine is implemented primarily in `tinygrad/uop/symbolic.py`. It uses a system of `PatternMatcher` rewrite rules operating on the UOp graph IR to fold, simplify, and canonicalize symbolic expressions.

### Key Simplification Techniques

| Technique             | Description                                                                | Location                      |
|----------------------|----------------------------------------------------------------------------|-------------------------------|
| **Transcendental Folding** | Simplifies powers (`x**0 -> 1`, `x**1 -> x`) and square roots              | [tinygrad/uop/symbolic.py:16-21]() |
| **Add/Div/Mod Recombination** | Combines patterns: `(base % div)*mul + (base // div)*(div*mul) => base*mul` | [tinygrad/uop/symbolic.py:43-59]() |
| **Invalid Propagation** | Handles `Invalid` constants (out-of-bounds indices) by pushing gates or masking via `Ops.WHERE` | [tinygrad/uop/symbolic.py:61-102]() |
| **Bitcast Folding**     | Folds bitcasts applied to constant values                                   | [tinygrad/uop/symbolic.py:23-26]() |
| **ALU Folding**         | Executes ALU operations on constant sources                                 | [tinygrad/uop/symbolic.py:29]()        |
| **Div/Mod Simplification** | Rewrites division and modulo operations with constant denominator rules and GCD factoring | [tinygrad/uop/divandmod.py:8-109]()  |

Sources: [tinygrad/uop/symbolic.py:1-113](), [tinygrad/uop/divandmod.py:8-109]()

---

## Test Patterns: `test_tensor_variable`

The `test_tensor_variable.py` test file validates symbolic variable behavior within the Tensor API and the JIT infrastructure.

### Common Patterns

- **Arithmetic with Symbolic Variables**: Creating variables and using them in arithmetic with Tensors to verify symbolic propagation [test/backend/test_tensor_variable.py:7-19]().

- **Symbolic Slicing**: Using a `Variable` as a dynamic slice bound produces a symbolic `Ops.SHRINK` operation. If runtime bounds checking (`CHECK_OOB`) is enabled, out-of-bound slicing raises errors. This tests dynamic shapes controlling slicing to variable lengths [test/backend/test_tensor_variable.py:62-67]().

- **Symbolic Reductions**: Computing `mean` or `variance` over dimensions defined by symbolic variables tests preservation of symbolic shapes and runtime shape consistency [test/backend/test_tensor_variable.py:89-100]().

- **Symbolic Arange**: Creating symbolic `arange` tensors with dynamic start, stop, or step parameters validates the range calculation and bindings [test/backend/test_tensor_variable.py:131-158]().

### Example Snippet from `test_tensor_variable.py`

```python
vv = Variable("a", 1, 10).bind(2)  # Create a symbolic variable 'a' bound to 2

t1 = Tensor.arange(1 << 5, device=device)
t2 = t1[:vv]    # Symbolic slicing: produces a dynamic shrink
```

This dynamic slicing enables kernel reuse for different slice sizes without recompilation.

Sources: [test/backend/test_tensor_variable.py:1-173]()

---

## Constraints and Implementation Notes

### Range Analysis

- Each symbolic variable carries static bounds (`vmin`, `vmax`), allowing the compiler to reason about its possible values.

- Range analysis enables folding away runtime checks or simplifying conditionals when variable ranges guarantee safety.

- The `resolve()` function converts symbolic boolean UOps to concrete booleans if bounds imply constants [tinygrad/uop/ops.py:60-64]().

### Movement Ops and Indexing

- Movement operations (`reshape`, `permute`, `expand`, `shrink`, `flip`) apply to symbolic indices by rewriting the `Ops.INDEX` UOp with pattern matching [tinygrad/schedule/rangeify.py:9-26]().

- The `IndexingContext` encapsulates creation and tracking of symbolic `RANGE` UOps used as loop variables during kernel indexing [tinygrad/schedule/indexing.py:11-21]().

### Multi-Device Sharding

- symbolic variables are used to manage device sharding on distributed runs.

- `shard_srcs()` handles sharding symbolic tensors across multiple devices via broadcasting or selecting shards using an `AxisType.DEVICE` range [tinygrad/schedule/multi.py:53-75]().

### Schedule Caching

- The `schedule_cache` in tinygrad memoizes compiled kernel schedules, including kernels parameterized by symbolic variables, to reuse compiled kernels for different concrete symbolic values, reducing compilation overhead [test/unit/test_schedule_cache.py]().

- `fold_divmod_general` in `tinygrad/uop/divandmod.py` caches results of recursive division/modulo folding for efficiency at runtime [tinygrad/uop/divandmod.py:7]().

Sources: [tinygrad/uop/ops.py:60-64](), [tinygrad/schedule/indexing.py:11-21](), [tinygrad/schedule/multi.py:53-75](), [test/unit/test_schedule_cache.py](), [tinygrad/uop/divandmod.py:7]()

---

## Summary Table: Symbolic Entities and Their Roles

| Entity                  | Role                                     | Definition / Explanation                                          |
|-------------------------|------------------------------------------|-----------------------------------------------------------------|
| `Variable`              | User-facing symbolic integer abstraction | Created via `UOp.variable(name, min_val, max_val, dtype=weakint)` [test/null/test_uop_symbolic.py:18-19]() |
| `Ops.BIND`              | UOp that binds concrete values to symbolic variables | Binds symbolic variable with concrete runtime value [tinygrad/uop/ops.py:102-106]() |
| `sym_infer`             | Function to evaluate UOp graphs to concrete values | Replaces symbolic vars with bound ints to evaluate [tinygrad/uop/ops.py:91]() |
| `symbolic`              | PatternMatcher for symbolic algebra simplification | Core symbolic algebra rules [tinygrad/uop/symbolic.py:8]()     |
| `IndexingContext`       | State manager for generating symbolic ranges | Generates symbolic `Ops.RANGE` UOps for kernel indexing [tinygrad/schedule/indexing.py:11]() |
| `pm_mops`               | PatternMatcher for symbolic movement ops | Rewrite movement ops on symbolic indices [tinygrad/schedule/rangeify.py:13]() |

Sources: [tinygrad/uop/ops.py:60-106](), [tinygrad/uop/symbolic.py:8](), [tinygrad/schedule/indexing.py:11](), [tinygrad/schedule/rangeify.py:13](), [test/null/test_uop_symbolic.py:18-19]()

---

## Appendix: Glossary of Key Code Entities

```mermaid
graph TD
    NL["Natural Language"] -->|represented by| Var["Variable"]
    Var -->|created by| UOpVariable["UOp.variable()"]
    Var -->|used in| Shapes["Tensor Shapes"]
    Shapes -->|combined using| smax["smax/smin"]
    Shapes -->|converted to UOp| shape_to_shape_arg["shape_to_shape_arg"]

    NL -->|runtime concrete value| Const["UOp.CONST"]
    Var -->|bound at runtime| Bind["Ops.BIND (UOp)"]
    Bind -->|binds| Var
    Bind -->|to| Const

    Shapes -->|used by| IndexingCtx["IndexingContext"]
    IndexingCtx -->|creates| RangeOps["Ops.RANGE UOps"]

    Compilation["Compilation Pipeline"] -->|rewrites| symbolic_simplify["symbolic (PatternMatcher)"]
    Compilation -->|passes| pm_simplify_ranges
    Compilation -->|passes| pm_flatten_range

    JIT["JIT Execution"]
    JIT --> Bind
    JIT --> sym_infer["sym_infer"]
```

This diagram relates natural language symbolic variables (`Variable`) and runtime constants (`CONST`) to their implementation as symbolic UOps, their runtime binding for execution, and their use by index range creation, compilation, and JIT passes.

Sources:

- [tinygrad/uop/ops.py:60-106]()
- [tinygrad/uop/symbolic.py:1-113]()
- [tinygrad/schedule/indexing.py:1-139]()
- [tinygrad/schedule/rangeify.py:1-154]()
- [tinygrad/schedule/multi.py:53-75]()
- [tinygrad/codegen/simplify.py:16-19]()
- [tinygrad/codegen/simplify.py:53]()
- [test/backend/test_tensor_variable.py:1-173]()
- [test/null/test_uop_symbolic.py:18-19]()

---

# Summary

The tinygrad system for dynamic shapes and symbolic variables enables flexible and efficient JIT compilation for tensor workloads with variable dimensions. Using symbolic `Variable` nodes combined with symbolic algebra and range analysis, kernels compile once and adapt dynamically to runtime shapes via `Ops.BIND` bindings.

This system encompasses symbolic construction, symbolic simplification, integration with indexing and scheduling, and validation through rigorous unit tests in `test_tensor_variable` and `test_uop_symbolic`. Schedule caching further solidifies the runtime efficiency of this design.

---

# Page: Hardware Backends

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)

</details>



This page documents tinygrad's hardware backend system, which enables code execution on diverse hardware platforms—including NVIDIA GPUs, AMD GPUs, Apple Metal, Qualcomm Adreno GPUs, CPUs, and more—through unified abstractions. The system manages device discovery, memory allocation, kernel compilation, command submission, and direct hardware control.

The hardware backends unify the abstraction of various device types into a coherent system that manages memory, command queues, and runtime execution environments. This design supports efficient compilation pipelines and execution on heterogeneous devices while enabling low-level access for advanced control.

This page serves as a high-level overview and links to child pages for detailed implementation information:
- **Device Interface and Allocators** ([Device Interface and Allocators](#7.1)) — Covers device abstraction via the `Compiled` class, buffer allocation strategies, the `Device` singleton pattern, and helpers managing canonicalization and contexts.
- **GPU Runtime Backends** ([GPU Runtime Backends](#7.2)) — Details Metal, CUDA, HIP, OpenCL, WebGPU, and LLVM runtime implementations with device-specific optimizations.
- **Hardware Command Queues (HCQ)** ([Hardware Command Queues (HCQ)](#7.3)) — Describes direct hardware command queue control for AMD, NVIDIA, Qualcomm GPUs, including multi-device coordination mechanisms.
- **CPU, Disk, and Remote Backends** ([CPU, Disk, and Remote Backends](#7.4)) — Explains CPU execution, disk-backed tensors, memory-mapped files, DSP, RDMA, and Python/Null emulators.
- **AMD and NVIDIA Low-Level Device Control** ([AMD and NVIDIA Low-Level Device Control](#7.5)) — Provides discussion of bare-metal AMD and NVIDIA GPU register access, firmware handling, and IP block management.
- **Autogenerated Bindings** ([Autogenerated Bindings](#7.6)) — Details the `ctypes` bindings for various hardware APIs and registers.

---

## 7.1 Device Interface and Allocators

The `Device` singleton [tinygrad/device.py:22-63]() is the primary entry point for hardware access in tinygrad. It abstracts various hardware backends, managing device canonicalization and lifecycle. When a device string like `"AMD:1"` or `"NV:0"` is requested, this singleton dynamically imports the matching runtime driver module and instantiates the corresponding `Compiled` device class [tinygrad/device.py:35-44]().

Buffer management is centered around the `Buffer` class [tinygrad/device.py:110-128](), representing allocated memory or views into base buffers. The lifecycle includes allocation, referencing, and deallocation via allocator classes. The `BufferSpec` dataclass [tinygrad/device.py:89-96]() defines properties for buffer allocation, such as `uncached`, `cpu_access`, and `host`.

Allocator classes implement the core of buffer management by providing `_alloc`, `_free`, `_copyin`, and `_copyout` methods. These abstractions facilitate device-agnostic execution kernels and memory management. The device interface also handles canonicalization of device strings, ensuring consistent device naming and addressing.

### Device Abstraction to Code Mapping

```mermaid
graph TD
    UserCode["User: Device['AMD:1'] call<br/>tinygrad/device.py:30"] --> Canonicalize["_Device.canonicalize()<br/>tinygrad/device.py:27"]
    Canonicalize --> CacheCheck{"Cache hit for device?"}
    CacheCheck -->|Yes| ReturnCached["Return cached Compiled instance"]
    CacheCheck -->|No| GetClass["_Device.get_class()<br/>tinygrad/device.py:35"]
    GetClass --> ImportMod["Import runtime module<br/>e.g., tinygrad/runtime/ops_amd.py"]
    ImportMod --> Instantiate["Instantiate Compiled Device class<br/>tinygrad/device.py:41"]
    Instantiate --> RegisterOpen["Register opened device<br/>tinygrad/device.py:43"]
    RegisterOpen --> ReturnInstance["Return new Compiled instance"]

    subgraph "DeviceCore [tinygrad/device.py]"
      Compiled["Compiled Device Class<br/>tinygrad/device.py:30-44"]
      Allocator["Allocator classes<br/>tinygrad/device.py:110-128"]
      Buffer["Buffer class<br/>tinygrad/device.py:110-128"]
      BufferSpec["BufferSpec dataclass<br/>tinygrad/device.py:89-96"]
    end

    Instantiate -.-> Compiled
    Buffer -.-> Allocator
    Buffer -.-> BufferSpec
```

Sources: [tinygrad/device.py:22-63](), [tinygrad/device.py:35-44](), [tinygrad/device.py:89-96](), [tinygrad/device.py:110-128]()

For details about the device abstraction layer, allocators, and buffer strategies, see [Device Interface and Allocators](#7.1).

---

## 7.2 GPU Runtime Backends

tinygrad supports multiple vendor and platform GPU runtime backends that target modern GPU APIs. These runtimes compile kernels into device-specific source code or binary formats and control dispatch via native driver APIs.

| Backend    | Key Files                      | Renderer Class(es)             | Device Class          |
|------------|--------------------------------|-------------------------------|----------------------|
| Metal      | `ops_metal.py`                 | `MetalRenderer`                | `MetalDevice`        |
| CUDA       | `ops_cuda.py`                  | `CUDARenderer`, `PTXRenderer`, `NVCCRenderer` | `CUDADevice`         |
| HIP        | `ops_hip.py`                   | `HIPRenderer`, `HIPCCRenderer` | `HIPDevice`          |
| OpenCL     | `ops_cl.py`                   | `OpenCLRenderer`               | `CLDevice`           |
| WebGPU     | `ops_webgpu.py`                | `WGSLRenderer`                 | `WebGPUDevice`       |
| LLVM/Clang | `ops_llvm.py`, `ops_clang.py` | `LLVMRenderer`, `ClangRenderer` | `LLVMDevice`, `CLangDevice` |

Each backend encapsulates vendor or cross-platform API details such as kernel compilation, resource bindings, and dispatch semantics. For instance:
- The CUDA runtime compiles kernels to PTX assembly using the `PTXRenderer` and uses CUDA driver APIs like `cuda.cuLaunchKernel` for execution [tinygrad/runtime/ops_cuda.py:24-31]().
- The AMD backend leverages `AMDLLVMRenderer` for LLVM IR and dispatches kernels via the HSA runtime [tinygrad/runtime/ops_amd.py:1-14]().
- The Metal compiler interfaces with Apple’s Metal driver through Objective-C bridging and compiles shaders via `MetalCompiler` [tinygrad/runtime/ops_metal.py:29-71]().

Sources: [tinygrad/runtime/ops_cuda.py:24-31](), [tinygrad/runtime/ops_amd.py:1-14](), [tinygrad/runtime/ops_metal.py:29-71]()

For comprehensive detail, refer to [GPU Runtime Backends](#7.2).

---

## 7.3 Hardware Command Queues (HCQ)

For GPUs such as AMD, NVIDIA, and Qualcomm, tinygrad uses direct Hardware Command Queue (HCQ) interfaces [tinygrad/runtime/support/hcq2.py:1-15](). These provide low-level access by queuing command packets directly to GPU hardware rings, bypassing typical high-level runtime APIs.

### HCQ Architecture Overview

```mermaid
graph TD
    subgraph "SoftwareComponents"
        HCQInfo["HCQInfo (Batch Metadata)<br/>tinygrad/runtime/support/hcq2.py:17"]
        HWQueue["HWQueue (Base Command Queue)<br/>tinygrad/runtime/support/hcq2.py:87"]
        Submitter["make_submit (HCQ Submission)<br/>tinygrad/runtime/support/hcq2.py:58"]
    end

    subgraph "HardwareInteraction"
        GPUHW["GPU Hardware"]
        Timeline["timeline (Synchronization UOp)<br/>tinygrad/runtime/support/hcq2.py:50"]
        MMIOInterface["MMIOInterface (MMIO Access)<br/>tinygrad/runtime/support/memory.py:16"]
    end

    HCQInfo --> HWQueue
    HWQueue --> Submitter
    Submitter --> GPUHW
    HWQueue --> Timeline
    HWQueue --> MMIOInterface

    classDef codeStyle fill:#fff,stroke:#333,stroke-width:2px;
    class HCQInfo,HWQueue,Submitter,Timeline,MMIOInterface codeStyle;
```

### Key Concepts:
- **`HWQueue`**: Represents a hardware command queue that gathers GPU command packets before submission. For AMD, it encodes PM4 packets [tinygrad/runtime/ops_amd.py:87-97](); NVIDIA queues manage QMD and GPFIFO packets [tinygrad/runtime/ops_nv.py:103-110](); Qualcomm queues manage KGSL command buffers [tinygrad/runtime/ops_qcom.py:58-63]().
- **`make_submit`**: The core builder function that creates command batches as UOp graphs for execution [tinygrad/runtime/support/hcq2.py:58]().
- **`timeline`**: A UOp used for synchronization on GPU timeline events [tinygrad/runtime/support/hcq2.py:50]().
- **`HCQInfo`**: Metadata structure describing batched kernel submissions including device lists, kernels, profiling info, and buffer writes [tinygrad/runtime/support/hcq2.py:17]().

Sources: [tinygrad/runtime/support/hcq2.py:1-15](), [tinygrad/runtime/support/hcq2.py:17](), [tinygrad/runtime/support/hcq2.py:50](), [tinygrad/runtime/support/hcq2.py:58](), [tinygrad/runtime/ops_amd.py:87-97](), [tinygrad/runtime/ops_nv.py:103-110](), [tinygrad/runtime/ops_qcom.py:58-63]()

For details on HCQ framework, AMD/NVIDIA/Qualcomm packet types, and legacy implementations, see [Hardware Command Queues (HCQ)](#7.3).

---

## 7.4 CPU, Disk, and Remote Backends

tinygrad includes flexible CPU and storage backends to complement GPU runtimes:

- **CPU Backend:** The `CPUDevice` [tinygrad/runtime/ops_cpu.py:56-70]() compiles kernels using various code generators like `ClangRenderer`, `CPULLVMRenderer`, and `X86Renderer`. The `CPUProgram` class [tinygrad/runtime/ops_cpu.py:15-54]() manages native execution, supporting remote execution nodes via `RemotePCIDevice`.
- **Disk Backend:** The `DiskDevice` [tinygrad/runtime/ops_disk.py:13-20]() and `DiskAllocator` [tinygrad/runtime/ops_disk.py:60-79]() support disk-backed tensors via memory-mapped files and `io_uring` integration to handle large models exceeding RAM capacity.
- **Null and Python Backends:** Lightweight or emulation-focused backends for testing or fallback, such as the `NullDevice` [tinygrad/runtime/ops_null.py:64-77]().

Sources: [tinygrad/runtime/ops_cpu.py:15-70](), [tinygrad/runtime/ops_disk.py:13-79](), [tinygrad/runtime/ops_null.py:64-77]()

For further detail, see [CPU, Disk, and Remote Backends](#7.4).

---

## 7.5 AMD and NVIDIA Low-Level Device Control

tinygrad supports user-space bare-metal interaction with AMD and NVIDIA GPUs, enabling direct register manipulation, memory mapping, firmware loading, and IP block control.

### AMD Low-Level Architecture

```mermaid
graph TD
    AMDev["AMDev (AMD Device)<br/>tinygrad/runtime/support/am/amdev.py:18"]
    AMMemoryManager["AMMemoryManager (Memory Mgmt)<br/>tinygrad/runtime/support/am/amdev.py:18"]
    AMDReg["AMDReg (Register Definitions)<br/>tinygrad/runtime/support/amd.py:19"]
    AMDIP["AMDIP (IP Block Definitions)<br/>tinygrad/runtime/support/amd.py:19"]
    KFD["kfd (Kernel Fusion Device API)<br/>tinygrad/runtime/autogen/kfd.py"]
    HSA["hsa (Heterogeneous System Architecture API)<br/>tinygrad/runtime/autogen/hsa.py"]
    AMDrm["amdgpu_drm (DRM Interface)<br/>tinygrad/runtime/autogen/amdgpu_drm.py"]

    AMDev --> AMMemoryManager
    AMDev --> AMDReg
    AMDev --> AMDIP
    AMDev --> KFD
    AMDev --> HSA
    AMDev --> AMDrm
```

NVIDIA bare-metal support utilizes the `NVDev` class [tinygrad/runtime/support/nv/nvdev.py:18]() and associated register mappings (`nv_570`, `nv_580`, etc.) [tinygrad/runtime/ops_nv.py:16](). `ContextVar` `PMA` [tinygrad/runtime/ops_nv.py:24]() enables performance monitoring on NVIDIA hardware.

Sources: [tinygrad/runtime/support/am/amdev.py:18](), [tinygrad/runtime/support/amd.py:19](), [tinygrad/runtime/autogen/kfd.py](), [tinygrad/runtime/autogen/hsa.py](), [tinygrad/runtime/autogen/amdgpu_drm.py](), [tinygrad/runtime/support/nv/nvdev.py:18](), [tinygrad/runtime/ops_nv.py:16](), [tinygrad/runtime/ops_nv.py:24]()

For comprehensive technical details, see [AMD and NVIDIA Low-Level Device Control](#7.5).

---

## 7.6 Autogenerated Bindings

tinygrad relies on autogenerated `ctypes` bindings to interface with low-level system APIs and GPU driver libraries, facilitating direct hardware control and performance monitoring.

The bindings live in the `tinygrad/runtime/autogen/` directory and are generated from system headers and firmware specifications through tooling in `runtime/support/autogen.py`. The generation process is managed by an `autogen.yml` workflow.

Notable autogenerated bindings include:
- AMD Kernel Fusion Device (`kfd.py`)
- AMD Heterogeneous System Architecture (`hsa.py`)
- Mesa 3D graphics and Qualcomm GPU registers (`mesa.py`)
- NVIDIA GPU register sets (`nv_570.py`, `nv_580.py`, `nv_610.py`)
- CUDA driver API (`cuda.py`)
- HIP runtime API (`hip.py`)
- OpenCL API (`opencl.py`)
- Standard C library (`libc.py`)

Sources: [tinygrad/runtime/autogen/kfd.py](), [tinygrad/runtime/autogen/hsa.py](), [tinygrad/runtime/autogen/mesa.py](), [tinygrad/runtime/autogen/cuda.py](), [tinygrad/runtime/autogen/libc.py]()

For details on autogenerated bindings and their creation process, see [Autogenerated Bindings](#7.6).

---

# Summary Diagram: Hardware Backends Ecosystem

```mermaid
graph TD
  User["User/Library code"]

  subgraph "DeviceInterfaceLayer"
    DeviceSingleton["Device Singleton<br/>(_Device class)<br/>tinygrad/device.py:22-63"]
    BufferMgmt["Buffer & Allocator Management<br/>Buffer, Allocator, BufferSpec classes<br/>tinygrad/device.py:89-128"]
  end

  subgraph "GPURuntimeBackends"
    Metal["Metal backend (ops_metal.py)"]
    CUDA["CUDA backend (ops_cuda.py)"]
    HIP["HIP backend (ops_hip.py)"]
    OpenCL["OpenCL backend (ops_cl.py)"]
    WebGPU["WebGPU backend (ops_webgpu.py)"]
    LLVM["LLVM backend (ops_cpu.py)"]
  end

  subgraph "HCQHardwareCommandQueues"
    HCQInfo["HCQInfo (Batch Metadata)<br/>tinygrad/runtime/support/hcq2.py:17"]
    HWQueueBase["HWQueue (Base queue class)<br/>tinygrad/runtime/support/hcq2.py:87"]
    Submitter["make_submit (HCQ Submission)<br/>tinygrad/runtime/support/hcq2.py:58"]
    Timeline["timeline (Synchronization Primitive)<br/>tinygrad/runtime/support/hcq2.py:50"]
  end

  subgraph "SpecializedBackends"
    CPU["CPU Backend (ops_cpu.py)"]
    Disk["Disk Tensor Backend (ops_disk.py)"]
    Null["Null Backend (ops_null.py)"]
  end

  subgraph "LowLevelControlAndBindings"
    AMDLowLevel["AMD Low-Level (support/am, ops_amd.py)<br/>kfd, hsa, amdgpu_drm"]
    NVLowLevel["NVIDIA Low-Level (support/nv, ops_nv.py)<br/>nv_570, nv_580"]
    AutogenBindings["Autogenerated Bindings<br/>(runtime/autogen/*)"]
  end

  User --> DeviceSingleton
  DeviceSingleton --> BufferMgmt

  BufferMgmt --> Metal
  BufferMgmt --> CUDA
  BufferMgmt --> HIP
  BufferMgmt --> OpenCL
  BufferMgmt --> WebGPU
  BufferMgmt --> LLVM
  BufferMgmt --> CPU
  BufferMgmt --> Disk
  BufferMgmt --> Null

  DeviceSingleton -.-> HWQueueBase
  HWQueueBase --> HCQInfo
  HWQueueBase --> Submitter
  HWQueueBase --> Timeline

  DeviceSingleton -.-> AMDLowLevel
  DeviceSingleton -.-> NVLowLevel

  AMDLowLevel --> AutogenBindings
  NVLowLevel --> AutogenBindings
  CUDA --> AutogenBindings
  HIP --> AutogenBindings
```

Sources: [tinygrad/device.py:22-128](), [tinygrad/runtime/support/hcq2.py:17-87]()

For in-depth technical and implementation details, please refer to the corresponding child pages linked above.

# End of Section 7: Hardware Backends

---

# Page: Device Interface and Allocators

# Device Interface and Allocators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-tinygrad/action.yml](.github/actions/setup-tinygrad/action.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/env_vars.md](docs/env_vars.md)
- [docs/runtime.md](docs/runtime.md)
- [examples/torch_cuda_kernel.py](examples/torch_cuda_kernel.py)
- [extra/hcq/hcq_smi.py](extra/hcq/hcq_smi.py)
- [extra/setup_mock_amd_osx.sh](extra/setup_mock_amd_osx.sh)
- [test/external/speed_v_theoretical.py](test/external/speed_v_theoretical.py)
- [test/null/test_device.py](test/null/test_device.py)
- [test/null/test_elf.py](test/null/test_elf.py)
- [tinygrad/helpers.py](tinygrad/helpers.py)
- [tinygrad/runtime/autogen/comgr_3.py](tinygrad/runtime/autogen/comgr_3.py)
- [tinygrad/runtime/autogen/hip.py](tinygrad/runtime/autogen/hip.py)
- [tinygrad/runtime/autogen/libclang.py](tinygrad/runtime/autogen/libclang.py)
- [tinygrad/runtime/autogen/llvm.py](tinygrad/runtime/autogen/llvm.py)
- [tinygrad/runtime/autogen/metal.py](tinygrad/runtime/autogen/metal.py)
- [tinygrad/runtime/autogen/webgpu.py](tinygrad/runtime/autogen/webgpu.py)
- [tinygrad/runtime/support/c.py](tinygrad/runtime/support/c.py)
- [tinygrad/runtime/support/compiler_amd.py](tinygrad/runtime/support/compiler_amd.py)
- [tinygrad/runtime/support/compiler_cpu.py](tinygrad/runtime/support/compiler_cpu.py)
- [tinygrad/runtime/support/compiler_cuda.py](tinygrad/runtime/support/compiler_cuda.py)
- [tinygrad/runtime/support/compiler_mesa.py](tinygrad/runtime/support/compiler_mesa.py)
- [tinygrad/runtime/support/compiler_qcom.py](tinygrad/runtime/support/compiler_qcom.py)
- [tinygrad/runtime/support/compileserver.py](tinygrad/runtime/support/compileserver.py)
- [tinygrad/runtime/support/elf.py](tinygrad/runtime/support/elf.py)

</details>



This document details tinygrad's device abstraction layer, buffer allocation strategies, and supporting infrastructure involved in device management and memory handling. It covers the `Device` singleton registry, buffer lifecycle and views, allocator interfaces with LRU cache extensions, as well as integration with `ContextVar`, disk cache, ELF/TinyELF loading, hardware command queues (HCQ), and compiler support modules.

---

## Device Registry and Selection

### Overview

At the core of device management in tinygrad is the `_Device` singleton class (exposed as the `Device` object). It manages supported devices by lazy loading device runtimes and caching instances. This class handles device string normalization, dynamic runtime module import, and device instance creation, facilitating uniform access to device implementations across the system. 

**Key responsibilities include:**

- Mapping device strings to concrete device classes.
- Loading the appropriate runtime module dynamically for requested devices.
- Caching created device instances to support reuse.
- Selecting a default device based on environment variables or hardware availability.
- Enumerating available devices.

### Device Discovery and Canonicalization

When requesting a device like `Device["AMD"]`, the device string is canonicalized by uppercasing and removing default suffixes such as `:0` for uniformity. This is done in `_canonicalize()` [tinygrad/device.py:25-26](). 

For example:
- Input `"amd:0"` canonicalizes to `"AMD"`.
- Input `None` falls back to the default via `Device.DEFAULT` [tinygrad/device.py:27-28]().

The singleton then imports the runtime module dynamically using `importlib` based on the device prefix, e.g., `tinygrad.runtime.ops_amd` for `"AMD"` device [tinygrad/device.py:33-40](). 

It searches for a class with a matching naming convention in the imported module (e.g., `AMDDevice`), instantiates it, caches it in `_opened_devices` to avoid duplication, and returns it to the caller.

### Default Device Selection

The default device is selected lazily. The system:
- Checks environment variables override (`DEV`).
- Enumerates available devices in preferred order (excluding `"DISK"` and `"NPY"`).
- Picks the first available device and sets `DEV` environment variable for subsequent processes [tinygrad/device.py:50-59]().

### Device Initialization and Lookup Flow

```mermaid
graph TB
    User["User Code (Device['AMD'])"]
    _Device["_Device singleton (tinygrad/device.py)"]
    Canon["_canonicalize(device), canonicalize(device)"]
    GetItem["__getitem__(device)"]
    Import["importlib.import_module('tinygrad.runtime.ops_' + device.lower())"]

    subgraph RuntimeModules["runtime modules (tinygrad/runtime/)"]
        OpsAmd["ops_amd.py"]
        OpsNv["ops_nv.py"]
        OpsCl["ops_cl.py"]
        OpsQcom["ops_qcom.py"]
    end

    subgraph DeviceClasses["Device classes"]
        AMDDevice["AMDDevice"]
        NVDevice["NVDevice"]
        CLDevice["CLDevice"]
        QCOMDevice["QCOMDevice"]
    end

    User --> _Device
    _Device --> Canon
    Canon --> GetItem
    GetItem --> Import

    Import --> OpsAmd
    OpsAmd --> AMDDevice

    Import --> OpsNv
    OpsNv --> NVDevice

    Import --> OpsCl
    OpsCl --> CLDevice

    Import --> OpsQcom
    OpsQcom --> QCOMDevice

    _Device -->|"Device.DEFAULT"| Canon
```

Sources: [tinygrad/device.py:1-60]()

### Environment and Context Variable Integration

Device selection is integrated with `ContextVar` (from `tinygrad.helpers.ContextVar`), supporting thread-local or scoped device overrides during runtime. The global current device context `DEV` is frequently referenced to infer the device execution target [tinygrad/device.py:8]().

---

## Buffer Lifecycle Management

### Buffer Abstraction

`Buffer` objects represent discrete memory allocations on specific devices. Each buffer tracks its:

- **Device:** The recognized device string (e.g., `"AMD"`, `"CPU"`) [tinygrad/device.py:116]()  
- **Size:** Number of elements (logical size in elements) [tinygrad/device.py:116]()  
- **DType:** Data type instance describing element format (e.g., float32) [tinygrad/device.py:116]()  
- **Options:** Allocation hints such as caching flags, CPU access, host memory, external pointer association encapsulated in `BufferSpec` [tinygrad/device.py:89-95]()  
- **Storage:** Low-level memory allocation (`BufferStorage`) managed by the device allocator [tinygrad/device.py:110-121]()  
- **Base:** Base buffer reference for views/sub-buffers [tinygrad/device.py:116]().

A buffer may be a view onto another buffer with an offset, enabling zero-copy sub-buffering.

### MultiBuffer

A `MultiBuffer` aggregates multiple `Buffer` instances across devices, providing abstractions for multi-device memory placement. It exposes consistent `device`, `size`, and `dtype` properties, and tracks allocation status across all sub-buffers [tinygrad/device.py:97-108]().

### Buffer and View Model

```mermaid
graph TB
    BaseBuffer["Base Buffer<br/>_base=None<br/>offset=0"]
    ViewA["View A<br/>_base=BaseBuffer<br/>offset=0"]
    ViewB["View B<br/>_base=BaseBuffer<br/>offset=256"]

    BaseBuffer -->|"view(size, dtype, offset=0)"| ViewA
    BaseBuffer -->|"view(size, dtype, offset=256)"| ViewB

    ViewA -.base property.-> BaseBuffer
    ViewB -.base property.-> BaseBuffer
```

Sources: [tinygrad/device.py:89-177]()

### Buffer Methods

- `allocate(opaque=None)`: Allocates the underlying device memory using the associated allocator. If the buffer is a base buffer (`_base is None`), calls `self.allocator._alloc`. Views reuse parent's storage [tinygrad/device.py:123-126]().

- `copyin(mv: memoryview)`: Copies data into the buffer's allocated memory from host CPU memory [tinygrad/device.py:158-164]().

- `view(size, dtype, offset=0)`: Returns a view (new `Buffer`) sharing the base buffer's storage but with an adjusted offset and possibly different data type [tinygrad/device.py:173-177]().

- `is_allocated()` and `is_initialized()`: Queries allocation status and initialization status [tinygrad/device.py:105]().

### BufferSpec: Allocation Options

`BufferSpec` is a lightweight data class that specifies allocation options on a buffer:

| Field         | Description                                      |
|---------------|------------------------------------------------|
| `uncached`    | Disable CPU caching for this allocation          |
| `cpu_access`  | Enables CPU-side access or mapping                |
| `host`        | Use host memory allocation (CPU visible)          |
| `nolru`       | Bypass LRU caching for this allocation            |
| `external_ptr`| Use an externally provided device pointer         |

This class provides hints to allocators to optimize memory usage and virtualization [tinygrad/device.py:89-95]().

---

## Allocator Interface

### Purpose

Allocators abstract the device-specific memory management interface. Each device provides an allocator instance that implements these key methods:

| Method      | Description                                                          | Source |
|-------------|----------------------------------------------------------------------|--------|
| `_alloc`    | Allocate a device-specific memory block (opaque handle)             | [tinygrad/device.py:277]() |
| `_free`     | Free the allocated memory block                                      | [tinygrad/device.py:278]() |
| `_copyin`   | Transfer data from host memoryview into the allocated buffer         | [tinygrad/device.py:279]() |
| `_copyout`  | Transfer data from the device buffer back into host memoryview       | [tinygrad/device.py:280]() |
| `_offset`   | Obtain a pointer/view offset within a parent allocated buffer        | [tinygrad/device.py:283]() |

### Common Allocator Implementations

- **HCQ Allocators:** Implement allocators using Hardware Command Queues and BufferStorage for AMD, NVIDIA, Qualcomm devices [tinygrad/runtime/support/hcq2.py:1-127]().
- **Host Allocator:** For CPU-side buffer management, typically via host memory [tinygrad/device.py:245-255]().

---

## LRU Cache Memory Management

### Purpose

The `LRUAllocator` extends any base allocator by adding an LRU (Least Recently Used) cache of freed buffers for reuse, avoiding frequent expensive device memory allocations and deallocations.

### Allocation Workflow

On a buffer allocation request `alloc(size, options)`:

1. Checks the cache dictionary keyed by `(size, options)` for any cached free buffers.
2. If cache hit, immediately returns a cached buffer [tinygrad/device.py:260-263]().
3. If cache miss or allocation failure (RuntimeError or MemoryError in `_alloc`), calls `free_cache()` to clear cached buffers.
4. Retries allocation after clearing cache [tinygrad/device.py:264-269]().

### Free Workflow

On freeing a buffer `free(opaque, size, options)`:

1. If `options.nolru` is true, bypasses cache and frees directly.
2. Otherwise, appends the buffer to the cache for potential reuse by matching future allocations [tinygrad/device.py:273-280]().

### LRU Allocator Workflow Diagram

```mermaid
graph TB
    alloc_request["alloc(size, options)"]
    CheckCache["Check cache[(size, options)]"]
    Hit["Pop cached buffer"]
    Miss["Call base _alloc(size, options)"]
    AllocErr["Catch allocation errors"]
    ClearCache["free_cache() clears caches"]
    RetryAlloc["Retry allocation"]

    free_request["free(opaque, size, options)"]
    NolruCheck{"options.nolru?"}
    CacheStore["Store in cache for reuse"]
    DirectFree["Directly free via base _free"]

    alloc_request --> CheckCache
    CheckCache -->|hit| Hit
    CheckCache -->|miss| Miss
    Miss -->|exception| AllocErr
    AllocErr --> ClearCache
    ClearCache --> RetryAlloc
    RetryAlloc --> Miss

    free_request --> NolruCheck
    NolruCheck -->|true| DirectFree
    NolruCheck -->|false| CacheStore
```

Sources: [tinygrad/device.py:255-285]()

---

## Infrastructure and Helpers

### Context Variables and Global Configuration

tinygrad extensively uses a `ContextVar` system for runtime configuration control and scoping variables including:

| ContextVar        | Purpose                                   | Source                          |
|-------------------|-------------------------------------------|--------------------------------|
| `DEV`             | Current global or thread-local device     | [tinygrad/device.py:8]()        |
| `SQTT`            | AMD SQTT profiling enable flag            | [tinygrad/runtime/ops_amd.py:31-34]() |
| `PMA`             | NVIDIA PMA profiling enable flag          | [tinygrad/runtime/ops_nv.py:27-28]()  |
| `HCQ_RUNTIME_DEV`  | Device tag for HCQ runtime operations     | [tinygrad/device.py:18-19]()    |
| `HCQ_CACHE_THRESH` | Threshold for HCQ cache                    | [tinygrad/runtime/support/hcq2.py:18]() |

This system enables runtime configurability and isolation needed in multi-threaded or multi-device contexts.

### Hardware Command Queues (HCQ)

The `HWQueue` class (in `tinygrad/runtime/support/hcq2.py`) abstracts hardware command queues, used heavily in AMD, NV, QCOM, CUDA, and Metal backends for low-level kernel submissions, event signaling, and sequencing.

- It manages a queue of `UOp` commands and buffers to be dispatched to GPU hardware.
- Common methods include `signal()`, `wait()`, `timestamp()`, `submit()`, and `exec()` for controlling execution flow.
- Each device binding (AMD, NV, QCOM) extends `HWQueue` to implement device-specific command encoding.

```mermaid
graph TD
    Start["Create HWQueue instance"]
    AddUOp["Add UOp commands to queue"]
    AppendBlob["Append commands/data to internal buffer"]
    CheckFull["Check if queue full"]
    SubmitHW["Submit queue to hardware"]
    ResetQueue["Reset queue after submit"]

    Start --> AddUOp --> AppendBlob --> CheckFull
    CheckFull -->|No| AddUOp
    CheckFull -->|Yes| SubmitHW --> ResetQueue --> AddUOp
```

Sources: [tinygrad/runtime/support/hcq2.py:1-127]()

This allows symbolic representation of commands with `UOp`s, making it possible to track, rewrite, and optimize kernel submissions [tinygrad/runtime/support/hcq2.py:5-127]().

### ELF / TinyELF Loading

tinygrad supports ELF object file format for kernel binary management via the `elf_loader` and related helpers in `tinygrad/runtime/support/elf.py`. ELF loader utilities enable:

- Parsing of ELF headers and sections [tinygrad/runtime/support/elf.py:15-30]().
- Loading kernel code into device memory and performing relocations [tinygrad/runtime/support/elf.py:32-50]().
- Managing symbol linking against loaded libraries [tinygrad/runtime/support/elf.py:9-13]().

These ELF utilities support devices that require precompiled binaries, such as AMD and NVIDIA GPUs [tinygrad/runtime/support/elf.py]().

### Compiler Support Modules

Device backends leverage dedicated compiler support modules to facilitate kernel code generation and assembly. These include:

- `compiler_amd.py`: AMD-specific compilation support [tinygrad/runtime/support/compiler_amd.py:1-108]().
- `compiler_cuda.py`: CUDA backend compilation via NVRTC and NVCC [tinygrad/runtime/support/compiler_cuda.py:46-99]().
- `c.py`: General C-style compilation helpers supporting diverse backends [tinygrad/runtime/support/c.py:88-141]().

These compiler support modules assist renderers to translate UOp IR into device-specific languages such as HIP, CUDA, Metal Shading Language, or assembly [tinygrad/runtime/support/compiler_amd.py](), [tinygrad/runtime/support/compiler_cuda.py]().

---

## Code Entity Space Mapping

The following diagram maps system concepts and code entities related to device interface and buffer allocation.

```mermaid
graph TD
    subgraph DeviceManagement["Device Management"]
        DeviceSingleton["_Device singleton (tinygrad/device.py)"]
        Canonicalize["_canonicalize(), canonicalize()"]
        GetItem["__getitem__()"]
        LazyLoad["__get_canonicalized_item() imports runtime ops_* modules"]
    end

    subgraph Buffers["Buffer System"]
        BufferClass["Buffer (tinygrad/device.py)"]
        BufferSpecClass["BufferSpec (allocation options)"]
        BufferStorageClass["BufferStorage"]
        MultiBufferClass["MultiBuffer"]
        BufferView["Buffer.view() for zero-copy sub-buffers"]
        BufferLifecycle["Buffer.allocate(), copyin()"]
    end

    subgraph Allocators["Allocators"]
        AllocatorBase["Allocator interface"]
        LRUAllocatorClass["LRUAllocator (caching layer)"]
        BumpAllocatorClass["BumpAllocator"]
        MMIOInterfaceClass["MMIOInterface for host-device memory"]
    end

    subgraph Infrastructure["Support & Helpers"]
        ContextVar["ContextVar (DEV, SQTT, PMA, HCQ_RUNTIME_DEV)"]
        HWQueueBase["HWQueue (hardware command queue abstraction)"]
        TinyELFClass["elf_loader (tinygrad/runtime/support/elf.py)"]
        CompilerSupport["compiler_amd.py, compiler_cuda.py, c.py"]
    end

    DeviceSingleton --> Canonicalize
    Canonicalize --> GetItem
    GetItem --> LazyLoad

    BufferClass --> BufferSpecClass
    BufferClass --> BufferStorageClass
    BufferClass --> MultiBufferClass
    BufferClass --> BufferLifecycle
    BufferLifecycle --> AllocatorBase

    AllocatorBase --> LRUAllocatorClass
    AllocatorBase --> BumpAllocatorClass
    AllocatorBase --> MMIOInterfaceClass

    DeviceSingleton --> ContextVar
    HWQueueBase --> TinyELFClass
    HWQueueBase --> CompilerSupport
    LazyLoad --> HWQueueBase
    LazyLoad --> TinyELFClass
    LazyLoad --> CompilerSupport
```

Sources: [tinygrad/device.py:1-285](), [tinygrad/runtime/support/hcq2.py:1-127](), [tinygrad/runtime/support/elf.py:1-86](), [tinygrad/runtime/support/compiler_amd.py:1-108]()

---

## Summary

This section describes the essential foundational layer that abstracts devices and manages their memory in tinygrad. It includes:

- The singleton `Device` class as the unified device registry and factory.
- The `Buffer` abstraction managing device allocations, views, and lifecycles.
- The `Allocator` interface and the `LRUAllocator` caching extension.
- Integration of runtime configuration with `ContextVar`.
- The hardware command queue (`HWQueue`) infrastructure for device-specific kernel command submission.
- ELF loader support and device-specific compiler helpers.

Together, these components enable tinygrad to support multiple heterogeneous hardware backends efficiently and with flexible memory management.

---

Sources: 
- [tinygrad/device.py:1-285]()  
- [tinygrad/runtime/support/hcq2.py:1-128]()  
- [tinygrad/runtime/support/elf.py:1-86]()  
- [tinygrad/runtime/support/compiler_amd.py:1-108]()  
- [tinygrad/runtime/support/compiler_cuda.py:1-99]()  
- [tinygrad/helpers.py:1-105]()

---

# Page: GPU Runtime Backends

# GPU Runtime Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cl.py](tinygrad/runtime/ops_cl.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/ops_webgpu.py](tinygrad/runtime/ops_webgpu.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)

</details>



This page documents the GPU runtime backend implementations within tinygrad. It covers the Metal, CUDA, HIP, AMD, NVIDIA (NV), Qualcomm (QCOM), OpenCL, WebGPU, and LLVM/CPU implementations with device-specific details. Each backend includes device abstraction classes, memory management, kernel compilation, and invocation specific to its hardware platform, alongside Objective-C bridging for Metal.

For a holistic device abstraction and allocator interface overview, see [tinygrad/device.py:1-128](). For direct hardware command queue control, see [tinygrad/runtime/support/hcq2.py:1-115]().

---

## Overview

Tinygrad supports multiple GPU and hardware backends, each built upon the `Compiled` base class that abstracts device-specific details and runtime interaction [tinygrad/device.py:30-44](). The supported GPU runtimes include Apple Metal, NVIDIA CUDA, AMD compute stacks via HIP/KFD, NVIDIA GPFIFO (`ops_nv.py`), Qualcomm KGSL (`ops_qcom.py`), OpenCL (`ops_cl.py`), and WebGPU (`ops_webgpu.py`). For AMD, NVIDIA, and Qualcomm, a shared Hardware Command Queue (HCQ) infrastructure efficiently handles multi-device coordination, PM4/QMD packets, and asynchronous command scheduling [tinygrad/runtime/support/hcq2.py:53-87]().

| Backend | Supported Devices | Host Platforms | Graph Execution Support | Renderer(s) |
|---|---|---|---|---|
| Metal | Apple GPUs | macOS, iOS | Yes (`MetalGraph` via ICB) | `MetalRenderer` [tinygrad/runtime/ops_metal.py:7-8]() |
| CUDA | NVIDIA GPUs | Windows, Linux | Yes (`CUDAGraph`) | `CUDARenderer`, `PTXRenderer` [tinygrad/runtime/ops_cuda.py:9-14]() |
| HIP / AMD | AMD GPUs | Linux | Yes (via HCQ / PM4) | `HIPRenderer`, `AMDLLVMRenderer` [tinygrad/runtime/ops_amd.py:11-12]() |
| NV | NVIDIA GPUs via GPFIFO | Linux | Yes (via HCQ / QMD) | `PTXRenderer`, `NAKRenderer` [tinygrad/runtime/ops_nv.py:14-19]() |
| QCOM | Qualcomm Adreno GPUs | Android / Linux | Yes (via HCQ / KGSL) | `QCOMCLRenderer`, `IR3Renderer` [tinygrad/runtime/ops_qcom.py:9-10]() |
| OpenCL | Various GPUs / CPUs | Cross-platform | Limited | OpenCL Renderers [tinygrad/device.py:18]() |
| WebGPU | Browser / Dawn | Cross-platform | No | `WGSLRenderer` [tinygrad/runtime/ops_webgpu.py]() |
| LLVM / CPU | CPU and LLVM targets | Cross-platform | Varies | `CPULLVMRenderer`, `ClangRenderer` [tinygrad/runtime/ops_cpu.py:8-10]() |

---

### Backend Architecture and Relationships

The following diagram relates the runtime names to their concrete code entities (`Compiled` subclasses, `HWQueue` drivers, and renderers), bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Metal["Apple Metal"]
    CUDA["NVIDIA CUDA"]
    AMD["AMD GPU (HIP/KFD)"]
    NV["NVIDIA GPU (NV)"]
    QCOM["Qualcomm Adreno"]
    WebGPU["WebGPU"]
    LLVM["LLVM Runtime"]
  end

  subgraph "Code_Entity_Space"
    MetalDevice["MetalDevice (ops_metal.py)"]
    MetalQueue["MetalQueue (ops_metal.py)"]
    MetalCompiler["MetalCompiler (ops_metal.py)"]

    CUDADevice["CUDADevice (ops_cuda.py)"]
    CUDAAllocator["CUDAAllocator (ops_cuda.py)"]

    AMDDevice["AMDDevice (ops_amd.py)"]
    AMDComputeQueue["AMDComputeQueue (ops_amd.py)"]

    NVDevice["NVDevice (ops_nv.py)"]
    NVQueue["NVQueue (ops_nv.py)"]

    QCOMDevice["QCOMDevice (ops_qcom.py)"]
    QCOMQueue["QCOMComputeQueue (ops_qcom.py)"]

    HCQ["HWQueue / HCQGraph (support/hcq2.py)"]

    WebGPUDevice["WebGPUDevice (ops_webgpu.py)"]

    CPUDevice["CPUDevice (ops_cpu.py)"]
  end

  Metal --> MetalDevice
  MetalDevice --> MetalQueue
  MetalDevice --> MetalCompiler

  CUDA --> CUDADevice
  CUDADevice --> CUDAAllocator

  AMD --> AMDDevice
  AMDDevice --> AMDComputeQueue
  AMDComputeQueue --> HCQ

  NV --> NVDevice
  NVDevice --> NVQueue
  NVQueue --> HCQ

  QCOM --> QCOMDevice
  QCOMDevice --> QCOMQueue
  QCOMQueue --> HCQ

  HCQ --> AMDComputeQueue
  HCQ --> NVQueue
  HCQ --> QCOMQueue

  WebGPU --> WebGPUDevice
  LLVM --> CPUDevice
```

Sources:  
[tinygrad/device.py:17-44](), [tinygrad/runtime/ops_metal.py:29-108](),  
[tinygrad/runtime/ops_cuda.py:64-100](), [tinygrad/runtime/ops_amd.py:87-107](),  
[tinygrad/runtime/ops_nv.py:103-118](), [tinygrad/runtime/ops_qcom.py:58-74](),  
[tinygrad/runtime/support/hcq2.py:16-80](), [tinygrad/runtime/ops_cpu.py:56-67]()

---

## Metal Backend & Objective-C Bridging

The Metal backend (`tinygrad/runtime/ops_metal.py`) provides a native Apple GPU interface for macOS and iOS platforms via Objective-C bridging and `MTLCodeGenService`.

### Key Components

- **`MetalCompiler`**: Interacts with the `MTLCompiler` dynamic library (`MTLCodeGenServiceCreate`) to compile Metal source strings directly into Metal Binary Libraries (`MTLB`) [tinygrad/runtime/ops_metal.py:29-71]().
- **`MetalDevice`**: Extends `Compiled`. Manages the default Metal system device and command queue initialization [tinygrad/device.py:40-44]().
- **`MetalQueue`**: Inherits from `HWQueue` [tinygrad/runtime/ops_metal.py:10](). Encodes kernel dispatches and graph execution using Metal indirect command buffers (`MTLIndirectCommandBuffer`) [tinygrad/runtime/ops_metal.py:85-108]().

### Objective-C Bridging

The Metal runtime interacts with Apple's Objective-C runtime through `ctypes` bindings:
- `msg` and `sel_registerName` bind directly to `objc_msgSend` and selector registration [tinygrad/runtime/ops_metal.py:4-86]().
- `to_ns_str` wraps UTF-8 strings into `NSString` objects [tinygrad/runtime/ops_metal.py:22-23]().
- Checked error handling (`checked` function) inspects `NSError` pointers returned by Metal API calls and raises `RuntimeError` upon failure [tinygrad/runtime/ops_metal.py:24-27]().

Sources:  
[tinygrad/runtime/ops_metal.py:1-108]()

---

## CUDA Backend

The CUDA backend (`tinygrad/runtime/ops_cuda.py`) implements driver-level interaction for NVIDIA GPUs.

### Key Components

- **`CUDADevice`**: Initializes the CUDA driver API via `cuInit(0)` [tinygrad/runtime/ops_cuda.py:94-96](), creates the compute context (`cuCtxCreate_v2`) [tinygrad/runtime/ops_cuda.py:98](), and instantiates execution streams [tinygrad/runtime/ops_cuda.py:99]().
- **`CUDAAllocator`**: Manages device memory allocation (`cuMemAlloc_v2`), host memory pinning (`cuMemHostAlloc`), and host pointer registration (`cuMemHostRegister_v2`) [tinygrad/runtime/ops_cuda.py:64-87]().
- **Kernel Launch & Submission**: `cu_launch_kernel` lays out kernel parameters using `layout_args` and submits work via `cuLaunchKernel` or asynchronous memory copies (`cuMemcpyAsync`) mapped through `pm_cuda` pattern matchers [tinygrad/runtime/ops_cuda.py:24-59]().

Sources:  
[tinygrad/runtime/ops_cuda.py:1-126]()

---

## HIP and AMD Backends

The AMD stack is supported through two primary entry points: HIP (`tinygrad/runtime/ops_hip.py`) and direct KFD/HCQ (`tinygrad/runtime/ops_amd.py`).

### Key Components

- **`AMDDevice` / `AMDComputeQueue`**: Inherits from `HWQueue` and utilizes the AMD Kernel Fusion Driver (KFD) [tinygrad/runtime/ops_amd.py:87-107]().
- **PM4 Packet Engine**: Constructs hardware command packets using `pkt3`, writing shader registers (`wreg`), and dispatching AQL kernel packets (`dispatch_packet`) [tinygrad/runtime/ops_amd.py:96-105]().
- **Profiling Integration**: Supports hardware-level profiling via System Quality Trace Tool (`SQTT`) and Performance Monitor Counters (`PMC`) [tinygrad/runtime/ops_amd.py:24-28]().

Sources:  
[tinygrad/runtime/ops_amd.py:1-107]()

---

## NVIDIA Backend (`ops_nv.py`)

The low-level NVIDIA backend (`tinygrad/runtime/ops_nv.py`) communicates directly with NVIDIA GPU drivers via GPFIFO submissions and Queue Metadata Descriptors (`QMD`) [tinygrad/runtime/ops_nv.py:46-102]().

### Key Components

- **`NVQueue`**: Inherits from `HWQueue` [tinygrad/runtime/ops_nv.py:103](). Encodes push buffer methods (`nvm`) [tinygrad/runtime/ops_nv.py:109](), semaphores (`sem`, `wait`, `signal`) [tinygrad/runtime/ops_nv.py:111-115](), and dispatches via `nv_submit` [tinygrad/runtime/ops_nv.py:96-101]().
- **`QMD` (Queue Metadata Descriptor)**: Manages hardware dispatch descriptors, handling grid dimensions, program addresses, constant buffer bindings, and release semaphores across GPU compute architectures (e.g., Blackwell compute classes) [tinygrad/runtime/ops_nv.py:46-91]().

Sources:  
[tinygrad/runtime/ops_nv.py:1-115]()

---

## Qualcomm Backend (`ops_qcom.py`)

The Qualcomm Adreno backend (`tinygrad/runtime/ops_qcom.py`) targets mobile and embedded Snapdragon GPUs via the KGSL Linux kernel driver [tinygrad/runtime/ops_qcom.py:53-56]().

### Key Components

- **`QCOMComputeQueue`**: Enqueues CP Type 7 and Type 4 command packets (`pkt7_hdr`, `pkt4_hdr`) [tinygrad/runtime/ops_qcom.py:60-63]().
- **Cache Management**: Implements explicit CPU data cache flushing routines (`dcache_flush`, `_cache_flush`) and memory barriers to ensure coherence between CPU and Adreno GPU caches [tinygrad/runtime/ops_qcom.py:20-30, 64-74]().
- **Kernel Arguments (`kernargs`)**: Layouts uniform constants, sampler descriptors, buffers, and texture descriptors (`ibo_cnt`, `tex_cnt`) into unified argument buffers [tinygrad/runtime/ops_qcom.py:92-115]().

Sources:  
[tinygrad/runtime/ops_qcom.py:1-117]()

---

## OpenCL and WebGPU Backends

### OpenCL (`ops_cl.py`)
- Provides cross-platform GPU execution via OpenCL C kernels and queue management.
- Handles buffer allocation through standard OpenCL memory flags and context creation.

### WebGPU (`ops_webgpu.py`)
- Provides a browser-compatible backend using the WebGPU shading language (`WGSLRenderer`).
- Supports buffer allocation and shader dispatch for web execution environments and Dawn runtimes.

Sources:  
[tinygrad/device.py:17-18](), [tinygrad/runtime/ops_webgpu.py]()

---

## LLVM / CPU Runtime Backend

The CPU and LLVM runtime (`tinygrad/runtime/ops_cpu.py`) compiles kernels into native machine code or LLVM bitcode.

### Key Components

- **`CPUDevice`**: Initializes host-based execution using `HostAllocator` and supports renderers such as `ClangRenderer`, `CPULLVMRenderer`, and `X86Renderer` [tinygrad/runtime/ops_cpu.py:56-65]().
- **`CPUProgram`**: Loads compiled ELF objects (`jit_loader`), manages memory protections (`mprotect` with `PROT_READ | PROT_EXEC`), clears instruction caches (`__clear_cache` / `msync`), and invokes functions via `ctypes.CFUNCTYPE` [tinygrad/runtime/ops_cpu.py:15-43]().

Sources:  
[tinygrad/runtime/ops_cpu.py:1-70]()

---

## Summary Table of GPU Runtimes

| Backend | File | Device Class | Command Queue Class | Graph Execution Support | Renderer(s) |
|---|---|---|---|---|---|
| Metal | `ops_metal.py` | `MetalDevice` | `MetalQueue` | Yes (`MetalGraph`) | `MetalRenderer` [tinygrad/runtime/ops_metal.py:7-108]() |
| CUDA | `ops_cuda.py` | `CUDADevice` | `CUstream` (Driver API) | Yes (`CUDAGraph`) | `CUDARenderer`, `PTXRenderer` [tinygrad/runtime/ops_cuda.py:9-100]() |
| AMD / HIP | `ops_amd.py` | `AMDDevice` | `AMDComputeQueue` | Yes (`HCQGraph`) | `HIPRenderer`, `AMDLLVMRenderer` [tinygrad/runtime/ops_amd.py:11-87]() |
| NVIDIA | `ops_nv.py` | `NVDevice` | `NVQueue` | Yes (`HCQGraph`) | `PTXRenderer`, `NAKRenderer` [tinygrad/runtime/ops_nv.py:14-103]() |
| Qualcomm | `ops_qcom.py` | `QCOMDevice` | `QCOMComputeQueue` | Yes (`HCQGraph`) | `QCOMCLRenderer`, `IR3Renderer` [tinygrad/runtime/ops_qcom.py:9-58]() |
| OpenCL | `ops_cl.py` | OpenCL Device | CL Command Queue | Limited | OpenCL Renderers [tinygrad/device.py:17]() |
| WebGPU | `ops_webgpu.py` | `WebGPUDevice` | N/A | No | `WGSLRenderer` [tinygrad/runtime/ops_webgpu.py]() |
| LLVM / CPU | `ops_cpu.py` | `CPUDevice` | N/A | Varies | `CPULLVMRenderer`, `ClangRenderer` [tinygrad/runtime/ops_cpu.py:8-64]() |

Sources:  
[tinygrad/device.py:17-44](), [tinygrad/runtime/ops_metal.py](), [tinygrad/runtime/ops_cuda.py](), [tinygrad/runtime/ops_amd.py](), [tinygrad/runtime/ops_nv.py](), [tinygrad/runtime/ops_qcom.py](), [tinygrad/runtime/ops_cpu.py]()

---

# Page: Hardware Command Queues (HCQ)

# Hardware Command Queues (HCQ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.gitignore](.gitignore)
- [extra/hcq1/__init__.py](extra/hcq1/__init__.py)
- [extra/hcq1/graph.py](extra/hcq1/graph.py)
- [extra/hcq1/hcq.py](extra/hcq1/hcq.py)
- [extra/hcq1/ops_amd_old.py](extra/hcq1/ops_amd_old.py)
- [extra/hcq1/ops_rdma.py](extra/hcq1/ops_rdma.py)
- [extra/hcq1/remote.py](extra/hcq1/remote.py)
- [extra/hcq1/test_hcq.py](extra/hcq1/test_hcq.py)
- [extra/hcq1/test_hcq_graph.py](extra/hcq1/test_hcq_graph.py)
- [extra/mlx_driver/loopback.py](extra/mlx_driver/loopback.py)
- [extra/perfetto/to_perfetto.py](extra/perfetto/to_perfetto.py)
- [test/amd/test_emu_memory.py](test/amd/test_emu_memory.py)
- [test/device/cl/test_ocl.py](test/device/cl/test_ocl.py)
- [test/external/external_test_hcq.py](test/external/external_test_hcq.py)
- [test/external/external_test_usb_asm24.py](test/external/external_test_usb_asm24.py)
- [test/external/fuzz_graph.py](test/external/fuzz_graph.py)
- [test/mockgpu/usb.py](test/mockgpu/usb.py)
- [test/null/test_hcq2.py](test/null/test_hcq2.py)
- [test/null/test_hcq_iface.py](test/null/test_hcq_iface.py)
- [test/runtime/test_hcq2.py](test/runtime/test_hcq2.py)
- [test/runtime/test_invalid_tensor.py](test/runtime/test_invalid_tensor.py)
- [test/runtime/test_profiler.py](test/runtime/test_profiler.py)
- [test/runtime/test_renderer_failures.py](test/runtime/test_renderer_failures.py)
- [test/runtime/test_subbuffer.py](test/runtime/test_subbuffer.py)
- [test/runtime/test_tensor_cores.py](test/runtime/test_tensor_cores.py)
- [tinygrad/runtime/ops_rdma.py](tinygrad/runtime/ops_rdma.py)
- [tinygrad/runtime/support/usb.py](tinygrad/runtime/support/usb.py)

</details>



## Purpose and Scope

Hardware Command Queues (HCQ) provide a direct, low-level mechanism for hardware control on GPUs (AMD, NVIDIA, Qualcomm Adreno via KGSL) and CPUs. They enable tinygrad to bypass traditional high-level driver abstractions like OpenCL and the CUDA Runtime, directly interacting with GPU command processors via kernel driver ioctls and memory-mapped I/O (MMIO) interfaces. This architecture allows highly efficient command submission with fine-grained synchronization, multi-queue concurrency, and cross-device command graph execution.

Key features include:
- **Direct hardware control** through abstractions like `FileIOInterface` and `MMIOInterface` [tinygrad/runtime/support/usb.py:8]().
- **Fine-grained synchronization** using hardware signals and timeline counters [tinygrad/runtime/support/hcq2.py:64]().
- **Multi-queue management** separating compute and DMA queues via the `HWQueue` base class and backend-specific subclasses [tinygrad/runtime/support/hcq2.py:22]().
- **Graph-based batched command execution** assembling command streams into efficient device submission buffers [tinygrad/runtime/support/hcq2.py:22]().
- **Support for multiple architectures**: AMD (PM4), NVIDIA (QMD), Qualcomm (PKT4/7), CUDA Driver API, and the legacy `extra/hcq1` implementation [extra/hcq1/graph.py:13]().

Sources: [tinygrad/runtime/support/hcq2.py:22-64](), [tinygrad/runtime/support/usb.py:8](), [extra/hcq1/graph.py:13]()

---

## System Architecture

The HCQ subsystem bridges high-level `UOp` execution graphs to low-level hardware command queues. The modern framework resides primarily in `tinygrad/runtime/support/hcq2.py`, handling command queue construction, encoding, and graph batching passes, while `extra/hcq1/` provides the legacy implementation.

### Code Entity and Hardware Mapping

```mermaid
graph TB
    subgraph "High-Level IR Space"
        UOp["UOp (Ops.CALL, Ops.PROGRAM, Ops.STORE) [tinygrad/uop/ops.py]"]
        Buffer["Buffer (memory abstractions) [tinygrad/device.py]"]
    end

    subgraph "HCQ2 Framework Space [tinygrad/runtime/support/hcq2.py]"
        HCQInfo["HCQInfo (metadata for HCQ calls)"]
        HWQueue["HWQueue (command builder base class)"]
        encode_submit["encode_submit(HWQueue)"]
        timeline["timeline() (sync primitive)"]
        ccall["ccall() (C function call UOp)"]
    end

    subgraph "Backend Device Queues Space"
        AMDComputeQueue["AMDComputeQueue [tinygrad/runtime/ops_amd.py]"]
        NVQueue["NVQueue [tinygrad/runtime/ops_nv.py]"]
        QCOMComputeQueue["QCOMComputeQueue [tinygrad/runtime/ops_qcom.py]"]
        CUDAQueue["CUDAQueue [tinygrad/runtime/ops_cuda.py]"]
    end

    subgraph "Kernel Drivers Space"
        KFD["/dev/kfd (AMD HSA kernel driver)"]
        NVGPU["/dev/nvidia* (NVIDIA driver interfaces)"]
        KGSL["/dev/kgsl-3d0 (Qualcomm KGSL)"]
        CUDA_API["CUDA Driver API"]
    end

    UOp --> HWQueue
    Buffer --> HWQueue

    HWQueue --> AMDComputeQueue
    HWQueue --> NVQueue
    HWQueue --> QCOMComputeQueue
    HWQueue --> CUDAQueue

    AMDComputeQueue --> KFD
    NVQueue --> NVGPU
    QCOMComputeQueue --> KGSL
    CUDAQueue --> CUDA_API

    HCQInfo --> encode_submit
    timeline --> HWQueue
    ccall --> HWQueue
```

*Diagram: Bridge from high-level `UOp` graph nodes to `HWQueue` subclasses and kernel drivers via `hcq2.py`.*

Sources: [tinygrad/runtime/support/hcq2.py:22](), [tinygrad/runtime/ops_amd.py:67](), [tinygrad/runtime/ops_nv.py:97](), [tinygrad/runtime/ops_qcom.py:55](), [tinygrad/runtime/ops_cuda.py:28]()

---

## Core Class Hierarchy Overview

The HCQ framework structures device execution around consistent interfaces implemented across backends:

| Class / Concept | Role | Code Pointer |
| --------------- | ---- | ------------ |
| `Compiled` | Device abstraction base | `tinygrad/device.py` |
| `HWQueue` | Base command queue builder | `tinygrad/runtime/support/hcq2.py` |
| `AMDComputeQueue` | AMD PM4 command builder | `tinygrad/runtime/ops_amd.py` |
| `NVQueue` | NVIDIA QMD command builder | `tinygrad/runtime/ops_nv.py` |
| `QCOMComputeQueue` | Qualcomm packet command builder | `tinygrad/runtime/ops_qcom.py` |
| `CUDAQueue` | CUDA stream/queue wrapper | `tinygrad/runtime/ops_cuda.py` |
| `GraphRunner` | Legacy HCQ1 graph execution engine | `extra/hcq1/graph.py:13` |

Sources: [tinygrad/runtime/support/hcq2.py:22](), [tinygrad/runtime/ops_amd.py:67](), [tinygrad/runtime/ops_nv.py:97](), [tinygrad/runtime/ops_qcom.py:55](), [tinygrad/runtime/ops_cuda.py:28](), [extra/hcq1/graph.py:13]()

---

## Hardware Command Queue Workflow

```mermaid
graph TD
    A["UOp Graph (Ops.CALL) [tinygrad/uop/ops.py]"] --> B["sched_batches (tinygrad/runtime/support/hcq2.py)"]
    B --> C["pm_unwrap_multi / pm_bufferize"]
    C --> D["HCQInfo metadata generation"]
    D --> E["encode_submit(HWQueue)"]
    E --> F["HWQueue command stream construction"]
    F --> G["Device submission (ioftls / driver APIs)"]
    G --> H["Hardware Execution"]
    H --> I["Timeline Signal Updates"]
```

*Diagram: End-to-end command queue workflow from high-level scheduling to hardware execution.*

Sources: [tinygrad/runtime/support/hcq2.py:22]()

---

## Signal-Based Synchronization Mechanism

Synchronization relies on 16-byte timeline memory structures managed through `timeline()` UOps:
- **8 bytes**: Counter value (`value`) [tinygrad/runtime/support/hcq2.py:64]()
- **8 bytes**: GPU timestamp (`timestamp`) [tinygrad/runtime/support/hcq2.py:65]()

`HWQueue` exposes methods to interact with these signals:
- `wait(signal, value)`: Blocks queue execution until `signal >= value`.
- `signal(signal, value)`: Atomically updates the signal memory to `value`.
- `timestamp(signal)`: Captures the hardware execution timestamp into the signal struct.

Sources: [tinygrad/runtime/support/hcq2.py:64-65]()

---

## Legacy HCQ1 Implementation (`extra/hcq1`)

The repository retains a legacy HCQ1 implementation under `extra/hcq1/` for reference and historical compatibility. It includes `GraphRunner` in `extra/hcq1/graph.py` which manages command queues, memory allocation via `BumpAllocator`, and dependency tracking through `DepsTracker` before the consolidation into `hcq2.py`.

Sources: [extra/hcq1/graph.py:1-116]()

---

# Page: CPU, Disk, and Remote Backends

# CPU, Disk, and Remote Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/bnxt_driver/connect.py](extra/bnxt_driver/connect.py)
- [extra/bnxt_driver/loopback.py](extra/bnxt_driver/loopback.py)
- [extra/bnxt_driver/test_bnxt.py](extra/bnxt_driver/test_bnxt.py)
- [extra/bnxt_driver/test_bnxt_transport.py](extra/bnxt_driver/test_bnxt_transport.py)
- [extra/mlx_driver/mlxdev.py](extra/mlx_driver/mlxdev.py)
- [extra/remote/bench.py](extra/remote/bench.py)
- [extra/remote/serve.py](extra/remote/serve.py)
- [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/Info.plist](extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/Info.plist)
- [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.cpp](extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.cpp)
- [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.entitlements](extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.entitlements)
- [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.iig](extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.iig)
- [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriverUserClient.cpp](extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriverUserClient.cpp)
- [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriverUserClient.iig](extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriverUserClient.iig)
- [tinygrad/runtime/autogen/bnxt.py](tinygrad/runtime/autogen/bnxt.py)
- [tinygrad/runtime/ops_dsp.py](tinygrad/runtime/ops_dsp.py)
- [tinygrad/runtime/support/nv/ip.py](tinygrad/runtime/support/nv/ip.py)
- [tinygrad/runtime/support/nv/nvdev.py](tinygrad/runtime/support/nv/nvdev.py)
- [tinygrad/runtime/support/rdma/bnxtdev.py](tinygrad/runtime/support/rdma/bnxtdev.py)
- [tinygrad/runtime/support/system.py](tinygrad/runtime/support/system.py)

</details>



This page documents tinygrad's execution backends for non-GPU hardware, focusing on CPU execution (including LLVM and x86 backends), disk-backed tensor storage, DSP acceleration, RDMA hardware interfacing, USB device support, remote execution servers, and the NULL and Python reference backends.

## Overview

Tinygrad provides a cohesive device abstraction to unify diverse backend implementations. While GPU-centric backends target massive parallelism, the CPU, disk, and remote backends handle foundational tasks such as local CPU execution, persistent tensor storage, specialized DSP resources, RDMA networking, and remote PCI forwarding.

| Backend    | File                        | Description                        | Key Features                                    |
|------------|-----------------------------|----------------------------------|------------------------------------------------|
| **CPU**    | [tinygrad/runtime/ops_cpu.py]()    | CPU-based execution                | JIT compiling using LLVM/x86, native multithreading, HCQ integration |
| **Disk**   | [tinygrad/runtime/ops_disk.py]()   | Disk-backed tensors with zero-copy| Memory-mapped files, POSIX shared memory, io_uring I/O acceleration  |
| **DSP**    | [tinygrad/runtime/ops_dsp.py]()    | Qualcomm Hexagon DSP backend       | Custom C-style renderer, RPC execution, ION memory allocator [tinygrad/runtime/ops_dsp.py:12-97]() |
| **RDMA**   | [tinygrad/runtime/ops_rdma.py]()   | Remote Direct Memory Access backend| RDMA device memory registration, send/receive queue support   |
| **USB**    | [tinygrad/runtime/support/usb.py]()| USB GPU and device support         | Asynchronous bulk/control USB transfers, custom device controllers [tinygrad/runtime/support/system.py:8-8]() |
| **Python** | [tinygrad/runtime/ops_python.py]() | Reference Python interpreter       | Pure Python implementation for validation and testing |
| **NULL**   | [tinygrad/runtime/ops_null.py]()   | Mock / Null backend                | No-op device for testing without actual execution         |

Sources: [tinygrad/runtime/ops_dsp.py:12-97](), [tinygrad/runtime/support/system.py:8-8]()

---

## Backend Architecture and Code Entity Mapping

This diagram maps the main backend system names onto their corresponding major classes and files, clarifying the organization of CPU, Disk, DSP, RDMA, USB, NULL, and Python backends within tinygrad.

### Backend Code Entity Mapping Diagram

```mermaid
graph TB
  subgraph Base_Classes
    Compiled["Compiled"]
    Allocator["Allocator"]
  end
  
  subgraph CPU_Backend
    CPUDevice["CPUDevice"]
    CPUProgram["CPUProgram"]
    HostAllocator["HostAllocator"]
    RemotePCIDevice["RemotePCIDevice"]
  end

  subgraph Disk_Backend
    DiskDevice["DiskDevice"]
    DiskAllocator["DiskAllocator"]
    DiskBuffer["DiskBuffer"]
  end
  
  subgraph DSP_Backend
    DSPDevice["DSPDevice"]
    DSPProgram["DSPProgram"]
    DSPAllocator["DSPAllocator"]
    DSPBuffer["DSPBuffer"]
  end

  subgraph Remote_Backends
    RDMADevice["RDMADevice"]
    USB3["USB3"]
    USBASM24CTL["CustomASM24Controller"]
  end

  subgraph Reference_Backends
    NULLDevice["NULLDevice"]
    NULLProgram["NULLProgram"]
    NULLAllocator["NULLAllocator"]
    PythonDevice["PythonDevice"]
    PythonProgram["PythonProgram"]
    PythonAllocator["PythonAllocator"]
  end

  Compiled --> CPUDevice
  Compiled --> DiskDevice
  Compiled --> DSPDevice
  Compiled --> RDMADevice
  Compiled --> NULLDevice
  CPUDevice --> HostAllocator
  CPUDevice --> CPUProgram
  CPUDevice --> RemotePCIDevice
  DiskDevice --> DiskAllocator
  DiskAllocator --> DiskBuffer
  DSPDevice --> DSPAllocator
  DSPAllocator --> DSPBuffer
  DSPDevice --> DSPProgram
  RDMADevice --> RemotePCIDevice
  USB3 --> USBASM24CTL
```

Sources: [tinygrad/runtime/ops_cpu.py:18-70](), [tinygrad/runtime/ops_disk.py:9-131](), [tinygrad/runtime/ops_dsp.py:12-103](), [tinygrad/runtime/ops_rdma.py:1-5](), [tinygrad/runtime/support/usb.py:20-117](), [tinygrad/runtime/ops_null.py:1-17](), [tinygrad/runtime/ops_python.py:1-17](), [tinygrad/device.py:18-19](), [tinygrad/runtime/support/system.py:10-30]()

---

## CPU Backend (ops_cpu.py)

The CPU backend enables execution of tensor operations on the host CPU, supporting various code generation targets including Clang C, LLVM IR, and native x86 machine code.

### Key Classes and Functions

- **`CPUDevice`**: Extends `Compiled`, representing the CPU device runtime [tinygrad/runtime/ops_cpu.py:19-70](). It manages kernel compilation, execution, and memory allocation.
- **`CPUProgram`**: Manages just-in-time compiled CPU kernel binaries using `mmap` with executable permissions or OS-specific memory allocation APIs [tinygrad/runtime/ops_cpu.py:26-51]().
- **`HostAllocator`**: Allocates CPU host memory using `mmap` or standard system allocators [tinygrad/device.py:104-115]().
- **Remote Execution**: `CPUDevice` optionally leverages `RemotePCIDevice` to forward program load and execution commands to remote hosts [tinygrad/runtime/ops_cpu.py:26-27, 61-64]().

Sources: [tinygrad/runtime/ops_cpu.py:19-70](), [tinygrad/device.py:104-115]()

---

## Disk-Backed Backend (ops_disk.py)

The Disk backend allows tensors to persist in files or shared memory using memory mapping, enabling very large tensors backed by disk storage with zero-copy CPU access.

### Key Classes and Functions

- **`DiskDevice`**: Manages a memory-mapped backing file or POSIX shared memory segment, utilizing `madvise` hints where available [tinygrad/runtime/ops_disk.py:13-49]().
- **`DiskAllocator`**: Creates `DiskBuffer` instances referencing mapped memory regions and supports asynchronous I/O batch acceleration on Linux via `io_uring` [tinygrad/runtime/ops_disk.py:73-131]().
- **`DiskBuffer`**: Represents a slice of mapped disk memory with offset addressing support [tinygrad/runtime/ops_disk.py:74-79]().

Sources: [tinygrad/runtime/ops_disk.py:13-131]()

---

## DSP Backend (ops_dsp.py)

The DSP backend targets Qualcomm Hexagon DSPs, using a specialized C-like kernel renderer (`DSPRenderer`), dedicated ION memory allocations (`DSPAllocator`), and an RPC mechanism to execute kernels.

### Components and Data Flow

- **`DSPRenderer`**: Inherits from `ClangRenderer`, customizing code generation for Hexagon DSPs by excluding unsupported operations like `SQRT`, mapping 64-bit integer types, and injecting power management boilerplate (`HAP_power_set`) and timing instrumentation (`HAP_perf_get_time_us`) [tinygrad/runtime/ops_dsp.py:11-46]().
- **`DSPProgram`**: Wraps compiled DSP ELF binaries and executes them via `exec_lib` by preparing remote argument structures (`rpc_prep_args`) and dispatching remote procedure calls (`rpc_sc`) [tinygrad/runtime/ops_dsp.py:58-71]().
- **`DSPAllocator`**: Allocates physically contiguous memory buffers using Qualcomm's ION interface (`ION_IOC_ALLOC`, `ION_IOC_SHARE`), mapping them into virtual address space via `libc.mmap` [tinygrad/runtime/ops_dsp.py:77-97]().

Sources: [tinygrad/runtime/ops_dsp.py:11-97]()

---

## Remote Direct Memory Access (RDMA) Backend

The RDMA backend abstracts high-performance remote direct memory access across network cards and accelerators using specialized drivers like Broadcom NetXtreme (`bnxtdev.py`) and Mellanox (`mlxdev.py`).

### Broadcom NetXtreme (`bnxtdev.py`) and Mellanox (`mlxdev.py`)

- **`BNXTDev`**: Initializes Broadcom NetXtreme PCIe devices, configures firmware via HWRM requests (`hwrm`), sets up backing stores, and manages ring buffers (`BNXTQueue`) and queue pairs for send/receive operations [tinygrad/runtime/support/rdma/bnxtdev.py:52-112]().
- **`MLXDev`**: Manages Mellanox ConnectX devices, establishing command queues (`MLXCmdQueue`) over PCIe memory-mapped input segments to execute firmware commands and configure network interfaces [extra/mlx_driver/mlxdev.py:45-123]().
- **Loopback and Connect Tests**: Utilities like `extra/bnxt_driver/loopback.py` and `extra/bnxt_driver/connect.py` exercise CPU-driven SEND/RECV queue pairs over PHY loopback or inter-host socket connections [extra/bnxt_driver/loopback.py:9-33](), [extra/bnxt_driver/connect.py:20-39]().

Sources: [tinygrad/runtime/support/rdma/bnxtdev.py:52-112](), [extra/mlx_driver/mlxdev.py:45-123](), [extra/bnxt_driver/loopback.py:9-33](), [extra/bnxt_driver/connect.py:20-39]()

---

## USB GPU and Device Support

Tinygrad includes USB device support via libusb-based asynchronous transfer wrappers and macOS DriverKit extensions (`tbgpu`).

### DriverKit Extensions (`TinyGPUDriver`)

- **`TinyGPUDriver`**: Implements macOS DriverKit service lifecycle methods (`Start_Impl`, `Stop_Impl`, `NewUserClient_Impl`) to open PCI devices, configure command spaces, and allocate DMA descriptors (`SetupDMA`, `CreateDMA`) [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.cpp:11-157]().
- **`TinyGPUDriverUserClient`**: Handles user-space RPC requests (`ExternalMethod`), supporting configuration reads/writes, device resets, and DMA segment preparation [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriverUserClient.cpp:99-162]().
- **`USB3`**: Provides asynchronous bulk and control USB transfer handling using `libusb` integration [tinygrad/runtime/support/system.py:8-8]().

Sources: [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriver.cpp:11-157](), [extra/usbgpu/tbgpu/installer/TinyGPUDriverExtension/TinyGPUDriverUserClient.cpp:99-162](), [tinygrad/runtime/support/system.py:8-8]()

---

## Remote Execution Server and Benchmarking

Tinygrad supports remote device forwarding and RPC testing via `extra/remote/serve.py` and `extra/remote/bench.py`.

### Remote Server (`serve.py`)

- Listens on TCP sockets, parsing `RemoteCmd` requests (such as `PROBE`, `MAP_BAR`, `MMIO_READ`, `MMIO_WRITE`, `LOAD_PROG`, and `EXEC_PROG`) to forward low-level hardware operations across machines [extra/remote/serve.py:18-92]().
- `extra/remote/bench.py` benchmarks round-trip PING latency and memory throughput across remote links [extra/remote/bench.py:10-45]().

Sources: [extra/remote/serve.py:18-92](), [extra/remote/bench.py:10-45]()

---

## NULL and Python Backends

### NULL Backend (`ops_null.py`)

- **`NULLDevice`**, **`NULLProgram`**, and **`NULLAllocator`**: Provide lightweight no-op implementations for testing graph compilation and scheduling without hardware execution.

### Python Backend (`ops_python.py`)

- **`PythonDevice`**, **`PythonProgram`**, and **`PythonAllocator`**: Execute operations using pure Python interpreters and `bytearray` storage for reference validation and debugging.

Sources: [tinygrad/runtime/ops_null.py:1-17](), [tinygrad/runtime/ops_python.py:1-17]()

---

# Page: AMD and NVIDIA Low-Level Device Control

# AMD and NVIDIA Low-Level Device Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/amdpci/am_smi.py](extra/amdpci/am_smi.py)
- [extra/amdpci/setup_python_cap.sh](extra/amdpci/setup_python_cap.sh)
- [extra/nv_gpu_driver/nv_ioctl.py](extra/nv_gpu_driver/nv_ioctl.py)
- [extra/qcom_gpu_driver/a6xx.xml.h](extra/qcom_gpu_driver/a6xx.xml.h)
- [extra/qcom_gpu_driver/adreno_pm4.xml](extra/qcom_gpu_driver/adreno_pm4.xml)
- [extra/qcom_gpu_driver/msm_kgsl.py](extra/qcom_gpu_driver/msm_kgsl.py)
- [extra/qcom_gpu_driver/opencl_ioctl.py](extra/qcom_gpu_driver/opencl_ioctl.py)
- [extra/remote/bench.py](extra/remote/bench.py)
- [extra/remote/serve.py](extra/remote/serve.py)
- [test/external/external_test_am.py](test/external/external_test_am.py)
- [test/external/external_test_am_fault_recovery.py](test/external/external_test_am_fault_recovery.py)
- [test/external/external_test_gpu_crash.py](test/external/external_test_gpu_crash.py)
- [tinygrad/runtime/autogen/am/__init__.py](tinygrad/runtime/autogen/am/__init__.py)
- [tinygrad/runtime/autogen/am/fw.py](tinygrad/runtime/autogen/am/fw.py)
- [tinygrad/runtime/autogen/am/pmc.py](tinygrad/runtime/autogen/am/pmc.py)
- [tinygrad/runtime/autogen/am/regs.py](tinygrad/runtime/autogen/am/regs.py)
- [tinygrad/runtime/support/am/amdev.py](tinygrad/runtime/support/am/amdev.py)
- [tinygrad/runtime/support/am/ip.py](tinygrad/runtime/support/am/ip.py)
- [tinygrad/runtime/support/amd.py](tinygrad/runtime/support/amd.py)
- [tinygrad/runtime/support/memory.py](tinygrad/runtime/support/memory.py)
- [tinygrad/runtime/support/nv/ip.py](tinygrad/runtime/support/nv/ip.py)
- [tinygrad/runtime/support/nv/nvdev.py](tinygrad/runtime/support/nv/nvdev.py)
- [tinygrad/runtime/support/system.py](tinygrad/runtime/support/system.py)

</details>



This page documents the user-space low-level device control layers for AMD and NVIDIA GPUs implemented within the tinygrad codebase. The AMD stack is primarily found under `tinygrad/runtime/support/am/` and NVIDIA under `tinygrad/runtime/support/nv/`. These layers provide direct PCI/VFIO access, MMIO register mapping via BARs, device discovery, firmware loading and flashing, management of major IP blocks (such as GMC, SMU, GFX, PSP, IH, SDMA, and GSP/Falcon), virtual memory page table handling, and system management tooling (`am_smi`).

Sources: [tinygrad/runtime/support/am/amdev.py:1-118](), [tinygrad/runtime/support/am/ip.py:1-121](), [tinygrad/runtime/support/nv/nvdev.py:1-135](), [tinygrad/runtime/support/nv/ip.py:1-129](), [extra/amdpci/am_smi.py:1-170]()

---

## 1. Device Discovery, PCI/VFIO Access, and BAR Mapping

Device discovery bridges physical PCIe devices to the user-space driver layer. The `PCIDevice` class in `tinygrad/runtime/support/system.py` handles device enumeration, configuration space read/write, bar resizing, resets, and IOMMU mapping via VFIO [tinygrad/runtime/support/system.py:54-117]().

For AMD devices, `AMDev` (`tinygrad/runtime/support/am/amdev.py`) parses the binary discovery table from the VRAM BAR to identify hardware IP blocks and their register offsets [tinygrad/runtime/support/am/amdev.py:13-70](). For NVIDIA devices, `NVDev` (`tinygrad/runtime/support/nv/nvdev.py`) maps BAR 0 for MMIO and BAR 1 for VRAM, querying boot registers like `NV_PMC_BOOT_0` to identify architecture and MMU version [tinygrad/runtime/support/nv/nvdev.py:73-135]().

### Device Initialization and Code Entity Flow

```mermaid
flowchart TB
    subgraph NaturalLanguage ["System Discovery"]
        A["PCI Bus Scan"] --> B["Open PCIDevice"]
    end
    subgraph CodeSpace ["Code Entity Space"]
        B --> C["PCIDevice.map_bar(0)"]
        C --> D["AMDev.__init__ / NVDev.__init__"]
        D --> E["AMFirmware / NV_GSP"]
        E --> F["IP Block Initialization"]
    end
```

Sources: [tinygrad/runtime/support/am/amdev.py:13-70](), [tinygrad/runtime/support/nv/nvdev.py:73-135](), [tinygrad/runtime/support/system.py:54-117]()

---

## 2. IP Block Architecture

Both AMD and NVIDIA architectures partition hardware functionality into discrete Intellectual Property (IP) blocks. In tinygrad, these blocks inherit from base classes (`AM_IP`, `AM_SOC`, `AM_GMC` in `tinygrad/runtime/support/am/ip.py`, and `NV_IP`, `NV_FLCN`, `NV_GSP` in `tinygrad/runtime/support/nv/ip.py`) [tinygrad/runtime/support/am/ip.py:8-121](), [tinygrad/runtime/support/nv/ip.py:13-129]().

### AMD IP Blocks
- `AM_SOC`: Manages interrupt clients, doorbells, and PCIe routing [tinygrad/runtime/support/am/ip.py:15-51]().
- `AM_GMC`: Graphics Memory Controller handling VM hubs, aperture base/top locations, and TLB invalidations via `flush_tlb()` [tinygrad/runtime/support/am/ip.py:52-121]().
- `AM_IH`: Interrupt handler mapping client IDs to IRQ sources.
- `AM_PSP`: Platform Security Processor.
- `AM_SMU`: System Management Unit for power and thermal metrics.
- `AM_GFX`: Graphics command processor and queue management.
- `AM_SDMA`: System DMA engines.

### NVIDIA IP Blocks
- `NV_FLCN` / `NV_FLCN_COT`: Falcon microcontrollers responsible for secure boot and microcode initialization [tinygrad/runtime/support/nv/ip.py:93-129]().
- `NV_GSP`: GPU System Processor, driving RPC message queues (`NVRpcQueue`) [tinygrad/runtime/support/nv/ip.py:19-92]().

### IP Block Inheritance and Code Mapping

```mermaid
classDiagram
    class AM_IP {
        +AMDev adev
        +init_sw()
        +init_hw()
        +fini_hw()
    }
    class AM_SOC {
        +doorbell_enable()
    }
    class AM_GMC {
        +flush_hdp()
        +flush_tlb()
    }
    class NV_IP {
        +NVDev nvdev
    }
    class NV_GSP {
        +init_sw()
        +init_hw()
    }
    AM_IP <|-- AM_SOC
    AM_IP <|-- AM_GMC
    NV_IP <|-- NV_GSP
```

Sources: [tinygrad/runtime/support/am/ip.py:8-121](), [tinygrad/runtime/support/nv/ip.py:13-129]()

---

## 3. Firmware Loading and RPC Communication

### AMD Firmware Loading
Firmware management is centralized in `AMFirmware` (`tinygrad/runtime/support/am/amdev.py`). It fetches, verifies via `fetch_fw()`, and parses binaries for SOS (Secure OS), SMU, SDMA, graphics command processor microcode (PFP, ME, MEC), IMU, and RLC [tinygrad/runtime/support/am/amdev.py:25-110]().

### NVIDIA RPC Queues
NVIDIA firmware communication relies on `NVRpcQueue` (`tinygrad/runtime/support/nv/ip.py`), which interfaces with the GSP firmware through shared memory queues, header checksumming (`_checksum`), and asynchronous record transmission (`send_rpc()`, `read_resp()`) [tinygrad/runtime/support/nv/ip.py:19-86]().

Sources: [tinygrad/runtime/support/am/amdev.py:25-110](), [tinygrad/runtime/support/nv/ip.py:19-86]()

---

## 4. Virtual Memory, Page Tables, and MMU

Virtual memory management is handled by `AMMemoryManager` for AMD and `NVMemoryManager` for NVIDIA, utilizing multi-level page table structures (`AMPageTableEntry`, `NVPageTableEntry`) [tinygrad/runtime/support/am/amdev.py](), [tinygrad/runtime/support/nv/nvdev.py:32-72]().

The `PageTableTraverseContext` class in `tinygrad/runtime/support/memory.py` walks page table hierarchies, handles on-demand page table allocation (`create_pts`), and validates mappings against address spaces (`AddrSpace.PHYS`, `AddrSpace.SYS`) [tinygrad/runtime/support/memory.py:111-132](). Tested extensively in `test/external/external_test_am.py` [test/external/external_test_am.py:63-166]().

Sources: [tinygrad/runtime/support/memory.py:111-132](), [tinygrad/runtime/support/nv/nvdev.py:32-72](), [test/external/external_test_am.py:63-166]()

---

## 5. Tooling and Diagnostics

- `am_smi.py`: Located in `extra/amdpci/am_smi.py`, `AMSMI` inherits from `AMDev` to provide read-only monitoring of temperatures, voltages, power usage, and SMU metric tables without resetting the device [extra/amdpci/am_smi.py:65-168]().
- `nv_ioctl.py`: Located in `extra/nv_gpu_driver/nv_ioctl.py`, this diagnostic harness intercepts NVIDIA kernel ioctl calls and RM control structures using assembly trampolines [extra/nv_ioctl.py:35-146]().
- Remote Server (`extra/remote/serve.py`): Facilitates remote GPU management over TCP sockets, processing commands for BAR mapping, MMIO read/write, and program execution [extra/remote/serve.py:18-92]().

Sources: [extra/amdpci/am_smi.py:65-168](), [extra/nv_gpu_driver/nv_ioctl.py:35-146](), [extra/remote/serve.py:18-92]()

---

# Page: Autogenerated Bindings

# Autogenerated Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autogen.yml](.github/workflows/autogen.yml)
- [extra/amdpci/proclogs.py](extra/amdpci/proclogs.py)
- [tinygrad/runtime/autogen/__init__.py](tinygrad/runtime/autogen/__init__.py)
- [tinygrad/runtime/autogen/am/am.py](tinygrad/runtime/autogen/am/am.py)
- [tinygrad/runtime/autogen/am/pm4_nv.py](tinygrad/runtime/autogen/am/pm4_nv.py)
- [tinygrad/runtime/autogen/am/pm4_soc15.py](tinygrad/runtime/autogen/am/pm4_soc15.py)
- [tinygrad/runtime/autogen/amd_gpu.py](tinygrad/runtime/autogen/amd_gpu.py)
- [tinygrad/runtime/autogen/comgr.py](tinygrad/runtime/autogen/comgr.py)
- [tinygrad/runtime/autogen/cuda.py](tinygrad/runtime/autogen/cuda.py)
- [tinygrad/runtime/autogen/hsa.py](tinygrad/runtime/autogen/hsa.py)
- [tinygrad/runtime/autogen/io_uring.py](tinygrad/runtime/autogen/io_uring.py)
- [tinygrad/runtime/autogen/kfd.py](tinygrad/runtime/autogen/kfd.py)
- [tinygrad/runtime/autogen/libc.py](tinygrad/runtime/autogen/libc.py)
- [tinygrad/runtime/autogen/libusb.py](tinygrad/runtime/autogen/libusb.py)
- [tinygrad/runtime/autogen/mesa.py](tinygrad/runtime/autogen/mesa.py)
- [tinygrad/runtime/autogen/nv_570.py](tinygrad/runtime/autogen/nv_570.py)
- [tinygrad/runtime/autogen/nv_580.py](tinygrad/runtime/autogen/nv_580.py)
- [tinygrad/runtime/autogen/nv_615.py](tinygrad/runtime/autogen/nv_615.py)
- [tinygrad/runtime/autogen/nvjitlink.py](tinygrad/runtime/autogen/nvjitlink.py)
- [tinygrad/runtime/autogen/nvrtc.py](tinygrad/runtime/autogen/nvrtc.py)
- [tinygrad/runtime/autogen/opencl.py](tinygrad/runtime/autogen/opencl.py)
- [tinygrad/runtime/autogen/pci.py](tinygrad/runtime/autogen/pci.py)
- [tinygrad/runtime/autogen/rocprof.py](tinygrad/runtime/autogen/rocprof.py)
- [tinygrad/runtime/autogen/vfio.py](tinygrad/runtime/autogen/vfio.py)
- [tinygrad/runtime/support/autogen.py](tinygrad/runtime/support/autogen.py)

</details>



This page details the autogenerated `ctypes` bindings located in the `tinygrad/runtime/autogen/` directory. These bindings serve as Python interfaces to a variety of low-level system libraries and hardware-specific APIs, including:

- CUDA, HIP, OpenCL, Metal GPU runtimes
- LLVM and Clang compiler libraries
- KFD (AMD Kernel Fusion Driver) and AMD GPU registers/command queue descriptors
- NVIDIA driver headers and register maps (`nv_570`, `nv_580`, `nv_610`, `nv_615`, `nv_regs`)
- Mesa 3D graphics stack (`mesa.py`)
- System libraries: `libc`, `libusb`, `PCI`, `io_uring`, `vfio`
- Network/RDMA drivers (`mlx5`, `bnxt`) and Qualcomm DSP/LLVM extensions (`kgsl`, `qcom_dsp`, `llvm_qcom`)

The page also describes the `.github/workflows/autogen.yml` GitHub Actions workflow responsible for automatically regenerating these bindings and the core generation tooling implemented in `tinygrad/runtime/support/autogen.py`.

The primary goal of these autogenerated bindings is to enable `tinygrad` to interact directly with hardware and system services in a performant manner without requiring manual C/C++ wrapper code, facilitating rapid adaptation to evolving hardware interfaces and system library updates.

---

## Generation Process

The bindings are generated by parsing C header files using `libclang` and transforming this information into Python `ctypes` binding code. The process is fully automated through a combination of a Python script (`tinygrad/runtime/support/autogen.py`) [tinygrad/runtime/support/autogen.py:1-289]() and a CI workflow (`.github/workflows/autogen.yml`) [.github/workflows/autogen.yml:1-103]().

### Core Generation Tool: `autogen.py`

Located at `tinygrad/runtime/support/autogen.py`, this script parses C header files using `libclang`, extracts type and function definitions, and emits Python source code utilizing `ctypes` [tinygrad/runtime/support/autogen.py:1-289]().

Key features:
- Parses functions, structs, unions, enums, typedefs, and macros [tinygrad/runtime/support/autogen.py:102-289]().
- Handles complex C features including anonymous structs/unions, bitfields, and function pointer types [tinygrad/runtime/support/autogen.py:29-123]().
- Recursively extracts nested fields for complete struct definitions via `all_fields` [tinygrad/runtime/support/autogen.py:30-35]().
- Applies customizable transformation rules for Python naming and type mappings [tinygrad/runtime/support/autogen.py:82-111]().
- Generates Python classes decorated with `@c.record` for struct definitions, registering fields and offsets [tinygrad/runtime/support/autogen.py:102-289]().
- Supports generating `@dll.bind` decorated functions for native library bindings with full type annotations [tinygrad/runtime/support/autogen.py:102-289]().

Important components and functions include:
- `gen(name, files, ...)`: Main function generating a `.py` binding module for given headers and parameters [tinygrad/runtime/support/autogen.py:102-105]().
- `unwrap_cursor(c)`: Validates and unwraps a `CXCursor` [tinygrad/runtime/support/autogen.py:5-7]().
- `children(c)`: Returns cursors of child nodes in the AST [tinygrad/runtime/support/autogen.py:9-17]().
- `fields(t)`: Extracts fields from a struct type [tinygrad/runtime/support/autogen.py:19-27]().
- `all_fields(t, off)`: Flattens anonymous structs/unions recursively with offset adjustment [tinygrad/runtime/support/autogen.py:30-35]().
- `tname(t)`: Resolves C types to Python `ctypes` strings, including pointers and function pointers [tinygrad/runtime/support/autogen.py:112-123]().

### Data Flow Diagram for Binding Generation

```mermaid
graph TD
  A["C Header Files"] --> B["libclang Parser (CXTranslationUnit)"]
  B --> C["AST Extraction"]
  C --> D["tinygrad/runtime/support/autogen.py (gen)"]
  D --> E["Parsed Functions, Structs, Enums, Macros"]
  E --> F["Python ctypes Binding Code Generated"]
  F --> G["tinygrad/runtime/autogen/*.py Files"]
  G --> H["tinygrad Runtime Device Backends & Libraries"]

  subgraph AutogenSupport["autogen.py Components"]
    D1["gen(name, files, ...)"]
    D2["unwrap_cursor(c)"]
    D3["children(c)"]
    D4["fields(type)"]
    D5["all_fields(type, offset)"]
    D6["tname(type)"]
  end

  D --> D1
  D1 --> D2
  D1 --> D3
  D1 --> D4
  D1 --> D5
  D1 --> D6
```

Sources:
- [tinygrad/runtime/support/autogen.py:1-289]()
- [tinygrad/runtime/autogen/__init__.py:34-55]()
- [.github/workflows/autogen.yml:40-59]()

---

## Autogen GitHub Actions Workflow

The `.github/workflows/autogen.yml` file defines the continuous integration workflow for generating and verifying these bindings. It triggers on:
- Push events to `master` [.github/workflows/autogen.yml:10-12]()
- Pull requests affecting autogen source files [.github/workflows/autogen.yml:13-17]()
- Manual workflow dispatch [.github/workflows/autogen.yml:18-22]()

### Workflow Steps

The workflow contains two main jobs:
1. **Ubuntu/Linux Autogen Job**: Checks out code, sets up the environment with AMD, LLVM, and autogen dependencies, deletes existing autogenerated files (excluding platform-specific or manual exceptions), imports modules to trigger regeneration via `tinygrad.runtime.autogen`, and checks for git differences [.github/workflows/autogen.yml:25-73]().
2. **macOS Autogen Job**: Regenerates macOS-specific bindings (`metal.py`, `iokit.py`, `corefoundation.py`) and checks for diffs [.github/workflows/autogen.yml:74-103]().

### Workflow Execution Diagram

```mermaid
graph TD
  A["Trigger: Push / PR / Manual"] --> B["autogen.yml Workflow"]

  subgraph UbuntuJob["Ubuntu Autogen Job"]
    B1["Checkout Code"] --> B2["Setup Environment"]
    B2 --> B3["Delete Existing Autogen Files"]
    B3 --> B4["Import Modules via python3 -c"]
    B4 --> B5["tinygrad/runtime/autogen/__getattr__()"]
    B5 --> B6["autogen.py gen() Execution"]
    B6 --> B7["git diff Check"]
    B7 -->|No differences| B8["Success"]
    B7 -->|Differences| B9["Fail and Upload Patch Artifact"]
  end

  subgraph MacJob["macOS Autogen Job"]
    C1["Checkout Code"] --> C2["Setup macOS Environment"]
    C2 --> C3["Remove macOS Autogen Files"]
    C3 --> C4["Import metal, iokit, corefoundation"]
    C4 --> C5["Code Generation"]
    C5 --> C6["git diff Check"]
    C6 -->|No differences| C7["Success"]
    C6 -->|Differences| C8["Fail & Upload Patch"]
  end

  B --> B1
  B --> C1
```

Sources:
- [.github/workflows/autogen.yml:1-103]()
- [tinygrad/runtime/autogen/__init__.py:34-55]()

---

## `tinygrad/runtime/autogen/__init__.py`

This module serves as the central dynamic loader and generator coordinator. It exposes the `load` function which checks for the presence of the generated Python module file, checks if `REGEN=1` is set, fetches/extracts required source archives, and invokes `autogen.py` [tinygrad/runtime/autogen/__init__.py:34-55]().

It also overrides `__getattr__` to lazy-load binding modules on demand [tinygrad/runtime/autogen/__init__.py:59-92]().

### Autogen Modules Table

| Module Name | Source / Headers | Purpose / Backend |
| --- | --- | --- |
| `libc` | System libc6-dev headers | POSIX libc functions and memory/mmap management [tinygrad/runtime/autogen/__init__.py:61-65]() |
| `cuda` | NVIDIA CUDA Runtime headers | CUDA driver/runtime API wrappers [tinygrad/runtime/autogen/__init__.py:68]() |
| `nvrtc` | NVIDIA Runtime Compilation headers | JIT compiling CUDA/PTX code [tinygrad/runtime/autogen/__init__.py:69]() |
| `nvjitlink` | NVIDIA JIT linker headers | Linking CUDA code at runtime [tinygrad/runtime/autogen/__init__.py:70]() |
| `opencl` | Khronos OpenCL headers | OpenCL compute backend API [tinygrad/runtime/autogen/__init__.py:67]() |
| `kfd` | AMD Kernel Fusion Driver (KFD) ioctls | Kernel driver interface for AMD GPUs [tinygrad/runtime/autogen/__init__.py:71]() |
| `nv_570` / `nv_580` / `nv_610` / `nv_615` | NVIDIA kernel open GPU module headers | Low-level NVIDIA GPU driver interfaces [tinygrad/runtime/autogen/__init__.py:72-83]() |
| `comgr` / `comgr_3` | ROCm COMGR library headers | AMD code object manager for GPU compilation [tinygrad/runtime/autogen/__init__.py:45]() |
| `hsa` | Heterogeneous System Architecture API | AMD GPU low-level buffer and HSA interface [tinygrad/runtime/autogen/__init__.py:45]() |
| `hip` | AMD HIP API headers | Heterogeneous-compute Interface for Portability [tinygrad/runtime/autogen/__init__.py:45]() |
| `amd_gpu`, `amdgpu_kd`, `amdgpu_drm` | ROCm and AMD GPU register/DRM headers | AMD GPU registers and Direct Rendering Manager [tinygrad/runtime/autogen/__init__.py:45]() |
| `am` | AMD Memory Queue Descriptor (MQD) | GPU command queue descriptor structures [tinygrad/runtime/autogen/__init__.py:46]() |
| `nv_regs` | NVIDIA GPU register definitions | NVIDIA low-level hardware registers [tinygrad/runtime/autogen/__init__.py:47]() |
| `io_uring` | Linux io_uring headers | Asynchronous I/O interface [tinygrad/runtime/autogen/__init__.py:48]() |
| `pci` / `vfio` | Linux PCI and VFIO headers | User-space device access and BAR mapping [tinygrad/runtime/autogen/__init__.py:48]() |
| `llvm` | LLVM C API headers | LLVM compiler infrastructure [tinygrad/runtime/autogen/__init__.py:49]() |
| `webgpu` | Dawn WebGPU library headers | WebGPU compute backend [tinygrad/runtime/autogen/__init__.py:50]() |
| `kgsl` / `qcom_dsp` | Qualcomm GPU and DSP headers | Adreno GPU and DSP interfaces [tinygrad/runtime/autogen/__init__.py:51]() |
| `libusb` | libusb USB library headers | USB device communications [tinygrad/runtime/autogen/__init__.py:52]() |
| `mesa` | Mesa 3D graphics library headers | NIR shader and GPU driver API [tinygrad/runtime/autogen/__init__.py:53]() |
| `mlx5` / `bnxt` | Mellanox and Broadcom NIC headers | Network driver and RDMA interfaces [tinygrad/runtime/autogen/__init__.py:56]() |
| `metal`, `iokit`, `corefoundation` | Apple macOS frameworks | Metal GPU runtime and system services on macOS [.github/workflows/autogen.yml:88-89]() |

Sources:
- [tinygrad/runtime/autogen/__init__.py:1-200]()
- [.github/workflows/autogen.yml:40-58]()

---

## Example Autogenerated Bindings

### 1. Mesa (`mesa.py`)
Provides `ctypes` bindings to Mesa 3D graphics libraries, enabling NIR shader manipulation and driver communication [tinygrad/runtime/autogen/mesa.py:1-25](). Struct layouts and function bindings are established using `@c.record` and `@dll.bind` [tinygrad/runtime/autogen/mesa.py:18-30]().

Sources:
- [tinygrad/runtime/autogen/mesa.py:1-35]()

### 2. KFD (`kfd.py`)
Wraps ioctl argument structures for the AMD Kernel Fusion Driver (`kfd_ioctl.h`), facilitating queue creation, memory policies, and device info queries [tinygrad/runtime/autogen/kfd.py:1-110]().

Sources:
- [tinygrad/runtime/autogen/kfd.py:1-110]()

### 3. AMD GPU Registers and HSA (`hsa.py` and `am/am.py`)
Defines union structs, bitfields, and register constants (such as `union_SQ_BUF_RSRC_WORD0`, `union_COMPUTE_TMPRING_SIZE`) reflecting hardware register formats [tinygrad/runtime/autogen/hsa.py:7-118](). These bindings are utilized by tooling like `extra/amdpci/proclogs.py` to parse and decode AMDGPU register logs [extra/amdpci/proclogs.py:40-59]().

Sources:
- [tinygrad/runtime/autogen/hsa.py:7-118]()
- [tinygrad/runtime/autogen/am/am.py:1-259]()
- [extra/amdpci/proclogs.py:40-59]()

### 4. NVIDIA NVRTC (`nvrtc.py`)
Exposes runtime compilation APIs (`nvrtcCreateProgram`, `nvrtcCompileProgram`, `nvrtcGetPTX`) enabling JIT compilation of CUDA source code [tinygrad/runtime/autogen/nvrtc.py:9-52]().

Sources:
- [tinygrad/runtime/autogen/nvrtc.py:9-52]()

---

# Summary

The `tinygrad/runtime/autogen/` ctypes bindings form an automated interface layer connecting `tinygrad`'s Python runtime directly to hardware runtimes, kernel drivers, and system libraries. Generated via `autogen.py` and maintained through CI workflows, they ensure precise type and struct alignment with upstream C headers.

Sources:
- [tinygrad/runtime/support/autogen.py:1-289]()
- [tinygrad/runtime/autogen/__init__.py:1-200]()
- [.github/workflows/autogen.yml:1-103]()

---

# Page: Multi-Device and Distributed Computing

# Multi-Device and Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)

</details>



## Purpose and Scope

Multi-device and distributed computing in tinygrad enable tensor computations to be executed across multiple hardware units such as GPUs or CPUs. This functionality facilitates both data parallelism (splitting tensors across batches) and model parallelism (splitting tensors along specific axes). The system abstracts tensor partitioning through sharding mechanisms and manages efficient inter-device communication via collective operations like AllReduce.

At the core of this system is the transformation of multi-device tensor operations into device-specific execution schedules with embedded communication primitives, primarily orchestrated by the `multi_pm` pattern matcher in `tinygrad/schedule/multi.py` [tinygrad/schedule/multi.py:28-45]().

- For detailed mechanisms of tensor sharding, axis tracking, and buffer management, see the child page **[Tensor Sharding and Distribution](#8.1)**.
- For comprehensive descriptions of collective communication algorithms, context variables controlling communication strategies, and benchmarking, see **[AllReduce and Communication](#8.2)**.

Sources: [tinygrad/schedule/multi.py:28-45](), [tinygrad/uop/ops.py:2-5](), [tinygrad/schedule/allreduce.py:1-5]()

---

## System Overview

tinygrad represents multi-device tensors in its Unified Operation (UOp) graph using `Ops.MSELECT` for selecting device shards and `Ops.MSTACK` for combining per-device tensors into a distributed tensor [tinygrad/uop/ops.py:2-5](). These operations work with a tuple of device strings that identify the physical devices involved (e.g., `("CUDA:0", "CUDA:1")`).

The logical sharding of tensors is controlled by the user-facing APIs `shard` and `shard_`, which partition tensors along specified axes, introducing an additional device axis annotated with `AxisType.DEVICE` to mark the distributed dimension [tinygrad/uop/ops.py:2-5](). The multi-device execution pipeline rewrites these high-level multi-device UOps into per-device schedules interleaved with efficient inter-device communication operations.

### Multi-Device Execution Pipeline

```mermaid
graph TD
    T["Tensor.shard(axis=0)"]
    U["UOp(Ops.MSTACK / Ops.MSELECT)\n(Multi-device Tensor UOps)"]
    PM["multi_pm\n(Pattern Matcher in tinygrad/schedule/multi.py)"]
    COMM["Communication Ops\n(e.g. Ops.ALLREDUCE, Ops.COPY)"]
    LOC["Per-Device UOps\n(ALU, REDUCE, VIEW)"]
    SCHED["ScheduleItem\n(Device-Specific Execution)"]
    RUN["run_linear / TinyJit Execution"]

    T --> U
    U --> PM
    PM -->|Rewrites| COMM
    PM -->|Rewrites| LOC
    COMM & LOC --> SCHED
    SCHED --> RUN
```

This pipeline works as follows:

1. **Tensor Sharding:** High-level APIs convert tensors into multi-device UOps with `MSTACK` and `MSELECT`, annotating the device splits [tinygrad/uop/ops.py:2-5]().
2. **Pattern Matching:** The `multi_pm` pattern matcher rewrites these multi-device ops into device-local kernel graphs augmented with communication ops such as `ALLREDUCE` for synchronization [tinygrad/schedule/multi.py:28-49]().
3. **Communication:** Primitive collective operations, including AllReduce, are inserted where needed to combine data across devices [tinygrad/schedule/multi.py:47-49]().
4. **Scheduling & Execution:** Device-specific schedules are generated and executed via run_linear or JIT to perform physical computation and communication [tinygrad/schedule/__init__.py:31-79]().

Sources: [tinygrad/schedule/multi.py:28-49](), [tinygrad/uop/ops.py:2-5](), [tinygrad/schedule/__init__.py:31-79]()

---

## Core Abstractions

### Tensor Sharding and Distribution

Tensor sharding partitions a tensor along a designated axis, distributing slices across multiple devices. This transformation embeds a logical device axis using `AxisType.DEVICE` so the system tracks data locality explicitly [tinygrad/uop/ops.py:2-3]().

Key UOps and Concepts:

```mermaid
graph TD
  subgraph "UOp Primitives (tinygrad/uop/ops.py)"
    MSELECT["Ops.MSELECT\n(Select device shard)"]
    MSTACK["Ops.MSTACK\n(Stack device shards)"]
    ALLREDUCE["Ops.ALLREDUCE\n(Collective reduce operation)"]
    UNSHARD["Ops.UNSHARD\n(Represents sharded tensor)"]
  end

  subgraph "Scheduling & Rewrite Logic (tinygrad/schedule/multi.py)"
    PM["multi_pm Pattern Matcher"]
    ALU_MULTI["alu_multi\n(ALU ops on multi-device)"]
    REDUCE_MULTI["reduce_multi\n(Reduce ops)"]
    RESHAPE_MULTI["reshape_multi"]
    SHARD_SRCS["shard_srcs\n(Shard normalization)"]
  end

  MSELECT --> PM
  MSTACK --> PM
  UNSHARD --> PM

  PM --> ALU_MULTI
  PM --> REDUCE_MULTI
  PM --> RESHAPE_MULTI
  ALU_MULTI --> SHARD_SRCS
```

- `Ops.MSTACK` combines tensors from multiple devices into one multi-device tensor [tinygrad/uop/ops.py:2-5]().
- `Ops.MSELECT` extracts the tensor shard for a specific device [tinygrad/uop/ops.py:2-5]().
- `Ops.UNSHARD` labels tensors that are split along a device axis [tinygrad/uop/ops.py:2-5]().
- The `multi_pm` pattern matcher handles the rewriting of these multi-device primitives into per-device operations and communication instructions [tinygrad/schedule/multi.py:28-45]().

Higher-level APIs facilitate applying sharding semantics, enabling tensors to be partitioned seamlessly across hardware [tinygrad/schedule/multi.py:54-76]().

For a comprehensive explanation of the underlying mechanisms, refer to **[Tensor Sharding and Distribution](#8.1)**.

Sources: [tinygrad/schedule/multi.py:28-76](), [tinygrad/uop/ops.py:2-5]()

---

### AllReduce and Collective Communication

Collective communication operations synchronize computations involving sharded tensors, especially reductions across device partitions. The collective AllReduce operation is a fundamental primitive to combine data from multiple devices efficiently.

This is embodied by `Ops.ALLREDUCE` in the UOp graph [tinygrad/uop/ops.py:2-3](). tinygrad implements multiple AllReduce algorithms, selected dynamically based on tensor sizes and device topology. The key implementation function is `handle_allreduce` in `schedule/allreduce.py` [tinygrad/schedule/multi.py:47-49]():

```mermaid
graph LR
  subgraph "AllReduce Logic (schedule/allreduce.py)"
    HA["handle_allreduce(buf: UOp, red: UOp)"]
  end

  subgraph "Config Context Variables"
    RING["RING"]
    ALL2ALL["ALL2ALL"]
  end

  RING --> HA
  ALL2ALL --> HA

  HA --> NAIVE["Naive Implementation\n(Elementwise copy and sum)"]
  HA --> RING_STRAT["Ring Algorithm\n(Bandwidth-efficient token ring)"]
  HA --> ALL2ALL_STRAT["All-to-All Algorithm\n(Direct chunk exchanges)"]
```

Details of communication strategies:

- **Naive:** Simple, direct copies and reductions across devices. Suitable for small tensors or debugging [tinygrad/schedule/multi.py:24-35]().
- **Ring:** Implements a ring-based token passing protocol, reducing peak bandwidth demand for large tensor reductions.
- **All-to-All:** Permits direct chunks exchanges among all devices, reducing latency.

The efficient collective operations are crucial to maintain performance scaling when training large models across multiple GPUs or devices.

A detailed explanation with benchmarks and strategy comparisons is provided in **[AllReduce and Communication](#8.2)**.

Sources: [tinygrad/schedule/multi.py:24-49](), [tinygrad/uop/ops.py:2-3]()

---

## Multi-Device Memory Management and Optimizations

tinygrad's multi-device infrastructure carefully manages memory utilization and correctness across shards:

- **Gradient Computation:** Ensures that gradients propagate correctly across shards without duplication or missing contributions [tinygrad/mixin/gradient.py:90-91]().
- **`mstack_early_shrink`:** An optimization that moves shrinking (`Ops.SHRINK`) operations earlier in the multi-device stacking pipeline to minimize data movement between devices [tinygrad/schedule/multi.py:14-22]().
- **`ALLREDUCE_CAST`:** A runtime configuration allowing allreduce operations to perform intermediate copies in lower precision types (e.g., bfloat16) before accumulating in full precision float32, reducing communication bandwidth [tinygrad/schedule/multi.py:115-118]().
- **Hardware-Level Optimizations:** Support for peer-to-peer transfers and remote direct memory access enables efficient cross-device communication across networked nodes.

These optimizations synergize with the scheduling and communication layers to minimize memory usage and latency in distributed workflows.

Sources: [tinygrad/schedule/multi.py:14-22](), [tinygrad/schedule/multi.py:115-118](), [tinygrad/mixin/gradient.py:90-91]()

---

## Child Pages

- **[Tensor Sharding and Distribution](#8.1):** Detailed presentation of MSTACK/MSELECT UOps, the `multi_pm` rewriting engine inside `schedule/multi.py`, sharding semantics, multi-device buffer lifetimes, and tensor slicing APIs.
- **[AllReduce and Communication](#8.2):** In-depth coverage of collective algorithm implementations (naive, ring, all-to-all), context variables controlling communication patterns, multi-device synchronization mechanisms, RDMA backend integration, and thorough benchmarking.

---

## Summary Table of Key Entities

| Topic                         | Code Location                                  | Description                                        |
|-------------------------------|------------------------------------------------|---------------------------------------------------|
| Multi-device Tensor Ops        | `Ops.MSELECT`, `Ops.MSTACK`, `Ops.ALLREDUCE` <br> [tinygrad/uop/ops.py:2-5]() | UOp primitives representing sharded tensors      |
| Multi-device Pattern Matcher   | `multi_pm` PatternMatcher <br> [tinygrad/schedule/multi.py:28-45]()             | Core rewriting engine transforming multi-device graphs |
| ALU and Reduce Multi Rewrites  | `alu_multi`, `reduce_multi` <br> [tinygrad/schedule/multi.py:87-123]()           | Logic for sharded ALU and reduction ops           |
| Collective Operations          | `handle_allreduce` <br> [tinygrad/schedule/multi.py:47-49]()                  | Implementation of collective communication        |
| Shard Source Normalization     | `shard_srcs` <br> [tinygrad/schedule/multi.py:54-76]()                         | Helper logic for shard layout alignment           |

Sources: [tinygrad/schedule/multi.py:28-123](), [tinygrad/uop/ops.py:2-5]()

---

# End of Section 8: Multi-Device and Distributed Computing

---

# Page: Tensor Sharding and Distribution

# Tensor Sharding and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [test/null/test_multitensor.py](test/null/test_multitensor.py)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)

</details>



This page documents tinygrad's system for tensor sharding and distribution, enabling multi-device computation used for data parallelism, model parallelism, and distributed training or execution. The core of this system involves multi-device UOp primitives like `UNSHARD`, `MSTACK`, and `MSELECT`, the `multi_pm` pattern matcher in `tinygrad/schedule/multi.py`, the `shard()` API, and multi-device buffer management.

---

## Purpose and Scope

Tensor sharding and distribution in tinygrad provide:

- **Data parallelism:** Partitioning input batches among multiple devices.
- **Model parallelism:** Partitioning model parameters or intermediate tensors by dimensions.
- **Hybrid approaches:** Combining multiple shardings.

Internally, multi-device tensors are represented via a combination of `UNSHARD`, `MSTACK`, and `MSELECT` UOps, which collectively maintain per-device shards and the corresponding sharding metadata. The scheduling system uses the `multi_pm` pattern matcher to rewrite such multi-device UOps into per-device kernels and communication ops like `ALLREDUCE`, ensuring efficient execution.

Sources: [tinygrad/schedule/multi.py:7-46](), [tinygrad/uop/ops.py:90-98]()

---

## Sharding API and Internal Representation

### User-Facing `shard()` API

Users call `Tensor.shard(devices: tuple[str, ...], axis: int | None)` to create a sharded version of a tensor across multiple devices.

- `devices`: Tuple of device identifiers (e.g., `("HIP:0", "HIP:1")`).
- `axis`: The axis to shard along; if `None`, data is replicated.

Internally, sharded tensors are represented by `UOp(Ops.UNSHARD, src=(sharded_buffer, sharding_range), arg=axis)`. This acts as a movement op that "recombines" multiple shards into one global tensor view.

### `UNSHARD`, `MSTACK`, and `MSELECT` Operations

- **`UNSHARD` (`Ops.UNSHARD`):** Movement op signifying a full tensor "unsharded" across devices. Contains:
  - The tuple of per-device shards (stored in an `MSTACK`).
  - The sharding axis.
  - The sharding range, typically a `DEVICE` dimension range matching device count [tinygrad/schedule/multi.py:54-63]().
  
- **`MSTACK` (`Ops.MSTACK`):** Combines multiple device-local UOps (each on a different device) into a multi-device UOp container [tinygrad/schedule/multi.py:14-27]().

- **`MSELECT` (`Ops.MSELECT`):** Selects a specific shard (by index) out of an `MSTACK` [tinygrad/schedule/multi.py:36-37]().

- **`COPY` (`Ops.COPY`):** Manages device transfers or broadcast copies between single-device and multi-device tensors [tinygrad/schedule/multi.py:24-27]().

| Operation | Description | Code Locations |
|-----------|-------------|----------------|
| `UNSHARD` | Movement op representing a full tensor constructed from shards | [tinygrad/uop/ops.py:93-94](), [tinygrad/schedule/multi.py:54-63]() |
| `MSTACK`  | Packs device-specific UOps into multi-device buffers | [tinygrad/schedule/multi.py:14-22]() |
| `MSELECT` | Extracts particular device shard from an MSTACK | [tinygrad/schedule/multi.py:36-37]() |
| `COPY`    | Manages multi-device vs single-device copy semantics | [tinygrad/schedule/multi.py:24-27]() |

### Diagram: Mapping Shard API to Internal Representation

```mermaid
graph LR
    UserShard["Tensor.shard(devices, axis)"]
    UnshardUOp["UOp(Ops.UNSHARD, arg=sharding_axis, src=(MSTACK(shards), RANGE(DEVICE)))"] 
    MstackUOp["UOp(Ops.MSTACK, src=(ShardDevice0, ShardDevice1, ...))"]
    ShardingRange["UOp(Ops.RANGE, axis_type=DEVICE, arg=device_count)"]
    
    UserShard --> UnshardUOp
    UnshardUOp --> MstackUOp
    UnshardUOp --> ShardingRange
```

Sources: [tinygrad/uop/ops.py:90-94](), [tinygrad/schedule/multi.py:54-75]()

---

## The `multi_pm` Pattern Matcher: Orchestrating Multi-Device Rewrites

The heart of multi-device rewriting is the `multi_pm` pattern matcher, defined as a collection of rewrite rules in `tinygrad/schedule/multi.py`. It transforms UOps involving `UNSHARD`, `MSTACK`, and `MSELECT` into efficient per-device kernels and communication.

### Core Rewrite Rules in `multi_pm`

| Pattern Matcher Entry | Description | Code Location |
|----------------------|-------------|---------------|
| `lower_broadcast_copy` | Converts `COPY` ops from single-device to multi-device copies into `MSTACK` of per-device copies | [tinygrad/schedule/multi.py:24-27]() |
| `replace_allreduce` | Simplifies `MSELECT(MSTACK(mstack), idx)` to `mstack.src[idx]`, removing redundant buffering | [tinygrad/schedule/multi.py:29-45]() |
| `mstack_early_shrink` | Pushes `SHRINK` ops inside `MSTACK` elements early to minimize data transferred | [tinygrad/schedule/multi.py:14-22]() |
| `alu_multi` | Handles elementwise ALU ops on sharded tensors by applying the operation on shards and reassembling | [tinygrad/schedule/multi.py:87-104]() |
| `reduce_multi` | For reductions across sharded axes, performs local reduce + `ALLREDUCE`; otherwise adjusts sharding appropriately | [tinygrad/schedule/multi.py:106-122]() |
| `reshape_multi` | Adjusts sharded axes across reshapes, ensuring shard boundaries remain consistent | [tinygrad/schedule/multi.py:124-128]() |

### Diagram: `multi_pm` Rewrite Pipeline Overview

```mermaid
graph TD
  InputGraph["UOp Graph containing UNSHARD, MSTACK"]
  
  BroadcastCopy["lower_broadcast_copy: COPY -> MSTACK"]
  MSelectRewrite["replace_allreduce: MSELECT(MSTACK) -> direct shard"]
  ShrinkEarly["mstack_early_shrink: Push SHRINK inside MSTACK"]
  AluRewrite["alu_multi: Elementwise ops per shard"]
  ReduceRewrite["reduce_multi: Local reduces + ALLREDUCE if needed"]
  ReshapeRewrite["reshape_multi: Adjust mapping across reshape"]
  
  InputGraph --> BroadcastCopy
  BroadcastCopy --> MSelectRewrite
  MSelectRewrite --> ShrinkEarly
  ShrinkEarly --> AluRewrite
  AluRewrite --> ReduceRewrite
  ReduceRewrite --> ReshapeRewrite
```

Sources: [tinygrad/schedule/multi.py:29-49](), [tinygrad/schedule/prepare.py:9]()

---

## MSTACK and MSELECT: Multi-Device Buffer Abstractions

### Buffer Types and Device Associations

- `MSTACK` aggregates per-device operations or storage into a multi-device container.
- `MSELECT` extracts a shard from this container.
- `shard_srcs` normalizes source tensors to local shards along a specified axis [tinygrad/schedule/multi.py:54-76]().

### Scheduling Considerations

- When constructing per-device kernels, multi-device UOps are rewritten to operate on the underlying device buffers.
- `shard_subview` computes the sub-view of an unsharded full-shape value that belongs to a specific shard [tinygrad/schedule/multi.py:78-85]().

### Diagram: Multi-Device Buffer Management Path

```mermaid
graph TD
  MultiBuffer["Multi-Device Source Container"]
  MSTACK["Ops.MSTACK (multi-device combined)"]
  UNSHARD["Ops.UNSHARD (full tensor view)"]
  MSELECT["Ops.MSELECT (per-device shard selector)"]
  DeviceBuffer["Device Buffer"]

  MultiBuffer --> MSTACK
  MSTACK --> UNSHARD
  UNSHARD --> MSELECT
  MSELECT --> DeviceBuffer
```

Sources: [tinygrad/schedule/multi.py:14-45](), [tinygrad/schedule/multi.py:78-85]()

---

## Collective Operations and Communication

### Handling Distributed Reductions with `ALLREDUCE`

- When reductions happen over sharded axes, `reduce_multi` performs:
  - A local reduction on each shard via `_rop` [tinygrad/schedule/multi.py:111]().
  - A subsequent `ALLREDUCE` across devices [tinygrad/schedule/multi.py:114-118]().
- Bandwidth improvements can be enabled via casting to lower precision before communication, controlled by the `ALLREDUCE_CAST` environment variable [tinygrad/schedule/multi.py:1,115-117]().
- `handle_allreduce` governs the translation and optimization of `ALLREDUCE` primitives [tinygrad/schedule/allreduce.py]().

### Sharding Ranges and Device Axis

- The range along which sharding occurs is represented by a `RANGE` UOp with axis type `DEVICE` [tinygrad/schedule/multi.py:60]().
- `shard_srcs()` constructs sharding ranges based on device count or explicit sharding range from an `UNSHARD` source [tinygrad/schedule/multi.py:58-63]().

### Code Snippet: Sharding Range Retrieval

```python
if len(devices): 
  sharding_rng = UOp.range(len(devices[0]), 0, AxisType.DEVICE)
else:
  sharding_rng = next((m.src[1] for m in msrcs if m.op is Ops.UNSHARD), None)
```

Sources: [tinygrad/schedule/multi.py:53-75](), [tinygrad/schedule/multi.py:106-122]()

---

## Interaction with Scheduling and Indexing Pipelines

- `shard_srcs` and `shard_subview` integrate tightly with movement and arithmetic rewriting functions like `alu_multi`, `reduce_multi`, and `reshape_multi` [tinygrad/schedule/multi.py:54-128]().
- Functions like `_apply_shrink` and `mstack_early_shrink` push movement operations down through `MSTACK` boundaries to minimize data transfer [tinygrad/schedule/multi.py:9-22]().

Sources: [tinygrad/schedule/multi.py:9-128]()

---

## Glossary of Key Entities

| Term        | Code Entity / Description                         | Location References                            |
|-------------|-------------------------------------------------|-----------------------------------------------|
| `UNSHARD`  | Movement op representing a global tensor from shards | `Ops.UNSHARD` in `tinygrad/uop/ops.py`       |
| `MSTACK`   | Combines device-local UOps into multi-device buffer | `Ops.MSTACK` in `tinygrad/uop/ops.py`         |
| `MSELECT`  | Selects a per-device shard from an `MSTACK`          | `Ops.MSELECT` in `tinygrad/uop/ops.py`        |
| `multi_pm` | PatternMatcher rewriting multi-device UOps into per-device ops | `tinygrad/schedule/multi.py`                 |
| `ALLREDUCE`| Collective reduce communication primitive            | `Ops.ALLREDUCE` in `tinygrad/uop/ops.py`      |
| `shard_srcs`| Normalizes sources to local shards on axis         | `tinygrad/schedule/multi.py`                  |
| `shard_subview` | Extracts sub-view belonging to shard            | `tinygrad/schedule/multi.py`                  |

Sources: [tinygrad/uop/ops.py:90-98](), [tinygrad/schedule/multi.py:7-128]()

---

# Page: AllReduce and Communication

# AllReduce and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/am.md](docs/developer/am.md)
- [docs/developer/developer.md](docs/developer/developer.md)
- [docs/developer/uop.md](docs/developer/uop.md)
- [docs/tinygpu.md](docs/tinygpu.md)
- [extra/bnxt_driver/connect.py](extra/bnxt_driver/connect.py)
- [extra/bnxt_driver/loopback.py](extra/bnxt_driver/loopback.py)
- [extra/bnxt_driver/test_bnxt.py](extra/bnxt_driver/test_bnxt.py)
- [extra/bnxt_driver/test_bnxt_transport.py](extra/bnxt_driver/test_bnxt_transport.py)
- [extra/gemm/triton_nv_matmul.py](extra/gemm/triton_nv_matmul.py)
- [extra/mlx_driver/mlxdev.py](extra/mlx_driver/mlxdev.py)
- [mkdocs.yml](mkdocs.yml)
- [sz.py](sz.py)
- [test/amd/hw/test_rdna4_fp8.py](test/amd/hw/test_rdna4_fp8.py)
- [test/external/external_benchmark_multitensor_allreduce.py](test/external/external_benchmark_multitensor_allreduce.py)
- [test/external/external_llm_eval.py](test/external/external_llm_eval.py)
- [test/external/external_test_simple_tokenizer.py](test/external/external_test_simple_tokenizer.py)
- [test/runtime/test_flip.py](test/runtime/test_flip.py)
- [test/runtime/test_llm_tp.py](test/runtime/test_llm_tp.py)
- [test/runtime/test_multitensor.py](test/runtime/test_multitensor.py)
- [test/runtime/test_transcendental.py](test/runtime/test_transcendental.py)
- [tinygrad/mixin/creation.py](tinygrad/mixin/creation.py)
- [tinygrad/runtime/autogen/bnxt.py](tinygrad/runtime/autogen/bnxt.py)
- [tinygrad/runtime/support/rdma/bnxtdev.py](tinygrad/runtime/support/rdma/bnxtdev.py)
- [tinygrad/schedule/allreduce.py](tinygrad/schedule/allreduce.py)

</details>



This page documents tinygrad's collective communication operations designed for multi-device computing, focusing on the **allreduce** primitive and its implementation strategies. It covers the key code in `tinygrad/schedule/allreduce.py`, which implements naive, ring, and all-to-all collective reduction algorithms, the `handle_allreduce` dispatcher, related context variables `RING` and `ALL2ALL`, as well as benchmarking facilities. Additionally, the page provides an overview of RDMA support and peer-to-peer transfers for direct GPU-to-GPU communication acceleration.

For complementary information, see page 8.1 covering tensor sharding and multi-device tensor layout, and page 7 for device backends and runtime system details.

Sources: [tinygrad/schedule/allreduce.py:1-74]()

---

## Overview of Collective Communication

Collective operations coordinate data transfers and reductions across multiple devices in tinygrad. When tensors are sharded across multiple devices (e.g., using data-parallel or tensor-parallel sharding), operations like `allreduce` aggregate values across all device shards and replicate the combined result back to every device.

tinygrad supports several strategies for executing collective reductions:
- **Naive Allreduce**: Copies individual device shards to all participating devices and performs local elementwise reductions [tinygrad/schedule/allreduce.py:30-32]().
- **Ring Allreduce**: Divides data into equal chunks and circulates them around a logical ring of devices, performing alternating reduce-scatter and all-gather phases [tinygrad/schedule/allreduce.py:34-66]().
- **All-to-All Allreduce**: Direct peer-to-peer exchange where each device gathers chunks from all other devices simultaneously [tinygrad/schedule/allreduce.py:43-45]().
- **Hierarchical Allreduce**: Grouped node reduction leveraging hierarchical device layouts via `ALLREDUCE_NODE_NDEVS` [tinygrad/schedule/allreduce.py:22-28]().

Sources: [tinygrad/schedule/allreduce.py:1-74](), [test/external/external_benchmark_multitensor_allreduce.py:1-49]()

---

## Implementation Details: `handle_allreduce` and `create_allreduce_function`

The core logic for lowering allreduce operations into scheduled compute and copy graphs resides in `tinygrad/schedule/allreduce.py`.

### `handle_allreduce`

The function `handle_allreduce(buf: UOp, red: UOp) -> UOp | None` analyzes the tensor's device topology, shape, and element count to construct the reduction schedule [tinygrad/schedule/allreduce.py:6-67]().

```python
def handle_allreduce(buf:UOp, red:UOp) -> UOp|None:
  if not isinstance(buf.device, tuple): return None
  ndev, shape, numel = len(buf.device), buf.shape, prod(buf.shape)
  op, device = red.arg
  ...
```

- **Inputs**:
  - `buf`: A multi-device sharded `UOp` whose `.device` property is a tuple of device strings [tinygrad/schedule/allreduce.py:6-8]().
  - `red`: A reduction `UOp` holding the reduction operator (`op`) and target device configuration (`device`) [tinygrad/schedule/allreduce.py:9]().
- **Strategy Decision**:
  - Checks if tensor dimensions are concrete (`all_int(shape)`) [tinygrad/schedule/allreduce.py:13]().
  - Evaluates `ALL2ALL` and `RING` context flags against `RING_ALLREDUCE_THRESHOLD` (default 256k elements) and device count `ndev > 2` [tinygrad/schedule/allreduce.py:14-15]().
- **Execution Paths**:
  - *Hierarchical*: If `ALLREDUCE_NODE_NDEVS` is set and `ndev` is divisible, performs a boxed reduction across node subgroups [tinygrad/schedule/allreduce.py:22-28]().
  - *Naive*: Fallback when ring/all-to-all thresholds or conditions are not met [tinygrad/schedule/allreduce.py:31-32]().
  - *Ring / All-to-All*: Chunks data into `ndev` pieces, executes a **reduce-scatter** phase, followed by an **all-gather** phase, and reassembles the final tensor [tinygrad/schedule/allreduce.py:34-66]().

Sources: [tinygrad/schedule/allreduce.py:6-67]()

### `create_allreduce_function`

`create_allreduce_function(buf: UOp, red: UOp, output: UOp | None = None)` wraps the output of `handle_allreduce` into a precompiled kernel call suitable for execution by the runner engine [tinygrad/schedule/allreduce.py:68-74]().

```python
def create_allreduce_function(buf:UOp, red:UOp, output:UOp|None=None) -> UOp|None:
  if output is None:
    output = UOp.alloc(red.shape, red.dtype, device=red.device)
  to = red.param_like(0)
  src = buf.param_like(1)
  red = src.allreduce(*red.arg)
  return output.after(to.after(to.store(handle_allreduce(src, red))).sink().call(output.base, buf.contiguous(), name="allreduce", precompile=True))
```

Sources: [tinygrad/schedule/allreduce.py:68-74]()

---

## Strategy Selection and Context Variables

The choice of allreduce strategy is governed by environment context variables and empirical thresholds defined in `tinygrad/schedule/allreduce.py` and `tinygrad/helpers.py`:

| Variable / Threshold | Default | Description |
| :--- | :--- | :--- |
| `RING` | `0` | Controls ring allreduce strategy (`RING >= 1` enables ring for large tensors; `RING >= 2` forces ring). |
| `ALL2ALL` | `0` | Controls all-to-all strategy (`ALL2ALL >= 1` enables all-to-all for large tensors; `ALL2ALL >= 2` forces all-to-all). |
| `RING_ALLREDUCE_THRESHOLD` | `256_000` | Minimum number of elements (`numel`) required before ring or all-to-all is favored over naive copy. |
| `ALLREDUCE_NODE_NDEVS` | `0` | Number of devices per node for hierarchical boxed reduction. |

Sources: [tinygrad/schedule/allreduce.py:2-15](), [test/external/external_benchmark_multitensor_allreduce.py:27-32]()

---

## Code Entity Mapping and Data Flow

The following diagram illustrates how the dispatcher in `tinygrad/schedule/allreduce.py` inspects context variables and routes multi-device tensors to the appropriate communication strategy.

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space (tinygrad/schedule/allreduce.py)"]
        INPUT["buf: UOp (Multi-device)"] --> HANDLE["handle_allreduce()"]
        HANDLE --> CHECK_CONC["all_int(shape) & numel check"]
        
        CHECK_CONC -->|Hierarchy| HIER["ALLREDUCE_NODE_NDEVS boxes (lines 22-28)"]
        CHECK_CONC -->|All-to-All| A2A["use_all2all = True (lines 43-45, 58)"]
        CHECK_CONC -->|Ring| RNG["use_ring = True (lines 47-52, 59-63)"]
        CHECK_CONC -->|Fallback| NV["Naive Allreduce (lines 31-32)"]

        HIER --> REASSEMBLE["UOp.usum & pad/reshape"]
        A2A --> REASSEMBLE
        RNG --> REASSEMBLE
        NV --> REASSEMBLE

        REASSEMBLE --> CREATE_FN["create_allreduce_function() (lines 68-75)"]
    end
```

Sources: [tinygrad/schedule/allreduce.py:6-74]()

### AllReduce Execution Data Flow

```mermaid
graph TD
    subgraph DataFlow["AllReduce Transformation Pipeline"]
        A["Input Sharded UOp (buf)"] --> B["Pad and Contiguous View (lines 18-20)"]
        B --> C["Chunking into ndev pieces (lines 36-38)"]
        C --> D["Reduce-Scatter Phase (lines 41-52)"]
        D --> E["All-Gather Phase (lines 55-63)"]
        E --> F["Reassemble Chunks & Reshape (lines 65-66)"]
        F --> G["Precompiled Kernel Call (create_allreduce_function)"]
    end
```

Sources: [tinygrad/schedule/allreduce.py:18-66](), [tinygrad/schedule/allreduce.py:68-74]()

---

## Benchmarking AllReduce Performance

tinygrad includes a dedicated benchmarking tool at `test/external/external_benchmark_multitensor_allreduce.py` to evaluate throughput and execution latency across naive, ring, and all-to-all implementations [test/external/external_benchmark_multitensor_allreduce.py:1-49]().

### Benchmark Workflow

```mermaid
graph LR
    subgraph BenchmarkExecution["test/external/external_benchmark_multitensor_allreduce.py"]
        INIT["run(sz, n_gpus, ring, all2all)"] --> SHARD["Tensor.shard(devs, 0).realize()"]
        SHARD --> JIT["TinyJit wrapped reduction f(t)"]
        JIT --> SYNC["Device[d].synchronize()"]
        SYNC --> METRICS["Compute GFLOP/s and GB/s"]
    end
```

Sources: [test/external/external_benchmark_multitensor_allreduce.py:4-32]()

---

## Hardware-Level Acceleration: Peer Transfers and RDMA

For multi-GPU configurations, tinygrad supports direct peer-to-peer memory transfers (such as AMD XGMI or NVIDIA NVLink) and RDMA (Remote Direct Memory Access) for high-performance network transport.

### Key Components

- **Peer Transfers**: Shards copied across devices utilize direct memory access pathways when supported by the backend runtime.
- **RDMA Integration (`tinygrad/runtime/ops_rdma.py`)**:
  - `RDMACopyQueue`: Subclass of `HWQueue` managing `SEND` and `RECV` RDMA work requests and doorbell registers.
  - `MLXQP` / `BNXTQP`: Queue Pair connection managers for Mellanox (mlx5) and Broadcom (bnxt) network interfaces.
  - `RDMAAllocator`: Registers host and device memory regions with RDMA hardware to enable zero-copy cross-node communication.

Sources: [tinygrad/runtime/ops_rdma.py:1-105]()

---

# Page: Neural Networks and Training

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

# Page: Model State and Checkpointing

# Model State and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gpt2.py](examples/gpt2.py)
- [examples/llama.py](examples/llama.py)
- [examples/llama3.py](examples/llama3.py)
- [examples/qwq.py](examples/qwq.py)
- [extra/models/llama.py](extra/models/llama.py)
- [test/device/amd/test_llm.py](test/device/amd/test_llm.py)
- [test/runtime/test_llm_mla.py](test/runtime/test_llm_mla.py)
- [test/runtime/test_llm_quantized.py](test/runtime/test_llm_quantized.py)
- [tinygrad/llm/gguf.py](tinygrad/llm/gguf.py)
- [tinygrad/llm/hf.py](tinygrad/llm/hf.py)
- [tinygrad/llm/kernels/amd.py](tinygrad/llm/kernels/amd.py)
- [tinygrad/llm/model.py](tinygrad/llm/model.py)
- [tinygrad/nn/state.py](tinygrad/nn/state.py)

</details>



This page documents the **model state and checkpointing subsystem** primarily implemented in the `tinygrad.nn.state` module ([tinygrad/nn/state.py]()) along with complementary support for GGUF files in `tinygrad.llm.gguf` ([tinygrad/llm/gguf.py]()). This subsystem enables:

- Management of model weights via **state dicts**, including recursive extraction and hierarchical naming.
- Saving and loading weights in the **SafeTensors** format: a zero-copy, efficient, memory-mapped serialization.
- Loading **PyTorch checkpoints** without requiring the PyTorch library, supporting `.pth`, `.pt`, `.safetensors`, and tar/zip archives.
- Loading **GGUF** files, a popular quantized model format optimized for LLMs.
- Disk-backed tensor I/O and zero-copy loading, allowing efficient mapping of tensors from files without loading into RAM.
  
This page details internal implementations for these features, their data flow, interaction, and key functions/classes.

---

## Overview of Core Components in tinygrad/nn/state.py and tinygrad/llm/gguf.py

```mermaid
flowchart TD
    subgraph State_IO [State and Checkpoint I/O]
        A["safe_load(fn)"] --> B["safe_load_metadata(fn)"]
        B --> C["Tensor(pathlib.Path(fn))"]
        A --> D["Returns dict[str, Tensor] (lazy disk tensors)"]

        E["safe_save(tensors, fn)"] --> F["safe_load(disk Tensor)"]
        E --> G["Tensor.empty(size, device='disk:filename') with mmap"]

        H["torch_load(fn)"] --> I["Detect and extract zip/tar archives from tensor data"]
        I --> J["TorchPickle(TensorIO)"]
        H --> K["Returns dict[str, Tensor] (state_dict)"]

        L["gguf_load(tensor)"] --> M["TensorIO(tensor)"]
        L --> N["ggml_data_to_tensor(name, raw bytes, ggml_type)"]
        L --> O["(kv_data dict, state_dict dict[str, Tensor])"]

        P["get_state_dict(obj, prefix)"] --> Q["Recursive traversal returning flat dict[str, Tensor]"]
        R["load_state_dict(model, state_dict)"] --> P
        R --> S["Assign values with device and dtype checks; supports sharded tensors"]

        T["TensorIO(t:Tensor)"] --> U["Implements io.RawIOBase for disk tensor streams"]
        K --> T
        M --> T

        V["DiskDevice: mmap-backed file"] --> W["DiskBuffer"]
    end
```

- `TensorIO` enables reading tensor-backed byte streams as file-like objects supporting `read()`, `seek()` for efficient deserialization [tinygrad/nn/state.py:8-32]().
- SafeTensors format has efficient zero-copy support loading and saving via JSON header + byte blobs [tinygrad/nn/state.py:44-85]().
- `torch_load` transparently loads zip or tar archives or raw PyTorch pickled state dicts from `TensorIO` [tinygrad/nn/state.py]().
- `gguf_load` reads GGUF files and converts their internal quantized weights to lazy tinygrad tensors [tinygrad/llm/gguf.py:1-103]().
- `get_state_dict` and `load_state_dict` recursively convert arbitrary nested models/modules to/from flat state dictionaries by mapping nested keys to tensor parameters [tinygrad/nn/state.py:89-158]().
- Disk tensors are memory-mapped using `DiskDevice` and `DiskBuffer` abstractions (see Disk Tensor I/O section).

Sources: [tinygrad/nn/state.py:1-158](), [tinygrad/llm/gguf.py:1-103]()  

---

## TensorIO: File-Like Interface Over 1D Disk-Backed Tensor

`TensorIO` implements Python's `io.RawIOBase` and `BinaryIO` interfaces to provide efficient, read-only, seekable access over a 1D `uint8` tensor. It is primarily used to read serialized model files directly from disk-backed tensors without copying them fully into RAM.

### Implementation Details

- Accepts a tensor `t` which **must be 1-dimensional with dtype `uint8`** [tinygrad/nn/state.py:9-10]().
- Maintains an internal position index `self._position` to track the read cursor [tinygrad/nn/state.py:11]().
- Implements `read(size)`: reads up to `size` bytes by delegating to `readinto()` [tinygrad/nn/state.py:14-16]().
- Implements `readinto(b)`: reads bytes into the buffer `b` by slicing the tensor's `.data()` [tinygrad/nn/state.py:17-21]().
- Implements `seek(offset, whence)` for moving the internal position [tinygrad/nn/state.py:24-26]().
- `readable()` and `seekable()` always return `True` [tinygrad/nn/state.py:13, 23]().
- `write()` and related writing methods are disabled and raise `io.UnsupportedOperation` [tinygrad/nn/state.py:30-31]().

### Usage

- Used by `torch_load` during PyTorch checkpoint deserialization [tinygrad/nn/state.py]().
- Used as input stream for GGUF loading in `gguf_load` [tinygrad/llm/gguf.py]().

Sources: [tinygrad/nn/state.py:8-32]()

---

## SafeTensors Format: Zero-Copy Tensor Serialization

SafeTensors format serializes multiple tensors into a single file with:

- An 8-byte little-endian integer indicating the length of a JSON header.
- A JSON header describing the tensor metadata (dtype, shape, byte offset).
- A concatenated byte blob storing all tensor data.

The format is designed for safety (no executing code), speed, and memory mapping.

### Layout Diagram

```mermaid
blockDiagram
    direction TB
    HLength["8-byte header length (uint64, little-endian)"]
    JSONHdr["JSON header (padded to 8-byte boundary)"]
    DataBlob["Concatenated tensor bytes"]
    HLength --> JSONHdr --> DataBlob
```

Sources: [tinygrad/nn/state.py:44-49]()

### `safe_load_metadata`

Extracts the metadata header and returns `(tensor, data_start_offset, metadata dict)` from a given file path or disk tensor:

- Reads the first 8 bytes as the length of the JSON metadata header.
- Reads and parses the JSON header.
- These bytes precede the actual tensor data blob [tinygrad/nn/state.py:44-49]().
- Uses `accept_filename` decorator to support taking file paths or tensors [tinygrad/nn/state.py:38-41]().

### `safe_load`

Loads all tensors in a `.safetensors` file as lazy tensors backed by the underlying disk tensor:

- Calls `safe_load_metadata` to get underlying tensor and metadata offsets.
- Iterates metadata entries mapping tensor names to:
  - Slices of the data blob tensor.
  - Bitcast to correct dtype per safe dtype mapping.
  - Reshapes to the saved tensor shape.
- Returns a dict of tensor names to lazy `Tensor` objects [tinygrad/nn/state.py:51-62]().

### `safe_save`

Saves a dictionary of named tensors into a `.safetensors` file with optional metadata:

- Verifies no weak dtypes are saved for safety [tinygrad/nn/state.py:73]().

- Constructs headers with dtype (SafeTensors name), shape, and data byte offsets [tinygrad/nn/state.py:74-78]().
- Serializes JSON header, pads to 8-byte alignment, and writes header length + JSON header at file start [tinygrad/nn/state.py:79-84]().
- Creates a disk-backed tensor with filename using `device="disk:fn"` mmap and writes tensor data by assigning each tensor slice via `safe_load` internals [tinygrad/nn/state.py:82-85]().

### SafeTensors DType Mapping

| SafeTensors Type | tinygrad DType           |
|------------------|--------------------------|
| `BOOL`           | `dtypes.bool`            |
| `I8`             | `dtypes.int8`            |
| `U8`             | `dtypes.uint8`           |
| `I16`            | `dtypes.int16`           |
| `U16`            | `dtypes.uint16`          |
| `I32`            | `dtypes.int`             |
| `U32`            | `dtypes.uint`            |
| `I64`            | `dtypes.int64`           |
| `U64`            | `dtypes.uint64`          |
| `F8_E4M3`        | `dtypes.fp8e4m3`         |
| `F8_E5M2`        | `dtypes.fp8e5m2`         |
| `F16`            | `dtypes.float16`         |
| `BF16`           | `dtypes.bfloat16`        |
| `F32`            | `dtypes.float32`         |
| `F64`            | `dtypes.float64`         |

Sources: [tinygrad/nn/state.py:33-86]()

---

## State Dict Management: Extracting and Loading Model Parameters

### `get_state_dict(obj, prefix='', tensor_type=Tensor)`

A recursive function that collects all tensors inside a model or any arbitrary nested object, returning a flat dictionary mapping names to tensors:

- If `obj` is a `Tensor`, returns `{prefix: obj}`.
- Supports named tuples (`_asdict`), ordered dicts, plain dicts, Python objects with `__dict__`, lists, and tuples.
- In lists/tuples, indexes are incorporated in key names.
- Produces hierarchical names via concatenated prefixes and keys separated by dots.

_Line ranges: [tinygrad/nn/state.py:89-112]()_

---

### Internal Model Hierarchy Extraction Diagram

```mermaid
flowchart LR
    model["Model (e.g., Net instance)"]
    l1["l1 (nn.Linear)"]
    l2["l2 (nn.Linear)"]
    w1["l1.weight (Tensor)"]
    b1["l1.bias (Tensor)"]
    w2["l2.weight (Tensor)"]
    b2["l2.bias (Tensor)"]
    model --> l1 --> w1
    model --> l1 --> b1
    model --> l2 --> w2
    model --> l2 --> b2
```

Example usage: Extract top-level tensor keys such as `"l1.weight"`, `"l2.bias"`, etc.

---

### `load_state_dict(model, state_dict, strict=True, verbose=True, consume=False, realize=True)`

Injects the tensors from `state_dict` into the model:

- First calls `get_state_dict(model)` to get the target tensor map.
- Iterates keys of the model's parameters and attempts to overwrite from `state_dict`.
- If `strict` is false, missing keys are ignored with warning.
- Checks for shape mismatches and supports trivial reshaping between `()` and `(1,)`.
- If the parameter tensor is sharded (device is tuple), shards the state_dict tensor accordingly.
- Uses the `assign()` method on tensors to replace contents.
- Provides progress including memory usage and throughput reporting when `verbose=True`.

_Line ranges: [tinygrad/nn/state.py:128-158]()_

---

## PyTorch Checkpoint Loading without PyTorch

`torch_load(fn)` uses `TensorIO` and unpacking to load PyTorch checkpoints from several file formats **without requiring PyTorch**:

- Wraps the file or disk-backed tensor in `TensorIO`.
- Detects if it's a zip or tar archive and extracts files lazily using in-memory zip/tar modules.
- Utilizes `torch_pickle` module for pickle deserialization of PyTorch objects.
- Returns a `state_dict` mapping string keys to tensors.

Supports `.pth`, `.pt`, and multi-file checkpoints such as `.index.json` pointing to parts. This makes loading PyTorch models lightweight and framework-free.

Sources: [tinygrad/nn/state.py]()

---

## GGUF Format Support in tinygrad/llm/gguf.py

GGUF is a popular file format for quantized LLM weights typically used by GGML models.

### `gguf_load(disk_tensor)`

- Reads the whole GGUF file as a byte tensor and wraps with `TensorIO` for streaming.
- Parses GGUF header and extracts metadata and keys.
- Extracts two dicts: `kv_data` with key metadata, and `state_dict` mapping parameter names to lazy `Tensor`s.
- Uses `ggml_data_to_tensor()` internally for loading the raw data buffer into tinygrad tensors with correct dtype and shape.

---

### `ggml_data_to_tensor`

This core function lazily converts raw GGML quantized data bytes into a tinygrad `Tensor`:

- For **native types** (e.g., FP32, FP16, INT8), creates a view via `.bitcast()` [tinygrad/llm/gguf.py:36-41]().
- For **quantized types** (Q4_0, Q8_0, Q2_K variations, IQ formats), applies a **lazy dequantization pipeline** using tinygrad tensor operations to convert compressed data into float tensors [tinygrad/llm/gguf.py:46-106]().
- Supports advanced quant types like IQ2_XXS, IQ3_XXS using on-demand grid and sign tables from `_ggml_iq_grid` and `_ggml_iq_signs`, utilizing cached grid tensors [tinygrad/llm/gguf.py:9-45, 87-103]().

---

### GGUF Data Flow Diagram Bridging Natural Language and Code

```mermaid
flowchart TD
    GGUF_File["GGUF Disk File (.gguf)"]
    DT["Tensor(device='disk:<GGUF_File>')"]
    TIO["TensorIO(DT)"]
    GGUF_PARSER["gguf_parse(TIO)"]
    KV_DATA["kv_data dict"]
    STATE_DICT["state_dict dict[str, Tensor]"]

    GGUF_File --> DT --> TIO --> GGUF_PARSER --> KV_DATA
    GGUF_PARSER --> STATE_DICT
    STATE_DICT --> GDT["ggml_data_to_tensor(name, raw_bytes, ggml_type)"]

    subgraph QuantizedDataFlow
        GDT --> LDequant["Lazy Dequantization via Tensor Ops"]
    end
```

Sources: [tinygrad/llm/gguf.py:1-103]()

---

## Disk Tensor I/O: Memory-Mapped File Support

Disk-backed tensors use memory mapping (`mmap`) to provide zero-copy access to tensor data stored on disk. This supports efficient loading of very large models without exhausting RAM.

- `DiskDevice` opens a file descriptor and maps the entire file into memory [tinygrad/device.py]().
- `DiskAllocator` allocates `DiskBuffer` objects backing sub-slices of the memory map [tinygrad/device.py]().
- Supports asynchronous copy via Linux `io_uring` when available for high-performance parallel loading.
- All disk tensors remain lazily loaded until realized by explicit tensor operations.

Sources: [tinygrad/device.py]()

---

## Summary Table of Key Functions and Classes

| Symbol                  | Purpose                                                                                     | Location                  |
|-------------------------|---------------------------------------------------------------------------------------------|---------------------------|
| `TensorIO`              | File-like streaming wrapper over 1D `uint8` tensors                                        | tinygrad/nn/state.py:8-32 |
| `safe_load(fn)`         | Load SafeTensors file; returns lazy dict of named tensors                                  | tinygrad/nn/state.py:51-62|
| `safe_save(tensors,fn)` | Save dict of tensors as SafeTensors file with JSON metadata                                | tinygrad/nn/state.py:64-86|
| `get_state_dict(obj)`   | Recursively extracts all tensors from model/object; returns flat dict with dot names       | tinygrad/nn/state.py:89-112|
| `load_state_dict`        | Loads tensor values into model parameters from state_dict, handling devices and shards     | tinygrad/nn/state.py:128-158|
| `torch_load(fn)`         | Load PyTorch checkpoint from file/tensor without PyTorch dependency                        | tinygrad/nn/state.py      |
| `gguf_load(tensor)`      | Load GGUF quantized LLM files; returns kv metadata and state_dict as lazy tensors          | tinygrad/llm/gguf.py      |
| `ggml_data_to_tensor`    | Convert GGML raw byte buffers (quantized or native) into lazy `Tensor`                     | tinygrad/llm/gguf.py:20-103|
| `DiskDevice`, `DiskBuffer` | mmap-backed file abstraction for disk tensors and buffers                                 | tinygrad/device.py        |

---

This subsystem enables tinygrad to flexibly interface with multiple model formats and tensor storage options while minimizing memory overhead through lazy loading and zero-copy mechanisms.

Sources:  
[tinygrad/nn/state.py:1-158]() [tinygrad/llm/gguf.py:1-103]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/abstractions3.py](docs/abstractions3.py)
- [docs/mnist.md](docs/mnist.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/tensor/creation.md](docs/tensor/creation.md)
- [docs/tensor/elementwise.md](docs/tensor/elementwise.md)
- [docs/tensor/movement.md](docs/tensor/movement.md)
- [docs/tensor/ops.md](docs/tensor/ops.md)
- [docs/tensor/properties.md](docs/tensor/properties.md)
- [examples/beautiful_cifar.py](examples/beautiful_cifar.py)
- [examples/beautiful_mnist.py](examples/beautiful_mnist.py)
- [examples/beautiful_mnist_multigpu.py](examples/beautiful_mnist_multigpu.py)
- [examples/gradaccum_mnist.py](examples/gradaccum_mnist.py)
- [examples/llm.c/train_gpt2.py](examples/llm.c/train_gpt2.py)
- [examples/mlperf/lr_schedulers.py](examples/mlperf/lr_schedulers.py)
- [examples/mnist_gan.py](examples/mnist_gan.py)
- [examples/vgg7.py](examples/vgg7.py)
- [extra/lr_scheduler.py](extra/lr_scheduler.py)
- [test/external/external_benchmark_llama_schedule.py](test/external/external_benchmark_llama_schedule.py)
- [test/external/external_benchmark_resnet.py](test/external/external_benchmark_resnet.py)
- [test/external/external_test_lr_schedule.py](test/external/external_test_lr_schedule.py)
- [test/external/external_test_opt.py](test/external/external_test_opt.py)
- [test/external/external_test_optim.py](test/external/external_test_optim.py)
- [test/external/mlperf_bert/external_benchmark_bert.py](test/external/mlperf_bert/external_benchmark_bert.py)
- [test/external/mlperf_resnet/lars_optimizer.py](test/external/mlperf_resnet/lars_optimizer.py)
- [test/testextra/test_lr_scheduler.py](test/testextra/test_lr_scheduler.py)
- [tinygrad/nn/__init__.py](tinygrad/nn/__init__.py)
- [tinygrad/nn/optim.py](tinygrad/nn/optim.py)

</details>



This page documents the training infrastructure in tinygrad, covering layers from `tinygrad/nn/__init__.py`, optimizers including `AdamW`, `SGD`, `LARS`, and `Muon`, gradient accumulation and clipping, learning rate schedulers, and training loop execution patterns. It explains how the components interoperate to enable neural network training on tinygrad’s flexible backend.

---

## Overview

The training infrastructure in tinygrad comprises the following key components:

- **Layers:** Defined primarily in `tinygrad/nn/__init__.py`, these include common neural network layers like `Linear`, `Conv2d`, `BatchNorm`, `RMSNorm`, and activation functions. They provide building blocks for models.
- **Optimizers:** Support for common algorithms including `AdamW`, `SGD`, `LARS`, and `Muon` implemented in `tinygrad/nn/optim.py`. These classes manage parameter updates based on gradients.
- **Gradient Handling:** Automatic differentiation via `Tensor.backward()`, gradient accumulation, and clipping, including utilities in `examples/mlperf/optim.py`.
- **Learning Rate Schedulers:** Modular schedulers, e.g. polynomial decay with warmup (`PolynomialDecayWithWarmup`), easing learning rate adjustments during training.
- **Training Loops:** Patterns for zeroing gradients, forward pass, backward pass, optimizer step, and learning rate scheduling, demonstrated in examples such as `examples/beautiful_mnist.py` and `examples/mlperf/model_train.py`.

This page details internal implementations, data flows, key classes, and connections among these subsystems.

Sources: [examples/beautiful_mnist.py:7-16]()

---

## Layers (`tinygrad/nn/__init__.py`)

The foundational building blocks for NNs reside in `tinygrad/nn/__init__.py`. This includes:

- **Core Layer Classes** like `Linear`, `Conv2d`, and normalization layers (`BatchNorm`, `RMSNorm`). These classes define parameter tensors (weights, biases) marked with `is_param=True`, supporting lazy computation graphs and autograd.
- **Activation Functions** implemented as tensor methods or standalone functions, supporting common ops like `relu`, `silu`, and `gelu`.
- **Model Construction:** Layers are often composed as a sequence of callables applied to tensors (`sequential`), enabling clean model definitions.
  
These layers internally rely on tensor operations such as `dot`, `matmul`, `conv2d`, and elementwise activation ops. They manage `forward()` computations returning tensors that support gradient tracking.

**Note:** Detailed layer implementations are described on other documentation pages linked from the main NN section.

Sources: [tinygrad/nn/__init__.py:1-153](), [examples/beautiful_mnist.py:7-16]()

---

## Optimizers (`tinygrad/nn/optim.py`)

### Base Optimizer Class

All optimizers inherit from the `Optimizer` base class which manages:

- **Parameters:** Unique list of trainable tensors.
- **Buffers:** Non-trainable tensors (e.g., BatchNorm running stats).
- **Learning Rate:** Stored as a tensor (usually float32) to allow dynamic scheduling.
- **Fused Execution:** Optionally concatenates parameters and gradients for efficient step execution.

```mermaid
classDiagram
    class Optimizer {
        +list params
        +list buffers
        +Tensor lr
        +bool fused
        +zero_grad()
        +step()
        +schedule_step()
    }
    class LARS {
        +float momentum
        +float weight_decay
        +float tcoef
        +int ns_steps
        +tuple ns_coefficients
        +_step()
    }
    class SGD {
        +LARS(tcoef=0.0)
    }
    class Muon {
        +int ns_steps
        +tuple ns_coefficients
        +LARS(tcoef=0.0, pre_wd=False)
    }
    class AdamW {
        +float b1, b2, eps
        +_step()
    }
    class OptimizerGroup {
        +List[Optimizer] optimizers
    }

    Optimizer <|-- LARS
    LARS <|-- SGD
    LARS <|-- Muon
    Optimizer <|-- AdamW
    Optimizer <|-- OptimizerGroup
```
*Figure 1: Optimizer class hierarchy bridging concepts to code entities in `tinygrad/nn/optim.py`.*

Sources: [tinygrad/nn/optim.py:7-130]()

### Common Optimizers

| Optimizer | Description | Reference |
|-----------|-------------|-----------|
| **SGD**  | Stochastic Gradient Descent implemented as a special case of LARS with trust coefficient 0.0 for standard momentum updates. | [tinygrad/nn/optim.py:74-80]() |
| **AdamW**  | Variant of Adam optimizer decoupling weight decay from gradient updates. | [tinygrad/nn/optim.py:39-118]() via `GradAccClipAdamW` subclass used extensively in examples |
| **LARS**  | Layer-wise Adaptive Rate Scaling; scales gradient updates by parameter norm ratios and integrates momentum and weight decay. | [tinygrad/nn/optim.py:95-129]() |
| **Muon**  | SGD augmented with Newton-Schulz iteration for gradient orthogonalization, momentum, and post momentum weight decay; fusion is disabled for this optimizer. | [tinygrad/nn/optim.py:83-93]() |
| **OptimizerGroup** | Composite optimizer grouping multiple optimizers to coordinate divergent parameter subsets. | [tinygrad/nn/optim.py:62-71]() |

Sources: [tinygrad/nn/optim.py:7-130]()

### Optimizer Fusion

If `fused=True` (via the `FUSE_OPTIM` environment variable), optimizers flatten and concatenate parameters and gradients into single tensors to reduce kernel launch overhead:

- Parameters and gradients are flattened and concatenated via `Tensor.cat` [tinygrad/nn/optim.py:51-52]().
- The underlying `_step` runs once on large fused tensors.
- Updates are sliced back for individual parameters based on precomputed indices.

This reduces dispatch overhead during step updates but imposes homogeneous device and dtype constraints.

Sources: [tinygrad/nn/optim.py:7-130](), [examples/mlperf/optim.py:39-137]()

---

## Gradient Accumulation and Clipping

Gradient accumulation and clipping support is provided primarily in `examples/mlperf/optim.py`:

- **Gradient Accumulation:** Gradients can be scaled down by accumulation factor, enabling effective larger batch sizes without memory overflow.
- **Gradient Clipping:** `clip_grads()` scales gradients to enforce a maximum norm threshold, preventing exploding gradients during training.
- **Faster Clipping:** Via `fclip_grads()` uses optimized CUDA kernels (when enabled) for squared norm summation for speed [examples/mlperf/optim.py:23-37]().
- **Stochastic Rounding:** Optional stochastic rounding for bfloat16 gradients for numerical stability [examples/mlperf/optim.py:13-21]().

### GradAccClipAdamW

This optimizer wrapper implements AdamW with gradient accumulation and gradient norm clipping integrated:

- Maintains exponential moving averages (b1, b2), weight decay, and epsilon parameters.
- Builds master weights for mixed-precision training when enabled (e.g., FP32 master weights for BF16 parameters).
- Applies stochastic rounding and optional FP8 quantization compatibility.
- Gradient clipping and accumulation are handled before the optimizer step.

This class coordinates between raw gradients, master weights, and clipped, scaled updates applied to parameters.

Sources: [examples/mlperf/optim.py:39-118](), [tinygrad/nn/optim.py:39-118]()

---

## Learning Rate Schedulers

Although mostly implemented outside core tinygrad, learning rate schedulers like the polynomial decay with warmup are integrated tightly:

- **PolynomialDecayWithWarmup:** Gradually increases learning rate linearly during warmup steps, then decays polynomially to a specified end LR [examples/mlperf/model_train.py:107-113]().
- **Scheduler Grouping:** Allows combining multiple schedulers controlling separate optimizers or parameter groups for fine-grained control.

Schedulers regularly update the learning rate tensor inside the optimizer during training loops, thus enabling dynamic adjustment without changing code semantics.

Sources: [examples/mlperf/model_train.py:107-113](), [test/external/external_test_optim.py:90-101]()

---

## Training Loops and Execution Flow

Training loops following the standard paradigm use the infrastructure described above, typically structured as:

1. **Zero Gradients:** `opt.zero_grad()` clears all accumulated gradients in the parameters.
2. **Forward Pass:** Model applied to input tensor producing loss tensor.
3. **Backward Pass:** `loss.backward()` triggers autograd to compute gradients.
4. **Optimizer Step:** `opt.schedule_step()` executes update step (sometimes deferred or fused).
5. **Tensor Realize:** Realize all pending computations to sync to device.

Example from `examples/beautiful_mnist.py`:

```python
@TinyJit
@Context(TRAINING=1)
def train_step(self, X_train:Tensor, Y_train:Tensor) -> Tensor:
  opt.zero_grad()
  samples = Tensor.randint(getenv("BS", 512), high=X_train.shape[0])
  loss = self(X_train[samples]).sparse_categorical_crossentropy(Y_train[samples]).backward()
  return loss.realize(*opt.schedule_step())
```

### Execution Diagram

```mermaid
graph LR
    Zero["opt.zero_grad()"]
    Forward["Model Forward Pass"]
    Loss["Loss Computation"]
    Backward["loss.backward()"]
    Schedule["opt.schedule_step()"]
    Realize["Tensor.realize()"]

    Zero --> Forward --> Loss --> Backward --> Schedule --> Realize
```
*Figure 2: Execution flow of a standard training step.*

Sources: [examples/beautiful_mnist.py:21-27](), [examples/mlperf/model_train.py:16-136]()

### Integration with JIT and Precompiled Functions

- The training step is often decorated with `@TinyJit` which compiles and caches the computation graphs.
- The `@function` decorator allows modular precompilation of custom differentiable functions, used internally by layers and loss functions.
- `Context(TRAINING=1)` ensures autograd is active during backward passes.

Sources: [examples/beautiful_mnist.py:21-27]()

---

## Summary Diagram: From Training Concepts to Code Entities

This diagram maps high-level training concepts to their core code representations for clarity.

```mermaid
graph TD
    subgraph "Training Concepts"
        Loss["Loss Tensor (scalar)"]
        Params["Model Parameters (weights)"]
        Grads["Gradients (dParams)"]
        Update["Parameter Update Step"]
        Scheduler["Learning Rate Scheduler"]
        TrainingLoop["Train Step Function"]
    end

    subgraph "tinygrad Code Entities"
        Tensor["core Tensor"]
        Optimizer["Optimizer Base Class"]
        AdamW["GradAccClipAdamW"]
        LARS["LARS Optimizer"]
        Muon["Muon Optimizer"]
        OptimizerGroup["OptimizerGroup"]
        ZeroGrad["Optimizer.zero_grad()"]
        Backward["Tensor.backward()"]
        ScheduleStep["Optimizer.schedule_step()"]
        LRScheduler["LR Scheduler Classes"]
        FuncDecorator["@function decorator"]
        TinyJitDecorator["@TinyJit decorator"]
    end

    Loss --> Backward
    Params --> Tensor
    Grads --> Tensor
    Backward --> Grads
    ZeroGrad --> Params
    ScheduleStep --> Update
    Optimizer --> ScheduleStep
    AdamW --> Optimizer
    LARS --> Optimizer
    Muon --> Optimizer
    OptimizerGroup --> Optimizer
    LRScheduler --> ScheduleStep
    TrainingLoop --> ZeroGrad
    TrainingLoop --> Backward
    TrainingLoop --> ScheduleStep
    TrainingLoop --> TinyJitDecorator
    FuncDecorator --> TrainingLoop
```
*Figure 3: Mapping of high-level training abstractions to corresponding tinygrad codebase symbols.*

Sources: [tinygrad/nn/optim.py:7-130](), [examples/beautiful_mnist.py:18-27]()

---

# References

- Layers: `tinygrad/nn/__init__.py`, `examples/beautiful_mnist.py` [7-16]()
- Optimizers: `tinygrad/nn/optim.py` [7-130](), `examples/mlperf/optim.py` [39-118]()
- Gradient handling: `examples/mlperf/optim.py` [23-37]()
- Learning rate schedulers: `examples/mlperf/model_train.py` [107-113](), `test/external/external_test_optim.py` [90-101]()
- Training loops: `examples/beautiful_mnist.py` [21-27](), `examples/mlperf/model_train.py` [16-136]()

---

# Page: Data Loading

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hlb_cifar10.py](examples/hlb_cifar10.py)
- [examples/llm.c/export.py](examples/llm.c/export.py)
- [examples/mlperf/dataloader.py](examples/mlperf/dataloader.py)
- [examples/mlperf/helpers.py](examples/mlperf/helpers.py)
- [examples/mlperf/initializers.py](examples/mlperf/initializers.py)
- [examples/mlperf/model_eval.py](examples/mlperf/model_eval.py)
- [examples/mlperf/model_spec.py](examples/mlperf/model_spec.py)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI350X/dev_run_fp8.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI350X/dev_run_fp8.sh)
- [extra/datasets/openimages.py](extra/datasets/openimages.py)
- [extra/models/bert.py](extra/models/bert.py)
- [extra/models/clip.py](extra/models/clip.py)
- [extra/models/convnext.py](extra/models/convnext.py)
- [extra/models/mask_rcnn.py](extra/models/mask_rcnn.py)
- [extra/models/retinanet.py](extra/models/retinanet.py)
- [extra/models/unet.py](extra/models/unet.py)
- [extra/training.py](extra/training.py)
- [test/external/mlperf_stable_diffusion/external_test_eval.py](test/external/mlperf_stable_diffusion/external_test_eval.py)
- [test/external/mlperf_stable_diffusion/external_test_models.py](test/external/mlperf_stable_diffusion/external_test_models.py)
- [test/testextra/test_fp8_linear.py](test/testextra/test_fp8_linear.py)
- [tinygrad/nn/datasets.py](tinygrad/nn/datasets.py)

</details>



This document describes the multiprocessing data loading infrastructure, preprocessing pipelines, shared memory optimization, and dataset utilities in tinygrad. Data loading in tinygrad is architected to support high-throughput training by leveraging parallel CPU workers to load and preprocess data asynchronously, sharing data efficiently with the training process using shared memory to minimize overhead.

The core dataset utilities reside primarily in `tinygrad/nn/datasets.py` for simple dataset loading and transformations, while more advanced multiprocessing data loaders, preprocessing pipelines, and MLPerf-specific datasets are implemented in `examples/mlperf/dataloader.py` and the dataset preprocessing scripts in `extra/datasets/`.

---

## System Architecture

The data loading system in tinygrad implements a multiprocessing producer-consumer model:

- **Producer (worker) processes** (`loader_process`) perform blocking I/O operations such as reading images from disk or network, and CPU-intensive preprocessing like cropping, normalization, or augmentation [examples/mlperf/dataloader.py:39-71]().
- **Shared memory** buffers (`shared_memory.SharedMemory`) hold the preprocessed data bytes shaped as Tensors (`Tensor.empty`) to be used by the training process [examples/mlperf/dataloader.py:125-131]().
- The **main training process** acts as the consumer, reading batches of preprocessed data from shared memory with near zero-copy overhead [examples/mlperf/dataloader.py:111-117]().

This architecture enables loading and preprocessing to overlap with GPU training, accelerating overall throughput.

### Data Flow Overview

```mermaid
flowchart TB
subgraph MainTrainingProcess["Main Training Process"]
    TrainLoop["Training Loop"]
    ReceiveBatch["receive_batch() [examples/mlperf/dataloader.py:111]"]
    RealizeBatch["Realize Batch (Tensor from shared memory)"]
    DatasetCall["Dataset call (e.g., batch_load_resnet) [examples/mlperf/dataloader.py:72]"]
end

subgraph SharedMemoryAndQueues["Shared Memory & Queues"]
    SharedMemory["Shared Memory (/dev/shm/...) [examples/mlperf/dataloader.py:125]"]
    QueueIn["multiprocessing.Queue (q_in) [examples/mlperf/dataloader.py:120]"]
    QueueOut["multiprocessing.Queue (q_out) [examples/mlperf/dataloader.py:120]"]
end

subgraph WorkerProcesses["Worker Processes"]
    LoaderProcess["loader_process [examples/mlperf/dataloader.py:39]"]
    ImageLoad["Image.open() from disk [examples/mlperf/dataloader.py:50]"]
    Preprocess["Preprocessing functions: preprocess_train / center_crop [examples/mlperf/dataloader.py:57]"]
    WriteSHM["Assign preprocessed data to X[idx] [examples/mlperf/dataloader.py:68]"]
end

DatasetCall -->|"Put (idx, filename, val) into"| QueueIn
QueueIn -->|"Task"| LoaderProcess
LoaderProcess --> ImageLoad
ImageLoad --> Preprocess
Preprocess --> WriteSHM
WriteSHM --> SharedMemory
LoaderProcess -->|"Put idx into"| QueueOut
QueueOut -->|"Notify batch complete"| ReceiveBatch
ReceiveBatch --> RealizeBatch
RealizeBatch --> TrainLoop
```

- The main process launches multiple worker processes (`loader_process`) and allocates a large shared memory buffer as a Tensor (`X`) [examples/mlperf/dataloader.py:130-138]().
- The main process sends tasks `(idx, filename, val_flag)` over `q_in` queue to workers [examples/mlperf/dataloader.py:95]().
- Workers read the image file, apply preprocessing, and write the byte data directly into the shared memory Tensor at index `idx` [examples/mlperf/dataloader.py:50-68]().
- Workers notify completion by writing the processed index to `q_out` [examples/mlperf/dataloader.py:69]().
- The main process batches the received indices to return fully prepared Tensor batches to the training loop [examples/mlperf/dataloader.py:111-117]().

Sources: [examples/mlperf/dataloader.py:13-71](), [examples/mlperf/dataloader.py:72-118](), [tinygrad/nn/datasets.py:4-14]()

### Key Components Summary

| Component | Code Entity(s) | Description |
|-------------------------------|----------------------------------------------|---------------------------------------------------------------|
| Remote download & decompression | `Tensor.from_url` | Fetches datasets from URLs (gzip, raw), caches as Tensors [tinygrad/nn/datasets.py:6]() |
| Tar archive extraction | `tar_extract` | Extracts files from tarball buffer into dictionary of Tensors [tinygrad/nn/datasets.py:2]() |
| MNIST dataset loader | `mnist()` | Downloads and loads Fashion-MNIST as Tensors with standard shaping [tinygrad/nn/datasets.py:4-8]() |
| CIFAR-10 dataset loader | `cifar()` | Extracts CIFAR batches from tar, concatenates and separates images and labels [tinygrad/nn/datasets.py:10-14]() |
| Multiprocessing queue wrapper | `MyQueue` | Custom pipe-based queues with optional locking for multiprocessing IPC [examples/mlperf/dataloader.py:13-27]() |
| Shared memory Tensor allocation | `Tensor.empty(..., device="disk:/dev/shm/...")` | Uses POSIX shared memory for zero-copy IPC between loader processes and main training [examples/mlperf/dataloader.py:125-131]() |
| Shuffle index generator | `shuffled_indices()` | Efficient indexed shuffle as a generator without storing full shuffled array [examples/mlperf/dataloader.py:28-37]() |

Sources: [tinygrad/nn/datasets.py:2-14](), [examples/mlperf/dataloader.py:13-37](), [examples/mlperf/dataloader.py:125-131]()

---

## Preprocessing Pipelines

tinygrad supports several preprocessing pipelines tailored towards different dataset types, used in their respective data loading implementations.

### Computer Vision: MNIST, CIFAR, ImageNet

- **MNIST**: Simple `Tensor.from_url` downloads compressed label and image files, strips header bytes, and reshapes to `(N, 1, 28, 28)` for grayscale images. Fully in-memory after load [tinygrad/nn/datasets.py:4-8]().

- **CIFAR-10**: The CIFAR extractor loads the binary from tarballs using `tar_extract`, stacks the batches, transforms raw byte arrays into Tensors with shape `(N, 3, 32, 32)`, and separates labels [tinygrad/nn/datasets.py:10-14]().

- **ResNet ImageNet**: 
  - Uses multiprocessing workers (`loader_process`) to read JPEG files [examples/mlperf/dataloader.py:39-50]().
  - Preprocessing includes resizing, cropping (`center_crop` for validation, augmentation with random seed for training) [examples/mlperf/dataloader.py:53-64]().
  - Uses pillow-simd for efficient image processing [examples/mlperf/dataloader.py:56]().
  - Images are converted to NumPy array bytes and copied directly into shared memory Tensors for efficient GPU consumption [examples/mlperf/dataloader.py:68,131]().
  - Supports padded batches for incomplete last batches via `pad_first_batch` [examples/mlperf/dataloader.py:78-82]().
  - See the multiprocessing flow in `batch_load_resnet()` and `loader_process()` [examples/mlperf/dataloader.py:39-71](), [examples/mlperf/dataloader.py:72-143]().

Sources: [tinygrad/nn/datasets.py:4-14](), [examples/mlperf/dataloader.py:39-143]()

### Medical Imaging: KiTS19 Dataset

KiTS19 pipeline illustrates complex 3D volumetric data handling for UNet3D models:

```mermaid
graph TD
    A["NIfTI File Path"] -->|"load_pair()"| B["Load image & label NIfTI"]
    B -->|"resample3d()"| C["Resample volumes to target spacing"]
    C -->|"normal_intensity()"| D["Intensity normalization & clipping"]
    D -->|"pad_to_min_shape()"| E["Pad volumes to required shape"]
    E -->|"np.save()"| F["Save preprocessed npy files in cache"]
    F --> G["Iterate function yields preprocessed batches with augmentation"]
```

- Preprocessing involves:
  - Loading NIfTI files (image and segmentation label) [extra/datasets/kits19.py:57-62]().
  - Resampling volumes to a canonical spacing using PyTorch interpolation [extra/datasets/kits19.py:73-85]().
  - Applying intensity clipping, normalization [extra/datasets/kits19.py:86-97]().
  - Padding to minimum shape requirements [extra/datasets/kits19.py:114-125]().
- Training iteration optionally applies balanced cropping, random flipping, Gaussian noise augmentation [extra/datasets/kits19.py:126-146]().
- Using a sliding window inference function, volumes are processed in overlapping patches during evaluation [examples/mlperf/model_eval.py:76]().
- See detailed implementation in `extra/datasets/kits19.py` [extra/datasets/kits19.py:57-146]().

Sources: [extra/datasets/kits19.py:57-62](), [extra/datasets/kits19.py:73-97](), [extra/datasets/kits19.py:114-146](), [examples/mlperf/model_eval.py:76]()

### Natural Language Processing: BERT Dataset

For BERT style language modeling:

- Input batches are dictionaries of masked token sequences, masks, segment IDs, and labels [examples/mlperf/dataloader.py:163-172]().
- `process_batch_bert()` concatenates a list of such dictionaries into batched CPU Tensors for model input [examples/mlperf/dataloader.py:163-172]().

- `InterleavedDataset` class implements a round-robin merged queue from multiple dataset files loading batches independently to increase throughput for large datasets during training [examples/mlperf/dataloader.py:178-196]().

Sources: [examples/mlperf/dataloader.py:163-172](), [examples/mlperf/dataloader.py:178-196]()

---

## Shared Memory and Multiprocessing

To optimize data transfer latency and CPU-GPU data sharing, tinygrad uses POSIX shared memory:

- The shared memory segment is allocated with a fixed size corresponding to the batch capacity and tensor shape (`shared_memory.SharedMemory`) [examples/mlperf/dataloader.py:125]().
- Accessed via memory-mapped files in `/dev/shm/` (Linux specific) [examples/mlperf/dataloader.py:124-131]().
- The "disk" device in tinygrad is leveraged to wrap shared memory regions as Tensors for zero-copy semantics (`Tensor.empty(..., device="disk:/dev/shm/...")`) [examples/mlperf/dataloader.py:131]().
- The multiprocessing queues `q_in` and `q_out` communicate tasks and completion statuses between main and loader processes [examples/mlperf/dataloader.py:120]().
- Workers write preprocessed image bytes directly into the shared memory Tensor indexed by the main process (`X[idx].flatten().assign(img.tobytes())`) [examples/mlperf/dataloader.py:68]().
- The `Cookie` class manages batch lifecycle for prefetching next batches [examples/mlperf/dataloader.py:103-109]().

### Shared Memory Data Flow Sequence

```mermaid
sequenceDiagram
    participant Main as "Main Training Process"
    participant Worker as "Loader Process (loader_process)"
    participant SHM as "Shared Memory (/dev/shm)"

    Main->>SHM: Create shared memory segment (shared_memory.SharedMemory) [examples/mlperf/dataloader.py:125]
    Main->>Main: Tensor.empty(batch_size*count, device='disk:/dev/shm/shm_name') [examples/mlperf/dataloader.py:131]
    Main->>Worker: Spawn loader_process(q_in, q_out, X, seed) [examples/mlperf/dataloader.py:135]
    loop Enqueue batches
        Main->>q_in: Put (idx, filename, val) [examples/mlperf/dataloader.py:95]
    end
    Worker->>Worker: Read image from filename via Image.open() [examples/mlperf/dataloader.py:50]
    Worker->>Worker: Apply preprocessing (preprocess_train / center_crop) [examples/mlperf/dataloader.py:57-64]
    Worker->>SHM: Write preprocessed bytes into X[idx] [examples/mlperf/dataloader.py:68]
    Worker->>q_out: Put idx [examples/mlperf/dataloader.py:69]
    Main->>q_out: Read idx (batch completion) [examples/mlperf/dataloader.py:113]
    Main->>Main: Batch ready to yield: X[batch_slice], Y[batch_slice] [examples/mlperf/dataloader.py:117]
```

This IPC approach avoids unnecessary copies, particularly beneficial for large image batches or volumetric data such as ImageNet or KiTS19.

Resources like pillow-simd and deterministic seeding ensure consistent augmentations in shared memory workers [examples/mlperf/dataloader.py:56-63]().

Sources: [examples/mlperf/dataloader.py:50-135](), [examples/mlperf/dataloader.py:103-117]()

---

## Dataset Utilities Summary

| Dataset / Utility | Location | Key Features |
|-------------------|----------|--------------|
| MNIST (Fashion) | `tinygrad/nn/datasets.py` | Downloads, decompresses gzipped files to in-memory Tensors. Shapes images and labels properly; caching via URL fetch [tinygrad/nn/datasets.py:4-8]() |
| CIFAR-10 | `tinygrad/nn/datasets.py` | Extracts tarball batches, concatenates into a large Tensor; separates labels and reshapes images [tinygrad/nn/datasets.py:10-14]() |
| ImageNet ResNet | `examples/mlperf/dataloader.py` | Multiprocessing loading with shared memory mapping; utilizes pillow-simd; deterministic augmentation via seeding; batch padding support [examples/mlperf/dataloader.py:39-143]() |
| KiTS19 3D Medical | `extra/datasets/kits19.py` | Complex volume loading, resampling, normalization, augmentation; cached npy files; sliding window inference batching [extra/datasets/kits19.py:57-146]() |
| BERT Dataset | `examples/mlperf/dataloader.py` | Batch processing of masked sequences; interleaved file loading with queue merging for throughput [examples/mlperf/dataloader.py:163-196]() |
| OpenImages | `extra/datasets/openimages.py` | Conversion from OpenImages XML/CSV annotations to COCO JSON format; bounding box and category handling [extra/datasets/openimages.py:70-98]() |

### Shuffling and Sampling

- To shuffle large datasets efficiently without memory overhead, `shuffled_indices(n, seed)` returns a generator that yields shuffled indices on-the-fly using a memory-efficient swapping algorithm [examples/mlperf/dataloader.py:28-37]().
- Padding the first batch can make the total number of samples divisible by batch size for easier batching when dataset size is not a multiple of batch size [examples/mlperf/dataloader.py:78-82]().

---

This design and implementation in tinygrad enables highly efficient data pipelines capable of saturating GPU compute resources with minimal host bottleneck in large-scale training scenarios.

Sources:  
[examples/mlperf/dataloader.py:13-159]()  
[tinygrad/nn/datasets.py:1-14]()  
[extra/datasets/kits19.py:57-146]()  
[extra/datasets/openimages.py:70-98]()

---

# Page: Built-in LLM Server

# Built-in LLM Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/device/amd/test_llm.py](test/device/amd/test_llm.py)
- [test/null/test_llm_server.py](test/null/test_llm_server.py)
- [test/null/test_llm_tokenizer.py](test/null/test_llm_tokenizer.py)
- [test/runtime/test_llm_mla.py](test/runtime/test_llm_mla.py)
- [test/runtime/test_llm_quantized.py](test/runtime/test_llm_quantized.py)
- [tinygrad/llm/chat.html](tinygrad/llm/chat.html)
- [tinygrad/llm/cli.py](tinygrad/llm/cli.py)
- [tinygrad/llm/gguf.py](tinygrad/llm/gguf.py)
- [tinygrad/llm/hf.py](tinygrad/llm/hf.py)
- [tinygrad/llm/kernels/amd.py](tinygrad/llm/kernels/amd.py)
- [tinygrad/llm/model.py](tinygrad/llm/model.py)
- [tinygrad/llm/serve.py](tinygrad/llm/serve.py)
- [tinygrad/viz/assets/cdn.jsdelivr.net/npm/markdown-it@15.0.1/dist/browser/markdown-it.umd.min.js](tinygrad/viz/assets/cdn.jsdelivr.net/npm/markdown-it@15.0.1/dist/browser/markdown-it.umd.min.js)
- [tinygrad/viz/fetch_assets.sh](tinygrad/viz/fetch_assets.sh)

</details>



The built-in LLM server in tinygrad provides a self-contained inference infrastructure for large language models (LLMs). It integrates model inference, tokenization, an OpenAI-compatible HTTP API server, web-based chat UI, and custom AMD GPU acceleration kernels. This enables running advanced transformer-based conversational models supporting Mixture of Experts (MoE), Multi-Head Latent Attention (MLA), rotary positional embeddings (RoPE), YaRN context scaling, and efficient KV-caching.

The server implementation resides in `tinygrad/llm/`, comprising:
- `model.py`: Implements the `Transformer` architecture, MoE layers, attention variants, rotary embeddings, and generation logic [tinygrad/llm/model.py:1-160]().
- `cli.py`: Implements `SimpleTokenizer`, a BPE-compatible tokenizer supporting GGUF metadata extraction and HuggingFace vocabularies [tinygrad/llm/cli.py:11-98]().
- `serve.py`: An HTTP server handling OpenAI-compatible REST endpoints (`/v1/chat/completions`, `/v1/models`), streaming chunk delivery, and tool call parsing [tinygrad/llm/serve.py:1-126]().
- `kernels/amd.py`: AMD-specific custom GPU kernels accelerating quantized matrix multiplication (`Linear`), FP8 matrix operations (`fp8_matmul`), and intra-wave reductions (`warp_reduce`) [tinygrad/llm/kernels/amd.py:1-117]().
- `gguf.py`: GGUF format parser and dequantization engine mapping GGML types to tinygrad tensors [tinygrad/llm/gguf.py:1-102]().
- `chat.html`: A minimal web UI for browser-based interactive chat [tinygrad/llm/chat.html:1-53]().

---

## 1. Core Architecture Subsystems

The LLM inference pipeline links text processing, model execution, low-level hardware optimizations, and network serving:

- **Model Execution (`tinygrad/llm/model.py`):** Defines hyperparameter configurations (`TransformerConfig`, `YaRNConfig`, `SSMConfig`, `HCConfig`) and constructs transformer blocks with optional MoE, state-space model layers, and manifold-constrained hyper-connections [tinygrad/llm/model.py:18-134]().
- **Tokenization (`tinygrad/llm/cli.py`):** Handles text-to-token encoding and streaming decoding via `SimpleTokenizer`, aligning with vocabularies from GGUF files and HuggingFace configurations [tinygrad/llm/cli.py:11-70]().
- **Serving & Routing (`tinygrad/llm/serve.py`):** Uses an HTTP TCP server to route requests, normalize chat messages, stream Server-Sent Events (SSE), and parse embedded tool calls [tinygrad/llm/serve.py:10-126]().
- **Hardware Kernels (`tinygrad/llm/kernels/amd.py`):** Provides custom HIP/AMDGCN kernels for devices supporting RDNA3/4 or CDNA instruction sets, accelerating quantized formats (Q2_K through Q6_K, IQ quants, Q8_0) and FP8 gemms [tinygrad/llm/kernels/amd.py:28-117]().

Sources: [tinygrad/llm/model.py:1-160](), [tinygrad/llm/cli.py:11-98](), [tinygrad/llm/serve.py:1-126](), [tinygrad/llm/kernels/amd.py:1-117]()

---

## 2. Data Flow: Request to Token Generation

The end-to-end data flow bridges natural language interactions with the underlying execution engine:

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserPrompt["User HTTP POST /v1/chat/completions"]
        ResponseText["Streamed SSE text chunks (delta.content)"]
    end

    subgraph CodeEntitySpace
        HTTPServer["LLMServer / Handler (serve.py)"]
        Tokenizer["SimpleTokenizer (cli.py)"]
        TransformerModel["Transformer (model.py)"]
        FFNLayer["FFNBlock / ExpertGating (model.py)"]
        AMDKernel["Linear / fp8_matmul (kernels/amd.py)"]
    end

    UserPrompt --> HTTPServer
    HTTPServer --> Tokenizer
    Tokenizer -- "encode()" --> TransformerModel
    TransformerModel --> FFNLayer
    FFNLayer -- "custom weights" --> AMDKernel
    AMDKernel --> TransformerModel
    TransformerModel -- "generate() tokens" --> Tokenizer
    Tokenizer --> HTTPServer
    HTTPServer --> ResponseText
```

**Data Flow Sequence:**
1. A client sends a chat completion JSON request to `Handler` (`serve.py`) [tinygrad/llm/serve.py:71-77]().
2. Messages are normalized and tokenized into integer lists using `SimpleTokenizer` (`cli.py`) [tinygrad/llm/cli.py:84-90]().
3. Tokens are fed into the `Transformer` model (`model.py`), which manages KV caching and block-by-block forward passes [tinygrad/llm/model.py:1-160]().
4. Feed-forward and attention modules dispatch computations to device kernels, utilizing custom AMD acceleration where available (`kernels/amd.py`) [tinygrad/llm/kernels/amd.py:28-117]().
5. Generated token IDs are decoded incrementally via `stream_decoder()` and mapped to SSE chunks by `StreamRouter` [tinygrad/llm/serve.py:43-108]().

Sources: [tinygrad/llm/model.py:1-160](), [tinygrad/llm/cli.py:84-90](), [tinygrad/llm/serve.py:43-126](), [tinygrad/llm/kernels/amd.py:28-117]()

---

## 3. Transformer Model & Attention Internals

### 3.1 Rotary Positional Embeddings & YaRN
Rotary positional embeddings (RoPE) are constructed using frequency computations and applied to query and key projections:
- `precompute_freqs_cis(dim, end, theta, device, yarn)` generates complex exponential cis tensors, supporting YaRN context scaling factors (`YaRNConfig`) for extended context windows [tinygrad/llm/model.py:26-37]().
- `apply_rope(x, freqs_cis, interleaved)` rotates query and key tensor pairs across the final dimension [tinygrad/llm/model.py:44-49]().

### 3.2 Mixture of Experts (MoE)
- `ExpertGating` defines routing behaviors (`SOFTMAX`, `SIGMOID`, `SOFTMAX_WEIGHT`, `SQRT_SOFTPLUS`) [tinygrad/llm/model.py:12-17]().
- `pairwise_topk(x, k)` evaluates sorting and selection masks to extract top-k experts per token [tinygrad/llm/model.py:56-62]().
- `FFNBlock` handles token dispatching across routed expert weight matrices [tinygrad/llm/model.py:152-160]().

### 3.3 Advanced Architectures
- **Hyper-Connections (`HyperConnection`):** Implements manifold-constrained residual streams mixed via doubly stochastic Sinkhorn matrices [tinygrad/llm/model.py:75-151]().
- **State-Space Models (`SSMConfig`):** Supports selective state-space layers alongside transformer blocks [tinygrad/llm/model.py:65-73]().

Sources: [tinygrad/llm/model.py:12-160]()

---

## 4. Tokenizer Design and GGUF/HF Loading

`SimpleTokenizer` provides BPE tokenization compatible with models like LLaMA-3, Qwen-2, and Tekken [tinygrad/llm/cli.py:11-46]().

- **Initialization:** Parses normal tokens and special control markers [tinygrad/llm/cli.py:41-46]().
- **GGUF Vocabulary Extraction:** `SimpleTokenizer.from_gguf_kv(kv)` reads token arrays, token types, and special token identifiers directly from GGUF metadata dictionaries [tinygrad/llm/cli.py:48-56]().
- **HuggingFace Integration:** `SimpleTokenizer.from_hf(path, preset)` loads `config.json`, `tokenizer.json`, and optional jinja chat templates [tinygrad/llm/cli.py:58-70]().
- **Incremental Streaming:** `stream_decoder()` instantiates an incremental UTF-8 decoder (`codecs.getincrementaldecoder`) to safely handle multi-byte characters split across token boundaries [tinygrad/llm/serve.py:89](), [tinygrad/llm/cli.py:93-96]().

Sources: [tinygrad/llm/cli.py:11-96](), [tinygrad/llm/serve.py:89]()

---

## 5. HTTP API Server and Streaming API

`serve.py` implements an OpenAI-compatible API server using Python's standard library `http.server`.

- **Request Normalization (`normalize_messages`):** Ensures tool call arguments stored as JSON strings are deserialized into dictionaries, and coalesces multi-part text messages [tinygrad/llm/serve.py:32-42]().
- **Stream Routing (`StreamRouter`):** Manages real-time routing of generated tokens into reasoning blocks (`<think>`), standard content, or tool call buffers (`<tool_call>`) [tinygrad/llm/serve.py:43-70]().
- **Tool Call Parsing (`parse_tool_call`):** Extracts function names and arguments from Hermes JSON objects, XML tags, or GLM markup patterns [tinygrad/llm/serve.py:10-30]().
- **Chat Completion Handler (`Handler.run_model`):** Yields Server-Sent Events matching OpenAI's `chat.completion.chunk` specification, complete with token usage tracking and finish reasons (`stop`, `length`, `tool_calls`) [tinygrad/llm/serve.py:71-126]().

Sources: [tinygrad/llm/serve.py:10-126]()

---

## 6. Custom AMD Kernels & Quantized Execution

For AMD hardware running RDNA3/4 or CDNA architectures, `tinygrad/llm/kernels/amd.py` provides highly optimized custom kernels [tinygrad/llm/kernels/amd.py:28-44]().

- **Kernel Support Check (`amd_custom_kernels_supported`):** Inspects device target identifiers and active HIP renderers [tinygrad/llm/kernels/amd.py:28-37]().
- **Packed Weight Matching (`find_packed`):** Scans tensor graphs to identify dequantization expressions matching GGUF quantization formats (Q8_0, Q2_K through Q6_K, IQ variants) enabling zero-copy weight views [tinygrad/llm/kernels/amd.py:72-100]().
- **Quantized Linear (`Linear`):** Subclasses `nn.Linear` to execute optimized quantized matrix multiplication paths [tinygrad/llm/kernels/amd.py:101-117]().
- **FP8 Matrix Multiplication (`fp8_matmul`):** Implements dynamic scaling and quantization for FP8 tensor operations [tinygrad/llm/kernels/amd.py:58-68]().
- **Dequantization (`ggml_data_to_tensor`):** Parses raw GGML binary blocks into usable tinygrad tensors [tinygrad/llm/gguf.py:29-102]().

Sources: [tinygrad/llm/kernels/amd.py:28-117](), [tinygrad/llm/gguf.py:29-102]()

---

## 7. Natural Language to Code Entity Mapping

The following diagram associates external inference requests and client interactions with concrete codebase symbols and functions:

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLPRequest["JSON chat message payload (/v1/chat/completions)"]
        StreamOutput["SSE Chunk stream (chat.completion.chunk)"]
    end

    subgraph CodeEntitySpace
        HttpHandler["Handler.run_model (serve.py)"]
        StreamRouter["StreamRouter.route() (serve.py)"]
        ToolParser["parse_tool_call() (serve.py)"]
        Tokenizer["SimpleTokenizer.encode() / decode() (cli.py)"]
        ModelCore["Transformer.generate() (model.py)"]
        Experts["FFNBlock._feed_forward() (model.py)"]
        AMDLinear["Linear.set_quantized() (kernels/amd.py)"]
        GGUFLoader["ggml_data_to_tensor() (gguf.py)"]
    end

    NLPRequest --> HttpHandler
    HttpHandler --> Tokenizer
    Tokenizer --> ModelCore
    ModelCore --> Experts
    Experts --> AMDLinear
    AMDLinear --> GGUFLoader
    ModelCore --> Tokenizer
    Tokenizer --> StreamRouter
    StreamRouter --> ToolParser
    ToolParser --> HttpHandler
    HttpHandler --> StreamOutput
```

Sources: [tinygrad/llm/serve.py:10-126](), [tinygrad/llm/cli.py:11-90](), [tinygrad/llm/model.py:1-160](), [tinygrad/llm/kernels/amd.py:72-117](), [tinygrad/llm/gguf.py:29-102]()

---

# Page: Model Zoo and Examples

# Model Zoo and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hlb_cifar10.py](examples/hlb_cifar10.py)
- [examples/mlperf/initializers.py](examples/mlperf/initializers.py)
- [examples/mlperf/model_spec.py](examples/mlperf/model_spec.py)
- [extra/models/bert.py](extra/models/bert.py)
- [extra/models/clip.py](extra/models/clip.py)
- [extra/models/convnext.py](extra/models/convnext.py)
- [extra/models/mask_rcnn.py](extra/models/mask_rcnn.py)
- [extra/models/retinanet.py](extra/models/retinanet.py)
- [extra/models/unet.py](extra/models/unet.py)
- [extra/training.py](extra/training.py)
- [test/external/mlperf_stable_diffusion/external_test_models.py](test/external/mlperf_stable_diffusion/external_test_models.py)
- [tinygrad/nn/datasets.py](tinygrad/nn/datasets.py)

</details>



This page provides a high-level overview of the reference model implementations, benchmark scripts, and export/import infrastructure included in the tinygrad repository. These components serve as validated examples spanning natural language processing, computer vision, generative AI, and MLPerf benchmarking, demonstrating tinygrad's capabilities across multiple hardware backends such as Metal, CUDA, HIP, and Qualcomm.

The "Model Zoo and Examples" section organizes the repository's key modeling resources into four main subtopics, with detailed technical treatments available on their respective child pages:

- **Large Language Models**  
- **Vision and Diffusion Models**  
- **MLPerf Benchmarks**  
- **ONNX, Export, and Framework Interop**  

Each child page expands on specific models, training pipelines, benchmark setups, or interoperability features.

---

## Repository Organization and Model Distribution

The model zoo's code is spread primarily between the `examples/` directory, containing runnable scripts for training and inference demos, and the `extra/models/` directory, which offers reusable model architecture definitions and supporting utilities.

| Model Category           | Typical File Paths                        | Representative Classes/Functions                     |
|-------------------------|-----------------------------------------|----------------------------------------------------|
| **Large Language Models**| `examples/llama3.py`, `examples/gpt2.py`, `extra/models/bert.py` | `BertForQuestionAnswering`, `Int8Linear`, `NF4Linear` [extra/models/bert.py:13-41]() |
| **Vision and Diffusion** | `extra/models/unet.py`, `extra/models/clip.py`, `extra/models/retinanet.py` | `UNetModel`, `FrozenOpenClipEmbedder`, `RetinaNet` [extra/models/unet.py:141-160](), [extra/models/clip.py:140-180](), [extra/models/retinanet.py:38-54]() |
| **MLPerf Benchmarks**    | `examples/mlperf/initializers.py`, `examples/mlperf/model_spec.py` | `Conv2dHeNormal`, `LinearBert`, `spec_resnet()` [examples/mlperf/initializers.py:26-51](), [examples/mlperf/model_spec.py:13-35]() |
| **ONNX & Export**        | `tinygrad/nn/onnx.py`, `extra/export_model.py`, `examples/openpilot/compile3.py` | `OnnxRunner`, `OnnxPBParser`, export scripts [tinygrad/nn/onnx.py:121-165]() |

---

### Mapping Natural Language Model Space to Code Entities

Graph 1: LLM & NLP Model Space to Code Entities
```mermaid
graph TB
    subgraph "Natural Language Models"
        LLaMA["examples/llama3.py and extra/models/llama.py<br/>LLaMA 1/2/3 implementations"]
        GPT2["examples/gpt2.py<br/>GPT-2 models with weight loading & GGUF support"]
        BERT["extra/models/bert.py<br/>BertForQuestionAnswering and BertForPretraining"]
    end
    
    subgraph "Primary Code Entities"
        Transformer["class Transformer<br/>extra/models/llama.py"]
        BertQA["class BertForQuestionAnswering<br/>extra/models/bert.py"]
        Int8Linear["class Int8Linear<br/>examples/llama3.py"]
        NF4Linear["class NF4Linear<br/>examples/llama3.py"]
        TinyJit["TinyJit decorator<br/>tinygrad/engine/jit.py"]
    end

    LLaMA --> Transformer
    LLaMA --> Int8Linear
    LLaMA --> NF4Linear
    GPT2 --> TinyJit
    BERT --> BertQA
```

---

### Mapping Vision and Diffusion Model Space to Code Entities

Graph 2: Vision & Diffusion Model Space to Code Entities
```mermaid
graph TB
    subgraph "Vision and Diffusion Models"
        SD["examples/stable_diffusion.py<br/>Stable Diffusion pipelines"]
        UNet["extra/models/unet.py<br/>UNetModel denoiser"]
        CLIP["extra/models/clip.py<br/>FrozenOpenClipEmbedder"]
        RetinaNet["extra/models/retinanet.py<br/>RetinaNet object detector"]
        MaskRCNN["extra/models/mask_rcnn.py<br/>Mask R-CNN detector"]
        ConvNeXtM["extra/models/convnext.py<br/>ConvNeXt classifier"]
    end
    
    subgraph "Core Code Components"
        UNetModel["class UNetModel<br/>extra/models/unet.py"]
        ClipEmbedder["class Closed.ClipEncoderLayer<br/>extra/models/clip.py"]
        RetinaNetModel["class RetinaNet<br/>extra/models/retinanet.py"]
        MaskRCNNModel["class BoxList & MaskRCNN<br/>extra/models/mask_rcnn.py"]
        ConvNeXtModel["class ConvNeXt<br/>extra/models/convnext.py"]
    end
    
    UNet --> UNetModel
    CLIP --> ClipEmbedder
    RetinaNet --> RetinaNetModel
    MaskRCNN --> MaskRCNNModel
    ConvNeXtM --> ConvNeXtModel
```

---

## Large Language Models  
For comprehensive details, see the child page [Large Language Models](#10.1).

tinygrad provides several state-of-the-art transformer-based LLM implementations with efficient inference features:

- **LLaMA 1/2/3 Family**: Full LLaMA models supporting memory-saving quantized linear layers (`Int8Linear`, `NF4Linear`), rotary embeddings, grouped query attention, and multi-device sharding [extra/models/llama.py:20-109](), [examples/llama3.py:71-143]().
- **GPT-2**: Standard transformer-based GPT-2 models with pretrained weight loading and GGUF format integration, including a JIT-optimized inference loop via the `TinyJit` decorator [examples/gpt2.py:70-158]().
- **BERT & Reasoning Models**: Implementation of encoder architectures like `BertForQuestionAnswering` and `BertForPretraining` with custom initialization routines [extra/models/bert.py:13-62](), [examples/mlperf/initializers.py:44-62]().

All LLM examples demonstrate advanced techniques like KV caching, quantization, and multi-GPU support to enable practical inference workloads.

---

## Vision and Diffusion Models  
For detailed coverage, see [Vision and Diffusion Models](#10.2).

tinygrad's vision model implementations span traditional CNN architectures and modern generative pipelines:

- **Diffusion Models**: Stable Diffusion v1.x/v2.x pipelines, composed of denoisers (`UNetModel`), variational autoencoders, and CLIP text encoders (`FrozenOpenClipEmbedder`) [extra/models/unet.py:141-160](), [extra/models/clip.py:140-180]().
- **Vision Backbones**: ResNet, EfficientNet, and `ConvNeXt` for image classification and feature extraction tasks [extra/models/convnext.py:19-33]().
- **Object Detection**: RetinaNet and Mask R-CNN implementations with anchor generation, NMS, and pretrained weight loaders [extra/models/retinanet.py:38-54](), [extra/models/mask_rcnn.py:116-200]().

Key components like group normalization, positional embeddings, and attention blocks underpin these architectures, illustrating tinygrad's broad expressivity.

---

## MLPerf Benchmarks  
See [MLPerf Benchmarks](#10.3) for implementation and performance details.

tinygrad includes MLPerf training and inference benchmark implementations, validating model accuracy and performance targets across supported hardware configurations (including "tinybox" setups):

- **Training and Inference**: Benchmarked via `examples/mlperf/model_spec.py` covering ResNet, RetinaNet, UNet3D, BERT, and Mask R-CNN [examples/mlperf/model_spec.py:13-59]().
- **Special Initializers**: Implements truncated normal sampling (`rand_truncn`), BERT-style initializations (`LinearBert`), and gelu activations (`gelu_erf`) conforming to MLPerf specifications [examples/mlperf/initializers.py:10-51]().
- **Performance Validation**: Includes test harnesses and training/evaluation loops [extra/training.py:7-57]().

---

## ONNX, Export, and Framework Interop  
For detailed treatment, see [ONNX, Export, and Framework Interop](#10.4).

tinygrad supports a variety of model import/export and interop features enhancing usability:

- **ONNX Parsing and Execution**: `OnnxPBParser` provides a pure-Python protobuf decoder that obviates external dependencies while parsing ONNX protobuf format [tinygrad/nn/onnx.py:121-165](). The `OnnxRunner` orchestrates execution of loaded ONNX models.
- **WebGPU and JS Export**: Models can be exported to WebGPU/JavaScript formats via `extra/export_model.py` facilitating deployment in browsers.
- **OpenPilot Compilation**: Demonstrates compiling a full ONNX driving model into native tinygrad code using JIT capture and backend scheduling [examples/openpilot/compile3.py:46-79]().
- **PyTorch Backend**: Interoperability layer for loading and using PyTorch weights and jit models, bridging established ecosystems with tinygrad.

---

## Common Implementation Patterns

### Weight Loading and Assignment Pipeline

| Step        | Code Reference                                | Description                               |
|-------------|-----------------------------------------------|-------------------------------------------|
| Fetching    | `fetch(url)` [examples/gpt2.py:124]()        | Downloads model weights from URL           |
| Loading     | `torch_load()` / `gguf_load()` [examples/llama3.py:57-68]() | Loads from PyTorch or GGUF format          |
| Assigning   | `get_child().assign()` [extra/models/bert.py:31]()| Assigns weight tensors to model parameters |
| Quantizing  | `Int8Linear.quantize()` [examples/llama3.py:81-97]() | Converts weights to quantized tensors       |

### JIT and Multi-Device Execution

Inference speedups utilize the `TinyJit` decorator to capture execution graphs for optimized replay, reducing Python overhead especially in autoregressive text generation or diffusion denoising loops [examples/gpt2.py:70-72](), [examples/openpilot/compile3.py:64-79]().

Large models are sharded across multiple devices using `shard()` [test/external/mlperf_stable_diffusion/external_test_models.py:38]() for parallelized weight storage and computation.

---

This parent page serves to provide a big-picture view and guide users to the specialized child pages for deeper technical and code-level details.

---

# Child Pages for Details

- [Large Language Models](#10.1) — LLaMA, GPT-2, BERT, Mixtral, QwQ, and gpt-oss implementations including quantization support. Covers files like `examples/llama3.py`, `examples/gpt2.py`, `extra/models/llama.py`, and the `examples/tinychat` chatbot example.

- [Vision and Diffusion Models](#10.2) — ResNet, RetinaNet, UNet3D, Mask R-CNN, CLIP, Stable Diffusion, SDXL, Whisper, YOLOv8, and EfficientNet implementations.

- [MLPerf Benchmarks](#10.3) — MLPerf training and inference benchmark scripts, model_train pipelines, optimizer implementations, and various training submissions on tinybox hardware.

- [ONNX, Export, and Framework Interop](#10.4) — ONNX import, export workflows, WebGPU/JavaScript model export, OpenPilot compilation, and PyTorch backend integration.

---

Sources:  
[examples/llama3.py:70-143](), [extra/models/llama.py:10-150](), [examples/gpt2.py:70-158](), [extra/models/bert.py:13-62](),  
[extra/models/unet.py:141-160](), [extra/models/clip.py:140-180](), [extra/models/convnext.py:19-33](),  
[extra/models/retinanet.py:38-54](), [extra/models/mask_rcnn.py:116-200](), [examples/mlperf/initializers.py:10-51](),  
[examples/mlperf/model_spec.py:13-59](), [tinygrad/nn/onnx.py:121-165](), [examples/openpilot/compile3.py:46-79]()

---

# Page: Large Language Models

# Large Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gpt2.py](examples/gpt2.py)
- [examples/llama.py](examples/llama.py)
- [examples/llama3.py](examples/llama3.py)
- [examples/mlperf/models/gpt_oss.py](examples/mlperf/models/gpt_oss.py)
- [examples/qwq.py](examples/qwq.py)
- [extra/gemm/moe_routing.py](extra/gemm/moe_routing.py)
- [extra/gptoss_kernels/router_topk/__init__.py](extra/gptoss_kernels/router_topk/__init__.py)
- [extra/gptoss_kernels/router_topk/backward.cpp](extra/gptoss_kernels/router_topk/backward.cpp)
- [extra/gptoss_kernels/router_topk/input_backward.cpp](extra/gptoss_kernels/router_topk/input_backward.cpp)
- [extra/gptoss_kernels/swiglu/__init__.py](extra/gptoss_kernels/swiglu/__init__.py)
- [extra/models/llama.py](extra/models/llama.py)
- [tinygrad/nn/state.py](tinygrad/nn/state.py)

</details>



This page provides an in-depth technical overview of Transformer-based large language models (LLMs) implemented in tinygrad. It covers key model architectures such as LLaMA, GPT-2, Mixtral, QwQ, and gpt-oss, focusing on implementation details, quantization support, tokenization, KV cache management, and inference execution. The page details example scripts (`examples/llama3.py`, `examples/gpt2.py`, `examples/qwq.py`, `examples/mlperf/models/gpt_oss.py`) and core model modules (`extra/models/llama.py`).

Sources: [extra/models/llama.py:1-135](), [examples/gpt2.py:16-70](), [examples/llama3.py:4-98](), [examples/qwq.py:1-20](), [examples/mlperf/models/gpt_oss.py:1-140]()

---

## 1. Model Implementations

tinygrad provides several primary Transformer implementations designed for various LLM architectures and inference targets:

| File | Class / Module | Primary Use |
|------|----------------|-------------|
| `extra/models/llama.py` | `Transformer`, `TransformerBlock`, `Attention`, `FeedForward` | Reference model core for LLaMA 1/2/3, Mixtral, CodeLlama, and QwQ, featuring rotary embeddings and quantized layers. |
| `examples/gpt2.py` | `Transformer`, `TransformerBlock`, `Attention` | GPT-2 specific implementation utilizing learned positional embeddings and standard causal masking. |
| `examples/qwq.py` | `load_model()` | QwQ-32B inference integration utilizing Huggingface tokenizer and the core `Transformer` architecture with attention biases. |
| `examples/mlperf/models/gpt_oss.py` | `GPTOSS` | GPT-OSS Mixture-of-Experts (MoE) implementation featuring MXFP8 quantization and custom assembly/HIP kernels. |

Sources: [extra/models/llama.py:36-135](), [examples/gpt2.py:16-70](), [examples/qwq.py:32-51](), [examples/mlperf/models/gpt_oss.py:135-140]()

---

## 2. Core Transformer Architecture

The LLaMA, QwQ, and GPT-2 models follow a modular Transformer architecture composed of token/position embeddings, multi-head self-attention layers with Rotary Positional Embeddings (RoPE) or learned position embeddings, SwiGLU or standard FFN feed-forward networks, RMSNorm/LayerNorm normalization, and output linear projections.

### Class Diagram: Transformer Architecture

```mermaid
classDiagram
-    class Transformer {
        +layers: list~TransformerBlock~
        +tok_embeddings: Embedding
        +output: Linear
        +__call__(tokens, start_pos)
    }
    class TransformerBlock {
        +attention: Attention
        +feed_forward: FeedForward
        +attn_norm: RMSNorm
        +ffn_norm: RMSNorm
        +__call__(x, start_pos, freqs_cis, mask)
    }
    class Attention {
        +wq, wk, wv, wo: Linear
        +cache_kv: Tensor
        +__call__(x, start_pos, freqs_cis, mask)
    }
    class FeedForward {
        +w1, w2, w3: Linear
        +__call__(x)
    }
    Transformer --> TransformerBlock : "contains"
    TransformerBlock --> Attention : "contains"
    TransformerBlock --> FeedForward : "contains"
```

- `Transformer` in [extra/models/llama.py]() contains a sequence of `TransformerBlock` instances.
- `Attention` supports multi-query/group-query attention (MQA/GQA via `n_kv_heads`) and KV caching [extra/models/llama.py:36-41]().
- `FeedForward` implements Gated Linear Unit (GLU) variants with SwiGLU activation [extra/models/llama.py:121-130]().

Sources: [extra/models/llama.py:36-135](), [examples/gpt2.py:16-60]()

---

## 3. Quantization Support

tinygrad implements multiple quantization schemes to minimize memory footprint and accelerate inference bandwidth:

| Format | Class / Functions | Description |
|------|-------------------|-------------|
| **Int8** | `Int8Linear`, `Int8Embedding` (`examples/llama3.py`) | Per-row int8 weight quantization with float16 scale factors; supports quantized linear and embedding layers. |
| **NF4** | `NF4Linear` (`examples/llama3.py`) | 4-bit NormalFloat quantization using a 16-valued float16 codebook and block-wise scaling. |
| **MXFP8** | `matmul_mx`, `quant_dequant_mx` (`examples/mlperf/models/gpt_oss.py`) | Microscaling formats (MXFP8) with 1x32 block scaling, supporting assembly-accelerated GEMM kernels (`asm_gemm`). |
| **GGUF** | `gguf_load()` (`tinygrad/llm/gguf.py`, `examples/llama3.py`) | Loader for GGUF-quantized weights (Q4_K, Q6_K, etc.) mapped directly via disk tensors. |

### Data Flow: Natural Language to Quantized Execution Pipeline

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        P["Prompt String"]
        T["Token IDs"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TK["Tokenizer / TikToken (examples/llama3.py)"]
        LLM["Transformer (extra/models/llama.py)"]
        I8["Int8Linear (examples/llama3.py)"]
        NF4["NF4Linear (examples/llama3.py)"]
        MX["matmul_mx (examples/mlperf/models/gpt_oss.py)"]
        GGUF["gguf_load (tinygrad/llm/gguf.py)"]
    end

    P -- "encode()" --> TK
    TK -- "tokens" --> LLM
    LLM -- "load weights" --> GGUF
    LLM -- "quantize()" --> I8
    LLM -- "quantize()" --> NF4
    LLM -- "quantize()" --> MX
```

- `Int8Linear.quantize()` scales weight matrices row-wise by their maximum absolute value divided by 127.0 [examples/llama3.py:81-90]().
- `NF4Linear` unpacks 4-bit nibbles from `uint8` storage, maps them through a precomputed 16-element float16 codebook `_CODE`, and applies block scaling [examples/llama3.py:110-128]().
- `matmul_mx` handles MXFP8 quantized matrix multiplications, dispatching to CDNA assembly kernels (`asm_gemm`) when available [examples/mlperf/models/gpt_oss.py:64-109]().

Sources: [examples/llama3.py:71-139](), [examples/mlperf/models/gpt_oss.py:26-110]()

---

## 4. Attention and KV Cache Management

### Rotary Positional Embeddings (RoPE)
- `precompute_freqs_cis()` computes complex exponential frequency tensors for rotary embeddings [extra/models/llama.py:7-10]().
- `apply_rotary_emb()` reshapes query and key tensors into 2D complex pairs and applies `complex_mult()` to rotate them according to their position [extra/models/llama.py:14-28]().

### KV Cache Integration
- During autoregressive decoding, `Attention` maintains a preallocated `cache_kv` tensor of shape `(2, batch_size, max_context, n_kv_heads, head_dim)` [extra/models/llama.py:80-87]().
- New key and value states are assigned into the cache at index slice `start_pos:start_pos+seqlen` [extra/models/llama.py:88-90]().
- Grouped-query attention (GQA) uses `repeat_kv()` to expand key/value heads to match query head counts before calling `scaled_dot_product_attention()` [extra/models/llama.py:30-35](), [extra/models/llama.py:99-104]().

### Data Flow: KV Cache & Attention Execution

```mermaid
sequenceDiagram
    participant Input as "Tensor / UOp Input"
    participant Emb as "Token Embedding"
    participant Attn as "Attention (extra/models/llama.py)"
    participant Cache as "cache_kv Tensor"
    participant Output as "Layer Output"

    Input->>Emb: "Lookup Token IDs"
    Emb->>Attn: "Hidden States x"
    Attn->>Cache: "Slice & Read past Keys/Values"
    Attn->>Cache: "Assign new Keys/Values at start_pos"
    Attn->>Output: "Scaled Dot Product Attention & wo Projection"
```

Sources: [extra/models/llama.py:7-119](), [examples/gpt2.py:16-41]()

---

## 5. Tokenization and Inference Execution

### Tokenizers and Wrappers
- LLaMA 3 utilizes `Tokenizer` backed by `tiktoken` with specialized prompt header/footer tokens (`<|begin_of_text|>`, `<|start_header_id|>`, `<|eot_id|>`) [examples/llama3.py:11-45]().
- QwQ and GPT-2 utilize `transformers.AutoTokenizer` and `tiktoken.get_encoding("gpt2")` respectively [examples/gpt2.py:121](), [examples/qwq.py:5,68]().

### JIT Compilation and Generation
- The forward passes in `examples/gpt2.py` and `examples/llama3.py` use `TinyJit` to capture execution graphs for single-token decoding [examples/gpt2.py:70]().
- `start_pos` is passed as a symbolic `Variable`, allowing compiled kernels to process incremental steps without recompilation [examples/gpt2.py:72,81]().

Sources: [examples/llama3.py:11-45](), [examples/gpt2.py:70-108](), [examples/qwq.py:54-99]()

---

## 6. Summary and Index of Key Classes and Functions

| Name | Role | Location (file:startLine-endLine) |
|------|------|-----------------------------------|
| `Transformer` | LLaMA/Reference Transformer core model | [extra/models/llama.py:132-143]() |
| `Attention` | Multi-head self-attention with RoPE & GQA | [extra/models/llama.py:36-55]() |
| `FeedForward` | SwiGLU gated FFN block | [extra/models/llama.py:121-130]() |
| `Int8Linear` | Int8 quantized linear layer | [examples/llama3.py:71-78]() |
| `NF4Linear` | 4-bit NormalFloat quantized linear layer | [examples/llama3.py:110-128]() |
| `matmul_mx` | MXFP8 matrix multiplication helper | [examples/mlperf/models/gpt_oss.py:64-109]() |
| `gguf_load` | GGUF weight format parser | [tinygrad/llm/gguf.py:1-50]() |
| `Tokenizer` | LLaMA 3 tiktoken wrapper | [examples/llama3.py:11-45]() |

Sources: [extra/models/llama.py:36-143](), [examples/llama3.py:11-128](), [examples/mlperf/models/gpt_oss.py:64-109]()

---

# Page: Vision and Diffusion Models

# Vision and Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio_helpers.py](examples/audio_helpers.py)
- [examples/hlb_cifar10.py](examples/hlb_cifar10.py)
- [examples/mixtral.py](examples/mixtral.py)
- [examples/mlperf/initializers.py](examples/mlperf/initializers.py)
- [examples/mlperf/model_spec.py](examples/mlperf/model_spec.py)
- [examples/sdv2.py](examples/sdv2.py)
- [examples/sdxl.py](examples/sdxl.py)
- [examples/stable_diffusion.py](examples/stable_diffusion.py)
- [examples/whisper.py](examples/whisper.py)
- [extra/bench_log.py](extra/bench_log.py)
- [extra/models/bert.py](extra/models/bert.py)
- [extra/models/clip.py](extra/models/clip.py)
- [extra/models/convnext.py](extra/models/convnext.py)
- [extra/models/efficientnet.py](extra/models/efficientnet.py)
- [extra/models/mask_rcnn.py](extra/models/mask_rcnn.py)
- [extra/models/retinanet.py](extra/models/retinanet.py)
- [extra/models/unet.py](extra/models/unet.py)
- [extra/training.py](extra/training.py)
- [test/external/external_test_example.py](test/external/external_test_example.py)
- [test/external/mlperf_stable_diffusion/external_test_models.py](test/external/mlperf_stable_diffusion/external_test_models.py)
- [test/models/test_whisper.py](test/models/test_whisper.py)
- [test/testextra/test_bench_log.py](test/testextra/test_bench_log.py)
- [tinygrad/nn/datasets.py](tinygrad/nn/datasets.py)

</details>



This page documents the implementation details of vision, diffusion, and audio models in tinygrad, covering image classification architectures (`ResNet`, `RetinaNet`, `EfficientNet`), object detection and segmentation (`Mask R-CNN`, `RetinaNet`), text-to-image synthesis pipelines (`Stable Diffusion`, `SDXL`), audio speech-to-text with `Whisper`, and multi-purpose representations like `CLIP`.

---

## Overview

### Computer Vision, Detection, and Audio Models

| Model           | Key Classes/Functions              | File Reference                           | Purpose/Description                                         |
|-----------------|----------------------------------|----------------------------------------|-------------------------------------------------------------|
| ResNet          | `SpeedyResNet`, `ConvGroup`      | [examples/hlb_cifar10.py:97-115]()    | Lightweight ResNet variant trained on CIFAR-10 dataset.     |
| RetinaNet       | `FrozenBatchNorm2dRetinaNet`, `Conv2dNormalRetinaNet` | [examples/mlperf/initializers.py:76-108]() | RetinaNet backbone and detector layers with frozen batchnorm. |
| UNet3D          | `UNet3D` (model definition)       | [extra/models/unet3d.py]()             | 3D segmentation model for volumetric data (e.g., medical).  |
| Mask R-CNN      | `BoxList`, detection utilities    | [extra/models/mask_rcnn.py]()          | Instance segmentation with bounding box and mask prediction.|
| CLIP            | `Closed.ClipTextTransformer`, `FrozenOpenClipEmbedder` | [extra/models/clip.py]()               | Multimodal text-image embedding model for vision-language.  |
| EfficientNet    | EfficientNet architecture classes | [extra/models/efficientnet.py]()      | Scalable convolutional network for image classification.    |
| YOLOv8          | YOLOv8 detection layers           | [extra/models/yolov8.py]()             | Real-time object detection and segmentation architecture.   |
| Whisper         | `Whisper`, `AudioEncoder`, `TextDecoder` | [examples/whisper.py:120-126]()         | End-to-end audio transcription and translation model.       |

### Diffusion Models

| Model             | Key Classes/Functions                    | File Reference                     | Key Features / Notes                                      |
|-------------------|----------------------------------------|----------------------------------|----------------------------------------------------------|
| Stable Diffusion v1.4 | `StableDiffusion`, `UNetModel`, `AutoencoderKL` | [examples/stable_diffusion.py:162-238]() | Text-to-image diffusion, 512x512 output, CLIP embedder.  |
| Stable Diffusion v2.X | `StableDiffusion` (v2 configuration) | [examples/sdv2.py:24-34]()        | OpenCLIP encoder support, improved quality & features.  |
| Stable Diffusion XL  | `Conditioner`, `ConcatTimestepEmbedderND`, `DiffusionModel` | [examples/sdxl.py:26-159]()       | Multi-encoder conditioning, 1024x1024 generation.         |

Sources: [examples/hlb_cifar10.py:97-115](), [examples/stable_diffusion.py:162-238](), [examples/sdxl.py:26-159](), [examples/whisper.py:120-126](), [extra/models/clip.py](), [extra/models/unet.py]()

---

## Diffusion Models Architecture

Tinygrad implements diffusion models with a modular design centered around a `UNetModel` denoiser, conditioned by `CLIP` or `OpenCLIP` text embeddings, and decoding through a VAE `AutoencoderKL` autoencoder.

### Stable Diffusion Pipeline

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        prompt["User Prompt: 'a horse sized cat'"]
        tokenizer["extra.models.clip.Tokenizer.ClipTokenizer"]
        clip_encoder["extra.models.clip.Closed.ClipTextTransformer"]
        conditioner["Condition Embeddings (Tensor)"]
        
        prompt --> tokenizer
        tokenizer --> clip_encoder
        clip_encoder --> conditioner
    end
    
    subgraph "Diffusion_Noise_Space"
        noise["Random Gaussian Noise (Tensor)"]
        unet["extra.models.unet.UNetModel"]
        diffusion_sampler["examples.sdxl.DPMPP2MSampler"]
        
        noise --> diffusion_sampler
        conditioner --> unet
        diffusion_sampler <--> unet
    end
    
    subgraph "Image_Synthesis_Space"
        vae_decoder["examples.stable_diffusion.Decoder"]
        output_image["Generated Image (Tensor)"]
        
        diffusion_sampler --> vae_decoder
        vae_decoder --> output_image
    end
```
Sources: [examples/stable_diffusion.py:162-238](), [extra/models/clip.py:57-78](), [extra/models/unet.py:141-172](), [examples/sdxl.py:26-159]()

This pipeline converts user text prompts into token sequences via BPE, maps them to semantic embeddings using `Closed.ClipTextTransformer` [extra/models/clip.py:147-160]() or `FrozenOpenClipEmbedder`, and feeds them into `UNetModel` [extra/models/unet.py]() to iteratively denoise a latent tensor. The resulting latent representation is then decoded into pixel-space images via the VAE `Decoder` [examples/stable_diffusion.py:61-93]().

#### Code Entities
- **Tokenizer**: Converts raw strings to token IDs (`extra.models.clip.Tokenizer.ClipTokenizer`) [extra/models/clip.py:57-78]().
- **Text Encoder**: OpenAI's CLIP (`extra.models.clip.Closed.ClipTextTransformer`) or OpenCLIP (`FrozenOpenClipEmbedder`) [extra/models/clip.py](), [examples/stable_diffusion.py:174-175]().
- **UNetModel**: Core denoiser applying residual blocks, attention, and timestep embeddings (`extra.models.unet.UNetModel`) [extra/models/unet.py:10-59]().
- **VAE Autoencoder**: Encodes and decodes images between pixel and latent spaces (`examples.stable_diffusion.AutoencoderKL`) [examples/stable_diffusion.py:123-136]().

Sources: [examples/stable_diffusion.py:61-136](), [extra/models/clip.py:57-78](), [extra/models/unet.py:10-59]()

---

### UNet and Supporting Components

The UNet architecture relies on structural building blocks implemented across diffusion examples and model modules:
- `ResnetBlock` ([examples/stable_diffusion.py:39-50]()): Applies `GroupNorm`, `swish` activation, and 2D convolutions with shortcut connections.
- `AttnBlock` ([examples/stable_diffusion.py:20-37]()): Implements spatial self-attention using `Tensor.scaled_dot_product_attention`.
- `Mid` ([examples/stable_diffusion.py:52-59]()): Bottleneck block combining `ResnetBlock` and `AttnBlock`.
- Cross-attention layers ([extra/models/unet.py:43-59]()): Injects text conditioning into spatial features.

Sources: [examples/stable_diffusion.py:20-59](), [extra/models/unet.py:43-59]()

---

### Stable Diffusion XL (SDXL)

`SDXL` extends standard diffusion with multi-encoder conditioning and micro-conditioning:
- `Conditioner` ([examples/sdxl.py:65-101]()): Combines `FrozenClosedClipEmbedder` and `FrozenOpenClipEmbedder` outputs, concatenating text embeddings with size and crop metadata.
- `ConcatTimestepEmbedderND` ([examples/sdxl.py:52-61]()): Converts batched numerical condition tensors (e.g., original size, crop coordinates) into sinusoidal embeddings.
- Configurable base and refiner architectures defined in `configs` [examples/sdxl.py:26-39]().

Sources: [examples/sdxl.py:26-101](), [extra/models/unet.py:10-15]()

---

## Computer Vision Models: ResNet, RetinaNet, Mask R-CNN, EfficientNet, YOLOv8

### SpeedyResNet for CIFAR-10
- `SpeedyResNet` ([examples/hlb_cifar10.py:97-115]()): Implements a high-performance ResNet variant customized for CIFAR-10 classification.
- Pipeline features an initial whitening convolution, sequential `ConvGroup` blocks (each containing dual `Conv2d` layers and batch normalization), max pooling, and a linear head.
- `UnsyncedBatchNorm` ([examples/hlb_cifar10.py:25-66]()) manages device-unlinked normalization statistics across distributed training accelerators.

### RetinaNet and MLPerf Initializers
- `FrozenBatchNorm2dRetinaNet` ([examples/mlperf/initializers.py:76-92]()): Fixes running statistics for feature extraction backbones.
- `Conv2dNormalRetinaNet` ([examples/mlperf/initializers.py:94-108]()): Initializes convolutional weights with normal distributions and classification bias priors.

### Mask R-CNN and Object Detection
- `BoxList` ([extra/models/mask_rcnn.py:116-200]()): Manages bounding box transformations, coordinate clamping, and filtering.
- Tensor gather utilities, ROI pooling operations, and non-max suppression support instance segmentation pipelines.

### EfficientNet and YOLOv8
- `EfficientNet` ([extra/models/efficientnet.py]()): Provides scalable mobile-optimized convolutional networks utilizing inverted residuals and compound scaling.
- `YOLOv8` ([extra/models/yolov8.py]()): Implements anchor-free real-time object detection with C2f feature extraction blocks and decoupled detection heads.

Sources: [examples/hlb_cifar10.py:25-115](), [examples/mlperf/initializers.py:76-108](), [extra/models/mask_rcnn.py:116-200](), [extra/models/efficientnet.py](), [extra/models/yolov8.py]()

---

## CLIP (Contrastive Language-Image Pretraining)

- `extra/models/clip.py` implements the `Tokenizer.ClipTokenizer` [extra/models/clip.py:57-78](), text transformer encoder (`Closed.ClipTextTransformer`), and embedding models.
- Supports byte-pair encoding (BPE) tokenization, causal attention masks, quick GELU activations, and multi-layer transformer blocks.
- Used extensively to generate text embeddings for Stable Diffusion and SDXL conditioning.

Sources: [extra/models/clip.py:19-180]()

---

## Whisper: Speech-to-Text Model

`Whisper` is an encoder-decoder Transformer designed for robust automatic speech recognition and translation.

### Model Components
- `AudioEncoder` ([examples/whisper.py:77-93]()): Processes log-mel spectrograms through 1D convolutions, positional embeddings, and multiple `ResidualAttentionBlock` layers.
- `TextDecoder` ([examples/whisper.py:95-119]()): Autoregressively generates transcript tokens using token embeddings, causal masks, and cross-attention over encoder states.
- `MultiHeadAttention` ([examples/whisper.py:14-57]()): Implements KV caching (`cache_k`, `cache_v`) for efficient sequential token decoding.

### Data Processing Flow

```mermaid
graph TD
    subgraph "Input_Audio_Preprocessing"
        waveform["Raw Audio Waveform (16kHz)"]
        mel_spec["Audio Mel Filterbank (80-mel)"]
        mel_function["examples.audio_helpers.mel"]
        
        waveform --> mel_function
        mel_function --> mel_spec
    end
    
    subgraph "Whisper_Model"
        audio_enc["examples.whisper.AudioEncoder"]
        text_dec["examples.whisper.TextDecoder"]
        kv_cache["MultiHeadAttention.cache_k / cache_v"]
        tokens["Predicted Text Tokens"]
        
        mel_spec --> audio_enc
        audio_enc --> text_dec
        text_dec <--> kv_cache
        text_dec --> tokens
    end
```
Sources: [examples/whisper.py:14-126](), [examples/audio_helpers.py]()

---

## Model Summary Reference

| Model or Component        | Primary Class/Function                     | Role in Pipeline                                | Source File Reference              |
|--------------------------|-------------------------------------------|------------------------------------------------|----------------------------------|
| SpeedyResNet             | `SpeedyResNet`, `ConvGroup`                | CIFAR-10 image classification                  | [examples/hlb_cifar10.py:97-115]() |
| RetinaNet                | `FrozenBatchNorm2dRetinaNet`, `Conv2dNormalRetinaNet` | Object detection backbone layers         | [examples/mlperf/initializers.py:76-108]() |
| Mask R-CNN               | `BoxList`, detection utilities             | Instance segmentation bounding boxes           | [extra/models/mask_rcnn.py:116-200]() |
| EfficientNet             | `EfficientNet` classes                     | Scalable image classification backbone         | [extra/models/efficientnet.py]() |
| YOLOv8                   | YOLOv8 modules                             | Real-time object detection                     | [extra/models/yolov8.py]() |
| UNet (Diffusion)         | `UNetModel`, `ResnetBlock`, `Mid`, `AttnBlock` | Denoising latent representations               | [examples/stable_diffusion.py]() |
| AutoencoderKL (VAE)      | `Encoder`, `Decoder`                       | Latent-to-pixel space transformation           | [examples/stable_diffusion.py:95-136]() |
| CLIP Text Encoder        | `ClipTextTransformer`, `FrozenOpenClipEmbedder` | Text embedding conditioning                    | [extra/models/clip.py]() |
| Stable Diffusion         | `StableDiffusion`                          | End-to-end text-to-image pipeline              | [examples/stable_diffusion.py:162-238]() |
| SDXL Conditioner         | `Conditioner`, `ConcatTimestepEmbedderND` | Multi-encoder enriched conditioning            | [examples/sdxl.py:52-101]() |
| Whisper                  | `Whisper`, `AudioEncoder`, `TextDecoder` | Speech recognition encoder-decoder             | [examples/whisper.py:14-126]() |

Sources: [examples/hlb_cifar10.py](), [examples/stable_diffusion.py](), [examples/sdxl.py](), [extra/models/clip.py](), [extra/models/unet.py](), [examples/whisper.py]()

---

## References and Sources

- CIFAR-10 ResNet: [examples/hlb_cifar10.py:25-115]()
- Stable Diffusion v1.4: [examples/stable_diffusion.py:20-136](), [examples/stable_diffusion.py:162-238]()
- SDXL: [examples/sdxl.py:26-159]()
- UNet Model Core: [extra/models/unet.py:10-59]()
- CLIP: [extra/models/clip.py:19-180]()
- Whisper Speech Model: [examples/whisper.py:14-126]()
- RetinaNet and MLPerf Initializers: [examples/mlperf/initializers.py:18-108]()
- Mask R-CNN Utilities: [extra/models/mask_rcnn.py:116-200]()
- EfficientNet: [extra/models/efficientnet.py]()
- YOLOv8: [extra/models/yolov8.py]()

---

# Page: MLPerf Benchmarks

# MLPerf Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark_search.yml](.github/workflows/benchmark_search.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/mlperf.yml](.github/workflows/mlperf.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/szdiff.yml](.github/workflows/szdiff.yml)
- [examples/mlperf/model_train.py](examples/mlperf/model_train.py)
- [examples/mlperf/models/flat_llama.py](examples/mlperf/models/flat_llama.py)
- [examples/mlperf/optim.py](examples/mlperf/optim.py)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_1xMI300X/dev_beam.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_1xMI300X/dev_beam.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI300X/dev_beam.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI300X/dev_beam.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI300X/dev_run.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI300X/dev_run.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI300X/run_and_time.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI300X/run_and_time.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/README.md](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/README.md)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/dev_beam.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/dev_beam.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/dev_run.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/dev_run.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/run_and_time.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_green/run_and_time.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/README.md](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/README.md)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/dev_beam.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/dev_beam.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/dev_run.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/dev_run.sh)
- [examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/run_and_time.sh](examples/mlperf/training_submission_v5.0/tinycorp/benchmarks/bert/implementations/tinybox_red/run_and_time.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_405b/implementations/tinybox_8xMI350X/dev_beam.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_405b/implementations/tinybox_8xMI350X/dev_beam.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_405b/implementations/tinybox_8xMI350X/dev_run.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_405b/implementations/tinybox_8xMI350X/dev_run.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam_mp.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam_mp.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_run.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_run.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_run_mp.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_run_mp.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/profile.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/profile.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/run_and_time.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/run_and_time.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/startup_walltime.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/startup_walltime.sh)
- [examples/mlperf/training_submission_v6.1/tinycorp/benchmarks/llama31_8b/implementations/tinybox_2x8xMI350X/dev_beam.sh](examples/mlperf/training_submission_v6.1/tinycorp/benchmarks/llama31_8b/implementations/tinybox_2x8xMI350X/dev_beam.sh)
- [examples/mlperf/training_submission_v6.1/tinycorp/benchmarks/llama31_8b/implementations/tinybox_2x8xMI350X/dev_run.sh](examples/mlperf/training_submission_v6.1/tinycorp/benchmarks/llama31_8b/implementations/tinybox_2x8xMI350X/dev_run.sh)
- [examples/mlperf/training_submission_v6.1/tinycorp/benchmarks/llama31_8b/implementations/tinybox_2x8xMI350X/setup.sh](examples/mlperf/training_submission_v6.1/tinycorp/benchmarks/llama31_8b/implementations/tinybox_2x8xMI350X/setup.sh)
- [extra/gemm/cdna_asm_gemm.py](extra/gemm/cdna_asm_gemm.py)
- [extra/gptoss_kernels/grad_norm/__init__.py](extra/gptoss_kernels/grad_norm/__init__.py)
- [extra/gptoss_kernels/grad_norm/sum_squares.cpp](extra/gptoss_kernels/grad_norm/sum_squares.cpp)

</details>



This page documents tinygrad's MLPerf benchmark implementations, performance testing infrastructure, and training submissions from versions v4.x through v6.x. MLPerf is a widely recognized industry-standard AI benchmark suite, and tinygrad offers reference implementations for MLPerf training and inference tasks. These include workloads like image classification using ResNet50, large language model (LLM) training with flat LLaMA, and optimizations via `optim.py`. The benchmarks target **tinybox** hardware configurations, providing performance validation on AMD MI300/MI350 GPUs and other supported devices.

## Overview

Tinygrad’s MLPerf benchmarks cover training and inference for several major MLPerf workloads:

| Benchmark       | Task                  | Model / Components                | Core Implementation                                  |
|-----------------|-----------------------|---------------------------------|-----------------------------------------------------|
| **ResNet50**    | Image Classification  | ResNet-50 v1.5                  | `train_resnet()` in [examples/mlperf/model_train.py:16-114]() |
| **LLaMA 3.1**   | Large Language Models  | Flat Transformer variant of LLaMA 3.1 | `FlatTransformer` in [examples/mlperf/models/flat_llama.py:54-145]() |
| **Optimization**| Gradient Optimization | LARS, AdamW, GradAccClipAdamW  | Custom optimizers in [examples/mlperf/optim.py:39-118]() |
| **Training Control** | Training Loops and MLPerf Logging | Controls distributed training on tinybox hardware | Main orchestration in [examples/mlperf/model_train.py:1-136]() and benchmark scripts in submission paths |

The MLPerf training pipeline utilizes shared memory, multiprocessing data loaders, and Beam search JIT compilation techniques optimized for AMD CDNA architectures and others, with environment-configured precision and kernel fusion options.

Sources: [examples/mlperf/model_train.py:1-114](), [examples/mlperf/models/flat_llama.py:1-145](), [examples/mlperf/optim.py:1-118]()

## MLPerf Training Pipeline

### Core Training Function: `train_resnet()`

The ResNet50 MLPerf training benchmark is primarily implemented in `train_resnet()` in `examples/mlperf/model_train.py`. This function includes:

- **Model construction and initialization** with custom initializers such as `Conv2dHeNormal` and Xavier/He-style linear initializers [examples/mlperf/model_train.py:16-65]().
- **Distributed setup** via multi-GPU sharding of weights using `x.realize().shard_(GPUS)` [examples/mlperf/model_train.py:67-73]() to split across GPUs.
- **Hyperparameters and optimizer setup**, including batch size, learning rate, and optimizer types like LARS for main parameters and SGD for skip-lists [examples/mlperf/model_train.py:75-105]().
- **Learning rate scheduler** integration with `PolynomialDecayWithWarmup` from `extra.lr_scheduler` for smooth training ramp-up and decay [examples/mlperf/model_train.py:106-114]().
- **MLPerf logging** integration using the `mllog` package, conditionally enabled by environment variables, to record standardized benchmark events [examples/mlperf/model_train.py:30-51]().

Sources: [examples/mlperf/model_train.py:16-114]()

### Training Execution Flow (Code-Entity Bridge)

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language System Space"]
        ResNetTrain["ResNet Training Orchestrator"]
        ModelSetup["Model Weight Distribution"]
        DataLoader["Multiprocessing Data Loading"]
        OptimizerStep["Gradient Clipping & Optimization"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        FnTrain["train_resnet() <br/> examples/mlperf/model_train.py"]
        FnShard["x.realize().shard_(GPUS) <br/> examples/mlperf/model_train.py:70"]
        FnLoader["batch_load_resnet() <br/> examples/mlperf/dataloader.py"]
        FnOpt["GradAccClipAdamW / LARS <br/> examples/mlperf/optim.py:39"]
    end

    ResNetTrain --> FnTrain
    ModelSetup --> FnShard
    DataLoader --> FnLoader
    OptimizerStep --> FnOpt

    FnTrain --> FnShard
    FnShard --> FnLoader
    FnLoader --> FnOpt
```
Sources: [examples/mlperf/model_train.py:16-114](), [examples/mlperf/optim.py:39-118]()

---

### Distributed Data Loading

To maintain performance, the training pipeline uses multiprocessing with shared memory for input data delivery.

- **Shared Memory Buffers:** Input tensors are stored in `/dev/shm/` enabling zero-copy access by loader and trainer processes, avoiding disk or network bottlenecks.
- **Loader Processes:** `loader_process` (in `examples/mlperf/dataloader.py`) reads from datasets, applies preprocessing (e.g., data augmentation, cropping), and writes batches into shared memory.
- **Interleaved Dataset Iterators:** Datasets are interleaved to manage multiple input queues ensuring high throughput.
- **Queues for IPC:** `multiprocessing.Queue` is used to coordinate between the main training process and worker loaders, passing batch indices and status.

Sources: [examples/mlperf/dataloader.py:39-69](), [examples/mlperf/dataloader.py:120-131]()

## Optimizations and Custom Kernels

### Specialized Matrix Multiplication: MXFP4 and MXFP8

Tinygrad leverages custom kernels and quantization schemes for matrix multiplications on AMD CDNA architecture GPUs:

- **ASM GEMM**: Assembly-optimized GEMM kernels for float16, bfloat16, and FP8 data types interfaced via `asm_gemm` and `can_use_asm_gemm` functions [extra/gemm/cdna_asm_gemm.py:28-35, 118-124]().
- **MXFP8 Quantization**: OCP Microscaling FP8 block quantization formats that reduce memory traffic and improve TFLOPS efficiency, implemented in `quantize_mxfp8()` [extra/gemm/cdna_asm_gemm.py:83-94]().
- **MXFP4 GEMM**: Block-scaled GEMM kernels (`custom_mxfp4_gemm`) with configurable tiling patterns selected dynamically based on tensor shapes [extra/gemm/cdna_asm_gemm.py:42-63]().
- **Fusion with Attention Kernels**: Integration with fused rotary embeddings and flash attention kernels enhances throughput for LLaMA 3.1 training [examples/mlperf/models/flat_llama.py:96-120]().

### Quantized Matmul Flow (Code-Entity Bridge)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        InputTensor["Input Tensor (BF16)"]
        Quantization["Microscaling Quantization"]
        AssemblyGEMM["Assembly GEMM Execution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TensorVar["Tensor (BF16) <br/> tinygrad/tensor.py"]
        QFn["quantize_mxfp8() / quantize_mxfp4() <br/> extra/gemm/cdna_asm_gemm.py:83"]
        AsmFn["asm_gemm() <br/> extra/gemm/cdna_asm_gemm.py:28"]
        CustomKernel["custom_hk_mxfp8_gemm() <br/> extra/gemm/cdna_asm_gemm.py:17"]
    end

    InputTensor --> TensorVar
    Quantization --> QFn
    AssemblyGEMM --> AsmFn

    TensorVar --> QFn
    QFn --> AsmFn
    AsmFn --> CustomKernel
```

Sources: [extra/gemm/cdna_asm_gemm.py:17-94](), [examples/mlperf/models/flat_llama.py:25-52]()

### Gradient Optimizers

The optimizer implementations support advanced features suitable for MLPerf training:

- **`GradAccClipAdamW`** supports gradient accumulation steps, gradient clipping with fast norm computation, zero optimization for sharded weights, stochastic rounding for BF16 precision, and FP32 master weights [examples/mlperf/optim.py:39-118]().
- **Optimizer Grouping** via `GradAccClipAdamWGroup` allows combining different optimizer strategies for parameter subsets [examples/mlperf/optim.py:119-137]().
- **Fused step scheduling** and realization to optimize backward and optimizer kernel executions [examples/mlperf/optim.py:62-70]().

Sources: [extra/gemm/cdna_asm_gemm.py:10-124](), [examples/mlperf/models/flat_llama.py:20-144](), [examples/mlperf/optim.py:39-137]()

## LLaMA 3.1 Flat Transformer Implementation

Tinygrad’s LLaMA 3.1 supports efficient transformer training on tinybox hardware with AMD GPUs using the `FlatTransformer` class in `examples/mlperf/models/flat_llama.py`. Highlights:

- **Layered design** with attention and feed-forward layers fused where possible [examples/mlperf/models/flat_llama.py:54-89]().
- **Rotary embeddings** applied with fused kernels to speed up computation [examples/mlperf/models/flat_llama.py:102-106]().
- **Conditionally compiled kernels** for fused SWIGLU activation and MXFP4/8 quantized matmuls [examples/mlperf/models/flat_llama.py:43-52]().
- **Parameter tensor shapes** and sharding are tuned for distributed GPU training [examples/mlperf/models/flat_llama.py:54-95]().
  
Sources: [examples/mlperf/models/flat_llama.py:54-145]()

## MLPerf Submission Infrastructure

Training and evaluation benchmark runs are automated using submission folders such as `training_submission_v6.0` with device configurations tuned for **tinybox** hardware.

### Shell Scripts Configuration

Environment variable-driven shell scripts configure runtime and compilation parameters for training:

```bash
#!/usr/bin/env bash

export PYTHONPATH="."
export DEV=${DEV:-AMD}
export DEBUG=${DEBUG:-2}
export HK_FLASH_ATTENTION=${HK_FLASH_ATTENTION:-1}
export ASM_GEMM=${ASM_GEMM:-1}
export MXFP4=${MXFP4:-1}
export MASTER_WEIGHTS=${MASTER_WEIGHTS:-1}
export DEFAULT_FLOAT="bfloat16"
export OPTIM_DTYPE="float32"
export BS=${BS:-16}
export GRADIENT_ACC_STEPS=${GRADIENT_ACC_STEPS:-2}

python3 examples/mlperf/model_train.py
```

This script sets precision modes, assembly GEMM enable flags, batching sizes, and device environment variables before launching the main training.

Sources: [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam.sh:1-51]()

### Continuous Integration and Benchmarking

- **GitHub workflows** (e.g., `.github/workflows/mlperf.yml`) enable scheduled and manual runs on tinybox to validate training throughput and stability [\.github/workflows/mlperf.yml:1-30]().
- Regular profiling runs collect kernel execution data for performance tuning using environment variables and debug flags [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam.sh:1-51]().

Sources: [\.github/workflows/mlperf.yml:1-30](), [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam.sh:1-51]()

## Evaluation and Performance Targets

MLPerf specifies target metrics for validation of model convergence and performance:

| Model    | Metric          | Target Value           | Evaluation Function                       |
|----------|-----------------|-----------------------|------------------------------------------|
| ResNet50 | Top-1 Accuracy  | ≥ 75.9%               | `eval_resnet()` in model evaluation suite |
| LLaMA    | Perplexity / Loss| Target perplexities by step count | Via LLaMA evaluation scripts in submission folders |
| RetinaNet| mAP             | ≥ 0.34                | Evaluation modules in model evaluation suite |

The evaluation pipeline uses shared memory datasets and TinyJit-compiled model runners for fast inference and metric computation.

Sources: [examples/mlperf/model_train.py:16-114]()

## Checkpointing and Training State Persistence

Robust checkpointing is implemented to enable safe resumption and state sharing:

- **`get_training_state`** aggregates model weights, optimizer parameters, and scheduler state into a dictionary with deduplication logic to handle shared weights [examples/mlperf/helpers.py:17-21]().
- **`load_training_state`** reconstructs the training environment, properly mapping duplicate weight entries [examples/mlperf/helpers.py:22-35]().

Sources: [examples/mlperf/helpers.py:17-35]()

---

# Glossary for MLPerf Benchmarks

| Term               | Description                                              |
|--------------------|----------------------------------------------------------|
| **TinyBox**        | Target device configuration used for MLPerf submissions  |
| **Beam**           | JIT compiler optimization parameter for kernel fusion   |
| **MXFP4/MXFP8**    | Microscaling FP4 and FP8 quantization formats            |
| **ASM_GEMM**       | Assembly language optimized GEMM kernels                  |
| **Master Weights** | FP32 copies of parameters used for stable optimization   |
| **GradAcc**        | Gradient accumulation steps to support large batch sizes |
| **HK_FLASH_ATTENTION** | Custom flash attention kernel for LLaMA              |
| **Shard**          | Partitioning tensors across multiple devices              |

---

# References

- `examples/mlperf/model_train.py:1-2078` (Main MLPerf training implementation, ResNet50 example)
- `examples/mlperf/models/flat_llama.py:1-299` (Flat LLaMA model and fused kernel integration)
- `examples/mlperf/optim.py:1-139` (Custom MLPerf compatible optimizers)
- `extra/gemm/cdna_asm_gemm.py:1-376` (Assembly GEMM and microscaling quantization)
- `examples/mlperf/dataloader.py:1-185` (Data loading and multiprocessing support)
- `examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/llama31_8b/implementations/tinybox_8xMI350X/dev_beam.sh:1-51` (Submission environment setup)
- `.github/workflows/mlperf.yml:1-30` (CI pipeline for MLPerf training runs)
- `examples/mlperf/helpers.py:1-35` (Training state helper functions)

---

# Page: ONNX, Export, and Framework Interop

# ONNX, Export, and Framework Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark_onnx.py](examples/benchmark_onnx.py)
- [examples/compile_tensorflow.py](examples/compile_tensorflow.py)
- [examples/openpilot/check_image_reads.py](examples/openpilot/check_image_reads.py)
- [examples/openpilot/compile_onnx.py](examples/openpilot/compile_onnx.py)
- [examples/openpilot/compile_warp.py](examples/openpilot/compile_warp.py)
- [examples/openpilot/helpers.py](examples/openpilot/helpers.py)
- [examples/openpilot/load_pickle.py](examples/openpilot/load_pickle.py)
- [examples/other_mnist/beautiful_mnist_torch.py](examples/other_mnist/beautiful_mnist_torch.py)
- [examples/test_onnx_imagenet.py](examples/test_onnx_imagenet.py)
- [examples/tinychat/tinychat-browser/README.md](examples/tinychat/tinychat-browser/README.md)
- [examples/tinychat/tinychat-browser/compile.py](examples/tinychat/tinychat-browser/compile.py)
- [examples/tinychat/tinychat-browser/compile_wasm.sh](examples/tinychat/tinychat-browser/compile_wasm.sh)
- [examples/webgpu/efficientnet/index.html](examples/webgpu/efficientnet/index.html)
- [examples/webgpu/stable_diffusion/compile.py](examples/webgpu/stable_diffusion/compile.py)
- [examples/webgpu/stable_diffusion/index.html](examples/webgpu/stable_diffusion/index.html)
- [examples/webgpu/yolov8/compile.py](examples/webgpu/yolov8/compile.py)
- [examples/webgpu/yolov8/index.html](examples/webgpu/yolov8/index.html)
- [examples/yolov8-onnx.py](examples/yolov8-onnx.py)
- [examples/yolov8.py](examples/yolov8.py)
- [extra/export_model.py](extra/export_model.py)
- [extra/huggingface_onnx/run_models.py](extra/huggingface_onnx/run_models.py)
- [extra/onnx_helpers.py](extra/onnx_helpers.py)
- [extra/torch_backend/.gitignore](extra/torch_backend/.gitignore)
- [extra/torch_backend/backend.py](extra/torch_backend/backend.py)
- [extra/torch_backend/example.py](extra/torch_backend/example.py)
- [extra/torch_backend/test.py](extra/torch_backend/test.py)
- [extra/torch_backend/test_inplace.py](extra/torch_backend/test_inplace.py)
- [extra/torch_backend/test_kernel_fusion.py](extra/torch_backend/test_kernel_fusion.py)
- [extra/torch_backend/test_multigpu.py](extra/torch_backend/test_multigpu.py)
- [extra/torch_backend/torch_tests.py](extra/torch_backend/torch_tests.py)
- [extra/torch_backend/wrapped_tensor.cpp](extra/torch_backend/wrapped_tensor.cpp)
- [test/external/external_model_benchmark.py](test/external/external_model_benchmark.py)
- [test/external/external_test_compile.py](test/external/external_test_compile.py)
- [test/external/external_test_onnx_backend.py](test/external/external_test_onnx_backend.py)
- [test/external/external_test_onnx_ops.py](test/external/external_test_onnx_ops.py)
- [test/external/external_test_onnx_runner.py](test/external/external_test_onnx_runner.py)
- [test/external/external_test_yolov8.py](test/external/external_test_yolov8.py)
- [test/models/test_onnx.py](test/models/test_onnx.py)
- [test/runtime/test_ops.py](test/runtime/test_ops.py)
- [test/testextra/test_export_model.py](test/testextra/test_export_model.py)
- [test/web/test_webgpu.js](test/web/test_webgpu.js)
- [tinygrad/codegen/decomp/transcendental.py](tinygrad/codegen/decomp/transcendental.py)
- [tinygrad/mixin/movement.py](tinygrad/mixin/movement.py)
- [tinygrad/mixin/op.py](tinygrad/mixin/op.py)
- [tinygrad/nn/onnx.py](tinygrad/nn/onnx.py)

</details>



tinygrad provides extensive support for importing and exporting models via the ONNX (Open Neural Network Exchange) format, as well as specialized export paths for WebGPU, C, and integration with the PyTorch ecosystem. The system is designed to lower high-level model descriptions into optimized, device-specific execution graphs suitable for deployment or further compilation.

---

## ONNX Support

The primary interface for ONNX in tinygrad is the `OnnxRunner` class, which implements a native protobuf parser and maps ONNX nodes into tinygrad `Tensor` operations, enabling model import and execution without external dependencies.

### ONNX Import and Execution

- **Custom ONNX Protobuf Parsing**:  
  tinygrad implements a custom protobuf parser class `OnnxPBParser` that reads the `.onnx` file format directly from a `Tensor` or disk [tinygrad/nn/onnx.py:121-137](). The parser uses a buffered reader `PBBufferedReader` that supports protobuf varint decoding, length-delimited fields, and parsing of various data types [tinygrad/nn/onnx.py:73-90](). This native implementation ensures tight integration with tinygrad's lazy Tensor system.

- **Model Parsing and Representation**:  
  After parsing the raw protobuf data, the graph structure is decoded, including nodes, inputs, outputs, and initializers (weights) into native Python dataclasses representing ONNX values and nodes (`OnnxValue` and `OnnxNode`). Domain and opset information is tracked for compatibility [tinygrad/nn/onnx.py:57-71](), [tinygrad/nn/onnx.py:149-166]().

- **Operation Mapping via `onnx_ops`**:  
  The `OnnxRunner` translates nodes into on-the-fly Tensor operations using a dictionary mapping of ONNX op names to functions that operate on tinygrad `Tensor`s [tinygrad/nn/onnx.py:1145-1150](). Support includes core ONNX ops like `Conv`, `Gather`, `Concat`, and `Gemm`, with special casing for data types and fallback for unsupported dtypes.

- **Runner Execution**:  
  The `OnnxRunner` supports loading from a model path or an already-loaded Tensor of model data. It maps model inputs to internal tensor representations, applies the nodes sequentially, and returns output tensors [tinygrad/nn/onnx.py:1016-1025]().

- **Data Type Handling**:  
  Input tensors maintain their original ONNX dtypes to preserve user expectations, while initializers and attributes fallback to device-supported dtypes if necessary [test/external/external_test_onnx_runner.py:108-143](). This strategy balances compatibility and performance.

### ONNX Compilation Pipeline Diagram

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    ONNXModel["ONNX Model File (.onnx)"]
    InferenceReq["Inference Request with Inputs"]
  end

  subgraph CodeEntitySpace
    ONNXModel --> Parser["OnnxPBParser"]
    Parser --> Runner["OnnxRunner"]
    Runner --> OpsMap["onnx_ops"]
    OpsMap --> TinygradTensor["tinygrad.Tensor"]
    InferenceReq --> TinyJit["TinyJit"]
    TinygradTensor --> TinyJit
    TinyJit --> LinearGraph["CapturedJit linear UOp graph"]
    LinearGraph --> HardwareExec["Hardware Execution"]
  end
```

Sources: [tinygrad/nn/onnx.py:57-90](), [tinygrad/nn/onnx.py:121-137](), [tinygrad/nn/onnx.py:1016-1025](), [tinygrad/nn/onnx.py:1145-1150](), [test/external/external_test_onnx_runner.py:108-143]()

---

## Model Export

tinygrad supports exporting jitted models into standalone source code for deployment in various environments including WebGPU, C, and WASM using the facilities in `extra/export_model.py`.

### Export Workflow

- **Kernel Traversal and Extraction**:  
  Export starts with a linear UOp graph (captured from a jitted model via `jit_model`). The function `iter_kernel_calls` enumerates `CALL` operations whose body is a kernel AST like `SINK` or `PROGRAM` [extra/export_model.py:16-18](), [extra/export_model.py:47-60]().  
  The `compile_net` function collects kernel sources, buffer information, and generates statement lists, input/output mappings, and buffers to be serialized or stored separately [extra/export_model.py:20-45]().

- **C and WASM Export (`export_model_clang`)**:  
  This function generates C source code including kernel functions and global buffers. It embeds weights either inline as byte arrays via `as_memoryview` or exposes them via buffer pointers for WASM [extra/export_model.py:61-110]().  
  The export supports both standalone compilation and linking with platforms like WebAssembly, generating boilerplate for entry points and buffer setup.

- **WebGPU Export (`export_model_webgpu`)**:  
  For WebGPU targets, WGSL shader code is extracted and wrapped with JavaScript glue code managing typed arrays and device memory [extra/export_model.py:115](). Supports streaming weights to avoid memory blowup on large models.

- **Symbolic Variables and Weight Naming**:  
  The export handles symbolic variables in kernels for flexible shapes, and maintains mappings from buffer keys to named weights for host-side management.

### OpenPilot Compilation

- The export system integrates with OpenPilot model compilation in `examples/openpilot/compile_onnx.py`.
- Models like `driving_vision.onnx` are loaded, run through `TinyJit` to capture execution graphs, and then serialized (pickled) for embedded deployment.
- The compilation ensures hardware-specific checks such as gating the use of `read_image` in shaders by verifying matching kernel attributes [examples/openpilot/compile_onnx.py:64-80]().

### Model Export Data Flow

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    JITModel["JITted Model (TinyJit captured)"]
    ModelWeights["Model Weights / Buffers"]
    ExportTarget["Target Environment (WebGPU/C/WASM)"]
  end

  subgraph CodeEntitySpace
    JITModel --> LinearUOpGraph["linear UOp graph"]
    LinearUOpGraph --> IterKernelCalls["iter_kernel_calls"]
    IterKernelCalls --> CompileNet["compile_net"]
    CompileNet --> ExportSrc["C code / WGSL + JS glue"]
    CompileNet --> BufferMapping["Buffer name to Tensor mapping"]
    ExportSrc --> ExportOutput["export_model_clang / export_model_webgpu"]
    ExportOutput --> ExportTarget
    ModelWeights --> BufferMapping
  end
```

Sources: [extra/export_model.py:16-60](), [extra/export_model.py:61-115](), [examples/openpilot/compile_onnx.py:64-80]()

---

## Torch Backend Interop

tinygrad implements a PyTorch backend device named `"tiny"`, allowing PyTorch tensors and operations to directly interface with tinygrad's tensor and kernel infrastructure. This integration allows users to run PyTorch models on tinygrad devices transparently.

### Implementation Overview

- **Custom Device Registration**:  
  The backend registers a device type `"tiny"` using PyTorch's private use device APIs (`torch.utils.rename_privateuse1_backend`) and registers the backend interface (`TinyBackend` class) [extra/torch_backend/backend.py:46-54](). This allows `torch.device("tiny")` to create tensors backed by tinygrad.

- **Tensor Wrapping and Metadata Sync**:  
  PyTorch tensors wrap tinygrad tensors using a C++ extension module `custom_device_extension` loaded at runtime [extra/torch_backend/backend.py:19-20](). The `wrap` function creates PyTorch tensors with correct device and dtype metadata, including computing `calculate_storage_offset` for sliced or viewed tensors [extra/torch_backend/backend.py:24-38]().

- **View Tracking For In-place Updates**:  
  The backend tracks relationships between base tensors and views using weak references and records view operations to correctly reflect changes in-place. Functions like `canonical_base`, `derived_views`, and `_apply_inplace` ensure consistent state between views and underlying buffers [extra/torch_backend/backend.py:59-134]().

- **Operation Dispatch**:  
  PyTorch ATen ops relevant to views and tensor manipulation (reshape, expand, permute, etc.) are overridden via `view_ops` to invoke equivalent tinygrad operations through decorated functions [extra/torch_backend/backend.py:82-98]().

- **In-place and Out-of-place Consistency**:  
  In-place writes to views are handled by writing back to the canonical base tensor then re-applying the view transforms to update all dependent views.

### Torch to tinygrad Interop Diagram

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    TorchTensor["torch.Tensor(device='tiny')"]
    TorchATenOps["PyTorch ATen Ops"]
  end

  subgraph CodeEntitySpace
    TorchTensor --> Wrap["mod.wrap C++ extension"]
    Wrap --> BackendModule["extra/torch_backend/backend.py"]
    TorchATenOps --> PyTorchImpl["torch.library.impl"]
    PyTorchImpl --> TinygradOps["tinygrad.Tensor methods"]
    TinygradOps --> EngineExec["tinygrad engine execution"]
  end
```

Sources: [extra/torch_backend/backend.py:19-45](), [extra/torch_backend/backend.py:46-55](), [extra/torch_backend/backend.py:82-134]()

---

## Testing and Validation

### ONNX Backend Testing

- The `TinygradBackend` class subclasses `onnx.backend.base.Backend` and adapts `OnnxRunner` for executing ONNX tests [test/external/external_test_onnx_backend.py:13-33]().
- It supports running the official ONNX backend test suite with multiple exclusions documented for unsupported features such as control flow, RNNs, string ops, or specialized ops [test/external/external_test_onnx_backend.py:131-162]().
- Numerical accuracy is validated by comparing tinygrad execution results against ONNX Runtime, using numpy assertions in external helpers [extra/onnx_helpers.py:1-40]().

### Additional Model Tests

- Tests for ONNX execution include unit tests for custom nodes, documentational examples against popular vision models like EfficientNet and ResNet, and float dtype handling [test/models/test_onnx.py:21-60]().
- JIT and symbolic dimension handling tests verify indexing, slicing, and advanced view operations.

Sources: [test/external/external_test_onnx_backend.py:13-33](), [test/external/external_test_onnx_backend.py:131-162](), [extra/onnx_helpers.py:1-40](), [test/models/test_onnx.py:21-60]()

---

## Summary Table of Key Components

| Feature                  | Primary Code Entity               | Description                                    |
|--------------------------|---------------------------------|------------------------------------------------|
| ONNX Protobuf Parsing    | `OnnxPBParser`, `PBBufferedReader` [tinygrad/nn/onnx.py:73-137]() | Custom parser for ONNX protobuf models         |
| ONNX Execution           | `OnnxRunner` [tinygrad/nn/onnx.py:121-137]() | Runs ONNX models by mapping ops to `Tensor` methods |
| Export Utility           | `compile_net`, `export_model_clang`, `export_model_webgpu` [extra/export_model.py:20-115]() | Export to C, WASM, WebGPU with kernel source and buffers |
| PyTorch Tiny Backend     | `TinyBackend`, `wrap`, `unwrap`, `_apply_inplace` [extra/torch_backend/backend.py:32-134]() | PyTorch custom device integration with tinygrad |
| ONNX Backend Test        | `TinygradBackend` [test/external/external_test_onnx_backend.py:24-33]() | Runs ONNX tests with exclusions for unsupported features |

---

## References

- tinygrad protobuf ONNX parsing and runner: `tinygrad/nn/onnx.py`  
- Export model utilities: `extra/export_model.py`  
- PyTorch backend integration: `extra/torch_backend/backend.py`  
- ONNX backend tests: `test/external/external_test_onnx_backend.py`  
- ONNX runner tests: `test/external/external_test_onnx_runner.py`  
- Example OpenPilot compilation: `examples/openpilot/compile_onnx.py`

---

# Page: Testing and Continuous Integration

# Testing and Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-tinygrad/action.yml](.github/actions/setup-tinygrad/action.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [extra/hcq/hcq_smi.py](extra/hcq/hcq_smi.py)
- [test/external/speed_v_theoretical.py](test/external/speed_v_theoretical.py)
- [tinygrad/helpers.py](tinygrad/helpers.py)
- [tinygrad/runtime/support/compiler_cuda.py](tinygrad/runtime/support/compiler_cuda.py)
- [tinygrad/runtime/support/compiler_qcom.py](tinygrad/runtime/support/compiler_qcom.py)
- [tinygrad/runtime/support/compileserver.py](tinygrad/runtime/support/compileserver.py)

</details>



This page provides an overview of tinygrad's testing infrastructure, continuous integration (CI) workflows, and continuous benchmarking systems. These systems ensure mathematical correctness, cross-backend compatibility, and peak hardware performance across diverse compute substrates.

## Overview

Tinygrad employs a multi-layered testing strategy that bridges high-level `Tensor` operations with low-level hardware execution. The infrastructure is designed to validate the entire compilation pipeline—from `UOp` graph rewrites to device-specific kernel generation—across CPUs, GPUs, and specialized accelerators.

**Key Infrastructure Components:**
- **Unit Testing Framework**: Core logic validation across `test/unit/`, `test/backend/`, `test/null/`, and `test/device/` directories. For details, see [Unit Testing Framework](#11.1).
- **Continuous Integration (CI)**: Automated GitHub Actions workflows that run on every pull request and push to master, covering linting, type checking, and functional tests [[.github/workflows/test.yml:10-15]](.github/workflows/test.yml).
- **Performance Benchmarking**: Automated performance regression detection and peak TFLOPS validation on self-hosted hardware. For details, see [Performance Benchmarking](#11.3).
- **Custom Kernel Libraries and Optimization Strategies**: Verification of BEAM search, hand-coded heuristics, and tensor core utilization. For details, see [Custom Kernel Libraries and Optimization Strategies](#11.4).
- **Process Replay**: A consistency validation system that records and replays graph transformations to detect regressions in the optimizer by comparing `HEAD` against `master` [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml).

Sources: [[.github/workflows/test.yml:10-15]](.github/workflows/test.yml), [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml)

## CI/CD Workflows

Tinygrad's CI is primarily driven by GitHub Actions, organized into functional jobs that target different layers of the stack. Environment setup is standardized via the `setup-tinygrad` composite action, which manages `uv` caching, Python dependencies, and hardware-specific toolchains [[.github/actions/setup-tinygrad/action.yml:55-130]](.github/actions/setup-tinygrad/action.yml).

### Test Workflow Hierarchy

```mermaid
graph TD
  subgraph "Quality Control"
    DocsJob["Docs"]
    TorchBackendJob["Torch Backend Tests"]
    TorchBackendTrainJob["Torch Backend Training"]
  end

  subgraph "Functional Validation"
    PythonBackendJob["Python Backend"]
  end

  subgraph "Platform Specific Tests"
    MacOSUnitJob["MacOS unit"]
    MacOSUnitMockJob["MacOS unit mock"]
    MacOSMetalJob["MacOS DEV METAL"]
    MacOSOtherDevJob["MacOS DEV ..."]
    WindowsDevJob["Windows DEV ..."]
  end

  DocsJob --> TorchBackendJob
  TorchBackendJob --> TorchBackendTrainJob
  TorchBackendTrainJob --> PythonBackendJob
  PythonBackendJob --> MacOSUnitJob
  MacOSUnitJob --> MacOSUnitMockJob
  MacOSUnitMockJob --> MacOSMetalJob
  MacOSMetalJob --> MacOSOtherDevJob
  MacOSOtherDevJob --> WindowsDevJob
```
Sources: [[.github/workflows/test.yml:23-139]](.github/workflows/test.yml), [[.github/actions/setup-tinygrad/action.yml:55-130]](.github/actions/setup-tinygrad/action.yml)

**Key CI Jobs:**

- **Docs (`docs`)**: Builds the wheel and validates `beautiful_mnist.py` as an external package, ensuring the core library remains lightweight and functional with zero external dependencies [[.github/workflows/test.yml:23-58]](.github/workflows/test.yml).
- **Torch Backend (`torchbackend`, `torchbackendtrain`)**: Validates the `TINY_BACKEND=1` integration, allowing tinygrad to serve as a backend for PyTorch, including multi-GPU and kernel fusion tests [[.github/workflows/test.yml:63-102]](.github/workflows/test.yml).
- **Python Backend (`bepython`)**: Uses the pure Python emulator (`DEV=PYTHON`) to test dtypes and ops. This includes emulating hardware-specific Tensor Cores for Metal, AMD (gfx1100, gfx950, gfx1201), and NVIDIA (sm_80) [[.github/workflows/test.yml:104-139]](.github/workflows/test.yml).

Sources: [[.github/workflows/test.yml:23-139]](.github/workflows/test.yml), [[.github/actions/setup-tinygrad/action.yml:55-130]](.github/actions/setup-tinygrad/action.yml)

## Logic and Model Validation

Tinygrad employs specific tools to ensure the correctness of complex model architectures and external format imports.

- **Process Replay**: Captures `UOp` graphs and compares the output of `to_program` between the current branch and `master` [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml). It detects changes in generated kernel code and is enforced via `ASSERT_PROCESS_REPLAY=1` [[.github/workflows/benchmark.yml:6]](.github/workflows/benchmark.yml). The `test/external/process_replay/reset.py` script is used to clear replay data [[.github/workflows/benchmark.yml:117]](.github/workflows/benchmark.yml).
- **Compiler Servers**: For certain compilers like QCOM and CUDA, a server process handles compilation to support cross-architecture and containerized environments [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py). This ensures consistent binary generation across CI runners.

Sources: [[.github/workflows/benchmark.yml:5-6,117]](.github/workflows/benchmark.yml), [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py)

## Continuous Benchmarking

Performance is tracked on self-hosted runners equipped with specific hardware, including Mac (Metal), NVIDIA (NV), and AMD (AMD) [[.github/workflows/benchmark.yml:84-91]](.github/workflows/benchmark.yml).

### Performance Tracking Metrics

Tinygrad tracks hardware utilization and step times during benchmark runs:

| Metric                | Code Entity       | Description                                                                |
|-----------------------|-------------------|----------------------------------------------------------------------------|
| **Memory Limits**      | `MAX_BUFFER_SIZE` | Enforced in CI (e.g., 300MB) to ensure tests fit within runner memory [[.github/actions/setup-tinygrad/action.yml:65]](.github/actions/setup-tinygrad/action.yml). |
| **Step Time**          | `ASSERT_MIN_STEP_TIME` | Ensures model training/inference speed does not regress [[.github/workflows/benchmark.yml:156,160]](.github/workflows/benchmark.yml). |
| **Process Replay**     | `CAPTURE_PROCESS_REPLAY` | Captures data during benchmarks for later validation [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml). |

Sources: [[.github/actions/setup-tinygrad/action.yml:65]](.github/actions/setup-tinygrad/action.yml), [[.github/workflows/benchmark.yml:5,156,160]](.github/workflows/benchmark.yml)

## Testing Infrastructure and Code Entities

The following diagram maps the natural language testing concepts to the specific code entities and files implementing them:

```mermaid
graph LR
    subgraph "CI Workflows"
        TestWorkflow[".github/workflows/test.yml"]
        BenchmarkWorkflow[".github/workflows/benchmark.yml"]
    end

    subgraph "Setup Actions"
        SetupTinygrad[".github/actions/setup-tinygrad/action.yml"]
    end

    subgraph "Core Testing Components"
        TestHelpers["tinygrad/helpers.py"]
        TestUnit["test/unit/"]
        TestBackend["test/backend/"]
        TestNull["test/null/"]
        TestDevice["test/device/"]
        TestOpt["test/opt/"]
        TestModels["test/models/"]
        ProcessReplay["test/external/process_replay/"]
        MockGPU["test/mockgpu/"]
    end

    subgraph "Compiler Support"
        CompilerCuda["tinygrad/runtime/support/compiler_cuda.py"]
        CompilerQcom["tinygrad/runtime/support/compiler_qcom.py"]
        CompileServer["tinygrad/runtime/support/compileserver.py"]
    end

    TestWorkflow --> SetupTinygrad
    BenchmarkWorkflow --> SetupTinygrad

    SetupTinygrad -- "installs deps for" --> TestUnit
    SetupTinygrad -- "installs deps for" --> TestBackend
    SetupTinygrad -- "installs deps for" --> TestNull
    SetupTinygrad -- "installs deps for" --> TestDevice
    SetupTinygrad -- "installs deps for" --> TestOpt
    SetupTinygrad -- "installs deps for" --> TestModels

    TestUnit -- "uses" --> TestHelpers
    TestNull -- "includes" --> MockGPU

    ProcessReplay -- "captures and asserts" --> BenchmarkWorkflow
    CompilerCuda -- "used by backend" --> CompilerCuda
    CompilerQcom -- "used by backend" --> CompilerQcom
    CompileServer -- "provides service for" --> CompileServer
```
Sources: [[.github/workflows/test.yml:1-156]](.github/workflows/test.yml), [[.github/workflows/benchmark.yml:1-123]](.github/workflows/benchmark.yml), [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py)

**Code Mapping Details:**

- **Process Replay**: The `CAPTURE_PROCESS_REPLAY` environment variable controls capture during tests and benchmarks [[.github/workflows/test.yml:5]](.github/workflows/test.yml); validation is enabled via `ASSERT_PROCESS_REPLAY` [[.github/workflows/benchmark.yml:6]](.github/workflows/benchmark.yml).
- **Helper Functions**: Common utilities used across the library and tests are defined in `tinygrad/helpers.py` [[tinygrad/helpers.py:1-108]](tinygrad/helpers.py).
- **Compiler Servers**: The generic compiler server implemented in `compileserver.py` supports compilations triggered remotely or inside containers, used by CUDA and QCOM backends [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py), [[tinygrad/runtime/support/compiler_cuda.py:46-63]](tinygrad/runtime/support/compiler_cuda.py), [[tinygrad/runtime/support/compiler_qcom.py:10-44]](tinygrad/runtime/support/compiler_qcom.py).

Sources: [[.github/workflows/test.yml:5]](.github/workflows/test.yml), [[.github/workflows/benchmark.yml:6]](.github/workflows/benchmark.yml), [[tinygrad/helpers.py:1-108]](tinygrad/helpers.py), [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py), [[tinygrad/runtime/support/compiler_cuda.py:46-63]](tinygrad/runtime/support/compiler_cuda.py), [[tinygrad/runtime/support/compiler_qcom.py:10-44]](tinygrad/runtime/support/compiler_qcom.py)

## Sub-Pages

For more detailed information on specific testing and CI topics, refer to the following sub-pages:

- [Unit Testing Framework](#11.1) — Test organization across `test/unit/`, `test/backend/`, `test/null/`, `test/device/`, `test/opt/`, `test/models/`; shared `test/helpers.py`; process replay validation; and CI workflow jobs.
- [GPU Emulation and MockGPU](#11.2) — The `test/mockgpu/` infrastructure simulating AMD/NV/CUDA/AM drivers and USB devices, the AMD shader emulator (`emu.py`, `pcode.py`), and `test/amd` hardware instruction tests.
- [Performance Benchmarking](#11.3) — Continuous benchmarking infrastructure across hardware platforms, `speed_v_theoretical.py` for peak performance validation, GEMM benchmark tooling in `extra/gemm/`, and `mmapeak`.
- [Custom Kernel Libraries and Optimization Strategies](#11.4) — BEAM search and heuristic kernel search, tensor cores, plus the `extra/thunder/` ThunderKittens-style tile DSL and handwritten Flash Attention / GEMM / MoE kernels for AMD, CUDA and Metal, and `extra/gptoss_kernels` & `extra/llama_kernels`.

Sources: [[.github/workflows/test.yml:1-156]](.github/workflows/test.yml)

---

# Page: Unit Testing Framework

# Unit Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/platform.yml](.github/workflows/platform.yml)
- [conftest.py](conftest.py)
- [extra/datasets/sops.gz](extra/datasets/sops.gz)
- [extra/optimization/extract_dataset.py](extra/optimization/extract_dataset.py)
- [extra/optimization/generate_dataset.sh](extra/optimization/generate_dataset.sh)
- [test/external/external_test_schedule_scaling.py](test/external/external_test_schedule_scaling.py)
- [test/external/process_replay/process_replay.py](test/external/process_replay/process_replay.py)
- [test/helpers.py](test/helpers.py)
- [test/models/test_bert.py](test/models/test_bert.py)
- [test/models/test_efficientnet.py](test/models/test_efficientnet.py)
- [test/models/test_mnist.py](test/models/test_mnist.py)
- [test/models/test_rnnt.py](test/models/test_rnnt.py)
- [test/models/test_train.py](test/models/test_train.py)
- [test/test_tiny.py](test/test_tiny.py)

</details>



The Unit Testing Framework provides a robust infrastructure for testing tinygrad’s core functionality, device backends, optimization passes, model implementations, and runtime behaviors. It encompasses a well-structured organization of test modules, a shared helper library, CI pipeline orchestration, and mechanisms for process replay validation that ensures kernel determinism and correctness across codebase changes.

---

## Overview and Scope

tinygrad’s tests are distributed in modular directories targeting distinct concerns:

- **Unit Tests (`test/unit/`)**: Core utilities, tensor abstractions, function decorators, symbolic ops, and kernel schedules.
- **Backend Tests (`test/backend/`)**: Device-agnostic logic for tensor operations (`test_ops.py`), data type correctness (`test_dtype.py`), Unified Operation (UOp) graph manipulation (`test_uops.py`), and schedules.
- **Null Backend Tests (`test/null/`)**: Validates null-device emulation and statistical UOp tests, including `test_uops_stats.py`.
- **Device Tests (`test/device/`)**: Hardware-specific features such as Metal, CUDA, HCQ queues, Python backend, and embedded tensor cores.
- **Optimization Tests (`test/opt/`)**: Pattern matching, graph rewriting, and kernel optimizations.
- **Model Tests (`test/models/`)**: Reference model executions verifying inference and training routines.
- **Helpers (`test/helpers.py`)**: Shared utilities used throughout tests to reduce duplication.
- **External (`test/external/`)**: Specialized validations including MLPerf benchmarks, ONNX interoperability, and process replay determinism.

The testing framework is integrated into GitHub Actions CI workflows, enabling cross-backend parallel execution, dynamic environment configuration, and process replay diff tests to detect regressions.

---

## Test Organization Structure

### Physical Layout of Tests

```mermaid
graph TB
  A["test/ directory"]

  A --> U["test/unit"]
  A --> B["test/backend"]
  A --> N["test/null"]
  A --> D["test/device"]
  A --> O["test/opt"]
  A --> M["test/models"]
  A --> E["test/external"]

  B --> ops["test_ops.py"]
  B --> dtype["test_dtype.py"]
  B --> uops["test_uops.py"]

  N --> uops_stats["test_uops_stats.py"]

  E --> pr["process_replay"]

  subgraph "Shared"
    helpers["test/helpers.py"]
  end
```

- `test/helpers.py` offers common test utilities for scheduling, kernel counting, tensor preparation, torch interop in tests, and assertion helpers.
- Tests in `test/backend/` focus on backend abstraction correctness, typically using CPU or mock environments.
- `test/external/process_replay/` contains determinism tests that verify kernel compilations have no unintended differences between commits.
- `test/null/` verifies behavior without actual hardware interactions, useful for fast unit tests and CI sanity checks.
- `test/device/` tests code that directly interacts with real devices, special runtime features, or hardware command queue systems.

**Sources:** [test/helpers.py:1-142](), [test/external/process_replay/process_replay.py:1-128](), [.github/workflows/platform.yml:1-146]()

---

## Shared Test Helpers (`test/helpers.py`)

This module provides foundational utilities for unit and backend tests, streamlining test code.

### Key Components

- **Decorators and Skips**: `slow` decorator disables slow tests unless explicitly enabled via `RUN_SLOW=1` [test/helpers.py:18-19]().
- **`full_rewrite`**: Runs full UOp rewriting on sinks for testing optimization passes [test/helpers.py:22-25]().
- **`get_uops`**: Extracts linearized UOps from a sink without rendering; used to analyze kernel graphs [test/helpers.py:27-30]().
- **`check_schedule`**: Verifies the number of generated kernels matches expectations; helps ensure kernel fusion or splitting matches intent [test/helpers.py:48-67]().
- **`assert_kernel_count`**: Exception raised if kernel numbers differ from expected [test/helpers.py:76-78]().
- **Tensor preparation helper**: `prepare_test_op` creates matching torch and tinygrad tensors for cross-comparison in tests [test/helpers.py:102-114]().
- **`TensorTestCase`**: Base unittest class with helper for testing expected exceptions in tensor operations comparing tinygrad and PyTorch exceptions [test/helpers.py:116-127]().
- **Random data generation for various dtypes**: `rand_for_dtype` that respects subnormal and truncation rules [test/helpers.py:131-139]().
- **Kernel counting for JIT caches** and HCQ call distinctions [test/helpers.py:80-101]().
- **Timing utilities** and UOp evaluation helpers [test/helpers.py:69-74]().

This centralization of common functionality reduces boilerplate and enforces consistent test patterns.

**Sources:** [test/helpers.py:1-142]()

---

## Process Replay Validation (`test/external/process_replay/process_replay.py`)

Process replay is a specialized validation that captures kernel compilation and rendering stages during CI runs. It replays the captured kernels against the HEAD version of the codebase, producing diffs if discrepancies arise.

### Purpose

- Detect unintended changes or regressions in kernel compilation output.
- Ensure determinism of kernel generation across code changes.
- Automate differential checks within CI by querying a SQLite database storing captures.

### Data Flow and Implementation

```mermaid
sequenceDiagram
  participant CI as "GitHub Workflow"
  participant Replay as "process_replay.py"
  participant DB as "SQLite DB (process_replay_VERSION)"
  participant Tinygrad as "tinygrad.codegen (to_program)"

  CI->>Replay: "Invoke replay script during testing"
  Replay->>DB: "Query captured records with pickled (fxn, args, ret)"
  DB-->>Replay: "Return rows containing UOp AST + Renderer context"
  Replay->>Tinygrad: "Replay(Compiler) calls (to_program)"
  Tinygrad-->>Replay: "New kernel source generated"
  Replay->>Replay: "Diff new output vs captured output"
  alt Differences detected
    Replay-->>CI: "Log colored diffs and warnings"
    CI-->>Replay: "Fail if ASSERT_PROCESS_REPLAY flag set"
  else No differences
    Replay-->>CI: "Pass"
  end
```

- Captures kernel compile data during pull requests if `CAPTURE_PROCESS_REPLAY` is set.
- Functions marked for replay (e.g. `do_to_program`) convert their outputs into string forms for diffing [test/external/process_replay/process_replay.py:46-64]().
- The SQLite table name is versioned by tinygrad version (from `VERSION` helper) [test/external/process_replay/process_replay.py:15-26]().
- Uses multiprocessing to parallelize diff computation across rows [test/external/process_replay/process_replay.py:104-116]().
- Diff output is colored and truncated to avoid CI clutter [test/external/process_replay/process_replay.py:30-35, 93-94]().
- Can be disabled/skipped by environment variables or commit message tags [test/external/process_replay/process_replay.py:8-10, 37-41]().
- Supports replay of Python renderer that pickles UOp sequences, and device-specific sources [test/external/process_replay/process_replay.py:54-58]().

### Key Functions

- `replay_to_program()` converts UOp ASTs into code strings for comparison [test/external/process_replay/process_replay.py:46-61]().
- `diff()` fetches pages of stored kernel captures, replays them, and prints differences [test/external/process_replay/process_replay.py:68-100]().
- Multiprocessing with `tqdm` progress bars manages throughput over large replay datasets [test/external/process_replay/process_replay.py:104-116]().

This process replay is integrated as a GitHub Action step to catch regressions automatically during PRs.

**Sources:** [test/external/process_replay/process_replay.py:1-128]()

---

## CI Workflow Configuration (`.github/workflows/platform.yml`)

The GitHub Actions YAML configures multi-job CI testing covering various device backends and test suites for tinygrad.

### CI Job Highlights

- **MacOS opt/device job (`unittestmacos`)**: Runs target tensor core operations, beam search optimizations, opt/device tests, and process replay validation [.github/workflows/platform.yml:25-50]().
- **MacOS unit/mock job (`unittestmacosmock`)**: Runs NULL backend tests, AMD/KFD mock tests, and PTX backend mocks [.github/workflows/platform.yml:51-85]().
- **Metal Device job (`testmetal`)**: Matrix-split execution of runtime and Metal device tests [.github/workflows/platform.yml:86-113]().
- **Additional Device jobs (`testmacos`)**: Validates execution across various CPU targets (`CPU:CLANG`, `CPU:LLVM`, `CPU:LVP`) and WebGPU [.github/workflows/platform.yml:114-146]().

### Environment and Cache Management

- Python environment setup and dependency installations are abstracted via reusable composite actions [.github/workflows/platform.yml:33-36]().
- The environment variables `CAPTURE_PROCESS_REPLAY`, `ASSERT_PROCESS_REPLAY`, `CHECK_OOB`, `DEV`, etc. are configured for enabling test coverage and hardware debugging.
- Caching of dependencies and downloads optimizes workflow durations between runs.

**Sources:** [.github/workflows/platform.yml:1-146]()

---

## Test/Backend Specifics

### Backend Tests (`test/backend/`)

- Covers tests validating UOp graph construction, symbolic ops, dtype correctness, and lower-level backend operations.
- Tests like `test_ops.py` verify accuracy and correctness of tensor mathematical routines in a device-agnostic manner.
- Backend test results help assure the reliability of device-independent evaluation layers.

### Null Backend Tests (`test/null/`)

- Use the `NULL` device backend which serves as a noop or statistical check device.
- `test_uops_stats.py` tests UOp matrix statistics for kernel construction integrity in null environments.

### Device Tests (`test/device/`)

- Includes tests for real hardware capabilities like Metal, CUDA, and HIP.
- Validates compiler runtimes, memory allocators, command queues, and specific device extensions like tensor cores and swizzling.
- Often configured with device-specific environment variable values during CI.

---

## Model Tests (`test/models/`)

- Validates the correctness of implemented neural network models.
- Confirms inference and sometimes training loops for models such as EfficientNet, ResNet, ViT, and Bert [test/models/test_efficientnet.py:50-112](), [test/models/test_train.py:34-81](), [test/models/test_bert.py:25-56]().
- Derandomization helpers reset model parameters for controlled behavior.
- Combination of model tests with backend and device tests ensures end-to-end correctness.

**Sources:** [test/models/test_efficientnet.py:1-114](), [test/models/test_train.py:1-83](), [test/models/test_bert.py:1-58]()

---

## Helper Overview: Key Classes and Functions

```mermaid
classDiagram
    class full_rewrite {
      +UOp sink
      +Renderer ren
      +UOp full_rewrite_to_sink(sink, ren, optimize)
    }
    class check_schedule {
      +Tensor|list[Tensor]|UOp t
      +int allowed
      +bool filter_sink
      +tuple linear, var_vals
    }
    class TensorTestCase {
      +helper_test_exception(...)
    }
    class prepare_test_op {
      +torch.Tensor[]
      +Tensor[]
    }

    full_rewrite --> check_schedule
    TensorTestCase --> prepare_test_op
```

- `full_rewrite` processes a UOp sink by performing full rewrites and optimizations to obtain executable kernel graphs [test/helpers.py:22-25]().
- `check_schedule` asserts the resulting kernel count matches expectations after compilation [test/helpers.py:48-67]().
- `TensorTestCase` provides unittest test case scaffolding for tensor operation exception matching [test/helpers.py:116-127]().
- `prepare_test_op` creates matched PyTorch and tinygrad tensors for comparative tests, critical for validating behavior against PyTorch reference [test/helpers.py:102-114]().

**Sources:** [test/helpers.py:1-142]()

---

## Summary Diagram: Mapping Test Components to Code Entities

```mermaid
graph LR
  subgraph "Test Suites"
    Unit["test/unit/"]
    Backend["test/backend/"]
    Null["test/null/"]
    Device["test/device/"]
    Opt["test/opt/"]
    Models["test/models/"]
    External["test/external/"]
    Helpers["test/helpers.py"]
  end

  subgraph "Key Files / Classes"
    test_ops["test_ops.py"]
    test_dtype["test_dtype.py"]
    test_uops["test_uops.py"]
    test_uops_stats["test_uops_stats.py"]
    process_replay["process_replay.py"]
  end

  Unit --> Helpers
  Backend --> test_ops
  Backend --> test_dtype
  Backend --> test_uops
  Null --> test_uops_stats
  External --> process_replay
  Helpers --> process_replay
  Helpers --> test_ops
  Models --> Helpers
```

This diagram links the main test directory structure to critical test files, highlighting the central role of shared helpers and external replay tests.

**Sources:** [test/helpers.py:1-142](), [test/external/process_replay/process_replay.py:1-128](), [.github/workflows/platform.yml:1-146]()

---

# Summary

The Unit Testing Framework in tinygrad is a layered, well-structured system integrating core unit tests, backend device agnostic tests, hardware/device specific validations, and model correctness tests. It leverages shared helpers for scheduling and kernel verification, integrates a powerful process replay system that captures and compares kernel compilation outputs across commits, and is orchestrated by a sophisticated GitHub Actions CI pipeline with environment-driven configuration and caching. This framework is central to maintaining tinygrad’s code quality, correctness, and performance consistency.

---

**Sources:**  
[test/helpers.py:1-142](), [test/external/process_replay/process_replay.py:1-128](), [.github/workflows/platform.yml:1-146](), [test/models/test_efficientnet.py:1-114](), [test/models/test_train.py:1-83](), [test/models/test_bert.py:1-58]()

---

# Page: GPU Emulation and MockGPU

# GPU Emulation and MockGPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/amd/disasm.py](test/amd/disasm.py)
- [test/amd/helpers.py](test/amd/helpers.py)
- [test/amd/hw/test_ds.py](test/amd/hw/test_ds.py)
- [test/amd/hw/test_sop.py](test/amd/hw/test_sop.py)
- [test/amd/hw/test_vinterp.py](test/amd/hw/test_vinterp.py)
- [test/amd/hw/test_vop2.py](test/amd/hw/test_vop2.py)
- [test/amd/hw/test_vop3.py](test/amd/hw/test_vop3.py)
- [test/amd/hw/test_vopc.py](test/amd/hw/test_vopc.py)
- [test/amd/test_asm_kernel.py](test/amd/test_asm_kernel.py)
- [test/amd/test_emu2_pcode.py](test/amd/test_emu2_pcode.py)
- [test/amd/test_integration.py](test/amd/test_integration.py)
- [test/amd/test_llvm.py](test/amd/test_llvm.py)
- [test/amd/test_mockgpu_invalid.py](test/amd/test_mockgpu_invalid.py)
- [test/amd/test_rdna3_asm.py](test/amd/test_rdna3_asm.py)
- [test/amd/test_roundtrip.py](test/amd/test_roundtrip.py)
- [test/amd/test_sqtt_encoder.py](test/amd/test_sqtt_encoder.py)
- [test/mockgpu/am/amdriver.py](test/mockgpu/am/amdriver.py)
- [test/mockgpu/am/amgpu.py](test/mockgpu/am/amgpu.py)
- [test/mockgpu/amd/README](test/mockgpu/amd/README)
- [test/mockgpu/amd/amddriver.py](test/mockgpu/amd/amddriver.py)
- [test/mockgpu/amd/amdgpu.py](test/mockgpu/amd/amdgpu.py)
- [test/mockgpu/amd/emu.py](test/mockgpu/amd/emu.py)
- [test/mockgpu/amd/pcode.py](test/mockgpu/amd/pcode.py)
- [test/mockgpu/cuda/cuda.py](test/mockgpu/cuda/cuda.py)
- [test/mockgpu/driver.py](test/mockgpu/driver.py)
- [test/mockgpu/helpers.py](test/mockgpu/helpers.py)
- [test/mockgpu/mockgpu.py](test/mockgpu/mockgpu.py)
- [test/mockgpu/nv/nvdriver.py](test/mockgpu/nv/nvdriver.py)
- [test/mockgpu/nv/nvgpu.py](test/mockgpu/nv/nvgpu.py)
- [test/runtime/test_custom_kernel.py](test/runtime/test_custom_kernel.py)
- [test/runtime/test_kernel_opts.py](test/runtime/test_kernel_opts.py)
- [test/testextra/test_hevc.py](test/testextra/test_hevc.py)

</details>



This page details the `test/mockgpu/` infrastructure within tinygrad, which provides a simulated environment for various GPU drivers and devices. This includes AMD (RDNA3/RDNA4/CDNA), NVIDIA (CUDA), and AM (USB) drivers. A key component is the AMD shader emulator (`test/mockgpu/amd/emu.py`, `test/mockgpu/amd/pcode.py`), which compiles and executes AMD GPU assembly (pcode) on the CPU backend. Additionally, this infrastructure supports hardware instruction tests for AMD GPUs.

The primary purpose of `mockgpu` is to enable testing and development of tinygrad's GPU backends without requiring actual hardware. It allows for:
* **Driver Simulation**: Mimicking the behavior of low-level GPU drivers (e.g., KFD for AMD, UVM for NVIDIA) to test driver interactions `[test/mockgpu/amd/amddriver.py:1-136]`, `[test/mockgpu/nv/nvdriver.py:1-132]()`.
* **Instruction Set Emulation**: Executing GPU assembly instructions (like AMD's pcode) on a CPU, facilitating kernel development and debugging `[test/mockgpu/amd/emu.py:1-129]()`.
* **Hardware Instruction Testing**: Verifying the correctness of generated GPU assembly against expected behavior `[test/amd/test_asm_kernel.py:1-131]()`.
* **Remote Execution Simulation**: Simulating remote GPU execution, which is crucial for distributed computing tests.

---

## MockGPU Infrastructure Overview

The `mockgpu` system intercepts system calls (like `open`, `ioctl`, `mmap`) that would typically interact with real hardware drivers `[test/mockgpu/mockgpu.py:1-153]()`. Instead, it redirects these calls to virtualized driver implementations that simulate the hardware behavior. This allows tinygrad's runtime to believe it is interacting with real GPUs.

### Core Components

- **`test/mockgpu/mockgpu.py`**: The central entry point that hooks into Python's `memoryview` and `os.open` to redirect calls to the virtual drivers, wrapping memory with tracking callbacks to simulate MMIO effects `[test/mockgpu/mockgpu.py:1-153]()`.
- **`test/mockgpu/driver.py`**: Defines abstract base classes for virtual drivers and file descriptors, handling file system and device interfaces `[test/mockgpu/driver.py]()`.
- **`test/mockgpu/amd/amddriver.py`**: Simulates the AMD KFD and DRM driver interfaces `[test/mockgpu/amd/amddriver.py:1-136]()`.
- **`test/mockgpu/nv/nvdriver.py`**: Simulates the NVIDIA UVM driver and device files `[test/mockgpu/nv/nvdriver.py:1-132]()`.
- **`test/mockgpu/am/amdriver.py`**: Implements the AM USB GPU driver simulation `[test/mockgpu/am/amdriver.py]()`.
- **`test/mockgpu/amd/emu.py` & `test/mockgpu/amd/pcode.py`**: The AMD shader emulator, parsing and executing AMD GPU assembly code `[test/mockgpu/amd/emu.py:1-129]`, `[test/mockgpu/amd/pcode.py:1-125]()`.
- **`test/mockgpu/nv/nvgpu.py`**: NVIDIA GPU simulation including QMD parsing and PTX execution `[test/mockgpu/nv/nvgpu.py:1-144]()`.
- **`test/mockgpu/cuda/cuda.py`**: CUDA driver API emulation `[test/mockgpu/cuda/cuda.py:1-82]()`.

### MockGPU System Architecture Diagram

```mermaid
graph TD
    subgraph "tinygradRuntime"
        DeviceSub["tinygrad.Device"] --> SysCalls{"System Calls: open, ioctl, mmap"}
    end

    subgraph "MockGPUInterception"
        SysCalls --> Intercepted{"Intercepted Calls"}
        Intercepted -- "Redirects memoryview" --> TrackedMV["TrackedMemoryView"]
        Intercepted -- "Redirects os.open" --> MockIO["MockFileIOInterface"]
    end

    subgraph "VirtualDrivers"
        MockIO -- "AMD KFD/DRM" --> AMDDrv["AMDDriver (test/mockgpu/amd/amddriver.py)"]
        MockIO -- "NVIDIA UVM" --> NVDrv["NVDriver (test/mockgpu/nv/nvdriver.py)"]
        MockIO -- "AM USB" --> AMDrv["AMUSBDriver (test/mockgpu/am/amdriver.py)"]
    end

    subgraph "GPUSimulation"
        AMDDrv -- "AMD GPU Simulation" --> AMDGPUInst["AMDGPU (test/mockgpu/amd/amdgpu.py)"]
        NVDrv -- "NVIDIA GPU Simulation" --> NVGPUInst["NVGPU (test/mockgpu/nv/nvgpu.py)"]
    end

    subgraph "ShaderEmulation"
        AMDGPUInst -- "AMD PCODE Emulation" --> Emu["AMD Shader Emulator (test/mockgpu/amd/emu.py)"]
        Emu -- "PCODE Parsing" --> Pcode["PCODE Parser (test/mockgpu/amd/pcode.py)"]
        NVGPUInst -- "PTX Execution" --> Ocelot["gpuocelot (test/mockgpu/helpers.py)"]
    end

    subgraph "BackendExecution"
        Emu --> CPURuntime["tinygrad CPU Backend"]
    end
```

**Diagram 1: MockGPU System Architecture (Code Entity Space)**

Sources:
* [test/mockgpu/mockgpu.py:1-153]()
* [test/mockgpu/amd/amddriver.py:1-136]()
* [test/mockgpu/nv/nvdriver.py:1-132]()
* [test/mockgpu/amd/amdgpu.py:1-152]()
* [test/mockgpu/amd/emu.py:1-129]()
* [test/mockgpu/amd/pcode.py:1-125]()
* [test/mockgpu/nv/nvgpu.py:1-144]()
* [test/mockgpu/helpers.py:1-21]()

---

## Interception Mechanism

The `test/mockgpu/mockgpu.py` module intercepts low-level system calls by patching Python's built-in functions:
- `memoryview` is replaced with a wrapper (`TrackedMemoryView`) whenever the memory address falls inside ranges tracked by any of the `mockgpu` drivers, enabling read/write callbacks for MMIO emulation `[test/mockgpu/mockgpu.py:55-89]()`.
- `os.open` is replaced via `MockFileIOInterface` to return virtual file descriptors if the requested path corresponds to one handled by a mock driver `[test/mockgpu/mockgpu.py:90-153]()`.

This mechanism is essential for transparent and seamless simulation of hardware interactions for tests and development without real hardware present.

Sources:
* [test/mockgpu/mockgpu.py:1-153]()

---

## AMD GPU Emulation

AMD GPU emulation is a central aspect of the `mockgpu` infrastructure. It includes a driver simulation that mimics AMD's KFD and DRM driver interfaces, and a shader emulator that executes AMD GPU assembly (pcode) on the CPU backend.

### AMD Driver Simulation (`AMDDriver`)

Implemented in `test/mockgpu/amd/amddriver.py`, `AMDDriver` simulates:
- **File System Structure**: Virtual files like `/dev/kfd` and sysfs topology entries to imitate AMD GPU device hierarchy and configuration properties `[test/mockgpu/amd/amddriver.py:39-108]`.
- **IOCTL Calls**: Handles KFD ioctl requests such as memory allocation (`AMDKFD_IOC_ALLOC_MEMORY_OF_GPU`), mapping, queue creation, and doorbell dispatching `[test/mockgpu/amd/amddriver.py:112-136]()`.
- **Memory Tracking**: Monitors signal memory regions and triggers execution progress when written to `[test/mockgpu/amd/amddriver.py:127-129]()`.
- **Command Packet Execution**: Using `PM4Executor` (in `test/mockgpu/amd/amdgpu.py`), it processes PM4 command packets emulating AMD's packet processor, supporting dispatches, memory acquisition, event writes, and register sets `[test/mockgpu/amd/amdgpu.py:76-152]()`.

Sources:
* [test/mockgpu/amd/amddriver.py:1-136]()
* [test/mockgpu/amd/amdgpu.py:1-152]()

---

### AMD Shader Emulator (`emu.py`, `pcode.py`)

The AMD shader emulator consists of two main parts: parsing AMD pcode and executing it as tinygrad UOp graphs.

#### PCODE Parsing (`pcode.py`)

The `test/mockgpu/amd/pcode.py` module parses AMD's pcode definitions:
- Uses an AST-backed tokenizer (`_const_int`) to evaluate compile-time integer expressions for instruction decoding `[test/mockgpu/amd/pcode.py:1-17]()`.
- Utility functions convert values into UOps, including bitwise operations, float bit extractions (`_float_info`), and type conversions for half-precision and FP8/BF8 formats (`_fp8_to_f32`, `_bf8_to_f32`) `[test/mockgpu/amd/pcode.py:26-125]()`.

Sources:
* [test/mockgpu/amd/pcode.py:1-125]()

#### Emulator Core (`emu.py`)

The `test/mockgpu/amd/emu.py` module implements the execution of AMD shader instructions by:
- Operating on virtual buffers for SGPRs, VGPRs, Video Memory (`vmem`), Local Data Share (`lds`), and scratch memory `[test/mockgpu/amd/emu.py:1-7]`.
- Managing platform-specific float modes (DAZ+FTZ denormals-are-zero and flush-to-zero flags via `_MXCSRContext`) during execution to match RDNA3/RDNA4 hardware behavior `[test/mockgpu/amd/emu.py:12-53]()`.
- Decoding instructions using architecture-specific PCODE definitions (`PCODE_RDNA3`, `PCODE_RDNA4`, `PCODE_CDNA`) `[test/mockgpu/amd/emu.py:63-68]()`.
- Constructing UOps for instruction logic, compiling them via `to_program`, and executing them on the tinygrad CPU backend `[test/mockgpu/amd/emu.py:1-60]()`.

Sources:
* [test/mockgpu/amd/emu.py:1-129]()

---

#### AMD Shader Emulator Data Flow Diagram

```mermaid
graph TD
    subgraph "ShaderParsing"
        PCodeStr["PCODE String Definitions"] --> Parser["pcode.py: parse_pcode"]
        Parser --> UOpsGen["UOp Expression Helpers"]
    end

    subgraph "EmulatorExecution"
        InstDecoder["emu.py: decode_inst"] --> OpExtraction["_apply_src_mods / _get_uop"]
        OpExtraction --> UOpGraph["Construct Instruction UOp Graph"]
        UOpGraph --> ToPrg["tinygrad.codegen.to_program"]
        ToPrg --> CPUExec["tinygrad CPU Backend Execution"]
        CPUExec --> StateUpdate["Update SGPR, VGPR, LDS, Vmem Buffers"]
    end
```

**Diagram 2: AMD Shader Emulator Data Flow**

Sources:
* [test/mockgpu/amd/emu.py:1-129]()
* [test/mockgpu/amd/pcode.py:1-125]()

---

### AMD Hardware Instruction Tests

The AMD hardware instruction tests, found in modules like `test/amd/test_asm_kernel.py`, provide a framework to validate assembly kernels and specific instructions using the shader emulator:
- **`InstInfo` and `assemble_inst`** convert `CALL` UOps to `INS`, representing direct AMD instructions for execution `[test/amd/test_asm_kernel.py:23-43]()`.
- **Custom kernels** demonstrate buffer loading, ALU operations, and storing, such as `custom_add_one` which adds one to each buffer element `[test/amd/test_asm_kernel.py:51-77]()`.
- **Control flow and synchronization tests** validate instructions like `s_sleep`, `s_barrier`, and LDS synchronization `[test/amd/test_asm_kernel.py:98-131]()`.

Sources:
* [test/amd/test_asm_kernel.py:1-131]()

---

## NVIDIA GPU Emulation

NVIDIA GPU emulation involves simulating relevant driver interfaces and executing PTX code.

### NVIDIA Driver Simulation (`NVDriver`)

Implemented in `test/mockgpu/nv/nvdriver.py`, `NVDriver` simulates:
- The NVIDIA device files `/dev/nvidiactl`, `/dev/nvidia-uvm`, and `/dev/nvidia{gpu_id}` `[test/mockgpu/nv/nvdriver.py:54-88]()`.
- IOCTL command dispatch for memory allocation, device mapping, and channel group creation `[test/mockgpu/nv/nvdriver.py:94-132]()`.

Sources:
* [test/mockgpu/nv/nvdriver.py:1-132]()

---

### CUDA API Emulation (`cuda.py`)

`test/mockgpu/cuda/cuda.py` implements key CUDA driver API functions to support kernel launches and memory management in a simulated environment:
- **Memory Management**: Allocates and frees memory simulated by Python `bytearray`s `[test/mockgpu/cuda/cuda.py:8-34]()`.
- **Streams and Kernel Launching**: Enqueues kernel execution work items that run PTX bytecode via the `gpuocelot` PTX emulator (`ptx_run`) `[test/mockgpu/cuda/cuda.py:36-46]()`.

Sources:
* [test/mockgpu/cuda/cuda.py:1-82]()
* [test/mockgpu/helpers.py:1-9]()

---

## AM (USB) Driver Emulation

The AM driver emulation in `test/mockgpu/am/amdriver.py` handles USB GPU devices by registering virtual USB device files and intercepting USB request blocks (`ioctl` calls like `USBDEVFS_SUBMITURB`) to drive the simulated `AMGPU` backend.

Sources:
* [test/mockgpu/am/amdriver.py]()

---

## Summary

The `test/mockgpu/` infrastructure is a comprehensive set of components simulating GPU hardware and drivers for AMD, NVIDIA, and AM devices. It enables testing, shader emulation, and verification of driver interactions without physical hardware.

---

## References

- MockGPU core and interception: [test/mockgpu/mockgpu.py:1-153]()
- AMD Driver simulation: [test/mockgpu/amd/amddriver.py:1-136]()
- AMD GPU and PM4 execution: [test/mockgpu/amd/amdgpu.py:1-152]()
- AMD Shader emulator core: [test/mockgpu/amd/emu.py:1-129]()
- AMD PCODE parsing: [test/mockgpu/amd/pcode.py:1-125]()
- AMD hardware instruction tests: [test/amd/test_asm_kernel.py:1-131]()
- NVIDIA driver simulation: [test/mockgpu/nv/nvdriver.py:1-132]()
- NVIDIA GPU simulation: [test/mockgpu/nv/nvgpu.py:1-144]()
- CUDA API emulation: [test/mockgpu/cuda/cuda.py:1-82]()
- AM (USB) driver simulation: [test/mockgpu/am/amdriver.py]()

---

# End of "11.2 GPU Emulation and MockGPU"

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-tinygrad/action.yml](.github/actions/setup-tinygrad/action.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/abstractions4.py](docs/abstractions4.py)
- [extra/gemm/amd_asm_matmul.py](extra/gemm/amd_asm_matmul.py)
- [extra/gemm/rdna4_asm_matmul.py](extra/gemm/rdna4_asm_matmul.py)
- [extra/gemm/simple_matmul.py](extra/gemm/simple_matmul.py)
- [extra/hcq/hcq_smi.py](extra/hcq/hcq_smi.py)
- [extra/mmapeak/mmapeak.py](extra/mmapeak/mmapeak.py)
- [test/external/external_benchmark_op_conv.py](test/external/external_benchmark_op_conv.py)
- [test/external/speed_v_theoretical.py](test/external/speed_v_theoretical.py)
- [tinygrad/helpers.py](tinygrad/helpers.py)
- [tinygrad/runtime/support/compiler_cuda.py](tinygrad/runtime/support/compiler_cuda.py)
- [tinygrad/runtime/support/compiler_qcom.py](tinygrad/runtime/support/compiler_qcom.py)
- [tinygrad/runtime/support/compileserver.py](tinygrad/runtime/support/compileserver.py)

</details>



## Purpose and Scope

This page documents tinygrad's comprehensive benchmarking infrastructure designed for continuous performance evaluation across diverse hardware platforms including Apple Silicon (Metal), NVIDIA GPUs, AMD GPUs, and Qualcomm devices. The infrastructure provides automated benchmarking within CI/CD pipelines and enables validation of inference speed, training throughput, low-level kernel efficiency, and peak hardware utilization against theoretical performance limits.

Key benchmarking components include:
- **Continuous benchmarking workflows** executed in `.github/workflows/benchmark.yml` on self-hosted runners with device-specific environments.
- **`test/external/speed_v_theoretical.py`** script for validating kernel execution speeds against theoretical throughput.
- GEMM benchmark tooling located in **`extra/gemm/`**, offering detailed tests of matrix multiplication kernels (`extra/gemm/simple_matmul.py`, `extra/gemm/amd_asm_matmul.py`).
- **`extra/mmapeak/mmapeak.py`** tooling for measuring raw WMMA/MFMA instruction throughput on AMD GPUs.

Sources: [.github/workflows/benchmark.yml:1-18](), [test/external/speed_v_theoretical.py:1-88](), [extra/gemm/simple_matmul.py:1-57](), [extra/mmapeak/mmapeak.py:1-112]()

---

## Benchmark Infrastructure Architecture

The benchmarking system is orchestrated using GitHub Actions workflows defined in [.github/workflows/benchmark.yml](). Various jobs run suites on different hardware, targeting devices defined by the environment variable matrix (`METAL`, `AMD`, `NV`). Benchmarks produce measurement logs that are validated against performance thresholds and optionally capture process replay traces for reproducibility.

### Benchmarking Workflow Data Flow

```mermaid
graph TB
    Trigger["TriggerWorkflow"] --> MacJob["MacJob_testmacpytest"]
    Trigger --> LLMJob["LLMJob_llmbenchmark"]
    Trigger --> CifarJob["CifarJob_cifarbenchmark"]
    Trigger --> MLPerfJob["MLPerfJob_mlperfbenchmark"]

    subgraph Workflow_Jobs
        MacJob --> EnvSetup_Mac["setup_tinygrad_Action"]
        LLMJob --> EnvSetup_LLM["Setup_NV_AMD_Environment"]
        CifarJob --> EnvSetup_Cifar["Setup_NV_AMD_Environment"]
        MLPerfJob --> EnvSetup_MLPerf["Setup_NV_AMD_Environment"]
    end

    subgraph Benchmark_Execution
        EnvSetup_Mac --> RunBench_Mac["Run_Pytest_Suite"]
        EnvSetup_LLM --> RunBench_LLM["Run_LLM_Benchmark_tinygrad_llm"]
        EnvSetup_Cifar --> RunBench_Cifar["Run_CIFAR_hlb_cifar10"]
        EnvSetup_MLPerf --> RunBench_MLPerf["Run_MLPerf_Suite"]

        RunBench_Mac --> Validate_Mac["Validate_Performance"]
        RunBench_LLM --> Validate_LLM["Validate_Performance"]
        RunBench_Cifar --> Validate_Cifar["Validate_ASSERT_MIN_STEP_TIME"]
        RunBench_MLPerf --> Validate_MLPerf["Validate_Performance"]
    end

    subgraph Output
        Validate_Mac --> Logs_Mac["Benchmark_Logs"]
        Validate_LLM --> Logs_LLM["Benchmark_Logs"]
        Validate_Cifar --> Logs_Cifar["Benchmark_Logs"]
        Validate_MLPerf --> Logs_MLPerf["Benchmark_Logs"]

        Validate_Mac --> ProcessReplay_Mac["CAPTURE_PROCESS_REPLAY"]
        Validate_LLM --> ProcessReplay_LLM["CAPTURE_PROCESS_REPLAY"]
    end
```

Sources: [.github/workflows/benchmark.yml:1-123](), [.github/actions/setup-tinygrad/action.yml:1-58]()

---

## Hardware Test Environments

Benchmarks execute on specific hardware runners to fully utilize device capabilities and validate target device performance.

| Job Name          | Hardware Platform       | Devices Tested              | Use Cases and Notables                              |
|-------------------|------------------------|----------------------------|----------------------------------------------------|
| `llmbenchmark`    | Mac M2/M3, Tinybox      | `METAL`, `AMD`, `NV`       | LLaMA 3.2 (3B), Qwen 3.8 (27B), Olmoe inference    |
| `cifarbenchmark`  | Mac M2/M3, Tinybox      | `METAL`, `AMD`, `NV`       | HLB-CIFAR10 training, includes HALF precision test |
| `mlperfbenchmark` | Tinybox (Linux)         | `AMD`, `NV`                | MLPerf training/inference benchmarks for ResNet, BERT |
| `testmacpytest`   | Mac Laptop              | `METAL`, `CPU`             | Quick regression-like tests simulating laptop usage|

The jobs use environment matrix variables to select devices and adjust runtime parameters. Resetting kernel modules and killing conflicting processes is done before runs via `extra/hcq/hcq_smi.py` commands (`cmd_insert_module`, `cmd_reset_devices`).

Sources: [.github/workflows/benchmark.yml:22-32](), [.github/workflows/benchmark.yml:84-97](), [.github/workflows/benchmark.yml:131-145](), [extra/hcq/hcq_smi.py:18-53]()

---

## Benchmark Categories

### 1. Model Inference and Training Benchmarks

These tests run full model inference and training workloads, measuring time and validating throughput or accuracy targets. Key environment variables control the benchmark logs and runtime assertions, such as `BENCHMARK_LOG` and `ASSERT_MIN_STEP_TIME`.

| Model / Task    | Script                                 | Performance Constraint Example                         |
|-----------------|--------------------------------------|-------------------------------------------------------|
| LLaMA 3.2 3B    | `tinygrad.llm` (via `llmbenchmark`) | Uses `BENCHMARK_LOG=llama32_3b-f16`                    |
| Qwen 3.8 27B    | `tinygrad.llm` (via `llmbenchmark`) | Uses `BENCHMARK_LOG=qwen38_27b`                        |
| CIFAR-10        | `examples/hlb_cifar10.py`             | NV: 130 ms, AMD: 200 ms, METAL: 3000 ms for 10 steps  |
| CIFAR-10 (HALF) | `examples/hlb_cifar10.py`             | NV: 120 ms, AMD: 235 ms, METAL: 3000 ms               |

Sources: [.github/workflows/benchmark.yml:118-126](), [.github/workflows/benchmark.yml:164-171]()

---

### 2. Theoretical Performance Comparison (`speed_v_theoretical.py`)

The `test/external/speed_v_theoretical.py` script performs peak kernel benchmarking by timing optimized matrix multiplication and convolution kernels, then compares achieved compute and memory throughput against device theoretical peaks.

#### Core Implementation Details

- Uses the `TestKernelSpeed` unittest class in [test/external/speed_v_theoretical.py:11]() for various matmul and conv benchmarks.
- Tensors are initialized with random data in half precision (`dtype="half"`) inside a controlled context (`Context(BEAM=0, DEBUG=0)`) [test/external/speed_v_theoretical.py:13-15]() to enforce consistent kernel compilation.
- `_time_kernel` extracts the linearized kernel schedule (`schedule_linear`) from the scheduled tensor output, converts it to executable program code with `to_program`, and times its execution using `time_call` with cold caches cleared (`clear_l2=True`) [test/external/speed_v_theoretical.py:17-22]().
- `_compare` calculates:
  - TFLOPS = `(2 * M * N * K) / tm / 1e12` (operations per second) [test/external/speed_v_theoretical.py:54-56]()
  - GB/s = `(memory_bytes) / tm / 1e9` (memory bandwidth) [test/external/speed_v_theoretical.py:55-57]()
- Device-specific minimum targets for TFLOPS and GB/s are asserted (different thresholds for AMD and NV) [test/external/speed_v_theoretical.py:30-44]().

```mermaid
graph LR
  subgraph "TestKernelSpeed_Execution"
    TKSTest["TestKernelSpeed"] --> _time_kernel["_time_kernel_Function"]
    _time_kernel --> time_call["time_call_RealizeEngine"]
  end 

  subgraph "Metrics_Calculation"
    time_call --> TFLOPS["TFLOPS_Calculation"]
    time_call --> GBS["Bandwidth_GBS_Calculation"]
    TFLOPS --> _compare["_compare_AssertMethod"]
    GBS --> _compare
  end

  subgraph "Hardware_Targets"
    _compare --> DeviceNV["NV_Thresholds"]
    _compare --> DeviceAMD["AMD_Thresholds"]
  end
```

Sources: [test/external/speed_v_theoretical.py:11-59]()

---

### 3. Matrix Multiplication Peak Performance (GEMM Benchmarking)

The `extra/gemm/` directory contains benchmark scripts and custom kernels for GEMM operations and related math instruction peak measurement.

#### Simple GEMM Benchmark: `simple_matmul.py`

- Accepts environment variables to configure input/output types (`HALF`, `BFLOAT16`, `FP8E4M3`, etc.) and matrix shapes (`N`, `M`, `K`) [extra/gemm/simple_matmul.py:8-18]().
- Executes multiple iterations of matrix multiplication and checks numerical correctness against NumPy reference results at specified tolerances [extra/gemm/simple_matmul.py:36-50]().
- Supports checking if hardware tensor cores (TC) are triggered in compiled kernels for accelerated execution paths via `OptOps.TC` assertions [extra/gemm/simple_matmul.py:41-45]().

#### AMD Hand-Tuned Kernels: `amd_asm_matmul.py`

- Implements a hand-optimized RDNA3 128x128 matmul kernel with a carefully balanced `ACC_GRID` and nuanced `FMAC_PATTERN` to maximize register file bank utilization and throughput [extra/gemm/amd_asm_matmul.py:1-115]().
- Defines named VGPR and SGPR registers corresponding to matrix tiles and accumulators [extra/gemm/amd_asm_matmul.py:30-67]().

#### MmaPeak Tooling (`extra/mmapeak/mmapeak.py`)

- Defines a loop instruction `repeat` that wraps a target instruction in a loop with counters and compare/branch instructions (`s_sub_u32`, `s_cmp_lg_i32`, `s_cbranch_scc1`), to repeatedly issue a single instruction at high throughput [extra/mmapeak/mmapeak.py:20-25]().
- Measures raw instruction peak throughput, such as WMMA/MFMA, on AMD hardware (`gfx1100`, `gfx1201`, `gfx950`) [extra/mmapeak/mmapeak.py:58-112]().

Sources: [extra/gemm/simple_matmul.py:1-57](), [extra/gemm/amd_asm_matmul.py:1-139](), [extra/mmapeak/mmapeak.py:1-112]()

---

## ONNX Backend and Model Benchmarking

The tinygrad project provides an ONNX lowering pathway via `tinygrad/nn/onnx.py` which enables running ONNX models fully on tinygrad tensors. This pathway is used for benchmarking framework interoperability, functional validation, and performance comparison.

Key implementation points:
- `OnnxPBParser` implements a buffered Protobuf parser supporting `ModelProto`, `GraphProto`, and `TensorProto` directly in Python.
- `OnnxRunner` lowers ONNX model nodes to tinygrad tensor operations and executes them through `TinyJit`.
- The `examples/openpilot/compile3.py` script benchmarks the compilation and execution of openpilot vision models loaded via this system [test/external/external_benchmark_op_conv.py:12-99]().

### ONNX Lowering and Benchmarking Flow

```mermaid
graph TD
  OnnxPBParser["OnnxPBParser_Parser"] --> ModelProtoDict["Parsed_ModelProto"]
  ModelProtoDict --> OnnxRunner["OnnxRunner_Execution"]
  OnnxRunner --> TinygradGraph["Tinygrad_Computation_Graph"]
  TinygradGraph --> TinyJit["TinyJit_Engine"]
  TinyJit --> OptimizedRunner["run_linear_Engine"]
  OptimizedRunner --> Validation["Output_Validation_and_Profiling"]
```

Sources: [tinygrad/nn/onnx.py:1-137](), [test/external/external_benchmark_op_conv.py:84-99]()

---

## Process Replay Validation

To guarantee reproducibility and regression tracking, the benchmarking workflows enable process replay capture (`CAPTURE_PROCESS_REPLAY=1`) [.github/workflows/benchmark.yml:5](). This mechanism records the exact kernel compilation and dataflow for the benchmark run, allowing re-execution and comparison to prevent performance regressions or correctness errors.

- Replay state is reset prior to benchmark runs by `test/external/process_replay/reset.py` [.github/workflows/benchmark.yml:116]().
- The process replay artifact is validated automatically via the GitHub Actions `process-replay` action [.github/workflows/benchmark.yml:122]().

Sources: [.github/workflows/benchmark.yml:1-123]()

---

## Summary Diagram: Performance Benchmarking Ecosystem

```mermaid
graph LR
  subgraph "GitHub_Actions_Workflows"
    BenchmarkWorkflow["benchmark_yml_Workflow"]
  end

  subgraph "Benchmark_Scripts_and_Tools"
    SpeedTheoretical["speed_v_theoretical_py"]
    SimpleGemm["simple_matmul_py"]
    AMDAsmGemm["amd_asm_matmul_py"]
    MMAPeak["mmapeak_py"]
  end

  subgraph "Hardware_Devices"
    MetalDevice["Metal_Device"]
    AMDDevice["AMD_Device"]
    NVDevice["NV_Device"]
  end

  subgraph "CI_Validation_and_Logging"
    ProcessReplay["ProcessReplay_Module"]
    BenchmarkLogs["BenchmarkLogs"]
    PerfValidation["Performance_Threshold_Validation"]
  end

  BenchmarkWorkflow -->|Runs| SpeedTheoretical
  BenchmarkWorkflow -->|Runs| SimpleGemm
  BenchmarkWorkflow -->|Runs| AMDAsmGemm
  BenchmarkWorkflow -->|Runs| MMAPeak

  SpeedTheoretical -->|Measures Runtime| MetalDevice
  SpeedTheoretical -->|Measures Runtime| AMDDevice
  SpeedTheoretical -->|Measures Runtime| NVDevice

  SimpleGemm -->|Runs on| MetalDevice
  SimpleGemm -->|Runs on| AMDDevice
  SimpleGemm -->|Runs on| NVDevice

  AMDAsmGemm -->|Runs on| AMDDevice
  MMAPeak -->|Runs on| AMDDevice

  BenchmarkWorkflow --> ProcessReplay
  BenchmarkWorkflow --> BenchmarkLogs
  BenchmarkLogs --> PerfValidation
  PerfValidation --> BenchmarkWorkflow
```

Sources: [.github/workflows/benchmark.yml](), [test/external/speed_v_theoretical.py](), [extra/gemm/simple_matmul.py](), [extra/gemm/amd_asm_matmul.py](), [extra/mmapeak/mmapeak.py]()

---

# Page: Custom Kernel Libraries and Optimization Strategies

# Custom Kernel Libraries and Optimization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI350X/dev_run_fa.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI350X/dev_run_fa.sh)
- [examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI350X/run_and_time.sh](examples/mlperf/training_submission_v6.0/tinycorp/benchmarks/bert/implementations/tinybox_8xMI350X/run_and_time.sh)
- [extra/gemm/amd_copy_matmul.py](extra/gemm/amd_copy_matmul.py)
- [extra/gemm/amd_uop_matmul.py](extra/gemm/amd_uop_matmul.py)
- [extra/gemm/metal_uop_matmul.py](extra/gemm/metal_uop_matmul.py)
- [extra/gemm/mi350x_uop_matmul.py](extra/gemm/mi350x_uop_matmul.py)
- [extra/gemm/mi350x_uop_matmul_2.py](extra/gemm/mi350x_uop_matmul_2.py)
- [extra/gemm/moe_gemm.py](extra/gemm/moe_gemm.py)
- [extra/gptoss_kernels/combine/__init__.py](extra/gptoss_kernels/combine/__init__.py)
- [extra/gptoss_kernels/combine/forward.cpp](extra/gptoss_kernels/combine/forward.cpp)
- [extra/gptoss_kernels/combine/input_backward.cpp](extra/gptoss_kernels/combine/input_backward.cpp)
- [extra/gptoss_kernels/combine/input_quantize_backward.cpp](extra/gptoss_kernels/combine/input_quantize_backward.cpp)
- [extra/gptoss_kernels/combine/weights_backward.cpp](extra/gptoss_kernels/combine/weights_backward.cpp)
- [extra/gptoss_kernels/dispatch/__init__.py](extra/gptoss_kernels/dispatch/__init__.py)
- [extra/gptoss_kernels/dispatch/gather.cpp](extra/gptoss_kernels/dispatch/gather.cpp)
- [extra/gptoss_kernels/dispatch/inverse.cpp](extra/gptoss_kernels/dispatch/inverse.cpp)
- [extra/gptoss_kernels/quantize_mxfp8/__init__.py](extra/gptoss_kernels/quantize_mxfp8/__init__.py)
- [extra/gptoss_kernels/rmsnorm/__init__.py](extra/gptoss_kernels/rmsnorm/__init__.py)
- [extra/gptoss_kernels/rmsnorm/fast_final_denom.cpp](extra/gptoss_kernels/rmsnorm/fast_final_denom.cpp)
- [extra/gptoss_kernels/rmsnorm/rmsnorm_mul_bwd.cpp](extra/gptoss_kernels/rmsnorm/rmsnorm_mul_bwd.cpp)
- [extra/gptoss_kernels/rmsnorm/rmsnorm_mul_quantize_mxfp8.cpp](extra/gptoss_kernels/rmsnorm/rmsnorm_mul_quantize_mxfp8.cpp)
- [extra/gptoss_kernels/rmsnorm/rmsnorm_mul_quantize_mxfp8_bwd.cpp](extra/gptoss_kernels/rmsnorm/rmsnorm_mul_quantize_mxfp8_bwd.cpp)
- [extra/gptoss_kernels/router_topk/forward.cpp](extra/gptoss_kernels/router_topk/forward.cpp)
- [extra/gptoss_kernels/router_topk/weight_backward.cpp](extra/gptoss_kernels/router_topk/weight_backward.cpp)
- [extra/gptoss_kernels/transpose_requantize/__init__.py](extra/gptoss_kernels/transpose_requantize/__init__.py)
- [extra/gptoss_kernels/transpose_requantize/transpose_requantize.cpp](extra/gptoss_kernels/transpose_requantize/transpose_requantize.cpp)
- [extra/llama_kernels/__init__.py](extra/llama_kernels/__init__.py)
- [extra/llama_kernels/rmsnorm/__init__.py](extra/llama_kernels/rmsnorm/__init__.py)
- [extra/thunder/amd/fa.py](extra/thunder/amd/fa.py)
- [extra/thunder/amd/fa_bwd_causal.cpp](extra/thunder/amd/fa_bwd_causal.cpp)
- [extra/thunder/amd/fa_bwd_post.cpp](extra/thunder/amd/fa_bwd_post.cpp)
- [extra/thunder/amd/fa_bwd_pre.cpp](extra/thunder/amd/fa_bwd_pre.cpp)
- [extra/thunder/amd/fa_fwd_causal.cpp](extra/thunder/amd/fa_fwd_causal.cpp)
- [extra/thunder/amd/fa_fwd_causal_d64.cpp](extra/thunder/amd/fa_fwd_causal_d64.cpp)
- [extra/thunder/amd/fa_fwd_causal_d64_window.cpp](extra/thunder/amd/fa_fwd_causal_d64_window.cpp)
- [extra/thunder/amd/grouped_mxfp8_gemm.cpp](extra/thunder/amd/grouped_mxfp8_gemm.cpp)
- [extra/thunder/amd/grouped_mxfp8_wgrad.cpp](extra/thunder/amd/grouped_mxfp8_wgrad.cpp)
- [extra/thunder/amd/include/utils.cpp](extra/thunder/amd/include/utils.cpp)
- [extra/thunder/tiny/fa.py](extra/thunder/tiny/fa.py)
- [extra/thunder/tiny/tk/__init__.py](extra/thunder/tiny/tk/__init__.py)
- [extra/thunder/tiny/tk/group.py](extra/thunder/tiny/tk/group.py)
- [extra/thunder/tiny/tk/kernel.py](extra/thunder/tiny/tk/kernel.py)
- [extra/thunder/tiny/tk/tiles.py](extra/thunder/tiny/tk/tiles.py)
- [extra/thunder/tiny/visualize_tile.py](extra/thunder/tiny/visualize_tile.py)
- [test/null/test_dtype_weak.py](test/null/test_dtype_weak.py)
- [test/testextra/test_tk.py](test/testextra/test_tk.py)

</details>



This page provides a comprehensive technical overview of the custom kernel libraries and advanced optimization strategies in `tinygrad`. It covers automated BEAM search, heuristic kernel search, hardware tensor core utilization, the Thunder and ThunderKittens-style tile DSL (`extra/thunder/`), and handwritten Flash Attention, GEMM, and Mixture-of-Experts (MoE) kernels targeting AMD, CUDA, and Metal architectures. Additionally, it details specialized kernel suites like `extra/gptoss_kernels` and `extra/llama_kernels`.

---

## 1. Overview of Kernel Optimization Strategies

tinygrad employs a multi-tiered approach to kernel optimization:
- **Automated BEAM Search:** Systematic space exploration using multiprocessing to empirically time kernel variants and find optimal loop transformations and optimizations [tinygrad/codegen/opt/search.py:1-135]().
- **Hand-Coded Heuristics:** Rule-based optimization engines that map common shapes and operations to specialized transforms like upcasts, unrolls, tensor core splits, and axis grouping [tinygrad/codegen/opt/heuristic.py:1-102]().
- **Thunder DSL (`extra/thunder/`):** A Python-based tile domain-specific language providing abstractions for thread groups, shared memory tiles (`ST`), register tiles (`RT`), and vector tiles (`RV`) [extra/thunder/tiny/tk/kernel.py:19-113](), [extra/thunder/tiny/tk/group.py:1-166](), [extra/thunder/tiny/tk/tiles.py:90-150]().
- **Handwritten & Specialized Kernels:** Low-level C++ and HIP/PTX/Metal kernels for Flash Attention, grouped MXFP8 matrix multiplication, RMSNorm, and MoE routing located in `extra/thunder/amd/`, `extra/gptoss_kernels/`, and `extra/gemm/` [extra/thunder/amd/fa.py:1-115](), [extra/gptoss_kernels/rmsnorm/__init__.py:1-106](), [extra/gemm/amd_uop_matmul.py:1-142]().

Sources: 
[tinygrad/codegen/opt/search.py:1-135](), 
[tinygrad/codegen/opt/heuristic.py:1-102](), 
[extra/thunder/tiny/tk/kernel.py:19-113](), 
[extra/thunder/tiny/tk/group.py:1-166]()

---

## 2. BEAM Search and Heuristic Kernel Search

### BEAM Search Architecture

BEAM search explores the optimization action space (`OptOps`) for UOp AST graphs. Given an initial kernel, it generates candidate children states by applying loop splits, upcasts, and tensor core bindings, compiles them via multiprocessing worker pools, times execution, and prunes sub-optimal branches. Persistent caching keyed by AST hash prevents redundant compilation.

```mermaid
graph TD
    Start["Kernel UOp AST"] --> Gen["Generate Opts: tinygrad/codegen/opt/search.py"]
    Gen --> Compile["Compile Candidate Kernels (multiprocessing.Pool)"]
    Compile --> Time["Time Execution and Early Stop"]
    Time --> Score["Score and Filter Candidate Pool"]
    Score --> NextIter{"More Iterations?"}
    NextIter -->|Yes| Gen
    NextIter -->|No| Best["Select Optimal Kernel AST"]
```
Sources: [tinygrad/codegen/opt/search.py:1-135]()

### Heuristic Optimization Engine

The heuristic module inspects shape properties and patterns (such as GEMM, reduction-heavy layers, or small-batch matrix-vector products) to apply deterministic loop transformations. If `USE_TC` is active and reduction axes align, `OptOps.TC` is injected to target tensor core instructions [tinygrad/codegen/opt/heuristic.py:1-102]().

Sources: [tinygrad/codegen/opt/heuristic.py:1-102](), [tinygrad/codegen/opt/postrange.py:100-130]()

---

## 3. Tensor Cores and WMMA Architecture

Hardware tensor cores and WMMA (Wave Matrix Multiply-Accumulate) instructions provide high-throughput matrix operations. 

- **Mapping to UOp:** The scheduler maps `OptOps.TC` onto UOp graphs, breaking down dimensions into `(M, N, K)` blocks matching instructions like `UOp.wmma` [extra/thunder/tiny/tk/group.py:71-100](), [extra/gemm/amd_copy_matmul.py:71-84]().
- **Thread Block Tiling:** Thread groups cooperate to load blocks from global memory into local/shared memory (`AddrSpace.LOCAL`), transpose or swizzle them to avoid bank conflicts, load them into registers (`AddrSpace.REG`), and execute `UOp.wmma` [extra/gemm/amd_uop_matmul.py:37-116](), [extra/gemm/mi350x_uop_matmul.py:51-145]().

```mermaid
graph TD
    CodeSpace1["Global Memory (AddrSpace.GLOBAL)"] -->|"load_to_locals()"| CodeSpace2["Local / Shared Memory (AddrSpace.LOCAL)"]
    CodeSpace2 -->|"copy / swizzle"| CodeSpace3["Register Tiles (AddrSpace.REG)"]
    CodeSpace3 -->|"UOp.wmma()"| CodeSpace4["Matrix Accumulator Registers"]
    CodeSpace4 -->|"Epilogue Store"| CodeSpace1
```
Sources: [extra/gemm/amd_uop_matmul.py:37-116](), [extra/gemm/mi350x_uop_matmul.py:51-145](), [extra/thunder/tiny/tk/group.py:71-100]()

---

## 4. Thunder and ThunderKittens Tile DSL (`extra/thunder/`)

The `extra/thunder/` framework implements a Python-based tile Domain Specific Language inspired by ThunderKittens, allowing precise control over warps, shared memory layouts, and register tiles.

### Core Classes and Data Flow

```mermaid
graph TD
    KernelClass["Kernel (extra/thunder/tiny/tk/kernel.py)"] -->|"manages grid & threads"| GroupClass["Group / Warp (extra/thunder/tiny/tk/group.py)"]
    KernelClass -->|"allocates"| TileGL["GL (Global Tile)"]
    KernelClass -->|"allocates"| TileST["ST (Shared Memory Tile)"]
    KernelClass -->|"allocates"| TileRT["RT (Register Tile)"]
    GroupClass -->|"executes"| MMA["mma_AB(), mma_AtB(), mma_ABt()"]
    GroupClass -->|"transfers"| TileST
    GroupClass -->|"transfers"| TileRT
```

- **`Kernel` (`extra/thunder/tiny/tk/kernel.py`)**: Manages grid dimensions (`blockIdx_x/y/z`), thread indices (`threadIdx_x`), range stacks, and slot allocators for global, shared, and register spaces [extra/thunder/tiny/tk/kernel.py:19-113]().
- **`Group` (`extra/thunder/tiny/tk/group.py`)**: Represents a warp or group of warps, providing primitive operations like `clear()`, `copy()`, `transpose()`, and `mma_AB()` [extra/thunder/tiny/tk/group.py:10-166]().
- **Tile Abstractions (`extra/thunder/tiny/tk/tiles.py`)**: `GL`, `ST`, `RT`, and `RV` provide typed tile wrappers supporting row-major or column-major layouts (`TileLayout.ROW`, `TileLayout.COL`) and swizzled base shapes (`STBaseShape`) [extra/thunder/tiny/tk/tiles.py:90-186]().

Sources: [extra/thunder/tiny/tk/kernel.py:19-113](), [extra/thunder/tiny/tk/group.py:1-166](), [extra/thunder/tiny/tk/tiles.py:90-186](), [test/testextra/test_tk.py:24-126]()

---

## 5. Handwritten Flash Attention, GEMM, and MoE Kernels

### Flash Attention

Flash Attention kernels are implemented in `extra/thunder/amd/fa.py` and `extra/thunder/tiny/fa.py`, utilizing fused QKV RoPE forward and backward passes [extra/thunder/amd/fa.py:20-65](), [extra/thunder/tiny/fa.py:24-150]().
- Organizes threadblocks across sequence chunks and attention heads.
- Computes online softmax reductions (`col_reduce`), causal masking (`is_causal`), and scaling vectors entirely within register tiles before writing back to global memory [extra/thunder/tiny/fa.py:87-143]().
- Integrates with C++ custom HIP kernels via `HIPCCCompiler` for complex backward passes [extra/thunder/amd/fa.py:51-65]().

### GEMM Implementations

Several high-performance matrix multiplication engines exist as reference custom kernels:
- `extra/gemm/amd_copy_matmul.py`: Implements block-128x128 GEMM with LDS (local data share) buffering, explicit transpose/copy steps, and optional WMMA tensor core usage on RDNA/CDNA architectures [extra/gemm/amd_copy_matmul.py:40-107]().
- `extra/gemm/amd_uop_matmul.py`: Features `hand_spec_kernel3`, managing global-to-local and local-to-register staging with explicit loop unrolling and accumulator updates [extra/gemm/amd_uop_matmul.py:37-116]().
- `extra/gemm/mi350x_uop_matmul.py`: Tailored for MI350X hardware cores, exploiting 16x16x32 MFMA instructions and warpgroups [extra/gemm/mi350x_uop_matmul.py:13-145]().

### Mixture-of-Experts (MoE) and LLM Kernels

Specialized kernels in `extra/gptoss_kernels/` and `extra/llama_kernels/` provide optimized routines for LLMs:
- **RMSNorm & Quantization:** Fused RMSNorm, linear projection, and MXFP8/MXFP4 quantization passes (`extra/gptoss_kernels/rmsnorm/__init__.py`) [extra/gptoss_kernels/rmsnorm/__init__.py:12-73]().
- **MoE Combine & Routing:** Custom grouped GEMM kernels (`extra/gemm/moe_gemm.py`) and dispatcher combine kernels (`extra/gptoss_kernels/combine/__init__.py`) handling token routing and gradient backpropagation across multiple experts [extra/gptoss_kernels/combine/__init__.py:6-64](), [extra/gemm/moe_gemm.py:30-68]().

Sources: 
[extra/thunder/amd/fa.py:1-115](), 
[extra/thunder/tiny/fa.py:24-150](), 
[extra/gemm/amd_copy_matmul.py:40-107](), 
[extra/gemm/amd_uop_matmul.py:37-116](), 
[extra/gemm/mi350x_uop_matmul.py:51-145](), 
[extra/gptoss_kernels/rmsnorm/__init__.py:12-73](), 
[extra/gptoss_kernels/combine/__init__.py:6-64](), 
[extra/gemm/moe_gemm.py:30-68]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/null/test_attention.py](test/null/test_attention.py)
- [test/null/test_dtype_spec.py](test/null/test_dtype_spec.py)
- [test/null/test_linearizer_rewrite.py](test/null/test_linearizer_rewrite.py)
- [test/null/test_tensor.py](test/null/test_tensor.py)
- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/dtype.py](tinygrad/dtype.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/mixin/dtype.py](tinygrad/mixin/dtype.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout tinygrad. It serves as a technical reference for navigating the relationship between mathematical abstractions and their implementation in code.

---

## 1. Core Abstractions

### Tensor
The primary user-facing class in tinygrad. A `Tensor` represents a multi-dimensional array with potential lazy computation. Internally, a `Tensor` wraps a `UOp` (Unified Operation) graph node which describes the computation needed to produce the tensor's data without immediately executing it. Actual data is stored in `Buffer` objects upon realization. Gradients are also tracked if autograd is used [tinygrad/tensor.py:10-13]().

### UOp (Unified Operation)
A universal intermediate representation (IR) building block of tinygrad. Each node in the computation graph is a `UOp` representing operations like ALU computations, memory LOAD/STORE, REDUCE operations, RANGE loops, WMMA tensor cores, CALLs, and PROGRAMs. `UOp` graphs form DAGs with deduplication to ensure that equivalent computations share nodes [tinygrad/uop/ops.py:17-127]().

### Buffer
A `Buffer` is a concrete memory allocation residing on a hardware device. It manages allocation, deallocation, and lifetime of device memory holding tensor data or intermediate results. Buffers can wrap preallocated memory or lazily allocate on demand [tinygrad/device.py:110-128](). Multi-device operations use `MultiBuffer` [tinygrad/device.py:97-105]().

### Device
An abstraction representing a hardware backend such as AMD, NVIDIA, Metal, CUDA, CPU, DSP, or WebGPU. The `Device` singleton manages all devices available in the environment, opening runtimes dynamically by importing their implementation modules (e.g., `ops_amd.py`, `ops_nv.py`) [tinygrad/device.py:22-63]().

Sources:
- [tinygrad/tensor.py:10-13]()
- [tinygrad/uop/ops.py:17-127]()
- [tinygrad/device.py:22-128]()

---

## 2. Domain Terms and Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **sint** | "Symbolic Int". An integer-like type that may be a Python `int` or a symbolic value represented by a `UOp`. Used for dynamic shapes and symbolic computation. | [tinygrad/uop/ops.py:74-75]() |
| **Realize** | The process of executing a `UOp` graph and storing the result into an allocated `Buffer`. Triggers computation on the hardware backend. | [tinygrad/engine/realize.py:9-9]() |
| **Lazy** | Execution model where tensor operations build a `UOp` graph without immediate data movement or computation. Execution happens only upon realization. | [tinygrad/tensor.py:19-20]() |
| **Movement Op** | Operations that modify the interpretation of tensor data without copying memory (e.g., `Reshape`, `Permute`, `Expand`, `Pad`, `Shrink`, `Flip`). | [tinygrad/schedule/rangeify.py:12-13]() |
| **HCQ (Hardware Command Queue)** | A low-level abstraction for pushing command packets directly to hardware GPUs or accelerators. Supports AMD PM4, NVIDIA QMD, Qualcomm PM commands. | [tinygrad/runtime/support/hcq2.py:6-32]() |
| **BEAM** | A heuristic search technique used during kernel optimization for exploring combinations of upcasts, vectorization, and unrolls to find low-cost compiled kernels. | [tinygrad/codegen/__init__.py:3-3]() |
| **Pattern Matcher** | Framework to match subgraphs of `UOp` graphs specified by `UPat` patterns and rewrite them via user-defined functions, enabling graph transforms and optimizations. | [tinygrad/uop/ops.py:10-10]() |
| **VIZ** | Visualization server used to display `UOp` graphs, steps of rewriting, kernel execution profiles, and timeline views for debugging. | [tinygrad/helpers.py:12-12]() |
| **JIT (Just In Time Compilation)** | System capturing groups of `UOp`s into a single compiled executable graph, enabling faster repeat execution of repeated workloads via `jit_lower`. | [tinygrad/engine/jit.py:24-37]() |
| **UPat** | Pattern language and object used for describing graph shapes in `UOp` pattern matching and graph rewrites. | [tinygrad/uop/ops.py:10-10]() |
| **rangeify** | The process of lowering tensor-level operations into loop-kernel form with explicit `RANGE` nodes, preparing for kernel generation and scheduling via `run_rangeify`. | [tinygrad/schedule/rangeify.py:11-11]() |
| **bufferize** | Allocation and substitution of concrete `Buffer` objects in place of abstract tensor ops inside the `UOp` computation graph. | [tinygrad/schedule/rangeify.py:11-11]() |
| **SQTT (Shader Query and Traversal Tool)** | AMD's GPU profiling tool integrated at runtime for tracing shader execution and performance counters. | [tinygrad/runtime/ops_amd.py:24-26]() |
| **TLSF (Two-Level Segregated Fit)** | Memory allocator used aggressively for efficient buffer allocation, minimizing fragmentation for GPU buffers. | [tinygrad/runtime/support/memory.py:1-1]() |
| **MXFP4** | A mixed precision floating-point data type (mixed exponent and mantissa bits), used for quantized low-bit datatypes in tensor computation. | [tinygrad/dtype.py:130-134]() |
| **weak dtypes** | DTypes with special priority used in early stages of IR graph construction (`weakint`, `weakfloat`). | [tinygrad/dtype.py:120-130]() |
| **AxisType** | Enum defining different levels of parallelism and axis categories for loops and ranges: `DEVICE`, `GLOBAL`, `LOCAL`, `WARP`, `WEAK`, `LOOP`, `UPCAST`. | [tinygrad/uop/ops.py:17-23]() |
| **process replay** | A testing and debugging mechanism that records and replays process-level operations and system calls to reproduce errors and validate results deterministically. | [.github/workflows/benchmark.yml:5-5]() |
| **tinybox** | Reference custom hardware platform used in continuous benchmarking and CI to measure performance and stability of tinygrad builds. | [.github/workflows/benchmark.yml:84-84]() |

Sources:
- [tinygrad/uop/ops.py:17-75]()
- [tinygrad/engine/realize.py:9-9]()
- [tinygrad/tensor.py:19-20]()
- [tinygrad/schedule/rangeify.py:11-13]()
- [tinygrad/runtime/support/hcq2.py:6-32]()
- [tinygrad/codegen/__init__.py:3-3]()
- [tinygrad/helpers.py:12-12]()
- [tinygrad/engine/jit.py:24-37]()
- [tinygrad/runtime/ops_amd.py:24-26]()
- [tinygrad/dtype.py:120-134]()
- [.github/workflows/benchmark.yml:5-84]()

---

## 3. Hardware Backend Specifics (AMD / NVIDIA)

### AMD (RDNA/CDNA)
- **PM4**: Packet format used to send commands to the AMD Graphics Command Processor. Encoded through software in `pkt3()` and `wreg()` functions [tinygrad/runtime/ops_amd.py:53-106]().
- **KFD (Kernel Fusion Driver)**: Linux kernel interface for managing AMD GPU kernels and memory [tinygrad/runtime/ops_amd.py:13-13]().
- **HWQueue (AMDComputeQueue)**: Handles command packet building and submission for AMD devices through PM4 packets, responsible for batching and synchronization [tinygrad/runtime/ops_amd.py:87-111]().

### NVIDIA (CUDA / NV)
- **GPFIFO**: General Purpose FIFO ring buffer used by NVIDIA GPUs for submitting command buffers [tinygrad/runtime/ops_nv.py:96-102]().
- **QMD (Queued Message Descriptor)**: Describes an individual GPU kernel launch. The `QMD` class provides fields and machinery to configure kernel dispatch parameters in the NV runtime [tinygrad/runtime/ops_nv.py:46-90]().
- **HWQueue (NVQueue)**: NVIDIA-specific hardware queue implementation managing ring buffers, semaphores, and kernel submission [tinygrad/runtime/ops_nv.py:103-118]().

Diagram: Hardware Command Queue Submission Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["Compute Kernel Launch"]
        NL2["Queue Packet Building"]
        NL3["Driver Submission"]
    end

    subgraph CodeEntitySpace
        HWQueue["tinygrad.runtime.support.hcq2.HWQueue"]
        AMDQueue["tinygrad.runtime.ops_amd.AMDComputeQueue"]
        NVQueue["tinygrad.runtime.ops_nv.NVQueue"]
        PM4["tinygrad.runtime.ops_amd.amd_push"]
        QMD["tinygrad.runtime.ops_nv.QMD"]
    end

    NL1 --> HWQueue
    HWQueue --> AMDQueue
    HWQueue --> NVQueue
    AMDQueue -- "encodes via PM4" --> PM4
    NVQueue -- "configures" --> QMD
```

Sources:
- [tinygrad/runtime/ops_amd.py:13-111]()
- [tinygrad/runtime/ops_nv.py:46-118]()
- [tinygrad/runtime/support/hcq2.py:58-62]()

---

## 4. Symbolic and Simplification

tinygrad uses symbolic analysis throughout the computation graph to optimize and verify programs.

- **vmin / vmax**: Symbolic minimum and maximum values a `UOp` can have, used for bounds checks, indexing validations, and simplifications [tinygrad/uop/ops.py:64-68]().
- **ssimplify**: Symbolic simplification method applied to `UOp` nodes to reduce expressions and canonicalize forms [tinygrad/uop/ops.py:94-94]().
- **Rangeify**: Conversion of tensor-level computations into kernel-level loops represented by `RANGE` UOps, enabling explicit loop boundaries and indices via `run_rangeify` [tinygrad/schedule/rangeify.py:11-13]().
- **PatternMatcher Passes**: Repeated application of rewrite rules on `UOp` graphs via pattern matchers (`PatternMatcher`) combined with `UPat` patterns [tinygrad/codegen/__init__.py:5-15]().

Sources:
- [tinygrad/uop/ops.py:64-94]()
- [tinygrad/schedule/rangeify.py:11-13]()
- [tinygrad/codegen/__init__.py:5-15]()

---

## 5. Bridging Natural Language to Code Entities

Diagram: Tensor Operation to Hardware Execution
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        T["Tensor Creation"]
        G["Lazy UOp Graph Construction"]
        S["Schedule Generation & Rangeify"]
        K["Kernel Optimization & Compilation"]
        H["Hardware Execution"]
    end

    subgraph CodeEntitySpace
        Tensor["tinygrad.tensor.Tensor"]
        UOp["tinygrad.uop.ops.UOp"]
        Rangeify["tinygrad.schedule.rangeify.run_rangeify"]
        Codegen["tinygrad.codegen.to_program"]
        Realize["tinygrad.engine.realize.run_linear"]
    end

    T --> Tensor
    Tensor -- "builds graph" --> UOp
    UOp -- "lowered by" --> Rangeify
    Rangeify -- "compiled via" --> Codegen
    Codegen -- "executed via" --> Realize
```

Sources:
- [tinygrad/tensor.py:10-13]()
- [tinygrad/uop/ops.py:17-127]()
- [tinygrad/schedule/rangeify.py:11-13]()
- [tinygrad/codegen/__init__.py:5-15]()
- [tinygrad/engine/realize.py:1-106]()