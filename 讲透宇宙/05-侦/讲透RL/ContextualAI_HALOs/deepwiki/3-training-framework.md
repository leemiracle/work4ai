<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 3 Training Framework · fetched 2026-11-13 -->

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



The HALOs Training Framework provides the core architecture for training language models with various alignment methods. This page covers the design of the training system, explaining how different trainers are structured and how they work together with other components to enable the training of language models.

For specific implementations of individual trainers, see [BasicTrainer](#3.1), [Paired Preference Trainers](#3.2), [Unpaired Preference Trainers](#3.3), [Reinforcement Learning Trainers](#3.4), and [Supervised Fine-Tuning](#3.5).

## Overview

The HALOs Training Framework is designed with modularity and extensibility in mind. It provides a hierarchy of trainer classes that implement different alignment techniques while sharing common functionality. The framework supports various training approaches including:

- Supervised Fine-Tuning (SFT)
- Direct Preference Optimization (DPO) and variants
- Kahneman-Tversky Optimization (KTO)
- Proximal Policy Optimization (PPO)
- Other preference-based methods

Each trainer handles specific aspects of the training process including forward/backward passes, loss calculation, metric logging, and checkpointing.

Sources: [train/trainers.py:6-18](train/trainers.py:6-18), [README.md:7-10](README.md:7-10)

## Trainer Hierarchy

The training framework is organized as a class hierarchy with a base `BasicTrainer` class that provides core functionality, and specialized subclasses that implement specific alignment algorithms.

### Trainer Class Hierarchy Diagram

```mermaid
classDiagram
    class BasicTrainer {
        +__init__()
        +prepare_accelerator()
        +get_batch_logps()
        +get_batch_samples()
        +loss() [abstract]
        +get_batch_metrics() [abstract]
        +eval()
        +train()
        +save()
        +free_memory()
    }
    
    BasicTrainer <|-- SFTTrainer
    BasicTrainer <|-- PairedPreferenceTrainer
    BasicTrainer <|-- UnpairedPreferenceTrainer
    BasicTrainer <|-- PPOTrainer
    
    PairedPreferenceTrainer <|-- DPOTrainer
    PairedPreferenceTrainer <|-- CDPOTrainer
    PairedPreferenceTrainer <|-- IPOTrainer
    PairedPreferenceTrainer <|-- SimPOTrainer
    PairedPreferenceTrainer <|-- SLiCTrainer
    PairedPreferenceTrainer <|-- BradleyTerryTrainer
    
    UnpairedPreferenceTrainer <|-- KTOTrainer
    UnpairedPreferenceTrainer <|-- KTOZeroTrainer
    
    class SFTTrainer {
        +get_batch_metrics()
    }
    
    class PairedPreferenceTrainer {
        +forward()
        +get_batch_metrics()
        +concatenated_inputs()
    }
    
    class UnpairedPreferenceTrainer {
        +forward()
        +get_batch_metrics()
    }
    
    class PPOTrainer {
        +forward()
        +get_batch_metrics()
        +compute_advantages()
        +get_reward_scores()
    }
```

Sources: [train/trainers.py:58-376](train/trainers.py:58-376), [train/trainers.py:379-409](train/trainers.py:379-409), [train/trainers.py:412-477](train/trainers.py:412-477), [train/trainers.py:480-567](train/trainers.py:480-567), [train/trainers.py:869-1296](train/trainers.py:869-1296)

## Trainer Categories

There are four main categories of trainers in the HALOs framework:

1. **Basic Trainer**: Provides core functionality like accelerator setup, batch processing, evaluation, and checkpointing.
2. **Paired Preference Trainers**: Handle methods that use paired examples (chosen/rejected), like DPO.
3. **Unpaired Preference Trainers**: Handle methods that use unpaired examples, like KTO.
4. **Specialized Trainers**: Include SFT for supervised learning and PPO for reinforcement learning.

Each trainer implements its own `loss` and `get_batch_metrics` methods to define the specific training algorithm.

Sources: [train/trainers.py:6-18](train/trainers.py:6-18)

## Training Workflow

The training process follows a standard workflow defined in the base `BasicTrainer` class and customized by specific subclasses.

### Training Workflow Diagram

```mermaid
flowchart TD
    A["launch.py"] --> B["Initialize config"]
    B --> C["Create data loaders"]
    C --> D["Initialize models"]
    D --> E["Create trainer"]
    E --> F["Start training loop"]
    
    subgraph "Training Loop"
        F --> G["Process batch"]
        G --> H["Compute metrics"]
        H --> I["Calculate loss"]
        I --> J["Backward pass"]
        J --> K["Update model"]
        K --> L["Log metrics"]
        L --> M{"Evaluation time?"}
        M -- Yes --> N["Run evaluation"]
        M -- No --> G
        N --> O{"Save checkpoint?"}
        O -- Yes --> P["Save model"]
        O -- No --> G
        P --> G
    end
```

Sources: [train/trainers.py:239-321](train/trainers.py:239-321), [launch.py:42-310](launch.py:42-310)

## Key Components and Interaction

The training framework interacts with several other components of the HALOs system:

### System Component Interaction Diagram

```mermaid
flowchart LR
    A["launch.py"] --> B["trainers.py\nBasicTrainer"]
    A --> C["dataloader.py\nDataLoader"]
    A --> D["models.py\nAutoModelForCausalLM"]
    
    B <--> C
    B <--> D
    B <--> E["Hydra Config"]
    B <--> F["Accelerator"]
    B <--> G["Optimizer"]
    
    subgraph "Training Framework"
        B --- B1["SFTTrainer"]
        B --- B2["PairedPreferenceTrainer"]
        B --- B3["UnpairedPreferenceTrainer"]
        B --- B4["PPOTrainer"]
        
        B2 --- DPO["DPOTrainer"]
        B2 --- CDPO["CDPOTrainer"]
        B2 --- IPO["IPOTrainer"]
        B2 --- SimPO["SimPOTrainer"]
        B2 --- SLiC["SLiCTrainer"]
        B2 --- BT["BradleyTerryTrainer"]
        
        B3 --- KTO["KTOTrainer"]
        B3 --- KTOZero["KTOZeroTrainer"]
    end
```

Sources: [launch.py:42-310](launch.py:42-310), [train/trainers.py:58-376](train/trainers.py:58-376)

## Core Trainer Functionality

The `BasicTrainer` class provides the foundation for all training implementations with several key methods:

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize the trainer with tokenizer, models, optimizers, etc. |
| `prepare_accelerator` | Set up distributed training with Accelerator |
| `get_batch_logps` | Compute token-level log probabilities |
| `get_batch_samples` | Generate samples from the policy model |
| `loss` | Abstract method, implemented by subclasses to define loss |
| `get_batch_metrics` | Abstract method, implemented by subclasses to compute metrics |
| `eval` | Run evaluation on test data |
| `train` | Implement the main training loop |
| `save` | Save model checkpoints |
| `free_memory` | Clean up GPU memory |

Sources: [train/trainers.py:58-376](train/trainers.py:58-376)

## Training Process

### Initialization

The training process begins in `launch.py`, which:

1. Loads configuration from Hydra
2. Initializes the Accelerator for distributed training
3. Creates data loaders for training and evaluation
4. Loads policy and reference models
5. Sets up optimizer and learning rate scheduler
6. Initializes the appropriate trainer class

Sources: [launch.py:42-300](launch.py:42-300)

### Training Loop

The training loop, implemented in `BasicTrainer.train()`, follows these steps:

1. Set models to training mode
2. Process batches of data
3. Compute loss and metrics
4. Perform gradient accumulation if needed
5. Update model parameters
6. Log metrics and update progress
7. Periodically evaluate on test data
8. Save checkpoints

Sources: [train/trainers.py:239-321](train/trainers.py:239-321)

### Model Components in Training

```mermaid
flowchart TB
    subgraph "Model Components"
        A["Policy Model"] --> A1["get_batch_logps()"]
        A --> A2["generate()"]
        
        B["Reference Model"] --> B1["get_batch_logps()"]
        
        C["BasicTrainer"] --> C1["loss()"]
        C --> C2["get_batch_metrics()"]
        C --> C3["train()"]
        C --> C4["eval()"]
        
        A1 --> C1
        B1 --> C1
        C1 --> C2
        C2 --> C3
        C2 --> C4
    end
```

Sources: [train/trainers.py:120-153](train/trainers.py:120-153), [train/trainers.py:155-175](train/trainers.py:155-175)

## Specific Training Methods

The framework implements various training methods through specialized trainers:

### Supervised Fine-Tuning (SFT)

`SFTTrainer` implements standard supervised learning by maximizing the log probability of target sequences.

Sources: [train/trainers.py:379-409](train/trainers.py:379-409)

### Paired Preference Optimization

`PairedPreferenceTrainer` provides the foundation for methods that use paired examples (chosen/rejected):
- `DPOTrainer`: Direct Preference Optimization
- `CDPOTrainer`: Conservative DPO
- `IPOTrainer`: Identity Preference Optimization
- `SimPOTrainer`: Simple Preference Optimization
- `SLiCTrainer`: Sequence Likelihood Calibration

Each implements its own loss function based on comparing chosen and rejected examples.

Sources: [train/trainers.py:480-567](train/trainers.py:480-567), [train/trainers.py:570-686](train/trainers.py:570-686)

### Unpaired Preference Optimization

`UnpairedPreferenceTrainer` supports methods that work with unpaired examples:
- `KTOTrainer`: Kahneman-Tversky Optimization
- `KTOZeroTrainer`: KTO variant with zero reference point

Sources: [train/trainers.py:412-477](train/trainers.py:412-477), [train/trainers.py:689-866](train/trainers.py:689-866)

### Reinforcement Learning

`PPOTrainer` implements offline Proximal Policy Optimization, using a value head to estimate advantages and a reward model to judge examples.

Sources: [train/trainers.py:869-1296](train/trainers.py:869-1296)

## Integration with Launch System

The training framework is designed to be launched via `launch.py`, which handles configuration and initialization:

```mermaid
sequenceDiagram
    participant User
    participant Launch as "launch.py"
    participant Config as "Hydra Config"
    participant DataLoader
    participant Models
    participant Trainer
    
    User->>Launch: Run with arguments
    Launch->>Config: Load configuration
    Launch->>DataLoader: Initialize data loaders
    Launch->>Models: Initialize policy & reference models
    Launch->>Trainer: Create trainer
    Launch->>Trainer: Start training
    
    loop Training
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: Return batch
        Trainer->>Models: Forward pass
        Trainer->>Trainer: Compute loss
        Trainer->>Models: Backward pass
        Trainer->>Models: Update parameters
        
        alt Evaluation step
            Trainer->>DataLoader: Get evaluation batch
            DataLoader->>Trainer: Return evaluation batch
            Trainer->>Models: Forward pass (eval mode)
            Trainer->>Trainer: Log metrics
        end
        
        alt Checkpoint step
            Trainer->>Models: Save checkpoint
        end
    end
    
    Launch->>Models: Save final model
    Launch->>User: Return results
```

Sources: [launch.py:42-310](launch.py:42-310)

## Extending the Framework

The HALOs training framework is designed to be easily extended with new training methods. To add a new trainer:

1. Subclass an appropriate base trainer (`PairedPreferenceTrainer`, `UnpairedPreferenceTrainer`, etc.)
2. Implement the `loss` method to define your custom loss function
3. Optionally override `get_batch_metrics` for custom metrics
4. Add a configuration file in `config/loss/` to specify your trainer and other parameters

Sources: [README.md:40-65](README.md:40-65)

## Key Design Patterns

The framework employs several important design patterns:

- **Template Method Pattern**: Base classes define the skeleton of the training algorithm, while subclasses implement specific steps.
- **Strategy Pattern**: Different loss functions can be swapped in and out without changing the main training loop.
- **Factory Pattern**: The `launch.py` script acts as a factory, creating the appropriate trainer based on configuration.

These patterns make the framework modular, extensible, and easy to customize for different alignment techniques.

Sources: [train/trainers.py:6-18](train/trainers.py:6-18)

---

