<!-- source: DeepWiki mcp.deepwiki.com · repo autogluon/autogluon · page 2 Core Infrastructure · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/models/abstract/abstract_model.py](core/src/autogluon/core/models/abstract/abstract_model.py)
- [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py](core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py)
- [core/src/autogluon/core/trainer/abstract_trainer.py](core/src/autogluon/core/trainer/abstract_trainer.py)
- [core/src/autogluon/core/utils/utils.py](core/src/autogluon/core/utils/utils.py)
- [tabular/src/autogluon/tabular/learner/abstract_learner.py](tabular/src/autogluon/tabular/learner/abstract_learner.py)
- [tabular/src/autogluon/tabular/learner/default_learner.py](tabular/src/autogluon/tabular/learner/default_learner.py)
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py](tabular/src/autogluon/tabular/models/catboost/catboost_model.py)
- [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py](tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py)
- [tabular/src/autogluon/tabular/models/knn/knn_model.py](tabular/src/autogluon/tabular/models/knn/knn_model.py)
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py](tabular/src/autogluon/tabular/models/lgb/lgb_model.py)
- [tabular/src/autogluon/tabular/models/lr/lr_model.py](tabular/src/autogluon/tabular/models/lr/lr_model.py)
- [tabular/src/autogluon/tabular/models/rf/rf_model.py](tabular/src/autogluon/tabular/models/rf/rf_model.py)
- [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py](tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py)
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py](tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py)
- [tabular/src/autogluon/tabular/predictor/predictor.py](tabular/src/autogluon/tabular/predictor/predictor.py)
- [tabular/src/autogluon/tabular/trainer/abstract_trainer.py](tabular/src/autogluon/tabular/trainer/abstract_trainer.py)
- [tabular/src/autogluon/tabular/trainer/auto_trainer.py](tabular/src/autogluon/tabular/trainer/auto_trainer.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets.py](tabular/src/autogluon/tabular/trainer/model_presets/presets.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py](tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py)
- [tabular/tests/unittests/test_tabular.py](tabular/tests/unittests/test_tabular.py)

</details>



## Purpose and Scope

This page introduces AutoGluon's core infrastructure—the shared abstractions and utilities that underpin all three predictor types (Tabular, TimeSeries, MultiModal). At the heart of this infrastructure is `AbstractModel`, a universal interface that enables polymorphic handling of all model types across the framework.

**What This Page Covers:**
- High-level architecture of the model system and trainer abstraction
- How core components support all three predictor types
- Overview of the class hierarchy and key abstractions
- Model lifecycle from initialization through persistence

