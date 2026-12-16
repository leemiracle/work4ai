<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 4 RL Algorithms · fetched 2026-11-13 -->

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c/a2c.py](a2c/a2c.py)
- [a2c/policies.py](a2c/policies.py)
- [deepq_mineral_4way.py](deepq_mineral_4way.py)
- [deepq_mineral_shards.py](deepq_mineral_shards.py)

</details>



This document covers the reinforcement learning algorithms implemented in the pysc2-examples framework. The system provides two main algorithm families: Advantage Actor-Critic (A2C) and Deep Q-Networks (DQN), each tailored for StarCraft II environment integration through PySC2.

For information about the training pipeline that orchestrates these algorithms, see [Core Training Pipeline](#3). For environment setup and integration details, see [Environment Integration](#5).

## Algorithm Architecture Overview

The RL algorithms in this framework are designed with modular components that interface with StarCraft II through specialized action spaces and observation processing.

```mermaid
graph TB
    subgraph "A2C Algorithm"
        A2C_Model["Model Class<br/>a2c.py:30-252"]
        A2C_Runner["Runner Class<br/>a2c.py:254-627"]
        A2C_Policy["CnnPolicy Class<br/>policies.py:10-124"]
    end
    
    subgraph "DQN Algorithms"
        DQN_Shards["deepq_mineral_shards<br/>learn function"]
        DQN_4way["deepq_mineral_4way<br/>learn function"]
        ActWrapper["ActWrapper Class<br/>Model Persistence"]
    end
    
    subgraph "Neural Networks"
        CNN_Policy["CNN Architecture<br/>Conv + FC layers"]
        Q_Networks["Q-Network Models<br/>cnn_to_mlp"]
    end
    
    subgraph "Environment Interface"
        SC2_Actions["sc2_actions.FunctionCall<br/>Action Construction"]
        Observations["Feature Processing<br/>Screen/Minimap"]
    end
    
    A2C_Model --> A2C_Runner
    A2C_Model --> A2C_Policy
    A2C_Policy --> CNN_Policy
    
    DQN_Shards --> ActWrapper
    DQN_4way --> ActWrapper
    DQN_Shards --> Q_Networks
    DQN_4way --> Q_Networks
    
    A2C_Runner --> SC2_Actions
    ActWrapper --> SC2_Actions
    
    CNN_Policy --> Observations
    Q_Networks --> Observations
```

Sources: [a2c/a2c.py:30-252](), [a2c/a2c.py:254-627](), [a2c/policies.py:10-124](), [deepq_mineral_shards.py:97-414](), [deepq_mineral_4way.py:98-496]()

## A2C (Advantage Actor-Critic) Implementation

The A2C implementation consists of three main components that work together to provide policy gradient learning with value function baselines.

### Core Components

| Component | Class | Purpose | Key Features |
|-----------|-------|---------|--------------|
| Training Model | `Model` | Neural network management and training | Multi-head policy, value function, gradient computation |
| Environment Runner | `Runner` | Environment interaction and data collection | Parallel environments, scripted agent integration |
| Policy Network | `CnnPolicy` | CNN-based policy architecture | Spatial action selection, value estimation |

### Model Architecture

The `Model` class implements the core A2C training loop with specialized handling for StarCraft II action spaces:

```mermaid
graph LR
    subgraph "Model Class Structure"
        Init["__init__<br/>Network Setup"]
        Train["train function<br/>Parameter Updates"]
        SaveLoad["save/load<br/>Model Persistence"]
    end
    
    subgraph "Action Heads"
        BaseAction["Base Action<br/>3 discrete actions"]
        XY0["Coordinate XY0<br/>1024 positions"]
        XY1["Coordinate XY1<br/>1024 positions"]
    end
    
    subgraph "Loss Components"
        PolicyLoss["Policy Loss<br/>pg_loss"]
        ValueLoss["Value Loss<br/>vf_loss"]
        Entropy["Entropy Loss<br/>entropy"]
    end
    
    Init --> BaseAction
    Init --> XY0
    Init --> XY1
    
    Train --> PolicyLoss
    Train --> ValueLoss
    Train --> Entropy
```

Sources: [a2c/a2c.py:30-252]()

The model supports mixed training with both scripted agents and learning agents through a masking mechanism [a2c/a2c.py:77-89]().

### Runner Environment Management

The `Runner` class manages parallel environment execution and integrates scripted agent behavior:

```mermaid
graph TD
    subgraph "Runner Execution Flow"
        Reset["Environment Reset<br/>runner.env.reset()"]
        Step["Model Step<br/>model.step()"]
        ScriptLogic["Scripted Agent Logic<br/>common.solve_tsp()"]
        ActionConstruct["Action Construction<br/>construct_action()"]
        EnvStep["Environment Step<br/>env.step()"]
        DataCollection["Data Collection<br/>mb_obs, mb_actions"]
    end
    
    Reset --> Step
    Step --> ScriptLogic
    ScriptLogic --> ActionConstruct
    ActionConstruct --> EnvStep
    EnvStep --> DataCollection
    DataCollection --> Step
```

Sources: [a2c/a2c.py:438-627]()

Key features include:
- Parallel environment execution with `nenv` environments [a2c/a2c.py:268]()
- Integration of scripted agents for the first `nscripts` environments [a2c/a2c.py:465-467]()
- TSP-based path planning through `common.solve_tsp()` [a2c/a2c.py:477-483]()

### Policy Network Architecture

The `CnnPolicy` class defines a CNN-based architecture optimized for spatial decision making:

```mermaid
graph TB
    subgraph "CnnPolicy Architecture"
        Input["Input Tensor<br/>32x32x(3*nstack)"]
        Conv1["Conv Layer c1<br/>32 filters, 5x5"]
        Conv2["Conv Layer c2<br/>64 filters, 3x3"]
        
        subgraph "Policy Heads"
            PI1["Base Policy pi1<br/>3 actions"]
            XY0_Head["XY0 Head<br/>32x32 spatial"]
            XY1_Head["XY1 Head<br/>32x32 spatial"]
        end
        
        ValueHead["Value Head<br/>Single output"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> PI1
    Conv2 --> XY0_Head
    Conv2 --> XY1_Head
    Conv2 --> ValueHead
```

Sources: [a2c/policies.py:37-84]()

The network processes observations through shared convolutional layers [a2c/policies.py:40-56]() and outputs multiple action distributions for different action types.

## DQN (Deep Q-Network) Implementation

The framework provides two DQN variants, each optimized for different action representations in the mineral collection task.

### DQN Variants Comparison

| Variant | Action Space | Observation Size | Key Features |
|---------|--------------|------------------|--------------|
| `deepq_mineral_shards` | Continuous X,Y coordinates | 16x16 screen | Separate X/Y Q-networks, dual replay buffers |
| `deepq_mineral_4way` | 4 discrete directions | 32x32 screen | Single Q-network, screen centering logic |

### Coordinate-Based DQN

The `deepq_mineral_shards.py` implementation learns separate Q-functions for X and Y coordinates:

```mermaid
graph LR
    subgraph "Dual Q-Network Architecture"
        ObsInput["Screen Observation<br/>16x16 binary"]
        QNetX["Q-Network X<br/>deepq_x scope"]
        QNetY["Q-Network Y<br/>deepq_y scope"]
        
        subgraph "Training Components"
            BufferX["Replay Buffer X"]
            BufferY["Replay Buffer Y"]
            TargetX["Target Network X"]
            TargetY["Target Network Y"]
        end
    end
    
    ObsInput --> QNetX
    ObsInput --> QNetY
    
    QNetX --> BufferX
    QNetY --> BufferY
    QNetX --> TargetX
    QNetY --> TargetY
```

Sources: [deepq_mineral_shards.py:196-214]()

The implementation maintains separate replay buffers and target networks for each coordinate dimension [deepq_mineral_shards.py:224-241]().

### Directional DQN

The `deepq_mineral_4way.py` implementation uses discrete directional actions with screen centering:

```mermaid
graph TD
    subgraph "4-Way Action Processing"
        PlayerPos["Player Position<br/>player_x, player_y"]
        ScreenCenter["Screen Centering<br/>shift() function"]
        ActionSelect["Action Selection<br/>0=UP, 1=DOWN, 2=LEFT, 3=RIGHT"]
        CoordCalc["Coordinate Calculation<br/>8-unit movement"]
    end
    
    PlayerPos --> ScreenCenter
    ScreenCenter --> ActionSelect
    ActionSelect --> CoordCalc
```

Sources: [deepq_mineral_4way.py:270-279](), [deepq_mineral_4way.py:322-363]()

Key features include:
- Screen centering logic to keep player in view [deepq_mineral_4way.py:270-279]()
- 8-unit movement steps in cardinal directions [deepq_mineral_4way.py:322-363]()
- Single replay buffer for directional actions [deepq_mineral_4way.py:239]()

### ActWrapper Model Persistence

Both DQN implementations use the `ActWrapper` class for model serialization and loading:

```mermaid
graph LR
    subgraph "ActWrapper Functionality"
        SaveMethod["save() method<br/>Model serialization"]
        LoadMethod["load() method<br/>Model restoration"]
        CallMethod["__call__() method<br/>Action inference"]
    end
    
    subgraph "Persistence Format"
        TempDir["Temporary Directory"]
        ZipFile["ZIP Archive"]
        DillPickle["Dill Serialization"]
    end
    
    SaveMethod --> TempDir
    TempDir --> ZipFile
    ZipFile --> DillPickle
    LoadMethod --> DillPickle
```

Sources: [deepq_mineral_shards.py:36-76](), [deepq_mineral_4way.py:36-76]()

## Training Integration

The algorithms integrate with the training pipeline through standardized `learn` functions that handle hyperparameter configuration and training execution.

### Common Training Parameters

| Parameter | A2C Default | DQN Default | Purpose |
|-----------|-------------|-------------|---------|
| `lr` | 0.25 | 5e-4 | Learning rate |
| `gamma` | 0.99 | 1.0 | Discount factor |
| `nsteps` | 20 | N/A | Rollout length (A2C only) |
| `batch_size` | N/A | 32 | Replay batch size (DQN only) |
| `buffer_size` | N/A | 50000 | Replay buffer size (DQN only) |

### Algorithm Selection Flow

```mermaid
graph TD
    subgraph "Training Pipeline Integration"
        TrainStart["Training Start"]
        AlgoChoice{"Algorithm Choice"}
        
        A2CPath["A2C Path<br/>a2c.learn()"]
        DQNShards["DQN Shards<br/>deepq_mineral_shards.learn()"]
        DQN4Way["DQN 4-Way<br/>deepq_mineral_4way.learn()"]
        
        VecEnv["SubprocVecEnv<br/>Parallel Environments"]
        SingleEnv["SC2Env<br/>Single Environment"]
    end
    
    TrainStart --> AlgoChoice
    AlgoChoice --> A2CPath
    AlgoChoice --> DQNShards
    AlgoChoice --> DQN4Way
    
    A2CPath --> VecEnv
    DQNShards --> SingleEnv
    DQN4Way --> SingleEnv
```

Sources: [a2c/a2c.py:629-747](), [deepq_mineral_shards.py:97-414](), [deepq_mineral_4way.py:98-496]()

The A2C implementation supports parallel environments through `SubprocVecEnv`, while DQN variants operate on single environment instances with experience replay for sample efficiency.

---

