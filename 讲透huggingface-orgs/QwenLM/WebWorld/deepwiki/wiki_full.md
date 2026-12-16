# Page: WebWorld Overview

# WebWorld Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/inference_case.png](assets/inference_case.png)
- [assets/overview.png](assets/overview.png)

</details>



**WebWorld** is a large-scale browser simulator and world model series designed to address the data scarcity and safety risks associated with training web agents in real-world environments [README.md:14-16](). By modeling web dynamics at scale, WebWorld allows agents to generalize across diverse web interfaces through simulated interaction trajectories rather than live network requests [README.md:16-17]().

## System Purpose and Capabilities

WebWorld serves as a "world model" for the web, predicting the next state of a browser given a current state and a specific action [README.md:101-124]().

*   **Large-Scale Simulation**: Trained on over 1M real-world web interaction trajectories [README.md:20]().
*   **Long-Horizon Tracking**: Supports multi-turn simulations exceeding 30 steps while maintaining state consistency [README.md:21]().
*   **Multi-Format Support**: Capable of predicting states in Accessibility (A11y) Trees, HTML, XML, Markdown, and natural language [README.md:22]().
*   **Causal Reasoning**: Utilizes a two-stage training curriculum to first inject web dynamics and then activate explicit causal reasoning [README.md:23]().

## Subsystems Overview

The codebase is organized into two primary functional areas: evaluation and interaction.

### 1. WebWorld-Bench (Evaluation)
The intrinsic evaluation framework measures the model's accuracy as a simulator. It uses two primary metrics:
*   **Factuality Score**: Evaluates the functional correctness of predicted state transitions [README.md:39]().
*   **Web Turing Score**: Measures perceptual realism through adversarial discrimination [README.md:39]().

### 2. Interactive Demo
The demo subsystem simulates a closed-loop interaction between an **Agent** (decision-maker) and the **WebWorld Model** (the environment) [README.md:91-93](). This allows users to observe agent navigation without a live internet connection.

### System Architecture Diagram
The following diagram illustrates the relationship between the evaluation pipeline, the interactive demo, and the underlying model backends.

**WebWorld System Architecture**
```mermaid
graph TD
    subgraph "Evaluation_Layer"
        [core/pipeline.py] --> [core/runner.py]
        [core/runner.py] --> [core/evaluation.py]
    end

    subgraph "Interaction_Layer"
        [demo/demo.py] --> [demo/llm_client.py]
        [demo/demo.py] --> [demo/world_model_context.py]
    end

    subgraph "Model_Serving_Layer"
        [core/serve/unified_api.py] --> [core/serve/huggingface.py]
        [core/serve/unified_api.py] --> [core/serve/oai.py]
        [core/serve/unified_api.py] --> [core/serve/dlc.py]
        [core/serve/unified_api.py] --> [core/serve/dashscope.py]
    end

    [core/runner.py] -- "calls" --> [core/serve/unified_api.py]
    [demo/llm_client.py] -- "calls" --> [core/serve/unified_api.py]
```
Sources: [README.md:89-96](), [core/serve/unified_api.py:1-10]().

## Model Variants

WebWorld provides a family of models based on the Qwen3 architecture, varying in parameter count to balance simulation fidelity and inference speed [README.md:27-31]().

| Model | Base Architecture | Parameters |
| :--- | :--- | :--- |
| `WebWorld-8B` | Qwen3-8B | 8 Billion |
| `WebWorld-14B` | Qwen3-14B | 14 Billion |
| `WebWorld-32B` | Qwen3-32B | 32 Billion |

