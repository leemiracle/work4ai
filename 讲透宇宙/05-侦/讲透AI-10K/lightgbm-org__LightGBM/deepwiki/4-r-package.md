<!-- source: DeepWiki mcp.deepwiki.com · repo lightgbm-org/LightGBM · page 4 R Package · fetched 2026-11-19 -->

# R Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/R/lgb.Booster.R](R-package/R/lgb.Booster.R)
- [R-package/R/lgb.Dataset.R](R-package/R/lgb.Dataset.R)
- [R-package/R/lgb.Predictor.R](R-package/R/lgb.Predictor.R)
- [R-package/R/utils.R](R-package/R/utils.R)
- [R-package/man/predict.lgb.Booster.Rd](R-package/man/predict.lgb.Booster.Rd)
- [R-package/tests/testthat/test_Predictor.R](R-package/tests/testthat/test_Predictor.R)
- [R-package/tests/testthat/test_dataset.R](R-package/tests/testthat/test_dataset.R)
- [R-package/tests/testthat/test_utils.R](R-package/tests/testthat/test_utils.R)

</details>



## Purpose and Scope

The R package provides an R interface to LightGBM's core C++ engine. It wraps the C API using R6 classes and exposes gradient boosting functionality through idiomatic R functions and methods. This page covers the overall architecture, R6 class system, C API integration, and handle management patterns.

