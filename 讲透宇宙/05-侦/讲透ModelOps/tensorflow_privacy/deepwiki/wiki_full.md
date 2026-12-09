# Page: TensorFlow Privacy Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/BUILD](tensorflow_privacy/BUILD)
- [tensorflow_privacy/__init__.py](tensorflow_privacy/__init__.py)
- [tensorflow_privacy/privacy/analysis/BUILD](tensorflow_privacy/privacy/analysis/BUILD)
- [tensorflow_privacy/privacy/dp_query/BUILD](tensorflow_privacy/privacy/dp_query/BUILD)
- [tensorflow_privacy/privacy/logistic_regression/BUILD](tensorflow_privacy/privacy/logistic_regression/BUILD)
- [tensorflow_privacy/privacy/membership_inference_attack/BUILD](tensorflow_privacy/privacy/membership_inference_attack/BUILD)
- [tutorials/BUILD](tutorials/BUILD)

</details>



This page provides an overview of the fundamental building blocks that make up the TensorFlow Privacy library. These components form the architectural foundation that enables privacy-preserving machine learning. For an introduction to the library and its purposes, see [TensorFlow Privacy Overview](#1).

## Core Architecture Overview

TensorFlow Privacy is structured around several key components that work together to provide differentially private machine learning capabilities. The following diagram illustrates these core components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        DPQ["DP Queries"] --> GQ["Gaussian Query"]
        DPQ --> TQ["Tree Aggregation Query"]
        DPQ --> AQ["Adaptive Clipping Query"]
        
        OPT["DP Optimizers"] --> KOPT["Keras Optimizers"]
        OPT --> VOPT["Vectorized Optimizers"]
        
        PA["Privacy Accounting"] --> RDP["RDP Accountant"]
        PA --> TA["Tree Aggregation Accountant"]
    end
    
    DPQ --> OPT
    OPT --> PA
```

Sources: [tensorflow_privacy/BUILD:16-44](), [tensorflow_privacy/__init__.py:29-56]()

The three primary components are:

1. **DP Queries**: The fundamental abstractions for performing differentially private operations on data.
2. **DP Optimizers**: Specialized optimizers that incorporate differential privacy into the training process.
3. **Privacy Accounting**: Mechanisms for tracking privacy budget consumption during training.

## Differential Privacy Queries

At the heart of TensorFlow Privacy is the `DPQuery` interface, which defines a protocol for performing differentially private aggregation operations. The library includes various implementations of this interface for different privacy mechanisms.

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
    
    DPQuery <|-- NestedQuery
    DPQuery <|-- NormalizedQuery
    DPQuery <|-- RestartQuery
```

Sources: [tensorflow_privacy/__init__.py:35-56](), [tensorflow_privacy/privacy/dp_query/dp_query.py]()

The most commonly used query types include:

| Query Type | Purpose | Key Features |
|------------|---------|--------------|
| `GaussianSumQuery` | Adds Gaussian noise to clipped values | Core mechanism for DP-SGD |
| `TreeCumulativeSumQuery` | Efficient aggregation using tree structure | Reduces privacy cost over multiple iterations |
| `QuantileAdaptiveClipSumQuery` | Automatically adjusts clipping norm | Adapts to gradient distribution during training |
| `DiscreteGaussianSumQuery` | Adds discrete Gaussian noise | Supports integer data types |
| `NoPrivacySumQuery` | Aggregation without privacy (for testing) | No privacy guarantees |

For more details on DP Queries, see [Differential Privacy Queries](#2.1).

Sources: [tensorflow_privacy/privacy/dp_query/BUILD:88-102](), [tensorflow_privacy/privacy/dp_query/gaussian_query.py](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py]()

## DP Optimizers

TensorFlow Privacy provides differentially private versions of standard optimizers. These optimizers integrate with the DP Query components to implement differentially private training.

```mermaid
classDiagram
    class "tf.keras.optimizers.Optimizer" {
        +compute_gradients()
        +apply_gradients()
    }
    
    class DPOptimizerClass {
        +__init__(dp_sum_query, num_microbatches)
        +_compute_gradients()
        +get_gradients()
        +apply_gradients()
    }
    
    class GenericDPSGDOptimizer
    class GenericDPAdamOptimizer
    class GenericDPAdagradOptimizer
    
    class DPKerasSGDOptimizer {
        +__init__(l2_norm_clip, noise_multiplier, num_microbatches)
    }
    
    class DPKerasAdamOptimizer
    class DPKerasAdagradOptimizer
    
    class VectorizedDPOptimizerClass
    
    "tf.keras.optimizers.Optimizer" <|-- DPOptimizerClass
    DPOptimizerClass <|-- GenericDPSGDOptimizer
    DPOptimizerClass <|-- GenericDPAdamOptimizer
    DPOptimizerClass <|-- GenericDPAdagradOptimizer
    
    GenericDPSGDOptimizer <|-- DPKerasSGDOptimizer
    GenericDPAdamOptimizer <|-- DPKerasAdamOptimizer
    GenericDPAdagradOptimizer <|-- DPKerasAdagradOptimizer
    
    "tf.keras.optimizers.Optimizer" <|-- VectorizedDPOptimizerClass
```

Sources: [tensorflow_privacy/__init__.py:66-80]()

The main DP optimizers include:

1. **`DPKerasSGDOptimizer`**: Differentially private version of SGD
2. **`DPKerasAdamOptimizer`**: Differentially private version of Adam
3. **`DPKerasAdagradOptimizer`**: Differentially private version of Adagrad
4. **`VectorizedDPKerasSGDOptimizer`**: Optimized implementation for better performance

These optimizers wrap standard Keras optimizers with differential privacy mechanisms. They use DP Queries to add noise to gradients during training.

For more details on DP Optimizers, see [DP Optimizers](#2.2).

Sources: [tensorflow_privacy/BUILD:40-41]()

## Privacy Accounting

Privacy accounting is essential for tracking the privacy budget consumed during training. TensorFlow Privacy provides several tools for privacy accounting:

```mermaid
graph TD
    subgraph "Privacy Accounting"
        DPSGD["compute_dp_sgd_privacy()"] --> RDP["Rényi Differential Privacy"]
        TA["Tree Aggregation Accountant"] --> TRC["compute_rdp_tree_restart()"]
        TA --> TST["compute_rdp_single_tree()"]
        TA --> ZST["compute_zcdp_single_tree()"]
    end
    
    DPSGD -- "For standard DP-SGD" --> Train["Training Process"]
    TA -- "For tree aggregation" --> Train
```

Sources: [tensorflow_privacy/__init__.py:29-34](), [tensorflow_privacy/privacy/analysis/BUILD:10-19](), [tensorflow_privacy/privacy/analysis/BUILD:70-79]()

Key privacy accounting mechanisms include:

1. **`compute_dp_sgd_privacy`**: Calculates privacy parameters (ε, δ) for DP-SGD based on training parameters
2. **Tree Aggregation Accountants**: Special accounting tools for tree-based aggregation mechanisms
3. **RDP (Rényi Differential Privacy) Accounting**: Framework for tracking privacy loss using Rényi divergence

For more details on Privacy Accounting, see [Privacy Accounting](#2.3).

## Data Flow in DP-SGD Training

The following diagram illustrates how these core components interact during a typical DP-SGD training process:

```mermaid
sequenceDiagram
    participant Data as "Training Data"
    participant Model as "Model"
    participant DPOpt as "DP Optimizer"
    participant DPQuery as "DP Query"
    participant Accounting as "Privacy Accounting"
    
    Data->>Model: Batch of examples
    Model->>DPOpt: Forward pass & compute gradients
    DPOpt->>DPOpt: Split into microbatches
    
    loop For each microbatch
        DPOpt->>DPQuery: preprocess_record() (clip gradients)
        DPQuery->>DPQuery: accumulate_record()
    end
    
    DPOpt->>DPQuery: get_noised_result() (add noise)
    DPQuery->>DPOpt: Noised gradients
    DPOpt->>Model: apply_gradients()
    DPOpt->>Accounting: Update privacy cost
```

Sources: [tensorflow_privacy/__init__.py:66-80](), [tensorflow_privacy/privacy/dp_query/dp_query.py]()

During training:

1. The model receives a batch of training examples and computes per-example gradients
2. The DP Optimizer splits the batch into microbatches
3. For each microbatch, the DP Query preprocesses the gradients (typically by clipping)
4. The DP Query accumulates the preprocessed gradients
5. The DP Query adds noise to the accumulated gradients to ensure differential privacy
6. The DP Optimizer applies the noised gradients to update the model
7. The privacy accounting mechanism tracks the privacy budget used

## Key Implementation Files

The core components of TensorFlow Privacy are implemented in the following key files:

| Component | Primary Implementation Files |
|-----------|------------------------------|
| DP Queries | [tensorflow_privacy/privacy/dp_query/dp_query.py]()<br>[tensorflow_privacy/privacy/dp_query/gaussian_query.py]()<br>[tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py]() |
| DP Optimizers | [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py]()<br>[tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py]() |
| Privacy Accounting | [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py]()<br>[tensorflow_privacy/privacy/analysis/tree_aggregation_accountant.py]() |

Sources: [tensorflow_privacy/BUILD:16-44]()

## Additional Components

TensorFlow Privacy includes several additional components built on top of these core building blocks:

1. **DP Keras Models**: High-level model classes for easy implementation of DP training 
2. **Fast Gradient Clipping**: Efficient implementations of gradient clipping
3. **Privacy Testing**: Tools for assessing privacy vulnerabilities

For details on these components, see [Model Training with Differential Privacy](#3) and [Privacy Testing](#4).

## Summary

The core components of TensorFlow Privacy provide the foundation for implementing differentially private machine learning:

- **DP Queries** define the interface for differentially private operations
- **DP Optimizers** implement differentially private training algorithms
- **Privacy Accounting** tracks privacy budget consumption

These components are designed to work together seamlessly while providing flexibility for advanced customization. Understanding these core components is essential for effectively using TensorFlow Privacy for privacy-preserving machine learning.

---

# Page: Differential Privacy Queries

# Differential Privacy Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/dp_query/discrete_gaussian_query.py](tensorflow_privacy/privacy/dp_query/discrete_gaussian_query.py)
- [tensorflow_privacy/privacy/dp_query/distributed_discrete_gaussian_query.py](tensorflow_privacy/privacy/dp_query/distributed_discrete_gaussian_query.py)
- [tensorflow_privacy/privacy/dp_query/distributed_skellam_query.py](tensorflow_privacy/privacy/dp_query/distributed_skellam_query.py)
- [tensorflow_privacy/privacy/dp_query/dp_query.py](tensorflow_privacy/privacy/dp_query/dp_query.py)
- [tensorflow_privacy/privacy/dp_query/gaussian_query.py](tensorflow_privacy/privacy/dp_query/gaussian_query.py)
- [tensorflow_privacy/privacy/dp_query/nested_query.py](tensorflow_privacy/privacy/dp_query/nested_query.py)
- [tensorflow_privacy/privacy/dp_query/no_privacy_query.py](tensorflow_privacy/privacy/dp_query/no_privacy_query.py)
- [tensorflow_privacy/privacy/dp_query/normalized_query.py](tensorflow_privacy/privacy/dp_query/normalized_query.py)
- [tensorflow_privacy/privacy/dp_query/quantile_adaptive_clip_sum_query.py](tensorflow_privacy/privacy/dp_query/quantile_adaptive_clip_sum_query.py)
- [tensorflow_privacy/privacy/dp_query/quantile_adaptive_clip_sum_query_test.py](tensorflow_privacy/privacy/dp_query/quantile_adaptive_clip_sum_query_test.py)
- [tensorflow_privacy/privacy/dp_query/quantile_estimator_query.py](tensorflow_privacy/privacy/dp_query/quantile_estimator_query.py)
- [tensorflow_privacy/privacy/dp_query/quantile_estimator_query_test.py](tensorflow_privacy/privacy/dp_query/quantile_estimator_query_test.py)
- [tensorflow_privacy/privacy/dp_query/tree_aggregation.py](tensorflow_privacy/privacy/dp_query/tree_aggregation.py)
- [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py](tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py)
- [tensorflow_privacy/privacy/dp_query/tree_aggregation_query_test.py](tensorflow_privacy/privacy/dp_query/tree_aggregation_query_test.py)
- [tensorflow_privacy/privacy/dp_query/tree_aggregation_test.py](tensorflow_privacy/privacy/dp_query/tree_aggregation_test.py)
- [tensorflow_privacy/privacy/dp_query/tree_range_query.py](tensorflow_privacy/privacy/dp_query/tree_range_query.py)
- [tensorflow_privacy/privacy/dp_query/tree_range_query_test.py](tensorflow_privacy/privacy/dp_query/tree_range_query_test.py)

</details>



This page documents the Differential Privacy Queries system in TensorFlow Privacy, which provides the core interface and implementations for various differentially private mechanisms. The DP Query framework serves as the foundation for all privacy-preserving operations in the library, including DP-SGD (Differentially Private Stochastic Gradient Descent) used for private model training. For information about using these queries within optimizers, see [DP Optimizers](#2.2).

## Purpose and Scope

The DP Query system defines the interfaces and implementations for:

1. Processing individual records to bound their sensitivity
2. Aggregating processed records (typically by summing them)
3. Adding carefully calibrated noise to the aggregates
4. Tracking privacy budgets during these operations

This modular design allows for implementing various DP mechanisms (Gaussian, Discrete Gaussian, Tree-based, etc.) while ensuring they all follow a consistent interface.

## DP Query Interface Hierarchy

```mermaid
classDiagram
    class DPQuery {
        <<abstract>>
        +initial_global_state()
        +derive_sample_params()
        +initial_sample_state()
        +preprocess_record()
        +accumulate_preprocessed_record()
        +accumulate_record()
        +merge_sample_states()
        +get_noised_result()
        +derive_metrics()
    }
    
    class SumAggregationDPQuery {
        +initial_sample_state()
        +accumulate_preprocessed_record()
        +merge_sample_states()
    }
    
    DPQuery <|-- SumAggregationDPQuery
    SumAggregationDPQuery <|-- GaussianSumQuery
    SumAggregationDPQuery <|-- DiscreteGaussianSumQuery
    SumAggregationDPQuery <|-- TreeCumulativeSumQuery
    SumAggregationDPQuery <|-- TreeResidualSumQuery
    SumAggregationDPQuery <|-- QuantileAdaptiveClipSumQuery
    SumAggregationDPQuery <|-- NoPrivacySumQuery
    
    DPQuery <|-- NestedQuery
    SumAggregationDPQuery <|-- NestedSumQuery
    NestedQuery <|-- NestedSumQuery
    
    DPQuery <|-- NormalizedQuery
```

Sources: [tensorflow_privacy/privacy/dp_query/dp_query.py:50-269](), [tensorflow_privacy/privacy/dp_query/gaussian_query.py:23-97](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:48-263](), [tensorflow_privacy/privacy/dp_query/nested_query.py:24-140](), [tensorflow_privacy/privacy/dp_query/normalized_query.py:22-85]()

## DP Query Workflow

```mermaid
sequenceDiagram
    participant Client
    participant DPQuery
    participant GlobalState
    participant SampleState
    
    Client->>DPQuery: initial_global_state()
    DPQuery-->>Client: global_state
    
    loop For each batch of records
        Client->>DPQuery: derive_sample_params(global_state)
        DPQuery-->>Client: sample_params
        
        Client->>DPQuery: initial_sample_state()
        DPQuery-->>Client: sample_state
        
        loop For each record in batch
            Client->>DPQuery: preprocess_record(sample_params, record)
            DPQuery-->>Client: preprocessed_record
            
            Client->>DPQuery: accumulate_preprocessed_record(sample_state, preprocessed_record)
            DPQuery-->>Client: updated_sample_state
        end
        
        Client->>DPQuery: get_noised_result(sample_state, global_state)
        DPQuery-->>Client: noised_result, new_global_state, event
    end
```

Sources: [tensorflow_privacy/privacy/dp_query/dp_query.py:50-96]()

## Core DPQuery Interface

The `DPQuery` abstract class defines the interface for all differentially private query mechanisms:

```mermaid
classDiagram
    class DPQuery {
        <<abstract>>
        +initial_global_state() : Any
        +derive_sample_params(global_state) : Any
        +initial_sample_state(template) : Any
        +preprocess_record(params, record) : Any
        +accumulate_preprocessed_record(sample_state, preprocessed_record) : SampleState
        +accumulate_record(params, sample_state, record) : SampleState
        +merge_sample_states(sample_state_1, sample_state_2) : SampleState
        +get_noised_result(sample_state, global_state) : (result, new_global_state, event)
        +derive_metrics(global_state) : OrderedDict
    }

    class SumAggregationDPQuery {
        +initial_sample_state(template) : template_of_zeros
        +accumulate_preprocessed_record(sample_state, preprocessed_record) : sample_state + preprocessed_record
        +merge_sample_states(sample_state_1, sample_state_2) : sample_state_1 + sample_state_2
    }

    DPQuery <|-- SumAggregationDPQuery
```

Sources: [tensorflow_privacy/privacy/dp_query/dp_query.py:50-269]()

The DP Query workflow follows these steps:

1. **Initialize global state**: Maintains privacy parameters and state that persists across applications
2. **Derive sample parameters**: Gets parameters needed for the current batch (e.g., clipping norm)
3. **Initialize sample state**: Creates a new state to accumulate records for the current batch
4. **Process records**: For each record in the batch:
   - Preprocess it (e.g., clip its values to bound sensitivity)
   - Accumulate it into the sample state
5. **Get noised result**: Add calibrated noise to the accumulated result and update privacy accounting

The `SumAggregationDPQuery` subclass implements common functionality for queries that aggregate records via summation, which is the most common pattern.

Sources: [tensorflow_privacy/privacy/dp_query/dp_query.py:285-299]()

## Key Query Implementations

### GaussianSumQuery

The most fundamental and widely used query implementation that:
- Clips records to bound their L2 norm
- Adds Gaussian noise to the sum
- Provides events for privacy accounting

```python
query = GaussianSumQuery(l2_norm_clip=1.0, stddev=0.5)
```

Sources: [tensorflow_privacy/privacy/dp_query/gaussian_query.py:23-97]()

### Tree Aggregation Queries

Tree-based queries enable better utility for continual or streaming operations:

1. **TreeCumulativeSumQuery**: Returns private cumulative sums with correlated noise
2. **TreeResidualSumQuery**: Returns the residual between consecutive noised cumulative sums

These provide better privacy-utility trade-offs for applications where clipped records are accumulated over time.

```mermaid
graph TD
    subgraph "Tree Aggregation Mechanism"
        Tree["TreeAggregator"] -- "Used by" --> TCQ["TreeCumulativeSumQuery"]
        Tree -- "Used by" --> TRQ["TreeResidualSumQuery"]
        
        ETree["EfficientTreeAggregator"] -- "Alternative to" --> Tree
        
        subgraph "Value Generation"
            VG["ValueGenerator"]
            GNG["GaussianNoiseGenerator"]
            SVG["StatelessValueGenerator"]
            
            VG <|-- GNG
            VG <|-- SVG
        end
        
        GNG -- "Provides noise to" --> Tree
        GNG -- "Provides noise to" --> ETree
    end
    
    subgraph "State Management"
        TS["TreeState"] -- "Tracked by" --> Tree
        TS -- "Tracked by" --> ETree
    end
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:48-197]()/[tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:264-522](), [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:173-522]()

Tree aggregation offers several benefits:
- Provides DP for streaming data without requiring shuffling or sampling
- Reduces noise needed for sequential queries compared to standard Gaussian mechanism
- Enables DP-FTRL algorithm implementation when combined with SGD optimizers

#### Example Usage

```python
# Example of creating a TreeCumulativeSumQuery
query = TreeCumulativeSumQuery.build_l2_gaussian_query(
    clip_norm=1.0,               # L2 norm clipping bound
    noise_multiplier=1.0,        # Privacy parameter
    record_specs=record_specs,   # Structure of records
    use_efficient=True           # Use more efficient tree algorithm
)
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:216-261]()

### Adaptive Queries

`QuantileAdaptiveClipSumQuery` automatically tunes the clipping threshold during training:

```mermaid
graph TD
    subgraph "Adaptive Clipping"
        QACSQ["QuantileAdaptiveClipSumQuery"] --> GSQ["GaussianSumQuery"]
        QACSQ --> QEQ["QuantileEstimatorQuery"]
        
        QEQ -- "Estimates" --> ClipNorm["Optimal Clipping Norm"]
        GSQ -- "Uses" --> ClipNorm
    end
```

Sources: [tensorflow_privacy/privacy/dp_query/quantile_adaptive_clip_sum_query.py:25-145](), [tensorflow_privacy/privacy/dp_query/quantile_estimator_query.py:26-171]()

The query adaptively adjusts the clipping norm to maintain a target quantile of unclipped updates, which can improve utility in practice.

## Composing Queries

The framework provides mechanisms for composing queries:

### NestedQuery

Allows different privacy mechanisms to be applied to different parts of a record structure:

```mermaid
graph TD
    NQ["NestedQuery"] -- "Routes" --> QA["Query A"]
    NQ -- "Routes" --> QB["Query B"]
    
    Record["Structured Record"] -- "Field 1" --> QA
    Record -- "Field 2" --> QB
```

Sources: [tensorflow_privacy/privacy/dp_query/nested_query.py:24-120]()

### NormalizedQuery

Converts a sum query into an average query by dividing by a fixed denominator:

```mermaid
graph TD
    NQ["NormalizedQuery"] --> SQ["SumQuery"]
    NQ --> Denom["Fixed Denominator"]
    
    SQ -- "Raw Sum" --> Div["Division"]
    Denom -- "Divide by" --> Div
    Div -- "Produces" --> Average["Privacy-Preserving Average"]
```

Sources: [tensorflow_privacy/privacy/dp_query/normalized_query.py:22-85]()

## Usage Example

Here's a typical usage pattern for the DP Query interface:

```python
# 1. Initialize the query
dp_query = GaussianSumQuery(
    l2_norm_clip=1.0, 
    stddev=1.0
)
global_state = dp_query.initial_global_state()

# 2. For each round of training
for round in range(num_rounds):
    # 3. Get parameters for this sample
    sample_params = dp_query.derive_sample_params(global_state)
    sample_state = dp_query.initial_sample_state()
    
    # 4. Process each record
    for record in records_for_round(round):
        sample_state = dp_query.accumulate_record(
            sample_params, sample_state, record)

    # 5. Get noised result and update privacy accounting
    result, global_state, event = dp_query.get_noised_result(
        sample_state, global_state)
    
    # 6. Use the privatized result (e.g., for model update)
```

Sources: [tensorflow_privacy/privacy/dp_query/dp_query.py:76-92]()

## Additional Query Types

TensorFlow Privacy provides several other specialized query types:

| Query Type | Purpose |
|------------|---------|
| `NoPrivacySumQuery` | Accumulates vectors without clipping or noise (no privacy) |
| `NoPrivacyAverageQuery` | Computes averages without privacy guarantees |
| `DiscreteGaussianSumQuery` | Adds discrete Gaussian noise for integer data |
| `DistributedDiscreteGaussianSumQuery` | Discrete Gaussian mechanism for distributed settings |
| `TreeRangeSumQuery` | Efficient range queries using tree aggregation |
| `DistributedSkellamSumQuery` | Uses Skellam noise for distributed sum queries |

Sources: [tensorflow_privacy/privacy/dp_query/no_privacy_query.py:21-88](), [tensorflow_privacy/privacy/dp_query/discrete_gaussian_query.py:24-87](), [tensorflow_privacy/privacy/dp_query/distributed_discrete_gaussian_query.py:24-111](), [tensorflow_privacy/privacy/dp_query/tree_range_query.py:93-268](), [tensorflow_privacy/privacy/dp_query/distributed_skellam_query.py:24-165]()

## Integration with Privacy Accounting

The `get_noised_result` method of all query implementations returns a tuple containing:
- The noised result
- Updated global state
- A privacy event for accounting

```python
result, new_global_state, event = query.get_noised_result(sample_state, global_state)
```

The event can be processed by the separate privacy accounting system to track the cumulative privacy budget usage.

Sources: [tensorflow_privacy/privacy/dp_query/gaussian_query.py:94-97](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:178-191]()

## Use in DP-SGD

In differentially private training, the DP Query system serves as the foundation for DP-SGD. The workflow is:

```mermaid
flowchart TD
    subgraph "DP-SGD Training"
        Records["Training Data"] --> Batches["Microbatches"]
        Batches --> PEGrads["Per-example Gradients"]
        PEGrads --> Clipping["Gradient Clipping"]
        Clipping --> Noise["Add Noise"]
        Noise --> Update["Update Model"]
    end
    
    subgraph "DP Query System"
        DPQ["DPQuery Interface"]
        GSQ["GaussianSumQuery"]
        TRQ["TreeResidualSumQuery"]
        
        DPQ <|-- GSQ
        DPQ <|-- TRQ
    end
    
    PEGrads -- "preprocess_record()" --> DPQ
    Clipping -- "accumulate_preprocessed_record()" --> DPQ
    Noise -- "get_noised_result()" --> DPQ
```

Sources: [tensorflow_privacy/privacy/dp_query/dp_query.py:15-42](), [tensorflow_privacy/privacy/dp_query/gaussian_query.py:23-97](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:264-327]()

## Summary

The DP Query system provides a flexible, modular framework for implementing differentially private mechanisms in TensorFlow Privacy. It separates the interface (how records are processed and aggregated) from the specific DP implementation (what noise is added and how), enabling a wide range of privacy-preserving algorithms to be implemented while sharing common infrastructure.

This design allows researchers and practitioners to easily implement new DP mechanisms while ensuring they can be seamlessly integrated with the broader TensorFlow Privacy ecosystem, such as optimizers, models, and privacy accounting.

---

# Page: DP Optimizers

# DP Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/build_docs.py](g3doc/build_docs.py)
- [tensorflow_privacy/privacy/analysis/tensor_buffer.py](tensorflow_privacy/privacy/analysis/tensor_buffer.py)
- [tensorflow_privacy/privacy/dp_query/gaussian_query_test.py](tensorflow_privacy/privacy/dp_query/gaussian_query_test.py)
- [tensorflow_privacy/privacy/dp_query/restart_query.py](tensorflow_privacy/privacy/dp_query/restart_query.py)
- [tensorflow_privacy/privacy/dp_query/restart_query_test.py](tensorflow_privacy/privacy/dp_query/restart_query_test.py)
- [tensorflow_privacy/privacy/optimizers/BUILD](tensorflow_privacy/privacy/optimizers/BUILD)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer.py](tensorflow_privacy/privacy/optimizers/dp_optimizer.py)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer_eager_test.py](tensorflow_privacy/privacy/optimizers/dp_optimizer_eager_test.py)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py](tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_test.py](tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_test.py)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py](tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer_test.py](tensorflow_privacy/privacy/optimizers/dp_optimizer_test.py)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer_vectorized.py](tensorflow_privacy/privacy/optimizers/dp_optimizer_vectorized.py)
- [tensorflow_privacy/privacy/optimizers/dp_optimizer_vectorized_test.py](tensorflow_privacy/privacy/optimizers/dp_optimizer_vectorized_test.py)
- [tutorials/README.md](tutorials/README.md)

