<!-- source: DeepWiki mcp.deepwiki.com · repo kaymen99/Robot-arm-control-with-RL · page 6 Training · fetched 2026-12-07 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [training/ddpg_her.py](training/ddpg_her.py)
- [training/td3_her_training.py](training/td3_her_training.py)

</details>



This document covers the training process for the robot arm control system, including the main training loop, environment setup, and integration with Hindsight Experience Replay (HER). The training system supports both DDPG and TD3 algorithms in the PandaReach-v3 environment.

For detailed information about the specific agent implementations, see [DDPG Agent](#4.2) and [TD3 Agent](#4.1). For information about the HER augmentation process, see [Hindsight Experience Replay](#5.2).

## Overview

The training system implements a standardized approach for training both DDPG and TD3 agents using continuous reinforcement learning in the PandaReach-v3 environment. The system incorporates HER to enhance learning efficiency in sparse reward environments and provides consistent performance tracking across different algorithms.

## Training Architecture

The training system follows a modular architecture where the main training scripts orchestrate the interaction between agents, environment, and enhancement techniques.

```mermaid
graph TB
    subgraph "Training Scripts"
        ddpg_her["ddpg_her.py"]
        td3_her["td3_her_training.py"]
    end
    
    subgraph "Environment Layer"
        env["PandaReach-v3"]
        obs_space["observation_space"]
        action_space["action_space"]
    end
    
    subgraph "Agent Layer"
        ddpg_agent["DDPGAgent"]
        td3_agent["TD3Agent"]
    end
    
    subgraph "Enhancement Layer"
        her_aug["her_augmentation"]
        replay_buffer["ReplayBuffer"]
    end
    
    ddpg_her --> env
    td3_her --> env
    ddpg_her --> ddpg_agent
    td3_her --> td3_agent
    
    env --> obs_space
    env --> action_space
    
    ddpg_agent --> replay_buffer
    td3_agent --> replay_buffer
    
    ddpg_her --> her_aug
    td3_her --> her_aug
    her_aug --> replay_buffer
```

Sources: [training/ddpg_her.py:1-73](), [training/td3_her_training.py:1-72]()

## Training Loop Structure

Both training scripts follow an identical structure with the main differences being the agent type instantiation. The training process consists of episode execution, experience collection, HER augmentation, and agent learning.

```mermaid
flowchart TD
    start["Training Start"] --> env_setup["env = gym.make('PandaReach-v3')"]
    env_setup --> obs_calc["obs_shape = observation + achieved_goal + desired_goal"]
    obs_calc --> agent_init["agent = DDPGAgent/TD3Agent(env, input_dims)"]
    
    agent_init --> episode_loop["Episode Loop (n_games=1500)"]
    episode_loop --> episode_reset["observation, info = env.reset()"]
    episode_reset --> step_loop["Step Loop (while not done/truncated)"]
    
    step_loop --> state_concat["state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))"]
    state_concat --> choose_action["action = agent.choose_action(state, False)"]
    choose_action --> env_step["new_observation, reward, done, truncated, _ = env.step(action)"]
    env_step --> remember["agent.remember(state, action, reward, new_state, done)"]
    remember --> store_trajectory["Store in obs_array, actions_array, new_obs_array"]
    
    store_trajectory --> step_check{"done or truncated?"}
    step_check -->|No| step_loop
    step_check -->|Yes| her_augment["her_augmentation(agent, obs_array, actions_array, new_obs_array)"]
    
    her_augment --> opt_loop["Optimization Loop (opt_steps=64)"]
    opt_loop --> agent_learn["agent.learn()"]
    agent_learn --> opt_check{"More opt steps?"}
    opt_check -->|Yes| agent_learn
    opt_check -->|No| score_update["Update score_history, avg_score_history"]
    
    score_update --> episode_check{"More episodes?"}
    episode_check -->|Yes| episode_loop
    episode_check -->|No| training_end["Training Complete"]
```

Sources: [training/ddpg_her.py:23-73](), [training/td3_her_training.py:22-72]()

## Environment and State Processing

The training system uses the PandaReach-v3 environment from the panda-gym library. The observation space contains three components that are concatenated to form the agent's state representation.

| Component | Description | Source |
|-----------|-------------|---------|
| `observation` | Robot arm joint positions and velocities | `env.observation_space['observation']` |
| `achieved_goal` | Current end-effector position | `env.observation_space['achieved_goal']` |
| `desired_goal` | Target position for the end-effector | `env.observation_space['desired_goal']` |

The state concatenation process occurs at each step:

```python
# From training scripts
curr_obs, curr_achgoal, curr_desgoal = observation.values()
state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))
```

Sources: [training/ddpg_her.py:16-19](), [training/ddpg_her.py:36-37](), [training/td3_her_training.py:15-18](), [training/td3_her_training.py:35-36]()

## HER Integration

The training system integrates HER after each episode to augment the replay buffer with additional learning experiences. This integration follows a specific pattern where trajectory data is collected during episode execution and then processed by the `her_augmentation` function.

```mermaid
graph LR
    subgraph "Episode Execution"
        collect_obs["obs_array.append(observation)"]
        collect_actions["actions_array.append(action)"]
        collect_new_obs["new_obs_array.append(new_observation)"]
    end
    
    subgraph "HER Processing"
        her_call["her_augmentation(agent, obs_array, actions_array, new_obs_array)"]
        goal_relabel["Goal Relabeling"]
        buffer_augment["Additional Experiences → ReplayBuffer"]
    end
    
    collect_obs --> her_call
    collect_actions --> her_call
    collect_new_obs --> her_call
    her_call --> goal_relabel
    goal_relabel --> buffer_augment
```

Sources: [training/ddpg_her.py:29-32](), [training/ddpg_her.py:50-52](), [training/ddpg_her.py:58-59](), [training/td3_her_training.py:28-31](), [training/td3_her_training.py:49-51](), [training/td3_her_training.py:57-58]()

## Training Configuration

Both training scripts use identical hyperparameters and configuration settings:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `n_games` | 1500 | Total number of training episodes |
| `opt_steps` | 64 | Number of optimization steps per episode |
| `best_score` | 0 | Tracking variable for best average score |

The training process tracks performance metrics including episode scores, average scores over the last 100 episodes, and best average score achieved during training.

Sources: [training/ddpg_her.py:10-14](), [training/td3_her_training.py:9-13]()

## DDPG vs TD3 Training Comparison

While both training scripts follow the same structure, they differ in the agent initialization and internal learning mechanics:

```mermaid
graph TB
    subgraph "DDPG Training"
        ddpg_import["from agents.ddpg import DDPGAgent"]
        ddpg_init["DDPGAgent(env=env, input_dims=obs_shape)"]
        ddpg_learn["agent.learn() - Single Critic Updates"]
    end
    
    subgraph "TD3 Training"
        td3_import["from agents.td3 import TD3Agent"]
        td3_init["TD3Agent(env=env, input_dims=obs_shape)"]
        td3_learn["agent.learn() - Twin Critic Updates + Delayed Actor"]
    end
    
    subgraph "Shared Components"
        shared_env["PandaReach-v3 Environment"]
        shared_her["her_augmentation"]
        shared_loop["Identical Training Loop Structure"]
    end
    
    ddpg_import --> ddpg_init
    td3_import --> td3_init
    ddpg_init --> shared_env
    td3_init --> shared_env
    ddpg_learn --> shared_her
    td3_learn --> shared_her
    shared_env --> shared_loop
```

Sources: [training/ddpg_her.py:4](), [training/ddpg_her.py:21](), [training/td3_her_training.py:4](), [training/td3_her_training.py:20]()

## Performance Tracking

The training system implements comprehensive performance tracking that monitors learning progress across episodes:

```python
# Performance tracking implementation
score_history.append(score)
avg_score = np.mean(score_history[-100:])
avg_score_history.append(avg_score)

if avg_score > best_score:
    best_score = avg_score

print(f"Episode {i} steps {step} score {score:.1f} avg score {avg_score:.1f}")
```

This tracking system provides:
- Episode-by-episode score recording
- Rolling average over the last 100 episodes
- Best average score tracking
- Real-time progress monitoring during training

Sources: [training/ddpg_her.py:64-72](), [training/td3_her_training.py:63-71]()

---

