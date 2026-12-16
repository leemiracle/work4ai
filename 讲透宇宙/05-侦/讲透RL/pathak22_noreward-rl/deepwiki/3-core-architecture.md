<!-- source: DeepWiki mcp.deepwiki.com · repo pathak22/noreward-rl · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/a3c.py](src/a3c.py)
- [src/constants.py](src/constants.py)
- [src/model.py](src/model.py)

</details>



This document describes the core architectural components of the curiosity-driven reinforcement learning system, focusing on the A3C agent implementation, Intrinsic Curiosity Module (ICM), and neural network architectures. For environment-specific details, see [Environment System](#4). For training procedures, see [Training & Usage](#5).

## System Overview

The core architecture consists of three primary components: the A3C agent, the Intrinsic Curiosity Module, and the LSTM-based policy network. These components work together to enable curiosity-driven exploration in reinforcement learning environments.

### Core Architecture Components

```mermaid
graph TD
    subgraph A3C["A3C Agent (a3c.py)"]
        A3C_CLASS["A3C"]
        RUNNER_THREAD["RunnerThread"]
        ENV_RUNNER["env_runner()"]
        PROCESS_ROLLOUT["process_rollout()"]
    end
    
    subgraph ICM["Intrinsic Curiosity Module"]
        STATE_ACTION_PRED["StateActionPredictor"]
        STATE_PRED["StatePredictor"]
        FORWARD_MODEL["Forward Model"]
        INVERSE_MODEL["Inverse Model"]
    end
    
    subgraph POLICY["Policy Network (model.py)"]
        LSTM_POLICY["LSTMPolicy"]
        CNN_HEADS["CNN Heads"]
        VALUE_FUNCTION["Value Function"]
        ACTION_LOGITS["Action Logits"]
    end
    
    subgraph EXECUTION["Execution Flow"]
        ROLLOUT["PartialRollout"]
        BATCH["Batch"]
        TRAIN_OP["train_op"]
    end
    
    A3C_CLASS --> RUNNER_THREAD
    RUNNER_THREAD --> ENV_RUNNER
    ENV_RUNNER --> ROLLOUT
    ROLLOUT --> PROCESS_ROLLOUT
    PROCESS_ROLLOUT --> BATCH
    
    A3C_CLASS --> LSTM_POLICY
    A3C_CLASS --> STATE_ACTION_PRED
    A3C_CLASS --> STATE_PRED
    
    STATE_ACTION_PRED --> FORWARD_MODEL
    STATE_ACTION_PRED --> INVERSE_MODEL
    
    LSTM_POLICY --> CNN_HEADS
    LSTM_POLICY --> VALUE_FUNCTION
    LSTM_POLICY --> ACTION_LOGITS
    
    BATCH --> TRAIN_OP
    FORWARD_MODEL --> TRAIN_OP
    INVERSE_MODEL --> TRAIN_OP
```

Sources: [src/a3c.py:1-447](), [src/model.py:1-385]()

## A3C Agent Implementation

The `A3C` class in `a3c.py` implements the Asynchronous Advantage Actor-Critic algorithm with integrated curiosity-driven exploration.

### A3C Class Structure

```mermaid
graph TD
    subgraph A3C_INIT["A3C.__init__()"]
        GLOBAL_NETWORK["global network (LSTMPolicy)"]
        LOCAL_NETWORK["local network (pi)"]
        PREDICTOR_NETWORKS["predictor networks"]
        LOSS_COMPUTATION["loss computation"]
    end
    
    subgraph TRAINING_LOOP["Training Loop"]
        SYNC["sync weights"]
        PULL_BATCH["pull_batch_from_queue()"]
        PROCESS_BATCH["process()"]
        UPDATE_PARAMS["parameter updates"]
    end
    
    subgraph RUNNER["RunnerThread"]
        ENV_INTERACTION["environment interaction"]
        ROLLOUT_COLLECTION["rollout collection"]
        QUEUE_MANAGEMENT["queue management"]
    end
    
    A3C_INIT --> TRAINING_LOOP
    A3C_INIT --> RUNNER
    RUNNER --> TRAINING_LOOP
    
    GLOBAL_NETWORK --> SYNC
    LOCAL_NETWORK --> LOSS_COMPUTATION
    PREDICTOR_NETWORKS --> LOSS_COMPUTATION
    
    PULL_BATCH --> PROCESS_BATCH
    PROCESS_BATCH --> UPDATE_PARAMS
    UPDATE_PARAMS --> SYNC
```

Sources: [src/a3c.py:241-379]()

The A3C implementation includes several key methods:

| Method | Purpose | Location |
|--------|---------|----------|
| `__init__` | Initialize networks, loss functions, and training operations | [src/a3c.py:242-379]() |
| `start` | Launch the runner thread | [src/a3c.py:380-382]() |
| `pull_batch_from_queue` | Retrieve training batches from the runner | [src/a3c.py:384-406]() |
| `process` | Execute training step with rollout data | [src/a3c.py:408-446]() |

### Rollout Processing

The `process_rollout` function implements Generalized Advantage Estimation (GAE) for computing advantages and returns:

```mermaid
graph LR
    ROLLOUT["PartialRollout"] --> STATES["batch_si"]
    ROLLOUT --> ACTIONS["batch_a"]
    ROLLOUT --> REWARDS["rewards"]
    ROLLOUT --> VALUES["values"]
    
    REWARDS --> DISCOUNT["discount()"]
    VALUES --> GAE["GAE computation"]
    
    DISCOUNT --> RETURNS["batch_r"]
    GAE --> ADVANTAGES["batch_adv"]
    
    RETURNS --> BATCH["Batch"]
    ADVANTAGES --> BATCH
    STATES --> BATCH
    ACTIONS --> BATCH
```

Sources: [src/a3c.py:23-58]()

## Intrinsic Curiosity Module

The ICM consists of two main predictor classes that generate intrinsic rewards based on prediction errors.

### StateActionPredictor Architecture

```mermaid
graph TD
    subgraph INPUTS["Inputs"]
        S1["s1 (current state)"]
        S2["s2 (next state)"]
        ASAMPLE["asample (action)"]
    end
    
    subgraph FEATURE_ENCODING["Feature Encoding"]
        PHI1["phi1 = cnn_head(s1)"]
        PHI2["phi2 = cnn_head(s2)"]
    end
    
    subgraph INVERSE_MODEL["Inverse Model g()"]
        CONCAT_STATES["concat([phi1, phi2])"]
        G_NETWORK["g_network"]
        INV_LOSS["invloss"]
    end
    
    subgraph FORWARD_MODEL["Forward Model f()"]
        CONCAT_ACTION["concat([phi1, asample])"]
        F_NETWORK["f_network"]
        FORWARD_LOSS["forwardloss"]
    end
    
    S1 --> PHI1
    S2 --> PHI2
    
    PHI1 --> CONCAT_STATES
    PHI2 --> CONCAT_STATES
    PHI1 --> CONCAT_ACTION
    ASAMPLE --> CONCAT_ACTION
    
    CONCAT_STATES --> G_NETWORK
    CONCAT_ACTION --> F_NETWORK
    
    G_NETWORK --> INV_LOSS
    F_NETWORK --> FORWARD_LOSS
    
    FORWARD_LOSS --> BONUS["pred_bonus()"]
```

Sources: [src/model.py:236-313]()

The `StateActionPredictor` implements the ICM with both forward and inverse models:
- **Inverse Model**: Predicts action given current and next state features
- **Forward Model**: Predicts next state features given current state and action
- **Intrinsic Reward**: Generated from forward model prediction error

### StatePredictor Alternative

The `StatePredictor` class provides an alternative approach focusing solely on state prediction:

```mermaid
graph TD
    FORWARD_MODEL_ALT["f(phi1, asample) -> reconstructed_s2"]
    PIXEL_LOSS["pixel-level reconstruction loss"]
    STATE_BONUS["state prediction bonus"]
    
    FORWARD_MODEL_ALT --> PIXEL_LOSS
    PIXEL_LOSS --> STATE_BONUS
```

Sources: [src/model.py:315-384]()

## Neural Network Architectures

### LSTM Policy Network

The `LSTMPolicy` class implements the core policy and value networks with LSTM memory:

```mermaid
graph TD
    subgraph POLICY_NETWORK["LSTMPolicy"]
        INPUT_X["x (observations)"]
        CNN_HEAD["CNN Head"]
        LSTM_LAYER["LSTM Layer"]
        VALUE_HEAD["Value Head"]
        POLICY_HEAD["Policy Head"]
    end
    
    subgraph CNN_HEADS["Available CNN Heads"]
        UNIVERSE["universeHead()"]
        NIPS["nipsHead()"]
        NATURE["natureHead()"]
        DOOM["doomHead()"]
    end
    
    subgraph LSTM_STATE["LSTM State Management"]
        STATE_INIT["state_init"]
        STATE_IN["state_in"]
        STATE_OUT["state_out"]
    end
    
    INPUT_X --> CNN_HEAD
    CNN_HEAD --> LSTM_LAYER
    LSTM_LAYER --> VALUE_HEAD
    LSTM_LAYER --> POLICY_HEAD
    
    CNN_HEAD -.-> UNIVERSE
    CNN_HEAD -.-> NIPS
    CNN_HEAD -.-> NATURE
    CNN_HEAD -.-> DOOM
    
    LSTM_LAYER --> STATE_OUT
    STATE_IN --> LSTM_LAYER
```

Sources: [src/model.py:167-234]()

### CNN Head Architectures

The system supports multiple CNN architectures for different environments:

| Head Type | Input Shape | Architecture | Output Features | Use Case |
|-----------|-------------|--------------|-----------------|----------|
| `universeHead` | `[None, 42, 42, 1]` | 4x Conv3x3 + ELU | 288 | OpenAI Universe |
| `nipsHead` | `[None, 84, 84, 4]` | Conv8x8, Conv4x4 + ReLU | 256 | NIPS 2013 DQN |
| `natureHead` | `[None, 84, 84, 4]` | 3x Conv + ReLU | 512 | Nature 2015 DQN |
| `doomHead` | `[None, 120, 160, 1]` | 4x Conv + ELU | 256 | ViZDoom |

Sources: [src/model.py:114-164]()

## Training Pipeline Integration

### Loss Function Composition

The total loss combines multiple components based on the configuration:

```mermaid
graph TD
    subgraph A3C_LOSSES["A3C Losses"]
        PI_LOSS["pi_loss (policy gradient)"]
        VF_LOSS["vf_loss (value function)"]
        ENTROPY_LOSS["entropy regularization"]
    end
    
    subgraph ICM_LOSSES["ICM Losses"]
        PRED_LOSS["predloss"]
        INV_LOSS_COMPONENT["invloss component"]
        FORWARD_LOSS_COMPONENT["forwardloss component"]
    end
    
    subgraph COMBINED_LOSS["Combined Loss"]
        TOTAL_LOSS["total_loss"]
        A3C_COMPONENT["A3C component"]
        ICM_COMPONENT["ICM component"]
    end
    
    PI_LOSS --> A3C_COMPONENT
    VF_LOSS --> A3C_COMPONENT
    ENTROPY_LOSS --> A3C_COMPONENT
    
    INV_LOSS_COMPONENT --> PRED_LOSS
    FORWARD_LOSS_COMPONENT --> PRED_LOSS
    PRED_LOSS --> ICM_COMPONENT
    
    A3C_COMPONENT --> TOTAL_LOSS
    ICM_COMPONENT --> TOTAL_LOSS
```

Sources: [src/a3c.py:281-308](), [src/constants.py:16-22]()

### Key Hyperparameters

The system uses several critical hyperparameters defined in `constants.py`:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `PREDICTION_BETA` | 0.01 | Weight of intrinsic reward |
| `PREDICTION_LR_SCALE` | 10.0 | Predictor learning rate scaling |
| `FORWARD_LOSS_WT` | 0.2 | Forward vs inverse loss weighting |
| `ENTROPY_BETA` | 0.01 | Entropy regularization strength |
| `ROLLOUT_MAXLEN` | 20 | Steps per rollout |

Sources: [src/constants.py:1-23]()

## Key Methods and Interfaces

### Policy Network Interface

The `LSTMPolicy` class provides several key methods for interaction:

```mermaid
graph LR
    METHODS["LSTMPolicy Methods"]
    
    ACT["act(ob, c, h)"] --> ACTION_VALUE["action, value, state"]
    ACT_INF["act_inference(ob, c, h)"] --> PROBS_ACTION["probs, action, value, state"]
    VALUE_FUNC["value(ob, c, h)"] --> VALUE_EST["value estimate"]
    GET_FEATURES["get_initial_features()"] --> INIT_STATE["initial LSTM state"]
    
    METHODS --> ACT
    METHODS --> ACT_INF
    METHODS --> VALUE_FUNC
    METHODS --> GET_FEATURES
```

Sources: [src/model.py:217-233]()

### Predictor Interface

Both predictor classes implement bonus computation:

```mermaid
graph LR
    PREDICTOR_METHODS["Predictor Methods"]
    
    PRED_BONUS["pred_bonus(s1, s2, action)"] --> INTRINSIC_REWARD["intrinsic reward"]
    PRED_ACT["pred_act(s1, s2)"] --> ACTION_PROBS["predicted action probs"]
    
    PREDICTOR_METHODS --> PRED_BONUS
    PREDICTOR_METHODS --> PRED_ACT
```

Sources: [src/model.py:290-312](), [src/model.py:372-384]()

The core architecture enables curiosity-driven exploration by combining traditional A3C with intrinsic motivation signals generated by the ICM's prediction errors, allowing agents to learn effective exploration strategies even in environments with sparse or no external rewards.

---

