<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 6 Neural Networks · fetched 2026-11-13 -->

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/network/ff_retention.yaml](mava/configs/network/ff_retention.yaml)
- [mava/configs/network/rec_retention.yaml](mava/configs/network/rec_retention.yaml)
- [mava/configs/network/transformer.yaml](mava/configs/network/transformer.yaml)
- [mava/configs/system/mat/mat.yaml](mava/configs/system/mat/mat.yaml)
- [mava/networks/attention.py](mava/networks/attention.py)
- [mava/networks/mat_network.py](mava/networks/mat_network.py)
- [mava/networks/retention.py](mava/networks/retention.py)
- [mava/networks/sable_network.py](mava/networks/sable_network.py)
- [mava/networks/utils/__init__.py](mava/networks/utils/__init__.py)
- [mava/networks/utils/mat/__init__.py](mava/networks/utils/mat/__init__.py)
- [mava/networks/utils/mat/decode.py](mava/networks/utils/mat/decode.py)
- [mava/networks/utils/sable/__init__.py](mava/networks/utils/sable/__init__.py)
- [mava/networks/utils/sable/decode.py](mava/networks/utils/sable/decode.py)
- [mava/networks/utils/sable/encode.py](mava/networks/utils/sable/encode.py)
- [mava/networks/utils/sable/get_init_hstates.py](mava/networks/utils/sable/get_init_hstates.py)
- [mava/networks/utils/sable/positional_encoding.py](mava/networks/utils/sable/positional_encoding.py)
- [mava/systems/mat/anakin/mat.py](mava/systems/mat/anakin/mat.py)
- [mava/systems/mat/types.py](mava/systems/mat/types.py)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sable/types.py](mava/systems/sable/types.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [mava/utils/checkpointing.py](mava/utils/checkpointing.py)
- [mava/utils/jax_utils.py](mava/utils/jax_utils.py)

</details>



This document provides a technical overview of the neural network architectures and components used in the Mava framework for multi-agent reinforcement learning. It covers the core network types, their internal structure, and how they integrate with different algorithms. For details about specific algorithm implementations that use these networks, see [Algorithms](#5).

## Core Network Types

Mava implements four primary neural network architectures that form the foundation of its learning algorithms:

```mermaid
graph TD
    subgraph "Neural Network Architectures"
        FF["Feedforward Networks"]
        RNN["Recurrent Networks"]
        TFM["Transformer Networks"]
        RET["Retention Networks"]
    end
    
    FF --> FFA["FeedForwardActor"]
    FF --> FFV["FeedForwardValueNet"]
    FF --> FFQ["FeedForwardQNet"]
    
    RNN --> RecA["RecurrentActor"]
    RNN --> RecV["RecurrentValueNet"]
    RNN --> RecQ["RecQNetwork"]
    RNN --> SRNN["ScannedRNN"]
    
    TFM --> MAT["MultiAgentTransformer"]
    TFM --> SA["SelfAttention"]
    
    RET --> SR["SimpleRetention"]
    RET --> MSR["MultiScaleRetention"]
    RET --> SABLE["SableNetwork"]
    
    classDef architecure fill:#eee,stroke:#333,stroke-width:1px
    class FF,RNN,TFM,RET architecure
```

Sources: [mava/networks/retention.py](mava/networks/retention.py), [mava/networks/mat_network.py](mava/networks/mat_network.py), [mava/networks/sable_network.py](mava/networks/sable_network.py)

### Feedforward Networks

Feedforward networks are the simplest architecture, processing observations without maintaining internal state. They're suitable for fully observable environments and used in algorithms like FF-IPPO, FF-MAPPO, FF-ISAC, and FF-MASAC.

```mermaid
graph LR
    subgraph "FeedForward Network Structure"
        Input["Observation Input"] --> Torso["Torso Module\n(Feature Extraction)"]
        Torso --> Head["Output Head\n(Distribution/Value)"]
        Head --> Output["Action/Value Output"]
    end
```

Sources: [mava/systems/ppo/anakin/ff_ippo.py:33-34](mava/systems/ppo/anakin/ff_ippo.py:33-34), [mava/systems/sac/anakin/ff_isac.py:35](mava/systems/sac/anakin/ff_isac.py:35)

### Recurrent Networks

Recurrent networks maintain internal state across timesteps, making them effective for partially observable tasks. Mava implements recurrent networks using GRU cells wrapped in a ScannedRNN interface for efficient sequence processing in JAX.

```mermaid
graph TD
    subgraph "RecQNetwork Architecture"
        Input["Obs Sequence (T,B,N,...)"] --> PreTorso["Pre-Torso MLP"]
        PreTorso --> RNN["Scanned RNN (GRU)"]
        RNN --> PostTorso["Post-Torso MLP"]
        PostTorso --> QHead["Q-Value Head"]
        QHead --> QValues["Q-Values (T,B,N,A)"]
        
        HState["Hidden State (B,N,H)"] --> RNN
        RNN --> NewHState["New Hidden State"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:103-114](mava/systems/q_learning/anakin/rec_qmix.py:103-114), [mava/systems/ppo/anakin/rec_ippo.py:33-34](mava/systems/ppo/anakin/rec_ippo.py:33-34)

### Transformer Networks

Transformer networks in Mava use self-attention mechanisms to model complex agent interactions. The Multi-Agent Transformer (MAT) employs an encoder-decoder architecture where the encoder processes observations and the decoder autoregressively generates actions.

```mermaid
graph TD
    subgraph "MAT Architecture"
        Input["Agent Observations"] --> Encoder["Encoder"]
        Encoder --> ValHead["Value Head"]
        ValHead --> Value["Value Function"]
        
        Encoder --> EncRep["Encoder Representation"]
        EncRep --> Decoder["Decoder"]
        PrevActs["Previous Actions"] --> Decoder
        Decoder --> ActHead["Action Head"]
        ActHead --> Actions["Action Distribution"]
    end
    
    subgraph "Encoder Components"
        EncBlock["EncodeBlock"] --> SelfAttn["Self-Attention"]
        SelfAttn --> EncNorm1["LayerNorm"]
        EncNorm1 --> EncFFN["Feed-Forward Network"]
        EncFFN --> EncNorm2["LayerNorm"]
    end
    
    subgraph "Decoder Components"
        DecBlock["DecodeBlock"] --> MaskedAttn["Masked Self-Attention"]
        MaskedAttn --> DecNorm1["LayerNorm"]
        DecNorm1 --> CrossAttn["Cross-Attention"]
        CrossAttn --> DecNorm2["LayerNorm"]
        DecNorm2 --> DecFFN["Feed-Forward Network"]
        DecFFN --> DecNorm3["LayerNorm"]
    end
```

Sources: [mava/networks/mat_network.py:209-279](mava/networks/mat_network.py:209-279), [mava/networks/attention.py:23-77](mava/networks/attention.py:23-77)

### Retention Networks

Retention networks implement a memory mechanism that provides an efficient alternative to attention. Used in the SABLE algorithm, they have a structure similar to transformers but replace attention with a retention mechanism.

```mermaid
graph TD
    subgraph "SABLE Network Architecture"
        Input["Agent Observations"] --> Encoder["Encoder"]
        Encoder --> ValHead["Value Head"]
        ValHead --> Value["Value Function"]
        
        Encoder --> EncRep["Encoder Representation"]
        EncRep --> Decoder["Decoder"]
        PrevActs["Previous Actions"] --> Decoder
        Decoder --> ActHead["Action Head"] 
        ActHead --> Actions["Action Distribution"]
    end
    
    subgraph "Multi-Scale Retention"
        MSR["MultiScaleRetention"] --> SR1["SimpleRetention\n(slow decay)"]
        MSR --> SR2["SimpleRetention\n(medium decay)"]
        MSR --> SR3["SimpleRetention\n(fast decay)"]
        SR1 & SR2 & SR3 --> GN["GroupNorm"]
        GN --> SWG["SwiGLU Gate"]
    end
    
    subgraph "Simple Retention"
        SR["SimpleRetention"] --> QProj["Query Projection"]
        SR --> KProj["Key Projection"] 
        SR --> VProj["Value Projection"]
        QProj & KProj & VProj --> Mem["Memory Mechanism"]
        Mem --> HState["Hidden State Update"]
    end
```

Sources: [mava/networks/retention.py:33-101](mava/networks/retention.py:33-101), [mava/networks/retention.py:216-323](mava/networks/retention.py:216-323), [mava/networks/sable_network.py:346-483](mava/networks/sable_network.py:346-483)

## Network Components

### Torsos and Heads

Mava networks are constructed from reusable components:

```mermaid
graph TD
    subgraph "Network Components"
        Torsos["Feature Extraction Torsos"] 
        Heads["Output Heads"]
    end
    
    Torsos --> MLP["Multi-Layer Perceptron"]
    Torsos --> SwiGLU["SwiGLU Networks"]
    Torsos --> CNN["Convolutional Networks"]
    
    Heads --> DiscHead["Discrete Action Head\n(Categorical)"]
    Heads --> ContHead["Continuous Action Head\n(TanhNormal)"]
    Heads --> ValHead["Value Head"]
    Heads --> QHead["Q-Value Head"]
    
    MLP --> Input["Network Input"]
    Input --> HL1["Hidden Layer 1"]
    HL1 --> Act1["Activation"]
    Act1 --> HL2["Hidden Layer 2"]
    HL2 --> Features["Feature Output"]
    
    Features --> DiscHead
    DiscHead --> Logits["Logits"]
    Logits --> CatDist["Categorical Distribution"]
    
    Features --> ContHead
    ContHead --> Mean["Mean"]
    ContHead --> LogStd["Log Standard Deviation"]
    Mean & LogStd --> TanhDist["TanhNormal Distribution"]
```

Sources: [mava/networks/mat_network.py:35-46](mava/networks/mat_network.py:35-46), [mava/networks/sable_network.py:40-81](mava/networks/sable_network.py:40-81)

### Attention and Retention Mechanisms

```mermaid
graph TD
    subgraph "Memory Mechanisms"
        direction LR
        Attn["Self-Attention"] 
        Ret["Retention"]
    end
    
    Attn --> QKV["Query-Key-Value Projections"]
    QKV --> AttnWeights["Attention Weights\n(softmax(QK^T/√d))"]
    AttnWeights --> WeightedVal["Weighted Values"]
    
    Ret --> QKVRet["Query-Key-Value Projections"]
    QKVRet --> StateUpdate["Hidden State Update\n(KV^T)"]
    QKVRet --> RetOutput["Retention Output\n(Q·State)"]
    
    subgraph "Multi-Scale Retention"
        MSR["Multiple Retention Heads"]
        DecayRates["Different Decay Rates\n(1/32 to 1/512)"]
    end
```

Sources: [mava/networks/attention.py:23-77](mava/networks/attention.py:23-77), [mava/networks/retention.py:33-101](mava/networks/retention.py:33-101)

## Network Initialization and Usage

### Network Initialization

Networks in Mava are initialized using a consistent pattern:

```mermaid
graph TD
    subgraph "Network Initialization Process"
        Config["Configuration from Hydra"] --> NetworkParams["Network Parameters"]
        NetworkParams --> DummyInputs["Generate Dummy Inputs"]
        DummyInputs --> InitKey["Initialize PRNGKey"]
        InitKey --> InitCall["Network.init() Call"]
        InitCall --> Params["Network Parameters"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:96-114](mava/systems/q_learning/anakin/rec_qmix.py:96-114), [mava/systems/mat/anakin/mat.py:350-354](mava/systems/mat/anakin/mat.py:350-354)

### Network Integration with Algorithms

Different networks serve different algorithms:

```mermaid
graph TD
    subgraph "Algorithm-Network Mapping"
        QL["Q-Learning"] --> RecQ["RecQNetwork"]
        QL --> FFQ["FeedForwardQNet"]
        
        PPO["Policy Gradient (PPO)"] --> FFA["FeedForwardActor"]
        PPO --> RecA["RecurrentActor"]
        PPO --> FFV["FeedForwardValueNet"]
        PPO --> RecV["RecurrentValueNet"]
        
        SAC["Actor-Critic (SAC)"] --> FFA
        SAC --> FFQ
        
        MAT["Transformer (MAT)"] --> MATN["MultiAgentTransformer"]
        
        SABLE["Memory-Based (SABLE)"] --> SN["SableNetwork"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py), [mava/systems/mat/anakin/mat.py](mava/systems/mat/anakin/mat.py), [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py), [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)

## Feedforward Networks in Detail

Feedforward networks in Mava process observations directly without maintaining state:

```mermaid
graph LR
    subgraph "Feedforward Network Components"
        Obs["Observation"] --> Torso["Torso (Feature Extractor)"]
        Torso --> ValueHead["Value Function Head"]
        Torso --> PolicyHead["Policy Head"]
        
        ValueHead --> Value["Value Output"]
        PolicyHead --> ActDist["Action Distribution"]
        ActDist --> ActionSample["Action Sample"]
        ActDist --> LogProb["Log Probability"]
    end
```

Implementation example:

Sources: [mava/systems/ppo/anakin/ff_ippo.py:84-90](mava/systems/ppo/anakin/ff_ippo.py:84-90), [mava/systems/ppo/anakin/ff_mappo.py:84-87](mava/systems/ppo/anakin/ff_mappo.py:84-87)

## Recurrent Networks in Detail

Recurrent networks in Mava use a ScannedRNN architecture for efficient sequence processing:

```mermaid
graph TD
    subgraph "Recurrent Network Processing"
        ObsSeq["Observation Sequence (T,B,N,...)"] --> PreProc["Pre-Processing (Batch, Add Dimension)"]
        PreProc --> RNN["ScannedRNN (with GRU)"]
        HiddenState["Previous Hidden State"] --> RNN
        RNN --> NewHState["New Hidden State"]
        RNN --> Features["RNN Features"]
        Features --> Head["Network Head"]
        Head --> Output["Output (Q-Values/Actions)"]
    end
```

The ScannedRNN approach enables efficient training with sequences:

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:341-392](mava/systems/q_learning/anakin/rec_qmix.py:341-392), [mava/systems/ppo/anakin/rec_ippo.py:112-123](mava/systems/ppo/anakin/rec_ippo.py:112-123)

## Transformer Networks in Detail

The MultiAgentTransformer network has distinct encoder and decoder components:

```mermaid
graph TD
    subgraph "MAT Network Architecture"
        Obs["Agent Observations"] --> Encoder["Encoder"]
        Encoder --> Value["Value Function"]
        Encoder --> ObsRep["Observation Representation"]
        ObsRep --> Decoder["Decoder"]
        PrevActions["Previous Actions"] --> ActEmbed["Action Embedding"]
        ActEmbed --> Decoder
        Decoder --> ActionProbs["Action Probabilities"]
    end
    
    subgraph "Autoregressive Action Selection"
        Init["Initial State"] --> A1["Select Action for Agent 1"]
        A1 --> Embed1["Embed Action 1"]
        Embed1 --> A2["Select Action for Agent 2"]
        A2 --> Embed2["Embed Action 2"]
        Embed2 --> A3["...continue for all agents"]
    end
```

The transformer processes agent information using self-attention:

Sources: [mava/networks/mat_network.py:209-279](mava/networks/mat_network.py:209-279), [mava/networks/utils/mat/decode.py](mava/networks/utils/mat/decode.py)

## Retention Networks in Detail

The SABLE network uses retention mechanisms for efficient memory processing:

```mermaid
graph TD
    subgraph "SABLE Retention Mechanism"
        Input["Input"] --> Retention["Retention Block"]
        
        Retention --> QProj["Query Projection"]
        Retention --> KProj["Key Projection"]
        Retention --> VProj["Value Projection"]
        
        KProj --> KVProduct["K·V^T Product"]
        VProj --> KVProduct
        
        KVProduct --> HState["Hidden State"]
        HState --> QHProduct["Q·H Product"]
        QProj --> QHProduct
        
        KVProduct --> InnerChunk["Inner-Chunk Retention"]
        QHProduct --> CrossChunk["Cross-Chunk Retention"]
        
        InnerChunk --> Output["Output"]
        CrossChunk --> Output
    end
    
    subgraph "Multi-Scale Properties"
        MScale["Multiple Retention Heads"]
        Decay["Decay Rates: 1-exp(log(1/32) to log(1/512))"]
        Chunk["Chunk Size Configuration"]
    end
```

The retention mechanism handles time dependencies efficiently:

Sources: [mava/networks/retention.py:33-101](mava/networks/retention.py:33-101), [mava/networks/retention.py:216-323](mava/networks/retention.py:216-323), [mava/networks/sable_network.py:347-483](mava/networks/sable_network.py:347-483)

## Network Configuration

Mava uses Hydra for configuration, with dedicated files for network architectures:

```mermaid
graph LR
    subgraph "Network Configuration"
        Hydra["Hydra Config System"] 
        Defaults["Default Configurations"]
        Override["Command-line Overrides"]
        
        Hydra --> NetworkConfigs["Network Configs"]
        Defaults --> NetworkConfigs
        Override --> NetworkConfigs
        
        NetworkConfigs --> FF["FF Networks"]
        NetworkConfigs --> RNN["RNN Networks"]
        NetworkConfigs --> TF["Transformer"]
        NetworkConfigs --> Ret["Retention"]
    end
```

Sources: [mava/configs/network/ff_retention.yaml](mava/configs/network/ff_retention.yaml), [mava/configs/network/rec_retention.yaml](mava/configs/network/rec_retention.yaml), [mava/configs/network/transformer.yaml](mava/configs/network/transformer.yaml)

## Algorithm-Specific Network Extensions

Different algorithms extend the base networks with specialized components:

```mermaid
graph TD
    subgraph "Algorithm-Specific Extensions"
        QMix["QMIX"] --> Mixer["Mixing Network"]
        SABLE["SABLE"] --> EncoderDecoder["Encoder-Decoder Architecture"]
        MAT["MAT"] --> Autoregressive["Autoregressive Decoder"]
    end
    
    subgraph "Mixing Network (QMIX)"
        AgentQs["Agent Q-Values"] --> MixNet["Hypernetwork Mixer"]
        GlobalState["Global State"] --> MixNet
        MixNet --> TeamQ["Team Q-Value"]
    end
    
    subgraph "SABLE Networks"
        FF["FF-SABLE"] --> AgentMemory["Agent-based Memory"]
        Rec["Recurrent SABLE"] --> TimeMemory["Time-based Memory"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:136-147](mava/systems/q_learning/anakin/rec_qmix.py:136-147), [mava/systems/sable/anakin/ff_sable.py:355-394](mava/systems/sable/anakin/ff_sable.py:355-394), [mava/systems/sable/anakin/rec_sable.py:386-429](mava/systems/sable/anakin/rec_sable.py:386-429)

## Checkpointing Neural Networks

Mava provides functionality to save and restore network parameters:

```mermaid
graph TD
    subgraph "Checkpointing System"
        Train["Training Loop"] --> SaveCheck["Save Checkpoint"]
        SaveCheck --> CheckpointFile["Checkpoint File"]
        CheckpointFile --> LoadCheck["Load Checkpoint"]
        LoadCheck --> Resume["Resume Training"]
        LoadCheck --> Evaluate["Evaluation"]
    end
```

Sources: [mava/utils/checkpointing.py:34-207](mava/utils/checkpointing.py:34-207)

This architecture enables saving and restoring neural network parameters and hidden states, facilitating experiment resumption and policy deployment.

---

