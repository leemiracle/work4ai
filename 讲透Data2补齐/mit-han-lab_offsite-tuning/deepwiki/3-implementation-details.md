<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/offsite-tuning · page 3 Implementation Details · fetched 2026-11-22 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [offsite_tuning/__init__.py](offsite_tuning/__init__.py)
- [offsite_tuning/run_clm.py](offsite_tuning/run_clm.py)

</details>



This document provides a technical deep dive into the code implementation of the Offsite-Tuning system. It covers the core implementation components, training pipeline, parameter-efficient fine-tuning methods, and other key technical aspects of the codebase. For a high-level overview of the Offsite-Tuning concept, see [Overview](#1). For architectural information, see [Architecture](#1.1).

## Core Implementation Structure

The implementation of Offsite-Tuning is centered around a modified causal language modeling training loop that supports knowledge distillation between teacher and student models, with parameter-efficient fine-tuning techniques.

```mermaid
flowchart TD
    subgraph "Training Pipeline Implementation"
        A["parse_args()"] --> B["setup_teacher_student()"]
        B --> C["get_raw_datasets()"]
        C --> D["get_tokenized_datasets()"]
        D --> E["get_lm_datasets()"]
        E --> F["Training Loop"]
        
        F --> G["Model Evaluation"]
        G --> H["Model Saving"]
        
        I["Optimizer Setup"] --> F
        J["LR Scheduler Setup"] --> F
        K["Parameter-Efficient Methods"] -.-> F
    end
    
    subgraph "Parameter-Efficient Methods"
        K --> K1["use_lora()"]
        K --> K2["use_adapter()"]
        K --> K3["use_bitfit()"]
    end
    
    subgraph "Knowledge Distillation"
        F --> KD1["to_teacher()"]
        F --> KD2["to_student()"]
        F --> KD3["get_kd_loss()"]
    end
```

Sources: [offsite_tuning/run_clm.py:76-85](), [offsite_tuning/run_clm.py:81-85](), [offsite_tuning/run_clm.py:235-242]()

## Training Pipeline Implementation

The training pipeline is implemented in `run_clm.py`, which handles the entire process from data processing to model training and evaluation. The main functionality includes:

### Model and Data Setup

```mermaid
flowchart LR
    subgraph "Model Setup"
        A["AutoModelForCausalLM"] --> B["setup_teacher_student()"]
        B --> C["Teacher Model"]
        B --> D["Student Model"]
        B --> E["Adapter"]
    end
    
    subgraph "Data Processing"
        F["get_raw_datasets()"] --> G["get_tokenized_datasets()"]
        G --> H["get_lm_datasets()"]
        H --> I["DataLoader"]
    end
    
    J["Accelerator Setup"] --> Training["Training Loop"]
    C & D & E --> Training
    I --> Training
```

The training pipeline begins with:

1. **Argument Parsing and Setup**: Configuration options are parsed and the accelerator is initialized for distributed training
2. **Model Loading**: The base model is loaded and configured as teacher/student
3. **Dataset Processing**: Raw datasets are processed through a pipeline that tokenizes and formats them for language modeling
4. **Parameter-Efficient Setup**: The appropriate parameter-efficient fine-tuning method is applied to the model

Sources: [offsite_tuning/run_clm.py:92-103](), [offsite_tuning/run_clm.py:134-174](), [offsite_tuning/run_clm.py:176-212](), [offsite_tuning/run_clm.py:235-242]()

### Training Loop

The core training loop implements an epoch-based training procedure with gradient accumulation and periodic evaluation:

```mermaid
flowchart TD
    Start["for epoch in range(epochs)"] --> B["for batch in train_dataloader"]
    B --> C["Model Forward Pass"]
    C --> D["Calculate LM Loss"]
    
    subgraph "Knowledge Distillation"
        D --> E["get_kd_loss()"]
        E --> F["Combined Loss = lm_weight * lm_loss + kd_weight * kd_loss"]
    end
    
    F --> G["Backward Pass"]
    G --> H["Gradient Accumulation"]
    H --> I["Optimizer Step"]
    I --> J["LR Scheduler Step"]
    
    J --> K{"Completed Steps % eval_steps == 0"}
    K -->|Yes| L["Evaluate Model"]
    L --> M["Log Metrics"]
    M --> N["Save Best Model"]
    
    K -->|No| B
    N --> B
    
    B -->|End of Epoch| Start
```

Key implementation details:

1. **Gradient Accumulation**: The training loop uses the Accelerator's accumulate context to handle gradient accumulation [offsite_tuning/run_clm.py:396-425]()
2. **Loss Calculation**: Both language modeling loss and knowledge distillation loss are calculated and combined [offsite_tuning/run_clm.py:398-405]()
3. **Periodic Evaluation**: The model is evaluated every `eval_steps` steps [offsite_tuning/run_clm.py:434-492]()
4. **Teacher-Student Switching**: The code switches between teacher and student modes for evaluation using `to_teacher()` and `to_student()` [offsite_tuning/run_clm.py:351-359](), [offsite_tuning/run_clm.py:436-440]()

Sources: [offsite_tuning/run_clm.py:380-494](), [offsite_tuning/run_clm.py:396-425](), [offsite_tuning/run_clm.py:434-492]()

## Parameter-Efficient Fine-Tuning Implementation

The system supports multiple parameter-efficient fine-tuning methods, which are implemented as functions that modify the model architecture:

### LoRA Implementation

Low-Rank Adaptation (LoRA) is implemented through the `use_lora()` function, which adds low-rank adapters to the model's linear layers:

```mermaid
flowchart LR
    subgraph "LoRA Implementation"
        A["Original Linear Layer"] --> B["use_lora()"]
        B --> C["Modified Linear Layer"]
        C --> D["Original Weight (Frozen)"]
        C --> E["Low-Rank Update (ΔW = BA)"]
        E --> F["Matrix A (r × k)"]
        E --> G["Matrix B (k × r)"]
    end
```

Sources: [offsite_tuning/run_clm.py:235-236](), [offsite_tuning/param_efficient.py]()

### Adapter Implementation

Adapters are implemented through the `use_adapter()` function, which inserts adapter modules with bottleneck architecture into the model:

```mermaid
flowchart TD
    subgraph "Adapter Implementation"
        A["Transformer Layer"] --> B["use_adapter()"]
        B --> C["Modified Layer"]
        C --> D["Original Path (Frozen)"]
        C --> E["Adapter Path"]
        E --> F["Down Projection"]
        F --> G["Activation"]
        G --> H["Up Projection"]
        H --> I["Layer Output"]
        D --> I
    end
```

Sources: [offsite_tuning/run_clm.py:238-239](), [offsite_tuning/param_efficient.py]()

### BitFit Implementation

BitFit selectively trains only the bias terms in the model, which is implemented through the `use_bitfit()` function:

```mermaid
flowchart LR
    subgraph "BitFit Implementation"
        A["Model Parameters"] --> B["use_bitfit()"]
        B --> C["Weight Matrices (Frozen)"]
        B --> D["Bias Terms (Trainable)"]
    end
```

Sources: [offsite_tuning/run_clm.py:241-242](), [offsite_tuning/param_efficient.py]()

## Knowledge Distillation Implementation

The knowledge distillation process is a key component of Offsite-Tuning, allowing the student model to learn from the teacher's outputs:

```mermaid
flowchart TD
    subgraph "Knowledge Distillation Flow"
        A["Input Batch"] --> T["Teacher Model"]
        A --> S["Student Model"]
        
        T --> TO["Teacher Logits/Hidden States"]
        S --> SO["Student Logits/Hidden States"]
        
        TO & SO --> KD["get_kd_loss()"]
        KD --> L["KD Loss"]
        
        S --> LM["Language Modeling Loss"]
        
        L & LM --> CL["Combined Loss"]
        CL --> BP["Backward Pass"]
    end
```

The implementation involves:

1. **Teacher-Student Toggling**: Functions `to_teacher()` and `to_student()` switch between teacher and student modes [offsite_tuning/run_clm.py:351-359]()
2. **KD Loss Calculation**: The `get_kd_loss()` function computes the knowledge distillation loss based on the difference between teacher and student outputs [offsite_tuning/run_clm.py:400-402]()
3. **Loss Weighting**: The language modeling loss and KD loss are combined with configurable weights [offsite_tuning/run_clm.py:404-405]()

Sources: [offsite_tuning/run_clm.py:351-359](), [offsite_tuning/run_clm.py:400-402](), [offsite_tuning/run_clm.py:404-405]()

## Evaluation Process Implementation

Model evaluation is implemented through the `eval_epoch()` function, which computes the loss and perplexity on the validation dataset:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["eval_epoch()"] --> B["Model in eval mode"]
        B --> C["Process Validation Batches"]
        C --> D["Calculate Loss"]
        D --> E["Compute Mean Loss"]
        E --> F["Calculate Perplexity"]
        
        G["Training Loop"] -->|"Every eval_steps"| H["Evaluate Teacher"]
        G -->|"Every eval_steps"| I["Evaluate Student"]
        H & I --> J["Log Metrics"]
        J --> K["Check for Best Model"]
        K -->|"If best"| L["Save Model"]
    end
```

Key implementation details:

1. **Loss Calculation**: The model is evaluated on the validation dataset to compute the loss [offsite_tuning/run_clm.py:334-339]()
2. **Perplexity Computation**: Perplexity is calculated as exp(eval_loss) [offsite_tuning/run_clm.py:343-347]()
3. **Best Model Tracking**: The system tracks the best model based on perplexity [offsite_tuning/run_clm.py:465-466]()
4. **Metric Logging**: Evaluation metrics are logged for monitoring [offsite_tuning/run_clm.py:451-463]()

Sources: [offsite_tuning/run_clm.py:331-349](), [offsite_tuning/run_clm.py:434-466]()

## Model Saving Implementation

The model saving process is implemented to save different components based on configuration:

```mermaid
flowchart TD
    subgraph "Model Saving Process"
        A["Evaluation Complete"] --> B{"Is Best Model?"}
        B -->|Yes| C["Save Model Components"]
        C --> D{"Which Components?"}
        D -->|"save_module=student"| E["Save Student Model"]
        D -->|"save_module=adapter"| F["Save Adapter"]
        D -->|"save_module=all"| G["Save Both"]
        
        B -->|Yes| H["Save Results JSON"]
    end
```

Key implementation details:

1. **Conditional Saving**: Models are saved only if they achieve the best perplexity so far [offsite_tuning/run_clm.py:465-468]()
2. **Configurable Components**: The system can save the student model, adapter, or both based on the `save_module` argument [offsite_tuning/run_clm.py:470-477]()
3. **Results Tracking**: A JSON file with all results is saved for easy reference [offsite_tuning/run_clm.py:482-492]()

Sources: [offsite_tuning/run_clm.py:468-492]()

## Utility Functions

The implementation includes several utility functions that support the core functionality:

```mermaid
flowchart LR
    subgraph "Utility Functions"
        A["setup_teacher_student()"] --> B["Model Setup"]
        C["to_teacher()"] --> D["Switch to Teacher Mode"]
        E["to_student()"] --> F["Switch to Student Mode"]
        G["get_kd_loss()"] --> H["KD Loss Calculation"]
        I["save_state_dict()"] --> J["Model Saving"]
    end
```

These utility functions handle:

1. **Teacher-Student Setup**: Setting up the teacher and student models with the appropriate configuration
2. **Mode Switching**: Toggling between teacher and student modes for evaluation and training
3. **Loss Calculation**: Computing the knowledge distillation loss
4. **Model Saving**: Saving model components in the appropriate format

Sources: [offsite_tuning/run_clm.py:76-85](), [offsite_tuning/utils.py]()

## Dataset Processing Pipeline

The dataset processing pipeline is implemented through several functions that handle different stages of data preparation:

```mermaid
flowchart LR
    subgraph "Dataset Processing Pipeline"
        A["get_raw_datasets()"] --> B["Raw Datasets"]
        B --> C["get_tokenized_datasets()"]
        C --> D["Tokenized Datasets"]
        D --> E["get_lm_datasets()"]
        E --> F["Language Modeling Datasets"]
        
        G["Special Case"] --> H["process_text2text_datasets()"]
        H --> F
    end
```

Key implementation details:

1. **Raw Dataset Loading**: The `get_raw_datasets()` function loads datasets based on configuration [offsite_tuning/run_clm.py:177]()
2. **Tokenization**: The `get_tokenized_datasets()` function handles tokenization of the raw datasets [offsite_tuning/run_clm.py:191-192]()
3. **LM Formatting**: The `get_lm_datasets()` function formats the datasets for language modeling [offsite_tuning/run_clm.py:194-195]()
4. **Special Case Handling**: Special cases like text-to-text datasets are handled separately [offsite_tuning/run_clm.py:177-179]()

Sources: [offsite_tuning/run_clm.py:176-195](), [offsite_tuning/data.py]()

## Conclusion

The implementation of Offsite-Tuning centers around a modified causal language modeling training loop that incorporates:

1. **Teacher-Student Knowledge Distillation**: Allowing knowledge transfer between the original model and the student
2. **Parameter-Efficient Fine-Tuning**: Reducing the number of trainable parameters through LoRA, Adapters, or BitFit
3. **Efficient Evaluation**: Periodic evaluation of both teacher and student models
4. **Selective Model Saving**: Saving only the best model components based on performance

This implementation enables the privacy-preserving transfer learning approach described in the system overview while maintaining computational efficiency and performance.

---

