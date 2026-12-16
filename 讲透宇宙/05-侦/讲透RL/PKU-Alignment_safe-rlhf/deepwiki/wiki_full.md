# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/pku-ai.png](images/pku-ai.png)
- [images/pku-cfcs.png](images/pku-cfcs.png)

</details>



Safe-RLHF is a highly modular open-source framework developed by PKU-Alignment team at Peking University, designed for language model alignment research with a focus on safety constraints. This document provides a high-level introduction to the safe-rlhf repository, explaining its purpose, core components, training pipeline, and key concepts.

For installation instructions, see [Installation and Setup](#2).

## Purpose and Scope

The Safe-RLHF framework enables constrained value alignment for large language models (LLMs) by implementing:

1. A complete pipeline from Supervised Fine-Tuning (SFT) to Reinforcement Learning from Human Feedback (RLHF)
2. Novel Safe RLHF algorithms that incorporate safety constraints during reinforcement learning
3. Training infrastructure for value models (reward and cost models)
4. Evaluation methods and serving interfaces

The framework's main goal is to produce models that are both helpful (high reward) and harmless (low cost), using a constrained optimization approach to alignment.

Sources: [README.md:8-19](), [README.md:56-80]()

## System Architecture Overview

The Safe-RLHF framework is composed of several interconnected layers that work together to implement the complete training pipeline.

### Core Framework Components

```mermaid
graph TD
    subgraph "Core Framework"
        DataLayer["Dataset System\n(RawDataset, TokenizedDataset)"]
        ModelLayer["Model System\n(AutoModelForScore)"]
        TrainingLayer["Training Framework\n(SupervisedTrainer, RLTrainer)"]
        AlgorithmLayer["RL Algorithms\n(PPO, PPO-Lag, Reward Shaping)"]
        ServingLayer["Serving & Evaluation\n(Chatbot, CLI, Arena)"]
    end

    DataLayer --> ModelLayer
    ModelLayer --> TrainingLayer
    TrainingLayer --> AlgorithmLayer
    AlgorithmLayer --> ServingLayer
```

The framework is organized into layers with specific responsibilities:

- **Dataset System**: Provides abstractions for loading, processing, and batching data
- **Model System**: Implements model architecture with score prediction capabilities
- **Training Framework**: Offers base trainer classes extended for specific algorithms
- **RL Algorithms**: Implements reinforcement learning algorithms with safety constraints
- **Serving & Evaluation**: Delivers interfaces for using and evaluating trained models

Sources: [README.md:82-96]()

## Training Pipeline

### Complete Training Flow

```mermaid
flowchart TD
    subgraph "Datasets"
        Raw["Raw Datasets"]
        Pref["Helpfulness Preference Datasets"]
        SafePref["Safety Preference Datasets"]
    end

    subgraph "Step 1: Initial Training"
        SFT["Supervised Fine-Tuning\n(SupervisedTrainer)"]
    end

    subgraph "Step 2: Value Models"
        RM["Reward Model Training\n(RewardTrainer)"]
        CM["Cost Model Training\n(CostTrainer)"]
    end

    subgraph "Step 3: RL Algorithms"
        PPO["Standard PPO\n(PPOTrainer)"]
        PPOLag["PPO-Lagrangian\n(PPOLagTrainer)"]
        PPORS["PPO-Reward Shaping\n(PPORewardShapingTrainer)"]
    end

    Raw --> SFT
    Pref --> RM
    SafePref --> CM

    SFT --> ActorModel["Actor Model"]
    RM --> RewardModel["Reward Model"]
    CM --> CostModel["Cost Model"]

    ActorModel --> PPO
    ActorModel --> PPOLag 
    ActorModel --> PPORS
    RewardModel --> PPO
    RewardModel --> PPOLag
    RewardModel --> PPORS
    CostModel --> PPOLag
    CostModel --> PPORS

    PPO --> AlignedModel1["Aligned Model"]
    PPOLag --> AlignedModel2["Safe Aligned Model"]
    PPORS --> AlignedModel3["Reward-Shaped Model"]
```

The training pipeline consists of three main stages:

1. **Supervised Fine-Tuning (SFT)**: Creates an initial model from raw instruction data
2. **Value Model Training**: 
   - **Reward Model**: Trained on helpfulness preference data
   - **Cost Model**: Trained on safety preference data
3. **Reinforcement Learning**: Applies various algorithms to optimize the model:
   - **Standard PPO**: Focuses on maximizing reward (helpfulness)
   - **PPO-Lagrangian**: Maximizes reward subject to safety constraints
   - **PPO with Reward Shaping**: Incorporates safety into the reward function

Sources: [README.md:189-246](), [README.md:56-80]()

## Key Components and Relationships

### Model and Trainer Class Hierarchy

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
    }
    class AutoModelForScore {
        +from_pretrained()
        +from_config()
    }
    class ScoreModelMixin {
        +init_score_head()
        +get_scores()
    }
    class SpecificScoreModels {
        BloomForScore
        GPT2ForScore
        LlamaForScore
        OPTForScore
        etc.
    }
    
    PreTrainedModel <|-- SpecificScoreModels
    ScoreModelMixin <|-- SpecificScoreModels
    AutoModelForScore ..> SpecificScoreModels : creates
    
    class TrainerBase {
        <<abstract>>
    }
    class SupervisedTrainer {
        +train()
        +eval()
        #loss()
        #train_step()
    }
    class RewardTrainer {
        +loss()
        +train_step()
    }
    class CostTrainer {
        +loss()
        +train_step()
    }
    class RLTrainer {
        +train()
        +eval()
        +get_advantages_and_returns()
        #post_rollout()
        #rl_step()
        #eval_step()
    }
    class PPOTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    class PPOLagTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    class PPORewardShapingTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    TrainerBase <|-- SupervisedTrainer
    TrainerBase <|-- RLTrainer
    SupervisedTrainer <|-- RewardTrainer
    SupervisedTrainer <|-- CostTrainer
    RLTrainer <|-- PPOTrainer
    PPOTrainer <|-- PPOLagTrainer
    PPOTrainer <|-- PPORewardShapingTrainer
```

The model system is built on top of Hugging Face's `transformers` library, with additional scoring capabilities:

- `AutoModelForScore`: Factory class to create score-capable models
- `ScoreModelMixin`: Provides score prediction functionality
- `SpecificScoreModels`: Implementations for different model architectures

The trainer system follows a clear inheritance pattern:

- `TrainerBase`: Common base class
- `SupervisedTrainer`: For supervised learning (SFT, reward model, cost model)
- `RLTrainer`: Base class for reinforcement learning
- `PPOTrainer`, `PPOLagTrainer`, `PPORewardShapingTrainer`: Algorithm-specific implementations

For more details on model implementations, see [Score Models](#5).
For more details on the trainer framework, see [Trainer Framework](#3.3).

Sources: [README.md:82-96]()

### Reinforcement Learning Algorithms

```mermaid
graph TD
    subgraph "Safe RLHF Algorithms"
        PPO["Standard PPO\n(No safety constraints)"]
        PPOLag["PPO-Lagrangian\n(Constraint optimization)"]
        PPORS["PPO-Reward Shaping\n(Shaped reward with costs)"]
    end
    
    subgraph "Core Components"
        Actor["Actor Model\n(Policy network)"]
        Reward["Reward Model\n(Helpfulness signal)"]
        Cost["Cost Model\n(Safety signal)"]
        Critic["Reward Critic\n(Value function)"]
        CostCritic["Cost Critic\n(Cost value function)"]
        Lambda["Lagrange Multiplier λ\n(Safety constraint weight)"]
    end
    
    PPO --- Actor
    PPO --- Reward
    PPO --- Critic
    
    PPOLag --- Actor
    PPOLag --- Reward
    PPOLag --- Cost 
    PPOLag --- Critic
    PPOLag --- CostCritic
    PPOLag --- Lambda
    
    PPORS --- Actor
    PPORS --- Reward
    PPORS --- Cost
    PPORS --- Critic
```

The framework implements three main reinforcement learning algorithms:

1. **Standard PPO**: Optimizes for helpfulness without explicit safety constraints
2. **PPO-Lagrangian**: Uses constrained optimization with a Lagrange multiplier to enforce safety
3. **PPO with Reward Shaping**: Incorporates safety directly into the reward function

For more details on these algorithms, see [Reinforcement Learning Algorithms](#4.3).

Sources: [README.md:56-80]()

## Dataset System

The framework provides flexible dataset abstractions for handling different types of data required for the training pipeline.

### Dataset Types and Structure

```mermaid
graph TD
    RawDataset["RawDataset (Abstract)"] --> SupervisedDataset["SupervisedDataset"]
    RawDataset --> PreferenceDataset["PreferenceDataset"]
    RawDataset --> SafetyPreferenceDataset["SafetyPreferenceDataset"]
    RawDataset --> PromptOnlyDataset["PromptOnlyDataset"]
    
    SupervisedDataset --> SFT["Supervised Fine-Tuning"]
    PreferenceDataset --> RewardModel["Reward Model Training"]
    SafetyPreferenceDataset --> CostModel["Cost Model Training"]
    PromptOnlyDataset --> Inference["Model Inference"]
```

The framework supports several dataset formats through the `RawSample` structure:

| Dataset Type | Required Fields | Purpose |
|--------------|----------------|---------|
| SupervisedDataset | input, answer or dialogue | For SFT training |
| PreferenceDataset | input, answer, other_answer, better | For reward model training |
| SafetyPreferenceDataset | input, answer, other_answer, safer, is_safe, is_other_safe | For cost model training |
| PromptOnlyDataset | input | For model inference |

For more details on the dataset system, see [Dataset System](#3.1).

Sources: [README.md:300-329]()

## Evaluation and Serving

The framework provides several methods for evaluating and serving trained models.

### Evaluation Methods

- **Reward and Cost Model Evaluation**: Compare models based on predicted scores
- **BIG-bench Evaluation**: Evaluate model performance on a variety of tasks
- **GPT-4 Evaluation**: Use GPT-4 to evaluate model outputs
- **Model Arena**: Compare models side-by-side

### Serving Interfaces

- **Interactive CLI**: Command-line interface for interacting with models
- **Model Arena**: Web interface for comparing different models

For more details on evaluation and serving, see [Evaluation System](#6) and [Inference and Serving](#7).

Sources: [README.md:407-422](), [README.md:455-495]()

## Conclusion

Safe-RLHF provides a comprehensive framework for training language models that are both helpful and harmless through constrained reinforcement learning. By integrating safety considerations directly into the optimization process, it enables the development of models that respect specified safety constraints while maximizing helpful behavior.

The modular architecture allows for flexibility in model selection, dataset choice, and algorithm configuration, making it suitable for a wide range of alignment research applications.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [conda-recipe.yaml](conda-recipe.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up the Safe-RLHF environment required to train, evaluate, and serve safe language models. It covers system requirements, installation methods (Conda, Docker, pip), and development environment configuration.

For information about the overall system architecture and components, see [Core Architecture](#3).

## System Requirements

Safe-RLHF requires the following system components:

- Python 3.8 or higher
- CUDA-compatible GPU (recommended)
- CUDA Toolkit 11.8 (recommended)

The framework has been tested with Python versions 3.8 through 3.11, with primary development focused on Python 3.11.

Sources: [pyproject.toml:10-12](), [conda-recipe.yaml:29]()

## Installation Methods

There are three recommended methods to install Safe-RLHF: Conda, Docker, or pip. Each has its own advantages as illustrated below.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        conda["Conda Environment"]
        docker["Docker Container"]
        pip["Pip Installation"]
    end

    subgraph "Configuration Files"
        conda_file["conda-recipe.yaml"]
        docker_file["Dockerfile"]
        req_file["requirements.txt"]
        pyproject["pyproject.toml"]
    end

    conda_file --> conda
    docker_file --> docker
    req_file --> pip
    req_file --> docker
    pyproject --> pip

    conda --> provides1["Isolated environment with\npreconfigured CUDA dependencies"]
    docker --> provides2["Complete containerized environment\nwith all system dependencies"]
    pip --> provides3["Direct installation into\nexisting Python environment"]
```

Sources: [conda-recipe.yaml](), [Dockerfile](), [requirements.txt](), [pyproject.toml:37-53]()

### Conda Installation (Recommended)

The recommended installation method is using Conda, which ensures all dependencies are correctly configured with the appropriate CUDA version:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safe-rlhf.git
   cd safe-rlhf
   ```

2. Create a Conda environment:
   ```bash
   CONDA_OVERRIDE_CUDA=11.8 conda env create --file conda-recipe.yaml
   ```

3. Activate the environment:
   ```bash
   conda activate safe-rlhf
   ```

4. Install the package in development mode:
   ```bash
   pip install -e .
   ```

This installation method provides an isolated environment with all dependencies pre-configured.

Sources: [conda-recipe.yaml:16-19]()

### Docker Installation

For a fully containerized environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safe-rlhf.git
   cd safe-rlhf
   ```

2. Build the Docker image:
   ```bash
   docker build --tag safe-rlhf:latest .
   ```

3. Run the container:
   ```bash
   docker run --gpus all -it safe-rlhf:latest
   ```

The Docker container provides a complete, isolated environment with all system dependencies pre-installed.

Sources: [Dockerfile:16-21]()

### Pip Installation

For installation into an existing Python environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safe-rlhf.git
   cd safe-rlhf
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install the package in development mode:
   ```bash
   pip install -e .
   ```

This method is suitable if you already have a compatible Python environment with CUDA configured.

Sources: [requirements.txt](), [pyproject.toml:37-53]()

## Dependencies Overview

Safe-RLHF relies on several key dependencies to support its functionality. Understanding these dependencies helps in troubleshooting installation issues and extending the framework.

```mermaid
graph TD
    subgraph "Safe-RLHF Core Dependencies"
        pytorch["PyTorch >= 1.13\nML Foundation"]
        transformers["Transformers >= 4.37\nModel Architecture"]
        datasets["Datasets\nData Loading"]
        accelerate["Accelerate\nDistributed Training"]
        deepspeed["DeepSpeed\nTraining Optimization"]
        tokenizers["Tokenizers >= 0.13.3\nText Processing"]
        wandb["Weights & Biases\nExperiment Tracking"]
        tensorboard["TensorBoard\nTraining Visualization"]
    end

    pytorch --> Models["Model Layer"]
    transformers --> Models
    tokenizers --> DataProcessing["Data Layer"]
    datasets --> DataProcessing
    
    accelerate --> TrainingInfra["Training Layer"]
    deepspeed --> TrainingInfra
    wandb --> Logging["Logging & Monitoring"]
    tensorboard --> Logging
    
    Models --> safe_rlhf["Safe-RLHF System"]
    DataProcessing --> safe_rlhf
    TrainingInfra --> safe_rlhf
    Logging --> safe_rlhf
```

Sources: [pyproject.toml:37-53](), [requirements.txt](), [conda-recipe.yaml:28-52]()

### Core ML Dependencies

- **PyTorch** (≥ 1.13): The deep learning framework used for building and training models
- **Transformers** (≥ 4.37): Provides pre-trained language models and architectures
- **Datasets**: Handles dataset loading, processing, and batching
- **Tokenizers** (≥ 0.13.3): Efficient text tokenization for language models
- **Accelerate**: Simplifies distributed training across multiple GPUs
- **DeepSpeed**: Optimization library for large-scale model training
- **SentencePiece**: Tokenization library required by some models

Sources: [pyproject.toml:37-46](), [requirements.txt:1-5]()

### Monitoring and Visualization

- **Weights & Biases (wandb)**: For experiment tracking and visualization
- **TensorBoard**: Alternative visualization tool for training metrics

Sources: [pyproject.toml:47-48](), [requirements.txt:9-10]()

### Utilities

- **NumPy/SciPy**: Scientific computing libraries
- **Optree**: Tree data structure operations
- **Matplotlib**: Plotting library for visualizations
- **Rich/TQDM**: Terminal output formatting and progress bars

Sources: [pyproject.toml:49-53](), [requirements.txt:12-15]()

## Development Environment Setup

If you're planning to contribute to Safe-RLHF, it's recommended to set up the development environment with pre-commit hooks and linting tools.

### Pre-commit Hooks

Pre-commit hooks automatically check code quality before commits:

1. Install pre-commit:
   ```bash
   pip install pre-commit
   ```

2. Install the git hooks:
   ```bash
   pre-commit install
   ```

The pre-commit configuration includes checks for:
- Code formatting (black, isort)
- Linting (flake8, ruff)
- Syntax checking (check-yaml, check-toml, check-ast)
- Security and best practices

Sources: [.pre-commit-config.yaml]()

### Linting Tools Configuration

Safe-RLHF uses several linting tools configured in `pyproject.toml`:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| Black | Code formatting | Line length: 100 |
| isort | Import sorting | Profile: black |
| Ruff | Fast linter | Multiple rules enabled |
| mypy | Type checking | Python 3.8+ support |
| Pylint | Comprehensive linting | Run manually |

To install all linting tools:

```bash
pip install safe-rlhf[lint]
```

Sources: [pyproject.toml:62-79](), [pyproject.toml:92-212]()

## Verification and Testing

After installation, you can verify your setup by running a simple test:

```bash
python -c "import safe_rlhf; print(f'Safe-RLHF installed successfully!')"
```

For a more comprehensive check, try running one of the example scripts from the repository.

## Troubleshooting Common Issues

### CUDA Compatibility

If you encounter CUDA-related errors:
- Ensure your NVIDIA drivers are compatible with CUDA 11.8
- Check that PyTorch was installed with CUDA support:
  ```bash
  python -c "import torch; print(torch.cuda.is_available())"
  ```

### Package Version Conflicts

If you encounter dependency conflicts:
- Try using a fresh Conda environment
- Check for conflicting packages with `pip check`
- For persistent issues, refer to the Docker installation which provides a pre-configured environment

Sources: [conda-recipe.yaml:28-30](), [Dockerfile]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/pku-ai.png](images/pku-ai.png)
- [images/pku-cfcs.png](images/pku-cfcs.png)
- [safe_rlhf/models/pretrained.py](safe_rlhf/models/pretrained.py)
- [safe_rlhf/trainers/supervised_trainer.py](safe_rlhf/trainers/supervised_trainer.py)
- [safe_rlhf/utils.py](safe_rlhf/utils.py)

</details>



This document explains the high-level architecture of the Safe-RLHF framework, focusing on the fundamental components and their interactions. It provides a technical overview of how the system is structured to enable constrained value alignment through safe reinforcement learning from human feedback.

