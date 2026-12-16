<!-- source: DeepWiki mcp.deepwiki.com · repo fangvv/UAV-DDPG · page 6 Performance Evaluation · fetched 2026-12-07 -->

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