**Detailed Documentation:**
- For comprehensive documentation of model interfaces and lifecycle, see [Model Interface and Abstraction](#2.1)
- For resource management, configuration systems, and hyperparameter handling, see [Resource Management and Configuration](#2.2)  
- For ensemble model architectures, bagging, and stacking details, see [Ensemble Methods](#2.3)

## Class Hierarchy and Abstractions

The model system is built on a layered abstraction hierarchy that provides increasing specialization from generic interfaces to concrete implementations:

### Abstract Base Classes

```mermaid
graph TB
    subgraph "Core Abstractions"
        Taggable["Taggable<br/>Tag system for capabilities"]
        Tunable["Tunable<br/>HPO interface"]
        ModelBase["ModelBase<br/>Basic model contract"]
    end
    
    subgraph "Universal Interface"
        AbstractModel["AbstractModel<br/>fit/predict/save/load<br/>preprocessing/scoring"]
    end
    
    subgraph "Specializations"
        AbstractNNModel["AbstractNeuralNetworkModel<br/>Neural network specifics"]
    end
    
    subgraph "Ensemble Meta-Models"
        BaggedModel["BaggedEnsembleModel<br/>K-fold bagging wrapper"]
        StackerModel["StackerEnsembleModel<br/>Multi-layer stacking"]
        WeightedModel["WeightedEnsembleModel<br/>Greedy selection"]
    end
    
    subgraph "Concrete Base Models"
        LGB["LGBModel"]
        XGB["XGBoostModel"]
        CAT["CatBoostModel"]
        RF["RFModel"]
        NN_FASTAI["NNFastAiTabularModel"]
        NN_TORCH["TabularNeuralNetTorchModel"]
        KNN["KNNModel"]
        LR["LinearModel"]
    end
    
    Taggable --> ModelBase
    Tunable --> AbstractModel
    ModelBase --> AbstractModel
    AbstractModel --> AbstractNNModel
    AbstractModel --> BaggedModel
    AbstractModel --> StackerModel
    AbstractModel --> WeightedModel
    AbstractModel --> LGB
    AbstractModel --> XGB
    AbstractModel --> CAT
    AbstractModel --> RF
    AbstractNNModel --> NN_FASTAI
    AbstractNNModel --> NN_TORCH
    AbstractModel --> KNN
    AbstractModel --> LR
    
    BaggedModel -.->|"wraps any"| AbstractModel
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:57-170]()

### Taggable Abstraction

The `Taggable` class provides a tag system that allows models to declare their capabilities and constraints. Tags are key-value pairs used to identify model functionality.

```mermaid
graph LR
    Taggable["Taggable"]
    ClassTags["_class_tags()<br/>Fixed class-level tags"]
    InstanceTags["_more_tags()<br/>Instance-level tags"]
    GetTags["_get_tags()<br/>Merged tag dictionary"]
    
    Taggable --> ClassTags
    Taggable --> InstanceTags
    Taggable --> GetTags
    
    ClassTags --> Examples1["can_estimate_memory_usage_static<br/>supports_learning_curves"]
    InstanceTags --> Examples2["valid_oof<br/>can_refit_full"]
```

**Key Tags:**
- `can_estimate_memory_usage_static`: Model can estimate memory before fitting
- `valid_oof`: Model can produce out-of-fold predictions
- `can_refit_full`: Model can be refit on full data without validation
- `supports_learning_curves`: Model supports learning curve generation

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:57-99]()

### Tunable Abstraction

The `Tunable` class provides the interface for hyperparameter optimization. All models that support HPO implement these methods:

| Method | Purpose |
|--------|---------|
| `estimate_memory_usage()` | Return estimated memory usage in bytes |
| `get_minimum_resources()` | Return minimum CPU/GPU requirements |
| `get_params()` | Return clean copy of constructor parameters |
| `hyperparameter_tune()` | Execute hyperparameter optimization |

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:103-130]()

### ModelBase Contract

The `ModelBase` abstract class defines the core contract that all models must implement:

```python
# Required attributes
self.name: str           # Model identifier
self.path: str           # Model artifact directory

# Required methods
fit()                    # Train the model
predict()                # Generate predictions
save()                   # Persist model to disk
load()                   # Restore model from disk
rename()                 # Update model name and path
get_info()              # Return model metadata
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:132-167]()

## AbstractModel: The Universal Interface

The `AbstractModel` class extends `ModelBase` and `Tunable` to provide a comprehensive model interface used across all AutoGluon modules. Every model in the framework inherits from this class.

### Key Attributes

```mermaid
graph TB
    subgraph "Problem Specification"
        problem_type["problem_type<br/>binary/multiclass/regression/quantile"]
        num_classes["num_classes<br/>Number of classes"]
        eval_metric["eval_metric<br/>Primary evaluation metric"]
        stopping_metric["stopping_metric<br/>Early stopping metric"]
    end
    
    subgraph "Feature Management"
        features["features<br/>External feature list"]
        feature_metadata["feature_metadata<br/>FeatureMetadata object"]
        features_internal["_features_internal<br/>Internal feature list"]
        feature_metadata_int["_feature_metadata<br/>Internal metadata"]
    end
    
    subgraph "Model State"
        model["model<br/>Fitted model object"]
        params["params<br/>Hyperparameters"]
        params_aux["params_aux<br/>Auxiliary params"]
        params_trained["params_trained<br/>Post-fit params"]
    end
    
    subgraph "Timing and Scoring"
        fit_time["fit_time<br/>Training seconds"]
        predict_time["predict_time<br/>Inference seconds"]
        val_score["val_score<br/>Validation score"]
    end
    
    subgraph "Resource Usage"
        fit_num_cpus["fit_num_cpus<br/>CPUs used"]
        fit_num_gpus["fit_num_gpus<br/>GPUs used"]
    end
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:219-286]()

### Core Methods

The universal interface provides these polymorphic methods that work identically across all model types:

```mermaid
graph TB
    subgraph "Training"
        fit["fit(X, y, **kwargs)<br/>Train model"]
        initialize["initialize(**kwargs)<br/>Setup before training"]
        preprocess["preprocess(X, **kwargs)<br/>Data transformation"]
    end
    
    subgraph "Inference"
        predict["predict(X, **kwargs)<br/>Class/value predictions"]
        predict_proba["predict_proba(X, **kwargs)<br/>Probability predictions"]
        score["score(X, y, **kwargs)<br/>Evaluate performance"]
    end
    
    subgraph "Persistence"
        save["save(path=None)<br/>Serialize to disk"]
        load["load(path)<br/>Deserialize from disk"]
    end
    
    subgraph "Introspection"
        get_info["get_info()<br/>Model metadata"]
        get_params["get_params()<br/>Hyperparameters"]
        get_memory_size["get_memory_size()<br/>RAM usage"]
    end
    
    subgraph "Special Methods"
        compute_feature_importance["compute_feature_importance()<br/>Feature rankings"]
        hyperparameter_tune["hyperparameter_tune()<br/>HPO execution"]
        convert_to_template["convert_to_template()<br/>Unfitted copy"]
    end
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:152-157](), [core/src/autogluon/core/models/abstract/abstract_model.py:1000-1300]()

### Model Registration System

Models declare their identity through class attributes that are used for automatic registration:

```python
class LGBModel(AbstractModel):
    ag_key = "GBM"                      # Unique identifier
    ag_name = "LightGBM"                # Display name
    ag_priority = 90                    # Training priority (higher = earlier)
    ag_priority_by_problem_type = {     # Problem-specific priorities
        SOFTCLASS: 100
    }
```

These attributes allow the framework to automatically discover and configure models without explicit registration code.

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:43-48](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:32-34](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:36-41]()

