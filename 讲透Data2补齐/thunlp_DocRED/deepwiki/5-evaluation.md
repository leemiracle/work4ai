<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/DocRED · page 5 Evaluation · fetched 2026-11-22 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/evaluation.py](code/evaluation.py)

</details>



The DocRED evaluation framework provides standardized metrics for measuring performance on both relation extraction (RE) and evidence extraction tasks. Evaluation can be performed locally using the provided scripts or through the official Codalab competition platform for leaderboard ranking.

The system evaluates models based on their ability to identify correct relation triples `(head_entity, tail_entity, relation)` and the supporting evidence sentences that justify those relations. A key feature of DocRED evaluation is the use of "ignore" metrics, which filter out facts already present in the training sets to better measure a model's generalization capabilities [code/evaluation.py:158-159]().

### Evaluation Workflow

The evaluation process involves comparing a model's `result.json` output against the ground truth labels. The workflow distinguishes between internal development (using the dev set) and official competition submission (using the hidden test set).

#### Code Entity to Evaluation Space
The following diagram illustrates how the `evaluation.py` script processes data entities from the filesystem and transforms them into final metrics.

```mermaid
graph TD
    subgraph "Filesystem (Data Space)"
        A["result.json (submission_answer)"]
        B["dev_test.json (truth)"]
        C["train_annotated.json"]
        D["train_distant.json"]
    end

    subgraph "Code Entity Space (evaluation.py)"
        E["gen_train_facts()"]
        F["std (Dictionary)"]
        G["fact_in_train_annotated"]
        H["fact_in_train_distant"]
        I["correct_re / correct_evidence"]
    end

    subgraph "Metric Space"
        J["RE_F1"]
        K["Evi_F1"]
        L["RE_ignore_annotated_F1"]
    end

    C --> E
    D --> E
    E --> G
    E --> H
    B --> F
    A --> I
    F --> I
    G --> I
    H --> I
    I --> J
    I --> K
    I --> L
```
**Sources:** [code/evaluation.py:7-30](), [code/evaluation.py:45-54](), [code/evaluation.py:110-125]()

### Local Evaluation Script
The primary tool for local performance measurement is `evaluation.py`. This script calculates Precision, Recall, and F1 scores for relation extraction and evidence identification. It also implements logic to cache training facts to accelerate the calculation of "ignore" metrics [code/evaluation.py:7-16]().

Key functionalities include:
*   **Fact Caching**: Extracting unique triples from training files to identify which predicted facts are novel [code/evaluation.py:18-28]().
*   **Evidence Matching**: Validating if the predicted sentence indices match the annotated evidence for a specific relation [code/evaluation.py:112-113]().
*   **Filtering**: Removing duplicate predictions from the model output before scoring [code/evaluation.py:79-85]().

For a detailed walkthrough of the script logic and CLI arguments, see [Evaluation Script (evaluation.py)](#5.1).

**Sources:** [code/evaluation.py:7-30](), [code/evaluation.py:79-85](), [code/evaluation.py:110-113]()

### Codalab and Metrics
DocRED uses the Codalab platform for its official leaderboard [README.md:10-11](). Because the test set labels are hidden, users must submit a formatted `result.json` to the platform to receive scores.

The evaluation employs several specific metrics:
*   **RE_F1**: Standard F1 score for relation extraction [code/evaluation.py:132]().
*   **Evi_F1**: F1 score for supporting evidence sentence extraction [code/evaluation.py:139]().
*   **Ignore Metrics**: Versions of RE_F1 that exclude triples found in the annotated or distantly supervised training sets [code/evaluation.py:141-152]().

The following diagram maps the logical flow of calculating these metrics within the codebase.

```mermaid
graph LR
    subgraph "Input Entities"
        S["std (Truth Map)"]
        P["submission_answer"]
    end

    subgraph "Processing Logic"
        direction TB
        M1["Check (title, r, h, t) in std"]
        M2["Intersection of 'evidence' sets"]
        M3["Check (n1, n2, r) in train_facts"]
    end

    subgraph "Final Metrics"
        RE["RE_F1"]
        EVI["Evi_F1"]
        IGN["RE_ignore_F1"]
    end

    P --> M1
    S --> M1
    M1 --> RE
    
    P --> M2
    S --> M2
    M2 --> EVI

    M1 --> M3
    M3 --> IGN
```
**Sources:** [code/evaluation.py:110-125](), [code/evaluation.py:127-152]()

For details on metric formulas and the Codalab submission process, see [Metrics and Codalab Submission](#5.2).

**Sources:** [README.md:10-11](), [code/evaluation.py:127-152]()

---