For detailed information on the training process and architecture, see [Model Architecture and Training](#1.2).

## Core Concepts and Data Flow

The system bridges the gap between natural language instructions and code-based web representations (like the A11y tree).

**Prompt to Prediction Data Flow**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A["User Query / Task"]
        B["System Prompt"]
    end

    subgraph "Code_Entity_Space"
        C["current_state (A11y/HTML)"]
        D["action (click/type/scroll)"]
        E["WebWorldModelTask.generate_prompt"]
        F["unified_call"]
        G["Predicted next_state"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```
Sources: [README.md:106-125](), [core/serve/unified_api.py:1-5]().

## Getting Started and Further Reading

To begin using WebWorld, you must install dependencies and extract the evaluation data [README.md:80-85]().

*   **[Getting Started](#1.1)**: Detailed setup instructions, environment variables, and execution guides for `main.py` and `demo.py`.
*   **[Model Architecture and Training](#1.2)**: Deep dive into the Qwen3-based variants and the two-stage training curriculum.
*   **[Configuration System](#2)**: Explanation of `global_config.yaml`, `task_config.yaml`, and `model_config.yaml`.
*   **[Core Evaluation Framework](#3)**: Details on the `Pipeline`, `TaskRunner`, and metric calculation logic.
*   **[Interactive Demo (demo/)](#5)**: How the agent-world simulation loop is implemented in the `demo/` directory.

Sources: [README.md:80-98]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [main.py](main.py)
- [requirements.txt](requirements.txt)

</details>



This page provides the technical instructions for setting up the WebWorld environment, configuring its dependencies, and executing both the evaluation benchmark and the interactive simulation demo.

## Overview
WebWorld is a browser simulator and world model framework. The codebase is structured to support two primary workflows:
1.  **WebWorld-Bench**: A large-scale evaluation pipeline for measuring a model's causal reasoning and web dynamics prediction capabilities.
2.  **Interactive Demo**: A simulation loop where an autonomous agent interacts with the WebWorld model acting as the environment.

### Data Flow: System Initialization
The following diagram illustrates how the system initializes from configuration files to the execution of the main benchmark pipeline.

**System Bootstrapping and Pipeline Initialization**
```mermaid
graph TD
    subgraph "Configuration Files"
        G_CFG["global_config.yaml"]
        T_CFG["task_config.yaml"]
        M_CFG["model_config.yaml"]
    end

    subgraph "Initialization Logic (main.py)"
        LOAD["load_yaml_config()"]
        SEED["set_global_seed(42)"]
        PATH["Construct output_dir: ./results/{model_name}"]
    end

    subgraph "Core Entity Space"
        PIPELINE["Class: Pipeline"]
        FACTORY["Class: TaskFactory"]
        REGISTRY["TaskFactory._tasks"]
    end

    G_CFG & T_CFG & M_CFG --> LOAD
    LOAD --> SEED
    SEED --> PATH
    PATH --> PIPELINE
    FACTORY --> REGISTRY
    REGISTRY -.->|"Registers Tasks"| PIPELINE
    PIPELINE -->|"pipeline.run_all()"| EXEC["Execution Loop"]
```
Sources: [main.py:11-51](), [main.py:6-9]()

---

## Environment Setup

### Prerequisites
The system requires Python 3.x and several core libraries for tensor operations, API communication, and robust JSON parsing.

**Dependencies (`requirements.txt`)**
*   **Core**: `pyyaml`, `numpy`, `torch`, `tqdm`.
*   **Data Handling**: `jsonlines` for result logging and `json-repair` for handling malformed LLM outputs [requirements.txt:6-7]().
*   **Model Backends**: `openai`, `dashscope`, and `transformers` for local or remote inference [requirements.txt:10-12]().

### Installation
1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Ensure the directory structure is respected. The system expects a `config/` directory containing the YAML files and a `data/` directory (often provided as `data.tar.gz`) containing the benchmark tasks.

### File System Conventions
The codebase uses a specific `.gitignore` strategy to manage generated artifacts and environment secrets:
*   **`results/`**: All benchmark outputs, including logs and final scores, are stored here and ignored by version control [ .gitignore:22]().
*   **`.env`**: Used for storing API keys (e.g., `OPENAI_API_KEY`, `DASHSCOPE_API_KEY`) [.gitignore:29]().
*   **Temporary Files**: Files ending in `.tmp` or `.tmp_rewrite` are used during atomic file updates in the `Pipeline` class to prevent data loss [.gitignore:25-26]().

---

## Running the Benchmark (main.py)

The `main.py` script is the entry point for the evaluation framework. It orchestrates the loading of tasks and the execution of the `Pipeline`.

### Configuration Loading
The script loads three distinct YAML files to configure the run:
1.  **`task_config.yaml`**: Defines global parameters for specific task types (e.g., file paths, evaluation environments) [main.py:19]().
2.  **`global_config.yaml`**: Controls high-level execution, such as `selected_tasks` and threading [main.py:20]().
3.  **`model_config.yaml`**: Specifies the model backend (OpenAI, HuggingFace, etc.) and generation parameters [main.py:21]().

### Execution Logic
1.  **Task Selection**: The script iterates through `selected_tasks` from the global config, merging specific task arguments with general task parameters [main.py:30-36]().
2.  **Output Management**: Results are organized by model name. The script automatically creates a directory at `./results/<model_name>/` and initializes a `.jsonl` file for output [main.py:39-47]().
3.  **Pipeline Invocation**: The `Pipeline` class is instantiated with the merged configurations and the `run_all()` method is called to begin the multi-threaded evaluation [main.py:50-51]().

Sources: [main.py:18-53]()

---

## Running the Interactive Demo

The interactive demo (located in `demo/demo.py`) provides a loop where a "Web Agent" attempts to complete a task, and the "WebWorld Model" predicts the resulting state of the browser.

### Interaction Workflow
The demo utilizes a specialized `LLMClient` to communicate with the model backends defined in `core/serve/`.

**Interactive Simulation Data Flow**
```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant D as demo.py (Main Loop)
    participant A as LLMClient (Agent)
    participant W as LLMClient (World Model)
    participant P as TrajectoryLogger

    U->>D: Start Simulation
    loop Until Terminal or Max Steps
        D->>A: build_agent_prompt()
        A-->>D: Return Action (e.g., click, type)
        D->>D: parse_response()
        D->>W: Query World Model (Action + Current State)
        W-->>D: Predict Next State (A11y Tree/HTML)
        D->>P: log_step() (Save to HTML)
    end
    D->>U: Simulation Complete (See results/demo_*)
```
Sources: [main.py:38-47](), [core/pipeline.py:15-30]() (Note: Demo logic is described in section 5.1 of the documentation structure).

### Output Directory: `results/`
The `results/` directory is the central hub for all generated data. When running `main.py`, it populates as follows:
*   `results/<model_name>/<model_name>.jsonl`: The primary output containing every prompt, model response, and evaluation score [main.py:41-45]().
*   `results/<model_name>/<task_name>.infer.log`: Intermediate inference logs.
*   `results/<model_name>/<task_name>.eval.log`: Intermediate evaluation logs.

Sources: [main.py:38-47](), [.gitignore:21-22]()

---

# Page: Model Architecture and Training

# Model Architecture and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/inference_case.png](assets/inference_case.png)

</details>



This page details the architectural design and training methodology of the WebWorld model series. WebWorld is a family of large-scale browser simulators designed to predict the next state of a web environment given a current state and a user/agent action.

## Model Family

WebWorld is built upon the **Qwen3** base model architecture, specifically optimized for long-horizon web simulation [README.md:27-31](). The family includes three variants to balance inference speed and simulation fidelity:

| Model | Base Architecture | Parameters | Key Capability |
|---|---|---|---|
| **WebWorld-8B** | Qwen3-8B | 8B | High-speed simulation, suitable for rapid agent training [README.md:29](). |
| **WebWorld-14B** | Qwen3-14B | 14B | Balanced performance for complex multi-tab scenarios [README.md:30](). |
| **WebWorld-32B** | Qwen3-32B | 32B | Highest factuality and reasoning for deep web trajectories [README.md:31](). |

These models support multi-format state representations, including Accessibility (A11y) Trees, HTML, XML, Markdown, and natural language [README.md:22]().

Sources: [README.md:27-31](), [README.md:22]()

## Training Curriculum

The models undergo a two-stage training curriculum designed to transition from general web knowledge to precise causal world modeling [README.md:23]().

### Stage 1: Web Dynamics Injection
In this stage, the model is exposed to over **1 million real-world web interaction trajectories** [README.md:20](). The goal is to inject broad knowledge of how web elements (buttons, inputs, links) typically behave across diverse domains.

### Stage 2: Causal Reasoning Activation
The second stage focuses on explicit causal reasoning. The model is trained to generate a `<reason>` block before predicting the next state. This internal monologue forces the model to analyze the action's intent and its expected effect on the DOM structure before committing to a state transition [README.md:23]().

### Data Pipeline
The training data is curated via a **hierarchical data pipeline** that captures transitions at various granularities:
1.  **Element-level transitions**: Focused changes to specific nodes.
2.  **Page-level transitions**: Full DOM updates after navigation or heavy JS execution.
3.  **Multi-turn trajectories**: Consistent state tracking over 30+ steps [README.md:21]().

Sources: [README.md:20-23]()

## Inference Interface

WebWorld models are compatible with the HuggingFace `AutoModelForCausalLM` interface. For benchmark evaluation and the interactive demo, the system uses a unified API layer to manage communication with the models [README.md:89]().

### System Prompt and Format
The model expects a specific system prompt to trigger its world-modeling behavior. It must strictly output the resulting page state without additional conversational filler [README.md:119-124]().

**System Prompt Implementation:**
```python
system_prompt = (
    "You are a web world model. I will provide you with an initial page state "
    "and a sequence of actions. For each action, predict the resulting page state.\n"
    "Strictly maintain the original format. Output only the full page state "
    "without explanations, code, or truncation."
)
```
[README.md:119-124]()

### Data Flow: From Code to Model Space
The following diagram illustrates how the codebase transforms internal state representations into model inputs and handles the resulting output.

**Interaction Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["demo/demo.py"] -- "queries" --> B["demo/llm_client.py"]
        B -- "calls" --> C["core/serve/unified_api.py"]
        C -- "dispatches" --> D["core/serve/huggingface.py"]
    end

    subgraph "Natural Language Space (Model Space)"
        D -- "Format Prompt" --> E["System Prompt + Current State + Action"]
        E -- "Inference" --> F["WebWorld Model (8B/14B/32B)"]
        F -- "Generates" --> G["Predicted Next State"]
    end

    G -- "Return String" --> D
    D -- "Clean Output" --> C
    C -- "ParsedResponse" --> A
```
Sources: [README.md:107-124](), [README.md:89](), [demo/demo.py:1-98](), [core/serve/unified_api.py:1-40]()

## Implementation Details

### Model Loading
Models are loaded with `bfloat16` precision to optimize memory usage while maintaining numerical stability for long-horizon tracking [README.md:115]().

**Loading Logic Snippet:**
```python
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    trust_remote_code=True,
).eval()
```
[README.md:112-117]()

### Inference Pipeline
The `core/serve/unified_api.py` serves as the primary entry point for all model interactions, abstracting the differences between local HuggingFace loading and remote API calls [README.md:89]().

**Inference Sequence**
```mermaid
sequenceDiagram
    participant P as core/pipeline.py
    participant U as core/serve/unified_api.py
    participant H as core/serve/huggingface.py
    participant M as WebWorld Model (HF)

    P->>U: unified_call(model_config, prompt)
    U->>H: huggingface_call(model_id, prompt, params)
    H->>M: model.generate(input_ids)
    M-->>H: token_stream
    H->>H: decode_and_clean()
    H-->>U: raw_text
    U->>U: remove_reason_tags()
    U-->>P: final_state_string
```
Sources: [core/serve/unified_api.py:1-40](), [README.md:112-117](), [core/pipeline.py:1-100]()

Sources: [README.md:107-124](), [README.md:89](), [core/serve/unified_api.py:1-40]()

---

# Page: Configuration System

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

# Page: Global and Task Configuration

# Global and Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/global_config.yaml](config/global_config.yaml)
- [config/task_config.yaml](config/task_config.yaml)

</details>



The WebWorld evaluation framework is governed by two primary configuration files: `global_config.yaml` and `task_config.yaml`. These files control the execution environment, define the scope of the benchmark, map task identifiers to physical data paths, and configure the automated judge model used for scoring.

## Global Configuration (`global_config.yaml`)

The `global_config.yaml` file acts as the primary orchestrator for the execution engine. It defines the concurrency limits for the system and specifies which tasks should be executed during a benchmark run.

### Threading and Concurrency
The system utilizes a multi-threaded approach to handle high-latency operations such as LLM inference and evaluation calls.
*   **`inference_workers`**: Determines the number of concurrent threads used to call the model under test [config/global_config.yaml:4]().
*   **`evaluation_workers`**: Determines the number of concurrent threads used to call the judge model (e.g., GPT-4o) for scoring responses [config/global_config.yaml:5]().

### Task Selection
The `selected_tasks` section defines an array of tasks to be processed by the `Pipeline`. Each entry specifies:
*   **`task_path`**: A hierarchical string (e.g., `WEB_WORLD_MODEL_EVALUATION/long`) that maps to entries in `task_config.yaml` [config/global_config.yaml:9]().
*   **`args`**: Task-specific parameters, most notably `sample_num`, which limits the number of data points processed from the source file to control evaluation costs and time [config/global_config.yaml:11]().

**Sources:** [config/global_config.yaml:3-44]()

## Task Configuration (`task_config.yaml`)

The `task_config.yaml` file serves as a registry for data locations and defines the parameters for the automated evaluation judge.

### Data Path Mapping
The configuration maps logical task names to physical file paths on disk. These are categorized into two main types:
1.  **Evaluation Data (`eval_data`)**: Standard benchmark datasets provided in `.jsonl` or `.json` formats (e.g., `base`, `fine_grained`, `long`) [config/task_config.yaml:4-12]().
2.  **Evaluation Environments (`eval_envs`)**: Domain-specific environment data (e.g., `api_service`, `web_browser`) [config/task_config.yaml:13-17]().

### Evaluation Model Settings
The `evaluation_model` block configures the backend used for computing `action_effect_accuracy_score` and `plausibility_score`. Unlike the model under test (which is configured in `model_config.yaml`), this section specifically targets the judge model.
*   **Backend**: Typically set to `openai` to use high-capability models for judging [config/task_config.yaml:20]().
*   **Model**: Specifies the specific version (e.g., `gpt-4o-2024-11-20`) [config/task_config.yaml:21]().
*   **Params**: Generation hyperparameters including `temperature` and `max_tokens` [config/task_config.yaml:23-24]().

**Sources:** [config/task_config.yaml:3-25]()

## Task Selection and Dispatch Flow

The following diagram illustrates how the `Pipeline` class utilizes these configurations to initialize and dispatch tasks.

### System Configuration Data Flow
```mermaid
graph TD
    subgraph "Configuration Space"
        GC["global_config.yaml"]
        TC["task_config.yaml"]
    end

    subgraph "Code Entity Space"
        P["core/pipeline.py: Pipeline"]
        TF["core/task.py: TaskFactory"]
        WMT["core/task.py: WebWorldModelTask"]
    end

    GC -- "selected_tasks & sample_num" --> P
    TC -- "data_path mapping" --> P
    TC -- "evaluation_model config" --> WMT

    P -- "task_path string" --> TF
    TF -- "instantiates" --> WMT
    WMT -- "loads data from" --> DP["data/*.jsonl"]
```
**Sources:** [config/global_config.yaml:8-44](), [config/task_config.yaml:3-17](), [config/task_config.yaml:19-25]()

## Task Dispatch and Threading Model

When the benchmark starts, the system initializes a pool of workers based on the `global_config.yaml` settings. Tasks are dispatched through the `Pipeline` to `TaskRunner` instances.

### Threading Implementation Detail
| Configuration Key | Code Reference | Purpose |
| :--- | :--- | :--- |
| `inference_workers` | `global_config.yaml:4` | Sets max_workers for `ThreadPoolExecutor` during the `run_inference_multithread` phase. |
| `evaluation_workers` | `global_config.yaml:5` | Sets max_workers for `ThreadPoolExecutor` during the `evaluate_and_save` phase. |
| `sample_num` | `global_config.yaml:11` | Slices the input dataset before dispatching to workers. |

### Logical to Physical Mapping Diagram
This diagram shows how a task defined in the "Natural Language Space" (the user's intent to run a benchmark) is translated into "Code Entity Space" objects.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TaskName["'Long Trajectory Task'"]
    end

    subgraph "Configuration Mapping"
        GC_Entry["global_config: WEB_WORLD_MODEL_EVALUATION/long"]
        TC_Entry["task_config: ./data/web_wm/eval_data/long.json"]
    end

    subgraph "Code Entity Space"
        TR["core/runner.py: TaskRunner"]
        BT["core/task.py: BaseTask"]
        API["core/serve/unified_api.py: unified_call"]
    end

    TaskName --> GC_Entry
    GC_Entry --> TC_Entry
    TC_Entry --> BT
    BT --> TR
    TR --> API
```

**Sources:** [config/global_config.yaml:3-5](), [config/global_config.yaml:9-11](), [config/task_config.yaml:7]()

---

# Page: Model Backend Configuration

# Model Backend Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/model_config.yaml](config/model_config.yaml)

</details>



The Model Backend Configuration system provides a unified interface for interacting with various Large Language Model (LLM) providers. By abstracting the specific API implementations into a single configuration file, `model_config.yaml`, the system allows researchers to switch between local inference, cloud-hosted models, and proprietary APIs without modifying the core evaluation or simulation logic.

## The model_config.yaml File

The `model_config.yaml` file is the central source of truth for model behavior across both the `WebWorld-Bench` evaluation pipeline and the interactive demo [config/model_config.yaml:1-38](). It defines which driver the system uses, which specific model identifier is passed to that driver, and the generation hyperparameters that control the model's output.

### Configuration Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `backend` | String | Specifies the driver module to use. Supported values: `dlc`, `dashscope`, `huggingface`, `openai` [config/model_config.yaml:3-33](). |
| `model` | String | The model identifier or path required by the chosen backend [config/model_config.yaml:4](). |
| `params` | Dictionary | A set of generation hyperparameters passed to the model's inference function [config/model_config.yaml:5-9](). |

### Generation Hyperparameters (`params`)
The `params` block supports standard LLM sampling parameters:
*   **temperature**: Controls randomness. Higher values (e.g., 0.7) increase diversity [config/model_config.yaml:6]().
*   **top_p**: Nucleus sampling threshold [config/model_config.yaml:7]().
*   **max_tokens**: The maximum length of the generated response [config/model_config.yaml:8]().
*   **stream**: Boolean flag to enable or disable streaming responses (supported by `dashscope` and `openai` backends) [config/model_config.yaml:9, 26, 38]().

Sources: [config/model_config.yaml:1-38]()

---

## Backend Implementation and Data Flow

The configuration defined in `model_config.yaml` is consumed by the `unified_call` function in `core/serve/unified_api.py`. This function acts as a router, dispatching requests to the appropriate backend driver based on the `backend` field.

### Natural Language Space to Code Entity Space

The following diagram illustrates how the YAML configuration fields map to the internal Python classes and functions that handle the execution.

**Model Configuration Dispatch Logic**
```mermaid
graph TD
    subgraph "YAML Configuration (model_config.yaml)"
        B_FIELD["backend: 'dlc' | 'openai' | ..."]
        M_FIELD["model: 'Qwen3-8B'"]
        P_FIELD["params: {temperature, ...}"]
    end

    subgraph "Code Entity Space (core/serve/)"
        UNIFIED["unified_call() in unified_api.py"]
        DLC_DRIVER["dlc_call() in dlc.py"]
        OAI_DRIVER["oai_call() in oai.py"]
        DS_DRIVER["dashscope_call() in dashscope.py"]
        HF_DRIVER["hf_call() in huggingface.py"]
    end

    B_FIELD --> UNIFIED
    M_FIELD --> UNIFIED
    P_FIELD --> UNIFIED

    UNIFIED -- "if backend == 'dlc'" --> DLC_DRIVER
    UNIFIED -- "if backend == 'openai'" --> OAI_DRIVER
    UNIFIED -- "if backend == 'dashscope'" --> DS_DRIVER
    UNIFIED -- "if backend == 'huggingface'" --> HF_DRIVER
```
Sources: [config/model_config.yaml:3-38](), [core/serve/unified_api.py:38-100]()

---

## Supported Backends

The system supports four primary backends, each tailored for different deployment environments.

### 1. DLC (Deep Learning Containers / vLLM)
Used primarily for local inference or private clusters. The `dlc` backend typically routes requests to a local vLLM or OpenAI-compatible server endpoint.
*   **Identifier**: `dlc` [config/model_config.yaml:3]()
*   **Typical Model**: `Qwen3-8B`, `qwen3-32b` [config/model_config.yaml:4, 12]()

### 2. DashScope
Alibaba Cloud's model service. It supports advanced parameters like `presence_penalty` and native streaming.
*   **Identifier**: `dashscope` [config/model_config.yaml:19]()
*   **Typical Model**: `qwen-max-2025-01-25` [config/model_config.yaml:20]()

### 3. OpenAI
The official OpenAI API driver, used for models like GPT-4o.
*   **Identifier**: `openai` [config/model_config.yaml:33]()
*   **Typical Model**: `chatgpt-4o-latest` [config/model_config.yaml:34]()

### 4. HuggingFace
Direct integration with the `transformers` library for running models from local weights or the HF Hub.
*   **Identifier**: `huggingface` [config/model_config.yaml:28]()
*   **Typical Model**: Local path or HF Hub ID (e.g., `gpt-oss-20b`) [config/model_config.yaml:29]()

Sources: [config/model_config.yaml:1-38](), [core/serve/unified_api.py:45-75]()

---

## Execution Workflow

When a component (like `TaskRunner` in the evaluation pipeline or `LLMClient` in the demo) needs a model response, it triggers a chain of events starting from the configuration file.

**Inference Execution Sequence**
```mermaid
sequenceDiagram
    participant Config as model_config.yaml
    participant Client as TaskRunner / LLMClient
    participant Unified as unified_api.py:unified_call
    participant Driver as Backend Driver (oai.py, dlc.py, etc.)

    Config->>Client: Load backend, model, and params
    Client->>Unified: Request completion (prompt, config_data)
    Note over Unified: Selects driver based on config_data['backend']
    Unified->>Driver: Call specific driver function
    Driver-->>Unified: Return raw LLM response
    Note over Unified: remove_reason_tags() (if applicable)
    Unified-->>Client: Return cleaned string response
```

### Response Post-Processing
The `unified_call` function performs critical post-processing on the model output. Specifically, it calls `remove_reason_tags` to strip any `<reason>...</reason>` blocks from the output before returning it to the caller [core/serve/unified_api.py:102-113](). This ensures that the reasoning trace of models (like Qwen-DeepSeek variants) does not interfere with the structured parsing of actions or state descriptions.

Sources: [core/serve/unified_api.py:38-113](), [config/model_config.yaml:1-10]()

---

# Page: Core Evaluation Framework

# Core Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/__init__.py](core/__init__.py)
- [core/pipeline.py](core/pipeline.py)
- [core/runner.py](core/runner.py)

</details>



The `core/` package provides the foundational infrastructure for running the WebWorld-Bench evaluation. It manages the lifecycle of an evaluation run, from task generation and multi-threaded model inference to metric calculation and hierarchical result aggregation. The framework is designed for reliability, utilizing an append-only logging pattern to ensure progress is saved even if a run is interrupted.

### System Architecture Overview

The framework follows a layered architecture where the `Pipeline` orchestrates high-level flow, the `TaskRunner` handles individual sample execution, and the `TaskFactory` provides specialized task logic.

**Core Framework Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (Input/Output)"
        A["User Prompt"]
        B["Model Response (Action/State)"]
        C["Evaluation Metrics"]
    end

    subgraph "Code Entity Space (core/)"
        D["Pipeline [core/pipeline.py]"]
        E["TaskRunner [core/runner.py]"]
        F["TaskFactory [core/tasks/base_task.py]"]
        G["unified_call [core/serve/unified_api.py]"]
    end

    A --> D
    D --> E
    E --> F
    E --> G
    G --> B
    F --> C
    D -- "Aggregates" --> C
```

**Sources:** [core/pipeline.py:16-40](), [core/runner.py:7-14](), [core/tasks/base_task.py:121-140]()

---

### Key Components

#### 1. Pipeline Orchestration
The `Pipeline` class is the central controller for the evaluation process. It manages a sequence of stages:
1.  **`generate_prompts`**: Initializes the `output_file` with task metadata.
2.  **`run_inference_multithread`**: Dispatches prompts to the model backend using a `ThreadPoolExecutor`.
3.  **`evaluate_and_save`**: Processes model outputs to calculate scores.
4.  **`analyze_hierarchical_metrics`**: Aggregates results across different task categories.

It uses a "Log-and-Merge" pattern where intermediate results are written to `.infer.log` and `.eval.log` files to prevent data loss.

For details, see [Pipeline Orchestration](#3.1).

**Sources:** [core/pipeline.py:16-28](), [core/pipeline.py:43-45](), [core/pipeline.py:108-110]()

#### 2. Task System
The task system abstracts the complexity of different web environments (e.g., HTML, Playwright, Web2NAL). 
- **`BaseTask`**: An abstract base class defining the interface for prompt generation and evaluation.
- **`TaskFactory`**: A registry-based factory that instantiates specific task types based on configuration.
- **`WebWorldModelTask`**: The primary implementation used for WebWorld-Bench, handling both "Factuality" (causal correctness) and "Plausibility" (adversarial discrimination) metrics.

For details, see [Task System: BaseTask, TaskFactory, and WebWorldModelTask](#3.2).

**Sources:** [core/tasks/base_task.py:14-25](), [core/tasks/base_task.py:121-135](), [core/tasks/web_world_model_task.py:10-25]()

#### 3. TaskRunner and Utilities
The `TaskRunner` acts as the execution bridge for a single task sample. It coordinates between the `Task` instance and the model serving layer.
- **`call_api`**: Wraps `unified_call` to interact with various LLM backends (OpenAI, DashScope, etc.).
- **Evaluation Utilities**: Includes lexical matching logic in `core/evaluation.py` and reproducibility tools in `core/seed.py`.

For details, see [TaskRunner and Evaluation Utilities](#3.3).

**Sources:** [core/runner.py:7-32](), [core/evaluation.py:1-15](), [core/seed.py:1-10]()

---

### Evaluation Workflow

The following diagram illustrates the interaction between core entities during a benchmark run, specifically showing how `Pipeline` manages the state transitions of a task sample.

**Execution Sequence and Data Flow**

```mermaid
sequenceDiagram
    participant P as Pipeline [core/pipeline.py]
    participant TR as TaskRunner [core/runner.py]
    participant T as Task [core/tasks/base_task.py]
    participant API as unified_call [core/serve/unified_api.py]

    P->>TR: generate_prompt()
    TR->>T: generate_prompt()
    T-->>P: Prompt + Metadata
    
    P->>TR: call_api(prompt)
    TR->>API: unified_call(backend, model)
    API-->>P: Model Response (Answer)
    P->>P: Write to .infer.log
    
    P->>TR: evaluate_response(answer)
    TR->>T: evaluate(answer)
    T-->>P: Metrics (Score)
    P->>P: Write to .eval.log
```

**Sources:** [core/pipeline.py:160-200](), [core/runner.py:16-32](), [core/serve/unified_api.py:10-30]()

### File Structure Overview

| File | Responsibility | Key Entities |
| :--- | :--- | :--- |
| `core/pipeline.py` | High-level orchestration and persistence | `Pipeline` |
| `core/runner.py` | Execution of single task samples | `TaskRunner` |
| `core/tasks/` | Task logic and metric definitions | `BaseTask`, `TaskFactory` |
| `core/serve/` | Unified LLM API abstraction | `unified_call` |
| `core/evaluation.py` | Lexical and scoring utilities | `evaluate_response` |

**Sources:** [core/pipeline.py:1-16](), [core/runner.py:1-7](), [core/tasks/base_task.py:1-14](), [core/evaluation.py:1-5]()

---

# Page: Pipeline Orchestration

# Pipeline Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/pipeline.py](core/pipeline.py)
- [core/seed.py](core/seed.py)

</details>



The `Pipeline` class, defined in `core/pipeline.py`, serves as the central controller for the WebWorld-Bench evaluation workflow. It manages the end-to-end lifecycle of a benchmark run: from initial prompt generation and multi-threaded model inference to automated evaluation and hierarchical metric reporting. It is designed with robustness in mind, utilizing an append-only logging pattern to ensure that progress can be resumed after interruptions without data loss.

## Pipeline Lifecycle

The execution flow of the `Pipeline` is divided into four distinct stages. Each stage is responsible for transforming the dataset and updating the state stored on disk.

### 1. Prompt Generation
The lifecycle begins with `generate_prompts()`. This method iterates through the `task_configs` provided during initialization. For each task, it uses a `TaskRunner` to create a specific number of samples (defined by `sample_num`).

*   **Unique Identification**: Each sample is assigned a `sample_id` using `generate_unique_id(task_path, i)` [core/pipeline.py:75-77](), which ensures traceability across logs.
*   **Data Structure**: The pipeline initializes a `data_item` dictionary containing placeholders for the prompt, metadata, answer, and evaluation results [core/pipeline.py:76-86]().
*   **Persistence**: Once generated, the initial task set is saved to the `output_file` using a safe atomic rewrite [core/pipeline.py:98-100]().

### 2. Multi-threaded Inference
The `run_inference_multithread()` method executes the model calls. It uses a `ThreadPoolExecutor` to manage concurrent requests to the model backend [core/pipeline.py:175-180]().

*   **Log-and-Merge Pattern**: To prevent data loss during long-running inference tasks, the pipeline writes every successful model response to an append-only log file: `{output_file}.infer.log` [core/pipeline.py:24-25]().
*   **Resumption Logic**: Before starting, `_load_and_prepare_inference_tasks()` reads both the main output file and the `.infer.log`. It identifies which `sample_id`s already have valid answers and only queues the remaining tasks for processing [core/pipeline.py:110-134]().
*   **Thread Safety**: Access to the inference log is protected by `self._infer_log_lock` [core/pipeline.py:25]().

### 3. Automated Evaluation
Once inference is complete, `evaluate_and_save()` processes the model answers.

*   **Evaluation Logging**: Similar to inference, evaluation results are written to `{output_file}.eval.log` [core/pipeline.py:27-28]().
*   **Task Delegation**: The `Pipeline` delegates the actual scoring logic to `TaskRunner.evaluate()`, which in turn utilizes specific task metrics like `action_effect_accuracy_score` or `plausibility_score` [core/pipeline.py:246-250]().
*   **Final Consolidation**: After all evaluations are logged, `_finalize_output_file()` merges the results from the logs back into the primary JSONL output file and removes the temporary `.log` files [core/pipeline.py:263-268]().

### 4. Hierarchical Metric Aggregation
The final stage, `analyze_hierarchical_metrics()`, calculates the benchmark scores at multiple levels of granularity [core/pipeline.py:300-305]().

*   **Levels**: Metrics are aggregated by `category` (e.g., `fine_grained`, `multi_tab`) and by specific `task_path`.
*   **Roll-up**: It computes the mean score for each metric across all samples in a group, providing a structured view of model performance across different web navigation capabilities.

**Sources:** [core/pipeline.py:16-41](), [core/pipeline.py:43-106](), [core/pipeline.py:110-162](), [core/pipeline.py:170-210](), [core/pipeline.py:215-260](), [core/seed.py:16-18]()

---

## Data Flow and Persistence

The `Pipeline` uses a specific file management strategy to ensure data integrity. The following diagram illustrates how data moves between the `Pipeline` class and the filesystem during the `run_inference_multithread` and `evaluate_and_save` phases.

### File State Transition Diagram
"The transition from raw task configurations to a finalized results file."

```mermaid
graph TD
    subgraph "Filesystem"
        CFG["task_config.yaml"]
        OUT["{model}.jsonl (Main)"]
        INF_LOG["{model}.jsonl.infer.log"]
        EVAL_LOG["{model}.jsonl.eval.log"]
    end

    subgraph "Pipeline Class Entities"
        P["Pipeline Instance"]
        TR["TaskRunner"]
        UA["unified_call()"]
    end

    CFG -->|Init| P
    P -->|generate_prompts| OUT
    
    OUT -->|Read State| P
    INF_LOG -->|Read State| P
    
    P -->|Task Dispatch| TR
    TR -->|Inference| UA
    UA -->|Response| P
    P -->|Thread-Safe Append| INF_LOG
    
    P -->|evaluate_and_save| TR
    TR -->|Metric Calculation| P
    P -->|Thread-Safe Append| EVAL_LOG
    
    INF_LOG -->|Merge & Cleanup| OUT
    EVAL_LOG -->|Merge & Cleanup| OUT
```
**Sources:** [core/pipeline.py:22-28](), [core/pipeline.py:135-154](), [core/pipeline.py:200-205](), [core/pipeline.py:263-275]()

---

## Threading Model

The orchestration layer employs a multi-threaded architecture to maximize throughput, especially when dealing with network-bound API calls to model backends.

| Component | Logic | Thread Safety |
| :--- | :--- | :--- |
| **Inference Pool** | `ThreadPoolExecutor` with `max_workers` from `global_config`. | Managed via `as_completed` futures. |
| **Inference Logger** | Appends JSON strings to `.infer.log`. | `self._infer_log_lock` (threading.Lock). |
| **Evaluation Pool** | Concurrent execution of `TaskRunner.evaluate()`. | Managed via `as_completed` futures. |
| **Evaluation Logger** | Appends results to `.eval.log`. | `self._eval_log_lock` (threading.Lock). |

### Safe Atomic File Rewrites
To prevent file corruption during the "Merge" phase, the `Pipeline` implements `_safe_rewrite_file()`. This function writes data to a temporary file (`.tmp`) first and then performs an atomic `os.replace()` to overwrite the target file [core/pipeline.py:280-295]().

---

## Entity Relationship: Orchestration to Task Execution

This diagram bridges the high-level `Pipeline` orchestration with the low-level `TaskRunner` and `BaseTask` entities that perform the actual work.

### Orchestration to Code Entity Space
"Mapping the Pipeline lifecycle to the classes and methods responsible for execution."

```mermaid
classDiagram
    class Pipeline {
        +List task_configs
        +Dict task_runners
        +generate_prompts()
        +run_inference_multithread()
        +evaluate_and_save()
        -_safe_rewrite_file()
    }

    class TaskRunner {
        +BaseTask task_instance
        +generate_prompt()
        +call_api()
        +evaluate()
    }

    class BaseTask {
        <<abstract>>
        +generate_prompt()
        +evaluate()
    }

    class WebWorldModelTask {
        +evaluate_response()
    }

    Pipeline "1" *-- "many" TaskRunner : manages
    TaskRunner "1" *-- "1" BaseTask : executes
    BaseTask <|-- WebWorldModelTask : concrete implementation
    
    Pipeline ..> TaskRunner : calls generate_prompt()
    Pipeline ..> TaskRunner : calls evaluate()
    TaskRunner ..> WebWorldModelTask : delegates scoring
```
**Sources:** [core/pipeline.py:30-40](), [core/pipeline.py:69-72](), [core/runner.py:15-30](), [core/tasks/base_task.py:10-30]()

## Metric Aggregation Logic

The `analyze_hierarchical_metrics` method processes the final `output_file` to produce a nested dictionary of results [core/pipeline.py:300-310]().

1.  **Grouping**: It parses the `task` field of each JSONL entry (e.g., `longeval/fine_grained/click`) to extract the **Category** (`fine_grained`) and the **Task Path** (`click`) [core/pipeline.py:320-325]().
2.  **Collection**: It gathers all numeric values from the `evaluation_results` dictionary for every sample.
3.  **Calculation**: It computes the `mean` for each metric key (e.g., `action_effect_accuracy_score`) at both the Task level and the Category level [core/pipeline.py:340-355]().
4.  **Output**: Returns a structured report used by `main.py` to display the final benchmark performance.

**Sources:** [core/pipeline.py:300-365]()

---

# Page: Task System: BaseTask, TaskFactory, and WebWorldModelTask

# Task System: BaseTask, TaskFactory, and WebWorldModelTask

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/tasks/__init__.py](core/tasks/__init__.py)
- [core/tasks/base_task.py](core/tasks/base_task.py)
- [core/tasks/web_wm.py](core/tasks/web_wm.py)

</details>



This page describes the task abstraction layer in WebWorld, which provides a unified interface for prompt generation, inference execution, and metric evaluation. The system uses a registry pattern to decouple task definitions from the execution pipeline, allowing for diverse evaluation benchmarks (e.g., HTML-based, XML-based, or Web2NAL natural language tasks) to be handled through a common API.

## Task Abstraction Architecture

The task system is built upon three primary components: the `BaseTask` abstract class, the `TaskFactory` for dynamic instantiation, and the `WebWorldModelTask` concrete implementation.

### BaseTask Abstract Class
`BaseTask` defines the contract that every task must fulfill. It enforces the presence of evaluation metrics and standardizes the lifecycle of a single evaluation sample.

*   **`registered_metrics`**: A class-level list that defines which metrics the task will output (e.g., `plausibility_score`). [core/tasks/base_task.py:22-27]()
*   **`generate_prompt()`**: Abstract method to transform raw data samples into model-specific input strings. [core/tasks/base_task.py:29-39]()
*   **`evaluate()`**: Abstract method to process the model's response and calculate scores. [core/tasks/base_task.py:53-64]()

### TaskFactory Registry
The `TaskFactory` manages a registry of task types. This allows the `Pipeline` to instantiate tasks by name based on the configuration file without knowing the specific class implementation.

*   **`register_task()`**: Maps a string identifier to a class. [core/tasks/base_task.py:72-80]()
*   **`create_task()`**: Instantiates the requested task with the provided configuration. [core/tasks/base_task.py:82-100]()

### Natural Language to Code Mapping: Task Registry

The following diagram illustrates how high-level task concepts defined in the benchmark map to specific code entities within the registry system.

**Diagram: Task Registration and Creation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        B["Base Benchmark"]
        W2N["Web2NAL Task"]
        LNG["Long Trajectory"]
    end

    subgraph "Code Entity Space (Implementation)"
        TF["TaskFactory (core/tasks/base_task.py)"]
        WMT["WebWorldModelTask (core/tasks/web_wm.py)"]
        BT["BaseTask (core/tasks/base_task.py)"]
        
        TF -- "instantiates" --> WMT
        WMT -- "inherits" --> BT
        
        subgraph "Registry Map (_tasks)"
            R1["'base' -> WebWorldModelTask"]
            R2["'Web2NAL' -> WebWorldModelTask"]
            R3["'long' -> WebWorldModelTask"]
        end
    end

    B -.-> R1
    W2N -.-> R2
    LNG -.-> R3
    TF -.-> R1
```
Sources: [core/tasks/base_task.py:6-100](), [core/tasks/web_wm.py:16-25]()

---

## WebWorldModelTask Implementation

`WebWorldModelTask` is the primary concrete implementation used for the WebWorld-Bench. It supports multiple data formats including JSONL (single-step) and JSON (multi-turn trajectories). [core/tasks/web_wm.py:16-25]()

### Data Handling and Path Resolution
The task implementation includes robust path handling to resolve data files relative to the project root, regardless of the execution context. It loads samples into a `samples_map` indexed by a unique ID generated from the task path and sample index. [core/tasks/web_wm.py:33-80]()

### Prompt Generation Formats
The `generate_prompt` method supports three distinct interaction formats based on the task type:

1.  **Standard/Single-Step**: Uses a system prompt followed by a state observation and an action, asking the model to predict the next state.
2.  **Multi-turn Trajectory (`long`)**: Processes a sequence of state-action pairs. It constructs a conversation history where the model must predict the subsequent state after several interactions. [core/tasks/web_wm.py:141-150]()
3.  **Web2NAL**: A specialized format for natural language descriptions of web actions, focusing on semantic understanding rather than raw code/HTML transitions. [core/tasks/web_wm.py:90-93]()

### Evaluation Metrics
`WebWorldModelTask` tracks three primary metrics defined in `registered_metrics`: [core/tasks/web_wm.py:21-25]()

| Metric | Description | Implementation Detail |
| :--- | :--- | :--- |
| `action_effect_accuracy_score` | **Factuality Score**: Measures if the predicted state transition is causally correct. | Uses an LLM judge (via `evaluation_model_config`) to compare prediction vs. ground truth. |
| `plausibility_score` | **Web Turing Score**: Measures if the model's prediction is indistinguishable from real web behavior. | Employs an adversarial A/B discrimination test with randomized option ordering. |
| `total_score` | Aggregated performance. | Combined average of the two primary scores. |

Sources: [core/tasks/web_wm.py:16-150]()

---

## Data Flow: From Sample to Metric

The following diagram bridges the "Natural Language Space" (the human-readable benchmark tasks) with the "Code Entity Space" (the internal functions and data structures) during the evaluation lifecycle.

**Diagram: Evaluation Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S["Data Sample (JSON/JSONL)"]
        P["Model Prompt"]
        R["Model Response"]
        M["Metric Scores"]
    end

    subgraph "Code Entity Space"
        WMT["WebWorldModelTask"]
        MAP["samples_map (Dict)"]
        GP["generate_prompt()"]
        EV["evaluate()"]
        UC["unified_call()"]
        
        WMT -- "loads into" --> MAP
        MAP -- "input to" --> GP
        GP -- "returns" --> P
        P -- "passed to" --> UC
        UC -- "returns" --> R
        R -- "passed to" --> EV
        EV -- "calculates" --> M
    end

    S -.-> MAP
    GP -.-> P
    R -.-> EV
```
Sources: [core/tasks/web_wm.py:80-150](), [core/tasks/base_task.py:29-64](), [core/serve/unified_api.py:13]()

## Key Functions and Methods

### Task Initialization
The constructor `__init__` performs the following:
1.  Determines `project_root` for absolute path resolution. [core/tasks/web_wm.py:36-42]()
2.  Loads data paths from `task_config.yaml`. [core/tasks/web_wm.py:62-77]()
3.  Invokes `_load_all_samples_into_map()` to populate the task's data buffer. [core/tasks/web_wm.py:80]()

### Dynamic Module Loading
To ensure all tasks are available to the `TaskFactory`, the `core/tasks/__init__.py` file automatically imports all `.py` files in the directory (excluding base classes). This triggers the `@TaskFactory.register_task` decorators (or manual registration calls) when the package is first accessed. [core/tasks/__init__.py:4-7]()

Sources: [core/tasks/web_wm.py:16-85](), [core/tasks/__init__.py:1-7]()

---

# Page: TaskRunner and Evaluation Utilities

# TaskRunner and Evaluation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/evaluation.py](core/evaluation.py)
- [core/runner.py](core/runner.py)
- [core/seed.py](core/seed.py)

</details>



The `core/` package provides several utility modules that handle the execution lifecycle of a task, lexical evaluation metrics, and environment reproducibility. These utilities bridge the gap between high-level task definitions and the underlying model inference layer.

## TaskRunner Lifecycle

The `TaskRunner` class in `core/runner.py` acts as a controller for individual task execution. It encapsulates the task instance created via the `TaskFactory` and manages the flow from prompt generation to API interaction and final evaluation.

### Implementation Details
- **Initialization**: Upon instantiation, `TaskRunner` uses the `TaskFactory.create_task` method to resolve the specific task logic (e.g., `WebWorldModelTask`) based on the provided configuration [core/runner.py:10-13]().
- **Prompt Generation**: It delegates prompt construction to the internal task instance [core/runner.py:16-17]().
- **Inference**: The `call_api` method interacts with the model backend using `unified_call`. It tracks execution latency by measuring the time elapsed during the network request [core/runner.py:19-28]().
- **Evaluation**: It triggers the task-specific evaluation logic, which typically includes metrics like `action_effect_accuracy_score` or `plausibility_score` [core/runner.py:30-31]().

### Data Flow: Task Execution Loop

The following diagram illustrates how `TaskRunner` coordinates between the task definitions and the inference API.

**TaskRunner Execution Sequence**
```mermaid
sequenceDiagram
    participant P as Pipeline
    participant TR as TaskRunner [core/runner.py]
    participant TF as TaskFactory [core/tasks/base_task.py]
    participant UA as unified_call [core/serve/unified_api.py]
    
    P->>TR: __init__(task_config, model_config)
    TR->>TF: create_task(task_name, config)
    TF-->>TR: returns BaseTask instance
    
    P->>TR: generate_prompt(**kwargs)
    TR-->>P: returns prompt string
    
    P->>TR: call_api(prompt, eval_args)
    TR->>UA: unified_call(backend, model, prompt, ...)
    UA-->>TR: returns response string
    TR-->>P: returns (response, latency)
    
    P->>TR: evaluate_response(response, kwargs)
    TR-->>P: returns Dict[metrics]
```
Sources: [core/runner.py:7-32](), [core/tasks/base_task.py:4-4](), [core/serve/unified_api.py:5-5]()

---

## Evaluation Utilities

The `core/evaluation.py` module provides helper functions for lexical matching and vocabulary processing. While complex task evaluation is handled within `BaseTask` subclasses, these utilities support scenarios requiring word-level overlap analysis.

### Lexical Matching Functions
- **`load_vocabulary`**: Reads a text file line-by-line to create a list of target words. It supports an optional `num_words` parameter to truncate the list [core/evaluation.py:1-11]().
- **`evaluate_response`**: Performs a case-insensitive intersection between words in the model's response and a target word list. It calculates:
    - `matched_count`: Number of unique target words found in the response [core/evaluation.py:17-17]().
    - `ratio`: The proportion of the target vocabulary covered by the response [core/evaluation.py:19-19]().

| Function | Input | Output | Purpose |
| :--- | :--- | :--- | :--- |
| `load_vocabulary` | `file_path`, `num_words` | `List[str]` | Parses reference files for matching. |
| `evaluate_response` | `response`, `word_list` | `(int, int, float)` | Computes lexical overlap metrics. |

Sources: [core/evaluation.py:1-20]()

---

## Reproducibility and Seeding

The `core/seed.py` module ensures that evaluation results are deterministic and reproducible across different runs and environments.

### Global State Management
The `set_global_seed` function synchronizes the random state across multiple libraries used in the project [core/seed.py:7-14]():
- **Python `random`**: Standard library RNG.
- **NumPy**: Numerical operations RNG.
- **PyTorch**: CPU and CUDA (all GPUs) RNG.
- **CuDNN**: Sets `deterministic = True` and `benchmark = False` to prevent non-deterministic algorithm selection in deep learning operations.

### Unique Identifier Generation
To ensure specific samples can be tracked and consistently seeded:
- **`generate_unique_id`**: Combines the task file path and sample index into a unique string [core/seed.py:16-18]().
- **`generate_seed_from_id`**: Converts the unique string ID into a 32-bit integer using a SHA-256 hash. This allows the system to generate a stable, sample-specific seed even when running tasks in parallel or out of order [core/seed.py:21-23]().

**Code Entity to Reproducibility Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        SGS["set_global_seed() [core/seed.py]"]
        GUID["generate_unique_id() [core/seed.py]"]
        GSFID["generate_seed_from_id() [core/seed.py]"]
    end

    subgraph "Natural Language Space"
        DET["Deterministic Execution"]
        TRK["Sample Tracking"]
        HSH["Stable Hash Seeding"]
    end

    SGS --> DET
    GUID --> TRK
    GSFID --> HSH
    TRK --> HSH
    HSH --> DET
```
Sources: [core/seed.py:7-24]()

---

# Page: Model Serving Layer (core/serve)

# Model Serving Layer (core/serve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/serve/__init__.py](core/serve/__init__.py)
- [core/serve/unified_api.py](core/serve/unified_api.py)

</details>



The **Model Serving Layer** provides a unified abstraction for interacting with various Large Language Model (LLM) providers. By decoupling the core logic of the WebWorld system from specific SDKs and API protocols, this layer ensures that the evaluation pipeline and interactive demo can switch between local inference, cloud providers, and standard OpenAI-compatible endpoints with minimal configuration changes.

### Purpose and Architecture

The primary goal of `core/serve/` is to normalize the request/response format across different backends. Whether the system is calling a local vLLM instance or a remote API like DashScope, the rest of the codebase interacts only with the unified interface.

The following diagram illustrates how the Model Serving Layer bridges the gap between the high-level system components and the low-level provider implementations.

**Model Serving Layer Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Callers)"
        [Pipeline]
        [TaskRunner]
        [LLMClient]
    end

    subgraph "Code Entity Space (core/serve)"
        [unified_call] --> [dashscope_call]
        [unified_call] --> [dlc_call]
        [unified_call] --> [oai_call]
        [unified_call] --> [huggingface_call]
        
        [unified_call] -- "Clean Output" --> [remove_reason_tags]
    end

    subgraph "Provider SDKs"
        [dashscope_call] --> "Alibaba DashScope"
        [dlc_call] --> "Local vLLM/DLC"
        [oai_call] --> "OpenAI API"
        [huggingface_call] --> "Transformers/HF"
    end

    [Pipeline] --> [unified_call]
    [TaskRunner] --> [unified_call]
    [LLMClient] --> [unified_call]
```
Sources: [core/serve/unified_api.py:49-81](), [core/serve/unified_api.py:13-17]()

---

### Unified API Interface

The entry point for all model interactions is the `unified_call` function defined in `core/serve/unified_api.py`. This function handles backend dispatching based on the configuration provided in `model_config.yaml`. 

Key features include:
*   **Backend Dispatching**: Routes requests to the correct driver (e.g., `oai`, `dlc`, `dashscope`) [core/serve/unified_api.py:70-81]().
*   **Response Post-processing**: Automatically strips `<reason>...</reason>` tags from model outputs using `remove_reason_tags` to ensure the downstream parsers receive only the final answer or state transition [core/serve/unified_api.py:36-47]().
*   **CLI Utility**: The module can be executed directly as a script for testing connectivity to specific backends [core/serve/unified_api.py:89-114]().

For details, see [Unified API Interface](#4.1).

---

### Backend Drivers

The system supports four primary backend drivers, each encapsulated in its own module. These drivers handle the specific authentication, retry logic, and payload formatting required by the respective service.

| Backend Key | Module | Description |
| :--- | :--- | :--- |
| `oai` / `openai` | `oai.py` | Official OpenAI API client with standard retry logic. |
| `dlc` | `dlc.py` | Local or remote vLLM/DLC endpoints using `MODEL_TO_API_BASE` routing. |
| `dashscope` | `dashscope.py` | Alibaba Cloud DashScope API for Qwen-series models. |
| `huggingface` | `huggingface.py` | Local inference using the HuggingFace `transformers` library. |

**Backend Dispatch Logic**
```mermaid
graph LR
    subgraph "unified_api.py"
        direction TB
        UC["unified_call(backend, model, prompt, ...)"]
    end

    subgraph "Drivers"
        DS["dashscope.py"]
        DLC["dlc.py"]
        OAI["oai.py"]
        HF["huggingface.py"]
    end

    UC -- "backend == 'dashscope'" --> DS
    UC -- "backend == 'dlc'" --> DLC
    UC -- "backend == 'oai'" --> OAI
    UC -- "backend == 'huggingface'" --> HF
```
Sources: [core/serve/unified_api.py:70-81](), [core/serve/unified_api.py:14-17]()

For details on individual implementation and adding new backends, see [Backend Drivers](#4.2).

---

# Page: Unified API Interface

# Unified API Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/serve/unified_api.py](core/serve/unified_api.py)

</details>



The Unified API Interface serves as the central abstraction layer within the WebWorld ecosystem, decoupling the high-level evaluation and interaction logic from specific Large Language Model (LLM) provider implementations. By providing a single entry point, it allows the `Pipeline`, `TaskRunner`, and `LLMClient` to interact with various backends (local or cloud-based) using a standardized request format.

## Core Implementation: unified_call()

The primary function of the interface is `unified_call()`, defined in `core/serve/unified_api.py` [[core/serve/unified_api.py:49-63]](). This function standardizes the interaction by wrapping the input prompt into a Chat Completion message format and dispatching it to the configured backend driver.

### Backend Dispatch Logic
The function utilizes a conditional dispatch mechanism to route requests to specialized driver modules [[core/serve/unified_api.py:70-81]](). Each backend driver (e.g., `dashscope`, `dlc`, `oai`, `huggingface`) implements its own `call_api` function that handles provider-specific authentication, network retries, and response parsing.

| Backend Identifier | Driver Module | Target Service |
| :--- | :--- | :--- |
| `dashscope` | `core/serve/dashscope.py` | Alibaba Cloud DashScope API |
| `dlc` | `core/serve/dlc.py` | Local vLLM or Deep Learning Container (DLC) endpoints |
| `oai` / `openai` | `core/serve/oai.py` | OpenAI-compatible API endpoints |
| `huggingface` | `core/serve/huggingface.py` | Local Transformers inference |

### Reason Tag Stripping
WebWorld models often generate internal "Chain of Thought" reasoning within `<reason>...</reason>` tags. To ensure the final output contains only the actionable response (e.g., a predicted HTML state or an agent action), the `unified_call` function includes a `parse_reason` parameter (defaulting to `True`) [[core/serve/unified_api.py:57-58]](). 

The helper function `remove_reason_tags()` uses a regular expression with the `re.DOTALL` flag to strip these tags and any content contained within them before returning the final string to the caller [[core/serve/unified_api.py:36-47]]().

**Sources:**
- `core/serve/unified_api.py` [[core/serve/unified_api.py:36-47]](), [[core/serve/unified_api.py:49-87]]()

---

## Data Flow and Architecture

The following diagram illustrates how the Unified API Interface bridges the high-level "Natural Language Space" (where tasks and prompts are defined) to the "Code Entity Space" (where API calls are executed).

### System Data Flow: Prompt to Response
"
graph TD
    subgraph "Natural Language Space"
        A["Task Prompt / User Input"]
    end

    subgraph "Code Entity Space: core/serve/unified_api.py"
        B["unified_call()"]
        C["remove_reason_tags()"]
    end

    subgraph "Backend Drivers"
        D["dashscope_call()"]
        E["dlc_call()"]
        F["oai_call()"]
        G["huggingface_call()"]
    end

    A --> B
    B -- "Dispatch" --> D
    B -- "Dispatch" --> E
    B -- "Dispatch" --> F
    B -- "Dispatch" --> G
    
    D & E & F & G -- "Raw Text" --> C
    C -- "Cleaned Text" --> H["Final Result"]
"
**Sources:**
- `core/serve/unified_api.py` [[core/serve/unified_api.py:49-87]]()
- `core/serve/unified_api.py` [[core/serve/unified_api.py:14-17]]()

---

## Integration with Callers

The Unified API is the exclusive gateway for LLM inference across the codebase. This ensures that changes to API logic (such as adding a new backend) do not require modifications to the evaluation or demo logic.

### Relationship Diagram
"
graph LR
    subgraph "Callers"
        P["core/pipeline.py: Pipeline"]
        TR["core/runner.py: TaskRunner"]
        LC["demo/llm_client.py: LLMClient"]
    end

    subgraph "Interface"
        UA["core/serve/unified_api.py: unified_call()"]
    end

    P -- "Requests Inference" --> UA
    TR -- "call_api()" --> UA
    LC -- "Inference" --> UA
"

1.  **Pipeline Orchestration**: Uses `unified_call` during multithreaded inference runs to process large batches of evaluation samples.
2.  **TaskRunner**: Wraps `unified_call` to facilitate the generation of model responses for specific `BaseTask` instances [[core/serve/unified_api.py:49-63]]().
3.  **Demo LLMClient**: A thin wrapper used in the interactive demo to maintain state and query the world model or agent.

**Sources:**
- `core/serve/unified_api.py` [[core/serve/unified_api.py:49-63]]()
- `core/serve/unified_api.py:1-117` (General file structure)

---

## CLI Usage

The module can be executed directly as a script for testing connectivity and model responses. It supports several command-line arguments to configure the backend and generation parameters [[core/serve/unified_api.py:89-102]]().

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--backend` | `str` | `oai` | Choice of `dashscope`, `dlc`, `openai`, `oai`, or `huggingface`. |
| `--model` | `str` | `gpt-4o-2024-11-20` | The specific model identifier for the backend. |
| `--prompt` | `str` | `Hello` | The user input string. |
| `--temperature` | `float` | `0.1` | Controls randomness in generation. |
| `--max_tokens` | `int` | `8192` | Maximum output length. |

### Example Execution
```bash
python core/serve/unified_api.py --backend dlc --model Qwen/Qwen2.5-7B-Instruct --prompt "Predict the next state of the browser."
```

**Sources:**
- `core/serve/unified_api.py` [[core/serve/unified_api.py:89-116]]()

---

# Page: Backend Drivers

# Backend Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/serve/dashscope.py](core/serve/dashscope.py)
- [core/serve/dlc.py](core/serve/dlc.py)
- [core/serve/huggingface.py](core/serve/huggingface.py)
- [core/serve/oai.py](core/serve/oai.py)

</details>



The backend drivers in WebWorld provide a modular interface for communicating with different Large Language Model (LLM) providers. These drivers decouple the core logic of the evaluation pipeline and the interactive demo from the specifics of API authentication, endpoint routing, and vendor-specific SDKs.

All backend drivers are located in `core/serve/` and implement a standardized `call_api` function signature, allowing the `unified_api.py` orchestrator to dispatch requests seamlessly.

## Architecture Overview

The backend system follows a provider-based architecture where each module handles the lifecycle of a request to a specific infrastructure type (SaaS API, Local vLLM, or Transformers).

### Data Flow and Entity Mapping

The following diagram illustrates how high-level inference requests are routed to specific code entities within the backend drivers.

**Diagram: Inference Routing to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Message/Prompt"]
        ModelConfig["Model Configuration (YAML)"]
    end

    subgraph "Code Entity Space (core/serve/)"
        Dispatch["unified_api.unified_call()"]
        
        subgraph "Backend Drivers"
            OAI["oai.py: call_api()"]
            DLC["dlc.py: call_api()"]
            DS["dashscope.py: call_api()"]
            HF["huggingface.py: call_api()"]
        end
    end

    UserQuery --> Dispatch
    ModelConfig --> Dispatch
    
    Dispatch -- "backend: openai" --> OAI
    Dispatch -- "backend: dlc" --> DLC
    Dispatch -- "backend: dashscope" --> DS
    Dispatch -- "backend: huggingface" --> HF

    DLC -- "Lookup" --> MODEL_TO_API_BASE["dlc.py: MODEL_TO_API_BASE"]
    HF -- "Pipeline" --> ModelCache["huggingface.py: _model_cache"]
```
**Sources:** [core/serve/oai.py:11-22](), [core/serve/dlc.py:29-61](), [core/serve/dashscope.py:15-33](), [core/serve/huggingface.py:8-54]()

---

## Backend Modules

### OpenAI Official API (`oai.py`)
This driver interfaces with the standard OpenAI API. It implements a robust retry mechanism to handle rate limits or transient network errors.

*   **Implementation:** Uses the `openai` Python library [core/serve/oai.py:6-8]().
*   **Retry Logic:** It defaults to a `max_retries` of 30, catching exceptions and re-attempting the `client.chat.completions.create` call [core/serve/oai.py:11-27]().
*   **Default Parameters:** Automatically sets `max_tokens` to 8192 if not specified in `kwargs` [core/serve/oai.py:12-13]().

**Sources:** [core/serve/oai.py:1-43]()

### Local vLLM / DLC Endpoint (`dlc.py`)
This driver is designed for locally hosted models, typically served via vLLM or Alibaba's DLC infrastructure. Its primary feature is dynamic endpoint routing based on the model name.

*   **Endpoint Routing:** Uses a mapping dictionary `MODEL_TO_API_BASE` to associate model identifiers (e.g., `WebWorld-8B`) with specific internal IP addresses [core/serve/dlc.py:6-9]().
*   **Dynamic Selection:** The function `get_api_base_from_model` retrieves the base URL. If a list of URLs is provided for a single model, it performs random load balancing [core/serve/dlc.py:11-26]().
*   **Streaming Support:** Supports both standard and streaming responses, though it aggregates stream chunks into a single string before returning [core/serve/dlc.py:52-59]().

**Sources:** [core/serve/dlc.py:1-75]()

### Alibaba Cloud DashScope (`dashscope.py`)
This driver provides compatibility with Alibaba Cloud's DashScope (Qwen) models using the OpenAI-compatible interface.

*   **Base URL:** Hardcoded to the DashScope compatible endpoint `https://dashscope.aliyuncs.com/compatible-mode/v1` [core/serve/dashscope.py:11]().
*   **Configuration:** Requires a `DASHSCOPE_API_KEY` environment variable [core/serve/dashscope.py:10]().
*   **Logic:** Similar to `oai.py`, it handles both streaming and non-streaming responses through the `openai` client [core/serve/dashscope.py:24-31]().

**Sources:** [core/serve/dashscope.py:1-57]()

### HuggingFace Transformers (`huggingface.py`)
For environments where models are loaded directly into GPU memory without a separate server process, this driver uses the `transformers` library.

*   **Model Caching:** Maintains a global `_model_cache` dictionary to ensure models are only loaded once, preventing OOM (Out of Memory) errors during repeated calls [core/serve/huggingface.py:6-39]().
*   **Pipeline API:** Utilizes `transformers.pipeline` with `device_map="auto"` to handle multi-GPU distribution [core/serve/huggingface.py:30-35]().
*   **Path Mapping:** Maps shorthand model names to absolute filesystem paths [core/serve/huggingface.py:19-24]().

**Sources:** [core/serve/huggingface.py:1-66]()

---

## Implementation Details

### API Call Sequence
The following diagram shows the internal sequence of an API call within the `dlc.py` driver, highlighting the routing and retry logic.

**Diagram: DLC API Call Sequence**
```mermaid
sequenceDiagram
    participant U as unified_api
    participant D as dlc.py:call_api
    participant R as dlc.py:get_api_base_from_model
    participant C as OpenAI Client
    participant API as Remote/Local Endpoint

    U->>D: call_api(model, messages, ...)
    D->>R: get_api_base_from_model(model)
    R-->>D: base_url (e.g., http://x.xx.xx.x:8012/v1)
    
    loop Retry Loop (up to 30 times)
        D->>C: chat.completions.create(...)
        C->>API: POST /v1/chat/completions
        alt Success
            API-->>C: 200 OK (JSON)
            C-->>D: response object
            D-->>U: raw_text_string
        else Failure
            API-->>C: 500 Error / Timeout
            C-->>D: Exception
            Note over D: time.sleep(1)
        end
    end
```
**Sources:** [core/serve/dlc.py:29-66](), [core/serve/dlc.py:11-26]()

### Comparison of Driver Features

| Feature | `oai.py` | `dlc.py` | `dashscope.py` | `huggingface.py` |
| :--- | :--- | :--- | :--- | :--- |
| **Interface** | OpenAI SDK | OpenAI SDK | OpenAI SDK | Transformers Pipeline |
| **Auth** | API Key | None (Internal) | API Key | Local Path |
| **Routing** | Static | Dynamic (Map) | Static | Local Path Map |
| **Retries** | 30 | 30 | 30 | None |
| **Caching** | None | None | None | Global `_model_cache` |

---

## Adding a New Backend

To add a new backend driver (e.g., `anthropic.py`), follow these steps:

1.  **Create Driver:** Create `core/serve/new_provider.py`.
2.  **Implement `call_api`:** Define a function with the following signature:
    ```python
    def call_api(model, messages, **kwargs):
        # 1. Initialize client
        # 2. Map kwargs (temperature, max_tokens, etc.)
        # 3. Execute request with retry logic
        # 4. Return stripped string content
    ```
3.  **Register in Unified API:** Update `core/serve/unified_api.py` to import the new module and add it to the dispatch logic in `unified_call()`.

**Sources:** [core/serve/unified_api.py](), [core/serve/oai.py:11]()

---

# Page: Interactive Demo (demo/)

# Interactive Demo (demo/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/config.py](demo/config.py)
- [demo/demo.py](demo/demo.py)
- [demo/demo.zip](demo/demo.zip)

</details>



The `demo/` directory contains an interactive simulation environment where a LLM-based **Agent** interacts with a **World Model**. Unlike the batch evaluation framework, this subsystem is designed for real-time observation of multi-step web task execution. It simulates a browser environment by replacing a live browser engine with the WebWorld world model, allowing for rapid prototyping and visualization of agent trajectories.

## Overview of the Interaction Loop

The demo operates on a closed-loop execution cycle. In each step, the Agent receives the current accessibility tree (observation) and a goal, then decides on an action. The World Model then predicts the resulting state of the webpage based on that action.

### The Execution Flow
1.  **Initialization**: The system loads an initial accessibility tree from a predefined set of pages [demo/initial_states.py:1-18]().
2.  **Agent Decision**: The `LLMClient` sends a formatted prompt to the Agent model to obtain the next action [demo/demo.py:151-158]().
3.  **Terminal Detection**: The system checks if the Agent has issued a stop command or declared the task infeasible [demo/demo.py:184-196]().
4.  **World Model Prediction**: If the action is functional (e.g., `click`, `type`), the World Model predicts the new page state [demo/demo.py:228-243]().
5.  **Logging**: Every transition is recorded into an interactive HTML file for post-hoc analysis [demo/demo.py:122-131]().

For a detailed breakdown of the loop implementation and CLI usage, see [Demo Interaction Loop and Configuration (#5.1)](#).

### System Architecture: Code Entity Space
The following diagram maps the logical components of the demo to their respective code implementations.

```mermaid
graph TD
    subgraph "Interaction Loop (demo/demo.py)"
        RUN["run() function"]
        LOOP["Step Loop (for step in range)"]
    end

    subgraph "Agents & Models"
        AGENT["Agent (LLMClient)"]
        WM["World Model (LLMClient)"]
    end

    subgraph "State Management"
        CTX["WorldModelContext"]
        INIT["PAGES (initial_states.py)"]
    end

    subgraph "Utilities"
        PARSE["parser.py (parse_response)"]
        PROMPT["prompts.py (build_agent_prompt)"]
        LOGGER["TrajectoryLogger"]
    end

    RUN --> INIT
    RUN --> LOOP
    LOOP --> PROMPT
    PROMPT --> AGENT
    AGENT --> PARSE
    PARSE --> WM
    WM --> CTX
    LOOP --> LOGGER
```
**Sources:** [demo/demo.py:103-125](), [demo/demo.py:142-243](), [demo/initial_states.py:1-18]().

---

## Configuration and Setup

The demo is configured using a set of dataclasses defined in `demo/config.py`. These classes manage hyperparameters for both the Agent and the World Model, as well as global simulation settings like context window sizes.

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `AgentConfig` | Settings for the acting agent | `backend`, `model`, `temperature` [demo/config.py:6-10]() |
| `WorldModelConfig` | Settings for the simulator | `backend`, `model`, `max_tokens` [demo/config.py:13-17]() |
| `AppConfig` | Global simulation parameters | `max_steps`, `wm_context_window` [demo/config.py:20-26]() |

The demo supports various backends (e.g., `dashscope`, `dlc`, `openai`) by leveraging the unified serving layer [demo/demo.py:44-46]().

For more details on configuration and the initial state registry, see [Demo Interaction Loop and Configuration (#5.1)](#).

---

## Supporting Modules

The demo relies on several specialized modules to handle LLM communication, prompt engineering, and state history.

### Prompting and Parsing
The demo uses specific templates to guide the models. The Agent is provided with a history of past actions and observations to maintain context [demo/demo.py:151-156](). The `parser.py` module is then used to extract structured thoughts and actions from the raw LLM strings [demo/demo.py:165-171]().

### Context and Logging
*   **WorldModelContext**: Manages a sliding window of the interaction history to keep the World Model within its token limits [demo/world_model_context.py]().
*   **TrajectoryLogger**: Generates an HTML report of the session, including "Agent Reasoning" blocks and rendered accessibility trees [demo/demo.py:169-179]().

### Natural Language to Code Mapping
The following diagram illustrates how natural language concepts are transformed into code objects during a single step of the demo.

```mermaid
graph LR
    subgraph "Natural Language Space"
        GOAL("User Goal / Task")
        REASON("Agent Reasoning")
        ACTION("Browser Action")
        STATE("New Page State")
    end

    subgraph "Code Entity Space"
        P_BUILDER["build_agent_prompt()"]
        P_DATA["ParsedResponse.reasoning"]
        P_CONTENT["ParsedResponse.content"]
        WM_CALL["world_model.query()"]
        LOG["TrajectoryLogger.observation()"]
    end

    GOAL --> P_BUILDER
    REASON --> P_DATA
    ACTION --> P_CONTENT
    P_CONTENT --> WM_CALL
    WM_CALL --> STATE
    STATE --> LOG
```
**Sources:** [demo/demo.py:151-156](), [demo/parser.py:14-17](), [demo/demo.py:165-179](), [demo/demo.py:238-243]().

For details on these modules, see [Demo Supporting Modules (#5.2)](#).

---

# Page: Demo Interaction Loop and Configuration

# Demo Interaction Loop and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/config.py](demo/config.py)
- [demo/demo.py](demo/demo.py)
- [demo/initial_states.py](demo/initial_states.py)

</details>



The interactive demo subsystem provides a sandbox environment where an autonomous agent interacts with the **WebWorld World Model** instead of a live browser. This allows for rapid prototyping, testing of causal reasoning, and observation of agent-environment dynamics in a controlled loop.

## Overview of the Interaction Loop

The demo is driven by a central execution loop in `demo/demo.py` [demo/demo.py:103-104](). It coordinates three primary entities:
1.  **Agent**: An LLM (e.g., Qwen3-8B) that perceives the current page state and decides on an action [demo/demo.py:107-112]().
2.  **World Model**: The WebWorld model (e.g., WebWorld-8B) that predicts the next Accessibility (A11y) tree state based on the agent's action [demo/demo.py:113-118]().
3.  **Context Manager**: A sliding-window handler (`WorldModelContext`) that maintains the trajectory history for the World Model [demo/demo.py:119-119]().

### Data Flow and System Entities

The following diagram illustrates the transition from high-level interaction concepts to specific code entities and their relationships.

**Entity Mapping: Logic to Code**

```mermaid
graph TD
    subgraph "Natural Language & Logic Space"
        Task["User Goal (Task)"]
        Decision["Action Selection"]
        Prediction["State Transition"]
        A11yTree["Page Representation"]
    end

    subgraph "Code Entity Space (demo/)"
        Runner["demo.py: run()"]
        Cfg["AppConfig"]
        Agent["LLMClient (Agent)"]
        WM["LLMClient (World Model)"]
        Ctx["WorldModelContext"]
        Init["initial_states.py: PAGES"]
    end

    Task --> Runner
    Cfg --> Runner
    Init --> A11yTree
    A11yTree --> Runner
    Runner --> Agent
    Agent --> Decision
    Decision --> Runner
    Runner --> WM
    WM --> Prediction
    Prediction --> Ctx
    Ctx --> A11yTree
```
**Sources:** [demo/demo.py:103-142](), [demo/config.py:19-26](), [demo/initial_states.py:1-18]().

---

## Configuration System

The demo uses a hierarchical configuration structure defined via `dataclasses` in `demo/config.py`.

### Configuration Classes
| Class | Description | Key Attributes |
| :--- | :--- | :--- |
| `AgentConfig` | Settings for the acting agent. | `backend`, `model`, `temperature`, `max_tokens` [demo/config.py:6-10]() |
| `WorldModelConfig` | Settings for the simulator. | `backend`, `model`, `temperature`, `max_tokens` [demo/config.py:13-17]() |
| `AppConfig` | Global demo settings. | `max_steps`, `wm_context_window`, `agent_history_window`, `step_delay` [demo/config.py:20-26]() |

### CLI Argument Parsing
The `parse_cli_args()` function in `demo/demo.py` exposes these configurations to the command line, allowing users to override defaults for either the agent or the world model [demo/demo.py:46-75]().

**Sources:** [demo/config.py:5-33](), [demo/demo.py:46-96]().

---

## The Run Loop Implementation

The `run()` function in `demo/demo.py` implements the core simulation logic. It follows a strictly sequential "Perceive-Act-Predict" cycle.

### Loop Logic Flow

```mermaid
sequenceDiagram
    participant U as User/CLI
    participant R as demo.py: run()
    participant A as Agent (LLMClient)
    participant W as World Model (LLMClient)
    participant C as WorldModelContext

    U->>R: Start with Task & Initial Page
    Note over R: Initialize TrajectoryLogger
    loop max_steps
        R->>A: query(prompt with history + obs)
        A-->>R: raw_agent_response
        Note over R: parse_response()
        R->>R: is_terminal_action() check
        alt is_terminal
            R->>U: Final Result
            Note over R: Break Loop
        else is_active
            R->>W: query(action + state_history)
            W-->>R: predicted_next_state
            R->>C: update(action, predicted_next_state)
            Note over R: Detect Infinite Loops
        end
    end
```

### Key Loop Components
1.  **Terminal Detection**: Uses `is_terminal_action(action)` to identify if the agent has called `stop()` or `answer()`. If terminal, it extracts the final message and exits [demo/demo.py:184-196]().
2.  **Infinite Loop Heuristics**: The loop tracks the last 3 actions. If the agent repeats the exact same action three times consecutively, the simulation terminates to prevent token waste [demo/demo.py:199-201]().
3.  **State Management**: The `WorldModelContext` object ensures that the World Model only sees the most recent `wm_context_window` steps, preventing context overflow [demo/demo.py:119-119]().

**Sources:** [demo/demo.py:103-201](), [demo/parser.py:14-14]().

---

## Initial State Fixtures

The file `demo/initial_states.py` contains pre-defined A11y tree fixtures used to bootstrap the simulation. These are stored in the `PAGES` dictionary [demo/initial_states.py:189-194]().

### Available Fixtures
*   **`GLOBAL_START_PAGE`**: A generic portal with a weather widget, search engine selector (Google, Bing, DuckDuckGo), and site directory [demo/initial_states.py:3-54]().
*   **`HAO123_PAGE`**: A localized Chinese navigation site fixture including search tabs for Baidu, Sogou, and Bing, alongside categorized links for news and shopping [demo/initial_states.py:57-158]().
*   **`GOOGLE_PAGE`**: A standard Google search home page representation featuring the search combobox and language options [demo/initial_states.py:161-187]().

These fixtures serve as the `current_obs` for the very first step of the interaction loop [demo/demo.py:124-131]().

**Sources:** [demo/initial_states.py:1-194](), [demo/demo.py:124-131]().

---

# Page: Demo Supporting Modules

# 5.2 Demo Supporting Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/llm_client.py](demo/llm_client.py)
- [demo/parser.py](demo/parser.py)
- [demo/prompts.py](demo/prompts.py)
- [demo/trajectory_logger.py](demo/trajectory_logger.py)
- [demo/world_model_context.py](demo/world_model_context.py)

</details>



The interactive demo subsystem relies on a set of modular helper components to manage LLM communication, parse structured outputs, maintain conversational state for the World Model, and generate human-readable trajectory logs. These modules bridge the gap between the raw `unified_call` interface and the high-level agent-environment interaction loop.

## LLM Communication Wrapper

The `LLMClient` class serves as a thin abstraction layer over the core `unified_call` function [demo/llm_client.py:11-14](). It simplifies interaction by handling message formatting and retry logic.

### Key Features
*   **Unified Interface**: Supports both single-turn string prompts (typically for the Agent) and multi-turn message lists (for the World Model) [demo/llm_client.py:17-19]().
*   **Message Flattening**: Since the core `unified_call` expects a single prompt string, `LLMClient` implements `_messages_to_prompt` to serialize chat history into a single block, prepending `[Previous Response]` to assistant turns [demo/llm_client.py:57-67]().
*   **Error Handling**: Includes a configurable `max_retries` mechanism to manage transient API or network failures [demo/llm_client.py:31-54]().

**Sources:** [demo/llm_client.py:14-70]()

---

## Prompt Templates and Assembly

The `demo/prompts.py` module contains the system instructions and formatting templates required for both the Agent and the World Model.

### World Model Templates
*   `WORLD_MODEL_SYSTEM`: Defines the role of the world model, requiring reasoning within `<reason>` tags followed by the predicted page state [demo/prompts.py:3-12]().
*   `WORLD_MODEL_FIRST_STEP`: Formats the initial interaction, combining the system prompt, initial observation, and the first action [demo/prompts.py:14-21]().
*   `WORLD_MODEL_NEXT_STEP`: A simplified template for subsequent turns in a trajectory [demo/prompts.py:23-28]().

### Agent Templates
*   `AGENT_HEADER`: Contains the task goal, current observation, and interaction history [demo/prompts.py:32-46]().
*   `AGENT_ACTION_SPACE`: Defines 21 available Playwright-style actions (e.g., `click`, `fill`, `hover`) and the required `<reason>`/`<action>` output format [demo/prompts.py:48-89]().
*   `build_agent_prompt()`: A utility function that assembles the full agent prompt by truncating history to a `max_history` window [demo/prompts.py:92-110]().

**Sources:** [demo/prompts.py:1-110]()

---

## Response Parsing

The `demo/parser.py` module handles the extraction of structured data from LLM text responses using regular expressions.

### Data Structures and Functions
*   **`ParsedResponse`**: A dataclass holding the extracted `reasoning` and the actual `content` (either an action or a page state) [demo/parser.py:8-12]().
*   **`parse_response()`**: The primary parser. It searches for `<reason>`, `<think>`, and `<action>` tags. For World Model responses, it treats everything after the reasoning tags as the predicted page state, while also stripping markdown code fences [demo/parser.py:15-52]().
*   **`is_terminal_action()`**: Determines if the simulation should end by checking for the presence of `send_msg_to_user` or `report_infeasible` in the agent's action [demo/parser.py:61-63]().
*   **`extract_user_message()`**: Specifically extracts the string argument from a `send_msg_to_user('...')` call [demo/parser.py:55-58]().

**Sources:** [demo/parser.py:8-63]()

---

## World Model Context Management

The `WorldModelContext` class manages the sliding-window memory for the World Model to prevent context window overflow during long trajectories [demo/world_model_context.py:8-10]().

### Sliding Window Logic
When the number of messages exceeds `window_size * 2`, the context is compressed [demo/world_model_context.py:48-52]():
1.  The second response in the history is parsed to become the new `base_state` [demo/world_model_context.py:55-57]().
2.  The action from the third message is extracted as the `base_action` [demo/world_model_context.py:60-62]().
3.  A new "First Step" prompt is reconstructed using these values, and older history is discarded [demo/world_model_context.py:65-74]().

### Natural Language to Code Entity Mapping (Context)

| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **System Prompt** | `WORLD_MODEL_SYSTEM` | [demo/prompts.py:3]() |
| **State Prediction** | `record_response` | [demo/world_model_context.py:42]() |
| **History Compression** | `_maybe_trim` | [demo/world_model_context.py:48]() |
| **Context Window** | `window_size` | [demo/world_model_context.py:22]() |

**Sources:** [demo/world_model_context.py:8-77]()

---

## Trajectory Logging

The `TrajectoryLogger` class generates a styled HTML report of the interaction between the Agent and the World Model [demo/trajectory_logger.py:7-8]().

### Implementation Details
*   **HTML Structure**: Uses a CSS-styled container with specific classes for different turn types: `.agent-reasoning`, `.action`, `.wm-reasoning`, and `.observation` [demo/trajectory_logger.py:100-125]().
*   **Data Flow**: The demo loop calls methods like `agent_reasoning()`, `action()`, and `observation()` to append content to an internal list [demo/trajectory_logger.py:24-41]().
*   **Persistence**: The `save()` method finalizes the HTML tags and writes the content to a file (default: `trajectory.html`) [demo/trajectory_logger.py:53-57]().

### Interaction Flow Diagram

```mermaid
graph TD
    subgraph "demo/demo.py (Interaction Loop)"
        START["Start"] --> AGENT_QUERY["Query Agent"]
        AGENT_QUERY --> PARSE_ACTION["parse_response()"]
        PARSE_ACTION --> LOG_ACTION["TrajectoryLogger.action()"]
        LOG_ACTION --> TERM_CHECK{"is_terminal_action()"}
        TERM_CHECK -- No --> WM_CONTEXT["WorldModelContext.build_next_input()"]
        WM_CONTEXT --> WM_QUERY["Query World Model"]
        WM_QUERY --> WM_REC["WorldModelContext.record_response()"]
        WM_REC --> LOG_OBS["TrajectoryLogger.observation()"]
        LOG_OBS --> AGENT_QUERY
        TERM_CHECK -- Yes --> FINISH["TrajectoryLogger.finish()"]
    end

    subgraph "Supporting Modules"
        LLMC["LLMClient.query()"]
        PARSER["demo/parser.py"]
        PROMPTS["demo/prompts.py"]
    end

    AGENT_QUERY -.-> LLMC
    WM_QUERY -.-> LLMC
    PARSE_ACTION -.-> PARSER
    WM_CONTEXT -.-> PROMPTS
```

**Sources:** [demo/trajectory_logger.py:7-135](), [demo/parser.py:15-63](), [demo/world_model_context.py:26-41]()

---

# Page: Evaluation Benchmark (WebWorld-Bench)

# Evaluation Benchmark (WebWorld-Bench)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/task_config.yaml](config/task_config.yaml)
- [data.tar.gz](data.tar.gz)

</details>



The **WebWorld-Bench** is an intrinsic evaluation framework designed to measure the performance of web world models across diverse formats and scenarios. It evaluates the model's ability to predict the next state of a web environment given a current state and a specific action. The benchmark moves beyond simple lexical matching, employing LLM-based reasoning to judge functional correctness and perceptual plausibility.

The benchmark covers nine distinct task categories and utilizes two primary scoring dimensions to provide a comprehensive assessment of a model's "world modeling" capabilities.

## Benchmark Task Categories

WebWorld-Bench evaluates models across nine active categories, ranging from basic accessibility (A11y) tree predictions to complex multi-turn trajectories and various code-based web representations.

### Task Types and Formats
The tasks are defined in `config/task_config.yaml` [config/task_config.yaml:3-17]() and include:

| Category | Description | Data Format |
| :--- | :--- | :--- |
| **base** | Standard single-step state transitions using A11y trees. | `.jsonl` |
| **fine_grained** | Focuses on subtle UI changes (e.g., hover effects, toggle states). | `.jsonl` |
| **multi_tab** | Scenarios involving multiple open browser tabs/windows. | `.jsonl` |
| **long** | Multi-turn trajectory sequences for long-horizon consistency. | `.json` |
| **xml / html / markdown** | Next-state prediction using code-centric web representations. | `.jsonl` |
| **playwright** | State transitions represented via Playwright scripts/logs. | `.jsonl` |
| **Web2NAL** | Natural language descriptions of web states and actions. | `.jsonl` |

### Data Management
Evaluation data is stored in a compressed archive `data.tar.gz` [README.md:84](), which expands into the structure defined in the task configuration. The `Pipeline` class in `core/pipeline.py` orchestrates the execution of these tasks by dispatching them to the `TaskFactory` [core/pipeline.py:100-110]().

For details on data formats and configuration, see **[Benchmark Task Categories](#6.1)**.

## Scoring Methodology

The evaluation framework utilizes two primary metrics to assess model performance. Unlike traditional NLP metrics (like BLEU or ROUGE), these metrics use a high-performance LLM (defined as `evaluation_model` [config/task_config.yaml:19-21]()) to judge the semantic and causal quality of the output.

### 1. Factuality Score (`action_effect_accuracy_score`)
This metric measures the **causal correctness** of the state transition. The evaluator checks if the predicted state accurately reflects the consequences of the provided action (e.g., if clicking a "Submit" button results in a "Success" message or a new page). 
* **Web2NAL Variant:** Uses specialized prompts to evaluate natural language descriptions of web dynamics.

### 2. Web Turing Score (`plausibility_score`)
This is an **adversarial discrimination** metric. The evaluator is presented with the model's prediction and the ground truth in a randomized A/B format. The evaluator must determine which state is more plausible given the context. This measures the perceptual realism of the simulation.

### Metric Aggregation
Results are processed by the `analyze_hierarchical_metrics` function in `core/pipeline.py` [core/pipeline.py:166-175](), which rolls up individual sample scores into category-level and global averages.

For details on the evaluation prompts and calculation logic, see **[Scoring Methodology](#6.2)**.

## Result Storage and Analysis

Evaluation results are stored hierarchically to allow for easy auditing and comparison across model versions.

### Directory Structure
Results are saved under the `results/` directory, organized by model name:
```text
results/
└── <model_name>/
    ├── <task_name>.infer.log   # Raw model inferences
    ├── <task_name>.eval.log    # LLM-judged scores and reasoning
    └── summary.json            # Aggregated metrics for the model run
```

### The Evaluation Loop
The system follows a "Log-and-Merge" pattern to ensure data safety during long-running evaluations:
1. **Inference:** The `Pipeline` generates responses and saves them to `.infer.log` [core/pipeline.py:118-124]().
2. **Evaluation:** The `TaskRunner` calls the evaluation API and appends results to `.eval.log` [core/pipeline.py:140-150]().
3. **Analysis:** The system reads these logs to produce the final hierarchical report.

### System Flow: From Configuration to Results
The following diagram illustrates how the benchmark components interact.

**WebWorld-Bench Execution Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        TC["task_config.yaml"]
        MC["model_config.yaml"]
    end

    subgraph "Core Entity Space (Code)"
        P["Pipeline (core/pipeline.py)"]
        TF["TaskFactory (core/task.py)"]
        TR["TaskRunner (core/runner.py)"]
        UA["unified_call (core/serve/unified_api.py)"]
    end

    subgraph "Output Space"
        RL["results/<model_name>/*.eval.log"]
        AS["Aggregated Metrics (summary.json)"]
    end

    TC --> P
    MC --> UA
    P --> TF
    TF --> TR
    TR --> UA
    UA --> RL
    RL --> AS
```
Sources: [core/pipeline.py:34-50](), [core/task.py:20-45](), [core/runner.py:25-40](), [config/task_config.yaml:3-25]()

### Mapping Natural Language Tasks to Code Entities
This diagram bridges the conceptual task categories to the internal class structures used during evaluation.

**Task Abstraction Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (Task Categories)"
        B["Base/A11y"]
        L["Long Trajectory"]
        W2N["Web2NAL"]
        C["Code (HTML/XML)"]
    end

    subgraph "Code Entity Space"
        WMT["WebWorldModelTask (core/task.py)"]
        BT["BaseTask (core/task.py)"]
        EV["evaluate_response (core/evaluation.py)"]
    end

    B --> WMT
    L --> WMT
    W2N --> WMT
    C --> WMT
    WMT -- inherits --> BT
    WMT -- calls --> EV
```
Sources: [core/task.py:80-150](), [core/evaluation.py:10-30]()

---
For more information, see the child pages:
- [Benchmark Task Categories](#6.1)
- [Scoring Methodology](#6.2)

---

# Page: Benchmark Task Categories

# Benchmark Task Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/global_config.yaml](config/global_config.yaml)
- [config/task_config.yaml](config/task_config.yaml)
- [core/tasks/web_wm.py](core/tasks/web_wm.py)

</details>



WebWorld-Bench evaluates the capabilities of world models across nine active task categories. These tasks range from basic single-step state predictions to complex multi-turn trajectories and natural language descriptions of web actions. The evaluation framework supports multiple data formats (JSON and JSONL) and employs specific prompt strategies for different task types.

## Task Overview and Data Formats

The benchmark tasks are defined in `config/global_config.yaml` and mapped to data files in `config/task_config.yaml`. The `WebWorldModelTask` class in `core/tasks/web_wm.py` is responsible for loading these samples and preparing them for inference.

### Data File Formats
The system handles two primary data formats based on the file extension:
1.  **JSONL (Line-delimited JSON):** Used for most categories (base, fine_grained, etc.). Each line represents a single evaluation sample.
2.  **JSON (Standard JSON):** Specifically used for the `long` task category. This format stores an array of trajectories, where each trajectory contains a sequence of interaction steps [core/tasks/web_wm.py:130-143]().

### Configuration Parameters
Each task entry in `global_config.yaml` supports a `sample_num` argument. This parameter limits the number of samples loaded from the data file to ensure efficient evaluation cycles [config/global_config.yaml:11-43]().

| Task Category | Data File Path (relative to project root) | Format | Description |
| :--- | :--- | :--- | :--- |
| `base` | `./data/web_wm/eval_data/base.jsonl` | JSONL | Standard single-step state transition prediction. |
| `fine_grained` | `./data/web_wm/eval_data/fine_grained.jsonl` | JSONL | Detailed element-level state changes. |
| `multi_tab` | `./data/web_wm/eval_data/multi_tab.jsonl` | JSONL | State transitions involving multiple browser tabs. |
| `long` | `./data/web_wm/eval_data/long.json` | JSON | Multi-turn trajectory sequences. |
| `xml` | `./data/web_wm/eval_data/xml.jsonl` | JSONL | Predictions involving XML-formatted accessibility trees. |
| `html` | `./data/web_wm/eval_data/html.jsonl` | JSONL | Predictions involving raw or processed HTML. |
| `markdown` | `./data/web_wm/eval_data/markdown.jsonl` | JSONL | Predictions involving Markdown representations. |
| `playwright` | `./data/web_wm/eval_data/playwright.jsonl` | JSONL | Actions formatted as Playwright scripts. |
| `Web2NAL` | `./data/web_wm/eval_data/Web2NAL.jsonl` | JSONL | Natural language descriptions of actions (Natural Action Language). |

**Sources:**
- [config/global_config.yaml:8-44]()
- [config/task_config.yaml:3-17]()
- [core/tasks/web_wm.py:44-60]()
- [core/tasks/web_wm.py:125-154]()

---

## Technical Implementation: Data Loading Flow

The `WebWorldModelTask` class initializes by resolving the absolute path of the data files using the project root. It then populates a `samples_map` which serves as the primary data source for the `TaskRunner`.

### Data Loading Logic
The `_load_all_samples_into_map` function differentiates between the `long` (trajectory-based) and standard (step-based) tasks.

Title: Data Loading and Task Resolution
```mermaid
graph TD
    subgraph "Configuration Space"
        GC["global_config.yaml"]
        TC["task_config.yaml"]
    end

    subgraph "Code Entity Space"
        WWM["WebWorldModelTask (core/tasks/web_wm.py)"]
        TF["TaskFactory (core/tasks/base_task.py)"]
        TR["TaskRunner (core/runner.py)"]
    end

    GC -- "task_path & sample_num" --> TF
    TF -- "instantiates" --> WWM
    TC -- "data_paths mapping" --> WWM
    
    WWM -- "_get_data_path_for_task()" --> DP["Resolved Absolute Path"]
    DP -- "if .json" --> LJ["Load Trajectories (long)"]
    DP -- "if .jsonl" --> LS["Load Samples (base/others)"]
    
    LJ -- "Populate" --> SM["samples_map"]
    LS -- "Populate" --> SM
    
    SM -- "fetch_task()" --> TR
```

**Sources:**
- [core/tasks/web_wm.py:16-88]()
- [core/tasks/web_wm.py:121-160]()
- [core/tasks/base_task.py:12-12]()

---

## Specialized Task Categories

### 1. Multi-turn Trajectories (long)
The `long` task category is unique because it evaluates the model's ability to maintain consistency across a sequence of actions. Unlike single-step tasks that provide a single `observation` and `action`, the `long` task provides a `trajectory` array. The model must predict the subsequent state for various points within the sequence [core/tasks/web_wm.py:141-150]().

### 2. Web2NAL (Natural Action Language)
Web2NAL tasks focus on the linguistic understanding of web interactions. The system identifies these tasks by checking the task suffix [core/tasks/web_wm.py:90-93](). For Web2NAL, the evaluation logic uses a specialized prompt (`WEB2NAL_EVAL_PROMPT`) that focuses on whether the model correctly described the action in natural language rather than just predicting technical state changes.

### 3. Representation Tasks (xml, html, markdown)
These tasks evaluate the model's robustness to different DOM representation formats. While the core logic remains the same, the input observations are formatted specifically as XML, HTML, or Markdown to test the model's structural parsing capabilities.

---

## Inference and Evaluation Dispatch

The `WebWorldModelTask` uses two distinct scoring methodologies: **Factuality** (Action Effect Accuracy) and **Plausibility** (Web Turing Score).

Title: Task-Specific Prompting and Evaluation
```mermaid
graph TD
    subgraph "Task Logic (core/tasks/web_wm.py)"
        WWM["WebWorldModelTask"]
        ISW["_is_web2nal_task()"]
        GP["generate_prompt()"]
        EV["evaluate()"]
    end

    subgraph "Metrics (core/tasks/web_wm.py)"
        FEA["action_effect_accuracy_score"]
        PLS["plausibility_score"]
    end

    WWM --> ISW
    ISW -- "True" --> P1["Use Web2NAL Prompts"]
    ISW -- "False" --> P2["Use Standard Prompts"]
    
    GP -- "Wraps" --> P1
    GP -- "Wraps" --> P2
    
    EV -- "Calculates" --> FEA
    EV -- "Calculates" --> PLS
```

### Alternating vs. Paired Trajectories
For the `plausibility_score` (Web Turing Score), the system generates "paired" trajectories. It presents the model with a correct state transition and a distractor, requiring the model to identify the more plausible one. This is handled by randomized option ordering to prevent positional bias during LLM-based evaluation.

**Sources:**
- [core/tasks/web_wm.py:21-25]()
- [core/tasks/web_wm.py:86-93]()
- [core/tasks/web_wm.py:130-150]()

---

# Page: Scoring Methodology

# Scoring Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/pipeline.py](core/pipeline.py)
- [core/tasks/web_wm.py](core/tasks/web_wm.py)

</details>



The WebWorld evaluation framework (WebWorld-Bench) utilizes two primary scoring dimensions to assess a world model's performance: **Factuality** and **Web Turing Score**. These metrics are designed to measure both the causal accuracy of state transitions and the perceptual realism of the generated web states.

## Overview of Metrics

The scoring logic is encapsulated within the `WebWorldModelTask` class, which manages the evaluation lifecycle for various task categories [core/tasks/web_wm.py:16-25]().

| Metric | Code Identifier | Description |
| :--- | :--- | :--- |
| **Factuality Score** | `action_effect_accuracy_score` | Measures if the predicted next state correctly reflects the causal consequences of an action [core/tasks/web_wm.py:22](). |
| **Web Turing Score** | `plausibility_score` | An adversarial A/B test where a judge determines if a generated state is more plausible than a ground-truth state [core/tasks/web_wm.py:23](). |
| **Total Score** | `total_score` | The arithmetic mean of Factuality and Web Turing scores [core/tasks/web_wm.py:24](). |

## Factuality Score (`action_effect_accuracy_score`)

This metric evaluates the functional correctness of the world model. It determines whether the model understands how specific actions (e.g., clicking a button, typing in a field) transform the current page state into the next state.

### Implementation Logic
The evaluation is performed by an LLM judge (configured via `evaluation_model` in `task_config.yaml`). The judge is provided with:
1. The **Current State**.
2. The **Action** performed.
3. The **Predicted Next State** (from the model being evaluated).
4. The **Ground Truth Next State**.

The judge must output a binary score (1 for correct, 0 for incorrect) based on whether the predicted state captures the essential changes required by the action [core/tasks/web_wm.py:534-550]().

### Web2NAL vs. Standard Prompting
The Factuality evaluation employs two distinct prompting strategies based on the task type:

*   **Standard Tasks**: Used for A11y Tree, HTML, XML, and Markdown formats. The judge compares the structural changes between the prediction and the ground truth [core/tasks/web_wm.py:534-545]().
*   **Web2NAL Tasks**: Specifically for the Natural Language (Web2NAL) category. The prompt is tailored to evaluate descriptive accuracy rather than structural or lexical matching [core/tasks/web_wm.py:516-532]().

**Sources:** `core/tasks/web_wm.py`, `config/task_config.yaml`

## Web Turing Score (`plausibility_score`)

The Web Turing Score measures the "realism" of the model's output through an adversarial discrimination task. It assesses whether the generated content is indistinguishable from real web data to an LLM judge.

### Adversarial A/B Discrimination
In this setup, the judge is presented with two options in a randomized order:
*   **Option A/B**: The ground truth state.
*   **Option B/A**: The model-generated state.

The judge is asked: *"Which of the following page states is more plausible/realistic given the previous context?"*

### Randomized Option Ordering
To prevent positional bias in the LLM judge, the order of the ground truth and the model prediction is randomized for every sample [core/tasks/web_wm.py:596-601]().

*   If the judge selects the **model's prediction** as the more plausible one, the model receives a score of **1**.
*   If the judge selects the **ground truth**, the model receives a score of **0**.

A high Web Turing Score indicates that the model's hallucinations or generations are perceived as being as realistic as (or more realistic than) actual web states [core/tasks/web_wm.py:603-625]().

**Sources:** `core/tasks/web_wm.py`, `README.md`

## Data Flow and Metric Aggregation

The evaluation results flow from individual task evaluations up to a global summary through a hierarchical aggregator.

### Evaluation Data Flow
The `Pipeline` class orchestrates the transition from inference logs to evaluation results.

```mermaid
graph TD
    subgraph "Inference Phase"
        A["unified_call()"] -->|Raw Output| B[".infer.log"]
    end

    subgraph "Evaluation Phase"
        B --> C["TaskRunner.evaluate()"]
        C --> D["WebWorldModelTask.evaluate()"]
        D -->|LLM Judge Call| E["Factuality/Turing Scoring"]
        E --> F[".eval.log"]
    end

    subgraph "Aggregation Phase"
        F --> G["Pipeline.analyze_hierarchical_metrics()"]
        G --> H["Final JSON Summary"]
    end
```
**Sources:** `core/pipeline.py:110-160`(), `core/tasks/web_wm.py:465-490`()

### Hierarchical Metric Aggregator
The `analyze_hierarchical_metrics` function in `core/pipeline.py` processes the `.eval.log` file to compute averages across different levels of the task hierarchy [core/pipeline.py:410-445]().

1.  **Sample Level**: Individual `action_effect_accuracy_score` and `plausibility_score` for each task ID.
2.  **Task Level**: Averages scores for all samples within a specific category (e.g., `long`, `multi_tab`).
3.  **Global Level**: Computes the `total_score` by averaging the Factuality and Turing scores across all tasks [core/tasks/web_wm.py:24]().

### Score Computation Formula
The `total_score` is computed at the task level as:
$$\text{total\_score} = \frac{\text{action\_effect\_accuracy\_score} + \text{plausibility\_score}}{2}$$
This ensures that a model must be both causally accurate and perceptually realistic to achieve a high overall ranking [core/tasks/web_wm.py:627-635]().

**Sources:** `core/pipeline.py`, `core/tasks/web_wm.py`

## Implementation Components

The following diagram maps the logical scoring concepts to the specific code entities responsible for their execution.

```mermaid
classDiagram
    class Pipeline {
        +log_file: str
        +eval_log_file: str
        +evaluate_and_save()
        +analyze_hierarchical_metrics()
    }
    class TaskRunner {
        +evaluate(item)
    }
    class WebWorldModelTask {
        +registered_metrics: list
        +evaluate(sample_id, model_output)
        -_evaluate_factuality(gt, pred)
        -_evaluate_turing(gt, pred)
    }
    class UnifiedAPI {
        +unified_call(model_config, prompt)
    }

    Pipeline "1" *-- "many" TaskRunner : manages
    TaskRunner "1" o-- "1" WebWorldModelTask : executes
    WebWorldModelTask ..> UnifiedAPI : calls judge
```

**Sources:** `core/pipeline.py:16-40`(), `core/runner.py:8-15`(), `core/tasks/web_wm.py:16-25`(), `core/serve/unified_api.py:13-25`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/global_config.yaml](config/global_config.yaml)
- [core/pipeline.py](core/pipeline.py)
- [core/serve/unified_api.py](core/serve/unified_api.py)
- [core/tasks/web_wm.py](core/tasks/web_wm.py)
- [demo/world_model_context.py](demo/world_model_context.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the WebWorld project. It serves as a technical reference for engineers onboarding to the browser simulator and evaluation framework.

## Core Concepts

### World Model
In the context of WebWorld, a **World Model** is a large language model trained to simulate the state transitions of a web browser. Given a current page state (e.g., A11y Tree, HTML) and an agent action (e.g., `click [15]`), the model predicts the subsequent state of the page [README.md:14-24]().

### A11y Tree (Accessibility Tree)
The primary state representation used by WebWorld. It is a simplified version of the DOM tree that focuses on interactive elements, labels, and roles, making it more token-efficient for LLMs than raw HTML [README.md:126-170]().

### Web2NAL
A specific data format and task category where "NAL" stands for **Natural Language**. In these tasks, the model predicts or describes state changes using natural language instead of structured markup [core/tasks/web_wm.py:90-94]().

## Evaluation Metrics

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Factuality Score** | Measures the functional correctness of state transitions. It uses an LLM judge to determine if the predicted state logically follows the action. | [core/tasks/web_wm.py:22-25]() |
| **Web Turing Score** | Measures perceptual realism. It is calculated via **Plausibility Score**, an adversarial A/B test where the model must distinguish a real state from a hallucinated one. | [README.md:37-40]() |
| **Action Effect Accuracy** | The internal metric name (`action_effect_accuracy_score`) used to track Factuality. | [core/tasks/web_wm.py:22]() |

**Sources:** [README.md:37-50](), [core/tasks/web_wm.py:21-25]()

## System Components

### Unified API
A centralized abstraction layer that decouples the evaluation logic from specific LLM providers. It handles dispatching requests to different backends like OpenAI, DashScope, or local vLLM instances [core/serve/unified_api.py:49-88]().

### TaskRunner
The execution engine for a single evaluation sample. It handles the lifecycle of generating a prompt, calling the model, and invoking the evaluation metric for that specific sample [core/runner.py:8-15]().

### Pipeline
The high-level orchestrator that manages multi-threaded execution across all selected tasks. It handles state persistence using `.infer.log` and `.eval.log` files to support resuming interrupted runs [core/pipeline.py:16-30]().

### Sliding Window (Context Management)
A technique used in the interactive demo to maintain long-horizon simulations (30+ steps). When the token limit is approached, the `WorldModelContext` trims the history by collapsing the earliest state-action pair into a new "initial" state [demo/world_model_context.py:48-77]().

## Technical Diagrams

### Model Interaction Flow
The following diagram illustrates how the `Pipeline` coordinates with the `TaskRunner` and `Unified API` to process evaluation data.

**Data Flow: From Config to Result**
```mermaid
graph TD
    subgraph "Configuration Space"
        GC["global_config.yaml"]
        TC["task_config.yaml"]
        MC["model_config.yaml"]
    end

    subgraph "Execution Space (core/pipeline.py)"
        P["class Pipeline"]
        TR["class TaskRunner"]
    end

    subgraph "Service Space (core/serve/)"
        UA["unified_call()"]
        BD["Backend Drivers (oai.py, dlc.py, etc.)"]
    end

    GC --> P
    TC --> P
    MC --> P
    P -- "instantiates" --> TR
    TR -- "calls" --> UA
    UA -- "dispatches" --> BD
    BD -- "returns response" --> TR
    TR -- "updates" --> P
    P -- "writes to" --> LOG[".infer.log / .eval.log"]
```
**Sources:** [core/pipeline.py:16-40](), [core/runner.py:8-15](), [core/serve/unified_api.py:49-81](), [config/global_config.yaml:1-10]()

### Demo Interaction Loop
This diagram maps the natural language concepts of "Agent" and "World" to their specific code implementations in the `demo/` directory.

**Interaction Loop: Natural Language to Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Agent (Decision Maker)"]
        W["World (Environment Simulator)"]
        C["Context (Memory)"]
    end

    subgraph "Code Entity Space"
        AC["demo/demo.py: AgentConfig"]
        LLMC["demo/llm_client.py: LLMClient"]
        WMC["demo/world_model_context.py: WorldModelContext"]
        UA_CALL["core/serve/unified_api.py: unified_call"]
    end

    A <==> AC
    A -- "requests action" --> LLMC
    W <==> UA_CALL
    C <==> WMC
    
    LLMC -- "uses" --> UA_CALL
    WMC -- "manages window" --> LLMC
```
**Sources:** [demo/world_model_context.py:8-25](), [core/serve/unified_api.py:49-63](), [README.md:91-97]()

## File Suffixes & Logging

*   `.infer.log`: An append-only JSONL file where raw model responses are stored during the inference phase [core/pipeline.py:24-25]().
*   `.eval.log`: An append-only JSONL file where the results of the LLM judge or lexical matching are stored [core/pipeline.py:27-28]().
*   `data.tar.gz`: The compressed archive containing the evaluation datasets (JSON/JSONL) for the nine benchmark categories [README.md:80-85]().

**Sources:** [core/pipeline.py:24-28](), [README.md:80-85]()