## Model Lifecycle

### Initialization Phase

```mermaid
sequenceDiagram
    participant User
    participant Model as "AbstractModel Instance"
    participant Init as "initialize()"
    participant Preprocess as "_preprocess_set_features()"
    
    User->>Model: Create model instance
    Note over Model: Not yet initialized<br/>_is_initialized = False
    
    User->>Model: fit(X, y, **kwargs)
    Model->>Init: initialize(X, y, **kwargs)
    
    Init->>Init: _infer_problem_type(y)
    Init->>Init: _infer_num_classes(y)
    Init->>Init: _init_params_aux()
    Init->>Init: _init_params()
    Init->>Init: init_random_seed()
    
    Init->>Preprocess: _preprocess_set_features(X)
    Preprocess->>Preprocess: Infer feature_metadata
    Preprocess->>Preprocess: Filter valid features
    Preprocess->>Preprocess: Drop unique value features
    
    Note over Model: _is_initialized = True
```

**Key Steps:**

1. **Problem Type Inference**: Automatically determines if task is binary, multiclass, regression, or quantile based on target labels
2. **Parameter Initialization**: Sets default hyperparameters and merges with user-specified values
3. **Feature Discovery**: Analyzes input data to identify feature types and valid features
4. **Random Seed Setup**: Ensures reproducibility across training runs

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:698-740](), [core/src/autogluon/core/models/abstract/abstract_model.py:590-652]()

### Training Phase

```mermaid
graph TB
    subgraph "Public Interface"
        fit["fit(X, y, X_val, y_val, **kwargs)"]
    end
    
    subgraph "Preprocessing Pipeline"
        validate["validate_fit_args()<br/>Check inputs"]
        preprocess_args["_preprocess_fit_args()<br/>Adjust time limits"]
        validate_memory["_validate_fit_memory_usage()<br/>Check OOM risk"]
        preprocess_data["preprocess(X)<br/>Transform features"]
    end
    
    subgraph "Model Training"
        fit_internal["_fit(X, y, **kwargs)<br/>Model-specific training"]
    end
    
    subgraph "Post-Fit Actions"
        compile["_compile(compiler)<br/>Optional optimization"]
        calc_predict_time["Calculate predict_1_time<br/>Inference benchmarking"]
        save_model["save()<br/>Persist artifacts"]
    end
    
    fit --> validate
    validate --> preprocess_args
    preprocess_args --> validate_memory
    validate_memory --> preprocess_data
    preprocess_data --> fit_internal
    fit_internal --> compile
    compile --> calc_predict_time
    calc_predict_time --> save_model
```

**Critical Aspects:**

