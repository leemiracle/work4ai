<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 4 Model Development · fetched 2026-11-17 -->

# Model Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/howtos/howto_torch2zml.md](docs/howtos/howto_torch2zml.md)
- [docs/learn/concepts.md](docs/learn/concepts.md)
- [docs/tutorials/write_first_model.md](docs/tutorials/write_first_model.md)
- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page provides a high-level overview of the complete model development lifecycle in ZML, guiding developers through the major stages from defining models to loading weights, compiling executables, running inference, and testing correctness. It introduces the principal abstractions and workflows, and links to child pages with detailed instructions for each phase.

## Overview

ZML separates concerns in the model development lifecycle to optimize usability and performance for large machine learning models. The process comprises stages that handle model structure definitions, metadata loading, compilation, buffer loading, and execution. This separation allows parallelization of compilation and weight loading, reducing startup latency.

The key stages are encapsulated in these child pages:

- **[Creating Models](#4.1)** — Writing model architectures as Zig structs with `zml.Tensor` fields and `forward` methods describing computation.
- **[Loading Models](#4.2)** — Loading weight metadata and tensor shapes efficiently using `zml.io.TensorStore` without loading raw data upfront.
- **[Model Compilation and Execution](#4.3)** — Compiling models via `zml.Compiler` or `platform.compile` to device-optimized executables, preparing arguments/results, and running inference calls.
- **[Testing Models](#4.4)** — Using `zml.testing` utilities to validate model implementations and compare outputs against references.
- **[Tokenization](#4.5)** — Integrating text tokenization systems like HuggingFace and SentencePiece for transformer models.

---

## End-to-End Model Development Pipeline

ZML's model lifecycle decouples *model structure* (shapes, computation graph) from the *data* (weights) to facilitate efficient compilation and loading.

```mermaid
graph TB
    subgraph Define["Define Model Structure"]
        ModelStruct["Zig struct (e.g., Mnist) [examples/mnist/mnist.zig:12-74]"]
        ForwardFn["forward() method describing computations [examples/mnist/mnist.zig:66-73]"]
    end

    subgraph LoadMetadata["Load Metadata & Shapes"]
        WeightFiles["Model weight files (.safetensors, PyTorch formats, GGUF)"]
        TensorRegistry["safetensors.TensorRegistry (index of tensors) [zml/safetensors.zig:87-88]"]
        TensorStore["io.TensorStore (view with tensor keys) [zml/io.zig:26-106]"]
        ModelInit["Model init with TensorStore view [examples/mnist/mnist.zig:90-93]"]
    end

    subgraph Compile["Compile Model to Executable"]
        CompileFunc["platform.compile or platform.compileFn [zml/platform.zig:100-110]"]
        Compiler["zml.Compiler (MLIR tracing and optimization) [zml/Compiler.zig:30-120]"]
        Exe["zml.Exe (compiled executable) [zml/exe.zig:16-80]"]
    end

    subgraph LoadBuffers["Load Buffers & Weights"]
        Loader["io.Loader (DMA chunked, parallel weight loading) [zml/io.zig:26-178]"]
        BufferizedModel["Bufferized(Model) with device buffers [examples/mnist/mnist.zig:45-63]"]
    end

    subgraph Execute["Execute Inference"]
        Args["exe.Args (input buffers) [zml/exe.zig:111-170]"]
        Results["exe.Results (output buffers) [zml/exe.zig:77-150]"]
        ExeCall["exe.call(args, results) [zml/exe.zig:145-168]"]
    end

    ModelStruct --> TensorRegistry
    ForwardFn --> CompileFunc
    WeightFiles --> TensorRegistry
    TensorRegistry --> TensorStore
    TensorStore --> ModelInit
    ModelInit --> CompileFunc
    CompileFunc --> Compiler
    Compiler --> Exe
    TensorStore --> Loader
    Loader --> BufferizedModel
    Exe --> Args
    Exe --> Results
    Args --> ExeCall
    Results --> ExeCall
    BufferizedModel --> ExeCall
```

---

## Key Abstractions and Data Types

ZML employs distinct representations at different lifecycle phases to optimize compilation and execution:

| Type | Purpose | Description | Code Reference |
|-------|---------|-------------|----------------|
| `zml.Shape` | Shape Metadata | Represents tensor dimensions and data types without holding data. Used for defining tensor layout. | [zml/shape.zig:17-100]() |
| `zml.Tensor` | Symbolic tensor | Represents compile-time tensor handles with known shape & operations; used in `forward` methods for graph tracing. | [zml/tensor.zig:20-106]() |
| `zml.io.TensorStore` | Model weight registry | Maps tensor IDs/names to their metadata and weight sources; used for lazy, parallel weight loading. | [zml/io.zig:26-178]() |
| `zml.Buffer` | Device memory buffer | Holds tensor data resident on accelerator hardware memory. Created during "bufferization" of models. | [zml/buffer.zig:1-100]() |
| `zml.Bufferized(T)` | Bufferized model struct | A mirror of a model struct `T` but with all `Tensor` fields replaced by `Buffer`s for inference execution. | [examples/mnist/mnist.zig:45-63]() |
| `zml.Exe` | Executable | Compiled model executable from MLIR tracing, ready for inference calls against device buffers. | [zml/exe.zig:16-80]() |
| `zml.Exe.Arguments` and `zml.Exe.Results` | I/O Container | Typed containers holding input and output buffers respectively for calling executables. | [zml/exe.zig:111-170]() |

---

## Stage-By-Stage Workflow

### 1. Define Model Structure

Developers author models as standard Zig structs representing neural networks with `zml.Tensor` fields for weights and parameters, and `forward` methods describing the tensor computations.

These structs closely mirror the conceptual architecture of the model (e.g., layers, submodules), making code expressive and type safe.

Example: a simple MNIST inference model composed of two linear layers with ReLU:

```zig
const Mnist = struct {
    fc1: Layer,
    fc2: Layer,

    const Layer = struct {
        weight: zml.Tensor,
        bias: zml.Tensor,

        pub fn forward(self: Layer, input: zml.Tensor) zml.Tensor {
            return self.weight.dot(input, .d).add(self.bias).relu().withTags(.{.d});
        }
    };

    pub fn forward(self: Mnist, input: zml.Tensor) zml.Tensor {
        var x = input.flatten().convert(.f32).withTags(.{.d});
        x = self.fc1.forward(x);
        x = self.fc2.forward(x);
        return x.argMax(0).indices.convert(.u8);
    }
};
```

See [Creating Models](#4.1) for hands-on tutorials on writing models in Zig.

Sources: [examples/mnist/mnist.zig:12-30](), [zml/nn.zig:16-91]()

---

### 2. Load Model Metadata and Shapes

Loading shapes is decoupled from loading actual tensor weight data. At startup, it is essential to parse model metadata that describes shapes and layout for constructing `zml.Tensor` model structs to enable compilation.

- `safetensors.TensorRegistry` parses `.safetensors` index files describing tensor keys and shapes.
- `io.TensorStore` provides a structured view into the tensor registry, allowing construction of symbolic tensor models referencing weight metadata.
- Model structs are initialized with TensorStore views to set up symbolic tensors with shape and layout.

This design allows compilation to proceed while weights are loaded asynchronously from storage or remote sources.

Example: loading metadata and initializing the MNIST model:

```zig
var registry = try zml.safetensors.TensorRegistry.fromPath(allocator, io, "model.safetensors");
defer registry.deinit();

var store = zml.io.TensorStore.fromRegistry(allocator, &registry);
defer store.deinit();

const mnist_model = Mnist.init(store.view());
```

See [Loading Models](#4.2) for detailed implementation notes covering TensorStore, format detection, and parallel chunked loading.

Sources: [examples/mnist/mnist.zig:87-93](), [zml/safetensors.zig:80-90](), [zml/io.zig:26-178]()

---

### 3. Compile Model to Executable

Once the model struct representing computation is in place, the model's `forward` function is compiled to an executor optimized for the target platform:

- `platform.compile` or `platform.compileFn` trigger compilation tracing of the model's `forward` method using symbolic `zml.Tensor`s.
- The traced computation graph is converted into MLIR via the `zml.Compiler` abstraction.
- MLIR is lowered and optimized through to platform-specific executables via PJRT.
- The result is a `zml.Exe` executable object encapsulating native code and metadata for execution with device-resident buffers.

Example compilation snippet:

```zig
const exe = try platform.compile(allocator, io, mnist_model, .forward, .{input_tensor}, .{});
defer exe.deinit();
```

See [Model Compilation and Execution](#4.3) for full workflow, compilation options, and memory management strategies.

Sources: [examples/mnist/mnist.zig:95-107](), [zml/exe.zig:13-62]()

---

### 4. Load Buffers and Weights on Device

The compiled executable requires actual data buffers representing model weights in device memory:

- `io.Loader` coordinates asynchronous loading of raw weights into accelerator memory buffers, often using DMA chunking and parallelism.
- The loader constructs `Bufferized(Model)` structs mirroring the original model but containing `zml.Buffer`s (device-resident tensors).
- Buffers are allocated on selected devices with appropriate memory kinds (device, host-pinned, etc.) for fast inference.

Example weight loading from a TensorStore into buffers:

```zig
var loader = try zml.io.Loader.init(allocator, platform, .default);
defer loader.deinit();

var buffers = try mnist_model.load(allocator, io, platform, &store);
defer Mnist.unloadBuffers(&buffers);
```

See [Loading Models](#4.2) for detailed loading mechanisms and buffer device placement.

Sources: [examples/mnist/mnist.zig:45-63](), [zml/io.zig:40-170]()

---

### 5. Execute Inference Calls

Using the `zml.Exe` and bufferized inputs:

- Create `exe.Arguments` for inputs and `exe.Results` for outputs matching the executable signatures.
- Set inputs buffers into arguments and call `exe.call` to run inference asynchronously.
- After execution, fetch outputs from `exe.Results` buffers back to host memory if needed.

Example inference call sequence:

```zig
var args = try exe.args(allocator);
defer args.deinit();

var results = try exe.results(allocator);
defer results.deinit();

args.set(.{ buffers, input_buffer });
exe.call(args, &results);

const output = results.get(zml.Buffer);
```

See [Model Compilation and Execution](#4.3) for comprehensive API usage and memory donation semantics.

Sources: [examples/mnist/mnist.zig:140-147](), [zml/exe.zig:111-170]()

---

## Common Patterns in Model Development

### Pattern 1: End-to-End Inference with a Model Struct

```mermaid
sequenceDiagram
    participant App as Application
    participant Reg as safetensors.TensorRegistry
    participant Store as io.TensorStore
    participant Plat as platform.Platform
    participant Exe as exe.Exe

    App->>Reg: Load model shapes from .safetensors [zml/safetensors.zig]
    Reg->>Store: Initialize TensorStore from registry [zml/io.zig]
    Store->>App: Provide symbolic tensors to initialize model struct
    App->>Plat: Compile model forward function [zml/platform.zig]
    Plat->>Exe: Return compiled executable
    App->>Store: Load weights into bufferized model via Loader
    App->>Exe: Prepare Arguments and Results
    App->>Exe: Call exe.call()
    Exe->>App: Return results buffers
```

This is the typical use-case in examples such as `examples/mnist/mnist.zig`.

Sources: [examples/mnist/mnist.zig:80-147](), [zml/io.zig:40-170](), [zml/exe.zig:110-170]()

---

### Pattern 2: Layer-by-Layer Porting and Testing

Porting from PyTorch or other frameworks involves:

- Exporting reference layer activations to `.safetensors`.
- Loading these tensors as a reference to compare against your ZML implementation.
- Using `zml.testing.expectClose` to validate numerical correctness of intermediate outputs.

See [Testing Models](#4.4) for utilities facilitating this process including auto-call wrappers for batch testing.

Sources: [zml/testing.zig:50-120]()

---

### Pattern 3: Functional Benchmarking of Individual Operations

Sometimes, compiling standalone functions (not full models) to measure performance or debug:

```zig
pub fn benchmark(a: zml.Tensor, b: zml.Tensor) zml.Tensor {
    return a.dot(b, .k).withPartitioning(.{ .m = .m, .n = .replicated });
}

// Compilation and execution
var exe = try platform.compileFn(allocator, io, benchmark, .{a, b}, .{ .shardings = &.{benchmark_sharding} });
```

Used in benchmarks such as `examples/benchmark/main.zig`.

Sources: [examples/benchmark/main.zig:7-60]()

---

## Summary of Child Pages

| Section | Description |
|---------|-------------|
| [Creating Models](#4.1) | Step-by-step tutorial on defining models in Zig, writing `forward` methods, and structuring code for ZML compilation. |
| [Loading Models](#4.2) | Detailed explanation of `TensorStore`, supported model weight formats, format detection, and asynchronous weight loading. |
| [Model Compilation and Execution](#4.3) | Comprehensive guide to compiling model code, managing executable arguments and results, buffer donation, and memory optimizations. |
| [Testing Models](#4.4) | Utilities and patterns for numerical correctness testing, including `expectClose`, `testLayer`, and CI integration. |
| [Tokenization](#4.5) | Documentation of tokenizer interfaces, HuggingFace Rust-backed tokenizers (IREE-based), SentencePiece bindings, and custom tokenizers. |

---

This structured approach helps ZML developers define high-performance, portable, and extensible ML models, from pure Zig code to hardware-accelerated execution with minimal latency between compilation and inference.

Sources:  
[examples/mnist/mnist.zig:12-157](), [zml/zml.zig:17-52](), [zml/io.zig:26-178](), [zml/exe.zig:16-180](), [zml/safetensors.zig:80-90](), [examples/benchmark/main.zig:1-100](), [zml/testing.zig:50-122]()

---

