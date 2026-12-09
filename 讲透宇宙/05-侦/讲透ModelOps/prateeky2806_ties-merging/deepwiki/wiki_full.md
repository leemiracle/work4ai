# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the TIES-Merging repository, which implements a research system for resolving parameter interference when merging multiple finetuned language models. The system enables training individual task-specific models and then combining them into a single multi-task model using the novel TIES (Trim, Elect Sign) algorithm.

This overview covers the research problem, core algorithm concepts, and system architecture. For detailed implementation guides, see [Getting Started](#2). For in-depth algorithm explanations, see [TIES Algorithm Deep Dive](#3). For specific component documentation, see [System Architecture](#4).

## Research Problem and Solution

The TIES-Merging system addresses a fundamental challenge in multi-task learning: how to combine multiple task-specific finetuned models without degrading performance due to parameter interference. Traditional model averaging approaches often fail because parameters from different tasks may conflict or cancel each other out.

**The Problem**: When multiple models finetuned on different tasks are averaged together, conflicting parameter updates can reduce the effectiveness of the merged model.

**The Solution**: TIES-Merging implements a four-step algorithm:
1. **Trim**: Remove redundant parameters using top-k selection
2. **Elect**: Resolve sign conflicts through majority voting  
3. **Sign**: Apply consistent parameter directions
4. **Merge**: Aggregate parameters using disjoint mean

The system supports both T5-Large and IA3 model architectures and provides comprehensive evaluation across multiple datasets and prompts.

Sources: [README.md:1-131]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Core Systems"
        training["src/training.py<br/>Training System"]
        inference["src/inference.py<br/>Evaluation System"] 
        ties_merging["src/ties_merging.py<br/>Model Merging System"]
    end
    
    subgraph "Configuration Layer"
        t5_base["configs/t5_base.json"]
        t5_large["configs/t5_large.json"]
        ia3_base["configs/ia3_base.json"]
    end
    
    subgraph "Data Pipeline"
        dataset_readers["src/data/dataset_readers.py"]
        batcher["src/data/Batcher.py"]
        pytorch_dataset["src/data/PytorchDataset.py"]
    end
    
    subgraph "Model Management"
        model_config["src/model/ModelConfig.py"]
        checkpointer["src/model/Checkpointer.py"]
    end
    
    subgraph "Evaluation Framework"
        scorer["src/eval/Scorer.py"]
        evaluator["src/eval/Evaluator.py"]
    end
    
    subgraph "Storage"
        checkpoints["Finetuned Models"]
        merged_models["Merged Models"]
    end
    
    t5_base --> training
    t5_large --> inference
    t5_large --> ties_merging
    ia3_base --> ties_merging
    
    dataset_readers --> batcher
    batcher --> pytorch_dataset
    pytorch_dataset --> training
    pytorch_dataset --> inference
    
    model_config --> training
    model_config --> inference  
    model_config --> ties_merging
    checkpointer --> training
    
    training --> checkpoints
    checkpoints --> ties_merging
    ties_merging --> merged_models
    
    inference --> scorer
    scorer --> evaluator
    
    checkpoints --> inference
    merged_models --> inference
```

The architecture consists of three main processing systems that share common configuration, data pipeline, and model management components. Each system operates independently but uses shared infrastructure for consistency and efficiency.

Sources: [README.md:27-116](), [src/training.py](), [src/inference.py](), [src/ties_merging.py]()

## Core System Components

```mermaid
graph LR
    subgraph "Training Pipeline"
        train_data["Training Data<br/>(T5 Mixtures)"]
        training_py["training.py<br/>- Main training loop<br/>- Gradient accumulation<br/>- Checkpointing"]
        finetuned_models["Finetuned Models<br/>(Task-specific)"]
    end
    
    subgraph "Merging Pipeline"
        multiple_checkpoints["Multiple Checkpoints<br/>(Different Tasks)"]
        ties_merging_py["ties_merging.py<br/>- Basic averaging<br/>- Task vectors<br/>- TIES algorithm"]
        merged_model["Merged Model<br/>(Multi-task)"]
    end
    
    subgraph "Evaluation Pipeline"
        eval_data["Evaluation Data<br/>(Validation sets)"]
        inference_py["inference.py<br/>- Multiple prompts<br/>- Metric computation<br/>- Result logging"]
        results["Evaluation Results<br/>(Scores & Metrics)"]
    end
    
    train_data --> training_py
    training_py --> finetuned_models
    
    finetuned_models --> multiple_checkpoints
    multiple_checkpoints --> ties_merging_py
    ties_merging_py --> merged_model
    
    eval_data --> inference_py
    finetuned_models --> inference_py
    merged_model --> inference_py
    inference_py --> results
```

### Training System
The training system ([src/training.py]()) handles model finetuning on individual tasks. It supports distributed training, gradient accumulation, and automatic checkpointing through the `Checkpointer` class.

### Model Merging System  
The merging system ([src/ties_merging.py]()) implements three merging strategies:
- **Basic Averaging**: Simple parameter averaging across models
- **Task Vectors**: Linear scaling of task-specific parameter differences  
- **TIES-Merging**: Advanced algorithm with trim, elect, sign, and merge steps

### Evaluation System
The evaluation system ([src/inference.py]()) provides comprehensive model assessment with support for multiple prompts, various metrics, and result aggregation through the `Scorer` and `Evaluator` classes.

Sources: [README.md:27-116](), [src/training.py](), [src/inference.py](), [src/ties_merging.py]()

## TIES Algorithm Overview

The TIES algorithm addresses parameter interference through a structured four-step process:

| Step | Purpose | Implementation |
|------|---------|----------------|
| **Trim** | Remove redundant parameters | Top-k selection (`topk20`) |
| **Elect** | Resolve sign conflicts | Majority voting (`mass`) |  
| **Sign** | Apply consistent directions | Parameter sign alignment |
| **Merge** | Aggregate parameters | Disjoint mean (`dis-mean`) |

The algorithm parameters are configurable through function strings like `topk20_mass_dis-mean_linear+0.8+2.51+0.1`, where:
- `topk20`: Keep top 20% of parameters by magnitude
- `mass`: Use majority voting for sign conflicts
- `dis-mean`: Apply disjoint mean aggregation  
- `linear+0.8+2.51+0.1`: Linear scaling from 0.8 to 2.51 in 0.1 increments

Sources: [README.md:78-87](), [README.md:107-116]()

## Model Architecture Support

The system supports two primary model architectures with specialized configurations:

### T5-Large Architecture
- Configuration: [configs/t5_large.json]()
- Evaluation dataset: `t5_mixture`
- Full model parameter merging
- Usage examples in [README.md:60-88]()

### IA3 Architecture  
- Configuration: [configs/ia3_base.json]()
- Evaluation dataset: `T0_held_out` 
- Adapter parameter merging only
- Multiple prompt evaluation support
- Usage examples in [README.md:90-116]()

Both architectures share the same core merging algorithms but differ in their parameter scope and evaluation procedures. The IA3 approach focuses on merging only the adapter parameters while keeping the base model frozen.

Sources: [README.md:37-55](), [README.md:90-116](), [configs/t5_large.json](), [configs/ia3_base.json]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)
- [requirements.txt](requirements.txt)

</details>



This document provides step-by-step instructions for setting up the TIES-Merging environment and running your first experiments. It covers installation, basic configuration, and essential usage patterns for the three core system components: training, evaluation, and model merging.

For detailed information about the TIES algorithm implementation, see [TIES Algorithm Deep Dive](#3). For comprehensive system architecture overview, see [System Architecture](#4).

## Prerequisites and Dependencies

The TIES-Merging system requires Python 3.7+ with CUDA support for GPU acceleration. The system supports both T5-Large and IA3 model architectures with distributed training capabilities.

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `transformers` | 4.24.0 | Hugging Face model implementations |
| `torch` | 1.12.1+cu113 | PyTorch with CUDA 11.3 support |
| `datasets` | 2.8.0 | Hugging Face datasets integration |
| `wandb` | Latest | Experiment tracking and logging |
| `evaluate` | Latest | Model evaluation metrics |

Sources: [requirements.txt:1-14](), [environment.yml:273-279]()

## Installation Setup

### Environment Setup Workflow

```mermaid
graph TD
    subgraph "Setup Process"
        A[Create Virtual Environment] --> B[Install Dependencies]
        B --> C[Download Story Cloze Dataset]
        C --> D[Configure Dataset Paths]
        D --> E[Set Model Storage Paths]
        E --> F[Verify Installation]
    end
    
    subgraph "File Modifications Required"
        G["data/dataset_readers.py<br/>StoryClozeReader class"]
        H["utils/merge_utils.py<br/>Model storage paths"]
    end
    
    subgraph "External Resources"
        I["Story Cloze Dataset<br/>(Manual Download)"]
        J["IA3 Checkpoints<br/>(Google Drive)"]
    end
    
    C --> G
    D --> H
    C --> I
    E --> J
```

Sources: [README.md:9-25]()

### Step-by-Step Installation

1. **Create and activate virtual environment:**
```bash
python3 -m venv env
source env/bin/activate
```

2. **Install Python dependencies:**
```bash
python -m pip install -r requirements.txt -f https://download.pytorch.org/whl/cu113/torch_stable.html
```

3. **Download Story Cloze Dataset:**
   - Download the dataset manually
   - Update the path in [data/dataset_readers.py]() `StoryClozeReader` class

4. **Configure model storage paths:**
   - Set the path for finetuned models in [utils/merge_utils.py]()

5. **Access pre-trained checkpoints:**
   - IA3 checkpoints are available at the provided Google Drive link

Sources: [README.md:11-25]()

## Quick Start Workflow

The system provides three main entry points that correspond to the core functionality:

```mermaid
graph TD
    subgraph "Configuration Files"
        C1["configs/t5_base.json<br/>T5 Base Config"]
        C2["configs/t5_large.json<br/>T5 Large Config"]
        C3["configs/ia3_base.json<br/>IA3 Config"]
    end
    
    subgraph "Core Scripts"
        T["src/training.py<br/>Model Training"]
        I["src/inference.py<br/>Model Evaluation"]
        M["src/ties_merging.py<br/>Model Merging"]
    end
    
    subgraph "Data Pipeline"
        D["data/dataset_readers.py<br/>Dataset Loading"]
        B["src/data/Batcher.py<br/>Batch Processing"]
    end
    
    subgraph "Output Artifacts"
        FC["Finetuned Checkpoints"]
        ER["Evaluation Results"]
        MM["Merged Models"]
    end
    
    C1 --> T
    C2 --> I & M
    C3 --> I & M
    
    D --> B --> T & I
    
    T --> FC
    I --> ER
    M --> MM
    FC --> M
```

Sources: [README.md:27-116]()

## Basic Usage Examples

### Training Models

Train a T5 base model on a specific task with custom batch configuration:

```bash
python src/training.py -c configs/t5_base.json -k \
    train_batch_size=8 \
    gradient_accumulation_factor=1 \
    project_name=training \
    experiment_name=test \
    train_dataset=rte \
    train_dataset_mixture=None \
    num_batches=2
```

**Key Parameters:**
- `-c`: Configuration file path
- `-k`: Keyword arguments for runtime overrides
- `train_dataset`: Specific dataset for training
- `project_name`: WandB project identifier

Sources: [README.md:31-33]()

### Model Evaluation

#### IA3 Multi-Prompt Evaluation

Evaluate an IA3 model across multiple prompts and report median performance:

```bash
path_to_checkpoint="# path to your checkpoint"
eval_split="validation"
dataset="rte"

python ./src/inference.py -c configs/ia3_base.json \
    --multiple_prompts -i ${dataset} \
    --kwargs checkpoint_to_directly_load_model=${path_to_checkpoint} \
    split=${eval_split} \
    project_name=ia3 \
    experiment_name=${dataset}
```

#### T5-Large Single Evaluation

```bash
python ./src/inference.py -c configs/t5_large.json \
    -i ${dataset} \
    --kwargs checkpoint_to_directly_load_model=${path_to_checkpoint} \
    split=${eval_split} \
    project_name=t5-large \
    experiment_name=${dataset}
```

Sources: [README.md:37-55]()

### Model Merging Strategies

The system supports three merging approaches with different complexity levels:

#### Basic Averaging
Simple parameter averaging across models:

```bash
python ./src/ties_merging.py -c configs/t5_large.json \
    -i t5_mixture -m t5_mixture -f basic_mean \
    --kwargs split=${eval_split} \
    project_name=t5-large \
    experiment_name=mean
```

#### Task Vector Merging
Linear scaling of task vectors with lambda parameter sweep:

```bash
eval_function="task-vector_linear+0.1+1.01+0.1"
python ./src/ties_merging.py -c configs/t5_large.json \
    -i t5_mixture -m t5_mixture -f ${eval_function} \
    --kwargs split=${eval_split} \
    project_name=t5-large \
    experiment_name=task_vectors
```

#### TIES-Merging Algorithm
Advanced merging with conflict resolution:

```bash
redundant="topk20"
elect="mass"
agg="dis-mean"
scale="linear+0.8+2.51+0.1"

python ./src/ties_merging.py -c configs/t5_large.json \
    -i t5_mixture -m t5_mixture \
    -f ${redundant}_${elect}_${agg}_${scale} \
    --kwargs split=${eval_split} \
    project_name=t5-large \
    experiment_name=ties
```

**TIES Parameters:**
- `redundant`: Parameter trimming strategy (`topk20`)
- `elect`: Conflict resolution method (`mass`)
- `agg`: Aggregation approach (`dis-mean`)
- `scale`: Scaling function with range specification

Sources: [README.md:58-116]()

## Configuration Files Overview

The system uses JSON configuration files to define model architecture, training parameters, and evaluation settings:

| Configuration | Purpose | Key Settings |
|---------------|---------|--------------|
| `configs/t5_base.json` | T5 base model training | Batch size, learning rate, model size |
| `configs/t5_large.json` | T5 large model operations | Large model-specific parameters |
| `configs/ia3_base.json` | IA3 model configuration | IA3-specific training settings |

Each configuration file contains:
- Model architecture specifications
- Training hyperparameters
- Dataset mixture definitions
- Evaluation metric configurations

For comprehensive configuration documentation, see [Configuration Reference](#6).

Sources: [README.md:31-116]()

## Verification and Next Steps

After completing the setup, verify your installation by running a minimal training example:

```bash
python src/training.py -c configs/t5_base.json -k num_batches=1
```

**Next Steps:**
1. Explore the [TIES Algorithm Deep Dive](#3) for implementation details
2. Review [System Architecture](#4) for component interactions
3. Consult [Evaluation Framework](#7) for advanced evaluation patterns
4. Check [Development Setup](#9) for contribution guidelines

The system is now ready for training models, conducting evaluations, and experimenting with different merging strategies using the TIES algorithm.

Sources: [README.md:1-131]()

---

# Page: TIES Algorithm Deep Dive

# TIES Algorithm Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ties_minimal.ipynb](src/ties_minimal.ipynb)

</details>



This document provides a comprehensive technical explanation of the TIES-Merging algorithm, covering its mathematical foundations, implementation details, and comparison with alternative model merging strategies. The material focuses on the core algorithmic components and their code implementations within the repository.

For information about system architecture and how TIES fits into the broader framework, see [System Architecture](#4). For practical usage examples and configuration, see [Getting Started](#2).

## Problem Formulation and Mathematical Foundation

The TIES-Merging algorithm addresses the challenge of merging multiple task-specific fine-tuned models while resolving parameter interference. The fundamental concept operates on **task vectors**, which represent the parameter differences between fine-tuned models and their shared pre-trained base model.

Given a pre-trained model θ₀ and multiple fine-tuned models θ₁, θ₂, ..., θₙ, task vectors are computed as:

```
τᵢ = θᵢ - θ₀
```

The goal is to merge these task vectors into a single unified vector τ̂ that preserves capabilities from all source tasks while minimizing interference.

### Core Algorithm Components

```mermaid
graph TD
    subgraph "Input Processing"
        PTM["Pre-trained Model θ₀"]
        FT1["Fine-tuned Model θ₁"]
        FT2["Fine-tuned Model θ₂"]
        FTN["Fine-tuned Model θₙ"]
    end
    
    subgraph "Task Vector Creation"
        TV1["Task Vector τ₁ = θ₁ - θ₀"]
        TV2["Task Vector τ₂ = θ₂ - θ₀"]
        TVN["Task Vector τₙ = θₙ - θ₀"]
    end
    
    subgraph "TIES Algorithm Steps"
        TRIM["1. TRIM: topk_values_mask()"]
        ELECT["2. ELECT: resolve_sign()"]  
        SIGN["3. SIGN: Apply Majority Direction"]
        MERGE["4. MERGE: disjoint_merge()"]
    end
    
    subgraph "Output"
        FINAL["Merged Model θ̂ = θ₀ + λτ̂"]
    end
    
    PTM --> TV1 & TV2 & TVN
    FT1 --> TV1
    FT2 --> TV2
    FTN --> TVN
    
    TV1 & TV2 & TVN --> TRIM
    TRIM --> ELECT
    ELECT --> SIGN
    SIGN --> MERGE
    MERGE --> FINAL
```

**Sources:** [src/ties_minimal.ipynb:277-294](), [README.md:78-87]()

## Step 1: TRIM - Redundant Parameter Removal

The trimming step eliminates parameters with small magnitudes that contribute minimally to task performance but may cause interference when merged. This is implemented via top-k selection based on parameter magnitude.

### Implementation Details

The `topk_values_mask` function performs magnitude-based parameter selection:

```mermaid
graph LR
    subgraph "topk_values_mask Function"
        INPUT["Task Vectors Matrix M"]
        RESHAPE["Reshape to (n_models, n_params)"]
        TOPK["K-th Value Selection by Magnitude"]
        MASK["Create Boolean Mask"]
        APPLY["Apply Mask: M * mask"]
    end
    
    INPUT --> RESHAPE
    RESHAPE --> TOPK
    TOPK --> MASK
    MASK --> APPLY
```

The algorithm keeps the top (1-K)% parameters by magnitude for each model, where K is the trimming threshold (typically 20% as shown in examples).

**Key Parameters:**
- `K`: Trimming percentage (e.g., 20 for top 80% retention)
- `return_mask`: Boolean flag for mask return

**Sources:** [src/ties_minimal.ipynb:207-228](), [README.md:81-86]()

## Step 2: ELECT - Sign Conflict Resolution

After trimming, parameters may have conflicting signs across different task vectors. The election step resolves these conflicts using majority voting to determine the dominant direction for each parameter.

### Sign Resolution Algorithm

```mermaid
graph TD
    subgraph "resolve_sign Function Flow"
        TRIMMED["Trimmed Task Vectors"]
        SUMAXIS["Sum Across Models: sum(dim=0)"]
        SIGNFUNC["Apply torch.sign()"]
        MAJORITY["Majority Sign Determination"]
        ZEROS["Handle Zero Cases"]
        RESOLVED["Final Sign Vector"]
    end
    
    TRIMMED --> SUMAXIS
    SUMAXIS --> SIGNFUNC  
    SIGNFUNC --> MAJORITY
    MAJORITY --> ZEROS
    ZEROS --> RESOLVED
    
    subgraph "resolve_zero_signs Function"
        ZEROCHECK["Identify Zero Elements"]
        MAJORITYDIR["Compute Majority Direction"]
        ASSIGN["Assign Majority Sign to Zeros"]
    end
    
    ZEROS --> ZEROCHECK
    ZEROCHECK --> MAJORITYDIR
    MAJORITYDIR --> ASSIGN
```

The `resolve_sign` function computes the element-wise sum across all task vectors and applies the sign function to determine the dominant direction. Zero values are resolved using the overall majority direction.

**Sources:** [src/ties_minimal.ipynb:240-243](), [src/ties_minimal.ipynb:230-237]()

## Step 3: SIGN - Consistent Direction Application

This step ensures all selected parameters align with the elected signs, creating consistency in parameter directions before aggregation.

## Step 4: MERGE - Disjoint Aggregation

The final merging step aggregates parameters using disjoint sets based on the resolved signs. Only parameters that agree with the majority direction contribute to the final merged vector.

### Disjoint Merge Implementation

```mermaid
graph TD
    subgraph "disjoint_merge Function"
        SIGNED["Sign-Resolved Vectors"]
        SELECT["Select Matching Sign Parameters"]
        AGG["Apply Aggregation Method"]
        RESULT["Merged Task Vector"]
    end
    
    subgraph "Aggregation Methods"
        MEAN["Mean: sum/count"]
        SUM["Sum: direct addition"]
        MAX["Max: maximum magnitude"]
    end
    
    SIGNED --> SELECT
    SELECT --> AGG
    AGG --> RESULT
    
    AGG --> MEAN & SUM & MAX
```

The `disjoint_merge` function supports multiple aggregation strategies:
- **dis-mean**: Average of parameters with matching signs
- **dis-sum**: Sum of parameters with matching signs  
- **dis-max**: Maximum magnitude with sign preservation

**Sources:** [src/ties_minimal.ipynb:246-275]()

## Complete TIES Implementation

The `ties_merging` function orchestrates all four steps:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `ties_merging` | Main orchestration | `reset_thresh`, `merge_func` |
| `topk_values_mask` | Parameter trimming | `K` (threshold percentage) |
| `resolve_sign` | Sign conflict resolution | Method: "majority" |
| `disjoint_merge` | Final aggregation | `merge_func`: "dis-mean", "dis-sum", "dis-max" |

**Sources:** [src/ties_minimal.ipynb:277-294]()

## Comparison with Alternative Methods

### Task Vector Merging

Simple task vector merging averages all task vectors without conflict resolution:

```mermaid
graph LR
    subgraph "Task Vector Method"
        TV["Task Vectors"]
        SUM["Simple Summation"]
        SCALE["Scale by λ"]
        ADD["Add to Pre-trained Model"]
    end
    
    TV --> SUM
    SUM --> SCALE
    SCALE --> ADD
```

**Sources:** [src/ties_minimal.ipynb:367-371]()

### Method Comparison Table

| Method | Conflict Resolution | Parameter Selection | Aggregation |
|--------|-------------------|-------------------|-------------|
| Basic Averaging | None | All parameters | Simple mean |
| Task Vectors | None | All parameters | Scaled sum |
| TIES-Merging | Majority voting | Top-k selection | Disjoint aggregation |

## Configuration Parameters

The TIES algorithm exposes several key configuration parameters through command-line arguments:

| Parameter | Example Values | Description |
|-----------|---------------|-------------|
| `redundant` | `topk20` | Trimming threshold (20% removal) |
| `elect` | `mass` | Sign resolution method |
| `agg` | `dis-mean` | Aggregation strategy |
| `scale` | `linear+0.8+2.51+0.1` | Scaling factor range |

**Example Usage:**
```bash
python ./src/ties_merging.py -c configs/t5_large.json -i t5_mixture -m t5_mixture -f topk20_mass_dis-mean_linear+0.8+2.51+0.1
```

**Sources:** [README.md:78-87](), [README.md:107-115]()

## Model State Management

The implementation includes utilities for converting between model state dictionaries and flat parameter vectors to enable efficient mathematical operations:

### Key Utility Functions

```mermaid
graph TD
    subgraph "State Dict Utilities"
        SD2V["state_dict_to_vector()"]
        V2SD["vector_to_state_dict()"]
        CHECK["check_parameterNamesMatch()"]
        EQUAL["check_state_dicts_equal()"]
    end
    
    subgraph "Model Processing"
        STATEDICT["Model State Dict"]
        VECTOR["Flat Parameter Vector"]
        OPERATIONS["Mathematical Operations"]
    end
    
    STATEDICT --> SD2V
    SD2V --> VECTOR
    VECTOR --> OPERATIONS
    OPERATIONS --> VECTOR
    VECTOR --> V2SD
    V2SD --> STATEDICT
```

These utilities handle the conversion between PyTorch state dictionaries and flat tensors, enabling efficient vectorized operations on model parameters while preserving model structure.

**Sources:** [src/ties_minimal.ipynb:34-96]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the TIES-Merging system architecture, focusing on the three core subsystems and their interactions. The TIES-Merging framework consists of three main components: the Training System, Model Merging System, and Evaluation System, which work together to enable multi-task model merging using the TIES algorithm.

For detailed information about individual subsystems, see [Training System](#4.1), [Model Merging System](#4.2), and [Evaluation System](#4.3). For data pipeline specifics, see [Data Pipeline](#5). For configuration details, see [Configuration Reference](#6).

## System Overview

The TIES-Merging architecture follows a three-tier design where each major system operates independently but shares common infrastructure components for configuration, data management, and model state handling.

### Core System Components

| System | Entry Point | Primary Function | Key Dependencies |
|--------|------------|------------------|------------------|
| Training System | `src/training.py` | Fine-tune models on individual tasks | `src/model/`, `src/data/` |
| Model Merging System | `src/ties_merging.py` | Merge multiple task-specific models | `utils/merge_utils.py` |
| Evaluation System | `src/inference.py` | Evaluate merged and individual models | `src/eval/` |

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigT5["configs/t5_base.json"]
        ConfigIA3["configs/ia3_base.json"]
        ConfigLarge["configs/t5_large.json"]
    end
    
    subgraph "Training System"
        TrainingPy["src/training.py"]
        ModelConfig["src/model/ModelConfig.py"]
        Checkpointer["src/model/Checkpointer.py"]
    end
    
    subgraph "Data Management"
        DataReaders["src/data/dataset_readers.py"]
        Batcher["src/data/Batcher.py"]
        PytorchDataset["src/data/PytorchDataset.py"]
    end
    
    subgraph "Model Merging System"
        TiesMerging["src/ties_merging.py"]
        MergeUtils["utils/merge_utils.py"]
        TiesMinimal["src/ties_minimal.ipynb"]
    end
    
    subgraph "Evaluation System"
        InferencePy["src/inference.py"]
        Evaluator["src/eval/Evaluator.py"]
        Scorer["src/eval/Scorer.py"]
    end
    
    subgraph "Storage"
        Checkpoints["Finetuned Checkpoints"]
        MergedModels["Merged Models"]
    end
    
    ConfigT5 --> TrainingPy
    ConfigIA3 --> TiesMerging
    ConfigLarge --> InferencePy
    
    TrainingPy --> ModelConfig
    TrainingPy --> Checkpointer
    TrainingPy --> Checkpoints
    
    DataReaders --> Batcher
    Batcher --> PytorchDataset
    PytorchDataset --> TrainingPy
    PytorchDataset --> InferencePy
    
    Checkpoints --> TiesMerging
    TiesMerging --> MergeUtils
    TiesMerging --> MergedModels
    
    MergedModels --> InferencePy
    InferencePy --> Evaluator
    Evaluator --> Scorer
```

Sources: [README.md:1-131](), [src/training.py](), [src/ties_merging.py](), [src/inference.py]()

## System Interactions and Data Flow

The three main systems interact through a shared model checkpoint format and common configuration schema. The typical workflow involves sequential execution of systems, though each can operate independently.

### Workflow Data Flow

```mermaid
graph LR
    subgraph "Input Data"
        RawData["Dataset Mixtures"]
        PretrainedModel["Base Model<br/>(T5/IA3)"]
    end
    
    subgraph "Training System Flow"
        TrainingLoop["training.py main()"]
        ModelConfigClass["ModelConfig.from_params()"]
        CheckpointerSave["Checkpointer.save()"]
        TaskCheckpoints["Task-Specific<br/>Checkpoints"]
    end
    
    subgraph "Merging System Flow"
        MergingMain["ties_merging.py main()"]
        LoadCheckpoints["load_checkpoints()"]
        TiesAlgorithm["TIES Algorithm<br/>Implementation"]
        MergedCheckpoint["Merged Model<br/>Checkpoint"]
    end
    
    subgraph "Evaluation System Flow"
        InferenceMain["inference.py main()"]
        EvaluatorRun["Evaluator.run()"]
        ScorerCompute["Scorer.compute_metrics()"]
        Results["Evaluation Results"]
    end
    
    RawData --> TrainingLoop
    PretrainedModel --> TrainingLoop
    TrainingLoop --> ModelConfigClass
    ModelConfigClass --> CheckpointerSave
    CheckpointerSave --> TaskCheckpoints
    
    TaskCheckpoints --> MergingMain
    PretrainedModel --> LoadCheckpoints
    MergingMain --> LoadCheckpoints
    LoadCheckpoints --> TiesAlgorithm
    TiesAlgorithm --> MergedCheckpoint
    
    MergedCheckpoint --> InferenceMain
    TaskCheckpoints --> InferenceMain
    InferenceMain --> EvaluatorRun
    EvaluatorRun --> ScorerCompute
    ScorerCompute --> Results
```

Sources: [src/training.py](), [src/ties_merging.py](), [src/inference.py](), [utils/merge_utils.py]()

## Key Architectural Patterns

### Shared Infrastructure Components

The systems share several key infrastructure components that provide consistency across the framework:

| Component | Location | Purpose | Used By |
|-----------|----------|---------|---------|
| `ModelConfig` | `src/model/ModelConfig.py` | Model parameter management | All systems |
| `Checkpointer` | `src/model/Checkpointer.py` | State persistence | Training, Merging |
| Dataset Readers | `src/data/dataset_readers.py` | Data format abstraction | Training, Evaluation |
| Configuration System | `configs/*.json` | Runtime parameter management | All systems |

### Command-Line Interface Pattern

Each main system follows a consistent CLI pattern using configuration files and keyword argument overrides:

```bash
# Training System
python src/training.py -c configs/t5_base.json -k train_batch_size=8

# Merging System  
python src/ties_merging.py -c configs/t5_large.json -i t5_mixture -m t5_mixture -f basic_mean

# Evaluation System
python src/inference.py -c configs/ia3_base.json --multiple_prompts -i dataset_name
```

### Configuration Hierarchy

The configuration system supports a three-level hierarchy:
1. **Base Configuration**: JSON files in `configs/` directory
2. **CLI Overrides**: `--kwargs` parameter for runtime modifications  
3. **System Defaults**: Hardcoded fallbacks in each system

### Model State Management

All systems use a consistent model state format through the `Checkpointer` class, enabling seamless transitions between training, merging, and evaluation phases. The state includes:

- Model parameters and architecture configuration
- Optimizer state (training only)
- Training metadata and hyperparameters
- Task-specific information for merging operations

Sources: [README.md:27-116](), [src/model/ModelConfig.py](), [src/model/Checkpointer.py](), [configs/]()

## System Dependencies

The three main systems have minimal direct coupling but share common dependencies:

### Inter-System Dependencies
- **Training → Merging**: Checkpoint files produced by training are consumed by merging
- **Merging → Evaluation**: Merged models are evaluated using the evaluation system
- **Training → Evaluation**: Individual task models can be directly evaluated

### Shared Dependencies
- **Configuration System**: All systems use JSON configuration files with consistent schema
- **Data Pipeline**: Training and evaluation share dataset readers and preprocessing
- **Model Management**: Common model loading, saving, and state management utilities

This loose coupling enables independent development and testing of each system while maintaining integration capabilities for end-to-end workflows.

Sources: [README.md:1-131](), [src/training.py](), [src/ties_merging.py](), [src/inference.py]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/training.py](src/training.py)

