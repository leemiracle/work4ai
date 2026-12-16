<!-- source: DeepWiki mcp.deepwiki.com · repo recommenders-team/recommenders · page 3 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_documentation.yml](.github/workflows/update_documentation.yml)
- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)
- [examples/02_model_collaborative_filtering/als_deep_dive.ipynb](examples/02_model_collaborative_filtering/als_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb](examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb)
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)
- [examples/05_operationalize/als_movie_o16n.ipynb](examples/05_operationalize/als_movie_o16n.ipynb)
- [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py)
- [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py)
- [recommenders/models/deeprec/models/sequential/rnn_cell_implement.py](recommenders/models/deeprec/models/sequential/rnn_cell_implement.py)
- [recommenders/models/rlrmc/RLRMCdataset.py](recommenders/models/rlrmc/RLRMCdataset.py)
- [recommenders/utils/constants.py](recommenders/utils/constants.py)
- [recommenders/utils/spark_utils.py](recommenders/utils/spark_utils.py)
- [tests/unit/recommenders/evaluation/test_spark_evaluation.py](tests/unit/recommenders/evaluation/test_spark_evaluation.py)

</details>



The Evaluation component in the Recommenders library provides comprehensive tools and metrics for assessing the performance of recommendation systems. This page describes the evaluation metrics available in the library, how to use them, and how they fit into the overall recommender system development workflow.

The Evaluation module includes both Python and Spark implementations of common evaluation metrics, supporting both small-scale and large-scale distributed evaluation scenarios. It covers a wide range of evaluation approaches, from traditional rating and ranking metrics to more advanced diversity and coverage metrics.

## Overview of Evaluation in Recommenders

Evaluation is a critical step in developing effective recommendation systems. The Recommenders library provides three main categories of evaluation metrics:

1. **Rating metrics**: Assess how accurately a model predicts user ratings
2. **Ranking metrics**: Evaluate how well a model ranks items for users
3. **Diversity metrics**: Measure properties beyond accuracy, such as coverage, novelty, and serendipity

```mermaid
flowchart TB
    subgraph "Evaluation Workflow"
        Train["Train Model"] --> Predict["Generate Predictions"]
        Predict --> Evaluate["Evaluate Performance"]
        Evaluate --> Refine["Refine Model"]
        Refine --> Train
    end

    subgraph "Evaluation Metrics"
        Evaluate --> RatingMetrics["Rating Metrics"]
        Evaluate --> RankingMetrics["Ranking Metrics"]
        Evaluate --> DiversityMetrics["Diversity Metrics"]

        RatingMetrics --> RMSE["RMSE"]
        RatingMetrics --> MAE["MAE"]
        RatingMetrics --> RSQ["R-squared"]
        RatingMetrics --> ExpVar["Explained Variance"]

        RankingMetrics --> Precision["Precision@k"]
        RankingMetrics --> Recall["Recall@k"]
        RankingMetrics --> NDCG["NDCG@k"]
        RankingMetrics --> MAP["MAP@k"]

        DiversityMetrics --> Coverage["Coverage"]
        DiversityMetrics --> Novelty["Novelty"]
        DiversityMetrics --> Diversity["Diversity"]
        DiversityMetrics --> Serendipity["Serendipity"]
    end
```

Sources: [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py), [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py), [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)

## Core Evaluation Classes and Functions

The evaluation module provides two main implementations: one for Python and one for Spark. Both implementations offer similar functionality but are optimized for different scales of data.

```mermaid
classDiagram
    class SparkRatingEvaluation {
        +rating_true: DataFrame
        +rating_pred: DataFrame
        +rmse()
        +mae()
        +rsquared()
        +exp_var()
    }

    class SparkRankingEvaluation {
        +rating_true: DataFrame
        +rating_pred: DataFrame
        +k: int
        +precision_at_k()
        +recall_at_k()
        +ndcg_at_k()
        +map()
        +map_at_k()
    }

    class SparkDiversityEvaluation {
        +train_df: DataFrame
        +reco_df: DataFrame
        +catalog_coverage()
        +distributional_coverage()
        +novelty()
        +diversity()
        +serendipity()
    }

    class PythonEvaluation {
        +rating_true: DataFrame
        +rating_pred: DataFrame
        +rmse()
        +mae()
        +rsquared()
        +precision_at_k()
        +recall_at_k()
        +ndcg_at_k()
        +map()
        +map_at_k()
    }
```

