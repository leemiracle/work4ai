<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 11 Evaluation · fetched 2026-11-13 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/environments.md](docs/guides/environments.md)
- [docs/guides/eval.md](docs/guides/eval.md)
- [examples/configs/evals/eval.yaml](examples/configs/evals/eval.yaml)
- [examples/configs/evals/mmlu_pro.yaml](examples/configs/evals/mmlu_pro.yaml)
- [examples/prompts/mmlu_pro.txt](examples/prompts/mmlu_pro.txt)
- [nemo_rl/data/datasets/eval_datasets/__init__.py](nemo_rl/data/datasets/eval_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/aime.py](nemo_rl/data/datasets/response_datasets/aime.py)
- [nemo_rl/environments/games/sliding_puzzle.py](nemo_rl/environments/games/sliding_puzzle.py)
- [nemo_rl/environments/interfaces.py](nemo_rl/environments/interfaces.py)
- [nemo_rl/environments/math_environment.py](nemo_rl/environments/math_environment.py)
- [nemo_rl/evals/answer_parsing.py](nemo_rl/evals/answer_parsing.py)
- [nemo_rl/evals/eval.py](nemo_rl/evals/eval.py)
- [nemo_rl/models/huggingface/common.py](nemo_rl/models/huggingface/common.py)
- [tests/test_suites/release.txt](tests/test_suites/release.txt)
- [tests/unit/data/datasets/test_eval_dataset.py](tests/unit/data/datasets/test_eval_dataset.py)
- [tests/unit/environments/test_math_environment.py](tests/unit/environments/test_math_environment.py)
- [tests/unit/models/generation/test_vllm_large_model.py](tests/unit/models/generation/test_vllm_large_model.py)
- [tests/unit/models/huggingface/test_common.py](tests/unit/models/huggingface/test_common.py)
- [tests/unit/reference_configs/eval.yaml](tests/unit/reference_configs/eval.yaml)
- [tests/unit/test_envs.py](tests/unit/test_envs.py)

</details>



The NeMo RL evaluation framework provides a standardized way to assess model performance across a variety of benchmarks. It supports zero-shot and few-shot evaluation using the `vLLM` backend for high-throughput inference and includes built-in parsers for common reasoning and multiple-choice tasks.

The evaluation system is designed to work with models in HuggingFace format. For models trained within NeMo RL using the PyTorch Distributed Checkpoint (DCP) format, a conversion step is required using `convert_dcp_to_hf.py` before running evaluation [docs/guides/eval.md:9-23]().

### Evaluation Architecture

The evaluation process is orchestrated by `run_eval.py`, which utilizes a `RayVirtualCluster` to manage compute resources and a `VllmGeneration` backend to handle model inference [nemo_rl/evals/eval.py:135-157](). Data is prepared using `eval_collate_fn`, which handles both text-based and multimodal (VLM) data formats [nemo_rl/evals/eval.py:126-131]().

**Evaluation System Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Datasets (MMLU, GPQA, MATH)"] --> B["Prompt Templates (.txt)"]
    end

    subgraph "Code Entity Space"
        B --> C["run_eval.py (Entrypoint)"]
        C --> D["EvalConfig (nemo_rl/evals/eval.py)"]
        D --> E["RayVirtualCluster (nemo_rl/distributed/virtual_cluster.py)"]
        E --> F["VllmGeneration (nemo_rl/models/generation/vllm.py)"]
        F --> G["MathEnv (nemo_rl/environments/math_environment.py)"]
        G --> H["eval_pass_k / eval_cons_k (nemo_rl/evals/eval.py)"]
    end