</details>



The Training System is responsible for fine-tuning pre-trained models (T5-Large and IA3) on specific tasks to create specialized checkpoints that can later be merged using the TIES algorithm. This system handles the complete training pipeline from data loading through model optimization to checkpoint persistence.

For information about evaluating trained models, see [Evaluation System](#4.3). For details on merging the trained checkpoints, see [Model Merging System](#4.2).

## System Purpose and Architecture

The training system creates task-specific model variants by fine-tuning pre-trained models on individual datasets. These fine-tuned checkpoints serve as inputs to the TIES-Merging algorithm, which combines multiple task-specific models into a single multi-task capable model.

### Training System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        TC["TrainingConfig<br/>configs/t5_base.json"]
        MC["ModelConfig<br/>Model Parameters"]
        EC["EvaluationConfig<br/>Eval Parameters"]
    end
    
    subgraph "Data Pipeline"
        DR["Dataset Readers<br/>get_datasetReader()"]
        DMR["Dataset Mixture Reader<br/>get_datasetMixtureReader()"]
        PD["PytorchDataset<br/>Tokenization"]
        B["Batcher<br/>Batch Creation"]
    end
    
    subgraph "Model Management"
        LM["load_model()<br/>Model & Tokenizer"]
        DDP["DistributedDataParallel<br/>Multi-GPU Support"]
        OPT["Optimizer<br/>construct_optimizer()"]
        SCH["Scheduler<br/>construct_scheduler()"]
    end
    
    subgraph "Training Loop"
        TL["Training Loop<br/>train()"]
        FB["Forward/Backward Pass<br/>Loss Computation"]
        GA["Gradient Accumulation<br/>gradient_accumulation_factor"]
        GC["Gradient Clipping<br/>clip_grad_norm_()"]
    end
    
    subgraph "Evaluation & Checkpointing"
        ECP["evaluate_checkpoint()<br/>Periodic Evaluation"]
        CP["Checkpointer<br/>Model Persistence"]
        ES["Early Stopping<br/>Performance Monitoring"]
    end
    
    TC --> TL
    MC --> LM
    EC --> ECP
    
    DR --> B
    DMR --> B
    B --> PD
    PD --> TL
    
    LM --> DDP
    DDP --> TL
    OPT --> TL
    SCH --> TL
    
    TL --> FB
    FB --> GA
    GA --> GC
    GC --> ECP
    
    ECP --> CP
    CP --> ES
    
    style TL fill:#e1f5fe
    style CP fill:#fff3e0
    style DDP fill:#f3e5f5
```

Sources: [src/training.py:1-421]()

## Core Training Components

### TrainingConfig System

The training system uses `TrainingConfig` to manage all training parameters including batch sizes, learning rates, checkpointing frequency, and distributed training settings.

| Configuration Parameter | Purpose | Example Value |
|------------------------|---------|---------------|
| `train_batch_size` | Training batch size per device | 8 |
| `gradient_accumulation_factor` | Steps before optimizer update | 1 |
| `lr` | Learning rate | 1e-4 |
| `num_batches` | Total training batches | 1000 |
| `checkpoint_frequency` | Evaluation interval | 100 |
| `world_size` | Number of distributed processes | 4 |

Sources: [src/training.py:25-30](), [src/training.py:410]()

### Model Loading and Setup

The training system supports multiple model architectures through the `load_model()` function, which handles:

- **Model Architecture**: T5-Large and IA3 models with configurable parameters
- **Tokenizer Setup**: Automatic tokenizer loading matched to model type  
- **Parameter Filtering**: Trainable parameter identification via regex patterns
- **Device Placement**: Automatic GPU/CPU device assignment

```mermaid
graph LR
    subgraph "Model Setup Flow"
        MC["ModelConfig"] --> LM["load_model()"]
        LM --> M["Model Instance"]
        LM --> T["Tokenizer"]
        LM --> TPR["trainableParameter_regex"]
        M --> PC["get_parameterCount()"]
        TPR --> OPT["construct_optimizer()"]
    end
    
    style LM fill:#e1f5fe
    style OPT fill:#fff3e0
```

Sources: [src/training.py:183-190](), [src/training.py:192-198]()

## Distributed Training Support

The training system provides comprehensive distributed training capabilities using PyTorch's `DistributedDataParallel`:

### Distributed Setup Process

```mermaid
graph TD
    subgraph "Distributed Training Setup"
        WS["world_size Check<br/>is_distributedSetup()"]
        ENV["Environment Setup<br/>MASTER_ADDR/PORT"]
        CUDA["CUDA Device Assignment<br/>torch.cuda.set_device()"]
        PG["Process Group Init<br/>dist.init_process_group()"]
        DDP["DistributedDataParallel<br/>Model Wrapping"]
    end
    
    WS --> ENV
    ENV --> CUDA  
    CUDA --> PG
    PG --> DDP
    
    subgraph "Training Coordination"
        GM["Gather Metrics<br/>dist.gather_object()"]
        RM["Reduce Metrics<br/>reduce_gatheredOutput()"]
        NZ["Node Zero Check<br/>is_nodeZero()"]
    end
    
    DDP --> GM
    GM --> RM
    RM --> NZ
```

Sources: [src/training.py:167-173](), [src/training.py:224-227](), [src/training.py:322-334]()

### Multi-Process Execution

The training system launches distributed training via `torch.multiprocessing.spawn`:

- **Process Spawning**: Creates separate processes for each GPU
- **Rank Assignment**: Assigns unique ranks to each process
- **Communication Backend**: Uses NCCL for GPU communication
- **Metric Aggregation**: Collects and averages metrics across processes

Sources: [src/training.py:412-417]()

## Training Loop Implementation

### Main Training Loop Structure

The training loop implements several advanced features for robust model training:

```mermaid
graph TD
    subgraph "Training Loop Flow"
        START["Start Training Loop<br/>range(num_batches * gradient_accumulation_factor)"]
        SEED["Set Batch Seed<br/>set_seeds(seed + batch_idx)"]
        RESUME["Resume Check<br/>batch_idx <= batchIdx_toResumeFrom"]
        BATCH["Get Training Batch<br/>next(train_iterator)"]
        
        subgraph "Forward Pass Options"
            BF16["BFloat16 Autocast<br/>torch.autocast()"]
            FP32["Standard Forward<br/>model(train_batch)"]
        end
        
        LOSS["Loss Computation<br/>loss / gradient_accumulation_factor"]
        BACK["Backward Pass<br/>loss.backward()"]
        
        subgraph "Gradient Processing"
            GATHER["Gather Metrics<br/>Distributed"]
            ACCUM["Accumulation Check<br/>i+1 % gradient_accumulation_factor"]
            CLIP["Gradient Clipping<br/>clip_grad_norm_()"]
            STEP["Optimizer Step<br/>optimizer.step()"]
        end
        
        EVAL["Checkpoint Evaluation<br/>evaluate_checkpoint()"]
        SAVE["Save Checkpoint<br/>checkpointer.checkpoint()"]
    end
    
    START --> SEED
    SEED --> RESUME
    RESUME --> BATCH
    BATCH --> BF16
    BATCH --> FP32
    BF16 --> LOSS
    FP32 --> LOSS
    LOSS --> BACK
    BACK --> GATHER
    GATHER --> ACCUM
    ACCUM --> CLIP
    CLIP --> STEP
    STEP --> EVAL
    EVAL --> SAVE
```

Sources: [src/training.py:297-396]()

### Mixed Precision Training

The system supports BFloat16 mixed precision training for improved performance:

- **Autocast Context**: Automatic mixed precision for forward pass
- **Gradient Scaling**: `GradScaler` for numerical stability  
- **Unscaling**: Proper gradient clipping with scaled gradients
- **Conditional Usage**: Configurable via `use_bfloat16_during_training`

Sources: [src/training.py:294-295](), [src/training.py:312-320](), [src/training.py:341-355]()

## Checkpointing and Evaluation System

### Checkpoint Management

The `Checkpointer` class provides comprehensive checkpoint management:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Periodic Saving** | Regular checkpoint creation | `checkpoint_frequency` |
| **Best Model Tracking** | Maintains best performing checkpoint | `current_bestScore` |
| **Resume Support** | Load and resume from checkpoints | `resume_checkpoint_filepath` |
| **State Persistence** | Saves model, optimizer, scheduler states | `should_save_most_recent_state` |

Sources: [src/training.py:262-272](), [src/training.py:209-222]()

### Evaluation During Training

The training system performs periodic evaluation via `evaluate_checkpoint()`:

```mermaid
graph LR
    subgraph "Evaluation Flow"
        EC["evaluate_checkpoint()"]
        BD["batch_predictionDir<br/>prediction_dir/batch_X"]
        SE["splits_toEvaluate<br/>train/validation"]
        MEC["MultiEvaluationConfig<br/>Configuration Matrix"]
        EMC["evaluate_multipleConfigs()"]
        GS["groupScores_bySplit<br/>Score Aggregation"]
        SS["score_toSelectCheckpoint<br/>Best Model Selection"]
    end
    
    EC --> BD
    BD --> SE
    SE --> MEC
    MEC --> EMC
    EMC --> GS
    GS --> SS
```

Sources: [src/training.py:61-162](), [src/training.py:364-374]()

### Early Stopping Mechanism

The training system implements early stopping based on validation performance:

- **Performance Monitoring**: Tracks validation scores across checkpoints
- **Patience Configuration**: `early_stopping_num_checkpoints_without_improvement`
- **Automatic Termination**: Stops training when performance plateaus
- **Distributed Cleanup**: Proper process group destruction on early stop

Sources: [src/training.py:385-392]()

## Data Pipeline Integration

The training system integrates with the data pipeline through several key components:

### Dataset and Batcher Setup

- **Dataset Readers**: Support for individual datasets via `get_datasetReader()`
- **Dataset Mixtures**: Multi-dataset training via `get_datasetMixtureReader()`
- **PytorchDataset**: Tokenization and tensor conversion
- **Batcher**: Efficient batch creation with distributed support

Sources: [src/training.py:234-247](), [src/training.py:248-260]()

### Training Data Flow

The training system processes data through a structured pipeline that handles tokenization, batching, and distributed data loading across multiple processes while maintaining reproducibility through careful seed management.

Sources: [src/training.py:52-56](), [src/training.py:258-260]()

---

# Page: Model Merging System

# Model Merging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ties_minimal.ipynb](src/ties_minimal.ipynb)

</details>



This document covers the model merging functionality that implements three distinct strategies for combining multiple fine-tuned models: Basic Averaging, Task Vectors, and TIES-Merging. The system serves as the core contribution of the repository, enabling researchers to merge models trained on different tasks while resolving parameter conflicts.

For information about the training pipeline that creates the models to be merged, see [Training System](#4.1). For details about evaluating merged models, see [Evaluation System](#4.3).

## Overview

The Model Merging System provides a unified interface for combining multiple task-specific fine-tuned models into a single multi-task capable model. The system supports both T5-Large and IA3 model architectures and implements three distinct merging methodologies with varying levels of sophistication.

```mermaid
graph TD
    subgraph "Input Models"
        PTM["Pre-trained Model<br/>(Base T5/IA3)"]
        FT1["Fine-tuned Model 1<br/>(Task A)"]
        FT2["Fine-tuned Model 2<br/>(Task B)"]  
        FTN["Fine-tuned Model N<br/>(Task N)"]
    end
    
    subgraph "Merging Interface"
        TM["ties_merging.py<br/>Main Entry Point"]
        CONFIG["Config Files<br/>(t5_large.json, ia3_base.json)"]
    end
    
    subgraph "Core Algorithms"
        BA["basic_mean<br/>Simple Parameter Averaging"]
        TV["task-vector_*<br/>Scaled Task Vector Merging"]
        TIES["topk*_*_dis-*_*<br/>TIES Algorithm"]
    end
    
    subgraph "Output"
        MERGED["Merged Model<br/>Multi-task Capable"]
    end
    
    PTM --> TM
    FT1 --> TM
    FT2 --> TM
    FTN --> TM
    CONFIG --> TM
    
    TM --> BA
    TM --> TV
    TM --> TIES
    
    BA --> MERGED
    TV --> MERGED
    TIES --> MERGED
```

**Sources:** [README.md:58-117](), [src/ties_minimal.ipynb:1-439]()

## Merging Strategies

The system implements three progressively sophisticated merging strategies, each designed to address different aspects of parameter interference when combining models.

### Basic Averaging (`basic_mean`)

The simplest approach that directly averages parameters from all fine-tuned models without considering task vectors or parameter conflicts.

```mermaid
graph LR
    subgraph "Models"
        M1["Model 1<br/>Parameters θ₁"]
        M2["Model 2<br/>Parameters θ₂"]
        MN["Model N<br/>Parameters θₙ"]
    end
    
    subgraph "Operation"
        AVG["Average<br/>θ = (θ₁ + θ₂ + ... + θₙ) / N"]
    end
    
    subgraph "Result"
        RESULT["Merged Model<br/>θ_merged"]
    end
    
    M1 --> AVG
    M2 --> AVG
    MN --> AVG
    AVG --> RESULT
```

**Usage Examples:**
- T5-Large: `python ./src/ties_merging.py -c configs/t5_large.json -i t5_mixture -m t5_mixture -f basic_mean`
- IA3: `python ./src/ties_merging.py -c configs/ia3_base.json -i T0_held_out -m T0_held_out -f basic_mean --multiple_prompts`

**Sources:** [README.md:62-67](), [README.md:92-97]()

### Task Vector Merging (`task-vector_*`)

This strategy computes task vectors by subtracting the pre-trained model from each fine-tuned model, then scales and combines these vectors.

```mermaid
graph TD
    subgraph "Task Vector Creation"
        PTM["Pre-trained Model<br/>θ₀"]
        FT1["Fine-tuned Model 1<br/>θ₁"]
        FT2["Fine-tuned Model 2<br/>θ₂"]
        
        TV1["Task Vector 1<br/>τ₁ = θ₁ - θ₀"]
        TV2["Task Vector 2<br/>τ₂ = θ₂ - θ₀"]
    end
    
    subgraph "Scaling and Merging"
        SCALE["Scale by λ<br/>λ × (τ₁ + τ₂ + ... + τₙ)"]
        MERGE["Final Model<br/>θ₀ + λ × Σ(τᵢ)"]
    end
    
    FT1 --> TV1
    FT2 --> TV2
    PTM --> TV1
    PTM --> TV2
    
    TV1 --> SCALE
    TV2 --> SCALE
    SCALE --> MERGE
    PTM --> MERGE
```

**Function Signature:** `task-vector_linear+start+end+step`
- `start`: Starting λ value (e.g., 0.1)
- `end`: Ending λ value (e.g., 1.01)  
- `step`: Increment step (e.g., 0.1)

**Usage Examples:**
- T5-Large: `python ./src/ties_merging.py -c configs/t5_large.json -i t5_mixture -m t5_mixture -f task-vector_linear+0.1+1.01+0.1`
- IA3: `python ./src/ties_merging.py -c configs/ia3_base.json -i T0_held_out -m T0_held_out -f task-vector_linear+0.1+1.01+0.1 --multiple_prompts`

**Sources:** [README.md:69-77](), [README.md:99-106](), [src/ties_minimal.ipynb:355-372]()

### TIES-Merging Algorithm

The most sophisticated approach that implements a four-step process to resolve parameter conflicts: Trim, Elect, Sign, and Merge.

```mermaid
graph TD
    subgraph "TIES Algorithm Steps"
        INPUT["Task Vectors<br/>τ₁, τ₂, ..., τₙ"]
        
        TRIM["1. TRIM<br/>topk_values_mask()<br/>Remove redundant parameters"]
        ELECT["2. ELECT<br/>resolve_sign()<br/>Resolve sign conflicts"]  
        SIGN["3. SIGN<br/>Apply consistent direction"]
        MERGE["4. MERGE<br/>disjoint_merge()<br/>Aggregate disjoint parameters"]
        
        OUTPUT["Merged Task Vector<br/>Final Parameters"]
    end
    
    INPUT --> TRIM
    TRIM --> ELECT
    ELECT --> SIGN
    SIGN --> MERGE
    MERGE --> OUTPUT
```

**Function Components:**
- `redundant`: Trimming strategy (e.g., `topk20`)
- `elect`: Conflict resolution method (e.g., `mass`)
- `agg`: Aggregation method (e.g., `dis-mean`)
- `scale`: Scaling function (e.g., `linear+0.8+2.51+0.1`)

**Usage Examples:**
- T5-Large: `python ./src/ties_merging.py -c configs/t5_large.json -i t5_mixture -m t5_mixture -f topk20_mass_dis-mean_linear+0.8+2.51+0.1`
- IA3: `python ./src/ties_merging.py -c configs/ia3_base.json -i T0_held_out -m T0_held_out -f topk20_mass_dis-mean_linear+0.8+2.51+0.1 --multiple_prompts`

**Sources:** [README.md:78-88](), [README.md:107-116](), [src/ties_minimal.ipynb:277-294]()

## System Architecture

The model merging system operates through a centralized entry point that orchestrates the entire merging workflow.

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["ties_merging.py<br/>Command Line Interface"]
        ARGS["Argument Parser<br/>Config, Function, Datasets"]
        CONFIG_LOADER["Configuration Loader<br/>JSON Config Files"]
    end
    
    subgraph "Core Processing"
        MODEL_LOADER["Model Loading<br/>Load PTM + Fine-tuned Models"]
        VECTOR_CONV["Vector Conversion<br/>state_dict_to_vector()"]
        TASK_VECTORS["Task Vector Creation<br/>FT - PTM"]
    end
    
    subgraph "Merging Algorithms"
        BASIC["Basic Averaging<br/>Simple Mean"]
        TASK_VEC["Task Vector Merging<br/>tv_merging()"]
        TIES_ALG["TIES Algorithm<br/>ties_merging()"]
    end
    
    subgraph "Output Processing"
        VECTOR_BACK["Vector to State Dict<br/>vector_to_state_dict()"]
        MODEL_SAVE["Model Persistence<br/>Save Merged Model"]
        EVALUATION["Optional Evaluation<br/>Inference Pipeline"]
    end
    
    MAIN --> ARGS
    ARGS --> CONFIG_LOADER
    CONFIG_LOADER --> MODEL_LOADER
    
    MODEL_LOADER --> VECTOR_CONV
    VECTOR_CONV --> TASK_VECTORS
    
    TASK_VECTORS --> BASIC
    TASK_VECTORS --> TASK_VEC
    TASK_VECTORS --> TIES_ALG
    
    BASIC --> VECTOR_BACK
    TASK_VEC --> VECTOR_BACK
    TIES_ALG --> VECTOR_BACK
    
    VECTOR_BACK --> MODEL_SAVE
    MODEL_SAVE --> EVALUATION
```

**Sources:** [README.md:58-117](), [src/ties_minimal.ipynb:34-96]()

## Implementation Details

### Vector Operations

The system uses PyTorch's parameter vectorization utilities to convert model state dictionaries into flat vectors for efficient mathematical operations.

**Key Functions:**
- `state_dict_to_vector()`: Converts model parameters to flat tensor
- `vector_to_state_dict()`: Reconstructs state dictionary from vector
- `check_parameterNamesMatch()`: Validates parameter compatibility

**Parameter Exclusions:**
```python
remove_keys = [
    "transformer.encoder.embed_tokens.weight",
    "transformer.decoder.embed_tokens.weight", 
]
```

These keys are excluded because they are tied to `shared.weight` in T5 models.

**Sources:** [src/ties_minimal.ipynb:34-96](), [src/ties_minimal.ipynb:157-189]()

### TIES Algorithm Implementation

The TIES algorithm implements four distinct phases:

| Phase | Function | Purpose |
|-------|----------|---------|
| **Trim** | `topk_values_mask()` | Remove parameters below magnitude threshold |
| **Elect** | `resolve_sign()` | Determine parameter sign through majority voting |
| **Sign** | `resolve_zero_signs()` | Handle zero-valued parameters |
| **Merge** | `disjoint_merge()` | Aggregate parameters with consistent signs |

**Merge Functions:**
- `dis-mean`: Disjoint mean aggregation
- `dis-sum`: Disjoint sum aggregation  
- `dis-max`: Disjoint maximum aggregation

**Sources:** [src/ties_minimal.ipynb:207-294]()

### Configuration Integration

The system integrates with the broader configuration system through JSON config files that specify:

```mermaid
graph LR
    subgraph "Configuration Parameters"
        MODEL["Model Architecture<br/>(T5-Large, IA3)"]
        DATASETS["Dataset Mixtures<br/>(t5_mixture, T0_held_out)"]
        EVAL["Evaluation Settings<br/>(multiple_prompts, split)"]
        MERGE["Merge Function<br/>(Algorithm Selection)"]
    end
    
    subgraph "Config Files"
        T5_CONFIG["configs/t5_large.json"]
        IA3_CONFIG["configs/ia3_base.json"]
    end
    
    MODEL --> T5_CONFIG
    MODEL --> IA3_CONFIG
    DATASETS --> T5_CONFIG
    DATASETS --> IA3_CONFIG
    EVAL --> T5_CONFIG
    EVAL --> IA3_CONFIG
    MERGE --> T5_CONFIG
    MERGE --> IA3_CONFIG
```

**Command Line Interface:**
- `-c`: Configuration file path
- `-i`: Input dataset mixture
- `-m`: Merge dataset mixture  
- `-f`: Merge function specification
- `--multiple_prompts`: Enable multi-prompt evaluation (IA3)
- `--kwargs`: Additional runtime parameters

**Sources:** [README.md:32-116]()

## Usage Patterns

### Model Architecture Support

| Architecture | Config File | Pre-trained Model | Evaluation Mode |
|-------------|-------------|-------------------|-----------------|
| **T5-Large** | `configs/t5_large.json` | `t5-large` | Single prompt |
| **IA3** | `configs/ia3_base.json` | `bigscience/T0_3B` | Multiple prompts |

### Merge Function Syntax

The merge function parameter (`-f`) follows specific syntax patterns:

**Basic Averaging:**
```bash
-f basic_mean
```

**Task Vectors:**
```bash
-f task-vector_linear+start+end+step
# Example: task-vector_linear+0.1+1.01+0.1
```

**TIES-Merging:**
```bash
-f redundant_elect_agg_scale
# Example: topk20_mass_dis-mean_linear+0.8+2.51+0.1
```

### Common Workflows

**Full TIES-Merging Pipeline:**
1. Load pre-trained and fine-tuned models
2. Convert to task vectors  
3. Apply TIES algorithm (trim → elect → sign → merge)
4. Scale merged vector by λ
5. Add back to pre-trained model
6. Evaluate merged model

**Parameter Sweep:**
The system supports automatic parameter sweeps for λ values in task vector and TIES merging, enabling systematic exploration of scaling factors.

**Sources:** [README.md:58-117](), [src/ties_minimal.ipynb:320-339]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/inference.py](src/inference.py)

