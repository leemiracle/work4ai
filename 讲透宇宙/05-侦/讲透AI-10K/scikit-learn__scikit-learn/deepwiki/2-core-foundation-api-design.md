<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 2 Core Foundation & API Design · fetched 2026-11-19 -->

# Core Foundation & API Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.rst](README.rst)
- [build_tools/circle/build_doc.sh](build_tools/circle/build_doc.sh)
- [build_tools/circle/doc_environment.yml](build_tools/circle/doc_environment.yml)
- [build_tools/circle/doc_min_dependencies_environment.yml](build_tools/circle/doc_min_dependencies_environment.yml)
- [build_tools/update_environments_and_lock_files.py](build_tools/update_environments_and_lock_files.py)
- [doc/Makefile](doc/Makefile)
- [doc/conf.py](doc/conf.py)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [doc/whats_new/v1.3.rst](doc/whats_new/v1.3.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)
- [sklearn/base.py](sklearn/base.py)
- [sklearn/tests/test_base.py](sklearn/tests/test_base.py)
- [sklearn/utils/_tags.py](sklearn/utils/_tags.py)
- [sklearn/utils/tests/test_tags.py](sklearn/utils/tests/test_tags.py)

</details>



## Purpose and Scope

This document describes scikit-learn's foundational API design that all estimators must follow. It covers the `BaseEstimator` class and its core protocols, mixin classes that define estimator types, the tag system for declaring capabilities, and the validation framework that ensures API compliance. 

