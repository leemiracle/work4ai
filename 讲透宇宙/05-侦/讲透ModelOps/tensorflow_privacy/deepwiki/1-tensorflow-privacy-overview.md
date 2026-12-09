<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/privacy · page 1 TensorFlow Privacy Overview · fetched 2026-11-28 -->

# TensorFlow Privacy Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorflow_privacy/__init__.py](tensorflow_privacy/__init__.py)
- [tensorflow_privacy/version.py](tensorflow_privacy/version.py)
- [tutorials/walkthrough/README.md](tutorials/walkthrough/README.md)

</details>



## Purpose and Scope

TensorFlow Privacy is a Python library that provides implementations of TensorFlow optimizers for training machine learning models with differential privacy guarantees. This document introduces the library's purpose, high-level architecture, and core concepts of differential privacy as implemented in the codebase.

TensorFlow Privacy enables machine learning practitioners to train models while limiting the ability of these models to memorize or expose sensitive information about individual training examples. For in-depth information about privacy testing tools, see [Privacy Testing](#4). For practical tutorials, see [Tutorials and Examples](#5).

Sources: [README.md:1-35](), [setup.py:24-25]()

## What is Differential Privacy?

Differential privacy is a mathematical framework for measuring privacy guarantees provided by an algorithm. In machine learning, a model trained with differential privacy should not be significantly affected by any single training example, thus protecting the privacy of individuals whose data was used during training.

The TensorFlow Privacy library implements Differentially Private Stochastic Gradient Descent (DP-SGD) and other techniques to achieve differentially private model training. These techniques modify standard training algorithms by:

1. Clipping gradients (to bound sensitivity to individual examples)
2. Adding calibrated noise to the gradients
3. Tracking privacy budget expenditure

Differential privacy guarantees are typically expressed using two parameters:
- **ε (epsilon)**: Measures the privacy loss (smaller values provide stronger privacy)
- **δ (delta)**: Bounds the probability of the privacy guarantee not holding

Sources: [tutorials/walkthrough/README.md:5-30](), [tutorials/walkthrough/README.md:367-380]()

## Core Architecture

### TensorFlow Privacy Architecture Overview

```mermaid
graph TD
    subgraph "TensorFlow Privacy Library"
        Core["Core DP Components"]
        Models["DP Models"]
        Tests["Privacy Tests"]
        Tools["Tutorials & Examples"]
    end
    
    subgraph "Core DP Components"
        DPQueries["DP Queries"] --> GaussianQuery["GaussianSumQuery"]
        DPQueries --> TreeAgg["Tree Aggregation"]
        DPQueries --> AdaptiveClip["QuantileAdaptiveClipSumQuery"]
        
        DPOpts["DP Optimizers"] --> DPKerasOpt["Keras Optimizers"]
        DPOpts --> DPTF1Opt["TF v1 Optimizers"]
        
        PrivAccounting["Privacy Accounting"] --> DPSGDPrivacy["DP-SGD Privacy Analysis"]
        PrivAccounting --> RDPAccount["RDP Accountant"]
    end
    
    subgraph "DP Models"
        KerasModels["Keras Models"] --> DPModel["DPModel/DPSequential"]
        KerasModels --> FastClip["Fast Gradient Clipping"]
        KerasModels --> SparseNoise["Sparsity Preserving"]
    end
    
    Core --> Models
    Core --> Tests
```

Sources: [tensorflow_privacy/__init__.py:35-45](), [tensorflow_privacy/__init__.py:61-64](), [tensorflow_privacy/__init__.py:66-76]()

### Training Data Flow with DP-SGD

```mermaid
flowchart TD
    subgraph "DP-SGD Training Process"
        Data["Training Data"] --> Batch["Batch Splitting"]
        Batch --> Micro["Microbatches"]
        Micro --> Grads["Per-example Gradients"]
        Grads --> Clip["Gradient Clipping"]
        Clip --> Noise["Add DP Noise"]
        Noise --> Apply["Apply Gradients"]
        Apply --> Update["Update Model"]
    end
    
    subgraph "Implementation Classes"
        DPOptClass["DPOptimizerClass"] --> DPKeras["DPKerasSGDOptimizer"]
        DPOptClass --> DPSGD["GenericDPSGDOptimizer"]
        DPOptClass --> DPAdam["GenericDPAdamOptimizer"]
        ModelClass["DPModel/DPSequential"] --> UsesOpt["Uses DPOptimizerClass"]
    end
    
    Clip -.-> DPOptClass
    Noise -.-> DPOptClass
    Apply -.-> DPOptClass
```

Sources: [tensorflow_privacy/__init__.py:66-80]()

## Core Components

### 1. DP Queries

DP Queries are the fundamental building blocks for adding differential privacy to operations in TensorFlow Privacy. They define how individual examples' contributions are processed, aggregated, and noised to protect privacy.

The library implements a `DPQuery` interface with several specialized implementations:

```mermaid
classDiagram
    class DPQuery {
        <<interface>>
        +initial_global_state()
        +derive_sample_params()
        +initial_sample_state()
        +preprocess_record()
        +accumulate_record()
        +get_noised_result()
    }
    
    DPQuery <|-- SumAggregationDPQuery
    SumAggregationDPQuery <|-- GaussianSumQuery
    SumAggregationDPQuery <|-- TreeCumulativeSumQuery
    SumAggregationDPQuery <|-- TreeResidualSumQuery
    SumAggregationDPQuery <|-- DiscreteGaussianSumQuery
    SumAggregationDPQuery <|-- NoPrivacySumQuery
    SumAggregationDPQuery <|-- QuantileAdaptiveClipSumQuery
```

The most commonly used query is `GaussianSumQuery`, which clips each record's contribution to a specified L2 norm (`l2_norm_clip`) and adds Gaussian noise calibrated according to a `noise_multiplier`.

Sources: [tensorflow_privacy/__init__.py:36-55]()

### 2. DP Optimizers

TensorFlow Privacy provides differentially private versions of standard TensorFlow optimizers. These optimizers modify the gradient computation and application steps to ensure differential privacy guarantees.

The key DP optimizer classes include:

| Optimizer Class | Base Optimizer | Description |
|----------------|----------------|-------------|
| `DPKerasSGDOptimizer` | SGD | DP version of standard SGD optimizer |
| `DPKerasAdamOptimizer` | Adam | DP version of Adam optimizer |
| `DPKerasAdagradOptimizer` | Adagrad | DP version of Adagrad optimizer |
| `VectorizedDPKerasSGDOptimizer` | SGD | Performance-optimized DP SGD |

All DP optimizers are built upon a core class called `DPOptimizerClass` that handles:
1. Computing per-example gradients
2. Clipping gradients based on L2 norm
3. Adding calibrated noise to ensure privacy
4. Applying the private gradients to model parameters

Key parameters for DP optimizers include:
- `l2_norm_clip`: Maximum L2 norm of per-example gradients
- `noise_multiplier`: Controls how much noise is added (higher = stronger privacy)
- `num_microbatches`: How many microbatches to split each batch into

Sources: [tensorflow_privacy/__init__.py:66-80](), [tutorials/walkthrough/README.md:230-269]()

### 3. Privacy Accounting

Privacy accounting is the process of tracking the privacy budget spent during model training. TensorFlow Privacy includes tools for computing the differential privacy guarantees achieved.

The key privacy accounting components include:
- `compute_dp_sgd_privacy`: Computes epsilon for given noise multiplier, sampling rate, and steps
- `RDP Accountant`: Tracks privacy using Rényi Differential Privacy framework
- Tree Aggregation accountants: Special accounting for tree-based aggregation methods

These tools allow users to determine the epsilon value achieved for a given delta, which quantifies the strength of the privacy guarantee provided by a trained model.

Sources: [tensorflow_privacy/__init__.py:29-33](), [tutorials/walkthrough/README.md:356-434]()

## Model Training with Differential Privacy

TensorFlow Privacy provides several approaches to train models with differential privacy:

### DP Keras Models

The library offers dedicated Keras model classes that integrate with the DP optimizers:

```mermaid
flowchart TD
    subgraph "Keras DP Model Classes"
        DPModel["DPModel"] --> Configure["Configure with l2_norm_clip, noise_multiplier"]
        DPSequential["DPSequential"] --> Configure
        Configure --> Internal["Internally uses DPOptimizerClass"]
        Internal --> Custom["Custom train_step() implementation"]
    end
    
    subgraph "Usage Flow"
        Create["Create model with DPModel or DPSequential"] --> Setup["Set privacy parameters"]
        Setup --> Compile["Compile model"]
        Compile --> Fit["model.fit() handles DP training"]
    end
```

The `DPModel` and `DPSequential` classes provide a high-level API that automates the process of training models with differential privacy. They internally handle:
- Creation of the appropriate DP optimizer
- Per-example gradient computation
- Gradient clipping and noising
- Privacy budget tracking

Sources: [tensorflow_privacy/__init__.py:61-64]()

## Integration Example

The following is a simplified example of how TensorFlow Privacy components interact during training:

```mermaid
sequenceDiagram
    participant User
    participant DPModel as "DPModel/DPSequential"
    participant DPOptimizer as "DPOptimizer"
    participant DPQuery as "DPQuery"
    participant Accounting as "Privacy Accounting"
    
    User->>DPModel: Create model with privacy parameters
    DPModel->>DPOptimizer: Initialize optimizer
    DPOptimizer->>DPQuery: Create query (e.g., GaussianSumQuery)
    
    User->>DPModel: Call fit() method
    
    loop For each batch
        DPModel->>DPModel: Forward pass
        DPModel->>DPOptimizer: Compute gradients
        DPOptimizer->>DPQuery: Initialize sample state
        
        loop For each microbatch
            DPOptimizer->>DPQuery: Preprocess records (clip)
            DPOptimizer->>DPQuery: Accumulate records
        end
        
        DPOptimizer->>DPQuery: Get noised result
        DPOptimizer->>DPModel: Apply noised gradients
    end
    
    User->>Accounting: Compute privacy spent (epsilon)
    Accounting->>User: Return privacy guarantee
```

Sources: [tutorials/walkthrough/README.md:149-187](), [tensorflow_privacy/__init__.py:29-33](), [tensorflow_privacy/__init__.py:61-64](), [tensorflow_privacy/__init__.py:66-76]()

## Supported TensorFlow Versions

TensorFlow Privacy is compatible with TensorFlow 2.x and supports most modern features of the TensorFlow ecosystem. It requires TensorFlow version 2.4.0 or later, up to version 2.15.0.

Sources: [setup.py:37-46](), [requirements.txt:39-42]()

## Library Organization

TensorFlow Privacy is organized into several key modules:

| Module | Description |
|--------|-------------|
| `privacy.dp_query` | Core DP query implementations |
| `privacy.optimizers` | DP optimizer implementations for TF and Keras |
| `privacy.analysis` | Privacy accounting tools |
| `privacy.keras_models` | DP Keras model implementations |
| `privacy.estimators` | TF Estimator implementations with DP |
| `privacy.privacy_tests` | Tools for empirical privacy testing |

In version 0.9.0, TensorFlow Privacy is published as two separate PyPI packages: `tensorflow-privacy` for DP model training, and `tensorflow-empirical-privacy` for empirical privacy testing.

Sources: [tensorflow_privacy/__init__.py:35-55](), [tensorflow_privacy/__init__.py:61-80](), [README.md:13-18]()

---

