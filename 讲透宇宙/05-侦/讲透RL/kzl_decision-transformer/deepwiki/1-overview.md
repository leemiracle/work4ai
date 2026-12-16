<!-- source: DeepWiki mcp.deepwiki.com · repo kzl/decision-transformer · page 1 Overview · fetched 2026-11-13 -->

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

