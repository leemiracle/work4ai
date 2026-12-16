<!-- source: DeepWiki mcp.deepwiki.com · repo kzl/decision-transformer · page 3 Gym Implementation · fetched 2026-11-13 -->

# Gym Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/decision_transformer/models/decision_transformer.py](gym/decision_transformer/models/decision_transformer.py)
- [gym/experiment.py](gym/experiment.py)

</details>



## Purpose and Scope

This document provides an overview of the Decision Transformer implementation for OpenAI Gym environments. The Gym implementation focuses on applying the Decision Transformer architecture to continuous control tasks using offline reinforcement learning datasets. It includes data handling, model definition, training procedures, and evaluation methods specific to Gym environments.

For details about the specific model architecture, see [Gym: Model Design](#3.1). For training specifics, see [Gym: Training Process](#3.2).

## Architecture Overview

The Gym implementation represents a complete pipeline for training and evaluating Decision Transformer models on standard continuous control benchmarks. It supports both Decision Transformer (DT) and Behavior Cloning (BC) models as baselines.

```mermaid
flowchart TD
    subgraph "Data Handling"
        d4rl["D4RL Datasets"]
        dataset["Dataset Loading"]
        batch["get_batch Function"]
        d4rl --> dataset
        dataset --> batch
    end
    
    subgraph "Model Architecture"
        dt["DecisionTransformer"]
        bc["MLPBCModel (Baseline)"]
    end
    
    subgraph "Training"
        seq_trainer["SequenceTrainer"]
        act_trainer["ActTrainer"]
        dt --> seq_trainer
        bc --> act_trainer
        batch --> seq_trainer
        batch --> act_trainer
    end
    
    subgraph "Evaluation"
        eval_episode["evaluate_episode"]
        eval_episode_rtg["evaluate_episode_rtg"]
        seq_trainer --> eval_episode_rtg
        act_trainer --> eval_episode
    end
    
    subgraph "Environments"
        hopper["Hopper-v3"]
        cheetah["HalfCheetah-v3"]
        walker["Walker2d-v3"]
        reacher["Reacher2d"]
    end
    
    eval_episode_rtg --> hopper
    eval_episode_rtg --> cheetah
    eval_episode_rtg --> walker
    eval_episode_rtg --> reacher
    eval_episode --> hopper
    eval_episode --> cheetah
    eval_episode --> walker
    eval_episode --> reacher
```

Sources: [gym/experiment.py:1-308](), [gym/decision_transformer/models/decision_transformer.py:1-141]()

## Key Components

### Decision Transformer Model

The Decision Transformer is the core model used in the Gym implementation. It's a transformer-based architecture that treats reinforcement learning as a sequence modeling problem.

```mermaid
classDiagram
    class DecisionTransformer {
        +state_dim: int
        +act_dim: int
        +hidden_size: int
        +max_length: int
        +max_ep_len: int
        +transformer: GPT2Model
        +embed_timestep: Embedding
        +embed_return: Linear
        +embed_state: Linear
        +embed_action: Linear
        +predict_state: Linear
        +predict_action: Sequential
        +predict_return: Linear
        +forward(states, actions, rewards, returns_to_go, timesteps, attention_mask)
        +get_action(states, actions, rewards, returns_to_go, timesteps)
    }
```

The model architecture:
1. **Input Embeddings**: Separate embedding layers for states, actions, returns-to-go, and timesteps
2. **Transformer Backbone**: Modified GPT-2 architecture
3. **Output Heads**: Separate prediction heads for states, actions, and returns

The model receives sequences of states, actions, and returns-to-go as input and predicts the next action to take to achieve the desired return.

Sources: [gym/decision_transformer/models/decision_transformer.py:11-141]()

### Dataset Handling

The Gym implementation loads datasets from the D4RL (Datasets for Deep Offline Reinforcement Learning) benchmark, which provides standardized datasets for various continuous control tasks.

```mermaid
flowchart LR
    subgraph "Dataset Pipeline"
        data["D4RL Dataset (.pkl)"]
        trajectories["Trajectories List"]
        sorting["Sort by Return"]
        sampling["Weighted Sampling"]
        batch["Batch Processing"]
        
        data --> trajectories
        trajectories --> sorting
        sorting --> sampling
        sampling --> batch
    end
```

Key dataset operations:
1. **Loading**: Pickle files containing pre-recorded trajectories
2. **Normalization**: State normalization based on dataset statistics
3. **Trajectory Selection**: Option to use only top performing trajectories
4. **Batch Sampling**: Weighted sampling based on trajectory lengths
5. **Sequence Processing**: Extracting and padding fixed-length sequences

Sources: [gym/experiment.py:68-164]()

### Training Process

The Gym implementation includes two types of trainers:

1. **SequenceTrainer**: For training the Decision Transformer model
2. **ActTrainer**: For training the behavior cloning baseline

```mermaid
flowchart TD
    subgraph "SequenceTrainer Flow"
        get_batch["get_batch()"]
        model["DecisionTransformer Model"]
        optimizer["AdamW Optimizer"]
        scheduler["LR Scheduler"]
        loss["MSE Loss on Actions"]
        eval["Evaluation Functions"]
        
        get_batch --> model
        model --> loss
        loss --> optimizer
        optimizer --> scheduler
        scheduler --> eval
    end
```

The training process involves:
1. **Batch Generation**: Creating batches of state-action-return sequences
2. **Forward Pass**: Running the model to predict actions
3. **Loss Calculation**: Computing MSE between predicted and actual actions
4. **Optimization**: Updating model weights using Adam optimizer
5. **Evaluation**: Periodically evaluating model performance

Sources: [gym/experiment.py:236-280]()

### Evaluation

The model is evaluated on the target environment using the following functions:

1. **evaluate_episode_rtg**: For Decision Transformer models, conditioning on target returns
2. **evaluate_episode**: For behavior cloning models

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        model["Trained Model"]
        env["Gym Environment"]
        reset["Reset Environment"]
        state["Get Initial State"]
        rtg["Target Return-to-Go"]
        action["Predict Action"]
        step["Take Environment Step"]
        done{"Episode Done?"}
        
        env --> reset
        reset --> state
        state --> action
        rtg --> action
        model --> action
        action --> step
        step --> done
        done -->|No| state
        done -->|Yes| results["Return Results"]
    end
```

Evaluation metrics include:
- Mean return across multiple episodes
- Standard deviation of returns
- Mean episode length
- Standard deviation of episode lengths

Sources: [gym/experiment.py:166-206]()

## Supported Environments

The Gym implementation supports several continuous control environments:

| Environment | Max Episode Length | Target Returns | Scale Factor |
|-------------|-------------------|----------------|--------------|
| Hopper-v3 | 1000 | 3600, 1800 | 1000 |
| HalfCheetah-v3 | 1000 | 12000, 6000 | 1000 |
| Walker2d-v3 | 1000 | 5000, 2500 | 1000 |
| Reacher2d | 100 | 76, 40 | 10 |

Each environment is evaluated with different target returns to assess the model's ability to achieve varying levels of performance.

Sources: [gym/experiment.py:38-60]()

## Command-Line Interface

The Gym implementation provides a command-line interface for running experiments with different configurations.

Key parameters include:
- `--env`: Environment name (hopper, halfcheetah, walker2d, reacher2d)
- `--dataset`: Dataset type (medium, medium-replay, medium-expert, expert)
- `--model_type`: Model type (dt for Decision Transformer, bc for behavior cloning)
- `--K`: Context window length
- `--embed_dim`: Hidden dimension size
- `--n_layer`: Number of transformer layers
- `--n_head`: Number of attention heads
- `--max_iters`: Maximum training iterations
- `--batch_size`: Batch size for training

Sources: [gym/experiment.py:283-308]()

## Workflow

The complete workflow of the Gym implementation follows these steps:

```mermaid
flowchart TD
    start["Start Experiment"]
    config["Parse Configuration"]
    env["Initialize Environment"]
    data["Load D4RL Dataset"]
    stats["Calculate Dataset Statistics"]
    model["Create Model (DT or BC)"]
    opt["Initialize Optimizer & Scheduler"]
    trainer["Create Trainer"]
    train["Train Model"]
    eval["Evaluate Model"]
    end["Report Results"]
    
    start --> config
    config --> env
    env --> data
    data --> stats
    stats --> model
    model --> opt
    opt --> trainer
    trainer --> train
    train --> eval
    eval --> end
```

1. **Experiment Initialization**: Set up environment and parameters
2. **Dataset Processing**: Load and prepare trajectories
3. **Model Creation**: Initialize DT or BC model
4. **Training Setup**: Create appropriate trainer and optimizer
5. **Training Loop**: Iteratively train the model
6. **Evaluation**: Test the model's performance on the target environment

Sources: [gym/experiment.py:26-280]()

## Data Transformation Pipeline

A key aspect of the Gym implementation is how it transforms raw trajectory data into the sequence format required by the Decision Transformer.

```mermaid
flowchart LR
    subgraph "Raw Trajectory"
        observations["observations"]
        actions["actions"]
        rewards["rewards"]
        terminals["terminals/dones"]
    end
    
    subgraph "Processed Sequence"
        s["states (normalized)"]
        a["actions"]
        r["rewards"]
        d["dones"]
        rtg["returns-to-go"]
        t["timesteps"]
        m["mask"]
    end
    
    observations --> s
    actions --> a
    rewards --> r
    rewards --> rtg
    terminals --> d
    
    subgraph "Batch Construction"
        padding["Add Padding"]
        norm["Normalize States"]
        tensor["Convert to Tensors"]
        device["Move to Device"]
    end
    
    s --> padding
    a --> padding
    r --> padding
    d --> padding
    rtg --> padding
    t --> padding
    
    padding --> norm
    norm --> tensor
    tensor --> device
    
    device --> batch["Final Batch"]
```

The transformation includes:
1. Extracting fixed-length sequences from trajectories
2. Computing returns-to-go for each step
3. Adding padding for sequences shorter than the context length
4. Normalizing states based on dataset statistics
5. Converting to PyTorch tensors and moving to the appropriate device

Sources: [gym/experiment.py:118-164]()

---

