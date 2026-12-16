<!-- source: DeepWiki mcp.deepwiki.com · repo cleanlab/cleanlab · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cleanlab/classification.py](cleanlab/classification.py)
- [cleanlab/count.py](cleanlab/count.py)
- [cleanlab/experimental/label_issues_batched.py](cleanlab/experimental/label_issues_batched.py)
- [cleanlab/filter.py](cleanlab/filter.py)
- [cleanlab/internal/validation.py](cleanlab/internal/validation.py)
- [cleanlab/rank.py](cleanlab/rank.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorials/faq.ipynb](docs/source/tutorials/faq.ipynb)
- [tests/test_classification.py](tests/test_classification.py)
- [tests/test_filter_count.py](tests/test_filter_count.py)

</details>



This page provides an overview of the main architectural components in Cleanlab and how they interact with each other. We'll focus on explaining the fundamental building blocks that enable Cleanlab's data-centric AI capabilities, particularly for identifying label issues in datasets and training robust models with noisy labels. For detailed information about specific workflows, see [Workflows](#5) or [Improving ML Performance](#5.1).

## Core Architecture Overview

Cleanlab's architecture consists of high-level APIs built on top of fundamental algorithms. This layered design provides both ease of use through simplified interfaces and flexibility through direct access to underlying functionality.

```mermaid
flowchart TD
    subgraph "High-Level APIs"
        Datalab["Datalab\n(Comprehensive Issue Detection)"]
        CleanLearning["CleanLearning\n(Robust Model Training)"]
    end
    
    subgraph "Core Algorithms"
        Count["count\n(Confidence Joint Estimation)"]
        Filter["filter\n(Issue Identification)"]
        Rank["rank\n(Quality Scoring)"]
    end
    
    User[("User")] --> Datalab
    User --> CleanLearning
    User --> Count
    User --> Filter
    User --> Rank
    
    Datalab --> Count
    Datalab --> Filter
    Datalab --> Rank
    
    CleanLearning --> Count
    CleanLearning --> Filter
    CleanLearning --> Rank
```

Sources: [README.md:27-42](), [cleanlab/classification.py:155-165](), [cleanlab/count.py:18-25](), [cleanlab/filter.py:18-21](), [cleanlab/rank.py:18-25]()

## High-Level APIs

Cleanlab provides two primary high-level interfaces that abstract away many implementation details while providing powerful functionality.

### Datalab

Datalab is a comprehensive interface for detecting various types of data issues. It serves as the entry point for dataset analysis and quality assessment.

```python
lab = cleanlab.Datalab(data=dataset, label="column_name_for_labels")
lab.find_issues(features=feature_embeddings, pred_probs=pred_probs)
lab.report()
```

### CleanLearning

CleanLearning provides functionality for training machine learning models with noisy labels. It wraps standard classifiers and implements algorithms to train on clean subsets of data after identifying and removing problematic examples.

```python
cl = cleanlab.classification.CleanLearning(clf=your_classifier)
cl.find_label_issues(X_train, labels)
cl.fit(X_train, labels)
pred = cl.predict(X_test)
```

Sources: [README.md:24-42](), [cleanlab/classification.py:155-165](), [cleanlab/classification.py:229-242](), [cleanlab/classification.py:281-296]()

## Core Algorithms

The core algorithms form the foundation of Cleanlab's functionality and can be used directly for more fine-grained control.

```mermaid
flowchart LR
    subgraph "Core Algorithms Implementation"
        Count["count.py"]
        Filter["filter.py"]
        Rank["rank.py"]
    end
    
    subgraph "Key Functions"
        ComputeConfidentJoint["compute_confident_joint()"]
        EstimateLatent["estimate_latent()"]
        EstimateJoint["estimate_joint()"]
        
        FindLabelIssues["find_label_issues()"]
        
        GetLabelQualityScores["get_label_quality_scores()"]
    end
    
    Count --> ComputeConfidentJoint
    Count --> EstimateLatent
    Count --> EstimateJoint
    
    Filter --> FindLabelIssues
    
    Rank --> GetLabelQualityScores
```

Sources: [cleanlab/count.py:67-461](), [cleanlab/filter.py:73-179](), [cleanlab/rank.py:50-172]()

### count Module

The `count` module provides methods for estimating latent structures used in confident learning:

- **Latent prior** of the unobserved, error-less labels: `py` 
- **Latent noisy channel** (noise matrix) characterizing the flipping rates: `nm` 
- **Latent inverse noise matrix** characterizing the flipping process: `inv` 
- **Latent confident joint**, a matrix that counts the confident subset of label errors

Key functions:
- `compute_confident_joint()`: Estimates the confident counts of latent true vs observed noisy labels
- `estimate_joint()`: Estimates the joint distribution of label noise
- `calibrate_confident_joint()`: Calibrates the confident joint to have proper marginals
- `num_label_issues()`: Estimates the number of label issues in a classification dataset

Sources: [cleanlab/count.py:18-25](), [cleanlab/count.py:462-470](), [cleanlab/count.py:346-386](), [cleanlab/count.py:238-308](), [cleanlab/count.py:67-124]()

### filter Module

The `filter` module provides methods to identify which examples have label issues in a classification dataset. These functions implement the core algorithms for detecting label noise.

Key function:
- `find_label_issues()`: Identifies potentially bad labels in a dataset using confident learning

The function supports various filtering methods:
- `prune_by_noise_rate`: Filters examples with high probability of being mislabeled
- `prune_by_class`: Filters examples with smallest probability of belonging to their given class
- `confident_learning`: Filters examples counted in off-diagonals of the confident joint
- And several others like `predicted_neq_given`, `low_normalized_margin`, etc.

Sources: [cleanlab/filter.py:18-23](), [cleanlab/filter.py:73-141]()

### rank Module

The `rank` module provides methods to rank examples in classification datasets by their label quality score. Lower scores indicate labels more likely to be erroneous.

Key function:
- `get_label_quality_scores()`: Returns a label quality score for each datapoint

Scoring methods:
- `self_confidence`: Uses the prediction probability of the given label
- `normalized_margin`: Uses margin between the given class probability and the max probability of other classes
- `confidence_weighted_entropy`: Uses entropy of predicted probabilities weighted by self-confidence

Sources: [cleanlab/rank.py:18-32](), [cleanlab/rank.py:50-125]()

## Key Data Structures

Cleanlab's algorithms operate on several important data structures that represent different aspects of the dataset and label noise.

```mermaid
flowchart TD
    Dataset["Dataset\n(X, labels)"] --> PredProbs["pred_probs\nP(label=k|x)"]
    
    PredProbs --> ConfidentJoint["Confident Joint\nCounts of label pairs"]
    
    ConfidentJoint --> NoiseMatrix["Noise Matrix\nP(given label=i|true label=j)"]
    ConfidentJoint --> InverseNoiseMatrix["Inverse Noise Matrix\nP(true label=i|given label=j)"]
    
    ConfidentJoint --> LabelIssues["Label Issues Mask\nBoolean array of problematic labels"]
    NoiseMatrix --> LabelIssues
    InverseNoiseMatrix --> LabelIssues
    
    PredProbs --> LabelQualityScores["Label Quality Scores\nValue between 0 and 1"]
    LabelQualityScores --> LabelIssues
```

Sources: [cleanlab/count.py:462-508](), [cleanlab/filter.py:73-141](), [cleanlab/rank.py:50-172]()

### Confident Joint

The Confident Joint is a matrix that counts the confident subset of potential label errors. It is a fundamental data structure in Cleanlab that estimates the joint distribution of noisy and true labels.

```
ConfidentJoint[i, j] = count of examples labeled as class i but likely belonging to class j
```

The diagonal elements represent examples where the given label likely matches the true label, while off-diagonal elements represent potential label errors.

Sources: [cleanlab/count.py:462-534]()

### Noise Matrix and Inverse Noise Matrix

- **Noise Matrix**: Characterizes the flipping rates, representing P(given label = i | true label = j)
- **Inverse Noise Matrix**: Characterizes the flipping process, representing P(true label = j | given label = i)

These matrices help in understanding and correcting the label noise in a dataset.

Sources: [cleanlab/count.py:18-23]()

## Workflow in CleanLearning

The following diagram illustrates the internal workflow of the CleanLearning class:

```mermaid
flowchart TD
    Input["Input: X, labels"] --> FindIssues["find_label_issues()"]
    
    FindIssues --> |"Uses cross validation"| CV["estimate_cv_predicted_probabilities()"]
    CV --> |"Get out-of-sample pred_probs"| ComputeConfidentJoint["compute_confident_joint()"]
    ComputeConfidentJoint --> EstimateLatent["estimate_latent()\n(py, noise_matrix, inv_noise_matrix)"]
    
    EstimateLatent --> FindIssueCore["filter.find_label_issues()"]
    FindIssueCore --> LabelIssuesDF["label_issues_df\n(DataFrame with issues)"]
    
    LabelIssuesDF --> |"Issues mask"| FitCore["fit(X_clean, labels_clean)"]
    FitCore --> TrainedModel["Trained Robust Model"]
```

Sources: [cleanlab/classification.py:281-603]()

## Batched Operations for Large Datasets

For handling large datasets with memory constraints, Cleanlab provides specialized implementations in the experimental module.

```mermaid
flowchart TD
    LargeDataset["Large Dataset\n(too big for memory)"] --> Batched["label_issues_batched module"]
    
    Batched --> FindLabelIssuesBatched["find_label_issues_batched()"]
    Batched --> LabelInspector["LabelInspector class"]
    
    FindLabelIssuesBatched --> |"batch_size=10000"| ProcessBatches["Process data in batches"]
    ProcessBatches --> |"Step 1"| ComputeThresholds["Compute confident thresholds"]
    ComputeThresholds --> |"Step 2"| ScoreLabelQuality["Score label quality"]
    ScoreLabelQuality --> |"Result"| LabelIssuesIndices["Indices of examples with issues"]
```

Sources: [cleanlab/experimental/label_issues_batched.py:59-243](), [cleanlab/experimental/label_issues_batched.py:246-282]()

## Validation and Utility Functions

Cleanlab includes robust input validation to ensure that data is properly formatted.

Key validation functions:
- `assert_valid_inputs()`: Checks that data features, labels, and prediction probabilities are correctly formatted
- `assert_valid_class_labels()`: Ensures labels are properly formatted as zero-based integers
- `labels_to_array()`: Converts different types of label objects to a 1D numpy array

Sources: [cleanlab/internal/validation.py:29-105](), [cleanlab/internal/validation.py:107-136](), [cleanlab/internal/validation.py:194-223]()

## Integration with Machine Learning Frameworks

Cleanlab is designed to work with any model that adheres to the scikit-learn API, providing flexibility in choice of machine learning frameworks.

```mermaid
flowchart LR
    subgraph "CleanLearning"
        clf["clf\n(sklearn-compatible classifier)"]
        fit["fit()"]
        predict["predict()"]
        predict_proba["predict_proba()"]
        find_label_issues["find_label_issues()"]
    end
    
    subgraph "Compatible ML Frameworks"
        sklearn["scikit-learn"]
        torch["PyTorch\n(via skorch)"]
        tf["TensorFlow/Keras\n(via adapter)"]
        other["Other frameworks\n(custom adapters)"]
    end
    
    sklearn --> clf
    torch --> clf
    tf --> clf
    other --> clf
```

Sources: [cleanlab/classification.py:17-44](), [cleanlab/classification.py:155-177]()

## Extensibility with Machine Learning Tasks

Cleanlab supports various machine learning tasks through specialized modules:

1. Regular classification (this core module)
2. Multi-label classification
3. Token classification
4. Regression
5. Image segmentation
6. Object detection
7. Multi-annotator data

Sources: [README.md:71-84](), [docs/source/index.rst:63-76]()

---

