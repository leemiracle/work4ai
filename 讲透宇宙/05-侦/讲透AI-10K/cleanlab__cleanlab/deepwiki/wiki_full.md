# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yaml](.github/workflows/gh-pages.yaml)
- [README.md](README.md)
- [cleanlab/experimental/label_issues_batched.py](cleanlab/experimental/label_issues_batched.py)
- [cleanlab/version.py](cleanlab/version.py)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorials/faq.ipynb](docs/source/tutorials/faq.ipynb)

</details>



Cleanlab is an open-source Python library for data-centric AI that automatically detects issues in datasets and enables training robust machine learning models with noisy data. This overview provides a high-level introduction to cleanlab's architecture, core components, and primary workflows. For detailed usage of specific components, refer to their respective pages.

## Purpose and Scope

Cleanlab's primary purpose is to help users improve the quality of their datasets for machine learning by:

1. Automatically identifying various issues in datasets (label errors, outliers, duplicates, etc.)
2. Training robust models that perform well despite noisy labels
3. Evaluating overall dataset health and quality

By focusing on data quality rather than just model architecture, cleanlab implements a data-centric approach to AI that can lead to more reliable and trustworthy machine learning systems.

Sources: [README.md:24-25](), [docs/source/index.rst:7-9]()

## Architecture Overview

Cleanlab has a layered architecture that provides both high-level interfaces for ease of use and low-level APIs for fine-grained control. The library employs state-of-the-art confident learning algorithms that can work with any dataset and any machine learning model.

```mermaid
flowchart TD
    subgraph "High-Level Interfaces"
        Datalab["Datalab<br>Comprehensive data issue detection"]
        CleanLearning["CleanLearning<br>Robust model training"]
    end

    subgraph "Core Algorithms"
        count["count<br>Confident joint estimation"]
        filter["filter<br>Issue identification"]
        rank["rank<br>Label quality scoring"]
    end

    subgraph "Issue Detection"
        label["Label Issues"]
        outlier["Outliers"]
        duplicate["Near Duplicates"]
        noniid["Non-IID Data"]
        underperform["Underperforming Groups"]
        dataval["Data Valuation"]
        nullval["Null Values"]
        classimb["Class Imbalance"]
    end

    User --> Datalab
    User --> CleanLearning
    User --> |"Advanced usage"| count
    User --> |"Advanced usage"| filter
    User --> |"Advanced usage"| rank

    Datalab --> count
    Datalab --> filter
    Datalab --> rank
    CleanLearning --> count
    CleanLearning --> filter
    CleanLearning --> rank

    Datalab --> label
    Datalab --> outlier
    Datalab --> duplicate
    Datalab --> noniid
    Datalab --> underperform
    Datalab --> dataval
    Datalab --> nullval
    Datalab --> classimb
```

Sources: [README.md:25-43](), [docs/source/index.rst:52-63]()

## Version and Compatibility

Cleanlab is compatible with Python 3.8+ and supports all major operating systems (Linux, macOS, Windows). The current version is 2.7.1, released with significant improvements to data quality checks and ML workflows, including detection of spurious correlations in image datasets and new workflows for improving ML performance.

Sources: [cleanlab/version.py:18-31](), [README.md:51-52]()

## Core Components

### Datalab

`Datalab` is cleanlab's unified interface for detecting various types of issues in datasets. It provides a comprehensive audit of data quality through a simple API:

```mermaid
flowchart LR
    Data["Input Data<br>(Images, Text, Tabular)"] --> Datalab
    ModelOutputs["Model Outputs<br>(pred_probs, features)"] --> Datalab
    
    Datalab --> |"find_issues()"| Issues["Detected Issues"]
    Issues --> |"report()"| Summary["Issue Summary"]
    Issues --> |"get_issues()"| Details["Detailed Issues"]
    
    subgraph "Issue Types"
        Label["Label Issues"]
        Outlier["Outliers"]
        Duplicate["Near Duplicates"]
        NonIID["Non-IID Data"]
        Underperforming["Underperforming Groups"]
        Valuation["Data Valuation"]
        Null["Null Values"]
        Imbalance["Class Imbalance"]
        Identifier["Identifier Columns"]
    end
    
    Datalab --> Label
    Datalab --> Outlier
    Datalab --> Duplicate
    Datalab --> NonIID
    Datalab --> Underperforming
    Datalab --> Valuation
    Datalab --> Null
    Datalab --> Imbalance
    Datalab --> Identifier
```

Sources: [README.md:36-40](), [docs/source/index.rst:52-63]()

### CleanLearning

`CleanLearning` enables training robust models with noisy labels. It automatically identifies label issues in the training data and trains a model on the clean subset:

```mermaid
flowchart TD
    Data["Data with Noisy Labels"] --> CleanLearning
    Model["ML Model"] --> CleanLearning
    
    CleanLearning --> |"find_label_issues()"| Issues["Identify Label Issues"]
    Issues --> |"Cross-validation"| PredProbs["Compute Out-of-Sample pred_probs"]
    
    PredProbs --> Clean["Clean Dataset"]
    Clean --> |"fit()"| RobustModel["Robust Model"]
    
    RobustModel --> |"predict()"| Predictions["Make Predictions"]
    RobustModel --> |"predict_proba()"| Probabilities["Class Probabilities"]
```

Sources: [README.md:92-101](), [docs/source/index.rst:67-87]()

### Low-Level APIs

For users requiring more fine-grained control, cleanlab exposes several low-level modules:

1. **count**: Algorithms for confident joint estimation, which is fundamental to confident learning theory
2. **filter**: Methods for identifying label issues using various criteria
3. **rank**: Functions for scoring and ranking label quality

These modules power the higher-level interfaces but can also be used directly for custom workflows.

Sources: [README.md:95-107]()

## Supported Tasks and Data Types

Cleanlab supports a wide range of ML tasks and data modalities:

| ML Task | Supported Data Types | Key Functionality |
|---------|---------------------|-------------------|
| Classification | Tabular, Image, Text | Label error detection, robust model training |
| Regression | Tabular | Erroneous value detection |
| Multi-label Classification | Tabular, Image, Text | Missing/incorrect tag detection |
| Token Classification | Text | Sequence labeling error detection |
| Object Detection | Image | Bounding box error detection |
| Image Segmentation | Image | Pixel-level annotation error detection |
| Multi-Annotator | Any | Consensus calculation, annotator quality |

Sources: [README.md:68-84]()

## Key Workflows

### Data Issue Detection Workflow

```mermaid
flowchart LR
    Dataset["Your Dataset"] --> Datalab
    Model --> |"Train Cross-validated"| PredProbs["pred_probs"]
    Model --> |"Extract"| Features["feature_embeddings"]
    
    PredProbs --> Datalab
    Features --> Datalab
    
    Datalab --> |"find_issues()"| Issues["Identified Issues"]
    Issues --> |"report()"| Report["Issue Report"]
    Issues --> |"visualize()"| Viz["Visualizations"]
    Issues --> |"get_issues()"| Details["Issue Details"]
    
    Details --> Fix["Fix Dataset"]
    Fix --> |"Improved data"| NewModel["Better Model"]
```

Sources: [README.md:36-40](), [docs/source/index.rst:52-63]()

### Robust Model Training Workflow

```mermaid
flowchart TD
    Data["Training Data"] --> CLModel["CleanLearning(model)"]
    CLModel --> |"find_label_issues()"| Issues["Label Issues"]
    CLModel --> |"fit()"| CleanData["Train on Clean Subset"]
    CleanData --> RobustModel["Robust Model"]
    RobustModel --> |"predict()"| Predictions["Make Predictions"]
```

Sources: [README.md:92-101](), [docs/source/index.rst:87-99]()

### Dataset Health Assessment

```mermaid
flowchart LR
    Labels["labels"] --> Health["dataset.health_summary()"]
    PredProbs["pred_probs"] --> Health
    ClassNames["class_names"] --> Health
    
    Health --> Overall["Overall Health Score"]
    Health --> ClassQuality["Class-level Quality"]
    Health --> Overlap["Class Overlap Detection"]
    Health --> Recommendations["Improvement Recommendations"]
```

Sources: [docs/source/index.rst:101-113]()

## Integration with ML Frameworks

Cleanlab is designed to work with any machine learning model and framework. It has native integration with scikit-learn and offers wrappers for other frameworks:

| Framework | Integration Method |
|-----------|-------------------|
| scikit-learn | Native support |
| PyTorch | via skorch or custom wrappers |
| TensorFlow/Keras | via KerasWrapperModel |
| XGBoost | scikit-learn API compatibility |
| Hugging Face | Feature extraction for Datalab |
| Any model | Manual pred_probs extraction |

The library's architecture allows it to work with any dataset and any model by operating on model outputs (predicted class probabilities or feature embeddings) rather than requiring specific model internals.

Sources: [README.md:70-71](), [docs/source/index.rst:78-79]()

## Memory Optimization for Large Datasets

For extremely large datasets where memory becomes a concern, cleanlab provides memory-efficient implementations through the `label_issues_batched` module:

```mermaid
flowchart TD
    LargeData["Large Dataset<br>(stored on disk)"] --> BatchLoader["Batch Loading"]
    BatchLoader --> Processor["Process in Mini-batches"]
    Processor --> Aggregator["Aggregate Results"]
    Aggregator --> Issues["Label Issues"]
```

This batch processing approach allows cleanlab to handle datasets that would otherwise be too large to fit in memory.

Sources: [cleanlab/experimental/label_issues_batched.py:17-28](), [docs/source/tutorials/faq.ipynb:308-338]()

## Open Source and Community

Cleanlab is open-source software under the GNU Affero General Public License. It has an active community with over 1,000 members in its Slack channel, welcoming contributions from developers. The project is backed by peer-reviewed research in data-centric AI and confident learning algorithms.

Sources: [README.md:300-308](), [README.md:290-297]()

---

# Page: Core Components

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

# Page: Datalab

# Datalab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cleanlab/datalab/datalab.py](cleanlab/datalab/datalab.py)
- [cleanlab/datalab/internal/data_issues.py](cleanlab/datalab/internal/data_issues.py)
- [cleanlab/datalab/internal/issue_manager/__init__.py](cleanlab/datalab/internal/issue_manager/__init__.py)
- [cleanlab/datalab/internal/issue_manager/identifier_column.py](cleanlab/datalab/internal/issue_manager/identifier_column.py)
- [cleanlab/datalab/internal/spurious_correlation.py](cleanlab/datalab/internal/spurious_correlation.py)
- [cleanlab/experimental/label_issues_batched.py](cleanlab/experimental/label_issues_batched.py)
- [docs/source/cleanlab/datalab/guide/issue_type_description.rst](docs/source/cleanlab/datalab/guide/issue_type_description.rst)
- [docs/source/cleanlab/datalab/internal/issue_manager/index.rst](docs/source/cleanlab/datalab/internal/issue_manager/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorials/datalab/datalab_advanced.ipynb](docs/source/tutorials/datalab/datalab_advanced.ipynb)
- [docs/source/tutorials/datalab/datalab_quickstart.ipynb](docs/source/tutorials/datalab/datalab_quickstart.ipynb)
- [docs/source/tutorials/datalab/tabular.ipynb](docs/source/tutorials/datalab/tabular.ipynb)
- [docs/source/tutorials/datalab/text.ipynb](docs/source/tutorials/datalab/text.ipynb)
- [docs/source/tutorials/datalab/workflows.ipynb](docs/source/tutorials/datalab/workflows.ipynb)
- [docs/source/tutorials/faq.ipynb](docs/source/tutorials/faq.ipynb)
- [docs/source/tutorials/multilabel_classification.ipynb](docs/source/tutorials/multilabel_classification.ipynb)
- [docs/source/tutorials/pred_probs_cross_val.rst](docs/source/tutorials/pred_probs_cross_val.rst)
- [docs/source/tutorials/regression.ipynb](docs/source/tutorials/regression.ipynb)
- [tests/datalab/issue_manager/test_identifier_column.py](tests/datalab/issue_manager/test_identifier_column.py)

</details>



