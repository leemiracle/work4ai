<!-- source: DeepWiki mcp.deepwiki.com · repo autogluon/autogluon · page 4 TimeSeriesPredictor · fetched 2026-11-19 -->

# TimeSeriesPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timeseries/src/autogluon/timeseries/learner.py](timeseries/src/autogluon/timeseries/learner.py)
- [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py](timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py)
- [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py](timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py)
- [timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py](timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py)
- [timeseries/src/autogluon/timeseries/predictor.py](timeseries/src/autogluon/timeseries/predictor.py)
- [timeseries/tests/unittests/models/test_gluonts.py](timeseries/tests/unittests/models/test_gluonts.py)
- [timeseries/tests/unittests/models/test_mlforecast.py](timeseries/tests/unittests/models/test_mlforecast.py)
- [timeseries/tests/unittests/models/test_models.py](timeseries/tests/unittests/models/test_models.py)
- [timeseries/tests/unittests/test_learner.py](timeseries/tests/unittests/test_learner.py)
- [timeseries/tests/unittests/test_predictor.py](timeseries/tests/unittests/test_predictor.py)

</details>



## Purpose and Scope

`TimeSeriesPredictor` is AutoGluon's high-level API for automated time series forecasting. It provides a simple interface for training and deploying multiple forecasting models, automatically handling model selection, hyperparameter tuning, and ensemble creation to produce probabilistic multi-step-ahead forecasts.

This document covers the `TimeSeriesPredictor` class, its initialization parameters, training workflow, and prediction mechanisms. For details on specific model implementations, see [Time Series Training Architecture](#4.2), [Tabular-Based Time Series Models](#4.3), [Statistical and Local Models](#4.4), [Deep Learning Models](#4.5), and [Chronos Foundation Models](#4.6). For information about the `TimeSeriesDataFrame` data structure used by the predictor, see [TimeSeriesDataFrame and Data Handling](#4.1).

---

## Architecture Overview

`TimeSeriesPredictor` follows a three-tier architecture: **Predictor → Learner → Trainer**. This design separates user-facing API, feature engineering and data orchestration, and model training logic.

```mermaid
graph TD
    User["User Code"]
    Predictor["TimeSeriesPredictor<br/>(predictor.py)"]
    Learner["TimeSeriesLearner<br/>(learner.py)"]
    Trainer["TimeSeriesTrainer<br/>(trainer.py)"]
    Models["Model Layer<br/>AbstractTimeSeriesModel"]
    
    User -->|"fit()<br/>predict()<br/>leaderboard()"| Predictor
    Predictor -->|"delegates to"| Learner
    Learner -->|"manages"| Trainer
    Trainer -->|"orchestrates"| Models
    
    Predictor -->|"validates data<br/>manages freq<br/>handles paths"| Predictor
    Learner -->|"feature generation<br/>covariate alignment<br/>data transformation"| Learner
    Trainer -->|"model fitting<br/>ensembling<br/>caching"| Trainer
```

**Responsibilities by Layer:**

| Layer | Class | Primary Responsibilities |
|-------|-------|-------------------------|
| **Predictor** | `TimeSeriesPredictor` | User API, data validation, frequency inference, path management, logging |
| **Learner** | `TimeSeriesLearner` | Feature generation, covariate alignment, data transformation, train/val split coordination |
| **Trainer** | `TimeSeriesTrainer` | Model instantiation and fitting, hyperparameter tuning, ensemble creation, prediction caching |
| **Models** | `AbstractTimeSeriesModel` subclasses | Individual model training and prediction logic |

Sources: [timeseries/src/autogluon/timeseries/predictor.py:34-226](), [timeseries/src/autogluon/timeseries/learner.py:19-50]()

---

## Initialization and Configuration

### Constructor Parameters

The `TimeSeriesPredictor` constructor configures the forecasting problem specification and output settings:

```mermaid
graph LR
    Init["TimeSeriesPredictor.__init__()"]
    
    subgraph "Core Parameters"
        Target["target: str<br/>(default='target')"]
        PredLen["prediction_length: int<br/>(default=1)"]
        Freq["freq: str | None<br/>(optional)"]
    end
    
    subgraph "Evaluation"
        Metric["eval_metric: str | TimeSeriesScorer<br/>(default='WQL')"]
        Quantiles["quantile_levels: list[float]<br/>(default=[0.1,...,0.9])"]
        HorizonWeight["horizon_weight: list[float]<br/>(optional)"]
    end
    
    subgraph "Covariates"
        Known["known_covariates_names: list[str]<br/>(optional)"]
    end
    
    subgraph "I/O"
        Path["path: str | Path<br/>(optional)"]
        Verbosity["verbosity: int<br/>(default=2)"]
        Cache["cache_predictions: bool<br/>(default=True)"]
    end
    
    Init --> Target
    Init --> PredLen
    Init --> Freq
    Init --> Metric
    Init --> Quantiles
    Init --> Known
    Init --> Path
```

**Key Initialization Steps:**

1. **Frequency Standardization** [timeseries/src/autogluon/timeseries/predictor.py:195-202](): If `freq` is provided, it is standardized using pandas offset aliases (e.g., "T" → "min", "Y" → "YE")

2. **Quantile Level Processing** [timeseries/src/autogluon/timeseries/predictor.py:209-211](): Quantile levels are sorted, and P50 (median) is automatically added if not present for internal use

3. **Learner Initialization** [timeseries/src/autogluon/timeseries/predictor.py:212-221](): A `TimeSeriesLearner` instance is created with the forecasting configuration

4. **Path Setup** [timeseries/src/autogluon/timeseries/predictor.py:166-172](): Output directory is created, with warning if S3 paths are provided (not supported)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:146-226]()