For detailed documentation on the core R6 objects (`lgb.Dataset`, `lgb.Booster`, `lgb.Predictor`), see [Core R6 Objects](#4.1). For training and prediction workflows including field management and validation patterns, see [Training and Prediction Workflow](#4.2).

## Package Architecture

The R package is organized around three primary R6 classes that manage opaque C++ pointers (handles) to objects in the core library. All data exchange with the C++ layer happens through `.Call()` invocations defined in the C API.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "R User Space"
        UserFunctions["User-facing functions<br/>lgb.train(), lgb.cv()<br/>lgb.Dataset(), lgb.Dataset.create.valid()"]
        S3Methods["S3 methods<br/>predict.lgb.Booster<br/>dim.lgb.Dataset<br/>dimnames.lgb.Dataset"]
    end
    
    subgraph "R6 Class Layer"
        Dataset["Dataset R6 Class<br/>R-package/R/lgb.Dataset.R<br/>Manages training/validation data"]
        Booster["Booster R6 Class<br/>R-package/R/lgb.Booster.R<br/>Manages model training/evaluation"]
        Predictor["Predictor R6 Class<br/>R-package/R/lgb.Predictor.R<br/>Manages model inference"]
    end
    
    subgraph "Utilities"
        Utils["Helper Functions<br/>R-package/R/utils.R<br/>.params2str(), .check_eval()<br/>.check_wrapper_param()"]
        Validation[".is_Booster()<br/>.is_Dataset()<br/>.is_Predictor()<br/>.is_null_handle()"]
    end
    
    subgraph "C API Interface Layer"
        DatasetCAPI["Dataset C API<br/>LGBM_DatasetCreateFromMat_R<br/>LGBM_DatasetCreateFromCSC_R<br/>LGBM_DatasetSetField_R"]
        BoosterCAPI["Booster C API<br/>LGBM_BoosterCreate_R<br/>LGBM_BoosterUpdateOneIter_R<br/>LGBM_BoosterPredictForMat_R"]
        PredictorCAPI["Predictor C API<br/>LGBM_BoosterPredictForFile_R<br/>LGBM_BoosterPredictForCSR_R<br/>LGBM_BoosterPredictSparseOutput_R"]
        HandleMgmt["Handle Management<br/>LGBM_DatasetFree_R<br/>LGBM_BoosterFree_R<br/>LGBM_HandleIsNull_R"]
    end
    
    subgraph "C++ Core Engine"
        CoreDataset["Dataset Class<br/>C++ Implementation"]
        CoreBooster["GBDT Class<br/>C++ Implementation"]
        CoreCAPI["C API Layer<br/>src/c_api.cpp"]
    end
    
    UserFunctions --> Dataset
    UserFunctions --> Booster
    UserFunctions --> Predictor
    S3Methods --> Dataset
    S3Methods --> Booster
    S3Methods --> Predictor
    
    Dataset --> Utils
    Booster --> Utils
    Predictor --> Utils
    
    Dataset -.-> Validation
    Booster -.-> Validation
    Predictor -.-> Validation
    
    Dataset --> DatasetCAPI
    Booster --> BoosterCAPI
    Predictor --> PredictorCAPI
    
    DatasetCAPI --> HandleMgmt
    BoosterCAPI --> HandleMgmt
    PredictorCAPI --> HandleMgmt
    
    DatasetCAPI --> CoreCAPI
    BoosterCAPI --> CoreCAPI
    PredictorCAPI --> CoreCAPI
    
    CoreCAPI --> CoreDataset
    CoreCAPI --> CoreBooster
```

**Sources:** [R-package/R/lgb.Dataset.R](), [R-package/R/lgb.Booster.R](), [R-package/R/lgb.Predictor.R](), [R-package/R/utils.R]()

## R6 Class System

The R package uses R6 (reference classes) rather than S3 or S4 for its core objects. This provides encapsulation, private members, and mutable state suitable for managing C++ handles with finalizers.

### Core R6 Classes and Their Responsibilities

```mermaid
graph LR
    subgraph "Dataset R6 Class"
        DatasetPublic["Public Methods<br/>initialize()<br/>construct()<br/>create_valid()<br/>get_field() / set_field()<br/>get_colnames() / set_colnames()<br/>dim()<br/>slice()<br/>save_binary()"]
        DatasetPrivate["Private Members<br/>handle (externalptr)<br/>raw_data<br/>params<br/>reference<br/>categorical_feature<br/>predictor<br/>info (label, weight, group, init_score)<br/>finalize()"]
    end
    
    subgraph "Booster R6 Class"
        BoosterPublic["Public Methods<br/>initialize()<br/>update()<br/>rollback_one_iter()<br/>eval() / eval_train() / eval_valid()<br/>predict()<br/>save_model()<br/>dump_model()<br/>to_predictor()<br/>configure_fast_predict()"]
        BoosterPrivate["Private Members<br/>handle (externalptr)<br/>train_set<br/>valid_sets<br/>num_class<br/>predict_buffer<br/>fast_predict_config<br/>inner_predict() / inner_eval()<br/>finalize()"]
    end
    
    subgraph "Predictor R6 Class"
        PredictorPublic["Public Methods<br/>initialize()<br/>current_iter()<br/>predict()"]
        PredictorPrivate["Private Members<br/>handle (externalptr)<br/>need_free_handle<br/>params<br/>fast_predict_config<br/>check_can_use_fast_predict_config()<br/>finalize()"]
    end
    
    DatasetPublic --- DatasetPrivate
    BoosterPublic --- BoosterPrivate
    PredictorPublic --- PredictorPrivate
    
    BoosterPrivate --> DatasetPrivate
    BoosterPrivate --> PredictorPrivate
```

**Sources:** [R-package/R/lgb.Dataset.R:28-759](), [R-package/R/lgb.Booster.R:3-874](), [R-package/R/lgb.Predictor.R:5-530]()

### Class Definitions and Key Patterns

All three R6 classes follow a consistent pattern:

1. **Handle Management**: Each class stores a C++ pointer in `private$handle` with class `"lgb.Dataset.handle"`, `"lgb.Booster.handle"`, or `"lgb.Predictor.handle"` [R-package/R/lgb.Dataset.R:280-281](), [R-package/R/lgb.Booster.R:96-97](), [R-package/R/lgb.Predictor.R:45-46]()

2. **Lazy Construction**: Dataset objects can exist in an unconstructed state (NULL handle) until `construct()` is called [R-package/R/lgb.Dataset.R:126-131]()

3. **Finalizers**: Private `finalize()` methods free C++ resources when R objects are garbage collected [R-package/R/lgb.Dataset.R:708-715](), [R-package/R/lgb.Booster.R:706-713](), [R-package/R/lgb.Predictor.R:518-527]()

4. **Validation Helpers**: Package exports type-checking functions: `.is_Dataset()`, `.is_Booster()`, `.is_Predictor()`, `.is_null_handle()` [R-package/R/utils.R:1-20]()

## C API Integration

The R package communicates with the C++ core exclusively through C API functions exposed via `.Call()`. The C API provides handle-based access to LightGBM's core functionality.

### C API Function Categories

| Category | Representative Functions | Purpose |
|----------|-------------------------|---------|
| **Dataset Creation** | `LGBM_DatasetCreateFromMat_R`, `LGBM_DatasetCreateFromCSC_R`, `LGBM_DatasetCreateFromFile_R` | Construct Dataset handles from matrices, sparse matrices, or files |
| **Dataset Field Access** | `LGBM_DatasetSetField_R`, `LGBM_DatasetGetField_R`, `LGBM_DatasetGetFieldSize_R` | Get/set label, weight, group, init_score |
| **Dataset Properties** | `LGBM_DatasetGetNumData_R`, `LGBM_DatasetGetNumFeature_R`, `LGBM_DatasetGetFeatureNames_R` | Query dimensions and feature names |
| **Booster Creation** | `LGBM_BoosterCreate_R`, `LGBM_BoosterCreateFromModelfile_R`, `LGBM_BoosterLoadModelFromString_R` | Create Booster from Dataset or load from file/string |
| **Booster Training** | `LGBM_BoosterUpdateOneIter_R`, `LGBM_BoosterUpdateOneIterCustom_R`, `LGBM_BoosterRollbackOneIter_R` | Execute boosting iterations |
| **Booster Prediction** | `LGBM_BoosterPredictForMat_R`, `LGBM_BoosterPredictForCSR_R`, `LGBM_BoosterPredictForCSC_R` | Generate predictions from various input formats |
| **Fast Single-Row Prediction** | `LGBM_BoosterPredictForMatSingleRowFast_R`, `LGBM_BoosterPredictForCSRSingleRowFast_R` | Optimized single-row inference |
| **Handle Management** | `LGBM_DatasetFree_R`, `LGBM_BoosterFree_R`, `LGBM_HandleIsNull_R` | Free resources and check handle validity |

**Sources:** [R-package/R/lgb.Dataset.R:213-275](), [R-package/R/lgb.Booster.R:31-85](), [R-package/R/lgb.Predictor.R:93-441]()

### Data Type Support Matrix

The R package handles multiple input data types through specialized C API functions:

```mermaid
graph TB
    subgraph "R Data Types"
        DenseMatrix["Dense Matrix<br/>(matrix, double)"]
        SparseCSC["Sparse CSC<br/>(dgCMatrix)"]
        SparseCSR["Sparse CSR<br/>(dgRMatrix)"]
        SparseVector["Sparse Vector<br/>(dsparseVector)"]
        TextFile["Text File<br/>(character path)"]
        BinaryFile["Binary Dataset<br/>(character path)"]
    end
    
    subgraph "C API Functions"
        CreateFromMat["LGBM_DatasetCreateFromMat_R<br/>storage.mode: double<br/>nrow, ncol"]
        CreateFromCSC["LGBM_DatasetCreateFromCSC_R<br/>@p, @i, @x<br/>length(p), length(x), nrow"]
        CreateFromFile["LGBM_DatasetCreateFromFile_R<br/>path, params_str"]
    end
    
    subgraph "Prediction Functions"
        PredictMat["LGBM_BoosterPredictForMat_R<br/>Single/multi-row dense"]
        PredictCSR["LGBM_BoosterPredictForCSR_R<br/>Multi-row sparse CSR"]
        PredictCSC["LGBM_BoosterPredictForCSC_R<br/>Multi-row sparse CSC"]
        PredictCSRSingle["LGBM_BoosterPredictForCSRSingleRow_R<br/>Single-row sparse"]
        PredictFile["LGBM_BoosterPredictForFile_R<br/>File-based prediction"]
    end
    
    DenseMatrix --> CreateFromMat
    SparseCSC --> CreateFromCSC
    TextFile --> CreateFromFile
    BinaryFile --> CreateFromFile
    
    DenseMatrix --> PredictMat
    SparseCSR --> PredictCSR
    SparseCSC --> PredictCSC
    SparseVector --> PredictCSRSingle
    TextFile --> PredictFile
```

**Sources:** [R-package/R/lgb.Dataset.R:220-257](), [R-package/R/lgb.Predictor.R:244-448]()

### Storage Mode Conversion

The R package automatically converts matrix storage modes to `"double"` before passing to C API:

```r
# From lgb.Dataset.R:73-75
if (storage.mode(data) != "double") {
  storage.mode(data) <- "double"
}

# From lgb.Predictor.R:246-249
if (storage.mode(data) != "double") {
  storage.mode(data) <- "double"
}
```

This ensures compatibility with LightGBM's C++ implementation which expects double-precision floating point arrays.

**Sources:** [R-package/R/lgb.Dataset.R:70-76](), [R-package/R/lgb.Predictor.R:244-249]()

## Handle Management and Lifecycle

The R package uses a handle-based pattern to manage C++ object lifetimes across the R-C++ boundary. Each R6 object maintains an external pointer (`externalptr`) that references a C++ object.

### Handle Lifecycle Pattern

```mermaid
graph TB
    R_Creation["R Object Creation<br/>Dataset$new() or Booster$new()"]
    Uninitialized["Uninitialized State<br/>private$handle = NULL"]
    Construction["Construction<br/>$construct() or initialize()"]
    API_Call[".Call(LGBM_*Create*_R, ...)"]
    Handle_Set["Handle Assignment<br/>class(handle) = 'lgb.*.handle'<br/>private$handle = handle"]
    Active_Use["Active Usage<br/>Methods use private$handle"]
    Finalization["Garbage Collection<br/>or explicit finalize()"]
    API_Free[".Call(LGBM_*Free_R, handle)"]
    Handle_NULL["Handle Set to NULL<br/>private$handle = NULL"]
    
    R_Creation --> Uninitialized
    Uninitialized --> Construction
    Construction --> API_Call
    API_Call --> Handle_Set
    Handle_Set --> Active_Use
    Active_Use --> Finalization
    Finalization --> API_Free
    API_Free --> Handle_NULL
```

**Sources:** [R-package/R/lgb.Dataset.R:126-281](), [R-package/R/lgb.Booster.R:14-107]()

### Dataset Lazy Construction

Dataset objects can exist in two states:

1. **Unconstructed**: `private$handle` is NULL, but `private$raw_data` contains the source data [R-package/R/lgb.Dataset.R:79-89]()
2. **Constructed**: `private$handle` contains valid C++ Dataset pointer, `private$raw_data` may be freed [R-package/R/lgb.Dataset.R:311-313]()

The `construct()` method transitions from state 1 to state 2:

```r
# From lgb.Dataset.R:126-131
construct = function() {
  if (!.is_null_handle(x = private$handle)) {
    return(invisible(self))
  }
  # ... perform construction via C API
}
```

The `free_raw_data` parameter controls whether raw data is retained after construction [R-package/R/lgb.Dataset.R:41,311-313]().

**Sources:** [R-package/R/lgb.Dataset.R:126-336]()

### Handle Validation

The `.is_null_handle()` utility checks if a handle is NULL or points to a freed C++ object:

```r
# From utils.R:13-20
.is_null_handle <- function(x) {
  if (is.null(x)) {
    return(TRUE)
  }
  return(
    isTRUE(.Call(LGBM_HandleIsNull_R, x))
  )
}
```

This is used throughout the codebase to avoid operations on invalid handles [R-package/R/lgb.Dataset.R:129,344,384,408,448,477]().

**Sources:** [R-package/R/utils.R:13-20]()

### Booster Handle Serialization

The Booster class supports serialization via `saveRDS()` by storing the model as raw bytes:

- `$save_raw()`: Converts handle to raw bytes and stores in `self$raw` [R-package/R/lgb.Booster.R:656-661]()
- `$restore_handle()`: Reconstructs handle from `self$raw` if handle is NULL [R-package/R/lgb.Booster.R:673-681]()
- `$check_null_handle()`: Returns whether handle is currently NULL [R-package/R/lgb.Booster.R:669-671]()

This pattern allows Booster objects to be saved/loaded across R sessions.

**Sources:** [R-package/R/lgb.Booster.R:653-685]()

## Parameter Handling

The R package implements sophisticated parameter handling to support aliases, type conversion, and merging across different sources.

### Parameter String Conversion

The `.params2str()` utility converts R lists to LightGBM's parameter string format:

```r
# Input: list(num_leaves = 31, learning_rate = 0.1)
# Output: "num_leaves=31 learning_rate=0.1"
```

Key features:
- Converts `.` to `_` in parameter names [R-package/R/utils.R:28]()
- Handles multi-valued parameters by comma-joining [R-package/R/utils.R:37-45]()
- Uses scientific=FALSE to avoid exponential notation [R-package/R/utils.R:41]()
- Trims whitespace from formatted values [R-package/R/utils.R:38]()

**Sources:** [R-package/R/utils.R:22-60]()

### Parameter Alias Resolution

The `.check_wrapper_param()` function resolves parameter aliases according to priority:

1. Main parameter name (highest priority)
2. First alias found in params
3. Keyword argument value (lowest priority)

Example: `num_iterations` has aliases `num_tree`, `n_estimators`, `num_round`, `num_boost_round` [R-package/R/utils.R:195-223]()

**Sources:** [R-package/R/utils.R:195-223]()

### Dataset Parameter Extraction

The `Dataset$get_params()` method filters parameters to return only Dataset-specific ones:

```r
# From lgb.Dataset.R:614-623
get_params = function() {
  dataset_params <- unname(unlist(.DATASET_PARAMETERS()))
  ret <- list()
  for (param_key in names(private$params)) {
    if (param_key %in% dataset_params) {
      ret[[param_key]] <- private$params[[param_key]]
    }
  }
  return(ret)
}
```

This prevents non-Dataset parameters (like `verbose`) from being incorrectly applied to Datasets.

**Sources:** [R-package/R/lgb.Dataset.R:609-623]()

## Reference Dataset Pattern

Datasets use a reference system where validation datasets inherit settings from training datasets:

### Reference Dataset Workflow

```mermaid
graph LR
    TrainDataset["Training Dataset<br/>categorical_feature<br/>colnames<br/>predictor<br/>params"]
    CreateValid["$create_valid()<br/>or lgb.Dataset.create.valid()"]
    ValidDataset["Validation Dataset<br/>reference = train_dataset"]
    Inherit["Inherits:<br/>categorical_feature<br/>colnames<br/>predictor<br/>params (merged)"]
    
    TrainDataset --> CreateValid
    CreateValid --> ValidDataset
    ValidDataset --> Inherit
```

When creating a validation dataset:
1. The `reference` parameter points to the training Dataset [R-package/R/lgb.Dataset.R:109]()
2. Categorical features, column names, and predictor are inherited [R-package/R/lgb.Dataset.R:110-112]()
3. Parameters are merged with priority given to validation-specific params [R-package/R/lgb.Dataset.R:103]()
4. The reference handle is passed to the C API [R-package/R/lgb.Dataset.R:193-196]()

**Sources:** [R-package/R/lgb.Dataset.R:95-122](), [R-package/R/lgb.Dataset.R:193-196]()

## Field Management

Dataset "fields" are metadata arrays associated with the data: `label`, `weight`, `group`, `init_score`.

### Field Access Pattern

| Field | Type | Purpose |
|-------|------|---------|
| `label` | numeric | Target values for supervised learning |
| `weight` | numeric | Sample weights for weighted training |
| `group` | integer | Group sizes for learning-to-rank |
| `init_score` | numeric | Initial predictions to boost from |

Fields are accessed via `get_field()` and `set_field()` methods:

```r
# From lgb.Dataset.R:464-512
get_field = function(field_name) {
  # Check if field is cached in private$info
  if (is.null(private$info[[field_name]])) {
    # Fetch from C++ if handle exists
    if (.is_null_handle(x = private$handle)) {
      stop("Cannot perform Dataset$get_field() before constructing Dataset.")
    }
    # Get field size and data via C API
    .Call(LGBM_DatasetGetFieldSize_R, ...)
    .Call(LGBM_DatasetGetField_R, ...)
  }
  return(private$info[[field_name]])
}
```

The `set_field()` method:
- Validates field_name against `.INFO_KEYS()` [R-package/R/lgb.Dataset.R:518-523]()
- Converts group to integer, others to numeric [R-package/R/lgb.Dataset.R:526-530]()
- Caches in `private$info` [R-package/R/lgb.Dataset.R:533]()
- Syncs to C++ if handle exists [R-package/R/lgb.Dataset.R:535-549]()
- Increments `private$version` to track changes [R-package/R/lgb.Dataset.R:547]()

**Sources:** [R-package/R/lgb.Dataset.R:21-23](), [R-package/R/lgb.Dataset.R:464-555]()

## Fast Single-Row Prediction

The package includes an optimization for repeated single-row predictions through pre-configured prediction state.

### Fast Predict Configuration

The `Booster$configure_fast_predict()` method creates a persistent prediction configuration:

```r
# From lgb.Booster.R:601-650
configure_fast_predict = function(csr = FALSE,
                                  start_iteration = NULL,
                                  num_iteration = NULL,
                                  rawscore = FALSE,
                                  predleaf = FALSE,
                                  predcontrib = FALSE,
                                  params = list()) {
  # Select appropriate init function
  if (!csr) {
    fun <- LGBM_BoosterPredictForMatSingleRowFastInit_R
  } else {
    fun <- LGBM_BoosterPredictForCSRSingleRowFastInit_R
  }
  
  # Create persistent config handle
  fast_handle <- .Call(fun, private$handle, ...)
  
  # Store configuration
  private$fast_predict_config <- list(
    handle = fast_handle,
    csr = as.logical(csr),
    ncols = ncols,
    # ... other params
  )
}
```

The `Predictor$predict()` method checks if fast config can be used:

```r
# From lgb.Predictor.R:486-515
check_can_use_fast_predict_config = function(...) {
  if (!NROW(private$fast_predict_config)) {
    return(FALSE)
  }
  # Verify all prediction parameters match config
  return(
    private$params == "" &&
    private$fast_predict_config$rawscore == rawscore &&
    # ... other checks
  )
}
```

If checks pass, uses `LGBM_BoosterPredictForMatSingleRowFast_R` or `LGBM_BoosterPredictForCSRSingleRowFast_R` instead of general prediction functions [R-package/R/lgb.Predictor.R:263-268,324-331,375-382]().

**Sources:** [R-package/R/lgb.Booster.R:601-650](), [R-package/R/lgb.Predictor.R:486-515,252-283,301-348,358-399]()

## Testing Infrastructure

The R package includes comprehensive test coverage using `testthat`.

### Test Organization

| Test File | Focus Area | Key Tests |
|-----------|-----------|-----------|
| `test_dataset.R` | Dataset creation, slicing, field management | Construction from matrices/files, field get/set, reference datasets, categorical features |
| `test_Predictor.R` | Prediction functionality | Multi-row vs single-row, sparse outputs, fast predict config, prediction types |
| `test_utils.R` | Utility functions | Parameter string conversion, alias resolution, interaction constraints |

### Handle Lifecycle Tests

Tests verify that finalizers work correctly and multiple finalization doesn't cause errors:

```r
# From test_dataset.R:358-374
test_that("Dataset's finalizer should not fail on an already-finalized Dataset", {
  dtest <- lgb.Dataset(data = test_data, label = test_label)
  expect_true(.is_null_handle(dtest$.__enclos_env__$private$handle))
  
  dtest$construct()
  expect_false(.is_null_handle(dtest$.__enclos_env__$private$handle))
  
  dtest$.__enclos_env__$private$finalize()
  expect_true(.is_null_handle(dtest$.__enclos_env__$private$handle))
  
  # calling finalize() a second time shouldn't cause any issues
  dtest$.__enclos_env__$private$finalize()
  expect_true(.is_null_handle(dtest$.__enclos_env__$private$handle))
})
```

### Sparse Matrix Support Tests

Tests verify correct handling of CSR (`dgRMatrix`), CSC (`dgCMatrix`), and sparse vector (`dsparseVector`) formats for both Dataset creation and prediction [R-package/tests/testthat/test_Predictor.R:116-145,539-598]().

**Sources:** [R-package/tests/testthat/test_dataset.R](), [R-package/tests/testthat/test_Predictor.R](), [R-package/tests/testthat/test_utils.R]()

---

For implementation details on the R6 class methods and their C API bindings, see [Core R6 Objects](#4.1).

For the complete training and prediction workflows including callbacks and evaluation, see [Training and Prediction Workflow](#4.2).

---