This wiki page documents the Datalab system in cleanlab, a high-level interface for detecting various issues in datasets. Datalab provides a unified approach to audit data quality across classification, regression, and multi-label classification tasks. It serves as the recommended entry point for most cleanlab users who want to identify data issues. For details on training robust models after finding label issues, see [CleanLearning](#2.2).

## Purpose and Overview

Datalab automatically detects common data issues like label errors, outliers, near duplicates, and more. It works with any ML model by operating on model outputs (predicted probabilities or feature embeddings), without requiring direct access to the model itself. Datalab is designed to be accessible to users who may not be familiar with the underlying algorithms while still providing powerful data issue detection capabilities.

```mermaid
graph TD
    User["User"] -->|"1. Initialize with dataset"| Datalab["Datalab"]
    Datalab -->|"2. find_issues(pred_probs, features)"| Detection["Issue Detection"]
    Detection -->|"3. report()"| Report["Issue Report"]
    Detection -->|"3. get_issues()"| Details["Detailed Issues"]
    
    subgraph "Key Benefits"
        UF["User Friendly"]
        CO["Comprehensive"]
        MI["Model Independent"]
        EC["Extensible"]
    end
```

Datalab's key advantages include:
- **User-friendly**: Simple interface that requires minimal code
- **Comprehensive**: Detects many types of issues in a single audit
- **Model-independent**: Works with any ML model's outputs 
- **Extensible**: Can be customized to detect additional issue types

Sources: [README.md:35-40](), [cleanlab/datalab/datalab.py:59-64](), [docs/source/tutorials/datalab/datalab_quickstart.ipynb:13-24]()

## Architecture

Datalab uses a modular architecture with a factory pattern to manage different issue types. The key components are:

```mermaid
flowchart TD
    UserCode["User Code"] -->|"Initializes"| Datalab["Datalab Class"]
    Datalab -->|"find_issues()"| IssueFinder["_IssueFinder"]
    IssueFinder -->|"Factory Pattern"| IssueFactory["Issue Manager Factory"]
    
    IssueFactory -->|"Creates"| Label["LabelIssueManager"]
    IssueFactory -->|"Creates"| Outlier["OutlierIssueManager"]
    IssueFactory -->|"Creates"| NearDup["NearDuplicateIssueManager"]
    IssueFactory -->|"Creates"| NonIID["NonIIDIssueManager"]
    IssueFactory -->|"Creates"| ClassImb["ClassImbalanceIssueManager"]
    IssueFactory -->|"Creates"| Underperf["UnderperformingGroupIssueManager"]
    IssueFactory -->|"Creates"| DataVal["DataValuationIssueManager"]
    IssueFactory -->|"Creates"| NullVal["NullIssueManager"]
    IssueFactory -->|"Creates"| Identifier["IdentifierColumnIssueManager"]
    
    Label -->|"Uses"| CoreAPI["Core Cleanlab API"]
    Outlier -->|"Uses"| CoreAPI
    NearDup -->|"Uses"| CoreAPI
    
    CoreAPI --> Count["count Module"]
    CoreAPI --> Filter["filter Module"]
    CoreAPI --> Rank["rank Module"]
    
    IssueFinder -->|"Updates"| DataIssues["DataIssues"]
    Datalab -->|"Accesses"| DataIssues
```

Each IssueManager is responsible for detecting a particular type of issue, using the appropriate cleanlab algorithms based on the input provided (e.g., predicted probabilities, features, or KNN graph).

Sources: [cleanlab/datalab/datalab.py:353-362](), [cleanlab/datalab/internal/issue_manager/__init__.py:1-10](), [cleanlab/datalab/internal/data_issues.py:16-28]()

## Basic Usage

### Initializing Datalab

```python
from cleanlab import Datalab

# Initialize with your dataset and specify the label column
lab = Datalab(data=your_dataset, label_name="column_name_of_labels")
```

Datalab supports various dataset formats:
- Hugging Face datasets
- pandas DataFrames
- Python dictionaries
- Lists of dictionaries
- Paths to local files (CSV, JSON, text)
- Hugging Face Hub dataset identifiers

### Finding Issues

```python
# Find issues using model outputs
lab.find_issues(
    pred_probs=your_pred_probs,  # Out-of-sample predicted probabilities
    features=your_feature_matrix  # Feature embeddings or raw features
)
```

Providing both `pred_probs` and `features` enables a more comprehensive audit, but you can provide just one if that's all you have.

### Viewing Results

Get a summary report of all issues found:

```python
lab.report()  # Print a comprehensive report
```

Get detailed information about specific issue types:

```python
# Get detailed information about label issues
label_issues = lab.get_issues("label")

# Get a summary of outlier issues
outlier_summary = lab.get_issue_summary("outlier")
```

Sources: [docs/source/tutorials/datalab/datalab_quickstart.ipynb:56-61](), [cleanlab/datalab/datalab.py:164-254](), [README.md:36-40]()

## Issue Types

Datalab can detect various types of issues in your dataset:

| Issue Type | Description | Required Input | Example Impact |
|------------|-------------|----------------|----------------|
| Label Issues | Examples with potentially incorrect labels | `pred_probs` | Misleads model learning and evaluation |
| Outlier Issues | Examples significantly different from the dataset | `features` or `pred_probs` | Can distort model's decision boundaries |
| Near Duplicate Issues | Nearly identical examples in the dataset | `features` or `knn_graph` | Data leakage between train/test |
| Non-IID Issues | Violations of the IID assumption | `features` or `knn_graph` | Invalidates statistical assumptions |
| Class Imbalance Issues | Uneven class distributions | `labels` | Class bias in model predictions |
| Underperforming Group Issues | Subgroups where model performs poorly | `pred_probs` and `features` | Fairness and bias concerns |
| Data Valuation Issues | Examples with negative contribution to model | `features` | Inefficient training |
| Null Issues | Examples with missing values | `features` | Incomplete information for model |
| Identifier Column Issues | Columns that might be IDs rather than features | `features` | False correlations in training |

For each type of issue, Datalab computes:
1. A quality score (0-1) per example, with higher scores indicating less severe issues
2. A boolean flag indicating which examples have issues
3. An overall dataset quality score for that issue type

Sources: [docs/source/cleanlab/datalab/guide/issue_type_description.rst:6-32](), [cleanlab/datalab/internal/issue_manager/__init__.py:1-10]()

## Advanced Usage

### Incremental Issue Search

You can run issue detection incrementally, focusing only on specific issue types:

```python
# Check only for label issues
lab.find_issues(pred_probs=your_pred_probs, issue_types={"label": {}})

# Later, check for outliers and near duplicates
lab.find_issues(
    features=your_features,
    issue_types={
        "outlier": {},
        "near_duplicate": {}
    }
)
```

### Customizing Issue Detection

Control how issues are detected by passing parameters to the issue managers:

```python
lab.find_issues(
    pred_probs=your_pred_probs,
    issue_types={
        "label": {
            "clean_learning_kwargs": {
                "prune_method": "prune_by_noise_rate",
            },
        },
    }
)
```

### Working with Large Datasets

For large datasets, use pre-computed k-nearest neighbor graphs to improve performance:

```python
from sklearn.neighbors import NearestNeighbors

# Create a KNN graph more efficiently
nbrs = NearestNeighbors(n_neighbors=10).fit(your_features)
knn_graph = nbrs.kneighbors_graph(mode="distance")

# Pass the pre-computed graph to Datalab
lab.find_issues(knn_graph=knn_graph, pred_probs=your_pred_probs)
```

Alternatively, for extremely large datasets, consider using the batched version:

```python
from cleanlab.experimental.label_issues_batched import find_label_issues_batched

batch_size = 10000
indices_with_issues = find_label_issues_batched(
    labels_file="labels.npy", 
    pred_probs_file="pred_probs.npy", 
    batch_size=batch_size
)
```

Sources: [docs/source/tutorials/datalab/workflows.ipynb:18-224](), [docs/source/tutorials/faq.ipynb:301-337](), [cleanlab/experimental/label_issues_batched.py:59-162](), [docs/source/tutorials/datalab/datalab_advanced.ipynb:375-467]()

## Input Requirements

Datalab operates on the following inputs:

### Dataset

The dataset you want to audit, passed to the `Datalab` constructor:
- Must be a supported format (DataFrame, dict, list, HF dataset, etc.)
- If performing classification, should have a label column identified by `label_name`

### Predicted Probabilities (`pred_probs`)

Out-of-sample predicted class probabilities for each example:
- For classification: shape `(num_examples, num_classes)`
- For regression: shape `(num_examples,)` containing predicted values
- For multi-label: shape `(num_examples, num_classes)` with independent probabilities per class
- Should be from cross-validation to ensure they're out-of-sample

### Features (`features`)

Numeric vector representations of each example (optional):
- Shape `(num_examples, num_features)`
- Can be raw features or embeddings from a model
- Enables detection of more issue types (outliers, duplicates, etc.)

### KNN Graph (`knn_graph`)

A pre-computed k-nearest neighbors graph (optional):
- Sparse CSR matrix of shape `(num_examples, num_examples)`
- Contains distances between examples
- Can improve performance for large datasets

Sources: [cleanlab/datalab/datalab.py:184-248](), [docs/source/tutorials/pred_probs_cross_val.rst:1-27]()

## Integration within Cleanlab

Datalab fits within the cleanlab ecosystem as the high-level interface that leverages the core algorithms:

```mermaid
graph TD
    User["User"] -->|"High-level Usage"| Datalab["Datalab"]
    User -->|"High-level Usage"| CleanLearning["CleanLearning"]
    User -->|"Low-level Usage"| CoreAPI["Core APIs"]
    
    Datalab -->|"Uses"| CoreComponents["Core Components"]
    CleanLearning -->|"Uses"| CoreComponents
    CoreAPI -->|"Direct Access"| CoreComponents
    
    CoreComponents --> Count["count Module"]
    CoreComponents --> Filter["filter Module"] 
    CoreComponents --> Rank["rank Module"]
    
    Datalab -->|"Detects"| Issues["Various Data Issues"]
    Issues --> Label["Label Issues"]
    Issues --> Outlier["Outliers"]
    Issues --> Duplicate["Near Duplicates"]
    Issues --> NonIID["Non-IID Data"]
    Issues --> OtherIssues["Other Issues..."]
    
    CleanLearning -->|"Trains Robust Models with"| CleanData["Clean Data Subset"]
```

Datalab serves as the primary entry point for most users who want to inspect their data quality, whereas CleanLearning provides methods for training robust models after identifying problematic data.

Sources: [README.md:92-118](), [docs/source/index.rst:50-113]()

## Supported Tasks and Data Types

| Task Type | Supported | Issue Types | Example Usage |
|-----------|-----------|-------------|--------------|
| Classification | ✓ | All | `Datalab(data, label_name="label", task="classification")` |
| Regression | ✓ | Most | `Datalab(data, label_name="target", task="regression")` |
| Multi-label | ✓ | Most | `Datalab(data, label_name="labels", task="multilabel")` |
| Token Classification | Partial* | Limited | Use specialized cleanlab modules |
| Object Detection | Partial* | Limited | Use specialized cleanlab modules |

*Full Datalab support for these tasks is planned; currently available through task-specific modules

Datalab works with all data modalities:
- Tabular data
- Text data 
- Image data
- Audio data
- Any data that can be represented as features or used to train a model

Sources: [docs/source/tutorials/datalab/tabular.ipynb:14-16](), [docs/source/tutorials/datalab/text.ipynb:14-22](), [docs/source/tutorials/regression.ipynb:16-26](), [docs/source/tutorials/multilabel_classification.ipynb:10-16]()

## Best Practices

1. **Use cross-validation** for out-of-sample `pred_probs` - never use in-sample predictions for finding label issues.

2. **Provide both `pred_probs` and `features`** when possible for more comprehensive issue detection.

3. **Address highest priority issues first**, then re-run the analysis:
   - Fix label issues before training final models
   - Remove or handle extreme outliers
   - Address class imbalance with appropriate techniques

4. **Customize thresholds** for your specific dataset:
   ```python
   lab.find_issues(
       pred_probs=pred_probs,
       issue_types={"label": {"filter_by": "confident_learning", "frac_noise": 0.1}}
   )
   ```

5. **For image data, specify the image column** to enable image-specific checks:
   ```python
   lab = Datalab(data=dataset, label_name="label", image_key="image")
   ```

Sources: [docs/source/tutorials/pred_probs_cross_val.rst:15-27](), [docs/source/tutorials/faq.ipynb:481-513]()

## Example Workflows

### Basic Data Audit Workflow

```python
from cleanlab import Datalab
from sklearn.model_selection import cross_val_predict

# Train a model and get out-of-sample predicted probabilities
pred_probs = cross_val_predict(
    estimator=your_model,
    X=features, 
    y=labels, 
    cv=5, 
    method="predict_proba"
)

# Create feature embeddings from your data
# (could be raw features or embeddings from a model)
features = get_embeddings(data)

# Audit your data
lab = Datalab(data=dataset, label_name="label")
lab.find_issues(pred_probs=pred_probs, features=features)

# Get a comprehensive report
lab.report()

# Fix the issues identified
fixed_dataset = fix_issues(dataset, lab.get_issues())
```

### Advanced Data Audit

```python
# Initialize Datalab with more control
lab = Datalab(
    data=dataset, 
    label_name="label", 
    task="classification",
    verbosity=2  # More detailed output
)

# Focus on specific issue types
lab.find_issues(
    pred_probs=pred_probs,
    features=features,
    issue_types={
        "label": {
            "clean_learning_kwargs": {"prune_method": "prune_by_noise_rate"}
        },
        "outlier": {},
        "near_duplicate": {"threshold": 0.05}
    }
)

# Get results by issue type
label_issues = lab.get_issues("label")
outliers = lab.get_issues("outlier")
near_duplicates = lab.get_issues("near_duplicate")

# Take action on issues found
dataset_cleaned = remove_issues(dataset, label_issues, outliers)
```

Sources: [docs/source/tutorials/datalab/datalab_quickstart.ipynb:217-233](), [docs/source/tutorials/datalab/workflows.ipynb:183-196]()

## Conclusion

Datalab provides a comprehensive, user-friendly interface for detecting various issues in machine learning datasets. By leveraging outputs from any model (without requiring access to the model itself), it can identify potential problems that may negatively impact model performance or reliability. This makes it an essential tool in any data-centric AI workflow.

For training robust models after identifying label issues, see [CleanLearning](#2.2). For more specific tasks or advanced use cases, consider the specialized modules in the cleanlab library.

Sources: [README.md:25-45](), [docs/source/index.rst:50-125]()

---

# Page: CleanLearning

# CleanLearning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cleanlab/classification.py](cleanlab/classification.py)
- [cleanlab/experimental/label_issues_batched.py](cleanlab/experimental/label_issues_batched.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/faq.ipynb](docs/source/tutorials/faq.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)
- [tests/test_classification.py](tests/test_classification.py)

</details>



CleanLearning is a core component of cleanlab that enables robust machine learning with noisy labels. It provides functionality to automatically detect label issues in datasets, train models on clean subsets of the data, and make predictions as if the model had been trained on data without label errors. Unlike standard machine learning methods that simply train on data as-is, CleanLearning implements data-centric AI workflows to create more reliable models even when training data contains significant labeling errors.

For a broader overview of data issue detection capabilities beyond label errors, see [Datalab](#2.1). For higher-level dataset assessment features, see [Dataset Health Assessment](#2.3).

## Architecture and Integration

CleanLearning serves as a wrapper around any machine learning classifier that follows the scikit-learn API, providing a cleanlab-enhanced version that can handle noisy labels.

```mermaid
graph TD
    User[User] --> |"Uses"| CL["CleanLearning class"]
    CL --> |"Uses"| Count["count module\n(confident_joint estimation)"]
    CL --> |"Uses"| Filter["filter module\n(find_label_issues)"]
    CL --> |"Uses"| Rank["rank module\n(label_quality_scores)"]
    CL --> |"Wraps"| Classifier["ML Classifier\n(sklearn API compatible)"]
    
    Count --> |"Estimates"| NM["Noise Matrix\nself.noise_matrix"]
    Count --> |"Computes"| CJ["Confident Joint\nself.confident_joint"]
    Filter --> |"Returns"| LI["Label Issues\nself.label_issues_mask"]
    Rank --> |"Scores"| LQ["Label Quality\nself.label_issues_df"]
    
    CL --> |"fit() returns"| RM["Robust Model\nself.clf trained on clean data"]
    RM --> |"Provides"| Pred["predict()\npredict_proba()\nscore()"]
    
    subgraph "Core CleanLearning Capabilities"
        NM
        CJ
        LI
        LQ
    end
```

Sources: [cleanlab/classification.py:155-162](cleanlab/classification.py:155-162), [cleanlab/classification.py:228-279](cleanlab/classification.py:228-279)

## How CleanLearning Works

CleanLearning implements a workflow for training robust models with noisy labels:

```mermaid
flowchart TD
    Data["Data with Noisy Labels"] --> CleanLearning
    MLModel["ML Model (sklearn-compatible)"] --> CleanLearning
    
    CleanLearning --> |"find_label_issues"| DetectIssues["Detect Label Issues"]
    DetectIssues --> |"Cross-validation"| CV["Compute pred_probs"]
    CV --> |"filter.find_label_issues"| IdentifyIssues["Identify Issues"]
    
    IdentifyIssues --> |"Issue Mask"| CleanData["Create Clean Dataset"]
    CleanData --> |"Train Model"| TrainClean["Train on Clean Data"]
    TrainClean --> RobustModel["Robust Model"]
    
    subgraph "CleanLearning Class"
        DetectIssues
        CleanData
        TrainClean
    end
    
    RobustModel --> |"predict"| Predictions["Make Predictions"]
    RobustModel --> |"score"| Evaluation["Evaluate Performance"]
```

Sources: [cleanlab/classification.py:281-603](cleanlab/classification.py:281-603), [cleanlab/classification.py:696-905](cleanlab/classification.py:696-905)

## Key Features

### 1. Label Issue Detection

CleanLearning can automatically find potential label errors in your dataset using confident learning algorithms:

```python
# One line of code to find label issues
issues = CleanLearning(your_classifier).find_label_issues(data, labels)
```

The `find_label_issues` method performs cross-validation to get out-of-sample predicted probabilities and then uses these to identify which examples are likely mislabeled. The results are returned as a DataFrame with information about each potential label issue.

Sources: [cleanlab/classification.py:696-905](cleanlab/classification.py:696-905)

### 2. Robust Model Training

CleanLearning trains models that are robust to label noise by:
1. Identifying label issues
2. Pruning examples with label issues
3. Training the model on the clean subset of data
4. Optionally applying sample weights to account for removed data

```python
# Train a robust model
cl = CleanLearning(your_classifier)
cl.fit(X_train, labels)
predictions = cl.predict(X_test)
```

The pruning step ensures the model doesn't learn from bad examples, resulting in better generalization.

Sources: [cleanlab/classification.py:281-603](cleanlab/classification.py:281-603)

### 3. Efficient Handling of Large Datasets

For large datasets with memory constraints, CleanLearning provides a low-memory option that processes data in batches:

```python
# Use low_memory for large datasets
cl = CleanLearning(your_classifier, low_memory=True)
cl.fit(X_train, labels)
```

This feature uses `find_label_issues_batched` from the `experimental.label_issues_batched` module to find label issues without loading the entire dataset into memory.

Sources: [cleanlab/classification.py:278](cleanlab/classification.py:278), [cleanlab/experimental/label_issues_batched.py:59-243](cleanlab/experimental/label_issues_batched.py:59-243)

### 4. Integration with Various ML Frameworks

CleanLearning works with any classifier that follows the scikit-learn API:

```mermaid
graph TD
    CL["CleanLearning"] --> |"Wraps"| SKLearn["Native sklearn models"]
    CL --> |"Wraps via adapters"| PyTorch["PyTorch models"]
    CL --> |"Wraps via adapters"| TF["TensorFlow/Keras models"]
    CL --> |"Wraps"| Custom["Custom sklearn-compatible models"]
    
    subgraph "Required Methods"
        fit["clf.fit(X, y, sample_weight=None)"]
        predict["clf.predict(X)"]
        predict_proba["clf.predict_proba(X)"]
        score["clf.score(X, y, sample_weight=None)"]
    end
```

Sources: [cleanlab/classification.py:17-43](cleanlab/classification.py:17-43), [cleanlab/classification.py:164-188](cleanlab/classification.py:164-188)

## Usage Patterns

### Basic Usage

```python
from cleanlab.classification import CleanLearning
from sklearn.linear_model import LogisticRegression

# Initialize with any sklearn-compatible classifier
cl = CleanLearning(clf=LogisticRegression())

# Find label issues
issues = cl.find_label_issues(data, labels)

# Train robust model by automatically identifying and removing label issues
cl.fit(data, labels)

# Get predictions
predictions = cl.predict(test_data)
```

Sources: [README.md:93-104](README.md:93-104)

### Advanced Usage

CleanLearning provides several options for more specialized tasks:

1. **Providing pre-identified label issues**:
```python
# Find label issues first (e.g., to review them)
issues = cl.find_label_issues(data, labels)
# Train by passing in already identified issues (faster)
cl.fit(data, labels, label_issues=issues)
```

2. **Using sample weights**:
```python
# Provide custom sample weights
cl.fit(data, labels, sample_weight=custom_weights)
```

3. **Using pre-computed predicted probabilities**:
```python
# If you already have out-of-sample predicted probabilities
cl.fit(data, labels, pred_probs=pred_probs)
```

4. **Using noise matrices**:
```python
# If you have knowledge of the noise in your labels
cl.fit(data, labels, noise_matrix=nm)
```

Sources: [cleanlab/classification.py:363-386](cleanlab/classification.py:363-386), [cleanlab/classification.py:533-594](cleanlab/classification.py:533-594)

## Key Parameters and Attributes

### Important Parameters

| Parameter | Description |
|-----------|-------------|
| `clf` | The base classifier to wrap (sklearn-compatible) |
| `seed` | Random seed for reproducibility |
| `cv_n_folds` | Number of cross-validation folds for computing pred_probs |
| `find_label_issues_kwargs` | Parameters for `filter.find_label_issues` |
| `label_quality_scores_kwargs` | Parameters for `rank.get_label_quality_scores` |
| `low_memory` | Whether to use batch processing for large datasets |

Sources: [cleanlab/classification.py:228-279](cleanlab/classification.py:228-279)

### Important Attributes After Fitting

| Attribute | Description |
|-----------|-------------|
| `label_issues_df` | DataFrame with information about each potential label issue |
| `label_issues_mask` | Boolean mask identifying examples with label issues |
| `confident_joint` | Estimate of the joint distribution between true and observed labels |
| `noise_matrix` | Estimate of P(given label=k_s \| true label=k_y) |
| `inverse_noise_matrix` | Estimate of P(true label=k_y \| given label=k_s) |

Sources: [cleanlab/classification.py:431-453](cleanlab/classification.py:431-453)

## Limitations and Considerations

1. **Model Requirements**: The wrapped classifier must implement the scikit-learn API (`fit`, `predict`, `predict_proba`).

2. **Label Format**: Labels must be integers in the range 0 to K-1, where K is the number of classes.

3. **Out-of-Sample Predictions**: For best results, predicted probabilities should be out-of-sample (e.g., from cross-validation).

4. **Rare Classes**: Classes with very few examples may not be handled well, as there's not enough data to estimate label noise for them.

5. **Memory Usage**: For very large datasets, use the `low_memory=True` option which processes data in batches.

Sources: [cleanlab/classification.py:164-188](cleanlab/classification.py:164-188), [docs/source/tutorials/faq.ipynb:376-456](docs/source/tutorials/faq.ipynb:376-456)

## Integration with Other Cleanlab Components

CleanLearning is a key component of cleanlab's ecosystem for data-centric AI:

```mermaid
flowchart TD
    User[User] --> |"Uses"| CL["CleanLearning\nTrain robust models"]
    User --> |"Uses"| DL["Datalab\nComprehensive data auditing"]
    
    CL --> |"find_label_issues"| LI["Label Issues Detection"]
    CL --> |"fit & predict"| TM["Robust Model Training"]
    
    DL --> |"find_issues"| DA["Data Issue Detection\n(including labels)"]
    
    subgraph "Core Algorithms"
        Filter["filter module"]
        Count["count module"]
        Rank["rank module"]
    end
    
    LI --> Filter
    TM --> Count
    TM --> Filter
    DA --> Filter
    DA --> Count
    DA --> Rank
    
    LI --> |"Enables"| TM
```

CleanLearning works alongside other cleanlab modules like Datalab, which offers a more comprehensive data auditing capability beyond just label issues. While Datalab helps identify many types of data issues (outliers, near-duplicates, etc.), CleanLearning focuses specifically on training robust models with noisy labels.

Sources: [README.md:43-44](README.md:43-44), [docs/source/index.rst:87-99](docs/source/index.rst:87-99), [docs/source/tutorials/indepth_overview.ipynb:418-466](docs/source/tutorials/indepth_overview.ipynb:418-466)

---

# Page: Dataset Health Assessment

# Dataset Health Assessment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/dataset.py](cleanlab/dataset.py)
- [docs/source/cleanlab/dataset.rst](docs/source/cleanlab/dataset.rst)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)
- [tests/test_dataset.py](tests/test_dataset.py)

</details>



The Dataset Health Assessment module provides tools for evaluating the overall quality of classification datasets and identifying dataset-level issues that may affect model performance. While individual label issues can be found with Datalab's issue managers (see [Datalab](#2.1)) or directly with CleanLearning (see [CleanLearning](#2.2)), this module focuses on broader analysis at the class and dataset level, helping users make strategic decisions about class removal, class merging, and dataset improvement.

## Overview and Key Functions

The Dataset Health Assessment module provides four main functions, each addressing different aspects of dataset health:

```mermaid
graph TD
    DHA["Dataset Health Assessment"] --> RankClasses["rank_classes_by_label_quality()"]
    DHA --> FindOverlap["find_overlapping_classes()"]
    DHA --> HealthScore["overall_label_health_score()"]
    DHA --> HealthSummary["health_summary()"]
    
    RankClasses --> ClassQuality["Class-level Label Quality Analysis"]
    FindOverlap --> ClassOverlap["Class Overlap Analysis"]
    HealthScore --> OverallQuality["Dataset-level Quality Score"]
    
    HealthSummary --> |"Combines"| RankClasses
    HealthSummary --> |"Combines"| FindOverlap
    HealthSummary --> |"Combines"| HealthScore
    
    ClassQuality --> |"Returns"| QualityDF["DataFrame with columns:<br/>- Class Index<br/>- Label Issues<br/>- Inverse Label Issues<br/>- Label Noise<br/>- Inverse Label Noise<br/>- Label Quality Score"]
    
    ClassOverlap --> |"Returns"| OverlapDF["DataFrame with columns:<br/>- Class Index A<br/>- Class Index B<br/>- Num Overlapping Examples<br/>- Joint Probability"]
    
    OverallQuality --> |"Returns"| ScoreVal["Float value between 0 and 1"]
```

Sources: [cleanlab/dataset.py:32-504]()

## Typical Workflow

A typical workflow for using these functions involves:

```mermaid
graph LR
    Data["Dataset"] --> TrainModel["Train Model"]
    TrainModel --> PredProbs["Compute Out-of-Sample<br/>Predicted Probabilities"]
    PredProbs --> HealthSummary["health_summary()"]
    HealthSummary --> QualityScores["Identify Low-Quality Classes"]
    HealthSummary --> OverlappingClasses["Identify Overlapping Classes"]
    HealthSummary --> OverallScore["Get Overall Health Score"]
    QualityScores --> Improve["Improve Dataset Quality:<br/>- Clean specific classes<br/>- Remove problematic classes"]
    OverlappingClasses --> Merge["Consider Merging Classes:<br/>- Combine frequently confused classes<br/>- Refine class definitions"]
    OverallScore --> Measure["Track Improvement Over Time"]
```

Sources: [docs/source/tutorials/dataset_health.ipynb:236-254](), [docs/source/tutorials/indepth_overview.ipynb:550-621]()

## Detailed Function Descriptions

### rank_classes_by_label_quality

This function ranks all classes by their label quality, helping identify problematic classes that may need special attention.

```python
from cleanlab.dataset import rank_classes_by_label_quality
df = rank_classes_by_label_quality(labels=labels, pred_probs=pred_probs)
```

The returned DataFrame contains these key metrics:
- **Label Issues**: Estimated number of examples labeled as class k but should have a different label
- **Inverse Label Issues**: Estimated number of examples that should be labeled as class k but have been given another label
- **Label Noise**: Proportion of examples labeled as class k but should have a different label
- **Inverse Label Noise**: Proportion of examples that should be labeled as class k but have been given another label
- **Label Quality Score**: Proportion of examples with given label k that have been labeled correctly (1 - label_noise)

Classes are ranked in ascending order by Label Quality Score, so the most problematic classes appear first.

Sources: [cleanlab/dataset.py:32-124]()

### find_overlapping_classes

Identifies pairs of classes that are often mislabeled as one another, suggesting classes that might benefit from being merged or having their definitions refined.

```python
from cleanlab.dataset import find_overlapping_classes
df = find_overlapping_classes(labels=labels, pred_probs=pred_probs)
```

The returned DataFrame contains:
- **Class Index A**: The index of the first class in a pair
- **Class Index B**: The index of the second class in a pair
- **Num Overlapping Examples**: Estimated number of examples where the two classes overlap
- **Joint Probability**: The proportion of examples where the two classes overlap

This function can be run in either symmetric mode (default) or asymmetric mode (`asymmetric=True`), where the latter helps identify directional "is-a" relationships between classes (e.g., "car is a vehicle").

Sources: [cleanlab/dataset.py:127-299]()

### overall_label_health_score

Provides a single score between 0 and 1 measuring the overall quality of all labels in the dataset.

```python
from cleanlab.dataset import overall_label_health_score
score = overall_label_health_score(labels=labels, pred_probs=pred_probs)
```

A score of 1 suggests perfect labeling, while a score of 0.5 suggests that half of the dataset's labels have issues. This score can be tracked over time to measure improvements in dataset quality.

Sources: [cleanlab/dataset.py:302-374]()

### health_summary

Combines all the above functions to provide a comprehensive overview of dataset health.

```python
from cleanlab.dataset import health_summary
summary = health_summary(labels=labels, pred_probs=pred_probs)
```

The function returns a dictionary containing:
- `overall_label_health_score`: The overall dataset health score
- `joint`: The estimated joint distribution of noisy and true labels
- `classes_by_label_quality`: DataFrame of classes ranked by label quality
- `overlapping_classes`: DataFrame of overlapping class pairs

When `verbose=True` (default), it also prints a human-readable summary of the findings.

Sources: [cleanlab/dataset.py:377-504]()

## Implementation Details

These functions require one of the following input combinations:

1. `labels` and `pred_probs` (most common)
2. `joint` and `num_examples`
3. `confident_joint`

```mermaid
graph TD
    Inputs["Input Methods"] --> LabelsPredProbs["labels + pred_probs"]
    Inputs --> JointNumExamples["joint + num_examples"]
    Inputs --> ConfidentJoint["confident_joint"]
    
    LabelsPredProbs --> |"Internally uses"| EstimateJoint["estimate_joint()"]
    JointNumExamples --> |"Directly uses"| Joint["joint matrix"]
    ConfidentJoint --> |"Internally uses"| EstimateJoint
    
    EstimateJoint --> Joint
    
    Joint --> RankClasses["rank_classes_by_label_quality()"]
    Joint --> FindOverlap["find_overlapping_classes()"] 
    Joint --> HealthScore["overall_label_health_score()"]
    
    RankClasses --> |"Uses diagonal and<br/>marginals of joint"| ClassMetrics["Class quality metrics"]
    FindOverlap --> |"Uses off-diagonal<br/>elements of joint"| OverlapMetrics["Class overlap metrics"]
    HealthScore --> |"Uses trace of joint"| OverallMetric["Overall health score"]
    
    ClassMetrics --> HealthSummary["health_summary()"]
    OverlapMetrics --> HealthSummary
    OverallMetric --> HealthSummary
```

Sources: [cleanlab/dataset.py:96-100](), [cleanlab/dataset.py:272-278](), [cleanlab/dataset.py:359-366]()

The main internal workings of these functions rely on the joint distribution of noisy and true labels, which is estimated using the `estimate_joint()` function from the `count` module. This joint matrix contains probabilities for each (given label, true label) pair.

## Example Usage

Here's a simple example of using the health_summary function:

```python
from cleanlab.dataset import health_summary
from sklearn.model_selection import cross_val_predict
from sklearn.linear_model import LogisticRegression

# Assume data and labels are already defined
model = LogisticRegression()
pred_probs = cross_val_predict(model, data, labels, cv=3, method="predict_proba")

# Get a comprehensive health summary
summary = health_summary(
    labels=labels,
    pred_probs=pred_probs,
    class_names=["Class1", "Class2", "Class3"],  # Optional but recommended
    verbose=True  # Print human-readable summary
)

# Access specific parts of the summary
class_quality = summary["classes_by_label_quality"]
overlapping = summary["overlapping_classes"]
overall_score = summary["overall_label_health_score"]
```

Sources: [docs/source/tutorials/indepth_overview.ipynb:690-712](), [docs/source/tutorials/dataset_health.ipynb:236-254]()

## Integration with Other Cleanlab Components

The Dataset Health Assessment module integrates with other Cleanlab components as follows:

```mermaid
graph TD
    User["User/Client"] --> Datalab["Datalab"]
    User --> CleanLearning["CleanLearning"]
    User --> DirectUse["Direct API Usage"]
    
    DirectUse --> DatasetModule["dataset module"]
    Datalab --> |"Uses for dataset info"| DatasetModule
    CleanLearning --> |"Can provide confident_joint"| DatasetModule
    
    DatasetModule --> RankClassesFunc["rank_classes_by_label_quality()"]
    DatasetModule --> FindOverlapFunc["find_overlapping_classes()"]
    DatasetModule --> HealthScoreFunc["overall_label_health_score()"]
    DatasetModule --> HealthSummaryFunc["health_summary()"]
    
    RankClassesFunc --> |"Uses"| CountModule["count module"]
    FindOverlapFunc --> |"Uses"| CountModule
    HealthScoreFunc --> |"Uses"| CountModule
    
    CountModule --> EstimateJoint["estimate_joint()"]
    CountModule --> NumLabelIssues["num_label_issues()"]
    
    DatasetModule --> |"Provides"| DatasetInsights["Dataset-level Insights"]
    DatasetInsights --> QualityByClass["Class Quality Ranking"]
    DatasetInsights --> OverlappingClasses["Overlapping Classes"]
    DatasetInsights --> OverallQuality["Overall Dataset Quality"]
```

Sources: [cleanlab/dataset.py:96-100](), [cleanlab/dataset.py:458-478](), [cleanlab/dataset.py:363-366]()

## Common Use Cases

1. **Identifying problematic classes**: Use `rank_classes_by_label_quality` to find classes with low label quality that might need special attention or removal.

2. **Discovering classes to merge**: Use `find_overlapping_classes` to identify classes that are frequently confused, suggesting they might benefit from being merged.

3. **Tracking dataset improvement**: Use `overall_label_health_score` to monitor dataset quality as you clean and improve your data over time.

4. **Comprehensive dataset audit**: Use `health_summary` to get a complete overview of dataset health before training models on the data.

5. **Dataset comparison**: Compare health scores across different datasets to identify which ones might need more attention.

Sources: [docs/source/tutorials/indepth_overview.ipynb:550-748](), [docs/source/tutorials/dataset_health.ipynb:236-254]()

## Limitations

- The quality of the assessment depends on the quality of the predicted probabilities. Using better models to generate these probabilities will lead to more accurate assessments.
- For multi-label classification, special versions of these functions exist in the `multilabel_classification.dataset` module.
- These functions primarily analyze label issues and class relationships, not other dataset issues like outliers or data imbalance.

Sources: [cleanlab/dataset.py:91-93](), [cleanlab/dataset.py:267-269](), [cleanlab/dataset.py:345-347]()

---

# Page: Label Issue Detection Algorithms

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

# Page: Confident Learning

# Confident Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/count.py](cleanlab/count.py)
- [cleanlab/filter.py](cleanlab/filter.py)
- [cleanlab/internal/util.py](cleanlab/internal/util.py)
- [cleanlab/internal/validation.py](cleanlab/internal/validation.py)
- [cleanlab/rank.py](cleanlab/rank.py)
- [tests/test_filter_count.py](tests/test_filter_count.py)
- [tests/test_latent_algebra.py](tests/test_latent_algebra.py)
- [tests/test_util.py](tests/test_util.py)

</details>



Confident Learning (CL) is the theoretical framework that underpins the cleanlab library's approach to identifying and correcting label errors in datasets. This page explains the mathematical foundations of Confident Learning and how it's implemented in the cleanlab codebase.

For information about specific label issue detection methods that build on Confident Learning, see [Label Issue Detection Algorithms](#3) and for task-specific implementations, see [Task-Specific Modules](#4).

## Overview of Confident Learning

Confident Learning works by using a model's predicted probabilities to estimate the joint distribution of noisy (observed) and true (latent) labels. By identifying examples where the model's predictions confidently disagree with the given labels, CL can detect potential label errors without requiring ground truth.

The key insight of Confident Learning is that we can estimate which examples are likely mislabeled by looking at the confident joint distribution - examples in the off-diagonal cells of this matrix represent instances where the model is confident the true label differs from the given label.

```mermaid
flowchart TD
    A["Dataset with Noisy Labels"]
    B["Predicted Probabilities"] 
    C["Confident Joint"]
    D["Noise Matrices"]
    E["Label Issues Identified"]
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> E
```

Sources:
- [cleanlab/count.py:462-532]()
- [cleanlab/filter.py:72-210]()

## Core Mathematical Concepts

### The Confident Joint

The confident joint is a key data structure in Confident Learning that counts the examples that are confidently labeled as each class pair. It estimates a confident subset of the joint distribution of noisy and true labels, denoted as P(given label, true label).

Let's define the notation:
- `s`: The given (potentially noisy) label
- `y`: The unknown true label
- `K`: Number of classes

The confident joint has dimensions (K × K), where entry (i, j) counts examples with given label i that are confidently predicted to have true label j.

```mermaid
flowchart LR
    subgraph "Confident Joint Computation"
        A["Labels (s)"] --> C
        B["Predicted Probabilities"] --> C
        C["compute_confident_joint()"] --> D["Confident Joint Matrix"]
        E["Thresholds"] --> C
    end
    
    subgraph "Confident Joint Matrix Structure"
        D1["Given\True"] --> D2["y=0"]
        D1 --> D3["y=1"]
        D1 --> D4["y=K-1"]
        D5["s=0"] --> D6["Count(s=0,y=0)"]
        D5 --> D7["Count(s=0,y=1)"]
        D5 --> D8["..."]
        D9["s=1"] --> D10["Count(s=1,y=0)"]
        D9 --> D11["Count(s=1,y=1)"]
        D9 --> D12["..."]
        D13["s=K-1"] --> D14["..."]
        D13 --> D15["..."]
        D13 --> D16["Count(s=K-1,y=K-1)"]
    end
```

Sources:
- [cleanlab/count.py:462-532]()
- [cleanlab/count.py:200-225]()

### Confident Thresholds

Confident Learning uses thresholds to determine if an example should be confidently counted into a particular true class. For each class k, a threshold is computed, above which an example is considered to confidently belong to class k.

```mermaid
flowchart LR
    A["Predicted Probabilities"] --> B["Compute Confident Thresholds"]
    B --> C["Class-specific\nThresholds"]
    C --> D["Examples with p(y=k|x) > thresholds[k]\nare confidently counted as class k"]
```

Sources:
- [cleanlab/count.py:473-532]()

### Noise Matrices

Confident Learning estimates two important matrices:

1. **Noise Matrix** (P(s|y)): The probability of observing label s given the true label y
2. **Inverse Noise Matrix** (P(y|s)): The probability of the true label y given the observed label s

```mermaid
flowchart TD
    subgraph "Latent Structure Estimation"
        A["Confident Joint"] --> B["estimate_latent()"]
        C["Labels"] --> B
        B --> D["Prior p(y)"]
        B --> E["Noise Matrix\nP(s|y)"]
        B --> F["Inverse Noise Matrix\nP(y|s)"]
    end
```

Sources:
- [cleanlab/count.py:725-770]()
- [cleanlab/internal/latent_algebra.py:10-142]()

## Implementation in cleanlab

The Confident Learning framework is primarily implemented in the `count.py` module, with supporting functions in `internal/latent_algebra.py` and application in `filter.py` and `rank.py`.

### Key Functions and Workflow

```mermaid
flowchart TD
    subgraph "Confident Learning Core Functions"
        A["compute_confident_joint()"] --> B["calibrate_confident_joint()"]
        B --> C["estimate_joint()"]
        C --> D["estimate_latent()"]
        D --> E["Noise Matrices\nand Prior p(y)"]
    end
    
    subgraph "Application in cleanlab"
        E --> F["find_label_issues()"]
        F --> G["order_label_issues()"]
        G --> H["Ranked Label Issues"]
    end
```

Sources:
- [cleanlab/count.py:462-532]()
- [cleanlab/count.py:237-308]()
- [cleanlab/count.py:345-416]()
- [cleanlab/count.py:725-770]()
- [cleanlab/filter.py:72-210]()
- [cleanlab/rank.py:415-478]()

### The `compute_confident_joint` Function

This is the central function in Confident Learning. It creates a count matrix where each entry (i,j) represents the number of examples with given label i that are confidently predicted to have true label j.

```mermaid
flowchart LR
    subgraph "compute_confident_joint Function"
        A["Labels"] --> B["compute_confident_joint()"]
        C["Predicted Probabilities"] --> B
        D["Thresholds (optional)"] --> B
        B --> E["Confident Joint Matrix"]
        F["calibrate (bool)"] --> B
        G["multi_label (bool)"] --> B
    end
```

Sources:
- [cleanlab/count.py:462-532]()

The confident joint is computed by:
1. Finding thresholds for confident class membership (if not provided)
2. Determining which examples confidently belong to each class 
3. Counting these examples in a K×K matrix

Example of how the confident joint is calculated (simplified):

```
# Confident examples are those that we are confident have true_label = k
# For every pair of given label k_s and predicted true label k_y:
for k_s in range(K): # k_s is the class value k of noisy labels `s`
    for k_y in range(K): # k_y is the (guessed) class k of true_label
        cj[k_s][k_y] = sum((pred_probs[:,k_y] >= thresholds[k_y]) & (labels == k_s))
```

Sources:
- [cleanlab/count.py:543-570]()

### Calibrating the Confident Joint

The `calibrate_confident_joint` function ensures that the row sums of the confident joint match the observed label distribution and that the entire joint sums to the number of examples.

```mermaid
flowchart LR
    A["Confident Joint"] --> B["calibrate_confident_joint()"]
    C["Labels"] --> B
    B --> D["Calibrated Confident Joint"]
```

Sources:
- [cleanlab/count.py:237-308]()

### Estimating the Joint Distribution

The `estimate_joint` function converts the confident joint count matrix to a probability distribution by normalizing the counts.

```mermaid
flowchart LR
    A["Confident Joint"] --> B["estimate_joint()"]
    C["Labels"] --> B
    D["Predicted Probabilities"] --> B
    B --> E["Joint Distribution P(s,y)"]
```

Sources:
- [cleanlab/count.py:345-416]()

### Estimating Latent Distributions

The `estimate_latent` function uses the confident joint to estimate:
1. The prior distribution of true labels p(y)
2. The noise matrix P(s|y)
3. The inverse noise matrix P(y|s)

```mermaid
flowchart LR
    A["Confident Joint"] --> B["estimate_latent()"]
    C["Labels"] --> B
    D["py_method (string)"] --> B
    B --> E["Prior p(y)"]
    B --> F["Noise Matrix"]
    B --> G["Inverse Noise Matrix"]
```

Sources:
- [cleanlab/count.py:725-770]()

### Finding Label Issues

The core application of Confident Learning is to identify potential label errors. The `find_label_issues` function uses the confident joint to detect examples that are likely mislabeled.

```mermaid
flowchart LR
    A["Labels"] --> C
    B["Predicted Probabilities"] --> C
    C["find_label_issues()"] --> D["Boolean Mask of Label Issues"]
    E["filter_by (string)"] --> C
    F["return_indices_ranked_by (string)"] --> C
```

Sources:
- [cleanlab/filter.py:72-210]()

### Filter Methods

The `find_label_issues` function supports several methods to filter and identify label issues:

1. **prune_by_noise_rate**: Filters examples with high probability of being mislabeled based on the noise rates
2. **prune_by_class**: Filters examples with lowest self-confidence within each class
3. **both**: Intersection of prune_by_noise_rate and prune_by_class
4. **confident_learning**: Directly uses the off-diagonal entries of the confident joint
5. **predicted_neq_given**: Filters examples where the predicted class doesn't match the given label
6. **low_normalized_margin**: Filters examples with smallest normalized margin
7. **low_self_confidence**: Filters examples with smallest self-confidence

Sources:
- [cleanlab/filter.py:138-155]()

## Performance and Complexity Considerations

Confident Learning has been designed to be computationally efficient:

1. The main operations in computing the confident joint are vectorized
2. Many methods support parallel processing (controlled by the `n_jobs` parameter)
3. For large datasets, operations use efficient numpy array manipulations

The computational complexity is primarily determined by:
- Number of examples (N)
- Number of classes (K)
- The method used for finding label issues

For most operations, the complexity is O(NK) or O(K²), making it efficient even for large datasets.

Sources:
- [cleanlab/filter.py:304-428]()
- [cleanlab/count.py:594-621]()

## Applications and Extensions

Confident Learning can be applied to various domains and classification tasks:

1. **Standard (multi-class) classification**: Where each example belongs to one class
2. **Multi-label classification**: Where each example can belong to multiple classes
3. **Various modalities**: Text, images, tabular data, etc.

The core functions automatically handle different dataset settings, particularly through the `multi_label` parameter.

```mermaid
flowchart TD
    A["Confident Learning"] --> B["Standard Classification\n(multi-class)"]
    A --> C["Multi-label Classification"]
    A --> D["Various Data Modalities"]
    
    B --> E["Text Data"]
    B --> F["Image Data"]
    B --> G["Tabular Data"]
    
    C --> H["Text Data"]
    C --> I["Image Data"]
    C --> J["Tabular Data"]
```

Sources:
- [cleanlab/count.py:24-29]()
- [cleanlab/count.py:509-534]()
- [cleanlab/filter.py:17-23]()

## Theoretical Foundation

Confident Learning is based on the theoretical understanding that label noise can be characterized by the joint distribution of noisy and true labels. By estimating this joint distribution and identifying examples in the off-diagonal entries (where the given label differs from the probable true label), CL provides a principled approach to finding label errors.

The mathematical guarantees of Confident Learning rely on:
1. The theoretical bounds on the error in estimating the joint distribution
2. The relationship between the confident joint and the true joint distribution
3. Properties of the noise matrices derived from the joint distribution

These foundations make CL a robust framework for dealing with noisy labels in machine learning datasets.

Sources:
- [cleanlab/count.py:17-23]()
- [cleanlab/internal/latent_algebra.py:10-142]()

## Summary

Confident Learning provides a principled framework for identifying label errors in datasets, estimating the joint distribution of noisy and true labels, and characterizing the noise in labeled data. The cleanlab library implements these concepts through a set of efficient functions for computing the confident joint, estimating noise matrices, and finding label issues.

By understanding the mathematical foundations and implementation details covered in this page, you can better leverage the capabilities of cleanlab for improving dataset quality and building robust machine learning models in the presence of label noise.

---

# Page: Label Quality Scoring

# Label Quality Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/count.py](cleanlab/count.py)
- [cleanlab/filter.py](cleanlab/filter.py)
- [cleanlab/internal/validation.py](cleanlab/internal/validation.py)
- [cleanlab/rank.py](cleanlab/rank.py)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)
- [tests/test_filter_count.py](tests/test_filter_count.py)

</details>



This page documents cleanlab's label quality scoring system, which evaluates the quality of labels in classification datasets. Label quality scores quantify how likely each given label is to be correct, with lower scores indicating labels that are more likely to be erroneous. These scores serve as the foundation for identifying label issues and understanding dataset health.

For information about finding specific label issues, see [Label Issue Detection Algorithms](#3). For information about improved training with noisy labels, see [CleanLearning](#2.2).

## Overview of Label Quality Scoring

Label quality scoring in cleanlab computes a quality score for every example in a dataset, ranging from 0 to 1:
- 1 indicates a clean label (very likely correct)
- 0 indicates a dirty label (very likely incorrect)

The scoring requires:
1. Given labels for each example in the dataset
2. Model-predicted class probabilities for each example (preferably out-of-sample from cross-validation)

```mermaid
flowchart TD
    subgraph "Label Quality Scoring System"
        A["Dataset Examples"] --> B["Model"]
        B --> C["Predicted Probabilities"]
        A --> D["Given Labels"]
        C --> E["Label Quality Scoring Methods"]
        D --> E
        E --> F["Label Quality Scores"]
        F --> G["Identify Label Issues"]
        F --> H["Rank Examples"]
        F --> I["Dataset Health Assessment"]
    end
```

Sources: [cleanlab/rank.py:17-32](). [docs/source/tutorials/indepth_overview.ipynb:454-466]().

## Scoring Methods

Cleanlab provides three primary methods for computing label quality scores, each with different strengths for detecting specific types of label issues.

### Self-confidence

The self-confidence score is simply the model's predicted probability for the given label of an example. For an example with label `k` and predicted probabilities vector `P`, the self-confidence is `P[k]`.

Self-confidence works well for identifying:
- Out-of-distribution examples
- Examples that don't clearly belong to any class
- Examples that might belong to multiple classes

```python
# Example: For a data point with label 2 and pred_probs [0.1, 0.2, 0.7], 
# the self-confidence score would be 0.7
```

Sources: [cleanlab/rank.py:481-513]().

### Normalized Margin

The normalized margin score is the difference between the probability of the given label and the maximum probability of any other label, normalized to [0, 1]. For an example with label `k` and predicted probabilities vector `P`, the margin is:

```
P[k] - max(P[j] for j != k)
```

This score is then normalized to range from 0 to 1, with lower values indicating more likely mislabeled examples.

Normalized margin works best for identifying:
- Class conditional label errors (where another class is clearly more appropriate than the given label)

Sources: [cleanlab/rank.py:516-559]().

### Confidence-weighted Entropy

The confidence-weighted entropy score combines information from prediction entropy and self-confidence. It is calculated as:

```
normalized_entropy(P) / self_confidence
```

This score is then transformed to ensure values between 0 and 1.

Confidence-weighted entropy can be effective at identifying complex label errors that involve both uncertainty and confidence issues.

Sources: [cleanlab/rank.py:562-599]().

## Computing Label Quality Scores

```mermaid
flowchart LR
    subgraph "get_label_quality_scores Function"
        A["labels"] --> D["_compute_label_quality_scores"]
        B["pred_probs"] --> D
        C["method"] --> D
        E["adjust_pred_probs"] --> D
        D --> F["Label Quality Scores"]
        D -.-> G["get_self_confidence_for_each_label"]
        D -.-> H["get_normalized_margin_for_each_label"]
        D -.-> I["get_confidence_weighted_entropy_for_each_label"]
    end
```

The main function for computing label quality scores is `get_label_quality_scores`, which takes the following parameters:

- `labels`: A discrete vector of labels
- `pred_probs`: An array of model-predicted probabilities of shape (n_examples, n_classes)
- `method`: Scoring method to use ('self_confidence', 'normalized_margin', or 'confidence_weighted_entropy')
- `adjust_pred_probs`: Optional boolean to account for class imbalance by adjusting probabilities

This function returns an array of scores, one per example, between 0 and 1.

```python
# Example: 
from cleanlab.rank import get_label_quality_scores
scores = get_label_quality_scores(
    labels=labels, 
    pred_probs=pred_probs, 
    method="self_confidence"
)
```

Sources: [cleanlab/rank.py:50-134]().

### Adjusting for Class Imbalance

When `adjust_pred_probs=True`, the predicted probabilities are adjusted to account for class imbalance by:
1. Subtracting class-specific confident thresholds from the predicted probabilities
2. Renormalizing the probabilities

This adjustment can improve scoring in imbalanced datasets, where the model might be biased toward common classes.

Sources: [cleanlab/internal/label_quality_utils.py](), [cleanlab/rank.py:165-168]().

## Ensemble Label Quality Scoring

For improved robustness, cleanlab supports ensemble label quality scoring, which combines scores from multiple models. This is particularly useful when individual models might have biases or limitations.

```mermaid
flowchart TD
    subgraph "Ensemble Label Quality Scoring"
        A["Multiple Models"] --> B["Multiple Prediction Probabilities"]
        B --> C["Individual Label Quality Scores"]
        C --> D["Weighting Scheme"]
        D --> E["Ensemble Label Quality Score"]
        F["Weighting Options"] --> D
    end
    F --> G["Uniform"]
    F --> H["Model Accuracy"]
    F --> I["Log-loss Search"]
    F --> J["Custom Weights"]
```

The `get_label_quality_ensemble_scores` function takes:
- `labels`: Given labels
- `pred_probs_list`: List of predicted probabilities from different models
- `method`: Scoring method
- `weight_ensemble_members_by`: How to weight each model's scores ('uniform', 'accuracy', 'log_loss_search', or 'custom')

Sources: [cleanlab/rank.py:175-383]().

## Finding Top Issues and Ranking

Once label quality scores are computed, you can identify the most problematic examples:

```python
# Find top 10 issues
from cleanlab.rank import find_top_issues
top_issue_indices = find_top_issues(quality_scores, top=10)
```

For examples already identified as label issues, you can sort them by severity:

```python
# Order label issues by quality
from cleanlab.rank import order_label_issues
ordered_indices = order_label_issues(
    label_issues_mask, 
    labels, 
    pred_probs, 
    rank_by="self_confidence"
)
```

Sources: [cleanlab/rank.py:386-478]().

## Integration with Other Cleanlab Components

Label quality scoring is fundamental to many cleanlab operations:

```mermaid
flowchart TD
    subgraph "cleanlab System"
        LQS["Label Quality Scoring<br>(rank.py)"] --> FILTER["Issue Identification<br>(filter.py)"]
        LQS --> COUNT["Label Statistics<br>(count.py)"]
        FILTER --> CL["CleanLearning<br>(classification.py)"]
        COUNT --> CL
        LQS --> DH["Dataset Health<br>(dataset.py)"]
        FILTER --> DL["Datalab<br>(datalab.py)"]
        LQS --> DL
    end
```

- **Filter Module**: Uses label quality scores to identify label issues
- **Count Module**: Estimates noise matrices and confident joint distributions
- **CleanLearning**: Trains robust models using cleaned data
- **Dataset Module**: Assesses overall dataset health
- **Datalab**: Provides a comprehensive interface for detecting issues

Sources: [cleanlab/filter.py:73-464](), [cleanlab/count.py:67-190]().

## Technical Implementation Details

Label quality scoring implementation relies on several key components:

1. **Score Calculation**: Core scoring functions in `rank.py`
2. **Input Validation**: Ensures valid inputs through functions in `validation.py`
3. **Support for Different Tasks**: 
   - Standard classification (each example belongs to one class)
   - Multi-label classification (each example can belong to multiple classes)
   - Token classification (each token in text has a label)

The code is optimized for performance with large datasets, including features for:
- Clipping values to prevent numerical issues
- Vectorized operations for speed
- Proper handling of edge cases

Sources: [cleanlab/internal/validation.py:29-244](), [cleanlab/rank.py:137-172]().

## Usage in Workflows

Label quality scoring is a key part of several data-centric AI workflows:

### Identifying Label Issues

```python
# Find label issues using quality scores
from cleanlab.filter import find_label_issues

issues = find_label_issues(
    labels=labels,
    pred_probs=pred_probs,
    filter_by="low_self_confidence"  # Uses label quality scores
)
```

### Assessing Dataset Health

```python
# Evaluate overall dataset health
from cleanlab.dataset import health_summary

summary = health_summary(labels, pred_probs)  # Uses label quality scores internally
```

### Training Robust Models

```python
# Train a robust model with CleanLearning
from cleanlab.classification import CleanLearning

cl = CleanLearning(model)
cl.fit(data, labels)  # Uses label quality scores to identify issues
```

Sources: [docs/source/tutorials/indepth_overview.ipynb:417-466](), [docs/source/tutorials/dataset_health.ipynb:33-44]().

## Label Quality Scoring for Different ML Tasks

The label quality scoring system adapts to different machine learning tasks:

```mermaid
flowchart TD
    subgraph "Label Quality Scoring by Task"
        A["Standard Classification<br>(rank.py)"] --> D["Lower score = potential label error"]
        B["Multi-label Classification<br>(multilabel_classification)"] --> D
        C["Token Classification<br>(token_classification)"] --> D
    end
```

### Multi-label Classification

For multi-label classification (where each example can belong to multiple classes), cleanlab adapts the label quality scoring to handle the one-vs-rest format.

Sources: [cleanlab/multilabel_classification/filter.py]().

### Token Classification

For token classification (like named entity recognition), cleanlab computes quality scores for individual tokens and sentences, helping identify specific mislabeled tokens in text.

Sources: [docs/source/tutorials/token_classification.ipynb:476-490]().

## Conclusion

Label quality scoring provides a quantitative way to assess the quality of labels in datasets. This enables:
- Identifying potential label errors
- Understanding which examples might need review
- Training more robust models
- Gauging overall dataset health

By using these scores, practitioners can focus their data cleaning efforts on the most problematic examples and improve their datasets efficiently.

---

# Page: Outlier Detection

# Outlier Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/internal/outlier.py](cleanlab/internal/outlier.py)
- [cleanlab/outlier.py](cleanlab/outlier.py)
- [cleanlab/regression/learn.py](cleanlab/regression/learn.py)
- [docs/source/tutorials/multiannotator.ipynb](docs/source/tutorials/multiannotator.ipynb)
- [docs/source/tutorials/outliers.ipynb](docs/source/tutorials/outliers.ipynb)
- [tests/test_outlier.py](tests/test_outlier.py)
- [tests/test_rank.py](tests/test_rank.py)

</details>



This page documents Cleanlab's system for detecting outliers (also known as out-of-distribution examples) in datasets. Outlier detection identifies examples that appear statistically anomalous compared to the majority of data, which can be used for data quality assessment, robust model training, and anomaly detection.

Cleanlab provides two primary approaches for detecting outliers:
1. **Feature-based detection**: Uses feature embeddings to identify examples with unusual characteristics 
2. **Prediction-based detection**: Uses a classifier's prediction probabilities to identify examples for which the model is uncertain

For more comprehensive data issue detection (including outliers along with other issues), see [Datalab](#2.1).

## Overview

The outlier detection system in Cleanlab is centered around the `OutOfDistribution` class, which provides methods to score examples on how likely they are to be outliers. The class provides a consistent interface for both feature-based and prediction-based approaches.

```mermaid
flowchart TD
    subgraph "Outlier Detection Approaches"
        Inputs["User Data"]
        FeaturesApproach["Feature-based Detection"]
        PredictionsApproach["Prediction-based Detection"]
        Outputs["Outlier Scores"]
        
        Inputs -->|"Features"| FeaturesApproach
        Inputs -->|"Predicted Probabilities"| PredictionsApproach
        
        FeaturesApproach -->|"Calculates Scores"| Outputs
        PredictionsApproach -->|"Calculates Scores"| Outputs
    end
    
    subgraph "Core Implementation"
        OOD["OutOfDistribution Class"]
        KNN["K-Nearest Neighbors"]
        Distance["Distance Computation"]
        Entropy["Entropy Calculation"]
        Confidence["Confidence Thresholds"]
        
        OOD --> FeaturesApproach
        OOD --> PredictionsApproach
        
        FeaturesApproach --> KNN
        KNN --> Distance
        
        PredictionsApproach --> Entropy
        PredictionsApproach --> Confidence
    end
    
    Outputs -->|"Lower scores = more likely outliers"| Applications
    
    subgraph "Applications"
        Find["Find Top Issues"]
        Subset["Clean Dataset Creation"]
        Analysis["Dataset Analysis"]
    end
```

Sources: [cleanlab/outlier.py:41-884](), [cleanlab/internal/outlier.py:20-128]()

## Feature-based Outlier Detection

Feature-based outlier detection works by analyzing the distribution of examples in feature space. It identifies examples that are distant from their nearest neighbors as potential outliers.

### How It Works

1. For each example, calculate the average distance to its K nearest neighbors in the feature space
2. Transform these distances into similarity scores in the range [0, 1]
3. Examples with lower scores (farther from neighbors) are more likely to be outliers

```mermaid
flowchart LR
    subgraph "Feature-based Outlier Detection Workflow"
        Features["Feature\nEmbeddings"]
        KNN["Nearest Neighbors\nComputation"]
        AvgDist["Average Distances\nto K-Nearest Neighbors"]
        Transform["Distance to Score\nTransformation"]
        Scores["Outlier Scores\n(0-1 range)"]
        
        Features --> KNN
        KNN --> AvgDist
        AvgDist --> Transform
        Transform --> Scores
    end
    
    subgraph "Implementation Details"
        SKLearnKNN["sklearn.neighbors.NearestNeighbors"]
        MetricSelect["Distance Metric Selection\n(cosine for high-dim\neuclidean for low-dim)"]
        ScalingFactor["Scaling Factor Computation\nbased on distribution"]
        Correction["Precision Error\nCorrection"]
        
        KNN --> SKLearnKNN
        SKLearnKNN --> MetricSelect
        Transform --> ScalingFactor
        Scores --> Correction
    end
```

Sources: [cleanlab/outlier.py:387-495](), [cleanlab/internal/outlier.py:27-74]()

### Distance Metrics

The system automatically selects the appropriate distance metric based on the dimensionality of the feature space:
- For features with dimension > 3: Uses **cosine** distance
- For features with dimension ≤ 3: Uses **euclidean** distance

Choosing the right distance metric is important for properly identifying outliers in different types of feature spaces.

Sources: [cleanlab/outlier.py:425-434]()

### Implementation Details

The feature-based outlier detection is implemented through the `_get_ood_features_scores` method, which:

1. Calculates distances between examples using a K-nearest neighbors algorithm
2. Computes the average distance to the K nearest neighbors for each example
3. Transforms these distances to scores in the range [0, 1] using an exponential transformation
4. Applies precision error correction to handle numerical stability issues

The transformation from distances to scores uses the formula:
```
score = exp(-t * distance / scaling_factor)
```
where:
- `t` is a sensitivity parameter (default: 1)
- `scaling_factor` is based on the median distance between examples

Sources: [cleanlab/outlier.py:387-495](), [cleanlab/internal/outlier.py:27-74]()

## Prediction-based Outlier Detection

Prediction-based outlier detection uses a classifier's predicted probabilities to identify examples for which the model is uncertain. This approach is particularly useful for labeled classification datasets.

### How It Works

1. Train a classifier on your dataset
2. Get predicted probabilities for each example
3. Calculate uncertainty metrics based on these probabilities
4. Examples with higher uncertainty are more likely to be outliers

```mermaid
flowchart LR
    subgraph "Prediction-based Outlier Detection Workflow"
        PredProbs["Predicted\nProbabilities"]
        Adjustment["Optional: Confident\nThreshold Adjustment"]
        Methods["Uncertainty Calculation\nMethods"]
        Scores["Outlier Scores\n(0-1 range)"]
        
        PredProbs --> Adjustment
        Adjustment --> Methods
        Methods --> Scores
    end
    
    subgraph "Available Methods"
        Entropy["Entropy Method:\n1 - normalized entropy"]
        LeastConf["Least Confidence:\nmax probability"]
        GEN["GEN Method:\nGeneralized ENtropy"]
        
        Methods --> Entropy
        Methods --> LeastConf
        Methods --> GEN
    end
    
    subgraph "Class Imbalance Handling"
        ConfThresh["Confident Thresholds\nComputation"]
        Subtraction["Threshold Subtraction\nand Normalization"]
        
        Adjustment --> ConfThresh
        ConfThresh --> Subtraction
    end
```

Sources: [cleanlab/outlier.py:498-598]()

### Available Methods

Cleanlab offers three methods for computing uncertainty from predicted probabilities:

1. **Entropy** (default): `1 - sum_{j} P[j] * log(P[j]) / log(K)`
   - Higher entropy indicates higher uncertainty

2. **Least Confidence**: `max(P)`
   - Lower maximum probability indicates higher uncertainty
   
3. **GEN** (Generalized ENtropy): Specialized method for out-of-distribution detection
   - Based on the weighted sum of top class probabilities

Sources: [cleanlab/outlier.py:98-104](), [cleanlab/outlier.py:526-536](), [cleanlab/outlier.py:572-586]()

### Class Imbalance Handling

To account for class imbalance, Cleanlab can adjust the predicted probabilities using confident thresholds:

1. Compute confident thresholds for each class (the expected "self-confidence" of examples in that class)
2. Subtract these thresholds from the predicted probabilities
3. Renormalize the probabilities

This adjustment helps ensure that outlier detection is not biased toward minority classes.

Sources: [cleanlab/outlier.py:88-97](), [cleanlab/outlier.py:549-569]()

## Using the OutOfDistribution Class

The `OutOfDistribution` class provides a simple interface for detecting outliers:

```mermaid
flowchart TD
    subgraph "OutOfDistribution Class API"
        Creation["Create Instance\nood = OutOfDistribution(params)"]
        FitScore["Fit and Score\nood.fit_score(features=X)"]
        Fit["Fit\nood.fit(features=X)"]
        Score["Score\nood.score(features=X)"]
        
        Creation --> FitScore
        Creation --> Fit
        Fit --> Score
    end
    
    subgraph "Workflow Options"
        FeaturesBased["Feature-based\nWorkflow"]
        PredProbsBased["Prediction-based\nWorkflow"]
        
        FitScore --> FeaturesBased
        FitScore --> PredProbsBased
        
        FeaturesBased -->|"ood.fit_score(features=X)"| FeaturesScores["Feature-based\nOutlier Scores"]
        PredProbsBased -->|"ood.fit_score(pred_probs=P, labels=y)"| PredProbsScores["Prediction-based\nOutlier Scores"]
    end
    
    subgraph "Finding Top Issues"
        TopIssues["find_top_issues(scores, top=k)"]
        
        FeaturesScores --> TopIssues
        PredProbsScores --> TopIssues
        
        TopIssues --> Indices["Indices of Top k\nOutliers"]
    end
```

Sources: [cleanlab/outlier.py:42-168](), [cleanlab/outlier.py:135-188]()

### Class Initialization

```python
ood = OutOfDistribution(params={})
```

Parameters that can be passed in the `params` dictionary include:

**For feature-based detection:**
- `k`: Number of neighbors to use (default: 10)
- `t`: Controls transformation of distances to scores (default: 1)
- `knn`: Pre-fitted `NearestNeighbors` object (optional)

**For prediction-based detection:**
- `method`: Scoring method to use (`"entropy"`, `"least_confidence"`, or `"gen"`)
- `adjust_pred_probs`: Whether to adjust for class imbalance (default: True)
- `confident_thresholds`: Pre-computed thresholds (optional)

Sources: [cleanlab/outlier.py:53-119]()

### Main Methods

The class provides three main methods:

1. **`fit_score()`**: Fits the estimator to a dataset and returns outlier scores
   ```python
   # Feature-based
   scores = ood.fit_score(features=feature_embeddings)
   
   # Prediction-based
   scores = ood.fit_score(pred_probs=pred_probs, labels=labels)
   ```

2. **`fit()`**: Fits the estimator to a dataset without returning scores
   ```python
   # Feature-based
   ood.fit(features=feature_embeddings)
   
   # Prediction-based
   ood.fit(pred_probs=pred_probs, labels=labels)
   ```

3. **`score()`**: Returns outlier scores for a dataset using a previously fitted estimator
   ```python
   # Feature-based
   scores = ood.score(features=new_feature_embeddings)
   
   # Prediction-based
   scores = ood.score(pred_probs=new_pred_probs)
   ```

Sources: [cleanlab/outlier.py:135-188](), [cleanlab/outlier.py:190-239](), [cleanlab/outlier.py:240-293]()

### Interpretation of Scores

Outlier scores range from 0 to 1:
- Scores close to 0 indicate likely outliers
- Scores close to 1 indicate examples that are typical of the dataset distribution

To find the top outliers in a dataset, you can use the `find_top_issues` function:

```python
from cleanlab.rank import find_top_issues

# Get indices of top k outliers
outlier_indices = find_top_issues(scores, top=k)
```

Sources: [cleanlab/outlier.py:46-47](), [cleanlab/outlier.py:265-266]()

## Example Workflows

Here are two common workflows for outlier detection using Cleanlab:

### Feature-based Workflow

```
1. Generate feature embeddings for your data
   - For images: Use a pre-trained neural network
   - For text: Use embeddings from a language model
   - For tabular data: Use the raw features or dimensionality-reduced features

2. Create an OutOfDistribution instance and get outlier scores
   ood = OutOfDistribution()
   outlier_scores = ood.fit_score(features=feature_embeddings)

3. Find and analyze the top outliers
   outlier_indices = find_top_issues(outlier_scores, top=10)
```

### Prediction-based Workflow

```
1. Train a classifier on your dataset and get predicted probabilities
   model = Classifier()
   pred_probs = model.predict_proba(X)

2. Create an OutOfDistribution instance and get outlier scores
   ood = OutOfDistribution()
   outlier_scores = ood.fit_score(pred_probs=pred_probs, labels=y)

3. Find and analyze the top outliers
   outlier_indices = find_top_issues(outlier_scores, top=10)
```

Sources: [docs/source/tutorials/outliers.ipynb:56-598]()

## Integration with Datalab

Outlier detection in Cleanlab is integrated with the Datalab system, which provides a comprehensive framework for detecting various types of data issues.

```mermaid
flowchart TD
    subgraph "Datalab Integration"
        Datalab["Datalab"]
        IssueManager["Issue Manager Factory"]
        OutlierManager["Outlier Issue Manager"]
        
        Datalab -->|"find_issues()"| IssueManager
        IssueManager -->|"Creates"| OutlierManager
        
        OutlierManager -->|"Uses"| OOD["OutOfDistribution"]
        OOD -->|"Returns"| Scores["Outlier Scores"]
        
        Scores --> Report["Issue Report"]
        Report --> Summary["Issue Summary"]
    end
    
    subgraph "Requirements"
        OOD -->|"Requires either"| Features["Feature Embeddings"]
        OOD -->|"OR"| PredProbs["Prediction Probabilities"]
    end
```

Sources: [cleanlab/outlier.py:41-884]()

When using Datalab, outlier detection is automatically included as part of the comprehensive data issue detection process. Datalab uses the `OutOfDistribution` class internally and presents the outlier detection results alongside other types of data issues.

## Summary

Cleanlab's outlier detection system provides flexible and effective tools for identifying anomalous examples in your datasets. By leveraging either feature embeddings or prediction probabilities, you can detect outliers across a wide range of data modalities and use cases.

Key takeaways:

1. Use feature-based detection when you have meaningful numeric feature representations
2. Use prediction-based detection when you have a trained classifier with predicted probabilities
3. Outlier scores range from 0 to 1, with lower scores indicating more likely outliers
4. The system is integrated with Datalab for comprehensive data issue detection

For practical examples of outlier detection, refer to the tutorials included with Cleanlab, particularly for image and tabular data analysis.

Sources: [cleanlab/outlier.py:41-884](), [docs/source/tutorials/outliers.ipynb:8-31]()

---

# Page: Task-Specific Modules

# Task-Specific Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cleanlab/experimental/label_issues_batched.py](cleanlab/experimental/label_issues_batched.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/faq.ipynb](docs/source/tutorials/faq.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)

</details>



This page describes cleanlab's specialized modules designed for specific machine learning tasks. While cleanlab's core functionality (in `count`, `filter`, and `rank` modules) provides the fundamental algorithms for detecting issues in datasets, task-specific modules extend these capabilities to handle particular data structures and ML tasks.

For general-purpose data quality assessment across multiple issue types, see [Datalab](#2.1).
For standard multi-class and binary classification, see [CleanLearning](#2.2).

## Architecture Overview

Task-specific modules build upon cleanlab's core components, adapting the fundamental algorithms to handle specialized data structures, loss functions, and evaluation metrics specific to different machine learning tasks.

```mermaid
graph TD
    subgraph "Core Components"
        Count["count\nConfident Joint Estimation"]
        Filter["filter\nIdentify Data Issues"]
        Rank["rank\nQuality Scoring"]
    end

    subgraph "Task-Specific Modules"
        Classification["classification\nStandard Classification"]
        MultiLabel["multilabel_classification\nMulti-label Tasks"]
        Regression["regression\nNumerical Prediction"]
        Token["token_classification\nNLP Sequence Labeling"]
        Object["object_detection\nBounding Box Detection"]
        Segment["segmentation\nPixel-level Labeling"]
        MultiAnnotator["multiannotator\nMultiple Annotators"]
    end

    Count --> Classification
    Filter --> Classification
    Rank --> Classification
    
    Count --> MultiLabel
    Filter --> MultiLabel
    Rank --> MultiLabel
    
    Count --> Token
    Filter --> Token
    Rank --> Token
    
    Count --> Regression
    Filter --> Regression
    Rank --> Regression
    
    Count --> Object
    Filter --> Object
    Rank --> Object
    
    Count --> Segment
    Filter --> Segment
    Rank --> Segment
    
    Count --> MultiAnnotator
    Filter --> MultiAnnotator
    Rank --> MultiAnnotator
```

Sources: [README.md:72-82](), [docs/source/index.rst:178-196]()

## Supported Tasks and Modules

The following table outlines the task-specific modules and their primary use cases:

| Module | Primary Use Case | Data Structure | Example Application |
|--------|------------------|----------------|---------------------|
| `classification` | Standard multi-class or binary classification | Examples with single label | Image classification |
| `multilabel_classification` | Multi-label classification | Examples with multiple labels | Document tagging |
| `token_classification` | Token-level sequence classification | Sequences of tokens with labels | Named entity recognition |
| `regression` | Numerical prediction | Examples with numerical labels | Price prediction |
| `object_detection` | Object detection in images | Images with bounding boxes | Identifying objects in photos |
| `segmentation` | Pixel-level classification | Images with pixel-level annotations | Medical image analysis |
| `multiannotator` | Multiple annotators per example | Examples with multiple labels from different sources | Crowdsourced data |

Sources: [README.md:72-82](), [docs/source/index.rst:178-196]()

## Module Integration

Each task-specific module provides specialized versions of key cleanlab functions adapted to the particular data structures and learning objectives of that task:

```mermaid
graph TD
    subgraph "Core Functionality"
        FindIssues["find_label_issues()"]
        GetScores["get_label_quality_scores()"]
        CleanLearn["CleanLearning"]
    end
    
    subgraph "Task-Specific Implementations"
        ClassFind["classification.filter.find_label_issues()"]
        MultiFind["multilabel_classification.filter.find_label_issues()"]
        TokenFind["token_classification.filter.find_label_issues()"]
        RegFind["regression.filter.find_label_issues()"]
        ObjFind["object_detection.filter.find_label_issues()"]
        SegFind["segmentation.filter.find_label_issues()"]
        
        ClassLearn["classification.CleanLearning"]
        RegLearn["regression.learn.CleanLearning"]
    end
    
    FindIssues --> ClassFind
    FindIssues --> MultiFind
    FindIssues --> TokenFind
    FindIssues --> RegFind
    FindIssues --> ObjFind
    FindIssues --> SegFind
    
    CleanLearn --> ClassLearn
    CleanLearn --> RegLearn
```

Sources: [docs/source/tutorials/indepth_overview.ipynb:432-460](), [docs/source/tutorials/faq.ipynb:348-352]()

## Classification Module

The `classification` module provides tools for finding and correcting label issues in standard multi-class and binary classification tasks. It contains the `CleanLearning` class which wraps any scikit-learn compatible classifier to train on cleaned data.

### Key Components:

- `CleanLearning`: Main class for robustly training models on noisy data
- `find_label_issues()`: Identifies examples with potential label errors

### Example Usage:

```python
from cleanlab.classification import CleanLearning
from sklearn.linear_model import LogisticRegression

# Create a CleanLearning instance with your classifier
cl = CleanLearning(clf=LogisticRegression())

# Option 1: Find label issues and train in one step
cl.fit(train_data, labels)

# Option 2: Find label issues first
issues = cl.find_label_issues(data, labels)

# Then train using identified issues
cl.fit(data, labels, label_issues=issues)
```

Sources: [docs/source/tutorials/indepth_overview.ipynb:417-444](), [docs/source/index.rst:86-99]()

## Regression Module

The `regression` module adapts cleanlab's algorithms to numerical prediction tasks where the labels are continuous values rather than discrete classes.

### Key Components:

- `regression.learn.CleanLearning`: Wrapper for training regression models on cleaned data
- `regression.filter.find_label_issues()`: Identifies examples with potential numerical label errors

### Implementation Note:

The regression module estimates both aleatoric uncertainty (by modeling residual magnitudes) and epistemic uncertainty (using bootstrap resampling) to provide robust quality scores.

Sources: [docs/source/tutorials/faq.ipynb:635-676](), [README.md:76]()

## Token Classification Module

The `token_classification` module supports sequence labeling tasks in NLP, where each token (word) in a sequence is assigned a label. Common applications include named entity recognition and part-of-speech tagging.

### Key Components:

- `token_classification.filter.find_label_issues()`: Identifies potentially mislabeled tokens
- `token_classification.rank.get_label_quality_scores()`: Computes quality scores for each token and sentence
- `token_classification.summary.display_issues()`: Visualizes identified issues in context

### Example Usage:

```python
from cleanlab.token_classification.filter import find_label_issues
from cleanlab.token_classification.summary import display_issues

# Find token-level label issues
issues = find_label_issues(labels, pred_probs)

# Display issues in context
display_issues(issues, tokens, pred_probs=pred_probs, labels=labels, 
               class_names=class_names)
```

Sources: [docs/source/tutorials/token_classification.ipynb:42-57](), [docs/source/tutorials/token_classification.ipynb:350-390]()

## Multi-Label Classification Module

The `multilabel_classification` module extends cleanlab to scenarios where each example can have multiple labels. This is in contrast to standard multi-class classification where an example belongs to exactly one class.

### Key Components:

- `multilabel_classification.filter.find_label_issues()`: Identifies potentially incorrect label assignments

Sources: [README.md:74](), [docs/source/index.rst:185]()

## Object Detection Module

The `object_detection` module supports finding label issues in object detection datasets, where images contain multiple objects identified by bounding boxes.

### Key Components:

- `object_detection.filter.find_label_issues()`: Identifies potentially incorrect bounding box labels
- Visualization tools for showing detected issues

Sources: [README.md:78](), [docs/source/index.rst:192]()

## Image Segmentation Module

The `segmentation` module handles pixel-level classification tasks, where each pixel in an image is assigned a class label.

### Key Components:

- `segmentation.filter.find_label_issues()`: Identifies potentially incorrect pixel labels
- Visualization tools for showing detected issues

Sources: [README.md:77](), [docs/source/index.rst:191]()

## Multi-Annotator Module

The `multiannotator` module handles datasets where each example has been labeled by multiple annotators, providing tools to estimate consensus labels and evaluate annotator quality.

### Key Components:

- `multiannotator.get_label_quality_scores()`: Evaluates the quality of each annotator's labels
- `multiannotator.get_consensus_label()`: Estimates the true label based on multiple annotations

Sources: [README.md:79](), [docs/source/index.rst:186]()

## Low-Memory Operations

Most task-specific modules provide options for processing large datasets with limited memory by operating in mini-batches:

```python
# Example with low_memory option
issues = find_label_issues(labels, pred_probs, low_memory=True)
```

Alternatively, for very large datasets, you can use the experimental batched label issues finder:

```python
from cleanlab.experimental.label_issues_batched import find_label_issues_batched

issues = find_label_issues_batched(
    labels_file="LABELS.npy", 
    pred_probs_file="PREDPROBS.npy", 
    batch_size=10000
)
```

Sources: [docs/source/tutorials/faq.ipynb:301-337](), [cleanlab/experimental/label_issues_batched.py:59-187]()

## Workflow Integration

Each task-specific module is designed to integrate with typical ML workflows for the corresponding task:

```mermaid
flowchart TD
    subgraph "General Workflow"
        Data["Raw Dataset"]
        Train["Train Initial Model"]
        PredProbs["Generate Out-of-Sample\nPredicted Probabilities"]
        FindIssues["Find Label Issues"]
        CleanData["Clean Dataset"]
        TrainClean["Train Robust Model"]
        Evaluate["Evaluate Model"]
    end
    
    subgraph "Task-Specific Components" 
        TokenModule["token_classification.filter"]
        RegModule["regression.filter"]
        MultiModule["multilabel_classification.filter"]
        ObjModule["object_detection.filter"]
        SegModule["segmentation.filter"]
        ClassModule["classification (CleanLearning)"]
    end
    
    Data --> Train
    Train --> PredProbs
    PredProbs --> FindIssues
    FindIssues --> CleanData
    CleanData --> TrainClean
    TrainClean --> Evaluate
    
    FindIssues --- TokenModule
    FindIssues --- RegModule
    FindIssues --- MultiModule
    FindIssues --- ObjModule
    FindIssues --- SegModule
    
    TrainClean --- ClassModule
```

Sources: [docs/source/tutorials/indepth_overview.ipynb:25-44](), [README.md:65-68]()

---

# Page: Classification

# Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/classification.py](cleanlab/classification.py)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)
- [tests/test_classification.py](tests/test_classification.py)

</details>



The Classification module of cleanlab provides utilities for learning with noisy labels in standard multi-class classification tasks. Its primary component is the `CleanLearning` class, which wraps any sklearn-compatible classifier to train models that are robust to label errors. This module enables you to find potentially mislabeled examples in your dataset, compute quality scores for labels, and automatically train models on a cleaned version of your data.

For token classification (such as named entity recognition), see the [Token Classification](#4.3) page. For multi-label classification, consult the documentation for the cleanlab filter module.

## Contents

1. [CleanLearning Class Overview](#cleanlearning-class-overview)
2. [How CleanLearning Works](#how-cleanlearning-works)
3. [Key Methods](#key-methods)
4. [Using CleanLearning in Workflows](#using-cleanlearning-in-workflows)
5. [Common Parameters and Options](#common-parameters-and-options)

## CleanLearning Class Overview

The `CleanLearning` class is designed to provide machine learning with cleaned data, even when the input data contains label errors. It wraps a classifier that follows the sklearn API and enhances it with data cleaning capabilities.

```mermaid
classDiagram
    class BaseEstimator {
        +fit(X, y)
        +predict(X)
        +predict_proba(X)
        +score(X, y)
    }
    
    class CleanLearning {
        -clf
        -label_issues_df
        -confident_joint
        -noise_matrix
        -inverse_noise_matrix
        +find_label_issues(X, labels, pred_probs)
        +fit(X, labels, pred_probs)
        +predict(X)
        +predict_proba(X)
        +score(X, y)
        +get_label_issues()
        +save_space()
    }
    
    BaseEstimator <|-- CleanLearning : inherits
```

Sources: [cleanlab/classification.py:155-280](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

### Key Properties

- **Versatility**: Works with any classifier that implements the sklearn estimator API
- **Robustness**: Trains models as if they had been trained on data without label errors
- **Transparency**: Provides detailed information about detected label issues
- **Compatibility**: Preserves the sklearn API, making it a drop-in replacement

### Requirements for the Base Classifier

For a classifier to work with `CleanLearning`, it must implement:
- `clf.fit(X, y, sample_weight=None)`
- `clf.predict_proba(X)`
- `clf.predict(X)`
- `clf.score(X, y, sample_weight=None)`

If no classifier is provided, `LogisticRegression` is used by default.

Sources: [cleanlab/classification.py:166-188](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

## How CleanLearning Works

The `CleanLearning` class implements robust learning with noisy labels through a two-phase process:

```mermaid
flowchart TD
    subgraph "Phase 1: Cross-Validation"
        A["Input: X, noisy_labels"] --> B["Cross-validation to get out-of-sample pred_probs"]
        B --> C["Find label issues using pred_probs"]
        C --> D["Generate label_issues_mask"]
    end
    
    subgraph "Phase 2: Training on Clean Data"
        D --> E["Filter out examples with label issues"]
        E --> F["Train final model on clean data"]
        F --> G["Output: Robust model trained as if on clean data"]
    end
    
    subgraph "Internal Components Used"
        H["cleanlab.count: Estimate noise matrices and confident joint"]
        I["cleanlab.filter: Identify label issues"]
        J["cleanlab.rank: Compute label quality scores"]
    end
    
    C --> H
    C --> I
    C --> J
```

Sources: [cleanlab/classification.py:281-603](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

### The Cleaning Process

1. **Cross-Validation**: First, `CleanLearning` uses cross-validation to obtain out-of-sample predicted probabilities for each example in the dataset.

2. **Label Issue Detection**: Using these probabilities and the given labels, it identifies potential label issues using algorithms from the `filter` module.

3. **Noise Matrix Estimation**: It estimates a noise matrix that characterizes the pattern of label errors in the dataset.

4. **Cleaning**: Examples identified as having label issues are filtered out.

5. **Final Training**: The wrapped classifier is trained on the cleaned dataset, optionally with sample weights based on the noise matrix.

This entire process can be invoked with a single call to `fit()`.

Sources: [cleanlab/classification.py:281-603](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

## Key Methods

### fit()

The `fit()` method implements the core learning functionality:

```mermaid
flowchart TD
    A["fit(X, labels, pred_probs=None, ...)"] --> B{"pred_probs provided?"}
    B -->|"Yes"| C["Use provided pred_probs"]
    B -->|"No"| D["Compute pred_probs via cross-validation"]
    C --> E["Find label issues"]
    D --> E
    E --> F["Filter data using label issues mask"]
    F --> G["Train final model on clean data"]
    
    subgraph "Optional steps"
        H["Compute sample weights based on noise matrix"]
        I["Apply custom fitting parameters"]
    end
    
    F --> H -->G
    I --> G
```

Parameters of note include:
- `X`: Features for training
- `labels`: Potentially noisy labels
- `pred_probs`: Optional pre-computed out-of-sample predicted probabilities
- `noise_matrix`: Optional pre-computed noise matrix
- `inverse_noise_matrix`: Optional pre-computed inverse noise matrix
- `label_issues`: Optional pre-identified label issues

Sources: [cleanlab/classification.py:281-603](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

### find_label_issues()

This method identifies problematic labels in the dataset:

```python
issues = cl.find_label_issues(X, labels)
```

It returns a pandas DataFrame containing:
- `is_label_issue`: Boolean indicating if the example has a label issue
- `label_quality`: Numeric score for the quality of each label
- `given_label`: The original label
- `predicted_label`: The model's predicted label

Sources: [cleanlab/classification.py:696-759](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

### predict() and predict_proba()

These methods pass calls through to the wrapped classifier, maintaining the sklearn API:

```python
predictions = cl.predict(X_test)
probabilities = cl.predict_proba(X_test)
```

Sources: [cleanlab/classification.py:605-659](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

### score()

Evaluates the classifier's performance on a test set:

```python
accuracy = cl.score(X_test, y_test)
```

Sources: [cleanlab/classification.py:661-694](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

## Using CleanLearning in Workflows

The `CleanLearning` class supports several workflows for handling noisy labels:

### Basic Usage: Training with Automatic Cleaning

```mermaid
flowchart LR
    A["Input Dataset (X, noisy_labels)"] --> B["CleanLearning(clf=your_model)"]
    B --> C["cl.fit(X, noisy_labels)"]
    C --> D["cl.predict(X_test)"]
    D --> E["Predictions from model trained on clean data"]
```

Example code:
```python
from cleanlab.classification import CleanLearning
from sklearn.linear_model import LogisticRegression

# Create a CleanLearning instance with your favorite model
cl = CleanLearning(clf=LogisticRegression())

# Fit on data with noisy labels
cl.fit(X_train, noisy_labels)

# Make predictions as if trained on clean data
predictions = cl.predict(X_test)
```

Sources: [docs/source/tutorials/indepth_overview.ipynb:427-466](https://github.com/cleanlab/cleanlab/blob/master/docs/source/tutorials/indepth_overview.ipynb)

### Finding Label Issues without Training

```mermaid
flowchart LR
    A["Input Dataset (X, noisy_labels)"] --> B["CleanLearning(clf=your_model)"]
    B --> C["cl.find_label_issues(X, noisy_labels)"]
    C --> D["DataFrame with label quality information"]
```

Example code:
```python
from cleanlab.classification import CleanLearning
from sklearn.linear_model import LogisticRegression

# Create a CleanLearning instance
cl = CleanLearning(clf=LogisticRegression())

# Find label issues
issues_df = cl.find_label_issues(X, noisy_labels)

# Examine the results
print(issues_df.head())
```

Sources: [docs/source/tutorials/indepth_overview.ipynb:483-498](https://github.com/cleanlab/cleanlab/blob/master/docs/source/tutorials/indepth_overview.ipynb)

### Two-Stage Training with Pre-Identified Issues

```mermaid
flowchart LR
    A["Input Dataset (X, noisy_labels)"] --> B["CleanLearning(clf=your_model)"]
    B --> C["issues = cl.find_label_issues(X, noisy_labels)"]
    C --> D["cl.fit(X, noisy_labels, label_issues=issues)"]
    D --> E["cl.predict(X_test)"]
```

This approach separates finding label issues from training, which can be more efficient when experimenting with different training parameters.

Sources: [docs/source/tutorials/indepth_overview.ipynb:527-542](https://github.com/cleanlab/cleanlab/blob/master/docs/source/tutorials/indepth_overview.ipynb)

### Using Pre-Computed Prediction Probabilities

If you already have out-of-sample prediction probabilities (e.g., from cross-validation):

```mermaid
flowchart LR
    A["Input: X, noisy_labels, pred_probs"] --> B["CleanLearning(clf=your_model)"]
    B --> C["cl.fit(X, noisy_labels, pred_probs=pred_probs)"]
    C --> D["cl.predict(X_test)"]
```

This approach can save computation time by skipping the cross-validation step in `fit()`.

Sources: [docs/source/tutorials/indepth_overview.ipynb:641-659](https://github.com/cleanlab/cleanlab/blob/master/docs/source/tutorials/indepth_overview.ipynb)

## Common Parameters and Options

The `CleanLearning` class offers several options to customize its behavior:

### Initialization Parameters

| Parameter | Description |
|-----------|-------------|
| `clf` | The classifier to wrap. Must implement sklearn's estimator API. |
| `seed` | Random seed for reproducibility. |
| `cv_n_folds` | Number of cross-validation folds for computing out-of-sample probabilities. |
| `find_label_issues_kwargs` | Arguments to pass to the `filter.find_label_issues` function. |
| `verbose` | Whether to print progress information. |
| `low_memory` | Use a memory-efficient version for large datasets. |

### find_label_issues Methods

The `find_label_issues_kwargs` parameter can include a `filter_by` option to specify the algorithm for identifying label issues:

| Method | Description |
|--------|-------------|
| `prune_by_noise_rate` | Remove examples with high likelihood of being mislabeled based on class-conditional noise rates. |
| `prune_by_class` | Remove examples with high likelihood of being mislabeled in each class. |
| `both` | Combine the two approaches above. |
| `confident_learning` | Use the confident learning algorithm based on the confident joint. |
| `predicted_neq_given` | Simple approach flagging examples where predicted label ≠ given label. |

These methods can yield different results based on dataset characteristics, and `both` is generally a good default choice.

Sources: [tests/test_classification.py:967-1002](https://github.com/cleanlab/cleanlab/blob/master/tests/test_classification.py)

### Advanced Usage

The `CleanLearning` class also supports:

- Using a pre-computed noise matrix to model the pattern of label errors
- Using validation data during cross-validation for early stopping
- Sample weighting based on estimated label noise
- Custom keyword arguments for the final training of the classifier

Sources: [cleanlab/classification.py:229-276](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/classification.py)

---

# Page: Regression

# Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/internal/outlier.py](cleanlab/internal/outlier.py)
- [cleanlab/outlier.py](cleanlab/outlier.py)
- [cleanlab/regression/learn.py](cleanlab/regression/learn.py)
- [tests/test_outlier.py](tests/test_outlier.py)

</details>



This document outlines the regression functionality in the cleanlab package, which enables users to identify incorrect target values (label issues) in regression datasets and train more robust regression models. This functionality is primarily implemented in the `cleanlab.regression.learn` module.

For information about classification tasks, see [Classification](#4.1).

## Overview

The regression module in cleanlab provides tools to:

1. Identify potentially erroneous target values in regression datasets
2. Train regression models that are robust to noisy data by excluding problematic examples
3. Estimate uncertainty in regression predictions

The core functionality is implemented through the `CleanLearning` class, which wraps any sklearn-compatible regression model.

```mermaid
flowchart TD
    subgraph "Regression Workflow"
        NoisyData["Noisy Regression Data"] --> CL["CleanLearning"]
        Model["Regression Model"] --> CL
        CL --> FindIssues["find_label_issues()"]
        FindIssues --> LabelQuality["Label Quality Scores"]
        LabelQuality --> Filter["Filter Problematic Examples"]
        Filter --> TrainClean["Train on Clean Data"]
        TrainClean --> RobustModel["Robust Regression Model"]
    end
```

Sources: [cleanlab/regression/learn.py:17-73]()

## CleanLearning Class Architecture

The `CleanLearning` class wraps sklearn-compatible regression models and provides methods for identifying label issues and training robust models.

```mermaid
classDiagram
    class CleanLearning {
        +model: BaseEstimator
        +cv_n_folds: int
        +n_boot: int
        +include_aleatoric_uncertainty: bool
        +verbose: bool
        +label_issues_df: DataFrame
        +label_issues_mask: ndarray
        +k: float
        +fit(X, y, label_issues, sample_weight, ...)
        +predict(X)
        +score(X, y, sample_weight)
        +find_label_issues(X, y, uncertainty, ...)
        +get_label_issues()
        +get_epistemic_uncertainty(X, y, predictions)
        +get_aleatoric_uncertainty(X, residual)
        +save_space()
    }
```

Sources: [cleanlab/regression/learn.py:97-140]()

### Key Parameters

The `CleanLearning` constructor accepts several parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `BaseEstimator` | `LinearRegression()` | The regression model to use |
| `cv_n_folds` | `int` | 5 | Number of cross-validation folds |
| `n_boot` | `int` | 5 | Number of bootstrap rounds for uncertainty estimation |
| `include_aleatoric_uncertainty` | `bool` | `True` | Whether to include data uncertainty |
| `verbose` | `bool` | `False` | Whether to print status messages |
| `seed` | `int` | `None` | Random seed for reproducibility |

Sources: [cleanlab/regression/learn.py:144-166]()

## Label Issue Detection

The core of cleanlab's regression functionality is the ability to identify potentially incorrect target values. This process is handled by the `find_label_issues()` method.

```mermaid
flowchart TD
    subgraph "find_label_issues()"
        X["Input Features X"] --> CV["Cross-Validation"]
        y["Target Values y"] --> CV
        CV --> Predictions["Out-of-Fold Predictions"]
        Predictions --> Residual["Calculate Residuals"]
        y --> Residual
        
        Residual --> BestK["Find Best k Parameter"]
        BestK --> Uncertainty["Estimate Uncertainty"]
        
        Uncertainty --> EpistemicUncert["get_epistemic_uncertainty()"]
        Uncertainty --> AleatoricUncert["get_aleatoric_uncertainty()"]
        
        EpistemicUncert --> TotalUncert["Total Uncertainty"]
        AleatoricUncert --> TotalUncert
        
        Residual --> AdjustedResidual["Adjusted Residual = |Residual| / Uncertainty"]
        TotalUncert --> AdjustedResidual
        
        AdjustedResidual --> LabelQuality["Label Quality = exp(-AdjustedResidual/median)"]
        LabelQuality --> Threshold["Apply k Threshold"]
        Threshold --> IssuesMask["Label Issues Mask"]
        
        IssuesMask --> Result["label_issues_df DataFrame"]
        LabelQuality --> Result
        y --> Result["Is Label Issue, Label Quality, Given Label, Predicted Label"]
        Predictions --> Result
    end
```

Sources: [cleanlab/regression/learn.py:378-533]()

### Finding Optimal Threshold

A crucial part of label issue detection is determining the optimal fraction `k` of examples to treat as having label issues. The `_find_best_k()` method performs a two-stage grid search:

1. **Coarse Search**: Tests a predefined range of k values (default: [0.01, 0.05, 0.1, 0.15, 0.2])
2. **Fine Search**: Tests additional k values around the best value from the coarse search

For each k value, the method:
1. Excludes the k% of examples with the largest residuals
2. Performs cross-validation on the remaining data
3. Selects the k that maximizes the R² score

Sources: [cleanlab/regression/learn.py:744-851]()

## Uncertainty Estimation

Cleanlab estimates two types of uncertainty for regression:

1. **Epistemic Uncertainty**: Model uncertainty, estimated through bootstrap sampling
2. **Aleatoric Uncertainty**: Data uncertainty, estimated from residual variance

```mermaid
flowchart LR
    subgraph "get_epistemic_uncertainty()"
        direction TB
        X1["X"] --> Bootstrap["Bootstrap Models"]
        y1["y"] --> Bootstrap
        Bootstrap --> MultiplePreds["Multiple Predictions"]
        MultiplePreds --> Variance["Variance of Predictions"]
        Variance --> EpistemicUncertainty["√Variance"]
    end
    
    subgraph "get_aleatoric_uncertainty()"
        direction TB
        X2["X"] --> ResModel["Model Trained on Residuals"]
        Residuals["residual"] --> ResModel
        ResModel --> ResidualPreds["Predicted Residuals"]
        ResidualPreds --> AleatUncert["√Variance of Residuals"]
    end
```

Sources: [cleanlab/regression/learn.py:553-622]()

## Cross-Validation for Out-of-Fold Predictions

The `_get_cv_predictions()` method obtains unbiased predictions through cross-validation:

```mermaid
flowchart TD
    subgraph "_get_cv_predictions()"
        X["X"] --> SplitData["Split Data into Folds"]
        y["y"] --> SplitData
        k["k parameter"] --> ExcludeData["Exclude k% Examples with Largest Residuals"]
        sorted_index["sorted_index"] --> ExcludeData
        
        SplitData --> Folds["CV Folds"]
        
        subgraph "For Each Fold"
            Folds --> Train["Training Data"]
            Folds --> Holdout["Holdout Data"]
            Train --> TrainModel["Train Model Copy"]
            TrainModel --> PredictHoldout["Predict on Holdout"]
            Holdout --> PredictHoldout
        end
        
        ExcludeData --> Excluded["Excluded Examples"]
        TrainModel --> PredictExcluded["Predict on Excluded"]
        Excluded --> PredictExcluded
        
        PredictHoldout --> AllPredictions["All Predictions"]
        PredictExcluded --> AllPredictions
    end
```

Sources: [cleanlab/regression/learn.py:641-742]()

## Using CleanLearning

### Model Requirements

The `CleanLearning` class works with any sklearn-compatible regression model. The model must implement:

- `fit(X, y, sample_weight=None)`
- `predict(X)`
- `score(X, y, sample_weight=None)` (optional, falls back to R² score)

### Supported Model Types

| Model Type | Examples | Compatibility |
|------------|----------|---------------|
| Linear Models | `LinearRegression`, `Ridge`, `Lasso` | Native support |
| Tree-based Models | `DecisionTreeRegressor`, `RandomForestRegressor` | Native support |
| Neural Networks | `MLPRegressor` | Native support |
| PyTorch Models | Custom PyTorch model | Requires `skorch` wrapper |
| TensorFlow/Keras | Custom Keras model | Requires `SciKeras` wrapper |

Sources: [cleanlab/regression/learn.py:17-73]()

### Basic Usage Example

```python
from cleanlab.regression.learn import CleanLearning
from sklearn.linear_model import LinearRegression

# Create a CleanLearning instance
cl = CleanLearning(model=LinearRegression())

# Find label issues without fitting the final model
label_issues_df = cl.find_label_issues(X, y)

# Fit the model while automatically identifying and removing label issues
cl.fit(X, y)

# Make predictions
predictions = cl.predict(X_test)

# Access information about label issues
label_issues = cl.get_label_issues()
```

Sources: [cleanlab/regression/learn.py:182-322]()

## Integration with cleanlab Ecosystem

The regression functionality integrates with the broader cleanlab ecosystem:

```mermaid
flowchart TD
    subgraph "Clean Learning"
        direction LR
        Classification["Classification CleanLearning"]
        Regression["Regression CleanLearning"]
        MultiLabel["Multi-Label CleanLearning"]
        TokenClass["Token Classification CleanLearning"]
    end
    
    subgraph "Data Issues"
        LabelIssues["Label Issues"]
        Outliers["Outliers"]
        NearDuplicates["Near Duplicates"]
    end
    
    subgraph "Core Algorithms"
        Count["count"]
        Filter["filter"]
        Rank["rank"]
    end
    
    Datalab["Datalab"] --> LabelIssues
    Datalab --> Outliers
    Datalab --> NearDuplicates
    
    Classification --> LabelIssues
    Regression --> LabelIssues
    MultiLabel --> LabelIssues
    TokenClass --> LabelIssues
```

While the regression module doesn't directly use the `OutOfDistribution` class from `cleanlab/outlier.py`, it employs similar principles by identifying examples with large uncertainty-adjusted residuals.

Sources: [cleanlab/regression/learn.py:97-140](), [cleanlab/outlier.py:42-497]()

## Key Methods in Detail

### fit()

The `fit()` method trains a regression model while handling label issues:

1. Identifies label issues (if not already provided)
2. Filters out examples with label issues
3. Trains the model on the remaining clean data

```python
def fit(self, X, y, *, label_issues=None, sample_weight=None, 
        find_label_issues_kwargs=None, model_kwargs=None, 
        model_final_kwargs=None)
```

Sources: [cleanlab/regression/learn.py:182-322]()

### find_label_issues()

The `find_label_issues()` method identifies potentially incorrect target values:

```python
def find_label_issues(self, X, y, *, uncertainty=None, 
                      coarse_search_range=[0.01, 0.05, 0.1, 0.15, 0.2], 
                      fine_search_size=3, save_space=False, 
                      model_kwargs=None)
```

Returns a DataFrame with columns:
- `is_label_issue`: Boolean indicating potential issues
- `label_quality`: Score measuring label reliability
- `given_label`: Original target values
- `predicted_label`: Model predictions

Sources: [cleanlab/regression/learn.py:378-533]()

## Conclusion

Cleanlab's regression functionality provides a robust solution for dealing with noisy regression data by:
1. Automatically identifying potentially incorrect target values
2. Accounting for both model and data uncertainty
3. Training more robust models on cleaner data
4. Supporting any sklearn-compatible regression model

The `CleanLearning` class serves as a drop-in replacement for standard regression models, with the added benefit of handling noisy labels and providing insights into label quality.

Sources: [cleanlab/regression/learn.py:17-73](), [cleanlab/regression/learn.py:97-140]()

---

# Page: Token Classification

# Token Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/internal/token_classification_utils.py](cleanlab/internal/token_classification_utils.py)
- [cleanlab/token_classification/filter.py](cleanlab/token_classification/filter.py)
- [cleanlab/token_classification/rank.py](cleanlab/token_classification/rank.py)
- [cleanlab/token_classification/summary.py](cleanlab/token_classification/summary.py)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)
- [tests/test_token_classification.py](tests/test_token_classification.py)

</details>



Token Classification in cleanlab provides functionality for finding label errors in token classification datasets, such as those used for Named Entity Recognition (NER) or Part-of-Speech (POS) tagging. Unlike standard classification tasks, token classification involves assigning a label to each token (typically a word) within a sequence, making error detection more complex due to the sequential nature of the data.

This module helps you identify tokens that are likely mislabeled, score and rank sentences based on their label quality, and visualize these issues for further analysis.

For standard classification tasks with one label per example, see [Classification](#4.1).

## Data Structure

Token classification requires three main data structures:

1. **tokens**: A nested list where `tokens[i]` contains tokens (words) that make up the i-th sentence
   ```
   [["Hello", "World"], ["I", "love", "Cleanlab"], ["A"]]
   ```

2. **labels**: A nested list where `labels[i]` contains integer labels for each token in the i-th sentence
   ```
   [[0, 0], [1, 1, 1], [2]]
   ```

3. **pred_probs**: A list of numpy arrays where `pred_probs[i]` is a 2D array of shape `(T, K)` containing predicted class probabilities for each token in the i-th sentence (T tokens, K classes)
   ```
   [np.array([[0.9, 0.1, 0]], np.array([[0.1, 0, 0.9], [0.1, 0.8, 0.1]]), np.array([[0.1, 0.1, 0.8]])]
   ```

Sources: [cleanlab/token_classification/filter.py:32-65](). [docs/source/tutorials/token_classification.ipynb:316-343]()

## Architecture

The token classification functionality is organized into three main modules:

```mermaid
graph TD
    subgraph "Token Classification"
        Filter["filter.py: Find Label Issues"]
        Rank["rank.py: Score and Rank Issues"]
        Summary["summary.py: Display and Analyze Issues"]
        Utils["internal/token_classification_utils.py: Helper Functions"]
        
        Filter -->|"uses"| Utils
        Rank -->|"uses"| Utils
        Summary -->|"uses"| Utils
        
        Filter -->|"provides issues to"| Summary
        Rank -->|"provides scores to"| Summary
    end
    
    User["User API"] -->|"find_label_issues()"| Filter
    User -->|"get_label_quality_scores()"| Rank
    User -->|"display_issues()"| Summary
    User -->|"common_label_issues()"| Summary
```

Sources: [cleanlab/token_classification/filter.py](), [cleanlab/token_classification/rank.py](), [cleanlab/token_classification/summary.py](), [cleanlab/internal/token_classification_utils.py]()

## Finding Label Issues

The primary function for identifying token label issues is `find_label_issues()` in the `filter` module:

```mermaid
flowchart TD
    User["User"] -->|"calls"| FindLabelIssues["find_label_issues()"]
    
    subgraph "Input"
        Labels["labels: nested list"]
        PredProbs["pred_probs: list of arrays"]
    end
    
    subgraph "Processing Steps"
        Flatten["1. Flatten nested lists"]
        Apply["2. Apply label issues detection algorithm"]
        Remap["3. Remap to original structure"]
    end
    
    Labels --> FindLabelIssues
    PredProbs --> FindLabelIssues
    
    FindLabelIssues --> Flatten
    Flatten --> Apply
    Apply --> Remap
    
    Remap --> Issues["issues: list of tuples (i,j)"]
    
    Issues --> Display["display_issues()"]
```

This function:
1. Flattens the nested structure of labels and predicted probabilities
2. Applies cleanlab's core algorithm to identify mislabeled tokens
3. Returns a list of tuples `(i, j)` indicating the j-th token in the i-th sentence has a label issue

Example usage:
```python
from cleanlab.token_classification.filter import find_label_issues

issues = find_label_issues(labels, pred_probs)
# Returns: [(1, 0), (2, 3), ...] - indicating potential label issues
```

Sources: [cleanlab/token_classification/filter.py:31-118](), [docs/source/tutorials/token_classification.ipynb:361-364]()

## Scoring and Ranking

The `rank` module provides functionality to score sentences and tokens based on their label quality:

```mermaid
flowchart TD
    subgraph "rank.py"
        GetScores["get_label_quality_scores()"]
        IssuesFromScores["issues_from_scores()"]
        SoftminScore["_softmin_sentence_score()"]
        
        GetScores -->|"calls"| SoftminScore
        GetScores -->|"provides scores to"| IssuesFromScores
    end
    
    Labels["labels"] --> GetScores
    PredProbs["pred_probs"] --> GetScores
    
    GetScores --> SentenceScores["sentence_scores: array"]
    GetScores --> TokenScores["token_scores: list of Series"]
    
    SentenceScores --> IssuesFromScores
    TokenScores --> IssuesFromScores
    
    IssuesFromScores --> Issues["issues: list of tuples (i,j)"]
```

The main functions are:

1. `get_label_quality_scores()`: Returns quality scores for both sentences and individual tokens
   - Lower scores (closer to 0) indicate higher likelihood of label issues
   - Supports different scoring methods: "self_confidence", "normalized_margin", etc.
   - Provides sentence-level aggregation methods: "min", "softmin"

2. `issues_from_scores()`: Converts scores into a list of issues similar to `find_label_issues()`
   - Takes a threshold parameter to determine which scores are low enough to be considered issues

Example usage:
```python
from cleanlab.token_classification.rank import get_label_quality_scores, issues_from_scores

# Get quality scores
sentence_scores, token_scores = get_label_quality_scores(labels, pred_probs)

# Convert scores to issues
issues = issues_from_scores(sentence_scores, token_scores=token_scores, threshold=0.1)
```

Sources: [cleanlab/token_classification/rank.py:31-290](), [docs/source/tutorials/token_classification.ipynb:479-489]()

## Visualization and Analysis

The `summary` module provides tools to visualize and analyze identified issues:

```mermaid
flowchart TD
    Issues["issues: list of tuples (i,j)"] --> Display["display_issues()"]
    Issues --> CommonIssues["common_label_issues()"]
    Issues --> FilterByToken["filter_by_token()"]
    
    Tokens["tokens"] --> Display
    Labels["labels (optional)"] --> Display
    PredProbs["pred_probs (optional)"] --> Display
    ClassNames["class_names (optional)"] --> Display
    
    Tokens --> CommonIssues
    Tokens --> FilterByToken
    
    Display --> VisualOutput["Terminal output with highlighted tokens"]
    CommonIssues --> Dataframe["DataFrame with common issue patterns"]
    FilterByToken --> FilteredIssues["Filtered list of issues"]
```

The key functions are:

1. `display_issues()`: Shows sentences with problematic tokens highlighted
   - Can display given and predicted labels for each issue
   - Supports filtering out specific types of issues
   - Allows limiting the number of issues displayed

2. `common_label_issues()`: Identifies tokens that most commonly have label issues
   - Returns a DataFrame showing common patterns of mislabeling
   - Useful for identifying systematic labeling errors

3. `filter_by_token()`: Returns a subset of issues involving a specific token
   - Helps focus analysis on particular words or patterns

Example usage:
```python
from cleanlab.token_classification.summary import display_issues, common_label_issues, filter_by_token

# Display issues
display_issues(issues, tokens, pred_probs=pred_probs, labels=labels, class_names=entities)

# Find common patterns
info = common_label_issues(issues, tokens, labels=labels, pred_probs=pred_probs, class_names=entities)

# Filter issues by specific token
token_issues = filter_by_token('United', issues, tokens)
```

Sources: [cleanlab/token_classification/summary.py:29-361](), [docs/source/tutorials/token_classification.ipynb:402-467]()

## Internal Utilities

The `token_classification_utils` module provides various helper functions used by the main modules:

```mermaid
flowchart LR
    subgraph "token_classification_utils.py"
        GetSentence["get_sentence()"]
        FilterSentence["filter_sentence()"]
        ProcessToken["process_token()"]
        Mapping["mapping()"]
        MergeProbs["merge_probs()"]
        ColorSentence["color_sentence()"]
    end
    
    GetSentence -->|"Converts tokens to readable text"| SentenceText["Sentence text"]
    FilterSentence -->|"Filters based on condition"| FilteredSentences["Filtered sentences"]
    ProcessToken -->|"Processes special characters"| ProcessedToken["Processed token"]
    Mapping -->|"Maps entity labels"| MappedEntities["Mapped entities"]
    MergeProbs -->|"Merges probability arrays"| MergedProbs["Merged probabilities"]
    ColorSentence -->|"Highlights tokens in text"| ColoredText["Highlighted text"]
```

These utilities handle various text processing tasks:

1. `get_sentence()`: Converts a list of tokens into a readable sentence
2. `filter_sentence()`: Filters sentences based on a specified condition
3. `process_token()`: Processes tokens by handling special characters
4. `mapping()`: Maps between different label schemes (e.g., BIO to IO)
5. `merge_probs()`: Merges predicted probabilities based on a mapping
6. `color_sentence()`: Highlights specified tokens in a sentence for display

Sources: [cleanlab/internal/token_classification_utils.py:34-291]()

## Workflow Example

A typical workflow using token classification involves:

```mermaid
flowchart TD
    Data["Prepare Data:
    - tokens
    - labels
    - pred_probs"] --> FindIssues["Find Label Issues:
    find_label_issues()"]
    
    FindIssues --> Display["Visualize Issues:
    display_issues()"]
    
    Display --> Analyze["Analyze Patterns:
    common_label_issues()"]
    
    Analyze --> Filter["Filter Issues:
    filter_by_token()"]
    
    Filter --> Revise["Revise Labels"]
```

1. **Prepare data** in the required format (tokens, labels, and out-of-sample predicted probabilities)
2. **Find label issues** using `find_label_issues()`
3. **Visualize issues** using `display_issues()` to see problematic tokens in context
4. **Analyze patterns** using `common_label_issues()` to identify systematic errors
5. **Filter issues** using `filter_by_token()` to focus on specific cases
6. **Revise labels** based on the identified issues

Sources: [docs/source/tutorials/token_classification.ipynb:65-139](), [docs/source/tutorials/token_classification.ipynb:478-491]()

## Integration with Cleanlab

Token classification is integrated within cleanlab's task-specific modules:

```mermaid
flowchart TD
    subgraph "Cleanlab Core"
        Count["count.py"]
        Filter["filter.py"]
        Rank["rank.py"]
    end
    
    subgraph "Task-Specific Modules"
        Classification["classification/"]
        Regression["regression/"]
        TokenClass["token_classification/"]
        ObjectDetection["object_detection/"]
    end
    
    TokenClass --> TokenFilter["token_classification/filter.py"]
    TokenClass --> TokenRank["token_classification/rank.py"]
    TokenClass --> TokenSummary["token_classification/summary.py"]
    
    Filter -->|"leveraged by"| TokenFilter
    Rank -->|"leveraged by"| TokenRank
    
    Datalab["Datalab"] -->|"can use"| TokenClass
```

The token classification module leverages cleanlab's core algorithms for finding label issues but adapts them to the unique structure of token classification data where each example (sentence) contains multiple labeled tokens.

Sources: [cleanlab/token_classification/filter.py:27-28](), [cleanlab/token_classification/rank.py:27-28]()

## Applications

Token classification error detection is particularly useful for:

- Named Entity Recognition (NER) datasets
- Part-of-Speech (POS) tagging
- Chunking and shallow parsing
- Sequence labeling tasks

The module is especially valuable for datasets with noisy annotations, which is common in real-world NLP applications where obtaining high-quality labeled data can be challenging.

Sources: [docs/source/tutorials/token_classification.ipynb:8-17](), [docs/source/tutorials/indepth_overview.ipynb:19-20]()

---

# Page: Object Detection

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/internal/constants.py](cleanlab/internal/constants.py)
- [cleanlab/internal/numerics.py](cleanlab/internal/numerics.py)
- [cleanlab/internal/object_detection_utils.py](cleanlab/internal/object_detection_utils.py)
- [cleanlab/object_detection/filter.py](cleanlab/object_detection/filter.py)
- [cleanlab/object_detection/rank.py](cleanlab/object_detection/rank.py)
- [cleanlab/object_detection/summary.py](cleanlab/object_detection/summary.py)
- [docs/source/tutorials/object_detection.ipynb](docs/source/tutorials/object_detection.ipynb)
- [tests/internal/test_numerics.py](tests/internal/test_numerics.py)
- [tests/test_object_detection.py](tests/test_object_detection.py)

</details>



The Object Detection module in cleanlab provides tools to identify, visualize, and analyze label issues in object detection datasets. Unlike classification tasks where each example has a single label, in object detection each image contains multiple objects, each with its own bounding box and class label. This module enables you to find mislabeled images where annotators may have:

- Overlooked objects (missing annotated bounding boxes)
- Chosen incorrect class labels for annotated objects
- Imprecisely drawn bounding boxes with suboptimal locations

For general classification tasks, see [Classification](#4.1).

## Architecture Overview

The Object Detection module integrates with cleanlab's core components while providing specialized functionality for handling bounding box data.

```mermaid
flowchart TD
    User["User Application"] --> |"Use"| OD["Object Detection Module"]
    
    subgraph "Object Detection Module"
        Filter["filter.py
        Find label issues"]
        Rank["rank.py
        Score label quality"]
        Summary["summary.py
        Visualize & analyze"]
        
        Filter --> |"Uses"| Rank
        Summary --> |"Uses"| Filter
        Summary --> |"Uses"| Rank
    end
    
    subgraph "Core Components"
        InternalUtils["object_detection_utils.py
        Bounding box operations"]
        Constants["constants.py
        Thresholds & parameters"]
        Numerics["numerics.py
        Math operations"]
    end
    
    Filter --> InternalUtils
    Rank --> InternalUtils
    Rank --> Constants
    Rank --> Numerics
    Filter --> Constants
```

Sources:
- [cleanlab/object_detection/filter.py]()
- [cleanlab/object_detection/rank.py]()
- [cleanlab/object_detection/summary.py]()
- [cleanlab/internal/object_detection_utils.py]()
- [cleanlab/internal/constants.py]()
- [cleanlab/internal/numerics.py]()

## Label Issue Identification Process

The Object Detection module identifies three main types of label issues:

```mermaid
flowchart LR
    Dataset[("Object Detection Dataset")] --> ModelPreds["Model Predictions"]
    Dataset --> GivenLabels["Given Labels"]
    
    ModelPreds --> |"compare"| Detector[["Label Issue Detector"]]
    GivenLabels --> |"compare"| Detector
    
    Detector --> Overlooked["Overlooked Objects
    Missing bounding boxes"]
    Detector --> BadLocation["Bad Locations
    Imprecise box coordinates"]
    Detector --> SwappedClass["Swapped Classes
    Wrong class labels"]
    
    Overlooked --> |"contributes to"| ImageScore["Image Label Quality Score"]
    BadLocation --> |"contributes to"| ImageScore
    SwappedClass --> |"contributes to"| ImageScore
    
    ImageScore --> |"identifies"| IssueFlag["Label Issue Flag"]
```

Sources:
- [cleanlab/object_detection/filter.py:45-173]()
- [cleanlab/object_detection/rank.py:66-139]()

## Core Functions

### Finding Label Issues

The main function to identify mislabeled images is `find_label_issues()`:

```python
from cleanlab.object_detection.filter import find_label_issues

# Boolean mask indicating which images have label issues
label_issues = find_label_issues(labels, predictions)

# Get indices of problematic images, sorted by severity
issue_indices = find_label_issues(labels, predictions, return_indices_ranked_by_score=True)
```

This function analyzes each image and returns either a boolean mask (where `True` indicates an image with label issues) or a list of indices for images with issues, sorted by severity.

Sources:
- [cleanlab/object_detection/filter.py:48-124]()

### Label Quality Scoring

The `get_label_quality_scores()` function computes a quality score for each image between 0 and 1, where lower scores indicate higher likelihood of label issues:

```python
from cleanlab.object_detection.rank import get_label_quality_scores

# Get quality scores for all images
scores = get_label_quality_scores(labels, predictions)
```

The quality score is calculated by analyzing three types of potential issues (overlooked objects, bad locations, and swapped classes) and aggregating them into a single score.

Sources:
- [cleanlab/object_detection/rank.py:66-139]()
- [cleanlab/object_detection/rank.py:175-217]()

### Converting Scores to Issue Indices

You can convert label quality scores to a list of problematic image indices with `issues_from_scores()`:

```python
from cleanlab.object_detection.rank import issues_from_scores

# Get indices of images with quality scores below threshold
issue_indices = issues_from_scores(scores, threshold=0.5)
```

Sources:
- [cleanlab/object_detection/rank.py:142-172]()

### Visualization

The `visualize()` function displays images with their annotated and predicted bounding boxes:

```python
from cleanlab.object_detection.summary import visualize

# Visualize a single image with its labels and predictions
visualize(
    image_path,
    label=labels[img_idx],
    prediction=predictions[img_idx],
    class_names={"0": "car", "1": "person", ...}
)
```

The function can display given labels and model predictions side by side or overlaid, and includes options for customizing the visualization.

Sources:
- [cleanlab/object_detection/summary.py:350-477]()

## Dataset Analysis Functions

The module includes several functions for analyzing object detection datasets:

### Object Counts

```python
from cleanlab.object_detection.summary import object_counts_per_image

# Get counts of annotated and predicted objects per image
label_counts, pred_counts = object_counts_per_image(labels, predictions)
```

Sources:
- [cleanlab/object_detection/summary.py:63-115]()

### Bounding Box Size Distribution

```python
from cleanlab.object_detection.summary import bounding_box_size_distribution

# Get distribution of bounding box sizes for each class
label_sizes, pred_sizes = bounding_box_size_distribution(labels, predictions)
```

Sources:
- [cleanlab/object_detection/summary.py:118-169]()

### Class Distribution

```python
from cleanlab.object_detection.summary import class_label_distribution

# Get class distribution in labels and predictions
label_dist, pred_dist = class_label_distribution(labels, predictions)
```

Sources:
- [cleanlab/object_detection/summary.py:172-218]()

### Performance Metrics

```python
from cleanlab.object_detection.summary import calculate_per_class_metrics

# Get precision, recall, and F1 score for each class
metrics = calculate_per_class_metrics(labels, predictions)
```

Sources:
- [cleanlab/object_detection/summary.py:610-665]()

## Required Data Format

The Object Detection module requires specific formats for labels and predictions:

### Labels Format

Labels should be a list of dictionaries, one per image:

```python
labels = [
    {
        'bboxes': np.ndarray((L, 4)),  # L bounding boxes in [x1,y1,x2,y2] format
        'labels': np.ndarray((L,)),    # Class label for each box
        'image_name': str              # Optional image identifier
    },
    # ... more images
]
```

### Predictions Format

Predictions should be a list of numpy arrays, one per image:

```python
predictions = [
    np.array([
        np.array((M0, 5)),  # M0 boxes for class 0: [x1,y1,x2,y2,pred_prob]
        np.array((M1, 5)),  # M1 boxes for class 1: [x1,y1,x2,y2,pred_prob]
        # ... more classes
    ]),
    # ... more images
]
```

Where `pred_prob` is the model's confidence in the predicted class label for that box.

Sources:
- [cleanlab/object_detection/filter.py:69-90]()
- [cleanlab/object_detection/rank.py:92-97]()

## Label Issue Scoring Logic

The module identifies three types of label issues and computes a combined score:

```mermaid
flowchart TB
    subgraph "Label Quality Scoring"
        direction TB
        Input["Input: labels & predictions"] --> CompSim["Compute Similarity Matrix"]
        CompSim --> |"IoU & Distance"| SimilarityMatrix["Similarity Matrix"]
        
        SimilarityMatrix --> OverlookedScores["overlooked_scores
        find_label_issues_per_box()"]
        SimilarityMatrix --> BadLocScores["badloc_scores
        find_label_issues_per_box()"]
        SimilarityMatrix --> SwapScores["swap_scores
        find_label_issues_per_box()"]
        
        OverlookedScores --> |"weight: 1/3"| AggregatedScore["Aggregated Score
        _compute_label_quality_scores()"]
        BadLocScores --> |"weight: 1/3"| AggregatedScore
        SwapScores --> |"weight: 1/3"| AggregatedScore
        
        AggregatedScore --> Output["Output: Image Quality Scores"]
    end
```

Sources:
- [cleanlab/object_detection/filter.py:127-196]()
- [cleanlab/object_detection/rank.py:175-217]()
- [cleanlab/internal/constants.py:45-53]()

### Issue Type Definitions

1. **Overlooked Objects**: High-confidence model predictions that don't correspond to any annotated box
2. **Bad Locations**: Annotated boxes with imprecise coordinates compared to model predictions
3. **Swapped Classes**: Annotated boxes with the correct location but wrong class label

Each issue type is scored independently, then combined with configurable weights to determine the overall image quality.

Sources:
- [cleanlab/object_detection/filter.py:149-173]()
- [cleanlab/object_detection/rank.py:175-217]()

## Configuration Parameters

The module uses several parameters to control issue detection sensitivity:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ALPHA` | 0.9 | Weight between IoU and distance in the similarity matrix |
| `LOW_PROBABILITY_THRESHOLD` | 0.5 | Minimum prediction confidence for bad location detection |
| `HIGH_PROBABILITY_THRESHOLD` | 0.95 | Minimum prediction confidence for overlooked/swapped detection |
| `OVERLOOKED_THRESHOLD_FACTOR` | 0.8 | Scaling factor for overlooked issue threshold |
| `BADLOC_THRESHOLD_FACTOR` | 0.8 | Scaling factor for bad location issue threshold |
| `SWAP_THRESHOLD_FACTOR` | 0.8 | Scaling factor for swapped class issue threshold |

These parameters can be tuned to adjust the sensitivity of issue detection.

Sources:
- [cleanlab/internal/constants.py:26-43]()

## Example Usage

Here's a basic workflow for using the Object Detection module:

```python
from cleanlab.object_detection.filter import find_label_issues
from cleanlab.object_detection.rank import get_label_quality_scores
from cleanlab.object_detection.summary import visualize

# 1. Get label quality scores
scores = get_label_quality_scores(labels, predictions)

# 2. Find indices of images with label issues
issue_indices = find_label_issues(labels, predictions, return_indices_ranked_by_score=True)

# 3. Visualize problematic images
for idx in issue_indices[:5]:  # Look at top 5 most problematic images
    print(f"Image {idx} has score {scores[idx]}")
    visualize(
        image_paths[idx],
        label=labels[idx],
        prediction=predictions[idx],
        class_names=class_names,
        overlay=False
    )
```

This workflow allows you to identify and visualize the most problematic images in your dataset, helping you prioritize which labels to fix.

Sources:
- [docs/source/tutorials/object_detection.ipynb:259-343]()

## Advanced Analysis

The module provides additional tools for in-depth dataset analysis:

### Plotting Class Distributions

```python
from cleanlab.object_detection.summary import plot_class_distribution

# Visualize the distribution of classes in the dataset
plot_class_distribution(labels, predictions, class_names=class_names)
```

Sources:
- [cleanlab/object_detection/summary.py:311-347]()

### Plotting Bounding Box Size Distributions

```python
from cleanlab.object_detection.summary import plot_class_size_distributions

# Visualize the size distributions of bounding boxes per class
plot_class_size_distributions(labels, predictions, class_names=class_names)
```

Sources:
- [cleanlab/object_detection/summary.py:254-308]()

### Confusion Matrix and Metrics

```python
from cleanlab.object_detection.summary import get_average_per_class_confusion_matrix

# Get confusion matrix values (TP, FP, FN) for each class
confusion_matrix = get_average_per_class_confusion_matrix(labels, predictions, class_names=class_names)
```

Sources:
- [cleanlab/object_detection/summary.py:537-607]()

## Integration with the Cleanlab Ecosystem

The Object Detection module is one of several task-specific modules in cleanlab. It follows the same general pattern as other modules:

1. **Filter**: Identify problematic examples (find_label_issues)
2. **Rank**: Score examples by quality (get_label_quality_scores)
3. **Summary**: Visualize and analyze issues (visualize, object_counts_per_image, etc.)

This consistency makes it easy to use alongside other cleanlab modules if your project involves multiple data modalities.

Sources:
- [cleanlab/object_detection/filter.py]()
- [cleanlab/object_detection/rank.py]()
- [cleanlab/object_detection/summary.py]()

---

# Page: Multi-Annotator Data

# Multi-Annotator Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/internal/multiannotator_utils.py](cleanlab/internal/multiannotator_utils.py)
- [cleanlab/multiannotator.py](cleanlab/multiannotator.py)
- [docs/source/tutorials/multiannotator.ipynb](docs/source/tutorials/multiannotator.ipynb)
- [docs/source/tutorials/outliers.ipynb](docs/source/tutorials/outliers.ipynb)
- [tests/test_multiannotator.py](tests/test_multiannotator.py)
- [tests/test_rank.py](tests/test_rank.py)

</details>



This page documents how cleanlab handles datasets labeled by multiple annotators, where each example may have labels from one or more annotators. The multi-annotator functionality provides tools to analyze such datasets, estimate consensus labels, assess label and annotator quality, and guide active learning processes. For information on detecting label issues in single-annotator datasets, see [Label Issue Detection Algorithms](#3).

## Overview of Multi-Annotator Functionality

The cleanlab package provides specialized functionality for analyzing classification data labeled by multiple annotators. This includes estimating consensus labels, calculating quality scores for both labels and annotators, and determining which examples would be most valuable to label next in an active learning context.

```mermaid
graph TD
    subgraph "Multi-Annotator Module"
        consensus["Consensus Label<br>Generation"] --> quality["Quality<br>Assessment"]
        quality --> active["Active<br>Learning"]
    end

    data["Multi-Annotator Dataset"] --> consensus
    model["Trained Classifier"] --> predProbs["Out-of-Sample<br>Predicted Probabilities"]
    predProbs --> quality
    
    consensus --> trueLabels["Improved Consensus Labels"]
    quality --> labelScores["Label Quality Scores"]
    quality --> annotatorScores["Annotator Quality Scores"]
    active --> prioritization["Example Prioritization<br>for Re-labeling"]
    
    trueLabels --> improvedModel["Train Improved Model"]
    labelScores --> issueRemoval["Remove Low-Quality Labels"]
    annotatorScores --> annotatorCuration["Improve Annotator Pool"]
    prioritization --> dataCollection["Efficient Data Collection"]
```

Sources: [cleanlab/multiannotator.py:17-42](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:17-42)

## Data Format and Preparation

Multi-annotator data in cleanlab is represented as a 2D array or DataFrame where:
- Each row corresponds to one example
- Each column corresponds to one annotator
- Values represent the class labels assigned by annotators
- NaN or missing values indicate examples that an annotator did not label

```mermaid
graph LR
    subgraph "labels_multiannotator Example"
        direction TB
        array([
            ["0", "NaN", "0", "NaN"],
            ["1", "1", "NaN", "1"],
            ["NaN", "2", "2", "2"],
            ["0", "0", "0", "NaN"],
            ["1", "NaN", "2", "1"]
        ])
    end

    subgraph "Interpretation"
        direction TB
        ex1["Example 1"] --- a1["Annotator 1: Class 0"]
        ex1 --- a3["Annotator 3: Class 0"]
        ex2["Example 2"] --- a1_2["Annotator 1: Class 1"]
        ex2 --- a2["Annotator 2: Class 1"]
        ex2 --- a4["Annotator 4: Class 1"]
        ex3["Example 3"] --- a2_2["Annotator 2: Class 2"]
        ex3 --- a3_2["Annotator 3: Class 2"]
        ex3 --- a4_2["Annotator 4: Class 2"]
    end
```

### Required Input Format

To use the multi-annotator functionality, you need:

1. **labels_multiannotator**: A 2D array or pandas DataFrame of shape (N, M) where:
   - N is the number of examples
   - M is the number of annotators
   - Values are class labels (integers from 0 to K-1, where K is the number of classes)
   - NaN values represent examples an annotator didn't label

2. **pred_probs**: An array of predicted class probabilities from a trained classifier model
   - Shape (N, K) for single model functions
   - Shape (P, N, K) for ensemble model functions (where P is the number of models)

Sources: [cleanlab/multiannotator.py:88-101](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:88-101), [cleanlab/internal/multiannotator_utils.py:34-143](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/internal/multiannotator_utils.py:34-143)

## Key Functions

### Consensus Label and Quality Estimation

The primary function for analyzing multi-annotator data is `get_label_quality_multiannotator()`:

```mermaid
graph TD
    subgraph "get_label_quality_multiannotator Function"
        ma["labels_multiannotator"] --> validate["Input Validation"]
        pp["pred_probs"] --> validate
        
        validate --> mv["Majority Vote Consensus"]
        validate --> calibrate["Optional: Calibrate Probabilities"]
        
        mv --> stats["Compute Consensus Stats"]
        calibrate --> stats
        
        stats --> crowdlab["CROWDLAB Algorithm"]
        
        crowdlab --> output["Output Dictionary"]
    end
    
    output --> lq["label_quality DataFrame<br>- consensus_label<br>- consensus_quality_score<br>- annotator_agreement<br>- num_annotations"]
    output --> dlq["detailed_label_quality DataFrame<br>(quality scores for each annotator's labels)"]
    output --> as["annotator_stats DataFrame<br>- annotator_quality<br>- num_examples_labeled<br>- agreement_with_consensus<br>- worst_class"]
    output --> mw["model_weight (optional)"]
    output --> aw["annotator_weight (optional)"]
```

Sources: [cleanlab/multiannotator.py:62-364](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:62-364)

### Ensemble Model Support

For cases where you have an ensemble of classifiers, use `get_label_quality_multiannotator_ensemble()`. This function works similarly to the standard version but accepts prediction probabilities from multiple models.

Sources: [cleanlab/multiannotator.py:367-577](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:367-577)

### Active Learning Support

To determine which examples would be most valuable to label next in an active learning context, use `get_active_learning_scores()`:

```mermaid
graph TD
    subgraph "get_active_learning_scores Function"
        ma["labels_multiannotator<br>(optional)"] --> validate["Input Validation"]
        pp["pred_probs<br>(for labeled data, optional)"] --> validate
        ppu["pred_probs_unlabeled<br>(for unlabeled data, optional)"] --> validate
        
        validate --> single["Check if Single Annotator Case"]
        validate --> multi["Multi-Annotator Case"]
        
        single --> noScale["No Temperature Scaling"]
        multi --> calibrate["Find Optimal Temperature Scaling"]
        
        noScale --> scores["Compute Scores"]
        calibrate --> scores
        
        scores --> output["Return Scores"]
    end
    
    output --> als["active_learning_scores<br>(for labeled data)"]
    output --> alsu["active_learning_scores_unlabeled<br>(for unlabeled data)"]
```

Sources: [cleanlab/multiannotator.py:580-742](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:580-742)

### Helper Functions

- `get_majority_vote_label()`: Computes consensus labels using majority voting, with ties broken by prediction probabilities if provided.
- `convert_long_to_wide_dataset()`: Converts data from "long" format (one row per annotation) to "wide" format (one row per example).

Sources: [cleanlab/multiannotator.py](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py)

## Consensus Methods and Quality Scoring

### Consensus Methods

Two methods are available for generating consensus labels:

1. **majority_vote**: Uses simple majority voting among annotators, with ties broken via predicted probabilities.
2. **best_quality**: Selects the label with highest label quality based on the CROWDLAB or agreement method.

### Quality Scoring Methods

Two methods are available for assessing label and annotator quality:

1. **crowdlab**: An ensemble method that weighs both annotator labels and model predictions. This method is based on the CROWDLAB algorithm described in the paper "CROWDLAB: Supervised learning to infer consensus labels and quality scores for data with multiple annotators."

2. **agreement**: Measures the fraction of annotators that agree with the consensus label.

Sources: [cleanlab/multiannotator.py:101-114](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:101-114), [cleanlab/multiannotator.py:114-121](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:114-121)

## Typical Workflow

```mermaid
flowchart TD
    data["Multi-Annotator Dataset"] --> majorityVote["Initial Consensus via<br>get_majority_vote_label()"]
    
    majorityVote --> trainInitial["Train Initial Classifier<br>on Majority Vote Labels"]
    trainInitial --> getPredProbs["Get Out-of-Sample<br>Prediction Probabilities"]
    
    data --> analyzeFull["Analyze with<br>get_label_quality_multiannotator()"]
    getPredProbs --> analyzeFull
    
    analyzeFull --> improvedConsensus["Improved Consensus Labels"]
    analyzeFull --> qualityScores["Label & Annotator<br>Quality Scores"]
    
    improvedConsensus --> trainImproved["Train Improved Classifier<br>on Better Consensus Labels"]
    qualityScores --> identifyIssues["Identify Problematic<br>Labels & Annotators"]
    
    trainImproved --> betterModel["Improved Model Performance"]
    identifyIssues --> actionable["Take Action:<br>1. Fix low-quality labels<br>2. Train better annotators<br>3. Collect more labels"]
    
    subgraph "Optional: Active Learning"
        activeScores["Compute Active Learning Scores<br>with get_active_learning_scores()"]
        selectNext["Select Examples with<br>Lowest Scores for Labeling"]
        collectNew["Collect New Labels<br>for Selected Examples"]
        retrain["Retrain Model<br>with New Labels"]
        repeat["Repeat Process"]
        
        actionable --> activeScores
        activeScores --> selectNext
        selectNext --> collectNew
        collectNew --> retrain
        retrain --> repeat
        repeat -->|Iterate| activeScores
    end
```

Sources: [docs/source/tutorials/multiannotator.ipynb](https://github.com/cleanlab/cleanlab/blob/master/docs/source/tutorials/multiannotator.ipynb)

## Return Values and Interpretation

### label_quality DataFrame

The main output from `get_label_quality_multiannotator()` contains:

| Column | Description |
|--------|-------------|
| consensus_label | The best estimated label for each example |
| consensus_quality_score | Confidence in the consensus label (0-1, higher is better) |
| annotator_agreement | Fraction of annotators that agree with the consensus label |
| num_annotations | Number of annotators that labeled each example |

### annotator_stats DataFrame

Information about each annotator's overall performance:

| Column | Description |
|--------|-------------|
| annotator_quality | Overall quality of the annotator (0-1, higher is better) |
| num_examples_labeled | Number of examples labeled by this annotator |
| agreement_with_consensus | Fraction of the annotator's labels that match consensus |
| worst_class | The class this annotator most frequently mislabels |

### detailed_label_quality DataFrame

Quality scores for each individual label from each annotator.

Sources: [cleanlab/multiannotator.py:137-170](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:137-170)

## Active Learning Scores

The `get_active_learning_scores()` function returns:

1. **active_learning_scores**: Scores for examples that already have labels, where lower scores indicate examples that would benefit most from additional labeling.

2. **active_learning_scores_unlabeled**: Scores for examples with no labels yet, where lower scores indicate examples that would be most informative to label first.

These scores are based on the ActiveLab algorithm described in the paper "ActiveLab: Active learning with re-labeling by multiple annotators."

Sources: [cleanlab/multiannotator.py:28-39](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:28-39), [cleanlab/multiannotator.py:580-742](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:580-742)

## Integration with Cleanlab Ecosystem

The multi-annotator functionality integrates with other cleanlab components:

```mermaid
graph TD
    subgraph "Multi-Annotator Module"
        glqm["get_label_quality_multiannotator()"]
        glqme["get_label_quality_multiannotator_ensemble()"]
        gals["get_active_learning_scores()"]
        galse["get_active_learning_scores_ensemble()"]
    end
    
    subgraph "Core Cleanlab Components"
        rank["cleanlab.rank<br>Label quality scoring"]
        datalab["cleanlab.datalab<br>Data issue detection"]
        cleanLearning["cleanlab.classification<br>CleanLearning"]
    end
    
    glqm --> |Uses| rank
    glqme --> |Uses| rank
    gals --> |Uses| rank
    
    glqm --> |Provides improved labels to| datalab
    glqm --> |Provides improved labels to| cleanLearning
    
    gals --> |Guides| dataCollection["Data Collection Strategy"]
```

Sources: [cleanlab/multiannotator.py:59](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/multiannotator.py:59)

## Practical Considerations

### When to Use Multi-Annotator Functionality

1. **Data with multiple annotators**: When you have a dataset where examples have been labeled by multiple annotators.

2. **Consensus label estimation**: To determine the most likely true label for each example based on multiple annotations.

3. **Annotator quality assessment**: To evaluate which annotators provide the highest quality labels.

4. **Label quality assessment**: To determine which individual labels or consensus labels are most reliable.

5. **Active learning**: To determine which examples would be most valuable to get additional labels for.

### Common Challenges and Solutions

1. **Non-overlapping annotators**: When different annotators have labeled completely different sets of examples, cleanlab can still estimate label and annotator quality by leveraging the model's predictions.

2. **Class imbalance**: The algorithms handle class imbalance well, but it's important to ensure your model's predicted probabilities are calibrated (use `calibrate_probs=True` if needed).

3. **Missing classes**: If some classes appear in the original annotations but not in the consensus labels, cleanlab will warn you about this discrepancy.

Sources: [cleanlab/internal/multiannotator_utils.py:251-268](https://github.com/cleanlab/cleanlab/blob/master/cleanlab/internal/multiannotator_utils.py:251-268)

## Conclusion

The multi-annotator functionality in cleanlab provides powerful tools for analyzing and improving datasets labeled by multiple annotators. By using these functions, you can:

1. Generate high-quality consensus labels that outperform simple majority voting
2. Assess the quality of individual labels and annotators
3. Guide your data collection strategy through active learning

These capabilities help you build more reliable datasets and, ultimately, better machine learning models.

---

# Page: Workflows

# Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/__init__.py](cleanlab/__init__.py)
- [cleanlab/token_classification/__init__.py](cleanlab/token_classification/__init__.py)
- [docs/source/tutorials/datalab/index.rst](docs/source/tutorials/datalab/index.rst)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/improving_ml_performance.ipynb](docs/source/tutorials/improving_ml_performance.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/index.rst](docs/source/tutorials/index.rst)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)
- [setup.cfg](setup.cfg)

</details>



This page provides an overview of common usage patterns and workflows for the cleanlab library. It serves as a guide for how to effectively use cleanlab's components to detect and address data issues, train robust models, and improve overall machine learning performance. For specific details about the core components themselves, see [Core Components](#2).

## Common Data-Centric AI Workflows

cleanlab offers several different approaches to improving your machine learning projects through data-centric workflows. Here are the main workflow patterns supported by the library:

```mermaid
flowchart TD
    subgraph "Data-Centric AI Workflows"
        A["Data Issue Detection"] --> |"Improve data quality"| B["ML Model Improvement"]
        A --> |"Analyze dataset-level issues"| C["Dataset Health Assessment"]
        B --> |"Evaluate"| D["Performance Measurement"]
        D --> |"Iterate"| A
    end
```

Sources: 
- docs/source/tutorials/improving_ml_performance.ipynb
- docs/source/tutorials/indepth_overview.ipynb

### Data Issue Detection Workflow

The most common workflow in cleanlab involves detecting various types of issues in your dataset. This is typically done using the `Datalab` interface, which provides a comprehensive way to audit datasets.

```mermaid
flowchart TD
    Data["Input Data"] --> Datalab["Datalab"]
    Model["ML Model"] --> |"Cross-validation"| PredProbs["Predicted Probabilities"]
    Features["Feature Embeddings"] --> Datalab
    PredProbs --> Datalab
    
    Datalab --> |"find_issues()"| Issues["Detected Issues"]
    Issues --> |"get_issues()"| LabelIssues["Label Issues"]
    Issues --> |"get_issues()"| Outliers["Outliers"]
    Issues --> |"get_issues()"| NearDuplicates["Near Duplicates"]
    Issues --> |"get_issues()"| NonIID["Non-IID Data"]
    
    LabelIssues --> |"Review/Fix"| Clean["Improved Dataset"]
    Outliers --> |"Review/Fix"| Clean
    NearDuplicates --> |"Review/Fix"| Clean
    NonIID --> |"Review/Fix"| Clean
```

Sources:
- docs/source/tutorials/improving_ml_performance.ipynb:26-449
- docs/source/tutorials/indepth_overview.ipynb:345-409

### ML Model Improvement Workflow

To improve machine learning models, cleanlab provides the `CleanLearning` class, which helps train robust models on noisy data. This workflow involves identifying label issues in training data and leveraging this information for better model training.

```mermaid
flowchart TD
    Data["Data with Noisy Labels"] --> CrossVal["Cross-Validation"]
    CrossVal --> PredProbs["Out-of-Sample Predicted Probabilities"]
    
    PredProbs --> CL["CleanLearning"]
    Model["Base ML Model"] --> CL
    
    CL --> |"find_label_issues()"| Issues["Identified Label Issues"]
    CL --> |"fit()"| Train["Train Model on Clean Data"]
    
    Issues --> |"Input to"| Train
    Train --> RobustModel["Robust Model"]
```

Sources:
- docs/source/tutorials/indepth_overview.ipynb:414-475
- docs/source/tutorials/improving_ml_performance.ipynb:640-708

### Dataset Health Assessment Workflow

For understanding dataset-level issues, cleanlab provides tools to assess overall dataset health, identify overlapping classes, and track improvements over time.

```mermaid
flowchart TD
    Labels["Dataset Labels"] --> HealthTools["Dataset Health Tools"]
    PredProbs["Predicted Probabilities"] --> HealthTools
    
    HealthTools --> |"health_summary()"| Overview["Dataset Health Overview"]
    HealthTools --> |"find_overlapping_classes()"| ClassIssues["Class Overlap Issues"]
    HealthTools --> |"overall_label_health_score()"| Score["Label Health Score"]
    
    Overview --> DatasetRefinement["Dataset Refinement"]
    ClassIssues --> |"Merge overlapping classes"| DatasetRefinement
    Score --> |"Track improvement"| DatasetRefinement
```

Sources:
- docs/source/tutorials/indepth_overview.ipynb:547-623
- docs/source/tutorials/dataset_health.ipynb:8-47

## Train/Test Split Workflow

A particularly important workflow is properly handling train/test splits when working with noisy data. This workflow is crucial for ensuring reliable model evaluation.

```mermaid
flowchart TD
    Data["Full Dataset"] --> |"Split"| TrainData["Training Data"]
    Data --> |"Split"| TestData["Test Data"]
    
    subgraph "Test Data Curation"
        TestModel["Model Trained on Training Data"] --> |"predict_proba"| TestPP["Test Predicted Probabilities"]
        TestPP --> |"find_issues"| TestIssues["Test Data Issues"]
        TestIssues --> |"Manual Review"| CleanTest["Clean Test Data"]
    end
    
    subgraph "Training Data Curation"
        TrainData --> |"Cross-validation"| TrainPP["Train Predicted Probabilities"]
        TrainPP --> |"find_issues"| TrainIssues["Training Data Issues"]
        TrainIssues --> |"Automated Filtering"| CleanTrain["Clean Training Data"]
    end
    
    CleanTrain --> |"Train"| FinalModel["Final Model"]
    FinalModel --> |"Evaluate"| Eval["Model Evaluation"]
    CleanTest --> Eval
```

Sources:
- docs/source/tutorials/improving_ml_performance.ipynb:429-541
- docs/source/tutorials/indepth_overview.ipynb:624-687

## Task-Specific Workflows

cleanlab supports workflows for different machine learning tasks, each with their own specific patterns.

### Classification Workflow

For standard classification tasks, the workflow typically involves using `Datalab` or `CleanLearning` to identify and address label issues.

```mermaid
flowchart LR
    Data["Classification Dataset"] --> |"Option 1"| Datalab["Datalab"]
    Data --> |"Option 2"| CL["CleanLearning"]
    
    Datalab --> |"find_issues()"| DLIssues["Detected Issues"]
    CL --> |"find_label_issues()"| CLIssues["Label Issues"]
    
    DLIssues --> DataCuration["Data Curation"]
    CLIssues --> DataCuration
    
    DataCuration --> |"Train model"| ImprovedModel["Improved Model"]
```

Sources:
- docs/source/tutorials/indepth_overview.ipynb:345-520

### Token Classification Workflow

For token classification tasks (like NER), cleanlab provides special tools to find label issues at the token level and assess sentence quality.

```mermaid
flowchart TD
    Tokens["Tokens (words)"] --> TokenClass["Token Classification Module"]
    Labels["Token Labels"] --> TokenClass
    PredProbs["Token Pred Probs"] --> TokenClass
    
    TokenClass --> |"find_label_issues()"| Issues["Token-Level Issues"]
    TokenClass --> |"get_label_quality_scores()"| Scores["Sentence & Token Scores"]
    
    Issues --> |"display_issues()"| Review["Issue Review"]
    Scores --> |"issues_from_scores()"| Review
```

Sources:
- docs/source/tutorials/token_classification.ipynb:352-499

## Advanced Workflow Customization

For more advanced use cases, cleanlab allows for customization of the data curation process.

### Parameterized Data Curation Workflow

This advanced workflow involves parameterizing the data curation process and optimizing it through hyperparameter tuning.

```mermaid
flowchart TD
    Issues["Detected Issues"] --> |"Parameterize"| Params["Curation Parameters"]
    Params --> |"e.g., drop_label_issue=0.5"| Edit["Parameterized Data Edits"]
    
    Edit --> |"Try different values"| HPOpt["Hyperparameter Optimization"]
    HPOpt --> |"Find optimal parameters"| Optimal["Optimal Data Curation"]
    
    Optimal --> |"Train model"| BestModel["Best Model"]
```

Sources:
- docs/source/tutorials/improving_ml_performance.ipynb:716-746

### Low-Level API Workflows

For users who need more fine-grained control, cleanlab provides low-level APIs through the `count`, `rank`, and `filter` modules.

```mermaid
flowchart LR
    Data["Dataset"] --> |"Cross-validation"| PredProbs["Predicted Probabilities"]
    
    PredProbs --> Count["count module"]
    PredProbs --> Rank["rank module"]
    PredProbs --> Filter["filter module"]
    
    Count --> |"compute_confident_joint()"| CJ["Confident Joint"]
    Count --> |"estimate_joint()"| Joint["Joint Distribution"]
    Count --> |"estimate_latent()"| Latent["True Label Distribution"]
    
    Rank --> |"get_label_quality_scores()"| Scores["Label Quality Scores"]
    
    Filter --> |"find_label_issues()"| Issues["Label Issues"]
    
    CJ --> |"Input to"| Filter
    Joint --> |"Custom analysis"| Custom["Custom Workflows"]
    Latent --> |"Custom analysis"| Custom
    Scores --> |"Custom analysis"| Custom
```

Sources:
- docs/source/tutorials/indepth_overview.ipynb:756-777

## Code Structure Mapping

To help navigate the codebase, here's a mapping between the workflows described above and their implementation in the cleanlab codebase:

```mermaid
graph TD
    subgraph "High-Level APIs"
        Datalab["Datalab Class"]
        CleanLearning["CleanLearning Class"]
    end
    
    subgraph "Low-Level Modules"
        Count["count module"]
        Filter["filter module"]
        Rank["rank module"]
        Dataset["dataset module"]
    end
    
    subgraph "Task-Specific Modules"
        Classification["classification module"]
        TokenClass["token_classification module"]
        ObjectDetection["object_detection module"]
        Regression["regression module"]
    end
    
    Datalab --> |"Uses"| Count
    Datalab --> |"Uses"| Filter
    Datalab --> |"Uses"| Rank
    
    CleanLearning --> |"Uses"| Count
    CleanLearning --> |"Uses"| Filter
    
    Classification --> CleanLearning
    
    TokenClass --> |"Contains"| TokenFilter["filter.find_label_issues"]
    TokenClass --> |"Contains"| TokenRank["rank.get_label_quality_scores"]
    
    Dataset --> |"Contains"| Health["health_summary()"]
    Dataset --> |"Contains"| OverlapClasses["find_overlapping_classes()"]
```

Sources:
- cleanlab/__init__.py:1-57

## Integration with ML Framework Workflows

cleanlab is designed to integrate with different machine learning frameworks, enabling you to incorporate data-centric workflows into your existing ML pipelines.

```mermaid
flowchart TD
    subgraph "ML Frameworks"
        SKLearn["scikit-learn"]
        PyTorch["PyTorch"]
        TF["TensorFlow"]
    end
    
    SKLearn --> |"Compatible with"| CL["CleanLearning"]
    PyTorch --> |"Wrap model"| WrapperP["Model Wrapper"]
    TF --> |"Wrap model"| WrapperT["Model Wrapper"]
    
    WrapperP --> CL
    WrapperT --> CL
    
    CL --> |"find_label_issues()"| Issues["Label Issues"]
    CL --> |"fit()"| Robust["Robust Model Training"]
    
    subgraph "Data Workflow"
        Issues --> DataCleaning["Data Cleaning"]
        DataCleaning --> Robust
    end
```

Sources:
- docs/source/tutorials/indepth_overview.ipynb:39-105
- docs/source/tutorials/improving_ml_performance.ipynb:97-141

## Recommended Workflows by Data Size

Different workflows may be more appropriate depending on the size of your dataset:

| Dataset Size | Recommended Workflow | Reasoning |
|--------------|----------------------|-----------|
| Small (<1k examples) | Manual review of all issues identified by Datalab | Feasible to manually review all issues |
| Medium (1k-10k) | CleanLearning + selective manual review | Balance between automation and manual review |
| Large (10k-100k) | Parameterized data curation with hyperparameter optimization | Need for automated approaches with tuning |
| Very Large (>100k) | Low-level API + custom implementations | Maximum efficiency and customization needed |

Sources:
- docs/source/tutorials/improving_ml_performance.ipynb:23-36
- docs/source/tutorials/indepth_overview.ipynb:756-777

## Summary

This page has outlined the main workflows supported by cleanlab for data-centric AI. These workflows provide pathways for detecting and addressing data issues, improving ML model performance, and analyzing dataset-level properties. By following these patterns, you can effectively incorporate data-centric practices into your machine learning projects.

Sources:
- docs/source/tutorials/improving_ml_performance.ipynb
- docs/source/tutorials/indepth_overview.ipynb
- docs/source/tutorials/dataset_health.ipynb
- docs/source/tutorials/token_classification.ipynb
- cleanlab/__init__.py

---

# Page: Improving ML Performance

# Improving ML Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/__init__.py](cleanlab/__init__.py)
- [cleanlab/token_classification/__init__.py](cleanlab/token_classification/__init__.py)
- [docs/source/tutorials/datalab/index.rst](docs/source/tutorials/datalab/index.rst)
- [docs/source/tutorials/dataset_health.ipynb](docs/source/tutorials/dataset_health.ipynb)
- [docs/source/tutorials/improving_ml_performance.ipynb](docs/source/tutorials/improving_ml_performance.ipynb)
- [docs/source/tutorials/indepth_overview.ipynb](docs/source/tutorials/indepth_overview.ipynb)
- [docs/source/tutorials/index.rst](docs/source/tutorials/index.rst)
- [docs/source/tutorials/token_classification.ipynb](docs/source/tutorials/token_classification.ipynb)
- [setup.cfg](setup.cfg)

</details>



This document presents a systematic approach to improve machine learning model performance through data-centric AI techniques using cleanlab. While traditional ML improvement focuses on model architecture and hyperparameters, cleanlab enables a complementary approach that identifies and addresses data quality issues to achieve better model performance.

For task-specific model implementations, see [Task-Specific Modules](#4).

## Overview of the Data-Centric Approach to ML Performance

The data-centric AI approach recognizes that model performance depends significantly on data quality. Cleanlab provides tools to identify and fix data issues in both training and test sets, enabling more robust model training and reliable evaluation.

The primary challenges in applying this approach include:
- Ensuring clean test data for reliable model evaluation
- Identifying and addressing issues in training data without introducing bias
- Balancing manual review and automated correction
- Handling the interdependence between model predictions and data quality assessments

```mermaid
flowchart TD
    RawData["Raw Data with Issues"] --> Preprocess["1. Preprocess Data"]
    Preprocess --> SetupCheck["2. Check Train/Test Setup with Datalab"]
    SetupCheck --> FixSetup["3. Fix Fundamental Issues (e.g., duplicates)"]
    FixSetup --> TrainBaseline["4. Train Baseline Model"]
    
    TrainBaseline --> TestIssues["5. Find Test Data Issues with Datalab"]
    TestIssues --> ManualReview["6. Manual Review of Test Issues"]
    ManualReview --> CleanTest["7. Clean Test Data"]
    
    TrainBaseline --> CrossVal["8. Cross-Validation on Training Data"]
    CrossVal --> TrainIssues["9. Find Training Data Issues with Datalab"]
    TrainIssues --> AutoClean["10. Automated Training Data Cleaning"]
    AutoClean --> TrainCurated["11. Train Model on Curated Data"]
    
    CleanTest --> Evaluate["12. Evaluate on Clean Test Data"]
    TrainCurated --> Evaluate
    Evaluate --> Optimize["13. Optional: Optimize Data Curation Strategy"]
    Optimize --> FinalModel["Final Improved Model"]
```

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:7-35]()

## Workflow for Improving ML Performance

The recommended workflow for using cleanlab involves eight key steps:

1. **Preprocess data**: Prepare your training and test data for ML
2. **Check train/test setup**: Use cleanlab to detect fundamental problems like data leakage
3. **Train baseline model**: Fit an initial model on your noisy training data
4. **Find & fix test data issues**: Use the model to detect issues in test data, then manually review them
5. **Find training data issues**: Use cross-validation to detect issues in training data 
6. **Curate training data**: Apply automated techniques to clean your training data
7. **Train on curated data**: Train new models on the cleaned training data
8. **Advanced optimization**: Optionally, parameterize data edits for optimal cleaning

This workflow applies to any ML model and data modality, though examples typically focus on classification tasks.

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:14-23]()

## 1. Data Preprocessing and Setup Validation

Before applying cleanlab, you should perform standard preprocessing steps for your ML task. Once your data is in a suitable format, use Datalab to check for fundamental problems in your train/test setup:

```python
# After basic preprocessing of train and test data
full_df = pd.concat([preprocessed_train_data, preprocessed_test_data], axis=0)
features_df = full_df.drop(["label_column", "id_column"], axis=1)

lab = Datalab(data=full_df, label_name="label_column", task="classification")
lab.find_issues(features=features_df.to_numpy(), issue_types={"near_duplicate": {}, "non_iid": {}})
lab.report(show_summary_score=True, show_all_issues=True)
```

### Key Issues to Check:

- **Train/test leakage**: Exact duplicates between train and test sets that can lead to overestimated performance
- **Non-IID data**: Violations of the independent and identically distributed assumption that can affect model generalization

If issues are found, address them before proceeding to ensure a proper evaluation setup.

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:251-277]()

## 2. Baseline Model Training

Train an initial model on your (potentially noisy) training data:

```python
# Train a baseline model
model = YourPreferredModel()
model.fit(train_features, train_labels)
```

This baseline serves as a starting point for:
1. Finding issues in your test data
2. Providing a performance benchmark for comparison after data curation

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:403-406]()

## 3. Test Data Curation

Clean test data is crucial for reliable model evaluation. Use Datalab to find potential issues in your test data:

```python
# Get predictions for test data
test_pred_probs = model.predict_proba(test_features)

# Find issues in test data
test_lab = Datalab(data=df_test, label_name="label_column", task="classification")
test_lab.find_issues(features=test_features_array, pred_probs=test_pred_probs)
test_lab.report(show_summary_score=True, show_all_issues=True)

# Get detailed label issues for manual review
test_label_issues = test_lab.get_issues("label")
test_label_issues = test_label_issues[test_label_issues["is_label_issue"] == True].sort_values("label_score")
```

### Important: Manual Review of Test Issues

For test data, manual review of detected issues is strongly recommended rather than automated correction. Creating a high-quality test set enables faithful evaluation of model performance improvements.

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:435-472](), [docs/source/tutorials/improving_ml_performance.ipynb:480-485]()

## 4. Training Data Curation

After curating your test data, focus on improving your training data:

1. Generate out-of-sample predictions through cross-validation:

```python
from sklearn.model_selection import cross_val_predict

num_crossval_folds = 5
pred_probs = cross_val_predict(
    model,
    train_features,
    train_labels,
    cv=num_crossval_folds,
    method="predict_proba"
)
```

2. Use cleanlab to find issues in the training data:

```python
train_lab = Datalab(data=df_train, label_name="label_column", task="classification")
train_lab.find_issues(features=train_features_array, pred_probs=pred_probs)
train_lab.report(show_summary_score=True, show_all_issues=True)

# Get different types of issues
label_issues = train_lab.get_issues("label")
outliers = train_lab.get_issues("outlier")
near_duplicates = train_lab.get_issues("near_duplicate")
```

3. Apply automated cleaning to the training data:

```python
# Combine indices of all issues to remove
issues_to_remove = list(set(
    label_issues[label_issues["is_label_issue"] == True].index.tolist() + 
    outliers[outliers["is_outlier_issue"] == True].index.tolist() + 
    near_duplicates[near_duplicates["is_near_duplicate_issue"] == True].index.tolist()
))

# Create curated training dataset
df_train_curated = df_train.drop(issues_to_remove, axis=0).reset_index(drop=True)
train_features_curated = train_features.drop(issues_to_remove, axis=0).reset_index(drop=True)
train_labels_curated = train_labels.drop(issues_to_remove, axis=0).reset_index(drop=True)
```

Unlike test data, training data can be curated more aggressively using automated techniques since we'll evaluate the resulting model on clean test data.

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:545-561](), [docs/source/tutorials/improving_ml_performance.ipynb:588-603](), [docs/source/tutorials/improving_ml_performance.ipynb:638-650]()

## 5. Training Models on Curated Data

After curating your training data, train a new model on the cleaned dataset:

```python
# Train model on curated data
clean_model = YourPreferredModel()
clean_model.fit(train_features_curated, train_labels_curated)

# Evaluate on clean test data
clean_preds = clean_model.predict(test_features)
accuracy_clean = accuracy_score(test_labels, clean_preds)
```

Compare the performance of this model against your baseline to measure the improvement from data curation:

```python
# Baseline model evaluation
baseline_preds = model.predict(test_features)
accuracy_baseline = accuracy_score(test_labels, baseline_preds)

print(f"Baseline model accuracy: {accuracy_baseline:.2%}")
print(f"Curated data model accuracy: {accuracy_clean:.2%}")
print(f"Performance improvement: {accuracy_clean - accuracy_baseline:.2%}")
```

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:668-670](), [docs/source/tutorials/improving_ml_performance.ipynb:696-700]()

## 6. Advanced Optimization of Data Curation

For maximum performance gain, you can parameterize your data curation strategy and optimize these parameters:

```mermaid
flowchart LR
    subgraph "Parameterized Data Curation"
        ParamSpace["Parameter Space Definition"]
        ParamTuning["Parameter Tuning Loop"]
        Evaluation["Performance Evaluation"]
    end

    subgraph "Parameters"
        LabelThreshold["Label Issue Threshold"]
        OutlierThreshold["Outlier Threshold"]
        DuplicateThreshold["Near Duplicate Threshold"]
    end

    subgraph "cleanlab Components"
        Datalab["Datalab Issue Detection"]
        Filtering["Data Filtering Logic"]
        ModelTraining["Model Training"]
    end

    ParamSpace --> LabelThreshold
    ParamSpace --> OutlierThreshold
    ParamSpace --> DuplicateThreshold
    
    LabelThreshold --> Filtering
    OutlierThreshold --> Filtering
    DuplicateThreshold --> Filtering
    
    Datalab --> Filtering
    Filtering --> ModelTraining
    ModelTraining --> Evaluation
    Evaluation --> ParamTuning
    ParamTuning --> LabelThreshold
    ParamTuning --> OutlierThreshold
    ParamTuning --> DuplicateThreshold
```

Define parameters for how aggressively to curate different types of issues:

```python
curation_params = {
    "drop_label_issue": 0.5,  # Drop the top 50% of most severe label issues
    "drop_outlier": 0.5,      # Drop the top 50% of most severe outliers
    "drop_near_duplicate": 0.2 # Drop extra copies from 20% of near duplicate sets
}
```

Implement a function to apply curation based on these parameters:

```python
def edit_data(train_features, train_labels, label_issues, near_duplicates, outliers, 
              drop_label_issue, drop_near_duplicate, drop_outlier):
    # Calculate how many of each type to drop based on parameters
    num_label_issues_to_drop = int(len(label_issues) * drop_label_issue)
    num_outliers_to_drop = int(len(outliers) * drop_outlier)
    
    # Get indices to drop (implementation details omitted for brevity)
    indices_to_drop = [...]
    
    # Return filtered dataset
    return train_features.drop(indices_to_drop), train_labels.drop(indices_to_drop)
```

Use this function with hyperparameter optimization tools to find the optimal curation strategy:

```python
# Example using grid search (many other approaches possible)
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import make_scorer, accuracy_score

param_grid = {
    'drop_label_issue': [0.3, 0.5, 0.7, 0.9],
    'drop_outlier': [0.3, 0.5, 0.7, 0.9],
    'drop_near_duplicate': [0.1, 0.2, 0.3, 0.5]
}

# Optimization logic (simplified)
best_params = find_optimal_parameters(edit_data, param_grid, validation_data)
```

This advanced approach allows you to systematically identify the optimal data curation strategy for your specific dataset and model.

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:724-821]()

## Integration with CleanLearning

As an alternative to the manual workflow above, you can use cleanlab's `CleanLearning` class for a more streamlined approach:

```python
from cleanlab.classification import CleanLearning

# Wrap your model with CleanLearning
cl = CleanLearning(your_model)

# Fit model on noisy data (automatically handles issue detection and training)
cl.fit(X_train, y_train)

# Make predictions
predictions = cl.predict(X_test)
```

CleanLearning internally handles the process of identifying label issues, creating a clean dataset, and training a robust model. This simplifies the workflow at the cost of some customization flexibility.

Sources: [docs/source/tutorials/indepth_overview.ipynb:430-442]()

## Relationship with Other cleanlab Components

```mermaid
flowchart TD
    subgraph "ML Performance Improvement Workflow"
        direction LR
        Preprocess["1. Preprocess Data"]
        TestIssues["2. Find Test Data Issues"]
        TrainIssues["3. Find Training Data Issues"]
        Curate["4. Curate Data"]
        Train["5. Train Robust Model"]
    end
    
    subgraph "cleanlab Components"
        direction LR
        Datalab["Datalab"]
        CleanLearning["CleanLearning"]
        
        subgraph "Core Modules"
            Count["count"]
            Filter["filter"]
            Rank["rank"]
        end
        
        subgraph "Task-Specific Modules"
            Classification["classification"]
            Regression["regression"]
            TokenClassification["token_classification"]
            MultiLabel["multilabel_classification"]
            ObjectDetection["object_detection"]
        end
    end
    
    Preprocess --> TestIssues
    TestIssues --> TrainIssues
    TrainIssues --> Curate
    Curate --> Train
    
    Datalab -->|"Used for"| TestIssues
    Datalab -->|"Used for"| TrainIssues
    
    CleanLearning -->|"Alternative for"| Train
    CleanLearning -.->|"Can also find issues"| TrainIssues
    
    Count -.->|"Used by"| Datalab
    Filter -.->|"Used by"| Datalab
    Rank -.->|"Used by"| Datalab
    
    Count -.->|"Used by"| CleanLearning
    Filter -.->|"Used by"| CleanLearning
    Rank -.->|"Used by"| CleanLearning
    
    Classification -.->|"Implements"| CleanLearning
    
    Regression -->|"Similar approach for"| Curate
    TokenClassification -->|"Similar approach for"| Curate
    MultiLabel -->|"Similar approach for"| Curate
    ObjectDetection -->|"Similar approach for"| Curate
```

This workflow integrates with several other components in the cleanlab ecosystem:

| Component | Role in ML Performance Improvement | When to Use |
|-----------|-----------------------------------|-------------|
| **Datalab** | Comprehensive data auditing and issue detection | Main entry point for finding various data issues |
| **CleanLearning** | Streamlined robust model training | When you want a simplified workflow with less manual intervention |
| **Core Modules** (count, filter, rank) | Low-level algorithms for issue detection | For finer control or custom issue detection pipelines |
| **Task-Specific Modules** | Specialized implementations for different ML tasks | When working with specific data types (text, images, etc.) |

For more specific use cases:
- For token classification tasks, see [Token Classification](#4.3)
- For regression tasks, see [Regression](#4.2)
- For multi-label classification, see [Multi-Label Classification](#4.3)

Sources: [cleanlab/__init__.py:1-57](), [docs/source/tutorials/indepth_overview.ipynb:95-103]()

## Key Takeaways

1. **Reliable evaluation requires clean test data**: Manual review of test data issues is essential for trustworthy model comparisons.

2. **Training data can be more aggressively curated**: Automated techniques can be applied to training data, with the clean test set ensuring reliable evaluation.

3. **Balance manual review and automation**: As datasets grow larger, increase the degree of automation while maintaining manual review of critical subsets.

4. **Consider the full data curation pipeline**: Optimize your data curation strategy by parameterizing and tuning different cleaning approaches.

5. **Approach is model-agnostic**: This workflow applies to any ML model and data modality, though examples typically focus on classification.

Sources: [docs/source/tutorials/improving_ml_performance.ipynb:724-732](), [docs/source/tutorials/improving_ml_performance.ipynb:23-26]()

---

# Page: Data Issue Detection Workflow

# Data Issue Detection Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/datalab/datalab.py](cleanlab/datalab/datalab.py)
- [cleanlab/datalab/internal/data_issues.py](cleanlab/datalab/internal/data_issues.py)
- [cleanlab/datalab/internal/issue_manager/__init__.py](cleanlab/datalab/internal/issue_manager/__init__.py)
- [cleanlab/datalab/internal/issue_manager/identifier_column.py](cleanlab/datalab/internal/issue_manager/identifier_column.py)
- [cleanlab/datalab/internal/spurious_correlation.py](cleanlab/datalab/internal/spurious_correlation.py)
- [docs/source/cleanlab/datalab/guide/issue_type_description.rst](docs/source/cleanlab/datalab/guide/issue_type_description.rst)
- [docs/source/cleanlab/datalab/internal/issue_manager/index.rst](docs/source/cleanlab/datalab/internal/issue_manager/index.rst)
- [docs/source/tutorials/datalab/datalab_advanced.ipynb](docs/source/tutorials/datalab/datalab_advanced.ipynb)
- [docs/source/tutorials/datalab/datalab_quickstart.ipynb](docs/source/tutorials/datalab/datalab_quickstart.ipynb)
- [docs/source/tutorials/datalab/tabular.ipynb](docs/source/tutorials/datalab/tabular.ipynb)
- [docs/source/tutorials/datalab/text.ipynb](docs/source/tutorials/datalab/text.ipynb)
- [docs/source/tutorials/datalab/workflows.ipynb](docs/source/tutorials/datalab/workflows.ipynb)
- [docs/source/tutorials/multilabel_classification.ipynb](docs/source/tutorials/multilabel_classification.ipynb)
- [docs/source/tutorials/pred_probs_cross_val.rst](docs/source/tutorials/pred_probs_cross_val.rst)
- [docs/source/tutorials/regression.ipynb](docs/source/tutorials/regression.ipynb)
- [tests/datalab/issue_manager/test_identifier_column.py](tests/datalab/issue_manager/test_identifier_column.py)

</details>



This page describes the process of detecting various issues in datasets using the Datalab class in cleanlab. The workflow provides a systematic approach to identify potential problems in your data such as label errors, outliers, near duplicates, and other issues that may negatively impact machine learning model performance.

For information about improving ML performance using the detected issues, see [Improving ML Performance](#5.1).
For creating custom issue managers to detect specialized issues, see [Custom Issue Managers](#5.3).

## Core Workflow

The basic workflow for detecting data issues involves the following steps:

```mermaid
flowchart TD
    A["Dataset"] --> B["Initialize Datalab"]
    B --> C["find_issues()"]
    C --> D["Review Results via report(), get_issues(), get_issue_summary()"]
    D --> E["Take Action on Issues"]
    
    C -- "pred_probs" --> C1["Label Issues"]
    C -- "features/pred_probs" --> C2["Outliers"]
    C -- "features/knn_graph" --> C3["Near Duplicates"]
    C -- "features/knn_graph" --> C4["Non-IID Data"]
    C -- "pred_probs + features" --> C5["Underperforming Groups"]
```

Sources: 
- `cleanlab/datalab/datalab.py:165-178`
- `docs/source/tutorials/datalab/datalab_quickstart.ipynb:52-112`

### 1. Initialize Datalab

Create a `Datalab` object with your dataset, specifying the task type (classification, regression, multilabel) and the column containing labels:

```python
from cleanlab import Datalab

lab = Datalab(
    data=your_dataset,  # Can be a DataFrame, dictionary, Hugging Face Dataset, etc.
    label_name="column_name_of_labels",  # Name of the column containing labels
    task="classification"  # Default is "classification", can also be "regression" or "multilabel"
)
```

### 2. Find Issues

Call the `find_issues()` method with appropriate inputs to detect various types of issues:

```python
lab.find_issues(
    pred_probs=your_pred_probs,  # Out-of-sample predicted probabilities from a model
    features=your_features,      # Numeric feature representations of your data
    knn_graph=your_knn_graph     # Optional: pre-computed k-nearest neighbor graph
)
```

### 3. Review Results

Examine the detected issues using various methods:

```python
# Generate a comprehensive report of all issues
lab.report()

# Get a summary of all detected issues
summary = lab.get_issue_summary()

# Get detailed information about specific issues
label_issues = lab.get_issues("label")
```

### 4. Take Action

Address the detected issues based on your specific use case:
- Remove or relabel examples with label issues
- Handle or filter out outliers
- De-duplicate similar examples
- Address class imbalance
- Investigate underperforming groups

## Issue Detection Architecture

Datalab uses a modular architecture with specialized "issue managers" for different types of data problems.

```mermaid
flowchart TB
    User["User Code"] -->|"calls"| Datalab["Datalab.find_issues()"]
    Datalab -->|"creates"| IssueFinder["IssueFinder"]
    IssueFinder -->|"uses"| IssueFactory["IssueManagerFactory"]
    
    IssueFactory -->|"creates"| Label["LabelIssueManager"]
    IssueFactory -->|"creates"| Outlier["OutlierIssueManager"]
    IssueFactory -->|"creates"| NearDup["NearDuplicateIssueManager"]
    IssueFactory -->|"creates"| NonIID["NonIIDIssueManager"]
    IssueFactory -->|"creates"| ClassImb["ClassImbalanceIssueManager"]
    IssueFactory -->|"creates"| Underperf["UnderperformingGroupIssueManager"]
    IssueFactory -->|"creates"| DataVal["DataValuationIssueManager"]
    IssueFactory -->|"creates"| NullVal["NullIssueManager"]
    IssueFactory -->|"creates"| Identifier["IdentifierColumnIssueManager"]
    
    Label -->|"stores results in"| DataIssues["DataIssues"]
    Outlier -->|"stores results in"| DataIssues
    NearDup -->|"stores results in"| DataIssues
    NonIID -->|"stores results in"| DataIssues
    ClassImb -->|"stores results in"| DataIssues
    Underperf -->|"stores results in"| DataIssues
    DataVal -->|"stores results in"| DataIssues
    NullVal -->|"stores results in"| DataIssues
    Identifier -->|"stores results in"| DataIssues
    
    DataIssues -->|"accessed via"| GetIssues["Datalab.get_issues()"]
    DataIssues -->|"accessed via"| GetSummary["Datalab.get_issue_summary()"]
    DataIssues -->|"accessed via"| Report["Datalab.report()"]
```

Sources:
- `cleanlab/datalab/internal/issue_manager/__init__.py:1-11`
- `cleanlab/datalab/internal/data_issues.py:1-179`
- `cleanlab/datalab/datalab.py:354-368`

## Types of Issues and Required Inputs

Datalab can detect various issues depending on the inputs provided:

| Issue Type | Description | Required Inputs |
|------------|-------------|-----------------|
| Label Issue | Examples with potentially incorrect labels | `pred_probs` |
| Outlier | Examples that are very different from the rest of the dataset | `features` or `pred_probs` |
| Near Duplicate | Examples that are extremely similar to each other | `features` or `knn_graph` |
| Non-IID | Data that violates the IID assumption | `features` or `knn_graph` |
| Class Imbalance | Datasets with severe class imbalance | `labels` |
| Underperforming Group | Groups of examples where model predictions are poor | `pred_probs` and (`features` or `cluster_ids`) |
| Null | Examples with null/missing values | `features` |
| Data Valuation | Examples that contribute least to model performance | `features` or `knn_graph` |
| Identifier Column | Sequential numerical columns that are likely identifiers | `features` |
| Image-specific Issues | Issues in image datasets (blurry, dark, etc.) | `image_key` (specified at initialization) |
| Spurious Correlations | Image properties that correlate with labels unexpectedly | `image_key` (specified at initialization) |

Sources: 
- `docs/source/cleanlab/datalab/guide/issue_type_description.rst:4-637`
- `cleanlab/datalab/internal/issue_manager/identifier_column.py:1-123`
- `cleanlab/datalab/internal/spurious_correlation.py:1-114`

## Preparing Inputs for Issue Detection

### Out-of-Sample Predicted Probabilities

To detect label issues accurately, you need out-of-sample predicted probabilities for your dataset. These should be obtained via cross-validation:

```python
from sklearn.model_selection import cross_val_predict

# Get out-of-sample predicted probabilities
pred_probs = cross_val_predict(
    estimator=your_model,
    X=your_features,
    y=your_labels,
    cv=5,
    method="predict_proba"
)
```

Sources: 
- `docs/source/tutorials/pred_probs_cross_val.rst:1-61`
- `docs/source/tutorials/datalab/datalab_quickstart.ipynb:227-232`

### Feature Embeddings

Feature embeddings are numeric representations of your data. For structured data, this could be the raw feature matrix. For unstructured data like text or images, this would typically be embeddings from a model:

```python
# For text data, you might use a transformer to get embeddings
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('model_name')
features = model.encode(texts)
```

Sources: `docs/source/tutorials/datalab/text.ipynb:234-236`

### KNN Graph

For some issues, you can provide a pre-computed KNN graph for more control over how similarity is calculated:

```python
from sklearn.neighbors import NearestNeighbors

# Compute a KNN graph
nn = NearestNeighbors(n_neighbors=10)
nn.fit(your_features)
knn_graph = nn.kneighbors_graph(mode="distance")
```

Sources: `docs/source/tutorials/datalab/workflows.ipynb:77-141`

## Interpreting Results

### Understanding the Report

The `report()` method provides a high-level overview of all detected issues:

```python
lab.report()
```

### Issue Summary

The `get_issue_summary()` method returns a DataFrame with summary statistics for each issue type:

```python
summary = lab.get_issue_summary()
```

This summary includes:
- `issue_type`: The type of issue
- `score`: Quality score between 0-1 (lower = more severe issues)
- `num_issues`: Number of examples affected

### Detailed Issue Information

The `get_issues()` method returns detailed information about each example:

```python
# Get issues of a specific type
label_issues = lab.get_issues("label")

# Sort by severity (lower scores = more severe issues)
severe_issues = label_issues.sort_values("label_score")
```

For each issue type, the returned DataFrame includes:
- Boolean flags (`is_<issue_type>_issue`): Whether an example has this issue
- Quality scores (`<issue_type>_score`): 0-1 score, where lower values indicate more severe issues
- Issue-specific columns (e.g., `given_label`, `predicted_label` for label issues)

Sources: 
- `cleanlab/datalab/datalab.py:496-552`
- `docs/source/tutorials/datalab/datalab_quickstart.ipynb:624-684`

## Advanced Usage

### Specifying Issue Types

You can specify which issues to detect using the `issue_types` parameter:

```python
# Only check for label issues
lab.find_issues(
    pred_probs=your_pred_probs,
    issue_types={"label": {}}
)
```

### Custom Parameters

You can customize how issues are detected by providing parameters to each issue manager:

```python
# Custom threshold for identifying underperforming groups
lab.find_issues(
    pred_probs=your_pred_probs,
    features=your_features,
    issue_types={
        "underperforming_group": {
            "threshold": 0.75  # Custom threshold
        }
    }
)
```

Sources: `docs/source/tutorials/datalab/workflows.ipynb:479-509`

### Incremental Issue Detection

You can call `find_issues()` multiple times to incrementally detect different issues:

```python
# First find label issues
lab.find_issues(
    pred_probs=your_pred_probs,
    issue_types={"label": {}}
)

# Then find outliers
lab.find_issues(
    features=your_features,
    issue_types={"outlier": {}}
)
```

Sources: `docs/source/tutorials/datalab/datalab_advanced.ipynb:177-215`

## Example Workflows for Different Data Types

### Tabular Data

```python
# Load and process your data
X_processed = preprocess_features(your_tabular_data)
labels = your_labels

# Get out-of-sample predictions
model = YourModel()
pred_probs = cross_val_predict(model, X_processed, labels, cv=5, method="predict_proba")

# Find issues
lab = Datalab(data={"X": X_processed, "y": labels}, label_name="y")
lab.find_issues(pred_probs=pred_probs, features=X_processed)
```

Sources: `docs/source/tutorials/datalab/tabular.ipynb:229-297`

### Text Data

```python
# Extract embeddings from text
transformer = SentenceTransformer('model_name')
text_embeddings = transformer.encode(raw_texts)

# Get out-of-sample predictions
model = LogisticRegression()
pred_probs = cross_val_predict(model, text_embeddings, labels, method="predict_proba")

# Find issues
lab = Datalab(data={"texts": raw_texts, "labels": labels}, label_name="labels")
lab.find_issues(pred_probs=pred_probs, features=text_embeddings)
```

Sources: `docs/source/tutorials/datalab/text.ipynb:289-307`

### Multilabel Classification

For multilabel classification (where each example can belong to multiple classes):

```python
from cleanlab import Datalab

# Initialize Datalab with multilabel task type
lab = Datalab(data=your_dataset, label_name='label', task='multilabel')

# Find issues
lab.find_issues(pred_probs=your_multilabel_pred_probs, features=your_features)
```

Sources: `docs/source/tutorials/multilabel_classification.ipynb:25-35`

### Regression

For regression tasks:

```python
from cleanlab import Datalab

# Initialize Datalab with regression task type
lab = Datalab(dataset, label_name='label', task='regression')

# Find issues (predictions are numeric values, not probabilities)
lab.find_issues(pred_probs=predictions, features=features)
```

Sources: `docs/source/tutorials/regression.ipynb:58-68`

## Conclusion

The Data Issue Detection Workflow in cleanlab provides a comprehensive framework for identifying various issues in your datasets. By following this workflow, you can improve data quality and ultimately enhance machine learning model performance.

The workflow is flexible and can be customized to suit different data types, issue detection requirements, and computational constraints. Whether you're working with tabular data, text, images, or other data types, Datalab can help you identify potential problems before they impact your models.

Sources:
- `cleanlab/datalab/datalab.py:58-636`
- `docs/source/tutorials/datalab/datalab_quickstart.ipynb:7-23`

---

# Page: Custom Issue Managers

# Custom Issue Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/datalab/internal/issue_finder.py](cleanlab/datalab/internal/issue_finder.py)
- [cleanlab/datalab/internal/issue_manager/data_valuation.py](cleanlab/datalab/internal/issue_manager/data_valuation.py)
- [cleanlab/datalab/internal/issue_manager/duplicate.py](cleanlab/datalab/internal/issue_manager/duplicate.py)
- [cleanlab/datalab/internal/issue_manager/knn_graph_helpers.py](cleanlab/datalab/internal/issue_manager/knn_graph_helpers.py)
- [cleanlab/datalab/internal/issue_manager/noniid.py](cleanlab/datalab/internal/issue_manager/noniid.py)
- [cleanlab/datalab/internal/issue_manager/outlier.py](cleanlab/datalab/internal/issue_manager/outlier.py)
- [cleanlab/datalab/internal/issue_manager/underperforming_group.py](cleanlab/datalab/internal/issue_manager/underperforming_group.py)
- [cleanlab/datalab/internal/issue_manager_factory.py](cleanlab/datalab/internal/issue_manager_factory.py)
- [tests/datalab/issue_manager/test_data_valuation.py](tests/datalab/issue_manager/test_data_valuation.py)
- [tests/datalab/issue_manager/test_knn_graph_helpers.py](tests/datalab/issue_manager/test_knn_graph_helpers.py)
- [tests/datalab/issue_manager/test_outlier.py](tests/datalab/issue_manager/test_outlier.py)
- [tests/datalab/test_data_issues.py](tests/datalab/test_data_issues.py)
- [tests/datalab/test_factory.py](tests/datalab/test_factory.py)
- [tests/datalab/test_issue_finder.py](tests/datalab/test_issue_finder.py)
- [tests/datalab/test_issue_manager.py](tests/datalab/test_issue_manager.py)

</details>



This guide explains how to create and register your own custom issue managers in Cleanlab. Issue managers are components that detect specific types of data issues, like outliers, label issues, or near-duplicates. While Cleanlab provides several built-in issue managers, you may need to implement custom issue detection logic for specific use cases.

This page covers the architecture of issue managers, how to create custom ones, and how to register them so they can be used with the Datalab API. For information about the general data issue detection workflow, see [Data Issue Detection Workflow](#5.2).

## Issue Manager Architecture

Issue managers in Cleanlab are designed around a factory pattern that makes it easy to extend the system with new types of issue detection.

### Architecture Overview

```mermaid
classDiagram
    class IssueManager {
        +issue_name: str
        +description: str
        +find_issues()**
        +collect_info()**
        +make_summary()
        +report()
    }
    
    class OutlierIssueManager {
        +issue_name = "outlier"
        +find_issues()
        +collect_info()
    }
    
    class LabelIssueManager {
        +issue_name = "label" 
        +find_issues()
        +collect_info()
    }
    
    class CustomIssueManager {
        +issue_name = "custom_issue"
        +find_issues()
        +collect_info()
    }
    
    class IssueFinder {
        +find_issues()
        +get_available_issue_types()
    }
    
    class _IssueManagerFactory {
        +from_str()
        +from_list()
    }
    
    class register {
        <<function>>
    }
    
    IssueManager <|-- OutlierIssueManager
    IssueManager <|-- LabelIssueManager
    IssueManager <|-- CustomIssueManager
    
    IssueFinder --> _IssueManagerFactory : uses
    _IssueManagerFactory --> IssueManager : creates
    register --> _IssueManagerFactory : updates registry
```

Sources:
[cleanlab/datalab/internal/issue_manager_factory.py:130-151]()
[cleanlab/datalab/internal/issue_finder.py:210-244]()

### How Issue Managers Work

The issue manager system operates as follows:

1. `IssueFinder` determines which issue types to detect based on available data and user configuration
2. `_IssueManagerFactory` creates the appropriate issue manager instances
3. Each issue manager's `find_issues()` method is called to detect issues
4. Results are collected into a `DataIssues` object and made available to the user

```mermaid
sequenceDiagram
    participant User
    participant Datalab
    participant IssueFinder
    participant Factory as _IssueManagerFactory
    participant IssueManager
    
    User->>Datalab: find_issues(pred_probs, features, issue_types)
    activate Datalab
    Datalab->>IssueFinder: find_issues(...)
    activate IssueFinder
    
    IssueFinder->>IssueFinder: get_available_issue_types()
    IssueFinder->>Factory: from_list(issue_types, task)
    activate Factory
    Factory-->>IssueFinder: issue_manager_factories
    deactivate Factory
    
    loop For each issue_manager
        IssueFinder->>IssueManager: find_issues(**args)
        activate IssueManager
        IssueManager-->>IssueFinder: issues detected
        deactivate IssueManager
        IssueFinder->>IssueFinder: collect_statistics()
        IssueFinder->>IssueFinder: collect_issues_from_issue_manager()
    end
    
    IssueFinder-->>Datalab: issues collected
    deactivate IssueFinder
    Datalab-->>User: data_issues
    deactivate Datalab
```

Sources:
[cleanlab/datalab/internal/issue_finder.py:246-334]()

## Creating a Custom Issue Manager

To create a custom issue manager, you need to:

1. Subclass the base `IssueManager` class
2. Define a unique `issue_name` and `description` 
3. Implement the `find_issues()` method
4. Implement the `collect_info()` method

### Basic Structure

Here's the basic structure of a custom issue manager:

```mermaid
classDiagram
    class IssueManager {
        +issue_name: str
        +description: str
        +find_issues()**
        +collect_info()**
        +make_summary()
        +report()
    }
    
    class MyCustomIssueManager {
        +issue_name = "my_custom_issue"
        +description = "Description of the issue"
        +find_issues()
        +collect_info()
    }
    
    IssueManager <|-- MyCustomIssueManager
```

Sources:
[cleanlab/datalab/internal/issue_manager_factory.py:154-226]()

### Required Implementation

#### 1. Define Class Variables

Every issue manager must define:

- `issue_name`: A unique string identifier for the issue type
- `description`: A description of what the issue type represents

#### 2. Implement `find_issues()` Method

The `find_issues()` method should:

- Accept the necessary input data (features, pred_probs, etc.)
- Implement your custom issue detection logic
- Store results in `self.issues` as a pandas DataFrame with at least:
  - `is_{issue_name}_issue`: Boolean column indicating if an example has this issue
  - `{issue_name}_score`: Float column with issue scores (0-1, where 1 is good)
- Set `self.summary` using `self.make_summary()`
- Set `self.info` using `self.collect_info()`

#### 3. Implement `collect_info()` Method

The `collect_info()` method should:

- Gather additional information about detected issues
- Return a dictionary with metadata about the issues

### Example Implementation

Let's look at the structure of a typical issue manager by reviewing the `NearDuplicateIssueManager`:

Sources:
[cleanlab/datalab/internal/issue_manager/duplicate.py:35-243]()

Key components:
- Class variables defining the issue type
- Constructor that sets parameters
- `find_issues()` method that runs the detection logic  
- Helper methods for the specific detection algorithm
- `collect_info()` method that gathers metadata

## Registering Custom Issue Managers

Once you've created your custom issue manager, you need to register it so Datalab can use it.

### Registration Process

```mermaid
flowchart TD
    A["Create custom issue manager class"] --> B["Decorate with @register"]
    B --> C["Specify ML task (optional)"]
    C --> D["Use with Datalab.find_issues()"]
    
    subgraph "Registration Details"
        E["REGISTRY (dictionary)"] --> F["Maps tasks to issue types"]
        F --> G["Maps issue types to issue manager classes"]
    end
```

Sources:
[cleanlab/datalab/internal/issue_manager_factory.py:154-226]()
[tests/datalab/test_factory.py:40-117]()

### Using the Register Decorator

There are two ways to register your custom issue manager:

1. Using the decorator syntax:

```python
@register
class MyIssueManager(IssueManager):
    issue_name = "my_issue"
    # implementation
```

2. Calling the register function:

```python
class MyIssueManager(IssueManager):
    issue_name = "my_issue"
    # implementation

register(MyIssueManager, task="classification")
```

By default, issue managers are registered for the classification task. To register for a different task, specify the task parameter.

### Tasks and Issue Types

When registering custom issue managers, you can specify which ML task they apply to:

| Task | String Value | Description |
|------|-------------|-------------|
| Classification | "classification" | Single-label classification |
| Regression | "regression" | Regression tasks |
| Multilabel | "multilabel" | Multi-label classification |

Sources:
[cleanlab/datalab/internal/issue_manager_factory.py:61-88]()

## Advanced Features for Custom Issue Managers

### Input Requirements

Issue managers need different inputs depending on what they detect. The `IssueFinder` class handles determining which issue managers can run based on available inputs:

```mermaid
flowchart TD
    A["IssueFinder.get_available_issue_types()"] --> B{"Determine required inputs"}
    B -->|"Classification"| C["_resolve_required_args_for_classification()"]
    B -->|"Regression"| D["_resolve_required_args_for_regression()"]
    B -->|"Multilabel"| E["_resolve_required_args_for_multilabel()"]
    
    C --> F["issue_types_copy = Filter issues that\ncan run with available inputs"]
    D --> F
    E --> F
    
    F --> G["Return available issue types"]
```

Sources:
[cleanlab/datalab/internal/issue_finder.py:87-176]()
[cleanlab/datalab/internal/issue_finder.py:410-503]()

Each issue type specifies what inputs it requires:

```python
_CLASSIFICATION_ARGS_DICT = {
    "label": ["pred_probs", "features"],
    "outlier": ["pred_probs", "features", "knn_graph"],
    "near_duplicate": ["features", "knn_graph"],
    # ...
}
```

For your custom issue manager, determine which inputs it needs and design it to work with those inputs.

### Working with KNN Graphs

Many issue managers work with k-nearest neighbor (KNN) graphs. Cleanlab provides helpers for handling KNN graphs:

```mermaid
flowchart TD
    A["set_knn_graph()"] --> B{"KNN graph provided?"}
    B -->|"Yes"| C["Use provided graph"]
    B -->|"No"| D{"Graph in statistics?"}
    D -->|"Yes"| E{"Sufficient neighbors?"}
    E -->|"Yes"| F["Use existing graph"]
    E -->|"No"| G["Create new graph"]
    D -->|"No"| G
    
    G --> H["Return graph, metric, and KNN object"]
    F --> H
    C --> H
```

Sources:
[cleanlab/datalab/internal/issue_manager/knn_graph_helpers.py:48-69]()

## Example: Creating a Custom Issue Manager

Let's walk through an example of creating a custom issue manager that detects examples that have a specific pattern in their features.

### 1. Define your issue manager class

```python
from cleanlab.datalab.internal.issue_manager import IssueManager
from cleanlab.datalab.internal.issue_manager_factory import register
import numpy as np
import pandas as pd

@register
class PatternIssueManager(IssueManager):
    """Detects examples with a specific pattern in their features."""
    
    issue_name = "pattern"
    description = "Examples that match a specific pattern in their features."
    
    def __init__(self, datalab, pattern_threshold=0.8, **_):
        super().__init__(datalab)
        self.pattern_threshold = pattern_threshold
        
    def find_issues(self, features, **kwargs):
        # Implement your pattern detection logic
        # For example, detect if any feature values are above a threshold
        if features is None:
            raise ValueError("Features must be provided for pattern detection")
            
        # Example logic: flag examples where max feature value exceeds threshold
        max_values = np.max(features, axis=1)
        is_pattern = max_values > self.pattern_threshold
        
        # Compute scores (1.0 is good, 0.0 is bad)
        scores = 1.0 - (max_values - self.pattern_threshold) / (1.0 - self.pattern_threshold)
        scores = np.clip(scores, 0.0, 1.0)
        
        # Create issues DataFrame
        self.issues = pd.DataFrame({
            f"is_{self.issue_name}_issue": is_pattern,
            self.issue_score_key: scores
        })
        
        # Create summary
        self.summary = self.make_summary(score=scores.mean())
        
        # Collect additional info
        self.info = self.collect_info(max_values=max_values)
        
    def collect_info(self, max_values):
        return {
            "pattern_threshold": self.pattern_threshold,
            "num_pattern_issues": int(np.sum(self.issues[f"is_{self.issue_name}_issue"])),
            "average_pattern_score": float(self.issues[self.issue_score_key].mean()),
            "max_feature_values": max_values.tolist(),
        }
```

### 2. Use your custom issue manager

```python
from cleanlab import Datalab
import numpy as np

# Create sample data
X = np.random.rand(100, 5)
y = np.random.randint(0, 2, size=100)

# Some examples with pattern
X[10:15, 0] = 0.9  # These will be flagged as issues

# Create Datalab instance
lab = Datalab(data={"X": X, "y": y}, label_name="y")

# Find issues including your custom pattern issue type
lab.find_issues(
    features=X,
    issue_types={"pattern": {"pattern_threshold": 0.85}}
)

# Access the results
pattern_issues = lab.get_issues("pattern")
print(f"Found {pattern_issues['is_pattern_issue'].sum()} pattern issues")
```

## Best Practices

1. **Clear Issue Definition**: Define a clear and specific issue type that doesn't overlap with existing ones.

2. **Robust Implementation**: Handle edge cases and missing inputs gracefully.

3. **Informative Description**: Provide a clear description of what the issue type represents.

4. **Consistent Scoring**: Ensure scores are in the range 0-1, where 1 means "no issue" and 0 means "severe issue".

5. **Comprehensive Information**: Include helpful metadata in the `collect_info()` method.

6. **Efficient Computation**: For large datasets, optimize computations where possible.

7. **Documentation**: Document your issue manager's purpose, required inputs, and how to interpret its results.

## Conclusion

Creating custom issue managers extends Cleanlab's data issue detection capabilities to meet your specific needs. By understanding the architecture and following the patterns established by built-in issue managers, you can implement robust and reliable issue detection for custom scenarios.

Remember that issue managers are part of a larger data quality improvement workflow. Once issues are detected, you can use other Cleanlab tools to clean your data and improve your models.

Sources:
[cleanlab/datalab/internal/issue_manager_factory.py:154-226]()
[cleanlab/datalab/internal/issue_finder.py:210-334]()

---

# Page: ML Framework Integration

# ML Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mypy.ini](.mypy.ini)
- [cleanlab/models/README.md](cleanlab/models/README.md)
- [docs/source/cleanlab/models/index.rst](docs/source/cleanlab/models/index.rst)
- [tests/test_frameworks.py](tests/test_frameworks.py)
- [tests/test_model_pytorch_cnn.py](tests/test_model_pytorch_cnn.py)

</details>



This page explains how cleanlab integrates with popular machine learning frameworks to provide data-centric AI capabilities. Cleanlab is designed to work with various ML frameworks through wrapper classes and interfaces that make models from these frameworks compatible with cleanlab's algorithms.

For detailed guidance on specific frameworks, see [TensorFlow and Keras](#6.1), [PyTorch](#6.2), and [Scikit-learn](#6.3).

## Overview

Cleanlab provides integration with machine learning frameworks to enable label issue detection, dataset health assessment, and robust training across various model types. The integration architecture follows a consistent pattern across frameworks to maintain compatibility with cleanlab's core algorithms.

```mermaid
flowchart TD
    subgraph "cleanlab"
        CL["CleanLearning"] --> |uses| LP["Label Issue Detection Algorithms"]
        DL["Datalab"] --> |uses| QS["Quality Scoring"]
    end
    
    subgraph "ML Frameworks"
        SK["scikit-learn"] --> |native compatibility| CL
        TF["TensorFlow/Keras"] --> |via wrapper| KW["KerasWrapperModel/\nKerasWrapperSequential"]
        PT["PyTorch"] --> |via skorch| SK["scikit-learn Compatible Interface"]
    end
    
    KW --> |implements| SKI["scikit-learn Interface"]
    SKI --> CL
```

Cleanlab is designed to work with any model that follows the scikit-learn interface (with `fit()`, `predict()`, and `predict_proba()` methods). For frameworks that don't natively follow this interface, cleanlab provides wrapper classes that implement the necessary methods.

Sources: [tests/test_frameworks.py:18-46](), [cleanlab/models/README.md:1-10]()

## Framework Compatibility Architecture

The following diagram shows how cleanlab's model integration architecture works with different ML frameworks:

```mermaid
flowchart LR
    subgraph "Your ML Model"
        TFM["TensorFlow Model"]
        PTM["PyTorch Model"]
        SKM["scikit-learn Model"]
    end
    
    subgraph "Wrapper Layer"
        KW["KerasWrapperSequential/\nKerasWrapperModel"]
        SK["skorch.NeuralNet"]
        NC["No Wrapper Needed"]
    end
    
    subgraph "cleanlab Interface"
        SLI["scikit-learn Interface\n- fit(X, y)\n- predict(X)\n- predict_proba(X)"]
    end
    
    subgraph "cleanlab Functionality"
        CL["CleanLearning"]
        PP["Cross-Validated\nPrediction Probabilities"]
        LID["Label Issue Detection"]
        RT["Robust Training"]
    end
    
    TFM --> KW
    PTM --> SK
    SKM --> NC
    
    KW --> SLI
    SK --> SLI
    NC --> SLI
    
    SLI --> CL
    CL --> PP
    PP --> LID
    LID --> RT
```

The wrapper layer ensures that models from different frameworks implement the scikit-learn interface that cleanlab expects, allowing seamless integration with cleanlab's data-centric AI capabilities.

Sources: [tests/test_frameworks.py:118-298](), [tests/test_model_pytorch_cnn.py:24-108]()

## scikit-learn Integration

Cleanlab is designed to work natively with scikit-learn models without requiring additional wrappers. Any scikit-learn estimator that implements the standard interface (`fit()`, `predict()`, and `predict_proba()`) can be used directly with cleanlab.

### Example Usage

```python
from sklearn.ensemble import RandomForestClassifier
from cleanlab.classification import CleanLearning

# Initialize a scikit-learn model
model = RandomForestClassifier(n_estimators=100, random_state=1)

# Wrap the model with CleanLearning
cl = CleanLearning(model)

# Train the model while automatically identifying and handling label issues
cl.fit(X_train, y_train)

# Make predictions
predictions = cl.predict(X_test)
```

Cleanlab can also work with scikit-learn's Pipeline and GridSearchCV, allowing for preprocessing steps and hyperparameter tuning.

Sources: [tests/test_frameworks.py:240-298]()

## TensorFlow and Keras Integration

Cleanlab provides two wrapper classes for TensorFlow/Keras models:

1. `KerasWrapperSequential`: For sequential models built with `tf.keras.Sequential`
2. `KerasWrapperModel`: For functional models built with `tf.keras.Model`

These wrappers implement the scikit-learn interface required by cleanlab.

### Architecture

```mermaid
classDiagram
    class BaseEstimator {
        +fit(X, y)
        +predict(X)
        +predict_proba(X)
    }
    
    class KerasWrapperBase {
        +fit(X, y, **kwargs)
        +predict(X)
        +predict_proba(X)
        +summary()
    }
    
    class KerasWrapperSequential {
        -sequential_model
        +fit(X, y, **kwargs)
        +predict(X)
        +predict_proba(X)
    }
    
    class KerasWrapperModel {
        -model_fn
        -model_kwargs
        +fit(X, y, **kwargs)
        +predict(X)
        +predict_proba(X)
    }
    
    BaseEstimator <|-- KerasWrapperBase
    KerasWrapperBase <|-- KerasWrapperSequential
    KerasWrapperBase <|-- KerasWrapperModel
```

### Sequential API Example

```python
from tensorflow import keras
from cleanlab.models.keras import KerasWrapperSequential
from cleanlab.classification import CleanLearning

# Create a sequential model
model = KerasWrapperSequential([
    keras.layers.Dense(128, input_shape=[num_features], activation="relu"),
    keras.layers.Dense(num_classes)
])

# Wrap the model with CleanLearning
cl = CleanLearning(model)

# Train the model while automatically handling label issues
cl.fit(X_train, y_train)
```

### Functional API Example

```python
from tensorflow import keras
from cleanlab.models.keras import KerasWrapperModel
from cleanlab.classification import CleanLearning

# Define model creation function
def make_model(num_features, num_classes):
    inputs = keras.Input(shape=(num_features,))
    x = keras.layers.Dense(128, activation="relu")(inputs)
    outputs = keras.layers.Dense(num_classes)(x)
    model = keras.Model(inputs=inputs, outputs=outputs)
    return model

# Create wrapped model
model = KerasWrapperModel(
    make_model, 
    model_kwargs={"num_features": num_features, "num_classes": num_classes}
)

# Wrap with CleanLearning
cl = CleanLearning(model)
cl.fit(X_train, y_train)
```

### TensorFlow Dataset Support

The Keras wrappers also support training with TensorFlow Datasets:

```python
dataset_tf = tf.data.Dataset.from_tensor_slices((X, y)).batch(32)
model = KerasWrapperSequential([...])
cl = CleanLearning(model)
cl.fit(dataset_tf, y)
```

Sources: [tests/test_frameworks.py:118-215](), [tests/test_frameworks.py:240-298]()

## PyTorch Integration

Cleanlab integrates with PyTorch through the `skorch` library, which wraps PyTorch models in a scikit-learn compatible interface.

### Architecture

```mermaid
flowchart TD
    subgraph "PyTorch Model"
        PM["torch.nn.Module"]
    end
    
    subgraph "skorch Wrapper"
        SW["skorch.NeuralNet"]
    end
    
    subgraph "cleanlab"
        CL["CleanLearning"]
    end
    
    PM --> SW
    SW --> |scikit-learn compatible interface| CL
```

### Example Usage

```python
import torch
import skorch
from cleanlab.classification import CleanLearning

# Define PyTorch model
class TorchNetwork(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = torch.nn.Sequential(
            torch.nn.Linear(num_features, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, num_classes)
        )
        
    def forward(self, X):
        return self.layers(X)

# Create skorch wrapper
net = skorch.NeuralNet(
    TorchNetwork, 
    criterion=torch.nn.CrossEntropyLoss,
    optimizer=torch.optim.Adam
)

# Wrap with CleanLearning
cl = CleanLearning(net)
cl.fit(X_train, y_train)
```

### PyTorch Dataset Support

The skorch wrapper also supports training with PyTorch Datasets:

```python
dataset = torch.utils.data.TensorDataset(
    torch.from_numpy(X).float(), 
    torch.from_numpy(y)
)
net = skorch.NeuralNet(TorchNetwork, criterion=torch.nn.CrossEntropyLoss)
cl = CleanLearning(net)
cl.fit(dataset, y)
```

Sources: [tests/test_frameworks.py:301-359](), [tests/test_model_pytorch_cnn.py:1-109]()

## Best Practices

When integrating cleanlab with ML frameworks, consider the following best practices:

1. **Model Checkpointing**: Set up model checkpointing when working with deep learning models to save the best model during training.

2. **Learning Rate Schedule**: For neural networks, consider using a learning rate schedule to improve convergence.

3. **Cross-validation Strategy**: cleanlab uses cross-validation to obtain out-of-sample predictions. Ensure your model can train efficiently with multiple folds.

4. **GPU Memory Management**: For large models, manage GPU memory carefully, as cross-validation might increase memory requirements.

5. **Handling Rare Classes**: Add appropriate handling for rare classes to prevent issues with cross-validation.

6. **Preprocessing Pipeline**: Include preprocessing steps in your pipeline to ensure consistent data transformation.

## Summary

Cleanlab provides integration with major ML frameworks through a consistent interface:

| Framework | Integration Method | Required Interface | Example Class |
|-----------|-------------------|-------------------|---------------|
| scikit-learn | Native compatibility | `fit()`, `predict()`, `predict_proba()` | Any scikit-learn estimator |
| TensorFlow/Keras | Wrapper classes | Sequential or Functional API | `KerasWrapperSequential`, `KerasWrapperModel` |
| PyTorch | skorch wrapper | `torch.nn.Module` | `skorch.NeuralNet` |

This integration architecture allows cleanlab to work with models from different frameworks while maintaining a consistent interface for data-centric AI functionalities like label issue detection, dataset health assessment, and robust training.

Sources: [tests/test_frameworks.py:1-359](). [cleanlab/models/README.md:1-10]()

---

# Page: TensorFlow and Keras

# TensorFlow and Keras

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mypy.ini](.mypy.ini)
- [cleanlab/models/README.md](cleanlab/models/README.md)
- [docs/source/cleanlab/models/index.rst](docs/source/cleanlab/models/index.rst)
- [tests/test_frameworks.py](tests/test_frameworks.py)
- [tests/test_model_pytorch_cnn.py](tests/test_model_pytorch_cnn.py)

</details>



## Purpose and Scope

This page documents how to integrate TensorFlow and Keras models with cleanlab. The integration allows you to use TensorFlow-based neural networks with cleanlab's data-centric AI workflows for identifying and handling label issues in your datasets. For integration with PyTorch, see [PyTorch](#6.2).

## Overview

Cleanlab provides wrapper classes that make TensorFlow/Keras models compatible with both the cleanlab API and scikit-learn's estimator interface. This enables you to use powerful deep learning models within cleanlab's data quality improvement pipelines.

```mermaid
graph TD
    subgraph "TensorFlow/Keras Models"
        Sequential["Keras Sequential API"]
        Functional["Keras Functional API"]
    end
    
    subgraph "Cleanlab Wrappers"
        KWS["KerasWrapperSequential"]
        KWM["KerasWrapperModel"]
    end
    
    subgraph "Cleanlab Usage"
        CL["CleanLearning"]
        Pipeline["sklearn Pipeline"]
        GridSearch["sklearn GridSearchCV"]
    end
    
    Sequential --> KWS
    Functional --> KWM
    
    KWS --> CL
    KWM --> CL
    
    KWS --> Pipeline
    KWM --> Pipeline
    
    KWS --> GridSearch
    KWM --> GridSearch
```

Sources: [tests/test_frameworks.py:46-47](). [cleanlab/models/README.md:8-9]()

## Keras Wrapper Classes

Cleanlab provides two wrapper classes for Keras models:

1. **KerasWrapperSequential**: Wraps Keras Sequential models
2. **KerasWrapperModel**: Wraps Keras Functional API models

Both wrappers implement the scikit-learn estimator interface, providing standard methods like `fit()`, `predict()`, and `predict_proba()`.

```mermaid
classDiagram
    class BaseEstimator {
        +fit(X, y)
        +predict(X)
        +predict_proba(X)
        +score(X, y)
    }
    
    class KerasWrapperSequential {
        +__init__(layers)
        +fit(X, y, epochs, batch_size, ...)
        +predict(X)
        +predict_proba(X)
        +summary()
    }
    
    class KerasWrapperModel {
        +__init__(model_fn, model_kwargs)
        +fit(X, y, epochs, batch_size, ...)
        +predict(X)
        +predict_proba(X)
        +summary()
    }
    
    BaseEstimator <|-- KerasWrapperSequential
    BaseEstimator <|-- KerasWrapperModel
```

Sources: [tests/test_frameworks.py:46-47](), [tests/test_frameworks.py:131-138](), [tests/test_frameworks.py:180-190]()

### KerasWrapperSequential

This wrapper is used for Keras models built with the Sequential API:

```python
model = KerasWrapperSequential([
    tf.keras.layers.Dense(hidden_units, input_shape=[num_features], activation="relu"),
    tf.keras.layers.Dense(num_classes),
])
```

Sources: [tests/test_frameworks.py:131-138]()

### KerasWrapperModel

This wrapper is used for Keras models built with the Functional API:

```python
def make_model(num_features, num_classes):
    inputs = tf.keras.Input(shape=(num_features,))
    x = tf.keras.layers.Dense(hidden_units, activation="relu")(inputs)
    outputs = tf.keras.layers.Dense(num_classes)(x)
    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="test_model")
    return model

model = KerasWrapperModel(
    make_model,
    model_kwargs={"num_features": num_features, "num_classes": num_classes},
)
```

Sources: [tests/test_frameworks.py:180-190]()

## Using with CleanLearning

You can use wrapped Keras models with cleanlab's `CleanLearning` to train robust models on datasets with potentially noisy labels:

```mermaid
sequenceDiagram
    participant User
    participant CL as CleanLearning
    participant KW as KerasWrapper
    participant TF as TensorFlow
    
    User->>KW: Create wrapped model
    User->>CL: Initialize with model
    User->>CL: fit(X, y)
    CL->>KW: Cross-validate predictions
    KW->>TF: Train models
    KW-->>CL: Return predictions
    CL->>CL: Identify label issues
    CL->>KW: Train final model on clean data
    CL-->>User: Return trained model
    User->>CL: predict(X)
    CL->>KW: Get predictions
    KW->>TF: Run model inference
    KW-->>CL: Return predictions
    CL-->>User: Return clean predictions
```

Example code:

```python
# Create a wrapped Keras model
model = KerasWrapperSequential([
    tf.keras.layers.Dense(128, input_shape=[num_features], activation="relu"),
    tf.keras.layers.Dense(num_classes),
])

# Use with CleanLearning
cl = CleanLearning(model)
cl.fit(X, y, clf_kwargs={"epochs": 10}, clf_final_kwargs={"epochs": 15})

# Make predictions
predictions = cl.predict(X_test)
```

Sources: [tests/test_frameworks.py:149-157](), [tests/test_frameworks.py:203-215]()

## Input Format Support

The Keras wrappers support multiple input formats:

1. **NumPy arrays**: Basic input format like any scikit-learn model
2. **TensorFlow Datasets**: For efficient data loading and preprocessing

This allows flexibility in how you provide data to the model:

```python
# Using NumPy arrays
model.fit(X, y, epochs=10)

# Using TensorFlow Datasets
dataset_tf = tf.data.Dataset.from_tensor_slices((X, y)).batch(32)
model.fit(dataset_tf, y, epochs=10)
```

Sources: [tests/test_frameworks.py:120-127](), [tests/test_frameworks.py:161-215]()

## Scikit-learn Integration

The Keras wrappers are fully compatible with scikit-learn's ecosystem:

### Pipeline Integration

You can include Keras models in scikit-learn pipelines:

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

pipeline = Pipeline([
    ("scale", StandardScaler()),
    ("net", keras_wrapped_model)
])

pipeline.fit(X, y)
predictions = pipeline.predict(X_test)
```

Sources: [tests/test_frameworks.py:240-251](), [tests/test_frameworks.py:283-285]()

### Hyperparameter Tuning

You can use GridSearchCV or other scikit-learn parameter tuning tools:

```python
from sklearn.model_selection import GridSearchCV

params = {"batch_size": [32, 64], "epochs": [2, 3]}
gs = GridSearchCV(
    keras_wrapped_model, 
    params, 
    cv=3, 
    scoring="accuracy"
)
gs.fit(X, y)
```

Sources: [tests/test_frameworks.py:263-267](), [tests/test_frameworks.py:293-297]()

## Special Considerations

### Shuffling Data

When using TensorFlow Datasets, you can control how data is shuffled during training:

- Full buffer shuffling: `dataset_tf.shuffle(buffer_size=len(X))`
- Limited buffer shuffling (for large datasets): `dataset_tf.shuffle(buffer_size=N)` where N < len(X)
- No shuffling: Use the dataset directly

Sources: [tests/test_frameworks.py:120-127]()

### Rare Labels

The integration handles datasets with rare labels gracefully. Special care is taken in the implementation to ensure models work properly even when some classes have very few examples.

Sources: [tests/test_frameworks.py:222-236]()

### Batch Size

You can control the batch size for model training, which affects both performance and memory usage:

```python
model.fit(X, y, batch_size=32, epochs=10)
```

For TensorFlow Datasets, the batch size is set when creating the dataset:

```python
dataset_tf = tf.data.Dataset.from_tensor_slices((X, y)).batch(batch_size)
```

Sources: [tests/test_frameworks.py:118-127]()

## Installation Requirements

To use the TensorFlow/Keras integration, you must first install TensorFlow, which is not included as a default dependency of cleanlab:

```bash
pip install tensorflow
```

Sources: [cleanlab/models/README.md:8-10]()

---

# Page: PyTorch

# PyTorch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mypy.ini](.mypy.ini)
- [cleanlab/models/README.md](cleanlab/models/README.md)
- [docs/source/cleanlab/models/index.rst](docs/source/cleanlab/models/index.rst)
- [tests/test_frameworks.py](tests/test_frameworks.py)
- [tests/test_model_pytorch_cnn.py](tests/test_model_pytorch_cnn.py)

</details>



This document explains how to use cleanlab with PyTorch models. Unlike TensorFlow/Keras integration (see [TensorFlow and Keras](#6.1)), cleanlab does not provide a direct wrapper for PyTorch models. Instead, it leverages [skorch](https://skorch.readthedocs.io/), a scikit-learn compatible neural network library that wraps PyTorch models, to enable seamless integration.

## Overview of PyTorch Integration

cleanlab's integration with PyTorch works by using skorch as a bridge between PyTorch and scikit-learn's API. This allows PyTorch models to be used with cleanlab's `CleanLearning` class and other functionality.

```mermaid
graph TD
    A["PyTorch Model"] -->|"Wrapped by"| B["skorch.NeuralNet"]
    B -->|"Compatible with"| C["scikit-learn API"]
    C -->|"Used by"| D["cleanlab.classification.CleanLearning"]
    D -->|"Identifies"| E["Label Issues in Data"]
    D -->|"Trains"| F["Robust Models"]
```

Sources: [tests/test_frameworks.py:300-336]()

## Integration Workflow

The typical workflow for using PyTorch models with cleanlab involves:

1. Defining a PyTorch model
2. Wrapping it with skorch
3. Using the wrapped model with cleanlab's `CleanLearning`

```mermaid
sequenceDiagram
    participant U as "User"
    participant P as "PyTorch Model"
    participant S as "skorch.NeuralNet"
    participant C as "CleanLearning"
    participant D as "Dataset"
    
    U->>P: Define PyTorch model class
    U->>S: Wrap model with skorch
    U->>C: Initialize with skorch model
    U->>D: Prepare dataset
    C->>S: Fit model to get out-of-sample predictions
    S->>P: Train PyTorch model
    C->>C: Identify label issues
    C->>S: Train final model on clean data
    S->>P: Train final PyTorch model
    U->>C: Get predictions or pred_probs
```

Sources: [tests/test_frameworks.py:300-336]()

## Setting Up a PyTorch Model for cleanlab

Here's the basic pattern for using a PyTorch model with cleanlab:

1. **Define a PyTorch Model**: Create a standard PyTorch model by subclassing `torch.nn.Module`
2. **Wrap with skorch**: Use `skorch.NeuralNet` to make it scikit-learn compatible
3. **Use with CleanLearning**: Pass the skorch-wrapped model to `CleanLearning`

### Example Configuration

```python
import torch
import skorch
from cleanlab.classification import CleanLearning

# Step 1: Define PyTorch model
class TorchNetwork(torch.nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super().__init__()
        self.layers = torch.nn.Sequential(
            torch.nn.Linear(input_dim, hidden_dim),
            torch.nn.ReLU(),
            torch.nn.Linear(hidden_dim, output_dim)
        )

    def forward(self, X):
        return self.layers(X)

# Step 2: Wrap with skorch
skorch_config = {"criterion": torch.nn.CrossEntropyLoss, "optimizer": torch.optim.Adam}
model = skorch.NeuralNet(TorchNetwork, **skorch_config)

# Step 3: Use with CleanLearning
cl = CleanLearning(model)
cl.fit(X_train, y_train)
```

Sources: [tests/test_frameworks.py:302-333]()

## Working with PyTorch Datasets

PyTorch's data handling can be used with cleanlab through skorch. This includes PyTorch's `Dataset` and `DataLoader` classes.

### Using PyTorch Datasets

```python
import torch
from torch.utils.data import TensorDataset, DataLoader

# Create a PyTorch dataset
dataset = TensorDataset(
    torch.from_numpy(X).float(),
    torch.from_numpy(y)
)

# Use with CleanLearning
cl = CleanLearning(model)
cl.fit(dataset, y)
```

Sources: [tests/test_frameworks.py:302-304]()

## Complete Example

This example shows the full workflow for using PyTorch with cleanlab to identify label issues and train a robust model:

```python
import torch
import skorch
import numpy as np
from cleanlab.classification import CleanLearning

# Prepare data
X = ...  # Your feature data
y = ...  # Your labels (potentially with errors)

# Create PyTorch dataset
dataset = torch.utils.data.TensorDataset(
    torch.from_numpy(X).float(), 
    torch.from_numpy(y)
)

# Define PyTorch model
class TorchNetwork(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = torch.nn.Sequential(
            torch.nn.Linear(X.shape[1], 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, len(np.unique(y)))
        )

    def forward(self, X):
        return self.layers(X)

# Wrap with skorch
net = skorch.NeuralNet(
    TorchNetwork,
    criterion=torch.nn.CrossEntropyLoss,
    optimizer=torch.optim.Adam
)

# Use CleanLearning
cl = CleanLearning(net)
cl.fit(
    dataset, 
    y,
    clf_kwargs={"epochs": 30},  # Arguments for training model to find label issues
    clf_final_kwargs={"epochs": 60}  # Arguments for final model training
)

# Get label issues
label_issues = cl.label_issues_df[cl.label_issues_df["is_label_issue"]]

# Make predictions with robust model
predictions = cl.predict(dataset)
```

Sources: [tests/test_frameworks.py:302-333]()

## Experimental MNIST Model

cleanlab includes an experimental PyTorch CNN implementation specifically for the MNIST dataset, which can be used as a reference for implementing more complex PyTorch models:

```python
from cleanlab.experimental.mnist_pytorch import CNN

# Create the CNN model (it's already configured for MNIST)
cnn = CNN(epochs=10, log_interval=None)

# Use with your data
cnn.fit(train_idx, train_labels)

# Get predictions
pred = cnn.predict(test_idx)

# Get predicted probabilities
pred_probs = cnn.predict_proba(test_idx)
```

Sources: [tests/test_model_pytorch_cnn.py:37-45](), [tests/test_model_pytorch_cnn.py:89-108]()

## Best Practices and Considerations

When using PyTorch with cleanlab, consider the following best practices:

1. **Seed for Reproducibility**: Set random seeds for PyTorch, NumPy, and Python's random module to ensure reproducible results:
   ```python
   import random
   import numpy as np
   import torch
   
   seed = 42
   random.seed(seed)
   np.random.seed(seed)
   torch.manual_seed(seed)
   torch.cuda.manual_seed_all(seed)
   torch.backends.cudnn.deterministic = True
   torch.backends.cudnn.benchmark = False
   ```

2. **Model Complexity**: When searching for label issues, simpler models often perform better as they're less likely to overfit to noisy labels.

3. **Training Epochs**: Use fewer epochs for the initial model that identifies label issues, and more epochs for the final model that trains on clean data.

4. **Cross-Validation**: cleanlab uses cross-validation internally to get out-of-sample predictions for finding label issues. Consider the computational cost when working with large models.

Sources: [tests/test_frameworks.py:101-110]()

## Limitations

Unlike the Keras wrappers provided by cleanlab, there is no direct PyTorch wrapper. This means:

1. You must use skorch as an intermediary, which might add some overhead.
2. Some PyTorch-specific features may need additional configuration to work with the skorch wrapper.
3. You're responsible for ensuring proper tensor types and shapes when preparing your data.

Sources: [cleanlab/models/README.md:1-10]()

## PyTorch Integration Architecture

The following diagram shows how PyTorch models integrate with the overall cleanlab architecture:

```mermaid
graph TD
    subgraph "cleanlab System"
        CL["CleanLearning"]
        CF["Core Functionality"]
        
        subgraph "Integration Layer"
            SK["skorch"]
            PTCNN["experimental.mnist_pytorch.CNN"]
        end
    end
    
    subgraph "PyTorch Ecosystem"
        PT["PyTorch Models"]
        PTD["PyTorch Datasets"]
        PTDL["PyTorch DataLoaders"]
    end
    
    PT -->|"Wrapped by"| SK
    PTD -->|"Compatible with"| SK
    PTDL -->|"Can be used with"| SK
    
    SK -->|"Used by"| CL
    PTCNN -->|"Direct use"| CL
    
    CL -->|"Uses"| CF
```

Sources: [tests/test_frameworks.py:300-336](), [tests/test_model_pytorch_cnn.py:1-109]()

---

# Page: Scikit-learn

# Scikit-learn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanlab/classification.py](cleanlab/classification.py)
- [tests/test_classification.py](tests/test_classification.py)
- [tests/test_model_pytorch_cnn.py](tests/test_model_pytorch_cnn.py)

</details>



This document explains how cleanlab integrates with scikit-learn models and follows the scikit-learn API conventions. It details how to use scikit-learn classifiers with cleanlab to identify and fix label issues in your datasets.

## Overview of Integration

cleanlab is designed to work natively with scikit-learn compatible models. The core component that facilitates this integration is the `CleanLearning` class, which wraps scikit-learn estimators to enable learning with noisy labels.

```mermaid
graph TD
    subgraph "cleanlab"
        CL["CleanLearning"]
        Filter["filter.find_label_issues"]
        Count["count module"]
        Rank["rank module"]
    end
    
    subgraph "scikit-learn"
        SKAPI["sklearn Estimator API"]
        Models["sklearn Models
        LogisticRegression, 
        RandomForest, SVC, etc."]
    end
    
    CL -->|"wraps"| SKAPI
    Models -->|"implements"| SKAPI
    CL -->|"uses"| Filter
    CL -->|"uses"| Count
    CL -->|"uses"| Rank
    
    User -->|"1. provides"| Models
    User -->|"2. initializes"| CL
    User -->|"3. calls fit() and predict()"| CL
```

Sources: [cleanlab/classification.py:155-157](cleanlab/classification.py:155-157), [cleanlab/classification.py:19-42](cleanlab/classification.py:19-42)

## Required scikit-learn Interface

For a model to be compatible with cleanlab, it must adhere to the scikit-learn estimator API, which requires implementing four key methods:

```mermaid
classDiagram
    class SKLearnEstimator {
        +fit(X, y, sample_weight=None)
        +predict_proba(X)
        +predict(X)
        +score(X, y, sample_weight=None)
    }
    
    class CleanLearning {
        -clf: SKLearnEstimator
        +fit(X, labels, ...)
        +predict(X)
        +predict_proba(X)
        +score(X, y, sample_weight=None)
        +find_label_issues(X, labels, ...)
        +get_label_issues()
    }
    
    CleanLearning *-- SKLearnEstimator: wraps
```

cleanlab's `CleanLearning` performs the following validation checks when initializing with a classifier:

1. Checks for the presence of `fit()` method
2. Checks for the presence of `predict_proba()` method 
3. Checks for the presence of `predict()` method

Sources: [cleanlab/classification.py:24-41](cleanlab/classification.py:24-41), [cleanlab/classification.py:250-256](cleanlab/classification.py:250-256)

## Default Classifier

If no classifier is provided when initializing `CleanLearning`, it defaults to using scikit-learn's `LogisticRegression` with the `lbfgs` solver:

```python
# Default classifier initialization
if clf is None:
    # Use logistic regression if no classifier is provided.
    clf = LogReg(solver="lbfgs")
    self._default_clf = True
```

Sources: [cleanlab/classification.py:243-247](cleanlab/classification.py:243-247)

## Workflow with sklearn Models

The typical workflow when using cleanlab with scikit-learn models follows these steps:

```mermaid
flowchart TD
    A[User provides data X, noisy labels y] --> B["Initialize CleanLearning with
    sklearn estimator"]
    B --> C["CleanLearning.fit(X, y)"]
    
    subgraph "Inside fit()"
        C --> D["1. Run cross-validation to get
        out-of-sample predictions"]
        D --> E["2. Find label issues
        using predicted probabilities"]
        E --> F["3. Remove examples with label issues"]
        F --> G["4. Train final model on cleaned data"]
    end
    
    G --> H["Use model.predict() or model.predict_proba()
    on new data"]
```

Sources: [cleanlab/classification.py:281-603](cleanlab/classification.py:281-603)

## Sample Usage Patterns

Here's a basic example of using cleanlab with a scikit-learn model:

```python
from cleanlab.classification import CleanLearning
from sklearn.linear_model import LogisticRegression

# Initialize with a scikit-learn model
cl = CleanLearning(clf=LogisticRegression())

# Train on potentially noisy data
cl.fit(X_train, labels_with_errors)

# Make predictions as if you had trained on clean data
predictions = cl.predict(X_test)

# Get label quality scores and issues
label_issues = cl.get_label_issues()
```

Sources: [cleanlab/classification.py:57-62](cleanlab/classification.py:57-62)

## Sample Weight Support

cleanlab leverages the `sample_weight` parameter in scikit-learn's `fit()` method to properly weight examples during training after removing label issues. This helps account for the class imbalance that may result from removing examples with label issues:

1. cleanlab checks if the provided sklearn model supports `sample_weight`
2. If supported, it assigns weights inversely proportional to the estimated noise in each class
3. These weights help preserve the original class distribution even after removing noisy examples

```python
# Example of sample weight computation in CleanLearning
sample_weight_auto = np.ones(np.shape(labels_cleaned))
for k in range(self.num_classes):
    # Compute weight as inverse of estimated noise rate
    sample_weight_k = 1.0 / max(
        self.noise_matrix[k][k], 1e-3
    )  # clip sample weights
    sample_weight_auto[labels_cleaned == k] = sample_weight_k
```

Sources: [cleanlab/classification.py:541-553](cleanlab/classification.py:541-553)

## Cross-Validation Process

When identifying label issues, cleanlab uses cross-validation to obtain out-of-sample predictions for every example in the dataset:

```mermaid
flowchart TD
    A["User data (X, noisy_labels)"] --> B["Split data into K folds"]
    
    subgraph "Cross-Validation"
        B --> C["For each fold i=1...K"]
        C --> D["Train model on all folds except i"]
        D --> E["Get predictions for fold i"]
    end
    
    E --> F["Combine all predictions to get pred_probs for every example"]
    F --> G["Use pred_probs to identify label issues"]
    G --> H["Train final model on data with label issues removed"]
```

The cross-validation logic is implemented in the `estimate_cv_predicted_probabilities` function, which is called within `CleanLearning.find_label_issues()`.

Sources: [cleanlab/classification.py:797-806](cleanlab/classification.py:797-806), [cleanlab/classification.py:864-874](cleanlab/classification.py:864-874)

## Integrating with Custom Model Wrappers

If your model is not sklearn-compatible by default, you have several options:

1. Use adapter libraries like `skorch` for PyTorch models or `SciKeras` for Keras models
2. Create your own wrapper by inheriting from `sklearn.base.BaseEstimator`

Here's a template for creating a custom scikit-learn compatible wrapper:

```python
from sklearn.base import BaseEstimator

class YourModel(BaseEstimator):
    def __init__(self, ):
        # Initialize your model
        pass
    
    def fit(self, X, y, sample_weight=None):
        # Train your model
        pass
    
    def predict(self, X):
        # Return class predictions
        pass
    
    def predict_proba(self, X):
        # Return class probabilities
        pass
    
    def score(self, X, y, sample_weight=None):
        # Return performance metric
        pass
```

Sources: [cleanlab/classification.py:73-88](cleanlab/classification.py:73-88)

## Advanced Integration: Hyperparameter Tuning

cleanlab's `CleanLearning` class can be used as an estimator in scikit-learn's hyperparameter tuning tools like `GridSearchCV`:

```python
from sklearn.model_selection import GridSearchCV
from cleanlab.classification import CleanLearning
from sklearn.linear_model import LogisticRegression

# Define hyperparameter grid
param_grid = {
    "find_label_issues_kwargs": [
        {"filter_by": "prune_by_noise_rate"},
        {"filter_by": "prune_by_class"},
        # other options...
    ],
    "converge_latent_estimates": [True, False],
}

# Create base estimator
clf = LogisticRegression(random_state=0, solver="lbfgs")

# Grid search
cv = GridSearchCV(
    estimator=CleanLearning(clf),
    param_grid=param_grid,
    cv=3,
)

# Fit the grid search
cv.fit(X_train, y_train)
```

Sources: [tests/test_classification.py:780-802](tests/test_classification.py:780-802)

## Providing Validation Data

For models that support early stopping or validation-based hyperparameter tuning, cleanlab allows passing validation data during cross-validation:

```python
from cleanlab.classification import CleanLearning

# Define validation function
def validation_func(X_val, y_val):
    return {"X_val": X_val, "y_val": y_val}

# Create custom model that uses validation data
class ModelWithValidation:
    def fit(self, X, y, X_val=None, y_val=None):
        # Use X_val, y_val for early stopping
        pass
    # Other required methods...

# Initialize CleanLearning with validation
cl = CleanLearning(clf=ModelWithValidation())
cl.fit(X_train, y_train, validation_func=validation_func)
```

Sources: [cleanlab/classification.py:403-419](cleanlab/classification.py:403-419), [tests/test_classification.py:345-356](tests/test_classification.py:345-356)

## Finding Label Issues

The `find_label_issues` method within `CleanLearning` provides a convenient way to identify label issues in your dataset:

```python
from cleanlab.classification import CleanLearning
from sklearn.linear_model import LogisticRegression

# Initialize
cl = CleanLearning(clf=LogisticRegression())

# Find label issues
label_issues_df = cl.find_label_issues(X_train, labels)

# The returned DataFrame contains:
# - is_label_issue: boolean mask indicating problematic labels
# - label_quality: numeric score measuring label quality
# - given_label: the original label
# - predicted_label: the model's prediction
```

The resulting DataFrame can be used directly in the `fit` method to train a model on the cleaned data.

Sources: [cleanlab/classification.py:696-968](cleanlab/classification.py:696-968)

## Comparison to Direct sklearn Usage

Here's a comparison of the traditional scikit-learn workflow versus using cleanlab:

| Traditional sklearn | cleanlab with sklearn |
|---------------------|----------------------|
| `model = LogisticRegression()` | `model = CleanLearning(clf=LogisticRegression())` |
| `model.fit(X_train, y_train)` | `model.fit(X_train, y_train)` |
| `model.predict(X_test)` | `model.predict(X_test)` |
| Only learns from noisy labels | Identifies and removes label issues before learning |
| No access to label quality | Provides label quality scores and issue identification |
| Standard training process | Cross-validation + cleaned data training |

cleanlab extends the typical scikit-learn workflow while maintaining the same API, making it a drop-in enhancement for sklearn-based pipelines.

Sources: [cleanlab/classification.py:155-603](cleanlab/classification.py:155-603)

## Limitations and Considerations

When using scikit-learn models with cleanlab, keep in mind:

1. The classifier must implement the required methods (`fit`, `predict_proba`, `predict`, `score`)
2. For optimal performance, the model should be properly regularized to avoid overfitting
3. Using sample weights requires the model to support the `sample_weight` parameter in `fit()`
4. Cross-validation requires sufficient examples from each class (minimum determined by `cv_n_folds`)

Sources: [cleanlab/classification.py:778-783](cleanlab/classification.py:778-783)

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [docs/README.md](docs/README.md)
- [docs/source/_static/.gitkeep](docs/source/_static/.gitkeep)
- [docs/source/tutorials/.gitignore](docs/source/tutorials/.gitignore)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the cleanlab library. It covers setting up a development environment, workflow practices, testing, documentation, and the release process. For users looking to integrate cleanlab into their projects, please refer to the Overview page instead.

## Setting Up a Development Environment

### Virtual Environment Setup

While not required, we recommend using a virtual environment for development:

```bash
python3 -m venv ./ENV  # create a new virtual environment
source ./ENV/bin/activate  # activate the environment
```

You only need to create the virtual environment once, but you will need to activate it every time you start a new shell.

### Installing Dependencies

1. Clone the repository and navigate to the root directory

2. Install development requirements:
```bash
pip install -r requirements-dev.txt
```

3. Install cleanlab as an editable package:
```bash
pip install -e .
```

For Apple Silicon Macs: Replace `tensorflow` in requirements-dev.txt with: `tensorflow-macos==2.9.2` and `tensorflow-metal==0.5.1`

### Handling Optional Dependencies

Cleanlab uses a modular dependency approach. Optional dependencies are grouped in the `setup.py` file:

```python
DATALAB_REQUIRE = [
    "datasets>=2.7.0",
]

IMAGE_REQUIRE = DATALAB_REQUIRE + ["cleanvision>=0.3.6"]

EXTRAS_REQUIRE = {
    "datalab": DATALAB_REQUIRE,
    "image": IMAGE_REQUIRE,
    "all": ["matplotlib>=3.5.1"],
}
```

To install cleanlab with optional dependencies:
```bash
pip install -e ".[datalab]"  # Install with datalab dependencies
pip install -e ".[image]"    # Install with image dependencies
pip install -e ".[all]"      # Install all optional dependencies
```

When designing classes that rely on optional dependencies, use lazy importing to avoid forcing users to install dependencies they don't need.

Sources: [DEVELOPMENT.md:5-40](), [setup.py:24-37]()

## Development Workflow

```mermaid
flowchart TD
    subgraph "Initial Setup"
        Clone["Clone Repository"] --> VirtualEnv["Create Virtual Environment"]
        VirtualEnv --> InstallDev["Install Dev Requirements"]
        InstallDev --> InstallEditable["Install Cleanlab Editable"]
        InstallEditable --> PreCommit["Install Pre-commit Hooks"]
    end

    subgraph "Development Cycle"
        CreateBranch["Create Feature Branch"] --> WriteCode["Write Code"]
        WriteCode --> RunTests["Run Local Tests"]
        RunTests --> FixIssues["Fix Issues"]
        FixIssues --> TypeCheck["Run Type Checking"]
        TypeCheck --> FormatCode["Format Code"]
        FormatCode --> Commit["Commit Changes"]
        Commit --> Push["Push to GitHub"]
        Push --> CreatePR["Create Pull Request"]
        CreatePR --> CIChecks["CI Checks Run"]
        CIChecks --> PRReview["Pull Request Review"]
        PRReview --> MergePR["Merge to Master"]
    end

    InstallEditable --> CreateBranch
```

Sources: [DEVELOPMENT.md:196-224](), [.github/workflows/ci.yml:1-100]()

### Code Style

Cleanlab follows the [Black](https://black.readthedocs.io/) code style. Your code will be automatically formatted if you install pre-commit hooks:

```bash
pre-commit install
```

Code style guidelines:
- Line length: maximum 100 characters
- No wildcard imports (i.e., `from module import *`)
- Follow PEP-8 coding style
- EditorConfig is used for consistent editor settings

### Pre-commit Hooks

The pre-commit framework automatically checks code style when you make a commit. Hooks include:
- Black formatting
- Import sorting
- Trailing whitespace removal
- End-of-file fixing

Sources: [DEVELOPMENT.md:196-224]()

## Testing Framework

```mermaid
flowchart LR
    subgraph "Testing System"
        direction TB
        UnitTests["Unit Tests"] --> IntegrationTests["Integration Tests"]
        IntegrationTests --> CrossPlatformTests["Cross-Platform Tests"]
    end

    subgraph "Test Commands"
        direction TB
        RunAll["pytest"] --> RunSpecific["pytest -k <filter>"]
        RunSpecific --> RunVerbose["pytest --verbose"]
        RunVerbose --> RunCoverage["pytest --cov=cleanlab/"]
    end

    subgraph "CI Testing Matrix"
        direction TB
        OS["Operating Systems
        - Ubuntu
        - macOS
        - Windows"] --> PythonVersions["Python Versions
        - 3.8
        - 3.9
        - 3.10
        - 3.11"]
        PythonVersions --> Dependencies["Dependency Checks
        - With extras
        - Without extras
        - Min versions"]
    end

    TestData["Test Data
    (from assets repo)"] --> UnitTests
```

### Running Tests

Before running tests, download the test data:
```bash
git clone https://github.com/cleanlab/assets.git
mv assets/cleanlab_test_data ./tests/datalab/data
```

Common test commands:
```bash
pytest                                      # Run all tests
pytest -k <filename or filter expression>   # Run specific tests
pytest --verbose                            # Run with verbose output
pytest --cov=cleanlab/ --cov-config .coveragerc --cov-report=html  # Run with coverage
```

### Continuous Integration

The CI system automatically runs tests on multiple operating systems and Python versions when you create a pull request. It tests:
- All supported Python versions (3.8-3.11)
- All major operating systems (Linux, macOS, Windows)
- Both with and without optional dependencies
- Minimum compatible versions of dependencies

### Type Checking

Cleanlab uses mypy for type checking:
```bash
mypy --install-types --non-interactive cleanlab
```

Sources: [DEVELOPMENT.md:125-177](), [.github/workflows/ci.yml:8-100]()

## Documentation System

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        DocStrings["Docstrings
        - NumPy Style
        - Function/Class Documentation"] --> SourceFiles["Source Files"]
        TutorialNotebooks["Tutorial Notebooks
        - Jupyter Notebooks
        - In docs/source/tutorials/"] --> DocFiles["Documentation Files"]
        RST["RST Files
        - API References
        - Guides"] --> DocFiles
    end

    subgraph "Build Process"
        sphinx["sphinx-build
        (Local Testing)"] --> sphinxMulti["sphinx-multiversion
        (Version-Specific Docs)"]
        sphinxMulti --> GHPages["GitHub Pages Workflow"]
    end

    DocFiles --> sphinx
    SourceFiles --> sphinx
    sphinx --> LocalDocs["Local Documentation"]
    GHPages --> PublishedDocs["Published Documentation
    docs.cleanlab.ai"]
```

### Documentation Style

Cleanlab uses [NumPy style](https://numpydoc.readthedocs.io/en/latest/format.html#docstring-standard) docstrings. Key guidelines:

- **Referring to cleanlab**: Use "cleanlab" without special formatting
- **Cross-referencing**: Use proper cross-references for functions/classes/methods
- **Variable names**: Use backticks for variable names: `` `pred_probs` ``
- **Math**: Use `:math:` directive for inline math or `.. math::` for blocks
- **Shapes**: Specify array shapes in the description, not in the type
- **Optional arguments**: Indicate with `, optional` in the type

### Building Documentation Locally

1. Install documentation requirements:
```bash
pip install -r docs/requirements.txt
```

2. Install Pandoc and wget

3. Build the docs:
```bash
sphinx-build docs/source cleanlab-docs
```

For full multi-version documentation:
```bash
sphinx-multiversion docs/source cleanlab-docs -D smv_branch_whitelist=YOUR_BRANCH_NAME -D smv_tag_whitelist=None
```

4. View the docs by opening `cleanlab-docs/index.html` in your browser

### Adding Documentation for New Modules

When adding a new module, follow this checklist:
1. Add docstrings and purpose description at the top of the file
2. Import the module in main `__init__.py`
3. Create detailed unit tests
4. Add the module to docs index pages
5. Create a QuickStart notebook
6. Create an examples notebook

Sources: [DEVELOPMENT.md:225-334](), [docs/README.md:23-213]()

## Adding New Modules

When adding new functionality to cleanlab in a separate module, follow this comprehensive checklist:

```mermaid
flowchart TD
    Docs["Add Module Documentation
    - Module purpose comment
    - Function docstrings"] --> Import["Import Module in __init__.py"]
    Import --> Tests["Create Unit Tests
    (tests/test_module.py)"]
    Tests --> DocsIndex["Add to Docs Index Pages
    (docs/source/index.rst)"]
    DocsIndex --> CreateRST["Create .rst File in
    docs/source/cleanlab/"]
    CreateRST --> QuickStart["Create QuickStart Tutorial
    (docs/source/tutorials)"]
    QuickStart --> Examples["Create Examples Notebook
    (in examples repo)"]
```

For contributing new issue types to Datalab, refer to the [Creating Your Own Issues Manager](https://docs.cleanlab.ai/master/cleanlab/datalab/guide/custom_issue_manager.html) guide.

Sources: [DEVELOPMENT.md:225-247]()

## Continuous Integration Pipeline

Cleanlab uses GitHub Actions for continuous integration. The main CI workflow runs:

- Tests on multiple OS and Python version combinations
- Compatibility tests with minimum dependency versions
- Type checking with mypy
- Code formatting checks with Black
- Import style checks with flake8
- Notebook linting

```mermaid
flowchart TD
    Push["Push to Repository"] --> |"Triggers"| GHActions["GitHub Actions"]
    
    subgraph "CI Pipeline"
        direction TB
        TestMatrix["Test Matrix
        - All OS
        - All Python Versions"] --> NoExtras["Test Without Extras
        and Min Dependencies"]
        NoExtras --> TypeCheck["Type Checking
        (mypy)"]
        TypeCheck --> Formatting["Code Formatting
        (Black)"]
        Formatting --> Flake8["Import Checks
        (flake8)"]
        Flake8 --> NBLint["Notebook Linting"]
    end
    
    GHActions --> CI["CI Pipeline"]
    CI --> |"Success/Failure"| Status["Status Report"]
```

Sources: [.github/workflows/ci.yml:1-109]()

## Release Process

The release process is automated using GitHub Actions. When a release is published on GitHub, the following workflows are triggered:

1. Documentation is built and deployed to docs.cleanlab.ai
2. A new release is created on PyPI with the same version number

```mermaid
flowchart TD
    VersionBump["1. Bump Version in
    cleanlab/version.py"] --> CreateRelease["2. Create GitHub Release
    with tag vX.Y.Z"]
    CreateRelease --> |"Triggers"| ReleaseWorkflow["Release Workflow"]
    
    subgraph "Automated Release Process"
        direction TB
        BuildDist["Build Distribution"] --> TestPyPI["Upload to Test PyPI"]
        TestPyPI --> TestInstall["Test Installation"]
        TestInstall --> PyPI["Upload to PyPI"]
        
        BuildDocs["Build Documentation"] --> DeployDocs["Deploy to docs.cleanlab.ai"]
    end
    
    ReleaseWorkflow --> BuildDist
    ReleaseWorkflow --> BuildDocs
```

### Version Numbering

Version numbers are stored in `cleanlab/version.py` and follow semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Incompatible API changes
- MINOR: Backward-compatible functionality
- PATCH: Backward-compatible bug fixes

### Creating a Release

1. Create a PR to bump the version in `cleanlab/version.py`
2. After merging, create a new release on GitHub:
   - Tag version should match the version in `cleanlab/version.py` (e.g., v2.6.1)
   - Target the master branch
   - Add release notes
3. Publishing the release will trigger the automated release workflow

Sources: [DEVELOPMENT.md:335-414]()

## Links

- For detailed information on documentation style and guidelines, see [Documentation System](#7.3)
- For information on the testing framework and how to run tests, see [Testing Framework](#7.2)
- For detailed release process information, see [Release Process](#7.4)

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [docs/README.md](docs/README.md)
- [docs/source/_static/.gitkeep](docs/source/_static/.gitkeep)
- [docs/source/tutorials/.gitignore](docs/source/tutorials/.gitignore)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)

</details>



This document provides instructions on how to set up a development environment for contributing to the cleanlab repository. It covers the tools and dependencies needed, the setup process, and development workflows for testing, code formatting, and type checking. For information about the testing framework itself, refer to [Testing Framework](#7.2), and for documentation system details, see [Documentation System](#7.3).

## Prerequisites

Before setting up your development environment, ensure you have the following installed:
- Python 3.8 or newer
- Git
- Pandoc (for building documentation)

## Development Environment Setup

```mermaid
flowchart TB
    subgraph "Setup Process"
        A["Clone Repository"] --> B["Create Virtual Environment"]
        B --> C["Install Development Dependencies"]
        C --> D["Install cleanlab in Editable Mode"]
        D --> E["Set Up Pre-commit Hook (Optional)"]
    end
    
    subgraph "Tools"
        F["Python (3.8+)"]
        G["Git"]
        H["Virtual Environment<br>(venv, virtualenv, etc.)"]
        I["Pre-commit"]
        J["Black (Code Formatter)"]
        K["Mypy (Type Checker)"]
    end
    
    B -.-> H
    C -.-> I
    C -.-> J
    C -.-> K
    E -.-> I
```

Sources: [DEVELOPMENT.md:6-26](), [DEVELOPMENT.md:27-41]()

### Clone the Repository

First, clone the cleanlab repository:

```bash
git clone https://github.com/cleanlab/cleanlab.git
cd cleanlab
```

### Setting up a Virtual Environment

While not required, it's recommended to work within a virtual environment. There are several tools available:
- [venv](https://docs.python.org/3/library/venv.html) (built into Python 3)
- [virtualenv](https://virtualenv.pypa.io/)
- [pipenv](https://pipenv.pypa.io/)

To create and activate a virtual environment using venv:

```bash
python3 -m venv ./ENV
source ./ENV/bin/activate  # On Windows: .\ENV\Scripts\activate
```

Sources: [DEVELOPMENT.md:6-26]()

### Installing Dependencies

1. Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

2. Install cleanlab as an editable package:

```bash
pip install -e .
```

For Macs with Apple silicon, replace `tensorflow` in requirements-dev.txt with: 
- `tensorflow-macos==2.9.2`
- `tensorflow-metal==0.5.1`

Sources: [DEVELOPMENT.md:27-41](), [requirements-dev.txt:1-20]()

### Test Data Setup

For running tests, you'll need to download the test data:

```bash
git clone https://github.com/cleanlab/assets.git
mv assets/cleanlab_test_data ./tests/datalab/data
```

Sources: [DEVELOPMENT.md:128-133](), [.github/workflows/ci.yml:27-30]()

## Development Workflow

```mermaid
flowchart LR
    subgraph "Development Cycle"
        direction LR
        A["Code Changes"] --> B["Run Tests"]
        B --> C["Type Check"]
        C --> D["Format Code"]
        D --> E["Commit Changes"]
        E --> A
    end
    
    subgraph "Testing Commands"
        F["pytest (Run All Tests)"]
        G["pytest -k 'filename'<br>(Run Specific Tests)"]
        H["pytest --cov=cleanlab/<br>(Test with Coverage)"]
    end
    
    subgraph "Other Commands"
        I["mypy cleanlab<br>(Type Check)"]
        J["black (Format Code)"]
        K["pre-commit (Run All Checks)"]
    end
    
    B -.-> F
    B -.-> G
    B -.-> H
    C -.-> I
    D -.-> J
    E -.-> K
```

Sources: [DEVELOPMENT.md:134-157](), [DEVELOPMENT.md:163-175](), [DEVELOPMENT.md:199-224]()

### Running Tests

To run tests, use pytest:

```bash
# Run all tests
pytest

# Run a specific test file or function
pytest -k <filename or filter expression>

# Run with verbose output
pytest --verbose

# Run with code coverage
pytest --cov=cleanlab/ --cov-config .coveragerc --cov-report=html
```

The coverage report will be available in `coverage_html_report/index.html`.

Sources: [DEVELOPMENT.md:134-157]()

### Code Style and Formatting

cleanlab follows the [Black](https://black.readthedocs.io/) code style. The code style is enforced by CI, so format your code before submitting a pull request.

To set up the pre-commit hook for automatic formatting:

```bash
pre-commit install
```

Key style guidelines:
- Maximum line length: 100 characters
- No wildcard imports (`import *`)
- Follow PEP-8 coding style
- Use [EditorConfig](https://editorconfig.org/) for consistent formatting

Sources: [DEVELOPMENT.md:199-224]()

### Type Checking

cleanlab uses [mypy](https://mypy.readthedocs.io/) for type checking. To run type checking:

```bash
mypy cleanlab
```

The CI pipeline uses additional flags for mypy; check [.github/workflows/ci.yml]() for the exact command used in CI.

Sources: [DEVELOPMENT.md:163-175]()

## Handling Optional Dependencies

```mermaid
flowchart TD
    subgraph "Optional Dependencies"
        direction LR
        A["Core Dependencies"] --- B["datalab Dependencies"]
        A --- C["image Dependencies"]
        A --- D["all Dependencies"]
    end
    
    subgraph "Setup.py Configuration"
        E["EXTRAS_REQUIRE Dictionary"]
        E --> F["'datalab': [datasets>=2.7.0]"]
        E --> G["'image': DATALAB_REQUIRE + [cleanvision>=0.3.6]"]
        E --> H["'all': [all combined dependencies]"]
    end
    
    subgraph "Installation Options"
        I["pip install -e ."]
        J["pip install -e '.[datalab]'"]
        K["pip install -e '.[image]'"]
        L["pip install -e '.[all]'"]
    end
    
    B -.-> F
    C -.-> G
    D -.-> H
    F -.-> J
    G -.-> K
    H -.-> L
```

Sources: [setup.py:24-37](), [DEVELOPMENT.md:42-123]()

When implementing features that rely on optional dependencies, use lazy importing to avoid forcing users to install dependencies they don't need:

```python
def lazy_import_optional_dependency():
    try:
        import optional_dependency
    except ImportError:
        # Provide instructions on how to install
        optional_dependency = None
    return optional_dependency
```

To specify optional dependencies in the build system, add them to the `EXTRAS_REQUIRE` dictionary in `setup.py`:

```python
EXTRAS_REQUIRE = {
    "feature_name": [
        "dependency_package",
    ],
}
```

Users can install optional dependencies using:
- PyPI installation: `pip install "cleanlab[feature_name]"`
- Editable installation: `pip install -e ".[feature_name]"`

Sources: [DEVELOPMENT.md:42-123](), [setup.py:24-43]()

## Continuous Integration

```mermaid
flowchart TD
    subgraph "GitHub Actions CI Workflow"
        direction TB
        A["Push or Pull Request"] --> B["Test on Multiple OSes"]
        A --> C["Test with Minimum Dependencies"]
        A --> D["Type Check"]
        A --> E["Format Check"]
        A --> F["Link Check"]
    end
    
    subgraph "Test Matrix"
        G["Ubuntu, Python 3.8-3.11"]
        H["macOS, Python 3.8-3.11"]
        I["Windows, Python 3.8-3.11"]
    end
    
    B --> G
    B --> H
    B --> I
    
    subgraph "Test Steps"
        J["Download Test Data"]
        K["Install Dependencies"]
        L["Run Tests with Coverage"]
        M["Upload Coverage"]
    end
    
    G --> J
    H --> J
    I --> J
    J --> K
    K --> L
    L --> M
```

Sources: [.github/workflows/ci.yml:1-110](), [.github/workflows/links.yml:1-36]()

The cleanlab repository uses GitHub Actions for CI/CD. The main workflow runs on push, pull request, and weekly schedule, and performs the following tasks:

1. **Test on Multiple OS/Python Combinations**:
   - Ubuntu, macOS, and Windows
   - Python 3.8, 3.9, 3.10, and 3.11

2. **Test with Minimum Dependencies**:
   - Ensures compatibility with minimum versions of dependencies
   - Tests core functionality without optional dependencies

3. **Type Checking**:
   - Runs mypy on the codebase

4. **Format Checking**:
   - Verifies code follows Black formatting
   - Checks for unused/wildcard imports with flake8
   - Lints Jupyter notebooks

5. **Link Checking**:
   - Validates all links in Markdown files

Sources: [.github/workflows/ci.yml:1-110](), [.github/workflows/links.yml:1-36]()

## Adding New Modules

When adding new functionality to the cleanlab package, follow this checklist:

1. Add documentation at the top of the file and docstrings for functions
2. Import the module in `cleanlab/__init__.py`
3. Create detailed unit tests
4. Add the module to documentation index pages and create .rst file
5. Create a QuickStart tutorial notebook
6. Create an example notebook for more advanced functionality

Sources: [DEVELOPMENT.md:225-234]()

## Contributing to Datalab

To contribute a new issue type that Datalab can detect:

1. Follow the guide on [Creating Your Own Issues Manager](https://docs.cleanlab.ai/master/cleanlab/datalab/guide/custom_issue_manager.html)
2. Update the issue type descriptions guide
3. Add tests for the new issue type

Do not add new issue types to the default set until they have been thoroughly validated by the cleanlab team.

Sources: [DEVELOPMENT.md:235-247]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)
- [tests/test_noise_generation.py](tests/test_noise_generation.py)

</details>



This document describes the testing infrastructure for the cleanlab repository. It explains how tests are organized, how to run them, and how to write new tests. For information about the development environment setup, see [Development Environment](#7.1), and for documentation system information, see [Documentation System](#7.3).

## Overview

cleanlab uses a comprehensive testing framework to ensure code quality and correctness. The testing infrastructure includes:

1. Automated tests using pytest
2. Continuous integration through GitHub Actions
3. Code coverage tracking
4. Property-based testing with Hypothesis
5. Special test configurations for compatibility testing

The testing framework is designed to verify both the correctness of individual components and the integration between different parts of the system.

Sources: [.github/workflows/ci.yml:1-109](), [requirements-dev.txt:1-21]()

## CI/CD Pipeline

The cleanlab repository uses GitHub Actions for continuous integration and delivery, ensuring that code quality is maintained across multiple environments.

### CI Pipeline Architecture

```mermaid
flowchart TD
    PR["Pull Request/Push"] --> CI["GitHub Actions CI"]
    Schedule["Weekly Schedule"] --> CI
    
    subgraph "CI Jobs"
        TestMatrix["test-all-os\nPython 3.8-3.11\nUbuntu/macOS/Windows"]
        MinVersions["test-without-extras-min-versions\nMinimum dependency versions"]
        TypeCheck["typecheck\nStatic type checking"]
        Format["fmt\nCode formatting"]
        Flake8["flake8\nImport checking"]
        NBLint["nblint\nNotebook linting"]
    end
    
    CI --> TestMatrix
    CI --> MinVersions
    CI --> TypeCheck
    CI --> Format
    CI --> Flake8
    CI --> NBLint
    
    TestMatrix --> Coverage["CodeCov\nCode Coverage Reporting"]
```

The CI pipeline runs on every push, pull request, and on a weekly schedule to ensure consistent quality across the codebase. It tests across multiple operating systems and Python versions to ensure wide compatibility.

Sources: [.github/workflows/ci.yml:1-109]()

## Test Organization

Tests in cleanlab are organized by component and functionality. The test directory structure mirrors the package structure to make it easier to find tests for specific components.

### Testing Components

```mermaid
flowchart TD
    subgraph "Testing Framework"
        Pytest["pytest\nTest Runner"]
        Coverage["pytest-cov\nCode Coverage"]
        Hypothesis["hypothesis\nProperty-based Testing"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests\nTesting individual functions"]
        IntegrationTests["Integration Tests\nTesting component interactions"]
        ParameterizedTests["Parameterized Tests\nTesting with varied inputs"]
        PropertyTests["Property Tests\nTesting invariants"]
    end
    
    subgraph "Test Environments"
        OSTests["OS-specific Tests\nUbuntu/macOS/Windows"]
        PythonVersions["Python Version Tests\n3.8-3.11"]
        MinDependencies["Minimum Dependency Tests"]
    end
    
    Pytest --> UnitTests
    Pytest --> IntegrationTests
    Pytest --> ParameterizedTests
    
    Hypothesis --> PropertyTests
    
    Coverage --> TestCoverage["Coverage Reports"]
```

The test files follow a naming convention of `test_*.py` to be automatically discovered by pytest. Each test file typically corresponds to a module in the cleanlab package.

Sources: [tests/test_noise_generation.py:1-258](), [.github/workflows/ci.yml:8-67]()

## Running Tests

To run the tests locally, follow these steps:

1. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Run the tests using pytest:
   ```bash
   pytest
   ```

3. To run tests with coverage:
   ```bash
   pytest --cov=cleanlab/ --cov-config .coveragerc
   ```

4. To run specific tests:
   ```bash
   pytest tests/path/to/test_file.py::test_function_name
   ```

The CI pipeline uses the following command to run tests with coverage reporting:

```bash
pytest --verbose --maxfail=3 --order-tests --cov=cleanlab/ --cov-config .coveragerc --cov-report=xml
```

Sources: [.github/workflows/ci.yml:40-41](), [requirements-dev.txt:1-21]()

## Test Types and Tools

cleanlab uses several testing approaches and tools to ensure code quality:

| Test Type | Tool | Purpose |
|-----------|------|---------|
| Unit Tests | pytest | Test individual functions and classes |
| Integration Tests | pytest | Test interaction between components |
| Type Checking | mypy | Verify type annotations and catch type errors |
| Code Formatting | black | Ensure consistent code style |
| Import Checking | flake8 | Check for unused/wildcard imports |
| Property-based Testing | hypothesis | Generate test cases automatically |
| Notebook Linting | nblint | Ensure notebook quality |
| Coverage Tracking | pytest-cov | Track test coverage |

### Test Dependencies

The test environment requires several dependencies that are specified in the `requirements-dev.txt` file. These include:

- pytest and pytest-cov for running tests and measuring coverage
- hypothesis for property-based testing
- mypy for type checking
- Various ML libraries like tensorflow, torch, and skorch for testing integrations

Sources: [requirements-dev.txt:1-21](), [.github/workflows/ci.yml:68-109]()

## Writing Tests

When writing new tests for cleanlab, follow these guidelines:

1. **Test Naming**: Use descriptive names for test functions that indicate what is being tested
2. **Test Organization**: Place tests in the appropriate file based on the module being tested
3. **Test Coverage**: Ensure your tests cover both normal operations and edge cases
4. **Parameterization**: Use pytest's parameterization to test multiple input variations
5. **Setup/Teardown**: Use fixtures or setup/teardown functions for common test prerequisites

### Example Test Structure

Here's an example of a test function from the cleanlab codebase:

```python
@pytest.mark.parametrize("verbose", [True, False])
def test_invalid_inputs_verify(verbose):
    nm = np.array(
        [
            [0.2, 0.5],
            [0.8, 0.5],
        ]
    )
    py = [0.1, 0.8]
    assert not noise_generation.noise_matrix_is_valid(nm, py, verbose=verbose)
```

This test uses pytest's parameterization to run the same test with different values for the `verbose` parameter.

Sources: [tests/test_noise_generation.py:66-75]()

## Special Test Configurations

The cleanlab testing infrastructure includes special configurations to test different scenarios:

### Minimum Dependencies Testing

This configuration tests the core functionality of cleanlab without optional dependencies and with the minimum compatible versions of required dependencies. This ensures that users who install cleanlab with only the core dependencies can still use the basic functionality.

```bash
pytest tests/test_multilabel_classification.py tests/test_multiannotator.py tests/test_filter_count.py
```

### Cross-Platform Testing

The CI pipeline tests cleanlab on multiple operating systems (Ubuntu, macOS, Windows) and Python versions (3.8-3.11) to ensure compatibility across different environments.

### Extras Testing

cleanlab has optional features that depend on additional packages. The test pipeline ensures that these features work correctly when the appropriate dependencies are installed.

Sources: [.github/workflows/ci.yml:45-67](), [setup.py:24-37]()

## Test Coverage

Code coverage is tracked using the pytest-cov plugin. Coverage reports are generated during CI runs and uploaded to Codecov, which provides a web interface to view coverage details.

The coverage configuration is specified in the `.coveragerc` file, which defines which files to include and exclude from coverage reporting.

The CI pipeline generates XML coverage reports that are uploaded to Codecov:

```bash
pytest --cov=cleanlab/ --cov-config .coveragerc --cov-report=xml
```

### Test Coverage Dashboard

```mermaid
flowchart LR
    Tests["pytest Tests"] --> Coverage["pytest-cov\nCoverage Measurement"]
    Coverage --> XML["XML Report"]
    XML --> Codecov["Codecov\nCoverage Dashboard"]
    Codecov --> Analysis["Coverage Analysis"]
    Analysis --> PRFeedback["Pull Request Feedback"]
```

The coverage dashboard provides insights into which parts of the codebase are well-tested and which may need additional test coverage.

Sources: [.github/workflows/ci.yml:40-44]()

## Test Execution Flow

The following diagram shows the execution flow of tests in the cleanlab CI pipeline:

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Setup as "Setup Environment"
    participant Install as "Install Dependencies"
    participant Tests as "Run Tests"
    participant Coverage as "Generate Coverage"
    participant Report as "Upload Results"
    
    GHA->>Setup: Checkout code
    Setup->>Setup: Setup Python
    Setup->>Install: Install cleanlab with extras
    Install->>Install: Install dev dependencies
    Install->>Tests: Run pytest with coverage
    Tests->>Coverage: Calculate coverage
    Coverage->>Report: Generate XML report
    Report->>GHA: Upload to Codecov
```

This execution flow ensures that tests are run consistently across different environments and that coverage reports are generated and uploaded for review.

Sources: [.github/workflows/ci.yml:23-44]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yaml](.github/workflows/gh-pages.yaml)
- [cleanlab/version.py](cleanlab/version.py)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/_templates/brand.html](docs/source/_templates/brand.html)
- [docs/source/_templates/page.html](docs/source/_templates/page.html)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This page details the documentation system for the cleanlab library, focusing on the technical infrastructure, workflows, and processes for building, deploying, and maintaining documentation. It explains how documentation is created, versioned, and published, as well as guidelines for contributing to the documentation.

## Purpose and Scope

The cleanlab documentation system provides comprehensive technical documentation including:

- API references for all modules, classes, and functions
- Tutorials and examples demonstrating common workflows
- Technical explanations of algorithms and methodologies
- Versioned documentation matching different releases of the library

The documentation is built using Sphinx, a powerful documentation generator for Python projects, and is deployed to GitHub Pages for public access.

## Documentation Architecture

### Sphinx Documentation Framework

```mermaid
graph TD
    SphinxCore["Sphinx Core"] --> |"Generates"| HTML["HTML Documentation"]
    
    DocSources["Documentation Sources"] --> SphinxCore
    DocSources --> SourceCode["Python Source Code"]
    DocSources --> Notebooks["Jupyter Notebooks"]
    DocSources --> RST["reStructuredText Files"]
    
    SphinxExtensions["Sphinx Extensions"] --> SphinxCore
    TemplateSystem["Template System"] --> SphinxCore
    
    HTML --> |"Deployed to"| GitHubPages["GitHub Pages"]
    HTML --> |"Version-specific paths"| VersionedDocs["Versioned Documentation"]
```

Sources: [docs/source/conf.py:45-62](), [docs/requirements.txt:1-5]()

### Core Documentation Components

```mermaid
graph TD
    DocSystem["Documentation System"] --> BuildSystem["Documentation Build System"]
    DocSystem --> ContentSystem["Content Organization"]
    DocSystem --> VersionSystem["Versioning System"]
    DocSystem --> DeploySystem["Deployment System"]
    
    BuildSystem --> Sphinx["sphinx"]
    BuildSystem --> SphinxMultiversion["sphinx-multiversion"]
    BuildSystem --> Nbsphinx["nbsphinx"]
    
    ContentSystem --> APIDocumentation["API Documentation"]
    ContentSystem --> Tutorials["Jupyter Notebook Tutorials"]
    ContentSystem --> UserGuides["User Guides"]
    
    VersionSystem --> GitTags["Git Tags/Releases"]
    VersionSystem --> VersionSelector["Version Selector UI"]
    
    DeploySystem --> GitHubActions["GitHub Actions Workflow"]
    DeploySystem --> GitHubPages["GitHub Pages"]
```

Sources: [docs/source/conf.py:1-296](), [.github/workflows/gh-pages.yaml:1-199]()

## Directory Structure

The documentation system is organized as follows:

| Path | Description |
|------|-------------|
| `docs/` | Root documentation directory |
| `docs/source/` | Source files for documentation |
| `docs/source/conf.py` | Sphinx configuration file |
| `docs/source/_templates/` | HTML/UI templates |
| `docs/source/_static/` | Static assets (CSS, JS, images) |
| `docs/requirements.txt` | Documentation dependencies |
| `cleanlab/version.py` | Version information and release notes |

Sources: [docs/source/conf.py:68-74](), [docs/requirements.txt:1-34](), [cleanlab/version.py:17-18]()

## Documentation Technologies

The system uses a variety of tools and extensions:

| Technology | Purpose |
|------------|---------|
| Sphinx | Core documentation generation engine |
| nbsphinx | Jupyter notebook integration |
| sphinx-multiversion | Multi-version documentation support |
| sphinx-autodoc | Automatic API documentation generation |
| KaTeX | Math formula rendering |
| sphinx-copybutton | Code block copy functionality |
| sphinx_tabs | Tabbed content |
| Furo | Documentation theme |
| GitHub Actions | CI/CD for automatic building and deployment |

Sources: [docs/source/conf.py:45-62](), [docs/requirements.txt:1-34]()

## Documentation Workflow

### Local Build Process

To build the documentation locally:

1. Install dependencies:
   ```bash
   pip install -r docs/requirements.txt
   ```

2. Build the documentation:
   ```bash
   cd docs
   make html
   ```

3. View the built documentation at `docs/_build/html/index.html`

Sources: [docs/requirements.txt:1-34]()

### CI/CD Pipeline

```mermaid
flowchart TD
    GitEvent["Git Push/Release"] --> |"Triggers"| GHAction["GitHub Actions Workflow"]
    
    GHAction --> Checkout["1. Checkout Repository"]
    Checkout --> Setup["2. Setup Python/Node"]
    Setup --> InstallDeps["3. Install Dependencies"]
    InstallDeps --> PrepNotebooks["4. Prepare Notebooks"]
    PrepNotebooks --> BuildDocs["5. Build Documentation"]
    BuildDocs --> HTMLProcessing["6. Process HTML Files"]
    HTMLProcessing --> DeployGH["7. Deploy to GitHub Pages"]
    DeployGH --> LinkCheck["8. Check for Broken Links"]
```

Sources: [.github/workflows/gh-pages.yaml:14-182]()

The GitHub Actions workflow:

1. Triggers on pushes to any branch, new releases, or manual dispatch
2. Installs dependencies including Python, Node.js, and Pandoc
3. Processes Jupyter notebooks to update the cleanlab installation command
4. Builds documentation using sphinx-multiversion
5. Performs HTML post-processing (fixing OpenGraph URLs, etc.)
6. Deploys to the cleanlab-docs repository
7. Runs link checking on the deployed documentation

Sources: [.github/workflows/gh-pages.yaml:1-196]()

## Documentation Versioning System

```mermaid
graph TD
    VersioningSystem["Documentation Versioning System"]
    VersioningSystem --> SphinxMultiversion["sphinx-multiversion Extension"]
    VersioningSystem --> VersionJS["versioning.js"]
    VersioningSystem --> RedirectSystem["URL Redirection Logic"]
    
    SphinxMultiversion --> |"Builds docs for"| GitTags["Git Tags (v2.7.1, etc.)"]
    SphinxMultiversion --> |"Builds docs for"| MasterBranch["Master Branch"]
    
    VersionJS --> |"Adds warning to"| OutdatedVersions["Outdated Version Pages"]
    VersionJS --> |"Adds warning to"| DeveloperVersion["Master Version Pages"]
    
    RedirectSystem --> |"Redirects from"| RootURL["docs.cleanlab.ai/"]
    RedirectSystem --> |"Redirects to"| StableVersion["docs.cleanlab.ai/stable/"]
```

Sources: [docs/source/conf.py:54-56](), [docs/source/_templates/page.html:24-61](), [.github/workflows/gh-pages.yaml:95-105]()

The versioning system provides:

1. Separate documentation for each version (git tag) of cleanlab
2. Special "stable" documentation that always points to the latest release
3. Development documentation for the master branch
4. Warning banners for outdated versions or development documentation
5. A version selector UI to navigate between versions

Sources: [docs/source/conf.py:174-193](), [docs/source/_templates/page.html:24-61]()

## Documentation Content Organization

Documentation content is organized into several types:

1. **API Documentation**: Generated from docstrings in the source code using NumPy-style format
2. **Tutorials**: Jupyter notebooks that demonstrate workflows and use cases
3. **User Guides**: Explanatory content about concepts and algorithms
4. **Release Notes**: Version history and feature announcements

Sources: [docs/source/conf.py:92-107](), [cleanlab/version.py:20-189]()

## Contributing to Documentation

### Documentation Style Guidelines

The cleanlab documentation follows these conventions:

- NumPy-style docstrings for all Python code
- Comprehensive parameter and return value documentation
- Executable examples in Jupyter notebooks
- Clear explanation of algorithms with mathematical notation where appropriate
- Consistent navigation structure

Sources: [docs/source/conf.py:92-107]()

### Documentation Build Considerations

When contributing to documentation, be aware of:

1. **Notebook Execution**: All notebooks are automatically executed during the build process
2. **Math Rendering**: Mathematical formulas use KaTeX for rendering
3. **Version Warnings**: The system automatically adds version warnings for non-stable documentation
4. **Cross-References**: Use proper cross-references to link between documentation pages

Sources: [docs/source/conf.py:146-148](), [docs/source/conf.py:247-251]()

## Release Process Impact on Documentation

When a new version of cleanlab is released:

1. The version number is updated in `cleanlab/version.py`
2. GitHub Actions builds documentation for the new version tag
3. The "stable" documentation is updated to point to the new version
4. The version selector is updated to include the new version
5. Release notes are reflected in the documentation

Sources: [cleanlab/version.py:17-189](), [.github/workflows/gh-pages.yaml:101-119]()

## Documentation Hosting and Access

The cleanlab documentation is hosted on GitHub Pages and accessible at:

- Latest stable version: https://docs.cleanlab.ai/
- Specific versions: https://docs.cleanlab.ai/vX.Y.Z/ (e.g., v2.7.1)
- Development version: https://docs.cleanlab.ai/master/

The documentation site includes a version selector to navigate between different versions.

Sources: [docs/source/conf.py:154-166](), [.github/workflows/gh-pages.yaml:167-176]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yaml](.github/workflows/gh-pages.yaml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [cleanlab/version.py](cleanlab/version.py)
- [docs/README.md](docs/README.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/_static/.gitkeep](docs/source/_static/.gitkeep)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorials/.gitignore](docs/source/tutorials/.gitignore)

</details>



This page documents the process for creating and publishing new releases of the cleanlab library. It covers version management, release preparation, publishing to PyPI, and documentation deployment. For information about setting up a development environment or contributing to cleanlab, see [Development Guide](#7).

## Overview of the Release Process

The cleanlab release process is automated using GitHub Actions. When a release is published on the main repository, it triggers workflows to:

1. Build the documentation and deploy it to [docs.cleanlab.ai](https://docs.cleanlab.ai)
2. Build and publish the package to PyPI with the same version number as the GitHub release

```mermaid
flowchart TD
    VersionBump["Update Version Number\nIn cleanlab/version.py"] --> Create["Create GitHub Release\nWith Tag vX.Y.Z"]
    Create --> GHWorkflow["GitHub Actions Workflow\nTriggered"]
    GHWorkflow --> DocsBuild["Build Documentation"]
    GHWorkflow --> PackageBuild["Build Package Distribution"]
    DocsBuild --> DocsPublish["Deploy Docs to\ncleanlab-docs Repository"]
    PackageBuild --> TestPyPI["Upload to Test PyPI"]
    TestPyPI --> TestInstall["Test Installation"]
    TestInstall --> PyPI["Upload to PyPI"]
    DocsPublish --> DocsSite["docs.cleanlab.ai Updated"]
    PyPI --> Available["Package Available\nfor pip install"]
```

Sources: [DEVELOPMENT.md:335-343](), [.github/workflows/gh-pages.yaml:1-176]()

## Version Management

cleanlab uses semantic versioning (MAJOR.MINOR.PATCH) for release numbering. The current version is defined in `cleanlab/version.py`. Each release must update this version number.

```mermaid
flowchart LR
    Version["cleanlab/version.py\n__version__ variable"] -->|Referenced by| Setup["Package Setup"]
    Version -->|Referenced by| Docs["Documentation\nConfiguration"]
    Version -->|Must match| GitHubTag["GitHub Release Tag\nvX.Y.Z"]
    GitHubTag -->|Triggers| ReleasePipeline["Release Pipeline"]
```

Sources: [cleanlab/version.py:18-20](), [docs/source/conf.py:175-193]()

### Version Number Format

The version number follows the format `X.Y.Z` (MAJOR.MINOR.PATCH):

- MAJOR: Significant API changes that may not be backward compatible
- MINOR: New features with backward compatibility
- PATCH: Bug fixes and minor improvements with backward compatibility

When creating a new release, the version number must be updated in `cleanlab/version.py` and the GitHub release tag must match this version with a 'v' prefix (e.g., `v2.7.1`).

Sources: [cleanlab/version.py:18-30]()

## Preparing for a Release

Before creating a new release, several preparation steps should be completed:

1. Update the version number in `cleanlab/version.py`
2. Add release notes for the new version in `cleanlab/version.py`
3. Ensure that the documentation is up-to-date, including the README and relevant tutorials
4. Verify that all tests are passing
5. Update the `RELEASE_VERSIONS` list in `docs/source/conf.py` to include the new version

```
# Example version update in cleanlab/version.py
__version__ = "2.7.2"  # Updated from "2.7.1"

# 2.7.2 - Brief summary of changes
#
#   Major new functionalities include:
#   - Feature A
#   - Feature B
```

Sources: [cleanlab/version.py:17-31](), [docs/source/conf.py:175-193]()

## Creating and Publishing a Release

The process for creating and publishing a new release involves:

1. Submit a PR with the version update and get it approved and merged
2. Create a new GitHub release with appropriate tagging
3. Monitor the automated workflows

### Submitting the Version Update PR

First, create a PR that updates the version number in `cleanlab/version.py` and adds release notes. This PR should be reviewed and merged into the master branch.

Sources: [DEVELOPMENT.md:383-394]()

### Creating a GitHub Release

After the version update PR is merged:

1. Navigate to the repository's "Releases" page on GitHub
2. Click "Draft a new release"
3. Choose a tag version that matches the version number with a 'v' prefix (e.g., `v2.7.2`)
4. Target the `master` branch
5. Write detailed release notes describing the changes
6. Click "Publish release"

This will automatically trigger the release workflow that builds and publishes the package and documentation.

Sources: [DEVELOPMENT.md:396-405]()

### Monitoring the Release Process

After publishing the release:

1. Open the "Actions" tab on GitHub to monitor the progress of the release workflow
2. The "Release Build Publish" workflow should be triggered by the release
3. Check that the workflow completes successfully

Sources: [DEVELOPMENT.md:406-414]()

## Automated Release Workflows

The release process involves two main GitHub Actions workflows:

1. Documentation Build and Deployment
2. Package Build and Publication

### Documentation Build and Deployment

When a release is published, a GitHub Actions workflow builds the documentation and deploys it to the `cleanlab-docs` repository.

```mermaid
flowchart TD
    GitHubRelease["GitHub Release\nPublished"] -->|Triggers| GHPages["GitHub Pages\nWorkflow"]
    GHPages --> Checkout["Checkout Repository"]
    Checkout --> SetupEnv["Setup Python Environment"]
    SetupEnv --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildDocs["Build Documentation\nwith sphinx-multiversion"]
    BuildDocs --> PrepareRedirect["Prepare Redirects\nfor stable version"]
    PrepareRedirect --> DeployDocs["Deploy to\ncleanlab-docs Repository"]
    DeployDocs --> UpdateSite["Update docs.cleanlab.ai"]
```

The workflow performs the following steps:

1. Sets up the environment and installs dependencies
2. Builds the documentation using sphinx-multiversion
3. Prepares redirection files to point users to the stable version
4. Deploys the documentation to the cleanlab-docs repository
5. Verifies links in the deployed documentation

Sources: [.github/workflows/gh-pages.yaml:1-196](), [docs/README.md:10-16]()

### Package Build and Publication

The package build and publication workflow builds the cleanlab package and publishes it to PyPI.

```mermaid
flowchart TD
    GitHubRelease["GitHub Release\nPublished"] -->|Triggers| ReleaseBuild["Release Build\nWorkflow"]
    ReleaseBuild --> ValidateVersion["Validate Version\nand Tag Format"]
    ValidateVersion --> BuildDist["Build Distribution\nPackages"]
    BuildDist --> UploadTestPyPI["Upload to\nTest PyPI"]
    UploadTestPyPI --> TestInstall["Test Installation\nfrom Test PyPI"]
    TestInstall --> ApproveRelease["Manual Approval\nfor PyPI Release"]
    ApproveRelease --> UploadPyPI["Upload to\nPyPI"]
```

The workflow performs the following steps:

1. Validates the version number and tag format
2. Builds the distribution packages (wheel and sdist)
3. Uploads the packages to TestPyPI
4. Tests installation from TestPyPI
5. Requires manual approval before proceeding
6. Uploads the packages to PyPI

Sources: [DEVELOPMENT.md:346-414]()

## Best Practices for Releases

### Testing Before Release

Before releasing a new version:

1. Ensure all tests pass on the master branch
2. Verify compatibility with supported Python versions
3. Check documentation for any needed updates

Sources: [DEVELOPMENT.md:126-157]()

### Handling Release Issues

If issues are discovered after a release:

1. For critical issues, consider publishing a patch release promptly
2. For documentation issues, they can be addressed without recreating the release by directly updating the cleanlab-docs repository

Sources: [docs/README.md:182-212]()

### Announcing Releases

Once a release is published:

1. The package is automatically available on PyPI
2. The documentation is updated at docs.cleanlab.ai
3. Consider announcing the release through appropriate channels

## Version History

The version history and release notes for previous versions can be found in `cleanlab/version.py`. This provides context on the types of changes that have been included in past releases.

Sources: [cleanlab/version.py:22-190]()