---

## Training Workflow

The `fit()` method orchestrates the complete training pipeline, including data preprocessing, model training, validation, and ensemble construction.

### Training Pipeline Overview

```mermaid
graph TD
    Start["predictor.fit(train_data)"]
    
    CheckData["_check_and_prepare_data_frame()<br/>Validate & preprocess data"]
    InferFreq["Infer or validate frequency"]
    FilterShort["_filter_useless_train_data()<br/>Remove too-short series"]
    
    LearnerFit["learner.fit()<br/>Feature generation"]
    TrainerFit["trainer.fit()<br/>Model training"]
    
    ModelLoop["For each model in hyperparameters:"]
    FitModel["Fit model with CV"]
    CacheOOF["Cache OOF predictions"]
    
    EnsembleCheck{"enable_ensemble<br/>& multiple models?"}
    CreateEnsemble["Create ensemble model"]
    
    RefitCheck{"refit_full=True?"}
    RefitModels["refit_full()<br/>Retrain on all data"]
    
    End["Return self"]
    
    Start --> CheckData
    CheckData --> InferFreq
    InferFreq --> FilterShort
    FilterShort --> LearnerFit
    LearnerFit --> TrainerFit
    TrainerFit --> ModelLoop
    ModelLoop --> FitModel
    FitModel --> CacheOOF
    CacheOOF --> ModelLoop
    ModelLoop --> EnsembleCheck
    EnsembleCheck -->|Yes| CreateEnsemble
    EnsembleCheck -->|No| RefitCheck
    CreateEnsemble --> RefitCheck
    RefitCheck -->|Yes| RefitModels
    RefitCheck -->|No| End
    RefitModels --> End
```

### Data Validation and Preprocessing

Before training begins, the predictor validates and preprocesses the input data through several stages:

**Stage 1: Data Frame Conversion and Validation** [timeseries/src/autogluon/timeseries/predictor.py:248-267]()

- Converts `pd.DataFrame`, `Path`, or `str` inputs to `TimeSeriesDataFrame`
- Validates that the target column has numeric dtype
- Converts target to `float64` and replaces infinities with NaN

**Stage 2: Index Sorting and Frequency Inference** [timeseries/src/autogluon/timeseries/predictor.py:297-320]()

```python
# Pseudocode representation of frequency handling
if not df.index.is_monotonic_increasing:
    df = df.sort_index()  # Sort by (item_id, timestamp)

if self.freq is None:
    # Infer frequency from data
    data_freq = df.infer_frequency(num_items=None, raise_if_irregular=True)
    self.freq = data_freq
else:
    # Validate and resample if needed
    data_freq = df.infer_frequency(num_items=None)
    if data_freq != self.freq:
        df = df.convert_frequency(freq=self.freq)
```

**Stage 3: Time Series Filtering** [timeseries/src/autogluon/timeseries/predictor.py:363-404]()