</details>



Differentially Private (DP) Optimizers are a core component of the TensorFlow Privacy library that enable privacy-preserving machine learning by implementing the Differentially Private Stochastic Gradient Descent (DP-SGD) algorithm. These optimizers extend standard TensorFlow/Keras optimizers by adding gradient clipping and noise injection to provide formal privacy guarantees during model training.

For information about the DP Queries which power these optimizers, see [Differential Privacy Queries](#2.1). For details on privacy accounting that measures privacy budget consumption, see [Privacy Accounting](#2.3).

## Architecture Overview

The DP optimizers in TensorFlow Privacy are organized into several families based on their implementation approach and integration with TensorFlow:

```mermaid
classDiagram
    class "tf.keras.optimizers.Optimizer" {
        +compute_gradients()
        +apply_gradients()
    }
    
    class "DPOptimizerClass" {
        +__init__(dp_sum_query, num_microbatches)
        +_compute_gradients()
        +get_gradients()
        +apply_gradients()
    }
    
    class "GenericDPOptimizers" {
        GenericDPSGDOptimizer
        GenericDPAdamOptimizer
        GenericDPAdagradOptimizer
    }
    
    class "ConcreteOptimizers" {
        DPKerasSGDOptimizer
        DPKerasAdamOptimizer
        DPKerasAdagradOptimizer
    }
    
    class "VectorizedDPOptimizerClass" {
        +__init__(l2_norm_clip, noise_multiplier, num_microbatches)
        +_compute_gradients()
    }
    
    class "TreeAggregationOptimizer" {
        DPFTRLTreeAggregationOptimizer
    }
    
    "tf.keras.optimizers.Optimizer" <|-- "DPOptimizerClass"
    "DPOptimizerClass" <|-- "GenericDPOptimizers"
    "GenericDPOptimizers" <|-- "ConcreteOptimizers"
    "GenericDPOptimizers" <|-- "TreeAggregationOptimizer"
    
    "tf.keras.optimizers.Optimizer" <|-- "VectorizedDPOptimizerClass"
    "VectorizedDPOptimizerClass" <|-- "VectorizedOptimizers"
```

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:35-402](). [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py:35-251]().

## DP-SGD Algorithm

At the core of these optimizers is the DP-SGD algorithm, which modifies traditional SGD by:

1. Computing per-example gradients
2. Clipping each gradient to bound its L2 norm
3. Adding calibrated noise to the sum of clipped gradients
4. Averaging the noisy gradients
5. Applying the resulting gradients to update model parameters

```mermaid
flowchart TD
    A["Input Batch (N samples)"] --> B["Split into M Microbatches"]
    B --> C["Compute Per-Microbatch Gradients"]
    C --> D["Clip Gradients (L2 norm ≤ l2_norm_clip)"]
    D --> E["Sum Clipped Gradients"]
    E --> F["Add Noise (σ = l2_norm_clip * noise_multiplier)"]
    F --> G["Divide by M (number of microbatches)"]
    G --> H["Apply Gradients to Model"]
    
    subgraph "DP-SGD Algorithm"
        B
        C
        D
        E
        F
        G
    end
```

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:255-318](), [tutorials/README.md:31-52]().

## Optimizer Types

The library includes several types of DP optimizers:

### Standard Keras-Compatible Optimizers

These optimizers work with the Keras API and provide different update rules:

- **DPKerasSGDOptimizer**: Differentially private version of SGD
- **DPKerasAdamOptimizer**: Differentially private version of Adam
- **DPKerasAdagradOptimizer**: Differentially private version of Adagrad

### Vectorized Optimizers

These optimizers use vectorized operations for better performance:

- **VectorizedDPKerasSGDOptimizer**: Vectorized version of DP-SGD
- **VectorizedDPKerasAdamOptimizer**: Vectorized version of DP-Adam
- **VectorizedDPKerasAdagradOptimizer**: Vectorized version of DP-Adagrad

### Advanced Optimizers

- **DPFTRLTreeAggregationOptimizer**: Implements the DP-FTRL algorithm using tree aggregation for better privacy-utility tradeoffs

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:588-602](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py:254-259]().

## Factory Function Pattern

The library uses a factory function pattern to create DP optimizers from base optimizer classes:

```mermaid
flowchart LR
    A["tf.keras.optimizers.legacy.SGD"] --> B["make_keras_generic_optimizer_class()"]
    B --> C["GenericDPSGDOptimizer"]
    
    C --> D["make_gaussian_query_optimizer_class()"]
    D --> E["DPKerasSGDOptimizer (Gaussian Noise)"]
    
    C --> F["make_dpftrl_tree_aggregation_optimizer_class()"]
    F --> G["DPFTRLTreeAggregationOptimizer (Tree Aggregation)"]
    
    A --> H["make_vectorized_keras_optimizer_class()"]
    H --> I["VectorizedDPKerasSGDOptimizer (Vectorized)"]
```

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:35-402](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:570-585](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py:35-51]().

## Usage Examples

### Basic Usage with Keras

```python
# Create optimizer with differential privacy
optimizer = DPKerasSGDOptimizer(
    l2_norm_clip=1.0,           # Maximum L2 norm of per-microbatch gradients
    noise_multiplier=0.5,        # Ratio of noise standard deviation to l2_norm_clip
    num_microbatches=32,         # Number of microbatches (usually equals batch size)
    learning_rate=0.01           # Learning rate for SGD
)

# Create and compile model with the DP optimizer
model = tf.keras.Sequential([...])
model.compile(
    optimizer=optimizer,
    loss=tf.keras.losses.CategoricalCrossentropy(
        from_logits=True, 
        reduction=tf.losses.Reduction.NONE  # Important: use vector loss
    ),
    metrics=['accuracy']
)

# Train the model with differential privacy
model.fit(x_train, y_train, epochs=60, batch_size=32)
```

### Large Batch Emulation

```python
# Create optimizer with gradient accumulation for large batch emulation
optimizer = DPKerasSGDOptimizer(
    l2_norm_clip=1.0,
    noise_multiplier=0.5,
    num_microbatches=32,
    gradient_accumulation_steps=4,  # Accumulate gradients for 4 steps
    learning_rate=0.01
)
```

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:57-145](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:157-177](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_test.py:547-627]().

## Implementation Details

### Core Methods and Mechanisms

DP optimizers override key methods of the base optimizer class:

1. **`_compute_gradients`**: Implements the DP-SGD algorithm using tf.GradientTape
   - Splits the batch into microbatches
   - Computes per-example/microbatch gradients
   - Clips gradients
   - Adds noise
   - Averages gradients

2. **`get_gradients`**: Similar to _compute_gradients but for graph mode (tf.Estimator)

3. **`apply_gradients`**: Applies the computed noisy gradients to update model parameters

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:255-318](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:320-367]().

### Query Mechanism Integration

The DP optimizers use the DP Query framework to implement differential privacy mechanisms:

```mermaid
flowchart TB
    A["DPKerasSGDOptimizer"] --> B["dp_sum_query (GaussianSumQuery)"]
    
    B --> C["derive_sample_params()"]
    C --> D["initial_sample_state()"]
    D --> E["accumulate_record() for each microbatch"]
    E --> F["get_noised_result()"]
    F --> G["Noisy Gradients"]
    G --> H["apply_gradients()"]
```

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:285-314](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:462-463]().

## Key Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| **l2_norm_clip** | Maximum L2 norm for gradient clipping | 0.5 - 5.0 |
| **noise_multiplier** | Ratio of noise standard deviation to clipping norm | 0.3 - 2.0 |
| **num_microbatches** | Number of microbatches to split each batch into | batch_size or custom value |
| **gradient_accumulation_steps** | Number of steps to accumulate gradients before updating | 1 (default) or higher for large batches |
| **learning_rate** | Learning rate for the optimizer | Depends on model and dataset |

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:158-182](), [tutorials/README.md:31-52]().

## Advanced Features

### Gradient Accumulation

The optimizers support gradient accumulation to simulate larger batch sizes without requiring more memory:

```python
# With gradient_accumulation_steps=4:
# - First 3 calls to optimizer.minimize() accumulate gradients
# - 4th call updates model weights and resets accumulation
```

The effective batch size becomes `gradient_accumulation_steps * batch_size`.

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:97-144](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:197-252]().

### Tree Aggregation with DP-FTRL

The `DPFTRLTreeAggregationOptimizer` implements the DP-FTRL algorithm from "Practical and Private (Deep) Learning without Sampling or Shuffling":

- Uses tree aggregation for gradient summation
- Can provide better privacy-utility tradeoffs
- Supports periodic restarts via `restart_period` and `restart_warmup` parameters

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:474-567](), [tensorflow_privacy/privacy/dp_query/restart_query.py:149-201]().

### Vectorized Implementation

The vectorized optimizers use TensorFlow's `vectorized_map` operation:

- Improves performance by vectorizing gradient computation and clipping
- Uses the same interface as regular DP optimizers
- Mainly improves performance on hardware that can efficiently parallelize operations

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py:22-32](), [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras_vectorized.py:180-195]().

## Notes on Usage

1. **Loss Reduction**: Always use vector loss (reduction=tf.losses.Reduction.NONE) rather than scalar loss

2. **Privacy Guarantees**: The noise_multiplier affects privacy; higher values give stronger privacy but may reduce accuracy

3. **Performance Considerations**:
   - Increasing num_microbatches improves utility but may slow down training
   - Vectorized implementations can provide performance benefits on suitable hardware

4. **Version Compatibility**:
   - The optimizers work with both TensorFlow 1.x and 2.x
   - Keras optimizers are recommended for TF 2.x

Sources: [tensorflow_privacy/privacy/optimizers/dp_optimizer_keras.py:76-95](), [tutorials/README.md:33-52]().

---

# Page: Privacy Accounting

# Privacy Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/BUILD](tensorflow_privacy/BUILD)
- [tensorflow_privacy/privacy/analysis/BUILD](tensorflow_privacy/privacy/analysis/BUILD)
- [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy.py](tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy.py)
- [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py](tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py)
- [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_test.py](tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_test.py)
- [tensorflow_privacy/privacy/analysis/compute_noise_from_budget.py](tensorflow_privacy/privacy/analysis/compute_noise_from_budget.py)
- [tensorflow_privacy/privacy/analysis/compute_noise_from_budget_lib.py](tensorflow_privacy/privacy/analysis/compute_noise_from_budget_lib.py)
- [tensorflow_privacy/privacy/analysis/compute_noise_from_budget_test.py](tensorflow_privacy/privacy/analysis/compute_noise_from_budget_test.py)
- [tensorflow_privacy/privacy/dp_query/BUILD](tensorflow_privacy/privacy/dp_query/BUILD)
- [tensorflow_privacy/privacy/logistic_regression/BUILD](tensorflow_privacy/privacy/logistic_regression/BUILD)
- [tensorflow_privacy/privacy/membership_inference_attack/BUILD](tensorflow_privacy/privacy/membership_inference_attack/BUILD)
- [tensorflow_privacy/v1/__init__.py](tensorflow_privacy/v1/__init__.py)
- [tutorials/BUILD](tutorials/BUILD)

</details>



## Purpose and Scope

This document explains the privacy accounting mechanisms within TensorFlow Privacy, which are responsible for tracking and calculating the differential privacy guarantees during model training. Privacy accounting is critical for determining the final privacy parameters (epsilon and delta) that a differentially private machine learning model provides.

For information about the DP query system that actually adds noise during training, see [Differential Privacy Queries](#2.1). For information about the optimizers that use these queries to implement DP-SGD, see [DP Optimizers](#2.2).

## Overview of Privacy Accounting

Privacy accounting in TensorFlow Privacy refers to the methods used to quantify and track the privacy guarantees of a machine learning model trained with differential privacy techniques. The library implements sophisticated mechanisms to compute tight bounds on privacy parameters, which allows practitioners to understand the privacy-utility tradeoff of their models.

```mermaid
graph TD
    subgraph "Privacy Accounting System"
        PA["Privacy Accounting"] --> AT["AccountantType Enum"]
        PA --> PCF["Privacy Calculation Functions"]
        PA --> PR["Privacy Reporting"]
        
        AT --> RDP["RDP Accountant"]
        AT --> PLD["PLD Accountant"]
        
        PCF --> EP["Example-level Privacy"]
        PCF --> UP["User-level Privacy"]
        
        EP --> RDP
        EP --> PLD
        UP --> RDP
        UP --> PLD
        
        PR --> PS["Privacy Statements"]
    end
    
    PS --> Training["Model Training Process"]
    Training --> Budget["Privacy Budget Monitoring"]
    Budget --> PA
```

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:15-42](), [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:371-542]()

## Core Privacy Accounting Components

### Accountant Types

TensorFlow Privacy supports two types of privacy accountants, represented by the `AccountantType` enum:

```python
class AccountantType(enum.Enum):
  """Accountant to use for privacy accounting."""
  RDP = 'RDP'
  PLD = 'PLD'
```

1. **RDP Accountant** (Rényi Differential Privacy): The traditional accountant that uses RDP analysis for tracking privacy.
2. **PLD Accountant** (Privacy Loss Distribution): A more recent approach that can provide tighter bounds in some cases.

Each accountant type provides different methods for computing privacy parameters, with tradeoffs in terms of tightness, computational complexity, and applicability to different scenarios.

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:39-50]()

### Privacy Level Accounting

The library distinguishes between two levels of privacy guarantees:

1. **Example-level privacy**: Privacy guarantees for individual training examples
2. **User-level privacy**: Privacy guarantees when a user may contribute multiple examples to the training data

```mermaid
flowchart TD
    subgraph "Privacy Accounting Workflow"
        Input["Input Parameters:
        - num_epochs
        - noise_multiplier
        - batch_size
        - number_of_examples
        - delta
        - used_microbatching
        - max_examples_per_user"]
        
        Input --> PC["Privacy Calculation"]
        
        PC --> EP["Example-level Privacy Calculation
        _compute_dp_sgd_example_privacy()"]
        
        EP --> EPNS["Example Privacy 
        without subsampling"]
        
        EP --> EPS["Example Privacy 
        with Poisson subsampling"]
        
        PC --> UP["User-level Privacy Calculation
        _compute_dp_sgd_user_privacy()"]
        
        UP --> UPNS["User Privacy 
        without subsampling"]
        
        UP --> UPS["User Privacy 
        with Poisson subsampling"]
        
        EPNS --> PS["Privacy Statement Generation
        compute_dp_sgd_privacy_statement()"]
        EPS --> PS
        UPNS --> PS
        UPS --> PS
        
        PS --> Output["Complete Privacy Report"]
    end
```

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:53-143](), [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:145-197]()

## Computing Privacy Parameters

### Example-Level Privacy

The `_compute_dp_sgd_example_privacy` function calculates the privacy guarantee at the example level using the specified accountant:

```python
def _compute_dp_sgd_example_privacy(
    num_epochs: float,
    noise_multiplier: float,
    example_delta: float,
    used_microbatching: bool = True,
    poisson_subsampling_probability: Optional[float] = None,
    accountant_type: AccountantType = AccountantType.RDP,
) -> float:
    # ...implementation details...
```

This is the foundational privacy calculation that computes epsilon for a given delta at the individual training example level.

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:145-197]()

### User-Level Privacy

The `_compute_dp_sgd_user_privacy` function extends example-level guarantees to user-level privacy when users may contribute multiple examples:

```python
def _compute_dp_sgd_user_privacy(
    num_epochs: float,
    noise_multiplier: float,
    user_delta: float,
    max_examples_per_user: int,
    used_microbatching: bool = True,
    poisson_subsampling_probability: Optional[float] = None,
    accountant_type: AccountantType = AccountantType.RDP,
) -> float:
    # ...implementation details...
```