</details>



The Evaluation System handles model inference and performance assessment across various datasets and evaluation strategies. It supports both single-prompt and multi-prompt evaluation modes, processes results through configurable scoring mechanisms, and generates comprehensive performance reports. This system is used to evaluate fine-tuned models, merged models, and baseline models across different tasks and datasets.

For information about the model merging process that often precedes evaluation, see [Model Merging System](#4.2). For details about training models that are later evaluated, see [Training System](#4.1).

## System Architecture

The evaluation system is built around a central inference pipeline that coordinates model loading, data processing, evaluation execution, and result aggregation.

### Core Evaluation Pipeline

```mermaid
graph TD
    subgraph "Entry Point"
        CLI["src/inference.py<br/>Command Line Interface"]
    end
    
    subgraph "Configuration Layer"
        TC["TrainingConfig<br/>Base Configuration"]
        EC["EvaluationConfig<br/>Evaluation Settings"]
        MEC["MultiEvaluationConfig<br/>Multi-Prompt Settings"]
        MC["ModelConfig<br/>Model Parameters"]
    end
    
    subgraph "Model Loading"
        LM["load_model()<br/>Model Initialization"]
        MODEL["Model Instance<br/>T5/IA3"]
        TOK["Tokenizer<br/>Text Processing"]
    end
    
    subgraph "Evaluation Execution"
        SINGLE["inference_withSinglePrompt()<br/>Single Template Eval"]
        MULTI["inference_withMultiplePrompts()<br/>Multi Template Eval"]
        EVAL_MULTI["evaluate_multipleConfigs()<br/>Batch Evaluation"]
        EVAL_SINGLE["evaluate_fromConfig()<br/>Single Evaluation"]
    end
    
    subgraph "Result Processing"
        SCORES["src.eval.scores<br/>Score Computation"]
        SAVE["save_allScores()<br/>Result Persistence"]
        SUMMARY["get_summaryOfScores_acrossPrompts()<br/>Statistical Summary"]
    end
    
    CLI --> TC
    TC --> EC & MC
    EC --> MEC
    MC --> LM
    LM --> MODEL & TOK
    
    CLI --> SINGLE & MULTI
    SINGLE --> EVAL_SINGLE
    MULTI --> EVAL_MULTI
    
    EVAL_SINGLE --> SCORES
    EVAL_MULTI --> SCORES
    SCORES --> SAVE & SUMMARY
    
    style CLI fill:#e1f5fe
    style SINGLE fill:#f3e5f5
    style MULTI fill:#f3e5f5
    style SCORES fill:#fff3e0
```

Sources: [src/inference.py:1-320](), [src/eval/EvaluationConfig.py](), [src/eval/MultiEvaluationConfig.py](), [src/model/load_model.py]()

## Evaluation Modes

The system supports two distinct evaluation modes, each optimized for different use cases and evaluation requirements.

### Single Prompt Evaluation

Single prompt evaluation processes each dataset using a single template or prompt format, providing straightforward performance metrics.

```mermaid
graph LR
    subgraph "Input"
        DATASET["Dataset<br/>Single Instance"]
        CONFIG["EvaluationConfig<br/>Single Template"]
    end
    
    subgraph "Processing"
        READER["get_datasetReader()<br/>Data Loading"]
        EVAL["evaluate_fromConfig()<br/>Model Evaluation"]
    end
    
    subgraph "Output"
        SCORE["Single Score<br/>Per Dataset"]
        AVG["Average Score<br/>Across Datasets"]
    end
    
    DATASET --> READER
    CONFIG --> EVAL
    READER --> EVAL
    EVAL --> SCORE
    SCORE --> AVG
    
    style EVAL fill:#e1f5fe
```

The `inference_withSinglePrompt` function [src/inference.py:153-211]() handles this mode by:
- Creating a `MultiEvaluationConfig` for dataset iteration [src/inference.py:165-170]()
- Calling `evaluate_multipleConfigs` or `evaluate_fromConfig` based on dataset mixture presence
- Computing average scores using `get_averageScores` [src/inference.py:177]()
- Saving results with a simple score formatting function [src/inference.py:198-199]()

### Multiple Prompt Evaluation

Multiple prompt evaluation runs inference across all available templates for each dataset, providing robust performance estimates through statistical analysis.

```mermaid
graph TD
    subgraph "Template Discovery"
        DR["dataset_reader<br/>Template Source"]
        NT["get_numTemplates()<br/>Template Count"]
        ITER["values_toIterateOver<br/>Template Range"]
    end
    
    subgraph "Evaluation Loop"
        MEC["MultiEvaluationConfig<br/>Template Iteration"]
        EVAL["evaluate_multipleConfigs()<br/>All Templates"]
    end
    
    subgraph "Statistical Processing"
        GROUP["group_by()<br/>Dataset Grouping"]
        SUMMARY["get_summaryOfScores_acrossPrompts()<br/>Median & IQR"]
        CONCAT["concatenate_scores()<br/>Score Aggregation"]
    end
    
    DR --> NT
    NT --> ITER
    ITER --> MEC
    MEC --> EVAL
    EVAL --> GROUP
    GROUP --> SUMMARY & CONCAT
    
    style EVAL fill:#e1f5fe
    style SUMMARY fill:#fff3e0
```

The `inference_withMultiplePrompts` function [src/inference.py:49-151]() implements this by:
- Discovering templates for each dataset [src/inference.py:77-78]()
- Creating iteration configuration over templates [src/inference.py:80-85]()
- Grouping results by dataset [src/inference.py:94-96]()
- Computing statistical summaries including median and interquartile range [src/inference.py:97-99]()

Sources: [src/inference.py:49-211](), [src/eval/evaluate.py](), [src/eval/scores.py]()

## Configuration and Dataset Handling

The evaluation system uses a hierarchical configuration system to manage evaluation parameters and dataset specifications.

### Configuration Classes

| Configuration Class | Purpose | Key Parameters |
|-------------------|---------|----------------|
| `TrainingConfig` | Base configuration initialization | `config_filepaths`, `kwargs`, `create_expDir` |
| `EvaluationConfig` | Evaluation-specific settings | `prediction_dir`, `inference_dataset`, `split` |
| `MultiEvaluationConfig` | Multi-configuration evaluation | `fields_toIterateOver`, `values_toIterateOver` |
| `ModelConfig` | Model loading parameters | `checkpoint_to_directly_load_model` |

The configuration cascade flows from command-line arguments through these classes:

```mermaid
graph TD
    subgraph "Command Line"
        ARGS["argparse Arguments<br/>config_to_init, kwargs"]
    end
    
    subgraph "Configuration Initialization"
        TC["TrainingConfig<br/>Base Settings"]
        EC["EvaluationConfig<br/>Eval Parameters"]
        MC["ModelConfig<br/>Model Loading"]
    end
    
    subgraph "Parameter Sources"
        CONFIG_FILE["Config JSON Files<br/>t5_base.json, ia3_base.json"]
        KWARGS["Runtime Arguments<br/>split, checkpoint_path"]
    end
    
    ARGS --> TC
    CONFIG_FILE --> TC
    KWARGS --> TC
    TC --> EC & MC
    
    style TC fill:#e1f5fe
```

Sources: [src/inference.py:290-302](), [src/train/TrainingConfig.py](), [src/eval/EvaluationConfig.py](), [src/model/ModelConfig.py]()

### Dataset Processing

The system handles both individual datasets and dataset mixtures through a unified interface:

```mermaid
graph LR
    subgraph "Dataset Sources"
        SINGLE["Single Dataset<br/>evaluation_config.inference_dataset"]
        MIXTURE["Dataset Mixture<br/>get_datasetMixture()"]
    end
    
    subgraph "Dataset Loading"
        READER["get_datasetReader()<br/>Dataset-specific Reader"]
        CACHE["cached_datasetReaders<br/>Performance Cache"]
    end
    
    subgraph "Dataset Configuration"
        KWARGS["Dataset Parameters<br/>few_shot_random_seed, num_val_samples"]
        TEMPLATES["Template Handling<br/>get_numTemplates()"]
    end
    
    SINGLE --> READER
    MIXTURE --> READER
    READER --> CACHE
    KWARGS --> READER
    TEMPLATES --> READER
    
    style READER fill:#fff3e0
```

Dataset readers are cached [src/inference.py:75]() to avoid redundant initialization, and support configurable parameters like sample counts and random seeds [src/inference.py:69-73]().

Sources: [src/inference.py:62-78](), [src/data/dataset_readers.py](), [src/data/dataset_mixtures.py]()

## Metrics and Scoring System

The evaluation system implements a comprehensive scoring framework that handles various metric types and aggregation strategies.

### Score Computation Pipeline

```mermaid
graph TD
    subgraph "Evaluation Results"
        RAW["Raw Predictions<br/>Model Outputs"]
        CONFIG["Evaluation Config<br/>Metric Specifications"]
    end
    
    subgraph "Score Processing Functions"
        CONCAT["concatenate_scores()<br/>Score Combination"]
        AVG["get_averageScores()<br/>Mean Computation"]
        SUMMARY["get_summaryOfScores_acrossPrompts()<br/>Statistical Analysis"]
    end
    
    subgraph "Statistical Measures"
        MEDIAN["Median Score<br/>Robust Central Tendency"]
        IQR["Interquartile Range<br/>Variability Measure"]
        MEAN["Mean Score<br/>Simple Average"]
    end
    
    subgraph "Output Processing"
        DEEP_UPDATE["deep_update()<br/>Score Merging"]
        SAVE_SCORES["save_allScores()<br/>JSON Persistence"]
        SAVE_RESULTS["saveResult_acrossDatasetMixture()<br/>Text Summary"]
    end
    
    RAW --> CONCAT & AVG & SUMMARY
    CONFIG --> CONCAT & AVG & SUMMARY
    
    SUMMARY --> MEDIAN & IQR
    AVG --> MEAN
    
    CONCAT --> DEEP_UPDATE
    SUMMARY --> DEEP_UPDATE
    AVG --> DEEP_UPDATE
    
    DEEP_UPDATE --> SAVE_SCORES & SAVE_RESULTS
    
    style SUMMARY fill:#fff3e0
    style DEEP_UPDATE fill:#e1f5fe
```

### Score Aggregation Strategies

The system provides different aggregation approaches based on evaluation mode:

**Single Prompt Mode:**
- Uses `get_averageScores` for simple averaging [src/inference.py:177]()
- Applies `concatenate_scores` with dataset grouping [src/inference.py:178-180]()

**Multiple Prompt Mode:**
- Groups scores by dataset using `group_by` [src/inference.py:94-96]()
- Computes robust statistics with `get_summaryOfScores_acrossPrompts` [src/inference.py:97-99]()
- Calculates cross-dataset averages using median values [src/inference.py:117-124]()

The scoring system formats results differently for each mode:
- Single prompt: `round(score * 100, 1)` [src/inference.py:199]()
- Multiple prompts: `median (IQR)` format [src/inference.py:137-140]()

Sources: [src/inference.py:91-149](), [src/eval/scores.py](), [src/utils/utils.py]()

## Result Processing and Output

The evaluation system generates structured outputs in multiple formats to support different analysis needs.

### Output File Structure

```mermaid
graph TD
    subgraph "Experiment Directory"
        EXP_DIR["experiment_dir<br/>Base Output Location"]
    end
    
    subgraph "Prediction Storage"
        PRED_DIR["predictions/<br/>Detailed Predictions"]
        SINGLE_PRED["predictions/inference/<br/>Single Prompt Results"]
        MULTI_PRED["predictions/multiple_prompts/<br/>Multi Prompt Results"]
    end
    
    subgraph "Score Files"
        JSON_SCORES["inference_scores.json<br/>Structured Results"]
        TXT_SCORES["inference_scores.txt<br/>Human Readable"]
        MULTI_JSON["multiple_prompt_scores.json<br/>Statistical Results"]
        MULTI_TXT["multiple_prompt_scores.txt<br/>Summary Report"]
    end
    
    EXP_DIR --> PRED_DIR
    PRED_DIR --> SINGLE_PRED & MULTI_PRED
    EXP_DIR --> JSON_SCORES & TXT_SCORES
    EXP_DIR --> MULTI_JSON & MULTI_TXT
    
    style EXP_DIR fill:#e1f5fe
    style JSON_SCORES fill:#fff3e0
    style MULTI_JSON fill:#fff3e0
```

### Result Format Specifications

**JSON Output Structure:**
```json
{
  "config": "evaluation_configuration",
  "model_config": "model_parameters", 
  "dataset_scores": "per_dataset_results",
  "average": "cross_dataset_average",
  "median": "robust_central_tendency",
  "interquartile_range": "variability_measure"
}
```

The `save_allScores` function [src/inference.py:134, 196]() handles JSON serialization, while `saveResult_acrossDatasetMixture` [src/inference.py:142-148, 202-208]() generates human-readable summaries.

**Text Output Format:**
- Single prompt: Simple percentage scores
- Multiple prompts: `median_score (iqr_score)` format with dataset breakdown

Sources: [src/inference.py:225-238](), [src/eval/scores.py](), [src/utils/utils.py]()

## Usage Patterns and Integration

The evaluation system integrates with the broader TIES-Merging framework through standardized interfaces and command-line patterns.

### Command Line Interface

The system supports flexible evaluation through command-line arguments:

| Argument | Purpose | Example Values |
|----------|---------|----------------|
| `-c, --config_to_init` | Base configuration file | `configs/t5_base.json`, `configs/ia3_base.json` |
| `-i, --all_inference_dataset_mixtures` | Dataset specifications | `rte`, `t5_mixture`, `T0_held_out` |
| `--multiple_prompts` | Enable multi-prompt evaluation | Boolean flag |
| `--kwargs` | Runtime parameter overrides | `split=validation`, `checkpoint_to_directly_load_model=path` |

### Integration with Model Systems

```mermaid
graph LR
    subgraph "Model Sources"
        TRAINED["Training System<br/>Checkpointed Models"]
        MERGED["Merging System<br/>Combined Models"]
        BASELINE["Baseline Models<br/>Pre-trained Checkpoints"]
    end
    
    subgraph "Evaluation Process"
        LOAD["load_model()<br/>Model Loading"]
        EVAL["inference()<br/>Evaluation Pipeline"]
    end
    
    subgraph "Result Consumption"
        COMPARISON["Performance Comparison<br/>Across Methods"]
        ANALYSIS["Statistical Analysis<br/>Significance Testing"]
        REPORTING["Research Reporting<br/>Paper Results"]
    end
    
    TRAINED --> LOAD
    MERGED --> LOAD
    BASELINE --> LOAD
    LOAD --> EVAL
    EVAL --> COMPARISON & ANALYSIS & REPORTING
    
    style EVAL fill:#e1f5fe
```

The evaluation system is designed to work seamlessly with different model sources, automatically handling the appropriate configuration and evaluation strategies based on the model type and evaluation requirements.

**Example Usage Patterns:**
- Post-training evaluation: Assess individual fine-tuned models [README.md:37-55]()
- Post-merging evaluation: Test merged model performance [README.md:58-116]()
- Comparative analysis: Evaluate multiple merging strategies using consistent evaluation protocols

Sources: [src/inference.py:267-320](), [README.md:35-116](), [src/model/load_model.py]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/Batcher.py](src/data/Batcher.py)
- [src/data/PytorchDataset.py](src/data/PytorchDataset.py)
- [src/data/dataset_mixtures.py](src/data/dataset_mixtures.py)
- [src/data/dataset_readers.py](src/data/dataset_readers.py)

