<!-- source: DeepWiki mcp.deepwiki.com · repo quantumiracle/Popular-RL-Algorithms · page 4 Advanced Features and Extensions · fetched 2026-12-07 -->

# Advanced Features and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SDT/SDT.py](SDT/SDT.py)
- [SDT/__pycache__/SDT.cpython-36.pyc](SDT/__pycache__/SDT.cpython-36.pyc)
- [SDT/__pycache__/sdt_train.cpython-36.pyc](SDT/__pycache__/sdt_train.cpython-36.pyc)
- [SDT/sdt_train.py](SDT/sdt_train.py)
- [img/mp.png](img/mp.png)
- [pmoe_ppo.py](pmoe_ppo.py)
- [pmoe_sac.py](pmoe_sac.py)
- [ppo_continuous_multiprocess2.py](ppo_continuous_multiprocess2.py)
- [ppo_multi.png](ppo_multi.png)
- [sac_v2_multiprocess.py](sac_v2_multiprocess.py)
- [sac_v2_multiprocess_multi_gpu.py](sac_v2_multiprocess_multi_gpu.py)
- [sac_v2_multithread.py](sac_v2_multithread.py)
- [sdt_ppo_gae_discrete.py](sdt_ppo_gae_discrete.py)
- [td3_multiprocess.py](td3_multiprocess.py)

</details>



This document covers the advanced features and experimental extensions implemented in the Popular RL Algorithms repository beyond the standard algorithm implementations. These features enhance the core algorithms with cutting-edge research capabilities, parallel training support, and specialized neural architectures.