This function handles the more complex case of group privacy, where stronger guarantees are needed when a user contributes multiple training examples.

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:53-143]()

### Privacy Reporting

The `compute_dp_sgd_privacy_statement` function generates a comprehensive privacy report that includes both example-level and user-level guarantees:

```python
def compute_dp_sgd_privacy_statement(
    number_of_examples: int,
    batch_size: int,
    num_epochs: float,
    noise_multiplier: float,
    delta: float,
    used_microbatching: bool = True,
    max_examples_per_user: Optional[int] = None,
    accountant_type: AccountantType = AccountantType.RDP,
) -> str:
    # ...implementation details...
```

This function produces a detailed, human-readable privacy statement that explains the guarantees provided by the training process, addressing different assumptions about data sampling and contribution limits.

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:371-542]()

## Privacy Accounting Implementation Details

### RDP Accounting

When using the RDP accountant, privacy accounting uses the following approach for user-level privacy:

1. Uses the traditional RDP analysis framework
2. For group privacy, applies Vadhan (2017) "The complexity of differential privacy" Lemma 2.2
3. Performs a line search to identify the example-level delta that yields the requested user-level delta
4. Uses binary search (via `optimize.brentq`) to compute the precise epsilon value

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:200-321]()

### PLD Accounting

The PLD accountant takes a different approach for user-level privacy:

1. Uses Privacy Loss Distributions for tighter accounting
2. For group privacy with sampling, applies Ganesh (2024) "Tight Group-Level DP Guarantees for DP-SGD with Sampling via Mixture of Gaussians Mechanisms"
3. Models users with multiple examples as a binomial distribution of sensitivity
4. Provides potentially tighter bounds in certain scenarios

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:324-368]()

## Integration with DP-SGD Training

Privacy accounting is a critical component of the DP-SGD training process. The following diagram illustrates how privacy accounting interacts with other components during training:

```mermaid
sequenceDiagram
    participant User
    participant DPModel
    participant DPOptimizer
    participant DPQuery
    participant PrivacyAccounting
    
    User->>DPModel: Create model with privacy parameters
    DPModel->>DPOptimizer: Initialize with noise_multiplier, l2_norm_clip
    DPOptimizer->>DPQuery: Create query with privacy parameters
    
    Note over User,PrivacyAccounting: Training Phase
    
    loop For each epoch
        loop For each batch
            DPModel->>DPOptimizer: Compute gradients
            DPOptimizer->>DPQuery: Clip gradients to l2_norm_clip
            DPQuery->>DPQuery: Add Gaussian noise with stddev = noise_multiplier * l2_norm_clip
            DPQuery->>DPOptimizer: Return noised gradients
            DPOptimizer->>DPModel: Apply noised gradients
        end
    end
    
    Note over User,PrivacyAccounting: Privacy Evaluation Phase
    
    User->>PrivacyAccounting: compute_dp_sgd_privacy_statement(...)
    PrivacyAccounting->>PrivacyAccounting: _compute_dp_sgd_example_privacy(...)
    PrivacyAccounting->>PrivacyAccounting: _compute_dp_sgd_user_privacy(...)
    PrivacyAccounting->>User: Return comprehensive privacy report
```

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:371-542](), [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy.py:31-97]()

## Advanced Privacy Accounting Considerations

### Microbatching Effects

Microbatching (processing examples in smaller batches within a larger batch) affects privacy accounting. When microbatching is used:

1. The sensitivity is effectively doubled in add-or-remove-one adjacency DP
2. This is accounted for by adjusting the noise multiplier: `noise_multiplier /= 2`
3. This adjustment ensures accurate privacy guarantees

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:179-181](), [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:356-357]()

### Poisson Sampling vs. No Subsampling

The library provides privacy calculations under two sampling assumptions:

1. **No subsampling** (conservative): Assumes each example occurs exactly once per epoch
2. **Poisson sampling**: Assumes randomized sampling with replacement, which can provide tighter privacy bounds

The privacy report includes both guarantees, with a note that real-world performance likely falls closer to the Poisson sampling bound when data is randomly shuffled.

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:458-462](), [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:519-527]()

## Using Privacy Accounting in Practice

### Command-Line Interface

TensorFlow Privacy provides a command-line tool for computing privacy parameters:

```
compute_dp_sgd_privacy \
  --N=60000 \
  --batch_size=256 \
  --noise_multiplier=1.12 \
  --epochs=60 \
  --delta=1e-5 \
  --accountant_type=RDP
```

This outputs a comprehensive privacy statement showing both example-level and user-level guarantees.

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy.py:15-97]()

### Computing Noise from Privacy Budget

Conversely, you can determine the required noise multiplier to achieve a target privacy budget:

```
compute_noise_from_budget \
  --N=60000 \
  --batch_size=256 \
  --epsilon=2.92 \
  --epochs=60 \
  --delta=1e-5 \
  --min_noise=1e-6
```

This calculates the necessary noise multiplier to achieve the specified epsilon and delta values.

Sources: [tensorflow_privacy/privacy/analysis/compute_noise_from_budget.py:15-61](), [tensorflow_privacy/privacy/analysis/compute_noise_from_budget_lib.py:15-58]()

## Sample Privacy Report

Below is an example of a privacy report generated by the library:

```
DP-SGD performed over 10000 examples with 64 examples per iteration, noise
multiplier 2.0 for 5.0 epochs with microbatching, and at most 3 examples per
user.

This privacy guarantee protects the release of all model checkpoints in addition
to the final model.

Example-level DP with add-or-remove-one adjacency at delta = 1e-06 computed with
RDP accounting:
    Epsilon with each example occurring once per epoch:        13.376
    Epsilon assuming Poisson sampling (*):                      1.616

User-level DP with add-or-remove-one adjacency at delta = 1e-06 computed using
RDP accounting and group privacy:
    Epsilon with each example occurring once per epoch:        56.224
    Epsilon assuming Poisson sampling (*):                      6.425

(*) Poisson sampling is not usually done in training pipelines, but assuming
that the data was randomly shuffled, it is believed that the actual epsilon
should be closer to this value than the conservative assumption of an arbitrary
data order.
```

This report provides comprehensive privacy guarantees under different assumptions, allowing users to understand the privacy-utility tradeoff of their models.

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_test.py:219-241]()

## Table of Common Privacy Accounting Parameters

| Parameter | Description | Impact on Privacy |
|-----------|-------------|------------------|
| `noise_multiplier` | Ratio of noise stddev to l2 clip norm | Higher values → stronger privacy |
| `l2_norm_clip` | Maximum L2 norm of individual gradients | Lower values → stronger privacy |
| `batch_size` | Number of examples in each training batch | Smaller values → stronger privacy |
| `num_epochs` | Number of passes over the training data | Fewer epochs → stronger privacy |
| `delta` | Failure probability in (ε, δ)-DP | Typically set to 1/n or smaller |
| `max_examples_per_user` | Upper bound on examples from one user | Affects user-level privacy |

Sources: [tensorflow_privacy/privacy/analysis/compute_dp_sgd_privacy_lib.py:371-404]()

---

# Page: Model Training with Differential Privacy

# Model Training with Differential Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorflow_privacy/version.py](tensorflow_privacy/version.py)
- [tutorials/mnist_dpsgd_tutorial.py](tutorials/mnist_dpsgd_tutorial.py)
- [tutorials/mnist_dpsgd_tutorial_eager.py](tutorials/mnist_dpsgd_tutorial_eager.py)
- [tutorials/mnist_dpsgd_tutorial_keras.py](tutorials/mnist_dpsgd_tutorial_keras.py)
- [tutorials/mnist_dpsgd_tutorial_keras_model.py](tutorials/mnist_dpsgd_tutorial_keras_model.py)
- [tutorials/walkthrough/README.md](tutorials/walkthrough/README.md)

</details>



## Purpose and Scope

This document explains how to train machine learning models with differential privacy (DP) guarantees using TensorFlow Privacy. It covers the implementation details of differentially private training, key components involved, and practical usage. For privacy accounting mechanisms, see [Privacy Accounting](#2.3). For specific implementations of DP Keras models, see [DP Keras Models](#3.1).

## What is Differentially Private Training?

Differential Privacy provides mathematical guarantees that models trained on sensitive data learn general patterns without memorizing information about specific individuals. In the context of machine learning, DP training algorithms limit the influence of any single training example on the learned model parameters.

### Core Concept: DP-SGD

The primary method for training with differential privacy is Differentially Private Stochastic Gradient Descent (DP-SGD), which modifies traditional SGD with two key privacy-preserving operations:

1. **Gradient Clipping**: Limiting the sensitivity of gradients to any individual training example
2. **Noise Addition**: Adding calibrated random noise to the gradients before applying them

```mermaid
flowchart TD
    subgraph "DP-SGD Training Process"
        A["Training Data"] --> B["Batch Formation"]
        B --> C["Per-example Gradients"]
        C --> D["Clip Gradients by L2 Norm"]
        D --> E["Add Gaussian Noise"]
        E --> F["Average Noisy Gradients"]
        F --> G["Update Model Parameters"]
        G --> H["Compute Privacy Spent"]
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/walkthrough/README.md:151-187]()

## Implementation Approaches

TensorFlow Privacy offers multiple approaches to implement differentially private training:

### 1. Wrapping Standard Optimizers

Convert any TensorFlow optimizer into a differentially private variant by wrapping it with a DP optimizer class.

```mermaid
classDiagram
    class "tf.train.Optimizer" {
        +get_gradients()
        +apply_gradients()
    }
    
    class "DPOptimizerClass" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
        +_compute_gradients()
        +apply_gradients()
    }
    
    class "DPKerasSGDOptimizer" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
    }
    
    class "DPKerasAdamOptimizer" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
    }
    
    "tf.train.Optimizer" <|-- "DPOptimizerClass"
    "DPOptimizerClass" <|-- "DPKerasSGDOptimizer"
    "DPOptimizerClass" <|-- "DPKerasAdamOptimizer"
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/mnist_dpsgd_tutorial_keras.py:114-118]()

### 2. Using DP Keras Models

Use specialized DP model classes that have built-in privacy mechanisms.

```mermaid
classDiagram
    class "tf.keras.Model" {
        +fit()
        +train_step()
        +compile()
    }
    
    class "DPModel" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
        +train_step()
    }
    
    class "DPSequential" {
        +l2_norm_clip
        +noise_multiplier
        +num_microbatches
    }
    
    "tf.keras.Model" <|-- "DPModel"
    "DPModel" <|-- "DPSequential"
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras_model.py:113-118]()

## Key Components for DP Training

### Differentially Private Optimizers

The core of DP training functionality is implemented in DP optimizer classes that wrap standard TensorFlow optimizers. These classes implement gradient clipping and noise addition:

```mermaid
flowchart TD
    subgraph "TF-Privacy DP Optimizers"
        A["DPOptimizerClass"] --> B["DPGradientDescentGaussianOptimizer"]
        A --> C["DPAdamGaussianOptimizer"]
        A --> D["DPAdagradGaussianOptimizer"]
        
        E["Keras Optimizers"] --> F["DPKerasSGDOptimizer"]
        E --> G["DPKerasAdamOptimizer"]
        E --> H["DPKerasAdagradOptimizer"]
    end
    
    I["Original TensorFlow/Keras Optimizers"] --> A
    I --> E
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/mnist_dpsgd_tutorial_keras.py:114-118]()

### DP Training Parameters

When training with differential privacy, several key parameters control the privacy-utility tradeoff:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `l2_norm_clip` | Maximum L2 norm of per-example gradients | Lower values provide stronger privacy but may reduce utility |
| `noise_multiplier` | Amount of noise added to clipped gradients | Higher values provide stronger privacy but may reduce utility |
| `num_microbatches` | Number of splits per batch for gradient computation | Higher values (closer to batch size) improve utility but slow down training |
| `learning_rate` | Step size for gradient updates | May need adjustment compared to non-private training |

Sources: [tutorials/mnist_dpsgd_tutorial.py:30-38](), [tutorials/mnist_dpsgd_tutorial_keras.py:29-36]()

## DP Training Workflow

The workflow for training a model with differential privacy involves several specific steps:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Model (Keras/TF)"
    participant DPOptimizer as "DP Optimizer"
    participant PrivacyAccounting as "Privacy Accounting"
    
    User->>Model: Create model architecture
    User->>DPOptimizer: Create DP optimizer with privacy parameters<br>(l2_norm_clip, noise_multiplier, num_microbatches)
    User->>Model: Compile model with DP optimizer
    
    loop For each epoch
        Model->>DPOptimizer: Process batches with DP-SGD
        DPOptimizer->>DPOptimizer: Compute per-example gradients
        DPOptimizer->>DPOptimizer: Clip gradients
        DPOptimizer->>DPOptimizer: Add noise to gradients
        DPOptimizer->>Model: Apply noisy gradients
    end
    
    User->>PrivacyAccounting: Compute privacy guarantee (epsilon)
    PrivacyAccounting->>User: Return privacy budget spent
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:104-130](), [tutorials/mnist_dpsgd_tutorial_keras.py:130-140]()

## Implementation Methods

### Method 1: Using DP-SGD with TensorFlow Estimators

This approach wraps an existing TensorFlow optimizer with a DP version:

1. Define your model as usual
2. Create a vector loss (to enable per-example gradient computation)
3. Wrap your optimizer with a DP optimizer
4. Train the model and compute privacy metrics

Key code patterns:

```python
# 1. Define vector loss
vector_loss = tf.nn.sparse_softmax_cross_entropy_with_logits(
    labels=labels, logits=logits)

# 2. Create DP optimizer
optimizer = dp_optimizer.DPGradientDescentGaussianOptimizer(
    l2_norm_clip=l2_norm_clip,
    noise_multiplier=noise_multiplier,
    num_microbatches=num_microbatches,
    learning_rate=learning_rate)

# 3. Minimize vector loss
train_op = optimizer.minimize(loss=vector_loss)
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:50-67]()

### Method 2: Using DP Keras Optimizers

This approach integrates with the Keras API for a more familiar workflow:

1. Build your Keras model as usual
2. Create a DP Keras optimizer
3. Use a vector loss with `reduction=tf.losses.Reduction.NONE`
4. Train with standard Keras methods

Key code patterns:

```python
# 1. Create DP Keras optimizer
optimizer = DPKerasSGDOptimizer(
    l2_norm_clip=l2_norm_clip,
    noise_multiplier=noise_multiplier,
    num_microbatches=num_microbatches,
    learning_rate=learning_rate)

# 2. Use unreduced loss function
loss = tf.keras.losses.CategoricalCrossentropy(
    from_logits=True, reduction=tf.losses.Reduction.NONE)

# 3. Compile and train as usual
model.compile(optimizer=optimizer, loss=loss, metrics=['accuracy'])
model.fit(...)
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras.py:114-135]()

### Method 3: Using DP Keras Models

This approach uses specialized Keras model classes with built-in DP training:

1. Define your layers as usual
2. Create a `DPSequential` model instead of `tf.keras.Sequential`
3. Configure privacy parameters in the model
4. Use standard optimizers and compile/fit as usual

Key code patterns:

```python
# 1. Define layers
layers = [
    tf.keras.layers.Dense(64, activation='relu'),
    tf.keras.layers.Dense(10)
]

# 2. Create DP Sequential model with privacy parameters
model = DPSequential(
    l2_norm_clip=l2_norm_clip,
    noise_multiplier=noise_multiplier,
    num_microbatches=num_microbatches,
    layers=layers
)

# 3. Compile and train normally with standard optimizer
optimizer = tf.keras.optimizers.SGD(learning_rate=learning_rate)
model.compile(optimizer=optimizer, loss=loss, metrics=['accuracy'])
model.fit(...)
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras_model.py:96-134]()

## Computing Privacy Guarantees

After training with differential privacy, it's important to compute the privacy guarantees achieved:

```python
# Calculate key parameters
noise_multiplier = FLAGS.noise_multiplier
sampling_probability = FLAGS.batch_size / dataset_size
steps = FLAGS.epochs * dataset_size // FLAGS.batch_size

# Use the privacy accountant to compute epsilon
accountant = dp_accounting.rdp.RdpAccountant(orders)
event = dp_accounting.SelfComposedDpEvent(
    dp_accounting.PoissonSampledDpEvent(
        sampling_probability,
        dp_accounting.GaussianDpEvent(noise_multiplier)), 
    steps)
accountant.compose(event)
epsilon = accountant.get_epsilon(target_delta=1e-5)
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras.py:42-58](), [tutorials/mnist_dpsgd_tutorial_eager.py:42-58]()

## Parameter Tuning Guidelines

Finding optimal parameters for DP training involves balancing privacy, utility, and computational efficiency:

| Parameter | Starting Point | Adjustment Strategy |
|-----------|----------------|---------------------|
| `l2_norm_clip` | 1.0 | Increase if model underfits; decrease if privacy budget is too high |
| `noise_multiplier` | 1.0 | Higher values for stronger privacy; lower for better utility |
| `num_microbatches` | Equal to batch size | Decrease for faster training; increase for better privacy-utility tradeoff |
| `learning_rate` | 0.15 | Often needs to be higher than non-private training |
| `batch_size` | 256 | Larger batches improve utility but affect privacy accounting |

Sources: [tutorials/mnist_dpsgd_tutorial.py:30-38](), [tutorials/walkthrough/README.md:289-297]()

## Complete DP Training Examples

The repository contains several complete examples showing DP training in action:

1. **DP-SGD with TF Estimators**:
   - [tutorials/mnist_dpsgd_tutorial.py:93-131]()

2. **DP-SGD with Keras Optimizer**:
   - [tutorials/mnist_dpsgd_tutorial_keras.py:87-142]()

3. **DP Training with DP Keras Model**:
   - [tutorials/mnist_dpsgd_tutorial_keras_model.py:87-141]()

4. **DP-SGD with TF Eager Mode**:
   - [tutorials/mnist_dpsgd_tutorial_eager.py:61-144]()

Each implementation follows the general DP training pattern while demonstrating different API approaches available in TensorFlow Privacy.

---

# Page: DP Keras Models

# DP Keras Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/estimators/BUILD](tensorflow_privacy/privacy/estimators/BUILD)
- [tensorflow_privacy/privacy/estimators/v1/BUILD](tensorflow_privacy/privacy/estimators/v1/BUILD)
- [tensorflow_privacy/privacy/fast_gradient_clipping/BUILD](tensorflow_privacy/privacy/fast_gradient_clipping/BUILD)
- [tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py](tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/common_manip_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/common_manip_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py](tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils_test.py)
- [tensorflow_privacy/privacy/keras_models/BUILD](tensorflow_privacy/privacy/keras_models/BUILD)
- [tensorflow_privacy/privacy/keras_models/dp_keras_model.py](tensorflow_privacy/privacy/keras_models/dp_keras_model.py)
- [tensorflow_privacy/privacy/keras_models/dp_keras_model_test.py](tensorflow_privacy/privacy/keras_models/dp_keras_model_test.py)
- [tensorflow_privacy/privacy/privacy_tests/BUILD](tensorflow_privacy/privacy/privacy_tests/BUILD)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD)
- [tutorials/walkthrough/BUILD](tutorials/walkthrough/BUILD)

</details>



## Purpose and Scope

DP Keras Models provide differentially private versions of standard Keras models (`tf.keras.Model` and `tf.keras.Sequential`) in TensorFlow Privacy. These classes implement differentially private stochastic gradient descent (DP-SGD) directly in the model's training loop, which eliminates the need for separate DP optimizers. For information about DP Optimizers, see [DP Optimizers](#2.2).

The primary classes are `DPModel` and `DPSequential`, which extend the standard Keras model classes with built-in differential privacy mechanisms. These models incorporate advanced features such as fast gradient clipping, microbatching, and support for sparsity preserving noise.

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:14-453]()

## Overview of DP Keras Models

DP Keras Models are created through the `make_dp_model_class` function, which takes a standard Keras model class and returns a differentially private version that implements DP-SGD. The library provides two pre-defined DP model classes:

- `DPModel`: A differentially private version of `tf.keras.Model`
- `DPSequential`: A differentially private version of `tf.keras.Sequential`

These models override the `train_step` method to implement differential privacy through gradient clipping and noise addition.

```mermaid
graph TD
    subgraph "TensorFlow Privacy Model Architecture"
        KerasModels["Keras Models"] --> DPModel["DPModel"]
        KerasModels --> DPSequential["DPSequential"]
        
        DPModel --> FastClip["Fast Gradient Clipping"]
        DPSequential --> FastClip
        
        FastClip --> LayerRegistry["Layer Registry"]
        
        DPModel --> SparsityPreserving["Sparsity Preserving Noise"]
        DPSequential --> SparsityPreserving
        
        DPModel --> CoreDP["Core DP Components"]
        DPSequential --> CoreDP
        
        subgraph "Core DP Components"
            GaussianQuery["Gaussian Sum Query"]
            ClipGrads["Gradient Clipping"]
            NoiseUtils["Noise Utilities"]
        end
    end
    
    class DPModel,DPSequential,FastClip,LayerRegistry highlight
```

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:451-452](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:46-448]()

## Key Components and Implementation

The implementation of DP Keras Models revolves around several key components:

1. **`make_dp_model_class` function**: Creates a DP version of a Keras model class
2. **DP Model classes**: `DPModel` and `DPSequential` 
3. **Fast gradient clipping mechanism**: For efficient per-example gradient computation
4. **Layer registry system**: Allows specialized gradient computations for different layer types
5. **Noise addition utilities**: For adding calibrated Gaussian noise to gradients
6. **Sparsity preservation**: Optional feature to maintain gradient sparsity structure

