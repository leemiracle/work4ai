<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WebWorld · page 2 Configuration System · fetched 2026-11-18 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/global_config.yaml](config/global_config.yaml)
- [config/model_config.yaml](config/model_config.yaml)
- [config/task_config.yaml](config/task_config.yaml)

</details>



The WebWorld system is controlled by three primary YAML configuration files located in the `config/` directory. These files decouple the execution logic from the environment settings, model parameters, and task datasets, allowing for rapid experimentation without modifying the core Python codebase.

### Configuration Overview

The system architecture relies on these configurations to manage the lifecycle of an evaluation run:
1.  **Execution Orchestration**: Defining how many threads to use and which tasks to run.
2.  **Resource Mapping**: Mapping task identifiers to physical `.jsonl` or `.json` data files.
3.  **Model Backends**: Configuring the specific LLM (local or API-based) used for both the world model predictions and the evaluation judgment.

#### System Configuration Flow

The following diagram illustrates how the configuration files interact with the core system components.

**Configuration to Code Entity Mapping**
```mermaid
graph TD
    subgraph "YAML Configuration Space"
        GC["global_config.yaml"]
        TC["task_config.yaml"]
        MC["model_config.yaml"]
    end

    subgraph "Code Entity Space"
        P["core/pipeline.py: Pipeline"]
        TF["core/task_factory.py: TaskFactory"]
        UA["core/serve/unified_api.py: unified_call"]
    end

    GC -->|threading_config| P
    GC -->|selected_tasks| TF
    TC -->|task_path mapping| TF
    TC -->|evaluation_model| UA
    MC -->|backend & params| UA
```
Sources: [config/global_config.yaml:1-64](), [config/task_config.yaml:1-25](), [config/model_config.yaml:1-38]()

---

### 2.1 Global and Task Configuration

The execution behavior and data sources are split between `global_config.yaml` and `task_config.yaml`. 

*   **Global Configuration**: Controls the concurrency level of the evaluation pipeline via `inference_workers` and `evaluation_workers` [config/global_config.yaml:3-5](). It also contains the `selected_tasks` list, which determines which benchmarks the `Pipeline` will execute during a run [config/global_config.yaml:8-44]().
*   **Task Configuration**: Acts as a registry that maps task names (e.g., `fine_grained`, `Web2NAL`) to their respective data file paths [config/task_config.yaml:3-17](). Additionally, it specifies the `evaluation_model`, which is typically a high-reasoning model (like GPT-4o) used to judge the factuality of the world model's outputs [config/task_config.yaml:19-25]().

For details, see [Global and Task Configuration](#2.1).

**Sources**: [config/global_config.yaml:1-64](), [config/task_config.yaml:1-25]()

---

### 2.2 Model Backend Configuration

The `model_config.yaml` file defines the "Model Under Test." It specifies the backend driver to use and the generation hyperparameters that govern the world model's responses.

The system supports four primary backends:
*   `dlc`: Local vLLM or Alibaba DLC endpoints [config/model_config.yaml:3]().
*   `dashscope`: Alibaba Cloud DashScope API [config/model_config.yaml:19]().
*   `huggingface`: Local inference via the Transformers library [config/model_config.yaml:28]().
*   `openai`: OpenAI-compatible API providers [config/model_config.yaml:33]().

**Backend Selection Logic**
```mermaid
graph LR
    subgraph "model_config.yaml"
        B["backend: 'dlc' | 'openai' | 'dashscope' | 'huggingface'"]
        P["params: temperature, top_p, max_tokens"]
    end

    subgraph "core/serve/unified_api.py"
        UC["unified_call()"]
    end

    B --> UC
    P --> UC
    UC -->|dispatch| D1["oai.py"]
    UC -->|dispatch| D2["dlc.py"]
    UC -->|dispatch| D3["dashscope.py"]
    UC -->|dispatch| D4["huggingface.py"]
```
Sources: [config/model_config.yaml:1-38](), [core/serve/unified_api.py:1-50]()

For details, see [Model Backend Configuration](#2.2).

**Sources**: [config/model_config.yaml:1-38]()

---

### Summary Table of Configuration Files

| File | Primary Role | Key Parameters |
| :--- | :--- | :--- |
| `global_config.yaml` | Execution Control | `inference_workers`, `selected_tasks`, `sample_num` |
| `task_config.yaml` | Data & Judge Registry | `eval_data` paths, `evaluation_model` (backend/model) |
| `model_config.yaml` | Model Under Test | `backend`, `model` identifier, `temperature`, `max_tokens` |

Sources: [config/global_config.yaml:1-64](), [config/task_config.yaml:1-25](), [config/model_config.yaml:1-38]()

---