The predictor removes time series that are too short for the chosen validation settings:

| Validation Parameter | Impact on Minimum Length |
|---------------------|-------------------------|
| `prediction_length` | Each series must reserve this many steps for validation |
| `num_val_windows` | Multiple validation windows require longer series |
| `val_step_size` | Determines spacing between validation windows |

Minimum required length formula:
```
min_length = max(prediction_length + 1, 5) + prediction_length + (num_val_windows - 1) * val_step_size
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:406-425](), [timeseries/src/autogluon/timeseries/predictor.py:248-404]()

### Hyperparameters and Model Selection

The `hyperparameters` argument controls which models are trained:

**Dictionary Format:**
```python
hyperparameters = {
    "DeepAR": {},  # Use default hyperparameters
    "Theta": [
        {"decomposition_type": "additive"},
        {"seasonal_period": 1},
    ],  # Train two variants
    "SimpleFeedForward": {
        "max_epochs": space.Int(1, 10)  # HPO search space
    }
}
```

**Preset Strings:**
```python
# Use predefined model configurations
predictor.fit(train_data, hyperparameters="default")
# Options: "default", "light", "very_light"
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:510-556]()

### Multi-Window Backtesting

The `num_val_windows` parameter controls multi-window cross-validation for more robust model evaluation:

```mermaid
graph TD
    subgraph "num_val_windows = 3, val_step_size = 1"
        Window1["Window 1:<br/>Train: x x x x x<br/>Val: y y"]
        Window2["Window 2:<br/>Train: x x x x x x<br/>Val: y y"]
        Window3["Window 3:<br/>Train: x x x x x x x<br/>Val: y y"]
    end
    
    subgraph "Model Training"
        Model["Model trains on<br/>expanding windows"]
        OOF["OOF predictions<br/>cached per window"]
        Score["Val score = mean<br/>across windows"]
    end
    
    Window1 --> Model
    Window2 --> Model
    Window3 --> Model
    Model --> OOF
    OOF --> Score
```

The `refit_every_n_windows` parameter controls model retraining frequency:
- `refit_every_n_windows=1` (default): Refit for each window
- `refit_every_n_windows=None`: Fit once on first window only
- `refit_every_n_windows=k`: Refit every k windows

Sources: [timeseries/src/autogluon/timeseries/predictor.py:628-684]()

---

## Prediction Workflow

The `predict()` method generates forecasts for the next `prediction_length` time steps following each time series in the input data.

### Prediction Pipeline

```mermaid
graph TD
    Start["predictor.predict(data)"]
    
    AssertFit["_assert_is_fit()<br/>Check predictor is trained"]
    PrepData["_check_and_prepare_data_frame()<br/>Validate & preprocess"]
    
    LearnPredict["learner.predict()"]
    AlignCov["_align_covariates_with_forecast_index()<br/>Align known_covariates"]
    TrainPredict["trainer.predict()"]
    
    CacheCheck{"use_cache=True<br/>& cached?"}
    LoadCache["Load cached predictions"]
    
    SelectModel{"Specific model<br/>requested?"}
    PredictModel["model.predict()"]
    PredictBest["best_model.predict()"]
    
    Return["Return TimeSeriesDataFrame"]
    
    Start --> AssertFit
    AssertFit --> PrepData
    PrepData --> LearnPredict
    LearnPredict --> AlignCov
    AlignCov --> TrainPredict
    TrainPredict --> CacheCheck
    CacheCheck -->|Yes| LoadCache
    CacheCheck -->|No| SelectModel
    LoadCache --> Return
    SelectModel -->|Yes| PredictModel
    SelectModel -->|No| PredictBest
    PredictModel --> Return
    PredictBest --> Return
```

### Known Covariates Handling

When `known_covariates_names` are specified during initialization, the predictor expects future covariate values at prediction time:

**Covariate Alignment Process** [timeseries/src/autogluon/timeseries/learner.py:125-163]():

1. Generate expected forecast index (item_ids × timestamps)
2. Validate that `known_covariates` contains all required item_ids
3. Select rows matching forecast horizon timestamps
4. Raise error if any required values are missing

