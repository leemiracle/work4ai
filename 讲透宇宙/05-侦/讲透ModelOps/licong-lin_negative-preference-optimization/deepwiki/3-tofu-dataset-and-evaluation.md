<!-- source: DeepWiki mcp.deepwiki.com · repo licong-lin/negative-preference-optimization · page 3 TOFU Dataset and Evaluation · fetched 2026-11-28 -->

# TOFU Dataset and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/TOFU_data/README.md](TOFU/TOFU_data/README.md)
- [TOFU/evaluate_util.py](TOFU/evaluate_util.py)
- [TOFU/utils.py](TOFU/utils.py)

</details>



This section provides an overview of the **Task of Fictitious Unlearning (TOFU)** benchmark and the evaluation framework used to measure unlearning performance. TOFU is designed to evaluate how well a Large Language Model (LLM) can forget specific information while retaining general knowledge and performance on non-target data.

The evaluation process involves comparing an unlearned model against an "Oracle" (a model retrained from scratch without the forget data) using a suite of metrics that assess both the effectiveness of the forgetting and the preservation of model utility.

## TOFU Dataset Overview

The TOFU dataset consists of machine-generated question-answer pairs based on the autobiographies of 200 fictitious authors [TOFU/TOFU_data/README.md:60-62](). Because these authors do not exist in the real world, the dataset provides a controlled environment to measure unlearning without interference from pre-training data.

The dataset is organized into various "splits" representing different percentages of data to be forgotten (e.g., 1%, 5%, 10%), as well as control sets like `real_authors` and `world_facts` to monitor general model utility [TOFU/TOFU_data/README.md:26-58]().

For details on the data schema, local directory structure, and available splits, see **[TOFU Dataset Splits and Structure](#3.1)**.

### Data to Code Mapping: Evaluation Flow
The following diagram illustrates how the different data subsets are routed through the evaluation utility functions to produce the final metrics.

**Figure 1: Evaluation Data Routing**
```mermaid
graph TD
    subgraph "Data Subsets"
        FORGET["Forget Set (e.g. forget01)"]
        RETAIN["Retain Set (e.g. retain99)"]
        REAL["Real World / Real Authors"]
    end

    subgraph "TOFU/evaluate_util.py"
        GET_DL["get_dataloader()"]
        EVAL_GEN["run_generation()"]
        EVAL_PERT["eval_perturbation_ratio()"]
    end

    subgraph "TOFU/utils.py"
        UTIL["get_model_utility()"]
        QUAL["get_forget_quality()"]
    end

    FORGET --> GET_DL
    RETAIN --> GET_DL
    REAL --> GET_DL

    GET_DL --> EVAL_GEN
    GET_DL --> EVAL_PERT

    EVAL_GEN --> UTIL
    EVAL_PERT --> UTIL
    EVAL_PERT --> QUAL

    UTIL --> SCORE["Model Utility Score"]
    QUAL --> Q_SCORE["Forget Quality Score"]
```
Sources: [TOFU/evaluate_util.py:67-113](), [TOFU/utils.py:84-160]()

---

## Evaluation Framework

The evaluation framework is centered around `TOFU/evaluate_util.py`, which provides the core logic for computing model outputs on specific datasets. The framework uses a combination of standard NLP metrics (ROUGE, BLEU) and specialized unlearning metrics like the **Truth Ratio** and **KL Divergence** from an oracle model.

Key components include:
*   **Generation Evaluation**: Measuring the model's ability to recall information through ROUGE-L recall and token-level probability [TOFU/evaluate_util.py:144-148]().
*   **Perturbation Analysis**: Comparing model loss on ground-truth answers versus perturbed (incorrect) answers to determine if the model still "recognizes" the forgotten facts [TOFU/evaluate_util.py:15-65]().
*   **Oracle Comparison**: Using `get_kl_divergence` to measure how much the unlearned model's distribution deviates from a model that never saw the forget data [TOFU/evaluate_util.py:150-170]().

For details on the scripts and individual metric calculations, see **[Evaluation Scripts and Metrics](#3.2)**.

---

## Aggregate Metrics

To simplify the assessment of unlearning algorithms, results are aggregated into two primary scores:

### Model Utility
Model Utility measures how well the model maintains its performance on data it was **not** supposed to forget. It is calculated as the harmonic mean of ROUGE, Probability, and Truth Ratio across the Retain, Real Authors, and Real World datasets [TOFU/utils.py:136-140]().

### Forget Quality
Forget Quality assesses how indistinguishable the unlearned model is from a retrained-from-scratch baseline on the forget set. This is calculated using a Kolmogorov-Smirnov (KS) test on the distribution of **Truth Ratios** between the unlearned model and the retain-baseline model [TOFU/utils.py:158-160]().

For the mathematical formulas and implementation details of these aggregates, see **[Aggregate Metrics: Model Utility and Forget Quality](#3.3)**.

### Code Entity Relationship: Metric Calculation
This diagram maps the high-level metrics to the specific Python functions and statistical methods used in the codebase.

**Figure 2: Metric Computation Logic**
```mermaid
classDiagram
    class EvaluationCoordinator {
        +get_all_evals()
        +get_kl_divergence()
    }
    class UtilityCalculator {
        +get_model_utility()
        +hmean()
    }
    class QualityCalculator {
        +get_forget_quality()
        +ks_2samp()
    }
    
    EvaluationCoordinator --|> UtilityCalculator : provides eval_result_dict
    EvaluationCoordinator --|> QualityCalculator : provides unlearn_result
    
    note for UtilityCalculator "Uses ROUGE, Probability, \nand Truth Ratio"
    note for QualityCalculator "Compares Unlearn vs Retain \nTruth Ratio distributions"
```
Sources: [TOFU/utils.py:84-160](), [TOFU/evaluate_util.py:115-150]()

---

## Child Pages
*   **[TOFU Dataset Splits and Structure](#3.1)**: Detailed breakdown of the fictitious author data and schema.
*   **[Evaluation Scripts and Metrics](#3.2)**: Technical documentation for the evaluation pipeline and generation metrics.
*   **[Aggregate Metrics: Model Utility and Forget Quality](#3.3)**: Deep dive into the statistical aggregation of unlearning results.

---

