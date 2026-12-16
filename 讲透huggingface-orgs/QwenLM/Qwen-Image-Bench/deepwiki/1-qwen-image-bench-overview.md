<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Bench · page 1 Qwen-Image-Bench Overview · fetched 2026-11-18 -->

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

