<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a3c · page 3 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [test.py](test.py)
- [train.py](train.py)

</details>



This document provides an overview of the three main functional components that implement the A3C (Asynchronous Advantage Actor-Critic) algorithm in this codebase. These components work together to provide distributed reinforcement learning across multiple parallel processes.

For information about the overall system architecture and process management, see [System Architecture](#2). For details about supporting systems like environment processing and shared optimizers, see [Supporting Systems](#4).

## Component Overview

The A3C implementation consists of three core functional components that handle the primary algorithmic responsibilities:

| Component | File | Primary Responsibility | Key Features |
|-----------|------|----------------------|--------------|
| Training System | `train.py` | Execute A3C training algorithm | GAE computation, gradient sharing, experience collection |
| ActorCritic Model | `model.py` | Neural network architecture | CNN feature extraction, LSTM memory, actor/critic heads |
| Evaluation System | `test.py` | Continuous performance monitoring | Episode evaluation, anti-sticking mechanisms, FPS tracking |

## Core Component Architecture

```mermaid
graph TB
    subgraph "Core Components"
        TRAIN["train()"]
        MODEL["ActorCritic"]
        TEST["test()"]
    end
    
    subgraph "Training System - train.py"
        COLLECT["Experience Collection"]
        GAE["GAE Computation"]
        GRADSHARE["ensure_shared_grads()"]
        OPTIM["Optimizer Step"]
    end
    
    subgraph "ActorCritic Model - model.py"
        CONV["Convolutional Layers"]
        LSTM["LSTMCell"]
        ACTOR["Actor Head"]
        CRITIC["Critic Head"]
    end
    
    subgraph "Evaluation System - test.py"
        SYNC["Model Synchronization"]
        EPISODE["Episode Execution"]
        METRICS["Performance Tracking"]
        ANTISTICK["Anti-Sticking Logic"]
    end
    
    TRAIN --> MODEL
    TEST --> MODEL
    
    TRAIN --> COLLECT
    TRAIN --> GAE
    TRAIN --> GRADSHARE
    TRAIN --> OPTIM
    
    MODEL --> CONV
    MODEL --> LSTM
    MODEL --> ACTOR
    MODEL --> CRITIC
    
    TEST --> SYNC
    TEST --> EPISODE
    TEST --> METRICS
    TEST --> ANTISTICK
    
    COLLECT --> GAE
    GAE --> GRADSHARE
    GRADSHARE --> OPTIM
    
    CONV --> LSTM
    LSTM --> ACTOR
    LSTM --> CRITIC
    
    SYNC --> EPISODE
    EPISODE --> METRICS
    EPISODE --> ANTISTICK
```

**Sources:** [train.py:1-110](), [model.py:1-70](), [test.py:1-69]()

## Training System

The `train()` function in `train.py` implements the core A3C training algorithm. It operates as an asynchronous worker that collects experience trajectories and computes gradients for the shared model.

### Key Responsibilities

**Experience Collection**: The training system collects trajectories of `args.num_steps` transitions, storing values, log probabilities, rewards, and entropy terms [train.py:45-80]().

**Generalized Advantage Estimation (GAE)**: Implements GAE with lambda parameter for bias-variance tradeoff in advantage computation [train.py:89-101]():
- Computes temporal difference errors: `delta_t = rewards[i] + args.gamma * values[i + 1] - values[i]`
- Updates GAE estimates: `gae = gae * args.gamma * args.gae_lambda + delta_t`

**Gradient Sharing**: The `ensure_shared_grads()` function copies local gradients to the shared model parameters [train.py:9-14](), enabling asynchronous parameter updates across processes.

**Loss Computation**: Combines policy loss and value loss with entropy regularization:
- Policy loss: `-log_probs[i] * gae.detach() - args.entropy_coef * entropies[i]`
- Value loss: `0.5 * advantage.pow(2)`

## ActorCritic Model

The `ActorCritic` class in `model.py` defines the neural network architecture that serves as both the policy (actor) and value function (critic) approximator.

### Architecture Components

**Convolutional Feature Extractor**: Four convolutional layers with ELU activation extract spatial features from Atari frames [model.py:34-37]():
- Layer progression: `num_inputs → 32 → 32 → 32 → 32`
- Kernel size: 3x3, stride: 2, padding: 1
- Output shape: `32 * 3 * 3 = 288` features

**LSTM Memory**: An `LSTMCell` with 256 hidden units maintains temporal context across game frames [model.py:39](), enabling the agent to remember past observations.

**Dual Output Heads**: Separate linear layers produce actor and critic outputs [model.py:42-43]():
- `critic_linear`: Maps 256 LSTM features to single value estimate  
- `actor_linear`: Maps 256 LSTM features to action logits (`action_space.n` outputs)

### Forward Pass

The `forward()` method processes input through the complete pipeline [model.py:58-69]():
1. Convolutional feature extraction with ELU activations
2. Flatten to vector: `x.view(-1, 32 * 3 * 3)`  
3. LSTM processing: `hx, cx = self.lstm(x, (hx, cx))`
4. Dual head outputs: `(critic_value, actor_logits, (hx, cx))`

## Evaluation System

The `test()` function in `test.py` provides continuous evaluation of the shared model's performance during training, running episodes with the current best parameters.

### Evaluation Features

**Model Synchronization**: Periodically syncs with the shared model to evaluate current performance [test.py:34-35]():
```python
if done:
    model.load_state_dict(shared_model.state_dict())
```

**Greedy Action Selection**: Uses deterministic policy for evaluation by selecting the action with maximum probability [test.py:44-45]():
```python
prob = F.softmax(logit, dim=-1)
action = prob.max(1, keepdim=True)[1].numpy()
```

**Anti-Sticking Mechanism**: Detects when the agent gets stuck performing the same action repeatedly [test.py:28-29, 51-54]():
- Maintains action history: `actions = deque(maxlen=100)`
- Forces episode termination if all recent actions are identical: `actions.count(actions[0]) == actions.maxlen`

**Performance Monitoring**: Tracks and reports key metrics [test.py:57-61]():
- Episode rewards and lengths
- Frames per second (FPS): `counter.value / (time.time() - start_time)`
- Training steps completed: `counter.value`

## Component Data Flow

```mermaid
graph LR
    subgraph "Training Flow"
        ENV["Environment State"]
        AC_TRAIN["ActorCritic.forward()"]
        EXP["Experience Buffer"]
        GAE_COMP["GAE Computation"]
        LOSS["Loss Calculation"]
        GRAD["Gradient Computation"]
        SHARE["ensure_shared_grads()"]
    end
    
    subgraph "Evaluation Flow"
        AC_EVAL["ActorCritic.forward()"]
        ACTION["Greedy Action"]
        REWARD["Episode Reward"]
        METRICS["Performance Metrics"]
    end
    
    subgraph "Model Components"
        CONV_LAYERS["conv1-4 + ELU"]
        LSTM_CELL["LSTMCell(288, 256)"]
        ACTOR_HEAD["actor_linear(256, n_actions)"]
        CRITIC_HEAD["critic_linear(256, 1)"]
    end
    
    ENV --> AC_TRAIN
    AC_TRAIN --> EXP
    EXP --> GAE_COMP
    GAE_COMP --> LOSS
    LOSS --> GRAD
    GRAD --> SHARE
    
    AC_EVAL --> ACTION
    ACTION --> REWARD
    REWARD --> METRICS
    
    AC_TRAIN --> CONV_LAYERS
    AC_EVAL --> CONV_LAYERS
    CONV_LAYERS --> LSTM_CELL
    LSTM_CELL --> ACTOR_HEAD
    LSTM_CELL --> CRITIC_HEAD
```

**Sources:** [train.py:17-110](), [model.py:31-69](), [test.py:11-69]()

This data flow illustrates how the three core components interact: the training system collects experience using the ActorCritic model, computes gradients via GAE, and shares them with the global model, while the evaluation system provides continuous performance feedback using the same model architecture with greedy action selection.

---