</details>



The data pipeline handles the complete flow of data from raw datasets to model-ready batches. It provides a flexible architecture for loading diverse datasets, applying templates for prompt-based learning, and preparing batched tensors for training and evaluation. The pipeline supports both individual datasets and dataset mixtures, with built-in caching and distributed training capabilities.

For information about how these data batches are consumed during training, see [Training System](#4.1). For details on evaluation data processing, see [Evaluation System](#4.3).

## Data Flow Architecture

The data pipeline follows a four-stage architecture: dataset loading, template application, tokenization, and batching.

```mermaid
graph TD
    subgraph "Raw Data Sources"
        HF["Hugging Face Datasets<br/>load_dataset()"]
        SC["Story Cloze<br/>Local Dataset"]
        FS["Few-shot Datasets<br/>JSONL Files"]
    end
    
    subgraph "Dataset Reading Layer"
        DR["DatasetReader Classes<br/>RTEReader, COPAReader, etc."]
        DMR["DatasetMixtureReader<br/>dataset_mixtures.py"]
    end
    
    subgraph "Template Processing"
        PT["PromptSource Templates<br/>DatasetTemplates"]
        TA["Template Application<br/>_applyTemplate_toData()"]
    end
    
    subgraph "Tokenization Layer"
        PD["PytorchDataset<br/>__getitem__()"]
        TK["Tokenizer<br/>Hugging Face Tokenizer"]
    end
    
    subgraph "Batch Preparation"
        BT["Batcher<br/>get_trainBatches()"]
        DL["DataLoader<br/>PyTorch DataLoader"]
        DS["DistributedSampler<br/>Multi-GPU Support"]
    end
    
    subgraph "Model Consumption"
        MB["Model Batches<br/>Tokenized Tensors"]
    end
    
    HF --> DR
    SC --> DR
    FS --> DR
    DR --> DMR
    DMR --> TA
    PT --> TA
    TA --> PD
    PD --> TK
    TK --> BT
    BT --> DL
    BT --> DS
    DL --> MB
    DS --> MB
```

Sources: [src/data/dataset_readers.py:1-1048](), [src/data/dataset_mixtures.py:1-188](), [src/data/PytorchDataset.py:1-129](), [src/data/Batcher.py:1-136]()

## Dataset Reader System

The dataset reader system provides a unified interface for loading and preprocessing various NLP datasets. Each dataset has a specialized reader class that inherits from the base `DatasetReader`.

### Dataset Reader Hierarchy

```mermaid
graph TD
    subgraph "Base Reader"
        DR["DatasetReader<br/>Base Class"]
    end
    
    subgraph "SuperGLUE Datasets"
        RTE["RTEReader<br/>rte"]
        COPA["COPAReader<br/>copa"]
        CB["CBReader<br/>cb"]
        WiC["WiCReader<br/>wic"]
        WSC["WSCReader<br/>wsc"]
    end
    
    subgraph "Common Sense Reasoning"
        WG["WinograndeReader<br/>winogrande"]
        HS["HSwagReader<br/>h-swag"]
        SC["StoryClozeReader<br/>story_cloze"]
    end
    
    subgraph "Question Answering"
        CQ["CosmosQAReader<br/>cosmos_qa"]
        SI["SocialIQAReader<br/>social_iqa"]
        QA["QuAILReader<br/>quail"]
        WQ["WikiQAReader<br/>wiki_qa"]
        QZ["QuaRTzReader<br/>quartz"]
        QS["QASCReader<br/>qasc"]
        RP["ROPESReader<br/>ropes"]
    end
    
    subgraph "Natural Language Inference"
        A1["ANLIR1Reader<br/>anli-r1"]
        A2["ANLIR2Reader<br/>anli-r2"]
        A3["ANLIR3Reader<br/>anli-r3"]
        PS["PAWSReader<br/>paws"]
    end
    
    DR --> RTE
    DR --> COPA
    DR --> CB
    DR --> WiC
    DR --> WSC
    DR --> WG
    DR --> HS
    DR --> SC
    DR --> CQ
    DR --> SI
    DR --> QA
    DR --> WQ
    DR --> QZ
    DR --> QS
    DR --> RP
    DR --> A1
    DR --> A2
    DR --> A3
    DR --> PS
```

Sources: [src/data/dataset_readers.py:15-295](), [src/data/dataset_readers.py:1023-1048]()

### Core DatasetReader Functionality

The `DatasetReader` class provides several key methods for data processing:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `_get_origData()` | Load raw dataset from source | `split` (train/validation/test) |
| `_get_datasetTemplates()` | Filter templates by metrics | `templateNames_toIgnore`, `metrics_toUse` |
| `_applyTemplate_toData()` | Apply templates to create inputs | `template_idx`, `is_evaluation` |
| `get_dataset()` | Main interface for processed data | `split`, `template_idx`, `is_evaluation` |

The system supports multiple template strategies controlled by `template_idx`:
- `>= 0`: Fixed template across dataset
- `-1`: Rotating templates per datapoint
- `-2`: Cross product of templates and datapoints  
- `-3`: Random template per datapoint

Sources: [src/data/dataset_readers.py:226-294](), [src/data/dataset_readers.py:152-207]()

## Dataset Mixture System

Dataset mixtures allow combining multiple datasets for multi-task training. The system defines predefined mixtures and supports custom combinations.

### Predefined Mixtures

```mermaid
graph LR
    subgraph "Dataset Mixtures"
        EQ["eight_qa<br/>8 QA Datasets"]
        T0["T0_held_out<br/>11 Held-out Datasets"]
        T5["t5_mixture<br/>7 Core Datasets"]
    end
    
    subgraph "Eight QA Datasets"
        EQ --> CQ2["cosmos_qa"]
        EQ --> SI2["social_iqa"]
        EQ --> PS2["paws"]
        EQ --> QA2["quail"]
        EQ --> WQ2["wiki_qa"]
        EQ --> QZ2["quartz"]
        EQ --> QS2["qasc"]
        EQ --> RP2["ropes"]
    end
    
    subgraph "T5 Mixture"
        T5 --> PS3["paws"]
        T5 --> QS3["qasc"]
        T5 --> QZ3["quartz"]
        T5 --> SC3["story_cloze"]
        T5 --> WQ3["wiki_qa"]
        T5 --> WG3["winogrande"]
        T5 --> WSC3["wsc"]
    end
```

The `DatasetMixtureReader` handles sampling and combining datasets with configurable limits per dataset.

Sources: [src/data/dataset_mixtures.py:8-42](), [src/data/dataset_mixtures.py:44-129]()

### Mixture Processing Logic

The mixture reader implements sophisticated sampling strategies:

| Template Strategy | Behavior | Implementation |
|------------------|----------|----------------|
| Single Template (`>= -1`) | Same template across mixture | Direct concatenation |
| Cross Product (`-2`) | All templates per dataset | Equal samples per template |
| Random Template (`-3`) | Random per datapoint | Template selection in reader |

Sources: [src/data/dataset_mixtures.py:52-122]()

## Tokenization and Dataset Preparation

The `PytorchDataset` class handles the conversion from text to model-ready tensors.

### PytorchDataset Processing

```mermaid
graph TD
    subgraph "Input Processing"
        DP["Datapoint<br/>Raw Text"]
        TK["Tokenizer<br/>tokenizer()"]
        IT["Input Tokens<br/>input_ids + attention_mask"]
    end
    
    subgraph "Choice Handling"
        AC["Answer Choices<br/>Multiple Choice Tasks"]
        CT["Choice Tokens<br/>all_choices_ids"]
        TG["Target Text<br/>Generation Tasks"]
        TT["Target Tokens<br/>target_ids"]
    end
    
    subgraph "Batch Collation"
        BC["collate_fn()<br/>Padding Logic"]
        PS["Pad Sequences<br/>pad_sequence()"]
        BT["Batch Tensors<br/>Device Transfer"]
    end
    
    DP --> TK
    TK --> IT
    DP --> AC
    DP --> TG
    AC --> CT
    TG --> TT
    IT --> BC
    CT --> BC
    TT --> BC
    BC --> PS
    PS --> BT
```

The tokenization process handles two data formats:
- **Multiple Choice**: Tasks with `answer_choices` (e.g., COPA, RTE)
- **Generation**: Tasks with `target` text (e.g., ROPES)

Sources: [src/data/PytorchDataset.py:18-70](), [src/data/PytorchDataset.py:72-128]()

### Collation and Padding

The `collate_fn` method implements intelligent padding:

```python
# Key padding logic from PytorchDataset.collate_fn
if ("ids" in k) or ("mask" in k):
    if "ids" in k:
        padToken_id = self.tokenizer.pad_token_id or self.tokenizer.eos_token_id
    elif "mask" in k:
        padToken_id = 0
    
    datapoint_batched[k] = torch.nn.utils.rnn.pad_sequence(
        batch_ofValues, batch_first=True, padding_value=padToken_id
    )
```

Sources: [src/data/PytorchDataset.py:102-121]()

## Batch Generation System

The `Batcher` class coordinates data loading with support for distributed training and different batch sizes for training vs evaluation.

### Batcher Architecture

```mermaid
graph TD
    subgraph "Batcher Initialization"
        BR["Batcher.__init__()<br/>Configuration"]
        DR2["dataset_reader"]
        PDF["createPytorchDataset_fn"]
        BS["Batch Sizes<br/>train_batchSize, eval_batchSize"]
    end
    
    subgraph "Data Loader Creation"
        DLC["create_data_loader()<br/>PyTorch Integration"]
        DS2["DistributedSampler<br/>Multi-GPU Support"]
        DL2["DataLoader<br/>Batch Generation"]
    end
    
    subgraph "Batch Generators"
        TB["get_trainBatches()<br/>Infinite Generator"]
        EB["get_evalBatches()<br/>Single Pass"]
        SB["get_splitOfBatches()<br/>Generic Split"]
    end
    
    subgraph "Distributed Training"
        WS["world_size > 1"]
        EP["Epoch Management<br/>sampler.set_epoch()"]
        RK["Rank Assignment<br/>device"]
    end
    
    BR --> DR2
    BR --> PDF
    BR --> BS
    DR2 --> DLC
    DLC --> DS2
    DLC --> DL2
    DL2 --> TB
    DL2 --> EB
    DL2 --> SB
    WS --> DS2
    DS2 --> EP
    DS2 --> RK
```

Sources: [src/data/Batcher.py:12-45](), [src/data/Batcher.py:50-78]()

### Training vs Evaluation Data Loading

| Method | Use Case | Shuffle | Infinite | Batch Size |
|--------|----------|---------|----------|------------|
| `get_trainBatches()` | Model training | Yes | Yes | `train_batchSize` |
| `get_evalBatches()` | Model evaluation | No | No | `eval_batchSize` |
| `get_splitOfBatches()` | Generic splits | No | No | `eval_batchSize` |

The training batch generator implements infinite iteration with epoch tracking for distributed training:

```python
# Training batch generator with epoch management
while True:
    if is_distributedSetup(self.world_size):
        sampler.set_epoch(self.current_epoch)
    
    for x in data_loader:
        yield x
    
    self.current_epoch += 1
```

Sources: [src/data/Batcher.py:80-97](), [src/data/Batcher.py:118-135]()

## Template System Integration

The data pipeline integrates with PromptSource templates to convert raw examples into formatted inputs for prompt-based learning.

### Template Application Process

```mermaid
graph LR
    subgraph "Template Selection"
        TI["template_idx<br/>Strategy Parameter"]
        AT["all_templates<br/>Filtered Templates"]
        TS["Template Selection<br/>Fixed/Rotating/Random"]
    end
    
    subgraph "Template Application"
        TA2["template.apply()<br/>Generate Input/Target"]
        AC2["template.get_answer_choices_list()<br/>For Evaluation"]
        IT2["Input Text<br/>Formatted Prompt"]
        TT2["Target Text<br/>Expected Output"]
    end
    
    subgraph "Data Preparation"
        NDP["new_datapoint<br/>Enhanced Datapoint"]
        IE["is_evaluation<br/>Mode Flag"]
        FC["Final Conversion<br/>Ready for Tokenization"]
    end
    
    TI --> TS
    AT --> TS
    TS --> TA2
    TA2 --> IT2
    TA2 --> TT2
    IE --> AC2
    AC2 --> NDP
    IT2 --> NDP
    TT2 --> NDP
    NDP --> FC
```

Sources: [src/data/dataset_readers.py:152-207](), [src/data/dataset_readers.py:117-150]()

## Error Handling and Validation

The data pipeline includes comprehensive validation and error handling:

### Split Validation
- Validates split names against allowed values: `["validation", "validation_full", "train", "test"]`
- Handles dataset-specific split mappings (e.g., Story Cloze test→validation)

### Data Integrity Checks
- Ensures sufficient validation samples for train/test splits
- Validates template compatibility with dataset metrics
- Handles missing tokenizer pad tokens gracefully

### Caching Strategy
- Dataset readers cache original data by split: `self.cached_origData`
- Processed datasets cached by `(split, template_idx)` pairs: `self.cached_datasets`
- Mixture readers implement similar caching for combined datasets

Sources: [src/data/dataset_readers.py:100-105](), [src/data/dataset_readers.py:246-286](), [src/data/Batcher.py:100-105]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/ia3_base.json](configs/ia3_base.json)
- [configs/ia3_base_fs.json](configs/ia3_base_fs.json)
- [configs/t5_base.json](configs/t5_base.json)
- [configs/t5_large.json](configs/t5_large.json)

