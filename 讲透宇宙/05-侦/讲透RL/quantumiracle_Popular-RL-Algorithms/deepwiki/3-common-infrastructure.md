<!-- source: DeepWiki mcp.deepwiki.com · repo quantumiracle/Popular-RL-Algorithms · page 3 Common Infrastructure · fetched 2026-12-07 -->

# Common Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/__pycache__/buffers.cpython-36.pyc](common/__pycache__/buffers.cpython-36.pyc)
- [common/__pycache__/policy_networks.cpython-36.pyc](common/__pycache__/policy_networks.cpython-36.pyc)
- [common/__pycache__/value_networks.cpython-36.pyc](common/__pycache__/value_networks.cpython-36.pyc)
- [common/buffers.py](common/buffers.py)
- [common/policy_networks.py](common/policy_networks.py)
- [common/value_networks.py](common/value_networks.py)
- [rdpg.py](rdpg.py)

</details>



This document covers the shared components and infrastructure used across multiple reinforcement learning algorithm implementations in the repository. These components provide reusable neural network architectures, experience replay systems, and environment wrappers that form the foundation for various RL algorithms.

For specific algorithm implementations that use this infrastructure, see [Algorithm Implementations](#2). For advanced research extensions built on top of these components, see [Advanced Features and Extensions](#4).

## System Architecture Overview

The common infrastructure serves as the foundational layer that all RL algorithms in the repository depend on. It provides three main categories of shared components:

```mermaid
graph TB
    subgraph "Algorithm Layer"
        SAC["SAC Variants"]
        PPO["PPO Variants"] 
        TD3["TD3"]
        DDPG["DDPG/RDPG"]
        AC["Actor-Critic"]
        DQN["DQN"]
    end
    
    subgraph "Common Infrastructure Layer"
        subgraph "Neural Network Components"
            PolicyNets["Policy Networks<br/>PolicyNetworkBase<br/>DPG_PolicyNetwork<br/>SAC_PolicyNetwork<br/>TD3_PolicyNetwork"]
            ValueNets["Value Networks<br/>ValueNetworkBase<br/>QNetworkBase<br/>ValueNetwork<br/>QNetwork"]
            RecurrentNets["Recurrent Networks<br/>*NetworkLSTM<br/>*NetworkGRU<br/>*NetworkLSTM2"]
        end
        
        subgraph "Experience Replay"
            BasicBuffer["ReplayBuffer"]
            PERBuffer["ReplayBufferPER"]
            LSTMBuffers["ReplayBufferLSTM<br/>ReplayBufferLSTM2<br/>ReplayBufferGRU"]
        end
        
        subgraph "Environment Layer"
            CustomEnvs["Custom Environments<br/>Reacher"]
            Wrappers["Environment Wrappers<br/>NormalizedActions"]
        end
    end
    
    SAC --> PolicyNets
    SAC --> ValueNets
    SAC --> BasicBuffer
    SAC --> PERBuffer
    SAC --> RecurrentNets
    
    PPO --> PolicyNets
    PPO --> ValueNets
    PPO --> BasicBuffer
    
    TD3 --> PolicyNets
    TD3 --> ValueNets
    TD3 --> BasicBuffer
    
    DDPG --> PolicyNets
    DDPG --> ValueNets
    DDPG --> LSTMBuffers
    DDPG --> RecurrentNets
    
    PolicyNets --> CustomEnvs
    ValueNets --> CustomEnvs
    BasicBuffer --> Wrappers
```

**Sources:** [common/policy_networks.py:1-533](), [common/value_networks.py:1-186](), [common/buffers.py:1-221](), [rdpg.py:47-139]()

## Policy Network Architecture

The policy network components provide a hierarchical set of neural network implementations for different types of policies:

```mermaid
graph TB
    subgraph "Policy Network Hierarchy"
        PolicyBase["PolicyNetworkBase<br/>Base class with common functionality"]
        
        subgraph "Deterministic Policies"
            DPG["DPG_PolicyNetwork<br/>Basic deterministic policy"]
            TD3Policy["TD3_PolicyNetwork<br/>TD3-specific deterministic policy"]
        end
        
        subgraph "Stochastic Policies"
            SAC["SAC_PolicyNetwork<br/>Gaussian stochastic policy"]
        end
        
        subgraph "Recurrent Policies"
            DPGLSTM["DPG_PolicyNetworkLSTM<br/>Two-branch LSTM structure"]
            DPGLSTM2["DPG_PolicyNetworkLSTM2<br/>Single-branch LSTM structure"]
            SACLSTM["SAC_PolicyNetworkLSTM<br/>Stochastic LSTM policy"]
            SACGRU["SAC_PolicyNetworkGRU<br/>Stochastic GRU policy"]
        end
    end
    
    PolicyBase --> DPG
    PolicyBase --> TD3Policy
    PolicyBase --> SAC
    PolicyBase --> DPGLSTM
    PolicyBase --> DPGLSTM2
    PolicyBase --> SACLSTM
    PolicyBase --> SACGRU
    
    subgraph "Key Methods"
        Forward["forward(state) -> action/distribution"]
        Evaluate["evaluate(state) -> action + gradients"]
        GetAction["get_action(state) -> action for environment"]
        Sample["sample_action() -> random action"]
    end
    
    PolicyBase -.-> Forward
    PolicyBase -.-> Evaluate
    PolicyBase -.-> GetAction
    PolicyBase -.-> Sample
```

### Core Policy Network Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `PolicyNetworkBase` | Abstract base class | State/action space handling, common interface |
| `DPG_PolicyNetwork` | Deterministic policies | Tanh output activation, noise injection |
| `SAC_PolicyNetwork` | Stochastic policies | Gaussian distribution output, reparameterization trick |
| `TD3_PolicyNetwork` | TD3 algorithm | Deterministic with target policy smoothing |

**Sources:** [common/policy_networks.py:9-38](), [common/policy_networks.py:40-92](), [common/policy_networks.py:299-363](), [common/policy_networks.py:237-296]()

## Value Network Architecture

The value network components provide Q-function and value function approximation:

```mermaid
graph TB
    subgraph "Value Network Hierarchy"
        ValueBase["ValueNetworkBase<br/>Base class for value functions"]
        QBase["QNetworkBase<br/>Base class for Q-functions"]
        
        subgraph "Standard Networks"
            ValueNet["ValueNetwork<br/>State value V(s)"]
            QNet["QNetwork<br/>Action-value Q(s,a)"]
        end
        
        subgraph "Recurrent Networks"
            QLSTM["QNetworkLSTM<br/>Two-branch LSTM Q-network"]
            QLSTM2["QNetworkLSTM2<br/>Single-branch LSTM Q-network"]
            QGRU["QNetworkGRU<br/>GRU-based Q-network"]
        end
    end
    
    ValueBase --> ValueNet
    ValueBase --> QBase
    QBase --> QNet
    QBase --> QLSTM
    QBase --> QLSTM2
    QBase --> QGRU
    
    subgraph "Network Architecture"
        Layers["4-layer MLP<br/>ReLU activations<br/>Linear output"]
        LSTM["LSTM/GRU cells<br/>Sequence processing<br/>Hidden state management"]
        Branching["Two-branch structure<br/>FC + Recurrent branches<br/>Feature fusion"]
    end
    
    ValueNet -.-> Layers
    QNet -.-> Layers
    QLSTM -.-> LSTM
    QLSTM -.-> Branching
    QLSTM2 -.-> LSTM
    QGRU -.-> LSTM
    QGRU -.-> Branching
```

**Sources:** [common/value_networks.py:10-25](), [common/value_networks.py:26-32](), [common/value_networks.py:34-50](), [common/value_networks.py:53-70]()

## Experience Replay Systems

The repository provides multiple replay buffer implementations to support different algorithm requirements:

```mermaid
graph LR
    subgraph "Replay Buffer Types"
        Basic["ReplayBuffer<br/>Standard experience replay<br/>FIFO circular buffer"]
        PER["ReplayBufferPER<br/>Prioritized Experience Replay<br/>TD-error based sampling"]
        
        subgraph "Recurrent Buffers"
            LSTM["ReplayBufferLSTM<br/>Episode-based storage<br/>Previous action tracking"]
            LSTM2["ReplayBufferLSTM2<br/>Hidden state storage<br/>LSTM initialization"]
            GRU["ReplayBufferGRU<br/>GRU hidden states<br/>Episode sequences"]
        end
    end
    
    subgraph "Buffer Operations"
        Push["push() - Store experience"]
        Sample["sample() - Retrieve batch"]
        Update["update_weights() - PER only"]
        Length["get_length() - Buffer size"]
    end
    
    Basic --> Push
    Basic --> Sample
    Basic --> Length
    
    PER --> Push
    PER --> Sample
    PER --> Update
    PER --> Length
    
    LSTM --> Push
    LSTM --> Sample
    LSTM --> Length
    
    LSTM2 --> Push
    LSTM2 --> Sample
    LSTM2 --> Length
    
    GRU --> Push
    GRU --> Sample
    GRU --> Length
```

### Buffer Comparison

| Buffer Type | Storage Unit | Key Features | Use Case |
|-------------|--------------|--------------|----------|
| `ReplayBuffer` | Single transitions | Basic FIFO, uniform sampling | Standard RL algorithms |
| `ReplayBufferPER` | Single transitions | Priority-based sampling | Improved sample efficiency |
| `ReplayBufferLSTM` | Full episodes | Previous action storage | LSTM without hidden states |
| `ReplayBufferLSTM2` | Full episodes | Hidden state initialization | LSTM with state continuity |
| `ReplayBufferGRU` | Full episodes | GRU hidden state support | GRU-based recurrent policies |

**Sources:** [common/buffers.py:8-38](), [common/buffers.py:39-88](), [common/buffers.py:90-125](), [common/buffers.py:126-176](), [common/buffers.py:178-221]()

## Integration Example

The RDPG implementation demonstrates how these common components work together:

```mermaid
graph TB
    subgraph "RDPG Algorithm Integration"
        RDPGClass["RDPG Class<br/>rdpg.py:47-139"]
        
        subgraph "Network Components"
            QNet["QNetworkLSTM2<br/>Q-function approximation"]
            TargetQNet["QNetworkLSTM2<br/>Target Q-network"]
            PolicyNet["DPG_PolicyNetworkLSTM2<br/>Policy network"]
            TargetPolicyNet["DPG_PolicyNetworkLSTM2<br/>Target policy network"]
        end
        
        subgraph "Experience Management"
            Buffer["ReplayBufferLSTM2<br/>Episode storage with hidden states"]
        end
        
        subgraph "Training Loop"
            Sample["Sample episodes from buffer"]
            Forward["Forward pass through networks"]
            Loss["Compute Q-loss and policy loss"]
            Update["Update network parameters"]
            TargetUpdate["Soft update target networks"]
        end
    end
    
    RDPGClass --> QNet
    RDPGClass --> TargetQNet
    RDPGClass --> PolicyNet
    RDPGClass --> TargetPolicyNet
    RDPGClass --> Buffer
    
    Buffer --> Sample
    QNet --> Forward
    PolicyNet --> Forward
    Forward --> Loss
    Loss --> Update
    Update --> TargetUpdate
```

**Key Integration Points:**
- **Network Initialization**: [rdpg.py:52-61]() shows how networks are instantiated with shared parameters
- **Buffer Integration**: [rdpg.py:87-100]() demonstrates sampling and using hidden states
- **Training Loop**: [rdpg.py:85-125]() shows the complete update cycle using common components

**Sources:** [rdpg.py:47-139](), [rdpg.py:52-61](), [rdpg.py:85-125]()

## Component Reusability

The common infrastructure enables code reuse across different algorithm implementations:

| Component Category | Reused By | Benefits |
|-------------------|-----------|----------|
| Policy Networks | SAC variants, TD3, DDPG, PPO | Consistent policy interfaces, shared optimizations |
| Value Networks | All value-based methods | Standardized Q-function approximation |
| Replay Buffers | All off-policy algorithms | Memory-efficient experience storage |
| Recurrent Components | LSTM/GRU variants of any algorithm | Sequential processing capabilities |

The modular design allows algorithms to mix and match components based on their specific requirements, while maintaining consistent interfaces and implementation patterns across the codebase.

**Sources:** [common/policy_networks.py:1-533](), [common/value_networks.py:1-186](), [common/buffers.py:1-221]()

---

