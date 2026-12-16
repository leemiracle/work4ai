<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 10 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MLX_C_VERSION](MLX_C_VERSION)
- [MLX_VERSION](MLX_VERSION)
- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [create/mlxthread.go](create/mlxthread.go)
- [create/qwen35_decision.go](create/qwen35_decision.go)
- [docs/api.md](docs/api.md)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/server.go](llm/server.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/compat/mlx-c/0002-cuda-get-arch-list.patch](mlx/compat/mlx-c/0002-cuda-get-arch-list.patch)
- [mlx/cuda.go](mlx/cuda.go)
- [mlx/cuda_test.go](mlx/cuda_test.go)
- [mlx/generated.c](mlx/generated.c)
- [mlx/generated.h](mlx/generated.h)
- [mlx/include/mlx/c/cuda.h](mlx/include/mlx/c/cuda.h)
- [mlx/include/mlx/c/distributed_group.h](mlx/include/mlx/c/distributed_group.h)
- [mlx/mlx.go](mlx/mlx.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/model_list.go](server/model_list.go)
- [server/routes.go](server/routes.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/routes_test.go](server/routes_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)
- [types/model/config.go](types/model/config.go)

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, technical jargon, abbreviations, and domain concepts used throughout the Ollama project at [https://github.com/ollama/ollama](https://github.com/ollama/ollama). It serves as a reference for onboarding engineers navigating the codebase, linking natural language concepts directly to their corresponding code entities, classes, functions, and file paths.

---

## Core System Concepts

### Runner
The execution engine responsible for loading a model and performing inference. Ollama supports multiple runner implementations, including `llamaServerRunner` for GGML/llama.cpp models and native MLX runners on Apple Silicon.
*   **Code Pointer:** `llm/server.go` [llm/server.go:59-78](), `server/images.go` [server/images.go:84-84]()

### Scheduler
The central controller (`Scheduler`) managing the runner lifecycle, model loading, memory placement, OOM retries, request queuing, and session tracking via reference counts.
*   **Code Pointer:** `server/sched.go` [server/sched.go:60-81]()

### LlmRequest
The internal request structure (`LlmRequest`) representing a pending or active inference task handled by the scheduler queue.
*   **Code Pointer:** `server/sched.go` [server/sched.go:32-58]()

### Manifest
A JSON descriptor defining a model's configuration layers, format, and references to its constituent content-addressable storage blobs.
*   **Code Pointer:** `server/images.go` [server/images.go:66-100]()

### Blob
A content-addressable file identified by its SHA256 digest (`sha256-...`) storing model weights, configuration JSON, or template data within the local storage layer (`envconfig.Models()`).
*   **Code Pointer:** `envconfig/config.go` [envconfig/config.go:111-124]()

### Modelfile
A declarative configuration file processed by the parser to build model layers, configure system prompts, templates, and generation defaults.
*   **Code Pointer:** `cmd/cmd.go` [cmd/cmd.go:212-220]()

Sources: `llm/server.go:59-78]`, `server/sched.go:32-81]`, `server/images.go:66-100]`, `envconfig/config.go:111-124]`, `cmd/cmd.go:212-220]`

---

## Model Formats and Storage

### GGUF (GPT-Generated Unified Format)
The primary binary file format used by llama.cpp and Ollama backends for storing model weights and extensible key-value metadata.
*   **Code Pointer:** `server/images.go` [server/images.go:105-107]()

### GGML
The underlying tensor format and historical execution framework superseded by llama.cpp integration, still referenced in configuration flags and legacy types.
*   **Code Pointer:** `llm/server.go` [llm/server.go:89-94]()

### Quantization
The process of reducing tensor weight precision (e.g., Q4_0, Q8_K, FP8) to minimize memory footprint and accelerate inference bandwidth, managed via generation options (`api.Options`).
*   **Code Pointer:** `server/routes.go` [server/routes.go:135-143]()

### Per-Tensor Blob
A storage layout where individual tensors are stored as separate content-addressable blobs rather than a monolithic file, frequently utilized by MLX model imports.
*   **Code Pointer:** `server/images.go` [server/images.go:70-74]()

### Sparse File
A file type that allocates disk space only for written blocks, used by the download manager to stage large model weight blobs before final verification.
*   **Code Pointer:** `server/images.go` [server/images.go:40-43]()

### Compat Migration
A background conversion subsystem (`compatmigrate`) that transforms legacy Ollama-format manifests into modern llama.cpp-compatible manifest lists on disk.
*   **Code Pointer:** `server/sched_test.go` [server/sched_test.go:30-32]()

Sources: `server/images.go:40-43]`, `server/images.go:70-74]`, `server/images.go:105-107]`, `llm/server.go:89-94]`, `server/routes.go:135-143]`, `server/sched_test.go:30-32]`

---

## Inference and Execution Engine

### MLX
Apple's machine learning array framework for Apple Silicon. Ollama's `mlx` package and runner execute MLX models natively using Go bindings and generated C APIs.
*   **Code Pointer:** `server/images.go` [server/images.go:28-35](), `server/images.go` [server/images.go:101-103]()

### Sampler
The execution component responsible for processing logits and selecting the next token based on sampling options (temperature, top_k, top_p) defined in generation requests.
*   **Code Pointer:** `api/types.go` [api/types.go:105-108]()

### Tokenizer
The subsystem handling text-to-token encoding (`Tokenize`) and token-to-text decoding (`Detokenize`) using underlying vocabulary configurations.
*   **Code Pointer:** `llm/server.go` [llm/server.go:67-69]()

### BPE (Byte Pair Encoding)
A subword tokenization algorithm used by modern language models to build vocabularies.
*   **Code Pointer:** `cmd/cmd.go` [cmd/cmd.go:52-52]()

### Context Length
The maximum sequence length (in tokens) supported by a model's attention window, configured via metadata or `NumCtx` parameters.
*   **Code Pointer:** `api/types.go` [api/types.go:109-109]`, `llm/server.go` [llm/server.go:77-77]()

### KV Cache (Key-Value Cache)
A memory structure holding precomputed attention keys and values across generation steps to avoid redundant calculations, adjustable via `envconfig.KvCacheType()`.
*   **Code Pointer:** `llm/server.go` [llm/server.go:117-118](), `envconfig/config.go` [envconfig/config.go:221-222]()

### SWA (Sliding Window Attention)
An attention mechanism that restricts attention span to a fixed local window size, improving performance on long sequences.
*   **Code Pointer:** `server/sched.go` [server/sched.go:28-30]()

### Prefix Cache
A caching optimization that stores common prompt prefix states to accelerate subsequent requests sharing the same context.
*   **Code Pointer:** `server/sched.go` [server/sched.go:170-178]()

### Speculative Decoding
An inference acceleration technique where a smaller draft model predicts multiple tokens that are verified in parallel by the target model via `DraftPath`.
*   **Code Pointer:** `server/routes.go` [server/routes.go:168-170](), `server/images.go` [server/images.go:72-73]()

### MTP (Multi-Token Prediction)
An architecture feature where the model predicts multiple future tokens concurrently during a single forward pass via `EnableMTP`.
*   **Code Pointer:** `llm/server.go` [llm/server.go:83-83]()

### xgrammar / Grammar Engine
A structured-output subsystem that applies grammar masks directly to logits to enforce syntactically valid JSON or custom formats via request parameters.
*   **Code Pointer:** `api/types.go` [api/types.go:95-96]()

Sources: `server/images.go:28-35]`, `server/images.go:72-73]`, `server/images.go:101-103]`, `api/types.go:95-96]`, `api/types.go:105-109]`, `llm/server.go:67-69]`, `llm/server.go:77-77]`, `llm/server.go:83-83]`, `llm/server.go:117-118]`, `envconfig/config.go:221-222]`, `cmd/cmd.go:52-52]`, `server/routes.go:168-170]`, `server/sched.go:28-30]`, `server/sched.go:170-178]`

---

## Advanced Features and Domain Concepts

### Thinking (Reasoning)
Support for models that produce internal chain-of-thought reasoning tokens before generating final responses, parsed into distinct fields via `thinkingparser`.
*   **Code Pointer:** `api/types.go` [api/types.go:110-116](), `server/routes.go` [server/routes.go:50-51]()

### Cloud Model
Models carrying the `:cloud` suffix that route inference and requests through `ollama.com` via the cloud proxy.
*   **Code Pointer:** `server/routes.go` [server/routes.go:41-41](), `envconfig/config.go` [envconfig/config.go:166-175]()

### LoRA Adapter
Low-Rank Adaptation parameter files that modify base model behavior without altering core weight layers (`AdapterPaths`).
*   **Code Pointer:** `server/images.go` [server/images.go:78-78]()

### Registry Challenge
The HTTP authentication handshake using `WWW-Authenticate` headers and signed tokens when interacting with remote model registries.
*   **Code Pointer:** `api/client.go` [api/client.go:88-94]()

### Harmony Parser
A specialized parser handling template formats with specific boundary tags (e.g., `<|start|>` and `<|end|>`) used for specialized model families.
*   **Code Pointer:** `server/routes.go` [server/routes.go:80-90]()

### System One / Decision API
Decision-making subsystems and scoring packages used for routing, classification, and scoring plumbing via `/v1/systemone`.
*   **Code Pointer:** `server/routes.go` [server/routes.go:36-36](), `server/routes_test.go` [server/routes_test.go:88-88]()

### Renderer / Parser / Template
Subsystems responsible for formatting prompt inputs, rendering chat templates, multimodal elements, and parsing generation outputs.
*   **Code Pointer:** `server/routes.go` [server/routes.go:47-49](), `server/images.go` [server/images.go:89-89]()

Sources: `server/routes.go:36-90]`, `server/images.go:78-89]`, `api/client.go:88-94]`, `envconfig/config.go:166-175]`, `server/routes_test.go:88-88]`

---

## Architecture Data Flow

### Inference Request Pipeline
This diagram bridges natural language inference concepts to internal scheduler and backend code entities.

Title: "Inference Request Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["UserPromptAndMessages"]
        OPTIONS["GenerationOptionsAndKeepAlive"]
    end

    subgraph "CodeEntitySpace"
        SCHED["server.Scheduler"]
        RUNREF["server.runnerRef"]
        LLMREQ["llm.LlamaServer"]
        MLXRUN["mlxrunner.Runner"]
    end

    PROMPT --> SCHED
    OPTIONS --> SCHED
    SCHED -->|"GetRunner()"| RUNREF
    RUNREF -->|"Load / Reuse"| LLMREQ
    RUNREF -->|"Load / Reuse"| MLXRUN
```
Sources: `server/sched.go:60-81]`, `llm/server.go:59-78]`

### Model Storage and Retrieval Architecture
This diagram maps model pull operations and layer storage from abstract definitions to filesystem and manifest code entities.

Title: "Model Storage and Retrieval Architecture"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MODELNAME["ModelReferenceString"]
        REMOTE["RemoteRegistryAPI"]
    end

    subgraph "CodeEntitySpace"
        MANIFEST["model.ConfigV2"]
        BLOBMGR["api.Client"]
        GGUFLOAD["llm.LoadModel"]
    end

    subgraph "FilesystemSpace"
        SPARSEFILE["envconfig.Models"]
        LOCALSTORE["server.Model"]
    end

    MODELNAME --> MANIFEST
    REMOTE --> BLOBMGR
    BLOBMGR --> SPARSEFILE
    SPARSEFILE --> LOCALSTORE
    LOCALSTORE --> GGUFLOAD
```
Sources: `server/images.go:66-100]`, `api/client.go:36-41]`, `llm/server.go:100-103]`, `envconfig/config.go:111-124]`