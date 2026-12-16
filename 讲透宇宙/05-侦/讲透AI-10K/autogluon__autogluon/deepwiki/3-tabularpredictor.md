<!-- source: DeepWiki mcp.deepwiki.com · repo autogluon/autogluon · page 3 TabularPredictor · fetched 2026-11-19 -->

# TabularPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/trainer/abstract_trainer.py](core/src/autogluon/core/trainer/abstract_trainer.py)
- [core/src/autogluon/core/utils/utils.py](core/src/autogluon/core/utils/utils.py)
- [tabular/src/autogluon/tabular/learner/abstract_learner.py](tabular/src/autogluon/tabular/learner/abstract_learner.py)
- [tabular/src/autogluon/tabular/learner/default_learner.py](tabular/src/autogluon/tabular/learner/default_learner.py)
- [tabular/src/autogluon/tabular/predictor/predictor.py](tabular/src/autogluon/tabular/predictor/predictor.py)
- [tabular/src/autogluon/tabular/trainer/abstract_trainer.py](tabular/src/autogluon/tabular/trainer/abstract_trainer.py)
- [tabular/src/autogluon/tabular/trainer/auto_trainer.py](tabular/src/autogluon/tabular/trainer/auto_trainer.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets.py](tabular/src/autogluon/tabular/trainer/model_presets/presets.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py](tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py)
- [tabular/tests/unittests/test_tabular.py](tabular/tests/unittests/test_tabular.py)

</details>



## Purpose and Scope

`TabularPredictor` is AutoGluon's primary user-facing API for automated machine learning on tabular data. It provides a high-level interface for training and deploying models across classification (binary, multiclass) and regression tasks. This document covers the `TabularPredictor` architecture, its three-layer design (predictor-learner-trainer), data processing pipeline, model training workflow, and prediction mechanisms.

For information about the specific tabular models trained by TabularPredictor, see [Tabular Models](#3.2). For the core abstractions shared across all predictor types, see [Model Interface and Abstraction](#2.1) and [Ensemble Methods](#2.3).

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:87-196]()

---

## Architecture Overview

TabularPredictor follows a three-layer architectural pattern that separates concerns between user interaction, data processing, and model training.

### Three-Layer Design

```mermaid
graph TD
    User["User Code"]
    
    subgraph "Layer 1: User Interface"
        TP["TabularPredictor<br/>tabular/predictor/predictor.py<br/>- fit()<br/>- predict()<br/>- predict_proba()<br/>- leaderboard()"]
    end
    
    subgraph "Layer 2: Data Processing & Orchestration"
        AL["AbstractTabularLearner<br/>tabular/learner/abstract_learner.py"]
        DL["DefaultLearner<br/>tabular/learner/default_learner.py<br/>- general_data_processing()<br/>- fit_transform_features()"]
    end
    
    subgraph "Layer 3: Model Training"
        AT["AbstractTabularTrainer<br/>tabular/trainer/abstract_trainer.py"]
        AutoT["AutoTrainer<br/>tabular/trainer/auto_trainer.py<br/>- train_multi_levels()<br/>- construct_model_templates()"]
    end
    
    subgraph "Supporting Components"
        FG["PipelineFeatureGenerator<br/>autogluon.features"]
        LC["LabelCleaner<br/>autogluon.core.data"]
        Models["Model Instances<br/>GBM, CAT, XGB, NN, etc."]
    end
    
    User --> TP
    TP --> AL
    AL --> DL
    DL --> AT
    AT --> AutoT
    
    DL --> FG
    DL --> LC
    AutoT --> Models
    
    style TP fill:#e1f5ff
    style DL fill:#ffe1e1
    style AutoT fill:#fff4e1
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:93-196](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:37-109](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:16-41]()

---

## Core Components

### TabularPredictor Class

`TabularPredictor` is the main entry point that users interact with. It manages the lifecycle of the predictor, handles serialization, and delegates actual work to the learner.

**Key Responsibilities:**
- Initialize with problem configuration (`label`, `problem_type`, `eval_metric`, `path`)
- Validate and process user inputs
- Delegate training to learner via `fit()`
- Provide prediction interfaces: `predict()`, `predict_proba()`, `predict_multi()`
- Expose model introspection: `leaderboard()`, `feature_importance()`, `model_info()`
- Handle advanced operations: `refit_full()`, `distill()`, `clone()`, `compile()`

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `_learner` | `AbstractTabularLearner` | The learner instance that handles data processing and training |
| `_trainer` | `AbstractTabularTrainer` | Cached reference to the trainer (accessed via learner) |
| `label` | `str` | Name of the target column |
| `problem_type` | `str` | One of: 'binary', 'multiclass', 'regression', 'quantile' |
| `eval_metric` | `Scorer` | Metric used for model evaluation and selection |
| `sample_weight` | `str` | Column name for sample weights (optional) |
| `_decision_threshold` | `float` | Decision threshold for binary classification |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:93-261](), [tabular/src/autogluon/tabular/predictor/predictor.py:262-336]()

### Learner Layer

The learner layer handles data preprocessing, feature generation, label cleaning, and trainer instantiation.

```mermaid
classDiagram
    class AbstractTabularLearner {
        +path_context: str
        +label: str
        +problem_type: str
        +eval_metric: Scorer
        +feature_generator: PipelineFeatureGenerator
        +label_cleaner: LabelCleaner
        +cleaner: Cleaner
        +fit(X, X_val)
        +predict_proba(X, model, transform_features)
        +predict(X, model, decision_threshold)
        +transform_features(X)
    }
    
    class DefaultLearner {
        +trainer_type: type
        +class_weights: dict
        +_time_fit_total: float
        +_fit(X, X_val, holdout_frac, num_bag_folds, time_limit)
        +general_data_processing(X, X_val, X_test)
        +fit_transform_features(X, y)
        +load_trainer() AbstractTabularTrainer
        +save_trainer(trainer)
    }
    
    AbstractTabularLearner <|-- DefaultLearner
    
    DefaultLearner --> "creates" AbstractTabularTrainer
    DefaultLearner --> "uses" PipelineFeatureGenerator
    DefaultLearner --> "uses" LabelCleaner
