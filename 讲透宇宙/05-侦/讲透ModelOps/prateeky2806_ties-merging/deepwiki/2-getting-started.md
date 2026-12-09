<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 2 Getting Started · fetched 2026-11-28 -->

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

