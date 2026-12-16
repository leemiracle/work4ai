# Page: Qwen-Image-Bench Overview

# Qwen-Image-Bench Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/show_case.png](assets/show_case.png)

</details>



The **Qwen-Image-Bench** is a comprehensive evaluation toolkit and benchmark designed for Text-to-Image (T2I) generation models [README.md:11-11](). It provides a robust framework for assessing generated images across a hierarchical taxonomy of visual and semantic dimensions, powered by the **Q-Judger** model—a fine-tuned Qwen3.6-27B multimodal large language model (MLLM) [README.md:11-11]().

The toolkit allows researchers to either evaluate their own models by running the judge inference pipeline or compute standardized scores from pre-existing response datasets to reproduce leaderboards [README.md:17-21]().

### High-Level Workflow

The system operates by taking a prompt and a corresponding generated image, then querying the Q-Judger with specific evaluation rubrics (checklists). The judge returns structured feedback that is then parsed and aggregated into a final scoring report.

```mermaid
graph TD
    subgraph "Input Space"
        A["Input Data (ID, Prompt, Image)"]
        B["bench_metadata.json"]
    end

    subgraph "Code Entity Space (Inference)"
        C["judge.py"]
        D["MsSwiftJudge (backends/ms_swift_backend.py)"]
        E["checklists.py (Prompts & Rubrics)"]
    end

    subgraph "Code Entity Space (Scoring)"
        F["score_utils.py"]
        G["compute_scores.py"]
    end

    subgraph "Output Space"
        H["JSONL/CSV (Raw Outputs)"]
        I["bench_scores.xlsx (Aggregated)"]
    end

    A --> C
    B --> C
    C --> D
    E --> D
    D --> H
    H --> F
    F --> I
    G --> F
    H -.-> G
```
**Sources:** [README.md:151-165](), [judge.py:1-20](), [score_utils.py:1-15]()

---

### Key Features

*   **Multi-dimensional Evaluation**: Assesses images across 5 primary (L1) dimensions, 23 sub-capabilities (L2), and 56 fine-grained facets (L3) [README.md:170-179]().
*   **Hierarchical Scoring**: Uses a 0/1/2/N/A scale (Mapping to 0, 60, 100 points) to provide granular quality insights [README.md:180-180]().
*   **Reproducible Inference**: Employs fixed parameters (Seed 42, Temperature 0) via the `ms-swift` backend to ensure consistent results [README.md:135-149]().
*   **Flexible Data Sources**: Supports local image evaluation or score computation from HuggingFace-hosted benchmark results [README.md:108-117]().

---

### The Q-Judger Model

The core of the toolkit is the **Q-Judger**, a Qwen3.6-27B model specifically optimized for image assessment [README.md:11-11](). It utilizes a "thinking mode" to perform chain-of-thought reasoning before outputting final scores, which improves the reliability of the evaluation [README.md:147-147]().

---

### System Architecture

The following diagram maps the logical evaluation process to the specific classes and functions within the codebase.

```mermaid
classDiagram
    class Orchestrator {
        <<file: judge.py>>
        load_input_file()
        load_bench_metadata()
        _run_batch_inference()
    }
    class Backend {
        <<file: backends/ms_swift_backend.py>>
        MsSwiftJudge
        TransformersEngine
        generate_batch()
    }
    class Evaluator {
        <<file: checklists.py>>
        SYSTEM_PROMPT
        DIM_TO_CHECKLIST
        parse_dims_by_level1()
    }
    class Processor {
        <<file: score_utils.py>>
        extract_json_from_response()
        map_score()
        compute_dimension_score()
    }

    Orchestrator --> Backend : "calls"
    Orchestrator --> Evaluator : "fetches rubrics"
    Backend --> Processor : "raw text"
    Processor --> Orchestrator : "structured scores"
```
**Sources:** [judge.py:155-160](), [backends/ms_swift_backend.py:1-50](), [score_utils.py:1-30](), [checklists.py:1-20]()

---

### Evaluation Framework Overview

The benchmark evaluates models across five primary L1 dimensions:
1.  **Quality**: Technical execution, resolution, and detail [README.md:174-174]().
2.  **Aesthetics**: Composition, lighting, and style control [README.md:175-175]().
3.  **Alignment**: How well the image matches attributes and relations in the prompt [README.md:176-176]().
4.  **Real-world Fidelity**: Safety, fairness, and world knowledge [README.md:177-177]().
5.  **Creative Generation**: Imagination, text rendering, and visual storytelling [README.md:178-178]().

