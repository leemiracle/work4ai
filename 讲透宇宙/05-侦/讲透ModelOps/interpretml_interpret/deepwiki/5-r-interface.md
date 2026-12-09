<!-- source: DeepWiki mcp.deepwiki.com · repo interpretml/interpret · page 5 R Interface · fetched 2026-11-28 -->

# R Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [R/DESCRIPTION](R/DESCRIPTION)
- [R/R/binning.R](R/R/binning.R)
- [R/R/booster.R](R/R/booster.R)
- [R/R/ebm.R](R/R/ebm.R)
- [R/R/random_numbers.R](R/R/random_numbers.R)
- [R/R/sampling.R](R/R/sampling.R)
- [R/src/interpret_R.cpp](R/src/interpret_R.cpp)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [scripts/release_process.txt](scripts/release_process.txt)

</details>



This page documents the R interface for InterpretML, which allows R users to train Explainable Boosting Machine (EBM) models, make predictions, and visualize results. This interface wraps the high-performance C++ implementation of the EBM algorithm and provides an R-native experience. For information about the Python counterpart, see [Python Interface](#4).

## Architecture Overview

The R interface consists of several R scripts that provide a user-friendly API for interacting with the underlying C++ implementation. The interface is bridged by C++ code that provides the bindings between R and the native EBM algorithm.

```mermaid
flowchart TB
    subgraph "R_Interface"
        RAPI["R API"]
        ebmR["ebm.R"]
        boosterR["booster.R"]
        binningR["binning.R"]
        randomR["random_numbers.R"]
        samplingR["sampling.R"]
    end
    
    subgraph "Native_Implementation"
        interpretRcpp["interpret_R.cpp"]
        libebm["libebm C++ Core"]
    end
    
    RAPI --> ebmR
    RAPI --> boosterR
    ebmR --> interpretRcpp
    boosterR --> interpretRcpp
    binningR --> interpretRcpp
    randomR --> interpretRcpp
    samplingR --> interpretRcpp
    interpretRcpp --> libebm
```

Sources: [R/R/ebm.R:1-197](), [R/R/booster.R:1-241](), [R/R/binning.R:1-38](), [R/R/random_numbers.R:1-42](), [R/R/sampling.R:1-18](), [R/src/interpret_R.cpp:1-843]()

The R interface comprises several key components:

1. **ebm.R**: Contains the main user-facing functions for training EBM models, making predictions, and visualization
2. **booster.R**: Implements the booster functionality, the core of the EBM algorithm
3. **binning.R**: Handles the discretization of continuous features, a critical preprocessing step
4. **random_numbers.R**: Provides utilities for random number generation
5. **sampling.R**: Implements functionality for splitting data into training and validation sets

## Data Flow

The following diagram illustrates how data flows through the R interface:

```mermaid
flowchart LR
    RData["R Data Matrix/Dataframe"]
    RModel["R EBM Model"]
    CDataset["C++ Dataset"]
    CBooster["C++ Booster"]
    CModel["C++ Model"]
    Predictions["Probability Predictions"]
    
    RData -->|"make_dataset()"| CDataset
    CDataset -->|"booster()"| CBooster
    CBooster -->|"generate_term_update()"| CModel
    CModel -->|"get_best_model()"| RModel
    RModel -->|"ebm_predict_proba()"| Predictions
```

Sources: [R/R/ebm.R:42-165](), [R/R/booster.R:135-241]()

1. R data is converted to a C++ dataset via internal functions
2. A booster is created to handle the gradient boosting process
3. The booster iteratively generates updates for the model
4. The best model version is retrieved and converted back to an R model
5. Predictions are made using the R model with `ebm_predict_proba()`

## R to C++ Function Mapping

The following diagram shows how R functions map to their C++ implementations:

```mermaid
flowchart TB
    subgraph "R_Functions"
        ebm_classify["ebm_classify()"]
        ebm_predict_proba["ebm_predict_proba()"]
        ebm_show["ebm_show()"]
        cut_quantile["cut_quantile()"]
        discretize["discretize()"]
        create_rng["create_rng()"]
        sample_without_replacement["sample_without_replacement()"]
    end
    
    subgraph "C++_Functions"
        CreateBooster_R["CreateBooster_R()"]
        GenerateTermUpdate_R["GenerateTermUpdate_R()"]
        ApplyTermUpdate_R["ApplyTermUpdate_R()"]
        GetBestTermScores_R["GetBestTermScores_R()"]
        CutQuantile_R["CutQuantile_R()"]
        Discretize_R["Discretize_R()"]
        CreateRNG_R["CreateRNG_R()"]
        SampleWithoutReplacement_R["SampleWithoutReplacement_R()"]
    end
    
    ebm_classify --> CreateBooster_R
    ebm_classify --> GenerateTermUpdate_R
    ebm_classify --> ApplyTermUpdate_R
    ebm_classify --> GetBestTermScores_R
    ebm_predict_proba --> Discretize_R
    cut_quantile --> CutQuantile_R
    discretize --> Discretize_R
    create_rng --> CreateRNG_R
    sample_without_replacement --> SampleWithoutReplacement_R
```

Sources: [R/R/ebm.R:42-134](), [R/R/ebm.R:141-165](), [R/R/ebm.R:167-197](), [R/R/binning.R:5-24](), [R/R/binning.R:26-38](), [R/R/random_numbers.R:32-42](), [R/R/sampling.R:5-18](), [R/src/interpret_R.cpp:249-265](), [R/src/interpret_R.cpp:648-773](), [R/src/interpret_R.cpp:777-846](), [R/src/interpret_R.cpp:103-117](), [R/src/interpret_R.cpp:267-317](), [R/src/interpret_R.cpp:319-362](), [R/src/interpret_R.cpp:591-646]()

## Data Structures

The R interface uses several key data structures that map to C++ counterparts:

```mermaid
flowchart TB
    subgraph "R_Data_Structures"
        ebm_term["ebm_term - Feature grouping"]
        ebm_model["ebm_model - Trained model"]
        booster["booster - Training engine"]
    end
    
    subgraph "C++_Data_Structures"
        BoosterHandle["BoosterHandle"]
        DataSetHandle["DataSetHandle"]
        RngHandle["RngHandle"]
    end
    
    ebm_term --> BoosterHandle
    ebm_model --> BoosterHandle
    booster --> BoosterHandle
    booster --> DataSetHandle
    booster --> RngHandle
```

Sources: [R/R/ebm.R:25-29](), [R/R/ebm.R:131-133](), [R/R/booster.R:157-164](), [R/src/interpret_R.cpp:227-247](), [R/src/interpret_R.cpp:216-225](), [R/src/interpret_R.cpp:205-214]()

## Key Components

### EBM Classification

The main function for training an EBM classification model is `ebm_classify()`:

```R
ebm_classify(
   X, 
   y, 
   max_bins = 255, 
   outer_bags = 16, 
   inner_bags = 0, 
   learning_rate = 0.01, 
   validation_size = 0.15, 
   early_stopping_rounds = 50, 
   early_stopping_tolerance = 1e-4, 
   max_rounds = 5000, 
   min_hessian = 1e-3, 
   max_leaves = 3, 
   random_state = 42
)
```

Sources: [R/R/ebm.R:42-134]()

This function takes a feature matrix `X`, a target vector `y`, and hyperparameters to train an EBM model. Key hyperparameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| max_bins | Maximum number of bins for discretizing features | 255 |
| outer_bags | Number of ensemble models to train | 16 |
| inner_bags | Number of data samples per outer bag | 0 |
| learning_rate | Learning rate for gradient boosting | 0.01 |
| validation_size | Proportion of data for validation | 0.15 |
| early_stopping_rounds | Rounds without improvement before stopping | 50 |
| max_leaves | Maximum leaves in the tree per feature | 3 |

### Boosting

The boosting process is managed by several functions in `booster.R`:

- `booster()`: Creates a booster object
- `cyclic_gradient_boost()`: Performs gradient boosting
- `generate_term_update()`: Generates updates for a term
- `apply_term_update()`: Applies updates to the model

Sources: [R/R/booster.R:135-241](), [R/R/booster.R:67-92](), [R/R/booster.R:94-101]()

### Feature Binning

The binning process is handled by functions in `binning.R`:

- `cut_quantile()`: Discretizes continuous features into bins
- `discretize()`: Maps values to bin indexes

Sources: [R/R/binning.R:5-24](), [R/R/binning.R:26-38]()

### Prediction and Visualization

Predictions are made using `ebm_predict_proba()`, which takes an EBM model and a feature matrix to produce probability predictions:

```R
ebm_predict_proba(model, X)
```

Sources: [R/R/ebm.R:141-165]()

Feature contribution visualization is handled by `ebm_show()`:

```R
ebm_show(model, feature_name)
```

Sources: [R/R/ebm.R:167-197]()

## Native Implementation

The R interface is bridged to the C++ implementation through `interpret_R.cpp`, which provides the following functionality:

1. Data type conversion between R and C++ (e.g., `ConvertDouble()`, `ConvertIndex()`)
2. Dataset creation and management (e.g., `CreateDataSet_R()`, `FillDataSetHeader_R()`)
3. Model training (e.g., `CreateBooster_R()`, `GenerateTermUpdate_R()`)
4. Prediction (e.g., `GetBestTermScores_R()`)

Memory management for C++ objects is handled through R's external pointer mechanism with appropriate finalizers to prevent memory leaks.

Sources: [R/src/interpret_R.cpp:45-77](), [R/src/interpret_R.cpp:450-508](), [R/src/interpret_R.cpp:648-840](), [R/src/interpret_R.cpp:103-117](), [R/src/interpret_R.cpp:205-247]()

## Building and Deployment

The R package is built and tested using standard R package infrastructure and continuous integration tools:

1. The C++ code is compiled into a shared library
2. The R package is built with appropriate dependencies
3. Tests are run to ensure correctness

The continuous integration process is defined in `.github/workflows/ci.yml` and includes building and testing the R package on various platforms.

Sources: [.github/workflows/ci.yml:154-175](), [scripts/release_process.txt:79-108]()

## Current Limitations

The R interface currently has some limitations compared to the Python interface:

1. It currently supports only binary classification (not regression or multiclass)
2. Interaction detection and fitting is not yet implemented
3. Differential privacy EBMs are not available in the R interface

These features may be added in future releases of the package.

Sources: [R/R/ebm.R:41-42](), [R/R/ebm.R:60](), [R/DESCRIPTION:1-19]()

## References

- [Python Interface](#4): Comprehensive Python API for InterpretML
- [Explainable Boosting Machine (EBM)](#3): Details on the core EBM algorithm
- [Package Structure](#2.3): Information about InterpretML package organization
- [Hyperparameters](docs/interpret/hyperparameters.md): Guidance on tuning EBM parameters

---

