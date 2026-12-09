<!-- source: DeepWiki mcp.deepwiki.com · repo interpretml/interpret · page 3 Explainable Boosting Machine (EBM) · fetched 2026-11-28 -->

# Explainable Boosting Machine (EBM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [R/DESCRIPTION](R/DESCRIPTION)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [python/interpret-core/interpret/develop.py](python/interpret-core/interpret/develop.py)
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py](python/interpret-core/interpret/glassbox/_ebm/_boost.py)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_measure_interactions.py](python/interpret-core/interpret/utils/_measure_interactions.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret/utils/_rank_interactions.py](python/interpret-core/interpret/utils/_rank_interactions.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py](python/interpret-core/tests/glassbox/ebm/test_ebm.py)
- [scripts/release_process.txt](scripts/release_process.txt)
- [shared/libebm/inc/libebm.h](shared/libebm/inc/libebm.h)
- [shared/libebm/tests/libebm_test.cpp](shared/libebm/tests/libebm_test.cpp)
- [shared/libebm/tests/libebm_test.hpp](shared/libebm/tests/libebm_test.hpp)

</details>



Explainable Boosting Machine (EBM) is the primary interpretable machine learning model in the InterpretML library. EBM combines the high accuracy of modern machine learning techniques like gradient boosting with the interpretability of traditional Generalized Additive Models (GAMs). This document provides a technical overview of the EBM algorithm, its implementation, and its key features. For details on EBM training process, see [EBM Training Process](#3.1), and for information about how data is preprocessed for EBMs, see [EBM Data Preprocessing](#3.2).

## Algorithm Overview

EBMs are a type of GAM that uses modern machine learning techniques to improve model performance while maintaining interpretability. The core idea is to model the target as a sum of feature functions:

```
y = g(β₀ + f₁(x₁) + f₂(x₂) + ... + fₙ(xₙ) + Σfᵢⱼ(xᵢ, xⱼ))
```

Where:
- g is a link function (e.g., logit for classification, identity for regression)
- β₀ is the intercept
- fᵢ(xᵢ) are feature functions learned from data
- fᵢⱼ(xᵢ, xⱼ) are interaction functions (optional)

EBMs learn these functions using gradient boosting with shallow decision trees (usually stumps), making the model capable of capturing non-linear relationships while remaining interpretable.

Sources:
- [README.md:37-39]()
- [README.md:156-174]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222]()

## Architecture

### Algorithm Implementation Structure

```mermaid
flowchart TB
    subgraph "EBM Implementation Architecture"
        direction TB
        
        libebmCore["libebm (C++ Core)"]
        pythonWrapper["Python EBM Wrapper"]
        
        subgraph "C++ Components"
            booster["Booster - Training Engine"]
            interaction["InteractionDetector"]
            binning["Feature Discretization"]
            compute["SIMD Optimized Computation"]
        end
        
        subgraph "Python Components"
            ebmClass["ExplainableBoostingClassifier/Regressor"]
            dataPrep["EBM Data Preprocessing"]
            explain["Explanation Generation"]
        end
        
        libebmCore --> booster
        libebmCore --> interaction
        libebmCore --> binning
        libebmCore --> compute
        
        pythonWrapper --> libebmCore
        pythonWrapper --> ebmClass
        ebmClass --> dataPrep
        ebmClass --> explain
    end
```

Sources:
- [shared/libebm/inc/libebm.h:1-320]()
- [python/interpret-core/interpret/utils/_native.py:20-67]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-436]()

### Training and Data Flow