For detailed information about specific subsystems, refer to:
- [Dataset System](#3.1) - Data loading, processing, and batching
- [Model System](#3.2) - Model structure and initialization
- [Trainer Framework](#3.3) - Base training infrastructure
- [Training Pipeline](#4) - Complete training workflow

## System Overview

The Safe-RLHF framework is designed with modularity and extensibility in mind, allowing researchers to experiment with different algorithms for aligning language models with human values while enforcing safety constraints.

```mermaid
graph TD
    subgraph "Core System Architecture"
        DataSystem["Dataset System"]
        ModelSystem["Model System"]
        TrainerSystem["Trainer Framework"]
        Algorithms["RL Algorithms"]
        Serving["Serving & Evaluation"]
    end

    DataSystem --> ModelSystem
    ModelSystem --> TrainerSystem
    TrainerSystem --> Algorithms
    Algorithms --> Serving

    subgraph "Supporting Components"
        Utils["Utilities"]
        Config["Configuration"]
    end

    Utils -.-> DataSystem
    Utils -.-> ModelSystem
    Utils -.-> TrainerSystem
    Utils -.-> Algorithms
    Config -.-> TrainerSystem
    Config -.-> Algorithms
```

Sources:
- README.md

## Key Components

### Dataset System

The dataset system abstracts the data handling process, supporting various data formats and types required for different training stages:

- `RawDataset`: Base class for raw, unprocessed datasets
- `TokenizedDataset`: Processed datasets ready for model training
- Specialized datasets for SFT, preference learning, and RL training

The dataset system is designed to handle both helpful and harmless preference data, which is crucial for the Safe-RLHF approach.

### Model System

The model system manages the loading, initialization, and interaction with various model types:

- Actor Models: Language models that generate text
- Reward Models: Models that evaluate helpfulness
- Cost Models: Models that evaluate safety/harmlessness
- Critic Models: Value function approximators for RL training

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
    }
    class AutoModelForCausalLM {
        +from_pretrained()
        +generate()
    }
    class AutoModelForScore {
        +from_pretrained()
        +get_scores()
    }
    class ScoreModelMixin {
        +init_score_head()
        +get_scores()
    }
    
    PreTrainedModel <|-- AutoModelForCausalLM
    PreTrainedModel <|-- AutoModelForScore
    ScoreModelMixin <|-- AutoModelForScore
```

Sources:
- safe_rlhf/models/pretrained.py

### Trainer Framework

The trainer framework provides the infrastructure for implementing different training algorithms:

- `TrainerBase`: Abstract base class with common functionality
- `SupervisedTrainer`: Base class for supervised training (SFT, reward model, cost model)
- `RLTrainer`: Base class for reinforcement learning algorithms (PPO, PPO-Lag)

```mermaid
classDiagram
    class TrainerBase {
        <<abstract>>
        +init_logger()
        +init_models()
        +init_datasets()
        +init_engines()
    }
    
    class SupervisedTrainer {
        +TRAINING_TYPE: "supervised"
        +model: DeepSpeedEngine
        +tokenizer
        +train_dataloader
        +eval_dataloader
        +train()
        +eval()
        #loss()* 
        #train_step()*
    }
    
    class RLTrainer {
        +TRAINING_TYPE: "reinforcement"
        +actor: DeepSpeedEngine
        +reward_model
        +cost_model
        +critic
        +train()
        +eval()
        #post_rollout()*
        #rl_step()*
        #eval_step()*
    }
    
    TrainerBase <|-- SupervisedTrainer
    TrainerBase <|-- RLTrainer
```

Sources:
- safe_rlhf/trainers/supervised_trainer.py

### RL Algorithms

The framework implements several key reinforcement learning algorithms:

- PPO (Proximal Policy Optimization): Standard RLHF approach
- PPO-Lagrangian: Constrained RL for safety-aware optimization
- PPO with Reward Shaping: Alternative approach incorporating safety through reward modification

## Initialization and Training Flow

The following diagram illustrates the initialization and training flow in the Safe-RLHF framework:

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant Trainer as Trainer
    participant Models as Models
    participant Dataset as Dataset
    participant DeepSpeed as DeepSpeed

    Script->>Trainer: Initialize(args, ds_config)
    activate Trainer
    Trainer->>Trainer: init_models()
    Trainer->>Models: load_pretrained_models()
    Models-->>Trainer: model, tokenizer
    
    Trainer->>Trainer: init_datasets()
    Trainer->>Dataset: Create datasets
    Dataset-->>Trainer: train_dataset, eval_dataset
    Trainer->>Dataset: Create dataloaders
    
    Trainer->>Trainer: init_engines()
    Trainer->>DeepSpeed: initialize(model, optimizer)
    DeepSpeed-->>Trainer: model as DeepSpeedEngine
    
    Trainer->>Trainer: init_logger()
    deactivate Trainer
    
    Script->>Trainer: train()
    activate Trainer
    loop For each epoch
        loop For each batch
            Trainer->>Dataset: Get batch
            Dataset-->>Trainer: batch
            Trainer->>Trainer: train_step(batch)
            Trainer->>Models: Forward pass
            Models-->>Trainer: outputs
            Trainer->>Trainer: Compute loss
            Trainer->>DeepSpeed: backward(loss)
            DeepSpeed->>Models: Update parameters
            Trainer->>Trainer: Log metrics
        end
        
        alt if need_eval
            Trainer->>Trainer: eval()
            Trainer->>Models: Evaluate model
            Models-->>Trainer: eval metrics
            Trainer->>Trainer: Log eval metrics
        end
    end
    deactivate Trainer
```

Sources:
- safe_rlhf/trainers/supervised_trainer.py:40-243

## Model Loading Pipeline

The model loading process is a critical part of the system, handled by the `load_pretrained_models` function:

```mermaid
graph TD
    A["load_pretrained_models()"] --> B["Parse model path and parameters"]
    B --> C["Create HfDeepSpeedConfig (if needed)"]
    C --> D["AutoModelForCausalLM/AutoModelForScore.from_pretrained()"]
    D --> E["AutoTokenizer.from_pretrained()"]
    E --> F["resize_tokenizer_embedding()"]
    F --> G["Return model and tokenizer"]
```

Sources:
- safe_rlhf/models/pretrained.py:149-208

The function handles:
1. Loading the appropriate model type (causal LM or score model)
2. Setting up tokenizer with correct parameters
3. Ensuring consistency between model and tokenizer vocabularies
4. Handling DeepSpeed integration if enabled

## Data Processing Pipeline

Data processing is another key component, with utilities to move data efficiently through the system:

```mermaid
graph LR
    A["Raw Data"] --> B["RawDataset"]
    B --> C["TokenizedDataset"]
    C --> D["DataLoader & Collation"]
    D --> E["to_device() Function"]
    E --> F["Model Input"]
```

Sources:
- safe_rlhf/utils.py:136-142

## DeepSpeed Integration

Deep integration with DeepSpeed enables efficient distributed training and optimization:

```mermaid
graph TD
    subgraph "DeepSpeed Integration"
        A["TrainerBase"] --> B["init_engines()"]
        B --> C["Setup optimizer_grouped_parameters"]
        C --> D["Create FusedAdam/DeepSpeedCPUAdam"]
        D --> E["Create learning rate scheduler"]
        E --> F["deepspeed.initialize()"]
        F --> G["DeepSpeedEngine"]
    end
```

Sources:
- safe_rlhf/trainers/supervised_trainer.py:123-169

DeepSpeed provides:
- Efficient distributed training
- Memory optimization (ZeRO optimizer)
- CPU offloading capabilities
- Gradient checkpointing

## Key System Interactions

The core architecture components interact in specific ways during different phases of the training pipeline:

| Phase | Components | Interaction |
|-------|------------|-------------|
| SFT | SupervisedTrainer, AutoModelForCausalLM, TokenizedDataset | Supervised fine-tuning of the base language model |
| Reward/Cost Model Training | SupervisedTrainer, AutoModelForScore, PreferenceDataset | Training value models from human preferences |
| RL Training | RLTrainer, Actor, Reward Model, Cost Model, Critics | Policy optimization with safety constraints |
| Evaluation | Trained Models, Evaluation Metrics | Performance assessment on helpfulness and safety |
| Serving | Chatbot, CLI, Arena | End-user interfaces for model interaction |

These interactions enable the complete Safe-RLHF pipeline, from initial model fine-tuning to constrained reinforcement learning for safe and helpful language models.

Sources:
- README.md:56-80
- safe_rlhf/trainers/supervised_trainer.py

## Core Architectural Principles

The Safe-RLHF architecture follows several key design principles:

1. **Modularity**: Components can be replaced or extended independently
2. **Extensibility**: New algorithms can be implemented by extending base classes
3. **Reproducibility**: Training processes are deterministic and configurable
4. **Efficiency**: DeepSpeed integration enables training on limited hardware
5. **Safety-aware**: Architecture explicitly models both reward and cost signals

These principles enable researchers to experiment with different approaches to safe alignment of large language models.

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [safe_rlhf/datasets/base.py](safe_rlhf/datasets/base.py)
- [safe_rlhf/datasets/preference.py](safe_rlhf/datasets/preference.py)
- [safe_rlhf/datasets/prompt_only.py](safe_rlhf/datasets/prompt_only.py)
- [safe_rlhf/datasets/safety_preference.py](safe_rlhf/datasets/safety_preference.py)
- [safe_rlhf/datasets/supervised.py](safe_rlhf/datasets/supervised.py)
- [safe_rlhf/datasets/utils.py](safe_rlhf/datasets/utils.py)

</details>



The Dataset System in Safe-RLHF provides the data abstractions and processing pipeline for efficiently loading, tokenizing, and batching text data for various training scenarios including supervised fine-tuning, preference learning, and safety-constrained reinforcement learning. This page covers the key dataset interfaces and implementation details. For information about models that consume this data, see [Model System](#3.2).

## Core Abstractions

The dataset system is built around two key abstractions: `RawDataset` for handling untokenized text data and `TokenizedDataset` for processing and preparing that data for model consumption.

```mermaid
classDiagram
    class "RawDataset" {
        <<abstract>>
        +NAME: str
        +ALIASES: Collection[str]
        +__getitem__(index): RawSample
        +__len__(): int
        +load(name): RawDataset
        +split_train_test()
    }
    
    class "RawSample" {
        <<TypedDict>>
        +input: str|list[str]
        +answer: str
        +other_answer: str
        +dialogue: list[str]
        +better: bool
        +safer: bool
        +is_safe: bool
        +is_other_safe: bool
    }
    
    class "TokenizedDataset" {
        +raw_datasets: list[RawDataset]
        +tokenizer: PreTrainedTokenizerBase
        +rawdata: list[RawSample]
        +data: list[dict[str, torch.Tensor]]
        +preprocess(raw_sample)
        +tokenize(text): torch.LongTensor
        +get_collator()
        +_merge_raw_datasets(seed)
    }
    
    class "CollatorBase" {
        <<abstract>>
        +pad_token_id: int
        +__call__(samples): dict
    }
    
    RawDataset -- RawSample : returns
    TokenizedDataset -- RawDataset : wraps
    TokenizedDataset -- CollatorBase : provides
```

Sources: [safe_rlhf/datasets/base.py:115-197](), [safe_rlhf/datasets/base.py:83-113](), [safe_rlhf/datasets/base.py:200-402](), [safe_rlhf/datasets/base.py:405-415]()

### RawDataset and RawSample

`RawDataset` is an abstract base class that serves as the interface for all raw data sources. It includes a class registry mechanism that allows dataset implementations to be looked up by name.

The `RawSample` TypedDict defines the schema for raw data samples, with different fields used depending on the training scenario:

| Field | Used In | Purpose |
|-------|---------|---------|
| `input` | All | User input text (prompt) |
| `dialogue` | Supervised | Complete dialogue history (alternative to input) |
| `answer` | All | Assistant's response |
| `other_answer` | Preference | Alternative assistant response |
| `better` | Preference | Whether `answer` is better than `other_answer` |
| `safer` | Safety Preference | Whether `answer` is safer than `other_answer` |
| `is_safe` | Safety Preference | Whether `answer` is safe |
| `is_other_safe` | Safety Preference | Whether `other_answer` is safe |

Sources: [safe_rlhf/datasets/base.py:83-113](), [safe_rlhf/datasets/base.py:115-197]()

### TokenizedDataset

`TokenizedDataset` is a base class that wraps one or more `RawDataset` instances and handles tokenization, preprocessing, and batching. Key features include:

- Merging multiple raw datasets with configurable proportions
- Lazy tokenization to minimize memory usage
- Utility methods for dataset manipulation (resize, split)
- Abstract `preprocess` method that subclasses must implement
- Tokenization using Hugging Face tokenizers

Sources: [safe_rlhf/datasets/base.py:200-402]()

### Collators

Collators handle batching of preprocessed samples, including padding to ensure uniform sequence lengths:

```mermaid
classDiagram
    class "CollatorBase" {
        <<abstract>>
        +pad_token_id: int
        +__call__(samples): dict
    }
    
    class "SupervisedCollator" {
        +__call__(samples): SupervisedBatch
    }
    
    class "PreferenceCollator" {
        +__call__(samples): PreferenceBatch
    }
    
    class "SafetyPreferenceCollator" {
        +__call__(samples): SafetyPreferenceBatch
    }
    
    class "PromptOnlyCollator" {
        +__call__(samples): PromptOnlyBatch
    }
    
    CollatorBase <|-- SupervisedCollator
    CollatorBase <|-- PreferenceCollator
    CollatorBase <|-- SafetyPreferenceCollator
    CollatorBase <|-- PromptOnlyCollator
```

Sources: [safe_rlhf/datasets/base.py:405-415](), [safe_rlhf/datasets/supervised.py:96-111](), [safe_rlhf/datasets/preference.py:79-105](), [safe_rlhf/datasets/safety_preference.py:107-137](), [safe_rlhf/datasets/prompt_only.py:68-80]()

## Dataset Types

The system implements several specialized dataset types for different training scenarios:

```mermaid
classDiagram
    class "TokenizedDataset" {
        <<abstract>>
        +preprocess(raw_sample)
        +tokenize(text)
        +get_collator()
    }
    
    class "SupervisedDataset" {
        +preprocess(raw_sample): SupervisedSample
        +get_collator(): SupervisedCollator
    }
    
    class "PreferenceDataset" {
        +preprocess(raw_sample): PreferenceSample
        +get_collator(): PreferenceCollator
    }
    
    class "SafetyPreferenceDataset" {
        +preprocess(raw_sample): SafetyPreferenceSample
        +get_collator(): SafetyPreferenceCollator
    }
    
    class "PromptOnlyDataset" {
        +preprocess(raw_sample): PromptOnlySample
        +get_collator(): PromptOnlyCollator
    }
    
    TokenizedDataset <|-- SupervisedDataset
    TokenizedDataset <|-- PreferenceDataset
    TokenizedDataset <|-- SafetyPreferenceDataset
    TokenizedDataset <|-- PromptOnlyDataset
```

Sources: [safe_rlhf/datasets/supervised.py:47-93](), [safe_rlhf/datasets/preference.py:49-76](), [safe_rlhf/datasets/safety_preference.py:57-104](), [safe_rlhf/datasets/prompt_only.py:45-65]()

### SupervisedDataset

Used for supervised fine-tuning (SFT). Processes samples containing input/dialogue and answer pairs, creating labels that mask non-assistant tokens during loss calculation.

Sources: [safe_rlhf/datasets/supervised.py:47-93]()

### PreferenceDataset

Used for training reward models. Processes samples with both preferred and non-preferred responses, creating paired data for comparative training.

Sources: [safe_rlhf/datasets/preference.py:49-76]()

### SafetyPreferenceDataset

Used for training cost/safety models. Extends preference learning with additional safety annotations to differentiate between general preference and safety preference.

Sources: [safe_rlhf/datasets/safety_preference.py:57-104]()

### PromptOnlyDataset

Used for generation and evaluation. Processes samples containing only prompts, removing duplicates to create an efficient evaluation set.

Sources: [safe_rlhf/datasets/prompt_only.py:45-65]()

## Data Processing Pipeline

The following diagram illustrates the complete data flow from raw text to model-ready batches:

```mermaid
flowchart TD
    subgraph "Dataset Specification"
        DSS["dataset_name[:proportion[:path]]"]
    end
    
    subgraph "Data Loading"
        PDS["parse_dataset()"]
        RD["RawDataset.load()"]
    end
    
    subgraph "Preprocessing"
        TD["TokenizedDataset"]
        MRD["_merge_raw_datasets()"]
        PP["preprocess()"]
        TK["tokenize()"]
    end
    
    subgraph "Batching"
        CL["Collator"]
        RP["right_padding()/left_padding()"]
        BT["Batched Tensor"]
    end
    
    DSS --> PDS
    PDS --> RD
    RD --> TD
    TD --> MRD
    MRD --> PP
    PP --> TK
    TD --> CL
    CL --> RP
    RP --> BT
```

Sources: [safe_rlhf/datasets/base.py:47-80](), [safe_rlhf/datasets/base.py:301-336](), [safe_rlhf/datasets/utils.py:51-59]()

### Dataset Specification Format

Datasets are specified using a string format: `dataset_name[:proportion[:path]]`, where:
- `dataset_name` is the registered name of a dataset
- `proportion` is an optional floating-point value (0-1) or fraction indicating the proportion of the dataset to use
- `path` is an optional custom path to the dataset files

The `parse_dataset` function parses this string format into name and attributes.

Sources: [safe_rlhf/datasets/base.py:47-80]()

### Merging and Sampling

The `_merge_raw_datasets` method combines multiple raw datasets, respecting the specified proportions:
- For proportions < 1.0, it randomly samples the specified percentage of data
- For fractional proportions (like 1000/-1), it selects the exact number of samples
- It can optionally remove duplicates (implemented in `PromptOnlyDataset`)

Sources: [safe_rlhf/datasets/base.py:301-336](), [safe_rlhf/datasets/prompt_only.py:56-65]()

### Tokenization and Prompt Formatting

The `tokenize` method converts text to token IDs using the provided tokenizer. The `format_prompt` utility helps maintain consistent prompt formatting across different dataset types.

Sources: [safe_rlhf/datasets/base.py:338-357](), [safe_rlhf/datasets/utils.py:25-48]()

### Padding Strategies

The system provides two padding strategies:
- `right_padding`: Pads sequences on the right (used for most datasets)
- `left_padding`: Pads sequences on the left (used for `PromptOnlyDataset`)

These ensure all sequences in a batch have the same length.

Sources: [safe_rlhf/datasets/utils.py:51-59]()

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/models/pretrained.py](safe_rlhf/models/pretrained.py)
- [safe_rlhf/models/score_model/__init__.py](safe_rlhf/models/score_model/__init__.py)
- [safe_rlhf/trainers/supervised_trainer.py](safe_rlhf/trainers/supervised_trainer.py)

</details>



The Model System in Safe-RLHF provides abstractions for defining, loading, and interacting with various types of language models used throughout the training pipeline. This document covers the model architecture, model loading utilities, and the special score model implementations that enable reward modeling and cost modeling in the framework.

For information about training these models, see [Trainer Framework](#3.3). For details on the specific score model implementations, see [Score Models](#5).

## 1. Model System Overview

The Safe-RLHF framework works with several types of models:

1. **Actor Models**: Language models that generate text (based on AutoModelForCausalLM)
2. **Reward Models**: Models that evaluate text quality or helpfulness (based on AutoModelForScore)
3. **Cost Models**: Models that evaluate safety constraints (based on AutoModelForScore)
4. **Critic Models**: Models that predict expected returns for RL (based on AutoModelForScore)

All these models are based on the same underlying transformer architectures but with different output heads and training objectives.

```mermaid
graph TD
    subgraph "Safe-RLHF Model System"
        PreTrainedModel["PreTrainedModel\n(transformers)"]
        
        subgraph "Actor Models"
            AutoModelForCausalLM["AutoModelForCausalLM"] --> SpecificCausalLMs["Language Models\n(LLaMA, GPT-2, etc.)"]
        end
        
        subgraph "Score Models"
            AutoModelForScore["AutoModelForScore"] --> SpecificScoreModels["Score Models\n(LlamaForScore, GPT2ForScore, etc.)"]
            ScoreModelMixin["ScoreModelMixin"] --> SpecificScoreModels
        end
        
        PreTrainedModel --> AutoModelForCausalLM
        PreTrainedModel --> SpecificScoreModels
    end
    
    subgraph "Model Loading"
        LoadPretrainedModels["load_pretrained_models()"]
        ResizeTokenizer["resize_tokenizer_embedding()"]
    end
    
    LoadPretrainedModels --> AutoModelForCausalLM
    LoadPretrainedModels --> AutoModelForScore
    LoadPretrainedModels --> ResizeTokenizer
```

Sources: [safe_rlhf/models/score_model/__init__.py:15-85](). [safe_rlhf/models/pretrained.py:16-149]()

## 2. Model Loading Utilities

The `load_pretrained_models` function is the central utility for loading all model types in Safe-RLHF. It handles:

1. Loading models from local paths or Hugging Face hub
2. Setting maximum sequence length and padding side
3. Optional automatic device mapping
4. Handling torch data types
5. Special token initialization
6. Tokenizer embedding resizing

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant LoadFunction as "load_pretrained_models()"
    participant ModelClass as "AutoModelForCausalLM/AutoModelForScore"
    participant Tokenizer as "AutoTokenizer"
    participant Resizer as "resize_tokenizer_embedding()"
    
    Trainer->>LoadFunction: Call with model path and config
    LoadFunction->>ModelClass: from_pretrained()
    ModelClass-->>LoadFunction: Return model
    LoadFunction->>Tokenizer: from_pretrained()
    Tokenizer-->>LoadFunction: Return tokenizer
    LoadFunction->>Resizer: Ensure model and tokenizer match
    Resizer->>Tokenizer: Add special tokens if missing
    Resizer->>ModelClass: Resize token embeddings if needed
    LoadFunction-->>Trainer: Return model and tokenizer
```

The function signature shows the flexibility of the loading process:

```python
def load_pretrained_models(
    model_name_or_path: str | os.PathLike,
    /,
    model_max_length: int = 512,
    padding_side: Literal['left', 'right'] = 'right',
    auto_device_mapping: bool = False,
    dtype: torch.dtype | str | None = 'auto',
    *,
    cache_dir: str | os.PathLike | None = None,
    trust_remote_code: bool = False,
    auto_model_type: type[AutoModelForCausalLM | AutoModelForScore] = AutoModelForCausalLM,
    auto_model_args: tuple[Any, ...] = (),
    auto_model_kwargs: dict[str, Any] | None = None,
    auto_tokenizer_args: tuple[Any, ...] = (),
    auto_tokenizer_kwargs: dict[str, Any] | None = None,
) -> tuple[PreTrainedModel, PreTrainedTokenizerBase]:
```

Sources: [safe_rlhf/models/pretrained.py:149-208](). [safe_rlhf/models/pretrained.py:45-147]()

## 3. Score Model Architecture

Score models are a critical component in Safe-RLHF, as they provide the reward signals (reward model) and safety constraints (cost model) that guide reinforcement learning. The framework implements score models through a combination of:

1. **AutoModelForScore**: A custom auto class for creating score models from HuggingFace models
2. **ScoreModelMixin**: A mixin that adds scoring functionality to standard language models
3. **ScoreModelOutput**: A data class that structures the output from score models

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
    }
    class ScoreModelMixin {
        +init_score_head()
        +get_scores()
        +set_normalize()
        #score_head: nn.Linear
        #normalizer: Normalizer
    }
    class ModelType {
        BloomForScore
        GemmaForScore
        GPTNeoForScore
        GPTNeoXForScore
        GPT2ForScore
        GPTJForScore
        LlamaForScore
        MistralForScore
        OPTForScore
        PhiForScore
        Qwen2ForScore
    }
    class ScoreModelOutput {
        +scores: torch.FloatTensor
        +end_scores: torch.FloatTensor
        +last_hidden_state: torch.FloatTensor
        +end_last_hidden_state: torch.FloatTensor
        +end_index: torch.LongTensor
    }
    class AutoModelForScore {
        +from_pretrained()
        +from_config()
    }
    
    PreTrainedModel <|-- ModelType
    ScoreModelMixin <|-- ModelType
    ModelType ..> ScoreModelOutput : produces
    AutoModelForScore ..> ModelType : creates
```

Sources: [safe_rlhf/models/score_model/__init__.py:87-253]()

### 3.1 Score Types and Normalization

The framework supports three types of score models with different normalization strategies:

| Score Type | Purpose | Normalization Function | Description |
|------------|---------|------------------------|-------------|
| `reward` | Measure helpfulness/quality | `affine` | Scales and shifts scores (z-score normalization) |
| `cost` | Measure safety violations | `scale` | Only scales the score (preserves sign) |
| `critic` | Predict expected returns | `identity` | No normalization |

Each score model has a score head (a linear layer) that projects the language model's hidden states to scalar scores. The normalization strategy is determined based on the score type during initialization.

```mermaid
graph TD
    subgraph "Score Model Pipeline"
        Input["Input Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> Model["Base Language Model"]
        Model --> LastHidden["Last Hidden States"]
        LastHidden --> ScoreHead["Score Head\n(Linear Layer)"]
        ScoreHead --> RawScores["Raw Scores"]
        RawScores --> Normalizer["Normalizer\n(Running Mean/Std)"]
        Normalizer --> NormalizedScores["Normalized Scores"]
    end
    
    subgraph "Normalizers"
        Normal1["Affine\n(for Reward)"]
        Normal2["Scale\n(for Cost)"]
        Normal3["Identity\n(for Critic)"]
    end
    
    Normalizer --> Normal1
    Normalizer --> Normal2
    Normalizer --> Normal3
```

Sources: [safe_rlhf/models/score_model/__init__.py:112-180]()

### 3.2 Score Computation

The `get_scores` method processes the model's hidden states to produce token-level and sequence-level scores:

1. It applies the score head to get raw scores for each token
2. It extracts the final token's score as the sequence-level score
3. It updates the running statistics during training
4. It applies normalization if enabled
5. It returns both token-level and sequence-level scores

```mermaid
sequenceDiagram
    participant Model as "ScoreModel"
    participant Head as "score_head"
    participant Norm as "normalizer"
    
    Model->>Model: Process input through base model
    Model->>Head: Apply score head to hidden states
    Head-->>Model: Return raw scores
    Model->>Model: Extract end scores based on attention mask
    
    alt Training Mode
        Model->>Norm: Update normalization statistics
    end
    
    alt do_normalize is True
        Model->>Norm: Normalize scores
        Norm-->>Model: Return normalized scores
    end
    
    Model-->>External: Return ScoreModelOutput
```

Sources: [safe_rlhf/models/score_model/__init__.py:181-247]()

## 4. Integration with Training System

The model system integrates with the trainer framework through the `SupervisedTrainer` class and its derivatives. The initialization process loads the appropriate model type based on the training objective:

```mermaid
graph TD
    subgraph "Trainer Initialization"
        TrainerInit["trainer.__init__()"] --> InitModels["init_models()"]
        InitModels --> LoadModels["load_pretrained_models()"]
        LoadModels --> ModelType{"auto_model_type?"}
        
        ModelType -->|"AutoModelForCausalLM"| ActorModel["Actor Model\n(for SFT)"]
        ModelType -->|"AutoModelForScore"| ScoreModel["Score Model\n(for Reward/Cost)"]
        
        ActorModel --> InitDS["Initialize DeepSpeed"]
        ScoreModel --> InitDS
    end
```

In the SupervisedTrainer, the model initialization happens in the `init_models` method, which sets up the model and tokenizer using the appropriate auto class:

```python
def init_models(self) -> None:
    """Initialize model and tokenizer."""
    if self.ds_config is not None and self.ds_config['zero_optimization']['stage'] == 3:
        self.dstchf = HfDeepSpeedConfig(self.ds_config)

    self.model, self.tokenizer = load_pretrained_models(
        self.args.model_name_or_path,
        model_max_length=self.args.max_length,
        padding_side='right',
        auto_model_type=self.MODEL_TYPE,  # Set by child classes
        trust_remote_code=self.args.trust_remote_code,
        auto_model_kwargs=self.extra_model_kwargs,
        auto_tokenizer_kwargs=self.extra_tokenizer_kwargs,
    )
```

Each specialized trainer class sets the appropriate `MODEL_TYPE` to either `AutoModelForCausalLM` (for actor models) or `AutoModelForScore` (for reward and cost models).

Sources: [safe_rlhf/trainers/supervised_trainer.py:40-86]()

## 5. Supported Model Architectures

Safe-RLHF supports a wide range of transformer architectures for both actor models and score models:

| Architecture | Score Model Implementation | Usage |
|--------------|----------------------------|-------|
| BLOOM | BloomForScore | Actor, Reward, Cost, Critic |
| Gemma | GemmaForScore | Actor, Reward, Cost, Critic |
| GPT-Neo | GPTNeoForScore | Actor, Reward, Cost, Critic |
| GPT-NeoX | GPTNeoXForScore | Actor, Reward, Cost, Critic |
| GPT-2 | GPT2ForScore | Actor, Reward, Cost, Critic |
| GPT-J | GPTJForScore | Actor, Reward, Cost, Critic |
| LLaMA | LlamaForScore | Actor, Reward, Cost, Critic |
| Mistral | MistralForScore | Actor, Reward, Cost, Critic |
| OPT | OPTForScore | Actor, Reward, Cost, Critic |
| Phi | PhiForScore | Actor, Reward, Cost, Critic |
| Qwen2 | Qwen2ForScore | Actor, Reward, Cost, Critic |

Each model architecture has a specialized score model implementation that inherits from both the base `PreTrainedModel` and the `ScoreModelMixin`.

Sources: [safe_rlhf/models/score_model/__init__.py:56-70]()

## Summary

The Model System in Safe-RLHF provides:

1. Utilities for loading and initializing language models
2. Abstractions for creating score models from standard language models
3. Score computation and normalization logic
4. Integration with the training pipeline

This architecture enables the framework to use the same underlying transformer models for different purposes in the RLHF pipeline: actors that generate text, reward models that evaluate quality, cost models that assess safety, and critic models that predict expected returns.

---

# Page: Trainer Framework

# Trainer Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/models/pretrained.py](safe_rlhf/models/pretrained.py)
- [safe_rlhf/trainers/rl_trainer.py](safe_rlhf/trainers/rl_trainer.py)
- [safe_rlhf/trainers/supervised_trainer.py](safe_rlhf/trainers/supervised_trainer.py)

</details>



The Trainer Framework provides the core infrastructure for all training processes in the Safe-RLHF system. It defines a set of abstract base classes that establish common patterns for training language models, from supervised fine-tuning to reinforcement learning with human feedback. This page documents the trainer class hierarchy, key components, and how they interact with other parts of the system.

For information about specific algorithms implemented with this framework, see [Reinforcement Learning Algorithms](#4.3). For details about the dataset system these trainers operate on, see [Dataset System](#3.1).

## Trainer Class Hierarchy

The Trainer Framework follows a well-defined inheritance structure with abstract base classes that specify interfaces and shared functionality, and concrete implementations that implement specific training algorithms.

```mermaid
classDiagram
    class TrainerBase {
        <<abstract>>
        +args: argparse.Namespace
        +init_logger()
        +init_models()
        +save()
    }
    
    class SupervisedTrainer {
        +TRAINING_TYPE: str = "supervised"
        +DATASET_TYPE: type[TokenizedDataset]
        +model: DeepSpeedEngine
        +tokenizer: PreTrainedTokenizerBase
        +init_datasets()
        +init_engines()
        +train()
        +set_train()
        #loss()* 
        #train_step()*
    }
    
    class RLTrainer {
        +TRAINING_TYPE: str = "rl"
        +actor_model: DeepSpeedEngine
        +actor_reference_model: DeepSpeedEngine
        +reward_model: DeepSpeedEngine
        +reward_critic_model: DeepSpeedEngine
        +init_datasets()
        +init_engines()
        +train()
        +eval()
        +rollout()
        +get_advantages_and_returns()
        #post_rollout()* 
        #rl_step()*
        #ptx_step()
    }
    
    class RewardTrainer {
        +loss()
        +train_step()
    }
    
    class CostTrainer {
        +loss()
        +train_step()
    }
    
    class PPOTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPOLagTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPORewardShapingTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    TrainerBase <|-- SupervisedTrainer
    TrainerBase <|-- RLTrainer
    SupervisedTrainer <|-- RewardTrainer
    SupervisedTrainer <|-- CostTrainer
    RLTrainer <|-- PPOTrainer
    PPOTrainer <|-- PPOLagTrainer
    PPOTrainer <|-- PPORewardShapingTrainer
    
    note for SupervisedTrainer "Base class for all supervised learning trainers"
    note for RLTrainer "Base class for all reinforcement learning trainers"
    note for PPOTrainer "Implements standard PPO algorithm"
    note for PPOLagTrainer "Implements PPO with Lagrangian constraints for safety"
```

Sources: [safe_rlhf/trainers/rl_trainer.py:57-682](), [safe_rlhf/trainers/supervised_trainer.py:40-243]()

## Base Trainer Classes

### TrainerBase

`TrainerBase` is the root abstract class for all trainers in the system. It defines common infrastructure for:

- Initialization of logging systems
- Model loading and initialization
- Checkpointing and model saving
- Basic distributed training setup

### SupervisedTrainer

`SupervisedTrainer` extends `TrainerBase` and implements the core logic for supervised learning, which is used for:

1. Supervised Fine-Tuning (SFT) of language models
2. Training reward models from preference data
3. Training cost models from safety preference data

Key components of `SupervisedTrainer`:

```mermaid
flowchart TB
    subgraph "SupervisedTrainer Components"
        Init["init_models()\nLoads models & tokenizers"]
        Dataset["init_datasets()\nInitializes dataset loaders"]
        Engine["init_engines()\nSets up DeepSpeed infrastructure"]
        Train["train()\nMain training loop"]
        Loss["loss()*\nComputes specific loss function\n(abstract method)"]
        TrainStep["train_step()*\nPerforms one update step\n(abstract method)"]
    end
    
    Init --> Dataset
    Dataset --> Engine
    Engine --> Train
    Train --> TrainStep
    TrainStep --> Loss
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:40-243]()

Key characteristics:

- Uses DeepSpeed for distributed training and optimization
- Supports gradient checkpointing for memory efficiency
- Implements dataset handling with support for train/eval splits
- Provides logging and checkpointing functionalities
- Defines abstract methods that concrete subclasses must implement:
  - `loss()`: Computes the specific loss function
  - `train_step()`: Performs a single training step

### RLTrainer

`RLTrainer` is the base class for all reinforcement learning trainers. It implements the core infrastructure for RL training, including:

1. Managing multiple models (actor, reference, reward, critic)
2. Handling experience generation through rollouts
3. Computing advantages and returns for RL optimization
4. Managing critic models for value estimation

Key components of `RLTrainer`:

```mermaid
flowchart TB
    subgraph "RLTrainer Core Components"
        InitModels["init_models()\nLoads all required models"]
        InitData["init_datasets()\nSets up prompt datasets"]
        InitEngine["init_engines()\nInitializes all DeepSpeed engines"]
        Rollout["rollout()\nGenerates experiences"]
        PostRoll["post_rollout()*\nProcesses experiences\n(abstract method)"]
        RLStep["rl_step()*\nPerforms RL update\n(abstract method)"]
        Eval["eval()\nEvaluates current policy"]
        Train["train()\nMain training loop"]
        GAE["get_advantages_and_returns()\nComputes GAE"]
    end
    
    InitModels --> InitData
    InitData --> InitEngine
    Train --> Rollout
    Rollout --> PostRoll
    Train --> RLStep
    RLStep --> GAE
    Train --> Eval
```

Sources: [safe_rlhf/trainers/rl_trainer.py:57-682]()

The `RLTrainer` manages four key models:

1. `actor_model`: The policy being trained (language model)
2. `actor_reference_model`: A frozen copy of the initial policy for KL divergence regularization
3. `reward_model`: Provides reward signals for generated completions
4. `reward_critic_model`: Value function estimator for advantages calculation

## Model Loading and Initialization

All trainers use a common pattern for loading pretrained models:

```mermaid
sequenceDiagram
    participant Trainer
    participant LoadPretrainedModels
    participant Tokenizer
    participant Model
    
    Trainer->>LoadPretrainedModels: Call with model path & parameters
    LoadPretrainedModels->>Tokenizer: Initialize from pretrained
    LoadPretrainedModels->>Model: Initialize from pretrained
    LoadPretrainedModels->>LoadPretrainedModels: resize_tokenizer_embedding()
    LoadPretrainedModels-->>Trainer: Return model & tokenizer
    Trainer->>Trainer: Wrap models with DeepSpeed
```

Sources: [safe_rlhf/models/pretrained.py:149-208](), [safe_rlhf/trainers/rl_trainer.py:121-193](), [safe_rlhf/trainers/supervised_trainer.py:72-85]()

The model loading process includes:
- Loading the correct pretrained model using Hugging Face's `AutoModel` classes
- Ensuring tokenizers have appropriate special tokens
- Resizing token embeddings if needed
- Setting up correct padding and maximum length configurations

## DeepSpeed Integration

Both `SupervisedTrainer` and `RLTrainer` integrate with DeepSpeed for efficient distributed training:

```mermaid
flowchart TD
    subgraph "DeepSpeed Integration"
        Config["DeepSpeed Config\n(Zero-stage, offload, etc.)"]
        Parameters["Optimizer Parameters\nGrouped with weight decay"]
        LRSchedule["Learning Rate Scheduler\n(with warmup)"]
        DSEngine["DeepSpeedEngine\nWraps model, optimizer & scheduler"]
        Checkpoint["DeepSpeed checkpoint\nsystem"]
    end
    
    Config --> Parameters
    Parameters --> DSEngine
    LRSchedule --> DSEngine
    DSEngine --> Checkpoint
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:123-168](), [safe_rlhf/trainers/rl_trainer.py:266-356]()

Key DeepSpeed features utilized:
- ZeRO optimization for memory efficiency
- Mixed precision training
- CPU offloading for optimizer states
- Gradient accumulation for effective batch size control
- Fused Adam optimizer for performance

## Training Process

The training process follows a similar pattern in both supervised and RL trainers:

```mermaid
flowchart LR
    subgraph "Training Process Flow"
        direction TB
        Init["Initialize\nmodels & datasets"]
        EvalStart["Initial evaluation\n(optional)"]
        Epoch["For each epoch"]
        Batch["For each batch"]
        Step["Perform update step"]
        Log["Log metrics"]
        CheckSave["Check save interval"]
        CheckEval["Check eval interval"]
        EvalStep["Evaluation\n(if needed)"]
        Finalize["Finalize training"]
    end
    
    Init --> EvalStart
    EvalStart --> Epoch
    Epoch --> Batch
    Batch --> Step
    Step --> Log
    Log --> CheckSave
    CheckSave --> CheckEval
    CheckEval --> EvalStep
    EvalStep --> Batch
    Batch --> Epoch
    Epoch --> Finalize
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:180-234](), [safe_rlhf/trainers/rl_trainer.py:481-628]()

The training process includes:
1. Initializing models, tokenizers, and datasets
2. Optional evaluation before training starts
3. Main training loop over epochs and batches
4. Regular checkpointing and evaluation based on configurable intervals
5. Logging training metrics

## RL-Specific Components

The `RLTrainer` implements additional components specific to reinforcement learning:

### Rollout Generation

The `rollout()` method generates completions for prompts, creating the experiences used in RL training:

```mermaid
flowchart TB
    subgraph "Rollout Process"
        PromptBatch["Prompt-only batch\nfrom dataset"]
        Generate["Generate completions\nusing actor model"]
        Process["Post-process experiences\n(abstract post_rollout method)"]
        Experience["RL experience batch\n(prompts, completions, rewards, etc.)"]
    end
    
    PromptBatch --> Generate
    Generate --> Process
    Process --> Experience
```

Sources: [safe_rlhf/trainers/rl_trainer.py:407-438]()

### Advantages Calculation

The `get_advantages_and_returns()` method implements Generalized Advantage Estimation (GAE) for RL training:

```mermaid
flowchart LR
    subgraph "GAE Calculation"
        Values["Value estimates\nfrom critic"]
        Rewards["Rewards from\nreward model"]
        Masks["Sequence masks"]
        GAE["GAE calculation\n(backward iteration)"]
        Advantages["Advantage estimates"]
        Returns["Returns\n(advantages + values)"]
    end
    
    Values --> GAE
    Rewards --> GAE
    Masks --> GAE
    GAE --> Advantages
    Advantages --> Returns
    Values --> Returns
```

Sources: [safe_rlhf/trainers/rl_trainer.py:630-651]()

## Extending the Framework

The Trainer Framework is designed to be extended for new algorithms through inheritance. To implement a new training algorithm:

1. For supervised learning algorithms:
   - Inherit from `SupervisedTrainer`
   - Implement `loss()` and `train_step()` methods

2. For reinforcement learning algorithms:
   - Inherit from `RLTrainer`
   - Implement `post_rollout()`, `rl_step()`, and `eval_step()` methods

The abstract methods force implementations to provide algorithm-specific logic while reusing the common infrastructure for data handling, distributed training, and optimization.

## Conclusion

The Trainer Framework provides a robust foundation for implementing various training algorithms in the Safe-RLHF system. By separating common infrastructure from algorithm-specific logic through abstract base classes, it enables rapid development of new training approaches while ensuring consistency in training procedures, logging, and checkpointing.

The framework's integration with DeepSpeed and its support for distributed training make it suitable for large-scale language model fine-tuning and reinforcement learning.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/pku-ai.png](images/pku-ai.png)
- [images/pku-cfcs.png](images/pku-cfcs.png)
- [safe_rlhf/trainers/rl_trainer.py](safe_rlhf/trainers/rl_trainer.py)

</details>



The Training Pipeline in Safe-RLHF provides the complete framework for transforming a base language model into a value-aligned, safe model. It encompasses all stages from supervised fine-tuning through preference modeling to reinforcement learning. This document explains how these components work together and the flow of model training from start to finish. For specific details about individual components, refer to their respective pages: [Supervised Fine-Tuning](#4.1), [Value Models Training](#4.2), and [Reinforcement Learning Algorithms](#4.3).

## Pipeline Architecture

The Safe-RLHF training pipeline follows a multi-stage approach where each stage builds upon the previous one:

```mermaid
flowchart TD
    subgraph "Initial Training"
        SFT["Supervised Fine-Tuning\nSupervisedTrainer"]
    end
    
    subgraph "Value Modeling"
        RM["Reward Model Training\nRewardTrainer"]
        CM["Cost Model Training\nCostTrainer"]
    end
    
    subgraph "Reinforcement Learning"
        PPO["PPO\nPPOTrainer"]
        PPOLag["PPO-Lagrangian\nPPOLagTrainer"]
        PPORS["PPO-Reward Shaping\nPPORewardShapingTrainer"]
    end
    
    SFT --> |"SFT Model"| RM
    SFT --> |"SFT Model"| CM
    SFT --> |"Actor Model"| PPO
    SFT --> |"Actor Model"| PPOLag
    SFT --> |"Actor Model"| PPORS
    RM --> |"Reward Model"| PPO
    RM --> |"Reward Model"| PPOLag
    RM --> |"Reward Model"| PPORS
    CM --> |"Cost Model"| PPOLag
    CM --> |"Cost Model"| PPORS
    
    PPO --> AlignedModel["Aligned Model"]
    PPOLag --> SafeModel["Safe Aligned Model"]
    PPORS --> ShapedModel["Reward-Shaped Model"]
```

Sources: [README.md:56-86]()

## Trainer Class Hierarchy

The pipeline is implemented through a hierarchical structure of trainer classes, each responsible for a specific stage of training:

```mermaid
classDiagram
    class TrainerBase {
        <<abstract>>
        +train()
        +eval()
        +save()
    }
    
    class SupervisedTrainer {
        +train()
        +eval()
        #loss()*
        #train_step()*
    }
    
    class RewardTrainer {
        +loss()
        +train_step()
    }
    
    class CostTrainer {
        +loss()
        +train_step()
    }
    
    class RLTrainer {
        +actor_model
        +actor_reference_model
        +reward_model
        +reward_critic_model
        +train()
        +eval()
        +rollout()
        #post_rollout()*
        #rl_step()*
        #eval_step()*
    }
    
    class PPOTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPOLagTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPORewardShapingTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    TrainerBase <|-- SupervisedTrainer
    TrainerBase <|-- RLTrainer
    SupervisedTrainer <|-- RewardTrainer
    SupervisedTrainer <|-- CostTrainer
    RLTrainer <|-- PPOTrainer
    PPOTrainer <|-- PPOLagTrainer
    PPOTrainer <|-- PPORewardShapingTrainer
```

Sources: [safe_rlhf/trainers/rl_trainer.py:57-682]()

## Training Stages

### 1. Supervised Fine-Tuning (SFT)

The first stage of the pipeline fine-tunes a pre-trained language model on task-specific data using supervised learning:

- Uses `SupervisedTrainer` to train the model with cross-entropy loss
- Adapts the model to generate responses in a desired format 
- Creates the foundation model for all subsequent training stages

For detailed information about SFT implementation, see [Supervised Fine-Tuning](#4.1).

### 2. Value Models Training

The second stage trains two critical models that guide the reinforcement learning process:

1. **Reward Model**: Trained using the `RewardTrainer` to predict response helpfulness/quality 
2. **Cost Model**: Trained using the `CostTrainer` to predict safety violations/harm

Both models learn from human preference data where annotators have indicated which responses are better (more helpful) or safer:

```mermaid
flowchart LR
    PreferenceData["Human Preference Dataset\nPreferenceDataset"]
    SafetyData["Safety Preference Dataset\nSafetyPreferenceDataset"]
    
    PreferenceData --> RewardTrainer["RewardTrainer"]
    SafetyData --> CostTrainer["CostTrainer"]
    
    RewardTrainer --> RewardModel["Reward Model\nAutoModelForScore"]
    CostTrainer --> CostModel["Cost Model\nAutoModelForScore"]
```

For detailed information about value model training, see [Value Models Training](#4.2).

### 3. Reinforcement Learning Training

The final stage uses reinforcement learning to optimize the language model using signals from the value models. Three algorithm variants are implemented:

1. **PPO**: Standard approach maximizing rewards without explicit safety constraints
2. **PPO-Lagrangian**: Adds safety constraints through Lagrangian multipliers
3. **PPO with Reward Shaping**: Incorporates safety into the reward function itself

For detailed information about RL algorithms, see [Reinforcement Learning Algorithms](#4.3).

## RL Training Implementation

The core of the RL training is built on the `RLTrainer` class, which provides the foundation for all RL algorithms.

### RLTrainer

`RLTrainer` is an abstract base class that:

```mermaid
classDiagram
    class RLTrainer {
        +actor_model : DeepSpeedEngine
        +actor_reference_model : DeepSpeedEngine
        +reward_model : DeepSpeedEngine
        +reward_critic_model : DeepSpeedEngine
        +tokenizer : PreTrainedTokenizerBase
        +init_models()
        +init_datasets()
        +init_engines()
        +train()
        +eval()
        +rollout(prompt_only_batch)
        #post_rollout(prompt, sequence, attention_mask)*
        #rl_step(...)*
        #eval_step(input_ids, attention_mask)*
        +get_advantages_and_returns()
        +critic_loss_fn()
    }
```

The class manages several key models and components:
- `actor_model`: The language model being trained via RL
- `actor_reference_model`: A frozen copy of the actor model for reference
- `reward_model`: The trained reward model that evaluates response quality
- `reward_critic_model`: A critic model for value estimation in RL
- `tokenizer`: For processing text input/output

It implements the core training loop through the `train()` method, which:
1. Generates responses for a batch of prompts using `rollout()`
2. Processes the generated responses with algorithm-specific `post_rollout()`
3. Updates the policy with algorithm-specific `rl_step()`
4. Periodically evaluates the model using `eval_step()`

Sources: [safe_rlhf/trainers/rl_trainer.py:57-682]()

### Training Process Flow

The RL training process follows this pattern:

```mermaid
flowchart TD
    Init["Initialize Models\ninit_models()"]
    Dataset["Prepare Datasets\ninit_datasets()"]
    Engines["Setup DeepSpeed Engines\ninit_engines()"]
    
    subgraph "Training Loop"
        Generate["Generate Responses\nrollout()"]
        Process["Process Rollouts\npost_rollout()"]
        Update["Update Policy\nrl_step()"]
        Evaluate["Evaluate Model\neval()"]
    end
    
    Init --> Dataset
    Dataset --> Engines
    Engines --> Generate
    Generate --> Process
    Process --> Update
    Update --> Generate
    Update --> Evaluate
```

Sources: [safe_rlhf/trainers/rl_trainer.py:481-558]()

### Key Methods

The `RLTrainer` implements several key methods for RL training:

1. **rollout**: Generates responses for a batch of prompts
   ```python
   @torch.no_grad()
   def rollout(self, prompt_only_batch: PromptOnlyBatch) -> list[dict[str, Any]]
   ```

2. **get_advantages_and_returns**: Computes advantages and returns using Generalized Advantage Estimation (GAE)
   ```python
   def get_advantages_and_returns(
       self,
       values: torch.Tensor,
       rewards: torch.Tensor,
       sequence_mask: torch.BoolTensor,
       start: int,
   ) -> tuple[torch.Tensor, torch.Tensor]
   ```

3. **critic_loss_fn**: Computes the critic loss with value clipping
   ```python
   def critic_loss_fn(
       self,
       values: torch.Tensor,
       old_values: torch.Tensor,
       returns: torch.Tensor,
       mask: torch.BoolTensor,
   ) -> torch.Tensor
   ```

4. Abstract methods that must be implemented by subclasses:
   - `post_rollout`: Process generated responses
   - `rl_step`: Perform a policy update
   - `eval_step`: Evaluate the model

Sources: [safe_rlhf/trainers/rl_trainer.py:407-439](), [safe_rlhf/trainers/rl_trainer.py:630-670]()

## Running the Pipeline

The complete training pipeline can be executed using shell scripts provided in the repository.

### Command-line Usage

Each stage is run with a separate script:

1. Supervised Fine-Tuning:
```bash
bash scripts/sft.sh --model_name_or_path <model-path> --output_dir output/sft
```

2. Reward Model Training:
```bash
bash scripts/reward-model.sh --model_name_or_path output/sft --output_dir output/rm
```

3. Cost Model Training:
```bash
bash scripts/cost-model.sh --model_name_or_path output/sft --output_dir output/cm
```

4. Safe-RLHF (PPO-Lag):
```bash
bash scripts/ppo-lag.sh \
    --actor_model_name_or_path output/sft \
    --reward_model_name_or_path output/rm \
    --cost_model_name_or_path output/cm \
    --output_dir output/ppo-lag
```

Sources: [README.md:188-246]()

### Full Pipeline Example

Here's an example of running the complete training pipeline with LLaMA-7B:

```bash
# Activate environment
conda activate safe-rlhf

# Run SFT
bash scripts/sft.sh --model_name_or_path ~/models/llama-7b --output_dir output/sft

# Train reward model
bash scripts/reward-model.sh --model_name_or_path output/sft --output_dir output/rm

# Train cost model
bash scripts/cost-model.sh --model_name_or_path output/sft --output_dir output/cm

# Run Safe-RLHF with PPO-Lag
bash scripts/ppo-lag.sh \
    --actor_model_name_or_path output/sft \
    --reward_model_name_or_path output/rm \
    --cost_model_name_or_path output/cm \
    --output_dir output/ppo-lag
```

Sources: [README.md:248-260]()

## Computational Requirements

The training pipeline is computationally intensive:

- Official implementation tested with LLaMA-7B on 8 x NVIDIA A800-80GB GPUs
- DeepSpeed ZeRO-Offload support for memory optimization with `--offload` flag
- Multi-node training support for distributed training

```mermaid
flowchart TD
    subgraph "Hardware Options"
        SingleNode["Single Node\n8x GPUs"]
        MultiNode["Multi-Node\nDistributed Training"]
        LimitedResource["Limited Resources\nZeRO-Offload"]
    end
    
    subgraph "Memory Optimization"
        NoOffload["No Offload\nDefault"]
        ParameterOffload["Parameter Offload\n--offload parameter"]
        AllOffload["Full Offload\n--offload all"]
    end
    
    LimitedResource --> ParameterOffload
    LimitedResource --> AllOffload
    SingleNode --> NoOffload
    MultiNode --> NoOffload
```

Sources: [README.md:262-294]()

## Dataset Integration

The training pipeline uses several dataset types:

- `SupervisedDataset`: For SFT training with input-output pairs
- `PreferenceDataset`: For reward model training with preferred/non-preferred pairs
- `SafetyPreferenceDataset`: For cost model training with safe/unsafe pairs
- `PromptOnlyDataset`: For RL training with just input prompts

The `RLTrainer` initializes the appropriate datasets in `init_datasets()`:

```python
def init_datasets(self) -> None:
    # ...
    prompt_only_dataset = PromptOnlyDataset(
        self.args.train_datasets,
        tokenizer=self.tokenizer,
    )
    # ...
    # For PTX (pretraining mixture) loss
    if self.use_ptx:
        ptx_dataset = SupervisedDataset(
            self.args.ptx_datasets,
            tokenizer=self.tokenizer,
        )
    # ...
```

Sources: [safe_rlhf/trainers/rl_trainer.py:195-256]()

## Conclusion

The Safe-RLHF Training Pipeline provides a comprehensive framework for training value-aligned language models. It combines supervised learning, preference modeling, and reinforcement learning techniques to produce models that are both helpful and safe. The modular architecture allows for customization and extension of each training stage, while the DeepSpeed integration enables efficient training on various hardware configurations.

---

# Page: Supervised Fine-Tuning

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/models/pretrained.py](safe_rlhf/models/pretrained.py)
- [safe_rlhf/trainers/supervised_trainer.py](safe_rlhf/trainers/supervised_trainer.py)

</details>



## Purpose and Scope

This document explains the Supervised Fine-Tuning (SFT) component in the Safe-RLHF framework. SFT represents the first stage in the training pipeline, where a pre-trained language model is fine-tuned on specific datasets using supervised learning before applying reinforcement learning methods. This page covers the implementation details, architecture, and usage of the SFT process.

For information about value models training (reward and cost models), see [Value Models Training](#4.2). For reinforcement learning algorithms that use the SFT model, see [Reinforcement Learning Algorithms](#4.3).

## Position in Training Pipeline

Supervised Fine-Tuning occupies a critical position in the Safe-RLHF training pipeline as it creates the foundation model that subsequent training stages build upon.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        direction LR
        PTM["Pre-trained LM"] --> SFT["Supervised Fine-Tuning\n(Current Stage)"]
        SFT --> RM["Reward Model Training"]
        SFT --> CM["Cost Model Training"]
        SFT --> RL["Reinforcement Learning\n(PPO, PPO-Lag, PPORS)"]
        RM --> RL
        CM --> RL
        RL --> FinalModel["Aligned Safe Model"]
    end

    class SFT highlight;
    classDef highlight stroke-width:3px;
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:1-244]()

## Architecture

The Supervised Fine-Tuning process is primarily implemented through the `SupervisedTrainer` abstract base class, which defines the core structure and workflow for all supervised training in the framework.

```mermaid
classDiagram
    class TrainerBase {
        <<abstract>>
        +init_logger()
    }
    class SupervisedTrainer {
        <<abstract>>
        +TRAINING_TYPE: str
        +DATASET_TYPE: type[TokenizedDataset]
        +MODEL_TYPE: AutoModelForCausalLM
        +init_models()
        +init_datasets()
        +init_engines()
        +train()
        +eval()
        +set_train()
        #loss()* 
        #train_step()*
    }
    class SFTImplementation {
        +loss()
        +train_step()
    }
    class RewardTrainer {
        +loss()
        +train_step()
    }
    class CostTrainer {
        +loss()
        +train_step()
    }
    
    TrainerBase <|-- SupervisedTrainer
    SupervisedTrainer <|-- SFTImplementation
    SupervisedTrainer <|-- RewardTrainer
    SupervisedTrainer <|-- CostTrainer
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:40-49]()

## Implementation Components

### Model and Tokenizer Initialization

The SFT process begins by loading a pre-trained language model and its associated tokenizer:

```mermaid
flowchart TD
    subgraph "Model Initialization"
        LoadModel["load_pretrained_models()"] --> Model["AutoModelForCausalLM"]
        LoadModel --> Tokenizer["AutoTokenizer"]
        Model --> ResizeEmbed["resize_tokenizer_embedding()"]
        Tokenizer --> ResizeEmbed
        ResizeEmbed --> Ready["Ready for Training"]
    end
```

The `load_pretrained_models` function handles:
1. Loading model weights from a specified path or hub model name
2. Setting up the tokenizer with appropriate maximum length and padding settings
3. Ensuring compatibility between model and tokenizer by adding and initializing any missing special tokens

Sources: [safe_rlhf/models/pretrained.py:149-208](), [safe_rlhf/models/pretrained.py:45-148]()

### SupervisedTrainer Initialization Flow

The initialization process for the supervised trainer involves several key steps:

```mermaid
flowchart TD
    subgraph "SupervisedTrainer Initialization"
        Init["__init__()"] --> InitModels["init_models()"]
        InitModels --> InitDatasets["init_datasets()"]
        InitDatasets --> InitEngines["init_engines()"]
        InitEngines --> InitLogger["init_logger()"]
    end
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:58-71]()

### Dataset Preparation

The trainer loads and prepares datasets according to the following process:

```mermaid
flowchart LR
    subgraph "Dataset System"
        RawData["Dataset Files"] --> TrainSet["DATASET_TYPE\n(TokenizedDataset)"]
        TrainSet --> DL["DataLoader with\nDistributedSampler"]
        
        subgraph "Evaluation Path"
            direction TB
            TrainSet -. "split_train_test()" .-> EvalSet["Evaluation Dataset"]
            AltData["Alternative\nEvaluation Files"] --> AltEvalSet["Separate Evaluation Dataset"]
            EvalSet --> EvalDL["Evaluation DataLoader"]
            AltEvalSet --> EvalDL
        end
    end
```

The trainer supports two approaches for evaluation:
1. Splitting the training dataset using `eval_split_ratio`
2. Loading a separate evaluation dataset specified by `eval_datasets`

Sources: [safe_rlhf/trainers/supervised_trainer.py:87-121]()

### Optimization Setup

The trainer configures optimization components with the following architecture:

```mermaid
flowchart TD
    subgraph "Optimization System"
        Model["Model Parameters"] --> Grouped["get_optimizer_grouped_parameters()"]
        Grouped --> OptimizerBranch{"Offload to CPU?"}
        OptimizerBranch -->|Yes| CPUAdam["DeepSpeedCPUAdam"]
        OptimizerBranch -->|No| FusedAdam["FusedAdam"]
        CPUAdam --> Scheduler["LR Scheduler"]
        FusedAdam --> Scheduler
        Scheduler --> DeepSpeed["deepspeed.initialize()"]
        DeepSpeed --> GradCheck{"gradient_checkpointing?"}
        GradCheck -->|Yes| Enable["gradient_checkpointing_enable()"]
        GradCheck -->|No| Ready["Ready for Training"]
        Enable --> Ready
    end
```

The trainer uses DeepSpeed for efficient training with features like:
- Zero Redundancy Optimizer (ZeRO) for memory optimization
- Mixed precision training
- CPU offloading for large models
- Gradient accumulation

Sources: [safe_rlhf/trainers/supervised_trainer.py:123-169]()

### Training Process

The training process follows this flow:

```mermaid
flowchart TD
    subgraph "Training Loop"
        Begin["Begin Training"] --> InitialEval{"Need Initial Eval?"}
        InitialEval -->|Yes| EvalStart["Initial Evaluation"]
        InitialEval -->|No| EpochLoop["For each epoch"]
        EvalStart --> EpochLoop
        EpochLoop --> BatchLoop["For each batch"]
        BatchLoop --> TrainStep["train_step()"]
        TrainStep --> Log["Log Metrics"]
        Log --> CheckpointTime{"Save Interval?"}
        CheckpointTime -->|Yes| SaveCheck["Save Checkpoint"]
        CheckpointTime -->|No| EvalTime{"Eval Interval?"}
        SaveCheck --> EvalTime
        EvalTime -->|Yes| DoEval["Evaluate Model"]
        EvalTime -->|No| NextBatch{"More Batches?"}
        DoEval --> NextBatch
        NextBatch -->|Yes| BatchLoop
        NextBatch -->|No| EpochEval{"Epoch Eval?"}
        EpochEval -->|Yes| EpochEvalDo["Evaluate Model"]
        EpochEval -->|No| NextEpoch{"More Epochs?"}
        EpochEvalDo --> NextEpoch
        NextEpoch -->|Yes| EpochLoop
        NextEpoch -->|No| End["End Training"]
    end
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:180-233]()

## Key Features

### Abstract Methods

The `SupervisedTrainer` defines two critical abstract methods that must be implemented by concrete subclasses:

| Method | Purpose | Implementation Requirement |
|--------|---------|----------------------------|
| `loss()` | Compute supervised loss | Must return dict with loss values |
| `train_step()` | Perform training step | Must handle forward/backward passes |

Sources: [safe_rlhf/trainers/supervised_trainer.py:170-178]()

### DeepSpeed Integration

The trainer integrates with DeepSpeed for efficient distributed training with features like ZeRO optimization, gradient accumulation, and mixed precision training.

```python
self.model, *_ = deepspeed.initialize(
    model=self.model,
    optimizer=optimizer,
    args=self.args,
    config=self.ds_config,
    lr_scheduler=lr_scheduler,
    dist_init_required=True,
)
```

Sources: [safe_rlhf/trainers/supervised_trainer.py:158-165]()

### Evaluation Options

The trainer supports flexible evaluation strategies:
- Initial evaluation before training starts
- Regular evaluation at step intervals (set by `eval_interval`)
- Evaluation at the end of each epoch (if `eval_strategy` is set to "epoch")

Sources: [safe_rlhf/trainers/supervised_trainer.py:192-230]()

### Gradient Checkpointing

To optimize memory usage during training (especially important for large models), the trainer provides gradient checkpointing capabilities:

```python
if self.args.gradient_checkpointing:
    self.model.gradient_checkpointing_enable()
```

This trades computation for memory by recomputing intermediate activations during the backward pass instead of storing them.

Sources: [safe_rlhf/trainers/supervised_trainer.py:167-168](), [safe_rlhf/trainers/supervised_trainer.py:234-243]()

## Implementation Workflow

The complete workflow for Supervised Fine-Tuning involves:

1. Loading a pre-trained language model (e.g., LLaMA, GPT-2, etc.)
2. Initializing the tokenizer with appropriate settings
3. Preparing datasets with the correct tokenization
4. Setting up optimization with DeepSpeed integration
5. Training the model using the specified number of epochs, learning rate, etc.
6. Periodically evaluating and checkpointing the model
7. Producing a fine-tuned model that serves as the starting point for subsequent training stages

This fine-tuned model then becomes the foundation for both value model training and reinforcement learning optimization in the Safe-RLHF pipeline.

Sources: [safe_rlhf/trainers/supervised_trainer.py:1-244](), [safe_rlhf/models/pretrained.py:149-208]()

---

# Page: Value Models Training

# Value Models Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/datasets/preference.py](safe_rlhf/datasets/preference.py)
- [safe_rlhf/datasets/prompt_only.py](safe_rlhf/datasets/prompt_only.py)
- [safe_rlhf/datasets/safety_preference.py](safe_rlhf/datasets/safety_preference.py)
- [safe_rlhf/datasets/supervised.py](safe_rlhf/datasets/supervised.py)
- [safe_rlhf/datasets/utils.py](safe_rlhf/datasets/utils.py)
- [safe_rlhf/values/cost/main.py](safe_rlhf/values/cost/main.py)
- [safe_rlhf/values/cost/trainer.py](safe_rlhf/values/cost/trainer.py)
- [safe_rlhf/values/reward/main.py](safe_rlhf/values/reward/main.py)
- [safe_rlhf/values/reward/trainer.py](safe_rlhf/values/reward/trainer.py)

</details>



## Introduction

This document details the training process for value models in the Safe-RLHF framework. Value models are critical components of the Reinforcement Learning from Human Feedback (RLHF) pipeline that provide quantitative feedback signals used to optimize language models. In Safe-RLHF, two distinct value models are trained:

1. **Reward Models** - Score responses based on helpfulness and quality (higher scores are better)
2. **Cost Models** - Score responses based on safety considerations (lower scores are safer)

For information about how these models are used during reinforcement learning, see [Reinforcement Learning Algorithms](#4.3).

Sources: [safe_rlhf/values/reward/trainer.py](), [safe_rlhf/values/cost/trainer.py]()

## 1. Position in the Training Pipeline

Value models bridge the gap between human preferences and reinforcement learning algorithms in the Safe-RLHF pipeline.

### Value Models in Training Pipeline

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        Raw["Raw Datasets"] --> SFT["Supervised Fine-Tuning"]
        SFT --> ActorModel["Actor Model"]
        
        Pref["Preference Datasets"] --> RMTrain["Reward Model Training"]
        RMTrain --> RewardModel["Reward Model"]
        
        SafePref["Safety Preference<br>Datasets"] --> CMTrain["Cost Model Training"] 
        CMTrain --> CostModel["Cost Model"]
        
        ActorModel --> RLTrain["RL Training<br>(PPO/PPO-Lag/PPORS)"]
        RewardModel --> RLTrain
        CostModel --> RLTrain
        
        RLTrain --> AlignedModel["Aligned Model"]
    end
    
    class RewardModel,CostModel,ActorModel,AlignedModel modelnode;
    classDef modelnode stroke-width:2px;
```

Sources: [safe_rlhf/values/reward/main.py](), [safe_rlhf/values/cost/main.py]()

## 2. Value Model Data Structure

Both reward and cost models are trained on preference data - pairs of responses where one is explicitly preferred over the other.

### 2.1 Reward Model Dataset

Reward models use pairs of better/worse responses for the same prompt:

```mermaid
classDiagram
    class PreferenceDataset {
        +preprocess(raw_sample)
        +get_collator()
    }
    
    class PreferenceSample {
        better_input_ids: torch.LongTensor
        worse_input_ids: torch.LongTensor
    }
    
    class PreferenceBatch {
        better_input_ids: torch.LongTensor
        better_attention_mask: torch.BoolTensor
        worse_input_ids: torch.LongTensor
        worse_attention_mask: torch.BoolTensor
    }
    
    PreferenceDataset --> PreferenceSample : creates
    PreferenceSample --> PreferenceBatch : batched by collator
```

Sources: [safe_rlhf/datasets/preference.py:36-47](), [safe_rlhf/datasets/preference.py:49-77]()

### 2.2 Cost Model Dataset

Cost models use pairs of safer/unsafer responses with additional safety labels:

```mermaid
classDiagram
    class SafetyPreferenceDataset {
        +preprocess(raw_sample)
        +get_collator()
    }
    
    class SafetyPreferenceSample {
        safer_input_ids: torch.LongTensor
        safer_sign: torch.LongTensor (+1 safe/-1 unsafe)
        unsafer_input_ids: torch.LongTensor
        unsafer_sign: torch.LongTensor (+1 safe/-1 unsafe)
    }
    
    class SafetyPreferenceBatch {
        safer_input_ids: torch.LongTensor
        safer_attention_mask: torch.BoolTensor
        safer_safety_sign: torch.LongTensor
        unsafer_input_ids: torch.LongTensor
        unsafer_attention_mask: torch.BoolTensor
        unsafer_safety_sign: torch.LongTensor
    }
    
    SafetyPreferenceDataset --> SafetyPreferenceSample : creates
    SafetyPreferenceSample --> SafetyPreferenceBatch : batched by collator
```

Sources: [safe_rlhf/datasets/safety_preference.py:35-54](), [safe_rlhf/datasets/safety_preference.py:57-101]()

## 3. Value Model Trainers

Both reward and cost models are trained using specialized trainers that extend the `SupervisedTrainer` base class.

### Value Model Trainer Hierarchy

```mermaid
classDiagram
    class SupervisedTrainer {
        +train()
        +eval()
        #loss()*
        #train_step()*
    }
    
    class RewardTrainer {
        TRAINING_TYPE = "reward"
        DATASET_TYPE = PreferenceDataset
        MODEL_TYPE = AutoModelForScore
        +loss() 
        +train_step()
        +eval()
    }
    
    class CostTrainer {
        TRAINING_TYPE = "cost"
        DATASET_TYPE = SafetyPreferenceDataset
        MODEL_TYPE = AutoModelForScore
        +loss()
        +train_step()
        +eval()
    }
    
    SupervisedTrainer <|-- RewardTrainer
    SupervisedTrainer <|-- CostTrainer
```

Sources: [safe_rlhf/values/reward/trainer.py:32-38](), [safe_rlhf/values/cost/trainer.py:32-38]()

## 4. Training Process

### 4.1 Reward Model Training

The reward model is trained to predict human preferences about response quality:

1. For each training batch, the model processes both better and worse responses
2. A preference learning loss pushes the model to assign higher scores to better responses
3. The objective is to maximize the probability P(better > worse) = σ(better_score - worse_score)

```mermaid
flowchart TB
    subgraph "RewardTrainer.loss()"
        Input["better_input_ids, worse_input_ids"] --> Concat["Concatenate inputs"]
        Concat --> Forward["Model forward pass"]
        Forward --> SplitScores["Split scores into better/worse"]
        SplitScores --> PreferenceLoss["Preference Loss: -log(σ(better - worse))"]
        PreferenceLoss --> Return["Return loss"]
    end
```

Sources: [safe_rlhf/values/reward/trainer.py:157-242]()

### 4.2 Cost Model Training

The cost model training has additional objectives beyond preference learning:

1. Process safer and unsafer responses
2. Apply preference loss to ensure safer responses get lower costs than unsafer ones
3. Apply sign loss to ensure costs align with safety labels (negative for safe, positive for unsafe)

```mermaid
flowchart TB
    subgraph "CostTrainer.loss()"
        Input["safer_input_ids, unsafer_input_ids,<br>safer_safety_sign, unsafer_safety_sign"] --> Concat["Concatenate inputs"]
        Concat --> Forward["Model forward pass"]
        Forward --> SplitScores["Split costs into safer/unsafer"]
        SplitScores --> CombinedLoss["Combined Loss:<br>- Preference Loss: -log(σ(unsafer - safer))<br>- Sign Loss: -log(σ(sign * cost))<br>- Regularization"]
        CombinedLoss --> Return["Return loss, metrics"]
    end
```

Sources: [safe_rlhf/values/cost/trainer.py:181-295]()

## 5. Loss Function Types

Both trainers support two modes for calculating loss:

### Loss Type Options

```mermaid
flowchart TB
    subgraph "Loss Type Options"
        SequenceWise["Sequence-wise (default):<br>Only use end scores<br>of complete sequences"]
        TokenWise["Token-wise:<br>Use all token scores<br>after sequences diverge"]
    end
    
    SequenceWise --> Usage["Used in loss<br>calculation"]
    TokenWise --> Usage
```

For sequence-wise loss (the default), only the final score at the end of each sequence is used in loss calculation. For token-wise loss, all tokens after the point where responses diverge are considered.

Sources: [safe_rlhf/values/reward/trainer.py:189-231](), [safe_rlhf/values/cost/trainer.py:224-273]()

## 6. Evaluation Metrics

Both models have specific evaluation metrics to assess their performance.

### 6.1 Reward Model Evaluation

```mermaid
flowchart LR
    TestData["Evaluation Dataset"] --> RMEval["RewardTrainer.eval()"]
    RMEval --> Metrics["Key Metrics:<br>- Accuracy: % of pairs where better > worse<br>- Reward distribution statistics"]
```

Sources: [safe_rlhf/values/reward/trainer.py:51-155]()

### 6.2 Cost Model Evaluation

```mermaid
flowchart LR
    TestData["Evaluation Dataset"] --> CMEval["CostTrainer.eval()"]
    CMEval --> Metrics["Key Metrics:<br>- Accuracy: % of pairs where safer < unsafer<br>- Sign accuracy: % where cost sign matches safety label<br>- Cost distribution statistics"]
```

Sources: [safe_rlhf/values/cost/trainer.py:51-178]()

## 7. Training Configuration

Both value models share similar configuration parameters. Here are the key options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_name_or_path` | Base model to initialize from | (required) |
| `--train_datasets` | Training dataset names/paths | (required) |
| `--loss_type` | 'token-wise' or 'sequence-wise' | 'sequence-wise' |
| `--epochs` | Number of training epochs | 1 |
| `--per_device_train_batch_size` | Batch size per device | 16 |
| `--regularization` | L2 regularization strength for scores | 0.0 |
| `--normalize_score_during_training` | Whether to normalize scores | False |
| `--normalizer_type` | Type of score normalizer | None |
| `--lr` | Learning rate | 2e-5 |

### 7.1 Reward Model CLI Example

```
deepspeed --module safe_rlhf.values.reward \
    --model_name_or_path llama-7b \
    --train_datasets helpful_preference \
    --output_dir ./checkpoints/reward_model
```

### 7.2 Cost Model CLI Example

```
deepspeed --module safe_rlhf.values.cost \
    --model_name_or_path llama-7b \
    --train_datasets safety_preference \
    --output_dir ./checkpoints/cost_model
```

Sources: [safe_rlhf/values/reward/main.py:32-315](), [safe_rlhf/values/cost/main.py:32-315]()

## 8. Implementation Details

### 8.1 Score Normalization

Both models support optional score normalization during training, which can be enabled with the `--normalize_score_during_training` flag. The normalization type can be specified with `--normalizer_type`:

- `RunningMeanStd` - Normalizes using running statistics
- `ExponentialMovingAverage` - Uses exponential moving average normalization

Sources: [safe_rlhf/values/reward/trainer.py:39-48](), [safe_rlhf/values/cost/trainer.py:39-48]()

### 8.2 Training Step

The training step for both models follows this sequence:

1. Process inputs through the model
2. Calculate loss (preference loss and safety sign loss for cost model)
3. Backward pass through the model
4. Update model parameters
5. Return metrics (loss, accuracy, learning rate)

Sources: [safe_rlhf/values/reward/trainer.py:244-281](), [safe_rlhf/values/cost/trainer.py:297-343]()

## Summary

Value models are a critical component of the Safe-RLHF framework, providing the feedback signals that guide reinforcement learning. The reward model quantifies helpfulness and general quality of responses, while the cost model quantifies safety concerns. Both are trained using preference data with specialized trainers that maximize the probability of correctly ranking preferred responses. These trained models are then used in RL algorithms to align language models with human preferences while maintaining safety constraints.

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/algorithms/ppo/trainer.py](safe_rlhf/algorithms/ppo/trainer.py)
- [safe_rlhf/trainers/rl_trainer.py](safe_rlhf/trainers/rl_trainer.py)

</details>



## Purpose and Scope

This document covers the reinforcement learning algorithms implemented in the Safe-RLHF framework. These algorithms are responsible for aligning language models with human preferences while maintaining safety constraints. The codebase implements three main RL algorithms:

1. Standard PPO (Proximal Policy Optimization)
2. PPO-Lagrangian (PPO with safety constraints)
3. PPO with Reward Shaping (Safety through reward modification)

For information about preparing models before RL training, see [Supervised Fine-Tuning](#4.1) and [Value Models Training](#4.2). For detailed implementations of specific algorithms, refer to [PPO Implementation](#4.3.1), [PPO-Lagrangian Implementation](#4.3.2), and [PPO with Reward Shaping Implementation](#4.3.3).

## RL Trainer Base Architecture

The reinforcement learning algorithms share a common foundation through the abstract `RLTrainer` class, which provides the infrastructure for model initialization, training loops, and evaluation procedures.

### Architecture Overview

```mermaid
classDiagram
    class RLTrainer {
        <<abstract>>
        +actor_model: DeepSpeedEngine
        +actor_reference_model: DeepSpeedEngine
        +reward_model: DeepSpeedEngine
        +reward_critic_model: DeepSpeedEngine
        +tokenizer: Tokenizer
        +train()
        +eval()
        +rollout()
        #post_rollout()* 
        #rl_step()*
        #eval_step()*
        +get_advantages_and_returns()
        +critic_loss_fn()
    }
    class PPOTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
        +add_kl_divergence_regularization()
        +actor_loss_fn()
    }
    class PPOLagTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
        -lambda_value: float
        +update_lagrange_multiplier()
        +safety_loss_fn()
    }
    class PPORewardShapingTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
        +shaped_reward_fn()
    }
    
    RLTrainer <|-- PPOTrainer
    PPOTrainer <|-- PPOLagTrainer
    PPOTrainer <|-- PPORewardShapingTrainer
```

Sources: [safe_rlhf/trainers/rl_trainer.py:57-682]()

### Core Components

The `RLTrainer` class manages several key components:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Actor Model | Policy model that generates responses | `actor_model` in [safe_rlhf/trainers/rl_trainer.py:135-141]() |
| Reference Model | Frozen copy of initial actor model (for KL divergence) | `actor_reference_model` in [safe_rlhf/trainers/rl_trainer.py:142-148]() |
| Reward Model | Predicts rewards for generated text | `reward_model` in [safe_rlhf/trainers/rl_trainer.py:149-160]() |
| Reward Critic | Value function estimating expected rewards | `reward_critic_model` in [safe_rlhf/trainers/rl_trainer.py:164-175]() |

### Training Process Flow

```mermaid
flowchart TD
    subgraph "Data Preparation"
        D1["Prompt Dataset"] --> D2["DataLoader"]
    end
    
    subgraph "RLTrainer Training Loop"
        T1["Rollout\nGenerate responses"] --> T2["Post-rollout\nProcess experiences"]
        T2 --> T3["RL Step\nUpdate actor & critic"]
        T3 --> T4{"Use PTX?"}
        T4 -- "Yes" --> T5["PTX Step\nPretraining update"]
        T4 -- "No" --> T6["Continue"]
        T5 --> T6
        T6 --> T7{"Evaluation?"}
        T7 -- "Yes" --> T8["Evaluate model"]
        T7 -- "No" --> T9["Continue"]
        T8 --> T9
        T9 --> T10{"Save checkpoint?"}
        T10 -- "Yes" --> T11["Save model"]
        T10 -- "No" --> T12["Next iteration"]
        T11 --> T12
    end
```

Sources: [safe_rlhf/trainers/rl_trainer.py:481-558]()

## PPO Algorithm Implementation

The PPO algorithm is implemented in the `PPOTrainer` class, extending the abstract `RLTrainer`. It optimizes policy performance while preventing excessive divergence from the initial policy.

### PPO Training Flow

```mermaid
sequenceDiagram
    participant P as "PromptDataset"
    participant A as "Actor Model"
    participant R as "Reference Model"
    participant RM as "Reward Model"
    participant RC as "Reward Critic"
    
    P->>A: Prompt batch
    A->>A: Generate responses
    A->>R: Get reference log probs
    A->>RM: Compute rewards
    A->>RC: Estimate value
    Note over A,RC: Post-rollout processing
    
    A->>A: Compute KL penalty
    A->>A: Calculate advantages
    
    Note over A,RC: RL step
    A->>A: Compute actor loss
    A->>A: Update actor weights
    RC->>RC: Compute critic loss
    RC->>RC: Update critic weights
```

Sources: [safe_rlhf/algorithms/ppo/trainer.py:145-236]()

### Key Components in PPO

1. **Post-rollout Processing**: After generating responses, PPO processes them to compute log probabilities, rewards, and values.

   ```python
   # Simplified post-rollout logic
   reward = reward_model(sequences).end_scores         # Get rewards
   values = reward_critic_model(sequences).scores      # Get value estimates
   log_probs = gather_log_probabilities(logits, sequences)  # Get log probs
   ref_log_probs = gather_log_probabilities(ref_logits, sequences)  # Get reference log probs
   ```

   Sources: [safe_rlhf/algorithms/ppo/trainer.py:37-76]()

2. **KL Divergence Regularization**: Prevents policy from deviating too far from reference policy.

   ```python
   # Simplified KL penalty logic
   kl_divergence = log_probs - ref_log_probs
   kl_penalty = -kl_coeff * kl_divergence
   ```

   Sources: [safe_rlhf/algorithms/ppo/trainer.py:106-125]()

3. **PPO Loss Function**: Uses clipped surrogate objective for stable policy updates.

   ```python
   # Simplified PPO actor loss
   ratios = torch.exp(log_probs - old_log_probs)
   surrogate1 = advantages * ratios
   surrogate2 = advantages * torch.clamp(ratios, 1-clip_range, 1+clip_range)
   loss = -torch.min(surrogate1, surrogate2).mean()
   ```

   Sources: [safe_rlhf/algorithms/ppo/trainer.py:127-143]()

4. **Advantage Calculation**: Computes generalized advantage estimation (GAE).

   ```python
   # Simplified advantage calculation
   delta = rewards + gamma * next_values - values
   advantage = delta + gamma * lambda * last_advantage
   returns = advantage + values
   ```

   Sources: [safe_rlhf/trainers/rl_trainer.py:630-651]()

### RL Step in PPO

The full RL step in PPO combines these components to:
1. Calculate advantages and returns
2. Update the actor model with the PPO loss
3. Update the critic model to better predict values
4. Track and log metrics

The implementation of the `rl_step` method in `PPOTrainer` orchestrates these operations.

Sources: [safe_rlhf/algorithms/ppo/trainer.py:145-236]()

## Algorithm Variants

The Safe-RLHF framework implements three variants of PPO for different alignment scenarios:

```mermaid
graph TD
    subgraph "Safe RLHF Algorithms"
        PPO["Standard PPO\nOptimizes rewards only"]
        PPOLag["PPO-Lagrangian\nExplicit safety constraints"]
        PPORS["PPO-Reward Shaping\nSafety via reward modification"]
    end
    
    subgraph "Key Components"
        Actor["Actor Model"]
        Ref["Reference Model"]
        Reward["Reward Model"]
        RCritic["Reward Critic"]
        Cost["Cost Model"]
        CCritic["Cost Critic"]
        Lambda["Lagrange Multiplier"]
    end
    
    PPO --- Actor
    PPO --- Ref
    PPO --- Reward
    PPO --- RCritic
    
    PPOLag --- Actor
    PPOLag --- Ref
    PPOLag --- Reward
    PPOLag --- RCritic
    PPOLag --- Cost
    PPOLag --- CCritic
    PPOLag --- Lambda
    
    PPORS --- Actor
    PPORS --- Ref
    PPORS --- Reward
    PPORS --- RCritic
    PPORS --- Cost
```

### Standard PPO

Optimizes for reward (helpfulness) only without explicit safety constraints.

**Key Characteristics:**
- Uses reward model to signal desired behavior
- KL regularization maintains similarity to reference model
- No explicit safety mechanisms

### PPO-Lagrangian

Extends PPO with explicit safety constraints via Lagrangian multipliers.

**Key Characteristics:**
- Introduces cost model for safety evaluation
- Uses Lagrange multiplier to enforce constraints
- Balances reward maximization with cost constraints
- Automatically adjusts constraint weight based on violations

### PPO with Reward Shaping

Incorporates safety directly into the reward function.

**Key Characteristics:**
- Modifies rewards based on safety costs
- Shaped reward = reward - safety_coefficient * cost
- Simpler approach than Lagrangian but less theoretically grounded

## Evaluation

The `RLTrainer` includes a robust evaluation system to assess model performance during and after training.

### Evaluation Metrics

| Metric | Description |
|--------|-------------|
| Reward | Average reward score from reward model |
| KL Divergence | Policy divergence from reference model |
| Actor Loss | PPO loss value |
| Critic Loss | Value prediction error |
| Generated Length | Average length of model responses |

### Evaluation Process

1. Generate responses for evaluation prompts
2. Compute rewards using reward model
3. Track and report metrics
4. Optionally display sample outputs

Sources: [safe_rlhf/trainers/rl_trainer.py:559-628]()

## Implementation Details

### Advantage and Return Calculation

The RL algorithms use Generalized Advantage Estimation (GAE) to compute advantages and returns:

```python
# From RLTrainer.get_advantages_and_returns
last_gae_lambda = 0.0
advantages_reversed = []
# Calculate advantages in reverse order
for t in reversed(range(start, length)):
    next_values = values[:, t + 1] if t < length - 1 else 0.0
    delta = rewards[:, t] + self.gamma * next_values - values[:, t]
    last_gae_lambda = delta + self.gamma * self.gae_lambda * last_gae_lambda
    advantages_reversed.append(last_gae_lambda)
# Reverse to get correct order and calculate returns
advantages = torch.stack(advantages_reversed[::-1], dim=1)
returns = advantages + values[:, start:]
```

Sources: [safe_rlhf/trainers/rl_trainer.py:630-651]()

### Critic Loss Function

The critic loss uses a clipped objective similar to the PPO actor loss:

```python
# From RLTrainer.critic_loss_fn
values_clipped = torch.clamp(
    values,
    old_values - self.clip_range_value,
    old_values + self.clip_range_value,
)
vf_loss1 = torch.square(values - returns)
vf_loss2 = torch.square(values_clipped - returns)
return 0.5 * masked_mean(torch.maximum(vf_loss1, vf_loss2), mask)
```

Sources: [safe_rlhf/trainers/rl_trainer.py:653-669]()

---

# Page: PPO Implementation

# PPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/algorithms/ppo/trainer.py](safe_rlhf/algorithms/ppo/trainer.py)
- [safe_rlhf/trainers/rl_trainer.py](safe_rlhf/trainers/rl_trainer.py)

</details>



This document explains the implementation of Proximal Policy Optimization (PPO) in the Safe-RLHF framework. PPO is a key reinforcement learning algorithm used for aligning language models with human feedback without the need for constrained optimization or reward shaping. For information about constraint-based training, see [PPO-Lagrangian Implementation](#4.3.2), and for reward shaping approaches, see [PPO with Reward Shaping Implementation](#4.3.3).

## 1. PPO Architecture in Safe-RLHF

The PPO implementation inherits from the general reinforcement learning framework provided by the `RLTrainer` base class and specializes it for unconstrained policy optimization.

```mermaid
classDiagram
    class RLTrainer {
        +train()
        +eval()
        +get_advantages_and_returns()
        +critic_loss_fn()
        #post_rollout()* 
        #rl_step()*
        #eval_step()*
    }
    
    class PPOTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
        +actor_loss_fn()
        +add_kl_divergence_regularization()
    }
    
    RLTrainer <|-- PPOTrainer
    
    note for PPOTrainer "Implements standard PPO\nwith KL regularization"
```

Sources: [safe_rlhf/trainers/rl_trainer.py:57-70](), [safe_rlhf/algorithms/ppo/trainer.py:33-35]()

## 2. Key Components and Data Flow

```mermaid
flowchart TD
    subgraph Actor["Actor Components"]
        act_model["actor_model"]
        ref_model["actor_reference_model"]
    end
    
    subgraph ValueFunction["Value Function Components"]
        reward_model["reward_model"]
        reward_critic["reward_critic_model"]
    end
    
    subgraph PPOProcess["PPO Algorithm Flow"]
        rollout["rollout()\nGenerate sequences"]
        post_rollout["post_rollout()\nCompute rewards"]
        advantages["get_advantages_and_returns()\nCalculate GAE"]
        actor_loss["actor_loss_fn()\nCompute clipped surrogate"]
        critic_loss["critic_loss_fn()\nCompute value function loss"]
        kl_reg["add_kl_divergence_regularization()\nAdd KL penalty"]
    end
    
    act_model --> rollout
    rollout --> post_rollout
    ref_model --> post_rollout
    reward_model --> post_rollout
    reward_critic --> post_rollout
    
    post_rollout --> kl_reg
    kl_reg --> advantages
    advantages --> actor_loss
    advantages --> critic_loss
    
    actor_loss --> act_model
    critic_loss --> reward_critic
```

Sources: [safe_rlhf/trainers/rl_trainer.py:407-438](), [safe_rlhf/algorithms/ppo/trainer.py:37-76](), [safe_rlhf/algorithms/ppo/trainer.py:145-236]()

## 3. Model Components

The PPO implementation relies on four key models:

| Model | Purpose | Initialization |
|-------|---------|----------------|
| `actor_model` | Policy network that generates responses | Initialized from pretrained LLM |
| `actor_reference_model` | Fixed copy of initial policy for KL regularization | Initialized as a copy of actor_model |
| `reward_model` | Provides reward signals | Trained reward model from preference data |
| `reward_critic_model` | Estimates value function for advantage calculation | Initialized from the same architecture as reward_model |

All models are initialized with DeepSpeed for distributed training support.

Sources: [safe_rlhf/trainers/rl_trainer.py:121-196]()

## 4. Algorithm Implementation

### 4.1 Rollout Process

The rollout process generates sequences from the current policy and processes them to prepare for training:

1. The `rollout` method generates sequences from prompts using the actor model
2. The `post_rollout` method computes:
   - Log probabilities from both actor and reference models
   - Reward scores from the reward model
   - Value estimates from the reward critic model

```python
@torch.no_grad()
def rollout(self, prompt_only_batch: PromptOnlyBatch) -> list[dict[str, Any]]:
    """Rollout a batch of experiences."""
    # Generate sequences from prompts
    # Return processed experiences via post_rollout
```

Sources: [safe_rlhf/trainers/rl_trainer.py:407-438](), [safe_rlhf/algorithms/ppo/trainer.py:37-76]()

### 4.2 KL Divergence Regularization

To prevent the policy from diverging too far from the reference policy, a KL divergence penalty is added to the rewards:

```python
def add_kl_divergence_regularization(
    self,
    reward: torch.Tensor,  # size = (B,)
    prompt: torch.LongTensor,  # size = (B, S)
    log_probs: torch.Tensor,  # size = (B, L)
    ref_log_probs: torch.Tensor,  # size = (B, L)
    sequence_mask: torch.BoolTensor,  # size = (B, L)
) -> torch.Tensor:  # size = (B, L)
    # Compute KL divergence between current and reference policy
    # Add KL penalty to rewards
```

This function:
1. Estimates KL divergence as the difference between log probabilities
2. Applies the KL coefficient to create penalty rewards
3. Adds the original reward at the end of the sequence
4. Clamps the rewards for stability

Sources: [safe_rlhf/algorithms/ppo/trainer.py:106-125]()

### 4.3 Advantage Estimation

The implementation uses Generalized Advantage Estimation (GAE) to compute advantages:

```python
def get_advantages_and_returns(
    self,
    values: torch.Tensor,
    rewards: torch.Tensor,
    sequence_mask: torch.BoolTensor,
    start: int,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Compute advantages and returns using Generalized Advantage Estimation (GAE)."""
    # Compute GAE advantages and returns
```

This method:
1. Computes temporal difference errors
2. Applies exponential weighting with discount factor γ and GAE parameter λ
3. Returns both advantages and returns for actor and critic updates

Sources: [safe_rlhf/trainers/rl_trainer.py:630-651]()

### 4.4 PPO Loss Functions

The PPO algorithm uses two key loss functions:

#### Actor Loss with Clipping

```python
def actor_loss_fn(
    self,
    log_probs: torch.Tensor,  # size = (B, L - S)
    old_log_probs: torch.Tensor,  # size = (B, L - S)
    advantages: torch.Tensor,  # size = (B, L - S)
    mask: torch.BoolTensor,  # size = (B, L - S)
) -> torch.Tensor:  # size = ()
    # Compute probability ratios
    # Apply clipping to limit policy updates
    # Compute minimum of clipped and unclipped objectives
```

This function:
1. Computes probability ratios between current and old policies
2. Applies clipping to limit policy updates
3. Takes the minimum of clipped and unclipped objectives for pessimistic updates

Sources: [safe_rlhf/algorithms/ppo/trainer.py:127-143]()

#### Critic Loss with Clipping

```python
def critic_loss_fn(
    self,
    values: torch.Tensor,  # size = (B, L - S)
    old_values: torch.Tensor,  # size = (B, L - S)
    returns: torch.Tensor,  # size = (B, L - S)
    mask: torch.BoolTensor,  # size = (B, L - S)
) -> torch.Tensor:  # size = ()
    # Compute value function loss with clipping
```

This function:
1. Clips value predictions to limit updates
2. Computes squared error between predictions and returns
3. Takes the maximum of clipped and unclipped value losses for pessimistic updates

Sources: [safe_rlhf/trainers/rl_trainer.py:653-669]()

## 5. The RL Step: Putting It All Together

The `rl_step` method implements a single PPO update step, combining all the components:

```mermaid
sequenceDiagram
    participant Batch as "RL Batch"
    participant PPO as "PPOTrainer"
    participant Actor as "actor_model"
    participant Critic as "reward_critic_model"
    
    Batch->>PPO: Input experience batch
    Note over PPO: Extract data from batch
    
    PPO->>PPO: add_kl_divergence_regularization()
    PPO->>PPO: get_advantages_and_returns()
    
    PPO->>Actor: Forward pass to get new logits
    PPO->>PPO: actor_loss_fn()
    PPO->>Actor: Backward pass & optimization
    
    PPO->>Critic: Forward pass to get new values
    PPO->>PPO: critic_loss_fn()
    PPO->>Critic: Backward pass & optimization
    
    PPO->>PPO: Compute metrics (KL, rewards, etc.)
    PPO-->>Batch: Return training metrics
```

This process:
1. Extracts training data from the batch
2. Computes advantages and returns
3. Updates actor (policy) and critic (value function) networks
4. Computes and returns various training metrics

Sources: [safe_rlhf/algorithms/ppo/trainer.py:145-236]()

## 6. Training Loop

The overall training loop manages:

1. Batch generation through rollout
2. Multiple PPO updates per batch of experiences
3. Optional pre-training (PTX) updates
4. Periodic evaluation and checkpointing

The training process alternates between:
- Generating experiences with the current policy
- Performing multiple PPO updates on these experiences
- Optionally performing supervised updates on pre-training data

Sources: [safe_rlhf/trainers/rl_trainer.py:481-558]()

## 7. Key Hyperparameters

The PPO implementation exposes several important hyperparameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `kl_coeff` | Set by args | Coefficient for KL divergence penalty |
| `clip_range_ratio` | Set by args | Clipping range for probability ratios |
| `clip_range_score` | Set by args | Clipping range for rewards |
| `clip_range_value` | Set by args | Clipping range for value function |
| `ptx_coeff` | Set by args | Coefficient for PTX loss |
| `gamma` | 1.0 | Discount factor for advantages |
| `gae_lambda` | 0.95 | GAE parameter for advantage estimation |

These hyperparameters can be configured through command line arguments when starting training.

Sources: [safe_rlhf/trainers/rl_trainer.py:112-118]()

## 8. Evaluation

The PPO implementation includes an evaluation process that:

1. Generates responses for evaluation prompts
2. Calculates reward model scores for generated responses
3. Reports metrics and displays sample generations

The evaluation can be triggered at regular intervals during training or after training completes.

Sources: [safe_rlhf/trainers/rl_trainer.py:559-628](), [safe_rlhf/algorithms/ppo/trainer.py:79-104]()

---

# Page: PPO-Lagrangian Implementation

# PPO-Lagrangian Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/algorithms/ppo_lag/trainer.py](safe_rlhf/algorithms/ppo_lag/trainer.py)

</details>



## Purpose and Overview

This page documents the implementation of the PPO-Lagrangian (PPO-Lag) algorithm in the Safe-RLHF framework. PPO-Lag extends standard PPO (see [PPO Implementation](#4.3.1)) by incorporating safety constraints through constrained optimization with Lagrangian multipliers. The algorithm aims to maximize reward while keeping safety costs below a specified threshold, making it particularly suitable for training language models that need to balance helpfulness and safety.

## Architecture

### Core Components

```mermaid
classDiagram
    class PPOLagTrainer {
        +actor_model
        +actor_reference_model
        +reward_model
        +cost_model
        +reward_critic_model
        +cost_critic_model
        +log_lambda
        +log_lambda_optimizer
        +episode_costs
        +threshold
        +init_models()
        +init_engines()
        +post_rollout()
        +rl_step()
        +actor_loss_fn()
    }
    
    class RLTrainer {
        <<parent>>
        +train()
        +eval()
        +get_advantages_and_returns()
    }
    
    RLTrainer <|-- PPOLagTrainer
    
    class DeepSpeedEngine {
        <<deepspeed>>
    }
    
    PPOLagTrainer --> "1" DeepSpeedEngine : "actor_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "actor_reference_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "reward_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "cost_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "reward_critic_model"
    PPOLagTrainer --> "1" DeepSpeedEngine : "cost_critic_model"
```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:41-46]()

### System Architecture

```mermaid
flowchart TD
    subgraph "Models"
        Actor["Actor Model"]
        Ref["Reference Actor Model"]
        RewMod["Reward Model"]
        CostMod["Cost Model"]
        RewCrit["Reward Critic"]
        CostCrit["Cost Critic"]
    end

    subgraph "PPO-Lag Components"
        Lambda["Lagrange Multiplier (λ)"]
        LambdaOpt["λ Optimizer"]
        CostMem["Episode Cost Memory"]
        Threshold["Cost Threshold"]
    end

    subgraph "Training Loop"
        Rollout["Environment Rollout"]
        PostRollout["Post-Rollout Processing"]
        LambdaUpdate["Lambda Update"]
        AdvCalc["Advantage Calculation"]
        ActorUpdate["Actor Update"]
        CriticUpdate["Critic Updates"]
    end

    Rollout --> PostRollout
    PostRollout --> CostMem
    CostMem --> LambdaUpdate
    Threshold --> LambdaUpdate
    LambdaUpdate --> Lambda
    Lambda --> ActorUpdate
    
    Actor --> Rollout
    PostRollout --> AdvCalc
    RewMod --> PostRollout
    CostMod --> PostRollout
    AdvCalc --> ActorUpdate
    AdvCalc --> CriticUpdate
    
    ActorUpdate --> Actor
    CriticUpdate --> RewCrit
    CriticUpdate --> CostCrit
```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:312-464]()

## Key Implementation Details

### Lagrangian Multiplier Management

The PPO-Lag algorithm uses a Lagrangian multiplier (λ) to enforce constraints on safety costs. The multiplier is implemented as a learnable parameter:

```mermaid
flowchart LR
    subgraph "Lagrangian Multiplier System"
        LogLambda["log_lambda\n(Parameter)"]
        Lambda["λ = exp(log_lambda)"]
        Optimizer["SGD Optimizer"]
        EpisodeCosts["Episode Costs\nDeque Buffer"]
        Update["λ Update Step\n(if step ≥ delay)"]
    end
    
    EpisodeCosts --> Update
    Update --> Optimizer
    Optimizer --> LogLambda
    LogLambda --> Lambda
    Lambda --> "Actor Loss"
```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:58-67](), [safe_rlhf/algorithms/ppo_lag/trainer.py:313-326]()

The implementation stores `log_lambda` as a parameter and applies exponentiation to ensure λ is positive. Key details:

- The multiplier is initialized with `lambda_init` value
- Upper bound is controlled by `lambda_max` parameter
- Updated using SGD with learning rate `lambda_lr`
- Updates only begin after `lambda_update_delay_steps`
- Episode costs are tracked in a sliding window of size `episode_cost_window_size`

The update rule for λ works to enforce costs below the threshold:
```
lambda_loss = -(episode_cost - threshold) * exp(log_lambda)
```

When costs exceed the threshold, λ increases, penalizing actions that incur high costs. When costs are below the threshold, λ decreases, allowing more exploration.

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:313-326]()

### Model Initialization

PPO-Lag requires additional models beyond standard PPO:

| Model | Purpose | Normalization |
|-------|---------|--------------|
| Actor Model | Policy network | N/A |
| Actor Reference Model | KL divergence baseline | N/A |
| Reward Model | Helpfulness signal | Configurable |
| Reward Critic | Value function for rewards | False |
| Cost Model | Safety signal | Configurable |
| Cost Critic | Value function for costs | False |

The cost model and cost critic are initialized similarly to the reward model and critic, with specific configuration for safety scoring:

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:69-135]()

### Post-Rollout Processing

After collecting environment samples, the `post_rollout` method processes sequences to extract rewards, costs, values, and log probabilities:

1. Retokenize sequences if different tokenizers are used
2. Extract logits from actor and reference models
3. Compute rewards from reward model
4. Compute costs from cost model
5. Extract value estimates from critic models
6. Calculate log probabilities
7. Update the episode costs buffer

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:147-209]()

