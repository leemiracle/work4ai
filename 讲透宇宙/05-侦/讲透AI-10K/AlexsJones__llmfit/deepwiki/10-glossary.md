<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [llmfit-core/src/analysis.rs](llmfit-core/src/analysis.rs)
- [llmfit-core/src/fit.rs](llmfit-core/src/fit.rs)
- [llmfit-core/src/hardware.rs](llmfit-core/src/hardware.rs)
- [llmfit-core/src/plan.rs](llmfit-core/src/plan.rs)
- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)
- [llmfit-tui/src/events.rs](llmfit-tui/src/events.rs)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)
- [llmfit-tui/src/mcp_server.rs](llmfit-tui/src/mcp_server.rs)
- [llmfit-tui/src/serve_shared.rs](llmfit-tui/src/serve_shared.rs)

</details>





This glossary defines the technical terms, jargon, and domain concepts used throughout the `llmfit` codebase.

## Hardware Terms

### VRAM (Video RAM)
The dedicated memory on a GPU used to store model weights and the KV cache. `llmfit` detects VRAM using vendor-specific tools like `nvidia-smi` or `rocm-smi`.
*   **Code Pointers**: `GpuInfo` struct in [llmfit-core/src/hardware.rs:34-40](), `SystemSpecs` detection in [llmfit-core/src/hardware.rs:66-122]().

### Unified Memory
A memory architecture where the CPU and GPU share the same physical RAM pool. This is characteristic of Apple Silicon (M1/M2/M3) and some AMD APUs. In these systems, `llmfit` treats the total system RAM as potential VRAM.
*   **Code Pointers**: `unified_memory` boolean in [llmfit-core/src/hardware.rs:39](), detection logic for AMD APUs in [llmfit-core/src/hardware.rs:170-185]().

### ATS (Address Translation Services)
A hardware feature allowing GPUs to access system memory directly via the PCIe bus. In `llmfit`, this is often relevant to "CPU Offload" or "Marginal" fit levels where weights spill over from VRAM to RAM.
*   **Code Pointers**: Referenced in the context of `RunMode::CpuOffload` in [llmfit-core/src/fit.rs:183]().

### GpuBackend
An enumeration of the acceleration frameworks supported by the hardware.
*   **Variants**: `Cuda`, `Metal`, `Rocm`, `Vulkan`, `Sycl`, `CpuArm`, `CpuX86`, `Ascend`.
*   **Code Pointers**: `GpuBackend` enum in [llmfit-core/src/hardware.rs:5-15]().

---

## Model Terms

### Quantization
The process of reducing the precision of model weights (e.g., from 16-bit to 4-bit) to save memory. `llmfit` performs "dynamic quantization walk-down" to find the highest precision that fits in your hardware.
*   **Code Pointers**: `LlmModel` quantization field in [API.md:131](), `normalize_quant` in [llmfit-core/src/plan.rs:130-164]().

### BPP (Bits Per Parameter)
The average number of bits used to store one parameter after quantization. Used for calculating memory requirements: `Memory = Parameters * BPP / 8`.
*   **Code Pointers**: `quant_bytes_per_param` in [llmfit-core/src/plan.rs:198]().

### MoE (Mixture of Experts)
A model architecture where only a subset of parameters ("active experts") are used for each token. `llmfit` distinguishes between `total_params` and `active_params` to estimate memory savings when offloading inactive experts.
*   **Code Pointers**: `RunMode::MoeOffload` in [llmfit-core/src/fit.rs:182](), `is_moe` in [API.md:116]().

### KV Cache
Memory used to store the Key and Value vectors for previously processed tokens. It grows linearly with context length.
*   **Code Pointers**: `KvQuant` enum in [llmfit-core/src/plan.rs:31](), `kv_cache_gb` calculation in [llmfit-core/src/plan.rs:101]().

### GGUF
A binary format for LLM models optimized for fast loading and inference, primarily used by `llama.cpp`.
*   **Code Pointers**: `gguf_sources` in [API.md:136]().

### TPS (Tokens Per Second)
A measure of inference speed. `llmfit` estimates this based on hardware bandwidth and model size.
*   **Code Pointers**: `estimated_tps` in [llmfit-core/src/fit.rs:207](), bandwidth-aware estimation logic in [llmfit-core/src/plan.rs:186-219]().

### TTFT (Time To First Token)
The time taken for the model to generate its first output token. While not explicitly a field in `ModelFit`, it's a key metric in live benchmarking.
*   **Code Pointers**: `BenchRun` and `BenchResult` in `llmfit-core/src/bench.rs` (not provided in snippet, but implied by context).

