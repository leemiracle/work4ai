<!-- source: DeepWiki mcp.deepwiki.com · repo hill-a/stable-baselines · page 4 Policy Networks · fetched 2026-11-13 -->

# Policy Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [stable_baselines/common/policies.py](stable_baselines/common/policies.py)
- [stable_baselines/common/tf_util.py](stable_baselines/common/tf_util.py)
- [stable_baselines/ddpg/policies.py](stable_baselines/ddpg/policies.py)
- [stable_baselines/deepq/build_graph.py](stable_baselines/deepq/build_graph.py)
- [stable_baselines/deepq/policies.py](stable_baselines/deepq/policies.py)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



Policy networks are the neural network architectures that map observations to actions in reinforcement learning algorithms. This document covers the policy network implementations in stable-baselines, including the class hierarchy, built-in architectures, and customization mechanisms.

For information about the algorithms that use these policies, see [On-Policy Algorithms](#3.1) and [Off-Policy Algorithms](#3.2). For details on creating custom policies, see [Custom Policy Creation](#4.2).

## Policy Architecture Overview

The policy system in stable-baselines follows a hierarchical design where different algorithms share common policy interfaces while implementing algorithm-specific behaviors.

```mermaid
graph TD
    BasePolicy["BasePolicy<br/>Abstract Base Class"]
    ActorCriticPolicy["ActorCriticPolicy<br/>Actor-Critic Interface"]
    RecurrentActorCriticPolicy["RecurrentActorCriticPolicy<br/>Recurrent Policy Interface"]
    
    FeedForwardPolicy["FeedForwardPolicy<br/>Feed-Forward Networks"]
    LstmPolicy["LstmPolicy<br/>LSTM Networks"]
    
    MlpPolicy["MlpPolicy<br/>Multi-Layer Perceptron"]
    CnnPolicy["CnnPolicy<br/>Convolutional Networks"]
    CnnLstmPolicy["CnnLstmPolicy<br/>CNN + LSTM"]
    MlpLstmPolicy["MlpLstmPolicy<br/>MLP + LSTM"]
    
    DDPGPolicy["DDPGPolicy<br/>DDPG-Specific"]
    DQNPolicy["DQNPolicy<br/>DQN-Specific"]
    
    BasePolicy --> ActorCriticPolicy
    BasePolicy --> DDPGPolicy
    BasePolicy --> DQNPolicy
    
    ActorCriticPolicy --> RecurrentActorCriticPolicy
    ActorCriticPolicy --> FeedForwardPolicy
    
    RecurrentActorCriticPolicy --> LstmPolicy
    
    FeedForwardPolicy --> MlpPolicy
    FeedForwardPolicy --> CnnPolicy
    
    LstmPolicy --> CnnLstmPolicy
    LstmPolicy --> MlpLstmPolicy
```

Sources: [stable_baselines/common/policies.py:92-753](), [stable_baselines/ddpg/policies.py:7-262](), [stable_baselines/deepq/policies.py:9-254]()

## Base Policy Classes

### BasePolicy

The `BasePolicy` class provides the fundamental interface for all policy networks, handling observation processing and action selection.

| Property | Description | Type |
|----------|-------------|------|
| `obs_ph` | Observation placeholder | `tf.Tensor` |
| `processed_obs` | Processed observation tensor | `tf.Tensor` |
| `action_ph` | Action placeholder (optional) | `tf.Tensor` |
| `is_discrete` | Whether action space is discrete | `bool` |
| `initial_state` | Initial state for recurrent policies | `np.ndarray` |

Key methods:
- `step(obs, state, mask)` - Returns actions for given observations
- `proba_step(obs, state, mask)` - Returns action probabilities

Sources: [stable_baselines/common/policies.py:92-204]()

### ActorCriticPolicy

The `ActorCriticPolicy` extends `BasePolicy` for algorithms that use separate actor and critic networks, such as PPO2, A2C, and TRPO.

```mermaid
graph LR
    Observations["observations<br/>tf.Tensor"] --> FeatureExtraction["Feature Extraction<br/>CNN or MLP"]
    FeatureExtraction --> PolicyLatent["Policy Latent<br/>pi_latent"]
    FeatureExtraction --> ValueLatent["Value Latent<br/>vf_latent"]
    
    PolicyLatent --> PolicyOutput["Policy Output<br/>action logits"]
    ValueLatent --> ValueOutput["Value Output<br/>state value"]
    
    PolicyOutput --> ProbabilityDistribution["Probability Distribution<br/>action sampling"]
    ProbabilityDistribution --> Actions["actions<br/>sampled/deterministic"]
```

Sources: [stable_baselines/common/policies.py:206-319]()

## Neural Network Architectures

### Multi-Layer Perceptron (MLP) Extractor

The `mlp_extractor` function creates flexible MLP architectures with shared and separate layers for policy and value networks.

Network architecture specification uses the `net_arch` parameter:
- `[64, 64]` - Two shared layers of 64 units each
- `[128, dict(vf=[256, 256], pi=[128])]` - Shared 128-unit layer, then separate value (256x2) and policy (128) layers

Sources: [stable_baselines/common/policies.py:32-89]()

### Convolutional Neural Network (CNN) Extractor

The `nature_cnn` function implements the CNN architecture from the Nature DQN paper for processing image observations.

Architecture:
1. Conv2D: 32 filters, 8x8 kernel, stride 4, ReLU activation
2. Conv2D: 64 filters, 4x4 kernel, stride 2, ReLU activation  
3. Conv2D: 64 filters, 3x3 kernel, stride 1, ReLU activation
4. Fully Connected: 512 units, ReLU activation

Sources: [stable_baselines/common/policies.py:16-29]()

### LSTM Networks

The `LstmPolicy` class supports recurrent policies using LSTM layers for environments requiring memory of past observations.

```mermaid
graph TD
    ProcessedObs["processed_obs<br/>tf.Tensor"] --> FeatureExtraction["Feature Extraction<br/>CNN/MLP layers"]
    FeatureExtraction --> BatchToSeq["batch_to_seq<br/>Reshape for LSTM"]
    
    States["states_ph<br/>LSTM states"] --> LSTMLayer["LSTM Layer<br/>n_lstm units"]
    BatchToSeq --> LSTMLayer
    DonesMask["dones_ph<br/>Episode masks"] --> LSTMLayer
    
    LSTMLayer --> SeqToBatch["seq_to_batch<br/>Reshape output"]
    LSTMLayer --> NewStates["new_states<br/>Updated LSTM states"]
    
    SeqToBatch --> PolicyValue["Policy/Value Heads<br/>Separate networks"]
```

Sources: [stable_baselines/common/policies.py:376-515]()

## Built-in Policy Types

### Feed-Forward Policies

| Policy Class | Feature Extraction | Architecture |
|--------------|-------------------|--------------|
| `MlpPolicy` | MLP | 2 layers of 64 units (default) |
| `CnnPolicy` | CNN | Nature CNN + fully connected |
| `CnnLstmPolicy` | CNN + LSTM | Nature CNN → LSTM → outputs |
| `MlpLstmPolicy` | MLP + LSTM | MLP → LSTM → outputs |
| `CnnLnLstmPolicy` | CNN + Layer-Norm LSTM | With layer normalization |
| `MlpLnLstmPolicy` | MLP + Layer-Norm LSTM | With layer normalization |

Sources: [stable_baselines/common/policies.py:517-702]()

### Algorithm-Specific Policies

Different algorithms require specialized policy interfaces:

**DDPG Policies** - Implement deterministic actor-critic for continuous control:
- `make_actor()` - Creates deterministic policy network
- `make_critic()` - Creates Q-value network that takes state-action pairs

**DQN Policies** - Implement Q-networks for discrete action spaces:
- Support dueling architecture (separate value and advantage streams)
- Output Q-values for each discrete action

Sources: [stable_baselines/ddpg/policies.py:7-262](), [stable_baselines/deepq/policies.py:9-254]()

## Policy Registration System

The policy registration system allows dynamic policy lookup and custom policy registration.

```mermaid
graph TD
    PolicyRegistry["_policy_registry<br/>Global Registry Dict"]
    
    BaseClasses["Base Policy Classes<br/>ActorCriticPolicy, etc."] --> PolicyRegistry
    PolicyRegistry --> GetPolicyFromName["get_policy_from_name()<br/>Lookup function"]
    PolicyRegistry --> RegisterPolicy["register_policy()<br/>Registration function"]
    
    GetPolicyFromName --> AlgorithmInit["Algorithm.__init__()<br/>Policy instantiation"]
    RegisterPolicy --> CustomPolicies["Custom Policy Classes<br/>User-defined"]
```

Key functions:
- `get_policy_from_name(base_policy_type, name)` - Retrieves registered policy by string name
- `register_policy(name, policy)` - Registers new policy class with string identifier

Sources: [stable_baselines/common/policies.py:704-753]()

## Policy Integration with Algorithms

Policies integrate with RL algorithms through a standardized interface:

```mermaid
graph LR
    Environment["Environment<br/>gym.Env"] --> Observations["observations"]
    Observations --> PolicyStep["policy.step()<br/>Action selection"]
    
    PolicyStep --> Actions["actions"]
    PolicyStep --> Values["values<br/>(Actor-Critic only)"]
    PolicyStep --> States["states<br/>(Recurrent only)"]
    PolicyStep --> Neglogp["neglogp<br/>Log probabilities"]
    
    Actions --> Environment
    Values --> AlgorithmUpdate["Algorithm Update<br/>Loss computation"]
    Neglogp --> AlgorithmUpdate
```

The policy's `step()` method is called during both training and inference to:
1. Process observations through the neural network
2. Sample actions from the policy distribution
3. Return additional information needed by the algorithm

Sources: [stable_baselines/common/policies.py:182-204](), [stable_baselines/common/policies.py:295-318]()

---

