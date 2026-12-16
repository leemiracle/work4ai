<!-- source: DeepWiki mcp.deepwiki.com · repo cleanlab/cleanlab · page 1 Overview · fetched 2026-11-19 -->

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

