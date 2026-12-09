<!-- source: DeepWiki mcp.deepwiki.com · repo hyperopt/hyperopt · page 3 Optimization Algorithms · fetched 2026-11-28 -->

# Optimization Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/algobase.py](hyperopt/algobase.py)
- [hyperopt/anneal.py](hyperopt/anneal.py)
- [hyperopt/tests/unit/test_criteria.py](hyperopt/tests/unit/test_criteria.py)
- [hyperopt/tests/unit/test_domains.py](hyperopt/tests/unit/test_domains.py)
- [hyperopt/tests/unit/test_rdists.py](hyperopt/tests/unit/test_rdists.py)
- [hyperopt/tests/unit/test_tpe.py](hyperopt/tests/unit/test_tpe.py)
- [hyperopt/tpe.py](hyperopt/tpe.py)

</details>



This document provides a comprehensive overview of the optimization algorithms available in Hyperopt. These algorithms are responsible for intelligently exploring the search space to find optimal hyperparameter configurations. For information about how to define search spaces, see [Search Space Definition](#2.1), and for details on how trials are tracked, see [Trials Management](#2.2).

## Algorithm Selection Overview

Hyperopt provides several optimization algorithms with different characteristics, each making different trade-offs between exploration (trying new areas of the search space) and exploitation (refining promising areas). The algorithm is specified as an argument to `fmin`.

```python
from hyperopt import fmin, tpe, rand, anneal

# Using TPE algorithm (default)
fmin(fn, space, algo=tpe.suggest, max_evals=100)

# Using Random Search
fmin(fn, space, algo=rand.suggest, max_evals=100)

# Using Simulated Annealing
fmin(fn, space, algo=anneal.suggest, max_evals=100)
```

Sources: [hyperopt/tpe.py:829-956](), [hyperopt/anneal.py:386-392]()

## Algorithm Comparison

The following diagram shows the key characteristics of the different optimization algorithms in Hyperopt, positioned along the exploration-exploitation spectrum:

```mermaid
flowchart LR
    subgraph "Spectrum"
        direction LR
        expl["Exploration"]
        expl_exp["Exploration-Exploitation Balance"]
        expl ----> expl_exp
    end
    
    subgraph "Algorithms"
        randSearch["rand.suggest\nRandom Search"]
        annealing["anneal.suggest\nSimulated Annealing"]
        tpe["tpe.suggest\nTree-structured Parzen Estimator"]
        atpe["atpe.suggest\nAdaptive TPE"]
    end
    
    randSearch -..-> expl
    annealing -..-> expl_exp
    tpe -..-> expl_exp
    atpe -..-> expl_exp
    
    classDef default fill:white,stroke:black
    classDef spectrum fill:white,stroke:black,stroke-dasharray: 5 5
    class Spectrum spectrum
```

Sources: [hyperopt/tpe.py:2-23](), [hyperopt/anneal.py:1-11]()

### Algorithm Characteristics Comparison

| Algorithm | Type | Exploration-Exploitation Balance | Use Case | Key Parameters |
|-----------|------|----------------------------------|----------|----------------|
| Random Search | Non-adaptive | Highest exploration | Baseline comparison, initial evaluation | None |
| Simulated Annealing | Local search | Gradually shifts from exploration to exploitation | Smooth response surfaces | `avg_best_idx`, `shrink_coef` |
| TPE | Bayesian model-based | Adaptive balance based on observed values | General-purpose, works well for many problems | `gamma`, `prior_weight`, `n_EI_candidates` |
| Adaptive TPE | Bayesian meta-model | Self-tuning parameters | Complex problems requiring parameter adaptation | (Implementation-specific) |

Sources: [hyperopt/tpe.py:780-792](), [hyperopt/anneal.py:95-109]()

## Tree-structured Parzen Estimator (TPE)

The Tree-structured Parzen Estimator (TPE) is Hyperopt's default and most sophisticated algorithm. It is a Bayesian optimization approach that models the probability of good and bad outcomes to guide the search process.

### TPE Algorithm Flow

```mermaid
sequenceDiagram
    participant A as "TPE Algorithm"
    participant P as "Parzen Estimator Models"
    participant E as "Expected Improvement (EI)"
    participant T as "Trials Database"
    
    Note over A: tpe.suggest function called
    A->>T: Query historical trials
    alt Less than n_startup_jobs trials
        A->>A: Fall back to random search
    else More than n_startup_jobs trials
        A->>P: Split trials into good/bad using gamma threshold
        P->>P: Create density model l(x) for good trials
        P->>P: Create density model g(x) for bad trials
        A->>E: Generate n_EI_candidates random points
        E->>E: For each point, compute EI = l(x)/g(x)
        E->>A: Return point with highest EI
    end
    A->>T: Return best candidate
```

Sources: [hyperopt/tpe.py:829-956](), [hyperopt/tpe.py:307-364](), [hyperopt/tpe.py:393-458]()

### TPE Implementation Details

TPE builds probability models of the likelihood of good results (`l(x)`) and bad results (`g(x)`), and uses the ratio `l(x)/g(x)` as a proxy for expected improvement (EI). The key steps in the algorithm are:

1. **Split previous trials**: Divide past observations into "good" and "bad" groups based on their performance, using a threshold determined by the `gamma` parameter
2. **Build models**: Create Gaussian mixture models for both groups using the `adaptive_parzen_normal` function
3. **Generate and score candidates**: Sample multiple candidate points and score them using the ratio of likelihoods
4. **Return the best point**: Choose the candidate with the highest expected improvement score

Sources: [hyperopt/tpe.py:615-638](), [hyperopt/tpe.py:653-739]()

### Key TPE Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gamma` | 0.25 | Determines the percentage of trials classified as "good" (used to set the threshold) |
| `prior_weight` | 1.0 | Controls the influence of the prior distribution in Parzen estimation |
| `n_EI_candidates` | 24 | Number of random candidates to evaluate for expected improvement |
| `n_startup_jobs` | 20 | Number of initial random trials before using TPE modeling |

Sources: [hyperopt/tpe.py:780-792]()

### TPE Data Flow

```mermaid
flowchart TD
    Trial["Trial Results"] --> Split["ap_split_trials\nSplit into good/bad"]
    Split --> Good["Good Trials (below gamma)"]
    Split --> Bad["Bad Trials (above gamma)"]
    
    Good --> GMM1["adaptive_parzen_normal\nGaussian Mixture Model"]
    Bad --> GMM2["adaptive_parzen_normal\nGaussian Mixture Model"]
    
    GMM1 --> L["l(x): Good Model"]
    GMM2 --> G["g(x): Bad Model"]
    
    Candidates["Random Candidates"] --> EI["Expected Improvement\nComputation (l(x)/g(x))"]
    L --> EI
    G --> EI
    
    EI --> BestPoint["Best Candidate"]
```

Sources: [hyperopt/tpe.py:615-638](), [hyperopt/tpe.py:393-458]()

## Simulated Annealing

Simulated Annealing is a simple but effective optimization algorithm that gradually narrows its search over time, similar to the physical process of annealing in metallurgy.

### Annealing Algorithm Behavior

```mermaid
flowchart LR
    Start["Initial Random\nSampling"] --> Select["Select Trial\nfrom Geometric\nDistribution"]
    Select --> Sample["Sample Around\nSelected Trial"]
    Sample --> Shrink["Shrink Sampling Width\nw = W/(1+T*shrink_coef)"]
    Shrink --> NextIter["Next Iteration"]
    NextIter --> Select
```

Sources: [hyperopt/anneal.py:37-93](), [hyperopt/anneal.py:130-139]()

### Annealing Implementation Details

The algorithm works by:

1. Selecting one of the previous best trials using a geometric distribution controlled by `avg_best_idx`
2. For each hyperparameter, sampling from a distribution centered around the value in the selected trial
3. Gradually reducing the sampling width as more trials are observed, controlled by `shrink_coef`
4. Using different sampling strategies for different types of hyperparameters (uniform, normal, categorical, etc.)

Sources: [hyperopt/anneal.py:173-383]()

### Key Annealing Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `avg_best_idx` | 2.0 | Controls the mean of the geometric distribution used to select which trial to explore around (lower values focus more on the best trials) |
| `shrink_coef` | 0.1 | Controls the rate at which the sampling neighborhood shrinks as more trials are executed (higher values cause faster focusing) |

Sources: [hyperopt/anneal.py:95-109]()

### Hyperparameter Adaptation in Annealing

For each type of hyperparameter, annealing uses a specific method to generate new values based on previous good trials:

```mermaid
flowchart TD
    ChooseTrial["Choose Trial Based on\navg_best_idx Parameter"] --> HyperType["Determine Hyperparameter Type"]
    
    HyperType --> Uniform["Uniform\nhp_uniform()"]
    HyperType --> Normal["Normal\nhp_normal()"]
    HyperType --> Cat["Categorical\nhp_categorical()"]
    HyperType --> Others["Other Types\n(lognormal, quniform, etc.)"]
    
    Uniform --> ShrinkU["Reduce Width Based on\nshrinking() Function"]
    Normal --> ShrinkN["Reduce Sigma Based on\nshrinking() Function"]
    Cat --> ShrinkC["Adjust Probabilities to\nPrefer Previous Values"]
    Others --> ShrinkO["Type-Specific\nShrinking Rules"]
    
    ShrinkU --> NewSample["Generate New Sample\nAround Previous Value"]
    ShrinkN --> NewSample
    ShrinkC --> NewSample
    ShrinkO --> NewSample
```

Sources: [hyperopt/anneal.py:173-383](), [hyperopt/anneal.py:219-272]()

## Algorithm Selection Guide

When choosing an optimization algorithm for your hyperparameter tuning problem, consider these guidelines:

| If you want... | Choose |
|----------------|--------|
| A simple baseline to compare other methods | Random Search |
| A general-purpose, powerful optimizer for most problems | TPE |
| To optimize a smooth function with a good exploitation phase | Simulated Annealing |
| An algorithm that automatically adjusts its own parameters | Adaptive TPE |
| To run very few evaluations (less than ~20) | Random Search |
| To handle high-dimensional search spaces | TPE |
| To run distributed optimization | Any, but TPE often works best |

Sources: [hyperopt/tpe.py:2-23](), [hyperopt/anneal.py:37-55]()

## Internals: Algorithm Architecture

Under the hood, all optimization algorithms in Hyperopt follow a similar architecture derived from the `SuggestAlgo` base class:

```mermaid
classDiagram
    class ExprEvaluator {
        +eval_nodes()
        +on_node()
        +set_in_memo()
    }
    
    class SuggestAlgo {
        +domain
        +trials
        +rng
        +__call__()
        +on_node_hyperparameter()
        +batch()
    }
    
    class AnnealingAlgo {
        +avg_best_idx
        +shrink_coef
        +shrinking()
        +choose_ltv()
        +hp_uniform()
        +hp_normal()
        +hp_categorical()
    }
    
    ExprEvaluator <|-- SuggestAlgo
    SuggestAlgo <|-- AnnealingAlgo
    
    note for SuggestAlgo "Main base class for all\noptimization algorithms"
    note for AnnealingAlgo "Implemented in anneal.py\nSimilar structure for TPE"
```

Sources: [hyperopt/algobase.py:17-217](), [hyperopt/algobase.py:211-255](), [hyperopt/anneal.py:37-93]()

The algorithm lifecycle follows these steps:

1. Initialization with the `domain`, `trials` history, and a random seed
2. When called, the algorithm evaluates the search space expression with custom handlers for hyperparameters
3. For each hyperparameter node, the algorithm calls its specialized function to generate a new value
4. The algorithm returns a complete set of hyperparameter values for a new trial

Sources: [hyperopt/algobase.py:211-255](), [hyperopt/anneal.py:386-392](), [hyperopt/tpe.py:829-956]()

## Advanced Usage and Extensions

Hyperopt's optimization algorithms can be extended or configured for advanced use cases:

### Custom Stopping Criteria

You can implement early stopping by using the `early_stop_fn` parameter in `fmin`:

```python
def my_stopping_criterion(trials):
    # Return True to stop, False to continue
    return len(trials) > 10 and trials.best_trial['result']['loss'] < 0.2

fmin(fn, space, algo=tpe.suggest, max_evals=100, early_stop_fn=my_stopping_criterion)
```

### Extending Algorithms

To create a custom optimization algorithm, you would typically:

1. Subclass `SuggestAlgo` from `hyperopt.algobase`
2. Implement the `on_node_hyperparameter` method to generate values for hyperparameters
3. Pass your algorithm's `suggest` function to `fmin`

Sources: [hyperopt/algobase.py:211-255]()

## Algorithm Performance Considerations

When using Hyperopt's optimization algorithms, keep these performance aspects in mind:

1. **Sample Efficiency**: TPE typically requires fewer function evaluations than Random Search or Simulated Annealing to find good results
2. **Computation Overhead**: TPE has more computational overhead per iteration than simpler algorithms
3. **Parallelism**: All algorithms support parallel and distributed evaluation of trials
4. **Warmup Phase**: TPE requires `n_startup_jobs` random trials before modeling begins
5. **Search Space**: The effectiveness of algorithms varies based on the structure and dimensionality of the search space

Sources: [hyperopt/tpe.py:780-792](), [hyperopt/tpe.py:829-901]()

---

