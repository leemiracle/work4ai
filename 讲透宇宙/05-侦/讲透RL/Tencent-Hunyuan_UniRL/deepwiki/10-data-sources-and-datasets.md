<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 10 Data Sources and Datasets · fetched 2026-11-13 -->

# Data Sources and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/image_edit/README.md](datasets/image_edit/README.md)
- [datasets/image_edit/test.jsonl](datasets/image_edit/test.jsonl)
- [datasets/image_edit/train.jsonl](datasets/image_edit/train.jsonl)
- [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml](examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml)
- [examples/diffusion/flux2_klein_sglang.yaml](examples/diffusion/flux2_klein_sglang.yaml)
- [unirl/utils/prepare_dapo_math.py](unirl/utils/prepare_dapo_math.py)

</details>



The data layer in UniRL is responsible for ingesting, shuffling, and distributing prompts and metadata to the RL training loop. It supports both pure text (Autoregressive) and multimodal (Diffusion) workloads through a unified JSONL format.

## Data Infrastructure

UniRL utilizes two primary data source classes to manage the flow of training and evaluation samples. These classes handle the conversion of raw JSONL records into internal data structures used by the rollout engines and reward systems.

### RLDataSource and MultimodalRLDataSource

*   **`RLDataSource`**: The base class for managing prompt data. It handles file I/O, shuffling, and the core iteration logic for training epochs.
*   **`MultimodalRLDataSource`**: An extension of the base data source specifically designed to handle complex media types (images, videos). It processes the `media` field in JSONL records, remapping URIs and setting up conditioning roles for multimodal models like HunyuanImage3 or Stable Diffusion 3 [datasets/image_edit/README.md:35-37]().

### Data Flow Diagram

The following diagram illustrates how data moves from the physical JSONL files on disk into the distributed RL pipeline.

**Data Ingestion and Distribution Flow**
```mermaid
graph TD
    subgraph "Storage Layer"
        JSONL["JSONL Files (.jsonl)"]
    end

    subgraph "Data Layer (Driver Process)"
        DS["MultimodalRLDataSource"]
        BUF["Internal Prompt Buffer"]
    end

    subgraph "Code Entities"
        Recipe["Recipe YAML (data_path)"]
        Trainer["BaseTrainer"]
        Engine["RolloutEngine"]
    end

    JSONL -->|"Read"| DS
    Recipe -->|"Configures"| DS
    DS -->|"Shuffle/Batch"| BUF
    BUF -->|"Dispatch"| Trainer
    Trainer -->|"RolloutReq"| Engine
```
Sources: [datasets/image_edit/README.md:35-44](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:21-23]()

## Dataset Formats

UniRL standardizes on a line-delimited JSON (JSONL) format. Each line represents a single sample (prompt + metadata).

### JSONL Schema

A typical record contains the following fields:
1.  **`prompt`**: The text instruction or question [datasets/image_edit/README.md:18]().
2.  **`media`** (Optional): A list of media objects. Each object includes a `modality` (e.g., "image"), a `role` ("condition" for input, "target" for reference), and a `uri` [datasets/image_edit/README.md:19]().
3.  **`metadata`**: A dictionary of auxiliary information, such as ground-truth answers for math problems or source dataset IDs [datasets/image_edit/README.md:20]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `prompt` | String | The input text for the model. |
| `media` | List[Dict] | Multimodal inputs (e.g., source images for editing). |
| `metadata` | Dict | Ground truth, IDs, or pre-computed scores. |

Sources: [datasets/image_edit/README.md:16-29](), [unirl/utils/prepare_dapo_math.py:86-86]()

## Key Datasets and Preparation

### DAPO-Math (LLM Reasoning)
The DAPO-Math dataset is used for training reasoning models like Qwen3-4B-Base using the DRPO algorithm. It consists of 17,000 rule-verifiable competition math problems [unirl/utils/prepare_dapo_math.py:8-9]().

*   **Preparation Script**: `unirl/utils/prepare_dapo_math.py` converts raw HuggingFace datasets (DAPO-Math-17k, AIME 2024, AIME 2025) into the local JSONL format [unirl/utils/prepare_dapo_math.py:1-22]().
*   **Prompt Processing**: The script includes a `BOXED_SUFFIX` to instruct models to output final answers within LaTeX `\boxed{}` tags for consistent reward parsing [unirl/utils/prepare_dapo_math.py:31-31]().
*   **Schema Mapping**: The `_extract_prompt` and `_extract_answer` functions handle various upstream schemas, including the `verl` chat format and plain question/answer columns [unirl/utils/prepare_dapo_math.py:34-60]().

### Image Editing Dataset
This dataset is curated for instruction-guided image editing RL. It contains 19,000 training samples and 1,000 test samples [datasets/image_edit/README.md:48-49]().

*   **Sources**: Derived from OpenGPT-4o-Image and ShareGPT-4o-Image [datasets/image_edit/README.md:7-10]().
*   **Configuration**: Samples specify a source image with `role: "condition"`, which `MultimodalRLDataSource` loads as the starting point for the diffusion model [datasets/image_edit/README.md:25-25]().

### Evaluation Datasets
*   **AIME 2024/2025**: Used for evaluating mathematical reasoning performance. The preparation script combines these into a single `aime_eval.jsonl` [unirl/utils/prepare_dapo_math.py:122-133]().
*   **GenEval2 & PickScore**: Datasets often paired with specific reward models to benchmark visual alignment and prompt adherence.

Sources: [unirl/utils/prepare_dapo_math.py:1-138](), [datasets/image_edit/README.md:1-51]()

## Recipe Integration

Data paths are wired into training recipes (Hydra YAML configs) via the `data_path` and `eval_data_path` variables.

### Configuration Example (Diffusion)
In a diffusion recipe, the `model_config` and `strategy` are often shared between the data source and the rollout engine to ensure consistent preprocessing [examples/diffusion/flux2_klein_sglang.yaml:34-46]().

```yaml
data_source:
  _target_: unirl.data.data_source.MultimodalRLDataSource
  args:
    run:
      data_path: ${oc.env:DATA_PATH}
      eval_data_path: ${oc.env:EVAL_DATA_PATH}
    algorithm:
      prompts_per_rollout: ${batch_size}
```

### Configuration Example (AR/LLM)
For AR models, the trainer uses `adv_normalization_scope: group` which requires the data source to provide enough samples per prompt (defined by `n` in the recipe) to calculate group-relative advantages [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:35-36]().

Sources: [examples/diffusion/flux2_klein_sglang.yaml:34-46](), [examples/ar/qwen3_drpo_4b_base_dapo_sglang.yaml:21-39](), [datasets/image_edit/README.md:32-44]()

---

