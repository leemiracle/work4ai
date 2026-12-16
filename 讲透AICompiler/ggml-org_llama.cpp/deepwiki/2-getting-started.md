<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)

</details>



This page serves as the entry point for new users of `llama.cpp`, providing a high-level introduction to installing and building the library, running your first inference, and configuring execution parameters. It orients users to the ecosystem without exposing deep internal implementation details, linking directly to comprehensive child pages for each sub-topic.

For detailed build instructions across platforms and hardware backends, see [Installation and Building](#2.1). For command-line usage, HTTP servers, and examples, see [Basic Usage and Examples](#2.2). For tuning parameters, environment variables, and presets, see [Configuration and Parameters](#2.3).

Sources: [README.md:20-37](), [README.md:98-119]()

---

## What llama.cpp Provides

`llama.cpp` is a high-performance C/C++ library designed for efficient inference of large language models (LLMs) and vision-language models (VLMs) with minimal dependencies across diverse local and cloud hardware [README.md:60-65](). 

Key system capabilities include:
- **CPU Optimizations**: SIMD acceleration supporting AVX, AVX2, AVX512, and AMX on x86 architectures, ARM NEON on Apple Silicon, and vector extensions (RVV) on RISC-V [README.md:66-68]().
- **Hardware Acceleration Backends**: Native support for CUDA (NVIDIA), Metal (Apple Silicon), Vulkan (cross-platform), HIP (AMD), SYCL (Intel), and other specialized accelerators [README.md:70-71]().
- **Quantization Formats**: Integer quantization ranging from 1.5-bit to 8-bit to drastically reduce memory usage and accelerate token throughput [README.md:69]().
- **Hybrid Execution**: CPU+GPU split execution allowing models exceeding total VRAM capacity to run locally [README.md:72]().
- **HTTP API Server**: An OpenAI-compatible REST server featuring streaming, batching, and an embedded Web UI [README.md:43-44](), [CMakeLists.txt:135-138]().

Sources: [README.md:60-74](), [CMakeLists.txt:135-138]()

---

## System Overview: Connecting Natural Language Concepts to Code Entities

The following diagram illustrates how user-facing interfaces and binaries map directly to core codebase components and execution targets within `llama.cpp`:

```mermaid
---
title: "System Overview: Connecting Natural Language Concepts to Code Entities"
---
flowchart TD
    user[""User/Client""]
    cli[""llama-cli (tools/cli/cli.cpp)""]
    server[""llama-server (tools/server/server.cpp)""]
    libllama[""libllama (src/llama.cpp)""]
    backendreg[""Backend Registry (ggml/src/ggml-backend-reg.cpp)""]
    ggml[""GGML Tensor Core (ggml/src/)""]
    gguf[""GGUF Model Loader (gguf files)""]

    user -->|""Command Line""| cli
    user -->|""HTTP API / Web UI""| server
    cli -->|""Calls API""| libllama
    server -->|""Calls API""| libllama
    libllama -->|""Parses Model""| gguf
    libllama -->|""Dispatches Ops""| backendreg
    backendreg -->|""Initializes Devices""| ggml
    ggml -->|""Executes Graph""| backendreg
```

Sources: [README.md:20-45](), [CMakeLists.txt:135-138]()

---

## Installation and Building

Building `llama.cpp` from source is managed via **CMake**, targeting standard release configurations and generating binaries in `build/bin` [CMakeLists.txt:30-41](), [CMakeLists.txt:1-50](). A standard CPU build can be executed with:

```bash
cmake -B build
cmake --build build --config Release
```

For advanced configurations—such as enabling GPU backends (CUDA, Metal, Vulkan), cross-compiling using toolchain files in `cmake/`, or utilizing pre-built packages and the Nix flake—see [Installation and Building](#2.1).

Sources: [CMakeLists.txt:1-50]()

---

## Basic Usage and Examples

Once built or installed, users can interact with models using various command-line tools and servers [README.md:40-45](). For example, downloading and running a model directly from Hugging Face can be accomplished via:

```bash
# Run interactive CLI session
llama-cli -hf ggml-org/Qwen3.5-0.8B-GGUF

# Launch OpenAI-compatible HTTP server
llama-server -hf ggml-org/Qwen3.5-0.8B-GGUF
```

The codebase contains numerous examples ranging from simple CMake targets to diffusion command-line utilities [examples/test-cmake/CMakeLists.txt:1-22](). For detailed instructions on running these tools, see [Basic Usage and Examples](#2.2).

Sources: [README.md:40-45](), [examples/test-cmake/CMakeLists.txt:1-22]()

---

## Request Lifecycle and Inference Flow

```mermaid
---
title: "Request Lifecycle and Inference Flow"
---
sequenceDiagram
    participant Client as ""User / HTTP Client""
    participant Tool as ""llama-cli / llama-server""
    participant Context as ""llama_context""
    participant Batch as ""llama_batch""
    participant Backend as ""ggml_backend_t""

    Client->>Tool: ""Send prompt or HTTP request""
    Tool->>Context: ""Tokenize input text (llama_tokenize)""
    Tool->>Batch: ""Assemble token batches (llama_batch)""
    Tool->>Context: ""Execute inference (llama_decode)""
    Context->>Backend: ""Compute tensor graph (ggml_graph_compute)""
    Backend-->>Context: ""Return logits and states""
    Context-->>Tool: ""Sample next token (llama_sampler_sample)""
    Tool-->>Client: ""Stream or return generated text""
```

Sources: [CMakeLists.txt:135-138]()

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

Sources: [README.md:98-119]()

---