**Creating Future Covariates:**
```python
# Use helper function to generate required index
future_df = predictor.make_future_data_frame(data)
# future_df has the correct item_ids and timestamps
# User fills in covariate values

predictions = predictor.predict(data, known_covariates=future_df)
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:752-803](), [timeseries/src/autogluon/timeseries/learner.py:165-184]()

### Prediction Caching

The `cache_predictions` parameter enables automatic caching of model predictions:

| Cache Behavior | Description |
|---------------|-------------|
| **Enabled** (default) | Predictions stored to disk, reused across `predict()`, `evaluate()`, `leaderboard()` calls |
| **Disabled** | Models re-predict every time, slower but uses less disk space |

Cache is invalidated when:
- Model is retrained
- Different data is provided (checked via hash)
- Prediction parameters change (e.g., different `quantile_levels`)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:131-136]()

---

## Model Types and Ensembling

`TimeSeriesPredictor` supports three categories of forecasting models, all inheriting from `AbstractTimeSeriesModel`:

### Model Category Hierarchy

```mermaid
graph TD
    Abstract["AbstractTimeSeriesModel<br/>(abstract_timeseries_model.py)"]
    
    subgraph "Statistical Models"
        Local["AbstractLocalModel"]
        Stats["StatsForecast Models<br/>ARIMA, ETS, Theta, etc."]
        Naive["Naive Baselines<br/>Seasonal, Moving Average"]
    end
    
    subgraph "ML Models (via MLForecast)"
        MLF["AbstractMLForecastModel"]
        Direct["DirectTabularModel"]
        Recursive["RecursiveTabularModel"]
    end
    
    subgraph "Deep Learning Models"
        GluonTS["AbstractGluonTSModel"]
        DeepAR["DeepARModel"]
        PatchTST["PatchTSTModel"]
        TFT["TemporalFusionTransformerModel"]
    end
    
    subgraph "Foundation Models"
        Chronos["ChronosModel"]
        Chronos2["Chronos2Model"]
    end
    
    subgraph "Ensembles"
        Ensemble["Ensemble Models<br/>WeightedEnsemble, etc."]
    end
    
    Abstract --> Local
    Abstract --> MLF
    Abstract --> GluonTS
    Abstract --> Chronos
    Abstract --> Ensemble
    
    Local --> Stats
    Local --> Naive
    MLF --> Direct
    MLF --> Recursive
    GluonTS --> DeepAR
    GluonTS --> PatchTST
    GluonTS --> TFT
```

Sources: [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:33-63](), [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:391-421]()

### Ensemble Construction

When `enable_ensemble=True` (default) and multiple models are trained, the predictor automatically creates ensemble models:

**Ensemble Creation Logic** [timeseries/src/autogluon/timeseries/predictor.py:421]():

```mermaid
graph LR
    Models["Base Models<br/>e.g., DeepAR, ETS, ARIMA"]
    
    Check{"len(models) > 1<br/>& enable_ensemble?"}
    
    Ensemble["WeightedEnsemble<br/>(default)"]
    Other["Or custom via<br/>ensemble_hyperparameters"]
    
    Best["model_best updated<br/>if ensemble best"]
    
    Models --> Check
    Check -->|Yes| Ensemble
    Check -->|Yes| Other
    Ensemble --> Best
    Other --> Best
```

**Ensemble Hyperparameters:**
```python
# Single-layer ensemble (default)
ensemble_hyperparameters = {
    "WeightedEnsemble": {"ensemble_size": 10}
}

# Multi-layer ensembling
ensemble_hyperparameters = [
    {"WeightedEnsemble": {"ensemble_size": 5}},  # Layer 1
    {"PerformanceWeightedEnsemble": {}},         # Layer 2
]
```

Multi-layer ensembling requires `num_val_windows` as a tuple specifying validation windows per layer.

Sources: [timeseries/src/autogluon/timeseries/predictor.py:605-670]()

---

## Evaluation and Model Selection

### Leaderboard and Scoring

The `leaderboard()` method provides a ranked comparison of all trained models:

```mermaid
graph LR
    Call["predictor.leaderboard(data)"]
    
    subgraph "Score Computation"
        Model1["Model 1.predict()"]
        Model2["Model 2.predict()"]
        ModelN["Model N.predict()"]
        Ensemble["Ensemble.predict()"]
    end
    
    subgraph "Leaderboard Columns"
        Cols["model<br/>score_val<br/>score_test<br/>pred_time_val<br/>fit_time"]
    end
    
    Sorted["Sorted by score_val<br/>(higher = better)"]
    
    Call --> Model1
    Call --> Model2
    Call --> ModelN
    Call --> Ensemble
    
    Model1 --> Cols
    Model2 --> Cols
    ModelN --> Cols
    Ensemble --> Cols
    
    Cols --> Sorted