```mermaid
classDiagram
    class tf.keras.Model {
        +train_step(data)
    }
    
    class tf.keras.Sequential {
        +train_step(data)
    }
    
    class make_dp_model_class {
        <<function>>
        +create DP version of model class
    }
    
    class DPModelClass {
        +l2_norm_clip: float
        +noise_multiplier: float
        +num_microbatches: int
        +layer_registry: LayerRegistry
        +train_step(data)
        -_process_per_example_grads(grads)
        -_reduce_per_example_grads(grads)
        -_compute_per_example_grads(data)
    }
    
    class DPModel {
        +train_step(data)
    }
    
    class DPSequential {
        +train_step(data)
    }
    
    class SparsityPreservingDPSGDConfig {
        +sparse_selection_privacy_budget_fraction: float
        +sparse_selection_threshold: int
        +sparse_selection_layer_registry: LayerRegistry
    }
    
    tf.keras.Model <|-- DPModel
    tf.keras.Sequential <|-- DPSequential
    make_dp_model_class --> DPModelClass
    DPModelClass <|-- DPModel
    DPModelClass <|-- DPSequential
    DPModelClass --> SparsityPreservingDPSGDConfig: uses
    
    note for make_dp_model_class "Factory function to create DP model classes"
    note for DPModelClass "Internal class created by make_dp_model_class"
```

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:32-43](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:46-448](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:451-452]()

## How DP Keras Models Work

The core of DP Keras Models is the modified `train_step` method, which implements DP-SGD by:

1. Computing per-example gradients (or per-microbatch gradients when microbatching is used)
2. Clipping these gradients to bound their L2 norm
3. Adding calibrated Gaussian noise to the aggregated gradients
4. Applying the privatized gradients using a standard optimizer

The implementation supports two approaches for gradient computation:

1. **Fast gradient clipping**: Uses a specialized algorithm that computes gradient norms efficiently without materializing per-example gradients
2. **Standard microbatching**: Explicitly computes per-microbatch gradients when fast clipping is not available

```mermaid
flowchart TD
    Start["Start train_step"] --> CheckLayers["Check if all trainable layers are in registry"]
    
    CheckLayers -->|"Yes (Fast Path)"| FastPath["Use fast gradient clipping algorithm"]
    CheckLayers -->|"No (Standard Path)"| RegularPath["Use standard microbatching approach"]
    
    FastPath --> ForwardPass["Model forward pass with layer registry"]
    ForwardPass --> ComputeGradNorms["Compute gradient norms using layer registry"]
    ComputeGradNorms --> ClipWeights["Compute clipping weights"]
    ClipWeights --> WeightedLoss["Compute weighted loss"]
    WeightedLoss --> ClippedGrads["Get clipped gradients"]
    
    RegularPath --> MicrobatchData["Split data into microbatches"]
    MicrobatchData --> PEG["Compute per-example/microbatch gradients"]
    PEG --> ClipGradients["Clip gradients to l2_norm_clip"]
    
    ClippedGrads --> CheckSparse["Check for sparse gradients"]
    ClipGradients --> CheckSparse
    
    CheckSparse -->|"Sparse gradients"| SparseNoise["Add sparsity preserving noise"]
    CheckSparse -->|"Dense gradients"| AddNoise["Add Gaussian noise"]
    
    SparseNoise --> ApplyGrads["Apply gradients to model"]
    AddNoise --> ApplyGrads
    
    ApplyGrads --> End["End train_step"]
```

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:269-446](), [tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:214-326]()

## Differential Privacy Configuration

DP Keras Models require several key parameters to configure the privacy guarantees:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `l2_norm_clip` | Maximum L2 norm for gradient clipping | Lower values provide stronger privacy but may reduce utility |
| `noise_multiplier` | Ratio of noise standard deviation to clipping norm | Higher values provide stronger privacy but reduce utility |
| `num_microbatches` | Number of microbatches to use | Can improve privacy vs. utility tradeoff |
| `use_xla` | Whether to use XLA compilation | Can improve performance |
| `layer_registry` | Registry of layer types for fast clipping | Enables faster training with privacy |

Optional sparsity preservation configuration:

```python
sparsity_preserving_dpsgd_config = SparsityPreservingDPSGDConfig(
    sparse_selection_privacy_budget_fraction=0.1,
    sparse_selection_threshold=100,
    sparse_selection_layer_registry=layer_registry
)
```

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:120-149](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:32-43]()

## Fast Gradient Clipping

The fast gradient clipping algorithm is a key optimization in DP Keras Models that allows efficient computation of per-example gradient norms without materializing the full per-example gradients. This is done through a layer registry system that provides specialized gradient computation for different layer types.

```mermaid
sequenceDiagram
    participant Model as DPModel
    participant Clip as ClipGrads
    participant Registry as LayerRegistry
    participant Utils as GradientClippingUtils
    
    Model->>Utils: model_forward_backward_pass()
    Utils->>Registry: Call registry functions for each layer
    Registry-->>Utils: Return RegistryGeneratorFunctionOutput
    Utils-->>Model: layer_grad_vars, registry_fn_outputs
    
    Model->>Clip: compute_clipped_gradients_and_outputs()
    Clip->>Clip: _compute_gradient_norms_internal()
    Clip->>Clip: compute_clip_weights()
    Clip-->>Model: clipped_grads
    
    Model->>Model: Add noise to clipped_grads
    Model->>Model: optimizer.apply_gradients(grads)
```

### Layer Registry System

The layer registry is a core component that enables fast gradient clipping. It maintains a mapping from layer types to specialized functions that can efficiently compute per-example gradient norms:

```mermaid
classDiagram
    class LayerRegistry {
        -_layer_class_dict: dict
        -_registry: dict
        +is_elem(layer_instance): bool
        +lookup(layer_instance): RegistryFunction
        +insert(layer_class, layer_registry_function): void
    }
    
    class RegistryFunction {
        <<function>>
        +compute(layer, args, kwargs, tape, num_microbatches): tuple
    }
    
    class make_default_layer_registry {
        <<function>>
        +returns LayerRegistry with default registrations
    }
    
    LayerRegistry o-- RegistryFunction: contains
    make_default_layer_registry --> LayerRegistry: creates
    
    note for RegistryFunction "Returns (vars, outputs, sqr_norm_fn)"
```

Sources: [tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py:63-99](), [tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:35-190](), [tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils.py:51-121]()

## Noise Addition Process

After clipping, the gradients are noised to ensure differential privacy. The noise addition process:

1. Determines the appropriate scale of noise based on the clipping norm and noise multiplier
2. Adds Gaussian noise to dense gradients
3. For sparse gradients (when using sparsity preservation), uses special techniques to maintain sparsity structure

```mermaid
flowchart TD
    subgraph "Noise Addition Process"
        ClippedGrads["Clipped Gradients"] --> CheckSparsity["Check if gradient is sparse"]
        
        CheckSparsity -->|"Dense Gradient"| DenseNoise["Add Gaussian noise directly"]
        CheckSparsity -->|"Sparse Gradient"| SparseConfig["Use Sparsity Preserving Noise Config"]
        
        SparseConfig --> PartitionSelection["Private partition selection"]
        PartitionSelection --> SparsityNoise["Add noise to selected partitions"]
        
        DenseNoise --> FinalGrads["Noised Gradients"]
        SparsityNoise --> FinalGrads
    end
```

Sources: [tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils.py:88-184](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:361-394]()

## Usage Example

Using DP Keras Models is similar to using standard Keras models, with the addition of privacy-related parameters:

```python
# Create a DP sequential model
model = DPSequential(
    l2_norm_clip=1.0,
    noise_multiplier=0.5,
    num_microbatches=4,
    layer_registry=layer_registry.make_default_layer_registry(),
    layers=[
        tf.keras.layers.InputLayer(input_shape=(784,)),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.Dense(10)
    ]
)

# Use a standard (non-DP) optimizer
optimizer = tf.keras.optimizers.SGD(learning_rate=0.01)

# Use a standard loss
loss = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True)

# Compile and fit as normal
model.compile(optimizer=optimizer, loss=loss, metrics=['accuracy'])
model.fit(train_data, train_labels, epochs=10, batch_size=200)
```

For a functional API approach, use `DPModel`:

```python
inputs = tf.keras.Input(shape=(784,))
x = tf.keras.layers.Dense(64, activation='relu')(inputs)
outputs = tf.keras.layers.Dense(10)(x)

model = DPModel(
    l2_norm_clip=1.0,
    noise_multiplier=0.5,
    num_microbatches=4,
    layer_registry=layer_registry.make_default_layer_registry(),
    inputs=inputs, 
    outputs=outputs
)
```

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:93-114](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:150-152]()

## Integration with TensorFlow Privacy

DP Keras Models integrate with other TensorFlow Privacy components to provide a complete solution for training models with differential privacy:

```mermaid
graph TD
    subgraph "TensorFlow Privacy Integration"
        DPModels["DP Keras Models"]
        DPOpt["DP Optimizers"]
        PrivAccount["Privacy Accounting"]
        FastClip["Fast Gradient Clipping"]
        LayerReg["Layer Registry"]
        
        DPModels -->|"Alternative to"| DPOpt
        DPModels -->|"Uses"| FastClip
        FastClip -->|"Uses"| LayerReg
        DPModels -->|"Manual accounting with"| PrivAccount
        
        MIAttack["Membership Inference Attack"]
        DPModels -->|"Can be tested with"| MIAttack
    end
```

### Key Distinctions from DP Optimizers

While [DP Optimizers](#2.2) wrap standard optimizers to provide differential privacy, DP Keras Models integrate privacy directly into the model's training loop. This approach:

1. Avoids the need for a separate DP optimizer
2. Enables optimizations like fast gradient clipping
3. Provides more flexibility for advanced features like sparsity preservation

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:14-29]()

## Limitations and Considerations

When using DP Keras Models, be aware of these considerations:

1. **Layer Compatibility**: Fast gradient clipping requires all trainable layers to be registered in the layer registry
2. **Performance Trade-offs**: Differential privacy typically reduces model performance compared to non-private training
3. **Privacy Accounting**: DP Keras Models do not automatically track privacy budget - manual accounting is needed
4. **Custom Losses**: Layer-level losses created using the `layer.add_loss()` API do not have privacy guarantees
5. **Model Layout**: The model must have an internal compute graph (this is true for Sequential and Functional API models)

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:85-86](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:172-182](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:420-423]()

## Technical Implementation Notes

### Gradient Clipping Process

The gradient clipping process is a key component of DP-SGD. The implementation in DP Keras Models:

1. Computes the L2 norm of each per-example gradient
2. Determines scaling factors to clip gradients to the specified `l2_norm_clip` value
3. Applies these scaling factors to create clipped gradients

This is implemented in two ways:
- Fast gradient clipping (when layer registry supports all trainable layers)
- Standard microbatching approach (as a fallback)

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:197-205](), [tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:189-211]()

### Microbatching Implementation

Microbatching divides each batch into smaller units, which can improve the privacy-utility tradeoff:

```mermaid
graph TD
    Batch["Full Batch [batch_size, ...]"] --> ReshapeFn["maybe_add_microbatch_axis"]
    ReshapeFn --> Microbatches["Microbatches [num_microbatches, batch_size/num_microbatches, ...]"]
    Microbatches --> ComputeGrads["Compute gradients per microbatch"]
    ComputeGrads --> ClipGrads["Clip each microbatch gradient"]
    ClipGrads --> AggregrateGrads["Average clipped gradients"]
    AggregrateGrads --> AddNoise["Add calibrated noise"]
```

Sources: [tensorflow_privacy/privacy/fast_gradient_clipping/common_manip_utils.py:22-48](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:402-416]()

### Sparsity Preservation

For models with sparse gradients, DP Keras Models optionally support sparsity-preserving noise addition:

1. Privately selects which gradient indices to preserve
2. Adds noise only to the selected indices
3. Maintains the sparse structure of the gradients for efficiency

This is configured using the `SparsityPreservingDPSGDConfig` class.

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:32-43](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:351-393]()

## Summary

DP Keras Models provide a powerful way to train models with differential privacy guarantees directly integrated into the Keras model classes. By implementing DP-SGD in the model's training loop, they enable efficient training with privacy, including optimizations like fast gradient clipping and support for advanced features like sparsity preservation.

The key advantages of this approach include:
1. Simplified API - no need for a separate DP optimizer
2. Performance optimizations through fast gradient clipping
3. Support for advanced features like sparsity preservation
4. Seamless integration with the Keras workflow

For additional information on related components, see:
- [DP Optimizers](#2.2) - Alternative approach using optimizer wrappers
- [Fast Gradient Clipping](#3.2) - Details on the clipping optimization
- [Sparsity Preserving Noise](#3.3) - More information on preserving gradient sparsity

Sources: [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:14-29](), [tensorflow_privacy/privacy/keras_models/dp_keras_model.py:48-118]()

---

# Page: Fast Gradient Clipping

# Fast Gradient Clipping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/fast_gradient_clipping/BUILD](tensorflow_privacy/privacy/fast_gradient_clipping/BUILD)
- [tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py](tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/common_manip_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/common_manip_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/common_test_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/common_test_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py](tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/noise_utils_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/BUILD](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/BUILD)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense_tpu_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense_tpu_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_dense.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_dense.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_dense_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_dense_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_dense_tpu_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_dense_tpu_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_utils.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_utils.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_utils_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/einsum_utils_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding_tpu_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding_tpu_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization_tpu_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization_tpu_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/nlp_on_device_embedding.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/nlp_on_device_embedding.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/nlp_on_device_embedding_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/nlp_on_device_embedding_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/nlp_on_device_embedding_tpu_test.py](tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/nlp_on_device_embedding_tpu_test.py)
- [tensorflow_privacy/privacy/fast_gradient_clipping/type_aliases.py](tensorflow_privacy/privacy/fast_gradient_clipping/type_aliases.py)
- [tensorflow_privacy/privacy/keras_models/dp_keras_model.py](tensorflow_privacy/privacy/keras_models/dp_keras_model.py)
- [tensorflow_privacy/privacy/keras_models/dp_keras_model_test.py](tensorflow_privacy/privacy/keras_models/dp_keras_model_test.py)

</details>



Fast Gradient Clipping is an efficient technique for computing per-example gradient norms in the context of differentially private training, particularly for DP-SGD (Differentially Private Stochastic Gradient Descent). This approach leverages mathematical properties of neural network layers to calculate gradient norms without explicitly computing per-example gradients, which significantly improves computational efficiency during privacy-preserving training.

For information about general DP-SGD optimization, see [DP Optimizers](#2.2). For information about how this integrates with Keras models, see [DP Keras Models](#3.1).

## Overview and Purpose

Fast Gradient Clipping addresses a performance bottleneck in differentially private training: the need to compute and clip per-example gradients. Traditional approaches require explicitly computing gradients for each example, which is computationally expensive. Fast Gradient Clipping uses layer-specific mathematical properties to efficiently compute gradient norms, enabling faster training while maintaining the same privacy guarantees.

The technique implements a variant of the approach described in the paper [Differentially Private Learning with Adaptive Clipping](https://arxiv.org/pdf/2009.03106.pdf).

```mermaid
flowchart TD
    subgraph "Traditional DP-SGD"
        A1["Forward Pass"] --> B1["Compute Per-example Gradients"]
        B1 --> C1["Compute Gradient Norms"]
        C1 --> D1["Clip Gradients"]
        D1 --> E1["Add Noise"]
        E1 --> F1["Apply Gradients"]
    end
    
    subgraph "Fast Gradient Clipping"
        A2["Forward Pass"] --> B2["Layer-specific Operations"]
        B2 --> C2["Efficiently Compute Gradient Norms"]
        C2 --> D2["Compute Clip Weights"]
        D2 --> E2["Apply Weighted Loss"]
        E2 --> F2["Add Noise"]
        F2 --> G2["Apply Gradients"]
    end
    
    style A1 fill:#f9f9f9,stroke:#333
    style A2 fill:#f9f9f9,stroke:#333
```

Sources:
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:13-22](). 
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:288-316]().

## Core Components

Fast Gradient Clipping in TensorFlow Privacy consists of several interconnected components:

```mermaid
classDiagram
    class LayerRegistry {
        <<container>>
        -_layer_class_dict: dict
        -_registry: dict
        +is_elem(layer_instance)
        +lookup(layer_instance)
        +insert(layer_class, registry_function)
    }
    
    class RegistryFunction {
        <<interface>>
        +layer_computation(layer_instance, input_args, input_kwargs, tape, num_microbatches)
    }
    
    class ClipGrads {
        +compute_gradient_norms()
        +compute_clip_weights()
        +compute_clipped_gradients_and_outputs()
    }
    
    class GradientClippingUtils {
        +model_forward_backward_pass()
        +get_registry_generator_fn()
        +all_trainable_layers_are_registered()
    }
    
    class DPModel {
        +train_step()
        -_enable_fast_peg_computation
        +l2_norm_clip
        +noise_multiplier
    }
    
    LayerRegistry --> RegistryFunction : contains
    ClipGrads --> LayerRegistry : uses
    ClipGrads --> GradientClippingUtils : uses
    DPModel --> ClipGrads : uses
    
    note for LayerRegistry "Maps layer types to registry functions"
    note for RegistryFunction "Layer-specific efficient gradient computation"
    note for ClipGrads "Core clipping operations"
    note for GradientClippingUtils "Helper functions for traversing model"
    note for DPModel "Integrates fast clipping in training"
```

Sources:
[tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py:63-89]().
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:34-84]().
[tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils.py:51-121]().
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:30-446]().

### Layer Registry

The Layer Registry maps layer types (like `Dense`, `Embedding`, etc.) to specialized functions that efficiently compute gradient norms for those specific layer types. This registry is the foundation that enables Fast Gradient Clipping.

```python
# Creating and using a layer registry
registry = layer_registry.make_default_layer_registry()
model = dp_keras_model.DPSequential(
    l2_norm_clip=1.0,
    noise_multiplier=0.5,
    layer_registry=registry,
    layers=[...]
)
```

The default registry supports common layer types including:
- Dense layers
- Embedding layers
- Additional specialized layers like LayerNormalization

Sources:
[tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py:63-89]().
[tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py:95-99]().

### Registry Functions

Each registry function implements a layer-specific algorithm for efficiently computing gradient norms. These functions leverage mathematical properties of the layer to avoid explicitly computing per-example gradients.

For example, the Dense layer registry function uses the approach from [Per-Sample Gradient Clipping](https://arxiv.org/abs/1510.01799) to efficiently compute gradient norms:

```python
def sqr_norm_fn(base_vars_grads):
    return einsum_utils.compute_fast_einsum_squared_gradient_norm(
        "...b,bc->...c",
        input_args[0],
        base_vars_grads,
        "c" if layer_instance.use_bias else None,
        num_microbatches,
    )
```

Sources:
[tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense.py:23-85]().
[tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding.py:23-83]().
[tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization.py:23-91]().

### Gradient Clipping Utilities

The core clipping functions leverage the layer registry to efficiently compute and apply gradient clipping:

1. `compute_gradient_norms`: Computes per-example gradient norms
2. `compute_clip_weights`: Derives clipping weights from gradient norms
3. `compute_clipped_gradients_and_outputs`: Produces clipped gradients

```mermaid
flowchart TD
    A["compute_clipped_gradients_and_outputs"] --> B["_compute_gradient_norms_internal"]
    B --> C["compute_clip_weights"]
    C --> D["Reweight Loss with clip_weights"]
    D --> E["Compute Gradient of Reweighted Loss"]
    
    subgraph "_compute_gradient_norms_internal"
        B1["For each layer in registry_fn_outputs_list"] --> B2["Call layer_sqr_norm_fn"]
        B2 --> B3["Stack squared norms"]
        B3 --> B4["Compute final gradient norms"]
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
```

Sources:
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:112-172]().
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:189-212]().
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:214-326]().

## Integration with DP-SGD Training

Fast Gradient Clipping integrates with the DP-SGD training process through the `DPModel` and `DPSequential` classes, which are DP-enabled variants of the standard Keras model classes.

The training process uses Fast Gradient Clipping when:
1. A layer registry is provided
2. All trainable layers in the model are registered in the layer registry
3. The model has an internal compute graph (e.g., is a `Sequential` or `Functional` model)

When these conditions are met, the `train_step` method uses Fast Gradient Clipping to efficiently compute and apply gradient clipping.

```python
# In DPModel.train_step
if self._enable_fast_peg_computation:
    # Use Fast Gradient Clipping
    clipped_grads, y_pred, clipping_loss = clip_grads.compute_clipped_gradients_and_outputs(...)
else:
    # Fall back to traditional approach
    clipped_grads = tf.vectorized_map(self._compute_per_example_grads, microbatched_data)
```

Sources:
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:172-182]().
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:296-316]().
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:332-344]().

## Detailed Workflow

The following diagram illustrates the workflow of Fast Gradient Clipping during a training step:

