<!-- source: DeepWiki mcp.deepwiki.com · repo JuliaReinforcementLearning/ReinforcementLearning.jl · page 6 Neural Networks and Utilities · fetched 2026-12-07 -->

# Neural Networks and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/blog/an_introduction_to_reinforcement_learning_jl_design_implementations_thoughts/index.md](docs/homepage/blog/an_introduction_to_reinforcement_learning_jl_design_implementations_thoughts/index.md)
- [docs/src/How_to_implement_a_new_algorithm.md](docs/src/How_to_implement_a_new_algorithm.md)
- [src/ReinforcementLearningCore/src/core/stages.jl](src/ReinforcementLearningCore/src/core/stages.jl)
- [src/ReinforcementLearningCore/src/show.jl](src/ReinforcementLearningCore/src/show.jl)
- [src/ReinforcementLearningCore/src/utils/basic.jl](src/ReinforcementLearningCore/src/utils/basic.jl)
- [src/ReinforcementLearningCore/src/utils/distributions.jl](src/ReinforcementLearningCore/src/utils/distributions.jl)
- [src/ReinforcementLearningCore/src/utils/networks.jl](src/ReinforcementLearningCore/src/utils/networks.jl)
- [src/ReinforcementLearningCore/test/utils/base.jl](src/ReinforcementLearningCore/test/utils/base.jl)
- [src/ReinforcementLearningCore/test/utils/networks.jl](src/ReinforcementLearningCore/test/utils/networks.jl)

</details>



This document covers the neural network components, distribution utilities, and core utility functions that enable deep reinforcement learning in ReinforcementLearning.jl. These components provide GPU-compatible, differentiable implementations of common deep RL building blocks.

For information about policies and learning algorithms that use these components, see [Policies and Learning](#5). For environment implementations, see [Environments](#4).

## Purpose and Scope

The neural networks and utilities module provides:

- **Neural Network Components**: Specialized architectures like `ActorCritic`, `GaussianNetwork`, and `CategoricalNetwork` for policy and value function approximation
- **Distribution Utilities**: GPU-compatible probability density functions and KL divergence calculations for continuous and discrete distributions
- **Core Utility Functions**: Essential algorithms like `discount_rewards`, `generalized_advantage_estimation`, and gradient clipping utilities
- **GPU Support**: CUDA-compatible implementations with proper device management

## Neural Network Architecture Overview

```mermaid
graph TB
    subgraph "Neural Network Components"
        ActorCritic["ActorCritic<br/>🎭 Combined Actor-Critic"]
        GaussianNetwork["GaussianNetwork<br/>📊 Continuous Actions"]
        SoftGaussianNetwork["SoftGaussianNetwork<br/>🔄 SAC-style Actions"]
        CovGaussianNetwork["CovGaussianNetwork<br/>📈 Full Covariance"]
        CategoricalNetwork["CategoricalNetwork<br/>🎯 Discrete Actions"]
        DuelingNetwork["DuelingNetwork<br/>⚔️ Dueling DQN"]
        PerturbationNetwork["PerturbationNetwork<br/>🔀 Action Perturbation"]
        VAE["VAE<br/>🧠 Variational Autoencoder"]
    end
    
    subgraph "Core Functionality"
        PolicyApprox["Policy Approximation<br/>π(a|s)"]
        ValueApprox["Value Approximation<br/>V(s), Q(s,a)"]
        ActionSampling["Action Sampling<br/>Exploration"]
    end
    
    subgraph "Applications"
        PPO["PPO<br/>Policy Optimization"]
        SAC["SAC<br/>Soft Actor-Critic"]
        DQN["DQN<br/>Q-Learning"]
        VAEApps["Offline RL<br/>Behavioral Cloning"]
    end
    
    %% Network to functionality mapping
    ActorCritic --> PolicyApprox
    ActorCritic --> ValueApprox
    GaussianNetwork --> PolicyApprox
    SoftGaussianNetwork --> PolicyApprox
    CovGaussianNetwork --> PolicyApprox
    CategoricalNetwork --> PolicyApprox
    DuelingNetwork --> ValueApprox
    PerturbationNetwork --> ActionSampling
    VAE --> PolicyApprox
    
    %% Functionality to applications
    PolicyApprox --> PPO
    PolicyApprox --> SAC
    ValueApprox --> DQN
    PolicyApprox --> VAEApps
    ActionSampling --> SAC
```

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:1-606]()

## Neural Network Components

### ActorCritic Architecture

The `ActorCritic` struct combines separate actor and critic networks for policy gradient algorithms:

```mermaid
graph LR
    subgraph "ActorCritic Structure"
        Input["State Input"]
        Actor["actor::A<br/>Neural Network"]
        Critic["critic::C<br/>Neural Network"]
        ActionLogits["Action Logits<br/>(no softmax!)"]
        StateValue["State Value<br/>V(s)"]
    end
    
    Input --> Actor
    Input --> Critic
    Actor --> ActionLogits
    Critic --> StateValue
    
    subgraph "Usage in Algorithms"
        PPOPolicy["PPO Policy"]
        A2CPolicy["A2C Policy"]
    end
    
    ActionLogits --> PPOPolicy
    StateValue --> PPOPolicy
    ActionLogits --> A2CPolicy
    StateValue --> A2CPolicy
```

