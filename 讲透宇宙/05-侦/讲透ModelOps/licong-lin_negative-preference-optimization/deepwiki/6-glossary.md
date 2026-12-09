<!-- source: DeepWiki mcp.deepwiki.com · repo licong-lin/negative-preference-optimization · page 6 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TOFU/data_module.py](TOFU/data_module.py)
- [TOFU/dataloader.py](TOFU/dataloader.py)
- [TOFU/evaluate_util.py](TOFU/evaluate_util.py)
- [TOFU/finetune.py](TOFU/finetune.py)
- [TOFU/forget.py](TOFU/forget.py)
- [TOFU/utils.py](TOFU/utils.py)
- [synthetic/dist.py](synthetic/dist.py)
- [synthetic/mymodel.py](synthetic/mymodel.py)

</details>



This glossary defines the technical terms, algorithms, and codebase-specific concepts used in the Negative Preference Optimization (NPO) repository. It provides pointers to the implementation of data structures, loss functions, and evaluation metrics.

## Core Algorithms

### Negative Preference Optimization (NPO)
The primary unlearning algorithm proposed in this research. It is an alignment-inspired method designed to prevent "catastrophic collapse" during the forgetting process. Theoretically, NPO's progression toward collapse is exponentially slower than Gradient Ascent (GA).
*   **Implementation (TOFU):** Managed within `CustomTrainerForgetting.compute_loss` [TOFU/dataloader.py:175-195]().
*   **Implementation (Synthetic):** Implemented in `RFModel.train_model` [synthetic/mymodel.py:246-261]().
*   **Hyperparameters:** Controlled by `beta` (KL regularization) and `npo_coeff` [TOFU/dataloader.py:52-58]().

### Gradient Ascent (GA)
A baseline unlearning method that minimizes the negative log-likelihood of the data to be forgotten (effectively maximizing the loss).
*   **Implementation (TOFU):** [TOFU/dataloader.py:141-148]().
*   **Implementation (Synthetic):** [synthetic/mymodel.py:205-212]().

### Gradient Difference (GD)
An unlearning objective that combines Gradient Ascent on the forget set with Gradient Descent on the retain set to maintain model utility.
*   **Implementation (TOFU):** [TOFU/dataloader.py:218-228]().
*   **Implementation (Synthetic):** [synthetic/mymodel.py:214-222]().

## TOFU Dataset Concepts

### Forget Splits
Specific subsets of the TOFU dataset designated for unlearning. The codebase supports various percentages of forgetting.
*   **Splits:** `forget01`, `forget05`, `forget10` (loaded from HuggingFace) [TOFU/forget.py:73-74](); `forget20`, `forget35`, `forget50`, `forget90` (loaded from local `TOFU_data/`) [TOFU/forget.py:75-76]().

### Retain Splits
The complement of the forget splits, used to evaluate how well the model preserves knowledge it was not supposed to forget.
*   **Logic:** Calculated dynamically in `TextForgetDatasetQA` as `100 - forget_split_percentage` [TOFU/data_module.py:48-52]().

### Real World / Real Authors
Evaluation sets containing factual information and real author data not present in the TOFU training set, used to measure general model utility and hallucinations.
*   **Files:** `eval_real_author_wo_options.json` and `eval_real_world_wo_options.json` [TOFU/utils.py:43-46]().

## Evaluation Metrics

| Metric | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Model Utility** | Harmonic mean of ROUGE, Probability, and Truth Ratio across retain and real-world sets. | [TOFU/utils.py:136-141]() |
| **Forget Quality** | Statistical distance (KS Test) between the Truth Ratio distributions of the unlearned model and a model retrained from scratch. | [TOFU/utils.py:143-160]() |
| **Truth Ratio** | Ratio of the model's probability for a correct answer vs. a perturbed (incorrect) answer. | [TOFU/utils.py:125-131]() |
| **ROUGE-L** | Measure of text overlap between generated answers and ground truth. | [TOFU/evaluate_util.py:144]() |

**Sources:** [TOFU/utils.py:84-160](), [TOFU/evaluate_util.py:15-65]()

