<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Curiosity Networks · fetched 2026-12-07 -->

# Curiosity Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/networks/common.py](deep_rl_zoo/networks/common.py)
- [deep_rl_zoo/networks/curiosity.py](deep_rl_zoo/networks/curiosity.py)
- [deep_rl_zoo/networks/policy.py](deep_rl_zoo/networks/policy.py)

</details>



## Purpose and Scope

This page documents the neural network architectures used for curiosity-driven exploration in the Deep RL Zoo codebase. These networks implement intrinsic motivation mechanisms that generate exploration bonuses based on state novelty or prediction error. The three main curiosity modules are:

1. **ICM (Intrinsic Curiosity Module)** - Forward and inverse models for prediction-based curiosity
2. **RND (Random Network Distillation)** - Fixed random target networks for novelty detection
3. **NGU Embedding Networks** - Feature embeddings for episodic memory in Never Give Up

For information about how these networks are used within complete algorithms, see [Exploration-Enhanced Algorithms](#5). For the policy and value networks that work alongside curiosity modules, see [Policy Networks](#2.2.1) and [Value Networks](#2.2.2).

## Architecture Overview

Curiosity networks generate intrinsic rewards that supplement environment rewards, encouraging agents to explore novel states. All curiosity modules follow a common pattern: they learn representations of states and use prediction error or novelty metrics to quantify surprise.

```mermaid
graph TB
    subgraph "Curiosity Network Types"
        ICM["ICM Networks<br/>(IcmMlpNet, IcmNatureConvNet)"]
        RND["RND Networks<br/>(RndConvNet, NGURndConvNet)"]
        NGUEmbed["NGU Embedding<br/>(NguEmbeddingConvNet)"]
    end
    
    subgraph "Intrinsic Reward Mechanisms"
        ForwardPred["Forward Model<br/>Prediction Error"]
        Distill["Random Network<br/>Distillation Error"]
        EpisodicNovelty["K-NN Episodic<br/>Memory Distance"]
    end
    
    subgraph "Used By Algorithms"
        PPOICM["PPO-ICM"]
        PPORND["PPO-RND"]
        NGU["NGU"]
        Agent57["Agent57"]
    end
    
    ICM --> ForwardPred
    RND --> Distill
    NGUEmbed --> EpisodicNovelty
    
    ForwardPred --> PPOICM
    Distill --> PPORND
    Distill --> NGU
    EpisodicNovelty --> NGU
    Distill --> Agent57
    EpisodicNovelty --> Agent57
```

**Sources:** [deep_rl_zoo/networks/curiosity.py:1-335]()

## ICM (Intrinsic Curiosity Module)

### Architecture Design

ICM learns two auxiliary models to generate intrinsic rewards based on the agent's ability to predict the consequences of its actions. The architecture consists of three components:

| Component | Input | Output | Purpose |
|-----------|-------|--------|---------|
| Feature Encoder (`body`) | Raw state `s_t` | Feature vector `φ(s_t)` | Extract compact state representations |
| Forward Model (`forward_net`) | `φ(s_tm1)`, `a_tm1` | Predicted `φ̂(s_t)` | Predict next state features given action |
| Inverse Model (`inverse_net`) | `φ(s_tm1)`, `φ(s_t)` | Predicted action `â_tm1` | Predict action from state transitions |

The intrinsic reward is computed as the prediction error of the forward model:

**r_intrinsic = ||φ̂(s_t) - φ(s_t)||²**

```mermaid
graph LR
    subgraph "ICM Forward Pass"
        S_tm1["s_tm1<br/>(Previous State)"]
        A_tm1["a_tm1<br/>(Action)"]
        S_t["s_t<br/>(Current State)"]
        
        Encoder1["Feature Encoder<br/>self.body"]
        Encoder2["Feature Encoder<br/>self.body"]
        
        Phi_tm1["φ(s_tm1)"]
        Phi_t["φ(s_t)"]
        
        Forward["Forward Model<br/>self.forward_net"]
        Inverse["Inverse Model<br/>self.inverse_net"]
        
        PredPhi["φ̂(s_t)<br/>(Predicted Features)"]
        PredAction["â_tm1<br/>(Predicted Action)"]
        
        ForwardLoss["||φ̂(s_t) - φ(s_t)||²<br/>(Intrinsic Reward)"]
        InverseLoss["Cross-Entropy Loss<br/>(Auxiliary Task)"]
    end
    
    S_tm1 --> Encoder1
    S_t --> Encoder2
    Encoder1 --> Phi_tm1
    Encoder2 --> Phi_t
    
    Phi_tm1 --> Forward
    A_tm1 --> Forward
    Forward --> PredPhi
    
    Phi_tm1 --> Inverse
    Phi_t --> Inverse
    Inverse --> PredAction
    
    PredPhi --> ForwardLoss
    Phi_t --> ForwardLoss
    PredAction --> InverseLoss
    A_tm1 --> InverseLoss
```

**Sources:** [deep_rl_zoo/networks/curiosity.py:29-102]()

### MLP Implementation

The `IcmMlpNet` class implements ICM for vector-based state spaces (e.g., classic control environments):

**Network Structure:**
- **Feature Encoder:** 3-layer MLP (state_dim → 64 → 128 → 128) with ReLU activations
- **Forward Model:** 2-layer MLP (128 + action_dim → 128 → 128)
- **Inverse Model:** 2-layer MLP (256 → 128 → action_dim)

The forward method signature: `forward(s_tm1, a_tm1, s_t) -> IcmNetworkOutput`

Key implementation details from [deep_rl_zoo/networks/curiosity.py:37-102]():
- Actions are one-hot encoded before feeding to forward model [line 88]()
- Feature vectors have dimension 128 [line 54]()
- Inverse model receives concatenated features `[φ(s_tm1), φ(s_t)]` [line 99]()
- Returns `IcmNetworkOutput` namedtuple with `pi_logits`, `pred_features`, `features` [line 102]()

### Convolutional Implementation

The `IcmNatureConvNet` class implements ICM for image-based observations (e.g., Atari):

**Network Structure:**
- **Feature Encoder:** 4 Conv2D layers (channels: input → 32 → 32 → 32 → 32) with kernel sizes 3×3, stride 2, padding 1
- **Forward Model:** 2-layer MLP (288 + action_dim → 256 → 288)
- **Inverse Model:** 2-layer MLP (576 → 256 → action_dim)

```mermaid
graph TB
    subgraph "IcmNatureConvNet Architecture"
        Input["Input State<br/>(C × 84 × 84)"]
        
        Conv1["Conv2d(C, 32, 3, 2, 1)<br/>+ ReLU"]
        Conv2["Conv2d(32, 32, 3, 2, 1)<br/>+ ReLU"]
        Conv3["Conv2d(32, 32, 3, 2, 1)<br/>+ ReLU"]
        Conv4["Conv2d(32, 32, 3, 2, 1)<br/>+ ReLU"]
        Flatten["Flatten<br/>(→ 288 features)"]
        
        Features["Feature Vector φ<br/>(288-dim)"]
        
        ForwardMLP["Forward MLP<br/>Linear(288+A, 256)<br/>Linear(256, 288)"]
        InverseMLP["Inverse MLP<br/>Linear(576, 256)<br/>Linear(256, A)"]
        
        PredFeatures["Predicted φ̂"]
        PredAction["Predicted â"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Conv4
    Conv4 --> Flatten
    Flatten --> Features
    
    Features --> ForwardMLP
    Features --> InverseMLP
    
    ForwardMLP --> PredFeatures
    InverseMLP --> PredAction
```

Key differences from MLP version [deep_rl_zoo/networks/curiosity.py:105-182]():
- Input normalization: divides by 255.0 [lines 169-170]()
- Smaller feature dimension: 288 vs 128 (computed from conv output size) [line 128]()
- Uses `calc_conv2d_output` utility to compute output dimensions [lines 124-127]()
- Weights initialized with `initialize_weights` [line 157]()

**Sources:** [deep_rl_zoo/networks/curiosity.py:37-182](), [deep_rl_zoo/networks/common.py:34-43]()

## RND (Random Network Distillation)

### Core Concept

RND uses a fixed randomly-initialized target network and trains a predictor network to match its outputs. States where the predictor fails to match the target are considered novel and receive high intrinsic rewards. Unlike ICM, RND does not depend on agent actions, making it suitable for exploration in deterministic environments.

### RND Network Architecture

The `RndConvNet` class implements the RND architecture with two modes controlled by the `is_target` parameter:

| Parameter | Target Network (`is_target=True`) | Predictor Network (`is_target=False`) |
|-----------|-----------------------------------|---------------------------------------|
| Body | 3 Conv2D layers (32 → 64 → 64) with LeakyReLU | Same architecture |
| Head | Single linear layer (conv_out → latent_dim) | 3-layer MLP (conv_out → 512 → 512 → latent_dim) |
| Trainable | ❌ Parameters frozen | ✅ Trained via MSE loss |
| Initialization | Orthogonal with gain √2 | Orthogonal with gain √2 |

```mermaid
graph TB
    subgraph "RND Twin Network Architecture"
        State["State Input s_t<br/>(C × H × W)"]
        
        subgraph "Target Network (Fixed)"
            TargetBody["Conv2d(C, 32, 8, 4)<br/>Conv2d(32, 64, 4, 2)<br/>Conv2d(64, 64, 3, 1)<br/>LeakyReLU"]
            TargetHead["Linear(conv_out, latent_dim)"]
            TargetOutput["Target Features<br/>ψ(s_t)"]
        end
        
        subgraph "Predictor Network (Trained)"
            PredBody["Conv2d(C, 32, 8, 4)<br/>Conv2d(32, 64, 4, 2)<br/>Conv2d(64, 64, 3, 1)<br/>LeakyReLU"]
            PredHead["Linear(conv_out, 512)<br/>Linear(512, 512)<br/>Linear(512, latent_dim)"]
            PredOutput["Predicted Features<br/>ψ̂(s_t)"]
        end
        
        Loss["Intrinsic Reward<br/>r_i = ||ψ̂(s_t) - ψ(s_t)||²"]
    end
    
    State --> TargetBody
    State --> PredBody
    
    TargetBody --> TargetHead
    PredBody --> PredHead
    
    TargetHead --> TargetOutput
    PredHead --> PredOutput
    
    TargetOutput --> Loss
    PredOutput --> Loss
```

Implementation details from [deep_rl_zoo/networks/curiosity.py:185-243]():
- Target network parameters set to `requires_grad=False` [lines 236-237]()
- Default latent dimension is 256 [line 192]()
- Orthogonal initialization with gain `np.sqrt(2)` [lines 230-233]()
- No input normalization by 255 (RND uses running statistics instead) [line 241]()

**Sources:** [deep_rl_zoo/networks/curiosity.py:185-243]()

### NGU-Specific RND Variant

The `NGURndConvNet` class is a specialized RND implementation for the NGU and Agent57 algorithms with key differences:

**Architectural Changes:**
- Uses ReLU instead of LeakyReLU [lines 312-317]()
- Single linear head (no multi-layer predictor head) [line 321]()
- Default latent dimension reduced to 128 [line 296]()
- Simplified architecture for faster computation

```mermaid
graph LR
    subgraph "NGURndConvNet vs RndConvNet"
        direction TB
        
        Standard["RndConvNet<br/>━━━━━━━━━━<br/>• LeakyReLU activations<br/>• 3-layer predictor head<br/>• latent_dim = 256<br/>• General purpose"]
        
        NGU["NGURndConvNet<br/>━━━━━━━━━━<br/>• ReLU activations<br/>• 1-layer head<br/>• latent_dim = 128<br/>• NGU/Agent57 specific"]
    end
```

Implementation reference: [deep_rl_zoo/networks/curiosity.py:289-334]()

**Sources:** [deep_rl_zoo/networks/curiosity.py:289-334]()

## NGU Embedding Networks

### Episodic Memory Embedding

The `NguEmbeddingConvNet` generates compact 32-dimensional embeddings of states for use in NGU's episodic novelty computation. These embeddings enable efficient K-nearest-neighbor searches in episodic memory.

**Network Components:**

```mermaid
graph TB
    subgraph "NguEmbeddingConvNet Architecture"
        Input["State Input<br/>(C × 84 × 84)"]
        
        Backbone["NatureCnnBackboneNet<br/>Conv2d(C, 32, 8, 4)<br/>Conv2d(32, 64, 4, 2)<br/>Conv2d(64, 64, 3, 1)"]
        
        BackboneOut["Feature Vector<br/>(3136-dim)"]
        
        FC["Linear(3136, 32)<br/>+ ReLU"]
        
        Embedding["State Embedding<br/>e(s) ∈ ℝ³²"]
        
        InverseHead["Inverse Dynamics Head<br/>Linear(64, 128) + ReLU<br/>Linear(128, action_dim)"]
        
        ActionPred["Predicted Action<br/>â_tm1"]
    end
    
    Input --> Backbone
    Backbone --> BackboneOut
    BackboneOut --> FC
    FC --> Embedding
    
    Embedding -.Concatenate [e(s_tm1), e(s_t)].-> InverseHead
    InverseHead --> ActionPred
```

**Key Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `forward(x)` | `x: Tensor → Tensor[..., 32]` | Compute state embedding |
| `inverse_prediction(x)` | `x: Tensor[..., 64] → Tensor[..., action_dim]` | Predict action from concatenated embeddings |

Implementation details from [deep_rl_zoo/networks/curiosity.py:246-286]():
- Embedding dimension fixed at 32 [line 261]()
- Reuses `NatureCnnBackboneNet` for feature extraction [line 263]()
- Inverse head takes 64-dimensional input (two 32-dim embeddings) [line 268]()
- Used to train controllable features via inverse dynamics [lines 283-286]()

**Sources:** [deep_rl_zoo/networks/curiosity.py:246-286](), [deep_rl_zoo/networks/common.py:45-71]()

## Integration with Policy Networks

Curiosity-driven algorithms require specialized actor-critic networks that output dual value estimates for extrinsic and intrinsic returns. The `policy.py` module provides these integrated architectures.

### RND Actor-Critic Networks

Both MLP and CNN variants output three values: policy logits, extrinsic value, and intrinsic value.

**Network Output Structure:**
```python
RndActorCriticNetworkOutputs(
    pi_logits: torch.Tensor,      # Policy distribution over actions
    ext_baseline: torch.Tensor,    # Extrinsic value V_ext(s)
    int_baseline: torch.Tensor     # Intrinsic value V_int(s)
)
```

### MLP Version Architecture

The `RndActorCriticMlpNet` from [deep_rl_zoo/networks/policy.py:336-384]():

```mermaid
graph TB
    subgraph "RndActorCriticMlpNet"
        Input["State Input<br/>(state_dim)"]
        
        Body["Shared Body<br/>Linear(state_dim, 64)<br/>Linear(64, 64)"]
        
        Features["Shared Features<br/>(64-dim)"]
        
        PolicyBranch["Policy Head<br/>Linear(64, 64)<br/>Linear(64, action_dim)"]
        ExtBranch["Ext Value Head<br/>Linear(64, 64)<br/>Linear(64, 1)"]
        IntBranch["Int Value Head<br/>Linear(64, 64)<br/>Linear(64, 1)"]
        
        PiLogits["π_logits"]
        ExtValue["V_ext"]
        IntValue["V_int"]
    end
    
    Input --> Body
    Body --> Features
    
    Features --> PolicyBranch
    Features --> ExtBranch
    Features --> IntBranch
    
    PolicyBranch --> PiLogits
    ExtBranch --> ExtValue
    IntBranch --> IntValue
```

**Sources:** [deep_rl_zoo/networks/policy.py:336-384]()

### CNN Version Architecture

The `RndActorCriticConvNet` from [deep_rl_zoo/networks/policy.py:677-742]() uses a more complex architecture:

**Architecture Specifications:**
- **Body:** 3 Conv2D layers (32 → 64 → 64) + 2 FC layers (conv_out → 256 → 448)
- **Extra Layers:** Separate FC layers for policy and value with small initialization (gain 0.1)
- **Heads:** Three separate heads with very small initialization (gain 0.01)

Initialization strategy from [lines 713-724]():
1. Body layers: orthogonal with gain √2
2. Extra FC layers: orthogonal with gain √0.1  
3. Output heads: orthogonal with gain √0.01

This careful initialization prevents the intrinsic value head from dominating early training.

**Sources:** [deep_rl_zoo/networks/policy.py:677-742]()

## Network Output Types

All curiosity networks use typed outputs via `NamedTuple` for clear interfaces:

| Output Type | Fields | Defined In | Used By |
|-------------|--------|------------|---------|
| `IcmNetworkOutput` | `pi_logits`, `features`, `pred_features` | curiosity.py:29 | ICM networks |
| `RndActorCriticNetworkOutputs` | `pi_logits`, `int_baseline`, `ext_baseline` | policy.py:53 | RND actor-critics |

```mermaid
graph LR
    subgraph "Curiosity Network Outputs"
        ICM["IcmNetworkOutput"]
        RND["RndActorCriticNetworkOutputs"]
        
        ICMFields["pi_logits: action predictions<br/>features: φ(s_t)<br/>pred_features: φ̂(s_t)"]
        RNDFields["pi_logits: policy distribution<br/>ext_baseline: V_ext(s)<br/>int_baseline: V_int(s)"]
    end
    
    ICM --> ICMFields
    RND --> RNDFields
```

**Sources:** [deep_rl_zoo/networks/curiosity.py:29-35](), [deep_rl_zoo/networks/policy.py:53-58]()

## Comparison Table

| Feature | ICM | RND | NGU Embedding |
|---------|-----|-----|---------------|
| **Primary Purpose** | Action-conditional prediction | Unconditional novelty | Episodic memory |
| **Intrinsic Reward** | Forward model error | Distillation error | K-NN distance |
| **Trainable Components** | All networks | Predictor only | All networks |
| **Auxiliary Task** | Inverse dynamics | None | Inverse dynamics |
| **Feature Dimension** | 128 (MLP), 288 (CNN) | 256 (standard), 128 (NGU) | 32 |
| **Action Dependent** | ✅ Yes | ❌ No | ❌ No (embedding) / ✅ Yes (inverse) |
| **Use Case** | Stochastic environments | Deterministic environments | Both + hard exploration |
| **Algorithms** | PPO-ICM | PPO-RND, NGU, Agent57 | NGU, Agent57 |

**Sources:** [deep_rl_zoo/networks/curiosity.py:1-335]()

## Implementation Notes

### Weight Initialization

Different curiosity networks use different initialization strategies:

- **ICM:** Uses `initialize_weights` with Kaiming uniform [curiosity.py:157]()
- **RND:** Uses orthogonal initialization with gain √2 [curiosity.py:230-233]()
- **NGU Embedding:** Uses `initialize_weights` with Kaiming uniform [curiosity.py:274]()
- **RND Actor-Critic (CNN):** Uses tiered orthogonal initialization with decreasing gains [policy.py:713-724]()

### Input Preprocessing

| Network | Normalization |
|---------|---------------|
| `IcmMlpNet` | None (expects normalized input) |
| `IcmNatureConvNet` | Divides by 255.0 |
| `RndConvNet` | None (uses running statistics externally) |
| `NGURndConvNet` | None (uses running statistics externally) |
| `NguEmbeddingConvNet` | Divides by 255.0 |

**Sources:** [deep_rl_zoo/networks/curiosity.py:169-170, 241, 278]()

### Common Utilities

Curiosity networks leverage shared utilities from `common.py`:

- **`calc_conv2d_output`**: Computes output dimensions after convolution [common.py:23-31]()
- **`initialize_weights`**: Kaiming uniform initialization for Conv2D and Linear layers [common.py:34-42]()
- **`NatureCnnBackboneNet`**: Standard DQN Nature paper CNN backbone [common.py:45-71]()

**Sources:** [deep_rl_zoo/networks/common.py:23-71]()

---

