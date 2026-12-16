<!-- source: DeepWiki mcp.deepwiki.com · repo Luca96/carla-driving-rl-agent · page 6 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/carla_agent.py](core/carla_agent.py)
- [core/carla_env.py](core/carla_env.py)
- [core/networks.py](core/networks.py)
- [weights/stage-s4/checkpoint](weights/stage-s4/checkpoint)
- [weights/stage-s4/config.json](weights/stage-s4/config.json)
- [weights/stage-s4/dynamics_model.index](weights/stage-s4/dynamics_model.index)
- [weights/stage-s4/policy_net.index](weights/stage-s4/policy_net.index)
- [weights/stage-s4/value_net.index](weights/stage-s4/value_net.index)

</details>



This document provides a comprehensive reference for the key classes, methods, and interfaces in the CARLA driving RL agent system. It covers the main agent implementation, neural network architectures, environment interface, and memory management components.

For information about the overall system architecture, see [System Architecture](#2). For details about the training pipeline, see [Training System](#3). For model weights and configuration, see [Model Weights and Configuration](#4).

## Core Agent Classes

### CARLAgent

The main reinforcement learning agent implementing Proximal Policy Optimization (PPO) for autonomous driving in CARLA.

```mermaid
classDiagram
    class CARLAgent {
        +__init__(aug_intensity, clip_norm, name, load_full, eta, dynamics_lr, update_dynamics, delta, aux)
        +update() void
        +record(name, timesteps, trials, seed, sample_seed, close) void
        +evaluate(name, timesteps, trials, seeds, town, initial_seed, close) dict
        +policy_batch_tensors() tuple
        +value_batch_tensors() tuple
        +get_policy_gradients(batch) tuple
        +apply_policy_gradients(gradients) void
        +policy_objective(batch) tf.Tensor
        +get_value_gradients(batch) tuple
        +apply_value_gradients(gradients) void
        +value_objective(batch) tf.Tensor
        +load_weights() void
        +preprocess() callable
        +augment() callable
        +get_memory() CARLAMemory
    }
    
    class PPOAgent {
        <<inherited>>
    }
    
    class CARLANetwork {
        +policy: PolicyNetwork
        +value: Model
        +dynamics: Model
        +old_policy: PolicyNetwork
    }
    
    class CARLAMemory {
        +time_horizon: int
        +states: dict
        +actions: tf.Tensor
        +rewards: tf.Tensor
    }
    
    PPOAgent <|-- CARLAgent
    CARLAgent --> CARLANetwork
    CARLAgent --> CARLAMemory
```

**Constructor Parameters:**
- `aug_intensity` (float): Intensity of data augmentation (0.0-1.0)
- `clip_norm` (tuple): Gradient clipping norms for policy, value, and dynamics
- `name` (str): Agent name for saving/loading weights
- `load_full` (bool): Whether to load full network or just dynamics
- `eta` (float): Experimental acceleration encouragement scalar
- `dynamics_lr` (float|LearningRateSchedule): Learning rate for dynamics network
- `update_dynamics` (bool): Whether to update dynamics during RL updates
- `delta` (float): Experimental steering magnitude penalty
- `aux` (float): Auxiliary loss balancing factor

**Key Methods:**

#### update()
Performs one PPO update cycle including policy and value network updates.

#### record(name, timesteps, trials, seed, sample_seed, close)
Records agent behavior for evaluation purposes.
- **name** (str): Recording session name
- **timesteps** (int): Maximum timesteps per trial
- **trials** (int): Number of trials to record
- **seed** (int, optional): Random seed
- **sample_seed** (bool): Whether to sample new seed each trial
- **close** (bool): Whether to close environment after recording

#### evaluate(name, timesteps, trials, seeds, town, initial_seed, close)
Comprehensive evaluation of agent performance.
- **Returns**: dict with collision_rate, similarity, waypoint_distance, speed, total_reward, timesteps

Sources: [core/carla_agent.py:59-585]()

### CARLANetwork

Neural network architecture combining policy, value, and dynamics models with shared feature extraction.

```mermaid
graph TB
    subgraph "CARLANetwork Components"
        dynamics["dynamics: Model"]
        policy["policy: PolicyNetwork"] 
        value["value: Model"]
        old_policy["old_policy: PolicyNetwork"]
    end
    
    subgraph "Input Processing"
        inputs["Multi-modal Inputs"]
        state_image["state_image"]
        state_road["state_road"]
        state_vehicle["state_vehicle"]
        state_navigation["state_navigation"]
        action["action"]
    end
    
    subgraph "Shared Architecture"
        shufflenet["ShuffleNet v2"]
        feature_nets["Feature Networks"]
        gru_layers["GRU Layers"]
        linear_combination["Linear Combination (512 units)"]
    end
    
    inputs --> state_image
    inputs --> state_road
    inputs --> state_vehicle
    inputs --> state_navigation
    inputs --> action
    
    state_image --> shufflenet
    state_road --> feature_nets
    state_vehicle --> feature_nets
    state_navigation --> feature_nets
    
    shufflenet --> gru_layers
    feature_nets --> gru_layers
    gru_layers --> linear_combination
    
    linear_combination --> dynamics
    dynamics --> policy
    dynamics --> value
    dynamics --> old_policy
```

**Key Methods:**

#### predict(inputs)
Main prediction method that processes inputs through dynamics model then policy/value networks.
- **inputs** (dict): Multi-modal observation dictionary
- **Returns**: actions, mean, std, log_prob, value

#### dynamics_predict(inputs) / dynamics_predict_train(inputs)
Forward pass through dynamics model for inference/training.

#### value_predict(inputs)
Forward pass through value network.

#### load_weights(full=True)
Loads saved model weights.
- **full** (bool): Load all networks or just dynamics

#### save_weights()
Saves all network weights to configured paths.

Sources: [core/networks.py:147-311]()

### PolicyNetwork

Implements the policy network using Beta distributions for continuous action control.

**Key Methods:**

#### call(inputs, training=False)
Forward pass returning action distribution and auxiliary outputs.
- **Returns**: dict with actions, log_prob, entropy, mean, std, speed, similarity

#### get_distribution_layer(layer, num_actions)
Creates Beta distribution layer for bounded continuous actions.

Sources: [core/networks.py:89-145]()

## Environment Interface

### CARLAEnv

CARLA environment wrapper providing Gym-compatible interface with multi-modal observations.

```mermaid
graph LR
    subgraph "Observation Space"
        image["image: (90,120,3)"]
        road["road: (9,) - intersection, traffic_light, speed_limit"]
        vehicle["vehicle: (4,) - similarity, speed, throttle, brake"]  
        navigation["navigation: (N,) - waypoint distances"]
    end
    
    subgraph "Action Space"
        actions["actions: (2,) - throttle/brake, steer"]
    end
    
    subgraph "Environment State"
        carla_world["CARLA World"]
        vehicle_actor["Vehicle Actor"]
        sensors["Sensors (RGB, IMU, Collision)"]
        route["Route Waypoints"]
    end
    
    actions --> vehicle_actor
    sensors --> image
    carla_world --> road
    vehicle_actor --> vehicle
    route --> navigation
```

**Action Space:**
- `Box(low=-1.0, high=1.0, shape=(2,))`: [throttle_or_brake, steer]

**Observation Space:**
- `image`: RGB camera image (90×120×3)
- `road`: Road features (9 dimensions)
- `vehicle`: Vehicle state (4 dimensions) 
- `navigation`: Waypoint distances (N dimensions)

**Key Methods:**

#### step(actions)
Execute one environment step.
- **actions**: 2D action vector
- **Returns**: next_state, reward, done, info

#### reset()
Reset environment to initial state.
- **Returns**: initial observation dict

#### reward()
Compute reward based on speed, similarity, and waypoint distance.
- **Returns**: float reward value

#### actions_to_control(actions)
Convert agent actions to CARLA vehicle control.

#### get_observation(sensors_data)
Process sensor data into structured observation dict.

Sources: [core/carla_env.py:17-495]()

## Memory Management

### CARLAMemory

Specialized memory buffer for PPO with temporal horizon support.

**Key Attributes:**
- `time_horizon` (int): Number of timesteps to consider as single observation
- `states` (dict): Multi-modal state tensors with temporal dimension
- `actions` (tf.Tensor): Action history
- `rewards` (tf.Tensor): Reward history

Sources: [core/carla_agent.py:586-597]()

## Data Flow and Training Interface

```mermaid
sequenceDiagram
    participant Agent as "CARLAgent"
    participant Network as "CARLANetwork" 
    participant Env as "CARLAEnv"
    participant Memory as "CARLAMemory"
    
    Agent->>Env: "reset()"
    Env-->>Agent: "multi_modal_obs"
    
    loop "Training Episode"
        Agent->>Network: "predict(obs)"
        Network-->>Agent: "action, value, log_prob"
        Agent->>Env: "step(action)"
        Env-->>Agent: "next_obs, reward, done"
        Agent->>Memory: "append(obs, action, reward, value, log_prob)"
    end
    
    Agent->>Agent: "update()"
    Agent->>Memory: "compute_returns_and_advantages()"
    Agent->>Network: "policy_gradient_update()"
    Agent->>Network: "value_gradient_update()"
```

## Configuration and Weight Management

Model weights are organized by training stage with separate files for each network component:

```mermaid
graph TB
    subgraph "Weight Structure"
        stage_dir["stage-sX/"]
        dynamics_model["dynamics_model.data-*"]
        dynamics_index["dynamics_model.index"]
        policy_net["policy_net.data-*"]
        policy_index["policy_net.index"]
        value_net["value_net.data-*"]
        value_index["value_net.index"]
        config["config.json"]
        checkpoint["checkpoint"]
    end
    
    stage_dir --> dynamics_model
    stage_dir --> dynamics_index
    stage_dir --> policy_net
    stage_dir --> policy_index
    stage_dir --> value_net
    stage_dir --> value_index
    stage_dir --> config
    stage_dir --> checkpoint
```

**Configuration Parameters** (stored in `config.json`):
- `policy_lr`: Policy learning rate parameters
- `value_lr`: Value learning rate parameters  
- `adv_scale`: Advantage scaling parameters
- `entropy_strength`: Entropy regularization parameters
- `clip_ratio`: PPO clipping ratio parameters

Sources: [weights/stage-s4/config.json:1-1](), [weights/stage-s4/checkpoint:1-3]()

## Auxiliary Functions

### Data Augmentation
The system includes comprehensive data augmentation through the `augment()` method:
- Color jitter with configurable strength
- Gaussian blur (3×3 or 5×5 kernels)
- Salt and pepper noise
- Gaussian noise
- Cutout and coarse dropout

### Feature Extraction
Multi-modal feature extraction includes:
- **Image**: ShuffleNet v2 for RGB camera processing
- **Road**: MLP for intersection, traffic light, speed limit features
- **Vehicle**: MLP for similarity, speed, control features  
- **Navigation**: MLP for waypoint distance features

Sources: [core/carla_agent.py:523-579](), [core/networks.py:37-57]()