- **Memory Validation**: Before training, estimates memory usage and raises `NotEnoughMemoryError` if insufficient RAM available
- **Time Limit Enforcement**: Monitors elapsed time and raises `TimeLimitExceeded` if budget exhausted
- **Preprocessing**: Applies feature transformations, missing value handling, and type conversions
- **Model-Specific Training**: Each model implements `_fit()` with its specific training logic

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:1000-1150]()

### Prediction Phase

```mermaid
graph TB
    subgraph "Entry Points"
        predict["predict(X, **kwargs)"]
        predict_proba["predict_proba(X, **kwargs)"]
    end
    
    subgraph "Preprocessing"
        preprocess_nonadapt["_preprocess_nonadaptive(X)<br/>Stateless transforms"]
        preprocess_adapt["_preprocess(X)<br/>Stateful transforms"]
    end
    
    subgraph "Inference"
        predict_proba_int["_predict_proba(X)<br/>Model-specific inference"]
        normalize["normalize_pred_probas()<br/>Probability adjustment"]
    end
    
    subgraph "Post-Processing"
        get_pred_from_proba["get_pred_from_proba()<br/>Class predictions"]
        apply_temperature["apply_temperature_scaling()<br/>Calibration"]
    end
    
    predict --> preprocess_nonadapt
    predict_proba --> preprocess_nonadapt
    preprocess_nonadapt --> preprocess_adapt
    preprocess_adapt --> predict_proba_int
    predict_proba_int --> normalize
    normalize --> apply_temperature
    apply_temperature --> get_pred_from_proba
```

**Two-Stage Preprocessing:**

1. **Non-adaptive preprocessing** (`_preprocess_nonadaptive`): Stateless operations like column reordering that produce identical output regardless of model state. In bagged ensembles, executed once before distributing to child models.

2. **Adaptive preprocessing** (`_preprocess`): Stateful operations like normalization that depend on training data statistics. Executed separately for each child model in bagged ensembles.

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:547-589](), [core/src/autogluon/core/models/abstract/abstract_model.py:1313-1450]()

### Persistence Phase

Models implement save/load operations that persist all necessary state to disk:

```mermaid
graph TB
    subgraph "Save Operation"
        save["save(path=None)"]
        create_dir["Create model directory"]
        save_pkl["Save pickled state<br/>model.pkl"]
        save_info_pkl["Save info dict<br/>info.pkl"]
        save_info_json["Save info JSON<br/>info.json"]
        save_model_specific["Model-specific artifacts<br/>e.g. xgb.ubj, model-internals.pkl"]
    end
    
    subgraph "Load Operation"
        load["load(path, reset_paths)"]
        load_pkl["Load pickled state"]
        load_model_specific["Load model artifacts"]
        reset["reset_paths=True?"]
        update_paths["Update self.path attributes"]
    end
    
    save --> create_dir
    create_dir --> save_pkl
    save_pkl --> save_info_pkl
    save_info_pkl --> save_info_json
    save_info_json --> save_model_specific
    
    load --> load_pkl
    load_pkl --> load_model_specific
    load_model_specific --> reset
    reset -->|Yes| update_paths
```

**Standard Files:**

| File | Content |
|------|---------|
| `model.pkl` | Pickled model state (everything except `self.model`) |
| `info.pkl` | Metadata dictionary (pickle format) |
| `info.json` | Metadata dictionary (JSON format) |
| Model-specific | Additional artifacts (e.g., `xgb.ubj`, `model-internals.pkl`) |

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:1751-1850](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:328-348](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:525-561]()

## Hyperparameter Management

### Parameter Types

AutoGluon models distinguish between three parameter categories:

```mermaid
graph TB
    subgraph "User Input"
        hyperparameters["hyperparameters dict"]
    end
    
    subgraph "Parsed Parameters"
        params["params<br/>Model-specific hyperparameters"]
        params_aux["params_aux<br/>Framework-level parameters"]
    end
    
    subgraph "Parsing Logic"
        init_user["_init_user_params()"]
        ag_args_fit["Look for 'ag_args_fit' key"]
        ag_prefix["Look for 'ag.' prefix"]
    end
    
    subgraph "Post-Training"
        params_trained["params_trained<br/>Actual values used"]
    end
    
    hyperparameters --> init_user
    init_user --> ag_args_fit
    init_user --> ag_prefix
    ag_args_fit --> params_aux
    ag_prefix --> params_aux
    init_user --> params
    
    params --> Training["fit()"]
    params_aux --> Training
    Training --> params_trained
```

