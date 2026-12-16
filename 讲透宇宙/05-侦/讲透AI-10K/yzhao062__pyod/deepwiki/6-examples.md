<!-- source: DeepWiki mcp.deepwiki.com · repo yzhao062/pyod · page 6 Examples · fetched 2026-11-19 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/figs/ALL.png](docs/figs/ALL.png)
- [examples/ALL.png](examples/ALL.png)
- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/compare_all_models.py](examples/compare_all_models.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [notebooks/Benchmark.ipynb](notebooks/Benchmark.ipynb)
- [notebooks/Compare All Models.ipynb](notebooks/Compare All Models.ipynb)
- [notebooks/Model Combination.ipynb](notebooks/Model Combination.ipynb)
- [notebooks/benchmark.py](notebooks/benchmark.py)
- [pypi_build_commands.txt](pypi_build_commands.txt)

</details>



This page provides comprehensive examples of how to use PyOD for outlier detection tasks. The examples demonstrate common usage patterns, specific model implementations, comparison techniques, and performance benchmarking. PyOD offers a unified API across multiple outlier detection algorithms, making it easy to experiment with and compare different approaches.

For installation instructions, see page [Installation](#1.1).
For theoretical background on outlier detection algorithms, see [Models](#3).

## Basic Usage Pattern

All PyOD detectors follow a consistent, scikit-learn compatible API. The standard workflow follows these steps:

```mermaid
flowchart TD
    A["Import PyOD detector class"] --> B["Prepare data"]
    B --> C["Initialize detector with parameters"]
    C --> D["Fit model with fit(X_train)"]
    D --> E1["Get labels with labels_ or predict(X_test)"]
    D --> E2["Get scores with decision_scores_ or decision_function(X_test)"]
    E1 --> F["Evaluate detector performance"]
    E2 --> F
    F --> G["Visualize results (optional)"]
```

This pattern applies consistently across all PyOD detectors, as shown in the following example using the KNN detector:

```python
# Import and initialize the detector
from pyod.models.knn import KNN
clf = KNN()

# Fit the model 
clf.fit(X_train)

# Get the prediction results
y_train_pred = clf.labels_  # binary labels (0: inliers, 1: outliers)
y_train_scores = clf.decision_scores_  # raw outlier scores

# Predict on new data
y_test_pred = clf.predict(X_test)  # outlier labels (0 or 1)
y_test_scores = clf.decision_function(X_test)  # outlier scores
```

Sources: [examples/knn_example.py:16-47]()

## Model Categories and Examples

PyOD implements multiple categories of outlier detection algorithms:

```mermaid
flowchart TD
    Root["PyOD Models"] --> ProxBased["Proximity-Based Models"]
    Root --> Linear["Linear Models"]
    Root --> Prob["Probabilistic Models"]
    Root --> Ensemble["Ensemble Methods"]
    Root --> DL["Deep Learning Models"]
    
    ProxBased --> KNN["KNN: K Nearest Neighbors"]
    ProxBased --> LOF["LOF: Local Outlier Factor"]
    ProxBased --> CBLOF["CBLOF: Cluster-Based LOF"]
    ProxBased --> HBOS["HBOS: Histogram-Based OS"]
    
    Linear --> PCA["PCA: Principal Component Analysis"]
    Linear --> MCD["MCD: Minimum Covariance Determinant"]
    Linear --> OCSVM["OCSVM: One-Class SVM"]
    
    Prob --> ABOD["ABOD: Angle-Based OD"]
    Prob --> COPOD["COPOD: Copula-Based OD"]
    Prob --> ECOD["ECOD: Empirical Cumulative Distribution"]
    Prob --> SOS["SOS: Stochastic Outlier Selection"]
    
    Ensemble --> IForest["Isolation Forest"]
    Ensemble --> FB["Feature Bagging"]
    Ensemble --> LSCP["LSCP: Locally Selective Combination"]
    Ensemble --> SUOD["SUOD: Scalable Unsupervised OD"]
    
    DL --> AE["AutoEncoder"]
    DL --> VAE["Variational AutoEncoder"]
    DL --> SO_GAAL["SO_GAAL: Single-Objective GAN"]
    DL --> MO_GAAL["MO_GAAL: Multi-Objective GAN"]
```

Let's examine examples from each major category:

### Proximity-Based Models

These models detect outliers based on their distances to neighboring points.

#### K-Nearest Neighbors (KNN)

KNN identifies outliers by measuring the distance to the k-th nearest neighbor:

```python
from pyod.models.knn import KNN
from pyod.utils.data import generate_data
from pyod.utils.data import evaluate_print
from pyod.utils.example import visualize

# Generate sample data
X_train, X_test, y_train, y_test = generate_data(
    n_train=200, n_test=100, n_features=2, 
    contamination=0.1, random_state=42)

# Initialize and fit the KNN detector
clf = KNN()
clf.fit(X_train)

# Get predictions and evaluate
y_test_pred = clf.predict(X_test)
y_test_scores = clf.decision_function(X_test)
evaluate_print('KNN', y_test, y_test_scores)
```

Sources: [examples/knn_example.py:18-54]()

#### Local Outlier Factor (LOF)

LOF compares the local density of a point with the densities of its neighbors:

```python
from pyod.models.lof import LOF
clf = LOF()
# Same pattern as KNN example
```

Sources: [examples/lof_example.py:18-54]()

### Linear Models

Linear models use linear combinations of features for outlier detection.

#### Principal Component Analysis (PCA)

PCA identifies outliers based on the reconstruction error:

```python
from pyod.models.pca import PCA
clf = PCA(n_components=3)  # Using 3 principal components
# Same pattern as KNN example
```

Sources: [examples/pca_example.py:18-52]()

#### One-Class SVM (OCSVM)

OCSVM learns a decision function for outlier detection:

```python
from pyod.models.ocsvm import OCSVM
clf = OCSVM()
# Same pattern as KNN example
```

Sources: [examples/ocsvm_example.py:18-54]()

### Probabilistic Models

Probabilistic models use statistical approaches to identify outliers.

#### Angle-Based Outlier Detection (ABOD)

ABOD considers the variance of angles between pairs of data points:

```python
from pyod.models.abod import ABOD
clf = ABOD()
# Same pattern as KNN example
```

Sources: [examples/abod_example.py:18-55]()

#### Histogram-Based Outlier Score (HBOS)

HBOS assumes feature independence and calculates scores based on feature histograms:

```python
from pyod.models.hbos import HBOS
clf = HBOS()
# Same pattern as KNN example
```

Sources: [examples/hbos_example.py:19-56]()

### Ensemble Methods

Ensemble methods combine multiple base models to improve detection performance.

#### Isolation Forest

Isolation Forest isolates observations by randomly selecting features and split values:

```python
from pyod.models.iforest import IForest
clf = IForest()
# Same pattern as KNN example

# Isolation Forest also provides feature importance
feature_importance = clf.feature_importances_
```

Sources: [examples/iforest_example.py:18-58]()

#### Feature Bagging

Feature Bagging builds multiple detectors on random feature subsets:

```python
from pyod.models.feature_bagging import FeatureBagging
clf = FeatureBagging(check_estimator=False)
# Same pattern as KNN example
```

Sources: [examples/feature_bagging_example.py:18-54]()

## Comparing Multiple Models

PyOD facilitates comparing different outlier detection algorithms. The `compare_all_models.py` example demonstrates visual model comparison:

```mermaid
flowchart TD
    A["Define detector dictionary"] --> B["Generate synthetic data"]
    B --> C["Loop through detectors"]
    C --> D["Fit detector"]
    D --> E["Get decision scores"]
    E --> F["Calculate threshold"]
    F --> G["Plot decision boundaries"]
    G --> H["Compare visual results"]
```

Here's a simplified version of the comparison process:

```python
classifiers = {
    'Angle-based Outlier Detector (ABOD)': ABOD(contamination=outliers_fraction),
    'K Nearest Neighbors (KNN)': KNN(contamination=outliers_fraction),
    'Isolation Forest': IForest(contamination=outliers_fraction),
    'Local Outlier Factor (LOF)': LOF(contamination=outliers_fraction),
    # More detectors...
}

# Loop through detectors
for clf_name, clf in classifiers.items():
    # Fit the model
    clf.fit(X)
    
    # Get scores and plot decision boundaries
    scores_pred = clf.decision_function(X) * -1
    threshold = percentile(scores_pred, 100 * outliers_fraction)
    
    # Plot results for visual comparison
    Z = clf.decision_function(np.c_[xx.ravel(), yy.ravel()]) * -1
    Z = Z.reshape(xx.shape)
    # Plotting code...
```

Sources: [examples/compare_all_models.py:84-208](), [notebooks/Compare All Models.ipynb:167-201]()

## Benchmarking Models

Benchmarking helps compare detector performance across multiple datasets using standardized metrics. PyOD provides tools for this in `benchmark.py`:

```mermaid
flowchart TD
    A["Load multiple datasets"] --> B["Define detectors to benchmark"]
    B --> C["Set up result tables"]
    C --> D["For each dataset"]
    D --> E["Split train/test data"]
    E --> F["For each detector"]
    F --> G["Fit detector & get predictions"]
    G --> H["Calculate ROC-AUC & Precision@n"]
    H --> I["Record execution time"]
    I --> F
    F --> J["Aggregate results in tables"]
```

The benchmark code follows this pattern:

```python
# Define datasets and detectors
mat_file_list = ['arrhythmia.mat', 'cardio.mat', 'lympho.mat', 'mnist.mat', ...]

classifiers = {
    'ABOD': ABOD(contamination=outliers_fraction),
    'CBLOF': CBLOF(contamination=outliers_fraction),
    # More detectors...
}

# Initialize result tables
roc_df = pd.DataFrame(columns=df_columns)
prn_df = pd.DataFrame(columns=df_columns)
time_df = pd.DataFrame(columns=df_columns)

# Loop through datasets
for mat_file in mat_file_list:
    # Process dataset
    # Split train/test
    # For each detector, fit and evaluate
    for clf_name, clf in classifiers.items():
        t0 = time()
        clf.fit(X_train_norm)
        test_scores = clf.decision_function(X_test_norm)
        t1 = time()
        
        # Record metrics
        roc = roc_auc_score(y_test, test_scores)
        prn = precision_n_scores(y_test, test_scores)
        duration = t1 - t0
```

Sources: [notebooks/benchmark.py:96-287](), [notebooks/Benchmark.ipynb:309-405]()

## Score Combination Methods

PyOD offers methods to combine scores from multiple detectors to improve performance. The `comb_example.py` demonstrates four combination frameworks:

```mermaid
flowchart TD
    A["Generate detector scores"] --> B["Normalize scores"]
    B --> C["Apply combination methods"]
    C --> D1["average()"]
    C --> D2["maximization()"]
    C --> D3["aom() - Average of Maximum"]
    C --> D4["moa() - Maximum of Average"]
    C --> D5["median()"]
    D1 --> E["Evaluate combined performance"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
```

The code pattern for combination methods:

```python
# Initialize base detectors
k_list = [10, 20, 30, 40, 50, ...]
train_scores = np.zeros([X_train.shape[0], n_clf])
test_scores = np.zeros([X_test.shape[0], n_clf])

# Get scores from multiple detectors
for i in range(n_clf):
    k = k_list[i]
    clf = KNN(n_neighbors=k, method='largest')
    clf.fit(X_train_norm)
    train_scores[:, i] = clf.decision_scores_
    test_scores[:, i] = clf.decision_function(X_test_norm)

# Normalize scores
train_scores_norm, test_scores_norm = standardizer(train_scores, test_scores)

# Apply combination methods
y_by_average = average(test_scores_norm)
y_by_maximization = maximization(test_scores_norm)
y_by_median = median(test_scores_norm)
y_by_aom = aom(test_scores_norm, n_buckets=5)
y_by_moa = moa(test_scores_norm, n_buckets=5)

# Evaluate each combination method
evaluate_print('Combination by Average', y_test, y_by_average)
```

Sources: [examples/comb_example.py:59-100]()

## PyOD's Core API Components and Data Flow

This diagram shows how PyOD's core components interact when using a detector:

```mermaid
flowchart LR
    subgraph "Data Flow"
        X_train["X_train (features)"] --> fit_method["fit()"]
        X_test["X_test (new data)"] --> predict_method["predict()"]
        X_test --> decision_function_method["decision_function()"]
    end

    subgraph "BaseDetector API"
        fit_method --> decision_scores["decision_scores_"]
        fit_method --> labels["labels_"]
        predict_method --> pred_labels["Predicted Labels (0/1)"]
        decision_function_method --> pred_scores["Outlier Scores"]
    end

    subgraph "Utility Functions"
        decision_scores --> evaluate_print["evaluate_print()"]
        pred_scores --> evaluate_print
        labels --> visualize["visualize()"]
        pred_labels --> visualize
    end
```

Sources: [examples/knn_example.py:36-57](), [examples/lof_example.py:36-57]()

## Visual Model Comparison Example

PyOD includes functionality to visually compare multiple models on the same dataset. The following image shows decision boundaries of 25 different outlier detection algorithms:

![Decision Boundaries of 25 Outlier Detection Algorithms](examples/ALL.png)

Blue regions represent areas classified as inliers, while orange regions are classified as outliers. White points are true inliers, and black points are true outliers. This visualization clearly shows how different algorithms create different decision boundaries when applied to the same data.

Sources: [examples/ALL.png](), [examples/compare_all_models.py:180-210]()

## Model Parameters and Consistency

All PyOD models accept a `contamination` parameter to specify the expected proportion of outliers in the data:

```python
# Default contamination is 0.1 (10% outliers)
contamination = 0.1  
clf = KNN(contamination=contamination)
```

For all examples, useful utility functions include:

1. `generate_data()`: Generates synthetic data with controlled contamination
2. `evaluate_print()`: Evaluates and prints detector performance metrics 
3. `visualize()`: Creates visualizations of detection results

Sources: [examples/knn_example.py:24-35](), [examples/abod_example.py:24-35]()

## Benchmark Datasets

When benchmarking models, PyOD uses several standard datasets:

| Dataset | Samples | Dimensions | Outlier % |
|---------|---------|------------|-----------|
| arrhythmia | 452 | 274 | 14.6% |
| cardio | 1831 | 21 | 9.6% |
| mnist | 7603 | 100 | 9.2% |
| musk | 3062 | 166 | 3.2% |
| optdigits | 5216 | 64 | 2.9% |
| satellite | 6435 | 36 | 31.6% |

Sources: [notebooks/benchmark.py:77-94](), [notebooks/Benchmark.ipynb:309-325]()

---