```
**Sources:** [nemo_rl/evals/eval.py:44-63](), [nemo_rl/evals/eval.py:135-157](), [nemo_rl/evals/eval.py:175-215](), [docs/guides/eval.md:38-46]()

---

### Evaluation Framework

The framework is built around the `EvalConfig` and `MasterConfig` structures, which define metrics, sampling parameters, and hardware requirements [nemo_rl/evals/eval.py:44-63](). It supports two primary metrics for assessing model reliability:
*   **pass@k**: An unbiased estimator for the probability that at least one of $k$ generated samples is correct [nemo_rl/evals/eval.py:178-203]().
*   **cons@k**: A self-consistency metric that evaluates the model's ability to arrive at the correct answer across multiple reasoning paths [nemo_rl/evals/eval.py:206-215]().

The `setup` function handles data loading via `DataLoader` using `eval_collate_fn` and manages the initialization of the `VllmGeneration` engine on a `RayVirtualCluster` [nemo_rl/evals/eval.py:74-170](). Evaluation can be performed on local datasets by specifying `problem_key` and `solution_key` in the configuration [nemo_rl/data/datasets/eval_datasets/__init__.py:99-107]().

For details, see [Evaluation Framework](#11.1).

**Sources:** [nemo_rl/evals/eval.py:44-63](), [nemo_rl/evals/eval.py:74-170](), [nemo_rl/evals/eval.py:178-215](), [nemo_rl/data/datasets/eval_datasets/__init__.py:99-107]()

---

### Evaluation Configurations and Benchmarks

NeMo RL includes pre-configured YAML files for standard industry benchmarks. These configurations specify the dataset, the appropriate prompt template, and the required verifier (e.g., `multilingual_multichoice` for MMLU and GPQA) [examples/configs/evals/eval.yaml:1-61](), [docs/guides/eval.md:63-88]().

| Benchmark | Dataset Name | Verifier Type | Config File |
| :--- | :--- | :--- | :--- |
| **MMLU** | `mmlu` | `multilingual_multichoice` | `mmlu.yaml` |
| **GPQA** | `gpqa` | `multilingual_multichoice` | `gpqa_eval.yaml` |
| **MATH** | `math` | `math` | `math_eval.yaml` |
| **AIME** | `AIME2024` | `math` | `eval.yaml` |

The `load_eval_dataset` utility acts as a factory for various benchmark classes including `MathDataset`, `GPQADataset`, and `MMLUDataset` [nemo_rl/data/datasets/eval_datasets/__init__.py:32-110](). It also supports multimodal datasets like `MMAUDataset` and `DailyOmniEvalDataset` [nemo_rl/data/datasets/eval_datasets/__init__.py:82-95](). Users can evaluate against local datasets in CSV or JSONL formats by overriding `data.dataset_name` to a local path [docs/guides/eval.md:69-74]().

For details, see [Evaluation Configurations and Benchmarks](#11.2).

**Sources:** [docs/guides/eval.md:106-114](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-110](), [examples/configs/evals/eval.yaml:1-61](), [docs/guides/eval.md:63-88]()

---

### Key Components Mapping

The following diagram bridges the conceptual evaluation steps to the specific classes and files implementing them.

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "Configuration"
        "eval.yaml" --> "EvalConfig (nemo_rl/evals/eval.py)"
        "eval.yaml" --> "GenerationConfig (nemo_rl/models/generation/interfaces.py)"
        "eval.yaml" --> "TokenizerConfig (nemo_rl/models/policy.py)"
    end

    subgraph "Execution"
        "run_eval.py" --> "setup()"
        "setup()" --> "VllmGeneration (nemo_rl/models/generation/vllm.py)"
        "setup()" --> "eval_collate_fn (nemo_rl/data/collate_fn.py)"
        "VllmGeneration" --> "RayVirtualCluster (nemo_rl/distributed/virtual_cluster.py)"
    end

    subgraph "Verification"
        "HFVerifyWorker" --> "nemo_rl/environments/math_environment.py"
        "eval_pass_k" --> "nemo_rl/evals/eval.py"
        "load_eval_dataset" --> "nemo_rl/data/datasets/eval_datasets/__init__.py"
    end

    "EvalConfig" -- "configures" --> "setup()"
    "load_eval_dataset" -- "instantiates" --> "MathDataset"
```
**Sources:** [nemo_rl/evals/eval.py:44-90](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-110](), [nemo_rl/environments/math_environment.py:61-143](), [examples/configs/evals/eval.yaml:1-61]()

---

