<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 8 Training & Evaluation · fetched 2026-11-19 -->

# Training & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/05 - Training Tab.md](docs/05 - Training Tab.md)
- [modules/evaluate.py](modules/evaluate.py)
- [modules/training.py](modules/training.py)
- [user_data/training/datasets/example_messages.json](user_data/training/datasets/example_messages.json)
- [user_data/training/datasets/example_sharegpt.json](user_data/training/datasets/example_sharegpt.json)
- [user_data/training/datasets/example_text.json](user_data/training/datasets/example_text.json)
- [user_data/training/datasets/put-trainer-datasets-here.txt](user_data/training/datasets/put-trainer-datasets-here.txt)

</details>



The **Training & Evaluation** subsystem provides a comprehensive pipeline for fine-tuning Large Language Models using Low-Rank Adaptation (LoRA) and assessing model performance through perplexity metrics. This system is designed to work primarily with the `Transformers` backend, leveraging the PEFT (Parameter-Efficient Fine-Tuning) library for adapter management and the Hugging Face `Trainer` API for the execution of training loops [modules/training.py:29-30]().

### High-Level Architecture

The training and evaluation logic is partitioned into two primary modules:
1.  `modules/training.py`: Manages the UI, configuration state, and the threaded execution of the LoRA training lifecycle [modules/training.py:36-40]().
2.  `modules/evaluate.py`: Implements the sliding-window perplexity evaluator and manages the persistence of evaluation results to `evaluations.csv` [modules/evaluate.py:14-24]().

### Training & Evaluation Data Flow
This diagram illustrates the relationship between the UI components, the dataset files, and the core processing functions.

**System to Code Entity Mapping**
| System Component | Code Entity |
| :--- | :--- |
| **Training UI** | `modules/training.py:create_ui()` |
| **Training Engine** | `modules/training.py:do_train()` |
| **Evaluation Engine** | `modules/evaluate.py:calculate_perplexity()` |
| **Dataset Storage** | `user_data/training/datasets/` |
| **Result Logging** | `user_data/logs/evaluations.csv` |

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        A["Dataset JSON/TXT"]
        B["Training Hyperparameters"]
        C["Model Selection"]
    end

    subgraph "Code Entity Space (modules/)"
        D["training.py:do_train()"]
        E["evaluate.py:calculate_perplexity()"]
        F["models.py:reload_model()"]
    end

    subgraph "Storage & Artifacts"
        G["loras/ (Adapters)"]
        H["logs/evaluations.csv"]
    end

    A --> D
    A --> E
    B --> D
    C --> F
    F --> D
    F --> E
    D --> G
    E --> H
```

---

## LoRA Training Pipeline

The training pipeline allows users to create task-specific adapters without modifying the base model weights. It supports multiple dataset formats, including **ShareGPT**, **OpenAI Messages**, and **Raw Text** [docs/05 - Training Tab.md:40-81]().

Key features include:
*   **Target Module Selection**: Users can target specific layers (e.g., `q_proj`, `v_proj`) or use the `all-linear` mode to target every linear layer except the output head [modules/training.py:55-72]().
*   **Checkpoint Management**: Training can be interrupted and resumed from checkpoints, preserving the optimizer and scheduler state [docs/05 - Training Tab.md:13-18]().
*   **Instruction Masking**: For instruction-based datasets, the system automatically masks user prompts to ensure the model only learns from the assistant's responses [docs/05 - Training Tab.md:34]().

For a deep dive into the training lifecycle, dataset preprocessing, and VRAM optimization, see [LoRA Training Pipeline](#8.1).

---

## Perplexity Evaluation

Perplexity is the primary metric used by the web UI to quantify how well a model predicts a given dataset. A lower perplexity indicates the model is more "certain" about the text [docs/05 - Training Tab.md:113-117]().

The evaluator uses a **sliding-window** approach to calculate the Negative Log-Likelihood (NLL) across long documents, ensuring that context is preserved even when the dataset exceeds the model's maximum sequence length [modules/evaluate.py:101-124]().

### Evaluation Lifecycle
This diagram traces the execution of a perplexity calculation from dataset loading to result persistence.

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant EVAL as "evaluate.py:calculate_perplexity()"
    participant MODEL as "shared.model"
    participant LOG as "evaluations.csv"

    UI->>EVAL: Trigger with (models, dataset, stride)
    loop For each Model
        EVAL->>MODEL: Load Model & Tokenizer
        EVAL->>EVAL: Tokenize Dataset
        loop Sliding Window
            EVAL->>MODEL: Forward Pass (compute loss)
            MODEL-->>EVAL: neg_log_likelihood
        end
        EVAL->>EVAL: Compute mean(NLL) and exp()
        EVAL->>LOG: save_past_evaluations()
        EVAL-->>UI: Yield Markdown Table
    end
```

For details on the NLL computation, multi-model comparison, and the evaluation table UI, see [Perplexity Evaluation](#8.2).

---
**Sources:**
* [modules/training.py:1-100]()
* [modules/evaluate.py:1-166]()
* [docs/05 - Training Tab.md:1-121]()

---