For specific validation utilities (data validation, array checking), see [Data Validation System](#2.2). For parameter constraint validation, see [Parameter Validation System](#2.4). For detailed testing of estimator compliance, see [Estimator Validation and Testing](#2.3).

---

## BaseEstimator: The Foundation Class

All scikit-learn estimators inherit from `BaseEstimator`, which provides the fundamental API that enables interoperability with meta-estimators like `Pipeline` and `GridSearchCV`. The class implements essential protocols for parameter management, cloning, serialization, and capability declaration.

**Core Design Principle**: Estimator `__init__` methods must only store parameters as attributes without performing any logic or validation. All computation happens in `fit()`.

### BaseEstimator Class Diagram

```mermaid
classDiagram
    class BaseEstimator {
        +get_params(deep=True) dict
        +set_params(**params) self
        +__sklearn_clone__() BaseEstimator
        +__sklearn_tags__() Tags
        +_validate_params() None
        +__getstate__() dict
        +__setstate__(state) None
        +__repr__() str
        -_get_param_names() list
        -_get_params_html() ParamsDict
    }
    
    class ClassifierMixin {
        +score(X, y, sample_weight) float
        +__sklearn_tags__() Tags
    }
    
    class RegressorMixin {
        +score(X, y, sample_weight) float
        +__sklearn_tags__() Tags
    }
    
    class TransformerMixin {
        +fit_transform(X, y) array
        +__sklearn_tags__() Tags
    }
    
    class ClusterMixin {
        +fit_predict(X, y) array
        +__sklearn_tags__() Tags
    }
    
    BaseEstimator <|-- ClassifierMixin
    BaseEstimator <|-- RegressorMixin
    BaseEstimator <|-- TransformerMixin
    BaseEstimator <|-- ClusterMixin
    
    note for BaseEstimator "Defined in sklearn/base.py:165-497\nProvides parameter introspection,\ncloning, and validation"
```

**Sources**: [sklearn/base.py:165-497]()

---

## Parameter Management: get_params and set_params

The `get_params()` and `set_params()` methods enable parameter introspection and modification, which is critical for hyperparameter tuning with `GridSearchCV` and meta-estimators.

### Parameter Management Flow

```mermaid
graph TB
    Init["__init__(param1=1, param2=2)"]
    Store["Store params as attributes<br/>self.param1 = param1<br/>self.param2 = param2"]
    GetParams["get_params(deep=True)"]
    Introspect["Introspect __init__ signature<br/>via _get_param_names()"]
    CollectShallow["Collect shallow params<br/>{'param1': 1, 'param2': 2}"]
    CollectDeep["Recursively collect<br/>nested estimator params<br/>{'param1__subparam': value}"]
    SetParams["set_params(**params)"]
    Validate["Validate param names<br/>against get_params()"]
    UpdateShallow["Update shallow params<br/>setattr(self, key, value)"]
    UpdateNested["Recursively update<br/>nested estimator params<br/>via nested.set_params()"]
    
    Init --> Store
    GetParams --> Introspect
    Introspect --> CollectShallow
    CollectShallow --> CollectDeep
    SetParams --> Validate
    Validate --> UpdateShallow
    Validate --> UpdateNested
    
    note1["Deep=True enables nested<br/>parameter access with<br/>double underscore notation:<br/>'estimator__C'"]
    note2["Used by GridSearchCV to<br/>set parameters during<br/>hyperparameter search"]
    
    CollectDeep -.-> note1
    SetParams -.-> note2
```

**Key Implementation Details**:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `_get_param_names()` | Extract parameter names from `__init__` signature | [sklearn/base.py:210-238]() |
| `get_params(deep=True)` | Return dict of parameter name → value mappings | [sklearn/base.py:240-262]() |
| `set_params(**params)` | Set estimator parameters, supporting nested notation | [sklearn/base.py:338-380]() |

**Nested Parameter Convention**: For meta-estimators containing sub-estimators, use double underscore (`__`) to access nested parameters: `"estimator__C"` accesses `estimator.C`.

**Sources**: [sklearn/base.py:210-380](), [doc/developers/develop.rst:353-412]()

---

## Cloning Protocol

The `clone()` function creates a new unfitted estimator with the same parameters but without fitted attributes. This is essential for cross-validation and hyperparameter search where the same estimator configuration must be fitted multiple times on different data.

### Clone Implementation Flow

```mermaid
graph TB
    CloneCall["clone(estimator)"]
    CheckProtocol["Check for<br/>__sklearn_clone__<br/>method"]
    CustomClone["Call estimator.<br/>__sklearn_clone__()"]
    DefaultClone["_clone_parametrized(estimator)"]
    GetParams["estimator.get_params(deep=False)"]
    CloneParams["Recursively clone<br/>nested estimators"]
    Constructor["klass(**new_params)"]
    CopyMetadata["Copy _metadata_request<br/>and _sklearn_output_config"]
    ValidateClone["Verify params match<br/>via get_params()"]
    ReturnClone["Return unfitted clone"]
    
    CloneCall --> CheckProtocol
    CheckProtocol -->|exists| CustomClone
    CheckProtocol -->|missing| DefaultClone
    DefaultClone --> GetParams
    GetParams --> CloneParams
    CloneParams --> Constructor
    Constructor --> CopyMetadata
    CopyMetadata --> ValidateClone
    ValidateClone --> ReturnClone
    CustomClone --> ReturnClone
    
    note1["Custom protocol allows<br/>special behavior like<br/>FrozenEstimator returning self"]
    note2["Only constructor params<br/>are cloned, not fitted<br/>attributes ending in _"]
    
    CustomClone -.-> note1
    GetParams -.-> note2
```

**Clone Function Signature**:
```python
def clone(estimator, *, safe=True)
```

**Custom Clone Protocol**: Estimators can implement `__sklearn_clone__()` to customize cloning behavior. For example, `FrozenEstimator` returns `self` to preserve fitted state [sklearn/base.py:95-97]().

**Sources**: [sklearn/base.py:46-162](), [sklearn/tests/test_base.py:131-245]()

---

## Tags System: Capability Declaration

The tags system allows estimators to declare their capabilities, constraints, and expected behavior through the `__sklearn_tags__()` method. Tags replace the older `_more_tags()` pattern and provide structured metadata.

### Tags Hierarchy

```mermaid
classDiagram
    class Tags {
        +estimator_type: str | None
        +target_tags: TargetTags
        +transformer_tags: TransformerTags | None
        +classifier_tags: ClassifierTags | None
        +regressor_tags: RegressorTags | None
        +input_tags: InputTags
        +array_api_support: bool
        +no_validation: bool
        +non_deterministic: bool
        +requires_fit: bool
        +_skip_test: bool
    }
    
    class TargetTags {
        +required: bool
        +one_d_labels: bool
        +two_d_labels: bool
        +positive_only: bool
        +multi_output: bool
        +single_output: bool
    }
    
    class InputTags {
        +one_d_array: bool
        +two_d_array: bool
        +three_d_array: bool
        +sparse: bool
        +categorical: bool
        +string: bool
        +dict: bool
        +positive_only: bool
        +allow_nan: bool
        +pairwise: bool
    }
    
    class TransformerTags {
        +preserves_dtype: list
    }
    
    class ClassifierTags {
        +poor_score: bool
        +multi_class: bool
        +multi_label: bool
    }
    
    class RegressorTags {
        +poor_score: bool
        +multi_label: bool
    }
    
    Tags *-- TargetTags
    Tags *-- InputTags
    Tags o-- TransformerTags
    Tags o-- ClassifierTags
    Tags o-- RegressorTags
    
    note for Tags "Base tags defined in<br/>BaseEstimator.__sklearn_tags__()<br/>at sklearn/base.py:475-482"
```

**Tag Override Pattern**:
```python
def __sklearn_tags__(self):
    tags = super().__sklearn_tags__()
    tags.input_tags.allow_nan = True
    return tags
```

**Common Tags**:

| Tag | Purpose | Default |
|-----|---------|---------|
| `estimator_type` | Type: "classifier", "regressor", "transformer", "clusterer" | `None` |
| `target_tags.required` | Whether `fit(X, y)` requires `y` | `False` |
| `input_tags.allow_nan` | Can handle NaN values in input | `False` |
| `input_tags.sparse` | Can handle sparse matrices | Inferred |
| `array_api_support` | Supports Array API backends | `False` |

**Sources**: [sklearn/base.py:475-482](), [sklearn/utils/_tags.py:28-100]()

---

## Mixin Classes: Defining Estimator Types

Mixins provide default implementations for type-specific behavior. They set appropriate tags and implement default `score()` methods.

### Mixin Responsibilities

```mermaid
graph LR
    subgraph "ClassifierMixin"
        CM_Tags["Sets estimator_type='classifier'<br/>Sets target_tags.required=True"]
        CM_Score["score() uses accuracy_score"]
    end
    
    subgraph "RegressorMixin"
        RM_Tags["Sets estimator_type='regressor'<br/>Sets target_tags.required=True"]
        RM_Score["score() uses r2_score"]
    end
    
    subgraph "TransformerMixin"
        TM_Tags["Sets estimator_type='transformer'"]
        TM_FitTransform["fit_transform() calls<br/>fit().transform()"]
    end
    
    subgraph "ClusterMixin"
        CLM_Tags["Sets estimator_type='clusterer'"]
        CLM_FitPredict["fit_predict() calls<br/>fit().predict()"]
    end
    
    BaseEstimator --> ClassifierMixin
    BaseEstimator --> RegressorMixin
    BaseEstimator --> TransformerMixin
    BaseEstimator --> ClusterMixin
```

**Mixin Inheritance Order**: Always place mixins on the left and `BaseEstimator` on the right for correct Method Resolution Order (MRO):

```python
class MyClassifier(ClassifierMixin, BaseEstimator):  # CORRECT
    ...
```

**Mixin Implementations**:

| Mixin | Location | Key Methods |
|-------|----------|-------------|
| `ClassifierMixin` | [sklearn/base.py:499-567]() | `score()` → `accuracy_score` |
| `RegressorMixin` | [sklearn/base.py:569-649]() | `score()` → `r2_score` |
| `TransformerMixin` | [sklearn/base.py:651-807]() | `fit_transform()`, `set_output()` |
| `ClusterMixin` | [sklearn/base.py:871-957]() | `fit_predict()` |

**Sources**: [sklearn/base.py:499-967](), [doc/developers/develop.rst:434-459]()

---

## Parameter Validation: _validate_params

The `_validate_params()` method validates constructor parameters against constraints defined in `_parameter_constraints`. This separates validation logic from `__init__`, allowing the same validation to work with `set_params()`.

### Parameter Validation Architecture

```mermaid
graph TB
    Constructor["__init__(param1, param2)<br/>Stores params only,<br/>no validation"]
    Fit["fit(X, y)"]
    ValidateParams["_validate_params()"]
    Constraints["_parameter_constraints<br/>class attribute"]
    CheckType["Check parameter types<br/>via validate_parameter_constraints"]
    CheckValues["Check parameter values<br/>against Interval, StrOptions"]
    RaiseError["Raise InvalidParameterError<br/>with helpful message"]
    ProceedFit["Proceed with fitting"]
    
    Constructor --> Fit
    Fit --> ValidateParams
    ValidateParams --> Constraints
    Constraints --> CheckType
    CheckType --> CheckValues
    CheckValues -->|valid| ProceedFit
    CheckValues -->|invalid| RaiseError
    
    note1["Constraints defined<br/>per-estimator as:<br/>_parameter_constraints = {<br/>  'param': [Interval(...)]<br/>}"]
    note2["Called automatically<br/>in fit() before<br/>any computation"]
    
    Constraints -.-> note1
    ValidateParams -.-> note2
```

**Example Parameter Constraints**:
```python
class MyEstimator(BaseEstimator):
    _parameter_constraints = {
        "alpha": [Interval(numbers.Real, 0, None, closed="left")],
        "solver": [StrOptions({"lbfgs", "saga"})],
    }
```

For detailed information on constraint types and the validation system, see [Parameter Validation System](#2.4).

**Sources**: [sklearn/base.py:484-496](), [sklearn/utils/_param_validation.py:25-80]()

---

## Estimator Validation Framework

The validation framework ensures estimators comply with scikit-learn's API through automated testing. It consists of `check_estimator()` and `parametrize_with_checks()`.

### Validation Framework Architecture

```mermaid
graph TB
    subgraph "Public API"
        CheckEstimator["check_estimator(estimator)<br/>Run all checks,<br/>return results"]
        Parametrize["parametrize_with_checks(estimators)<br/>pytest decorator"]
    end
    
    subgraph "Core Generator"
        Generator["estimator_checks_generator(estimator)<br/>Yield (estimator, check) pairs"]
        YieldAPI["_yield_api_checks(estimator)"]
        YieldLegacy["_yield_all_checks(estimator)"]
    end
    
    CheckEstimator --> Generator
    Parametrize --> Generator
    Generator --> YieldAPI
    Generator --> YieldLegacy
```

**Usage Patterns**:

**Direct Validation**:
```python
from sklearn.utils.estimator_checks import check_estimator
check_estimator(MyEstimator())
```

For details, see [Estimator Validation and Testing](#2.3).

**Sources**: [sklearn/utils/estimator_checks.py:513-917](), [sklearn/tests/test_base.py:131-245]()

---

## Universal Attributes

Certain attributes are set automatically across all estimators for consistency.

### Standard Fitted Attributes

| Attribute | Type | Purpose | Set By |
|-----------|------|---------|--------|
| `n_features_in_` | int | Number of features seen during `fit` | `validate_data()` |
| `feature_names_in_` | ndarray | Feature names if input was DataFrame | `validate_data()` |

**Fitted Attribute Convention**: All attributes learned from data must end with a single underscore (`_`). This distinguishes them from constructor parameters.

**Sources**: [doc/developers/develop.rst:237-252](), [sklearn/utils/validation.py:40-43]()

---

## Integration with Meta-Estimators

The BaseEstimator protocol enables seamless integration with meta-estimators:

### Meta-Estimator Integration Points

```mermaid
graph LR
    subgraph "Pipeline"
        P_Clone["clone() each step"]
        P_GetParams["get_params(deep=True)<br/>for nested access"]
        P_SetParams["set_params()<br/>with __ notation"]
    end
    
    subgraph "GridSearchCV"
        G_Clone["clone() base estimator"]
        G_SetParams["set_params()<br/>for each param combo"]
        G_Score["score()<br/>for evaluation"]
    end
    
    BaseEstimator --> P_Clone
    BaseEstimator --> G_Clone
```

**Key Integration Points**:
1. `clone()` for creating independent copies
2. `get_params(deep=True)` for nested parameter access
3. `set_params()` for hyperparameter tuning
4. `fit()` returns `self` for method chaining

**Sources**: [sklearn/base.py:46-162](), [doc/developers/develop.rst:25-31]()

---