```

**Leaderboard Output:**

| Column | Description |
|--------|-------------|
| `model` | Model name |
| `score_val` | Validation score (higher is better, sign-flipped if needed) |
| `score_test` | Test score on provided `data` (if `data` is not None) |
| `pred_time_val` | Prediction time on validation data (seconds) |
| `fit_time` | Training time (seconds) |

Sources: [timeseries/src/autogluon/timeseries/predictor.py:845-896]()

### Model Selection Strategy

The `model_best` attribute identifies the best performing model:

**Selection Criteria:**
1. Highest `score_val` on validation data
2. Uses `eval_metric` specified during initialization
3. Updated after `fit()`, `refit_full()`, and optionally after `leaderboard()`

**Accessing Best Model:**
```python
best_model_name = predictor.model_best
info = predictor.info()  # Contains best_model and best_model_score_val
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:927-939]()

---

## Advanced Features

### Refit Full

The `refit_full()` method retrains models on the complete dataset (training + validation) to potentially improve performance:

```mermaid
graph TD
    Start["predictor.refit_full()"]
    
    SelectModels{"model argument"}
    All["Refit all models"]
    Specific["Refit specific models"]
    
    subgraph "For each model"
        Template["convert_to_refit_full_template()"]
        Fit["model.fit(full_data)<br/>No validation data"]
        Suffix["Append '_FULL' suffix"]
        Update["Update model_refit_map"]
    end
    
    BestCheck{"set_best_to_refit_full?"}
    UpdateBest["Update model_best<br/>to refit version"]
    
    Return["Return model_refit_map<br/>{'original': 'original_FULL'}"]
    
    Start --> SelectModels
    SelectModels -->|"all"| All
    SelectModels -->|"specific"| Specific
    All --> Template
    Specific --> Template
    Template --> Fit
    Fit --> Suffix
    Suffix --> Update
    Update --> BestCheck
    BestCheck -->|Yes| UpdateBest
    BestCheck -->|No| Return
    UpdateBest --> Return
```

**Important Notes:**
- Not all models benefit from refit_full (e.g., some statistical models have `can_refit_full=False` tag)
- Can be enabled automatically during `fit()` with `refit_full=True` (only if `tuning_data=None`)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1045-1110]()

### Feature Importance

The `feature_importance()` method quantifies the contribution of covariates and static features:

```python
importance_df = predictor.feature_importance(
    data=test_data,
    features=["known_cov1", "static_feat1"],
    method="permutation",  # or "naive"
    subsample_size=50,
    num_iterations=10,
)
```

**Methods:**

| Method | Description |
|--------|-------------|
| `permutation` | Permute feature values and measure score degradation (robust) |
| `naive` | Remove feature and measure score degradation (faster) |

**Output Columns:**
- `importance`: Mean score change when feature is perturbed
- `stddev`: Standard deviation across iterations
- `p_value`: Statistical significance of importance
- `p99_high`, `p99_low`: 99% confidence interval bounds (if `include_confidence_band=True`)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1190-1274]()

### Persist and Unpersist

Memory management methods for production deployment:

**`persist()`** [timeseries/src/autogluon/timeseries/predictor.py:1135-1148]():
- Loads models into memory for fast prediction
- Prevents repeated model loading from disk
- Returns list of persisted model names

**`unpersist()`** [timeseries/src/autogluon/timeseries/predictor.py:1150-1160]():
- Removes models from memory
- Reduces memory footprint
- Models reloaded on next prediction

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1135-1160]()

---

## Serialization and Loading

### Save and Load

The predictor supports full serialization and deserialization:

**Saving:**
```python
predictor.fit(train_data, hyperparameters={"DeepAR": {}})
predictor.save()  # Saves to predictor.path
```

**Loading:**
```python
loaded_predictor = TimeSeriesPredictor.load(path)
predictions = loaded_predictor.predict(new_data)
```

**Saved Artifacts:**

