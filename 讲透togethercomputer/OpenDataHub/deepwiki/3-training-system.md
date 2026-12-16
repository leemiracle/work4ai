<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenDataHub · page 3 Training System · fetched 2026-12-02 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/training_22_2_27.yaml](configs/training_22_2_27.yaml)
- [configs/training_22_2_28.yaml](configs/training_22_2_28.yaml)

</details>



## Purpose and Scope

The Training System in OpenDataHub is responsible for configuring, executing, and monitoring the training of large language models. This document provides a technical overview of the training system architecture, including configuration parameters, parallel training strategies, and dataset mixing techniques. For specific information about dataset structures used in training, see [Data Management System](#2).

## Training Configuration Overview

The Training System is governed by YAML configuration files found in the `configs/` directory. These configuration files define all aspects of the training process, from optimizer settings to dataset mixtures.

```mermaid
graph TD
    subgraph "Training Configuration"
        A["training_yaml_file"] --> B["optimizer"]
        A --> C["lr_scheduler"]
        A --> D["parallel_training"]
        A --> E["batch_size"]
        A --> F["sequence_length"]
        A --> G["precision"]
        A --> H["training_data"]
        
        B --> B1["optimizer_type"]
        B --> B2["learning_rate"]
        
        C --> C1["lr_scheduler_type"]
        C --> C2["peak_learning_rate"]
        C --> C3["warmup_steps"]
        
        D --> D1["world_size"]
        D --> D2["pipeline_parallel"]
        D --> D3["data_parallel"]
        
        D2 --> D21["pipeline_group_size"]
        D2 --> D22["pipeline_type"]
        
        D3 --> D31["data_group_size"]
        D3 --> D32["data_parallel_type"]
        
        E --> E1["per_data_worker_batch_size"]
        E --> E2["global_batch_size"]
        
        H --> H1["dataset_weights"]
    end
```

Sources: [configs/training_22_2_27.yaml:1-49](), [configs/training_22_2_28.yaml:1-51]()

### Configuration Parameters

Each training configuration contains the following key parameters:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| optimizer | Type and parameters for optimization algorithm | 8bit-adam, learning_rate: 1e-6 |
| lr_scheduler | Learning rate scheduling strategy | linear, peak_learning_rate: 1e-6, warmup_steps: 10 |
| parallel_training | Configuration for distributed training | world_size: 16, pipeline and data parallel settings |
| batch_size | Batch sizes for training | per_data_worker_batch_size: 128, global_batch_size: 256 |
| sequence_length | Maximum sequence length for training | 2048 |
| precision | Numerical precision for training | mixed precision fp16 |
| training_data | Dataset mixture with weights | unified_ni:0.2, unified_p3:0.5, etc. |

Sources: [configs/training_22_2_27.yaml:1-49](), [configs/training_22_2_28.yaml:1-51]()

## Parallel Training Architecture

The OpenDataHub training system employs a sophisticated parallel training architecture to efficiently scale across multiple devices. The system combines both pipeline parallelism and data parallelism strategies.

```mermaid
graph TD
    subgraph "Parallel Training Architecture"
        A["training_yaml_config"] --> B["world_size: 16"]
        
        A --> C["pipeline_parallel"]
        C --> C1["pipeline_group_size: 8"]
        C --> C2["pipeline_type: gpipe"]
        
        A --> D["data_parallel"]
        D --> D1["data_group_size: 2"]
        D --> D2["data_parallel_type: cocktail_sgd"]
        
        B --> E["16 Total GPUs/Workers"]
        C1 --> F["Model Split Across 8 GPUs"]
        D1 --> G["Data Split Across 2 Groups"]
        
        E & F & G --> H["Effective Training"]
    end
```

Sources: [configs/training_22_2_27.yaml:8-15](), [configs/training_22_2_28.yaml:8-15]()

### Pipeline Parallelism

Pipeline parallelism (GPipe) divides the model layers across multiple GPUs, allowing for training of larger models than would fit on a single GPU. Each GPU handles a subset of the model's layers and passes activations forward and gradients backward to adjacent GPUs.

Key parameters:
- **pipeline_group_size**: Determines how many GPUs share a single model (8 in the configurations)
- **pipeline_type**: The specific pipeline implementation (GPipe)

### Data Parallelism

Data parallelism distributes data processing across multiple worker groups, with each group processing different batches of data but maintaining a complete copy of the model.

Key parameters:
- **data_group_size**: Number of workers in each data-parallel group (2 in the configurations)
- **data_parallel_type**: The specific data parallelism algorithm (Cocktail SGD)

### Distributed Training Flow

```mermaid
sequenceDiagram
    participant Config as "Training Configuration"
    participant Scheduler as "Training Scheduler"
    participant PipelineGroups as "Pipeline Groups (x2)"
    participant DataWorkers as "Data Workers (x8)"
    participant Model as "Model Checkpoints"
    participant Log as "Training Log"
    
    Config->>Scheduler: Initialize training parameters
    Scheduler->>PipelineGroups: Distribute model across GPUs
    Scheduler->>DataWorkers: Assign dataset chunks
    
    loop Training Iterations
        DataWorkers->>DataWorkers: Load & preprocess data batch
        DataWorkers->>PipelineGroups: Feed data batches
        PipelineGroups->>PipelineGroups: Forward pass (pipeline stages)
        PipelineGroups->>PipelineGroups: Backward pass (gradient calculation)
        PipelineGroups->>PipelineGroups: Gradient synchronization (Cocktail SGD)
        PipelineGroups->>PipelineGroups: Apply optimizer updates
        PipelineGroups->>Scheduler: Report metrics
        Scheduler->>Log: Record training progress
    end
    
    Scheduler->>Model: Save checkpoint
    Scheduler->>Log: Finalize training log
```

Sources: [configs/training_22_2_27.yaml:8-15](), [README.md:62-75]()

## Dataset Mixing and Weighting

A key feature of the OpenDataHub training system is its ability to mix multiple datasets with specific weights. This approach allows for balanced training across diverse data sources and tasks.

```mermaid
graph TD
    subgraph "Dataset Mixing System"
        A["training_data"] --> B["Instruction Datasets"]
        A --> C["Dialog Datasets"]
        A --> D["Specialized Datasets"]
        
        B --> B1["unified_ni: 0.2"]
        B --> B2["unified_p3: 0.5"]
        B --> B3["unified_flan: 0.2"]
        
        C --> C1["unified_soda_dialog: 0.1"]
        C --> C2["unified_oscar_en_sample_dialog: 0.1"]
        
        D --> D1["unified_merged_code_xp3: 0.1"]
        D --> D2["unified_grade_school_math_instructions: 0.01"]
        D --> D3["unified_cot_instructions: 0.01"]
        
        B1 & B2 & B3 & C1 & C2 & D1 & D2 & D3 --> E["Dataset Sampler"]
        E --> F["Training Batches"]
    end
```

Sources: [configs/training_22_2_27.yaml:23-49](), [configs/training_22_2_28.yaml:23-51](), [README.md:13-25]()

### Dataset Weighting Strategy

The weights assigned to each dataset determine the probability of sampling examples from that dataset during training. Higher weights result in more examples from that dataset being used for training.

Key observations from the configuration files:
- Core instruction datasets (unified_ni, unified_p3, unified_flan) receive the highest weights (0.2-0.5)
- Dialog datasets receive medium weights (0.1)
- Specialized task datasets typically receive lower weights (0.01-0.05)

The dataset mixture can be adjusted between training runs to emphasize different capabilities. For example, `training_22_2_28.yaml` increases the weight for summarization datasets compared to `training_22_2_27.yaml`.

Sources: [configs/training_22_2_27.yaml:23-49](), [configs/training_22_2_28.yaml:23-51]()

## Training Workflow

The complete training workflow integrates configuration, dataset mixing, parallel training, and model output into a cohesive process.

```mermaid
graph LR
    subgraph "Training Workflow"
        A["Data Repository"] --> B["Dataset Definitions"]
        B --> C["Dataset Mixture"]
        
        D["Training Config YAML"] --> E["Optimizer & LR Settings"]
        D --> F["Parallel Training Config"]
        D --> C
        
        C & E & F --> G["Training Process"]
        G --> H["Training Log"]
        G --> I["Model Checkpoint"]
        
        H & I --> J["model.yaml"]
        J --> K["Model Deployment"]
    end
```

Sources: [README.md:62-75]()

### From Configuration to Deployment

1. **Configuration**: Training parameters are defined in a YAML file (e.g., `training_22_2_27.yaml`)
2. **Dataset Preparation**: Datasets are loaded and mixed according to specified weights
3. **Distributed Training**: Model is trained using combined pipeline and data parallelism
4. **Logging**: Training metrics and progress are recorded in a training log
5. **Model Output**: Trained model is saved as a checkpoint
6. **Model Reference**: A `model.yaml` file is created with information about where to find the model
7. **Deployment**: The model can be deployed to an API endpoint for inference

Sources: [README.md:62-75]()

## Training System Integration

The Training System integrates with other components of the OpenDataHub framework as follows:

```mermaid
graph TD
    subgraph "OpenDataHub System Integration"
        A["Data Management System"] --> B["Dataset Definitions"]
        B --> C["Training System"]
        C --> D["Trained Models"]
        D --> E["Model Deployment"]
        
        F["Contribution Workflow"] --> G["New Data Sources"]
        G --> B
        
        F --> H["Bug Reports"]
        H --> I["Training Improvements"]
        I --> C
    end
```

Sources: [README.md:77-99]()

The training system serves as the central component that transforms data from the Data Management System into trained models for deployment, with the Contribution Workflow providing continuous improvements through new data sources and bug reports.

---

