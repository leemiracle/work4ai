<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-VL · page 8 Evaluation Framework · fetched 2026-11-26 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/MathVision/README.md](evaluation/MathVision/README.md)
- [evaluation/ODinW-13/README.md](evaluation/ODinW-13/README.md)
- [evaluation/RealWorldQA/README.md](evaluation/RealWorldQA/README.md)
- [evaluation/VideoMME/README.md](evaluation/VideoMME/README.md)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/common_utils.py](evaluation/mmmu/common_utils.py)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)
- [evaluation/mmmu/requirements.txt](evaluation/mmmu/requirements.txt)
- [evaluation/mmmu/run_mmmu.py](evaluation/mmmu/run_mmmu.py)

</details>



The Qwen2.5-VL and Qwen3-VL evaluation framework provides a standardized infrastructure for benchmarking multimodal models across a wide array of tasks, including image understanding, video reasoning, mathematical visual logic, and object detection. The framework is designed for high-throughput evaluation using the **vLLM** inference engine and employs a two-stage pipeline: large-scale batch inference followed by automated metric calculation or GPT-based judging.

### Two-Stage Evaluation Pipeline

The evaluation process is decoupled into two distinct phases to maximize efficiency and reproducibility.

1.  **Inference Phase**: The model processes the dataset using vLLM to generate raw responses. This phase supports both **Instruct** models (standard output) and **Thinking** models (outputs containing `` tags) [evaluation/mmmu/README.md:204-230](). Results are saved in `.jsonl` format, preserving the raw generation (`gen_raw`) and the prompt metadata [evaluation/mmmu/README.md:161-183]().
2.  **Evaluation Phase**: The generated outputs are parsed to extract final answers. For multiple-choice tasks, this often involves a rule-based extractor with a fallback to a GPT-based judge (e.g., `gpt-4o` or `gpt-3.5-turbo`) to resolve complex reasoning strings [evaluation/mmmu/eval_utils.py:158-186]().

#### System Interaction Diagram

This diagram illustrates how the evaluation scripts interact with the vLLM engine and external APIs.

```mermaid
graph TD
    subgraph "Inference Space"
        A["run_*.py (infer mode)"] --> B["vllm.LLM"]
        B --> C["qwen_vl_utils.process_vision_info"]
        C --> D["Model Forward Pass"]
        D --> E["predictions.jsonl"]
    end

    subgraph "Evaluation Space"
        E --> F["run_*.py (eval mode)"]
        F --> G["eval_utils.can_infer_option"]
        G -- "Fallback" --> H["OpenAIWrapper / DashScopeWrapper"]
        H --> I["External Judge API (GPT-4o)"]
        G --> J["Final Metrics (CSV/JSON)"]
        I --> J
    end
```
**Sources:** [evaluation/mmmu/run_mmmu.py:109-181](), [evaluation/mmmu/eval_utils.py:13-102](), [evaluation/mmmu/eval_utils.py:171-186]()

---

### Core Benchmarks

The framework includes dedicated pipelines for several industry-standard benchmarks:

#### Image Understanding
Evaluates the model on general multimodal tasks and real-world scenarios.
*   **MMMU**: Massive Multi-discipline Multimodal Understanding across diverse academic subjects [evaluation/mmmu/README.md:7-12]().
*   **RealWorldQA**: Focuses on spatial reasoning and understanding in real-world physical environments [evaluation/RealWorldQA/README.md:7-12]().

For details, see [Image Understanding Benchmarks](#8.1).

#### Video and Math Reasoning
Benchmarks that test temporal understanding and complex symbolic logic.
*   **VideoMME**: Evaluates video understanding across short, medium, and long durations, supporting subtitle integration [evaluation/VideoMME/README.md:7-13]().
*   **MathVision**: A visual math benchmark requiring LaTeX parsing and symbolic reasoning [evaluation/MathVision/README.md:7-12]().

For details, see [Video and Math Benchmarks](#8.2).

#### Object Detection
*   **ODinW-13**: Evaluates the model's grounding and localization capabilities across 13 diverse detection datasets using COCO-style mAP metrics [evaluation/ODinW-13/README.md:7-12]().

For details, see [Object Detection Benchmark](#8.3).

---

### Implementation Components

The evaluation infrastructure is modularized to ensure consistency across different tasks.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Main Entry** | `run_*.py` | Handles CLI arguments for `infer` or `eval` modes [evaluation/mmmu/run_mmmu.py:109]() |
| **Data Loader** | `dataset_utils.py` | Manages dataset downloading, TSV/JSONL parsing, and image decoding [evaluation/mmmu/dataset_utils.py:10-51]() |
| **Inference Engine** | `vllm.LLM` | Provides high-speed batch inference with tensor parallelism support [evaluation/mmmu/run_mmmu.py:172-180]() |
| **Judge Wrappers** | `OpenAIWrapper` / `DashScopeWrapper` | Standardizes API calls to external models for answer extraction [evaluation/mmmu/eval_utils.py:13-156]() |
| **Vision Prep** | `process_vision_info` | Prepares multimodal tensors for the model backbone [evaluation/mmmu/run_mmmu.py:90-95]() |

#### Code Entity Mapping

This diagram maps the logical evaluation steps to the specific classes and functions in the repository.

```mermaid
sequenceDiagram
    participant CLI as "run_mmmu.py"
    participant DL as "dataset_utils.load_dataset"
    participant VLLM as "vllm.LLM"
    participant PROC as "transformers.AutoProcessor"
    participant UTIL as "qwen_vl_utils.process_vision_info"

    CLI->>DL: Fetch & Parse TSV
    DL-->>CLI: DataFrame
    CLI->>PROC: apply_chat_template
    CLI->>UTIL: Extract Tensors (image/video)
    CLI->>VLLM: generate(SamplingParams)
    VLLM-->>CLI: RequestOutput
```
**Sources:** [evaluation/mmmu/run_mmmu.py:76-107](), [evaluation/mmmu/run_mmmu.py:137-145](), [evaluation/mmmu/dataset_utils.py:10-51]()

---

### Configuration and Environment

Evaluation requires setting up API keys for the judge models if rule-based extraction fails. The framework supports two primary API backends:
*   **DashScope**: Set `CHATGPT_DASHSCOPE_API_KEY` and `DASHSCOPE_API_BASE` [evaluation/mmmu/README.md:52-57]().
*   **OpenAI-Compatible**: Set `MIT_SPIDER_TOKEN` and `MIT_SPIDER_URL` [evaluation/mmmu/README.md:60-61]().

Inference parameters such as `temperature`, `top_p`, and `max_new_tokens` are configurable via CLI to accommodate different model types, such as the increased token requirements for **Thinking** models [evaluation/mmmu/README.md:217-230]().

---

