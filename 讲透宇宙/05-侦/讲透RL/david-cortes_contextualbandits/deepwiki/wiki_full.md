# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contextualbandits/__init__.py](contextualbandits/__init__.py)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)

</details>



This document provides an overview of the contextualbandits Python package, a comprehensive library for contextual bandit algorithms and evaluation methods. The package implements various online learning policies, off-policy learning techniques, and evaluation frameworks specifically designed for contextual bandit problems with discrete binary rewards.

For detailed documentation of specific algorithm implementations, see [Online Contextual Bandits](#2.1). For information about performance optimization and compiled extensions, see [Performance and Optimization](#4). For practical usage examples, see [Examples and Tutorials](#5).

## Package Purpose and Scope

The contextualbandits package addresses the contextual bandit problem, where an agent must choose actions (arms) based on contextual features while managing the exploration-exploitation tradeoff. The package focuses exclusively on discrete binary rewards `{0,1}` and scenarios where all arms observe the same contextual features.

The library serves three primary use cases:
- **Online learning**: Real-time policy optimization during data collection
- **Off-policy learning**: Learning from data collected by different policies  
- **Policy evaluation**: Assessing algorithm performance using partially-labeled data

Sources: [README.md:46-67](), [README.md:114-146]()

## System Architecture

The package is organized into four core modules that handle different aspects of the contextual bandit workflow:

```mermaid
graph TB
    subgraph "contextualbandits Package"
        Online["contextualbandits.online<br/>Online Learning Policies"]
        OffPolicy["contextualbandits.offpolicy<br/>Off-Policy Learning"]
        Evaluation["contextualbandits.evaluation<br/>Policy Evaluation"]
        LinReg["contextualbandits.linreg<br/>Linear Regression"]
    end
    
    subgraph "External Dependencies"
        SKLearn["scikit-learn<br/>Base Classifiers"]
        NumPy["NumPy<br/>Array Operations"]
        SciPy["SciPy<br/>Scientific Computing"]
    end
    
    subgraph "Performance Layer"
        CyUtils["_cy_utils.pyx<br/>Cython Utilities"]
        CppHelpers["cy_cpp_helpers.cpp<br/>C++ Extensions"]
        BLAS["BLAS/LAPACK<br/>Linear Algebra"]
    end
    
    Online --> LinReg
    Online --> CyUtils
    OffPolicy --> SKLearn
    Evaluation --> Online
    Evaluation --> OffPolicy
    
    LinReg --> CppHelpers
    CyUtils --> BLAS
    CppHelpers --> BLAS
    
    Online --> SKLearn
    Online --> NumPy
    LinReg --> NumPy
    OffPolicy --> SciPy
```

Sources: [contextualbandits/__init__.py:1-5](), [README.md:114-146]()

## Core Algorithm Classes

The package implements multiple algorithm families through specific class hierarchies. The main policy classes provide different approaches to the exploration-exploitation problem:

```mermaid
graph TD
    subgraph "Online Policy Classes"
        BootstrappedUCB["BootstrappedUCB<br/>Recommended UCB"]
        BootstrappedTS["BootstrappedTS<br/>Recommended Thompson Sampling"]
        LinUCB["LinUCB<br/>Linear UCB"]
        LinTS["LinTS<br/>Linear Thompson Sampling"]
        LogisticUCB["LogisticUCB<br/>Logistic UCB"]
        LogisticTS["LogisticTS<br/>Logistic Thompson Sampling"]
        AdaptiveGreedy["AdaptiveGreedy<br/>Adaptive Exploration"]
        EpsilonGreedy["EpsilonGreedy<br/>Epsilon-Greedy"]
    end
    
    subgraph "Off-Policy Classes"
        OffsetTree["OffsetTree<br/>Recommended Off-Policy"]
        DoublyRobustEstimator["DoublyRobustEstimator<br/>Doubly Robust Learning"]
    end
    
    subgraph "Evaluation Functions"
        EvalRejectionSampling["evaluateRejectionSampling"]
        EvalDoublyRobust["evaluateDoublyRobust"]
        EvalNCIS["evaluateNCIS"]
        EvalFullyLabeled["evaluateFullyLabeled"]
    end
    
    subgraph "Infrastructure"
        OneVsRest["_OneVsRest<br/>Multi-Arm Orchestrator"]
        BasePolicy["_BasePolicy<br/>Base Class"]
    end
    
    BootstrappedUCB --> OneVsRest
    BootstrappedTS --> OneVsRest
    LinUCB --> BasePolicy
    LinTS --> BasePolicy
    
    OffsetTree --> BasePolicy
    DoublyRobustEstimator --> BasePolicy
    
    EvalRejectionSampling --> BootstrappedUCB
    EvalDoublyRobust --> DoublyRobustEstimator
```

Sources: [docs/index.rst:56-95](), [docs/index.rst:198-216](), [docs/index.rst:218-248]()

## Problem Domain and Data Flow

The contextual bandit problem follows a specific iterative process that the package algorithms are designed to handle:

| Component | Description | Package Module |
|-----------|-------------|----------------|
| **Context** | Feature vector `X` for each observation | Input to all algorithms |
| **Actions** | Set of available arms/choices | Managed by `_OneVsRest` |
| **Rewards** | Binary feedback `{0,1}` for chosen action | Used for model updates |
| **Policy** | Algorithm for selecting actions | `contextualbandits.online` |
| **Evaluation** | Performance assessment methods | `contextualbandits.evaluation` |

The package handles three main problem variations:
- **Online learning**: Building policies during live data collection ([Online Contextual Bandits](#2.1))
- **Off-policy learning**: Learning from historical data collected by different policies ([Off-policy Learning](#2.2))  
- **Policy evaluation**: Comparing algorithm performance on partially-labeled data ([Policy Evaluation](#2.3))

Sources: [README.md:50-66](), [README.md:114-146]()

## Key Features and Capabilities

### Algorithm Implementations
- **Thompson Sampling**: `BootstrappedTS`, `LinTS`, `LogisticTS`, `ParametricTS`, `PartitionedTS`
- **Upper Confidence Bound**: `BootstrappedUCB`, `LinUCB`, `LogisticUCB`, `PartitionedUCB`
- **Exploration Strategies**: `EpsilonGreedy`, `AdaptiveGreedy`, `ExploreFirst`, `ActiveExplorer`
- **Off-policy Methods**: `OffsetTree`, `DoublyRobustEstimator`

### Performance Optimizations
- **Compiled Extensions**: Cython code in `_cy_utils.pyx` for numerical operations
- **C++ Integration**: Native code in `cy_cpp_helpers.cpp` for critical paths
- **Linear Algebra**: Direct BLAS/LAPACK integration for matrix operations
- **Streaming Support**: Incremental learning via `partial_fit` methods

### Specialized Linear Regression
The `contextualbandits.linreg` module provides `LinearRegression` and `ElasticNet` classes optimized for contextual bandits:
- **Exact incremental updates**: `partial_fit` produces identical results to batch fitting
- **Matrix state preservation**: Maintains internal matrices for efficient updates
- **Float/double precision**: Separate implementations for different precision requirements

Sources: [README.md:96-111](), [README.md:143-146](), [docs/index.rst:254-269]()

## Installation and Dependencies

The package requires C/C++ compilers for compilation of Cython extensions and C++ helper functions. Key dependencies include:

- **NumPy** ≥2.0.0 for array operations
- **scikit-learn** ≥0.22 for base classifiers  
- **SciPy** for scientific computing functions
- **BLAS/LAPACK** libraries for optimized linear algebra

Installation uses a custom build system in `setup.py` that handles:
- Cython compilation with optimization flags
- C++ extension building with OpenMP support
- Architecture-specific optimizations via `-march=native` (configurable)

Sources: [README.md:9-43](), [docs/index.rst:14-24]()

## Usage Recommendations

For users getting started with the package:

| Use Case | Recommended Algorithm | Module |
|----------|----------------------|---------|
| **Online learning** | `BootstrappedUCB` | `contextualbandits.online` |
| **Off-policy learning** | `OffsetTree` or `SeparateClassifiers` | `contextualbandits.offpolicy` |
| **Linear problems** | `LinUCB` or `LinTS` | `contextualbandits.online` |
| **Policy evaluation** | `evaluateDoublyRobust` | `contextualbandits.evaluation` |

The package prioritizes research flexibility over speed and is designed for both algorithm prototyping and comparative studies. For serialization, use `cloudpickle` or `dill` instead of standard `pickle` due to the compiled extensions.

Sources: [docs/index.rst:59](), [docs/index.rst:201](), [README.md:151-162](), [README.md:165-172]()

---

# Page: Core Modules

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

# Page: Online Contextual Bandits

# Online Contextual Bandits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/online.py](contextualbandits/online.py)
- [contextualbandits/utils.py](contextualbandits/utils.py)

</details>



This document covers the online contextual bandit learning algorithms implemented in the `contextualbandits.online` module. These algorithms learn from partially labeled data in real-time, balancing exploration and exploitation to maximize cumulative rewards. For off-policy evaluation methods, see [2.2](#2.2). For policy evaluation techniques, see [2.3](#2.3).

## Architecture Overview

The online contextual bandits system is built around a hierarchical class structure that provides common functionality through base classes and implements specific algorithms through concrete policy classes.

### Core Class Hierarchy

```mermaid
classDiagram
    class _BasePolicy {
        +nchoices: int
        +choice_names: array
        +base_algorithm: object
        +beta_prior: tuple
        +smoothing: tuple
        +random_state: Generator
        +fit(X, a, r)
        +partial_fit(X, a, r)
        +decision_function(X)
        +topN(X, n)
        +add_arm()
        +drop_arm()
    }
    
    class _BasePolicyWithExploit {
        +predict(X, exploit, output_score)
        +_exploit(X)
    }
    
    class _ActivePolicy {
        +_get_grad_norms: function
        +_rand_grad_norms: function
        +_crit_active(X, pred, grad_crit)
        +reset_active_choice()
    }
    
    class BootstrappedUCB {
        +nsamples: int
        +percentile: int
        +batch_sample_method: str
        +reset_percentile()
    }
    
    class BootstrappedTS {
        +nsamples: int
        +sample_unique: bool
        +sample_weighted: bool
    }
    
    class LogisticUCB {
        +percentile: int
        +lambda_: float
        +fit_intercept: bool
        +reset_percentile()
    }
    
    class LogisticTS {
        +sample_from: str
        +multiplier: float
        +n_presampled: int
    }
    
    class EpsilonGreedy {
        +explore_prob: float
        +decay: float
        +reset_epsilon()
    }
    
    class SeparateClassifiers {
        +decision_function_std(X)
        +predict_proba_separate(X)
    }
    
    class AdaptiveGreedy {
        +window_size: int
        +percentile: int
        +initial_thr: float
        +active_choice: str
    }
    
    _BasePolicy <|-- _BasePolicyWithExploit
    _BasePolicy <|-- _ActivePolicy
    _BasePolicy <|-- SeparateClassifiers
    _BasePolicy <|-- EpsilonGreedy
    _BasePolicyWithExploit <|-- BootstrappedUCB
    _BasePolicyWithExploit <|-- BootstrappedTS
    _BasePolicyWithExploit <|-- LogisticUCB
    _BasePolicyWithExploit <|-- LogisticTS
    _ActivePolicy <|-- AdaptiveGreedy
```

**Sources:** [contextualbandits/online.py:28-61](), [contextualbandits/online.py:559-598](), [contextualbandits/online.py:1571-1678]()

### Core Processing Pipeline

```mermaid
flowchart TD
    Input["Input Data<br/>(X, a, r)"] --> FitInput["_check_fit_input()"]
    FitInput --> OneVsRest["_OneVsRest<br/>Multi-arm orchestrator"]
    
    OneVsRest --> FilterArm["_filter_arm_data()<br/>per arm"]
    FilterArm --> BaseAlgo["base_algorithm.fit()<br/>or partial_fit()"]
    BaseAlgo --> UpdateCounters["Update beta_counters<br/>and smoothing counters"]
    
    subgraph "Prediction Pipeline"
        PredInput["X (features)"] --> DecisionFunc["decision_function()"]
        DecisionFunc --> ScoreMatrix["_score_matrix()"]
        ScoreMatrix --> PolicySpecific{{"Policy-specific<br/>scoring"}}
        
        PolicySpecific -->|BootstrappedUCB| Percentile["percentile selection"]
        PolicySpecific -->|BootstrappedTS| RandomSample["random sample selection"]  
        PolicySpecific -->|LogisticUCB| ConfidenceInterval["confidence interval"]
        PolicySpecific -->|EpsilonGreedy| EpsilonLogic["epsilon exploration"]
        
        Percentile --> ApplySmoothing["_apply_smoothing()"]
        RandomSample --> ApplySmoothing
        ConfidenceInterval --> ApplySmoothing
        EpsilonLogic --> ApplySmoothing
        
        ApplySmoothing --> FinalPred["Predicted arms"]
    end
    
    UpdateCounters --> PredInput
```

**Sources:** [contextualbandits/online.py:371-431](), [contextualbandits/online.py:469-506](), [contextualbandits/utils.py:699-889]()

## Policy Classes

### Bootstrapped Policies

The bootstrapped policies use multiple models trained on different bootstrap samples to estimate uncertainty.

| Class | Purpose | Key Parameters | Line Range |
|-------|---------|----------------|------------|
| `BootstrappedUCB` | Upper confidence bound via percentiles | `nsamples`, `percentile`, `batch_sample_method` | [599-757]() |
| `BootstrappedTS` | Thompson sampling via random selection | `nsamples`, `sample_unique`, `sample_weighted` | [758-913]() |

#### BootstrappedUCB Implementation

```mermaid
flowchart LR
    BaseAlgo["base_algorithm"] --> Bootstrap["_BootstrappedClassifier_*"]
    Bootstrap --> MultipleSamples["nsamples models<br/>trained on different<br/>bootstrap samples"]
    MultipleSamples --> PredMatrix["Prediction matrix<br/>(n_obs × nsamples)"]
    PredMatrix --> Percentile["np.percentile(pred, percentile)"]
    Percentile --> UCB["Upper confidence bound"]
```

**Sources:** [contextualbandits/online.py:79-131](), [contextualbandits/utils.py:447-563]()

### Linear Policies

Linear policies use specialized linear models with analytical confidence bounds.

| Class | Method | Confidence Estimation | Line Range |
|-------|--------|----------------------|------------|
| `LogisticUCB` | Logistic regression | Variance-covariance matrix | [914-1047]() |
| `LogisticTS` | Logistic regression | Coefficient sampling or CI sampling | [1048-1196]() |
| `LinUCB` | Linear regression | Analytical bounds via `LinearRegression` | Referenced via utils |
| `LinTS` | Linear regression | Thompson sampling via `LinearRegression` | Referenced via utils |

### Exploration Strategies

| Class | Strategy | Key Features | Line Range |
|-------|----------|-------------|------------|
| `EpsilonGreedy` | Random exploration with probability ε | Decaying exploration rate | [1380-1569]() |
| `AdaptiveGreedy` | Threshold-based adaptive exploration | Dynamic thresholds, active learning | [1682-2198]() |
| `SeparateClassifiers` | Pure exploitation per arm | Separate models, no exploration heuristic | [1197-1379]() |

### Epsilon-Greedy Decision Flow

```mermaid
flowchart TD
    Input["X (features)"] --> GetScores["_oracles.decision_function(X)"]
    GetScores --> BestArm["argmax(scores)"]
    BestArm --> ExploreCheck{"random() <= explore_prob?"}
    
    ExploreCheck -->|Yes| RandomArm["random.integers(nchoices)"]
    ExploreCheck -->|No| KeepBest["Keep best arm"]
    
    RandomArm --> UpdateProb["explore_prob *= decay"]
    KeepBest --> UpdateProb
    UpdateProb --> FinalPred["Final prediction"]
```

**Sources:** [contextualbandits/online.py:1519-1568]()

## Base Class Functionality

### Common Parameters and Methods

The `_BasePolicy` base class provides essential functionality shared across all policy implementations:

| Method | Purpose | Key Features |
|--------|---------|-------------|
| `fit(X, a, r)` | Train on batch data | Uses `_OneVsRest` orchestrator |
| `partial_fit(X, a, r)` | Incremental training | Requires `batch_train=True` |
| `decision_function(X)` | Get arm scores | Returns score matrix (n_samples × nchoices) |
| `predict(X)` | Select arms | Policy-specific selection logic |
| `add_arm()` | Add new arm dynamically | Maintains all internal state |
| `drop_arm()` | Remove existing arm | Updates indices and counters |

**Sources:** [contextualbandits/online.py:28-369]()

### Multi-Arm Orchestration

The `_OneVsRest` class in `utils.py` handles the coordination of multiple binary classifiers:

```mermaid
flowchart TB
    subgraph "_OneVsRest Orchestrator"
        InitAlgos["Initialize base_algorithm<br/>copies per arm"]
        FilterData["_filter_arm_data()<br/>for each arm"]
        FitModels["fit() or partial_fit()<br/>per arm in parallel"]
        UpdateBeta["_update_beta_counters()<br/>track arm statistics"]
        
        InitAlgos --> FilterData
        FilterData --> FitModels
        FitModels --> UpdateBeta
    end
    
    subgraph "Prediction Phase"
        DecisionSingle["_decision_function_single()<br/>per arm in parallel"]
        ApplySmoothingCall["_apply_smoothing()<br/>with counters"]
        DecisionSingle --> ApplySmoothingCall
    end
    
    UpdateBeta --> DecisionSingle
```

**Sources:** [contextualbandits/utils.py:699-1042]()

## Key Algorithms

### Beta Prior and Smoothing

Both beta priors and smoothing help handle arms with limited data:

| Parameter | Type | Purpose | Default Calculation |
|-----------|------|---------|-------------------|
| `beta_prior` | `((a,b), n)` | Random scores for arms with <n observations | `((2/log2(nchoices), 4), 2)` |
| `smoothing` | `(a,b)` | Smooth predictions as `(pred*count + a)/(count + b)` | None |

**Sources:** [contextualbandits/utils.py:132-181](), [contextualbandits/utils.py:310-318]()

### Bootstrap Sampling Methods

For online learning, bootstrap samples are simulated using:

| Method | Distribution | Use Case |
|--------|-------------|----------|
| `'gamma'` | Gamma(1,1) weights | More stable online bootstrap |
| `'poisson'` | Poisson(1) repetitions | Theoretical bootstrap approximation |

**Sources:** [contextualbandits/utils.py:487-515]()

## Integration Points

### Required Base Algorithm Interface

Base algorithms must implement at least one of:

1. `predict_proba(X)` → `(n_samples, 2)` with probabilities summing to 1
2. `decision_function(X)` → `(n_samples,)` with unbounded outputs  
3. `predict(X)` → `(n_samples,)` with values in [0,1]

**Sources:** [contextualbandits/utils.py:95-121]()

### Parallel Processing

Most policies support parallel execution via `njobs` parameter:

- **Arm-level parallelization**: Fits different arms simultaneously
- **Sample-level parallelization**: For bootstrapped methods, fits different samples simultaneously  
- **Prediction parallelization**: Generates predictions across arms in parallel

**Sources:** [contextualbandits/online.py:704-717](), [contextualbandits/utils.py:786-788]()

### Memory Management

For streaming applications, the `refit_buffer` system maintains observation reserves:

```mermaid
flowchart TD
    NewObs["New observations"] --> BufferCheck{"Buffer full?"}
    BufferCheck -->|No| AddToReserve["Add to reserve"]
    BufferCheck -->|Yes| RandomReplace["Random replacement"]
    
    AddToReserve --> CallPartialFit["partial_fit(reserve + new)"]
    RandomReplace --> CallPartialFit
    
    CallPartialFit --> BufferFull{"Reserve >= refit_buffer?"}
    BufferFull -->|Yes| UsePartialFit["Use partial_fit()"]
    BufferFull -->|No| UseFit["Use fit() with all data"]
```

**Sources:** [contextualbandits/utils.py:579-697]()

---

# Page: Off-policy Learning

# Off-policy Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/offpolicy.py](contextualbandits/offpolicy.py)

</details>



This document covers the off-policy learning module (`contextualbandits.offpolicy`), which provides algorithms for learning policies from data collected by different policies. The module implements two main approaches: Doubly Robust Estimation and Offset Tree learning.

For online contextual bandit algorithms that learn policies directly from interactions, see [Online Contextual Bandits](#2.1). For evaluating and comparing policies, see [Policy Evaluation](#2.3).

## Overview

The off-policy learning module addresses scenarios where you have historical data collected from one policy (exploration policy) but want to learn a new, potentially better policy. This is common in real-world applications where you cannot afford to explore randomly but need to leverage existing logged data.

The module provides two complementary approaches:
- **DoublyRobustEstimator**: Converts off-policy learning into cost-sensitive classification using reward estimation and importance weighting
- **OffsetTree**: Uses a binary tree structure to partition the action space and learn from partial feedback

## Module Architecture

```mermaid
graph TB
    subgraph "Off-Policy Learning Module"
        DR["DoublyRobustEstimator"]
        OT["OffsetTree"]
    end
    
    subgraph "External Dependencies"
        CS["costsensitive package"]
        ROVR["RegressionOneVsRest"]
        WAP["WeightedAllPairs"]
        BT["_BinTree"]
    end
    
    subgraph "Internal Dependencies"
        Utils["contextualbandits.utils"]
        Online["contextualbandits.online.SeparateClassifiers"]
        CheckFuncs["_check_* validation functions"]
        Predictors["_OnePredictor, _ZeroPredictor, _RandomPredictor"]
    end
    
    subgraph "Base Algorithms"
        BaseClass["Binary Classifier"]
        BaseReg["Regressor"]
    end
    
    DR --> ROVR
    DR --> WAP
    DR --> Online
    OT --> BT
    OT --> Predictors
    
    ROVR --> CS
    WAP --> CS
    BT --> CS
    
    DR --> Utils
    OT --> Utils
    Utils --> CheckFuncs
    Utils --> Predictors
    
    DR --> BaseClass
    DR --> BaseReg
    OT --> BaseClass
```

Sources: [contextualbandits/offpolicy.py:1-417]()

## DoublyRobustEstimator

The `DoublyRobustEstimator` implements the doubly robust approach for off-policy learning, which combines reward estimation with importance weighting to create a cost-sensitive classification problem.

### Algorithm Workflow

```mermaid
flowchart TD
    Input["Historical Data<br/>(X, a, r, p)"]
    
    subgraph "Reward Estimation"
        EstType{"Reward Estimator Type"}
        EstType -->|Array| DirectEst["Direct Estimates<br/>reward_estimator"]
        EstType -->|SeparateClassifiers| SepClass["predict_proba_separate()"]
        EstType -->|Classifier| FitSep["Fit SeparateClassifiers<br/>to (X, a, r)"]
    end
    
    subgraph "Doubly Robust Correction"
        RewardMatrix["Reward Matrix C<br/>(n_samples, n_choices)"]
        Correction["Apply DR Correction<br/>C[i,a[i]] += (l[i] - C[i,a[i]]) / p[i]"]
        HandleInvalid["Handle Invalid Predictions<br/>Beta(3,1) or Beta(1,3)"]
    end
    
    subgraph "Cost-Sensitive Learning"
        Method{"Method Selection"}
        Method -->|'rovr'| ROVR["RegressionOneVsRest"]
        Method -->|'wap'| WAP["WeightedAllPairs"]
    end
    
    Output["Trained Policy<br/>oracle.fit(X, C)"]
    
    Input --> EstType
    DirectEst --> RewardMatrix
    SepClass --> RewardMatrix
    FitSep --> RewardMatrix
    
    RewardMatrix --> Correction
    Correction --> HandleInvalid
    HandleInvalid --> Method
    
    ROVR --> Output
    WAP --> Output
```

Sources: [contextualbandits/offpolicy.py:13-266]()

### Key Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `__init__` | Initialize estimator | `base_algorithm`, `reward_estimator`, `nchoices`, `method` | - |
| `fit` | Train on historical data | `X`, `a`, `r`, `p` | - |
| `predict` | Choose actions for new data | `X` | Action indices |
| `decision_function` | Get action scores | `X` | Score matrix |

The reward estimation process supports multiple input types:

```mermaid
graph LR
    subgraph "Reward Estimator Types"
        Array["np.ndarray<br/>(n_samples, n_choices)"]
        SepCls["SeparateClassifiers<br/>(fitted)"]
        Classifier["Classifier with<br/>predict_proba method"]
    end
    
    subgraph "Processing"
        Array --> Direct["Direct Usage"]
        SepCls --> ProbaSep["predict_proba_separate()"]
        Classifier --> FitNew["Fit new SeparateClassifiers"]
    end
    
    subgraph "Output"
        Direct --> RewardEst["Reward Estimates"]
        ProbaSep --> RewardEst
        FitNew --> RewardEst
    end
```

Sources: [contextualbandits/offpolicy.py:191-203]()

## OffsetTree

The `OffsetTree` algorithm learns by constructing a binary tree that partitions the action space and fits binary classifiers at each internal node.

### Tree Structure and Learning

```mermaid
graph TD
    subgraph "Binary Tree Structure"
        Root["Root Node<br/>All Actions"]
        L1L["Left Subtree<br/>Actions Subset 1"]
        L1R["Right Subtree<br/>Actions Subset 2"]
        L2LL["Action Group A"]
        L2LR["Action Group B"]
        L2RL["Action Group C"]
        L2RR["Action Group D"]
    end
    
    subgraph "Node Classifiers"
        C0["Binary Classifier 0<br/>_oracles[0]"]
        C1["Binary Classifier 1<br/>_oracles[1]"]
        C2["Binary Classifier 2<br/>_oracles[2]"]
    end
    
    Root --> L1L
    Root --> L1R
    L1L --> L2LL
    L1L --> L2LR
    L1R --> L2RL
    L1R --> L2RR
    
    Root -.-> C0
    L1L -.-> C1
    L1R -.-> C2
```

Sources: [contextualbandits/offpolicy.py:268-417]()

### Training Process

The training process creates weighted binary classification problems at each node:

```mermaid
flowchart TD
    Start["Training Data<br/>(X, a, r, p)"]
    
    subgraph "For Each Tree Node"
        Filter["Filter observations<br/>np.in1d(a, node_actions)"]
        Transform["Transform labels<br/>y = in_node_subset(a)"]
        Weight["Compute weights<br/>w = (0.5 - r) / p"]
        Adjust["Adjust for r >= 0.5<br/>y_flip, w_adjust"]
    end
    
    subgraph "Special Cases"
        NoData["No Data<br/>_RandomPredictor"]
        AllPos["All Positive<br/>_OnePredictor"]
        AllNeg["All Negative<br/>_ZeroPredictor"]
        Normal["Normal Case<br/>classifier.fit()"]
    end
    
    Start --> Filter
    Filter --> Transform
    Transform --> Weight
    Weight --> Adjust
    
    Adjust --> NoData
    Adjust --> AllPos
    Adjust --> AllNeg
    Adjust --> Normal
```

Sources: [contextualbandits/offpolicy.py:351-376]()

### Prediction Process

Predictions traverse the tree from root to leaf:

```mermaid
flowchart TD
    Input["New Observation X[i]"]
    CurrentNode["curr_node = 0<br/>(root)"]
    
    Predict["oracle.predict(X[i])"]
    
    Decision{"Prediction Result"}
    Decision -->|True| GoRight["curr_node = right_child"]
    Decision -->|False| GoLeft["curr_node = left_child"]
    
    CheckLeaf{"Is Leaf Node?<br/>(curr_node <= 0)"}
    CheckLeaf -->|Yes| Return["Return -curr_node<br/>(action index)"]
    CheckLeaf -->|No| Predict
    
    Input --> CurrentNode
    CurrentNode --> Predict
    GoRight --> CheckLeaf
    GoLeft --> CheckLeaf
```

Sources: [contextualbandits/offpolicy.py:405-416]()

## Dependencies and Integration

Both algorithms depend on the external `costsensitive` package and integrate with other components:

### External Dependencies

| Package | Classes Used | Purpose |
|---------|-------------|---------|
| `costsensitive` | `RegressionOneVsRest`, `WeightedAllPairs` | Cost-sensitive classification methods |
| `costsensitive` | `_BinTree` | Binary tree structure for OffsetTree |

### Internal Integration

```mermaid
graph LR
    subgraph "Validation Functions"
        CheckConstructor["_check_constructor_input"]
        CheckFit["_check_fit_input"]
        CheckX["_check_X_input"]
        Check1D["_check_1d_inp"]
        CheckBeta["_check_beta_prior"]
        CheckSmooth["_check_smoothing"]
        CheckJobs["_check_njobs"]
        CheckRand["_check_random_state"]
    end
    
    subgraph "Predictor Classes"
        OnePred["_OnePredictor"]
        ZeroPred["_ZeroPredictor"]
        RandPred["_RandomPredictor"]
    end
    
    subgraph "Online Module"
        SepClass["SeparateClassifiers"]
    end
    
    DR[DoublyRobustEstimator] --> CheckConstructor
    DR --> CheckBeta
    DR --> CheckSmooth
    DR --> SepClass
    
    OT[OffsetTree] --> CheckConstructor
    OT --> OnePred
    OT --> ZeroPred
    OT --> RandPred
```

Sources: [contextualbandits/offpolicy.py:4-6](), [contextualbandits/offpolicy.py:370-374]()

## Usage Patterns

### DoublyRobustEstimator Configuration

The estimator supports different configurations based on the method and reward estimator:

| Configuration | Method | Base Algorithm Requirements | Reward Estimator |
|---------------|--------|----------------------------|------------------|
| Regression One-vs-Rest | `'rovr'` | Regressor with fit/predict | Any supported type |
| Weighted All-Pairs | `'wap'` | Binary classifier with sample weights | Any supported type |

### Parameter Tuning

Key parameters for both algorithms:

- **`c`**: Multiplier for exploration policy scores [contextualbandits/offpolicy.py:137-138](), [contextualbandits/offpolicy.py:310-311]()
- **`pmin`**: Minimum clip value for scores [contextualbandits/offpolicy.py:139-140](), [contextualbandits/offpolicy.py:312-313]()
- **`handle_invalid`**: Whether to handle invalid reward estimates (DoublyRobustEstimator only) [contextualbandits/offpolicy.py:205-207]()

Sources: [contextualbandits/offpolicy.py:125-162](), [contextualbandits/offpolicy.py:300-318]()

---

# Page: Policy Evaluation

# Policy Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/evaluation.py](contextualbandits/evaluation.py)
- [example/policy_evaluation.ipynb](example/policy_evaluation.ipynb)

</details>



## Purpose and Scope

This document covers the policy evaluation module in the contextualbandits package, which provides methods for assessing the performance of contextual bandit policies when full reward information is not available. The evaluation module implements statistical methods to estimate policy performance from biased historical data collected by different policies.

For information about online learning policies themselves, see [Online Contextual Bandits](#2.1). For off-policy learning methods, see [Off-policy Learning](#2.2).

## Evaluation Methods Overview

The evaluation module provides four primary methods for policy assessment, each designed for different data availability scenarios:

| Method | Function | Use Case | Data Requirements |
|--------|----------|----------|------------------|
| Rejection Sampling | `evaluateRejectionSampling` | Random exploration data | Actions chosen randomly |
| Doubly Robust | `evaluateDoublyRobust` | Biased historical data | Reward estimator + action probabilities |
| Fully Labeled | `evaluateFullyLabeled` | Complete reward information | Full reward matrix |
| NCIS | `evaluateNCIS` | Biased data with scores | Policy score estimates |

```mermaid
graph TD
    subgraph "Policy Evaluation System"
        EvalModule["evaluation.py"]
        
        EvalModule --> RejSamp["evaluateRejectionSampling()"]
        EvalModule --> DoubRob["evaluateDoublyRobust()"]
        EvalModule --> FullLab["evaluateFullyLabeled()"]
        EvalModule --> NCIS["evaluateNCIS()"]
    end
    
    subgraph "Data Input Types"
        RandomData["Random Action Data"]
        BiasedData["Biased Historical Data"]
        FullData["Fully Labeled Data"]
        ScoreData["Policy Score Data"]
    end
    
    subgraph "Policy Integration"
        OnlinePolicy["online.SeparateClassifiers"]
        OffPolicy["offpolicy methods"]
        CustomPolicy["Custom Policy Objects"]
    end
    
    RandomData --> RejSamp
    BiasedData --> DoubRob
    FullData --> FullLab
    ScoreData --> NCIS
    
    OnlinePolicy --> RejSamp
    OnlinePolicy --> DoubRob
    OffPolicy --> DoubRob
    CustomPolicy --> RejSamp
```

**Title: Policy Evaluation Architecture and Data Flow**

Sources: [contextualbandits/evaluation.py:1-431]()

## Core Evaluation Functions

### Function Signatures and Parameters

The evaluation module exports four main functions through its `__all__` declaration:

```mermaid
graph LR
    subgraph "Core Evaluation API"
        API["__all__ = ['evaluateRejectionSampling', 'evaluateDoublyRobust', 'evaluateFullyLabeled', 'evaluateNCIS']"]
        
        API --> RejSamp["evaluateRejectionSampling(policy, X, a, r, online, partial_fit, start_point_online, random_state, batch_size)"]
        API --> DoubRob["evaluateDoublyRobust(pred, X, a, r, p, reward_estimator, nchoices, handle_invalid, c, pmin, random_state)"]
        API --> FullLab["evaluateFullyLabeled(policy, X, y_onehot, online, shuffle, update_freq, random_state)"]
        API --> NCIS["evaluateNCIS(est, r, p, cmin, cmax)"]
    end
    
    subgraph "Input Validation"
        CheckFit["_check_fit_input(X, a, r)"]
        Check1D["_check_1d_inp()"]
        CheckX["_check_X_input()"]
        CheckRand["_check_random_state()"]
    end
    
    RejSamp --> CheckFit
    DoubRob --> CheckFit
    DoubRob --> Check1D
    FullLab --> CheckRand
    NCIS --> Check1D
```

**Title: Evaluation Function API Structure**

Sources: [contextualbandits/evaluation.py:8-9](), [contextualbandits/evaluation.py:4-5]()

## Rejection Sampling Evaluation

### Method Implementation

The `evaluateRejectionSampling` function implements unbiased policy evaluation when actions were chosen randomly. It supports both online and offline policy evaluation modes.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `policy` | object | Policy with `predict` method (and `fit` for online) |
| `online` | bool | Whether to refit policy as evaluation progresses |
| `partial_fit` | bool | Use incremental fitting for online policies |
| `start_point_online` | str/int | Starting point for online evaluation |
| `batch_size` | int | Batch size for online evaluation |

```mermaid
flowchart TD
    Start["evaluateRejectionSampling()"] --> CheckOnline{"online == True?"}
    
    CheckOnline -->|False| OfflineMode["policy.predict(X)"]
    CheckOnline -->|True| OnlineMode["Online Evaluation Loop"]
    
    OfflineMode --> Match["pred == a"]
    Match --> OfflineResult["return (mean(r[match]), sum(match))"]
    
    OnlineMode --> InitPolicy["policy.fit(X[:0], a[:0], r[:0])"]
    InitPolicy --> BatchLoop["For each batch"]
    BatchLoop --> PredictBatch["would_choose = policy.predict(X_batch)"]
    PredictBatch --> CheckMatch["in_sample = (would_choose == a_batch)"]
    CheckMatch --> UpdateStats["cum_r += r_batch[in_sample].sum()"]
    UpdateStats --> FitDecision{"partial_fit?"}
    
    FitDecision -->|True| PartialFit["policy.partial_fit(X_batch[selected], a_batch[selected], r_batch[selected])"]
    FitDecision -->|False| FullFit["policy.fit(X[ix_fit], a[ix_fit], r[ix_fit])"]
    
    PartialFit --> BatchLoop
    FullFit --> BatchLoop
    BatchLoop -->|Complete| OnlineResult["return (cum_r/cum_n, cum_n)"]
```

**Title: Rejection Sampling Evaluation Flow**

Sources: [contextualbandits/evaluation.py:11-127]()

### Online vs Offline Evaluation Modes

The function handles two distinct evaluation paradigms:

**Offline Mode** [contextualbandits/evaluation.py:77-80]():
- Policy predictions made on entire dataset
- Simple matching of predictions with actual actions
- Returns mean reward for matching cases

**Online Mode** [contextualbandits/evaluation.py:81-127]():
- Sequential evaluation with policy refitting
- Supports both `fit` and `partial_fit` methods
- Uses configurable batch processing with progress tracking via `tqdm`

## Doubly Robust Evaluation

### Reward Estimation Integration

The `evaluateDoublyRobust` function combines reward estimation with importance weighting to handle biased data. It accepts multiple types of reward estimators:

| Estimator Type | Interface | Usage |
|----------------|-----------|--------|
| Pre-computed Array | `np.ndarray` shape `(n_samples, 2)` | Direct reward estimates |
| SeparateClassifiers | `predict_proba_separate` method | Contextual bandit classifier |
| Generic Classifier | `predict_proba` method | Wrapped in `SeparateClassifiers` |

```mermaid
graph TD
    subgraph "Doubly Robust Implementation"
        DREntry["evaluateDoublyRobust()"]
        DREntry --> ValidateInputs["Validate X, a, r, p, pred"]
        ValidateInputs --> CheckEstimator{"reward_estimator type?"}
        
        CheckEstimator -->|"np.ndarray"| DirectArray["rhat_new = reward_estimator[:, 0]<br/>rhat_old = reward_estimator[:, 1]"]
        CheckEstimator -->|"has predict_proba_separate"| SepClass["rhat = reward_estimator.predict_proba_separate(X)<br/>Extract by indices"]
        CheckEstimator -->|"has predict_proba"| WrapClass["reward_estimator = SeparateClassifiers(reward_estimator, nchoices)<br/>reward_estimator.fit(X, a, r)"]
        
        DirectArray --> HandleInvalid{"handle_invalid?"}
        SepClass --> HandleInvalid
        WrapClass --> SepClass
        
        HandleInvalid -->|True| ReplaceExtreme["Replace 0/1 values with Beta(3,1) or Beta(1,3)"]
        HandleInvalid -->|False| AdjustProbs["Apply c and pmin to probabilities"]
        ReplaceExtreme --> AdjustProbs
        
        AdjustProbs --> ComputeDR["actions_matching = pred == a<br/>out = rhat_new<br/>out[actions_matching] += (r - rhat_old) / p"]
        ComputeDR --> ReturnMean["return np.mean(out)"]
    end
```

**Title: Doubly Robust Estimation Process**

Sources: [contextualbandits/evaluation.py:130-261]()

### Invalid Prediction Handling

The method includes special handling for degenerate reward predictions [contextualbandits/evaluation.py:246-250]():

- Replaces predictions of exactly 1.0 with `Beta(3,1)` samples
- Replaces predictions of exactly 0.0 with `Beta(1,3)` samples  
- Prevents numerical instabilities in importance weighting

## Fully Labeled Evaluation

### Sequential Policy Assessment

The `evaluateFullyLabeled` function evaluates policies on complete reward matrices, simulating online learning scenarios:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CheckShuffle: Data preparation
    CheckShuffle --> ShuffleData: shuffle == True
    CheckShuffle --> SeedBatch: shuffle == False
    ShuffleData --> SeedBatch
    
    SeedBatch --> RandomActions: Generate random actions for first batch
    RandomActions --> InitialFit: policy.partial_fit() or policy.fit()
    InitialFit --> MainLoop
    
    MainLoop --> PredictBatch: policy.predict(batch_features)
    PredictBatch --> ExtractRewards: Get rewards from y_onehot
    ExtractRewards --> UpdatePolicy: Refit policy with new data
    UpdatePolicy --> RecordRewards: Track batch performance
    RecordRewards --> CheckComplete: More batches?
    CheckComplete --> MainLoop: Yes
    CheckComplete --> ComputeMeans: No
    ComputeMeans --> [*]
```

**Title: Fully Labeled Evaluation State Machine**

Sources: [contextualbandits/evaluation.py:263-361]()

## NCIS (Normalized Capped Importance Sampling)

### Implementation Limitations

The `evaluateNCIS` function implements an approximation of Normalized Capped Importance Sampling with important theoretical limitations documented in the code:

> "This implementation is theoretically incorrect as this whole library doesn't follow the paradigm of producing probabilities of choosing actions... Instead, it uses estimated expected rewards" [contextualbandits/evaluation.py:372-379]()

### Weight Computation and Capping

The method applies importance weighting with configurable bounds:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `cmin` | 1e-8 | Minimum importance weight |
| `cmax` | 1e3 | Maximum importance weight (observations above discarded) |

```mermaid
graph LR
    subgraph "NCIS Weight Computation"
        Inputs["est, p, r arrays"]
        Inputs --> ComputeWeights["w = np.clip(est / p, a_min=cmin, a_max=None)"]
        ComputeWeights --> FilterMax["take = w <= cmax"]
        FilterMax --> WeightedSum["np.dot(w[take], r[take]) / np.sum(w[take])"]
        WeightedSum --> Result["Final NCIS estimate"]
    end
```

**Title: NCIS Weight Computation Process**

Sources: [contextualbandits/evaluation.py:363-430]()

## Integration with Policy Classes

### Supported Policy Interfaces

The evaluation functions work with different policy object types through duck typing:

| Required Method | Used By | Purpose |
|-----------------|---------|---------|
| `predict` | All functions | Action selection |
| `fit` | Online evaluation | Full model retraining |
| `partial_fit` | Online evaluation | Incremental learning |
| `predict_proba_separate` | Doubly Robust | Separate arm probability estimates |

```mermaid
classDiagram
    class EvaluationMethods {
        +evaluateRejectionSampling()
        +evaluateDoublyRobust()
        +evaluateFullyLabeled()
        +evaluateNCIS()
    }
    
    class PolicyInterface {
        <<interface>>
        +predict(X)
        +fit(X, a, r)
        +partial_fit(X, a, r)
    }
    
    class SeparateClassifiers {
        +predict(X)
        +fit(X, a, r)
        +partial_fit(X, a, r)
        +predict_proba_separate(X)
    }
    
    class GenericClassifier {
        +predict_proba(X)
    }
    
    EvaluationMethods --> PolicyInterface
    SeparateClassifiers ..|> PolicyInterface
    EvaluationMethods --> SeparateClassifiers
    EvaluationMethods --> GenericClassifier
```

**Title: Policy Interface Requirements for Evaluation**

Sources: [contextualbandits/evaluation.py:24-26](), [contextualbandits/evaluation.py:231-240](), [contextualbandits/evaluation.py:270-271]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/utils.py](contextualbandits/utils.py)

</details>



This document covers the utility classes and infrastructure components that support the main contextual bandit algorithms. These components handle multi-arm orchestration, input validation, base predictor implementations, and memory management for the online learning system. For information about the high-level online bandit policies that use this infrastructure, see [Online Contextual Bandits](#2.1). For details about the linear regression backend, see [Linear Regression System](#3).

## Multi-arm Orchestration

The core infrastructure component is the `_OneVsRest` class, which orchestrates multiple single-arm predictors in a one-versus-rest fashion. This class handles the conversion from multi-arm contextual bandit problems to multiple binary classification problems.

```mermaid
graph TD
    A["_OneVsRest"] --> B["algos: List[Predictor]"]
    A --> C["rng_arm: List[RandomState]"]
    A --> D["buffer: List[_RefitBuffer]"]
    A --> E["beta_counters: ndarray"]
    A --> F["counters: ndarray"]
    
    B --> G["Single-arm algorithms"]
    B --> H["Fixed predictors"]
    B --> I["Bootstrapped classifiers"]
    
    G --> J["_LinUCB_n_TS_single"]
    G --> K["_LogisticUCB_n_TS_single"] 
    G --> L["_TreeUCB_n_TS_single"]
    
    H --> M["_ZeroPredictor"]
    H --> N["_OnePredictor"]
    H --> O["_BetaPredictor"]
    H --> P["_RandomPredictor"]
    
    I --> Q["_BootstrappedClassifier_w_predict_proba"]
    I --> R["_BootstrappedClassifier_w_decision_function"]
    I --> S["_BootstrappedClassifier_w_predict"]
```

The `_OneVsRest` class manages arm-specific state including counters for smoothing, beta priors for Thompson sampling, and individual random number generators for each arm to ensure reproducible results.

**Key Methods:**
- `decision_function()`: Generates predictions across all arms [contextualbandits/utils.py:928-935]()
- `partial_fit()`: Updates models incrementally [contextualbandits/utils.py:886-889]()
- `_full_fit_single()`: Fits individual arm classifiers [contextualbandits/utils.py:858-884]()

Sources: [contextualbandits/utils.py:699-1042]()

## Input Validation and Data Processing

The infrastructure includes comprehensive input validation and preprocessing utilities that ensure data consistency across the bandit algorithms.

| Function | Purpose | Key Validation |
|----------|---------|----------------|
| `_check_fit_input()` | Validates training data | Shape consistency, action encoding |
| `_check_X_input()` | Processes feature matrices | DataFrame conversion, sparse matrix support |  
| `_check_1d_inp()` | Validates 1D arrays | Shape normalization, type conversion |
| `_check_random_state()` | Random state management | Generator creation, seed handling |
| `_check_constructor_input()` | Validates base algorithms | Method availability, partial_fit support |

```mermaid
flowchart TD
    A["Raw Input"] --> B["_check_fit_input()"]
    B --> C["_check_X_input()"]
    B --> D["_check_1d_inp() for actions"]
    B --> E["_check_1d_inp() for rewards"]
    
    C --> F["DataFrame to numpy"]
    C --> G["Sparse matrix validation"]
    C --> H["Shape normalization"]
    
    D --> I["Action encoding"]
    E --> J["Reward processing"]
    
    F --> K["Validated Features"]
    G --> K
    H --> K
    I --> L["Validated Actions"]
    J --> M["Validated Rewards"]
    
    K --> N["_OneVsRest processing"]
    L --> N
    M --> N
```

These validation functions handle common data format issues including pandas DataFrame conversion, sparse matrix compatibility, and proper array reshaping.

Sources: [contextualbandits/utils.py:185-241]()

## Base Predictor Classes

The infrastructure provides several fixed predictor classes for handling edge cases where insufficient data prevents normal model training.

```mermaid
classDiagram
    class _FixedPredictor {
        +fit()
        +decision_function_w_sigmoid()
    }
    
    class _ZeroPredictor {
        +predict_proba()
        +decision_function()
        +predict()
    }
    
    class _OnePredictor {
        +predict_proba()
        +decision_function()
        +predict()
    }
    
    class _BetaPredictor {
        -a: float
        -b: float
        -random_state: Generator
        +predict_proba()
        +decision_function()
        +predict()
        +exploit()
    }
    
    class _RandomPredictor {
        -random_state: Generator
        +predict_proba()
        +decision_function()
        +predict()
    }
    
    _FixedPredictor <|-- _ZeroPredictor
    _FixedPredictor <|-- _OnePredictor
    _FixedPredictor <|-- _BetaPredictor
    _FixedPredictor <|-- _RandomPredictor
```

These predictors are automatically selected by `_OneVsRest` based on data availability:
- `_ZeroPredictor`: Used when an arm has no positive rewards
- `_OnePredictor`: Used when an arm has only positive rewards  
- `_BetaPredictor`: Used with beta priors when insufficient data for full model fitting
- `_RandomPredictor`: Provides uniform random predictions

Sources: [contextualbandits/utils.py:379-446]()

## Bootstrapped Classifier Infrastructure

The package provides bootstrapped versions of classifiers for Thompson sampling and upper confidence bound methods. These create multiple model instances trained on bootstrap samples of the data.

```mermaid
graph TD
    A["_BootstrappedClassifierBase"] --> B["nsamples bootstrap models"]
    A --> C["Parallel fitting with joblib"]
    A --> D["Multiple prediction methods"]
    
    B --> E["Bootstrap sampling strategy"]
    E --> F["Full refit: random indices"]
    E --> G["Partial fit: gamma weights"]
    E --> H["Partial fit: poisson sampling"]
    
    D --> I["_score_avg(): mean prediction"]
    D --> J["_score_max(): percentile prediction"]
    D --> K["_score_rnd(): Thompson sampling"]
    
    A --> L["_BootstrappedClassifier_w_predict_proba"]
    A --> M["_BootstrappedClassifier_w_decision_function"] 
    A --> N["_BootstrappedClassifier_w_predict"]
```

The bootstrap infrastructure supports both batch training with random resampling and incremental training with weighted samples or Poisson sampling for streaming scenarios.

**Key Parameters:**
- `nsamples`: Number of bootstrap models
- `percentile`: For UCB-style upper confidence bounds
- `partial_method`: "gamma" or "poisson" for incremental learning
- `ts_byrow`: Whether Thompson sampling varies per row

Sources: [contextualbandits/utils.py:447-578]()

## Single-arm Algorithm Implementations

The infrastructure includes three specialized single-arm algorithms that implement linear UCB, logistic UCB/TS, and tree-based UCB/TS methods.

### LinearUCB/TS Implementation

```mermaid
flowchart TD
    A["_LinUCB_n_TS_single"] --> B["LinearRegression model"]
    A --> C["UCB vs TS mode selection"]
    A --> D["Thompson sampling variants"]
    
    B --> E["Regularized linear regression"]
    B --> F["Confidence interval computation"]
    B --> G["Pre-computed TS coefficients"]
    
    C --> H["predict_ucb()"]
    C --> I["predict_thompson()"]
    
    D --> J["ts_from_ci: sample from CI"]
    D --> K["sample_unique: per-row sampling"]
    D --> L["n_presampled: batch sampling"]
```

The `_LinUCB_n_TS_single` class wraps the `LinearRegression` backend and provides both UCB and Thompson sampling prediction modes with various sampling strategies.

Sources: [contextualbandits/utils.py:1043-1107]()

### Logistic UCB/TS Implementation

The `_LogisticUCB_n_TS_single` class implements logistic regression with uncertainty quantification through the Fisher information matrix.

**Key Features:**
- Uses scikit-learn's `LogisticRegression` for coefficient estimation
- Computes Fisher information matrix for uncertainty quantification
- Supports both confidence interval and coefficient sampling for Thompson sampling
- Handles sparse matrices efficiently

Sources: [contextualbandits/utils.py:1108-1301]()

### Tree-based UCB/TS Implementation

The `_TreeUCB_n_TS_single` class implements decision tree-based bandits with beta conjugate priors at leaf nodes.

**Key Features:**
- Uses scikit-learn's `DecisionTreeClassifier` as base learner
- Maintains beta distribution parameters at each leaf node
- Supports both UCB and Thompson sampling at leaf level
- Updates leaf statistics incrementally via `partial_fit()`

Sources: [contextualbandits/utils.py:1302-1387]()

## Buffer and Memory Management

The `_RefitBuffer` class manages memory-efficient incremental learning by maintaining a rolling buffer of recent observations.

```mermaid
graph TD
    A["_RefitBuffer"] --> B["Reservoir sampling"]
    A --> C["Sparse matrix handling"]
    A --> D["Memory efficiency"]
    
    B --> E["add_obs(): Update buffer"]
    B --> F["get_batch(): Combine with new data"]
    B --> G["Random replacement when full"]
    
    C --> H["Dense/sparse matrix compatibility"]
    C --> I["Automatic sparse-to-dense conversion"]
    
    D --> J["Fixed memory footprint"]
    D --> K["Optional deep copying"]
    D --> L["Efficient concatenation"]
```

The buffer automatically handles the transition from partial fitting to full refitting when sufficient data becomes available, using reservoir sampling to maintain a representative subset of historical data.

**Key Methods:**
- `add_obs()`: Adds new observations to buffer
- `get_batch()`: Returns combined historical and new data
- `do_full_refit()`: Determines when to switch to full model retraining

Sources: [contextualbandits/utils.py:579-698]()

## Mathematical Utilities

The infrastructure includes various mathematical utility functions for probability transformations and numerical operations.

| Function | Purpose | Usage |
|----------|---------|-------|
| `_apply_sigmoid()` | Logistic transformation | Converting logits to probabilities |  
| `_apply_inverse_sigmoid()` | Logit transformation | Converting probabilities to logits |
| `_apply_softmax()` | Softmax normalization | Multi-class probability normalization |
| `_apply_smoothing()` | Bayesian smoothing | Incorporating prior information |
| `_logistic_grad_norm()` | Gradient computation | Automatic gradient calculation |

These utilities support the mathematical operations required for uncertainty quantification, probability transformations, and gradient-based methods across different algorithm implementations.

Sources: [contextualbandits/utils.py:242-342](), [contextualbandits/utils.py:310-366]()

---

# Page: Linear Regression System

# Linear Regression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/linreg/__init__.py](contextualbandits/linreg/__init__.py)

</details>



## Purpose and Scope

The Linear Regression System provides specialized linear regression implementations optimized for contextual bandit algorithms. Unlike standard regression libraries, this system maintains aggregated statistics to support efficient incremental learning through `partial_fit` operations, making it suitable for online learning scenarios where data arrives continuously.

This system focuses exclusively on linear regression with L2 regularization (`LinearRegression`) and elastic net regression with L1+L2 regularization (`ElasticNet`). For the broader contextual bandit algorithms that utilize these regression components, see [Online Contextual Bandits](#2.1). For performance optimization details including Cython extensions, see [Performance and Optimization](#4).

## Core Classes and Components

The system provides two main regression classes designed for contextual bandit applications:

### LinearRegression Class

The `LinearRegression` class implements exact linear regression with L2 regularization, maintaining sufficient statistics for incremental updates.

```mermaid
graph TD
    LR["LinearRegression"] --> Methods["Core Methods"]
    LR --> Attrs["Key Attributes"]
    LR --> Prediction["Prediction Modes"]
    
    Methods --> fit["fit()"]
    Methods --> partial_fit["partial_fit()"]
    Methods --> predict["predict()"]
    
    Attrs --> coef_["coef_: Coefficients"]
    Attrs --> XtX["_XtX: X^T*X Matrix"]
    Attrs --> invXtX["_invXtX: Inverse Matrix"]
    Attrs --> XtY["_XtY: X^T*y Vector"]
    
    Prediction --> predict_ucb["predict_ucb()"]
    Prediction --> predict_thompson["predict_thompson()"]
    
    subgraph "Fitting Methods"
        chol["method='chol'<br/>Cholesky Decomposition"]
        sm["method='sm'<br/>Sherman-Morrison"]
    end
    
    LR --> chol
    LR --> sm
```

**Sources:** [contextualbandits/linreg/__init__.py:39-133]()

Key parameters include:
- `lambda_`: L2 regularization strength
- `method`: Either 'chol' (Cholesky) or 'sm' (Sherman-Morrison) 
- `fit_intercept`: Whether to include intercept term
- `use_float`: Precision control (float32 vs float64)

### ElasticNet Class

The `ElasticNet` class implements elastic net regression with both L1 and L2 regularization, solved through coordinate descent on a non-negative least squares formulation.

```mermaid
graph TD
    EN["ElasticNet"] --> Params["Parameters"]
    EN --> Internal["Internal State"]
    EN --> Solver["Solver"]
    
    Params --> alpha["alpha: Overall strength"]
    Params --> l1_ratio["l1_ratio: L1/L2 balance"]
    Params --> l1_l2["l1/l2: Direct values"]
    
    Internal --> XtX_en["_XtX: Gram Matrix"]
    Internal --> XtY_en["_XtY: Cross Product"]
    Internal --> buffer["_buffer_XtY2: Solver Buffer"]
    Internal --> prev_coef["_prev_coef: Previous Solution"]
    
    Solver --> nnls["Non-Negative Least Squares"]
    Solver --> coord_desc["Coordinate Descent"]
    
    EN --> solve_elasticnet["solve_elasticnet()"]
```

**Sources:** [contextualbandits/linreg/__init__.py:754-833]()

## Implementation Architecture

The linear regression system uses a hybrid approach combining Python interfaces with optimized Cython backends for numerical operations.

### Data Flow and Processing Pipeline

```mermaid
flowchart TD
    Input["Input Data<br/>(X, y, sample_weight)"] --> Process["_process_X_y_w()"]
    
    Process --> TypeCheck["Type & Format Validation"]
    TypeCheck --> SparseCheck{"Sparse Matrix?"}
    
    SparseCheck -->|Yes| CSR["Convert to CSR<br/>Store in Xcsr"]
    SparseCheck -->|No| Dense["Dense Array<br/>Memory Layout Check"]
    
    CSR --> CyFuns["Cython Functions"]
    Dense --> MemCheck["_copy_if_subview()"]
    MemCheck --> CyFuns
    
    CyFuns --> Precision{"use_float?"}
    Precision -->|True| Float["_wrapper_float"]
    Precision -->|False| Double["_wrapper_double"]
    
    Float --> Operations["Matrix Operations"]
    Double --> Operations
    
    Operations --> FitMethod{"Fitting Method"}
    FitMethod -->|chol| Cholesky["fit_model_noinv()<br/>update_running_noinv()"]
    FitMethod -->|sm| ShermanMorrison["fit_model_inv()<br/>update_running_inv()"]
    
    Cholesky --> Results["Update Matrices<br/>& Coefficients"]
    ShermanMorrison --> Results
```

**Sources:** [contextualbandits/linreg/__init__.py:316-368](), [contextualbandits/linreg/__init__.py:10-37]()

### Matrix Storage and Updates

The system maintains different matrix representations depending on the chosen method:

| Method | Primary Matrix | Inverse Matrix | Update Strategy |
|--------|---------------|----------------|-----------------|
| `chol` | `_XtX` (X^T*X) | `_invXtX` (optional) | Cholesky decomposition per batch |
| `sm` | `_invXtX` (inverse) | `_XtX` (computed) | Sherman-Morrison incremental |

**Sources:** [contextualbandits/linreg/__init__.py:200-212]()

## Prediction Modes for Contextual Bandits

The system provides specialized prediction methods tailored for contextual bandit exploration strategies:

### Upper Confidence Bound (UCB) Predictions

```mermaid
graph LR
    X["Input X"] --> predict_ucb["predict_ucb()"]
    predict_ucb --> base_pred["Base Prediction<br/>X * coef_"]
    predict_ucb --> uncertainty["Uncertainty Calculation<br/>sqrt(X * invXtX * X^T)"]
    
    base_pred --> combine["Combine"]
    uncertainty --> alpha_mult["α * uncertainty"]
    alpha_mult --> combine
    
    combine --> ucb_pred["UCB Prediction<br/>μ + α*σ"]
    
    subgraph "Matrix Operation"
        x_A_x["x_A_x_batch()"]
    end
    
    uncertainty --> x_A_x
    x_A_x --> sqrt["sqrt()"]
```

**Sources:** [contextualbandits/linreg/__init__.py:526-593]()

### Thompson Sampling Predictions

Thompson sampling requires sampling coefficients from their estimated distribution:

```mermaid
graph TD
    predict_thompson["predict_thompson()"] --> precompute_check{"precompute_ts?"}
    
    precompute_check -->|True| use_precomp["Use Pre-computed<br/>Eigendecomposition"]
    precompute_check -->|False| runtime_sample["Runtime Sampling"]
    
    use_precomp --> exact_mult{"v_sq == multiplier?"}
    exact_mult -->|Yes| fast_path["mvnorm_from_Eig()"]
    exact_mult -->|No| diff_mult["mvnorm_from_Eig_different_m()"]
    
    runtime_sample --> method_check{"method == 'chol'?"}
    method_check -->|Yes| multivariate_normal["multivariate_normal()"]
    method_check -->|No| from_invcov["mvnorm_from_invcov()"]
    
    fast_path --> sample_unique{"sample_unique?"}
    diff_mult --> sample_unique
    multivariate_normal --> sample_unique
    from_invcov --> sample_unique
    
    sample_unique -->|True| per_obs["Sample per observation"]
    sample_unique -->|False| single_sample["Single sample for all"]
    
    per_obs --> compute_pred["Compute predictions"]
    single_sample --> compute_pred
```

**Sources:** [contextualbandits/linreg/__init__.py:595-752]()

## Performance Optimizations

### Precision Control

The system provides configurable precision to balance memory usage and numerical accuracy:

```python
# Float32 for memory efficiency (default)
model = LinearRegression(use_float=True)

# Float64 for higher precision
model = LinearRegression(use_float=False)
```

**Sources:** [contextualbandits/linreg/__init__.py:165-187]()

### Thompson Sampling Pre-computation

For frequent Thompson sampling, the system can pre-compute eigendecompositions:

```mermaid
graph TD
    precompute_ts["precompute_ts=True"] --> eigen_decomp["Eigendecomposition<br/>of Covariance Matrix"]
    eigen_decomp --> EigMultiplier["_EigMultiplier"]
    eigen_decomp --> EigValsUsed["_EigValsUsed"] 
    eigen_decomp --> EigValsOrig["_EigValsOrig"]
    
    n_presampled["n_presampled > 0"] --> presample["Pre-sample Coefficients"]
    presample --> coef_precomputed["_coef_precomputed"]
    
    EigMultiplier --> fast_sampling["Fast Thompson Sampling"]
    EigValsUsed --> fast_sampling
    EigValsOrig --> fast_sampling
    coef_precomputed --> fast_sampling
```

**Sources:** [contextualbandits/linreg/__init__.py:157-161](), [contextualbandits/linreg/__init__.py:307-314]()

### Memory Layout Optimization

The system includes memory layout optimization for efficient matrix operations:

```python
def _is_row_major(X):
    return X.strides[1] == X.dtype.itemsize

def _copy_if_subview(X):
    # Ensures contiguous memory layout for BLAS operations
    if leading_dimension != expected_dimension:
        X = X.copy()
```

**Sources:** [contextualbandits/linreg/__init__.py:10-28]()

## Integration with Cython Backend

The system delegates computationally intensive operations to Cython extensions:

```mermaid
graph LR
    PythonAPI["Python API<br/>LinearRegression<br/>ElasticNet"] --> Precision{"Precision Choice"}
    
    Precision -->|use_float=True| wrapper_float["_wrapper_float"]
    Precision -->|use_float=False| wrapper_double["_wrapper_double"]
    
    wrapper_float --> CyFunctions["Cython Functions"]
    wrapper_double --> CyFunctions
    
    CyFunctions --> fit_model_noinv["fit_model_noinv()"]
    CyFunctions --> fit_model_inv["fit_model_inv()"]
    CyFunctions --> update_running_noinv["update_running_noinv()"]
    CyFunctions --> update_running_inv["update_running_inv()"]
    CyFunctions --> x_A_x_batch["x_A_x_batch()"]
    CyFunctions --> mvnorm_from_Eig["mvnorm_from_Eig()"]
    CyFunctions --> solve_elasticnet["solve_elasticnet()"]
```

**Sources:** [contextualbandits/linreg/__init__.py:6](), [contextualbandits/linreg/__init__.py:399-433]()

This architecture enables the linear regression system to provide both the flexibility required for research applications and the performance needed for production contextual bandit deployments.

---

# Page: LinearRegression and ElasticNet APIs

# LinearRegression and ElasticNet APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/linreg/__init__.py](contextualbandits/linreg/__init__.py)

</details>



This document covers the high-level user APIs for the specialized linear regression classes in the `contextualbandits.linreg` module. These classes provide exact linear regression with incremental learning capabilities (`partial_fit`) and specialized prediction methods designed for contextual bandit algorithms.

For implementation details of the underlying matrix operations and Cython extensions, see [Implementation Details](#3.2). For usage in contextual bandit policies, see [Online Contextual Bandits](#2.1).

Sources: [contextualbandits/linreg/__init__.py:1-1075]()

## Overview

The `contextualbandits.linreg` module provides two main regression classes designed specifically for contextual bandit scenarios:

- **`LinearRegression`**: Standard linear regression with L2 regularization, featuring UCB and Thompson sampling prediction modes
- **`ElasticNet`**: ElasticNet regression with both L1 and L2 regularization, solved via coordinate descent

Both classes maintain aggregated statistics to enable exact incremental learning through `partial_fit`, making them suitable for online learning scenarios where new data arrives continuously.

```mermaid
graph TD
    BaseEstimator["sklearn.base.BaseEstimator"]
    
    LinearRegression["LinearRegression"]
    ElasticNet["ElasticNet"]
    
    WrapperFloat["_wrapper_float"]
    WrapperDouble["_wrapper_double"]
    
    BaseEstimator --> LinearRegression
    BaseEstimator --> ElasticNet
    
    LinearRegression --> WrapperFloat
    LinearRegression --> WrapperDouble
    ElasticNet --> WrapperFloat
    ElasticNet --> WrapperDouble
    
    LinearRegression --> PredictUCB["predict_ucb()"]
    LinearRegression --> PredictThompson["predict_thompson()"]
    LinearRegression --> PredictStandard["predict()"]
    
    ElasticNet --> PredictStandard2["predict()"]
```

Sources: [contextualbandits/linreg/__init__.py:39-39](), [contextualbandits/linreg/__init__.py:754-754](), [contextualbandits/linreg/__init__.py:6-6]()

## LinearRegression Class

The `LinearRegression` class implements L2-regularized linear regression with specialized features for contextual bandits, including confidence bounds and Thompson sampling predictions.

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lambda_` | float | 1.0 | L2 regularization strength |
| `fit_intercept` | bool | True | Whether to include intercept term |
| `method` | str | "sm" | Fitting method: "chol" (Cholesky) or "sm" (Sherman-Morrison) |
| `calc_inv` | bool | True | Whether to compute matrix inverse (required for UCB) |
| `precompute_ts` | bool | False | Pre-compute matrices for Thompson sampling |
| `use_float` | bool | True | Use float32 instead of float64 for memory efficiency |

Sources: [contextualbandits/linreg/__init__.py:134-138]()

### Fitting Methods

The class supports two fitting approaches optimized for different scenarios:

```mermaid
graph TD
    FitMethod{"`method parameter`"}
    
    FitMethod -->|"chol"| Cholesky["Cholesky Decomposition"]
    FitMethod -->|"sm"| ShermanMorrison["Sherman-Morrison Updates"]
    
    Cholesky --> BatchFit["Efficient for large batches"]
    Cholesky --> Multithreading["Better multi-threading"]
    
    ShermanMorrison --> IncrementalFit["Efficient for small batches"]
    ShermanMorrison --> OnlineUpdates["Fast online updates"]
    ShermanMorrison --> RegularizedIntercept["Regularizes intercept"]
```

Sources: [contextualbandits/linreg/__init__.py:65-84]()

### Prediction Methods

The `LinearRegression` class provides three prediction modes:

#### Standard Prediction
```python
predict(X) -> array
```
Returns standard linear regression predictions using the fitted coefficients.

Sources: [contextualbandits/linreg/__init__.py:500-519]()

#### Upper Confidence Bound (UCB) Prediction
```python
predict_ucb(X, alpha=1.0, add_unfit_noise=False, random_state=None) -> array
```
Returns upper confidence bound predictions using the LinUCB formula. Requires `calc_inv=True` when using `method="chol"`.

Sources: [contextualbandits/linreg/__init__.py:526-593]()

#### Thompson Sampling Prediction
```python
predict_thompson(X, v_sq=1.0, sample_unique=False, random_state=None) -> array
```
Returns predictions using coefficients sampled from their estimated distribution. Can be accelerated with `precompute_ts=True`.

Sources: [contextualbandits/linreg/__init__.py:595-752]()

### Incremental Learning Flow

```mermaid
sequenceDiagram
    participant User
    participant LinearRegression as "LinearRegression"
    participant CyFuns as "_wrapper_float/_wrapper_double"
    
    User->>LinearRegression: "fit(X, y)"
    LinearRegression->>LinearRegression: "_process_X_y_w(X, y, sample_weight)"
    LinearRegression->>CyFuns: "fit_model_noinv() or fit_model_inv()"
    CyFuns-->>LinearRegression: "XtX, invXtX, XtY, coef_"
    LinearRegression->>LinearRegression: "is_fitted_ = True"
    
    User->>LinearRegression: "partial_fit(X_new, y_new)"
    LinearRegression->>CyFuns: "update_running_noinv() or update_running_inv()"
    CyFuns-->>LinearRegression: "Updated matrices and coefficients"
```

Sources: [contextualbandits/linreg/__init__.py:370-434](), [contextualbandits/linreg/__init__.py:437-498]()

## ElasticNet Class

The `ElasticNet` class implements ElasticNet regression with both L1 and L2 regularization, solved through a reduction to non-negative least squares with coordinate descent.

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alpha` | float | 0.1 | Overall regularization strength |
| `l1_ratio` | float | 0.5 | Proportion of L1 vs L2 regularization (0=Ridge, 1=Lasso) |
| `fit_intercept` | bool | True | Whether to include intercept term |
| `l1` | float or None | None | Direct L1 regularization (bypasses `alpha`/`l1_ratio`) |
| `l2` | float or None | None | Direct L2 regularization (bypasses `alpha`/`l1_ratio`) |
| `use_float` | bool | True | Use float32 instead of float64 |

Sources: [contextualbandits/linreg/__init__.py:834-841]()

### Regularization Strategy

ElasticNet uses a dual regularization approach that can be controlled in two ways:

```mermaid
graph TD
    RegMode{"`Regularization Mode`"}
    
    RegMode -->|"Standard"| AlphaL1Ratio["alpha + l1_ratio parameters"]
    RegMode -->|"Direct"| DirectL1L2["l1 + l2 parameters"]
    
    AlphaL1Ratio --> ScalesWithData["Regularization scales with data size"]
    AlphaL1Ratio --> GLMNetCompatible["Compatible with GLMNet/SciKit-Learn"]
    
    DirectL1L2 --> FixedRegularization["Fixed regularization strength"]
    DirectL1L2 --> ManualControl["Manual control over L1/L2 balance"]
    
    AlphaL1Ratio --> L1Calc["l1 = alpha * l1_ratio / m"]
    AlphaL1Ratio --> L2Calc["l2 = alpha * (1 - l1_ratio) / m"]
```

Sources: [contextualbandits/linreg/__init__.py:903-911](), [contextualbandits/linreg/__init__.py:779-784]()

## Common Features

### Partial Fit Capability

Both classes support exact incremental learning through `partial_fit()`:

```mermaid
graph LR
    InitialFit["fit(X1, y1)"] --> PartialFit1["partial_fit(X2, y2)"]
    PartialFit1 --> PartialFit2["partial_fit(X3, y3)"]
    PartialFit2 --> PartialFitN["partial_fit(Xn, yn)"]
    
    Equivalent["≡"] 
    
    SingleFit["fit([X1;X2;X3;...;Xn], [y1;y2;y3;...;yn])"]
    
    PartialFitN --> Equivalent
    Equivalent --> SingleFit
```

This equivalence makes the classes suitable for online learning scenarios where data arrives in streams.

Sources: [contextualbandits/linreg/__init__.py:437-498](), [contextualbandits/linreg/__init__.py:987-1058]()

### Precision Control

Both classes offer memory-efficient computation through the `use_float` parameter:

| Precision | Memory Usage | Numerical Stability | Use Case |
|-----------|--------------|-------------------|----------|
| `use_float=True` (float32) | Lower | Moderate | Large feature spaces, memory-constrained |
| `use_float=False` (float64) | Higher | Better | High precision requirements |

The precision can be changed after initialization and will automatically convert existing matrices.

Sources: [contextualbandits/linreg/__init__.py:123-126](), [contextualbandits/linreg/__init__.py:165-187]()

### Data Processing Pipeline

```mermaid
graph TD
    InputData["Input X, y, sample_weight"]
    
    ProcessXYW["_process_X_y_w()"]
    InputData --> ProcessXYW
    
    CheckSparse{"Sparse Matrix?"}
    ProcessXYW --> CheckSparse
    
    CheckSparse -->|Yes| CSRConvert["Convert to CSR format"]
    CheckSparse -->|No| DenseProcess["Process dense arrays"]
    
    CSRConvert --> TypeConvert["Convert to target dtype"]
    DenseProcess --> RowMajorCheck["Check row-major layout"]
    RowMajorCheck --> CopyIfNeeded["_copy_if_subview()"]
    CopyIfNeeded --> TypeConvert
    
    TypeConvert --> CythonCall["Call Cython functions"]
```

Sources: [contextualbandits/linreg/__init__.py:316-368](), [contextualbandits/linreg/__init__.py:10-37]()

## Integration with Contextual Bandits

These linear regression classes are specifically designed to support contextual bandit algorithms:

- **UCB Predictions**: `predict_ucb()` provides confidence bounds for exploration-exploitation trade-offs
- **Thompson Sampling**: `predict_thompson()` enables posterior sampling for probabilistic action selection  
- **Incremental Learning**: `partial_fit()` allows models to update as new contextual data arrives
- **Memory Efficiency**: Float precision options enable scaling to high-dimensional feature spaces

The classes maintain the exact mathematical properties required by contextual bandit theory while providing computational efficiency for online learning scenarios.

Sources: [contextualbandits/linreg/__init__.py:42-49](), [contextualbandits/linreg/__init__.py:526-752]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/linreg/linreg_double.pyx](contextualbandits/linreg/linreg_double.pyx)
- [contextualbandits/linreg/linreg_float.pyx](contextualbandits/linreg/linreg_float.pyx)
- [contextualbandits/linreg/linreg_untyped.pxi](contextualbandits/linreg/linreg_untyped.pxi)

</details>



This document covers the low-level implementation details of the linear regression system in contextualbandits, including matrix operations, fitting strategies, and numerical optimizations. For high-level usage of the LinearRegression and ElasticNet APIs, see [Linear Regression and ElasticNet APIs](#3.1).

The implementation provides two distinct computational approaches optimized for different use cases: a standard matrix factorization approach and an inverse-maintenance approach using Sherman-Morrison updates for fast incremental learning.

## Architecture Overview

The linear regression implementation is built around two core computational strategies, each optimized for different scenarios in contextual bandit applications.

### Computation Strategy Comparison

```mermaid
flowchart TB
    subgraph "Standard Approach"
        XtX1["Compute X^T X"]
        XtY1["Compute X^T y"] 
        Chol1["Cholesky Factorization"]
        Solve1["Solve Linear System"]
        XtX1 --> Chol1
        XtY1 --> Solve1
        Chol1 --> Solve1
    end
    
    subgraph "Inverse Approach"
        InvInit["Initialize (X^T X + λI)^-1"]
        SM["Sherman-Morrison Updates"]
        MatVec["Matrix-Vector Multiply"]
        InvInit --> SM
        SM --> MatVec
    end
    
    Data["Training Data (X, y, w)"] --> XtX1
    Data --> XtY1
    Data --> SM
    
    Solve1 --> Coefs1["Coefficients"]
    MatVec --> Coefs2["Coefficients"]
    
    style XtX1 fill:#f9f9f9
    style SM fill:#f9f9f9
```

**Standard Approach Functions:**
- `fit_model_noinv()` - Initial fitting
- `update_running_noinv()` - Incremental updates
- `update_matrices_noinv()` - Matrix accumulation

**Inverse Approach Functions:**
- `fit_model_inv()` - Initial fitting with inverse
- `update_running_inv()` - Sherman-Morrison updates
- `update_matrices_inv()` - Inverse maintenance

Sources: [contextualbandits/linreg/linreg_untyped.pxi:253-297](), [contextualbandits/linreg/linreg_untyped.pxi:299-339](), [contextualbandits/linreg/linreg_untyped.pxi:342-378](), [contextualbandits/linreg/linreg_untyped.pxi:379-410]()

## Precision Variants and BLAS Integration

The implementation supports both single and double precision arithmetic through templated Cython code that maps to optimized BLAS/LAPACK routines.

### BLAS Function Mapping

```mermaid
flowchart LR
    subgraph "Generic Interface"
        tsyrk["tsyrk()"]
        tgemm["tgemm()"] 
        tgemv["tgemv()"]
        tsymv["tsymv()"]
        tposv["tposv()"]
        tpotri["tpotri()"]
    end
    
    subgraph "Double Precision"
        dsyrk["dsyrk"]
        dgemm["dgemm"]
        dgemv["dgemv"] 
        dsymv["dsymv"]
        dposv["dposv"]
        dpotri["dpotri"]
    end
    
    subgraph "Single Precision"
        ssyrk["ssyrk"]
        sgemm["sgemm"]
        sgemv["sgemv"]
        ssymv["ssymv"]
        sposv["sposv"]
        spotri["spotri"]
    end
    
    tsyrk --> dsyrk
    tsyrk --> ssyrk
    tgemm --> dgemm
    tgemm --> sgemm
    tgemv --> dgemv
    tgemv --> sgemv
    tsymv --> dsymv
    tsymv --> ssymv
    tposv --> dposv
    tposv --> sposv
    tpotri --> dpotri
    tpotri --> spotri
```

| Operation | Purpose | BLAS Level |
|-----------|---------|------------|
| `tsyrk` | Symmetric rank-k update (X^T X) | 3 |
| `tgemm` | General matrix multiply | 3 |
| `tgemv` | Matrix-vector multiply (X^T y) | 2 |
| `tsymv` | Symmetric matrix-vector multiply | 2 |
| `tposv` | Solve positive definite system | LAPACK |
| `tpotri` | Invert positive definite matrix | LAPACK |

Sources: [contextualbandits/linreg/linreg_untyped.pxi:33-187](), [contextualbandits/linreg/linreg_double.pyx:3-20](), [contextualbandits/linreg/linreg_float.pyx:3-20]()

## Matrix Operations and Data Layout

The implementation handles different matrix layouts and storage formats efficiently through careful memory management and CBLAS order specifications.

### Memory Layout Handling

```mermaid
flowchart TD
    Input["Input Matrix X"]
    
    subgraph "Layout Detection"
        Fort["np.isfortran(X)"]
        Cont["Contiguous Check"]
    end
    
    subgraph "CBLAS Order"
        RowMaj["CblasRowMajor"]
        ColMaj["CblasColMajor"]
    end
    
    subgraph "Operations"
        SYRK["Symmetric Rank-k Update"]
        GEMM["Matrix Multiplication"]  
        GEMV["Matrix-Vector Product"]
    end
    
    Input --> Fort
    Fort --> RowMaj
    Fort --> ColMaj
    RowMaj --> SYRK
    ColMaj --> SYRK
    RowMaj --> GEMM
    ColMaj --> GEMM
    RowMaj --> GEMV
    ColMaj --> GEMV
    
    Cont --> Operations
```

The `cblas_tsyrk()`, `cblas_tgemm()`, and `cblas_tgemv()` wrapper functions automatically handle CBLAS order conversions between row-major and column-major layouts, ensuring optimal performance regardless of input matrix format.

Sources: [contextualbandits/linreg/linreg_untyped.pxi:33-131](), [contextualbandits/linreg/linreg_untyped.pxi:432-451]()

## Fitting Strategies

### Standard Matrix Factorization Approach

The `fit_model_noinv()` function implements the standard approach by accumulating X^T X and X^T y matrices, then solving the regularized system using Cholesky factorization.

```mermaid
flowchart TD
    Start["fit_model_noinv()"]
    
    subgraph "Matrix Accumulation"
        XtX["Compute X^T X"]
        XtY["Compute X^T y"]  
        Reg["Add Regularization λI"]
    end
    
    subgraph "Solution"
        Copy["Copy Matrices"]
        Chol["Cholesky: tposv()"]
        Inv["Optional Inverse: tpotri()"]
    end
    
    Start --> XtX
    Start --> XtY
    XtX --> Reg
    Reg --> Copy
    XtY --> Copy
    Copy --> Chol
    Chol --> Inv
    
    Chol --> Coefs["Coefficients"]
    Inv --> InvMatrix["Inverse Matrix"]
```

Key implementation details:
- Uses `tposv()` for combined Cholesky factorization and back-substitution
- Supports optional matrix inversion via `tpotri()` for uncertainty estimation
- Handles both dense and sparse input matrices
- Regularization added only to feature dimensions, not bias term

Sources: [contextualbandits/linreg/linreg_untyped.pxi:253-297]()

### Inverse Maintenance Approach

The `fit_model_inv()` function maintains the inverse matrix directly, enabling fast incremental updates using the Sherman-Morrison formula.

```mermaid
flowchart TD
    Start["fit_model_inv()"]
    
    subgraph "Initialization"
        InitInv["Initialize (λI)^-1"]
        InitXtY["Initialize X^T y = 0"]
    end
    
    subgraph "Incremental Updates"
        UpdateInv["update_matrices_inv()"]
        SM["Sherman-Morrison Formula"]
        UpdateXtY["Accumulate X^T y"]
    end
    
    subgraph "Final Solution"
        MatVec["Matrix-Vector: tsymv()"]
    end
    
    Start --> InitInv
    Start --> InitXtY
    InitInv --> UpdateInv
    InitXtY --> UpdateXtY
    UpdateInv --> SM
    UpdateXtY --> MatVec
    SM --> MatVec
    MatVec --> Coefs["Coefficients"]
```

The Sherman-Morrison update for adding row x with weight w:
```
A^(-1) ← A^(-1) - (A^(-1) x x^T A^(-1)) / (1 + x^T A^(-1) x) * w
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:299-339](), [contextualbandits/linreg/linreg_untyped.pxi:509-599]()

## Incremental Updates

Both fitting strategies support incremental updates for online learning scenarios common in contextual bandits.

### Update Function Comparison

| Function | Strategy | Use Case | Computational Cost |
|----------|----------|----------|-------------------|
| `update_running_noinv()` | Accumulate + Factorize | Batch updates | O(n³) per update |
| `update_running_inv()` | Sherman-Morrison | Online updates | O(n²) per sample |

The `update_running_inv()` function processes samples one-by-one using the Sherman-Morrison formula:

```mermaid
sequenceDiagram
    participant Data as "New Data (X, y, w)"
    participant Inv as "Inverse Matrix A^(-1)"
    participant XtY as "X^T y Vector"
    participant Solver as "Matrix-Vector Solver"
    
    Data->>Inv: For each row x_i
    Inv->>Inv: Compute A^(-1) x_i
    Inv->>Inv: Update A^(-1) via Sherman-Morrison
    Data->>XtY: Accumulate weighted X^T y
    XtY->>Solver: Final X^T y vector
    Inv->>Solver: Current A^(-1)
    Solver->>Solver: Coefficients = A^(-1) * X^T y
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:342-378](), [contextualbandits/linreg/linreg_untyped.pxi:379-410]()

## Sparse Matrix Support

The implementation efficiently handles sparse matrices in CSR format through specialized sparse-dense operations.

### Dense-Sparse Operation Functions

```mermaid
flowchart LR
    subgraph "Sparse Operations"
        tsymv_dense_sp["tsymv_dense_sp()"]
        tdot_dense_sp["tdot_dense_sp()"]
        cast_csr["cast_csr()"]
    end
    
    subgraph "CSR Matrix"
        data["data[]"]
        indices["indices[]"] 
        indptr["indptr[]"]
    end
    
    subgraph "Dense Matrix"
        A["Symmetric Matrix A"]
        x["Vector x"]
    end
    
    cast_csr --> data
    cast_csr --> indices
    cast_csr --> indptr
    
    A --> tsymv_dense_sp
    data --> tsymv_dense_sp
    indices --> tsymv_dense_sp
    indptr --> tsymv_dense_sp
    
    x --> tdot_dense_sp
    data --> tdot_dense_sp
    indices --> tdot_dense_sp
    indptr --> tdot_dense_sp
```

Key sparse matrix functions:
- `tsymv_dense_sp()`: Symmetric matrix-vector multiply with sparse vector
- `tdot_dense_sp()`: Dot product between dense and sparse vectors  
- `cast_csr()`: Ensures proper data types for CSR components

Sources: [contextualbandits/linreg/linreg_untyped.pxi:210-237](), [contextualbandits/linreg/linreg_untyped.pxi:245-251]()

## ElasticNet Implementation

The `solve_elasticnet()` function implements coordinate descent optimization for ElasticNet regression using a specialized positive-negative coefficient parameterization.

### ElasticNet Coordinate Descent

```mermaid
flowchart TD
    Start["solve_elasticnet()"]
    
    subgraph "Initialization"
        Split["Split β = β+ - β-"]
        Setup["Setup XtY+, XtY-"]
    end
    
    subgraph "Coordinate Descent Loop"
        IterPos["Update β+ coefficients"]
        IterNeg["Update β- coefficients"]
        Check["Convergence Check"]
    end
    
    subgraph "Output"
        Combine["β = β+ - β-"]
    end
    
    Start --> Split
    Split --> Setup
    Setup --> IterPos
    IterPos --> IterNeg
    IterNeg --> Check
    Check --> IterPos
    Check --> Combine
    
    Combine --> Final["Final Coefficients"]
```

The algorithm maintains separate positive and negative coefficient vectors to handle the L1 penalty efficiently:
- Each coordinate update: `β+[j] = max(0, β+[j] + XtY+[j] / XtX[j,j])`
- Convergence based on total coefficient change: `Σ|Δβ+[j]| + Σ|Δβ-[j]| < 1e-8`

Sources: [contextualbandits/linreg/linreg_untyped.pxi:906-954]()

## Multivariate Sampling Utilities

The implementation includes utilities for sampling from multivariate normal distributions, essential for Thompson sampling in contextual bandits.

### Sampling Function Architecture

```mermaid
flowchart TD
    subgraph "Eigendecomposition"
        Input["Covariance/Precision Matrix"]
        Eigen["tsyev() - Eigendecomposition"]
        Transform["Transform Eigenvalues"]
    end
    
    subgraph "Sampling Methods"
        Method1["mvnorm_from_invcov()"]
        Method2["mvnorm_from_Eig()"]
        Method3["get_mvnorm_multiplier()"]
    end
    
    subgraph "Generation"
        StdNorm["Sample N(0,I)"]
        Linear["Linear Transform"]
        Shift["Add Mean μ"]
    end
    
    Input --> Eigen
    Eigen --> Transform
    Transform --> Method1
    Transform --> Method2
    Transform --> Method3
    
    Method1 --> StdNorm
    Method2 --> StdNorm
    Method3 --> StdNorm
    
    StdNorm --> Linear
    Linear --> Shift
    Shift --> Output["Multivariate Normal Sample"]
```

Key sampling functions:
- `mvnorm_from_invcov()`: Sample from N(μ, Σ) given precision matrix Σ^(-1)
- `get_mvnorm_multiplier()`: Precompute eigendecomposition for repeated sampling
- `mvnorm_from_Eig_different_m()`: Rescale existing eigendecomposition

Sources: [contextualbandits/linreg/linreg_untyped.pxi:758-882]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/_cy_utils.pyx](contextualbandits/_cy_utils.pyx)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document covers the performance optimization strategies employed throughout the contextualbandits package to achieve high computational efficiency for contextual bandit algorithms. The optimizations span from build-time compiler configurations to runtime numerical libraries and parallel processing capabilities.

For information about the high-level contextual bandit algorithms that benefit from these optimizations, see [Core Modules](#2). For details on specific Cython and C++ implementations, see [Cython Extensions](#4.1) and [C++ Helper Functions](#4.2).

## Build System Performance Optimizations

The package employs a sophisticated build system that automatically detects compiler capabilities and applies optimal performance flags across different platforms and compilers.

### Compiler Optimization Strategy

**Custom Build Extension Class**
```mermaid
graph TD
    setup["setup.py"]
    build_ext_subclass["build_ext_subclass"]
    compiler_detection["Compiler Detection"]
    flag_testing["Flag Testing"]
    optimization["Optimization Application"]
    
    setup --> build_ext_subclass
    build_ext_subclass --> compiler_detection
    compiler_detection --> flag_testing
    flag_testing --> optimization
    
    subgraph "Platform Detection"
        msvc["MSVC Compiler"]
        gcc_clang["GCC/Clang"]
        apple["Apple/Darwin"]
    end
    
    subgraph "Optimization Flags"
        o3["-O3"]
        march["-march=native"]
        openmp["-fopenmp"]
        cpp11["-std=c++11"]
    end
    
    compiler_detection --> msvc
    compiler_detection --> gcc_clang
    compiler_detection --> apple
    
    optimization --> o3
    optimization --> march
    optimization --> openmp
    optimization --> cpp11
```

The `build_ext_subclass` in [setup.py:19-171]() implements intelligent compiler flag detection and application. It performs runtime testing of compiler capabilities using the `test_supports_compile_arg` method to ensure compatibility across different systems.

### Cross-Platform Optimization Handling

| Platform | Compiler | Optimization Flags | OpenMP Strategy |
|----------|----------|-------------------|-----------------|
| Windows | MSVC | `/O2`, `/openmp` | Native MSVC OpenMP |
| Linux/Unix | GCC/Clang | `-O3`, `-march=native`, `-fopenmp` | Standard OpenMP linking |
| macOS | Clang | `-O3`, `-march=native`, `-Xclang -fopenmp` | Homebrew libomp detection |

Sources: [setup.py:21-36](), [setup.py:75-129]()

### Architecture-Specific Optimizations

The build system includes sophisticated architecture detection to avoid conflicts with user-specified compiler flags:

```mermaid
graph LR
    env_check["Environment Check"]
    cflags["CFLAGS Analysis"]
    cxxflags["CXXFLAGS Analysis"]
    march_detection["Architecture Flag Detection"]
    native_optimization["Native Optimization Application"]
    
    env_check --> cflags
    env_check --> cxxflags
    cflags --> march_detection
    cxxflags --> march_detection
    march_detection --> native_optimization
    
    subgraph "Architecture Flags"
        march_flag["-march"]
        mcpu_flag["-mcpu"]
        sse_flags["SSE variants"]
        avx_flags["AVX variants"]
    end
    
    march_detection --> march_flag
    march_detection --> mcpu_flag
    march_detection --> sse_flags
    march_detection --> avx_flags
```

The system checks for existing architecture flags in `CFLAGS` and `CXXFLAGS` environment variables to prevent double-specification, using methods like `check_cflags_contain_arch` and `check_cxxflags_contain_arch`.

Sources: [setup.py:39-74]()

## Cython Extensions for Numerical Performance

The package implements performance-critical operations in Cython to achieve near-C performance while maintaining Python integration.

### Core Numerical Utilities

**Cython Function Architecture**
```mermaid
graph TB
    python_api["Python API Layer"]
    cython_wrapper["Cython Wrapper Functions"]
    cpp_backend["C++ Backend Functions"]
    lapack_blas["BLAS/LAPACK Integration"]
    
    subgraph "Key Functions"
        choice_over_rows["_choice_over_rows"]
        matrix_inv_symm["_matrix_inv_symm"]
        topN_byrow["topN_byrow"]
        topN_softmax["topN_byrow_softmax"]
    end
    
    python_api --> cython_wrapper
    cython_wrapper --> choice_over_rows
    cython_wrapper --> matrix_inv_symm
    cython_wrapper --> topN_byrow
    cython_wrapper --> topN_softmax
    
    choice_over_rows --> cpp_backend
    topN_byrow --> cpp_backend
    topN_softmax --> cpp_backend
    matrix_inv_symm --> lapack_blas
```

### Memory Management and Array Operations

The Cython extensions implement efficient array handling with C-contiguous memory layouts and direct pointer access:

| Function | Purpose | Performance Strategy |
|----------|---------|---------------------|
| `_choice_over_rows` | Random selection over matrix rows | C++ parallel implementation with direct array pointers |
| `_matrix_inv_symm` | Symmetric matrix inversion | Direct LAPACK calls with in-place operations |
| `topN_byrow` | Top-N selection per row | Parallel C++ sorting with memory-efficient output |
| `topN_byrow_softmax` | Softmax-weighted top-N selection | Combined probability and selection in single pass |

The functions use `np.require` with specific requirements like `["C_CONTIGUOUS", "OWNDATA"]` to ensure optimal memory layout for C++ processing.

Sources: [contextualbandits/_cy_utils.pyx:36-60](), [contextualbandits/_cy_utils.pyx:100-153]()

### BLAS/LAPACK Integration

Direct integration with high-performance linear algebra libraries is achieved through SciPy's Cython LAPACK interface:

```mermaid
graph LR
    matrix_operation["Matrix Operations"]
    cython_lapack["scipy.linalg.cython_lapack"]
    lapack_routines["LAPACK Routines"]
    
    subgraph "LAPACK Functions"
        dpotrf["dpotrf - Cholesky Factorization"]
        dpotri["dpotri - Matrix Inversion"]
    end
    
    matrix_operation --> cython_lapack
    cython_lapack --> lapack_routines
    lapack_routines --> dpotrf
    lapack_routines --> dpotri
```

The `_matrix_inv_symm` function demonstrates this integration by performing symmetric positive definite matrix inversion using Cholesky decomposition, with direct LAPACK calls executed under `nogil` for maximum performance.

Sources: [contextualbandits/_cy_utils.pyx:5](), [contextualbandits/_cy_utils.pyx:62-78]()

## C++ Backend Integration

Performance-critical algorithms are implemented in C++ and accessed through Cython interfaces to leverage compiler optimizations and parallel processing capabilities.

### C++ Function Interface

The package defines external C++ functions that are compiled and linked with the Cython extensions:

| C++ Function | Purpose | Parallelization |
|-------------|---------|-----------------|
| `choice_over_rows_cpp` | Multinomial sampling across rows | OpenMP parallel rows |
| `topN_byrow_cpp` | Deterministic top-N selection | OpenMP parallel sorting |
| `topN_softmax_cpp` | Probabilistic top-N with softmax | OpenMP with thread-safe RNG |

These functions accept raw array pointers and dimensions, enabling zero-copy data transfer between Python and C++ with explicit thread count control.

Sources: [contextualbandits/_cy_utils.pyx:8-34]()

### Parallel Processing Architecture

```mermaid
graph TB
    python_call["Python Function Call"]
    cython_wrapper["Cython Wrapper"]
    cpp_function["C++ Function"]
    openmp_dispatch["OpenMP Thread Dispatch"]
    
    subgraph "Thread Pool"
        thread1["Thread 1"]
        thread2["Thread 2"]
        threadn["Thread N"]
    end
    
    subgraph "Memory Access"
        contiguous_arrays["C-Contiguous Arrays"]
        direct_pointers["Direct Pointer Access"]
    end
    
    python_call --> cython_wrapper
    cython_wrapper --> contiguous_arrays
    contiguous_arrays --> direct_pointers
    cython_wrapper --> cpp_function
    cpp_function --> openmp_dispatch
    openmp_dispatch --> thread1
    openmp_dispatch --> thread2
    openmp_dispatch --> threadn
```

The architecture ensures that Python's GIL is released during C++ execution (`nogil` context), allowing true parallel processing across multiple threads while maintaining memory safety through proper array handling.

Sources: [contextualbandits/_cy_utils.pyx:52-59](), [contextualbandits/_cy_utils.pyx:115-123]()

## Performance-Critical Extension Modules

The build system creates optimized extension modules for different components of the contextual bandit algorithms:

### Extension Module Configuration

**Build Target Architecture**
```mermaid
graph TD
    setup_py["setup.py"]
    extension_config["Extension Configuration"]
    
    subgraph "Extension Modules"
        linreg_double["contextualbandits.linreg._wrapper_double"]
        linreg_float["contextualbandits.linreg._wrapper_float"]
        cy_utils["contextualbandits._cy_utils"]
    end
    
    subgraph "Source Files"
        linreg_double_pyx["linreg_double.pyx"]
        linreg_float_pyx["linreg_float.pyx"]
        cy_utils_pyx["_cy_utils.pyx"]
    end
    
    subgraph "Compilation Targets"
        numpy_integration["NumPy C API"]
        cpp_language["C++ Language Support"]
        optimization_flags["Compiler Optimizations"]
    end
    
    setup_py --> extension_config
    extension_config --> linreg_double
    extension_config --> linreg_float
    extension_config --> cy_utils
    
    linreg_double --> linreg_double_pyx
    linreg_float --> linreg_float_pyx
    cy_utils --> cy_utils_pyx
    
    extension_config --> numpy_integration
    extension_config --> cpp_language
    extension_config --> optimization_flags
```

Each extension module is configured with NumPy include directories and platform-specific optimization flags applied by the custom build class.

Sources: [setup.py:192-202]()

### Precision-Optimized Linear Regression

The package provides both single and double precision implementations of linear regression algorithms to balance performance and memory usage:

| Module | Precision | Use Case |
|--------|-----------|----------|
| `_wrapper_double` | 64-bit double | High-precision requirements |
| `_wrapper_float` | 32-bit float | Memory-constrained environments |

This dual-precision approach allows users to choose the appropriate trade-off between numerical accuracy and computational efficiency based on their specific contextual bandit requirements.

Sources: [setup.py:193-198]()

## Runtime Performance Considerations

The optimized components work together to provide high-performance contextual bandit implementations with several key performance characteristics:

### Memory Efficiency Strategies

- **C-contiguous array layouts** for optimal cache performance
- **In-place operations** where mathematically feasible  
- **Direct pointer access** to eliminate Python object overhead
- **Preallocated output arrays** to minimize memory allocation

### Computational Efficiency Features

- **Parallel execution** with OpenMP for multi-core utilization
- **BLAS/LAPACK integration** for optimized linear algebra
- **Compiler auto-vectorization** through appropriate flags
- **Thread-safe random number generation** for concurrent operations

Sources: [contextualbandits/_cy_utils.pyx:1-154](), [setup.py:1-203]()

---

# Page: Cython Extensions

# Cython Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/_cy_utils.pyx](contextualbandits/_cy_utils.pyx)
- [contextualbandits/linreg/linreg_double.pyx](contextualbandits/linreg/linreg_double.pyx)
- [contextualbandits/linreg/linreg_float.pyx](contextualbandits/linreg/linreg_float.pyx)

</details>



The Cython extensions provide high-performance numerical operations and optimized computational kernels for the contextualbandits package. These components implement performance-critical algorithms in Cython, offering significant speedups over pure Python implementations while maintaining seamless integration with the package's Python API.

For information about the C++ helper functions that these extensions interface with, see [C++ Helper Functions](#4.2). For details on BLAS/LAPACK integration used by these extensions, see [BLAS/LAPACK Integration](#4.3).

## Core Utility Extensions

The primary Cython utilities are implemented in `contextualbandits/_cy_utils.pyx`, which provides optimized implementations of common numerical operations used throughout the contextual bandit algorithms.

### Key Utility Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `_choice_over_rows` | Random sampling from probability distributions across matrix rows | `np.ndarray[long]` |
| `_matrix_inv_symm` | In-place symmetric matrix inversion with regularization | None (modifies input) |
| `_create_node_counters` | Efficient counting for tree-based algorithms | None (modifies counters) |
| `topN_byrow` | Extract top N elements per matrix row | `np.ndarray[long, ndim=2]` |
| `topN_byrow_softmax` | Top N sampling with softmax probabilities | `np.ndarray[long, ndim=2]` |

#### Choice and Sampling Operations

The `_choice_over_rows` function [contextualbandits/_cy_utils.pyx:36-60]() implements parallel random sampling from probability distributions, essential for Thompson Sampling and other stochastic bandit policies. It interfaces with the C++ function `choice_over_rows_cpp` to achieve high performance through multithreading.

#### Matrix Operations

The `_matrix_inv_symm` function [contextualbandits/_cy_utils.pyx:62-78]() performs regularized matrix inversion using LAPACK's `dpotrf` and `dpotri` routines. This is critical for maintaining numerical stability in linear bandit algorithms like LinUCB.

#### Top-N Selection

Two variants of top-N selection are provided:
- `topN_byrow` [contextualbandits/_cy_utils.pyx:100-125]() for deterministic selection
- `topN_byrow_softmax` [contextualbandits/_cy_utils.pyx:127-153]() for probabilistic selection with softmax sampling

**Cython Utilities Architecture**
```mermaid
graph TD
    subgraph "Python API Layer"
        ContextualBandits["Online Bandit Policies"]
        Utils["contextualbandits.utils"]
    end
    
    subgraph "Cython Interface Layer"
        CyUtils["_cy_utils.pyx"]
        ChoiceOverRows["_choice_over_rows"]
        MatrixInvSymm["_matrix_inv_symm"]
        TopNByrow["topN_byrow"]
        TopNSoftmax["topN_byrow_softmax"]
        CreateNodeCounters["_create_node_counters"]
    end
    
    subgraph "C++ Implementation Layer"
        CppHelpers["cy_cpp_helpers.cpp"]
        ChoiceCpp["choice_over_rows_cpp"]
        TopNCpp["topN_byrow_cpp"]
        TopNSoftmaxCpp["topN_softmax_cpp"]
    end
    
    subgraph "Mathematical Libraries"
        LAPACK["LAPACK (dpotrf, dpotri)"]
        BLAS["BLAS Operations"]
    end
    
    ContextualBandits --> Utils
    Utils --> CyUtils
    CyUtils --> ChoiceOverRows
    CyUtils --> MatrixInvSymm
    CyUtils --> TopNByrow
    CyUtils --> TopNSoftmax
    CyUtils --> CreateNodeCounters
    
    ChoiceOverRows --> ChoiceCpp
    TopNByrow --> TopNCpp
    TopNSoftmax --> TopNSoftmaxCpp
    MatrixInvSymm --> LAPACK
    
    ChoiceCpp --> CppHelpers
    TopNCpp --> CppHelpers
    TopNSoftmaxCpp --> CppHelpers
```

Sources: [contextualbandits/_cy_utils.pyx:1-154]()

## Linear Regression Extensions

The linear regression Cython extensions provide optimized implementations for both single and double precision floating-point arithmetic. These modules are essential for the performance of linear bandit algorithms.

### Precision Variants

The package provides two specialized implementations:

| Module | Precision | BLAS Prefix | C Type |
|--------|-----------|-------------|---------|
| `linreg_double.pyx` | Double (64-bit) | `d*` functions | `ctypes.c_double` |
| `linreg_float.pyx` | Single (32-bit) | `s*` functions | `ctypes.c_float` |

Both modules share the same algorithmic implementation through the common include file `linreg_untyped.pxi` [contextualbandits/linreg/linreg_double.pyx:27](), [contextualbandits/linreg/linreg_float.pyx:28](), but compile with different type definitions and BLAS/LAPACK function bindings.

### BLAS/LAPACK Function Mappings

The modules import optimized linear algebra routines with precision-specific prefixes:

**Double Precision BLAS Functions** [contextualbandits/linreg/linreg_double.pyx:3-14]():
- `dsyrk` → `tsyrk` (symmetric rank-k update)
- `dgemm` → `tgemm` (general matrix multiplication)
- `dgemv` → `tgemv` (general matrix-vector multiplication)
- `dsymv` → `tsymv` (symmetric matrix-vector multiplication)

**Single Precision BLAS Functions** [contextualbandits/linreg/linreg_float.pyx:3-14]():
- `ssyrk` → `tsyrk` (symmetric rank-k update)
- `sgemm` → `tgemm` (general matrix multiplication)
- `sgemv` → `tgemv` (general matrix-vector multiplication)
- `ssymv` → `tsymv` (symmetric matrix-vector multiplication)

**Linear Regression Cython Architecture**
```mermaid
graph TD
    subgraph "Python Linear Regression API"
        LinearRegression["LinearRegression"]
        ElasticNet["ElasticNet"]
    end
    
    subgraph "Cython Implementation Layer"
        LinregDouble["linreg_double.pyx"]
        LinregFloat["linreg_float.pyx"]
        LinregUntyped["linreg_untyped.pxi"]
    end
    
    subgraph "Type Definitions"
        DoubleTypes["real_t = double<br/>C_real_t = c_double"]
        FloatTypes["real_t = float<br/>C_real_t = c_float"]
    end
    
    subgraph "BLAS/LAPACK Bindings"
        DoubleBLAS["dsyrk, dgemm, dgemv<br/>dsymv, dsymm, dsyr"]
        FloatBLAS["ssyrk, sgemm, sgemv<br/>ssymv, ssymm, ssyr"]
        DoubleLAPACK["dposv, dpotri, dpotrf, dsyev"]
        FloatLAPACK["sposv, spotri, spotrf, ssyev"]
    end
    
    LinearRegression --> LinregDouble
    LinearRegression --> LinregFloat
    ElasticNet --> LinregDouble
    ElasticNet --> LinregFloat
    
    LinregDouble --> LinregUntyped
    LinregFloat --> LinregUntyped
    LinregDouble --> DoubleTypes
    LinregFloat --> FloatTypes
    
    LinregDouble --> DoubleBLAS
    LinregDouble --> DoubleLAPACK
    LinregFloat --> FloatBLAS
    LinregFloat --> FloatLAPACK
```

Sources: [contextualbandits/linreg/linreg_double.pyx:1-28](), [contextualbandits/linreg/linreg_float.pyx:1-29]()

## C++ Integration

The Cython extensions seamlessly integrate with C++ helper functions through external function declarations. The C++ functions are declared as `nogil` to enable parallel execution without Python's Global Interpreter Lock.

### External Function Interface

The C++ integration is established through `cdef extern` declarations [contextualbandits/_cy_utils.pyx:8-34]():

```python
cdef extern from "cy_cpp_helpers.cpp":
    void choice_over_rows_cpp(...) nogil
    void topN_byrow_cpp(...) nogil  
    void topN_softmax_cpp(...) nogil
```

### Threading and Performance

All C++ interfaced functions support multithreading through the `nthreads` parameter and execute with `nogil` context managers [contextualbandits/_cy_utils.pyx:52](), [contextualbandits/_cy_utils.pyx:115](), [contextualbandits/_cy_utils.pyx:143](), allowing for true parallel execution across multiple CPU cores.

### Memory Management

The extensions ensure proper memory layout and ownership through NumPy array requirements:
- `C_CONTIGUOUS`: Ensures C-style memory layout for efficient C++ access
- `OWNDATA`: Ensures Python owns the memory to prevent deallocation issues

**C++ Integration Data Flow**
```mermaid
graph LR
    subgraph "Python Data"
        NumpyArrays["NumPy Arrays<br/>(Python GIL)"]
    end
    
    subgraph "Cython Interface"
        CythonWrapper["Cython Function Wrappers"]
        MemoryPointers["C Memory Pointers<br/>(&array[0,0])"]
        NoGIL["nogil Context"]
    end
    
    subgraph "C++ Execution"
        CppFunctions["C++ Helper Functions<br/>(Parallel Execution)"]
        OpenMP["OpenMP Threading"]
    end
    
    NumpyArrays --> CythonWrapper
    CythonWrapper --> MemoryPointers
    MemoryPointers --> NoGIL
    NoGIL --> CppFunctions
    CppFunctions --> OpenMP
```

Sources: [contextualbandits/_cy_utils.pyx:8-60]()

## Performance Characteristics

The Cython extensions provide significant performance improvements through several optimization strategies:

### Compiler Optimizations

- **Bounds checking disabled**: `boundscheck(False)` eliminates array bounds checking overhead
- **None checking disabled**: `nonecheck(False)` removes null pointer checks
- **Wraparound disabled**: `wraparound(False)` disables negative indexing support
- **C-contiguous arrays**: Direct memory access without Python overhead

### Threading Support

All major computational functions support parallel execution:
- Matrix operations scale with available CPU cores
- Random number generation uses thread-safe seeding
- Memory layout optimized for cache efficiency

### Integration Benefits

The Cython extensions enable:
- **Zero-copy data transfer** between Python and C++ layers
- **BLAS/LAPACK acceleration** for linear algebra operations
- **Parallel execution** without Python GIL limitations
- **Type-specialized implementations** for optimal memory usage

Sources: [contextualbandits/_cy_utils.pyx:74-98](), [contextualbandits/linreg/linreg_double.pyx:21-25](), [contextualbandits/linreg/linreg_float.pyx:21-26]()

---

# Page: C++ Helper Functions

# C++ Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [contextualbandits/cy_cpp_helpers.cpp](contextualbandits/cy_cpp_helpers.cpp)

</details>



## Purpose and Scope

The C++ helper functions provide high-performance numerical operations that are critical for contextual bandit algorithms. These functions implement computationally intensive operations that require optimization beyond what Python can efficiently provide. The functions are designed to be called from Cython extensions and focus on parallel processing of arrays and probability distributions.

For information about the Cython interface layer that calls these functions, see [Cython Extensions](#4.1). For details about the underlying linear algebra operations, see [BLAS/LAPACK Integration](#4.3).

## Architecture Overview

The C++ helper functions serve as the performance-critical backend for array operations in contextual bandit algorithms. They implement specialized algorithms for sampling, sorting, and probability computations with OpenMP parallelization.

### Function Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        PythonAPI["Python API Functions"]
    end
    
    subgraph "Cython Interface"
        CythonWrapper["Cython Wrapper Functions"]
    end
    
    subgraph "C++ Helper Functions"
        choice_over_rows_cpp["choice_over_rows_cpp()"]
        topN_byrow_cpp["topN_byrow_cpp()"]
        topN_softmax_cpp["topN_softmax_cpp()"]
        weighted_partial_shuffle["weighted_partial_shuffle()"]
    end
    
    subgraph "System Libraries"
        OpenMP["OpenMP Threading"]
        STL["C++ STL"]
        RandomEngine["std::default_random_engine"]
    end
    
    PythonAPI --> CythonWrapper
    CythonWrapper --> choice_over_rows_cpp
    CythonWrapper --> topN_byrow_cpp
    CythonWrapper --> topN_softmax_cpp
    
    topN_softmax_cpp --> weighted_partial_shuffle
    
    choice_over_rows_cpp --> OpenMP
    topN_byrow_cpp --> OpenMP
    topN_softmax_cpp --> OpenMP
    
    choice_over_rows_cpp --> RandomEngine
    topN_softmax_cpp --> RandomEngine
    weighted_partial_shuffle --> RandomEngine
    
    topN_byrow_cpp --> STL
    weighted_partial_shuffle --> STL
```

Sources: [contextualbandits/cy_cpp_helpers.cpp:1-194]()

## Core Functions

### Random Sampling Operations

The C++ helpers implement two primary random sampling strategies for contextual bandit algorithms:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `choice_over_rows_cpp` | Weighted random sampling per row | Probability normalization, parallel processing |
| `topN_softmax_cpp` | Softmax-based top-N sampling | Tree-based weighted sampling, thread-safe RNG |

### Deterministic Selection Operations

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `topN_byrow_cpp` | Top-N selection by scores | Partial sorting, minimal memory allocation |
| `weighted_partial_shuffle` | Weighted sampling without replacement | Binary tree structure, efficient weight updates |

Sources: [contextualbandits/cy_cpp_helpers.cpp:13-194]()

## Function Implementation Details

### Choice Over Rows Function

The `choice_over_rows_cpp` function performs weighted random sampling across multiple rows simultaneously:

```mermaid
flowchart TD
    Input["Input: pred[] array (nrows x ncols)"]
    
    subgraph "Per Row Processing"
        Normalize["Normalize row to sum=1"]
        GenerateRandom["Generate random number"]
        CumulativeSum["Accumulate probabilities"]
        SelectAction["Select first action where cumsum >= random"]
    end
    
    subgraph "Parallelization"
        OpenMPLoop["#pragma omp parallel for"]
        ThreadLocalRNG["Thread-local random state"]
    end
    
    Output["Output: outp[] selected indices"]
    
    Input --> OpenMPLoop
    OpenMPLoop --> Normalize
    Normalize --> GenerateRandom
    GenerateRandom --> CumulativeSum
    CumulativeSum --> SelectAction
    SelectAction --> Output
    
    ThreadLocalRNG --> GenerateRandom
```

The function includes numerical precision safeguards by normalizing probabilities before sampling [contextualbandits/cy_cpp_helpers.cpp:34-36]().

Sources: [contextualbandits/cy_cpp_helpers.cpp:13-52]()

### Top-N Selection Function

The `topN_byrow_cpp` function efficiently finds the top N highest-scoring elements per row using partial sorting:

```mermaid
graph LR
    subgraph "Memory Management"
        ThreadLocalIndices["Thread-local index arrays"]
        PreAllocated["Pre-allocated std::vector<long>"]
    end
    
    subgraph "Algorithm Core"
        PartialSort["std::partial_sort()"]
        IndexComparator["Lambda comparator by scores"]
        CopyResults["Copy top-N indices to output"]
    end
    
    subgraph "Parallel Execution"
        StaticScheduling["schedule(static)"]
        ThreadSafety["Thread-safe index management"]
    end
    
    ThreadLocalIndices --> PartialSort
    PartialSort --> IndexComparator
    IndexComparator --> CopyResults
    
    StaticScheduling --> ThreadSafety
    ThreadSafety --> ThreadLocalIndices
```

The function optimizes memory usage by reusing index arrays across threads [contextualbandits/cy_cpp_helpers.cpp:69-72]().

Sources: [contextualbandits/cy_cpp_helpers.cpp:54-90]()

### Weighted Partial Shuffle Implementation

The `weighted_partial_shuffle` function implements a sophisticated tree-based sampling algorithm:

```mermaid
graph TB
    subgraph "Tree Structure"
        TreeInit["Initialize balanced binary tree"]
        LeafWeights["Set leaf weights from input"]
        InternalSums["Compute internal node sums"]
    end
    
    subgraph "Sampling Process"
        RandomDraw["Draw random number in [0, total_weight)"]
        TreeTraversal["Traverse tree based on random value"]
        ElementSelection["Select leaf element"]
        WeightUpdate["Zero out selected weight, update tree"]
    end
    
    subgraph "Tree Operations"
        ParentIndex["ix_parent() macro"]
        ChildIndex["ix_child() macro"]
        PowerOfTwo["pow2() for tree sizing"]
    end
    
    TreeInit --> LeafWeights
    LeafWeights --> InternalSums
    InternalSums --> RandomDraw
    RandomDraw --> TreeTraversal
    TreeTraversal --> ElementSelection
    ElementSelection --> WeightUpdate
    
    ParentIndex --> WeightUpdate
    ChildIndex --> TreeTraversal
    PowerOfTwo --> TreeInit
```

The algorithm uses binary tree macros for efficient parent/child navigation [contextualbandits/cy_cpp_helpers.cpp:94-95]().

Sources: [contextualbandits/cy_cpp_helpers.cpp:92-149]()

## Parallelization Strategy

### OpenMP Integration

The C++ helpers use conditional OpenMP compilation with fallback support:

```mermaid
graph TD
    subgraph "Compilation Modes"
        OpenMPAvailable["#ifdef _OPENMP"]
        OpenMPFallback["Thread count = 1"]
        ThreadFunction["omp_get_thread_num()"]
    end
    
    subgraph "Parallel Execution"
        StaticScheduling["schedule(static)"]
        ThreadPrivate["private() variables"]
        SharedData["shared() arrays"]
    end
    
    subgraph "Thread Safety"
        ThreadLocalRNG["Per-thread random generators"]
        ThreadLocalBuffers["Thread-specific work arrays"]
        AtomicFree["Lock-free algorithms"]
    end
    
    OpenMPAvailable --> StaticScheduling
    OpenMPFallback --> ThreadFunction
    
    StaticScheduling --> ThreadPrivate
    ThreadPrivate --> SharedData
    
    ThreadLocalRNG --> AtomicFree
    ThreadLocalBuffers --> AtomicFree
```

The code provides graceful degradation when OpenMP is unavailable [contextualbandits/cy_cpp_helpers.cpp:7-11]().

Sources: [contextualbandits/cy_cpp_helpers.cpp:7-11](), [contextualbandits/cy_cpp_helpers.cpp:27-28](), [contextualbandits/cy_cpp_helpers.cpp:75-77]()

### Random Number Generation

Thread-safe random number generation is implemented using separate generators per thread:

| Function | RNG Strategy | Thread Safety |
|----------|-------------|---------------|
| `choice_over_rows_cpp` | Single global generator with seed | Shared RNG state |
| `topN_softmax_cpp` | Per-row generators from global seed | Independent per-row state |

The `topN_softmax_cpp` function creates independent random generators for each row to ensure reproducible results regardless of thread scheduling [contextualbandits/cy_cpp_helpers.cpp:169-174]().

Sources: [contextualbandits/cy_cpp_helpers.cpp:22-23](), [contextualbandits/cy_cpp_helpers.cpp:169-174]()

## Integration with Contextual Bandit Algorithms

### Function Usage Patterns

The C++ helpers support specific algorithmic needs in contextual bandit implementations:

```mermaid
graph LR
    subgraph "Exploration Strategies"
        EpsilonGreedy["Epsilon-Greedy"]
        ThompsonSampling["Thompson Sampling"]
        UCB["Upper Confidence Bound"]
    end
    
    subgraph "C++ Helper Functions"
        choice_over_rows_cpp["choice_over_rows_cpp"]
        topN_byrow_cpp["topN_byrow_cpp"]
        topN_softmax_cpp["topN_softmax_cpp"]
    end
    
    subgraph "Data Patterns"
        ProbabilityMatrix["Probability matrices"]
        ScoreMatrix["Score matrices"]
        ActionSelection["Action selection"]
    end
    
    ThompsonSampling --> choice_over_rows_cpp
    UCB --> topN_byrow_cpp
    EpsilonGreedy --> topN_softmax_cpp
    
    choice_over_rows_cpp --> ProbabilityMatrix
    topN_byrow_cpp --> ScoreMatrix
    topN_softmax_cpp --> ActionSelection
```

Each function is optimized for specific data access patterns common in multi-armed bandit scenarios.

Sources: [contextualbandits/cy_cpp_helpers.cpp:13-194]()

## Performance Characteristics

### Computational Complexity

| Function | Time Complexity | Space Complexity | Parallelization |
|----------|----------------|------------------|-----------------|
| `choice_over_rows_cpp` | O(nrows × ncols) | O(1) per thread | Row-parallel |
| `topN_byrow_cpp` | O(nrows × ncols × log(n)) | O(ncols) per thread | Row-parallel |
| `topN_softmax_cpp` | O(nrows × n × log(ncols)) | O(log(ncols)) per thread | Row-parallel |

The functions are designed to scale linearly with the number of available CPU cores for large datasets.

### Memory Access Patterns

The implementations optimize cache performance through:
- Row-major memory access patterns
- Pre-allocated thread-local buffers  
- Minimal dynamic memory allocation during execution
- Efficient data structures for tree-based algorithms

Sources: [contextualbandits/cy_cpp_helpers.cpp:27-28](), [contextualbandits/cy_cpp_helpers.cpp:69-72](), [contextualbandits/cy_cpp_helpers.cpp:177]()

---

# Page: BLAS/LAPACK Integration

# BLAS/LAPACK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/linreg/linreg_double.pyx](contextualbandits/linreg/linreg_double.pyx)
- [contextualbandits/linreg/linreg_untyped.pxi](contextualbandits/linreg/linreg_untyped.pxi)

</details>



## Purpose and Scope

This document details how the contextualbandits package integrates with high-performance Basic Linear Algebra Subprograms (BLAS) and Linear Algebra Package (LAPACK) libraries to achieve optimal computational performance in linear algebra operations critical to contextual bandit algorithms. The integration provides efficient implementations of matrix operations, linear system solving, and eigenvalue computations essential for the linear regression components used throughout the package.

For information about the higher-level linear regression APIs that utilize these optimizations, see [LinearRegression and ElasticNet APIs](#3.1). For details about the Cython extensions that interface with these libraries, see [Cython Extensions](#4.1).

## Integration Architecture

The BLAS/LAPACK integration follows a layered architecture where Cython wrapper functions provide a unified interface to both libraries while handling different matrix layouts and data types.

**BLAS/LAPACK Integration Architecture**

```mermaid
flowchart TD
    subgraph "High-Level Linear Algebra Operations"
        FitModel["fit_model_noinv()"]
        FitModelInv["fit_model_inv()"]
        UpdateRunning["update_running_noinv()"]
        MatrixUpdate["update_matrices_noinv()"]
    end
    
    subgraph "Cython BLAS/LAPACK Wrappers"
        CblasTsyrk["cblas_tsyrk()"]
        CblasTgemm["cblas_tgemm()"]
        CblasTgemv["cblas_tgemv()"]
        CblasTsymv["cblas_tsymv()"]
        CblasTsyr["cblas_tsyr()"]
        LapackTposv["tposv()"]
        LapackTpotri["tpotri()"]
        LapackTsyev["tsyev()"]
    end
    
    subgraph "Native BLAS/LAPACK Libraries"
        BlasLevel3["BLAS Level 3<br/>Matrix-Matrix Operations"]
        BlasLevel2["BLAS Level 2<br/>Matrix-Vector Operations"]
        BlasLevel1["BLAS Level 1<br/>Vector Operations"]
        LapackSolvers["LAPACK<br/>Linear System Solvers"]
        LapackEigen["LAPACK<br/>Eigenvalue Solvers"]
    end
    
    FitModel --> CblasTsyrk
    FitModel --> CblasTgemm
    FitModelInv --> CblasTsymv
    UpdateRunning --> CblasTsyr
    MatrixUpdate --> CblasTgemv
    
    CblasTsyrk --> BlasLevel3
    CblasTgemm --> BlasLevel3
    CblasTgemv --> BlasLevel2
    CblasTsymv --> BlasLevel2
    CblasTsyr --> BlasLevel2
    
    LapackTposv --> LapackSolvers
    LapackTpotri --> LapackSolvers
    LapackTsyev --> LapackEigen
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:253-340](), [contextualbandits/linreg/linreg_double.pyx:3-20]()

## BLAS Function Wrappers

The package implements Cython wrapper functions that handle the complexity of interfacing with BLAS libraries while providing consistent behavior across different matrix layouts.

### Level 3 BLAS Operations

**Matrix-Matrix Operations**

| Wrapper Function | BLAS Operation | Purpose |
|------------------|----------------|---------|
| `cblas_tsyrk` | Symmetric Rank-K Update | Compute X^T * X efficiently |
| `cblas_tgemm` | General Matrix Multiply | Matrix multiplication with weights |
| `cblas_tsymm` | Symmetric Matrix Multiply | Multiplication with symmetric matrices |

The `cblas_tsyrk` function is particularly important for computing covariance matrices:

```mermaid
flowchart LR
    subgraph "cblas_tsyrk Implementation"
        Input["X[m,n] Matrix"]
        LayoutCheck{"Layout Check<br/>CblasRowMajor<br/>vs CblasColMajor"}
        TransposeLogic["Transpose Logic<br/>CblasTrans vs CblasNoTrans"]
        BlasCall["tsyrk() Call"]
        Output["XtX[n,n] Result"]
    end
    
    Input --> LayoutCheck
    LayoutCheck --> TransposeLogic
    TransposeLogic --> BlasCall
    BlasCall --> Output
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:33-66](), [contextualbandits/linreg/linreg_untyped.pxi:67-107](), [contextualbandits/linreg/linreg_untyped.pxi:152-187]()

### Level 2 BLAS Operations

**Matrix-Vector Operations**

The package extensively uses Level 2 BLAS operations for vector computations and matrix-vector products:

| Function | Operation | Usage Context |
|----------|-----------|---------------|
| `cblas_tgemv` | General Matrix-Vector Product | Computing X^T * y for regression |
| `cblas_tsymv` | Symmetric Matrix-Vector Product | Confidence interval calculations |
| `cblas_tsyr` | Symmetric Rank-1 Update | Online matrix updates |

The `cblas_tsymv` function handles symmetric matrix operations efficiently:

```mermaid
graph TD
    subgraph "cblas_tsymv Layout Handling"
        LayoutInput["Matrix Layout<br/>CblasRowMajor/CblasColMajor"]
        UploInput["Triangle Storage<br/>CblasUpper/CblasLower"]
        LayoutConvert["Layout Conversion Logic"]
        TsymvCall["tsymv() Native Call"]
    end
    
    LayoutInput --> LayoutConvert
    UploInput --> LayoutConvert
    LayoutConvert --> TsymvCall
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:108-131](), [contextualbandits/linreg/linreg_untyped.pxi:132-151](), [contextualbandits/linreg/linreg_untyped.pxi:188-208]()

## LAPACK Integration

The package leverages LAPACK for advanced linear algebra operations including matrix decomposition and linear system solving.

### Linear System Solvers

**LAPACK Solver Integration**

```mermaid
flowchart TD
    subgraph "Linear System Solving Pipeline"
        SystemInput["Linear System<br/>Ax = b"]
        CholeskyPath["Cholesky Decomposition<br/>tposv()"]
        InversionPath["Matrix Inversion<br/>tpotri()"]
        SolutionOutput["Solution Vector x"]
        InverseOutput["Inverse Matrix A^-1"]
    end
    
    SystemInput --> CholeskyPath
    CholeskyPath --> SolutionOutput
    CholeskyPath --> InversionPath
    InversionPath --> InverseOutput
```

The `fit_model_noinv` function demonstrates the integration:

```python
# From linreg_untyped.pxi lines 282-294
tposv(&lo, &n_plusb, &one_int, &XtX[0,0], &n_plusb, &XtY[0], &n_plusb, &ignore)
if calc_inv:
    tpotri(&lo, &n_plusb, &XtX[0,0], &n_plusb, &ignore)
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:282-297](), [contextualbandits/linreg/linreg_double.pyx:15-20]()

### Eigenvalue Decomposition

The package implements eigenvalue decomposition for multivariate normal sampling used in Thompson Sampling algorithms:

```mermaid
graph TD
    subgraph "Eigenvalue Decomposition for MVN Sampling"
        CovMatrix["Covariance Matrix Σ"]
        EigenDecomp["tsyev() Decomposition"]
        EigenVecs["Eigenvectors V"]
        EigenVals["Eigenvalues λ"]
        Multiplier["Sampling Multiplier<br/>V * sqrt(λ)"]
        MVNSample["Multivariate Normal Sample"]
    end
    
    CovMatrix --> EigenDecomp
    EigenDecomp --> EigenVecs
    EigenDecomp --> EigenVals
    EigenVecs --> Multiplier
    EigenVals --> Multiplier
    Multiplier --> MVNSample
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:758-804](), [contextualbandits/linreg/linreg_untyped.pxi:842-882]()

## Matrix Layout Management

The integration handles both row-major and column-major matrix layouts transparently through the CBLAS enumeration system.

### Layout Enumeration System

**CBLAS Layout Constants**

```mermaid
classDiagram
    class CBLAS_ORDER {
        +CblasRowMajor: 101
        +CblasColMajor: 102
    }
    
    class CBLAS_TRANSPOSE {
        +CblasNoTrans: 111
        +CblasTrans: 112  
        +CblasConjTrans: 113
    }
    
    class CBLAS_UPLO {
        +CblasUpper: 121
        +CblasLower: 122
    }
    
    class CBLAS_SIDE {
        +CblasLeft: 141
        +CblasRight: 142
    }
```

The layout conversion logic ensures consistent behavior regardless of input matrix layout:

| Input Layout | BLAS Parameter Conversion | Purpose |
|--------------|---------------------------|---------|
| Row-Major | `uplo = 'L'` → `uplo = 'U'` | Transpose triangle storage |
| Column-Major | `trans = 'T'` → `trans = 'N'` | Adjust transpose operations |
| Fortran-Contiguous | Direct parameter mapping | Preserve native layout |

Sources: [contextualbandits/linreg/linreg_untyped.pxi:9-32](), [contextualbandits/linreg/linreg_untyped.pxi:39-64]()

## Sparse Matrix Operations

The package provides optimized routines for sparse matrix operations that bypass BLAS when appropriate while maintaining computational efficiency.

### Sparse-Dense Operations

**Sparse Matrix Integration**

```mermaid
flowchart TD
    subgraph "Sparse Matrix Processing"
        CSRInput["CSR Matrix Input<br/>data, indices, indptr"]
        TypeCasting["cast_csr()<br/>Type Conversion"]
        DenseSpOp["tsymv_dense_sp()<br/>Sparse-Dense Product"]
        DotProduct["tdot_dense_sp()<br/>Sparse Dot Product"]
        UpdateOp["Matrix Update<br/>Sherman-Morrison"]
    end
    
    CSRInput --> TypeCasting
    TypeCasting --> DenseSpOp
    DenseSpOp --> DotProduct
    DotProduct --> UpdateOp
```

The `tsymv_dense_sp` function implements efficient sparse-dense symmetric matrix-vector products:

```python
# Specialized sparse-dense operation
for rowA in range(n_plusb):
    for i in range(indptr[row], indptr[row+1]):
        col = indices[i]
        outp[rowA] += A[(col + rowA*n_plusb) if (col >= rowA) else (rowA + col*n_plusb)] * data[i]
```

Sources: [contextualbandits/linreg/linreg_untyped.pxi:210-228](), [contextualbandits/linreg/linreg_untyped.pxi:245-252](), [contextualbandits/linreg/linreg_untyped.pxi:567-587]()

## Data Type Templating

The integration supports multiple precision levels through Cython templating, allowing the same algorithms to work with different floating-point precisions.

### Precision Support

**Type Template System**

| Precision | Cython Type | BLAS/LAPACK Prefix | File |
|-----------|-------------|-------------------|------|
| Double | `real_t = double` | `d*` (dgemm, dposv) | `linreg_double.pyx` |
| Single | `real_t = float` | `s*` (sgemm, sposv) | `linreg_float.pyx` |

The templating allows the same high-level interface to use different precision backends:

```python
# Template instantiation for double precision
from scipy.linalg.cython_blas cimport (
    dsyrk as tsyrk,
    dgemm as tgemm,
    dgemv as tgemv
)
```

Sources: [contextualbandits/linreg/linreg_double.pyx:3-27](), [contextualbandits/linreg/linreg_untyped.pxi:239-241]()

## Performance Optimizations

The BLAS/LAPACK integration includes several performance optimizations tailored for contextual bandit workloads.

### Memory Layout Optimization

**Contiguous Memory Management**

```mermaid
graph TD
    subgraph "Memory Layout Optimization"
        InputMatrix["Input Matrix"]
        LayoutCheck{"np.isfortran()<br/>Layout Check"}
        Conversion["np.ascontiguousarray()<br/>Layout Conversion"]
        BlasOptimal["BLAS-Optimized<br/>Memory Access"]
        Performance["Improved<br/>Cache Performance"]
    end
    
    InputMatrix --> LayoutCheck
    LayoutCheck -->|"Not Optimal"| Conversion
    LayoutCheck -->|"Optimal"| BlasOptimal
    Conversion --> BlasOptimal
    BlasOptimal --> Performance
```

The system automatically converts matrices to optimal layouts for BLAS operations:

```python
# Automatic layout optimization
X = np.require(X, dtype=X.dtype, requirements=["F_CONTIGUOUS"])
if np.isfortran(X):
    X = np.ascontiguousarray(X)
```

### Sherman-Morrison Updates

The package implements Sherman-Morrison formula updates for efficient online learning:

| Operation | Standard Cost | Sherman-Morrison Cost | Benefit |
|-----------|---------------|----------------------|---------|
| Matrix Inversion | O(n³) | O(n²) | Significant for online updates |
| Covariance Update | O(n³) | O(n²) | Maintains numerical stability |

Sources: [contextualbandits/linreg/linreg_untyped.pxi:509-600](), [contextualbandits/linreg/linreg_untyped.pxi:692-732](), [contextualbandits/linreg/linreg_untyped.pxi:316-317]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/offpolicy_learning.ipynb](example/offpolicy_learning.ipynb)
- [example/online_contextual_bandits.ipynb](example/online_contextual_bandits.ipynb)
- [plots/offpolicy.png](plots/offpolicy.png)

</details>



This section provides practical examples and step-by-step tutorials demonstrating how to use the contextualbandits package for different scenarios. The examples cover both online contextual bandit algorithms and off-policy learning techniques, using real datasets to illustrate key concepts and implementation patterns.

For information about the underlying algorithm implementations, see [Core Modules](#2). For policy evaluation methods, see [Policy Evaluation](#2.3).

## Overview

The package includes two comprehensive Jupyter notebook tutorials that demonstrate different aspects of contextual bandit learning:

| Tutorial | File | Focus Area | Key Algorithms |
|----------|------|------------|----------------|
| Online Learning | `example/online_contextual_bandits.ipynb` | Real-time policy learning with exploration-exploitation | `BootstrappedUCB`, `BootstrappedTS`, `EpsilonGreedy`, `AdaptiveGreedy` |
| Off-policy Learning | `example/offpolicy_learning.ipynb` | Learning from historical data with bias correction | `OffsetTree`, `DoublyRobustEstimator`, `SeparateClassifiers` |

Both tutorials use the Bibtex multi-label dataset to simulate contextual bandit scenarios where only partial reward information is available.

## Tutorial Architecture

```mermaid
graph TB
    subgraph "Tutorial Framework"
        DataLoader["parse_data()"]
        BatchSim["simulate_rounds()"]
        Evaluator["evaluateFullyLabeled()"]
    end
    
    subgraph "Online Tutorial Components"
        OnlineAlgs["BootstrappedUCB<br/>BootstrappedTS<br/>LogisticUCB<br/>EpsilonGreedy<br/>AdaptiveGreedy<br/>ExploreFirst<br/>ActiveExplorer<br/>SoftmaxExplorer"]
        BatchProcess["Batch Processing<br/>batch_size=50"]
        OnlineEval["Incremental Evaluation"]
    end
    
    subgraph "Off-policy Tutorial Components"
        ExplorerPolicy["LogisticRegression<br/>Explorer Policy"]
        OffpolicyAlgs["OffsetTree<br/>DoublyRobustEstimator<br/>SeparateClassifiers"]
        StaticEval["Static Evaluation"]
    end
    
    DataLoader --> OnlineAlgs
    DataLoader --> ExplorerPolicy
    OnlineAlgs --> BatchSim
    BatchSim --> OnlineEval
    ExplorerPolicy --> OffpolicyAlgs
    OffpolicyAlgs --> StaticEval
    Evaluator --> OnlineEval
    Evaluator --> StaticEval
```

Sources: [example/online_contextual_bandits.ipynb:1-600](), [example/offpolicy_learning.ipynb:1-400]()

## Data Preprocessing Pipeline

Both tutorials share a common data preprocessing approach that converts multi-label datasets into contextual bandit format:

```mermaid
graph LR
    RawData["Bibtex Dataset<br/>7395 samples<br/>1836 features<br/>159 labels"]
    Parser["parse_data()"]
    Features["X: Feature Matrix<br/>np.ascontiguousarray"]
    Labels["y: Binary Labels<br/>MultiLabelBinarizer"]
    
    RawData --> Parser
    Parser --> Features
    Parser --> Labels
    
    subgraph "Contextual Bandit Simulation"
        Features --> Actions["Selected Actions<br/>action_chosen"]
        Labels --> Rewards["Observed Rewards<br/>rewards_received"]
        Actions --> BanditData["(X, a, r) Tuples"]
        Rewards --> BanditData
    end
```

The `parse_data` function handles the conversion from sparse libsvm format to dense arrays suitable for contextual bandit algorithms.

Sources: [example/online_contextual_bandits.ipynb:106-148](), [example/offpolicy_learning.ipynb:106-121]()

## Online Learning Tutorial Flow

The online learning tutorial demonstrates incremental policy learning with exploration strategies:

```mermaid
graph TD
    Setup["Initial Setup<br/>batch_size=50<br/>nchoices=159<br/>beta_prior settings"]
    
    InitBatch["Initial Random Batch<br/>np.random.randint(nchoices)"]
    
    ModelInit["Policy Initialization<br/>model.fit(X, a, r)"]
    
    SimLoop["Simulation Loop<br/>simulate_rounds()"]
    
    subgraph "Per-Batch Processing"
        Predict["model.predict(X_batch)"]
        Observe["Extract Rewards<br/>y[actions_this_batch]"]
        Refit["model.fit(X_accumulated, a_accumulated, r_accumulated)"]
    end
    
    Results["Performance Comparison<br/>Visualization"]
    
    Setup --> InitBatch
    InitBatch --> ModelInit
    ModelInit --> SimLoop
    SimLoop --> Predict
    Predict --> Observe
    Observe --> Refit
    Refit --> SimLoop
    SimLoop --> Results
```

The tutorial implements batch processing where policies are retrained after every 50 observations, simulating an online learning environment.

Sources: [example/online_contextual_bandits.ipynb:236-286](), [example/online_contextual_bandits.ipynb:275-286]()

## Off-policy Learning Tutorial Flow

The off-policy tutorial demonstrates learning from biased historical data:

```mermaid
graph TD
    SeedData["Seed Data<br/>rows 0-3000<br/>Fully Labeled"]
    
    ExplorerTrain["Train Explorer Policy<br/>LogisticRegression"]
    
    BiasedData["Generate Biased Data<br/>rows 0-5000<br/>explorer.predict()"]
    
    ExtractProbs["Extract Action Probabilities<br/>predict_proba()"]
    
    subgraph "Off-policy Methods"
        SepClass["SeparateClassifiers<br/>+beta_prior/smoothing"]
        OffsetTree["OffsetTree<br/>+action_probabilities"]
        DoublyRobust["DoublyRobustEstimator<br/>+reward_estimator"]
    end
    
    TestEval["Test Set Evaluation<br/>rows 5000-7395"]
    
    SeedData --> ExplorerTrain
    ExplorerTrain --> BiasedData
    BiasedData --> ExtractProbs
    ExtractProbs --> SepClass
    ExtractProbs --> OffsetTree
    ExtractProbs --> DoublyRobust
    SepClass --> TestEval
    OffsetTree --> TestEval
    DoublyRobust --> TestEval
```

The tutorial creates a stationary exploration policy using early data, then uses it to generate biased action selections for the off-policy learning algorithms.

Sources: [example/offpolicy_learning.ipynb:136-171](), [example/offpolicy_learning.ipynb:283-290]()

## Key Implementation Patterns

### Beta Prior Configuration

Both tutorials demonstrate the importance of beta priors for handling arms with limited data:

```mermaid
graph LR
    BetaPrior["Beta Prior Types"]
    
    Auto["beta_prior='auto'<br/>Automatic Selection"]
    Manual["beta_prior=((a,b), c)<br/>Manual Parameters"]
    Smoothing["smoothing=(1,2)<br/>Alternative Approach"]
    None["beta_prior=None<br/>No Regularization"]
    
    BetaPrior --> Auto
    BetaPrior --> Manual
    BetaPrior --> Smoothing
    BetaPrior --> None
    
    Auto --> Performance1["0.08977 reward"]
    Manual --> Performance2["Varies by algorithm"]
    Smoothing --> Performance3["0.17996 reward"]
    None --> Performance4["0.01962 reward"]
```

The tutorials show that proper regularization significantly improves performance, especially with `smoothing=(1,2)` parameters.

Sources: [example/online_contextual_bandits.ipynb:174-178](), [example/offpolicy_learning.ipynb:230-235](), [example/offpolicy_learning.ipynb:254-260]()

### Policy Evaluation Integration

The tutorials demonstrate how to use the evaluation module:

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `evaluateFullyLabeled` | Automated batch evaluation | Alternative to manual predict-evaluate-refit loops |
| Manual evaluation | Custom metric calculation | `np.mean(y[test_indices, predicted_actions])` |
| Performance tracking | Algorithm comparison | Store rewards per batch for visualization |

Sources: [example/online_contextual_bandits.ipynb:105](), [example/offpolicy_learning.ipynb:200-202]()

## Algorithm Comparison Results

### Online Learning Performance

The online tutorial demonstrates relative performance across different exploration strategies:

| Algorithm | Key Parameters | Performance Characteristics |
|-----------|----------------|----------------------------|
| `BootstrappedUCB` | `percentile=80` | Upper confidence bound approach |
| `BootstrappedTS` | Thompson sampling | Probabilistic exploration |
| `EpsilonGreedy` | Epsilon exploration | Simple random exploration |
| `AdaptiveGreedy` | `decay_type='percentile'` | Adaptive exploration rate |
| `ExploreFirst` | `explore_rounds=1500` | Pure exploration then exploitation |

### Off-policy Learning Performance

The off-policy tutorial shows algorithm performance on biased data:

| Method | Configuration | Test Reward | Notes |
|--------|---------------|-------------|-------|
| `SeparateClassifiers` (naive) | No regularization | 0.01962 | Poor performance without priors |
| `SeparateClassifiers` + Prior | `beta_prior="auto"` | 0.08977 | Significant improvement |
| `SeparateClassifiers` + Smoothing | `smoothing=(1,2)` | 0.17996 | Best performance |
| `OffsetTree` | With probabilities | 0.31733 | Strong bias correction |
| `DoublyRobustEstimator` | Ridge + LogisticRegression | 0.06012 | Limited for discrete rewards |

Sources: [example/offpolicy_learning.ipynb:278-371]()

## Integration with Core Modules

The tutorials demonstrate integration patterns with the core package modules:

```mermaid
graph TB
    subgraph "Tutorial Layer"
        Notebooks["Jupyter Notebooks"]
        DataPrep["Data Preprocessing"]
        Evaluation["Performance Evaluation"]
    end
    
    subgraph "Core Package Integration"
        OnlineModule["contextualbandits.online"]
        OffpolicyModule["contextualbandits.offpolicy"]
        EvalModule["contextualbandits.evaluation"]
    end
    
    subgraph "External Dependencies"
        SklearnBase["sklearn.linear_model.LogisticRegression"]
        NumpyOps["numpy array operations"]
        DataViz["matplotlib visualization"]
    end
    
    Notebooks --> OnlineModule
    Notebooks --> OffpolicyModule
    DataPrep --> NumpyOps
    Evaluation --> EvalModule
    OnlineModule --> SklearnBase
    OffpolicyModule --> SklearnBase
    Evaluation --> DataViz
```

This architecture allows users to understand how the core algorithms integrate with standard machine learning workflows and external libraries.

Sources: [example/online_contextual_bandits.ipynb:167-210](), [example/offpolicy_learning.ipynb:194-203](), [example/offpolicy_learning.ipynb:283-325]()

---

# Page: Online Learning Tutorial

# Online Learning Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/online_contextual_bandits.ipynb](example/online_contextual_bandits.ipynb)

</details>



## Purpose and Scope

This tutorial provides a step-by-step guide to implementing online contextual bandit algorithms using the `contextualbandits.online` module. It covers the fundamental concepts, policy selection strategies, and practical implementation patterns for real-time learning scenarios where data arrives sequentially and decisions must be made immediately.

For off-policy evaluation and learning from historical data, see [Off-policy Learning Tutorial](#5.2). For detailed API documentation of the online policies, see [Online Contextual Bandits](#2.1).

## Online Learning Overview

Online contextual bandit learning operates in a sequential decision-making framework where:

1. Context arrives (features describing the current situation)
2. Algorithm selects an action based on current knowledge  
3. Reward is observed for the chosen action
4. Algorithm updates its policy using the new information
5. Process repeats for the next context

```mermaid
sequenceDiagram
    participant Environment
    participant Policy as "Online Policy"
    participant Learner as "Internal Learner"
    
    loop "Online Learning Loop"
        Environment->>Policy: "Context (X)"
        Policy->>Learner: "Query for action selection"
        Learner-->>Policy: "Action probabilities/scores"
        Policy->>Environment: "Selected action (a)"
        Environment->>Policy: "Reward (r)"
        Policy->>Learner: "Update with (X, a, r)"
        Note over Learner: "Model parameters updated"
    end
```

Sources: Architecture diagrams showing online learning flow

## Core Policy Architecture

The online learning system is built around the `_OneVsRest` orchestrator that manages multiple single-arm algorithms. Each policy type implements different exploration strategies while sharing common infrastructure.

```mermaid
graph TD
    Context["Context X"] --> PolicySelector["Policy Selection"]
    
    subgraph "Policy Types"
        PolicySelector --> TS["Thompson Sampling<br/>BootstrappedTS<br/>LogisticTS<br/>LinTS"]
        PolicySelector --> UCB["Upper Confidence Bound<br/>BootstrappedUCB<br/>LogisticUCB<br/>LinUCB"]
        PolicySelector --> Explore["Exploration Strategies<br/>EpsilonGreedy<br/>AdaptiveGreedy<br/>ExploreFirst"]
    end
    
    TS --> OneVsRest["_OneVsRest<br/>Multi-Arm Orchestrator"]
    UCB --> OneVsRest
    Explore --> OneVsRest
    
    OneVsRest --> SingleArm["LinUCB_TS_single<br/>LogisticUCB_TS_single"]
    
    SingleArm --> Action["Selected Action"]
    Action --> Environment["Environment"]
    Environment --> Reward["Reward Signal"]
    Reward --> SingleArm
    
    subgraph "Backend Support"
        SingleArm --> Utils["Numerical Utilities<br/>choice_over_rows<br/>topN_byrow"]
        SingleArm --> LinReg["LinearRegression<br/>partial_fit support"]
    end
```

Sources: Architecture diagrams showing core computational flow and policy hierarchy

## Basic Online Learning Workflow

### Step 1: Policy Initialization

The first step involves selecting and configuring an appropriate online policy. The choice depends on your specific requirements for exploration vs exploitation and computational constraints.

| Policy Type | Best For | Key Parameters |
|-------------|----------|----------------|
| `LinUCB` | Linear contexts, fast updates | confidence parameter |
| `LogisticUCB` | Binary rewards, probabilistic | regularization strength |
| `BootstrappedTS` | Thompson sampling with bootstrap | number of bootstraps |
| `EpsilonGreedy` | Simple exploration | epsilon decay schedule |

### Step 2: Sequential Decision Making

The core online learning loop involves these operations managed by the `_OneVsRest` orchestrator:

```mermaid
flowchart TD
    Start["Initialize Policy"] --> GetContext["Receive Context X"]
    GetContext --> Predict["policy.decision(X)"]
    
    subgraph "Decision Process"
        Predict --> CheckExplore{"Exploration<br/>Strategy?"}
        CheckExplore -->|"Thompson Sampling"| SamplePosterior["Sample from<br/>posterior distribution"] 
        CheckExplore -->|"Upper Confidence"| ComputeUCB["Compute UCB scores<br/>for all actions"]
        CheckExplore -->|"Epsilon Greedy"| EpsilonChoice["Random vs<br/>greedy choice"]
        
        SamplePosterior --> SelectAction["Select action<br/>with highest score"]
        ComputeUCB --> SelectAction
        EpsilonChoice --> SelectAction
    end
    
    SelectAction --> ExecuteAction["Execute action<br/>in environment"]
    ExecuteAction --> ObserveReward["Observe reward r"]
    ObserveReward --> UpdatePolicy["policy.fit(X, a, r)"]
    UpdatePolicy --> GetContext
```

Sources: Architecture diagrams showing online evaluation and policy flow

### Step 3: Policy Updates

Each policy type implements different update mechanisms through the `partial_fit` interface:

- **Linear policies**: Update coefficient matrices using incremental least squares
- **Logistic policies**: Perform gradient-based updates on logistic regression parameters  
- **Bootstrap policies**: Update multiple model instances for uncertainty quantification
- **Exploration policies**: Adjust exploration parameters based on observed performance

## Advanced Implementation Patterns

### Multi-Armed Orchestration

The `_OneVsRest` class serves as the central orchestrator, managing separate learners for each action while providing a unified interface:

```mermaid
graph LR
    subgraph "Multi-Arm Management"
        OneVsRest["_OneVsRest"] --> Arm1["Single-Arm Learner<br/>Action 1"]
        OneVsRest --> Arm2["Single-Arm Learner<br/>Action 2"] 
        OneVsRest --> ArmN["Single-Arm Learner<br/>Action N"]
    end
    
    subgraph "Shared Infrastructure"
        Utils["_cy_utils<br/>choice_over_rows<br/>topN_byrow"] --> OneVsRest
        LinReg["LinearRegression<br/>matrix_inv_symm"] --> Arm1
        LinReg --> Arm2
        LinReg --> ArmN
    end
    
    subgraph "Performance Backend"
        CyUtils["Cython Extensions<br/>_cy_utils.pyx"] --> Utils
        CppHelpers["C++ Helpers<br/>cy_cpp_helpers.cpp"] --> CyUtils
        BLAS["BLAS/LAPACK<br/>Optimized Linear Algebra"] --> LinReg
    end
```

Sources: Architecture diagrams showing module dependencies and performance optimization

### Numerical Optimization

The system leverages several optimization layers for performance:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `_cy_utils.pyx` | Fast array operations | `choice_over_rows`, `topN_byrow` |
| `cy_cpp_helpers.cpp` | Parallel computations | Matrix operations, threading |
| BLAS/LAPACK | Linear algebra | `matrix_inv_symm`, matrix multiplication |

### Integration with Linear Regression

Online policies integrate tightly with the specialized `LinearRegression` components that support incremental learning:

```mermaid
flowchart TD
    OnlinePolicy["Online Policy<br/>(LinUCB, LogisticUCB)"] --> LinRegAPI["LinearRegression API<br/>partial_fit interface"]
    
    LinRegAPI --> Dispatcher["Implementation Dispatcher"]
    
    subgraph "Backend Implementations"
        Dispatcher --> Float32["linreg_float.pyx<br/>Single precision"]
        Dispatcher --> Float64["linreg_double.pyx<br/>Double precision"]
    end
    
    Float32 --> BLAS1["BLAS Operations<br/>Level 1, 2, 3"]
    Float64 --> BLAS2["BLAS Operations<br/>Level 1, 2, 3"]
    
    BLAS1 --> Update["Incremental Parameter<br/>Updates"]
    BLAS2 --> Update
    
    Update --> OnlinePolicy
```

Sources: Architecture diagrams showing linear regression system integration

## Performance Considerations

### Memory Management

Online learning requires careful memory management since models must persist and update continuously:

- Use `partial_fit` methods to avoid recomputing from scratch
- Configure buffer sizes appropriately for your data volume
- Consider precision trade-offs between `float32` and `float64` implementations

### Computational Efficiency  

The package provides several performance optimizations:

- Compiled Cython extensions for numerical operations
- Direct BLAS/LAPACK integration for linear algebra
- Parallel processing support through C++ helpers
- Optimized matrix inversion and multiplication routines

### Scalability Patterns

For large-scale deployments:

1. **Batch Processing**: Accumulate updates and apply in batches using vectorized operations
2. **Parallel Arms**: Leverage multi-threading for independent arm updates  
3. **Memory Pooling**: Reuse allocated arrays to minimize garbage collection
4. **Incremental Learning**: Use `partial_fit` patterns to avoid full retraining

Sources: [setup.py](), [_cy_utils.pyx](), [cy_cpp_helpers.cpp](), build system architecture diagrams

---

# Page: Off-policy Learning Tutorial

# Off-policy Learning Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/offpolicy_learning.ipynb](example/offpolicy_learning.ipynb)
- [plots/bibtex_results.png](plots/bibtex_results.png)
- [plots/offpolicy.png](plots/offpolicy.png)

</details>



## Purpose and Scope

This tutorial demonstrates how to build contextual bandit policies from previously collected data using the `contextualbandits.offpolicy` module. Unlike online learning where policies adapt during real-time interactions, off-policy learning constructs exploit-only policies from logged data containing features, actions, rewards, and probability estimates from the original exploration policy.

For information about the core off-policy algorithms and their APIs, see [Off-policy Learning](#2.2). For evaluating policies using off-policy data, see [Policy Evaluation](#2.3). For online policy learning during live interactions, see [Online Learning Tutorial](#5.1).

## Problem Setup and Data Requirements

Off-policy learning addresses the challenge of building better policies when you have historical data from a different (potentially suboptimal) exploration policy. The key challenge is handling the bias introduced by the data collection process - better policies become more biased toward the original policy's choices.

### Data Requirements

Off-policy algorithms require four key data components:

- **Features (X)**: Context information for each decision point
- **Actions (a)**: Choices made by the exploration policy  
- **Rewards (r)**: Observed outcomes for chosen actions
- **Probabilities (p)**: Estimated probability the exploration policy assigned to chosen actions

```mermaid
graph TD
    ExplorationPolicy["Exploration Policy<br/>(e.g., LogisticRegression)"] --> ActionSelection["Action Selection<br/>predict()"]
    ActionSelection --> ObservedReward["Observed Reward<br/>r_observed"]
    ActionSelection --> ProbabilityEstimate["Probability Estimate<br/>predict_proba()"]
    
    ContextFeatures["Context Features<br/>X"] --> ExplorationPolicy
    ContextFeatures --> OffPolicyAlgorithm["Off-policy Algorithm<br/>OffsetTree / DoublyRobustEstimator"]
    ObservedReward --> OffPolicyAlgorithm
    ProbabilityEstimate --> OffPolicyAlgorithm
    ActionSelection --> OffPolicyAlgorithm
    
    OffPolicyAlgorithm --> NewPolicy["Trained Policy<br/>predict()"]
```

Sources: [example/offpolicy_learning.ipynb:35-44]()

## Off-policy Learning Algorithms

The `contextualbandits.offpolicy` module implements two primary approaches that use exploration probabilities to reduce bias:

### OffsetTree Algorithm

The `OffsetTree` class uses a tree-based approach where low-reward observations are replaced with simulated high-reward alternatives. When the observed reward for action `a` is low, the algorithm pretends a different action `a'` was chosen with a corresponding higher reward.

### DoublyRobustEstimator Algorithm  

The `DoublyRobustEstimator` uses a baseline reward estimate and applies corrections when actual data is available. The method is "doubly robust" because it remains accurate if either the reward estimator or probability estimator is correct.

```mermaid
graph LR
    subgraph "Off-policy Algorithm Architecture"
        BaseAlgorithm["Base Algorithm<br/>(LogisticRegression, Ridge)"]
        RewardEstimator["Reward Estimator<br/>(for DoublyRobustEstimator)"]
        
        OffsetTreeClass["OffsetTree<br/>contextualbandits.offpolicy"]
        DoublyRobustClass["DoublyRobustEstimator<br/>contextualbandits.offpolicy"]
        
        BaseAlgorithm --> OffsetTreeClass
        BaseAlgorithm --> DoublyRobustClass
        RewardEstimator --> DoublyRobustClass
    end
    
    InputData["Training Data<br/>(X, a, r, p)"] --> OffsetTreeClass
    InputData --> DoublyRobustClass
    
    OffsetTreeClass --> TrainedPolicy["Trained Policy"]
    DoublyRobustClass --> TrainedPolicy
```

Sources: [example/offpolicy_learning.ipynb:50-68]()

## Practical Implementation Steps

### Step 1: Simulate Exploration Policy

Create a stationary exploration policy using a subset of fully-labeled data, then use it to generate biased training data:

```mermaid
graph TD
    FullyLabeledData["Fully-labeled Data<br/>(features, y)"] --> SeedData["Seed Data<br/>st_seed:end_seed"]
    SeedData --> ExplorationFit["explorer.fit(Xseed, y_seed)"]
    
    ExplorationFit --> ExplorationPolicy["Trained Explorer<br/>LogisticRegression"]
    
    ExplorationSample["Exploration Sample<br/>st_exploration:end_exploration"] --> ActionPrediction["explorer.predict(Xexplore_sample)"]
    ExplorationSample --> ProbabilityPrediction["explorer.predict_proba(Xexplore_sample)"]
    
    ActionPrediction --> actions_explore_sample["actions_explore_sample"]
    ProbabilityPrediction --> prob_actions_explore["prob_actions_explore"]
    
    FullyLabeledData --> RewardExtraction["Extract rewards for chosen actions"]
    ActionPrediction --> RewardExtraction
    RewardExtraction --> rewards_explore_sample["rewards_explore_sample"]
```

Sources: [example/offpolicy_learning.ipynb:136-171]()

### Step 2: Train Baseline Classifiers

Compare off-policy methods against naive approaches using `SeparateClassifiers`:

| Approach | Configuration | Key Parameters |
|----------|--------------|----------------|
| Naive | `SeparateClassifiers` | `beta_prior=None, smoothing=None` |
| Beta Prior | `SeparateClassifiers` | `beta_prior="auto"` |
| Smoothing | `SeparateClassifiers` | `smoothing=(1,2)` |

### Step 3: Apply Off-policy Algorithms

Train policies using the specialized off-policy algorithms:

```mermaid
graph LR
    TrainingData["Training Data<br/>(Xexplore_sample, actions_explore_sample,<br/>rewards_explore_sample, prob_actions_explore)"] --> OffsetTreeFit["OffsetTree.fit()"]
    TrainingData --> DoublyRobustFit["DoublyRobustEstimator.fit()"]
    
    OffsetTreeFit --> OffsetTreePolicy["Trained OffsetTree Policy"]
    DoublyRobustFit --> DoublyRobustPolicy["Trained DoublyRobust Policy"]
    
    TestData["Test Data<br/>(Xtest)"] --> OffsetTreePredict["policy.predict(Xtest)"]
    TestData --> DoublyRobustPredict["policy.predict(Xtest)"]
    
    OffsetTreePolicy --> OffsetTreePredict
    DoublyRobustPolicy --> DoublyRobustPredict
```

Sources: [example/offpolicy_learning.ipynb:283-288](), [example/offpolicy_learning.ipynb:318-323]()

## Performance Comparison and Evaluation

### Evaluation Methodology

Policies are evaluated on a held-out test set with full labels available. The evaluation metric is mean reward across test instances:

| Method | Performance | Configuration |
|--------|------------|---------------|
| Separate Classifiers | 0.0196 | No regularization |
| Separate Classifiers + Prior | 0.0898 | `beta_prior="auto"` |
| Separate Classifiers + Smoothing | 0.1800 | `smoothing=(1,2)` |
| OffsetTree | 0.3173 | Default parameters |
| DoublyRobust | 0.0601 | `method='rovr'` |
| DoublyRobust + Prior | 0.0789 | `beta_prior="auto"` |

### Key Findings

1. **OffsetTree** achieves the highest performance (0.3173) among tested methods
2. **Smoothing regularization** significantly improves baseline classifiers
3. **DoublyRobustEstimator** underperforms on discrete rewards, as expected for continuous reward scenarios
4. **Beta priors** help when sample sizes are small across actions

```mermaid
graph TD
    TestSet["Test Set<br/>(Xtest, y_test)"] --> EvaluationMetric["Mean Reward Calculation<br/>np.mean(y[actions_predicted])"]
    
    SeparateClassifiersResult["SeparateClassifiers<br/>0.0196"] --> EvaluationMetric
    BetaPriorResult["+ Beta Prior<br/>0.0898"] --> EvaluationMetric  
    SmoothingResult["+ Smoothing<br/>0.1800"] --> EvaluationMetric
    OffsetTreeResult["OffsetTree<br/>0.3173"] --> EvaluationMetric
    DoublyRobustResult["DoublyRobust<br/>0.0601"] --> EvaluationMetric
```

Sources: [example/offpolicy_learning.ipynb:188-190](), [example/offpolicy_learning.ipynb:288-289](), [example/offpolicy_learning.ipynb:323-324]()

## Advanced Considerations

### Data Collection Quality

Off-policy methods require high-quality probability estimates from the exploration policy. Poor probability estimates can significantly degrade performance. Consider:

- Using `output_score` parameter in online algorithms for better probability estimates
- Ensuring exploration policy stability during data collection period
- Validating probability estimates against held-out validation data

### Algorithm Selection Guidelines

- **OffsetTree**: Effective for discrete rewards, handles missing action data well
- **DoublyRobustEstimator**: Best for continuous rewards, requires accurate reward estimation
- **SeparateClassifiers with regularization**: Simple baseline that often performs competitively

### Computational Considerations

`DoublyRobustEstimator` is computationally intensive, requiring both base algorithm training and reward estimation. For large-scale applications, consider the computational trade-offs between algorithm sophistication and practical deployment constraints.

Sources: [example/offpolicy_learning.ipynb:50-68](), [example/offpolicy_learning.ipynb:295-299](), [example/offpolicy_learning.ipynb:375-377]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the build system architecture, compilation pipeline, and development setup for the contextualbandits package. It focuses on the custom build configuration that enables cross-platform compilation of high-performance Cython extensions with automatic compiler optimization detection.

For detailed build configuration mechanics, see [Build Configuration](#6.1). For package structure and distribution setup, see [Package Structure and Distribution](#6.2). For dependency management and environment requirements, see [Dependencies and Requirements](#6.3).

## Build System Overview

The contextualbandits package uses a sophisticated custom build system built on top of setuptools and Cython. The build process is designed to automatically detect and apply optimal compiler flags across different platforms while managing multiple compiled extensions for numerical performance.

The build system consists of three main components:
- **Build Configuration**: Custom `build_ext_subclass` with automatic optimization detection
- **Extension Modules**: Three Cython extensions providing numerical operations
- **Dependency Management**: Modern pyproject.toml configuration with legacy setup.py support

## Compilation Pipeline

### Build Process Flow

```mermaid
flowchart TD
    pyproject["pyproject.toml<br/>Build Dependencies"]
    setup_py["setup.py<br/>Custom Build Logic"]
    
    subgraph "Source Files"
        pyx_files["*.pyx Files<br/>linreg_double.pyx<br/>linreg_float.pyx<br/>_cy_utils.pyx"]
        py_files["*.py Files<br/>Python Modules"]
    end
    
    subgraph "build_ext_subclass"
        compiler_detect["Compiler Detection<br/>MSVC vs GCC/Clang"]
        optimization["Optimization Detection<br/>check_cflags_contain_arch()<br/>add_march_native()"]
        openmp["OpenMP Detection<br/>add_openmp_linkage()"]
    end
    
    subgraph "Platform-Specific Compilation"
        msvc["MSVC Compilation<br/>/O2 /openmp"]
        unix["Unix Compilation<br/>-O3 -march=native -fopenmp"]
    end
    
    subgraph "Extension Modules"
        linreg_double["_wrapper_double<br/>Double precision linear regression"]
        linreg_float["_wrapper_float<br/>Float precision linear regression"]
        cy_utils["_cy_utils<br/>C++ numerical utilities"]
    end
    
    pyproject --> setup_py
    setup_py --> pyx_files
    setup_py --> compiler_detect
    
    compiler_detect --> optimization
    optimization --> openmp
    
    openmp -->|"MSVC"| msvc
    openmp -->|"GCC/Clang"| unix
    
    msvc --> linreg_double
    msvc --> linreg_float  
    msvc --> cy_utils
    
    unix --> linreg_double
    unix --> linreg_float
    unix --> cy_utils
```

Sources: [setup.py:1-203](), [pyproject.toml:1-3]()

### Compiler Optimization Detection

The build system implements sophisticated compiler capability detection through the `build_ext_subclass`. This custom class extends setuptools' `build_ext` to automatically determine optimal compilation flags:

```mermaid
flowchart TD
    build_extensions["build_extensions()"]
    
    subgraph "Compiler Type Detection"
        msvc_check["compiler_type == 'msvc'"]
        unix_path["Non-MSVC Compilation"]
    end
    
    subgraph "Architecture Flag Detection"
        env_check["check_cflags_contain_arch()<br/>check_cxxflags_contain_arch()"]
        dont_set["check_for_variable_dont_set_march()"]
        add_march["add_march_native()"]
    end
    
    subgraph "OpenMP Detection"
        test_compile["test_supports_compile_arg()"]
        omp_variants["-fopenmp<br/>-fopenmp=libomp<br/>-Xclang -fopenmp<br/>-qopenmp<br/>-xopenmp"]
        apple_specific["Apple-specific Logic<br/>Homebrew libomp detection"]
    end
    
    build_extensions --> msvc_check
    build_extensions --> unix_path
    
    unix_path --> env_check
    unix_path --> dont_set
    env_check -->|"No arch flags found"| add_march
    dont_set -->|"DONT_SET_MARCH not set"| add_march
    
    unix_path --> test_compile
    test_compile --> omp_variants
    test_compile --> apple_specific
```

Sources: [setup.py:19-37](), [setup.py:39-74](), [setup.py:75-130]()

## Cross-Platform Compilation Handling

The build system handles three distinct compilation scenarios:

### MSVC (Windows) Compilation
For Microsoft Visual C++ compiler, the system applies:
- `/O2` optimization flag
- `/openmp` for OpenMP support
- Standard C++ compilation without additional architecture detection

### Unix-like System Compilation  
For GCC/Clang compilers, the system implements:
- Architecture optimization detection via `add_march_native()`
- Complex OpenMP linkage detection via `add_openmp_linkage()`
- `-O3` optimization with conditional `-march=native`

### Apple-Specific Handling
The build system includes specialized logic for macOS:
- Homebrew libomp detection using `brew --prefix libomp`
- Clang-specific OpenMP flags (`-Xclang -fopenmp`)
- Multiple fallback paths for different OpenMP installations

Sources: [setup.py:21-37](), [setup.py:66-74](), [setup.py:81-113]()

## Extension Module Configuration

The package builds three Cython extensions, each serving specific numerical computation needs:

| Extension | Source File | Language | Purpose |
|-----------|-------------|----------|---------|
| `contextualbandits.linreg._wrapper_double` | `linreg_double.pyx` | Cython | Double-precision linear regression |
| `contextualbandits.linreg._wrapper_float` | `linreg_float.pyx` | Cython | Single-precision linear regression |
| `contextualbandits._cy_utils` | `_cy_utils.pyx` | C++ | High-performance numerical utilities |

### Extension Build Configuration

```mermaid
flowchart LR
    subgraph "Extension Definitions"
        ext_double["_wrapper_double<br/>linreg_double.pyx"]
        ext_float["_wrapper_float<br/>linreg_float.pyx"] 
        ext_utils["_cy_utils<br/>_cy_utils.pyx<br/>language='c++'"]
    end
    
    subgraph "Build Configuration"
        numpy_include["include_dirs=[np.get_include()]"]
        cpp_std["extra_compile_args+=['-std=c++11']"]
        optimization["extra_compile_args+=['-O3']"]
    end
    
    subgraph "Platform-Specific Flags"
        march_native["-march=native"]
        openmp_flags["-fopenmp"]
        msvc_flags["/O2 /openmp"]
    end
    
    ext_double --> numpy_include
    ext_float --> numpy_include
    ext_utils --> numpy_include
    ext_utils --> cpp_std
    
    numpy_include --> optimization
    optimization --> march_native
    optimization --> openmp_flags
    optimization --> msvc_flags
```

Sources: [setup.py:192-202](), [setup.py:29-36]()

## Development Environment Setup

### Build Dependencies
The package specifies build-time dependencies in `pyproject.toml`:
- `cython>=3.1.0` for Cython compilation
- `setuptools` and `wheel` for packaging
- `numpy>=2.0.0` for C API headers
- `scipy` for additional numerical libraries

### Runtime Dependencies
Core runtime dependencies specified in `setup.py`:
- `numpy>=1.17`
- `scipy` 
- `pandas>=0.25.0`
- `scikit-learn>=0.22`
- `joblib>=0.13`
- `cython`

### Compiler Testing Infrastructure
The build system includes a comprehensive compiler testing framework via `test_supports_compile_arg()`:

```mermaid
flowchart TD
    test_start["test_supports_compile_arg(comm, with_omp, with_c_comp)"]
    
    subgraph "Test File Creation"
        temp_file["Create temporary .cpp file<br/>contextualbandits_compiler_testing.cpp"]
        basic_code["Basic: int main() {return 0;}"]
        omp_code["OpenMP: #include <omp.h>"]
    end
    
    subgraph "Compilation Test"
        cpp_test["Test C++ compiler"]
        c_test["Test C compiler (if with_c_comp)"]
        subprocess_run["subprocess.run() compilation"]
    end
    
    subgraph "Result Evaluation"
        returncode["Check returncode == EXIT_SUCCESS"]
        cleanup["Remove temporary file"]
        return_result["Return boolean success"]
    end
    
    test_start --> temp_file
    temp_file --> basic_code
    temp_file -->|"with_omp=True"| omp_code
    
    basic_code --> cpp_test
    omp_code --> cpp_test
    cpp_test --> c_test
    c_test --> subprocess_run
    
    subprocess_run --> returncode
    returncode --> cleanup
    cleanup --> return_result
```

Sources: [setup.py:131-171]()

This build system enables the contextualbandits package to achieve high performance across different platforms while maintaining compatibility with various compiler toolchains and optimization levels.

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the build configuration system for the contextualbandits package, which handles cross-platform compilation, performance optimizations, and extension building. The build system is responsible for compiling Cython extensions, linking C++ helpers, and configuring compiler optimizations across different platforms.

For information about the actual package structure and file distribution, see [Package Structure and Distribution](#6.2). For details about runtime dependencies and requirements, see [Dependencies and Requirements](#6.3).

## Build System Components

The contextualbandits package uses a hybrid build configuration consisting of both modern and traditional Python packaging approaches:

### Build System Architecture

```mermaid
graph TD
    subgraph "Build Configuration Files"
        PyProject["pyproject.toml<br/>Build Dependencies"]
        SetupPy["setup.py<br/>Custom Build Logic"]
    end
    
    subgraph "Custom Build System"
        BuildExt["build_ext_subclass"]
        CompilerDetection["Compiler Detection<br/>check_cflags_contain_arch()<br/>check_cxxflags_contain_arch()"]
        OptimizationSetup["Optimization Setup<br/>add_march_native()<br/>add_openmp_linkage()"]
        CompilerTest["test_supports_compile_arg()"]
    end
    
    subgraph "Source Files"
        CythonSrc["Cython Sources<br/>linreg_double.pyx<br/>linreg_float.pyx<br/>_cy_utils.pyx"]
        CppHelpers["C++ Helpers<br/>cy_cpp_helpers.cpp"]
    end
    
    subgraph "Extension Definitions"
        WrapperDouble["_wrapper_double"]
        WrapperFloat["_wrapper_float"] 
        CyUtils["_cy_utils"]
    end
    
    subgraph "Compiled Output"
        SharedLibs["Shared Libraries<br/>.so/.dll/.dylib"]
        Package["Installed Package"]
    end
    
    PyProject --> SetupPy
    SetupPy --> BuildExt
    BuildExt --> CompilerDetection
    BuildExt --> OptimizationSetup
    BuildExt --> CompilerTest
    
    CompilerDetection --> OptimizationSetup
    CompilerTest --> OptimizationSetup
    
    SetupPy --> WrapperDouble
    SetupPy --> WrapperFloat
    SetupPy --> CyUtils
    
    CythonSrc --> WrapperDouble
    CythonSrc --> WrapperFloat
    CythonSrc --> CyUtils
    
    WrapperDouble --> SharedLibs
    WrapperFloat --> SharedLibs
    CyUtils --> SharedLibs
    
    SharedLibs --> Package
```

Sources: [setup.py:1-203](), [pyproject.toml:1-3]()

The build system consists of two main configuration files:

| File | Purpose | Key Features |
|------|---------|--------------|
| `pyproject.toml` | Build dependencies | Specifies Cython ≥3.1.0, NumPy ≥2.0.0, SciPy requirements |
| `setup.py` | Custom build logic | Compiler optimization, cross-platform support, extension definitions |

## Custom Build Class and Optimizations

The core of the build system is the `build_ext_subclass` which extends setuptools' `build_ext` to add custom compilation optimizations:

### Compiler Optimization Strategy

```mermaid
flowchart TD
    StartBuild["build_extensions()"]
    CompilerCheck{"Compiler Type?"}
    
    subgraph "MSVC Path"
        MSVCOpts["Add MSVC flags<br/>/O2 /openmp"]
    end
    
    subgraph "GCC/Clang Path"
        EnvCheck["Check Environment<br/>DONT_SET_MARCH<br/>CFLAGS/CXXFLAGS"]
        MarchNative["add_march_native()<br/>-march=native/-mcpu=native"]
        OpenMPSetup["add_openmp_linkage()<br/>Platform-specific OpenMP"]
        BaseOpts["Add base optimization<br/>-O3 -std=c++11"]
    end
    
    ExtensionLoop["Apply to all extensions"]
    CompileComplete["Compilation Complete"]
    
    StartBuild --> CompilerCheck
    CompilerCheck -->|"msvc"| MSVCOpts
    CompilerCheck -->|"gcc/clang"| EnvCheck
    
    EnvCheck --> MarchNative
    MarchNative --> OpenMPSetup
    OpenMPSetup --> BaseOpts
    BaseOpts --> ExtensionLoop
    MSVCOpts --> ExtensionLoop
    
    ExtensionLoop --> CompileComplete
```

Sources: [setup.py:19-37](), [setup.py:66-74](), [setup.py:75-130]()

### Platform-Specific Optimizations

The build system implements different optimization strategies based on the target platform:

**Windows (MSVC)**:
- Uses `/O2` optimization flag
- Enables OpenMP with `/openmp`

**Unix-like (GCC/Clang)**:
- Applies `-O3` optimization
- Conditionally adds `-march=native` or `-mcpu=native` based on compiler support
- Configures platform-specific OpenMP linking
- Uses `-std=c++11` for C++ extensions

**macOS-Specific OpenMP Handling**:
The build system includes sophisticated logic for OpenMP on macOS, checking for:
- Standard `-fopenmp` support
- Xcode/Homebrew OpenMP installations via `brew --prefix libomp`
- Fallback linking strategies with `-Xclang -fopenmp -lomp`

Sources: [setup.py:21-36](), [setup.py:75-130]()

## Extension Definitions

The package defines three compiled extensions that provide high-performance implementations:

### Extension Build Configuration

```mermaid
graph LR
    subgraph "Linear Regression Extensions"
        Double["_wrapper_double<br/>linreg_double.pyx"]
        Float["_wrapper_float<br/>linreg_float.pyx"]
    end
    
    subgraph "Utility Extensions"
        CyUtils["_cy_utils<br/>_cy_utils.pyx<br/>C++ language"]
    end
    
    subgraph "Common Configuration"
        NumpyInclude["numpy.get_include()"]
        CompilerOpts["Compiler Optimizations<br/>-O3, -march=native<br/>OpenMP support"]
    end
    
    Double --> NumpyInclude
    Float --> NumpyInclude
    CyUtils --> NumpyInclude
    
    Double --> CompilerOpts
    Float --> CompilerOpts
    CyUtils --> CompilerOpts
```

Sources: [setup.py:192-202]()

| Extension | Source File | Language | Purpose |
|-----------|-------------|----------|---------|
| `contextualbandits.linreg._wrapper_double` | `linreg_double.pyx` | Cython | Double-precision linear regression |
| `contextualbandits.linreg._wrapper_float` | `linreg_float.pyx` | Cython | Single-precision linear regression |
| `contextualbandits._cy_utils` | `_cy_utils.pyx` | C++ | Numerical utilities and helpers |

All extensions include NumPy headers via `np.get_include()` and inherit the compiler optimizations applied by `build_ext_subclass`.

## Cross-Platform Compilation

The build system includes robust cross-platform support through environment variable detection and compiler testing:

### Environment Variable Handling

The system respects several environment variables to customize compilation:

| Variable | Purpose | Effect |
|----------|---------|---------|
| `DONT_SET_MARCH` | Disable architecture optimization | Prevents `-march=native` addition |
| `CFLAGS` | C compiler flags | Checked for existing architecture flags |
| `CXXFLAGS` | C++ compiler flags | Checked for existing architecture flags |

**Architecture Flag Detection**: The system checks for existing architecture-specific flags including `-march`, `-mcpu`, `-mtune`, and various SIMD instruction flags (`-msse*`, `-mavx*`) to avoid conflicts.

Sources: [setup.py:39-65]()

### Compiler Support Testing

The `test_supports_compile_arg()` method provides runtime compiler capability testing:

```mermaid
flowchart TD
    TestStart["test_supports_compile_arg()"]
    CreateTemp["Create temporary test file<br/>contextualbandits_compiler_testing.cpp"]
    
    TestType{"Test Type?"}
    BasicTest["Basic compilation test<br/>int main() {return 0;}"]
    OpenMPTest["OpenMP test<br/>#include <omp.h>"]
    
    CompileTest["Compile with test flags"]
    CheckSuccess{"Compilation<br/>Successful?"}
    
    CCompilerTest{"Test C compiler<br/>too?"}
    TestCCompiler["Test with C compiler"]
    
    Cleanup["Remove temporary file"]
    ReturnResult["Return success/failure"]
    
    TestStart --> CreateTemp
    CreateTemp --> TestType
    TestType -->|"Basic"| BasicTest
    TestType -->|"OpenMP"| OpenMPTest
    
    BasicTest --> CompileTest
    OpenMPTest --> CompileTest
    CompileTest --> CheckSuccess
    
    CheckSuccess -->|"Yes"| CCompilerTest
    CheckSuccess -->|"No"| Cleanup
    
    CCompilerTest -->|"Yes"| TestCCompiler
    CCompilerTest -->|"No"| Cleanup
    TestCCompiler --> Cleanup
    
    Cleanup --> ReturnResult
```

Sources: [setup.py:131-171]()

This testing mechanism ensures that only supported compiler flags are used, making the build process robust across different compiler versions and configurations.

## Dependencies Management

The build configuration specifies both build-time and runtime dependencies:

**Build-time dependencies** (from `pyproject.toml`):
- `cython>=3.1.0` - Cython compiler for extension generation
- `setuptools` - Build system foundation
- `wheel` - Wheel building support
- `numpy>=2.0.0` - NumPy headers for compilation
- `scipy` - SciPy integration during build

**Runtime dependencies** (from `setup.py`):
- `numpy>=1.17` - Core numerical operations
- `scipy` - Scientific computing functions
- `pandas>=0.25.0` - Data manipulation
- `scikit-learn>=0.22` - Machine learning base classes
- `joblib>=0.13` - Parallel processing
- `cython` - Runtime Cython support

Sources: [setup.py:176-183](), [pyproject.toml:2-2]()

The build system ensures compatibility across different NumPy versions by using `np.get_include()` to locate the correct header files, and the modern `pyproject.toml` format ensures reliable build environment setup before `setup.py` execution.

---

# Page: Package Structure and Distribution

# Package Structure and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [setup.cfg](setup.cfg)

</details>



This page documents the organization of the contextualbandits package files and how they are configured for distribution. It covers the package directory structure, file inclusion/exclusion rules, and the relationship between source files and distribution artifacts.

For information about the build system and compilation process, see [Build Configuration](#6.1). For details about dependencies and environment setup, see [Dependencies and Requirements](#6.3).

## Package Directory Structure

The contextualbandits package is organized into a hierarchical module structure that separates core algorithms, utilities, and performance-optimized components.

### Package Module Layout

```mermaid
graph TD
    Root["contextualbandits/"]
    
    subgraph "Core Algorithm Modules"
        Online["📈 online.py<br/>Online bandit policies"]
        OffPolicy["🔄 offpolicy.py<br/>Off-policy learning"]
        Evaluation["📊 evaluation.py<br/>Policy evaluation"]
        Utils["🔧 utils.py<br/>Multi-arm management"]
    end
    
    subgraph "Linear Regression System"
        LinRegPy["📐 linreg/__init__.py<br/>Public API"]
        LinRegBase["📐 linreg/_base_linear_reg.py<br/>Base classes"]
        LinRegFloat["📐 linreg/linreg_float.pyx<br/>Float precision"]
        LinRegDouble["📐 linreg/linreg_double.pyx<br/>Double precision"]
        LinRegInclude["📐 linreg/linreg.pxi<br/>Common definitions"]
    end
    
    subgraph "Performance Extensions"
        CyUtils["⚡ _cy_utils.pyx<br/>Numerical utilities"]
        CppHelpers["🚀 cy_cpp_helpers.cpp<br/>C++ helpers"]
        CyUtilsInclude["⚡ _cy_utils.pxi<br/>Cython includes"]
    end
    
    subgraph "Package Metadata"
        Init["📦 __init__.py<br/>Package interface"]
        Version["📋 _version.py<br/>Version info"]
    end
    
    Root --> Online
    Root --> OffPolicy  
    Root --> Evaluation
    Root --> Utils
    Root --> LinRegPy
    Root --> CyUtils
    Root --> CppHelpers
    Root --> Init
    Root --> Version
    
    LinRegPy --> LinRegBase
    LinRegPy --> LinRegFloat
    LinRegPy --> LinRegDouble
    LinRegPy --> LinRegInclude
    
    CyUtils --> CyUtilsInclude
```

Sources: Architecture diagrams, inferred from module relationships described in overview

## Distribution File Control

The package uses `MANIFEST.in` to control which files are included in the source distribution, with specific rules for Cython source files and compiled artifacts.

### File Inclusion Rules

The distribution follows a whitelist approach for source files and a blacklist approach for compiled artifacts:

| Rule Type | Pattern | Purpose |
|-----------|---------|---------|
| Include | `*.pyx` | Cython source files for compilation |
| Include | `*.pxi` | Cython include files for shared definitions |
| Include | `pyproject.toml` | Build system metadata |
| Include | `cy_cpp_helpers.cpp` | C++ helper functions |
| Exclude | `*.c`, `*.h` | Generated C files from Cython |
| Exclude | `*.so`, `*.dll`, `*.dylib` | Compiled shared libraries |
| Exclude | `*.o`, `*.out`, `*.exe` | Object files and executables |

### Distribution Exclusion Flow

```mermaid
flowchart TD
    Source["Source Files"]
    
    subgraph "Inclusion Filter"
        PyxFiles["*.pyx files<br/>(Cython source)"]
        PxiFiles["*.pxi files<br/>(Cython includes)"]
        CppFiles["cy_cpp_helpers.cpp<br/>(C++ helpers)"]
        ConfigFiles["pyproject.toml<br/>(Build config)"]
    end
    
    subgraph "Exclusion Filter"
        CompiledC["*.c, *.h files<br/>(Generated C code)"]
        SharedLibs["*.so, *.dll, *.dylib<br/>(Compiled libraries)"]
        ObjectFiles["*.o, *.out, *.exe<br/>(Object files)"]
        GeneratedCpp["_cy_utils.cpp<br/>(Generated C++)"]
        DevFiles["*.md, .git*, example/*<br/>(Development files)"]
    end
    
    subgraph "Distribution Package"
        SourceDist["Source Distribution<br/>(*.tar.gz)"]
    end
    
    Source --> PyxFiles
    Source --> PxiFiles  
    Source --> CppFiles
    Source --> ConfigFiles
    
    Source --> CompiledC
    Source --> SharedLibs
    Source --> ObjectFiles
    Source --> GeneratedCpp
    Source --> DevFiles
    
    PyxFiles --> SourceDist
    PxiFiles --> SourceDist
    CppFiles --> SourceDist
    ConfigFiles --> SourceDist
    
    CompiledC -.->|Excluded| SourceDist
    SharedLibs -.->|Excluded| SourceDist
    ObjectFiles -.->|Excluded| SourceDist
    GeneratedCpp -.->|Excluded| SourceDist
    DevFiles -.->|Excluded| SourceDist
```

Sources: [MANIFEST.in:1-24]()

## Source Control Configuration

The `.gitignore` file manages version control exclusions, focusing on build artifacts and Python bytecode files.

### Git Exclusion Categories

The source control configuration excludes several categories of files:

**Compiled Artifacts**
- Python bytecode: `__pycache__/`, `*.py[cod]` [.gitignore:1-3]()
- Native extensions: `*.so`, `*.o`, `*.dylib`, `*.dll`, `*.exe` [.gitignore:5-11]()
- Generated C files: `*.c` in package directories [.gitignore:24,27]()

**Build and Distribution**
- Build directories: `build/*`, `dist/` [.gitignore:14,22]()  
- Distribution archives: `*.zip`, `*.tar.gz` [.gitignore:15-16]()
- Package metadata: `MANIFEST`, `*.egg-info/*` [.gitignore:18,20]()

**Development Files**
- IDE files: `.directory` [.gitignore:4]()
- Documentation builds: `docs/_build/*` [.gitignore:31]()
- Jupyter checkpoints: `.ipynb_checkpoints/*` [.gitignore:30]()

Sources: [.gitignore:1-33]()

## Source-to-Distribution Mapping

The relationship between source files and distribution artifacts follows a clear pattern based on file types and compilation requirements.

### File Type Processing Pipeline

```mermaid
flowchart LR
    subgraph "Source Files"
        PythonSrc["Python Source<br/>*.py files"]
        CythonSrc["Cython Source<br/>*.pyx, *.pxi files"] 
        CppSrc["C++ Source<br/>cy_cpp_helpers.cpp"]
        ConfigSrc["Configuration<br/>pyproject.toml<br/>setup.py"]
    end
    
    subgraph "Processing"
        DirectCopy["Direct Copy"]
        CythonComp["Cython Compilation<br/>*.pyx → *.c"]
        CppComp["C++ Compilation<br/>*.cpp → *.o"]
        LibLink["Library Linking<br/>*.o → *.so"]
    end
    
    subgraph "Distribution Artifacts"
        PyDist["Python Modules<br/>In source dist"]
        CythonDist["Cython Source<br/>In source dist"]
        CppDist["C++ Helpers<br/>In source dist"]
        ConfigDist["Build Config<br/>In source dist"]
        CompiledLibs["Compiled Extensions<br/>In wheel dist"]
    end
    
    PythonSrc --> DirectCopy
    CythonSrc --> DirectCopy
    CppSrc --> DirectCopy
    ConfigSrc --> DirectCopy
    
    DirectCopy --> PyDist
    DirectCopy --> CythonDist
    DirectCopy --> CppDist
    DirectCopy --> ConfigDist
    
    CythonSrc -.-> CythonComp
    CppSrc -.-> CppComp
    CythonComp -.-> LibLink
    CppComp -.-> LibLink
    LibLink -.-> CompiledLibs
```

Sources: [MANIFEST.in:1-15](), [.gitignore:22-29]()

## Distribution Variants

The package supports two primary distribution formats, each containing different file sets:

### Source Distribution
Contains source files needed for compilation on target systems:
- Python modules (`*.py`)
- Cython source files (`*.pyx`, `*.pxi`) 
- C++ helper code (`cy_cpp_helpers.cpp`)
- Build configuration (`pyproject.toml`)

### Binary Distribution (Wheels)
Contains pre-compiled extensions for specific platforms:
- Python modules (`*.py`)
- Compiled shared libraries (`*.so`, `*.dll`, `*.dylib`)
- Package metadata
- No source files requiring compilation

The `MANIFEST.in` configuration ensures source distributions include compilation-ready source files while excluding any pre-built artifacts that could interfere with the build process.

Sources: [MANIFEST.in:1-24](), inferred from build system architecture

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST](MANIFEST)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements.txt](requirements.txt)

</details>



This document outlines the dependency structure and requirements for the contextualbandits package, covering runtime dependencies, development dependencies, documentation requirements, and version compatibility considerations. For information about the build configuration and compilation setup, see [Build Configuration](#6.1). For details about package distribution and structure, see [Package Structure and Distribution](#6.2).

## Runtime Dependencies

The contextualbandits package has several categories of runtime dependencies that support its core functionality as a high-performance contextual bandit library.

### Core Mathematical Dependencies

The package requires fundamental scientific computing libraries for numerical operations:

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `numpy` | ≥1.17 | Array operations, linear algebra foundation |
| `scipy` | Latest | Statistical functions, optimization routines |
| `cython` | Latest | Performance-critical compiled extensions |

These dependencies provide the mathematical foundation for all contextual bandit algorithms implemented in the package.

Sources: [requirements.txt:1-3]()

### Machine Learning Framework Dependencies

The package integrates with the broader Python machine learning ecosystem:

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `scikit-learn` | ≥0.22 | Base estimator classes, preprocessing utilities |
| `pandas` | ≥0.25.0 | Data manipulation, input/output operations |
| `joblib` | ≥0.13 | Parallel processing, model persistence |

These dependencies enable integration with existing ML workflows and provide standardized interfaces for data handling.

Sources: [requirements.txt:4-6]()

## Dependency Architecture

The following diagram shows how runtime dependencies map to specific code components:

**Runtime Dependency Architecture**
```mermaid
graph TD
    subgraph "Core Mathematical Stack"
        numpy["numpy>=1.17"]
        scipy["scipy"]
        cython["cython"]
    end
    
    subgraph "ML Framework Stack"
        sklearn["scikit-learn>=0.22"]
        pandas["pandas>=0.25.0"]
        joblib["joblib>=0.13"]
    end
    
    subgraph "Package Components"
        online["contextualbandits.online"]
        utils["contextualbandits.utils"]
        linreg["contextualbandits.linreg"]
        offpolicy["contextualbandits.offpolicy"]
        evaluation["contextualbandits.evaluation"]
    end
    
    subgraph "Compiled Extensions"
        cy_utils["_cy_utils.pyx"]
        linreg_impl["linreg_*.pyx"]
        cpp_helpers["cy_cpp_helpers.cpp"]
    end
    
    numpy --> online
    numpy --> utils
    numpy --> linreg
    numpy --> cy_utils
    numpy --> linreg_impl
    
    scipy --> online
    scipy --> linreg
    scipy --> cy_utils
    
    cython --> cy_utils
    cython --> linreg_impl
    cython --> cpp_helpers
    
    sklearn --> online
    sklearn --> offpolicy
    sklearn --> utils
    
    pandas --> online
    pandas --> evaluation
    pandas --> offpolicy
    
    joblib --> utils
    joblib --> online
```

Sources: [requirements.txt:1-6](), architecture analysis from module structure

## Development Dependencies

Development dependencies extend the runtime requirements with tools for documentation generation and development workflows.

### Documentation Dependencies

Documentation generation requires additional packages beyond the runtime dependencies:

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `Sphinx` | ≥4.2.0 | Documentation generation engine |
| `sphinx-rtd-theme` | ≥1.0.0 | Read the Docs theme for documentation |

The documentation system builds upon the runtime dependencies to generate API documentation and examples.

Sources: [docs/requirements.txt:7-8]()

### Build and Distribution Dependencies

The following diagram shows the relationship between different dependency categories:

**Dependency Categories and Usage**
```mermaid
graph LR
    subgraph "Runtime Environment"
        runtime_deps["Runtime Dependencies<br/>requirements.txt"]
    end
    
    subgraph "Documentation Build"
        docs_deps["Documentation Dependencies<br/>docs/requirements.txt"]
    end
    
    subgraph "Package Distribution"
        manifest_files["Package Files<br/>MANIFEST"]
    end
    
    subgraph "Use Cases"
        end_user["End User Installation"]
        docs_build["Documentation Build"]
        package_dist["Package Distribution"]
    end
    
    runtime_deps --> end_user
    runtime_deps --> docs_deps
    docs_deps --> docs_build
    runtime_deps --> package_dist
    manifest_files --> package_dist
```

Sources: [requirements.txt:1-6](), [docs/requirements.txt:1-8](), [MANIFEST:1-10]()

## Version Compatibility Matrix

The package maintains specific version requirements to ensure compatibility and functionality:

### Minimum Version Requirements

| Dependency | Minimum Version | Rationale |
|------------|----------------|-----------|
| numpy | 1.17 | Required for modern array API compatibility |
| pandas | 0.25.0 | Minimum version for stable DataFrame operations |
| scikit-learn | 0.22 | Required for consistent base estimator interfaces |
| joblib | 0.13 | Minimum version for parallel processing features |
| Sphinx | 4.2.0 | Required for modern documentation features |
| sphinx-rtd-theme | 1.0.0 | Stable theming API |

### Dependency Relationships

The dependency structure follows a hierarchical pattern where higher-level ML components depend on lower-level mathematical libraries:

**Dependency Hierarchy**
```mermaid
graph TD
    subgraph "Foundation Layer"
        numpy_base["numpy array operations"]
        scipy_base["scipy mathematical functions"]
    end
    
    subgraph "Compilation Layer"
        cython_ext["cython compiled extensions"]
    end
    
    subgraph "ML Framework Layer"
        sklearn_base["scikit-learn base classes"]
        pandas_io["pandas data handling"]
        joblib_parallel["joblib parallelization"]
    end
    
    subgraph "Application Layer"
        bandit_algorithms["contextual bandit algorithms"]
        evaluation_methods["evaluation methods"]
        utility_functions["utility functions"]
    end
    
    numpy_base --> cython_ext
    scipy_base --> cython_ext
    cython_ext --> bandit_algorithms
    
    numpy_base --> sklearn_base
    sklearn_base --> bandit_algorithms
    
    pandas_io --> evaluation_methods
    pandas_io --> bandit_algorithms
    
    joblib_parallel --> utility_functions
    joblib_parallel --> bandit_algorithms
    
    bandit_algorithms --> evaluation_methods
```

Sources: [requirements.txt:1-6](), [docs/requirements.txt:1-8]()

## Environment Setup Considerations

### Installation Scenarios

Different installation scenarios have different dependency requirements:

1. **Basic Installation**: Requires only runtime dependencies from [requirements.txt:1-6]()
2. **Documentation Building**: Requires both runtime and documentation dependencies from [docs/requirements.txt:1-8]()
3. **Development Setup**: May require additional tools not specified in requirements files

### Platform Considerations

The dependency structure supports cross-platform compatibility:

- **Cython Compilation**: Requires C compiler toolchain during installation
- **BLAS/LAPACK**: NumPy and SciPy dependencies require optimized linear algebra libraries
- **Parallel Processing**: Joblib dependency enables multi-core processing across platforms

### Optional Dependencies

While not explicitly listed in requirements files, the package architecture supports optional enhancements:

- **Advanced BLAS Libraries**: Intel MKL, OpenBLAS for enhanced performance
- **GPU Acceleration**: Potential CUDA support through NumPy ecosystem
- **Memory Management**: Memory profiling tools for large-scale deployments

Sources: [requirements.txt:1-6](), [docs/requirements.txt:1-8](), [MANIFEST:1-10]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/__init__.py](contextualbandits/__init__.py)
- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/conf.py](docs/conf.py)

</details>



This document describes the documentation infrastructure used for the contextualbandits package, including the Sphinx configuration, Read the Docs integration, and automated documentation generation process. The system automatically generates API documentation from docstrings and builds both HTML and downloadable formats.

For information about the examples and tutorials that form part of the user-facing documentation, see [Examples and Tutorials](#5).

## Documentation Architecture

The documentation system is built on Sphinx with automatic API documentation generation and Read the Docs hosting. The system extracts docstrings from Python modules to create comprehensive API reference documentation.

```mermaid
graph TD
    subgraph "Source Files"
        PythonModules["Python Modules\n(*.py files)"]
        Docstrings["Docstrings\n(NumPy/Google style)"]
        RSTFiles["RST Files\n(*.rst)"]
    end
    
    subgraph "Sphinx Configuration"
        ConfPy["conf.py\nSphinx Configuration"]
        Extensions["Sphinx Extensions\nautodoc, napoleon, rtd_theme"]
        Templates["Templates\n_templates/"]
        StaticFiles["Static Files\n_static/"]
    end
    
    subgraph "Build Process"
        SphinxBuild["sphinx-build\nDocumentation Generator"]
        AutoDoc["autodoc\nAPI Extraction"]
        Napoleon["napoleon\nDocstring Parser"]
    end
    
    subgraph "Output Formats"
        HTMLDocs["HTML Documentation\n_build/html/"]
        PDFDocs["PDF Documentation\n(optional)"]
        SearchIndex["Search Index\nsearchindex.js"]
    end
    
    subgraph "Deployment"
        ReadTheDocs["Read the Docs\nHosting Platform"]
        RTDConfig[".readthedocs.yaml\nBuild Configuration"]
        Requirements["requirements.txt\nBuild Dependencies"]
    end
    
    PythonModules --> AutoDoc
    Docstrings --> Napoleon
    RSTFiles --> SphinxBuild
    
    ConfPy --> SphinxBuild
    Extensions --> SphinxBuild
    Templates --> SphinxBuild
    StaticFiles --> SphinxBuild
    
    AutoDoc --> SphinxBuild
    Napoleon --> SphinxBuild
    
    SphinxBuild --> HTMLDocs
    SphinxBuild --> PDFDocs
    SphinxBuild --> SearchIndex
    
    RTDConfig --> ReadTheDocs
    Requirements --> ReadTheDocs
    HTMLDocs --> ReadTheDocs
```

Sources: [docs/conf.py:1-189](), [docs/.readthedocs.yaml:1-37]()

## Sphinx Configuration

The documentation system is configured through `conf.py` which defines the core Sphinx settings, extensions, and output formatting options.

### Core Extensions and Settings

The system uses three primary Sphinx extensions:

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `sphinx.ext.autodoc` | Automatic API documentation from docstrings | Extracts module, class, and function documentation |
| `sphinx.ext.napoleon` | NumPy/Google docstring parsing | `napoleon_google_docstring = False`, `napoleon_use_ivar = True` |
| `sphinx_rtd_theme` | Read the Docs theme | HTML theme for consistent styling |

```mermaid
graph LR
    subgraph "Docstring Processing Pipeline"
        SourceCode["Python Source Code\nwith Docstrings"]
        AutodocExtraction["autodoc Extension\nCode Analysis"]
        NapoleonParsing["napoleon Extension\nDocstring Parsing"]
        SphinxGeneration["Sphinx Generation\nRST Creation"]
        HTMLOutput["HTML Output\nFormatted Documentation"]
    end
    
    SourceCode --> AutodocExtraction
    AutodocExtraction --> NapoleonParsing
    NapoleonParsing --> SphinxGeneration
    SphinxGeneration --> HTMLOutput
```

Sources: [docs/conf.py:34-38]()

### Project Configuration

The documentation is configured with the following project metadata and build settings:

- **Project Name**: "Contextual Bandits" [docs/conf.py:53]()
- **Author**: "David Cortes" [docs/conf.py:55]()
- **Master Document**: `index.rst` [docs/conf.py:50]()
- **Source Format**: reStructuredText (`.rst`) [docs/conf.py:47]()

### HTML Theme Configuration

The system uses the Read the Docs theme with specific navigation settings optimized for deep API documentation:

```python
html_theme_options = {
    'collapse_navigation': False,
    'sticky_navigation': False,
    'navigation_depth': 4,
}
```

Sources: [docs/conf.py:104-108]()

## Read the Docs Integration

The documentation is automatically built and deployed using Read the Docs through the `.readthedocs.yaml` configuration file.

### Build Environment

```mermaid
graph TD
    subgraph "Read the Docs Build Environment"
        BuildOS["Ubuntu 22.04\nBuild Operating System"]
        PythonVersion["Python 3.11\nPython Runtime"]
        SystemPackages["System Packages\ngcc, g++"]
    end
    
    subgraph "Build Dependencies"
        DocRequirements["docs/requirements.txt\nPython Dependencies"]
        PackageInstall["pip install .\nPackage Installation"]
    end
    
    subgraph "Build Process"
        SphinxConfig["docs/conf.py\nSphinx Configuration"]
        AutomaticBuild["Automated Build\nTriggered by Git commits"]
        DocumentationOutput["Generated Documentation\nHTML + Search Index"]
    end
    
    BuildOS --> PythonVersion
    PythonVersion --> SystemPackages
    SystemPackages --> DocRequirements
    DocRequirements --> PackageInstall
    PackageInstall --> SphinxConfig
    SphinxConfig --> AutomaticBuild
    AutomaticBuild --> DocumentationOutput
```

The build configuration specifies:
- **Operating System**: Ubuntu 22.04 [docs/.readthedocs.yaml:9]()
- **Python Version**: 3.11 [docs/.readthedocs.yaml:14]()
- **System Dependencies**: gcc, g++ for compiling extensions [docs/.readthedocs.yaml:10-12]()
- **Configuration File**: `docs/conf.py` [docs/.readthedocs.yaml:22]()

Sources: [docs/.readthedocs.yaml:1-37]()

### Dependency Management

The Read the Docs build process installs dependencies in two phases:

1. **Documentation Dependencies**: Installed from `docs/requirements.txt` [docs/.readthedocs.yaml:34]()
2. **Package Installation**: The contextualbandits package itself is installed via pip [docs/.readthedocs.yaml:35-36]()

This ensures that autodoc can import and analyze all modules from the package during documentation generation.

## Documentation Structure

The documentation system automatically generates API reference from the package structure defined in the main `__init__.py` file.

### Module Organization

The package exposes four main modules that are documented:

```mermaid
graph TD
    subgraph "Package Structure"
        InitFile["contextualbandits/__init__.py\nPackage Entry Point"]
        OnlineModule["contextualbandits.online\nOnline Learning Algorithms"]
        OffpolicyModule["contextualbandits.offpolicy\nOff-policy Methods"]
        EvaluationModule["contextualbandits.evaluation\nPolicy Evaluation"]
        LinregModule["contextualbandits.linreg\nLinear Regression"]
    end
    
    subgraph "Documentation Generation"
        AutodocScanning["autodoc Module Scanning"]
        DocstringExtraction["Docstring Extraction"]
        APIReference["Generated API Reference"]
    end
    
    InitFile --> OnlineModule
    InitFile --> OffpolicyModule  
    InitFile --> EvaluationModule
    InitFile --> LinregModule
    
    OnlineModule --> AutodocScanning
    OffpolicyModule --> AutodocScanning
    EvaluationModule --> AutodocScanning
    LinregModule --> AutodocScanning
    
    AutodocScanning --> DocstringExtraction
    DocstringExtraction --> APIReference
```

Sources: [contextualbandits/__init__.py:1-5]()

### Output Formats

The Sphinx configuration supports multiple output formats:

| Format | Purpose | Configuration |
|--------|---------|---------------|
| HTML | Primary web documentation | Read the Docs theme with navigation |
| HTMLHelp | Windows help files | `htmlhelp_basename = 'ContextualBanditsdoc'` |
| LaTeX/PDF | Printable documentation | LaTeX document class configuration |
| Manual Pages | Unix man pages | Manual page generation for command-line tools |

Sources: [docs/conf.py:134](), [docs/conf.py:160-163](), [docs/conf.py:170-173]()

## Build Process and Automation

The documentation build process is fully automated and triggered by code changes to the repository. The system handles both local development builds and production deployment.

### Local Development

For local documentation building, the system detects the environment and configures the theme appropriately:

```python
on_rtd = os.environ.get('READTHEDOCS', None) == 'True'

if not on_rtd:  # only import and set the theme if we're building docs locally
    import sphinx_rtd_theme
    html_theme = 'sphinx_rtd_theme'
    html_theme_path = [sphinx_rtd_theme.get_html_theme_path()]
```

Sources: [docs/conf.py:91-96]()

### Production Deployment

Read the Docs automatically builds documentation when:
- Code is pushed to the repository
- Pull requests are created (for preview builds)
- Manual builds are triggered through the Read the Docs interface

The build process compiles any Cython extensions needed for autodoc to successfully import the package modules, ensuring complete API documentation generation.

Sources: [docs/.readthedocs.yaml:8-19]()