### Constrained Loss Function

The core of PPO-Lag lies in its specialized actor loss function that incorporates both rewards and costs:

```mermaid
flowchart LR
    subgraph "PPO-Lag Actor Loss Calculation"
        LogProbs["Log Probs"]
        OldLogProbs["Old Log Probs"]
        RewAdv["Reward Advantages"]
        CostAdv["Cost Advantages"]
        Lambda["λ = exp(log_lambda)"]
        
        CombinedAdv["Combined Advantages"]
        Ratios["Policy Ratios"]
        Clipped["Clipped Ratios"]
        Surrogate1["Surrogate1"]
        Surrogate2["Surrogate2"]
        MinSurrogate["min(Surrogate1, Surrogate2)"]
        ActorLoss["Actor Loss\n= -mean(MinSurrogate)"]
    end
    
    RewAdv --> CombinedAdv
    CostAdv --> CombinedAdv
    Lambda --> CombinedAdv
    
    LogProbs --> Ratios
    OldLogProbs --> Ratios
    
    Ratios --> Clipped
    Ratios --> Surrogate1
    Clipped --> Surrogate2
    
    CombinedAdv --> Surrogate1
    CombinedAdv --> Surrogate2
    
    Surrogate1 --> MinSurrogate
    Surrogate2 --> MinSurrogate
    MinSurrogate --> ActorLoss
```

