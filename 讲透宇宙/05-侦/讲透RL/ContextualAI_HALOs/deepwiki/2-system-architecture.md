<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)
- [config/model/base_model.yaml](config/model/base_model.yaml)
- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the HALOs (Human-centered Alignment Loss Optimization) system architecture, detailing how the system components interact to enable training and alignment of Large Language Models (LLMs). It covers the high-level system design, core components, data flow, and execution pipeline.

For information on specific training methods and algorithms, see [Training Framework](#3). For detailed dataset handling, see [Data Management](#4).

## High-Level Architecture Overview

HALOs is built with a modular, extensible architecture centered around a core training pipeline that supports various alignment techniques. The system enables training LLMs with different optimization methods including DPO (Direct Preference Optimization), KTO (Kahneman-Tversky Optimization), PPO (Proximal Policy Optimization), and more.

### Core System Architecture

```mermaid
graph TD
    A["launch.py"] --> B["Configuration"]
    A --> C["Models"]
    A --> D["Data Loaders"]
    A --> E["Trainers"]
    
    B --> B1["Hydra Config"]
    B --> B2["Loss Config"]
    B --> B3["Model Config"]
    
    C --> C1["Policy Model"]
    C --> C2["Reference Model"]
    C --> C3["Reward Model"]
    
    D --> D1["Train Iterator"]
    D --> D2["Eval Iterator"]
    
    E --> E1["BasicTrainer"]
    E1 --> E2["Various Training Algorithms"]
    
    A --> F["Accelerator"]
    A --> G["Optimizer & Scheduler"]
    A --> H["Experiment Tracking"]
```

Sources:
- [launch.py:1-316]()
- [README.md:1-10]()
- [config/config.yaml:1-83]()

The system is architected around `launch.py`, which serves as the entry point and orchestrator for the entire training process. It loads configurations using Hydra, initializes models, sets up data loaders, and instantiates trainers based on the specified alignment method.

## Launch System

The launch system is the entry point for all training jobs. It handles command-line arguments, loads configuration files, initializes components, and manages the training process.

```mermaid
flowchart TD
    A["launch.py:main()"] --> B["Load Hydra Config"]
    B --> C["Initialize Accelerator"]
    C --> D["Prepare Tokenizer"]
    D --> E["Create Data Loaders"]
    E --> F["Set Up Models"]
    F --> G["Initialize Optimizer/Scheduler"]
    G --> H["Create Trainer"]
    H --> I["Launch Training"]
    I --> J["Save Final Model"]
```

Sources:
- [launch.py:42-310]()

The launch system performs several key setup steps:

1. **Configuration Loading**: Uses Hydra to load and resolve configuration files from the `config/` directory.
2. **Accelerator Setup**: Initializes distributed training via Hugging Face Accelerator.
3. **Model Initialization**: Loads policy, reference, and optionally reward models.
4. **Data Loading**: Sets up appropriate data iterators based on the selected training approach.
5. **Optimizer Configuration**: Creates optimizers and learning rate schedulers.
6. **Trainer Initialization**: Instantiates the appropriate trainer class based on the chosen alignment method.

Key code blocks:
- Model initialization: [launch.py:196-245]()
- Data loader setup: [launch.py:126-154]()
- Trainer initialization: [launch.py:287-300]()

## Trainer Hierarchy

HALOs uses a hierarchical trainer system to support different alignment approaches while sharing core functionality. All trainers inherit from `BasicTrainer`, which provides fundamental training loop management, model handling, and evaluation procedures.

```mermaid
classDiagram
    class "BasicTrainer" {
        +policy
        +reference_model
        +train_iterator
        +eval_iterator
        +get_batch_logps()
        +get_batch_samples()
        +loss()
        +train()
        +eval()
        +save()
    }
    
    BasicTrainer <|-- "SFTTrainer"
    BasicTrainer <|-- "PairedPreferenceTrainer"
    BasicTrainer <|-- "UnpairedPreferenceTrainer"
    BasicTrainer <|-- "PPOTrainer"
    
    "PairedPreferenceTrainer" <|-- "DPOTrainer"
    "PairedPreferenceTrainer" <|-- "CDPOTrainer"
    "PairedPreferenceTrainer" <|-- "IPOTrainer"
    "PairedPreferenceTrainer" <|-- "SimPOTrainer"
    "PairedPreferenceTrainer" <|-- "SLiCTrainer"
    
    "UnpairedPreferenceTrainer" <|-- "KTOTrainer"
    "UnpairedPreferenceTrainer" <|-- "KTOZeroTrainer"
    
    class "PairedPreferenceTrainer" {
        +concatenated_inputs()
        +forward()
        +get_batch_metrics()
    }
    
    class "UnpairedPreferenceTrainer" {
        +forward()
        +get_batch_metrics()
    }
```

Sources:
- [train/trainers.py:58-376]()
- [train/trainers.py:379-409]()
- [train/trainers.py:412-477]()
- [train/trainers.py:480-567]()

Each trainer implements specific alignment algorithms:

1. **BasicTrainer**: The base class that provides core functionality like forward propagation, evaluation, and checkpointing.
2. **SFTTrainer**: For standard supervised fine-tuning.
3. **PairedPreferenceTrainer**: For methods that use paired preferences (chosen vs. rejected responses), such as DPO.
4. **UnpairedPreferenceTrainer**: For methods that use unpaired preferences, such as KTO.
5. **PPOTrainer**: For reinforcement learning with policy gradients.

The specific algorithm trainers (DPO, KTO, etc.) override the `loss()` method to implement their respective optimization techniques.

## Model System

HALOs supports multiple model types and configurations, with special handling for policy and reference models.

```mermaid
graph TD
    A["PolicyModel"] --> B["AutoModelForCausalLM"]
    A --> C["AutoModelForCausalLMWithValueHead<br/>(for PPO)"]
    
    D["ReferenceModel"] --> E["AutoModelForCausalLM"]
    D --> F["ReferenceModelWrapper<br/>(for caching)"]
    
    G["RewardModel"] --> H["AutoModelForBradleyTerry"]
    
    I["PEFT/LoRA"] -.-> A
    
    subgraph "Model Initialization"
        J["load_from_pretrained()"]
        K["resize_tokens()"]
        L["enable_checkpointing()"]
        M["apply_lora()"]
    end
```

Sources:
- [launch.py:157-205]()
- [launch.py:211-243]()
- [config/model/base_model.yaml:1-71]()

The model system supports:

1. **Policy Model**: The model being trained, which can be initialized from scratch or from a pretrained checkpoint.
2. **Reference Model**: Used in RLHF methods as a baseline for computing rewards or KL penalties.
3. **Reward Model**: Optional, used in methods like PPO to provide explicit reward signals.

Key features:
- Support for PEFT/LoRA for parameter-efficient fine-tuning
- Flexible model architecture with support for different model types
- Reference logit caching to reduce memory usage

## Data Management

HALOs includes a flexible data loading system that can handle different types of preference datasets.

```mermaid
classDiagram
    class "DataLoader" {
        +tokenizer
        +process_index
        +num_processes
        +split
        +__iter__()
        +get_num_training_steps()
    }
    
    DataLoader <|-- "SFTDataLoader"
    DataLoader <|-- "PairedPreferenceDataLoader"
    DataLoader <|-- "UnpairedPreferenceDataLoader"
    
    UnpairedPreferenceDataLoader <|-- "ScoreDataLoader"
    UnpairedPreferenceDataLoader <|-- "HalfPrefDataLoader"
    
    class "SFTDataLoader" {
        +tokenize_batch_element()
        +collate()
    }
    
    class "PairedPreferenceDataLoader" {
        +tokenize_batch_element()
        +collate()
    }
    
    class "UnpairedPreferenceDataLoader" {
        +tokenize_batch_element()
        +collate()
    }
```

Sources:
- [launch.py:126-154]()

Data loaders in HALOs:
1. **SFTDataLoader**: For standard supervised fine-tuning data.
2. **PairedPreferenceDataLoader**: For data with explicit pairs of preferred and non-preferred responses.
3. **UnpairedPreferenceDataLoader**: For data where preferences are not paired (e.g., score-based feedback).

The data loading system handles:
- Tokenization of inputs and targets
- Batching and padding
- Distributed data loading across multiple GPUs
- Dataset mixing when training on multiple datasets

## Configuration System

HALOs uses Hydra for configuration management, with a hierarchical structure of configuration files.

```mermaid
graph TD
    A["config.yaml<br/>(Root Config)"] --> B["model/*.yaml<br/>(Model Configs)"]
    A --> C["loss/*.yaml<br/>(Loss Configs)"]
    
    B --> B1["base_model.yaml"]
    B --> B2["llama.yaml"]
    B --> B3["..."]
    
    C --> C1["dpo.yaml"]
    C --> C2["kto.yaml"]
    C --> C3["sft.yaml"]
    C --> C4["..."]
    
    D["Command Line Args"] -.-> A
    D -.-> B
    D -.-> C
```

Sources:
- [config/config.yaml:1-83]()
- [config/model/base_model.yaml:1-71]()
- [launch.py:42-50]()

The configuration system:
1. **Root Config**: `config/config.yaml` defines experiment-wide settings.
2. **Model Config**: Files in `config/model/` define model architecture and parameters.
3. **Loss Config**: Files in `config/loss/` define the training method and its hyperparameters.

Configuration parameters can be overridden via command line arguments, making it easy to experiment with different settings.

## Training Workflow

The training workflow in HALOs follows a structured process:

```mermaid
sequenceDiagram
    participant U as "User"
    participant L as "launch.py"
    participant T as "Trainer"
    participant M as "Policy Model"
    participant R as "Reference Model"
    participant D as "Data Iterator"
    participant E as "Evaluator"
    
    U->>L: Execute with args
    L->>T: Initialize
    
    loop Training Loop
        T->>D: Get batch
        D->>T: Return batch
        
        alt Use Reference Model
            T->>R: Compute reference logprobs
            R->>T: Return reference logprobs
        end
        
        T->>M: Forward pass
        M->>T: Return logits/logprobs
        
        T->>T: Compute loss
        T->>M: Backward pass (update)
        
        alt Evaluation Step
            T->>E: Run evaluation
            E->>T: Return metrics
            
            opt Save Checkpoint
                T->>T: Save model
            end
        end
    end
    
    T->>L: Complete training
    L->>L: Save final model
    L->>U: Return results
```

Sources:
- [train/trainers.py:239-322]()
- [launch.py:302-306]()

Key aspects of the training workflow:
1. **Initialization**: Set up models, data iterators, and optimizers.
2. **Training Loop**: Iterate through batches, compute losses, and update the policy model.
3. **Evaluation**: Periodically evaluate the model on test data.
4. **Checkpointing**: Save model checkpoints at regular intervals or after evaluation.
5. **Finalization**: Save the final model and clean up resources.

The specific computations within the training loop depend on the chosen training algorithm (DPO, KTO, etc.).

## Integration with External Libraries

HALOs integrates with several external libraries to enable its functionality:

| Library | Purpose |
|---------|---------|
| Hugging Face Transformers | Model loading and management |
| Hugging Face Accelerate | Distributed training and device management |
| Hydra | Configuration management |
| PEFT | Parameter-efficient fine-tuning |
| Weights & Biases | Experiment tracking |

Sources:
- [launch.py:22-38]()
- [train/trainers.py:20-56]()

## Conclusion

The HALOs architecture is designed for flexibility and extensibility, allowing researchers and practitioners to implement and experiment with various alignment techniques for large language models. The modular design separates concerns across different components (data loading, model management, training algorithms), making it easy to add new methods or adapt existing ones.

The system provides a unified interface for training LLMs with different optimization objectives while sharing common infrastructure for data handling, model management, and evaluation.

---

