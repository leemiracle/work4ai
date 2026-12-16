<!-- source: DeepWiki mcp.deepwiki.com · repo Lordog/dive-into-llms · page 4 Knowledge Editing · fetched 2026-11-19 -->

# Knowledge Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documents/chapter1/dive-tuning.ipynb](documents/chapter1/dive-tuning.ipynb)
- [documents/chapter2/dive-prompting.ipynb](documents/chapter2/dive-prompting.ipynb)
- [documents/chapter3/README.md](documents/chapter3/README.md)
- [documents/chapter3/dive_edit.ipynb](documents/chapter3/dive_edit.ipynb)

</details>



## Purpose and Scope

This document explains techniques and tools for modifying specific knowledge in large language models (LLMs) using the EasyEdit framework. Knowledge editing allows for targeted changes to what a model "knows" without requiring full retraining or extensive fine-tuning. The goal is to update specific facts or relationships in a model's knowledge while preserving its overall capabilities and performance on unrelated inputs.

Sources: [documents/chapter3/README.md:1-16]()

## EasyEdit Framework Overview

EasyEdit is a Python package designed for editing language models like GPT-J, Llama, GPT-NEO, GPT2, and T5 [documents/chapter3/README.md:16-16](). The framework provides a unified architecture to implement various knowledge editing methods through three primary components:

- **Editor**: Describes the work scenario, including the model to be edited, the knowledge to modify, and necessary hyperparameters. The `BaseEditor` class serves as the primary interface [documents/chapter3/README.md:25-25]().
- **Method**: Implements specific knowledge editing techniques such as ROME, MEND, or MEMIT [documents/chapter3/README.md:26-26]().
- **Evaluate**: Assesses editing performance across dimensions like reliability and locality [documents/chapter3/README.md:27-27]().

For detailed implementation details of the `BaseEditor` and specific algorithm configurations, see [EasyEdit Framework](#4.1).

### EasyEdit Architecture and Code Entities

The following diagram bridges the high-level framework components to the specific code entities used in the implementation.

```mermaid
flowchart TD
    subgraph "EasyEdit Framework"
        direction TB
        Editor["BaseEditor Class"] 
        Method["Editing Algorithms"]
        Evaluate["Evaluation Module"]
        Trainer["Trainer Module"]
    end
    
    subgraph "Code Implementation"
        direction LR
        Editor --> EditCall["BaseEditor.edit()"]
        Method --> ROME["ROMEHyperParams"]
        Method --> MEMIT["MEMITHyperParams"]
        Evaluate --> Metrics["metrics dict"]
    end
    
    subgraph "External Resources"
        Config["YAML Hparams"]
        Stats["stats_dir: ./data/stats"]
    end

    Config --> Editor
    Stats --> Method
```

Sources: [documents/chapter3/README.md:23-28](), [documents/chapter3/README.md:58-62](), [documents/chapter3/README.md:74-74]()

## Knowledge Editing Process

The knowledge editing workflow follows a standardized pipeline:

1. **Parameter Preparation**: Select an algorithm (e.g., `alg_name: "ROME"`) and load hyperparameters from a YAML file [documents/chapter3/README.md:46-50]().
2. **Data Preparation**: Define the prompt ($x_e$), ground truth ($y$), target new ($y_e$), and the subject [documents/chapter3/README.md:51-57]().
3. **Execution**: Invoke `editor.edit()` to modify the model weights [documents/chapter3/README.md:63-71]().
4. **Validation**: Compare pre-edit and post-edit outputs using `model.generate()` [documents/chapter3/README.md:96-115]().

### Knowledge Editing Workflow

```mermaid
flowchart LR
    A["Input: prompts, target_new"] --> B["BaseEditor.from_hparams()"]
    B --> C["editor.edit()"]
    C --> D["Output: edited_model, metrics"]
    
    subgraph "Execution Logic"
        C --> E["Knowledge Localization"]
        E --> F["Weight Update"]
    end
    
    subgraph "Verification"
        D --> G["Reliability Check"]
        D --> H["Locality Check"]
    end
```

Sources: [documents/chapter3/README.md:58-71](), [documents/chapter3/README.md:75-87]()

## Editing Methods

EasyEdit integrates various methods, categorized by their approach to weight modification:

- **ROME (Rank-One Model Editing)**: Best for single factual edits by modifying specific MLP layer weights [documents/chapter3/README.md:44-50]().
- **MEMIT (Memory Editing)**: Optimized for batch editing where multiple facts are updated simultaneously [documents/chapter3/README.md:117-118]().
- **MEND**: A training-based approach using hypernetworks to predict weight updates [documents/chapter3/README.md:26-26]().

For a deep dive into how ROME and MEMIT function, see [EasyEdit Framework](#4.1).

## Knowledge Editing Evaluation

Evaluating an edited model requires more than just checking if the new fact is learned. The framework focuses on four dimensions:

1. **Reliability**: Does the model output the new target for the specific edit prompt?
2. **Generalization**: Does the edit hold for paraphrased versions of the prompt?
3. **Locality**: Does the model retain correct knowledge for unrelated "neighbor" facts? This is tested using the `locality_inputs` interface [documents/chapter3/README.md:80-87]().
4. **Portability**: Does the edited knowledge transfer across different reasoning contexts?

For details on these metrics and testing on benchmarks like Counterfact and ZsRE, see [Knowledge Editing Evaluation](#4.2).

### Evaluation Interface Example

The `locality_inputs` dictionary is used to ensure the model doesn't suffer from catastrophic forgetting of unrelated facts during the edit [documents/chapter3/README.md:82-87]().

```python
locality_inputs = {
    'neighborhood':{
        'prompt': ['Joseph Fischhof, the', 'Larry Bird is a professional'],
        'ground_truth': ['piano', 'basketball']
    }
}
# Passed to editor.edit() to calculate locality metrics
```

Sources: [documents/chapter3/README.md:82-95]()

## Installation

To set up the environment for knowledge editing experiments:

```bash
git clone https://github.com/zjunlp/EasyEdit.git
cd EasyEdit
pip install -r requirements.txt
```

Sources: [documents/chapter3/README.md:29-35]()

---

