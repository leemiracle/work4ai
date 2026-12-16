# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Decision Transformer repository, a novel approach that reformulates reinforcement learning (RL) as a sequence modeling problem. It covers the core concepts behind Decision Transformer, the repository structure, and the key components that make up the two main implementations: one for Atari environments and one for OpenAI Gym environments.

For specific details about the Gym implementation, see [Gym Implementation](#3). For the Atari implementation, see [Atari Implementation](#4).

## Introduction to Decision Transformer

Decision Transformer (DT) is an architecture that frames reinforcement learning as a sequence modeling problem, enabling the application of powerful transformer models to reinforcement learning tasks. Rather than learning value functions or policies through traditional RL methods, Decision Transformer conditions on the desired return and past states/actions to generate future actions via sequence modeling.

The repository contains the official implementation of the paper "Decision Transformer: Reinforcement Learning via Sequence Modeling" by Chen, Lu, et al.

```mermaid
graph TD
    subgraph "Decision Transformer Core Concept"
        input["Input Sequence<br/>(States, Actions, Returns-to-go)"] --> transformer["Transformer Model"]
        transformer --> action["Predicted Next Action"]
        
        input_components["Components:"]
        rtg["Desired Return-to-go"] --> input
        past_states["Past States"] --> input
        past_actions["Past Actions"] --> input
    end
```

Sources: [README.md:10-15]()

## Repository Structure

The repository is organized into two main directories, each containing a separate implementation of the Decision Transformer for different environments:

```mermaid
graph TD
    root["Decision Transformer Repository"] --> readme["README.md"]
    root --> atari["atari/ Directory"]
    root --> gym["gym/ Directory"]
    
    atari --> atari_components["Key Components:
    - GPT-based model (mingpt/)
    - Dataset creation
    - Training & evaluation"]
    
    gym --> gym_components["Key Components:
    - DT model implementation
    - Training pipeline
    - Environment integration"]
```

Sources: [README.md:18-21]()

## Decision Transformer Architecture

At a high level, Decision Transformer operates by:

1. Taking a sequence of past states, actions, and returns-to-go as input
2. Processing this sequence through a transformer architecture
3. Predicting the next action to take

This fundamentally differs from traditional RL approaches by treating policy learning as a conditional sequence modeling problem rather than through value function estimation or policy gradients.

```mermaid
flowchart LR
    subgraph "Architecture Overview"
        direction TB
        embedding["Embedding Layer"] --> transformer["Transformer Blocks"]
        transformer --> prediction["Action Prediction Head"]
        
        input["Sequence Inputs"] --> embedding
        rtg["Return-to-go Token"] -.-> input
        states["State Tokens"] -.-> input
        actions["Action Tokens"] -.-> input
    end
```

Sources: [README.md:10-15]()

## Implementations

### Atari Implementation

The Atari implementation uses a GPT-based architecture adapted for Atari game environments. It leverages fixed replay buffers to create datasets of state-action-return sequences and trains a transformer to predict actions.

Key components include:
- A GPT model architecture in `mingpt/model_atari.py`
- Dataset creation utilities in `create_dataset.py`
- Training and evaluation code in `run_dt_atari.py`

```mermaid
flowchart TD
    subgraph "Atari Implementation"
        direction TB
        buffer["DQN Replay Buffers"] --> create["create_dataset.py"]
        create --> dataset["StateActionReturnDataset"]
        dataset --> run["run_dt_atari.py"]
        run --> model["GPT Model (model_atari.py)"]
        run --> trainer["Trainer (trainer_atari.py)"]
        model --> trainer
        trainer --> evaluation["Environment Evaluation"]
    end
```

Sources: [README.md:19]()

### Gym Implementation

The Gym implementation is designed for continuous control tasks in OpenAI Gym environments. It uses the D4RL datasets for offline RL training and provides both Decision Transformer and Behavior Cloning models for comparison.

Key components include:
- The core Decision Transformer model in `decision_transformer/models/decision_transformer.py`
- Training logic in `decision_transformer/training/trainer.py`
- Experiment orchestration in `experiment.py`

```mermaid
flowchart TD
    subgraph "Gym Implementation"
        direction TB
        data["D4RL Datasets"] --> experiment["experiment.py"]
        experiment --> model_select{"Model Selection"}
        model_select -->|DT| dt["Decision Transformer
        (decision_transformer.py)"]
        model_select -->|BC| bc["MLPBCModel
        (Behavior Cloning)"]
        dt --> trainer["SequenceTrainer"]
        bc --> act_trainer["ActTrainer"]
        trainer --> eval["Environment Evaluation"]
        act_trainer --> eval
    end
```

Sources: [README.md:19]()

## Code Organization

The relationship between the key code modules is illustrated below:

```mermaid
graph TD
    subgraph "Code Entity Relationships"
        direction TB
        dt_concept["Decision Transformer Concept"] --> atari_impl["run_dt_atari.py"]
        dt_concept --> gym_impl["experiment.py"]
        
        atari_impl --> atari_model["mingpt/model_atari.py"]
        atari_impl --> atari_create["create_dataset.py"]
        atari_impl --> atari_trainer["mingpt/trainer_atari.py"]
        
        gym_impl --> gym_dt["decision_transformer/models/decision_transformer.py"]
        gym_impl --> gym_trainer["decision_transformer/training/trainer.py"]
        gym_impl --> gym_act["decision_transformer/training/act_trainer.py"]
    end
```

Sources: [README.md:18-21]()

## Getting Started

The repository provides scripts to reproduce the experiments from the paper. Each implementation (Atari and Gym) has its own set of instructions in their respective directories. To use the code:

1. Navigate to either the `atari` or `gym` directory depending on your environment of interest
2. Follow the README instructions in those directories
3. It may be necessary to add the respective directories to your PYTHONPATH

For detailed environment setup instructions, refer to [Environment Setup](#5).

Sources: [README.md:17-21]()

## Summary of Key Features

| Implementation | Environment Type | Model Architecture | Dataset Source | Training Approach |
|----------------|------------------|-------------------|----------------|-------------------|
| Atari | Discrete action games | GPT-based model | Fixed replay buffers | Sequence prediction |
| Gym | Continuous control | Transformer-based | D4RL datasets | Return-conditioned sequence modeling |

Both implementations share the core concept of framing reinforcement learning as a sequence modeling problem but are adapted to the specific requirements of their target environments.

Sources: [README.md:10-21]()

---

# Page: Decision Transformer Architecture

# Decision Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [atari/mingpt/model_atari.py](atari/mingpt/model_atari.py)
- [gym/decision_transformer/models/decision_transformer.py](gym/decision_transformer/models/decision_transformer.py)
- [gym/experiment.py](gym/experiment.py)

</details>



## Purpose and Scope

This document explains the architecture of the Decision Transformer model, which reframes reinforcement learning as a sequence modeling problem. We focus on the core design principles, components, and data flow within the model. For specific implementations, see [Gym Implementation](#3) for OpenAI Gym environments and [Atari Implementation](#4) for Atari games.

## Overview

Decision Transformer (DT) represents a fundamentally different approach to reinforcement learning. Rather than learning value functions or policies through trial-and-error, DT treats decision-making as an autoregressive sequence modeling problem, similar to language modeling.

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Approaches"
        traditional["Traditional RL"]
        dt["Decision Transformer"]
        
        traditional --> td["TD Learning<br>Policy Gradients<br>Value Functions"]
        dt --> seq["Sequence Modeling<br>Autoregressive Prediction<br>Return Conditioning"]
    end
```

Sources: [README.md:12-16]()

## Conceptual Framework

The key insight of Decision Transformer is that trajectories can be modeled as sequences of (return-to-go, state, action) tokens, where the model is trained to predict actions based on the observed states and desired returns.

```mermaid
flowchart LR
    subgraph "Traditional RL"
        state1["State"] --> policy["Policy π(a|s)"]
        policy --> action1["Action"]
        action1 --> reward1["Reward"]
        reward1 --> state2["Next State"]
    end
    
    subgraph "Decision Transformer"
        rtg["Target Return-to-go"] --> seq["Sequence Model"]
        history["History: (rtg, s, a)..."] --> seq
        current["Current State"] --> seq
        seq --> next_action["Next Action"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:13-15]()

## Core Architecture

The Decision Transformer architecture follows a GPT-like design with specialized input processing for reinforcement learning data.

```mermaid
flowchart TD
    subgraph "Input Processing"
        state["State"] --> state_embed["State Embedding"]
        action["Action"] --> action_embed["Action Embedding"]
        rtg["Return-to-go"] --> rtg_embed["RTG Embedding"]
        time["Timestep"] --> time_embed["Time Embedding"]
        
        state_embed --> state_time["State+Time"]
        action_embed --> action_time["Action+Time"]
        rtg_embed --> rtg_time["RTG+Time"]
    end
    
    subgraph "Sequence Formation"
        state_time --> stacked["Stacked Input<br>(rtg, state, action) sequence"]
        action_time --> stacked
        rtg_time --> stacked
        stacked --> norm["Layer Normalization"]
    end
    
    subgraph "Transformer Processing"
        norm --> transformer["Transformer Blocks"]
        transformer --> hidden["Hidden States"]
        hidden --> reshape["Reshape & Permute"]
    end
    
    subgraph "Prediction Heads"
        reshape --> state_pred["State Prediction"]
        reshape --> action_pred["Action Prediction"]
        reshape --> rtg_pred["Return Prediction"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:54-101](), [atari/mingpt/model_atari.py:119-152]()

## Model Components in Detail

### Embedding Layers

The Decision Transformer uses multiple embedding layers to convert different types of inputs into a common representation space:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| State Embedding | Maps state observations to hidden dimension | Linear layer or CNN for image states |
| Action Embedding | Maps action vectors to hidden dimension | Linear layer or embedding lookup for discrete actions |
| Return-to-go Embedding | Maps scalar returns to hidden dimension | Linear layer with activation |
| Timestep Embedding | Creates positional embeddings based on timestep | Embedding lookup table |

In the Gym implementation, these are implemented as:
```
embed_timestep = nn.Embedding(max_ep_len, hidden_size)
embed_return = torch.nn.Linear(1, hidden_size)
embed_state = torch.nn.Linear(self.state_dim, hidden_size)
embed_action = torch.nn.Linear(self.act_dim, hidden_size)
```

For Atari, a CNN encoder processes image states:
```
state_encoder = nn.Sequential(nn.Conv2d(4, 32, 8, stride=4, padding=0), nn.ReLU(),
                             nn.Conv2d(32, 64, 4, stride=2, padding=0), nn.ReLU(),
                             nn.Conv2d(64, 64, 3, stride=1, padding=0), nn.ReLU(),
                             nn.Flatten(), nn.Linear(3136, config.n_embd), nn.Tanh())
```

Sources: [gym/decision_transformer/models/decision_transformer.py:40-45](), [atari/mingpt/model_atari.py:148-156]()

### Transformer Core

The transformer architecture consists of a series of transformer blocks, each containing:

1. Self-attention mechanism
2. Feed-forward network
3. Layer normalization
4. Residual connections

```mermaid
flowchart TD
    subgraph "Transformer Block"
        input["Input"] --> ln1["Layer Norm"]
        ln1 --> attn["Self Attention"]
        attn --> add1["Add"]
        input --> add1
        
        add1 --> ln2["Layer Norm"]
        ln2 --> ff["Feed-Forward Network"]
        ff --> add2["Add"]
        add1 --> add2
        
        add2 --> output["Output"]
    end
```

Sources: [atari/mingpt/model_atari.py:99-117]()

### Self-Attention Mechanism

The causal self-attention layer allows each position in the sequence to attend to all previous positions, creating the autoregressive property needed for sequence prediction.

```mermaid
flowchart LR
    subgraph "Causal Self-Attention"
        input["Input"] --> qkv["Q, K, V Projections"]
        qkv --> heads["Multi-Head Attention"]
        heads --> mask["Causal Masking"]
        mask --> softmax["Softmax"]
        softmax --> weighted["Weighted Values"]
        weighted --> concat["Concatenate Heads"]
        concat --> proj["Output Projection"]
    end
```

Sources: [atari/mingpt/model_atari.py:53-97]()

### Prediction Heads

After processing through the transformer blocks, the model uses prediction heads to map the representations back to the original spaces:

```mermaid
flowchart LR
    subgraph "Prediction Layer"
        h1["Hidden State (t=1)"] --> reshape["Reshape & Permute"]
        h2["Hidden State (t=2)"] --> reshape
        h3["Hidden State (t=3)"] --> reshape
        
        reshape --> returns["Return Predictions"]
        reshape --> states["State Predictions"]
        reshape --> actions["Action Predictions"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:47-52](), [gym/decision_transformer/models/decision_transformer.py:97-99]()

## Sequence Structure

A key aspect of the Decision Transformer is how it structures the input sequence. In the standard version, each step in the trajectory is represented as a triplet of (return-to-go, state, action).

```mermaid
flowchart LR
    subgraph "Input Sequence Structure"
        r1["RTG_1"] --> s1["State_1"] --> a1["Action_1"]
        a1 --> r2["RTG_2"] --> s2["State_2"] --> a2["Action_2"]
        a2 --> r3["RTG_3"] --> s3["State_3"] --> a3["Action_3"]
    end
```

This triplet structure is created by stacking and reshaping the embeddings:

```
stacked_inputs = torch.stack(
    (returns_embeddings, state_embeddings, action_embeddings), dim=1
).permute(0, 2, 1, 3).reshape(batch_size, 3*seq_length, self.hidden_size)
```

Sources: [gym/decision_transformer/models/decision_transformer.py:73-78]()

## Forward Pass

During the forward pass, the Decision Transformer:

1. Embeds states, actions, returns-to-go, and timesteps
2. Adds timestep embeddings to create positional information
3. Stacks inputs as (RTG, state, action) triplets
4. Applies layer normalization to the stacked inputs
5. Passes through transformer blocks
6. Reshapes outputs to recover the original sequence structure
7. Uses prediction heads to generate action predictions

```mermaid
flowchart TD
    subgraph "Forward Pass Data Flow"
        inputs["Inputs:<br>states, actions, returns_to_go, timesteps"] --> embed["Create Embeddings"]
        embed --> pos["Add Time Embeddings"]
        pos --> stack["Stack as (RTG, state, action) Triplets"]
        stack --> norm["Layer Normalization"]
        norm --> transformer["Transformer"]
        transformer --> reshape["Reshape Output"]
        reshape --> predict["Generate Predictions"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:54-101]()

## Architecture Variants

The Decision Transformer repository contains two main implementations with slight architectural differences:

### Gym Implementation

The Gym implementation uses a GPT2-based architecture with a focus on continuous control tasks. It includes:

- Linear embeddings for continuous states and actions
- GPT2-style transformer blocks
- Action prediction with optional tanh activation for bounded actions

Sources: [gym/decision_transformer/models/decision_transformer.py:11-141]()

### Atari Implementation

The Atari implementation handles image-based states and discrete actions with:

- Convolutional neural network for state encoding
- MinGPT-style transformer implementation
- Special handling for reward conditioning

Sources: [atari/mingpt/model_atari.py:119-281]()

## Conditioning on Return-to-go

A distinctive feature of Decision Transformer is conditioning on return-to-go (RTG) values:

```mermaid
flowchart TD
    subgraph "Return-to-go Conditioning"
        desired["Desired Performance Level"] --> rtg["Return-to-go Value"]
        rtg --> model["Decision Transformer"]
        past["Past (state, action) History"] --> model
        model --> action["Predicted Action"]
    end
```

By conditioning on RTG values, DT can generate behaviors of varying quality from the same offline dataset. Higher RTG values lead to better performing policies.

Sources: [gym/experiment.py:166-206]()

## Inference Process

During inference, the model is provided with:
1. A desired return-to-go
2. The current state
3. The history of previous states and actions

The model autoregressively predicts the next action:

```mermaid
flowchart LR
    subgraph "Inference Process"
        initialize["Initialize with<br>Desired Return-to-go"] --> loop["For each timestep t"]
        
        loop --> observe["Observe state s_t"]
        observe --> predict["Predict action a_t"]
        predict --> execute["Execute action"]
        execute --> next["Move to t+1"]
        next --> loop
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:103-140]()

## Key Differences from Traditional RL

| Decision Transformer | Traditional RL |
|----------------------|----------------|
| Sequence modeling approach | Value function or policy optimization |
| Offline training from fixed datasets | Online learning through environment interaction |
| Conditions on desired return | Maximizes expected return |
| Autoregressive action prediction | State-to-action mapping |
| No explicit exploration strategy | Requires exploration-exploitation balance |

Sources: [README.md:12-16]()

## Summary

The Decision Transformer architecture represents a novel approach to reinforcement learning by framing it as a sequence modeling problem. It uses a transformer-based architecture to process trajectories represented as (return-to-go, state, action) triplets and predict future actions conditioned on desired returns. This approach enables effective learning from offline datasets and allows for flexible control of policy performance through return conditioning.

---

# Page: Gym Implementation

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

# Page: Gym: Model Design

# Gym: Model Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/decision_transformer/models/decision_transformer.py](gym/decision_transformer/models/decision_transformer.py)
- [gym/experiment.py](gym/experiment.py)

</details>



## Purpose and Scope

This document describes the architecture and implementation of the Decision Transformer model for Gym environments. It covers the model's structure, components, data flow, and action prediction mechanism. For information on the training process, see [Gym: Training Process](#3.2).

Sources: [gym/decision_transformer/models/decision_transformer.py:1-141]()

## Model Architecture Overview

The Decision Transformer implements a GPT-based architecture that frames reinforcement learning as a sequence modeling problem. Unlike traditional RL approaches, it doesn't estimate value functions or policies directly. Instead, it models the sequence of states, actions, and returns, treating policy learning as an autoregressive prediction task.

```mermaid
flowchart TD
    subgraph "Decision Transformer Architecture"
        direction LR
        input["Input Sequence<br>(Returns-to-go, States, Actions)"] --> embed["Embedding Layer"]
        embed --> transformer["GPT2 Transformer"]
        transformer --> predict["Prediction Heads"]
        predict --> output["Action Predictions"]
    end
    
    subgraph "Inputs"
        states["States"] --> input
        actions["Previous Actions"] --> input
        rtg["Returns-to-go"] --> input
        timesteps["Timesteps"] --> input
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:11-17](), [gym/decision_transformer/models/decision_transformer.py:54-101]()

## Core Components

The Decision Transformer model consists of several key components that work together to process sequential data and predict actions:

### Component Structure

```mermaid
classDiagram
    class DecisionTransformer {
        +state_dim
        +act_dim
        +hidden_size
        +max_length
        +embed_timestep
        +embed_return
        +embed_state
        +embed_action
        +transformer
        +predict_state()
        +predict_action()
        +predict_return()
        +forward()
        +get_action()
    }
    
    class GPT2Model {
        +transformer_blocks
        +wte
        +wpe
        +drop
        +ln_f
    }
    
    DecisionTransformer --> GPT2Model : uses
```

Sources: [gym/decision_transformer/models/decision_transformer.py:11-53]()

### Embedding Layers

The model contains four embedding layers to convert different input modalities into a common hidden representation:

1. **Timestep Embeddings** (`embed_timestep`): Embeds the position in the episode (up to `max_ep_len`)
2. **Return Embeddings** (`embed_return`): Linear projection of return-to-go values
3. **State Embeddings** (`embed_state`): Linear projection of state vectors
4. **Action Embeddings** (`embed_action`): Linear projection of action vectors

The timestep embeddings function similarly to positional embeddings in traditional transformer models but represent temporal position within the episode.

### Transformer Backbone

The core of the model is a GPT2 transformer that processes the sequence of embedded tokens. Key modifications from the standard Huggingface GPT2 implementation:

- Positional embeddings are removed (as they're replaced by timestep embeddings)
- The model takes embedded input tokens directly instead of word indices

### Prediction Heads

The model has three prediction heads:

1. **Action Prediction Head**: Predicts the next action given the current state
2. **State Prediction Head**: Predicts the next state given the current state and action
3. **Return Prediction Head**: Predicts the next return given the current state and action

In practice, only the action prediction head is typically used during inference.

Sources: [gym/decision_transformer/models/decision_transformer.py:41-52]()

## Data Flow and Processing

### Input Sequence Structure

The model processes sequences in a specific pattern of (Return₁, State₁, Action₁, Return₂, State₂, Action₂, ...). This ordering is designed to work naturally in an autoregressive setting.

```mermaid
graph TD
    subgraph "Input Processing Flow"
        direction TB
        inputs["Inputs (states, actions, returns-to-go, timesteps)"] --> embeddings["Compute Embeddings for Each Modality"]
        embeddings --> addTime["Add Timestep Embeddings"]
        addTime --> stack["Stack in Pattern (R₁,S₁,A₁,R₂,S₂,A₂...)"]
        stack --> norm["Layer Normalization"]
        norm --> transformer["Process Through Transformer"]
        transformer --> reshape["Reshape Output to Isolate Modalities"]
        reshape --> predict["Apply Prediction Heads"]
        predict --> output["Return Predictions (state, action, return)"]
    end
```

### Forward Pass Details

The forward pass processes batches of sequences through these steps:

1. **Embedding**: Each input (states, actions, returns-to-go, timesteps) is embedded into the hidden dimension
2. **Position Addition**: Timestep embeddings are added to all other embeddings to encode temporal information
3. **Sequence Stacking**: The embeddings are stacked in the pattern (R, S, A, R, S, A, ...)
4. **Transformer Processing**: The stacked sequence is processed by the transformer
5. **Output Reshaping**: The transformer output is reshaped to separate predictions for returns, states, and actions
6. **Prediction**: The appropriate prediction heads are applied to generate predictions

Sources: [gym/decision_transformer/models/decision_transformer.py:54-101]()

## Action Prediction Process

The `get_action` method is used at inference time to predict the next action based on a context window of past states, actions, and the desired return-to-go:

```mermaid
flowchart TD
    subgraph "Action Prediction"
        direction TB
        inputs["Inputs (context window)"] --> reshape["Reshape to Batch Format"]
        reshape --> truncate["Truncate to max_length"]
        truncate --> pad["Pad Sequences"]
        pad --> forward["Forward Pass"]
        forward --> extractAction["Extract Last Action Prediction"]
    end
```

Key aspects of action prediction:

1. **Context Window**: The model considers a context of past states, actions, and returns up to `max_length`
2. **Sequence Management**:
   - If `max_length` is set, sequences longer than this are truncated
   - Shorter sequences are padded with zeros
   - An attention mask ensures the model only attends to valid tokens
3. **Action Extraction**: The model returns only the predicted action for the latest timestep

Sources: [gym/decision_transformer/models/decision_transformer.py:103-140]()

## Model Configuration

The Decision Transformer can be configured with various parameters to adapt to different environments:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `state_dim` | Dimension of the state space | Environment-specific |
| `act_dim` | Dimension of the action space | Environment-specific |
| `hidden_size` | Dimension of embedding & transformer layers | 128 by default |
| `max_length` | Maximum context length | 20 (K) by default |
| `max_ep_len` | Maximum episode length | Environment-specific (e.g., 1000 for Hopper) |
| `n_layer` | Number of transformer layers | 3 by default |
| `n_head` | Number of attention heads | 1 by default |
| `action_tanh` | Whether to apply tanh to action outputs | True by default |

The model configuration is handled in the experiment setup:

```python
model = DecisionTransformer(
    state_dim=state_dim,
    act_dim=act_dim,
    max_length=K,
    max_ep_len=max_ep_len,
    hidden_size=variant['embed_dim'],
    n_layer=variant['n_layer'],
    n_head=variant['n_head'],
    n_inner=4*variant['embed_dim'],
    activation_function=variant['activation_function'],
    n_positions=1024,
    resid_pdrop=variant['dropout'],
    attn_pdrop=variant['dropout'],
)
```

Sources: [gym/experiment.py:208-222](), [gym/experiment.py:283-297]()

## Model Instantiation in Different Environments

The Decision Transformer is configured differently based on the target environment. The repository supports several Gym environments out of the box:

| Environment | State Dim | Action Dim | Max Episode Length | Return Scale |
|-------------|-----------|------------|-------------------|--------------|
| Hopper-v3 | Env-specific | Env-specific | 1000 | 1000.0 |
| HalfCheetah-v3 | Env-specific | Env-specific | 1000 | 1000.0 |
| Walker2d-v3 | Env-specific | Env-specific | 1000 | 1000.0 |
| Reacher2d | Env-specific | Env-specific | 100 | 10.0 |

The environment configuration is used to set appropriate target returns for evaluation and scaling parameters.

Sources: [gym/experiment.py:38-60]()

---

# Page: Gym: Training Process

# Gym: Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/decision_transformer/models/decision_transformer.py](gym/decision_transformer/models/decision_transformer.py)
- [gym/decision_transformer/training/act_trainer.py](gym/decision_transformer/training/act_trainer.py)
- [gym/decision_transformer/training/trainer.py](gym/decision_transformer/training/trainer.py)
- [gym/experiment.py](gym/experiment.py)

</details>



## Purpose and Scope

This document describes the training process for Decision Transformer models in OpenAI Gym environments. It covers dataset loading, batch creation, training configuration, the training loop implementation, and model evaluation procedures. For details about the model architecture, see [Gym: Model Design](#3.1).

## Training Pipeline Overview

The training process for the Gym implementation follows a sequence modeling approach rather than traditional reinforcement learning. Below is the high-level workflow:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        datasets["D4RL Datasets (.pkl)"] --> load["Load Trajectories"]
        load --> process["Process & Sort Trajectories"]
        process --> batch["Batch Generation Function"]
    end

    subgraph "Model Setup"
        config["Model Configuration"] --> initialize["Initialize Model"]
        initialize --> optimizer["Setup Optimizer & Scheduler"]
        optimizer --> trainer["Create Trainer"]
    end

    subgraph "Training Loop"
        batch --> train_step["Training Step"]
        trainer --> train_iter["Training Iteration"]
        train_iter --> train_step
        train_step --> loss["Compute Loss"]
        loss --> update["Update Model"]
    end

    subgraph "Evaluation"
        update --> eval["Evaluate Episodes"]
        target["Target Return"] --> eval
        eval --> metrics["Compute Metrics"]
        metrics --> log["Log Results"]
    end

    train_iter --> |"After N steps"| eval
```

Sources: [gym/experiment.py:26-281]()

## Dataset Handling

### Dataset Loading and Processing

The training process begins by loading trajectory data from D4RL datasets. These datasets contain pre-recorded trajectories from various Gym environments.

```mermaid
flowchart TD
    load["Load Trajectories from .pkl file"] --> extract["Extract States, Actions, Rewards"]
    extract --> normalize["Compute State Normalization Statistics"]
    normalize --> sort["Sort by Return (highest to lowest)"]
    sort --> select["Select Top p% Trajectories"]
    select --> weight["Compute Sampling Weights"]
```

Key processing steps:

1. Load trajectory data from pickle file: `data/{env_name}-{dataset}-v2.pkl`
2. Extract states, actions, rewards, and compute trajectory lengths and returns
3. Calculate state normalization statistics (mean and standard deviation)
4. Sort trajectories by returns and select top percentage based on `pct_traj` parameter
5. Compute sampling weights based on trajectory lengths

Sources: [gym/experiment.py:68-116]()

### Batch Generation

The `get_batch` function creates training batches by:

1. Sampling trajectories according to their lengths
2. Randomly selecting starting points within each trajectory
3. Extracting sequences of states, actions, rewards, dones, timestamps, and returns-to-go (RTG)
4. Padding sequences to ensure consistent length
5. Normalizing states using computed statistics
6. Converting data to PyTorch tensors and sending to the appropriate device

```python
# Batch shape information:
# s: states [batch_size, sequence_length, state_dim]
# a: actions [batch_size, sequence_length, act_dim]
# r: rewards [batch_size, sequence_length, 1]
# d: dones [batch_size, sequence_length]
# rtg: returns-to-go [batch_size, sequence_length, 1]
# timesteps: [batch_size, sequence_length]
# mask: [batch_size, sequence_length]
```

Sources: [gym/experiment.py:118-164]()

## Model Training Setup

### Training Configuration

The training configuration includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_type` | Model type ('dt' or 'bc') | 'dt' |
| `K` | Context length for sequences | 20 |
| `batch_size` | Batch size for training | 64 |
| `learning_rate` | Learning rate for optimizer | 1e-4 |
| `weight_decay` | Weight decay for optimizer | 1e-4 |
| `warmup_steps` | Number of warmup steps for lr scheduler | 10000 |
| `max_iters` | Maximum number of training iterations | 10 |
| `num_steps_per_iter` | Number of steps per iteration | 10000 |

Sources: [gym/experiment.py:283-304]()

### Trainer Initialization

Two trainer types are available based on the model type:

1. **SequenceTrainer**: Used for Decision Transformer models, processes entire sequences
2. **ActTrainer**: Used for Behavior Cloning models, focuses on the final action prediction

Both trainers are initialized with:
- The model
- An AdamW optimizer
- A batch generation function
- A loss function (mean squared error between predicted and actual actions)
- A learning rate scheduler with linear warmup
- Evaluation functions for each target return

```mermaid
classDiagram
    class Trainer {
        +model
        +optimizer
        +batch_size
        +get_batch
        +loss_fn
        +scheduler
        +eval_fns
        +train_iteration()
        +train_step()
    }
    
    class SequenceTrainer {
        +train_step()
    }
    
    class ActTrainer {
        +train_step()
    }
    
    Trainer <|-- SequenceTrainer
    Trainer <|-- ActTrainer
```

Sources: [gym/experiment.py:236-266](), [gym/decision_transformer/training/trainer.py:7-79](), [gym/decision_transformer/training/act_trainer.py:7-29]()

## Training Process

### Training Loop

The training loop consists of multiple iterations, with each iteration containing multiple training steps followed by evaluation:

```mermaid
flowchart TD
    start["Start Training"] --> iters["For each iteration"]
    iters --> steps["For N steps"]
    steps --> train_step["Training Step:
    1. Get batch
    2. Forward pass
    3. Compute loss
    4. Backprop & update"]
    train_step --> scheduler["Update scheduler"]
    scheduler --> steps
    
    steps --> eval["Evaluate model on environment"]
    eval --> log["Log metrics"]
    log --> iters
    
    iters --> end["End Training"]
```

For each iteration, the code:
1. Sets the model to training mode
2. Executes `num_steps_per_iter` training steps
3. Updates the learning rate scheduler
4. Sets the model to evaluation mode
5. Evaluates the model on the environment using evaluation functions
6. Logs results (optionally to Weights & Biases)

Sources: [gym/experiment.py:277-280](), [gym/decision_transformer/training/trainer.py:21-59]()

### Training Step Differences

The training step differs between SequenceTrainer and ActTrainer:

#### SequenceTrainer (Decision Transformer)
- Receives sequences of states, actions, rewards, and returns-to-go
- Predicts next states, actions, and returns at each timestep
- Computes loss over all predictions in the sequence

#### ActTrainer (Behavior Cloning)
- Focuses only on predicting the final action based on the context
- Only uses the last action in each sequence for computing the loss

Sources: [gym/decision_transformer/training/trainer.py:61-78](), [gym/decision_transformer/training/act_trainer.py:9-29]()

## Model Evaluation

The model is evaluated on the environment using the `eval_episodes` function, which:

1. Runs the model for `num_eval_episodes` episodes in the environment
2. For Decision Transformer, conditions on a target return using `evaluate_episode_rtg`
3. For Behavior Cloning, uses `evaluate_episode` without conditioning
4. Computes statistics like mean and standard deviation of returns and episode lengths

```mermaid
flowchart TD
    eval["eval_episodes(target_return)"] --> episodes["For num_eval_episodes"]
    episodes --> run["Run episode in environment"]
    
    subgraph "Decision Transformer Evaluation"
        dt_start["evaluate_episode_rtg"] --> dt_init["Initialize environment"]
        dt_init --> dt_loop["For each step in episode"]
        dt_loop --> dt_state["Get current state"]
        dt_state --> dt_action["Predict action based on 
        state, past actions, and target return"]
        dt_action --> dt_step["Take action in environment"]
        dt_step --> dt_done{"Episode done?"}
        dt_done -->|"No"| dt_loop
        dt_done -->|"Yes"| dt_return["Return episode statistics"]
    end
    
    run -->|"model_type == 'dt'"| dt_start
    run -->|"model_type == 'bc'"| bc_eval["evaluate_episode
    (similar to dt but without target return)"]
    
    dt_return --> collect["Collect returns and lengths"]
    bc_eval --> collect
    
    collect --> compute["Compute statistics:
    - mean/std return
    - mean/std episode length"]
```

Multiple target returns are evaluated to demonstrate the model's ability to achieve different performance levels from the same trained model.

Sources: [gym/experiment.py:166-206]()

## Default Environment Configuration

The training pipeline supports multiple Gym environments with specific configurations:

| Environment | Max Episode Length | Target Returns | Reward Scale |
|-------------|-------------------|----------------|--------------|
| hopper | 1000 | [3600, 1800] | 1000 |
| halfcheetah | 1000 | [12000, 6000] | 1000 |
| walker2d | 1000 | [5000, 2500] | 1000 |
| reacher2d | 100 | [76, 40] | 10 |

Sources: [gym/experiment.py:38-60]()

---

# Page: Atari Implementation

# Atari Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/mingpt/model_atari.py](atari/mingpt/model_atari.py)
- [atari/run_dt_atari.py](atari/run_dt_atari.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Decision Transformer implementation for Atari games. It covers the model architecture, data processing, training workflow, and key components specific to the Atari implementation. For the general Decision Transformer architecture, see [Decision Transformer Architecture](#2), and for the OpenAI Gym implementation, see [Gym Implementation](#3).

## System Overview

The Atari implementation adapts the Decision Transformer approach to work with Atari game environments. It uses a GPT-style transformer architecture to process sequences of states (game frames), actions, and returns-to-go (RTGs) to predict optimal actions for policy learning.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        direction LR
        dqn["DQN Replay Buffers"] --> create["create_dataset()"]
        create --> dataset["StateActionReturnDataset"]
    end
    
    subgraph "Model Components"
        direction TB
        config["GPTConfig"] --> model["GPT Model"]
        model --> |contains| state_enc["State Encoder"]
        model --> |contains| ret_emb["Return Embedder"]
        model --> |contains| act_emb["Action Embedder"]
        model --> |contains| transformer["Transformer Blocks"]
    end
    
    subgraph "Training"
        direction LR
        dataset --> trainer["Trainer"]
        model --> trainer
        trainer_config["TrainerConfig"] --> trainer
    end
    
    subgraph "Inference"
        model --> sample["sample()"]
        sample --> action["Predicted Actions"]
    end
```

Sources: [atari/run_dt_atari.py:67-90](), [atari/mingpt/model_atari.py:119-281]()

## Data Preparation

### Replay Buffer Processing

The Atari implementation uses DQN replay buffers as its data source. These buffers contain recorded gameplay trajectories from a DQN agent, including observations (frames), actions, rewards, and done flags.

```mermaid
flowchart LR
    subgraph "Data Creation Process"
        dqn["DQN Replay Buffers"] --> create["create_dataset()"]
        create --> |produces| obss["Observations"]
        create --> |produces| actions["Actions"]
        create --> |produces| returns["Returns"]
        create --> |produces| done_idxs["Done Indices"]
        create --> |produces| rtgs["Returns-to-go"]
        create --> |produces| timesteps["Timesteps"]
    end
    
    subgraph "Dataset Formation"
        obss --> dataset["StateActionReturnDataset"]
        actions --> dataset
        done_idxs --> dataset
        rtgs --> dataset
        timesteps --> dataset
    end
```

Sources: [atari/run_dt_atari.py:68]()

### StateActionReturnDataset

This custom dataset class sequences the game data into training samples consisting of state-action-return triplets:

- **States**: Sequences of normalized Atari game frames (84x84 pixels)
- **Actions**: Discrete action indices taken at each step
- **Returns-to-go (RTGs)**: Expected future returns from each state
- **Timesteps**: Position indicators in the trajectory

The dataset ensures that training sequences don't cross trajectory boundaries by respecting the `done_idxs` that mark the end of episodes.

Sources: [atari/run_dt_atari.py:38-66]()

## Model Architecture

### GPT-based Transformer Model

The Atari implementation uses a GPT-style transformer adapted for reinforcement learning:

```mermaid
flowchart TD
    subgraph "GPT Model Architecture"
        input["Input States,\nActions, RTGs"] --> state_enc["State Encoder"]
        input --> act_emb["Action Embeddings"]
        input --> ret_emb["Return Embeddings"]
        
        state_enc --> token_emb["Token Embeddings"]
        act_emb --> token_emb
        ret_emb --> token_emb
        
        pos_emb["Positional Embeddings"] --> combined
        token_emb --> combined["Combined Embeddings"]
        
        combined --> transformer["Transformer Blocks"]
        transformer --> ln["Layer Norm"]
        ln --> head["Prediction Head"]
        head --> output["Action Predictions"]
    end
```

Sources: [atari/mingpt/model_atari.py:119-281]()

### Component Details

1. **State Encoder**:
   - Processes raw game frames through convolutional layers
   - Architecture: Conv2d -> ReLU -> Conv2d -> ReLU -> Conv2d -> ReLU -> Flatten -> Linear -> Tanh
   - Converts 4x84x84 frames into embedding vectors

2. **Embedding Components**:
   - **Return Embeddings**: Linear layer that converts scalar returns-to-go to embeddings
   - **Action Embeddings**: Embedding layer for discrete actions
   - **Positional Embeddings**: Standard transformer positional encodings plus global timestep embeddings

3. **Transformer Blocks**:
   - Each block contains:
     - Layer normalization
     - Causal self-attention mechanism
     - Feed-forward MLP with GELU activation
     - Residual connections

4. **Model Types**:
   - **reward_conditioned**: Interleaves RTGs, states, and actions (RTG → State → Action → RTG → ...)
   - **naive**: Interleaves just states and actions (State → Action → State → ...)

Sources: [atari/mingpt/model_atari.py:119-281](), [atari/mingpt/model_atari.py:99-117](), [atari/mingpt/model_atari.py:53-97]()

## Training Process

### Configuration and Setup

The training process begins with configuration of model and training parameters:

```mermaid
flowchart LR
    subgraph "Training Configuration"
        cmd_args["Command Line Arguments"] --> model_config["GPTConfig"]
        cmd_args --> trainer_config["TrainerConfig"]
        
        model_config --> model["GPT Model"]
        trainer_config --> trainer["Trainer"]
        
        model --> trainer
        dataset["StateActionReturnDataset"] --> trainer
    end
    
    subgraph "Training Loop"
        trainer --> epochs["Loop through Epochs"]
        epochs --> batches["Process Mini-batches"]
        batches --> loss["Calculate Loss"]
        loss --> backprop["Backpropagation"]
        backprop --> update["Update Parameters"]
    end
```

Sources: [atari/run_dt_atari.py:79-90]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| context_length | Length of sequence context for prediction | 30 |
| model_type | 'reward_conditioned' or 'naive' | 'reward_conditioned' |
| num_buffers | Number of replay buffers to load | 50 |
| trajectories_per_buffer | Trajectories to sample per buffer | 10 |
| batch_size | Training batch size | 128 |
| n_layer | Number of transformer layers | 6 |
| n_head | Number of attention heads | 8 |
| n_embd | Embedding dimension | 128 |

Sources: [atari/run_dt_atari.py:22-34](), [atari/run_dt_atari.py:79-87]()

## Forward Pass Mechanics

### Sequence Processing

During the forward pass, the model handles different sequence types based on the model type:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        input["Inputs:\nStates, Actions, RTGs, Timesteps"] --> encode["Encode Inputs"]
        
        encode --> condition{"Model Type?"}
        
        condition -->|"reward_conditioned"| rc["Interleave:\nRTG → State → Action"]
        condition -->|"naive"| naive["Interleave:\nState → Action"]
        
        rc --> embed["Add Position Embeddings"]
        naive --> embed
        
        embed --> blocks["Process through\nTransformer Blocks"]
        blocks --> norm["Layer Normalization"]
        norm --> head["Prediction Head"]
        head --> logits["Action Logits"]
        
        logits --> mask["Mask to Keep\nOnly Relevant Predictions"]
        mask --> loss["Calculate Loss\n(if targets provided)"]
    end
```

Sources: [atari/mingpt/model_atari.py:219-281]()

### Sequence Interleaving

A critical aspect of the implementation is how states, actions, and returns are interleaved into a single sequence:

1. For **reward_conditioned** mode:
   - During training: [RTG₁, State₁, Action₁, RTG₂, State₂, Action₂, ...]
   - For prediction: [RTG₁, State₁]
   
2. For **naive** mode:
   - During training: [State₁, Action₁, State₂, Action₂, ...]
   - For prediction: [State₁]

The model then predicts actions, and during loss calculation, only considers predictions following state tokens.

Sources: [atari/mingpt/model_atari.py:230-254]()

## Model Optimization

The Atari implementation uses AdamW optimizer with weight decay applied selectively:

- Weight decay is applied to the weights of linear and convolutional layers
- No weight decay for biases, layer normalization, and embedding weights
- Separate learning rates for weight-decayed and non-weight-decayed parameters

This selective optimization helps stabilize training while maintaining model expressivity.

Sources: [atari/mingpt/model_atari.py:171-217]()

## Implementation Differences from Gym Version

Key differences between the Atari and Gym implementations:

| Feature | Atari Implementation | Gym Implementation |
|---------|----------------------|-------------------|
| State Encoder | CNN-based for image inputs | MLP-based for vector states |
| Data Source | DQN replay buffers | D4RL datasets |
| Model Base | MinGPT adaptation | Custom transformer |
| Sequence Formation | Interleaves RTG, state, action triples | State, action, RTG as separate embeddings |
| Action Space | Discrete | Continuous or discrete |

Sources: [atari/mingpt/model_atari.py:119-281]()

## Usage Workflow

```mermaid
flowchart LR
    subgraph "Setup and Training"
        direction TB
        config["Configure Parameters"] --> dataset["Create Dataset"]
        dataset --> init["Initialize Model"]
        init --> train["Train Model"]
    end
    
    subgraph "Inference"
        direction TB
        model["Trained Model"] --> sample["Sample Function"]
        env["Atari Environment"] --> state["Current State"]
        state --> sample
        rtg["Desired Return-to-go"] --> sample
        sample --> action["Predicted Action"]
        action --> env
    end
    
    train --> model
```

Sources: [atari/run_dt_atari.py:79-90]()

## Summary

The Atari implementation of Decision Transformer adapts the sequence modeling approach to work with visual game inputs. It transforms offline reinforcement learning into a sequence prediction problem by conditioning on returns-to-go, previous states, and actions. The implementation uses a GPT-style architecture with CNN-based state encoding and specialized embedding components to process Atari game data efficiently.

---

# Page: Atari: GPT Model

# Atari: GPT Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/mingpt/model_atari.py](atari/mingpt/model_atari.py)

</details>



## Purpose and Scope

This document details the GPT (Generative Pre-trained Transformer) model implementation used in the Atari environment within the Decision Transformer framework. The model architecture is built on a modified GPT architecture and is specialized for processing Atari game states, actions, and returns. 

For information about the overall Atari implementation, see [Atari Implementation](#4). For details on dataset creation and training processes, see [Atari: Dataset Creation](#4.2) and [Atari: Training Process](#4.3).

## Architecture Overview

The Atari GPT model follows the general transformer architecture with modifications specific to the Atari reinforcement learning context. It processes sequences of states, actions, and returns-to-go to predict the next action. The model is implemented in the `GPT` class and relies on several key components including a convolutional state encoder, action embeddings, and return embeddings.

```mermaid
flowchart TD
    subgraph "GPT Model Architecture"
        input["Input Sequence"] --> embed["Embedding Layer"]
        embed --> blocks["Transformer Blocks"]
        blocks --> ln_f["Final Layer Norm"]
        ln_f --> head["Action Prediction Head"]
        head --> output["Predicted Action Logits"]
    end

    subgraph "Input Components"
        state["Atari State\n(4x84x84)"] --> state_enc["State Encoder CNN"]
        state_enc --> state_emb["State Embedding"]
        action["Previous Actions"] --> act_emb["Action Embedding"]
        rtg["Returns-to-Go"] --> rtg_emb["Return Embedding"]
        
        state_emb --> input
        act_emb --> input
        rtg_emb --> input
    end
    
    subgraph "Transformer Block Details"
        attention["CausalSelfAttention"]
        mlp["MLP\n(4x expansion)"]
        ln1["LayerNorm"]
        ln2["LayerNorm"]
        
        ln1 --> attention
        attention --> res1["+ Residual"]
        res1 --> ln2
        ln2 --> mlp
        mlp --> res2["+ Residual"]
    end

    blocks --> attention
```

Sources: [atari/mingpt/model_atari.py:119-146](), [atari/mingpt/model_atari.py:99-117](), [atari/mingpt/model_atari.py:53-97]()

## Key Components

### Configuration Classes

The model uses a hierarchical configuration system to define its parameters:

1. **GPTConfig**: Base configuration class that defines common parameters
   - `vocab_size`: Size of action vocabulary
   - `block_size`: Maximum context length
   - Dropout parameters: `embd_pdrop`, `resid_pdrop`, `attn_pdrop`

2. **GPT1Config**: Extends GPTConfig with GPT-1 specific parameters
   - `n_layer`: Number of transformer layers (12)
   - `n_head`: Number of attention heads (12)
   - `n_embd`: Embedding dimension size (768)

Sources: [atari/mingpt/model_atari.py:35-51]()

### State Encoder

The state encoder processes raw Atari frames using a CNN architecture:

```mermaid
flowchart LR
    input["Atari Frame\n(4x84x84)"] --> conv1["Conv2D\n(4→32, 8x8, stride=4)"]
    conv1 --> relu1["ReLU"]
    relu1 --> conv2["Conv2D\n(32→64, 4x4, stride=2)"]
    conv2 --> relu2["ReLU"]
    relu2 --> conv3["Conv2D\n(64→64, 3x3, stride=1)"]
    conv3 --> relu3["ReLU"]
    relu3 --> flat["Flatten"]
    flat --> fc["Linear\n(3136→n_embd)"]
    fc --> tanh["Tanh"]
    tanh --> output["State Embedding\n(n_embd)"]
```

Sources: [atari/mingpt/model_atari.py:149-152]()

### Embedding Components

The model uses several embedding components:

1. **Token Embedding**: Maps discrete tokens to vectors (`tok_emb`)
2. **Positional Embedding**: Encodes position information (`pos_emb`)
3. **Global Positional Embedding**: Encodes global timestep information (`global_pos_emb`)
4. **Return Embedding**: Embeds returns-to-go using a linear layer followed by tanh (`ret_emb`)
5. **Action Embedding**: Embeds discrete actions using an embedding layer followed by tanh (`action_embeddings`)

Sources: [atari/mingpt/model_atari.py:130-157]()

### Transformer Blocks

The model uses a stack of transformer blocks, each containing:

1. **Causal Self-Attention**: Implements masked multi-head attention
   - Contains key, query, and value projections
   - Uses a causal mask to ensure auto-regressive property
   - Includes attention dropout and residual dropout

2. **MLP Block**: Feed-forward network after attention
   - Linear expansion from `n_embd` to `4 * n_embd`
   - GELU activation
   - Linear projection back to `n_embd`
   - Residual dropout

Each block uses layer normalization and residual connections:
```
x = x + self.attn(self.ln1(x))
x = x + self.mlp(self.ln2(x))
```

Sources: [atari/mingpt/model_atari.py:99-117](), [atari/mingpt/model_atari.py:53-97]()

## Forward Pass

The forward pass is flexible to handle both training and inference, as well as two model types: "reward_conditioned" and "naive". The following table summarizes the sequence formatting based on model type and phase:

| Model Type | Phase | Sequence Format |
|------------|-------|-----------------|
| reward_conditioned | Training | [RTG, State, Action] × sequence_length |
| reward_conditioned | First Inference Step | [RTG, State] |
| naive | Training | [State, Action] × sequence_length |
| naive | First Inference Step | [State] |

The input processing steps in the forward pass:

1. Encode states via the CNN state encoder
2. Embed returns-to-go (if in reward_conditioned mode)
3. Embed actions (if provided)
4. Combine embeddings into a sequence based on model type
5. Add positional and global timestep embeddings
6. Pass through transformer blocks
7. Apply layer normalization
8. Generate logits via the prediction head
9. Extract relevant logits based on model type
10. Calculate loss if targets are provided

```mermaid
flowchart TD
    subgraph "Forward Pass"
        direction TB
        input1["States, Actions, RTGs, Timesteps"] --> state_enc["State Encoder"]
        input1 --> ret_emb["Return Embedding"]
        input1 --> act_emb["Action Embedding"]
        
        state_enc --> tok_emb["Token Embeddings"]
        ret_emb --> tok_emb
        act_emb --> tok_emb
        
        tok_emb --> add_pos["Add Position Embeddings"]
        add_pos --> drop["Dropout"]
        drop --> blocks["Transformer Blocks"]
        blocks --> ln_f["Layer Norm"]
        ln_f --> head["Prediction Head"]
        head --> extract["Extract Relevant Logits"]
        extract --> output["Action Logits"]
        
        targets["Targets (if provided)"] --> loss["Loss Calculation"]
        output --> loss
    end
```

Sources: [atari/mingpt/model_atari.py:220-281]()

### Model Types

The model supports two operating modes:

1. **reward_conditioned**: Takes returns-to-go as additional input to condition the model's predictions on expected returns
   - Sequence format: [RTG, State, Action, RTG, State, Action, ...]
   - Predicts actions at state positions

2. **naive**: A simpler approach that doesn't use returns-to-go
   - Sequence format: [State, Action, State, Action, ...]
   - Predicts actions at state positions

Sources: [atari/mingpt/model_atari.py:230-274]()

## Optimizer Configuration

The model implements a specialized optimizer configuration method that:

1. Separates parameters into two groups:
   - Parameters that receive weight decay (primarily linear and conv layer weights)
   - Parameters that don't receive weight decay (biases, layer norms, embeddings)

2. Uses AdamW optimizer with configurable learning rate and betas

This approach follows best practices for transformer models to improve training stability.

Sources: [atari/mingpt/model_atari.py:171-217]()

## Code Structure

The model code is organized as follows:

```mermaid
classDiagram
    class GELU {
        +forward(input)
    }
    
    class GPTConfig {
        +vocab_size
        +block_size
        +embd_pdrop
        +resid_pdrop
        +attn_pdrop
        +__init__(vocab_size, block_size, **kwargs)
    }
    
    class GPT1Config {
        +n_layer
        +n_head
        +n_embd
    }
    
    class CausalSelfAttention {
        +key
        +query
        +value
        +attn_drop
        +resid_drop
        +proj
        +mask
        +n_head
        +__init__(config)
        +forward(x, layer_past)
    }
    
    class Block {
        +ln1
        +ln2
        +attn
        +mlp
        +__init__(config)
        +forward(x)
    }
    
    class GPT {
        +config
        +model_type
        +tok_emb
        +pos_emb
        +global_pos_emb
        +drop
        +blocks
        +ln_f
        +head
        +block_size
        +state_encoder
        +ret_emb
        +action_embeddings
        +__init__(config)
        +get_block_size()
        +_init_weights(module)
        +configure_optimizers(train_config)
        +forward(states, actions, targets, rtgs, timesteps)
    }
    
    GPTConfig <|-- GPT1Config
    GPT *-- Block
    Block *-- CausalSelfAttention
    Block *-- GELU
    GPT *-- GELU
```

Sources: [atari/mingpt/model_atari.py:31-281]()

## Integration with Atari Environment

The GPT model integrates with the broader Atari implementation through:

1. **State Processing**: Handles raw Atari frames (4×84×84) through the state encoder
2. **Action Prediction**: Outputs action logits for the Atari action space
3. **Return Conditioning**: Enables conditioning on returns-to-go for return-guided behavior
4. **Timestep Encoding**: Uses global timestep information to differentiate positions in episodes

The model serves as the core component for the Decision Transformer in Atari environments, transforming the reinforcement learning problem into a sequence modeling task.

Sources: [atari/mingpt/model_atari.py:119-281]()

---

# Page: Atari: Dataset Creation

# Atari: Dataset Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/create_dataset.py](atari/create_dataset.py)
- [atari/fixed_replay_buffer.py](atari/fixed_replay_buffer.py)

</details>



## Purpose and Scope

This document explains the dataset creation process for training Decision Transformer models on Atari games. It covers how replay buffers are loaded, processed, and transformed into the format required by the model. For information about the Atari GPT model architecture, see [Atari: GPT Model](#4.1), and for details on the training process, see [Atari: Training Process](#4.3).

## Dataset Creation Pipeline Overview

The dataset creation process for Atari environments takes pre-recorded gameplay data stored in DQN replay buffers and transforms it into a sequence modeling format suitable for training Decision Transformer models.

```mermaid
flowchart LR
    subgraph "Data Source"
        buffers["DQN Replay Buffers"]
    end
    
    subgraph "Dataset Creation"
        create["create_dataset()"]
        fixed["FixedReplayBuffer"]
    end
    
    subgraph "Output"
        obs["Observations"]
        actions["Actions"]
        rtg["Rewards-to-go"]
        timesteps["Timesteps"]
        done_indices["Done Indices"]
    end
    
    buffers --> fixed
    fixed --> create
    create --> obs
    create --> actions
    create --> rtg
    create --> timesteps
    create --> done_indices
```

Sources: [atari/create_dataset.py:22-102](), [atari/fixed_replay_buffer.py:14-109]()

## FixedReplayBuffer

The `FixedReplayBuffer` class provides access to pre-collected experience data from DQN agents playing Atari games.

### Structure and Functionality

```mermaid
classDiagram
    class FixedReplayBuffer {
        -_data_dir: str
        -_loaded_buffers: bool
        -add_count: np.array
        -_replay_suffix: int
        -_replay_buffers: list
        +__init__(data_dir, replay_suffix, *args, **kwargs)
        +load_single_buffer(suffix)
        -_load_buffer(suffix)
        -_load_replay_buffers(num_buffers)
        +get_transition_elements()
        +sample_transition_batch(batch_size, indices)
    }
```

The buffer loads previously stored gameplay experiences from Dopamine's circular replay buffer format, providing access to transitions in the form of (state, action, reward, next_state, terminal) tuples.

Sources: [atari/fixed_replay_buffer.py:14-96]()

### Buffer Loading Process

```mermaid
flowchart TD
    init["__init__()"] --> load_check{"replay_suffix\nprovided?"}
    load_check -->|"Yes"| single["load_single_buffer()"]
    load_check -->|"No"| multiple["_load_replay_buffers()"]
    
    single --> load_buffer["_load_buffer()"]
    multiple --> list_dir["List checkpoint files"]
    list_dir --> parallel["Load buffers in parallel"]
    parallel --> load_buffer
    
    load_buffer --> dopamine["Load from Dopamine's\nOutOfGraphReplayBuffer"]
```

Sources: [atari/fixed_replay_buffer.py:17-89]()

## Dataset Creation Process

The `create_dataset()` function in [atari/create_dataset.py]() handles the transformation of raw gameplay data into a format suitable for training Decision Transformer models.

### Function Signature and Purpose

```python
def create_dataset(num_buffers, num_steps, game, data_dir_prefix, trajectories_per_buffer)
```

- `num_buffers`: Number of replay buffers to sample from
- `num_steps`: Target number of transitions to include in the dataset
- `game`: Name of the Atari game
- `data_dir_prefix`: Directory prefix where replay buffers are stored
- `trajectories_per_buffer`: Number of complete trajectories to load from each buffer

Sources: [atari/create_dataset.py:22-23]()

### Data Collection Process

```mermaid
flowchart TD
    start["Start create_dataset()"] --> init["Initialize empty lists\nfor obs, actions, returns"]
    init --> buffer_loop["While collected data < num_steps"]
    buffer_loop --> select["Select random buffer number"]
    select --> load["Load FixedReplayBuffer"]
    load --> traj_loop["For each trajectory to load"]
    traj_loop --> sample["Sample transition batch"]
    sample --> process["Process state format\n(transpose dimensions)"]
    process --> store["Store states, actions, returns"]
    store --> terminal{"Is terminal\nstate?"}
    terminal -->|"Yes"| mark["Mark trajectory end\nand update returns"]
    terminal -->|"No"| continue["Continue trajectory"]
    mark --> check_trajectories{"Loaded enough\ntrajectories?"}
    check_trajectories -->|"Yes"| exit_loop["Exit buffer loop"]
    check_trajectories -->|"No"| traj_loop
    continue --> traj_loop
    exit_loop --> buffer_loop
    buffer_loop --> convert["Convert lists to numpy arrays"]
    convert --> final["Return processed datasets"]
```

Sources: [atari/create_dataset.py:22-79]()

### Reward-To-Go Calculation

A critical transformation is the creation of reward-to-go (RTG) values, which represent the sum of future rewards from each state. These values are used as conditioning for the Decision Transformer.

```mermaid
flowchart LR
    start["Calculate RTG"] --> init["Initialize rtg array"]
    init --> traj_loop["For each trajectory\n(using done_idxs)"]
    traj_loop --> backward["Iterate backwards\nthrough trajectory"]
    backward --> sum["Sum future rewards\nfor each position"]
    sum --> store["Store in rtg array"]
    store --> next_traj["Move to next trajectory"]
    next_traj --> traj_loop
```

Sources: [atari/create_dataset.py:81-91]()

### Timestep Tracking

The dataset creation also generates timestep information, which tracks the position of each state within its trajectory.

```mermaid
flowchart LR
    start["Calculate timesteps"] --> init["Initialize timesteps array"]
    init --> traj_loop["For each trajectory\n(using done_idxs)"]
    traj_loop --> enumerate["Assign ascending values\n0, 1, 2, ... within trajectory"]
    enumerate --> next_traj["Move to next trajectory"]
    next_traj --> traj_loop
```

Sources: [atari/create_dataset.py:93-100]()

## Dataset Structure

The final dataset consists of the following components:

| Component | Description | Type | Purpose |
|-----------|-------------|------|---------|
| `obss` | Observations/states | List of arrays | Visual input to the model |
| `actions` | Agent actions | Numpy array | Actions taken in each state |
| `returns` | Episode returns | Numpy array | Total return for each trajectory |
| `done_idxs` | Trajectory end indices | Numpy array | Marks the end of each trajectory |
| `rtg` | Rewards-to-go | Numpy array | Sum of future rewards from each state |
| `timesteps` | Position in trajectory | Numpy array | Temporal position information |

This structured data provides the Decision Transformer with both state information and the context needed for return-conditioned policy learning.

Sources: [atari/create_dataset.py:76-102]()

## Integration with Training

The dataset created by this process serves as input to the training pipeline. The structured format allows the Decision Transformer to learn from context-action-return sequences and generate policies conditioned on desired returns.

```mermaid
flowchart LR
    subgraph "Dataset Creation"
        create["create_dataset()"]
        output["obss, actions, returns,\ndone_idxs, rtg, timesteps"]
    end
    
    subgraph "Model Training"
        dataset["StateActionReturnDataset"]
        trainer["TrainerAtari"]
        model["GPT Model"]
    end
    
    create --> output
    output --> dataset
    dataset --> trainer
    trainer --> model
```

The final dataset structure provides all the necessary information for training a sequence model to predict actions based on state history and desired returns, enabling the Decision Transformer approach to work effectively with Atari gameplay data.

Sources: [atari/create_dataset.py:22-102]()

---

# Page: Atari: Training Process

# Atari: Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/mingpt/trainer_atari.py](atari/mingpt/trainer_atari.py)
- [atari/run_dt_atari.py](atari/run_dt_atari.py)

</details>



## Purpose and Scope

This document describes the training process for the Decision Transformer model on Atari games. It covers the configuration, training loop implementation, optimization strategies, and evaluation methods used during training. For information about the GPT model architecture used in Atari environments, see [Atari: GPT Model](#4.1). For details on dataset creation, see [Atari: Dataset Creation](#4.2).

Sources: [atari/run_dt_atari.py:1-90](), [atari/mingpt/trainer_atari.py:11-14]()

## Training Process Overview

The training process converts reinforcement learning into a sequence modeling problem by training a GPT-based model to predict actions based on states, returns-to-go, and timesteps. The process involves:

1. Dataset preparation using pre-collected experience from DQN replay buffers
2. Model configuration (GPT-based architecture)
3. Training loop setup with optimization parameters
4. Periodic evaluation of model performance during training

The following diagram illustrates the high-level training workflow:

```mermaid
flowchart TD
    subgraph "Training Initialization"
        A["Command-line Arguments"] --> B["create_dataset()"]
        B --> C["StateActionReturnDataset"]
        C --> D["GPTConfig & Model"]
        D --> E["TrainerConfig"]
        E --> F["Trainer.train()"]
    end
    
    subgraph "Training Loop"
        F --> G["run_epoch()"]
        G --> H["Model Forward Pass"]
        H --> I["Loss Calculation"]
        I --> J["Backpropagation"]
        J --> K["Learning Rate Scheduling"]
        K --> G
    end
    
    subgraph "Evaluation"
        G --> L["get_returns()"]
        L --> M["Environment Interaction"]
        M --> N["Performance Metrics"]
        N --> G
    end
```

Sources: [atari/run_dt_atari.py:68-90](), [atari/mingpt/trainer_atari.py:57-173]()

## Training Initialization

### Command-line Arguments

The training process starts with parsing command-line arguments to configure various aspects of training, including:

| Argument | Purpose | Default |
|----------|---------|---------|
| `seed` | Random seed for reproducibility | 123 |
| `context_length` | Sequence length for the transformer | 30 |
| `epochs` | Number of training epochs | 5 |
| `model_type` | Type of conditioning ('reward_conditioned' or 'naive') | 'reward_conditioned' |
| `num_steps` | Number of environment steps to use | 500000 |
| `num_buffers` | Number of replay buffers to use | 50 |
| `game` | Atari game to train on | 'Breakout' |
| `batch_size` | Batch size for training | 128 |
| `trajectories_per_buffer` | Number of trajectories to sample per buffer | 10 |

Sources: [atari/run_dt_atari.py:22-34]()

### Dataset Creation

The dataset is created using the `create_dataset` function, which loads experience from DQN replay buffers. This data is then wrapped in a `StateActionReturnDataset` class which handles data preparation for the transformer model.

```mermaid
classDiagram
    class StateActionReturnDataset {
        +data
        +block_size
        +vocab_size
        +actions
        +done_idxs
        +rtgs
        +timesteps
        +__len__()
        +__getitem__(idx)
    }
    
    note for StateActionReturnDataset "Provides sequence data:\n- states: (block_size, 4*84*84)/255\n- actions: (block_size, 1)\n- rtgs: (block_size, 1)\n- timesteps: (1, 1)"
```

The dataset provides sequence data consisting of states, actions, returns-to-go, and timesteps. The `__getitem__` method handles proper sequence construction, ensuring sequences don't cross episode boundaries.

Sources: [atari/run_dt_atari.py:38-66](), [atari/run_dt_atari.py:68](), [atari/run_dt_atari.py:77]()

### Model and Training Configuration

The model is configured using `GPTConfig` and instantiated as a `GPT` model. Training parameters are specified through `TrainerConfig`:

```mermaid
flowchart LR
    subgraph "Model Configuration"
        MC1["mconf = GPTConfig(...)"] --> MC2["model = GPT(mconf)"]
    end
    
    subgraph "Training Configuration"
        TC1["tconf = TrainerConfig(...)"] --> TC2["trainer = Trainer(model, dataset, None, tconf)"]
        TC2 --> TC3["trainer.train()"]
    end
    
    MC2 --> TC1
```

Key training configuration parameters include:

| Parameter | Purpose | Value |
|-----------|---------|-------|
| `max_epochs` | Number of training epochs | From args |
| `batch_size` | Batch size for training | From args |
| `learning_rate` | Initial learning rate | 6e-4 |
| `lr_decay` | Whether to use learning rate decay | True |
| `warmup_tokens` | Tokens before warmup completes | 512*20 |
| `final_tokens` | Tokens at which LR reaches minimum | 2*dataset_len*context_length*3 |
| `grad_norm_clip` | Gradient clipping threshold | 1.0 |

Sources: [atari/run_dt_atari.py:79-90](), [atari/mingpt/trainer_atari.py:37-55]()

## Training Loop Implementation

The training loop is implemented in the `Trainer` class's `train` method, which runs epochs and evaluates the model periodically.

```mermaid
flowchart TD
    subgraph "Trainer.train()"
        TA["Configure Optimizer"] --> TB["Initialize Tokens Counter"]
        TB --> TC["For Each Epoch"]
        TC --> TD["run_epoch('train')"]
        TD --> TE["Model Evaluation"]
        TE --> TC
    end
    
    subgraph "run_epoch()"
        RE1["Create DataLoader"] --> RE2["For Each Batch"]
        RE2 --> RE3["Move Data to Device"]
        RE3 --> RE4["Forward Pass"]
        RE4 --> RE5["Calculate Loss"]
        RE5 --> RE6["Backpropagation (if training)"]
        RE6 --> RE7["Update Learning Rate"]
        RE7 --> RE2
    end
    
    TD --> RE1
```

Sources: [atari/mingpt/trainer_atari.py:77-172](), [atari/mingpt/trainer_atari.py:82-138]()

### Optimization Process

The optimization process includes:

1. **Zero Gradients**: Resetting gradients for each batch
2. **Backward Pass**: Computing gradients through backpropagation
3. **Gradient Clipping**: Preventing gradient explosion
4. **Parameter Update**: Updating model weights
5. **Learning Rate Scheduling**: Adjusting learning rate based on progress

The learning rate scheduling uses a linear warmup followed by cosine decay:

```mermaid
flowchart TD
    subgraph "Learning Rate Scheduling"
        LA["tokens < warmup_tokens?"] -->|"Yes"| LB["Linear Warmup:\nlr_mult = tokens / warmup_tokens"]
        LA -->|"No"| LC["Cosine Decay:\nlr_mult = max(0.1, 0.5 * (1.0 + cos(π * progress)))"]
        LB --> LD["lr = base_lr * lr_mult"]
        LC --> LD
        LD --> LE["Update Optimizer's lr"]
    end
```

Sources: [atari/mingpt/trainer_atari.py:107-129]()

### Forward Pass and Loss Calculation

During training, the model processes batches of state, action, and return-to-go sequences. The forward pass includes:

1. Moving data to the appropriate device
2. Running the model with states, target actions, returns-to-go, and timesteps
3. Computing the loss from action predictions
4. Averaging the loss across parallel devices (if using DataParallel)

Sources: [atari/mingpt/trainer_atari.py:93-105]()

## Evaluation During Training

The model is evaluated after each epoch by testing its performance on the target Atari environment. The evaluation uses predefined target returns based on the game:

| Game | Target Return |
|------|---------------|
| Breakout | 90 |
| Seaquest | 1150 |
| Qbert | 14000 |
| Pong | 20 |

```mermaid
flowchart TD
    subgraph "get_returns()"
        GA["Initialize Environment"] --> GB["For 10 Episodes"]
        GB --> GC["Reset Environment"]
        GC --> GD["Initial State → Initial RTG"]
        GD --> GE["Sample Action from Model"]
        GE --> GF["Take Action in Environment"]
        GF --> GG["Update State and RTG"]
        GG --> GH["Episode Done?"]
        GH -->|"No"| GE
        GH -->|"Yes"| GI["Record Episode Return"]
        GI --> GB
        GB --> GJ["Calculate Average Return"]
    end
```

The evaluation process:

1. Sets the model to evaluation mode
2. Initializes the Atari environment
3. Runs 10 episodes using the model for action selection
4. For each episode:
   - Starts with the target return-to-go
   - Updates return-to-go after each step based on rewards received
   - Samples actions from the model conditioned on states, past actions, RTGs, and timesteps
5. Calculates and reports the average return across all episodes

Sources: [atari/mingpt/trainer_atari.py:174-222](), [atari/mingpt/trainer_atari.py:157-172]()

## Environment Interaction

The `Env` class handles interaction with the Atari Learning Environment (ALE), providing methods for:

```mermaid
classDiagram
    class Env {
        +_get_state()
        +_reset_buffer()
        +reset()
        +step(action)
        +train()
        +eval()
        +action_space()
        +render()
        +close()
    }
    
    class Args {
        +device
        +seed
        +max_episode_length
        +game
        +history_length
    }
    
    Env --> Args
```

Key environment handling components:

1. **State representation**: Grayscale frames resized to 84x84 pixels and normalized to [0,1]
2. **Action execution**: Processing actions through the ALE interface
3. **Observation stacking**: Maintaining a history of frames (typically 4) as the state
4. **Reward tracking**: Accumulating rewards across frame skips
5. **Terminal detection**: Detecting episode termination or life loss

The environment can operate in two modes:
- **Training mode**: Considers loss of life as terminal (for better learning)
- **Evaluation mode**: Only considers actual game over as terminal

Sources: [atari/mingpt/trainer_atari.py:225-312](), [atari/mingpt/trainer_atari.py:313-319]()

## Complete Training Data Flow

The following diagram illustrates the complete data flow during training:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        DP1["DQN Replay Buffers"] --> DP2["create_dataset()"]
        DP2 --> DP3["StateActionReturnDataset"]
    end
    
    subgraph "Model Architecture"
        MA1["GPTConfig"] --> MA2["GPT Model"]
    end
    
    subgraph "Training Process"
        TP1["TrainerConfig"] --> TP2["Trainer"]
        DP3 --> TP2
        MA2 --> TP2
        TP2 --> TP3["Optimization Loop"]
        TP3 --> TP4["Periodic Evaluation"]
        TP4 --> TP5["Environment Interaction"]
        TP5 --> TP4
    end
    
    DP3 --> MA1
```

Sources: [atari/run_dt_atari.py:68-90](), [atari/mingpt/trainer_atari.py:57-222]()

---

# Page: Atari: Sampling and Utilities

# Atari: Sampling and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/mingpt/utils.py](atari/mingpt/utils.py)

</details>



## Purpose and Scope

This document outlines the sampling process and utility functions used in the Atari implementation of the Decision Transformer. These components are critical for model inference, action generation, and environment interaction. The utilities facilitate model evaluation by enabling the model to generate appropriate actions based on states and desired returns-to-go.

For information about the overall Atari implementation, see [Atari Implementation](#4). For details on the Atari model architecture, see [Atari: GPT Model](#4.1). For training specifics, see [Atari: Training Process](#4.3).

## Core Utility Functions

The Atari implementation includes several essential utility functions that support both training and inference processes:

### Setting Random Seeds

The `set_seed` function ensures reproducibility across runs by setting all relevant random number generators to a specified seed:

```mermaid
flowchart TD
    setSeed["set_seed(seed)"] --> random["random.seed(seed)"]
    setSeed --> numpy["np.random.seed(seed)"]
    setSeed --> torchCPU["torch.manual_seed(seed)"]
    setSeed --> torchGPU["torch.cuda.manual_seed_all(seed)"]
```

This function centralizes seed setting across all randomization sources: Python's built-in random module, NumPy, PyTorch CPU, and PyTorch CUDA operations.

Sources: [atari/mingpt/utils.py:17-21]()

### Top-K Logits Processing

The `top_k_logits` function implements top-k filtering, a technique that restricts sampling to only the k most likely tokens:

```mermaid
flowchart LR
    logits["Input Logits"] --> topk["torch.topk(logits, k)"]
    topk --> v["Top k values"]
    topk --> ix["Top k indices"]
    v --> threshold["Threshold = v[:, [-1]]"]
    logits --> clone["out = logits.clone()"]
    threshold --> mask["Set values < threshold to -Inf"]
    clone --> mask
    mask --> filtered["Filtered Logits"]
```

This function replaces the probability of all but the top k most likely actions with negative infinity, effectively eliminating them from consideration during sampling.

Sources: [atari/mingpt/utils.py:23-27]()

## Sampling Process

The cornerstone of the Atari implementation's inference capability is the `sample` function, which generates actions from the trained Decision Transformer model.

### Function Overview

```mermaid
flowchart TD
    sample["sample(model, x, steps, ...)"] --> eval["Set model to eval mode"]
    eval --> loop["For each step in range(steps)"]
    loop --> crop["Crop context if needed"]
    crop --> forward["model(x_cond, actions, rtgs, timesteps)"]
    forward --> logits["Extract final step logits"]
    logits --> temp["Apply temperature scaling"]
    temp --> topk["Apply top-k filtering (optional)"]
    topk --> probs["Convert to probabilities with softmax"]
    probs --> decision{"sample parameter?"}
    decision -->|True| multinomial["Multinomial sampling"]
    decision -->|False| greedy["Greedy selection (topk with k=1)"]
    multinomial --> append["Return selected action"]
    greedy --> append
```

The sampling process handles:
1. Context window management
2. Model inference
3. Logit processing (temperature scaling, top-k filtering)
4. Action selection (stochastic or deterministic)

Sources: [atari/mingpt/utils.py:29-62]()

### Key Parameters

The `sample` function accepts several parameters that control its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | GPT | The trained model used to generate actions |
| `x` | Tensor | Conditioning sequence (states) |
| `steps` | int | Number of steps to sample |
| `temperature` | float | Controls randomness (higher = more random) |
| `sample` | bool | Whether to sample stochastically or select greedily |
| `top_k` | int | If set, restricts sampling to top k options |
| `actions` | Tensor | Previously taken actions |
| `rtgs` | Tensor | Return-to-go values |
| `timesteps` | Tensor | Timestep information |

Sources: [atari/mingpt/utils.py:30]()

## Context Window Management

The Decision Transformer operates on a fixed context window. The sampling function handles this constraint by cropping input sequences when they exceed the model's context size:

```mermaid
flowchart LR
    input["Input sequences<br>(states, actions, rtgs)"] --> check{"Length > block_size/3?"}
    check -->|Yes| crop["Crop to last block_size/3 tokens"]
    check -->|No| keep["Keep entire sequence"]
    crop --> model["Model inference"]
    keep --> model
```

This approach ensures that the model always works with the most recent and relevant context, while respecting its architectural limitations.

Sources: [atari/mingpt/utils.py:41-44]()

## Action Selection Process

After obtaining logits from the model, the sampling function processes them to produce the next action:

```mermaid
flowchart TD
    logits["Raw logits"] --> temperature["Divide by temperature"]
    temperature --> filtering{"top_k parameter set?"}
    filtering -->|Yes| topk["Apply top_k_logits"]
    filtering -->|No| skip["Skip filtering"]
    topk --> softmax["Apply softmax"]
    skip --> softmax
    softmax --> probs["Probability distribution"]
    probs --> selectionMode{"sample=True?"}
    selectionMode -->|Yes| stochastic["Multinomial sampling<br>torch.multinomial()"]
    selectionMode -->|No| deterministic["Greedy selection<br>torch.topk(k=1)"]
    stochastic --> action["Selected action"]
    deterministic --> action
```

This process balances exploration and exploitation:
- Higher temperature values make the distribution more uniform, increasing randomness
- Top-k filtering eliminates low-probability actions
- The `sample` parameter toggles between stochastic sampling and deterministic selection

Sources: [atari/mingpt/utils.py:47-60]()

## Integration with Atari Environment

The sampling function serves as the critical interface between the trained model and the Atari environment:

```mermaid
flowchart LR
    environment["Atari Environment"] --> state["Current state"]
    state --> context["Build context<br>(state, actions, rtgs)"]
    context --> sample["sample() function"]
    sample --> model["Decision Transformer<br>Model"]
    model --> logits["Action logits"]
    logits --> action["Selected action"]
    action --> environment
```

During evaluation, this cycle repeats at each timestep, with the model generating actions based on the current state, action history, and desired return-to-go.

Sources: [atari/mingpt/utils.py:29-62]()

## Practical Usage

The sampling function is typically used in two main scenarios:

1. **During evaluation**: To generate actions for interacting with the environment when assessing model performance

2. **For trajectory visualization**: To demonstrate the model's learned behavior across different return-to-go targets

A typical evaluation procedure would:
1. Initialize the environment and set initial states
2. Set a desired return-to-go (performance target)
3. Call the `sample` function repeatedly to generate actions
4. Feed actions to the environment and collect new states
5. Update the context with new observations
6. Continue until episode termination

This process allows measuring how effectively the Decision Transformer can achieve specified returns in Atari games.

Sources: [atari/mingpt/utils.py:29-62]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [atari/conda_env.yml](atari/conda_env.yml)
- [atari/run.sh](atari/run.sh)

</details>



This document provides detailed instructions for setting up the necessary environments to run the Decision Transformer code. The repository contains two separate implementations: one for Atari games and one for OpenAI Gym environments, each with its own set of dependencies and setup requirements.

For information about running experiments after setup, see [Atari Implementation](#4) and [Gym Implementation](#3).

## Repository Structure for Environment Setup

```mermaid
graph TD
    root["kzl/decision-transformer"] --> readme["README.md"]
    root --> atari_dir["atari/ Directory"]
    root --> gym_dir["gym/ Directory"]
    
    atari_dir --> conda_env["conda_env.yml<br>(Atari Environment Config)"]
    atari_dir --> run_sh["run.sh<br>(Example Script Commands)"]
    atari_dir --> run_dt["run_dt_atari.py<br>(Main Experiment Script)"]
    
    gym_dir --> experiment["experiment.py<br>(Main Gym Experiment Script)"]
    
    conda_env --> py37["Python 3.7.9"]
    conda_env --> pytorch["PyTorch 1.2"]
    conda_env --> other_deps["Other Dependencies"]
```

Sources: [README.md](), [atari/conda_env.yml]()

## Environment Setup Process Overview

```mermaid
flowchart TD
    start["kzl/decision-transformer"] --> atari_setup["Atari Setup"]
    start --> gym_setup["Gym Setup"]
    
    atari_setup --> conda_create["Create Conda Environment<br>Using atari/conda_env.yml"]
    conda_create --> conda_activate["Activate Environment<br>conda activate decision-transformer-atari"]
    conda_activate --> run_atari["Run Experiments<br>Via atari/run_dt_atari.py"]
    
    gym_setup --> py_env["Create Python Environment"]
    py_env --> install_deps["Install Dependencies<br>torch, gym, d4rl, mujoco-py"]
    install_deps --> run_gym["Run Experiments<br>Via gym/experiment.py"]
```

Sources: [README.md:17-21](), [atari/conda_env.yml](), [atari/run.sh]()

## Dependencies Overview

The following table summarizes the key dependencies for each implementation:

| Dependency | Atari Implementation | Gym Implementation |
|------------|---------------------|-------------------|
| Python     | 3.7.9               | 3.7+              |
| PyTorch    | 1.2 with CUDA 10.0  | Latest stable     |
| NumPy      | ✓                   | ✓                 |
| OpenAI Gym | ✓                   | ✓                 |
| TensorFlow | GPU ≥1.13           | -                 |
| Atari-py   | ✓                   | -                 |
| Dopamine   | ✓                   | -                 |
| D4RL       | -                   | ✓                 |
| MuJoCo     | -                   | ✓                 |

Sources: [atari/conda_env.yml]()

## Dependency Relationships

```mermaid
graph TD
    subgraph "Core_Dependencies"
        pytorch["PyTorch"]
        gym["OpenAI Gym"]
        numpy["NumPy"]
    end
    
    subgraph "Atari_Dependencies"
        torch12["PyTorch 1.2"]
        cuda10["CUDA Toolkit 10.0"]
        opencv["OpenCV"]
        tf_gpu["TensorFlow-GPU ≥1.13"]
        atari_py["atari-py"]
        dopamine["google/dopamine"]
    end
    
    subgraph "Gym_Dependencies"
        d4rl["D4RL Datasets"]
        mujoco["MuJoCo Physics Engine"]
    end
    
    pytorch --> torch12
    torch12 --> cuda10
    gym --> atari_py
    gym --> mujoco
    mujoco --> d4rl
```

Sources: [atari/conda_env.yml]()

## Setting Up the Atari Environment

The Atari implementation uses Conda for environment management with configuration defined in `atari/conda_env.yml`.

### Creating the Conda Environment

1. Ensure you have Anaconda or Miniconda installed on your system
2. Navigate to the `atari` directory in the repository
3. Create the Conda environment using the provided configuration file:
   ```bash
   conda env create -f conda_env.yml
   ```
4. Activate the environment:
   ```bash
   conda activate decision-transformer-atari
   ```

### Key Components in the Atari Conda Environment

The Conda environment includes the following components as specified in `atari/conda_env.yml`:

```
name: decision-transformer-atari
channels:
- pytorch
dependencies:
- python=3.7.9
- pytorch=1.2
- cudatoolkit=10.
- numpy
- psutil
- opencv
- pip
- pip:
  - atari-py
  - pyprind
  - tensorflow-gpu>=1.13
  - absl-py
  - atari-py
  - gin-config
  - gym
  - tqdm
  - blosc
  - git+https://github.com/google/dopamine.git
```

Sources: [atari/conda_env.yml:1-22]()

### Running Atari Experiments

After setting up the environment, you can run experiments using the provided scripts:
1. Ensure you are in the `atari` directory
2. Use the `run_dt_atari.py` script with appropriate parameters
3. The provided `run.sh` script offers examples of experiment configurations

Example command from `run.sh`:
```bash
python run_dt_atari.py --seed 123 --context_length 30 --epochs 5 --model_type 'reward_conditioned' --num_steps 500000 --num_buffers 50 --game 'Breakout' --batch_size 128
```

Sources: [atari/run.sh:1-5]()

## Setting Up the Gym Environment

The Gym implementation requires setting up a Python environment with dependencies for OpenAI Gym and D4RL datasets.

### Required Dependencies

To run the Gym implementation, you need:
1. Python 3.7+
2. PyTorch
3. OpenAI Gym
4. D4RL dataset package
5. MuJoCo physics engine (for robotics environments)

### Installation Steps

1. Create a Python environment (using venv, conda, or your preferred method)
   ```bash
   # Using venv
   python -m venv dt_gym_env
   source dt_gym_env/bin/activate  # On Windows: dt_gym_env\Scripts\activate
   
   # Or using conda
   conda create -n dt-gym python=3.7
   conda activate dt-gym
   ```

2. Install the required packages:
   ```bash
   pip install torch numpy gym d4rl mujoco-py
   ```

3. Install any additional environment-specific dependencies

### Running Gym Experiments

After setting up the environment:
1. Navigate to the `gym` directory
2. Run experiments using the provided scripts, particularly `experiment.py`

Sources: [README.md:17-21]()

## Common Environment Issues and Troubleshooting

```mermaid
graph TD
    issues["Common Environment Issues"] --> cuda_issues["CUDA Compatibility Issues"]
    issues --> mujoco_issues["MuJoCo Installation Problems"]
    issues --> dopamine_issues["Dopamine Installation Issues"]
    issues --> pkg_conflicts["Package Conflicts"]
    
    cuda_issues --> cuda_fix["Ensure CUDA 10.0 compatibility<br>with PyTorch 1.2"]
    mujoco_issues --> mujoco_fix["Set environment variables<br>Download correct MuJoCo binaries"]
    dopamine_issues --> dopamine_fix["Try specific commit/version<br>from Dopamine repository"]
    pkg_conflicts --> pkg_fix["Use separate environments<br>for Atari and Gym"]
```

### CUDA Compatibility Issues
- Ensure your CUDA version is compatible with PyTorch 1.2 (CUDA 10.0)
- Install CUDA separately if not already available on your system

### Gym/MuJoCo Installation Problems
- MuJoCo installation requires downloading MuJoCo binaries
- Set `LD_LIBRARY_PATH` environment variable for MuJoCo to function properly
- Certain versions of mujoco-py may have compatibility issues with newer Python versions

### Dopamine Installation Issues
- The Atari environment installs Dopamine directly from GitHub
- If encountering issues, try installing a specific commit/version of Dopamine

### Package Conflicts
- Use separate environments for Atari and Gym implementations to avoid package conflicts
- Be cautious when upgrading packages as it might break dependencies

Sources: [atari/conda_env.yml:10-22]()

---

# Page: Comparison and Evaluation

# Comparison and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/mingpt/trainer_atari.py](atari/mingpt/trainer_atari.py)
- [atari/run_dt_atari.py](atari/run_dt_atari.py)
- [gym/decision_transformer/models/decision_transformer.py](gym/decision_transformer/models/decision_transformer.py)
- [gym/experiment.py](gym/experiment.py)

</details>



This document provides a technical comparison between the Gym and Atari implementations of Decision Transformer, along with a detailed analysis of their evaluation methodologies and performance metrics. For information about the specific architecture details of each implementation, see [Decision Transformer Architecture](#2) and the respective implementation pages ([Gym Implementation](#3) and [Atari Implementation](#4)).

## Implementation Comparison

Decision Transformer's implementation varies significantly between the OpenAI Gym and Atari environments, with key differences in model architecture, environment handling, and evaluation approaches.

### Architectural Comparison

```mermaid
flowchart LR
    subgraph "Gym Implementation"
        g_input["Input Sequence"] --> g_embed["Embeddings 
        (state, action, return, time)"]
        g_embed --> g_transformer["GPT2Model 
        Transformer"]
        g_transformer --> g_predict["Action 
        Prediction"]
    end
    
    subgraph "Atari Implementation"
        a_input["Input Sequence"] --> a_embed["Embeddings 
        (state, action, rtg, time)"]
        a_embed --> a_transformer["GPT 
        with MinGPT"]
        a_transformer --> a_predict["Action 
        Prediction"]
    end
    
    g_predict -.-> gym_eval["Gym eval_episodes"]
    a_predict -.-> atari_eval["Atari get_returns"]
```

Sources: [gym/decision_transformer/models/decision_transformer.py:11-102](), [atari/mingpt/trainer_atari.py:174-222]()

The diagram illustrates the key architectural differences between the two implementations. While both use transformer-based architectures, they differ in their embedding approaches and evaluation methodologies.

### Model Parameter Comparison

| Parameter | Gym Implementation | Atari Implementation |
|-----------|-------------------|---------------------|
| State representation | Continuous vectors | Pixel-based frames |
| Action space | Continuous | Discrete |
| Transformer type | GPT2Model variant | MinGPT implementation |
| Context length | Configurable (default varies) | Fixed at 30 |
| Return conditioning | Returns-to-go (RTG) | Target return |
| Embedding approach | Separate embeddings combined | Unified embedding |

Sources: [gym/decision_transformer/models/decision_transformer.py:17-53](), [atari/run_dt_atari.py:79-81]()

## Evaluation Methodologies

```mermaid
flowchart TD
    subgraph "Gym Evaluation Process"
        g_start["Initialize Environment"] --> g_target["Set Target Return"]
        g_target --> g_episode["Run Episode"]
        g_episode --> g_measure["Measure Return & Length"]
        g_measure --> g_stats["Calculate Statistics"]
        g_stats --> g_log["Log Results"]
    end
    
    subgraph "Atari Evaluation Process"
        a_start["Initialize Atari Env"] --> a_target["Set Game-specific Target"]
        a_target --> a_episodes["Run 10 Episodes"]
        a_episodes --> a_actions["Sample Actions"]
        a_actions --> a_avg["Calculate Average Return"]
        a_avg --> a_log["Log Results"]
    end
```

Sources: [gym/experiment.py:166-206](), [atari/mingpt/trainer_atari.py:174-222]()

### Gym Environment Evaluation

The Gym implementation evaluates models by:

1. Setting environment-specific target returns:
   - Hopper: 3600, 1800
   - HalfCheetah: 12000, 6000
   - Walker2d: 5000, 2500
   - Reacher2d: 76, 40

2. Using two evaluation functions:
   - `evaluate_episode_rtg` for Decision Transformer
   - `evaluate_episode` for Behavior Cloning

3. Calculating comprehensive metrics:
   - Mean and standard deviation of returns
   - Mean and standard deviation of episode lengths

The evaluation process creates a trainer that periodically evaluates the model throughout training, using the `eval_episodes` function:

```python
trainer = SequenceTrainer(
    model=model,
    optimizer=optimizer,
    batch_size=batch_size,
    get_batch=get_batch,
    scheduler=scheduler,
    loss_fn=lambda s_hat, a_hat, r_hat, s, a, r: torch.mean((a_hat - a)**2),
    eval_fns=[eval_episodes(tar) for tar in env_targets],
)
```

Sources: [gym/experiment.py:166-206](), [gym/experiment.py:248-256]()

### Atari Games Evaluation

The Atari implementation follows a different approach:

1. Setting game-specific target returns:
   - Breakout: 90
   - Seaquest: 1150
   - Qbert: 14000
   - Pong: 20

2. Running 10 episodes and calculating the average reward

3. Using a sampling-based approach to generate actions:
   ```python
   sampled_action = sample(self.model.module, state, 1, temperature=1.0, sample=True, actions=None, 
       rtgs=torch.tensor(rtgs, dtype=torch.long).to(self.device).unsqueeze(0).unsqueeze(-1), 
       timesteps=torch.zeros((1, 1, 1), dtype=torch.int64).to(self.device))
   ```

4. Evaluating after each training epoch (not during training)

Sources: [atari/mingpt/trainer_atari.py:157-172](), [atari/mingpt/trainer_atari.py:174-222]()

## Data Processing and Model Training

```mermaid
flowchart LR
    subgraph "Data Handling"
        direction TB
        Gym_data["D4RL Datasets"] --> Gym_process["experiment.py get_batch"]
        Atari_data["DQN Replay Buffers"] --> Atari_process["StateActionReturnDataset"]
    end
    
    subgraph "Model Training"
        direction TB
        Gym_train["SequenceTrainer/ActTrainer"] --> Gym_eval["eval_episodes"]
        Atari_train["GPT Trainer"] --> Atari_eval["get_returns"]
    end
    
    Gym_process --> Gym_train
    Atari_process --> Atari_train
    
    Gym_eval --> Results["Performance Comparison"]
    Atari_eval --> Results
```

Sources: [gym/experiment.py:118-164](), [atari/run_dt_atari.py:38-66](), [gym/experiment.py:248-256](), [atari/mingpt/trainer_atari.py:174-222]()

### Data Processing Comparison

| Aspect | Gym Implementation | Atari Implementation |
|--------|-------------------|---------------------|
| Data source | D4RL datasets (`data/{env_name}-{dataset}-v2.pkl`) | Fixed replay buffers from DQN |
| Batch creation | Dynamic batch creation via `get_batch` | Static dataset via `StateActionReturnDataset` |
| State normalization | Mean/std normalization | Pixel scaling (divide by 255) |
| Return scaling | Environment-specific scaling factors | No explicit scaling (uses raw returns) |
| Trajectory selection | Uses top percentile trajectories | Uses all trajectories from replay buffer |

Sources: [gym/experiment.py:68-117](), [atari/run_dt_atari.py:68]()

## Performance Metrics and Evaluation Results

### Evaluation Parameters

| Parameter | Gym Implementation | Atari Implementation |
|-----------|-------------------|---------------------|
| Evaluation frequency | Every training iteration | After each epoch |
| Number of episodes | Configurable (default: 100) | Fixed at 10 |
| Performance metric | Mean/std of returns and lengths | Average return over episodes |
| Target conditions | Multiple target returns per env | Single target return per game |

Sources: [gym/experiment.py:166-206](), [atari/mingpt/trainer_atari.py:174-222]()

### Training and Evaluation Flow

```mermaid
flowchart TD
    subgraph "Gym Implementation"
        g_dataset["Load D4RL Dataset"] --> g_select["Select Top Trajectories"]
        g_select --> g_model["Initialize DT/BC Model"]
        g_model --> g_train["Train using Trainer"]
        g_train --> g_eval["Evaluate with Target Returns"]
    end
    
    subgraph "Atari Implementation"
        a_buffer["Load DQN Replay Buffers"] --> a_dataset["Create Dataset"]
        a_dataset --> a_model["Initialize GPT Model"]
        a_model --> a_train["Train Epochs"]
        a_train --> a_test["Test with Target Returns"]
    end
    
    g_eval --> compare["Compare Performance"]
    a_test --> compare
```

Sources: [gym/experiment.py:26-280](), [atari/run_dt_atari.py:1-90]()

## Implementation-Specific Considerations

### Gym Implementation Strengths and Limitations

**Strengths:**
- Handles continuous state and action spaces
- Multiple evaluation target returns
- Comprehensive statistics (mean, std of returns and lengths)
- Supports comparison with Behavior Cloning baseline
- Flexible trajectory selection (percentage-based)

**Limitations:**
- Limited to environments with low-dimensional state spaces
- Requires pre-collected datasets (D4RL)

Sources: [gym/experiment.py:38-60](), [gym/experiment.py:166-206]()

### Atari Implementation Strengths and Limitations

**Strengths:**
- Handles high-dimensional visual inputs
- Integrated with Atari environment interface
- Efficient replay buffer utilization
- Direct rendering capabilities for visualization

**Limitations:**
- Fixed evaluation protocol (10 episodes)
- Limited to discrete action spaces
- Specific to Atari environment interface

Sources: [atari/mingpt/trainer_atari.py:225-312](), [atari/mingpt/trainer_atari.py:174-222]()

## Integration with Environment APIs

```mermaid
flowchart LR
    subgraph "Gym Environment Interaction"
        direction TB
        g_model["DecisionTransformer"] --> get_action["get_action Method"]
        get_action --> eval_ep["evaluate_episode_rtg"]
        eval_ep --> g_env["Gym Environment"]
        g_env --> g_metrics["Performance Metrics"]
    end
    
    subgraph "Atari Environment Interaction"
        direction TB
        a_model["GPT Model"] --> sample["sample Function"]
        sample --> get_returns["get_returns Method"]
        get_returns --> a_env["Atari Environment"]
        a_env --> a_metrics["Average Return"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:103-140](), [atari/mingpt/trainer_atari.py:174-222]()

## Implementation Trade-offs

| Aspect | Gym Implementation | Atari Implementation |
|--------|-------------------|---------------------|
| Code complexity | More modular, separate components | More integrated, specialized components |
| Flexibility | Multiple model types, environments | Focused on Atari, specialized for pixels |
| Evaluation depth | Multiple metrics, statistics | Simple average return |
| Interface | Standard Gym environment API | Custom Atari environment wrapper |
| Hardware requirements | Lower (vector states) | Higher (pixel-based states) |

Sources: [gym/experiment.py:1-308](), [atari/run_dt_atari.py:1-90](), [atari/mingpt/trainer_atari.py:1-320]()

## Summary

The Decision Transformer implements two distinct evaluation approaches for Gym and Atari environments, each tailored to the specific characteristics of those environments. The Gym implementation provides more comprehensive evaluation metrics and supports continuous state/action spaces, while the Atari implementation specializes in processing visual inputs and discrete actions. Both implementations demonstrate the flexibility of the Decision Transformer framework in handling different types of reinforcement learning tasks through a sequence modeling approach.