<!-- source: DeepWiki mcp.deepwiki.com · repo starry-sky6688/MARL-Algorithms · page 4 Episode Generation · fetched 2026-11-13 -->

# Episode Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/rollout.cpython-37.pyc](common/__pycache__/rollout.cpython-37.pyc)
- [common/rollout.py](common/rollout.py)

</details>



## Purpose and Scope

This document explains how episodes are generated for training and evaluation in the MARL-Algorithms codebase. Episode generation is the process by which agents interact with the environment to collect experience data, which is then used for training or evaluating multi-agent reinforcement learning algorithms. 

Two implementations are available in the codebase: `RolloutWorker` for standard multi-agent settings and `CommRolloutWorker` for communication-based multi-agent settings. For details about these specific classes, see [RolloutWorker](#4.1) and [CommRolloutWorker](#4.2).

## Overview of Episode Generation

Episode generation is a fundamental component of the reinforcement learning pipeline, where agents interact with the environment over multiple timesteps, collecting observations, taking actions, and receiving rewards.

```mermaid
flowchart TD
    subgraph "Episode Generation Process"
        A["Initialize Environment"] -->|"Reset"| B["Get Observations & State"]
        B --> C["Select Actions"]
        C --> D["Execute Actions in Environment"]
        D --> E["Collect Rewards & Next State"]
        E --> F["Check Termination"]
        F -->|"Not Terminated"| B
        F -->|"Terminated or\nMax Steps Reached"| G["Process Episode Data"]
        G --> H["Return Completed Episode"]
    end
```

Sources: [common/rollout.py:7-140](), [common/rollout.py:144-266]()

## Worker Classes

Two worker classes handle episode generation based on the agent type:

```mermaid
classDiagram
    class "RolloutWorker" {
        +env
        +agents
        +episode_limit
        +n_actions
        +n_agents
        +state_shape
        +obs_shape
        +args
        +epsilon
        +anneal_epsilon
        +min_epsilon
        +__init__(env, agents, args)
        +generate_episode(episode_num, evaluate)
    }
    
    class "CommRolloutWorker" {
        +env
        +agents
        +episode_limit
        +n_actions
        +n_agents
        +state_shape
        +obs_shape
        +args
        +epsilon
        +anneal_epsilon
        +min_epsilon
        +__init__(env, agents, args)
        +generate_episode(episode_num, evaluate)
    }
```

Sources: [common/rollout.py:7-22](), [common/rollout.py:144-158]()

## Episode Structure and Data Collection

During episode generation, the following data is collected at each timestep:

| Data | Description |
|------|-------------|
| `o` | Agent observations |
| `s` | Global environment state |
| `u` | Agent actions (as indices) |
| `u_onehot` | One-hot encoded actions |
| `r` | Rewards |
| `avail_u` | Available actions for each agent |
| `terminated` | Episode termination flag |
| `padded` | Padding indicator (for fixed-length episodes) |

After collection, these sequences are processed to create standard episode transitions (`o` → `o_next`, `s` → `s_next`, etc.) and padded to the episode limit.

Sources: [common/rollout.py:24-140](), [common/rollout.py:161-266]()

## Standard Episode Generation with RolloutWorker

`RolloutWorker` handles episode generation for standard multi-agent settings where agents act independently.

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant RW as "RolloutWorker"
    participant Env as "Environment"
    participant Agents as "Agents"
    
    Runner->>RW: generate_episode(evaluate)
    activate RW
    
    RW->>Env: reset()
    
    loop Until Termination or Episode Limit
        RW->>Env: get_obs()
        RW->>Env: get_state()
        
        loop For each agent
            RW->>Env: get_avail_agent_actions(agent_id)
            RW->>Agents: choose_action(obs, last_action, agent_id, avail_action, epsilon)
            Agents-->>RW: action
        end
        
        RW->>Env: step(actions)
        Env-->>RW: reward, terminated, info
        
        RW->>RW: Store o, s, u, r, etc.
    end
    
    RW->>RW: Process episode data
    RW-->>Runner: episode, episode_reward, win_tag, step
    deactivate RW
```

Sources: [common/rollout.py:23-140]()

## Communication-based Episode Generation with CommRolloutWorker

`CommRolloutWorker` is used for algorithms where agents can communicate, such as CommNet and G2ANet.

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant CRW as "CommRolloutWorker"
    participant Env as "Environment"
    participant Agents as "Agents"
    
    Runner->>CRW: generate_episode(evaluate)
    activate CRW
    
    CRW->>Env: reset()
    
    loop Until Termination or Episode Limit
        CRW->>Env: get_obs()
        CRW->>Env: get_state()
        
        CRW->>Agents: get_action_weights(obs, last_action)
        Agents-->>CRW: weights
        
        loop For each agent
            CRW->>Env: get_avail_agent_actions(agent_id)
            CRW->>Agents: choose_action(weights[agent_id], avail_action, epsilon)
            Agents-->>CRW: action
        end
        
        CRW->>Env: step(actions)
        Env-->>CRW: reward, terminated, info
        
        CRW->>CRW: Store o, s, u, r, etc.
    end
    
    CRW->>CRW: Process episode data
    CRW-->>Runner: episode, episode_reward, win_tag, step
    deactivate CRW
```

Sources: [common/rollout.py:160-266]()

## Key Differences Between Worker Types

The main architectural difference between `RolloutWorker` and `CommRolloutWorker` is how they obtain actions:

```mermaid
flowchart TD
    subgraph "RolloutWorker"
        A1["Get Individual Observations"] --> B1["For each agent"]
        B1 --> C1["Choose action based on\nindividual observation"]
    end
    
    subgraph "CommRolloutWorker"
        A2["Get All Observations"] --> B2["Get action weights\nfor all agents"]
        B2 --> C2["For each agent"]
        C2 --> D2["Choose action based on\naction weights"]
    end
```

Sources: [common/rollout.py:55-70](), [common/rollout.py:181-195]()

## Episode Data Format

The episode data returned by both worker types has a standardized structure:

```mermaid
flowchart TD
    subgraph "Episode Dictionary"
        A["o: Observations"] 
        B["s: States"]
        C["u: Actions"]
        D["r: Rewards"] 
        E["avail_u: Available Actions"]
        F["o_next: Next Observations"]
        G["s_next: Next States"]
        H["avail_u_next: Next Available Actions"]
        I["u_onehot: One-hot Encoded Actions"]
        J["padded: Padding Indicators"]
        K["terminated: Termination Flags"]
        L["z: MAVEN Latent Variable (if applicable)"]
    end
```

All data is structured as `[batch_size=1, episode_length, dimension]` for easy integration with replay buffers and training loops.

Sources: [common/rollout.py:118-132](), [common/rollout.py:245-259]()

## Special Features

### Epsilon-greedy Exploration

Both worker types implement epsilon-greedy exploration with optional annealing:

- `epsilon`: Probability of taking a random action
- `anneal_epsilon`: Amount to decrease epsilon after each episode or step
- `min_epsilon`: Minimum exploration rate

```mermaid
flowchart TD
    A["Set initial epsilon"] -->|"If evaluate = True"| B["epsilon = 0"]
    A -->|"If evaluate = False"| C["Use current epsilon"]
    C --> D{"epsilon_anneal_scale?"}
    D -->|"episode"| E["Decrease epsilon after each episode"]
    D -->|"step"| F["Decrease epsilon after each step"]
```

Sources: [common/rollout.py:36-39](), [common/rollout.py:84-85](), [common/rollout.py:172-174](), [common/rollout.py:211-212]()

### MAVEN Support

`RolloutWorker` includes support for MAVEN, which uses a latent variable `z` for exploration:

```mermaid
flowchart TD
    A["Check if alg = 'maven'"] -->|"Yes"| B["Get state from environment"]
    B --> C["Compute z_prob using z_policy"]
    C --> D["Sample maven_z from z_prob"]
    D --> E["Pass maven_z to choose_action"]
    A -->|"No"| F["Standard action selection"]
```

Sources: [common/rollout.py:42-49](), [common/rollout.py:58-60]()

### Padding for Fixed-length Episodes

Both worker types pad episode data to the episode limit, ensuring consistent tensor dimensions for batch processing:

```mermaid
flowchart TD
    A["Episode ends"] --> B["Get final observation and state"]
    B --> C["Create o_next, s_next from shifted sequences"]
    C --> D["For step < episode_limit"]
    D --> E["Pad with zeros"]
    E --> F["Set padded flag to 1"]
    F --> G["Set terminated flag to 1"]
```

Sources: [common/rollout.py:104-116](), [common/rollout.py:231-243]()

## Interaction with Other System Components

Episode generation is a bridge between the environment and learning algorithms:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Runner"] -->|"Call"| B["RolloutWorker/\nCommRolloutWorker"]
        B -->|"Get Actions"| C["Agents/\nCommAgents"]
        B -->|"Interact"| D["StarCraft2Env"]
        B -->|"Return Episode"| A
        A -->|"Store"| E["ReplayBuffer"]
        A -->|"Train"| C
    end
```

Sources: [common/rollout.py:7-266]()

---

