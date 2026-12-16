<!-- source: DeepWiki mcp.deepwiki.com · repo recommenders-team/recommenders · page 4 Examples and Notebooks · fetched 2026-11-19 -->

# Examples and Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [examples/00_quick_start/README.md](examples/00_quick_start/README.md)
- [recommenders/__init__.py](recommenders/__init__.py)

</details>



This page provides an overview of the examples and notebooks in the Recommenders repository, which demonstrate how to build, evaluate, and deploy recommendation systems using the library's tools and algorithms. These examples serve as practical guides for implementing various recommendation approaches, from quick start demonstrations to in-depth implementations.

For information on installation and setup requirements to run these examples, see [Installation and Setup](#1.1).

## Organization of Examples

The examples in the Recommenders repository are organized according to the typical workflow for building recommendation systems:

```mermaid
graph TD
    subgraph "Example Organization"
        A["Examples"] --> B["00_quick_start"]
        A --> C["01_prepare_data"]
        A --> D["02_model"]
        A --> E["03_evaluate"]
        A --> F["04_model_select_and_optimize"]
        A --> G["05_operationalize"]
        A --> H["06_benchmarks"]
        
        B --> B1["Simple end-to-end examples"]
        
        C --> C1["Data Loading"]
        C --> C2["Data Splitting"]
        C --> C3["Data Processing"]
        
        D --> D1["model_collaborative_filtering"]
        D --> D2["model_content_based_filtering"]
        
        E --> E1["Rating Metrics"]
        E --> E2["Ranking Metrics"]
        E --> E3["Diversity Metrics"]
        
        F --> F1["Hyperparameter Tuning"]
        F --> F2["Model Comparison"]
        
        G --> G1["AzureML Deployment"]
        G --> G2["Batch Scoring"]
        
        H --> H1["Algorithm Benchmarks"]
    end
```

Sources: [README.md:30-36]()

## Quick Start Examples

The Quick Start examples provide simple demonstrations of various algorithms, showing end-to-end recommendation pipelines with minimal code. These notebooks are ideal for users who want to quickly understand how to implement a specific algorithm.

The table below shows the main quick start examples available:

| Notebook | Algorithm | Dataset | Environment | Description |
|----------|-----------|---------|------------|-------------|
| als_movielens.ipynb | ALS | MovieLens | PySpark | Matrix factorization with Alternating Least Squares |
| sar_movielens.ipynb | SAR | MovieLens | Python CPU | Simple Algorithm for Recommendation |
| ncf_movielens.ipynb | NCF | MovieLens | Python CPU/GPU | Neural Collaborative Filtering |
| dkn_MIND.ipynb | DKN | MIND | Python CPU/GPU | Deep Knowledge-Aware Network for news recommendation |
| lightgbm_tinycriteo.ipynb | LightGBM | Criteo | Python CPU | Gradient Boosting Tree for prediction |
| xdeepfm_criteo.ipynb | xDeepFM | Criteo | Python CPU/GPU | Extreme Deep Factorization Machine |
| sequential_recsys_amazondataset.ipynb | A2SVD, Caser, GRU, NextItNet, SLi-Rec | Amazon | Python CPU/GPU | Sequential recommendation models |

Sources: [README.md:32-36](), [examples/00_quick_start/README.md:1-42]()

## Example Workflow Flow

The following diagram illustrates the typical workflow found in most examples, showing how components from the repository are used in each step:

```mermaid
flowchart LR
    subgraph "Example Workflow"
        A["Data Loading"] --> B["Data Splitting"]
        B --> C["Model Creation"]
        C --> D["Model Training"]
        D --> E["Evaluation"]
        E --> F["Hyperparameter Tuning"]
        F --> G["Operationalization"]
        
        A1["recommenders.datasets"] --> A
        B1["recommenders.evaluation.python_evaluation"] --> B
        C1["recommenders.models"] --> C
        D1["recommenders.models"] --> D
        E1["recommenders.evaluation"] --> E
        F1["recommenders.tuning"] --> F
        G1["recommenders.utils.notebook_utils"] --> G
    end
```

Sources: [README.md:30-38]()

## Mapping Algorithms to Example Notebooks

This diagram maps the main recommendation algorithms to their respective example notebooks:

```mermaid
graph TD
    subgraph "Algorithm to Notebook Mapping"
        A["Recommendation Algorithms"] --> B["Collaborative Filtering"]
        A --> C["Content-Based Filtering"]
        A --> D["Sequential Recommendation"]
        
        B --> B1["ALS"]
        B --> B2["SAR"]
        B --> B3["NCF"]
        B --> B4["SVD"]
        B --> B5["LightGCN"]
        
        C --> C1["DKN"]
        C --> C2["LightGBM"]
        C --> C3["TF-IDF"]
        
        D --> D1["SLi-Rec"]
        D --> D2["GRU4Rec"]
        D --> D3["SASRec"]
        D --> D4["Caser"]
        
        B1 --> B1a["examples/00_quick_start/als_movielens.ipynb"]
        B1 --> B1b["examples/02_model_collaborative_filtering/als_deep_dive.ipynb"]
        
        B2 --> B2a["examples/00_quick_start/sar_movielens.ipynb"] 
        B2 --> B2b["examples/02_model_collaborative_filtering/sar_deep_dive.ipynb"]
        
        B3 --> B3a["examples/00_quick_start/ncf_movielens.ipynb"]
        B3 --> B3b["examples/02_model_collaborative_filtering/ncf_deep_dive.ipynb"]
        
        B5 --> B5a["examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb"]
        
        C1 --> C1a["examples/00_quick_start/dkn_MIND.ipynb"]
        C1 --> C1b["examples/02_model_content_based_filtering/dkn_deep_dive.ipynb"]
        
        C2 --> C2a["examples/00_quick_start/lightgbm_tinycriteo.ipynb"]
        
        C3 --> C3a["examples/00_quick_start/tfidf_covid.ipynb"]
        
        D1 --> D1a["examples/00_quick_start/sequential_recsys_amazondataset.ipynb"]
    end
```

Sources: [README.md:80-118]()

## Example Categories

### Data Preparation Examples

The data preparation examples demonstrate how to load, process, and split data for recommendation systems:

- Loading datasets (MovieLens, Criteo, MIND, etc.)
- Data splitting strategies (random, chronological, stratified)
- Feature engineering techniques
- Data preprocessing and normalization

Sources: [README.md:32]()

### Model Building Examples

The model building examples are organized by algorithm type and show how to implement different recommendation approaches:

#### Collaborative Filtering

Examples that demonstrate algorithms using user-item interactions:

- Matrix Factorization approaches (ALS, SVD)
- Neural Collaborative Filtering (NCF)
- Graph-based methods (LightGCN)
- Memory-based methods (SAR)

#### Content-Based Filtering

Examples that use item or user features:

- Knowledge-aware methods (DKN)
- Tree-based methods (LightGBM)
- Text-based methods (TF-IDF)

#### Deep Learning Models

Examples showcasing advanced neural network architectures:

- News recommendation models (NAML, NRMS, LSTUR, NPA)
- Sequential recommendation models (SLi-Rec, GRU4Rec, SASRec)
- Hybrid models (Wide & Deep, xDeepFM)

Sources: [README.md:33-34](), [README.md:80-118]()

### Evaluation Examples

The evaluation examples demonstrate how to assess recommendation model performance:

- Rating prediction metrics (RMSE, MAE, R²)
- Ranking metrics (Precision@k, Recall@k, NDCG@k, MAP@k)
- Diversity metrics (coverage, novelty, serendipity)

Sources: [README.md:34]()

### Model Selection and Optimization Examples

These examples show how to tune and optimize recommendation models:

- Hyperparameter tuning techniques
- Model selection strategies
- Cross-validation approaches

Sources: [README.md:35]()

### Operationalization Examples

Examples demonstrating how to deploy recommendation models to production:

- Deployment on Azure Machine Learning
- Batch scoring pipelines
- Real-time recommendation APIs

Sources: [README.md:36]()

## Benchmarks

The benchmarks provide standardized comparisons of algorithm performance on common datasets:

```mermaid
graph TD
    subgraph "Benchmark Structure"
        A["Benchmarks"] --> B["Dataset Preparation"]
        B --> C["Algorithm Training"]
        C --> D["Performance Evaluation"]
        D --> E["Metric Comparison"]
        
        F["examples/06_benchmarks/movielens.ipynb"] -.-> A
        
        G["MovieLens Dataset"] -.-> B
        
        H["ALS, SAR, NCF, BiVAE, BPR, FastAI, LightGCN, SVD"] -.-> C
        
        I["MAP, nDCG@k, Precision@k, Recall@k, RMSE, MAE, R²"] -.-> D
    end
```

The [movielens benchmark notebook](examples/06_benchmarks/movielens.ipynb) evaluates multiple algorithms on the MovieLens dataset, allowing users to compare performance across different metrics.

Benchmark results for the MovieLens 100k dataset (as of repository version 1.2.1):

| Algorithm | MAP | nDCG@k | Precision@k | Recall@k | RMSE | MAE |
|-----------|-----|--------|-------------|----------|------|-----|
| ALS | 0.004732 | 0.044239 | 0.048462 | 0.017796 | 0.965038 | 0.753001 |
| BiVAE | 0.146126 | 0.475077 | 0.411771 | 0.219145 | N/A | N/A |
| BPR | 0.132478 | 0.441997 | 0.388229 | 0.212522 | N/A | N/A |
| FastAI | 0.025503 | 0.147866 | 0.130329 | 0.053824 | 0.943084 | 0.744337 |
| LightGCN | 0.088526 | 0.419846 | 0.379626 | 0.144336 | N/A | N/A |
| NCF | 0.107720 | 0.396118 | 0.347296 | 0.180775 | N/A | N/A |
| SAR | 0.110591 | 0.382461 | 0.330753 | 0.176385 | 1.253805 | 1.048484 |
| SVD | 0.012873 | 0.095930 | 0.091198 | 0.032783 | 0.938681 | 0.742690 |

Sources: [README.md:128-142]()

## Running the Examples

### Setup Requirements

To run the examples, you need to set up your environment with the necessary dependencies:

1. **Core Package** (CPU examples): `pip install recommenders`
2. **GPU Package** (GPU-accelerated examples): `pip install recommenders[gpu]`
3. **Spark Package** (Spark-based examples): `pip install recommenders[spark]`
4. **Experimental Features**: `pip install recommenders[experimental]`

For detailed setup instructions, refer to the [Setup Guide](SETUP.md).

Sources: [README.md:44-69](), [SETUP.md:11-18]()

### Environment Selection

Examples are designed to run in different environments based on the algorithm type:

```mermaid
flowchart TD
    subgraph "Environment Selection"
        A["Select Example"] --> B{"Determine Environment"}
        
        B -->|"ALS, SAR (PySpark)"| C["Spark Environment"]
        B -->|"NCF, DKN, xDeepFM (GPU accelerated)"| D["GPU Environment"]
        B -->|"SAR, SVD, LightGBM (CPU)"| E["CPU Environment"]
        
        C --> F["pip install recommenders[spark]"]
        D --> G["pip install recommenders[gpu]"]
        E --> H["pip install recommenders"]
        
        F & G & H --> I["Run Example"]
    end
```

When running examples, make sure to use the appropriate environment:

- **CPU Examples**: Core package with standard Python environment
- **GPU Examples**: GPU package with CUDA support
- **Spark Examples**: Spark package with a configured Spark environment

Sources: [README.md:56-69](), [SETUP.md:20-52]()

## Contributing New Examples

If you want to contribute new examples to the Recommenders repository, follow these guidelines:

1. Ensure the example demonstrates a useful recommendation technique
2. Make sure the notebook is well-documented with comments and markdown explanations
3. Include information about the dataset, algorithm, and expected outcomes
4. Add appropriate evaluation metrics for the recommendation task
5. Test the notebook to ensure it runs without errors

For more details on contributing, see the [Development and Contribution](#5) page.

Sources: [CONTRIBUTING.md:40-71]()

## Example Resources

The examples use several key resources from the Recommenders library:

1. **Datasets**: Standard recommendation datasets like MovieLens, Criteo, and MIND
2. **Evaluation Metrics**: Functions for measuring recommendation quality
3. **Algorithm Implementations**: Ready-to-use recommendation algorithms
4. **Utilities**: Helper functions for data processing and visualization

The examples serve as both educational resources for learning about recommendation systems and practical starting points for building custom recommendation solutions.

Sources: [README.md:38]()

---

