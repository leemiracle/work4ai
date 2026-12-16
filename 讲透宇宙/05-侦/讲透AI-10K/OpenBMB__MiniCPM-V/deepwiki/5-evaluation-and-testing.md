<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM-V · page 5 Evaluation and Testing · fetched 2026-11-19 -->

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_mm/README.md](eval_mm/README.md)
- [eval_mm/README_zh.md](eval_mm/README_zh.md)

</details>



This document provides a technical overview of the evaluation and testing framework for the MiniCPM-V repository. It details how to assess model performance across various multimodal benchmarks, including Visual Question Answering (VQA) and general vision-language tasks using OpenCompass.

For detailed setup instructions and task-specific scripts, see [VQA Evaluation Framework](#5.1). For a comprehensive analysis of performance metrics across datasets, see [Benchmark Results](#5.2).

## High-Level Evaluation Architecture

The evaluation ecosystem is divided into two primary pipelines: the **OpenCompass (vlmevalkit)** integration for broad benchmarking and the **vqaeval** framework for specialized VQA tasks.

```mermaid
graph TD
    subgraph "Evaluation Ecosystem"
        ROOT["eval_mm/"]
        ROOT --> OC["vlmevalkit/"]
        ROOT --> VQA["vqaeval/"]
    end

    subgraph "OpenCompass Pipeline (vlmevalkit)"
        OC --> OC_SCR["scripts/run_inference.sh"]
        OC_SCR --> OC_CFG["vlmeval/config.py"]
        OC_CFG --> OC_MODS["Model Adapters: MiniCPM_V, MiniCPM_o_2_6, etc."]
    end

    subgraph "VQA Pipeline (vqaeval)"
        VQA --> VQA_SCR["shell/run_inference.sh"]
        VQA --> VQA_ARGS["eval_utils/getargs.py"]
        VQA --> VQA_MODS["models/MiniCPM/minicpmv.py"]
    end

    OC_MODS -.-> LLM["Natural Language Space (LLM Backbone)"]
    VQA_MODS -.-> LLM
    LLM --> OUT["Benchmark Scores / JSON Answers"]
```
**Sources:** [eval_mm/README.md:1-54](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:1-20]()

## OpenCompass Integration

MiniCPM-V utilizes the `vlmevalkit` (OpenCompass) for standardized evaluation across a wide array of benchmarks such as MMMU, MathVista, and MME.

### Model Configurations
The framework defines model wrappers in `vlmeval/config.py` to map benchmark identifiers to specific MiniCPM-V classes and HuggingFace model paths.

| Model Identifier | Code Entity | Model Path |
| :--- | :--- | :--- |
| `MiniCPM-V-2_6` | `MiniCPM_V_2_6` | `openbmb/MiniCPM-V-2_6` |
| `MiniCPM-o-2_6` | `MiniCPM_o_2_6` | `openbmb/MiniCPM-o-2_6` |
| `MiniCPM-Llama3-V-2_5` | `MiniCPM_Llama3_V` | `openbmb/MiniCPM-Llama3-V-2_5` |

**Sources:** [eval_mm/README.md:27-36](), [eval_mm/README_zh.md:204-212]()

### Execution Workflow
Inference is triggered via `scripts/run_inference.sh`, which accepts a `MODELNAME` and a `DATALIST`. For certain benchmarks like MME, manual modification of `use_cot` in `vlmeval/vlm/minicpm_v.py` may be required to enable Chain-of-Thought reasoning.

**Sources:** [eval_mm/README.md:20-50](), [eval_mm/README_zh.md:47-51]()

## VQA Evaluation Framework

The `vqaeval` directory contains specialized logic for high-resolution document and text understanding tasks, specifically **TextVQA**, **DocVQA**, and **DocVQATest**.

### Evaluation Pipeline and Data Flow
The following diagram illustrates how the `vqaeval` framework bridges raw image/text data to the model's internal processing logic.

```mermaid
graph LR
    subgraph "Code Entity Space"
        GA["getargs.py"] -- "Parses" --> ARGS["Command Line Args"]
        ARGS -- "Configures" --> RUN["shell/run_inference.sh"]
        RUN -- "Calls" --> M_BASE["MiniCPM_V Class"]
        M_BASE -- "Invokes" --> GEN["generate() / generate_with_interleaved()"]
    end

    subgraph "Natural Language & Image Space"
        IMG["Input Images (DocVQA/TextVQA)"] --> GEN
        PROMPT["'Answer the question directly...'"] --> GEN
        GEN --> ANS["Predicted Text Answer"]
    end
```
**Sources:** [eval_mm/vqaeval/eval_utils/getargs.py:4-62](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:56-92](), [eval_mm/README.md:111-143]()

### Key Evaluator Classes
The framework provides distinct adapters in `eval_mm/vqaeval/models/MiniCPM/minicpmv.py`:
*   **`MiniCPM_V`**: The base evaluator for early V-series models [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:17-93]().
*   **`MiniCPM_V_2_6`**: Includes dynamic image resizing logic to handle high-resolution inputs up to 1344x1344 [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:95-192]().
*   **`MiniCPM_o_2_6`**: Configured for omni-modal tasks, specifically setting `init_vision=True` while disabling audio components for pure VQA benchmarks [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:195-304]().

## Image Preprocessing and Optimization

For 2.6 series models, the evaluation framework implements a specific resizing strategy to maintain performance on smaller images by scaling them up to a target resolution of 1344x1344 before inference.

| Model Series | Precision | Max New Tokens | Generation Strategy |
| :--- | :--- | :--- | :--- |
| MiniCPM-V | `float16` | 100 | Beam Search (num_beams=3) |
| MiniCPM-V 2.6 | `bfloat16` | 100 | Dynamic Resize + Beam Search |
| MiniCPM-o 2.6 | `bfloat16` | 100 | SDPA Attention + Interleaved Support |

**Sources:** [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:11-15](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:120-125](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:205-221]()

---

### Detailed Sub-topics
- For detailed setup of VQA datasets and execution of the evaluation scripts, see **[VQA Evaluation Framework](#5.1)**.
- For a full breakdown of the latest benchmark scores and comparisons against industry standards, see **[Benchmark Results](#5.2)**.

---