The actor network must output logits without applying softmax activation, while the critic outputs a scalar state value. Both networks can share parameters through a common base network.

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:11-21]()

### Gaussian Networks for Continuous Control

#### Standard GaussianNetwork

The `GaussianNetwork` provides parameterized Gaussian distributions for continuous action spaces:

| Component | Purpose | Output |
|-----------|---------|---------|
| `pre` | Shared feature extractor | Hidden representation |
| `μ` | Mean network | Action means |
| `σ` | Standard deviation network | Action std devs |
| `squash` | Action transformation | Bounded actions |

The network supports both sampling and log probability computation with optional action squashing via `tanh` or `identity`:

```mermaid
graph TD
    subgraph "GaussianNetwork Forward Pass"
        State["state::AbstractArray"]
        Pre["pre(state)"]
        Mu["μ(hidden)"]
        Sigma["σ(hidden)"]
        Clamp["clamp(σ, min_σ, max_σ)"]
        Sample["μ + σ * ε<br/>ε ~ N(0,I)"]
        Squash["squash(action)"]
        LogProb["diagnormlogpdf(μ, σ, action)"]
    end
    
    State --> Pre
    Pre --> Mu
    Pre --> Sigma
    Sigma --> Clamp
    Mu --> Sample
    Clamp --> Sample
    Sample --> Squash
    Sample --> LogProb
```

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:28-117]()

#### SoftGaussianNetwork for SAC

The `SoftGaussianNetwork` implements the reparameterization trick with tanh squashing for Soft Actor-Critic:

- Uses differentiable sampling (no `ignore_derivatives`)
- Applies tanh squashing with log probability correction
- Optimized for SAC-style policy updates

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:124-202]()

#### CovGaussianNetwork for Full Covariance

The `CovGaussianNetwork` supports multivariate Gaussian policies with full covariance matrices:

- Outputs mean vectors and Cholesky decomposition parameters
- Reconstructs covariance from triangular matrix representation
- Supports batch sampling with proper dimensionality handling

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:209-344](), [src/ReinforcementLearningCore/src/utils/networks.jl:359-381]()

### Discrete Action Networks

#### CategoricalNetwork

The `CategoricalNetwork` handles discrete action spaces with optional action masking:

| Method | Purpose | Returns |
|--------|---------|---------|
| `(model)(state; is_sampling=false)` | Forward pass | Logits or sampled actions |
| `(model)(state, mask; is_sampling=true)` | Masked sampling | Valid actions only |
| `(model)(state, n_samples)` | Batch sampling | Multiple actions per state |

The network uses the Gumbel-Max trick for differentiable discrete sampling and supports invalid action masking by setting masked logits to `-Inf`.

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:389-498]()

#### DuelingNetwork

The `DuelingNetwork` implements the Dueling DQN architecture:

```mermaid
graph TB
    subgraph "Dueling Architecture"
        State["State Input"]
        Base["base::B<br/>Shared Features"]
        Val["val::V<br/>State Value"]
        Adv["adv::A<br/>Advantage Values"]
        Combine["val + adv - mean(adv)"]
        QValues["Q-Values"]
    end
    
    State --> Base
    Base --> Val
    Base --> Adv
    Val --> Combine
    Adv --> Combine
    Combine --> QValues
```

The final Q-values are computed as: `Q(s,a) = V(s) + A(s,a) - mean(A(s,·))`

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:505-523]()

### Specialized Networks

#### PerturbationNetwork

Used for behavioral cloning and offline RL, adds bounded perturbations to actions:

- Combines state and action inputs
- Outputs perturbations in range `[-ϕ, ϕ]`
- Ensures final actions remain in valid bounds `[-1, 1]`

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:530-556]()

#### Variational Autoencoder (VAE)

Supports generative modeling for offline RL applications:

- Encoder network produces latent mean and variance
- Decoder generates actions from latent codes
- Includes VAE loss computation with reconstruction and KL terms

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:563-606]()

## Distribution Utilities

The distribution utilities provide GPU-compatible implementations of probability density functions and divergences:

### Probability Density Functions

```mermaid
graph TB
    subgraph "Distribution Functions"
        normlogpdf["normlogpdf<br/>Univariate Normal"]
        diagnormlogpdf["diagnormlogpdf<br/>Diagonal Multivariate Normal"]
        mvnormlogpdf["mvnormlogpdf<br/>Full Multivariate Normal"]
    end
    
    subgraph "KL Divergence Functions"
        normkldivergence["normkldivergence<br/>Univariate KL"]
        diagnormkldivergence["diagnormkldivergence<br/>Diagonal Multivariate KL"]
        mvnormkldivergence["mvnormkldivergence<br/>Full Multivariate KL"]
    end
    
    subgraph "Applications"
        PolicyLoss["Policy Gradient Loss"]
        RegularizationLoss["KL Regularization"]
        VariationalLoss["Variational Bounds"]
    end
    
    normlogpdf --> PolicyLoss
    diagnormlogpdf --> PolicyLoss
    mvnormlogpdf --> PolicyLoss
    normkldivergence --> RegularizationLoss
    diagnormkldivergence --> RegularizationLoss
    mvnormkldivergence --> VariationalLoss
```

