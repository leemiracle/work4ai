<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Policy Networks · fetched 2026-12-07 -->

# Policy Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/networks/common.py](deep_rl_zoo/networks/common.py)
- [deep_rl_zoo/networks/curiosity.py](deep_rl_zoo/networks/curiosity.py)
- [deep_rl_zoo/networks/policy.py](deep_rl_zoo/networks/policy.py)

</details>



## Purpose and Scope

This page documents the policy network architectures implemented in [deep_rl_zoo/networks/policy.py](). These networks are used by policy-based reinforcement learning algorithms to predict action probability distributions (policies) and state values (baselines/critics). The networks support both discrete and continuous action spaces, vector and image observations, and optional recurrent processing.

For Q-value networks used in value-based methods (DQN, Rainbow, etc.), see [Value Networks](#2.2.2). For intrinsic motivation networks (ICM, RND, NGU), see [Curiosity Networks](#2.2.3).

**Sources:** [deep_rl_zoo/networks/policy.py:1-743]()

## Network Taxonomy

Policy networks are organized along three dimensions: **input type** (MLP for vector states vs CNN for image states), **output type** (Actor-only, Critic-only, or Actor-Critic combined), and **algorithmic features** (basic, recurrent, or dual-head).

```mermaid
graph TB
    subgraph "MLP Networks - Vector State Inputs"
        ActorMLP["ActorMlpNet<br/>Discrete actions only"]
        CriticMLP["CriticMlpNet<br/>State value only"]
        ACMLP["ActorCriticMlpNet<br/>Combined policy + value"]
        GaussianActorMLP["GaussianActorMlpNet<br/>Continuous actions"]
        GaussianCriticMLP["GaussianCriticMlpNet<br/>Continuous value"]
        ImpalaACMLP["ImpalaActorCriticMlpNet<br/>+ LSTM + action/reward conditioning"]
        RndACMLP["RndActorCriticMlpNet<br/>Dual value heads (int/ext)"]
    end
    
    subgraph "CNN Networks - Image State Inputs"
        ActorCNN["ActorConvNet<br/>Discrete actions only"]
        CriticCNN["CriticConvNet<br/>State value only"]
        ACCNN["ActorCriticConvNet<br/>Combined policy + value"]
        ImpalaACCNN["ImpalaActorCriticConvNet<br/>+ ResNet + LSTM + conditioning"]
        RndACCNN["RndActorCriticConvNet<br/>Dual value heads (int/ext)"]
    end
    
    subgraph "Common Components"
        NatureCNN["NatureCnnBackboneNet<br/>Standard 3-layer Conv2d"]
        ResNetBlocks["ResNet Blocks<br/>Residual connections"]
    end
    
    ActorCNN --> NatureCNN
    CriticCNN --> NatureCNN
    ACCNN --> NatureCNN
    ImpalaACCNN --> ResNetBlocks
    RndACCNN --> NatureCNN
```

**Sources:** [deep_rl_zoo/networks/policy.py:26-59](), [deep_rl_zoo/networks/policy.py:66-743]()

## Output Type Definitions

All policy networks return structured outputs defined as `NamedTuple` types. These provide type safety and clear interfaces for algorithm implementations.

| Output Type | Fields | Shape | Usage |
|-------------|--------|-------|-------|
| `ActorNetworkOutputs` | `pi_logits` | `[batch, action_dim]` | Actor-only networks, discrete actions |
| `CriticNetworkOutputs` | `value` | `[batch, 1]` | Critic-only networks, state value |
| `ActorCriticNetworkOutputs` | `pi_logits`, `value` | `[batch, action_dim]`, `[batch, 1]` | Standard Actor-Critic (A2C, PPO) |
| `ImpalaActorCriticNetworkOutputs` | `pi_logits`, `value`, `hidden_s` | `[T, B, action_dim]`, `[T, B]`, `tuple` | IMPALA with LSTM |
| `RndActorCriticNetworkOutputs` | `pi_logits`, `int_baseline`, `ext_baseline` | `[batch, action_dim]`, `[batch, 1]`, `[batch, 1]` | RND with dual value heads |

**Sources:** [deep_rl_zoo/networks/policy.py:26-59]()

## MLP Networks for Vector States

MLP (Multi-Layer Perceptron) networks are used for environments with low-dimensional vector observations like CartPole or LunarLander.

### Basic Actor-Critic Architecture

The `ActorCriticMlpNet` class implements the standard Actor-Critic architecture with a shared body and separate policy and value heads.

```mermaid
graph LR
    Input["State Vector<br/>shape: [batch, state_dim]"]
    
    subgraph "Shared Body"
        L1["Linear(state_dim, 64)<br/>+ ReLU"]
        L2["Linear(64, 64)<br/>+ ReLU"]
        L3["Linear(64, 64)<br/>+ ReLU"]
    end
    
    subgraph "Policy Head"
        PH["Linear(64, action_dim)"]
        PiLogits["pi_logits<br/>[batch, action_dim]"]
    end
    
    subgraph "Baseline Head"
        BH["Linear(64, 1)"]
        Value["value<br/>[batch, 1]"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> PH
    L3 --> BH
    PH --> PiLogits
    BH --> Value
```

**Architecture details:**
- **Shared body:** 3 fully connected layers (64 → 64 → 64 units) with ReLU activations
- **Policy head:** Single linear layer mapping to action logits
- **Baseline head:** Single linear layer mapping to scalar state value
- **Parameter sharing:** The shared body extracts common features for both policy and value estimation

**Sources:** [deep_rl_zoo/networks/policy.py:106-143]()

### Gaussian Policy for Continuous Actions

For continuous action spaces, the `GaussianActorMlpNet` outputs the parameters (mean and standard deviation) of a Gaussian distribution over actions.

```mermaid
graph LR
    Input["State Vector<br/>[batch, state_dim]"]
    
    subgraph "Shared Body"
        L1["Linear(state_dim, hidden_size)<br/>+ Tanh"]
        L2["Linear(hidden_size, hidden_size)<br/>+ Tanh"]
        L3["Linear(hidden_size, hidden_size)<br/>+ Tanh"]
    end
    
    subgraph "Mean Head"
        MH["Linear(hidden_size, action_dim)"]
        Mu["pi_mu<br/>[batch, action_dim]"]
    end
    
    subgraph "Std Deviation"
        LogStd["nn.Parameter<br/>logstd: [1, action_dim]"]
        Sigma["pi_sigma = exp(logstd)<br/>[batch, action_dim]"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> MH
    MH --> Mu
    LogStd --> Sigma
```

**Key features:**
- **Mean head:** Outputs the mean μ of the Gaussian distribution
- **Log standard deviation:** Learned as a parameter (`self.logstd`), then exponentiated to get σ
- **State-independent std:** The standard deviation is the same for all states (broadcast across batch)
- **Tanh activations:** Used instead of ReLU for smoother gradients in continuous control

The corresponding `GaussianCriticMlpNet` is a simple MLP that outputs a scalar value estimate.

**Sources:** [deep_rl_zoo/networks/policy.py:146-208]()

### IMPALA MLP with LSTM

The `ImpalaActorCriticMlpNet` implements the IMPALA architecture with optional LSTM for handling partial observability.

```mermaid
graph TB
    subgraph "Input Components"
        St["s_t: State<br/>[T, B, state_dim]"]
        Atm1["a_tm1: Previous Action<br/>[T, B]"]
        Rt["r_t: Reward<br/>[T, B]"]
        Done["done: Episode End<br/>[T, B]"]
    end
    
    subgraph "Feature Extraction"
        Body["Linear(state_dim, 64) + ReLU<br/>Linear(64, 64) + ReLU"]
    end
    
    subgraph "Conditioning"
        OneHot["F.one_hot(a_tm1, action_dim)"]
        Clip["Clip reward to [-1, 1]"]
        Concat["Concatenate:<br/>features + reward + one_hot_action"]
    end
    
    subgraph "LSTM Core (Optional)"
        LSTM["LSTM(input=core_input, hidden=64)<br/>Reset hidden state on episode boundaries"]
    end
    
    subgraph "Output Heads"
        PolicyHead["Linear(core_size, 64) + ReLU<br/>Linear(64, action_dim)"]
        ValueHead["Linear(core_size, 64) + ReLU<br/>Linear(64, 1)"]
    end
    
    St --> Body
    Body --> Concat
    Atm1 --> OneHot
    OneHot --> Concat
    Rt --> Clip
    Clip --> Concat
    Concat --> LSTM
    Done --> LSTM
    LSTM --> PolicyHead
    LSTM --> ValueHead
    PolicyHead --> PiLogits["pi_logits<br/>[T, B, action_dim]"]
    ValueHead --> Value["value<br/>[T, B]"]
```

**Key features:**
- **Action/reward conditioning:** Concatenates one-hot previous action and clipped reward to state features
- **LSTM processing:** Processes sequences of (state, action, reward) tuples
- **Hidden state management:** Resets LSTM hidden states when `done=True` (episode boundaries)
- **Time-first format:** Expects inputs with time dimension first: `[T, B, ...]`

The `forward` method accepts an `ImpalaActorCriticNetworkInputs` tuple containing `s_t`, `a_tm1`, `r_t`, `done`, and optional `hidden_s`.

**Sources:** [deep_rl_zoo/networks/policy.py:211-333]()

### RND Dual-Value Architecture

The `RndActorCriticMlpNet` implements separate value heads for intrinsic and extrinsic rewards, as described in "Exploration by Random Network Distillation".

```mermaid
graph LR
    Input["State Vector<br/>[batch, state_dim]"]
    
    subgraph "Shared Body"
        L1["Linear(state_dim, 64)<br/>+ ReLU"]
        L2["Linear(64, 64)<br/>+ ReLU"]
        Features["features: [batch, 64]"]
    end
    
    subgraph "Policy Head"
        PL1["Linear(64, 64) + ReLU"]
        PL2["Linear(64, action_dim)"]
        PiLogits["pi_logits<br/>[batch, action_dim]"]
    end
    
    subgraph "Extrinsic Value Head"
        EL1["Linear(64, 64) + ReLU"]
        EL2["Linear(64, 1)"]
        ExtValue["ext_baseline<br/>[batch, 1]"]
    end
    
    subgraph "Intrinsic Value Head"
        IL1["Linear(64, 64) + ReLU"]
        IL2["Linear(64, 1)"]
        IntValue["int_baseline<br/>[batch, 1]"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> Features
    Features --> PL1
    Features --> EL1
    Features --> IL1
    PL1 --> PL2
    PL2 --> PiLogits
    EL1 --> EL2
    EL2 --> ExtValue
    IL1 --> IL2
    IL2 --> IntValue
```

**Dual value heads:**
- **Extrinsic baseline:** Estimates value of environment rewards
- **Intrinsic baseline:** Estimates value of exploration bonuses
- **Separate learning:** Each value head learns from its corresponding reward stream
- **Combined optimization:** Both contribute to policy gradient updates

**Sources:** [deep_rl_zoo/networks/policy.py:336-384]()

## CNN Networks for Image States

CNN networks use convolutional layers to process high-dimensional image observations from environments like Atari games.

### Nature CNN Backbone

Most CNN-based policy networks use the `NatureCnnBackboneNet` from [deep_rl_zoo/networks/common.py:45-72]() as their feature extractor. This is the standard architecture from the DQN Nature paper:

```mermaid
graph LR
    Input["Image State<br/>[batch, C, 84, 84]<br/>Normalized: x/255.0"]
    
    Conv1["Conv2d(C, 32, kernel=8, stride=4)<br/>+ ReLU<br/>Output: [batch, 32, 20, 20]"]
    
    Conv2["Conv2d(32, 64, kernel=4, stride=2)<br/>+ ReLU<br/>Output: [batch, 64, 9, 9]"]
    
    Conv3["Conv2d(64, 64, kernel=3, stride=1)<br/>+ ReLU<br/>Output: [batch, 64, 7, 7]"]
    
    Flatten["Flatten<br/>Output: [batch, 3136]"]
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flatten
```

**Sources:** [deep_rl_zoo/networks/common.py:45-72]()

### Basic Convolutional Actor-Critic

The `ActorCriticConvNet` combines the Nature CNN backbone with separate policy and value heads.

```mermaid
graph TB
    Input["Image State<br/>[batch, C, H, W]"]
    
    Normalize["Normalize: x.float() / 255.0"]
    
    NatureCNN["NatureCnnBackboneNet<br/>3 Conv2d layers<br/>Output: [batch, 3136]"]
    
    subgraph "Policy Head"
        PL1["Linear(3136, 512)<br/>+ ReLU"]
        PL2["Linear(512, action_dim)"]
        PiLogits["pi_logits<br/>[batch, action_dim]"]
    end
    
    subgraph "Baseline Head"
        VL1["Linear(3136, 512)<br/>+ ReLU"]
        VL2["Linear(512, 1)"]
        Value["value<br/>[batch, 1]"]
    end
    
    Input --> Normalize
    Normalize --> NatureCNN
    NatureCNN --> PL1
    NatureCNN --> VL1
    PL1 --> PL2
    VL1 --> VL2
    PL2 --> PiLogits
    VL2 --> Value
```

**Architecture details:**
- **Preprocessing:** Images normalized by dividing by 255.0
- **Feature extraction:** Uses `NatureCnnBackboneNet` for convolutional processing
- **Output heads:** Each head has 512 hidden units before final linear layer
- **Weight initialization:** Uses Kaiming uniform initialization via `common.initialize_weights(self)`

**Sources:** [deep_rl_zoo/networks/policy.py:448-484]()

### IMPALA ResNet Architecture

The `ImpalaActorCriticConvNet` implements the IMPALA architecture with ResNet blocks and optional LSTM, as described in the IMPALA paper and Facebook's Torchbeast implementation.

```mermaid
graph TB
    subgraph "Input Processing"
        Input["s_t: Image State<br/>[T, B, C, 84, 84]"]
        Norm["Normalize & Flatten time-batch:<br/>x.float() / 255.0<br/>[T*B, C, 84, 84]"]
    end
    
    subgraph "Feature Convolutions"
        FC1["Conv2d(C, 16, k=3, s=1, p=1)<br/>+ MaxPool2d(k=3, s=2, p=1)"]
        RB1["ResNet Block 1<br/>2x[Conv3x3(16,16) + ReLU]"]
        RB2["ResNet Block 2<br/>2x[Conv3x3(16,16) + ReLU]"]
        
        FC2["Conv2d(16, 32, k=3, s=1, p=1)<br/>+ MaxPool2d(k=3, s=2, p=1)"]
        RB3["ResNet Block 3<br/>2x[Conv3x3(32,32) + ReLU]"]
        RB4["ResNet Block 4<br/>2x[Conv3x3(32,32) + ReLU]"]
        
        FC3["Conv2d(32, 32, k=3, s=1, p=1)<br/>+ MaxPool2d(k=3, s=2, p=1)"]
        RB5["ResNet Block 5<br/>2x[Conv3x3(32,32) + ReLU]"]
        RB6["ResNet Block 6<br/>2x[Conv3x3(32,32) + ReLU]"]
    end
    
    subgraph "Core Processing"
        FC["Flatten + ReLU<br/>Linear(3872, 256) + ReLU"]
        Cond["Concatenate:<br/>features + clipped_reward + one_hot_action"]
        LSTM["Optional LSTM(512, 256)<br/>Reset on episode boundaries"]
    end
    
    subgraph "Output Heads"
        Policy["Linear(256, 512) + ReLU<br/>Linear(512, action_dim)"]
        Value["Linear(256, 512) + ReLU<br/>Linear(512, 1)"]
    end
    
    Input --> Norm
    Norm --> FC1
    FC1 --> RB1
    RB1 --> RB2
    RB2 --> FC2
    FC2 --> RB3
    RB3 --> RB4
    RB4 --> FC3
    FC3 --> RB5
    RB5 --> RB6
    RB6 --> FC
    FC --> Cond
    Cond --> LSTM
    LSTM --> Policy
    LSTM --> Value
```

**Key architectural features:**
- **ResNet blocks:** Each block has two Conv2d layers with skip connections for better gradient flow
- **Pooling layers:** MaxPool2d after each feature convolution to reduce spatial dimensions
- **Action/reward conditioning:** Concatenates previous action (one-hot) and clipped reward to features
- **LSTM processing:** Optional recurrent layer for temporal dependencies
- **Hidden state management:** Automatically resets LSTM states on episode boundaries

**Sources:** [deep_rl_zoo/networks/policy.py:487-674]()

### RND Convolutional Network

The `RndActorCriticConvNet` uses a custom CNN architecture optimized for RND with dual value heads.

```mermaid
graph TB
    Input["Image State<br/>[batch, C, H, W]"]
    
    subgraph "Shared Body"
        Norm["Normalize: x.float() / 255.0"]
        C1["Conv2d(C, 32, k=8, s=4) + ReLU"]
        C2["Conv2d(32, 64, k=4, s=2) + ReLU"]
        C3["Conv2d(64, 64, k=3, s=1) + ReLU"]
        Flat["Flatten"]
        L1["Linear(conv_out, 256) + ReLU"]
        L2["Linear(256, 448) + ReLU"]
        Features["features: [batch, 448]"]
    end
    
    subgraph "Policy Branch"
        EPF["extra_policy_fc:<br/>Linear(448, 448) + ReLU"]
        PAdd["Residual Add:<br/>features + extra_features"]
        PHead["policy_head:<br/>Linear(448, action_dim)"]
        PiLogits["pi_logits<br/>[batch, action_dim]"]
    end
    
    subgraph "Value Branch"
        EVF["extra_value_fc:<br/>Linear(448, 448) + ReLU"]
        VAdd["Residual Add:<br/>features + extra_features"]
        ExtHead["ext_value_head:<br/>Linear(448, 1)"]
        IntHead["int_value_head:<br/>Linear(448, 1)"]
        ExtVal["ext_baseline<br/>[batch, 1]"]
        IntVal["int_baseline<br/>[batch, 1]"]
    end
    
    Input --> Norm
    Norm --> C1
    C1 --> C2
    C2 --> C3
    C3 --> Flat
    Flat --> L1
    L1 --> L2
    L2 --> Features
    
    Features --> EPF
    Features --> PAdd
    EPF --> PAdd
    PAdd --> PHead
    PHead --> PiLogits
    
    Features --> EVF
    Features --> VAdd
    EVF --> VAdd
    VAdd --> ExtHead
    VAdd --> IntHead
    ExtHead --> ExtVal
    IntHead --> IntVal
```

**Key features:**
- **Deeper body:** More linear layers (256 → 448) after convolutional feature extraction
- **Residual connections:** Extra FC layers with residual additions for policy and value branches
- **Orthogonal initialization:** Uses orthogonal weight initialization with specific gain values:
  - Body layers: `gain=√2`
  - Extra FC layers: `gain=√0.1`
  - Output heads: `gain=√0.01`
- **Dual value heads:** Separate estimates for intrinsic and extrinsic value

**Sources:** [deep_rl_zoo/networks/policy.py:677-742]()

## Algorithm-Network Mapping

The following table maps RL algorithms to their corresponding policy network classes:

| Algorithm | Network Class | Features |
|-----------|--------------|----------|
| **REINFORCE** | `ActorMlpNet` or `ActorConvNet` | Policy-only, Monte Carlo returns |
| **A2C** | `ActorCriticMlpNet` or `ActorCriticConvNet` | Combined actor-critic, n-step returns |
| **PPO (discrete)** | `ActorCriticMlpNet` or `ActorCriticConvNet` | Combined actor-critic, clipped objective |
| **PPO (continuous)** | `GaussianActorMlpNet` + `GaussianCriticMlpNet` | Separate networks, Gaussian policy |
| **PPO-ICM** | `ActorCriticConvNet` | Standard actor-critic + ICM module |
| **PPO-RND** | `RndActorCriticMlpNet` or `RndActorCriticConvNet` | Dual value heads for int/ext rewards |
| **IMPALA** | `ImpalaActorCriticMlpNet` or `ImpalaActorCriticConvNet` | ResNet + optional LSTM, V-trace |
| **SAC** | `GaussianActorMlpNet` + `GaussianCriticMlpNet` | Off-policy, entropy regularization |

```mermaid
graph TB
    subgraph "Policy Gradient Algorithms"
        REINFORCE["REINFORCE<br/>Policy-only"]
        A2C["A2C<br/>Actor-Critic"]
        PPODiscrete["PPO Discrete<br/>Clipped objective"]
        PPOContinuous["PPO Continuous<br/>Gaussian policy"]
    end
    
    subgraph "Exploration-Enhanced"
        PPOICM["PPO-ICM<br/>Curiosity-driven"]
        PPORND["PPO-RND<br/>Dual value heads"]
    end
    
    subgraph "Advanced Policy-Based"
        IMPALA["IMPALA<br/>Distributed + V-trace"]
        SAC["SAC<br/>Maximum entropy"]
    end
    
    subgraph "MLP Networks"
        ActorMLP["ActorMlpNet"]
        ActorCriticMLP["ActorCriticMlpNet"]
        GaussianActorMLP["GaussianActorMlpNet"]
        GaussianCriticMLP["GaussianCriticMlpNet"]
        RndACMLP["RndActorCriticMlpNet"]
        ImpalaACMLP["ImpalaActorCriticMlpNet"]
    end
    
    subgraph "CNN Networks"
        ActorCNN["ActorConvNet"]
        ActorCriticCNN["ActorCriticConvNet"]
        RndACCNN["RndActorCriticConvNet"]
        ImpalaACCNN["ImpalaActorCriticConvNet"]
    end
    
    REINFORCE -.uses.-> ActorMLP
    REINFORCE -.uses.-> ActorCNN
    A2C -.uses.-> ActorCriticMLP
    A2C -.uses.-> ActorCriticCNN
    PPODiscrete -.uses.-> ActorCriticMLP
    PPODiscrete -.uses.-> ActorCriticCNN
    PPOContinuous -.uses.-> GaussianActorMLP
    PPOContinuous -.uses.-> GaussianCriticMLP
    PPOICM -.uses.-> ActorCriticCNN
    PPORND -.uses.-> RndACMLP
    PPORND -.uses.-> RndACCNN
    IMPALA -.uses.-> ImpalaACMLP
    IMPALA -.uses.-> ImpalaACCNN
    SAC -.uses.-> GaussianActorMLP
    SAC -.uses.-> GaussianCriticMLP
```

**Sources:** [deep_rl_zoo/networks/policy.py:1-743]()

## Network Initialization

All CNN-based networks use the `common.initialize_weights()` function which applies Kaiming uniform initialization to `Conv2d` and `Linear` layers. This initialization is designed for ReLU activations and helps with gradient flow during training.

MLP networks with Tanh activations (like `GaussianActorMlpNet`) use PyTorch's default initialization. RND networks use orthogonal initialization with specific gain values tuned for exploration.

**Sources:** [deep_rl_zoo/networks/common.py:34-43](), [deep_rl_zoo/networks/policy.py:713-724]()

## Usage Pattern

A typical usage pattern for instantiating and using a policy network:

1. **Network instantiation:**
```python
network = ActorCriticConvNet(state_dim=(4, 84, 84), action_dim=18)
network.to(device)
```

2. **Forward pass:**
```python
state = torch.tensor(observation).unsqueeze(0).to(device)
output = network(state)
pi_logits = output.pi_logits  # [1, 18]
value = output.value  # [1, 1]
```

3. **Action sampling:**
```python
pi_probs = F.softmax(pi_logits, dim=-1)
action = torch.multinomial(pi_probs, num_samples=1)
```

4. **Loss computation:**
```python
log_pi = F.log_softmax(pi_logits, dim=-1)
action_log_prob = log_pi.gather(1, action)
policy_loss = -(action_log_prob * advantage).mean()
value_loss = F.mse_loss(value.squeeze(), returns)
```

For IMPALA networks with LSTM, the pattern includes hidden state management:

1. **Initialize hidden state:**
```python
hidden_s = network.get_initial_hidden_state(batch_size=num_actors)
```

2. **Forward pass with sequence:**
```python
input_ = ImpalaActorCriticNetworkInputs(
    s_t=states,  # [T, B, state_shape]
    a_tm1=actions,  # [T, B]
    r_t=rewards,  # [T, B]
    done=dones,  # [T, B]
    hidden_s=hidden_s  # tuple of tensors
)
output = network(input_)
hidden_s = output.hidden_s  # Save for next forward pass
```

**Sources:** [deep_rl_zoo/networks/policy.py:79-84](), [deep_rl_zoo/networks/policy.py:261-333](), [deep_rl_zoo/networks/policy.py:588-674]()

---

