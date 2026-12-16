<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 2 Core IBC System · fetched 2026-11-24 -->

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

