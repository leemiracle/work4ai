<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Bench · page 7 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backends/ms_swift_backend.py](backends/ms_swift_backend.py)
- [checklists.py](checklists.py)
- [compute_scores.py](compute_scores.py)
- [judge.py](judge.py)
- [metadata/bench_metadata.json](metadata/bench_metadata.json)
- [score_utils.py](score_utils.py)

</details>



This glossary defines technical terms, domain-specific concepts, and codebase entities used within the **Qwen-Image-Bench** evaluation toolkit.

## Domain Concepts

### 1. Hierarchical Scoring Taxonomy
The benchmark evaluates Text-to-Image (T2I) models using a three-level hierarchy. Scores are calculated bottom-up: individual facets are scored, then averaged to form sub-capability scores, which are then averaged for the primary dimension score [README.md:170-180]().

| Level | Name | Description | Count |
| :--- | :--- | :--- | :--- |
| **L1** | **Dimension** | Primary evaluation axes (e.g., Quality, Aesthetics). | 5 |
| **L2** | **Sub-capability** | Groupings of related criteria (e.g., Realism, Composition). | 23 |
| **L3** | **Facet** | Fine-grained specific criteria (e.g., Physical Logic, Color Harmony). | 56 |

### 2. Scoring Scale (0/1/2)
The system uses a discrete mapping for raw model outputs to numerical values for aggregation [score_utils.py:4-4](), [score_utils.py:30-37]():
*   **0 (Fail):** Mapped to **0.0**.
*   **1 (Pass):** Mapped to **60.0**.
*   **2 (Excel):** Mapped to **100.0**.
*   **N/A:** Excluded from mean calculations.

### 3. Q-Judger
The fine-tuned **Qwen3.6-27B** multimodal model used as the "judge" to evaluate generated images based on text prompts and specific checklists [README.md:11-11]().

---

## Code Entities and Implementation

### Core Orchestration

#### `judge.py`
The main entry point for running the Q-Judger on new images. It handles data loading, image preprocessing, and batch inference [judge.py:1-13]().
*   **`load_and_resize_image()`**: Loads images via Pillow and ensures they do not exceed 1024x1024 resolution while maintaining aspect ratio [judge.py:48-56]().
*   **`_run_batch_inference()`**: The central loop that iterates through input rows, associates them with metadata, and calls the inference backend [judge.py:120-198]().
*   **`DIM_OUTPUT_MAP`**: A dictionary mapping L1 dimensions to specific column names used in the output JSONL/CSV (e.g., "Quality" → `quality_judge_output`) [judge.py:39-45]().

#### `compute_scores.py`
A utility script used to reproduce leaderboards or compute aggregate statistics from pre-existing model responses [compute_scores.py:1-7]().
*   **`detect_models()`**: Automatically identifies model names in a dataset by looking for keys starting with `quality_response_` [compute_scores.py:57-69]().
*   **`aggregate_model_scores()`**: Performs the final population-level averaging across all test cases for a specific model [compute_scores.py:105-132]().

### Inference Backend

#### `MsSwiftJudge`
Located in `backends/ms_swift_backend.py`, this class wraps the `ms-swift` library's `TransformersEngine` [backends/ms_swift_backend.py:17-19]().
*   **`RequestConfig`**: Configures deterministic inference parameters: `temperature=0`, `top_k=1`, `seed=42`, and `repetition_penalty=1.05` [backends/ms_swift_backend.py:20-27]().
*   **`enable_thinking`**: Activates the "thinking mode" for Qwen3 models via `template_kwargs` to improve reasoning quality [backends/ms_swift_backend.py:29-34]().

### Data Structures and Utilities

#### `score_utils.py`
The library responsible for parsing raw text into numerical scores and enforcing the hierarchy.
*   **`extract_json_from_response()`**: Uses regex and `json.loads` to find the score block in the model's output, specifically skipping the `<think>` section [score_utils.py:7-27]().
*   **`fix_score_json()`**: A critical function that repairs common model output errors, such as flat JSON structures or L3 facets being placed under the wrong L2 category, using the `CHECKLIST_L3_TO_L2` mapping [score_utils.py:134-159]().
*   **`compute_dimension_score()`**: Aggregates L3 scores into L2 and L1 averages for a single dimension [score_utils.py:45-78]().

#### `checklists.py`
Contains the natural language prompts and hierarchical definitions.
*   **`DIM_TO_CHECKLIST`**: Maps L1 dimension names to the raw string checklists provided to the judge [checklists.py:26-32] (implied by usage in `judge.py`).
*   **`SYSTEM_PROMPT`**: The foundational instruction given to the Q-Judger [checklists.py:27]().

---

## System Flow Diagrams

### Data Flow: Inference to Aggregation
This diagram illustrates how a raw image and prompt are transformed into final scores through code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt"]
        C["L1 Checklist (checklists.py)"]
    end

    subgraph "Code Entity Space (judge.py)"
        LD["load_input_file()"]
        LM["load_bench_metadata()"]
        RI["load_and_resize_image()"]
        RBI["_run_batch_inference()"]
    end

    subgraph "Inference Space (backends/ms_swift_backend.py)"
        MS["MsSwiftJudge.generate_batch()"]
        TE["TransformersEngine (ms-swift)"]
    end

    P --> LD
    LD --> RBI
    LM --> RBI
    RI --> RBI
    C --> RBI
    RBI --> MS
    MS --> TE
    TE --> |"Raw Text Output"| RBI
    RBI --> |"JSON Parsing"| SU["score_utils.fix_score_json()"]
```
**Sources:** [judge.py:48-210](), [backends/ms_swift_backend.py:17-59](), [score_utils.py:134-159]()

### Scoring Logic Hierarchy
This diagram maps the logical scoring levels to the functions responsible for their calculation.

```mermaid
graph BT
    subgraph "Facet Level (L3)"
        L3["Raw JSON Score (0, 1, 2)"]
        MS_FN["map_score()"]
    end

    subgraph "Sub-capability Level (L2)"
        L2["L2 Average"]
        CDS["compute_dimension_score()"]
    end

    subgraph "Dimension Level (L1)"
        L1["L1 Average"]
    end

    subgraph "Overall"
        TS["Total Score"]
        ATS["aggregate_total_score()"]
    end

    L3 --> MS_FN
    MS_FN --> CDS
    CDS --> L2
    L2 --> L1
    L1 --> ATS
    ATS --> TS
```
**Sources:** [score_utils.py:30-37](), [score_utils.py:45-78](), [score_utils.py:162-173]()

---

## File and Metadata Reference

*   **`bench_metadata.json`**: Located in `metadata/`, this file maps each `ID` (1–1000) to its `dims_en`, a semicolon-delimited string of L1/L2/L3 paths required for that specific prompt [metadata/bench_metadata.json:1-8]().
*   **`judge_model_output`**: A column in the output file containing the combined JSON results of all L1 dimensions for a specific row [judge.py:8-12]().
*   **`L3_RENAME`**: A dictionary in `score_utils.py` used to normalize minor naming variations in model outputs (e.g., "Feature Mapping" to "Feature Matching") [score_utils.py:129-131]().

**Sources:** [metadata/bench_metadata.json:1-8](), [judge.py:8-12](), [score_utils.py:129-131]()