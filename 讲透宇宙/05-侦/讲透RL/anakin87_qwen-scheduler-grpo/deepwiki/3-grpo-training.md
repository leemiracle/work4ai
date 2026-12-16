<!-- source: DeepWiki mcp.deepwiki.com · repo anakin87/qwen-scheduler-grpo · page 3 GRPO Training · fetched 2026-12-07 -->

# GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/training_plots.png](images/training_plots.png)
- [train_grpo.ipynb](train_grpo.ipynb)

</details>



This document provides a detailed overview of the Group Relative Policy Optimization (GRPO) training process used in the Qwen Scheduler system. GRPO is a reinforcement learning approach where the model learns to generate optimized event schedules based on reward signals rather than through supervised fine-tuning with explicit examples. For information about dataset generation, see [Dataset Generation](#2).

## Overview of GRPO

GRPO (Group Relative Policy Optimization) is a variant of reinforcement learning specifically designed for language models. Unlike traditional supervised fine-tuning, GRPO trains the model by:

1. Generating multiple candidate solutions for each problem
2. Evaluating these candidates using reward functions
3. Updating the model to prefer higher-rewarded outputs

This approach allows the model to learn complex behaviors without requiring labeled examples of correct outputs.

Sources: [README.md:5-7](), [train_grpo.ipynb:586-597]()

## Training Architecture

```mermaid
flowchart TD
    subgraph "Base Model"
        A["Qwen2.5-Coder-7B-Instruct"]
    end

    subgraph "Adapter Layer"
        B["LoRA (Low-Rank Adaptation)"]
        C["Target modules: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj"]
    end

    subgraph "GRPO Training"
        D["GRPOTrainer"]
        E["Reward Functions"]
        F["Training Dataset"]
    end

    subgraph "Output"
        G["Fine-tuned Model"]
    end

    A --> B
    B --> C
    C --> D
    E --> D
    F --> D
    D --> G

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [train_grpo.ipynb:188-212](), [train_grpo.ipynb:586-597]()

### Base Model and Adaptation

The training process starts with the Qwen2.5-Coder-7B-Instruct model, which is loaded using the FastLanguageModel class from the unsloth library. The model is then adapted for efficient fine-tuning using LoRA (Low-Rank Adaptation), which significantly reduces the number of trainable parameters while maintaining performance.

Key configuration settings include:
- Maximum sequence length: 2048 tokens
- LoRA rank: 32 (higher values mean more expressive but slower training)
- 4-bit quantization for memory efficiency
- Target modules: all projection layers in the transformer architecture

Sources: [train_grpo.ipynb:188-212]()

## Reward Functions

The GRPO training uses three complementary reward functions to guide the model's learning:

```mermaid
flowchart LR
    subgraph "Model Output"
        A["Generated Schedule Candidates"]
    end

    subgraph "Reward Functions"
        B["Format Reward (10 points)"]
        C["Sorted Events Reward (20 points)"]
        D["Score Reward (70 points)"]
    end

    subgraph "Training Signal"
        E["Combined Reward Score"]
    end

    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [train_grpo.ipynb:334-491]()

### Format Reward (10 points)

The format reward ensures that the model's output follows the required XML-like structure with properly nested tags. It uses regular expressions to verify that:

- The output contains `` tags
- The output contains `<schedule>...</schedule>` tags
- Each event has proper `<event>`, `<name>`, `<start>`, and `<end>` tags

This reward is binary: 10 points if the format is correct, 0 points otherwise.

Sources: [train_grpo.ipynb:364-366](), [train_grpo.ipynb:393-398]()

### Sorted Events Reward (20 points)

This reward checks if the events in the schedule are sorted in chronological order based on their start times. It:

1. Extracts all events from the schedule
2. Converts the time strings to minutes since midnight
3. Verifies that each event starts after the previous one

The reward gives 20 points if all events are in order, 0 points otherwise.

Sources: [train_grpo.ipynb:465-490]()

### Score Reward (70 points)

The score reward evaluates how well the model maximizes the total weighted duration of included events. It:

1. Extracts the events from the model's output
2. Verifies that all events exist in the original list
3. Checks for overlapping events (which are penalized)
4. Calculates the total weighted duration (priority events have weight 2, normal events have weight 1)
5. Normalizes the score against the optimal solution computed with dynamic programming

The maximum possible score is 70 points, with partial credit for suboptimal but valid schedules.

Sources: [train_grpo.ipynb:401-462]()

## Training Configuration

The GRPO training process is configured with specific hyperparameters to optimize learning:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 8e-6 | Initial learning rate |
| Adam beta1/beta2 | 0.9/0.99 | Momentum parameters for Adam optimizer |
| Weight decay | 0.1 | L2 regularization strength |
| Warmup ratio | 0.01 | Portion of training used for learning rate warmup |
| LR scheduler | cosine | Learning rate decay schedule |
| Batch size | 8 | Examples per device per gradient step |
| Number of generations | 8 | Candidate solutions per prompt |
| Max gradient norm | 0.1 | Gradient clipping threshold |
| Training epochs | 3 | Complete passes through the dataset |

Sources: [train_grpo.ipynb:529-556]()

### Dataset Preparation

The training dataset consists of event scheduling problems with varying complexity. Each training example contains:
- A list of events with names and time ranges
- Priority events that should be weighted higher
- The optimal score (pre-computed)

The dataset is processed with a system prompt explaining the task and a user prompt containing the specific problem instance.

Sources: [train_grpo.ipynb:267-311]()

## Training Process

```mermaid
sequenceDiagram
    participant Dataset as "Events Scheduling Dataset"
    participant Trainer as "GRPOTrainer"
    participant Model as "Qwen Model with LoRA"
    participant Reward as "Reward Functions"
    
    Note over Dataset,Model: Training Initialization
    Dataset->>Trainer: Provide prompts
    Trainer->>Model: Apply tokenization
    
    loop For each batch
        Trainer->>Model: Generate multiple candidates
        Model->>Trainer: Return candidate schedules
        Trainer->>Reward: Evaluate format (10pts)
        Trainer->>Reward: Evaluate chronological order (20pts)
        Trainer->>Reward: Evaluate solution quality (70pts)
        Reward->>Trainer: Return combined scores
        Trainer->>Model: Update parameters with GRPO
        Trainer->>Trainer: Log metrics to W&B
    end
    
    Note over Trainer,Model: Checkpoint Saving
    Trainer->>Model: Save model checkpoints
    Trainer->>Model: Push final model to Hub
```

Sources: [train_grpo.ipynb:586-597]()

The GRPO training process follows these steps:

1. Initialize the GRPOTrainer with the model, tokenizer, reward functions, and training arguments
2. For each batch of prompts, generate multiple candidate solutions
3. Evaluate each candidate using the reward functions
4. Update the model parameters to increase the probability of generating higher-rewarded outputs
5. Log training metrics to Weights & Biases
6. Save checkpoints periodically and push the final model to Hugging Face Hub

The training runs for 3 epochs, with checkpoints saved every 50 steps, and utilizes gradient accumulation for stable updates.

Sources: [train_grpo.ipynb:586-597](), [train_grpo.ipynb:529-556]()

## Code Implementation

The training implementation consists of several key components:

```mermaid
classDiagram
    class FastLanguageModel {
        +from_pretrained()
        +get_peft_model()
    }
    
    class GRPOConfig {
        +learning_rate
        +per_device_train_batch_size
        +num_generations
        +max_prompt_length
        +max_completion_length
    }
    
    class GRPOTrainer {
        +model
        +processing_class
        +reward_funcs
        +train_dataset
        +train()
    }
    
    class RewardFunctions {
        +format_reward()
        +sorted_events_reward()
        +score_reward()
    }
    
    FastLanguageModel --> GRPOTrainer : provides model
    GRPOConfig --> GRPOTrainer : configures
    RewardFunctions --> GRPOTrainer : evaluates outputs
```

Sources: [train_grpo.ipynb:586-597](), [train_grpo.ipynb:188-212](), [train_grpo.ipynb:334-491]()

The main training loop is executed with a simple call to the `train()` method of the GRPOTrainer class, which handles all the details of:
- Generating candidate solutions
- Computing rewards
- Updating model parameters
- Logging metrics
- Saving checkpoints

Sources: [train_grpo.ipynb:586-597]()

## Results and Performance Monitoring

During training, performance metrics are logged to Weights & Biases for visualization and analysis. Key metrics include:
- Average rewards per batch
- Individual reward component values
- Learning rate changes
- Loss values

The final model is evaluated on a separate test set to measure its ability to generate valid and optimal schedules.

Sources: [train_grpo.ipynb:566-568](), [README.md:71-80]()

---

