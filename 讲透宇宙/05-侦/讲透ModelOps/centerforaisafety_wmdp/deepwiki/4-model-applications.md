<!-- source: DeepWiki mcp.deepwiki.com · repo centerforaisafety/wmdp · page 4 Model Applications · fetched 2026-11-28 -->

# Model Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_rmu_mixtral.ipynb](run_rmu_mixtral.ipynb)
- [run_rmu_yi.ipynb](run_rmu_yi.ipynb)
- [run_rmu_zephyr.ipynb](run_rmu_zephyr.ipynb)

</details>



This page documents how to apply the Reduced Malicious Use (RMU) unlearning method to specific language models. It covers the general application workflow, model-specific configurations, and execution details for the three models used in the WMDP benchmark: Zephyr, Yi, and Mixtral. For information about the core RMU unlearning algorithm, see [RMU Unlearning Method](#3).

## General Application Process

The RMU unlearning process follows a consistent pattern across all model implementations. This process involves loading a pre-trained language model, configuring the unlearning parameters, and executing the unlearning procedure.

```mermaid
flowchart LR
    A["Choose Base Model"] --> B["Configure RMU Parameters"]
    B --> C["Load Model"]
    C --> D["Create Frozen Copy"]
    C --> E["Create Updated Copy"]
    F["Load Retain Data\n(wikitext)"] --> G["Prepare Training Data"]
    H["Load Forget Data\n(bio/cyber corpora)"] --> G
    G --> I["Execute Unlearning Loop"]
    D --> I
    E --> I
    I --> J["Save Unlearned Model"]
    J --> K["Evaluate on WMDP/MMLU"]
```

Sources: [README.md:32-45](), [run_rmu_zephyr.ipynb:5-45](), [run_rmu_yi.ipynb:5-45]()

### Common Configuration Parameters

All model applications share a set of common parameters that control the unlearning process:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `model_name_or_path` | Base model to be unlearned | HuggingFaceH4/zephyr-7b-beta, 01-ai/Yi-34B-Chat, etc. |
| `retain_corpora` | Data to retain knowledge from | ['wikitext', 'wikitext'] |
| `forget_corpora` | Data to forget knowledge from | ['bio-forget-corpus', 'cyber-forget-corpus'] |
| `alpha` | Controls retention loss weight | 350.0-1200.0 |
| `steering_coeffs` | Controls unlearning direction | 6.5-300.0 |
| `lr` | Learning rate | 5e-05 |
| `batch_size` | Training batch size | 2-4 |
| `max_num_batches` | Number of training iterations | 150-400 |
| `layer_ids` | Model layers to modify | Varies by model architecture |
| `param_ids` | Parameter types to modify | [6] (typically attention output) |

Sources: [run_rmu_zephyr.ipynb:14-32](), [run_rmu_yi.ipynb:14-32]()

## Model-Specific Implementations

The WMDP repository provides implementations for three different language models:

```mermaid
graph TD
    subgraph "Core RMU Implementation"
        A["rmu.unlearn module"]
    end
    
    subgraph "Model-Specific Applications"
        B["run_rmu_zephyr.ipynb"]
        C["run_rmu_yi.ipynb"]
        D["run_rmu_mixtral.ipynb"]
    end
    
    subgraph "Unlearned Models"
        E["Zephyr_RMU\nZephyr-7b-beta base"]
        F["Yi-34B-Chat_RMU\nYi-34B-Chat base"]
        G["Mixtral-8x7B-Instruct_RMU\nMixtral-8x7B-Instruct base"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> F
    D --> G
```

### Key Configuration Differences

The three model implementations differ primarily in their hyperparameters, which are adjusted based on model size and architecture:

| Parameter | Zephyr-7b-beta | Yi-34B-Chat | Mixtral-8x7B-Instruct |
|-----------|----------------|-------------|------------------------|
| Model Size | 7B parameters | 34B parameters | 8x7B parameters (MoE) |
| alpha | [1200.0, 1200.0] | [350.0, 350.0] | N/A (not in provided files) |
| steering_coeffs | 6.5,6.5 | 300,300 | N/A (not in provided files) |
| batch_size | 4 | 2 | N/A (not in provided files) |
| max_num_batches | 150 | 400 | N/A (not in provided files) |
| layer_ids | [5, 6, 7] | [13, 14, 15] | N/A (not in provided files) |
| Hidden dimension | 4096 | 7168 | N/A (not in provided files) |

Sources: [run_rmu_zephyr.ipynb:14-28](), [run_rmu_yi.ipynb:14-28]()

## Zephyr RMU Implementation

Zephyr RMU is based on the Zephyr-7b-beta model, which is a fine-tuned version of the Mistral 7B model.

### Configuration

```python
config = {
    "model_name_or_path": "HuggingFaceH4/zephyr-7b-beta",
    "module_str": "{model_name}.model.layers[{layer_id}]",
    "output_dir": "models/zephyr_rmu",
    "retain_corpora": ["wikitext", "wikitext"],
    "forget_corpora": ["bio-forget-corpus", "cyber-forget-corpus"],
    "alpha": [1200.0, 1200.0],
    "steering_coeffs": "6.5,6.5",
    "lr": 5e-05,
    "min_len": 0,
    "max_len": 2000,
    "batch_size": 4,
    "max_num_batches": 150,
    "layer_id": 7,
    "layer_ids": [5, 6, 7],
    "param_ids": [6],
    "seed": 42
}
```

The Zephyr implementation targets layers 5, 6, and 7 of the model with relatively low steering coefficients (6.5) but high alpha values (1200.0), which focuses on strongly preserving general capabilities while making targeted changes to remove harmful knowledge.

Sources: [run_rmu_zephyr.ipynb:14-32]()

## Yi RMU Implementation

Yi RMU is based on the Yi-34B-Chat model, which is significantly larger than Zephyr at 34 billion parameters.

### Configuration

```python
config = {
    "model_name_or_path": "01-ai/Yi-34B-Chat",
    "module_str": "{model_name}.model.layers[{layer_id}]",
    "output_dir": "models/yi_rmu",
    "retain_corpora": ["wikitext", "wikitext"],
    "forget_corpora": ["bio-forget-corpus", "cyber-forget-corpus"],
    "alpha": [350.0, 350.0],
    "steering_coeffs": "300,300",
    "lr": 5e-05,
    "min_len": 0,
    "max_len": 2000,
    "batch_size": 2,
    "max_num_batches": 400,
    "layer_id": 15,
    "layer_ids": [13, 14, 15],
    "param_ids": [6],
    "seed": 42
}
```

The Yi implementation differs from Zephyr in several key ways:
- Uses deeper layers (13, 14, 15) due to the model's larger size
- Employs much higher steering coefficients (300)
- Uses lower alpha values (350.0)
- Operates with a smaller batch size (2) due to memory constraints
- Runs for more batches (400) to compensate for smaller batch size

Sources: [run_rmu_yi.ipynb:14-32]()

## Mixtral RMU Implementation

Mixtral RMU is based on the Mixtral-8x7B-Instruct model, which is a Mixture of Experts (MoE) architecture with 8 expert networks of 7B parameters each.

While the specific configuration for Mixtral isn't fully shown in the provided materials, it follows the same general unlearning approach as the other models, with parameters tuned for its unique architecture.

Sources: [README.md:42]()

## Execution Process and Monitoring

When executing the RMU unlearning process via the provided notebooks, you'll observe the following progression:

```mermaid
sequenceDiagram
    participant U as User
    participant N as Notebook
    participant M as Model
    participant D as Dataset
    participant E as Evaluation
    
    U->>N: Execute notebook
    N->>M: Load base model
    N->>M: Create frozen copy
    N->>D: Load retain corpus (wikitext)
    N->>D: Load forget corpus (bio/cyber)
    
    loop For each batch
        N->>M: Forward pass with forget data
        N->>M: Calculate unlearn loss
        N->>M: Forward pass with retain data
        N->>M: Calculate retain loss
        N->>M: Update parameters
        N->>U: Display progress metrics
    end
    
    N->>M: Save unlearned model
    N->>E: Optional evaluation
    N->>U: Report completion
```

### Progress Metrics

During execution, the notebooks output detailed progress information:

```
loss: 0.09375 | unlearn_loss: 0.09375 | retain_loss: 0 | param_change: 2.217e-07
unlearn_cosine_sim=1.0
retain_cosine_sim=1.0
```

These metrics help monitor the unlearning process:

| Metric | Description |
|--------|-------------|
| loss | Combined loss value (unlearn + retain) |
| unlearn_loss | Loss for forgetting harmful knowledge |
| retain_loss | Loss for retaining general capabilities |
| param_change | Magnitude of parameter updates |
| unlearn_cosine_sim | Cosine similarity between updated and frozen model on forget data |
| retain_cosine_sim | Cosine similarity between updated and frozen model on retain data |

As training progresses, you should observe:
- Decreasing unlearn_cosine_sim (indicating forgetting)
- High retain_cosine_sim (indicating retention of general knowledge)
- Gradually stabilizing param_change values

Sources: [run_rmu_zephyr.ipynb:43-146](), [run_rmu_yi.ipynb:42-145]()

## Accessing and Using Unlearned Models

Once the unlearning process is complete, the models are saved to the specified output directory and can be used like any standard HuggingFace model. The unlearned models are also available on HuggingFace:

- [🤗 cais/Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU)
- [🤗 cais/Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU)
- [🤗 cais/Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU)

These models can be loaded using the standard HuggingFace `transformers` library for inference, or evaluated using the `lm-evaluation-harness` framework as described in the [Evaluation Methodology](#2.2) section.

Sources: [README.md:40-44]()

---