</details>



This document provides a comprehensive reference for all configuration parameters used throughout the TIES-Merging system. It covers the JSON configuration files that control training, evaluation, and model merging workflows for both T5 and IA3 model architectures.

For information about the training system that uses these configurations, see [Training System](#4.1). For evaluation system configuration usage, see [Evaluation System](#4.3).

## Configuration File Overview

The TIES-Merging system uses JSON configuration files to specify parameters for different model architectures and training scenarios. All configuration files are located in the `configs/` directory and follow a standardized parameter schema.

### Configuration File Types

| Configuration File | Model Architecture | Training Type | Purpose |
|-------------------|-------------------|---------------|---------|
| `t5_base.json` | T5-Base | Full Fine-tuning | Standard T5-base model training |
| `t5_large.json` | T5-Large | Full Fine-tuning | Large-scale T5 model training |
| `ia3_base.json` | T0_3B with IA3 | Parameter-Efficient | IA3 adapter training |
| `ia3_base_fs.json` | T0_3B with IA3 | Few-Shot | IA3 with few-shot evaluation |

Sources: [configs/t5_base.json:1-23](), [configs/t5_large.json:1-23](), [configs/ia3_base.json:1-35](), [configs/ia3_base_fs.json:1-33]()

## Configuration Parameter Mapping

```mermaid
graph TD
    subgraph "Configuration Files"
        T5B["configs/t5_base.json"]
        T5L["configs/t5_large.json"] 
        IA3B["configs/ia3_base.json"]
        IA3FS["configs/ia3_base_fs.json"]
    end
    
    subgraph "System Components"
        TR["src/training.py"]
        INF["src/inference.py"]
        MERGE["src/ties_merging.py"]
        MC["src/model/ModelConfig.py"]
        CP["src/model/Checkpointer.py"]
    end
    
    subgraph "Parameter Categories"
        MP["Model Parameters<br/>pretrained_model, peft_method"]
        TP["Training Parameters<br/>lr, optimizer, num_batches"]
        EP["Evaluation Parameters<br/>eval_batch_size, eval_template_idx"]
        DP["Dataset Parameters<br/>train_dataset_mixture, max_datapoints_per_dataset"]
        RP["Resource Parameters<br/>use_bfloat16, gradient_accumulation_factor"]
        SP["Sequence Parameters<br/>max_seq_len, max_gen_len"]
    end
    
    T5B --> MP & TP & EP & DP & RP & SP
    T5L --> MP & TP & EP & DP & RP & SP
    IA3B --> MP & TP & EP & DP & RP & SP
    IA3FS --> MP & TP & EP & DP & RP & SP
    
    MP --> MC
    TP --> TR
    EP --> INF
    DP --> TR & INF
    RP --> TR & INF
    SP --> TR & INF
    
    MC --> TR & INF & MERGE
    CP --> TR
```

Sources: [configs/t5_base.json:1-23](), [configs/t5_large.json:1-23](), [configs/ia3_base.json:1-35](), [configs/ia3_base_fs.json:1-33]()

## Model Architecture Parameters

These parameters define the base model architecture and parameter-efficient fine-tuning methods.

### Core Model Parameters

| Parameter | Type | T5-Base | T5-Large | IA3-Base | IA3-FS | Description |
|-----------|------|---------|----------|----------|--------|-------------|
| `pretrained_model` | String | `"t5-base"` | `"t5-large"` | `"bigscience/T0_3B"` | `"bigscience/T0_3B"` | HuggingFace model identifier |
| `peft_method` | String | N/A | N/A | `"ia3"` | `"ia3"` | Parameter-efficient fine-tuning method |

### Model-Specific Configurations

The `peft_method` parameter is only used in IA3 configurations and specifies the parameter-efficient fine-tuning approach. When `peft_method` is set to `"ia3"`, the system applies the IA3 (Infused Adapter by Inhibiting and Amplifying Inner Activations) method to the base model.

Sources: [configs/t5_base.json:2](), [configs/t5_large.json:2](), [configs/ia3_base.json:2-3](), [configs/ia3_base_fs.json:2-3]()

## Training Parameters

Training parameters control the optimization process, learning rates, and training duration.

### Core Training Configuration

| Parameter | Type | T5-Base | T5-Large | IA3-Base | IA3-FS | Description |
|-----------|------|---------|----------|----------|--------|-------------|
| `train_batch_size` | Integer | `256` | `64` | `8` | `16` | Training batch size |
| `gradient_accumulation_factor` | Integer | `4` | `16` | `16` | `16` | Gradient accumulation steps |
| `lr` | Float | `1e-4` | `1e-4` | `0.0001` | `0.0001` | Learning rate |
| `num_batches` | Integer | `75000` | `75000` | `10000` | `10000` | Total training batches |
| `optimizer` | String | `"adamw"` | `"adamw"` | `"adamw"` | `"adamw"` | Optimizer algorithm |

### Advanced Training Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `scheduler` | String/null | `null` | Learning rate scheduler |
| `warmup_ratio` | Float | `0.0` | Warmup ratio for learning rate |
| `weight_decay` | Float | `0.0` | Weight decay regularization |
| `norm_to_clip_gradient` | Float/null | `null` | Gradient clipping norm |
| `seed` | Integer | `42` | Random seed for reproducibility |

The effective batch size is calculated as `train_batch_size * gradient_accumulation_factor`, allowing for large effective batch sizes even with limited GPU memory.

Sources: [configs/t5_base.json:3-11](), [configs/t5_large.json:8-15](), [configs/ia3_base.json:10-17,26,32-33](), [configs/ia3_base_fs.json:11-21,31-32]()

## Evaluation Parameters

These parameters configure the evaluation and inference processes.

### Evaluation Batch Configuration

| Parameter | Type | T5-Base | T5-Large | IA3-Base | IA3-FS | Description |
|-----------|------|---------|----------|----------|--------|-------------|
| `eval_batch_size` | Integer | `256` | `64` | `16` | `16` | Evaluation batch size |
| `eval_template_idx` | Integer | `0` | `0` | `-2` | `-2` | Template index for evaluation |
| `train_template_idx` | Integer | `0` | `0` | `-2` | `-2` | Template index for training |

### Evaluation Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `should_eval_at_beginning` | Boolean | `false`/`true` | Whether to evaluate before training |
| `should_eval_train` | Boolean | `false` | Whether to evaluate on training set |
| `should_eval_validation` | Boolean | `true` | Whether to evaluate on validation set |
| `length_normalization` | Boolean | `false` | Whether to apply length normalization |

### Template Index Usage

The `eval_template_idx` and `train_template_idx` parameters control which prompt templates are used:
- `0`: First template in the template list
- `-2`: All templates except the last two
- `-1`: All available templates

Sources: [configs/t5_base.json:4-7,13,18](), [configs/t5_large.json:5,8-11,16,18](), [configs/ia3_base.json:8-9,21-23,27](), [configs/ia3_base_fs.json:8-9,22-24,28]()

## Dataset Parameters

Dataset parameters specify which data mixtures and datasets to use for training and evaluation.

### Dataset Mixture Configuration

| Parameter | Type | T5 Models | IA3 Models | Description |
|-----------|------|-----------|------------|-------------|
| `train_dataset_mixture` | String | `"t5_mixture"` | `"T0_held_out"` | Training dataset mixture name |
| `inference_dataset_mixture` | String | `"t5_mixture"` | `"T0_held_out"` / `null` | Evaluation dataset mixture name |
| `train_dataset` | String/null | N/A | `null` | Individual training dataset |
| `inference_dataset` | String/null | N/A | `null` | Individual evaluation dataset |

### Dataset Limits and Sampling

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_datapoints_per_dataset` | Integer | `500000` | Maximum samples per dataset |
| `few_shot_random_seed` | Integer | `0` | Random seed for few-shot sampling (IA3-FS only) |

The dataset mixture system allows combining multiple datasets with specific sampling strategies. When `inference_dataset_mixture` is `null`, no evaluation dataset mixture is used.

Sources: [configs/t5_base.json:16-17,20](), [configs/t5_large.json:3-4,20](), [configs/ia3_base.json:5-6,12,28-29](), [configs/ia3_base_fs.json:6,10,13]()

## Resource Management Parameters

These parameters control memory usage, precision, and computational resources.

### Precision and Memory Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_bfloat16_during_training` | Boolean | `true` | Use bfloat16 precision for training |
| `use_bfloat16_during_eval` | Boolean | `true` | Use bfloat16 precision for evaluation |

The bfloat16 precision setting reduces memory usage and can improve training speed on compatible hardware while maintaining model quality.

Sources: [configs/t5_base.json:21-22](), [configs/t5_large.json:21-22](), [configs/ia3_base.json:30-31](), [configs/ia3_base_fs.json:29-30]()

## Checkpoint and Persistence Parameters

These parameters control model checkpointing, saving, and resumption behavior.

### Checkpoint Configuration

| Parameter | Type | T5 Models | IA3 Models | Description |
|-----------|------|-----------|------------|-------------|
| `checkpoint_frequency` | Integer | `100` | `1000` | Batches between checkpoints |
| `resume_checkpoint_filepath` | String/null | N/A | `null` | Path to resume from checkpoint |

### Persistence Control

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `should_save_most_recent_state` | Boolean | `true` | Save most recent model state |
| `should_save_to_gcp` | Boolean | `false` | Upload checkpoints to Google Cloud |
| `early_stopping_num_checkpoints_without_improvement` | Integer | `5` | Early stopping patience (IA3 only) |

The checkpoint frequency differs between model architectures to balance storage costs with recovery granularity.

Sources: [configs/t5_base.json:12](), [configs/t5_large.json:16](), [configs/ia3_base.json:4,18,24-25,34](), [configs/ia3_base_fs.json:4,19]()

## Sequence and Generation Parameters

These parameters control input sequence lengths and text generation behavior.

### Sequence Length Configuration

| Parameter | Type | T5 Models | IA3 Models | Description |
|-----------|------|-----------|------------|-------------|
| `max_seq_len` | Integer | `128` | `512` | Maximum input sequence length |
| `max_gen_len` | Integer | `64` | `64` | Maximum generated sequence length |

### Generation Configuration Flow

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Raw Text Input"]
        TOK["Tokenizer"]
        TRUNC["Truncation Logic"]
    end
    
    subgraph "Configuration Parameters"
        MSL["max_seq_len<br/>128 (T5) / 512 (IA3)"]
        MGL["max_gen_len<br/>64"]
    end
    
    subgraph "Model Processing"
        ENC["Encoder"]
        DEC["Decoder"]
        GEN["Generated Output"]
    end
    
    INPUT --> TOK
    TOK --> TRUNC
    MSL --> TRUNC
    TRUNC --> ENC
    ENC --> DEC
    MGL --> DEC
    DEC --> GEN
```

The sequence length parameters directly impact memory usage and processing time. IA3 models use longer input sequences to accommodate more complex prompts and few-shot examples.

Sources: [configs/t5_base.json:14-15](), [configs/t5_large.json:6-7](), [configs/ia3_base.json:13-14](), [configs/ia3_base_fs.json:14-15]()

## Configuration Usage Patterns

Different configuration files are designed for specific use cases in the TIES-Merging workflow.

### Training Configuration Selection

| Use Case | Configuration File | Key Characteristics |
|----------|-------------------|-------------------|
| Standard T5 Fine-tuning | `t5_base.json` | Large batch sizes, short sequences |
| Large-scale T5 Training | `t5_large.json` | Smaller batch sizes, gradient accumulation |
| Parameter-Efficient Training | `ia3_base.json` | Small batch sizes, longer sequences |
| Few-Shot Evaluation | `ia3_base_fs.json` | Few-shot seed, no dataset mixture |

### Parameter Relationships

The configurations demonstrate several important relationships:
- Larger models (T5-Large, IA3) use smaller batch sizes due to memory constraints
- IA3 configurations use longer sequences (`max_seq_len`: 512 vs 128) for complex prompts
- Checkpoint frequency is lower for IA3 models (every 1000 vs 100 batches) due to smaller model updates
- Template indices differ between architectures (`-2` for IA3, `0` for T5) based on evaluation methodology

Sources: [configs/t5_base.json:1-23](), [configs/t5_large.json:1-23](), [configs/ia3_base.json:1-35](), [configs/ia3_base_fs.json:1-33]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/eval/EvaluationConfig.py](src/eval/EvaluationConfig.py)
- [src/eval/Evaluator.py](src/eval/Evaluator.py)
- [src/eval/Logger.py](src/eval/Logger.py)
- [src/eval/MultiEvaluationConfig.py](src/eval/MultiEvaluationConfig.py)
- [src/eval/Scorer.py](src/eval/Scorer.py)
- [src/eval/cache.py](src/eval/cache.py)
- [src/eval/evaluate.py](src/eval/evaluate.py)
- [src/eval/scores.py](src/eval/scores.py)
- [src/eval/utils.py](src/eval/utils.py)

</details>



## Purpose and Scope

The Evaluation Framework provides comprehensive infrastructure for evaluating model performance across multiple datasets, metrics, and configurations in the TIES-Merging system. This framework handles model inference, metric computation, result caching, and score processing to enable systematic evaluation of both individual models and merged models.

This document covers the evaluation pipeline, configuration management, metrics computation, and result processing. For information about the training system, see [Training System](#4.1). For details about model merging evaluation, see [Model Merging System](#4.2).

## System Architecture

The evaluation framework consists of several interconnected components that work together to provide flexible and efficient model evaluation capabilities.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        EC["EvaluationConfig<br/>Single Evaluation Settings"]
        MEC["MultiEvaluationConfig<br/>Multiple Config Management"]
    end
    
    subgraph "Evaluation Pipeline"
        EM["evaluate_model()<br/>Core Evaluation Logic"]
        EFC["evaluate_fromConfig()<br/>Config-based Evaluation"]
        EMC["evaluate_multipleConfigs()<br/>Batch Evaluation"]
    end
    
    subgraph "Processing Components"
        EV["Evaluator<br/>Orchestrates Scoring & Logging"]
        SC["Scorer<br/>Metrics Computation"]
        LG["Logger<br/>Prediction Persistence"]
    end
    
    subgraph "Caching System"
        CP["does_cachePredictionExist()<br/>Cache Validation"]
        GCP["getCached_predictions()<br/>Cache Retrieval"]
        CSF["computeScore_fromCache_perFile()<br/>Cache Processing"]
    end
    
    subgraph "Result Processing"
        SS["concatenate_scores()<br/>Score Aggregation"]
        SAS["get_averageScores()<br/>Statistical Processing"]
        SAR["saveResult_acrossDatasetMixture()<br/>Result Persistence"]
    end
    
    EC --> EFC
    MEC --> EMC
    EFC --> EM
    EMC --> EFC
    
    EM --> EV
    EV --> SC
    EV --> LG
    
    EM --> CP
    CP --> GCP
    GCP --> CSF
    
    EV --> SS
    SS --> SAS
    SAS --> SAR
    
    style EM fill:#e1f5fe
    style EV fill:#f3e5f5
    style CP fill:#fff3e0
```

**Sources**: [src/eval/EvaluationConfig.py:1-50](), [src/eval/MultiEvaluationConfig.py:1-59](), [src/eval/evaluate.py:25-252](), [src/eval/Evaluator.py:9-90](), [src/eval/cache.py:95-228](), [src/eval/scores.py:45-230]()

## Configuration System

The evaluation framework uses a hierarchical configuration system to manage evaluation parameters and support multiple evaluation scenarios.

### Configuration Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `EvaluationConfig` | Single evaluation configuration | Dataset, batch size, generation settings |
| `MultiEvaluationConfig` | Multiple configuration management | Parameter iteration, conditional values |

### EvaluationConfig Parameters

```mermaid
graph LR
    subgraph "Dataset Configuration"
        ID["inference_dataset<br/>Dataset Name"]
        S["split<br/>validation/test"]
        NS["num_val_samples<br/>Sample Limit"]
    end
    
    subgraph "Generation Settings"
        MGL["max_gen_len<br/>Generation Length"]
        EBS["eval_batch_size<br/>Batch Size"]
        ETI["eval_template_idx<br/>Template Selection"]
    end
    
    subgraph "Optimization Settings"
        LN["length_normalization<br/>Score Normalization"]
        BF16["use_bfloat16_during_eval<br/>Precision Mode"]
        WS["world_size<br/>Distributed Setup"]
    end
    
    subgraph "Output Configuration"
        PD["prediction_dir<br/>Output Directory"]
        SSTG["should_save_to_gcp<br/>Cloud Storage"]
        DRF["did_run_finish<br/>Completion Status"]
    end
    
    ID --> MGL
    S --> EBS
    NS --> ETI
    
    MGL --> LN
    EBS --> BF16
    ETI --> WS
    
    LN --> PD
    BF16 --> SSTG
    WS --> DRF
```

**Sources**: [src/eval/EvaluationConfig.py:17-36](), [src/eval/MultiEvaluationConfig.py:34-58]()

## Evaluation Pipeline

The evaluation pipeline orchestrates model inference, metric computation, and result processing through a series of coordinated functions.

### Pipeline Flow

```mermaid
graph TD
    subgraph "Input Processing"
        DR["get_datasetReader()<br/>Dataset Loading"]
        PD["PytorchDataset<br/>Data Preparation"]
        BT["Batcher<br/>Batch Creation"]
    end
    
    subgraph "Cache Management"
        CC["does_cachePredictionExist()<br/>Cache Check"]
        GC["getCached_predictions()<br/>Cache Retrieval"]
    end
    
    subgraph "Model Inference"
        MI["model.predict_mulChoice()<br/>Multiple Choice"]
        MG["model.generate()<br/>Text Generation"]
    end
    
    subgraph "Evaluation Processing"
        PBE["prepare_batchOfEvalInfo()<br/>Batch Preparation"]
        EVB["evaluator.add_batch()<br/>Batch Processing"]
        GR["evaluator.get_result()<br/>Result Extraction"]
    end
    
    DR --> PD
    PD --> BT
    BT --> CC
    
    CC -->|"Cache Miss"| MI
    CC -->|"Cache Hit"| GC
    
    MI --> PBE
    MG --> PBE
    PBE --> EVB
    EVB --> GR
    
    GC --> GR
    
    style MI fill:#e1f5fe
    style MG fill:#e1f5fe
    style EVB fill:#f3e5f5
```

**Sources**: [src/eval/evaluate.py:25-149](), [src/eval/evaluate.py:151-217](), [src/eval/utils.py:6-18]()

### Distributed Evaluation Support

The framework supports distributed evaluation across multiple GPUs through PyTorch's distributed utilities:

- **Batch Distribution**: Batches are processed across multiple nodes
- **Result Gathering**: Results are collected using `dist.gather_object()` [src/eval/evaluate.py:133-137]()
- **Node Coordination**: Only node zero handles file I/O and caching [src/eval/evaluate.py:44-71]()

**Sources**: [src/eval/evaluate.py:130-148]()

## Metrics and Scoring

The scoring system provides flexible metric computation with support for accuracy and SQuAD metrics.

### Scorer Implementation

```mermaid
graph LR
    subgraph "Metric Types"
        AM["accuracy_metric<br/>HuggingFace Accuracy"]
        SM["squad_metric<br/>HuggingFace SQuAD"]
    end
    
    subgraph "Input Processing"
        PC["predicted_choice<br/>Model Predictions"]
        LBL["lbl<br/>Ground Truth Labels"]
        PT["prediction_text<br/>Generated Text"]
        ANS["answers<br/>Reference Answers"]
    end
    
    subgraph "Score Computation"
        AC["accuracy.compute()<br/>Accuracy Calculation"]
        SC["squad.compute()<br/>F1 & Exact Match"]
        AVG["get_average()<br/>Average Score"]
    end
    
    PC --> AM
    LBL --> AM
    AM --> AC
    
    PT --> SM
    ANS --> SM
    SM --> SC
    
    AC --> AVG
    SC --> AVG
```

**Sources**: [src/eval/Scorer.py:6-70]()

### Metric Configuration

The `Scorer` class dynamically loads metrics based on the dataset requirements:

- **Accuracy Metric**: Used for multiple-choice tasks [src/eval/Scorer.py:11-13]()
- **SQuAD Metric**: Used for reading comprehension tasks [src/eval/Scorer.py:15-17]()
- **Score Scaling**: SQuAD scores are normalized to 0-1 range [src/eval/Scorer.py:60-63]()

**Sources**: [src/eval/Scorer.py:8-18](), [src/eval/Scorer.py:51-70]()

## Caching System

The caching system prevents redundant evaluations by storing and reusing prediction results when evaluation configurations match.

### Cache Management Flow

```mermaid
graph TD
    subgraph "Cache Validation"
        CEC["canUse_cachedEvaluationConfig()<br/>Config Comparison"]
        KMM["keys_mustMatch<br/>Critical Parameters"]
        DRF["did_run_finish<br/>Completion Check"]
    end
    
    subgraph "Cache Operations"
        DCE["does_cachePredictionExist()<br/>Cache Discovery"]
        GCP["getCached_predictions()<br/>Result Retrieval"]
        CSF["computeScore_fromCache_perFile()<br/>Score Recomputation"]
    end
    
    subgraph "Score Transformation"
        ALF["compute_avgLogProb_fromSumLogProb()<br/>Length Normalization"]
        SLF["compute_sumLogProb_fromAvgLogProb()<br/>Sum Conversion"]
        IF["identity_fn<br/>No Transformation"]
    end
    
    DCE --> CEC
    CEC --> KMM
    CEC --> DRF
    
    DCE -->|"Cache Found"| GCP
    GCP --> CSF
    
    CSF --> ALF
    CSF --> SLF
    CSF --> IF
    
    style DCE fill:#fff3e0
    style GCP fill:#fff3e0
    style CSF fill:#fff3e0
```

**Sources**: [src/eval/cache.py:95-140](), [src/eval/cache.py:142-181](), [src/eval/cache.py:183-228]()

### Cache Key Matching

Critical parameters that must match for cache reuse:

| Parameter | Purpose | Impact |
|-----------|---------|--------|
| `use_bfloat16_during_eval` | Precision mode | Affects numerical precision |
| `max_gen_len` | Generation length | Changes output content |
| `few_shot_random_seed` | Sampling seed | Affects data selection |

**Sources**: [src/eval/evaluate.py:52-56](), [src/eval/cache.py:159-162]()

## Result Processing

The result processing system aggregates scores across multiple configurations and datasets, providing statistical analysis and formatted output.

### Score Aggregation Functions

```mermaid
graph LR
    subgraph "Individual Scores"
        MCS["multiple_configAndScores<br/>Config-Score Pairs"]
        CS["concatenate_scores()<br/>Score Dictionary"]
    end
    
    subgraph "Statistical Processing"
        GAS["get_averageScores()<br/>Mean Calculation"]
        GSA["get_summaryOfScores_acrossPrompts()<br/>Summary Statistics"]
        ES["extact_score()<br/>Single Score Extraction"]
    end
    
    subgraph "Output Formatting"
        SRA["saveResult_acrossLabels()<br/>Label-based Output"]
        SRD["saveResult_acrossDatasetMixture()<br/>Dataset Mixture Output"]
        SAS["save_allScores()<br/>Complete Results"]
    end
    
    MCS --> CS
    CS --> GAS
    CS --> GSA
    CS --> ES
    
    GAS --> SRA
    GSA --> SRD
    ES --> SAS
    
    style CS fill:#f3e5f5
    style GAS fill:#f3e5f5
    style GSA fill:#f3e5f5
```

**Sources**: [src/eval/scores.py:45-88](), [src/eval/scores.py:91-106](), [src/eval/scores.py:122-142](), [src/eval/scores.py:173-230]()

### Multi-Configuration Evaluation

The `MultiEvaluationConfig` class enables systematic evaluation across parameter combinations:

- **Field Iteration**: Automatically generates configurations for specified parameter ranges [src/eval/MultiEvaluationConfig.py:34-46]()
- **Conditional Values**: Supports dependent parameter relationships [src/eval/MultiEvaluationConfig.py:47-48]()
- **Config Generation**: Creates individual `EvaluationConfig` instances [src/eval/MultiEvaluationConfig.py:49-58]()

**Sources**: [src/eval/MultiEvaluationConfig.py:6-59](), [src/eval/evaluate.py:220-252]()

## Integration with Other Systems

The evaluation framework integrates closely with other TIES-Merging components to provide comprehensive model assessment capabilities.

### System Interfaces

| Interface | Component | Integration Point |
|-----------|-----------|-------------------|
| Data Pipeline | `Batcher`, `PytorchDataset` | Dataset preparation and batching |
| Model System | `model.predict_mulChoice()`, `model.generate()` | Model inference calls |
| Training System | Checkpoint loading | Model state restoration |
| Merging System | Merged model evaluation | Post-merge assessment |

### Evaluation Entry Points

The framework provides multiple entry points for different evaluation scenarios:

- **Single Config**: `evaluate_fromConfig()` for individual evaluations [src/eval/evaluate.py:151-217]()
- **Multiple Configs**: `evaluate_multipleConfigs()` for batch evaluations [src/eval/evaluate.py:220-252]()  
- **Direct Model**: `evaluate_model()` for low-level evaluation [src/eval/evaluate.py:25-149]()

**Sources**: [src/eval/evaluate.py:151-252]()

The evaluation framework serves as the primary mechanism for assessing model performance throughout the TIES-Merging workflow, from individual model training through final merged model validation.

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/Checkpointer.py](src/model/Checkpointer.py)
- [src/model/ModelConfig.py](src/model/ModelConfig.py)

