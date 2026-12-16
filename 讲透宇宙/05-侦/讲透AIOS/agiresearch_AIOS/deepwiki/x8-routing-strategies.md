<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page Routing Strategies · fetched 2026-11-16 -->

# Routing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ollama.yml](.github/workflows/test-ollama.yml)
- [.github/workflows/test-qdrant.yml](.github/workflows/test-qdrant.yml)
- [aios/llm_core/adapter.py](aios/llm_core/adapter.py)
- [aios/llm_core/routing.py](aios/llm_core/routing.py)

</details>



## Purpose and Scope

This page documents the **routing strategies** used by the `LLMAdapter` to select which LLM backend should handle incoming requests. AIOS supports multiple LLM backends simultaneously (e.g., OpenAI, Ollama, vLLM), and the routing strategy determines how requests are distributed across these backends.

For information about the LLM backends themselves and how to configure them, see [LLM Backends](). For context management during LLM generation, see [Context Management for LLMs]().

**Sources:** [aios/llm_core/routing.py:1-47](), [aios/llm_core/adapter.py:60-109]()

---

## Overview

AIOS provides two routing strategies defined in the `RouterStrategy` class:

1. **Sequential Routing** (`sequential`): Round-robin distribution across configured models.
2. **Smart Routing** (`smart`): Cost and performance-aware selection using historical query data and linear programming.

The routing strategy is configured in `config.yaml` under `llms.router.strategy` and initialized when the `LLMAdapter` is created during system startup.

**Sources:** [aios/llm_core/routing.py:49-51](), [aios/llm_core/adapter.py:128-143]()

---

## Routing Strategy Selection Flow

The following diagram illustrates how the `LLMAdapter` selects and initializes the routing strategy based on the system configuration.

```mermaid
graph TD
    ConfigYAML["config.yaml<br/>llms.router.strategy"]
    InitLLM["initialize_llm_cores()<br/>runtime/launch.py"]
    LLMAdapter["LLMAdapter.__init__()<br/>aios/llm_core/adapter.py"]
    
    CheckStrategy{"routing_strategy == ?"}
    SeqRouter["SequentialRouting<br/>aios/llm_core/routing.py"]
    SmartRouter["SmartRouting<br/>aios/llm_core/routing.py"]
    
    ExecuteSyscalls["execute_llm_syscalls()<br/>aios/llm_core/adapter.py"]
    GetModelIdx["router.get_model_idxs()<br/>aios/llm_core/routing.py"]
    
    ConfigYAML --> InitLLM
    InitLLM --> LLMAdapter
    LLMAdapter --> CheckStrategy
    
    CheckStrategy -->|"sequential"| SeqRouter
    CheckStrategy -->|"smart"| SmartRouter
    
    SeqRouter --> ExecuteSyscalls
    SmartRouter --> ExecuteSyscalls
    
    ExecuteSyscalls --> GetModelIdx
    GetModelIdx --> ExecuteSyscalls
```

**Sources:** [aios/llm_core/adapter.py:128-143](), [aios/llm_core/adapter.py:331-396]()

---

## Sequential Routing

### How It Works

`SequentialRouting` implements a round-robin selection strategy. It iterates through a list of available language models and returns their corresponding index based on the query distribution.

**Algorithm:**
1. For each incoming query, examine the `selected_llm_list` provided by the request.
2. Compare the names in the list against `available_models` (extracted from `self.llm_configs`).
3. Return the index of the first matching model found in `self.llm_configs`.
4. If no match is found or the list is empty, it defaults to index 0.

**Sources:** [aios/llm_core/routing.py:53-121]()

### Implementation Details

```mermaid
graph LR
    Request["LLMQuery<br/>selected_llm_lists"]
    GetModelIdx["get_model_idxs()<br/>SequentialRouting.get_model_idxs"]
    
    subgraph "Selection Logic"
        IterateList["Iterate through<br/>selected_llm_list"]
        CheckAvail{"selected_llm['name'] in<br/>available_models?"}
        ReturnIdx["Return index in<br/>llm_configs"]
        DefaultIdx["Return index 0"]
    end
    
    Request --> GetModelIdx
    GetModelIdx --> IterateList
    IterateList --> CheckAvail
    CheckAvail -->|Yes| ReturnIdx
    CheckAvail -->|No| IterateList
    IterateList -->|"End of list"| DefaultIdx
```

**Key Code Entities:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `SequentialRouting` class | [aios/llm_core/routing.py:53]() | Implements round-robin routing |
| `get_model_idxs()` | [aios/llm_core/routing.py:87-121]() | Core selection logic for batch queries |
| `self.llm_configs` | [aios/llm_core/routing.py:81]() | List of all configured model backends |

**Sources:** [aios/llm_core/routing.py:53-121]()

---

## Smart Routing

### How It Works

`SmartRouting` is a cost and performance-aware router. It uses a vector database of historical queries to predict the best model for a new request and optimizes the selection using linear programming to minimize cost while maintaining a specified model coverage.