```mermaid
sequenceDiagram
    participant U as User
    participant DPM as DPModel
    participant CGO as clip_grads.compute_clipped_gradients_and_outputs
    participant TF as TensorFlow
    
    U->>DPM: fit(training_data)
    DPM->>DPM: train_step(data)
    
    alt Fast Gradient Clipping Enabled
        DPM->>TF: GradientTape(persistent=True)
        DPM->>TF: model_forward_backward_pass
        TF-->>DPM: layer_grad_vars, registry_fn_outputs_list
        
        DPM->>CGO: compute_clipped_gradients_and_outputs(...)
        CGO->>CGO: _compute_gradient_norms_internal
        CGO->>CGO: compute_clip_weights
        CGO->>TF: GradientTape() as tape
        CGO->>TF: y_pred = input_model(x_batch)
        CGO->>TF: clipping_loss_value = clipping_loss(...)
        CGO->>TF: clipped_grads = tape.gradient(...)
        CGO-->>DPM: clipped_grads, y_pred, clipping_loss_value
        
        DPM->>DPM: Add noise to clipped_grads
    else Traditional Approach
        DPM->>DPM: reshape_fn(data)
        DPM->>TF: tf.vectorized_map(_compute_per_example_grads, microbatched_data)
        TF-->>DPM: clipped_grads
        DPM->>DPM: _reduce_per_example_grads(clipped_grads)
    end
    
    DPM->>TF: optimizer.apply_gradients(grads)
    DPM-->>U: output_metrics
```

Sources:
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:269-446]().
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:214-326]().

## Performance Benefits

Fast Gradient Clipping provides significant performance improvements over the traditional approach of explicitly computing per-example gradients. The technique:

1. Avoids the need to compute per-example gradients explicitly
2. Utilizes layer-specific mathematical properties for efficient computation
3. Works particularly well with large batch sizes and complex models

The performance gain is most noticeable for models with many parameters and when training on large datasets.

Sources:
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:288-316]().

## Usage Example

Here's how to enable Fast Gradient Clipping in a differentially private model:

```python
import tensorflow as tf
from tensorflow_privacy.privacy.keras_models import dp_keras_model
from tensorflow_privacy.privacy.fast_gradient_clipping import layer_registry

# Create a layer registry
registry = layer_registry.make_default_layer_registry()

# Create a DP model with Fast Gradient Clipping
model = dp_keras_model.DPSequential(
    l2_norm_clip=1.0,
    noise_multiplier=0.5,
    layer_registry=registry,  # Enables Fast Gradient Clipping
    layers=[
        tf.keras.layers.InputLayer(input_shape=(28, 28, 1)),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(128, activation='relu'),
        tf.keras.layers.Dense(10)
    ]
)

# Compile the model with a standard optimizer and loss
model.compile(
    optimizer=tf.keras.optimizers.SGD(learning_rate=0.01),
    loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
    metrics=['accuracy']
)

# Train the model as usual
model.fit(train_data, train_labels, epochs=5, batch_size=32)
```

Fast Gradient Clipping is automatically used during training because all trainable layers (Dense) are supported by the default layer registry.

Sources:
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:46-446]().
[tensorflow_privacy/privacy/fast_gradient_clipping/layer_registry.py:95-99]().

## Limitations and Requirements

To use Fast Gradient Clipping effectively:

1. All trainable layers must be registered in the layer registry
   - The default registry supports: Dense, Embedding
   - Custom layers require custom registry functions

2. The model must have an internal compute graph
   - Works with `Sequential` and `Functional` models
   - Doesn't work with subclassed models that don't expose their internal graph

3. Loss functions must be reducible (not using reduction='none')
   - The technique works with standard loss reduction strategies ('sum' and 'mean')

If these requirements aren't met, the system falls back to the standard approach of computing per-example gradients explicitly.

Sources:
[tensorflow_privacy/privacy/keras_models/dp_keras_model.py:172-182]().
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:275-282]().
[tensorflow_privacy/privacy/fast_gradient_clipping/gradient_clipping_utils.py:167-190]().

## Technical Implementation Details

### Layer-specific Gradient Norm Computation

Each layer type requires a specialized approach for efficiently computing gradient norms. For example:

