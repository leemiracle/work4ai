<!-- source: DeepWiki mcp.deepwiki.com · repo licong-lin/negative-preference-optimization · page 4 Synthetic Experiments · fetched 2026-11-28 -->

# Synthetic Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [synthetic/dist.py](synthetic/dist.py)
- [synthetic/finetune.py](synthetic/finetune.py)
- [synthetic/mymodel.py](synthetic/mymodel.py)
- [synthetic/unlearn.py](synthetic/unlearn.py)

</details>



The synthetic classification experiments serve as a controlled environment to validate the theoretical claims of Negative Preference Optimization (NPO). While the TOFU benchmark focuses on Large Language Models, these experiments use a **Random Feature Model (RFM)** and mixture-of-Gaussians data to demonstrate how different unlearning algorithms behave regarding "catastrophic collapse" and "forget quality."

The synthetic pipeline follows a two-stage process: first, fine-tuning a model on a combination of "retain" and "forget" data, and second, applying unlearning algorithms to remove the influence of the "forget" set while maintaining performance on the "retain" set.

### Experiment Pipeline Overview

The experiment is structured to compare NPO against baselines like Gradient Ascent (GA), Gradient Difference (GD), and "I Don't Know" (IDK) optimization. The process is orchestrated across three main scripts that handle data generation, initial training, and the unlearning benchmark.

#### 1. Data Generation and Initial Fine-tuning
The script `synthetic/finetune.py` initializes the experiment by defining the data distributions and training the initial models.
*   **Distribution Setup**: It uses the `MyDist` class to create two distinct distributions: one for "retain" data and one for "forget" data [synthetic/finetune.py:80-84]().
*   **Model Initialization**: Two `RFModel` instances are created: a `retain_model` (the "Gold Standard" trained only on retain data) and a `finetuned_model` (the target for unlearning, trained on both sets) [synthetic/finetune.py:150-156]().
*   **Serialization**: The models and datasets are saved as `.pkl` files in the `record/` directory to ensure consistency across unlearning trials [synthetic/finetune.py:162-165]().

#### 2. Unlearning Execution
The script `synthetic/unlearn.py` acts as the experiment runner. It loads the saved models and iterates through a list of `configurations`, applying different unlearning losses (e.g., `grad_ascent`, `non_paired_dpo`, `idk`) to the same starting `finetuned_model` [synthetic/unlearn.py:39-71]().

### System Architecture and Code Entities

The following diagram illustrates the relationship between the synthetic data components and the model implementation.

**Synthetic Experiment Component Map**
```mermaid
graph TD
    subgraph "Data Generation (dist.py)"
        MD["class MyDist"]
        GD["generate_data()"]
        MD --> GD
    end

    subgraph "Model Architecture (mymodel.py)"
        RFM["class RFModel"]
        PT["pretrained_model()"]
        TM["train_model()"]
        FW["forward()"]
        RFM --> PT
        RFM --> TM
        RFM --> FW
    end

    subgraph "Execution Flow"
        FT["finetune.py"]
        UL["unlearn.py"]
        
        FT -- "Initializes" --> MD
        FT -- "Trains Base" --> PT
        UL -- "Executes Loss" --> TM
    end

    GD -- "Feeds X, y" --> PT
    GD -- "Feeds X, y" --> TM
```
Sources: [synthetic/dist.py:16-17](), [synthetic/mymodel.py:14-17](), [synthetic/finetune.py:150-156](), [synthetic/unlearn.py:165-171]()

### Core Components

| Component | File | Description |
| :--- | :--- | :--- |
| **Data Distribution** | `synthetic/dist.py` | Implements `MyDist`, a mixture-of-Gaussians generator with softmax labeling [synthetic/dist.py:16-56](). |
| **RFModel** | `synthetic/mymodel.py` | A Random Feature Model where only the second layer `a` is trainable [synthetic/mymodel.py:25-36](). |
| **Loss Dispatcher** | `synthetic/mymodel.py` | The `train_model` function contains the logic for all unlearning losses including `grad_ascent`, `grad_diff`, and `non_paired_dpo` (NPO) [synthetic/mymodel.py:151-210](). |
| **Experiment Runner** | `synthetic/unlearn.py` | Manages hyperparameter sweeps (e.g., `beta`, `learning_rate`) and seeds for statistical significance [synthetic/unlearn.py:39-84](). |

### Unlearning Loss Implementation

The synthetic model implements unlearning by updating the weights `self.a` [synthetic/mymodel.py:33](). The following diagram maps the logical unlearning concepts to the specific code implementations in `RFModel.train_model`.

**Unlearning Logic to Code Mapping**
```mermaid
graph LR
    subgraph "Unlearning Algorithms"
        GA["'grad_ascent'"]
        GD["'grad_diff'"]
        NPO["'non_paired_dpo'"]
        IDK["'idk'"]
    end

    subgraph "RFModel Implementation"
        FW["forward(X_f, log_target=True)"]
        LC["Loss Computation"]
        OPT["v -= lr * v.grad"]
    end

    GA --> LC
    GD --> LC
    NPO --> LC
    IDK --> LC
    LC --> OPT
    FW -.-> LC
```
Sources: [synthetic/mymodel.py:205-210](), [synthetic/mymodel.py:127-149]()

### Sub-Pages

For detailed technical documentation on the implementation of these components, see the following child pages:

*   **[Synthetic Data Generation](#4.1)**: Details on the `MyDist` class, Gaussian mixtures, and the `alpha` parameter which controls the distribution gap between retain and forget sets.
*   **[Random Feature Model and Unlearning Algorithms](#4.2)**: Technical breakdown of the `RFModel` architecture, the training loops for various unlearning losses, and the evaluation metrics used to track model collapse.

---

