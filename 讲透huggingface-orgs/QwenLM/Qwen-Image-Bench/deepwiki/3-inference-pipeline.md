<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Bench · page 3 Inference Pipeline · fetched 2026-11-18 -->

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/ms_swift_backend.py](backends/ms_swift_backend.py)
- [judge.py](judge.py)

</details>



The **Inference Pipeline** is the end-to-end workflow responsible for evaluating generated images against the Qwen-Image-Bench criteria. It orchestrates data loading, multimodal prompt construction, batch model execution via the `ms-swift` backend, and the structured parsing of model responses into hierarchical scores.

The pipeline is designed to handle the benchmark's 1,000 test cases by breaking each image evaluation into multiple parallel tasks—one for each of the five Level-1 (L1) dimensions relevant to that specific image.

### Workflow Overview

The following diagram illustrates the transition from raw input data to structured evaluation artifacts, mapping system processes to their respective code entities.

**System Workflow and Entity Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        A["input_df (CSV/JSONL)"]
        B["metadata_df (bench_metadata.json)"]
    end

    subgraph "Orchestration (judge.py)"
        C["load_input_file()"] --> D["_run_batch_inference()"]
        B --> E["load_bench_metadata()"]
        E --> D
        D --> F["load_and_resize_image()"]
        D --> G["USER_PROMPT_TEMPLATE"]
    end

    subgraph "Backend (backends/ms_swift_backend.py)"
        H["MsSwiftJudge"]
        I["TransformersEngine"]
        J["generate_batch()"]
    end

    subgraph "Output Space"
        K["_build_row_result()"]
        L["save_bench_scores()"]
        M["judged.jsonl"]
        N["bench_scores.xlsx"]
    end

    A --> C
    D -- "Task List" --> H
    H --> I
    I --> J
    J -- "Raw Text" --> D
    D --> K
    K --> M
    K --> L
    L --> N
```
**Sources:** [judge.py:59-110](), [judge.py:120-198](), [backends/ms_swift_backend.py:17-59]()

---

### Core Components

#### 1. Inference Orchestration (`judge.py`)
The `judge.py` script serves as the primary entry point. It manages the lifecycle of an evaluation run, including:
*   **Metadata Association:** Mapping every input `ID` to its required evaluation dimensions (`dims_en`) defined in the benchmark metadata [judge.py:132-137]().
*   **Task Generation:** Constructing specific multimodal prompts for each L1 dimension (e.g., Quality, Aesthetics) using the `DIM_TO_CHECKLIST` definitions [judge.py:147-161]().
*   **Image Preprocessing:** Resizing images to a maximum of 1024x1024 while maintaining aspect ratio to ensure compatibility with the Q-Judger model [judge.py:48-56]().
*   **Result Assembly:** Collecting raw text responses and invoking `score_utils.py` to parse them into structured JSON scores [judge.py:176-184]().

For detailed CLI arguments and internal logic, see **[judge.py — Inference Orchestration](#3.1)**.

#### 2. Model Backend (`ms-swift`)
The pipeline utilizes the `ms-swift` library's `PtEngine` for high-performance batch inference. The `MsSwiftJudge` class wraps the engine and enforces the specific generation parameters required for reproducibility:
*   **Thinking Mode:** Activation of Qwen3 "thinking" capabilities via `enable_thinking: True` in the template metadata [backends/ms_swift_backend.py:29-36]().
*   **Deterministic Sampling:** Hardcoded `temperature=0`, `top_k=1`, and `seed=42` to ensure consistent scoring [backends/ms_swift_backend.py:20-27]().

For details on engine initialization and request configuration, see **[ms-swift Backend](#3.2)**.

---

### Data Transformation Flow

The pipeline transforms data through several stages, moving from natural language prompts to code-ready data structures.

**Data Transformation Diagram**
```mermaid
sequenceDiagram
    participant Data as "input_df (Row)"
    participant Meta as "bench_metadata.json"
    participant Prompt as "checklists.py"
    participant Model as "Q-Judger (MsSwiftJudge)"
    participant Parser as "score_utils.py"

    Data->>Meta: Lookup ID
    Meta-->>Data: Return dims_en (e.g., 'Quality;Aesthetics')
    Data->>Prompt: Format USER_PROMPT_TEMPLATE
    Prompt-->>Model: Multimodal Input (Image + Prompt)
    Model-->>Parser: Raw Text (with <thought> tags)
    Parser-->>Parser: extract_json_from_response()
    Parser-->>Parser: fix_score_json()
    Parser-->>Data: _build_row_result()
```
**Sources:** [judge.py:127-161](), [judge.py:176-184](), [score_utils.py:31-36]()

### Execution Logic

| Stage | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Input Loading** | Reads CSV/JSONL; loads `bench_metadata.json` for dimension mapping. | `load_input_file` [judge.py:59-80]() |
| **Prompt Construction** | Combines `SYSTEM_PROMPT` with L1-specific checklists. | `_run_batch_inference` [judge.py:147-160]() |
| **Batch Inference** | Executes model via `engine.infer` in `max_batch_size` chunks. | `generate_batch` [backends/ms_swift_backend.py:38-59]() |
| **Score Parsing** | Strips thinking tags and repairs malformed JSON strings. | `_parse_output_to_scores` [judge.py:112-118]() |
| **Aggregation** | Calculates L2 and L1 averages for the final report. | `save_bench_scores` [judge.py:246-270]() |

**Sources:** [judge.py:1-270](), [backends/ms_swift_backend.py:1-60]()

---