Sources: [recommenders/evaluation/python_evaluation.py:32-58](recommenders/evaluation/python_evaluation.py:32-58), [recommenders/evaluation/spark_evaluation.py:32-125](recommenders/evaluation/spark_evaluation.py:32-125), [recommenders/evaluation/spark_evaluation.py:169-346](recommenders/evaluation/spark_evaluation.py:169-346), [recommenders/evaluation/spark_evaluation.py:488-606](recommenders/evaluation/spark_evaluation.py:488-606)

## Rating Metrics

Rating metrics measure how accurately a model predicts the actual ratings users would give to items. These are particularly useful for explicit feedback scenarios where actual rating values are available.

| Metric | Description | Function | 
|--------|-------------|----------|
| RMSE | Root Mean Squared Error measures the square root of the average squared difference between predicted and actual ratings. Lower values indicate better performance. | `rmse()` |
| MAE | Mean Absolute Error measures the average absolute difference between predicted and actual ratings. Lower values indicate better performance. | `mae()` |
| R-squared | Coefficient of determination that measures how well the model explains variance in the data. Values range from 0 to 1, with higher values indicating better performance. | `rsquared()` |
| Explained Variance | Measures the proportion of variance in the data that is explained by the model. Values range from 0 to 1, with higher values indicating better performance. | `exp_var()` |

Sources: [recommenders/evaluation/python_evaluation.py:165-294](recommenders/evaluation/python_evaluation.py:165-294), [recommenders/evaluation/spark_evaluation.py:126-166](recommenders/evaluation/spark_evaluation.py:126-166)

## Ranking Metrics

Ranking metrics evaluate how well a model ranks items for users, which is particularly relevant for recommendation tasks where the goal is to present users with a ranked list of items.

| Metric | Description | Function |
|--------|-------------|----------|
| Precision@k | The proportion of recommended items in the top-k set that are relevant. | `precision_at_k()` |
| Recall@k | The proportion of relevant items that are present in the top-k recommendations. | `recall_at_k()` |
| R-precision@k | The precision at the R-th position, where R is the number of relevant items for a user. | `r_precision_at_k()` |
| NDCG@k | Normalized Discounted Cumulative Gain measures the ranking quality by giving higher weights to relevant items appearing higher in the recommendation list. | `ndcg_at_k()` |
| MAP@k | Mean Average Precision at k calculates the mean of average precision for each user. | `map_at_k()` |

Sources: [recommenders/evaluation/python_evaluation.py:448-835](recommenders/evaluation/python_evaluation.py:448-835), [recommenders/evaluation/spark_evaluation.py:304-357](recommenders/evaluation/spark_evaluation.py:304-357)

## Diversity Metrics

Diversity metrics go beyond accuracy to measure other qualities of recommendation systems that are important for user satisfaction, such as how diverse, novel, or surprising the recommendations are.

| Metric | Description | Function |
|--------|-------------|----------|
| Catalog Coverage | The proportion of items from the catalog that appear in recommendations to any user. | `catalog_coverage()` |
| Distributional Coverage | Measures how equally different items are recommended across all users. | `distributional_coverage()` |
| Novelty | Measures how "unpopular" or surprising recommended items are, based on the assumption that recommending less popular items can be more valuable. | `novelty()` |
| Diversity | Measures the dissimilarity between items in the recommendation list. | `diversity()` |
| Serendipity | Measures the "unexpectedness" of relevant recommendations. | `serendipity()` |

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:50-129](examples/03_evaluate/als_movielens_diversity_metrics.ipynb:50-129), [recommenders/evaluation/spark_evaluation.py:488-606](recommenders/evaluation/spark_evaluation.py:488-606)

## Python vs Spark Implementation

The library provides two separate implementations for evaluation metrics:

1. **Python Implementation** (`python_evaluation.py`): 
   - Suited for smaller datasets that fit in memory
   - Uses pandas DataFrames
   - Simple to use in standard Python environments

2. **Spark Implementation** (`spark_evaluation.py`):
   - Optimized for large-scale distributed processing
   - Uses Spark DataFrames
   - Leverages Spark's distributed computing capabilities
   - Particularly useful for enterprise-scale recommendation systems

```mermaid
flowchart LR
    Input["Input Data"] --> Decision{"Dataset Size?"}
    Decision -->|Small to Medium| Python["Python Evaluation"]
    Decision -->|Large| Spark["Spark Evaluation"]
    
    Python --> PythonMetrics["
        - rmse
        - mae
        - rsquared
        - precision_at_k
        - recall_at_k
        - ndcg_at_k
        - map_at_k
    "]
    
    Spark --> SparkClasses["
        - SparkRatingEvaluation
        - SparkRankingEvaluation
        - SparkDiversityEvaluation
    "]
```

