<!-- source: DeepWiki mcp.deepwiki.com · repo prosysscience/RL-Job-Shop-Scheduling · page 5 Additional Components · fetched 2026-12-07 -->

# Additional Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__init__.py](JSS/__init__.py)
- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc)
- [JSS/__pycache__/__init__.cpython-38.pyc](JSS/__pycache__/__init__.cpython-38.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-38.pyc](JSS/__pycache__/models.cpython-38.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [requirements.txt](requirements.txt)

</details>



This page documents the auxiliary components of the RL-Job-Shop-Scheduling system that support the core training functionality but are not part of the main PPO algorithm or environment. The primary focus is on the Prioritized Replay Buffer, which enhances training efficiency by prioritizing important experiences.

## System Context

The additional components documented here provide essential supporting functionality to the main training system. The most significant of these is the Prioritized Replay Buffer, which improves sample efficiency during the RL training process.

```mermaid
flowchart TD
    subgraph "Core Training System"
        PPO["PPO Trainer"]
        Model["FCMaskedActionsModelTF"]
    end
    
    subgraph "Environment"
        JSS["JSSEnv"]
    end
    
    subgraph "Additional Components"
        PER["PrioritizedReplayBuffer"]
        Exp["Experience"]
        Callbacks["CustomCallbacks"]
    end
    
    PPO -->|"Uses"| Model
    PPO -->|"Interacts with"| JSS
    PPO -->|"Stores experiences in"| PER
    PPO -->|"Tracks metrics with"| Callbacks
    PER -->|"Contains"| Exp
    JSS -->|"Provides state, reward, done"| Exp
    Callbacks -->|"Calculates makespan"| JSS
```

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`, `JSS/__pycache__/CustomCallbacks.cpython-37.pyc`

## Prioritized Replay Buffer

The Prioritized Replay Buffer is an enhanced experience replay mechanism that improves learning efficiency by sampling important transitions more frequently during training. Rather than sampling experiences uniformly, this buffer prioritizes experiences based on their temporal difference (TD) error, focusing learning on experiences from which the agent can learn the most.

### Architecture and Implementation

The implementation consists of two main classes:

```mermaid
classDiagram
    class Experience {
        +step: int
        +error: float
        +current_state_value: float
        +state: array
        +action: int
        +reward: float
        +next_state: array
        +done: bool
        +legal_actions: array
        +__init__(state, action, reward, next_state, done, legal_actions)
        +__str__()
    }
    
    class PrioritizedReplayBuffer {
        +max_size: int
        +size: int
        +epsilon: float
        +alpha: float
        +beta: float
        +beta_step: float
        +priorities: array
        +experiences: array
        +__init__(max_size, epsilon, alpha, beta, beta_step)
        +_get_priority(error)
        +add(experience, error)
        +sample(batch_size)
        +update(idxes, errors)
        +__len__()
    }
    
    PrioritizedReplayBuffer --> Experience : "stores"
```

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`, `JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc`

### Configuration Parameters

The Prioritized Replay Buffer is configurable with the following parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_size` | N/A | Maximum number of experiences to store in the buffer |
| `epsilon` | 0.01 | Small constant that ensures all experiences have non-zero sampling probability |
| `alpha` | 0.6 | Controls the amount of prioritization (0 = uniform sampling, 1 = fully prioritized) |
| `beta` | 0.4 | Importance sampling correction factor to counteract the bias introduced by non-uniform sampling |
| `beta_step` | 0.001 | Increment for beta parameter after each update, annealing beta toward 1 |

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

### Experience Class

The `Experience` class encapsulates a single interaction between the agent and the environment:

```mermaid
classDiagram
    class Experience {
        +step: int
        +error: float
        +current_state_value: float
        +state: array
        +action: int
        +reward: float
        +next_state: array
        +done: bool
        +legal_actions: array
    }
```

Each field serves a specific purpose:
- `step`: The timestep at which this experience occurred
- `error`: The TD error for this experience, used for prioritization
- `current_state_value`: The estimated value of the state according to the critic
- `state`: The observation from the environment
- `action`: The action taken by the agent
- `reward`: The reward received for taking the action
- `next_state`: The resulting observation after taking the action
- `done`: Boolean indicating whether the episode ended
- `legal_actions`: Mask of legal actions available in the state

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

### PrioritizedReplayBuffer Operations

The buffer provides several key operations:

1. **Adding Experiences**:
   - Method: `add(experience, error)`
   - When an experience occurs, it's stored with an initial priority based on its TD error
   - If the buffer is full, the experience replaces a random existing one

2. **Sampling Experiences**:
   - Method: `sample(batch_size)`
   - Experiences are sampled with probability proportional to their priority raised to power `alpha`
   - Returns a batch of experiences, their indices, and importance sampling weights

3. **Updating Priorities**:
   - Method: `update(idxes, errors)`
   - After learning from a batch, the TD errors are recalculated and the priorities updated
   - This ensures that the sampling distribution evolves as learning progresses

4. **Priority Calculation**:
   - Method: `_get_priority(error)`
   - Transforms the TD error into a priority value using: `(|error| + epsilon)^alpha`

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

### Integration with Training Loop

The Prioritized Replay Buffer integrates with the PPO training loop as follows:

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Env as "JSSEnv"
    participant Buffer as "PrioritizedReplayBuffer"
    participant Model as "FCMaskedActionsModelTF"
    
    Agent->>Env: Take action
    Env->>Agent: Return next_state, reward, done
    Agent->>Model: Compute TD error
    Agent->>Buffer: add(experience, error)
    
    loop Training Update
        Agent->>Buffer: sample(batch_size)
        Buffer->>Agent: Return batch, indices, weights
        Agent->>Model: Update model using batch
        Agent->>Model: Compute new TD errors
        Agent->>Buffer: update(indices, new_errors)
    end
```

Sources: `JSS/__pycache__/PrioritizedReplayBuffer.cpython-38.pyc`

## Custom Callbacks

The system includes a `CustomCallbacks` class that extends Ray RLlib's `DefaultCallbacks` to track additional metrics during training.

### CustomCallbacks Implementation

```mermaid
classDiagram
    class DefaultCallbacks {
        +on_episode_end(worker, base_env, policies, episode, kwargs)
        +other_callback_methods()
    }
    
    class CustomCallbacks {
        +__init__(legacy_callbacks_dict)
        +on_episode_end(worker, base_env, policies, episode, kwargs)
    }
    
    DefaultCallbacks <|-- CustomCallbacks : "extends"
```

The primary function of `CustomCallbacks` is to calculate and log the makespan metric at the end of each episode:

- **Makespan**: The total time required to complete all jobs, which is the main objective to minimize in job shop scheduling

This is implemented in the `on_episode_end` method, which retrieves the `last_time_step` from the environment and adds it to the episode's custom metrics as `make_span`.

Sources: `JSS/__pycache__/CustomCallbacks.cpython-37.pyc`

## Benefits of These Additional Components

1. **Improved Learning Efficiency**: The Prioritized Replay Buffer accelerates learning by focusing on the most informative experiences.

2. **Better Sample Efficiency**: Important transitions are sampled more frequently, reducing the number of environment interactions needed.

3. **Enhanced Performance Tracking**: Custom callbacks provide domain-specific metrics like makespan that are essential for evaluating the quality of job shop schedules.

4. **Reduced Variance**: By focusing on high-error experiences, the variance in gradient updates is reduced, leading to more stable training.

These components complement the core PPO algorithm and JSS environment to create a more efficient and effective training system for solving the job shop scheduling problem.

---

