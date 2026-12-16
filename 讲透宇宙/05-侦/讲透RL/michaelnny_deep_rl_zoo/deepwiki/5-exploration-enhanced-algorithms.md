<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · page 5 Exploration-Enhanced Algorithms · fetched 2026-12-07 -->

# Exploration-Enhanced Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/agent57/agent.py](deep_rl_zoo/agent57/agent.py)
- [deep_rl_zoo/agent57/run_atari.py](deep_rl_zoo/agent57/run_atari.py)
- [deep_rl_zoo/ngu/agent.py](deep_rl_zoo/ngu/agent.py)
- [deep_rl_zoo/ngu/run_atari.py](deep_rl_zoo/ngu/run_atari.py)
- [deep_rl_zoo/nonlinear_bellman.py](deep_rl_zoo/nonlinear_bellman.py)
- [deep_rl_zoo/ppo_icm/agent.py](deep_rl_zoo/ppo_icm/agent.py)

</details>



## Purpose and Scope

This document provides an overview of exploration-enhanced reinforcement learning algorithms that address hard exploration problems through intrinsic motivation. These algorithms augment standard RL objectives with curiosity-driven exploration mechanisms to solve environments with sparse rewards, such as Montezuma's Revenge and other challenging Atari games.

This page covers the common architectural patterns and intrinsic motivation systems shared across four implemented algorithms: PPO-ICM, PPO-RND, NGU, and Agent57. For implementation details of each algorithm, see their respective child pages: [PPO-ICM](#5.1), [PPO-RND](#5.2), [NGU](#5.3), and [Agent57](#5.4). For base algorithm implementations without exploration enhancements, see [Policy-Based Algorithms](#4) and [Value-Based Algorithms](#3).

## The Hard Exploration Problem

Standard RL algorithms struggle in environments where rewards are sparse or delayed. In such environments, random exploration is insufficient to discover meaningful behavior within reasonable training time. Exploration-enhanced algorithms address this by providing **intrinsic rewards** that encourage the agent to visit novel states, independent of extrinsic task rewards.

### Algorithm Overview

The repository implements four exploration-enhanced algorithms:

| Algorithm | Base Method | Intrinsic Reward Mechanism | Key Innovation |
|-----------|-------------|---------------------------|----------------|
| **PPO-ICM** | PPO (policy gradient) | Forward/inverse prediction models | Curiosity via prediction error |
| **PPO-RND** | PPO (policy gradient) | Random network distillation | Dual value heads (ext/int) |
| **NGU** | Q-learning (R2D2) | Episodic + lifelong novelty | Multi-policy learning |
| **Agent57** | Q-learning (NGU) | Episodic + lifelong novelty | Meta-controller, dual Q-networks |

Sources: [deep_rl_zoo/ppo_icm/agent.py:1-25](), [deep_rl_zoo/ngu/run_atari.py:15-18](), [deep_rl_zoo/agent57/run_atari.py:15-18]()

## Common Intrinsic Motivation Systems

All exploration-enhanced algorithms in this codebase share a set of intrinsic motivation mechanisms. These systems provide bonus rewards for visiting novel or uncertain states.

### Intrinsic Reward Types

```mermaid
graph TB
    subgraph "Intrinsic Motivation Systems"
        ICM["ICM Module<br/>(Intrinsic Curiosity Module)"]
        RND["RND Module<br/>(Random Network Distillation)"]
        Episodic["Episodic Bonus Module<br/>(K-NN in Embedding Space)"]
        
        subgraph "ICM Components"
            InvModel["Inverse Model<br/>Predict a_t from s_t, s_t+1"]
            FwdModel["Forward Model<br/>Predict φ(s_t+1) from φ(s_t), a_t"]
        end
        
        subgraph "RND Components"
            RndTarget["Target Network<br/>(Fixed Random)"]
            RndPredictor["Predictor Network<br/>(Learned)"]
        end
        
        subgraph "Episodic Components"
            EmbedNet["Embedding Network<br/>(Controllable Features)"]
            KNN["K-NN Similarity<br/>(Episodic Memory)"]
        end
        
        ICM --> InvModel
        ICM --> FwdModel
        RND --> RndTarget
        RND --> RndPredictor
        Episodic --> EmbedNet
        Episodic --> KNN
        
        InvModel --> |"Cross-entropy loss"| IcmLoss["ICM Loss"]
        FwdModel --> |"MSE prediction error"| IcmLoss
        FwdModel --> |"Scaled prediction error"| IntReward1["Intrinsic Reward"]
        
        RndPredictor --> |"MSE vs target"| RndLoss["RND Loss"]
        RndPredictor --> |"Prediction error"| IntReward2["Lifelong Bonus"]
        
        KNN --> |"1 / sqrt(visits) + c"| IntReward3["Episodic Bonus"]
    end
    
    subgraph "Algorithm Usage"
        PPOICM["PPO-ICM<br/>Uses: ICM"]
        PPORND["PPO-RND<br/>Uses: RND"]
        NGU["NGU<br/>Uses: RND + Episodic"]
        Agent57["Agent57<br/>Uses: RND + Episodic"]
    end
    
    ICM -.-> PPOICM
    RND -.-> PPORND
    RND -.-> NGU
    RND -.-> Agent57
    Episodic -.-> NGU
    Episodic -.-> Agent57
```

**Diagram: Intrinsic Motivation Systems and Their Components**

Sources: [deep_rl_zoo/ppo_icm/agent.py:372-426](), [deep_rl_zoo/ngu/agent.py:228-246](), [deep_rl_zoo/agent57/agent.py:261-277]()

### ICM (Intrinsic Curiosity Module)

The ICM module generates intrinsic rewards based on the agent's inability to predict consequences of its actions. It consists of:

- **Inverse Model**: Predicts action `a_t` from consecutive states `s_t` and `s_t+1`
- **Forward Model**: Predicts feature representation `φ(s_t+1)` from `φ(s_t)` and `a_t`

The intrinsic reward is proportional to the forward model's prediction error:

```
r_int = λ * ||φ_pred(s_t+1) - φ(s_t+1)||²
```

The inverse model acts as a regularizer, forcing the feature representation to encode information relevant to action prediction.

**Implementation**: [deep_rl_zoo/ppo_icm/agent.py:372-426]()

Sources: [deep_rl_zoo/ppo_icm/agent.py:46-51](), [deep_rl_zoo/ppo_icm/agent.py:372-426]()

### RND (Random Network Distillation)

RND provides a lifelong novelty bonus by training a predictor network to match the output of a fixed random target network. States the agent has rarely visited will have high prediction error.

- **Target Network**: Fixed random network that never trains
- **Predictor Network**: Trained to match target network outputs

The lifelong bonus is the prediction error, normalized by running statistics:

```
bonus_lifelong = ||predictor(normalize(s_t)) - target(normalize(s_t))||²
```

RND rewards are normalized and clipped to maintain stable learning.

**Implementation**: [deep_rl_zoo/ngu/agent.py:746-766](), [deep_rl_zoo/agent57/agent.py:823-843]()

Sources: [deep_rl_zoo/ngu/run_atari.py:179-185](), [deep_rl_zoo/ngu/agent.py:240-245]()

### Episodic Bonus Module

The episodic bonus encourages within-episode exploration using a K-nearest neighbors approach in a learned embedding space:

1. Store embedding vectors for visited states in episodic memory
2. For new state `s_t`, find K nearest neighbors in embedding space
3. Compute bonus inversely proportional to similarity with neighbors

The episodic bonus formula:

```
bonus_episodic = 1 / (√(visits) + c)
```

where `visits` is derived from K-NN kernel density estimation with controllable episodic memory.

**Implementation**: [deep_rl_zoo/ngu/agent.py:287-289](), [deep_rl_zoo/agent57/agent.py:324-326]()

Sources: [deep_rl_zoo/ngu/agent.py:228-237](), [deep_rl_zoo/agent57/agent.py:261-269]()

## Architecture Comparison

### PPO-ICM Architecture

```mermaid
graph LR
    subgraph "PPO-ICM Components"
        Actor["Actor<br/>(Parallel Data Collection)"]
        Learner["Learner<br/>(Centralized Learning)"]
        
        PolicyNet["ActorCriticNetwork<br/>(π, V)"]
        IcmNet["IcmNetwork<br/>(Inverse, Forward Models)"]
        
        Storage["Transition Storage<br/>(On-policy)"]
        
        Actor --> |"Collect (s,a,r,s')"| Storage
        Storage --> |"Batch sampling"| Learner
        
        Learner --> PolicyNet
        Learner --> IcmNet
        
        PolicyNet --> |"PPO clipped loss"| PolicyLoss["Policy + Value Loss"]
        IcmNet --> |"Inverse + forward loss"| IcmLoss["ICM Loss"]
        
        IcmNet --> |"Intrinsic reward"| PolicyLoss
    end
```

**Diagram: PPO-ICM Architecture with Intrinsic Curiosity Module**

PPO-ICM extends standard PPO by:
- Training an ICM module alongside the policy network
- Augmenting GAE advantages with intrinsic rewards
- Using separate optimizers for policy and ICM networks
- Normalizing intrinsic rewards with running statistics

**Key Classes**:
- `Actor`: [deep_rl_zoo/ppo_icm/agent.py:63-170]()
- `Learner`: [deep_rl_zoo/ppo_icm/agent.py:172-552]()

Sources: [deep_rl_zoo/ppo_icm/agent.py:63-170](), [deep_rl_zoo/ppo_icm/agent.py:172-552]()

### NGU Architecture

```mermaid
graph TB
    subgraph "NGU Multi-Component Architecture"
        Actor["Actor<br/>(Rank-based ε-greedy)"]
        Learner["Learner<br/>(Q-learning + Retrace)"]
        
        QNet["NguDqnConvNet<br/>(LSTM Q-network)"]
        EmbedNet["NguEmbeddingConvNet<br/>(Action Prediction)"]
        RndTarget["NGURndConvNet<br/>(Fixed Target)"]
        RndPredictor["NGURndConvNet<br/>(Learned Predictor)"]
        
        EpisodicMem["EpisodicBonusModule<br/>(K-NN Memory)"]
        LifelongMod["RndLifeLongBonusModule<br/>(RND-based)"]
        
        PrioReplay["PrioritizedReplay<br/>(Unroll Sequences)"]
        
        Actor --> |"Unrolled transitions"| PrioReplay
        PrioReplay --> |"Sample batch"| Learner
        
        Actor --> EpisodicMem
        Actor --> LifelongMod
        
        EpisodicMem --> |"Episodic bonus"| IntrinsicReward["r_int = episodic * clip(lifelong, 1, 5)"]
        LifelongMod --> |"Lifelong bonus"| IntrinsicReward
        
        Learner --> QNet
        Learner --> EmbedNet
        Learner --> RndPredictor
        
        QNet --> |"Transformed retrace"| QLoss["Q-learning Loss"]
        EmbedNet --> |"Inverse prediction"| EmbedLoss["Embedding Loss"]
        RndPredictor --> |"MSE vs target"| RndLoss["RND Loss"]
    end
    
    subgraph "Multi-Policy System"
        Policies["32 Policies<br/>(Different β values)"]
        PolicySelect["Random Selection<br/>(Per Episode)"]
        
        Policies --> PolicySelect
        PolicySelect --> |"β ∈ [0, 0.3]"| Actor
    end
```

**Diagram: NGU Architecture with Dual Intrinsic Bonus and Multi-Policy Learning**

NGU (Never Give Up) is a Q-learning algorithm with:
- **Dual intrinsic rewards**: Episodic (short-term novelty) + lifelong (long-term novelty)
- **Multi-policy learning**: 32 policies with different intrinsic reward scales (β values)
- **LSTM-based Q-network**: Handles partial observability
- **Retrace loss**: Off-policy correction with importance sampling
- **Transformed Bellman operators**: Signed hyperbolic transform for stability

**Key Classes**:
- `Actor`: [deep_rl_zoo/ngu/agent.py:90-415]()
- `Learner`: [deep_rl_zoo/ngu/agent.py:417-892]()

Sources: [deep_rl_zoo/ngu/agent.py:90-415](), [deep_rl_zoo/ngu/agent.py:417-892](), [deep_rl_zoo/ngu/run_atari.py:177-178]()

### Agent57 Architecture

```mermaid
graph TB
    subgraph "Agent57 Extended Architecture"
        Actor["Actor<br/>(UCB-based Policy Selection)"]
        Learner["Learner<br/>(Dual Q-learning)"]
        
        ExtQNet["Extrinsic Q-Network<br/>(LSTM-based)"]
        IntQNet["Intrinsic Q-Network<br/>(LSTM-based)"]
        EmbedNet["NguEmbeddingConvNet"]
        RndTarget["NGURndConvNet (Fixed)"]
        RndPredictor["NGURndConvNet (Learned)"]
        
        EpisodicMem["EpisodicBonusModule"]
        LifelongMod["RndLifeLongBonusModule"]
        
        MetaController["SimplifiedSlidingWindowUCB<br/>(Policy Meta-Controller)"]
        
        PrioReplay["PrioritizedReplay<br/>(Unroll Sequences)"]
        
        Actor --> |"Unrolled transitions"| PrioReplay
        PrioReplay --> |"Sample batch"| Learner
        
        Actor --> EpisodicMem
        Actor --> LifelongMod
        Actor --> MetaController
        
        MetaController --> |"Select policy j"| PolicyIndex["Policy Index j<br/>(β_j, γ_j)"]
        PolicyIndex --> Actor
        
        EpisodicMem --> |"Episodic bonus"| IntrinsicReward["r_int = episodic * clip(lifelong, 1, 5)"]
        LifelongMod --> |"Lifelong bonus"| IntrinsicReward
        
        Learner --> ExtQNet
        Learner --> IntQNet
        Learner --> EmbedNet
        Learner --> RndPredictor
        
        ExtQNet --> |"Retrace loss"| ExtQLoss["Extrinsic Q Loss"]
        IntQNet --> |"Retrace loss"| IntQLoss["Intrinsic Q Loss"]
        EmbedNet --> |"Inverse prediction"| EmbedLoss["Embedding Loss"]
        RndPredictor --> |"MSE vs target"| RndLoss["RND Loss"]
        
        ExtQLoss --> |"0.8 weight"| TotalLoss["Combined Loss"]
        IntQLoss --> |"0.2 weight"| TotalLoss
    end
    
    subgraph "Q-value Transformation"
        ExtQ["Q_ext(s,a)"]
        IntQ["Q_int(s,a)"]
        
        ExtQ --> |"h^-1"| TransformExt["Signed parabolic"]
        IntQ --> |"h^-1"| TransformInt["Signed parabolic"]
        
        TransformExt --> Combine["β * Q'_int + Q'_ext"]
        TransformInt --> Combine
        
        Combine --> |"h"| FinalQ["Q_combined = h(h^-1(Q_ext) + β*h^-1(Q_int))"]
    end
```

**Diagram: Agent57 Architecture with Meta-Controller and Dual Q-Networks**

Agent57 extends NGU with:
- **Dual Q-networks**: Separate networks for extrinsic and intrinsic rewards
- **Transformed Q-value combination**: Uses signed hyperbolic/parabolic transforms
- **Meta-controller**: Sliding Window UCB algorithm for adaptive policy selection
- **Policy family**: 32 policies with joint (β, γ) parameterization
- **Adaptive exploration**: UCB balances exploration vs exploitation across policy family

**Key Classes**:
- `Actor`: [deep_rl_zoo/agent57/agent.py:107-467]()
- `Learner`: [deep_rl_zoo/agent57/agent.py:469-986]()
- `compute_transformed_q`: [deep_rl_zoo/agent57/agent.py:89-98]()

Sources: [deep_rl_zoo/agent57/agent.py:107-467](), [deep_rl_zoo/agent57/agent.py:469-986](), [deep_rl_zoo/agent57/agent.py:89-98]()

## Shared Training Infrastructure

All exploration-enhanced algorithms use the distributed actor-learner architecture described in [Distributed Training Architecture](#7.1).

### Actor-Learner Communication Pattern

```mermaid
graph LR
    subgraph "Multiple Actor Processes"
        Actor1["Actor 0<br/>(Low ε)"]
        Actor2["Actor 1"]
        ActorN["Actor N-1<br/>(High ε)"]
    end
    
    subgraph "Shared Resources"
        DataQueue["multiprocessing.Queue<br/>(Transition Unrolls)"]
        SharedParams["manager.dict<br/>{'network': state_dict,<br/>'embedding_network': state_dict,<br/>'rnd_predictor_network': state_dict}"]
    end
    
    subgraph "Learner Process"
        Learner["Learner<br/>(Update Networks)"]
        Replay["PrioritizedReplay<br/>(Store Unrolls)"]
    end
    
    Actor1 --> |"Put unrolls"| DataQueue
    Actor2 --> |"Put unrolls"| DataQueue
    ActorN --> |"Put unrolls"| DataQueue
    
    DataQueue --> |"Get items"| Replay
    Replay --> |"Sample batches"| Learner
    
    Learner --> |"Update params"| SharedParams
    SharedParams -.-> |"Sync (periodic)"| Actor1
    SharedParams -.-> |"Sync (periodic)"| Actor2
    SharedParams -.-> |"Sync (periodic)"| ActorN
```

**Diagram: Distributed Actor-Learner Communication for Exploration Algorithms**

**Key Implementation Details**:
- Actors run on separate processes (sometimes on separate GPUs)
- Each actor maintains local copies of networks (no gradients)
- Actors send **unrolled sequences** (not individual transitions) to the queue
- Learner updates networks and publishes state dicts to shared memory
- Actors synchronize parameters periodically (e.g., every 100 steps)

**Actor Update Pattern**: [deep_rl_zoo/ngu/agent.py:370-391](), [deep_rl_zoo/agent57/agent.py:427-448]()

Sources: [deep_rl_zoo/ngu/run_atari.py:240-253](), [deep_rl_zoo/agent57/run_atari.py:250-263](), [deep_rl_zoo/ngu/agent.py:370-391]()

## Multi-Policy Learning

NGU and Agent57 implement multi-policy learning to balance exploration and exploitation. Instead of a single policy, they maintain a family of policies with different intrinsic reward scaling factors.

### Policy Family Parameterization

The policy family is parameterized by two values:
- **β (beta)**: Intrinsic reward scale, controls exploration intensity
- **γ (gamma)**: Discount factor, affects time horizon

```python
# From distributed.py (not shown in files but referenced in code)
# NGU and Agent57 use 32 policies with:
# - β values ranging from 0 (pure exploitation) to 0.3 (high exploration)
# - γ values ranging from int_discount to ext_discount
```

**Policy Selection**:
- **NGU**: Random policy selection at episode start
- **Agent57**: UCB-based meta-controller selects policy adaptively

### Agent57 Meta-Controller

Agent57's meta-controller uses a Sliding Window UCB (Upper Confidence Bound) algorithm to select policies:

```mermaid
graph TD
    subgraph "Meta-Controller Operation"
        EpisodeEnd["Episode Ends<br/>(Returns R)"]
        Update["Update Statistics<br/>(Policy j, Return R)"]
        
        UCB["Sliding Window UCB<br/>(Window Size = 90)"]
        
        EpisodeEnd --> Update
        Update --> UCB
        
        UCB --> |"Exploitation"| MaxReward["Select policy with<br/>highest mean return"]
        UCB --> |"Exploration (ε=0.5)"| RandomPolicy["Select random policy"]
        
        MaxReward --> |"With UCB bonus"| PolicySelect["Selected Policy j"]
        RandomPolicy --> PolicySelect
        
        PolicySelect --> |"Use (β_j, γ_j)"| NextEpisode["Next Episode"]
    end
    
    subgraph "UCB Formula"
        Formula["UCB_j = μ_j + β_ucb * √(log(N) / n_j)"]
        
        Mu["μ_j: Mean return of policy j"]
        N["N: Total episodes"]
        Nj["n_j: Episodes using policy j"]
        BetaUCB["β_ucb: Exploration coefficient"]
        
        Mu --> Formula
        N --> Formula
        Nj --> Formula
        BetaUCB --> Formula
    end
```

**Diagram: Agent57 Meta-Controller UCB Algorithm**

**Implementation**: The `SimplifiedSlidingWindowUCB` class maintains:
- Sliding window of recent episode returns for each policy
- Counters for how often each policy was used
- UCB scores computed per policy

**Key Methods**:
- `update(policy_index, return)`: Update statistics after episode
- `sample()`: Select next policy using UCB or ε-random

Sources: [deep_rl_zoo/agent57/agent.py:238-241](), [deep_rl_zoo/agent57/agent.py:344-346](), [deep_rl_zoo/agent57/agent.py:421-426]()

## Intrinsic Reward Normalization

All exploration-enhanced algorithms normalize intrinsic rewards to maintain stable learning. Without normalization, the scale of intrinsic rewards can vary dramatically during training, destabilizing value function learning.

### Running Statistics Normalization

The codebase uses `TorchRunningMeanStd` to track running mean and standard deviation:

```python
# Pseudo-code pattern used in all algorithms:
normalizer = TorchRunningMeanStd(shape=(1,), device=device)

# During training:
normalizer.update(intrinsic_reward)  # Update statistics
normalized_reward = normalizer.normalize(intrinsic_reward)
normalized_reward = torch.clamp(normalized_reward, -10, 10)
```

**Normalization Locations**:
- **PPO-ICM**: ICM forward model prediction error [deep_rl_zoo/ppo_icm/agent.py:401-405]()
- **NGU/Agent57**: RND observations before prediction [deep_rl_zoo/ngu/agent.py:800-807]()

Sources: [deep_rl_zoo/ppo_icm/agent.py:247-248](), [deep_rl_zoo/ppo_icm/agent.py:401-405](), [deep_rl_zoo/ngu/agent.py:509-509]()

## Transformed Bellman Operators

NGU and Agent57 use transformed Bellman operators to improve learning stability with intrinsic rewards. The standard Bellman equation operates in the "raw" Q-value space, but applying a monotonic transformation can help with convergence.

### Signed Hyperbolic Transform

The most commonly used transform is the signed hyperbolic-parabolic pair:

```
h(x) = sign(x) * (√(|x| + 1) - 1)  (signed parabolic)
h^(-1)(x) = sign(x) * (x^2 + 2|x|)  (signed hyperbolic)
```

**Usage in Retrace**:
1. Apply `h^(-1)` to Q-values before computing Bellman target
2. Compute bootstrapped returns in transformed space
3. Apply `h` to transform back to original space
4. Compute TD error and loss

**Implementation**: [deep_rl_zoo/nonlinear_bellman.py:77-129]()

The transformed retrace function handles this automatically:

```python
# In NGU/Agent57 learner:
retrace_out = nonlinear_bellman.transformed_retrace(
    q_tm1=q_t[:-1],
    q_t=target_q_t[1:],
    # ... other args ...
    tx_pair=nonlinear_bellman.SIGNED_HYPERBOLIC_PAIR,
)
```

**Configuration**:
- `transformed_retrace=True`: Use signed hyperbolic transform (default)
- `transformed_retrace=False`: Use identity transform (standard Bellman)

Sources: [deep_rl_zoo/nonlinear_bellman.py:43-54](), [deep_rl_zoo/nonlinear_bellman.py:77-129](), [deep_rl_zoo/ngu/agent.py:694-711]()

## Network Architecture Summary

### Policy-Based Algorithms (PPO-ICM, PPO-RND)

```mermaid
graph TB
    subgraph "PPO-ICM Networks"
        PolicyNet1["ActorCriticConvNet<br/>(For Atari)"]
        IcmNet1["IcmConvNet<br/>(Inverse + Forward)"]
        
        PolicyNet1 --> PolicyOut1["π(a|s), V(s)"]
        IcmNet1 --> IcmOut1["Inverse: π(a|s,s')<br/>Forward: φ(s')"]
    end
    
    subgraph "PPO-RND Networks"
        PolicyNet2["RndActorCriticConvNet<br/>(Dual Value Heads)"]
        RndTarget2["RndNet (Fixed)"]
        RndPredictor2["RndNet (Learned)"]
        
        PolicyNet2 --> PolicyOut2["π(a|s), V_ext(s), V_int(s)"]
        RndTarget2 --> RndOut2["φ_target(s)"]
        RndPredictor2 --> RndOut2
    end
```

**Diagram: Network Architectures for Policy-Based Exploration Algorithms**

Sources: [deep_rl_zoo/ppo_icm/agent.py:175-240](), [deep_rl_zoo/networks/policy.py]() (not shown but referenced)

### Value-Based Algorithms (NGU, Agent57)

```mermaid
graph TB
    subgraph "NGU Networks"
        QNet1["NguDqnConvNet<br/>(LSTM-based)"]
        EmbedNet1["NguEmbeddingConvNet"]
        RndTarget1["NGURndConvNet (Fixed)"]
        RndPredictor1["NGURndConvNet (Learned)"]
        
        QNet1 --> QOut1["Q(s,a) for all actions<br/>Conditioned on (a_tm1, r_ext, r_int, β_index)"]
        EmbedNet1 --> EmbedOut1["φ(s): Embedding<br/>π(a|s,s'): Action prediction"]
        RndTarget1 --> RndOut1["φ_target(s)"]
        RndPredictor1 --> RndOut1
    end
    
    subgraph "Agent57 Networks"
        QNet2["Agent57Conv2dNet<br/>(Dual LSTM-based)"]
        EmbedNet2["NguEmbeddingConvNet"]
        RndTarget2["NGURndConvNet (Fixed)"]
        RndPredictor2["NGURndConvNet (Learned)"]
        
        QNet2 --> QOut2["Q_ext(s,a), Q_int(s,a)<br/>Separate LSTMs for ext/int"]
        EmbedNet2 --> EmbedOut2["φ(s): Embedding<br/>π(a|s,s'): Action prediction"]
        RndTarget2 --> RndOut2["φ_target(s)"]
        RndPredictor2 --> RndOut2
    end
```

**Diagram: Network Architectures for Value-Based Exploration Algorithms**

**Network Input Requirements**:
- **NGU**: `NguNetworkInputs(s_t, a_tm1, ext_r_t, int_r_t, policy_index, hidden_s)`
- **Agent57**: `Agent57NetworkInputs(s_t, a_tm1, ext_r_t, int_r_t, policy_index, ext_hidden_s, int_hidden_s)`

Sources: [deep_rl_zoo/networks/value.py]() (not shown but referenced in imports), [deep_rl_zoo/ngu/agent.py:348-365](), [deep_rl_zoo/agent57/agent.py:397-415]()

## Transition Data Structures

Exploration-enhanced algorithms use specialized transition structures to store intrinsic rewards and policy metadata.

### NGU Transition Structure

```python
# From deep_rl_zoo/ngu/agent.py:44-80
class NguTransition(NamedTuple):
    s_t: Optional[np.ndarray]
    a_t: Optional[int]
    q_t: Optional[np.ndarray]          # Q-values for s_t
    prob_a_t: Optional[np.ndarray]     # Behavior policy probability
    last_action: Optional[int]          # For LSTM conditioning
    ext_r_t: Optional[float]            # Extrinsic reward
    int_r_t: Optional[float]            # Intrinsic reward
    policy_index: Optional[int]         # Which policy (0-31)
    beta: Optional[float]               # β value for this policy
    discount: Optional[float]           # γ value for this policy
    done: Optional[bool]
    init_h: Optional[np.ndarray]        # LSTM hidden state
    init_c: Optional[np.ndarray]        # LSTM cell state
```

### Agent57 Transition Structure

```python
# From deep_rl_zoo/agent57/agent.py:46-86
class Agent57Transition(NamedTuple):
    s_t: Optional[np.ndarray]
    a_t: Optional[int]
    q_t: Optional[np.ndarray]          # Combined Q-values
    prob_a_t: Optional[np.ndarray]
    last_action: Optional[int]
    ext_r_t: Optional[float]
    int_r_t: Optional[float]
    policy_index: Optional[int]
    beta: Optional[float]
    discount: Optional[float]
    done: Optional[bool]
    ext_init_h: Optional[np.ndarray]   # Extrinsic LSTM hidden state
    ext_init_c: Optional[np.ndarray]   # Extrinsic LSTM cell state
    int_init_h: Optional[np.ndarray]   # Intrinsic LSTM hidden state
    int_init_c: Optional[np.ndarray]   # Intrinsic LSTM cell state
```

**Key Differences**:
- Agent57 stores separate LSTM states for extrinsic and intrinsic Q-networks
- Both store policy index and beta for multi-policy learning
- Both store intrinsic rewards computed by actors

Sources: [deep_rl_zoo/ngu/agent.py:44-80](), [deep_rl_zoo/agent57/agent.py:46-86]()

## Training Configuration

### Common Hyperparameters

| Parameter | PPO-ICM | PPO-RND | NGU | Agent57 | Purpose |
|-----------|---------|---------|-----|---------|---------|
| `num_actors` | 8 | 8 | 8 | 8 | Parallel data collection |
| `unroll_length` | 80 | 80 | 80 | 80 | Sequence length for learning |
| `burn_in` | - | - | 40 | 40 | LSTM warm-up steps |
| `num_policies` | - | - | 32 | 32 | Policy family size |
| `policy_beta` | - | - | 0.3 | 0.3 | Max intrinsic reward scale |
| `ext_discount` | 0.99 | 0.99 | 0.997 | 0.997 | Extrinsic reward discount |
| `int_discount` | - | 0.99 | 0.99 | 0.99 | Intrinsic reward discount |
| `episodic_memory_capacity` | - | - | 3000 | 3000 | K-NN memory size |

### Algorithm-Specific Parameters

**PPO-ICM**:
- `intrinsic_lambda`: Scale factor for ICM intrinsic reward
- `icm_beta`: Weight for inverse vs forward model losses
- `policy_loss_coef`: Weight for policy loss vs ICM loss

**NGU/Agent57**:
- `ucb_window_size`: Sliding window size for UCB (Agent57 only)
- `ucb_beta`: Exploration coefficient for UCB (Agent57 only)
- `num_neighbors`: K for K-NN episodic bonus
- `cluster_distance`: Threshold for K-NN clustering
- `kernel_epsilon`: Epsilon for K-NN kernel function

Sources: [deep_rl_zoo/ngu/run_atari.py:78-96](), [deep_rl_zoo/agent57/run_atari.py:78-96]()

## Key Implementation Patterns

### Actor Step Pattern

All exploration actors follow this pattern:

1. Receive timestep from environment
2. Compute intrinsic reward for previous state
3. Choose action using Q-network or policy network
4. Store transition with intrinsic reward
5. Accumulate transitions into unroll
6. Send unroll to learner when complete

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Actor as Actor
    participant Memory as Intrinsic Bonus Modules
    participant Queue as Data Queue
    
    Env->>Actor: timestep (s_t, r_ext, done)
    Actor->>Memory: compute_bonus(s_tm1)
    Memory->>Actor: r_int
    Actor->>Actor: act(s_t) → a_t
    Actor->>Actor: store_transition(s_tm1, a_tm1, r_ext, r_int)
    
    alt unroll complete
        Actor->>Queue: put(unroll_sequence)
    end
    
    Actor->>Env: step(a_t)
```

**Diagram: Actor Step Sequence for Exploration Algorithms**

Sources: [deep_rl_zoo/ngu/agent.py:254-296](), [deep_rl_zoo/agent57/agent.py:288-333]()

### Learner Update Pattern

Learners follow this pattern:

1. Sample batch from prioritized replay
2. Handle burn-in if using LSTM (NGU, Agent57)
3. Update main Q-network or policy network
4. Update intrinsic motivation networks (RND, embedding)
5. Update target networks periodically
6. Update priorities in replay buffer
7. Publish parameters to shared memory

**Key Difference**:
- PPO-based: Update on complete on-policy buffer, then discard
- Q-learning-based: Sample from off-policy replay, update priorities

Sources: [deep_rl_zoo/ngu/agent.py:560-579](), [deep_rl_zoo/agent57/agent.py:612-632]()

## Related Pages

For more details on specific algorithms:
- [PPO-ICM](#5.1): PPO with Intrinsic Curiosity Module
- [PPO-RND](#5.2): PPO with Random Network Distillation
- [NGU](#5.3): Never Give Up with multi-policy learning
- [Agent57](#5.4): State-of-the-art exploration with meta-controller

For related systems:
- [Distributed Training Architecture](#7.1): Actor-learner infrastructure details
- [Recurrent Networks and Sequence Learning](#7.4): LSTM usage in NGU and Agent57
- [Advanced Loss Functions](#7.5): Retrace and transformed Bellman operators

---

