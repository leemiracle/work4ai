<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/privacy · page 2 Core Components · fetched 2026-11-28 -->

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

