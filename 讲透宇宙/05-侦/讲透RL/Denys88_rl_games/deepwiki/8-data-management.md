<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 8 Data Management · fetched 2026-12-07 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/common/datasets.py](rl_games/common/datasets.py)
- [rl_games/common/experience.py](rl_games/common/experience.py)
- [rl_games/configs/smac/v1/3m_torch_sa.yaml](rl_games/configs/smac/v1/3m_torch_sa.yaml)
- [rl_games/configs/smac/v1/5m_vs_6m_sa.yaml](rl_games/configs/smac/v1/5m_vs_6m_sa.yaml)
- [rl_games/envs/smac_env.py](rl_games/envs/smac_env.py)

</details>



## Purpose and Scope

This document covers the data collection, storage, and organization systems used by RL Games algorithms during training and inference. Data management encompasses experience buffers for on-policy algorithms, replay buffers for off-policy algorithms, dataset organization for minibatch training, and data preprocessing utilities.

For information about neural network model architectures and building, see [Neural Networks and Models](#5). For algorithm-specific training procedures, see [Algorithms](#4).

## Experience Collection Systems

RL Games implements different data management strategies depending on whether algorithms are on-policy or off-policy. The framework provides specialized buffer implementations optimized for different use cases.

### On-Policy Experience Buffers

The `ExperienceBuffer` class handles data collection for on-policy algorithms like A2C/PPO, where experiences are collected over a fixed horizon and then used immediately for training.

```mermaid
graph TB
    subgraph "ExperienceBuffer System"
        EB["ExperienceBuffer"]
        EnvInfo["env_info"]
        AlgoInfo["algo_info"]
        TensorDict["tensor_dict"]
        AuxTensor["aux_tensor_dict"]
    end
    
    subgraph "Data Types"
        Obs["obses"]
        States["states"]
        Actions["actions"]
        Rewards["rewards"]
        Values["values"]
        Neglogpacs["neglogpacs"]
        Dones["dones"]
        ActionMasks["action_masks"]
        Mus["mus"]
        Sigmas["sigmas"]
    end
    
    subgraph "Action Space Support"
        Discrete["is_discrete"]
        MultiDiscrete["is_multi_discrete"]  
        Continuous["is_continuous"]
    end
    
    EnvInfo --> EB
    AlgoInfo --> EB
    EB --> TensorDict
    EB --> AuxTensor
    
    TensorDict --> Obs
    TensorDict --> States
    TensorDict --> Actions
    TensorDict --> Rewards
    TensorDict --> Values
    TensorDict --> Neglogpacs
    TensorDict --> Dones
    TensorDict --> ActionMasks
    TensorDict --> Mus
    TensorDict --> Sigmas
    
    EB --> Discrete
    EB --> MultiDiscrete
    EB --> Continuous
```

The `ExperienceBuffer` automatically creates tensors based on environment and algorithm specifications. It supports different action spaces and optional features like central value functions and action masking.

**Sources:** [rl_games/common/experience.py:285-418]()

### Off-Policy Replay Buffers

For off-policy algorithms like SAC, RL Games provides multiple replay buffer implementations with different capabilities and performance characteristics.

```mermaid
graph TB
    subgraph "Replay Buffer Hierarchy"
        RB["ReplayBuffer"]
        PRB["PrioritizedReplayBuffer"]
        VRB["VectorizedReplayBuffer"]
    end
    
    subgraph "Storage Components"
        Obses["_obses"]
        NextObses["_next_obses"]
        Actions["_actions"]
        Rewards["_rewards"]
        Dones["_dones"]
    end
    
    subgraph "Prioritization"
        SumTree["SumSegmentTree"]
        MinTree["MinSegmentTree"]
        Alpha["_alpha"]
        MaxPriority["_max_priority"]
    end
    
    subgraph "Sampling Methods"
        RandomSample["sample()"]
        ProportionalSample["_sample_proportional()"]
        VectorizedSample["VectorizedReplayBuffer.sample()"]
    end
    
    RB --> Obses
    RB --> NextObses
    RB --> Actions
    RB --> Rewards
    RB --> Dones
    
    PRB --> RB
    PRB --> SumTree
    PRB --> MinTree
    PRB --> Alpha
    PRB --> MaxPriority
    
    VRB --> "torch.empty()"
    
    RB --> RandomSample
    PRB --> ProportionalSample
    VRB --> VectorizedSample
```

| Buffer Type | Use Case | Key Features |
|-------------|----------|--------------|
| `ReplayBuffer` | Basic off-policy training | Simple uniform sampling |
| `PrioritizedReplayBuffer` | Improved sample efficiency | Priority-based sampling with importance weights |
| `VectorizedReplayBuffer` | GPU-accelerated training | All operations on GPU tensors |

**Sources:** [rl_games/common/experience.py:10-280]()

## Dataset Organization

### PPO Dataset Management

The `PPODataset` class organizes experience data into minibatches for efficient training, with special handling for RNN-based policies.

```mermaid
graph LR
    subgraph "PPODataset Structure"
        BatchSize["batch_size"]
        MiniBatchSize["minibatch_size"]
        SeqLength["seq_length"]
        IsRNN["is_rnn"]
    end
    
    subgraph "Data Processing"
        ValuesDict["values_dict"]
        Permutation["permutation_indices"]
        SpecialNames["special_names"]
    end
    
    subgraph "Retrieval Methods"
        GetItem["__getitem__()"]
        GetItemRNN["_get_item_rnn()"]
        GetItemRegular["_get_item()"]
        SliceData["_slice_data()"]
    end
    
    subgraph "Data Updates"
        UpdateValues["update_values_dict()"]
        UpdateMuSigma["update_mu_sigma()"]
        ApplyPermutation["apply_permutation()"]
    end
    
    BatchSize --> MiniBatchSize
    MiniBatchSize --> SeqLength
    IsRNN --> GetItem
    
    GetItem --> GetItemRNN
    GetItem --> GetItemRegular
    GetItemRNN --> SliceData
    GetItemRegular --> SliceData
    
    ValuesDict --> UpdateValues
    ValuesDict --> UpdateMuSigma
    Permutation --> ApplyPermutation
```

The dataset handles both regular and RNN training modes, with automatic reshaping for sequence data and optional data permutation for improved training stability.

**Sources:** [rl_games/common/datasets.py:10-95]()

### Multi-Dataset Management

The `DatasetList` class enables training from multiple datasets simultaneously, useful for techniques like experience replay across multiple episodes or environments.

```mermaid
graph TB
    DatasetList["DatasetList"] --> Add["add_dataset()"]
    DatasetList --> Clear["clear()"]
    DatasetList --> GetItem["__getitem__()"]
    DatasetList --> Len["__len__()"]
    
    Add --> DeepCopy["copy.deepcopy()"]
    GetItem --> IndexCalculation["ds_idx = idx % ds_len<br/>in_idx = idx // ds_len"]
```

**Sources:** [rl_games/common/datasets.py:98-115]()

## Data Transformations and Utilities

### Tensor Operations

The `ExperienceBuffer` provides transformation utilities for converting data between different formats and applying operations across the entire buffer.

```mermaid
graph LR
    subgraph "Transformation Methods"
        GetTransformed["get_transformed()"]
        GetTransformedList["get_transformed_list()"]
        TransformOp["transform_op"]
    end
    
    subgraph "Data Update Methods"
        UpdateData["update_data()"]
        UpdateDataRNN["update_data_rnn()"]
    end
    
    subgraph "Space Handling"
        CreateTensor["_create_tensor_from_space()"]
        BoxSpace["gym.spaces.Box"]
        DiscreteSpace["gym.spaces.Discrete"]
        TupleSpace["gym.spaces.Tuple"]
        DictSpace["gym.spaces.Dict"]
    end
    
    GetTransformed --> TransformOp
    GetTransformedList --> TransformOp
    
    CreateTensor --> BoxSpace
    CreateTensor --> DiscreteSpace
    CreateTensor --> TupleSpace
    CreateTensor --> DictSpace
```

**Sources:** [rl_games/common/experience.py:355-418]()

### Environment-Specific Data Processing

Multi-agent environments like SMAC require specialized data preprocessing, including agent ID concatenation and state/observation separation.

```mermaid
graph TB
    subgraph "SMAC Data Processing"
        SMACEnv["SMACEnv"]
        PreprocStateObs["_preproc_state_obs()"]
        ApplyAgentIds["apply_agent_ids"]
        ObsDict["obs_dict"]
    end
    
    subgraph "Agent ID Handling"
        NumAgents["n_agents"]
        OneHotIds["np.eye(num_agents)"]
        Concatenate["np.concatenate()"]
    end
    
    subgraph "Central Value Support"
        UseCentralValue["use_central_value"]
        StateSpace["state_space"]
        ObservationSpace["observation_space"]
    end
    
    SMACEnv --> PreprocStateObs
    PreprocStateObs --> ApplyAgentIds
    ApplyAgentIds --> NumAgents
    NumAgents --> OneHotIds
    OneHotIds --> Concatenate
    
    PreprocStateObs --> UseCentralValue
    UseCentralValue --> ObsDict
    
    SMACEnv --> StateSpace
    SMACEnv --> ObservationSpace
```

**Sources:** [rl_games/envs/smac_env.py:32-46]()

## Configuration Parameters

Data management behavior is controlled through YAML configuration files with algorithm-specific parameters.

| Parameter | Purpose | Example Values |
|-----------|---------|---------------|
| `horizon_length` | On-policy experience collection horizon | 128, 256, 512 |
| `minibatch_size` | Size of training minibatches | 512, 1024, 2048 |
| `mini_epochs` | Number of epochs per experience buffer | 4, 8, 10 |
| `num_actors` | Number of parallel environment instances | 8, 16, 32 |
| `use_action_masks` | Enable action masking support | true, false |
| `central_value` | Use centralized value function | true, false |

### Buffer Size Calculations

The effective buffer size is calculated as:
```
buffer_size = horizon_length × num_actors × num_agents
```

For RNN training, sequence handling requires:
```
num_games_batch = minibatch_size ÷ seq_length
```

**Sources:** [rl_games/configs/smac/v1/3m_torch_sa.yaml:35-46](), [rl_games/configs/smac/v1/5m_vs_6m_sa.yaml:35-47]()

## Data Flow During Training

```mermaid
graph TB
    subgraph "Environment Interaction"
        VecEnv["Vectorized Environment"]
        EnvStep["Environment Steps"]
        ObsRewards["Observations & Rewards"]
    end
    
    subgraph "Data Collection"
        ExperienceBuffer["ExperienceBuffer"]
        ReplayBuffer["ReplayBuffer"]
        UpdateData["update_data()"]
        AddExperience["add()"]
    end
    
    subgraph "Dataset Creation"
        PPODataset["PPODataset"]
        UpdateValues["update_values_dict()"]
        ApplyPermutation["apply_permutation()"]
    end
    
    subgraph "Training Loop"
        Minibatch["Minibatch Sampling"]
        PolicyUpdate["Policy Updates"]
        ValueUpdate["Value Updates"]
    end
    
    VecEnv --> EnvStep
    EnvStep --> ObsRewards
    
    ObsRewards --> UpdateData
    ObsRewards --> AddExperience
    UpdateData --> ExperienceBuffer
    AddExperience --> ReplayBuffer
    
    ExperienceBuffer --> UpdateValues
    UpdateValues --> PPODataset
    PPODataset --> ApplyPermutation
    
    PPODataset --> Minibatch
    ReplayBuffer --> Minibatch
    Minibatch --> PolicyUpdate
    Minibatch --> ValueUpdate
```

**Sources:** [rl_games/common/experience.py:285-418](), [rl_games/common/datasets.py:10-95]()

---