```

**Key Methods:**
- `_fit()`: Main training orchestration method
- `general_data_processing()`: Handles data cleaning, label transformation, train/val splitting
- `fit_transform_features()`: Applies feature generation pipeline
- `predict_proba()` / `predict()`: Forward predictions through feature generator and trainer
- `transform_features()`: Applies feature transformations without training

**Sources:** [tabular/src/autogluon/tabular/learner/abstract_learner.py:37-157](), [tabular/src/autogluon/tabular/learner/default_learner.py:30-217]()

### Trainer Layer

The trainer layer manages model instantiation, training, ensemble construction, and model graph dependencies.

```mermaid
classDiagram
    class AbstractTrainer~ModelTypeT~ {
        +path: str
        +low_memory: bool
        +save_data: bool
        +models: dict[str, Any]
        +model_graph: nx.DiGraph
        +model_best: str
        +get_model_names() list[str]
        +load_model(model_name) ModelTypeT
        +save_model(model)
        +get_model_attribute(model, attribute)
    }
    
    class AbstractTabularTrainer {
        +problem_type: str
        +feature_metadata: FeatureMetadata
        +eval_metric: Scorer
        +num_classes: int
        +quantile_levels: list[float]
        +bagged_mode: bool
        +k_fold: int
        +n_repeats: int
        +sample_weight: str
        +fit(X, y, hyperparameters, X_val, y_val)
        +train_multi_levels(X, y, hyperparameters, level_start, level_end)
        +construct_model_templates(hyperparameters)
        +predict(X, model)
    }
    
    class AutoTrainer {
        +construct_model_templates(hyperparameters)
        +construct_model_templates_distillation(hyperparameters)
        +fit(X, y, hyperparameters, num_stack_levels)
    }
    
    AbstractTrainer~AbstractModel~ <|-- AbstractTabularTrainer
    AbstractTabularTrainer <|-- AutoTrainer
```

**Key Data Structures:**
- `model_graph`: NetworkX DiGraph storing model dependencies and metadata
- `models`: Dict of in-memory model instances (when `low_memory=False`)
- `_models_failed_to_train_errors`: Dict tracking model training failures

**Sources:** [core/src/autogluon/core/trainer/abstract_trainer.py:16-194](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:70-266](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:16-207]()

---

## Data Flow and Processing Pipeline

### Training Data Flow

```mermaid
graph TB
    RawData["Raw DataFrame<br/>with label column"]
    
    subgraph "Predictor Layer"
        ValidateInput["Validate Inputs<br/>predictor.py:fit()"]
    end
    
    subgraph "Learner Layer: Data Processing"
        InferProblem["Infer Problem Type<br/>default_learner.py:_fit()"]
        CheckNonFinite["Check Non-Finite Values<br/>default_learner.py:_check_for_non_finite_values()"]
        CleanData["Clean Data<br/>Cleaner.fit_transform()"]
        ExtractLabel["Extract Label Column<br/>abstract_learner.py:extract_label()"]
        CleanLabel["Clean Labels<br/>LabelCleaner.construct()"]
        HandleWeights["Handle Sample Weights<br/>default_learner.py:set_predefined_weights()"]
        GenFeatures["Generate Features<br/>PipelineFeatureGenerator.fit_transform()"]
        TrainValSplit["Train/Val Split<br/>(if X_val not provided)"]
    end
    
    subgraph "Trainer Layer: Model Training"
        ConstructTemplates["Construct Model Templates<br/>auto_trainer.py:construct_model_templates()"]
        TrainModels["Train Models<br/>abstract_trainer.py:train_multi_levels()"]
        BuildEnsemble["Build Ensemble<br/>StackerEnsembleModel, WeightedEnsemble"]
    end
    
    subgraph "Output"
        SavedPredictor["Saved Predictor<br/>predictor.pkl<br/>learner.pkl<br/>trainer.pkl<br/>models/"]
    end
    
    RawData --> ValidateInput
    ValidateInput --> InferProblem
    InferProblem --> CheckNonFinite
    CheckNonFinite --> CleanData
    CleanData --> ExtractLabel
    ExtractLabel --> CleanLabel
    CleanLabel --> HandleWeights
    HandleWeights --> GenFeatures
    GenFeatures --> TrainValSplit
    TrainValSplit --> ConstructTemplates
    ConstructTemplates --> TrainModels
    TrainModels --> BuildEnsemble
    BuildEnsemble --> SavedPredictor
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:425-447](), [tabular/src/autogluon/tabular/learner/default_learner.py:43-159](), [tabular/src/autogluon/tabular/learner/default_learner.py:219-343]()

