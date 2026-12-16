<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 5 PTQ Evaluation System · fetched 2026-11-22 -->

# PTQ Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ptq.md](docs/ptq.md)
- [scripts/ptq/__main__.py](scripts/ptq/__main__.py)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [scripts/resources.py](scripts/resources.py)

</details>



## Purpose and Scope

The PTQ Evaluation System provides a comprehensive framework for benchmarking post-training quantization (PTQ) methods on language models. This system enables systematic comparison of quantization techniques, including standard round-to-nearest (RTN) quantization, the Four Over Six (4/6) adaptive block scaling method, and advanced methods like AWQ, GPTQ, and SpinQuant.

The framework supports two primary evaluation pathways:
1.  **Hugging Face-based (Old):** Supports a wide variety of PTQ methods (AWQ, GPTQ, SpinQuant, SmoothQuant) and standard datasets like WikiText [README.md:65-96]().
2.  **vLLM-based (New):** Optimized for Adaptive Block-Scaled Data Types (4/6 and IF4) using vLLM for high-performance inference on Blackwell GPUs [README.md:42-63]().

This page provides an architectural overview. For details on specific methods, see [Evaluation Methods](#5.1). For usage instructions, see [Running Evaluations](#5.2). For cloud deployment, see [Modal Deployment](#5.3).

**Sources**: [README.md:42-96](), [scripts/ptq/__main__.py:1-132]()

---

## System Architecture

The evaluation system bridges user CLI commands to model execution through an orchestration layer that handles different backends (Hugging Face or vLLM) and environments (Local or Modal).

### Architecture Mapping: CLI to Code Entities

The following diagram maps high-level evaluation components to their specific code implementations.

```mermaid
graph TB
    subgraph "CLI Entrypoints"
        ptq_vllm["scripts.ptq<br/>(vLLM-based)"]
        ptq_hf["scripts.ptq_hf<br/>(HF-based)"]
    end
    
    subgraph "Evaluation Coordinators"
        local_coord["LocalEvaluationCoordinator<br/>scripts/ptq_hf/coordinators.py"]
        modal_coord["ModalEvaluationCoordinator<br/>scripts/ptq_hf/coordinators.py"]
    end
    
    subgraph "Evaluator Implementations"
        base_eval["PTQEvaluator<br/>scripts/ptq_hf/evaluators/evaluator.py"]
        rtn_eval["RTNEvaluator<br/>scripts/ptq_hf/evaluators/rtn.py"]
        spin_eval["SpinQuantEvaluator<br/>scripts/ptq_hf/evaluators/spinquant.py"]
    end
    
    subgraph "Inference Backends"
        vllm_serve["vllm serve<br/>scripts/ptq/__main__.py"]
        hf_model["AutoModelForCausalLM<br/>transformers"]
    end

    ptq_vllm --> vllm_serve
    ptq_hf --> local_coord
    ptq_hf --> modal_coord
    
    local_coord --> base_eval
    modal_coord --> base_eval
    
    base_eval -.-> rtn_eval
    base_eval -.-> spin_eval
    
    rtn_eval --> hf_model
```

**Diagram: PTQ Evaluation Architecture and Code Entity Mapping**

**Sources**: [scripts/ptq/__main__.py:146-157](), [scripts/ptq_hf/__main__.py:102-115](), [scripts/ptq_hf/evaluators/evaluator.py:1-30](), [scripts/ptq_hf/evaluators/rtn.py:32-112]()

---

## Evaluation Workflows

The system manages the lifecycle of a PTQ experiment: environment setup, quantization, inference, and metric collection.

### vLLM-based Workflow (New)
This workflow is used for benchmarking 4/6 and IF4 schemes. It launches a vLLM server with specialized quantization configs and queries it for task completion [scripts/ptq/__main__.py:146-157]().

1.  **Server Initialization:** Spawns a `vllm serve` process with specific flags like `--quantization if4` or `--quantization mxfp4_46` [scripts/ptq/__main__.py:146-157]().
2.  **Resource Management:** Automatically configures tensor parallelism and expert parallelism for MoE models (e.g., Qwen 3.5 A3B) [scripts/ptq/__main__.py:174-186]().
3.  **Persistence:** Results are stored in a local or remote SQLite database (`results.db`) using SQLAlchemy [scripts/ptq/__main__.py:47-56]().

### Hugging Face-based Workflow (Old)
This workflow supports complex PTQ methods that require calibration or optimization phases.

1.  **Method Dispatch:** The `LocalEvaluationCoordinator` selects an evaluator based on the `--ptq-method` flag (e.g., `rtn`, `awq`, `gptq`, `spinquant`) [scripts/ptq_hf/__main__.py:48-115]().
2.  **Quantization/Optimization:** Methods like SpinQuant invoke an optimizer (e.g., `SpinQuantOptimizer`) to learn rotation matrices before evaluation [scripts/ptq_hf/evaluators/spinquant.py:70-80]().
3.  **Benchmarking:** Uses the `lm_eval` framework to compute accuracy or perplexity [scripts/ptq_hf/__main__.py:21-24]().

**Sources**: [scripts/ptq/__main__.py:47-56](), [scripts/ptq/__main__.py:146-186](), [scripts/ptq_hf/evaluators/spinquant.py:70-131](), [README.md:42-96]()

---

## Execution Environments

The system is designed to be hardware-agnostic where possible but leverages specialized hardware for performance.

### Logic and Resource Flow

```mermaid
flowchart TD
    subgraph "Execution Choice"
        cli_call["python -m scripts.ptq"]
        modal_flag{"--modal?"}
    end

    subgraph "Local Environment"
        local_exec["Local Machine<br/>(Requires Blackwell for CUDA/Triton)"]
        sqlite_local["results.db<br/>(Local Filesystem)"]
    end

    subgraph "Modal Cloud Environment"
        modal_app["modal.App('fouroversix')"]
        gpu_b200["GPU='B200:8'<br/>scripts/ptq/__main__.py:74"]
        vol["modal.Volume<br/>'/fouroversix'"]
    end

    cli_call --> modal_flag
    modal_flag -->|No| local_exec
    modal_flag -->|Yes| modal_app
    
    local_exec --> sqlite_local
    modal_app --> gpu_b200
    gpu_b200 --> vol
    vol --> sqlite_remote["results.db<br/>(Remote Volume)"]
```

**Diagram: Execution Environment and Data Persistence Flow**

| Feature | Local Execution | Modal Execution |
| :--- | :--- | :--- |
| **Hardware** | User-provided (B200/RTX 5090 for speed) | Remote B200 GPUs [scripts/ptq/__main__.py:74]() |
| **Setup** | Manual dependency install [README.md:12-30]() | Automated via `get_image()` [scripts/resources.py:192-204]() |
| **Persistence** | Local SQLite file [scripts/ptq/__main__.py:50-51]() | Modal Volume (`/fouroversix`) [scripts/ptq/__main__.py:52-53]() |
| **Parallelism** | Multi-GPU local server [scripts/ptq/__main__.py:174-186]() | Distributed remote workers [scripts/ptq_hf/coordinators.py]() |

**Sources**: [scripts/ptq/__main__.py:47-56](), [scripts/ptq/__main__.py:72-79](), [scripts/resources.py:17-25](), [scripts/resources.py:192-204]()

---

## Key CLI Components

The evaluation system is controlled via two primary CLI modules:

*   **`scripts.ptq`**: The modern interface for vLLM-based evaluations. It supports schemes like `if4`, `mxfp4`, and `mxfp4_46` (4/6) [scripts/ptq/utils.py]().
*   **`scripts.ptq_hf`**: The legacy interface for method-heavy PTQ experiments. It supports options for `activation_scale_rule`, `weight_scale_rule`, and `weight_scale_2d` [scripts/ptq_hf/__main__.py:13-65]().

For details on configuration parameters and task selection, see [Running Evaluations](#5.2).

**Sources**: [scripts/ptq/__main__.py:80-94](), [scripts/ptq_hf/__main__.py:13-65]()

---