**Parameter Categories:**

1. **`params`**: Model-specific hyperparameters passed to the underlying model implementation (e.g., `num_boost_round`, `learning_rate`)

2. **`params_aux`**: AutoGluon framework parameters that control model behavior (e.g., `num_cpus`, `max_memory_usage_ratio`, `valid_raw_types`)

3. **`params_trained`**: Values actually used after training (e.g., `num_boost_round` may be reduced by early stopping)

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:287-358](), [core/src/autogluon/core/models/abstract/abstract_model.py:359-399]()

### Auxiliary Parameters

The `params_aux` dictionary controls AutoGluon-specific behavior:

```python
{
    'max_memory_usage_ratio': 1.0,        # Ratio of available memory to use
    'max_time_limit_ratio': 1.0,          # Ratio of time limit to use
    'max_time_limit': None,                # Absolute max time limit
    'min_time_limit': 0,                   # Absolute min time limit
    'valid_raw_types': None,               # Feature types to keep
    'valid_special_types': None,           # Special types to keep
    'ignored_type_group_special': None,    # Special types to drop
    'ignored_type_group_raw': None,        # Raw types to drop
    'get_features_kwargs': None,           # Feature filtering args
    'predict_1_batch_size': None,          # Batch size for timing
    'temperature_scalar': None,            # Calibration parameter
    'num_cpus': None,                      # CPU allocation
    'num_gpus': None,                      # GPU allocation
}
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:468-499]()

## Feature Preprocessing System

### Feature Metadata

Models use `FeatureMetadata` objects to track feature types and apply appropriate transformations:

```mermaid
graph TB
    subgraph "Feature Discovery"
        X_train["Training Data X"]
        infer["_infer_feature_metadata(X)"]
        metadata["FeatureMetadata object"]
    end
    
    subgraph "Feature Type Maps"
        type_map_raw["type_map_raw<br/>bool, int, float, category, object"]
        type_map_special["type_map_special<br/>text, datetime, etc."]
        type_group_map_raw["type_group_map_raw<br/>Groups by raw type"]
        type_group_map_special["type_group_map_special<br/>Groups by special type"]
    end
    
    subgraph "Feature Filtering"
        get_features["get_features(**kwargs)<br/>Filter by type constraints"]
        valid_features["List of valid features"]
    end
    
    subgraph "Feature Preprocessing"
        preprocess["_preprocess(X)"]
        model_specific["Model-specific transforms"]
    end
    
    X_train --> infer
    infer --> metadata
    metadata --> type_map_raw
    metadata --> type_map_special
    metadata --> type_group_map_raw
    metadata --> type_group_map_special
    
    metadata --> get_features
    get_features --> valid_features
    valid_features --> preprocess
    preprocess --> model_specific
```

**Type System:**

- **Raw Types**: Basic pandas/numpy types (`R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY`, `R_OBJECT`, `R_DATETIME`)
- **Special Types**: Inferred semantic types (`S_TEXT_NGRAM`, `S_TEXT_AS_CATEGORY`, `S_TEXT_SPECIAL`, `S_BOOL`)

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:590-662]()

### Model-Specific Preprocessing

Each model type declares which feature types it can handle:

| Model | Valid Raw Types | Preprocessing |
|-------|----------------|---------------|
| LGBModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Category encoding, NaN handling |
| XGBoostModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | One-hot encoding (optional), NaN handling |
| CatBoostModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Native category support, NaN as "__NaN__" |
| RFModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Label encoding, fillna(0) |
| NNFastAiTabularModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Categorify, normalization |
| TabularNeuralNetTorchModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Custom preprocessing, embedding |
| KNNModel | `R_INT`, `R_FLOAT` | fillna(0), to_numpy(float32) |
| LinearModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | StandardScaler, QuantileTransformer, TfidfVectorizer |

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:429-480](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:50-76](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:60-72](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:74-84](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:160-228](), [tabular/src/autogluon/tabular/models/knn/knn_model.py:53-56](), [tabular/src/autogluon/tabular/models/lr/lr_model.py:110-156]()

## Polymorphic Design Patterns

### Uniform Interface Example

The polymorphic design allows treating all models identically regardless of implementation:

```python
# All models share the same interface
models = [
    LGBModel(name='lgb'),
    XGBoostModel(name='xgb'),
    NNFastAiTabularModel(name='nn'),
    BaggedEnsembleModel(model_base=RFModel(), name='bagged_rf')
]

