<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 5 Training Infrastructure · fetched 2026-11-13 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/buffer/buffer.py](offlinerlkit/buffer/buffer.py)
- [offlinerlkit/policy_trainer/mb_policy_trainer.py](offlinerlkit/policy_trainer/mb_policy_trainer.py)
- [offlinerlkit/utils/plotter.py](offlinerlkit/utils/plotter.py)
- [offlinerlkit/utils/termination_fns.py](offlinerlkit/utils/termination_fns.py)

</details>



This document covers the core infrastructure components that orchestrate policy training in OfflineRL-Kit. These components include policy trainers, data management systems, neural network modules, and supporting utilities. For specific policy algorithm implementations, see [Policy Implementations](#4). For configuration and experiment management tools, see [Utilities and Tools](#7).

## Training Architecture Overview

The training infrastructure in OfflineRL-Kit is designed around a modular architecture that separates concerns between data management, model components, and training orchestration. The system supports both model-free and model-based offline reinforcement learning paradigms.

```mermaid
graph TB
    subgraph "Training Infrastructure"
        subgraph "Data Layer"
            RealBuf["ReplayBuffer<br/>(Real Data)"]
            FakeBuf["ReplayBuffer<br/>(Generated Data)"]
            Dataset["D4RL Dataset<br/>Loading"]
        end
        
        subgraph "Model Components"
            Actor["Actor Networks<br/>ActorProb"]
            Critic["Critic Networks<br/>Critic, EnsembleCritic"]
            Dynamics["Dynamics Models<br/>EnsembleDynamics"]
        end
        
        subgraph "Training Orchestration"
            MFTrainer["MFPolicyTrainer<br/>Model-Free Training"]
            MBTrainer["MBPolicyTrainer<br/>Model-Based Training"]
        end
        
        subgraph "Policy Integration"
            BasePolicy["BasePolicy<br/>Abstract Interface"]
            MFPolicies["Model-Free Policies<br/>CQL, IQL, EDAC, etc."]
            MBPolicies["Model-Based Policies<br/>RAMBO, MOBILE, MOPO, COMBO"]
        end
        
        subgraph "Support Systems"
            Logger["Logger<br/>Experiment Tracking"]
            TermFns["Termination Functions<br/>Environment-Specific"]
            Plotter["Visualization Tools<br/>Result Plotting"]
        end
    end
    
    Dataset --> RealBuf
    Dynamics --> FakeBuf
    
    Actor --> MFPolicies
    Actor --> MBPolicies
    Critic --> MFPolicies
    Critic --> MBPolicies
    Dynamics --> MBPolicies
    
    BasePolicy --> MFPolicies
    BasePolicy --> MBPolicies
    
    MFPolicies --> MFTrainer
    MBPolicies --> MBTrainer
    
    RealBuf --> MFTrainer
    RealBuf --> MBTrainer
    FakeBuf --> MBTrainer
    
    Logger --> MFTrainer
    Logger --> MBTrainer
    TermFns --> Dynamics
    Plotter --> Logger
```

**Sources:** [offlinerlkit/policy_trainer/mb_policy_trainer.py:1-146](), [offlinerlkit/buffer/buffer.py:1-115]()

## Policy Trainers

Policy trainers are the central orchestration classes that manage the training loop, coordinate data sampling, and handle policy updates. The framework provides specialized trainers for model-free and model-based approaches.

### Model-Based Policy Trainer

The `MBPolicyTrainer` class handles the complex training dynamics required for model-based offline RL, including rollout generation, mixed real/fake data sampling, and dynamics model updates.

```mermaid
graph LR
    subgraph "MBPolicyTrainer Training Loop"
        Init["Initialization<br/>rollout_setting<br/>real_ratio"]
        Rollout["Generate Rollouts<br/>policy.rollout()"]
        RealSample["Sample Real Data<br/>real_buffer.sample()"]
        FakeSample["Sample Fake Data<br/>fake_buffer.sample()"]
        PolicyUpdate["Policy Learning<br/>policy.learn()"]
        DynUpdate["Dynamics Update<br/>policy.update_dynamics()"]
        Eval["Policy Evaluation<br/>_evaluate()"]
        
        Init --> Rollout
        Rollout --> RealSample
        RealSample --> FakeSample
        FakeSample --> PolicyUpdate
        PolicyUpdate --> DynUpdate
        DynUpdate --> Eval
        Eval --> Rollout
    end
    
    subgraph "Data Flow"
        RealBuffer["real_buffer<br/>ReplayBuffer"]
        FakeBuffer["fake_buffer<br/>ReplayBuffer"]
        Policy["policy<br/>BasePolicy"]
        
        RealBuffer --> RealSample
        FakeBuffer --> FakeSample
        Policy --> Rollout
        PolicyUpdate --> Policy
    end
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `rollout_setting` | `Tuple[int, int, int]` | Rollout frequency, batch size, and length |
| `real_ratio` | `float` | Proportion of real vs synthetic data in training batches |
| `dynamics_update_freq` | `int` | Frequency of dynamics model updates |

The trainer coordinates between real and synthetic data through mixed batch sampling:

- **Real data sampling**: `real_sample_size = int(self._batch_size * self._real_ratio)` [offlinerlkit/policy_trainer/mb_policy_trainer.py:74]()
- **Fake data sampling**: `fake_sample_size = self._batch_size - real_sample_size` [offlinerlkit/policy_trainer/mb_policy_trainer.py:75]()
- **Batch composition**: `batch = {"real": real_batch, "fake": fake_batch}` [offlinerlkit/policy_trainer/mb_policy_trainer.py:78]()

**Sources:** [offlinerlkit/policy_trainer/mb_policy_trainer.py:17-119]()

### Model-Free Policy Trainer

While not included in the provided files, the `MFPolicyTrainer` follows a simpler pattern focusing on direct policy learning from offline datasets without synthetic rollouts.

**Sources:** Inferred from system architecture

## Data Management and Buffers

The `ReplayBuffer` class provides efficient storage and sampling of transition data for both real offline datasets and synthetically generated rollouts.

### ReplayBuffer Implementation

```mermaid
graph TB
    subgraph "ReplayBuffer Structure"
        Memory["Memory Arrays<br/>observations<br/>next_observations<br/>actions<br/>rewards<br/>terminals"]
        Pointers["Buffer State<br/>_ptr: current position<br/>_size: current size<br/>_max_size: capacity"]
        Device["Device Management<br/>CPU/GPU tensors"]
    end
    
    subgraph "Core Operations"
        Add["add()<br/>Single transition"]
        AddBatch["add_batch()<br/>Multiple transitions"]
        Sample["sample()<br/>Random batch"]
        Load["load_dataset()<br/>D4RL loading"]
        Normalize["normalize_obs()<br/>Observation normalization"]
    end
    
    Memory --> Add
    Memory --> AddBatch
    Memory --> Sample
    Memory --> Load
    Memory --> Normalize
    Pointers --> Add
    Pointers --> AddBatch
    Device --> Sample
```

**Buffer Configuration:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `buffer_size` | `int` | Maximum number of transitions |
| `obs_shape` | `Tuple` | Observation dimensionality |
| `action_dim` | `int` | Action space dimensionality |
| `device` | `str` | Target device for tensor operations |

**Key Methods:**

- **Data Loading**: `load_dataset()` populates the buffer from D4RL datasets [offlinerlkit/buffer/buffer.py:72-86]()
- **Batch Sampling**: `sample()` returns PyTorch tensors on the specified device [offlinerlkit/buffer/buffer.py:96-106]()
- **Normalization**: `normalize_obs()` standardizes observations and returns statistics [offlinerlkit/buffer/buffer.py:88-94]()

**Sources:** [offlinerlkit/buffer/buffer.py:7-115]()

## Neural Network Modules

The training infrastructure supports modular neural network components that can be composed into different policy architectures. These modules are organized into distinct categories based on their function in the RL pipeline.

### Module Categories

```mermaid
graph TB
    subgraph "Actor Modules"
        ActorProb["ActorProb<br/>Stochastic Policy"]
        ActorDet["ActorDeterministic<br/>Deterministic Policy"]
    end
    
    subgraph "Critic Modules"
        Critic["Critic<br/>Single Q-function"]
        EnsembleCritic["EnsembleCritic<br/>Multiple Q-functions"]
        ValueCritic["ValueCritic<br/>State Value Function"]
    end
    
    subgraph "Dynamics Modules"
        EnsembleDynamics["EnsembleDynamics<br/>Model Ensemble"]
        OracleDynamics["OracleDynamics<br/>True Environment"]
        RNNDynamics["RNNDynamics<br/>Recurrent Models"]
    end
    
    subgraph "Distribution Modules"
        TanhDiag["TanhDiagGaussian<br/>Continuous Actions"]
        DiagGaussian["DiagGaussian<br/>Unbounded Actions"]
        Categorical["Categorical<br/>Discrete Actions"]
    end
    
    ActorProb --> TanhDiag
    ActorProb --> DiagGaussian
    ActorDet --> Critic
    EnsembleCritic --> EnsembleDynamics
```

**Sources:** Inferred from system architecture and policy implementations

## Environment Utilities

### Termination Functions

The framework provides environment-specific termination functions that determine episode boundaries during model-based rollouts. These functions are crucial for maintaining realistic episode dynamics in synthetic data generation.

```mermaid
graph LR
    subgraph "Termination Function Categories"
        Locomotion["Locomotion Tasks<br/>termination_fn_hopper<br/>termination_fn_walker2d<br/>termination_fn_halfcheetah"]
        Manipulation["Manipulation Tasks<br/>termination_fn_pen<br/>terminaltion_fn_door"]
        Navigation["Navigation Tasks<br/>termination_fn_point2denv<br/>termination_fn_ant"]
        General["General Tasks<br/>termination_fn_humanoid<br/>termination_fn_pendulum"]
    end
    
    subgraph "Function Resolution"
        GetTermFn["get_termination_fn(task)<br/>Task-based lookup"]
        ObsUnnorm["obs_unnormalization()<br/>Wrapper for normalized obs"]
    end
    
    Locomotion --> GetTermFn
    Manipulation --> GetTermFn
    Navigation --> GetTermFn
    General --> GetTermFn
    GetTermFn --> ObsUnnorm
```

**Environment-Specific Logic:**

- **Hopper**: Height > 0.7 and angle constraints [offlinerlkit/utils/termination_fns.py:18-30]()
- **Walker2d**: Height bounds (0.8-2.0) and angle limits [offlinerlkit/utils/termination_fns.py:63-75]()
- **Humanoid**: Z-coordinate bounds (1.0-2.0) [offlinerlkit/utils/termination_fns.py:97-104]()

**Sources:** [offlinerlkit/utils/termination_fns.py:1-150]()

## Visualization and Analysis Tools

### Result Plotting System

The `plotter.py` module provides comprehensive visualization capabilities for analyzing training progress and comparing algorithm performance.

```mermaid
graph TB
    subgraph "Plotting Pipeline"
        CSVMerge["merge_csv()<br/>Aggregate multiple runs"]
        DataConv["csv2numpy()<br/>Convert to arrays"]
        Smooth["smooth()<br/>Apply smoothing"]
        PlotFig["plot_figure()<br/>Generate matplotlib plots"]
    end
    
    subgraph "Data Sources"
        LogDir["Log Directories<br/>Multiple experiment runs"]
        CSVFiles["CSV Files<br/>policy_training_progress.csv"]
    end
    
    subgraph "Output Formats"
        MergedCSV["Merged CSV<br/>mean ± std statistics"]
        Figures["Figure Files<br/>PNG/PDF plots"]
    end
    
    LogDir --> CSVMerge
    CSVFiles --> CSVMerge
    CSVMerge --> MergedCSV
    CSVMerge --> DataConv
    DataConv --> Smooth
    Smooth --> PlotFig
    PlotFig --> Figures
```

**Key Features:**

- **Multi-run aggregation**: Combines results across multiple random seeds [offlinerlkit/utils/plotter.py:23-53]()
- **Statistical analysis**: Computes mean and standard deviation across runs [offlinerlkit/utils/plotter.py:46-48]()
- **Configurable smoothing**: Applies convolution-based smoothing to reduce noise [offlinerlkit/utils/plotter.py:64-67]()

**Sources:** [offlinerlkit/utils/plotter.py:1-136]()

---

