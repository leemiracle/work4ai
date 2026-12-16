<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 8 Datasets and Examples · fetched 2026-11-19 -->

# Datasets and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/NHANESI_X.csv](data/NHANESI_X.csv)
- [data/NHANESI_y.csv](data/NHANESI_y.csv)
- [docs/benchmarks.rst](docs/benchmarks.rst)
- [docs/image_examples.rst](docs/image_examples.rst)
- [docs/tabular_examples.rst](docs/tabular_examples.rst)
- [docs/text_examples.rst](docs/text_examples.rst)
- [docs/user_studies/sickness_scores/Approve Hits.ipynb](docs/user_studies/sickness_scores/Approve Hits.ipynb)
- [notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb)
- [notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb](notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb)
- [notebooks/tabular_examples/tree_based_models/Basic SHAP Interaction Value Example in XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Basic SHAP Interaction Value Example in XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Census income classification with LightGBM.ipynb](notebooks/tabular_examples/tree_based_models/Census income classification with LightGBM.ipynb)
- [notebooks/tabular_examples/tree_based_models/Census income classification with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Census income classification with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Explaining a simple OR function.ipynb](notebooks/tabular_examples/tree_based_models/Explaining a simple OR function.ipynb)
- [notebooks/tabular_examples/tree_based_models/Fitting a Linear Simulation with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Fitting a Linear Simulation with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Force Plot Colors.ipynb](notebooks/tabular_examples/tree_based_models/Force Plot Colors.ipynb)
- [notebooks/tabular_examples/tree_based_models/Front page example (XGBoost).ipynb](notebooks/tabular_examples/tree_based_models/Front page example (XGBoost).ipynb)
- [notebooks/tabular_examples/tree_based_models/League of Legends Win Prediction with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/League of Legends Win Prediction with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb](notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb)
- [notebooks/tabular_examples/tree_based_models/tree_shap_paper/Figure 7 - Airline Tweet Sentiment Analysis.ipynb](notebooks/tabular_examples/tree_based_models/tree_shap_paper/Figure 7 - Airline Tweet Sentiment Analysis.ipynb)
- [notebooks/tabular_examples/tree_based_models/tree_shap_paper/Performance comparison copy.ipynb](notebooks/tabular_examples/tree_based_models/tree_shap_paper/Performance comparison copy.ipynb)
- [notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb](notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb)
- [notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb](notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb)
- [notebooks/text_examples/sentiment_analysis/Emotion classification multiclass example.ipynb](notebooks/text_examples/sentiment_analysis/Emotion classification multiclass example.ipynb)
- [notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb](notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb)
- [notebooks/text_examples/sentiment_analysis/Using custom functions and tokenizers.ipynb](notebooks/text_examples/sentiment_analysis/Using custom functions and tokenizers.ipynb)
- [notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb](notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb)
- [notebooks/text_examples/text_generation/Open Ended GPT2 Text Generation Explanations.ipynb](notebooks/text_examples/text_generation/Open Ended GPT2 Text Generation Explanations.ipynb)
- [notebooks/text_examples/translation/Machine Translation Explanations.ipynb](notebooks/text_examples/translation/Machine Translation Explanations.ipynb)
- [shap/__init__.py](shap/__init__.py)
- [shap/datasets.py](shap/datasets.py)

</details>



## Purpose and Scope

