<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page Importance Sampling · fetched 2026-11-13 -->

# Importance Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/alexbeloi/examples/trpois_cartpole.py](contrib/alexbeloi/examples/trpois_cartpole.py)
- [contrib/alexbeloi/examples/vpgis_cartpole.py](contrib/alexbeloi/examples/vpgis_cartpole.py)
- [contrib/alexbeloi/is_sampler.py](contrib/alexbeloi/is_sampler.py)

</details>



## Purpose and Scope

This document describes the importance sampling functionality in rllab, which allows reinforcement learning algorithms to reuse past experience data more efficiently. Importance sampling is implemented as an alternative sampling strategy that can be integrated with various policy optimization algorithms. For information about the general sampling system, see [Batch Sampling](#3.4.1).

## Overview

Importance sampling (IS) is a variance reduction technique that enables more efficient sample reuse by reweighting rewards based on the likelihood ratio between the current policy and historical policies. In rllab, the `ISSampler` class implements this functionality by alternating between live sampling iterations and importance sampling iterations.

```mermaid
graph TD
    subgraph "Sampling Methods"
        BS["BatchSampler"]
        IS["ISSampler"]
        
        BS --> IS
    end
    
    subgraph "RL Algorithms"
        TRPO["TRPO"]
        VPG["VPG"]
        Other["Other BatchPolopt algorithms"]
    end
    
    IS --> TRPO
    IS --> VPG
    IS --> Other
    
    subgraph "Components"
        PH["Policy History"]
        ISW["IS Weighting"]
        VC["Variance Control"]
    end
    
    IS --> PH
    IS --> ISW
    IS --> VC
```

Diagram: ISSampler in rllab's Architecture

Sources: [contrib/alexbeloi/is_sampler.py:7-47]()

## ISSampler Class

The `ISSampler` class inherits from `BatchSampler` and provides functionality for interleaving live sampling with importance sampling iterations.

```mermaid
classDiagram
    class BatchSampler {
        +obtain_samples(itr)
    }
    
    class ISSampler {
        -_hist: list
        -_is_itr: int
        +n_backtrack: int
        +n_is_pretrain: int
        +skip_is_itrs: bool
        +hist_variance_penalty: float
        +max_is_ratio: float
        +ess_threshold: float
        +history: property
        +add_history(policy_distribution, paths)
        +get_history_list(n_past)
        +obtain_samples(itr)
        +obtain_is_samples(itr)
        +sample_isweighted_paths(policy, hist_policy_distribution, ...)
    }
    
    BatchSampler <|-- ISSampler
```

Diagram: ISSampler Class Structure

Sources: [contrib/alexbeloi/is_sampler.py:7-173]()

### Key Parameters

The `ISSampler` can be configured with the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_backtrack` | int or 'all' | Number of past policies to use for importance sampling |
| `n_is_pretrain` | int | Number of iterations to use importance sampling exclusively at the beginning |
| `init_is` | int | Whether to set initial iteration as an importance sampling iteration |
| `skip_is_itrs` | bool | Skip importance sampling iterations entirely (after pretrain) |
| `hist_variance_penalty` | float | Penalty applied to variance of historical policy |
| `max_is_ratio` | float | Maximum allowed importance sampling ratio |
| `ess_threshold` | float | Minimum effective sample size required |

Sources: [contrib/alexbeloi/is_sampler.py:12-47]()

## How Importance Sampling Works

The `ISSampler` alternates between collecting new samples using the standard sampling method and reusing historical samples through importance sampling.

```mermaid
flowchart TD
    Start["Iteration starts"] --> DecideMethod{"Importance sampling\niteration?"}
    
    DecideMethod -->|"Yes"| IS["Perform importance sampling"]
    DecideMethod -->|"No"| Live["Perform live sampling"]
    
    IS --> HistPolicy["Get historical policies\nand trajectories"]
    HistPolicy --> Reweight["Reweight trajectories\nusing IS ratio"]
    Reweight --> ThresholdCheck{"Check ESS threshold\nand max ratio"}
    ThresholdCheck --> Combine["Return sampled paths"]
    
    Live --> UpdateHistory["Add to history"]
    UpdateHistory --> Combine
    
    Combine --> ToggleFlag["Toggle IS iteration flag"]
    ToggleFlag --> End["End iteration"]
```

Diagram: Importance Sampling Process Flow

Sources: [contrib/alexbeloi/is_sampler.py:71-86](), [contrib/alexbeloi/is_sampler.py:89-109]()

### History Management

The `ISSampler` maintains a history of policy distributions and their corresponding sampled paths. This history is used during importance sampling iterations:

1. Each live sampling iteration stores the current policy distribution and collected paths
2. During IS iterations, samples are drawn from this history
3. The `n_backtrack` parameter controls how many past policies to sample from

Sources: [contrib/alexbeloi/is_sampler.py:49-69]()

### Importance Weight Calculation

The core of importance sampling is calculating the appropriate weights for historical samples based on the likelihood ratio between the current policy and the historical policy:

1. For each historical trajectory, the sampler computes:
   - Log-likelihood of actions under current policy
   - Log-likelihood of actions under historical policy
   - Importance sampling ratio as exp(current_loglike - historical_loglike)

2. This ratio is used to reweight the rewards in the trajectory

The formula for importance weight is:
```
is_ratio = exp(sum(loglike_current) - sum(loglike_historical))
```

Sources: [contrib/alexbeloi/is_sampler.py:111-166]()

## Variance Control Mechanisms

Importance sampling can introduce high variance, especially when the current policy is significantly different from historical policies. The `ISSampler` implements several mechanisms to control this variance:

### 1. Maximum IS Ratio

The `max_is_ratio` parameter caps the importance sampling ratio to prevent extremely large weights:

```python
if max_is_ratio > 0:
    is_ratio = min(is_ratio, max_is_ratio)
```

Sources: [contrib/alexbeloi/is_sampler.py:160-161]()

### 2. Historical Variance Penalty

The `hist_variance_penalty` parameter penalizes the variance of the historical policy by inflating its log standard deviation:

```python
if hist_variance_penalty > 0:
    hist_agent_infos['log_std'] += log(1.0 + hist_variance_penalty)
```

Sources: [contrib/alexbeloi/is_sampler.py:150-151]()

### 3. Effective Sample Size Thresholding

The `ess_threshold` parameter ensures that importance sampling only occurs when the effective sample size (ESS) is above a minimum threshold:

```python
if ess_threshold:
    if kong_ess(is_weights) < ess_threshold:
        return []
```

Where the Kong ESS formula is:
```python
def kong_ess(weights):
    return len(weights)/(1+var(weights))
```

Sources: [contrib/alexbeloi/is_sampler.py:168-175]()

## Usage Examples

The `ISSampler` can be used with various policy optimization algorithms by specifying it as the sampler class.

### Example with TRPO

```python
algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=200,
    discount=0.99,
    step_size=0.01,
    sampler_cls=ISSampler,
    sampler_args=dict(n_backtrack=1),
    optimizer_args=optimizer_args
)
```

Sources: [contrib/alexbeloi/examples/trpois_cartpole.py:30-42]()

### Example with VPG

```python
algo = VPG(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=40,
    discount=0.99,
    step_size=0.01,
    sampler_cls=ISSampler,
    sampler_args=dict(n_backtrack=1),
)
```

Sources: [contrib/alexbeloi/examples/vpgis_cartpole.py:23-35]()

## Integration with rllab

The following diagram shows how the `ISSampler` integrates with the rest of the rllab framework:

```mermaid
graph TD
    subgraph "Algorithm System"
        BatchPolopt["BatchPolopt Algorithm"]
        TRPO["TRPO"]
        VPG["VPG"]
        BatchPolopt --> TRPO
        BatchPolopt --> VPG
    end
    
    subgraph "Sampling System"
        BatchSampler["BatchSampler"]
        ISSampler["ISSampler"]
        BatchSampler --> ISSampler
    end
    
    subgraph "Policy System"
        Policy["Policy"]
        PolicyDist["Policy Distribution"]
        Policy --> PolicyDist
    end
    
    BatchPolopt -- "uses" --> BatchSampler
    BatchPolopt -- "configures" --> ISSampler
    ISSampler -- "gets actions from" --> Policy
    ISSampler -- "stores" --> PolicyDist
    
    ISSampler -- "calculates IS weights using" --> PolicyDist
    
    subgraph "Data Management"
        History["Policy History\n_hist"]
        Paths["Sampled Paths"]
    end
    
    ISSampler -- "maintains" --> History
    History -- "contains" --> Paths
    History -- "contains" --> PolicyDist
