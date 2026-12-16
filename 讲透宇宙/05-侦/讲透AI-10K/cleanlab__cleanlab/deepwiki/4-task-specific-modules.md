<!-- source: DeepWiki mcp.deepwiki.com · repo cleanlab/cleanlab · page 4 Task-Specific Modules · fetched 2026-11-19 -->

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

