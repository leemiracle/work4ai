<!-- source: DeepWiki mcp.deepwiki.com · repo recommenders-team/recommenders · page 2 Algorithms · fetched 2026-11-19 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [examples/00_quick_start/README.md](examples/00_quick_start/README.md)
- [examples/00_quick_start/sar_movielens.ipynb](examples/00_quick_start/sar_movielens.ipynb)
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb](examples/00_quick_start/sar_movielens_with_azureml.ipynb)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb](examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb)
- [examples/06_benchmarks/README.md](examples/06_benchmarks/README.md)
- [examples/06_benchmarks/benchmark_utils.py](examples/06_benchmarks/benchmark_utils.py)
- [examples/06_benchmarks/movielens.ipynb](examples/06_benchmarks/movielens.ipynb)
- [recommenders/__init__.py](recommenders/__init__.py)
- [recommenders/models/fastai/fastai_utils.py](recommenders/models/fastai/fastai_utils.py)
- [tests/smoke/examples/test_notebooks_gpu.py](tests/smoke/examples/test_notebooks_gpu.py)

</details>



This page provides an overview of the recommendation algorithms implemented in the Recommenders library. It covers various algorithm categories, their theoretical foundations, implementation details, and performance characteristics. For information about evaluating these algorithms, see [Evaluation](#3), and for examples of using them in practice, see [Examples and Notebooks](#4).

## Overview of Algorithm Categories

The Recommenders library implements a broad range of recommendation algorithms that can be categorized as follows:

```mermaid
graph TD
    A["Recommendation Algorithms"] --> B["Collaborative Filtering"]
    A --> C["Content-Based Filtering"]
    A --> D["Deep Learning Models"]
    A --> E["Hybrid Models"]
    
    B --> B1["Memory-Based"]
    B --> B2["Model-Based"]
    
    B1 --> B1a["Neighborhood Methods"]
    B1a --> B1a1["SAR"]
    
    B2 --> B2a["Matrix Factorization"]
    B2a --> B2a1["ALS"]
    B2a --> B2a2["SVD"]
    B2a --> B2a3["BPR"]
    B2a --> B2a4["LightFM"]
    
    B2 --> B2b["Neural Networks"]
    B2b --> B2b1["NCF"]
    B2b --> B2b2["FastAI"]
    B2b --> B2b3["LightGCN"]
    
    B2 --> B2c["Probabilistic Models"]
    B2c --> B2c1["RBM"]
    B2c --> B2c2["BiVAE"]
    
    B2 --> B2d["Sequential Models"]
    B2d --> B2d1["SLi-Rec"]
    B2d --> B2d2["GRU"]
    B2d --> B2d3["SASRec"]
    B2d --> B2d4["Caser"]
    
    C --> C1["TF-IDF"]
    C --> C2["Tree-Based Models"]
    C2 --> C2a["LightGBM"]
    C --> C3["Vowpal Wabbit"]
    C --> C4["Knowledge-Aware"]
    C4 --> C4a["DKN"]
    
    D --> D1["News Recommendation"]
    D1 --> D1a["NAML"]
    D1 --> D1b["NRMS"]
    D1 --> D1c["NPA"]
    D1 --> D1d["LSTUR"]
    
    D --> D2["Feature Interaction"]
    D2 --> D2a["xDeepFM"]
    D2 --> D2b["Wide & Deep"]
```

Sources: [README.md:80-118]()

## Algorithm Implementations and Code Structure

The following diagram shows the relationship between algorithm concepts and their implementation in the code repository:

```mermaid
classDiagram
    class CollaborativeFiltering {
        +recommenders.models
    }
    
    class MatrixFactorization {
        +ALS
        +SVD
        +BPR
    }
    
    class NeighborhoodMethods {
        +SAR
    }
    
    class DeepLearning {
        +NCF
        +BiVAE
        +LightGCN
    }
    
    class ContentBased {
        +DKN
        +LightGBM
        +VowpalWabbit
    }
    
    class NewsRecs {
        +NAML
        +NRMS
        +NPA
        +LSTUR
    }
    
    class AlternatingLeastSquares {
        +PySpark Implementation
        +recommenders.models.spark
    }
    
    class SingularValueDecomposition {
        +Surprise Implementation
        +recommenders.models.surprise
    }
    
    class SimpleAlgorithmForRecommendation {
        +Python Single-Node
        +recommenders.models.sar
    }
    
    class NeuralCollaborativeFiltering {
        +TensorFlow/PyTorch
        +recommenders.models.ncf
    }
    
    class LightGraphConvolutionNetwork {
        +TensorFlow
        +recommenders.models.deeprec.models.graphrec
    }
    
    CollaborativeFiltering --> MatrixFactorization
    CollaborativeFiltering --> NeighborhoodMethods
    CollaborativeFiltering --> DeepLearning
    
    MatrixFactorization --> AlternatingLeastSquares
    MatrixFactorization --> SingularValueDecomposition
    
    NeighborhoodMethods --> SimpleAlgorithmForRecommendation
    
    DeepLearning --> NeuralCollaborativeFiltering
    DeepLearning --> LightGraphConvolutionNetwork
```

Sources: [examples/06_benchmarks/movielens.ipynb:90-140](), [examples/06_benchmarks/benchmark_utils.py:10-67]()

## Collaborative Filtering Algorithms

Collaborative filtering algorithms make recommendations based on user behavior patterns without requiring additional features about users or items. These algorithms leverage collective preferences expressed through user-item interactions.

### Simple Algorithm for Recommendation (SAR)

SAR is a fast, scalable, memory-based neighborhood algorithm that generates personalized recommendations based on user transaction history. It works by:

1. Computing an item co-occurrence matrix based on user-item interactions
2. Calculating item similarity using metrics like Jaccard, lift, or count
3. Building a user affinity matrix that captures user-item relationships
4. Generating recommendations by multiplying the user affinity matrix with the item similarity matrix

Key features:
- Provides easily explainable recommendations
- Handles "cold items" and "semi-cold users"
- Supports time decay to prioritize recent interactions
- Fast training and inference

```python
# Example of SAR instantiation
model = SAR(
    col_user="userID",
    col_item="itemID",
    col_rating="rating",
    col_timestamp="timestamp",
    similarity_type="jaccard", 
    time_decay_coefficient=30, 
    timedecay_formula=True,
    normalize=True
)
```

Sources: [examples/00_quick_start/sar_movielens.ipynb:15-32](), [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:27-87]()

### Alternating Least Squares (ALS)

ALS is a matrix factorization algorithm that works by decomposing the user-item interaction matrix into low-rank user and item factor matrices. It alternates between fixing the user factors and solving for item factors, and then fixing item factors and solving for user factors.

Key features:
- Implemented using PySpark for distributed computing
- Handles sparse data efficiently
- Supports implicit feedback
- Regularization to prevent overfitting

```python
# Example of ALS parameters
als_params = {
    "rank": 10,
    "maxIter": 20,
    "implicitPrefs": False,
    "alpha": 0.1,
    "regParam": 0.05,
    "coldStartStrategy": "drop",
    "nonnegative": False,
    "userCol": "userID",
    "itemCol": "itemID",
    "ratingCol": "rating",
}
```

Sources: [examples/06_benchmarks/movielens.ipynb:266-276](), [examples/06_benchmarks/benchmark_utils.py:74-92]()

### Singular Value Decomposition (SVD)

SVD is a matrix factorization technique implemented in the Surprise library. Unlike ALS, Surprise's SVD additionally models user and item biases and uses stochastic gradient descent for optimization.

The prediction formula is:
```
r̂ui = μ + bu + bi + qiᵀpu
```

where:
- μ is the global average rating
- bu is the user bias
- bi is the item bias
- qi and pu are item and user factors

Key features:
- Models user and item biases
- Uses SGD for optimization
- Regularization to prevent overfitting
- Good for explicit feedback datasets

Sources: [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb:16-60](), [examples/06_benchmarks/benchmark_utils.py:142-177]()

### Neural Collaborative Filtering (NCF)

NCF is a neural network-based approach that combines matrix factorization with multi-layer perceptrons to model user-item interactions. It can capture complex non-linear relationships that traditional matrix factorization might miss.

Key variants implemented:
- Generalized Matrix Factorization (GMF)
- Multi-Layer Perceptron (MLP)
- Neural Matrix Factorization (NeuMF)

```python
# Example of NCF parameters
ncf_params = {
    "model_type": "NeuMF",
    "n_factors": 4,
    "layer_sizes": [16, 8, 4],
    "n_epochs": 15,
    "batch_size": 1024,
    "learning_rate": 1e-3,
    "verbose": 10
}
```

Sources: [examples/06_benchmarks/movielens.ipynb:306-316](), [examples/06_benchmarks/benchmark_utils.py:253-299]()

### Bayesian Personalized Ranking (BPR)

BPR is a pairwise learning-to-rank approach designed for implicit feedback. Rather than predicting absolute ratings, it models the probability that a user prefers one item over another.

Key features:
- Optimized for ranking rather than rating prediction
- Uses a Bayesian pairwise ranking objective
- Implemented in the Cornac library
- Effective for implicit feedback scenarios

```python
# Example of BPR parameters
bpr_params = {
    "k": 200,
    "max_iter": 200,
    "learning_rate": 0.01,
    "lambda_reg": 1e-3,
    "seed": 42,
    "verbose": False
}
```

Sources: [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb:87-201](), [examples/06_benchmarks/movielens.ipynb:316-323]()

### Bilateral Variational Autoencoder (BiVAE)

BiVAE is a probabilistic generative model for collaborative filtering based on variational autoencoders. It models user-item interactions from both user and item perspectives.

Key features:
- Generative approach to collaborative filtering
- Handles both explicit and implicit feedback
- Robust to sparse data
- Implemented in the Cornac library

```python
# Example of BiVAE parameters
bivae_params = {
    "k": 100,
    "encoder_structure": [200],
    "act_fn": "tanh",
    "likelihood": "pois",
    "n_epochs": 500,
    "batch_size": 1024,
    "learning_rate": 0.001,
    "seed": 42,
    "use_gpu": True,
    "verbose": False
}
```

Sources: [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb:100-185](), [examples/06_benchmarks/movielens.ipynb:324-336]()

### Light Graph Convolution Network (LightGCN)

LightGCN is a graph neural network-based approach that simplifies graph convolution operations for collaborative filtering. It models the user-item interaction matrix as a bipartite graph and learns user and item embeddings through message passing.

Key features:
- Simplifies GCN design for recommendation
- Removes feature transformation and non-linear activation
- Captures higher-order user-item relationships
- Implemented using TensorFlow

```python
# Example of LightGCN parameters
lightgcn_param = {
    "model_type": "lightgcn",
    "n_layers": 3,
    "batch_size": 1024,
    "embed_size": 64,
    "decay": 0.0001,
    "epochs": 20,
    "learning_rate": 0.005,
    "eval_epoch": 5,
    "top_k": 10,
    "metrics": ["recall", "ndcg", "precision", "map"],
    "save_model": False,
    "MODEL_DIR": ".",
}
```

Sources: [examples/06_benchmarks/movielens.ipynb:338-351](), [examples/06_benchmarks/benchmark_utils.py:355-372]()

## Content-Based Filtering Algorithms

Content-based filtering algorithms make recommendations based on item features and user preferences, rather than relying solely on user-item interaction patterns.

### Deep Knowledge-Aware Network (DKN)

DKN is a deep learning model for news recommendation that incorporates knowledge graph information to enhance content understanding. It uses a CNN architecture to process text and entity features.

Key features:
- Integrates knowledge graph information
- Uses dual channels for words and entities
- Attention mechanism to model user interests
- Implemented using TensorFlow

Sources: [README.md:91-92]()

### LightGBM

LightGBM is a gradient boosting framework that uses tree-based learning algorithms. In recommendation systems, it can be used to predict user-item interactions based on features.

Key features:
- Efficient gradient-based optimization
- Handles numerical and categorical features
- Fast training and prediction
- Supports distributed computing

Sources: [README.md:94-95]()

### Vowpal Wabbit (VW)

Vowpal Wabbit is a fast online machine learning library that supports various algorithms for recommendation tasks. It's particularly useful for scenarios with constantly changing features.

Key features:
- Online learning capability
- Low memory footprint
- Fast training and inference
- Supports contextual bandits for exploration

Sources: [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb:27-53]()

## Deep Learning Models for News Recommendation

The library includes several specialized deep learning models for news recommendation:

```mermaid
graph TD
    A["News Recommendation Models"] --> B["NAML"]
    A --> C["NRMS"]
    A --> D["NPA"]
    A --> E["LSTUR"]
    
    B["NAML: Neural News Recommendation with\nAttentive Multi-View Learning"] --> B1["Multi-view learning with attention"]
    
    C["NRMS: Neural News Recommendation with\nMulti-Head Self-Attention"] --> C1["Multi-head self-attention for news and user encoding"]
    
    D["NPA: Neural News Recommendation with\nPersonalized Attention"] --> D1["Personalized attention mechanism"]
    
    E["LSTUR: Neural News Recommendation with\nLong- and Short-term User Representations"] --> E1["Modeling both long and short-term user interests"]

    B1 --> F["TensorFlow Implementation"]
    C1 --> F
    D1 --> F
    E1 --> F
```

Sources: [README.md:100-104]()

## Benchmarking and Algorithm Comparison

The library provides benchmarking tools to compare algorithm performance on standard datasets. Below is a summary of performance metrics for different algorithms on the MovieLens 100k dataset:

| Algorithm | MAP | nDCG@k | Precision@k | Recall@k | RMSE | MAE | R² | Explained Variance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ALS | 0.004732 | 0.044239 | 0.048462 | 0.017796 | 0.965038 | 0.753001 | 0.255647 | 0.251648 |
| BiVAE | 0.146126 | 0.475077 | 0.411771 | 0.219145 | N/A | N/A | N/A | N/A |
| BPR | 0.132478 | 0.441997 | 0.388229 | 0.212522 | N/A | N/A | N/A | N/A |
| FastAI | 0.025503 | 0.147866 | 0.130329 | 0.053824 | 0.943084 | 0.744337 | 0.285308 | 0.287671 |
| LightGCN | 0.088526 | 0.419846 | 0.379626 | 0.144336 | N/A | N/A | N/A | N/A |
| NCF | 0.107720 | 0.396118 | 0.347296 | 0.180775 | N/A | N/A | N/A | N/A |
| SAR | 0.110591 | 0.382461 | 0.330753 | 0.176385 | 1.253805 | 1.048484 | -0.569363 | 0.030474 |
| SVD | 0.012873 | 0.095930 | 0.091198 | 0.032783 | 0.938681 | 0.742690 | 0.291967 | 0.291971 |

The evaluation metrics include:
- Rating metrics: RMSE, MAE, R², Explained Variance
- Ranking metrics: MAP, nDCG@k, Precision@k, Recall@k

```mermaid
classDiagram
    class EvaluationModule {
        +recommenders.evaluation
    }
    
    class PythonMetrics {
        +recommenders.evaluation.python_evaluation
        +rmse()
        +mae()
        +rsquared()
        +map_at_k()
        +ndcg_at_k()
        +precision_at_k()
        +recall_at_k()
    }
    
    class SparkMetrics {
        +recommenders.evaluation.spark_evaluation
        +SparkRatingEvaluation
        +SparkRankingEvaluation
    }
    
    EvaluationModule --> PythonMetrics
    EvaluationModule --> SparkMetrics
```

Sources: [README.md:130-142](), [examples/06_benchmarks/movielens.ipynb:375-466]()

## Algorithm Selection Guide

When selecting an algorithm for a specific recommendation task, consider:

1. **Data characteristics**:
   - For sparse data: ALS, SAR, BiVAE
   - For dense data: SVD, LightGBM, NCF

2. **Feedback type**:
   - Explicit feedback (ratings): ALS, SVD, FastAI
   - Implicit feedback (clicks, views): BPR, NCF, SAR, LightGCN

3. **Computational resources**:
   - Limited resources: SAR, SVD, VW
   - Distributed computing: ALS, LightGBM
   - GPU acceleration: NCF, BiVAE, LightGCN

4. **Domain-specific needs**:
   - News recommendation: DKN, NAML, NRMS, NPA, LSTUR
   - E-commerce: SAR, ALS, xDeepFM
   - Movie/product recommendation: NCF, LightGCN, SVD

5. **Explainability requirements**:
   - High explainability: SAR, LightGBM
   - Lower explainability: Deep learning models (NCF, BiVAE)

Sources: [examples/06_benchmarks/README.md:3-14](), [examples/00_quick_start/README.md:3-42]()

## Contributing New Algorithms

To contribute new algorithms to the repository, consider the following guidelines:

1. Don't add algorithms that are already implemented unless you're providing a more optimal implementation or migrating from TensorFlow to PyTorch
2. Prioritize minimal code over adding full libraries
3. Include a notebook demonstrating how to use the model
4. Add appropriate unit tests and functional tests
5. Consider adding both CPU and PySpark versions for metrics

For more detailed contribution guidelines, see the [Contribution Guidelines document](#5.3).

Sources: [CONTRIBUTING.md:47-72]()

---

