<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · page 1 Overview · fetched 2026-12-07 -->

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