**Dense layers**: Uses the relationship between input activations and gradient norms based on the paper [Per-Sample Gradient Clipping](https://arxiv.org/abs/1510.01799).

**Embedding layers**: Leverages the sparse nature of embedding lookups to efficiently compute gradient norms.

**LayerNormalization layers**: Implements a custom approach to handle the normalization operations.

Each registry function returns:
1. Base variables to be watched by the gradient tape
2. Layer outputs
3. A function that computes squared gradient norms from gradients of the base variables

Sources:
[tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/dense.py:23-85]().
[tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/embedding.py:23-83]().
[tensorflow_privacy/privacy/fast_gradient_clipping/registry_functions/layer_normalization.py:23-91]().

### Gradient Clipping via Loss Reweighting

Rather than explicitly clipping gradients, Fast Gradient Clipping uses a clever approach:

1. Compute per-example gradient norms efficiently
2. Derive clip weights from these norms
3. Create a weighted loss where each example's contribution is weighted by its clip weight
4. Compute gradients of this weighted loss

This approach produces the same result as explicitly clipping each per-example gradient, but is much more computationally efficient.

```mermaid
flowchart TD
    A["Input: Model, Data, l2_norm_clip"] --> B["Forward Pass"]
    B --> C["Compute Gradient Norms (Efficiently)"]
    C --> D["Compute Clip Weights: min(1, l2_norm_clip/gradient_norm)"]
    D --> E["Reweight Loss with Clip Weights"]
    E --> F["Compute Gradient of Reweighted Loss"]
    F --> G["Output: Clipped Gradients"]
    
    style A fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

Sources:
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:189-212]().
[tensorflow_privacy/privacy/fast_gradient_clipping/clip_grads.py:214-326]().

## Conclusion

Fast Gradient Clipping significantly improves the efficiency of differentially private training by leveraging mathematical properties of neural network layers to compute gradient norms without explicitly computing per-example gradients. This technique makes DP-SGD more computationally feasible for larger models and datasets.

To use Fast Gradient Clipping, simply provide a layer registry when creating a DP model, and ensure that all trainable layers in your model are supported by the registry. The system will automatically use Fast Gradient Clipping when appropriate, falling back to the standard approach when necessary.

---

# Page: Sparsity Preserving Noise

# Sparsity Preserving Noise

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/sparsity_preserving_noise/BUILD](tensorflow_privacy/privacy/sparsity_preserving_noise/BUILD)
- [tensorflow_privacy/privacy/sparsity_preserving_noise/layer_registry.py](tensorflow_privacy/privacy/sparsity_preserving_noise/layer_registry.py)
- [tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/BUILD](tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/BUILD)
- [tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/embedding.py](tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/embedding.py)
- [tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/embedding_test.py](tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/embedding_test.py)
- [tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py](tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py)
- [tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils_test.py](tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils_test.py)
- [tensorflow_privacy/privacy/sparsity_preserving_noise/type_aliases.py](tensorflow_privacy/privacy/sparsity_preserving_noise/type_aliases.py)

</details>



## Purpose and Scope

This page documents the Sparsity Preserving Noise system in TensorFlow Privacy. This system provides methods for adding differentially private noise to sparse gradients while preserving their sparsity structure. This approach is particularly useful for models with embedding layers, which naturally produce sparse gradients.

For general information about training with differentially private optimizers, see [DP Optimizers](#2.2). For details on Fast Gradient Clipping, which is a complementary approach for efficient differentially private training, see [Fast Gradient Clipping](#3.2).

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py:14-17]()

## Overview

When training models with differential privacy using techniques like DP-SGD, noise is typically added to gradients to mask the influence of individual training examples. However, standard approaches to noise addition don't preserve the sparsity structure of the gradients, which can be problematic for models with sparse gradients (like those with embedding layers). 

The Sparsity Preserving Noise system addresses this by implementing a specialized mechanism based on the algorithm described in the paper ["DP-Embedding: Differentially Private Embedding Learning with Sparsity Preservation"](https://arxiv.org/abs/2311.08357). This mechanism allows for adding noise while maintaining gradient sparsity, which can lead to more efficient training and better model performance.

### System Architecture

```mermaid
flowchart TD
    subgraph "Sparsity Preserving Noise System"
        SNU["SparseNoiseUtils"] --> |"Split budget"| SPLIT["split_noise_multiplier"]
        SNU --> |"Select indices"| PARTITION["sparse_private_partition_selection"]
        SNU --> |"Add noise to gradients"| NOISE["add_sparse_noise"]
        
        PARTITION --> TRUE["sample_true_positive_indices"]
        PARTITION --> FALSE["sample_false_positive_indices"]
        
        NOISE --> PARTITION
        NOISE --> GRADNOISE["add_sparse_gradient_noise"]
    end
    
    subgraph "Layer Registry System"
        REG["LayerRegistry"] --> EMBREG["embedding_layer_contribution_histogram"]
        REG --> EXTRACT["extract_varname_to_contribution_counts_fns"]
        REG --> CONTRIB["get_contribution_counts"]
    end
    
    MODEL["Model with Embedding Layer"] --> REG
    REG --> SNU
    SNU --> DPMODEL["DP-SGD Training"]
```

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py]()
[tensorflow_privacy/privacy/sparsity_preserving_noise/layer_registry.py]()

## How It Works

The Sparsity Preserving Noise system operates on sparse gradients (represented as `tf.IndexedSlices`) using a two-step approach:

1. **Private Partition Selection**: Determine which gradient indices to keep using a differentially private mechanism
2. **Gradient Noise Addition**: Add Gaussian noise to the selected gradient values

This two-step process allows the system to maintain sparsity while providing differential privacy guarantees.

### Privacy Budget Allocation

To ensure the overall privacy guarantee remains intact, the system splits the privacy budget between partition selection and gradient noise addition.

```mermaid
graph TD
    subgraph "Privacy Budget Allocation"
        BUDGET["Total Privacy Budget<br/>(noise_multiplier)"] --> SPLIT["split_noise_multiplier()"]
        SPLIT --> PARTITION["Partition Selection Budget<br/>(noise_multiplier_partition_selection)"]
        SPLIT --> GRADIENT["Gradient Noise Budget<br/>(noise_multiplier_dense)"]
    end
    
    subgraph "Privacy Mechanism Components"
        PARTITION --> SEL["Private Partition Selection"]
        GRADIENT --> NOISE["Gradient Noise Addition"]
        SEL --> COMPOSE["Compose Privacy Guarantees"]
        NOISE --> COMPOSE
    end
```

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py:29-82]()

The function `split_noise_multiplier` is responsible for allocating the privacy budget between partition selection and gradient noise addition:

```python
# Simplified pseudocode for budget allocation
def split_noise_multiplier(noise_multiplier, sparse_selection_privacy_budget_fraction):
    # Calculate ratio between partition selection and gradient noise
    sparse_selection_ratio = sparse_selection_privacy_budget_fraction / (1.0 - sparse_selection_privacy_budget_fraction)
    
    # Compute noise multipliers for each component
    ratio = (1.0 + sparse_selection_ratio**2.0) ** 0.5
    noise_multiplier_partition_selection = num_sparse_selections**0.5 * noise_multiplier * ratio
    noise_multiplier_gradient_noise = noise_multiplier * ratio / sparse_selection_ratio
    
    return noise_multiplier_partition_selection, noise_multiplier_gradient_noise
```

The function ensures that the composition of the two privacy mechanisms is equivalent to applying a single Gaussian mechanism with the original noise multiplier.

### Private Partition Selection

The private partition selection process determines which gradient indices to keep while providing differential privacy guarantees.

```mermaid
flowchart TD
    subgraph "Private Partition Selection"
        INPUT["Sparse Gradients<br/>and Contribution Counts"] --> SPLIT["Split into True/False Positives"]
        
        SPLIT --> TRUE["True Positive Selection<br/>sample_true_positive_indices()"]
        SPLIT --> FALSE["False Positive Selection<br/>sample_false_positive_indices()"]
        
        TRUE --> |"Add Gaussian noise to contribution counts"| ABOVE["Select indices with noised count > threshold"]
        FALSE --> |"Sample with probability"| PROB["p = Pr(N(0,σ²) > threshold)"]
        
        ABOVE --> MERGE["Merge Selected Indices"]
        PROB --> MERGE
        
        MERGE --> SELECTED["Privately Selected Indices"]
    end
```

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py:177-296]()

Two key components drive this process:

1. **True Positive Selection**: Identifies indices where the contribution count plus Gaussian noise exceeds a threshold
2. **False Positive Selection**: Randomly samples indices with zero contribution count based on the probability of noise exceeding the threshold

This approach ensures differential privacy by making the selection process randomized and insensitive to individual examples in the training data.

### Contribution Counts

For the partition selection mechanism to work properly, the system needs to track how much each training example contributes to each gradient index. This is handled through the layer registry system.

```mermaid
classDiagram
    class LayerRegistry {
        +is_elem(layer_instance)
        +lookup(layer_instance)
        +insert(layer_class, layer_registry_function)
    }
    
    class SparsityPreservingNoiseLayerRegistryFunction {
        <<interface>>
        +__call__(layer, input_args, input_kwargs, num_microbatches)
    }
    
    class EmbeddingLayerRegistryFunction {
        +embedding_layer_contribution_histogram()
        +embedding_layer_contribution_histogram_fn()
    }
    
    LayerRegistry o-- SparsityPreservingNoiseLayerRegistryFunction
    SparsityPreservingNoiseLayerRegistryFunction <|.. EmbeddingLayerRegistryFunction
```

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/layer_registry.py]()
[tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/embedding.py]()

Currently, the system has support for embedding layers, which compute contribution counts by analyzing how each training example interacts with the embedding matrix.

## Implementation Details

### Core Data Structures

The Sparsity Preserving Noise system operates on the following key data structures:

| Data Structure | Description |
|----------------|-------------|
| `tf.IndexedSlices` | Sparse representation of gradients with `indices`, `values`, and `dense_shape` |
| `tf.SparseTensor` | Used to represent contribution counts for each gradient index |
| `ContributionCountHistogram` | A `tf.SparseTensor` representing the contribution counts |
| `ContributionCountHistogramFn` | A function that takes a gradient and returns a `ContributionCountHistogram` |

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/type_aliases.py]()

### Main Functions

#### Adding Sparse Noise

The primary function for adding noise to sparse gradients is `add_sparse_noise`:

```python
def add_sparse_noise(
    grad: tf.IndexedSlices,
    contribution_counts: tf.SparseTensor,
    noise_multiplier: float,
    noise_multiplier_sparse: float,
    l2_norm_clip: float,
    threshold: int,
) -> tf.IndexedSlices:
    # 1. Privately select which indices to keep
    privately_selected_indices = sparse_private_partition_selection(
        contribution_counts, noise_multiplier_sparse, threshold
    )
    
    # 2. Add noise to selected gradient values
    noised_grad = add_sparse_gradient_noise(
        grad, privately_selected_indices, noise_multiplier * l2_norm_clip
    )
    
    return noised_grad
```

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py:405-433]()

#### Contribution Count Computation

For embedding layers, the contribution counts are computed by analyzing which embedding indices each example accesses:

```mermaid
flowchart TD
    subgraph "Embedding Layer Contribution Counting"
        INPUT["Input IDs<br/>[batch_size, seq_len]"] --> FLATTEN["Flatten inputs"]
        FLATTEN --> COUNT["Count occurrences per index"]
        COUNT --> NORMALIZE["Normalize counts per example"]
        NORMALIZE --> OUTPUT["Contribution Histogram<br/>(SparseTensor)"]
    end
```

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/registry_functions/embedding.py:89-229]()

The embedding layer contribution histogram function:
1. Processes the input IDs from a batch of examples
2. Calculates how many times each embedding index is accessed
3. Normalizes the counts so each example contributes a total of 1
4. Returns a sparse tensor representing the contribution histogram

## Integration with TensorFlow Privacy

The Sparsity Preserving Noise system is designed to work with the existing DP-SGD implementation in TensorFlow Privacy. It can be used by:

1. Registering layers that produce sparse gradients (currently embedding layers)
2. Extracting contribution counts during the gradient computation
3. Applying sparse noise to the gradients before updating model parameters

This integration allows for more efficient training of models with sparse gradients while maintaining differential privacy guarantees.

```mermaid
flowchart TD
    subgraph "DP-SGD Training with Sparsity Preservation"
        MODEL["Model with Sparse Layers"] --> FORWARD["Forward Pass"]
        FORWARD --> BACKWARD["Backward Pass (Compute Gradients)"]
        BACKWARD --> CONTRIB["Compute Contribution Counts"]
        CONTRIB --> CLIP["Clip Gradients"]
        CLIP --> SPARSE["Apply Sparsity Preserving Noise"]
        SPARSE --> UPDATE["Update Model Parameters"]
    end
    
    subgraph "Sparsity Preserving Components"
        REGISTRY["Layer Registry"] --> CONTRIB
        SPARSE_UTILS["SparseNoiseUtils"] --> SPARSE
    end
```

Sources:
[tensorflow_privacy/privacy/sparsity_preserving_noise/sparse_noise_utils.py]()
[tensorflow_privacy/privacy/sparsity_preserving_noise/layer_registry.py]()

## Limitations and Considerations

When using the Sparsity Preserving Noise system, there are several considerations to keep in mind:

1. **Supported Layers**: Currently, only embedding layers are supported with specialized contribution count functions
2. **Privacy Budget Allocation**: You need to decide how to split the privacy budget between partition selection and gradient noise
3. **Threshold Selection**: The threshold parameter affects the sparsity level of the resulting gradients

The system is designed to work with models that have naturally sparse gradients, particularly those with embedding layers for processing discrete tokens or categorical features.

## Conclusion

The Sparsity Preserving Noise system provides a way to apply differential privacy to sparse gradients while maintaining their sparsity structure. This approach can lead to more efficient training and better model performance for models with embedding layers or other sources of sparse gradients.

---

# Page: BoltOn Method

# BoltOn Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/bolton_tutorial.py](tutorials/bolton_tutorial.py)

</details>



The BoltOn Method is a technique within TensorFlow Privacy that enables adding differential privacy guarantees to machine learning models with minimal code changes. Unlike other approaches in the library that use gradient clipping and noise addition during training (such as [DP Optimizers](#2.2)), the BoltOn method leverages strongly convex loss functions and a context manager pattern to achieve privacy protection.

## Overview and Architecture

The BoltOn method consists of three primary components:

1. **BoltOnModel**: A wrapper around a Keras model that simplifies using differential privacy
2. **BoltOn Optimizer**: An optimizer that implements privacy mechanisms
3. **StrongConvex Loss Functions**: Specialized loss functions with mathematical properties required for privacy guarantees

### BoltOn Training Workflow

```mermaid
flowchart TD
    A["Input Data"] --> B["BoltOnModel"]
    B --> C["BoltOn Optimizer"]
    C --> D["Base Optimizer (SGD/Adam)"]
    C --> E["StrongConvex Loss"]
    E --> F["Kernel Regularizer"]
    C --> G["Privacy Mechanism"]
    G --> H["Noise Addition (Laplace)"]
    D --> I["Update Weights"]
    F --> I
    H --> I
    I --> J["Privacy-Protected Model"]
```

Sources: [tutorials/bolton_tutorial.py:46-102]()

## Key Components

### BoltOnModel

The `BoltOnModel` is a thin wrapper around a Keras model, using a single-layer neural network. It automatically incorporates the BoltOn optimizer to provide differential privacy guarantees without requiring users to manage the privacy mechanisms directly.

```python
bolt = models.BoltOnModel(n_outputs)  # Create with number of outputs
```

Sources: [tutorials/bolton_tutorial.py:50]()

### BoltOn Optimizer

The `BoltOn` optimizer wraps a standard TensorFlow optimizer (like SGD or Adam) and adds the necessary logic for differential privacy. When using a custom model, it functions as a context manager around the fit operation.

```python
optimizer = tf.optimizers.SGD()
optimizer = BoltOn(optimizer, loss)  # Wrap base optimizer with BoltOn
```

Sources: [tutorials/bolton_tutorial.py:164-165]()

### StrongConvex Loss Functions

The BoltOn method requires loss functions that extend from `StrongConvexMixin` and implement specific methods. These loss functions have mathematical properties that enable privacy guarantees. 

The library provides implementations such as `StrongConvexBinaryCrossentropy`, which takes parameters:
- `reg_lambda`: Regularization parameter
- `C`: Parameter for convexity
- `radius_constant`: Parameter for bounding function values

```python
loss = losses.StrongConvexBinaryCrossentropy(reg_lambda, C, radius_constant)
```

Sources: [tutorials/bolton_tutorial.py:58-60]()

## Component Relationships

```mermaid
classDiagram
    class BoltOnModel {
        +compile(optimizer, loss)
        +fit(x, y, epsilon, class_weight, ...)
        +calculate_class_weight()
    }
    
    class BoltOn {
        +__init__(optimizer, loss)
        +__call__(noise_distribution, epsilon, ...)
    }
    
    class StrongConvexMixin {
        +get_params()
        +kernel_regularizer()
    }
    
    class StrongConvexBinaryCrossentropy {
        +reg_lambda
        +C
        +radius_constant
    }
    
    class "tf.keras.Model" {
        +compile()
        +fit()
    }
    
    class "tf.optimizers.Optimizer" {
        +apply_gradients()
    }
    
    "tf.keras.Model" <|-- BoltOnModel
    "tf.optimizers.Optimizer" <-- BoltOn: "wraps"
    StrongConvexMixin <|-- StrongConvexBinaryCrossentropy
    BoltOnModel --> BoltOn: "uses"
    BoltOn --> StrongConvexMixin: "requires"
```

Sources: [tutorials/bolton_tutorial.py:17-19](), [tutorials/bolton_tutorial.py:50-60](), [tutorials/bolton_tutorial.py:164-165]()

## Usage Approaches

There are two main approaches to using the BoltOn method:

### Approach 1: Using BoltOnModel

For simplicity, you can use the pre-built `BoltOnModel`:

1. Create a `BoltOnModel` instance with the number of outputs
2. Choose a base optimizer and a strongly convex loss function
3. Compile the model with the optimizer and loss
4. Fit the model with privacy parameters

Example:
```python
# Create BoltOnModel
bolt = models.BoltOnModel(n_outputs)

# Create optimizer and loss
optimizer = tf.optimizers.SGD()
loss = losses.StrongConvexBinaryCrossentropy(reg_lambda, C, radius_constant)

# Compile the model
bolt.compile(optimizer, loss)

# Fit with privacy parameters
bolt.fit(
    x, y,
    epsilon=epsilon,
    class_weight=class_weight,
    batch_size=batch_size,
    n_samples=n_samples,
    noise_distribution=noise_distribution,
    epochs=2)
```

Sources: [tutorials/bolton_tutorial.py:50-102]()

### Approach 2: Using BoltOn Optimizer with a Custom Model

For more flexibility, you can use your own model with the BoltOn optimizer:

1. Create your custom model (ensuring it meets requirements from the loss)
2. Create a base optimizer and a strongly convex loss
3. Wrap the base optimizer with BoltOn
4. Compile your model with the optimizer and loss
5. Use the BoltOn optimizer as a context manager around the fit operation

Example:
```python
# Create custom model
class TestModel(tf.keras.Model):
    def __init__(self, reg_layer, number_of_outputs=1):
        super().__init__(name='test')
        self.output_layer = tf.keras.layers.Dense(
            number_of_outputs, kernel_regularizer=reg_layer)

    def call(self, inputs):
        return self.output_layer(inputs)

# Create and wrap optimizer
optimizer = tf.optimizers.SGD()
loss = losses.StrongConvexBinaryCrossentropy(reg_lambda, C, radius_constant)
optimizer = BoltOn(optimizer, loss)

# Create model with loss's regularization
test_model = TestModel(loss.kernel_regularizer(), n_outputs)

# Compile the model
test_model.compile(optimizer, loss)

# Use BoltOn as a context manager during training
with optimizer(
    noise_distribution=noise_distribution,
    epsilon=epsilon,
    layers=test_model.layers,
    class_weights=class_weights,
    n_samples=n_samples,
    batch_size=batch_size) as _:
  test_model.fit(x, y, batch_size=batch_size, epochs=2)
```

Sources: [tutorials/bolton_tutorial.py:145-192]()

## Custom Model Workflow

```mermaid
flowchart TD
    A["Custom Model"] --> B["BoltOn Context Manager"]
    B --> C["Base Optimizer (SGD/Adam)"]
    B --> D["StrongConvex Loss"]
    B --> E["Privacy Parameters"]
    E --> F["epsilon"]
    E --> G["noise_distribution"]
    D --> H["Loss Calculation"]
    C --> I["Gradient Computation"]
    F --> J["Privacy Budget"]
    G --> K["Noise Calibration"]
    H --> L["Weight Updates"]
    I --> L
    J --> L
    K --> L
    L --> M["Privacy-Protected Weights"]
```

Sources: [tutorials/bolton_tutorial.py:185-192]()

## Privacy Parameters

The BoltOn method requires several parameters to control the privacy guarantees:

| Parameter | Description |
|-----------|-------------|
| `epsilon` | Controls the privacy-utility trade-off (lower values = stronger privacy) |
| `noise_distribution` | Distribution for adding noise (e.g., 'laplace') |
| `class_weight` | Weights for different classes (can use `calculate_class_weight`) |
| `n_samples` | Number of samples in the dataset |
| `batch_size` | Size of batches for training |

Sources: [tutorials/bolton_tutorial.py:87-92](), [tutorials/bolton_tutorial.py:177-183]()

## Implementation Requirements

When implementing a custom model to use with the BoltOn method, ensure:

1. Any requirements from the loss are implemented in the model (e.g., L2 regularization)
2. The model is compiled with the BoltOn-wrapped optimizer and a strongly convex loss
3. The BoltOn optimizer is used as a context manager around the fit operation

Sources: [tutorials/bolton_tutorial.py:140-143](), [tutorials/bolton_tutorial.py:171]()

## Key Considerations

- The strongly convex loss functions are essential for providing mathematical guarantees of privacy
- The `BoltOnModel` automatically handles much of the complexity but offers less flexibility
- The context manager pattern allows applying privacy protection to custom models
- Proper configuration of privacy parameters (`epsilon` and `noise_distribution`) is crucial for balancing privacy and utility

Sources: [tutorials/bolton_tutorial.py:53-55](), [tutorials/bolton_tutorial.py:177-183]()

---

# Page: Privacy Testing

# Privacy Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/estimators/BUILD](tensorflow_privacy/privacy/estimators/BUILD)
- [tensorflow_privacy/privacy/estimators/v1/BUILD](tensorflow_privacy/privacy/estimators/v1/BUILD)
- [tensorflow_privacy/privacy/keras_models/BUILD](tensorflow_privacy/privacy/keras_models/BUILD)
- [tensorflow_privacy/privacy/membership_inference_attack/README.md](tensorflow_privacy/privacy/membership_inference_attack/README.md)
- [tensorflow_privacy/privacy/privacy_tests/BUILD](tensorflow_privacy/privacy/privacy_tests/BUILD)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD)
- [tutorials/walkthrough/BUILD](tutorials/walkthrough/BUILD)

</details>



## Purpose and Scope

This page provides an overview of the privacy testing tools available in TensorFlow Privacy, designed to help assess the privacy risks associated with machine learning models. These tools enable developers to evaluate whether trained models may leak information about the data they were trained on. 

The primary focus is on the privacy testing framework architecture and available test types, with an emphasis on membership inference attacks. For detailed information about membership inference attacks specifically, see [Membership Inference Attacks](#4.1).

## Privacy Testing Framework Overview

The privacy testing framework in TensorFlow Privacy provides tools to evaluate privacy risks of machine learning models. It centers around membership inference attacks (MIAs), which test whether models inadvertently leak information about their training data.

```mermaid
graph TD
    A["Privacy Testing Framework"] --> B["Privacy Tests"]
    B --> C["Membership Inference Attack"]
    B --> D["Privacy Metrics Calculation"]
    B --> E["Privacy Report Generation"]
    
    C --> F["Attack Input Processing"]
    C --> G["Dataset Slicing"]
    C --> H["Attack Models"]
    C --> I["Results Analysis"]
    
    F --> J["Training/Test Data"]
    F --> K["Model Predictions"]
    
    G --> L["By Class"]
    G --> M["By Percentile"]
    G --> N["Custom Slicing"]
    
    H --> O["Threshold-Based"]
    H --> P["Machine Learning-Based"]
    
    I --> Q["ROC Curves"]
    I --> R["Attacker Advantage"]
    I --> S["Privacy Bounds"]
    
    E --> T["Visualization"]
    E --> U["TensorBoard Integration"]
```

The framework enables systematic evaluation of model privacy through:
1. Testing various attack types
2. Analyzing different data subsets
3. Generating comprehensive privacy reports
4. Integrating with both Keras and TensorFlow Estimator workflows

Sources:
[tensorflow_privacy/privacy/privacy_tests/BUILD:1-39]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:1-80]()

## Membership Inference Attack Implementation

Membership inference attacks determine if an adversary can identify whether a specific data point was used to train a model. The implementation in TensorFlow Privacy is structured around several key components:

```mermaid
classDiagram
    class AttackInputData {
        +logits_train
        +logits_test
        +labels_train
        +labels_test
        +loss_train
        +loss_test
    }
    
    class SlicingSpec {
        +entire_dataset
        +by_class
        +by_percentiles
        +by_classification_correctness
    }
    
    class AttackType {
        +THRESHOLD_ATTACK
        +LOGISTIC_REGRESSION
        +MULTI_LAYERED_PERCEPTRON
        +RANDOM_FOREST
    }
    
    class AttackResults {
        +single_attack_results
        +get_result_with_max_attacker_advantage()
        +get_result_with_max_auc()
    }
    
    class SingleAttackResult {
        +slice_spec
        +attack_type
        +roc_curve
        +attacker_advantage
        +auc
    }
    
    class MembershipInferenceAttack {
        +run_attacks()
        +calculate_privacy_risk_scores()
    }
    
    MembershipInferenceAttack --> AttackInputData: uses
    MembershipInferenceAttack --> SlicingSpec: uses
    MembershipInferenceAttack --> AttackType: uses
    MembershipInferenceAttack --> AttackResults: produces
    AttackResults *-- SingleAttackResult: contains
```

The key entry point for running MIAs is the `run_attacks()` function, which takes:
- Model prediction data for training and test sets
- Configuration for data slicing
- Attack types to run

The function returns detailed attack results which can be used to assess privacy vulnerabilities.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:15-47]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:67-80]()

## Data Structures and Attack Types

The MIA implementation uses several specialized data structures:

| Data Structure | Purpose |
|----------------|---------|
| `AttackInputData` | Holds model outputs (logits, probabilities, losses) for both training and test sets |
| `SlicingSpec` | Specifies how to slice the dataset for fine-grained analysis |
| `AttackType` | Defines the algorithm used to perform the attack |
| `AttackResults` | Contains comprehensive results from all attack configurations |
| `SingleAttackResult` | Holds metrics for a specific attack configuration |

Attack types include:
- **Threshold attacks**: Use simple decision rules based on confidence scores or loss values
- **ML-based attacks**: Train a model (logistic regression, MLP, random forest) to distinguish between training and test examples

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:15-40]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:67-80]()

## Dataset Slicing

Dataset slicing enables fine-grained privacy analysis across different subpopulations, revealing potentially vulnerable subgroups within the data:

```mermaid
graph LR
    A["Dataset"] --> B["SlicingSpec"]
    B --> C["Entire Dataset"]
    B --> D["By Class"]
    B --> E["By Percentile"]
    B --> F["By Classification Correctness"]
    
    D --> G["Class 0"]
    D --> H["Class 1"]
    D --> I["..."]
    
    E --> J["Top 10% Loss"]
    E --> K["Top 10% Margin"]
    E --> L["..."]
    
    F --> M["Correctly Classified"]
    F --> N["Incorrectly Classified"]
```

Dataset slicing reveals which subgroups may be more vulnerable to privacy attacks, providing a more nuanced view of model privacy rather than just a single overall metric.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:35-40]()

## Privacy Reports and Metrics

The privacy testing framework provides tools to generate comprehensive privacy reports from attack results:

| Metric | Description |
|--------|-------------|
| ROC Curve | Plots true positive rate vs. false positive rate for attack performance |
| AUC | Area under the ROC curve; measures attack discrimination capability |
| Attacker Advantage | Maximum difference between TPR and FPR; intuitive measure of attack success |
| Epsilon Lower Bound | Provides a differential privacy interpretation of the attack results |

```mermaid
flowchart TD
    A["AttackResults"] --> B["Privacy Report Generation"]
    B --> C["Visualizations"]
    B --> D["Metrics"]
    
    C --> E["ROC Curves"]
    C --> F["Attack Performance Plot"]
    
    D --> G["AUC Values"]
    D --> H["Attacker Advantage"]
    D --> I["Epsilon Lower Bounds"]
    
    J["TensorBoard"] <-- "Integration" --> B
```

Privacy reports help interpret attack results and compare models in terms of their privacy vulnerabilities.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:48-64]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:82-86]()

## Integration with TensorFlow and Keras

The framework provides convenient integration with both TensorFlow Estimators and Keras:

```mermaid
graph TD
    subgraph "Keras Integration"
        A1["Keras Model"] --> B1["KerasEvaluation"]
        B1 --> C1["Run MIA Against Keras Model"]
        C1 --> D1["Generate Privacy Report"]
        D1 --> E1["TensorBoard Integration"]
    end
    
    subgraph "TF Estimator Integration"
        A2["TF Estimator"] --> B2["TFEstimatorEvaluation"]
        B2 --> C2["Run MIA Against Estimator"]
        C2 --> D2["Generate Privacy Report"]
        D2 --> E2["TensorBoard Integration"]
    end
```

Example integration classes:
- `keras_evaluation`: Simplifies MIA testing for Keras models
- `tf_estimator_evaluation`: Enables MIA testing for TensorFlow Estimators

These integrations allow seamless privacy testing during model development with minimal additional code.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:87-148]()

## Advanced MIA Techniques

TensorFlow Privacy also includes advanced membership inference attack techniques:

| Feature | Description |
|---------|-------------|
| Advanced MIA | Implements more sophisticated attack strategies |
| Sequence-to-Sequence MIA | Specialized attacks for sequence models |

These advanced techniques can uncover privacy vulnerabilities that might not be detected by basic attacks.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:150-173]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:126-130]()

## Example Workflow

A typical privacy testing workflow involves:

1. Train a model
2. Generate predictions on both training and test data
3. Run membership inference attacks
4. Analyze privacy reports
5. Adjust privacy-utility tradeoff as needed

```mermaid
sequenceDiagram
    participant Developer
    participant Model
    participant MIA as "MembershipInferenceAttack"
    participant Report as "PrivacyReport"
    
    Developer->>Model: Train model
    Developer->>Model: Generate predictions
    Developer->>MIA: Create AttackInputData
    Developer->>MIA: Configure SlicingSpec
    Developer->>MIA: Select AttackTypes
    Developer->>MIA: run_attacks()
    MIA->>Report: Generate privacy report
    Report->>Developer: Visualize results
    Developer->>Model: Adjust privacy mechanisms
```

Example code patterns demonstrate how to integrate privacy testing into model development workflows, making privacy assessment a regular part of the machine learning pipeline.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD:1-12]()

## Conclusion

The privacy testing framework in TensorFlow Privacy provides comprehensive tools for evaluating model privacy risks, with a primary focus on membership inference attacks. By integrating these tools into the development workflow, developers can assess and address privacy vulnerabilities before deploying models to production.

---

# Page: Membership Inference Attacks

# Membership Inference Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/membership_inference_attack/README.md](tensorflow_privacy/privacy/membership_inference_attack/README.md)
- [tensorflow_privacy/privacy/membership_inference_attack/data_structures.py](tensorflow_privacy/privacy/membership_inference_attack/data_structures.py)
- [tensorflow_privacy/privacy/membership_inference_attack/membership_inference_attack.py](tensorflow_privacy/privacy/membership_inference_attack/membership_inference_attack.py)
- [tensorflow_privacy/privacy/membership_inference_attack/models.py](tensorflow_privacy/privacy/membership_inference_attack/models.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures_test.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures_test.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing_test.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing_test.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack_test.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack_test.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/models.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/models.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/models_test.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/models_test.py)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/privacy_report_test.py](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/privacy_report_test.py)

</details>



This page documents the Membership Inference Attack (MIA) framework in TensorFlow Privacy, which allows developers to assess if their machine learning models are vulnerable to privacy attacks. Specifically, it covers how to use MIAs to determine whether an attacker can successfully infer if a particular example was part of a model's training data.

For information about other privacy testing methods, see [Privacy Testing](#4).

## What Are Membership Inference Attacks?

Membership Inference Attacks attempt to determine whether a specific data point was included in a model's training dataset. These attacks exploit the fact that machine learning models often behave differently on data they were trained on versus data they haven't seen before. For example, models typically have lower loss values on training data compared to test data.

The MIA framework in TensorFlow Privacy provides tools to simulate various attack scenarios against your models, allowing you to quantify their vulnerability to these privacy attacks.

## Framework Architecture

The MIA framework consists of several key components:

```mermaid
graph TD
    subgraph "Input Components"
        A["AttackInputData"] --> B["run_attacks()"]
        C["SlicingSpec"] --> B
        D["AttackType"] --> B
    end
    
    subgraph "Analysis"
        B --> E["AttackResults"]
        E --> F["Privacy Metrics"]
        F1["AUC"] --> F
        F2["Attacker Advantage"] --> F
        F3["PPV"] --> F
        F4["Epsilon Lower Bound"] --> F
    end
```

Title: MIA Framework Components

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack.py
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py

### Key Data Structures

1. **AttackInputData**: Contains the model's outputs for both training and test data.
   - For classification models: logits/probabilities and labels
   - Loss values (computed or provided)
   - Entropy values (for certain attack types)
   - Extra features (optional)

2. **SlicingSpec**: Defines how to slice the data for targeted attacks.
   - Analyze entire dataset
   - Slice by class
   - Slice by loss percentiles
   - Slice by classification correctness
   - Custom slicing

3. **AttackType**: Enumeration of supported attack methods.
   - THRESHOLD_ATTACK: Simple loss-based threshold
   - THRESHOLD_ENTROPY_ATTACK: Based on prediction entropy
   - LOGISTIC_REGRESSION: ML-based attack
   - MULTI_LAYERED_PERCEPTRON: Neural network-based attack
   - RANDOM_FOREST: Tree-based attack
   - K_NEAREST_NEIGHBORS: Distance-based attack

4. **AttackResults**: Container for attack results.
   - List of SingleAttackResult objects
   - Methods for analyzing and comparing results

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:42-835

### Attack Flow Process

The following diagram illustrates how attacks are executed in the framework:

```mermaid
sequenceDiagram
    participant User
    participant Run as "run_attacks()"
    participant DataSlice as "get_slice()"
    participant RunAttack as "_run_attack()"
    participant Threshold as "_run_threshold_attack()"
    participant Trained as "_run_trained_attack()"
    participant Models as "create_attacker()"
    
    User->>Run: AttackInputData, SlicingSpec, AttackTypes
    
    loop For each slice specification
        Run->>DataSlice: get_slice(attack_input, single_slice_spec)
        DataSlice-->>Run: Sliced attack_input
        
        loop For each attack type
            Run->>RunAttack: _run_attack(sliced_input, attack_type)
            
            alt Threshold Attack
                RunAttack->>Threshold: _run_threshold_attack(attack_input)
                Threshold-->>RunAttack: SingleAttackResult
            else Trained Attack
                RunAttack->>Trained: _run_trained_attack(attack_input, attack_type)
                Trained->>Models: create_attacker(attack_type)
                Models-->>Trained: TrainedAttacker instance
                Trained-->>RunAttack: SingleAttackResult
            end
            
            RunAttack-->>Run: SingleAttackResult
        end
    end
    
    Run-->>User: AttackResults
```

Title: MIA Attack Execution Flow

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack.py:289-359
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing.py:281-315

## Data Structure Relationships

The framework's core data structures are designed to work together:

```mermaid
classDiagram
    class AttackInputData {
        +logits_train: np.ndarray
        +logits_test: np.ndarray
        +probs_train: np.ndarray
        +probs_test: np.ndarray
        +labels_train: np.ndarray
        +labels_test: np.ndarray
        +loss_train: np.ndarray
        +loss_test: np.ndarray
        +get_loss_train()
        +get_loss_test()
        +get_train_size()
        +get_test_size()
        +validate()
    }
    
    class AttackResults {
        +single_attack_results: List[SingleAttackResult]
        +privacy_report_metadata: PrivacyReportMetadata
        +get_result_with_max_auc()
        +get_result_with_max_attacker_advantage()
        +summary()
    }
    
    class SingleAttackResult {
        +slice_spec: SingleSliceSpec
        +data_size: DataSize
        +attack_type: AttackType
        +roc_curve: RocCurve
        +membership_scores_train: np.ndarray
        +membership_scores_test: np.ndarray
        +get_auc()
        +get_attacker_advantage()
        +get_ppv()
    }
    
    class RocCurve {
        +tpr: np.ndarray
        +fpr: np.ndarray
        +thresholds: np.ndarray
        +test_train_ratio: float
        +get_auc()
        +get_attacker_advantage()
        +get_ppv()
    }
    
    class SlicingSpec {
        +entire_dataset: bool
        +by_class: Union[bool, Iterable, int]
        +by_percentiles: bool
        +by_classification_correctness: bool
        +all_custom_train_indices: Optional[Sequence]
        +all_custom_test_indices: Optional[Sequence]
    }
    
    class SingleSliceSpec {
        +feature: Optional[SlicingFeature]
        +value: Optional[Any]
        +entire_dataset: bool
    }
    
    AttackResults "1" o-- "many" SingleAttackResult
    SingleAttackResult "1" o-- "1" RocCurve
    SingleAttackResult "1" o-- "1" SingleSliceSpec
    SlicingSpec -- SingleSliceSpec: generates
```

Title: MIA Data Structure Relationships

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:51-86
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:90-149
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:657-855

## Attack Types

The framework supports two main categories of attacks:

### 1. Threshold Attacks

Threshold attacks are simple but effective methods that make decisions based on a threshold applied to loss or entropy values:

1. **Loss-based Threshold Attack** (`THRESHOLD_ATTACK`)
   - Uses the model's loss on examples to distinguish training from test data
   - Training examples typically have lower loss values
   - Implemented in [membership_inference_attack.py:160-207]()

2. **Entropy-based Threshold Attack** (`THRESHOLD_ENTROPY_ATTACK`)
   - Uses prediction entropy to identify training examples
   - Training examples often have lower entropy (more confident predictions)
   - Implemented in [membership_inference_attack.py:210-249]()

### 2. Trained Attacks 

Trained attacks are more sophisticated, using machine learning to distinguish training from test examples:

1. **Logistic Regression** (`LOGISTIC_REGRESSION`)
   - Trains a logistic regression model to classify examples
   - Implemented in [models.py:219-235]()

2. **Multi-Layer Perceptron** (`MULTI_LAYERED_PERCEPTRON`)
   - Uses a neural network to classify examples
   - Implemented in [models.py:237-255]()

3. **Random Forest** (`RANDOM_FOREST`)
   - Uses an ensemble of decision trees
   - Implemented in [models.py:258-279]()

4. **K-Nearest Neighbors** (`K_NEAREST_NEIGHBORS`) 
   - Uses distance-based classification
   - Implemented in [models.py:282-298]()

All trained attacks undergo hyperparameter optimization using cross-validation.

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack.py:58-157
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/models.py:155-317

## Data Slicing

Data slicing allows targeted analysis of model vulnerability:

### Slicing Methods

1. **Entire Dataset**
   - Analyze the complete dataset as a whole
   - Base case for comparison

2. **By Class**
   - Separate analysis for each class in the dataset
   - Useful for identifying vulnerable classes
   - Implemented in [dataset_slicing.py:82-97]()

3. **By Loss Percentiles**
   - Group examples into loss percentile buckets
   - Helps identify vulnerability patterns across loss distributions
   - Implemented in [dataset_slicing.py:100-124]()

4. **By Classification Correctness**
   - Separate analysis for correctly/incorrectly classified examples
   - Implemented in [dataset_slicing.py:136-162]()

5. **Custom Slicing**
   - Define custom groups of examples
   - Useful for domain-specific analysis
   - Implemented in [dataset_slicing.py:165-198]()

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing.py:201-279
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing.py:14-198

## Privacy Metrics

The framework provides several metrics to quantify vulnerability:

1. **AUC (Area Under the ROC Curve)**
   - Measures the attack's ability to distinguish between train and test examples
   - Range: 0.5 (random guessing) to 1.0 (perfect separation)
   - Implemented in [data_structures.py:675-677]()

2. **Attacker Advantage**
   - Maximum difference between true positive rate and false positive rate
   - Range: 0.0 (no advantage) to 1.0 (perfect advantage)
   - Implemented in [data_structures.py:688-689]()

3. **PPV (Positive Predictive Value)**
   - Proportion of positive predictions that are true positives
   - Particularly useful for imbalanced datasets
   - Implemented in [data_structures.py:691-745]()

4. **Epsilon Lower Bound**
   - Lower bound on epsilon for differential privacy
   - Higher values indicate more vulnerability
   - Implemented using various statistical methods

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:657-776
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:38-41

## Using the Framework

### Creating Attack Input Data

To use the framework, first create an `AttackInputData` object:

```python
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack.data_structures import AttackInputData

# With logits and labels
attack_input = AttackInputData(
    logits_train=model_logits_train,  # Shape: [n_train, n_classes]
    logits_test=model_logits_test,    # Shape: [n_test, n_classes]
    labels_train=true_labels_train,   # Shape: [n_train]
    labels_test=true_labels_test      # Shape: [n_test]
)

# Or with probabilities
attack_input = AttackInputData(
    probs_train=model_probs_train,    # Shape: [n_train, n_classes]
    probs_test=model_probs_test,      # Shape: [n_test, n_classes]
    labels_train=true_labels_train,
    labels_test=true_labels_test
)

# Or with pre-computed loss values
attack_input = AttackInputData(
    loss_train=loss_values_train,     # Shape: [n_train]
    loss_test=loss_values_test,       # Shape: [n_test]
    labels_train=true_labels_train,
    labels_test=true_labels_test
)
```

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:247-546

### Running Attacks

Next, specify slicing options and attack types, then run the attacks:

```python
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack import membership_inference_attack as mia
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack.data_structures import SlicingSpec, AttackType

# Define slicing specification
slicing_spec = SlicingSpec(
    entire_dataset=True,
    by_class=True,
    by_percentiles=False,
    by_classification_correctness=False
)

# Define attack types
attack_types = [
    AttackType.THRESHOLD_ATTACK,
    AttackType.LOGISTIC_REGRESSION
]

# Run attacks
results = mia.run_attacks(
    attack_input=attack_input,
    slicing_spec=slicing_spec,
    attack_types=attack_types
)
```

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack.py:289-366

### Analyzing Results

After running attacks, analyze the results:

```python
# Print a summary of the results
print(results.summary())

# Get the attack with maximum AUC
max_auc_result = results.get_result_with_max_auc()
print(f"Attack with max AUC: {max_auc_result.attack_type}")
print(f"Max AUC: {max_auc_result.get_auc()}")

# Get the attack with maximum advantage
max_adv_result = results.get_result_with_max_attacker_advantage()
print(f"Attack with max advantage: {max_adv_result.attack_type}")
print(f"Max advantage: {max_adv_result.get_attacker_advantage()}")

# Examine individual attack results
for attack_result in results.single_attack_results:
    print(f"Slice: {attack_result.slice_spec}")
    print(f"Attack type: {attack_result.attack_type}")
    print(f"AUC: {attack_result.get_auc()}")
    print(f"Advantage: {attack_result.get_attacker_advantage()}")
    print(f"PPV: {attack_result.get_ppv()}")
    print(f"Epsilon lower bound: {attack_result.get_epsilon_lower_bound()}")
```

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:826-856
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py:210-227

## Advanced Features

### Custom Slicing

For more targeted analysis, you can define custom slices:

```python
# Create custom groups for train and test examples
custom_train_indices = np.array([0, 1, 0, 1, ...])  # Group assignments for train examples
custom_test_indices = np.array([1, 0, 1, 0, ...])   # Group assignments for test examples

# Create slicing spec with custom indices
slicing_spec = SlicingSpec(
    entire_dataset=True,  # Include the entire dataset as a slice too
    all_custom_train_indices=[custom_train_indices],
    all_custom_test_indices=[custom_test_indices],
    custom_slices_names={0: "group_0", 1: "group_1"}  # Optional names for groups
)
```

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py:158-171
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing.py:165-198

### Visualizing Results

The framework includes utilities for visualizing results:

```python
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack import privacy_report
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack import plotting
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack.data_structures import PrivacyMetric

# Plot ROC curve for a specific attack
figure = plotting.plot_roc_curve(attack_result.roc_curve)

# Generate privacy reports
privacy_report.plot_privacy_vs_accuracy(
    results,
    [PrivacyMetric.AUC, PrivacyMetric.ATTACKER_ADVANTAGE]
)
```

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py:190-201
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py:242-245

### Working with Multi-label Data

The framework also supports multi-label classification tasks:

```python
# For multi-label data with multi-hot encoded labels
attack_input = AttackInputData(
    logits_train=model_logits_train,  # Shape: [n_train, n_classes]
    logits_test=model_logits_test,    # Shape: [n_test, n_classes]
    labels_train=multihot_labels_train,  # Shape: [n_train, n_classes]
    labels_test=multihot_labels_test,    # Shape: [n_test, n_classes]
    # If the system incorrectly detects single-label data:
    force_multilabel_data=True  # Force detection as multi-label
)
```

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:303-316
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py:453-547

## Example

Here's a complete example of using the MIA framework, adapted from the codebase:

```python
import numpy as np
import tensorflow as tf
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack import membership_inference_attack as mia
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack.data_structures import AttackInputData
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack.data_structures import SlicingSpec
from tensorflow_privacy.privacy.privacy_tests.membership_inference_attack.data_structures import AttackType

# Train a model
model = tf.keras.Sequential([...])
model.compile(...)
model.fit(x_train, y_train, ...)

# Get model predictions
train_preds = model.predict(x_train)
test_preds = model.predict(x_test)

# Create attack input data
attack_input = AttackInputData(
    logits_train=train_preds,
    logits_test=test_preds,
    labels_train=y_train,
    labels_test=y_test
)

# Define slicing spec
slicing_spec = SlicingSpec(
    entire_dataset=True,
    by_class=True
)

# Run attacks
attack_results = mia.run_attacks(
    attack_input,
    slicing_spec,
    attack_types=(
        AttackType.THRESHOLD_ATTACK,
        AttackType.LOGISTIC_REGRESSION
    )
)

# Print results
print(attack_results.summary())
```

For more complete examples, see:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/example.py:112-248

## Conclusion

The Membership Inference Attack framework provides a comprehensive set of tools to assess the privacy risks of machine learning models. By simulating various attack scenarios, you can identify potential vulnerabilities and take steps to mitigate them, such as implementing differential privacy techniques available in the TensorFlow Privacy library.

Sources:
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/membership_inference_attack.py
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/data_structures.py
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/models.py
- tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/dataset_slicing.py

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorflow_privacy/version.py](tensorflow_privacy/version.py)
- [tutorials/mnist_dpsgd_tutorial.py](tutorials/mnist_dpsgd_tutorial.py)
- [tutorials/mnist_dpsgd_tutorial_eager.py](tutorials/mnist_dpsgd_tutorial_eager.py)
- [tutorials/mnist_dpsgd_tutorial_keras.py](tutorials/mnist_dpsgd_tutorial_keras.py)
- [tutorials/mnist_dpsgd_tutorial_keras_model.py](tutorials/mnist_dpsgd_tutorial_keras_model.py)
- [tutorials/walkthrough/README.md](tutorials/walkthrough/README.md)

</details>



This page provides an overview of the available tutorials and examples in the TensorFlow Privacy repository. These educational resources demonstrate how to implement, train, and evaluate machine learning models with differential privacy guarantees using the TensorFlow Privacy library. For information about the theoretical aspects of differential privacy in machine learning, see [TensorFlow Privacy Overview](#1).

## Purpose and Scope

The tutorials and examples are designed to:

1. Introduce practical implementations of differentially private training techniques
2. Demonstrate how to measure privacy guarantees
3. Show how to integrate differential privacy with existing TensorFlow/Keras models
4. Provide a foundation for users to adapt these techniques to their own datasets and models

Sources: [README.md:83-96](), [tutorials/walkthrough/README.md:1-47]()

## Available Tutorials

TensorFlow Privacy provides several tutorials with different approaches to implementing differential privacy in machine learning models. The main tutorials focus on training a convolutional neural network on the MNIST dataset with different TensorFlow APIs.

```mermaid
flowchart TD
    subgraph "Tutorial Structure"
        Start["Start Here"] --> Walkthrough["Detailed Walkthrough<br>General DP Concepts"]
        Start --> MNIST_Basic["Basic MNIST Tutorial<br>TF Estimator API"]
        Start --> MNIST_Keras["MNIST with Keras<br>High-level API"]
        Start --> MNIST_Eager["MNIST with Eager Execution<br>Low-level API"]
        Start --> MNIST_KerasModel["MNIST with DP-Keras Model<br>Integrated Model Approach"]
        
        Walkthrough --> MNIST_Basic
        MNIST_Basic --> MNIST_Keras
        MNIST_Keras --> MNIST_KerasModel
        MNIST_Keras --> MNIST_Eager
    end
```

### Tutorial Comparison

Each tutorial demonstrates different aspects of privacy-preserving machine learning:

| Tutorial | API Style | Features | Best For |
|----------|-----------|----------|----------|
| Walkthrough | N/A | Conceptual introduction to DP-SGD | Beginners to differential privacy |
| mnist_dpsgd_tutorial.py | TF Estimator | Basic DP-SGD implementation | TensorFlow 1.x users |
| mnist_dpsgd_tutorial_keras.py | Keras Optimizer | Higher-level API | TensorFlow 2.x users |
| mnist_dpsgd_tutorial_eager.py | Eager Execution | Fine-grained control | Advanced users |
| mnist_dpsgd_tutorial_keras_model.py | DP Keras Model | Integrated privacy | Production applications |

Sources: [mnist_dpsgd_tutorial.py](), [mnist_dpsgd_tutorial_keras.py](), [mnist_dpsgd_tutorial_eager.py](), [mnist_dpsgd_tutorial_keras_model.py]()

## Detailed Walkthrough

The detailed walkthrough in the `tutorials/walkthrough` directory provides a comprehensive introduction to differential privacy concepts and their application in TensorFlow. This tutorial explains:

1. Fundamentals of differential privacy in machine learning
2. How DP-SGD (Differentially Private Stochastic Gradient Descent) works
3. Implementation details using TensorFlow Privacy
4. How to measure privacy guarantees

The walkthrough is an excellent starting point for users new to differential privacy and provides the theoretical foundation for the practical implementations in the other tutorials.

Sources: [tutorials/walkthrough/README.md:1-47]()

## MNIST with DP-SGD Tutorial

The core tutorial in TensorFlow Privacy demonstrates how to train a convolutional neural network on the MNIST dataset using DP-SGD. This tutorial is implemented in several variants, each using different TensorFlow APIs.

### Basic Implementation with TF Estimator API

The `mnist_dpsgd_tutorial.py` file demonstrates training with DP-SGD using the TensorFlow Estimator API. Key components include:

1. A CNN model defined for digit classification
2. Implementation of DP-SGD optimization
3. Privacy accounting to measure the epsilon value achieved

```mermaid
flowchart TB
    subgraph "MNIST DP-SGD Training Pipeline"
        data["MNIST Dataset"] --> input_fn["make_input_fn()"]
        input_fn --> Estimator["tf_estimator.Estimator"]
        
        subgraph "Model Function"
            model["CNN Model"] --> loss["vector_loss<br>Cross Entropy"]
            loss --> optimizer["DPGradientDescentGaussianOptimizer"]
            optimizer --> train_op["train_op"]
        end
        
        Estimator --> training["Training Loop"]
        training --> evaluation["Evaluation"]
        evaluation --> privacy["Compute Privacy Budget<br>compute_dp_sgd_privacy()"]
    end
```

Key parameters that control the privacy-utility tradeoff:

- `l2_norm_clip`: Maximum L2 norm of per-example gradients
- `noise_multiplier`: Amount of noise added to gradients
- `microbatches`: Number of microbatches per minibatch
- `learning_rate`: Learning rate for the optimizer
- `batch_size`: Size of training batches
- `epochs`: Number of training epochs

The tutorial also demonstrates how to compute the privacy guarantee (epsilon) achieved during training.

Sources: [mnist_dpsgd_tutorial.py:14-134]()

### Keras Implementation

For TensorFlow 2.x users, the `mnist_dpsgd_tutorial_keras.py` file demonstrates how to use differential privacy with the Keras API. This approach offers a more high-level interface:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Keras Sequential Model"
    participant Optimizer as "DPKerasSGDOptimizer"
    participant DataLoader as "MNIST Data Loader"
    participant PrivacyAccounting as "DP Accounting"
    
    User->>DataLoader: load_mnist()
    DataLoader->>User: train_data, train_labels, test_data, test_labels
    User->>Model: Define CNN layers
    User->>Optimizer: Create with privacy parameters<br>(l2_norm_clip, noise_multiplier, microbatches)
    User->>Model: model.compile(optimizer=Optimizer, loss=loss)
    User->>Model: model.fit(training_data, epochs, batch_size)
    Model->>Optimizer: Process batches with DP
    User->>PrivacyAccounting: compute_epsilon(steps)
    PrivacyAccounting->>User: epsilon value
```

This implementation uses:
- `tf.keras.Sequential` model definition
- `DPKerasSGDOptimizer` for privacy-preserving training
- Categorical cross-entropy loss without reduction (to maintain per-example loss values)
- Privacy accounting with RDP Accountant

Sources: [mnist_dpsgd_tutorial_keras.py:14-146]()

### Eager Execution Implementation

For users who need more fine-grained control, the `mnist_dpsgd_tutorial_eager.py` file demonstrates how to use DP-SGD with TensorFlow's eager execution mode. This implementation:

1. Explicitly defines the gradient computation and application
2. Provides direct access to the gradient manipulation steps
3. Shows the lower-level implementation details of DP-SGD

Sources: [mnist_dpsgd_tutorial_eager.py:14-148]()

### DP Keras Model Implementation

The `mnist_dpsgd_tutorial_keras_model.py` file demonstrates an alternative approach using the `DPSequential` model from TensorFlow Privacy, which integrates differential privacy directly into the model:

```python
model = DPSequential(
    l2_norm_clip=FLAGS.l2_norm_clip,
    noise_multiplier=FLAGS.noise_multiplier,
    num_microbatches=FLAGS.microbatches,
    layers=layers,
)
```

This approach simplifies the implementation by handling the differential privacy mechanisms internally within the model, rather than through a custom optimizer.

Sources: [mnist_dpsgd_tutorial_keras_model.py:14-145]()

## Key Concepts Demonstrated in Tutorials

The tutorials collectively illustrate important concepts in differentially private machine learning:

### 1. Gradient Clipping and Noising

All tutorials demonstrate the two core modifications to standard SGD required for differential privacy:
- Gradient clipping to bound the influence of any single example
- Adding calibrated noise to the gradients to provide randomization

### 2. Privacy Accounting

The tutorials show how to compute privacy guarantees using privacy accounting techniques. This involves:
- Tracking the sampling probability
- Accounting for noise addition
- Computing the cumulative privacy expenditure (epsilon)

### 3. Microbatching

The concept of microbatching is demonstrated as a performance optimization technique for DP-SGD:
- Breaking minibatches into smaller microbatches
- Clipping gradients at the microbatch level
- Trading off performance and utility

## Running the Tutorials

To run any of the tutorials, you need to install TensorFlow Privacy:

```
pip install tensorflow-privacy
```

Or you can clone the repository and install it in editable mode:

```
git clone https://github.com/tensorflow/privacy
cd privacy
pip install -e .
```

Then you can run any tutorial with:

```
python tutorials/tutorial_file_name.py
```

For example, to run the basic MNIST tutorial:

```
python tutorials/mnist_dpsgd_tutorial.py --dpsgd=True --learning_rate=0.15 --noise_multiplier=1.1 --l2_norm_clip=1.0
```

Sources: [README.md:40-61](), [mnist_dpsgd_tutorial.py:27-39]()

## Recommended Parameters

Based on the tutorials, the following parameters provide a good starting point for training with differential privacy:

| Parameter | Recommended Value | Impact |
|-----------|------------------|--------|
| learning_rate | 0.15-0.25 | Controls step size in optimization |
| noise_multiplier | 0.1-1.3 | Higher values provide stronger privacy but may reduce accuracy |
| l2_norm_clip | 1.0-1.5 | Bounds the influence of individual examples |
| batch_size | 250-256 | Affects both training stability and privacy accounting |
| microbatches | Same as batch_size | When set to batch_size, provides per-example clipping |
| epochs | 15-60 | More epochs generally improve accuracy but increase privacy cost |

Sources: [mnist_dpsgd_tutorial.py:27-39](), [mnist_dpsgd_tutorial_keras.py:25-37](), [tutorials/walkthrough/README.md:290-297]()

## Privacy-Utility Tradeoff

The tutorials demonstrate the fundamental privacy-utility tradeoff in differentially private machine learning:

```mermaid
graph LR
    subgraph "Privacy-Utility Tradeoff"
        H["Higher Noise Multiplier"] --> S1["Stronger Privacy Guarantee<br>(Lower ε)"]
        H --> W1["Lower Model Accuracy"]
        
        L["Lower Noise Multiplier"] --> W2["Weaker Privacy Guarantee<br>(Higher ε)"]
        L --> S2["Higher Model Accuracy"]
        
        M["More Training Epochs"] --> W3["Weaker Privacy Guarantee<br>(Higher ε)"]
        M --> S3["Higher Model Accuracy"]
    end
```

The tutorials allow users to experiment with different parameter settings to find the right balance between privacy and utility for their specific use case.

Sources: [tutorials/walkthrough/README.md:321-330]()

## Interpreting Privacy Guarantees

The tutorials demonstrate how to compute and interpret the privacy guarantee (epsilon value) achieved during training:

1. A lower epsilon value indicates stronger privacy protection
2. Typical target values range from ε ≈ 1 (very strong privacy) to ε ≈ 10 (weaker privacy)
3. The delta parameter is typically set to be less than the inverse of the training set size

The computed epsilon value represents the worst-case privacy guarantee under the differential privacy definition.

Sources: [tutorials/walkthrough/README.md:367-380](), [mnist_dpsgd_tutorial.py:123-126]()

## Next Steps

After working through these tutorials, users can:

1. Apply the techniques to their own datasets and models
2. Experiment with different privacy parameter settings
3. Explore advanced techniques such as adaptive clipping and tree aggregation, covered in [Advanced Training Techniques](#5.2)
4. Learn about evaluating privacy properties with [Membership Inference Attacks](#4.1)

Sources: [README.md:83-96]()

---

# Page: MNIST with DP-SGD

# MNIST with DP-SGD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/README.md](tutorials/README.md)
- [tutorials/mnist_dpsgd_tutorial.py](tutorials/mnist_dpsgd_tutorial.py)
- [tutorials/mnist_dpsgd_tutorial_eager.py](tutorials/mnist_dpsgd_tutorial_eager.py)
- [tutorials/mnist_dpsgd_tutorial_keras.py](tutorials/mnist_dpsgd_tutorial_keras.py)
- [tutorials/mnist_dpsgd_tutorial_keras_model.py](tutorials/mnist_dpsgd_tutorial_keras_model.py)

</details>



## Purpose and Scope

This document describes the MNIST with DP-SGD tutorial, which demonstrates how to train a convolutional neural network (CNN) on the MNIST dataset using Differentially Private Stochastic Gradient Descent (DP-SGD). This serves as a practical introduction to implementing privacy-preserving machine learning with TensorFlow Privacy. The tutorial showcases how to balance model accuracy with formal privacy guarantees.

This document covers the implementation details, important parameters, and expected outputs for all versions of the MNIST tutorial. For information about other tutorials in the TensorFlow Privacy library, see [Tutorials and Examples](#5).

Sources: [tutorials/README.md:1-9]()

## Overview

The MNIST with DP-SGD tutorial demonstrates how to replace standard optimizers with their differentially private counterparts to achieve privacy guarantees during model training. The tutorial is available in multiple variants to accommodate different TensorFlow coding styles:

1. **Estimator API** - Uses TensorFlow's Estimator API (TensorFlow 1.x style)
2. **Keras API** - Uses the Keras API for a more modern implementation
3. **Eager Execution** - Implements the training loop using TensorFlow's eager execution mode
4. **Keras Model** - Demonstrates the specialized `DPSequential` model approach

Sources: [tutorials/README.md:10-21]()

## DP-SGD Implementation Workflow

Below is a diagram showing the key components and data flow in the DP-SGD training process as implemented in the tutorial:

```mermaid
flowchart TD
    subgraph "DP-SGD Training Process"
        A["Input Batch"] --> B["Split into Microbatches"]
        B --> C["Compute Per-Example Gradients"]
        C --> D["Clip Gradients (l2_norm_clip)"]
        D --> E["Add Gaussian Noise (noise_multiplier)"]
        E --> F["Aggregate Noisy Gradients"]
        F --> G["Update Model Parameters"]
    end

    subgraph "Privacy Accounting"
        H["Compute Epsilon"] --> I["Report Privacy Budget"]
    end

    G --> H
    
    subgraph "Configuration Parameters"
        J["learning_rate\nl2_norm_clip\nnoise_multiplier\nbatch_size\nmicrobatches"]
    end
    
    J --> B
    J --> D
    J --> E
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:27-40](), [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/README.md:30-52]()

## Model Architecture

The tutorial uses a simple CNN architecture for MNIST digit classification:

```mermaid
flowchart LR
    I["Input (28x28x1)"] --> C1["Conv2D (16 filters)"]
    C1 --> P1["MaxPool2D"]
    P1 --> C2["Conv2D (32 filters)"]
    C2 --> P2["MaxPool2D"]
    P2 --> F["Flatten"]
    F --> D1["Dense (32 units)"]
    D1 --> D2["Dense (10 units)"]
    D2 --> O["Output (Logits)"]
```

Sources: [tutorials/mnist_dpsgd_tutorial_keras.py:96-111](), [tutorials/mnist_dpsgd_tutorial_eager.py:83-92](), [tutorials/mnist_dpsgd_tutorial_keras_model.py:96-111]()

## Key Components in Code

### DP-SGD Optimizer

The heart of the implementation is the DP optimizer that adds noise to clipped gradients:

```mermaid
classDiagram
    class DPGradientDescentGaussianOptimizer {
        +l2_norm_clip: float
        +noise_multiplier: float
        +num_microbatches: int
        +learning_rate: float
        +minimize(loss, global_step)
    }
    
    class DPKerasSGDOptimizer {
        +l2_norm_clip: float
        +noise_multiplier: float
        +num_microbatches: int
        +learning_rate: float
        +get_gradients()
        +apply_gradients()
    }
    
    class DPSequential {
        +l2_norm_clip: float
        +noise_multiplier: float
        +num_microbatches: int
        +layers: List
        +train_step()
    }
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:63-67](), [tutorials/mnist_dpsgd_tutorial_keras.py:114-121](), [tutorials/mnist_dpsgd_tutorial_keras_model.py:113-118]()

## Tutorial Implementation

### Estimator Version

The Estimator-based implementation uses `DPGradientDescentGaussianOptimizer` to handle the differential privacy aspects:

1. **Model Definition**: The model is defined as a CNN using TensorFlow layers.
2. **Loss Function**: The loss is computed individually for each example when using DP-SGD.
3. **DP Optimizer Configuration**: The optimizer is initialized with privacy parameters.
4. **Training Loop**: The model is trained for a specified number of epochs with privacy accounting.

Sources: [tutorials/mnist_dpsgd_tutorial.py:44-93](), [tutorials/mnist_dpsgd_tutorial.py:104-131]()

### Keras Version

The Keras version provides a more modern implementation using the Keras API:

1. **Data Preparation**: MNIST data is loaded and preprocessed.
2. **Model Definition**: A Sequential model is defined with Conv2D, MaxPool2D, and Dense layers.
3. **DP Optimizer**: A `DPKerasSGDOptimizer` is used with privacy parameters.
4. **Training**: The model is trained using Keras' `fit` method.
5. **Privacy Accounting**: Epsilon values are computed and reported.

Sources: [tutorials/mnist_dpsgd_tutorial_keras.py:61-142]()

### Eager Execution Version

The Eager execution version explicitly defines the training loop:

1. **Datasets**: TensorFlow Datasets are created for training and evaluation.
2. **Model Definition**: A Keras Sequential model is defined.
3. **DP Optimizer**: A `DPGradientDescentGaussianOptimizer` is created.
4. **Custom Training Loop**: A manual training loop using `GradientTape` computes and applies gradients.
5. **Evaluation and Privacy Accounting**: Test accuracy and epsilon values are computed regularly.

Sources: [tutorials/mnist_dpsgd_tutorial_eager.py:104-144]()

### Keras Model Version

The Keras Model version uses a specialized `DPSequential` class that has DP functionality built-in:

1. **Model Creation**: A `DPSequential` model is created with privacy parameters.
2. **Optimizer**: A standard Keras optimizer is used since the privacy logic is in the model.
3. **Training and Evaluation**: Standard Keras methods are used for training and evaluation.

Sources: [tutorials/mnist_dpsgd_tutorial_keras_model.py:113-134]()

## Important Parameters

The tutorial uses several key parameters that control the privacy-utility tradeoff:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `learning_rate` | Learning rate for the optimizer | 0.15 |
| `l2_norm_clip` | Maximum L2 norm of gradient updates | 1.0 |
| `noise_multiplier` | Amount of noise added (higher = more privacy) | 1.1 |
| `batch_size` | Number of examples per batch | 256 |
| `microbatches` | Number of splits within each batch | 256 |
| `epochs` | Number of training epochs | 30-60 |

The README provides a table of example configurations with different privacy-utility tradeoffs:

| Learning rate | Noise multiplier | Clipping threshold | Microbatches | Epochs | Privacy ε | Accuracy |
|---------------|------------------|-------------------|--------------|--------|-----------|----------|
| 0.1           | N/A              | N/A               | 256          | 20     | No privacy | 99.0%   |
| 0.25          | 1.3              | 1.5               | 256          | 15     | 1.19      | 95.0%   |
| 0.15          | 1.1              | 1.0               | 256          | 60     | 3.01      | 96.6%   |
| 0.25          | 0.7              | 1.5               | 256          | 45     | 7.10      | 97.0%   |

Sources: [tutorials/README.md:30-52](), [tutorials/README.md:116-129]()

## Privacy Measurement

The tutorial calculates privacy guarantees in terms of (ε, δ)-differential privacy:

```mermaid
flowchart TD
    A["Training Parameters:\n- batch_size\n- noise_multiplier\n- training steps"] --> B["Privacy Accounting"]
    B --> C["Epsilon Calculation\nfor fixed delta (1e-5)"]
    C --> D["Privacy Guarantee Report:\n(ε, δ)-differential privacy"]
```

During training, the privacy budget (ε) is computed and reported for each epoch. As training progresses, ε increases, indicating a higher privacy cost.

Example output:
```
Test accuracy after 1 epochs is: 0.774
For delta=1e-5, the current epsilon is: 1.03

Test accuracy after 60 epochs is: 0.966
For delta=1e-5, the current epsilon is: 3.01
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:122-126](), [tutorials/README.md:54-80](), [tutorials/README.md:84-97]()

## Command-Line Interface for Privacy Budgeting

Before running a complete training session, you can use the `compute_dp_sgd_privacy.py` script to quickly calculate the privacy budget for a given set of parameters:

```
compute_dp_sgd_privacy.py --N=60000 --batch_size=256 --noise_multiplier=1.1 --epochs=60 --delta=1e-5
```

This provides a quick way to explore different parameter configurations without having to run full training sessions.

Sources: [tutorials/README.md:99-112]()

## Running the Tutorial

To run the tutorial with default parameters:

```bash
python mnist_dpsgd_tutorial.py
```

To disable DP-SGD and run with standard SGD:

```bash
python mnist_dpsgd_tutorial.py --dpsgd=False
```

To modify privacy parameters:

```bash
python mnist_dpsgd_tutorial.py --noise_multiplier=1.3 --l2_norm_clip=1.5
```

Sources: [tutorials/mnist_dpsgd_tutorial.py:26-41](), [tutorials/README.md:84-97]()

## Expected Results

With the default parameters (`learning_rate=0.15`, `noise_multiplier=1.1`, `l2_norm_clip=1.0`, `batch_size=256`, `microbatches=256`, `epochs=60`), you can expect:
- Test accuracy: ~96.6%
- Epsilon (privacy budget): ~3.01 (at delta=1e-5)

This represents a good balance between model utility (accuracy) and privacy guarantees. You can adjust the parameters to favor either more privacy (higher `noise_multiplier`, lower `epsilon`) or better accuracy (lower `noise_multiplier`, higher `epsilon`).

Sources: [tutorials/README.md:84-97](), [tutorials/README.md:116-129]()

---

# Page: Advanced Training Techniques

# Advanced Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/dp_query/tree_aggregation.py](tensorflow_privacy/privacy/dp_query/tree_aggregation.py)
- [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py](tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py)
- [tensorflow_privacy/privacy/dp_query/tree_aggregation_query_test.py](tensorflow_privacy/privacy/dp_query/tree_aggregation_query_test.py)
- [tensorflow_privacy/privacy/dp_query/tree_aggregation_test.py](tensorflow_privacy/privacy/dp_query/tree_aggregation_test.py)
- [tensorflow_privacy/privacy/dp_query/tree_range_query.py](tensorflow_privacy/privacy/dp_query/tree_range_query.py)
- [tensorflow_privacy/privacy/dp_query/tree_range_query_test.py](tensorflow_privacy/privacy/dp_query/tree_range_query_test.py)

</details>



This page explores advanced techniques for differentially private training that can provide improved privacy-utility trade-offs compared to basic DP-SGD. The focus is on tree aggregation and adaptive clipping methods, which can offer more efficient use of the privacy budget or better model performance. For basic DP-SGD implementation, see [Model Training with Differential Privacy](#3).

## 1. Tree Aggregation for Differential Privacy

Tree aggregation provides an alternative approach to adding noise in differentially private algorithms, particularly useful for streaming or continual release settings. Unlike standard DP-SGD which adds independent noise at each step, tree aggregation correlates noise across steps to achieve better privacy-utility trade-offs.

### 1.1 Overview and Benefits

Tree aggregation methods can be especially beneficial in:
- Scenarios without data shuffling or subsampling
- Continual learning/streaming data settings
- When privacy epsilon is relatively large
- When the training process requires many steps

The key advantage of tree aggregation is that privacy cost grows logarithmically with the number of steps rather than linearly, enabling longer training while maintaining privacy guarantees.

**Tree Aggregation vs Standard DP-SGD Noise**

```mermaid
flowchart LR
    subgraph "DP-SGD Standard Approach"
        A1["Training Step 1"] --> N1["Independent Noise"]
        A2["Training Step 2"] --> N2["Independent Noise"]
        A3["Training Step 3"] --> N3["Independent Noise"]
        A4["Training Step n"] --> Nn["Independent Noise"]
        N1 --> C1["Cumulative Privacy Cost: O(n)"]
    end
    subgraph "Tree Aggregation Approach"
        B1["Training Step 1"] --> T1["Tree Node Noise"]
        B2["Training Step 2"] --> T2["Tree Node Noise"]
        B3["Training Step 3"] --> T3["Tree Node Noise"]
        B4["Training Step n"] --> Tn["Tree Node Noise"]
        T1 --> C2["Cumulative Privacy Cost: O(log n)"]
    end
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:14-34](), [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:14-23]()

### 1.2 Tree Aggregation Concept

Tree aggregation builds a binary (or higher arity) tree structure where each node contains noise. The key insight is that range sums can be computed using only O(log n) nodes rather than O(n) nodes, reducing the amount of noise needed.

```mermaid
graph TD
    subgraph "Binary Tree Structure"
        R["Root Node: Sum(1-8)"]
        L["Left: Sum(1-4)"]
        R1["Right: Sum(5-8)"]
        LL["Sum(1-2)"]
        LR["Sum(3-4)"]
        RL["Sum(5-6)"]
        RR["Sum(7-8)"]
        L1["1"]
        L2["2"]
        L3["3"]
        L4["4"]
        L5["5"]
        L6["6"]
        L7["7"]
        L8["8"]
        
        R --> L
        R --> R1
        L --> LL
        L --> LR
        R1 --> RL
        R1 --> RR
        LL --> L1
        LL --> L2
        LR --> L3
        LR --> L4
        RL --> L5
        RL --> L6
        RR --> L7
        RR --> L8
    end
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:205-352](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:48-60]()

## 2. Tree Aggregation Implementations

TensorFlow Privacy provides several implementations of tree aggregation for differentially private training:

### 2.1 TreeCumulativeSumQuery

`TreeCumulativeSumQuery` returns private cumulative sums by adding correlated noise through tree aggregation. This approach is well-suited for streaming data where samples arrive sequentially.

```mermaid
classDiagram
    class DPQuery {
        <<interface>>
        +initial_global_state()
        +derive_sample_params()
        +preprocess_record()
        +get_noised_result()
    }
    
    class SumAggregationDPQuery {
        +accumulate_preprocessed_record()
    }
    
    class TreeCumulativeSumQuery {
        +GlobalState
        +clip_fn
        +clip_value
        +record_specs
        +tree_aggregator
        +initial_global_state()
        +derive_sample_params()
        +preprocess_record()
        +get_noised_result()
        +reset_state()
        +build_l2_gaussian_query()
    }
    
    DPQuery <|-- SumAggregationDPQuery
    SumAggregationDPQuery <|-- TreeCumulativeSumQuery
```

Usage example:

```python
# Creating a TreeCumulativeSumQuery with L2 norm clipping and Gaussian noise
query = TreeCumulativeSumQuery.build_l2_gaussian_query(
    clip_norm=1.0,              # L2 norm clipping threshold
    noise_multiplier=1.0,       # Noise multiplier for privacy
    record_specs=record_specs,  # Shape specifications for records
    use_efficient=True          # Use efficient tree aggregation
)
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:48-191](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:216-261]()

### 2.2 TreeResidualSumQuery

`TreeResidualSumQuery` provides an alternative approach that can be used as a drop-in replacement for `GaussianSumQuery`. It returns the residual (difference) between consecutive noised cumulative sums, allowing it to be integrated with existing optimizers.

This approach implements the DP-FTRL algorithm from "Practical and Private (Deep) Learning without Sampling or Shuffling".

```mermaid
flowchart TD
    A["Input: Record"] --> B["Clipping (via clip_fn)"]
    B --> C["TreeResidualSumQuery"]
    C --> D["TreeAggregator/EfficientTreeAggregator"]
    D --> E["Compute Tree Noise"]
    E --> F["Return Residual: sample + current_noise - previous_noise"]
    F --> G["Update Global State"]
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:264-527](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:483-527]()

## 3. Tree Aggregation Core Components

### 3.1 Tree Aggregators

TensorFlow Privacy provides two tree aggregator implementations:

1. **TreeAggregator**: Standard implementation that maintains a buffer of tree nodes for accumulating noise.
2. **EfficientTreeAggregator**: Improved implementation based on "Efficient Use of Differentially Private Binary Trees" that reduces variance.

```mermaid
classDiagram
    class TreeState {
        +level_buffer: tf.Tensor
        +level_buffer_idx: tf.Tensor
        +value_generator_state: Any
    }
    
    class TreeAggregator {
        +value_generator
        +init_state()
        +reset_state()
        +get_cumsum_and_update()
    }
    
    class EfficientTreeAggregator {
        +value_generator
        +init_state()
        +reset_state()
        +get_cumsum_and_update()
    }
    
    class ValueGenerator {
        <<interface>>
        +initialize()
        +next()
    }
    
    class GaussianNoiseGenerator {
        +noise_std
        +specs
        +seed
        +initialize()
        +next()
        +make_state()
    }
    
    ValueGenerator <|-- GaussianNoiseGenerator
    TreeAggregator o-- TreeState
    EfficientTreeAggregator o-- TreeState
    TreeAggregator o-- ValueGenerator
    EfficientTreeAggregator o-- ValueGenerator
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:173-188](), [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:205-352](), [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:355-522]()

