<!-- source: DeepWiki mcp.deepwiki.com · repo david-cortes/contextualbandits · page 2 Core Modules · fetched 2026-12-07 -->

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)

</details>



This document provides an overview of the main functional modules that implement contextual bandit algorithms and evaluation methods in the contextualbandits package. These modules form the primary API for users working with contextual bandit problems, from online learning to off-policy evaluation.

For detailed implementation of performance optimization components, see [Performance and Optimization](#4). For specific algorithm usage examples, see [Examples and Tutorials](#5).

## Module Architecture Overview

The contextualbandits package is organized around five core modules that address different aspects of the contextual bandit problem:

```mermaid
graph TB
    subgraph "Core Problem Areas"
        Online["contextualbandits.online<br/>Online Policy Learning"]
        OffPolicy["contextualbandits.offpolicy<br/>Off-Policy Learning"] 
        Evaluation["contextualbandits.evaluation<br/>Policy Evaluation"]
    end
    
    subgraph "Supporting Infrastructure"
        LinReg["contextualbandits.linreg<br/>Linear Regression"]
        Utils["contextualbandits.utils<br/>Multi-Arm Management"]
    end
    
    subgraph "User Applications"
        OnlineApp["Online Bandit<br/>Applications"]
        OffPolicyApp["Counterfactual<br/>Learning"]
        EvalApp["Algorithm<br/>Benchmarking"]
    end
    
    OnlineApp --> Online
    OffPolicyApp --> OffPolicy
    EvalApp --> Evaluation
    
    Online --> Utils
    Online --> LinReg
    OffPolicy --> Utils
    Evaluation --> Online
    Evaluation --> OffPolicy
    
    Utils --> LinReg
```

**Sources:** [README.md:62-66](), [docs/index.rst:56-196]()

## Core Module Relationships

The modules work together through a layered architecture where evaluation builds on learning methods, and both online and off-policy approaches share common infrastructure:

```mermaid
graph LR
    subgraph "API Layer"
        BootstrappedUCB["BootstrappedUCB"]
        BootstrappedTS["BootstrappedTS"] 
        LinUCB["LinUCB"]
        LinTS["LinTS"]
        OffsetTree["OffsetTree"]
        DoublyRobustEstimator["DoublyRobustEstimator"]
    end
    
    subgraph "Infrastructure Layer"
        OneVsRest["_OneVsRest"]
        BasePolicy["_BasePolicy"]
        LinearRegression["LinearRegression"]
        ElasticNet["ElasticNet"]
    end
    
    subgraph "Evaluation Layer"
        evaluateRejectionSampling["evaluateRejectionSampling"]
        evaluateDoublyRobust["evaluateDoublyRobust"]
        evaluateNCIS["evaluateNCIS"]
    end
    
    BootstrappedUCB --> OneVsRest
    BootstrappedTS --> OneVsRest
    LinUCB --> LinearRegression
    LinTS --> LinearRegression
    OffsetTree --> BasePolicy
    DoublyRobustEstimator --> BasePolicy
    
    OneVsRest --> BasePolicy
    
    evaluateRejectionSampling --> BootstrappedUCB
    evaluateDoublyRobust --> OffsetTree
    evaluateNCIS --> DoublyRobustEstimator
```

**Sources:** [docs/index.rst:61-90](), [docs/index.rst:201-216](), [docs/index.rst:221-247]()

## contextualbandits.online

The online module implements algorithms for learning contextual bandit policies in real-time scenarios where decisions must be made sequentially as new observations arrive. This module contains the largest collection of algorithms and represents the primary use case for the package.

### Key Algorithm Categories

| Category | Recommended Algorithm | Alternative Algorithms |
|----------|----------------------|------------------------|
| Thompson Sampling | `BootstrappedTS` | `PartitionedTS`, `ParametricTS`, `LogisticTS`, `LinTS` |
| Upper Confidence Bound | `BootstrappedUCB` | `PartitionedUCB`, `LogisticUCB`, `LinUCB` |
| Randomized Exploration | `AdaptiveGreedy` | `SoftmaxExplorer`, `EpsilonGreedy`, `ExploreFirst` |
| Active Learning | `ActiveExplorer` | `AdaptiveGreedy` (with active_choice), `ExploreFirst` (with prob_active_choice) |

The algorithms in this module address the exploration-exploitation tradeoff by maintaining models for each arm and using various strategies to balance learning about new arms versus exploiting known good arms.

**Sources:** [docs/index.rst:59-90](), [README.md:117-132]()

## contextualbandits.offpolicy  

The off-policy module provides methods for learning contextual bandit policies from historical data collected under different policies. This enables counterfactual reasoning and policy optimization without online experimentation.

### Core Algorithms

- **`OffsetTree`**: Tree-based method for learning from logged contextual bandit data, recommended as the default off-policy approach
- **`DoublyRobustEstimator`**: Combines direct method and inverse propensity scoring for robust policy learning

These methods address the distribution shift problem when the data collection policy differs from the target policy being learned.

**Sources:** [docs/index.rst:199-216](), [README.md:134-136]()

## contextualbandits.evaluation

The evaluation module provides methods for assessing contextual bandit policy performance using partially-labeled data, which is crucial since traditional supervised learning metrics cannot be directly applied.

### Evaluation Methods

- **`evaluateRejectionSampling`**: Uses rejection sampling to estimate policy performance from logged data
- **`evaluateDoublyRobust`**: Combines multiple estimators for more robust policy evaluation  
- **`evaluateNCIS`**: Implements Normalized Capped Importance Sampling for policy evaluation
- **`evaluateFullyLabeled`**: Baseline evaluation method for cases with complete reward information

These methods enable comparing different contextual bandit algorithms and policies without requiring costly online A/B testing.

**Sources:** [docs/index.rst:218-247](), [README.md:138-141]()

## contextualbandits.linreg

The linear regression module provides specialized linear models designed for incremental learning in contextual bandit scenarios. Unlike standard scikit-learn models, these maintain the mathematical matrices needed for exact incremental updates.

### Key Classes

- **`LinearRegression`**: Maintains closed-form solution matrices for exact `partial_fit` updates
- **`ElasticNet`**: Regularized linear regression with L1 and L2 penalties, also supporting incremental fitting

These classes are specifically designed to work with the streaming/batch training modes of the online contextual bandit algorithms.

**Sources:** [docs/index.rst:251-268](), [README.md:145-146]()

## contextualbandits.utils

The utils module contains infrastructure classes and functions that support the main algorithms. This includes the multi-arm management system and base classes that provide common functionality across different algorithm types.

### Core Infrastructure

- **`_OneVsRest`**: Orchestrates multiple single-arm algorithms to handle multi-arm contextual bandit problems
- **`_BasePolicy`**: Abstract base class providing common interface and functionality for policy implementations
- Numerical utility functions for matrix operations, choice selection, and probability calculations

This module handles the complexity of managing multiple arms and provides the foundation for algorithm implementations.

**Sources:** Based on architectural diagrams and module relationships shown in other documentation

## Integration Patterns

The modules integrate through several common patterns:

1. **Policy Composition**: Online algorithms use `_OneVsRest` to decompose multi-arm problems into single-arm subproblems
2. **Evaluation Pipelines**: Evaluation methods take policy objects from online or off-policy modules as inputs  
3. **Incremental Learning**: Linear regression classes provide exact incremental updates for streaming contextual bandit scenarios
4. **Shared Infrastructure**: All modules leverage common utilities for numerical operations and data management

**Sources:** [README.md:143-146](), [docs/index.rst:254-255]()

---