**Algorithm:**
1. **Query Transformation**: Convert incoming message history into a single string using `messages_to_query()`.
2. **Historical Lookup**: Search the `QueryStore` (ChromaDB or Qdrant) for the top `k` similar historical queries.
3. **Live Pricing**: Fetch current token pricing for all models using `litellm.model_cost`.
4. **Optimization**: Solve a Linear Programming (LP) problem using the `pulp` library to minimize `TotalCost` while ensuring each model handles at least a `min_coverage` fraction of requests.

**Sources:** [aios/llm_core/routing.py:123-132](), [aios/llm_core/routing.py:182-191](), [aios/llm_core/routing.py:400-500]()

### QueryStore Architecture

The `QueryStore` handles the persistence and retrieval of query history. It supports automatic bootstrapping by downloading a prepared corpus from Google Drive if the local database is empty.

```mermaid
graph TB
    subgraph "SmartRouting Initialization"
        SmartRouter["SmartRouting.__init__()"]
        QueryStore["QueryStore.__init__()"]
        CheckBackend{"vector_db_backend?"}
        
        ChromaClient["chromadb.PersistentClient"]
        QdrantClient["QdrantClient"]
        
        CheckBootstrap{"Collection<br/>count == 0?"}
        Bootstrap["_bootstrap_from_drive()"]
        GDownload["gdown.download()"]
    end
    
    subgraph "Data Sources"
        DriveURL["bootstrap_url<br/>(from config.yaml)"]
        JSONLData["Query history<br/>(JSONL format)"]
        VectorDB["Vector Database<br/>(Chroma or Qdrant)"]
    end
    
    SmartRouter --> QueryStore
    QueryStore --> CheckBackend
    
    CheckBackend -->|"chroma"| ChromaClient
    CheckBackend -->|"qdrant"| QdrantClient
    
    ChromaClient --> CheckBootstrap
    QdrantClient --> CheckBootstrap
    
    CheckBootstrap -->|Yes| Bootstrap
    Bootstrap --> GDownload
    GDownload --> DriveURL
    DriveURL --> JSONLData
    JSONLData --> VectorDB
```

**Sources:** [aios/llm_core/routing.py:197-239](), [aios/llm_core/routing.py:265-281]()

### Cost Optimization and LP Solver

Smart routing uses the `pulp` library to define and solve the optimization problem.

*   **Objective**: `LpMinimize` the sum of `(InputTokens * InputCost + OutputTokens * OutputCost)` across all models.
*   **Constraints**:
    *   Each request must be assigned to exactly one model.
    *   Models must be present in the request's `selected_llm_list`.
    *   Model usage must meet `min_coverage` thresholds.

**Sources:** [aios/llm_core/routing.py:123-132](), [aios/llm_core/routing.py:400-500]()

### Message to Query Conversion

The `messages_to_query()` function converts complex message histories into search strings for the vector database using various strategies:

| Strategy | Logic |
|----------|-------|
| `last_user` | Returns the content of the most recent user message. |
| `concat_users` | Concatenates all user messages in the history. |
| `concat_all` | Concatenates all messages with role labels (e.g., "USER: ..."). |
| `summarize` | Uses a small LLM (`gpt-4o-mini`) to summarize the history into a concise query. |

**Sources:** [aios/llm_core/routing.py:140-180]()

---

## Configuration via config.yaml

Routing strategies are configured in the `llms` section of the `config.yaml` file.

```yaml
llms:
  models:
    - name: "gpt-4o-mini"
      backend: "openai"
    - name: "qwen3:1.7b"
      backend: "ollama"
  
  router:
    # Options: "sequential" or "smart"
    strategy: "smart"
    # Required for smart routing bootstrap
    bootstrap_url: "https://drive.google.com/file/d/..."
```

**Key Configuration Parameters:**

| Parameter | Description |
|-----------|-------------|
| `strategy` | Defines the routing class to instantiate in `LLMAdapter`. |
| `bootstrap_url` | The URL used by `SmartRouting._bootstrap_from_drive()` to fetch initial query data. |
| `VECTOR_DB_BACKEND` | Environment variable (or storage config) determining if `QueryStore` uses Chroma or Qdrant. |

**Sources:** [aios/config/config.yaml:14-68](), [aios/llm_core/adapter.py:128-143](), [aios/llm_core/routing.py:204-210]()

---

## Integration in LLMAdapter

The `LLMAdapter` acts as the orchestrator for the routing process during syscall execution.

1.  **Initialization**: In `__init__`, the adapter reads the configuration and creates either a `SequentialRouting` or `SmartRouting` instance.
2.  **Routing**: In `execute_llm_syscalls`, the adapter calls `self.router.get_model_idxs(selected_llm_lists, queries)`.
3.  **Dispatch**: The returned indices are used to group requests and send them to the appropriate `LLMBackend` via `ThreadPoolExecutor`.

**Sources:** [aios/llm_core/adapter.py:128-143](), [aios/llm_core/adapter.py:396-405](), [aios/llm_core/adapter.py:427-455]()

---