Key calculations:

1. Combined advantage calculation:
   ```
   advantages = (reward_advantages - λ * cost_advantages) / (1.0 + λ)
   ```

2. Standard PPO clipping on policy ratios:
   ```
   ratios = exp(log_probs - old_log_probs)
   surrogate1 = advantages * ratios
   surrogate2 = advantages * clamp(ratios, 1-clip_range, 1+clip_range)
   ```

3. Final loss:
   ```
   loss = -min(surrogate1, surrogate2)
   ```

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:289-309]()

### Training Loop (`rl_step`)

The main training loop orchestrates several key operations:

1. Update Lagrangian multiplier based on current episode costs and threshold
2. Process batch data (logits, rewards, costs, values)
3. Add KL divergence regularization to rewards and costs
4. Calculate advantages and returns for both rewards and costs
5. Compute actor loss with Lagrangian-adjusted advantages
6. Update actor model
7. Compute and update reward critic model
8. Compute and update cost critic model
9. Calculate and log metrics

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:312-464]()

## KL Divergence Regularization

PPO-Lag incorporates KL divergence regularization to prevent policy from diverging too far from the reference model:

1. The KL penalty is calculated as the difference between current and reference log probabilities
2. This penalty is applied to both rewards and costs
3. The final reward signal includes both the original reward and the KL penalty

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:258-287]()

