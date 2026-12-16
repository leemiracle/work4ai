# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Distilling Step-by-Step system, explaining its research objectives, core methodology, and system capabilities. It covers the system's purpose as a machine learning framework for training smaller, more efficient language models that can outperform larger models using less training data through step-by-step reasoning distillation.

For detailed setup instructions, see [Installation and Setup](#2). For in-depth methodology explanation, see [Core Methodology](#3). For technical architecture details, see [System Architecture](#4). For usage examples and command-line options, see [Usage Guide](#5).

## What is Distilling Step-by-Step

The Distilling Step-by-Step system is a research implementation that introduces a novel training methodology for language models. Unlike standard fine-tuning or distillation approaches that only train models to produce final answers, this system simultaneously trains models to generate both task predictions and intermediate reasoning steps (rationales).

The key innovation is a multi-task learning framework that uses task prefixes (`"predict: "` and `"explain: "`) to train a single model to perform dual functions:
- **Prediction Generation**: Producing the final answer to a given task
- **Rationale Generation**: Explaining the step-by-step reasoning process

This approach enables smaller models (e.g., T5-Base) to achieve performance comparable to much larger language models while requiring significantly less training data.

**Sources:** [README.md:1-73]()

## System Capabilities

The system supports multiple training paradigms across various natural language processing tasks:

| Training Mode | Description | Label Source | Rationale Source |
|---------------|-------------|--------------|------------------|
| Standard Finetuning | Traditional supervised learning | Ground Truth | None |
| Standard Distillation | Learning from LLM predictions | LLM (PaLM/GPT) | None |
| Step-by-Step Distillation | Multi-task learning with rationales | GT or LLM | LLM (PaLM/GPT) |

### Supported Datasets
- **CQA**: Commonsense Question Answering
- **SVAMP**: Simple Math Word Problems  
- **ESNLI**: Explanatory Stanford Natural Language Inference
- **ANLI1**: Adversarial Natural Language Inference

### Supported Models
- T5-v1.1 variants: `small`, `base`, `large`, `xxl`
- Integration with HuggingFace Transformers ecosystem

**Sources:** [README.md:20-36]()

## High-Level System Architecture

### Core System Components

```mermaid
graph TB
    subgraph "Main Execution Pipeline"
        runpy["run.py"]
    end
    
    subgraph "Data Management Layer"
        datautils["data_utils.py"]
        datasetszip["datasets.zip"]
        llmpreds["LLM Predictions"]
    end
    
    subgraph "Training Infrastructure"
        trainutils["train_utils.py"]
        modelutils["model_utils.py"] 
        metricsmodule["metrics.py"]
    end
    
    subgraph "External Dependencies"
        transformers["HuggingFace Transformers"]
        t5models["T5 Models"]
    end
    
    runpy --> datautils
    runpy --> trainutils
    runpy --> metricsmodule
    datautils --> datasetszip
    datautils --> llmpreds
    trainutils --> modelutils
    modelutils --> transformers
    transformers --> t5models
    
    style runpy fill:#e1f5fe
    style datautils fill:#f3e5f5
    style trainutils fill:#e8f5e8
    style modelutils fill:#fff3e0
```

**Execution Flow Diagram**

```mermaid
flowchart LR
    cmdargs["Command Line Arguments"] --> runpy["run.py"]
    runpy --> dataselection["Dataset Selection"]
    dataselection --> llmintegration["LLM Integration Decision"] 
    llmintegration --> modeltype["Model Type Selection"]
    modeltype --> training["Training Orchestration"]
    training --> evaluation["Evaluation & Metrics"]
    
    subgraph "Data Processing"
        dataselection --> cqaloader["CQADatasetLoader"]
        dataselection --> svamploader["SVAMPDatasetLoader"]
        dataselection --> esnliloader["ESNLIDatasetLoader"]
        dataselection --> anli1loader["ANLI1DatasetLoader"]
    end
    
    subgraph "Training Modes"
        modeltype --> standardmode["standard"]
        modeltype --> taskprefixmode["task_prefix"]
    end
    
    subgraph "LLM Options"
        llmintegration --> palmpreds["PaLM Predictions"]
        llmintegration --> gptpreds["GPT Predictions"]  
        llmintegration --> nollm["No LLM"]
    end
```

**Sources:** [README.md:1-73](), system architecture diagrams

## Training Mode Architecture

The system implements three distinct training approaches through the `model_type` parameter:

### Standard Training (`model_type: standard`)
- Uses conventional single-task learning
- Supports both ground truth labels (`label_type: gt`) and LLM-generated labels (`label_type: llm`)
- Implemented via standard HuggingFace training pipeline

### Step-by-Step Training (`model_type: task_prefix`)
- Implements multi-task learning with task prefixes
- Trains model to handle both `"predict: "` and `"explain: "` prefixes
- Uses `TaskPrefixTrainer` and `TaskPrefixDataCollator` components
- Balances prediction and rationale losses via `alpha` parameter

```mermaid
graph TB
    subgraph "Multi-Task Training Architecture"
        input["Input Text"] --> taskprefix["Task Prefix Processing"]
        taskprefix --> predictprefix["predict: + input"]
        taskprefix --> explainprefix["explain: + input"]
        
        predictprefix --> t5model["T5 Encoder-Decoder"]
        explainprefix --> t5model
        
        t5model --> predictionhead["Prediction Output"]
        t5model --> rationablehead["Rationale Output"]
        
        predictionhead --> predloss["Prediction Loss"]
        rationablehead --> ratloss["Rationale Loss"]
        
        predloss --> combinedloss["α × pred_loss + (1-α) × rationale_loss"]
        ratloss --> combinedloss
        alphaparam["Alpha Parameter"] --> combinedloss
    end
    
    subgraph "Key Components"
        TaskPrefixTrainer["TaskPrefixTrainer"]
        TaskPrefixDataCollator["TaskPrefixDataCollator"]
        Seq2SeqTrainer["Seq2SeqTrainer"]
    end
    
    TaskPrefixTrainer --> t5model
    TaskPrefixDataCollator --> TaskPrefixTrainer
    Seq2SeqTrainer --> t5model
```

**Sources:** [README.md:25-26](), [README.md:33-36]()

## Key System Components

### Core Modules Overview

| Module | Primary Function | Key Classes/Functions |
|--------|------------------|----------------------|
| `run.py` | Main execution controller and argument parsing | Main execution flow |
| `data_utils.py` | Dataset loading and LLM integration | Dataset loaders for each task type |
| `train_utils.py` | Training orchestration and model setup | Training pipeline management |
| `model_utils.py` | Multi-task model components | `TaskPrefixTrainer`, `TaskPrefixDataCollator` |
| `metrics.py` | Evaluation and accuracy computation | Text accuracy, equation accuracy metrics |

### Configuration Parameters

The system uses command-line arguments for configuration:

- **Model Selection**: `--from_pretrained` (T5 model variants)
- **Dataset Selection**: `--dataset` (cqa, svamp, esnli, anli1)  
- **Training Mode**: `--model_type` (standard, task_prefix)
- **Label Source**: `--label_type` (gt, llm)
- **LLM Integration**: `--llm` (palm, gpt)
- **Multi-task Balance**: `--alpha` (0.0-1.0)

**Sources:** [README.md:18-37]()

## Research Context

This system implements the methodology described in the paper "Distilling Step-by-Step! Outperforming Larger Language Models with Less Training Data and Smaller Model Sizes" (arXiv:2305.02301). The research demonstrates that smaller models trained with step-by-step reasoning can achieve superior performance compared to larger models trained with conventional approaches, while requiring substantially less training data.

The implementation provides a complete framework for reproducing the paper's experimental results and extending the methodology to new tasks and datasets.

**Sources:** [README.md:3](), [README.md:63-72]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasets.zip](datasets.zip)

</details>



This page provides comprehensive instructions for setting up the Distilling Step-by-Step system environment, installing dependencies, and preparing datasets required for training and evaluation. This covers the prerequisites for running any experiments or training procedures in the system.

