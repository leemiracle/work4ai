<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 4 Fair ML Methods and Experiments · fetched 2026-11-28 -->

# Fair ML Methods and Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)
- [src/aequitas/flow/__init__.py](src/aequitas/flow/__init__.py)
- [src/aequitas/flow/datasets/generic.py](src/aequitas/flow/datasets/generic.py)
- [src/aequitas/flow/experiment/default.py](src/aequitas/flow/experiment/default.py)
- [src/aequitas/flow/experiment/experiment.py](src/aequitas/flow/experiment/experiment.py)
- [src/aequitas/flow/optimization/__init__.py](src/aequitas/flow/optimization/__init__.py)

</details>



The Fair ML Methods and Experiments system provides a comprehensive framework for applying bias mitigation techniques to machine learning models and systematically evaluating their effectiveness. This system enables researchers and practitioners to experiment with different fairness interventions across the entire ML pipeline and analyze fairness-performance trade-offs through automated hyperparameter optimization.

For bias detection and auditing without applying mitigation methods, see [Core Bias Detection System](#2). For visualization of experimental results, see [Visualization and Reporting](#6).

## Experiment Framework Architecture

The experiment system is built around two main classes: `Experiment` for granular control and `DefaultExperiment` for simplified experimentation. Both coordinate datasets, Fair ML methods, and optimization to produce systematic fairness evaluations.

```mermaid
graph TB
    subgraph "User Interface Layer"
        DefaultExperiment["DefaultExperiment"]
        Experiment["Experiment"] 
        ConfigReader["ConfigReader"]
    end
    
    subgraph "Dataset Management"
        GenericDataset["GenericDataset"]
        Dataset["Dataset"]
    end
    
    subgraph "Optimization Engine"
        ObjectiveFunction["ObjectiveFunction"]
        OptunaTuner["OptunaTuner"]
        BaseSampler["BaseSampler"]
    end
    
    subgraph "Fair ML Methods"
        PreProcessing["PreProcessing"]
        InProcessing["InProcessing"] 
        PostProcessing["PostProcessing"]
        Threshold["Threshold"]
    end
    
    subgraph "Results Management"
        Result["Result"]
        PlotPareto["Plot"]
    end
    
    DefaultExperiment --> Experiment
    Experiment --> ConfigReader
    Experiment --> GenericDataset
    Experiment --> ObjectiveFunction
    
    ObjectiveFunction --> OptunaTuner
    ObjectiveFunction --> PreProcessing
    ObjectiveFunction --> InProcessing
    ObjectiveFunction --> PostProcessing
    ObjectiveFunction --> Threshold
    
    OptunaTuner --> BaseSampler
    ObjectiveFunction --> Result
    Experiment --> PlotPareto
```

**Experiment Framework Architecture**: Shows how the main experiment classes coordinate datasets, optimization, and Fair ML methods to produce systematic fairness evaluations.

Sources: [src/aequitas/flow/experiment/experiment.py:25-298](), [src/aequitas/flow/experiment/default.py:10-180](), [src/aequitas/flow/optimization/__init__.py:32-295]()

## Fair ML Methods Pipeline

The system supports three categories of bias mitigation methods that can be applied at different stages of the ML pipeline. Each method implements a common interface for fitting and transforming data or predictions.

```mermaid
graph LR
    subgraph "Input Data"
        RawData["X_train, y_train, s_train"]
    end
    
    subgraph "Preprocessing Stage"
        LabelFlipping["LabelFlipping"]
        PrevalenceSampling["PrevalenceSampling"] 
        CorrelationSuppression["CorrelationSuppression"]
        FeatureImportanceSuppression["FeatureImportanceSuppression"]
        DataRepairer["DataRepairer"]
        Massaging["Massaging"]
    end
    
    subgraph "Inprocessing Stage"
        FairGBM["FairGBM"]
        FairlearnClassifier["FairlearnClassifier"]
    end
    
    subgraph "Postprocessing Stage"
        GroupThreshold["GroupThreshold"]
        BalancedGroupThreshold["BalancedGroupThreshold"]
    end
    
    subgraph "Output"
        Predictions["Final Predictions"]
    end
    
    RawData --> LabelFlipping
    RawData --> PrevalenceSampling
    RawData --> CorrelationSuppression
    RawData --> FeatureImportanceSuppression
    RawData --> DataRepairer
    RawData --> Massaging
    
    LabelFlipping --> FairGBM
    PrevalenceSampling --> FairGBM
    CorrelationSuppression --> FairlearnClassifier
    FeatureImportanceSuppression --> FairlearnClassifier
    DataRepairer --> FairGBM
    Massaging --> FairlearnClassifier
    
    FairGBM --> GroupThreshold
    FairGBM --> BalancedGroupThreshold
    FairlearnClassifier --> GroupThreshold
    FairlearnClassifier --> BalancedGroupThreshold
    
    GroupThreshold --> Predictions
    BalancedGroupThreshold --> Predictions
```

**Fair ML Methods Pipeline**: Illustrates the three-stage pipeline where preprocessing methods transform data, inprocessing methods train fair models, and postprocessing methods adjust predictions.

Sources: [README.md:153-218](), [src/aequitas/flow/optimization/__init__.py:161-173]()

## Available Fair ML Methods

The system provides multiple methods for each stage of the ML pipeline, each targeting different types of bias and fairness constraints.

### Preprocessing Methods

| Method | Class | Description |
|--------|-------|-------------|
| **Data Repairer** | `DataRepairer` | Transforms feature distributions to be marginally independent of sensitive attributes |
| **Label Flipping** | `LabelFlipping` | Applies Fair Ordering-Based Noise Correction by flipping training labels |
| **Prevalence Sampling** | `PrevalenceSampling` | Controls balanced prevalence across groups through sampling |
| **Massaging** | `Massaging` | Flips selected labels to reduce prevalence disparity between groups |
| **Correlation Suppression** | `CorrelationSuppression` | Removes features highly correlated with sensitive attributes |
| **Feature Importance Suppression** | `FeatureImportanceSuppression` | Iteratively removes features most important for predicting sensitive attributes |

### Inprocessing Methods

| Method | Class | Description |
|--------|-------|-------------|
| **FairGBM** | `FairGBM` | LightGBM-based boosting with pre-defined fairness constraints |
| **Fairlearn Classifier** | `FairlearnClassifier` | Wrapper for Fairlearn's ExponentiatedGradient and GridSearch methods |

### Postprocessing Methods

| Method | Class | Description |
|--------|-------|-------------|
| **Group Threshold** | `GroupThreshold` | Adjusts thresholds per group to achieve fairness criteria |
| **Balanced Group Threshold** | `BalancedGroupThreshold` | Group-specific thresholds with global constraints |

Sources: [README.md:153-218]()

## Running Experiments

### DefaultExperiment Interface

The `DefaultExperiment` class provides a simplified interface for common experimental scenarios:

```python
from aequitas.flow import DefaultExperiment

experiment = DefaultExperiment.from_pandas(
    dataset, 
    target_feature="label", 
    sensitive_feature="attr", 
    experiment_size="small"
)
experiment.run()
experiment.plot_pareto()
```

The `experiment_size` parameter controls the number of trials:
- `test`: 1 model per method
- `small`: 10 models per method  
- `medium`: 50 models per method
- `large`: 100 models per method

Sources: [src/aequitas/flow/experiment/default.py:10-180](), [README.md:87-105]()

### Experiment Configuration

The `Experiment` class accepts detailed configuration through YAML files or dictionaries, specifying:

- **Datasets**: Data sources and splitting strategies
- **Methods**: Fair ML techniques and their hyperparameter spaces  
- **Optimization**: Sampler type, number of trials, parallel execution

```mermaid
graph TD
    subgraph "Configuration Structure"
        Config["experiment_config"]
        Datasets["datasets"]
        Methods["methods"]
        Optimization["optimization"]
    end
    
    subgraph "Dataset Config"
        DatasetClass["classpath: GenericDataset"]
        DatasetArgs["args: label_column, sensitive_column"]
        ThresholdConfig["threshold: type, value"]
    end
    
    subgraph "Methods Config"
        PreprocessingConfig["preprocessing"]
        InprocessingConfig["inprocessing"] 
        PostprocessingConfig["postprocessing"]
    end
    
    subgraph "Optimization Config"
        Sampler["sampler: TPESampler"]
        Trials["n_trials: 50"]
        Jobs["n_jobs: 1"]
    end
    
    Config --> Datasets
    Config --> Methods
    Config --> Optimization
    
    Datasets --> DatasetClass
    Datasets --> DatasetArgs
    Datasets --> ThresholdConfig
    
    Methods --> PreprocessingConfig
    Methods --> InprocessingConfig
    Methods --> PostprocessingConfig
    
    Optimization --> Sampler
    Optimization --> Trials
    Optimization --> Jobs
```

**Experiment Configuration Structure**: Shows the hierarchical configuration structure used by the Experiment class to specify datasets, methods, and optimization parameters.

Sources: [src/aequitas/flow/experiment/experiment.py:56-91](), [src/aequitas/flow/experiment/default.py:64-138]()

## Optimization and Evaluation

### ObjectiveFunction

The `ObjectiveFunction` class coordinates the training and evaluation of Fair ML pipelines. It implements the callable interface required by Optuna for hyperparameter optimization.

Key responsibilities:
- Samples hyperparameters using `suggest_callable_hyperparams`
- Constructs and trains preprocessing→inprocessing→postprocessing pipeline
- Evaluates on validation and test sets using `evaluate_performance` and `evaluate_fairness`
- Returns scalar metric for optimization

```mermaid
graph TB
    subgraph "ObjectiveFunction Workflow"
        Trial["trial: BaseTrial"]
        SampleHyperparams["suggest_callable_hyperparams"]
        ConstructPipeline["Construct Pipeline"]
        TrainPipeline["Train Pipeline"] 
        EvaluateModel["evaluate_model"]
        ReturnMetric["Return Scalar Metric"]
    end
    
    subgraph "Pipeline Components"
        PreprocessingMethod["preprocessing_method"]
        InprocessingMethod["inprocessing_method"] 
        PostprocessingMethod["postprocessing_method"]
        ThresholdMethod["threshold"]
    end
    
    subgraph "Evaluation Functions"
        EvaluatePerformance["evaluate_performance"]
        EvaluateFairness["evaluate_fairness"]
    end
    
    Trial --> SampleHyperparams
    SampleHyperparams --> ConstructPipeline
    ConstructPipeline --> PreprocessingMethod
    ConstructPipeline --> InprocessingMethod
    ConstructPipeline --> PostprocessingMethod
    ConstructPipeline --> ThresholdMethod
    
    ConstructPipeline --> TrainPipeline
    TrainPipeline --> EvaluateModel
    EvaluateModel --> EvaluatePerformance
    EvaluateModel --> EvaluateFairness
    EvaluateModel --> ReturnMetric
```

**ObjectiveFunction Workflow**: Details how each optimization trial constructs, trains, and evaluates a Fair ML pipeline to produce a scalar metric for Optuna.

Sources: [src/aequitas/flow/optimization/__init__.py:32-295]()

### Results and Artifacts

The system can save various artifacts during experimentation:

- **results**: Trial outcomes and metrics stored as `Result` objects
- **methods**: Serialized preprocessing, inprocessing, and postprocessing models
- **predictions**: Validation and test predictions as Parquet files
- **optimizer**: Optuna study state
- **transformed_datasets**: Preprocessed data

Results are organized hierarchically: `artifacts/{experiment_hash}/{dataset_name}/{method_name}/{trial_number}/`

Sources: [src/aequitas/flow/optimization/__init__.py:187-256](), [src/aequitas/flow/experiment/experiment.py:48-54]()

## Dataset Integration

### GenericDataset

The `GenericDataset` class provides flexible data loading and splitting capabilities for experiments:

```python
dataset = GenericDataset(
    label_column="target",
    sensitive_column="race", 
    categorical_columns=["education"],
    df=dataframe,  # or dataset_path="data.csv"
    split_type="random",  # or "column"
    split_values={"train": 0.7, "validation": 0.15, "test": 0.15}
)
```

The class supports:
- Loading from DataFrames, single files, or separate train/validation/test files
- Random or column-based splitting
- URL and local file path handling
- Parquet and CSV formats

Sources: [src/aequitas/flow/datasets/generic.py:19-204]()

## Integration with Core System

The Fair ML experiment system integrates with aequitas's core bias detection capabilities by using the same evaluation functions:

- `evaluate_performance`: Calculates standard ML metrics (accuracy, TPR, FPR, etc.)
- `evaluate_fairness`: Computes fairness metrics and disparities between groups

This ensures that experimental results use the same bias detection methodology as the core auditing system, providing consistent fairness assessments across both detection and mitigation workflows.

Sources: [src/aequitas/flow/optimization/__init__.py:257-262]()

---

