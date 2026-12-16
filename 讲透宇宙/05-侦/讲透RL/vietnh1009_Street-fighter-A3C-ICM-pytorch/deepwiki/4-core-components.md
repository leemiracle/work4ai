<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Street-fighter-A3C-ICM-pytorch · page 4 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env.py](src/env.py)
- [src/model.py](src/model.py)
- [src/optimizer.py](src/optimizer.py)
- [src/process.py](src/process.py)

</details>



This page provides an overview of the major system components that implement the A3C-ICM reinforcement learning agent for Street Fighter. The core components include neural network models, environment interfaces, training processes, and shared memory optimization systems that work together to enable asynchronous multi-process learning.

For detailed implementation of individual components, see [Neural Network Models](#4.1), [Environment Interface](#4.2), [Training Process](#4.3), and [Shared Memory Optimization](#4.4). For usage instructions, see [Usage Guide](#5).

## Component Architecture Overview

The system consists of four primary component categories that interact through well-defined interfaces:

### Component Relationship Diagram
```mermaid
graph TB
    subgraph "Neural Network Models"
        BaseConv["BaseConv<br/>Feature Extractor"]
        ActorCritic["ActorCritic<br/>A3C Network"]
        ICM["IntrinsicCuriosityModule<br/>ICM Network"]
    end
    
    subgraph "Environment Interface"
        StreetFighterEnv["StreetFighterEnv<br/>Game Interface"]
        Monitor["Monitor<br/>Video Recording"]
        process_frame["process_frame()<br/>Frame Processing"]
        create_train_env["create_train_env()<br/>Environment Factory"]
    end
    
    subgraph "Training Process"
        local_train["local_train()<br/>A3C Worker Loop"]
        loss_computation["Loss Computation<br/>A3C + ICM"]
        gradient_update["Gradient Updates<br/>Parameter Sync"]
    end
    
    subgraph "Shared Memory System"
        GlobalAdam["GlobalAdam<br/>Shared Optimizer"]
        shared_parameters["Shared Parameters<br/>Model Weights"]
        memory_management["Memory Management<br/>Multi-process Sync"]
    end
    
    BaseConv --> ActorCritic
    BaseConv --> ICM
    create_train_env --> StreetFighterEnv
    StreetFighterEnv --> Monitor
    process_frame --> StreetFighterEnv
    
    local_train --> ActorCritic
    local_train --> ICM
    local_train --> StreetFighterEnv
    loss_computation --> local_train
    gradient_update --> local_train
    
    GlobalAdam --> shared_parameters
    shared_parameters --> memory_management
    gradient_update --> GlobalAdam
    
    ActorCritic --> shared_parameters
    ICM --> shared_parameters
```

Sources: [src/model.py:8-83](), [src/env.py:11-82](), [src/process.py:15-158](), [src/optimizer.py:9-56]()

## Neural Network Architecture

The neural network components implement the core A3C-ICM algorithms through three primary classes:

### Neural Network Component Structure
```mermaid
graph TB
    subgraph "BaseConv Feature Extractor"
        conv_input["Input: (batch, 3, 168, 168)"]
        conv_layers["5 Conv2d Layers<br/>64 filters each<br/>stride=2, padding=1"]
        conv_output["Output: (batch, 64, 6, 6)"]
    end
    
    subgraph "ActorCritic Network"
        ac_conv["BaseConv Instance"]
        lstm_cell["LSTMCell<br/>input: 64*6*6=2304<br/>hidden: 1024"]
        actor_linear["Linear Layer<br/>1024 → num_actions"]
        critic_linear["Linear Layer<br/>1024 → 1"]
    end
    
    subgraph "IntrinsicCuriosityModule"
        icm_conv["BaseConv Instance"]
        inverse_net["Inverse Network<br/>feature_size*2 → 1024 → num_actions"]
        forward_net["Forward Network<br/>feature_size+num_actions → 1024 → feature_size"]
    end
    
    conv_input --> conv_layers
    conv_layers --> conv_output
    
    ac_conv --> lstm_cell
    lstm_cell --> actor_linear
    lstm_cell --> critic_linear
    
    icm_conv --> inverse_net
    icm_conv --> forward_net
    
    conv_output -.-> ac_conv
    conv_output -.-> icm_conv
```

**Key Components:**
- `BaseConv`: Shared convolutional feature extractor with 5 layers reducing 168×168 frames to 64×6×6 features
- `ActorCritic`: A3C network with LSTM for temporal modeling, separate actor and critic heads
- `IntrinsicCuriosityModule`: ICM implementation with inverse and forward models for curiosity-driven exploration

Sources: [src/model.py:8-25](), [src/model.py:27-50](), [src/model.py:52-83]()

## Environment Interface System

The environment interface manages game interaction, frame processing, and video recording:

### Environment Interface Data Flow
```mermaid
graph LR
    subgraph "Environment Creation"
        create_train_env --> StreetFighterEnv
        create_train_env --> Monitor
    end
    
    subgraph "Game Interaction"
        step_method["step(action)"]
        reset_method["reset(round_done, stage_done, game_done)"]
        MAMEToolkit["MAMEToolkit.Environment"]
    end
    
    subgraph "Frame Processing"
        raw_frames["Raw RGB Frames<br/>384x224"]
        process_frame_func["process_frame()<br/>RGB→Gray→Resize→Normalize"]
        processed_frames["Processed Frames<br/>1x168x168"]
    end
    
    subgraph "Video Recording"
        Monitor_record["Monitor.record()"]
        ffmpeg_pipe["FFmpeg Pipeline<br/>rawvideo → mpeg4"]
        output_video["Output Video File"]
    end
    
    StreetFighterEnv --> step_method
    StreetFighterEnv --> reset_method
    step_method --> MAMEToolkit
    reset_method --> MAMEToolkit
    
    MAMEToolkit --> raw_frames
    raw_frames --> process_frame_func
    process_frame_func --> processed_frames
    
    raw_frames --> Monitor_record
    Monitor_record --> ffmpeg_pipe
    ffmpeg_pipe --> output_video
```

**Key Functions:**
- `create_train_env()`: Factory function returning environment, input dimensions (3), and action space (90)
- `StreetFighterEnv.step()`: Executes action, returns processed frames, rewards, and game state flags
- `process_frame()`: Converts RGB to grayscale, resizes to 168×168, normalizes to [0,1]
- `Monitor`: Records gameplay videos using FFmpeg pipeline

Sources: [src/env.py:34-82](), [src/env.py:25-32](), [src/env.py:11-23](), [src/env.py:73-82]()

## Training Process Components

The training process implements the A3C-ICM algorithm through the `local_train` function:

### Training Process Flow
```mermaid
graph TB
    subgraph "Initialization"
        local_train_start["local_train(index, opt, global_model, global_icm, optimizer)"]
        create_local_models["Create Local Models<br/>ActorCritic + ICM"]
        sync_weights["Sync from Global Models"]
    end
    
    subgraph "Episode Loop"
        reset_lstm["Reset LSTM States<br/>h_0, c_0 = zeros(1024)"]
        collect_experience["Collect Experience<br/>num_local_steps"]
        compute_losses["Compute Losses<br/>A3C + ICM"]
        update_global["Update Global Parameters"]
    end
    
    subgraph "Experience Collection"
        forward_pass["Forward Pass<br/>ActorCritic + ICM"]
        action_sampling["Sample Action<br/>Categorical(policy)"]
        env_step["Environment Step"]
        intrinsic_reward["Compute Intrinsic Reward<br/>η * forward_loss"]
    end
    
    subgraph "Loss Computation"
        actor_loss["Actor Loss<br/>-log_policy * GAE"]
        critic_loss["Critic Loss<br/>(R - value)² / 2"]
        entropy_loss["Entropy Loss<br/>-(policy * log_policy)"]
        curiosity_loss["Curiosity Loss<br/>(1-β)*inv_loss + β*fwd_loss"]
        total_loss["Total Loss<br/>λ*(actor + critic - σ*entropy) + curiosity"]
    end
    
    local_train_start --> create_local_models
    create_local_models --> sync_weights
    sync_weights --> reset_lstm
    reset_lstm --> collect_experience
    collect_experience --> compute_losses
    compute_losses --> update_global
    update_global --> sync_weights
    
    collect_experience --> forward_pass
    forward_pass --> action_sampling
    action_sampling --> env_step
    env_step --> intrinsic_reward
    
    compute_losses --> actor_loss
    compute_losses --> critic_loss
    compute_losses --> entropy_loss
    compute_losses --> curiosity_loss
    actor_loss --> total_loss
    critic_loss --> total_loss
    entropy_loss --> total_loss
    curiosity_loss --> total_loss
```

**Key Parameters:**
- `num_local_steps`: Number of steps per episode (default: configurable)
- `eta`: Intrinsic reward scaling factor for ICM
- `beta`: ICM loss weighting between inverse and forward models
- `lambda_`: A3C loss scaling factor
- `sigma`: Entropy loss coefficient

Sources: [src/process.py:15-158](), [src/process.py:62-107](), [src/process.py:123-134]()

## Shared Memory Optimization

The `GlobalAdam` optimizer enables parameter sharing across multiple processes:

### Shared Memory Architecture
```mermaid
graph TB
    subgraph "Global Models"
        global_model["Global ActorCritic"]
        global_icm["Global ICM"]
        shared_params["Shared Parameters<br/>share_memory_()"]
    end
    
    subgraph "GlobalAdam State"
        step_counter["step: shared zeros(1)"]
        exp_avg["exp_avg: shared zeros_like(params)"]
        exp_avg_sq["exp_avg_sq: shared zeros_like(params)"]
    end
    
    subgraph "Worker Processes"
        worker1["Worker 1<br/>Local Models"]
        worker2["Worker 2<br/>Local Models"]
        workerN["Worker N<br/>Local Models"]
    end
    
    subgraph "Gradient Update Process"
        local_gradients["Local Gradients<br/>loss.backward()"]
        copy_gradients["Copy to Global<br/>global_param._grad = local_param.grad"]
        adam_step["Adam Step<br/>optimizer.step()"]
        sync_back["Sync Back to Local<br/>local_model.load_state_dict()"]
    end
    
    global_model --> shared_params
    global_icm --> shared_params
    shared_params --> step_counter
    shared_params --> exp_avg
    shared_params --> exp_avg_sq
    
    worker1 --> local_gradients
    worker2 --> local_gradients
    workerN --> local_gradients
    
    local_gradients --> copy_gradients
    copy_gradients --> adam_step
    adam_step --> sync_back
    sync_back --> worker1
    sync_back --> worker2
    sync_back --> workerN
    
    step_counter --> adam_step
    exp_avg --> adam_step
    exp_avg_sq --> adam_step
```

**Key Features:**
- Shared memory tensors for optimizer state across processes
- Atomic parameter updates preventing race conditions
- Efficient gradient aggregation without explicit communication
- Standard Adam optimization with bias correction

Sources: [src/optimizer.py:9-56](), [src/process.py:141-150]()

## Component Integration Summary

| Component | Primary Classes | Key Functions | Data Flow |
|-----------|----------------|---------------|-----------|
| **Neural Networks** | `BaseConv`, `ActorCritic`, `IntrinsicCuriosityModule` | Feature extraction, policy/value prediction, curiosity computation | State → Features → Actions/Values/Intrinsic Rewards |
| **Environment** | `StreetFighterEnv`, `Monitor` | `step()`, `reset()`, `process_frame()` | Actions → Game State → Processed Frames/Rewards |
| **Training** | `local_train` function | Experience collection, loss computation, gradient updates | Models + Environment → Gradients → Global Updates |
| **Optimization** | `GlobalAdam` | `step()`, shared memory management | Local Gradients → Global Parameters → Synchronized Models |

The components form a cohesive system where neural networks process game states, the environment interface manages game interaction, the training process coordinates learning, and the shared memory system enables multi-process optimization.

Sources: [src/model.py:8-83](), [src/env.py:11-82](), [src/process.py:15-158](), [src/optimizer.py:9-56]()

---

