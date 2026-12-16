# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This documentation covers UAV-DDPG, a repository that implements a Deep Deterministic Policy Gradient (DDPG) approach to computation offloading optimization in Unmanned Aerial Vehicle (UAV)-assisted Mobile Edge Computing (MEC) systems. The system optimizes user scheduling, task offloading ratio, UAV flight angle, and flight speed to minimize processing delay. 

The repository contains implementations of multiple reinforcement learning algorithms focused on this optimization problem, with DDPG being the primary approach. For specific information on the individual reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#3).

Sources: [README.md:3-5]()

## System Architecture

The UAV-DDPG repository implements a complete reinforcement learning framework for UAV-assisted MEC optimization. Below is the high-level architecture:

```mermaid
graph TD
    subgraph "UAV-DDPG System"
        Environment["UAV Environment"]
        Algorithms["Reinforcement Learning Algorithms"]
        Utils["Utility Components"]
        
        Environment --> |"provides state,\nreward to"| Algorithms
        Algorithms --> |"executes actions in"| Environment
        Utils --> |"supports"| Algorithms
        Utils --> |"supports"| Environment
    end
    
    subgraph "Environment Components"
        Environment --> UavEnv["UAVEnv Class"]
        UavEnv --> StateSpace["State Space"]
        UavEnv --> ActionSpace["Action Space"]
        UavEnv --> RewardFunction["Reward Function"]
        UavEnv --> TransitionDynamics["Transition Dynamics"]
    end
    
    subgraph "Algorithm Components"
        Algorithms --> DDPG["DDPG"]
        Algorithms --> DQN["DQN"]
        Algorithms --> ActorCritic["Actor-Critic"]
    end
    
    subgraph "Utility Components"
        Utils --> StateNorm["State Normalization"]
        Utils --> Baselines["Baseline Approaches"]
        Baselines --> EdgeOnly["Edge-only Computation"]
        Baselines --> LocalOnly["Local-only Computation"]
    end
```

Sources: [README.md:3-7]()

## UAV-Assisted MEC System

The system models a scenario where a UAV serves as a mobile edge computing platform for multiple User Equipment (UE) devices. The UAV can position itself optimally to reduce communication delay and provide computational resources to offload tasks from UEs.

```mermaid
graph TD
    UAV["UAV with Edge Computing"] --- UE1["User Equipment 1"]
    UAV --- UE2["User Equipment 2"]
    UAV --- UE3["User Equipment 3"]
    UAV --- UE4["User Equipment 4"]
    
    UE1 --- Task1["Computational Task"]
    UE2 --- Task2["Computational Task"]
    UE3 --- Task3["Computational Task"]
    UE4 --- Task4["Computational Task"]
    
    Task1 --- Decision1{"Offloading Decision"}
    Task2 --- Decision2{"Offloading Decision"}
    Task3 --- Decision3{"Offloading Decision"}
    Task4 --- Decision4{"Offloading Decision"}
    
    Decision1 --- LocalExec1["Local Execution"]
    Decision1 --- Offload1["Offload to UAV"]
    Decision2 --- LocalExec2["Local Execution"]
    Decision2 --- Offload2["Offload to UAV"]
    Decision3 --- LocalExec3["Local Execution"]
    Decision3 --- Offload3["Offload to UAV"]
    Decision4 --- LocalExec4["Local Execution"]
    Decision4 --- Offload4["Offload to UAV"]
```

### Optimization Objectives

The system aims to minimize the maximum processing delay across all UEs by jointly optimizing:

1. User scheduling (which UE to serve)
2. Task offloading ratio (what portion of tasks to offload)
3. UAV flight angle and flight speed (UAV positioning)

Sources: [README.md:5]()

## Key Components

### UAV Environment (UAVEnv)

The UAV Environment models the state space, action space, and dynamics of the UAV-assisted MEC system. It provides the interface for reinforcement learning algorithms to interact with the simulated environment.

Key aspects include:
- State representation (UAV position, battery, UE locations, task characteristics)
- Action space (UE selection, flight control, offloading ratio)
- Reward calculation based on processing delay
- Transition dynamics

