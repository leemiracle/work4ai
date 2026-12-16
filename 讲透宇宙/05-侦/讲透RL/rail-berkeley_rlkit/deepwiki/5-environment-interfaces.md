<!-- source: DeepWiki mcp.deepwiki.com · repo rail-berkeley/rlkit · page 5 Environment Interfaces · fetched 2026-11-13 -->

# Environment Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/online_vae_replay_buffer.py](rlkit/data_management/online_vae_replay_buffer.py)
- [rlkit/data_management/shared_obs_dict_replay_buffer.py](rlkit/data_management/shared_obs_dict_replay_buffer.py)
- [rlkit/envs/goal_generation/pickup_goal_dataset.py](rlkit/envs/goal_generation/pickup_goal_dataset.py)
- [rlkit/envs/mujoco_image_env.py](rlkit/envs/mujoco_image_env.py)
- [rlkit/envs/wrappers.py](rlkit/envs/wrappers.py)

</details>



## Purpose and Scope

This document provides a technical overview of the environment interfaces in the RLkit codebase. Environment interfaces in RLkit serve as wrappers and specialized environment implementations that adapt standard environments to work with the reinforcement learning algorithms implemented in the framework. They handle tasks such as state normalization, history tracking, image processing, and goal conditioning.

For information about how these environments are used within algorithms, see [Core Framework](#2), and for information about how data is collected from these environments, see [Data Collection and Management](#4).

## Environment Wrapper Architecture

The environment wrappers in RLkit follow a composition pattern where a base wrapper class can be extended with specialized functionality. All wrappers implement the standard Gym interface.

```mermaid
classDiagram
    class Env {
        <<Gym>>
        +reset()
        +step(action)
        +render()
    }
    
    class ProxyEnv {
        +_wrapped_env
        +action_space
        +observation_space
        +reset()
        +step(action)
        +render()
        +horizon
        +terminate()
    }
    
    class HistoryEnv {
        +history_len
        +history: deque
        +_get_history()
    }
    
    class DiscretizeEnv {
        +idx_to_continuous_action
    }
    
    class NormalizedBoxEnv {
        +_reward_scale
        +_obs_mean
        +_obs_std
        +estimate_obs_stats()
        +_apply_normalize_obs()
    }
    
    class ImageMujocoEnv {
        +imsize
        +image_length
        +history_length
        +_image_observation()
        +_get_history()
    }
    
    class ImageMujocoWithObsEnv {
        +_get_obs()
    }
    
    Env <|-- ProxyEnv
    ProxyEnv <|-- HistoryEnv
    ProxyEnv <|-- DiscretizeEnv
    ProxyEnv <|-- NormalizedBoxEnv
    ProxyEnv <|-- ImageMujocoEnv
    ImageMujocoEnv <|-- ImageMujocoWithObsEnv
```

Sources: [rlkit/envs/wrappers.py:10-168](), [rlkit/envs/mujoco_image_env.py:13-148]()

## Base Environment Wrapper

### ProxyEnv

The `ProxyEnv` class is the foundation for all environment wrappers in RLkit. It forwards method calls to the wrapped environment and provides a consistent interface.

```mermaid
graph TD
    subgraph "ProxyEnv Methods"
        Reset["reset()"] --> WrappedReset["wrapped_env.reset()"]
        Step["step(action)"] --> WrappedStep["wrapped_env.step(action)"]
        Render["render()"] --> WrappedRender["wrapped_env.render()"]
        GetAttr["__getattr__(attr)"] --> WrappedGetAttr["getattr(wrapped_env, attr)"]
    end
```

Key features:
- Transparently delegates all method calls to the wrapped environment
- Preserves the action and observation spaces
- Provides access to the wrapped environment via the `wrapped_env` property
- Special handling for serialization to work with Gym's EzPickle

Sources: [rlkit/envs/wrappers.py:10-56]()

## Specialized Environment Wrappers

### HistoryEnv

`HistoryEnv` maintains a history of past observations, which is useful for handling partially observable environments or incorporating temporal dynamics.

Key features:
- Maintains a fixed-length history of observations in a deque
- Flattens the history into a single vector in the observation space
- Pads the history with zeros for the initial steps

Implementation details:
- Extends the observation space to accommodate the history (increased dimensionality)
- Automatically flattens the history when returning observations

Sources: [rlkit/envs/wrappers.py:59-92]()

### DiscretizeEnv

`DiscretizeEnv` converts a continuous action space into a discrete one by discretizing each action dimension into a fixed number of bins.

Key features:
- Creates a mapping from discrete indices to continuous actions
- Allows algorithms designed for discrete action spaces to work with continuous environments
- Handles multi-dimensional action spaces through Cartesian products of action ranges

Sources: [rlkit/envs/wrappers.py:95-111]()

### NormalizedBoxEnv

`NormalizedBoxEnv` normalizes actions, observations, and rewards, which is crucial for the stability of many reinforcement learning algorithms.

Key features:
- Normalizes actions to the range [-1, 1]
- Optionally normalizes observations using running mean and standard deviation
- Scales rewards by a configurable factor
- Provides a method to estimate observation statistics from a batch of observations

The normalization process:
```
# Action normalization (from [-1, 1] to original range)
scaled_action = lb + (action + 1) * 0.5 * (ub - lb)

# Observation normalization
normalized_obs = (obs - obs_mean) / (obs_std + epsilon)
```

Sources: [rlkit/envs/wrappers.py:114-168]()

## Image-Based Environments

RLkit provides specialized environment classes for working with image observations, particularly in the context of Mujoco environments.

### ImageMujocoEnv

`ImageMujocoEnv` wraps a Mujoco environment to provide image observations instead of or in addition to state observations.

```mermaid
graph TD
    subgraph "ImageMujocoEnv Pipeline"
        Sim["Mujoco Simulation"] --> Render["sim.render()"]
        Render --> Process["Process Image"]
        Process --> History["Add to History"]
        History --> Flatten["Flatten History"]
        Flatten --> Return["Return Observation"]
    end

    subgraph "Process Image"
        Convert["Convert to Grayscale (optional)"]
        Normalize["Normalize (optional)"]
        Transpose["Transpose (optional)"]
    end
```

Key features:
- Renders images from the Mujoco simulator at a configurable resolution
- Supports image processing operations: grayscale conversion, normalization, and transposition
- Maintains a history of recent images
- Configurable camera position and name

Sources: [rlkit/envs/mujoco_image_env.py:13-136]()

### ImageMujocoWithObsEnv

`ImageMujocoWithObsEnv` extends `ImageMujocoEnv` to include both image observations and state observations in the observation space.

Key features:
- Concatenates flattened image history with the original state observations
- Extends the observation space to accommodate both types of observations
- Useful when both visual and state information are needed for learning

Sources: [rlkit/envs/mujoco_image_env.py:137-148]()

## Goal-Conditioned Environments and VAE Integration

RLkit includes support for goal-conditioned environments, particularly those using images as goals, and integration with Variational Autoencoders (VAEs) for learning latent representations.

```mermaid
graph TD
    subgraph "Goal-Conditioned Environment Components"
        GoalEnv["Goal-Conditioned Environment"]
        ImageEnv["Image Environment"]
        VAEWrappedEnv["VAEWrappedEnv"]
        VAEDataset["VAE Dataset Generation"]
        OnlineVAEBuffer["OnlineVaeRelabelingBuffer"]
    end

    GoalEnv --> ImageEnv
    ImageEnv --> VAEWrappedEnv
    VAEDataset --> VAEWrappedEnv
    VAEWrappedEnv --> OnlineVAEBuffer
    
    subgraph "Data Flow"
        GenerateGoals["Generate Goals"] --> SampleGoal["Sample Goal"]
        SampleGoal --> EncodeGoal["Encode Goal (VAE)"]
        EncodeGoal --> SetEnvGoal["Set Environment Goal"]
        CollectTrajectory["Collect Trajectory"] --> EncodeTrajectory["Encode States (VAE)"]
        EncodeTrajectory --> RelabelGoals["Relabel Goals"]
    end
```

### VAE Dataset Generation

The framework provides utilities for generating datasets to train VAEs on environment images, which is crucial for learning compact latent representations.

Key components:
- `generate_vae_dataset_from_params()`: Generates a dataset of images from environment interactions
- `setup_pickup_image_env()`: Configures an image-based environment with presampled goals
- Support for caching datasets to disk for faster reuse

Sources: [rlkit/envs/goal_generation/pickup_goal_dataset.py:12-129]()

### Online VAE Replay Buffer

`OnlineVaeRelabelingBuffer` is a specialized replay buffer that integrates with VAE-wrapped environments:

Key features:
- Stores experiences with both raw image observations and VAE-encoded latent representations
- Supports goal relabeling in latent space
- Provides prioritization mechanisms based on VAE reconstruction probabilities
- Periodically refreshes latent encodings as the VAE is updated during training

Sources: [rlkit/data_management/online_vae_replay_buffer.py:16-310](), [rlkit/data_management/shared_obs_dict_replay_buffer.py:9-126]()

## Environment Integration with RL Algorithms

The environment interfaces in RLkit are designed to integrate seamlessly with the reinforcement learning algorithms. The diagram below shows the typical interaction flow:

```mermaid
sequenceDiagram
    participant Algorithm as "BaseRLAlgorithm"
    participant Env as "Environment Interface"
    participant Collector as "Data Collector"
    participant Buffer as "Replay Buffer"
    participant Trainer as "Trainer"
    
    Note over Algorithm,Env: Initialization Phase
    Algorithm->>Env: Initialize wrapped environment
    Algorithm->>Collector: Set exploration/evaluation collector
    Algorithm->>Buffer: Set replay buffer
    
    Note over Algorithm,Trainer: Training Loop
    loop Training Loop
        Algorithm->>Collector: collect_new_paths()
        activate Collector
        
        loop Episode
            Collector->>Env: step(action)
            Env-->>Collector: next_obs, reward, done, info
        end
        
        Collector->>Buffer: add_paths(paths)
        deactivate Collector
        
        Algorithm->>Buffer: random_batch(batch_size)
        Buffer-->>Algorithm: batch
        Algorithm->>Trainer: train_from_batch(batch)
    end
```

The environment interfaces play a critical role in:
1. Providing standardized observation and action spaces
2. Preprocessing observations (normalization, image processing, history tracking)
3. Postprocessing actions (denormalization, discretization)
4. Managing goal conditions and latent representations
5. Facilitating efficient data collection for replay buffers

Sources: [rlkit/envs/wrappers.py:10-168](), [rlkit/envs/mujoco_image_env.py:13-148](), [rlkit/data_management/online_vae_replay_buffer.py:16-310]()

## Summary

Environment interfaces in RLkit provide a flexible and extensible framework for adapting environments to the needs of different reinforcement learning algorithms. The key components include:

1. Base environment wrappers (`ProxyEnv`) for forwarding method calls
2. Specialized wrappers for state normalization, history tracking, and action discretization
3. Image-based environment wrappers for working with visual observations
4. Integration with goal-conditioned learning and VAEs for latent representations

These components enable RLkit to support a wide range of reinforcement learning scenarios, from simple state-based tasks to complex visual and goal-conditioned tasks.

---