```mermaid
graph TD
    Root["predictor.path/"]
    
    subgraph "Predictor Files"
        PredPKL["predictor.pkl"]
        Version["version.txt"]
        Logs["logs/predictor_log.txt"]
    end
    
    subgraph "Learner Files"
        Learner["learner.pkl"]
        FeatGen["feature_generator.pkl"]
    end
    
    subgraph "Trainer Files"
        Trainer["trainer.pkl"]
        TrainData["train_data.pkl"]
        ValData["val_data.pkl"]
    end
    
    subgraph "Models"
        Model1["models/Model1/model.pkl"]
        Model2["models/Model2/model.pkl"]
        Ensemble["models/WeightedEnsemble/model.pkl"]
    end
    
    subgraph "Cache"
        PredCache["cache/predictions/*.pkl"]
    end
    
    Root --> PredPKL
    Root --> Version
    Root --> Logs
    Root --> Learner
    Root --> Trainer
    Root --> Model1
    Root --> Model2
    Root --> Ensemble
    Root --> PredCache
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1294-1337]()

### Version Compatibility

Version checking is performed during load to warn about compatibility issues:

```python
# Automatic version check during load
predictor = TimeSeriesPredictor.load(path)
# Logs warning if saved with different AutoGluon version
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1327-1333]()

---

## Configuration and Presets

### Preset Configurations

The `presets` argument in `fit()` provides pre-configured settings for common use cases:

| Preset | Models Included | Best For |
|--------|----------------|----------|
| `fast_training` | Statistical models (ETS, Theta, Naive) + DirectTabular | Quick experiments, small datasets |
| `medium_quality` | Above + DeepAR, TFT, Chronos2-small | Balanced accuracy and speed |
| `high_quality` | Wide variety: DL, ML, statistical | Maximum accuracy, longer training |
| `best_quality` | Same as high_quality + multi-window backtesting (`num_val_windows=3`) | Production deployments |
| `chronos2` | Chronos-2 base (zero-shot) | Pretrained foundation model |
| `chronos2_ensemble` | Chronos-2 base + fine-tuned Chronos-2 small | Best pretrained performance |

**Usage:**
```python
predictor.fit(
    train_data,
    presets="high_quality",
    time_limit=3600,  # User args override preset defaults
)
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:475-506]()

### Evaluation Metrics

Available evaluation metrics (specified via `eval_metric` during initialization):

**Probabilistic Metrics (for quantile forecasts):**
- `WQL` (Weighted Quantile Loss) - default
- `SQL` (Scaled Quantile Loss)

**Point Forecast Metrics (evaluated on mean):**
- `MAE` (Mean Absolute Error)
- `MAPE` (Mean Absolute Percentage Error)
- `MASE` (Mean Absolute Scaled Error)
- `MSE` (Mean Squared Error)
- `RMSE` (Root Mean Squared Error)
- `RMSLE` (Root Mean Squared Logarithmic Error)
- `RMSSE` (Root Mean Squared Scaled Error)
- `SMAPE` (Symmetric Mean Absolute Percentage Error)
- `WAPE` (Weighted Absolute Percentage Error)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:69-91]()

---

## Code Entity Reference

### Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `TimeSeriesPredictor` | [timeseries/src/autogluon/timeseries/predictor.py:34]() | Main user-facing API |
| `TimeSeriesLearner` | [timeseries/src/autogluon/timeseries/learner.py:19]() | Feature engineering and data orchestration |
| `TimeSeriesTrainer` | Referenced via `predictor._trainer` | Model training and ensembling |
| `TimeSeriesDataFrame` | Used throughout | Specialized pandas MultiIndex DataFrame for time series |
| `AbstractTimeSeriesModel` | [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:391]() | Base class for all forecasting models |

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `fit()` | `fit(train_data, ...)` | Train forecasting models |
| `predict()` | `predict(data, known_covariates, ...)` | Generate forecasts |
| `leaderboard()` | `leaderboard(data, extra_metrics, ...)` | Model comparison |
| `evaluate()` | `evaluate(data, metric, ...)` | Score on test data |
| `refit_full()` | `refit_full(model, ...)` | Retrain on full dataset |
| `feature_importance()` | `feature_importance(data, features, ...)` | Feature contribution analysis |
| `save()` / `load()` | `save()`, `TimeSeriesPredictor.load(path)` | Serialization |

Sources: [timeseries/src/autogluon/timeseries/predictor.py]()

---