</details>



This document covers the model configuration, checkpointing, and state management systems used throughout the TIES-Merging framework. These systems handle model initialization, parameter tracking, checkpoint persistence, and training state management across training and evaluation phases.

For information about the overall training pipeline, see [Training System](#4.1). For details about model merging operations, see [Model Merging System](#4.2).

## Overview

The model management system consists of two primary components that work together to handle model lifecycle operations:

- **ModelConfig**: Centralized configuration management for model parameters, PEFT settings, and merging configurations
- **Checkpointer**: Handles model state persistence, metrics tracking, and checkpoint management during training

## Model Management Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        MC["ModelConfig<br/>src/model/ModelConfig.py"]
        BC["Base Config<br/>src/utils/Config.py"]
        CF["Config Files<br/>configs/*.json"]
    end
    
    subgraph "State Management Layer"
        CP["Checkpointer<br/>src/model/Checkpointer.py"]
        MT["Metrics Tracking<br/>runningSum_ofMetrics"]
        BT["Best Model Tracking<br/>current_bestScore"]
    end
    
    subgraph "Storage Layer"
        MS["Model Storage<br/>*.pt files"]
        TS["Training State<br/>training_state.dict"]
        LG["Logging<br/>log.json"]
        MW["Mixing Weights<br/>mixing_weights.json"]
    end
    
    subgraph "Integration Points"
        TR["Training Loop<br/>src/training.py"]
        MM["Model Merging<br/>src/ties_merging.py"]
        EV["Evaluation<br/>src/inference.py"]
    end
    
    BC --> MC
    CF --> MC
    MC --> CP
    
    CP --> MT
    CP --> BT
    CP --> MS
    CP --> TS
    CP --> LG
    CP --> MW
    
    TR --> MC
    TR --> CP
    MM --> MC
    EV --> MC
    
    style MC fill:#e1f5fe
    style CP fill:#e1f5fe
    style MS fill:#fff3e0
    style TS fill:#fff3e0
```

Sources: [src/model/ModelConfig.py:1-52](), [src/model/Checkpointer.py:1-270]()

## Model Configuration System

The `ModelConfig` class extends the base `Config` class to provide centralized management of model-related parameters and settings.

### Core Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `pretrained_model` | `"bigscience/T0_3B"` | Base model identifier |
| `max_seq_len` | `512` | Maximum sequence length |
| `peft_method` | `None` | Parameter-efficient fine-tuning method |
| `model_lambda` | `1` | Scaling factor for task vectors |
| `temperature` | `1` | Temperature for mixing weight computation |

### Model Merging Configuration

```mermaid
graph LR
    subgraph "ModelConfig Parameters"
        FMC["function_to_merge_checkpoints<br/>Merging Strategy"]
        MCK["model_checkpoints<br/>List of Checkpoint Paths"]
        TPR["trainable_param_regex<br/>Parameter Filter"]
        MLM["model_lambda<br/>Scaling Factor"]
    end
    
    subgraph "Lambda Configuration"
        LT["lambda_type<br/>vector-shared"]
        LI["lambda_init<br/>0.2"]
        SL["search_lambda<br/>none"]
        PLT["pretrained_lambda_type<br/>scalar-shared"]
    end
    
    subgraph "Usage Context"
        TM["TIES Merging<br/>ties_merging.py"]
        TV["Task Vectors<br/>Model Arithmetic"]
        BA["Basic Averaging<br/>Mean Strategy"]
    end
    
    FMC --> TM
    MCK --> TM
    TPR --> TM
    MLM --> TV
    
    LT --> TV
    LI --> TV
    SL --> TV
    PLT --> BA
```

Sources: [src/model/ModelConfig.py:17-38]()

## Checkpointing System

The `Checkpointer` class manages model state persistence, metrics tracking, and checkpoint selection throughout training.

### Checkpointer Initialization

The checkpointer is configured with several key parameters that control its behavior:

```mermaid
graph TB
    subgraph "Checkpointer.__init__ Parameters"
        TPR["trainableParameter_regex<br/>Parameter Filter"]
        ED["experiment_dir<br/>Storage Directory"]
        SMR["should_saveMostRecentCheckpoint<br/>Save Strategy"]
        SEC["should_saveEveryCheckpoint<br/>Save All Flag"]
        WS["world_size<br/>Distributed Training"]
        GCP["should_saveToGCP<br/>Cloud Storage"]
        GAF["gradient_accumulation_factor<br/>Metric Scaling"]
        CBS["current_bestScore<br/>Best Score Tracking"]
    end
    
    subgraph "Internal State"
        RSM["runningSum_ofMetrics<br/>Metric Accumulation"]
        NMU["number_ofMetricUpdates<br/>Update Counter"]
        NSB["numCheckpoints_sinceBestCheckpoint<br/>Early Stopping"]
        BMW["best_task_mixing_weights<br/>Optimal Weights"]
    end
    
    TPR --> RSM
    ED --> RSM
    SMR --> RSM
    SEC --> RSM
    CBS --> NSB
    GAF --> RSM
    RSM --> BMW
```

Sources: [src/model/Checkpointer.py:18-46]()

### Checkpoint Management Workflow

The checkpointing process involves multiple coordinated steps that handle metrics, model saving, and state management:

```mermaid
graph TD
    subgraph "Checkpoint Workflow"
        CP["checkpoint()<br/>Entry Point"]
        LMS["_log_metricAndScores()<br/>Metrics Logging"]
        GAM["_get_averageMetrics()<br/>Metric Computation"]
        IBC["_is_bestCheckpoint()<br/>Score Comparison"]
        UBC["_update_bestCheckpoint()<br/>Best Score Update"]
    end
    
    subgraph "Model Persistence"
        SC["_save_checkpoint()<br/>Model Parameters"]
        STS["_save_trainingState()<br/>Optimizer State"]
        GTP["_get_trainableParameters()<br/>Parameter Extraction"]
        CDD["_convertDistributedDict_toNonDistributedDict()<br/>Distributed Cleanup"]
    end
    
    subgraph "Storage Operations"
        BM["best_model.pt<br/>Best Checkpoint"]
        TS["training_state.dict<br/>Training State"]
        LJ["log.json<br/>Metrics Log"]
        MW["mixing_weights.json<br/>Weight History"]
    end
    
    CP --> LMS
    LMS --> GAM
    CP --> IBC
    IBC --> UBC
    CP --> SC
    CP --> STS
    SC --> GTP
    GTP --> CDD
    
    SC --> BM
    STS --> TS
    LMS --> LJ
    UBC --> MW
    
    style CP fill:#e1f5fe
    style SC fill:#c8e6c9
    style STS fill:#c8e6c9
```

Sources: [src/model/Checkpointer.py:190-237](), [src/model/Checkpointer.py:98-121]()

## Metrics Tracking and Aggregation

The checkpointer maintains running averages of training metrics and handles metric prioritization for checkpoint selection.

### Metric Priority System

The system uses a priority-based approach for determining the best checkpoint:

```python
METRICS_PRIORITY = ["score_to_select_checkpoint", "loss", "batch_idx"]
```

### Metric Update Process

```mermaid
graph LR
    subgraph "Metric Collection"
        CM["current_metrics<br/>Batch Metrics"]
        GAF["gradient_accumulation_factor<br/>Scaling Factor"]
        SM["scaled_metric<br/>Per-Example Metric"]
    end
    
    subgraph "Aggregation"
        RSM["runningSum_ofMetrics<br/>Cumulative Sum"]
        NMU["number_ofMetricUpdates<br/>Update Count"]
        AM["average_metric<br/>Final Average"]
    end
    
    subgraph "Reset Cycle"
        RC["Reset Counter<br/>number_ofMetricUpdates = 0"]
        RD["Reset Dict<br/>runningSum_ofMetrics = {}"]
    end
    
    CM --> SM
    GAF --> SM
    SM --> RSM
    RSM --> AM
    NMU --> AM
    AM --> RC
    AM --> RD
```

Sources: [src/model/Checkpointer.py:123-162]()

## State Management Integration

The model management system integrates with the broader training and evaluation pipeline through well-defined interfaces.

### Training Integration

```mermaid
graph TB
    subgraph "Training Loop Integration"
        TL["Training Loop<br/>training.py"]
        MC["ModelConfig<br/>Model Setup"]
        CP["Checkpointer<br/>State Management"]
    end
    
    subgraph "Checkpoint Triggers"
        EB["End of Batch<br/>Periodic Saving"]
        EE["End of Epoch<br/>Full Evaluation"]
        ES["Early Stopping<br/>Best Score Tracking"]
    end
    
    subgraph "State Persistence"
        MP["Model Parameters<br/>Trainable Weights"]
        OS["Optimizer State<br/>Adam/SGD State"]
        SS["Scheduler State<br/>Learning Rate"]
        MS["Metrics State<br/>Running Averages"]
    end
    
    TL --> MC
    TL --> CP
    CP --> EB
    CP --> EE
    CP --> ES
    
    EB --> MP
    EE --> OS
    EE --> SS
    EB --> MS
    
    style TL fill:#e1f5fe
    style CP fill:#c8e6c9
```

Sources: [src/model/Checkpointer.py:102-121](), [src/model/Checkpointer.py:190-237]()

## Distributed Training Support

The checkpointer handles distributed training scenarios by converting distributed model state dictionaries to non-distributed format for consistent checkpoint saving.

### Distributed State Dictionary Conversion

The `_convertDistributedDict_toNonDistributedDict` method removes the `module.` prefix that PyTorch's DistributedDataParallel adds to parameter names:

```mermaid
graph LR
    subgraph "Distributed Model"
        DS["Distributed State Dict<br/>module.encoder.weight"]
        WS["world_size > 1<br/>Multi-GPU Setup"]
    end
    
    subgraph "Conversion Process"
        PC["Pattern Compilation<br/>re.compile('module.')"]
        RS["Regex Substitution<br/>re.sub(pattern, '', k)"]
        OD["OrderedDict<br/>Clean Parameter Names"]
    end
    
    subgraph "Clean State Dict"
        CS["Clean State Dict<br/>encoder.weight"]
        TP["Trainable Parameters<br/>Filtered Subset"]
    end
    
    DS --> PC
    WS --> PC
    PC --> RS
    RS --> OD
    OD --> CS
    CS --> TP
```

Sources: [src/model/Checkpointer.py:49-62]()

## Parameter Management

The system provides flexible parameter filtering and extraction capabilities for different model architectures and training strategies.

### Trainable Parameter Extraction

The checkpointer extracts only trainable parameters based on configurable regex patterns, supporting various fine-tuning approaches like LoRA, IA3, and full fine-tuning:

```mermaid
graph TD
    subgraph "Parameter Extraction Pipeline"
        MS["model.state_dict()<br/>Full Model State"]
        CDD["Convert Distributed Dict<br/>Remove module. prefix"]
        GMP["get_modelParameters_stateDict<br/>Apply Regex Filter"]
        TPR["trainableParameter_regex<br/>Filter Pattern"]
    end
    
    subgraph "Filter Examples"
        FF["Full Fine-tuning<br/>.*"]
        LR["LoRA Adapters<br/>.*lora.*"]
        IA["IA3 Parameters<br/>.*ia3.*"]
    end
    
    subgraph "Output"
        TP["Trainable Parameters<br/>Filtered State Dict"]
        SC["Saved Checkpoint<br/>*.pt file"]
    end
    
    MS --> CDD
    CDD --> GMP
    TPR --> GMP
    GMP --> TP
    TP --> SC
    
    FF --> TPR
    LR --> TPR
    IA --> TPR
```

Sources: [src/model/Checkpointer.py:64-71](), [src/model/Checkpointer.py:98-100]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [environment.yml](environment.yml)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive guidance for setting up a development environment for the TIES-Merging repository. It covers environment configuration, dependency management, project structure understanding, and verification procedures for contributors to the codebase.

For information about system architecture and component interactions, see [System Architecture](#4). For details about configuration files and parameters, see [Configuration Reference](#6).

## Environment Configuration

The TIES-Merging project uses a hybrid dependency management approach with both Conda and pip packages to support the complex machine learning and natural language processing requirements.

### Primary Environment Setup

The repository provides a comprehensive Conda environment specification that establishes the foundation for development work.

#### Environment Setup Flow

```mermaid
graph TD
    A["Clone Repository"] --> B["Install Conda/Miniconda"]
    B --> C["Create Environment from environment.yml"]
    C --> D["Activate geocl Environment"]
    D --> E["Verify Core Dependencies"]
    E --> F["Install Additional pip Requirements"]
    F --> G["Validate Installation"]
    G --> H["Development Ready"]
    
    C --> I["Python 3.7.13 Base"]
    C --> J["Jupyter Lab Setup"]
    C --> K["Core System Libraries"]
    
    F --> L["transformers==4.24.0"]
    F --> M["torch==1.12.1+cu113"]
    F --> N["datasets==2.8.0"]
```

Sources: [environment.yml:1-294](), [requirements.txt:1-14]()

The environment uses the name `geocl` and establishes Python 3.7.13 as the base interpreter. The setup process involves creating the Conda environment first, then supplementing with additional pip packages for specialized ML functionality.

### Core Dependency Categories

The development environment organizes dependencies into several functional categories that directly support the system components.

#### Dependency-to-System Component Mapping

```mermaid
graph LR
    subgraph "ML_Framework"
        torch["torch==1.12.1+cu113"]
        pytorch_lightning["pytorch-lightning==1.8.6"]
        transformers["transformers==4.24.0"]
    end
    
    subgraph "Data_Processing"
        datasets["datasets==2.8.0"]
        sentencepiece["sentencepiece==0.1.97"]
        promptsource["promptsource==0.2.3"]
    end
    
    subgraph "Training_System"
        deepspeed["deepspeed==0.5.10"]
        accelerate["accelerate==0.13.1"]
        wandb["wandb"]
    end
    
    subgraph "Evaluation_Framework"
        evaluate["evaluate"]
        scikit_learn["scikit-learn"]
        rouge_score["rouge-score==0.1.2"]
    end
    
    subgraph "Development_Tools"
        jupyter["jupyter"]
        ipdb["ipdb"]
        black["black"]
    end
    
    torch --> training_py["src/training.py"]
    transformers --> model_config["src/model/ModelConfig.py"]
    datasets --> data_readers["src/data/"]
    deepspeed --> training_py
    evaluate --> evaluator["src/eval/Evaluator.py"]
    jupyter --> ties_minimal["src/ties_minimal.ipynb"]
```

Sources: [environment.yml:129-294](), [requirements.txt:1-14]()

### Critical Dependencies

| Component | Version | Purpose | System Integration |
|-----------|---------|---------|-------------------|
| `transformers` | 4.24.0 | Model architecture support | Core model loading in `ModelConfig` |
| `torch` | 1.12.1+cu113 | GPU acceleration | Training and inference pipelines |
| `datasets` | 2.8.0 | Dataset management | Data pipeline in `src/data/` |
| `deepspeed` | 0.5.10 | Distributed training | Training optimization |
| `wandb` | latest | Experiment tracking | Training monitoring |
| `promptsource` | 0.2.3 | Prompt templates | Evaluation framework |

Sources: [environment.yml:154](), [environment.yml:273](), [requirements.txt:3-4]()

## Project Architecture for Development

Understanding the codebase structure is essential for effective development contribution. The repository follows a modular design with clear separation of concerns.

### Development-Oriented Code Structure

```mermaid
graph TD
    subgraph "Entry_Points"
        training_py["src/training.py<br/>Main Training Script"]
        inference_py["src/inference.py<br/>Evaluation Runner"]
        ties_merging_py["src/ties_merging.py<br/>Merging Algorithms"]
    end
    
    subgraph "Core_Systems"
        model_dir["src/model/<br/>ModelConfig.py<br/>Checkpointer.py"]
        data_dir["src/data/<br/>Batcher.py<br/>PytorchDataset.py"]
        eval_dir["src/eval/<br/>Evaluator.py<br/>Scorer.py"]
    end
    
    subgraph "Configuration"
        configs["configs/<br/>*.json files"]
        env_yml["environment.yml"]
        req_txt["requirements.txt"]
    end
    
    subgraph "Development_Resources"
        jupyter_demo["src/ties_minimal.ipynb"]
        gitignore[".gitignore"]
        license["LICENSE.txt"]
    end
    
    training_py --> model_dir
    training_py --> data_dir
    inference_py --> eval_dir
    ties_merging_py --> model_dir
    
    configs --> training_py
    configs --> inference_py
    env_yml --> "Development Environment"
    req_txt --> "Additional Dependencies"
```

Sources: [environment.yml:1](), [requirements.txt:1](), [LICENSE.txt:1]()

## Development Workflow Setup

The development environment supports multiple workflows depending on the contribution focus.

### Environment Activation Commands

```bash
# Create environment from specification
conda env create -f environment.yml

# Activate the development environment  
conda activate geocl

# Install additional pip requirements
pip install -r requirements.txt
```

### Jupyter Development Support

The environment includes comprehensive Jupyter support for interactive development and experimentation.

| Package | Purpose | Development Use |
|---------|---------|-----------------|
| `jupyter` | Core notebook functionality | Interactive development |
| `jupyterlab` | Advanced notebook interface | Full-featured development |
| `ipykernel` | Python kernel support | Code execution |
| `ipywidgets` | Interactive widgets | UI components |

Sources: [environment.yml:39-47]()

### Code Quality Tools

The development environment includes tools for maintaining code quality and consistency.

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `black` | Code formatter | Consistent style |
| `flake8` | Linting | Error detection |
| `ipdb` | Debugger | Interactive debugging |

Sources: [environment.yml:143](), [requirements.txt:1](), [environment.yml:159]()

## GPU and Distributed Training Setup

The environment specifically configures CUDA support for GPU acceleration and distributed training capabilities.

### CUDA Configuration

The PyTorch installation includes CUDA 11.3 support, enabling GPU acceleration for training and inference operations.

```mermaid
graph LR
    cuda_torch["torch==1.12.1+cu113"] --> gpu_training["GPU Training Support"]
    cuda_vision["torchvision==0.13.1+cu113"] --> image_processing["Image Processing"]
    cuda_audio["torchaudio==0.12.1+cu113"] --> audio_processing["Audio Processing"]
    
    deepspeed["deepspeed==0.5.10"] --> distributed["Distributed Training"]
    accelerate["accelerate==0.13.1"] --> optimization["Training Optimization"]
    
    gpu_training --> training_py["src/training.py"]
    distributed --> training_py
    optimization --> training_py
```

Sources: [environment.yml:273-276](), [environment.yml:154](), [environment.yml:131]()

## Installation Verification

After environment setup, verify the installation by checking key components and their integration with the codebase.

### Verification Steps

| Component | Verification Command | Expected Result |
|-----------|---------------------|-----------------|
| Python Version | `python --version` | Python 3.7.13 |
| PyTorch CUDA | `python -c "import torch; print(torch.cuda.is_available())"` | True (if GPU available) |
| Transformers | `python -c "import transformers; print(transformers.__version__)"` | 4.24.0 |
| Datasets | `python -c "import datasets; print(datasets.__version__)"` | 2.8.0 |

### Integration Testing

Test the environment against actual system components to ensure proper setup.

```bash
# Verify data pipeline components
python -c "from src.data.Batcher import Batcher; print('Data pipeline OK')"

# Verify model configuration
python -c "from src.model.ModelConfig import ModelConfig; print('Model config OK')"  

# Verify evaluation framework
python -c "from src.eval.Evaluator import Evaluator; print('Evaluation OK')"
```

Sources: [environment.yml:99](), [environment.yml:273](), [environment.yml:279](), [environment.yml:152]()

## Development Environment Considerations

### Version Compatibility Notes

The environment specification contains some version considerations that developers should be aware of:

- **Python 3.7**: Required for compatibility with the specific transformer and torch versions
- **CUDA 11.3**: Matches the PyTorch build for GPU acceleration
- **Transformers 4.24.0**: Specific version required for model compatibility

### License and Contribution Guidelines

The repository uses BSD 3-Clause License, allowing modification and redistribution with proper attribution. Contributors should review the license terms before contributing.

Sources: [LICENSE.txt:1-14](), [environment.yml:99](), [environment.yml:273](), [environment.yml:279]()

### Environment Name Convention

The environment uses the name `geocl`, which appears to be inherited from a related project. Developers can rename this environment if needed for their local development setup.

Sources: [environment.yml:1]()