# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/codebase_overview.md](docs/codebase_overview.md)
- [docs/mujoco_setup.md](docs/mujoco_setup.md)
- [docs/workflow.md](docs/workflow.md)

</details>



## Purpose and Scope

This document provides an overview of the Implicit Behavioral Cloning (IBC) repository, which implements the IBC algorithm for robot policy learning using Energy-Based Models (EBMs). IBC treats supervised policy learning as an implicit modeling problem, using MCMC sampling to generate actions rather than explicit regression.

This overview covers the repository's core architecture, key components, and supported environments. For detailed information about specific subsystems, see:
- IBC agents and policy implementation: [Core IBC System](#2)
- Environment configurations: [Environments](#3) 
- Training procedures: [Training and Evaluation](#5)
- Setup and usage instructions: [Developer Guide](#8)

Sources: [README.md:1-327](), [docs/codebase_overview.md:1-31]()

## System Architecture

The IBC repository is organized around a core algorithm implementation with supporting infrastructure for environments, data collection, and evaluation.

#### High-Level Component Organization

```mermaid
graph TB
    subgraph "Entry Points"
        shell["Shell Scripts<br/>run_*.sh"]
        main["main.py<br/>train_eval.py"]
        config["Gin Config Files<br/>*.gin"]
    end
    
    subgraph "Core Algorithm"
        ibc_agent["ImplicitBCAgent<br/>ibc/agents/ibc_agent.py"]
        ibc_policy["IbcPolicy<br/>ibc/agents/ibc_policy.py"]
        mcmc["MCMC Sampling<br/>ibc/agents/mcmc.py"]
        losses["EBM Losses<br/>ibc/losses/ebm_loss.py"]
    end
    
    subgraph "Alternative Agents"
        mse_agent["MseBehavioralCloningAgent<br/>ibc/agents/mse_agent.py"]
        mdn_agent["MdnBehavioralCloningAgent<br/>ibc/agents/mdn_agent.py"]
    end
    
    subgraph "Data Pipeline"
        policy_eval["policy_eval.py<br/>Data Collection"]
        oracles["Oracle Policies<br/>environments/"]
        normalizers["get_normalizers.py<br/>Data Processing"]
    end
    
    subgraph "Environments"
        block_push["Block Pushing<br/>environments/"]
        particle["Particle Navigation<br/>environments/"]
        d4rl["D4RL Tasks<br/>environments/"]
    end
    
    subgraph "Neural Networks"
        mlp_ebm["MLPEBM<br/>networks/"]
        conv_ebm["ConvMLPEBM<br/>networks/"]
        resnet["ResNet Actor<br/>networks/"]
    end
    
    shell --> main
    config --> main
    main --> ibc_agent
    main --> mse_agent
    main --> mdn_agent
    
    ibc_agent --> ibc_policy
    ibc_agent --> mcmc
    ibc_agent --> losses
    ibc_policy --> mcmc
    
    policy_eval --> oracles
    oracles --> block_push
    oracles --> particle
    oracles --> d4rl
    
    ibc_agent --> mlp_ebm
    ibc_agent --> conv_ebm
    mse_agent --> resnet
```

Sources: [README.md:43-109](), [docs/codebase_overview.md:6-26]()

## Core Components

The following diagram maps the key algorithmic concepts to their concrete implementations in the codebase:

#### IBC Algorithm Implementation Mapping

```mermaid
graph TB
    subgraph "Training Process"
        train_eval["train_eval.py:main()"]
        agent_train["agent.train()"]
        compute_loss["agent._compute_loss()"]
    end
    
    subgraph "IBC Agent Core"
        ImplicitBCAgent["ImplicitBCAgent<br/>ibc/agents/ibc_agent.py"]
        ebm_loss["ebm_loss.py:info_nce()<br/>ebm_loss.py:cd_loss()"]
        mcmc_counter["mcmc.py:sample_actions()"]
        gradient_penalty["gradient_loss.py"]
    end
    
    subgraph "Policy Inference"
        IbcPolicy["IbcPolicy<br/>ibc/agents/ibc_policy.py"]
        mcmc_sampling["mcmc.py:dfo_mcmc()<br/>mcmc.py:langevin_mcmc()"]
        MappedCategorical["MappedCategorical<br/>ibc/agents/ibc_policy.py"]
    end
    
    subgraph "Network Architectures"
        MLPEBM["MLPEBM<br/>networks/mlp_ebm.py"]
        ConvMLPEBM["ConvMLPEBM<br/>networks/pixel_ebm.py"]
        SpectralNorm["SpectralNormalization<br/>networks/common.py"]
    end
    
    subgraph "Configuration"
        gin_configs["*.gin files<br/>configs/"]
        hyperparams["batch_size, learning_rate<br/>num_counter_examples"]
        mcmc_params["num_samples, noise_scale<br/>sample_from_buffer"]
    end
    
    train_eval --> ImplicitBCAgent
    ImplicitBCAgent --> agent_train
    agent_train --> compute_loss
    compute_loss --> ebm_loss
    compute_loss --> mcmc_counter
    compute_loss --> gradient_penalty
    
    ImplicitBCAgent --> IbcPolicy
    IbcPolicy --> mcmc_sampling
    IbcPolicy --> MappedCategorical
    
    ImplicitBCAgent --> MLPEBM
    ImplicitBCAgent --> ConvMLPEBM
    MLPEBM --> SpectralNorm
    ConvMLPEBM --> SpectralNorm
    
    gin_configs --> hyperparams
    gin_configs --> mcmc_params
    hyperparams --> ImplicitBCAgent
    mcmc_params --> IbcPolicy
```

Sources: [docs/codebase_overview.md:15-25](), [README.md:76-86]()

## Key Algorithmic Concepts

IBC differs from traditional behavioral cloning approaches by treating policy learning as an implicit modeling problem rather than explicit regression.

| Approach | Implementation | Key Classes | Action Generation |
|----------|---------------|-------------|-------------------|
| **IBC (Implicit)** | Energy-Based Model + MCMC | `ImplicitBCAgent`, `IbcPolicy` | MCMC sampling from energy landscape |
| **MSE (Explicit)** | Direct regression | `MseBehavioralCloningAgent` | Deterministic neural network output |
| **MDN (Explicit)** | Mixture of Gaussians | `MdnBehavioralCloningAgent` | Sampling from learned mixture distribution |

The core insight is that IBC can handle multimodal action distributions and complex behaviors that explicit models struggle with, particularly in high-dimensional action spaces and contact-rich manipulation tasks.

Sources: [README.md:16-18](), [docs/codebase_overview.md:16-23]()

## Training and Evaluation Pipeline

The system follows a standard data collection → training → evaluation workflow:

#### Training Pipeline Flow

```mermaid
flowchart TD
    subgraph "Data Collection"
        oracle_policies["Oracle Policies<br/>oriented_push_oracle.py<br/>particle_oracles.py<br/>reach_oracle.py"]
        policy_eval_collect["policy_eval.py<br/>--mode=collect"]
        tfrecords["TFRecord Files<br/>data/*.tfrecord"]
    end
    
    subgraph "Training Setup"
        get_normalizers["get_normalizers.py<br/>Compute statistics"]
        gin_config["Gin Configuration<br/>configs/*.gin"]
        train_eval_main["train_eval.py:main()"]
    end
    
    subgraph "Training Loop"
        load_data["Load batches from TFRecords"]
        agent_train["agent.train(experience)"]
        log_metrics["Log to TensorBoard"]
        save_checkpoint["Save model checkpoints"]
    end
    
    subgraph "Evaluation"
        policy_eval_eval["policy_eval.py<br/>--mode=evaluate"]
        env_rollout["Environment rollouts"]
        video_recording["MP4 video generation"]
        success_metrics["Success rate, distance metrics"]
    end
    
    oracle_policies --> policy_eval_collect
    policy_eval_collect --> tfrecords
    tfrecords --> get_normalizers
    get_normalizers --> gin_config
    gin_config --> train_eval_main
    
    train_eval_main --> load_data
    load_data --> agent_train
    agent_train --> log_metrics
    log_metrics --> save_checkpoint
    save_checkpoint --> policy_eval_eval
    
    policy_eval_eval --> env_rollout
    env_rollout --> video_recording
    env_rollout --> success_metrics
```

Sources: [docs/workflow.md:1-40](), [README.md:43-109]()

## Environment Support

The repository supports three main categories of environments for testing IBC algorithms:

| Environment | Description | Key Features | Data Generation |
|-------------|-------------|--------------|-----------------|
| **Particle** | N-dimensional navigation | Multi-goal reaching, configurable dimensionality | `particle_oracles.py` |
| **Block Pushing** | Manipulation tasks | States/pixels, REACH/PUSH/INSERT tasks | `oriented_push_oracle.py`, `reach_oracle.py` |
| **D4RL** | Benchmark suite | Human demonstrations, standardized evaluation | Pre-processed datasets |

Each environment includes oracle policies for data generation and standardized evaluation metrics for comparing different behavioral cloning approaches.

Sources: [README.md:114-299](), [docs/codebase_overview.md:8-9]()

## Repository Structure

The codebase is organized to separate algorithm-agnostic components from IBC-specific implementations:

```
ibc/
├── data/                    # Data generation and processing tools
├── environments/            # Environment implementations  
├── networks/               # Neural network architectures
└── ibc/                    # IBC-specific algorithm implementations
    ├── agents/             # Core IBC, MSE, MDN agents
    ├── losses/             # EBM loss functions
    ├── configs/            # Gin configuration files
    └── *.py               # Training utilities
```

This structure enables easy experimentation with different algorithms on the same environments and datasets, while maintaining clear separation between core algorithm logic and supporting infrastructure.

Sources: [docs/codebase_overview.md:3-11]()

---

# Page: Core IBC System

# Core IBC System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/agents/ibc_agent.py](ibc/agents/ibc_agent.py)
- [ibc/agents/mdn_agent.py](ibc/agents/mdn_agent.py)
- [ibc/agents/mse_agent.py](ibc/agents/mse_agent.py)
- [ibc/losses/ebm_loss.py](ibc/losses/ebm_loss.py)

</details>



This document covers the core components of the Implicit Behavioral Cloning (IBC) algorithm, including the main agent implementations, Energy-Based Model (EBM) loss functions, and the fundamental training mechanics. For detailed information about specific agents and their implementations, see [IBC Agents](#2.1). For policy execution and MCMC action sampling strategies, see [IBC Policy and Action Generation](#2.2). For the complete training orchestration, see [Training Pipeline](#2.3).

## System Overview

The core IBC system implements three main agent types that represent different approaches to behavioral cloning. The `ImplicitBCAgent` is the primary implementation using Energy-Based Models, while `MseBehavioralCloningAgent` and `MdnBehavioralCloningAgent` serve as baselines using direct regression and mixture density networks respectively.

### Core Agent Architecture

```mermaid
graph TB
    subgraph "Agent Hierarchy"
        BaseAgent["BehavioralCloningAgent<br/>(base_agent.py)"]
        IbcAgent["ImplicitBCAgent<br/>(ibc_agent.py)"]
        MseAgent["MseBehavioralCloningAgent<br/>(mse_agent.py)"]
        MdnAgent["MdnBehavioralCloningAgent<br/>(mdn_agent.py)"]
    end
    
    subgraph "Policy System"
        IbcPolicy["IbcPolicy<br/>(ibc_policy.py)"]
        MsePolicy["MsePolicyWrapper<br/>(mse_policy.py)"]
        MdnPolicy["MdnPolicyWrapper<br/>(mdn_policy.py)"]
    end
    
    subgraph "Loss Functions"
        EbmLoss["EBM Loss Functions<br/>(ebm_loss.py)"]
        InfoNCE["info_nce()"]
        CD["cd()"]
        CDKL["cd_kl()"]
        ClippedCD["clipped_cd()"]
    end
    
    subgraph "MCMC Methods"
        Langevin["langevin_actions_given_obs()"]
        DFO["iterative_dfo()"]
    end
    
    BaseAgent --> IbcAgent
    BaseAgent --> MseAgent
    BaseAgent --> MdnAgent
    
    IbcAgent --> IbcPolicy
    MseAgent --> MsePolicy
    MdnAgent --> MdnPolicy
    
    IbcAgent --> EbmLoss
    EbmLoss --> InfoNCE
    EbmLoss --> CD
    EbmLoss --> CDKL
    EbmLoss --> ClippedCD
    
    IbcPolicy --> Langevin
    IbcPolicy --> DFO
```

**Sources:** [ibc/agents/ibc_agent.py:40-131](), [ibc/agents/mse_agent.py:34-80](), [ibc/agents/mdn_agent.py:32-74](), [ibc/losses/ebm_loss.py:21-149]()

## Agent Implementation Details

### ImplicitBCAgent

The `ImplicitBCAgent` is the core implementation of the IBC algorithm. It treats behavioral cloning as learning an Energy-Based Model where expert actions have low energy and counter-examples have high energy.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `cloning_network` | EBM that scores state-action pairs | MLPEBM or ConvMLPEBM |
| `num_counter_examples` | Number of negative samples per training step | Default: 256 |
| `ebm_loss_type` | Loss function for EBM training | 'info_nce', 'cd', 'cd_kl', 'clipped_cd' |
| `fraction_langevin_samples` | Fraction using Langevin MCMC | Default: 1.0 |
| `fraction_dfo_samples` | Fraction using DFO optimization | Default: 0.0 |

### Baseline Agents

The `MseBehavioralCloningAgent` implements standard behavioral cloning using Mean Squared Error loss between predicted and expert actions. The `MdnBehavioralCloningAgent` uses Mixture Density Networks to model multimodal action distributions.

**Sources:** [ibc/agents/ibc_agent.py:43-96](), [ibc/agents/mse_agent.py:37-61](), [ibc/agents/mdn_agent.py:35-59]()

## EBM Training Process

The core training loop for the `ImplicitBCAgent` follows an energy-based contrastive learning approach:

### Counter-Example Generation and Loss Computation

```mermaid
flowchart TD
    Obs["observations<br/>[B x obs_spec]"]
    Actions["expert_actions<br/>[B x act_spec]"]
    
    subgraph "Counter-Example Generation"
        Uniform["random_uniform_actions<br/>tensor_spec.sample_spec_nest()"]
        Langevin["langevin_actions_given_obs()<br/>MCMC optimization"]
        DFO["iterative_dfo()<br/>Derivative-free optimization"]
        Mix["Mix by fractions:<br/>fraction_langevin_samples<br/>fraction_dfo_samples"]
    end
    
    subgraph "EBM Forward Pass"
        CombinedActions["combined_true_counter_actions<br/>[B*(n+1) x act_spec]"]
        Network["cloning_network<br/>(obs, actions) -> energies"]
        Predictions["predictions<br/>[B x n+1]"]
    end
    
    subgraph "Loss Computation"
        EbmLoss["_compute_ebm_loss()"]
        InfoNCE["info_nce(): classification loss"]
        CD["cd(): contrastive divergence"]
        GradPenalty["gradient_loss.grad_penalty()"]
    end
    
    Obs --> Uniform
    Obs --> Langevin
    Obs --> DFO
    
    Uniform --> Mix
    Langevin --> Mix
    DFO --> Mix
    
    Mix --> CombinedActions
    Actions --> CombinedActions
    Obs --> Network
    CombinedActions --> Network
    Network --> Predictions
    
    Predictions --> EbmLoss
    EbmLoss --> InfoNCE
    EbmLoss --> CD
    EbmLoss --> GradPenalty
```

**Sources:** [ibc/agents/ibc_agent.py:340-475](), [ibc/agents/ibc_agent.py:170-240](), [ibc/agents/ibc_agent.py:302-338]()

## EBM Loss Functions

The system supports multiple EBM loss formulations, each with different theoretical motivations:

### Loss Function Implementations

| Loss Type | Function | Purpose | Key Features |
|-----------|----------|---------|--------------|
| `info_nce` | `ebm_loss.info_nce()` | Classification-based EBM training | Uses softmax temperature, treats as multi-class problem |
| `cd` | `ebm_loss.cd()` | Simple contrastive divergence | `mean(energy_samples) - mean(energy_data)` |
| `cd_kl` | `ebm_loss.cd_kl()` | Improved CD with KL regularization | Adds entropy regularization term |
| `clipped_cd` | `ebm_loss.clipped_cd()` | Distance-aware contrastive loss | Ignores "close enough" counter-examples |

### InfoNCE Loss Detail

The InfoNCE loss treats EBM training as a classification problem where the goal is to identify the expert action among counter-examples:

```python
# From ebm_loss.py:39-47
softmaxed_predictions = tf.nn.softmax(predictions / softmax_temperature, axis=-1)
indices = tf.ones((batch_size,), dtype=tf.int32) * num_counter_examples  
labels = tf.one_hot(indices, depth=num_counter_examples + 1)
per_example_loss = kl(labels, softmaxed_predictions)
```

**Sources:** [ibc/losses/ebm_loss.py:21-48](), [ibc/losses/ebm_loss.py:51-64](), [ibc/losses/ebm_loss.py:67-101](), [ibc/losses/ebm_loss.py:104-149]()

## Configuration and Extensibility

The core IBC system is highly configurable through Gin configuration. Key configuration points include:

- **EBM Loss Type**: Controlled by `ebm_loss_type` parameter in `ImplicitBCAgent`
- **MCMC Strategy**: Controlled by `fraction_langevin_samples` and `fraction_dfo_samples`
- **Network Architecture**: Supports both MLP and ConvMLP variants for different observation types
- **Training Parameters**: Configurable `num_counter_examples`, `softmax_temperature`, gradient penalties

The system is designed for extensibility, with clear separation between the agent logic, policy execution, and loss computation, allowing for easy addition of new loss functions or MCMC methods.

**Sources:** [ibc/agents/ibc_agent.py:57-66](), [ibc/agents/ibc_agent.py:85-96]()

---

# Page: IBC Agents

# IBC Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/agents/ibc_agent.py](ibc/agents/ibc_agent.py)
- [ibc/agents/mdn_agent.py](ibc/agents/mdn_agent.py)
- [ibc/agents/mse_agent.py](ibc/agents/mse_agent.py)
- [ibc/losses/ebm_loss.py](ibc/losses/ebm_loss.py)

</details>



This document covers the core behavioral cloning agents in the IBC codebase, including the main `ImplicitBCAgent` that implements the IBC algorithm, and the baseline `MseBehavioralCloningAgent` and `MdnBehavioralCloningAgent`. These agents are responsible for learning behavioral policies from expert demonstrations using different training methodologies.

For information about the policy classes that these agents use for action generation, see [IBC Policy and Action Generation](#2.2). For details on the training pipeline that orchestrates these agents, see [Training Pipeline](#2.3).

## Agent Architecture Overview

The IBC system implements three distinct behavioral cloning approaches through specialized agent classes. All agents inherit from a common `BehavioralCloningAgent` base class and follow the TF-Agents framework conventions.

### Agent Class Hierarchy

```mermaid
graph TD
    A["BehavioralCloningAgent<br/>(base_agent.py)"] --> B["ImplicitBCAgent<br/>(ibc_agent.py)"]
    A --> C["MseBehavioralCloningAgent<br/>(mse_agent.py)"]
    A --> D["MdnBehavioralCloningAgent<br/>(mdn_agent.py)"]
    
    B --> E["IbcPolicy<br/>(ibc_policy.py)"]
    C --> F["MsePolicyWrapper<br/>(mse_policy.py)"]
    D --> G["MdnPolicyWrapper<br/>(mdn_policy.py)"]
    
    B --> H["EBM Loss Functions<br/>(ebm_loss.py)"]
    H --> I["info_nce()"]
    H --> J["cd()"]
    H --> K["cd_kl()"]
    H --> L["clipped_cd()"]
```

Sources: [ibc/agents/ibc_agent.py:40-41](), [ibc/agents/mse_agent.py:34-35](), [ibc/agents/mdn_agent.py:32-33]()

### Agent Comparison

| Agent | Training Method | Loss Function | Policy Type | Primary Use Case |
|-------|----------------|---------------|-------------|------------------|
| `ImplicitBCAgent` | Energy-Based Models + MCMC | InfoNCE, CD, CD-KL | `IbcPolicy` | Main IBC algorithm |
| `MseBehavioralCloningAgent` | Direct regression | Mean Squared Error | `MsePolicyWrapper` | Baseline comparison |
| `MdnBehavioralCloningAgent` | Mixture density | Negative log-likelihood | `MdnPolicyWrapper` | Multi-modal baseline |

Sources: [ibc/agents/ibc_agent.py:59](), [ibc/agents/mse_agent.py:107](), [ibc/agents/mdn_agent.py:96]()

## ImplicitBCAgent

The `ImplicitBCAgent` implements the core IBC algorithm using Energy-Based Models (EBMs) trained with contrastive learning. This agent learns an energy function that assigns low energy to expert actions and high energy to counter-examples.

### Key Configuration Parameters

The `ImplicitBCAgent` accepts extensive configuration through its constructor:

- **MCMC Sampling**: `fraction_dfo_samples`, `fraction_langevin_samples` control the mix of optimization methods
- **Loss Configuration**: `ebm_loss_type` selects from `'info_nce'`, `'cd'`, `'cd_kl'`, `'clipped_cd'`, `'soft_clipped_cd'`
- **Counter Examples**: `num_counter_examples` sets the number of negative samples (default 256)
- **Regularization**: `add_grad_penalty`, `grad_norm_type` control gradient penalties

Sources: [ibc/agents/ibc_agent.py:43-66]()

### Training Process Flow

```mermaid
flowchart TD
    A["Experience Input<br/>(observations, actions)"] --> B["_make_counter_example_actions()"]
    B --> C["Generate Counter Examples"]
    C --> D["Random Uniform<br/>tensor_spec.sample_spec_nest()"]
    C --> E["DFO Optimization<br/>mcmc.iterative_dfo()"]
    C --> F["Langevin Dynamics<br/>mcmc.langevin_actions_given_obs()"]
    
    D --> G["Combine Counter Examples<br/>by fraction ratios"]
    E --> G
    F --> G
    
    G --> H["Network Forward Pass<br/>cloning_network()"]
    A --> H
    
    H --> I["EBM Loss Computation<br/>_compute_ebm_loss()"]
    I --> J["info_nce() / cd() / cd_kl()"]
    
    J --> K["Gradient Penalty<br/>gradient_loss.grad_penalty()"]
    K --> L["Total Loss<br/>common.aggregate_losses()"]
```

Sources: [ibc/agents/ibc_agent.py:132-301](), [ibc/agents/ibc_agent.py:340-475]()

### Counter Example Generation

The agent generates negative samples through three methods, controlled by fraction parameters:

1. **Random Uniform**: Samples from `action_sampling_spec` bounds
2. **DFO (Derivative-Free Optimization)**: Uses `mcmc.iterative_dfo()` for optimization-based sampling
3. **Langevin Dynamics**: Uses `mcmc.langevin_actions_given_obs()` for gradient-based MCMC

The final counter examples combine these methods based on configured fractions:

```python
# From ibc_agent.py lines 416-430
fraction_init_samples = (1. - self._fraction_dfo_samples - self._fraction_langevin_samples)
init_num_indices = int(fraction_init_samples * self._num_counter_examples)
dfo_num_indices = int(self._fraction_dfo_samples * self._num_counter_examples)
langevin_num_indices = int(self._fraction_langevin_samples * self._num_counter_examples)
```

Sources: [ibc/agents/ibc_agent.py:340-475]()

### EBM Loss Functions

The `ImplicitBCAgent` supports multiple EBM loss functions through the `_compute_ebm_loss()` method:

```mermaid
graph TD
    A["_compute_ebm_loss()"] --> B["ebm_loss_type"]
    B --> C["'info_nce'<br/>Classification-based"]
    B --> D["'cd'<br/>Simple contrastive divergence"]
    B --> E["'cd_kl'<br/>CD + KL regularization"]
    B --> F["'clipped_cd'<br/>Distance-aware CD"]
    B --> G["'soft_clipped_cd'<br/>Soft clipping variant"]
    
    C --> H["ebm_loss.info_nce()"]
    D --> I["ebm_loss.cd()"]
    E --> J["ebm_loss.cd_kl()"]
    F --> K["ebm_loss.clipped_cd(soft=False)"]
    G --> L["ebm_loss.clipped_cd(soft=True)"]
```

Sources: [ibc/agents/ibc_agent.py:302-338]()

## MseBehavioralCloningAgent

The `MseBehavioralCloningAgent` implements standard behavioral cloning using mean squared error loss. This serves as a baseline for comparison with the IBC approach.

### Training Process

The MSE agent follows a straightforward supervised learning approach:

1. **Forward Pass**: `cloning_network(observations)` produces action predictions
2. **Loss Computation**: `tf.losses.mse(actions, bc_action)` computes per-action MSE
3. **Aggregation**: `tf.add_n()` sums losses across all action dimensions

```python
# From mse_agent.py lines 107-110
losses = tf.nest.map_structure(tf.losses.mse, actions, bc_action)
losses = tf.nest.flatten(losses)
per_example_loss = tf.add_n(losses)
```

Sources: [ibc/agents/mse_agent.py:82-128]()

### Policy Integration

The MSE agent uses a `MsePolicyWrapper` that directly outputs the network's predictions without additional sampling or optimization.

Sources: [ibc/agents/mse_agent.py:67-70]()

## MdnBehavioralCloningAgent

The `MdnBehavioralCloningAgent` implements behavioral cloning using Mixture Density Networks (MDNs) to handle multi-modal action distributions.

### Training Process

The MDN agent treats the cloning network output as a probability distribution:

1. **Distribution Output**: `cloning_network()` produces a `tfp.distributions.Distribution`
2. **Negative Log-Likelihood**: `-bc_output.log_prob(actions)` computes the loss
3. **Direct Optimization**: No additional sampling required during training

```python
# From mdn_agent.py lines 96
per_example_loss = -bc_output.log_prob(actions)
```

Sources: [ibc/agents/mdn_agent.py:76-114]()

### Policy Integration

The MDN agent uses a `MdnPolicyWrapper` that can sample from the learned distribution during policy execution.

Sources: [ibc/agents/mdn_agent.py:61-64]()

## EBM Loss Functions

The EBM loss functions in `ebm_loss.py` provide different approaches to training energy-based models for the `ImplicitBCAgent`.

### InfoNCE Loss

The `info_nce()` function treats EBM training as a classification problem:

- Applies softmax to energy predictions with temperature scaling
- Uses KL divergence between one-hot labels (true action) and softmax predictions
- Most commonly used loss in IBC configurations

Sources: [ibc/losses/ebm_loss.py:21-48]()

### Contrastive Divergence Variants

1. **Simple CD**: `cd()` - Basic energy difference between data and samples
2. **CD-KL**: `cd_kl()` - Adds KL regularization term for improved sample diversity
3. **Clipped CD**: `clipped_cd()` - Distance-aware loss that treats nearby actions differently

```mermaid
graph LR
    A["Energy Predictions<br/>[B x n+1]"] --> B["energy_data = predictions[:, -1:]"]
    A --> C["energy_samp = predictions[:, :-1]"]
    B --> D["CD Loss<br/>mean(energy_samp) - mean(energy_data)"]
    C --> D
    
    D --> E["Simple CD<br/>cd()"]
    D --> F["CD + KL Term<br/>cd_kl()"]
    D --> G["Distance Clipping<br/>clipped_cd()"]
```

Sources: [ibc/losses/ebm_loss.py:51-148]()

The choice of loss function significantly impacts training dynamics and final policy performance, with `info_nce` being the most stable and commonly used option.

---

# Page: IBC Policy and Action Generation

# IBC Policy and Action Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/agents/ibc_policy.py](ibc/agents/ibc_policy.py)
- [ibc/configs/d4rl/mlp_mdn.gin](ibc/configs/d4rl/mlp_mdn.gin)
- [ibc/configs/d4rl/mlp_mse_best.gin](ibc/configs/d4rl/mlp_mse_best.gin)

</details>



This document covers the action generation system at the heart of the IBC algorithm, specifically the `IbcPolicy` class and its MCMC-based sampling strategies. This system takes observations and generates actions using Energy-Based Model (EBM) guidance combined with Monte Carlo Markov Chain (MCMC) optimization.

For information about the training agents that use this policy system, see [IBC Agents](#2.1). For details about the overall training pipeline orchestration, see [Training Pipeline](#2.3).

## Overview

The IBC action generation system uses a fundamentally different approach from standard behavioral cloning. Instead of directly predicting actions, it uses an Energy-Based Model to score observation-action pairs, then employs MCMC methods to find high-probability actions through iterative sampling and optimization.

## Action Generation Flow

```mermaid
flowchart TD
    A["observations"] --> B["IbcPolicy._distribution()"]
    B --> C["Observation Normalization"]
    C --> D["Initial Action Sampling"]
    D --> E{MCMC Methods}
    E --> F["DFO Optimization"]
    E --> G["Langevin Dynamics"]
    F --> H["Action Refinement"]
    G --> H
    H --> I["Probability Computation"]
    I --> J["Action Denormalization"]
    J --> K["MappedCategorical Distribution"]
    K --> L["Final Action Selection"]
    
    M["actor_network"] --> F
    M --> G
    M --> I
    
    N["action_sampling_spec"] --> D
    O["num_action_samples"] --> D
    P["use_dfo"] --> F
    Q["use_langevin"] --> G
```

**Sources**: [ibc/agents/ibc_policy.py:240-329]()

## IbcPolicy Class Architecture

The `IbcPolicy` class serves as the primary interface for action generation, implementing the TF-Agents policy interface while providing sophisticated MCMC-based action sampling.

### Core Components

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `actor_network` | EBM that scores observation-action pairs | Network architecture varies |
| `action_sampling_spec` | Defines action space bounds for sampling | `minimum`, `maximum` values |
| `num_action_samples` | Number of candidate actions to evaluate | Default: 16384 (2^14) |
| `obs_norm_layer` | Normalizes observations before processing | Optional preprocessing |
| `act_denorm_layer` | Denormalizes actions before output | Optional postprocessing |

### MCMC Configuration

```mermaid
graph TB
    A["IbcPolicy Configuration"] --> B["DFO Settings"]
    A --> C["Langevin Settings"]
    A --> D["Optimization Settings"]
    
    B --> B1["use_dfo: bool"]
    
    C --> C1["use_langevin: bool"]
    C --> C2["inference_langevin_noise_scale: float"]
    
    D --> D1["optimize_again: bool"]
    D --> D2["again_stepsize_init: float"]
    D --> D3["again_stepsize_final: float"]
    
    E["Runtime Parameters"] --> E1["late_fusion: bool"]
    E --> E2["training: bool"]
    E --> E3["clip: bool"]
```

**Sources**: [ibc/agents/ibc_policy.py:136-233]()

## MCMC Action Sampling Methods

The policy supports two primary MCMC methods that can be used independently or in combination:

### Derivative-Free Optimization (DFO)

DFO is used when `use_dfo=True` and performs iterative optimization without requiring gradients:

```mermaid
sequenceDiagram
    participant P as "IbcPolicy"
    participant M as "mcmc.iterative_dfo()"
    participant N as "actor_network"
    
    P->>M: "Initial action_samples, observations"
    loop "DFO Iterations"
        M->>N: "Score observation-action pairs"
        N-->>M: "Energy scores"
        M->>M: "Update actions based on scores"
    end
    M-->>P: "Optimized actions, probabilities"
```

The DFO process calls `mcmc.iterative_dfo()` which iteratively refines action samples based on energy scores from the actor network.

### Langevin Dynamics

Langevin sampling is used when `use_langevin=True` and performs gradient-based MCMC:

```mermaid
sequenceDiagram
    participant P as "IbcPolicy"
    participant L as "mcmc.langevin_actions_given_obs()"
    participant N as "actor_network"
    
    P->>L: "Action samples, observations"
    loop "Langevin Steps"
        L->>N: "Compute gradients w.r.t. actions"
        N-->>L: "Action gradients"
        L->>L: "Update: action += stepsize * grad + noise"
    end
    Note over L: "Optional second optimization with less noise"
    L-->>P: "Refined action samples"
```

The system supports a two-stage Langevin process when `optimize_again=True`, where a second round of optimization runs with reduced noise for more precise inference.

**Sources**: [ibc/agents/ibc_policy.py:268-318]()

## MappedCategorical Distribution

The `MappedCategorical` class extends TensorFlow Probability's `Categorical` distribution to map discrete categories to continuous action values:

### Key Features

```mermaid
classDiagram
    class MappedCategorical {
        +mapped_values: Tensor
        +logits: Tensor
        +probs: Tensor
        +mode() Tensor
        +sample() Tensor
    }
    
    class tfp_Categorical {
        <<interface>>
        +mode()
        +sample()
    }
    
    MappedCategorical --|> tfp_Categorical
    
    note for MappedCategorical : "Maps category indices to actual action values"
```

### Distribution Creation Process

1. **Action Sampling**: Generate `num_action_samples` candidate actions
2. **MCMC Refinement**: Use DFO and/or Langevin to optimize actions
3. **Probability Computation**: Score all refined actions using the actor network
4. **Distribution Assembly**: Create `MappedCategorical` with probabilities and action values

The `mode()` method returns the highest-probability action, while `sample()` randomly selects actions according to their computed probabilities.

**Sources**: [ibc/agents/ibc_policy.py:68-130](), [ibc/agents/ibc_policy.py:325-328]()

## Configuration Parameters

### Core Sampling Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `num_action_samples` | int | 16384 | Number of actions to sample and optimize |
| `use_dfo` | bool | False | Enable derivative-free optimization |
| `use_langevin` | bool | True | Enable Langevin dynamics sampling |
| `inference_langevin_noise_scale` | float | 1.0 | Noise level for Langevin sampling |

### Advanced Optimization

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `optimize_again` | bool | False | Run second optimization round |
| `again_stepsize_init` | float | 0.1 | Initial stepsize for second optimization |
| `again_stepsize_final` | float | 1e-5 | Final stepsize for second optimization |
| `late_fusion` | bool | False | Defer observation tiling to actor network |

### Data Processing

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `obs_norm_layer` | Layer | None | Normalize observations before processing |
| `act_denorm_layer` | Layer | None | Denormalize actions after optimization |
| `clip` | bool | True | Clip actions to specification bounds |

**Sources**: [ibc/agents/ibc_policy.py:143-155](), [ibc/agents/ibc_policy.py:200-221]()

## Integration with Actor Networks

The policy interfaces with various actor network architectures through a common interface:

```mermaid
graph LR
    A["IbcPolicy"] --> B["actor_network.call()"]
    B --> C["MLPEBM"]
    B --> D["ConvMLPEBM"] 
    B --> E["Other EBM Networks"]
    
    F["Observations"] --> A
    G["Action Samples"] --> A
    A --> H["Energy Scores"]
    H --> I["MCMC Optimization"]
    I --> J["Refined Actions"]
```

The actor network must support being called with batched observations and actions, returning energy scores that guide the MCMC optimization process.

**Sources**: [ibc/agents/ibc_policy.py:192-196](), [ibc/agents/ibc_policy.py:271-281](), [ibc/agents/ibc_policy.py:284-294]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/train/get_learner.py](ibc/train/get_learner.py)
- [ibc/train_eval.py](ibc/train_eval.py)

</details>



## Purpose and Scope

This document covers the core training pipeline system implemented in `train_eval.py`, which orchestrates the end-to-end training process for IBC agents. The training pipeline handles data loading, normalization, agent initialization, training loops, and evaluation cycles. For information about the specific IBC agents being trained, see [IBC Agents](#2.1). For details about policy evaluation and data collection outside of training, see [Data Collection and Policy Evaluation](#5.2).

## Overview

The training pipeline is centered around the `train_eval` function [ibc/train_eval.py:78-114](), which serves as the main orchestrator for the entire training process. This function coordinates multiple subsystems to provide a complete training and evaluation workflow for behavioral cloning agents.

The pipeline follows a sequential flow from data preparation through iterative training and evaluation cycles:

```mermaid
graph TD
    A["train_eval()"] --> B["Environment Setup"]
    B --> C["Data Loading & Normalization"]
    C --> D["Agent & Network Creation"]
    D --> E["Learner Initialization"]
    E --> F["Training Loop"]
    F --> G["Evaluation Cycle"]
    G --> H["Metrics & Video Recording"]
    H --> F
    F --> I["Training Complete"]
```

**Training Pipeline Flow**

Sources: [ibc/train_eval.py:78-310]()

## Core Pipeline Components

The training pipeline integrates several key components, each implemented as configurable modules:

```mermaid
graph TB
    subgraph "Data Pipeline"
        DP1["create_train_and_eval_fns()"]
        DP2["normalizers_module.get_normalizers()"]
        DP3["norm_train_data_fn()"]
    end
    
    subgraph "Agent System"
        AS1["agent_module.get_agent()"]
        AS2["cloning_network_module.get_cloning_network()"]
        AS3["sampling_spec_module.get_sampling_spec()"]
    end
    
    subgraph "Training Infrastructure"
        TI1["learner_module.get_learner()"]
        TI2["bc_learner.run()"]
        TI3["train_utils.create_train_step()"]
    end
    
    subgraph "Evaluation System"
        ES1["eval_env_module.get_eval_env()"]
        ES2["eval_actor_module.get_eval_actor()"]
        ES3["evaluation_step()"]
    end
    
    DP1 --> DP2
    DP2 --> DP3
    DP3 --> AS1
    AS2 --> AS1
    AS3 --> AS1
    AS1 --> TI1
    TI3 --> TI1
    TI1 --> TI2
    ES1 --> ES2
    AS1 --> ES2
    ES2 --> ES3
```

**Core Training Pipeline Components**

Sources: [ibc/train_eval.py:148-227]()

### Data Loading and Normalization

The pipeline begins by establishing the data processing chain [ibc/train_eval.py:148-176](). The process involves:

1. **Initial Data Loading**: `data_module.get_data_fns()` creates unnormalized data functions
2. **Normalization Computation**: `normalizers_module.get_normalizers()` computes statistics from training data
3. **Normalized Data Creation**: Data functions are recreated with normalization applied
4. **Distribution Strategy**: Data is distributed across available replicas for multi-GPU training

| Component | Function | Purpose |
|-----------|----------|---------|
| `create_train_and_eval_fns_unnormalized` | Initial data loading | Load raw training data for normalization computation |
| `norm_info` | Normalization statistics | Min/max values and normalization layers |
| `norm_train_data_fn` | Normalization function | Applied to training data during loading |
| `dist_eval_data_iter` | Distributed evaluation data | Properly distributed evaluation data iterator |

Sources: [ibc/train_eval.py:148-176]()

### Agent and Network Initialization

Within the distributed strategy scope, the pipeline creates the core learning components [ibc/train_eval.py:179-217]():

```mermaid
graph LR
    A["obs_tensor_spec"] --> B["cloning_network_module.get_cloning_network()"]
    C["action_tensor_spec"] --> B
    D["norm_info"] --> B
    B --> E["agent_module.get_agent()"]
    F["action_sampling_spec"] --> E
    G["time_step_tensor_spec"] --> E
    H["learning_rate"] --> E
    I["train_step"] --> E
```

**Agent Initialization Dependencies**

The `action_sampling_spec` is particularly important as it defines the action space boundaries for EBM-based agents [ibc/train_eval.py:184-189]().

Sources: [ibc/train_eval.py:179-217]()

## Training Loop Execution

The main training loop [ibc/train_eval.py:259-309]() follows a structured pattern with configurable intervals:

```mermaid
graph TD
    A["while train_step < num_iterations"] --> B["training_step()"]
    B --> C{"train_step % eval_loss_interval == 0?"}
    C -->|Yes| D["validation_step()"]
    C -->|No| E{"train_step % eval_interval == 0?"}
    D --> E
    E -->|Yes| F["evaluation_step()"]
    E -->|No| A
    F --> G["video_module.make_video()"]
    G --> H["Aggregate Metrics"]
    H --> A
```

**Training Loop Structure**

### Training Step Implementation

The `training_step` function [ibc/train_eval.py:312-331]() handles the core learning updates:

- **Standard Training**: For most loss types, `bc_learner.run(iterations=fused_train_steps)` executes multiple training steps
- **CD-KL Special Case**: For contrastive divergence with KL regularization, weights are copied between networks before each step [ibc/train_eval.py:318-322]()
- **Loss Logging**: Reduced loss information is logged to TensorBoard with proper scaling

### Validation Step

The `validation_step` function [ibc/train_eval.py:333-342]() evaluates the agent on held-out data:
- Uses the distributed evaluation data iterator
- Calls `agent.get_eval_loss()` on evaluation data
- Logs evaluation losses to TensorBoard under the "Eval_Losses/" scope

Sources: [ibc/train_eval.py:259-342]()

## Evaluation Process

The evaluation system supports multiple environments simultaneously and provides comprehensive metrics collection:

```mermaid
graph TB
    subgraph "Multi-Environment Evaluation"
        A["eval_envs[0..n]"] --> B["evaluation_step()"]
        C["env_names[0..n]"] --> B
    end
    
    subgraph "Per-Environment Evaluation"
        B --> D["for eval_seed in range(eval_episodes)"]
        D --> E["eval_env.seed(eval_seed)"]
        E --> F["eval_actor.reset()"]
        F --> G["eval_actor.run()"]
        G --> H["eval_actor.log_metrics()"]
    end
    
    subgraph "Aggregation and Logging"
        H --> I["metric_results aggregation"]
        I --> J["TensorBoard logging"]
        J --> K["video_module.make_video()"]
    end
```

**Evaluation Process Flow**

### Evaluation Actor System

The evaluation system uses `eval_actor_module.get_eval_actor()` [ibc/train_eval.py:233-245]() to create evaluation actors for each environment. Each actor:
- Executes policy rollouts in the environment
- Collects success metrics and other performance indicators
- Writes environment-specific summaries with suffix-based naming

### Video Recording

When `FLAGS.video` is enabled, the pipeline records demonstration videos [ibc/train_eval.py:283-293]():
- Special seeding for particle environments to show diverse goals
- Video generation through `video_module.make_video()`
- Videos are saved with training step timestamps

Sources: [ibc/train_eval.py:269-309]()

## Learner Configuration

The `get_learner` function [ibc/train/get_learner.py:24-76]() creates the TF-Agents learner with IBC-specific configurations:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `checkpoint_interval` | Model checkpoint frequency | 5000 steps |
| `summary_interval` | TensorBoard summary frequency | `fused_train_steps` |
| `save_model_trigger` | Policy saved model trigger | Every 1000 steps |

### EBM-Specific Learner Features

For EBM-based agents (`loss_type == 'ebm'`), the learner includes special handling [ibc/train/get_learner.py:40-46]():
- Generates concrete functions for the cloning network
- Registers these functions for proper serialization
- Handles cases where tensor specs don't match due to float-casting

### Learning Triggers

The learner uses multiple triggers for different aspects of training monitoring [ibc/train/get_learner.py:57-60]():
- `PolicySavedModelTrigger`: Saves policy models at regular intervals
- `StepPerSecondLogTrigger`: Logs training throughput metrics

Sources: [ibc/train/get_learner.py:24-76]()

## Configuration and Command-Line Interface

The training pipeline supports extensive configuration through command-line flags and Gin configuration files:

### Key Training Parameters

| Flag | Purpose | Type |
|------|---------|------|
| `--task` | Specifies the training task from IBC_TASKS or D4RL_TASKS | Multi-enum |
| `--gin_file` | Paths to Gin configuration files | Multi-string |
| `--gin_bindings` | Override Gin parameters from command line | Multi-string |
| `--video` | Enable video recording during evaluation | Boolean |
| `--skip_eval` | Skip evaluation and run from policy_eval binary instead | Boolean |
| `--multi_gpu` | Enable multi-GPU distributed training | Boolean |

### Gin Configurable Parameters

The `train_eval` function accepts numerous Gin-configurable parameters [ibc/train_eval.py:78-114](), including:
- Training hyperparameters: `batch_size`, `num_iterations`, `learning_rate`
- Data parameters: `replay_capacity`, `sequence_length`, `dataset_eval_fraction`
- Evaluation settings: `eval_interval`, `eval_episodes`, `goal_tolerance`
- Infrastructure settings: `num_envs`, `shared_memory_eval`, `image_obs`

Sources: [ibc/train_eval.py:48-73](), [ibc/train_eval.py:78-114]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/block_pushing/block_pushing.py](environments/block_pushing/block_pushing.py)
- [environments/particle/particle.py](environments/particle/particle.py)
- [environments/particle/particle_viz.py](environments/particle/particle_viz.py)
- [ibc/utils/make_video.py](ibc/utils/make_video.py)

</details>



This document covers the simulation environments supported by the IBC system. These environments provide standardized interfaces for training and evaluating Implicit Behavioral Cloning agents across different task domains.

For information about oracle policies that provide expert demonstrations in these environments, see [Oracle Policies](#3.3). For details about the training pipeline that uses these environments, see [Training Pipeline](#2.3).

## Environment Architecture Overview

The IBC system supports multiple environment types through a common Gym-compatible interface. Each environment provides both state-based and optionally image-based observations, with standardized action spaces and reward functions.

```mermaid
graph TB
    subgraph "Environment Types"
        PE["ParticleEnv<br/>N-dimensional navigation"]
        BP["BlockPush<br/>Manipulation tasks"]  
        BPN["BlockPushNormalized<br/>Normalized observations"]
    end
    
    subgraph "Gym Integration"
        GR["gym.register()"]
        GE["gym.Env interface"]
        AS["action_space"]
        OS["observation_space"]
    end
    
    subgraph "Task Variants"
        PV["REACH, PUSH, INSERT"]
        TV["Multi-goal navigation"]
        IV["State vs Image obs"]
    end
    
    subgraph "Support Systems"
        VIZ["Visualization<br/>particle_viz"]
        VID["Video Recording<br/>mp4_video_wrapper"]
        MET["Metrics Collection"]
    end
    
    PE --> GE
    BP --> GE
    BPN --> GE
    
    GE --> AS
    GE --> OS
    GE --> GR
    
    BP --> PV
    PE --> TV
    BP --> IV
    
    PE --> VIZ
    VID --> GE
    MET --> GE
```

Sources: [environments/particle/particle.py:33-268](), [environments/block_pushing/block_pushing.py:159-1015]()

## Particle Environment

The `ParticleEnv` class implements an N-dimensional navigation task where an agent must visit two goals in sequence. This environment is particularly useful for testing multimodal behavior and memory requirements.

### Core Architecture

```mermaid
graph TB
    subgraph "ParticleEnv Class"
        PE["ParticleEnv"]
        RS["reset()"]
        ST["step(action)"]
        RD["render()"]
        GM["get_metrics()"]
    end
    
    subgraph "Configuration"
        ND["n_dim: dimensions"]
        NS["n_steps: episode length"]
        HV["hide_velocity: bool"]
        GD["goal_distance: threshold"]
    end
    
    subgraph "State Components"
        PA["pos_agent: agent position"]
        VA["vel_agent: agent velocity"] 
        PG1["pos_first_goal"]
        PG2["pos_second_goal"]
    end
    
    subgraph "Dynamics"
        PD["PD Controller"]
        KP["k_p: position gain"]
        KV["k_v: velocity gain"]
        DT["dt: timestep"]
    end
    
    PE --> RS
    PE --> ST
    PE --> RD
    PE --> GM
    
    ND --> PE
    NS --> PE
    HV --> PE
    GD --> PE
    
    ST --> PA
    ST --> VA
    ST --> PG1
    ST --> PG2
    
    ST --> PD
    PD --> KP
    PD --> KV
    PD --> DT
```

Sources: [environments/particle/particle.py:34-125]()

### Key Features

The particle environment supports several configurable features:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_steps` | int | 50 | Maximum episode length |
| `n_dim` | int | 2 | Number of spatial dimensions |
| `hide_velocity` | bool | False | Hide velocity from observations |
| `dt` | float | 0.005 | Internal simulation timestep |
| `repeat_actions` | int | 10 | Action repeat factor |
| `k_p` | float | 10.0 | PD controller position gain |
| `k_v` | float | 5.0 | PD controller velocity gain |
| `goal_distance` | float | 0.05 | Success threshold distance |

The observation space dynamically adjusts based on `n_dim` and `hide_velocity` settings. Actions are position setpoints in the N-dimensional space, processed through a PD controller for realistic dynamics.

Sources: [environments/particle/particle.py:78-125]()

### Reward and Success Logic

The environment implements a sparse reward structure where success requires visiting both goals and remaining at the second goal:

```python
# Simplified reward logic from _get_reward method
reward_first = min_dist_to_first_goal < threshold
reward_second = min_dist_to_second_goal < threshold  
success = reward_first and reward_second and still_at_second_goal
```

Sources: [environments/particle/particle.py:192-220]()

## Block Pushing Environment

The block pushing environment implements robotic manipulation tasks using PyBullet simulation with an XArm robot. It supports multiple task variants and both state-based and image-based observations.

### Task Variants

```mermaid
graph TB
    subgraph "BlockTaskVariant Enum"
        REACH["REACH<br/>Move effector to block"]
        PUSH["PUSH<br/>Push block to target"]
        INSERT["INSERT<br/>Insert block into slot"]
        RN["REACH_NORMALIZED"]
        PN["PUSH_NORMALIZED"]
    end
    
    subgraph "Environment Classes"
        BP["BlockPush<br/>Raw observations"]
        BPN["BlockPushNormalized<br/>[-1,1] normalized"]
    end
    
    subgraph "Observation Modes"
        STATE["State observations<br/>poses, translations"]
        RGB["RGB observations<br/>camera images"]
        BOTH["Combined state+RGB"]
    end
    
    REACH --> BP
    PUSH --> BP
    INSERT --> BP
    RN --> BPN
    PN --> BPN
    
    BP --> STATE
    BP --> RGB
    BP --> BOTH
    BPN --> STATE
```

Sources: [environments/block_pushing/block_pushing.py:140-147](), [environments/block_pushing/block_pushing.py:733-928]()

### State Representation

The `BlockPush` environment provides rich state information through structured observations:

| Observation Key | Shape | Description |
|-----------------|-------|-------------|
| `block_translation` | (2,) | Block XY position |
| `block_orientation` | (1,) | Block yaw angle |
| `effector_translation` | (2,) | End-effector XY position |
| `effector_target_translation` | (2,) | Commanded effector position |
| `target_translation` | (2,) | Goal target XY position |
| `target_orientation` | (1,) | Goal target yaw angle |
| `rgb` | (H,W,3) | Camera image (optional) |

The `BlockPushNormalized` variant transforms these observations into normalized space using pre-computed statistics from oracle data.

Sources: [environments/block_pushing/block_pushing.py:456-465](), [environments/block_pushing/block_pushing.py:830-867]()

### Physics and Control

The environment uses PyBullet for physics simulation with the following key components:

```mermaid
graph TB
    subgraph "Physics Engine"
        PB["PyBullet Client"]
        WS["Workspace URDF"]
        XR["XArm Robot"]
        BL["Block Objects"]
        TG["Target Objects"]
    end
    
    subgraph "Control System"
        AC["Action: [dx, dy]"]
        TE["Target Effector Pose"]
        IK["Inverse Kinematics"]
        JP["Joint Positions"]
    end
    
    subgraph "Simulation Loop"
        CF["Control Frequency: 10Hz"]
        SF["Sim Frequency: 240Hz"]
        SS["Sim Steps Per Control"]
    end
    
    AC --> TE
    TE --> IK
    IK --> JP
    JP --> XR
    
    XR --> PB
    WS --> PB
    BL --> PB
    TG --> PB
    
    CF --> SS
    SF --> SS
    SS --> PB
```

Sources: [environments/block_pushing/block_pushing.py:467-515](), [environments/block_pushing/block_pushing.py:307-350]()

## Environment Registration

All environments register with OpenAI Gym using a systematic naming convention and entry point system:

```mermaid
graph LR
    subgraph "Registration System"
        BEF["build_env_name()"]
        REG["gym.register()"]
        ESP["env_specs registry"]
    end
    
    subgraph "Naming Convention"
        TASK["Task: Reach/Push/Insert"]
        OBS["Obs: Rgb suffix"]
        NORM["Norm: Normalized suffix"]
        SHARE["Share: Shared prefix"]
    end
    
    subgraph "Registered Names"
        BP0["BlockPush-v0"]
        BPN0["BlockPushNormalized-v0"]
        BPR0["BlockPushRgb-v0"]
        PE0["Particle-v0"]
    end
    
    BEF --> REG
    REG --> ESP
    
    TASK --> BEF
    OBS --> BEF
    NORM --> BEF
    SHARE --> BEF
    
    BEF --> BP0
    BEF --> BPN0
    BEF --> BPR0
    REG --> PE0
```

The `build_env_name` function constructs environment names programmatically based on configuration parameters, enabling flexible environment creation.

Sources: [environments/block_pushing/block_pushing.py:120-137](), [environments/block_pushing/block_pushing.py:947-1015](), [environments/particle/particle.py:265-268]()

## Visualization and Recording

The environment system includes comprehensive visualization and video recording capabilities for policy evaluation and debugging.

### Particle Visualization

The `particle_viz` module provides specialized plotting functions for the particle environment:

```mermaid
graph TB
    subgraph "Visualization Functions"
        V2D["visualize_2d()<br/>Top-down trajectory"]
        VND["visualize_nd()<br/>Time-series plots"]
        MVT["make_vector_traj()<br/>Data conversion"]
    end
    
    subgraph "Plot Elements"
        AG["Agent trajectory"]
        G1["First goal (green)"]
        G2["Second goal (blue)"]
        AC["Action setpoints (red X)"]
    end
    
    subgraph "Output Formats"
        PLT["matplotlib.pyplot"]
        PNG["PNG files"]
        RGB["RGB arrays"]
    end
    
    V2D --> AG
    V2D --> G1
    V2D --> G2
    V2D --> AC
    
    VND --> AG
    VND --> G1
    VND --> G2
    VND --> AC
    
    MVT --> V2D
    MVT --> VND
    
    V2D --> PLT
    VND --> PLT
    PLT --> PNG
    PLT --> RGB
```

Sources: [environments/particle/particle_viz.py:35-150]()

### Video Recording Integration

The `make_video` utility provides standardized video recording across all environments:

```python
# Video recording workflow
policy = strategy_policy.StrategyPyTFEagerPolicy(agent.policy, strategy)
video_env = mp4_video_wrapper.Mp4VideoWrapper(env, control_frequency)
driver = py_driver.PyDriver(video_env, policy, max_episodes=1)
driver.run(time_step, initial_policy_state)
```

This system automatically handles frame capture, encoding, and file output for policy evaluation videos.

Sources: [ibc/utils/make_video.py:28-46]()

---

# Page: Block Pushing Environments

# Block Pushing Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/block_pushing/block_pushing.py](environments/block_pushing/block_pushing.py)
- [ibc/utils/make_video.py](ibc/utils/make_video.py)

</details>



This document covers the block pushing manipulation environments used for training and evaluating IBC policies. These environments simulate a robotic arm (XArm) manipulating blocks in a constrained workspace using PyBullet physics simulation.

For oracle policies that provide expert demonstrations in these environments, see [Oracle Policies](#3.3). For data collection and evaluation procedures, see [Training and Evaluation](#5).

## Environment Architecture

The block pushing system is built on PyBullet physics simulation with an XArm robotic manipulator. The core architecture consists of simulation components, robot control, and observation generation.

```mermaid
graph TD
    subgraph "Environment Core"
        A[BlockPush] --> B["PyBullet Client"]
        A --> C["XArmSimRobot"]
        A --> D["Workspace Assets"]
    end
    
    subgraph "Simulation Objects"
        E["Block URDF"] --> B
        F["Target/Zone URDF"] --> B
        G["Workspace URDF"] --> B
        H["Plane URDF"] --> B
    end
    
    subgraph "Control System"
        C --> I["End Effector Control"]
        I --> J["Target Pose"]
        J --> K["IK Solver"]
    end
    
    subgraph "Observation Pipeline"
        A --> L["State Computation"]
        L --> M["Position/Orientation"]
        A --> N["Camera Rendering"]
        N --> O["RGB Images"]
    end
    
    subgraph "Environment Variants"
        P[BlockPushNormalized] --> A
        Q["Gym Registration"] --> A
        Q --> P
    end
```

Sources: [environments/block_pushing/block_pushing.py:159-256]()

## Task Variants

The block pushing environments support three distinct manipulation tasks, each with different objectives and complexity levels.

```mermaid
graph TD
    subgraph "Task Types"
        A[BlockTaskVariant] --> B["REACH"]
        A --> C["PUSH"] 
        A --> D["INSERT"]
    end
    
    subgraph "REACH Task"
        B --> E["Move effector near block"]
        E --> F["Target: 5cm from block"]
        F --> G["Episodes: 50 steps max"]
    end
    
    subgraph "PUSH Task" 
        C --> H["Push block to target zone"]
        H --> I["Target: Zone position"]
        I --> J["Episodes: 100 steps max"]
    end
    
    subgraph "INSERT Task"
        D --> K["Insert block into slot"]
        K --> L["Target: Insert object"]
        L --> M["Episodes: 50 steps max"]
    end
    
    subgraph "Success Criteria"
        N["Goal Distance Tolerance"] --> E
        N --> H  
        N --> K
        N --> O["Default: 0.01m"]
    end
```

Sources: [environments/block_pushing/block_pushing.py:141-147](), [environments/block_pushing/block_pushing.py:298-302](), [environments/block_pushing/block_pushing.py:947-994]()

### Task Specifications

| Task | Objective | Max Steps | Success Metric |
|------|-----------|-----------|----------------|
| `REACH` | Position end effector 5cm from block | 50 | Distance to reach target < tolerance |
| `PUSH` | Push block to target zone | 100 | Block distance to target < tolerance |
| `INSERT` | Insert block into target slot | 50 | Block position within insert object |

Sources: [environments/block_pushing/block_pushing.py:434-442](), [environments/block_pushing/block_pushing.py:947-994]()

## Observation Modes

The environments support both state-based and image-based observations, with normalized and unnormalized variants for each.

### State Observations

The base `BlockPush` environment provides structured state observations:

```mermaid
graph LR
    subgraph "State Components"
        A["block_translation"] --> B["2D position"]
        C["block_orientation"] --> D["yaw angle"]
        E["effector_translation"] --> F["2D position"]
        G["effector_target_translation"] --> H["2D target"]
        I["target_translation"] --> J["2D position"]
        K["target_orientation"] --> L["yaw angle"]
    end
    
    subgraph "Optional Components"
        M["rgb"] --> N["Camera image"]
        N --> O["320x240x3 or 320x180x3"]
    end
    
    subgraph "Workspace Bounds"
        P["WORKSPACE_BOUNDS"] --> Q["X: [0.15, 0.7]"]
        P --> R["Y: [-0.5, 0.5]"]
    end
```

Sources: [environments/block_pushing/block_pushing.py:456-465](), [environments/block_pushing/block_pushing.py:620-652]()

### Normalized Observations

The `BlockPushNormalized` environment transforms observations to normalized space:

```mermaid
graph TD
    subgraph "Normalization Process"
        A["Raw State"] --> B["Statistical Bounds"]
        B --> C["Mean ± 3*Std Range"]
        C --> D["Map to [-1, 1]"]
    end
    
    subgraph "Normalized State"
        D --> E["effector_target_translation"]
        D --> F["effector_target_to_block_translation"]
        D --> G["block_orientation_cos_sin"]
        D --> H["effector_target_to_target_translation"]
        D --> I["target_orientation_cos_sin"]
    end
    
    subgraph "Key Changes"
        J["Relative Coordinates"] --> F
        J --> H
        K["Cos/Sin Encoding"] --> G
        K --> I
        L["Bounded Actions"] --> M["[-1, 1] range"]
    end
```

Sources: [environments/block_pushing/block_pushing.py:831-866](), [environments/block_pushing/block_pushing.py:55-66]()

## Environment Classes

### BlockPush

The base environment class implementing the core block pushing simulation.

**Key Methods:**
- `__init__()`: Initializes PyBullet scene, robot, and objects
- `reset()`: Randomizes block and target poses within workspace
- `step(action)`: Executes 2D end effector displacement action
- `_compute_state()`: Generates observation dictionary
- `render()`: Produces RGB images from camera

**Configuration Parameters:**
- `control_frequency`: Robot control rate (default: 10 Hz)
- `task`: Task variant from `BlockTaskVariant` enum
- `image_size`: Optional tuple for RGB observations
- `shared_memory`: PyBullet connection mode for debugging
- `goal_dist_tolerance`: Success threshold distance (default: 0.01m)

Sources: [environments/block_pushing/block_pushing.py:159-255](), [environments/block_pushing/block_pushing.py:516-537]()

### BlockPushNormalized

Wrapper environment providing normalized observations and actions.

**Key Features:**
- Actions normalized to `[-1, 1]` range
- Observations use relative coordinates and cos/sin encoding
- Statistical normalization based on oracle data distributions
- Reward scaling by factor of 100

**Normalization Methods:**
- `calc_normalized_state()`: Converts raw state to normalized format
- `calc_unnormalized_action()`: Converts normalized actions to raw format
- `_normalize()/_unnormalize()`: Core transformation utilities

Sources: [environments/block_pushing/block_pushing.py:733-774](), [environments/block_pushing/block_pushing.py:806-828]()

## Configuration and Registration

The environments are registered with OpenAI Gym using a systematic naming convention and configuration system.

### Environment Names

```mermaid
graph TD
    subgraph "Name Construction"
        A["build_env_name()"] --> B["Base: Block + TaskVariant"]
        B --> C["Add Rgb suffix"]
        B --> D["Add Normalized suffix"] 
        B --> E["Add Shared prefix"]
        C --> F["Final: Block{Task}{Rgb}{Normalized}-v0"]
        D --> F
        E --> F
    end
    
    subgraph "Examples"
        G["BlockPush-v0"]
        H["BlockPushRgbNormalized-v0"]
        I["SharedBlockReach-v0"]
        J["BlockInsert-v0"]
    end
```

Sources: [environments/block_pushing/block_pushing.py:120-137](), [environments/block_pushing/block_pushing.py:947-1014]()

### Asset Configuration

The environments use different asset configurations for visual realism:

| Mode | Workspace Bounds | Camera Pose | Image Size |
|------|------------------|-------------|------------|
| `default` | `[0.15-0.7, -0.5-0.5]` | `(1.0, 0, 0.75)` | `320x240` |
| `real` | `[0.15-0.6, -0.3-0.3]` | `(0.75, 0, 0.5)` | `320x180` |

Sources: [environments/block_pushing/block_pushing.py:49-116](), [environments/block_pushing/block_pushing.py:207-221]()

## Video Recording Integration

The block pushing environments integrate with the video recording system for policy visualization.

```mermaid
graph LR
    subgraph "Video Pipeline"
        A["make_video()"] --> B["Mp4VideoWrapper"]
        B --> C["BlockPush Environment"]
        C --> D["Policy Rollout"]
        D --> E["Frame Capture"]
        E --> F["MP4 Output"]
    end
    
    subgraph "Frame Rate Control"
        G["control_frequency"] --> H["Environment Step Rate"]
        I["frame_interval"] --> J["Video Frame Rate"]
    end
```

Sources: [ibc/utils/make_video.py:28-46]()

The video system automatically detects the environment's `control_frequency` attribute to set appropriate frame rates, with a fallback to 30 Hz for environments without this attribute.

---

# Page: Particle Environment

# Particle Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/particle/particle.py](environments/particle/particle.py)
- [environments/particle/particle_viz.py](environments/particle/particle_viz.py)

</details>



This document covers the N-dimensional particle navigation environment implementation in the IBC codebase. The particle environment provides a configurable gym-compatible simulation for testing multi-goal navigation policies with controllable dimensionality and dynamics.

For information about oracle policies that generate expert demonstrations in this environment, see [Oracle Policies](#3.3). For broader environment system overview, see [Environments](#3).

## Environment Architecture

The particle environment is implemented as a gym-compatible environment with configurable dimensionality and dynamics. The core system follows a standard reinforcement learning environment pattern with additional features for multi-goal navigation tasks.

```mermaid
graph TB
    subgraph "ParticleEnv Class"
        A[ParticleEnv] --> B["__init__()"]
        A --> C["reset()"]
        A --> D["step(action)"]
        A --> E["render()"]
        A --> F["get_metrics()"]
    end
    
    subgraph "Configuration"
        G["@gin.configurable"] --> A
        H["n_dim"] --> B
        I["n_steps"] --> B
        J["hide_velocity"] --> B
        K["dt, repeat_actions"] --> B
        L["k_p, k_v"] --> B
    end
    
    subgraph "Spaces"
        M["action_space"] --> N["Box(0,1,n_dim)"]
        O["observation_space"] --> P["Dict with pos_agent, vel_agent, pos_first_goal, pos_second_goal"]
    end
    
    subgraph "Internal State"
        Q["obs_log"] --> R["List of observations"]
        S["act_log"] --> T["List of actions"]
        U["steps"] --> V["Current timestep"]
    end
    
    B --> M
    B --> O
    C --> Q
    C --> S
    D --> U
```

**Sources:** [environments/particle/particle.py:34-124]()

## Observation and Action Spaces

The particle environment uses a structured observation space that scales with dimensionality. The observation space is designed to provide complete state information for the multi-goal navigation task.

```mermaid
graph LR
    subgraph "Observation Space (4N dimensions)"
        A["pos_agent"] --> B["Agent position (N-dim)"]
        C["vel_agent"] --> D["Agent velocity (N-dim)"]
        E["pos_first_goal"] --> F["First goal position (N-dim)"]
        G["pos_second_goal"] --> H["Second goal position (N-dim)"]
    end
    
    subgraph "Action Space (N dimensions)"
        I["action"] --> J["Position setpoint (N-dim)"]
    end
    
    subgraph "Configuration Options"
        K["hide_velocity=True"] --> L["Remove vel_agent from observation"]
        M["n_dim=2"] --> N["Default 2D navigation"]
        O["n_dim > 2"] --> P["Higher dimensional spaces"]
    end
    
    K --> C
    M --> A
    M --> C
    M --> E
    M --> G
    M --> I
```

**Sources:** [environments/particle/particle.py:121-142]()

## Task Dynamics and Physics

The environment implements a PD-controlled particle with configurable physics parameters. The internal dynamics use a control loop that runs at a higher frequency than the action frequency.

```mermaid
graph TB
    subgraph "Control Loop"
        A["step(action)"] --> B["_internal_step(action, new_action=True)"]
        B --> C["PD Controller: u = k_p*(desired - pos) - k_v*vel"]
        C --> D["Physics Integration: pos += vel*dt, vel += u*dt"]
        D --> E["Repeat for repeat_actions-1 times"]
        E --> F["Return new_state, reward, done, info"]
    end
    
    subgraph "Parameters"
        G["dt = 0.005"] --> H["200 Hz simulation"]
        I["repeat_actions = 10"] --> J["20 Hz control"]
        K["k_p = 10.0"] --> L["Position gain"]
        M["k_v = 5.0"] --> N["Velocity gain"]
    end
    
    subgraph "Success Criteria"
        O["min_dist_to_first_goal"] --> P["< goal_distance"]
        Q["min_dist_to_second_goal"] --> R["< goal_distance"]
        S["current_distance_to_second"] --> T["< goal_distance"]
        P --> U["Success = hit_first AND hit_second AND still_at_second"]
        R --> U
        T --> U
    end
    
    G --> C
    I --> E
    K --> C
    M --> C
```

**Sources:** [environments/particle/particle.py:171-229]()

## Configuration System

The particle environment is extensively configurable through gin parameters, allowing researchers to modify task complexity and dynamics without code changes.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_steps` | 50 | Maximum episode length |
| `n_dim` | 2 | Environment dimensionality |
| `hide_velocity` | False | Remove velocity from observations |
| `dt` | 0.005 | Internal simulation timestep (200 Hz) |
| `repeat_actions` | 10 | Action repetition (creates 20 Hz control) |
| `k_p` | 10.0 | PD controller position gain |
| `k_v` | 5.0 | PD controller velocity gain |
| `goal_distance` | 0.05 | Success threshold distance |

**Sources:** [environments/particle/particle.py:78-103]()

## Visualization System

The particle environment includes comprehensive visualization capabilities that adapt to the environment dimensionality. The visualization system is implemented in a separate module for modularity.

```mermaid
graph TB
    subgraph "ParticleEnv Rendering"
        A["render(mode='rgb_array')"] --> B{"n_dim == 2?"}
        B -->|Yes| C["particle_viz.visualize_2d()"]
        B -->|No| D["particle_viz.visualize_nd()"]
        C --> E["Top-down 2D view"]
        D --> F["Time-series plots"]
        E --> G["matplotlib figure to rgb array"]
        F --> G
    end
    
    subgraph "Visualization Functions"
        H["visualize_2d(obs_log, act_log)"] --> I["Circle markers for goals"]
        H --> J["Agent trajectory line"]
        H --> K["Action setpoints as X markers"]
        
        L["visualize_nd(obs_log, act_log)"] --> M["Subplot per dimension"]
        L --> N["Position vs time plots"]
        L --> O["Goal positions as horizontal lines"]
    end
    
    subgraph "Image Saving"
        P["save_image(traj)"] --> Q["Save both 2D and N-D views"]
        Q --> R["Filename with reset_counter"]
    end
    
    A --> H
    A --> L
```

**Sources:** [environments/particle/particle.py:231-261](), [environments/particle/particle_viz.py:35-150]()

## Evaluation Metrics

The particle environment provides specialized metrics for evaluating multi-goal navigation performance. These metrics track both intermediate progress and final success.

```mermaid
graph TB
    subgraph "Metric Classes"
        A["get_metrics(num_episodes)"] --> B["AverageFirstGoalDistance"]
        A --> C["AverageSecondGoalDistance"] 
        A --> D["AverageFinalSecondGoalDistance"]
        A --> E["AverageSuccessMetric"]
    end
    
    subgraph "Distance Tracking"
        F["min_dist_to_first_goal"] --> G["Updated each step"]
        H["min_dist_to_second_goal"] --> G
        I["current_distance_to_second"] --> J["At episode end"]
    end
    
    subgraph "Success Logic"
        K["succeeded property"] --> L["hit_first AND hit_second AND still_at_second"]
        M["_get_reward()"] --> N["1.0 if succeeded and done, else 0.0"]
    end
    
    B --> F
    C --> H
    D --> I
    E --> K
```

**Sources:** [environments/particle/particle.py:64-76](), [environments/particle/particle.py:212-220]()

## Gym Registration

The environment is registered with OpenAI Gym for compatibility with standard RL libraries and frameworks.

```mermaid
graph LR
    A["registration.register()"] --> B["id='Particle-v0'"]
    A --> C["entry_point=ParticleEnv"]
    D["Conditional Registration"] --> E["Check if 'Particle-v0' exists"]
    E --> F["Delete if exists to allow reloading"]
    F --> A
```

**Sources:** [environments/particle/particle.py:263-268]()

---

# Page: Oracle Policies

# Oracle Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/block_pushing/oracles/oriented_push_oracle.py](environments/block_pushing/oracles/oriented_push_oracle.py)
- [environments/block_pushing/oracles/reach_oracle.py](environments/block_pushing/oracles/reach_oracle.py)
- [environments/particle/particle_oracles.py](environments/particle/particle_oracles.py)
- [environments/utils/pose3d.py](environments/utils/pose3d.py)

</details>



Oracle policies provide expert demonstrations for training Implicit Behavioral Cloning (IBC) models. These policies implement task-specific control strategies that generate high-quality demonstration data across different environments including block pushing manipulation and particle navigation tasks. For information about how oracle policies integrate with the data collection pipeline, see [Data Collection and Policy Evaluation](#5.2).

## Overview

Oracle policies in the IBC codebase are expert controllers that demonstrate optimal or near-optimal behavior for specific tasks. They serve as the ground truth for behavioral cloning, generating demonstration datasets that IBC agents learn to imitate. All oracle policies inherit from TF-Agents' `py_policy.PyPolicy` base class and implement environment-specific control strategies.

```mermaid
graph TD
    subgraph "Oracle Policy Architecture"
        A["py_policy.PyPolicy<br/>(TF-Agents Base)"]
        B["OrientedPushOracle<br/>State Machine Control"]
        C["ReachOracle<br/>Direct Navigation"]
        D["ParticleOracle<br/>Multi-Goal Navigation"]
        E["OrientedPushNormalizedOracle<br/>Wrapper for Normalized Envs"]
    end
    
    subgraph "Support Utilities"
        F["Pose3d<br/>6DOF Pose Container"]
        G["PushingInfo<br/>State Information"]
    end
    
    subgraph "Target Environments"
        H["BlockPush Environment<br/>Manipulation Tasks"]
        I["BlockPushNormalized<br/>Normalized Observations"]
        J["Particle Environment<br/>Navigation Tasks"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    E --> B
    
    B --> H
    C --> H
    E --> I
    D --> J
```

**Sources:** [environments/block_pushing/oracles/oriented_push_oracle.py:29-34](), [environments/block_pushing/oracles/reach_oracle.py:27-31](), [environments/particle/particle_oracles.py:28-32]()

## OrientedPushOracle

The `OrientedPushOracle` implements a sophisticated state machine-based controller for block pushing tasks. It operates in distinct phases to first orient the block correctly, then push it towards the target location.

### State Machine Phases

The oracle operates through five distinct phases, each implementing specific control behaviors:

```mermaid
stateDiagram-v2
    [*] --> move_to_pre_block
    move_to_pre_block --> move_to_block : "Distance < 0.001"
    move_to_block --> push_block : "Distance < 0.001 AND oriented"
    move_to_block --> orient_block_left : "theta_error > threshold"
    move_to_block --> orient_block_right : "theta_error < -threshold"
    orient_block_left --> move_to_pre_block : "theta_error < flat_threshold"
    orient_block_right --> move_to_pre_block : "theta_error > -flat_threshold"
    push_block --> move_to_pre_block : "Reorientation needed"
```

| Phase | Purpose | Velocity Limit |
|-------|---------|----------------|
| `move_to_pre_block` | Navigate to pre-positioning location 5cm from block | 0.3 m/s |
| `move_to_block` | Move closer to block (3cm away) while checking orientation | 0.35 m/s |
| `push_block` | Push block while maintaining contact | 0.35 m/s |
| `orient_block_left` | Rotate block counterclockwise using circular motion | 0.15 m/s |
| `orient_block_right` | Rotate block clockwise using circular motion | 0.15 m/s |

**Sources:** [environments/block_pushing/oracles/oriented_push_oracle.py:37-41](), [environments/block_pushing/oracles/oriented_push_oracle.py:95-212]()

### Control Implementation

The oracle uses geometric calculations to determine end effector movements:

```mermaid
graph TD
    subgraph "Input Processing"
        A["time_step.observation"]
        B["block_translation"]
        C["target_translation"] 
        D["effector_target_translation"]
        E["block_orientation"]
    end
    
    subgraph "Geometric Calculations"
        F["_get_action_info()<br/>Calculate positions and angles"]
        G["xy_dir_block_to_target<br/>Direction vector"]
        H["theta_error<br/>Orientation error with 4-way symmetry"]
        I["xy_pre_block<br/>Pre-positioning location"]
    end
    
    subgraph "Phase Logic"
        J["Phase State Machine"]
        K["_get_move_to_preblock()"]
        L["_get_move_to_block()"]
        M["_get_push_block()"]
        N["_get_orient_block_left/right()"]
    end
    
    subgraph "Output"
        O["xy_delta<br/>End effector movement"]
        P["Velocity limiting"]
        Q["Action noise (optional)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    F --> H
    F --> I
    
    J --> K
    J --> L
    J --> M
    J --> N
    
    K --> O
    L --> O
    M --> O
    N --> O
    
    O --> P
    P --> Q
```

**Sources:** [environments/block_pushing/oracles/oriented_push_oracle.py:55-94](), [environments/block_pushing/oracles/oriented_push_oracle.py:159-212]()

Key geometric parameters:
- Block has 4-way rotational symmetry, constraining orientation error to ±π/4
- Theta thresholds: `theta_threshold_to_orient = 0.2`, `theta_threshold_flat_enough = 0.03`
- Positioning distances: pre-block (5cm), next-to-block (3cm), touching-block (1cm)
- Orientation circle diameter: 2.5cm for circular reorientation motions

### Normalized Environment Support

The `OrientedPushNormalizedOracle` provides a wrapper for environments with normalized observations and actions:

```mermaid
graph LR
    A["Normalized TimeStep"] --> B["calc_unnormalized_state()"]
    B --> C["OrientedPushOracle._action()"]
    C --> D["Raw Action"]
    D --> E["calc_normalized_action()"]
    E --> F["Normalized Action"]
```

**Sources:** [environments/block_pushing/oracles/oriented_push_oracle.py:224-243]()

## ReachOracle

The `ReachOracle` implements a simple point-to-point navigation controller for reaching tasks. It moves the end effector directly towards a target position without complex manipulation behaviors.

### Implementation

The oracle uses proportional control with velocity limiting:

```mermaid
graph TD
    A["time_step.observation"] --> B["effector_target_translation"]
    A --> C["env.reach_target_translation"]
    
    B --> D["xy_delta = target - current"]
    C --> D
    
    D --> E["Optional Noise Addition"]
    E --> F["Velocity Limiting<br/>(max_step_velocity = 0.2)"]
    F --> G["Control Frequency Scaling"]
    G --> H["Direction Normalization<br/>if length > max_distance"]
    H --> I["Final Action"]
```

**Sources:** [environments/block_pushing/oracles/reach_oracle.py:36-62]()

The oracle operates at a conservative maximum velocity of 0.2 m/s and supports optional action noise injection via the `block_pushing_oracles_action_std` parameter.

## ParticleOracle

The `ParticleOracle` implements multi-goal navigation for particle environments, supporting both sequential and multimodal goal-reaching behaviors.

### Multi-Goal Behavior

```mermaid
graph TD
    subgraph "Goal Selection Logic"
        A["reset()"] --> B["goal_order = [first_goal, second_goal]"]
        B --> C{multimodal?}
        C -->|Yes| D["random.shuffle(goal_order)"]
        C -->|No| E["Sequential order maintained"]
        D --> F["Goal targeting begins"]
        E --> F
    end
    
    subgraph "Navigation State Machine"
        F --> G["Target first_goal"]
        G --> H{Distance < threshold?}
        H -->|No| I["Continue to first_goal"]
        H -->|Yes| J["steps_at_first_goal++"]
        J --> K{steps >= wait_threshold?}
        K -->|No| L["Stay at first_goal"]
        K -->|Yes| M["Target second_goal"]
        I --> G
        L --> G
        M --> N["Navigation complete"]
    end
```

**Sources:** [environments/particle/particle_oracles.py:58-85]()

### Configuration Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `wait_at_first_goal` | Steps to remain at first goal (encourages memory) | 1 |
| `multimodal` | Enable random goal order selection | False |
| `goal_threshold` | Distance threshold for goal achievement | 0.01 |

**Sources:** [environments/particle/particle_oracles.py:31-44]()

## Pose3d Utility

The `Pose3d` class provides a standardized container for 6DOF pose representation, commonly used in manipulation oracle policies.

### Core Structure

```mermaid
classDiagram
    class Pose3d {
        +rotation: scipy.spatial.transform.Rotation
        +translation: np.ndarray
        +vec7: property
        +serialize(): dict
        +deserialize(data): Pose3d
        +asdict(): dict
        +__eq__(other): bool
    }
    
    class NoCopyAsDict {
        +asdict(): dict
    }
    
    Pose3d --|> NoCopyAsDict
```

**Sources:** [environments/utils/pose3d.py:40-67]()

### Key Features

- **vec7 property**: Concatenates translation and quaternion into 7-element vector [environments/utils/pose3d.py:48-49]()
- **Serialization**: JSON-compatible dict representation [environments/utils/pose3d.py:51-58]()
- **TF Dataset compatibility**: Avoids deep copy issues in `asdict()` method [environments/utils/pose3d.py:27-37]()

## Usage Patterns

Oracle policies are typically instantiated with their corresponding environments and used in data collection workflows:

```python
# Typical oracle instantiation pattern
oracle = OrientedPushOracle(env, action_noise_std=0.1)
oracle = ReachOracle(env, block_pushing_oracles_action_std=0.05)
oracle = ParticleOracle(env, multimodal=True, goal_threshold=0.01)
```

All oracles support:
- **Action noise injection**: Configurable noise standard deviation for data augmentation
- **Reset functionality**: State reinitialization between episodes
- **TF-Agents compatibility**: Standard policy interface for integration with training pipelines

**Sources:** [environments/block_pushing/oracles/oriented_push_oracle.py:32-38](), [environments/block_pushing/oracles/reach_oracle.py:30-34](), [environments/particle/particle_oracles.py:31-44]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/particle/mlp_mse_best.gin](ibc/configs/particle/mlp_mse_best.gin)
- [ibc/configs/pushing_pixels/pixel_mdn_best.gin](ibc/configs/pushing_pixels/pixel_mdn_best.gin)
- [ibc/configs/pushing_states/mlp_mdn_best.gin](ibc/configs/pushing_states/mlp_mdn_best.gin)

</details>



This document explains the Gin configuration framework used throughout the IBC codebase and how different training tasks are configured. The configuration system provides a centralized way to specify model architectures, training parameters, and environment settings for different experimental setups.

For information about specific network architectures and their parameters, see [Network Configurations](#4.1). For details about environment-specific configuration patterns, see [Task-Specific Configurations](#4.2).

## Overview

The IBC codebase uses Google's Gin configuration framework to manage experimental parameters. The configuration system is organized hierarchically by environment type and model architecture, with `.gin` files containing parameter bindings that are applied to specific functions and classes during runtime.

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        A["Shell Scripts"]
        B["Gin Config Files"]
        C["train_eval.py"]
        D["Agent Classes"]
        E["Network Classes"]
        F["Data Processing"]
    end
    
    subgraph "Environment Categories"
        G["particle/"]
        H["pushing_states/"]
        I["pushing_pixels/"]
        J["d4rl/"]
    end
    
    subgraph "Model Types"
        K["mlp_mse_*.gin"]
        L["mlp_mdn_*.gin"]
        M["mlp_ebm_*.gin"]
        N["pixel_*.gin"]
    end
    
    subgraph "Target Classes"
        O["train_eval"]
        P["MLPMSE / MLPMDN / MLPEBM"]
        Q["ConvMLPMDN / ConvMLPEBM"]
        R["get_normalizers"]
        S["compute_dataset_statistics"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    
    G --> K
    H --> K
    H --> L
    I --> N
    
    B --> O
    B --> P
    B --> Q
    B --> R
    B --> S
```

Sources: [ibc/configs/particle/mlp_mse_best.gin:1-35](), [ibc/configs/pushing_states/mlp_mdn_best.gin:1-39](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:1-42]()

## Configuration File Structure

The configuration files follow a consistent pattern for organizing parameters across different experimental setups:

| Parameter Category | Purpose | Example Parameters |
|-------------------|---------|-------------------|
| Training Control | Core training loop settings | `train_eval.num_iterations`, `train_eval.batch_size` |
| Model Architecture | Network structure and type | `train_eval.network`, `train_eval.loss_type` |
| Data Processing | Dataset handling and normalization | `get_normalizers.nested_obs`, `sequence_length` |
| Network Specific | Architecture-specific parameters | `MLPMSE.width`, `ConvMLPMDN.num_components` |
| Environment | Task-specific settings | `train_eval.image_obs`, `goal_tolerance` |

## Key Configuration Parameters

### Core Training Parameters

The `train_eval` function serves as the primary configuration target, accepting parameters that control the entire training pipeline:

```gin
train_eval.root_dir = '/tmp/ibc_logs/mlp_mse'
train_eval.loss_type = 'mse'
train_eval.network = 'MLPMSE'
train_eval.batch_size = 512
train_eval.num_iterations = 50000
train_eval.eval_interval = 10000
train_eval.learning_rate = 1e-3
```

### Network Architecture Configuration

Different network types are configured through class-specific parameter bindings:

**MLP Networks:**
- `MLPMSE.layers` - Layer architecture type
- `MLPMSE.width` - Hidden layer width  
- `MLPMSE.depth` - Number of layers
- `MLPMSE.rate` - Dropout rate

**Convolutional Networks:**
- `ConvMLPMDN.layers` - Layer architecture (typically 'ResNetPreActivation')
- `ConvMLPMDN.num_components` - Number of mixture components for MDN
- `ConvMLPMDN.training_temperature` - Temperature scaling during training

### Data Processing Configuration

The `get_normalizers` function is configured to handle different observation structures:

```gin
get_normalizers.nested_obs = True
get_normalizers.num_samples = 5000
compute_dataset_statistics.min_max_actions = True
```

Sources: [ibc/configs/particle/mlp_mse_best.gin:16-35](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:16-42](), [ibc/configs/pushing_states/mlp_mdn_best.gin:16-39]()

## Configuration-to-Code Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        A["mlp_mse_best.gin"]
        B["mlp_mdn_best.gin"] 
        C["pixel_mdn_best.gin"]
    end
    
    subgraph "Parameter Bindings"
        D["train_eval.*"]
        E["MLPMSE.*"]
        F["MLPMDN.*"]
        G["ConvMLPMDN.*"]
        H["get_normalizers.*"]
    end
    
    subgraph "Target Functions/Classes"
        I["train_eval()"]
        J["MLPMSE class"]
        K["MLPMDN class"]
        L["ConvMLPMDN class"]
        M["get_normalizers()"]
    end
    
    A --> D
    A --> E
    B --> D
    B --> F
    C --> D
    C --> G
    
    A --> H
    B --> H
    C --> H
    
    D --> I
    E --> J
    F --> K
    G --> L
    H --> M
```

Sources: [ibc/configs/particle/mlp_mse_best.gin:1-35](), [ibc/configs/pushing_states/mlp_mdn_best.gin:1-39](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:1-42]()

## Environment-Specific Configuration Patterns

### Particle Environment Configuration

Particle environments use nested observations and typically require fewer training iterations:

```gin
train_eval.sequence_length = 2
get_normalizers.nested_obs = True
train_eval.num_iterations = 50000
train_eval.eval_episodes = 50
```

### Block Pushing Configuration  

Block pushing environments support both state-based and pixel-based observations:

**State-based:**
```gin
get_normalizers.nested_obs = True
train_eval.num_iterations = 100000
train_eval.eval_episodes = 100
```

**Pixel-based:**
```gin
train_eval.image_obs = True
get_normalizers.nested_obs = True
compute_dataset_statistics.min_max_actions = True
train_eval.goal_tolerance = 0.02
```

### Model-Specific Parameters

**MDN (Mixture Density Networks):**
- `num_components` - Number of mixture components (typically 26)
- `training_temperature` - Temperature scaling for training
- `test_temperature` - Temperature scaling for evaluation
- `test_variance_exponent` - Variance scaling during testing

**MSE (Mean Squared Error):**
- Simpler parameter set focused on network architecture
- Higher batch sizes (512 vs 128 for pixel-based models)
- Fewer training iterations for simpler tasks

Sources: [ibc/configs/particle/mlp_mse_best.gin:27-28](), [ibc/configs/pushing_states/mlp_mdn_best.gin:27](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:29-31]()

---

# Page: Network Configurations

# Network Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/particle/mlp_ebm_langevin_best.gin](ibc/configs/particle/mlp_ebm_langevin_best.gin)
- [ibc/configs/particle/mlp_mse.gin](ibc/configs/particle/mlp_mse.gin)
- [ibc/configs/particle/mlp_mse_best.gin](ibc/configs/particle/mlp_mse_best.gin)
- [ibc/configs/pushing_pixels/pixel_mdn_best.gin](ibc/configs/pushing_pixels/pixel_mdn_best.gin)
- [ibc/configs/pushing_states/mlp_mdn_best.gin](ibc/configs/pushing_states/mlp_mdn_best.gin)

</details>



This document covers the specific neural network architectures and their configuration parameters used in the IBC system. These configurations define the core network structures for different learning approaches including MSE regression, Mixture Density Networks (MDN), and Energy-Based Models (EBM). For information about task-specific environment configurations, see [Task-Specific Configurations](#4.2). For details about how these networks are used within training agents, see [IBC Agents](#2.1).

## Network Architecture Types

The IBC system supports four primary network architectures, each optimized for different learning objectives and input modalities:

### Network Type Overview

```mermaid
graph TD
    subgraph "Input Modalities"
        A[State-based Input]
        B[Pixel-based Input]
    end
    
    subgraph "Network Architectures"
        C[MLPMSE]
        D[MLPMDN] 
        E[MLPEBM]
        F[ConvMLPMDN]
    end
    
    subgraph "Learning Objectives"
        G[MSE Regression]
        H[Mixture Density Networks]
        I[Energy-Based Models]
    end
    
    A --> C
    A --> D
    A --> E
    B --> F
    
    C --> G
    D --> H
    E --> I
    F --> H
```

Sources: [ibc/configs/particle/mlp_mse_best.gin:18](), [ibc/configs/pushing_states/mlp_mdn_best.gin:18](), [ibc/configs/particle/mlp_ebm_langevin_best.gin:18](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin:18]()

## Network Configuration Parameters

### Core Architecture Parameters

All network types share a common set of base configuration parameters that define their fundamental structure:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `layers` | Layer type specification | `'ResNetPreActivation'` |
| `width` | Hidden layer width | `256`, `512`, `2048` |
| `depth` | Number of layers | `2`, `8` |
| `rate` | Dropout rate | `0.0`, `0.1` |

### Network-Specific Parameters

#### MLPEBM Parameters

```mermaid
graph LR
    subgraph "MLPEBM_Config"
        A[MLPEBM]
        B["layers='ResNetPreActivation'"]
        C["width=2048"]
        D["depth=2"] 
        E["rate=0.0"]
        F["dense_layer_type='regular'"]
        G["activation='relu'"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

Sources: [ibc/configs/particle/mlp_ebm_langevin_best.gin:41-46]()

#### MLPMDN Parameters

MDN networks include additional parameters for mixture modeling:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_components` | Number of mixture components | `26` |
| `training_temperature` | Temperature during training | `1.0` |
| `test_temperature` | Temperature during testing | `1.0` |
| `test_variance_exponent` | Variance scaling exponent | `1.0` |

Sources: [ibc/configs/pushing_states/mlp_mdn_best.gin:35-38]()

#### ConvMLPMDN Parameters

For pixel-based inputs, `ConvMLPMDN` includes the same MDN parameters but with different default values optimized for visual tasks:

```mermaid
graph TD
    subgraph "ConvMLPMDN_Pixel_Config"
        A[ConvMLPMDN]
        B["width=512"]
        C["depth=8"]
        D["num_components=26"]
        E["training_temperature=2.0"]
        F["test_temperature=2.0"] 
        G["test_variance_exponent=4.0"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

Sources: [ibc/configs/pushing_pixels/pixel_mdn_best.gin:34-41]()

## Environment-Specific Network Configurations

### Particle Environment Networks

For particle navigation tasks, the system uses simpler network architectures with higher capacity:

**MLPMSE Configuration:**
- Width: `2048`
- Depth: `2` 
- Dropout rate: `0.1`

**MLPEBM Configuration:**
- Width: `2048`
- Depth: `2`
- Dropout rate: `0.0` (no dropout for EBM stability)

Sources: [ibc/configs/particle/mlp_mse_best.gin:31-34](), [ibc/configs/particle/mlp_ebm_langevin_best.gin:41-44]()

### Block Pushing Environment Networks

For manipulation tasks with structured state observations:

**MLPMDN Configuration:**
- Width: `512`
- Depth: `8`
- Dropout rate: `0.1`
- Temperature parameters: `1.0` (both training and test)

Sources: [ibc/configs/pushing_states/mlp_mdn_best.gin:30-38]()

### Pixel-Based Environment Networks

For tasks using visual observations:

**ConvMLPMDN Configuration:**
- Width: `512`
- Depth: `8` 
- Higher temperature values (`2.0`) for increased exploration
- Larger variance exponent (`4.0`) for visual uncertainty

Sources: [ibc/configs/pushing_pixels/pixel_mdn_best.gin:34-41]()

## ResNet Layer Configuration

All network architectures use `ResNetPreActivation` layers as their base building blocks. Additional ResNet-specific configuration includes:

```gin
ResNetLayer.normalizer = None
```

This disables batch normalization within ResNet layers for certain configurations, particularly in EBM networks where normalization can interfere with energy landscape learning.

Sources: [ibc/configs/particle/mlp_ebm_langevin_best.gin:48]()

## Configuration Selection Guidelines

The choice of network architecture depends on the specific requirements of the task:

1. **MLPMSE**: Use for simple regression tasks with deterministic action outputs
2. **MLPMDN**: Use for multimodal action distributions in state-based environments  
3. **MLPEBM**: Use for energy-based modeling with MCMC action sampling
4. **ConvMLPMDN**: Use for multimodal action distributions with pixel observations

The depth vs. width trade-off follows the pattern:
- **Shallow & Wide** (`depth=2`, `width=2048`): Better for simple mappings (MSE, EBM)
- **Deep & Narrow** (`depth=8`, `width=512`): Better for complex multimodal distributions (MDN)

Sources: [ibc/configs/particle/mlp_mse_best.gin](), [ibc/configs/pushing_states/mlp_mdn_best.gin](), [ibc/configs/particle/mlp_ebm_langevin_best.gin](), [ibc/configs/pushing_pixels/pixel_mdn_best.gin]()

---

# Page: Task-Specific Configurations

# Task-Specific Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/particle/mlp_ebm_langevin.gin](ibc/configs/particle/mlp_ebm_langevin.gin)
- [ibc/configs/pushing_pixels/pixel_ebm_best.gin](ibc/configs/pushing_pixels/pixel_ebm_best.gin)
- [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin](ibc/configs/pushing_pixels/pixel_ebm_langevin.gin)
- [ibc/configs/pushing_states/mlp_ebm_langevin.gin](ibc/configs/pushing_states/mlp_ebm_langevin.gin)
- [ibc/configs/pushing_states/mlp_mse.gin](ibc/configs/pushing_states/mlp_mse.gin)
- [ibc/configs/pushing_states/mlp_mse_best.gin](ibc/configs/pushing_states/mlp_mse_best.gin)

</details>



This document covers the Gin configuration files that define task-specific parameters for different environments in the IBC system. These configurations specify how training, evaluation, and network architectures are adapted for particle navigation, block pushing with states, and block pushing with pixel observations.

For information about network architecture configurations, see [Network Configurations](#4.1). For details about the training pipeline that uses these configurations, see [Training Pipeline](#2.3).

## Overview of Task Configuration Types

The IBC system supports three main categories of tasks, each with distinct configuration requirements:

```mermaid
graph TB
    subgraph "Configuration Categories"
        A[ParticleConfigs] --> A1["mlp_ebm_langevin.gin"]
        B[PushingStatesConfigs] --> B1["mlp_mse.gin"]
        B --> B2["mlp_mse_best.gin"] 
        B --> B3["mlp_ebm_langevin.gin"]
        C[PushingPixelsConfigs] --> C1["pixel_ebm_langevin.gin"]
        C --> C2["pixel_ebm_best.gin"]
    end
    
    subgraph "Key Differences"
        D["Observation Type"]
        E["Network Architecture"]
        F["Sampling Strategy"]
        G["Training Parameters"]
    end
    
    A1 --> D
    B1 --> D
    C1 --> D
    A1 --> E
    B1 --> E
    C1 --> E
```

**Configuration Hierarchy**
| Task Type | Observation Mode | Primary Network | Configuration Files |
|-----------|------------------|-----------------|-------------------|
| Particle Navigation | Structured States | `MLPEBM` | `mlp_ebm_langevin.gin` |
| Block Pushing | Structured States | `MLPMSE`/`MLPEBM` | `mlp_mse*.gin`, `mlp_ebm_langevin.gin` |
| Block Pushing | Pixel Images | `PixelEBM` | `pixel_ebm*.gin` |

Sources: [ibc/configs/particle/mlp_ebm_langevin.gin:1-61](), [ibc/configs/pushing_states/mlp_mse.gin:1-35](), [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:1-74]()

## Common Configuration Patterns

All task configurations share certain structural patterns while differing in task-specific parameters:

```mermaid
graph LR
    subgraph "Common Parameters"
        A["train_eval.root_dir"]
        B["train_eval.loss_type"]
        C["train_eval.network"]
        D["train_eval.batch_size"]
        E["train_eval.num_iterations"]
    end
    
    subgraph "Task-Specific Parameters"
        F["get_normalizers.nested_obs"]
        G["train_eval.image_obs"]
        H["IbcPolicy.num_action_samples"]
        I["Network Architecture"]
    end
    
    subgraph "Sampling Configuration"
        J["IbcPolicy.use_langevin"]
        K["IbcPolicy.use_dfo"]
        L["langevin_actions_given_obs.num_iterations"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```

**Core Training Parameters**
- `train_eval.root_dir`: Output directory for logs and checkpoints
- `train_eval.loss_type`: Either `'mse'` or `'ebm'` 
- `train_eval.network`: Network architecture (`'MLPEBM'`, `'MLPMSE'`, `'PixelEBM'`)
- `train_eval.batch_size`: Training batch size (128-512 depending on task)
- `train_eval.num_iterations`: Total training iterations (50k-100k)

Sources: [ibc/configs/particle/mlp_ebm_langevin.gin:16-28](), [ibc/configs/pushing_states/mlp_mse.gin:16-25](), [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:16-28]()

## Particle Environment Configurations

Particle tasks use N-dimensional navigation environments with structured state observations:

```mermaid
graph TB
    subgraph "ParticleConfig"
        A["mlp_ebm_langevin.gin"]
        B["train_eval.network = 'MLPEBM'"]
        C["train_eval.loss_type = 'ebm'"]
        D["get_normalizers.nested_obs = True"]
        E["IbcPolicy.use_langevin = True"]
        F["IbcPolicy.use_dfo = False"]
    end
    
    subgraph "Network Architecture"
        G["MLPEBM.layers = 'ResNetPreActivation'"]
        H["MLPEBM.width = 256"]
        I["MLPEBM.depth = 2"]
        J["MLPEBM.activation = 'relu'"]
    end
    
    subgraph "Sampling Parameters"
        K["IbcPolicy.num_action_samples = 512"]
        L["langevin_actions_given_obs.num_iterations = 100"]
        M["ImplicitBCAgent.fraction_langevin_samples = 1.0"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> G
    E --> K
    E --> L
```

**Key Particle-Specific Settings:**
- **Observation Handling**: `get_normalizers.nested_obs = True` for structured state spaces
- **Network Size**: Smaller networks (width=256, depth=2) suitable for lower-dimensional tasks
- **Sampling Strategy**: Pure Langevin dynamics (`use_langevin = True`, `use_dfo = False`)
- **Uniform Boundary Buffer**: `0.05` for action space exploration

**Training Configuration:**
- Batch size: 512
- Learning rate: 1e-3
- Goal tolerance: 0.02
- Counter examples: 8

Sources: [ibc/configs/particle/mlp_ebm_langevin.gin:16-61]()

## Block Pushing State Configurations

Block pushing tasks with structured observations support both MSE and EBM approaches:

### MSE Configuration

```mermaid
graph TB
    subgraph "MSE Configuration"
        A["mlp_mse.gin / mlp_mse_best.gin"]
        B["train_eval.loss_type = 'mse'"]
        C["train_eval.network = 'MLPMSE'"]
        D["get_normalizers.nested_obs = True"]
    end
    
    subgraph "Network Variants"
        E["Standard: width=128, depth=16"]
        F["Best: width=1024, depth=8"]
        G["MLPMSE.layers = 'ResNetPreActivation'"]
        H["MLPMSE.rate = 0.1"]
    end
    
    subgraph "Training Parameters"
        I["Batch size: 512"]
        J["Learning rate: 5e-4 (best) / default"]
        K["Eval episodes: 20 (std) / 100 (best)"]
    end
    
    A --> B
    B --> C
    C --> E
    C --> F
    E --> G
    F --> G
```

### EBM Configuration

```mermaid
graph TB
    subgraph "EBM Configuration" 
        A["mlp_ebm_langevin.gin"]
        B["train_eval.loss_type = 'ebm'"]
        C["train_eval.network = 'MLPEBM'"]
        D["ImplicitBCAgent.num_counter_examples = 8"]
    end
    
    subgraph "Sampling Strategy"
        E["IbcPolicy.use_langevin = True"]
        F["IbcPolicy.use_dfo = False"]
        G["IbcPolicy.optimize_again = True"]
        H["IbcPolicy.num_action_samples = 512"]
    end
    
    subgraph "Gradient Penalty"
        I["grad_penalty.grad_margin = 1.0"]
        J["grad_penalty.only_apply_final_grad_penalty = True"]
        K["ImplicitBCAgent.run_full_chain_under_gradient = True"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Pushing States Comparison:**

| Parameter | MSE Standard | MSE Best | EBM |
|-----------|-------------|----------|-----|
| Network Width | 128 | 1024 | 128 |
| Network Depth | 16 | 8 | 16 |
| Learning Rate | Default | 5e-4 | 1e-3 |
| Eval Episodes | 20 | 100 | 20 |
| Dropout Rate | 0.1 | 0.1 | 0.0 |

Sources: [ibc/configs/pushing_states/mlp_mse.gin:1-35](), [ibc/configs/pushing_states/mlp_mse_best.gin:1-35](), [ibc/configs/pushing_states/mlp_ebm_langevin.gin:1-60]()

## Block Pushing Pixel Configurations

Pixel-based configurations handle image observations with convolutional architectures:

```mermaid
graph TB
    subgraph "Pixel Configuration"
        A["pixel_ebm_langevin.gin / pixel_ebm_best.gin"]
        B["train_eval.network = 'PixelEBM'"]
        C["train_eval.image_obs = True"]
        D["get_normalizers.nested_obs = True"]
    end
    
    subgraph "Vision Architecture"
        E["PixelEBM.encoder_network = 'ConvMaxpoolEncoder'"]
        F["PixelEBM.value_network = 'DenseResnetValue'"]
        G["PixelEBM.target_height = 180"]
        H["PixelEBM.target_width = 240"]
    end
    
    subgraph "Late Fusion Configuration"
        I["ImplicitBCAgent.late_fusion = True"]
        J["IbcPolicy.late_fusion = True"]
        K["langevin_actions_given_obs.late_fusion = True"]
    end
    
    subgraph "Value Network"
        L["DenseResnetValue.width = 1024"]
        M["DenseResnetValue.num_blocks = 1"]
    end
    
    A --> B
    B --> C
    C --> D
    B --> E
    E --> F
    F --> G
    I --> J
    J --> K
    F --> L
    L --> M
```

**Pixel-Specific Parameters:**
- **Image Processing**: `train_eval.image_obs = True` enables pixel observation handling
- **Target Resolution**: Images resized to 180x240 pixels
- **Late Fusion**: Combines visual features with proprioceptive state information
- **Batch Size**: Reduced to 128 due to memory constraints of image processing

**Sampling Strategy Variants:**

| Configuration | Langevin | DFO | Counter Examples | Action Samples |
|---------------|----------|-----|------------------|----------------|
| `pixel_ebm_langevin.gin` | True | False | 8 | 2048 |
| `pixel_ebm_best.gin` | False | True | 256 | 2048 |

Sources: [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:1-74](), [ibc/configs/pushing_pixels/pixel_ebm_best.gin:1-57]()

## Configuration Parameter Mapping

The following diagram shows how configuration parameters map to system components:

```mermaid
graph LR
    subgraph "Gin Parameters"
        A["train_eval.*"]
        B["get_normalizers.*"]
        C["IbcPolicy.*"]
        D["ImplicitBCAgent.*"]
        E["Network.*"]
    end
    
    subgraph "System Components"
        F["train_eval.py"]
        G["get_normalizers.py"]
        H["IbcPolicy class"]
        I["ImplicitBCAgent class"]
        J["Network architectures"]
    end
    
    subgraph "Runtime Behavior"
        K["Training loop configuration"]
        L["Data preprocessing"]
        M["Action sampling"]
        N["EBM loss computation"]
        O["Forward pass architecture"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    F --> K
    G --> L
    H --> M
    I --> N
    J --> O
```

**Parameter Categories:**
- **Training Control**: `train_eval.*` parameters control training loop, evaluation frequency, and data handling
- **Data Processing**: `get_normalizers.*` and `compute_dataset_statistics.*` configure observation and action normalization
- **Policy Behavior**: `IbcPolicy.*` parameters control action sampling strategies and MCMC configuration
- **Agent Training**: `ImplicitBCAgent.*` parameters control EBM training, gradient penalties, and counter-example generation
- **Network Architecture**: Network-specific parameters (`MLPEBM.*`, `PixelEBM.*`, etc.) define model structure

Sources: [ibc/configs/particle/mlp_ebm_langevin.gin:1-61](), [ibc/configs/pushing_states/mlp_ebm_langevin.gin:1-60](), [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:1-74]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/policy_eval.py](data/policy_eval.py)
- [docs/particle_langevin_10000.gif](docs/particle_langevin_10000.gif)
- [docs/particle_mse_10000.gif](docs/particle_mse_10000.gif)
- [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh](ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh)
- [ibc/configs/particle/collect_data.sh](ibc/configs/particle/collect_data.sh)
- [ibc/configs/particle/run_mlp_ebm_langevin.sh](ibc/configs/particle/run_mlp_ebm_langevin.sh)

</details>



This document describes the training and evaluation workflows in the IBC system, covering how to run experiments, collect training data, and evaluate trained policies. This includes the orchestration scripts, data collection pipelines, and evaluation metrics used throughout the system.

For detailed information about specific training scripts and entry points, see [Training Scripts and Entry Points](#5.1). For data collection and policy evaluation specifics, see [Data Collection and Policy Evaluation](#5.2). For data processing and normalization details, see [Data Processing Pipeline](#5.3).

## Training and Evaluation Overview

The IBC training and evaluation system follows a three-phase workflow: data collection using oracle policies, model training with various behavioral cloning approaches, and policy evaluation in the target environments.

```mermaid
flowchart TD
    subgraph "Phase 1: Data Collection"
        A["`**Oracle Policies**
        OrientedPushOracle
        ReachOracle
        ParticleOracle`"] --> B["`**policy_eval.py**
        Episode Collection`"]
        B --> C["`**TFRecord Storage**
        *.tfrecord files`"]
    end
    
    subgraph "Phase 2: Training"
        D["`**Shell Scripts**
        run_*.sh`"] --> E["`**train_eval.py**
        Training Orchestrator`"]
        F["`**Gin Configs**
        *.gin files`"] --> E
        C --> E
        E --> G["`**Agent Training**
        ImplicitBCAgent
        MseBehavioralCloningAgent
        MdnBehavioralCloningAgent`"]
    end
    
    subgraph "Phase 3: Evaluation"
        G --> H["`**Trained Policy**
        SavedModelPyTFEagerPolicy`"]
        H --> I["`**policy_eval.py**
        Policy Evaluation`"]
        I --> J["`**Metrics & Videos**
        Success Rate, MP4s`"]
    end
```

Sources: [data/policy_eval.py:1-254](), [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:1-17](), [ibc/configs/particle/run_mlp_ebm_langevin.sh:1-14]()

## Training Execution Flow

Training experiments are typically launched through shell scripts that invoke `train_eval.py` with appropriate gin configuration files. The system supports multiple environments and agent types through a unified interface.

```mermaid
flowchart LR
    subgraph "Entry Points"
        A["`**run_mlp_ebm_langevin.sh**
        Particle Environment`"]
        B["`**run_mlp_ebm_langevin_best.sh**
        D4RL Environment`"]
    end
    
    subgraph "Configuration System"
        C["`**Gin Files**
        mlp_ebm_langevin.gin
        mlp_ebm_langevin_best.gin`"]
        D["`**CLI Parameters**
        --task, --tag, --gin_bindings`"]
    end
    
    subgraph "Training Core"
        E["`**train_eval.py**
        Main Training Loop`"]
        F["`**Agent Selection**
        Based on gin config`"]
        G["`**Dataset Loading**
        TFRecord parsing`"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
```

Sources: [ibc/configs/particle/run_mlp_ebm_langevin.sh:5-13](), [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:5-15]()

## Policy Evaluation System

The `policy_eval.py` script serves as the central evaluation engine, supporting both oracle policy data collection and trained policy assessment. It provides a unified interface for different policy types and evaluation scenarios.

### Evaluation Workflow

```mermaid
graph TD
    subgraph "Policy Types"
        A["`**SavedModelPyTFEagerPolicy**
        Trained IBC models`"]
        B["`**RandomPyPolicy**
        Baseline comparison`"]
        C["`**Oracle Policies**
        Expert demonstrations`"]
    end
    
    subgraph "Environment Setup"
        D["`**suite_gym.load()**
        Environment loading`"]
        E["`**Wrappers**
        FlattenObservationsWrapper
        HistoryWrapper`"]
    end
    
    subgraph "Evaluation Loop"
        F["`**PyDriver**
        Episode execution`"]
        G["`**Metrics Collection**
        AverageReturnMetric
        AverageEpisodeLengthMetric
        Environment-specific metrics`"]
        H["`**Observers**
        TFRecordObserver
        Video recording`"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G
    F --> H
```

Sources: [data/policy_eval.py:84-197](), [data/policy_eval.py:142-163](), [data/policy_eval.py:164-197]()

### Policy Evaluation Parameters

The evaluation system supports comprehensive configuration through command-line flags:

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `task` | enum | Environment task to evaluate | `REACH`, `PUSH`, `PARTICLE` |
| `num_episodes` | int | Number of evaluation episodes | `5` (default) |
| `policy` | enum | Static policy type | `oracle_push`, `random` |
| `saved_model_path` | string | Path to trained model | `/path/to/saved_model` |
| `checkpoint_path` | string | Model checkpoint path | `/path/to/checkpoint` |
| `dataset_path` | string | Output TFRecord path | `/path/to/dataset.tfrecord` |
| `video` | bool | Enable video recording | `True`/`False` |
| `replicas` | int | Parallel evaluation workers | `10` |

Sources: [data/policy_eval.py:45-82]()

## Data Collection for Training

Data collection uses oracle policies to generate expert demonstrations. The system supports parallel data collection through multiple replicas for efficient dataset generation.

### Oracle Policy Data Collection

```mermaid
flowchart TD
    subgraph "Oracle Policy Selection"
        A["`**Task Type**
        PARTICLE, REACH, PUSH`"] --> B{"`**Policy Mapping**`"}
        B -->|PARTICLE| C["`**ParticleOracle**
        particle_green_then_blue`"]
        B -->|REACH/PUSH| D["`**get_oracle_module.get_oracle()**
        Task-specific oracle`"]
    end
    
    subgraph "Parallel Collection"
        E["`**Replicas Configuration**
        --replicas=10`"] --> F["`**multiprocessing.Process**
        Parallel workers`"]
        F --> G["`**TFRecordObserver**
        Dataset writing`"]
    end
    
    subgraph "Output"
        H["`**Split Datasets**
        dataset_0.tfrecord
        dataset_1.tfrecord
        ...`"]
    end
    
    C --> F
    D --> F
    G --> H
```

Sources: [data/policy_eval.py:149-162](), [data/policy_eval.py:205-232](), [ibc/configs/particle/collect_data.sh:3-11]()

## Evaluation Metrics and Monitoring

The evaluation system collects comprehensive metrics including environment-specific success criteria and general performance indicators.

### Metrics Collection System

```mermaid
graph LR
    subgraph "Standard Metrics"
        A["`**AverageReturnMetric**
        Episode rewards`"]
        B["`**AverageEpisodeLengthMetric**
        Episode duration`"]
    end
    
    subgraph "Environment Metrics"
        C["`**env.get_metrics()**
        Task-specific metrics`"]
        D["`**Success Rate**
        Task completion`"]
    end
    
    subgraph "Output Formats"
        E["`**Console Logging**
        Real-time feedback`"]
        F["`**Video Recording**
        MP4 visualization`"]
        G["`**Image Saving**
        Trajectory plots`"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    C --> F
    C --> G
```

Sources: [data/policy_eval.py:164-177](), [data/policy_eval.py:125-137](), [data/policy_eval.py:173-177]()

## Video and Visualization

The system supports comprehensive visualization capabilities for policy analysis and debugging.

### Video Recording Configuration

The evaluation script automatically generates videos when the `--video` flag is enabled, with intelligent path generation based on policy type:

- **Trained models**: `{policy_name}_{checkpoint_ref}vid.mp4`
- **Static policies**: `{policy_name}/vid.mp4`
- **Particle visualization**: Special image saving for trajectory analysis

Sources: [data/policy_eval.py:125-137](), [data/policy_eval.py:173-177]()

## Integration with Training Pipeline

The evaluation system integrates seamlessly with the training pipeline, supporting both data collection for training and evaluation of trained models.

### End-to-End Workflow

```mermaid
sequenceDiagram
    participant S as "Shell Script"
    participant T as "train_eval.py"
    participant P as "policy_eval.py"
    participant E as "Environment"
    
    Note over S,E: Data Collection Phase
    S->>P: Execute with oracle policy
    P->>E: Run episodes with oracle
    E-->>P: Episode data
    P-->>S: TFRecord dataset
    
    Note over S,E: Training Phase
    S->>T: Execute with dataset path
    T->>T: Load TFRecord data
    T->>T: Train IBC agent
    T-->>S: Saved model + checkpoint
    
    Note over S,E: Evaluation Phase
    S->>P: Execute with saved model
    P->>E: Run episodes with trained policy
    E-->>P: Episode data + metrics
    P-->>S: Evaluation results + videos
```

Sources: [ibc/configs/particle/collect_data.sh:3-11](), [ibc/configs/particle/run_mlp_ebm_langevin.sh:5-13](), [data/policy_eval.py:234-249]()

---

# Page: Training Scripts and Entry Points

# Training Scripts and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/particle_langevin_10000.gif](docs/particle_langevin_10000.gif)
- [docs/particle_mse_10000.gif](docs/particle_mse_10000.gif)
- [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh](ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh)
- [ibc/configs/particle/collect_data.sh](ibc/configs/particle/collect_data.sh)
- [ibc/configs/particle/run_mlp_ebm_langevin.sh](ibc/configs/particle/run_mlp_ebm_langevin.sh)

</details>



This document covers the shell scripts that serve as the primary entry points for training IBC models and collecting training data. These scripts handle environment configuration, parameter binding, and orchestrate the execution of the core Python training and evaluation modules.

For detailed information about the Python training orchestrator, see [Training Pipeline](#2.3). For data collection processes, see [Data Collection and Policy Evaluation](#5.2). For configuration file details, see [Task-Specific Configurations](#4.2).

## Overview

The IBC repository provides shell scripts that serve as convenient entry points for different training scenarios. These scripts abstract away complex command-line arguments and provide task-specific configurations for different environments and model types.

### Entry Point Categories

```mermaid
graph TB
    subgraph "Shell Script Entry Points"
        A["run_mlp_ebm_langevin_best.sh"]
        B["run_mlp_ebm_langevin.sh"] 
        C["collect_data.sh"]
    end
    
    subgraph "Python Entry Points"
        D["train_eval.py"]
        E["policy_eval.py"]
    end
    
    subgraph "Configuration Files"
        F["mlp_ebm_langevin_best.gin"]
        G["mlp_ebm_langevin.gin"]
    end
    
    subgraph "Data Sources"
        H["d4rl_trajectories/*.tfrecord"]
        I["particle/*.tfrecord"]
    end
    
    A --> D
    B --> D
    C --> E
    
    A --> F
    B --> G
    
    D --> H
    D --> I
    E --> I
```

Sources: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:1-17](), [ibc/configs/particle/run_mlp_ebm_langevin.sh:1-14](), [ibc/configs/particle/collect_data.sh:1-11]()

## Training Entry Points

### D4RL Environment Training

The `run_mlp_ebm_langevin_best.sh` script provides the entry point for training IBC models on D4RL benchmark environments.

**Script Structure:**
- **Entry Point**: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:5]()
- **Configuration**: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:6]()
- **Dataset Path**: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:7]()

**Usage Pattern:**
```bash
./run_mlp_ebm_langevin_best.sh <d4rl_env_name>
```

The script takes the D4RL environment name as the first argument and dynamically constructs the dataset path using [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:7]().

### Particle Environment Training

The `run_mlp_ebm_langevin.sh` script handles training for N-dimensional particle navigation environments.

**Key Features:**
- **Dimension Configuration**: [ibc/configs/particle/run_mlp_ebm_langevin.sh:11-12]()
- **Video Generation**: [ibc/configs/particle/run_mlp_ebm_langevin.sh:13]()
- **Dynamic Dataset Path**: [ibc/configs/particle/run_mlp_ebm_langevin.sh:11]()

**Usage Pattern:**
```bash
./run_mlp_ebm_langevin.sh <n_dimensions>
```

## Data Collection Entry Points

### Oracle Policy Data Collection

The `collect_data.sh` script orchestrates data collection using expert oracle policies.

```mermaid
graph LR
    subgraph "Data Collection Flow"
        A["collect_data.sh"]
        B["policy_eval.py"]
        C["particle_green_then_blue policy"]
        D["2d_oracle_particle.tfrecord"]
    end
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Configuration Parameters"
        E["num_episodes=200"]
        F["replicas=10"]
        G["use_image_obs=False"]
    end
    
    B --> E
    B --> F
    B --> G
```

**Configuration Details:**
- **Episode Count**: [ibc/configs/particle/collect_data.sh:5]()
- **Policy Type**: [ibc/configs/particle/collect_data.sh:6]()
- **Output Path**: [ibc/configs/particle/collect_data.sh:8]()
- **Replication Factor**: [ibc/configs/particle/collect_data.sh:9]()

Sources: [ibc/configs/particle/collect_data.sh:3-11]()

## Configuration Flow Architecture

```mermaid
graph TB
    subgraph "Shell Script Layer"
        A["Shell Scripts"]
        B["Command Line Arguments"]
        C["Environment Variables"]
    end
    
    subgraph "Configuration Layer"
        D["Gin Configuration Files"]
        E["Gin Bindings"]
        F["Parameter Overrides"]
    end
    
    subgraph "Python Execution Layer"
        G["train_eval.py"]
        H["policy_eval.py"]
        I["Agent Classes"]
        J["Environment Classes"]
    end
    
    A --> B
    B --> E
    B --> F
    D --> E
    E --> G
    E --> H
    F --> G
    F --> H
    G --> I
    G --> J
    H --> I
    H --> J
```

Sources: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:9-15](), [ibc/configs/particle/run_mlp_ebm_langevin.sh:5-13]()

## Common Configuration Patterns

### Gin Binding Patterns

All training scripts use gin bindings to dynamically configure parameters:

| Parameter Type | Example | Purpose |
|---|---|---|
| Dataset Path | `train_eval.dataset_path='ibc/data/...'` | Specify training data location |
| Environment Config | `ParticleEnv.n_dim=$1` | Set environment parameters |
| Task Selection | `--task=PARTICLE` | Select environment type |
| Experiment Tagging | `--tag=langevin` | Organize experiment results |

### Logging Configuration

All scripts include standardized logging setup:
- **stderr Output**: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:10]()
- **Timestamped Logs**: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:14]()
- **Experiment Tags**: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:13]()

### Video Generation

Training scripts can optionally enable video recording:
- **Particle Environment**: [ibc/configs/particle/run_mlp_ebm_langevin.sh:13]()
- **D4RL Environments**: [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:16]() (commented out due to Docker rendering issues)

## Usage Examples

### Training on 3D Particle Environment
```bash
cd ibc/configs/particle
./run_mlp_ebm_langevin.sh 3
```

### Training on D4RL Kitchen Environment
```bash
cd ibc/configs/d4rl  
./run_mlp_ebm_langevin_best.sh kitchen-mixed-v1
```

### Collecting Particle Training Data
```bash
cd ibc/configs/particle
./collect_data.sh
```

Sources: [ibc/configs/particle/run_mlp_ebm_langevin.sh:1-14](), [ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh:1-17](), [ibc/configs/particle/collect_data.sh:1-11]()

---

# Page: Data Collection and Policy Evaluation

# Data Collection and Policy Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/policy_eval.py](data/policy_eval.py)

</details>



## Purpose and Scope

This document covers the `policy_eval.py` system, which serves dual purposes in the IBC framework: collecting training datasets from oracle policies and evaluating the performance of trained policies. This system acts as a bridge between environments and the training pipeline, generating the TFRecord datasets that feed into IBC training while also providing comprehensive evaluation capabilities for trained models.

For information about the training pipeline that consumes the collected data, see [Training Pipeline](#2.3). For details about the oracle policies used in data collection, see [Oracle Policies](#3.3).

## System Overview

The policy evaluation system operates as a standalone script that can evaluate different types of policies across multiple environments while optionally collecting trajectory data for training purposes.

```mermaid
flowchart TD
    subgraph "Policy Sources"
        A["SavedModelPyTFEagerPolicy"]
        B["Oracle Policies"]
        C["RandomPyPolicy"]
    end
    
    subgraph "policy_eval.py Core"
        D["evaluate() function"]
        E["Environment Setup"]
        F["PyDriver execution"]
    end
    
    subgraph "Environments"
        G["BlockPushing variants"]
        H["Particle-v0"]
        I["Environment Wrappers"]
    end
    
    subgraph "Output Systems"
        J["TFRecordObserver"]
        K["PyMetrics collection"]
        L["Video recording"]
        M["Visualization"]
    end
    
    subgraph "Parallel Processing"
        N["Replica spawning"]
        O["Dataset splitting"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> G
    E --> H
    E --> I
    
    D --> F
    F --> J
    F --> K
    F --> L
    F --> M
    
    D --> N
    N --> O
```

**Policy Evaluation System Architecture**

The system supports three main use cases: training data collection from oracle policies, evaluation of trained IBC models, and baseline comparisons with random policies.

*Sources: [data/policy_eval.py:84-198]()*

## Policy Types and Evaluation

The system supports multiple policy types through a unified evaluation interface:

| Policy Type | Implementation | Use Case |
|-------------|----------------|----------|
| Saved Models | `SavedModelPyTFEagerPolicy` | Evaluating trained IBC agents |
| Oracle Policies | Environment-specific oracles | Data collection and ground truth |
| Random Policies | `RandomPyPolicy` | Baseline comparisons |

### Saved Model Policy Evaluation

For trained IBC models, the system loads policies from SavedModel format and updates them from training checkpoints:

```mermaid
flowchart LR
    A["saved_model_path"] --> B["SavedModelPyTFEagerPolicy"]
    C["checkpoint_path"] --> D["policy.update_from_checkpoint()"]
    B --> D
    D --> E["Policy ready for evaluation"]
```

**Saved Model Loading Process**

*Sources: [data/policy_eval.py:142-147]()*

### Oracle Policy Selection

Oracle policies are selected based on the task type and provide expert demonstrations:

```mermaid
flowchart TD
    A["Task Type"] --> B{Environment Check}
    B -->|"PARTICLE"| C["particle_oracles.ParticleOracle"]
    B -->|"Block Pushing"| D["get_oracle_module.get_oracle()"]
    
    C --> E["env parameter required"]
    D --> F["env + task parameters"]
    
    E --> G["Expert policy instance"]
    F --> G
```

**Oracle Policy Selection Logic**

*Sources: [data/policy_eval.py:152-162]()*

## Data Collection Process

The data collection functionality transforms policy rollouts into TFRecord datasets suitable for training:

### TFRecord Observer Integration

When `dataset_path` is specified, the system automatically collects trajectory data:

```mermaid
flowchart TD
    A["dataset_path provided"] --> B["TFRecordObserver creation"]
    B --> C["policy.collect_data_spec"]
    C --> D["Observer configuration"]
    
    D --> E["py_mode=True"]
    D --> F["compress_image=True"]
    
    E --> G["TFRecord writing"]
    F --> G
    
    G --> H["Trajectory storage"]
```

**TFRecord Data Collection Pipeline**

The observer captures complete trajectory data including observations, actions, rewards, and next observations in a format compatible with TF-Agents training pipelines.

*Sources: [data/policy_eval.py:179-187]()*

### Parallel Data Collection

For large-scale data collection, the system supports parallel processing through replica spawning:

```mermaid
flowchart TD
    A["replicas flag set"] --> B["Dataset path splitting"]
    B --> C["Process spawning loop"]
    
    C --> D["Process 0<br/>dataset_0.tfrecord"]
    C --> E["Process 1<br/>dataset_1.tfrecord"]
    C --> F["Process N<br/>dataset_N.tfrecord"]
    
    D --> G["multiprocessing.Process"]
    E --> G
    F --> G
    
    G --> H["Parallel execution"]
    H --> I["Job joining"]
```

**Parallel Data Collection Architecture**

Each replica process runs independently with its own dataset file, enabling efficient scaling for large data collection tasks.

*Sources: [data/policy_eval.py:205-232]()*

## Environment Integration

The system integrates with multiple environment types through a standardized interface:

### Environment Configuration

```mermaid
flowchart TD
    A["Task Selection"] --> B{Task Type}
    
    B -->|"Block Pushing"| C["block_pushing.build_env_name()"]
    B -->|"PUSH_DISCONTINUOUS"| D["block_pushing_discontinuous.build_env_name()"]
    B -->|"PUSH_MULTIMODAL"| E["block_pushing_multimodal.build_env_name()"]
    B -->|"PARTICLE"| F["Particle-v0"]
    
    C --> G["Environment Name"]
    D --> G
    E --> G
    F --> G
    
    G --> H["suite_gym.load()"]
    H --> I["Environment Instance"]
```

**Environment Setup Process**

*Sources: [data/policy_eval.py:98-119]()*

### Environment Wrappers

The system applies various wrappers based on configuration flags:

| Wrapper | Condition | Purpose |
|---------|-----------|---------|
| `FlattenObservationsWrapper` | `flatten_env=True` | Flattens structured observations |
| `HistoryWrapper` | `history_length` specified | Stacks previous observations |
| Video recording wrapper | `video=True` | Records policy rollouts |

*Sources: [data/policy_eval.py:115-123]()*

## Metrics and Monitoring

The evaluation system collects comprehensive metrics for policy assessment:

### Standard Metrics

```mermaid
flowchart LR
    A["PyDriver execution"] --> B["Metrics Collection"]
    
    B --> C["AverageReturnMetric"]
    B --> D["AverageEpisodeLengthMetric"]
    B --> E["Environment-specific metrics"]
    
    C --> F["Performance tracking"]
    D --> F
    E --> F
    
    F --> G["Logging output"]
```

**Metrics Collection Flow**

Environment-specific metrics are obtained through `env.get_metrics()`, which typically include task-specific success criteria and distance-based measurements.

*Sources: [data/policy_eval.py:164-169]()*

### Visualization and Recording

The system supports multiple visualization modes:

| Mode | Flag | Output | Environment Support |
|------|------|--------|-------------------|
| Video Recording | `--video` | MP4 files | All environments |
| Image Visualization | `--viz_img` | Image sequences | Particle environment |
| Trajectory Logging | `dataset_path` | TFRecord files | All environments |

*Sources: [data/policy_eval.py:173-177]()*

## Command Line Interface

The system provides extensive command-line configuration options:

### Key Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--num_episodes` | Integer | Number of evaluation episodes |
| `--task` | Enum | Environment/task selection |
| `--policy` | Enum | Static policy selection |
| `--saved_model_path` | String | Path to trained model |
| `--dataset_path` | String | Output path for collected data |
| `--replicas` | Integer | Number of parallel processes |

### Usage Patterns

**Data Collection Example:**
```bash
python policy_eval.py \
  --task=PUSH \
  --policy=oracle_push \
  --num_episodes=1000 \
  --dataset_path=/tmp/push_data.tfrecord \
  --replicas=8
```

**Policy Evaluation Example:**
```bash
python policy_eval.py \
  --task=PUSH \
  --saved_model_path=/tmp/ibc_model \
  --checkpoint_path=/tmp/checkpoint \
  --num_episodes=100 \
  --video=True
```

*Sources: [data/policy_eval.py:45-81]()*

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dataset_test.py](data/dataset_test.py)
- [ibc/train/get_normalizers.py](ibc/train/get_normalizers.py)
- [ibc/utils/oss_mp4_video_wrapper.py](ibc/utils/oss_mp4_video_wrapper.py)

</details>



## Purpose and Scope

This document covers the data processing pipeline in the IBC system, focusing on how raw trajectory data is transformed, normalized, and prepared for training. The pipeline handles TFRecord dataset loading, observation and action normalization, and data transformation utilities that prepare collected trajectory data for use by IBC agents.

For information about data collection from oracle policies, see [Data Collection and Policy Evaluation](#5.2). For training orchestration that consumes this processed data, see [Training Pipeline](#2.3).

## Data Processing Flow

The data processing pipeline transforms raw trajectory data through several stages before it reaches the training agents:

```mermaid
flowchart TD
    A[Raw_TFRecord_Files] --> B[load_tfrecord_dataset_sequence]
    B --> C[filter_episodes]
    C --> D[drop_info_and_float_cast]
    D --> E[flatten_observation]
    E --> F[compute_dataset_statistics]
    F --> G[NormalizationInfo]
    G --> H[norm_train_data_fn]
    H --> I[Normalized_Training_Data]
    
    subgraph "Episode Processing"
        C
    end
    
    subgraph "Data Transformation"
        D
        E
    end
    
    subgraph "Statistics & Normalization"
        F
        G
        H
    end
    
    J[get_normalizers] --> F
    J --> G
    J --> H
```

**Data Processing Pipeline Flow**

Sources: [ibc/train/get_normalizers.py:1-106](), [data/dataset_test.py:23-24]()

## Normalization System

The core normalization system is implemented in `get_normalizers()` function, which computes dataset statistics and creates normalization layers for both observations and actions.

### Normalization Components

```mermaid
graph TD
    A[get_normalizers] --> B[statistics_dataset]
    B --> C[flatten_observation]
    B --> D[drop_info_and_float_cast]
    C --> E[compute_dataset_statistics]
    D --> E
    E --> F[obs_norm_layer]
    E --> G[act_norm_layer]
    E --> H[act_denorm_layer]
    E --> I[min_actions]
    E --> J[max_actions]
    
    F --> K[NormalizationInfo]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L[norm_train_data_fn]
    
    subgraph "Data Preprocessing"
        C
        D
    end
    
    subgraph "Statistics Computation"
        E
    end
    
    subgraph "Normalization Layers"
        F
        G
        H
    end
```

**Normalization System Architecture**

The `NormalizationInfo` namedtuple contains all normalization components:

| Component | Purpose |
|-----------|---------|
| `obs_norm_layer` | Normalizes observations during training |
| `act_norm_layer` | Normalizes actions during training |
| `act_denorm_layer` | Denormalizes actions for environment execution |
| `min_actions` | Minimum action values for clipping |
| `max_actions` | Maximum action values for clipping |

Sources: [ibc/train/get_normalizers.py:44-47](), [ibc/train/get_normalizers.py:50-105]()

### Configuration Options

The `get_normalizers()` function supports various configuration options:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `nested_obs` | `False` | Handle nested observation structures |
| `nested_actions` | `False` | Handle nested action structures |
| `num_batches` | `100` | Number of batches for statistics |
| `num_samples` | `None` | Alternative to num_batches |

For D4RL tasks, observation flattening is skipped and nested structures are preserved [ibc/train/get_normalizers.py:61-64]().

Sources: [ibc/train/get_normalizers.py:50-57]()

## Data Transformation Utilities

### Observation Processing

The pipeline includes several data transformation functions that prepare raw trajectory data:

```mermaid
graph LR
    A[Raw_Observations] --> B[flatten_observation]
    B --> C[Flattened_Observations]
    
    D[Raw_Sample] --> E[drop_info_and_float_cast]
    E --> F[Float32_Sample]
    
    G[Image_Data] --> H[convert_image_dtype]
    H --> I[Float32_Images]
    
    subgraph "Observation Flattening"
        B
    end
    
    subgraph "Type Conversion"
        E
        H
    end
```

**Data Transformation Functions**

#### Observation Flattening

The `flatten_observation()` function converts nested observation structures into flat tensors:

```python
def flatten_observation(sample, info):
  obs, action = sample
  flat_obs = tf.nest.flatten(obs)
  flat_obs = tf.concat(flat_obs, axis=-1)
  return (flat_obs, action), info
```

This is skipped for D4RL tasks which require nested observation structures [ibc/train/get_normalizers.py:61-64]().

#### Type Conversion and Image Processing

The `drop_info_and_float_cast()` function handles type conversion and image preprocessing:

- Converts all tensors to `tf.float32`
- Processes image data using `tf.image.convert_image_dtype()`
- Handles image keys defined in `constants.IMG_KEYS`

Sources: [ibc/train/get_normalizers.py:26-42](), [ibc/train/get_normalizers.py:33-41]()

## TFRecord Dataset Loading

The system loads trajectory data from TFRecord files using specialized functions that handle episode boundaries and sequence generation.

### Episode Filtering

```mermaid
graph TD
    A[Raw_Trajectory_Sequence] --> B[filter_episodes]
    B --> C{Check_Step_Types}
    C --> D[Find_Episode_Boundaries]
    D --> E[Replicate_Last_Episode]
    E --> F[Filtered_Trajectory]
    
    subgraph "Step Type Processing"
        G[StepType.FIRST] --> H[Episode_Start]
        I[StepType.MID] --> J[Episode_Middle]
        K[StepType.LAST] --> L[Episode_End]
    end
```

**Episode Filtering Process**

The `filter_episodes()` function ensures clean episode boundaries by:
- Detecting episode starts with `StepType.FIRST`
- Replicating the last complete episode to fill incomplete sequences
- Maintaining temporal consistency within episodes

### Sequence Loading

The `load_tfrecord_dataset_sequence()` function loads trajectory sequences from TFRecord shards:

- Handles multiple TFRecord shards
- Generates sequences of specified length (`seq_len`)
- Maintains episode boundaries within sequences
- Supports deterministic loading for reproducible results

Sources: [data/dataset_test.py:23-24](), [data/dataset_test.py:147-196]()

## Training Data Normalization Function

The pipeline produces a `norm_train_data_fn` that applies normalization during training:

```mermaid
graph LR
    A[Raw_Obs_Act_Pair] --> B[norm_train_data_fn]
    B --> C[Image_Conversion]
    C --> D[obs_norm_layer]
    B --> E[act_norm_layer]
    D --> F[Normalized_Observations]
    E --> G[Normalized_Actions]
    F --> H[Training_Ready_Data]
    G --> H
    
    subgraph "Normalization Application"
        C
        D
        E
    end
```

**Training Data Normalization Function**

The function handles:
- Image dtype conversion for image observations
- Application of observation normalization layers
- Application of action normalization layers  
- Support for both flat and nested data structures using `nest_map.NestMap`

Sources: [ibc/train/get_normalizers.py:85-98]()

## Integration with Training System

The normalization system integrates with the broader training pipeline:

| Component | Role |
|-----------|------|
| `get_normalizers()` | Main entry point called during training setup |
| `NormalizationInfo` | Contains all normalization components |
| `norm_train_data_fn` | Applied to training data via `tf.data.map()` |
| Statistics computation | Uses subset of training data for efficiency |

The system supports both traditional IBC environments and D4RL benchmark tasks with appropriate handling for nested vs. flat data structures.

Sources: [ibc/train/get_normalizers.py:50-105]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/train/get_normalizers.py](ibc/train/get_normalizers.py)
- [ibc/utils/oss_mp4_video_wrapper.py](ibc/utils/oss_mp4_video_wrapper.py)

</details>



This page documents the supporting utilities that enable video recording, data preprocessing, visualization, and testing within the IBC codebase. These tools provide essential infrastructure for training data collection, policy evaluation recording, and development workflows.

For information about the core training pipeline that these utilities support, see [Training Pipeline](#2.3). For details about data collection and policy evaluation, see [Data Collection and Policy Evaluation](#5.2).

## Video Recording System

The IBC codebase includes a comprehensive video recording system built around OpenCV that enables recording policy rollouts and environment interactions. This system is essential for visualizing trained policies and debugging training behavior.

### Video Recording Architecture

```mermaid
graph TB
    subgraph "Environment Integration"
        A[env] --> B["Mp4VideoWrapper"]
        B --> C["env.reset()"]
        B --> D["env.step(action)"]
        B --> E["env.render()"]
    end
    
    subgraph "Video Recording Core"
        B --> F["OssMp4VideoRecorder"]
        F --> G["cv2.VideoWriter"]
        F --> H["add_frame()"]
        F --> I["end_video()"]
    end
    
    subgraph "Configuration"
        J["frame_rate"] --> F
        K["frame_interval"] --> B
        L["video_filepath"] --> F
    end
    
    subgraph "Output"
        G --> M["MP4 Video Files"]
        I --> N["Video Recording Complete"]
    end
```

The `Mp4VideoWrapper` class [ibc/utils/oss_mp4_video_wrapper.py:22-58]() serves as an environment wrapper that intercepts environment interactions and captures frames at specified intervals. The wrapper maintains the standard environment interface while adding video recording capabilities.

Key features of the video recording system:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Mp4VideoWrapper` | Environment wrapper for video capture | `reset()`, `step()`, `close()` |
| `OssMp4VideoRecorder` | Core video recording implementation | `add_frame()`, `end_video()` |
| Frame processing | Handles codec requirements | RGB to BGR conversion, even dimensions |

### Video Recording Workflow

```mermaid
sequenceDiagram
    participant E as "Environment"
    participant W as "Mp4VideoWrapper"
    participant R as "OssMp4VideoRecorder"
    participant CV as "cv2.VideoWriter"
    
    Note over W: "Initialize with frame_rate, frame_interval, filepath"
    W->>R: "Create OssMp4VideoRecorder"
    
    W->>E: "reset()"
    E->>W: "time_step"
    W->>E: "render()"
    E->>W: "frame"
    W->>R: "add_frame(frame)"
    
    loop "For each step"
        W->>E: "step(action)"
        E->>W: "time_step"
        alt "frame_interval reached"
            W->>E: "render()"
            E->>W: "frame"
            W->>R: "add_frame(frame)"
            R->>CV: "write(processed_frame)"
        end
    end
    
    W->>R: "end_video()"
    R->>CV: "release()"
```

The video recording system handles several technical details automatically:
- **Frame dimension adjustment**: Ensures even width/height for codec compatibility [ibc/utils/oss_mp4_video_wrapper.py:84-91]()
- **Color space conversion**: Converts RGB frames to BGR for OpenCV [ibc/utils/oss_mp4_video_wrapper.py:97]()
- **Buffering**: Uses frame buffering to avoid writing incomplete videos [ibc/utils/oss_mp4_video_wrapper.py:70,98-100]()

Sources: [ibc/utils/oss_mp4_video_wrapper.py:1-105]()

## Data Processing and Normalization

The data processing utilities handle the critical task of normalizing observations and actions for training. The normalization system ensures that neural networks receive properly scaled inputs and that actions are appropriately bounded.

### Normalization Pipeline

```mermaid
graph LR
    subgraph "Raw Data Processing"
        A["train_data"] --> B["flatten_observation()"]
        B --> C["drop_info_and_float_cast()"]
    end
    
    subgraph "Statistics Computation"
        C --> D["stats.compute_dataset_statistics()"]
        D --> E["obs_norm_layer"]
        D --> F["act_norm_layer"]
        D --> G["act_denorm_layer"]
        D --> H["min_actions/max_actions"]
    end
    
    subgraph "Training Data Normalization"
        I["norm_train_data_fn()"] --> J["normalized_obs"]
        I --> K["normalized_act"]
        E --> I
        F --> I
    end
    
    subgraph "Output Structure"
        L["NormalizationInfo"] --> M["obs_norm_layer"]
        L --> N["act_norm_layer"]
        L --> O["act_denorm_layer"]
        L --> P["min_actions"]
        L --> Q["max_actions"]
    end
```

### Core Normalization Functions

The normalization system provides several key functions:

| Function | Purpose | Input/Output |
|----------|---------|--------------|
| `get_normalizers()` | Main entry point for creating normalization layers | Returns `NormalizationInfo` and `norm_train_data_fn` |
| `flatten_observation()` | Flattens nested observation structures | `(obs, action)` → `(flat_obs, action)` |
| `drop_info_and_float_cast()` | Converts data types and handles images | Casts all data to `tf.float32` |

The `get_normalizers()` function [ibc/train/get_normalizers.py:50-105]() serves as the main interface for creating normalization infrastructure. It processes training data to compute statistics and creates TensorFlow layers for normalizing observations and actions during training.

### Data Type Handling

```mermaid
graph TB
    subgraph "Image Data Processing"
        A["Raw Images"] --> B["IMG_KEYS Check"]
        B --> C["tf.image.convert_image_dtype()"]
        C --> D["tf.float32 Images"]
    end
    
    subgraph "Observation Flattening"
        E["Nested Observations"] --> F["tf.nest.flatten()"]
        F --> G["tf.concat()"]
        G --> H["Flat Observations"]
    end
    
    subgraph "Type Conversion"
        I["Mixed Types"] --> J["tf.cast()"]
        J --> K["tf.float32 Data"]
    end
    
    subgraph "Environment-Specific Processing"
        L["env_name"] --> M{"D4RL_TASKS?"}
        M -->|No| N["Apply flatten_observation"]
        M -->|Yes| O["Keep nested structure"]
    end
```

The system handles different data types and environment configurations:
- **Image handling**: Automatically detects and converts image data using `constants.IMG_KEYS` [ibc/train/get_normalizers.py:36-39]()
- **Environment-specific processing**: Special handling for D4RL tasks that require nested observations [ibc/train/get_normalizers.py:61-64]()
- **Flexible batching**: Supports both `num_batches` and `num_samples` parameters for statistics computation [ibc/train/get_normalizers.py:70-73]()

The `NormalizationInfo` namedtuple [ibc/train/get_normalizers.py:44-47]() provides a structured way to pass normalization components between training functions, ensuring consistent data processing throughout the pipeline.

Sources: [ibc/train/get_normalizers.py:1-106]()

## Testing and Development Tools

The IBC codebase includes a comprehensive testing framework to ensure code quality and prevent regressions. The testing system is designed to work with the modular architecture of the codebase.

### Testing Framework Structure

```mermaid
graph TB
    subgraph "Test Execution"
        A["run_tests.sh"] --> B["Automated Test Runner"]
        B --> C["Unit Tests"]
        B --> D["Integration Tests"]
        B --> E["Agent Tests"]
    end
    
    subgraph "Test Categories"
        C --> F["ImplicitBCAgent Tests"]
        C --> G["MseBehavioralCloningAgent Tests"]
        C --> H["MdnBehavioralCloningAgent Tests"]
        D --> I["Environment Integration"]
        D --> J["Policy Evaluation Tests"]
        E --> K["Training Pipeline Tests"]
    end
    
    subgraph "Test Infrastructure"
        L["Test Data"] --> M["Mock Environments"]
        L --> N["Sample Datasets"]
        O["Test Configurations"] --> P["Minimal gin configs"]
        O --> Q["Test parameters"]
    end
```

The testing framework validates core components of the IBC system including agents, policies, environments, and training pipelines. For detailed information about the testing framework and contribution guidelines, see [Testing Framework](#6.2).

### Utility Integration Points

The utilities documented in this page integrate with the broader IBC system at several key points:

```mermaid
graph LR
    subgraph "Training Pipeline Integration"
        A["train_eval.py"] --> B["get_normalizers()"]
        A --> C["Mp4VideoWrapper"]
        B --> D["Normalized Training Data"]
        C --> E["Policy Videos"]
    end
    
    subgraph "Policy Evaluation Integration"
        F["policy_eval.py"] --> G["Video Recording"]
        F --> H["Data Collection"]
        G --> I["Evaluation Videos"]
        H --> J["Training Datasets"]
    end
    
    subgraph "Configuration Integration"
        K["Gin Configs"] --> L["Normalization Parameters"]
        K --> M["Video Recording Settings"]
        L --> N["nested_obs, nested_actions"]
        M --> O["frame_rate, frame_interval"]
    end
```

These utilities provide essential infrastructure that enables the core IBC algorithms to operate effectively while providing visibility into training progress and policy behavior through video recordings and proper data preprocessing.

Sources: Based on system architecture from overall codebase structure and integration patterns observed in [ibc/utils/oss_mp4_video_wrapper.py:1-105](), [ibc/train/get_normalizers.py:1-106]()

---

# Page: Video Recording and Visualization

# Video Recording and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/train/get_normalizers.py](ibc/train/get_normalizers.py)
- [ibc/utils/oss_mp4_video_wrapper.py](ibc/utils/oss_mp4_video_wrapper.py)

</details>



This document covers the video recording and visualization utilities in the IBC codebase, specifically the MP4 video wrapper system for recording policy rollouts during training and evaluation. For information about data visualization and processing during training, see [Data Processing Pipeline](#5.3). For environment-specific visualization tools, see [Particle Environment](#3.2).

## Purpose and Scope

The video recording system provides automated capture of environment interactions as MP4 videos during policy evaluation and training. The primary component is an OpenCV-based video wrapper that records frames from environment rendering at configurable intervals. This system is essential for:

- Visualizing policy behavior during evaluation
- Creating training progress videos 
- Debugging environment interactions
- Generating demonstration videos for research purposes

## MP4 Video Recording Architecture

The video recording system is built around environment wrappers that intercept environment interactions and capture rendered frames.

### Video Recording Flow

```mermaid
flowchart TD
    A["Environment.reset()"] --> B["Mp4VideoWrapper.reset()"]
    B --> C["Environment.render()"]
    C --> D["OssMp4VideoRecorder.add_frame()"]
    D --> E["Frame Processing"]
    E --> F["Buffer Management"]
    
    G["Environment.step(action)"] --> H["Mp4VideoWrapper.step()"]
    H --> I{"Frame Interval Check"}
    I -->|"Every N steps"| C
    I -->|"Skip frame"| J["Continue Episode"]
    
    K["Episode End"] --> L["Mp4VideoWrapper.close()"]
    L --> M["OssMp4VideoRecorder.end_video()"]
    M --> N["Write MP4 File"]
    
    subgraph "Frame Processing Pipeline"
        E --> E1["Resize to Even Dimensions"]
        E1 --> E2["RGB to BGR Conversion"]
        E2 --> E3["OpenCV VideoWriter"]
    end
```

Sources: [ibc/utils/oss_mp4_video_wrapper.py:22-105]()

### Class Architecture

```mermaid
classDiagram
    class Mp4VideoWrapper {
        -_video_recorder: OssMp4VideoRecorder
        -env: Environment
        -_frame_interval: int
        +reset() TimeStep
        +step(action) TimeStep
        +close() void
        -_add_frame() void
    }
    
    class OssMp4VideoRecorder {
        -filepath: str
        -frame_rate: int
        -vid_writer: cv2.VideoWriter
        -last_frame: ndarray
        +init_vid_writer(width, height) void
        +add_frame(frame) void
        +end_video() void
    }
    
    class Environment {
        +reset() TimeStep
        +step(action) TimeStep
        +render() ndarray
    }
    
    Mp4VideoWrapper --> OssMp4VideoRecorder
    Mp4VideoWrapper --> Environment
    OssMp4VideoRecorder --> "cv2.VideoWriter"
```

Sources: [ibc/utils/oss_mp4_video_wrapper.py:22-61](), [ibc/utils/oss_mp4_video_wrapper.py:60-105]()

## Key Components

### Mp4VideoWrapper Class

The `Mp4VideoWrapper` class serves as an environment wrapper that intercepts environment interactions to record video frames.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| **Initialization** | Sets up video recorder with frame rate and output path | `__init__(env, frame_rate, frame_interval, video_filepath)` |
| **Episode Management** | Handles episode resets and frame capture timing | `reset()`, `step(action)` |
| **Frame Capture** | Captures frames at specified intervals | `_add_frame()` |
| **Cleanup** | Finalizes video file and releases resources | `close()` |

**Frame Interval Logic**: The wrapper captures frames every `_frame_interval` steps, controlled by the condition `not self.env.episode_steps % self._frame_interval` [ibc/utils/oss_mp4_video_wrapper.py:44]().

Sources: [ibc/utils/oss_mp4_video_wrapper.py:22-58]()

### OssMp4VideoRecorder Class

The `OssMp4VideoRecorder` handles the low-level video file creation and frame writing using OpenCV.

**Key Features:**
- **Automatic Directory Creation**: Creates output directories if they don't exist [ibc/utils/oss_mp4_video_wrapper.py:67-69]()
- **Frame Dimension Handling**: Ensures even width/height dimensions to avoid codec issues [ibc/utils/oss_mp4_video_wrapper.py:84-91]()
- **Color Space Conversion**: Converts RGB frames to BGR for OpenCV compatibility [ibc/utils/oss_mp4_video_wrapper.py:97]()
- **Frame Buffering**: Uses a single frame buffer to prevent writing the final incomplete frame [ibc/utils/oss_mp4_video_wrapper.py:70](), [ibc/utils/oss_mp4_video_wrapper.py:98-100]()

**Video Codec Configuration:**
- Uses MP4V codec via `cv2.VideoWriter_fourcc(*"mp4v")` [ibc/utils/oss_mp4_video_wrapper.py:73]()
- Configurable frame rate specified during initialization
- Lazy initialization of video writer based on first frame dimensions [ibc/utils/oss_mp4_video_wrapper.py:93-94]()

Sources: [ibc/utils/oss_mp4_video_wrapper.py:60-105]()

## Integration with Training Pipeline

### Environment Wrapper Integration

The video recording system integrates seamlessly with the existing environment infrastructure through the wrapper pattern:

```mermaid
flowchart LR
    A["Policy"] --> B["Mp4VideoWrapper"]
    B --> C["Base Environment"]
    C --> D["PyBullet/Gym Environment"]
    
    B --> E["Video File Output"]
    C --> F["Environment Observations"]
    
    subgraph "Recording Process"
        G["render()"] --> H["Frame Capture"]
        H --> I["OpenCV Processing"]
        I --> J["MP4 File"]
    end
    
    B --> G
```

**Usage Pattern**: The wrapper is typically applied during policy evaluation phases where visual documentation of policy performance is needed. The wrapper maintains the same interface as the base environment, making it a drop-in replacement.

Sources: [ibc/utils/oss_mp4_video_wrapper.py:25-47]()

### Data Processing Context

While not directly part of the video system, the `get_normalizers.py` file shows how image data is processed in the training pipeline, with special handling for image keys defined in `constants.IMG_KEYS` [ibc/train/get_normalizers.py:36-40](), [ibc/train/get_normalizers.py:87-90](). This indicates the system can handle both state-based and pixel-based observations for video recording.

Sources: [ibc/train/get_normalizers.py:36-40](), [ibc/train/get_normalizers.py:87-90]()

## Configuration Parameters

| Parameter | Type | Purpose | Default Location |
|-----------|------|---------|-----------------|
| `frame_rate` | int | Video playback frame rate (FPS) | Constructor parameter |
| `frame_interval` | int | Steps between captured frames | Constructor parameter |
| `video_filepath` | str | Output MP4 file path | Constructor parameter |
| `fourcc` | str | Video codec identifier | `"mp4v"` |

**Frame Rate vs Frame Interval**: 
- `frame_rate` controls playback speed of the final video
- `frame_interval` controls sampling density during recording
- Higher `frame_interval` values create shorter videos with less detail
- Lower `frame_rate` values create slower-motion playback

Sources: [ibc/utils/oss_mp4_video_wrapper.py:25-29](), [ibc/utils/oss_mp4_video_wrapper.py:73]()

## Technical Implementation Details

### Frame Processing Pipeline

The video recording system handles several technical challenges:

1. **Dimension Compatibility**: Ensures frame dimensions are even numbers to prevent codec encoding issues [ibc/utils/oss_mp4_video_wrapper.py:84-91]()
2. **Color Space Management**: Converts RGB frames from environment rendering to BGR format expected by OpenCV [ibc/utils/oss_mp4_video_wrapper.py:97]()
3. **Resource Management**: Properly releases OpenCV video writer resources through the `close()` method [ibc/utils/oss_mp4_video_wrapper.py:49-53]()
4. **One-time Use Pattern**: Prevents reuse of closed video recorders to avoid state corruption [ibc/utils/oss_mp4_video_wrapper.py:50-51]()

### Error Handling

The system includes basic error handling for common issues:
- Directory creation for output paths [ibc/utils/oss_mp4_video_wrapper.py:67-69]()
- Validation that video recorder hasn't been closed [ibc/utils/oss_mp4_video_wrapper.py:50-51]()
- Graceful handling of frame dimension adjustments [ibc/utils/oss_mp4_video_wrapper.py:86-91]()

Sources: [ibc/utils/oss_mp4_video_wrapper.py:84-105]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [run_tests.sh](run_tests.sh)

</details>



## Purpose and Scope

This document covers the automated testing infrastructure for the IBC codebase, including test discovery, execution, and integration with the development workflow. The testing framework ensures code quality through automated unit tests and provides clear guidelines for contributors.

For information about setting up the development environment, see [Getting Started](#8.1). For general contribution guidelines beyond testing, see [Contributing and Testing](#8.2).

## Test Discovery and Organization

The IBC testing framework uses a simple file-based discovery mechanism that automatically finds and executes all Python test files in the repository.

### Test File Naming Convention

Test files must follow the naming pattern `*_test.py` to be automatically discovered by the test runner. The test discovery logic in [run_tests.sh:31]() uses the `find` command to locate all files matching this pattern:

```bash
readonly test_files=$(find "${ibc_dir}" -name "*_test.py")
```

### Test File Structure

```mermaid
graph TD
    A["ibc/ (Repository Root)"] --> B["*_test.py files"]
    A --> C["Subdirectories"]
    C --> D["*_test.py files"]
    
    B --> E["Test Discovery"]
    D --> E
    E --> F["run_tests.sh execution"]
    
    F --> G["Python test execution"]
    F --> H["PYTHONPATH setup"]
    F --> I["Error handling"]
```

**Test File Discovery and Organization**

*Sources: [run_tests.sh:31]()*

## Test Execution System

### Running Tests with run_tests.sh

The primary entry point for running tests is the [run_tests.sh]() script, which provides a comprehensive test execution environment with proper setup and error handling.

#### Core Execution Flow

```mermaid
flowchart TD
    A["run_tests.sh"] --> B["Set up environment variables"]
    B --> C["Find test files (*_test.py)"]
    C --> D["For each test file"]
    D --> E["Change to outer directory"]
    E --> F["Set PYTHONPATH"]
    F --> G["Execute python3 test_file"]
    G --> H{"Test passed?"}
    H -->|Yes| I["Continue to next test"]
    H -->|No| J["Exit with error"]
    I --> K{"More tests?"}
    K -->|Yes| D
    K -->|No| L["All tests passed!"]
```

**Test Execution Workflow**

*Sources: [run_tests.sh:20-43]()*

#### Environment Setup

The test runner configures the Python environment correctly by:

1. **Directory Management**: Changes to the outer directory before running tests [run_tests.sh:41]()
2. **PYTHONPATH Configuration**: Adds the outer directory to PYTHONPATH [run_tests.sh:29-30]()
3. **Logging Configuration**: Enables verbose logging with `--alsologtostderr` [run_tests.sh:42]()

| Environment Variable | Purpose | Configuration |
|---------------------|---------|---------------|
| `PYTHONPATH` | Module discovery | `${current_python_path}:${outer_dir}` |
| Working Directory | Test execution context | `${outer_dir}` |
| Python Interpreter | Test runner | `python3` |

#### Error Handling

The test framework includes robust error handling through the `RUN_TEST_SAFE` function [run_tests.sh:20-23]():

```bash
RUN_TEST_SAFE () {
  echo "$1"
  eval "$1" || { echo "ERROR: '$1' failed!" ; exit 1 ; }
}
```

This ensures that:
- Each test command is logged before execution
- Test failures immediately halt the entire test suite
- Clear error messages are displayed for failed tests

*Sources: [run_tests.sh:20-23, run_tests.sh:36-43]()*

## Integration with Development Workflow

### Code Review Requirements

The testing framework integrates with the contribution process outlined in [CONTRIBUTING.md](). All code changes must pass the automated test suite before being accepted.

```mermaid
graph LR
    A["Code Changes"] --> B["Local Testing"]
    B --> C["run_tests.sh"]
    C --> D{"All tests pass?"}
    D -->|No| E["Fix issues"]
    E --> B
    D -->|Yes| F["Submit Pull Request"]
    F --> G["Code Review"]
    G --> H["Reviewer runs tests"]
    H --> I{"Tests pass in review?"}
    I -->|No| J["Request changes"]
    J --> A
    I -->|Yes| K["Merge approved"]
```

**Testing Integration in Development Workflow**

*Sources: [CONTRIBUTING.md:19-24]()*

### Contribution Prerequisites

Before submitting code changes, contributors must:

1. **Sign CLA**: Complete the Contributor License Agreement [CONTRIBUTING.md:6-17]()
2. **Run Tests Locally**: Execute `run_tests.sh` to ensure all tests pass
3. **Follow Review Process**: Submit changes through GitHub pull requests [CONTRIBUTING.md:19-24]()
4. **Adhere to Guidelines**: Follow Google's Open Source Community Guidelines [CONTRIBUTING.md:28-29]()

### Test Execution Commands

| Command | Purpose | Usage |
|---------|---------|-------|
| `./run_tests.sh` | Run all tests | Primary test execution |
| `python3 specific_test.py` | Run single test | Debugging specific issues |
| `find . -name "*_test.py"` | List test files | Test discovery verification |

## Test Framework Architecture

### Core Components

```mermaid
graph TB
    subgraph "Test Framework Components"
        A["run_tests.sh"]
        B["RUN_TEST_SAFE function"]
        C["Test discovery logic"]
        D["Environment setup"]
    end
    
    subgraph "Test Files"
        E["*_test.py files"]
        F["Unit tests"]
        G["Integration tests"]
    end
    
    subgraph "Development Process"
        H["CONTRIBUTING.md"]
        I["Code review process"]
        J["Quality gates"]
    end
    
    A --> B
    A --> C
    A --> D
    C --> E
    E --> F
    E --> G
    A --> I
    H --> I
    I --> J
```

**Complete Testing Framework Architecture**

The testing framework consists of:

- **Test Runner**: [run_tests.sh]() provides the main execution environment
- **Discovery Mechanism**: Automatic detection of `*_test.py` files
- **Environment Management**: PYTHONPATH and directory setup
- **Error Handling**: Immediate failure on test errors
- **Integration**: Seamless connection to contribution workflow

*Sources: [run_tests.sh:1-50](), [CONTRIBUTING.md:1-30]()*

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/d4rl/mlp_ebm_langevin_best.gin](ibc/configs/d4rl/mlp_ebm_langevin_best.gin)
- [ibc/configs/pushing_states/mlp_ebm.gin](ibc/configs/pushing_states/mlp_ebm.gin)
- [ibc/configs/pushing_states/mlp_ebm_best.gin](ibc/configs/pushing_states/mlp_ebm_best.gin)

</details>



This document covers advanced configuration patterns, optimization techniques, and specialized use cases for the IBC system. It focuses on performance tuning, memory optimization, and domain-specific configurations that extend beyond the basic setup described in the core system documentation.

For basic training and evaluation procedures, see [Training and Evaluation](#5). For foundational configuration concepts, see [Configuration System](#4).

## Advanced MCMC Sampling Strategies

The IBC system supports multiple Monte Carlo Markov Chain (MCMC) sampling strategies that can be configured for different performance and quality trade-offs. The choice between Langevin dynamics and Derivative-Free Optimization (DFO) significantly impacts both training efficiency and final policy performance.

### Langevin vs DFO Configuration

```mermaid
graph TB
    subgraph "MCMC Strategy Selection"
        A[IbcPolicy] --> B{"Sampling Strategy"}
        B --> C["Langevin Dynamics"]
        B --> D["Derivative-Free Optimization"]
        
        C --> E["use_langevin = True"]
        C --> F["use_dfo = False"]
        C --> G["inference_langevin_noise_scale"]
        C --> H["sampler_stepsize_init"]
        
        D --> I["use_langevin = False"]
        D --> J["use_dfo = True"]
        D --> K["num_action_samples"]
        
        E --> L["grad_penalty configuration"]
        F --> L
        G --> M["noise_scale parameter"]
        H --> N["delta_action_clip"]
    end
    
    subgraph "Training Configuration"
        O["ImplicitBCAgent"] --> P["fraction_langevin_samples"]
        O --> Q["run_full_chain_under_gradient"]
        O --> R["add_grad_penalty"]
        
        P --> S["Memory vs Quality Trade-off"]
        Q --> T["Gradient Flow Control"]
        R --> U["Regularization Strength"]
    end
```

**Langevin Configuration Pattern:**
- Enables gradient-based action refinement during inference
- Requires gradient penalty for training stability
- Higher memory usage but better action quality

**DFO Configuration Pattern:**
- Uses sampling-based optimization without gradients
- Lower memory footprint
- Faster inference but potentially lower action quality

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:36-64](), [ibc/configs/pushing_states/mlp_ebm.gin:45-50]()

## Memory Optimization Techniques

The IBC system provides several configuration options to manage memory usage, particularly important for large-scale training and complex environments.

### Gradient Penalty Optimization

```mermaid
graph TB
    subgraph "Memory Management"
        A["grad_penalty.only_apply_final_grad_penalty"] --> B["Selective Penalty Application"]
        B --> C["Reduced Memory Footprint"]
        B --> D["Potential Quality Trade-off"]
        
        E["ImplicitBCAgent.run_full_chain_under_gradient"] --> F["Complete Chain Gradients"]
        F --> G["Higher Memory Usage"]
        F --> H["Better Training Signal"]
        
        I["ImplicitBCAgent.fraction_langevin_samples"] --> J["Sample Fraction Control"]
        J --> K["0.0 = No Langevin"]
        J --> L["1.0 = Full Langevin"]
        
        M["IbcPolicy.num_action_samples"] --> N["Inference Sample Count"]
        N --> O["Memory vs Quality Balance"]
    end
    
    subgraph "Configuration Examples"
        P["D4RL: only_apply_final_grad_penalty = True"] --> Q["OOM Prevention"]
        R["Pushing: fraction_langevin_samples = 0.0"] --> S["DFO-only Training"]
        T["High Performance: num_action_samples = 16384"] --> U["Quality Emphasis"]
    end
```

Key memory optimization patterns:

| Configuration | Memory Impact | Quality Impact | Use Case |
|---------------|---------------|----------------|----------|
| `only_apply_final_grad_penalty = True` | Lower | Slight decrease | Large models/D4RL |
| `fraction_langevin_samples = 0.0` | Lowest | Moderate decrease | Resource-constrained |
| `run_full_chain_under_gradient = False` | Lower | Decrease | Memory-limited training |

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:52-57](), [ibc/configs/pushing_states/mlp_ebm.gin:48]()

## Network Architecture Optimization

Advanced network configurations can significantly impact both training stability and final performance. The system supports sophisticated architecture patterns for different environment types.

### Architecture Configuration Patterns

```mermaid
graph TB
    subgraph "MLPEBM Architecture"
        A["MLPEBM.layers"] --> B["ResNetPreActivation"]
        A --> C["Standard MLP"]
        
        B --> D["ResNetLayer.normalizer"]
        D --> E["None (No Normalization)"]
        D --> F["BatchNorm/LayerNorm"]
        
        G["MLPEBM.width"] --> H["Network Width"]
        I["MLPEBM.depth"] --> J["Network Depth"]
        K["MLPEBM.dense_layer_type"] --> L["spectral_norm"]
        K --> M["standard"]
        
        H --> N["128 (Pushing)"]
        H --> O["512 (D4RL)"]
        J --> P["8-16 (Pushing)"]
        J --> Q["8 (D4RL)"]
    end
    
    subgraph "Environment-Specific Tuning"
        R["Pushing States"] --> S["width=128, depth=8-16"]
        T["D4RL Tasks"] --> U["width=512, depth=8"]
        V["Complex Manipulation"] --> W["spectral_norm layers"]
        
        S --> X["Moderate capacity"]
        U --> Y["High capacity"]
        W --> Z["Training stability"]
    end
```

**Key Architecture Decisions:**

1. **ResNet vs Standard MLP**: ResNet layers with pre-activation improve gradient flow for deeper networks
2. **Spectral Normalization**: Essential for EBM training stability, particularly in D4RL environments
3. **No Normalization**: Often works better than batch/layer norm for EBMs
4. **Width/Depth Trade-offs**: Pushing tasks benefit from deeper networks, D4RL from wider networks

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:42-49](), [ibc/configs/pushing_states/mlp_ebm_best.gin:37-41]()

## Environment-Specific Optimization Patterns

Different environments require specialized configuration patterns to achieve optimal performance.

### Domain-Specific Configuration Matrix

```mermaid
graph TB
    subgraph "Pushing Tasks Configuration"
        A["nested_obs = True"] --> B["Structured Observations"]
        C["sequence_length = 2"] --> D["Temporal Context"]
        E["num_counter_examples = 256"] --> F["Moderate Negative Sampling"]
        G["goal_tolerance = 0.02"] --> H["Precise Success Criteria"]
        
        I["use_dfo = True"] --> J["Gradient-free Inference"]
        K["num_action_samples = 16384"] --> L["High Sample Count"]
    end
    
    subgraph "D4RL Configuration"
        M["nested_obs = False"] --> N["Flat Observations"]
        O["sequence_length = 1"] --> P["Single-step Context"]
        Q["num_counter_examples = 8"] --> R["Efficient Negative Sampling"]
        S["use_sqrt_std = True"] --> T["Stabilized Normalization"]
        
        U["use_langevin = True"] --> V["Gradient-based Inference"]
        W["optimize_again = True"] --> X["Multi-stage Optimization"]
    end
    
    subgraph "Performance Characteristics"
        B --> Y["Handles Complex State"]
        D --> Z["Motion Planning"]
        J --> AA["Stable Training"]
        
        N --> BB["Standard RL Format"]
        P --> CC["Single Decision"]
        V --> DD["High-quality Actions"]
    end
```

### Configuration Parameter Relationships

| Environment | Key Parameters | Rationale |
|-------------|----------------|-----------|
| **Pushing States** | `nested_obs=True`, `use_dfo=True` | Complex observations, stable inference |
| **D4RL** | `use_langevin=True`, `optimize_again=True` | High-dimensional actions, quality priority |
| **Particle** | Lower `num_counter_examples` | Simple dynamics, efficient training |

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:32-38](), [ibc/configs/pushing_states/mlp_ebm_best.gin:33-49]()

## Advanced Training Hyperparameter Tuning

Fine-tuning training hyperparameters requires understanding the interaction between different configuration options and their impact on training dynamics.

### Learning Rate and Batch Size Relationships

```mermaid
graph TB
    subgraph "Training Scale Configuration"
        A["train_eval.batch_size"] --> B["512 (Standard)"]
        A --> C["1024+ (Large Scale)"]
        
        D["train_eval.learning_rate"] --> E["1e-3 (Pushing)"]
        D --> F["5e-4 (D4RL)"]
        
        G["train_eval.num_iterations"] --> H["50k-100k (Standard)"]
        G --> I["200k+ (Complex Tasks)"]
        
        B --> J["Memory Efficient"]
        C --> K["Faster Convergence"]
        E --> L["Stable for Simple Tasks"]
        F --> M["Conservative for Complex"]
    end
    
    subgraph "Evaluation Configuration"
        N["train_eval.eval_interval"] --> O["5000 (Standard)"]
        P["train_eval.eval_episodes"] --> Q["20-100 (Task Dependent)"]
        R["train_eval.replay_capacity"] --> S["10000 (Standard)"]
        
        O --> T["Regular Monitoring"]
        Q --> U["Statistical Significance"]
        S --> V["Data Efficiency"]
    end
```

**Advanced Tuning Guidelines:**

1. **Batch Size Scaling**: Larger batches enable higher learning rates but require more memory
2. **Iteration Scheduling**: Complex manipulation tasks often need 100k+ iterations
3. **Evaluation Frequency**: Balance monitoring cost with training speed
4. **Replay Capacity**: Generally 10k samples sufficient for most tasks

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:19-28](), [ibc/configs/pushing_states/mlp_ebm_best.gin:19-27]()

## Troubleshooting Common Configuration Issues

Advanced users often encounter specific configuration challenges that require systematic debugging approaches.

### Memory and Performance Debugging

Common issues and their configuration-based solutions:

| Issue | Symptom | Configuration Fix |
|-------|---------|-------------------|
| **OOM during training** | CUDA out of memory | `only_apply_final_grad_penalty = True` |
| **Slow inference** | High action sampling time | Reduce `num_action_samples` |
| **Poor action quality** | Low success rates | Enable Langevin with `use_langevin = True` |
| **Training instability** | Loss divergence | Add `spectral_norm` layers |
| **Convergence issues** | Plateau in performance | Increase network `depth` or `width` |

### Configuration Validation Patterns

Critical configuration combinations to validate:

- If `use_langevin = True`, ensure `add_grad_penalty = True` for stability
- If `only_apply_final_grad_penalty = True`, monitor for quality degradation
- For high-dimensional action spaces, prefer `use_langevin = True`
- For resource-constrained environments, use `fraction_langevin_samples = 0.0`

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:53-56](), [ibc/configs/pushing_states/mlp_ebm.gin:45-50]()

---

# Page: D4RL Integration

# D4RL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/d4rl/mlp_ebm_langevin_best.gin](ibc/configs/d4rl/mlp_ebm_langevin_best.gin)

</details>



## Purpose and Scope

This document covers the integration of the IBC system with D4RL (Datasets for Deep Data-Driven Reinforcement Learning) benchmark environments. D4RL provides standardized offline datasets for continuous control tasks, allowing IBC to be evaluated on established benchmarks for offline reinforcement learning.

For information about other environment types, see [Block Pushing Environments](#3.1) and [Particle Environment](#3.2). For general configuration patterns, see [Task-Specific Configurations](#4.2).

## D4RL Environment Integration

D4RL integration in IBC enables training on standardized offline datasets from continuous control environments. Unlike the custom environments (particle navigation and block pushing), D4RL provides pre-collected datasets from environments like locomotion and manipulation tasks.

### D4RL Configuration Architecture

```mermaid
graph TB
    subgraph "D4RL Integration Layer"
        A["mlp_ebm_langevin_best.gin"]
        B["D4RL Environment Wrapper"]
        C["Dataset Loader"]
    end
    
    subgraph "Core IBC Components"
        D["ImplicitBCAgent"]
        E["MLPEBM Network"]
        F["IbcPolicy"]
        G["Langevin Sampling"]
    end
    
    subgraph "D4RL Specific Settings"
        H["nested_obs = False"]
        I["min_max_actions = True"]
        J["use_sqrt_std = True"]
        K["uniform_boundary_buffer = 0.05"]
    end
    
    A --> D
    A --> E
    A --> F
    B --> C
    C --> H
    C --> I
    C --> J
    D --> G
    
    H --> E
    I --> E
    J --> E
    K --> F
```

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:1-65]()

### Key Configuration Parameters

The D4RL integration uses specific parameter settings optimized for continuous control benchmark tasks:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `train_eval.network` | `'MLPEBM'` | Uses MLP-based Energy-Based Model |
| `train_eval.loss_type` | `'ebm'` | Trains using EBM loss with contrastive learning |
| `ImplicitBCAgent.num_counter_examples` | `8` | Number of negative samples for contrastive loss |
| `train_eval.batch_size` | `512` | Large batch size for stable EBM training |
| `IbcPolicy.num_action_samples` | `512` | High resolution action sampling |

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:16-30]()

## Data Processing for D4RL

D4RL datasets require specific preprocessing different from custom IBC environments:

### Data Normalization Configuration

```mermaid
graph LR
    subgraph "D4RL Data Processing"
        A["get_normalizers.nested_obs = False"]
        B["compute_dataset_statistics.min_max_actions = True"]
        C["compute_dataset_statistics.use_sqrt_std = True"]
        D["train_eval.uniform_boundary_buffer = 0.05"]
    end
    
    subgraph "Processing Functions"
        E["get_normalizers()"]
        F["compute_dataset_statistics()"]
        G["Action Normalization"]
    end
    
    A --> E
    B --> F
    C --> F
    D --> G
    
    E --> G
    F --> G
```

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:32-34]()

Key differences for D4RL data processing:
- **Non-nested observations**: D4RL environments provide flat observation spaces, unlike the nested dictionaries used in custom environments
- **Min-max action normalization**: Uses min-max scaling instead of standard normalization for actions
- **Square root standard deviation**: Applied to improve numerical stability
- **Uniform boundary buffer**: Adds margin around action bounds to prevent boundary effects

## Network Architecture for D4RL

The D4RL configuration uses a specific `MLPEBM` architecture optimized for continuous control:

### MLPEBM Configuration

```mermaid
graph TB
    subgraph "MLPEBM Architecture"
        A["MLPEBM.layers = 'ResNetPreActivation'"]
        B["MLPEBM.width = 512"]
        C["MLPEBM.depth = 8"]
        D["MLPEBM.dense_layer_type = 'spectral_norm'"]
        E["MLPEBM.activation = 'relu'"]
    end
    
    subgraph "ResNet Configuration"
        F["ResNetLayer.normalizer = None"]
        G["MLPEBM.rate = 0.0"]
    end
    
    subgraph "Training Configuration"
        H["ImplicitBCAgent.compute_mse = True"]
        I["grad_penalty.grad_margin = 1.0"]
        J["grad_penalty.only_apply_final_grad_penalty = True"]
    end
    
    A --> F
    B --> A
    C --> A
    D --> A
    E --> A
    G --> F
    
    H --> I
    I --> J
```

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:42-58]()

Architecture specifications:
- **ResNet with pre-activation**: Uses residual connections with pre-activation for better gradient flow
- **Spectral normalization**: Applied to dense layers for training stability
- **No layer normalization**: ResNet layers use no normalization (`ResNetLayer.normalizer = None`)
- **Gradient penalty**: Applied only to final layer for memory efficiency

## Langevin Sampling Configuration

D4RL tasks use specific Langevin dynamics parameters for action inference:

### Langevin Parameter Settings

| Parameter | Value | Description |
|-----------|-------|-------------|
| `IbcPolicy.use_langevin` | `True` | Enable Langevin dynamics |
| `IbcPolicy.use_dfo` | `False` | Disable derivative-free optimization |
| `IbcPolicy.optimize_again` | `True` | Run additional optimization after sampling |
| `langevin_actions_given_obs.num_iterations` | `100` | Langevin chain length |
| `langevin_actions_given_obs.sampler_stepsize_init` | `0.5` | Initial step size |
| `IbcPolicy.inference_langevin_noise_scale` | `0.5` | Noise scale for inference |

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:36-64]()

### Langevin Inference Flow

```mermaid
graph TD
    subgraph "Action Sampling Process"
        A["Initial Action Samples"]
        B["Langevin Dynamics<br/>100 iterations"]
        C["Action Clipping<br/>delta_action_clip = 0.5"]
        D["Additional Optimization<br/>optimize_again = True"]
        E["Final Action Selection"]
    end
    
    subgraph "Langevin Parameters"
        F["stepsize_init = 0.5"]
        G["noise_scale = 0.5"]
        H["again_stepsize_init = 1e-5"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    F --> B
    G --> B
    H --> D
```

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:59-64]()

## Training Configuration

D4RL training uses parameters optimized for offline continuous control:

### Training Parameters

```mermaid
graph LR
    subgraph "Core Training Settings"
        A["train_eval.num_iterations = 100000"]
        B["train_eval.learning_rate = 5e-4"]
        C["train_eval.replay_capacity = 10000"]
        D["train_eval.sequence_length = 1"]
    end
    
    subgraph "Evaluation Settings"
        E["train_eval.eval_interval = 5000"]
        F["train_eval.eval_episodes = 100"]
        G["train_eval.goal_tolerance = 0.02"]
        H["train_eval.dataset_eval_fraction = 0.0"]
    end
    
    A --> E
    B --> A
    C --> A
    D --> A
    
    E --> F
    F --> G
    G --> H
```

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:21-28]()

Key training characteristics:
- **Extended training**: 100,000 iterations for convergence on complex control tasks
- **Conservative learning rate**: 5e-4 for stable EBM training
- **Small replay capacity**: 10,000 samples since D4RL provides fixed datasets
- **Sequence length 1**: Single-step predictions for continuous control
- **No dataset evaluation**: `dataset_eval_fraction = 0.0` indicates pure offline training

## Integration Points

The D4RL integration connects to the broader IBC system through several key interfaces:

### System Integration

```mermaid
graph TB
    subgraph "D4RL Specific Components"
        A["mlp_ebm_langevin_best.gin"]
        B["D4RL Dataset Loader"]
        C["D4RL Environment Interface"]
    end
    
    subgraph "Shared IBC Components"
        D["ImplicitBCAgent"]
        E["IbcPolicy"]
        F["train_eval.py"]
        G["MLPEBM"]
    end
    
    subgraph "Data Pipeline"
        H["get_normalizers()"]
        I["compute_dataset_statistics()"]
        J["TFRecord Processing"]
    end
    
    A --> D
    A --> E
    A --> G
    B --> H
    B --> I
    C --> F
    
    H --> J
    I --> J
    J --> D
```

**Sources:** [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:1-65]()

The D4RL integration demonstrates IBC's flexibility in adapting to different environment types while maintaining the core EBM-based behavioral cloning approach. The configuration emphasizes stability and performance on standardized offline RL benchmarks.

---

# Page: EBM Configuration Patterns

# EBM Configuration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/pushing_pixels/pixel_ebm_best.gin](ibc/configs/pushing_pixels/pixel_ebm_best.gin)
- [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin](ibc/configs/pushing_pixels/pixel_ebm_langevin.gin)
- [ibc/configs/pushing_states/mlp_ebm.gin](ibc/configs/pushing_states/mlp_ebm.gin)
- [ibc/configs/pushing_states/mlp_ebm_best.gin](ibc/configs/pushing_states/mlp_ebm_best.gin)

</details>



This document covers common configuration patterns for Energy-Based Models (EBMs) in the IBC system. It focuses on the practical configuration choices found in gin files that control EBM network architectures, sampling strategies, and training hyperparameters. 

For information about the core EBM training algorithms and loss functions, see [IBC Agents](#2.1). For general configuration system documentation, see [Configuration System](#4).

## Configuration Architecture Overview

EBM configurations in the IBC system follow a hierarchical pattern where high-level training settings delegate to specialized network and sampling configurations. The system supports two primary EBM architectures: state-based (`MLPEBM`) and pixel-based (`PixelEBM`).

```mermaid
graph TD
    A["train_eval.gin"] --> B["train_eval.loss_type = 'ebm'"]
    A --> C["train_eval.network"]
    
    C --> D["'MLPEBM'"]
    C --> E["'PixelEBM'"]
    
    D --> F["MLPEBM.layers"]
    D --> G["MLPEBM.width"]
    D --> H["MLPEBM.depth"]
    
    E --> I["PixelEBM.encoder_network"]
    E --> J["PixelEBM.value_network"]
    E --> K["PixelEBM.target_height/width"]
    
    A --> L["ImplicitBCAgent.num_counter_examples"]
    A --> M["IbcPolicy.num_action_samples"]
    
    L --> N["EBM Loss Computation"]
    M --> O["MCMC Action Sampling"]
    
    A --> P["IbcPolicy.use_langevin"]
    A --> Q["IbcPolicy.use_dfo"]
    
    P --> R["Langevin Dynamics"]
    Q --> S["Derivative-Free Optimization"]
```

Sources: [ibc/configs/pushing_states/mlp_ebm.gin:16-18](), [ibc/configs/pushing_pixels/pixel_ebm_best.gin:16-18]()

## Network Architecture Patterns

### State-Based EBM Pattern

The `MLPEBM` pattern is used for structured state observations and follows a deep ResNet architecture:

| Configuration Parameter | Typical Values | Purpose |
|------------------------|----------------|---------|
| `MLPEBM.layers` | `'ResNetPreActivation'` | Layer architecture type |
| `MLPEBM.width` | `128` | Hidden layer width |
| `MLPEBM.depth` | `8`, `16` | Number of ResNet blocks |
| `MLPEBM.rate` | `0.0` | Dropout rate |
| `ResNetLayer.normalizer` | `None` | Normalization strategy |

```mermaid
graph LR
    A["State Observations"] --> B["MLPEBM"]
    B --> C["ResNetPreActivation Layers"]
    C --> D["width=128"]
    C --> E["depth=8/16"]
    C --> F["rate=0.0"]
    D --> G["Energy Output"]
    E --> G
    F --> G
    
    H["ResNetLayer.normalizer=None"] --> C
```

Sources: [ibc/configs/pushing_states/mlp_ebm.gin:37-42](), [ibc/configs/pushing_states/mlp_ebm_best.gin:37-42]()

### Pixel-Based EBM Pattern

The `PixelEBM` pattern handles image observations through a two-stage encoder-value architecture:

| Configuration Parameter | Typical Values | Purpose |
|------------------------|----------------|---------|
| `PixelEBM.encoder_network` | `'ConvMaxpoolEncoder'` | Image feature extraction |
| `PixelEBM.value_network` | `'DenseResnetValue'` | Energy computation from features |
| `PixelEBM.target_height` | `180` | Input image height |
| `PixelEBM.target_width` | `240` | Input image width |
| `DenseResnetValue.width` | `1024` | Value network width |
| `DenseResnetValue.num_blocks` | `1` | ResNet blocks in value network |

```mermaid
graph TD
    A["Image Observations<br/>240x180"] --> B["ConvMaxpoolEncoder"]
    B --> C["Feature Extraction"]
    C --> D["DenseResnetValue"]
    D --> E["width=1024<br/>num_blocks=1"]
    E --> F["Energy Output"]
    
    G["PixelEBM.encoder_network"] --> B
    H["PixelEBM.value_network"] --> D
    I["PixelEBM.target_height/width"] --> A
```

Sources: [ibc/configs/pushing_pixels/pixel_ebm_best.gin:38-45](), [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:44-51]()

## Sampling Strategy Patterns

### DFO (Derivative-Free Optimization) Pattern

The DFO pattern uses gradient-free optimization for action sampling and is the preferred approach for stable training:

```mermaid
graph LR
    A["IbcPolicy.use_dfo = True"] --> B["DFO Sampling"]
    C["IbcPolicy.use_langevin = False"] --> B
    D["ImplicitBCAgent.fraction_langevin_samples = 0.0"] --> E["No Langevin in Training"]
    F["IbcPolicy.num_action_samples"] --> G["2048 (pixels)<br/>16384 (states)"]
    G --> B
    B --> H["Action Generation"]
```

**Key Configuration Parameters:**
- `IbcPolicy.use_dfo = True`
- `IbcPolicy.use_langevin = False`
- `ImplicitBCAgent.fraction_langevin_samples = 0.0`

Sources: [ibc/configs/pushing_states/mlp_ebm.gin:45-50](), [ibc/configs/pushing_pixels/pixel_ebm_best.gin:51-56]()

### Langevin Dynamics Pattern

The Langevin pattern uses gradient-based MCMC sampling but requires additional memory management:

```mermaid
graph LR
    A["IbcPolicy.use_langevin = True"] --> B["Langevin Dynamics"]
    C["IbcPolicy.use_dfo = False"] --> B
    D["IbcPolicy.optimize_again = True"] --> B
    E["langevin_actions_given_obs.num_iterations = 100"] --> B
    F["ImplicitBCAgent.fraction_langevin_samples = 1.0"] --> G["Full Langevin Training"]
    B --> H["Action Generation"]
    
    I["ImplicitBCAgent.run_full_chain_under_gradient = True"] --> J["Memory Optimization"]
    K["grad_penalty.only_apply_final_grad_penalty = True"] --> J
```

**Key Configuration Parameters:**
- `IbcPolicy.use_langevin = True`
- `IbcPolicy.optimize_again = True`
- `langevin_actions_given_obs.num_iterations = 100`
- `ImplicitBCAgent.fraction_langevin_samples = 1.0`

Sources: [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:38-74]()

## Training Configuration Patterns

### Standard Training Parameters

Common training configurations across EBM setups:

| Parameter | State-Based | Pixel-Based | Purpose |
|-----------|-------------|-------------|---------|
| `batch_size` | `512` | `128` | Training batch size |
| `num_iterations` | `50000-100000` | `100000` | Training duration |
| `learning_rate` | `1e-3` | `1e-3` | Optimizer learning rate |
| `eval_interval` | `5000` | `5000` | Evaluation frequency |
| `sequence_length` | `2` | `2` | Temporal sequence length |

### Counter-Example Configuration

The number of negative samples used in EBM training varies by modality:

```mermaid
graph TD
    A["ImplicitBCAgent.num_counter_examples"] --> B["State-Based: 256"]
    A --> C["Pixel-Based: 8-256"]
    
    D["IbcPolicy.num_action_samples"] --> E["State-Based: 16384"]
    D --> F["Pixel-Based: 2048"]
    
    B --> G["EBM Loss Computation"]
    C --> G
    E --> H["Action Sampling"]
    F --> H
```

Sources: [ibc/configs/pushing_states/mlp_ebm.gin:29-31](), [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:33-35]()

## Loss Function and Regularization Patterns

### Standard EBM Loss Pattern

Most configurations use a simplified EBM loss without gradient penalties:

```mermaid
graph LR
    A["ImplicitBCAgent.add_grad_penalty = False"] --> B["No Gradient Penalty"]
    C["ImplicitBCAgent.compute_mse = True"] --> D["MSE Auxiliary Loss"]
    E["train_eval.loss_type = 'ebm'"] --> F["InfoNCE Primary Loss"]
    
    B --> G["EBM Training"]
    D --> G
    F --> G
```

### Gradient Penalty Pattern (Langevin Only)

When using Langevin sampling, gradient penalties may be applied:

```mermaid
graph LR
    A["grad_penalty.grad_margin = 1.0"] --> B["Gradient Penalty"]
    C["grad_penalty.only_apply_final_grad_penalty = True"] --> B
    D["ImplicitBCAgent.run_full_chain_under_gradient = True"] --> E["Memory Optimization"]
    
    B --> F["Regularized EBM Loss"]
    E --> F
```

Sources: [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:58-63]()

### Late Fusion Pattern

For pixel-based EBMs, late fusion combines observation and action features:

```mermaid
graph TD
    A["ImplicitBCAgent.late_fusion = True"] --> B["Agent Late Fusion"]
    C["IbcPolicy.late_fusion = True"] --> D["Policy Late Fusion"]
    E["langevin_actions_given_obs.late_fusion = True"] --> F["Sampling Late Fusion"]
    
    B --> G["Consistent Late Fusion"]
    D --> G
    F --> G
    
    H["train_eval.image_obs = True"] --> I["Pixel Observations"]
    I --> G
```

**Key Requirements for Late Fusion:**
- `ImplicitBCAgent.late_fusion = True`
- `IbcPolicy.late_fusion = True`
- `langevin_actions_given_obs.late_fusion = True` (if using Langevin)
- `train_eval.image_obs = True`

Sources: [ibc/configs/pushing_pixels/pixel_ebm_best.gin:47-49](), [ibc/configs/pushing_pixels/pixel_ebm_langevin.gin:54-56]()

## Configuration Selection Guidelines

### Modality-Based Selection

| Environment Type | Recommended Pattern | Key Considerations |
|------------------|-------------------|-------------------|
| State-based tasks | `mlp_ebm.gin` + DFO | Higher action samples (16384), deeper networks |
| Pixel-based tasks | `pixel_ebm_best.gin` + DFO | Late fusion required, lower batch sizes |
| Memory-constrained | DFO pattern | Avoids gradient computation through sampling chain |
| Research/experimentation | Langevin pattern | More flexible but requires careful memory management |

Sources: [ibc/configs/pushing_states/mlp_ebm.gin](), [ibc/configs/pushing_pixels/pixel_ebm_best.gin]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/codebase_overview.md](docs/codebase_overview.md)
- [docs/mujoco_setup.md](docs/mujoco_setup.md)
- [docs/workflow.md](docs/workflow.md)
- [run_tests.sh](run_tests.sh)

</details>



This document provides practical information for developers working with the IBC (Implicit Behavioral Cloning) codebase. It covers development environment setup, codebase navigation, testing procedures, and contribution guidelines. For detailed setup instructions and running your first experiment, see [Getting Started](#8.1). For specific contribution workflows and testing procedures, see [Contributing and Testing](#8.2).

## Development Environment Overview

The IBC codebase is structured as a research framework with multiple entry points and configuration systems. The development workflow centers around experiment configuration, data collection, training, and evaluation cycles.

### Key Development Files and Entry Points

```mermaid
graph TB
    subgraph "Development Tools"
        A["run_tests.sh<br/>Test Runner"]
        B["CONTRIBUTING.md<br/>Contribution Guidelines"]
        C["docs/<br/>Documentation"]
    end
    
    subgraph "Core Development Workflow"
        D["Shell Scripts<br/>run_*.sh"]
        E["train_eval.py<br/>Main Training Loop"]
        F["policy_eval.py<br/>Data Collection & Evaluation"]
        G["Gin Config Files<br/>*.gin"]
    end
    
    subgraph "Code Organization"
        H["ibc/agents/<br/>Core Algorithms"]
        I["ibc/environments/<br/>Simulation Environments"]
        J["ibc/networks/<br/>Neural Network Models"]
        K["ibc/configs/<br/>Configuration Files"]
    end
    
    subgraph "Output & Debugging"
        L["/tmp/ibc_logs/<br/>Log Directory"]
        M["Tensorboard<br/>localhost:6006"]
        N["*.tfrecord<br/>Training Data"]
        O["operative-gin-config.txt<br/>Saved Hyperparameters"]
    end
    
    A --> H
    A --> I
    A --> J
    
    D --> E
    D --> F
    G --> E
    G --> F
    
    E --> L
    F --> N
    L --> M
    L --> O
    
    C --> B
```

**Sources:** [run_tests.sh:1-50](), [docs/codebase_overview.md:1-31](), [docs/workflow.md:1-40]()

## Codebase Architecture for Developers

Understanding the codebase structure is essential for effective development. The repository follows a modular design with clear separation between algorithms, environments, and utilities.

### Core Module Structure

```mermaid
graph TD
    subgraph "Algorithm Implementation"
        A["ibc/agents/ibc_agent.py<br/>ImplicitBCAgent Class"]
        B["ibc/agents/ibc_policy.py<br/>IbcPolicy Class"]
        C["ibc/agents/mcmc.py<br/>MCMC Optimizers"]
        D["ibc/losses/ebm_loss.py<br/>EBM Loss Functions"]
        E["ibc/losses/gradient_loss.py<br/>Gradient Penalties"]
    end
    
    subgraph "Environment System"
        F["ibc/environments/block_pushing/<br/>Manipulation Tasks"]
        G["ibc/environments/particle/<br/>Navigation Tasks"]
        H["ibc/environments/d4rl/<br/>Benchmark Tasks"]
    end
    
    subgraph "Network Architectures"
        I["ibc/networks/mlp_ebm.py<br/>MLPEBM Class"]
        J["ibc/networks/conv_mlp_ebm.py<br/>ConvMLPEBM Class"]
        K["ibc/networks/actor_network.py<br/>ActorNetwork Class"]
    end
    
    subgraph "Data Pipeline"
        L["ibc/data/get_data.py<br/>Data Loading Functions"]
        M["ibc/data/get_normalizers.py<br/>Normalization Pipeline"]
        N["policy_eval.py<br/>Data Collection Script"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> I
    B --> J
    I --> K
    J --> K
    
    F --> N
    G --> N
    H --> N
    N --> L
    L --> M
```

**Sources:** [docs/codebase_overview.md:6-26]()

## Development Workflow

The typical development cycle involves data collection, configuration setup, training, and evaluation. This workflow is optimized for large-scale experimentation and supports multiple algorithm variants.

### Standard Development Cycle

```mermaid
flowchart TD
    A["Start Development"] --> B["Configure Environment"]
    B --> C{"Data Available?"}
    C -->|No| D["Run policy_eval.py<br/>Generate Oracle Data"]
    C -->|Yes| E["Select Configuration<br/>*.gin files"]
    D --> E
    E --> F["Run Training Script<br/>run_*.sh"]
    F --> G["Monitor Progress<br/>Tensorboard + Logs"]
    G --> H{"Training Complete?"}
    H -->|No| I["Adjust Hyperparameters<br/>Modify *.gin"]
    H -->|Yes| J["Evaluate Results<br/>Check /tmp/ibc_logs/"]
    I --> F
    J --> K["Run Tests<br/>run_tests.sh"]
    K --> L{"Tests Pass?"}
    L -->|No| M["Debug & Fix Issues"]
    L -->|Yes| N["Submit Changes<br/>Follow CONTRIBUTING.md"]
    M --> K
    N --> O["Code Review Process"]
```

**Sources:** [docs/workflow.md:3-40](), [run_tests.sh:16-50](), [CONTRIBUTING.md:19-24]()

## Testing and Quality Assurance

The codebase includes a comprehensive testing framework that validates algorithm implementations, environment functionality, and data processing pipelines.

### Testing Infrastructure

| Component | File | Purpose |
|-----------|------|---------|
| Test Runner | `run_tests.sh` | Executes all Python test files |
| Unit Tests | `*_test.py` | Test individual components |
| Environment Setup | `PYTHONPATH` | Ensures proper module imports |
| Test Discovery | `find` command | Automatically locates test files |

The testing process follows this structure:

```mermaid
graph LR
    subgraph "Test Execution Flow"
        A["run_tests.sh<br/>Main Test Script"]
        B["find *_test.py<br/>Test Discovery"]
        C["PYTHONPATH Setup<br/>Module Path Configuration"]
        D["Individual Test Execution<br/>Python Unit Tests"]
        E["Test Validation<br/>Pass/Fail Results"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Test Coverage Areas"
        F["Agent Tests<br/>Algorithm Validation"]
        G["Environment Tests<br/>Simulation Verification"]
        H["Network Tests<br/>Model Architecture"]
        I["Data Pipeline Tests<br/>Processing Validation"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
```

**Sources:** [run_tests.sh:20-43]()

## Configuration Management for Development

The codebase uses the Gin configuration framework extensively. Understanding how to modify and create configurations is crucial for development work.

### Configuration File Hierarchy

- **Base configurations**: Define network architectures and core parameters
- **Task-specific configurations**: Override base settings for specific environments
- **Experimental configurations**: Custom settings for research experiments

Key configuration files include:
- `ibc/configs/mlp_ebm_*.gin` - MLP-based EBM configurations
- `ibc/configs/conv_mlp_*.gin` - Convolutional network configurations  
- `ibc/configs/*_mse.gin` - MSE baseline configurations

## Development Environment Setup

### Required Dependencies

The codebase requires several key dependencies for development:

1. **Core Python packages**: TensorFlow, TF-Agents, Gin-Config
2. **Environment simulation**: PyBullet for manipulation tasks
3. **Optional components**: Mujoco and D4RL for benchmark environments

### Optional Mujoco Setup

For D4RL benchmark support, additional setup is required as documented in [docs/mujoco_setup.md:1-24]():

1. Local Mujoco installation with `~/.mujoco/mujoco200` and `~/.mujoco/mjkey.txt`
2. System dependencies: `libosmesa6-dev`, `patchelf`
3. Python packages: `mujoco_py==2.0.2.5`, D4RL from source

**Sources:** [docs/mujoco_setup.md:4-23]()

## Contributing Guidelines

All contributions must follow the established guidelines:

### Requirements

1. **Contributor License Agreement (CLA)**: Required for all contributions
2. **Code Review Process**: All submissions require review via GitHub pull requests
3. **Community Guidelines**: Follow Google's Open Source Community Guidelines

### Development Standards

- Run `run_tests.sh` before submitting changes
- Ensure all tests pass without errors
- Follow existing code organization patterns
- Document new features and algorithms appropriately

**Sources:** [CONTRIBUTING.md:6-29]()

## Monitoring and Debugging

### Log Analysis

Training and evaluation logs are stored in `/tmp/ibc_logs/` with the following structure:
- Experiment-specific subdirectories (e.g., `mlp_ebm/`)
- `operative-gin-config.txt` contains all hyperparameters used
- Tensorboard logs for visualization at `localhost:6006`

### Common Development Tasks

1. **Adding new environments**: Extend the environment system in `ibc/environments/`
2. **Implementing new algorithms**: Create new agent classes in `ibc/agents/`
3. **Modifying network architectures**: Update models in `ibc/networks/`
4. **Creating new configurations**: Add Gin config files in `ibc/configs/`

**Sources:** [docs/workflow.md:33-40]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/codebase_overview.md](docs/codebase_overview.md)
- [docs/mujoco_setup.md](docs/mujoco_setup.md)
- [docs/workflow.md](docs/workflow.md)

</details>



This document provides step-by-step instructions for setting up the IBC (Implicit Behavioral Cloning) codebase and running your first experiment. It covers system requirements, installation, and walks through executing a complete training workflow from data acquisition to policy evaluation.

For information about specific training configurations and advanced usage patterns, see [Configuration System](#4) and [Training and Evaluation](#5). For details about the core IBC algorithm implementation, see [Core IBC System](#2).

## Prerequisites

The IBC codebase requires Python 3.7+ and several specific package versions for compatibility with TensorFlow and TF-Agents.

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.7+ | Required for TensorFlow 2.6.0 compatibility |
| CUDA | 11.2 | For GPU acceleration with TensorFlow |
| cuDNN | 8.1.0 | Required for TensorFlow GPU support |
| Memory | 8GB+ RAM | Recommended for training |
| Storage | 5GB+ free | For datasets and model checkpoints |

### Required Python Packages

The following packages must be installed with exact versions to ensure compatibility:

```bash
python3 -m pip install --upgrade pip
pip install \
  absl-py==0.12.0 \
  gin-config==0.4.0 \
  matplotlib==3.4.3 \
  mediapy==1.0.3 \
  opencv-python==4.5.3.56 \
  pybullet==3.1.6 \
  scipy==1.7.1 \
  tensorflow==2.6.0 \
  keras==2.6.0 \
  tf-agents==0.11.0rc0 \
  tqdm==4.62.2
```

**Optional**: For D4RL benchmark environments, additional Mujoco setup is required. See [D4RL Integration](#7.1) for details, though this can be skipped for initial exploration.

Sources: [README.md:22-41]()

## Installation and Verification

### Step 1: Package Installation

Install the required packages using the command above. This typically takes 2-3 minutes depending on your connection.

### Step 2: Verify Installation

Validate the installation by running the test suite from the directory **above** the top-level `ibc` directory:

```bash
./ibc/run_tests.sh
```

This script executes unit tests across the codebase and should complete in under one minute. If tests fail, verify package versions and Python compatibility.

### Step 3: GPU Access Verification

Confirm TensorFlow can access GPU resources:

```bash
python3 -c "import tensorflow as tf; print(tf.test.is_gpu_available())"
```

If this returns `False`, install the correct CUDA and cuDNN versions as specified in the [TensorFlow GPU requirements](https://www.tensorflow.org/install/gpu#software_requirements).

### Step 4: Environment Setup

Set the `PYTHONPATH` to include the directory containing the `ibc` folder:

```bash
export PYTHONPATH=$PYTHONPATH:${PWD}
```

This enables Python to locate the IBC modules during execution.

Sources: [README.md:47-74]()

## Quick Start Workflow

The following diagram illustrates the complete workflow from setup to trained policy:

### IBC Training Workflow

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["run_tests.sh"]
    B --> C["GPU Verification"]
    C --> D["Data Acquisition"]
    D --> E["PYTHONPATH Setup"] 
    E --> F["Training Execution"]
    F --> G["Policy Evaluation"]
    
    subgraph DA ["Data Sources"]
        D1["Oracle Data Generation<br/>policy_eval.py"]
        D2["Pre-generated Downloads<br/>wget commands"]
    end
    
    subgraph TE ["Training Pipeline"]
        F1["Shell Script Entry<br/>run_mlp_ebm.sh"]
        F2["Gin Configuration<br/>mlp_ebm.gin"]
        F3["Training Loop<br/>train_eval.py"]
        F4["Agent Training<br/>ImplicitBCAgent"]
    end
    
    subgraph PE ["Evaluation & Output"]
        G1["Policy Rollouts<br/>Environment Interaction"]
        G2["Video Generation<br/>MP4 files"]
        G3["Metrics Logging<br/>Tensorboard"]
        G4["Model Checkpoints<br/>/tmp/ibc_logs/"]
    end
    
    D --> DA
    F --> TE
    G --> PE
```

### Step-by-Step Example: Block Pushing Task

#### 1. Data Acquisition

Download pre-generated oracle demonstration data:

```bash
cd ibc/data
wget https://storage.googleapis.com/brain-reach-public/ibc_data/block_push_states_location.zip
unzip block_push_states_location.zip && rm block_push_states_location.zip
cd ../..
```

This provides expert demonstrations for the block pushing manipulation task with state-based observations.

#### 2. Execute Training

Run the complete training and evaluation pipeline:

```bash
./ibc/ibc/configs/pushing_states/run_mlp_ebm.sh
```

This shell script:
- Configures the environment using `mlp_ebm.gin`
- Launches `train_eval.py` with appropriate parameters
- Trains an `ImplicitBCAgent` using DFO (Derivative-Free Optimization)
- Performs periodic policy evaluation
- Generates training videos and metrics

#### 3. Monitor Progress

Training progress appears in the terminal:

```bash
I1013 22:26:42.807687 Step: 100, 11.514 steps/sec
I1013 22:26:48.352215 Step: 200, 18.036 steps/sec
```

Evaluation results display periodically:

```bash
I1013 22:19:30.002617 Evaluating policy.
I1013 22:21:11.054836 
         AverageReturn = 21.162763595581055
         AverageSuccessMetric = 1.0
```

#### 4. View Results

- **Videos**: Navigate to `/tmp/ibc_logs/mlp_ebm/ibc_dfo/.../videos/ttl=7d/` for `.mp4` policy rollouts
- **Tensorboard**: Run `tensorboard --logdir /tmp/ibc_logs` and visit `localhost:6006`
- **Configuration**: View `operative-gin-config.txt` in the log directory for complete hyperparameters

**Expected Performance**: On a GTX 2080 Ti, training proceeds at ~18 steps/sec and achieves high success rates within 5,000-10,000 steps (5-10 minutes).

Sources: [README.md:61-109]()

## Understanding the System Architecture

### Core Code Entities and Relationships

```mermaid
graph TB
    subgraph "Entry Points"
        A["Shell Scripts<br/>run_mlp_ebm.sh<br/>run_pixel_mse.sh"]
        B["Configuration<br/>*.gin files"]
        C["Main Scripts<br/>train_eval.py<br/>policy_eval.py"]
    end
    
    subgraph "Training Infrastructure"
        D["ImplicitBCAgent<br/>agents/ibc_agent.py"]
        E["IbcPolicy<br/>agents/ibc_policy.py"]
        F["MCMC Methods<br/>agents/mcmc.py"]
        G["Loss Functions<br/>losses/ebm_loss.py"]
    end
    
    subgraph "Data Pipeline"
        H["Dataset Loading<br/>get_data_fns()"]
        I["Normalization<br/>get_normalizers.py"]
        J["TFRecord Files<br/>*.tfrecord"]
        K["Oracle Policies<br/>environments/oracles/"]
    end
    
    subgraph "Network Backends"
        L["MLPEBM<br/>networks/mlp_ebm.py"]
        M["ConvMLPEBM<br/>networks/conv_mlp_ebm.py"]
        N["Spectral Normalization<br/>networks/spectral_norm.py"]
    end
    
    A --> B
    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    E --> F
    
    C --> H
    H --> I
    I --> J
    K --> J
    
    D --> L
    D --> M
    L --> N
    M --> N
```

### Key System Components

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `ImplicitBCAgent` | [agents/ibc_agent.py]() | Main EBM training logic with MCMC counter-examples |
| `IbcPolicy` | [agents/ibc_policy.py]() | Policy inference using MCMC action sampling |
| `train_eval.py` | [train_eval.py]() | Training orchestrator and evaluation loop |
| `policy_eval.py` | [data/policy_eval.py]() | Data collection and policy evaluation utility |
| `*.gin` configs | [configs/]() | Task-specific hyperparameter configurations |
| Shell scripts | [configs/*/run_*.sh]() | Complete experiment entry points |

### Configuration System Overview

The system uses Google's Gin configuration framework for dependency injection:

1. **Shell scripts** (`run_*.sh`) set environment variables and launch experiments
2. **Gin files** (`*.gin`) specify network architectures, hyperparameters, and training settings
3. **Python modules** use `@gin.configurable` decorators to receive parameters
4. **train_eval.py** orchestrates the complete training and evaluation pipeline

Sources: [README.md:43-109](), [docs/codebase_overview.md:1-31]()

## Common Development Workflows

### Running Different Task Types

| Task Type | Entry Script | Data Requirements |
|-----------|--------------|-------------------|
| Particle Navigation | `./ibc/configs/particle/run_mlp_ebm_langevin.sh 2` | Auto-generated or downloaded |
| Block Pushing (States) | `./ibc/configs/pushing_states/run_mlp_ebm.sh` | Downloaded oracle data |
| Block Pushing (Pixels) | `./ibc/configs/pushing_pixels/run_pixel_ebm_langevin.sh` | Downloaded visual data |
| D4RL Benchmarks | `./ibc/configs/d4rl/run_mlp_ebm_langevin_best.sh pen-human-v0` | Downloaded D4RL data |

### Interactive Visualization (Optional)

For PyBullet-based tasks, enable real-time visualization:

1. **Terminal 1** - Start visualization server:
```bash
python3 -m pybullet_utils.runServer
```

2. **Terminal 2** - Run policy with shared memory:
```bash
python3 ibc/data/policy_eval.py -- \
  --alsologtostderr \
  --shared_memory \
  --num_episodes=3 \
  --policy=oracle_push \
  --task=PUSH
```

### Output Directory Structure

All experiment outputs are saved to `/tmp/ibc_logs/` with the following structure:

```
/tmp/ibc_logs/
├── mlp_ebm/           # Experiment name from config
│   ├── ibc_dfo/       # Agent type directory
│   │   ├── videos/    # Policy rollout videos
│   │   ├── train/     # Training logs
│   │   └── eval/      # Evaluation metrics
│   ├── operative-gin-config.txt  # Complete configuration
│   └── checkpoints/   # Model weights
```

Sources: [README.md:114-313](), [docs/workflow.md:1-40]()

## Next Steps

Once you have successfully completed the quick start workflow:

1. **Explore Different Tasks**: Try the particle navigation and pixel-based pushing tasks using the scripts in [Training Scripts and Entry Points](#5.1)

2. **Understand Configuration**: Review [Configuration System](#4) to learn how to modify hyperparameters and network architectures

3. **Study the Core Algorithm**: Read [Core IBC System](#2) for detailed understanding of the EBM training and MCMC inference

4. **Custom Environments**: See [Environments](#3) to understand how to integrate new robotic tasks

5. **Advanced Features**: Explore [Advanced Topics](#7) for D4RL integration and specialized configurations

The system is designed for rapid experimentation with different configurations while maintaining reproducible results through the Gin configuration framework.

---

# Page: Contributing and Testing

# Contributing and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [run_tests.sh](run_tests.sh)

</details>



This document covers the development workflow for contributing to the IBC codebase, including code contribution guidelines, testing frameworks, and development best practices. This page focuses on the mechanics of contributing code and ensuring quality through automated testing.

For information about getting started with the codebase and running your first experiment, see [Getting Started](#8.1). For details about specific testing of individual system components, refer to the relevant component documentation in [Core IBC System](#2) and [Environments](#3).

## Contributing Guidelines

The IBC project follows standard Google open source contribution practices with specific requirements for code submissions and review processes.

### Contributor License Agreement

All contributions require a signed Contributor License Agreement (CLA) as specified in [CONTRIBUTING.md:6-17](). Contributors retain copyright to their work while granting permission for use and redistribution within the project. The CLA process is managed through Google's CLA system and typically only needs to be completed once across Google open source projects.

### Code Review Process

All code submissions, including those from project members, must go through GitHub pull request review as outlined in [CONTRIBUTING.md:19-24](). This ensures code quality and consistency across the codebase.

### Community Standards

The project adheres to Google's Open Source Community Guidelines as referenced in [CONTRIBUTING.md:26-29](), establishing behavioral expectations for all contributors.

**Sources:** [CONTRIBUTING.md:1-30]()

## Testing Framework

The IBC codebase uses a comprehensive testing framework built around Python unit tests with custom test discovery and execution logic.

### Test Discovery and Execution

The primary testing mechanism is the `run_tests.sh` script, which provides automated test discovery and execution across the entire codebase.

**Test Discovery Process**
```mermaid
flowchart TD
    A["run_tests.sh"] --> B["find ibc_dir -name '*_test.py'"]
    B --> C["PYTHONPATH Setup"]
    C --> D["For Each Test File"]
    D --> E["python3 test_file --alsologtostderr"]
    E --> F{"Test Pass?"}
    F -->|Yes| G["Continue to Next Test"]
    F -->|No| H["EXIT 1 with Error"]
    G --> I{"More Tests?"}
    I -->|Yes| D
    I -->|No| J["All Tests Passed"]
```

The test framework implements several key mechanisms:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `RUN_TEST_SAFE` | Error handling wrapper | [run_tests.sh:20-23]() |
| Test discovery | Find all test files | [run_tests.sh:31]() |
| PYTHONPATH setup | Ensure import resolution | [run_tests.sh:29-30]() |
| Test execution | Run individual tests | [run_tests.sh:36-43]() |

### Test Environment Configuration

The testing framework configures the Python environment to ensure proper module resolution:

```mermaid
graph TB
    A["ibc_dir"] --> B["outer_dir = ibc_dir/.."]
    B --> C["current_python_path"]
    C --> D["updated_python_path = current:outer_dir"]
    D --> E["PYTHONPATH Export"]
    E --> F["Test Execution Context"]
```

The script sets up the environment by:
1. Determining the repository root directory [run_tests.sh:27-28]()
2. Preserving existing PYTHONPATH values [run_tests.sh:29]()
3. Appending the outer directory for proper imports [run_tests.sh:30]()
4. Changing to the outer directory before test execution [run_tests.sh:41]()

**Sources:** [run_tests.sh:1-50]()

## Development Workflow

The development workflow integrates testing with the broader IBC system architecture to ensure all components function correctly together.

### Testing Integration with IBC Components

The testing framework must validate functionality across the entire IBC system architecture:

```mermaid
graph TB
    subgraph "Test Coverage Areas"
        A["Agent Tests<br/>ImplicitBCAgent<br/>MseBehavioralCloningAgent<br/>MdnBehavioralCloningAgent"]
        B["Policy Tests<br/>IbcPolicy<br/>MCMC Methods<br/>Action Sampling"]
        C["Environment Tests<br/>BlockPush Variants<br/>Particle Environment<br/>Oracle Policies"]
        D["Configuration Tests<br/>Gin Config Loading<br/>Parameter Validation"]
        E["Pipeline Tests<br/>train_eval.py<br/>Data Processing<br/>Evaluation Metrics"]
    end
    
    subgraph "Test Execution"
        F["run_tests.sh"]
        G["*_test.py Files"]
        H["Test Results"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    
    F --> G
    G --> H
```

### Pre-submission Checklist

Before submitting contributions, developers should complete the following validation steps:

1. **Run Full Test Suite**
   ```bash
   ./run_tests.sh
   ```

2. **Verify Environment Compatibility**
   - Ensure tests pass with required dependencies
   - Validate PYTHONPATH configuration
   - Check for import resolution issues

3. **Code Quality Verification**
   - Follow existing code style patterns
   - Add appropriate test coverage for new functionality
   - Update documentation for API changes

**Sources:** [run_tests.sh:1-50](), [CONTRIBUTING.md:1-30]()

## Code Quality Standards

### Test File Organization

Test files in the IBC codebase follow the `*_test.py` naming convention and are discovered automatically by the test framework [run_tests.sh:31](). This pattern ensures consistent test discovery across the repository structure.

### Error Handling and Reporting

The test framework implements robust error handling through the `RUN_TEST_SAFE` function:

```mermaid
flowchart TD
    A["RUN_TEST_SAFE function"] --> B["Execute Command"]
    B --> C{"Command Success?"}
    C -->|Yes| D["Continue Execution"]
    C -->|No| E["Echo Error Message"]
    E --> F["exit 1"]
```

This mechanism ensures that test failures are immediately visible and halt the testing process [run_tests.sh:20-23](), preventing false positives in continuous integration scenarios.

### Testing Best Practices

When contributing tests to the IBC codebase:

1. **File Naming**: Use the `*_test.py` suffix for automatic discovery
2. **Import Structure**: Ensure tests can resolve imports when run from the outer directory
3. **Error Messages**: Use descriptive assertion messages for debugging
4. **Isolation**: Design tests to be independent and not rely on external state
5. **Coverage**: Test both success and failure cases for critical functionality

**Sources:** [run_tests.sh:31-43]()

## Integration with Development Environment

### Local Development Setup

The testing framework is designed to work with the IBC development environment setup:

```mermaid
graph LR
    A["Developer Machine"] --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Run ./run_tests.sh"]
    D --> E["Verify All Tests Pass"]
    E --> F["Begin Development"]
    F --> G["Add Tests for Changes"]
    G --> H["Re-run ./run_tests.sh"]
    H --> I["Submit Pull Request"]
```

### Continuous Integration Compatibility

The test framework is structured to integrate with CI/CD systems:

- **Exit Codes**: Proper exit code handling for automated systems [run_tests.sh:22]()
- **Logging**: Comprehensive test output for debugging [run_tests.sh:42]()
- **Environment**: Minimal external dependencies for test execution
- **Isolation**: Tests can run in containerized environments

**Sources:** [run_tests.sh:16-50](), [CONTRIBUTING.md:19-24]()