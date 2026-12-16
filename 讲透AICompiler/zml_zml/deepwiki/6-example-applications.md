<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 6 Example Applications · fetched 2026-11-17 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/llm/chat.zig](examples/llm/chat.zig)
- [examples/llm/main.zig](examples/llm/main.zig)
- [examples/llm/models/common.zig](examples/llm/models/common.zig)
- [examples/llm/models/lfm2_tests.zig](examples/llm/models/lfm2_tests.zig)
- [examples/llm/models/llama_tests.zig](examples/llm/models/llama_tests.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page provides a high-level overview of the example applications included in the ZML repository. These examples demonstrate practical usage patterns for defining models, loading weights from various formats, compiling for hardware acceleration, and executing inference.

For detailed implementation guides, see the child pages:
- [MNIST, Benchmark, Sharding and IO Examples](#6.1) — Walkthrough of the smaller examples: MNIST digit classifier, the benchmark harness, the sharding demo, and the examples/io playground CLI.
- [LLM Inference Framework](#6.2) — Comprehensive guide to running LLMs via examples/llm: main.zig CLI, chat interface, common model utilities, prefill vs generation, streaming, and the Session/inference pattern.
- [Hugging Face Integration](#6.3) — Explain integration with Hugging Face Hub: downloading via bazel run //tools/hf, gated models and access tokens, path conventions, and the hf VFS backend for streaming weights.

---

## Overview

ZML ships with a variety of example applications to showcase its flexibility and performance across different AI workloads. These range from classic digit classification using simple MLPs to highly optimized large language model (LLM) inference pipelines leveraging distributed execution and multiple backends.

The examples share common patterns such as:
- Loading model weight metadata via `zml.safetensors.TensorRegistry`
- Mapping weights to model structs via `zml.io.TensorStore.View`
- Compiling functions to hardware-executable modules through `zml.Platform.compile` or `compileFn`
- Bufferizing weights and inputs for accelerated inference (`zml.mem.bufferize`, `zml.Buffer`)
- Using explicit or auto-selected sharding strategies with `zml.Sharding`
- Running inference and fetching results from buffers

This parent page introduces these examples at a high level and bridges the conceptual workflow with code entities, linking down to each example’s deep dive page.

---

## Available Examples

Below is a summary of key example applications:

| Example          | Usage                             | Description                     | Key Highlights                                  |
|------------------|---------------------------------|---------------------------------|------------------------------------------------|
| **MNIST**        | `bazel run //examples/mnist`     | Handwritten digit classification | Simple MLP, Safetensors weight loading, `argMax` digit recognition [examples/mnist/mnist.zig:12-73]() |
| **Benchmark**    | `bazel run //examples/benchmark` | Matrix multiplication performance | Explicit sharding, GFLOP/s reporting [examples/benchmark/main.zig:7-97]() |
| **Sharding Demo**| `bazel run //examples/sharding`  | Sharding mesh and manual computation demo | Mesh topologies, sharding partitioners, manualComputation example [examples/sharding/main.zig:14-205]() |
| **LLM**          | `bazel run //examples/llm`       | Large Language Model chat interface | Supports LLaMA, Qwen, LFM architectures, interactive REPL, streaming, prefill vs decode [examples/llm/main.zig:16-181]() |
| **LLM Tests**    | (see child pages)                | Per-model activation tests       | LLaMA, LFM2 validation with activation safetensors [examples/llm/models/llama_tests.zig:29-86](), [examples/llm/models/lfm2_tests.zig:31-134]() |

Hardware acceleration and multi-device execution are fully supported across these examples, with options to enable CUDA, ROCm, TPU, Metal, and others via Bazel build flags.

---

## Common Workflow Pattern

Most examples follow a consistent lifecycle bridging natural language AI concepts to concrete code modules:

### Execution Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph Setup
        InitPlatform["zml.Platform.auto()"]
        LoadRegistry["zml.safetensors.TensorRegistry.fromPath()"]
        InitTensorStore["zml.io.TensorStore.fromRegistry()"]
        InitModel["Model.init(store.view())"]
    end

    subgraph Compilation
        CompileFn["platform.compile() or compileFn()"]
        LoadBuffers["zml.io.Loader.load() and await()"]
    end

    subgraph Inference
        CreateInput["zml.Buffer.fromSlice()"]
        PrepareArgs["zml.Exe.args() and set()"]
        CallExecute["zml.Exe.call()"]
        FetchOutput["zml.Buffer.getValue() or await()"]
    end

    InitPlatform --> LoadRegistry
    LoadRegistry --> InitTensorStore
    InitTensorStore --> InitModel

    InitModel --> CompileFn
    CompileFn --> LoadBuffers

    LoadBuffers --> CreateInput
    CreateInput --> PrepareArgs
    PrepareArgs --> CallExecute
    CallExecute --> FetchOutput
```

This standard flow cleanly separates:
- Platform and input/output abstraction
- Model weight loading and bufferization
- Model compilation and executable creation
- Input preparation and inference execution

Sources: [examples/mnist/mnist.zig:96-156](), [examples/llm/main.zig:86-141](), [examples/benchmark/main.zig:24-80]()

---

## Core Example Architectures

### MNIST: Simple Fully Connected Network

- **Model**: Two dense layers with ReLU activation implemented as a Zig struct containing weights/bias tensors [examples/mnist/mnist.zig:12-37]().
- **Weights**: Loaded from `.safetensors` metadata using `TensorStore.View` creating tensors with correct shape and tags.
- **Inference**: Flattens input image tensor, passes through layers, applies `argMax` to classify digit index [examples/mnist/mnist.zig:66-73]().
- **Execution**: Compiles the forward function using the platform abstraction, loads weights into accelerator buffers, then runs inference with sample input.
- **Utility**: Prints digit image and recognized output on the console [examples/mnist/mnist.zig:159-183]().

---

### LLM Inference Framework

- **Scope**: Runs Transformer LLMs such as LLaMA, Qwen 3.5, and LFM2 from a unified command-line interface supporting local and remote weight loading [examples/llm/main.zig:16-181]().
- **Model Loading**: Uses VFS for local, Hugging Face, S3 or GCS storage; metadata loaded via `safetensors` registry and buffers loaded in parallel.
- **Compilation**: Separate compilation stages for prefill (prompt processing) and decode (token generation) phases.
- **Session Pattern**: Maintains persistent KV-cache and execution state for streaming generation [examples/llm/chat.zig:25-118]().
- **Interactive REPL**: Supports interactive chat with prompt history and real-time output streaming.
- **Attention Backend**: Supports multiple backends including FlashAttention, attnd network, CUDA kernels; auto-selects based on target platform.
- **Sharding and Partitioning**: Model tensors distributed over devices using `models.Shardings` for expert and model parallelism.
- **Sampling**: Token generation with configurable strategies like top-k sampling.

**LLM Example Component Mapping**

```mermaid
graph LR
    subgraph CodeEntities
        LM[LoadedModel: models.LoadedModel]
        CM[CompiledModel: models.CompiledModel]
        Chat[Chat Session: chat.Chat / models.Session]
        Tokenizer[zml.tokenizer.Tokenizer]
    end

    subgraph FunctionalRoles
        Conf[Model Config Parsing]
        Exec[Prefill & Decode Executables]
        State[KV-Cache & Context State]
        Loop[Token Generation Loop]
    end

    LM --> Conf
    CM --> Exec
    Chat --> State
    Chat --> Loop
    Tokenizer --> Loop
```

Sources: [examples/llm/main.zig:58-141](), [examples/llm/chat.zig:25-118]()

---

### Benchmark: Performance Measurement with Explicit Sharding

- Implements a large square matrix multiplication using dot product defined over explicitly sharded tensors.
- Defines sharding strategies for matrices on a logical mesh to demonstrate distributed workload [examples/benchmark/main.zig:29-38]().
- Measures execution time and calculates GFLOP/s to report performance metrics.
- Validates tensor creation with replicated and partitioned shardings [examples/benchmark/main.zig:80-96]().

---

### Sharding Demo: Mesh and Partitioning Exploration

- Demonstrates mesh topology creation, including a mock 3D torus mesh for distributed devices [examples/sharding/main.zig:113-138]().
- Defines a minimal model and applies explicit sharding annotations to tensor dimensions.
- Uses `manualComputation` to perform custom computations across sharded tensors.
- Command line options to set partitioning strategies (`shardy` vs `gspmd`) and mesh types (`auto` vs `mock`).

---

## Summary of Key Code Entities in Examples

| Entity                         | Role                                               | Location/Example Use                            |
|-------------------------------|----------------------------------------------------|-----------------------------------------------|
| `zml.Platform`                | Hardware abstraction, platform initialization       | [examples/mnist/mnist.zig:96]()                |
| `zml.safetensors.TensorRegistry` | Loads tensor metadata from safetensors files        | [examples/mnist/mnist.zig:87-88]()             |
| `zml.io.TensorStore.View`     | Maps weights to tensors accessible by name prefixes | [examples/mnist/mnist.zig:91-93]()             |
| `ModelStruct.init()`          | Instantiates model tensors using TensorStore.View   | [examples/mnist/mnist.zig:32-37]()             |
| `zml.io.Loader`               | Asynchronous load and transfer of weights to device | [examples/mnist/mnist.zig:49-56]()             |
| `zml.Exe`                    | Executable compiled from model functions            | [examples/mnist/mnist.zig:101-106], [examples/llm/main.zig:136-139]() |
| `zml.Buffer`                  | Contains input or output data on device memory      | [examples/mnist/mnist.zig:140]()               |
| `zml.Sharding`                | Defines how tensors are partitioned across devices  | [examples/benchmark/main.zig:29-31](), [examples/sharding/main.zig:196-201]() |
| `zml.tokenizer.Tokenizer`     | Tokenizes text to model token ids                    | [examples/llm/main.zig:133-134]()              |
| `models.LoadedModel`          | Parsed, weight-mapped model abstraction for LLMs   | [examples/llm/main.zig:121]()                   |

---

For detailed explanations and step-by-step walkthroughs of each example application, please refer to the respective child pages:

- [MNIST, Benchmark, Sharding and IO Examples](#6.1)
- [LLM Inference Framework](#6.2)
- [Hugging Face Integration](#6.3)

---

Sources:  
[examples/mnist/mnist.zig:1-157](), [examples/llm/main.zig:1-181](), [examples/llm/chat.zig:1-167](), [examples/benchmark/main.zig:1-97](), [examples/sharding/main.zig:1-205]()

---