for model in models:
    # Same interface for all models
    model.fit(X_train, y_train, X_val=X_val, y_val=y_val, time_limit=60)
    predictions = model.predict_proba(X_test)
    score = model.score(X_test, y_test)
    model.save()
    info = model.get_info()
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:152-157]()

### Template Pattern for Model Creation

Models can be cloned as templates (unfitted copies) for bagging or HPO:

```mermaid
graph LR
    Original["Fitted Model"]
    Template["convert_to_template()"]
    Unfitted["Unfitted Copy<br/>Same hyperparameters<br/>No trained model"]
    
    Original --> Template
    Template --> Unfitted
    Unfitted --> Fold1["Fold 1 Model"]
    Unfitted --> Fold2["Fold 2 Model"]
    Unfitted --> Fold3["Fold 3 Model"]
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:1988-2021]()

## Ensemble Model Architecture

Ensemble models inherit from `AbstractModel` and wrap other `AbstractModel` instances, enabling recursive composition:

```mermaid
graph TB
    subgraph "Ensemble Models"
        Bagged["BaggedEnsembleModel<br/>Wraps N copies of base model<br/>K-fold or LOO strategy"]
        Stacker["StackerEnsembleModel<br/>Trains on OOF predictions<br/>Multi-layer stacking"]
        Weighted["WeightedEnsembleModel<br/>Greedy weight optimization<br/>Combines model predictions"]
    end
    
    subgraph "Wrapped Models"
        Base1["Base Model 1<br/>AbstractModel"]
        Base2["Base Model 2<br/>AbstractModel"]
        Base3["Base Model 3<br/>AbstractModel"]
    end
    
    subgraph "Recursive Composition"
        BaggedStacker["BaggedEnsembleModel<br/>wrapping<br/>StackerEnsembleModel"]
    end
    
    Bagged -.->|wraps| Base1
    Stacker -.->|wraps| Base2
    Weighted -.->|combines| Base3
    
    BaggedStacker -.->|outer| Bagged
    Bagged -.->|inner| Stacker
```

**Key Properties:**

- Ensemble models are themselves `AbstractModel` instances
- They can wrap any other `AbstractModel`, including other ensembles
- This enables complex architectures like bagged stackers
- All ensembles expose the same `fit/predict/save/load` interface

**Sources:** [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:43-100]()

For detailed documentation of ensemble architectures, see [Ensemble Methods](#2.3).

## Resource Management Overview

Models implement resource awareness through several methods:

```mermaid
graph TB
    subgraph "Resource Estimation"
        estimate_mem["estimate_memory_usage(X)<br/>Predict peak RAM usage"]
        estimate_static["estimate_memory_usage_static(X)<br/>Estimate before instantiation"]
        get_min_res["get_minimum_resources()<br/>Minimum CPU/GPU needed"]
        get_default_res["_get_default_resources()<br/>Default CPU/GPU allocation"]
        get_max_res["_get_maximum_resources()<br/>Maximum CPU/GPU allowed"]
    end
    
    subgraph "Validation"
        validate_mem["_validate_fit_memory_usage()<br/>Check OOM risk before fit"]
    end
    
    subgraph "Tracking"
        fit_num_cpus["fit_num_cpus<br/>Actual CPUs used"]
        fit_num_gpus["fit_num_gpus<br/>Actual GPUs used"]
    end
    
    estimate_mem --> validate_mem
    estimate_static --> validate_mem
    get_min_res --> Scheduling["Resource Scheduling"]
    get_default_res --> Scheduling
    get_max_res --> Scheduling
```

**Memory Estimation Examples:**

- **LGBModel**: `data_size * 5 + histogram_cache + model_size`
- **XGBoostModel**: `data_size * 7 + histogram_cache + model_size`
- **CatBoostModel**: `data_size * 5 + histogram_cache + baseline`
- **RFModel**: `num_estimators * num_trees_per_estimator * 1MB per 60K rows`
- **KNNModel**: `data_size * 3.6` (stores all training data)

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:77-130](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:256-306](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:74-117](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:138-172](), [tabular/src/autogluon/tabular/models/knn/knn_model.py:111-129]()

For comprehensive resource management documentation, see [Resource Management and Configuration](#2.2).

---

