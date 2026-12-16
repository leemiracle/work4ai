<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 6 Parameters and Configuration · fetched 2026-11-19 -->

# Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [R-package/tests/testthat/test_config.R](R-package/tests/testthat/test_config.R)
- [demo/guide-python/custom_rmsle.py](demo/guide-python/custom_rmsle.py)
- [demo/guide-python/custom_softmax.py](demo/guide-python/custom_softmax.py)
- [demo/rmm_plugin/rmm_mgpu_with_dask.py](demo/rmm_plugin/rmm_mgpu_with_dask.py)
- [demo/rmm_plugin/rmm_singlegpu.py](demo/rmm_plugin/rmm_singlegpu.py)
- [doc/build.rst](doc/build.rst)
- [doc/contrib/featuremap.rst](doc/contrib/featuremap.rst)
- [doc/faq.rst](doc/faq.rst)
- [doc/gpu/index.rst](doc/gpu/index.rst)
- [doc/parameter.rst](doc/parameter.rst)
- [doc/prediction.rst](doc/prediction.rst)
- [doc/treemethod.rst](doc/treemethod.rst)
- [doc/tutorials/custom_metric_obj.rst](doc/tutorials/custom_metric_obj.rst)
- [doc/tutorials/feature_interaction_constraint.rst](doc/tutorials/feature_interaction_constraint.rst)
- [doc/tutorials/learning_to_rank.rst](doc/tutorials/learning_to_rank.rst)
- [doc/tutorials/monotonic.rst](doc/tutorials/monotonic.rst)
- [doc/tutorials/param_tuning.rst](doc/tutorials/param_tuning.rst)
- [include/xgboost/global_config.h](include/xgboost/global_config.h)
- [python-package/packager/build_config.py](python-package/packager/build_config.py)
- [python-package/packager/nativelib.py](python-package/packager/nativelib.py)
- [python-package/packager/sdist.py](python-package/packager/sdist.py)
- [python-package/xgboost/libpath.py](python-package/xgboost/libpath.py)
- [python-package/xgboost/testing/ranking.py](python-package/xgboost/testing/ranking.py)
- [src/common/ranking_utils.h](src/common/ranking_utils.h)
- [src/global_config.cc](src/global_config.cc)
- [src/objective/lambdarank_obj.cc](src/objective/lambdarank_obj.cc)
- [src/objective/lambdarank_obj.cu](src/objective/lambdarank_obj.cu)
- [src/objective/lambdarank_obj.cuh](src/objective/lambdarank_obj.cuh)
- [src/objective/lambdarank_obj.h](src/objective/lambdarank_obj.h)
- [tests/cpp/common/test_parameter.cc](tests/cpp/common/test_parameter.cc)
- [tests/cpp/objective/test_lambdarank_obj.cc](tests/cpp/objective/test_lambdarank_obj.cc)
- [tests/cpp/objective/test_lambdarank_obj.cu](tests/cpp/objective/test_lambdarank_obj.cu)
- [tests/cpp/objective/test_lambdarank_obj.h](tests/cpp/objective/test_lambdarank_obj.h)
- [tests/cpp/test_global_config.cc](tests/cpp/test_global_config.cc)
- [tests/python/test_config.py](tests/python/test_config.py)
- [tests/python/test_ranking.py](tests/python/test_ranking.py)

</details>



This page provides a comprehensive reference for XGBoost's parameter system, covering how parameters control model training, prediction, and system behavior across all language bindings. Parameters determine everything from the boosting algorithm used to hardware acceleration, regularization, and objective functions.

