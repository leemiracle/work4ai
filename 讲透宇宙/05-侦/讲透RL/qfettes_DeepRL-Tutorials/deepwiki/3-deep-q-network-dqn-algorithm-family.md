<!-- source: DeepWiki mcp.deepwiki.com · repo qfettes/DeepRL-Tutorials · page 3 Deep Q-Network (DQN) Algorithm Family · fetched 2026-11-13 -->

# Deep Q-Network (DQN) Algorithm Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01.DQN.ipynb](01.DQN.ipynb)
- [02.NStep_DQN.ipynb](02.NStep_DQN.ipynb)
- [agents/DQN.py](agents/DQN.py)
- [dqn_devel.py](dqn_devel.py)

</details>



This document covers the implementation and variants of Deep Q-Network (DQN) algorithms in the DeepRL-Tutorials repository. The DQN family represents value-based reinforcement learning methods that learn Q-functions using deep neural networks to estimate optimal action values for decision making.

For information about actor-critic methods like A2C and PPO, see [Actor-Critic Algorithm Family](#4). For details about the underlying neural network architectures, see [Neural Network Architectures](#2.2).

## Core DQN Architecture

The DQN algorithm family follows a consistent architectural pattern built around experience replay, target networks, and Q-value estimation. The core implementation centers on the `Model` class in `agents/DQN.py`.

```mermaid
graph TB
    subgraph "DQN Agent Components"
        Model["Model class<br/>(agents/DQN.py)"]
        MainNet["model<br/>(DQN network)"]
        TargetNet["target_model<br/>(DQN network)"]
        Memory["memory<br/>(ExperienceReplayMemory)"]
        Optimizer["optimizer<br/>(Adam)"]
    end
    
    subgraph "Training Loop"
        GetAction["get_action()"]
        Update["update()"]
        PrepBatch["prep_minibatch()"]
        ComputeLoss["compute_loss()"]
        UpdateTarget["update_target_model()"]
    end
    
    subgraph "Network Architecture"
        DQNNet["DQN<br/>(networks/networks.py)"]
        AtariBody["AtariBody<br/>(network_bodies.py)"]
        Conv1["conv1: 32 filters"]
        Conv2["conv2: 64 filters"] 
        Conv3["conv3: 64 filters"]
        FC1["fc1: 512 units"]
        FC2["fc2: num_actions"]
    end
    
    Model --> MainNet
    Model --> TargetNet
    Model --> Memory
    Model --> Optimizer
    
    MainNet --> DQNNet
    TargetNet --> DQNNet
    DQNNet --> AtariBody
    AtariBody --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> FC1
    FC1 --> FC2
    
    Update --> PrepBatch
    PrepBatch --> ComputeLoss
    ComputeLoss --> Optimizer
    Update --> UpdateTarget
```

**DQN Training Flow**
```mermaid
graph LR
    Env["Environment"] --> Obs["observation"]
    Obs --> GetAction["get_action()<br/>ε-greedy"]
    GetAction --> Action["action"]
    Action --> Env
    Env --> Reward["reward"]
    Env --> NextObs["next_observation"]
    
    subgraph "Experience Storage"
        Obs --> Memory["ExperienceReplayMemory"]
        Action --> Memory
        Reward --> Memory
        NextObs --> Memory
    end
    
    Memory --> Sample["sample(batch_size)"]
    Sample --> ComputeLoss["compute_loss()<br/>MSE(Q_target - Q_current)"]
    ComputeLoss --> BackProp["optimizer.step()"]
    
    BackProp --> UpdateCount["update_count++"]
    UpdateCount --> TargetUpdate{"update_count %<br/>TARGET_NET_UPDATE_FREQ == 0"}
    TargetUpdate -->|Yes| CopyWeights["target_model.load_state_dict()"]
```

**Sources:** [agents/DQN.py:13-178](), [01.DQN.ipynb:174-314](), [networks/networks.py](), [networks/network_bodies.py]()

## DQN Variants Implementation

The repository implements multiple DQN variants through inheritance and configuration flags. Each variant modifies specific aspects of the base DQN algorithm while maintaining the core architecture.

```mermaid
graph TB
    subgraph "DQN Variant Hierarchy"
        BaseDQN["Model<br/>(agents/DQN.py)"]
        
        BaseDQN --> NStep["N-Step DQN<br/>(02.NStep_DQN.ipynb)"]
        BaseDQN --> DoubleDQN["Double DQN<br/>(03.Double_DQN.ipynb)"]
        BaseDQN --> DuelingDQN["Dueling DQN<br/>(04.Dueling_DQN.ipynb)"]
        BaseDQN --> NoisyDQN["Noisy DQN<br/>(05.DQN-NoisyNets.ipynb)"]
        BaseDQN --> PriorityDQN["Priority Replay DQN<br/>(06.DQN_PriorityReplay.ipynb)"]
        
        subgraph "Distributional Methods"
            BaseDQN --> CategoricalDQN["Categorical DQN<br/>(07.Categorical-DQN.ipynb)"]
            BaseDQN --> RainbowDQN["Rainbow DQN<br/>(08.Rainbow.ipynb)"]
            BaseDQN --> QRDQN["QR-DQN<br/>(09.QuantileRegression-DQN.ipynb)"]
            BaseDQN --> QRRainbow["QR-Rainbow<br/>(10.Quantile-Rainbow.ipynb)"]
        end
        
        BaseDQN --> DRQN["DRQN<br/>(11.DRQN.ipynb)"]
    end
    
    subgraph "Configuration Flags"
        UseNoisy["USE_NOISY_NETS"]
        UsePriority["USE_PRIORITY_REPLAY"]
        NSteps["N_STEPS"]
        Atoms["ATOMS"]
        Quantiles["QUANTILES"]
    end
    
    UseNoisy --> NoisyDQN
    UsePriority --> PriorityDQN
    NSteps --> NStep
    Atoms --> CategoricalDQN
    Quantiles --> QRDQN
```

**Key Variant Features:**

| Variant | Key Innovation | Configuration | Implementation |
|---------|---------------|---------------|----------------|
| N-Step DQN | Multi-step returns | `N_STEPS > 1` | [agents/DQN.py:68-77]() |
| Double DQN | Separate action selection/evaluation | `get_max_next_state_action()` | [agents/DQN.py:167-168]() |
| Dueling DQN | Value/Advantage decomposition | Custom network architecture | Network modification |
| Noisy Nets | Parameter noise for exploration | `USE_NOISY_NETS=True` | [agents/DQN.py:18,105,113,155]() |
| Priority Replay | Weighted experience sampling | `USE_PRIORITY_REPLAY=True` | [agents/DQN.py:19,66,118-119]() |
| Categorical DQN | Value distribution modeling | `ATOMS`, `V_MIN`, `V_MAX` | Distributional loss |
| Rainbow | Combines multiple improvements | Multiple flags | Unified implementation |

**Sources:** [agents/DQN.py:13-178](), [02.NStep_DQN.ipynb](), [dqn_devel.py:17-18,21,38-57]()

## Memory Systems and Experience Replay

DQN algorithms rely on experience replay to break correlation between consecutive samples and improve training stability. The system supports multiple replay buffer implementations.

```mermaid
graph TB
    subgraph "Memory Hierarchy"
        BaseMemory["ExperienceReplayMemory<br/>(utils/ReplayMemory.py)"]
        PriorityMemory["PrioritizedReplayMemory<br/>(utils/ReplayMemory.py)"]
        RecurrentMemory["RecurrentExperienceReplayMemory<br/>(utils/ReplayMemory.py)"]
    end
    
    subgraph "Memory Operations"
        Push["push(transition)"]
        Sample["sample(batch_size)"]
        UpdatePriorities["update_priorities()"]
    end
    
    subgraph "Transition Storage"
        State["state (s)"]
        Action["action (a)"]
        Reward["reward (r)"]
        NextState["next_state (s')"]
        Done["done flag"]
    end
    
    subgraph "N-Step Processing"
        NStepBuffer["nstep_buffer"]
        DiscountedReturn["R = Σ γⁱ * r_i"]
        AppendReplay["append_to_replay()"]
    end
    
    BaseMemory --> Push
    BaseMemory --> Sample
    PriorityMemory --> UpdatePriorities
    
    State --> Push
    Action --> Push  
    Reward --> Push
    NextState --> Push
    
    Push --> NStepBuffer
    NStepBuffer --> DiscountedReturn
    DiscountedReturn --> AppendReplay
    AppendReplay --> BaseMemory
```

**N-Step Return Calculation:**
The N-step mechanism accumulates rewards over multiple time steps before storing in replay memory:

```mermaid
graph LR
    subgraph "N-Step Accumulation"
        T1["(s₁, a₁, r₁, s₂)"] --> Buffer["nstep_buffer"]
        T2["(s₂, a₂, r₂, s₃)"] --> Buffer
        T3["(s₃, a₃, r₃, s₄)"] --> Buffer
        Buffer --> Check{"len(buffer) >= N_STEPS"}
        Check -->|Yes| Compute["R = r₁ + γr₂ + γ²r₃"]
        Compute --> Store["store(s₁, a₁, R, s₄)"]
        Store --> PopFirst["buffer.pop(0)"]
    end
```

**Sources:** [agents/DQN.py:68-77,170-175](), [02.NStep_DQN.ipynb:151-161](), [utils/ReplayMemory.py]()

## Training Configuration and Hyperparameters

The DQN family uses a centralized configuration system through the `Config` class, allowing easy experimentation with different hyperparameters and algorithm variants.

```mermaid
graph TB
    subgraph "Configuration System"
        ConfigClass["Config<br/>(utils/hyperparameters.py)"]
        
        subgraph "Core Parameters"
            Gamma["GAMMA = 0.99"]
            LR["LR = 1e-4"]
            BatchSize["BATCH_SIZE = 32"]
            BufferSize["EXP_REPLAY_SIZE = 100000"]
        end
        
        subgraph "Training Control"
            LearnStart["LEARN_START = 10000"]
            MaxFrames["MAX_FRAMES = 1000000"]
            UpdateFreq["UPDATE_FREQ = 1"]
            TargetUpdate["TARGET_NET_UPDATE_FREQ = 1000"]
        end
        
        subgraph "Exploration"
            EpsStart["epsilon_start = 1.0"]
            EpsFinal["epsilon_final = 0.01"]
            EpsDecay["epsilon_decay = 30000"]
            EpsFunc["epsilon_by_frame(λ)"]
        end
        
        subgraph "Variant Specific"
            NSteps["N_STEPS = 1"]
            UseNoisy["USE_NOISY_NETS = False"]
            UsePriority["USE_PRIORITY_REPLAY = False"]
            SigmaInit["SIGMA_INIT = 0.5"]
            PriorityAlpha["PRIORITY_ALPHA = 0.6"]
        end
    end
    
    ConfigClass --> Gamma
    ConfigClass --> LR
    ConfigClass --> BatchSize
    ConfigClass --> BufferSize
    ConfigClass --> LearnStart
    ConfigClass --> MaxFrames
    ConfigClass --> UpdateFreq
    ConfigClass --> TargetUpdate
    ConfigClass --> EpsStart
    ConfigClass --> EpsFinal
    ConfigClass --> EpsDecay
    ConfigClass --> EpsFunc
    ConfigClass --> NSteps
    ConfigClass --> UseNoisy
    ConfigClass --> UsePriority
    ConfigClass --> SigmaInit
    ConfigClass --> PriorityAlpha
```

**Development Training Script:**
The `dqn_devel.py` script demonstrates how to configure and run DQN training:

```mermaid
graph TD
    Script["dqn_devel.py"] --> ConfigSetup["Config setup"]
    ConfigSetup --> EnvSetup["Environment setup<br/>make_atari(), wrap_deepmind()"]
    EnvSetup --> ModelInit["Model initialization"]
    ModelInit --> TrainingLoop["Training loop"]
    
    subgraph "Training Loop Components"
        TrainingLoop --> EpsilonCalc["epsilon = epsilon_by_frame()"]
        EpsilonCalc --> ActionSelect["action = model.get_action()"]
        ActionSelect --> EnvStep["env.step(action)"]
        EnvStep --> ModelUpdate["model.update()"]
        ModelUpdate --> LogReward["Save episode reward"]
        LogReward --> CheckDone{"done?"}
        CheckDone -->|Yes| Reset["env.reset()<br/>model.finish_nstep()"]
        CheckDone -->|No| EpsilonCalc
        Reset --> EpsilonCalc
    end
```

**Epsilon Decay Schedule:**
The exploration strategy uses exponential decay: `ε = ε_final + (ε_start - ε_final) * exp(-frame_idx / decay)`

**Sources:** [dqn_devel.py:14-63,88-116](), [utils/hyperparameters.py](), [agents/DQN.py:14-60]()

## Integration with Core Infrastructure

The DQN algorithm family integrates with shared infrastructure components for maximum code reuse and maintainability.

```mermaid
graph TB
    subgraph "DQN Integration Points"
        DQNAgent["DQN Model<br/>(agents/DQN.py)"]
        BaseAgent["BaseAgent<br/>(agents/BaseAgent.py)"]
        
        subgraph "Shared Infrastructure"
            Networks["Network Architectures<br/>(networks/)"]
            Memory["Memory Systems<br/>(utils/ReplayMemory.py)"]
            Config["Configuration<br/>(utils/hyperparameters.py)"]
            Plotting["Visualization<br/>(utils/plot.py)"]
            Wrappers["Environment Wrappers<br/>(utils/wrappers.py)"]
            Persistence["Model Persistence<br/>(saved_agents/)"]
        end
        
        subgraph "Environment Interface"
            MakeAtari["make_atari()"]
            WrapDeepMind["wrap_deepmind()"]
            WrapPyTorch["WrapPyTorch()"]
            Monitor["bench.Monitor()"]
        end
    end
    
    DQNAgent --> BaseAgent
    DQNAgent --> Networks
    DQNAgent --> Memory
    DQNAgent --> Config
    
    BaseAgent --> Plotting
    BaseAgent --> Persistence
    
    DQNAgent --> MakeAtari
    MakeAtari --> WrapDeepMind
    WrapDeepMind --> WrapPyTorch
    WrapPyTorch --> Monitor
```

**Key Integration Features:**

1. **Inheritance from BaseAgent:** Provides common functionality for logging, model persistence, and training utilities
2. **Modular Network Architecture:** Uses `AtariBody` for feature extraction with algorithm-specific heads
3. **Flexible Memory Systems:** Supports standard, prioritized, and recurrent replay buffers
4. **Environment Preprocessing:** Standard Atari preprocessing pipeline with frame stacking and normalization
5. **Logging and Visualization:** Integrated plotting and monitoring capabilities

**Sources:** [agents/DQN.py:6-8,13-15](), [agents/BaseAgent.py](), [utils/wrappers.py](), [dqn_devel.py:9-12,78-83]()

---

