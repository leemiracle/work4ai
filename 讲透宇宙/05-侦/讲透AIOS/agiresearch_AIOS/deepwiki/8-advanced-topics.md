<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 8 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ollama.yml](.github/workflows/test-ollama.yml)
- [.github/workflows/test-qdrant.yml](.github/workflows/test-qdrant.yml)
- [aios-rs/Cargo.toml](aios-rs/Cargo.toml)
- [aios/llm_core/routing.py](aios/llm_core/routing.py)

</details>



This page covers advanced configuration, optimization, and extension topics for AIOS. It includes advanced LLM routing strategies, context management for long-running generations, scheduler optimization techniques, vector database backend selection, and performance tuning guidelines.

For basic configuration, see [Configuration System](#4.1). For deployment options, see [Deployment Modes](#4.2). For testing infrastructure details, see [Testing and CI/CD](#8.1). For information about the experimental Rust rewrite, see [Rust Rewrite (aios-rs)](#8.2).

## Advanced LLM Configuration

### Smart Routing for Cost Optimization

AIOS supports two routing strategies for LLM requests: Sequential (round-robin) and Smart (cost/performance-aware). The routing strategy is selected via the `RouterStrategy` enumeration [aios/llm_core/routing.py:49-52]().

#### Routing Strategy Architecture

```mermaid
graph TB
    subgraph "Configuration"
        ConfigYAML["config.yaml<br/>router.strategy"]
        RouterEnum["RouterStrategy Enum<br/>Sequential | Smart"]
    end
    
    subgraph "LLM Adapter Initialization"
        LLMAdapter["LLMAdapter.__init__"]
        RouterFactory["Router Factory"]
    end
    
    subgraph "Sequential Routing"
        SeqRouter["SequentialRouting<br/>routing.py:53-121"]
        RoundRobin["Round-robin selection<br/>get_model_idxs"]
    end
    
    subgraph "Smart Routing"
        SmartRouter["SmartRouting<br/>routing.py:182-191"]
        QueryStore["QueryStore<br/>ChromaDB/Qdrant<br/>Historical queries"]
        CostAPI["get_cost_per_token<br/>litellm.model_cost<br/>Live pricing"]
        Optimizer["LP Optimizer<br/>pulp.LpProblem<br/>Cost minimization"]
    end
    
    ConfigYAML --> RouterEnum
    RouterEnum --> LLMAdapter
    LLMAdapter --> RouterFactory
    
    RouterFactory -->|"strategy==Sequential"| SeqRouter
    RouterFactory -->|"strategy==Smart"| SmartRouter
    
    SeqRouter --> RoundRobin
    
    SmartRouter --> QueryStore
    SmartRouter --> CostAPI
    SmartRouter --> Optimizer
    
    QueryStore -->|"Similar queries"| Optimizer
    CostAPI -->|"Input/output prices"| Optimizer
```
**Sources:** [aios/llm_core/routing.py:49-52](), [aios/llm_core/routing.py:53-121](), [aios/llm_core/routing.py:182-191]()

#### Sequential Routing
The `SequentialRouting` class implements a round-robin selection strategy. It ensures that multiple models are utilized in sequence, distributing queries evenly across available configurations [aios/llm_core/routing.py:53-79]().

#### Smart Routing
The `SmartRouting` class is a cost- and performance-aware router [aios/llm_core/routing.py:182-191](). It features:
*   **Live Pricing**: Fetches current `input_cost_per_token` and `output_cost_per_token` from `litellm.model_cost` [aios/llm_core/routing.py:123-132]().
*   **Automatic Bootstrapping**: Downloads a prepared JSONL corpus from Google Drive using `gdown` to initialize the local `QueryStore` on first run [aios/llm_core/routing.py:185-187]().
*   **Token Estimation**: Uses `litellm.token_counter` to calculate lengths for optimization constraints [aios/llm_core/routing.py:134-138]().

## Testing and CI/CD

AIOS uses GitHub Actions for continuous integration, specifically focusing on integration testing for resource managers like LLMs and Vector Databases.

For details, see [Testing and CI/CD](#8.1).

### Integration Test Patterns
The codebase utilizes specific workflows to validate external dependencies:
*   **Ollama Integration**: The `test-ollama.yml` workflow installs the Ollama binary, serves it in the background, pulls models like `qwen3:1.7b`, and launches the AIOS kernel to run unit tests against the live local LLM [ .github/workflows/test-ollama.yml:44-83]().
*   **Qdrant Integration**: The `test-qdrant.yml` workflow uses a Docker service container for `qdrant/qdrant:latest` and runs `tests.modules.test_qdrant_integration` with the `VECTOR_DB_BACKEND` set to `qdrant` [.github/workflows/test-qdrant.yml:21-57]().

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Service as External Service (Ollama/Qdrant)
    participant Kernel as AIOS Kernel
    participant Test as unittest
    
    GHA->>Service: Start Service (Background/Docker)
    GHA->>Kernel: launch_kernel.sh
    GHA->>Test: python -m unittest
    Test->>Kernel: Syscall (POST /query)
    Kernel->>Service: Resource Request
    Service-->>Kernel: Data/Inference
    Kernel-->>Test: Syscall Response
    Test-->>GHA: Exit Code
```
**Sources:** [.github/workflows/test-ollama.yml:44-83](), [.github/workflows/test-qdrant.yml:21-57]()

## Rust Rewrite (aios-rs)

The `aios-rs` project is an experimental scaffold aiming to port the core AIOS framework to Rust for improved performance and safety [aios-rs/Cargo.toml:1-5]().

For details, see [Rust Rewrite (aios-rs)](#8.2).

### Core Architecture Traits
The rewrite defines the system through six fundamental traits that mirror the Python resource managers:
1.  `ContextManager`
2.  `LLMAdapter`
3.  `MemoryManager`
4.  `Scheduler`
5.  `StorageManager`
6.  `ToolManager`

The current implementation provides placeholder structures and basic dependency management via `anyhow` [aios-rs/Cargo.toml:10-12]().

**Sources:** [aios-rs/Cargo.toml:1-12]()

---

