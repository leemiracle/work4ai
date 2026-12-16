<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Bench · page 4 Scoring System · fetched 2026-11-18 -->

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