All functions include epsilon parameters for numerical stability and support both CPU and GPU arrays.

Sources: [src/ReinforcementLearningCore/src/utils/distributions.jl:1-140]()

### Key Distribution Functions

| Function | Purpose | Input Dimensions |
|----------|---------|------------------|
| `normlogpdf(μ, σ, x)` | Univariate normal log-pdf | Scalars or same-shaped arrays |
| `diagnormlogpdf(μ, σ, x)` | Diagonal multivariate log-pdf | Vectors, matrices, or 3D arrays |
| `mvnormlogpdf(μ, L, x)` | Full multivariate log-pdf | Mean vector, Cholesky L, samples |

The multivariate functions support batch computation across the last dimension and handle both 2D (matrix) and 3D (batched) inputs.

Sources: [src/ReinforcementLearningCore/src/utils/distributions.jl:12-66]()

## Core Utility Functions

### Reward Processing

#### discount_rewards Function

The `discount_rewards` function computes discounted cumulative rewards with support for terminal states:

```mermaid
graph LR
    subgraph "Discount Rewards Computation"
        Rewards["rewards::Vector"]
        Terminal["terminal::Vector{Bool}"]
        Gamma["γ::Float32"]
        Init["init::Float32"]
        
        Process["Backward Pass<br/>R[i] = r[i] + γ*R[i+1]*(!terminal[i])"]
        
        Output["Discounted Returns"]
    end
    
    Rewards --> Process
    Terminal --> Process
    Gamma --> Process
    Init --> Process
    Process --> Output
```

Supports both 1D and 2D arrays with dimension specification (`dims=1` or `dims=2`).

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:124-235]()

#### generalized_advantage_estimation Function

Implements GAE-λ for policy gradient algorithms:

```julia
# GAE formula: A[i] = δ[i] + (γλ)δ[i+1] + (γλ)²δ[i+2] + ...
# where δ[i] = r[i] + γV[i+1] - V[i]
```

The function processes rewards and value estimates to compute advantage estimates with configurable discount factor `γ` and GAE parameter `λ`.

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:334-417]()

### Gradient Utilities

#### Gradient Clipping

| Function | Purpose |
|----------|---------|
| `global_norm(gs, ps)` | Compute L2 norm of gradients |
| `clip_by_global_norm!(gs, ps, clip_norm)` | Clip gradients by global norm |

These functions help stabilize training by preventing gradient explosion.

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:19-29]()

### Array Operations

#### Utility Functions

| Function | Purpose | Use Case |
|----------|---------|----------|
| `find_all_max(x, mask)` | Find all maximum values | Action selection with masking |
| `flatten_batch(x)` | Merge last two dimensions | Batch processing |
| `orthogonal(dims...)` | Generate orthogonal matrices | Weight initialization |

The `find_all_max` function supports GPU arrays and optional boolean masking for valid action selection.

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:91-121]()

## GPU Support and Extensions

### Device Management

The neural network components integrate with Flux.jl's device management system:

- Support for `gpu()` and `cpu()` transfers
- CUDA-compatible random number generation
- Scalar indexing safety with `CUDA.allowscalar(false)`

### Testing Framework

The test suite validates GPU compatibility across all network types:

```mermaid
graph TB
    subgraph "GPU Testing Strategy"
        CPUTest["CPU Reference Tests"]
        CUDATest["CUDA Compatibility Tests"]
        GradientTest["Gradient Consistency Tests"]
        
        Components["Network Components"]
        
        CPUTest --> Components
        CUDATest --> Components  
        GradientTest --> Components
    end
    
    subgraph "Test Coverage"
        ForwardPass["Forward Pass"]
        BackwardPass["Backward Pass"]
        Sampling["Action Sampling"]
        LogProb["Log Probability"]
    end
    
    Components --> ForwardPass
    Components --> BackwardPass
    Components --> Sampling
    Components --> LogProb
```

The tests ensure that sampling and log probability computations produce identical gradients whether computed separately or together.

Sources: [src/ReinforcementLearningCore/test/utils/networks.jl:1-387]()

### Random Number Generation

All networks support both CPU and GPU random number generators:

- Default: `Random.default_rng()`  
- CUDA: `CUDA.CURAND.RNG()`
- Custom RNG support for reproducibility

The `ignore_derivatives()` wrapper ensures sampling operations don't interfere with gradient computation.

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:69-70](), [src/ReinforcementLearningCore/test/utils/networks.jl:120]()

---

