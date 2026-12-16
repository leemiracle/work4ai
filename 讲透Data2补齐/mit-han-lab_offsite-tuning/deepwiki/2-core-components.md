<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/offsite-tuning · page 2 Core Components · fetched 2026-11-22 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/__init__.py](offsite_tuning/__init__.py)

</details>



This page provides an overview of the main technical components that make up the Offsite-Tuning system, including their interactions and responsibilities. For specific implementation details, see [Implementation Details](#3). For information about the data pipeline specifically, see [Data Pipeline](#2.1).

## System Overview

Offsite-Tuning is built around several core components that work together to enable privacy-preserving and efficient transfer learning without requiring access to the full foundation model. The system's architecture is designed to address the needs of both model owners and data owners while maintaining privacy and reducing computational costs.

```mermaid
flowchart TD
    subgraph "Core Components"
        A["Lightweight Adapter"]
        E["Lossy Compressed Emulator"]
        FT["Fine-tuning Process"]
        DP["Data Pipeline"]
        EV["Evaluation Framework"]
    end

    subgraph "Code Implementation"
        A --> |"Implemented in"| AC["models/peft.py"]
        E --> |"Implemented in"| EC["models/distilled_models.py"]
        FT --> |"Implemented in"| FTC["run_clm.py"]
        DP --> |"Implemented in"| DPC["data.py"]
        EV --> |"Implemented in"| EVC["eval_harness.py"]
    end

    A --> FT
    E --> FT
    DP --> FT
    FT --> EV
```

Sources: README.md

## Component Roles and Responsibilities

The Offsite-Tuning framework consists of the following key components, each with specific responsibilities:

| Component | Purpose | Key Implementation |
|-----------|---------|-------------------|
| Lightweight Adapter | Small neural network that can be plugged into the foundation model to adapt it to downstream tasks | models/peft.py |
| Lossy Compressed Emulator | Compressed version of the foundation model that guides adapter fine-tuning | models/distilled_models.py |
| Fine-tuning Process | Controls the training workflow, including knowledge distillation | run_clm.py |
| Data Pipeline | Processes and prepares datasets for training | data.py |
| Evaluation Framework | Assesses model performance across various tasks | eval_harness.py |

Sources: README.md

## Component Interactions

The following diagram illustrates how these components interact during the Offsite-Tuning process:

```mermaid
sequenceDiagram
    participant MO as "Model Owner"
    participant DO as "Data Owner"
    
    Note over MO: Has foundation model
    Note over DO: Has downstream data
    
    MO->>MO: Create lightweight adapter
    MO->>MO: Create lossy compressed emulator
    MO->>DO: Transfer adapter and emulator
    
    DO->>DO: Process data using data pipeline
    DO->>DO: Fine-tune adapter with emulator guidance
    DO->>DO: Evaluate adapter performance
    
    DO->>MO: Return fine-tuned adapter
    MO->>MO: Integrate adapter with foundation model
```

Sources: README.md

## Lightweight Adapter

The lightweight adapter is a small neural network component designed to be plugged into the foundation model to adapt it to downstream tasks. It serves as a privacy-preserving interface between the full model and the downstream data.

```mermaid
flowchart LR
    subgraph "Adapter Framework"
        A["Adapter"]
        PEFT["Parameter-Efficient Fine-Tuning"]
        LoRA["LoRA"]
        BitFit["BitFit"]
        
        A --> PEFT
        PEFT --> LoRA
        PEFT --> BitFit
    end
    
    subgraph "Implementation"
        A --> |"Implemented in"| AC["models/peft.py"]
        LoRA --> LC["models/lora.py"]
        BitFit --> BC["models/bitfit.py"]
    end
```

The adapter is designed to be:
- Lightweight (small parameter count compared to the full model)
- Privacy-preserving (doesn't reveal the full model architecture)
- Efficient (requires less computational resources to fine-tune)
- Effective (maintains performance comparable to full model fine-tuning)

Sources: README.md

## Lossy Compressed Emulator

The lossy compressed emulator is a reduced version of the foundation model that provides guidance for fine-tuning the adapter without exposing the full model's architecture or weights.

```mermaid
flowchart LR
    subgraph "Emulator System"
        E["Lossy Compressed Emulator"]
        KD["Knowledge Distillation"]
        T["Teacher (Full Model)"]
        S["Student (Emulator)"]
    end
    
    subgraph "Implementation"
        E --> |"Implemented in"| EC["models/distilled_models.py"]
        KD --> KC["run_clm.py (distillation mode)"]
    end
    
    T --> KD
    KD --> S
    S --> E
```

Key characteristics of the emulator:
- Significantly smaller than the original foundation model
- Maintains enough knowledge to guide adapter fine-tuning
- Creates a privacy barrier between the foundation model and data owner
- Deliberately lossy to prevent reconstruction of the full model

Sources: README.md

## Fine-tuning Process

The fine-tuning process orchestrates the training of the adapter using the emulator's guidance and the downstream data.

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        FT["run_clm.py"]
        Train["Training Loop"]
        KD["Knowledge Distillation"]
        Opt["Optimizer"]
    end
    
    subgraph "Components"
        A["Adapter"]
        E["Emulator"]
        D["Processed Data"]
    end
    
    A --> FT
    E --> FT
    D --> FT
    
    FT --> Train
    Train --> KD
    Train --> Opt
    Opt --> A
```

The fine-tuning process includes:
- Loading the adapter and emulator
- Processing the downstream data
- Training the adapter using knowledge distillation from the emulator
- Optimizing the adapter parameters
- Evaluating performance on validation data

Sources: README.md

## Data Processing Pipeline

The data processing pipeline handles the preparation of datasets for training, including tokenization and formatting.

```mermaid
flowchart LR
    subgraph "Data Pipeline"
        DP["data.py"]
        RD["get_raw_datasets()"]
        TD["get_tokenized_datasets()"]
        LD["get_lm_datasets()"]
    end
    
    Raw["Raw Datasets"] --> RD
    RD --> TD
    TD --> LD
    LD --> Train["Training Process"]
```

The data pipeline responsibilities include:
- Loading raw datasets
- Tokenizing text data
- Formatting data for language modeling
- Preparing batches for training

Sources: README.md

## Efficiency and Performance Benefits

The design of these core components enables Offsite-Tuning to achieve significant efficiency improvements compared to traditional fine-tuning approaches:

| Metric | Improvement | Impact |
|--------|-------------|--------|
| Speed | 6.5x speedup | Faster training times |
| Memory | 5.6x reduction | Lower hardware requirements |
| Privacy | Preserved for both parties | No sharing of full model or raw data |
| Performance | Comparable to full fine-tuning | Minimal accuracy loss |

The core components work together to create a system that makes fine-tuning large foundation models practical for users with limited computational resources while preserving the privacy of both the model architecture and the downstream data.

Sources: README.md

## Component Integration

The following diagram shows how the core components integrate into the overall Offsite-Tuning workflow:

```mermaid
flowchart TD
    subgraph "Model Owner Side"
        FM["Foundation Model"]
        FM --> |"Extract"| A["Lightweight Adapter"]
        FM --> |"Create"| E["Lossy Compressed Emulator"]
    end
    
    subgraph "Data Owner Side"
        A2["Adapter"] 
        E2["Emulator"]
        DP["Data Pipeline"]
        FT["Fine-tuning Process"]
        EV["Evaluation"]
        
        A2 & E2 & DP --> FT
        FT --> EV
        EV --> TA["Tuned Adapter"]
    end
    
    A --> |"Transfer"| A2
    E --> |"Transfer"| E2
    TA --> |"Return"| AFM["Adapted Foundation Model"]
    FM --> AFM
```

Sources: README.md

This integration allows for efficient and privacy-preserving transfer learning where:
1. The model owner creates and shares the adapter and emulator
2. The data owner fine-tunes the adapter without access to the full model
3. The model owner receives the fine-tuned adapter and integrates it with their foundation model
4. Both parties maintain their privacy while achieving effective transfer learning

---

