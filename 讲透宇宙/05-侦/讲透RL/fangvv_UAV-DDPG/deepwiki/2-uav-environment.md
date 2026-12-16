<!-- source: DeepWiki mcp.deepwiki.com · repo fangvv/UAV-DDPG · page 2 UAV Environment · fetched 2026-12-07 -->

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