```mermaid
flowchart LR
    rawData["Raw Input Data"] --> preprocessing["Data Preprocessing\nBinning & Discretization"]
    preprocessing --> training["Model Training"]
    
    subgraph "Training Process"
        boostInit["Initialize Model"]
        boostCycle["Cyclic Boosting"]
        interactionDetect["Interaction Detection"]
        smoothing["Feature Function Smoothing"]
    end
    
    training --> boostInit
    boostInit --> boostCycle
    boostCycle --> interactionDetect
    interactionDetect --> smoothing
    
    training --> finalModel["Trained EBM Model"]
    finalModel --> explanations["Generate Explanations"]
    explanations --> globalExp["Global Explanations"]
    explanations --> localExp["Local Explanations"]
    
    subgraph "Performance Optimizations"
        simd["SIMD Acceleration"]
        parallel["Parallel Processing"]
        bagging["Bagging"]
    end
    
    simd -.-> training
    parallel -.-> training
    bagging -.-> training
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:15-314]()
- [python/interpret-core/interpret/utils/_measure_interactions.py:33-291]()
- [python/interpret-core/interpret/utils/_rank_interactions.py:18-80]()

## Key Components

### Model Classes

The primary Python interfaces to EBM are the `ExplainableBoostingClassifier` and `ExplainableBoostingRegressor` classes, which inherit from scikit-learn's `BaseEstimator` and appropriate mixins, making them compatible with scikit-learn's API. There are also privacy-preserving variants: `DPExplainableBoostingClassifier` and `DPExplainableBoostingRegressor`.

```mermaid
classDiagram
    class BaseEstimator {
        +fit()
        +predict()
    }
    
    class ClassifierMixin {
        +predict_proba()
        +score()
    }
    
    class RegressorMixin {
        +score()
    }
    
    class ExplainerMixin {
        +explain_global()
        +explain_local()
    }
    
    class EBMModel {
        +feature_names
        +feature_types
        +max_bins
        +interactions
        +learning_rate
        +validation_size
        +fit()
        +eval_terms()
        #_clean_exclude()
    }
    
    class ExplainableBoostingClassifier {
        +predict_proba()
        +predict()
        +decision_function()
    }
    
    class ExplainableBoostingRegressor {
        +predict()
    }
    
    class DPExplainableBoostingClassifier {
        +epsilon
        +delta
        +composition
    }
    
    class DPExplainableBoostingRegressor {
        +epsilon
        +delta
        +composition
    }
    
    BaseEstimator <|-- EBMModel
    ExplainerMixin <|-- EBMModel
    EBMModel <|-- ExplainableBoostingClassifier
    EBMModel <|-- ExplainableBoostingRegressor
    ClassifierMixin <|-- ExplainableBoostingClassifier
    RegressorMixin <|-- ExplainableBoostingRegressor
    ExplainableBoostingClassifier <|-- DPExplainableBoostingClassifier
    ExplainableBoostingRegressor <|-- DPExplainableBoostingRegressor
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-437]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:225-241]()
- [README.md:107-116]()

### Native C++ Interface

The Python implementation interfaces with the C++ core through a native interface defined in `_native.py`. This interface exposes functionalities like:

1. **Booster**: Handles the gradient boosting process
2. **InteractionDetector**: Detects and ranks feature interactions
3. **Feature Binning**: Converts continuous features into discrete bins
4. **SIMD Optimization**: Leverages CPU vector instructions for performance

The native interface handles memory management, threading, and optimization configurations.

Sources:
- [python/interpret-core/interpret/utils/_native.py:20-670]()
- [shared/libebm/inc/libebm.h:130-151]()

## Training Process

The EBM training process consists of the following key steps:

1. **Data Preprocessing and Binning**:
   - Continuous features are discretized into bins
   - Categorical features are encoded
   - Missing values are handled

2. **Boosting**:
   - Initial model is created with just an intercept
   - For each feature, a shallow tree is learned to predict residuals
   - Models are updated in both a cyclic and greedy fashion
   - Bagging is used to improve stability
   - Early stopping prevents overfitting

3. **Interaction Detection**:
   - Feature interactions are scored using the FAST algorithm
   - Top interactions are added to the model
   - Interaction terms are boosted similarly to main effects

4. **Post-processing**:
   - Feature functions may be smoothed for better generalization
   - Feature functions can be monotonized if needed

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:15-314]()
- [python/interpret-core/interpret/utils/_measure_interactions.py:33-291]()
- [docs/interpret/hyperparameters.md:1-107]()

## Hyperparameters

EBM has several important hyperparameters that can be tuned:

| Parameter | Description | Default (Classification/Regression) |
|-----------|-------------|-------------------------------------|
| `max_leaves` | Maximum number of leaves in feature trees | 3/2 |
| `learning_rate` | Step size for boosting updates | 0.015/0.04 |
| `interactions` | Number of interaction terms to detect | 0.9 (90% of features) |
| `max_bins` | Maximum number of bins for features | 1024 |
| `smoothing_rounds` | Number of rounds for smoothing | 75/500 |
| `validation_size` | Fraction of data used for validation | 0.15 |
| `early_stopping_rounds` | Stop if no improvement after N rounds | 100 |
| `inner_bags` | Number of inner bagging rounds | 0 |

