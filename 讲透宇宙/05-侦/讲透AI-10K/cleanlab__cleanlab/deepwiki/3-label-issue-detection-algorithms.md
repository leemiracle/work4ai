<!-- source: DeepWiki mcp.deepwiki.com · repo cleanlab/cleanlab · page 3 Label Issue Detection Algorithms · fetched 2026-11-19 -->

# Label Issue Detection Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/classification.py](cleanlab/classification.py)
- [cleanlab/count.py](cleanlab/count.py)
- [cleanlab/filter.py](cleanlab/filter.py)
- [cleanlab/internal/validation.py](cleanlab/internal/validation.py)
- [cleanlab/rank.py](cleanlab/rank.py)
- [tests/test_classification.py](tests/test_classification.py)
- [tests/test_filter_count.py](tests/test_filter_count.py)

</details>



This page explains the core algorithms that cleanlab uses to detect label issues (potential errors) in classification datasets. These algorithms help identify examples that may be mislabeled, improving the quality of your training data. For detailed information about the mathematical foundations, see [Confident Learning](#3.1). For details about the specific label quality scoring methods, see [Label Quality Scoring](#3.2).

## Overview of Label Issue Detection

Label issue detection in cleanlab involves identifying potentially mislabeled examples in a dataset by analyzing the disagreement between a model's predictions and the given labels. The process relies on several key components that work together:

1. **Confident Joint** - A matrix that estimates the joint distribution of noisy (observed) labels and true (latent) labels
2. **Noise Matrices** - Matrices that characterize the label noise patterns 
3. **Label Quality Scores** - Scores that quantify how likely each label is to be correct
4. **Filtering Methods** - Different algorithms for identifying which examples have label issues

```mermaid
graph TD
    subgraph "Label Issue Detection Pipeline"
        Labels["labels (array-like)"] --> FindLabelIssues
        PredProbs["pred_probs (N×K array)"] --> FindLabelIssues
        
        FindLabelIssues["find_label_issues()"] --> LabelIssuesMask["label_issues_mask (boolean array)"]
        
        PredProbs --> ComputeConfidentJoint["compute_confident_joint()"]
        Labels --> ComputeConfidentJoint
        ComputeConfidentJoint --> ConfidentJoint["confident_joint (K×K matrix)"]
        
        PredProbs --> GetLabelQualityScores["get_label_quality_scores()"]
        Labels --> GetLabelQualityScores
        GetLabelQualityScores --> QualityScores["label_quality_scores (array)"]
        
        ConfidentJoint --> FindLabelIssues
        QualityScores --> RankIssues["order_label_issues()"]
        LabelIssuesMask --> RankIssues
        RankIssues --> RankedIssues["ranked_label_issues (indices)"]
    end
```

Sources:
- [cleanlab/filter.py:73-464](cleanlab/filter.py:73-464)
- [cleanlab/count.py:67-631](cleanlab/count.py:67-631)
- [cleanlab/rank.py:50-175](cleanlab/rank.py:50-175)

## The Confident Joint

The confident joint is a foundational data structure in cleanlab's label issue detection algorithms. It's a K×K matrix (for K classes) where each entry (i,j) counts examples that have observed label i but are confidently predicted as actually belonging to class j.

### Computing the Confident Joint

The confident joint is computed using the `compute_confident_joint()` function:

```mermaid
graph TD
    subgraph "compute_confident_joint() Function"
        Labels["labels"] --> ConfThresh["Get confident thresholds"]
        PredProbs["pred_probs"] --> ConfThresh
        
        ConfThresh --> PredProbsBool["pred_probs_bool (examples with confident predictions)"]
        PredProbsBool --> ConfidentArgmax["confident_argmax (predicted true label)"]
        
        Labels --> ConfusionMatrix["confusion_matrix(true_labels_confident, labels_confident)"]
        ConfidentArgmax --> ConfusionMatrix
        
        ConfusionMatrix --> ConfidentJoint["confident_joint (K×K matrix)"]
        
        ConfidentJoint --> CalibrateConfidentJoint["calibrate_confident_joint() (optional)"]
        CalibrateConfidentJoint --> CalibratedCJ["calibrated_confident_joint"]
    end
```

For each example, the algorithm:
1. Identifies if the example is "confident" in any class (prediction > threshold)
2. Determines the most likely true class based on predictions
3. Counts the example in the cell corresponding to (given_label, predicted_true_label)
4. Optionally calibrates the matrix to have the correct marginals

Sources:
- [cleanlab/count.py:462-631](cleanlab/count.py:462-631)

## Finding Label Issues

The primary function for identifying label issues is `find_label_issues()` in the `filter` module. This function takes labels and model-predicted probabilities as input and returns a boolean mask identifying examples with potential label issues.

### Available Filtering Methods

Cleanlab provides several methods for identifying label issues, controlled by the `filter_by` parameter:

```mermaid
graph TD
    FindLabelIssues["find_label_issues()"] --> FilterBy["filter_by parameter"]
    
    FilterBy --> PBNR["prune_by_noise_rate"]
    FilterBy --> PBC["prune_by_class"]
    FilterBy --> Both["both"]
    FilterBy --> CL["confident_learning"]
    FilterBy --> PNEQ["predicted_neq_given"]
    FilterBy --> LSC["low_self_confidence"]
    FilterBy --> LNM["low_normalized_margin"]
    
    PBNR --> LabelIssuesMask["label_issues_mask (boolean array)"]
    PBC --> LabelIssuesMask
    Both --> LabelIssuesMask
    CL --> LabelIssuesMask
    PNEQ --> LabelIssuesMask
    LSC --> LabelIssuesMask
    LNM --> LabelIssuesMask
```

| Method | Description | Best For |
|--------|-------------|----------|
| `prune_by_noise_rate` | Filters examples with high probability of being mislabeled for every non-diagonal in the confident joint | Datasets with class-conditional noise |
| `prune_by_class` | Filters examples with smallest probability of belonging to their given class | Maintaining class balance |
| `both` | Filters only those examples that would be filtered by both previous methods | Conservative filtering |
| `confident_learning` | Filters examples counted in the off-diagonals of the confident joint | Most theoretically-grounded approach |
| `predicted_neq_given` | Filters examples where predicted class ≠ given label | Simple approach that often works well |
| `low_normalized_margin` | Filters examples with smallest normalized margin scores | Finding class conditional errors |
| `low_self_confidence` | Filters examples with smallest self-confidence scores | Finding outliers and ambiguous examples |

Sources:
- [cleanlab/filter.py:73-464](cleanlab/filter.py:73-464)

### Key Parameters for Controlling Detection

`find_label_issues()` has several important parameters to control detection behavior:

- `filter_by`: Method used to identify label issues (see table above)
- `frac_noise`: Fraction of noise to identify (1.0 = find all estimated noise)
- `num_to_remove_per_class`: Specific number of examples to remove per class
- `min_examples_per_class`: Minimum number of examples to keep per class
- `n_jobs`: Number of parallel processes to use
- `return_indices_ranked_by`: If specified, returns indices of label issues ranked by quality score

Sources:
- [cleanlab/filter.py:73-187](cleanlab/filter.py:73-187)

## Label Quality Scoring

Label quality scores provide a way to quantify how likely each label is to be correct, with lower scores indicating potentially problematic labels. These scores are computed by the `get_label_quality_scores()` function in the `rank` module.

### Scoring Methods

```mermaid
graph TD
    GetLabelQualityScores["get_label_quality_scores()"] --> Method["method parameter"]
    
    Method --> SC["self_confidence"]
    Method --> NM["normalized_margin"]
    Method --> CWE["confidence_weighted_entropy"]
    
    SC --> GetSelfConfidence["get_self_confidence_for_each_label()"]
    NM --> GetNormalizedMargin["get_normalized_margin_for_each_label()"]
    CWE --> GetConfidenceWeightedEntropy["get_confidence_weighted_entropy_for_each_label()"]
    
    GetSelfConfidence --> LabelQualityScores["label_quality_scores"]
    GetNormalizedMargin --> LabelQualityScores
    GetConfidenceWeightedEntropy --> LabelQualityScores
```

| Method | Formula | Best For |
|--------|---------|----------|
| `self_confidence` | P(label=k\|x) | Detecting outliers and OOD examples |
| `normalized_margin` | P(label=k\|x) - max(P(label≠k\|x)) | Detecting class conditional errors |
| `confidence_weighted_entropy` | entropy(P) / self_confidence | Combining both previous approaches |

Sources:
- [cleanlab/rank.py:50-175](cleanlab/rank.py:50-175)
- [cleanlab/rank.py:481-599](cleanlab/rank.py:481-599)

## Label Issue Detection Workflow

Here's the typical workflow for using cleanlab to detect label issues in a dataset:

```mermaid
sequenceDiagram
    participant User
    participant CleanLearning as CleanLearning
    participant Filter as filter.find_label_issues
    participant Count as count.compute_confident_joint
    participant Rank as rank.get_label_quality_scores
    
    User->>CleanLearning: fit(X, labels)
    CleanLearning->>CleanLearning: Get pred_probs via cross-validation
    CleanLearning->>Filter: find_label_issues(labels, pred_probs)
    Filter->>Count: compute_confident_joint(labels, pred_probs)
    Count-->>Filter: confident_joint
    Filter-->>CleanLearning: label_issues_mask
    CleanLearning->>Rank: get_label_quality_scores(labels, pred_probs)
    Rank-->>CleanLearning: label_quality_scores
    CleanLearning->>CleanLearning: Train on clean data (without label issues)
    CleanLearning-->>User: label_issues_df, trained_model
```

You can use this workflow in two ways:

1. **Automated via `CleanLearning`**: The `CleanLearning` class handles the entire workflow automatically, from getting predicted probabilities to training on clean data.

2. **Manual via low-level functions**: You can directly use the low-level functions for more control:
   - `count.estimate_cv_predicted_probabilities()` to get out-of-sample probabilities
   - `filter.find_label_issues()` to identify label issues
   - `rank.get_label_quality_scores()` to quantify label quality

Sources:
- [cleanlab/classification.py:155-603](cleanlab/classification.py:155-603)
- [cleanlab/classification.py:696-760](cleanlab/classification.py:696-760)

## Implementation Details

### Noise Estimation with the Confident Joint

The confident joint is used to estimate the noise matrices that characterize the label noise patterns in the dataset:

```mermaid
graph TD
    ConfidentJoint["confident_joint (K×K matrix)"] --> CalibrateConfidentJoint["calibrate_confident_joint()"]
    CalibrateConfidentJoint --> CalibratedCJ["calibrated_confident_joint"]
    
    CalibratedCJ --> EstimateJoint["estimate_joint()"]
    EstimateJoint --> JointDistribution["joint_distribution (P(s,y))"]
    
    JointDistribution --> EstimateLatent["estimate_latent()"]
    EstimateLatent --> Py["py (P(y))"]
    EstimateLatent --> NoiseMatrix["noise_matrix (P(s|y))"]
    EstimateLatent --> InverseNoiseMatrix["inverse_noise_matrix (P(y|s))"]
```

These matrices are used in various filtering methods to identify label issues:

- `noise_matrix`: P(observed label = i | true label = j)
- `inverse_noise_matrix`: P(true label = j | observed label = i)

Sources:
- [cleanlab/count.py:238-344](cleanlab/count.py:238-344)
- [cleanlab/count.py:346-458](cleanlab/count.py:346-458)

### Efficient Implementation for Large Datasets

For large datasets, the label issue detection algorithms use parallelization via the `n_jobs` parameter. The implementation includes efficient approaches:

1. Vectorized computation of the confident joint
2. Parallel processing for pruning methods
3. Multiprocessing-safe implementation that works across different operating systems
4. Optional batched processing for very large datasets with limited memory

Sources:
- [cleanlab/filter.py:275-394](cleanlab/filter.py:275-394)

## Multi-Label Classification Support

While the core functionality is designed for standard (multi-class) classification, cleanlab also supports multi-label classification where each example can belong to multiple classes.

For multi-label data:
- The input `labels` should be a list of lists, where each inner list contains the classes that example belongs to
- The confident joint becomes a (K, 2, 2) array, with a 2×2 matrix for each class in a one-vs-rest formulation
- The algorithms are adapted to treat each class as a binary classification problem

**Note**: For multi-label classification, it is recommended to use the dedicated functions in the `multilabel_classification` module rather than the multi-label support in the `filter` module.

Sources:
- [cleanlab/filter.py:467-551](cleanlab/filter.py:467-551)
- [cleanlab/count.py:193-225](cleanlab/count.py:193-225)
- [cleanlab/count.py:311-344](cleanlab/count.py:311-344)
- [cleanlab/count.py:419-458](cleanlab/count.py:419-458)
- [cleanlab/count.py:635-672](cleanlab/count.py:635-672)

## Integration with CleanLearning

The label issue detection algorithms are integrated into the `CleanLearning` class, which provides a high-level interface for training models with noisy labels:

```mermaid
graph TD
    subgraph "CleanLearning Integration"
        Fit["CleanLearning.fit()"] --> FindLabelIssues["find_label_issues()"]
        FindLabelIssues --> LabelIssuesMask["label_issues_mask"]
        
        LabelIssuesMask --> FilterData["Filter out examples with issues"]
        FilterData --> Train["Train model on clean data"]
        
        Fit --> SaveIssues["Store label_issues_df"]
        
        GetLabelIssues["get_label_issues()"] --> LabelIssuesDF["label_issues_df (DataFrame)"]
    end
```

The `CleanLearning` class:
1. Automatically computes pred_probs via cross-validation if not provided
2. Identifies label issues using `find_label_issues()`
3. Computes label quality scores
4. Stores label issues in a DataFrame accessible via `get_label_issues()`
5. Trains the model on the cleaned data

Sources:
- [cleanlab/classification.py:281-603](cleanlab/classification.py:281-603)

## Performance Considerations

The label issue detection algorithms have been designed for computational efficiency:

- **Time Complexity**: O(N×K), where N is the number of examples and K is the number of classes
- **Space Complexity**: O(K²) for the confident joint, O(N) for label_issues_mask
- **Parallelization**: Most computations can be parallelized using the `n_jobs` parameter
- **Memory Efficiency**: For very large datasets, batch processing can be used

Special care has been taken to handle edge cases like:
- Datasets with few examples
- Datasets with class imbalance
- Datasets with missing classes

Sources:
- [cleanlab/filter.py:275-394](cleanlab/filter.py:275-394)
- [cleanlab/filter.py:553-625](cleanlab/filter.py:553-625)

## Validation and Data Requirements

For the label issue detection algorithms to work properly, your data must satisfy certain requirements:

- Labels must be integers in [0, 1, ..., K-1], where K is the number of classes
- Predicted probabilities must be a 2D array of shape (N, K), where N is the number of examples
- Each row of pred_probs must sum to 1 (be a valid probability distribution)
- Predicted probabilities should ideally be out-of-sample (e.g., from cross-validation)

The library includes input validation to check these requirements:

```mermaid
graph TD
    subgraph "Input Validation"
        FindLabelIssues["find_label_issues()"] --> AssertValidInputs["assert_valid_inputs()"]
        AssertValidInputs --> CheckLabelFormat["Check label format"]
        AssertValidInputs --> CheckPredProbsFormat["Check pred_probs format"]
        
        CheckLabelFormat --> ValidInput["Valid input"]
        CheckPredProbsFormat --> ValidInput
    end
```

Sources:
- [cleanlab/internal/validation.py:29-105](cleanlab/internal/validation.py:29-105)
- [cleanlab/filter.py:214-272](cleanlab/filter.py:214-272)

## Summary

Cleanlab's label issue detection algorithms provide a powerful set of tools for identifying potentially incorrect labels in your dataset. The key components are:

1. **The Confident Joint**: Estimates the joint distribution of noisy and true labels
2. **Filtering Methods**: Different approaches to identify label issues based on the confident joint and predicted probabilities
3. **Label Quality Scoring**: Methods to quantify the quality of each label
4. **Integration with CleanLearning**: High-level interface for the entire workflow

By using these algorithms, you can improve the quality of your training data and ultimately the performance of your models.

---

