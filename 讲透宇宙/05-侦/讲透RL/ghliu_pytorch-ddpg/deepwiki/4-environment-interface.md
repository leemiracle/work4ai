<!-- source: DeepWiki mcp.deepwiki.com · repo ghliu/pytorch-ddpg · page 4 Environment Interface · fetched 2026-12-07 -->

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [normalized_env.py](normalized_env.py)

</details>



This document describes the environment interface system in the PyTorch DDPG implementation, which provides a standardized way to interact with OpenAI Gym environments. The interface includes action space normalization to ensure compatibility with the DDPG algorithm's requirements for normalized action spaces in the range [-1, 1].

For information about the core DDPG algorithm components, see [Core DDPG Components](#3). For details about the training process that uses this environment interface, see [Training Process](#5.1).

## Environment Architecture Overview

The environment interface consists of a wrapper system that extends OpenAI Gym's functionality to provide action space normalization required by the DDPG algorithm.

### Environment Component Diagram

```mermaid
graph TB
    subgraph "Environment Interface Layer"
        NORM_ENV[NormalizedEnv<br/>"Action Space Wrapper"]
        ACTION_METHOD["_action()"]
        REVERSE_ACTION["_reverse_action()"]
    end
    
    subgraph "OpenAI Gym Layer" 
        GYM_ENV["gym.make(env_name)"]
        ACTION_WRAPPER["gym.ActionWrapper"]
        OBSERVATION_SPACE["observation_space"]
        ACTION_SPACE["action_space"]
    end
    
    subgraph "DDPG Agent Interface"
        AGENT_SELECT["agent.select_action()"]
        NORMALIZED_ACTIONS["[-1, 1] range"]
    end
    
    subgraph "Physical Environment"
        ENV_STEP["env.step()"]
        ENV_RESET["env.reset()"]
        REWARDS["rewards"]
        OBSERVATIONS["observations"]
    end
    
    NORM_ENV --> ACTION_WRAPPER
    ACTION_WRAPPER --> GYM_ENV
    
    NORM_ENV --> ACTION_METHOD
    NORM_ENV --> REVERSE_ACTION
    
    AGENT_SELECT --> NORMALIZED_ACTIONS
    NORMALIZED_ACTIONS --> ACTION_METHOD
    ACTION_METHOD --> ENV_STEP
    
    ENV_STEP --> REWARDS
    ENV_STEP --> OBSERVATIONS
    ENV_RESET --> OBSERVATIONS
    
    GYM_ENV --> OBSERVATION_SPACE
    GYM_ENV --> ACTION_SPACE
```

Sources: [normalized_env.py:1-17](), [main.py:125]()

## Action Space Normalization

The `NormalizedEnv` class implements action space normalization to transform actions from the DDPG agent's normalized output range [-1, 1] to the actual environment's action space bounds.

### Action Transformation Process

```mermaid
flowchart LR
    subgraph "Agent Output"
        AGENT_ACTION["agent.select_action()<br/>Range: [-1, 1]"]
    end
    
    subgraph "NormalizedEnv._action()"
        CALC_K["act_k = (high - low) / 2"]
        CALC_B["act_b = (high + low) / 2"]
        TRANSFORM["transformed = act_k * action + act_b"]
    end
    
    subgraph "Environment Input"
        ENV_ACTION["env.step(action)<br/>Range: [low, high]"]
    end
    
    subgraph "Reverse Transform"
        CALC_K_INV["act_k_inv = 2 / (high - low)"]
        REVERSE_CALC["original = act_k_inv * (action - act_b)"]
    end
    
    AGENT_ACTION --> CALC_K
    CALC_K --> CALC_B
    CALC_B --> TRANSFORM
    TRANSFORM --> ENV_ACTION
    
    ENV_ACTION --> CALC_K_INV
    CALC_K_INV --> REVERSE_CALC
```

### Normalization Implementation

The normalization formulas implemented in `NormalizedEnv`:

| Method | Formula | Purpose |
|--------|---------|---------|
| `_action()` | `act_k * action + act_b` | Convert [-1, 1] to [low, high] |
| `_reverse_action()` | `act_k_inv * (action - act_b)` | Convert [low, high] to [-1, 1] |

Where:
- `act_k = (action_space.high - action_space.low) / 2`
- `act_b = (action_space.high + action_space.low) / 2` 
- `act_k_inv = 2 / (action_space.high - action_space.low)`

Sources: [normalized_env.py:8-16]()

## Environment Integration

The environment interface integrates with the main training and testing workflows through standardized initialization and interaction patterns.

### Environment Initialization

```mermaid
graph TD
    subgraph "main.py Initialization"
        ARGS_PARSER["argparse.ArgumentParser()"]
        ENV_ARG["args.env<br/>(default: 'Pendulum-v0')"]
        GYM_MAKE["gym.make(args.env)"]
        NORM_WRAPPER["NormalizedEnv(gym_env)"]
    end
    
    subgraph "Environment Properties"
        OBS_SPACE["nb_states = env.observation_space.shape[0]"]
        ACTION_SPACE["nb_actions = env.action_space.shape[0]"]
    end
    
    subgraph "Agent Initialization"
        DDPG_INIT["DDPG(nb_states, nb_actions, args)"]
    end
    
    ARGS_PARSER --> ENV_ARG
    ENV_ARG --> GYM_MAKE
    GYM_MAKE --> NORM_WRAPPER
    NORM_WRAPPER --> OBS_SPACE
    NORM_WRAPPER --> ACTION_SPACE
    OBS_SPACE --> DDPG_INIT
    ACTION_SPACE --> DDPG_INIT
```

Sources: [main.py:93](), [main.py:125](), [main.py:131-135]()

### Training Loop Integration

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant NormEnv as "NormalizedEnv"
    participant GymEnv as "Gym Environment"
    
    Note over Agent,GymEnv: Episode Start
    Agent->>NormEnv: Initial observation = env.reset()
    NormEnv->>GymEnv: reset()
    GymEnv-->>NormEnv: raw_observation
    NormEnv-->>Agent: observation
    
    loop Training Step
        Agent->>Agent: action = select_action(observation)<br/>Range: [-1, 1]
        Agent->>NormEnv: env.step(action)
        NormEnv->>NormEnv: _action() normalization<br/>[-1,1] → [low,high]
        NormEnv->>GymEnv: step(normalized_action)
        GymEnv-->>NormEnv: observation2, reward, done, info
        NormEnv-->>Agent: observation2, reward, done, info
        Agent->>Agent: observe(reward, observation2, done)
        Agent->>Agent: update_policy()
    end
```

Sources: [main.py:22-75](), [main.py:35](), [normalized_env.py:8-11]()

## Supported Environments

The system supports any OpenAI Gym environment with continuous action spaces. The default and commonly tested environments include:

| Environment | Description | Action Space | Observation Space |
|-------------|-------------|--------------|-------------------|
| `Pendulum-v0` | Inverted pendulum control | Box(1,) [-2, 2] | Box(3,) |
| `MountainCarContinuous-v0` | Continuous mountain car | Box(1,) [-1, 1] | Box(2,) |

### Environment Configuration

Environment selection is controlled through command-line arguments:

```bash
python main.py --env Pendulum-v0  # Default environment
python main.py --env MountainCarContinuous-v0  # Alternative environment
```

The environment name is passed to `gym.make()` and then wrapped with `NormalizedEnv` for action space compatibility.

Sources: [main.py:93](), [main.py:125]()

## Seed Management

The environment interface supports reproducible experiments through seed management:

```mermaid
graph LR
    subgraph "Seed Configuration"
        SEED_ARG["args.seed<br/>(default: -1)"]
        SEED_CHECK{{"seed > 0?"}}
    end
    
    subgraph "Seed Application"
        NP_SEED["np.random.seed(args.seed)"]
        ENV_SEED["env.seed(args.seed)"]
    end
    
    SEED_ARG --> SEED_CHECK
    SEED_CHECK -->|"Yes"| NP_SEED
    SEED_CHECK -->|"Yes"| ENV_SEED
```

When a positive seed value is provided, both NumPy's random number generator and the environment's random state are seeded for reproducible results.

Sources: [main.py:115](), [main.py:127-129]()

---