### Prediction Data Flow

```mermaid
graph TB
    TestData["Test DataFrame<br/>(without label)"]
    
    subgraph "Predictor Layer"
        PredictCall["predict() or predict_proba()<br/>predictor.py"]
        CheckEmpty["Check for Empty Data"]
    end
    
    subgraph "Learner Layer"
        TransformFeatures["Transform Features<br/>feature_generator.transform()"]
        GetTrainer["Load Trainer<br/>learner.load_trainer()"]
    end
    
    subgraph "Trainer Layer"
        LoadModel["Load Model from Disk<br/>(if not in memory)"]
        ResolveGraph["Resolve Model Graph<br/>for stacked models"]
        PredictBase["Base Model Predict<br/>model.predict()"]
        PredictStack["Stacker Predict<br/>using base predictions"]
    end
    
    subgraph "Post-Processing"
        InverseTransform["Inverse Transform Labels<br/>label_cleaner.inverse_transform_proba()"]
        ApplyThreshold["Apply Decision Threshold<br/>(binary classification only)"]
        FormatOutput["Format as pandas/numpy"]
    end
    
    subgraph "Output"
        Predictions["Predictions<br/>Series or DataFrame"]
    end
    
    TestData --> PredictCall
    PredictCall --> CheckEmpty
    CheckEmpty --> TransformFeatures
    TransformFeatures --> GetTrainer
    GetTrainer --> LoadModel
    LoadModel --> ResolveGraph
    ResolveGraph --> PredictBase
    PredictBase --> PredictStack
    PredictStack --> InverseTransform
    InverseTransform --> ApplyThreshold
    ApplyThreshold --> FormatOutput
    FormatOutput --> Predictions
```

**Sources:** [tabular/src/autogluon/tabular/learner/abstract_learner.py:177-230](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:232-283](), [core/src/autogluon/core/trainer/abstract_trainer.py:132-148]()

---

## Model Management and Configuration

### Hyperparameter Configuration

TabularPredictor accepts hyperparameters in multiple formats, which are processed through a preset system.

**Hyperparameter Format Options:**

| Format | Description | Example |
|--------|-------------|---------|
| String preset | Named configuration | `'default'`, `'zeroshot'`, `'light'`, `'multimodal'` |
| Dict (simple) | Single config per model | `{'GBM': {...}, 'CAT': {...}}` |
| Dict (list) | Multiple configs per model | `{'GBM': [{...}, {...}]}` |
| Dict (multi-level) | Stack-level specific | `{1: {'GBM': {...}}, 2: {'CAT': {...}}}` |

**Processing Pipeline:**