For basic algorithm implementations, see [Algorithm Implementations](#2). For shared infrastructure components, see [Common Infrastructure](#3).

## Recurrent Neural Networks

The repository implements LSTM and GRU extensions for several core algorithms to handle sequential observations and partial observability scenarios. These recurrent variants maintain hidden states across timesteps, enabling the agents to remember past information.

### LSTM Policy Networks

The LSTM extensions modify policy networks to include memory cells that can retain information across multiple timesteps. The `sac_v2_lstm.py` implementation demonstrates this pattern:

```mermaid
graph TD
    subgraph "LSTM Policy Architecture"
        State["`State Input`"] --> LSTM_Layer["`LSTM Layer
        (hidden_size, num_layers)`"]
        Hidden_State["`Previous Hidden State`"] --> LSTM_Layer
        LSTM_Layer --> Hidden_Output["`Updated Hidden State`"]
        LSTM_Layer --> Policy_Head["`Policy Head
        (mean, log_std)`"]
        Policy_Head --> Actions["`Action Distribution`"]
    end
    
    subgraph "Memory Management"
        Buffer["`LSTM Buffer`"] --> Store_Hidden["`store_hidden_states()`"]
        Store_Hidden --> Retrieve_Hidden["`get_hidden_states()`"]
        Retrieve_Hidden --> LSTM_Layer
    end
```

**LSTM Integration Pattern**

Sources: [sac_v2_lstm.py:1-400](), [sac_v2_gru.py:1-400](), [rdpg.py:1-300]()

### GRU Policy Networks  

GRU (Gated Recurrent Unit) variants provide a lighter alternative to LSTM with fewer parameters while maintaining memory capabilities. The GRU implementation follows similar patterns but with simplified gating mechanisms.

**Key Implementation Classes:**
- `PolicyNetworkLSTM` - LSTM-based policy network
- `PolicyNetworkGRU` - GRU-based policy network  
- `RecurrentBuffer` - Specialized replay buffer for sequential data

Sources: [sac_v2_gru.py:125-200](), [rdpg.py:150-250]()

### Recurrent DDPG (RDPG)

RDPG extends the DDPG algorithm with recurrent policy and Q-networks, designed for environments with partial observability:

```mermaid
graph LR
    subgraph "RDPG Architecture"
        Obs["`Observation Sequence`"] --> Actor_LSTM["`Actor LSTM`"]
        Actor_LSTM --> Action["`Action`"]
        
        State_Action["`State-Action Pair`"] --> Critic_LSTM["`Critic LSTM`"] 
        Critic_LSTM --> Q_Value["`Q-Value`"]
        
        Actor_LSTM --> Target_Actor["`Target Actor LSTM`"]
        Critic_LSTM --> Target_Critic["`Target Critic LSTM`"]
    end
```

**RDPG Components:**
- `Actor_LSTM` class for recurrent policy networks
- `Critic_LSTM` class for recurrent value networks
- Specialized training loops handling sequence batches

Sources: [rdpg.py:100-150](), [rdpg.py:200-300]()

## Multiprocessing and Parallelization

The repository provides extensive multiprocessing support to accelerate training through parallel environment interaction and distributed computation.

### PPO Multiprocessing Architecture

PPO multiprocessing implements parallel environment rollouts with shared parameter updates:

```mermaid
graph TB
    subgraph "PPO Multiprocessing System"
        Main_Process["`Main Process
        ppo_continuous_multiprocess2.py`"] --> Worker_1["`Worker Process 1
        worker() function`"]
        Main_Process --> Worker_2["`Worker Process 2
        worker() function`"]
        Main_Process --> Worker_N["`Worker Process N
        worker() function`"]
        
        Worker_1 --> Env_1["`Environment 1`"]
        Worker_2 --> Env_2["`Environment 2`"] 
        Worker_N --> Env_N["`Environment N`"]
        
        Worker_1 --> Shared_PPO["`Shared PPO Model
        .share_memory()`"]
        Worker_2 --> Shared_PPO
        Worker_N --> Shared_PPO
        
        Shared_PPO --> Shared_Optimizers["`Shared Adam Optimizers
        ShareParameters()`"]
    end
    
    subgraph "Synchronization"
        Rewards_Queue["`mp.Queue()
        rewards_queue`"] --> Plot_Results["`plot() function`"]
        Worker_1 --> Rewards_Queue
        Worker_2 --> Rewards_Queue
        Worker_N --> Rewards_Queue
    end
```

**Key Multiprocessing Functions:**
- `ShareParameters()` - Shares Adam optimizer states across processes
- `worker()` - Individual worker process function
- `mp.Queue()` - Inter-process communication for rewards

Sources: [ppo_continuous_multiprocess2.py:324-460](), [ppo_continuous_multiprocess2.py:347-400]()

### SAC Multiprocessing Variants

SAC supports multiple parallelization strategies including multiprocessing and multi-GPU training:

**Multiprocessing Implementation:**
- Shared replay buffer via `BaseManager`
- Shared network parameters via `.share_memory()`
- Process-based parallel environment interaction

**Multi-GPU Implementation:**  
- `SharedAdam` optimizer for cross-GPU parameter sharing
- Device-aware tensor operations
- Gradient synchronization across GPUs

```mermaid
graph LR
    subgraph "SAC Multi-GPU Architecture"
        GPU_0["`GPU 0
        device='cuda:0'`"] --> SAC_Trainer_0["`SAC_Trainer
        Worker 0`"]
        GPU_1["`GPU 1  
        device='cuda:1'`"] --> SAC_Trainer_1["`SAC_Trainer
        Worker 1`"]
        
        SAC_Trainer_0 --> Shared_Buffer["`Shared ReplayBuffer
        BaseManager`"]
        SAC_Trainer_1 --> Shared_Buffer
        
        SAC_Trainer_0 --> SharedAdam_Opt["`SharedAdam
        Optimizers`"]
        SAC_Trainer_1 --> SharedAdam_Opt
    end
```

Sources: [sac_v2_multiprocess.py:434-544](), [sac_v2_multiprocess_multi_gpu.py:40-150](), [sac_v2_multithread.py:393-475]()

### Critical Multiprocessing Patterns

**Buffer Isolation for On-Policy Algorithms:**
PPO requires careful buffer management since experience must maintain sequential order per process.

**Parameter Sharing:**
The `ShareParameters()` function ensures Adam optimizer states are synchronized across processes.

**Process Synchronization:**
`mp.Queue()` objects coordinate reward reporting and model saving across workers.

Sources: [ppo_continuous_multiprocess2.py:1-25](), [td3_multiprocess.py:13-50]()

## Research Extensions

The repository implements cutting-edge research extensions that enhance the expressiveness and capabilities of standard RL algorithms.

### Probabilistic Mixture of Experts (PMOE)

PMOE replaces standard Gaussian policies with differentiable Gaussian mixture models, providing more expressive action distributions:

```mermaid
graph TD
    subgraph "PMOE Architecture"
        State_Input["`State Input`"] --> Feature_Network["`Feature Networks
        (linear1, linear2, linear3)`"]
        
        Feature_Network --> Mean_Head["`Mean Linear
        (num_actions * mix_num)`"]
        Feature_Network --> LogStd_Head["`LogStd Parameter
        (num_actions * mix_num)`"] 
        State_Input --> Mixing_Coef["`Mixing Coefficient
        nn.Softmax(-1)`"]
        
        Mean_Head --> GMM_Components["`GMM Components
        Normal(mean, std)`"]
        LogStd_Head --> GMM_Components
        Mixing_Coef --> GMM_Components
        
        GMM_Components --> Action_Sampling["`Action Sampling
        Categorical(mix_coef).sample()`"]
        GMM_Components --> Log_Prob["`Log Probability
        mix_coef @ normal.log_prob()`"]
    end
    
    subgraph "Q-Network Training"
        GMM_Components --> Q_Network["`QNetwork
        match_shape=True`"]
        Q_Network --> Best_Expert["`Best Expert Selection
        max(-1)`"]
        Best_Expert --> Coef_Loss["`Coefficient Loss
        F.mse_loss()`"]
    end
```

**PMOE Core Classes:**
- `Actor` class with `mix_num` experts
- `QNetwork` with `match_shape` parameter for expert evaluation
- Mixing coefficient network with softmax output

**PMOE Training Process:**
1. Sample actions from all mixture components
2. Evaluate Q-values for each expert's actions  
3. Train mixing coefficients toward best-performing expert
4. Update policy and Q-networks jointly

Sources: [pmoe_ppo.py:55-130](), [pmoe_ppo.py:175-240](), [pmoe_sac.py:117-200]()

### Soft Decision Trees (SDT)

SDT implements differentiable decision trees that can be integrated into policy networks, providing interpretable decision-making:

```mermaid
graph TD
    subgraph "SDT Structure"
        Input["`Input + Bias
        _data_augment_()`"] --> Inner_Nodes["`Inner Nodes
        Linear + Sigmoid`"]
        
        Inner_Nodes --> Path_Probabilities["`Path Probabilities
        torch.cat((p, 1-p))`"]
        
        Path_Probabilities --> Tree_Traversal["`Tree Traversal
        _forward() loop`"]
        Tree_Traversal --> Leaf_Probabilities["`Leaf Path Probabilities
        mu tensor`"]
        
        Leaf_Probabilities --> Leaf_Distributions["`Leaf Distributions
        softmax(param)`"]
        Leaf_Distributions --> Output["`Final Output
        leaf_nodes()`"]
        
        Path_Probabilities --> Penalty_Calculation["`Penalty Calculation
        _cal_penalty()`"]
        Penalty_Calculation --> Regularization["`Regularization Loss
        penalty_list coefficients`"]
    end
    
    subgraph "PPO-SDT Integration"
        State["`State Input`"] --> Value_Network["`Value Network
        fc1, fc_v`"]
        State --> SDT_Policy["`SDT Policy
        sdt.forward(LogProb=False)`"]
        SDT_Policy --> Action_Dist["`Action Distribution`"]
    end
```

**SDT Implementation Details:**
- `SDT` class with configurable depth and penalty coefficients
- `_forward()` method implementing differentiable tree traversal
- `_cal_penalty()` computing regularization terms for balanced trees
- Integration with PPO via `sdt_ppo_gae_discrete.py`

**SDT Configuration Parameters:**
- `depth`: Tree depth determining number of leaves (2^depth)
- `lamda`: Penalty coefficient for tree regularization
- `beta`: Temperature parameter for soft decisions
- `greatest_path_probability`: Whether to use max probability path or average

Sources: [SDT/SDT.py:8-140](), [sdt_ppo_gae_discrete.py:10-35](), [SDT/sdt_train.py:14-32]()

### Research Extension Integration Patterns

Both PMOE and SDT follow consistent integration patterns:

1. **Modular Design**: Extensions are implemented as separate classes that can be plugged into existing algorithms
2. **Backward Compatibility**: Standard algorithm interfaces are preserved
3. **Additional Loss Terms**: Extensions introduce auxiliary loss functions (coefficient loss for PMOE, penalty loss for SDT)
4. **Hyperparameter Sensitivity**: Both extensions require careful tuning of additional hyperparameters

**Integration Example - PMOE with PPO:**
The `PMOE_PPO` class demonstrates how research extensions integrate with core algorithms while maintaining the standard PPO training loop.

Sources: [pmoe_ppo.py:118-165](), [pmoe_sac.py:40-120](), [sdt_ppo_gae_discrete.py:22-34]()

---

