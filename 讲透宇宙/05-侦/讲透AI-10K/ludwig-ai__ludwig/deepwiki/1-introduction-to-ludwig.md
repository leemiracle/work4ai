<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 1 Introduction to Ludwig · fetched 2026-11-19 -->

# Introduction to Ludwig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_KR.md](README_KR.md)
- [ludwig/api.py](ludwig/api.py)
- [ludwig/collect.py](ludwig/collect.py)
- [ludwig/evaluate.py](ludwig/evaluate.py)
- [ludwig/experiment.py](ludwig/experiment.py)
- [ludwig/globals.py](ludwig/globals.py)
- [ludwig/hyperopt_cli.py](ludwig/hyperopt_cli.py)
- [ludwig/predict.py](ludwig/predict.py)
- [ludwig/preprocess.py](ludwig/preprocess.py)
- [ludwig/train.py](ludwig/train.py)
- [ludwig/utils/misc_utils.py](ludwig/utils/misc_utils.py)
- [setup.py](setup.py)
- [tests/integration_tests/test_model_training_options.py](tests/integration_tests/test_model_training_options.py)

</details>



Ludwig is a declarative deep learning framework built for scale and efficiency. It enables users to create, train, and deploy custom AI models including Large Language Models (LLMs) and other deep neural networks with minimal code. This page provides a technical overview of Ludwig's architecture, components, and workflow.

