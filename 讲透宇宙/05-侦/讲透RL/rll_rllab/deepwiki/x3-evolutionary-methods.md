<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page Evolutionary Methods · fetched 2026-11-13 -->

# Evolutionary Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/algos/cem.py](rllab/algos/cem.py)
- [rllab/algos/cma_es.py](rllab/algos/cma_es.py)
- [rllab/policies/base.py](rllab/policies/base.py)
- [rllab/sampler/parallel_sampler.py](rllab/sampler/parallel_sampler.py)
- [rllab/viskit/core.py](rllab/viskit/core.py)

</details>



## Purpose and Scope

This document describes evolutionary algorithms implemented in rllab, specifically the Cross-Entropy Method (CEM) and Covariance Matrix Adaptation Evolution Strategy (CMA-ES). These algorithms offer derivative-free optimization approaches for reinforcement learning problems, in contrast to gradient-based methods covered in [TRPO and Policy Gradient Methods](#3.3.1).

## Overview of Evolutionary Methods

Evolutionary methods in rllab use population-based approaches to optimize policy parameters without requiring gradient information. These methods operate by:

1. Maintaining a distribution over policy parameters
2. Sampling parameter sets from this distribution
3. Evaluating the performance of policies with these parameters
4. Updating the distribution based on the best-performing samples

```mermaid
flowchart TD
    subgraph "Evolutionary Algorithm Iteration"
        A["Sample Parameters"] --> B["Evaluate Policies"]
        B --> C["Select Best Performers"]
        C --> D["Update Parameter Distribution"]
        D --> A
    end
```

Sources: [rllab/algos/cem.py:107-180](), [rllab/algos/cma_es.py:64-156]()

## Implemented Algorithms

Rllab includes two evolutionary algorithms:

```mermaid
classDiagram
    RLAlgorithm <|-- CEM
    RLAlgorithm <|-- CMAES
    
    class RLAlgorithm {
        +train()
    }
    
    class CEM {
        +env
        +policy
        +n_itr
        +max_path_length
        +discount
        +init_std
        +n_samples
        +batch_size
        +best_frac
        +extra_std
        +extra_decay_time
        +train()
    }
    
    class CMAES {
        +env
        +policy
        +n_itr
        +max_path_length
        +discount
        +sigma0
        +batch_size
        +train()
    }
```

Sources: [rllab/algos/cem.py:59-181](), [rllab/algos/cma_es.py:30-156]()

### Cross-Entropy Method (CEM)

CEM maintains a Gaussian distribution over policy parameters and iteratively updates it by:

1. Sampling multiple parameter sets from the current distribution
2. Evaluating each set by running the policy in the environment
3. Selecting the top-performing parameter sets (based on `best_frac`)
4. Updating the distribution mean and standard deviation using these elite samples

CEM includes an "extra standard deviation" mechanism that gradually decays over time, allowing for broader exploration in early iterations.

| Parameter | Description |
|-----------|-------------|
| `n_itr` | Number of iterations |
| `max_path_length` | Maximum trajectory length |
| `discount` | Reward discount factor |
| `init_std` | Initial standard deviation for parameter distribution |
| `n_samples` | Number of samples per iteration |
| `best_frac` | Fraction of best samples used to update distribution |
| `extra_std` | Additional standard deviation for exploration |
| `extra_decay_time` | Iterations over which extra_std decays |
| `n_evals` | Number of evaluations per sampled parameter set |

Sources: [rllab/algos/cem.py:59-106]()

### Covariance Matrix Adaptation Evolution Strategy (CMA-ES)

CMA-ES is a more sophisticated evolutionary algorithm that adapts a multivariate normal distribution. Unlike CEM, it updates not just means and standard deviations but also the full covariance matrix, capturing parameter relationships.

```mermaid
flowchart TD
    subgraph "CMA-ES Algorithm"
        A["Initialize CMA-ES Strategy"] --> B["Ask for Parameter Samples"]
        B --> C["Evaluate Fitness"]
        C --> D["Tell Strategy Results"]
        D --> E["Update Internal Parameters"]
        E -->|"Until Convergence\nor Max Iterations"| B
    end
```

CMA-ES in rllab is implemented using an external library (`cma_es_lib`), which handles the complex distribution updates. The rllab implementation focuses on integrating this with the reinforcement learning framework.

Sources: [rllab/algos/cma_es.py:30-156]()

## Implementation Details

### Parameter Sampling and Evaluation

Both evolutionary algorithms use rllab's parallel sampling infrastructure to efficiently evaluate multiple parameter sets:

```mermaid
flowchart LR
    A["Algorithm"] -->|"Sample Parameters"| B["Parallel Sampler"]
    B -->|"Distribute Jobs"| C["Worker 1"]
    B -->|"Distribute Jobs"| D["Worker 2"]
    B -->|"Distribute Jobs"| E["Worker N"]
    C --> F["Collect Results"]
    D --> F
    E --> F
    F --> G["Update Distribution"]
    G --> A
```

For each sampled parameter set:
1. The policy parameters are updated with the sampled values
2. The policy is executed in the environment to generate trajectories
3. Returns (discounted and undiscounted) are calculated
4. Results are aggregated across all samples

Sources: [rllab/algos/cem.py:29-56](), [rllab/algos/cma_es.py:16-27](), [rllab/sampler/parallel_sampler.py:98-155]()

### CEM Distribution Update

The CEM algorithm's key step is updating the parameter distribution based on elite samples:

```python
# Select best performers
best_inds = (-fs).argsort()[:n_best]
best_xs = xs[best_inds]

# Update distribution
cur_mean = best_xs.mean(axis=0)
cur_std = best_xs.std(axis=0)
```

The algorithm also incorporates an exploration mechanism:

```python
extra_var_mult = max(1.0 - itr / self.extra_decay_time, 0)
sample_std = np.sqrt(np.square(cur_std) + np.square(self.extra_std) * extra_var_mult)
```

Sources: [rllab/algos/cem.py:118-145]()

### Performance Metrics

Both algorithms track similar performance metrics:

| Metric | Description |
|--------|-------------|
| CurStdMean | Average of current standard deviations |
| AverageReturn | Mean of undiscounted returns |
| StdReturn | Standard deviation of returns |
| MaxReturn | Maximum return achieved |
| MinReturn | Minimum return achieved |
| AverageDiscountedReturn | Mean of discounted returns |
| AvgTrajLen | Average trajectory length |

Sources: [rllab/algos/cem.py:148-166](), [rllab/algos/cma_es.py:121-137]()

## Integration with rllab Framework

The evolutionary algorithms in rllab integrate with the core framework components:

```mermaid
flowchart TD
    subgraph "Core rllab Components"
        A["Policy System"] <--> B["Evolutionary Algorithms"]
        B <--> C["Environment System"]
        B <--> D["Sampling System"]
        B <--> E["Experiment System"]
    end
    
    subgraph "Evolutionary Algorithms"
        F["CEM"]
        G["CMA-ES"]
    end
    
    F --> B
    G --> B
```

Key integration points:

1. **Policy Interface**: Both algorithms interact with policies through the standard policy interface (getting and setting parameter values)
2. **Environment Interaction**: Policies are evaluated in environments using the standard rollout mechanism
3. **Parallel Sampling**: The algorithms leverage rllab's parallel sampling infrastructure
4. **Experiment System**: Evolutionary methods can be run using the same experiment framework as other algorithms

Sources: [rllab/algos/cem.py:93-106](), [rllab/algos/cma_es.py:53-63](), [rllab/policies/base.py:1-81]()

## Usage Example

To use evolutionary methods in rllab:

1. **Create Environment and Policy**: Set up your environment and define a policy with compatible parameter space
2. **Configure Algorithm**: Initialize either CEM or CMA-ES with appropriate parameters
3. **Train**: Call the `train()` method to run the optimization process

Here's a simplified structure of how to set up a CEM run:

```python
# Create environment and policy
env = ...  # Your environment
policy = ...  # Your policy

# Configure CEM algorithm
cem = CEM(
    env=env,
    policy=policy,
    n_itr=100,               # Number of iterations
    max_path_length=500,     # Maximum trajectory length
    discount=0.99,           # Discount factor
    init_std=1.0,            # Initial standard deviation
    n_samples=50,            # Samples per iteration
    best_frac=0.1,           # Fraction of samples to use for updates
    extra_std=1.0,           # Extra exploration std
    extra_decay_time=50,     # Decay schedule for extra std
)

# Train the policy
cem.train()
```

Sources: [rllab/algos/cem.py:59-106](), [rllab/algos/cma_es.py:30-63]()

## Comparison with Other RL Approaches

Evolutionary methods offer several distinct characteristics compared to other RL algorithms in rllab:

| Feature | Evolutionary Methods | Policy Gradient Methods |
|---------|---------------------|-------------------------|
| Gradient Requirement | No gradients needed | Requires policy gradients |
| Sample Efficiency | Generally less sample-efficient | More sample-efficient |
| Parallelization | Highly parallelizable | Less parallelizable |
| Exploration | Built-in parameter exploration | Requires explicit exploration strategies |
| Implementation Complexity | Simpler implementation | More complex implementation |
| Hyperparameters | Fewer hyperparameters | More hyperparameters |

Evolutionary methods are particularly useful when:
- The policy has a relatively small number of parameters
- The problem requires extensive exploration
- Gradient computation is difficult or expensive
- Parallel computation resources are available

Sources: [rllab/algos/cem.py:59-181](), [rllab/algos/cma_es.py:30-156]()

## Limitations

While evolutionary methods have advantages, they also have limitations:

1. **Scalability**: Performance deteriorates with increasing parameter dimensionality
2. **Sample Efficiency**: May require more samples than gradient-based methods
3. **Convergence**: Can be slower to converge to optimal solutions
4. **Memory Usage**: Storing information for many samples can be memory-intensive

These limitations should be considered when choosing between evolutionary methods and other approaches in rllab.

Sources: [rllab/algos/cem.py:107-180](), [rllab/algos/cma_es.py:64-156]()

---