### RTF (Real-Time Factor)
A measure of how much faster or slower inference is compared to real-time. For example, an RTF of 2.0 means inference is twice as fast as real-time. Not explicitly a field, but derivable from TPS and token count.

---

## Fit & Scoring Terms

### FitLevel
A classification of how well a model fits into the detected hardware memory.
*   **Perfect**: Recommended memory met on GPU.
*   **Good**: Fits with headroom (GPU tight, or CPU comfortable).
*   **Marginal**: Minimum memory met but tight.
*   **TooTight**: Does not fit in available memory.
*   **Code Pointers**: `FitLevel` enum in [llmfit-core/src/fit.rs:170-175](), `fit_level_code` in [llmfit-tui/src/serve_shared.rs:73-79]().

### RunMode
The execution strategy determined by memory availability.
*   **Gpu**: Fully loaded into VRAM -- fast.
*   **MoeOffload**: MoE: active experts in VRAM, inactive offloaded to RAM.
*   **CpuOffload**: Partial GPU offload, spills to system RAM -- mixed.
*   **CpuOnly**: Entirely in system RAM, no GPU -- slow.
*   **TensorParallel**: Distributed via NCCL across cluster nodes.
*   **Code Pointers**: `RunMode` enum in [llmfit-core/src/fit.rs:180-186](), `run_mode_code` in [llmfit-tui/src/serve_shared.rs:82-88]().

### ScoreComponents
The four dimensions used to calculate the final model score (0-100).
1.  **Quality**: Model family reputation + param count + quant penalty + task alignment.
2.  **Speed**: Estimated tokens/sec normalized to 0-100.
3.  **Fit**: Memory utilization efficiency (closer to filling without exceeding = higher).
4.  **Context**: Context window capability vs reasonable target.
*   **Code Pointers**: `ScoreComponents` struct in [llmfit-core/src/fit.rs:190-199](), `score_components` in [llmfit-tui/src/serve_shared.rs:50-55]().

---

## Provider Terms

### ModelProvider Trait
The interface that all runtime integrations (Ollama, MLX, etc.) must implement to allow `llmfit` to list and download models.
*   **Methods**: `name()`, `is_available()`, `installed_models()`, `start_pull()`.
*   **Code Pointers**: [llmfit-core/src/providers.rs:14-28]().

### PullHandle & PullEvent
Structures used for asynchronous model downloading. `PullHandle` contains a receiver for `PullEvent` updates (Progress, Done, Error).
*   **Code Pointers**: [llmfit-core/src/providers.rs:31-45]().

### Supported Providers
*   **Ollama**: Local API-based provider. `OllamaProvider` in [llmfit-core/src/providers.rs:50](). It handles `OLLAMA_HOST` environment variable and IPv4/IPv6 fallbacks [llmfit-core/src/providers.rs:103-137]().
*   **MLX**: Apple Silicon specific framework. `MlxProvider` in [llmfit-core/src/analysis.rs:6]().
*   **llama.cpp**: GGUF-based local runner. `LlamaCppProvider` in [llmfit-core/src/analysis.rs:6]().
*   **Docker Model Runner**: Containerized inference. `DockerModelRunnerProvider` in [llmfit-core/src/analysis.rs:6]().
*   **LM Studio**: Desktop application provider. `LmStudioProvider` in [llmfit-core/src/analysis.rs:6]().
*   **vLLM**: High-throughput inference engine. `VllmProvider` in [llmfit-core/src/analysis.rs:7]().

---

## Architecture Terms

### ModelProvider Trait
(See "Provider Terms" above for details).

### PullHandle
(See "Provider Terms" above for details).

### DashboardGuard
An RAII guard that manages the lifecycle of the web dashboard server. When it is dropped, the server shuts down. This is implicitly handled by the `axum` server setup in `llmfit-tui/src/serve_api.rs` which is not fully provided, but the concept is that the server runs as long as the guard is in scope.
*   **Code Pointers**: The `serve` command in [llmfit-tui/src/main.rs:290]() starts the server, and its lifecycle is managed by the `axum` framework.

### InstalledIndex
A struct that aggregates the sets of installed models from all supported inference providers. It's used to quickly check if a model is already available locally.
*   **Code Pointers**: `InstalledIndex` struct in [llmfit-core/src/analysis.rs:15-28](), `detect_all` method in [llmfit-core/src/analysis.rs:48-97]().