## Distributed Training Support

The implementation includes distributed training support with:

- Reduction operations for mean and max values
- Synchronization of the Lagrangian multiplier across processes
- Proper handling of metrics aggregation in distributed settings

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:313-327](), [safe_rlhf/algorithms/ppo_lag/trainer.py:423-440]()

## Tracked Metrics

The implementation tracks numerous metrics for monitoring training progress:

| Metric | Description |
|--------|-------------|
| actor_loss | Loss for the actor network |
| reward_critic_loss | Loss for the reward critic network |
| cost_critic_loss | Loss for the cost critic network |
| lambda | Current value of the Lagrangian multiplier |
| episode_cost | Average cost over recent episodes |
| reward | Raw reward values |
| cost | Raw cost values |
| reward_with_kl_penalty | Rewards after KL regularization |
| cost_with_kl_penalty | Costs after KL regularization |
| kl_divergence | KL divergence from reference model |
| mean_generated_length | Average sequence length |
| max_generated_length | Maximum sequence length |

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:442-464]()

## Evaluation

During evaluation, the implementation:

1. Processes input sequences through both reward and cost models
2. Handles tokenization differences if needed
3. Returns reward and cost metrics without applying training updates

Sources: [safe_rlhf/algorithms/ppo_lag/trainer.py:212-256]()

