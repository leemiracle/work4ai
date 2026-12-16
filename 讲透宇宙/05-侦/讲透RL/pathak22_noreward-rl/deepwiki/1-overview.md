<!-- source: DeepWiki mcp.deepwiki.com · repo pathak22/noreward-rl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the curiosity-driven reinforcement learning system implemented in this repository. The system demonstrates how to train agents using intrinsic curiosity-based motivation when external rewards are sparse or completely absent, enabling "RL without rewards" through self-supervised prediction.

For installation instructions and setup procedures, see [Getting Started](#2). For detailed architecture explanations, see [Core Architecture](#3). For environment-specific configurations, see [Environment System](#4).

## Purpose and Scope

This system implements the Intrinsic Curiosity Module (ICM) approach from the ICML 2017 paper "Curiosity-driven Exploration by Self-supervised Prediction". The implementation combines ICM with A3C (Asynchronous Advantage Actor-Critic) to enable effective exploration in environments with sparse rewards by generating intrinsic rewards based on prediction errors.

The system supports training and inference across multiple challenging environments including ViZDoom 3D navigation tasks and Super Mario Bros platformer levels, demonstrating the generality of curiosity-driven exploration.

## Core Problem and Solution

### Problem: Sparse Reward Exploration
Traditional reinforcement learning agents struggle in environments where rewards are sparse or absent. Without frequent reward signals, agents fail to learn effective exploration strategies and may get stuck in local optima or random behavior.

### Solution: Intrinsic Curiosity Module
The ICM generates intrinsic rewards based on prediction errors from forward and inverse models. When an agent encounters novel states that are difficult to predict, it receives higher intrinsic rewards, encouraging exploration of unfamiliar areas.

```mermaid
graph TB
    subgraph "Traditional RL"
        TradEnv["Environment"] --> TradReward["Sparse/No Rewards"]
        TradReward --> TradAgent["Agent"]
        TradAgent --> TradPolicy["Poor Exploration"]
    end
    
    subgraph "Curiosity-Driven RL"
        CurEnv["Environment"] --> CurICM["ICM Module"]
        CurICM --> CurIntrinsic["Intrinsic Rewards"]
        CurEnv --> CurExtrinsic["Extrinsic Rewards"]
        CurIntrinsic --> CurCombined["Combined Rewards"]
        CurExtrinsic --> CurCombined
        CurCombined --> CurAgent["Agent"]
        CurAgent --> CurPolicy["Enhanced Exploration"]
    end
    
    style TradPolicy fill:#ffebee
    style CurPolicy fill:#e8f5e8
```

**Sources:** README.md:9-17

## System Architecture

The system consists of several interconnected components that work together to enable curiosity-driven learning:

```mermaid
graph TB
    subgraph "Core Components"
        ICM["`ICM
        StateActionPredictor
        StatePredictor`"]
        A3C["`A3C Agent
        RunnerThread
        ACNet`"]
        LSTM["`LSTM Policy
        LSTMPolicy class`"]
    end
    
    subgraph "Environment Layer"
        CreateEnv["`create_env()
        BufferedObsEnv
        SkipEnv`"]
        DoomEnv["`ViZDoom
        doom_env.py
        register_doom_envs()`"]
        MarioEnv["`Super Mario Bros
        MarioEnv wrapper`"]
    end
    
    subgraph "Training Infrastructure"
        TrainScript["`train.py
        --default --env-id`"]
        DemoScript["`demo.py
        --ckpt model_path`"]
        InferenceScript["`inference.py
        --record`"]
    end
    
    subgraph "Model Management"
        Models["`Pre-trained Models
        doom_ICM
        mario_ICM`"]
        Constants["`constants.py
        Hyperparameters`"]
    end
    
    ICM --> A3C
    A3C --> LSTM
    LSTM --> CreateEnv
    CreateEnv --> DoomEnv
    CreateEnv --> MarioEnv
    
    TrainScript --> ICM
    TrainScript --> Constants
    DemoScript --> Models
    InferenceScript --> Models
    
    Models --> ICM
```

**Sources:** README.md:19-77

## Intrinsic Curiosity Mechanism

The ICM generates intrinsic rewards through a self-supervised prediction approach:

```mermaid
graph LR
    subgraph "ICM Forward Model"
        State_t["`State s_t
        Encoded features`"]
        Action_t["`Action a_t
        Discrete action`"]
        Forward["`Forward Model
        Predicts φ(s_t+1)`"]
        State_t1["`Predicted s_t+1
        φ(s_t+1)`"]
    end
    
    subgraph "ICM Inverse Model"
        StateEnc_t["`φ(s_t)`"]
        StateEnc_t1["`φ(s_t+1)`"]
        Inverse["`Inverse Model
        Predicts action`"]
        PredAction["`Predicted Action
        â_t`"]
    end
    
    subgraph "Intrinsic Reward"
        PredError["`Prediction Error
        ||φ(s_t+1) - φ̂(s_t+1)||²`"]
        IntrinsicR["`Intrinsic Reward
        η * prediction_error`"]
    end
    
    State_t --> Forward
    Action_t --> Forward
    Forward --> State_t1
    
    StateEnc_t --> Inverse
    StateEnc_t1 --> Inverse
    Inverse --> PredAction
    
    State_t1 --> PredError
    PredError --> IntrinsicR
```

**Sources:** README.md:9-17

## Supported Environments

The system supports multiple challenging environments that benefit from curiosity-driven exploration:

| Environment | Description | Reward Structure | Training Command |
|-------------|-------------|------------------|------------------|
| `doom` | ViZDoom 3D navigation | Standard rewards | `python train.py --default --env-id doom` |
| `doomSparse` | ViZDoom with sparse rewards | Reduced reward frequency | `python train.py --default --env-id doomSparse` |
| `doomVerySparse` | ViZDoom with very sparse rewards | Minimal reward signals | `python train.py --default --env-id doomVerySparse` |
| `mario` | Super Mario Bros 1-1 | No rewards (pure curiosity) | `python train.py --default --env-id mario --noReward` |

**Sources:** README.md:55-61

## Key Capabilities

### Training Mode
The system supports training new agents from scratch using the `train.py` script with various environment configurations and hyperparameter settings defined in `constants.py`.

### Demonstration Mode  
Pre-trained models can be loaded and demonstrated using `demo.py`, which showcases the learned exploration behaviors without additional training.

### Inference Mode
The `inference.py` script enables model evaluation and can generate recordings of agent behavior for analysis and visualization.

```mermaid
graph LR
    subgraph "Execution Modes"
        Training["`train.py
        Train new models`"]
        Demo["`demo.py
        Load & demonstrate`"]
        Inference["`inference.py
        Evaluate & record`"]
    end
    
    subgraph "Model Artifacts"
        DoomModel["`doom_ICM
        ViZDoom checkpoint`"]
        MarioModel["`mario_ICM
        Mario checkpoint`"]
    end
    
    subgraph "Outputs"
        Checkpoints["`TensorFlow Checkpoints
        Model state`"]
        Recordings["`GIF/Video Recordings
        Agent behavior`"]
        Logs["`Training Logs
        Performance metrics`"]
    end
    
    Training --> Checkpoints
    Demo --> DoomModel
    Demo --> MarioModel
    Inference --> Recordings
    Inference --> Logs
```

**Sources:** README.md:45-66

## Technical Foundation

The implementation builds upon several key technologies:

- **TensorFlow**: Deep learning framework for neural network implementation
- **OpenAI Gym**: Standardized environment interface for reinforcement learning
- **OpenAI Universe**: VNC-based environment execution for complex games
- **ViZDoom**: 3D Doom environment engine for navigation tasks
- **FCEUX**: Nintendo emulator for Super Mario Bros environment

The codebase extends the open-source `universe-starter-agent` A3C implementation with the novel ICM components, providing a robust foundation for curiosity-driven learning research.

**Sources:** README.md:20-34, README.md:76-77

---

