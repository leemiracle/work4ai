<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 12 Loss Function Reference · fetched 2026-11-13 -->

# Loss Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/loss/ipo.yaml](config/loss/ipo.yaml)
- [config/loss/kto.yaml](config/loss/kto.yaml)
- [config/loss/ppo.yaml](config/loss/ppo.yaml)
- [config/loss/sft.yaml](config/loss/sft.yaml)
- [config/loss/simpo.yaml](config/loss/simpo.yaml)
- [config/loss/slic.yaml](config/loss/slic.yaml)

</details>



This document provides a comprehensive reference for all loss functions implemented in the HALOs framework. It covers the mathematical formulations, configuration options, and implementation details for each loss function. For information about the trainers that implement these loss functions, see [Training Framework](#3).

## Loss Function Taxonomy

HALOs implements a variety of loss functions that can be categorized based on their optimization approach and data requirements. The following diagram illustrates the taxonomy of loss functions in the framework:

```mermaid
graph TD
    A["HALOs Loss Functions"] --> B["Supervised Learning"]
    A --> C["Preference Optimization"]
    A --> D["Reinforcement Learning"]

    B --> B1["SFT (Supervised Fine-Tuning)"]

    C --> C1["Paired Preference Methods"]
    C --> C2["Unpaired Preference Methods"]

    C1 --> C11["DPO (Direct Preference Optimization)"]
    C1 --> C12["CDPO (Conditional DPO)"]
    C1 --> C13["IPO (Ψ-Preference Optimization)"]
    C1 --> C14["SimPO (Simple Preference Optimization)"]
    C1 --> C15["SLiC (Sequence Likelihood Calibration)"]
    C1 --> C16["BradleyTerry"]

    C2 --> C21["KTO (Kahneman-Tversky Optimization)"]
    C2 --> C22["KTOZero"]

    D --> D1["PPO (Proximal Policy Optimization)"]
```

Sources: [config/loss/kto.yaml](config/loss/kto.yaml), [config/loss/simpo.yaml](config/loss/simpo.yaml), [config/loss/slic.yaml](config/loss/slic.yaml), [config/loss/sft.yaml](config/loss/sft.yaml), [config/loss/ppo.yaml](config/loss/ppo.yaml), [config/loss/ipo.yaml](config/loss/ipo.yaml)

## Implementation Architecture

The loss functions in HALOs are implemented through a hierarchy of trainer classes. Each trainer specializes in a specific loss function and inherits core functionality from base trainer classes:

```mermaid
classDiagram
    class BasicTrainer {
        +loss()* : abstract method
        +get_batch_metrics()* : abstract method
    }
    class SFTTrainer {
        +loss() : implements SFT loss
    }
    class PairedPreferenceTrainer {
        +loss() : abstract method for paired preferences
    }
    class UnpairedPreferenceTrainer {
        +loss() : abstract method for unpaired preferences
    }
    class PPOTrainer {
        +loss() : implements PPO loss
    }
    
    BasicTrainer <|-- SFTTrainer
    BasicTrainer <|-- PairedPreferenceTrainer
    BasicTrainer <|-- UnpairedPreferenceTrainer
    BasicTrainer <|-- PPOTrainer
    
    PairedPreferenceTrainer <|-- DPOTrainer
    PairedPreferenceTrainer <|-- CDPOTrainer
    PairedPreferenceTrainer <|-- IPOTrainer
    PairedPreferenceTrainer <|-- SimPOTrainer
    PairedPreferenceTrainer <|-- SLiCTrainer
    PairedPreferenceTrainer <|-- BradleyTerryTrainer
    
    UnpairedPreferenceTrainer <|-- KTOTrainer
    UnpairedPreferenceTrainer <|-- KTOZeroTrainer
```

Sources: [config/loss/kto.yaml:6](config/loss/kto.yaml:6), [config/loss/simpo.yaml:9](config/loss/simpo.yaml:9), [config/loss/slic.yaml:9](config/loss/slic.yaml:9), [config/loss/sft.yaml:3](config/loss/sft.yaml:3), [config/loss/ppo.yaml:9](config/loss/ppo.yaml:9), [config/loss/ipo.yaml:6](config/loss/ipo.yaml:6)

## Common Concepts

### Reference and Policy Models

Most alignment loss functions involve two models:
- **Policy Model**: The model being trained (parameters θ)
- **Reference Model**: A fixed model used as a baseline (parameters θ_ref), typically the initial checkpoint of the policy model

### KL Divergence Regularization

Many loss functions include a KL divergence term to prevent the policy model from diverging too far from the reference model:

```
KL(π_θ || π_ref) = E[log(π_θ(y|x)) - log(π_ref(y|x))]
```

This term helps maintain the general capabilities of the base model while improving alignment.

### Temperature Parameters

Temperature parameters (typically denoted as `beta` or `tau`) control the trade-off between following human preferences and staying close to the reference model. Lower values generally mean less penalty for diverging from the reference model.

## Supervised Fine-Tuning (SFT)

### Description
The most basic approach that trains the model to predict the next token given the context using standard cross-entropy loss.

### Mathematical Formulation
```
L_SFT(θ) = -E_(x,y)~D[log π_θ(y|x)]
```
where (x,y) are prompt-response pairs from dataset D.

### Configuration
```yaml
# Supervised Finetuning
trainer: SFTTrainer
dataloader: SFTDataLoader
```

Sources: [config/loss/sft.yaml](config/loss/sft.yaml)

### Implementation Notes
- Uses `SFTTrainer` which directly implements the negative log-likelihood loss
- Requires a dataset of demonstration examples in the SFT format
- No additional hyperparameters beyond standard training parameters

## Kahneman-Tversky Optimization (KTO)

### Description
An unpaired preference optimization method inspired by Prospect Theory from behavioral economics, working with separate sets of desirable and undesirable responses.

### Mathematical Formulation
```
L_KTO(θ) = -E_(x,y+)~D+[log π_θ(y+|x)] + E_(x,y-)~D-[log π_θ(y-|x)] + β·KL(π_θ || π_ref)
```
where D+ and D- are datasets of desirable and undesirable responses respectively.

### Configuration
```yaml
# Kahneman-Tversky Optimization
beta: 0.1  # Temperature parameter for KTO
trainer: KTOTrainer
dataloader: UnpairedPreferenceDataLoader
desirable_weight: 1.0  # Weight for desirable examples
undesirable_weight: 1.0  # Weight for undesirable examples
type: 'z2'  # KL estimation method (z1: clamped mean, z2: rejection sampled)
```

Sources: [config/loss/kto.yaml](config/loss/kto.yaml)

### Implementation Notes
- Uses `KTOTrainer` which inherits from `UnpairedPreferenceTrainer`
- Requires a dataset with separate sets of desirable and undesirable responses
- Can handle imbalanced datasets through weighting parameters
- Offers two methods for KL estimation: clamped mean ('z1') or rejection sampling ('z2')
- Default temperature `beta` of 0.1 means relatively weak regularization toward reference model

## Simple Preference Optimization (SimPO)

### Description
A simplified preference optimization method that enforces a margin between the log probabilities of preferred and non-preferred responses.

### Mathematical Formulation
```
L_SimPO(θ) = E_(x,yw,yl)~D[max(0, γ - (log π_θ(yw|x) - log π_θ(yl|x)))]
```
where γ is a margin hyperparameter determined by `gamma_beta_ratio * beta`.

### Configuration
```yaml
# Simple Preference Optimization
beta: 10.0  # Temperature parameter for SimPO
gamma_beta_ratio: 0.3  # Hyperparam for margin size
trainer: SimPOTrainer
dataloader: PairedPreferenceDataLoader
```

Sources: [config/loss/simpo.yaml](config/loss/simpo.yaml)

### Implementation Notes
- Uses `SimPOTrainer` which inherits from `PairedPreferenceTrainer`
- Requires paired preference data (preferred vs. non-preferred responses for same prompt)
- High default `beta` value (10.0) suggests strong saturation effects
- The margin γ is calculated as `gamma_beta_ratio * beta` (default: 3.0)

## Ψ-Preference Optimization (IPO)

### Description
An improvement over DPO that uses a different functional form for preference modeling, providing better theoretical properties.

### Mathematical Formulation
```
L_IPO(θ) = -E_(x,yw,yl)~D[log Ψ(τ·(log π_θ(yw|x)/π_ref(yw|x) - log π_θ(yl|x)/π_ref(yl|x)))]
```
where Ψ is a specific function chosen to have better properties than sigmoid.

### Configuration
```yaml
# Ψ-Preference Optimisation
tau: 0.1  # Temperature parameter for IPO
trainer: IPOTrainer
dataloader: PairedPreferenceDataLoader
```

Sources: [config/loss/ipo.yaml](config/loss/ipo.yaml)

### Implementation Notes
- Uses `IPOTrainer` which inherits from `PairedPreferenceTrainer`
- Requires paired preference data
- Uses `tau` as temperature parameter (serves similar function as `beta` in other methods)
- Low default value (0.1) indicates less emphasis on staying close to the reference model

## Sequence Likelihood Calibration (SLiC)

### Description
A method for calibrating sequence likelihoods to align with human preferences while maintaining KL regularization.

### Mathematical Formulation
```
L_SLiC(θ) = L_pref(θ) + λ·KL(π_θ || π_ref)
```
where L_pref is a preference-based loss function.

### Configuration
```yaml
# Sequence Likelihood Calibration
beta: 1.0  # Temperature parameter for SLiC
lambda_coef: 0.1  # Lambda value for KL penalty
trainer: SLiCTrainer
dataloader: PairedPreferenceDataLoader
```

Sources: [config/loss/slic.yaml](config/loss/slic.yaml)

### Implementation Notes
- Uses `SLiCTrainer` which inherits from `PairedPreferenceTrainer`
- Requires paired preference data
- Uses both a temperature parameter `beta` and a separate KL penalty coefficient `lambda_coef`
- More balanced default temperature (1.0) suggests moderate trade-off between preference and reference

## Proximal Policy Optimization (PPO)

### Description
A reinforcement learning algorithm that optimizes policies through a clipped surrogate objective, using a trust region approach.

### Mathematical Formulation
```
L_PPO(θ) = E_t[min(r_t(θ)·A_t, clip(r_t(θ), 1-ε, 1+ε)·A_t)] - KL_coef·KL(π_θ || π_ref)
```
where:
- r_t(θ) = π_θ(a_t|s_t) / π_θ_old(a_t|s_t) is the probability ratio
- A_t is the advantage estimate
- ε is the clip range

### Configuration
```yaml
# Proximal Policy Optimization
ppo_epochs: 1  # Number of times to iterate over the same batch
cliprange: 0.5  # Used to clip probability ratio
trainer: PPOTrainer
dataloader: UnpairedPreferenceDataLoader
lam: 0.95  # Lambda for advantage estimation
gamma: 0.99  # Discount factor
critic_coef: 0.01  # Coefficient on critic loss
KL_coef: 0.1  # Coefficient on KL penalty
```

Sources: [config/loss/ppo.yaml](config/loss/ppo.yaml)

### Implementation Notes
- Uses `PPOTrainer` which directly inherits from `BasicTrainer`
- Requires a dataset that can be used to compute rewards during training
- Has several key hyperparameters:
  - `cliprange`: Controls maximum policy update size (default: 0.5)
  - `lam` and `gamma`: Used in Generalized Advantage Estimation
  - `critic_coef`: Weights the value function loss
  - `KL_coef`: Controls the KL penalty strength
- More computationally intensive due to the need for multiple forward and backward passes (controlled by `ppo_epochs`)

## Data Requirements

The following diagram illustrates the data requirements for each loss function:

```mermaid
graph TD
    A["Data Types"] --> B["Supervised Examples (prompt, response)"]
    A --> C["Paired Preferences (prompt, preferred, non-preferred)"]
    A --> D["Unpaired Preferences (desirable/undesirable responses)"]
    
    B --> B1["SFTDataLoader"]
    B1 --> L1["SFT"]
    
    C --> C1["PairedPreferenceDataLoader"]
    C1 --> L2["DPO"]
    C1 --> L3["CDPO"]
    C1 --> L4["IPO"]
    C1 --> L5["SimPO"]
    C1 --> L6["SLiC"]
    C1 --> L7["BradleyTerry"]
    
    D --> D1["UnpairedPreferenceDataLoader"]
    D1 --> L8["KTO"]
    D1 --> L9["KTOZero"]
    D1 --> L10["PPO"]
```

Sources: [config/loss/kto.yaml:8](config/loss/kto.yaml:8), [config/loss/simpo.yaml:11](config/loss/simpo.yaml:11), [config/loss/slic.yaml:11](config/loss/slic.yaml:11), [config/loss/sft.yaml:5](config/loss/sft.yaml:5), [config/loss/ppo.yaml:11](config/loss/ppo.yaml:11), [config/loss/ipo.yaml:8](config/loss/ipo.yaml:8)

## Loss Function Selection Guide

The following table provides guidance on selecting the appropriate loss function based on various considerations:

| Loss Function | Data Requirements | Computational Efficiency | Alignment Strength | Key Hyperparameters |
|---------------|-------------------|--------------------------|-------------------|---------------------|
| SFT | Demonstrations only | High | Low | Standard training params |
| KTO | Unpaired preferences | Medium | Medium | `beta`, weights |
| SimPO | Paired preferences | High | Medium | `beta`, `gamma_beta_ratio` |
| IPO | Paired preferences | High | Medium-High | `tau` |
| SLiC | Paired preferences | Medium | Medium-High | `beta`, `lambda_coef` |
| PPO | Reward function | Low | High | `cliprange`, `lam`, `gamma`, `KL_coef` |

Sources: [config/loss/kto.yaml](config/loss/kto.yaml), [config/loss/simpo.yaml](config/loss/simpo.yaml), [config/loss/slic.yaml](config/loss/slic.yaml), [config/loss/sft.yaml](config/loss/sft.yaml), [config/loss/ppo.yaml](config/loss/ppo.yaml), [config/loss/ipo.yaml](config/loss/ipo.yaml)

## Configuring Loss Functions

To configure a loss function, specify the appropriate configuration options in the corresponding YAML file. The configuration is typically structured as follows:

1. Define the trainer class (e.g., `trainer: KTOTrainer`)
2. Specify the dataloader type (e.g., `dataloader: UnpairedPreferenceDataLoader`)
3. Set the loss-specific hyperparameters (e.g., `beta: 0.1`)

These configurations are loaded by the `launch.py` script at runtime and used to initialize the appropriate trainer with the specified parameters.