For information about the data structures that parameters operate on, see [Data Handling System](#2.3). For details about the training process itself, see [Python Package](#3) in the high-level overview.

## Overview

XGBoost's parameter system is organized into several categories that control different aspects of the training and prediction pipeline. All language bindings (Python, R, JVM, CLI) converge on the same underlying C++ parameter system through the C API layer, ensuring consistent behavior across interfaces.

### Parameter Flow Through System Architecture

```mermaid
graph TB
    subgraph "Language Bindings"
        PyParams["Python: xgb.train(params=...)"]
        RParams["R: xgb.train(params=xgb.params(...))"]
        JVMParams["JVM: Map[String, Any]"]
    end
    
    subgraph "C API Layer"
        CAPI["XGBoosterCreate / XGBoosterSetParam<br/>c_api.cc"]
    end
    
    subgraph "Core Configuration System"
        LearnerConfig["Learner Configuration<br/>learner.cc"]
        BoosterParams["GradientBooster Params<br/>gbtree.cc / gblinear.cc"]
        TreeParams["TreeUpdater Params<br/>updater_quantile_hist.cc"]
        ObjParams["Objective Params<br/>objective.cc"]
    end
    
    subgraph "Parameter Categories"
        General["General Parameters<br/>booster, device, nthread"]
        TreeBased["Tree Booster Params<br/>max_depth, eta, gamma"]
        Linear["Linear Booster Params<br/>reg_lambda, reg_alpha"]
        Task["Learning Task Params<br/>objective, eval_metric"]
    end
    
    PyParams --> CAPI
    RParams --> CAPI
    JVMParams --> CAPI
    
    CAPI --> LearnerConfig
    LearnerConfig --> BoosterParams
    LearnerConfig --> ObjParams
    BoosterParams --> TreeParams
    
    LearnerConfig --> General
    BoosterParams --> TreeBased
    BoosterParams --> Linear
    LearnerConfig --> Task
```

**Sources:** [doc/parameter.rst:8-13](), [doc/parameter.rst:25-51](), [src/objective/lambdarank_obj.cc:33-36]()

### Parameter Categories

XGBoost parameters are organized into distinct categories based on their scope and purpose:

| Category | Purpose | Scope | Key Examples |
|----------|---------|-------|--------------|
| **Global Configuration** | System-wide settings that affect all operations | Process-level | `verbosity`, `use_rmm`, `nthread` |
| **General Parameters** | Control which algorithms are used | Per-model | `booster`, `device`, `validate_parameters` |
| **Tree Booster Parameters** | Configure tree-based models | `gbtree`, `dart` | `max_depth`, `eta`, `gamma`, `subsample` |
| **Linear Booster Parameters** | Configure linear models | `gblinear` | `lambda`, `alpha`, `updater` |
| **DART Parameters** | Configure dropout trees | `dart` | `rate_drop`, `skip_drop`, `normalize_type` |
| **Learning Task Parameters** | Define optimization objective | Per-model | `objective`, `eval_metric`, `base_score` |
| **Learning to Rank Parameters** | Configure ranking objectives | Ranking tasks | `lambdarank_pair_method`, `ndcg_exp_gain` |

**Sources:** [doc/parameter.rst:8-12](), [doc/parameter.rst:25-54](), [doc/parameter.rst:519-525]()

## Global Configuration

Global configuration parameters affect the entire XGBoost process and are set using `xgboost.config_context()` (Python) or `xgb.set.config()` (R).

```mermaid
graph LR
    Global["Global_Config<br/>include/xgboost/global_config.h"]
    Verbosity["verbosity<br/>0=silent, 1=warning<br/>2=info, 3=debug"]
    UseRMM["use_rmm<br/>RAPIDS memory mgmt"]
    NThread["nthread<br/>Global thread count"]
    CudaPool["use_cuda_async_pool<br/>CUDA driver pool"]
    
    Global --> Verbosity
    Global --> UseRMM
    Global --> NThread
    Global --> CudaPool
```

### Global Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `verbosity` | int | 0 | Verbosity of printing messages. 0=silent, 1=warning, 2=info, 3=debug |
| `use_rmm` | bool | false | Whether to use RAPIDS Memory Manager (RMM) for GPU memory |
| `use_cuda_async_pool` | bool | false | Use device memory pool in CUDA driver (XGBoost 3.2.0+) |
| `nthread` | int | auto | Global number of threads for OpenMP (overrides environment) |

**Sources:** [doc/parameter.rst:25-51](), [include/xgboost/global_config.h:1-20]()

## General Parameters

General parameters relate to which booster is used and hardware selection.

### Device Selection (XGBoost 2.0+)

The `device` parameter handles hardware acceleration selection.

| Parameter Value | Effect |
|----------------|--------|
| `cpu` | Use CPU (Default) |
| `cuda` | Use a GPU (CUDA device) |
| `cuda:<ordinal>` | Use specific GPU (e.g., `cuda:0`) |
| `gpu` | Default GPU device selection |

**Important:** In distributed environments, ordinal selection is handled by frameworks (Dask, Spark). Use `cuda` instead of `cuda:<ordinal>`.

**Sources:** [doc/parameter.rst:64-76](), [doc/gpu/index.rst:15-21]()

### Core General Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `booster` | string | `gbtree` | Booster to use: `gbtree`, `gblinear`, or `dart` |
| `device` | string | `cpu` | Device for XGBoost to run: `cpu`, `cuda`, `gpu` |
| `verbosity` | int | 1 | Message verbosity: 0 (silent) to 3 (debug) |
| `validate_parameters` | bool | false | Check whether a parameter is used or unknown |
| `nthread` | int | max | Number of parallel threads used to run XGBoost |

**Sources:** [doc/parameter.rst:55-94]()

## Tree Booster Parameters

Tree booster parameters control tree construction when `booster` is `gbtree` or `dart`.

### Essential Tree Parameters

| Parameter | Alias | Default | Description |
|-----------|-------|---------|-------------|
| `eta` | `learning_rate` | 0.3 | Step size shrinkage to prevent overfitting |
| `gamma` | `min_split_loss` | 0 | Minimum loss reduction for a further partition |
| `max_depth` | - | 6 | Maximum depth of a tree (0 = no limit) |
| `min_child_weight`| - | 1 | Minimum sum of instance weight (hessian) in a child |
| `subsample` | - | 1 | Subsample ratio of training instances |
| `sampling_method` | - | `uniform` | Method to sample training instances (`uniform`, `gradient_based`) |

**Sources:** [doc/parameter.rst:101-132]()

### Tree Method Selection

| Method | Description |
|--------|-------------|
| `exact` | Vanilla algorithm; iterates over all entries. Slow but accurate |
| `approx` | Uses sketching to build histograms; scalable for large data |
| `hist` | LightGBM-style histogram building. Fastest method |

**Sources:** [doc/treemethod.rst:16-51](), [doc/parameter.rst:159-170]()

## Learning to Rank Parameters

Ranking objectives (e.g., `rank:ndcg`, `rank:map`) use specialized parameters for pairwise comparisons and position debiasing.

### Ranking System Components

```mermaid
graph TB
    subgraph "Ranking Logic (src/objective/lambdarank_obj.cc)"
        LambdaObj["LambdaRankObj<br/>Base ranking class"]
        Cache["RankingCache<br/>ranking_utils.h"]
        PosBias["UpdatePositionBias<br/>cpu_impl / cuda_impl"]
    end
    
    subgraph "Ranking Parameters"
        PairMethod["lambdarank_pair_method<br/>mean / topk"]
        Unbiased["lambdarank_unbiased<br/>Boolean: Enable debiasing"]
        ExpGain["ndcg_exp_gain<br/>Boolean: 2^rel - 1"]
    end
    
    LambdaObj --> Cache
    LambdaObj --> PosBias
    Unbiased --> PosBias
```

### Ranking Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lambdarank_pair_method` | string | `topk` | Method to construct pairs: `mean` or `topk` |
| `lambdarank_num_pair_per_sample` | int | - | Number of pairs per sample for `mean` method |
| `lambdarank_unbiased` | bool | false | Enable "Unbiased LambdaMART" for position debiasing |
| `ndcg_exp_gain` | bool | true | Use exponential gain for NDCG (requires label < 32) |

**Sources:** [doc/parameter.rst:519-570](), [src/objective/lambdarank_obj.cc:89-99](), [doc/tutorials/learning_to_rank.rst:98-107]()

## Learning Task Parameters

These define the optimization objective and evaluation metrics.

### Objective Functions

| Objective | Task | Description |
|-----------|------|-------------|
| `reg:squarederror` | Regression | Mean Squared Error (Default) |
| `binary:logistic` | Classification | Logistic regression for binary classification |
| `multi:softprob` | Classification | Multi-class classification (returns probabilities) |
| `rank:ndcg` | Ranking | LambdaMART for NDCG optimization |

**Sources:** [doc/parameter.rst:382-413](), [doc/tutorials/learning_to_rank.rst:115-117]()

### Evaluation Metrics

| Metric | Task | Description |
|--------|------|-------------|
| `rmse` | Regression | Root Mean Squared Error |
| `auc` | Classification | Area Under Curve |
| `ndcg` | Ranking | Normalized Discounted Cumulative Gain |
| `map` | Ranking | Mean Average Precision |

**Sources:** [doc/parameter.rst:430-474](), [tests/python/test_ranking.py:113-116]()

## Prediction and Interaction Constraints

XGBoost supports constraints to enforce specific model behaviors.

### Monotonic Constraints
Enforces that the prediction must be a non-decreasing (1) or non-increasing (-1) function of a feature.
**Sources:** [doc/parameter.rst:224-226]()

### Interaction Constraints
Defines sets of features that are allowed to interact with each other. For example, `[[0, 1], [2, 3, 4]]` allows features 0 and 1 to interact, and features 2, 3, and 4 to interact, but no interaction between feature 0 and 2.
**Sources:** [doc/parameter.rst:228-233]()

## Prediction Options

Prediction behavior is controlled by flags in the `predict` method of the `Booster` object.

| Parameter | Effect |
|-----------|--------|
| `output_margin` | Output raw scores before transformation (e.g., logit for logistic) |
| `pred_leaf` | Output the index of the leaf node for each sample |
| `pred_contribs` | Output SHAP values (feature contributions) |
| `iteration_range` | Specify range of trees to use for prediction (e.g., `(0, 10)`) |

**Sources:** [doc/prediction.rst:15-65](), [doc/prediction.rst:73-80]()

---