```mermaid
graph LR
    UserHP["User Hyperparameters<br/>fit(hyperparameters=...)"]
    
    subgraph "Processing"
        ApplyPresets["Apply Presets<br/>@apply_presets decorator<br/>presets_configs.py"]
        ProcessHP["Process Hyperparameters<br/>process_hyperparameters()<br/>trainer/utils.py"]
        GetPresetModels["Get Preset Models<br/>get_preset_models()<br/>trainer/model_presets/presets.py"]
        CleanModelCfg["Clean Model Config<br/>clean_model_cfg()"]
        ModelFactory["Model Factory<br/>model_factory()"]
    end
    
    subgraph "Output"
        ModelTemplates["List of Model Templates<br/>with hyperparameters"]
    end
    
    UserHP --> ApplyPresets
    ApplyPresets --> ProcessHP
    ProcessHP --> GetPresetModels
    GetPresetModels --> CleanModelCfg
    CleanModelCfg --> ModelFactory
    ModelFactory --> ModelTemplates
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:425-447](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-175](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:284-364]()

### Model Configuration Structure

Each model configuration includes standard hyperparameters plus special `ag_args` directives:

```python
model_config = {
    # Standard hyperparameters (model-specific)
    'num_boost_round': 1000,
    'learning_rate': 0.1,
    
    # AutoGluon-specific arguments
    'ag_args': {
        'name': 'LightGBM_Custom',          # Override default name
        'name_prefix': 'Prefix_',           # Name prefix
        'name_suffix': '_Suffix',           # Name suffix
        'priority': 100,                     # Training priority (higher = earlier)
        'problem_types': ['binary', 'multiclass'],  # Valid problem types
        'disable_in_hpo': False,             # Whether to disable in HPO
        'valid_stacker': True,               # Can be used in stacking
        'valid_base': True,                  # Can be used as base model
        'hyperparameter_tune_kwargs': {...} # HPO configuration
    },
    
    # Ensemble-specific arguments (for bagged models)
    'ag_args_ensemble': {
        'fold_fitting_strategy': 'sequential_local'  # or 'parallel_local'
    },
    
    # Fit-time arguments
    'ag_args_fit': {
        'time_limit': 600
    }
}
```

**Valid `ag_args` Keys:**

| Key | Type | Description |
|-----|------|-------------|
| `name` | `str` | Full model name (overrides all other naming) |
| `name_main` | `str` | Main part of the name (default: model class name) |
| `name_prefix` | `str` | Prefix to prepend to name |
| `name_suffix` | `str` | Suffix to append to name |
| `name_bag_suffix` | `str` | Suffix for bagged version (default: `'_BAG'`) |
| `model_type` | `str` or `type` | Model class or key (e.g., `'GBM'`, `LGBModel`) |
| `priority` | `int` | Training order priority (higher trains first) |
| `problem_types` | `list[str]` | Allowed problem types |
| `disable_in_hpo` | `bool` | Skip this model during hyperparameter optimization |
| `valid_stacker` | `bool` | Whether model can be used in stack levels > 1 |
| `valid_base` | `bool` | Whether model can be used in level 1 |
| `hyperparameter_tune_kwargs` | `dict` | Configuration for HPO |

**Sources:** [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:38-51](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:178-230](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:262-281]()

---

## Training Workflow

### Multi-Level Training Architecture

TabularPredictor supports multi-level stacking where models at level N use predictions from models at level N-1 as additional features.

```mermaid
graph TB
    subgraph "Input Data"
        XTrain["X_train"]
        yTrain["y_train"]
        XVal["X_val (optional)"]
        yVal["y_val (optional)"]
    end
    
    subgraph "Level 1: Base Models"
        L1M1["LightGBM_BAG_L1"]
        L1M2["CatBoost_BAG_L1"]
        L1M3["XGBoost_BAG_L1"]
        L1M4["NeuralNet_BAG_L1"]
        
        L1M1_OOF["OOF Predictions<br/>L1M1"]
        L1M2_OOF["OOF Predictions<br/>L1M2"]
        L1M3_OOF["OOF Predictions<br/>L1M3"]
        L1M4_OOF["OOF Predictions<br/>L1M4"]
    end
    
    subgraph "Level 2: Stack Models"
        L2M1["LightGBM_BAG_L2<br/>(uses L1 OOF + original features)"]
        L2M2["NeuralNet_BAG_L2<br/>(uses L1 OOF + original features)"]
        
        L2M1_OOF["OOF Predictions<br/>L2M1"]
        L2M2_OOF["OOF Predictions<br/>L2M2"]
    end
    
    subgraph "Level 3: Ensemble"
        WE["WeightedEnsemble_L3<br/>(combines L1 + L2 predictions)"]
    end
    
    XTrain --> L1M1
    XTrain --> L1M2
    XTrain --> L1M3
    XTrain --> L1M4
    yTrain --> L1M1
    yTrain --> L1M2
    yTrain --> L1M3
    yTrain --> L1M4
    
    L1M1 --> L1M1_OOF
    L1M2 --> L1M2_OOF
    L1M3 --> L1M3_OOF
    L1M4 --> L1M4_OOF
    
    L1M1_OOF --> L2M1
    L1M2_OOF --> L2M1
    L1M3_OOF --> L2M1
    L1M4_OOF --> L2M1
    XTrain --> L2M1
    yTrain --> L2M1
    
    L1M1_OOF --> L2M2
    L1M2_OOF --> L2M2
    L1M3_OOF --> L2M2
    L1M4_OOF --> L2M2
    XTrain --> L2M2
    yTrain --> L2M2
    
    L2M1 --> L2M1_OOF
    L2M2 --> L2M2_OOF
    
    L1M1_OOF --> WE
    L1M2_OOF --> WE
    L1M3_OOF --> WE
    L1M4_OOF --> WE
    L2M1_OOF --> WE
    L2M2_OOF --> WE
    yTrain --> WE