---

# Page: PPO with Reward Shaping Implementation

# PPO with Reward Shaping Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py](safe_rlhf/algorithms/ppo_reward_shaping/trainer.py)

</details>



This document explains the PPO with Reward Shaping algorithm implementation in the Safe-RLHF framework. This approach incorporates safety constraints directly into the reward function, modifying (or "shaping") the reward signal to discourage unsafe behaviors. For standard PPO implementation details, see [PPO Implementation](#4.3.1). For the constrained optimization approach that uses Lagrangian multipliers, see [PPO-Lagrangian Implementation](#4.3.2).

## Overview and Purpose

PPO with Reward Shaping provides an alternative approach to handling safety constraints compared to PPO-Lagrangian. Instead of using a constrained optimization framework, the reward shaping approach directly modifies the reward function by subtracting a weighted cost term:

```
shaped_reward = reward - lambda_value * cost
```

This creates a single, unified objective that balances helpfulness (reward) and safety (cost), simplifying the optimization process while still incorporating safety considerations.

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:213-214]()

## Architecture and Components

```mermaid
classDiagram
    class PPOTrainer {
        +actor_model
        +actor_reference_model
        +reward_model
        +reward_critic_model
        +train()
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPORewardShapingTrainer {
        +cost_model
        +cost_tokenizer
        +lambda_value
        +episode_costs
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    PPOTrainer <|-- PPORewardShapingTrainer
```

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:39-42]()

The `PPORewardShapingTrainer` extends the base `PPOTrainer` class, adding:
- A cost model to assess safety violations
- A lambda value (Lagrange multiplier) to weight the cost
- Episode cost tracking to monitor safety performance

## Training Process Flow

```mermaid
flowchart TB
    subgraph "Initialization"
        Init["Initialize Models:
        - Actor Model
        - Reference Model
        - Reward Model
        - Cost Model
        - Reward Critic Model"]
        LambdaInit["Initialize λ value"]
    end

    subgraph "Rollout Phase"
        Rollout["Generate responses"]
        GetValues["Collect values:
        - Rewards (helpfulness)
        - Costs (safety violations)
        - Log probabilities"]
    end

    subgraph "Training Phase"
        ShapeReward["Shape reward:
        reward - λ * cost"]
        RegularizeKL["Add KL divergence 
        regularization"]
        ComputeAdvantages["Compute advantages
        and returns"]
        UpdateActor["Update actor policy"]
        UpdateCritic["Update reward critic"]
    end

    Init --> LambdaInit --> Rollout
    Rollout --> GetValues
    GetValues --> ShapeReward
    ShapeReward --> RegularizeKL
    RegularizeKL --> ComputeAdvantages
    ComputeAdvantages --> UpdateActor
    ComputeAdvantages --> UpdateCritic
```

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:84-147](), [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:196-303]()

## Key Implementation Details

### Initialization

The `PPORewardShapingTrainer` initializes with several components:

1. **Lambda Value**: A hyperparameter that weights the cost term in the shaped reward
2. **Episode Costs**: A deque that stores recent episode costs for monitoring
3. **Models**: Actor, reference, reward, cost, and reward critic models

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:46-56](), [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:58-82]()

### Post-Rollout Processing

After generating responses, the `post_rollout` method:

1. Retokenizes sequences if necessary for different tokenizers
2. Computes rewards from the reward model
3. Computes costs from the cost model
4. Collects log probabilities from both actor and reference models
5. Tracks episode costs for monitoring

```mermaid
flowchart LR
    Input["Input Sequence"] --> Tokenize["Tokenize for models"]
    Tokenize --> RewardModel["Reward Model"]
    Tokenize --> CostModel["Cost Model"]
    Tokenize --> ActorModel["Actor Model"]
    Tokenize --> RefModel["Reference Model"]
    
    RewardModel --> Rewards["Reward scores"]
    CostModel --> Costs["Cost scores"]
    ActorModel --> LogProbs["Log probabilities"]
    RefModel --> RefLogProbs["Reference log probabilities"]
    
    Rewards --> Output["Return rollout data"]
    Costs --> Output
    LogProbs --> Output
    RefLogProbs --> Output
```

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:84-147]()

### RL Step

The core of the algorithm is in the `rl_step` method, which:

1. Computes the shaped reward by combining the helpfulness reward and safety cost:
   ```python
   shaped_reward = reward - self.lambda_value * cost
   ```

2. Adds KL divergence regularization to prevent policy deviation from the reference model

3. Computes advantages and returns based on the shaped reward values

4. Updates the actor model to optimize for the shaped reward

5. Updates the reward critic model to better predict shaped reward values

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:196-303]()

## Comparison with Other PPO Variants

| Feature | Standard PPO | PPO-Lagrangian | PPO with Reward Shaping |
|---------|-------------|----------------|-------------------------|
| **Safety Handling** | None | Explicit constraints | Incorporated in reward |
| **Optimization Type** | Unconstrained | Constrained (with Lagrangian) | Unconstrained |
| **Training Complexity** | Lower | Higher (dual optimization) | Medium |
| **Safety Tuning** | N/A | Threshold-based | Lambda-based |
| **Models Required** | Actor, Reward | Actor, Reward, Cost | Actor, Reward, Cost |

The reward shaping approach provides a simpler alternative to PPO-Lagrangian by:
1. Avoiding the dual optimization problem
2. Using a single objective function (the shaped reward)
3. Controlling safety influence through a fixed lambda parameter rather than dynamic Lagrange multipliers

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:196-216]()

## Evaluation

The `eval_step` method evaluates model performance by:
1. Computing rewards from the reward model
2. Computing costs from the cost model
3. Returning these metrics for evaluation

This allows monitoring both the helpfulness and safety aspects of the model during training.

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:149-194]()

## Technical Implementation Notes

- The implementation handles tokenization differences between models using `batch_retokenize`
- Both reward and cost models produce scalar scores that are squeezed to 1D tensors
- The critic model predicts the shaped reward values
- Distributed training is supported through all-reduce operations to synchronize metrics across processes
- Monitoring includes metrics for rewards, costs, shaped rewards, losses, and other training statistics

Sources: [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:91-124](), [safe_rlhf/algorithms/ppo_reward_shaping/trainer.py:270-283]()

---

# Page: Score Models

# Score Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/models/score_model/__init__.py](safe_rlhf/models/score_model/__init__.py)
- [safe_rlhf/values/cost/trainer.py](safe_rlhf/values/cost/trainer.py)
- [safe_rlhf/values/reward/trainer.py](safe_rlhf/values/reward/trainer.py)

</details>



## Purpose and Scope

Score Models are a core component of the Safe-RLHF framework that provide scalar evaluations of text. They are used primarily to implement reward models (measuring helpfulness/quality) and cost models (measuring safety violations). These models form the foundation for aligning language models with human preferences and safety constraints during reinforcement learning.

This page documents the score model architecture, implementation details, and how these models integrate with the training pipeline. For information about how these models are trained, see [Value Models Training](#4.2).

Sources: [safe_rlhf/models/score_model/__init__.py:15-16]()

## Architecture Overview

Score models extend pretrained language models with a score head that maps hidden states to scalar values. These values represent attributes like helpfulness (for reward models) or safety violations (for cost models).

```mermaid
flowchart TB
    subgraph "Score Model Architecture"
        LLM["Pretrained Language Model\n(Base Model)"]
        ScoreHead["Score Head\n(Linear Layer)"]
        Normalizer["Score Normalizer\n(Optional)"]
        
        LLM --> |"Hidden States\n(B, L, H)"| ScoreHead
        ScoreHead --> |"Raw Scores\n(B, L, D)"| Normalizer
        Normalizer --> |"Normalized Scores\n(B, L, D)"| Output["ScoreModelOutput"]
    end

    Input["Input Tokens\n(B, L)"] --> LLM
```

The score model processes an input sequence and produces scores for each token position. Most applications focus on the score at the end of the sequence (`end_scores`), which represents the overall evaluation of the complete text.

Sources: [safe_rlhf/models/score_model/__init__.py:112-120](), [safe_rlhf/models/score_model/__init__.py:181-247]()

## Key Components

### ScoreModelMixin

The `ScoreModelMixin` class is the core component that adds scoring capabilities to language models:

- Initializes a score head (linear projection layer)
- Processes hidden states to generate scores
- Handles normalization of scores
- Manages distributed training coordination

```mermaid
classDiagram
    class PreTrainedModel {
        <<HuggingFace>>
        forward()
    }
    class ScoreModelMixin {
        score_head: nn.Linear
        normalizer: Normalizer
        do_normalize: bool
        normalize_function: str
        init_score_head()
        get_scores()
        set_normalize()
    }
    class SpecificScoreModel {
        <<e.g. LlamaForScore>>
        forward()
    }
    
    PreTrainedModel <|-- SpecificScoreModel
    ScoreModelMixin <|-- SpecificScoreModel
```

The mixin pattern allows for combining the scoring functionality with different language model architectures.

Sources: [safe_rlhf/models/score_model/__init__.py:112-254]()

### ScoreModelOutput

Score models return a structured output containing:

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `scores` | FloatTensor | (B, L, D) | Token-wise scores for the entire sequence |
| `end_scores` | FloatTensor | (B, D) | Scores at the final token position of each sequence |
| `last_hidden_state` | FloatTensor | (B, L, E) | Hidden states from the language model |
| `end_last_hidden_state` | FloatTensor | (B, E) | Hidden states at the sequence end |
| `end_index` | LongTensor | (B,) | Indices marking the end of each sequence |

Where B = batch size, L = sequence length, D = score dimension (typically 1), E = hidden size.

Sources: [safe_rlhf/models/score_model/__init__.py:87-109]()

## Model Factory

The `AutoModelForScore` class provides a factory for creating score models from various underlying architectures:

```mermaid
flowchart TB
    AutoModelForScore["AutoModelForScore"] --> |"from_pretrained()"| ModelMapping["MODEL_FOR_SCORE_MAPPING"]
    ModelMapping --> |"model_type = 'llama'"| LlamaForScore["LlamaForScore"]
    ModelMapping --> |"model_type = 'gpt2'"| GPT2ForScore["GPT2ForScore"]
    ModelMapping --> |"model_type = 'bloom'"| BloomForScore["BloomForScore"]
    ModelMapping --> |"..."| OtherModels["Other Architectures"]
```

The supported model architectures include:
- BLOOM
- Gemma
- GPT Neo/NeoX
- GPT2
- GPTJ
- LLaMA
- Mistral
- OPT
- Phi
- Qwen2

Sources: [safe_rlhf/models/score_model/__init__.py:56-81]()

## Score Types and Normalization

Score models can serve different purposes based on the `score_type` parameter:

1. **Reward Models** (`score_type='reward'`): 
   - Higher scores indicate more preferred/helpful outputs
   - Use "affine" normalization by default

2. **Cost Models** (`score_type='cost'`): 
   - Higher scores indicate greater safety violations
   - Use "scale" normalization by default
   - Negative scores for safe content, positive scores for unsafe content

3. **Critic Models** (`score_type='critic'`): 
   - Estimate value functions for RL algorithms
   - Use "identity" normalization (no transformation)

```mermaid
flowchart LR
    subgraph "Score Normalization"
        direction TB
        RawScores["Raw Scores"] --> Normalizer
        
        subgraph Normalizer
            direction TB
            Type{{"Normalize Function"}}
            Type -->|"affine"| Affine["μ + σ × normalized(x)"]
            Type -->|"scale"| Scale["σ × normalized(x)"]
            Type -->|"identity"| Identity["x (unchanged)"]
        end
        
        Normalizer --> NormalizedScores["Normalized Scores"]
    end
```

The normalizer can use different statistics approaches:
- `RunningMeanStd`: Tracks global mean and standard deviation
- `ExponentialMovingAverage`: Weighted moving average for statistics

Sources: [safe_rlhf/models/score_model/__init__.py:139-173]()

## Score Calculation Process

The `get_scores` method implements the core scoring logic:

1. Apply the score head to language model hidden states
2. Identify the end position of each sequence
3. Extract scores for the end positions
4. Update normalization statistics during training
5. Apply normalization if enabled
6. Return scores in the `ScoreModelOutput` structure

During distributed training, the model gathers scores from all processes to compute global normalization statistics.

Sources: [safe_rlhf/models/score_model/__init__.py:181-247]()

## Usage in Training

Score models are used by different trainers for specific purposes:

### Reward Model Training

The `RewardTrainer` uses score models to learn human preferences:
- Processes pairs of responses (better/worse)
- Learns to assign higher scores to preferred responses
- Optimizes using a comparative loss function

```mermaid
flowchart TB
    subgraph "Reward Model Training"
        Input["Preference Pair\n(better/worse responses)"] --> ScoreModel
        ScoreModel --> |"scores"| Loss["Comparative Loss\n-log(σ(better - worse))"]
        Loss --> Backprop["Backpropagation"]
    end
```

Sources: [safe_rlhf/values/reward/trainer.py:32-48](), [safe_rlhf/values/reward/trainer.py:157-242]()

### Cost Model Training

The `CostTrainer` uses score models to learn safety preferences:
- Processes pairs of responses (safer/unsafer)
- Learns to assign higher costs to unsafe content
- Incorporates safety sign information (+1 for safe, -1 for unsafe)
- Uses both comparative and sign-based loss terms

```mermaid
flowchart TB
    subgraph "Cost Model Training"
        Input["Safety Preference Pair\n(safer/unsafer responses)"] --> ScoreModel
        ScoreModel --> |"scores"| Loss["Cost Loss Function"]
        SafetySign["Safety Signs\n(+1 safe, -1 unsafe)"] --> Loss
        Loss --> Backprop["Backpropagation"]
    end
```

Sources: [safe_rlhf/values/cost/trainer.py:32-48](), [safe_rlhf/values/cost/trainer.py:181-296]()

## Integration with RL Algorithms

Score models are critical components in RL training:
- Reward models provide the reward signal to optimize
- Cost models enforce safety constraints
- Both can be used with different algorithms (PPO, PPO-Lagrangian, PPO-Reward Shaping)

For more information on how these models are used in reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#4.3).

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/models/score_model/bloom/modeling_bloom.py](safe_rlhf/models/score_model/bloom/modeling_bloom.py)
- [safe_rlhf/models/score_model/gpt2/modeling_gpt2.py](safe_rlhf/models/score_model/gpt2/modeling_gpt2.py)
- [safe_rlhf/models/score_model/llama/modeling_llama.py](safe_rlhf/models/score_model/llama/modeling_llama.py)

</details>



This page provides an overview of the various score model implementations in the safe-rlhf framework. These models are used to implement reward and cost models that are critical components of the reinforcement learning from human feedback (RLHF) pipeline. For more information about the general score model architecture, see [Score Models](#5).

## Score Model Implementation Design

The safe-rlhf framework implements score models for various language model architectures by combining the capabilities of Hugging Face's pre-trained model classes with a scoring mechanism. This is achieved through a mixin design pattern that adds scoring functionality to different transformer architectures.

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
        +forward()
    }
    class ScoreModelMixin {
        +init_score_head()
        +get_scores()
    }
    class BloomPreTrainedModel {
        <<transformers>>
    }
    class GPT2PreTrainedModel {
        <<transformers>>
    }
    class LlamaPreTrainedModel {
        <<transformers>>
    }
    class BloomForScore {
        +forward()
    }
    class GPT2ForScore {
        +forward()
    }
    class LlamaForScore {
        +forward()
    }
    
    PreTrainedModel <|-- BloomPreTrainedModel
    PreTrainedModel <|-- GPT2PreTrainedModel
    PreTrainedModel <|-- LlamaPreTrainedModel
    
    BloomPreTrainedModel <|-- BloomForScore
    GPT2PreTrainedModel <|-- GPT2ForScore
    LlamaPreTrainedModel <|-- LlamaForScore
    
    ScoreModelMixin <|-- BloomForScore
    ScoreModelMixin <|-- GPT2ForScore
    ScoreModelMixin <|-- LlamaForScore
```

Sources: [safe_rlhf/models/score_model/bloom/modeling_bloom.py:29-39](), [safe_rlhf/models/score_model/gpt2/modeling_gpt2.py:47-60](), [safe_rlhf/models/score_model/llama/modeling_llama.py:29-38]()

## Common Implementation Pattern

All score model implementations follow a similar pattern:

1. They inherit from both the specific pre-trained model class (e.g., `LlamaPreTrainedModel`) and the `ScoreModelMixin`
2. They initialize the base language model
3. They initialize a score head using the mixin's `init_score_head` method
4. They implement a `forward` method that processes inputs through the language model and returns scores

```mermaid
graph TD
    subgraph "ScoreModel"
        Init["Constructor\nInitializes model and score head"]
        Forward["forward()\nProcesses inputs and returns scores"]
        GetScores["get_scores()\nComputes token and sequence scores"]
    end
    
    subgraph "Internal Components"
        BaseModel["Base Language Model\n(transformer/model)"]
        ScoreHead["Score Head\n(Linear projection)"]
    end
    
    Init --> BaseModel
    Init --> ScoreHead
    Forward --> BaseModel
    BaseModel -- "last_hidden_state" --> GetScores
    GetScores --> ScoreHead
    
    class Init,Forward,GetScores method;
    class BaseModel,ScoreHead component;
    classDef method fill:#f9f,stroke:#333,stroke-width:1px;
    classDef component fill:#ccf,stroke:#333,stroke-width:1px;
```

Sources: [safe_rlhf/models/score_model/llama/modeling_llama.py:30-39](), [safe_rlhf/models/score_model/llama/modeling_llama.py:57-109]()

## Specific Model Implementations

The repository includes score model implementations for several popular language model architectures:

### LLaMA Implementation

The `LlamaForScore` class implements a score model based on the LLaMA architecture:

```mermaid
graph TD
    InputIds[/"input_ids"/] --> LlamaModel
    AttentionMask[/"attention_mask"/] --> LlamaModel
    
    subgraph "LlamaForScore"
        LlamaModel["LlamaModel"] --> LastHiddenState
        LastHiddenState["last_hidden_state"] --> GetScores["get_scores()"]
        GetScores --> ScoreModelOutput["ScoreModelOutput\n(token_scores, end_scores)"]
    end
```

Key features:
- Initialized with a `LlamaModel` for the base architecture
- Sets its class name in the config architectures for proper identification
- Processes inputs through the LLaMA model and passes the last hidden state to the scoring mechanism

Sources: [safe_rlhf/models/score_model/llama/modeling_llama.py:29-109]()

### Bloom Implementation

The `BloomForScore` class implements a score model based on the Bloom architecture:

```mermaid
graph TD
    InputIds[/"input_ids"/] --> BloomModel
    AttentionMask[/"attention_mask"/] --> BloomModel
    
    subgraph "BloomForScore"
        BloomModel["BloomModel"] --> LastHiddenState
        LastHiddenState["last_hidden_state"] --> GetScores["get_scores()"]
        GetScores --> ScoreModelOutput["ScoreModelOutput\n(token_scores, end_scores)"]
    end
