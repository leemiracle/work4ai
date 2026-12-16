<!-- source: DeepWiki mcp.deepwiki.com · repo fangvv/UAV-DDPG · page 5 Baseline Approaches · fetched 2026-12-07 -->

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