```

Diagram: Integration of ISSampler in rllab

Sources: [contrib/alexbeloi/is_sampler.py:7-173](), [contrib/alexbeloi/examples/trpois_cartpole.py:1-44](), [contrib/alexbeloi/examples/vpgis_cartpole.py:1-36]()

## Best Practices

When using the `ISSampler` in your reinforcement learning experiments, consider the following best practices:

1. **Set appropriate `n_backtrack`**: The number of past policies to use depends on your update frequency and how quickly your policy changes.

2. **Tune variance control parameters**: Adjust `hist_variance_penalty`, `max_is_ratio`, and `ess_threshold` based on the stability of your training.

3. **Alternate with live sampling**: While pretraining can be done with IS only, for general training, alternating between live and IS iterations often yields the best results.

4. **Monitor sample efficiency**: Track your effective sample size to ensure that importance sampling is actually providing benefit.

Sources: [contrib/alexbeloi/is_sampler.py:7-173]()

## Limitations

Importance sampling has some inherent limitations to be aware of:

1. **Diminishing returns with policy divergence**: As your current policy diverges from historical policies, the variance in importance weights increases, reducing the effectiveness of IS.

2. **Computational overhead**: Computing importance weights adds computational cost, especially with complex policies.

3. **Parameter sensitivity**: The effectiveness of IS can be sensitive to the choice of variance control parameters.

Sources: [contrib/alexbeloi/is_sampler.py:148-171]()

---