Sources:
- [docs/interpret/hyperparameters.md:8-107]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:333-435]()

## Model Interpretability

One of the key strengths of EBM is its interpretability. The model provides two main types of explanations:

### Global Explanations

Global explanations show how each feature affects predictions across the entire dataset:

1. **Feature Importance**: Shows the overall impact of each feature on the model's predictions
2. **Feature Function Plots**: Visualizes how each feature contributes to predictions across its range of values
3. **Interaction Plots**: Shows how pairs of features interact to affect predictions

```python
# Example from code
ebm_global = ebm.explain_global()
show(ebm_global)  # Displays feature importance and feature functions
```

### Local Explanations

Local explanations show how features contribute to individual predictions:

1. **Feature Contribution Chart**: Shows how much each feature contributed to a specific prediction
2. **Base Value**: Shows the model's average prediction (intercept)
3. **Final Prediction**: Shows the prediction after all feature contributions

```python
# Example from code
ebm_local = ebm.explain_local(X_test, y_test)
show(ebm_local)  # Displays feature contributions for individual predictions
```

Sources:
- [README.md:79-96]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222]()

## Differential Privacy

EBM supports differential privacy through the `DPExplainableBoostingClassifier` and `DPExplainableBoostingRegressor` classes. These classes add noise during the training process to provide privacy guarantees while maintaining interpretability.

Key privacy parameters:
- `epsilon`: Privacy budget (lower values provide stronger privacy)
- `delta`: Privacy failure probability
- `composition`: Privacy accounting method ("gdp" or "classic")

The implementation adds calibrated noise to both the binning process and the gradient boosting updates, ensuring that the entire training process is privacy-preserving.

Sources:
- [README.md:107-116]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:868-932]()

## Performance Optimizations

EBM includes several performance optimizations:

1. **SIMD Acceleration**: Uses CPU vector instructions (AVX2, AVX512F) for faster computation
2. **Parallel Processing**: Utilizes multiple cores for training
3. **Efficient Binning**: Optimizes feature discretization
4. **Bagging**: Improves model stability and allows parallel training
5. **Early Stopping**: Prevents unnecessary boosting rounds

These optimizations allow EBM to scale to large datasets while maintaining reasonable training times.

Sources:
- [python/interpret-core/interpret/develop.py:12-30]()
- [python/interpret-core/interpret/utils/_native.py:58-66]()
- [README.md:129]()

## Integration with InterpretML

EBM is designed to work seamlessly with the broader InterpretML ecosystem:

1. **Visualization System**: EBM explanations can be displayed using the InterpretML visualization system
2. **Dashboard**: EBM can be compared with other models in the dashboard
3. **scikit-learn Compatibility**: EBM follows scikit-learn's API conventions

```mermaid
flowchart TD
    subgraph "InterpretML Usage Flow"
        createModel["Create EBM Model\n(ExplainableBoostingClassifier/Regressor)"]
        fitModel["Fit Model to Data\n(model.fit(X, y))"]
        evaluate["Evaluate Model\n(model.predict/score)"]
        explainGlobal["Generate Global Explanation\n(model.explain_global())"]
        explainLocal["Generate Local Explanation\n(model.explain_local())"]
        visualize["Visualize Explanations\n(show())"]
    end
    
    createModel --> fitModel
    fitModel --> evaluate
    fitModel --> explainGlobal
    fitModel --> explainLocal
    explainGlobal --> visualize
    explainLocal --> visualize
```

Sources:
- [README.md:66-103]()

## Practical Considerations

When working with EBMs, consider the following practical tips:

1. **Feature Types**: Specify feature types when possible for better handling
2. **Interaction Limits**: Limit the number of interactions for better interpretability
3. **Monotonicity**: Use monotonicity constraints when domain knowledge suggests monotonic relationships
4. **Memory Usage**: Large datasets with many bins can use significant memory
5. **Categorical Features**: EBM handles categorical features natively, no need for one-hot encoding

Sources:
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py:400-411]()
- [docs/interpret/hyperparameters.md:29-36]()

---