### hf_models.json
The embedded model database containing metadata for hundreds of models.
*   **Code Pointers**: The file itself is `data/hf_models.json`. Its content is loaded into `ModelDatabase` in `llmfit-core/src/models.rs` (not provided in snippet).

### include_str!
A Rust macro used to embed the `hf_models.json` file directly into the binary at compile time, ensuring the tool works offline.
*   **Concept**: This macro is typically used in `lib.rs` or `models.rs` to load static data. For example: `const MODEL_DATA: &str = include_str!("../data/hf_models.json");`.

### release-please
The automated release management tool used by the project to handle versioning and changelogs. It automates changelog generation, version bumping, and GitHub releases.
*   **Code Pointers**: Configuration files like `.release-please-manifest.json` and `.github/workflows/release-please.yml` (not provided in snippet).

---

## Protocol Terms

### MCP (Model Context Protocol)
A protocol used by `llmfit` to expose its capabilities to AI agents (like Claude or Cursor) over standard I/O. It allows agents to query system specs, recommend models, search, and plan hardware.
*   **Code Pointers**: `LlmfitMcpServer` struct in [llmfit-tui/src/mcp_server.rs:74](), `llmfit serve --mcp` command in [API.md:236]().

### NATS
A high-performance, open-source messaging system. `llmfit` can publish system and event data to a NATS server when built with the `nats` feature.
*   **Code Pointers**: `EventPublisher` struct in [llmfit-tui/src/events.rs:7](), `async_nats::Client` in [llmfit-tui/src/events.rs:23](), `llmfit serve --send-events` command (not provided in snippet, but implied by `events.rs`).

### EventPublisher
A struct responsible for connecting to a NATS server and publishing structured events, such as system specifications, to specific subjects.
*   **Code Pointers**: `EventPublisher` struct in [llmfit-tui/src/events.rs:7-10](), `publish_system` method in [llmfit-tui/src/events.rs:35-38]().

### rmcp
The Rust library used to implement the Model Context Protocol (MCP) server. It provides the framework for defining tools and handling agent requests.
*   **Code Pointers**: `rmcp::handler::server::router::tool::ToolRouter` in [llmfit-tui/src/mcp_server.rs:12](), `#[tool_handler]` and `#[tool_router]` macros in [llmfit-tui/src/mcp_server.rs:82-85]().

---

## Diagrams

### Natural Language to Code Entity Mapping: Hardware Detection

This diagram shows how physical hardware concepts are mapped to specific Rust structs and detection functions.

"Natural Language Concept" | "Code Entity (Rust)" | "File Path"
---|---|---
"Physical GPU" | `GpuInfo` | [llmfit-core/src/hardware.rs:34]()
"Total System Specs" | `SystemSpecs` | [llmfit-core/src/hardware.rs:43]()
"Hardware Backend" | `GpuBackend` | [llmfit-core/src/hardware.rs:5]()
"Detection Logic" | `SystemSpecs::detect()` | [llmfit-core/src/hardware.rs:67]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physical GPU"]
        B["System RAM & CPU"]
        C["Compute API (CUDA/Metal)"]
    end

    subgraph "Code Entity Space"
        D["GpuInfo (struct)"]
        E["SystemSpecs (struct)"]
        F["GpuBackend (enum)"]
        G["SystemSpecs::detect() (fn)"]
        H["SystemSpecs::detect_all_gpus() (fn)"]
    end

    A -- "detected by" --> H
    H -- "populates" --> D
    B -- "measured by" --> G
    C -- "represented as" --> F
    D -- "contained in" --> E
    G -- "creates" --> E
