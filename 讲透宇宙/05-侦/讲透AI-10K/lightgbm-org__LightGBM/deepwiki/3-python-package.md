<!-- source: DeepWiki mcp.deepwiki.com · repo lightgbm-org/LightGBM · page 3 Python Package · fetched 2026-11-19 -->

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python-package/lightgbm/basic.py](python-package/lightgbm/basic.py)
- [python-package/lightgbm/callback.py](python-package/lightgbm/callback.py)
- [python-package/lightgbm/compat.py](python-package/lightgbm/compat.py)
- [python-package/lightgbm/dask.py](python-package/lightgbm/dask.py)
- [python-package/lightgbm/engine.py](python-package/lightgbm/engine.py)
- [python-package/lightgbm/sklearn.py](python-package/lightgbm/sklearn.py)
- [tests/python_package_test/test_basic.py](tests/python_package_test/test_basic.py)
- [tests/python_package_test/test_callback.py](tests/python_package_test/test_callback.py)
- [tests/python_package_test/test_dask.py](tests/python_package_test/test_dask.py)
- [tests/python_package_test/test_engine.py](tests/python_package_test/test_engine.py)
- [tests/python_package_test/test_sklearn.py](tests/python_package_test/test_sklearn.py)
- [tests/python_package_test/utils.py](tests/python_package_test/utils.py)

</details>



The Python package provides the primary user-facing interface for LightGBM, wrapping the C++ core engine through the C API. It implements multiple interaction paradigms including functional training API, scikit-learn compatible estimators, and distributed training via Dask.