```

**Key Training Methods:**

| Method | Class | Description |
|--------|-------|-------------|
| `fit()` | `TabularPredictor` | Main entry point, delegates to learner |
| `_fit()` | `DefaultLearner` | Orchestrates data processing and trainer creation |
| `fit()` | `AutoTrainer` | Handles hyperparameter processing and delegates to `train_multi_levels()` |
| `train_multi_levels()` | `AbstractTabularTrainer` | Trains multiple stack levels sequentially |
| `train_single_full()` | `AbstractTabularTrainer` | Trains a single model on full training data |
| `_train_single()` | `AbstractTabularTrainer` | Core single-model training logic |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:425-703](), [tabular/src/autogluon/tabular/learner/default_learner.py:43-178](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:42-166]()

### Bagging and K-Fold Cross-Validation

When `num_bag_folds >= 2`, TabularPredictor trains each model using k-fold bagging:

```mermaid
graph TB
    TrainData["Training Data"]
    
    subgraph "K-Fold Split (k=5)"
        Fold1["Fold 1"]
        Fold2["Fold 2"]
        Fold3["Fold 3"]
        Fold4["Fold 4"]
        Fold5["Fold 5"]
    end
    
    subgraph "Model Training"
        M1["Model on Folds 2,3,4,5<br/>(predict Fold 1)"]
        M2["Model on Folds 1,3,4,5<br/>(predict Fold 2)"]
        M3["Model on Folds 1,2,4,5<br/>(predict Fold 3)"]
        M4["Model on Folds 1,2,3,5<br/>(predict Fold 4)"]
        M5["Model on Folds 1,2,3,4<br/>(predict Fold 5)"]
    end
    
    subgraph "Aggregation"
        BaggedModel["BaggedEnsembleModel<br/>Contains 5 child models"]
        OOFPred["Out-of-Fold Predictions<br/>(full training set)"]
    end
    
    TrainData --> Fold1
    TrainData --> Fold2
    TrainData --> Fold3
    TrainData --> Fold4
    TrainData --> Fold5
    
    Fold2 --> M1
    Fold3 --> M1
    Fold4 --> M1
    Fold5 --> M1
    
    Fold1 --> M2
    Fold3 --> M2
    Fold4 --> M2
    Fold5 --> M2
    
    Fold1 --> M3
    Fold2 --> M3
    Fold4 --> M3
    Fold5 --> M3
    
    Fold1 --> M4
    Fold2 --> M4
    Fold3 --> M4
    Fold5 --> M4
    
    Fold1 --> M5
    Fold2 --> M5
    Fold3 --> M5
    Fold4 --> M5
    
    M1 --> BaggedModel
    M2 --> BaggedModel
    M3 --> BaggedModel
    M4 --> BaggedModel
    M5 --> BaggedModel
    
    M1 --> OOFPred
    M2 --> OOFPred
    M3 --> OOFPred
    M4 --> OOFPred
    M5 --> OOFPred
```

**Bagging Configuration:**

| Parameter | Location | Description |
|-----------|----------|-------------|
| `num_bag_folds` | `fit()` | Number of folds (k), must be >= 2 to enable bagging |
| `num_bag_sets` | `fit()` | Number of times to repeat bagging (default: 1) |
| `ag_args_ensemble.fold_fitting_strategy` | hyperparameters | `'sequential_local'` or `'parallel_local'` |

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:140-212](), [tabular/src/autogluon/tabular/learner/default_learner.py:43-58]()

---

## Model Graph and Dependencies

The trainer maintains a directed acyclic graph (DAG) of model dependencies using NetworkX.

### Model Graph Structure

```mermaid
graph LR
    subgraph "trainer.model_graph (nx.DiGraph)"
        subgraph "Node Attributes"
            ModelName["model_name"]
            Path["path: tuple"]
            Type["type: class"]
            Level["level: int"]
            CanInfer["can_infer: bool"]
            FitTime["fit_time: float"]
            PredTime["predict_time: float"]
            ValScore["val_score: float"]
            StackName["stack_name: str"]
        end
        
        subgraph "Edges"
            Dependency["child_model --> parent_model<br/>(child depends on parent's predictions)"]
        end
    end
    
    subgraph "Example Graph"
        LGB["LightGBM_BAG_L1"]
        CAT["CatBoost_BAG_L1"]
        LGB2["LightGBM_BAG_L2"]
        WE["WeightedEnsemble_L2"]
        
        LGB2 --> LGB
        LGB2 --> CAT
        WE --> LGB
        WE --> CAT
        WE --> LGB2
    end