```
**Sources**: [llmfit-core/src/hardware.rs:5-64](), [llmfit-core/src/hardware.rs:67](), [llmfit-core/src/hardware.rs:138]()

### Natural Language to Code Entity Mapping: Model Fitting

This diagram maps the user's goal of "finding a model that fits" to the internal scoring and analysis entities.

"Natural Language Concept" | "Code Entity (Rust)" | "File Path"
---|---|---
"Model Entry" | `LlmModel` | `llmfit-core/src/models.rs` (not provided)
"Fit Analysis" | `ModelFit` | [llmfit-core/src/fit.rs:202]()
"Scoring Weights" | `ScoringWeights` | [llmfit-core/src/fit.rs:70]()
"Upgrade Planning" | `PlanEstimate` | [llmfit-core/src/plan.rs:111]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Will Llama-3 fit on my system?'"]
        UserHardware["'My 16GB Mac'"]
    end

    subgraph "Code Entity Space"
        LlmModel_struct["LlmModel (struct)"]
        SystemSpecs_struct["SystemSpecs (struct)"]
        ModelFit_struct["ModelFit (struct)"]
        ScoreComponents_struct["ScoreComponents (struct)"]
        ScoringWeights_struct["ScoringWeights (struct)"]
        PlanEstimate_struct["PlanEstimate (struct)"]
        ModelFit_analyze["ModelFit::analyze() (fn)"]
        estimate_model_plan_fn["estimate_model_plan() (fn)"]
    end

    UserQuery --> LlmModel_struct
    UserHardware --> SystemSpecs_struct

    LlmModel_struct & SystemSpecs_struct -- "input to" --> ModelFit_analyze
    ModelFit_analyze -- "produces" --> ModelFit_struct
    ModelFit_struct -- "contains" --> ScoreComponents_struct
    ScoreComponents_struct -- "calculated using" --> ScoringWeights_struct

    ModelFit_struct -- "can lead to" --> estimate_model_plan_fn
    estimate_model_plan_fn -- "produces" --> PlanEstimate_struct
```
**Sources**: [llmfit-core/src/fit.rs:202-210](), [llmfit-core/src/plan.rs:111-128](), [llmfit-core/src/fit.rs:70](), [llmfit-core/src/mcp_server.rs:7]()

### Model Provider Data Flow

The following diagram illustrates the relationship between the `ModelProvider` trait and its concrete implementations.

```mermaid
graph TD
    subgraph "Trait Definition"
        ModelProvider_trait["ModelProvider (trait)"]
    end

    subgraph "Implementations"
        OllamaProvider_impl["OllamaProvider"]
        MlxProvider_impl["MlxProvider"]
        LlamaCppProvider_impl["LlamaCppProvider"]
        DockerModelRunnerProvider_impl["DockerModelRunnerProvider"]
        LmStudioProvider_impl["LmStudioProvider"]
        VllmProvider_impl["VllmProvider"]
    end

    subgraph "Output Structures"
        PullHandle_struct["PullHandle"]
        PullEvent_enum["PullEvent"]
    end

    OllamaProvider_impl -- "implements" --> ModelProvider_trait
    MlxProvider_impl -- "implements" --> ModelProvider_trait
    LlamaCppProvider_impl -- "implements" --> ModelProvider_trait
    DockerModelRunnerProvider_impl -- "implements" --> ModelProvider_trait
    LmStudioProvider_impl -- "implements" --> ModelProvider_trait
    VllmProvider_impl -- "implements" --> ModelProvider_trait

    ModelProvider_trait -- "start_pull() returns" --> PullHandle_struct
    PullHandle_struct -- "receiver yields" --> PullEvent_enum
```
**Sources**: [llmfit-core/src/providers.rs:14-45](), [llmfit-core/src/analysis.rs:4-7]()

### MCP Server Interaction Flow

This diagram illustrates how an external AI agent interacts with `llmfit` running in MCP server mode.

```mermaid
graph TD
    Agent["AI Agent (e.g., Claude, Cursor)"]
    StdIO["Standard I/O (stdin/stdout)"]
    LlmfitMCP["llmfit serve --mcp"]
    LlmfitMcpServer_struct["LlmfitMcpServer (struct)"]
    ToolRouter_struct["ToolRouter (struct)"]

    subgraph "llmfit-core"
        SystemSpecs_struct["SystemSpecs"]
        ModelDatabase_struct["ModelDatabase"]
        ModelFit_struct["ModelFit"]
        PlanEstimate_struct["PlanEstimate"]
    end

    Agent -- "sends JSON-RPC request" --> StdIO
    StdIO -- "parsed by" --> LlmfitMCP
    LlmfitMCP -- "instantiates" --> LlmfitMcpServer_struct
    LlmfitMcpServer_struct -- "uses" --> ToolRouter_struct
    ToolRouter_struct -- "calls tool functions (e.g., recommend_models)" --> LlmfitMcpServer_struct

    LlmfitMcpServer_struct -- "queries" --> SystemSpecs_struct
    LlmfitMcpServer_struct -- "queries" --> ModelDatabase_struct
    LlmfitMcpServer_struct -- "generates" --> ModelFit_struct
    LlmfitMcpServer_struct -- "generates" --> PlanEstimate_struct

    ModelFit_struct & PlanEstimate_struct & SystemSpecs_struct -- "formatted as JSON" --> LlmfitMcpServer_struct
    LlmfitMcpServer_struct -- "sends JSON-RPC response" --> StdIO
    StdIO -- "received by" --> Agent
```
**Sources**: [llmfit-tui/src/mcp_server.rs:73-100](), [API.md:229-270]()