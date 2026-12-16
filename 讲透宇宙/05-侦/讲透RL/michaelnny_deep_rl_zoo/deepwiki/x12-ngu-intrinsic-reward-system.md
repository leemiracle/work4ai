<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page NGU Intrinsic Reward System · fetched 2026-12-07 -->

# NGU Intrinsic Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/ngu/run_atari.py](deep_rl_zoo/ngu/run_atari.py)

</details>



## Purpose and Scope

This document explains the intrinsic reward computation system used by the NGU (Never Give Up) algorithm. NGU combines two complementary novelty bonuses to drive exploration: an episodic novelty bonus based on K-nearest neighbors in an embedding space, and a lifelong novelty bonus based on Random Network Distillation (RND). This dual-bonus system enables effective exploration in hard exploration environments like Montezuma's Revenge.

For information about the overall NGU algorithm architecture and multi-policy system, see [NGU Multi-Policy Architecture](#5.3.2). For comparison with other exploration methods like ICM and RND, see [Intrinsic Motivation Systems](#7.3).

## System Overview

The NGU intrinsic reward system computes a combined novelty bonus from two independent sources:

1. **Episodic Novelty Bonus**: Measures novelty within the current episode using K-nearest neighbor similarity in a learned embedding space
2. **Lifelong Novelty Bonus**: Measures long-term novelty across all training using RND prediction error

These bonuses are combined multiplicatively to produce the final intrinsic reward, which is then scaled by a policy-specific parameter β and added to the extrinsic (environment) reward.

```mermaid
graph TB
    subgraph "State Input"
        State["State s_t<br/>(84x84x1 frame)"]
    end
    
    subgraph "Episodic Novelty Path"
        EmbedNet["NguEmbeddingConvNet<br/>Embedding network"]
        EmbedFeature["Embedding vector<br/>φ(s_t, a_t-1)"]
        EpisodicMem["Episodic Memory<br/>K-NN buffer"]
        KNN["K-Nearest Neighbors<br/>Similarity computation"]
        EpisodicBonus["Episodic Bonus<br/>r_episodic"]
    end
    
    subgraph "Lifelong Novelty Path"
        RNDTarget["NGURndConvNet<br/>Target network (fixed)"]
        RNDPredictor["NGURndConvNet<br/>Predictor network (trained)"]
        RNDError["Prediction Error<br/>MSE loss"]
        LifelongBonus["Lifelong Bonus<br/>r_lifelong"]
    end
    
    subgraph "Combination"
        Multiply["Multiply bonuses<br/>r_episodic × r_lifelong"]
        Scale["Scale by β<br/>Policy-specific"]
        IntrinsicReward["Intrinsic Reward<br/>r_int"]
    end
    
    subgraph "Final Reward"
        ExtReward["Extrinsic Reward<br/>r_ext (from env)"]
        TotalReward["Total Reward<br/>r_total = r_ext + β × r_int"]
    end
    
    State --> EmbedNet
    State --> RNDTarget
    State --> RNDPredictor
    
    EmbedNet --> EmbedFeature
    EmbedFeature --> EpisodicMem
    EpisodicMem --> KNN
    KNN --> EpisodicBonus
    
    RNDTarget --> RNDError
    RNDPredictor --> RNDError
    RNDError --> LifelongBonus
    
    EpisodicBonus --> Multiply
    LifelongBonus --> Multiply
    Multiply --> Scale
    Scale --> IntrinsicReward
    
    IntrinsicReward --> TotalReward
    ExtReward --> TotalReward
```

**Diagram 1: NGU Intrinsic Reward Computation Pipeline**

Sources: [deep_rl_zoo/ngu/run_atari.py:180-191]()

## Episodic Novelty Bonus

The episodic novelty bonus measures how novel a state is compared to states recently visited within the current episode. This provides a short-term exploration signal that encourages the agent to visit diverse states within each episode.

### Embedding Network

The episodic novelty system uses `NguEmbeddingConvNet` to map state-action pairs to a learned embedding space. This embedding network is trained to produce controllable representations suitable for K-nearest neighbor comparisons.

**Network Architecture**: The embedding network takes the current state s_t and previous action a_t-1 as input, processes the state through convolutional layers (similar to the standard NatureCNN backbone), and outputs a fixed-dimensional embedding vector φ(s_t, a_t-1).

**Training**: The embedding network is trained using a separate optimizer with learning rate `int_learning_rate` (default 0.0005), alongside the RND predictor network. This allows the embedding to adapt to the task while remaining stable enough for effective similarity comparisons.

Sources: [deep_rl_zoo/ngu/run_atari.py:184](), [deep_rl_zoo/ngu/run_atari.py:187-191]()

### Episodic Memory and K-NN Similarity

The episodic memory stores embeddings of recently visited states within the current episode. When encountering a new state, the system computes its similarity to the K most similar states in memory.

**Memory Management**:
- **Capacity**: `episodic_memory_capacity` (default 3000) limits the maximum number of stored embeddings
- **Reset Policy**: Controlled by `reset_episodic_memory` flag (default True). When True, memory is cleared at the start of each episode. For environments with irreversible choices (like Montezuma's Revenge), this can be disabled to maintain memory across multiple consecutive episodes (meta-episodes)

**K-NN Parameters**:

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| `num_neighbors` | 10 | Number of nearest neighbors (K) to consider |
| `kernel_epsilon` | 0.0001 | Kernel smoothing parameter for similarity computation |
| `cluster_distance` | 0.008 | Threshold distance for determining state clustering |
| `max_similarity` | 8.0 | Maximum similarity value cap |

**Similarity Computation**: The episodic bonus is computed as:

```
r_episodic = 1 / sqrt(∑(d_i + c) / k)
```

where:
- d_i is the squared Euclidean distance to the i-th nearest neighbor
- c is the cluster_distance parameter
- k is num_neighbors

This formula produces high rewards for novel states (far from nearest neighbors) and low rewards for familiar states (close to nearest neighbors).

Sources: [deep_rl_zoo/ngu/run_atari.py:81-93](), [deep_rl_zoo/ngu/run_atari.py:302-307]()

### Embedding Network Integration

```mermaid
graph LR
    subgraph "Actor Process"
        ActorState["State s_t"]
        ActorPrevAction["Previous action a_t-1"]
        ActorEmbedNet["Local copy of<br/>NguEmbeddingConvNet"]
        ActorEmbed["Embedding φ(s_t, a_t-1)"]
        ActorEpisodicMem["Episodic Memory<br/>(per actor)"]
        ActorKNN["K-NN computation"]
        ActorEpisodicReward["r_episodic"]
    end
    
    subgraph "Learner Process"
        LearnerEmbedNet["NguEmbeddingConvNet<br/>(main)"]
        IntrinsicOptim["intrinsic_optimizer<br/>Adam(lr=int_learning_rate)"]
        SharedParams["shared_params dict"]
    end
    
    ActorState --> ActorEmbedNet
    ActorPrevAction --> ActorEmbedNet
    ActorEmbedNet --> ActorEmbed
    ActorEmbed --> ActorEpisodicMem
    ActorEpisodicMem --> ActorKNN
    ActorKNN --> ActorEpisodicReward
    
    LearnerEmbedNet --> IntrinsicOptim
    LearnerEmbedNet --> SharedParams
    SharedParams -.->|"Periodic sync<br/>(at episode start)"| ActorEmbedNet
```

**Diagram 2: Episodic Memory System in Distributed Architecture**

**Implementation Note**: Each actor maintains its own local copy of the embedding network and episodic memory. The embedding network is synchronized from the learner only at the beginning of each episode, not during the episode. This ensures stability of the embedding space during episode execution while still allowing the network to improve over time.

Sources: [deep_rl_zoo/ngu/run_atari.py:289-317]()

## Lifelong Novelty Bonus (RND)

The lifelong novelty bonus uses Random Network Distillation (RND) to measure long-term novelty across all training. RND provides a stationary exploration signal that encourages the agent to visit states that remain unpredictable over time.

### RND Network Architecture

The RND system consists of two identical convolutional networks, `NGURndConvNet`:

1. **Target Network**: Randomly initialized and kept fixed throughout training
2. **Predictor Network**: Trained to predict the target network's output

**Network Structure**: Both networks use the same architecture - a convolutional backbone (similar to NatureCNN) that processes the input state and outputs a fixed-dimensional feature vector.

**Initialization**:
- Target network: Created with `is_target=True` flag, parameters are never updated
- Predictor network: Created with `is_target=False` flag, trained via backpropagation

Sources: [deep_rl_zoo/ngu/run_atari.py:180-181]()

### RND Prediction Error as Novelty

The lifelong novelty bonus is computed as the mean squared error (MSE) between the target and predictor network outputs:

```
r_lifelong = ||f_target(s_t) - f_predictor(s_t)||²
```

**Intuition**: 
- **Novel states**: Predictor has rarely or never seen these states, so prediction error is high
- **Familiar states**: Predictor has been trained on these states many times, so prediction error is low

This provides a stationary exploration bonus that naturally decreases as the agent becomes familiar with different regions of the state space.

### RND Training

The RND predictor network is trained alongside the embedding network using a separate optimizer:

**Optimization Setup**:
```
intrinsic_optimizer = Adam(
    embedding_network.parameters() + rnd_predictor_network.parameters(),
    lr=int_learning_rate,  # default 0.0005
    eps=adam_eps           # default 0.0001
)
```

**Training Process**: During each learner update, the predictor network is trained to minimize the MSE between its output and the fixed target network's output on sampled states. This happens in parallel with training the main Q-network and the embedding network.

Sources: [deep_rl_zoo/ngu/run_atari.py:187-191]()

### RND Network Distribution

```mermaid
graph TB
    subgraph "Learner Process"
        LearnerRNDTarget["rnd_target_network<br/>NGURndConvNet(is_target=True)<br/>(fixed)"]
        LearnerRNDPred["rnd_predictor_network<br/>NGURndConvNet(is_target=False)<br/>(trained)"]
        LearnerIntrinsicOpt["intrinsic_optimizer<br/>Updates predictor"]
        LearnerShared["shared_params dict"]
    end
    
    subgraph "Actor Process 1"
        Actor1RNDTarget["Local RND target<br/>(fixed copy)"]
        Actor1RNDPred["Local RND predictor<br/>(synced periodically)"]
        Actor1State["State s_t"]
        Actor1Error["Prediction error<br/>r_lifelong"]
    end
    
    subgraph "Actor Process N"
        ActorNRNDTarget["Local RND target<br/>(fixed copy)"]
        ActorNRNDPred["Local RND predictor<br/>(synced periodically)"]
        ActorNState["State s_t"]
        ActorNError["Prediction error<br/>r_lifelong"]
    end
    
    LearnerRNDPred --> LearnerIntrinsicOpt
    LearnerRNDPred --> LearnerShared
    
    LearnerShared -.->|"Periodic sync<br/>(at episode start)"| Actor1RNDPred
    LearnerShared -.->|"Periodic sync<br/>(at episode start)"| ActorNRNDPred
    
    Actor1State --> Actor1RNDTarget
    Actor1State --> Actor1RNDPred
    Actor1RNDTarget --> Actor1Error
    Actor1RNDPred --> Actor1Error
    
    ActorNState --> ActorNRNDTarget
    ActorNState --> ActorNRNDPred
    ActorNRNDTarget --> ActorNError
    ActorNRNDPred --> ActorNError
```

**Diagram 3: RND Network Synchronization in Distributed Training**

**Key Points**:
- Each actor has local copies of both RND networks for efficient computation
- RND target network is identical across all actors (same random initialization)
- RND predictor network is synchronized from the learner at episode boundaries, similar to the embedding network
- This design ensures actors use consistent RND bonuses during episode execution

Sources: [deep_rl_zoo/ngu/run_atari.py:294-295]()

## Combined Intrinsic Reward

The final intrinsic reward combines the episodic and lifelong novelty bonuses multiplicatively:

```
r_int = r_episodic × r_lifelong
```

This multiplication is intentional and provides several benefits:
1. **Synergy**: States must be novel both in the current episode AND across the agent's lifetime to receive maximum reward
2. **Filtering**: If either bonus is low, the combined reward is low, preventing exploration of states that are only novel in one dimension
3. **Scaling**: The combined reward naturally scales with both types of novelty

### Policy-Specific Scaling

NGU uses a family of policies with different intrinsic reward scaling factors β. The total reward for each policy is:

```
r_total = r_ext + β × r_int
```

Where β is determined by the policy index:
- `num_policies` (default 32) defines the number of policies
- `policy_beta` (default 0.3) defines the base scaling factor
- Each policy i has β_i = policy_beta^(1 + i/(num_policies-1))

This creates a spectrum of policies from nearly pure exploitation (low β) to heavy exploration (high β).

Sources: [deep_rl_zoo/ngu/run_atari.py:78-79]()

## Reward Discounting

NGU uses separate discount factors for extrinsic and intrinsic rewards:

| Reward Type | Discount Factor | Default Value | Purpose |
|-------------|----------------|---------------|---------|
| Extrinsic | `ext_discount` | 0.997 | Standard episodic return computation |
| Intrinsic | `int_discount` | 0.99 | Shorter-horizon planning for exploration |

The lower intrinsic discount factor (0.99 vs 0.997) encourages the agent to seek nearby novel states rather than planning far into the future for exploration, which is more practical and computationally efficient.

Sources: [deep_rl_zoo/ngu/run_atari.py:65-66]()

## Network Architecture Details

### NguEmbeddingConvNet

The embedding network architecture for episodic memory:

**Purpose**: Transform state-action pairs into a learned embedding space optimized for K-NN similarity comparisons

**Input**: 
- State s_t: (batch, channels, height, width) 
- Previous action a_t-1: (batch,) as integer

**Output**: Embedding vector φ(s_t, a_t-1) of fixed dimension

**Training Target**: The network is trained to produce embeddings that support effective novelty detection via K-NN, typically using a combination of inverse model prediction and contrastive learning objectives.

Sources: [deep_rl_zoo/ngu/run_atari.py:184]()

### NGURndConvNet

The RND network architecture for lifelong novelty:

**Purpose**: Provide a fixed random target for prediction error-based novelty detection

**Architecture**: Convolutional backbone similar to DQN networks, with final output layer producing a feature vector

**Variants**:
- **Target Network**: `is_target=True`, randomly initialized and frozen
- **Predictor Network**: `is_target=False`, trained to match target output

**Input**: State s_t: (batch, channels, height, width)

**Output**: Fixed-dimensional feature vector

Sources: [deep_rl_zoo/ngu/run_atari.py:180-181]()

## Integration with Q-Learning

The intrinsic rewards are integrated into the Q-learning process through the `NguDqnConvNet` network, which takes intrinsic rewards as input:

```mermaid
graph LR
    subgraph "NguNetworkInputs"
        InputState["s_t: Current state"]
        InputAction["a_t-1: Previous action"]
        InputExtReward["ext_r_t: Extrinsic reward"]
        InputIntReward["int_r_t: Intrinsic reward"]
        InputPolicyIndex["policy_index: Which policy"]
        InputHidden["hidden_s: LSTM state"]
    end
    
    subgraph "NguDqnConvNet Processing"
        ConvLayers["Conv layers"]
        LSTM["LSTM layer"]
        MultiHead["Multi-policy Q-heads<br/>(num_policies heads)"]
    end
    
    subgraph "Output"
        QValues["Q-values for selected policy"]
        NewHidden["Updated LSTM state"]
    end
    
    InputState --> ConvLayers
    InputAction --> ConvLayers
    InputExtReward --> LSTM
    InputIntReward --> LSTM
    ConvLayers --> LSTM
    InputHidden --> LSTM
    
    LSTM --> MultiHead
    InputPolicyIndex --> MultiHead
    
    MultiHead --> QValues
    LSTM --> NewHidden
```

**Diagram 4: Intrinsic Reward Integration in NguDqnConvNet**

**Key Design**: The Q-network receives both extrinsic and intrinsic rewards as inputs, along with the policy index. This allows the network to learn different Q-functions for different exploration strategies simultaneously. The LSTM processes the reward stream to maintain temporal context.

Sources: [deep_rl_zoo/ngu/run_atari.py:194-204]()

## Computation Flow

The complete intrinsic reward computation flow in an actor process:

```mermaid
graph TD
    Start["Actor observes state s_t"]
    
    ComputeEmbed["Compute embedding:<br/>φ(s_t, a_t-1) = embedding_network(s_t, a_t-1)"]
    
    AddToMem["Add embedding to<br/>episodic memory"]
    
    KNNSearch["Find K nearest neighbors<br/>in episodic memory"]
    
    ComputeEpisodic["Compute episodic bonus:<br/>r_episodic = 1/sqrt(Σ(d_i+c)/k)"]
    
    ComputeRNDTarget["Compute target features:<br/>f_target = rnd_target_network(s_t)"]
    
    ComputeRNDPred["Compute predicted features:<br/>f_pred = rnd_predictor_network(s_t)"]
    
    ComputeLifelong["Compute lifelong bonus:<br/>r_lifelong = ||f_target - f_pred||²"]
    
    Multiply["Multiply bonuses:<br/>r_int = r_episodic × r_lifelong"]
    
    Scale["Scale by policy β:<br/>r_scaled = β_i × r_int"]
    
    Combine["Add to extrinsic reward:<br/>r_total = r_ext + r_scaled"]
    
    UseInQLearning["Use r_total in Q-learning update"]
    
    Start --> ComputeEmbed
    ComputeEmbed --> AddToMem
    AddToMem --> KNNSearch
    KNNSearch --> ComputeEpisodic
    
    Start --> ComputeRNDTarget
    Start --> ComputeRNDPred
    ComputeRNDTarget --> ComputeLifelong
    ComputeRNDPred --> ComputeLifelong
    
    ComputeEpisodic --> Multiply
    ComputeLifelong --> Multiply
    Multiply --> Scale
    Scale --> Combine
    Combine --> UseInQLearning
```

**Diagram 5: Complete Intrinsic Reward Computation Flow**

Sources: [deep_rl_zoo/ngu/run_atari.py:289-317]()

## Implementation Configuration

### Hyperparameters Summary

The following table summarizes the key hyperparameters for the NGU intrinsic reward system:

| Category | Parameter | Flag Name | Default | Description |
|----------|-----------|-----------|---------|-------------|
| **Episodic Memory** | Capacity | `episodic_memory_capacity` | 3000 | Max embeddings stored per episode |
| | K neighbors | `num_neighbors` | 10 | Number of nearest neighbors for similarity |
| | Kernel epsilon | `kernel_epsilon` | 0.0001 | Smoothing parameter for kernel |
| | Cluster distance | `cluster_distance` | 0.008 | Distance threshold for clustering |
| | Max similarity | `max_similarity` | 8.0 | Upper bound on similarity values |
| | Reset on episode | `reset_episodic_memory` | True | Clear memory at episode start |
| **RND** | - | - | - | Uses default CNN architecture |
| **Optimization** | Intrinsic LR | `int_learning_rate` | 0.0005 | Learning rate for embedding/RND predictor |
| | Adam epsilon | `adam_eps` | 0.0001 | Epsilon for Adam optimizer |
| **Multi-Policy** | Policy beta | `policy_beta` | 0.3 | Base intrinsic reward scaling |
| | Num policies | `num_policies` | 32 | Number of policies in family |
| **Discounting** | Extrinsic discount | `ext_discount` | 0.997 | Discount for extrinsic rewards |
| | Intrinsic discount | `int_discount` | 0.99 | Discount for intrinsic rewards |

Sources: [deep_rl_zoo/ngu/run_atari.py:61-93]()

### Actor-Learner Coordination

The intrinsic reward system operates in a distributed actor-learner architecture:

**Actor Responsibilities**:
- Maintain local copies of embedding and RND networks
- Compute intrinsic rewards in real-time during environment interaction
- Store embeddings in local episodic memory
- Synchronize networks from learner at episode boundaries

**Learner Responsibilities**:
- Train embedding network and RND predictor using collected experience
- Update shared parameters dictionary for actor synchronization
- Optimize intrinsic networks using separate optimizer

**Synchronization Strategy**:
- Actors retrieve updated network parameters from `shared_params` dictionary
- Updates occur at episode start (via `actor_update_interval`), not mid-episode
- This ensures stable intrinsic rewards during episode execution

Sources: [deep_rl_zoo/ngu/run_atari.py:246-253](), [deep_rl_zoo/ngu/run_atari.py:312]()

### Memory Efficiency Considerations

The episodic memory system can consume significant memory, especially with large capacities:

**Memory Usage**: Each embedding is a fixed-size vector (typically 128-512 dimensions). With capacity 3000 and 8 actors, this could store ~24,000 embeddings simultaneously.

**Trade-offs**:
- **Higher capacity**: Better long-term memory within episode, but more memory usage and slower K-NN search
- **Lower capacity**: Faster K-NN, less memory, but may forget distant episode states

**Recommendation**: The default capacity of 3000 is tuned for Atari environments. For longer episodes or environments with more distinct states, consider increasing this value. For memory-constrained systems, reduce to 1000-2000.

Sources: [deep_rl_zoo/ngu/run_atari.py:81]()

---

