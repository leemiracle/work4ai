<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 4 R Package · fetched 2026-11-19 -->

# R Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/NAMESPACE](R-package/NAMESPACE)
- [R-package/R/callbacks.R](R-package/R/callbacks.R)
- [R-package/R/utils.R](R-package/R/utils.R)
- [R-package/R/xgb.Booster.R](R-package/R/xgb.Booster.R)
- [R-package/R/xgb.DMatrix.R](R-package/R/xgb.DMatrix.R)
- [R-package/R/xgb.cv.R](R-package/R/xgb.cv.R)
- [R-package/R/xgb.train.R](R-package/R/xgb.train.R)
- [R-package/R/xgboost.R](R-package/R/xgboost.R)
- [R-package/README.md](R-package/README.md)
- [R-package/man/a-compatibility-note-for-saveRDS-save.Rd](R-package/man/a-compatibility-note-for-saveRDS-save.Rd)
- [R-package/man/predict.xgb.Booster.Rd](R-package/man/predict.xgb.Booster.Rd)
- [R-package/man/xgb.attr.Rd](R-package/man/xgb.attr.Rd)
- [R-package/man/xgb.cv.Rd](R-package/man/xgb.cv.Rd)
- [R-package/man/xgb.params.Rd](R-package/man/xgb.params.Rd)
- [R-package/man/xgb.train.Rd](R-package/man/xgb.train.Rd)
- [R-package/man/xgboost.Rd](R-package/man/xgboost.Rd)
- [R-package/src/init.c](R-package/src/init.c)
- [R-package/src/xgboost_R.cc](R-package/src/xgboost_R.cc)
- [R-package/src/xgboost_R.h](R-package/src/xgboost_R.h)
- [R-package/tests/testthat/test_basic.R](R-package/tests/testthat/test_basic.R)
- [R-package/tests/testthat/test_callbacks.R](R-package/tests/testthat/test_callbacks.R)
- [R-package/tests/testthat/test_dmatrix.R](R-package/tests/testthat/test_dmatrix.R)
- [R-package/tests/testthat/test_helpers.R](R-package/tests/testthat/test_helpers.R)
- [R-package/vignettes/xgboost_introduction.Rmd](R-package/vignettes/xgboost_introduction.Rmd)
- [python-package/README.rst](python-package/README.rst)

</details>



## Purpose and Scope

This document describes the R package implementation of XGBoost, which provides R-idiomatic bindings to the core XGBoost library. The R package translates R data structures (matrices, data frames, sparse matrices) into XGBoost's internal formats and exposes training, prediction, and model management functionality through R functions.