```

**Key Node Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `path` | `tuple` | Relative path components to model directory |
| `type` | `class` | Model class (e.g., `LGBModel`, `BaggedEnsembleModel`) |
| `level` | `int` | Stack level (1 = base, 2+ = stacker) |
| `can_infer` | `bool` | Whether model can make predictions |
| `fit_time` | `float` | Time spent training the model |
| `predict_time` | `float` | Average prediction time per row |
| `val_score` | `float` | Validation score (in eval_metric) |
| `stack_name` | `str` | Name of the stack (e.g., `'core'`, `'aux'`) |

**Graph Operations:**

| Method | Description |
|--------|-------------|
| `get_minimum_model_set(model)` | Returns all ancestors (dependencies) of a model |
| `get_model_names(level=N)` | Get all models at a specific level |
| `get_max_level(stack_name)` | Get the highest level in a stack |
| `set_model_attribute(model, attr, val)` | Update a model's attribute in the graph |
| `get_model_attribute(model, attr)` | Retrieve a model's attribute from the graph |

**Sources:** [core/src/autogluon/core/trainer/abstract_trainer.py:16-94](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:350-381]()

---

## Prediction and Inference

### Prediction Pipeline

The prediction process transforms input data and routes it through the appropriate models based on the model graph.

```mermaid
graph TB
    Input["Test Data<br/>pd.DataFrame"]
    
    subgraph "TabularPredictor"
        PredictAPI["predict() or<br/>predict_proba()"]
        CheckDecisionThreshold["Check decision_threshold<br/>(binary only)"]
    end
    
    subgraph "AbstractTabularLearner"
        CopyIndex["Copy DataFrame Index"]
        CheckEmpty["Check if Data Empty"]
        TransformFeat["Transform Features<br/>feature_generator.transform()"]
        LoadTrainer["Load Trainer"]
    end
    
    subgraph "AbstractTabularTrainer"
        SelectModel["Select Model<br/>(default: model_best)"]
        LoadModelFromDisk["Load Model from Disk<br/>(if not in models dict)"]
        GetBasePreds["Get Base Model Predictions<br/>(if stacker)"]
        ModelPredict["model.predict()<br/>or model.predict_proba()"]
    end
    
    subgraph "Post-Processing"
        InverseTransformProba["Inverse Transform Proba<br/>label_cleaner.inverse_transform_proba()"]
        ConvertToMulticlass["Convert to Multiclass Format<br/>(binary only, if as_multiclass=True)"]
        GetPredFromProba["Get Pred from Proba<br/>(if predict() called)"]
        ApplyDecisionThreshold["Apply Decision Threshold<br/>(binary classification)"]
        FormatPandas["Format as pandas<br/>(if as_pandas=True)"]
    end
    
    Output["Predictions<br/>pd.Series or pd.DataFrame<br/>or np.ndarray"]
    
    Input --> PredictAPI
    PredictAPI --> CheckDecisionThreshold
    CheckDecisionThreshold --> CopyIndex
    CopyIndex --> CheckEmpty
    CheckEmpty --> TransformFeat
    TransformFeat --> LoadTrainer
    LoadTrainer --> SelectModel
    SelectModel --> LoadModelFromDisk
    LoadModelFromDisk --> GetBasePreds
    GetBasePreds --> ModelPredict
    ModelPredict --> InverseTransformProba
    InverseTransformProba --> ConvertToMulticlass
    ConvertToMulticlass --> GetPredFromProba
    GetPredFromProba --> ApplyDecisionThreshold
    ApplyDecisionThreshold --> FormatPandas
    FormatPandas --> Output
```

**Prediction Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `predict(data, model, as_pandas, transform_features)` | Class labels | Predicted class or regression value |
| `predict_proba(data, model, as_pandas, as_multiclass, transform_features)` | Probabilities | Prediction probabilities (classification) or values (regression) |
| `predict_multi(data, models, as_pandas)` | `dict[str, predictions]` | Predictions from multiple models |
| `predict_proba_multi(data, models, as_pandas, as_multiclass)` | `dict[str, probas]` | Probabilities from multiple models |
| `predict_oof(model, transformed, as_pandas)` | OOF predictions | Out-of-fold predictions from training |
| `predict_proba_oof(model, transformed, as_multiclass, as_pandas)` | OOF probabilities | Out-of-fold probabilities from training |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1056-1202](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:177-230](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:285-368]()

### Decision Threshold Calibration

For binary classification, TabularPredictor supports optimized decision thresholds via `calibrate_decision_threshold()`.

```python
# Default threshold is 0.5
predictor.predict(test_data)  # Uses threshold=0.5

# Calibrate threshold on validation data
predictor.calibrate_decision_threshold()

# Now uses optimized threshold
predictor.predict(test_data)  # Uses calibrated threshold

# Check the threshold
print(predictor.decision_threshold)  # e.g., 0.42

# Manually set threshold
predictor.set_decision_threshold(0.6)
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:322-356](), [tabular/src/autogluon/tabular/predictor/predictor.py:2161-2224]()

---

## Advanced Functionality

### Refit Full

The `refit_full()` method retrains models on the combined training and validation data to potentially improve performance.

```mermaid
graph TB
    OriginalTraining["Original Training"]
    
    subgraph "Original Models"
        M1["LightGBM_BAG_L1<br/>(trained on X_train)"]
        M2["CatBoost_BAG_L1<br/>(trained on X_train)"]
        WE["WeightedEnsemble_L2"]
    end
    
    subgraph "Refit Process"
        Combine["Combine X_train + X_val"]
        RetainModels["Retain Original Models<br/>(for OOF predictions)"]
        TrainFullModels["Train on Combined Data"]
    end
    
    subgraph "Refit Models"
        M1F["LightGBM_BAG_L1_FULL<br/>(trained on X_train + X_val)"]
        M2F["CatBoost_BAG_L1_FULL<br/>(trained on X_train + X_val)"]
        WEF["WeightedEnsemble_L2_FULL"]
    end
    
    subgraph "Model Selection"
        UpdateBest["Update model_best to<br/>_FULL version"]
    end
    
    OriginalTraining --> M1
    OriginalTraining --> M2
    M1 --> WE
    M2 --> WE
    
    M1 --> Combine
    M2 --> Combine
    
    Combine --> RetainModels
    RetainModels --> TrainFullModels
    
    TrainFullModels --> M1F
    TrainFullModels --> M2F
    M1F --> WEF
    M2F --> WEF
    
    M1F --> UpdateBest
    M2F --> UpdateBest
    WEF --> UpdateBest
```

**Refit Configuration:**