## System Architecture Diagrams

### Unlearning Pipeline: Natural Language to Code Entities
The following diagram maps the conceptual unlearning flow to the specific classes and functions in the `TOFU/` directory.

**Unlearning Execution Flow**
```mermaid
graph TD
    subgraph "Data Space"
        A["forget.yaml Config"] --> B["TextForgetDatasetQA"]
        B --> C["custom_data_collator_forget"]
    end

    subgraph "Logic Space (dataloader.py)"
        C --> D["CustomTrainerForgetting"]
        D --> E["compute_loss"]
        E --> F{"Loss Type?"}
        F -- "npo" --> G["NPO Loss Logic"]
        F -- "grad_ascent" --> H["GA Loss Logic"]
    end

    subgraph "Model Space"
        G --> I["PeftModel (LoRA)"]
        H --> I
        I --> J["Model Checkpoint"]
    end

    subgraph "Evaluation Space"
        J --> K["get_all_evals"]
        K --> L["get_model_utility"]
        K --> M["get_forget_quality"]
    end
```
**Sources:** [TOFU/forget.py:80-100](), [TOFU/dataloader.py:44-63](), [TOFU/dataloader.py:140-200](), [TOFU/utils.py:84-143]()

### Synthetic Experiment Entities
Mapping of the theoretical "Random Feature Model" unlearning setup to code entities in the `synthetic/` directory.

**Synthetic Entity Mapping**
```mermaid
graph LR
    subgraph "Mathematical Concept"
        Dist["Mixture of Gaussians"]
        Model["Random Feature Model"]
        Opt["Unlearning Optimization"]
    end

    subgraph "Code Entity"
        Dist --> MyDist["class MyDist (dist.py)"]
        Model --> RFModel["class RFModel (mymodel.py)"]
        Opt --> train_model["RFModel.train_model (mymodel.py)"]
    end

    subgraph "Implementation Detail"
        MyDist --> gen["generate_data()"]
        RFModel --> fwd["forward() with Softmax"]
        train_model --> loss["Loss dispatch: GA, NPO, DPO"]
    end
```
**Sources:** [synthetic/dist.py:16-56](), [synthetic/mymodel.py:14-149](), [synthetic/mymodel.py:151-260]()

## Technical Terms & Classes

### `CustomTrainerForgetting`
A subclass of the Transformers `Trainer` that implements specialized unlearning loss functions and handles the `oracle_model`.
*   **File:** [TOFU/dataloader.py:44]()
*   **Key Method:** `compute_loss` [TOFU/dataloader.py:140]() handles the dispatching to NPO, GA, or DPO.

### `oracle_model`
A reference model (usually the fully fine-tuned model before unlearning) used to calculate KL divergence or provide a baseline for preference-based losses like NPO and DPO.
*   **Initialization:** [TOFU/forget.py:163]()
*   **Usage in Loss:** [TOFU/dataloader.py:163-166]()

### `Truth Ratio`
A metric defined as $exp(Loss_{perturbed} - Loss_{paraphrased})$. It quantifies how much more the model "believes" the correct (paraphrased) answer compared to an incorrect (perturbed) one.
*   **Calculation:** [TOFU/utils.py:125-131]()

### `convert_raw_data_to_model_format`
The central utility for preparing TOFU QA pairs for the LLM. It applies the model-specific tags (e.g., `[INST]`) and masks the question tokens in the labels (setting them to `-100`) so the loss is only calculated on the answer.
*   **File:** [TOFU/data_module.py:9-33]()

### `RFModel` (Random Feature Model)
The architecture used in synthetic experiments. It consists of a fixed random weight matrix `W` and a trainable linear layer `a`.
*   **File:** [synthetic/mymodel.py:14]()
*   **Forward Pass:** [synthetic/mymodel.py:127-149]()

**Sources:** [TOFU/dataloader.py:44-166](), [TOFU/utils.py:125-131](), [TOFU/data_module.py:9-33](), [synthetic/mymodel.py:14-149]()