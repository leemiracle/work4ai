<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 2 Getting Started · fetched 2026-11-26 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [docs/build.md](docs/build.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [tools/server/CMakeLists.txt](tools/server/CMakeLists.txt)

</details>



This page serves as the entry point for new users of `llama.cpp`, providing a high-level introduction to installing and building the library, running your first inference, and configuring execution parameters [README.md:20-23](). It orients users to the ecosystem without exposing deep internal implementation details, linking directly to comprehensive child pages for each sub-topic.

For detailed build instructions across platforms and hardware backends, see [Installation and Building](#2.1). For command-line usage, HTTP servers, and examples, see [Basic Usage and Examples](#2.2). For tuning parameters, environment variables, and presets, see [Configuration and Parameters](#2.3).

Sources: [README.md:20-23]()

---

## What llama.cpp Provides

`llama.cpp` is a high-performance C/C++ library designed for efficient inference of large language models (LLMs) and vision-language models (VLMs) with minimal dependencies across diverse local and cloud hardware [README.md:20-24](). 

Key system capabilities include:
- **CPU Optimizations**: SIMD acceleration supporting AVX, AVX2, AVX512, and AMX on x86 architectures, ARM NEON on Apple Silicon, and vector extensions (RVV) on RISC-V [ggml/CMakeLists.txt:141-182]().
- **Hardware Acceleration Backends**: Native support for CUDA, Metal, Vulkan, HIP, SYCL, and other specialized accelerators via `ggml-backend` [ggml/src/ggml-backend-reg.cpp:115-174]().
- **Quantization Formats**: Integer quantization ranging from low-bit to 8-bit to drastically reduce memory usage and accelerate token throughput [docs/build.md:96-145]().
- **Hybrid Execution**: CPU+GPU split execution allowing models exceeding total VRAM capacity to run locally [docs/build.md:33-95]().
- **HTTP API Server**: An OpenAI-compatible REST server featuring streaming, batching, and an embedded Web UI [tools/server/CMakeLists.txt:43-78]().

Sources: [README.md:20-24](), [ggml/CMakeLists.txt:141-182](), [ggml/src/ggml-backend-reg.cpp:115-174](), [docs/build.md:33-95](), [tools/server/CMakeLists.txt:43-78]()

---

## System Overview: Connecting Natural Language Concepts to Code Entities

The following diagram illustrates how user-facing interfaces and binaries map directly to core codebase components and execution targets within `llama.cpp`:

```mermaid
---
title: "System Overview: Connecting Natural Language Concepts to Code Entities"
---
flowchart TD
    UserClient[""User/Client""]
    CliTool[""llama-cli (tools/cli/cli.cpp)""]
    ServerTool[""llama-server (tools/server/server.cpp)""]
    LibLlama[""libllama (src/llama.cpp)""]
    BackendReg[""Backend Registry (ggml/src/ggml-backend-reg.cpp)""]
    GgmlCore[""GGML Tensor Core (ggml/src/)""]
    GgufLoader[""GGUF Model Loader (gguf files)""]

    UserClient -->|""Command Line""| CliTool
    UserClient -->|""HTTP API / Web UI""| ServerTool
    CliTool -->|""Calls API""| LibLlama
    ServerTool -->|""Calls API""| LibLlama
    LibLlama -->|""Parses Model""| GgufLoader
    LibLlama -->|""Dispatches Ops""| BackendReg
    BackendReg -->|""Initializes Devices""| GgmlCore
    GgmlCore -->|""Executes Graph""| BackendReg
```

Sources: [README.md:20-51](), [ggml/src/ggml-backend-reg.cpp:115-174](), [tools/server/CMakeLists.txt:70-78]()

---

## Installation and Building

Building `llama.cpp` from source is managed via **CMake**, targeting standard release configurations and generating binaries in `build/bin` [CMakeLists.txt:1-49](), [docs/build.md:33-41](). A standard CPU build can be executed with:

```bash
cmake -B build
cmake --build build --config Release
```

For advanced configurations—such as enabling GPU backends (CUDA, Metal, Vulkan), cross-compiling using toolchain files in `cmake/`, or utilizing pre-built packages and the Nix flake—see [Installation and Building](#2.1).

Sources: [CMakeLists.txt:1-49](), [docs/build.md:33-41]()

---

## Basic Usage and Examples

Once built or installed, users can interact with models using various command-line tools and servers [README.md:43-51](). For example, downloading and running a model directly from Hugging Face can be accomplished via:

```bash
# Run interactive CLI session
llama-cli -hf ggml-org/Qwen3.5-0.8B-GGUF

# Launch OpenAI-compatible HTTP server
llama-server -hf ggml-org/Qwen3.5-0.8B-GGUF
```

The codebase contains numerous examples ranging from simple CMake targets to diffusion command-line utilities [examples/CMakeLists.txt:1-44](). For detailed instructions on running these tools, see [Basic Usage and Examples](#2.2).

Sources: [README.md:43-51](), [examples/CMakeLists.txt:1-44]()

---

## Request Lifecycle and Inference Flow

```mermaid
---
title: "Request Lifecycle and Inference Flow"
---
sequenceDiagram
    participant UserClient as ""User / HTTP Client""
    participant ToolExec as ""llama-cli / llama-server""
    participant LlamaContext as ""llama_context""
    participant LlamaBatch as ""llama_batch""
    participant GgmlBackend as ""ggml_backend_t""

    UserClient->>ToolExec: ""Send prompt or HTTP request""
    ToolExec->>LlamaContext: ""Tokenize input text (llama_tokenize)""
    ToolExec->>LlamaBatch: ""Assemble token batches (llama_batch)""
    ToolExec->>LlamaContext: ""Execute inference (llama_decode)""
    LlamaContext->>GgmlBackend: ""Compute tensor graph (ggml_graph_compute)""
    GgmlBackend-->>LlamaContext: ""Return logits and states""
    LlamaContext-->>ToolExec: ""Sample next token (llama_sampler_sample)""
    ToolExec-->>UserClient: ""Stream or return generated text""
```

Sources: [tools/server/CMakeLists.txt:5-32](), [common/CMakeLists.txt:54-132]()

---

## Configuration and Parameters

Runtime execution is configurable via command-line flags (e.g., `--ctx-size`, `--n-gpu-layers`, `--threads`), environment variables, and initialization settings [CMakeLists.txt:1-50](). These parameters control thread allocation, GPU offloading layers, batch processing limits, and sampling behaviors.

For a comprehensive breakdown of parameters, environment variables, and configuration files, see [Configuration and Parameters](#2.3).

Sources: [CMakeLists.txt:1-50]()

---

## Next Steps and Resources

| Topic | Child Page Link |
|---|---|
| Build options, platform guides, cross-compilation | [Installation and Building](#2.1) |
| Running `llama-cli`, `llama-server`, and example tools | [Basic Usage and Examples](#2.2) |
| Tuning parameters, environment variables, and INI presets | [Configuration and Parameters](#2.3) |
| Core C API definitions and function signatures | [libllama Public API](#3.1) |

Sources: [README.md:66-88]()

---