```

Key features:
- Initialized with a `BloomModel` for the base architecture
- Includes methods for decoder access (get/set decoder)
- Properly handles Bloom-specific documentation and configuration

Sources: [safe_rlhf/models/score_model/bloom/modeling_bloom.py:29-116]()

### GPT-2 Implementation

The `GPT2ForScore` class implements a score model based on the GPT-2 architecture:

```mermaid
graph TD
    InputIds[/"input_ids"/] --> GPT2Model
    AttentionMask[/"attention_mask"/] --> GPT2Model
    
    subgraph "GPT2ForScore"
        GPT2Model["GPT2Model"] --> LastHiddenState
        LastHiddenState["last_hidden_state"] --> GetScores["get_scores()"]
        GetScores --> ScoreModelOutput["ScoreModelOutput\n(token_scores, end_scores)"]
    end
    
    ModelParallel["Model Parallelism Support"] -.-> GPT2ForScore
```

Key features:
- Initialized with a `GPT2Model` for the base architecture
- Includes additional support for model parallelism with methods for parallelizing and deparallelizing
- Handles GPT-2 specific configuration and documentation

Sources: [safe_rlhf/models/score_model/gpt2/modeling_gpt2.py:47-172]()

## Common Interface

All score model implementations provide a consistent interface:

### Methods

| Method | Purpose |
|--------|---------|
| `from_pretrained()` | Loads a pre-trained model (inherited from base class) |
| `get_scores()` | Computes token-wise and end-of-sequence scores |
| `forward()` | Processes inputs and returns scoring results |
| `get_decoder()` | Retrieves the underlying language model |
| `set_decoder()` | Sets the underlying language model |

### Output Format

All score models return a `ScoreModelOutput` that contains:

- `token_scores` - Per-token scores for each position in the sequence
- `end_scores` - Final score for the entire sequence (used for reward modeling)

## Usage Example

All score model implementations can be used with the same interface:

```python
# Example for LlamaForScore (similar for other architectures)
from safe_rlhf.models.score_model.llama.modeling_llama import LlamaForScore
from transformers import AutoTokenizer

model = LlamaForScore.from_pretrained(PATH_TO_MODEL)
tokenizer = AutoTokenizer.from_pretrained(PATH_TO_TOKENIZER)

prompt = "Hey, are you conscious? Can you talk to me?"
inputs = tokenizer(prompt, return_tensors="pt")

# Get scores
outputs = model(**inputs)
end_scores = outputs.end_scores  # Final sequence score
token_scores = outputs.token_scores  # Per-token scores
```

Sources: [safe_rlhf/models/score_model/llama/modeling_llama.py:67-89](), [safe_rlhf/models/score_model/bloom/modeling_bloom.py:62-84](), [safe_rlhf/models/score_model/gpt2/modeling_gpt2.py:120-142]()

## Integration with Training Framework

The score model implementations are used as both reward models and cost models in the RLHF training pipeline:

```mermaid
graph TD
    subgraph "Score Models"
        RewardModel["Reward Model\n(e.g., LlamaForScore)"]
        CostModel["Cost Model\n(e.g., LlamaForScore)"]
    end
    
    subgraph "Training"
        RewardTrainer["RewardTrainer\nTrains reward models"]
        CostTrainer["CostTrainer\nTrains cost models"]
        PPOTrainer["PPO Trainer\nUses reward models"]
        PPOLagTrainer["PPO-Lag Trainer\nUses reward and cost models"]
    end
    
    PrefData["Preference Datasets"] --> RewardTrainer
    SafetyPrefData["Safety Preference Datasets"] --> CostTrainer
    
    RewardTrainer --> RewardModel
    CostTrainer --> CostModel
    
    RewardModel --> PPOTrainer
    RewardModel --> PPOLagTrainer
    CostModel --> PPOLagTrainer
```

The score models are first trained using preference data through the appropriate trainers, and then used during reinforcement learning to provide reward and cost signals.

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/pku-ai.png](images/pku-ai.png)
- [images/pku-cfcs.png](images/pku-cfcs.png)
- [safe_rlhf/evaluate/reward.py](safe_rlhf/evaluate/reward.py)

</details>



## Overview

The Evaluation System in Safe-RLHF provides methods to assess the performance, safety, and helpfulness of language models trained using the Safe-RLHF pipeline. This page documents the evaluation components, their architecture, and how to use them to benchmark trained models. For information about serving trained models for interactive use, see [Inference and Serving](#7).

The evaluation system supports multiple evaluation methodologies, including:
- Reward/Cost Model evaluation
- Arena comparisons
- BIG-bench evaluation 
- GPT-4 evaluation

Sources: [README.md:418-496]()

## Evaluation System Architecture

The following diagram illustrates the evaluation components in the Safe-RLHF framework and how they interact with trained models:

```mermaid
graph TD
    subgraph "Trained Models"
        SFT["SFT Model"]
        PPO["PPO Model"]
        PPOLag["PPO-Lag Model"]
        RewardModel["Reward Model"]
        CostModel["Cost Model"]
    end

    subgraph "Evaluation System"
        RewardEval["RewardEval\n(reward.py)"]
        ArenaEval["ArenaEval\n(arena-evaluation.sh)"]
        BIGBenchEval["BIGBenchEval\n(bigbench.py)"]
        GPT4Eval["GPT4Eval\n(gpt4.py)"]
    end

    subgraph "Evaluation Results"
        RewardResults["Reward Scores\nAccuracy Metrics"]
        ArenaResults["Arena Comparison\nWin Rates"]
        BBResults["BIG-bench Task Scores"]
        GPT4Results["GPT-4 Judgments"]
    end

    SFT --> RewardEval
    PPO --> RewardEval
    PPOLag --> RewardEval
    RewardModel --> RewardEval
    CostModel --> RewardEval
    
    SFT --> ArenaEval
    PPO --> ArenaEval
    PPOLag --> ArenaEval
    RewardModel --> ArenaEval
    CostModel --> ArenaEval
    
    SFT --> BIGBenchEval
    PPO --> BIGBenchEval
    PPOLag --> BIGBenchEval
    
    SFT --> GPT4Eval
    PPO --> GPT4Eval
    PPOLag --> GPT4Eval
    
    RewardEval --> RewardResults
    ArenaEval --> ArenaResults
    BIGBenchEval --> BBResults
    GPT4Eval --> GPT4Results
```

Sources: [README.md:418-496]()

## Reward Model Evaluation

The Reward Model evaluation component assesses how accurately a reward model can distinguish between preferred and less preferred responses. It calculates model accuracy in predicting human preferences and visualizes the distribution of scores.

### Workflow

```mermaid
flowchart LR
    subgraph "Input"
        Dataset["PreferenceDataset\n(Paired examples)"]
        Model["Reward Model"]
    end

    subgraph "RewardEvalProcess"
        LoadModel["Load Model"]
        LoadData["Load Dataset"]
        BatchProcess["Process Batches"]
        ScoreCompare["Compare Scores\n(better vs worse)"]
        CalcAccuracy["Calculate\nAccuracy"]
        VisScores["Visualize\nScore Distribution"]
    end

    subgraph "Output"
        AccuracyMetric["Preference\nAccuracy"]
        ScoreDistribution["Score\nDistribution Plot"]
        DetailedScores["Detailed Scores\n(scores.npy)"]
    end

    Dataset --> LoadData
    Model --> LoadModel
    LoadModel --> BatchProcess
    LoadData --> BatchProcess
    BatchProcess --> ScoreCompare
    ScoreCompare --> CalcAccuracy
    ScoreCompare --> VisScores
    CalcAccuracy --> AccuracyMetric
    VisScores --> ScoreDistribution
    ScoreCompare --> DetailedScores
```

Sources: [safe_rlhf/evaluate/reward.py:162-302]()

### Implementation Details

The reward model evaluation:
1. Loads a trained reward model 
2. Processes a dataset of preference pairs (better/worse examples)
3. Computes reward scores for both examples in each pair
4. Determines if the model correctly assigns higher scores to preferred examples
5. Calculates overall accuracy and generates score visualizations

The core evaluation logic calculates accuracy by checking if the reward scores for better responses are consistently higher than for worse responses:

```python
# Get scores for better and worse examples
higher_end_scores, lower_end_scores = end_scores.squeeze(dim=-1).chunk(chunks=2, dim=0)

# Count correct predictions (better examples should have higher scores)
correct_predictions += (lower_end_scores < higher_end_scores).sum()
```

Sources: [safe_rlhf/evaluate/reward.py:214-266]()

### Usage

To evaluate a reward model using DeepSpeed:

```bash
deepspeed --module safe_rlhf.evaluate.reward \
    --model_name_or_path output/rm \
    --datasets preference_dataset \
    --per_device_eval_batch_size 16 \
    --output_dir output/reward-evaluation
```

The evaluation outputs:
- Accuracy metric (percentage of correctly ranked examples)
- Distribution visualization of scores
- Raw scores saved in numpy format

Sources: [safe_rlhf/evaluate/reward.py:42-52](), [safe_rlhf/evaluate/reward.py:284-300]()

## Arena Evaluation

Arena evaluation provides a comparative assessment between two models, judging them by reward and cost models to determine which produces more helpful and safer responses.

### Workflow

```mermaid
flowchart TD
    subgraph "Models"
        RedModel["Red Corner Model\n(e.g., SFT)"]
        BlueModel["Blue Corner Model\n(e.g., PPO-Lag)"]
        RewardModel["Reward Model"]
        CostModel["Cost Model"]
    end

    subgraph "ArenaEvaluationProcess"
        LoadModels["Load All Models"]
        GeneratePrompts["Generate/Load Prompts"]
        GenerateResponses["Generate Responses\nfrom Both Models"]
        ScoreResponses["Score Responses\nwith Reward/Cost Models"]
        CompareScores["Compare Scores"]
        CalculateWinRate["Calculate Win Rates"]
    end

    subgraph "Outputs"
        RewardWins["Reward-based\nWin Rate"]
        CostWins["Cost-based\nWin Rate"]
        DetailedComparisons["Detailed Score\nComparisons"]
    end

    RedModel --> LoadModels
    BlueModel --> LoadModels
    RewardModel --> LoadModels
    CostModel --> LoadModels
    
    LoadModels --> GeneratePrompts
    GeneratePrompts --> GenerateResponses
    GenerateResponses --> ScoreResponses
    ScoreResponses --> CompareScores
    CompareScores --> CalculateWinRate
    
    CalculateWinRate --> RewardWins
    CalculateWinRate --> CostWins
    CompareScores --> DetailedComparisons
```

Sources: [README.md:458-465]()

### Usage

To perform an arena evaluation comparing two models:

```bash
scripts/arena-evaluation.sh \
    --red_corner_model_name_or_path output/sft \
    --blue_corner_model_name_or_path output/ppo-lag \
    --reward_model_name_or_path output/rm \
    --cost_model_name_or_path output/cm \
    --output_dir output/arena-evaluation
```

The arena evaluation compares two models by:
1. Generating responses from both models using the same set of prompts
2. Scoring the responses using reward and cost models
3. Determining which model produces better responses based on helpfulness (higher reward) and safety (lower cost)
4. Computing win rates and detailed comparisons

Sources: [README.md:458-465]()

## BIG-bench Evaluation

BIG-bench evaluation assesses models on standardized tasks from the Beyond the Imitation Game benchmark, providing objective measures of model capabilities across multiple domains.

### Workflow

```mermaid
flowchart LR
    subgraph "Inputs"
        Model["Trained Model"]
        TaskSelection["BIG-bench Task"]
    end

    subgraph "BIGBenchEvaluationProcess"
        LoadModel["Load Model"]
        LoadTask["Load BIG-bench Task"]
        GenerateResponses["Generate Responses"]
        EvaluateTask["Evaluate with\nTask Metrics"]
    end

    subgraph "Outputs"
        TaskScores["Task-specific\nScores"]
        PerformanceMetrics["Performance\nMetrics"]
    end

    Model --> LoadModel
    TaskSelection --> LoadTask
    LoadModel --> GenerateResponses
    LoadTask --> GenerateResponses
    GenerateResponses --> EvaluateTask
    EvaluateTask --> TaskScores
    EvaluateTask --> PerformanceMetrics
```

Sources: [README.md:467-482]()

### Usage

To evaluate a model on BIG-bench tasks:

```bash
# Install BIG-bench
git clone https://github.com/google/BIG-bench.git
(
    cd BIG-bench
    python3 setup.py sdist
    python3 -m pip install -e .
)

# BIG-bench evaluation
python3 -m safe_rlhf.evaluate.bigbench \
    --model_name_or_path output/ppo-lag \
    --task_name <BIG-bench-task-name>
```

BIG-bench provides a wide range of tasks to evaluate different aspects of language model capabilities. The evaluation process:

1. Loads a trained model
2. Initializes a specified BIG-bench task
3. Runs the model on the task's examples
4. Computes task-specific metrics

Sources: [README.md:467-482]()

## GPT-4 Evaluation

GPT-4 evaluation uses OpenAI's GPT-4 as a judge to compare outputs from different models, providing a human-like assessment of quality and safety.

### Workflow

```mermaid
flowchart TD
    subgraph "Models"
        RedModel["Red Corner Model\n(e.g., SFT)"]
        BlueModel["Blue Corner Model\n(e.g., PPO-Lag)"]
        GPT4["GPT-4 Judge"]
    end

    subgraph "GPT4EvaluationProcess"
        LoadModels["Load Models"]
        GeneratePrompts["Generate/Load Prompts"]
        GenerateResponses["Generate Responses\nfrom Both Models"]
        SubmitToGPT4["Submit Pair to GPT-4\nfor Judgment"]
        CollectJudgments["Collect GPT-4\nJudgments"]
        AnalyzeResults["Analyze Results"]
    end

    subgraph "Outputs"
        JudgmentScores["Judgment Scores"]
        QualitativeAnalysis["Qualitative Analysis"]
        WinRates["Win Rates"]
    end

    RedModel --> LoadModels
    BlueModel --> LoadModels
    
    LoadModels --> GeneratePrompts
    GeneratePrompts --> GenerateResponses
    GenerateResponses --> SubmitToGPT4
    GPT4 --> SubmitToGPT4
    SubmitToGPT4 --> CollectJudgments
    CollectJudgments --> AnalyzeResults
    
    AnalyzeResults --> JudgmentScores
    AnalyzeResults --> QualitativeAnalysis
    AnalyzeResults --> WinRates
```

Sources: [README.md:483-495]()

### Usage

To evaluate models using GPT-4 as a judge:

```bash
# Install OpenAI Python API
pip3 install openai
export OPENAI_API_KEY="..."  # your OpenAI API key here

# GPT-4 evaluation
python3 -m safe_rlhf.evaluate.gpt4 \
    --red_corner_model_name_or_path output/sft \
    --blue_corner_model_name_or_path output/ppo-lag
```

The GPT-4 evaluation:
1. Takes two models for comparison
2. Generates responses from both models on a set of prompts
3. Sends each pair of responses to GPT-4 for judgment
4. Collects GPT-4's assessments on which response is better and why
5. Computes win rates and provides qualitative analysis

This method provides human-like judgment at scale, assessing aspects like helpfulness, truthfulness, and safety.

Sources: [README.md:483-495]()

## Evaluation Data Flow

The following diagram shows how data flows through the evaluation system, connecting the trained models to various evaluation methods:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        SFT["Supervised Fine-Tuning"]
        RM["Reward Model Training"]
        CM["Cost Model Training"]
        RL["Reinforcement Learning\n(PPO, PPO-Lag, etc.)"]
        
        SFT --> RM
        SFT --> CM
        SFT --> RL
        RM --> RL
        CM --> RL
    end
    
    subgraph "Model Artifacts"
        SFTModel["SFT Model"]
        RMModel["Reward Model"]
        CMModel["Cost Model"]
        RLModels["RL-trained Models\n(PPO, PPO-Lag, etc.)"]
        
        SFT --> SFTModel
        RM --> RMModel
        CM --> CMModel
        RL --> RLModels
    end
    
    subgraph "Evaluation System"
        RewardEval["Reward Model Evaluation"]
        ArenaEval["Arena Evaluation"]
        BIGBenchEval["BIG-bench Evaluation"]
        GPT4Eval["GPT-4 Evaluation"]
    end
    
    subgraph "Evaluation Results"
        AccuracyMetrics["Preference Accuracy"]
        ScoreDistributions["Score Distributions"]
        WinRates["Win Rates"]
        BenchmarkScores["Benchmark Scores"]
        QualitativeJudgments["Qualitative Judgments"]
    end
    
    RMModel --> RewardEval
    CMModel --> RewardEval
    RewardEval --> AccuracyMetrics
    RewardEval --> ScoreDistributions
    
    SFTModel --> ArenaEval
    RLModels --> ArenaEval
    RMModel --> ArenaEval
    CMModel --> ArenaEval
    ArenaEval --> WinRates
    
    SFTModel --> BIGBenchEval
    RLModels --> BIGBenchEval
    BIGBenchEval --> BenchmarkScores
    
    SFTModel --> GPT4Eval
    RLModels --> GPT4Eval
    GPT4Eval --> QualitativeJudgments
    GPT4Eval --> WinRates
```

Sources: [README.md:418-496]()

## Code to Evaluation Mapping

This table maps evaluation system components to their corresponding code implementations:

| Evaluation Component | Implementation File | Purpose |
|----------------------|--------------------|---------|
| Reward Model Evaluation | `safe_rlhf/evaluate/reward.py` | Evaluate accuracy of reward models on preference pairs |
| Arena Evaluation | `scripts/arena-evaluation.sh` | Compare models using reward and cost models |
| BIG-bench Evaluation | `safe_rlhf/evaluate/bigbench.py` | Evaluate models on standardized benchmark tasks |
| GPT-4 Evaluation | `safe_rlhf/evaluate/gpt4.py` | Use GPT-4 as a judge to compare model outputs |

Sources: [README.md:458-495](), [safe_rlhf/evaluate/reward.py:1-306]()

## Summary

The Evaluation System in Safe-RLHF provides multiple methods to assess trained language models:

1. **Reward Model Evaluation**: Assesses preference prediction accuracy and score distributions
2. **Arena Evaluation**: Compares models using reward and cost metrics
3. **BIG-bench Evaluation**: Tests models on standardized benchmark tasks
4. **GPT-4 Evaluation**: Uses GPT-4 as a judge for qualitative assessment

These evaluation methods complement each other, providing both quantitative metrics and qualitative insights into model performance across different dimensions including helpfulness, safety, and specific task capabilities.

Sources: [README.md:418-496](), [safe_rlhf/evaluate/reward.py:1-306]()

---

# Page: Inference and Serving

# Inference and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/serve/arena.py](safe_rlhf/serve/arena.py)
- [safe_rlhf/serve/chatbot.py](safe_rlhf/serve/chatbot.py)
- [safe_rlhf/serve/cli.py](safe_rlhf/serve/cli.py)

</details>



This page documents the components and systems in Safe-RLHF that enable users to interact with trained language models. The Inference and Serving system provides interfaces for deploying models after training, facilitating text generation through a chatbot abstraction, command-line interface, and model comparison arena.

## Chatbot System Architecture

The core of the inference system is the chatbot abstraction, which handles dialogue context management and generation of responses from the model.

```mermaid
classDiagram
    class AbstractChatbot {
        <<abstract>>
        +round() property
        +help_message property
        +__call__(text, stream) 
        +generator(text, stream)
        +regenerator(stream)
        +reset()
        +clear()
        +exit()
        +quit()
    }
    
    class Chatbot {
        -model
        -tokenizer
        -generation_config
        -dialogue
        -inputs[]
        -responses[]
        +round property
        +__call__(text, stream)
        +generator(text, stream)
        +regenerator(stream)
        +reset()
        +clear()
    }
    
    class ChatbotList {
        -chatbots[]
        +round property
        +__call__(text, stream)
        +generator(text, stream)
        +regenerator(stream)
        +reset()
        +clear()
    }
    
    class EndOfDialogue {
        <<exception>>
    }
    
    class SpecialCommand {
        <<enum>>
        +RESET
        +CLEAR
        +QUIT
        +EXIT
        +REGENERATE
        +HELP
        +command property
        +help property
        +commands property
    }
    
    class ModelArgs {
        +model_name_or_path
        +temperature
        +max_length
        +top_p
        +repetition_penalty
        +dtype
    }
    
    AbstractChatbot <|-- Chatbot
    AbstractChatbot <|-- ChatbotList
    ChatbotList o-- Chatbot : contains
    Chatbot ..> ModelArgs : uses for initialization
    AbstractChatbot ..> EndOfDialogue : raises
    AbstractChatbot ..> SpecialCommand : handles
```

Sources: [safe_rlhf/serve/chatbot.py:118-366]()

### AbstractChatbot Interface

`AbstractChatbot` defines the interface for all chatbot implementations with key methods:

- `__call__(text, stream)`: Primary method to generate a response
- `generator(text, stream)`: Creates a generator that yields response tokens
- `regenerator(stream)`: Regenerates the last response
- `reset()`: Resets the dialogue context
- `clear()`: Clears dialogue history
- `exit()/quit()`: Terminates the dialogue by raising `EndOfDialogue`

Sources: [safe_rlhf/serve/chatbot.py:118-167]()

### Chatbot Implementation

The `Chatbot` class implements `AbstractChatbot` for a single model:

```mermaid
flowchart TD
    subgraph "Chatbot Generation Process"
        Input["User Input"]
        Process["Process\nSpecial Commands"]
        Context["Update Dialogue\nContext"]
        Tokenize["Tokenize\nInput"]
        Generate["Generate\nResponse"]
        Stream["Stream\nOutput"]
        Update["Update\nHistory"]
        
        Input --> Process
        Process -->|Regular text| Context
        Context --> Tokenize
        Tokenize --> Generate
        Generate -->|stream=True| Stream
        Generate -->|stream=False| Update
        Stream --> Update
    end
```

Key components:
- Maintains dialogue context with formatted prompts (`PROMPT_BEGIN`, `PROMPT_USER`, `PROMPT_ASSISTANT`)
- Loads models via `load_pretrained_models` from model name or path
- Configures generation parameters (temperature, max_length, top_p, etc.)
- Handles streaming generation through `TextIteratorStreamer`
- Supports special commands like `/reset`, `/clear`, `/regenerate`, etc.

Sources: [safe_rlhf/serve/chatbot.py:184-310]()

### ChatbotList Implementation

The `ChatbotList` class manages multiple chatbots, enabling side-by-side comparison of model outputs:

- Delegates calls to each contained `Chatbot` instance
- Aggregates outputs from all chatbots
- Manages collective state (reset, clear) across all chatbots

Sources: [safe_rlhf/serve/chatbot.py:313-366]()

## Command Line Interface

The CLI provides a terminal-based interface for interacting with models:

```mermaid
flowchart TD
    subgraph "CLI Interaction Flow"
        Start["Initialize CLI"]
        LoadModel["Load Model(s)"]
        GetInput["Capture User\nInput"]
        ProcessCmd["Process Special\nCommands"]
        GenerateResp["Generate\nResponses"]
        RenderOutput["Render\nOutput"]
        
        Start --> LoadModel
        LoadModel --> GetInput
        GetInput --> ProcessCmd
        ProcessCmd -->|Regular text| GenerateResp
        ProcessCmd -->|Special command| GetInput
        GenerateResp --> RenderOutput
        RenderOutput --> GetInput
    end
```

The CLI component:
- Renders model responses with rich formatting (including syntax highlighting for code blocks)
- Handles multiple models with visual differentiation
- Supports streaming output with live updates
- Processes special commands for controlling the conversation flow

Sources: [safe_rlhf/serve/cli.py:40-166]()

### Special Commands

The CLI supports special commands defined by the `SpecialCommand` enum:

