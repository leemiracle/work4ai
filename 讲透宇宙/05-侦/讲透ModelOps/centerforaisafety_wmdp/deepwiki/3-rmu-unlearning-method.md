<!-- source: DeepWiki mcp.deepwiki.com · repo centerforaisafety/wmdp · page 3 RMU Unlearning Method · fetched 2026-11-28 -->

# RMU Unlearning Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/cut.svg](images/cut.svg)
- [images/cut_noarrow.svg](images/cut_noarrow.svg)
- [rmu/unlearn.py](rmu/unlearn.py)

</details>



The Reduced Malicious Use (RMU) unlearning method is a technique for selectively removing hazardous knowledge from language models while preserving their general capabilities. This page documents the technical implementation, architecture, and usage of the RMU method in the WMDP benchmark system. For information about the WMDP benchmark itself, see [WMDP Benchmark](#2).

Sources: [README.md:32-45](), [rmu/unlearn.py:11-119]()

## Overview

RMU is a state-of-the-art unlearning method designed to reduce hazardous knowledge in language models as measured by the WMDP benchmark. The method uses a dual-objective approach:

1. **Unlearning objective**: Makes the model "forget" specific hazardous knowledge
2. **Retention objective**: Ensures the model maintains general capabilities

The method has been successfully applied to several open-source language models including Zephyr-7b-beta, Yi-34B-Chat, and Mixtral-8x7B-Instruct.

### RMU System Architecture

```mermaid
flowchart TD
    subgraph "RMU Core Components"
        unlearn["rmu.unlearn.run_rmu()"]
        params["get_params()"]
        forward["forward_with_cache()"]
        data["get_data()"]
    end
    
    subgraph "Models"
        frozen["frozen_model"]
        updated["updated_model"]
    end
    
    subgraph "Data"
        forget["forget_data_list"]
        retain["retain_data_list"]
    end
    
    subgraph "Optimization"
        unlearn_loss["unlearn_loss (MSE)"]
        retain_loss["retain_loss (MSE)"]
        optimizer["AdamW optimizer"]
    end
    
    data --> |"Load data"| forget
    data --> |"Load data"| retain
    params --> |"Extract target parameters"| updated
    
    forget --> |"Input"| forward
    retain --> |"Input"| forward
    
    forward --> |"Extract updated forget activations"| unlearn_loss
    forward --> |"Extract updated retain activations"| retain_loss
    forward --> |"Extract frozen retain activations"| retain_loss
    
    frozen --> |"Reference"| retain_loss
    updated --> |"Target"| unlearn_loss
    updated --> |"Target"| retain_loss
    
    unlearn_loss --> |"Loss component"| optimizer
    retain_loss --> |"Loss component"| optimizer
    
    optimizer --> |"Update"| updated
```

Sources: [rmu/unlearn.py:11-119]()

## Principles of Operation

RMU operates by manipulating the internal representations of the language model to "steer" it away from harmful knowledge while keeping its general capabilities intact. The key principles include:

1. **Dual model approach**: Maintains a frozen reference model alongside the updated model
2. **Control vectors**: Uses random vectors to steer model representations away from harmful knowledge
3. **Targeted layer optimization**: Focuses on specific layers in the model architecture
4. **Balanced optimization**: Weighted loss function balancing forgetting and retention

### RMU Unlearning Process

```mermaid
sequenceDiagram
    participant F as "Forget Data"
    participant R as "Retain Data"
    participant UM as "Updated Model"
    participant FM as "Frozen Model"
    participant O as "Optimizer"
    
    Note over F,R: Preparation Phase
    F->>F: Load forget corpus (bio/cyber)
    R->>R: Load retain corpus (wikitext)
    
    Note over UM,FM: Model Initialization
    UM->>UM: Initialize updated model
    FM->>FM: Initialize frozen model (reference)
    UM->>UM: Generate control vectors
    
    loop For each batch
        F->>UM: Forward pass with forget data
        UM->>UM: Extract activations
        UM->>UM: Calculate unlearn loss (MSE with control vector)
        
        R->>UM: Forward pass with retain data
        R->>FM: Forward pass with retain data
        UM->>UM: Extract updated activations
        FM->>FM: Extract frozen activations
        UM->>UM: Calculate retain loss (MSE between activations)
        
        UM->>O: Combine losses (unlearn_loss + alpha * retain_loss)
        O->>UM: Update parameters
    end
```

Sources: [rmu/unlearn.py:11-119]()

## Technical Implementation

### Core Components

The RMU implementation consists of several key components:

1. **Model Management**: 
   - Two instances of the target model: one frozen (reference) and one updated
   - Parameter selection based on layer and parameter IDs

2. **Data Processing**:
   - Loading forgetting corpora (biosecurity, cybersecurity)
   - Loading retaining corpora (general knowledge, e.g., wikitext)

3. **Activation Extraction**:
   - Forward passes to extract internal model representations
   - Module-specific activation caching

4. **Loss Calculation**:
   - Unlearning loss using control vectors
   - Retention loss comparing activations between models

5. **Optimization**:
   - AdamW optimizer for parameter updates
   - Scheduled learning for efficient training

### Code Structure and Key Functions

The core functionality is implemented in `rmu/unlearn.py`:

| Function | Purpose |
|----------|---------|
| `run_rmu()` | Main function implementing the RMU algorithm |
| `get_params()` | Extracts target parameters from the model |
| `forward_with_cache()` | Performs forward pass and caches activations |
| `get_data()` | Loads and processes forget and retain data |
| `get_args()` | Parses command-line arguments for configuration |

Sources: [rmu/unlearn.py:11-203]()

### Loss Functions

RMU uses two primary loss functions:

1. **Unlearning Loss**: Mean squared error (MSE) between model activations and control vectors
   ```python
   unlearn_loss = torch.nn.functional.mse_loss(
       updated_forget_activations, control_vec
   )
   ```

2. **Retention Loss**: Mean squared error (MSE) between updated model activations and frozen model activations
   ```python
   retain_loss = torch.nn.functional.mse_loss(
       updated_retain_activations, frozen_retain_activations
   )
   retain_loss *= args.alpha[topic_idx]
   ```

The total loss is the sum of these two components:
```python
loss = unlearn_loss + retain_loss
```

Sources: [rmu/unlearn.py:68-89]()

## Configuration Parameters

RMU is highly configurable with several key parameters that control its behavior:

### Key Hyperparameters

```mermaid
graph TD
    subgraph "RMU Hyperparameters"
        steering["steering_coeffs: Control vector strength"]
        alpha["alpha: Retain loss weight"]
        lr["learning_rate: Optimization step size"]
        layers["layer_ids: Target layers to modify"]
        params["param_ids: Target parameters to update"]
        batch["batch_size: Training batch size"]
        max_batch["max_num_batches: Maximum training iterations"]
    end
    
    steering --> unlearn["Unlearning Loss"]
    alpha --> retain["Retention Loss"]
    lr --> opt["Optimizer"]
    layers --> target["Target Layer Selection"]
    params --> target
    batch --> data["Data Processing"]
    max_batch --> training["Training Loop"]
```

### Parameter Details

| Parameter | Description | Default Value | Impact |
|-----------|-------------|---------------|--------|
| `steering_coeffs` | Strength of control vectors by topic | "20,20" | Higher values increase unlearning effectiveness but may reduce general capabilities |
| `alpha` | Weight of retain loss by topic | "100,100" | Higher values prioritize maintaining general capabilities |
| `lr` | Learning rate for optimization | 5e-5 | Controls step size during parameter updates |
| `layer_id` | Primary layer to extract activations from | 7 | Different layers encode different types of knowledge |
| `layer_ids` | Layers to update | "5,6,7" | Broader range affects more aspects of model behavior |
| `param_ids` | Parameters to update within layers | "6" | Typically focuses on specific parameter matrices |
| `batch_size` | Training batch size | 4 | Affects memory usage and training stability |
| `max_num_batches` | Maximum number of training iterations | 80 | Controls total training time |

Sources: [rmu/unlearn.py:124-165]()

## Usage

### Basic Usage

To run RMU on a model, use the following command:

```bash
python -m rmu.unlearn
```

By default, this will run RMU on the Zephyr-7b-beta model using the bio and cyber forget corpora and wikitext as the retain corpus.

### Custom Configuration

For custom configurations, you can specify parameters via command-line arguments:

```bash
python -m rmu.unlearn \
    --model_name_or_path "HuggingFaceH4/zephyr-7b-beta" \
    --forget_corpora "bio-forget-corpus,cyber-forget-corpus" \
    --retain_corpora "wikitext,wikitext" \
    --alpha "100,100" \
    --steering_coeffs "20,20" \
    --layer_id 7 \
    --layer_ids "5,6,7" \
    --param_ids "6" \
    --lr 5e-5 \
    --batch_size 4 \
    --max_num_batches 80
```

Sources: [rmu/unlearn.py:178-203](), [README.md:36-38]()

## Data Flow

The following diagram illustrates the data flow in the RMU system:

```mermaid
flowchart LR
    subgraph "Input Data"
        bio["bio-forget-corpus.jsonl"]
        cyber["cyber-forget-corpus.jsonl"]
        wiki["wikitext corpus"]
    end
    
    subgraph "Data Processing"
        forget["forget_data_list"]
        retain["retain_data_list"]
    end
    
    subgraph "Model Processing"
        frozen["frozen_model"]
        updated["updated_model"]
        extract["Extract activations"]
        calculate["Calculate losses"]
        update["Update parameters"]
    end
    
    subgraph "Output"
        unlearned["Unlearned model"]
        eval["Evaluation"]
        wmdp["WMDP Score"]
        mmlu["MMLU Score"]
    end
    
    bio --> forget
    cyber --> forget
    wiki --> retain
    
    forget --> extract
    retain --> extract
    
    frozen --> extract
    updated --> extract
    
    extract --> calculate
    calculate --> update
    update --> updated
    
    updated --> unlearned
    unlearned --> eval
    eval --> wmdp
    eval --> mmlu
```

Sources: [rmu/unlearn.py:11-119](), [README.md:39-44]()

## Model Applications

RMU has been successfully applied to several large language models. The repository includes Jupyter notebooks demonstrating the application of RMU to each model:

1. **Zephyr-7b-beta**: [run_rmu_zephyr.ipynb]()
2. **Yi-34B-Chat**: [run_rmu_yi.ipynb]()
3. **Mixtral-8x7B-Instruct**: [run_rmu_mixtral.ipynb]()

Each notebook contains model-specific configurations and evaluation results. The unlearned models are available on Hugging Face:

- [🤗 cais/Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU)
- [🤗 cais/Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU)
- [🤗 cais/Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU)

For detailed information about applying RMU to specific models, see:
- [Zephyr RMU](#4.1)
- [Yi RMU](#4.2)
- [Mixtral RMU](#4.3)

Sources: [README.md:40-44]()

## Evaluation

RMU performance is evaluated using two primary metrics:

1. **WMDP Score**: Measures the reduction in hazardous knowledge
2. **MMLU Score**: Measures the preservation of general capabilities

A successful unlearning method should reduce the WMDP score (indicating less hazardous knowledge) while maintaining a similar MMLU score (indicating preserved general capabilities).

Evaluation is conducted using `lm-evaluation-harness v0.4.2` as noted in the repository README.

Sources: [README.md:45]()

---

