<!-- source: DeepWiki mcp.deepwiki.com · repo david-cortes/contextualbandits · page 1 Overview · fetched 2026-12-07 -->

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