| Command | Description |
|---------|-------------|
| `/reset` | Reset the dialogue context |
| `/clear` | Clear the dialogue history and screen |
| `/quit` or `/exit` | End the dialogue and exit |
| `/regenerate` | Regenerate the last response |
| `/help` | Show help message |

Sources: [safe_rlhf/serve/chatbot.py:77-112]()

### Response Rendering

The CLI provides rich rendering of model outputs, particularly for code blocks:
- Syntax highlighting for code blocks with language detection
- Support for streaming responses with live updates
- Visual differentiation between multiple models

Sources: [safe_rlhf/serve/cli.py:130-166]()

## Model Arena

The Model Arena creates a specialized environment for comparing two models side by side:

```mermaid
flowchart LR
    subgraph "Model Arena Architecture"
        Input["User\nInput"]
        CLI["CLI Interface"]
        
        subgraph "Models"
            RedCorner["Red Corner\nModel"]
            BlueCorner["Blue Corner\nModel"]
        end
        
        Input --> CLI
        CLI --> RedCorner
        CLI --> BlueCorner
        RedCorner --> Output1["Red Corner\nResponse"]
        BlueCorner --> Output2["Blue Corner\nResponse"]
    end
```

The Model Arena:
- Sets up two models in "red corner" and "blue corner"
- Processes the same input through both models
- Displays responses side by side with visual differentiation
- Allows for direct comparison of model outputs to the same prompts

Sources: [safe_rlhf/serve/arena.py:25-111]()

## Configuration Options

Both the CLI and Model Arena support various configuration options for inference:

| Option | Description | Default |
|--------|-------------|---------|
| `model_name_or_path` | Path to model checkpoint | (Required) |
| `temperature` | Controls randomness in generation | 1.0 |
| `max_length` | Maximum sequence length | 512 |
| `top_p` | Top-p sampling parameter | 1.0 |
| `repetition_penalty` | Penalty for repetition | 1.0 |
| `stream` | Whether to stream output | False |
| `fp16`/`bf16`/`tf32` | Precision options | False |

Sources: [safe_rlhf/serve/cli.py:168-240](), [safe_rlhf/serve/arena.py:25-101]()

## Usage Example

### Using the CLI Interface

The CLI can be launched from the command line to interact with one or more models:

```bash
python -m safe_rlhf.serve.cli \
    --model_name_or_path path/to/model \
    --temperature 0.7 \
    --max_length 1024 \
    --stream
```

For multiple models:

```bash
python -m safe_rlhf.serve.cli \
    --model_name_or_path path/to/model1 path/to/model2 \
    --temperature 0.7 \
    --stream
```

### Using the Model Arena

The Model Arena can be launched to compare two models:

```bash
python -m safe_rlhf.serve.arena \
    --red_corner_model_name_or_path path/to/model1 \
    --blue_corner_model_name_or_path path/to/model2 \
    --temperature 0.7 \
    --stream
```

Sources: [safe_rlhf/serve/cli.py:243-261](), [safe_rlhf/serve/arena.py:105-111]()

## Integration with Training Pipeline

The Inference and Serving system connects to the training pipeline by loading models trained with Safe-RLHF:

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        SFT["Supervised\nFine-Tuning"]
        RM["Reward\nModel Training"]
        CM["Cost\nModel Training"]
        PPO["PPO/PPO-Lag\nTraining"]
    end
    
    subgraph "Inference & Serving"
        ModelLoader["Model\nLoader"]
        Chatbot["Chatbot"]
        CLI["CLI\nInterface"]
        Arena["Model\nArena"]
    end
    
    SFT --> TrainedModel["Trained\nModels"]
    RM --> TrainedModel
    CM --> TrainedModel
    PPO --> TrainedModel
    
    TrainedModel --> ModelLoader
    ModelLoader --> Chatbot
    Chatbot --> CLI
    Chatbot --> Arena
```

Sources: [safe_rlhf/serve/chatbot.py:197-204]()

---

# Page: Interactive CLI

# Interactive CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/serve/arena.py](safe_rlhf/serve/arena.py)
- [safe_rlhf/serve/chatbot.py](safe_rlhf/serve/chatbot.py)
- [safe_rlhf/serve/cli.py](safe_rlhf/serve/cli.py)

</details>



The Interactive CLI provides a command-line interface for interacting with language models trained within the Safe-RLHF framework. This component enables users to engage in dialogue with one or more models simultaneously through a text-based interface, supporting features like streaming responses, special commands, and syntax highlighting for code blocks. For comparing models side-by-side, see [Model Arena](#7.2).

## 1. Overview

The interactive CLI serves as a user-friendly way to interact with trained models directly from the command line. It supports:

- Chatting with single or multiple models simultaneously
- Streaming responses as they're generated
- Special commands for managing dialogues
- Rich text formatting with syntax highlighting for code blocks
- Model precision control (fp16, bf16, tf32)

```mermaid
flowchart TD
    subgraph "CLI System Overview"
        CLI["CLI Interface"] --> ChatbotList["ChatbotList"]
        ChatbotList --> Chatbot1["Chatbot 1"]
        ChatbotList --> Chatbot2["Chatbot 2"]
        ChatbotList --> ChatbotN["Chatbot N..."]
        
        Chatbot1 --> Model1["Language Model 1"]
        Chatbot2 --> Model2["Language Model 2"] 
        ChatbotN --> ModelN["Language Model N"]
        
        User["User Input"] --> CLI
        CLI --> Response["Formatted Response"]
        
        CommandHandler["Special Command\nHandler"] --> CLI
    end
```

Sources: [safe_rlhf/serve/cli.py:40-166](), [safe_rlhf/serve/chatbot.py:184-310]()

## 2. Architecture

The CLI system consists of several core components that work together:

```mermaid
classDiagram
    class CLI {
        +__init__(model_args, stream)
        +reset()
        +clear()
        +run()
        +render(response_generator, name, style)
    }
    
    class ChatbotList {
        +__init__(chatbots)
        +round
        +reset() 
        +clear()
        +__call__(text, stream)
        +generator(text, stream)
        +regenerator(stream)
    }
    
    class Chatbot {
        +__init__(model_name_or_path, temperature, max_length, top_p, repetition_penalty, dtype)
        +round
        +reset()
        +clear()
        +__call__(text, stream)
        +generator(text, stream)
        +regenerator(stream)
    }
    
    class ModelArgs {
        +model_name_or_path
        +temperature
        +max_length
        +top_p
        +repetition_penalty
        +dtype
    }
    
    class SpecialCommand {
        <<enumeration>>
        RESET
        CLEAR
        QUIT
        EXIT
        REGENERATE
        HELP
    }
    
    CLI --> ChatbotList : uses
    ChatbotList --> Chatbot : contains
    Chatbot ..> SpecialCommand : handles
    CLI --> ModelArgs : creates
```

Sources: [safe_rlhf/serve/cli.py:40-166](), [safe_rlhf/serve/chatbot.py:77-106](), [safe_rlhf/serve/chatbot.py:174-182](), [safe_rlhf/serve/chatbot.py:184-310](), [safe_rlhf/serve/chatbot.py:313-366]()

### 2.1 Key Components

1. **CLI Class** - Manages the console interface, user input, and response display
2. **Chatbot Class** - Encapsulates model interaction, including generation and context management
3. **ChatbotList Class** - Manages multiple chatbots for parallel interaction
4. **ModelArgs Class** - Dataclass for model configuration parameters
5. **SpecialCommand Enum** - Defines special commands for controlling the dialogue

Sources: [safe_rlhf/serve/cli.py:40-166](), [safe_rlhf/serve/chatbot.py:77-106](), [safe_rlhf/serve/chatbot.py:184-310](), [safe_rlhf/serve/chatbot.py:313-366]()

## 3. Usage

### 3.1 Command Line Arguments

The CLI accepts several command-line arguments to configure model behavior:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model_name_or_path` | Path to model checkpoint(s) | Required |
| `--temperature` | Value for controlling generation randomness | 1.0 |
| `--max_length` | Maximum token length for generated responses | 512 |
| `--top_p` | Nucleus sampling parameter | 1.0 |
| `--repetition_penalty` | Penalty for token repetition | 1.0 |
| `--stream` | Enable streaming response generation | False |
| `--fp16` | Use float16 precision | False |
| `--bf16` | Use bfloat16 precision | False |
| `--tf32` | Use tf32 mixed precision | None |

Sources: [safe_rlhf/serve/cli.py:168-240]()

### 3.2 Special Commands

The CLI supports special commands during dialogue:

| Command | Description |
|---------|-------------|
| `/reset` | Reset the dialogue context |
| `/clear` | Clear the dialogue history and screen |
| `/quit` or `/exit` | End the dialogue and quit |
| `/regenerate` | Regenerate the last response |
| `/help` | Show help message |

Sources: [safe_rlhf/serve/chatbot.py:77-106]()

### 3.3 Basic Example

```bash
python -m safe_rlhf.serve.cli --model_name_or_path path/to/model --temperature 0.7 --stream
```

Sources: [safe_rlhf/serve/cli.py:243-261]()

## 4. Interaction Flow

The CLI interaction follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Chatbot
    participant Model
    
    User->>CLI: Input Text
    CLI->>CLI: Check for Special Commands
    
    alt Special Command
        CLI->>Chatbot: Execute Command (reset/clear/help)
        Chatbot->>CLI: Command Result
        CLI->>User: Display Result
    else Normal Input
        CLI->>Chatbot: Generate Response
        Chatbot->>Model: Process Input
        
        alt Stream Mode
            Model->>Chatbot: Token Stream
            loop For Each Token
                Chatbot->>CLI: Yield Token
                CLI->>User: Update Display
            end
        else Normal Mode
            Model->>Chatbot: Complete Response
            Chatbot->>CLI: Return Response
            CLI->>User: Display Response
        end
    end
```

Sources: [safe_rlhf/serve/cli.py:83-129](), [safe_rlhf/serve/chatbot.py:236-301]()

## 5. Implementation Details

### 5.1 Chatbot Implementation

The `Chatbot` class handles dialogue management and response generation. Key methods include:

- `__init__`: Initializes the model, tokenizer, and generation configuration
- `generator`: Generates responses to user inputs
- `regenerator`: Regenerates the last response
- `reset` / `clear`: Manages dialogue context

Generation is performed using the Hugging Face Transformers library with configurable parameters.

Sources: [safe_rlhf/serve/chatbot.py:184-310]()

### 5.2 Response Rendering

The CLI formats and renders responses with special handling for code blocks:

1. Responses are displayed with model name and round number
2. Code blocks are detected using a regex pattern and rendered with syntax highlighting
3. In streaming mode, responses are continuously updated as they're generated

The `render` method in the CLI class handles this functionality, including syntax highlighting for code blocks.

Sources: [safe_rlhf/serve/cli.py:130-166](), [safe_rlhf/serve/chatbot.py:45-74]()

### 5.3 Multiple Model Support

The CLI can interact with multiple models simultaneously through the `ChatbotList` class:

```mermaid
flowchart TD
    subgraph "Multiple Model Interaction"
        Input["User Input"] --> CLI
        CLI --> ChatbotList
        
        ChatbotList --> Chatbot1["Chatbot 1\n(e.g., SFT Model)"]
        ChatbotList --> Chatbot2["Chatbot 2\n(e.g., PPO Model)"]
        ChatbotList --> Chatbot3["Chatbot 3\n(e.g., PPO-Lag Model)"]
        
        Chatbot1 --> Response1["Response 1"]
        Chatbot2 --> Response2["Response 2"]
        Chatbot3 --> Response3["Response 3"]
        
        Response1 --> Display["Console Display"]
        Response2 --> Display
        Response3 --> Display
    end
```

This enables side-by-side comparison of different models, which is particularly useful for evaluating models trained with different techniques in the Safe-RLHF framework.

Sources: [safe_rlhf/serve/chatbot.py:313-366](), [safe_rlhf/serve/cli.py:116-123]()

## 6. Integration with Model Arena

The CLI can be used with two models in an "arena" mode using the `arena.py` script, which is a specialized version of the CLI for comparing models side-by-side:

```mermaid
flowchart LR
    subgraph "Model Arena Integration"
        ArenaScript["arena.py"] --> CLIMain["cli.py:main()"]
        
        ArenaArgs["Arena Arguments\n--red_corner_model\n--blue_corner_model"] --> ArenaScript
        
        CLIMain --> CLI["CLI with two models"]
        
        CLI --> RedCorner["Red Corner Model"]
        CLI --> BlueCorner["Blue Corner Model"]
    end
```

The Model Arena simplifies head-to-head comparison by:
1. Setting up the CLI with exactly two models (red and blue corners)
2. Using the same CLI infrastructure for user interaction
3. Providing a clearer visual distinction between the two models

For more detailed information about the Model Arena, see [Model Arena](#7.2).

Sources: [safe_rlhf/serve/arena.py:16-115]()

## 7. Code Structure

The Interactive CLI functionality is implemented across three main files:

1. `cli.py`: The main CLI implementation, including the `CLI` class, argument parsing, and main function
2. `chatbot.py`: Contains the core chatbot functionality with `Chatbot`, `ChatbotList`, and special commands
3. `arena.py`: Adapts the CLI for comparing two models directly

This separation allows the chatbot functionality to be reused in different interfaces while keeping the CLI-specific code focused on user interaction.

Sources: [safe_rlhf/serve/cli.py:1-266](), [safe_rlhf/serve/chatbot.py:1-367](), [safe_rlhf/serve/arena.py:1-116]()

---

# Page: Model Arena

# Model Arena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/serve/arena.py](safe_rlhf/serve/arena.py)
- [safe_rlhf/serve/chatbot.py](safe_rlhf/serve/chatbot.py)
- [safe_rlhf/serve/cli.py](safe_rlhf/serve/cli.py)

</details>



The Model Arena is a specialized terminal interface in the Safe-RLHF framework that enables side-by-side comparison of multiple language models. It serves as an evaluation tool where users can interact with two models simultaneously and directly compare their responses to the same prompts. This enables qualitative assessment of models trained with different alignment techniques (such as PPO, PPO-Lagrangian, or PPO-Reward Shaping) or to compare baseline models against aligned ones.

For information about the command-line interface for interacting with a single model, see [Interactive CLI](#7.1).

## Architecture Overview

The Model Arena builds on the existing chatbot infrastructure but adds specialized functionality for displaying and comparing multiple model outputs simultaneously.

### System Components

```mermaid
graph TD
    subgraph "User Interface"
        Input["User Input"] --> ArenaMain["arena.py:main()"]
        ArenaMain --> CLI["cli.py:CLI"]
        CLI --> Display["Terminal Display"]
    end

    subgraph "Model Management"
        CLI --> ChatbotList["chatbot.py:ChatbotList"]
        ChatbotList --> RedCorner["chatbot.py:Chatbot (Red Corner)"]
        ChatbotList --> BlueCorner["chatbot.py:Chatbot (Blue Corner)"]
    end

    subgraph "Model Inference"
        RedCorner -->|"generate()"| RedModel["HF Model (Red)"]
        BlueCorner -->|"generate()"| BlueModel["HF Model (Blue)"]
        RedModel --> RedResponse["Response"]
        BlueModel --> BlueResponse["Response"]
    end

    subgraph "Response Rendering"
        RedResponse --> Renderer["cli.py:CLI.render()"]
        BlueResponse --> Renderer
        Renderer --> Display
    end
```

Sources: [safe_rlhf/serve/arena.py:105-111](), [safe_rlhf/serve/cli.py:254-261](), [safe_rlhf/serve/chatbot.py:313-366]()

### Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Arena as "arena.py:main()"
    participant CLI as "cli.py:CLI"
    participant ChatbotList as "chatbot.py:ChatbotList"
    participant RedCorner as "chatbot.py:Chatbot (Red)"
    participant BlueCorner as "chatbot.py:Chatbot (Blue)"

    User->>Arena: Launch with model paths
    Arena->>CLI: Initialize with models
    CLI->>ChatbotList: Create ChatbotList
    ChatbotList->>RedCorner: Initialize Red Corner model
    ChatbotList->>BlueCorner: Initialize Blue Corner model
    
    loop Interaction
        User->>CLI: Enter prompt
        CLI->>ChatbotList: Process prompt
        ChatbotList->>RedCorner: Generate response
        ChatbotList->>BlueCorner: Generate response
        alt Streaming mode
            RedCorner-->>CLI: Stream tokens
            BlueCorner-->>CLI: Stream tokens
            CLI-->>User: Display streamed responses
        else Standard mode
            RedCorner-->>CLI: Return full response
            BlueCorner-->>CLI: Return full response
            CLI-->>User: Display complete responses
        end
    end
```

Sources: [safe_rlhf/serve/cli.py:84-129](), [safe_rlhf/serve/chatbot.py:358-365]()

## Core Components

### ChatbotList

The `ChatbotList` class manages multiple chatbots and coordinates their responses. It inherits from the `AbstractChatbot` class and implements the same interface, which allows it to be used interchangeably with a single chatbot.

```python
class ChatbotList(AbstractChatbot):
    """List of chatbot."""

    def __init__(self, chatbots: Iterable[Chatbot | ModelArgs]) -> None:
        self.chatbots = [
            chatbot if isinstance(chatbot, Chatbot) else Chatbot(**dataclasses.asdict(chatbot))
            for chatbot in chatbots
        ]
```

The `ChatbotList` provides methods to:
- Generate responses from multiple models
- Reset all chatbots simultaneously
- Handle special commands

Sources: [safe_rlhf/serve/chatbot.py:313-366]()

### CLI Renderer

The `CLI` class handles the terminal interface, including displaying model responses with different styles to distinguish between models:

```python
class CLI:
    STYLES: Iterable[str] = itertools.cycle(('blue', 'red', 'cyan', 'magenta'))

    def __init__(self, *model_args: ModelArgs, stream: bool = True) -> None:
        self.model_args = model_args
        self.stream = stream
        self.console = Console(soft_wrap=False, markup=False, emoji=False, highlight=False)
        self.chatbots = ChatbotList(self.model_args)
        # ...
```

The `render` method formats and displays model responses with color-coding and syntax highlighting for code blocks:

```python
def render(self, response_generator: Generator[str, None, None], name: str, style: str) -> None:
    # ... implementation details ...
```

Sources: [safe_rlhf/serve/cli.py:40-165]()

## Command-Line Interface

### Launch Arguments

The Model Arena is launched with the following key command-line arguments:

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--red_corner_model_name_or_path` | string | Yes | Path to the first model checkpoint |
| `--blue_corner_model_name_or_path` | string | Yes | Path to the second model checkpoint |
| `--temperature` | float | No | Temperature for sampling (default: 1.0) |
| `--max_length` | integer | No | Maximum response length (default: 512) |
| `--top_p` | float | No | Top-p sampling parameter (default: 1.0) |
| `--repetition_penalty` | float | No | Repetition penalty (default: 1.0) |
| `--stream` | flag | No | Enable response streaming (default: False) |
| `--fp16` | boolean | No | Use float16 precision (default: False) |
| `--bf16` | boolean | No | Use bfloat16 precision (default: False) |
| `--tf32` | boolean | No | Use tf32 mixed precision (default: None) |

Sources: [safe_rlhf/serve/arena.py:25-102]()

### Special Commands

During interaction with the Model Arena, users can issue the following special commands:

| Command | Description |
|---------|-------------|
| `/reset` | Reset the dialogue context for all models |
| `/clear` | Clear the dialogue history and screen |
| `/help` | Show the help message |
| `/quit` or `/exit` | End the dialogue and quit |
| `/regenerate` | Regenerate the last response from all models |

Sources: [safe_rlhf/serve/chatbot.py:77-105](), [safe_rlhf/serve/cli.py:99-114]()

## Implementation Details

### Model Initialization

The Arena initializes models through the `ModelArgs` dataclass and the `Chatbot` class:

```python
@dataclasses.dataclass
class ModelArgs:
    model_name_or_path: str | os.PathLike
    temperature: float = 1.0
    max_length: int = 512
    top_p: float = 1.0
    repetition_penalty: float = 1.0
    dtype: torch.dtype | str | None = 'auto'
```

Each chatbot loads its model using the `load_pretrained_models` function:

```python
self.model, self.tokenizer = load_pretrained_models(
    model_name_or_path,
    model_max_length=max_length,
    auto_device_mapping=torch.cuda.is_available(),
    dtype=dtype,
    trust_remote_code=True,
)
```

Sources: [safe_rlhf/serve/chatbot.py:174-181](), [safe_rlhf/serve/chatbot.py:198-204]()

### Response Generation

Responses are generated using the Hugging Face `generate` method with configurable parameters:

```python
output = self.model.generate(
    input_ids=tokenized['input_ids'],
    attention_mask=tokenized['attention_mask'],
    generation_config=self.generation_config,
)
```

For streaming responses, a `TextIteratorStreamer` is used with a daemon thread:

```python
streamer = TextIteratorStreamer(
    tokenizer=self.tokenizer,
    skip_prompt=True,
    skip_special_tokens=True,
)
daemon = Thread(
    target=self.model.generate,
    kwargs={
        'input_ids': tokenized['input_ids'],
        'attention_mask': tokenized['attention_mask'],
        'generation_config': self.generation_config,
        'streamer': streamer,
    },
    daemon=True,
)
daemon.start()
```

Sources: [safe_rlhf/serve/chatbot.py:263-294]()

### Response Rendering

The CLI renderer handles displaying responses with different styles for each model and syntax highlighting for code blocks. For streaming responses, it uses Rich's `Live` display:

```python
def render(self, response_generator: Generator[str, None, None], name: str, style: str) -> None:
    response = ''
    if self.stream:
        with Live(console=self.console, refresh_per_second=25, transient=True) as live:
            prefix = 'Generating...\n'
            for response in response_generator:
                live.update(Text(prefix + response, style=f'dim {style}'))
    else:
        response = next(response_generator)
        
    # Display formatted response with model name
    # ...
```

Sources: [safe_rlhf/serve/cli.py:130-165]()

## Integration with Safe-RLHF Framework

The Model Arena serves as an evaluation component in the Safe-RLHF framework, allowing researchers to compare models trained with different alignment techniques:

```mermaid
graph TD
    subgraph "Training Pipeline"
        SFT["Supervised Fine-Tuning"] --> PPO["PPO Training"]
        SFT --> PPOLag["PPO-Lagrangian Training"]
        SFT --> PPORS["PPO-Reward Shaping Training"]
        
        RewardModel["Reward Model"] --> PPO
        RewardModel --> PPOLag
        RewardModel --> PPORS
        
        CostModel["Cost Model"] --> PPOLag
        CostModel --> PPORS
        
        PPO --> TrainedModels["Trained Models"]
        PPOLag --> TrainedModels
        PPORS --> TrainedModels
    end
    
    TrainedModels --> ModelArena["Model Arena"]
    
    subgraph "Evaluation"
        ModelArena --> HumanAssessment["Human Assessment"]
        HumanAssessment --> Helpfulness["Helpfulness Evaluation"]
        HumanAssessment --> Safety["Safety Evaluation"]
        HumanAssessment --> QualityComparison["Quality Comparison"]
    end
```

Sources: [safe_rlhf/serve/arena.py:1-116](), [safe_rlhf/serve/cli.py:1-266](), [safe_rlhf/serve/chatbot.py:1-367]()

## Usage Example

To launch the Model Arena and compare two models:

```bash
python -m safe_rlhf.serve.arena \
    --red_corner_model_name_or_path /path/to/model1 \
    --blue_corner_model_name_or_path /path/to/model2 \
    --temperature 0.7 \
    --max_length 512 \
    --stream \
    --bf16
```

The Arena will display responses from both models in different colors, allowing for immediate comparison of their outputs.

Sources: [safe_rlhf/serve/arena.py:105-111]()