| Parameter | Description |
|-----------|-------------|
| `set_best_to_refit_full` | If True, update `model_best` to the refit version |
| `models` | List of models to refit (default: `'best'` for best model and ancestors) |
| `train_data_extra` | Additional data to include in refit training |

**Model Naming Convention:**
- Original: `ModelName_BAG_L1`
- Refit: `ModelName_BAG_L1_FULL`

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1459-1569]()

### Distillation

Distillation trains simpler student models to mimic the predictions of complex teacher models, trading accuracy for speed.

```mermaid
graph TB
    subgraph "Teacher Models"
        T1["LightGBM_BAG_L1"]
        T2["CatBoost_BAG_L1"]
        T3["NeuralNet_BAG_L1"]
        TWE["WeightedEnsemble_L2<br/>(teacher ensemble)"]
    end
    
    subgraph "Generate Soft Labels"
        TrainData["X_train"]
        TeacherPreds["Teacher Predictions<br/>(soft probabilities)"]
        AugmentData["Augment Data<br/>(optional)"]
    end
    
    subgraph "Student Training"
        StudentModels["Student Models<br/>(simpler/faster)<br/>trained on soft labels"]
        S1["LightGBM_DSTL"]
        S2["RandomForest_DSTL"]
    end
    
    T1 --> TWE
    T2 --> TWE
    T3 --> TWE
    
    TrainData --> TWE
    TWE --> TeacherPreds
    TeacherPreds --> AugmentData
    AugmentData --> StudentModels
    StudentModels --> S1
    StudentModels --> S2
```

**Distillation Parameters:**

| Parameter | Description |
|-----------|-------------|
| `teacher_model` | Teacher model name (default: `model_best`) |
| `augment_method` | Data augmentation method (`'spunge'`, `'munge'`, etc.) |
| `augment_args` | Arguments for augmentation (e.g., `{'size_factor': 2.0}`) |
| `hyperparameters` | Student model hyperparameters |
| `time_limit` | Time limit for distillation |

**Distillation Process:**
1. Teacher generates soft labels (prediction probabilities)
2. Optionally augment training data using techniques like SPUNGE
3. Train student models using soft labels as targets
4. Students learn to mimic teacher's probabilistic outputs

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1571-1705](), [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py:20-89]()

### Feature Importance

TabularPredictor provides multiple methods to compute feature importance:

| Method | Type | Description |
|--------|------|-------------|
| `feature_importance()` | Permutation | Permutes each feature and measures score degradation |
| `get_model_feature_importance()` | Native | Uses model's built-in feature importance (if available) |

**Permutation Feature Importance:**

```python
# Compute feature importance with statistical significance
fi = predictor.feature_importance(data=test_data)

# Result columns:
# - importance: Mean decrease in score
# - stddev: Standard deviation across permutations
# - p_value: Statistical significance
# - n: Number of permutations
# - p99_high/p99_low: 99% confidence interval
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1707-1822](), [tabular/src/autogluon/tabular/predictor/predictor.py:1824-1895]()

---

## Model Persistence and Loading

### Save and Load Architecture

```mermaid
graph TB
    subgraph "Predictor Directory Structure"
        PredictorPath["predictor.path/<br/>(e.g., AutogluonModels/ag-20231201_120000/)"]
        
        subgraph "Predictor Files"
            PredictorPkl["predictor.pkl<br/>(TabularPredictor state)"]
            VersionTxt["version.txt<br/>(AutoGluon version)"]
            MetadataJson["metadata.json<br/>(system info)"]
        end
        
        subgraph "Learner Files"
            LearnerPkl["learner.pkl<br/>(AbstractTabularLearner state)"]
            FeatureGenPkl["utils/feature_generator.pkl<br/>(PipelineFeatureGenerator)"]
            LabelCleanerPkl["utils/label_cleaner.pkl<br/>(LabelCleaner)"]
        end
        
        subgraph "Trainer Files"
            TrainerPkl["models/trainer.pkl<br/>(AbstractTabularTrainer state)"]
            InfoPkl["models/info.pkl<br/>(Trainer metadata)"]
            InfoJson["models/info.json<br/>(Human-readable metadata)"]
        end
        
        subgraph "Model Files"
            Model1["models/LightGBM_BAG_L1/<br/>model.pkl, info.pkl"]
            Model2["models/CatBoost_BAG_L1/<br/>model.pkl, info.pkl"]
            Model3["models/WeightedEnsemble_L2/<br/>model.pkl, info.pkl"]
        end
        
        subgraph "Cached Data (optional)"
            CachedX["utils/data/X.pkl"]
            CachedY["utils/data/y.pkl"]
            CachedXVal["utils/data/X_val.pkl"]
            CachedYVal["utils/data/y_val.pkl"]
        end
    end
    
    PredictorPath --> PredictorPkl
    PredictorPath --> VersionTxt
    PredictorPath --> MetadataJson
    PredictorPath --> LearnerPkl
    PredictorPath --> FeatureGenPkl
    PredictorPath --> LabelCleanerPkl
    PredictorPath --> TrainerPkl
    PredictorPath --> InfoPkl
    PredictorPath --> InfoJson
    PredictorPath --> Model1
    PredictorPath --> Model2
    PredictorPath --> Model3
    PredictorPath --> CachedX
    PredictorPath --> CachedY
    PredictorPath --> CachedXVal
    PredictorPath --> CachedYVal
