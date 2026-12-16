<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Bench · page 2 Evaluation Framework · fetched 2026-11-18 -->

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