For a deep dive into the specific rubrics and metadata, see **[Evaluation Dimensions and Checklists](#2.1)** and **[Benchmark Metadata](#2.2)**.

---

### Core Components

*   **[Getting Started](#1.1)**: Step-by-step guide to setting up the environment (Python 3.11, PyTorch, `ms-swift`) and running your first evaluation [README.md:23-39]().
*   **[Project Structure](#1.2)**: A detailed walkthrough of the repository layout, including the roles of `judge.py`, `compute_scores.py`, and the `backends/` directory [README.md:151-165]().
*   **Inference Pipeline**: Detailed documentation on how `judge.py` orchestrates batch inference and how the `ms-swift` backend manages the model lifecycle.
*   **Scoring System**: Explanation of `score_utils.py` and how raw model outputs are parsed, corrected, and aggregated into final Excel/JSON reports [README.md:105-106]().

**Sources:** [README.md:151-165](), [judge.py:1-20](), [score_utils.py:1-15]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



The **Qwen-Image-Bench** toolkit provides a standardized pipeline for evaluating Text-to-Image (T2I) generation models using the **Q-Judger** (Qwen3.6-27B) model. This guide details the environment setup, input requirements, and the execution of the evaluation pipeline.

Sources: [README.md:1-11](), [README.md:153-165]()

## 1. Environment Setup

The toolkit requires Python 3.11 and a CUDA-enabled environment to run the 27B parameter judge model.

### 1.1. Virtual Environment and Dependencies
It is recommended to use `uv` for fast dependency management, though `pip` is also supported.

```bash
# Create and activate a virtual environment
uv venv myenv --python 3.11
source myenv/bin/activate

# Install PyTorch (ensure version matches your CUDA toolkit)
# Refer to https://pytorch.org/get-started/locally/
# Example for CUDA 12.1:
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# Install project dependencies
uv pip install -r requirements.txt
```

The `requirements.txt` file includes essential libraries for multimodal inference and data processing:
*   `ms-swift`: The primary inference engine backend.
*   `transformers` & `qwen-vl-utils`: For model loading and Qwen-VL specific image preprocessing.
*   `pandas` & `openpyxl`: For handling input data and generating Excel reports.
*   `Pillow`: For image loading and resizing operations.

Sources: [README.md:53-72](), [requirements.txt:1-14]()

## 2. Input Data Format

To evaluate a model, you must provide an input file in `.jsonl`, `.csv`, or `.json` format. Each row must contain the following fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `ID` | int | Prompt identifier (1–1000). Must correspond to the `ID` in `metadata/bench_metadata.json`. |
| `prompt` | str | The exact text prompt used to generate the image. |
| `image_path` | str | Local filesystem path to the generated image. |

The `ID` is critical as it allows `judge.py` to look up the specific evaluation dimensions (L1/L2/L3) assigned to that prompt in the benchmark metadata.

Sources: [README.md:41-48](), [judge.py:44-53]()

## 3. Running Your First Evaluation

Evaluation is orchestrated by `judge.py`, which manages data loading, batch inference via the `MsSwiftJudge` backend, and score aggregation.

### 3.1. Execution Command
```bash
python judge.py \
  --input your_generated_images.jsonl \
  --model Qwen/Qwen-Image-Bench \
  --max-batch-size 24
```

### 3.2. Technical Data Flow
The following diagram illustrates how `judge.py` transforms raw images and prompts into structured scores by interacting with the metadata and the inference backend.

**Evaluation Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Input File (.jsonl/.csv)"] --> B["judge.py: load_input_file()"]
        C["metadata/bench_metadata.json"] --> D["judge.py: load_bench_metadata()"]
    end

    subgraph "Inference Preparation"
        B & D --> E["judge.py: generate_tasks()"]
        E --> F["Task: (Prompt, Image, L1 Dimension)"]
    end

    subgraph "Execution (backends/ms_swift_backend.py)"
        F --> G["MsSwiftJudge: generate_batch()"]
        G --> H["Q-Judger (Qwen3.6-27B)"]
        H --> I["Raw Model Response (with Thinking Tags)"]
    end

    subgraph "Scoring (score_utils.py)"
        I --> J["extract_json_from_response()"]
        J --> K["map_score() & compute_dimension_score()"]
        K --> L["Aggregated Scores (L1, L2, Total)"]
    end

    L --> M["Output Artifacts (.jsonl, .xlsx, .json)"]
```
Sources: [judge.py:301-344](), [backends/ms_swift_backend.py:38-65](), [score_utils.py:102-125]()

## 4. Understanding Output Artifacts

Upon completion, `judge.py` generates three files in the same directory as the input file:

1.  **Raw Results (`<input>_judged.jsonl`)**: Contains the original data plus:
    *   `judge_model_output`: A JSON string containing the parsed scores for all dimensions.
    *   `<dim>_judge_output`: The raw text response from the model for each Level-1 dimension.
2.  **Aggregated Scores (`<input>_bench_scores.json`)**: A machine-readable summary of `level1`, `level2`, and `total` scores.
3.  **Excel Report (`<input>_bench_scores.xlsx`)**: A multi-sheet workbook:
    *   **Level-1 Summary**: Overview of the five main dimensions.
    *   **Dimension Sheets**: Detailed L2 sub-capability breakdowns for each L1 category.

### 4.1. Code Entity Relationship
This diagram maps the natural language concepts of "Scoring" and "Inference" to the specific classes and functions in the codebase.

**System Architecture and Code Entities**
```mermaid
classDiagram
    class JudgeOrchestrator {
        <<file: judge.py>>
        +load_input_file()
        +run_inference()
        +save_bench_scores()
    }
    class InferenceBackend {
        <<file: backends/ms_swift_backend.py>>
        +MsSwiftJudge
        +TransformersEngine
        +generate_batch()
    }
    class ScoringLogic {
        <<file: score_utils.py>>
        +extract_json_from_response()
        +fix_score_json()
        +compute_dimension_score()
    }
    class EvaluationCriteria {
        <<file: checklists.py>>
        +SYSTEM_PROMPT
        +DIM_TO_CHECKLIST
    }

    JudgeOrchestrator --> InferenceBackend : "Uses for batching"
    JudgeOrchestrator --> ScoringLogic : "Parses outputs"
    InferenceBackend --> EvaluationCriteria : "Formats prompts"
```
Sources: [judge.py:1-40](), [backends/ms_swift_backend.py:10-25](), [score_utils.py:1-20](), [checklists.py:1-30]()

## 5. Inference Reproducibility
The system enforces strict inference parameters to ensure scores are reproducible across different hardware environments.

| Parameter | Value | Role |
| :--- | :--- | :--- |
| `temperature` | 0 | Ensures deterministic output. |
| `top_k` | 1 | Selects only the most likely token. |
| `repetition_penalty` | 1.05 | Prevents model loops in long justifications. |
| `enable_thinking` | True | Activates the reasoning phase for the Q-Judger model. |

Sources: [README.md:135-150](), [backends/ms_swift_backend.py:53-62]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backends/__init__.py](backends/__init__.py)
- [metadata/bench_metadata.json](metadata/bench_metadata.json)

</details>



The Qwen-Image-Bench repository is organized to facilitate both the generation of new evaluations using the Q-Judger model and the analysis of existing benchmark results. The system follows a modular design where inference logic, scoring heuristics, and evaluation criteria are decoupled.

## Repository Overview

The following diagram illustrates the high-level relationship between the core scripts and the supporting modules.

### System Component Relationships
```mermaid
graph TD
    subgraph "Execution Entry Points"
        J["judge.py"]
        C["compute_scores.py"]
    end

    subgraph "Core Logic"
        S["score_utils.py"]
        CL["checklists.py"]
    end

    subgraph "Infrastructure"
        B["backends/ms_swift_backend.py"]
        M["metadata/bench_metadata.json"]
    end

    J --> B
    J --> CL
    J --> S
    J --> M
    C --> S
    S --> CL
```
Sources: [README.md:153-165](), [judge.py:1-20](), [compute_scores.py:1-15]()

---

## Core Executables

### judge.py
The primary orchestration script for evaluating new T2I model outputs. It manages the end-to-end pipeline from loading raw images to saving aggregated Excel reports.
- **Inference Orchestration**: Uses `MsSwiftJudge` to run batch inference [judge.py:202-218]().
- **Prompt Construction**: Combines `checklists.py` templates with prompt-specific metadata [judge.py:157-195]().
- **Data Handling**: Supports CSV, JSON, and JSONL formats [judge.py:115-131]().
- **Output Generation**: Produces three distinct files: a detailed JSONL/CSV with raw judge text, an aggregated JSON, and a multi-sheet Excel workbook [judge.py:246-261]().

### compute_scores.py
A utility for processing pre-generated responses, specifically used to reproduce the leaderboard from the released benchmark dataset [README.md:108-119]().
- **Model Discovery**: Automatically detects model names from column prefixes in the input data [compute_scores.py:121-135]().
- **Batch Processing**: Iterates through all 1000 benchmark IDs and calculates scores across all detected models [compute_scores.py:145-168]().
- **Reporting**: Prints an ASCII table of results and exports detailed findings to `scores_result.xlsx` [compute_scores.py:214-223]().

Sources: [judge.py:1-261](), [compute_scores.py:1-223]()

---

## Supporting Modules

### score_utils.py
The central library for score extraction and hierarchical aggregation. It acts as the bridge between raw model text and numerical metrics.
- **`extract_json_from_response`**: Extracts JSON blocks from the model's output, handling "thinking" tags and markdown formatting [score_utils.py:101-124]().
- **`map_score`**: Implements the 0/1/2 to 0/60/100 mapping logic [score_utils.py:142-152]().
- **`fix_score_json`**: A heuristic-based correction function that repairs common JSON structure errors made by the LLM, such as misplacing L3 facets under the wrong L2 category [score_utils.py:155-195]().
- **`compute_dimension_score`**: Aggregates scores bottom-up (L3 → L2 → L1) [score_utils.py:227-253]().

### checklists.py
Defines the qualitative criteria for the evaluation framework.
- **Templates**: Contains the `SYSTEM_PROMPT` and `USER_PROMPT_TEMPLATE` used to instruct the Q-Judger [checklists.py:1-36]().
- **Taxonomy**: Defines the `DIM_TO_CHECKLIST` dictionary, which maps every L1/L2/L3 dimension to its specific evaluation criteria [checklists.py:44-631]().

Sources: [score_utils.py:1-268](), [checklists.py:1-631]()

---

## Data and Assets

### metadata/
- **`bench_metadata.json`**: Contains the mapping of prompt `ID` to the specific evaluation dimensions (`dims_en`) that should be assessed for that prompt [metadata/bench_metadata.json:1-53](). This ensures that the judge model only evaluates relevant facets (e.g., not checking "Text Rendering" for a prompt without text).

### backends/
- **`ms_swift_backend.py`**: Wraps the `ms-swift` library's `PtEngine` or `TransformersEngine` [backends/ms_swift_backend.py:14-38](). It configures the fixed inference parameters (seed, temperature, repetition penalty) required for reproducible results [backends/ms_swift_backend.py:45-56]().

### assets/
- Contains static images and figures used in the documentation and README [README.md:14]().

Sources: [metadata/bench_metadata.json:1-53](), [backends/ms_swift_backend.py:1-85](), [README.md:164-165]()

---

## Data Flow Architecture

The following diagram maps the flow of data through specific code entities during an evaluation run.

### Evaluation Data Flow
```mermaid
graph LR
    subgraph "Input Layer"
        IData[("Input File\n(CSV/JSONL)")]
        Meta[("bench_metadata.json")]
    end

    subgraph "Processing Layer (judge.py)"
        Load["load_bench_metadata()"]
        Task["_build_row_result()"]
        Inf["MsSwiftJudge.generate_batch()"]
    end

    subgraph "Scoring Layer (score_utils.py)"
        Ext["extract_json_from_response()"]
        Fix["fix_score_json()"]
        Agg["compute_dimension_score()"]
    end

    IData --> Task
    Meta --> Load
    Load --> Task
    Task --> Inf
    Inf --> Ext
    Ext --> Fix
    Fix --> Agg
    Agg --> Final[("Excel/JSON Reports")]
```

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| Metadata Loader | `load_bench_metadata` | Parses `bench_metadata.json` into a lookup dict [judge.py:57-65](). |
| Inference Engine | `MsSwiftJudge` | Manages VRAM and batch generation via `ms-swift` [backends/ms_swift_backend.py:14-16](). |
| Prompt Logic | `parse_dims_by_level1` | Groups L3 facets by their L1 parent for the judge [checklists.py:634-645](). |
| Score Repair | `fix_score_json` | Uses `CHECKLIST_L3_TO_L2` to re-align misclassified scores [score_utils.py:155-160](). |

Sources: [judge.py:57-65](), [backends/ms_swift_backend.py:14-16](), [checklists.py:634-645](), [score_utils.py:155-160]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [checklists.py](checklists.py)
- [metadata/bench_metadata.json](metadata/bench_metadata.json)

</details>



The Qwen-Image-Bench evaluation framework is designed to provide a comprehensive, structured, and reproducible assessment of Text-to-Image (T2I) generation models [README.md:11-11](). Moving beyond simple aesthetic scoring, it employs a **three-level hierarchical scoring taxonomy** that decomposes image quality into 56 specific criteria [README.md:170-170]().

This framework is operationalized through the **Q-Judger** (a fine-tuned Qwen3-27B model), which analyzes images against detailed checklists to produce granular scores [README.md:11-11]().

## Hierarchical Taxonomy (L1 → L2 → L3)

The evaluation is structured into three levels of increasing granularity. This hierarchy allows the system to provide both high-level summaries and deep-dive diagnostic data.

1.  **Level 1 (L1) - Dimensions**: Five primary pillars of image generation performance (e.g., Quality, Alignment).
2.  **Level 2 (L2) - Sub-capabilities**: 23 specific technical capabilities within the L1 dimensions (e.g., Realism under Quality).
3.  **Level 3 (L3) - Facets**: 56 fine-grained criteria that the judge evaluates directly (e.g., Physical Logic under Realism) [README.md:170-180]().

### The Five L1 Dimensions

| L1 Dimension | Focus Area |
| :--- | :--- |
| **Quality** | Technical execution: realism, detail, and resolution [checklists.py:3-11](). |
| **Aesthetics** | Artistic value: composition, color, lighting, and style [checklists.py:14-25](). |
| **Alignment** | Prompt following: attributes, actions, layout, and scene accuracy [checklists.py:27-47](). |
| **Real-world Fidelity** | Grounding: fairness, safety, and world knowledge [checklists.py:49-59](). |
| **Creative Generation** | Advanced tasks: imagination, text rendering, and design [checklists.py:62-81](). |

For a full list of all 56 facets and their definitions, see [Evaluation Dimensions and Checklists](#2.1).

## Scoring Scale and Aggregation

The framework uses a discrete 3-point scale for each L3 facet, which is then mapped to a 0-100 range for numerical aggregation [README.md:180-180]().

### Scoring Scale
The `SCORE_MAP` constant in the codebase defines the conversion from qualitative ratings to quantitative scores [score_utils.py:12-17]():
*   **0 (Fail)** → **0**: The image fails to meet the basic requirement of the facet.
*   **1 (Pass)** → **60**: The image meets the requirement adequately.
*   **2 (Excel)** → **100**: The image exceeds expectations or shows exceptional quality.
*   **N/A**: The facet is not applicable to the specific image/prompt and is excluded from averaging.

### Bottom-Up Aggregation
Scores are aggregated by taking the mean of non-null values at each level [score_utils.py:115-127]():
1.  **L2 Score**: Average of associated L3 facet scores.
2.  **L1 Score**: Average of associated L2 sub-capability scores.
3.  **Overall Score**: Average of the five L1 dimension scores.

## Framework Data Flow

The following diagram illustrates how the hierarchical taxonomy is represented in the code and how metadata drives the evaluation of specific dimensions.

**Taxonomy and Metadata Relationship**
```mermaid
graph TD
    subgraph "Code Entities (checklists.py)"
        L1["L1 Dimension (e.g., QUALITY_CHECKLIST)"]
        L2["L2 Sub-capability (e.g., ## Realism)"]
        L3["L3 Facet (e.g., - Physical Logic)"]
    end

    subgraph "Metadata (bench_metadata.json)"
        ID["Prompt ID"]
        DIM_PATH["dims_en: 'L1 / L2 / L3'"]
    end

    ID -->|lookup| DIM_PATH
    DIM_PATH -->|targets| L3
    L1 -->|contains| L2
    L2 -->|contains| L3
    
    subgraph "Aggregation (score_utils.py)"
        calc["compute_dimension_score()"]
    end
    
    L3 -->|map_score| calc
```
Sources: [checklists.py:3-11](), [metadata/bench_metadata.json:1-10](), [score_utils.py:115-127]()

## Dimension Selection via Metadata

Every prompt in the benchmark (1,000 cases total) is mapped to a specific subset of dimensions in `metadata/bench_metadata.json` [README.md:45-45](). Instead of evaluating every image against all 56 facets, the `judge.py` script uses this metadata to select only the relevant dimensions for a given prompt [README.md:93-94]().

*   **Format**: Dimensions are stored as semicolon-delimited paths: `L1 / L2 / L3` [metadata/bench_metadata.json:4-4]().
*   **Execution**: The system groups these paths by L1 dimension to construct batch inference requests [judge.py:195-200]().

For details on the metadata structure and the 1,000 test cases, see [Benchmark Metadata](#2.2).

## System Orchestration

The evaluation is orchestrated by `judge.py`, which bridges the checklists and the inference backend.

**Evaluation Orchestration Flow**
```mermaid
graph LR
    Input["Input (ID, Prompt, Image)"] --> Judge["judge.py"]
    Meta["bench_metadata.json"] --> Judge
    Check["checklists.py"] --> Judge
    
    subgraph "Inference Engine"
        Judge --> Backend["backends/ms_swift_backend.py"]
        Backend --> QJudger["Q-Judger (Qwen3-27B)"]
    end
    
    QJudger --> Output["JSON Response"]
    Output --> Utils["score_utils.py"]
    Utils --> Final["bench_scores.xlsx"]
```
Sources: [judge.py:155-155](), [score_utils.py:1-10](), [backends/ms_swift_backend.py:1-10]()

---
**Child Pages:**
*   [Evaluation Dimensions and Checklists](#2.1) — Detailed L1/L2/L3 definitions and system prompts.
*   [Benchmark Metadata](#2.2) — Organization of the 1,000 test cases and dimension mapping.

---

# Page: Evaluation Dimensions and Checklists

# Evaluation Dimensions and Checklists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [checklists.py](checklists.py)

</details>



This page provides a technical deep dive into the hierarchical evaluation framework used by Qwen-Image-Bench. The system utilizes a three-level taxonomy (L1 → L2 → L3) to assess Text-to-Image (T2I) generation models across 56 fine-grained facets. All logic for defining these dimensions and the prompts used by the **Q-Judger** model is encapsulated in `checklists.py`.

### Hierarchical Taxonomy Overview

The evaluation framework is structured to provide both high-level summaries and granular diagnostic data.

1.  **Level 1 (L1) - Dimensions**: Five broad categories of image generation quality: Quality, Aesthetics, Alignment, Real-world Fidelity, and Creative Generation [README.md:10-11]().
2.  **Level 2 (L2) - Sub-capabilities**: 23 specific capabilities distributed across L1 dimensions (e.g., "Realism" under "Quality") [README.md:172-179]().
3.  **Level 3 (L3) - Facets**: 56 fine-grained criteria that the judge model evaluates directly. Each facet is represented as a specific question or checklist item in the judge prompt [checklists.py:3-81]().

Sources: [README.md:10-11](), [README.md:172-179](), [checklists.py:3-81]()

---

### The Checklist Constants

The file `checklists.py` defines five major string constants, each corresponding to an L1 dimension. These constants contain the L2 sub-headings (prefixed with `##`) and L3 criteria (prefixed with `-`).

| Constant | L1 Dimension | Key L2 Sub-capabilities |
| :--- | :--- | :--- |
| `QUALITY_CHECKLIST` | Quality | Realism, Detail, Resolution |
| `AESTHETICS_CHECKLIST` | Aesthetics | Composition, Color Harmony, Lighting, Anatomical Portraiture |
| `ALIGNMENT_CHECKLIST` | Alignment | Attributes, Actions, Layout, Relations, Scene |
| `REAL_WORLD_FIDELITY_CHECKLIST` | Real-world Fidelity | Fairness, Safety & Compliance, World Knowledge |
| `CREATIVE_GENERATION_CHECKLIST` | Creative Generation | Imagination, Feature Matching, Text Rendering, Design |

#### Example: Quality Checklist Structure
The `QUALITY_CHECKLIST` demonstrates the L2/L3 relationship:
- **L2**: `## Realism` [checklists.py:3]()
    - **L3**: `Physical Logic` [checklists.py:4]()
    - **L3**: `Material Texture` [checklists.py:5]()
- **L2**: `## Detail` [checklists.py:6]()
    - **L3**: `Noise` [checklists.py:7]()

Sources: [checklists.py:3-11](), [checklists.py:14-25](), [checklists.py:27-47](), [checklists.py:49-59](), [checklists.py:62-81]()

---

### Judge Prompt Construction

The judge model (Q-Judger) does not receive the entire 56-facet checklist at once. Instead, `judge.py` iterates through the L1 dimensions required for a specific prompt and constructs a specialized request for each.

#### SYSTEM_PROMPT
The `SYSTEM_PROMPT` defines the scoring scale and the expected JSON output format for the model. It instructs the model to provide a "thought" process followed by a structured JSON object [checklists.py:84-106]().

**Scoring Scale:**
- `0`: Fail (mapped to 0 points) [score_utils.py:11]()
- `1`: Pass (mapped to 60 points) [score_utils.py:12]()
- `2`: Excel (mapped to 100 points) [score_utils.py:13]()
- `N/A`: Not Applicable (excluded from mean calculation) [score_utils.py:14]()

#### USER_PROMPT_TEMPLATE
The `USER_PROMPT_TEMPLATE` is a f-string that combines the user's original generation prompt with the specific L1 checklist [checklists.py:109-115]().

#### Data Flow: Natural Language to Code Entity

The following diagram illustrates how natural language dimensions are mapped to internal code constants and prompt variables.

**Dimension to Prompt Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["L1: Quality"]
        L2["L2: Realism"]
        L3["L3: Physical Logic"]
    end

    subgraph "Code Entity Space (checklists.py)"
        QC["QUALITY_CHECKLIST (str)"]
        SP["SYSTEM_PROMPT (str)"]
        UPT["USER_PROMPT_TEMPLATE (str)"]
        DTC["DIM_TO_CHECKLIST (dict)"]
    end

    L1 --> DTC
    DTC --> QC
    QC --> UPT
    L3 -- "Contained in" --> QC
    SP -- "Instructions" --> UPT
    UPT -- "Injected into" --> MS["ms_swift_backend.py"]
```
Sources: [checklists.py:84-115](), [checklists.py:118-124](), [score_utils.py:10-15]()

---

### Core Functions and Mappings

#### `DIM_TO_CHECKLIST`
A dictionary mapping L1 dimension names (as found in `bench_metadata.json`) to the string constants defined in `checklists.py` [checklists.py:118-124]().

#### `parse_dims_by_level1()`
This utility function takes the semicolon-delimited dimension paths from the metadata (e.g., `Quality/Realism/Physical Logic;Quality/Detail/Noise`) and groups them by their L1 parent.

**Functionality:**
1.  Splits the full path string by `;`.
2.  Extracts the first segment (L1).
3.  Returns a dictionary where keys are L1 dimensions and values are lists of full L3 paths [checklists.py:127-135]().

#### Hierarchy Visualization: L1 to L3 Entities

This diagram shows how the hierarchical paths are parsed and stored within the `judge.py` execution flow.

**Metadata Parsing Logic**
```mermaid
graph LR
    subgraph "Input Metadata"
        Meta["bench_metadata.json"]
    end

    subgraph "Logic (checklists.py)"
        Parse["parse_dims_by_level1()"]
    end

    subgraph "Data Structure"
        Dict["defaultdict(list)"]
        Key["Key: 'Quality'"]
        Val["Value: ['Quality/Realism/Physical Logic', ...]"]
    end

    Meta -- "dims_en string" --> Parse
    Parse --> Dict
    Dict --> Key
    Dict --> Val
```
Sources: [checklists.py:127-135](), [metadata/bench_metadata.json:2-10]()

---

### Detailed L3 Criteria Definitions

The following table summarizes the L3 criteria for the **Alignment** dimension, illustrating the level of detail expected from the judge model.

| L2 Sub-capability | L3 Facet | Description |
| :--- | :--- | :--- |
| **Attributes** | Quantity | Matches number of objects specified [checklists.py:28]() |
| | Color | Matches color specifications [checklists.py:31]() |
| **Actions** | Contact Interaction | Natural physical contact between subjects [checklists.py:35]() |
| **Layout** | 2D Space | Consistent relative positions (left/right, etc.) [checklists.py:39]() |
| **Relations** | Containment | Correct enclosure relationships [checklists.py:44]() |
| **Scene** | Real-world Scene | Matches location (office, forest, etc.) [checklists.py:46]() |

Sources: [checklists.py:27-47]()

---

# Page: Benchmark Metadata

# Benchmark Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [judge.py](judge.py)
- [metadata/bench_metadata.json](metadata/bench_metadata.json)

</details>



The `metadata/bench_metadata.json` file serves as the ground-truth mapping for the Qwen-Image-Bench evaluation. It defines which specific hierarchical dimensions are applicable to each of the 1,000 test cases in the benchmark, ensuring that models are only judged on criteria relevant to the provided prompt and image.

## Metadata Structure

The metadata is stored as a JSON array of objects. Each object links a unique numeric `ID` to a semicolon-delimited string of dimension paths.

### Field Definitions
*   **`ID`**: An integer identifying the specific test case (1–1000). This ID corresponds to the `ID` field in the user's input data file [metadata/bench_metadata.json:3-4]().
*   **`dims_en`**: A semicolon-delimited string containing "dimension paths" in English. Each path follows a three-level hierarchy: `Level 1 / Level 2 / Level 3` [metadata/bench_metadata.json:4]().

### Example Entry
```json
{
  "ID": 1,
  "dims_en": "Quality / Realism / Physical Logic; Quality / Detail / Edge Clarity; Alignment / Actions / Contact Interaction"
}
```
In this example, the model evaluation for ID 1 will trigger three separate scoring checklists: two under the "Quality" L1 dimension and one under "Alignment" [metadata/bench_metadata.json:3-5]().

## Data Flow: Metadata to Evaluation

The `judge.py` script orchestrates the evaluation by joining the user's input images with this metadata. The metadata dictates the number of inference tasks generated per image.

### Metadata Loading Logic
The system attempts to locate metadata in the following order of priority:
1.  **Local Argument**: Via `--local-metadata` [judge.py:85-86]().
2.  **HuggingFace Hub**: Via `--hf-bench-repo` (downloads `qwen_image_bench_hf_v0518.jsonl`) [judge.py:88-101]().
3.  **Default Path**: Checks `metadata/bench_metadata.json` relative to the script location [judge.py:103-105]().

### Technical Data Flow Diagram
The following diagram illustrates how `judge.py` uses `load_bench_metadata` and `parse_dims_by_level1` to prepare inference tasks.

**Metadata Association Workflow**
```mermaid
graph TD
    subgraph "Input Loading"
        A["Input Data (CSV/JSONL)"] --> B["load_input_file()"]
        C["bench_metadata.json"] --> D["load_bench_metadata()"]
    end

    subgraph "Task Generation in _run_batch_inference"
        B --> E["Iterate Rows"]
        D --> F["Match ID"]
        E --> G["Get dims_en String"]
        F --> G
        G --> H["parse_dims_by_level1()"]
        H --> I["Group by L1 Dimension"]
        I --> J["Construct Multi-modal Prompt"]
    end

    subgraph "Inference"
        J --> K["MsSwiftJudge.generate_batch()"]
    end
```
Sources: [judge.py:59-81](), [judge.py:83-110](), [judge.py:120-161]()

## Dimension Path Format

The `dims_en` string uses a specific path format that is parsed by `checklists.py` to filter and group tasks.

| Component | Description | Example |
| :--- | :--- | :--- |
| **Level 1 (L1)** | Primary evaluation category. | `Quality` |
| **Level 2 (L2)** | Sub-capability. | `Realism` |
| **Level 3 (L3)** | Fine-grained facet. | `Physical Logic` |
| **Separator** | Delimiter between levels. | `/` (Forward slash with spaces) |
| **Path Delimiter**| Delimiter between different paths. | `;` (Semicolon with space) |

### Grouping Mechanism
The function `parse_dims_by_level1()` (defined in `checklists.py`) processes the `dims_en` string. It splits the string by semicolons and extracts the first segment of each path to determine which L1 dimensions are active for a given ID [checklists.py:1010-1017]().

**Entity Mapping: String to Logic**
```mermaid
graph LR
    subgraph "Natural Language (bench_metadata.json)"
        STR["'Quality / Realism / Physical Logic'"]
    end

    subgraph "Code Entities (checklists.py & judge.py)"
        FUNC["parse_dims_by_level1()"]
        MAP["DIM_TO_CHECKLIST"]
        TMPL["USER_PROMPT_TEMPLATE"]
    end

    STR --> FUNC
    FUNC -- "Extracts 'Quality'" --> MAP
    MAP -- "Retrieves Checklist" --> TMPL
    TMPL -- "Formats for Model" --> OUT["Model Task"]
```
Sources: [checklists.py:1010-1017](), [judge.py:147-160]()

## Implementation Details

### Loading Metadata
The `load_bench_metadata` function in `judge.py` returns a `pandas.DataFrame` for efficient ID-based lookups [judge.py:83-110]().

### Filtering Dimensions
During the inference loop in `_run_batch_inference`, the system iterates through the L1 dimensions returned by the parser. If an L1 dimension found in the metadata exists in the `DIM_TO_CHECKLIST` dictionary, a task is created [judge.py:147-150]().

### Dimension Selection
Because one image may have multiple L3 facets across different L1 dimensions, `judge.py` generates one inference request per **unique L1 dimension** per image. For example, if an ID has three L3 facets under "Quality" and two under "Aesthetics", the model will be called exactly twice for that image—once with the Quality checklist and once with the Aesthetics checklist [judge.py:147-161]().

Sources: [judge.py:120-161](), [checklists.py:1010-1017]()

---

# Page: Inference Pipeline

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

# Page: judge.py — Inference Orchestration

# judge.py — Inference Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [checklists.py](checklists.py)
- [judge.py](judge.py)

</details>



The `judge.py` script serves as the central orchestration engine for the Qwen-Image-Bench evaluation framework. It manages the end-to-end workflow, including loading input data, associating images with benchmark metadata, generating multimodal prompts for the Q-Judger model, executing batch inference, and aggregating results into final reports.

### Purpose and Scope
`judge.py` is designed to automate the evaluation of text-to-image (T2I) generated images using a fine-tuned Qwen-based judge model. It handles the complexity of "many-to-one" task generation, where a single image-prompt pair may require multiple inference passes—one for each applicable Level-1 (L1) evaluation dimension (e.g., Quality, Aesthetics, Alignment) [judge.py:1-13]().

---

### Data Flow and System Architecture

The following diagram illustrates how `judge.py` bridges the gap between raw input files and structured evaluation scores by coordinating with the metadata repository and the inference backend.

**Diagram: Inference Orchestration Data Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        Input["Input File (.jsonl/.csv)"] --> L_INP["load_input_file()"]
        Meta["bench_metadata.json"] --> L_META["load_bench_metadata()"]
    end

    subgraph "Task Generation Loop"
        L_INP --> LOOP["_run_batch_inference()"]
        L_META --> LOOP
        IMG["Image Files"] --> RESIZE["load_and_resize_image()"]
        RESIZE --> LOOP
        CHECK["checklists.py"] --> LOOP
    end

    subgraph "Inference Execution"
        LOOP --> MS["MsSwiftJudge.generate_batch()"]
        MS --> RAW["Raw Model Responses"]
    end

    subgraph "Post-Processing"
        RAW --> PARSE["_parse_output_to_scores()"]
        PARSE --> UTILS["score_utils.py"]
        UTILS --> AGG["save_bench_scores()"]
    end

    subgraph "Output Artifacts"
        AGG --> JSONL["_judged.jsonl"]
        AGG --> XLSX["_bench_scores.xlsx"]
    end
```
**Sources:** [judge.py:59-120](), [judge.py:121-198](), [judge.py:236-258]()

---

### Key Functions and Implementation

#### Input and Metadata Loading
The script supports multiple input formats (CSV, JSON, JSONL) and automatically fetches benchmark metadata to determine which dimensions are relevant for a given prompt ID.

*   `load_input_file(file_path)`: Uses `pandas` to ingest the model-generated images and prompts [judge.py:59-81]().
*   `load_bench_metadata(hf_bench_repo, local_metadata)`: Retrieves the `dims_en` mapping for each test case ID, which dictates the evaluation criteria [judge.py:83-110]().
*   `load_and_resize_image(path)`: Ensures images are in RGB mode and resizes them to a maximum of 1024x1024 using `LANCZOS` filtering to maintain consistency for the judge model [judge.py:48-56]().

#### Inference Orchestration
The core logic resides in `_run_batch_inference()`, which transforms the input rows into a flat list of inference tasks.

1.  **Task Generation**: For every row in the input, it looks up the `dims_en` in the metadata. For each L1 dimension found (e.g., "Quality;Alignment"), it creates a separate task with the corresponding checklist from `checklists.py` [judge.py:127-161]().
2.  **Batch Execution**: Tasks are grouped by `args.batch_size` and passed to the `MsSwiftJudge` backend [judge.py:167-170]().
3.  **Result Mapping**: The flat list of outputs is mapped back to the original rows using `task_meta` (a list of `(row_idx, level1_dim)` tuples) [judge.py:176-184]().

#### Score Parsing and Error Handling
*   `_parse_output_to_scores(output_text, level1_dim)`: Calls `extract_json_from_response()` to isolate JSON blocks and `fix_score_json()` to normalize the hierarchical structure [judge.py:112-118]().
*   **Error Handling**: The script tracks `image_failures` (broken paths) and `parse_failures` (model output that cannot be converted to JSON). Skipped rows are populated with `_empty_result()` to maintain output alignment [judge.py:142-145](), [judge.py:182-184]().

---

### CLI Arguments

`judge.py` uses `argparse` to configure the inference environment and model parameters.

| Argument | Description | Default |
| :--- | :--- | :--- |
| `--model` | Path to the fine-tuned Q-Judger model checkpoint. | Required |
| `--input` | Path to the input JSONL/CSV file (must contain `ID`, `prompt`, `image_path`). | Required |
| `--batch-size` | Number of tasks per inference batch. | `1` |
| `--max-new-tokens` | Maximum length of the judge's response. | `2048` |
| `--local-metadata` | Path to a local `bench_metadata.json` file. | `metadata/bench_metadata.json` |

**Sources:** [judge.py:261-292]()

---

### Output Generation and Formats

The orchestration process produces two primary types of output, ensuring both raw data and aggregated metrics are preserved.

**Diagram: Code Entities to Output Mapping**
```mermaid
classDiagram
    class judge_py {
        +_run_batch_inference()
        +_build_row_result()
        +save_output()
        +save_bench_scores()
    }
    class score_utils_py {
        +compute_dimension_score()
        +aggregate_total_score()
    }
    class OutputFiles {
        +judged_jsonl
        +bench_scores_json
        +bench_scores_xlsx
    }

    judge_py --> score_utils_py : "Calls for aggregation"
    judge_py --> OutputFiles : "Writes results"
    
    note for OutputFiles "judged_jsonl: Per-row raw text + JSON scores\nbench_scores_xlsx: L1/L2 summary sheets"
```
**Sources:** [judge.py:218-258](), [score_utils.py:125-188]()

#### Dual Output Formats
1.  **Per-Row Results (`_judged.jsonl`)**: Each row contains the original input fields, the raw text response for each dimension (stored in columns defined by `DIM_OUTPUT_MAP`), and a `judge_model_output` field containing the merged JSON scores [judge.py:39-45](), [judge.py:218-234]().
2.  **Aggregated Scores (`_bench_scores.json` / `.xlsx`)**: `save_bench_scores()` calculates the final leaderboard metrics by averaging L3 facets into L2 sub-capabilities, and L2 into L1 dimensions, finally producing a total score [judge.py:236-258]().

**Sources:**
- `DIM_OUTPUT_MAP` and column naming: [judge.py:39-45]()
- Logic for `_build_row_result`: [judge.py:218-234]()
- Score aggregation and file saving: [judge.py:236-258]()

---

# Page: ms-swift Backend

# ms-swift Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/__init__.py](backends/__init__.py)
- [backends/ms_swift_backend.py](backends/ms_swift_backend.py)
- [requirements.txt](requirements.txt)

</details>



The `ms-swift` backend provides the inference engine for the Qwen-Image-Bench evaluation toolkit. It is encapsulated within the `MsSwiftJudge` class and leverages the `ms-swift` library's `TransformersEngine` to perform batch inference on multimodal inputs. This backend is specifically configured to mirror the execution environment of the `swift infer` CLI command, ensuring that evaluation results are consistent with the original dataset generation parameters.

Sources: [backends/ms_swift_backend.py:1-12](), [backends/ms_swift_backend.py:17-17]()

## MsSwiftJudge Implementation

The `MsSwiftJudge` class serves as the primary interface between the `judge.py` orchestration script and the underlying `ms-swift` inference framework. It handles engine initialization, global request configuration, and the conversion of benchmark items into `InferRequest` objects.

### Engine Initialization and Configuration
Upon instantiation, the class initializes a `TransformersEngine` using a specified model path and batch size [backends/ms_swift_backend.py:18-19](). It defines a `RequestConfig` object that enforces strict generation parameters to ensure reproducibility:

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `temperature` | `0` | Disables random sampling for deterministic output. |
| `top_k` | `1` | Greedy search; selects only the highest probability token. |
| `top_p` | `1.0` | Disables nucleus sampling. |
| `repetition_penalty` | `1.05` | Slightly penalizes repeated tokens to improve text quality. |
| `seed` | `42` | Fixed random seed for consistency across different hardware. |
| `max_tokens` | `4096` | Maximum length of the generated response. |

Sources: [backends/ms_swift_backend.py:18-27]()

### Thinking-Mode Activation
To support Qwen3 and other reasoning-capable models, the backend attempts to activate "thinking mode" via the `ms-swift` template metadata. It injects `enable_thinking: True` into the `template_kwargs` of the engine's default template [backends/ms_swift_backend.py:29-34](). This ensures that the model utilizes its internal reasoning process before providing the final structured JSON score.

Sources: [backends/ms_swift_backend.py:29-37]()

## Data Flow and Inference Logic

The `generate_batch()` method is the core execution loop of the backend. It transforms raw benchmark data (prompts and PIL images) into the internal format required by `ms-swift`.

### Request Construction
For each item in the batch, the backend constructs a standard message list containing a `system` role and a `user` role [backends/ms_swift_backend.py:44-49](). These messages, along with the associated `PIL.Image`, are wrapped in an `InferRequest` object [backends/ms_swift_backend.py:50-52]().

### Inference Execution
The `TransformersEngine.infer()` method is called with the list of requests and the pre-defined `RequestConfig` [backends/ms_swift_backend.py:54-57](). The backend then extracts the text content from the first choice of each response object and returns them as a list of strings [backends/ms_swift_backend.py:59-59]().

### Inference Architecture Diagram
The following diagram illustrates how the `MsSwiftJudge` class maps high-level evaluation concepts to `ms-swift` code entities.

**Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Evaluation Prompt"]
        B["System Instruction"]
        C["Input Image"]
    end

    subgraph "Code Entity Space (backends/ms_swift_backend.py)"
        D["MsSwiftJudge Class"]
        E["InferRequest Object"]
        F["TransformersEngine.infer()"]
        G["RequestConfig"]
    end

    A -->|"item['user_text']"| E
    B -->|"item['system_prompt']"| E
    C -->|"item['image']"| E
    E --> F
    G -->|"temperature=0, seed=42"| F
    F -->|"r.choices[0].message.content"| H["Generated Text Output"]
```
Sources: [backends/ms_swift_backend.py:17-59]()

## Relationship to CLI Commands

The `MsSwiftJudge` implementation is designed to be a programmatic mirror of the `swift infer` CLI. This ensures that developers can reproduce evaluation results either through the bench toolkit or by using the `ms-swift` command line directly.

**CLI to Backend Mapping**
```mermaid
graph LR
    subgraph "CLI Command (swift infer)"
        CLI_B["--infer_backend pt"]
        CLI_S["--seed 42"]
        CLI_T["--temperature 0"]
        CLI_TH["--enable_thinking true"]
    end

    subgraph "Python Backend (MsSwiftJudge)"
        PY_B["TransformersEngine"]
        PY_S["RequestConfig(seed=42)"]
        PY_T["RequestConfig(temperature=0)"]
        PY_TH["template_kwargs={'enable_thinking': True}"]
    end

    CLI_B -.-> PY_B
    CLI_S -.-> PY_S
    CLI_T -.-> PY_T
    CLI_TH -.-> PY_TH
```
Sources: [backends/ms_swift_backend.py:4-12](), [backends/ms_swift_backend.py:19-34]()

## Dependency Requirements

The backend requires specific versions of `ms-swift` and `transformers` to function correctly, particularly for the `template_meta` attribute access.

*   **ms-swift**: `4.2.1` (Minimum `4.0.0` required for `TransformersEngine`)
*   **transformers**: `5.8.1`
*   **qwen-vl-utils**: `0.0.14` (Used for image preprocessing)

Sources: [requirements.txt:1-13](), [backends/ms_swift_backend.py:11-14]()

---

# Page: Scoring System

# Scoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compute_scores.py](compute_scores.py)
- [judge.py](judge.py)
- [score_utils.py](score_utils.py)

</details>



The **Scoring System** is the analytical core of Qwen-Image-Bench, responsible for transforming unstructured natural language responses from the Q-Judger model into a structured, hierarchical set of numerical scores. It handles the extraction of JSON data, normalization of raw ratings, correction of structural inconsistencies, and bottom-up aggregation from fine-grained facets to a global total.

The system supports two primary workflows:
1.  **Direct Evaluation**: Orchestrated by `judge.py` during live inference.
2.  **Post-hoc Analysis**: Orchestrated by `compute_scores.py` for calculating leaderboards from pre-existing response files (e.g., from the HuggingFace Hub).

### Scoring Architecture

The system bridges the gap between raw model text and numerical metrics through a multi-stage pipeline defined in `score_utils.py`.

#### Logic Flow: Text to Total Score
1.  **Extraction**: The system strips thinking tags and extracts JSON objects from the judge's response using `extract_json_from_response()`.
2.  **Normalization**: Raw ratings (0, 1, 2, N/A) are mapped to a 0-100 scale via `map_score()` and `SCORE_MAP`.
3.  **Correction**: Structural errors or naming typos in the model's JSON are repaired by `fix_score_json()` using hardcoded taxonomy mappings.
4.  **Aggregation**: Scores are averaged hierarchically: L3 (Facets) $\rightarrow$ L2 (Capabilities) $\rightarrow$ L1 (Dimensions) $\rightarrow$ Total.

#### Entity Relationship Diagram
This diagram maps the logical scoring concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Q-Judger Response Text"]
    end

    subgraph "Code Entity Space (score_utils.py)"
        B["extract_json_from_response()"]
        C["fix_score_json()"]
        D["map_score()"]
        E["compute_dimension_score()"]
        F["aggregate_total_score()"]
    end

    subgraph "Data Structures"
        G["SCORE_MAP {0:0, 1:60, 2:100}"]
        H["CHECKLIST_L3_TO_L2"]
    end

    A --> B
    B --> C
    C -- "Uses" --> H
    C --> E
    E -- "Uses" --> D
    D -- "Uses" --> G
    E --> F
```
**Sources:** [score_utils.py:4-5](), [score_utils.py:7-27](), [score_utils.py:30-38](), [score_utils.py:45-79](), [score_utils.py:81-127](), [score_utils.py:134-159](), [score_utils.py:162-173]()

---

### Core Components

#### 4.1 [score_utils.py — Score Extraction and Aggregation](#4.1)
This library provides the utility functions used by both the inference and scoring scripts. It defines the `SCORE_MAP` constant (mapping 1 to 60 and 2 to 100) and contains the `fix_score_json` logic which ensures that even if the judge model places an L3 facet under the wrong L2 category, it is moved to the correct parent based on `CHECKLIST_L3_TO_L2`.

For details, see [score_utils.py — Score Extraction and Aggregation](#4.1).

#### 4.2 [compute_scores.py — Leaderboard Score Computation](#4.2)
This script is the entry point for generating official leaderboard results. It can ingest local JSONL files or download the standard benchmark responses from the HuggingFace Hub. It uses `detect_models()` to automatically identify evaluated models based on column prefixes and can handle both Chinese and English evaluation tracks.

For details, see [compute_scores.py — Leaderboard Score Computation](#4.2).

---

### System Entry Points Diagram
The following diagram illustrates how different user scripts utilize the shared scoring library to produce results.

```mermaid
graph LR
    subgraph "User Scripts"
        J["judge.py"]
        CS["compute_scores.py"]
    end

    subgraph "Shared Library: score_utils.py"
        EXT["extract_json_from_response()"]
        FIX["fix_score_json()"]
        COMP["compute_dimension_score()"]
        AGG["aggregate_total_score()"]
    end

    subgraph "Output Artifacts"
        JSON["bench_scores.json"]
        XLSX["scores_result.xlsx"]
    end

    J -- "Calls" --> EXT
    J -- "Calls" --> FIX
    J -- "Calls" --> COMP
    J -- "Produces" --> JSON

    CS -- "Calls" --> EXT
    CS -- "Calls" --> FIX
    CS -- "Calls" --> COMP
    CS -- "Calls" --> AGG
    CS -- "Produces" --> XLSX
```
**Sources:** [judge.py:31-36](), [judge.py:112-118](), [judge.py:228-235](), [compute_scores.py:17-22](), [compute_scores.py:75-95](), [compute_scores.py:191-209]()

### Key Data Structures

| Constant / Function | Purpose | File |
| :--- | :--- | :--- |
| `SCORE_MAP` | Defines the mapping of 0/1/2 ratings to 0/60/100 numeric values. | [score_utils.py:4]() |
| `CHECKLIST_L3_TO_L2` | A mapping dictionary used to correct the hierarchy of facets (L3) to capabilities (L2). | [score_utils.py:81]() |
| `RESPONSE_PREFIX_TO_DIM` | Maps response column prefixes in JSONL files to L1 Dimension names. | [compute_scores.py:24]() |
| `compute_dimension_score` | Calculates the mean score for a single L1 dimension (e.g., "Quality"). | [score_utils.py:45]() |
| `aggregate_total_score` | Calculates the final benchmark score by averaging all available L1 dimensions. | [score_utils.py:162]() |

**Sources:** [score_utils.py:4-5](), [score_utils.py:45-46](), [score_utils.py:81-82](), [score_utils.py:162-163](), [compute_scores.py:24-30]()

---

# Page: score_utils.py — Score Extraction and Aggregation

# score_utils.py — Score Extraction and Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [score_utils.py](score_utils.py)

</details>



The `score_utils.py` module provides the core logic for parsing, cleaning, and aggregating evaluation scores from the Q-Judger model's raw text outputs. It handles the transformation of natural language responses into a structured hierarchical format (L1 → L2 → L3) and applies the mapping from the 0/1/2/N/A scale to the final numerical 0/60/100 scale.

## Core Data Flow

The scoring pipeline follows a strict sequence to ensure that even malformed model outputs are salvaged and correctly categorized according to the benchmark's taxonomy.

### Score Extraction and Mapping Logic
The system first strips metadata (like thinking tags) and extracts a JSON object. It then maps raw integers to the final benchmark scale.

| Constant/Function | Description | Mapping/Logic |
| :--- | :--- | :--- |
| `SCORE_MAP` | Static mapping for scores | `0: 0.0`, `1: 60.0`, `2: 100.0` [score_utils.py:4-4]() |
| `extract_json_from_response` | Strips `")` and regex fallback `\{[\s\S]*\}` [score_utils.py:7-27]() |
| `map_score` | Normalizes raw scores and handles N/A | `N/A` → `None`; integers → `SCORE_MAP` values [score_utils.py:30-37]() |
| `_mean_non_none` | Helper for averaging | Filters `None` values before computing `sum / len` [score_utils.py:40-42]() |

**Sources:** [score_utils.py:4-42]()

### Entity Relationship: Natural Language to Code Entity
The following diagram illustrates how the raw model output is processed by specific code entities in `score_utils.py`.

**Model Response Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Response Text<br/>(contains think tags + JSON)"]
    end

    subgraph "Code Entity Space (score_utils.py)"
        B["extract_json_from_response()"]
        C["fix_score_json()"]
        D["map_score()"]
        E["compute_dimension_score()"]
    end

    A --> B
    B -- "Raw JSON Dict" --> C
    C -- "Hierarchical JSON" --> E
    E -- "Calls for each L3" --> D
    D -- "0.0 / 60.0 / 100.0" --> E
```
**Sources:** [score_utils.py:7-78](), [score_utils.py:134-134]()

## JSON Repair and Structural Correction

The Q-Judger model may occasionally produce "flat" JSON (missing the L2 category level) or misplace an L3 facet under the wrong L2 category. `fix_score_json` uses the `CHECKLIST_L3_TO_L2` mapping to reorganize these outputs.

### Key Correction Mechanisms
1.  **Flat Structure Repair**: If the top-level values contain the key `"score"`, the function wraps them in their correct L2 parent [score_utils.py:143-149]().
2.  **L3 Misplacement Repair**: If an L3 facet is placed under the wrong L2 category, it is moved to the correct one defined in `CHECKLIST_L3_TO_L2` [score_utils.py:157-158]().
3.  **L3 Typo Handling**: The `L3_RENAME` constant corrects specific model hallucination patterns, such as mapping `"Feature Mapping"` to `"Feature Matching"` [score_utils.py:129-131]().

### Hierarchical Mapping Table (Partial)
The `CHECKLIST_L3_TO_L2` dictionary defines the ground-truth hierarchy used for repair:

| L1 Dimension | L3 Facet | Correct L2 Category |
| :--- | :--- | :--- |
| **Quality** | `Physical Logic`, `Material Texture` | `Realism` |
| **Aesthetics** | `Composition` | `Composition` |
| **Alignment** | `Quantity`, `Color`, `Shape` | `Attributes` |
| **Real-world Fidelity** | `Social Bias`, `Cultural Fairness` | `Fairness` |
| **Creative Generation** | `Imagination` | `Imagination` |

**Sources:** [score_utils.py:81-131](), [score_utils.py:134-160]()

## Score Aggregation

Aggregation is performed bottom-up, starting from the L3 facets.

### compute_dimension_score()
This function processes a single L1 dimension (e.g., "Quality") and returns a nested dictionary containing scores at all three levels.
*   **L3 Processing**: Maps raw scores via `map_score` [score_utils.py:64-66]().
*   **L2 Processing**: Computes the mean of all non-null L3 scores within that L2 category [score_utils.py:70]().
*   **L1 Processing**: Computes the mean of all L2 scores [score_utils.py:72]().

### aggregate_total_score()
Aggregates the final benchmark score by averaging the `level1_score` from all evaluated dimensions (Quality, Aesthetics, Alignment, Real-world Fidelity, Creative Generation) [score_utils.py:162-173]().

**Hierarchical Aggregation Logic**
```mermaid
graph BT
    subgraph "L3 Facets (score_utils.py: map_score)"
        L3A["L3_1 (e.g. Noise)"]
        L3B["L3_2 (e.g. Edge Clarity)"]
    end

    subgraph "L2 Categories (score_utils.py: _mean_non_none)"
        L2["L2 (e.g. Detail)"]
    end

    subgraph "L1 Dimensions (score_utils.py: compute_dimension_score)"
        L1["L1 (e.g. Quality)"]
    end

    subgraph "Total Score (score_utils.py: aggregate_total_score)"
        TS["Final Benchmark Score"]
    end

    L3A --> L2
    L3B --> L2
    L2 --> L1
    L1 --> TS
```
**Sources:** [score_utils.py:45-78](), [score_utils.py:162-173]()

---

# Page: compute_scores.py — Leaderboard Score Computation

# compute_scores.py — Leaderboard Score Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compute_scores.py](compute_scores.py)
- [score_utils.py](score_utils.py)

</details>



`compute_scores.py` is the primary utility for calculating aggregate performance metrics from pre-generated model responses. While `judge.py` performs inference and scoring in real-time, `compute_scores.py` is designed to process large-scale JSONL datasets containing outputs from multiple models, facilitating the generation of comparative leaderboards and detailed Excel reports [compute_scores.py:1-7]().

## System Overview and Data Flow

The script operates by loading a JSONL file where each row contains the responses of one or more models across the five evaluation dimensions. It uses a prefix-based discovery mechanism to identify models and their corresponding language tracks (Chinese vs. English) [compute_scores.py:57-68]().

### Data Flow Diagram
The following diagram illustrates the transformation from raw JSONL responses to aggregated leaderboard scores.

**Response Processing Pipeline**
```mermaid
graph TD
    A["JSONL Input (Local/HF Hub)"] --> B["load_data()"]
    B --> C["detect_models()"]
    C --> D["compute_all_scores()"]
    subgraph "Per-Model Per-Row Loop"
        D --> E["extract_json_from_response()"]
        E --> F["fix_score_json()"]
        F --> G["compute_dimension_score()"]
        G --> H["aggregate_total_score()"]
    end
    H --> I["aggregate_model_scores()"]
    I --> J["print_results()"]
    I --> K["save_results()"]
    K --> L["scores_result.xlsx"]
    K --> M["scores_detail.json"]
```
**Sources:** [compute_scores.py:35-132](), [compute_scores.py:191-224]()

## Key Implementation Details

### Model Discovery and Track Selection
The script identifies models by scanning the keys of the first record in the input file. It looks for the prefix `quality_response_` to extract model names [compute_scores.py:60-64]().
*   **Chinese Track:** The default track. It processes columns like `quality_response_qwen2-vl-72b` [compute_scores.py:71-72]().
*   **English Track:** Activated via the `--lang en` flag. It targets columns ending in `_en`, such as `quality_response_qwen2-vl-72b_en` [compute_scores.py:72-80]().

### Mapping and Constants
The script relies on `RESPONSE_PREFIX_TO_DIM` to map JSONL column prefixes to the standardized Level-1 dimension names used in the scoring logic [compute_scores.py:24-30]().

| Prefix | Level-1 Dimension |
| :--- | :--- |
| `quality_response_` | Quality |
| `aesthetics_response_` | Aesthetics |
| `alignment_response_` | Alignment |
| `creative_generation_response_` | Creative Generation |
| `real_world_fidelity_response_` | Real-world Fidelity |

**Sources:** [compute_scores.py:24-32]()

### Scoring Logic Entity Map
This diagram bridges the script's functions to the hierarchical scoring concepts defined in `score_utils.py`.

**Scoring Logic Entity Map**
```mermaid
classDiagram
    class compute_scores_py {
        +compute_all_scores()
        +aggregate_model_scores()
        +RESPONSE_PREFIX_TO_DIM
    }
    class score_utils_py {
        +extract_json_from_response()
        +fix_score_json()
        +compute_dimension_score()
        +aggregate_total_score()
        +CHECKLIST_L3_TO_L2
    }
    compute_scores_py ..> score_utils_py : "Calls for parsing/math"
    
    note for score_utils_py "compute_dimension_score() computes L3 -> L2 -> L1"
    note for score_utils_py "aggregate_total_score() computes mean of L1s"
```
**Sources:** [compute_scores.py:17-22](), [score_utils.py:45-78](), [score_utils.py:162-173]()

## Core Functions

### `compute_all_scores(records, models, lang)`
Iterates through every record for every detected model.
1.  **Extraction:** Calls `extract_json_from_response` to strip `<think>` tags and isolate the JSON block [compute_scores.py:84]().
2.  **Repair:** Calls `fix_score_json` to correct structural anomalies (e.g., flat JSON objects) and L3-to-L2 misplacements using `CHECKLIST_L3_TO_L2` [compute_scores.py:87](), [score_utils.py:134-159]().
3.  **Calculation:** Computes the row-level scores for each dimension [compute_scores.py:88]().

### `aggregate_model_scores(model_row_scores)`
Aggregates the row-level data into a final model performance summary.
*   **Level-1/Level-2 Accumulation:** Uses `defaultdict(list)` to gather scores across all IDs [compute_scores.py:108-109]().
*   **Safe Averaging:** Employs `_safe_mean` to calculate the average while ignoring `None` (N/A) values [compute_scores.py:100-102](), [compute_scores.py:124-129]().

### `print_results(agg, lang)`
Generates two ASCII tables in the terminal:
1.  **Summary Table:** Models sorted by Total score, showing Level-1 dimension averages [compute_scores.py:137-159]().
2.  **Detail Table:** A breakdown of Level-2 sub-capability scores for each Level-1 dimension [compute_scores.py:162-186]().

**Sources:** [compute_scores.py:71-97](), [compute_scores.py:105-132](), [compute_scores.py:135-188]()

## Output Persistence

### `save_results(agg, output_dir, lang)`
Exports the aggregated data into two formats:
*   **Excel (`scores_result.xlsx`):**
    *   **Level-1 Summary:** A sheet containing models, their L1 scores, and the final Total score [compute_scores.py:199-209]().
    *   **L2 Sheets:** One sheet per L1 dimension (e.g., "Quality", "Alignment") containing L2 sub-scores [compute_scores.py:212-224](). Note that sheet names are truncated to 31 characters for Excel compatibility.
*   **JSON (`scores_detail.json`):** A machine-readable nested dictionary containing the full hierarchical score breakdown [compute_scores.py:191-196]().

**Sources:** [compute_scores.py:191-224]()

---

# Page: Output Artifacts and Reporting

# Output Artifacts and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compute_scores.py](compute_scores.py)
- [judge.py](judge.py)

</details>



The Qwen-Image-Bench system generates several structured artifacts to facilitate both high-level performance tracking and low-level error analysis. These artifacts are produced by two primary entry points: `judge.py` (for active evaluation of new images) and `compute_scores.py` (for calculating metrics from pre-existing model responses).

The reporting structure follows the benchmark's three-level hierarchical taxonomy, ensuring that every fine-grained facet (L3) contributes to its parent sub-capability (L2) and primary dimension (L1).

## Artifact Workflow Overview

The following diagram illustrates how raw model outputs transition into the final Excel and JSON reports.

**Artifact Generation Flow**
```mermaid
graph TD
    subgraph "Inference Space (judge.py)"
        A["Q-Judger Model"] -- "Raw Text" --> B["_run_batch_inference"]
        B -- "extract_json_from_response" --> C["Parsed JSON Scores"]
    end

    subgraph "Persistence Space"
        C -- "save_output" --> D[".jsonl/.csv Judged File"]
        C -- "save_bench_scores" --> E["bench_scores.json"]
        C -- "save_bench_scores" --> F["bench_scores.xlsx"]
    end

    subgraph "Leaderboard Space (compute_scores.py)"
        G["Pre-generated JSONL"] -- "compute_all_scores" --> H["scores_detail.json"]
        H -- "save_results" --> I["scores_result.xlsx"]
    end

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [judge.py:120-198](), [judge.py:246-276](), [compute_scores.py:191-209]()

## Judge Inference Artifacts (`judge.py`)

When running an evaluation on a new set of images, `judge.py` generates three distinct files named after the input file prefix.

### 1. Judged Data File (`<input>_judged.{jsonl,csv}`)
This file contains the original input fields (ID, prompt, image_path) augmented with the judge's findings.
*   **`judge_model_output`**: A combined JSON object containing the parsed scores for all L1 dimensions evaluated for that row.
*   **`<dim>_judge_output`**: The raw, unparsed text response from the Q-Judger for each specific dimension (e.g., `quality_judge_output`). This is critical for debugging why a specific score was assigned.

### 2. Aggregated Bench Scores (`bench_scores.json` & `.xlsx`)
These files provide the summarized performance across the entire dataset.
*   **JSON Format**: A machine-readable nested dictionary containing `total`, `level1`, and `level2` keys.
*   **Excel Format**: Designed for human review, featuring a `Level-1 Summary` sheet and individual sheets for each L1 dimension containing L2 breakdowns.

For details on the schema and column naming conventions, see **[judge.py Output Files](#5.1)**.

Sources: [judge.py:39-45](), [judge.py:100-106](), [judge.py:246-276]()

## Leaderboard Reporting Artifacts (`compute_scores.py`)

For large-scale comparisons across multiple models (such as reproducing the paper's leaderboard), `compute_scores.py` processes JSONL files containing responses from multiple models.

### 1. Leaderboard Result (`scores_result.xlsx`)
This workbook acts as the primary reporting tool for model comparison.
*   **Sorting**: Models are automatically sorted by their **Total** score [compute_scores.py:194-194]().
*   **Structure**: Includes a summary sheet for L1 dimensions and per-dimension sheets for L2 sub-capabilities.
*   **Naming**: If the English evaluation track is used, the file is suffixed with `_en` [compute_scores.py:196-196]().

### 2. Detailed Scores (`scores_detail.json`)
A comprehensive machine-readable export of every score calculated during the run, useful for integration into external visualization dashboards.

For details on sheet truncation and multi-language handling, see **[compute_scores.py Output Files](#5.2)**.

Sources: [compute_scores.py:191-210](), [compute_scores.py:137-137]()

## Data Mapping and Error Analysis

The relationship between code entities and the resulting Excel sheets is governed by the `DIM_OUTPUT_MAP` and `RESPONSE_PREFIX_TO_DIM` constants.

**Code Entity to Output Mapping**
```mermaid
classDiagram
    class DIM_OUTPUT_MAP {
        "Quality" : "quality_judge_output"
        "Aesthetics" : "aesthetics_judge_output"
        "Alignment" : "alignment_judge_output"
    }
    class ExcelSheets {
        "Level-1 Summary"
        "Quality"
        "Aesthetics"
        "Alignment"
    }
    class ScoreUtils {
        "compute_dimension_score()"
        "aggregate_total_score()"
    }

    DIM_OUTPUT_MAP --> ExcelSheets : "Defines Column Names"
    ScoreUtils --> ExcelSheets : "Calculates Cell Values"
```
Sources: [judge.py:39-45](), [compute_scores.py:24-30](), [score_utils.py:126-146]()

### Interpreting Scores
*   **0/60/100 Scale**: Raw model outputs (0, 1, 2) are mapped to 0, 60, and 100 respectively in the reports [score_utils.py:16-21]().
*   **N/A Handling**: If a dimension is marked "N/A" by the judge or is missing from the metadata, it is excluded from the average rather than being treated as a zero [score_utils.py:109-112]().
*   **Error Analysis**: Users should refer to the `<dim>_judge_output` columns in the judged JSONL to read the "Thinking" process of the Q-Judger when a score seems anomalous.

---

## Child Pages
*   **[judge.py Output Files](#5.1)**: Deep dive into raw inference results, JSON schemas, and handling batch failures.
*   **[compute_scores.py Output Files](#5.2)**: Detailed explanation of the leaderboard generation, Excel sheet structures, and cross-model comparison.

---

# Page: judge.py Output Files

# judge.py Output Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [judge.py](judge.py)

</details>



The `judge.py` script serves as the primary orchestration engine for the Qwen-Image-Bench evaluation. It transforms raw model-generated images into structured evaluation reports by interfacing with the Q-Judger model. Upon completion, the script generates three distinct artifacts that provide both granular per-row analysis and high-level benchmark statistics.

### 1. Per-Row Judged Results (`<input>_judged.{ext}`)

The primary output file, typically saved as a `.jsonl` or `.csv`, contains the original input data augmented with raw model responses and parsed scoring objects.

#### DIM_OUTPUT_MAP and Column Naming
The script uses a mapping to ensure that raw text responses from the judge model are stored in specific columns corresponding to the Level-1 (L1) dimensions defined in the benchmark [judge.py:39-45]().

| L1 Dimension | Output Column Name |
| :--- | :--- |
| Quality | `quality_judge_output` |
| Aesthetics | `aesthetics_judge_output` |
| Alignment | `alignment_judge_output` |
| Real-world Fidelity | `real_world_fidelity_judge_output` |
| Creative Generation | `creative_generation_judge_output` |

#### The `judge_model_output` Schema
In addition to the raw text, `judge.py` aggregates all parsed scores for a single image into a unified JSON field named `judge_model_output` [judge.py:214-220](). This field contains the "fixed" JSON structures where keys represent L3 facets and values represent the 0/1/2/N/A scores.

**Example Schema:**
```json
{
  "Quality": {
    "Resolution and Sharpness": 2,
    "Noising and Compression": 2,
    "Artifacts": 1
  },
  "Alignment": {
    "Object Count": 2,
    "Spatial Relationship": "N/A"
  }
}
```

### 2. Aggregated Bench Scores (`<input>_bench_scores.json`)

This file provides a machine-readable summary of the entire evaluation run. It follows the hierarchical structure of the benchmark taxonomy, aggregating scores from L3 facets up to L1 dimensions and finally a total score [judge.py:255-263]().

*   **L1 Scores:** Arithmetic mean of the underlying L2 sub-capabilities.
*   **L2 Scores:** Arithmetic mean of the underlying L3 facets.
*   **Total Score:** Weighted or simple average of the five L1 dimensions.

The calculation is performed by `compute_dimension_score` and `aggregate_total_score` imported from `score_utils.py` [judge.py:31-36]().

### 3. Multi-Sheet Summary (`<input>_bench_scores.xlsx`)

For human analysis, `judge.py` exports a formatted Excel workbook using `pandas` and `openpyxl`. The workbook is structured to allow deep-dives into specific capabilities [judge.py:265-283]().

*   **Level-1 Summary Sheet:** Displays the final scores for the five primary dimensions and the overall Total score.
*   **Dimension Sheets:** Each L1 dimension (e.g., "Aesthetics") receives its own sheet, listing the scores for all its constituent L2 sub-capabilities.

---

### Data Flow and Implementation

The following diagram illustrates how `judge.py` processes inference tasks and routes the resulting data into the three output artifacts.

**Natural Language to Code Entity: Output Generation Flow**
```mermaid
graph TD
    subgraph "Inference Logic"
        A["_run_batch_inference()"] --> B["MsSwiftJudge.generate_batch()"]
        B --> C["Raw Output Text"]
    end

    subgraph "Data Parsing Space"
        C --> D["_parse_output_to_scores()"]
        D --> E["extract_json_from_response()"]
        E --> F["fix_score_json()"]
        F --> G["Parsed JSON Object"]
    end

    subgraph "Artifact Creation"
        G --> H["_build_row_result()"]
        H --> I["<input>_judged.jsonl"]
        G --> J["compute_dimension_score()"]
        J --> K["save_bench_scores()"]
        K --> L["bench_scores.json"]
        K --> M["bench_scores.xlsx"]
    end
```
Sources: [judge.py:120-198](), [judge.py:214-225](), [judge.py:255-283](), [score_utils.py:31-36]()

---

### Handling Failures and Skipped Rows

The system is designed to be resilient against image corruption and model hallucination.

#### Image Loading Failures
If `load_and_resize_image()` fails (e.g., due to a broken path or unsupported format), the script increments `image_failures`, adds the row index to `skipped_rows`, and produces an empty result for that entry [judge.py:139-145]().

#### Parse Failures
If the Q-Judger produces text that does not contain valid JSON or if `extract_json_from_response()` fails to find a JSON block, the row is marked as a `parse_failure` [judge.py:181-184](). In the output files:
*   The raw text is still preserved in the `<dim>_judge_output` column.
*   The corresponding entry in `judge_model_output` will be `None` or an empty dictionary.
*   These rows are excluded from the final aggregate mean calculation to avoid skewing results [score_utils.py:130-140]().

**Logic Mapping: Processing States**
```mermaid
graph LR
    subgraph "Input State"
        START["Row Processing"]
    end

    subgraph "Conditionals in judge.py"
        IMG_CHK{"Image Valid?"}
        INF_CHK{"Inference Success?"}
        PARSE_CHK{"JSON Parsable?"}
    end

    subgraph "Resulting Output Behavior"
        SKIP["_empty_result() -> All scores None"]
        RAW["Save Raw Text to <dim>_judge_output"]
        JSON["Populate judge_model_output"]
    end

    START --> IMG_CHK
    IMG_CHK -- "No" --> SKIP
    IMG_CHK -- "Yes" --> INF_CHK
    INF_CHK -- "Yes" --> RAW
    RAW --> PARSE_CHK
    PARSE_CHK -- "No" --> JSON
    PARSE_CHK -- "Yes" --> JSON
```
Sources: [judge.py:139-145](), [judge.py:181-184](), [judge.py:189-197](), [judge.py:214-225]()

### Summary of Output Files

| File | Format | Primary Use Case |
| :--- | :--- | :--- |
| `<input>_judged.jsonl` | JSON Lines | Debugging individual prompts; re-calculating scores without re-running inference. |
| `<input>_bench_scores.json` | JSON | Programmatic consumption of benchmark results for leaderboards. |
| `<input>_bench_scores.xlsx` | Excel | Human review and qualitative analysis of model strengths/weaknesses. |

Sources: [judge.py:7-13](), [judge.py:255-283]()

---

# Page: compute_scores.py Output Files

# compute_scores.py Output Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compute_scores.py](compute_scores.py)

</details>



The `compute_scores.py` script is the primary tool for generating the final leaderboard results from pre-generated model responses. While `judge.py` performs evaluation during inference, `compute_scores.py` is designed to process large-scale results (often across multiple models) to produce both human-readable and machine-readable artifacts. It aggregates scores across the three-level hierarchy (L1, L2, and L3) and generates structured reports.

### Overview of Output Artifacts

When execution completes, the script generates two primary files in the specified output directory:

1.  **`scores_result.xlsx`**: A multi-sheet Excel workbook containing the ranked leaderboard and detailed sub-dimension breakdowns.
2.  **`scores_detail.json`**: A nested JSON file containing the full hierarchical score data for every model, suitable for programmatic analysis.

Both files follow a naming convention where an `_en` suffix is appended if the evaluation was performed on the English track [compute_scores.py:193-196]().

---

### 1. scores_result.xlsx (Leaderboard Workbook)

The Excel output is the primary human-readable artifact. It is designed to mirror the structure of the published Qwen-Image-Bench leaderboard. The workbook is organized into multiple sheets to separate high-level summaries from granular sub-capability scores.

#### Level-1 Summary Sheet
The first sheet, titled **"Level-1 Summary"**, provides the top-level ranking [compute_scores.py:199-209]().
*   **Sorting**: Models are sorted in descending order based on their **Total** score [compute_scores.py:194-194]().
*   **Columns**: Includes the Model name, the five L1 dimensions (Quality, Aesthetics, Alignment, Creative Generation, Real-world Fidelity), and the final aggregated Total score.

#### Per-Dimension Level-2 Sheets
Following the summary, the script generates one sheet for each L1 dimension (e.g., "Quality", "Aesthetics") [compute_scores.py:212-212]().
*   **Content**: These sheets display the scores for all L2 sub-capabilities belonging to that specific L1 dimension.
*   **Sheet Naming**: Sheet names are restricted by the Excel standard. The script ensures names are truncated or formatted to remain valid within the 31-character limit.
*   **Data Layout**: Each row represents a model, and each column represents an L2 sub-capability (e.g., "Composition" under Aesthetics or "Text Recognition" under Quality).

#### Data Flow: From Records to Excel
The following diagram illustrates how the `aggregate_model_scores` function processes raw row-level data into the structured format used for Excel export.

**Score Aggregation and Export Flow**
```mermaid
graph TD
    subgraph "Data Processing [compute_scores.py]"
        A["model_row_scores (Dict)"] --> B["aggregate_model_scores()"]
        B --> C["_safe_mean() calculation"]
        C --> D["agg (Nested Dict)"]
    end

    subgraph "Excel Generation [save_results()]"
        D --> E["pd.ExcelWriter"]
        E --> F["Sheet: 'Level-1 Summary'"]
        E --> G["Sheet: 'Quality' (L2)"]
        E --> H["Sheet: 'Aesthetics' (L2)"]
        E --> I["...Other L1 Sheets"]
    end

    style A stroke-dasharray: 5 5
    style D stroke-width: 2px
```
**Sources:** [compute_scores.py:105-132](), [compute_scores.py:191-228]()

---

### 2. scores_detail.json (Machine-Readable Scores)

The `scores_detail.json` file provides a complete dump of the aggregated results in a nested dictionary format. This is the source of truth for the values displayed in the Excel sheets and the console output.

#### JSON Structure
The JSON object is keyed by model name, with each model entry containing three primary keys:
*   `total`: The final average score across all dimensions.
*   `level1`: A dictionary mapping L1 dimension names to their mean scores.
*   `level2`: A nested dictionary mapping L1 dimensions to their respective L2 sub-capability averages.

```json
{
  "Model_Name": {
    "total": 85.42,
    "level1": {
      "Quality": 88.10,
      "Aesthetics": 82.75
    },
    "level2": {
      "Quality": {
        "Clarity": 90.0,
        "Text Recognition": 86.2
      }
    }
  }
}
```

**Sources:** [compute_scores.py:123-130](), [compute_scores.py:240-243]()

---

### 3. Implementation Details

#### Multi-Language Handling
The script supports both Chinese and English evaluation tracks. The `lang` parameter (defaulting to `"cn"`) controls:
1.  **Column Detection**: When `lang="en"`, the script looks for model response columns ending in `_en` [compute_scores.py:72-80]().
2.  **File Naming**: Output files are saved as `scores_result_en.xlsx` and `scores_detail_en.json` [compute_scores.py:193-196]().

#### Model Discovery and Mapping
The script automatically detects which models are present in the input JSONL by inspecting keys that start with prefixes defined in `RESPONSE_PREFIX_TO_DIM` [compute_scores.py:24-30](), such as `quality_response_` [compute_scores.py:57-68]().

#### Data Entity Mapping
The following diagram bridges the logical concept of "Evaluation Levels" to the specific code structures used in `compute_scores.py`.

**Logical Levels to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Hierarchy"
        L1["Level 1 (Dimension)"]
        L2["Level 2 (Capability)"]
        L3["Level 3 (Facet)"]
    end

    subgraph "Code Entities [compute_scores.py]"
        D_MAP["RESPONSE_PREFIX_TO_DIM"]
        L1_ACC["l1_accum (defaultdict)"]
        L2_ACC["l2_accum (defaultdict)"]
        S_JSON["score_json (from fix_score_json)"]
    end

    L1 --- D_MAP
    L1 --- L1_ACC
    L2 --- L2_ACC
    L3 --- S_JSON
```
**Sources:** [compute_scores.py:24-30](), [compute_scores.py:87-88](), [compute_scores.py:108-109]()

---

### 4. Reproducing the Leaderboard

To reproduce the official leaderboard scores using the provided script:
1.  **Input Data**: Use the official benchmark results, typically loaded via the `--hf-repo` flag which downloads `qwen_image_bench_hf_v0518.jsonl` [compute_scores.py:44-51]().
2.  **Execution**: Run `python compute_scores.py --input <results.jsonl>`.
3.  **Verification**: Compare the terminal ASCII table output [compute_scores.py:135-189]() with the generated `scores_result.xlsx`.

The script uses `_safe_mean` to handle `None` values (resulting from `N/A` scores or parse failures), ensuring that missing data points do not unfairly penalize a model's average [compute_scores.py:100-102]().

**Sources:** [compute_scores.py:100-102](), [compute_scores.py:135-160]()

---

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/ms_swift_backend.py](backends/ms_swift_backend.py)
- [requirements.txt](requirements.txt)

</details>



The Qwen-Image-Bench evaluation toolkit relies on a modern multimodal AI stack to perform high-fidelity image assessment. The environment is centered around the **Q-Judger** (Qwen2.5-VL-72B-Instruct) model, which requires specific versions of inference engines and data processing libraries to ensure reproducibility and performance.

The project utilizes `ms-swift` as the primary inference backend, leveraging its `TransformersEngine` for efficient batch processing. Data handling is managed through standard scientific Python libraries, while image preprocessing is optimized for the Qwen-VL architecture.

### Dependency Stack Overview

The following diagram illustrates the relationship between the core dependencies and the codebase components they support.

**System Dependency Mapping**
```mermaid
graph TD
    subgraph "Inference Layer"
        MS["ms-swift (4.2.1)"] --> MSB["backends/ms_swift_backend.py"]
        TR["transformers (5.8.1)"] --> MS
        QV["qwen-vl-utils"] --> MS
    end

    subgraph "Data & IO Layer"
        PD["pandas"] --> CS["compute_scores.py"]
        PD --> JP["judge.py"]
        OX["openpyxl"] --> CS
        OX --> JP
        PL["Pillow"] --> JP
    end

    subgraph "Hardware & Base"
        TH["PyTorch (CUDA)"] --> MS
        HF["huggingface_hub"] --> CS
    end

    MSB -- "uses" --> TR
    JP -- "orchestrates" --> MSB
    CS -- "utility" --> PD
```
**Sources:** [requirements.txt:1-14](), [backends/ms_swift_backend.py:14-14]()

---

### Python Dependencies

The core logic of the benchmark is built upon a specific set of Python packages declared in `requirements.txt`. These dependencies cover the entire pipeline from model loading to final report generation.

| Package | Version | Primary Role in Codebase |
| :--- | :--- | :--- |
| `ms-swift` | 4.2.1 | Provides the `TransformersEngine` used in `MsSwiftJudge` for high-performance inference [backends/ms_swift_backend.py:14-19](). |
| `transformers` | 5.8.1 | Core library for model loading and weight management. |
| `qwen-vl-utils` | 0.0.14 | Handles specialized preprocessing and utility functions for Qwen-VL series models. |
| `huggingface_hub` | 1.15.0 | Facilitates downloading the benchmark datasets and model weights. |
| `Pillow` | 11.3.0 | Used in `judge.py` for image loading and resizing before passing to the model [backends/ms_swift_backend.py:41-41](). |
| `pandas` & `openpyxl` | 2.3.3 / 3.1.5 | Manages the generation of multi-sheet Excel reports (`.xlsx`) for L1/L2 score summaries. |
| `tqdm` | 4.67.3 | Provides progress bars for batch inference and score computation loops. |

For a detailed breakdown of how each package is utilized within specific modules, see [Python Dependencies](#6.1).

**Sources:** [requirements.txt:1-13](), [backends/ms_swift_backend.py:1-14]()

---

### Hardware and Reproducibility

Running the evaluation requires significant GPU resources, particularly for the Q-Judger model. The environment must be configured to support CUDA-accelerated inference via PyTorch.

*   **GPU Requirements:** The Q-Judger is a large-scale model (typically based on the 27B or 72B Qwen-VL parameters). High VRAM is required to maintain the default `max_batch_size` of 24 [backends/ms_swift_backend.py:18-19]().
*   **PyTorch:** Must be installed separately to match the host's CUDA version [requirements.txt:9-11]().
*   **Deterministic Inference:** To ensure scores are reproducible across different environments, the `MsSwiftJudge` class enforces strict `RequestConfig` parameters:
    *   `seed=42`
    *   `temperature=0`
    *   `top_k=1`
    *   `repetition_penalty=1.05`
    *   `enable_thinking=True` (for Qwen3/Qwen2.5-VL thinking modes) [backends/ms_swift_backend.py:20-34]().

For guidance on tuning `max_batch_size` for your hardware and maintaining score consistency, see [Hardware and Reproducibility](#6.2).

**Sources:** [backends/ms_swift_backend.py:6-9](), [backends/ms_swift_backend.py:20-34](), [requirements.txt:9-11]()

---

# Page: Python Dependencies

# Python Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This page provides a detailed technical breakdown of the Python packages required to run the Qwen-Image-Bench evaluation toolkit. The project relies on a specific stack for multimodal inference, data manipulation, and score reporting.

## Overview of Dependency Stack

The toolkit is built upon the `ms-swift` framework for model inference, leveraging `transformers` and `qwen-vl-utils` for the underlying Qwen-VL architecture. Data processing is handled by `pandas` and `Pillow`, while `huggingface_hub` facilitates asset retrieval.

### Dependency Management
The primary entry point for installation is `requirements.txt` [requirements.txt:1-14](). Note that `torch` is excluded from the automated installation to allow users to match their specific CUDA environment [requirements.txt:9-11]().

## Core Inference Engine

### ms-swift (4.2.1)
The `ms-swift` library serves as the high-level inference backend. It provides the `PtEngine` and `TransformersEngine` abstractions used to load the Q-Judger model and perform batch inference.

*   **Role**: Orchestrates the model lifecycle, including loading, device mapping, and generation.
*   **Key Integration**: In `backends/ms_swift_backend.py`, the `MsSwiftJudge` class initializes a `TransformersEngine` [backends/ms_swift_backend.py:16-19]() to handle multimodal inputs.
*   **Data Flow**: It receives `RequestConfig` objects [backends/ms_swift_backend.py:32-38]() and returns model responses in a structured format.

### transformers (5.8.1)
While `ms-swift` acts as the wrapper, `transformers` provides the fundamental modeling code for the Qwen-VL architecture.

*   **Role**: Model architecture definition, weight loading, and tokenizer management.
*   **Usage**: It is a transitive dependency of `ms-swift` but is explicitly pinned to ensure compatibility with the Qwen2-VL "thinking" mode features [backends/ms_swift_backend.py:19-21]().

### qwen-vl-utils (0.0.14)
A specialized utility library for Qwen-VL series models.

*   **Role**: Handles the complex preprocessing of multimodal inputs, specifically the conversion of local image paths or URLs into the nested dictionary format required by the model's vision encoder.
*   **Key Integration**: Used internally by the `ms-swift` backend when processing the `messages` list containing image and text content [backends/ms_swift_backend.py:40-52]().

### Inference Engine Component Map
The following diagram illustrates how these dependencies interact within the `MsSwiftJudge` entity.

**Inference Dependency Architecture**
```mermaid
graph TD
    subgraph "Inference Backend (MsSwiftJudge)"
        A["backends/ms_swift_backend.py"] --> B["ms-swift (PtEngine/TransformersEngine)"]
        B --> C["transformers (Model/Tokenizer)"]
        B --> D["qwen-vl-utils (Vision Preprocessing)"]
    end
    
    subgraph "Execution Flow"
        E["judge.py"] -- "calls generate_batch()" --> A
        A -- "passes RequestConfig" --> B
        B -- "processes images" --> D
        B -- "tokenizes & generates" --> C
    end
```
Sources: [backends/ms_swift_backend.py:7-30](), [requirements.txt:1-13]()

## Data Processing and I/O

### pandas (2.3.3) & openpyxl (3.1.5)
These libraries form the backbone of the toolkit's data management and reporting system.

*   **Role**: `pandas` is used for tabular data manipulation, while `openpyxl` acts as the engine for generating multi-sheet Excel workbooks.
*   **Usage in `judge.py`**: 
    *   Loading input datasets via `load_input_file()` [judge.py:53-64]().
    *   Saving final evaluation results into `.xlsx` format with multiple sheets for different dimensions [judge.py:284-300]().
*   **Usage in `compute_scores.py`**:
    *   Aggregating scores across multiple models and dimensions [compute_scores.py:126-150]().
    *   Generating the final leaderboard table [compute_scores.py:236-258]().

### Pillow (11.3.0)
The standard Python Imaging Library (PIL) fork.

*   **Role**: Image loading, validation, and resizing.
*   **Key Integration**: The `load_and_resize_image()` function in `judge.py` uses `Image.open()` to verify image integrity and `Image.resize()` to ensure the input fits within the model's expected dimensions (defaulting to 1024x1024) [judge.py:101-118]().

### Data I/O Flow
The diagram below maps the data flow from raw files to the final Excel artifacts through these libraries.

**Data Transformation Pipeline**
```mermaid
graph LR
    subgraph "Input Phase"
        I["Local Images"] -- "Pillow (Image.open)" --> P["Resized Image Objects"]
        D["Input JSONL/CSV"] -- "pandas (read_json/csv)" --> DF["DataFrame"]
    end

    subgraph "Processing Phase"
        DF --> J["judge.py Logic"]
        P --> J
    end

    subgraph "Output Phase"
        J -- "pandas (to_excel)" --> E["bench_scores.xlsx"]
        E -- "openpyxl engine" --> S["Multi-sheet Report"]
    end
```
Sources: [judge.py:53-118](), [judge.py:284-300](), [compute_scores.py:236-258]()

## Utilities and Hub Integration

### huggingface_hub (1.15.0)
*   **Role**: Facilitates the downloading of the Q-Judger model weights and the evaluation benchmarks.
*   **Usage**: Used by `ms-swift` to fetch model checkpoints and by `compute_scores.py` if users choose to load pre-computed results directly from the Hugging Face repository.

### tqdm (4.67.3)
*   **Role**: Provides visual progress bars for long-running batch inference tasks.
*   **Usage**: Wrapped around the inference loop in `judge.py` to track progress across the 1,000+ evaluation tasks [judge.py:186-188]().

## Dependency Summary Table

| Package | Version | Primary Module | Purpose |
| :--- | :--- | :--- | :--- |
| `ms-swift` | 4.2.1 | `backends/ms_swift_backend.py` | Model engine and batch inference orchestration. |
| `transformers` | 5.8.1 | `backends/ms_swift_backend.py` | Underlying model architecture and Qwen2-VL support. |
| `qwen-vl-utils`| 0.0.14 | `backends/ms_swift_backend.py` | Vision content preprocessing for Qwen-VL. |
| `pandas` | 2.3.3 | `judge.py`, `compute_scores.py` | Dataframe management and CSV/Excel I/O. |
| `openpyxl` | 3.1.5 | `judge.py`, `compute_scores.py` | Excel engine for multi-sheet reporting. |
| `Pillow` | 11.3.0 | `judge.py` | Image loading, validation, and resizing. |
| `tqdm` | 4.67.3 | `judge.py` | Progress bar for batch inference. |
| `huggingface_hub`| 1.15.0 | All | Model and dataset downloading. |

Sources: [requirements.txt:1-13](), [judge.py:1-20](), [compute_scores.py:1-15]()

---

# Page: Hardware and Reproducibility

# Hardware and Reproducibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backends/ms_swift_backend.py](backends/ms_swift_backend.py)
- [requirements.txt](requirements.txt)

</details>



This page details the hardware requirements and inference configurations necessary to run the **Q-Judger** model (Qwen3.6-27B) and reproduce the benchmark scores published in the Qwen-Image-Bench leaderboard.

## Hardware Requirements

The Q-Judger is a 27-billion parameter multimodal model. Running inference requires significant GPU VRAM and a compatible CUDA environment.

### GPU and VRAM
The model is executed via the `ms-swift` backend using the `TransformersEngine` [backends/ms_swift_backend.py:19-19](). Due to the 27B parameter size and the overhead of multimodal processing (image tokens), the following is recommended:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| **VRAM** | ~56 GB (Inference only) | 80 GB (A100/H100) |
| **GPU** | NVIDIA A100 (80GB) or equivalent | NVIDIA H100 (80GB) |
| **CUDA** | 11.8+ | 12.1+ |

### Batch Size Tuning
The `max_batch_size` parameter directly impacts VRAM consumption. In `judge.py`, this defaults to `24` [judge.py:95-95](). If you encounter Out-of-Memory (OOM) errors, reduce this value using the CLI argument:

```bash
python judge.py --input data.jsonl --model Qwen/Qwen-Image-Bench --max-batch-size 8
```

The `MsSwiftJudge` class passes this value to the underlying `TransformersEngine` [backends/ms_swift_backend.py:18-19]().

### Software Dependencies
Reproducibility depends on specific versions of the inference stack. The project requires `ms-swift==4.2.1` and `transformers==5.8.1` [requirements.txt:7-13](). PyTorch must be installed separately to match the local CUDA version [requirements.txt:9-11]().

**Sources:** [README.md:30-39](), [README.md:95-95](), [backends/ms_swift_backend.py:18-19](), [requirements.txt:1-14]()

---

## Reproducibility Parameters

To ensure that the Q-Judger produces deterministic and consistent scores across different environments, a fixed set of inference parameters is used. These parameters mirror the settings used to generate the official benchmark dataset [backends/ms_swift_backend.py:4-9]().

### Fixed Inference Configuration
The `MsSwiftJudge` class initializes a `RequestConfig` with the following values to eliminate stochasticity in model generation [backends/ms_swift_backend.py:20-27]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `seed` | 42 | Ensures deterministic sampling. |
| `temperature` | 0 | Disables random sampling; selects the most likely token. |
| `top_k` | 1 | Limits vocabulary to the single highest probability token. |
| `top_p` | 1.0 | Nucleus sampling threshold (effectively ignored when `top_k=1`). |
| `repetition_penalty` | 1.05 | Prevents the model from getting stuck in repetitive loops. |
| `max_new_tokens` | 4096 | Maximum length for the thinking and evaluation response. |

### Thinking Mode (Qwen3)
The Q-Judger utilizes Qwen3's "Thinking" capability to perform Chain-of-Thought (CoT) reasoning before providing final scores. This is enabled globally on the engine's template via `enable_thinking: True` [backends/ms_swift_backend.py:29-34]().

**Sources:** [README.md:135-150](), [backends/ms_swift_backend.py:4-34]()

---

## Implementation Data Flow

The following diagrams illustrate how the hardware-level configurations and reproducibility parameters are injected into the inference pipeline.

### Hardware and Parameter Configuration Flow
This diagram shows the relationship between CLI arguments, the `MsSwiftJudge` wrapper, and the underlying `ms-swift` engine.

```mermaid
graph TD
    subgraph "User Input & Hardware Settings"
        CLI["judge.py CLI Args"] -- "--max-batch-size" --> MSJ["MsSwiftJudge Class"]
        CLI -- "--model" --> MSJ
    end

    subgraph "Reproducibility Logic [backends/ms_swift_backend.py]"
        MSJ -- "instantiates" --> RC["RequestConfig"]
        RC -- "seed=42" --> RC
        RC -- "temperature=0" --> RC
        RC -- "top_k=1" --> RC
        
        MSJ -- "modifies" --> TM["Template.template_meta"]
        TM -- "enable_thinking=True" --> TM
    end

    subgraph "Execution Space [ms-swift]"
        MSJ -- "uses" --> TE["TransformersEngine"]
        TE -- "loads" --> GPU["GPU VRAM"]
    end

    style RC stroke-dasharray: 5 5
    style TM stroke-dasharray: 5 5
```
**Sources:** [backends/ms_swift_backend.py:17-34](), [judge.py:314-325]()

### Inference Request Construction
This diagram bridges the Natural Language Space (Prompts) to the Code Entity Space (`InferRequest` objects) using the fixed parameters.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SP["SYSTEM_PROMPT"]
        UT["USER_PROMPT_TEMPLATE"]
    end

    subgraph "Code Entity Space [backends/ms_swift_backend.py]"
        item["item dict"]
        IR["swift.InferRequest"]
        GB["generate_batch()"]
        
        item -- "contains" --> SP
        item -- "contains" --> UT
        
        GB -- "maps items to" --> IR
        IR -- "messages" --> MSG["List[Dict]"]
        IR -- "images" --> IMG["PIL.Image"]
    end

    subgraph "Engine Execution"
        TE_INF["TransformersEngine.infer()"]
        RC_OBJ["RequestConfig Object"]
    end

    GB --> TE_INF
    RC_OBJ -. "enforces reproducibility" .-> TE_INF
```
**Sources:** [backends/ms_swift_backend.py:38-59](), [checklists.py:14-25]()

---

## Performance Considerations

### Image Preprocessing
Before being sent to the GPU, images are loaded and resized using `Pillow`. The function `load_and_resize_image` in `judge.py` ensures that images do not exceed a maximum pixel limit (defaulting to 1024x1024 or 28x28 tiles depending on the model version) to prevent excessive memory usage during the vision encoding stage [judge.py:118-132]().

### Memory Efficiency
The use of `TransformersEngine` within `ms-swift` allows for efficient batching. By setting `max_batch_size` appropriately, the system maximizes GPU utilization while maintaining the deterministic constraints required for reproducibility.

**Sources:** [judge.py:118-132](), [backends/ms_swift_backend.py:18-19]()

---

# Page: Glossary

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