For installation instructions, see [Installation and Dependencies](#1.1). For a hands-on introduction, see [Quick Start Guide](#1.2).

## System Architecture

Ludwig follows a declarative approach to machine learning. Instead of writing code to define models, users provide a configuration (typically in YAML format) that specifies inputs, outputs, and model architecture. Ludwig handles the rest - from data preprocessing to model training and evaluation.

```mermaid
graph TD
    User(("User")) -->|"Configuration YAML"| API["LudwigModel API"]
    User -->|"Dataset"| API
    
    subgraph "Core Components"
        API --> Preprocessing["Data Preprocessing"]
        Preprocessing --> Features["Feature Processing"]
        Features --> Models["Models"]
        Models --> Training["Training"]
        Training --> Evaluation["Evaluation"]
        Evaluation --> Prediction["Prediction"]
        Prediction --> Visualization["Visualization"]
        Models -.-> Hyperopt["Hyperparameter Optimization"]
    end
    
    subgraph "Deployment"
        API --> Serving["Model Serving"]
        API --> Export["Model Export"]
    end
    
    subgraph "Distribution"
        Training --> Ray["Ray Backend"]
        Training --> Dask["Dask Backend"]
        Training --> Local["Local Backend"]
    end
```

Sources: [ludwig/api.py](ludwig/api.py), [ludwig/experiment.py](ludwig/experiment.py), [ludwig/train.py](ludwig/train.py)

## Key Components

### LudwigModel API

The `LudwigModel` class in [ludwig/api.py](ludwig/api.py) is the main entry point for programmatic interaction with Ludwig. It provides methods for training, prediction, evaluation, and hyperparameter optimization.

```mermaid
classDiagram
    class LudwigModel {
        +__init__(config, logging_level, backend, gpus)
        +train(dataset, training_set, validation_set, test_set)
        +predict(dataset, data_format, split, batch_size)
        +evaluate(dataset, data_format, split, batch_size)
        +preprocess(dataset, training_set, validation_set, test_set)
        +hyperopt(dataset, training_set, validation_set, test_set)
        +save(save_path)
        +load(model_path)
    }
```

Sources: [ludwig/api.py:207-208](ludwig/api.py:207-208), [ludwig/api.py:276-786](ludwig/api.py:276-786)

### Configuration System

Ludwig uses a hierarchical configuration system that defines:
- Input features (name, type, preprocessing, encoder)
- Output features (name, type, preprocessing, decoder)
- Model architecture (combiner, encoders, decoders)
- Training parameters (epochs, batch size, optimizer, etc.)

Example configuration:

```yaml
input_features:
  - name: text
    type: text
    preprocessing:
      lowercase: true
    encoder:
      type: bert
      
output_features:
  - name: class
    type: category

training:
  epochs: 10
  batch_size: 128
  optimizer:
    type: adam
    learning_rate: 0.001
```

The configuration is validated and processed by the `ModelConfig` class before model construction.

Sources: [ludwig/api.py:316-335](ludwig/api.py:316-335), [ludwig/schema/model_config.py](ludwig/schema/model_config.py)

### Data Processing Pipeline

Ludwig's data processing pipeline handles loading, preprocessing, and feature extraction for various data types:

```mermaid
graph TD
    RawData["Raw Data"] --> A["Data Format Detection"]
    A --> B{"Format Type"}
    
    B -->|"CSV"| CSV["CSVPreprocessor"]
    B -->|"JSON"| JSON["JSONPreprocessor"]
    B -->|"Parquet"| PARQ["ParquetPreprocessor"]
    B -->|"DataFrame"| DF["DataFramePreprocessor"]
    B -->|"Other Formats"| Other["Other Preprocessors"]
    
    CSV --> DatasetBuild["build_dataset"]
    JSON --> DatasetBuild
    PARQ --> DatasetBuild
    DF --> DatasetBuild
    Other --> DatasetBuild
    
    DatasetBuild --> FeatExtract["Feature Extraction"]
    
    FeatExtract --> |"Text"| TextFeat["Text Features"]
    FeatExtract --> |"Image"| ImgFeat["Image Features"]
    FeatExtract --> |"Sequence"| SeqFeat["Sequence Features"]
    FeatExtract --> |"Category"| CatFeat["Category Features"]
    FeatExtract --> |"Number"| NumFeat["Number Features"]
    FeatExtract --> |"Binary"| BinFeat["Binary Features"]
    FeatExtract --> |"Audio"| AudioFeat["Audio Features"]
    
    TextFeat --> InputFeats["Input Features"]
    ImgFeat --> InputFeats
    SeqFeat --> InputFeats
    CatFeat --> InputFeats
    NumFeat --> InputFeats
    BinFeat --> InputFeats
    AudioFeat --> InputFeats
    
    InputFeats --> Encoders["Encoders"]
```

The pipeline includes:
1. Data format detection and loading
2. Format-specific preprocessing
3. Feature-type-specific extraction
4. Feature encoding for model input

Sources: [ludwig/api.py:582-602](ludwig/api.py:582-602), [ludwig/data/preprocessing.py](ludwig/data/preprocessing.py)

### Model Architectures

Ludwig supports multiple model architectures:

```mermaid
graph LR
    subgraph "Model Architectures"
        ECD["Encoder-Combiner-Decoder"]
        LLM["Large Language Models"]
        GBM["Gradient Boosted Machines"]
    end
    
    subgraph "Training System"
        Trainer["Base Trainer"]
        ECDTrainer["ECD Trainer"]
        LLMTrainer["LLM Trainer"]
        GBMTrainer["LightGBM Trainer"]
        
        Trainer --> ECDTrainer
        Trainer --> LLMTrainer
        Trainer --> GBMTrainer
    end
    
    ECD --> ECDTrainer
    LLM --> LLMTrainer
    GBM --> GBMTrainer
    
    ECDTrainer --> TrainLoop["Training Loop"]
    LLMTrainer --> TrainLoop
    GBMTrainer --> TrainLoop
    
    TrainLoop --> Callbacks["Callbacks"]
    TrainLoop --> Metrics["Metrics Tracking"]
    TrainLoop --> Checkpoints["Checkpoint Management"]
```

1. **ECD (Encoder-Combiner-Decoder)**:
   - Each input feature is processed by an encoder
   - Encoded representations are combined by a combiner
   - Output features are generated by decoders

2. **LLM (Large Language Models)**:
   - Fine-tuning pre-trained language models
   - Supports parameter-efficient fine-tuning (PEFT)
   - Handles text generation, classification, etc.

3. **GBM (Gradient Boosted Machines)**:
   - Tree-based models for tabular data
   - Implemented using LightGBM

Sources: [ludwig/api.py:631-641](ludwig/api.py:631-641), [ludwig/models/](ludwig/models/)

## Training and Prediction

### Training Workflow

To train a model:

```python
from ludwig.api import LudwigModel

model = LudwigModel(config)
results = model.train(dataset="data.csv")
```

Or using CLI:

```bash
ludwig train --dataset data.csv --config config.yaml
```

The training process includes:
1. Data preprocessing
2. Model building
3. Optimization loop
4. Evaluation
5. Checkpointing

```mermaid
graph TD
    Config["Configuration"] --> Model["Model Creation"]
    Model --> Trainer["Trainer"]
    
    Trainer --> TrainLoop["Training Loop"]
    
    TrainLoop --> |"Each Epoch"| Epoch["Epoch Processing"]
    Epoch --> |"Each Batch"| Batch["Batch Processing"]
    
    Batch --> Forward["Forward Pass"]
    Forward --> Loss["Loss Calculation"]
    Loss --> Backward["Backward Pass"]
    Backward --> Optimize["Optimizer Step"]
    
    Epoch --> Evaluate["Evaluation"]
    Evaluate --> Checkpoint["Checkpointing"]
```

Sources: [ludwig/api.py:363-786](ludwig/api.py:363-786), [ludwig/train.py:36-203](ludwig/train.py:36-203)

### Prediction and Evaluation

To make predictions:

```python
predictions = model.predict(dataset="test_data.csv")
```

Or using CLI:

```bash
ludwig predict --dataset test_data.csv --model_path /path/to/model
```

To evaluate model performance:

```python
eval_stats = model.evaluate(dataset="test_data.csv")
```

Or using CLI:

```bash
ludwig evaluate --dataset test_data.csv --model_path /path/to/model
```

Sources: [ludwig/api.py:787-844](ludwig/api.py:787-844), [ludwig/predict.py:35-125](ludwig/predict.py:35-125), [ludwig/evaluate.py:34-127](ludwig/evaluate.py:34-127)

## Distributed Training

Ludwig supports distributed training through multiple backends:

```mermaid
graph TD
    LudwigModel["LudwigModel"] --> Backend["Backend Selection"]
    
    Backend --> LocalBackend["Local Backend"]
    Backend --> RayBackend["Ray Backend"]
    Backend --> DaskBackend["Dask Backend"]
    
    RayBackend --> RayTrainer["Ray Trainer"]
    RayBackend --> RayPredictor["Ray Predictor"]
    
    RayTrainer --> RayDataset["Ray Dataset"]
    RayPredictor --> RayDataset
    
    RayTrainer --> TrainFn["train_fn"]
    RayPredictor --> PredictFn["predict_fn"]
    
    TrainFn --> Workers["Ray Workers"]
    PredictFn --> Workers
```

The distributed system includes:
- Backend selection (Local, Ray, Dask)
- Distributed data processing
- Parallel training and prediction
- Worker coordination

Sources: [ludwig/api.py:332-334](ludwig/api.py:332-334), [ludwig/api.py:646-686](ludwig/api.py:646-686), [ludwig/backend/](ludwig/backend/)

## Feature System

Ludwig's feature system is the foundation of its flexibility, supporting multiple data types:

| Feature Type | Description | Input/Output Support |
|--------------|-------------|---------------------|
| text | Text data | Input & Output |
| category | Categorical data | Input & Output |
| number | Numerical data | Input & Output |
| binary | Binary values | Input & Output |
| sequence | Sequential data | Input & Output |
| image | Image data | Input & Output |
| audio | Audio data | Input & Output |
| set | Set data | Input & Output |
| bag | Bag-of-words data | Input & Output |
| timeseries | Time series data | Input & Output |
| vector | Vector data | Input & Output |
| h3 | H3 geospatial data | Input & Output |
| date | Date/time data | Input & Output |

Each feature type implements specific preprocessing, encoding/decoding, and metric calculations.

Sources: [README.md:89-107](README.md:89-107), [ludwig/features/](ludwig/features/)

## Hyperparameter Optimization

Ludwig supports hyperparameter optimization:

```python
hyperopt_results = model.hyperopt(dataset="data.csv")
```

Or using CLI:

```bash
ludwig hyperopt --dataset data.csv --config config.yaml
```

Hyperopt functionality includes:
- Search space definition
- Trial execution
- Results analysis
- Model selection

Sources: [ludwig/hyperopt_cli.py:33-192](ludwig/hyperopt_cli.py:33-192)

## Advanced Features

### Model Serving

Ludwig provides capabilities for serving trained models:
- REST API for predictions
- Torchscript export for production deployment
- Hugging Face Hub integration

Sources: [README.md:270-284](README.md:270-284)

### Visualization

Visualization tools for analyzing model performance:
- Learning curves
- Confusion matrices
- ROC curves
- Feature importance
- Model comparison

Sources: [README.md:168-176](README.md:168-176)

## Extensibility

Ludwig is designed to be extensible through:
- Custom feature types
- Custom model architectures
- Custom encoders and decoders
- Custom optimization methods

Sources: [CONTRIBUTING.md](CONTRIBUTING.md), [README.md:227-232](README.md:227-232)

## Version and Dependencies

Ludwig requires Python 3.8+ and has multiple optional dependency sets for different functionality:
- `ludwig[text]` for text processing
- `ludwig[audio]` for audio processing
- `ludwig[image]` for image processing
- `ludwig[hyperopt]` for hyperparameter optimization
- `ludwig[serve]` for model serving
- `ludwig[full]` for all features

Current version: [LUDWIG_VERSION in globals.py:17](ludwig/globals.py:17)

Sources: [setup.py:42-48](setup.py:42-48), [README.md:40-54](README.md:40-54)

## Summary

Ludwig provides a flexible, declarative framework for building deep learning models without writing code. Its modular architecture supports various data types, model architectures, and distributed training while remaining accessible to users with different levels of ML expertise.

The following sections will explore installation, configuration, and specific use cases in more detail.

---