This document provides a technical overview of the dataset utilities and example patterns within the SHAP library. It details the `shap.datasets` module, the caching mechanism, and common usage patterns across tabular, text, and image domains. These utilities facilitate the reproduction of examples and the benchmarking of explanation methods. For information about the core explanation algorithms, see [Core Components](#2).

## Dataset Module Overview

The `shap.datasets` module provides standardized access to a variety of datasets used for demonstrating model explanations. It includes functions to fetch data from scikit-learn, the UCI repository, and SHAP's own data repository on GitHub.

```mermaid
graph TD
    subgraph "shap.datasets Module"
        datasetsModule["shap.datasets"]
        
        tabular["Tabular Data Functions"]
        image["Image Data Functions"]
        text["Text Data Functions"]
        synthetic["Synthetic Data Functions"]
        
        datasetsModule --> tabular
        datasetsModule --> image
        datasetsModule --> text
        datasetsModule --> synthetic
        
        tabular --> california["california()"]
        tabular --> iris["iris()"]
        tabular --> adult["adult()"]
        tabular --> diabetes["diabetes()"]
        tabular --> linnerud["linnerud()"]
        tabular --> communities["communitiesandcrime()"]
        tabular --> nhanesi["nhanesi()"]
        
        image --> imagenet["imagenet50()"]
        
        text --> imdb["imdb()"]
        
        synthetic --> corrgroups["corrgroups60()"]
        synthetic --> indlinear["independentlinear60()"]
        
        cache["cache()"] --- datasetsModule
    end
```

Sources: [shap/datasets.py:1-15](), [shap/datasets.py:701-714]()

## Available Datasets

### Tabular Datasets
Tabular datasets are returned as `pandas.DataFrame` for features and `numpy.ndarray` for targets, unless otherwise specified.

| Function | Description | Source/Task |
|----------|-------------|-------------|
| `california()` | California housing data | `sklearn.datasets.fetch_california_housing` (Regression) |
| `iris()` | Classic iris flower dataset | `sklearn.datasets.load_iris` (Classification) |
| `adult()` | 1994 Census income data | UCI Repository (Binary Classification) |
| `diabetes()` | Diabetes progression | `sklearn.datasets.load_diabetes` (Regression) |
| `linnerud()` | Exercise/Physiological data | `sklearn.datasets.load_linnerud` (Multi-target Regression) |
| `communitiesandcrime()` | Violent crime prediction | UCI Repository (Regression) |
| `nhanesi()` | NHANES I survival data | NHANES (Survival Analysis) |

Sources: [shap/datasets.py:64-115](), [shap/datasets.py:118-161](), [shap/datasets.py:207-257](), [shap/datasets.py:353-388](), [shap/datasets.py:465-494]()

### Image and Text Datasets

| Function | Description | Return Types |
|----------|-------------|--------------|
| `imagenet50()` | 50 representative ImageNet images | `(np.ndarray, np.ndarray)` |
| `imdb()` | Classic movie reviews | `(list[str], np.ndarray)` |

Sources: [shap/datasets.py:19-61](), [shap/datasets.py:164-204]()

## Data Flow and Caching

The library utilizes a centralized caching system to manage external data downloads. The `github_data_url` points to the master branch of the SHAP repository.

### Natural Language Space to Code Entity Space: Caching

```mermaid
graph TD
    subgraph "Data Acquisition System"
        CallSite["User calls shap.datasets.imagenet50()"]
        CacheFn["shap.datasets.cache()"]
        URL["github_data_url"]
        LocalDisk["~/.cache/shap/"]
        URLRetrieve["urllib.request.urlretrieve"]

        CallSite -->|"requests URL"| CacheFn
        URL -->|"base URL"| CacheFn
        CacheFn -->|"checks existence"| LocalDisk
        CacheFn -->|"if missing"| URLRetrieve
        URLRetrieve -->|"downloads to"| LocalDisk
    end
```

Sources: [shap/datasets.py:16-17](), [shap/datasets.py:701-714]()

### Implementation Pattern
Most dataset functions follow a pattern of fetching raw data, converting to DataFrames, and optionally sampling via `shap.utils.sample`.

```python
def california(n_points: int | None = None) -> tuple[pd.DataFrame, np.ndarray]:
    d = sklearn.datasets.fetch_california_housing()
    df = pd.DataFrame(data=d.data, columns=d.feature_names)
    target: np.ndarray = d.target
    if n_points is not None:
        df = shap.utils.sample(df, n_points, random_state=0)
        target = shap.utils.sample(target, n_points, random_state=0)
    return df, target
```

Sources: [shap/datasets.py:64-115]()

## Domain Examples

### Tabular: Tree-based Models
Examples often demonstrate `TreeExplainer` on datasets like `diabetes` or `adult`. For instance, explaining an XGBoost model on the diabetes dataset typically involves extracting SHAP values and generating a `summary_plot` (beeswarm) or `violin_plot`.

Sources: [notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb:23-27]()

### Text: NLP Explanations
Text examples utilize the `PartitionExplainer` or `Explainer` interface with HuggingFace `transformers`.

```mermaid
graph TD
    subgraph "Text Explanation Entity Map"
        Model["transformers.pipeline"]
        Wrapper["shap.models.TopKLM"]
        Masker["shap.maskers.Text"]
        Explainer["shap.Explainer"]
        Viz["shap.plots.text"]

        Model --> Wrapper
        Wrapper --> Explainer
        Masker --> Explainer
        Explainer -->|"generates"| SHAPValues["shap.Explanation"]
        SHAPValues --> Viz
    end
```

Sources: [notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb:58-98](), [notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb:113-114]()

### Image: Computer Vision
Image examples demonstrate `DeepExplainer` (for Keras/TensorFlow) or `PartitionExplainer` (for PyTorch) using `imagenet50`.

*   **DeepExplainer (MNIST):** Explains a CNN by passing a background dataset to `shap.DeepExplainer`. [notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb:1-9]()
*   **PartitionExplainer (MobileNetV2):** Uses a blur masker (`shap.maskers.Image`) to hierarchically explain image features. [notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb:215-228]()

## Example Usage Patterns

### Question Answering
Explaining a Question Answering model requires wrapping the model to handle start and end logits. The `output_names` property is often dynamically attached to the model function to map SHAP values back to tokens.

Sources: [notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb:31-69]()

### Summarization
Abstractive summarization explanations use `shap.Explainer(model, tokenizer)` which defaults to a `PartitionExplainer` to handle the text-to-text generation mapping.

Sources: [notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb:98-145]()

### Summary of Dataset Functions

| Category | Functions |
|----------|-----------|
| **Standard Tabular** | `california`, `diabetes`, `iris`, `adult`, `linnerud` |
| **Specialized Tabular** | `communitiesandcrime`, `nhanesi` |
| **Text** | `imdb` |
| **Image** | `imagenet50` |
| **Synthetic** | `corrgroups60`, `independentlinear60` |

Sources: [shap/datasets.py:19-695]()

---

