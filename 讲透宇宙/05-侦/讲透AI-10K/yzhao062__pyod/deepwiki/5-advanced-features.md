<!-- source: DeepWiki mcp.deepwiki.com · repo yzhao062/pyod · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [pyod/version.py](pyod/version.py)

</details>



This page documents the advanced capabilities of PyOD that help users address specific challenges when working with outlier detection at scale, managing trained models, leveraging GPU acceleration, and handling uncertainty in prediction processes. This includes features beyond the basic model training and prediction covered in the API Reference [API Reference](#2.2).

## SUOD for Acceleration

SUOD is a specialized acceleration framework implemented in PyOD for efficient large-scale unsupervised outlier detection. It enables both fast training and prediction when dealing with multiple detection algorithms simultaneously.

### How SUOD Works

SUOD accelerates outlier detection through three key mechanisms:

1. **Parallel processing**: Distributes training and prediction tasks across multiple cores
2. **Balanced scheduling**: Optimizes workload distribution through cost-driven task scheduling
3. **Approximate nearest neighbor**: Uses random projection for dimensionality reduction

```mermaid
graph TD
    subgraph "SUOD Framework"
        SUOD["SUOD Class"] --> BEL["base_estimators_"]
        SUOD --> N_JOBS["n_jobs Parameter"]
        SUOD --> COMBINATION["combination Method"]
        SUOD --> FIT["fit(X)"]
        SUOD --> PREDICT["predict(X)"]

        FIT --> PARALLEL_TRAINING["Parallel Training"]
        PREDICT --> PARALLEL_PREDICT["Parallel Prediction"]
        
        PARALLEL_TRAINING --> COST_PREDICTOR["Cost Predictor"]
        PARALLEL_TRAINING --> TASK_SCHEDULER["Task Scheduler"]
        
        COST_PREDICTOR --> JOBLIBPAR["joblib.Parallel"]
        TASK_SCHEDULER --> JOBLIBPAR
        JOBLIBPAR --> DET1["Detector 1"]
        JOBLIBPAR --> DET2["Detector 2"]
        JOBLIBPAR --> DETN["Detector N"]
    end
```

Sources: [README.rst:297-319]()

### Example Usage

The following demonstrates how to use SUOD to train multiple outlier detection models in parallel:

```python
from pyod.models.suod import SUOD
from pyod.models.lof import LOF
from pyod.models.copod import COPOD
from pyod.models.iforest import IForest

# Initialize a group of outlier detectors for acceleration
detector_list = [LOF(n_neighbors=15), LOF(n_neighbors=20),
                 LOF(n_neighbors=25), LOF(n_neighbors=35),
                 COPOD(), IForest(n_estimators=100),
                 IForest(n_estimators=200)]

# Configure SUOD with parallel processing and score combination method
clf = SUOD(base_estimators=detector_list, n_jobs=2, combination='average',
           verbose=False)

# Use SUOD as you would any outlier detector
clf.fit(X_train)
y_test_pred = clf.predict(X_test)
```

Sources: [README.rst:306-319]()

## Model Persistence

PyOD supports model persistence to save and load trained models for later use, which is crucial for production environments.

### Model Persistence Workflow

```mermaid
flowchart TD
    subgraph "Model Persistence"
        A["Training Phase"] --> B["Trained Model"]
        B --> C["Save Model with joblib.dump()"]
        C --> D["Model File on Disk (.joblib)"]
        D --> E["Load Model with joblib.load()"]
        E --> F["Loaded Model"]
        F --> G["Prediction Phase"]
    end

    subgraph "Key Functions"
        DUMP["joblib.dump(clf, filename)"]
        LOAD["joblib.load(filename)"]
    end

    C --- DUMP
    E --- LOAD
```

Sources: [README.rst:269-291]()

### Basic Save and Load

To save and load models in PyOD, the recommended approach is to use `joblib`:

```python
from joblib import dump, load

# After training a model
# Save the trained model to disk
dump(clf, 'clf.joblib')

# Later, load the model
clf = load('clf.joblib')

# Use the loaded model for prediction
y_test_scores = clf.decision_function(X_test)
```

### Neural Network Considerations

Deep learning models require special attention when saving and loading due to their architecture. As noted in the documentation, there are specific considerations for neural network models in PyOD. These are discussed in GitHub issues [#328](https://github.com/yzhao062/pyod/issues/328#issuecomment-917192704) and [#88](https://github.com/yzhao062/pyod/issues/88#issuecomment-615343139).

Sources: [README.rst:269-291]()

## GPU Acceleration

PyOD Version 2 has significantly expanded its deep learning support by integrating 12 neural models into a PyTorch-based framework. This enables GPU acceleration for these models when PyTorch is configured to use GPU.

### PyOD's Deep Learning Architecture

```mermaid
graph TD
    subgraph "PyOD Deep Learning Architecture"
        BDLE["BaseDetector"] --> BDLDET["BaseDeepLearningDetector"]
        BDLDET --> AE["AutoEncoder"]
        BDLDET --> VAE["Variational AutoEncoder"]
        BDLDET --> DSVDD["DeepSVDD"]
        
        BDLE --> GAN["GAN-based Models"]
        GAN --> ANOGAN["AnoGAN"]
        GAN --> SOGAAL["SO_GAAL"]
        GAN --> MOGAAL["MO_GAAL"]
        GAN --> ALAD["ALAD"]
        
        TDS["TorchDataset"] --- BDLDET
        OPTI["PyTorch Optimizers"] --- BDLDET
        LOSSES["PyTorch Loss Functions"] --- BDLDET
    end
```

Sources: [README.rst:62-66](), [CHANGES.txt:189-199]()

### Enabling GPU Acceleration

When using PyOD's deep learning models, GPU acceleration is automatically available when PyTorch is properly configured with CUDA. Deep learning models in PyOD such as AutoEncoder, VAE, DeepSVDD, and GAN-based models will utilize the GPU if available.

The key classes supporting GPU acceleration include:

- `pyod.models.auto_encoder.AutoEncoder`
- `pyod.models.vae.VAE`
- `pyod.models.deep_svdd.DeepSVDD`
- `pyod.models.so_gaal.SO_GAAL`
- `pyod.models.mo_gaal.MO_GAAL`
- `pyod.models.anogan.AnoGAN`
- `pyod.models.alad.ALAD`
- `pyod.models.ae1svm.AE1SVM`
- `pyod.models.devnet.DevNet`

Sources: [README.rst:62-66](), [CHANGES.txt:189-199](), [docs/pyod.models.rst:38-137]()

## Thresholding Outlier Scores

PyOD provides advanced thresholding methods through integration with PyThresh, which allows for data-driven approaches to set the contamination level rather than using arbitrary values.

### Thresholding Workflow

```mermaid
flowchart TD
    subgraph "Outlier Score Thresholding Process"
        A["Raw Outlier Scores"] --> B["Thresholding Method"]
        B --> C["Binary Labels (0/1)"]
        
        subgraph "Available Thresholding Methods"
            FILTER["FILTER"]
            MAD["MAD"]
            KDE["KDE"]
            MED["MEDIAN"]
            AUTO["AUTO"]
        end
        
        B --- FILTER
        B --- MAD
        B --- KDE
        B --- MED
        B --- AUTO
    end
```

Sources: [README.rst:323-337]()

### Using Thresholding Methods

To use a thresholding method for automatically determining the contamination level:

```python
from pyod.models.knn import KNN
from pyod.models.thresholds import FILTER

# Set the outlier detection method with automatic thresholding
clf = KNN(contamination=FILTER())
clf.fit(X_train)

# Labels are determined using the FILTER thresholding method
```

Various thresholding methods are available through the `pyod.models.thresholds` module, and additional details can be found in the [thresholding documentation](https://github.com/yzhao062/pyod/blob/master/docs/thresholding.rst).

Sources: [README.rst:323-337](), [CHANGES.txt:175]()

## Advanced Prediction Capabilities

PyOD offers advanced prediction capabilities for assessing confidence in predictions and handling uncertain cases.

### Prediction Confidence and Rejection

```mermaid
graph TD
    subgraph "Advanced Prediction Workflow"
        SCORES["decision_scores_"] --> CONF["predict_confidence()"]
        SCORES --> PROBA["predict_proba()"]
        SCORES --> REJ["predict_with_rejection()"]
        
        CONF --> HC["High Confidence Predictions"]
        REJ --> ACCEPT["Accepted Predictions (0/1)"]
        REJ --> REJECT["Rejected Predictions (-2)"]
    end
```

Sources: [README.rst:233-234](), [CHANGES.txt:145,200]()

### Confidence Assessment

PyOD allows assessing the model's confidence in its predictions on a per-sample basis:

```python
# Get both predictions and their confidence scores
y_pred, confidence = clf.predict(X_test, return_confidence=True)

# Higher confidence values (closer to 1) indicate more reliable predictions
# Lower confidence values (closer to 0) indicate less reliable predictions
```

### Rejection Option

The rejection option allows models to abstain from making predictions when they are highly uncertain:

```python
# Get predictions with rejection option
y_pred_with_rejection = clf.predict_with_rejection(X_test)

# In the output:
# 0 = inlier
# 1 = outlier
# -2 = rejected (model abstained from making a prediction)
```

This feature was introduced in PyOD 2.0.3 and is particularly useful in high-stakes applications where making a wrong prediction could be costly.

Sources: [README.rst:233-234](), [CHANGES.txt:200]()

## LLM-powered Model Selection

PyOD 2 introduces an innovative LLM-powered model selection capability that assists users in choosing appropriate outlier detection algorithms for their specific datasets.

```mermaid
flowchart TD
    subgraph "LLM-based Model Selection"
        USER["User Dataset"] --> DATA_CHAR["Dataset Characteristics"]
        DATA_CHAR --> LLM["LLM Reasoning"]
        LLM --> ALG_REC["Algorithm Recommendations"]
        ALG_REC --> MODEL_SEL["Model Selection"]
        MODEL_SEL --> TRAINING["Model Training"]
    end
```

This feature reduces the need for manual tuning and is especially helpful for users with limited experience in outlier detection. The LLM analyzes the dataset characteristics and recommends appropriate detection algorithms based on the data properties.

Sources: [README.rst:62-66](), [docs/index.rst:72-76]()

## Summary of Advanced Features

| Feature | Description | Key Components | When to Use |
|---------|-------------|----------------|------------|
| SUOD Framework | Accelerates training and prediction of multiple detectors | `pyod.models.suod.SUOD` | When using multiple detectors on large datasets |
| Model Persistence | Save and load trained models | `joblib.dump`, `joblib.load` | For production deployment or reusing trained models |
| GPU Acceleration | Leverages GPU for neural-based models | PyTorch-based implementations | When using deep learning models and GPUs are available |
| Thresholding | Data-driven contamination level setting | `pyod.models.thresholds` | When the exact contamination rate is unknown |
| Prediction Confidence | Assesses reliability of predictions | `predict_confidence()` | To evaluate prediction trustworthiness |
| Rejection Option | Abstains from uncertain predictions | `predict_with_rejection()` | In high-stakes applications |
| LLM-powered Selection | AI-guided model selection | PyOD 2 feature | When unsure which algorithm to use |

Sources: [README.rst:62-66,233-234,269-291,297-319,323-337](), [CHANGES.txt:145,175,200]()

---