For information about the underlying C API and GBDT implementation, see [C API and GBDT Implementation](#2.1). For the R package interface, see [R Package](#4). For distributed computing framework integrations, see [Distributed Computing](#7).

## Package Architecture

The Python package is organized into focused modules, each handling a specific aspect of the user interface:

```mermaid
graph TB
    subgraph "User Entry Points"
        TrainFunc["lightgbm.train()<br/>Functional API"]
        SklearnAPI["LGBMClassifier/Regressor/Ranker<br/>Scikit-learn API"]
        DaskAPI["DaskLGBMClassifier/Regressor/Ranker<br/>Distributed API"]
    end
    
    subgraph "Core Modules"
        BasicPy["basic.py<br/>Booster, Dataset, _InnerPredictor"]
        EnginePy["engine.py<br/>train(), cv(), CVBooster"]
        SklearnPy["sklearn.py<br/>LGBMModel base class"]
        DaskPy["dask.py<br/>Dask integration"]
        CallbackPy["callback.py<br/>Callback system"]
        CompatPy["compat.py<br/>Dependency compatibility"]
    end
    
    subgraph "C API Layer"
        CAPI["C API<br/>LGBM_* functions<br/>src/c_api.cpp"]
    end
    
    TrainFunc --> EnginePy
    SklearnAPI --> SklearnPy
    DaskAPI --> DaskPy
    
    EnginePy --> BasicPy
    EnginePy --> CallbackPy
    SklearnPy --> BasicPy
    SklearnPy --> EnginePy
    DaskPy --> SklearnPy
    
    BasicPy --> CompatPy
    BasicPy --> CAPI
    SklearnPy --> CompatPy
    DaskPy --> CompatPy
```

Sources: [python-package/lightgbm/basic.py:1-100](), [python-package/lightgbm/engine.py:1-50](), [python-package/lightgbm/sklearn.py:1-60](), [python-package/lightgbm/dask.py:1-60]()

## Module Organization

### basic.py - Core Classes and C API Wrapper

The `basic.py` module (importance: 418.32) provides the foundational classes that wrap the C API:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Booster` | Trained model management | `update()`, `predict()`, `save_model()`, `eval()` |
| `Dataset` | Training data container | `construct()`, `create_valid()`, `set_label()`, `get_data()` |
| `_InnerPredictor` | Optimized prediction-only model | `predict()` (from Booster or file) |
| `Sequence` | Abstract data access interface | `__getitem__()`, `__len__()` |

The module also provides utility functions for parameter handling, logging, and data conversion between Python types and C API representations.

Sources: [python-package/lightgbm/basic.py:58-65](), [python-package/lightgbm/basic.py:981-1200]()

### engine.py - Training Orchestration

The `engine.py` module implements the core training loop and cross-validation:

- `train()` - Main training function accepting `Dataset`, parameters, and callbacks
- `cv()` - K-fold cross-validation with multiple evaluation metrics
- `CVBooster` - Container for multiple Booster objects from cross-validation

The training flow delegates to `Booster` for the actual model updates while managing callbacks, early stopping, and evaluation.

Sources: [python-package/lightgbm/engine.py:29-34](), [python-package/lightgbm/engine.py:109-354]()

### sklearn.py - Scikit-learn Interface

The `sklearn.py` module provides scikit-learn compatible estimators:

- `LGBMModel` - Base class implementing `BaseEstimator` interface
- `LGBMClassifier` - Binary and multiclass classification
- `LGBMRegressor` - Regression tasks
- `LGBMRanker` - Learning-to-rank tasks

These classes delegate to `engine.train()` internally while providing scikit-learn conventions like `fit()`, `predict()`, and `score()` methods.

Sources: [python-package/lightgbm/sklearn.py:57-62](), [python-package/lightgbm/sklearn.py:532-677]()

### dask.py - Distributed Training

The `dask.py` module enables distributed training on Dask clusters:

- `DaskLGBMClassifier`, `DaskLGBMRegressor`, `DaskLGBMRanker` - Dask-enabled estimators
- `_train_part()` - Worker function executing training on data partitions
- Network setup utilities for worker coordination

Sources: [python-package/lightgbm/dask.py:55-59](), [python-package/lightgbm/dask.py:187-376]()

### callback.py - Training Callbacks

The `callback.py` module provides extensible callbacks for training:

- `early_stopping()` - Stop training when validation metric stops improving
- `log_evaluation()` - Log metrics during training
- `record_evaluation()` - Record metrics to dictionary
- `reset_parameter()` - Dynamically adjust parameters during training

Sources: [python-package/lightgbm/callback.py:21-27](), [python-package/lightgbm/callback.py:93-133]()

### compat.py - Dependency Compatibility

The `compat.py` module handles optional dependencies and version compatibility:

- Conditional imports for scikit-learn, pandas, dask, pyarrow
- Version-specific shims for API changes
- Dummy classes when dependencies are unavailable

This allows the package to function with varying dependency availability.

Sources: [python-package/lightgbm/compat.py:1-10](), [python-package/lightgbm/compat.py:114-158]()

## User Interaction Flow

The following diagram shows how user code flows through the Python package layers to the C API:

```mermaid
graph TB
    subgraph "User Code"
        UserTrain["lgb.train(params, train_set)"]
        UserSklearn["clf = LGBMClassifier()<br/>clf.fit(X, y)"]
        UserDask["dclf = DaskLGBMClassifier()<br/>dclf.fit(dX, dy)"]
    end
    
    subgraph "Python API Layer"
        TrainFunc["engine.train()"]
        SklearnFit["LGBMModel.fit()"]
        DaskFit["DaskLGBMClassifier.fit()"]
        
        BoosterCreate["Booster.__init__()"]
        BoosterUpdate["Booster.update()"]
        BoosterPredict["Booster.predict()"]
        
        DatasetCreate["Dataset.__init__()"]
        DatasetConstruct["Dataset.construct()"]
    end
    
    subgraph "C API Calls"
        LGBM_BoosterCreate["LGBM_BoosterCreate"]
        LGBM_BoosterUpdateOneIter["LGBM_BoosterUpdateOneIter"]
        LGBM_BoosterPredictForMat["LGBM_BoosterPredictForMat"]
        LGBM_DatasetCreateFrom["LGBM_DatasetCreateFromMat<br/>LGBM_DatasetCreateFromCSR"]
    end
    
    UserTrain --> TrainFunc
    UserSklearn --> SklearnFit
    UserDask --> DaskFit
    
    TrainFunc --> DatasetCreate
    TrainFunc --> BoosterCreate
    TrainFunc --> BoosterUpdate
    
    SklearnFit --> TrainFunc
    DaskFit --> SklearnFit
    
    BoosterCreate --> LGBM_BoosterCreate
    BoosterUpdate --> LGBM_BoosterUpdateOneIter
    BoosterPredict --> LGBM_BoosterPredictForMat
    
    DatasetCreate --> DatasetConstruct
    DatasetConstruct --> LGBM_DatasetCreateFrom
```

Sources: [python-package/lightgbm/engine.py:109-244](), [python-package/lightgbm/sklearn.py:683-871](), [python-package/lightgbm/basic.py:2200-2300]()

## Core Classes

### Booster Class

The `Booster` class manages trained models and provides methods for prediction and evaluation.

**Key Attributes:**
- `_handle` - Opaque pointer to C++ Booster object
- `params` - Training parameters dictionary
- `train_set` - Reference to training Dataset
- `best_iteration` - Best iteration index (for early stopping)
- `best_score` - Best scores on validation sets

**Key Methods:**

```mermaid
graph LR
    subgraph "Training Methods"
        Update["update(fobj=None)<br/>Single iteration"]
        SetTrain["set_train_data_name(name)"]
        AddValid["add_valid(data, name)"]
    end
    
    subgraph "Prediction Methods"
        Predict["predict(data, **kwargs)<br/>Returns predictions"]
        PredictRaw["raw_score=True<br/>Raw scores"]
        PredictLeaf["pred_leaf=True<br/>Leaf indices"]
        PredictContrib["pred_contrib=True<br/>SHAP values"]
    end
    
    subgraph "Evaluation Methods"
        EvalTrain["eval_train(feval=None)"]
        EvalValid["eval_valid(feval=None)"]
    end
    
    subgraph "Persistence Methods"
        SaveModel["save_model(filename)"]
        ModelToString["model_to_string()"]
        ModelFromString["model_from_string(model_str)"]
    end
```

Sources: [python-package/lightgbm/basic.py:2200-2250](), [python-package/lightgbm/basic.py:2800-3000](), [python-package/lightgbm/basic.py:3200-3400]()

**Usage Pattern:**

The typical low-level training pattern is:
1. Create `Dataset` from training data
2. Instantiate `Booster` with parameters and training Dataset
3. Call `Booster.update()` in a loop for each boosting iteration
4. Evaluate with `Booster.eval_train()` or `Booster.eval_valid()`
5. Predict with `Booster.predict()`

Sources: [tests/python_package_test/test_basic.py:21-96]()

### Dataset Class

The `Dataset` class represents training or validation data with associated metadata.

**Key Attributes:**
- `_handle` - Opaque pointer to C++ Dataset object
- `data` - Feature matrix (numpy array, DataFrame, sparse matrix, or Sequence)
- `label` - Target values
- `weight` - Sample weights
- `group` - Group/query identifiers (for ranking)
- `init_score` - Initial prediction scores

**Construction Flow:**

```mermaid
graph TB
    Init["Dataset.__init__()<br/>(stores raw data)"]
    Construct["Dataset.construct()<br/>(calls C API)"]
    
    CheckData["_data_from_pandas()<br/>or validate numpy/sparse"]
    ProcessParams["_update_params()<br/>merge parameters"]
    CallC["LGBM_DatasetCreateFromMat<br/>or LGBM_DatasetCreateFromCSR"]
    SetFields["set_label(), set_weight()<br/>set_group(), set_init_score()"]
    
    Init --> Construct
    Construct --> CheckData
    Construct --> ProcessParams
    Construct --> CallC
    Construct --> SetFields
```

Sources: [python-package/lightgbm/basic.py:1500-1600](), [python-package/lightgbm/basic.py:1800-2000]()

**Reference Dataset Pattern:**

Validation datasets use a reference to the training dataset to ensure consistent feature binning:

```python
train_data = lgb.Dataset(X_train, label=y_train)
valid_data = lgb.Dataset(X_valid, label=y_valid, reference=train_data)
# or
valid_data = train_data.create_valid(X_valid, label=y_valid)
```

Sources: [python-package/lightgbm/basic.py:2100-2150]()

### _InnerPredictor Class

The `_InnerPredictor` class is an optimized prediction-only representation of a trained model.

**Purpose:**
- Reduce memory overhead by discarding training-specific data structures
- Faster loading from saved model files
- Cannot be used for continued training or evaluation

**Creation Methods:**

| Method | Source | Use Case |
|--------|--------|----------|
| `from_booster()` | Existing Booster | Convert after training |
| `from_model_file()` | Model file | Load for prediction only |

When `keep_training_booster=False` in `train()`, the returned Booster is automatically converted to `_InnerPredictor` via `model_from_string(model_to_string())`.

Sources: [python-package/lightgbm/basic.py:981-1093](), [python-package/lightgbm/engine.py:351-353]()

## Training Workflow

### Functional API: train()

The `train()` function in `engine.py` implements the main training loop:

```mermaid
graph TB
    Start["train(params, train_set, ...)"]
    
    ValidateInput["Validate train_set is Dataset"]
    ResolveParams["Resolve num_iterations<br/>from params or num_boost_round"]
    SetupPredictor["Setup _InnerPredictor<br/>if init_model provided"]
    
    CreateBooster["Booster(params, train_set)"]
    AddValidSets["booster.add_valid(valid_set)"]
    
    SetupCallbacks["Setup callbacks<br/>(early_stopping, etc.)"]
    
    LoopStart["for i in range(iterations)"]
    CallbacksBefore["Execute before_iteration callbacks"]
    UpdateBooster["booster.update(fobj)"]
    EvalSets["Evaluate on validation sets"]
    CallbacksAfter["Execute after_iteration callbacks"]
    CheckEarlyStop{"Early stopping<br/>triggered?"}
    
    ConvertModel["Convert to _InnerPredictor<br/>if not keep_training_booster"]
    ReturnBooster["return booster"]
    
    Start --> ValidateInput
    ValidateInput --> ResolveParams
    ResolveParams --> SetupPredictor
    SetupPredictor --> CreateBooster
    CreateBooster --> AddValidSets
    AddValidSets --> SetupCallbacks
    
    SetupCallbacks --> LoopStart
    LoopStart --> CallbacksBefore
    CallbacksBefore --> UpdateBooster
    UpdateBooster --> EvalSets
    EvalSets --> CallbacksAfter
    CallbacksAfter --> CheckEarlyStop
    CheckEarlyStop -->|No| LoopStart
    CheckEarlyStop -->|Yes| ConvertModel
    
    ConvertModel --> ReturnBooster
```

Sources: [python-package/lightgbm/engine.py:109-354]()

**Key Parameters:**

- `params` - Dictionary of training parameters (objective, num_leaves, learning_rate, etc.)
- `train_set` - Dataset object with training data
- `num_boost_round` - Number of boosting iterations (default: 100)
- `valid_sets` - List of Dataset objects for validation
- `feval` - Custom evaluation function(s)
- `init_model` - Path to model file or Booster for continued training
- `callbacks` - List of callback functions

Sources: [python-package/lightgbm/engine.py:120-168]()

### Cross-Validation: cv()

The `cv()` function performs k-fold cross-validation:

```mermaid
graph TB
    CVStart["cv(params, train_set, nfold=5, ...)"]
    
    MakeFolds["_make_n_folds()<br/>Split data into k folds"]
    
    CreateCVBooster["CVBooster()"]
    
    FoldLoop["for each fold"]
    CreateTrainSet["Create training Dataset<br/>(k-1 folds)"]
    CreateValidSet["Create validation Dataset<br/>(1 fold)"]
    CreateBooster["Create Booster for fold"]
    AddToCV["Add to CVBooster.boosters"]
    
    IterLoop["for iteration"]
    UpdateAll["Update all fold boosters"]
    EvalAll["Evaluate all fold boosters"]
    AggregateMetrics["Aggregate metrics<br/>(mean, stddev)"]
    CallCallbacks["Execute callbacks"]
    
    ReturnCV["return CVBooster"]
    
    CVStart --> MakeFolds
    MakeFolds --> CreateCVBooster
    CreateCVBooster --> FoldLoop
    FoldLoop --> CreateTrainSet
    CreateTrainSet --> CreateValidSet
    CreateValidSet --> CreateBooster
    CreateBooster --> AddToCV
    AddToCV --> IterLoop
    
    IterLoop --> UpdateAll
    UpdateAll --> EvalAll
    EvalAll --> AggregateMetrics
    AggregateMetrics --> CallCallbacks
    CallCallbacks --> IterLoop
    
    IterLoop --> ReturnCV
```

Sources: [python-package/lightgbm/engine.py:522-700]()

The `CVBooster` class holds multiple Booster objects (one per fold) and redirects method calls to all of them, returning results as a list.

Sources: [python-package/lightgbm/engine.py:356-429]()

## Scikit-learn Interface

### LGBMModel Base Class

The `LGBMModel` class in `sklearn.py` provides the scikit-learn compatible interface. All estimators inherit from it:

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        LGBMModel["LGBMModel<br/>BaseEstimator"]
        
        LGBMClassifier["LGBMClassifier<br/>LGBMModel, ClassifierMixin"]
        LGBMRegressor["LGBMRegressor<br/>LGBMModel, RegressorMixin"]
        LGBMRanker["LGBMRanker<br/>LGBMModel"]
    end
    
    subgraph "Key Methods"
        Init["__init__(**kwargs)<br/>Store parameters"]
        Fit["fit(X, y, **kwargs)<br/>Delegate to train()"]
        Predict["predict(X, **kwargs)<br/>Delegate to booster"]
        PredictProba["predict_proba(X)<br/>(Classifier only)"]
        Score["score(X, y)<br/>accuracy/r2"]
    end
    
    LGBMModel --> LGBMClassifier
    LGBMModel --> LGBMRegressor
    LGBMModel --> LGBMRanker
    
    LGBMModel --> Init
    LGBMModel --> Fit
    LGBMModel --> Predict
    LGBMClassifier --> PredictProba
    LGBMModel --> Score
```

Sources: [python-package/lightgbm/sklearn.py:532-677]()

### fit() Method Implementation

The `fit()` method converts input data to Dataset and delegates to `engine.train()`:

1. Validate and prepare input data (X, y, sample_weight, etc.)
2. Handle categorical features
3. Create Dataset objects for training and validation
4. Wrap custom objective/eval functions for signature compatibility
5. Call `engine.train()` with constructed datasets
6. Store trained Booster and metadata (feature names, classes, etc.)

Sources: [python-package/lightgbm/sklearn.py:683-871]()

**Objective and Eval Function Wrappers:**

Custom functions in scikit-learn API accept `(y_true, y_pred)` signatures, but `engine.train()` expects `(preds, dataset)`. The wrappers `_ObjectiveFunctionWrapper` and `_EvalFunctionWrapper` bridge this gap:

```mermaid
graph LR
    UserObj["User: objective(y_true, y_pred)"]
    Wrapper["_ObjectiveFunctionWrapper"]
    EngineFormat["Engine: fobj(preds, dataset)"]
    
    UserObj --> Wrapper
    Wrapper --> EngineFormat
    
    ExtractLabel["Extract dataset.get_label()"]
    CallUser["Call user function"]
    
    EngineFormat --> ExtractLabel
    ExtractLabel --> CallUser
```

Sources: [python-package/lightgbm/sklearn.py:155-240](), [python-package/lightgbm/sklearn.py:242-321]()

### Validation Set Handling

The scikit-learn interface supports multiple validation sets via `eval_X` and `eval_y` parameters (or deprecated `eval_set`):

```python
# Single validation set
model.fit(X_train, y_train, eval_X=X_val, eval_y=y_val)

# Multiple validation sets
model.fit(X_train, y_train, 
          eval_X=(X_val1, X_val2), 
          eval_y=(y_val1, y_val2),
          eval_names=['val1', 'val2'])
```

Sources: [python-package/lightgbm/sklearn.py:496-530]()

## Dask Distributed Training

### Architecture Overview

Dask integration enables distributed training on clusters:

```mermaid
graph TB
    subgraph "Client Side"
        UserCode["user: dclf.fit(dX, dy)"]
        DaskModel["DaskLGBMClassifier"]
    end
    
    subgraph "Scheduler Coordination"
        AssignPorts["_assign_open_ports_to_workers()"]
        ScatterParts["Scatter data partitions<br/>to workers"]
        SubmitTrain["Submit _train_part()<br/>to each worker"]
    end
    
    subgraph "Worker 1"
        W1Data["Local data partition"]
        W1Network["Network setup<br/>local_listen_port"]
        W1Train["_train_part()<br/>Local training"]
        W1Model["Local LGBMModel"]
    end
    
    subgraph "Worker 2"
        W2Data["Local data partition"]
        W2Network["Network setup<br/>local_listen_port"]
        W2Train["_train_part()<br/>Local training"]
        W2Model["Local LGBMModel"]
    end
    
    subgraph "Aggregation"
        GatherModels["Gather trained models"]
        ConsensusModel["Consensus model<br/>(all workers converge)"]
    end
    
    UserCode --> DaskModel
    DaskModel --> AssignPorts
    AssignPorts --> ScatterParts
    ScatterParts --> SubmitTrain
    
    SubmitTrain --> W1Data
    SubmitTrain --> W2Data
    
    W1Data --> W1Network
    W1Network --> W1Train
    W1Train --> W1Model
    
    W2Data --> W2Network
    W2Network --> W2Train
    W2Train --> W2Model
    
    W1Model --> GatherModels
    W2Model --> GatherModels
    GatherModels --> ConsensusModel
```

Sources: [python-package/lightgbm/dask.py:670-850]()

### _train_part() Worker Function

Each worker executes `_train_part()` which:

1. Concatenates its assigned data partitions
2. Constructs local Dataset objects
3. Configures network parameters (machines list, local port)
4. Creates and trains a local LGBMModel instance
5. Frees network resources after training

The network configuration enables workers to communicate for distributed tree learning (data parallel, feature parallel, or voting parallel modes).

Sources: [python-package/lightgbm/dask.py:187-376]()

### Evaluation Set Handling in Dask

Dask training supports evaluation sets that may be distributed across workers. Special sentinel values (`_DatasetNames.TRAINSET`, `_DatasetNames.SAMPLE_WEIGHT`, etc.) indicate when eval data should reference the training data to avoid duplication:

```python
# If eval data is training data, use sentinel
if eval_X is train_X:
    eval_set_parts.append(_DatasetNames.TRAINSET)
```

Workers detect these sentinels and construct appropriate local evaluation sets.

Sources: [python-package/lightgbm/dask.py:84-94](), [python-package/lightgbm/dask.py:256-326]()

## Callback System

### Callback Environment

Callbacks receive a `CallbackEnv` dataclass with training state:

| Field | Type | Description |
|-------|------|-------------|
| `model` | Booster or CVBooster | Current model being trained |
| `params` | dict | Training parameters |
| `iteration` | int | Current iteration (0-based) |
| `begin_iteration` | int | Starting iteration |
| `end_iteration` | int | Final iteration |
| `evaluation_result_list` | list or None | Evaluation results |

Sources: [python-package/lightgbm/callback.py:64-72]()

### Callback Execution Order

Callbacks have an `order` attribute and `before_iteration` flag:

- `before_iteration=True` callbacks execute before `Booster.update()`
- `before_iteration=False` callbacks execute after evaluation
- Lower `order` values execute first

Default orders:
- `reset_parameter`: order=10, before_iteration=True
- `log_evaluation`: order=10, before_iteration=False  
- `record_evaluation`: order=20, before_iteration=False
- `early_stopping`: order=30, before_iteration=False

Sources: [python-package/lightgbm/callback.py:93-107](), [python-package/lightgbm/engine.py:290-293]()

### Early Stopping Implementation

The `early_stopping()` callback monitors validation metrics and raises `EarlyStopException` when no improvement is detected:

```mermaid
graph TB
    Init["early_stopping(stopping_rounds=5)"]
    
    CheckEnabled{"Is stopping_rounds > 0?"}
    SetDisabled["enabled = False"]
    SetEnabled["enabled = True<br/>Initialize tracking"]
    
    Callback["__call__(env)"]
    CheckResults{"Has eval results?"}
    
    FindBest["Find best metric value"]
    Compare{"Better than<br/>best_score?"}
    UpdateBest["Update best_score<br/>best_iteration<br/>Reset counter"]
    IncrementCounter["Increment counter"]
    
    CheckStop{"counter >= stopping_rounds?"}
    RaiseException["Raise EarlyStopException"]
    Continue["Continue training"]
    
    Init --> CheckEnabled
    CheckEnabled -->|No| SetDisabled
    CheckEnabled -->|Yes| SetEnabled
    
    Callback --> CheckResults
    CheckResults -->|No| Continue
    CheckResults -->|Yes| FindBest
    
    FindBest --> Compare
    Compare -->|Yes| UpdateBest
    Compare -->|No| IncrementCounter
    
    IncrementCounter --> CheckStop
    CheckStop -->|Yes| RaiseException
    CheckStop -->|No| Continue
```

Sources: [python-package/lightgbm/callback.py:287-429]()

## Data Type Support

### Supported Input Formats

The Python package accepts diverse input formats through compatibility utilities:

| Format | Classes | Conversion Function |
|--------|---------|-------------------|
| NumPy arrays | `numpy.ndarray` | Direct C API call |
| Pandas DataFrames | `pandas.DataFrame` | `_data_from_pandas()` |
| Sparse matrices | `scipy.sparse.csr_matrix`, `csc_matrix` | Direct C API call |
| PyArrow tables | `pyarrow.Table` | `_export_arrow_to_c()` via C Data Interface |
| Custom sequences | `lightgbm.Sequence` | Batch-based construction |

Sources: [python-package/lightgbm/basic.py:827-873](), [python-package/lightgbm/basic.py:445-471]()

### Categorical Feature Handling

Pandas categorical columns are automatically detected and passed to LightGBM:

```python
# Automatic detection
df = pd.DataFrame({'cat_col': pd.Categorical(['a', 'b', 'a'])})
ds = lgb.Dataset(df, categorical_feature='auto')  # Detects cat_col

# Manual specification
ds = lgb.Dataset(df, categorical_feature=['cat_col'])
```

The `_data_from_pandas()` function converts categorical codes to integer values and stores category mappings.

Sources: [python-package/lightgbm/basic.py:845-872]()

### Sequence Interface for Large Data

The `Sequence` abstract class enables batch-wise data loading for datasets too large for memory:

```python
class CustomSequence(lgb.Sequence):
    def __init__(self, data_source):
        self.data_source = data_source
        self.batch_size = 10000
    
    def __getitem__(self, idx):
        # Load data on-demand for index/slice/list
        return self.data_source[idx]
    
    def __len__(self):
        return len(self.data_source)
```

LightGBM constructs the Dataset by calling `__getitem__()` with slices of size `batch_size`.

Sources: [python-package/lightgbm/basic.py:915-979](), [tests/python_package_test/test_basic.py:141-176]()

## Parameter Management

### Parameter Aliases

LightGBM supports multiple names for the same parameter. The `_ConfigAliases` class manages these mappings:

```python
# All equivalent
params = {'num_iterations': 100}
params = {'num_boost_round': 100}
params = {'n_estimators': 100}
params = {'num_trees': 100}
```

The `_choose_param_value()` function resolves conflicts by preferring the main parameter name.

Sources: [python-package/lightgbm/basic.py:589-695](), [python-package/lightgbm/engine.py:53-107]()

### Parameter Validation and Defaults

Parameters are validated at different levels:

1. **Python level**: Type checking and range validation in sklearn estimators
2. **C API level**: The C++ core validates parameter consistency
3. **Default inference**: Objectives are inferred from task type (binary, multiclass, regression)

Sources: [python-package/lightgbm/sklearn.py:559-640]()

## C API Integration Points

### Handle Management

Python classes maintain opaque pointers (`_handle`) to C++ objects:

- `Booster._handle` → `_BoosterHandle` (ctypes.c_void_p)
- `Dataset._handle` → `_DatasetHandle` (ctypes.c_void_p)

The `__del__()` methods call corresponding C API free functions:
- `LGBM_BoosterFree()`
- `LGBM_DatasetFree()`

Sources: [python-package/lightgbm/basic.py:67-68](), [python-package/lightgbm/basic.py:1087-1092]()

### Thread Safety

The C API is designed to be thread-safe for prediction but not for training. The Python package:

- Allows concurrent predictions on the same Booster
- Does not support concurrent training on the same Booster
- Uses thread-local state for logging callbacks

Sources: [python-package/lightgbm/basic.py:295-307]()

### Error Handling

C API functions return integer status codes. The `_safe_call()` utility checks these and raises `LightGBMError` with messages from `LGBM_GetLastError()`:

```python
def _safe_call(ret: int) -> None:
    if ret != 0:
        raise LightGBMError(_LIB.LGBM_GetLastError().decode('utf-8'))
```

Sources: [python-package/lightgbm/basic.py:312-321]()

### Data Transfer

Numeric data is transferred via ctypes pointers with type information:

```python
ptr_data, type_data, data_array = _c_float_array(data)
_safe_call(_LIB.LGBM_DatasetSetField(
    handle,
    field_name,
    ptr_data,
    len(data),
    type_data
))
```

The `_c_float_array()` and `_c_int_array()` functions return appropriate pointers for float32/64 and int32/64 types.

Sources: [python-package/lightgbm/basic.py:751-791]()

---

