<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [create/qwen35_decision.go](create/qwen35_decision.go)
- [create/qwen35_decision_test.go](create/qwen35_decision_test.go)
- [docs/api.md](docs/api.md)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/server.go](llm/server.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/images.go](server/images.go)
- [server/model.go](server/model.go)
- [server/routes.go](server/routes.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/routes_test.go](server/routes_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, technical jargon, abbreviations, and domain concepts used throughout the Ollama project at [https://github.com/ollama/ollama](https://github.com/ollama/ollama). It serves as a reference for onboarding engineers navigating the codebase, linking natural language concepts directly to their corresponding code entities, classes, functions, and file paths.

---

## Core System Concepts

### Runner
The execution engine responsible for loading a model and performing inference. Ollama supports multiple runner implementations, including `llamaServerRunner` for GGML/llama.cpp models and native MLX runners on Apple Silicon.
*   **Code Pointer:** `llm/server.go` [llm/server.go:58-77](), `mlxrunner/runner.go` []()

### Scheduler
The central controller (`Scheduler`) managing the runner lifecycle, model loading, memory placement, OOM retries, request queuing, and session tracking via reference counts.
*   **Code Pointer:** `server/sched.go` [server/sched.go:63-84]()

### Manifest
A JSON descriptor defining a model's configuration layers, format, and references to its constituent content-addressable storage blobs.
*   **Code Pointer:** `manifest/manifest.go` [manifest/manifest.go:43-57]()

### Manifest List
A multi-architecture manifest container that groups runner-specific child manifests, allowing a single model reference to resolve to the correct execution backend (e.g., MLX vs. GGML).
*   **Code Pointer:** `manifest/manifest.go` [manifest/manifest.go:33-33](), `server/model_list.go` []()

### Blob
A content-addressable file identified by its SHA256 digest (`sha256-...`) storing model weights, configuration JSON, or template data within the local storage layer.
*   **Code Pointer:** `server/images.go` [server/images.go:36-43](), `manifest/manifest.go` [manifest/manifest.go:185-191]()

### Modelfile
A declarative configuration file processed by the parser to build model layers, configure system prompts, templates, and generation defaults.
*   **Code Pointer:** `cmd/cmd.go` [cmd/cmd.go:156-166](), `parser/parser.go` []()

Sources: `llm/server.go:58-77]`, `server/sched.go:63-84]`, `manifest/manifest.go:33-57]`, `server/images.go:36-43]`, `cmd/cmd.go:156-166]`

---

## Model Formats and Storage

### GGUF (GPT-Generated Unified Format)
The primary binary file format used by llama.cpp and Ollama backends for storing model weights and extensible key-value metadata.
*   **Code Pointer:** `server/images.go` [server/images.go:105-107](), `fs/gguf/` []()

### GGML
The underlying tensor format and historical execution framework superseded by llama.cpp integration, still referenced in configuration flags and legacy types.
*   **Code Pointer:** `llm/server.go` [llm/server.go:88-93]()

### Quantization
The process of reducing tensor weight precision (e.g., Q4_0, Q8_K, FP8) to minimize memory footprint and accelerate inference bandwidth.
*   **Code Pointer:** `server/model_list.go` []()

### Per-Tensor Blob
A storage layout where individual tensors are stored as separate content-addressable blobs rather than a monolithic file, frequently utilized by MLX model imports.
*   **Code Pointer:** `server/images.go` [server/images.go:70-74](), `manifest/manifest.go` []()

### Sparse File
A file type that allocates disk space only for written blocks, used by the download manager to stage large model weight blobs before final verification.
*   **Code Pointer:** `server/images.go` [server/images.go:40-42]()

### Compat Migration
A background conversion subsystem (`compatmigrate`) that transforms legacy Ollama-format manifests into modern llama.cpp-compatible manifest lists on disk.
*   **Code Pointer:** `compatmigrate/` []()

Sources: `server/images.go:40-42]`, `server/images.go:70-74]`, `server/images.go:105-107]`, `llm/server.go:88-93]`

---

## Inference and Execution Engine

### MLX
Apple's machine learning array framework for Apple Silicon. Ollama's `mlx` package and runner execute MLX models natively using Go bindings and generated C APIs.
*   **Code Pointer:** `server/images.go` [server/images.go:28-31](), `mlx/` []()

### Sampler
The execution component responsible for processing logits and selecting the next token based on sampling options (temperature, top_k, top_p).
*   **Code Pointer:** `api/types.go` [api/types.go:103-105](), `llm/server.go` []()

### Tokenizer
The subsystem handling text-to-token encoding and token-to-text decoding using underlying vocabulary configurations.
*   **Code Pointer:** `llm/server.go` [llm/server.go:67-68]()

### BPE (Byte Pair Encoding)
A subword tokenization algorithm used by modern language models to build vocabularies.
*   **Code Pointer:** `mlxrunner/tokenizer/` []()

### Context Length
The maximum sequence length (in tokens) supported by a model's attention window, configured via metadata or `NumCtx` parameters.
*   **Code Pointer:** `api/types.go` [api/types.go:109-109](), `llm/server.go` [llm/server.go:76-76]()

### KV Cache (Key-Value Cache)
A memory structure holding precomputed attention keys and values across generation steps to avoid redundant calculations, adjustable via `envconfig.KvCacheType()`.
*   **Code Pointer:** `llm/server.go` [llm/server.go:116-118](), `mlxrunner/cache/` []()

### SWA (Sliding Window Attention)
An attention mechanism that restricts attention span to a fixed local window size, improving performance on long sequences.
*   **Code Pointer:** `mlxrunner/` []()

### Prefix Cache
A caching optimization that stores common prompt prefix states to accelerate subsequent requests sharing the same context.
*   **Code Pointer:** `mlxrunner/` []()

### Speculative Decoding
An inference acceleration technique where a smaller draft model predicts multiple tokens that are verified in parallel by the target model.
*   **Code Pointer:** `server/routes.go` [server/routes.go:168-170](), `llm/server.go` [llm/server.go:82-85]()

### MTP (Multi-Token Prediction)
An architecture feature where the model predicts multiple future tokens concurrently during a single forward pass.
*   **Code Pointer:** `llm/server.go` [llm/server.go:82-82]()

### xgrammar / Grammar Engine
A structured-output subsystem that applies grammar masks directly to logits to enforce syntactically valid JSON or custom formats.
*   **Code Pointer:** `mlxrunner/` []()

Sources: `server/images.go:28-31]`, `api/types.go:103-109]`, `llm/server.go:67-93]`, `server/routes.go:168-170]`

---

## Advanced Features and Domain Concepts

### Thinking (Reasoning)
Support for models that produce internal chain-of-thought reasoning tokens before generating final responses, parsed into distinct fields via `thinkingparser`.
*   **Code Pointer:** `api/types.go` [api/types.go:107-112](), `server/routes.go` [server/routes.go:50-51]()

### Cloud Model
Models carrying the `:cloud` suffix that route inference and requests through `ollama.com` via the cloud proxy.
*   **Code Pointer:** `internal/cloud/` [], `server/routes.go` [server/routes.go:41-41]()

### LoRA Adapter
Low-Rank Adaptation parameter files that modify base model behavior without altering core weight layers.
*   **Code Pointer:** `server/images.go` [server/images.go:78-78]()

### Registry Challenge
The HTTP authentication handshake using `WWW-Authenticate` headers and signed tokens when interacting with remote model registries.
*   **Code Pointer:** `api/client.go` [api/client.go:88-94]()

### Harmony Parser
A specialized parser handling template formats with specific boundary tags (e.g., `<|start|>` and `<|end|>`) used for specialized model families.
*   **Code Pointer:** `server/routes.go` [server/routes.go:80-90]()

### System One / Decision API
Decision-making subsystems and scoring packages used for routing, classification, and scoring plumbing via `/v1/systemone`.
*   **Code Pointer:** `decision/` [], `server/routes.go` [server/routes.go:36-36]()

### Renderer
A component responsible for formatting prompt inputs and rendering chat templates or multimodal elements.
*   **Code Pointer:** `model/renderers/` [], `server/routes.go` [server/routes.go:48-48]()

### Parser
A component that extracts structured entities, tool calls, or reasoning blocks from raw model generation streams.
*   **Code Pointer:** `model/parsers/` [], `server/routes.go` [server/routes.go:47-47]()

### Template
Go template definitions utilized to construct structured prompts from conversation messages and system prompts.
*   **Code Pointer:** `server/images.go` [server/images.go:75-76](), `template/` []()

Sources: `api/types.go:107-112]`, `server/routes.go:36-90]`, `server/images.go:75-78]`, `api/client.go:88-94]`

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
Sources: `server/sched.go:63-84]`, `llm/server.go:58-77]`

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
        MANIFEST["manifest.Manifest"]
        BLOBMGR["transfer.blobDownloadManager"]
        GGUFLOAD["fs.gguf.ReadFileMetadata"]
    end

    subgraph "FilesystemSpace"
        SPARSEFILE["SparseBlobFile"]
        LOCALSTORE["BlobsStorageDirectory"]
    end

    MODELNAME --> MANIFEST
    REMOTE --> BLOBMGR
    BLOBMGR --> SPARSEFILE
    SPARSEFILE --> LOCALSTORE
    LOCALSTORE --> GGUFLOAD
```
Sources: `manifest/manifest.go:43-57]`, `server/images.go:36-43]`, `llm/server.go:95-102]`