For information about the core C++ implementation that this package wraps, see [Core C++ Implementation](#2). For Python-specific bindings, see [Python Package](#3). For JVM integration, see [JVM Packages](#5).

---

## Package Architecture

The R package follows a three-layer architecture: user-facing R functions, R-C bridge code, and the C API layer.

```mermaid
graph TB
    subgraph "User-Facing R Layer"
        xgboost["xgboost()<br/>High-level interface"]
        xgb_train["xgb.train()<br/>Low-level training"]
        xgb_cv["xgb.cv()<br/>Cross-validation"]
        xgb_DMatrix_R["xgb.DMatrix()<br/>xgb.QuantileDMatrix()"]
        predict_Booster["predict.xgb.Booster()"]
    end
    
    subgraph "R Helper Layer"
        utils["utils.R<br/>check.booster.params()<br/>check.custom.obj()<br/>xgb.iter.update()"]
        params_fn["xgb.params()<br/>Parameter constructor"]
        callbacks_R["callbacks.R<br/>xgb.Callback()<br/>xgb.cb.early.stop()"]
    end
    
    subgraph "R-C Bridge (C++)"
        xgboost_R_cc["xgboost_R.cc<br/>.Call() implementations"]
        XGBoosterCreate_R["XGBoosterCreate_R"]
        XGBoosterUpdateOneIter_R["XGBoosterUpdateOneIter_R"]
        XGDMatrixCreateFromMat_R["XGDMatrixCreateFromMat_R"]
        XGBoosterPredict_R["XGBoosterPredict_R"]
    end
    
    subgraph "C API Layer"
        c_api["c_api.cc<br/>XGBoosterCreate<br/>XGBoosterTrain<br/>XGDMatrixCreate*"]
    end
    
    xgboost --> xgb_DMatrix_R
    xgboost --> xgb_train
    xgb_train --> utils
    xgb_cv --> utils
    xgb_train --> params_fn
    xgb_train --> callbacks_R
    
    xgb_train --> xgboost_R_cc
    xgb_DMatrix_R --> xgboost_R_cc
    predict_Booster --> xgboost_R_cc
    
    xgboost_R_cc --> XGBoosterCreate_R
    xgboost_R_cc --> XGBoosterUpdateOneIter_R
    xgboost_R_cc --> XGDMatrixCreateFromMat_R
    xgboost_R_cc --> XGBoosterPredict_R
    
    XGBoosterCreate_R --> c_api
    XGBoosterUpdateOneIter_R --> c_api
    XGDMatrixCreateFromMat_R --> c_api
    XGBoosterPredict_R --> c_api
```

**Sources:** [R-package/R/xgb.train.R:1-412](), [R-package/R/xgboost.R:1-1010](), [R-package/src/xgboost_R.cc:1-1572]()

---

## Core Training Functions

The R package provides three main entry points for model training, each serving different use cases. For detailed documentation on training parameters and execution flow, see [Training and Cross-Validation](#4.2).

### Function Hierarchy

```mermaid
graph TB
    subgraph "User Entry Points"
        xgboost_fn["xgboost()<br/>data.frame, matrix<br/>Factor/Surv y"]
        xgb_train_fn["xgb.train()<br/>xgb.DMatrix only<br/>Custom obj/metric"]
        xgb_cv_fn["xgb.cv()<br/>xgb.DMatrix only<br/>Cross-validation"]
    end
    
    subgraph "Data Processing"
        process_x["process.x.and.col.args()<br/>Convert data to DMatrix"]
        process_y["process.y.margin.and.objective()<br/>Handle factor/Surv/numeric"]
        xgb_DMatrix["xgb.DMatrix()"]
    end
    
    subgraph "Training Loop"
        xgb_Booster["xgb.Booster()<br/>Create/load booster"]
        xgb_iter_update["xgb.iter.update()<br/>Single iteration update"]
        xgb_iter_eval["xgb.iter.eval()<br/>Evaluate metrics"]
        callbacks["Callback execution<br/>.execute.cb.*"]
    end
    
    subgraph "C API Calls"
        XGBoosterCreate["XGBoosterCreate_R"]
        XGBoosterUpdateOneIter["XGBoosterUpdateOneIter_R"]
        XGBoosterTrainOneIter["XGBoosterTrainOneIter_R"]
        XGBoosterEvalOneIter["XGBoosterEvalOneIter_R"]
    end
    
    xgboost_fn --> process_x
    xgboost_fn --> process_y
    process_x --> xgb_DMatrix
    process_y --> xgb_DMatrix
    xgb_DMatrix --> xgb_train_fn
    
    xgb_train_fn --> xgb_Booster
    xgb_cv_fn --> xgb_Booster
    
    xgb_train_fn --> xgb_iter_update
    xgb_train_fn --> xgb_iter_eval
    xgb_train_fn --> callbacks
    
    xgb_Booster --> XGBoosterCreate
    xgb_iter_update --> XGBoosterUpdateOneIter
    xgb_iter_update --> XGBoosterTrainOneIter
    xgb_iter_eval --> XGBoosterEvalOneIter
```

### xgb.train()

The primary low-level training interface that operates exclusively on `xgb.DMatrix` objects. Located at [R-package/R/xgb.train.R:113-234](), it provides:

- Direct control over training parameters via `params` argument.
- Support for custom objective and evaluation functions (`objective`, `custom_metric`).
- Evaluation monitoring through `evals` named list.
- Callback system for training control.

### xgboost()

A higher-level convenience function at [R-package/R/xgboost.R:7-67]() that accepts standard R data types like `data.frame` and `matrix`. It handles automatic conversion and objective selection based on the class of `y` [R-package/R/xgboost.R:111-125]().

### xgb.cv()

Cross-validation function at [R-package/R/xgb.cv.R:111-115]() that partitions data into folds and trains multiple boosters synchronously to return aggregated evaluation metrics.

**Sources:** [R-package/R/xgb.train.R:1-234](), [R-package/R/xgboost.R:1-125](), [R-package/R/xgb.cv.R:1-115](), [R-package/R/utils.R:70-135]()

---

## Data Matrix System

XGBoost's data representation in R centers around the `xgb.DMatrix` class, which wraps the C API's `DMatrixHandle`. For technical details on the R-C++ bridge and memory management, see [Core R Interface](#4.1).

### DMatrix Construction Pipeline

```mermaid
graph LR
    subgraph "R Input Types"
        matrix_R["matrix<br/>(numeric/integer/logical)"]
        df_R["data.frame<br/>(with factor support)"]
        dgC["dgCMatrix<br/>(CSC sparse)"]
        dgR["dgRMatrix<br/>(CSR sparse)"]
        file_path["Character path<br/>(.libsvm, .buffer)"]
    end
    
    subgraph "xgb.DMatrix Constructor"
        dispatch["Type dispatch<br/>typeof() check"]
        process_df[".process.df.for.dmatrix()<br/>Handle factors"]
    end
    
    subgraph "C++ Bridge Functions"
        XGDMatrixCreateFromMat["XGDMatrixCreateFromMat_R"]
        XGDMatrixCreateFromDF["XGDMatrixCreateFromDF_R"]
        XGDMatrixCreateFromCSC["XGDMatrixCreateFromCSC_R"]
        XGDMatrixCreateFromCSR["XGDMatrixCreateFromCSR_R"]
        XGDMatrixCreateFromURI["XGDMatrixCreateFromURI_R"]
    end
    
    subgraph "Array Interface"
        MakeArrayInterfaceFromRMat["MakeArrayInterfaceFromRMat()"]
        MakeArrayInterfaceFromRDataFrame["MakeArrayInterfaceFromRDataFrame()"]
        MakeJsonConfigForArray["MakeJsonConfigForArray()"]
    end
    
    subgraph "C API"
        XGDMatrixCreateFromCSREx["XGDMatrixCreateFromCSREx"]
        XGProxyDMatrixCreate["XGProxyDMatrixCreate"]
    end
    
    matrix_R --> dispatch
    df_R --> process_df
    dgC --> dispatch
    dgR --> dispatch
    file_path --> dispatch
    
    dispatch --> XGDMatrixCreateFromMat
    process_df --> XGDMatrixCreateFromDF
    dispatch --> XGDMatrixCreateFromCSC
    dispatch --> XGDMatrixCreateFromCSR
    dispatch --> XGDMatrixCreateFromURI
    
    XGDMatrixCreateFromMat --> MakeArrayInterfaceFromRMat
    XGDMatrixCreateFromDF --> MakeArrayInterfaceFromRDataFrame
    XGDMatrixCreateFromMat --> MakeJsonConfigForArray
    
    MakeArrayInterfaceFromRMat --> XGProxyDMatrixCreate
    XGDMatrixCreateFromCSC --> XGDMatrixCreateFromCSREx
    XGDMatrixCreateFromCSR --> XGDMatrixCreateFromCSREx
```

### xgb.DMatrix Constructor

The main constructor at [R-package/R/xgb.DMatrix.R:105-122]() dispatches based on input type:

| Input Type | Handler | C++ Function | Notes |
|------------|---------|--------------|-------|
| `character` | File path | `XGDMatrixCreateFromURI_R` [R-package/R/xgb.DMatrix.R:146]() | Supports URI strings |
| `matrix` | Dense array | `XGDMatrixCreateFromMat_R` [R-package/R/xgb.DMatrix.R:148-150]() | Uses array interface |
| `dgCMatrix` | CSC sparse | `XGDMatrixCreateFromCSC_R` [R-package/R/xgb.DMatrix.R:152-160]() | From `Matrix` package |
| `dgRMatrix` | CSR sparse | `XGDMatrixCreateFromCSR_R` [R-package/R/xgb.DMatrix.R:162-170]() | From `Matrix` package |

### xgb.QuantileDMatrix

Specialized constructor at [R-package/R/xgb.DMatrix.R:318-323]() that creates a pre-quantized DMatrix for the histogram method. This is more memory-efficient as it applies quantization during construction rather than as a separate step.

**Sources:** [R-package/R/xgb.DMatrix.R:1-323](), [R-package/src/xgboost_R.cc:109-213](), [R-package/src/xgboost_R.cc:444-547]()

---

## Model Objects and Prediction

### xgb.Booster Structure

The `xgb.Booster` object is an external pointer to the C++ Booster class, managed via R's garbage collector.

```mermaid
graph TB
    subgraph "xgb.Booster Object"
        ptr["ptr<br/>externalptr to C BoosterHandle"]
        class_attr["class = 'xgb.Booster'"]
        R_attrs["R attributes<br/>(not saved by xgb.save)"]
        params_attr["params - training parameters"]
        eval_log["evaluation_log - data.table"]
    end
    
    subgraph "Booster Attributes (saved)"
        xgb_attrs["XGBoost attributes<br/>(jsonifiable)"]
        accessed_via["Accessed via<br/>xgb.attr()<br/>xgb.attributes()"]
    end
    
    ptr --> class_attr
    ptr --> R_attrs
    R_attrs --> params_attr
    R_attrs --> eval_log
    
    ptr -.->|"stored in C++ Booster"| xgb_attrs
```

The booster handle is retrieved and validated using `xgb.get.handle()` [R-package/R/xgb.Booster.R:63-76](), which checks for null pointers via `XGCheckNullPtr_R` [R-package/R/xgb.Booster.R:58]().

### Prediction Interface

The `predict.xgb.Booster()` method [R-package/R/xgb.Booster.R:78-151]() provides various prediction modes including transformed values, raw margins, leaf indices, and feature contributions (SHAP). It internally calls `XGBoosterPredictFromDMatrix_R` [R-package/src/xgboost_R.cc:1190-1325]().

**Sources:** [R-package/R/xgb.Booster.R:1-151](), [R-package/src/xgboost_R.cc:1190-1325]()

---

## R-C Bridge Layer

The bridge between R and the C API is implemented in [R-package/src/xgboost_R.cc](), which provides `.Call()` entry points registered in [R-package/src/init.c:18-104]().

### Array Interface Conversion

Dense matrices and data frames are converted using a JSON-based array interface [R-package/src/xgboost_R.cc:109-213](). This avoids unnecessary data copies by sharing memory where possible.

Key conversions:
- R matrices use column-major order, specified as `linalg::Order::kF` [R-package/src/xgboost_R.cc:126]().
- Missing value handling: defaults to `R_NaInt` for integer arrays or `NaN` for reals [R-package/src/xgboost_R.cc:218-222]().

For more details on the .Call mechanism, see [Core R Interface](#4.1).

**Sources:** [R-package/src/xgboost_R.cc:1-213](), [R-package/src/init.c:18-104]()

---

## Parameter System

The R package uses `xgb.params()` [R-package/R/xgb.train.R:415-430]() to construct a named list of parameters. These are validated and normalized by `check.booster.params()` [R-package/R/utils.R:75-135](), which handles:
- Conversion of `.` to `_` in parameter names [R-package/R/utils.R:80]().
- Parsing of `monotone_constraints` and `interaction_constraints` [R-package/R/utils.R:106-125]().

For details on custom objective and metric integration, see [Training and Cross-Validation](#4.2).

**Sources:** [R-package/R/xgb.train.R:415-430](), [R-package/R/utils.R:75-135]()

---

## Callbacks and Training Control

Callbacks allow users to inject logic into the training loop. Built-in callbacks include:
- `xgb.cb.early.stop()`: Stops training if performance plateaus [R-package/R/xgb.train.R:71-79]().
- `xgb.cb.print.evaluation()`: Displays progress to the console [R-package/R/xgb.train.R:39-43]().
- `xgb.cb.save.model()`: Periodically saves the booster to disk [R-package/R/xgb.train.R:83-85]().

For more information on the callback lifecycle, see [Training and Cross-Validation](#4.2).

**Sources:** [R-package/R/xgb.train.R:39-85](), [R-package/R/NAMESPACE:38-44]()

---

