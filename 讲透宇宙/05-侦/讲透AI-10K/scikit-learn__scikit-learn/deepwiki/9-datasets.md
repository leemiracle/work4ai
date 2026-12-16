<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 9 Datasets · fetched 2026-11-19 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_glmnet.py](benchmarks/bench_glmnet.py)
- [benchmarks/bench_plot_omp_lars.py](benchmarks/bench_plot_omp_lars.py)
- [benchmarks/bench_sgd_regression.py](benchmarks/bench_sgd_regression.py)
- [examples/linear_model/plot_omp.py](examples/linear_model/plot_omp.py)
- [sklearn/datasets/_base.py](sklearn/datasets/_base.py)
- [sklearn/datasets/_california_housing.py](sklearn/datasets/_california_housing.py)
- [sklearn/datasets/_covtype.py](sklearn/datasets/_covtype.py)
- [sklearn/datasets/_kddcup99.py](sklearn/datasets/_kddcup99.py)
- [sklearn/datasets/_lfw.py](sklearn/datasets/_lfw.py)
- [sklearn/datasets/_olivetti_faces.py](sklearn/datasets/_olivetti_faces.py)
- [sklearn/datasets/_rcv1.py](sklearn/datasets/_rcv1.py)
- [sklearn/datasets/_samples_generator.py](sklearn/datasets/_samples_generator.py)
- [sklearn/datasets/_species_distributions.py](sklearn/datasets/_species_distributions.py)
- [sklearn/datasets/_svmlight_format_fast.pyx](sklearn/datasets/_svmlight_format_fast.pyx)
- [sklearn/datasets/_svmlight_format_io.py](sklearn/datasets/_svmlight_format_io.py)
- [sklearn/datasets/_twenty_newsgroups.py](sklearn/datasets/_twenty_newsgroups.py)
- [sklearn/datasets/descr/california_housing.rst](sklearn/datasets/descr/california_housing.rst)
- [sklearn/datasets/tests/test_base.py](sklearn/datasets/tests/test_base.py)
- [sklearn/datasets/tests/test_common.py](sklearn/datasets/tests/test_common.py)
- [sklearn/datasets/tests/test_lfw.py](sklearn/datasets/tests/test_lfw.py)
- [sklearn/datasets/tests/test_samples_generator.py](sklearn/datasets/tests/test_samples_generator.py)
- [sklearn/datasets/tests/test_svmlight_format.py](sklearn/datasets/tests/test_svmlight_format.py)
- [sklearn/tests/test_public_functions.py](sklearn/tests/test_public_functions.py)

</details>



The `sklearn.datasets` package provides utilities to load, fetch, and generate datasets for machine learning tasks. It serves as a unified interface for accessing common "toy" datasets, downloading large-scale real-world datasets, and creating synthetic data for algorithm benchmarking.

### Core Data Structure: The Bunch Object
Most dataset loaders in scikit-learn return a `Bunch` object, which is a dictionary-like container that exposes its keys as attributes [sklearn/utils/_bunch.py:1-20](). Common attributes include:
*   `data`: The feature matrix (typically a 2D NumPy array or SciPy sparse matrix).
*   `target`: The regression or classification target.
*   `feature_names`: The names of the input features.
*   `target_names`: The names of target classes (for classification).
*   `DESCR`: A full description of the dataset in RST format.
*   `frame`: A pandas DataFrame containing both data and target (present if `as_frame=True` is passed to the loader) [sklearn/datasets/_base.py:113-128]().

### Data Management Infrastructure
Scikit-learn manages downloaded datasets through a local caching system. By default, data is stored in `~/scikit_learn_data`, but this can be overridden via the `SCIKIT_LEARN_DATA` environment variable or the `data_home` parameter [sklearn/datasets/_base.py:48-86]().

| Function | Purpose |
| :--- | :--- |
| `get_data_home()` | Returns the path to the scikit-learn data directory [sklearn/datasets/_base.py:48](). |
| `clear_data_home()` | Deletes the content of the data home cache [sklearn/datasets/_base.py:95](). |
| `_fetch_remote()` | Internal utility to download files with checksum validation [sklearn/datasets/_base.py:36](). |

---

### Dataset Categories

#### 1. Built-in and Real-world Datasets
These include small "toy" datasets distributed with the library (e.g., Iris, Digits) and loaders for larger datasets that are downloaded on demand (e.g., California Housing, 20 Newsgroups, LFW).

