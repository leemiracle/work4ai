<!-- source: DeepWiki mcp.deepwiki.com · repo cleanlab/cleanlab · page 5 Workflows · fetched 2026-11-19 -->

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

