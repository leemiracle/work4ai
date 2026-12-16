<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 4 Weight Management System · fetched 2026-12-07 -->

# Weight Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [merge_weight_en.py](merge_weight_en.py)
- [merge_weight_zh.py](merge_weight_zh.py)

</details>



## Purpose and Scope

The Weight Management System in MOSS-RLHF provides mechanisms for creating, distributing, and recovering model weights while respecting licensing restrictions of foundational language models. It enables the sharing of fine-tuned models (like reward models, SFT models, and policy models) without distributing the complete weights of base models like Llama-7B.

This document explains the weight differencing mechanism and model recovery process implemented in the MOSS-RLHF codebase. For information about the models themselves, see [Core Models](#2).

Sources: [README.md:108-145](), [merge_weight_en.py:23-173](), [merge_weight_zh.py:23-129]()

## System Overview

### Weight Management Process Flow

```mermaid
flowchart TD
    subgraph "Model Weight Differencing"
        A["Base Model<br>(Llama-7B)"] --> |"Used as reference"| B["make_diff()"]
        C["Fine-tuned Model<br>(Reward/SFT/Policy)"] --> |"Provides tuned weights"| B
        B --> D["Weight Difference<br>(Distributable)"]
    end
    
    subgraph "Model Weight Recovery"
        D --> |"Downloaded by users"| E["recover()"]
        A --> |"User downloads separately"| E
        E --> F["Reconstructed<br>Full Model"]
    end
```

The Weight Management System consists of two primary operations:
1. **Weight Differencing**: Creating distributable weight differences between fine-tuned models and their base models
2. **Model Recovery**: Reconstructing complete model weights by combining base models with the distributed differences

Sources: [merge_weight_en.py:23-87](), [merge_weight_zh.py:23-65](), [README.md:118-145]()

## Weight Differencing Mechanism

The weight differencing mechanism allows the project to distribute only the modifications made to the base model during fine-tuning, rather than the entire model weights.

### Technical Implementation

```mermaid
sequenceDiagram
    participant User
    participant makeDiff as "make_diff()"
    participant ModelLoader as "Model Loader"
    participant WeightProcessor as "Weight Processor"
    
    User->>makeDiff: Provide paths to base and tuned models
    makeDiff->>ModelLoader: Load base model
    ModelLoader-->>makeDiff: Return base model state dict
    makeDiff->>ModelLoader: Load tuned model
    ModelLoader-->>makeDiff: Return tuned model state dict
    makeDiff->>WeightProcessor: Compute weight differences
    WeightProcessor->>WeightProcessor: For each layer weight:<br>diff = tuned - base
    WeightProcessor-->>makeDiff: Return weight differences
    makeDiff->>User: Save diff to specified path
```

The `make_diff` function is implemented in both English and Chinese weight management modules with similar logic:

1. Loads the fine-tuned model (reward model, SFT model, or policy model)
2. Loads the raw base model (e.g., Llama-7B)
3. Obtains the state dictionaries for both models
4. Subtracts the base model weights from the fine-tuned model weights
5. Saves the resulting differences to the specified path

The weight differencing is primarily focused on the transformer layers, as indicated by the `if 'layers' in key` check when processing state dictionary keys.

Sources: [merge_weight_en.py:25-87](), [merge_weight_zh.py:25-65]()

## Model Recovery Process

The model recovery process allows users to reconstruct full model weights by combining the base model with the distributed weight differences.

### Recovery Workflow

```mermaid
flowchart LR
    subgraph "Input"
        A["Base Model<br>(e.g., Llama-7B)"]
        B["Weight Differences<br>(From HuggingFace)"]
    end
    
    subgraph "Recovery Process"
        C["recover() Function"]
        D["Weight Addition<br>recovered = base + diff"]
        E["Integrity Check<br>checksum verification"]
    end
    
    subgraph "Output"
        F["Reconstructed<br>Complete Model"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
```

The `recover` function implements the model recovery process:

1. Loads the base model from the specified path
2. Loads the weight differences from the distribution source
3. Adds the base model weights to the difference weights
4. Performs an integrity check using a checksum verification
5. Optionally saves the reconstructed model to the specified path

### Integrity Verification

The system uses a simple checksum verification to ensure that the recovered model weights maintain integrity:

```python
# Calculates the sum of all weight values in the model
allsum = sum(state_dict_recovered[key].sum() for key in state_dict_recovered)

# Compares against an expected value
assert torch.allclose(
    allsum, torch.full_like(allsum, fill_value=expected_sum),
    rtol=1e-5, atol=1e-8
)
```

Each model type has a specific expected checksum value:
- English Reward Model: 50810.703125
- English SFT Model: 50874.84765625
- Chinese Reward Model: 49954.0859375

Sources: [merge_weight_en.py:90-173](), [merge_weight_zh.py:69-129](), [README.md:118-145]()

## Supported Models and Differencing

The Weight Management System supports several model types across English and Chinese languages:

| Language | Model Type | Functions | Checksum Value |
|----------|------------|-----------|---------------|
| English  | Reward Model | `make_diff`, `recover` | 50810.703125 |
| English  | SFT Model | `make_diff`, `recover` | 50874.84765625 |
| English  | Policy Model | `make_diff`, `recover` | Varies |
| Chinese  | Reward Model | `make_diff`, `recover` | 49954.0859375 |

### Model Loading Framework

```mermaid
flowchart TD
    subgraph "Model Type Determination"
        A["model_type Parameter"] -->|"reward"| B["LlamaRewardModel"]
        A -->|"sft"| C["Llama (SFT variant)"]
        A -->|"policy"| D["Llama (Policy variant)"]
    end
    
    subgraph "Model Loading"
        E["from_pretrained()"]
        B --> E
        C --> E
        D --> E
        E --> F["Model Instance"]
    end
    
    subgraph "Weight Processing"
        F --> G["state_dict()"]
        G --> H["Weight Operations"]
    end
```

Both English and Chinese implementations use similar model loading frameworks but with different model classes and parameters.

Sources: [merge_weight_en.py:25-87](), [merge_weight_zh.py:25-65](), [merge_weight_en.py:90-173](), [merge_weight_zh.py:69-129]()

## Usage Guidelines

### Creating Weight Differences

To create weight differences for distribution, use the `make_diff` function:

```bash
# For English models
python merge_weight_en.py make_diff --path_raw decapoda-research/llama-7b-hf --path_tuned ./models/your-tuned-model --path_diff ./models/your-diff-model --model_type reward

# For Chinese models
python merge_weight_zh.py make_diff --path_raw decapoda-research/llama-7b-hf --path_tuned ./models/your-tuned-model --path_diff ./models/your-diff-model
```

### Recovering Model Weights

To recover complete model weights from differences:

```bash
# For English Reward model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-en/diff --path_tuned ./models/moss-rlhf-reward-model-7B-en/recover --model_type reward

# For English SFT model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-sft-model-7B-en/diff --path_tuned ./models/moss-rlhf-sft-model-7B-en/recover --model_type sft

# For English Policy model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-policy-model-7B-en/diff --path_tuned ./models/moss-rlhf-policy-model-7B-en/recover --model_type policy

# For Chinese Reward model
python merge_weight_zh.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-zh/diff --path_tuned ./models/moss-rlhf-reward-model-7B-zh/recover
```

### Available Pre-trained Weight Differences

The project provides several pre-trained model weight differences on HuggingFace:

| Model | HuggingFace Repository |
|-------|------------------------|
| English Reward Model | fnlp/moss-rlhf-reward-model-7B-en |
| English SFT Model | fnlp/moss-rlhf-sft-model-7B-en |
| English Policy Model | fnlp/moss-rlhf-policy-model-7B-en |
| Chinese Reward Model | Ablustrund/moss-rlhf-reward-model-7B-zh |

Sources: [README.md:108-145](), [merge_weight_en.py:25-173](), [merge_weight_zh.py:25-129]()

## Technical Implementation Details

### Weight Differencing Components

The weight differencing process specifically targets transformer layers in the model architecture:

```python
for key in tqdm.tqdm(state_dict_tuned):
    if 'layers' in key:
        state_dict_tuned[key].add_(-state_dict_raw[key])
```

### Recovery Components

The recovery process mirrors the differencing operation:

```python
for key in tqdm.tqdm(state_dict_recovered):
    if 'layers' in key:
        state_dict_recovered[key].add_(state_dict_raw[key])
```

Both operations focus on the transformer layers, preserving other components like token embeddings and output heads as they were in the fine-tuned model.

Sources: [merge_weight_en.py:82-84](), [merge_weight_en.py:158-160](), [merge_weight_zh.py:61-63](), [merge_weight_zh.py:114-116]()

---