Sources: [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py), [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py)

## Usage Examples

### Rating Evaluation (Spark)

```python
# Import the evaluator
from recommenders.evaluation.spark_evaluation import SparkRatingEvaluation

# Create evaluator instance
evaluator = SparkRatingEvaluation(
    rating_true=test_df,
    rating_pred=prediction_df,
    col_user=COL_USER,
    col_item=COL_ITEM,
    col_rating=COL_RATING,
    col_prediction="prediction"
)

# Calculate metrics
rmse = evaluator.rmse()
mae = evaluator.mae()
r2 = evaluator.rsquared()
exp_var = evaluator.exp_var()

print(f"RMSE: {rmse}")
print(f"MAE: {mae}")
print(f"R-squared: {r2}")
print(f"Explained variance: {exp_var}")
```

### Ranking Evaluation (Spark)

```python
# Import the evaluator
from recommenders.evaluation.spark_evaluation import SparkRankingEvaluation

# Create evaluator instance
evaluator = SparkRankingEvaluation(
    rating_true=test_df,
    rating_pred=top_k_df,
    k=TOP_K,
    relevancy_method="top_k",
    col_user=COL_USER,
    col_item=COL_ITEM,
    col_rating=COL_RATING,
    col_prediction="prediction"
)

# Calculate metrics
precision = evaluator.precision_at_k()
recall = evaluator.recall_at_k()
ndcg = evaluator.ndcg_at_k()
map_k = evaluator.map_at_k()

print(f"Precision@{TOP_K}: {precision}")
print(f"Recall@{TOP_K}: {recall}")
print(f"NDCG@{TOP_K}: {ndcg}")
print(f"MAP@{TOP_K}: {map_k}")
```

### Diversity Evaluation (Spark)

```python
# Import the evaluator
from recommenders.evaluation.spark_evaluation import SparkDiversityEvaluation

# Create evaluator instance
diversity_eval = SparkDiversityEvaluation(
    train_df=train_df,
    reco_df=top_k_reco,
    col_user=COL_USER,
    col_item=COL_ITEM
)

# Calculate metrics
catalog_cov = diversity_eval.catalog_coverage()
dist_cov = diversity_eval.distributional_coverage()
novelty = diversity_eval.novelty()
diversity = diversity_eval.diversity()
serendipity = diversity_eval.serendipity()

print(f"Catalog coverage: {catalog_cov}")
print(f"Distributional coverage: {dist_cov}")
print(f"Novelty: {novelty}")
print(f"Diversity: {diversity}")
print(f"Serendipity: {serendipity}")
```

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:574-672](examples/03_evaluate/als_movielens_diversity_metrics.ipynb:574-672), [examples/00_quick_start/als_movielens.ipynb:228-269](examples/00_quick_start/als_movielens.ipynb:228-269)

## Practical Considerations

When evaluating recommendation systems, it's important to consider the trade-offs between different metrics:

1. **Accuracy vs. Diversity**: Models optimized for prediction accuracy (like ALS) often recommend popular items, which can lead to lower diversity. Random recommenders typically score higher on diversity metrics but lower on accuracy metrics.

2. **Online vs. Offline Evaluation**: The metrics described here are for offline evaluation. In production, online metrics like click-through rates, conversion rates, and user engagement provide additional insights.

3. **Metric Selection**: The choice of metrics depends on the specific business goals:
   - E-commerce might prioritize conversion metrics
   - Media platforms might focus on engagement time
   - Subscription services might emphasize long-term retention

4. **Baseline Comparison**: Always compare your model against simple baselines (like popularity-based or random recommendations) to ensure your sophisticated model actually provides value.

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:16-43](examples/03_evaluate/als_movielens_diversity_metrics.ipynb:16-43)

## Integration with Recommenders Library

The Evaluation component integrates seamlessly with other components of the Recommenders library. This diagram shows how evaluation fits into the typical workflow:

```mermaid
flowchart LR
    Data["Data Utilities"] -->|Processed Data| Split["Data Splitting"]
    Split -->|Training Data| Train["Model Training"]
    Split -->|Test Data| Evaluate
    Train -->|Trained Model| Predict["Generate Predictions"]
    Predict -->|Predictions| Evaluate["Evaluation"]
    Evaluate -->|Metrics| Tune["Hyperparameter Tuning"]
    Tune --> Train
    Evaluate -->|Performance Results| Deploy["Model Deployment"]
```

The evaluation metrics provided by this module help in model selection, hyperparameter tuning, and making informed decisions about which models to deploy to production.

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb), [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)

---