For information about running specific training modes after setup, see [Usage Guide](#5). For details about the system architecture and components, see [System Architecture](#4).

## System Requirements

The Distilling Step-by-Step system requires a Python environment with GPU support for efficient training of T5 models. The system has been tested with the following specifications:

| Component | Requirement |
|-----------|-------------|
| Python | 3.10.6 |
| CUDA Toolkit | 11.3 |
| PyTorch | 1.12.1 |
| GPU Memory | Recommended 8GB+ for base models |
| Disk Space | ~2GB for datasets and dependencies |

## Environment Setup

The system uses Conda for environment management to ensure reproducible installations across different systems.

### Installation Flow

```mermaid
flowchart TD
    A["Create conda environment<br/>python=3.10.6"] --> B["Activate distill environment"]
    B --> C["Install PyTorch 1.12.1<br/>with CUDA 11.3"]
    C --> D["Install transformers v4.24.0<br/>from HuggingFace"]
    D --> E["Install additional packages<br/>datasets, sentencepiece, etc."]
    E --> F["Extract datasets.zip<br/>to datasets/ directory"]
    F --> G["Verify installation<br/>run.py --help"]
    
    subgraph "Key Files Created"
        H["datasets/"]
        I["conda environment"]
        J["run.py executable"]
    end
    
    F --> H
    B --> I
    G --> J
```

### Conda Environment Creation

Create and activate the conda environment:

```bash
conda create --name distill python=3.10.6 -y
conda activate distill
```

The environment name `distill` corresponds to the project's distillation focus and should be activated before running any system components.

Sources: [README.md:6-9]()

### Core Dependencies Installation

Install PyTorch with CUDA support and essential packages:

```bash
conda install -y pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.3 -c pytorch
pip install git+https://github.com/huggingface/transformers@v4.24.0 datasets sentencepiece protobuf==3.20.* tensorboardX
```

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core ML Framework"
        PYTORCH["pytorch==1.12.1"]
        CUDA["cudatoolkit=11.3"]
        TORCH_VISION["torchvision==0.13.1"]
        TORCH_AUDIO["torchaudio==0.12.1"]
    end
    
    subgraph "Transformer Infrastructure"
        HF_TRANSFORMERS["transformers@v4.24.0<br/>(HuggingFace)"]
        DATASETS["datasets package"]
        SENTENCE_PIECE["sentencepiece"]
    end
    
    subgraph "Supporting Libraries"
        PROTOBUF["protobuf==3.20.*"]
        TENSORBOARD["tensorboardX"]
    end
    
    subgraph "System Components"
        RUN_PY["run.py"]
        TRAIN_UTILS["train_utils.py"]
        MODEL_UTILS["model_utils.py"]
        DATA_UTILS["data_utils.py"]
    end
    
    PYTORCH --> RUN_PY
    CUDA --> PYTORCH
    HF_TRANSFORMERS --> TRAIN_UTILS
    HF_TRANSFORMERS --> MODEL_UTILS
    DATASETS --> DATA_UTILS
    SENTENCE_PIECE --> HF_TRANSFORMERS
    PROTOBUF --> HF_TRANSFORMERS
    TENSORBOARD --> TRAIN_UTILS
```

The specific version of `transformers@v4.24.0` is required as the system's multi-task components in `model_utils.py` and `train_utils.py` depend on specific HuggingFace APIs that may have changed in later versions.

Sources: [README.md:10-12]()

## Dataset Preparation

The system requires pre-processed datasets that are distributed in the `datasets.zip` archive. Extract the datasets to the expected directory structure:

```bash
unzip datasets.zip
```

This creates a `datasets/` directory containing the processed datasets required by the data loaders in `data_utils.py`.

### Dataset Directory Structure

After extraction, the directory structure should contain:

```mermaid
graph TD
    ROOT["Project Root"]
    ROOT --> DATASETS_DIR["datasets/"]
    ROOT --> RUN_PY["run.py"]
    ROOT --> DATA_UTILS["data_utils.py"]
    
    DATASETS_DIR --> ESNLI["esnli/"]
    DATASETS_DIR --> ANLI1["anli1/"]
    DATASETS_DIR --> CQA["cqa/"]
    DATASETS_DIR --> SVAMP["svamp/"]
    
    subgraph "Dataset Loaders"
        ESNLI_LOADER["ESNLIDatasetLoader"]
        ANLI1_LOADER["ANLI1DatasetLoader"] 
        CQA_LOADER["CQADatasetLoader"]
        SVAMP_LOADER["SVAMPDatasetLoader"]
    end
    
    ESNLI --> ESNLI_LOADER
    ANLI1 --> ANLI1_LOADER
    CQA --> CQA_LOADER
    SVAMP --> SVAMP_LOADER
    
    DATA_UTILS --> ESNLI_LOADER
    DATA_UTILS --> ANLI1_LOADER
    DATA_UTILS --> CQA_LOADER
    DATA_UTILS --> SVAMP_LOADER
```

Each dataset directory contains JSON files with training, validation, and test splits, along with LLM-generated predictions and rationales that are loaded by the corresponding dataset loader classes.

Sources: [README.md:13-16]()

## Installation Verification

Verify the installation by checking that the main entry point is accessible and displays the available command-line arguments:

```bash
python run.py --help
```

This should display the full list of available arguments including:
- `--from_pretrained`: Model checkpoint selection
- `--dataset`: Dataset selection (`esnli`, `anli1`, `cqa`, `svamp`)
- `--model_type`: Training mode (`standard` or `task_prefix`)
- `--label_type`: Label source (`gt` or `llm`)

### Verification Checklist

| Component | Verification Command | Expected Result |
|-----------|---------------------|-----------------|
| Python Environment | `python --version` | Python 3.10.6 |
| PyTorch with CUDA | `python -c "import torch; print(torch.cuda.is_available())"` | True |
| HuggingFace Transformers | `python -c "import transformers; print(transformers.__version__)"` | 4.24.0.dev0 |
| Datasets | `ls datasets/` | esnli/ anli1/ cqa/ svamp/ |
| Main Script | `python run.py --help` | Usage information |

## Common Installation Issues

### CUDA Compatibility

If CUDA is not detected, verify that:
1. NVIDIA drivers are installed and compatible with CUDA 11.3
2. The conda environment is activated when running PyTorch commands
3. The correct CUDA toolkit version is installed

### HuggingFace Transformers Version

The system requires the specific git version `v4.24.0` due to API dependencies in `TaskPrefixTrainer` and `TaskPrefixDataCollator` classes. Using pip installation of transformers may cause compatibility issues.

### Memory Requirements

For larger models like `google/t5-v1_1-large` or `google/t5-v1_1-xxl`, ensure sufficient GPU memory is available or use the `--parallelize` flag for model parallelism across multiple GPUs.

Sources: [README.md:1-73]()

---

# Page: Core Methodology

# Core Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_utils.py](model_utils.py)

</details>



This document explains the step-by-step distillation approach that forms the foundation of the Distilling Step-by-Step system. It covers the multi-task learning architecture, loss computation mechanism, and how this methodology differs from standard finetuning and distillation approaches. For implementation details of specific training modes, see [Usage Guide](#5). For system components and execution flow, see [System Architecture](#4).

## Fundamental Concept

The Distilling Step-by-Step methodology introduces a novel approach to model training that simultaneously teaches models to generate both final predictions and intermediate reasoning steps (rationales). Unlike standard distillation which only transfers final outputs from teacher to student models, this approach captures and transfers the reasoning process itself.

### Training Paradigm Comparison

| Approach | Input Processing | Output Generation | Knowledge Transfer |
|----------|------------------|-------------------|-------------------|
| Standard Finetuning | Single task prefix | Final answer only | Ground truth labels |
| Standard Distillation | Single task prefix | Final answer only | LLM predictions |
| Step-by-Step Distillation | Dual task prefixes | Answer + rationale | LLM predictions + reasoning |

The system operates through two distinct task prefixes that transform the same input into different learning objectives:

**Multi-Task Training Architecture**

```mermaid
graph TB
    subgraph InputProcessing["Input Processing"]
        RawInput["Raw Input"] --> TaskPrefixDataCollator
        TaskPrefixDataCollator --> PredictTask["predict: + input"]
        TaskPrefixDataCollator --> ExplainTask["explain: + input"]
    end
    
    subgraph ModelArchitecture["T5 Model Architecture"]
        PredictTask --> T5Model["T5 Encoder-Decoder"]
        ExplainTask --> T5Model
        T5Model --> PredictionHead["Prediction Output"]
        T5Model --> RationaleHead["Rationale Output"]
    end
    
    subgraph LossComputation["Loss Computation"]
        PredictionHead --> PredLoss["pred_outputs.loss"]
        RationaleHead --> ExplLoss["expl_outputs.loss"] 
        PredLoss --> WeightedLoss["α × pred_loss + (1-α) × expl_loss"]
        ExplLoss --> WeightedLoss
        AlphaParameter["alpha parameter"] --> WeightedLoss
    end
    
    subgraph TrainingComponents["Implementation Components"]
        TaskPrefixTrainer --> ComputeLoss["compute_loss()"]
        ComputeLoss --> WeightedLoss
    end
```

*Sources: [README.md:25-26](), [model_utils.py:42-55]()*

## Multi-Task Architecture Implementation

The core methodology is implemented through specialized components that handle the dual-task nature of step-by-step distillation:

### TaskPrefixDataCollator

The `TaskPrefixDataCollator` class extends HuggingFace's `DataCollatorForSeq2Seq` to prepare data for multi-task training. It splits each training example into two separate tasks:

```mermaid
graph LR
    subgraph DataSeparation["Data Separation Process"]
        Features["Input Features"] --> DataFrame["pd.DataFrame(features)"]
        DataFrame --> PredFeatures["pred_features"]
        DataFrame --> ExplFeatures["expl_features"]
    end
    
    subgraph FeatureMapping["Feature Mapping"]
        PredFeatures --> PredCols["input_ids, attention_mask, labels"]
        ExplFeatures --> ExplCols["expl_input_ids, expl_attention_mask, aux_labels"]
        ExplCols --> RenamedCols["→ input_ids, attention_mask, labels"]
    end
    
    subgraph OutputFormat["Output Structure"]
        PredCols --> PredBatch["pred: batch"]
        RenamedCols --> ExplBatch["expl: batch"]
        PredBatch --> FinalOutput["{'pred': pred_features, 'expl': expl_features}"]
        ExplBatch --> FinalOutput
    end
```

*Sources: [model_utils.py:26-39]()*

### TaskPrefixTrainer

The `TaskPrefixTrainer` extends HuggingFace's `Seq2SeqTrainer` to implement weighted multi-task learning:

**Loss Computation Mechanism**

```mermaid
flowchart TD
    subgraph ModelForward["Forward Pass"]
        Inputs["inputs"] --> PredInputs["inputs['pred']"]
        Inputs --> ExplInputs["inputs['expl']"]
        PredInputs --> ModelPred["model(**inputs['pred'])"]
        ExplInputs --> ModelExpl["model(**inputs['expl'])"]
    end
    
    subgraph LossCalculation["Loss Calculation"]
        ModelPred --> PredOutputs["pred_outputs.loss"]
        ModelExpl --> ExplOutputs["expl_outputs.loss"]
        PredOutputs --> WeightedSum["self.alpha * pred_outputs.loss"]
        ExplOutputs --> WeightedSum2["(1. - self.alpha) * expl_outputs.loss"]
        WeightedSum --> FinalLoss["Combined Loss"]
        WeightedSum2 --> FinalLoss
    end
    
    subgraph Parameters["Training Parameters"]
        Alpha["self.alpha"] --> WeightedSum
        Alpha --> WeightedSum2
        OutputRationale["self.output_rationale"] --> PredictionStep["prediction_step()"]
    end
```

*Sources: [model_utils.py:42-56]()*

## Loss Function Mathematics

The step-by-step distillation methodology uses a weighted combination of two loss functions:

```
Total Loss = α × L_prediction + (1 - α) × L_rationale
```

Where:
- **α (alpha)**: Task weight parameter controlling the balance between prediction and rationale learning
- **L_prediction**: Cross-entropy loss for final answer prediction
- **L_rationale**: Cross-entropy loss for rationale generation

### Alpha Parameter Configuration

| Alpha Value | Training Focus | Use Case |
|-------------|----------------|----------|
| α = 1.0 | Pure prediction | Standard finetuning equivalent |
| α = 0.5 | Balanced multi-task | Recommended for step-by-step distillation |
| α = 0.0 | Pure rationale | Reasoning-focused training |

The recommended value of `α = 0.5` provides equal weighting to both tasks, allowing the model to learn comprehensive reasoning while maintaining prediction accuracy.

*Sources: [README.md:25-26](), [model_utils.py:53]()*

## Training Mode Comparison

The system supports three distinct training paradigms through the `model_type` parameter:

**Training Mode Decision Tree**

```mermaid
graph TD
    ModelType{"model_type parameter"} 
    ModelType --> Standard["standard"]
    ModelType --> TaskPrefix["task_prefix"]
    
    Standard --> LabelType{"label_type parameter"}
    LabelType --> GT["gt: Standard Finetuning"]
    LabelType --> LLM["llm: Standard Distillation"]
    
    TaskPrefix --> StepByStep["Step-by-Step Distillation"]
    StepByStep --> DualTask["Dual task training"]
    DualTask --> PredictionTask["Prediction: final answers"]
    DualTask --> RationaleTask["Rationale: reasoning steps"]
    
    GT --> Seq2SeqTrainer["Uses: Seq2SeqTrainer"]
    LLM --> Seq2SeqTrainer
    PredictionTask --> TaskPrefixTrainer["Uses: TaskPrefixTrainer"]
    RationaleTask --> TaskPrefixTrainer
```

*Sources: [README.md:33-35](), [model_utils.py:42]()*

### Key Differences

**Standard Approaches:**
- Train on single task (prediction only)
- Use standard HuggingFace `Seq2SeqTrainer`
- Generate final answers without explicit reasoning

**Step-by-Step Distillation:**
- Train on dual tasks simultaneously  
- Use custom `TaskPrefixTrainer` with weighted loss
- Generate both answers and reasoning rationales
- Enables smaller models to achieve better performance

## Prediction and Evaluation

During inference, the `TaskPrefixTrainer` handles prediction for both tasks through the `prediction_step` method:

**Prediction Process Flow**

```mermaid
sequenceDiagram
    participant Trainer as TaskPrefixTrainer
    participant Model as T5Model
    participant PredTask as Prediction Task
    participant ExplTask as Explanation Task
    
    Trainer->>Model: inputs['pred']
    Model->>PredTask: Forward pass
    PredTask->>Trainer: pred_outputs
    
    alt output_rationale enabled
        Trainer->>Model: inputs['expl'] 
        Model->>ExplTask: Forward pass
        ExplTask->>Trainer: expl_outputs
    else output_rationale disabled
        Trainer->>Trainer: expl_outputs = pred_outputs (placeholder)
    end
    
    Trainer->>Trainer: Combine losses: α × pred_loss + (1-α) × expl_loss
    Trainer->>Trainer: Return [pred_outputs, expl_outputs]
```

*Sources: [model_utils.py:58-78]()*

This architecture enables the system to generate both task-specific outputs while maintaining a unified training framework that can scale to different model sizes and datasets.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.py](run.py)
- [train_utils.py](train_utils.py)

</details>



This document provides a technical overview of the Distilling Step-by-Step system architecture, explaining how the core components interact and the overall execution flow. This system implements a configurable machine learning pipeline that supports standard finetuning, standard distillation, and the novel step-by-step distillation methodology for training language models.

For detailed information about specific subsystems, see [Data Processing Pipeline](#4.1), [Multi-Task Model Components](#4.2), [Training Infrastructure](#4.3), [Evaluation Framework](#4.4), and [Main Execution Pipeline](#4.5).

## System Overview

The Distilling Step-by-Step system is built around a single entry point [`run.py`](run.py:203-229)() that orchestrates the entire training pipeline through command-line arguments. The system supports three distinct training modes controlled by the `model_type` and `label_type` parameters, with optional LLM augmentation for rationale generation.

### Core Execution Flow

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> RUN["run.py::run()"]
    RUN --> DATASET["Dataset Selection & Loading"]
    DATASET --> LLM_AUG["LLM Augmentation Decision"]
    LLM_AUG --> TOKENIZE["Tokenization Strategy"]
    TOKENIZE --> TRAINING["Training Orchestration"]
    TRAINING --> EVAL["Evaluation"]

    subgraph "Dataset Loaders"
        CQA["CQADatasetLoader"]
        SVAMP["SVAMPDatasetLoader"] 
        ESNLI["ESNLIDatasetLoader"]
        ANLI["ANLI1DatasetLoader"]
        ASDIV["ASDivDatasetLoader"]
    end

    subgraph "LLM Integration"
        PALM["load_llm_preds()"]
        GPT["load_gpt_preds()"]
        NONE["No LLM"]
    end

    subgraph "Training Modes"
        STANDARD["Seq2SeqTrainer"]
        TASKPREFIX["TaskPrefixTrainer"]
    end

    DATASET --> CQA
    DATASET --> SVAMP
    DATASET --> ESNLI
    DATASET --> ANLI
    DATASET --> ASDIV

    LLM_AUG --> PALM
    LLM_AUG --> GPT
    LLM_AUG --> NONE

    TRAINING --> STANDARD
    TRAINING --> TASKPREFIX
```

**Sources:** [run.py:26-201](), [data_utils.py](), [train_utils.py:32-109]()

## Core Component Architecture

The system is organized into five primary modules that handle distinct aspects of the training pipeline:

```mermaid
graph TB
    subgraph "Main Controller"
        RUN_PY["run.py"]
    end
    
    subgraph "Data Management"
        DATA_UTILS["data_utils.py"]
        DATASETS_ZIP["datasets.zip"]
    end
    
    subgraph "Training Infrastructure" 
        TRAIN_UTILS["train_utils.py"]
        MODEL_UTILS["model_utils.py"]
    end
    
    subgraph "Evaluation"
        METRICS["metrics.py"]
    end
    
    subgraph "External Dependencies"
        HF_TRANSFORMERS["transformers.T5ForConditionalGeneration"]
        HF_TOKENIZER["transformers.AutoTokenizer"]
        HF_TRAINER["transformers.Seq2SeqTrainer"]
    end

    RUN_PY --> DATA_UTILS
    RUN_PY --> TRAIN_UTILS
    RUN_PY --> METRICS
    
    DATA_UTILS --> DATASETS_ZIP
    TRAIN_UTILS --> MODEL_UTILS
    TRAIN_UTILS --> HF_TRANSFORMERS
    TRAIN_UTILS --> HF_TOKENIZER
    TRAIN_UTILS --> HF_TRAINER
    
    MODEL_UTILS --> HF_TRANSFORMERS
```

**Sources:** [run.py:21-23](), [train_utils.py:20-25]()

## Configuration-Driven Execution Paths

The system's behavior is entirely determined by command-line arguments that control three key decision points:

| Parameter | Values | Impact |
|-----------|--------|---------|
| `model_type` | `standard`, `task_prefix` | Determines trainer class and tokenization strategy |
| `label_type` | `gt`, `llm` | Selects ground truth or LLM-generated labels |
| `llm` | `palm`, `gpt`, `None` | Enables rationale augmentation |

### Training Mode Selection

```mermaid
graph TD
    ARGS["Command Arguments"] --> MODEL_TYPE{"model_type"}
    MODEL_TYPE -->|"standard"| STANDARD_MODE["Standard Training Mode"]
    MODEL_TYPE -->|"task_prefix"| TASK_PREFIX_MODE["Multi-task Training Mode"]
    
    STANDARD_MODE --> LABEL_TYPE_STD{"label_type"}
    LABEL_TYPE_STD -->|"gt"| FINETUNING["Standard Finetuning"]
    LABEL_TYPE_STD -->|"llm"| DISTILLATION["Standard Distillation"]
    
    TASK_PREFIX_MODE --> STEP_BY_STEP["Step-by-Step Distillation"]
    
    subgraph "Trainer Selection"
        FINETUNING --> SEQ2SEQ_1["Seq2SeqTrainer"]
        DISTILLATION --> SEQ2SEQ_2["Seq2SeqTrainer"] 
        STEP_BY_STEP --> TASK_PREFIX_TRAINER["TaskPrefixTrainer"]
    end
    
    subgraph "Data Collator Selection"
        SEQ2SEQ_1 --> STANDARD_COLLATOR_1["DataCollatorForSeq2Seq"]
        SEQ2SEQ_2 --> STANDARD_COLLATOR_2["DataCollatorForSeq2Seq"]
        TASK_PREFIX_TRAINER --> TASK_COLLATOR["TaskPrefixDataCollator"]
    end
```

**Sources:** [run.py:187-198](), [train_utils.py:78-106]()

## Data Flow Architecture

The system processes data through several transformation stages, with different paths depending on the presence of LLM augmentation:

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Sources"
        DATASETS_ZIP["datasets.zip"]
        LLM_PREDS["LLM Predictions Files"]
    end
    
    subgraph "Data Loading"
        LOADER["DatasetLoader.load_from_json()"]
        LLM_LOADER["DatasetLoader.load_llm_preds()"]
    end
    
    subgraph "Data Transformation"
        COLUMN_ADD["datasets.add_column()"]
        COLUMN_RENAME["datasets.rename_column()"]
        SUBSAMPLE["datasets.train_test_split()"]
    end
    
    subgraph "Tokenization"
        TOKENIZE_STANDARD["tokenize_function (standard)"]
        TOKENIZE_TASK["tokenize_function (task_prefix)"]
    end
    
    subgraph "Training Data"
        TOKENIZED_DATASETS["tokenized_datasets"]
    end

    DATASETS_ZIP --> LOADER
    LLM_PREDS --> LLM_LOADER
    
    LOADER --> COLUMN_ADD
    LLM_LOADER --> COLUMN_ADD
    COLUMN_ADD --> COLUMN_RENAME
    COLUMN_RENAME --> SUBSAMPLE
    
    SUBSAMPLE --> TOKENIZE_STANDARD
    SUBSAMPLE --> TOKENIZE_TASK
    
    TOKENIZE_STANDARD --> TOKENIZED_DATASETS
    TOKENIZE_TASK --> TOKENIZED_DATASETS
```

**Sources:** [run.py:51-185]()

## Training Architecture Variants

The system supports two distinct training architectures that are selected based on the `model_type` parameter:

### Standard vs Task-Prefix Architecture

```mermaid
graph TB
    subgraph "Standard Architecture (model_type='standard')"
        INPUT_STD["Input Text"] --> TOKENIZER_STD["AutoTokenizer"]
        TOKENIZER_STD --> T5_STD["T5ForConditionalGeneration"]
        T5_STD --> OUTPUT_STD["Label Prediction"]
        
        COLLATOR_STD["DataCollatorForSeq2Seq"] --> SEQ2SEQ["Seq2SeqTrainer"]
        SEQ2SEQ --> LOSS_STD["Standard Loss"]
    end
    
    subgraph "Task-Prefix Architecture (model_type='task_prefix')"
        INPUT_TASK["Input Text"] --> PREFIX_PRED["'predict: ' + input"]
        INPUT_TASK --> PREFIX_EXPL["'explain: ' + input"]
        
        PREFIX_PRED --> TOKENIZER_PRED["AutoTokenizer"]
        PREFIX_EXPL --> TOKENIZER_EXPL["AutoTokenizer"]
        
        TOKENIZER_PRED --> T5_TASK["T5ForConditionalGeneration"]
        TOKENIZER_EXPL --> T5_TASK
        
        T5_TASK --> PRED_HEAD["Prediction Head"]
        T5_TASK --> RAT_HEAD["Rationale Head"]
        
        COLLATOR_TASK["TaskPrefixDataCollator"] --> TASK_TRAINER["TaskPrefixTrainer"]
        TASK_TRAINER --> LOSS_MULTI["α × pred_loss + (1-α) × rationale_loss"]
    end
```

**Sources:** [run.py:138-171](), [train_utils.py:78-106](), [model_utils.py]()

The task-prefix architecture enables the core innovation of step-by-step distillation by simultaneously training the model to generate both predictions and rationales through different input prefixes, with loss weighting controlled by the `alpha` parameter [run.py:207]().

## Component Responsibilities

| Component | Primary Responsibility | Key Classes/Functions |
|-----------|----------------------|----------------------|
| `run.py` | Execution orchestration and configuration management | `run()`, argument parsing |
| `data_utils.py` | Dataset loading and LLM prediction integration | `CQADatasetLoader`, `load_llm_preds()` |
| `train_utils.py` | Training infrastructure and model initialization | `train_and_evaluate()`, `get_config_dir()` |
| `model_utils.py` | Multi-task training components | `TaskPrefixTrainer`, `TaskPrefixDataCollator` |
| `metrics.py` | Evaluation and accuracy computation | `compute_metrics_text()`, `compute_metrics_equation()` |

**Sources:** [run.py:26-201](), [train_utils.py:32-109](), [README.md:19-61]()

This architecture provides a flexible foundation for experimenting with different training methodologies while maintaining clean separation of concerns between data processing, model configuration, and training orchestration.

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_utils.py](data_utils.py)
- [datasets.zip](datasets.zip)

</details>



This document details the data processing pipeline that handles dataset loading, transformation, and augmentation with Large Language Model (LLM) predictions. The pipeline is responsible for converting raw datasets into the format required for training and evaluation in the step-by-step distillation framework.

For information about the multi-task model components that consume this processed data, see [Multi-Task Model Components](#4.2). For details about the training infrastructure that orchestrates the data pipeline, see [Training Infrastructure](#4.3).

## Overview

The data processing pipeline is implemented primarily in [data_utils.py:1-504]() and provides a unified interface for handling multiple datasets through a base `DatasetLoader` class and dataset-specific implementations. The pipeline supports both ground truth labels and LLM-generated predictions with rationales.

### Core Data Processing Flow

```mermaid
flowchart TD
    A["Raw Dataset Sources"] --> B["DatasetLoader.load_from_source()"]
    B --> C["DatasetLoader.to_json()"]
    C --> D["JSON Storage in datasets/"]
    D --> E["DatasetLoader.load_from_json()"]
    E --> F["Dataset._post_process()"]
    F --> G["Processed HuggingFace Dataset"]
    
    H["LLM Predictions"] --> I["DatasetLoader.load_llm_preds()"]
    I --> J["_parse_llm_output()"]
    J --> K["Extracted Rationales & Labels"]
    
    L["GPT Predictions"] --> M["DatasetLoader.load_gpt_preds()"]
    M --> N["_parse_gpt_output()"]
    N --> O["Extracted Rationales & Labels"]
    
    G --> P["Training Data"]
    K --> P
    O --> P
```

**Data Pipeline Architecture**

The pipeline follows a three-stage process: source loading, JSON serialization, and final processing with optional LLM augmentation.

Sources: [data_utils.py:45-79](), [data_utils.py:82-123]()

## Dataset Loader Architecture

The system uses an object-oriented design with a base `DatasetLoader` class that defines the common interface and dataset-specific subclasses that implement the details.

### Class Hierarchy

```mermaid
classDiagram
    class DatasetLoader {
        +dataset_name: str
        +source_dataset_name: str
        +batch_size: int
        +train_batch_idxs: range
        +test_batch_idxs: range
        +load_from_source()
        +to_json(datasets)
        +load_from_json()
        +load_llm_preds(split)
        +load_gpt_preds(split)
        +_post_process(datasets)*
        +_parse_llm_output(output)*
        +_parse_gpt_output(output)*
    }
    
    class CQADatasetLoader {
        +dataset_name: "cqa"
        +source_dataset_name: "cos_e"
        +batch_size: 1000
        +_post_process(datasets)
        +_parse_llm_output(output)
        +_parse_gpt_output(output)
    }
    
    class SVAMPDatasetLoader {
        +dataset_name: "svamp"
        +batch_size: 500
        +_post_process(datasets)
        +_parse_llm_output(output)
        +_parse_gpt_output(output)
    }
    
    class ESNLIDatasetLoader {
        +dataset_name: "esnli"
        +batch_size: 5500
        +_post_process(datasets)
        +_parse_llm_output(output)
        +_parse_gpt_output(output)
    }
    
    class ANLIDatasetLoader {
        +_post_process(datasets)
        +_parse_llm_output(output)
        +_parse_gpt_output(output)
    }
    
    class ANLI1DatasetLoader {
        +dataset_name: "anli1"
        +source_dataset_name: "anli"
        +batch_size: 5000
    }
    
    class ASDivDatasetLoader {
        +dataset_name: "asdiv"
        +batch_size: 1000
        +_parse_llm_output(output)
    }
    
    DatasetLoader <|-- CQADatasetLoader
    DatasetLoader <|-- SVAMPDatasetLoader
    DatasetLoader <|-- ESNLIDatasetLoader
    DatasetLoader <|-- ANLIDatasetLoader
    DatasetLoader <|-- ASDivDatasetLoader
    ANLIDatasetLoader <|-- ANLI1DatasetLoader
```

**Dataset Loader Class Structure**

Each dataset loader inherits from the base class and implements dataset-specific processing logic.

Sources: [data_utils.py:27-124](), [data_utils.py:126-484]()

### Dataset Configuration

| Dataset | Source | Batch Size | Train Batches | Test Batches | Has Validation |
|---------|--------|------------|---------------|--------------|----------------|
| CQA | cos_e v1.11 | 1000 | 10 | 2 | No |
| SVAMP | svamp | 500 | 2 | 1 | No |
| ESNLI | esnli | 5500 | 100/10 | 2 | Yes |
| ANLI1 | anli | 5000 | 4 | 1 | Yes |
| ASDiv | asdiv | 1000 | 3 | 1 | No |

Sources: [data_utils.py:127-141](), [data_utils.py:203-218](), [data_utils.py:351-372](), [data_utils.py:468-484](), [data_utils.py:292-305]()

## Data Storage and Loading

### JSON-Based Dataset Storage

The pipeline uses a standardized JSON format for dataset persistence under the `DATASET_ROOT = 'datasets'` directory structure:

```
datasets/
├── {dataset_name}/
│   ├── {dataset_name}_train.json
│   ├── {dataset_name}_test.json
│   ├── {dataset_name}_valid.json (if has_valid=True)
│   └── llm/
│       ├── train_CoT_{batch_idx}.json
│       └── test_CoT_{batch_idx}.json
└── gpt-neox/
    └── {dataset_name}/
        ├── train.json
        └── test.json
```

### Dataset Loading Process

```mermaid
sequenceDiagram
    participant Client
    participant DatasetLoader
    participant HuggingFace
    participant FileSystem
    
    Client->>DatasetLoader: load_from_json()
    DatasetLoader->>FileSystem: Load JSON files
    FileSystem-->>DatasetLoader: Raw JSON data
    DatasetLoader->>HuggingFace: load_dataset('json', data_files)
    HuggingFace-->>DatasetLoader: Dataset objects
    DatasetLoader->>DatasetLoader: _post_process(datasets)
    DatasetLoader->>DatasetLoader: Subsample training data
    DatasetLoader-->>Client: Processed datasets
```

**Dataset Loading Sequence**

The loading process reads JSON files, creates HuggingFace Dataset objects, applies dataset-specific post-processing, and subsamples training data based on batch indices.

Sources: [data_utils.py:60-79](), [data_utils.py:24]()

## LLM Prediction Integration

The pipeline supports two types of LLM predictions for data augmentation:

### PaLM/LLM Predictions

```mermaid
flowchart LR
    A["llm/train_CoT_{idx}.json"] --> B["load_llm_preds()"]
    B --> C["_parse_llm_output()"]
    C --> D["Rationale"]
    C --> E["Label"]
    
    F["Output Format:<br/>'rationale text So the answer is (x) label'"] --> C
```

**PaLM Prediction Processing**

LLM predictions are stored in batch files and parsed to extract rationales and labels using dataset-specific parsing logic.

Sources: [data_utils.py:82-95](), [data_utils.py:167-179]()

### GPT Predictions

```mermaid
flowchart LR
    A["gpt-neox/{dataset}/split.json"] --> B["load_gpt_preds()"]
    B --> C["_parse_gpt_output()"]
    C --> D["Rationale"]
    C --> E["Label"]
    
    F["Similar parsing but<br/>different file structure"] --> C
```

**GPT Prediction Processing**

GPT predictions use a different file organization but similar parsing approach to extract rationales and labels.

Sources: [data_utils.py:98-111](), [data_utils.py:182-199]()

## Dataset-Specific Processing

### Question Answering Datasets (CQA)

The `CQADatasetLoader` processes the CommonsenseQA dataset with multiple choice questions:

```python
# Input transformation in _post_process()
input = f'{question}\nAnswer Choices:\n(a) {c_0}\n(b) {c_1}\n(c) {c_2}\n(d) {c_3}\n(e) {c_4}'
```

**CQA Data Transformation**

Formats questions with labeled answer choices and removes unnecessary columns.

Sources: [data_utils.py:144-164]()

### Math Word Problems (SVAMP, ASDiv)

Math datasets require equation-based answer processing:

```python
# SVAMP processing extracts equations
equation = data["Equation"]
dataset.append({'input': input, 'label': equation})
```

**Math Dataset Processing**

Focuses on extracting mathematical equations as target labels for training.

Sources: [data_utils.py:221-247](), [data_utils.py:314-324]()

### Natural Language Inference (ESNLI, ANLI1)

NLI datasets convert numeric labels to text representations:

```python
# Label conversion in _post_process()
if example['label'] == 0: example['label'] = 'entailment'
elif example['label'] == 1: example['label'] = 'neutral'  
elif example['label'] == 2: example['label'] = 'contradiction'
```

**NLI Label Processing**

Converts integer labels to human-readable text labels for consistency.

Sources: [data_utils.py:375-390](), [data_utils.py:420-434]()

### LLM Output Parsing Strategies

Each dataset implements specific parsing logic for extracting rationales and labels from LLM outputs:

| Dataset | Parsing Pattern | Example |
|---------|-----------------|---------|
| CQA | `split('So the answer is')` | "reasoning text So the answer is (a) choice" |
| SVAMP | `split('The answer is')` | "steps The answer is (equation)" |
| ESNLI | `split("Answer:")` | "reasoning Answer: entailment" |
| ANLI1 | `split("So the answer is")` | "reasoning So the answer is contradiction" |

Sources: [data_utils.py:167-179](), [data_utils.py:254-270](), [data_utils.py:393-400](), [data_utils.py:437-447]()

---

# Page: Multi-Task Model Components

# Multi-Task Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model_utils.py](model_utils.py)

</details>



This page documents the core multi-task model components that enable simultaneous prediction and rationale generation in the Distilling Step-by-Step system. These components extend HuggingFace's standard training infrastructure to support the dual-task learning approach where models learn to both predict answers and generate explanatory rationales.

For information about data processing and dataset preparation, see [Data Processing Pipeline](#4.1). For broader training orchestration and model initialization, see [Training Infrastructure](#4.3).

## Component Overview

The multi-task model architecture consists of two primary components implemented in `model_utils.py`:

| Component | Purpose | Base Class |
|-----------|---------|------------|
| `TaskPrefixDataCollator` | Splits input features into prediction and explanation tasks | `DataCollatorForSeq2Seq` |
| `TaskPrefixTrainer` | Manages multi-task training with weighted loss combination | `Seq2SeqTrainer` |

These components work together to transform standard sequence-to-sequence training into a multi-task learning framework.

Sources: [model_utils.py:24-78]()

## TaskPrefixDataCollator

The `TaskPrefixDataCollator` handles the separation of input features into distinct prediction and explanation tasks during batch preparation.

### Data Feature Separation

```mermaid
flowchart TB
    subgraph Input["Input Features"]
        A["input_ids"]
        B["attention_mask"] 
        C["labels"]
        D["aux_labels"]
        E["expl_input_ids"]
        F["expl_attention_mask"]
    end
    
    subgraph DataCollator["TaskPrefixDataCollator.__call__"]
        G["features_df = pd.DataFrame(features)"]
        H["Split into pred_features and expl_features"]
    end
    
    subgraph PredTask["Prediction Task Features"]
        I["input_ids"]
        J["attention_mask"]
        K["labels"]
    end
    
    subgraph ExplTask["Explanation Task Features"] 
        L["expl_input_ids → input_ids"]
        M["expl_attention_mask → attention_mask"]
        N["aux_labels → labels"]
    end
    
    subgraph Output["Collated Output"]
        O["{'pred': pred_features, 'expl': expl_features}"]
    end
    
    Input --> DataCollator
    DataCollator --> PredTask
    DataCollator --> ExplTask
    PredTask --> Output
    ExplTask --> Output
```

The collator performs column filtering and renaming to create two separate feature sets:
- **Prediction features**: Standard input/output pairs for answer generation
- **Explanation features**: Input/rationale pairs for explanation generation

Sources: [model_utils.py:26-39]()

### Implementation Details

The `TaskPrefixDataCollator` extends `DataCollatorForSeq2Seq` and overrides the `__call__` method to:

1. Convert input features to a pandas DataFrame for easier manipulation [model_utils.py:28]()
2. Filter columns to create prediction features, excluding explanation-specific columns [model_utils.py:29]() 
3. Filter and rename columns for explanation features [model_utils.py:30-31]()
4. Apply the parent class collation to both feature sets [model_utils.py:33-34]()
5. Return a dictionary with `pred` and `expl` keys [model_utils.py:36-39]()

Sources: [model_utils.py:26-39]()

## TaskPrefixTrainer

The `TaskPrefixTrainer` manages the multi-task training process, combining losses from both prediction and explanation tasks.

### Multi-Task Training Architecture

```mermaid
flowchart TB
    subgraph Initialization["TaskPrefixTrainer.__init__"]
        A["alpha: float"]
        B["output_rationale: bool"]
        C["**kwargs → Seq2SeqTrainer"]
    end
    
    subgraph ComputeLoss["compute_loss Method"]
        D["model(**inputs['pred'])"]
        E["model(**inputs['expl'])"] 
        F["loss = α × pred_loss + (1-α) × expl_loss"]
    end
    
    subgraph PredictionStep["prediction_step Method"]
        G["pred_outputs = super().prediction_step(inputs['pred'])"]
        H["expl_outputs = super().prediction_step(inputs['expl'])"]
        I["combined_loss = α × pred_loss + (1-α) × expl_loss"]
    end
    
    Initialization --> ComputeLoss
    Initialization --> PredictionStep
    ComputeLoss --> F
    PredictionStep --> I
```

The trainer balances learning between answer prediction and rationale generation using the configurable `alpha` parameter.

Sources: [model_utils.py:42-78]()

### Loss Computation Strategy

The `compute_loss` method implements weighted loss combination:

```mermaid
graph LR
    subgraph Inputs["Model Inputs"]
        A["inputs['pred']"]
        B["inputs['expl']"]
    end
    
    subgraph ModelForward["Forward Pass"]
        C["model(pred_inputs)"]
        D["model(expl_inputs)"]
    end
    
    subgraph LossWeighting["Loss Combination"]
        E["pred_outputs.loss"]
        F["expl_outputs.loss"]
        G["α × pred_loss"]
        H["(1-α) × expl_loss"]
        I["final_loss = G + H"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
    E --> G
    F --> H
    G --> I
    H --> I
```

The `alpha` parameter controls the relative importance of prediction accuracy versus rationale quality during training [model_utils.py:53]().

Sources: [model_utils.py:49-55]()

### Prediction Step Handling

During evaluation, the `prediction_step` method manages both tasks:

- Generates predictions for both tasks when `output_rationale` is enabled [model_utils.py:67-68]()
- Uses placeholder outputs for explanation task when rationales are disabled [model_utils.py:69-70]()
- Combines losses using the same alpha weighting scheme [model_utils.py:72]()
- Returns combined loss and separate outputs for both tasks [model_utils.py:74-78]()

Sources: [model_utils.py:58-78]()

## Multi-Task Training Flow

The complete multi-task training process integrates the data collator and trainer components:

```mermaid
sequenceDiagram
    participant Data as "Training Data"
    participant Collator as "TaskPrefixDataCollator"
    participant Trainer as "TaskPrefixTrainer"
    participant Model as "T5 Model"
    
    Data->>Collator: Raw features batch
    Collator->>Collator: Split into pred/expl features
    Collator->>Trainer: {"pred": pred_features, "expl": expl_features}
    
    Trainer->>Model: Forward pass with pred_features
    Model->>Trainer: pred_outputs (loss, logits)
    
    Trainer->>Model: Forward pass with expl_features  
    Model->>Trainer: expl_outputs (loss, logits)
    
    Trainer->>Trainer: Combine losses with alpha weighting
    Trainer->>Trainer: Backpropagate combined loss
```

This flow enables the model to learn both answer prediction and rationale generation simultaneously, with the alpha parameter controlling the balance between these objectives.

Sources: [model_utils.py:26-78]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_utils.py](train_utils.py)

</details>



This document covers the training orchestration system, model initialization, configuration management, and the core training pipeline. The training infrastructure handles the setup and execution of both standard and multi-task training modes, managing model checkpoints, logging, and training arguments.

For information about the specific multi-task components used during training, see [Multi-Task Model Components](#4.2). For details about the evaluation metrics computed during training, see [Evaluation Framework](#4.4).

## Purpose and Architecture

The training infrastructure is centered around the `train_and_evaluate` function in `train_utils.py`, which orchestrates the entire training process. This system provides a unified interface for different training modes while handling configuration management, model initialization, and training argument setup.

### Training Infrastructure Flow

```mermaid
flowchart TD
    A["train_and_evaluate()"] --> B["set_seed()"]
    B --> C["T5ForConditionalGeneration.from_pretrained()"]
    C --> D{"args.parallelize?"}
    D -->|Yes| E["model.parallelize()"]
    D -->|No| F["get_config_dir()"]
    E --> F
    F --> G["Setup output_dir and logging_dir"]
    G --> H["Seq2SeqTrainingArguments()"]
    H --> I{"args.model_type?"}
    I -->|"task_prefix"| J["TaskPrefixDataCollator"]
    I -->|"standard"| K["DataCollatorForSeq2Seq"]
    J --> L["TaskPrefixTrainer"]
    K --> M["Seq2SeqTrainer"]
    L --> N["trainer.train()"]
    M --> N
```

Sources: [train_utils.py:32-109]()

## Configuration Management

The system uses a hierarchical configuration directory structure to organize training runs and model checkpoints. The `get_config_dir` function generates standardized paths based on training parameters.

### Configuration Directory Structure

```mermaid
flowchart TD
    A["get_config_dir()"] --> B["dataset"]
    B --> C["model_name"]
    C --> D["model_type"]
    D --> E["llm"]
    E --> F["subsample"]
    F --> G["label_type"]
    G --> H["alpha"]
    H --> I["max_input_length"]
    I --> J["batch_size_total"]
    J --> K["optimizer_name"]
    K --> L["learning_rate"]
    
    M["config_dir"] --> N["ckpts/{config_dir}/{run}"]
    M --> O["logs/{config_dir}/{run}"]
```

The configuration path format follows this pattern:
`{dataset}/{model_name}/{model_type}/{llm}/{subsample}/{label_type}/{alpha}/{max_input_length}/{grad_steps*batch_size}/{optimizer_name}/{lr}`

Sources: [train_utils.py:28-29]()

## Model Initialization

The training infrastructure initializes T5 models using the HuggingFace Transformers library with optional model parallelization for large models.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Base Model | `T5ForConditionalGeneration.from_pretrained()` | Load pre-trained T5 model |
| Parallelization | `model.parallelize()` | Enable multi-GPU training |
| Seed Setting | `set_seed(run)` | Ensure reproducible training |

The model initialization process handles both single-GPU and multi-GPU configurations:

```mermaid
flowchart LR
    A["Model Loading"] --> B["T5ForConditionalGeneration"]
    B --> C{"Parallelization Enabled?"}
    C -->|Yes| D["model.parallelize()"]
    C -->|No| E["Single GPU Setup"]
    D --> F["Multi-GPU Training"]
    E --> G["Standard Training"]
```

Sources: [train_utils.py:35-38]()

## Training Arguments Configuration

The system configures training parameters through `Seq2SeqTrainingArguments`, providing comprehensive control over the training process.

### Core Training Parameters

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `output_dir` | Generated from config | Model checkpoint directory |
| `logging_dir` | Generated from config | Training log directory |
| `max_steps` | `args.max_steps` | Total training steps |
| `learning_rate` | `args.lr` | Optimizer learning rate |
| `per_device_train_batch_size` | `args.batch_size` | Batch size per device |
| `gradient_accumulation_steps` | `args.grad_steps` | Gradient accumulation |
| `eval_steps` | `args.eval_steps` | Evaluation frequency |

### Evaluation and Logging Configuration

```mermaid
flowchart TD
    A["Training Args Setup"] --> B{"args.no_log?"}
    B -->|Yes| C["logging_strategy = 'no'"]
    B -->|No| D["logging_strategy = 'steps'"]
    C --> E["logging_dir = None"]
    D --> F["logging_dir = logs/{config}/{run}"]
    E --> G["evaluation_strategy = 'steps'"]
    F --> G
    G --> H["eval_steps = args.eval_steps"]
```

The system automatically clears existing checkpoint directories to ensure clean training runs:

Sources: [train_utils.py:44-76]()

## Data Collator Selection

The training infrastructure selects appropriate data collators based on the model type, enabling different training paradigms.

### Collator Selection Logic

```mermaid
flowchart TD
    A["Data Collator Selection"] --> B{"args.model_type"}
    B -->|"task_prefix"| C["TaskPrefixDataCollator"]
    B -->|"standard"| D["DataCollatorForSeq2Seq"]
    B -->|Other| E["ValueError"]
    
    C --> F["Multi-task Training Support"]
    D --> G["Standard Seq2Seq Training"]
```

| Model Type | Data Collator | Features |
|------------|---------------|----------|
| `task_prefix` | `TaskPrefixDataCollator` | Handles task prefix formatting for multi-task learning |
| `standard` | `DataCollatorForSeq2Seq` | Standard sequence-to-sequence data collation |

Sources: [train_utils.py:78-83]()

## Trainer Initialization and Execution

The system creates trainer instances based on the model type, with different trainers supporting different capabilities.

### Trainer Selection and Configuration

```mermaid
flowchart TD
    A["Trainer Setup"] --> B["trainer_kwargs Assembly"]
    B --> C["Base Arguments"]
    C --> D["alpha, output_rationale"]
    D --> E["model, args, datasets"]
    E --> F["data_collator, tokenizer"]
    F --> G["compute_metrics"]
    G --> H{"args.model_type"}
    H -->|"task_prefix"| I["TaskPrefixTrainer"]
    H -->|"standard"| J["Remove alpha, output_rationale"]
    J --> K["Seq2SeqTrainer"]
    I --> L["trainer.train()"]
    K --> L
```

### Trainer Arguments Structure

| Argument | Type | Purpose |
|----------|------|---------|
| `alpha` | float | Multi-task loss weighting (task_prefix only) |
| `output_rationale` | bool | Enable rationale generation (task_prefix only) |
| `model` | T5ForConditionalGeneration | Training model |
| `train_dataset` | Dataset | Training data |
| `eval_dataset` | Dict[str, Dataset] | Evaluation datasets |
| `data_collator` | DataCollator | Batch preparation |
| `compute_metrics` | Callable | Evaluation metrics |

The system handles trainer-specific arguments by conditionally removing parameters that are not supported by standard trainers:

Sources: [train_utils.py:86-109]()

## Directory and Checkpoint Management

The training infrastructure manages output directories and training logs with automatic cleanup functionality.

### Directory Structure Management

```mermaid
flowchart TD
    A["Directory Setup"] --> B["config_dir = get_config_dir(args)"]
    B --> C["output_dir = ckpts/{config_dir}/{run}"]
    C --> D["logging_dir = logs/{config_dir}/{run}"]
    D --> E{"Directory Exists?"}
    E -->|Yes| F["shutil.rmtree(output_dir)"]
    E -->|No| G["Create New Directory"]
    F --> G
    G --> H["Training Begins"]
```

The system ensures clean training runs by automatically removing existing checkpoint directories and creating fresh ones for each training session.

Sources: [train_utils.py:40-53]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metrics.py](metrics.py)

</details>



## Purpose and Scope

The evaluation framework provides metrics computation for the Distilling Step-by-Step system, supporting both standard single-task and multi-task training scenarios. This module handles accuracy calculations for text-based classification tasks and mathematical equation evaluation tasks. The framework integrates with HuggingFace's Trainer infrastructure while supporting the system's novel multi-task architecture that generates both predictions and rationales.

For information about the multi-task model components that generate the predictions being evaluated, see [Multi-Task Model Components](#4.2). For details on the training infrastructure that uses these metrics, see [Training Infrastructure](#4.3).

## Evaluation Architecture Overview

The evaluation framework supports two primary dimensions of variation: task type (text vs equation) and output type (main predictions vs auxiliary rationales).

```mermaid
graph TB
    subgraph "Input Sources"
        A["Model Predictions"]
        B["Ground Truth Labels"]
        C["Tokenizer"]
    end
    
    subgraph "Task Type Detection"
        D["Text Tasks"]
        E["Equation Tasks"]
    end
    
    subgraph "Output Type Detection"
        F["Main Predictions"]
        G["Auxiliary Predictions<br/>(Rationales)"]
    end
    
    subgraph "Metric Computation Functions"
        H["compute_metrics_text"]
        I["compute_metrics_text_aux"]
        J["compute_metrics_equation"]
        K["compute_metrics_equation_aux"]
    end
    
    subgraph "Core Evaluation Logic"
        L["compute_text_acc"]
        M["compute_equation_acc"]
        N["eval_equation"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    
    D --> H
    D --> I
    E --> J
    E --> K
    
    F --> H
    F --> J
    G --> I
    G --> K
    
    H --> L
    I --> L
    J --> M
    J --> N
    K --> M
    K --> N
    
    C --> H
    C --> I
    C --> J
    C --> K
    
    B --> L
    B --> M
```

Sources: [metrics.py:1-113]()

## Task-Specific Evaluation Methods

The framework provides specialized evaluation approaches for different task types, with distinct handling for text classification and mathematical reasoning tasks.

### Text Accuracy Evaluation

Text evaluation compares decoded predictions with ground truth labels using exact string matching:

```mermaid
graph LR
    subgraph "Text Evaluation Pipeline"
        A["Token Predictions"]
        B["batch_decode"]
        C["Decoded Predictions"]
        D["Ground Truth Tokens"]
        E["batch_decode"]
        F["Decoded Labels"]
        G["String Comparison"]
        H["Accuracy Score"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    C --> G
    F --> G
    G --> H
```

The `compute_text_acc` function performs direct string comparison, while the HuggingFace-compatible versions handle tokenization and decoding automatically [metrics.py:19-21]().

### Equation Accuracy Evaluation

Mathematical tasks require evaluation of equation expressions rather than string matching:

```mermaid
graph LR
    subgraph "Equation Evaluation Pipeline"
        A["Equation Predictions"]
        B["eval_equation"]
        C["Evaluated Results"]
        D["Ground Truth Equations"]
        E["eval_equation"]
        F["Expected Results"]
        G["Numerical Comparison"]
        H["Accuracy Score"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    C --> G
    F --> G
    G --> H
```

The `eval_equation` function safely evaluates mathematical expressions using Python's `eval()` with exception handling, returning `np.nan` for invalid expressions [metrics.py:30-36]().

Sources: [metrics.py:19-36]()

## Multi-Task Evaluation Handling

The framework distinguishes between main task predictions and auxiliary outputs (rationales) through specialized metric functions.

| Function | Task Type | Output Type | Prediction Access |
|----------|-----------|-------------|-------------------|
| `compute_metrics_text` | Text | Main | `predictions[0]` |
| `compute_metrics_text_aux` | Text | Auxiliary | `predictions` |
| `compute_metrics_equation` | Equation | Main | `predictions[0]` |
| `compute_metrics_equation_aux` | Equation | Auxiliary | `predictions` |

The key difference lies in how predictions are accessed from the model output. Main task evaluation uses `predictions[0]` while auxiliary evaluation uses `predictions` directly [metrics.py:42, 57, 73, 96]().

### Label Processing

All metric functions handle the HuggingFace convention of using `-100` as ignore tokens:

```mermaid
graph TB
    A["Raw Labels"] --> B["Filter -100 tokens"]
    B --> C["Replace with pad_token_id"]
    C --> D["batch_decode"]
    D --> E["Decoded Labels"]
```

This preprocessing ensures that only meaningful tokens contribute to the evaluation [metrics.py:44, 59, 75, 98]().

Sources: [metrics.py:39-113]()

## Integration with Training Infrastructure

The evaluation framework provides factory functions that return HuggingFace Trainer-compatible metric computation functions:

```mermaid
graph TB
    subgraph "Metric Factory Functions"
        A["compute_metrics_text(tokenizer)"]
        B["compute_metrics_text_aux(tokenizer)"]
        C["compute_metrics_equation(tokenizer)"]
        D["compute_metrics_equation_aux(tokenizer)"]
    end
    
    subgraph "Returned Functions"
        E["compute_metrics(eval_pred)"]
        F["compute_metrics(eval_pred)"]
        G["compute_metrics(eval_pred)"]
        H["compute_metrics(eval_pred)"]
    end
    
    subgraph "HuggingFace Trainer"
        I["Training Loop"]
        J["Evaluation Step"]
        K["Metric Computation"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> K
    F --> K
    G --> K
    H --> K
    
    I --> J
    J --> K
```

Each factory function captures the tokenizer in a closure and returns a function with the signature expected by HuggingFace Trainer's `compute_metrics` parameter.

### Return Format

All metric functions return a dictionary with the standard format:
```python
{'accuracy': accuracy_score}
```

This ensures compatibility with HuggingFace's logging and evaluation infrastructure.

Sources: [metrics.py:39-51, 54-66, 70-90, 93-113]()

## Error Handling and Robustness

The framework includes robust error handling for mathematical equation evaluation:

- The `eval_equation` function uses a try-except block to catch evaluation errors
- Invalid equations return `np.nan` to prevent crashes during batch evaluation
- The comparison logic handles `np.nan` values appropriately in accuracy calculations

This design ensures that evaluation can proceed even when models generate malformed mathematical expressions [metrics.py:30-36]().

Sources: [metrics.py:30-36]()

---

# Page: Main Execution Pipeline

# Main Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run.py](run.py)

</details>



This document describes the main execution pipeline implemented in [run.py:1-229](), which serves as the primary orchestration script for the Distilling Step-by-Step system. The pipeline coordinates dataset loading, LLM integration, tokenization, and training execution based on command-line configuration.

For information about the underlying training infrastructure, see [Training Infrastructure](#4.3). For details about data processing components, see [Data Processing Pipeline](#4.1). For multi-task model components, see [Multi-Task Model Components](#4.2).

## Execution Flow Overview

The main execution pipeline follows a sequential flow that transforms command-line arguments into a fully configured training run. The process is orchestrated by the `run` function in [run.py:26-201]().

### High-Level Pipeline Flow

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["run() function"]
    B --> C["Dataset Selection & Loading"]
    C --> D["LLM Integration Decision"]
    D --> E["Dataset Augmentation"]
    E --> F["Label Type Configuration"]
    F --> G["Tokenization Strategy"]
    G --> H["Metrics Configuration"]
    H --> I["train_and_evaluate()"]
    
    subgraph "Dataset Loaders"
        C --> C1["CQADatasetLoader"]
        C --> C2["SVAMPDatasetLoader"] 
        C --> C3["ESNLIDatasetLoader"]
        C --> C4["ANLI1DatasetLoader"]
        C --> C5["ASDivDatasetLoader"]
    end
    
    subgraph "LLM Integration"
        D --> D1["load_llm_preds()"]
        D --> D2["load_gpt_preds()"]
        D --> D3["No LLM (None)"]
    end
    
    subgraph "Tokenization Modes"
        G --> G1["task_prefix tokenization"]
        G --> G2["standard tokenization"]
    end
```

Sources: [run.py:26-201]()

## Dataset Loading and Selection

The pipeline supports multiple datasets through specialized loader classes. Dataset selection is controlled by the `--dataset` argument and dispatched through a conditional block in [run.py:28-41]().

### Dataset Loader Dispatch

| Dataset Argument | Loader Class | Special Handling |
|------------------|--------------|------------------|
| `cqa` | `CQADatasetLoader` | Standard loading |
| `svamp` | `SVAMPDatasetLoader` | Standard loading |
| `esnli` | `ESNLIDatasetLoader` | Standard loading |
| `anli1` | `ANLI1DatasetLoader` | Standard loading |
| `asdiv` | Combined loaders | Concatenates SVAMP and ASDiv training data |

The ASDiv dataset requires special handling where both `SVAMPDatasetLoader` and `ASDivDatasetLoader` are instantiated, and their training sets are concatenated using `concatenate_datasets` [run.py:43-49]().

```mermaid
flowchart LR
    A["args.dataset"] --> B{{"Dataset Type Check"}}
    B -->|"cqa"| C["CQADatasetLoader()"]
    B -->|"svamp"| D["SVAMPDatasetLoader()"]
    B -->|"esnli"| E["ESNLIDatasetLoader()"]
    B -->|"anli1"| F["ANLI1DatasetLoader()"]
    B -->|"asdiv"| G["Combined Loading"]
    
    G --> H["SVAMPDatasetLoader()"]
    G --> I["ASDivDatasetLoader()"]
    H --> J["concatenate_datasets()"]
    I --> J
    
    C --> K["datasets.load_from_json()"]
    D --> K
    E --> K
    F --> K
    J --> L["Combined DatasetDict"]
```

Sources: [run.py:28-51]()

## LLM Integration Pipeline

The system supports augmenting datasets with predictions from large language models (PaLM or GPT). The LLM integration is controlled by the `--llm` argument and processed in [run.py:53-77]().

### LLM Prediction Loading

```mermaid
flowchart TD
    A["args.llm"] --> B{{"LLM Type Check"}}
    B -->|"None"| C["No LLM Processing"]
    B -->|"palm"| D["load_llm_preds()"]
    B -->|"gpt"| E["load_gpt_preds()"]
    
    D --> F["train_llm_rationales"]
    D --> G["train_llm_labels"]
    D --> H["test_llm_rationales"]
    D --> I["test_llm_labels"]
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    F --> J["datasets.add_column()"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Augmented DatasetDict"]
```

For the ASDiv dataset, LLM predictions from both SVAMP and ASDiv datasets are concatenated to match the combined training set structure [run.py:56-66]().

The loaded LLM predictions are added as new columns to the dataset:
- `llm_label`: LLM-generated predictions
- `llm_rationale`: LLM-generated explanations

Sources: [run.py:53-77]()

## Dataset Splitting and Validation

The pipeline handles dataset splitting for validation sets based on whether the dataset loader provides a built-in validation split [run.py:82-101]().

### Validation Set Logic

```mermaid
flowchart TD
    A["dataset_loader.has_valid"] --> B{{"Has Built-in Valid Set?"}}
    B -->|"True"| C["Use Existing Valid Set"]
    B -->|"False"| D["Create Valid Split"]
    
    C --> E["Load LLM predictions for valid"]
    D --> F["train_test_split(test_size=0.1)"]
    
    E --> G["Add llm_label and llm_rationale columns"]
    F --> H["Create new DatasetDict with train/valid/test"]
    
    G --> I["Final DatasetDict"]
    H --> I
```

Sources: [run.py:82-101]()

## Label Type Configuration

The system supports training with either ground truth labels or LLM-generated labels, controlled by the `--label_type` argument [run.py:103-125]().

### Label Type Processing

| Label Type | Source | Processing |
|------------|--------|------------|
| `gt` | Ground truth | No modification to labels |
| `llm` | LLM predictions | Replace `label` column with `llm_label` |

When using LLM labels, the system computes and reports accuracy metrics comparing LLM predictions to ground truth using either `compute_text_acc` or `compute_equation_acc` depending on the dataset type [run.py:106-114]().

Sources: [run.py:103-125]()

## Tokenization Strategies

The pipeline implements different tokenization strategies based on the `--model_type` argument. The tokenization occurs after dataset preparation and uses the `AutoTokenizer` from the specified pre-trained model [run.py:129-184]().

### Task Prefix Tokenization

For `task_prefix` models with LLM integration, the system creates dual input encodings [run.py:138-152]():

```mermaid
flowchart LR
    A["Input Text"] --> B["predict: + text"]
    A --> C["explain: + text"]
    
    B --> D["tokenizer() -> input_ids"]
    C --> E["tokenizer() -> expl_input_ids"]
    
    D --> F["model_inputs"]
    E --> F
    
    G["Label Text"] --> H["tokenizer.as_target_tokenizer()"]
    I["Rationale Text"] --> H
    
    H --> J["labels"]
    H --> K["aux_labels"]
    
    J --> F
    K --> F
```

### Standard Tokenization

For `standard` models, only single input tokenization is performed [run.py:154-167]():

```python
def tokenize_function(examples):
    model_inputs = tokenizer(
        examples['input'],
        max_length=args.max_input_length,
        truncation=True
    )
    # Only labels, no auxiliary rationale labels
```

### NLI Dataset Preprocessing

Natural Language Inference datasets receive special preprocessing where premise and hypothesis are joined with the tokenizer's EOS token [run.py:131-135]().

Sources: [run.py:129-184]()

## Metrics Configuration

The pipeline selects appropriate evaluation metrics based on dataset type and model configuration [run.py:187-198]():

### Metrics Selection Logic

```mermaid
flowchart TD
    A["args.model_type"] --> B{{"Model Type"}}
    B -->|"standard"| C["Standard Metrics"]
    B -->|"task_prefix"| D["Multi-task Metrics"]
    
    C --> E{{"Dataset Type"}}
    D --> F{{"Dataset Type"}}
    
    E -->|"svamp/asdiv"| G["compute_metrics_equation_aux()"]
    E -->|"other"| H["compute_metrics_text_aux()"]
    
    F -->|"svamp/asdiv"| I["compute_metrics_equation()"]
    F -->|"other"| J["compute_metrics_text()"]
```

The metrics functions are imported from the `metrics` module and configured with the tokenizer for proper text decoding during evaluation.

Sources: [run.py:187-198]()

## Command Line Interface

The pipeline accepts extensive command-line configuration through `argparse` [run.py:204-226]():

### Key Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--dataset` | str | Required | Dataset selection |
| `--model_type` | str | `task_prefix` | Training mode |
| `--llm` | str | `palm` | LLM integration |
| `--label_type` | str | `gt` | Label source |
| `--alpha` | float | `0.5` | Multi-task loss weighting |
| `--from_pretrained` | str | `google/t5-v1_1-base` | Base model |
| `--max_steps` | int | `10000` | Training duration |
| `--batch_size` | int | `64` | Batch size |
| `--lr` | float | `5e-5` | Learning rate |

### Training Execution

The pipeline concludes by calling `train_and_evaluate(args, args.run, tokenizer, tokenized_datasets, compute_metrics)` [run.py:200](), which delegates to the training infrastructure documented in [Training Infrastructure](#4.3).

Sources: [run.py:204-229]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.py](run.py)

</details>



This document provides comprehensive documentation for running experiments with the Distilling Step-by-Step system. It covers all command-line arguments, configuration options, and practical examples for executing different training modes.

For information about the underlying methodology and training approaches, see [Core Methodology](#3). For technical details about system components, see [System Architecture](#4). For specific training mode implementations, see [Standard Finetuning](#5.1), [Standard Distillation](#5.2), and [Step-by-Step Distillation](#5.3).

## Command-Line Interface Overview

The system is executed through the main script `run.py`, which accepts numerous configuration parameters to control training behavior, dataset selection, model architecture, and evaluation settings.

**Argument Flow Through System Components**

```mermaid
flowchart TD
    CLI["run.py CLI Arguments"] --> PARSE["argparse.ArgumentParser"]
    PARSE --> DATASET_SEL["Dataset Selection Logic"]
    PARSE --> LLM_CONFIG["LLM Integration Config"]
    PARSE --> MODEL_CONFIG["Model Type Configuration"]
    PARSE --> TRAIN_CONFIG["Training Parameters"]
    
    DATASET_SEL --> LOADER_CQA["CQADatasetLoader"]
    DATASET_SEL --> LOADER_SVAMP["SVAMPDatasetLoader"]
    DATASET_SEL --> LOADER_ESNLI["ESNLIDatasetLoader"]
    DATASET_SEL --> LOADER_ANLI["ANLI1DatasetLoader"]
    DATASET_SEL --> LOADER_ASDIV["ASDivDatasetLoader"]
    
    LLM_CONFIG --> LLM_PALM["PaLM Predictions"]
    LLM_CONFIG --> LLM_GPT["GPT Predictions"]
    LLM_CONFIG --> LLM_NONE["No LLM Augmentation"]
    
    MODEL_CONFIG --> STANDARD["Standard Model"]
    MODEL_CONFIG --> TASK_PREFIX["TaskPrefixTrainer"]
    
    TRAIN_CONFIG --> TOKENIZE["tokenize_function"]
    TRAIN_CONFIG --> EVALUATE["train_and_evaluate"]
```

Sources: [run.py:204-227](), [run.py:26-42]()

## Core Configuration Parameters

### Model Selection

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--from_pretrained` | `google/t5-v1_1-small`, `google/t5-v1_1-base`, `google/t5-v1_1-large`, `google/t5-v1_1-xxl` | Base T5 model variant to use |
| `--model_type` | `standard`, `task_prefix` | Training architecture mode |

### Dataset Configuration

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--dataset` | `esnli`, `anli1`, `cqa`, `svamp`, `asdiv` | Target dataset for training |
| `--subsample` | Float (0.0-1.0) | Fraction of training data to use |

### Label and LLM Settings

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--label_type` | `gt`, `llm` | Use ground truth or LLM-generated labels |
| `--llm` | `palm`, `gpt`, `None` | LLM source for predictions and rationales |
| `--alpha` | Float (0.0-1.0) | Multi-task loss weighting factor |

### Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--batch_size` | 64 | Training batch size |
| `--max_steps` | 10000 | Maximum training steps |
| `--eval_steps` | 250 | Evaluation frequency |
| `--lr` | 5e-5 | Learning rate |
| `--grad_steps` | 1 | Gradient accumulation steps |
| `--max_input_length` | 1024 | Maximum input sequence length |

Sources: [run.py:204-227](), [README.md:19-37]()

## Training Mode Configuration

**Training Mode Decision Tree**

```mermaid
flowchart TD
    START["Training Configuration"] --> MODEL_TYPE{"--model_type"}
    
    MODEL_TYPE --> |"standard"| STANDARD_MODE["Standard Training Mode"]
    MODEL_TYPE --> |"task_prefix"| TASK_PREFIX_MODE["Multi-task Training Mode"]
    
    STANDARD_MODE --> LABEL_TYPE_STD{"--label_type"}
    LABEL_TYPE_STD --> |"gt"| FINETUNING["Standard Finetuning"]
    LABEL_TYPE_STD --> |"llm"| DISTILLATION["Standard Distillation"]
    
    TASK_PREFIX_MODE --> LABEL_TYPE_TASK{"--label_type"}
    LABEL_TYPE_TASK --> |"gt"| STEP_BY_STEP_GT["Step-by-Step with GT Labels"]
    LABEL_TYPE_TASK --> |"llm"| STEP_BY_STEP_LLM["Step-by-Step with LLM Labels"]
    
    FINETUNING --> TOKENIZE_STD["tokenize_function (standard)"]
    DISTILLATION --> TOKENIZE_STD
    STEP_BY_STEP_GT --> TOKENIZE_TASK["tokenize_function (task_prefix)"]
    STEP_BY_STEP_LLM --> TOKENIZE_TASK
    
    TOKENIZE_STD --> METRICS_STD["compute_metrics_text_aux / compute_metrics_equation_aux"]
    TOKENIZE_TASK --> METRICS_TASK["compute_metrics_text / compute_metrics_equation"]
```

Sources: [run.py:138-171](), [run.py:187-198]()

## LLM Integration Pipeline

The system supports augmenting training data with predictions and rationales from large language models.

**LLM Data Integration Flow**

```mermaid
flowchart LR
    ARGS["CLI Args"] --> LLM_CHECK{"--llm specified?"}
    
    LLM_CHECK --> |"No"| NO_LLM["No LLM Integration"]
    LLM_CHECK --> |"Yes"| LLM_TYPE{"LLM Type"}
    
    LLM_TYPE --> |"palm"| PALM_LOAD["load_llm_preds()"]
    LLM_TYPE --> |"gpt"| GPT_LOAD["load_gpt_preds()"]
    
    PALM_LOAD --> RATIONALES["train_llm_rationales"]
    PALM_LOAD --> LABELS["train_llm_labels"]
    GPT_LOAD --> RATIONALES
    GPT_LOAD --> LABELS
    
    RATIONALES --> ADD_COLS["datasets.add_column()"]
    LABELS --> ADD_COLS
    
    ADD_COLS --> LABEL_TYPE_CHECK{"--label_type"}
    LABEL_TYPE_CHECK --> |"llm"| REPLACE_LABELS["Replace GT labels with LLM labels"]
    LABEL_TYPE_CHECK --> |"gt"| KEEP_LABELS["Keep GT labels, use LLM rationales"]
    
    REPLACE_LABELS --> RENAME_RATIONALE["Rename llm_rationale to rationale"]
    KEEP_LABELS --> RENAME_RATIONALE
```

Sources: [run.py:53-126]()

## Dataset-Specific Tokenization

The system handles different input formats depending on the dataset type and training mode.

**Tokenization Strategy Selection**

```mermaid
flowchart TD
    DATASET_TYPE{"Dataset Type"} --> NLI_CHECK{"Contains 'nli'?"}
    
    NLI_CHECK --> |"Yes"| NLI_PROCESS["Join premise and hypothesis with EOS token"]
    NLI_CHECK --> |"No"| DIRECT_INPUT["Use input field directly"]
    
    NLI_PROCESS --> MODEL_TYPE_CHECK{"--model_type"}
    DIRECT_INPUT --> MODEL_TYPE_CHECK
    
    MODEL_TYPE_CHECK --> |"task_prefix"| DUAL_TOKENIZE["Dual tokenization"]
    MODEL_TYPE_CHECK --> |"standard"| SINGLE_TOKENIZE["Single tokenization"]
    
    DUAL_TOKENIZE --> PREDICT_PREFIX["'predict: ' + input"]
    DUAL_TOKENIZE --> EXPLAIN_PREFIX["'explain: ' + input"]
    
    SINGLE_TOKENIZE --> STANDARD_INPUT["input only"]
    
    PREDICT_PREFIX --> TASK_LABELS["labels + aux_labels"]
    EXPLAIN_PREFIX --> TASK_LABELS
    STANDARD_INPUT --> STD_LABELS["labels only"]
```

Sources: [run.py:131-171]()

## Evaluation Metrics Configuration

The system automatically selects appropriate evaluation metrics based on dataset characteristics.

| Dataset Type | Metric Function | Description |
|--------------|-----------------|-------------|
| Text-based (`esnli`, `anli1`, `cqa`) | `compute_metrics_text` / `compute_metrics_text_aux` | Text accuracy comparison |
| Math-based (`svamp`, `asdiv`) | `compute_metrics_equation` / `compute_metrics_equation_aux` | Equation solving accuracy |

**Metric Selection Logic**

```mermaid
flowchart TD
    DATASET["args.dataset"] --> MATH_CHECK{"Dataset in ['svamp', 'asdiv']?"}
    MODEL_TYPE["args.model_type"] --> TYPE_CHECK{"model_type == 'standard'?"}
    
    MATH_CHECK --> |"Yes"| EQUATION_METRICS["Equation-based metrics"]
    MATH_CHECK --> |"No"| TEXT_METRICS["Text-based metrics"]
    
    EQUATION_METRICS --> TYPE_CHECK
    TEXT_METRICS --> TYPE_CHECK
    
    TYPE_CHECK --> |"Yes"| AUX_METRICS["_aux metrics (single task)"]
    TYPE_CHECK --> |"No"| MULTI_METRICS["Multi-task metrics"]
    
    AUX_METRICS --> COMPUTE_TEXT_AUX["compute_metrics_text_aux"]
    AUX_METRICS --> COMPUTE_EQ_AUX["compute_metrics_equation_aux"]
    
    MULTI_METRICS --> COMPUTE_TEXT["compute_metrics_text"]
    MULTI_METRICS --> COMPUTE_EQ["compute_metrics_equation"]
```

Sources: [run.py:187-198]()

## Advanced Configuration Options

### Performance and Hardware

| Parameter | Description |
|-----------|-------------|
| `--parallelize` | Enable model parallelism for large models |
| `--bf16` | Use bfloat16 precision for training |
| `--local_rank` | For distributed training setup |

### Output and Logging

| Parameter | Description |
|-----------|-------------|
| `--no_log` | Disable logging output |
| `--output_rationale` | Generate and output rationales during evaluation |
| `--gen_max_len` | Maximum generation length for outputs |

### Optimization

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--optimizer_name` | `AdamW` | Optimizer type |
| `--run` | 0 | Random seed for reproducibility |

Sources: [run.py:204-227]()

## Multi-Task Loss Configuration

For step-by-step distillation (`--model_type task_prefix`), the system combines prediction and rationale generation losses using the alpha parameter.

**Loss Computation Formula:**
```
total_loss = α × prediction_loss + (1 - α) × rationale_loss
```

**Recommended Alpha Values:**
- `--alpha 0.5`: Balanced weighting (recommended default)
- `--alpha 0.7`: Emphasize prediction accuracy
- `--alpha 0.3`: Emphasize rationale quality

Sources: [README.md:25-26]()

---

# Page: Standard Finetuning

# Standard Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents how to perform standard model finetuning using ground truth labels in the Distilling Step-by-Step system. Standard finetuning refers to conventional single-task training where the model learns to predict target labels directly from input examples without generating intermediate reasoning steps.

For information about training with LLM-generated labels instead of ground truth, see [Standard Distillation](#5.2). For multi-task training that generates both predictions and rationales, see [Step-by-Step Distillation](#5.3).

## Overview

Standard finetuning represents the baseline training approach in this system. Unlike the novel step-by-step distillation methodology, standard finetuning follows conventional supervised learning patterns:

- **Single Task**: Model learns only to predict the final answer
- **Ground Truth Labels**: Training uses human-annotated labels from the dataset
- **No Rationale Generation**: Model does not learn to produce intermediate reasoning steps
- **Direct Supervision**: Standard cross-entropy loss on prediction task

### Standard Finetuning vs Other Approaches

```mermaid
graph TD
    subgraph "Standard Finetuning"
        A1["Input Text"] --> B1["T5 Model"]
        B1 --> C1["Prediction Only"]
        D1["Ground Truth Labels"] --> E1["Single Task Loss"]
        C1 --> E1
    end
    
    subgraph "Standard Distillation" 
        A2["Input Text"] --> B2["T5 Model"]
        B2 --> C2["Prediction Only"]
        D2["LLM Generated Labels"] --> E2["Single Task Loss"]
        C2 --> E2
    end
    
    subgraph "Step-by-Step Distillation"
        A3["Input Text"] --> B3["T5 Model"]
        B3 --> C3["Prediction + Rationale"]
        D3["GT Labels + LLM Rationales"] --> E3["Multi-Task Loss"]
        C3 --> E3
    end
    
    style A1 fill:#f9f9f9
    style A2 fill:#f9f9f9  
    style A3 fill:#f9f9f9
    style E1 fill:#e1f5fe
    style E2 fill:#fff3e0
    style E3 fill:#f3e5f5
```

Sources: [README.md:20-36]()

## Configuration Parameters

Standard finetuning is configured through specific command-line arguments that distinguish it from other training modes:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--model_type` | `standard` | Enables standard single-task training mode |
| `--label_type` | `gt` | Uses ground truth labels from dataset |
| `--from_pretrained` | T5 model path | Base model to finetune (e.g., `google/t5-v1_1-base`) |
| `--dataset` | Dataset name | Target dataset (`esnli`, `anli1`, `cqa`, `svamp`) |
| `--batch_size` | Integer | Training batch size |
| `--max_steps` | Integer | Maximum training steps |

### Key Configuration Distinction

The combination `--model_type standard --label_type gt` specifically enables standard finetuning mode, as opposed to:
- `--model_type standard --label_type llm`: Standard distillation
- `--model_type task_prefix`: Step-by-step approaches

Sources: [README.md:19-36]()

## Implementation Flow

The standard finetuning process follows this execution pipeline:

```mermaid
flowchart TD
    A["run.py"] --> B["Parse Arguments"]
    B --> C{"model_type == 'standard'?"}
    C -->|Yes| D{"label_type == 'gt'?"}
    D -->|Yes| E["Load Ground Truth Dataset"]
    E --> F["Initialize T5 Model"]
    F --> G["Standard Training Mode"]
    G --> H["Single Task Loss Computation"]
    H --> I["Model Training"]
    I --> J["Evaluation"]
    
    C -->|No| K["Other Training Modes"]
    D -->|No| L["Standard Distillation"]
    
    style G fill:#e1f5fe
    style H fill:#e1f5fe
```

Sources: [README.md:33-43]()

## Command-Line Usage

### Basic Standard Finetuning

The minimal command for standard finetuning:

```bash
python run.py \
  --from_pretrained google/t5-v1_1-base \
  --dataset cqa \
  --model_type standard \
  --label_type gt \
  --batch_size 64
```

### Complete Configuration Example

A more comprehensive configuration with additional parameters:

```bash
python run.py \
  --from_pretrained google/t5-v1_1-large \
  --dataset esnli \
  --model_type standard \
  --label_type gt \
  --batch_size 32 \
  --grad_steps 2 \
  --max_input_length 512 \
  --eval_steps 500 \
  --max_steps 10000 \
  --run 42
```

### Supported Model Sizes

Standard finetuning supports all T5 model variants:
- `google/t5-v1_1-small`: Smallest model for quick experiments
- `google/t5-v1_1-base`: Balanced size and performance
- `google/t5-v1_1-large`: Higher capacity model
- `google/t5-v1_1-xxl`: Largest model requiring model parallelism

Sources: [README.md:20](), [README.md:40-43]()

## Training Infrastructure

### Data Processing Pipeline

For standard finetuning, the data processing pipeline handles ground truth labels:

```mermaid
graph LR
    A["datasets.zip"] --> B["Dataset Loaders"]
    B --> C["Ground Truth Processing"]
    C --> D["Standard Tokenization"]
    D --> E["DataCollatorForSeq2Seq"]
    E --> F["T5 Model Training"]
    
    B --> B1["CQADatasetLoader"]
    B --> B2["ESNLIDatasetLoader"] 
    B --> B3["SVAMPDatasetLoader"]
    B --> B4["ANLI1DatasetLoader"]
```

The system uses specialized dataset loaders in `data_utils.py` to handle different dataset formats while maintaining consistent preprocessing for the standard training pipeline.

### Model Architecture

Standard finetuning utilizes the base T5 encoder-decoder architecture without the multi-task modifications:

```mermaid
graph TB
    A["Input Text"] --> B["T5 Encoder"]
    B --> C["T5 Decoder"]
    C --> D["Prediction Head"]
    D --> E["Cross-Entropy Loss"]
    F["Ground Truth Labels"] --> E
    
    style D fill:#e1f5fe
    style E fill:#e1f5fe
```

The model processes inputs through the standard T5 architecture, generating predictions that are compared against ground truth labels using standard cross-entropy loss computation.

Sources: System architecture overview, [README.md:33-34]()

## Evaluation Metrics

Standard finetuning evaluation uses task-specific accuracy metrics implemented in `metrics.py`:

| Dataset Type | Metric | Description |
|--------------|---------|-------------|
| Text Classification | Text Accuracy | Exact match between predicted and ground truth text |
| Mathematical Reasoning | Equation Accuracy | Numerical equivalence checking for mathematical expressions |
| Natural Language Inference | Text Accuracy | Label matching for entailment classification |

The evaluation framework automatically selects appropriate metrics based on the dataset type, ensuring consistent performance measurement across different tasks.

Sources: System architecture overview, evaluation framework description

---

# Page: Standard Distillation

# Standard Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents how to perform standard distillation in the Distilling Step-by-Step system. Standard distillation trains a smaller student model using predictions from a larger teacher language model (LLM) as labels, without generating intermediate reasoning steps. This approach differs from standard finetuning (see [Standard Finetuning](#5.1)) which uses ground truth labels, and from step-by-step distillation (see [Step-by-Step Distillation](#5.3)) which additionally generates rationales through multi-task learning.

Sources: [README.md:52-55]()

## Overview

Standard distillation is a knowledge transfer technique where a smaller model learns to mimic the predictions of a larger, more capable language model. In this system, it uses the `standard` model type with LLM-generated labels instead of ground truth labels. The process involves training a T5 model on datasets augmented with predictions from large language models like PaLM or GPT.

### Training Mode Configuration

Standard distillation is configured using these key parameters:
- `--model_type standard`: Uses standard training approach (single-task)
- `--label_type llm`: Uses LLM-generated predictions as training labels
- No `--alpha` parameter needed (single-task training)

Sources: [README.md:22-24](), [README.md:33-35]()

## Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--model_type` | `standard` | Enables standard training mode without multi-task components |
| `--label_type` | `llm` | Uses LLM predictions instead of ground truth labels |
| `--from_pretrained` | T5 model path | Base model to fine-tune (e.g., `google/t5-v1_1-base`) |
| `--dataset` | Dataset name | Target dataset (`esnli`, `anli1`, `cqa`, `svamp`) |
| `--batch_size` | Integer | Training batch size |
| `--max_steps` | Integer | Maximum training steps |

Sources: [README.md:19-36]()

## Standard Distillation Execution Flow

### High-Level Process Flow

```mermaid
flowchart TD
    A["Command Line Args"] --> B["run.py Controller"]
    B --> C["Dataset Selection"]
    C --> D["LLM Label Loading"]
    D --> E["Standard Model Training"]
    E --> F["Single-Task Evaluation"]
    
    subgraph "Configuration"
        G["--model_type standard"]
        H["--label_type llm"]
        I["--dataset {name}"]
    end
    
    subgraph "Data Processing"
        D --> J["Load LLM Predictions"]
        J --> K["Replace GT Labels"]
        K --> L["Standard Tokenization"]
    end
    
    subgraph "Training Infrastructure"
        E --> M["Seq2SeqTrainer"]
        M --> N["T5 Model"]
        N --> O["Single-Task Loss"]
    end
    
    G --> A
    H --> A
    I --> A
```

**Standard Distillation Process Flow**

Sources: [README.md:52-55]()

## Data Processing Pipeline

### LLM Label Integration

Standard distillation requires loading and integrating LLM-generated predictions into the training process. The system supports predictions from multiple LLM sources.

```mermaid
graph LR
    subgraph "Data Sources"
        A["Original Dataset"]
        B["LLM Predictions"]
        C["PaLM Labels"]
        D["GPT Labels"]
    end
    
    subgraph "Data Loading (data_utils.py)"
        E["Dataset Loaders"]
        F["JSON Processing"]
        G["Label Replacement"]
    end
    
    subgraph "Standard Processing"
        H["Tokenization"]
        I["DataCollatorForSeq2Seq"]
        J["Training Batches"]
    end
    
    subgraph "Model Training"
        K["T5 Encoder-Decoder"]
        L["Prediction Generation"]
    end
    
    A --> E
    B --> F
    C --> F
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**Data Flow for Standard Distillation**

The key difference from standard finetuning is that ground truth labels are replaced with LLM-generated predictions during the data loading phase.

Sources: [README.md:22-24]()

## Model Training Components

### Core Training Infrastructure

Standard distillation uses simplified training components compared to the multi-task step-by-step approach:

```mermaid
graph TB
    subgraph "Input Processing"
        A["Input Text"] --> B["Tokenization"]
        B --> C["Standard Input Format"]
    end
    
    subgraph "Model Architecture"
        C --> D["T5 Encoder"]
        D --> E["T5 Decoder"]
        E --> F["Prediction Output"]
    end
    
    subgraph "Training Components (train_utils.py)"
        G["Seq2SeqTrainer"]
        H["Standard Loss Computation"]
        I["Model Optimization"]
    end
    
    subgraph "Evaluation (metrics.py)"
        F --> J["Text Accuracy"]
        F --> K["Equation Accuracy"]
        J --> L["Standard Metrics"]
        K --> L
    end
    
    F --> G
    G --> H
    H --> I
    I --> D
```

**Standard Distillation Model Components**

Unlike step-by-step distillation, this approach uses single-task training without rationale generation or task prefixes.

Sources: [README.md:33-35]()

## Example Usage

### Basic Standard Distillation Command

```bash
python run.py \
    --from_pretrained google/t5-v1_1-base \
    --dataset cqa \
    --model_type standard \
    --label_type llm \
    --batch_size 64
```

### Common Configurations

| Model Size | Dataset | Batch Size | Example Command |
|------------|---------|------------|-----------------|
| Small | CQA | 64 | `--from_pretrained google/t5-v1_1-small --dataset cqa --batch_size 64` |
| Base | ESNLI | 32 | `--from_pretrained google/t5-v1_1-base --dataset esnli --batch_size 32` |
| Large | SVAMP | 16 | `--from_pretrained google/t5-v1_1-large --dataset svamp --batch_size 16` |

### Training Parameters

```bash
python run.py \
    --from_pretrained google/t5-v1_1-base \
    --dataset cqa \
    --model_type standard \
    --label_type llm \
    --batch_size 64 \
    --grad_steps 1 \
    --max_input_length 512 \
    --eval_steps 500 \
    --max_steps 10000 \
    --run 42
```

Sources: [README.md:52-55](), [README.md:27-32]()

## Key Differences from Other Training Modes

### Comparison with Training Approaches

| Aspect | Standard Finetuning | Standard Distillation | Step-by-Step Distillation |
|--------|-------------------|---------------------|--------------------------|
| Model Type | `standard` | `standard` | `task_prefix` |
| Label Source | Ground truth (`gt`) | LLM predictions (`llm`) | GT or LLM (`gt`/`llm`) |
| Training Tasks | Single-task | Single-task | Multi-task |
| Rationale Generation | No | No | Yes |
| Alpha Parameter | Not used | Not used | Required |

### Training Complexity

```mermaid
graph LR
    A["Standard Finetuning"] --> B["Standard Distillation"]
    B --> C["Step-by-Step Distillation"]
    
    subgraph "Complexity Increase"
        D["GT Labels Only"]
        E["+ LLM Labels"]
        F["+ Rationale Generation"]
        G["+ Multi-task Training"]
    end
    
    A --> D
    B --> E
    C --> F
    C --> G
```

**Training Mode Complexity Progression**

Sources: [README.md:40-61]()

---

# Page: Step-by-Step Distillation

# Step-by-Step Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_utils.py](model_utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide for using the step-by-step distillation approach, the core innovation of the Distilling Step-by-Step system. Step-by-step distillation enables smaller models to outperform larger language models by simultaneously learning to generate both task predictions and intermediate reasoning steps (rationales) during training.

For standard model training approaches, see [Standard Finetuning](#5.1) and [Standard Distillation](#5.2). For detailed technical information about the multi-task model components, see [Multi-Task Model Components](#4.2).

## Overview

Step-by-step distillation differs from standard approaches by implementing a multi-task learning framework where the model learns two complementary objectives:

1. **Prediction Generation**: Learning to produce the correct task output
2. **Rationale Generation**: Learning to produce step-by-step explanations

This approach leverages the reasoning capabilities of large language models (LLMs) like PaLM to provide both labels and rationales, which are then used to train smaller, more efficient models.

**Key Characteristics:**
- Uses `task_prefix` model type instead of `standard`
- Requires LLM-generated rationales via `--llm` parameter
- Employs weighted loss combination via `--alpha` parameter
- Supports both ground truth and LLM-generated labels

Sources: [README.md:46-61](), [model_utils.py:24-79]()

## Command Line Usage

### Basic Step-by-Step Distillation

The fundamental step-by-step distillation command uses the `task_prefix` model type and requires an LLM source for rationales:

```bash
python run.py \
  --from_pretrained google/t5-v1_1-base \
  --dataset cqa \
  --model_type task_prefix \
  --label_type gt \
  --llm palm \
  --alpha 0.5 \
  --batch_size 64
```

### Configuration Options

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--model_type` | Must be `task_prefix` for step-by-step distillation | `task_prefix` |
| `--label_type` | Label source: ground truth or LLM predictions | `gt`, `llm` |
| `--llm` | LLM source for rationales | `palm`, `gpt` |
| `--alpha` | Loss weighting: α × prediction_loss + (1-α) × rationale_loss | `0.5` (recommended) |

### Usage Variants

**With Ground Truth Labels and LLM Rationales:**
```bash
python run.py --from_pretrained google/t5-v1_1-base --dataset cqa --model_type task_prefix --label_type gt --llm palm --alpha 0.5 --batch_size 64
```

**With LLM Labels and LLM Rationales:**
```bash
python run.py --from_pretrained google/t5-v1_1-base --dataset cqa --model_type task_prefix --label_type llm --llm palm --alpha 0.5 --batch_size 64
```

Sources: [README.md:46-61](), [README.md:20-36]()

## Multi-Task Training Mechanics

### Loss Computation

Step-by-step distillation implements a weighted multi-task loss that balances prediction accuracy with rationale generation quality:

```
Loss = α × prediction_loss + (1 - α) × rationale_loss
```

The `alpha` parameter controls this balance:
- `alpha = 1.0`: Focus entirely on prediction accuracy
- `alpha = 0.0`: Focus entirely on rationale generation
- `alpha = 0.5`: Equal weighting (recommended)

### Task Prefix Architecture

#### Step-by-Step Training Flow

```mermaid
flowchart TD
    A["Input Text"] --> B["TaskPrefixDataCollator"]
    B --> C["predict: + input"]
    B --> D["explain: + input"]
    
    C --> E["T5 Model (Prediction)"]
    D --> F["T5 Model (Rationale)"]
    
    E --> G["Prediction Loss"]
    F --> H["Rationale Loss"]
    
    G --> I["TaskPrefixTrainer.compute_loss()"]
    H --> I
    J["alpha parameter"] --> I
    
    I --> K["α × pred_loss + (1-α) × rationale_loss"]
    
    style B fill:#e1f5fe
    style I fill:#f3e5f5
    style K fill:#fff3e0
```

#### Data Processing Pipeline

```mermaid
flowchart LR
    A["Raw Features"] --> B["TaskPrefixDataCollator.__call__()"]
    
    B --> C["pred_features"]
    B --> D["expl_features"]
    
    C --> E["input_ids, attention_mask, labels"]
    D --> F["expl_input_ids, expl_attention_mask, aux_labels"]
    
    E --> G["DataCollatorForSeq2Seq (pred)"]
    F --> H["DataCollatorForSeq2Seq (expl)"]
    
    G --> I["Prediction Batch"]
    H --> J["Rationale Batch"]
    
    I --> K["TaskPrefixTrainer"]
    J --> K
    
    style B fill:#e8f5e8
    style K fill:#fff3e0
```

Sources: [model_utils.py:26-40](), [model_utils.py:49-55]()

## Core Components

### TaskPrefixDataCollator

The `TaskPrefixDataCollator` class extends `DataCollatorForSeq2Seq` to handle dual-task data preparation:

```python
# Located in model_utils.py:26-40
class TaskPrefixDataCollator(DataCollatorForSeq2Seq):
    def __call__(self, features, return_tensors=None):
        # Separates prediction and explanation features
        # Returns {'pred': pred_features, 'expl': expl_features}
```

**Key Functionality:**
- Splits features into prediction and explanation components
- Handles column mapping (`aux_labels` → `labels`, `expl_input_ids` → `input_ids`)
- Prepares separate batches for each task

### TaskPrefixTrainer

The `TaskPrefixTrainer` class extends `Seq2SeqTrainer` to implement multi-task training:

```python
# Located in model_utils.py:42-79
class TaskPrefixTrainer(Seq2SeqTrainer):
    def __init__(self, alpha, output_rationale, **kwargs):
        self.alpha = alpha  # Loss weighting parameter
        self.output_rationale = output_rationale
```

**Key Methods:**
- `compute_loss()`: Implements weighted loss combination
- `prediction_step()`: Handles dual-task prediction during evaluation

Sources: [model_utils.py:26-79]()

## Training Process Flow

### End-to-End Execution

```mermaid
graph TD
    A["run.py --model_type task_prefix"] --> B["Dataset Loading"]
    B --> C["LLM Rationale Integration"]
    C --> D["TaskPrefixDataCollator Setup"]
    D --> E["TaskPrefixTrainer Initialization"]
    
    E --> F["Training Loop"]
    F --> G["Dual Forward Pass"]
    G --> H["Loss Computation"]
    H --> I["Backpropagation"]
    I --> F
    
    F --> J["Evaluation"]
    J --> K["Prediction Generation"]
    J --> L["Rationale Generation"]
    
    subgraph "TaskPrefixTrainer.compute_loss()"
        M["model(**inputs['pred'])"] --> N["pred_outputs.loss"]
        O["model(**inputs['expl'])"] --> P["expl_outputs.loss"]
        N --> Q["alpha * pred_loss"]
        P --> R["(1-alpha) * expl_loss"]
        Q --> S["Combined Loss"]
        R --> S
    end
    
    H --> M
    H --> O
    
    style E fill:#e1f5fe
    style H fill:#f3e5f5
    style S fill:#fff3e0
```

### Configuration Integration

The step-by-step distillation approach integrates with the broader system through specific configuration requirements:

| Component | Standard Training | Step-by-Step Distillation |
|-----------|------------------|---------------------------|
| Model Type | `standard` | `task_prefix` |
| Trainer Class | `Seq2SeqTrainer` | `TaskPrefixTrainer` |
| Data Collator | `DataCollatorForSeq2Seq` | `TaskPrefixDataCollator` |
| Loss Function | Single-task loss | Weighted multi-task loss |
| LLM Requirement | Optional | Required (`--llm`) |
| Alpha Parameter | Not used | Required (`--alpha`) |

Sources: [README.md:33-36](), [model_utils.py:42-79]()

## Best Practices

### Recommended Parameters

- **Alpha Value**: `0.5` provides balanced learning between predictions and rationales
- **Batch Size**: Start with `64` and adjust based on GPU memory
- **Model Size**: `t5-v1_1-base` offers good performance/efficiency trade-off

### Common Configurations

**Research/Experimentation:**
```bash
python run.py --from_pretrained google/t5-v1_1-base --dataset esnli --model_type task_prefix --label_type gt --llm palm --alpha 0.5 --batch_size 32 --max_steps 5000
```

**Production Training:**
```bash
python run.py --from_pretrained google/t5-v1_1-large --dataset cqa --model_type task_prefix --label_type llm --llm palm --alpha 0.5 --batch_size 64 --eval_steps 500
```

Sources: [README.md:46-61](), [README.md:25-26]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides essential information for contributors to the Distilling Step-by-Step project, including contribution workflows, licensing requirements, and development best practices. 

For technical system architecture details, see [System Architecture](#4). For usage instructions and running experiments, see [Usage Guide](#5).

## Project Licensing

The Distilling Step-by-Step project is released under the Apache License 2.0, which allows for both commercial and non-commercial use with attribution requirements.

### License Terms

The project uses the Apache License 2.0, which provides:

- **Freedom to use**: The software can be used for any purpose, including commercial applications
- **Freedom to modify**: You can modify the source code to suit your needs
- **Freedom to distribute**: You can distribute original or modified versions
- **Patent protection**: Contributors grant patent licenses for their contributions
- **Attribution requirement**: You must include the license and attribution notices

Key obligations include:
- Retain copyright, patent, trademark, and attribution notices
- Include a copy of the license with distributions
- Indicate if you modified the files
- Include the NOTICE file if one exists

**Sources:** [LICENSE:1-202]()

## Contribution Process

Contributing to the project requires following Google's standard open source contribution workflow with specific requirements for this research project.

### Contributor License Agreement

All contributions must be accompanied by a signed Contributor License Agreement (CLA):

1. **Individual contributors**: Sign the CLA if you haven't previously signed one for Google projects
2. **Corporate contributors**: Ensure your employer has signed the appropriate corporate CLA
3. **Existing Google CLA holders**: No additional action needed if you've previously signed for other Google projects

Visit the [Google CLA portal](https://cla.developers.google.com/) to check your status or sign a new agreement.

### Code Review Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Write/Update Tests"]
    D --> E["Run Local Validation"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["CLA Verification"]
    I --> J["Code Review"]
    J --> K{"Review Approved?"}
    K -->|No| L["Address Feedback"]
    L --> C
    K -->|Yes| M["Merge to Main"]
    
    subgraph "Review Requirements"
        N["Community Guidelines Check"]
        O["Technical Review"]
        P["Documentation Review"]
    end
    
    J --> N
    J --> O
    J --> P
```

The contribution workflow follows GitHub's standard pull request model:

1. **Fork and branch**: Create a fork and feature branch for your changes
2. **Implementation**: Make your changes following the project's coding standards
3. **Testing**: Ensure all tests pass and add new tests for new functionality
4. **Pull request**: Submit a pull request with clear description of changes
5. **Review**: All submissions require review, including those from project members
6. **Iteration**: Address reviewer feedback until approval is granted

**Sources:** [CONTRIBUTING.md:26-34]()

### Community Guidelines

All interactions must follow [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which emphasize:

- **Respectful communication**: Be considerate and respectful in all interactions
- **Constructive feedback**: Provide helpful, actionable feedback during reviews
- **Inclusive environment**: Welcome contributors from all backgrounds and experience levels
- **Professional conduct**: Maintain professional standards in all project communications

**Sources:** [CONTRIBUTING.md:21-24]()

## Development Environment Setup

Setting up a development environment involves configuring the Python environment, installing dependencies, and understanding the codebase structure.

### Development Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        A["Python 3.8+"]
        B["PyTorch"]
        C["HuggingFace Transformers"]
        D["HuggingFace Datasets"]
    end
    
    subgraph "Development Tools"
        E["Git"]
        F["GitHub CLI (optional)"]
        G["Testing Framework"]
        H["Code Formatting"]
    end
    
    subgraph "Project Structure"
        I["run.py - Main Entry Point"]
        J["data_utils.py - Dataset Processing"]
        K["train_utils.py - Training Infrastructure"]
        L["model_utils.py - Multi-task Components"]
        M["metrics.py - Evaluation"]
    end
    
    A --> B
    A --> C
    A --> D
    E --> F
    
    I --> J
    I --> K
    I --> L
    I --> M
```

For detailed installation instructions, see [Installation and Setup](#2).

**Sources:** Based on system architecture analysis from diagrams

## Codebase Organization for Contributors

Understanding the codebase structure is essential for effective contributions. The system follows a modular architecture with clear separation of concerns.

### Core Module Structure

| Module | Primary Classes/Functions | Responsibility |
|--------|---------------------------|----------------|
| `run.py` | `main()`, argument parsing | Main execution pipeline and configuration |
| `data_utils.py` | `CQADatasetLoader`, `SVAMPDatasetLoader`, `ESNLIDatasetLoader` | Dataset loading and preprocessing |
| `train_utils.py` | `TaskPrefixTrainer`, `train_and_evaluate()` | Training orchestration and model management |
| `model_utils.py` | `TaskPrefixDataCollator`, multi-task loss functions | Multi-task learning components |
| `metrics.py` | accuracy computation functions | Evaluation metrics and validation |

### Development Workflow Integration

```mermaid
flowchart LR
    subgraph "Local Development"
        A["Clone Fork"]
        B["Install Dependencies"]
        C["Run Tests"]
        D["Make Changes"]
    end
    
    subgraph "Testing Pipeline"
        E["Unit Tests"]
        F["Integration Tests"]
        G["Example Runs"]
    end
    
    subgraph "Validation Commands"
        H["python run.py --help"]
        I["python run.py --dataset cqa --mode finetuning"]
        J["python run.py --dataset svamp --mode distillation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

### Key Development Areas

**Data Processing Contributions:**
- Extend dataset loaders in `data_utils.py` for new datasets
- Modify tokenization strategies for different model architectures
- Enhance LLM prediction integration workflows

**Model Architecture Contributions:**
- Extend `TaskPrefixTrainer` in `train_utils.py` for new training modes
- Modify loss computation in `model_utils.py` for different multi-task objectives
- Add new evaluation metrics in `metrics.py`

**Infrastructure Contributions:**
- Enhance configuration management in `run.py`
- Improve training orchestration in `train_utils.py`
- Add support for new model architectures

**Sources:** Based on architectural analysis and file structure examination

## Best Practices for Contributors

### Code Quality Standards

1. **Documentation**: All public functions and classes must include docstrings
2. **Type hints**: Use Python type annotations for function signatures
3. **Error handling**: Implement appropriate error handling and validation
4. **Testing**: Include unit tests for new functionality
5. **Configuration**: Make new features configurable through command-line arguments

### Research Code Considerations

This is a research codebase with specific considerations:

- **Reproducibility**: Ensure changes maintain experimental reproducibility
- **Baseline compatibility**: New features should not break existing baselines
- **Dataset handling**: Be careful with dataset modifications that could affect comparisons
- **Model checkpoints**: Consider backward compatibility with existing trained models

### Submission Guidelines

When submitting contributions:

1. **Clear descriptions**: Provide detailed pull request descriptions explaining the purpose and impact of changes
2. **Test coverage**: Include tests that validate the new functionality
3. **Documentation updates**: Update relevant documentation for new features
4. **Example usage**: Provide examples of how to use new features
5. **Performance considerations**: Document any performance implications

**Sources:** [CONTRIBUTING.md:1-34](), development best practices analysis

## Getting Help

For development questions and support:

1. **Documentation**: Review existing documentation in this wiki
2. **Issues**: Check existing GitHub issues for similar problems
3. **Community**: Follow community guidelines when asking questions
4. **Code review**: Use the pull request process for technical discussions

Remember that this is a research project, so contributions should align with the research goals of advancing step-by-step distillation methodologies.

**Sources:** [CONTRIBUTING.md:21-34]()