```

**Key Persistence Methods:**

| Method | Class | Description |
|--------|-------|-------------|
| `save()` | `TabularPredictor` | Saves predictor, calls learner.save() |
| `load(path)` | `TabularPredictor` (classmethod) | Loads predictor from disk |
| `save()` | `AbstractTabularLearner` | Saves learner, feature_generator, label_cleaner |
| `load(path)` | `AbstractTabularLearner` (classmethod) | Loads learner from disk |
| `save()` | `AbstractTabularTrainer` | Saves trainer and model_graph |
| `load(path)` | `AbstractTabularTrainer` (classmethod) | Loads trainer from disk |
| `save()` | `AbstractModel` | Saves individual model |
| `load(path)` | `AbstractModel` (classmethod) | Loads individual model |

**Version Compatibility:**

TabularPredictor saves version information and performs compatibility checks on load:

```python
# Version saved in version.txt
predictor._save_version_file()

# Version checked on load
version_in_file = predictor._load_version_file(path=path)
check_saved_predictor_version(version_in_file, __version__)
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:2529-2640](), [tabular/src/autogluon/tabular/predictor/predictor.py:2642-2762](), [core/src/autogluon/core/trainer/abstract_trainer.py:150-187]()

### Clone and Clone for Deployment

TabularPredictor supports cloning for backup or deployment purposes:

| Method | Description | Use Case |
|--------|-------------|----------|
| `clone(path)` | Full copy of predictor | Backup or experimentation |
| `clone_for_deployment(path)` | Minimal copy (removes training artifacts) | Production deployment |

**Differences:**

| Aspect | `clone()` | `clone_for_deployment()` |
|--------|-----------|--------------------------|
| Training artifacts | Preserved | Removed |
| OOF predictions | Preserved | Removed |
| Cached data | Preserved | Removed |
| All models | Preserved | Only best model + ancestors |
| `refit_full()` support | Yes | No |
| Disk usage | Higher | Lower (typically 2-4x smaller) |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:2883-2962](), [tabular/src/autogluon/tabular/predictor/predictor.py:2964-3077]()

---

## Leaderboard and Model Inspection

### Leaderboard

The `leaderboard()` method provides a comprehensive view of all trained models and their performance.

```python
# Basic leaderboard on test data
lb = predictor.leaderboard(data=test_data)

# Leaderboard with extra information
lb_extra = predictor.leaderboard(data=test_data, extra_info=True)

# Leaderboard with additional metrics
lb_metrics = predictor.leaderboard(
    data=test_data, 
    extra_metrics=['accuracy', 'roc_auc', 'f1']
)

# Leaderboard without scoring (for production data without labels)
lb_no_score = predictor.leaderboard(data=test_data_no_labels, skip_score=True)
```

**Standard Leaderboard Columns:**

| Column | Description |
|--------|-------------|
| `model` | Model name |
| `score_test` | Test score (in eval_metric) |
| `score_val` | Validation score (in eval_metric) |
| `pred_time_test` | Prediction time on test data (seconds) |
| `pred_time_val` | Prediction time on validation data (seconds) |
| `fit_time` | Training time (seconds) |
| `pred_time_test_marginal` | Marginal prediction time (excluding dependencies) |
| `pred_time_val_marginal` | Marginal validation prediction time |
| `fit_time_marginal` | Marginal fit time (excluding dependencies) |
| `stack_level` | Stack level (1 = base, 2+ = stacker) |
| `can_infer` | Whether model can make predictions |
| `fit_order` | Order in which model was trained |

**Extra Info Columns:**

| Column | Description |
|--------|-------------|
| `num_features` | Number of input features |
| `num_models` | Number of child models (for ensembles) |
| `num_models_w_ancestors` | Number of models including all ancestors |
| `memory_size` | Model size in memory (bytes) |
| `memory_size_w_ancestors` | Memory size including ancestors |
| `memory_size_min` | Minimum memory size needed (for bagged models) |
| `num_ancestors` | Number of ancestor models |
| `num_descendants` | Number of descendant models |
| `model_type` | Model class name |
| `hyperparameters` | Model hyperparameters (dict) |
| `hyperparameters_fit` | Actual hyperparameters used during fit |
| `ag_args_fit` | AutoGluon-specific fit arguments |
| `features` | List of feature names used |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1254-1441]()

### Model Information Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `model_names()` | `list[str]` | All model names |
| `model_best` | `str` | Name of the best model |
| `model_refit_map()` | `dict[str, str]` | Mapping of original models to refit versions |
| `info()` | `dict` | Comprehensive predictor information |
| `model_info(model)` | `dict` | Detailed information about a specific model |
| `model_hyperparameters(model)` | `dict` | Hyperparameters of a specific model |
| `get_model_names_persisted()` | `list[str]` | Models currently loaded in memory |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1204-1252](), [tabular/src/autogluon/tabular/predictor/predictor.py:2226-2455]()

---

