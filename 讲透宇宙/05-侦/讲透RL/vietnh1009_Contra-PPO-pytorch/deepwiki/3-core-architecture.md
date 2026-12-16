<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Contra-PPO-pytorch · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env.py](src/env.py)
- [src/model.py](src/model.py)
- [train.py](train.py)

</details>



This document provides a comprehensive overview of the core architectural components that make up the Contra-PPO-pytorch reinforcement learning system. It covers the three primary subsystems: the PPO neural network model, the environment management layer, and the training pipeline orchestration.

For detailed implementation guides on using these components, see [Training an Agent](#4.1) and [Testing a Trained Model](#4.2). For environment setup requirements, see [Environment Setup](#2.1).

## System Overview

The core architecture consists of three tightly integrated subsystems that work together to implement the Proximal Policy Optimization algorithm for training agents to play Contra NES.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Training Process"
        TRAIN["train.py"]
        TRAIN_FUNC["train()"]
        GET_ARGS["get_args()"]
    end
    
    subgraph "Neural Network Layer"
        PPO_MODEL["PPO"]
        CONV_LAYERS["conv1, conv2, conv3"]
        ACTOR_HEAD["actor_linear"]
        CRITIC_HEAD["critic_linear"]
        FORWARD["forward()"]
    end
    
    subgraph "Environment Management"
        MULTI_ENV["MultipleEnvironments"]
        CUSTOM_REWARD["CustomReward"]
        CUSTOM_SKIP["CustomSkipFrame"]
        MONITOR["Monitor"]
        CREATE_ENV["create_train_env()"]
    end
    
    subgraph "Data Processing"
        PROCESS_FRAME["process_frame()"]
        ACTION_MAP["ACTION_MAPPING"]
        RETRO_ENV["retro.make()"]
    end
    
    TRAIN --> TRAIN_FUNC
    TRAIN_FUNC --> PPO_MODEL
    TRAIN_FUNC --> MULTI_ENV
    
    PPO_MODEL --> CONV_LAYERS
    PPO_MODEL --> ACTOR_HEAD
    PPO_MODEL --> CRITIC_HEAD
    PPO_MODEL --> FORWARD
    
    MULTI_ENV --> CREATE_ENV
    CREATE_ENV --> CUSTOM_REWARD
    CREATE_ENV --> CUSTOM_SKIP
    CREATE_ENV --> MONITOR
    
    CUSTOM_REWARD --> PROCESS_FRAME
    CUSTOM_SKIP --> ACTION_MAP
    CREATE_ENV --> RETRO_ENV
```

Sources: [train.py:44-148](), [src/model.py:9-41](), [src/env.py:131-154]()

## PPO Neural Network Architecture

The `PPO` class implements the core neural network using an actor-critic architecture with convolutional feature extraction designed for processing game frames.

### Network Structure

```mermaid
graph TD
    subgraph "Input Layer"
        INPUT["Input Tensor"]
        SHAPE["Shape: (batch, 4, 84, 84)"]
    end
    
    subgraph "Feature Extraction"
        CONV1["conv1: Conv2d(4, 32, 8x8, stride=4)"]
        CONV2["conv2: Conv2d(32, 64, 4x4, stride=2)"]
        CONV3["conv3: Conv2d(64, 64, 3x3, stride=1)"]
        RELU_OPS["F.relu() activations"]
        FLATTEN["x.view(x.size(0), -1)"]
    end
    
    subgraph "Output Heads"
        ACTOR["actor_linear: Linear(3136, 512) -> Linear(512, num_actions)"]
        CRITIC["critic_linear: Linear(3136, 512) -> Linear(512, 1)"]
        POLICY_OUT["Policy Logits"]
        VALUE_OUT["Value Estimate"]
    end
    
    INPUT --> SHAPE
    SHAPE --> CONV1
    CONV1 --> RELU_OPS
    RELU_OPS --> CONV2
    CONV2 --> RELU_OPS
    RELU_OPS --> CONV3
    CONV3 --> RELU_OPS
    RELU_OPS --> FLATTEN
    FLATTEN --> ACTOR
    FLATTEN --> CRITIC
    ACTOR --> POLICY_OUT
    CRITIC --> VALUE_OUT
```

The network processes 4-frame stacked grayscale images (84x84 pixels) through three convolutional layers, producing both policy distributions and value estimates.

| Component | Input Shape | Output Shape | Purpose |
|-----------|-------------|--------------|---------|
| `conv1` | (batch, 4, 84, 84) | (batch, 32, 20, 20) | Initial feature extraction |
| `conv2` | (batch, 32, 20, 20) | (batch, 64, 9, 9) | Spatial downsampling |
| `conv3` | (batch, 64, 9, 9) | (batch, 64, 7, 7) | Fine-grained features |
| `actor_linear` | (batch, 3136) | (batch, num_actions) | Policy distribution |
| `critic_linear` | (batch, 3136) | (batch, 1) | State value estimation |

Sources: [src/model.py:9-41](), [src/model.py:35-40]()

## Environment Management System

The environment management layer handles game interaction, reward shaping, and frame processing through a series of wrapper classes that transform raw game states into neural network inputs.

### Environment Wrapper Chain

```mermaid
graph LR
    subgraph "Game Interface"
        RETRO["retro.make('Contra-Nes')"]
        RAW_STATE["Raw Game State"]
    end
    
    subgraph "Wrapper Layer"
        CUSTOM_REWARD["CustomReward wrapper"]
        CUSTOM_SKIP["CustomSkipFrame wrapper"]
        MONITOR_WRAP["Monitor integration"]
    end
    
    subgraph "Processing Functions"
        PROCESS_FRAME_FUNC["process_frame()"]
        ACTION_MAPPING_FUNC["ACTION_MAPPING lookup"]
        RECORD_FUNC["monitor.record()"]
    end
    
    subgraph "Output"
        PROCESSED_STATE["Processed State"]
        SHAPED_REWARD["Shaped Reward"]
        STACKED_FRAMES["4-Frame Stack"]
    end
    
    RETRO --> RAW_STATE
    RAW_STATE --> CUSTOM_REWARD
    CUSTOM_REWARD --> PROCESS_FRAME_FUNC
    CUSTOM_REWARD --> SHAPED_REWARD
    CUSTOM_REWARD --> MONITOR_WRAP
    MONITOR_WRAP --> RECORD_FUNC
    CUSTOM_REWARD --> CUSTOM_SKIP
    CUSTOM_SKIP --> ACTION_MAPPING_FUNC
    CUSTOM_SKIP --> STACKED_FRAMES
    PROCESS_FRAME_FUNC --> PROCESSED_STATE
```

### Reward Shaping Logic

The `CustomReward` wrapper implements domain-specific reward shaping based on game state information:

| Reward Component | Calculation | Range | Purpose |
|------------------|-------------|-------|---------|
| Progress Reward | `min(max((info["xscroll"] - self.curr_pos - 0.01), -3), 3)` | [-3, 3] | Encourage forward movement |
| Score Reward | `min(max((info["score"] - self.curr_score), 0), 2)` | [0, 2] | Reward score increases |
| Death Penalty | `-15` when `info["lives"] < self.curr_lives` | -15 | Penalize losing lives |
| Completion Bonus | `+50` if level completed | +50 | Reward level completion |
| Game Over Penalty | `-35` if all lives lost | -35 | Penalize game over |

All rewards are normalized by dividing by 10 before returning.

Sources: [src/env.py:49-88](), [src/env.py:69-81]()

### Frame Processing Pipeline

The `CustomSkipFrame` wrapper implements frame stacking and action repetition:

```mermaid
graph TD
    subgraph "Action Processing"
        DISCRETE_ACTION["Discrete Action (0-7)"]
        ACTION_LOOKUP["ACTION_MAPPING lookup"]
        RETRO_ACTION["12-element retro action"]
    end
    
    subgraph "Frame Skipping"
        SKIP_LOOP["4-frame skip loop"]
        COLLECT_FRAMES["Collect last 2 frames"]
        MAX_POOLING["np.max() over frames"]
    end
    
    subgraph "Frame Stacking"
        STATES_BUFFER["self.states array"]
        SHIFT_FRAMES["states[:-1] = states[1:]"]
        ADD_NEW["states[-1] = max_state"]
        OUTPUT_STACK["4-frame stack output"]
    end
    
    DISCRETE_ACTION --> ACTION_LOOKUP
    ACTION_LOOKUP --> RETRO_ACTION
    RETRO_ACTION --> SKIP_LOOP
    SKIP_LOOP --> COLLECT_FRAMES
    COLLECT_FRAMES --> MAX_POOLING
    MAX_POOLING --> STATES_BUFFER
    STATES_BUFFER --> SHIFT_FRAMES
    SHIFT_FRAMES --> ADD_NEW
    ADD_NEW --> OUTPUT_STACK
```

Sources: [src/env.py:90-117](), [src/env.py:97-111]()

## Multi-Environment Parallel Processing

The `MultipleEnvironments` class orchestrates parallel game environments using multiprocessing for efficient experience collection.

### Process Communication Architecture

```mermaid
graph TB
    subgraph "Main Training Process"
        TRAIN_LOOP["Training Loop"]
        AGENT_CONNS["agent_conns[0..N-1]"]
        SEND_ACTIONS["Send actions to workers"]
        COLLECT_RESULTS["Collect experiences"]
    end
    
    subgraph "Worker Process 0"
        ENV_CONN_0["env_conns[0]"]
        GAME_ENV_0["create_train_env()"]
        WORKER_LOOP_0["Worker message loop"]
    end
    
    subgraph "Worker Process 1"
        ENV_CONN_1["env_conns[1]"]
        GAME_ENV_1["create_train_env()"]
        WORKER_LOOP_1["Worker message loop"]
    end
    
    subgraph "Worker Process N"
        ENV_CONN_N["env_conns[N]"]
        GAME_ENV_N["create_train_env()"]
        WORKER_LOOP_N["Worker message loop"]
    end
    
    TRAIN_LOOP --> AGENT_CONNS
    AGENT_CONNS --> SEND_ACTIONS
    SEND_ACTIONS -.-> ENV_CONN_0
    SEND_ACTIONS -.-> ENV_CONN_1
    SEND_ACTIONS -.-> ENV_CONN_N
    
    ENV_CONN_0 --> WORKER_LOOP_0
    ENV_CONN_1 --> WORKER_LOOP_1
    ENV_CONN_N --> WORKER_LOOP_N
    
    WORKER_LOOP_0 --> GAME_ENV_0
    WORKER_LOOP_1 --> GAME_ENV_1
    WORKER_LOOP_N --> GAME_ENV_N
    
    GAME_ENV_0 -.-> COLLECT_RESULTS
    GAME_ENV_1 -.-> COLLECT_RESULTS
    GAME_ENV_N -.-> COLLECT_RESULTS
```

Each worker process runs independently and communicates through message passing:
- `"step"` messages trigger environment steps with provided actions
- `"reset"` messages reset the environment state
- Results are sent back through the same pipe connection

Sources: [src/env.py:131-154](), [src/env.py:143-153]()

## Training Pipeline Integration

The training system orchestrates all components through the main training loop, implementing PPO's experience collection and model update phases.

### Experience Collection Flow

```mermaid
graph TD
    subgraph "PPO Training Loop"
        COLLECT_PHASE["Experience Collection Phase"]
        NUM_LOCAL_STEPS["num_local_steps iterations"]
        FORWARD_PASS["model(curr_states)"]
        POLICY_SAMPLING["Categorical(policy).sample()"]
        ENV_STEP["Parallel environment steps"]
        STORE_EXPERIENCE["Store states, actions, rewards"]
    end
    
    subgraph "Advantage Estimation"
        GAE_CALC["GAE calculation"]
        RETURNS_CALC["Returns calculation"]
        ADVANTAGES["advantages = R - values"]
    end
    
    subgraph "Model Update"
        EPOCHS_LOOP["num_epochs iterations"]
        BATCH_SAMPLING["Random batch sampling"]
        POLICY_RATIO["ratio = exp(new_log_prob - old_log_prob)"]
        CLIPPED_LOSS["Clipped surrogate loss"]
        CRITIC_LOSS["Smooth L1 loss"]
        ENTROPY_LOSS["Entropy regularization"]
        TOTAL_LOSS["Combined loss"]
        BACKPROP["Backward pass + optimizer step"]
    end
    
    COLLECT_PHASE --> NUM_LOCAL_STEPS
    NUM_LOCAL_STEPS --> FORWARD_PASS
    FORWARD_PASS --> POLICY_SAMPLING
    POLICY_SAMPLING --> ENV_STEP
    ENV_STEP --> STORE_EXPERIENCE
    STORE_EXPERIENCE --> GAE_CALC
    
    GAE_CALC --> RETURNS_CALC
    RETURNS_CALC --> ADVANTAGES
    ADVANTAGES --> EPOCHS_LOOP
    
    EPOCHS_LOOP --> BATCH_SAMPLING
    BATCH_SAMPLING --> POLICY_RATIO
    POLICY_RATIO --> CLIPPED_LOSS
    CLIPPED_LOSS --> CRITIC_LOSS
    CRITIC_LOSS --> ENTROPY_LOSS
    ENTROPY_LOSS --> TOTAL_LOSS
    TOTAL_LOSS --> BACKPROP
    BACKPROP --> COLLECT_PHASE
```

The training loop alternates between experience collection (using current policy) and model updates (using collected experiences), implementing the core PPO algorithm.

Sources: [train.py:81-108](), [train.py:115-122](), [train.py:125-146]()

## Key Integration Points

The system achieves cohesion through several critical integration mechanisms:

1. **Shared Memory Model**: The `PPO` model uses `model.share_memory()` to enable access from both training and evaluation processes
2. **Tensor Device Management**: Consistent CUDA/CPU tensor handling across all components
3. **Action Space Mapping**: The `ACTION_MAPPING` dictionary bridges discrete action indices to 12-element retro actions
4. **State Shape Consistency**: All components maintain the (batch, 4, 84, 84) tensor format expectation

Sources: [train.py:59](), [train.py:67-68](), [src/env.py:13-23](), [src/env.py:93]()

---

