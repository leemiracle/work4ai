<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 6 Provider Integrations · fetched 2026-11-19 -->

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfit-core/src/providers.rs](llmfit-core/src/providers.rs)

</details>



`llmfit` integrates with multiple external Large Language Model (LLM) runtimes to detect installed models and facilitate the downloading of new ones. This integration is handled through a unified abstraction layer that allows the TUI and CLI to interact with various backends—such as Ollama, MLX, and llama.cpp—using a consistent interface.

The provider system serves two primary roles:
1.  **Inventory Discovery**: Querying local runtimes or file systems to identify which models from the `llmfit` database are already available for execution [llmfit-core/src/providers.rs:20-22]().
2.  **Model Acquisition**: Managing the asynchronous pulling or downloading of model files, providing real-time progress updates to the user interface [llmfit-core/src/providers.rs:24-27]().

### Code Entity Relationship: Provider Architecture

The following diagram illustrates how the `ModelProvider` trait bridges the gap between the abstract model database and concrete local runtimes.

**Provider Integration Logic**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User_requests_model_download"]
        B["System_checks_for_installed_models"]
    end

    subgraph "Code_Entity_Space"
        C["ModelProvider_Trait"]
        D["OllamaProvider"]
        E["MlxProvider"]
        F["LlamaCppProvider"]
        G["PullHandle"]
        H["PullEvent"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D -- "returns" --> G
    G -- "yields" --> H
```
Sources: [llmfit-core/src/providers.rs:13-44]()

---

## ModelProvider Abstraction

The `ModelProvider` trait is the core interface for all runtime integrations. It defines standard methods for checking availability, listing models, and starting downloads.

*   **Trait Definition**: Located in `llmfit-core/src/providers.rs`, it requires implementations for `name()`, `is_available()`, `installed_models()`, and `start_pull()` [llmfit-core/src/providers.rs:13-27]().
*   **Asynchronous Downloads**: The `start_pull` method returns a `PullHandle` containing a `mpsc::Receiver<PullEvent>` [llmfit-core/src/providers.rs:31-34](). This allows the TUI to poll for progress (percentage and status strings) without blocking the main thread [llmfit-core/src/providers.rs:37-44]().
*   **Name Resolution**: Because different providers use different naming conventions (e.g., Ollama's `llama3:8b` vs. HuggingFace's repo paths), the system includes helpers to map HuggingFace model names to provider-specific candidates.

For details on implementing new providers or the download pipeline, see [ModelProvider Abstraction](#6.1).

Sources: [llmfit-core/src/providers.rs:1-46]()

---

## Supported Runtimes

`llmfit` supports a variety of runtimes, each with specific detection logic and environment configurations.

| Provider | Detection Method | Key Config / Env Var |
| :--- | :--- | :--- |
| **Ollama** | REST API (`/api/tags`) | `OLLAMA_HOST` [llmfit-core/src/providers.rs:105-121]() |
| **MLX** | HF Cache Scanning | `HF_HOME` or `~/.cache/huggingface` |
| **llama.cpp** | Local GGUF File Search | `LLAMA_CPP_PATH` |
| **LM Studio** | Local Path Scanning | Platform-specific app data paths |
| **Docker** | Container Image Inspection | `docker` or `podman` socket |

### Runtime Interaction Flow

The following diagram shows how `llmfit` resolves a model from the internal database to a specific provider implementation.

**Model Resolution and Provider Interaction**
```mermaid
graph LR
    subgraph "System_Logic"
        MDB["ModelDatabase"]
        FIT["rank_models_by_fit"]
    end

    subgraph "Providers_llmfit_core_src_providers_rs"
        OP["OllamaProvider"]
        MP["MlxProvider"]
        LCP["LlamaCppProvider"]
    end

    MDB --> FIT
    FIT --> OP
    FIT --> MP
    FIT --> LCP
    
    OP -- "HTTP_API" --> OLL["Ollama_Daemon"]
    MP -- "File_System" --> MLX_C["MLX_Cache"]
    LCP -- "GGUF_Search" --> GGUF["Local_Files"]
```
Sources: [llmfit-core/src/providers.rs:50-138]()

### Key Provider Details
*   **Ollama**: Supports IPv4/IPv6 fallback for local connections by trying `localhost` and `127.0.0.1` sequentially [llmfit-core/src/providers.rs:130-137](). It also handles model deletion via the `/api/delete` endpoint [llmfit-core/src/providers.rs:152-176]().
*   **MLX**: Specifically targets Apple Silicon users, scanning the HuggingFace hub cache for MLX-formatted weights.
*   **llama.cpp**: Focuses on GGUF files, including logic to select the "best" quantization shard if multiple are present.
*   **Docker Model Runner**: Integrates with containerized environments to run models within isolated Docker or Podman containers.

For details on specific runtime configurations and environment variables, see [Supported Runtimes](#6.2).

Sources: [llmfit-core/src/providers.rs:1-190]()

---