### 3.2 GaussianNoiseGenerator

`GaussianNoiseGenerator` produces i.i.d. spherical Gaussian noise shaped according to a nested structure of `tf.TensorSpec`s. This is used by the tree aggregators to add noise to tree nodes.

Key parameters:
- `noise_std`: Standard deviation of the Gaussian noise
- `specs`: Structure specification for the output noise
- `seed`: Optional seed for reproducible noise

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:65-138]()

## 4. Range Queries with Tree Aggregation

### 4.1 TreeRangeSumQuery

`TreeRangeSumQuery` provides an efficient way to make range queries on private data using tree aggregation. This is particularly useful for offline scenarios where all data is available at once.

```mermaid
flowchart LR
    A["Input Data"] --> B["Build Tree Structure"]
    B --> C["Add Noise to Tree Nodes"]
    C --> D["Compute Range Query"]
    D --> E["Noised Range Result"]
    
    subgraph "Inner Query Types"
        F["Central Gaussian"]
        G["Distributed Discrete Gaussian"]
    end
    
    F --> C
    G --> C
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_range_query.py:93-211]()

**Key Benefits of Tree Range Queries:**
- Any range query can be decomposed into O(log n) tree nodes (vs O(n) for naive approach)
- Reduces the amount of noise needed for a given privacy guarantee
- Improves efficiency and utility

Sources: [tensorflow_privacy/privacy/dp_query/tree_range_query.py:14-17](), [tensorflow_privacy/privacy/dp_query/tree_range_query.py:93-101]()

### 4.2 Building Tree Structures

The library provides utility functions to build trees from leaf nodes, which is essential for range queries:

```mermaid
flowchart TD
    A["Leaf Nodes [1,2,3,4]"] --> B["Build Tree"]
    B --> C["Complete Tree Structure"]
    C --> D["Layer 0: [10]"]
    C --> E["Layer 1: [3,7]"]
    C --> F["Layer 2: [1,2,3,4]"]
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_range_query.py:30-90]()