**Key Entities:**
*   **Toy Loaders**: `load_iris`, `load_digits`, `load_wine`, `load_breast_cancer` [sklearn/datasets/_base.py:483, 580, 715, 804]().
*   **Real-world Fetchers**: `fetch_20newsgroups` [sklearn/datasets/_twenty_newsgroups.py:177](), `fetch_california_housing` [sklearn/datasets/_california_housing.py:67](), `fetch_lfw_people` [sklearn/datasets/_lfw.py:208]().

For details, see [Built-in and Real-world Datasets](#9.1).

#### 2. Synthetic Data Generation
Scikit-learn provides generators to create controlled synthetic datasets with specific statistical properties, such as linear separability, clusters, or sparse signals.

**Key Entities:**
*   **Classification**: `make_classification` [sklearn/datasets/_samples_generator.py:67](), `make_blobs` [sklearn/datasets/_samples_generator.py:875]().
*   **Regression**: `make_regression` [sklearn/datasets/_samples_generator.py:569]().
*   **Manifold/Structured**: `make_moons` [sklearn/datasets/_samples_generator.py:795](), `make_s_curve` [sklearn/datasets/_samples_generator.py:1162]().

For details, see [Synthetic Data Generation and I/O](#9.2).

#### 3. File I/O and External Formats
Utilities for loading data from specific formats like `svmlight` / `libsvm` or raw text files organized by directory.

**Key Entities:**
*   `load_svmlight_file`: Loads sparse data in the svmlight format [sklearn/datasets/_svmlight_format_io.py:56]().
*   `load_files`: Loads text files where subfolder names serve as category labels [sklearn/datasets/_base.py:145]().
*   `fetch_openml`: Fetches datasets from the OpenML repository.

For details, see [Synthetic Data Generation and I/O](#9.2).

---

### Dataset Architecture Overview

The following diagram illustrates the relationship between the high-level API and the underlying file management and generation logic.

**Dataset Subsystem Architecture**
```mermaid
graph TD
    subgraph "Public API (sklearn.datasets)"
        "load_*"["load_toy_datasets"]
        "fetch_*"["fetch_real_world_datasets"]
        "make_*"["make_synthetic_samples"]
    end

    subgraph "Internal Infrastructure"
        "Bunch"["Bunch Object (sklearn.utils.Bunch)"]
        "BaseIO"["Base IO (sklearn.datasets._base)"]
        "Remote"["Remote Metadata (RemoteFileMetadata)"]
        "SampleGen"["Sample Generator (sklearn.datasets._samples_generator)"]
    end

    "load_*" --> "BaseIO"
    "fetch_*" --> "Remote"
    "Remote" --> "BaseIO"
    "make_*" --> "SampleGen"
    "BaseIO" --> "Bunch"
    "SampleGen" --> "Bunch"

    subgraph "Storage"
        "DataHome"["get_data_home() / ~/scikit_learn_data"]
    end

    "BaseIO" <--> "DataHome"
```
**Sources:** [sklearn/datasets/_base.py:35-42](), [sklearn/utils/_bunch.py:1-20](), [sklearn/datasets/_samples_generator.py:1-30]()

### Parameter Validation for Datasets
Dataset functions utilize scikit-learn's internal `validate_params` decorator to ensure input integrity, such as checking `n_samples` intervals or `subset` string options.

**Validation Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Constraints"
        "C1"["n_samples must be >= 1"]
        "C2"["subset must be 'train', 'test', or 'all'"]
    end

    subgraph "Code Entity Space"
        "VF"["@validate_params (sklearn.utils._param_validation)"]
        "I1"["Interval(Integral, 1, None)"]
        "S1"["StrOptions({'train', 'test', 'all'})"]
    end

    "C1" -.-> "I1"
    "C2" -.-> "S1"
    "I1" --> "VF"
    "S1" --> "VF"
    "VF" -- "Decorates" --> "fetch_20newsgroups"
    "VF" -- "Decorates" --> "make_classification"
```
**Sources:** [sklearn/datasets/_twenty_newsgroups.py:162-176](), [sklearn/datasets/_samples_generator.py:46-66](), [sklearn/tests/test_public_functions.py:144-182]()

---
**Sources:**
- [sklearn/datasets/_base.py:1-200]()
- [sklearn/datasets/_samples_generator.py:1-100]()
- [sklearn/datasets/_twenty_newsgroups.py:1-100]()
- [sklearn/datasets/_california_housing.py:1-100]()
- [sklearn/datasets/_svmlight_format_io.py:1-100]()

---