For more details on the environment model, see [UAV Environment](#2).

### Reinforcement Learning Algorithms

The repository implements several reinforcement learning algorithms to solve the optimization problem:

1. **DDPG (Deep Deterministic Policy Gradient)**: The primary algorithm designed to handle continuous action spaces in the UAV-MEC environment. It uses actor-critic architecture with deep neural networks.

2. **DQN (Deep Q-Network)**: Implemented as a comparative baseline, handling discrete action spaces.

3. **Actor-Critic**: Another implemented algorithm that combines policy-based and value-based methods.

For detailed information about each algorithm, see [Reinforcement Learning Algorithms](#3).

```mermaid
graph LR
    subgraph "Algorithm Implementations"
        DDPG["DDPG"] --- DDPG_Default["Default Implementation"]
        DDPG --- DDPG_NoNoise["Without Behavior Noise"]
        DDPG --- DDPG_NoNorm["Without State Normalization"]
        
        DQN["DQN"] --- DQN_Implementation["DQN Implementation"]
        
        AC["Actor-Critic"] --- AC_Implementation["AC Implementation"]
    end
```

Sources: [README.md:5]()

### DDPG Algorithm Data Flow

The following diagram illustrates the data flow in the DDPG algorithm implementation:

```mermaid
flowchart TD
    S["Raw State"] --> SN["StateNormalization.normalize()"]
    SN --> NS["Normalized State"]
    NS --> AN["Actor Network"]
    NS --> CN["Critic Network"]
    
    AN --> A["Action"]
    A --> EN["Exploration Noise"]
    EN --> FA["Final Action"]
    
    FA --> ENV["UAVEnv.step()"]
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    
    NS2 --> SN2["StateNormalization.normalize()"]
    SN2 --> NNS["Normalized Next State"]
    
    NS & A & R & NNS --> ER["Experience Replay Buffer"]
    ER --> B["Batch Samples"]
    
    B --> TAN["Target Actor Network"]
    B --> TCN["Target Critic Network"]
    TAN & TCN --> TD["Calculate TD Error"]
    TD --> CU["Critic Update"]
    CU --> CN
    
    B & CN --> PG["Policy Gradient"]
    PG --> AU["Actor Update"]
    AU --> AN
    
    CN -- "Soft Update" --> TCN
    AN -- "Soft Update" --> TAN
```

Sources: [README.md:5]()

## Utility Components

### State Normalization

State normalization is a key utility that improves the stability and performance of the reinforcement learning algorithms by normalizing the state space to a standard range. For more details, see [State Normalization](#4).

### Baseline Approaches

The repository implements two baseline approaches for comparison:

1. **Edge-only Computation**: All computation tasks are offloaded to the UAV edge server.
2. **Local-only Computation**: All computation tasks are executed locally on the UEs.

These baselines provide performance benchmarks against which the reinforcement learning algorithms are evaluated. For more information on baseline approaches, see [Baseline Approaches](#5).

## Technology Stack

The implementation uses TensorFlow 1.X for building and training the neural networks used in the reinforcement learning algorithms.

Sources: [README.md:11]()

## Research Paper

This repository is the official implementation of the paper "Computation Offloading Optimization for UAV-assisted Mobile Edge Computing: A Deep Deterministic Policy Gradient Approach" published in Wireless Networks. The paper demonstrates that the DDPG-based algorithm can quickly converge to the optimum and achieve significant improvements in processing delay compared to baseline algorithms.

Sources: [README.md:3-7]()

## Code and Environment Relationship

The following diagram maps the high-level concepts to their code implementations:

```mermaid
graph TD
    subgraph "Core Code Components"
        UAVEnv["UAVEnv Class"] --> StateRep["State Representation"]
        UAVEnv --> ActionSpace["Action Space Definition"]
        UAVEnv --> StepFunction["step() Function"]
        UAVEnv --> RewardCalc["Reward Calculation"]
        
        DDPG["DDPG Algorithm"] --> ActorNetwork["Actor Network"]
        DDPG --> CriticNetwork["Critic Network"] 
        DDPG --> ReplayBuffer["Experience Replay Buffer"]
        DDPG --> NoiseProccess["Exploration Noise Process"]
        
        StateNorm["StateNormalization Class"] --> NormalizeFunc["normalize() Function"]
        StateNorm --> DenormalizeFunc["denormalize() Function"]
    end
    
    subgraph "System Concepts"
        UAVModel["UAV Mobility Model"] --> UAVEnv
        UEModel["UE Communication Model"] --> UAVEnv
        CompModel["Computation Model"] --> UAVEnv
        
        PolicyLearning["Policy Learning"] --> DDPG
        ValueEstimation["Value Estimation"] --> DDPG
        
        TrainingStability["Training Stability"] --> StateNorm
    end
```

Sources: [README.md:3-7]()

## Repository Organization

The repository is organized to support the implementation of the UAV-assisted MEC system and the reinforcement learning algorithms used to optimize it. The main components include:

1. UAV environment implementation
2. Reinforcement learning algorithm implementations (DDPG, DQN, Actor-Critic)
3. Utility components (state normalization, baseline approaches)
4. Experimental evaluation scripts

For detailed information on specific components, refer to the relevant sections in the documentation.

Sources: [README.md]()

---

# Page: UAV Environment

# UAV Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Actor Critc/UAV_env.py](Actor Critc/UAV_env.py)
- [DDPG/UAV_env.py](DDPG/UAV_env.py)
- [DQN/UAV_env.py](DQN/UAV_env.py)
- [README.md](README.md)

</details>



## Purpose and Scope

The UAV Environment is a simulation environment for a UAV-assisted Mobile Edge Computing (MEC) system. It models a scenario where a UAV equipped with computing resources provides offloading services to nearby User Equipment (UE). The environment includes a physical world model, communication channels, computation models, energy consumption, and UE mobility.

This page documents the core environment components implemented in the `UAVEnv` class that is used across different reinforcement learning algorithms in the repository. For information about specific algorithms that use this environment, see [Reinforcement Learning Algorithms](#3).

Sources: [DDPG/UAV_env.py:7-48](), [Actor Critc/UAV_env.py:7-47](), [DQN/UAV_env.py:7-48]()

## Environment Overview

```mermaid
graph TD
    classDef entity stroke:#333,stroke-width:1px
    
    UAV["UAV"] -->|"flies to"| Position["Position in 3D space"]
    UAV -->|"provides"| EdgeComputing["Edge Computing"]
    UAV -->|"has limited"| Battery["Battery Energy"]
    
    UE["User Equipment (UEs)"] -->|"generates"| Tasks["Computation Tasks"]
    UE -->|"has"| Mobility["Mobility"]
    UE -->|"can have"| Blockage["Signal Blockage"]
    
    Tasks -->|"can be processed by"| UAV
    Tasks -->|"can be processed at"| UE
    
    UAV -->|"communicates with"| UE
    
    Agent["RL Agent"] -->|"selects"| UEToServe["UE to serve"]
    Agent -->|"controls"| FlightControl["Flight Control (angle/distance)"]
    Agent -->|"determines"| OffloadRatio["Offloading Ratio"]
    
    FlightControl -->|"influences"| Position
    FlightControl -->|"affects"| Battery
    
    Position -->|"affects"| ChannelGain["Channel Gain"]
    Blockage -->|"affects"| ChannelGain
    
    ChannelGain -->|"determines"| TransRate["Transmission Rate"]
    TransRate -->|"affects"| Delay["Processing Delay"]
    EdgeComputing -->|"affects"| Delay
    
    Delay -->|"determines"| Reward["Reward"]
```

The UAV Environment models a scenario where a UAV provides mobile edge computing services to ground users (UEs). The environment's primary objective is to minimize the maximum processing delay by optimizing the UAV's flight path and the computation offloading decisions.

Sources: [DDPG/UAV_env.py:7-48](), [README.md:3-5]()

## Environment Parameters

The environment is configured with numerous parameters that define its physical constraints, communication capabilities, and computational resources.

### Physical Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `height` | 100 m | UAV flying height |
| `ground_length` | 100 m | Length of the ground area |
| `ground_width` | 100 m | Width of the ground area |
| `flight_speed` | 50 m/s | Maximum UAV flight speed |
| `m_uav` | 9.65 kg | UAV mass |
| `e_battery_uav` | 500,000 J | UAV battery capacity (500 kJ) |

### Communication Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `B` | 1-10 MHz | Communication bandwidth |
| `p_noisy_los` | 10^(-13) W | Noise power for line-of-sight (LOS) connection (-100 dBm) |
| `p_noisy_nlos` | 10^(-11) W | Noise power for non-line-of-sight (NLOS) connection (-80 dBm) |
| `p_uplink` | 0.1 W | UE uplink transmission power |
| `alpha0` | 10^(-5) to 10^(-3) | Reference channel gain at 1m distance |

### Computation Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `f_ue` | 0.2-0.6 GHz | UE computation frequency |
| `f_uav` | 1.2 GHz | UAV computation frequency |
| `r` | 10^(-27) | Chip architecture coefficient |
| `s` | 1000 | CPU cycles needed per bit |

### Time Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `T` | 320 s | Total episode duration |
| `t_fly` | 1 s | Flight time in each step |
| `t_com` | 7 s | Computation time in each step |
| `delta_t` | 8 s | Total time per step |
| `slot_num` | 40 | Total number of slots per episode |

Sources: [DDPG/UAV_env.py:8-30](), [Actor Critc/UAV_env.py:8-29](), [DQN/UAV_env.py:8-29]()

## State Space

The state space represents the current status of the environment and is observed by the reinforcement learning agent. The state is a vector containing the following components:

```mermaid
graph LR
    State["State Vector"] --> BatteryLevel["UAV Battery Level"]
    State --> UAVLocation["UAV Location [x, y]"]
    State --> RemainingTasks["Remaining Total Task Size"]
    State --> UELocations["UE Locations [x1, y1, x2, y2, ...]"]
    State --> UETasks["UE Task Sizes [t1, t2, ...]"]
    State --> UEBlockages["UE Blockage Flags [b1, b2, ...]"]
```

The state vector has a dimension of `4 + M * 4`, where M is the number of UEs (default is 4). The components are:
- UAV battery remaining energy (1 value)
- UAV location (2 values: x, y)
- Remaining sum task size (1 value)
- All UE locations (2 * M values)
- All UE task sizes (M values)
- All UE blockage flags (M values)

Sources: [DDPG/UAV_env.py:47-56](), [DDPG/UAV_env.py:74-91](), [Actor Critc/UAV_env.py:46-55](), [Actor Critc/UAV_env.py:57-65](), [DQN/UAV_env.py:48-57](), [DQN/UAV_env.py:59-67]()

## Action Space

The action space defines the decisions that the reinforcement learning agent can make. The action vector consists of:

```mermaid
graph LR
    Action["Action Vector"] --> UESelection["UE Selection (which UE to serve)"]
    Action --> FlightAngle["Flight Angle (θ)"]
    Action --> FlightDistance["Flight Distance (d)"]
    Action --> OffloadingRatio["Offloading Ratio (ratio of task to offload)"]
```

There are differences in how the action space is represented in different algorithm implementations:

1. **DDPG and Actor-Critic (Continuous):**
   - Actions are continuous values in range [-1, 1]
   - These are mapped to actual values during execution
   - Action dimension is 4 (UE selection, flight angle, flight distance, offloading ratio)

2. **DQN (Discrete):**
   - Actions are discrete indices from 0 to M * 11^3 - 1
   - Each index maps to a combination of UE selection, flight angle, flight distance, and offloading ratio
   - Total number of discrete actions is M * 11^3 (where M is the number of UEs)

Sources: [DDPG/UAV_env.py:45-46](), [Actor Critc/UAV_env.py:44-46](), [DQN/UAV_env.py:44-47](), [DDPG/UAV_env.py:93-111](), [DQN/UAV_env.py:94-107]()

## Environment Dynamics

The `step` function implements the environment dynamics. When an action is taken, the following sequence of events occurs:

```mermaid
flowchart TD
    A["Agent takes action:
    - UE selection
    - Flight angle
    - Flight distance
    - Offloading ratio"] --> B["Calculate new UAV position"]
    
    B --> C["Calculate energy consumption:
    - Flight energy
    - Computing energy"]
    
    C --> D{"Check constraints:
    - Is position valid?
    - Is energy sufficient?
    - Is task size valid?"}
    
    D -->|"Constraints violated"| E["Apply penalties:
    - Set reward to negative value
    - May adjust action (e.g., set offloading to 0)"]
    
    D -->|"Constraints satisfied"| F["Execute computation offloading:
    - Calculate communication delay
    - Calculate edge computing delay
    - Calculate local computing delay
    - Determine maximum delay"]
    
    F --> G["Update environment state:
    - Decrease battery level
    - Update UAV position
    - Decrease remaining task size
    - Move UEs to new positions
    - Generate new tasks"]
    
    E --> H["Return:
    - New state
    - Reward (negative delay)
    - Terminal flag
    - Additional info"]
    
    G --> H
```

Sources: [DDPG/UAV_env.py:93-161](), [Actor Critc/UAV_env.py:92-174](), [DQN/UAV_env.py:94-152]()

## Reward Function

The reward function is designed to minimize the maximum processing delay. The reward is calculated as the negative of the delay:

```
reward = -delay
```

The delay is calculated as the maximum of:
1. The sum of transmission delay and edge computing delay
2. Local computing delay

```
delay = max(t_tr + t_edge_com, t_local_com)
```

Where:
- `t_tr`: Transmission delay for offloading the task from UE to UAV
- `t_edge_com`: Computing delay at the UAV edge server
- `t_local_com`: Computing delay at the UE (local computing)

Additionally, penalties are applied for invalid actions:
- Going out of bounds: reward = -100
- Insufficient energy: reward = -100

Sources: [DDPG/UAV_env.py:144-147](), [DDPG/UAV_env.py:184-199](), [Actor Critc/UAV_env.py:138-139](), [Actor Critc/UAV_env.py:142-143](), [Actor Critc/UAV_env.py:177-192](), [DQN/UAV_env.py:135-152](), [DQN/UAV_env.py:189-204]()

## Communication and Computation Model

```mermaid
graph TD
    Task["Task (size in bits)"] --> OffloadDecision["Offloading Decision"]
    
    OffloadDecision -->|"Offloaded portion"| TransModel["Transmission Model"]
    OffloadDecision -->|"Local portion"| LocalComp["Local Computation"]
    
    TransModel --> ChannelModel["Channel Model:
    - Distance calculation
    - LOS/NLOS determination
    - Channel gain computation"]
    
    ChannelModel --> TransRate["Transmission Rate Calculation"]
    
    TransRate --> TransDelay["Transmission Delay"]
    
    TransDelay --> EdgeComp["Edge Computation"]
    
    EdgeComp --> EdgeDelay["Edge Computing Delay"]
    
    LocalComp --> LocalDelay["Local Computing Delay"]
    
    EdgeDelay --> MaxDelay["Maximum Delay = max(Edge Path, Local Path)"]
    LocalDelay --> MaxDelay
    
    MaxDelay --> NegativeReward["Reward = -Delay"]
```

### Communication Model

The communication model calculates the transmission rate and delay between UE and UAV:

1. **Distance calculation**:
   ```
   dx = loc_uav[0] - loc_ue[0]
   dy = loc_uav[1] - loc_ue[1]
   dh = height
   dist_uav_ue = sqrt(dx^2 + dy^2 + dh^2)
   ```

2. **Channel gain calculation**:
   ```
   g_uav_ue = alpha0 / dist_uav_ue^2
   ```
   Where `alpha0` is the reference channel gain at 1m distance.

3. **Noise determination**:
   ```
   p_noise = p_noisy_los  # For line-of-sight
   if block_flag == 1:    # If UE is blocked
       p_noise = p_noisy_nlos
   ```

4. **Transmission rate calculation**:
   ```
   trans_rate = B * log2(1 + p_uplink * g_uav_ue / p_noise)
   ```

5. **Transmission delay calculation**:
   ```
   t_tr = offloading_ratio * task_size / trans_rate
   ```

### Computation Model

The computation model calculates the processing delay at both the UAV and UE:

1. **Edge computing delay**:
   ```
   t_edge_com = offloading_ratio * task_size / (f_uav / s)
   ```
   Where `f_uav` is the UAV CPU frequency and `s` is the number of CPU cycles per bit.

2. **Local computing delay**:
   ```
   t_local_com = (1 - offloading_ratio) * task_size / (f_ue / s)
   ```
   Where `f_ue` is the UE CPU frequency.

3. **Edge computing energy consumption**:
   ```
   e_server = r * f_uav^3 * t_edge_com
   ```
   Where `r` is the chip architecture coefficient.

Sources: [DDPG/UAV_env.py:125-128](), [DDPG/UAV_env.py:184-199](), [Actor Critc/UAV_env.py:122-125](), [Actor Critc/UAV_env.py:177-192](), [DQN/UAV_env.py:119-122](), [DQN/UAV_env.py:189-204]()

## UE Mobility Model

The User Equipment (UEs) move according to a defined mobility model after each step. The implementation varies slightly between the different algorithms, but generally follows these approaches:

1. **Random Direction Movement**:
   UEs move in random directions with a probability distribution.
   ```python
   # From DDPG implementation
   for i in range(self.M):  # UE random movement
       tmp = np.random.rand(2)
       theta_ue = tmp[0] * np.pi * 2  # UE random movement angle
       dis_ue = tmp[1] * self.delta_t * self.v_ue  # UE random movement distance
       self.loc_ue_list[i][0] = self.loc_ue_list[i][0] + math.cos(theta_ue) * dis_ue
       self.loc_ue_list[i][1] = self.loc_ue_list[i][1] + math.sin(theta_ue) * dis_ue
       self.loc_ue_list[i] = np.clip(self.loc_ue_list[i], 0, self.ground_width)
   ```

2. **Discrete Direction Movement**:
   UEs move in discrete directions (up, down, left, right) based on random probabilities.
   ```python
   # From Actor-Critic implementation
   for i in range(self.M):
       tmp = np.random.rand()
       if 0.6 < tmp <= 0.7:
           self.loc_ue_list[i] += [0, 1]  # Move up
       elif 0.7 < tmp <= 0.8:
           self.loc_ue_list[i] += [1, 0]  # Move right
       elif 0.8 < tmp <= 0.9:
           self.loc_ue_list[i] += [0, -1]  # Move down
       else:
           self.loc_ue_list[i] += [-1, 0]  # Move left
       np.clip(self.loc_ue_list[i], 0, 100)
   ```

3. **Fixed Displacement Movement**:
   UEs move in discrete directions with fixed displacements.
   ```python
   # From DQN implementation
   for i in range(self.M):
       tmp = np.random.rand()
       if 0.6 < tmp <= .7:
           self.loc_ue_list[i][0] -= self.delta_t * 4  # Move left
       elif 0.7 < tmp <= .8:
           self.loc_ue_list[i][0] += self.delta_t * 4  # Move right
       elif 0.8 < tmp <= .9:
           self.loc_ue_list[i][1] -= self.delta_t * 4  # Move down
       elif 0.9 < tmp <= 1:
           self.loc_ue_list[i][1] += self.delta_t * 4  # Move up
       self.loc_ue_list[i] = np.clip(self.loc_ue_list[i], 0, self.ground_width)
   ```

In all cases, UE positions are clipped to ensure they remain within the ground area boundaries.

Sources: [DDPG/UAV_env.py:164-173](), [Actor Critc/UAV_env.py:151-161](), [DQN/UAV_env.py:158-168]()

## Task Generation Model

After each step, new computational tasks are generated for each UE. The task sizes are randomly determined within a specific range:

```python
# From DDPG implementation
self.task_list = np.random.randint(2621440, 3145729, self.M)  # Random tasks ~2.5-3 Mbits
```

Different task size ranges are commented in the code, allowing for experiments with different computational loads:
- 1.5-2 Mbits: `np.random.randint(1572864, 2097153, self.M)`
- 2-2.5 Mbits: `np.random.randint(2097152, 2621441, self.M)`
- 2.5-3 Mbits: `np.random.randint(2621440, 3145729, self.M)`
- 3-3.5 Mbits: `np.random.randint(3145728, 3670017, self.M)`
- 3.5-4 Mbits: `np.random.randint(3670016, 4194305, self.M)`

Additionally, the blockage status of each UE is randomly regenerated after each step:

```python
self.block_flag_list = np.random.randint(0, 2, self.M)  # 4 UEs, UE blockage situation
```

Sources: [DDPG/UAV_env.py:65-72](), [Actor Critc/UAV_env.py:74-80](), [DQN/UAV_env.py:76-83]()

## Termination Conditions

The environment episode terminates under the following conditions:

1. **All tasks completed**: When `sum_task_size` becomes zero, indicating all computational tasks have been processed.
   ```python
   if self.sum_task_size == 0:  # All computation tasks completed
       is_terminal = True
       reward = 0
   ```

2. **Battery depletion**: While not explicitly marked as a terminal condition in the code, the environment will effectively terminate useful operation when the UAV's battery is depleted, as it will force the offloading ratio to 0 (fully local computation).

Sources: [DDPG/UAV_env.py:129-131](), [Actor Critc/UAV_env.py:126-132](), [DQN/UAV_env.py:123-125]()

## Related Components

For more information about how this environment is used with reinforcement learning algorithms, see:
- [DDPG (Deep Deterministic Policy Gradient)](#3.1)
- [DQN (Deep Q-Network)](#3.2)
- [Actor-Critic](#3.3)

For details about the communication model between UAV and UEs, see:
- [UAV-UE Communication Model](#2.1)

---

# Page: UAV-UE Communication Model

# UAV-UE Communication Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG/DDPG_without_behavior_noise/UAV_env.py](DDPG/DDPG_without_behavior_noise/UAV_env.py)
- [DDPG/UAV_env.py](DDPG/UAV_env.py)
- [DQN/UAV_env.py](DQN/UAV_env.py)

</details>



## 1. Introduction

This document details the communication model between Unmanned Aerial Vehicles (UAVs) and User Equipment (UEs) in the UAV-DDPG system. This model defines how UAVs and ground users communicate, including channel characteristics, transmission rates, delay calculations, and energy consumption metrics. The communication model serves as a foundation for the computation offloading optimization performed by the reinforcement learning algorithms described in [Reinforcement Learning Algorithms](#3).

Sources: [DDPG/UAV_env.py:7-48](), [DQN/UAV_env.py:7-48]()

## 2. System Overview

The UAV-UE communication system consists of a UAV equipped with edge computing capabilities that provides computational services to multiple ground UEs. Each UE generates computational tasks that can be processed locally or offloaded to the UAV for processing, depending on channel conditions, UAV position, and energy constraints.

```mermaid
graph TD
    subgraph "UAV-UE Communication System"
        UAV["UAV (Flying Edge Server)"]
        UE1["UE 1"]
        UE2["UE 2"]
        UE3["UE 3"]
        UE4["UE 4"]
        
        UE1 -->|"Uplink (Task Offloading)"| UAV
        UE2 -->|"Uplink (Task Offloading)"| UAV
        UE3 -->|"Uplink (Task Offloading)"| UAV
        UE4 -->|"Uplink (Task Offloading)"| UAV
        
        linkCM["Channel Models:
        - LOS/NLOS
        - Path Loss
        - Bandwidth
        - Transmit Power"]
        
        linkCM --- UE1
        linkCM --- UE2
        linkCM --- UE3
        linkCM --- UE4
    end
```

Sources: [DDPG/UAV_env.py:7-48](), [DQN/UAV_env.py:7-48]()

## 3. Channel Models

The communication between UAV and UEs is modeled using wireless channel models that account for different propagation conditions.

### 3.1 Line-of-Sight (LOS) and Non-Line-of-Sight (NLOS) Conditions

The system models both LOS and NLOS channel conditions between the UAV and UEs:

- Each UE's channel condition is represented by a `block_flag` value:
  - `block_flag = 0`: LOS condition (no obstruction)
  - `block_flag = 1`: NLOS condition (signal obstructed)

- Different noise power levels are defined for each condition:
  - LOS noise power (`p_noisy_los`): 10^(-13) W (-100 dBm)
  - NLOS noise power (`p_noisy_nlos`): 10^(-11) W (-80 dBm)

The `block_flag_list` array stores the LOS/NLOS condition for each UE and is randomly updated in each step.

Sources: [DDPG/UAV_env.py:13-14](), [DDPG/UAV_env.py:34](), [DDPG/UAV_env.py:72](), [DDPG/UAV_env.py:189-192]()

### 3.2 Path Loss Model

The channel gain between the UAV and a UE is calculated using a free-space path loss model:

```
g_uav_ue = alpha0 / dist_uav_ue^2
```

Where:
- `alpha0`: Reference channel gain at 1m distance (typically set to 10^(-5) or 0.001)
- `dist_uav_ue`: 3D distance between UAV and UE, calculated as:
  ```
  dist_uav_ue = sqrt((x_uav - x_ue)^2 + (y_uav - y_ue)^2 + height^2)
  ```

Sources: [DDPG/UAV_env.py:22](), [DDPG/UAV_env.py:184-192]()

## 4. Communication Rate and Delay

### 4.1 Transmission Rate Calculation

The uplink transmission rate is calculated using the Shannon-Hartley theorem:

```
trans_rate = B * log2(1 + (p_uplink * g_uav_ue) / p_noise)
```

Where:
- `B`: Channel bandwidth (default: 1 MHz)
- `p_uplink`: UE transmission power (0.1 W)
- `g_uav_ue`: Channel gain between UAV and UE
- `p_noise`: Noise power (depends on LOS/NLOS condition)

Sources: [DDPG/UAV_env.py:12](), [DDPG/UAV_env.py:21](), [DDPG/UAV_env.py:193]()

### 4.2 Delay Components

The total delay for processing a task consists of three components:

1. **Transmission Delay (`t_tr`)**: Time to transmit the offloaded portion of the task to the UAV
   ```
   t_tr = offloading_ratio * task_size / trans_rate
   ```

2. **Edge Computation Delay (`t_edge_com`)**: Time for the UAV to process the offloaded portion
   ```
   t_edge_com = offloading_ratio * task_size / (f_uav / s)
   ```

3. **Local Computation Delay (`t_local_com`)**: Time for the UE to process its portion locally
   ```
   t_local_com = (1 - offloading_ratio) * task_size / (f_ue / s)
   ```

The total processing delay is determined by the maximum of the edge and local processing paths:
```
total_delay = max(t_tr + t_edge_com, t_local_com)
```

This accounts for the parallel processing nature of the system, where the UE can compute locally while the UAV processes the offloaded portion.

Sources: [DDPG/UAV_env.py:194-199]()

```mermaid
flowchart LR
    subgraph "Delay Calculation Process"
        Task["Task (size in bits)"] --> Split["Split Task"]
        Split --> Local["Local Processing"]
        Split --> Offload["Offloaded Portion"]
        
        Offload --> Trans["Transmission Delay (t_tr)"]
        Trans --> EdgeComp["Edge Computation (t_edge_com)"]
        
        Local --> LocalComp["Local Computation (t_local_com)"]
        
        EdgeComp --> MaxDelay["Total Delay = max(t_tr + t_edge_com, t_local_com)"]
        LocalComp --> MaxDelay
    end
```

Sources: [DDPG/UAV_env.py:194-199](), [DDPG/UAV_env.py:com_delay]()

## 5. Energy Consumption Model

The system models energy consumption for both UAV flight and computation.

### 5.1 UAV Flight Energy

The energy consumption for UAV flight is modeled as:

```
e_fly = (dis_fly / t_fly)^2 * m_uav * t_fly * 0.5
```

Where:
- `dis_fly`: Flight distance (m)
- `t_fly`: Flight time (s)
- `m_uav`: UAV mass (9.65 kg)

This model follows the energy consumption equations from literature on UAV-mounted cloudlets.

Sources: [DDPG/UAV_env.py:115-117]()

### 5.2 UAV Computation Energy

The energy consumed by the UAV for computation is:

```
e_server = r * f_uav^3 * t_server
```

Where:
- `r`: Chip architecture coefficient (10^(-27))
- `f_uav`: UAV CPU frequency (1.2 GHz)
- `t_server`: Computation time on the UAV

Sources: [DDPG/UAV_env.py:126-127]()

### 5.3 Energy Constraints

The UAV has a limited battery capacity (`e_battery_uav`, initially 500 kJ), which constrains its operation. During each step, the UAV's remaining energy is updated as:

```
e_battery_uav = e_battery_uav - e_fly - e_server
```

If the UAV's remaining energy is insufficient for either flight or computation, the system adjusts by:
1. Setting the offloading ratio to 0 (all computation done locally)
2. Keeping the UAV in its current position

Sources: [DDPG/UAV_env.py:30](), [DDPG/UAV_env.py:144-150](), [DDPG/UAV_env.py:155]()

## 6. Computation Task Model

### 6.1 Task Characteristics

Computational tasks are characterized by:
- Task size in bits (typically in the range of 2-3 Mbits per UE)
- For each time step, UEs are assigned random task sizes

The system aims to complete a predefined total task size (default: 100 MB) across all UEs.

Sources: [DDPG/UAV_env.py:9](), [DDPG/UAV_env.py:36-37](), [DDPG/UAV_env.py:66-71]()

### 6.2 Computation Capacity

The computation capacity is defined by:
- UE CPU frequency (`f_ue`): 200-600 MHz (varies across implementations)
- UAV CPU frequency (`f_uav`): 1.2 GHz
- CPU cycles per bit (`s`): 1000 cycles/bit

Sources: [DDPG/UAV_env.py:17-18](), [DDPG/UAV_env.py:20]()

```mermaid
graph TD
    subgraph "Task Processing Model"
        Task["Computational Task"] --> Split["Task Split"]
        
        Split --> Local["Local Processing"]
        Split --> Offload["Offloaded Processing"]
        
        Local --> UE_CPU["UE CPU (f_ue: 200-600 MHz)"]
        Offload --> Channel["Wireless Channel"]
        Channel --> UAV_CPU["UAV CPU (f_uav: 1.2 GHz)"]
        
        UE_CPU --> LocalDelay["Local Delay"]
        UAV_CPU --> EdgeDelay["Edge Delay"]
        Channel --> TransDelay["Transmission Delay"]
        
        TransDelay --> TotalEdgeDelay["Total Edge Path Delay"]
        EdgeDelay --> TotalEdgeDelay
        
        LocalDelay --> TotalDelay["Total Delay (max)"]
        TotalEdgeDelay --> TotalDelay
    end
```

Sources: [DDPG/UAV_env.py:17-18](), [DDPG/UAV_env.py:194-199]()

## 7. Integrated Communication Process

The entire communication and computation process between the UAV and UEs follows these steps:

1. **UE Selection**: The UAV selects a UE to serve based on the action from the reinforcement learning agent
2. **UAV Movement**: The UAV flies to a new position determined by the action
3. **Task Offloading**: The selected UE offloads a portion of its task to the UAV based on the offloading ratio
4. **Communication and Computation**: 
   - The offloaded portion is transmitted to the UAV
   - The UAV processes the offloaded portion
   - The UE processes its local portion
5. **Delay and Energy Calculation**: The system calculates the total delay and energy consumption
6. **State Update**: The environment state is updated for the next step

Sources: [DDPG/UAV_env.py:93-161]()

```mermaid
sequenceDiagram
    participant RL as "RL Agent"
    participant UAV as "UAV"
    participant UE as "Selected UE"
    
    RL->>UAV: Action (UE ID, flight angle/distance, offloading ratio)
    UAV->>UAV: Update position
    UAV->>UAV: Check energy constraints
    UAV->>UE: Selected for service
    UE->>UE: Divide task based on offloading ratio
    UE->>UAV: Transmit offloaded portion
    
    par Processing in parallel
        UAV->>UAV: Process offloaded portion
        UE->>UE: Process local portion
    end
    
    UAV->>RL: Return state, reward (negative delay)
    
    Note over UAV,UE: Environment updates for next step
```

Sources: [DDPG/UAV_env.py:93-161](), [DDPG/UAV_env.py:184-199]()

## 8. Parameter Summary

This table summarizes the key parameters of the UAV-UE communication model:

| Parameter | Description | Default Value | Code Reference |
|-----------|-------------|---------------|---------------|
| `height` | UAV flight height | 100 m | `UAVEnv.height` |
| `B` | Channel bandwidth | 1 MHz | `UAVEnv.B` |
| `p_noisy_los` | Noise power (LOS) | 10^(-13) W (-100 dBm) | `UAVEnv.p_noisy_los` |
| `p_noisy_nlos` | Noise power (NLOS) | 10^(-11) W (-80 dBm) | `UAVEnv.p_noisy_nlos` |
| `p_uplink` | UE transmission power | 0.1 W | `UAVEnv.p_uplink` |
| `alpha0` | Reference channel gain at 1m | 10^(-5) to 0.001 | `UAVEnv.alpha0` |
| `f_ue` | UE CPU frequency | 200-600 MHz | `UAVEnv.f_ue` |
| `f_uav` | UAV CPU frequency | 1.2 GHz | `UAVEnv.f_uav` |
| `s` | CPU cycles per bit | 1000 cycles/bit | `UAVEnv.s` |
| `flight_speed` | UAV flight speed | 50 m/s | `UAVEnv.flight_speed` |
| `e_battery_uav` | UAV battery capacity | 500 kJ | `UAVEnv.e_battery_uav` |
| `M` | Number of UEs | 4 | `UAVEnv.M` |

Sources: [DDPG/UAV_env.py:7-30](), [DQN/UAV_env.py:7-30]()

## 9. Implementation Details

The UAV-UE communication model is implemented primarily in the `com_delay` method of the `UAVEnv` class. This method calculates the delay for communication and computation based on the current positions of the UAV and UE, the offloading ratio, task size, and channel conditions.

```python
# Simplified representation of the com_delay method
def com_delay(self, loc_ue, loc_uav, offloading_ratio, task_size, block_flag):
    # Calculate 3D distance
    dist_uav_ue = sqrt(dx^2 + dy^2 + dh^2)
    
    # Select noise power based on LOS/NLOS condition
    p_noise = p_noisy_los (or p_noisy_nlos if block_flag == 1)
    
    # Calculate channel gain
    g_uav_ue = alpha0 / dist_uav_ue^2
    
    # Calculate transmission rate
    trans_rate = B * log2(1 + p_uplink * g_uav_ue / p_noise)
    
    # Calculate delays
    t_tr = offloading_ratio * task_size / trans_rate
    t_edge_com = offloading_ratio * task_size / (f_uav / s)
    t_local_com = (1 - offloading_ratio) * task_size / (f_ue / s)
    
    # Return total delay
    return max(t_tr + t_edge_com, t_local_com)
```

Sources: [DDPG/UAV_env.py:184-199]()

The communication model interacts with the reinforcement learning environment through the `step` method, which processes actions, calculates rewards (negative of the delay), and updates the system state.

Sources: [DDPG/UAV_env.py:93-161]()

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Actor Critc/ac_algo.py](Actor Critc/ac_algo.py)
- [DDPG/ddpg_algo.py](DDPG/ddpg_algo.py)
- [DQN/dqn_algo.py](DQN/dqn_algo.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the reinforcement learning (RL) algorithms implemented in the UAV-DDPG repository. The repository focuses on computation offloading optimization for UAV-assisted Mobile Edge Computing systems using various RL approaches. This page covers the general architecture and implementation details of three key algorithms:

1. Deep Deterministic Policy Gradient (DDPG)
2. Deep Q-Network (DQN)
3. Actor-Critic (AC)

For information about the UAV environment model used with these algorithms, see [UAV Environment](#2). For details on state normalization techniques used across implementations, see [State Normalization](#4).

## Overview of Reinforcement Learning Algorithms

The UAV-DDPG repository implements reinforcement learning algorithms to solve the computation offloading optimization problem, which involves determining optimal user equipment (UE) selection, task offloading ratios, and UAV flight parameters to minimize processing delay.

```mermaid
flowchart TB
    subgraph "Reinforcement Learning Framework"
        UAVEnv["UAVEnv Class"]
        Agent["RL Agent"]
        SN["StateNormalization"]
        
        UAVEnv -- "State" --> SN
        SN -- "Normalized State" --> Agent
        Agent -- "Action" --> UAVEnv
        UAVEnv -- "Reward" --> Agent
    end
    
    subgraph "Algorithm Implementations"
        Agent --- DDPG["DDPG Class"]
        Agent --- DQN["DeepQNetwork Class"]
        Agent --- AC["Actor & Critic Classes"]
    end
```

Sources: [DDPG/ddpg_algo.py](), [DQN/dqn_algo.py](), [Actor Critc/ac_algo.py]()

### Common Architecture and Components

All three algorithm implementations share a similar structure for interacting with the UAV environment:

```mermaid
flowchart LR
    subgraph "UAV Environment"
        UAVEnv["UAVEnv Class"]
    end
    
    subgraph "Preprocessing"
        StateNorm["StateNormalization Class"]
    end
    
    subgraph "Training Process"
        Memory["Experience Replay"]
        NNs["Neural Networks"]
        Learning["Learning Process"]
    end
    
    UAVEnv -- "s, r, is_terminal" --> StateNorm
    StateNorm -- "Normalized State" --> NNs
    NNs -- "a" --> UAVEnv
    UAVEnv -- "s, a, r, s'" --> Memory
    Memory -- "Batch Samples" --> Learning
    Learning -- "Update Weights" --> NNs
```

Sources: [DDPG/ddpg_algo.py:61-147](), [DQN/dqn_algo.py:24-167](), [Actor Critc/ac_algo.py:20-158]()

## Deep Deterministic Policy Gradient (DDPG)

DDPG is the primary algorithm in this repository, specially designed to handle the continuous action space required for UAV control and offloading optimization.

### DDPG Architecture

```mermaid
classDiagram
    class DDPG {
        +memory
        +pointer
        +sess
        +a_dim
        +s_dim
        +a_bound
        +choose_action()
        +learn()
        +store_transition()
        -_build_a()
        -_build_c()
    }
    
    class ActorNetwork {
        +s [Input]
        +a [Output]
        +400 units [Layer 1]
        +300 units [Layer 2]
        +10 units [Layer 3]
        +tanh activation
    }
    
    class CriticNetwork {
        +s, a [Input]
        +q [Output]
        +400 units [Layer 1]
        +300 units [Layer 2]
        +10 units [Layer 3]
    }
    
    DDPG -- ActorNetwork : Creates
    DDPG -- CriticNetwork : Creates
```

Sources: [DDPG/ddpg_algo.py:63-146]()

### DDPG Data Flow

The DDPG algorithm follows a specific data flow pattern for training:

```mermaid
flowchart TD
    S["Raw State"] --> SN["State Normalization"]
    SN --> NS["Normalized State"]
    NS --> AN["Actor Network"]
    NS --> CN["Critic Network"]
    
    AN --> A["Action"]
    A --> EN["Exploration Noise"]
    EN --> FA["Final Action"]
    
    FA --> ENV["UAV Environment"]
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    
    NS2 --> SN2["State Normalization"]
    SN2 --> NNS["Normalized Next State"]
    
    subgraph "Experience Replay"
        NS & A & R & NNS --> ER["Memory Buffer"]
        ER --> B["Batch Samples"]
    end
    
    subgraph "Target Networks"
        B --> TAN["Target Actor Network"]
        B --> TCN["Target Critic Network"]
    end
    
    TAN & TCN --> TD["TD Error Calculation"]
    TD --> CU["Critic Update"]
    CU --> CN
    
    B & CN --> PG["Policy Gradient"]
    PG --> AU["Actor Update"]
    AU --> AN
    
    CN -- "Soft Update" --> TCN
    AN -- "Soft Update" --> TAN
```

Sources: [DDPG/ddpg_algo.py:89-120]()

### Key DDPG Implementation Details

The DDPG implementation has the following key components:

1. **Neural Network Architecture**:
   - Actor Network: 400 → 300 → 10 → action_dim units
   - Critic Network: 400 → 300 → 10 → 1 units

2. **Hyperparameters**:
   - Learning rates: Actor (0.001), Critic (0.002)
   - Discount factor (GAMMA): 0.001
   - Soft update parameter (TAU): 0.01
   - Replay buffer size: 10000
   - Batch size: 64

3. **Exploration Strategy**:
   - Gaussian noise added to actions
   - Noise variance: 0.01

Sources: [DDPG/ddpg_algo.py:21-36](), [DDPG/ddpg_algo.py:129-146]()

## Deep Q-Network (DQN)

DQN is implemented to handle discrete action spaces in the UAV environment.

### DQN Architecture

```mermaid
classDiagram
    class DeepQNetwork {
        +n_actions
        +n_features
        +lr
        +gamma
        +epsilon_max
        +replace_target_iter
        +memory_size
        +batch_size
        +epsilon
        +choose_action()
        +learn()
        +store_transition()
        -_build_net()
    }
    
    class EvalNetwork {
        +s [Input]
        +q_eval [Output]
        +100 units [Layer 1]
        +20 units [Layer 2]
        +softmax activation
    }
    
    class TargetNetwork {
        +s_ [Input]
        +q_next [Output]
        +100 units [Layer 1]
        +20 units [Layer 2]
        +softmax activation
    }
    
    DeepQNetwork -- EvalNetwork : Creates
    DeepQNetwork -- TargetNetwork : Creates
```

Sources: [DQN/dqn_algo.py:24-119]()

### DQN Data Flow

```mermaid
flowchart TD
    S["Raw State"] --> SN["State Normalization"]
    SN --> NS["Normalized State"]
    
    subgraph "Action Selection"
        NS --> EP{"Epsilon Greedy"}
        EP -- "Exploit" --> QVAL["Q-Value Calculation"]
        EP -- "Explore" --> RAND["Random Action"]
        QVAL --> AMAX["argmax(Q)"]
        AMAX --> ACT["Selected Action"]
        RAND --> ACT
    end
    
    ACT --> ENV["UAV Environment"]
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    NS2 --> SN2["State Normalization"]
    SN2 --> NNS["Normalized Next State"]
    
    subgraph "Experience Replay"
        NS & ACT & R & NNS --> ER["Memory Buffer"]
        ER --> B["Batch Samples"]
    end
    
    B --> EVAL["Evaluation Network"]
    B --> TARG["Target Network"]
    
    TARG --> QNEXT["max(Q_next)"]
    R & QNEXT --> QT["Q-Target = r + γ·max(Q_next)"]
    QT & EVAL --> TD["TD Error"]
    TD --> UP["Network Update"]
    
    subgraph "Periodic Update"
        UP --> CNT["Counter"]
        CNT --> RPC["Replace Target Network"]
        RPC --> TARG
    end
```

Sources: [DQN/dqn_algo.py:120-167]()

### Key DQN Implementation Details

The DQN implementation has the following key components:

1. **Neural Network Architecture**:
   - Evaluation Network: 100 → 20 → n_actions units
   - Target Network: 100 → 20 → n_actions units

2. **Hyperparameters**:
   - Learning rate: 0.1
   - Discount factor (gamma): 0.001
   - Exploration rate (epsilon): 0.99
   - Target network update frequency: 200 steps
   - Replay buffer size: 10000
   - Batch size: 64

3. **Exploration Strategy**:
   - Epsilon-greedy policy with fixed epsilon value

Sources: [DQN/dqn_algo.py:19-36](), [DQN/dqn_algo.py:77-106]()

## Actor-Critic

The Actor-Critic algorithm is implemented with separate Actor and Critic classes.

### Actor-Critic Architecture

```mermaid
classDiagram
    class Actor {
        +sess
        +s
        +a
        +td_error
        +learn()
        +choose_action()
    }
    
    class Critic {
        +sess
        +s
        +v_
        +r
        +learn()
    }
    
    class ActorNetwork {
        +s [Input]
        +a [Output]
        +400 units [Layer 1]
        +10 units [Layer 2]
        +tanh activation
    }
    
    class CriticNetwork {
        +s [Input]
        +v [Output]
        +400 units [Layer 1]
        +10 units [Layer 2]
    }
    
    Actor -- ActorNetwork : Creates
    Critic -- CriticNetwork : Creates
```

Sources: [Actor Critc/ac_algo.py:20-158]()

### Actor-Critic Data Flow

```mermaid
flowchart TD
    S["Raw State"] --> SN["State Normalization"]
    SN --> NS["Normalized State"]
    
    NS --> AN["Actor Network"]
    AN --> MU["Mean (μ)"]
    AN --> SIGMA["Standard Deviation (σ)"]
    
    MU & SIGMA --> DIST["Normal Distribution"]
    DIST --> A["Action"]
    A --> ENV["UAV Environment"]
    
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    NS2 --> SN2["State Normalization"]
    SN2 --> NNS["Normalized Next State"]
    
    NNS --> CN2["Critic Network"]
    CN2 --> V2["V(s')"]
    
    NS --> CN["Critic Network"]
    CN --> V["V(s)"]
    
    R & V2 --> TD["TD Error = r + γ·V(s') - V(s)"]
    
    TD --> CU["Critic Update"]
    CU --> CN
    
    TD & A --> AU["Actor Update"]
    AU --> AN
```

Sources: [Actor Critc/ac_algo.py:94-106](), [Actor Critc/ac_algo.py:154-205]()

### Key Actor-Critic Implementation Details

The Actor-Critic implementation has the following key components:

1. **Neural Network Architecture**:
   - Actor Network: 400 → 10 → action_dim units (mean and std outputs)
   - Critic Network: 400 → 10 → 1 units

2. **Hyperparameters**:
   - Learning rates: Actor (0.001), Critic (0.01)
   - Discount factor (GAMMA): 0.001

3. **Action Sampling**:
   - Normal distribution parameterized by mean and standard deviation
   - Actions clipped to action bounds
   - Entropy regularization (0.01) to encourage exploration

Sources: [Actor Critc/ac_algo.py:52-83](), [Actor Critc/ac_algo.py:139-146](), [Actor Critc/ac_algo.py:161-164]()

## Algorithm Comparison

The following table compares the key features of the three reinforcement learning algorithms implemented in the repository:

| Feature | DDPG | DQN | Actor-Critic |
|---------|------|-----|-------------|
| Action Space | Continuous | Discrete | Continuous |
| State Space | Continuous | Continuous | Continuous |
| Network Architecture | Actor: 400→300→10→a_dim<br>Critic: 400→300→10→1 | Eval & Target: 100→20→n_actions | Actor: 400→10→a_dim<br>Critic: 400→10→1 |
| Experience Replay | Yes (10000) | Yes (10000) | No |
| Target Networks | Yes (soft update) | Yes (hard update) | No |
| Exploration Strategy | Gaussian noise | Epsilon-greedy | Normal distribution sampling |
| Learning Rate | Actor: 0.001<br>Critic: 0.002 | 0.1 | Actor: 0.001<br>Critic: 0.01 |
| Discount Factor | 0.001 | 0.001 | 0.001 |

Sources: [DDPG/ddpg_algo.py:21-36](), [DQN/dqn_algo.py:19-36](), [Actor Critc/ac_algo.py:161-164]()

## Training Process

The training process for all three algorithms follows a similar pattern:

```mermaid
flowchart LR
    subgraph "Environment Reset"
        RESET["env.reset()"]
    end
    
    subgraph "Episode Loop"
        STEP["Step Environment"]
        STORE["Store Experience"]
        LEARN["Algorithm Learning"]
        UPDATE["Update State"]
    end
    
    RESET --> STEP
    STEP --> STORE
    STORE --> LEARN
    LEARN --> UPDATE
    UPDATE --> STEP
```

Sources: [DDPG/ddpg_algo.py:166-199](), [DQN/dqn_algo.py:182-219](), [Actor Critc/ac_algo.py:186-206]()

### Training Hyperparameters

| Algorithm | Maximum Episodes | Steps per Episode | Stopping Criteria |
|-----------|------------------|-------------------|-------------------|
| DDPG | 1000 | env.slot_num | Max steps or terminal state |
| DQN | 1000 | env.slot_num | Max steps or terminal state |
| Actor-Critic | 1000 | env.slot_num | Max steps or terminal state |

Sources: [DDPG/ddpg_algo.py:22-23](), [DQN/dqn_algo.py:19](), [Actor Critc/ac_algo.py:162]()

## Integration with UAV Environment

All three algorithms interact with the UAV environment through the `UAVEnv` class and use state normalization through the `StateNormalization` class.

```mermaid
classDiagram
    class UAVEnv {
        +state_dim
        +action_dim
        +action_bound
        +slot_num
        +reset()
        +step()
    }
    
    class StateNormalization {
        +state_normal()
    }
    
    class DDPG {
        +choose_action()
        +learn()
        +store_transition()
    }
    
    class DeepQNetwork {
        +choose_action()
        +learn()
        +store_transition()
    }
    
    class Actor {
        +choose_action()
        +learn()
    }
    
    class Critic {
        +learn()
    }
    
    DDPG --> UAVEnv : interacts with
    DDPG --> StateNormalization : uses
    
    DeepQNetwork --> UAVEnv : interacts with
    DeepQNetwork --> StateNormalization : uses
    
    Actor --> UAVEnv : interacts with
    Critic --> UAVEnv : interacts with
    Actor --> StateNormalization : uses
    Critic --> StateNormalization : uses
```

Sources: [DDPG/ddpg_algo.py:165-173](), [DQN/dqn_algo.py:172-173](), [Actor Critc/ac_algo.py:168-169]()

For more detailed information about the specific implementations, please refer to the corresponding algorithm wiki pages:
- [DDPG (Deep Deterministic Policy Gradient)](#3.1)
- [DQN (Deep Q-Network)](#3.2)
- [Actor-Critic](#3.3)

---

# Page: DDPG (Deep Deterministic Policy Gradient)

# DDPG (Deep Deterministic Policy Gradient)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG/UAV_env.py](DDPG/UAV_env.py)
- [DDPG/ddpg_algo.py](DDPG/ddpg_algo.py)
- [README.md](README.md)

</details>



This document explains the Deep Deterministic Policy Gradient (DDPG) algorithm implementation in the UAV-DDPG repository. DDPG is the primary reinforcement learning algorithm used for optimizing computation offloading decisions in the UAV-assisted Mobile Edge Computing system. For information about other algorithms like DQN or Actor-Critic, see [Reinforcement Learning Algorithms](#3).

## 1. Overview

DDPG is a policy gradient algorithm that combines concepts from Deep Q-Networks (DQN) and Actor-Critic methods. It is specifically designed to handle continuous action spaces, making it ideal for the UAV control and offloading optimization problem where actions include continuous values such as flight angles, distances, and offloading ratios.

In this implementation, DDPG is used to learn an optimal policy for:
- Selecting which User Equipment (UE) to serve
- Determining UAV flight angle and distance
- Deciding the computation offloading ratio for tasks

The goal is to minimize the maximum processing delay while managing energy consumption constraints.

Sources: [DDPG/ddpg_algo.py:1-12](), [README.md:3-5]()

## 2. DDPG Architecture

The DDPG implementation follows an actor-critic architecture with four neural networks working together:

```mermaid
flowchart TD
    subgraph "DDPG Architecture"
        A["Actor Network"] --> |"Generates actions"| C["Critic Network"]
        C --> |"Evaluates actions"| TD["TD Error"]
        TD --> A
        A --> |"Soft Update"| TA["Target Actor Network"]
        C --> |"Soft Update"| TC["Target Critic Network"]
        TA --> |"Target actions"| TC
        TC --> |"Target Q-values"| TD
    end
```

Key components:
- **Actor Network**: Maps states to deterministic actions
- **Critic Network**: Estimates Q-values for state-action pairs
- **Target Networks**: Slowly updated copies of the actor and critic for training stability
- **Experience Replay**: Stores and randomly samples transitions for learning

Sources: [DDPG/ddpg_algo.py:63-147]()

## 3. Neural Network Implementation

The DDPG implementation uses deep neural networks for both the actor and critic components:

```mermaid
flowchart LR
    subgraph "Actor Network"
        SI["State Input"] --> L1A["Dense Layer (400, ReLU6)"]
        L1A --> L2A["Dense Layer (300, ReLU6)"]
        L2A --> L3A["Dense Layer (10, ReLU)"]
        L3A --> OA["Output Layer (tanh)"] 
        OA --> SA["Scaled Actions"]
    end
    
    subgraph "Critic Network"
        S["State Input"] --> W1S["State Weights"]
        A["Action Input"] --> W1A["Action Weights"]
        W1S --> ADD(("+"))
        W1A --> ADD
        ADD --> L1C["ReLU6"]
        L1C --> L2C["Dense Layer (300, ReLU6)"]
        L2C --> L3C["Dense Layer (10, ReLU)"]
        L3C --> OC["Output Layer (Q-value)"]
    end
```

### Actor Network
The actor network takes normalized states as input and outputs actions in the range [-1, 1], which are then scaled to the appropriate action bounds:

| Layer | Size | Activation | Purpose |
|-------|------|------------|---------|
| Input | s_dim | - | State input |
| Dense 1 | 400 | ReLU6 | Feature extraction |
| Dense 2 | 300 | ReLU6 | Feature processing |
| Dense 3 | 10 | ReLU | Action refinement |
| Output | a_dim | tanh | Action output ([-1, 1]) |

### Critic Network
The critic network takes both states and actions as input and outputs a Q-value estimation:

| Layer | Size | Activation | Purpose |
|-------|------|------------|---------|
| Input (state) | s_dim | - | State input |
| Input (action) | a_dim | - | Action input |
| Dense 1 | 400 | ReLU6 | Combined feature extraction |
| Dense 2 | 300 | ReLU6 | Feature processing |
| Dense 3 | 10 | ReLU | Value refinement |
| Output | 1 | Linear | Q-value |

Sources: [DDPG/ddpg_algo.py:129-146]()

## 4. Learning Process

The DDPG learning process involves several key steps:

```mermaid
flowchart TD
    S["State"] --> |"Normalized"| AN["Actor Network"]
    AN --> A["Action"]
    A --> |"Add exploration noise"| NA["Noisy Action"]
    NA --> ENV["UAV Environment"]
    ENV --> |"Execute action"| R["Reward"]
    ENV --> |"Next state"| NS["Next State"]
    S & A & R & NS --> |"Store"| MEM["Experience Replay Memory"]
    MEM --> |"Sample batch"| BATCH["Batch of transitions"]
    BATCH --> LEARN["Learning Process"]
    LEARN --> |"Update"| AN
    LEARN --> |"Update"| CN["Critic Network"]
    LEARN --> |"Soft update"| TAN["Target Actor"]
    LEARN --> |"Soft update"| TCN["Target Critic"]
```

### Training Algorithm

1. **Initialization**:
   - Initialize actor and critic networks with random weights
   - Create target networks as copies of the original networks
   - Initialize replay buffer

2. **For each episode**:
   - Reset the environment and get initial state
   - For each step:
     - Select action using current policy with added exploration noise
     - Execute action and observe reward and next state
     - Store transition (s, a, r, s') in replay buffer
     - Sample random minibatch of transitions from replay buffer
     - Update critic by minimizing TD error
     - Update actor using policy gradient
     - Soft update target networks

3. **Exploration Strategy**:
   - Gaussian noise is added to the action for exploration
   - The noise variance can be decreased over time

Sources: [DDPG/ddpg_algo.py:149-208]()

## 5. Key Components

### Memory Replay Buffer

The replay buffer stores transitions (state, action, reward, next state) for batch learning:

```python
self.memory = np.zeros((MEMORY_CAPACITY, s_dim * 2 + a_dim + 1), dtype=np.float32)
```

The buffer is used to:
- Store transitions for experience replay
- Randomly sample batches during learning
- Break correlations between consecutive samples

### State Normalization

State normalization is used to improve training stability:

```mermaid
flowchart LR
    RS["Raw State"] --> SN["State Normalization"]
    SN --> NS["Normalized State"]
    NS --> DDPG["DDPG Algorithm"]
```

The state normalization process takes the environment state and scales it to a standard range, making it easier for the neural networks to learn.

Sources: [DDPG/ddpg_algo.py:122-127](), [DDPG/ddpg_algo.py:165]()

## 6. Integration with UAV Environment

### State and Action Space

The DDPG algorithm interacts with the UAV environment through state observations and action selections:

| Component | Dimension | Description |
|-----------|-----------|-------------|
| State Space | 4 + M*4 | UAV battery, UAV location, remaining task size, UE locations, UE task sizes, UE blockage flags |
| Action Space | 4 | UE selection, flight angle, flight distance, offloading ratio |

Where M is the number of UEs (4 in the current implementation).

### Action Processing

Actions generated by the actor network are processed before being applied to the environment:

1. The raw output is in range [-1, 1] (tanh activation)
2. These values are transformed to [0, 1] for proper scaling
3. The first action component determines which UE to serve
4. The second component determines flight angle (0 to 2π)
5. The third component determines flight distance
6. The fourth component determines the offloading ratio

Sources: [DDPG/UAV_env.py:46-47](), [DDPG/UAV_env.py:98-112]()

## 7. Hyperparameters

The DDPG implementation uses several important hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| Learning rate (actor) | 0.001 | Learning rate for actor network |
| Learning rate (critic) | 0.002 | Learning rate for critic network |
| Discount factor (γ) | 0.001 | Reward discount factor |
| Soft replacement (τ) | 0.01 | Target network update rate |
| Memory capacity | 10000 | Size of replay buffer |
| Batch size | 64 | Number of samples in each learning batch |
| Exploration variance | 0.01 | Initial variance for exploration noise |

These hyperparameters can be adjusted to optimize the performance of the algorithm for specific scenarios.

Sources: [DDPG/ddpg_algo.py:22-36]()

## 8. Data Flow

The complete data flow of the DDPG algorithm in the UAV-DDPG system is as follows:

```mermaid
flowchart TD
    subgraph "DDPG Algorithm Workflow"
        S["State"] --> SN["State Normalization"]
        SN --> NormS["Normalized State"]
        NormS --> A["Actor Network"]
        A --> Action["Action"]
        Action --> EN["Exploration Noise"]
        EN --> FA["Final Action"]
        FA --> ENV["UAV Environment"]
        ENV --> R["Reward"]
        ENV --> NS["Next State"]
        NS --> SN2["State Normalization"]
        SN2 --> NNS["Normalized Next State"]
        NormS & Action & R & NNS --> MEM["Replay Memory"]
        MEM --> |"Sample batch"| B["Batch"]
        B --> TAN["Target Actor"]
        TAN --> TA["Target Actions"]
        TA & B --> TCN["Target Critic"]
        TCN --> TQ["Target Q-values"]
        TQ & B --> TD["TD Error"]
        TD --> |"Update"| CN["Critic Network"]
        B & CN --> PG["Policy Gradient"]
        PG --> |"Update"| A
        A --> |"Soft update"| TAN
        CN --> |"Soft update"| TCN
    end
```

This flow illustrates how the algorithm:
1. Takes environment states and normalizes them
2. Generates actions through the actor network
3. Adds exploration noise for better exploration
4. Executes actions in the environment and observes results
5. Stores experiences and learns from them
6. Updates both actor and critic networks
7. Gradually updates target networks for stability

Sources: [DDPG/ddpg_algo.py:105-121](), [DDPG/ddpg_algo.py:165-198]()

## 9. Advantages for UAV-MEC Systems

DDPG provides several advantages for the UAV-assisted Mobile Edge Computing system:

1. **Continuous Action Control**: Allows precise control of UAV movement and offloading ratios
2. **Joint Optimization**: Simultaneously optimizes UE selection, flight control, and offloading decisions
3. **Adaptability**: Learns to adapt to dynamic environments with moving UEs and changing tasks
4. **Sample Efficiency**: Can learn from past experiences through replay memory

These advantages make DDPG particularly suitable for addressing the complex optimization problems in UAV-assisted MEC systems.

Sources: [README.md:3-5](), [DDPG/ddpg_algo.py:6-7]()

---

# Page: DDPG Variants

# DDPG Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG/DDPG_without_behavior_noise/ddpg_algo.py](DDPG/DDPG_without_behavior_noise/ddpg_algo.py)
- [DDPG/DDPG_without_state_normalization/ddpg_algo.py](DDPG/DDPG_without_state_normalization/ddpg_algo.py)
- [DDPG/ddpg_algo.py](DDPG/ddpg_algo.py)

</details>



## Overview

This document examines the different variants of Deep Deterministic Policy Gradient (DDPG) algorithm implemented in the UAV-DDPG repository. The repository contains three main DDPG implementations that differ in their use of exploration noise and state normalization techniques. For information about the basic DDPG implementation and its core architecture, see [DDPG (Deep Deterministic Policy Gradient)](#3.1).

Sources: [DDPG/ddpg_algo.py](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py]()

## Implemented Variants

The repository implements three DDPG variants:

1. **Standard DDPG**: Implements both exploration noise and state normalization
2. **DDPG without Behavior Noise**: Removes the exploration noise component
3. **DDPG without State Normalization**: Removes the state normalization component

The following table summarizes the key differences between these variants:

| Variant | File Path | Exploration Noise | State Normalization |
|---------|-----------|-------------------|---------------------|
| Standard DDPG | `DDPG/ddpg_algo.py` | Yes (`var = 0.01`) | Yes (via `StateNormalization` class) |
| Without Behavior Noise | `DDPG/DDPG_without_behavior_noise/ddpg_algo.py` | No (`var = 0`) | Yes (via `StateNormalization` class) |
| Without State Normalization | `DDPG/DDPG_without_state_normalization/ddpg_algo.py` | Yes (`var = 0.01`) | No (direct state input) |

Sources: [DDPG/ddpg_algo.py:162-165](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:162-165](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:162-165]()

## Variant Architectures

### Architecture Comparison

```mermaid
flowchart TD
    subgraph "Standard DDPG"
        S1["Raw State"] --> SN1["State Normalization"]
        SN1 --> AN1["Actor Network"]
        AN1 --> A1["Action"]
        A1 --> EN1["Exploration Noise\n(var = 0.01)"]
        EN1 --> FA1["Final Action"]
        FA1 --> ENV1["UAV Environment"]
    end
    
    subgraph "DDPG without Behavior Noise"
        S2["Raw State"] --> SN2["State Normalization"]
        SN2 --> AN2["Actor Network"]
        AN2 --> A2["Action"]
        A2 --> EN2["No Exploration Noise\n(var = 0)"]
        EN2 --> FA2["Final Action"]
        FA2 --> ENV2["UAV Environment"]
    end
    
    subgraph "DDPG without State Normalization"
        S3["Raw State"] --> AN3["Actor Network"]
        AN3 --> A3["Action"]
        A3 --> EN3["Exploration Noise\n(var = 0.01)"]
        EN3 --> FA3["Final Action"]
        FA3 --> ENV3["UAV Environment"]
    end
```

Sources: [DDPG/ddpg_algo.py:173-176](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:173-176](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:173-176]()

### Code Differences in Training Loop

```mermaid
flowchart LR
    subgraph "Standard DDPG"
        S1["Training Loop"] --> NS1["Normalize State\ns_normal.state_normal(s)"]
        NS1 --> CA1["Choose Action\nddpg.choose_action()"]
        CA1 --> AN1["Add Noise\nnp.random.normal(a, var)"]
        AN1 --> ST1["Store Transition with\nNormalized States"]
    end
    
    subgraph "Without Behavior Noise"
        S2["Training Loop"] --> NS2["Normalize State\ns_normal.state_normal(s)"]
        NS2 --> CA2["Choose Action\nddpg.choose_action()"]
        CA2 --> AN2["No Noise\n(var = 0)"]
        AN2 --> ST2["Store Transition with\nNormalized States"]
    end
    
    subgraph "Without State Normalization"
        S3["Training Loop"] --> CA3["Choose Action\nwith Raw State\nddpg.choose_action(s)"]
        CA3 --> AN3["Add Noise\nnp.random.normal(a, var)"]
        AN3 --> ST3["Store Transition with\nRaw States"]
    end
```

Sources: [DDPG/ddpg_algo.py:173-184](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:173-184](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:173-184]()

## Role of Behavior Noise

### Purpose of Exploration Noise

In reinforcement learning, exploration is crucial for discovering optimal policies. In the standard DDPG implementation, Gaussian noise is added to the action outputs to encourage exploration of the state-action space:

```python
a = np.clip(np.random.normal(a, var), *a_bound)
```

where `var` controls the amount of noise added.

### DDPG without Behavior Noise

The variant without behavior noise (`DDPG/DDPG_without_behavior_noise/ddpg_algo.py`) sets `var = 0`, effectively disabling exploration noise:

```python
var = 0  # control exploration
```

While the line that adds noise still exists in the code, setting `var = 0` means no randomness is introduced, and the agent follows a purely exploitative policy based on its current knowledge.

```mermaid
flowchart TD
    subgraph "Standard DDPG (var = 0.01)"
        AD1["Action Determination"] --> A1["Deterministic Action from Actor"]
        A1 --> N1["Add Gaussian Noise\n(Exploration)"]
        N1 --> E1["Execute Action in Environment"]
    end
    
    subgraph "DDPG without Noise (var = 0)"
        AD2["Action Determination"] --> A2["Deterministic Action from Actor"]
        A2 --> N2["No Noise Added\n(Pure Exploitation)"]
        N2 --> E2["Execute Action in Environment"]
    end
```

Sources: [DDPG/ddpg_algo.py:162-175](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:162-175]()

## Role of State Normalization

### Purpose of State Normalization

State normalization is a technique used to standardize the range of state variables. This helps with neural network training by:
- Preventing features with large ranges from dominating the learning process
- Speeding up convergence during training
- Improving stability of neural network updates

The standard DDPG implementation uses the `StateNormalization` class to normalize states before feeding them to the networks.

### DDPG without State Normalization

The variant without state normalization (`DDPG/DDPG_without_state_normalization/ddpg_algo.py`) does not import the `StateNormalization` class (line 19 is commented out) and feeds raw states directly to the actor and critic networks:

```python
# From standard DDPG
a = ddpg.choose_action(s_normal.state_normal(s))
ddpg.store_transition(s_normal.state_normal(s), a, r, s_normal.state_normal(s_))

# From DDPG without state normalization
a = ddpg.choose_action(s)
ddpg.store_transition(s, a, r, s_)
```

```mermaid
flowchart TD
    subgraph "Standard DDPG"
        RS1["Raw State"] --> SN1["StateNormalization\nstate_normal() Method"]
        SN1 --> NS1["Normalized State\n(values in [-1,1] range)"]
        NS1 --> NN1["Neural Networks"]
    end
    
    subgraph "DDPG without State Normalization"
        RS2["Raw State"] --> NN2["Neural Networks"]
    end
```

Sources: [DDPG/ddpg_algo.py:165-184](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:165-184]()

## Implementation Details

All three variants share the same core DDPG implementation. The key differences exist only in the training loop and initialization:

1. **Neural Network Architecture**: All variants use identical actor and critic network architectures with three hidden layers:
   - Actor: 400 → 300 → 10 → action dimension
   - Critic: 400 → 300 → 10 → 1

2. **Experience Replay Buffer**: All variants use the same experience replay mechanism with a capacity of 10,000 transitions and a batch size of 64 for training.

3. **Target Network Updates**: All implementations use the same soft update mechanism with τ = 0.01 for target network updates.

```mermaid
flowchart TD
    S["State Input"] --> |"With/without\nnormalization"| AN["Actor Network"]
    S --> |"With/without\nnormalization"| CN["Critic Network"]
    
    subgraph "Actor Network Architecture"
        A1["Dense(400, relu6)"] --> A2["Dense(300, relu6)"]
        A2 --> A3["Dense(10, relu)"]
        A3 --> A4["Dense(a_dim, tanh)"]
        A4 --> A5["Scale to action bounds"]
    end
    
    subgraph "Critic Network Architecture"
        C1["Dense(400, relu6)"] --> C2["Dense(300, relu6)"]
        C2 --> C3["Dense(10, relu)"]
        C3 --> C4["Dense(1, linear)"]
    end
    
    AN --> |"Produces action"| A["Action"]
    A --> |"With/without\nnoise"| EA["Executed Action"]
    
    S --> |"With/without\nnormalization"| ER["Experience Replay\nBuffer (10,000)"]
    A --> ER
    R["Reward"] --> ER
    NS["Next State"] --> |"With/without\nnormalization"| ER
    
    ER --> |"Batch(64)"| TN["Training Neural Networks"]
```

Sources: [DDPG/ddpg_algo.py:129-146](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py:129-146](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py:129-146]()

## Performance Implications

### Behavioral Noise Impact

- **With Behavior Noise**: Encourages exploration, potentially finding better policies but with slower convergence and more variance in performance.
- **Without Behavior Noise**: Focuses on exploitation of current knowledge, leading to faster convergence to local optima but may miss global optima due to lack of exploration.

### State Normalization Impact

- **With State Normalization**: Improves training stability and convergence speed, especially when state features have vastly different scales.
- **Without State Normalization**: May suffer from slower or unstable training when state features have different scales, but requires less preprocessing of states.

## Use Cases for Different Variants

| Variant | Recommended Use Case |
|---------|---------------------|
| Standard DDPG | General purpose usage with unknown domains; balances exploration and stability |
| Without Behavior Noise | When the environment is well-understood and exploration is less critical; fine-tuning an already-trained policy |
| Without State Normalization | When state features are already similarly scaled; when computational efficiency is prioritized over training stability |

Sources: [DDPG/ddpg_algo.py](), [DDPG/DDPG_without_behavior_noise/ddpg_algo.py](), [DDPG/DDPG_without_state_normalization/ddpg_algo.py]()

---

# Page: DQN (Deep Q-Network)

# DQN (Deep Q-Network)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/UAV_env.py](DQN/UAV_env.py)
- [DQN/dqn_algo.py](DQN/dqn_algo.py)

</details>



This page documents the Deep Q-Network (DQN) implementation within the UAV-DDPG repository. The DQN algorithm serves as one of the reinforcement learning approaches for UAV-assisted computation offloading optimization. For information about the primary DDPG implementation, see [DDPG (Deep Deterministic Policy Gradient)](#3.1).

## Overview

The DQN algorithm in this repository tackles the discrete action space variant of the UAV computation offloading problem. It learns to make optimal decisions about which user equipment (UE) to serve, flight control parameters, and task offloading ratios to minimize processing delays.

```mermaid
flowchart TD
    subgraph "DQN Architecture"
        direction LR
        A["Input State"] --> B["Evaluation Network"]
        A --> C["Target Network"]
        B --> D["Q-values"]
        C --> E["Target Q-values"]
        F["TD Error"] --> G["Network Update"]
    end
```

Sources: [DQN/dqn_algo.py:24-169]()

## Implementation Components

### DeepQNetwork Class

The implementation is structured around the `DeepQNetwork` class which encapsulates all DQN functionality including:

- Dual network architecture (evaluation and target networks)
- Experience replay buffer
- Epsilon-greedy action selection
- Network training logic

```mermaid
classDiagram
    class DeepQNetwork {
        +memory[MEMORY_CAPACITY, s_dim*2+2]
        +n_actions
        +n_features
        +learning_rate
        +gamma
        +epsilon
        +_build_net()
        +store_transition(s, a, r, s_)
        +choose_action(observation)
        +learn()
    }
```

Sources: [DQN/dqn_algo.py:25-167]()

### Neural Network Architecture

The DQN implementation uses two identical neural networks:

1. **Evaluation Network**: Estimates Q-values for current states
2. **Target Network**: Provides stable target values for temporal difference learning

Each network has the following structure:
- Input layer (state dimension)
- First hidden layer: 100 neurons with ReLU6 activation
- Second hidden layer: 20 neurons with ReLU activation
- Output layer: n_actions neurons with softmax activation

The separation between evaluation and target networks helps stabilize the training process by providing fixed targets for the temporal difference updates.

Sources: [DQN/dqn_algo.py:77-118]()

### Experience Replay

The implementation uses experience replay to break the correlation between consecutive samples and improve training stability:

- Fixed-size memory buffer (10,000 transitions)
- Each transition stores (s, a, r, s') tuple
- Random sampling of batches during training

```mermaid
flowchart LR
    A["Environment Interaction"] --> B["Memory Buffer"]
    B --> C["Random Batch Sampling"]
    C --> D["Network Training"]
```

Sources: [DQN/dqn_algo.py:57](), [DQN/dqn_algo.py:120-127](), [DQN/dqn_algo.py:147-152]()

### Action Selection

The agent uses an epsilon-greedy policy for action selection:

- With probability ε: choose action with highest Q-value
- With probability 1-ε: choose random action
- Initial ε value is 0.99, favoring exploitation

This strategy balances exploration of new actions with exploitation of known high-value actions.

Sources: [DQN/dqn_algo.py:129-139]()

## Learning Process

### TD Target Calculation

The algorithm computes the Temporal Difference (TD) target using the Bellman equation:

```
Q_target = r + γ · max(Q_next)
```

Where:
- r is the immediate reward
- γ (gamma) is the discount factor
- max(Q_next) is the maximum Q-value for the next state

Sources: [DQN/dqn_algo.py:108-110]()

### Loss Function and Optimization

The loss function is the mean squared error between the target Q-values and the predicted Q-values for the selected actions:

```
loss = mean((Q_target - Q_eval)²)
```

The network is optimized using the Adam optimizer with the specified learning rate.

Sources: [DQN/dqn_algo.py:114-118]()

### Target Network Update

To stabilize training, the target network parameters are periodically updated to match the evaluation network:

- Update occurs every `replace_target_iter` steps (default: 200)
- Uses hard replacement (direct copy of parameters)

Sources: [DQN/dqn_algo.py:62-66](), [DQN/dqn_algo.py:143-145]()

## Integration with UAV Environment

The DQN algorithm interfaces with the UAV environment defined in `UAV_env.py`.

### State Space

The state representation consists of 20 dimensions (for 4 UEs):
- UAV battery level (1)
- UAV location (2)
- Remaining total task size (1)
- UE locations (8 = 4 UEs × 2 coordinates)
- UE task sizes (4)
- UE blockage flags (4)

States are normalized before being fed to the neural networks using the `StateNormalization` class.

Sources: [DQN/UAV_env.py:48](), [DQN/UAV_env.py:85-92]()

### Action Space

The action space is discrete with 4 components encoded into a single integer:
1. UE selection (which UE to serve)
2. Flight angle (discretized into 11 values)
3. Flight distance (discretized into 11 values)
4. Offloading ratio (discretized into 11 values)

This results in a total of 4 × 11³ = 5,324 possible actions.

```mermaid
flowchart TD
    A["Action Integer"] --> B["UE Selection"]
    A --> C["Flight Angle"]
    A --> D["Flight Distance"]
    A --> E["Offloading Ratio"]
    
    B --> F["Serving UE"]
    C --> G["UAV Movement Direction"]
    D --> H["UAV Movement Distance"]
    E --> I["Task Distribution"]
```

Sources: [DQN/UAV_env.py:44-47](), [DQN/UAV_env.py:94-106]()

### Reward Function

The reward is the negative of the delay in processing tasks:

```
reward = -delay
```

Where delay is the maximum of:
- Communication delay + edge computing delay
- Local computing delay

The goal is to minimize this delay through optimal action selection.

Sources: [DQN/UAV_env.py:137-144](), [DQN/UAV_env.py:189-204]()

## Training Process

The main training loop:
1. Initializes the environment and agent
2. For each episode:
   - Resets the environment
   - For each step in the episode:
     - Selects an action using epsilon-greedy policy
     - Executes the action in the environment
     - Stores the transition in replay memory
     - Samples a batch from replay memory
     - Updates the networks
   - Terminates when maximum steps reached or task completed

```mermaid
flowchart TD
    A["Initialize Environment and DQN Agent"] --> B["Reset Environment"]
    B --> C["Choose Action (ε-greedy)"]
    C --> D["Execute Action in Environment"]
    D --> E["Store Transition in Replay Buffer"]
    E --> F["Sample Batch from Replay Buffer"]
    F --> G["Update Networks"]
    G --> H{"Episode Done?"}
    H -- "No" --> C
    H -- "Yes" --> I{"Max Episodes?"}
    I -- "No" --> B
    I -- "Yes" --> J["End Training"]
```

Sources: [DQN/dqn_algo.py:170-226]()

### Hyperparameters

The implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| learning_rate | 0.1 | Learning rate for optimizer |
| reward_decay (gamma) | 0.001 | Discount factor for future rewards |
| e_greedy | 0.99 | Epsilon value for exploration-exploitation |
| replace_target_iter | 200 | Steps between target network updates |
| memory_size | 10000 | Size of replay buffer |
| batch_size | 64 | Batch size for training |

Sources: [DQN/dqn_algo.py:19-22](), [DQN/dqn_algo.py:26-38]()

## Relation to Other Algorithms

The DQN implementation serves as an alternative to DDPG for the UAV computation offloading optimization problem. While DDPG handles continuous action spaces, DQN is suitable for the discretized version of the problem. For comparison with DDPG and Actor-Critic implementations, see [Reinforcement Learning Algorithms](#3).

Sources: [DQN/dqn_algo.py:1-10]()

---

# Page: Actor-Critic

# Actor-Critic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Actor Critc/UAV_env.py](Actor Critc/UAV_env.py)
- [Actor Critc/ac_algo.py](Actor Critc/ac_algo.py)

</details>



## Purpose and Scope

This document describes the Actor-Critic implementation used in the UAV-DDPG repository for solving continuous action space reinforcement learning problems in UAV-assisted edge computing. The Actor-Critic algorithm combines the policy-based approach (Actor) with the value-based approach (Critic) to achieve more stable learning performance for the UAV task offloading and mobility optimization problem.

For information about other reinforcement learning algorithms implemented in this repository, see [Reinforcement Learning Algorithms](#3), [DDPG](#3.1), and [DQN](#3.2).

Sources: [Actor Critc/ac_algo.py:1-7]()

## Actor-Critic Architecture Overview

The Actor-Critic implementation follows a standard architecture where an Actor determines the policy (action selection) and a Critic evaluates the policy through value function approximation. This implementation specifically uses TD-error as the advantage function to guide policy updates.

```mermaid
flowchart TD
    subgraph "Actor-Critic Algorithm"
        A["Actor"] --> |"action a"|E["UAVEnv"]
        E --> |"state s, reward r"|C["Critic"]
        C --> |"TD-error"|A
        E --> |"next state s'"|C
    end
    
    subgraph "Neural Networks"
        AN["Actor Network\nclass Actor"] --> |"outputs"|MU["Normal Distribution\n(mu, sigma)"]
        MU --> |"samples"|ACTION["action"]
        CN["Critic Network\nclass Critic"] --> |"outputs"|V["Value V(s)"]
    end
```

Sources: [Actor Critc/ac_algo.py:20-159]()

## Actor Network

The Actor network is responsible for learning the policy that maps states to actions. In this implementation, the Actor outputs parameters of a normal distribution (mean and standard deviation), from which actions are sampled. This stochastic policy approach helps with exploration in continuous action spaces.

### Architecture and Implementation

The Actor class is implemented with the following components:

```mermaid
classDiagram
    class Actor {
        +sess : tf.Session
        +s : tf.placeholder
        +a : tf.placeholder
        +td_error : tf.placeholder
        +mu : tf.Tensor
        +sigma : tf.Tensor
        +normal_dist : tf.distributions.Normal
        +action : tf.Tensor
        +exp_v : tf.Tensor
        +train_op : tf.Operation
        +learn(s, a, td) : exp_v
        +choose_action(s) : action
    }
```

The neural network architecture consists of:
- Input layer (state dimension)
- Hidden layer with 400 units and ReLU6 activation
- Hidden layer with 10 units and ReLU activation 
- Two output layers:
  - One for mean (μ) with tanh activation
  - One for standard deviation (σ) with softplus activation

The network generates a normal distribution from which actions are sampled, and actions are clipped to the specified bounds.

Sources: [Actor Critc/ac_algo.py:20-103]()

## Critic Network

The Critic network estimates the value function V(s) which represents the expected cumulative reward from state s. It's used to compute the TD-error which serves as the advantage function for the Actor's policy gradient.

### Architecture and Implementation

The Critic class is implemented with the following components:

```mermaid
classDiagram
    class Critic {
        +sess : tf.Session
        +s : tf.placeholder
        +v_ : tf.placeholder
        +r : tf.placeholder
        +v : tf.Tensor
        +td_error : tf.Tensor
        +loss : tf.Tensor
        +train_op : tf.Operation
        +learn(s, r, s_) : td_error
    }
```

The neural network architecture consists of:
- Input layer (state dimension)
- Hidden layer with 400 units and ReLU6 activation
- Hidden layer with 10 units and ReLU activation
- Output layer with 1 unit (the value function)

The Critic computes the TD-error as `r + GAMMA * V(s') - V(s)` and uses it to update both its own parameters and guide the Actor's policy updates.

Sources: [Actor Critc/ac_algo.py:105-159]()

## TD-Error as Advantage

The implementation uses TD-error (Temporal Difference error) as the advantage function in the policy gradient. This approach simplifies the algorithm while maintaining good performance for the UAV task offloading problem.

```mermaid
flowchart LR
    subgraph "TD-Error Calculation"
        R["Reward r"] --> TD["TD-Error\nr + GAMMA * V(s') - V(s)"]
        V_["Next State Value\nV(s')"] --> TD
        V["Current State Value\nV(s)"] --> TD
    end
    
    subgraph "Policy Update"
        TD --> |"scales gradient"|PG["Policy Gradient\nlog_prob * TD-error"]
        E["Entropy Bonus\n0.01 * entropy"] --> PG
        PG --> |"AdamOptimizer"|AU["Actor Update"]
    end
```

The key equations implemented are:
- TD-error: `td_error = r + GAMMA * V(s') - V(s)`
- Policy loss: `exp_v = log_prob * td_error + 0.01 * entropy`

Sources: [Actor Critc/ac_algo.py:85-99](), [Actor Critc/ac_algo.py:148-152]()

## State and Action Processing

The implementation handles continuous state and action spaces through normalization and appropriate mapping.

### State Normalization

Before feeding states to the neural networks, the implementation normalizes the state using the `StateNormalization` class to improve training stability.

```python
a = actor.choose_action(Normal.state_normal(s))
```

### Action Space

Actions in the UAV environment consist of:
1. UE selection (which user equipment to serve)
2. Flight angle (θ)
3. Flight distance 
4. Offloading ratio (what portion of the task to offload)

The Actor outputs actions in the range [-1, 1] which are then mapped to the appropriate ranges for each action component in the environment.

Sources: [Actor Critc/ac_algo.py:193-194](), [Actor Critc/UAV_env.py:91-108]()

## Training Process

The Actor-Critic algorithm training loop follows these steps:

1. Initialize Actor and Critic networks
2. For each episode:
   - Reset the environment to get initial state
   - For each step in the episode:
     - Select action from Actor network
     - Execute action in environment to get next state and reward
     - Compute TD-error using Critic
     - Update Critic using TD-error
     - Update Actor using TD-error as advantage
     - Terminate if maximum steps reached or task completed

The training hyperparameters are:
- GAMMA (discount factor): 0.001
- LR_A (Actor learning rate): 0.001
- LR_C (Critic learning rate): 0.002
- MAX_EPISODE: 1000
- MAX_EP_STEPS: 40 (derived from environment's slot_num)

```mermaid
sequenceDiagram
    participant A as Actor
    participant E as UAVEnv
    participant C as Critic
    participant N as StateNormalization
    
    Note over A,C: Initialize
    loop For each episode
        E->>E: reset()
        loop For each step
            A->>N: state_normal(s)
            N->>A: normalized state
            A->>A: choose_action()
            A->>E: step(action)
            E->>A: s', r, is_terminal, step_redo
            C->>N: state_normal(s)
            N->>C: normalized state
            C->>N: state_normal(s')
            N->>C: normalized state
            C->>C: learn(s, r, s')
            C->>A: td_error
            A->>A: learn(s, a, td_error)
            Note over A,C: Update state s = s'
        end
    end
```

Sources: [Actor Critc/ac_algo.py:186-206]()

## Integration with UAV Environment

The Actor-Critic algorithm interacts with the UAV environment (`UAVEnv`) which models a UAV providing edge computing services to User Equipment (UE).

### Environment Interface

The Actor-Critic algorithm interfaces with the environment through:
- `reset()`: Resets the environment to its initial state
- `step(action)`: Executes an action and returns next state, reward, terminal flag, and step_redo flag

### Reward Function

The reward is the negative of the communication delay, calculated as:

```
delay = max(t_tr + t_edge_com, t_local_com)
reward = -delay
```

Where:
- t_tr: Transmission delay
- t_edge_com: Edge computing delay
- t_local_com: Local computing delay

By minimizing delay, the algorithm optimizes the UAV's flight control and task offloading decisions to provide efficient edge computing services.

Sources: [Actor Critc/UAV_env.py:177-192](), [Actor Critc/UAV_env.py:145-147]()

## Exploration Strategy

The Actor-Critic implementation uses two mechanisms for exploration:

1. Stochastic policy: Actions are sampled from a normal distribution parameterized by the Actor network
2. Entropy regularization: A small entropy bonus (0.01 * entropy) is added to the policy loss to prevent premature convergence to deterministic policies

This balanced approach ensures sufficient exploration of the state-action space while allowing for eventual convergence to a good policy.

Sources: [Actor Critc/ac_algo.py:77-83](), [Actor Critc/ac_algo.py:89]()

## Performance Tracking

The implementation tracks episode rewards and displays them at the end of each episode. After all episodes are completed, it plots the reward history to visualize the learning progress.

Sources: [Actor Critc/ac_algo.py:186-210]()

---

# Page: State Normalization

# State Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Actor Critc/state_normalization.py](Actor Critc/state_normalization.py)
- [DDPG/DDPG_without_behavior_noise/state_normalization.py](DDPG/DDPG_without_behavior_noise/state_normalization.py)
- [DDPG/state_normalization.py](DDPG/state_normalization.py)
- [DQN/state_normalization.py](DQN/state_normalization.py)

</details>



## Purpose and Scope

The `StateNormalization` class is a critical utility component in the UAV-DDPG codebase that standardizes the various state features of the UAV environment to a common scale before they are fed into neural networks. This preprocessing step is essential because the state components naturally have vastly different numerical ranges:

- UAV battery levels: 0-500,000 units
- Spatial coordinates: 0-100 units
- Task sizes: 0-60+ MB (millions of bytes)

Without normalization, neural networks would struggle to learn effectively because larger-value features would dominate the training process, potentially ignoring important smaller-scale features.

For information about how normalized states are used in specific algorithms, see [DDPG (Deep Deterministic Policy Gradient)](#3.1) and [DQN (Deep Q-Network)](#3.2).

Sources: [DDPG/state_normalization.py](), [DQN/state_normalization.py](), [Actor Critc/state_normalization.py]()

## Implementation Overview

### Class Structure

The state normalization functionality is implemented through the `StateNormalization` class, with variants in different algorithm directories.

```mermaid
classDiagram
    class StateNormalization {
        +numpy.ndarray high_state
        +numpy.ndarray low_state
        +__init__()
        +state_normal(state): numpy.ndarray
    }
```

This class maintains upper (`high_state`) and lower (`low_state`) bounds for each state dimension and provides a `state_normal()` method to normalize state vectors based on these bounds.

Sources: [Actor Critc/state_normalization.py:4-13](), [DDPG/state_normalization.py:5-22](), [DQN/state_normalization.py:8-26]()

## State Components and Normalization Bounds

The state vector in the UAV environment contains the following components, each with their own normalization bounds:

| State Component | Description | Original Range | Normalized Range |
|-----------------|-------------|----------------|------------------|
| UAV Battery | Remaining battery power | 0-500,000 | 0-1 |
| UAV Location (x,y) | Spatial coordinates of UAV | 0-ground_length/width | 0-1 |
| Remaining Task Size | Sum of all remaining tasks | 0-60×1048576 bytes | 0-1 |
| UE Locations | Coordinates for each UE (x,y pairs) | 0-ground_length | 0-1 |
| UE Task Sizes | Computation task size for each UE | 0-2,621,440 bytes | 0-1 |
| UE Block Flags | Binary indicators for line-of-sight blockage | 0-1 | 0-1 |

The exact dimension of the state vector depends on the number of User Equipment (UE) units (`M`) in the environment, with the total dimension being `4 + 4×M` (4 UAV state components + 4 components per UE).

```mermaid
graph TD
    subgraph "StateNormalization.high_state Structure"
        StateVector["Complete State Vector"] --> UAVState["UAV State [0-3]"]
        StateVector --> UELocations["UE Locations [4 to 4+2×M-1]"]
        StateVector --> UETaskSizes["UE Task Sizes [4+2×M to 4+3×M-1]"]
        StateVector --> BlockFlags["UE Block Flags [4+3×M to 4+4×M-1]"]
        
        UAVState --> Battery["Battery"]
        UAVState --> UAVx["UAV x-coord"]
        UAVState --> UAVy["UAV y-coord"]
        UAVState --> TotalTask["Total Remaining Task"]
    end
```

Sources: [DDPG/state_normalization.py:9-13](), [DQN/state_normalization.py:10-14]()

## Normalization Process

The normalization process transforms each state component from its original range to a [0,1] range using the formula:

```
normalized_state = state / (high_state - low_state)
```

Since `low_state` is typically all zeros (except in some DQN implementations), the formula often simplifies to:

```
normalized_state = state / high_state
```

```mermaid
flowchart LR
    UAVEnv["UAVEnv.step()"] -->|"Raw State"| StateNormal["StateNormalization.state_normal()"]
    StateNormal --> NormalizedState["Normalized State [0-1]"]
    
    HighState["self.high_state"] --> StateNormal
    LowState["self.low_state"] --> StateNormal
```

The normalized state is then used as input to the neural networks in the reinforcement learning algorithms.

Sources: [Actor Critc/state_normalization.py:12-13](), [DDPG/state_normalization.py:21-22](), [DQN/state_normalization.py:22-26]()

## Implementation Variations

There are several implementations of the `StateNormalization` class across different algorithm directories. The key differences are in how they initialize normalization bounds and process states.

### Initialization Approaches

1. **Hard-coded Bounds** (Actor-Critic):
   ```python
   self.high_state = np.array([500000, 100, 100, 60 * 1048576, 100, 100, ..., 1, 1, 1, 1])
   self.low_state = np.zeros(20)
   ```

2. **Dynamic Bounds from Environment** (DDPG, DQN):
   ```python
   env = UAVEnv()
   M = env.M
   self.high_state = np.array([5e5, env.ground_length, env.ground_width, 100 * 1048576])
   self.high_state = np.append(self.high_state, np.ones(M * 2) * env.ground_length)
   self.high_state = np.append(self.high_state, np.ones(M) * 2621440)
   self.high_state = np.append(self.high_state, np.ones(M))
   ```

The dynamic approach provides greater flexibility when environment parameters change.

Sources: [Actor Critc/state_normalization.py:6-10](), [DDPG/state_normalization.py:6-19]()

### Normalization Method Differences

While most implementations use the same basic normalization formula, the DQN implementation adds a preprocessing step for task sizes:

```python
def state_normal(self, state):
    state[len(state) - 2 * M: len(state) - M] -= 2621440  # Adjust task sizes
    res = state / (self.high_state - self.low_state)
    return res
```

This adjustment suggests that task sizes in the DQN implementation have a different baseline value.

Sources: [DQN/state_normalization.py:22-26]()

## Integration with Reinforcement Learning Pipeline

State normalization is integrated into the reinforcement learning workflow as a preprocessing step:

```mermaid
flowchart TD
    Env["UAVEnv"] -->|"Raw State s_t"| StateNorm["StateNormalization.state_normal()"]
    StateNorm -->|"Normalized State"| Agent["RL Agent (DDPG/DQN/AC)"]
    Agent -->|"Action a_t"| Env
    Env -->|"Reward r_t"| Agent
    Env -->|"Raw Next State s_{t+1}"| StateNorm2["StateNormalization.state_normal()"]
    StateNorm2 -->|"Normalized Next State"| Agent
```

The normalization occurs before any neural network operations, ensuring that all inputs to the networks are on a consistent scale, which is critical for effective training.

Sources: [DDPG/state_normalization.py](), [DQN/state_normalization.py](), [Actor Critc/state_normalization.py]()

## Impact on Training Performance

State normalization has significant impacts on the performance of reinforcement learning algorithms:

| Aspect | Without Normalization | With Normalization |
|--------|----------------------|-------------------|
| Gradient Updates | Often dominated by features with large scales | Balanced across all features |
| Convergence Speed | Typically slower | Faster |
| Training Stability | More prone to divergence | More stable |
| Hyperparameter Sensitivity | Higher | Lower |

The repository includes a DDPG implementation variant without state normalization (`DDPG_without_normalization`), likely for comparative performance analysis.

## Conclusion

The `StateNormalization` class is a critical utility component in the UAV-DDPG codebase that enables effective training of reinforcement learning algorithms. By standardizing state components to a common scale, it ensures that all aspects of the system state are properly considered during neural network training, leading to improved learning performance and more robust models.

---

# Page: Baseline Approaches

# Baseline Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Edge_only/Edge_only.py](Edge_only/Edge_only.py)
- [Local_only/Local_only.py](Local_only/Local_only.py)
- [README.md](README.md)

</details>



## Overview

This page documents the baseline approaches implemented in the UAV-DDPG repository for comparison with the reinforcement learning algorithms. These baselines serve as reference points to evaluate the performance improvements achieved by the DDPG, DQN, and Actor-Critic algorithms.

The repository implements two fundamental baseline approaches:
1. **Edge-only Computation**: All computational tasks are offloaded to the UAV edge server
2. **Local-only Computation**: All computational tasks are executed locally on the user equipment (UE)

Unlike the reinforcement learning approaches that adaptively determine the optimal offloading ratio and UAV movement, these baselines use fixed offloading ratios and static UAV positioning.

For information about the reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#3).

Sources: [Edge_only/Edge_only.py:1-248](), [Local_only/Local_only.py:1-251]()

## System Architecture

The baseline approaches maintain the same UAV-UE environment model as the main reinforcement learning algorithms but eliminate the decision-making components for offloading ratio optimization and UAV mobility control.

```mermaid
flowchart TD
    subgraph "UAV-DDPG System"
        RL["RL Algorithms (DDPG, DQN, Actor-Critic)"]
        Baselines["Baseline Approaches"]
        Env["UAV Environment"]
        
        Baselines --> EdgeOnly["Edge-only"]
        Baselines --> LocalOnly["Local-only"]
        
        EdgeOnly --> FixedOffload1["Fixed Offloading Ratio (1.0)"]
        LocalOnly --> FixedOffload0["Fixed Offloading Ratio (0.0)"]
        
        FixedOffload1 --> Env
        FixedOffload0 --> Env
        RL --> Env
    end
```

Sources: [Edge_only/Edge_only.py:6-44](), [Local_only/Local_only.py:6-44]()

## Implementation Details

Both baseline approaches utilize the same `UAVEnv` class structure and environment parameters. The key difference lies in the fixed offloading ratio and the lack of UAV movement optimization.

```mermaid
classDiagram
    class UAVEnv {
        +height, ground_length, ground_width: 100m
        +sum_task_size: 60-100 Mbits
        +B: 1-10 MHz bandwidth
        +f_ue: UE computation frequency
        +f_uav: UAV computation frequency
        +M: Number of UEs (4)
        +e_battery_uav: UAV battery (500kJ)
        +step()
        +com_delay()
        +reset()
        +_get_obs()
    }

    UAVEnv <|-- EdgeOnly
    UAVEnv <|-- LocalOnly

    class EdgeOnly {
        +offloading_ratio = 1.0
        +dis_fly = 0
    }

    class LocalOnly {
        +offloading_ratio = 0.0
        +dis_fly = 0
    }
```

Sources: [Edge_only/Edge_only.py:7-165](), [Local_only/Local_only.py:7-165]()

### Common Environment Parameters

Both baselines share the following key environment parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `height`, `ground_length`, `ground_width` | 100m | UAV flight height and ground dimensions |
| `sum_task_size` | 60-100 Mbits | Total computational task size |
| `B` | 1-10 MHz | Communication bandwidth |
| `flight_speed` | 50 m/s | UAV flight speed |
| `p_uplink` | 0.1W | Uplink transmission power |
| `s` | 1000 | CPU cycles per bit |
| `r` | 10^(-27) | Chip architecture coefficient |
| `M` | 4 | Number of UEs |
| `T` | 200s | Episode duration |
| `delta_t` | 5s | Time slot duration |
| `e_battery_uav` | 500kJ | UAV battery capacity |

Sources: [Edge_only/Edge_only.py:8-43](), [Local_only/Local_only.py:8-43]()

### Edge-only Approach

The Edge-only approach implements a policy where all computational tasks from UEs are offloaded to the UAV for processing.

**Key characteristics:**
- Fixed offloading ratio of 1.0 (`offloading_ratio = 1` in line 94)
- UEs only transmit tasks to the UAV and don't perform local computation
- UAV remains stationary at position [50, 50] (`dis_fly = 0` in line 100)
- Higher UAV CPU frequency (1.2 GHz) to handle all computation
- UE CPU frequency set to 0.7 GHz (not utilized in this approach)

**Delay calculation:**
The total processing delay consists of:
1. Transmission delay: Time to upload task data to the UAV
2. Edge computation delay: Time for the UAV to process the task

The delay is calculated by the `com_delay` method, which returns `max([t_tr + t_edge_com, t_local_com])`. Since `t_local_com` is zero (no local computation), the delay equals `t_tr + t_edge_com`.

Sources: [Edge_only/Edge_only.py:89-132](), [Edge_only/Edge_only.py:165-178]()

### Local-only Approach

The Local-only approach implements a policy where all computational tasks are processed locally on the UEs without any offloading to the UAV.

**Key characteristics:**
- Fixed offloading ratio of 0.0 (`offloading_ratio = 0` in line 95)
- No data transmission to the UAV
- UAV remains stationary at position [50, 50] (`dis_fly = 0` in line 100)
- Lower UE CPU frequency (0.6 GHz) compared to Edge-only
- UAV CPU frequency set to 1.2 GHz (not utilized in this approach)

**Delay calculation:**
Since no tasks are offloaded, the total processing delay equals the local computation delay (`t_local_com`). The `com_delay` method returns `max([t_tr + t_edge_com, t_local_com])`, but since `t_tr` and `t_edge_com` are zero, the delay equals `t_local_com`.

Sources: [Local_only/Local_only.py:89-132](), [Local_only/Local_only.py:165-181]()

## Experimental Evaluation Functions

Both baseline implementations include functions for evaluating their performance under different conditions:

1. **`diff_bandwidth()`**: Evaluates performance with varying bandwidths (1-10 MHz)
2. **`diff_task_size()`**: Evaluates performance with varying task sizes
3. **`diff_f_ue()`**: Evaluates performance with varying UE computation frequencies

These functions run multiple simulations and calculate the average delay across different parameter settings, providing a comprehensive performance evaluation of each baseline approach.

```mermaid
flowchart LR
    subgraph "Performance Evaluation"
        Start["Initialize Environment"] --> SimLoop["Simulation Loop (40 time slots)"]
        SimLoop --> StepFunction["Execute step()"]
        StepFunction --> CalculateDelay["Calculate Delay"]
        CalculateDelay --> UpdateState["Update Environment State"]
        UpdateState --> CheckTerminal{"Terminal State?"}
        CheckTerminal -- "Yes" --> RecordResults["Record Results"]
        CheckTerminal -- "No" --> StepFunction
        RecordResults --> ComputeAverage["Compute Average Delay"]
    end
```

Sources: [Edge_only/Edge_only.py:181-247](), [Local_only/Local_only.py:184-250]()

## Key Implementation Differences

The following table highlights the main differences between the two baseline approaches:

| Feature | Edge-only | Local-only |
|---------|-----------|------------|
| Offloading Ratio | 1.0 (all tasks offloaded) | 0.0 (no tasks offloaded) |
| UE CPU Frequency | 0.7 GHz | 0.6 GHz |
| UAV Movement | Static at [50, 50] | Static at [50, 50] |
| Bandwidth Impact | Performance varies with bandwidth | No impact from bandwidth changes |
| Performance Bottleneck | Channel conditions & transmission delay | UE computation capability |
| Battery Usage | Higher (UAV computation) | Lower (only UAV hovering) |

Note that in the Edge-only approach, bandwidth directly affects performance as it determines the transmission rate, while in the Local-only approach, bandwidth has no effect since no data is transmitted to the UAV.

Sources: [Edge_only/Edge_only.py:92-95](), [Local_only/Local_only.py:92-95](), [Edge_only/Edge_only.py:182-247](), [Local_only/Local_only.py:184-250]()

## Comparison with Reinforcement Learning Approaches

Unlike the fixed policies of the baseline approaches, the reinforcement learning algorithms (DDPG, DQN, and Actor-Critic) optimize:

1. UAV movement (flight angle and distance)
2. UE selection for service
3. Task offloading ratio

This allows the RL algorithms to:
- Adapt to changing environment conditions
- Balance the workload between local and edge computation
- Minimize transmission delays by optimizing UAV positioning
- Overall, achieve lower processing delays compared to the fixed baseline policies

For detailed information about the reinforcement learning algorithms used for comparison, see [DDPG (Deep Deterministic Policy Gradient)](#3.1), [DQN (Deep Q-Network)](#3.2), and [Actor-Critic](#3.3).

Sources: [README.md:3-7]()

## Performance Results

According to the paper referenced in the repository, the DDPG-based algorithm significantly outperforms the baseline approaches in terms of processing delay. The baseline approaches serve as important reference points to measure the improvement achieved by the reinforcement learning solutions.

The Edge-only approach generally performs better than Local-only in scenarios with:
- High bandwidth availability (reduces transmission delays)
- Complex computational tasks (leverages UAV's superior computing capabilities)
- UEs with limited computing resources

The Local-only approach performs better in scenarios with:
- Limited bandwidth or poor channel conditions
- Simple computational tasks
- UEs with high computing capabilities

Sources: [README.md:3-7](), [Edge_only/Edge_only.py:244-247](), [Local_only/Local_only.py:248-251]()

---

# Page: Edge-only Computation

# Edge-only Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Edge_only/Edge_only.py](Edge_only/Edge_only.py)

</details>



## Purpose and Scope

This document describes the Edge-only computation baseline approach implemented in the UAV-DDPG system. In this approach, all computational tasks from User Equipment (UEs) are fully offloaded to the UAV edge server, with no local computation performed on the UEs themselves. This serves as an important baseline for evaluating and comparing the performance of more sophisticated offloading strategies, including those that use reinforcement learning. For information about the complementary Local-only computation approach, see [Local-only Computation](#5.2).

## Overview

The Edge-only computation strategy represents one extreme in the spectrum of computation offloading decisions. By fully offloading all tasks to the UAV edge server, this approach leverages the superior computational capabilities of the UAV but introduces transmission delays and energy consumption associated with data transfer.

```mermaid
graph TD
    subgraph "Edge-only Computation Approach"
        UE1["UE 1"] -->|"Offloading Ratio = 1"| UAV
        UE2["UE 2"] -->|"Offloading Ratio = 1"| UAV
        UE3["UE 3"] -->|"Offloading Ratio = 1"| UAV
        UE4["UE 4"] -->|"Offloading Ratio = 1"| UAV
        
        UAV -->|"Edge Server Computes All Tasks"| Results
        Results -->|"Return Results"| UEs["All UEs"]
    end
```

Sources: [Edge_only/Edge_only.py:94]()

## Implementation

The Edge-only computation baseline is implemented in the `Edge_only.py` file through the `UAVEnv` class. The key characteristic of this implementation is that the offloading ratio is fixed at 1, meaning 100% of computational tasks are processed at the UAV edge server.

### Key Parameters

The implementation uses several important parameters that influence the performance of the Edge-only approach:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `offloading_ratio` | 1 | Fixed ratio indicating all computation is offloaded |
| `f_uav` | 1.2 GHz | UAV's computation frequency |
| `f_ue` | 0.7 GHz | UE's computation frequency (unused in Edge-only) |
| `B` | 1-10 MHz | Communication bandwidth |
| `p_uplink` | 0.1 W | Uplink transmission power |
| `alpha0` | 1e-5 | Reference channel gain at 1m distance |
| `height` | 100 m | UAV flying height |

Sources: [Edge_only/Edge_only.py:16-21](), [Edge_only/Edge_only.py:94]()

## System Architecture

The Edge-only computation model consists of the following components and their interactions:

```mermaid
flowchart TD
    subgraph "UAVEnv Class Components"
        envInit["Environment Initialization"]
        stateTracking["State Tracking"]
        stepFunction["Step Function"]
        delayCalculation["Delay Calculation"]
        performanceEvaluation["Performance Evaluation"]
    end

    envInit -->|"Initialize Parameters"| stateTracking
    stateTracking -->|"Current State"| stepFunction
    stepFunction -->|"Execute Step with\nOffloading Ratio = 1"| delayCalculation
    delayCalculation -->|"Calculate Transmission\nand Computation Delay"| performanceEvaluation
    delayCalculation -->|"Update State"| stateTracking
    performanceEvaluation -->|"Record Performance Metrics"| Output["Performance Results"]
```

Sources: [Edge_only/Edge_only.py:7-162]()

## Decision Process

In the Edge-only computation approach, the system follows a simplified decision process compared to RL-based approaches:

1. Randomly select one UE to serve in each time slot
2. Set offloading ratio to 1 (fully offload computation)
3. Calculate the transmission and computation delay
4. Update system state (UAV battery, UE positions, task sizes)

The Edge-only approach doesn't make complex decisions about flight control or offloading ratios - it simply serves UEs with 100% offloading.

```mermaid
sequenceDiagram
    participant UE as "User Equipment"
    participant UAV as "UAV Edge Server"
    
    UE->>UAV: Request computation service
    Note over UAV: Random UE selection
    Note over UAV: Offloading ratio = 1
    UE->>UAV: Upload entire task data
    Note over UAV: Calculate transmission delay
    UAV->>UAV: Process computational task
    Note over UAV: Calculate computation delay
    UAV->>UE: Return computation results
    Note over UAV: Update battery level
    Note over UE: Update position randomly
```

Sources: [Edge_only/Edge_only.py:88-162]()

## Delay Calculation

The total delay in the Edge-only approach consists of two components:

1. **Transmission delay**: Time required to upload the task data to the UAV
2. **Edge computation delay**: Time required for the UAV to process the task

The total delay is calculated in the `com_delay` method:

```mermaid
graph LR
    subgraph "Delay Calculation"
        distance["Calculate Distance"]
        channelGain["Calculate Channel Gain"]
        transmissionRate["Calculate Transmission Rate"]
        transmissionDelay["Calculate Transmission Delay"]
        edgeComputationDelay["Calculate Edge Computation Delay"]
        totalDelay["Calculate Total Delay"]
    end
    
    distance --> channelGain
    channelGain --> transmissionRate
    transmissionRate --> transmissionDelay
    transmissionDelay --> totalDelay
    edgeComputationDelay --> totalDelay
```

The mathematical model for delay calculation:

1. **Distance calculation**: 
   ```
   dist_uav_ue = sqrt(dx² + dy² + dh²)
   ```

2. **Channel gain**:
   ```
   g_uav_ue = alpha0 / dist_uav_ue²
   ```

3. **Transmission rate**:
   ```
   trans_rate = B * log₂(1 + p_uplink * g_uav_ue / p_noise)
   ```

4. **Transmission delay**:
   ```
   t_tr = offloading_ratio * task_size / trans_rate
   ```

5. **Edge computation delay**:
   ```
   t_edge_com = offloading_ratio * task_size / (f_uav / s)
   ```

6. **Total delay**:
   ```
   delay = t_tr + t_edge_com
   ```

Sources: [Edge_only/Edge_only.py:165-178]()

## Energy Consumption

The energy consumption in the Edge-only approach includes:

1. **UAV flight energy**: Energy consumed for flying to position
2. **Server computation energy**: Energy consumed by the UAV edge server for task processing

The computation energy is calculated as:
```
e_server = r * f_uav³ * t_server
```

Where:
- `r` is the chip architecture coefficient (10⁻²⁷)
- `f_uav` is the UAV's computation frequency (1.2 GHz)
- `t_server` is the computation time

Sources: [Edge_only/Edge_only.py:110-112]()

## Performance Evaluation

The Edge-only implementation includes methods to evaluate performance under different conditions:

1. `diff_bandwidth()`: Tests performance with different bandwidth settings (1-10 MHz)
2. `diff_task_size()`: Tests performance with different computational task sizes
3. `diff_f_ue()`: Tests performance with different UE computation frequencies

These evaluation methods provide baseline performance metrics that can be compared against other approaches like Local-only computation or RL-based adaptive approaches.

```mermaid
graph TD
    subgraph "Edge-only Performance Evaluation"
        bandwidth["Bandwidth Impact\ndiff_bandwidth()"]
        taskSize["Task Size Impact\ndiff_task_size()"]
        cpuFreq["UE CPU Frequency Impact\ndiff_f_ue()"]
    end
    
    bandwidth -->|"Results"| comparison
    taskSize -->|"Results"| comparison
    cpuFreq -->|"Results"| comparison
    
    comparison["Comparison with\nOther Approaches"]
```

Sources: [Edge_only/Edge_only.py:181-241]()

## Limitations

The Edge-only approach has several limitations:

1. **High transmission overhead**: All tasks must be transmitted to the UAV, which can cause significant delays when communication conditions are poor
2. **UAV energy consumption**: The UAV must process all computational tasks, which can rapidly deplete its battery
3. **No adaptation**: The fixed offloading ratio doesn't adapt to changing conditions like varying task sizes or communication quality
4. **Random UE selection**: UEs are selected randomly rather than through optimization

These limitations highlight the need for more sophisticated approaches that can dynamically balance local and edge computation based on system conditions.

## Relationship to Other Approaches

The Edge-only computation serves as an important baseline against which other approaches are evaluated:

- Unlike [Local-only Computation](#5.2), which processes all tasks on UEs, Edge-only offloads everything to the UAV
- The [DDPG Algorithm](#3.1) and other RL approaches adapt offloading ratios based on system state, potentially achieving better performance than either extreme baseline

## Conclusion

The Edge-only computation baseline provides a fundamental reference point for evaluating more complex computation offloading strategies in UAV-assisted edge computing environments. By fully offloading all tasks to the UAV, it represents one extreme in the spectrum of possible offloading decisions, allowing for clear comparisons with other approaches.

---

# Page: Local-only Computation

# Local-only Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Local_only/Local_only.py](Local_only/Local_only.py)

</details>



## Purpose and Scope

This document describes the Local-only Computation approach implemented in the UAV-DDPG system. Local-only computation serves as a baseline approach where all computational tasks generated by User Equipment (UE) are processed completely on the UE devices themselves, with no offloading to the UAV edge server. This page explains the implementation details, parameters, and how this baseline is used for performance comparison with more advanced offloading strategies.

For information about the Edge-only approach (where all computation is offloaded to the UAV), see [Edge-only Computation](#5.1).

## System Overview

The Local-only Computation model represents a traditional mobile computing paradigm where mobile devices process all their computational tasks locally without utilizing external edge computing resources. In the context of UAV-assisted edge computing, this serves as a performance baseline to evaluate the benefits of task offloading.

```mermaid
flowchart TD
    subgraph "Local-only Computation Model"
        UE1["UE-1"] --> |"Processes 100% locally"| Task1["Computational Task"]
        UE2["UE-2"] --> |"Processes 100% locally"| Task2["Computational Task"]
        UE3["UE-3"] --> |"Processes 100% locally"| Task3["Computational Task"]
        UE4["UE-4"] --> |"Processes 100% locally"| Task4["Computational Task"]
        
        UAV["UAV"] -.- |"No task offloading"| UE1
        UAV -.- |"No task offloading"| UE2
        UAV -.- |"No task offloading"| UE3
        UAV -.- |"No task offloading"| UE4
        
        Task1 --> Delay1["Local Computation Delay"]
        Task2 --> Delay2["Local Computation Delay"]
        Task3 --> Delay3["Local Computation Delay"]
        Task4 --> Delay4["Local Computation Delay"]
        
        Delay1 --> TotalDelay["Total System Delay (Performance Metric)"]
        Delay2 --> TotalDelay
        Delay3 --> TotalDelay
        Delay4 --> TotalDelay
    end
```

Sources: [Local_only/Local_only.py:94-95]()

## Implementation Details

The Local-only Computation approach is implemented in the `UAVEnv` class within the `Local_only.py` file. The implementation forces the offloading ratio to zero, ensuring all computation tasks are processed locally on UE devices.

### Key Parameters and Variables

| Parameter | Value | Description |
|-----------|-------|-------------|
| `f_ue` | 6e8 Hz | UE computation frequency (0.6 GHz) |
| `f_uav` | 12e8 Hz | UAV computation frequency (1.2 GHz) - not used in local-only |
| `s` | 1000 | CPU cycles needed per bit |
| `M` | 4 | Number of User Equipment devices |
| `task_list` | ~2.5-3 Mbits | Random computational tasks assigned to UEs |
| `offloading_ratio` | 0 | Fixed to zero for local-only computation |

Sources: [Local_only/Local_only.py:16-19](), [Local_only/Local_only.py:30-34](), [Local_only/Local_only.py:95]()

### Environment Implementation

The `UAVEnv` class simulates the UAV-UE environment with local-only computation. Although the UAV still exists in the environment, it does not participate in task processing.

```mermaid
classDiagram
    class UAVEnv {
        +height : int
        +ground_length : int
        +ground_width : int
        +sum_task_size : int
        +loc_uav : list
        +f_ue : float
        +f_uav : float
        +M : int
        +block_flag_list : ndarray
        +loc_ue_list : ndarray
        +task_list : ndarray
        +state : ndarray
        +reset()
        +reset_env()
        +reset_step()
        +_get_obs()
        +step()
        +com_delay()
    }
```

Sources: [Local_only/Local_only.py:7-45]()

### Step Function Operation

The `step()` method in the `UAVEnv` class manages the simulation workflow:

1. Randomly selects a UE to service (though with no offloading)
2. Sets `offloading_ratio` to 0, ensuring local-only computation
3. Calculates local computation delay based on UE's processing capability
4. Updates the environment state:
   - UEs may move randomly based on transition probabilities
   - New computational tasks are generated
   - Total remaining task size is decreased

Sources: [Local_only/Local_only.py:89-165]()

### Delay Calculation

The delay calculation is a critical component of the Local-only approach, as it determines the performance metric. The computation delay is calculated in the `com_delay()` method:

```mermaid
flowchart LR
    Start["Start Delay Calculation"] --> Input["Inputs:
    - UE Location
    - Task Size
    - Block Flag"]
    
    Input --> LocalComputation["Calculate Local Computation Time:
    t_local_com = task_size / (f_ue / s)"]
    
    LocalComputation --> Output["Return Delay: t_local_com"]
    
    subgraph "Not Used in Local-only"
        EdgeCalculation["Edge Calculation (Bypassed)"]
    end
    
    style EdgeCalculation stroke-dasharray: 5 5
```

Sources: [Local_only/Local_only.py:168-181]()

In the local-only approach, the formula for computation delay is:

`t_local_com = task_size / (f_ue / s)`

where:
- `task_size` is the size of the computational task in bits
- `f_ue` is the computational frequency of the UE in Hz
- `s` is the number of CPU cycles needed to process one bit

Since `offloading_ratio = 0`, the edge computation delay and transmission delay components are effectively zero, resulting in the total delay being equal to the local computation delay.

Sources: [Local_only/Local_only.py:180]()

## Performance Evaluation

The Local-only Computation implementation includes several methods for performance evaluation under different conditions:

### Bandwidth Variation Tests

The `diff_bandwidth()` function evaluates the performance of the local-only approach under different bandwidth settings (1-10 MHz). Since the local-only approach doesn't use wireless transmission for offloading, changing bandwidth has no effect on the performance, resulting in consistent delay values.

```mermaid
flowchart TD
    Start["Start Bandwidth Test"] --> Loop1["For each test iteration k (10 times)"]
    Loop1 --> Loop2["For each bandwidth j (1-10 MHz)"]
    Loop2 --> Init["Initialize environment"]
    Init --> SetBW["Set bandwidth = j * 10^6 Hz"]
    SetBW --> SimLoop["Run simulation for slot_num steps"]
    SimLoop --> Record["Record total delay"]
    Record --> NextBW["Next bandwidth"]
    NextBW --> EndLoop["End test and output results"]
```

Sources: [Local_only/Local_only.py:184-202]()

### Task Size Variation Tests

The `diff_task_size()` function evaluates how different task sizes affect the performance. The implementation uses predefined task sizes in the range of 2.5-3 Mbits.

Sources: [Local_only/Local_only.py:205-222](), [Local_only/Local_only.py:75]()

### UE Computation Capability Tests

The `diff_f_ue()` function evaluates how different UE computational capabilities affect system performance. This is the most relevant test for the local-only approach since UE computation frequency directly impacts local processing delay.

Sources: [Local_only/Local_only.py:224-241]()

## Comparison with Other Approaches

The Local-only Computation approach provides a baseline for comparison with more sophisticated offloading strategies such as:

1. Edge-only computation where all tasks are offloaded to the UAV (see [Edge-only Computation](#5.1))
2. DDPG-based adaptive offloading (see [DDPG](#3.1))
3. DQN-based adaptive offloading (see [DQN](#3.2))
4. Actor-Critic-based adaptive offloading (see [Actor-Critic](#3.3))

Compared to these approaches, Local-only Computation has:

- No transmission overhead
- Higher computation delay due to limited UE computational resources
- No dependency on UAV battery for computation
- No adaptability to changing network conditions

```mermaid
flowchart LR
    subgraph "Baseline Approaches"
        Local["Local-only Computation"]
        Edge["Edge-only Computation"]
    end
    
    subgraph "Intelligent Approaches"
        DDPG["DDPG-based Adaptive Offloading"]
        DQN["DQN-based Adaptive Offloading"]
        AC["Actor-Critic-based Adaptive Offloading"]
    end
    
    Local --> |"Performance comparison"| Metrics["Performance Metrics:
    - Total Delay
    - Energy Consumption"]
    Edge --> |"Performance comparison"| Metrics
    DDPG --> |"Performance comparison"| Metrics
    DQN --> |"Performance comparison"| Metrics
    AC --> |"Performance comparison"| Metrics
```

Sources: [Local_only/Local_only.py]()

## Key Limitations

The Local-only Computation approach has several inherent limitations:

1. Computation performance is limited by UE hardware capabilities
2. No ability to leverage more powerful UAV resources
3. Higher energy consumption on UE devices due to intensive local processing
4. No ability to balance computation load among multiple devices
5. Fixed approach with no adaptation to changing task demands or network conditions

These limitations highlight the potential benefits of intelligent offloading strategies, which the UAV-DDPG system aims to address through reinforcement learning approaches.

Sources: [Local_only/Local_only.py:95](), [Local_only/Local_only.py:180]()

---

# Page: Performance Evaluation

# Performance Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Actor Critc/ac_algo.py](Actor Critc/ac_algo.py)
- [DDPG/ddpg_algo.py](DDPG/ddpg_algo.py)
- [DQN/dqn_algo.py](DQN/dqn_algo.py)
- [README.md](README.md)

</details>



This page summarizes the performance evaluation methodology and results comparing the different reinforcement learning algorithms (DDPG, DQN, Actor-Critic) and baseline approaches (Edge-only, Local-only) implemented in the UAV-DDPG codebase. For details about the algorithms themselves, see [Reinforcement Learning Algorithms](#3) and for information about baseline approaches, see [Baseline Approaches](#5).

## Evaluation Methodology

The evaluation methodology uses episode-based training to assess the performance of each algorithm in optimizing computation offloading decisions in the UAV-assisted mobile edge computing environment.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        init["Initialize Environment<br>& Algorithm"]
        train["Train for MAX_EPISODES"]
        metrics["Record Metrics:<br>- Episode Reward<br>- Processing Delay"]
        plot["Plot Performance Curves"]
        analyze["Analyze Results"]
    end
    
    init --> train
    train --> metrics
    metrics --> plot
    plot --> analyze
```

Sources: [DDPG/ddpg_algo.py:164-208](), [DQN/dqn_algo.py:180-226](), [Actor Critc/ac_algo.py:187-210]()

### Performance Metrics

The primary performance metrics used for evaluation include:

1. **Episode Reward**: The cumulative reward obtained during each episode, reflecting the overall performance of the algorithm.
2. **Processing Delay**: The primary optimization objective, measuring the time taken to complete computation tasks.
3. **Convergence Speed**: How quickly the algorithm converges to a stable policy.

These metrics are tracked across multiple episodes during training to evaluate the learning progression and final performance.

## Evaluation Environment Configuration

All algorithms are evaluated using the same UAV environment configuration to ensure fair comparison.

```mermaid
flowchart TD
    subgraph "UAVEnv Configuration"
        state["State Space:<br>UAV & UE Information"]
        action["Action Space:<br>UE Selection,<br>Flight Control,<br>Offloading Ratio"]
        reward["Reward Function:<br>Negative Processing Delay"]
        step["Environment Step"]
    end
    
    subgraph "Algorithm-Specific Parameters"
        ddpgParams["DDPG Parameters:<br>- Learning Rate (Actor): 0.001<br>- Learning Rate (Critic): 0.002<br>- Discount Factor: 0.001<br>- Batch Size: 64"]
        dqnParams["DQN Parameters:<br>- Learning Rate: 0.1<br>- Discount Factor: 0.001<br>- ε-greedy: 0.99<br>- Batch Size: 64"]
        acParams["Actor-Critic Parameters:<br>- Learning Rate (Actor): 0.001<br>- Learning Rate (Critic): 0.01<br>- Discount Factor: 0.001"]
    end
    
    state --> step
    action --> step
    reward --> step
```

Sources: [DDPG/ddpg_algo.py:21-36](), [DQN/dqn_algo.py:19-22](), [Actor Critc/ac_algo.py:161-166]()

## Training Process

The training process follows a similar pattern across all algorithms, with minor variations specific to each algorithm's implementation:

```mermaid
sequenceDiagram
    participant Env as "UAV Environment"
    participant Agent as "RL Agent (DDPG/DQN/AC)"
    participant Memory as "Experience Memory"
    
    Note over Env,Agent: Episode Start
    Env->>Agent: Initial State
    loop For each step in episode
        Agent->>Agent: Process State (Normalization)
        Agent->>Agent: Select Action
        Agent->>Env: Execute Action
        Env->>Agent: Next State, Reward, Terminal Flag
        Agent->>Memory: Store Transition
        Agent->>Agent: Learn from Experience
        Note over Agent: Update Networks
    end
    Note over Env,Agent: Episode End
    Agent->>Agent: Record Episode Metrics
```

Sources: [DDPG/ddpg_algo.py:167-198](), [DQN/dqn_algo.py:183-219](), [Actor Critc/ac_algo.py:188-205]()

## Algorithm Performance Comparison

### Reward Convergence

The comparison of reward convergence across episodes provides insight into the learning efficiency of each algorithm:

| Algorithm | Convergence Speed | Final Performance | Key Characteristics |
|-----------|-------------------|-------------------|---------------------|
| DDPG      | Fast              | Highest           | Stable learning with exploration noise |
| DQN       | Moderate          | Good              | Discrete action space limits precision |
| Actor-Critic | Moderate       | Good              | Simpler network architecture |

### Processing Delay Comparison

Processing delay is a critical metric as it directly impacts user experience:

```mermaid
graph LR
    subgraph "Algorithms"
        DDPG["DDPG"]
        DQN["DQN"]
        AC["Actor-Critic"]
    end
    
    subgraph "Baselines"
        EO["Edge-only"]
        LO["Local-only"]
    end
    
    DDPG --> PD1["Processing Delay"]
    DQN --> PD2["Processing Delay"]
    AC --> PD3["Processing Delay"]
    EO --> PD4["Processing Delay"]
    LO --> PD5["Processing Delay"]
    
    classDef alg fill:#fff,stroke:#333
    classDef baseline fill:#fff,stroke:#333
    classDef metric fill:#fff,stroke:#333
    
    class DDPG,DQN,AC alg
    class EO,LO baseline
    class PD1,PD2,PD3,PD4,PD5 metric
```

Sources: [DDPG/ddpg_algo.py:190-197](), [DQN/dqn_algo.py:212-217](), [Actor Critc/ac_algo.py:202-204]()

## Implementation Details

### Reward Calculation and Plotting

All three algorithms implement similar mechanisms for recording and visualizing episode rewards:

```mermaid
flowchart TD
    episode["Episode Completion"]
    record["Record Episode Reward"]
    append["Append to Reward List"]
    plot["Plot Reward Curve"]
    
    episode --> record
    record --> append
    append --> plot
```

The reward plotting code is consistent across implementations:

1. DDPG: [DDPG/ddpg_algo.py:205-208]()
2. DQN: [DQN/dqn_algo.py:222-225]()
3. Actor-Critic: [Actor Critc/ac_algo.py:207-210]()

### State Normalization Impact

State normalization is applied across all algorithms to improve training stability:

```mermaid
flowchart TB
    raw["Raw State"] --> norm["State Normalization"]
    norm --> processed["Normalized State"]
    processed --> alg["Algorithm Processing"]
    
    subgraph "State Normalization Process"
        input["Input State"] --> bounds["Apply Bounds"]
        bounds --> scale["Scale to [-1,1]"]
        scale --> output["Normalized Output"]
    end
```

Sources: [DDPG/ddpg_algo.py:174](), [DQN/dqn_algo.py:191](), [Actor Critc/ac_algo.py:193-196]()

## DDPG Performance Details

DDPG demonstrates superior performance due to its ability to handle continuous action spaces efficiently, which is particularly important for optimizing the offloading ratio and UAV flight parameters.

```mermaid
flowchart TD
    subgraph "DDPG Components Contributing to Performance"
        actor["Actor Network<br>Policy Optimization"]
        critic["Critic Network<br>Value Estimation"]
        noise["Exploration Noise<br>Action Space Exploration"]
        memory["Experience Replay<br>Sample Efficiency"]
    end
    
    actor --> perf["Performance"]
    critic --> perf
    noise --> perf
    memory --> perf
```

The DDPG implementation includes behavior noise for exploration, which can be disabled for comparison:

```mermaid
flowchart LR
    subgraph "DDPG Variants"
        standard["Standard DDPG<br>With Noise"]
        noNoise["DDPG Without<br>Behavior Noise"]
    end
    
    standard --> performance["Performance<br>Comparison"]
    noNoise --> performance
```

Sources: [DDPG/ddpg_algo.py:174-175]()

## DQN vs DDPG Performance Analysis

DQN performs differently from DDPG primarily due to its discrete action space handling:

```mermaid
flowchart TD
    subgraph "DDPG"
        continuous["Continuous<br>Action Space"]
        policy["Direct Policy<br>Learning"]
    end
    
    subgraph "DQN"
        discrete["Discrete<br>Action Space"]
        value["Value Function<br>Learning"]
    end
    
    continuous --> ddpgPerf["DDPG Performance"]
    policy --> ddpgPerf
    
    discrete --> dqnPerf["DQN Performance"]
    value --> dqnPerf
    
    ddpgPerf --- comparison["Performance<br>Comparison"]
    dqnPerf --- comparison
```

The discrete action space in DQN limits precision in continuous parameters like offloading ratio, which adversely affects its performance compared to DDPG.

Sources: [DQN/dqn_algo.py:192-200](), [DDPG/ddpg_algo.py:174-176]()

## Performance Evaluation Code Implementation

The evaluation code for each algorithm follows a similar pattern. Below is a comparison of the evaluation mechanisms:

| Algorithm | Evaluation Mechanism | Performance Tracking | File Location |
|-----------|----------------------|---------------------|---------------|
| DDPG | Episode-based with exploration noise | Episode reward | [DDPG/ddpg_algo.py:167-198]() |
| DQN | Episode-based with ε-greedy exploration | Episode reward | [DQN/dqn_algo.py:183-219]() |
| Actor-Critic | Episode-based with policy sampling | Episode reward | [Actor Critc/ac_algo.py:188-205]() |

The DDPG implementation also includes a dedicated evaluation function `eval_policy` that can be used for periodic performance assessment:

```mermaid
flowchart TD
    init["Initialize Evaluation<br>Environment"]
    loop["Run Multiple<br>Evaluation Episodes"]
    collect["Collect Rewards"]
    average["Calculate Average<br>Reward"]
    report["Report Performance"]
    
    init --> loop
    loop --> collect
    collect --> average
    average --> report
```

Sources: [DDPG/ddpg_algo.py:39-59]()

## Conclusion

The performance evaluation demonstrates that DDPG outperforms both DQN and Actor-Critic in the UAV-assisted computation offloading optimization problem. This superior performance can be attributed to:

1. DDPG's ability to handle continuous action spaces effectively
2. The incorporation of exploration noise for better policy exploration
3. The use of state normalization for training stability
4. The actor-critic architecture that combines policy optimization and value estimation

Baseline approaches (Edge-only and Local-only) provide fixed strategies that serve as reference points but cannot adapt to changing environment conditions, resulting in sub-optimal performance compared to the reinforcement learning approaches.

This evaluation supports the paper's conclusion that DDPG is an effective approach for computation offloading optimization in UAV-assisted mobile edge computing systems.