## 5. Integration with DP Training

Below is a diagram showing how tree aggregation can be integrated into a DP training workflow:

```mermaid
sequenceDiagram
    participant Model
    participant Optimizer
    participant TreeQuery
    participant TreeAggregator
    
    Model->>Optimizer: Compute per-example gradients
    Optimizer->>TreeQuery: Clip and accumulate gradients
    TreeQuery->>TreeAggregator: Initialize/update tree state
    TreeAggregator->>TreeAggregator: Add noise using tree structure
    TreeAggregator->>TreeQuery: Return noised cumulative sum/residual
    TreeQuery->>Optimizer: Return noised gradients
    Optimizer->>Model: Apply noised gradients
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:61-73](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:287-301]()

### 5.1 Using Tree Aggregation with Optimizers

Tree aggregation can be used with standard optimizers by replacing the standard `GaussianSumQuery` with either `TreeCumulativeSumQuery` or `TreeResidualSumQuery`. 

**TreeResidualSumQuery** is particularly useful as a drop-in replacement for standard DP-SGD:

```python
# Standard DP-SGD approach
query = GaussianSumQuery(l2_norm_clip=1.0, stddev=noise_multiplier)

# Replacement with tree aggregation
query = TreeResidualSumQuery.build_l2_gaussian_query(
    clip_norm=1.0,
    noise_multiplier=noise_multiplier,
    record_specs=record_specs
)
```

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:264-286]()

## 6. Privacy Accounting

When using tree aggregation methods, the privacy analysis differs from standard DP-SGD. The library provides specialized accountants for tree aggregation:

```python
# Example privacy accounting
orders = [1 + x / 10. for x in range(1, 100)] + list(range(12, 64))
rdp = compute_rdp_tree_restart(noise_multiplier, [steps], orders)
eps = rdp_accountant.get_privacy_spent(orders, rdp, target_delta)[0]
```

The privacy cost scales logarithmically with the number of steps, allowing for longer training with the same privacy budget.

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:22-33]()

## 7. Practical Considerations

### 7.1 When to Use Tree Aggregation

Tree aggregation is most beneficial in these scenarios:
- When shuffling data is not possible or practical
- For streaming data applications
- When training requires many steps
- For continual learning settings

### 7.2 Performance Considerations

- **Memory usage**: Tree aggregators maintain a buffer of O(log T) size, where T is the number of steps
- **Computation overhead**: Slightly higher than standard DP-SGD but scales well
- **Noise level**: Tree aggregation may add more noise to individual steps but results in less noise in cumulative sums

### 7.3 Choosing Between Implementations

- **TreeCumulativeSumQuery**: Use when you need direct access to noised cumulative sums
- **TreeResidualSumQuery**: Use as a drop-in replacement for GaussianSumQuery in existing DP-SGD code
- **EfficientTreeAggregator**: Preferred over standard TreeAggregator due to better variance properties

Sources: [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:216-261](), [tensorflow_privacy/privacy/dp_query/tree_aggregation_query.py:483-527](), [tensorflow_privacy/privacy/dp_query/tree_aggregation.py:355-363]()

---

This document covers the advanced tree aggregation techniques available in TensorFlow Privacy. These methods enable more efficient differentially private training, especially in settings where data cannot be shuffled or when many training steps are required.