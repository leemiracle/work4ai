# Page: Introduction to Ludwig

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [docker/README.md](docker/README.md)
- [docker/ludwig-gpu/Dockerfile](docker/ludwig-gpu/Dockerfile)
- [docker/ludwig-ray-gpu/Dockerfile](docker/ludwig-ray-gpu/Dockerfile)
- [docker/ludwig-ray/Dockerfile](docker/ludwig-ray/Dockerfile)
- [docker/ludwig/Dockerfile](docker/ludwig/Dockerfile)
- [requirements.txt](requirements.txt)
- [requirements_distributed.txt](requirements_distributed.txt)
- [requirements_hyperopt.txt](requirements_hyperopt.txt)

</details>



This page provides comprehensive instructions for installing Ludwig and understanding its dependencies. For information about getting started with Ludwig after installation, see [Quick Start Guide](#1.2).

## Overview

Ludwig is a declarative deep learning framework that supports various features including text, image, and audio processing. The installation process varies depending on your requirements and environment. This guide covers installation options, dependency management, and configuration for different use cases.

## System Requirements

Before installing Ludwig, ensure your system meets these requirements:

- Python 3.8 or newer
- Sufficient disk space (at least 2GB for base installation)
- For GPU acceleration: CUDA-compatible GPU with proper drivers

Sources: [requirements.txt]()

## Installation Methods

Ludwig can be installed using several methods depending on your needs:

```mermaid
flowchart TD
    User(["User"]) --> Decision{"Choose Installation Method"}
    
    Decision --> Pip["Pip Installation"]
    Decision --> Docker["Docker Installation"]
    Decision --> Source["From Source"]
    
    Pip --> Basic["Basic: 'pip install ludwig'"]
    Pip --> Full["Full: 'pip install ludwig[full]'"]
    Pip --> Custom["Custom: Feature-specific extras"]
    
    Docker --> CPU["ludwig:master
    (CPU-only)"]
    Docker --> GPU["ludwig-gpu:master
    (GPU-enabled)"]
    Docker --> RayCPU["ludwig-ray:master
    (Distributed CPU)"]
    Docker --> RayGPU["ludwig-ray-gpu:master
    (Distributed GPU)"]
    
    Source --> GitClone["Clone Repository"]
    GitClone --> DevInstall["Development Install
    'pip install -e .'"]
    
    style Decision fill:#f9f9f9
    style User fill:#f9f9f9
```

Sources: [docker/README.md:1-26](), [docker/ludwig/Dockerfile](), [docker/ludwig-gpu/Dockerfile](), [docker/ludwig-ray/Dockerfile](), [docker/ludwig-ray-gpu/Dockerfile]()

### Pip Installation

The simplest way to install Ludwig is via pip:

```bash
pip install ludwig
```

For a complete installation with all dependencies:

```bash
pip install ludwig[full]
```

You can also install specific feature sets:

```bash
pip install ludwig[text]  # Text features only
pip install ludwig[image]  # Image features only
pip install ludwig[audio]  # Audio features only
pip install ludwig[viz]  # Visualization dependencies
pip install ludwig[hyperopt]  # Hyperparameter optimization
pip install ludwig[distributed]  # Distributed training
```

Sources: [requirements.txt](), [requirements_hyperopt.txt](), [requirements_distributed.txt]()

### Docker Installation

Ludwig provides official Docker images with all dependencies pre-installed:

| Image | Description | Use Case |
|-------|-------------|----------|
| `ludwigai/ludwig:master` | Ludwig with PyTorch (CPU) | General use, small datasets |
| `ludwigai/ludwig-gpu:master` | Ludwig with GPU-enabled PyTorch | Deep learning with GPU acceleration |
| `ludwigai/ludwig-ray:master` | Ludwig with Ray (CPU) | Distributed training and hyperopt on CPU |
| `ludwigai/ludwig-ray-gpu:master` | Ludwig with Ray and GPU support | Distributed training with GPU acceleration |

Example of running Ludwig via Docker:

```bash
docker run -v $(pwd)/data:/data -v $(pwd)/src:/src ludwigai/ludwig:master experiment --config /src/config.yaml --dataset /data/train.csv
```

Sources: [docker/README.md:28-113](), [.github/workflows/docker.yml:48-110]()

### Installing from Source

For development or to get the latest features:

```bash
git clone https://github.com/ludwig-ai/ludwig.git
cd ludwig
pip install -e .  # Install in development mode
# Or for full dependencies:
pip install -e '.[full]'
```

Sources: [docker/ludwig/Dockerfile:25-30]()

## Core Dependencies

Ludwig relies on several key libraries:

```mermaid
graph TD
    subgraph "Ludwig Core Dependencies"
        Ludwig["Ludwig Framework"] --> PyTorch["PyTorch (>=2.0.0)"]
        Ludwig --> Pandas["Pandas (>=1.0, <2.2.0)"]
        Ludwig --> NumPy["NumPy (>=1.15)"]
        Ludwig --> Scipy["SciPy (>=0.18)"]
        Ludwig --> PyYAML["PyYAML (>=3.12)"]
        Ludwig --> Transformers["Transformers (>=4.42.3)"]
        Ludwig --> TorchMetrics["TorchMetrics (>=0.11.0)"]
        Ludwig --> Pydantic["Pydantic (<2.0)"]
    end
    
    PyTorch --> TorchVision["torchvision"]
    PyTorch --> TorchAudio["torchaudio"]
    PyTorch --> TorchText["torchtext"]
    
    subgraph "Data Processing"
        Pandas --> Arrow["PyArrow (<15.0.0)"]
        Ludwig --> fsspec["fsspec[http]"]
    end
    
    subgraph "Configuration System"
        PyYAML --> JsonSchema["jsonschema (>=4.5.0)"]
        PyYAML --> Marshmallow["marshmallow-dataclass (8.5.4)"]
    end
```

Sources: [requirements.txt:1-42](), [docker/ludwig/Dockerfile:27-30](), [docker/ludwig-gpu/Dockerfile:36-37]()

### Version Constraints

Some dependencies have specific version constraints:

- PyTorch must be ≥ 2.0.0
- Pandas must be ≥ 1.0 and < 2.2.0 ([issue #3907](https://github.com/ludwig-ai/ludwig/issues/3907))
- Pydantic must be < 2.0 
- PyArrow must be < 15.0.0
- Transformers must be ≥ 4.42.3

Sources: [requirements.txt:4-5](), [requirements.txt:14](), [requirements.txt:15](), [requirements.txt:61]()

## Feature-Specific Dependencies

Ludwig's dependencies can be categorized by feature type:

### Text Processing

- `transformers` (≥ 4.42.3): For transformer-based models
- `tokenizers` (≥ 0.15): Fast tokenizers
- `spacy` (≥ 2.3): For NLP preprocessing
- `nltk`: Required for ROUGE scores
- `sacremoses` and `sentencepiece`: Required for certain tokenizers

### Image Processing

- `torchvision`: PyTorch's computer vision library
- `tifffile`: For TIFF file support
- `imagecodecs`: Image compression/decompression codecs

### Audio Processing

- `torchaudio`: PyTorch's audio processing library
- `libsndfile1`: Audio file formats library (system dependency)
- `ffmpeg`: Audio/video conversion tool (system dependency)
- `sox`: Sound processing library (system dependency)

### Visualization

- `tensorboard`: For training visualization
- `torchinfo`: For model summary visualization
- `matplotlib`: For plotting (implicit dependency)

Sources: [requirements.txt:10-45](), [docker/ludwig/Dockerfile:14-22](), [docker/ludwig-gpu/Dockerfile:24-30]()

## Optional Dependencies

### Distributed Training

Ludwig supports different backends for distributed training:

```mermaid
flowchart LR
    Ludwig["Ludwig Framework"] --> Distributed["Distributed Training"]
    
    Distributed --> Ray["Ray Backend
    (ray[default,data,serve,tune]==2.3.1)"]
    Distributed --> Dask["Dask Backend
    (dask[dataframe]<2023.4.0)"]
    Distributed --> DeepSpeed["DeepSpeed
    (!=0.11.0, <0.13.0)"]
    
    Ray --> RayTune["Ray Tune"]
    Ray --> RayData["Ray Data"]
    Ray --> RayServe["Ray Serve"]
    
    Dask --> DaskDataframe["Dask Dataframes"]
    
    Ray --> Daft["Daft Integration
    (getdaft[ray]==0.1.20)"]
```

Sources: [requirements_distributed.txt](), [docker/ludwig-ray/Dockerfile](), [docker/ludwig-ray-gpu/Dockerfile]()

### Hyperparameter Optimization

For hyperparameter optimization, additional dependencies are required:

- `ray[tune]` (≥ 2.0.0): For distributed hyperparameter tuning
- `hyperopt`: Required for certain search algorithms

Sources: [requirements_hyperopt.txt]()

### Data Format Support

Ludwig supports various data formats through these dependencies:

- Excel: `xlwt`, `xlrd`, `xlsxwriter`, `openpyxl`, `pyxlsb`
- Parquet: `pyarrow`
- HTML: `lxml`, `html5lib`
- Datasets library: `datasets` (for loading Hugging Face datasets)

Sources: [requirements.txt:55-66]()

## System Dependencies

In addition to Python packages, Ludwig requires these system libraries:

- `build-essential` (Linux): For building C extensions
- `libsndfile1`: Sound file library
- `ffmpeg`: Audio/video processing
- `sox` and `libsox-dev`: Sound processing
- CUDA libraries (for GPU support)

Sources: [docker/ludwig/Dockerfile:14-22](), [docker/ludwig-gpu/Dockerfile:24-30](), [docker/ludwig-ray/Dockerfile:22-34](), [docker/ludwig-ray-gpu/Dockerfile:35-48]()

## Verifying Installation

After installation, verify that Ludwig installed correctly:

```bash
ludwig check_install
```

This command checks if all dependencies are properly installed and reports any issues.

Sources: [docker/ludwig-gpu/Dockerfile:37]()

## GPU Support

For GPU acceleration, you need:

1. CUDA-compatible GPU
2. Appropriate CUDA and cuDNN installations
3. GPU-enabled versions of PyTorch and related libraries

When installing via pip with GPU support:

```bash
pip install ludwig[full] --extra-index-url https://download.pytorch.org/whl/cu118
```

The Docker images with `-gpu` suffix already include GPU support.

Sources: [docker/ludwig-gpu/Dockerfile:36](), [docker/ludwig-ray-gpu/Dockerfile:53-56]()

## Docker Deployment Examples

The following examples demonstrate common Docker deployment patterns for Ludwig:

### Running Ludwig CLI

```bash
# Map host directories to container
docker run -v /path/to/data:/data -v /path/to/src:/src ludwigai/ludwig:master experiment --config /src/config.yaml --dataset /data/train.csv --output_directory /src/results
```

### Running Python Program with Ludwig API

```bash
docker run -v /path/to/data:/data -v /path/to/src:/src -w /src --entrypoint python ludwigai/ludwig:master /src/ludwig_api_program.py
```

### Viewing Results with TensorBoard

```bash
docker run -v /path/to/src:/src -p 6006:6006 --entrypoint tensorboard ludwigai/ludwig:master --logdir /src/results/experiment_run/model/logs --bind_all
```

Sources: [docker/README.md:52-114]()

## Troubleshooting

- **Version conflicts**: Use virtual environments to avoid dependency conflicts
- **CUDA errors**: Ensure your CUDA version is compatible with the installed PyTorch version
- **Missing system libraries**: Install required system packages before installing Ludwig
- **Memory issues**: Large models may require significant RAM or GPU memory

---

# Page: Quick Start Guide

# Quick Start Guide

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



This guide provides a fast-track introduction to using Ludwig, a declarative deep learning framework. It covers the essential concepts, installation, basic commands, and common usage patterns to help you start building models quickly. For more detailed API documentation, see [LudwigModel Class](#2.1), and for specific feature implementations, see [Feature System](#4).

## Installation

Ludwig requires Python 3.8+ and can be installed via pip:

```bash
pip install ludwig
```

For all optional dependencies (recommended for full functionality):

```bash
pip install ludwig[full]
```

Sources: [setup.py:41-46](), [README.md:41-53]()

## The Ludwig Approach

Ludwig takes a declarative approach to deep learning - instead of writing code, you declare what inputs and outputs your model should have using a YAML configuration file. Ludwig handles the rest, from data preprocessing to model building, training, and prediction.

**Ludwig Workflow**

```mermaid
graph TD
    User(("User")) -->|"Provides"| Config["Configuration YAML"]
    User -->|"Provides"| Data["Dataset CSV/Parquet/etc."]
    
    Config --> LudwigModel["LudwigModel API"]
    Data --> LudwigModel
    
    LudwigModel --> Preprocess["Data Preprocessing"]
    Preprocess --> Features["Feature Processing"]
    Features --> ModelBuild["Model Building"]
    ModelBuild --> Train["Model Training"]
    Train --> Evaluate["Evaluation"]
    Train --> Predict["Prediction"]
    
    Predict --> Results["Predictions"]
    Evaluate --> Metrics["Performance Metrics"]
```

Sources: [ludwig/api.py:206-230](), [ludwig/api.py:362-396]()

## Command-Line Interface (CLI)

Ludwig provides intuitive command-line commands for common operations:

**Ludwig CLI Diagram**

```mermaid
graph LR
    subgraph "Data & Config"
        Dataset["Dataset File"] 
        Config["Config YAML"]
    end
    
    subgraph "Ludwig Commands"
        Train["ludwig train"]
        Experiment["ludwig experiment"]
        Predict["ludwig predict"]
        Evaluate["ludwig evaluate"]
        Visualize["ludwig visualize"]
    end
    
    subgraph "Outputs"
        Model["Saved Model"]
        TrainStats["Training Statistics"]
        PredResults["Predictions"]
        EvalMetrics["Evaluation Metrics"]
        Visuals["Visualizations"]
    end
    
    Dataset --> Train
    Config --> Train
    Dataset --> Experiment
    Config --> Experiment
    Dataset --> Predict
    Model --> Predict
    Dataset --> Evaluate
    Model --> Evaluate
    TrainStats --> Visualize
    EvalMetrics --> Visualize
    
    Train --> Model
    Train --> TrainStats
    Experiment --> Model
    Experiment --> TrainStats
    Experiment --> EvalMetrics
    Predict --> PredResults
    Evaluate --> EvalMetrics
    Visualize --> Visuals
```

### Basic Commands

1. **Train a model**:
   ```bash
   ludwig train --dataset data.csv --config config.yaml
   ```

2. **Make predictions**:
   ```bash
   ludwig predict --dataset test_data.csv --model_path /path/to/model
   ```

3. **Evaluate performance**:
   ```bash
   ludwig evaluate --dataset test_data.csv --model_path /path/to/model
   ```

4. **Run a complete experiment** (train, evaluate, predict):
   ```bash
   ludwig experiment --dataset data.csv --config config.yaml
   ```

5. **Visualize results**:
   ```bash
   ludwig visualize --visualization learning_curves --training_statistics /path/to/training_statistics.json
   ```

Sources: [ludwig/train.py:36-204](), [ludwig/predict.py:35-128](), [ludwig/evaluate.py:34-127](), [ludwig/experiment.py:37-243]()

## Programmatic API

You can also use Ludwig programmatically in your Python code:

```python
from ludwig.api import LudwigModel

# Train a model
config = {...}  # Configuration dictionary or path to YAML file
model = LudwigModel(config)
train_results = model.train(dataset="data.csv")

# Load a pretrained model
model = LudwigModel.load("model_path")

# Make predictions
predictions = model.predict(dataset="test_data.csv")

# Evaluate performance
evaluation = model.evaluate(dataset="test_data.csv")
```

Sources: [ludwig/api.py:207-230](), [ludwig/api.py:363-786]()

## Configuration

The core of Ludwig is the configuration YAML, which defines your model's inputs, outputs, and training parameters:

**Configuration to Model Mapping**

```mermaid
graph TD
    subgraph "YAML Configuration"
        InputConfig["input_features:
- name: text
  type: text
  encoder: 
    type: bert"]
        OutputConfig["output_features:
- name: class
  type: category"]
        TrainerConfig["trainer:
  batch_size: 128
  epochs: 100
  learning_rate: 0.001"]
    end
    
    subgraph "Ludwig Objects"
        TextFeature["TextFeature"]
        CategoryFeature["CategoryFeature"]
        BertEncoder["BertEncoder"]
        SoftmaxDecoder["SoftmaxDecoder"]
        Trainer["Trainer"]
    end
    
    InputConfig --> TextFeature
    InputConfig --> BertEncoder
    OutputConfig --> CategoryFeature
    OutputConfig --> SoftmaxDecoder
    TrainerConfig --> Trainer
    
    TextFeature --> BertEncoder
    BertEncoder --> Combiner["Combiner"]
    Combiner --> SoftmaxDecoder
    CategoryFeature --> SoftmaxDecoder
```

Basic configuration structure:

```yaml
input_features:  # Data provided to the model
  - name: feature_name  # Column name in dataset
    type: feature_type  # text, number, category, image, etc.
    # feature-specific parameters

output_features:  # What the model should predict
  - name: target_name  # Column name in dataset
    type: feature_type
    # feature-specific parameters

model_type: model_architecture  # Optional: ECD (default), LLM, GBM

trainer:  # Training parameters
  batch_size: 128
  epochs: 100
  learning_rate: 0.001
  # other training parameters
```

Sources: [ludwig/api.py:318-350]()

## Data Formats

Ludwig supports various data formats including:
- CSV
- Parquet
- JSON/JSONL
- Excel
- Feather
- HDF5
- Pickle

The data should contain columns matching the feature names specified in your configuration.

Sources: [ludwig/data/preprocessing.py]()

## Example Tasks

### Text Classification

```yaml
input_features:
  - name: text
    type: text
    encoder:
      type: bert
output_features:
  - name: class
    type: category
```

Command:
```bash
ludwig train --dataset text_data.csv --config config.yaml
```

### Regression

```yaml
input_features:
  - name: feature1
    type: number
  - name: feature2
    type: category
output_features:
  - name: target
    type: number
```

Command:
```bash
ludwig train --dataset regression_data.csv --config config.yaml
```

### LLM Fine-tuning

```yaml
model_type: llm
base_model: meta-llama/Llama-2-7b-hf

quantization:
  bits: 4

adapter:
  type: lora

input_features:
  - name: prompt
    type: text

output_features:
  - name: output
    type: text

trainer:
  type: finetune
  learning_rate: 0.0001
  batch_size: 1
  epochs: 3
```

Command:
```bash
ludwig train --config llm_config.yaml --dataset prompts.csv
```

Sources: [README.md:91-139](), [README.md:170-195]()

## Training Process

**Ludwig Training Pipeline**

```mermaid
graph TD
    Config["Configuration YAML/Dict"] --> |"Parsed by"| ModelConfig["ModelConfig"]
    Dataset["Dataset CSV/Parquet/etc."] --> |"Loaded by"| Preprocessing["preprocess_for_training()"]
    
    ModelConfig --> Preprocessing
    
    Preprocessing --> |"Creates"| ProcessedData["PreprocessedDataset"]
    ModelConfig --> |"Creates"| ModelObj["LudwigModel"]
    
    subgraph "Training Process"
        ProcessedData --> Backend["Backend.create_trainer()"]
        ModelObj --> Backend
        Backend --> Trainer["Trainer.train()"]
        Trainer --> TrainingLoop["Training Loop"]
        TrainingLoop --> Evaluation["Periodic Evaluation"]
        Evaluation --> Checkpoints["Save Checkpoints"]
    end
    
    subgraph "Results"
        TrainingLoop --> TrainStats["Training Statistics"]
        Checkpoints --> SavedModel["Saved Model"]
        Trainer --> OutputDir["Results Directory"]
    end
```

When you train a model, Ludwig:

1. Parses the configuration
2. Preprocesses the data according to feature types
3. Builds a model based on the configuration
4. Trains the model, tracking metrics and saving checkpoints
5. Saves the final model and training statistics

Sources: [ludwig/api.py:363-786]()

## Output Directory Structure

After training, Ludwig creates a results directory containing:

| File/Directory | Description |
|----------------|-------------|
| `model/` | Saved model weights and architecture |
| `model/model_hyperparameters.json` | Model configuration used for training |
| `training_statistics.json` | Metrics tracked during training |
| `description.json` | Information about the training process |
| `model/training_set_metadata.json` | Metadata about preprocessing steps |

Sources: [ludwig/api.py:605-614](), [ludwig/globals.py:17-48]()

## One-line Quick Start

For the quickest start with a simple task, you can use a one-line command:

```bash
ludwig train --dataset your_data.csv --config_str "{input_features: [{name: input_column, type: text}], output_features: [{name: target_column, type: category}]}"
```

This will build a text classifier with default settings.

Sources: [README.md:228-258]()

## Next Steps

After getting started, you might want to:

1. Explore different feature types and encoders
2. Try hyperparameter optimization with `ludwig hyperopt`
3. Use distributed training for larger datasets
4. Deploy your models for inference with `ludwig serve`

For more examples and detailed documentation, visit the Ludwig documentation.

Sources: [README.md:202-311]()

---

# Page: Ludwig API

# Ludwig API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/api.py](ludwig/api.py)
- [ludwig/collect.py](ludwig/collect.py)
- [ludwig/evaluate.py](ludwig/evaluate.py)
- [ludwig/experiment.py](ludwig/experiment.py)
- [ludwig/hyperopt_cli.py](ludwig/hyperopt_cli.py)
- [ludwig/predict.py](ludwig/predict.py)
- [ludwig/preprocess.py](ludwig/preprocess.py)
- [ludwig/train.py](ludwig/train.py)

</details>



This page documents the Ludwig API, which serves as the primary interface for users to interact with the Ludwig framework. The API provides a high-level, programmatic way to define, train, evaluate, and use machine learning models with Ludwig. For information about specific command-line tools, see [Command-line Tools](#10.3), and for model configuration details, see [Configuration System](#9).

## Overview

The Ludwig API centers around the `LudwigModel` class, which provides methods for all major operations including model training, evaluation, and prediction. The API is designed to be simple and intuitive while providing access to Ludwig's powerful capabilities.

```mermaid
graph TD
    subgraph "Ludwig API"
        LM["LudwigModel"] --> Train["train()"]
        LM --> Predict["predict()"]
        LM --> Evaluate["evaluate()"]
        LM --> Experiment["experiment()"]
        LM --> Preprocess["preprocess()"]
        LM --> Save["save()"]
        LM --> Load["load()"]
    end

    subgraph "Data Sources"
        DS1["CSV Files"]
        DS2["DataFrames"]
        DS3["JSON/Parquet/etc."]
    end

    subgraph "Outputs"
        O1["Trained Model"]
        O2["Predictions"]
        O3["Evaluation Metrics"]
        O4["Preprocessed Data"]
    end

    DS1 --> LM
    DS2 --> LM
    DS3 --> LM
    
    Train --> O1
    Predict --> O2
    Evaluate --> O3
    Preprocess --> O4
```

Sources: [ludwig/api.py:206-787]()

## LudwigModel Class

The `LudwigModel` class is the central component of the Ludwig API, providing a unified interface to all of Ludwig's functionality.

### Initialization

The `LudwigModel` class can be initialized with a configuration (as a dictionary or a path to a YAML file), along with various runtime options:

```python
from ludwig.api import LudwigModel

# Initialize with a config dict
config = {...}
model = LudwigModel(config=config)

# Or with a path to a config file
model = LudwigModel(config='path/to/config.yaml')
```

Constructor arguments:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | Union[str, dict] | Configuration dictionary or path to YAML file |
| `logging_level` | int | Logging level |
| `backend` | Union[Backend, str] | Backend to use for execution |
| `gpus` | Union[str, int, List[int]] | GPUs to use |
| `gpu_memory_limit` | float | Maximum GPU memory fraction to use |
| `allow_parallel_threads` | bool | Allow multithreading for performance |
| `callbacks` | List[Callback] | Callbacks for hooks into the Ludwig pipeline |

Sources: [ludwig/api.py:206-351]()

### Loading a Model

You can load a previously trained model using the static `load()` method:

```python
model = LudwigModel.load('path/to/model')
```

## Core API Methods

### train()

The `train()` method is used to train a model with the specified configuration on a given dataset.

```python
train_stats, preprocessed_data, output_dir = model.train(
    dataset='path/to/data.csv'
)
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | Union[str, dict, DataFrame] | Input dataset |
| `training_set` | Union[str, dict, DataFrame] | Optional separate training set |
| `validation_set` | Union[str, dict, DataFrame] | Optional validation set |
| `test_set` | Union[str, dict, DataFrame] | Optional test set |
| `data_format` | str | Format of the input data |
| `experiment_name` | str | Name for the experiment |
| `model_name` | str | Name for the model run |
| `model_resume_path` | str | Path to resume training from |
| `skip_save_*` | bool | Options to skip saving different outputs |
| `output_directory` | str | Directory to save outputs |

Returns:
- `TrainingResults` object containing:
  - `train_stats`: Training statistics
  - `preprocessed_data`: Preprocessed datasets
  - `output_directory`: Path to saved outputs

Sources: [ludwig/api.py:363-786]()

### predict()

The `predict()` method makes predictions using a trained model on new data.

```python
predictions = model.predict(dataset='path/to/data.csv')
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | Union[str, dict, DataFrame] | Input data for prediction |
| `data_format` | str | Format of the input data |
| `split` | str | Split to predict on (if using split dataset) |
| `batch_size` | int | Batch size for processing |
| `skip_save_*` | bool | Options to skip saving different outputs |
| `output_directory` | str | Directory to save outputs |
| `return_type` | str | Format of the returned predictions |

Returns:
- Predictions in the specified return format

Sources: [ludwig/api.py:1180-1341]()

### evaluate()

The `evaluate()` method evaluates a trained model's performance on a dataset with ground truth.

```python
evaluation_stats = model.evaluate(dataset='path/to/data.csv')
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | Union[str, dict, DataFrame] | Input data with ground truth |
| `data_format` | str | Format of the input data |
| `split` | str | Split to evaluate on |
| `batch_size` | int | Batch size for processing |
| `skip_save_*` | bool | Options to skip saving different outputs |
| `output_directory` | str | Directory to save outputs |
| `return_type` | str | Format of the returned statistics |

Returns:
- Evaluation statistics in the specified return format

Sources: [ludwig/api.py:1024-1177]()

### experiment()

The `experiment()` method combines training, prediction, and evaluation in a single workflow.

```python
eval_stats, train_stats, preprocessed_data, output_dir = model.experiment(
    dataset='path/to/data.csv'
)
```

This method essentially:
1. Trains a model
2. Makes predictions on the test set
3. Evaluates those predictions

Sources: [ludwig/api.py:787-1024]()

### preprocess()

The `preprocess()` method performs preprocessing on the dataset without training a model.

```python
preprocessed_data = model.preprocess(dataset='path/to/data.csv')
```

This is useful for:
- Data validation
- Creating preprocessed datasets for later use
- Inspecting transforms before full training

Sources: [ludwig/api.py:1425-1515]()

## API Data Flow

The following diagram illustrates how data flows through the Ludwig API during model training and inference:

```mermaid
flowchart TD
    subgraph "Training Flow"
        config["Configuration YAML/Dict"] --> LM1["LudwigModel()"]
        dataset["Dataset"] --> LM1
        LM1 --> |"preprocess()"| PreprocessedData["Preprocessed Datasets"]
        PreprocessedData --> |"train()"| TrainedModel["Trained Model"]
        TrainedModel --> |"save()"| SavedModel["Saved Model"]
    end

    subgraph "Inference Flow"
        LoadModel["LudwigModel.load()"] --> LoadedModel["Loaded Model"]
        TestData["New Data"] --> LoadedModel
        LoadedModel --> |"predict()"| Predictions["Predictions"]
        LoadedModel --> |"evaluate()"| EvalStats["Evaluation Statistics"]
    end

    SavedModel -.-> LoadModel
```

Sources: [ludwig/api.py:363-1341]()

## API Internal Architecture

The `LudwigModel` class serves as a façade for Ludwig's internal components. Here's how the API interacts with these components:

```mermaid
graph TD
    subgraph "API Layer"
        LM["LudwigModel"]
    end

    subgraph "Model Layer"
        BaseModel["BaseModel"] --> ECDModel["ECDModel"]
        BaseModel --> LLMModel["LLMModel"]
        BaseModel --> GBMModel["GBMModel"]
    end

    subgraph "Training Layer"
        Trainer["Trainer"] --> ECDTrainer["ECDTrainer"]
        Trainer --> LLMTrainer["LLMTrainer"]
        Trainer --> GBMTrainer["GBMTrainer"]
    end

    subgraph "Preprocessing Layer"
        Preprocessing["Data Preprocessing"]
        FeatureProcessing["Feature Processing"]
        DatasetBuilder["Dataset Builder"]
    end

    subgraph "Backend Layer"
        Backend["Backend"] --> LocalBackend["LocalBackend"]
        Backend --> RayBackend["RayBackend"]
        Backend --> DaskBackend["DaskBackend"]
    end

    LM --> BaseModel
    LM --> Preprocessing
    LM --> Backend
    LM --> Trainer
    
    Preprocessing --> FeatureProcessing
    FeatureProcessing --> DatasetBuilder
    
    Trainer --> BaseModel
```

Sources: [ludwig/api.py:636-642](), [ludwig/api.py:206-208]()

## Command Line Integration

The Ludwig API is used by various command-line interfaces, which provide simplified access to Ludwig's capabilities:

```mermaid
graph TD
    subgraph "Command-Line Tools"
        experiment["ludwig experiment"]
        train["ludwig train"]
        predict["ludwig predict"]
        evaluate["ludwig evaluate"]
        hyperopt["ludwig hyperopt"]
        preprocess["ludwig preprocess"]
        collect["ludwig collect"]
    end

    subgraph "Ludwig API"
        LudwigModel["LudwigModel"]
    end

    experiment --> LudwigModel
    train --> LudwigModel
    predict --> LudwigModel
    evaluate --> LudwigModel
    hyperopt --> LudwigModel
    preprocess --> LudwigModel
    collect --> LudwigModel
```

Each command-line tool parses arguments and passes them to the corresponding Ludwig API methods.

Sources: [ludwig/experiment.py:195-243](), [ludwig/train.py:163-185](), [ludwig/predict.py:105-124](), [ludwig/evaluate.py:106-126]()

## Saving and Loading Models

Models can be saved and loaded using the `save()` and `load()` methods of the `LudwigModel` class.

```python
# Save the model
model.save('path/to/output_directory')

# Load the model
loaded_model = LudwigModel.load('path/to/output_directory')
```

The `save()` method saves:
- Model weights
- Model configuration
- Training set metadata
- Preprocessing information

This allows the model to be reused for prediction or continued training later.

Sources: [ludwig/api.py:766-780](), [ludwig/api.py:1515-1587]()

## Callbacks System

The Ludwig API supports callbacks that can hook into different stages of the training and prediction process:

```mermaid
sequenceDiagram
    participant App as Application
    participant LM as LudwigModel
    participant CBs as Callbacks
    participant T as Trainer
    
    App->>LM: LudwigModel(callbacks=[...])
    App->>LM: train()
    LM->>CBs: on_train_init()
    LM->>CBs: on_train_start()
    LM->>T: train()
    T->>CBs: on_epoch_start()
    T->>CBs: on_batch_start()
    T->>CBs: on_batch_end()
    T->>CBs: on_epoch_end()
    T->>CBs: on_eval_end()
    LM->>CBs: on_train_end()
    LM-->>App: return results
```

Callbacks can be used for:
- Progress monitoring
- Custom logging
- Integration with external systems
- Early stopping
- Model checkpointing

Sources: [ludwig/api.py:619-626](), [ludwig/api.py:674-766]()

## Return Value Types

The Ludwig API methods return structured objects to make accessing results easier:

```mermaid
classDiagram
    class TrainingResults {
        train_stats: TrainingStats
        preprocessed_data: PreprocessedDataset
        output_directory: str
    }
    
    class TrainingStats {
        training: Dict
        validation: Dict
        test: Dict
        evaluation_frequency: EvaluationFrequency
    }
    
    class PreprocessedDataset {
        training_set: Dataset
        validation_set: Dataset
        test_set: Dataset
        training_set_metadata: Dict
    }
    
    TrainingResults --> TrainingStats
    TrainingResults --> PreprocessedDataset
```

These return types support both object-oriented access (`results.train_stats.training`) and traditional unpacking (`train_stats, preprocessed_data, output_dir = model.train(...)`).

Sources: [ludwig/api.py:120-203]()

## Example Usage

Here's a complete example of using the Ludwig API for a typical machine learning workflow:

```python
from ludwig.api import LudwigModel

# Define a simple configuration
config = {
    'input_features': [
        {'name': 'text', 'type': 'text'}
    ],
    'output_features': [
        {'name': 'class', 'type': 'category'}
    ]
}

# Create a model
model = LudwigModel(config)

# Train the model
results = model.train(dataset='train.csv')

# Make predictions
predictions = model.predict(dataset='test.csv')

# Evaluate model performance
evaluation = model.evaluate(dataset='test.csv')

# Save the model
model.save('my_model')

# Load the model later
loaded_model = LudwigModel.load('my_model')
```

This example demonstrates the ease of use of the Ludwig API while taking advantage of its powerful features.

---

# Page: LudwigModel Class

# LudwigModel Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/api.py](ludwig/api.py)
- [ludwig/collect.py](ludwig/collect.py)
- [ludwig/contribs/mlflow/__init__.py](ludwig/contribs/mlflow/__init__.py)
- [ludwig/contribs/mlflow/model.py](ludwig/contribs/mlflow/model.py)
- [ludwig/distributed/base.py](ludwig/distributed/base.py)
- [ludwig/evaluate.py](ludwig/evaluate.py)
- [ludwig/experiment.py](ludwig/experiment.py)
- [ludwig/hyperopt_cli.py](ludwig/hyperopt_cli.py)
- [ludwig/models/ecd.py](ludwig/models/ecd.py)
- [ludwig/models/predictor.py](ludwig/models/predictor.py)
- [ludwig/predict.py](ludwig/predict.py)
- [ludwig/preprocess.py](ludwig/preprocess.py)
- [ludwig/train.py](ludwig/train.py)
- [tests/integration_tests/test_mlflow.py](tests/integration_tests/test_mlflow.py)

</details>



The `LudwigModel` class is the primary entry point to Ludwig's machine learning capabilities. It provides a high-level API for training, evaluating, and using models for prediction. This page documents the purpose, structure, and usage of the `LudwigModel` class, which serves as the main interface for users to interact with the Ludwig framework.

For information about specific model architectures like Encoder-Combiner-Decoder (ECD), see [Model Architectures](#5).

## Overview

`LudwigModel` serves as a facade that orchestrates the entire machine learning pipeline, from data preprocessing to model training and prediction. It abstracts away the complexities of model construction, training loop management, and distributed execution, providing a clean, declarative interface driven by configuration.

```mermaid
graph TD
    subgraph "LudwigModel API"
        Initialize["Initialize LudwigModel"] --> Train["Train Model"]
        Initialize --> Load["Load Pretrained Model"]
        Train --> Save["Save Model"]
        Load --> Predict["Make Predictions"]
        Train --> Predict
        Load --> Evaluate["Evaluate Model"]
        Train --> Evaluate
        Load --> Retrain["Continue Training"]
    end

    subgraph "Internal Architecture"
        Train --> Preprocess["Preprocess Data"]
        Preprocess --> BuildModel["Build Model"]
        BuildModel --> TrainingLoop["Run Training Loop"]
        Predict --> DataPrep["Prepare Data"]
        DataPrep --> ForwardPass["Model Forward Pass"]
        ForwardPass --> PostProcess["Post-process Predictions"]
    end
    
    Config["Configuration Dict/YAML"] --> Initialize
    Dataset["Data Source\n(CSV, JSON, DataFrame, etc.)"] --> Train
    Dataset --> Predict
    Dataset --> Evaluate
```

Sources: [ludwig/api.py:207-786](ludwig/api.py:207-786)

## Initialization

The `LudwigModel` class can be initialized with a configuration object or loaded from a saved model:

```python
# Initialize with configuration
model = LudwigModel(config=config_dict_or_path)

# Load from a saved model
model = LudwigModel.load(model_path)
```

### Constructor Parameters

The constructor accepts the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `Union[str, dict]` | Configuration dictionary or path to YAML file |
| `logging_level` | `int` | Log level (default: `logging.ERROR`) |
| `backend` | `Union[Backend, str]` | Backend for distributed training |
| `gpus` | `Union[str, int, List[int]]` | GPUs to use |
| `gpu_memory_limit` | `float` | Max GPU memory fraction to use |
| `allow_parallel_threads` | `bool` | Allow multithreading parallelism |
| `callbacks` | `List[Callback]` | Callback objects for pipeline hooks |

Sources: [ludwig/api.py:276-310](ludwig/api.py:276-310)

### Configuration Structure

The configuration defines the model architecture, features, training parameters, and more:

```mermaid
classDiagram
    class ModelConfig {
        input_features: List[FeatureConfig]
        output_features: List[FeatureConfig]
        combiner: CombinerConfig
        trainer: TrainerConfig
        preprocessing: PreprocessingConfig
        model_type: str
        backend: Optional[str]
    }
    
    class FeatureConfig {
        name: str
        type: str
        column: str
        encoder: EncoderConfig
        decoder: DecoderConfig
        preprocessing: Dict
    }
    
    class TrainerConfig {
        batch_size: int
        eval_batch_size: int
        epochs: int
        learning_rate: float
        optimizer: OptimizerConfig
        early_stop: EarlyStopConfig
    }
    
    ModelConfig "1" -- "many" FeatureConfig: contains
    ModelConfig "1" -- "1" TrainerConfig: contains
```

Sources: [ludwig/api.py:318-335](ludwig/api.py:318-335)

## Core Methods

### Train

The `train()` method is used to train a model using a dataset:

```python
train_stats, preprocessed_data, output_directory = model.train(
    dataset=data_source,
    training_set=train_data,
    validation_set=val_data,
    test_set=test_data
)
```

This method:
1. Preprocesses the data
2. Builds the model architecture
3. Trains the model
4. Evaluates on validation/test sets
5. Saves results and the model

It returns training statistics, preprocessed data, and the output directory.

Sources: [ludwig/api.py:363-786](ludwig/api.py:363-786)

### Predict

The `predict()` method makes predictions using a trained model:

```python
predictions, output_directory = model.predict(
    dataset=data_source,
    data_format='csv',
    batch_size=128
)
```

This returns a DataFrame of predictions and the output directory where predictions are saved.

Sources: [ludwig/predict.py:35-125](ludwig/predict.py:35-125)

### Evaluate

The `evaluate()` method evaluates a model's performance:

```python
evaluation_statistics, predictions, output_directory = model.evaluate(
    dataset=test_data,
    batch_size=128
)
```

This returns evaluation metrics, predictions, and the output directory.

Sources: [ludwig/evaluate.py:34-127](ludwig/evaluate.py:34-127)

## Model Training Workflow

The training workflow in LudwigModel involves several key steps:

```mermaid
sequenceDiagram
    participant User
    participant LM as "LudwigModel"
    participant PP as "Preprocessing"
    participant M as "Model"
    participant T as "Trainer"
    participant BE as "Backend"
    
    User->>LM: Initialize(config)
    User->>LM: train(dataset)
    
    LM->>PP: preprocess_for_training()
    PP-->>LM: training_set, validation_set, test_set, metadata
    
    LM->>M: create_model(config_obj)
    
    LM->>BE: create_trainer(model, config)
    BE-->>LM: trainer
    
    LM->>T: train(training_set, validation_set, test_set)
    T->>M: forward pass
    M-->>T: outputs
    T->>M: backward pass
    T->>T: update parameters
    T->>T: log metrics
    T->>T: checkpoint model
    T-->>LM: model, train_stats
    
    LM->>LM: save model
    
    LM-->>User: TrainingResults
```

Sources: [ludwig/api.py:363-786](ludwig/api.py:363-786), [ludwig/train.py:36-204](ludwig/train.py:36-204)

## Model Prediction Workflow

The prediction workflow follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant LM as "LudwigModel"
    participant PP as "Preprocessing"
    participant P as "Predictor"
    participant M as "Model"
    participant Post as "Postprocessing"
    
    User->>LM: predict(dataset)
    
    LM->>PP: preprocess_for_prediction()
    PP-->>LM: dataset
    
    LM->>P: create_predictor(model)
    
    LM->>P: batch_predict(dataset)
    P->>M: forward pass
    M-->>P: raw_predictions
    P-->>LM: predictions
    
    LM->>Post: postprocess(predictions)
    Post-->>LM: processed_predictions
    
    LM-->>User: predictions, output_directory
```

Sources: [ludwig/api.py:1212-1302](ludwig/api.py:1212-1302), [ludwig/models/predictor.py:82-173](ludwig/models/predictor.py:82-173)

## Model Structure

When a `LudwigModel` is initialized, it creates the appropriate model based on the `model_type` specified in the configuration. The default model architecture is the Encoder-Combiner-Decoder (ECD) model.

```mermaid
graph TD
    subgraph "LudwigModel API"
        LM["LudwigModel"]
    end
    
    subgraph "Model Types"
        ECD["ECD Model"]
        LLM["LLM Model"]
        GBM["GBM Model"]
    end
    
    subgraph "ECD Components"
        InputFeatures["Input Features"]
        Combiner["Combiner"]
        OutputFeatures["Output Features"]
        
        InputFeatures -->|encode| Combiner
        Combiner -->|decode| OutputFeatures
    end
    
    LM -->|create| ECD
    LM -->|create| LLM
    LM -->|create| GBM
    
    ECD --> InputFeatures
    ECD --> Combiner
    ECD --> OutputFeatures
```

Sources: [ludwig/api.py:318-335](ludwig/api.py:318-335), [ludwig/models/ecd.py:24-196](ludwig/models/ecd.py:24-196)

## Saving and Loading Models

### Saving Models

Models are automatically saved during training (unless disabled with `skip_save_model=True`). The saved model includes:

- Model weights (`model_weights.pt`)
- Model hyperparameters (`model_hyperparameters.json`)
- Training set metadata (`training_set_metadata.json`)

### Loading Models

Models can be loaded using the static `load()` method:

```python
model = LudwigModel.load(model_path)
```

This method:
1. Loads the model hyperparameters
2. Loads the training set metadata
3. Initializes the model architecture
4. Loads the model weights

Sources: [ludwig/api.py:2017-2090](ludwig/api.py:2017-2090)

## Integration with External Systems

### MLflow Integration

LudwigModel supports integration with MLflow for experiment tracking:

```python
from ludwig.contribs.mlflow import MlflowCallback

model = LudwigModel(config, callbacks=[MlflowCallback()])
model.train(dataset=data)
```

This logs metrics, parameters, and artifacts to MLflow during training.

Sources: [ludwig/contribs/mlflow/__init__.py:38-216](ludwig/contribs/mlflow/__init__.py:38-216)

### Distributed Training

LudwigModel supports distributed training using various backends:

```python
model = LudwigModel(config, backend="ray")
model.train(dataset=data)
```

Supported backends include:
- Local (default)
- Ray
- Horovod
- Dask

Sources: [ludwig/distributed/base.py:24-269](ludwig/distributed/base.py:24-269)

## Example Usage

### Basic Usage

```python
from ludwig.api import LudwigModel

# Define configuration
config = {
    'input_features': [{'name': 'text', 'type': 'text'}],
    'output_features': [{'name': 'class', 'type': 'category'}],
    'trainer': {'epochs': 5}
}

# Initialize model
model = LudwigModel(config)

# Train model
results = model.train(dataset='data.csv')

# Make predictions
predictions, _ = model.predict(dataset='test.csv')
```

### Advanced Usage

```python
# Load a pretrained model
model = LudwigModel.load('model_path')

# Evaluate on test data
eval_stats, predictions, _ = model.evaluate(dataset='test.csv')

# Fine-tune on new data
model.train(dataset='new_data.csv', model_resume_path='model_path')

# Collect activations from internal layers
activations = model.collect_activations(['encoder_output', 'combiner_output'], dataset='test.csv')
```

Sources: [ludwig/api.py:207-786](ludwig/api.py:207-786), [ludwig/experiment.py:37-243](ludwig/experiment.py:37-243)

## Command Line Interface

The `LudwigModel` class is used by Ludwig's CLI commands:

| Command | Purpose | Class Method |
|---------|---------|--------------|
| `ludwig train` | Train a model | `model.train()` |
| `ludwig predict` | Make predictions | `model.predict()` |
| `ludwig evaluate` | Evaluate model performance | `model.evaluate()` |
| `ludwig experiment` | Train and evaluate | `model.experiment()` |
| `ludwig hyperopt` | Hyperparameter optimization | `model.hyperopt()` |

Sources: [ludwig/train.py:36-204](ludwig/train.py:36-204), [ludwig/evaluate.py:34-127](ludwig/evaluate.py:34-127), [ludwig/predict.py:35-125](ludwig/predict.py:35-125), [ludwig/experiment.py:37-243](ludwig/experiment.py:37-243), [ludwig/hyperopt_cli.py:33-192](ludwig/hyperopt_cli.py:33-192)

## LudwigModel Internals

### Class Hierarchy

```mermaid
classDiagram
    class LudwigModel {
        +config_obj: ModelConfig
        +model: BaseModel
        +backend: Backend
        +training_set_metadata: Dict
        +__init__(config, backend, gpus, etc)
        +train(dataset, etc): TrainingResults
        +predict(dataset, etc): Tuple
        +evaluate(dataset, etc): Tuple
        +preprocess(dataset, etc): PreprocessedDataset
        +experiment(dataset, etc): Tuple
        +hyperopt(dataset, etc): Dict
        +collect_weights(tensors): List
        +collect_activations(layers, dataset): List
        +save(save_path): None
        +load(model_path): LudwigModel
    }
    
    class BaseModel {
        +input_features: Dict
        +output_features: Dict
        +build_inputs(input_feature_configs): Dict
        +build_outputs(output_feature_configs): Dict
        +forward(inputs): Dict
    }
    
    class ECD {
        +config_obj: ECDModelConfig
        +combiner: Combiner
        +encode(inputs): Dict
        +combine(encoder_outputs): Tensor
        +decode(combiner_outputs, targets, mask): Dict
    }
    
    LudwigModel --> BaseModel: creates
    BaseModel <|-- ECD: extends
```

Sources: [ludwig/api.py:207-786](ludwig/api.py:207-786), [ludwig/models/ecd.py:24-196](ludwig/models/ecd.py:24-196)

### Key Components

1. **Configuration Management**: Handles parsing and validation of user-provided configuration.
2. **Preprocessing**: Prepares data for model training and prediction.
3. **Model Management**: Creates, trains, and saves deep learning models.
4. **Backend Management**: Supports different execution backends for distributed training.
5. **Prediction and Evaluation**: Makes predictions and evaluates model performance.

Sources: [ludwig/api.py:207-786](ludwig/api.py:207-786)

## Conclusion

The `LudwigModel` class is the central component of the Ludwig framework, providing a user-friendly API for declarative machine learning. It abstracts away the complexities of deep learning workflows while offering flexibility for advanced users. By understanding the `LudwigModel` class and its methods, users can effectively leverage Ludwig for their machine learning tasks.

---

# Page: Training and Prediction Pipelines

# Training and Prediction Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/api.py](ludwig/api.py)
- [ludwig/collect.py](ludwig/collect.py)
- [ludwig/evaluate.py](ludwig/evaluate.py)
- [ludwig/experiment.py](ludwig/experiment.py)
- [ludwig/hyperopt_cli.py](ludwig/hyperopt_cli.py)
- [ludwig/models/gbm.py](ludwig/models/gbm.py)
- [ludwig/predict.py](ludwig/predict.py)
- [ludwig/preprocess.py](ludwig/preprocess.py)
- [ludwig/schema/trainer.py](ludwig/schema/trainer.py)
- [ludwig/train.py](ludwig/train.py)
- [ludwig/trainers/trainer.py](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py](ludwig/trainers/trainer_lightgbm.py)
- [ludwig/utils/trainer_utils.py](ludwig/utils/trainer_utils.py)
- [tests/integration_tests/test_gbm.py](tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_model_save_and_load.py](tests/integration_tests/test_model_save_and_load.py)
- [tests/integration_tests/test_trainer.py](tests/integration_tests/test_trainer.py)
- [tests/ludwig/utils/test_trainer_utils.py](tests/ludwig/utils/test_trainer_utils.py)

</details>



This document explains Ludwig's training and prediction pipelines, which handle the end-to-end process of training machine learning models and using them for inference. The training pipeline takes a configuration and dataset, processes the data, trains the model, evaluates performance, and saves the model. The prediction pipeline loads a trained model, processes new data, and generates predictions.

For information about model configuration, see [Model Configuration](#9), and for the core Ludwig API, see [LudwigModel Class](#2.1).

## Overview of Pipelines

Ludwig provides two main pipelines:

1. **Training pipeline**: Handles data preprocessing, model initialization, training, evaluation, and model saving
2. **Prediction pipeline**: Handles model loading, data preprocessing, inference, and result formatting

Both pipelines are accessible through the `LudwigModel` class's API or the command-line interface.

### Training Pipeline Diagram

```mermaid
graph TD
    User([User]) -->|"Config & Dataset"| LudwigTrain["LudwigModel.train()"]
    
    subgraph "Training Pipeline"
        LudwigTrain --> Preprocess["preprocess_for_training()"]
        Preprocess --> |"PreprocessedDataset"| CreateTrainer["create_trainer()"]
        
        CreateTrainer --> TuneBatchSize["trainer.tune_batch_size()"]
        TuneBatchSize --> TrainerTrain["trainer.train()"]
        
        TrainerTrain --> |"For each epoch/step"| TrainStep["train_step()"]
        TrainStep --> Evaluation["run_evaluation()"]
        Evaluation --> CheckEarlyStop{"Should\nearly stop?"}
        CheckEarlyStop -->|"Yes"| EndTraining["End training"]
        CheckEarlyStop -->|"No"| TrainStep
        
        EndTraining --> SaveModel["model.save()"]
    end
    
    SaveModel --> SavedModel["Saved Model (MODEL_FILE_NAME)"]
    SaveModel --> OutputDir["Training Results Directory"]
```

Sources: [ludwig/api.py:363-786](). [ludwig/trainers/trainer.py:292-403](). [ludwig/trainers/trainer.py:553-675]().

### Prediction Pipeline Diagram

```mermaid
graph TD
    User([User]) -->|"Dataset & Model Path"| LudwigPredict["LudwigModel.predict()"]
    
    subgraph "Prediction Pipeline"
        LudwigPredict --> LoadModel["LudwigModel.load()"]
        LoadModel --> PreprocessPred["preprocess_for_prediction()"]
        PreprocessPred --> CreatePredictor["Predictor()"]
        CreatePredictor --> PredictorPredict["predictor.predict()"]
        PredictorPredict --> |"For each batch"| ModelInference["model.forward()"]
        ModelInference --> OutputsToPredict["model.outputs_to_predictions()"]
        OutputsToPredict --> Postprocess["postprocess()"]
    end
    
    Postprocess --> PredictionResults["Predictions DataFrame"]
    Postprocess --> SaveResults["Save Predictions (Optional)"]
```

Sources: [ludwig/api.py:1155-1233](). [ludwig/predict.py:35-125]().

## Training Pipeline Components

### LudwigModel.train()

The entry point for training is the `train()` method of the `LudwigModel` class. This method orchestrates the entire training process:

```mermaid
graph TD
    Train["train()"] --> SetupDirs["Setup output directories"]
    SetupDirs --> Preprocess["preprocess()"]
    Preprocess --> UpdateConfig["Update config with metadata"]
    UpdateConfig --> CreateModel["Create model"]
    CreateModel --> TuneLR["Auto-tune learning rate (if enabled)"]
    TuneLR --> CreateTrainer["Create trainer"]
    CreateTrainer --> TuneBatchSize["Tune batch size (if 'auto')"]
    TuneBatchSize --> TrainModel["Trainer.train()"]
    TrainModel --> SaveModel["Save model"]
    SaveModel --> SyncModel["Sync model between workers"]
    SyncModel --> Return["Return TrainingResults"]
```

Sources: [ludwig/api.py:363-786]().

Key parameters for `train()`:
- `dataset`: Source containing the entire dataset
- `training_set`, `validation_set`, `test_set`: Separate dataset splits
- `data_format`: Format of the input data (csv, json, etc.)
- `experiment_name`, `model_name`: Names for experiment tracking
- `model_resume_path`: Path to resume training from
- `output_directory`: Directory to save results
- `skip_save_*`: Options to control what artifacts are saved
- `random_seed`: Random seed for reproducibility

### Data Preprocessing

Before training, data is preprocessed through the `preprocess()` method, which:

1. Loads the data into a Dataset object
2. Splits it into training, validation and test sets if needed
3. Creates or loads training set metadata
4. Handles preprocessing specific to each feature type

The preprocessed result is a `PreprocessedDataset` containing:
- `training_set`: Processed training data
- `validation_set`: Processed validation data
- `test_set`: Processed test data
- `training_set_metadata`: Feature metadata for consistent processing

Sources: [ludwig/api.py:535-602]().

### Trainer Creation and Setup

Ludwig creates a trainer specific to the model type:
- `Trainer` for ECD (Encoder-Combiner-Decoder) models
- `LightGBMTrainer` for GBM (Gradient Boosted Machine) models
- Specialized trainers for LLM (Large Language Model) models

The trainer handles:
- Setting up the optimizer and learning rate scheduler
- Running the training loop
- Computing gradients and updating model weights
- Evaluation on validation and test sets
- Early stopping
- Checkpoint management

Sources: [ludwig/trainers/trainer.py:108-291]().

### Batch Size Tuning

If `batch_size` is set to `"auto"`, Ludwig tunes the batch size to find the optimal value:

```mermaid
graph TD
    TuneBatchSize["tune_batch_size()"] --> CreateEvaluator["Create BatchSizeEvaluator"]
    CreateEvaluator --> SelectBest["Select best batch size"]
    SelectBest --> |"Try different batch sizes"| EvalStep["step()"]
    EvalStep --> |"Memory error?"| ReduceSize["Try smaller size"]
    EvalStep --> |"Success"| MeasureThroughput["Measure throughput"]
    MeasureThroughput --> FindOptimal["Find optimal batch size"]
```

Sources: [ludwig/trainers/trainer.py:553-675]().

### Training Loop

The core training loop runs for a specified number of epochs or steps:

```mermaid
graph TD
    Train["train()"] --> SetupTracker["Setup ProgressTracker"]
    SetupTracker --> CreateDataLoader["Create data loader"]
    CreateDataLoader --> Epochs["For each epoch"]
    Epochs --> Steps["For each batch"]
    Steps --> TrainStep["train_step()"]
    TrainStep --> Backward["Compute gradients, update weights"]
    Backward --> CheckpointTime{"Time for\ncheckpoint?"}
    CheckpointTime -->|"Yes"| Evaluate["run_evaluation()"]
    CheckpointTime -->|"No"| Steps
    Evaluate --> CheckEarlyStop{"Should early\nstop?"}
    CheckEarlyStop -->|"Yes"| EndTraining["End training"]
    CheckEarlyStop -->|"No"| Epochs
```

Sources: [ludwig/trainers/trainer.py:292-403]().

### Progress Tracking and Evaluation

The `ProgressTracker` class maintains the state of the training process:
- Training, validation, and test metrics
- Best validation performance
- Learning rate and batch size changes
- Checkpoint information
- Token usage (for LLM models)

Evaluation happens periodically (by epoch or step) and:
- Computes metrics on training, validation, and test sets
- Saves the model when validation performance improves
- Checks early stopping criteria
- Updates learning rate and batch size based on plateaus

Sources: [ludwig/utils/trainer_utils.py:97-406]().

## Prediction Pipeline Components

### LudwigModel.predict()

The entry point for prediction is the `predict()` method of the `LudwigModel` class:

```mermaid
graph TD
    Predict["predict()"] --> CheckModel{"Is model\nloaded?"}
    CheckModel -->|"No"| LoadModel["Load model"]
    CheckModel -->|"Yes"| PreprocessData["preprocess_for_prediction()"]
    LoadModel --> PreprocessData
    PreprocessData --> CreatePredictor["Create Predictor"]
    CreatePredictor --> RunPredict["predictor.predict()"]
    RunPredict --> Postprocess["postprocess()"]
    Postprocess --> SaveResults["Save results (if requested)"]
    SaveResults --> ReturnResults["Return predictions"]
```

Sources: [ludwig/api.py:1155-1233]().

Key parameters for `predict()`:
- `dataset`: Source containing data for prediction
- `data_format`: Format of the input data
- `split`: Which dataset split to use
- `batch_size`: Size of batches for prediction
- `skip_save_*`: Options to control what outputs are saved
- `output_directory`: Directory to save results
- `return_type`: Format for returning predictions (DataFrame, dict, etc.)

### Preprocessing for Prediction

Data preprocessing for prediction:
1. Loads the data into a Dataset object
2. Applies feature preprocessing using the saved training metadata
3. Creates tensors compatible with the model architecture

Unlike training preprocessing, prediction preprocessing doesn't:
- Generate new training set metadata
- Split the data into training/validation/test
- Fit preprocessing transforms (only applies existing ones)

Sources: [ludwig/data/preprocessing.py:287-351]().

### Predictor

The `Predictor` class handles the mechanics of prediction:
1. Batches the data efficiently
2. Runs the model's forward pass
3. Converts model outputs to predictions
4. Optionally computes evaluation metrics if ground truth is available

Sources: [ludwig/models/predictor.py:34-256]().

### Postprocessing

After the model generates raw outputs, they are postprocessed:
1. Converting from tensors to appropriate data types
2. Transforming according to output feature specifications
3. Formatting into a pandas DataFrame or other return type
4. Optionally saving predictions to disk

Sources: [ludwig/data/postprocessing.py:26-142]().

## Configuration

Training and prediction pipelines are configured through the `trainer` section in the Ludwig configuration.

### Training Configuration

The `trainer` section controls training behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `epochs` | int | Number of training epochs |
| `train_steps` | int | Max number of training steps (overrides epochs) |
| `batch_size` | int/string | Size of training batches ("auto" for automatic tuning) |
| `eval_batch_size` | int/string | Size of evaluation batches (defaults to batch_size) |
| `learning_rate` | float/string | Learning rate for optimization ("auto" for automatic tuning) |
| `optimizer` | dict | Optimizer type and parameters |
| `early_stop` | int | Evaluations without improvement before stopping (-1 to disable) |
| `steps_per_checkpoint` | int | Number of steps between evaluations |
| `checkpoints_per_epoch` | int | Number of checkpoints per epoch |
| `learning_rate_scheduler` | dict | Learning rate scheduler configuration |
| `gradient_clipping` | dict | Gradient clipping configuration |
| `validation_field` | string | Output field for validation metrics |
| `validation_metric` | string | Metric to use for validation |

Sources: [ludwig/schema/trainer.py:125-465]().

### Model Type-Specific Trainers

Ludwig has specialized trainers for different model types:

1. **ECD Trainer**: For Encoder-Combiner-Decoder models
   - Supports various optimizers, learning rate schedulers
   - Handles gradient accumulation, mixed precision training
   - Configures regularization, early stopping, etc.

2. **GBM Trainer**: For Gradient Boosted Machine models
   - Uses LightGBM backend
   - Has specific parameters like boosting_type, num_leaves, etc.
   - Handles checkpoint boosting rounds

3. **LLM Trainers**: For Large Language Models
   - Supports full-parameter and parameter-efficient fine-tuning
   - Handles specialized options for different LLM architectures
   - Manages token usage tracking

Sources: [ludwig/schema/trainer.py:124-465](). [ludwig/trainers/trainer_lightgbm.py:64-167]().

## Distributed Training

Ludwig supports distributed training across multiple GPUs and machines:

```mermaid
graph TD
    LudwigModel["LudwigModel"] --> Backend["Backend Selection"]
    
    Backend --> LocalBackend["Local Backend"]
    Backend --> RayBackend["Ray Backend"]
    Backend --> HorovodBackend["Horovod Backend"]
    
    LocalBackend --> SingleTrainer["Single Process Trainer"]
    
    RayBackend --> RayTrainer["Ray Trainer"]
    RayBackend --> RayDataset["Ray Dataset"]
    RayTrainer --> TrainWorkers["Ray Training Workers"]
    
    HorovodBackend --> HorovodTrainer["Horovod Trainer"]
    HorovodTrainer --> AllReduce["AllReduce Gradient Sync"]
    
    SingleTrainer --> TrainingLoop["Training Loop"]
    TrainWorkers --> TrainingLoop
    AllReduce --> TrainingLoop
```

The backend affects several aspects of the training pipeline:
- Data loading and preprocessing across workers
- Gradient synchronization between workers
- Batch size scaling and learning rate adjustments
- Checkpoint management in distributed settings

Sources: [ludwig/api.py:218-253](). [ludwig/trainers/trainer.py:216-291]().

## Callbacks System

Callbacks provide hooks into different stages of the training and prediction pipelines:

```mermaid
graph TD
    Train["train()"] --> OnTrainInit["on_train_init()"]
    OnTrainInit --> OnTrainStart["on_train_start()"]
    OnTrainStart --> OnBatchStart["on_batch_start()"]
    OnBatchStart --> OnBatchEnd["on_batch_end()"]
    OnBatchEnd --> OnEvalStart["on_eval_start()"]
    OnEvalStart --> OnValidationStart["on_validation_start()"]
    OnValidationStart --> OnValidationEnd["on_validation_end()"]
    OnValidationEnd --> OnTestStart["on_test_start()"]
    OnTestStart --> OnTestEnd["on_test_end()"]
    OnTestEnd --> OnEvalEnd["on_eval_end()"]
    OnEvalEnd --> OnBatchStart
    OnEvalEnd --> OnTrainEnd["on_train_end()"]
```

Callbacks can be used to:
- Log additional information
- Implement custom metrics
- Integrate with external monitoring tools
- Upload model artifacts to remote storage
- Implement early stopping based on custom criteria

Sources: [ludwig/api.py:669-766]().

## Conclusion

Ludwig's training and prediction pipelines provide a flexible and powerful framework for machine learning workflows. The pipelines support different model types, distributed training, and extensive customization through configuration and callbacks.

Key features include:
- Standardized workflows for diverse model types
- Automatic tuning of hyperparameters like batch size and learning rate
- Comprehensive evaluation and progress tracking
- Support for distributed training across multiple machines
- Extensive customization through configuration and callbacks

For more details on specific topics, see:
- [LudwigModel Class](#2.1) for the core API
- [Data Processing System](#3) for details on data handling
- [Feature System](#4) for information on feature processing
- [Model Architectures](#5) for supported model architectures
- [Distributed Training](#7) for more on scaling across machines

---

# Page: Data Processing System

# Data Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/data/preprocessing.py](ludwig/data/preprocessing.py)
- [ludwig/schema/encoders/text/__init__.py](ludwig/schema/encoders/text/__init__.py)
- [ludwig/schema/encoders/text/hf_model_params.py](ludwig/schema/encoders/text/hf_model_params.py)
- [ludwig/utils/data_utils.py](ludwig/utils/data_utils.py)
- [tests/integration_tests/test_api.py](tests/integration_tests/test_api.py)
- [tests/integration_tests/test_experiment.py](tests/integration_tests/test_experiment.py)
- [tests/integration_tests/test_preprocessing.py](tests/integration_tests/test_preprocessing.py)
- [tests/integration_tests/utils.py](tests/integration_tests/utils.py)
- [tests/ludwig/utils/test_data_utils.py](tests/ludwig/utils/test_data_utils.py)
- [tests/ludwig/utils/test_server_utils.py](tests/ludwig/utils/test_server_utils.py)

</details>



The Data Processing System in Ludwig is responsible for ingesting data from various formats, preprocessing it, and preparing it for model training, evaluation, and prediction. This system supports a wide range of data formats and adapts the preprocessing workflow based on feature types and user configuration.

For information about specific feature implementations, see the [Feature System](#4) documentation.

## Architecture Overview

```mermaid
graph TD
    RawData["Raw Data"] --> FormatDetection["figure_data_format_dataset()"]
    FormatDetection --> Preprocessor["DataFormatPreprocessor"] 
    Preprocessor --> FeatureProcess["Feature-Specific Processing"]
    FeatureProcess --> DataSplit["Data Splitting"]
    DataSplit --> DatasetBuild["build_dataset()"]
    DatasetBuild --> ProcessedData["Processed Dataset"]
    ProcessedData --> ModelOperation["Model Training/Prediction"]
```

Sources: [ludwig/data/preprocessing.py:16-1122](ludwig/data/preprocessing.py:16-1122)

## Data Format Preprocessors

Ludwig uses a class hierarchy of preprocessors to handle different data formats:

```mermaid
classDiagram
    DataFormatPreprocessor <|-- DictPreprocessor
    DataFormatPreprocessor <|-- DataFramePreprocessor
    DataFormatPreprocessor <|-- CSVPreprocessor
    DataFormatPreprocessor <|-- TSVPreprocessor
    DataFormatPreprocessor <|-- JSONPreprocessor
    DataFormatPreprocessor <|-- JSONLPreprocessor
    DataFormatPreprocessor <|-- ExcelPreprocessor
    DataFormatPreprocessor <|-- ParquetPreprocessor
    DataFormatPreprocessor <|-- PicklePreprocessor
    DataFormatPreprocessor <|-- FatherPreprocessor
    DataFormatPreprocessor <|-- FWFPreprocessor
    DataFormatPreprocessor <|-- HTMLPreprocessor
    DataFormatPreprocessor <|-- ORCPreprocessor
    DataFormatPreprocessor <|-- SASPreprocessor
    DataFormatPreprocessor <|-- SPSSPreprocessor
    DataFormatPreprocessor <|-- StataPreprocessor
    DataFormatPreprocessor <|-- HDF5Preprocessor

    class DataFormatPreprocessor {
        <<abstract>>
        +preprocess_for_training()
        +preprocess_for_prediction()
        +prepare_processed_data()
    }
```

Sources: [ludwig/data/preprocessing.py:129-1121](ludwig/data/preprocessing.py:129-1121)

The `DataFormatPreprocessor` is an abstract base class that defines three key methods:

1. `preprocess_for_training()`: Processes input data for model training
2. `preprocess_for_prediction()`: Processes input data for making predictions
3. `prepare_processed_data()`: Handles already processed data

Each specific data format (CSV, JSON, Parquet, etc.) has its own preprocessor class that implements these methods to handle format-specific details.

## Supported Data Formats

Ludwig supports an extensive range of data formats:

| Format | Preprocessor | Reader Function |
|--------|-------------|-----------------|
| CSV | CSVPreprocessor | read_csv |
| TSV | TSVPreprocessor | read_tsv |
| JSON | JSONPreprocessor | read_json |
| JSONL | JSONLPreprocessor | read_jsonl |
| Parquet | ParquetPreprocessor | read_parquet |
| HDF5 | HDF5Preprocessor | read_hdf5 |
| Dictionary | DictPreprocessor | N/A |
| DataFrame | DataFramePreprocessor | N/A |
| Excel | ExcelPreprocessor | read_excel |
| Pickle | PicklePreprocessor | read_pickle |
| Feather | FatherPreprocessor | read_feather |
| FWF | FWFPreprocessor | read_fwf |
| HTML | HTMLPreprocessor | read_html |
| ORC | ORCPreprocessor | read_orc |
| SAS | SASPreprocessor | read_sas |
| SPSS | SPSSPreprocessor | read_spss |
| Stata | StataPreprocessor | read_stata |

Sources: [ludwig/utils/data_utils.py:73-108](ludwig/utils/data_utils.py:73-108)

## Data Reading Process

Ludwig detects the format of input data and uses the appropriate reader function:

```mermaid
graph TD
    DataSource["Data Source"] --> FormatDetection["figure_data_format_dataset()"]
    FormatDetection --> ReaderRegistry["data_reader_registry"]
    ReaderRegistry -->|CSV| ReadCSV["read_csv()"]
    ReaderRegistry -->|TSV| ReadTSV["read_tsv()"]
    ReaderRegistry -->|JSON| ReadJSON["read_json()"]
    ReaderRegistry -->|JSONL| ReadJSONL["read_jsonl()"]
    ReaderRegistry -->|Parquet| ReadParquet["read_parquet()"]
    ReaderRegistry -->|HDF5| ReadHDF5["read_hdf5()"]
    ReaderRegistry -->|DataFrame| Identity["identity"]
    ReaderRegistry -->|Dict| ToPandas["to_pandas"]
    ReadCSV --> DataFrame["DataFrame"]
    ReadTSV --> DataFrame
    ReadJSON --> DataFrame
    ReadJSONL --> DataFrame
    ReadParquet --> DataFrame
    ReadHDF5 --> DataFrame
    Identity --> DataFrame
    ToPandas --> DataFrame
```

Sources: [ludwig/utils/data_utils.py:173-386](ludwig/utils/data_utils.py:173-386)

Each reader function handles format-specific details and returns a DataFrame, creating a consistent interface for subsequent processing steps.

## Preprocessing Workflow

The data preprocessing workflow follows these steps:

```mermaid
graph TD
    InputData["Input Data"] --> PreprocessForTraining["preprocess_for_training()"]
    PreprocessForTraining --> FormatDetection["figure_data_format_dataset()"]
    FormatDetection --> PreprocessorRegistry["data_format_preprocessor_registry"]
    PreprocessorRegistry --> SelectedPreprocessor["Selected DataFormatPreprocessor"]
    SelectedPreprocessor --> BuildDataset["build_dataset()"]
    BuildDataset --> FeatureProcessing["Feature-Specific Processing"]
    FeatureProcessing --> DataSplitting["split_dataset()"]
    DataSplitting --> TrainingSet["Training Set"]
    DataSplitting --> ValidationSet["Validation Set"]
    DataSplitting --> TestSet["Test Set"]
    TrainingSet --> ReturnData["Return Preprocessed Data"]
    ValidationSet --> ReturnData
    TestSet --> ReturnData
```

Sources: [ludwig/data/preprocessing.py:174-206](ludwig/data/preprocessing.py:174-206), [ludwig/data/preprocessing.py:254-267](ludwig/data/preprocessing.py:254-267)

## Feature-Specific Processing

Different feature types require different preprocessing approaches:

```mermaid
graph TD
    Feature["Feature"] --> FeatureType{"Feature Type"}
    FeatureType -->|"text"| TextProcess["Text Preprocessing"]
    FeatureType -->|"image"| ImageProcess["Image Preprocessing"]
    FeatureType -->|"audio"| AudioProcess["Audio Preprocessing"]
    FeatureType -->|"category"| CategoryProcess["Category Preprocessing"]
    FeatureType -->|"number"| NumberProcess["Number Preprocessing"]
    FeatureType -->|"binary"| BinaryProcess["Binary Preprocessing"]
    FeatureType -->|"sequence"| SequenceProcess["Sequence Preprocessing"]
    FeatureType -->|"set"| SetProcess["Set Preprocessing"]
    FeatureType -->|"vector"| VectorProcess["Vector Preprocessing"]
    FeatureType -->|"date"| DateProcess["Date Preprocessing"]
    FeatureType -->|"h3"| H3Process["H3 Preprocessing"]
    
    TextProcess --> ProcessedFeature["Preprocessed Feature"]
    ImageProcess --> ProcessedFeature
    AudioProcess --> ProcessedFeature
    CategoryProcess --> ProcessedFeature
    NumberProcess --> ProcessedFeature
    BinaryProcess --> ProcessedFeature
    SequenceProcess --> ProcessedFeature
    SetProcess --> ProcessedFeature
    VectorProcess --> ProcessedFeature
    DateProcess --> ProcessedFeature
    H3Process --> ProcessedFeature
```

Sources: [tests/integration_tests/utils.py:246-526](tests/integration_tests/utils.py:246-526)

Each feature type has its own preprocessing logic:
- Text features: tokenization, vocabulary building
- Image features: resizing, normalization
- Audio features: feature extraction (e.g., spectrograms)
- Category features: one-hot encoding, vocabulary creation
- Number features: normalization, scaling
- Sequence features: padding/truncation, tokenization

## Data Splitting

Ludwig provides several methods for splitting data:

```mermaid
graph TD
    Dataset["Dataset"] --> SplitConfig{"Split Configuration"}
    SplitConfig -->|"type: random"| RandomSplit["RandomSplitter"]
    SplitConfig -->|"type: fixed"| FixedSplit["FixedSplitter"]
    SplitConfig -->|"type: stratified"| StratifiedSplit["StratifiedSplitter"]
    SplitConfig -->|"type: kfold"| KFoldSplit["KFoldSplitter"]
    RandomSplit --> GetSplitter["get_splitter()"]
    FixedSplit --> GetSplitter
    StratifiedSplit --> GetSplitter
    KFoldSplit --> GetSplitter
    GetSplitter --> SplitDataset["split_dataset()"]
    SplitDataset --> TrainingSet["Training Set"]
    SplitDataset --> ValidationSet["Validation Set"]
    SplitDataset --> TestSet["Test Set"]
```

Sources: [ludwig/data/preprocessing.py:671-685](ludwig/data/preprocessing.py:671-685)

The splitting logic is configured in the `preprocessing.split` section of the Ludwig configuration. Options include:

- **Random Split**: Randomly splits the data into training, validation, and test sets
- **Fixed Split**: Uses a column in the dataset to determine the split (0=training, 1=validation, 2=test)
- **Stratified Split**: Ensures that the distribution of a specified feature is maintained across splits
- **K-Fold Split**: Creates K splits for cross-validation

## Advanced Features

### Distributed Processing

Ludwig supports distributed data processing through backends like Ray and Dask:

```mermaid
graph TD
    LargeDataset["Large Dataset"] --> Backend{"Backend Type"}
    Backend -->|"local"| LocalBackend["LOCAL_BACKEND"]
    Backend -->|"ray"| RayBackend["RayBackend"]
    Backend -->|"dask"| DaskBackend["DaskBackend"]
    LocalBackend --> DFEngine["df_engine"]
    RayBackend --> DFEngine
    DaskBackend --> DFEngine
    DFEngine --> DataProcessing["Data Processing"]
    DataProcessing --> PreprocessedData["Preprocessed Data"]
```

Sources: [tests/integration_tests/test_preprocessing.py:60-209](tests/integration_tests/test_preprocessing.py:60-209)

The backend is specified when creating a LudwigModel and determines how data is processed:
- **Local Backend**: Processes data in-memory on a single machine
- **Ray Backend**: Distributes processing across a Ray cluster
- **Dask Backend**: Uses Dask for distributed processing

### Data Caching

To avoid reprocessing data, Ludwig provides caching mechanisms:

```mermaid
graph TD
    InputData["Input Data"] --> DatasetCache["DatasetCache"]
    DatasetCache --> CheckCache{"Cached?"}
    CheckCache -->|"Yes"| LoadCache["cache.load()"]
    CheckCache -->|"No"| ProcessData["Process Data"]
    ProcessData --> SaveCache["cache.save()"]
    LoadCache --> ReturnData["Return Data"]
    SaveCache --> ReturnData
```

Sources: [ludwig/data/cache/manager.py](ludwig/data/cache/manager.py)

Ludwig automatically caches processed datasets to avoid repeating computationally expensive preprocessing steps. This is particularly useful when:
- Iterating on model architecture without changing data
- Running multiple experiments with the same data
- Resuming training from a checkpoint

### Data Sampling

Ludwig provides options for sampling data during preprocessing:

- **sample_ratio**: Sample a fraction of the dataset (e.g., 0.5 for 50%)
- **sample_size**: Sample a fixed number of examples (e.g., 1000)

Sources: [tests/integration_tests/test_preprocessing.py:60-264](tests/integration_tests/test_preprocessing.py:60-264)

These options are useful for quick experimentation or when working with very large datasets.

## Integration with Ludwig API

The Data Processing System is deeply integrated with the Ludwig API:

```mermaid
graph TD
    LudwigModel["LudwigModel"] --> Preprocess["preprocess()"]
    Preprocess --> PreprocessForTraining["preprocess_for_training()"]
    LudwigModel --> Train["train()"]
    Train --> Preprocess
    LudwigModel --> Predict["predict()"]
    Predict --> PreprocessForPrediction["preprocess_for_prediction()"]
    LudwigModel --> Evaluate["evaluate()"]
    Evaluate --> PreprocessForPrediction
```

Sources: [tests/integration_tests/test_api.py:174-151](tests/integration_tests/test_api.py:174-151)

Users can access the preprocessing functionality directly through the `preprocess()` method of the `LudwigModel` class, or it can be automatically invoked as part of the `train()`, `predict()`, or `evaluate()` methods.

## Configuration Options

The data processing system can be configured in the `preprocessing` section of the Ludwig configuration:

```yaml
preprocessing:
  split:
    type: random  # or fixed, stratified, kfold
    split_probabilities: [0.7, 0.1, 0.2]  # For random split
    column: split_column_name  # For fixed split
  sample_ratio: 0.5  # Use only 50% of the data
  sample_size: 1000  # Use only 1000 examples
```

These options allow precise control over how data is processed, split, and sampled for model training and evaluation.

---

# Page: Data Format Preprocessors

# Data Format Preprocessors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/data/preprocessing.py](ludwig/data/preprocessing.py)
- [ludwig/schema/encoders/text/__init__.py](ludwig/schema/encoders/text/__init__.py)
- [ludwig/schema/encoders/text/hf_model_params.py](ludwig/schema/encoders/text/hf_model_params.py)
- [ludwig/utils/data_utils.py](ludwig/utils/data_utils.py)
- [tests/integration_tests/test_api.py](tests/integration_tests/test_api.py)
- [tests/integration_tests/test_experiment.py](tests/integration_tests/test_experiment.py)
- [tests/integration_tests/test_preprocessing.py](tests/integration_tests/test_preprocessing.py)
- [tests/integration_tests/utils.py](tests/integration_tests/utils.py)
- [tests/ludwig/utils/test_data_utils.py](tests/ludwig/utils/test_data_utils.py)
- [tests/ludwig/utils/test_server_utils.py](tests/ludwig/utils/test_server_utils.py)

</details>



This document details Ludwig's data format preprocessors, which are components responsible for handling different input data formats and converting them into a standardized form that can be processed by Ludwig's feature processing system. These preprocessors handle file loading, format detection, and initial data processing to ensure compatibility with Ludwig's deeper processing pipeline.

For information about how the dataset is processed after it's loaded and standardized, see [Dataset and Batch Processing](#3.2).

## Architecture Overview

The Data Format Preprocessors in Ludwig are built around a common interface defined in the `DataFormatPreprocessor` abstract base class. This class establishes the contract that all format-specific preprocessors must implement, ensuring consistency across different data formats.

```mermaid
classDiagram
    class DataFormatPreprocessor {
        +preprocess_for_training()*
        +preprocess_for_prediction()*
        +prepare_processed_data()*
    }
    
    DataFormatPreprocessor <|-- DictPreprocessor
    DataFormatPreprocessor <|-- DataFramePreprocessor
    DataFormatPreprocessor <|-- CSVPreprocessor
    DataFormatPreprocessor <|-- TSVPreprocessor
    DataFormatPreprocessor <|-- JSONPreprocessor
    DataFormatPreprocessor <|-- JSONLPreprocessor
    DataFormatPreprocessor <|-- ExcelPreprocessor
    DataFormatPreprocessor <|-- ParquetPreprocessor
    DataFormatPreprocessor <|-- PicklePreprocessor
    DataFormatPreprocessor <|-- FatherPreprocessor
    DataFormatPreprocessor <|-- FWFPreprocessor
    DataFormatPreprocessor <|-- HTMLPreprocessor
    DataFormatPreprocessor <|-- ORCPreprocessor
    DataFormatPreprocessor <|-- SASPreprocessor
    DataFormatPreprocessor <|-- SPSSPreprocessor
    DataFormatPreprocessor <|-- StataPreprocessor
    DataFormatPreprocessor <|-- HDF5Preprocessor
```

Sources: [ludwig/data/preprocessing.py:129-169]()

### Core Interface Methods

Each data format preprocessor implements three key methods defined by the abstract base class:

1. **preprocess_for_training**: Processes data for model training, handling training/validation/test splits.
2. **preprocess_for_prediction**: Processes data specifically for making predictions with a trained model.
3. **prepare_processed_data**: Prepares the preprocessed data to be used by Ludwig models.

## Data Format Detection and Registry

To support automatic detection of data formats, Ludwig uses a registry that maps data formats to their respective preprocessors:

```mermaid
graph TD
    User((User)) -->|"Input Data (Any Format)"| FormatDetection["Format Detection"]
    FormatDetection -->|"Detect Format"| Registry["Preprocessor Registry"]
    Registry -->|"Select Appropriate Preprocessor"| Preprocessor["Format-Specific Preprocessor"]
    Preprocessor -->|"Preprocess Data"| ProcessedData["Standardized Data Format"]
    ProcessedData --> FeatureProcessing["Feature Processing Pipeline"]
```

The data format detection and preprocessing registry is defined in `ludwig/data/preprocessing.py`, which maps various format strings and types to their appropriate preprocessor classes.

Sources: [ludwig/data/preprocessing.py:1124-1128]()

## Supported Data Formats

Ludwig supports a wide range of data formats through its preprocessor system:

| Format | Description | Preprocessor Class | Reader Function |
|--------|-------------|-------------------|----------------|
| Dict | Python dictionary | DictPreprocessor | N/A |
| DataFrame | Pandas/Dask DataFrame | DataFramePreprocessor | N/A |
| CSV | Comma-Separated Values | CSVPreprocessor | read_csv |
| TSV | Tab-Separated Values | TSVPreprocessor | read_tsv |
| JSON | JavaScript Object Notation | JSONPreprocessor | read_json |
| JSONL | JSON Lines | JSONLPreprocessor | read_jsonl |
| Excel | Microsoft Excel files | ExcelPreprocessor | read_excel |
| Parquet | Apache Parquet | ParquetPreprocessor | read_parquet |
| Pickle | Python Pickle | PicklePreprocessor | read_pickle |
| Feather | Apache Arrow Feather | FatherPreprocessor | read_feather |
| FWF | Fixed-Width Format | FWFPreprocessor | read_fwf |
| HTML | HTML tables | HTMLPreprocessor | read_html |
| ORC | Optimized Row Columnar | ORCPreprocessor | read_orc |
| SAS | Statistical Analysis System | SASPreprocessor | read_sas |
| SPSS | Statistical Package for Social Sciences | SPSSPreprocessor | read_spss |
| Stata | Stata statistical files | StataPreprocessor | read_stata |
| HDF5 | Hierarchical Data Format | HDF5Preprocessor | read_hdf5 |

Sources: [ludwig/utils/data_utils.py:73-108](), [ludwig/data/preprocessing.py:172-1123]()

## Reader Functions

The data format preprocessors rely on specialized reader functions to load data from various file formats. These functions are defined in `ludwig/utils/data_utils.py` and typically follow this pattern:

```python
@DeveloperAPI
@spread
def read_X(data_fp, df_lib, **kwargs):
    # Format-specific implementation
    # Returns a DataFrame (Pandas or Dask)
```

The `@spread` decorator is used to distribute data loading across workers when using Ray as a backend, improving performance for large datasets.

Sources: [ludwig/utils/data_utils.py:151-158](), [ludwig/utils/data_utils.py:212-365]()

## Processing Workflow

The following diagram illustrates the general workflow for data preprocessing in Ludwig:

```mermaid
flowchart TD
    Start["Input Data"] --> FormatDetection["Format Detection\nfigure_data_format()"]
    FormatDetection --> GetPreprocessor["Get Preprocessor from Registry"]
    
    subgraph "Training Pipeline"
        GetPreprocessor --> TrainingBranch["preprocess_for_training()"]
        TrainingBranch --> ReadTrainingData["Read Data with format-specific reader"]
        ReadTrainingData --> BuildTrainingDataset["build_dataset()"]
        BuildTrainingDataset --> SplitData["Split into Train/Validation/Test"]
        SplitData --> ProcessFeatures["Process Features"]
    end
    
    subgraph "Prediction Pipeline"
        GetPreprocessor --> PredictionBranch["preprocess_for_prediction()"]
        PredictionBranch --> ReadPredictionData["Read Data with format-specific reader"]
        ReadPredictionData --> BuildPredictionDataset["build_dataset(mode='prediction')"]
        BuildPredictionDataset --> ProcessFeatures
    end
    
    ProcessFeatures --> Return["Return processed dataset & metadata"]
```

Sources: [ludwig/data/preprocessing.py:172-330](), [ludwig/data/preprocessing.py:389-439]()

### Implementation Pattern

Most format-specific preprocessors follow a similar implementation pattern. For example, the `CSVPreprocessor` implementation:

```python
class CSVPreprocessor(DataFormatPreprocessor):
    @staticmethod
    def preprocess_for_training(
        config, features, dataset=None, training_set=None, validation_set=None, test_set=None,
        training_set_metadata=None, skip_save_processed_input=False,
        preprocessing_params=default_training_preprocessing_parameters,
        backend=LOCAL_BACKEND, random_seed=default_random_seed, callbacks=None,
    ):
        return _preprocess_file_for_training(
            config, features, dataset, training_set, validation_set, test_set,
            read_fn=read_csv, training_set_metadata=training_set_metadata,
            skip_save_processed_input=skip_save_processed_input,
            preprocessing_params=preprocessing_params, backend=backend,
            random_seed=random_seed, callbacks=callbacks,
        )

    @staticmethod
    def preprocess_for_prediction(
        config, dataset, features, preprocessing_params, training_set_metadata, backend, callbacks
    ):
        dataset_df = read_csv(dataset, df_lib=backend.df_engine.df_lib)
        training_set_metadata[SRC] = dataset
        dataset, training_set_metadata = build_dataset(
            config, dataset_df, features, preprocessing_params, mode="prediction",
            metadata=training_set_metadata, backend=backend, callbacks=callbacks,
        )
        return dataset, training_set_metadata, None
```

Sources: [ludwig/data/preprocessing.py:289-337]()

## Specialized Preprocessing Features

### In-Memory Processing

Some preprocessors support an `in_memory` flag which determines whether data is processed in memory or on disk. This is particularly important for large datasets or features like images and audio:

```python
num_overrides = override_in_memory_flag(features, True)
if num_overrides > 0:
    logger.warning("Using in_memory = False is not supported with {} data format.".format("dict"))
```

Sources: [ludwig/data/preprocessing.py:188-190](), [ludwig/data/preprocessing.py:249-250]()

### Sample Ratio and Size

Ludwig supports sampling datasets during preprocessing through `sample_ratio` and `sample_size` parameters, which can be useful for working with very large datasets:

```python
@pytest.mark.parametrize(
    "backend",
    [
        pytest.param("local", id="local"),
        pytest.param("ray", id="ray", marks=pytest.mark.distributed),
    ],
)
def test_sample_ratio(backend, tmpdir, ray_cluster_2cpu):
    num_examples = 100
    sample_ratio = 0.25
    # ...
    config = {
        INPUT_FEATURES: input_features,
        OUTPUT_FEATURES: output_features,
        TRAINER: {
            EPOCHS: 2,
        },
        PREPROCESSING: {"sample_ratio": sample_ratio},
    }
```

Sources: [tests/integration_tests/test_preprocessing.py:67-106]()

## Integration with Ludwig's Pipeline

The Data Format Preprocessors are an integral part of Ludwig's data processing pipeline, serving as the entry point for all data into the system:

```mermaid
graph TD
    subgraph "Data Processing Pipeline"
        RawData["Raw Data"] --> FormatDetection["Format Detection"]
        FormatDetection --> Preprocessor["Format-Specific Preprocessor"]
        Preprocessor --> StandardizedData["Standardized DataFrame"]
        StandardizedData --> BuildDataset["build_dataset()"]
        BuildDataset --> Dataset["Dataset Object"]
        Dataset --> FeaturePreprocessing["Feature-Specific Processing"]
        FeaturePreprocessing --> EncodersDecoders["Encoders & Decoders"]
        EncodersDecoders --> ModelTraining["Model Training"]
    end
```

The preprocessors convert any supported input format into a standardized DataFrame representation, which is then passed to `build_dataset()` to create a proper dataset object that can be used by Ludwig's feature processing pipeline.

Sources: [ludwig/data/preprocessing.py:202-214](), [ludwig/data/preprocessing.py:426-439]()

## Summary

Ludwig's Data Format Preprocessors provide a flexible framework for handling a wide variety of input data formats. By using a common interface and a format detection system, they allow users to work with their data in its native format without manual conversion. This system:

1. Detects the format of input data
2. Selects the appropriate preprocessor
3. Reads and standardizes the data
4. Builds a dataset object for further processing
5. Handles both training and prediction workflows

This architecture makes Ludwig adaptable to various data sources while maintaining consistency in the data processing pipeline.

---

# Page: Dataset and Batch Processing

# Dataset and Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [ludwig/backend/ray.py](ludwig/backend/ray.py)
- [ludwig/data/dataframe/base.py](ludwig/data/dataframe/base.py)
- [ludwig/data/dataframe/dask.py](ludwig/data/dataframe/dask.py)
- [ludwig/data/dataframe/modin.py](ludwig/data/dataframe/modin.py)
- [ludwig/data/dataframe/pandas.py](ludwig/data/dataframe/pandas.py)
- [ludwig/data/dataset/ray.py](ludwig/data/dataset/ray.py)
- [ludwig/data/preprocessing.py](ludwig/data/preprocessing.py)
- [ludwig/schema/encoders/text/__init__.py](ludwig/schema/encoders/text/__init__.py)
- [ludwig/schema/encoders/text/hf_model_params.py](ludwig/schema/encoders/text/hf_model_params.py)
- [ludwig/utils/data_utils.py](ludwig/utils/data_utils.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration_tests/test_api.py](tests/integration_tests/test_api.py)
- [tests/integration_tests/test_experiment.py](tests/integration_tests/test_experiment.py)
- [tests/integration_tests/test_preprocessing.py](tests/integration_tests/test_preprocessing.py)
- [tests/integration_tests/test_ray.py](tests/integration_tests/test_ray.py)
- [tests/integration_tests/test_sequence_decoders.py](tests/integration_tests/test_sequence_decoders.py)
- [tests/integration_tests/utils.py](tests/integration_tests/utils.py)
- [tests/ludwig/utils/test_data_utils.py](tests/ludwig/utils/test_data_utils.py)
- [tests/ludwig/utils/test_server_utils.py](tests/ludwig/utils/test_server_utils.py)

</details>



This page covers how Ludwig handles datasets and batch processing internally. It explains the core dataset abstractions, data format support, batching mechanisms, and how these components integrate with Ludwig's training and prediction pipelines. For information about data preprocessing in general, see [Data Processing System](#3).

## Dataset Abstractions and Architecture

Ludwig features a flexible dataset architecture designed to handle both local and distributed processing needs. It provides a uniform interface for working with various data formats while accommodating different backend technologies (pandas, Dask, Ray, etc.).

```mermaid
classDiagram
    class Dataset {
        <<interface>>
        +to_df()
        +initialize_batcher()
        +size
        +processed_data_fp
    }
    
    Dataset <|-- RayDataset
    Dataset <|-- PandasDataset
    
    class RayDataset {
        -ds: ray.data.Dataset
        -features
        -training_set_metadata
        -df_engine
        +initialize_batcher()
        +to_df()
        +filter_features()
        +repartition()
    }
    
    class PandasDataset {
        -data
        -features
        -training_set_metadata
        +initialize_batcher()
        +to_df()
        +filter_features()
    }
    
    class RayDatasetShard {
        -dataset_shard
        -features
        -training_set_metadata
        +initialize_batcher()
        +to_df()
    }
    
    Dataset <|-- RayDatasetShard
    
    class DatasetManager {
        <<interface>>
        +create()
        +save()
        +can_cache()
        +data_format
    }
    
    DatasetManager <|-- RayDatasetManager
    DatasetManager <|-- PandasDatasetManager
    
    RayDatasetManager --> RayDataset: creates
    PandasDatasetManager --> PandasDataset: creates
```

Sources: [ludwig/data/dataset/ray.py:76-195](ludwig/data/dataset/ray.py), [ludwig/data/dataset/ray.py:196-227](ludwig/data/dataset/ray.py)

### Dataset Interface

The Dataset interface provides a standard way for Ludwig to interact with data, regardless of its underlying implementation. Key aspects include:

- **Dataset creation**: Converting raw data into processed datasets
- **Batch initialization**: Preparing data for batched training
- **Feature filtering**: Selecting specific features for processing
- **Format conversion**: Converting between different data representations

The dataset object serves as the primary container for training, validation, and test data after preprocessing. It encapsulates both the data itself and metadata about the features.

### DataFrameEngine Abstraction

Ludwig uses a `DataFrameEngine` abstraction to provide a consistent interface across different DataFrame libraries:

```mermaid
classDiagram
    class DataFrameEngine {
        <<abstract>>
        +df_like()
        +parallelize()
        +persist()
        +compute()
        +from_pandas()
        +map_objects()
        +map_partitions()
        +split()
        +to_parquet()
        +to_ray_dataset()
        +array_lib
        +df_lib
    }
    
    DataFrameEngine <|-- PandasEngine
    DataFrameEngine <|-- DaskEngine
    DataFrameEngine <|-- ModinEngine
    
    class PandasEngine {
        +df_lib = pd
        +array_lib = np
        +partitioned = false
    }
    
    class DaskEngine {
        -_parallelism
        -_persist
        +df_lib = dd
        +array_lib = da
        +partitioned = true
        +set_parallelism()
    }
    
    class ModinEngine {
        +df_lib = modin.pandas
        +array_lib = np
        +partitioned = false
    }
    
    Backend --> DataFrameEngine: uses
    RayBackend --> DaskEngine: typically uses
    RayDataset --> DataFrameEngine: uses for data processing
```

Sources: [ludwig/data/dataframe/base.py:22-101](ludwig/data/dataframe/base.py), [ludwig/data/dataframe/pandas.py:27-108](ludwig/data/dataframe/pandas.py), [ludwig/data/dataframe/dask.py:73-238](ludwig/data/dataframe/dask.py), [ludwig/data/dataframe/modin.py:28-135](ludwig/data/dataframe/modin.py)

Each implementation provides optimized methods for its particular dataframe library:

- **PandasEngine**: Uses standard pandas for local processing
- **DaskEngine**: Uses Dask for distributed processing with lazy evaluation
- **ModinEngine**: Uses Modin for parallelized pandas-like operations

The backend selected (local vs. distributed) determines which engine is used for dataset operations.

## Data Format Support

Ludwig supports a wide range of data formats through format-specific preprocessors, which provide consistent methods for handling different data types.

```mermaid
graph TD
    RawData["Raw Data Input"] --> FormatDetection["Format Detection"]
    FormatDetection --> Preprocessor["Format-Specific Preprocessor"]
    
    Preprocessor --> |"build_dataset()"| ProcessedDataset["Processed Dataset"]
    
    ProcessedDataset --> Training["Training"]
    ProcessedDataset --> Prediction["Prediction"]
    ProcessedDataset --> Evaluation["Evaluation"]
    
    subgraph "Format Preprocessors"
        direction TB
        CSV["CSVPreprocessor"] 
        JSON["JSONPreprocessor"]
        Parquet["ParquetPreprocessor"]
        HDF5["HDF5Preprocessor"]
        DataFrame["DataFramePreprocessor"]
        Dict["DictPreprocessor"]
        More["...and more"]
    end
    
    Preprocessor --- CSV
    Preprocessor --- JSON
    Preprocessor --- Parquet
    Preprocessor --- HDF5
    Preprocessor --- DataFrame
    Preprocessor --- Dict
    Preprocessor --- More
```

Sources: [ludwig/data/preprocessing.py:129-1033](ludwig/data/preprocessing.py), [ludwig/utils/data_utils.py:73-127](ludwig/utils/data_utils.py)

### Format Detection and Readers

Ludwig automatically detects the format of input data based on the file extension or data type. Each format has a specialized reader function that handles loading the data into a DataFrame:

| Format | Extensions/Types | Reader Function |
|--------|-----------------|----------------|
| CSV | `.csv` | `read_csv()` |
| TSV | `.tsv` | `read_tsv()` |
| JSON | `.json` | `read_json()` |
| JSONL | `.jsonl` | `read_jsonl()` |
| Parquet | `.parquet` | `read_parquet()` |
| HDF5 | `.h5`, `.hdf5` | `read_hdf5()` |
| DataFrame | `pd.DataFrame`, `dd.DataFrame` | Direct use |
| Dictionary | `dict` | Conversion to DataFrame |
| Excel | `.xls`, `.xlsx` | `read_excel()` |
| Feather | `.feather` | `read_feather()` |
| And many more... | | |

Sources: [ludwig/utils/data_utils.py:173-390](ludwig/utils/data_utils.py), [ludwig/data/preprocessing.py:1124-1196](ludwig/data/preprocessing.py)

### Format-Specific Preprocessors

Each data format has a dedicated preprocessor that implements:

- `preprocess_for_training()`: Prepares data for the training process
- `preprocess_for_prediction()`: Prepares data for making predictions
- `prepare_processed_data()`: Handles cached processed data

These preprocessors handle format-specific quirks while providing a uniform interface for the rest of the Ludwig framework.

## Batch Processing Workflow

Batch processing is a critical component of Ludwig's training and prediction pipeline. It transforms processed datasets into training batches that can be efficiently processed by models.

```mermaid
sequenceDiagram
    participant Dataset as Dataset
    participant Batcher as Batcher
    participant Model as Model
    participant Trainer as Trainer
    
    Note over Dataset,Batcher: Batch Initialization
    Dataset->>Batcher: initialize_batcher(batch_size, should_shuffle, ...)
    
    loop Training Loop
        Trainer->>Batcher: next_batch()
        Note over Batcher: Creates batch from dataset
        alt If distributed
            Batcher->>Dataset: Next dataset from pipeline
            Dataset-->>Batcher: Dataset shard
            Batcher->>Batcher: Sample according to batch size
        else If local
            Batcher->>Batcher: Sample according to batch size
        end
        Batcher-->>Trainer: Batch dict with inputs & outputs
        Trainer->>Model: Forward pass with batch
        Model-->>Trainer: Loss and predictions
        Trainer->>Model: Backward pass & optimization
    end
```

Sources: [ludwig/data/dataset/ray.py:133-151](ludwig/data/dataset/ray.py), [ludwig/data/dataset/ray.py:234-287](ludwig/data/dataset/ray.py), [ludwig/backend/ray.py:168-235](ludwig/backend/ray.py)

### RayDatasetBatcher

The `RayDatasetBatcher` is a key component for distributed batch processing. It:

1. Manages iterating through dataset pipelines
2. Creates batches of the specified size
3. Handles data shuffling if requested
4. Supports optional data augmentation
5. Provides stateful iteration over the dataset

For distributed training with Ray, the batching mechanism ensures efficient data loading across workers by:
- Using dataset pipelines to stream data 
- Windowing to control memory usage
- Enabling parallel preprocessing

Sources: [ludwig/data/dataset/ray.py:290-362](ludwig/data/dataset/ray.py)

### Batch Size Tuning

Ludwig can automatically tune batch sizes to find optimal performance:

```mermaid
graph TD
    BSTuning["Batch Size Tuning"] --> Evaluator["BatchSizeEvaluator"]
    Evaluator --> InitSize["Calculate initial batch size"]
    InitSize --> TryLarger["Try larger batch size"]
    InitSize --> TrySmaller["Try smaller batch size"]
    
    TryLarger --> CheckOOM["Check for OOM errors"]
    TrySmaller --> Performance["Measure samples/sec"]
    
    CheckOOM -->|No OOM| Performance
    CheckOOM -->|OOM| ReduceSize["Reduce batch size"]
    
    Performance --> UpdateBest["Update best batch size"]
    ReduceSize --> UpdateBest
    
    UpdateBest --> Continue["Continue until search converged"]
    Continue --> FinalBatch["Return best batch size"]
```

Sources: [ludwig/backend/ray.py:244-289](ludwig/backend/ray.py), [ludwig/trainers/trainer.py](ludwig/trainers/trainer.py)

The batch size tuner:
- Starts with an initial batch size estimate based on dataset size
- Tries increasing batch sizes to improve throughput
- Handles out-of-memory errors by reducing batch size
- Measures performance in samples per second
- Returns the batch size with optimal throughput

## Distributed Dataset Processing with Ray

For large-scale datasets, Ludwig provides distributed processing capabilities through Ray, which enables efficient parallel data loading and preprocessing.

```mermaid
graph TD
    Dataset["Dataset"] --> RayBackend["Ray Backend"]
    RayBackend --> DFEngine["DaskEngine"]
    
    DFEngine --> RayDataset["RayDataset"]
    DFEngine --> |"parallelize processing"| Partitioning
    
    Partitioning --> |"repartition()"| NumBlocks["Partition by num_blocks"]
    Partitioning --> |"auto window"| Memory["Window by memory size"]
    
    RayDataset --> RayDatasetShard["RayDatasetShard"]
    RayDatasetShard --> |"remote workers"| TrainingWorkers["Training Workers"]
    
    RayDataset --> |"initialize_batcher()"| RayDatasetBatcher["RayDatasetBatcher"]
    RayDatasetBatcher --> TrainingWorkers
    
    subgraph "Ray Distributed Processing"
        TrainingWorkers
        RayDatasetBatcher
    end
```

Sources: [ludwig/data/dataset/ray.py:76-228](ludwig/data/dataset/ray.py), [ludwig/backend/ray.py:52-198](ludwig/backend/ray.py)

### Key Ray Dataset Features

The `RayDataset` class provides several important capabilities:

1. **Windowed Processing**: Prevents out-of-memory errors for large datasets
   - Automatically detects when a dataset is too large for available memory
   - Enables windowed shuffling to process data in manageable chunks

2. **Repartitioning**: Optimizes data distribution across workers
   - Ensures balanced data distribution
   - Particularly important for image and audio data

3. **Dataset Sharding**: Distributes data among workers
   - Each worker processes a shard of the dataset
   - Maintains feature and metadata consistency across shards

Sources: [ludwig/data/dataset/ray.py:85-127](ludwig/data/dataset/ray.py), [ludwig/data/dataset/ray.py:186-195](ludwig/data/dataset/ray.py)

## Integration with Ludwig Pipeline

Dataset and batch processing form a critical part of Ludwig's overall training and prediction pipeline.

```mermaid
graph TD
    Input[("Input Data\n(CSV, JSON, etc.)")] --> Preprocess["Preprocessing"]
    Preprocess --> DS["Dataset Creation"]
    DS --> Split["Dataset Splitting"]
    Split --> |"Training Set"| Train["Training"]
    Split --> |"Validation Set"| Val["Validation"]
    Split --> |"Test Set"| Test["Test"]
    
    Train --> Batching["Batch Processing"]
    Batching --> ModelTrain["Model Training"]
    Val --> ModelVal["Model Validation"]
    Test --> ModelTest["Model Evaluation"]
    
    subgraph "Dataset and Batch Processing"
        DS
        Split
        Batching
    end
```

Sources: [ludwig/data/preprocessing.py:1-1033](ludwig/data/preprocessing.py), [tests/integration_tests/test_preprocessing.py:60-209](tests/integration_tests/test_preprocessing.py)

### Preprocessing to Dataset Flow

1. **Format Detection**: Ludwig identifies the input data format
2. **Format-Specific Preprocessing**: The appropriate preprocessor handles the data
3. **Dataset Creation**: A dataset object is created with the processed data
4. **Dataset Splitting**: For training, data is split into training/validation/test sets
5. **Batch Initialization**: Batchers are created for efficient data iteration

This pipeline ensures efficient data processing regardless of the input format and makes effective use of available computing resources, whether local or distributed.

Sources: [ludwig/data/preprocessing.py:132-195](ludwig/data/preprocessing.py), [tests/integration_tests/test_api.py:153-175](tests/integration_tests/test_api.py)

## Advanced Dataset Configurations

Ludwig provides several configuration options to customize dataset processing:

### Sample Ratio and Sample Size

You can configure preprocessing to use only a subset of your data:

```python
# In Ludwig configuration
config = {
    "preprocessing": {
        "sample_ratio": 0.3,  # Use 30% of the data
        # OR
        "sample_size": 1000,  # Use exactly 1000 examples
    }
}
```

This is useful for quick experimentation or when working with very large datasets.

Sources: [tests/integration_tests/test_preprocessing.py:60-162](tests/integration_tests/test_preprocessing.py)

### Fixed Split Configuration

You can specify how data should be split using the `split` configuration:

```python
config = {
    "preprocessing": {
        "split": {
            "type": "fixed",  # Use a fixed split with column
            # Other options: "random", "stratify"
        }
    }
}
```

Sources: [tests/integration_tests/test_ray.py:207-214](tests/integration_tests/test_ray.py)

## Summary

Ludwig's dataset and batch processing system provides a flexible and robust foundation for handling a wide variety of data formats and processing needs. Key highlights include:

1. A unified Dataset interface with both local and distributed implementations
2. Comprehensive support for various data formats through specialized preprocessors
3. Efficient batch generation for model training
4. Automatic batch size tuning for optimal performance
5. Distributed processing capabilities through Ray
6. Configurable dataset sampling and splitting options

This architecture enables Ludwig to efficiently process both small datasets on local machines and large datasets in distributed environments, providing a seamless experience across different scales of data and computing resources.

---

# Page: Feature System

# Feature System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/features/bag_feature.py](ludwig/features/bag_feature.py)
- [ludwig/features/base_feature.py](ludwig/features/base_feature.py)
- [ludwig/features/binary_feature.py](ludwig/features/binary_feature.py)
- [ludwig/features/category_feature.py](ludwig/features/category_feature.py)
- [ludwig/features/date_feature.py](ludwig/features/date_feature.py)
- [ludwig/features/h3_feature.py](ludwig/features/h3_feature.py)
- [ludwig/features/sequence_feature.py](ludwig/features/sequence_feature.py)
- [ludwig/features/set_feature.py](ludwig/features/set_feature.py)
- [ludwig/features/text_feature.py](ludwig/features/text_feature.py)
- [ludwig/features/timeseries_feature.py](ludwig/features/timeseries_feature.py)
- [ludwig/features/vector_feature.py](ludwig/features/vector_feature.py)

</details>



The Feature System is a core component of Ludwig that provides a unified framework for processing different types of data (text, images, numerical values, etc.) as both input and output features. It handles data preprocessing, feature transformation, encoding, decoding, and postprocessing throughout the model lifecycle.

For detailed information about specific feature types, see [Text and Sequence Features](#4.1), [Image and Audio Features](#4.2), and [Numeric and Categorical Features](#4.3).

## Architecture Overview

The Feature System is structured around a hierarchy of classes that define common interfaces and type-specific implementations:

```mermaid
classDiagram
    BaseFeatureMixin <|-- SequenceFeatureMixin
    BaseFeatureMixin <|-- BinaryFeatureMixin
    BaseFeatureMixin <|-- TextFeatureMixin
    BaseFeatureMixin <|-- CategoryFeatureMixin
    BaseFeatureMixin <|-- VectorFeatureMixin
    
    BaseFeature <|-- InputFeature
    BaseFeature <|-- OutputFeature
    
    InputFeature <|-- SequenceInputFeature
    InputFeature <|-- BinaryInputFeature
    InputFeature <|-- TextInputFeature
    InputFeature <|-- CategoryInputFeature
    InputFeature <|-- VectorInputFeature
    
    OutputFeature <|-- SequenceOutputFeature
    OutputFeature <|-- BinaryOutputFeature
    OutputFeature <|-- TextOutputFeature
    OutputFeature <|-- CategoryOutputFeature
    OutputFeature <|-- VectorOutputFeature
    
    SequenceFeatureMixin --|> SequenceInputFeature
    SequenceFeatureMixin --|> SequenceOutputFeature
    
    BinaryFeatureMixin --|> BinaryInputFeature
    BinaryFeatureMixin --|> BinaryOutputFeature
    
    TextFeatureMixin --|> TextInputFeature
    TextFeatureMixin --|> TextOutputFeature
    
    CategoryFeatureMixin --|> CategoryInputFeature
    CategoryFeatureMixin --|> CategoryOutputFeature
    
    VectorFeatureMixin --|> VectorInputFeature
    VectorFeatureMixin --|> VectorOutputFeature
    
    class BaseFeatureMixin {
        +type()
        +cast_column()
        +get_feature_meta()
        +add_feature_data()
    }
    
    class BaseFeature {
        +feature_name
        +column
        +proc_column
    }
    
    class InputFeature {
        +initialize_encoder()
        +forward()
        +input_shape
        +output_shape
        +create_preproc_module()
    }
    
    class OutputFeature {
        +initialize_decoder()
        +forward()
        +logits()
        +predictions()
        +train_loss()
        +eval_loss()
        +postprocess_predictions()
        +create_predict_module()
        +create_postproc_module()
    }
```

Sources:
- [ludwig/features/base_feature.py:57-118]()
- [ludwig/features/base_feature.py:145-166]()
- [ludwig/features/base_feature.py:167-202]()
- [ludwig/features/base_feature.py:202-537]()

### Key Components

The Feature System is composed of four main types of classes:

1. **BaseFeatureMixin**: Abstract base class for all feature mixins, providing common preprocessing functionality:
   - `type()`: Returns the feature type identifier (e.g., "text", "binary")
   - `cast_column()`: Casts raw data to appropriate types
   - `get_feature_meta()`: Extracts metadata from data (e.g., vocabularies, statistics)
   - `add_feature_data()`: Processes data into model-ready format

2. **InputFeature**: Base class for all input features, handling encoding:
   - `initialize_encoder()`: Sets up the feature's encoder
   - `forward()`: Encodes preprocessed data for model input
   - `create_preproc_module()`: Creates TorchScript-compatible preprocessing modules

3. **OutputFeature**: Base class for all output features, handling decoding and predictions:
   - `initialize_decoder()`: Sets up the feature's decoder
   - `logits()`: Transforms model outputs into logits
   - `predictions()`: Converts logits to predictions
   - `train_loss()`, `eval_loss()`: Compute losses for training and evaluation
   - `postprocess_predictions()`: Formats predictions for user output
   - `create_predict_module()`, `create_postproc_module()`: Create TorchScript-compatible modules

4. **Feature-Specific Implementations**: Type-specific classes that inherit from both the appropriate mixin and the input/output feature base class.

## Feature Processing Pipeline

The Feature System processes data through a series of stages, from raw input to model-ready tensors and back to human-readable output:

```mermaid
graph TD
    RawData["Raw Data"] --> |"cast_column()"| CastData["Cast Data"]
    CastData --> |"get_feature_meta()"| FeatureMeta["Feature Metadata"]
    FeatureMeta --> |"add_feature_data()"| ProcessedData["Processed Data"]
    
    subgraph "Training"
        ProcessedData --> |"InputFeature.forward()"| EncodedData["Encoded Data"]
        EncodedData --> |"Model"| ModelOutput["Model Output"]
        ModelOutput --> |"OutputFeature.forward()"| DecoderOutput["Decoder Output"]
        DecoderOutput --> |"OutputFeature.logits()"| Logits["Logits"]
        Logits --> |"Loss Computation"| Loss["Loss"]
    end
    
    subgraph "Inference"
        ProcessedData --> |"InputFeature.forward()"| EncodedData2["Encoded Data"]
        EncodedData2 --> |"Model"| ModelOutput2["Model Output"]
        ModelOutput2 --> |"OutputFeature.forward()"| DecoderOutput2["Decoder Output"]
        DecoderOutput2 --> |"OutputFeature.logits()"| Logits2["Logits"]
        Logits2 --> |"OutputFeature.prediction_module"| Predictions["Predictions"]
        Predictions --> |"OutputFeature.postprocess_predictions()"| PostprocessedPredictions["Postprocessed Predictions"]
    end
```

Sources:
- [ludwig/features/base_feature.py:414-435]()
- [ludwig/features/base_feature.py:262-292]()
- [ludwig/features/base_feature.py:357-371]()

### Pipeline Stages

1. **Preprocessing**:
   - Data type casting: Convert raw data to appropriate types
   - Metadata extraction: Build vocabularies, compute statistics
   - Data transformation: Tokenize text, convert categories to indices, etc.

2. **Encoding**:
   - Apply feature-specific encoders (embeddings, projections, etc.)
   - Transform preprocessed data into tensor representations

3. **Model Processing**:
   - Process encoded data through model architecture
   - Generate raw model outputs

4. **Decoding**:
   - Convert model outputs to logits
   - Transform logits to predictions
   - Calculate loss for training

5. **Postprocessing**:
   - Convert numerical predictions to human-readable format
   - Format predictions for output

## Supported Feature Types

Ludwig supports a wide range of feature types for different data modalities:

| Feature Type | Input | Output | Description | Source |
|--------------|:-----:|:------:|-------------|--------|
| Text | ✓ | ✓ | Text data (sentences, paragraphs) | [ludwig/features/text_feature.py]() |
| Binary | ✓ | ✓ | Binary/boolean values | [ludwig/features/binary_feature.py]() |
| Sequence | ✓ | ✓ | Sequences of tokens | [ludwig/features/sequence_feature.py]() |
| Category | ✓ | ✓ | Categorical values | [ludwig/features/category_feature.py]() |
| Vector | ✓ | ✓ | Fixed-size vectors | [ludwig/features/vector_feature.py]() |
| Set | ✓ | ✓ | Sets of tokens (unordered, no duplicates) | [ludwig/features/set_feature.py]() |
| Bag | ✓ | - | Bags of tokens (unordered, with duplicates) | [ludwig/features/bag_feature.py]() |
| Date | ✓ | - | Date/time values | [ludwig/features/date_feature.py]() |
| Timeseries | ✓ | ✓ | Time series data | [ludwig/features/timeseries_feature.py]() |
| H3 | ✓ | - | H3 geospatial indices | [ludwig/features/h3_feature.py]() |

Each feature type implements specific preprocessing, encoding, and decoding logic tailored to its data characteristics.

## TorchScript Support for Deployment

For production deployment, Ludwig provides TorchScript-compatible modules that encapsulate the feature processing logic:

```mermaid
graph TD
    RawInput["Raw Input"] --> PreprocessingModule["Feature Preprocessing Module"]
    PreprocessingModule --> ModelInput["Model Input"]
    ModelInput --> Model["Torchscript Model"]
    Model --> ModelOutput["Model Output"]
    ModelOutput --> PredictionModule["Feature Prediction Module"]
    PredictionModule --> Predictions["Predictions"]
    Predictions --> PostprocessingModule["Feature Postprocessing Module"]
    PostprocessingModule --> FormattedOutput["Formatted Output"]
```

Sources:
- [ludwig/features/sequence_feature.py:61-141]()
- [ludwig/features/binary_feature.py:47-68]()
- [ludwig/features/binary_feature.py:95-114]()
- [ludwig/features/binary_feature.py:71-92]()

### TorchScript Modules

1. **Preprocessing Modules** (e.g., `_SequencePreprocessing`, `_BinaryPreprocessing`):
   - Convert raw input data to tensor format
   - Implement feature-specific preprocessing logic
   - Created via `create_preproc_module()`

2. **Prediction Modules** (e.g., `_SequencePredict`, `_BinaryPredict`):
   - Convert model output logits to predictions
   - Implement feature-specific prediction logic
   - Created via `create_predict_module()`

3. **Postprocessing Modules** (e.g., `_SequencePostprocessing`, `_BinaryPostprocessing`):
   - Format predictions for human-readable output
   - Implement feature-specific formatting logic
   - Created via `create_postproc_module()`

## Example Feature Implementation: Binary Feature

The Binary Feature implementation demonstrates how the Feature System works in practice:

```mermaid
classDiagram
    BaseFeatureMixin <|-- BinaryFeatureMixin
    InputFeature <|-- BinaryInputFeature
    OutputFeature <|-- BinaryOutputFeature
    BinaryFeatureMixin --|> BinaryInputFeature
    BinaryFeatureMixin --|> BinaryOutputFeature
    
    class BinaryFeatureMixin {
        +type(): BINARY
        +cast_column()
        +get_feature_meta()
        +add_feature_data()
    }
    
    class BinaryInputFeature {
        +forward()
        +input_shape
        +output_shape
        +create_preproc_module()
    }
    
    class BinaryOutputFeature {
        +logits()
        +predictions()
        +create_predict_module()
        +postprocess_predictions()
        +threshold
    }
    
    class _BinaryPreprocessing {
        +forward()
    }
    
    class _BinaryPredict {
        +forward()
        +threshold
    }
    
    class _BinaryPostprocessing {
        +forward()
    }
    
    BinaryInputFeature --> _BinaryPreprocessing: creates
    BinaryOutputFeature --> _BinaryPredict: creates
    BinaryOutputFeature --> _BinaryPostprocessing: creates
```

Sources:
- [ludwig/features/binary_feature.py:117-142]()
- [ludwig/features/binary_feature.py:205-261]()
- [ludwig/features/binary_feature.py:264-398]()
- [ludwig/features/binary_feature.py:47-68]()
- [ludwig/features/binary_feature.py:95-114]()
- [ludwig/features/binary_feature.py:71-92]()

### BinaryFeatureMixin

The `BinaryFeatureMixin` implements binary-specific preprocessing:
- `cast_column()`: Converts values to boolean
- `get_feature_meta()`: Extracts mappings between string representations and boolean values
- `add_feature_data()`: Converts data to boolean values

### BinaryInputFeature

The `BinaryInputFeature` handles encoding of binary data:
- `forward()`: Passes binary values through an encoder
- `create_preproc_module()`: Creates a `_BinaryPreprocessing` module for TorchScript

### BinaryOutputFeature

The `BinaryOutputFeature` handles decoding and prediction:
- `logits()`: Converts hidden states to binary logits
- `predictions()`: Applies a threshold to logits to get binary predictions
- `postprocess_predictions()`: Formats binary predictions as True/False or custom labels
- `create_predict_module()`: Creates a `_BinaryPredict` module for TorchScript
- `create_postproc_module()`: Creates a `_BinaryPostprocessing` module for TorchScript

## Extending the Feature System

To add a new feature type to Ludwig, you need to:

1. Create a new feature mixin class that inherits from `BaseFeatureMixin`
2. Implement the required methods: `type()`, `cast_column()`, `get_feature_meta()`, and `add_feature_data()`
3. Create input and/or output feature classes that inherit from both the mixin and `InputFeature`/`OutputFeature`
4. Implement TorchScript-compatible preprocessing, prediction, and postprocessing modules

The modular design of the Feature System makes it straightforward to add support for new data types while leveraging the existing infrastructure.

---

# Page: Text and Sequence Features

# Text and Sequence Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest_slow.yml](.github/workflows/pytest_slow.yml)
- [ludwig/encoders/text_encoders.py](ludwig/encoders/text_encoders.py)
- [ludwig/features/bag_feature.py](ludwig/features/bag_feature.py)
- [ludwig/features/base_feature.py](ludwig/features/base_feature.py)
- [ludwig/features/binary_feature.py](ludwig/features/binary_feature.py)
- [ludwig/features/category_feature.py](ludwig/features/category_feature.py)
- [ludwig/features/date_feature.py](ludwig/features/date_feature.py)
- [ludwig/features/h3_feature.py](ludwig/features/h3_feature.py)
- [ludwig/features/number_feature.py](ludwig/features/number_feature.py)
- [ludwig/features/sequence_feature.py](ludwig/features/sequence_feature.py)
- [ludwig/features/set_feature.py](ludwig/features/set_feature.py)
- [ludwig/features/text_feature.py](ludwig/features/text_feature.py)
- [ludwig/features/timeseries_feature.py](ludwig/features/timeseries_feature.py)
- [ludwig/features/vector_feature.py](ludwig/features/vector_feature.py)
- [ludwig/models/inference.py](ludwig/models/inference.py)
- [ludwig/schema/encoders/text_encoders.py](ludwig/schema/encoders/text_encoders.py)
- [ludwig/utils/hf_utils.py](ludwig/utils/hf_utils.py)
- [ludwig/utils/nlp_utils.py](ludwig/utils/nlp_utils.py)
- [ludwig/utils/strings_utils.py](ludwig/utils/strings_utils.py)
- [ludwig/utils/tokenizers.py](ludwig/utils/tokenizers.py)
- [tests/integration_tests/test_torchscript.py](tests/integration_tests/test_torchscript.py)
- [tests/ludwig/encoders/test_llm_encoders.py](tests/ludwig/encoders/test_llm_encoders.py)
- [tests/ludwig/encoders/test_text_encoders.py](tests/ludwig/encoders/test_text_encoders.py)
- [tests/ludwig/features/test_sequence_features.py](tests/ludwig/features/test_sequence_features.py)
- [tests/ludwig/utils/test_hf_utils.py](tests/ludwig/utils/test_hf_utils.py)
- [tests/ludwig/utils/test_normalization.py](tests/ludwig/utils/test_normalization.py)
- [tests/ludwig/utils/test_strings_utils.py](tests/ludwig/utils/test_strings_utils.py)
- [tests/ludwig/utils/test_tokenizers.py](tests/ludwig/utils/test_tokenizers.py)

</details>



This document provides a comprehensive overview of text and sequence features in Ludwig, which are fundamental for handling natural language processing (NLP) tasks and sequential data. Text features are a specialized type of sequence feature, sharing many implementation details while providing additional text-specific functionality. For information about other feature types like binary, number, and categorical features, see the respective pages in the [Feature System](#4).

## Relationship Between Text and Sequence Features

Text and sequence features are closely related in Ludwig, with text features inheriting from sequence features while adding text-specific functionality.

```mermaid
classDiagram
    BaseFeatureMixin <|-- SequenceFeatureMixin
    BaseFeatureMixin <|-- TextFeatureMixin
    SequenceInputFeature <|-- TextInputFeature
    SequenceOutputFeature <|-- TextOutputFeature
    
    class BaseFeatureMixin {
        +type()
        +cast_column()
        +get_feature_meta()
        +add_feature_data()
    }
    
    class SequenceFeatureMixin {
        +type(): SEQUENCE
        +cast_column()
        +get_feature_meta()
        +feature_data()
        +add_feature_data()
    }
    
    class TextFeatureMixin {
        +type(): TEXT
        +cast_column()
        +get_feature_meta()
        +feature_data()
        +add_feature_data()
    }
    
    class SequenceInputFeature {
        +forward()
        +input_shape
        +output_shape
        +create_preproc_module()
    }
    
    class SequenceOutputFeature {
        +logits()
        +create_predict_module()
        +postprocess_predictions()
        +create_postproc_module()
    }
    
    class TextInputFeature {
        +forward()
        +input_shape
        +output_shape
        +update_config_with_metadata()
    }
    
    class TextOutputFeature {
        +update_metrics()
        +postprocess_predictions()
    }
```

Sources:
- [ludwig/features/sequence_feature.py:192-336](ludwig/features/sequence_feature.py)
- [ludwig/features/sequence_feature.py:338-389](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:116-296](ludwig/features/text_feature.py)
- [ludwig/features/text_feature.py:303-509](ludwig/features/text_feature.py)

## Feature Data Flow

The following diagram shows the data flow for text and sequence features, from preprocessing through encoding to postprocessing:

```mermaid
flowchart TD
    subgraph "Input Data"
        RawText["Raw Text/Sequence"]
    end
    
    subgraph "Preprocessing"
        Tokenization["Tokenization"]
        Vocabulary["Vocabulary Creation"]
        SpecialTokens["Special Tokens Addition"]
        TokenToIndex["Token to Index Conversion"]
    end
    
    subgraph "Encoding"
        Encoder["Feature Encoder"]
        ReduceOutput["Sequence Reduction (optional)"]
    end
    
    subgraph "Model Processing"
        Combiner["Combiner"]
        Decoder["Decoder"]
    end
    
    subgraph "Postprocessing"
        PredTokens["Token Predictions"]
        IndexToToken["Index to Token Conversion"]
        FinalText["Final Text/Sequence Output"]
        Probabilities["Token Probabilities"]
    end
    
    RawText --> Tokenization
    Tokenization --> Vocabulary
    Vocabulary --> TokenToIndex
    SpecialTokens --> TokenToIndex
    TokenToIndex --> Encoder
    Encoder --> ReduceOutput
    ReduceOutput --> Combiner
    Combiner --> Decoder
    Decoder --> PredTokens
    PredTokens --> IndexToToken
    IndexToToken --> FinalText
    Decoder --> Probabilities
```

Sources:
- [ludwig/features/sequence_feature.py:60-141](ludwig/features/sequence_feature.py)
- [ludwig/features/sequence_feature.py:144-177](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:63-114](ludwig/features/text_feature.py)
- [ludwig/features/text_feature.py:245-302](ludwig/features/text_feature.py)

## Sequence and Text Feature Configuration

Both sequence and text features in Ludwig can be used as input or output features. Their configuration allows for customization of preprocessing, encoding/decoding, and prediction behavior.

### Common Configuration Parameters

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `tokenizer` | Specifies the tokenization method | Controls how text/sequences are split into tokens |
| `sequence_length` | Maximum sequence length | Limits the sequence to a fixed length |
| `max_sequence_length` | Maximum sequence length in auto-inferred mode | Used when sequence_length is not specified |
| `most_common` | Number of most frequent tokens to keep | Limits vocabulary size |
| `lowercase` | Whether to lowercase all tokens | Text normalization option |
| `padding` | Type of padding to apply (left/right) | Determines padding placement |
| `unknown_symbol` | Symbol for unknown tokens | Handles OOV tokens |
| `padding_symbol` | Symbol for padding | Used for padding sequences |

Sources:
- [ludwig/features/sequence_feature.py:192-254](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:116-185](ludwig/features/text_feature.py)

### Input Feature Example Configuration

```yaml
input_features:
  - name: text_input
    type: text
    encoder: bert
    preprocessing:
      tokenizer: space
      lowercase: true
      max_sequence_length: 128
```

### Output Feature Example Configuration

```yaml
output_features:
  - name: text_output
    type: text
    decoder: generator
    dependencies: [text_input]
    reduce_input: sum
```

## Vocabulary Creation

Vocabulary creation is a critical step in processing text and sequence features. Ludwig provides utilities to create vocabularies from text data and supports different options for vocabulary management.

```mermaid
flowchart TD
    RawData["Raw Text Data"] --> Tokenizer["Tokenizer"]
    Tokenizer --> TokenSequences["Token Sequences"]
    TokenSequences --> VocabCounter["Count Token Frequencies"]
    VocabCounter --> LimitedVocab["Apply Vocabulary Limits"]
    LimitedVocab --> SpecialTokens["Add Special Tokens"]
    SpecialTokens --> FinalVocab["Final Vocabulary"]
    FinalVocab --> |"str2idx"| IdxMapping["Token to ID Mapping"]
    FinalVocab --> |"idx2str"| StrMapping["ID to Token Mapping"]
    FinalVocab --> |"vocab_size"| VocabSize["Vocabulary Size"]
    
    subgraph "Special Tokens"
        Unknown["<UNK> - Unknown Token"]
        Padding["<PAD> - Padding Token"]
        Start["<START> - Start Token"]
        Stop["<STOP> - Stop Token"]
    end
    
    Unknown --> SpecialTokens
    Padding --> SpecialTokens
    Start --> SpecialTokens
    Stop --> SpecialTokens
```

Key components in vocabulary creation:

1. **Tokenization**: Converting raw text into token sequences
2. **Token Counting**: Counting frequency of each token in the dataset
3. **Vocabulary Limiting**: Keeping only the most frequent tokens if a limit is specified
4. **Special Tokens**: Adding special tokens like `<UNK>`, `<PAD>`, `<START>`, `<STOP>`
5. **Mapping Creation**: Creating mappings between tokens and their IDs

Sources:
- [ludwig/utils/strings_utils.py:216-461](ludwig/utils/strings_utils.py)
- [ludwig/features/sequence_feature.py:202-253](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:126-185](ludwig/features/text_feature.py)

## Preprocessing Pipeline

The preprocessing pipeline for text and sequence features involves several steps:

1. **Tokenization**: Breaking down text into tokens using the specified tokenizer
2. **Vocabulary Creation**: Building a vocabulary from tokens in the dataset
3. **Token to Index Conversion**: Converting tokens to indices using the vocabulary
4. **Sequence Padding**: Padding sequences to the same length
5. **Special Token Handling**: Adding special tokens like START, STOP, etc.

### Tokenization

Ludwig supports multiple tokenizers, which are defined in `tokenizers.py`:

| Tokenizer | Description |
|-----------|-------------|
| `space` | Tokenizes by whitespace |
| `space_punct` | Tokenizes by whitespace and punctuation |
| `underscore` | Tokenizes by underscore |
| `comma` | Tokenizes by comma |
| `characters` | Tokenizes into individual characters |
| `hf_tokenizer` | Uses HuggingFace tokenizers |
| Various language-specific tokenizers | English, Spanish, Italian, German, etc. |

Sources:
- [ludwig/utils/tokenizers.py:38-608](ludwig/utils/tokenizers.py)
- [ludwig/features/sequence_feature.py:60-141](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:38-62](ludwig/features/text_feature.py)

### Sequence Matrix Creation

After tokenization, sequences are converted to a numeric matrix where each row represents a sequence and each column a position within the sequence:

```mermaid
flowchart LR
    subgraph "Input Sequences"
        Seq1["hello world"]
        Seq2["ludwig is cool"]
        Seq3["deep learning"]
    end
    
    subgraph "Tokenization"
        Tok1["['hello', 'world']"]
        Tok2["['ludwig', 'is', 'cool']"]
        Tok3["['deep', 'learning']"]
    end
    
    subgraph "Vocabulary"
        Vocab["{'<PAD>': 0, '<UNK>': 1, '<START>': 2, '<STOP>': 3, 'hello': 4, 'world': 5, 'ludwig': 6, 'is': 7, 'cool': 8, 'deep': 9, 'learning': 10}"]
    end
    
    subgraph "Sequence Matrix"
        Mat[" [2, 4, 5, 3, 0, 0]
              [2, 6, 7, 8, 3, 0]
              [2, 9, 10, 3, 0, 0]"]
    end
    
    Seq1 --> Tok1
    Seq2 --> Tok2
    Seq3 --> Tok3
    
    Tok1 --> Vocab
    Tok2 --> Vocab
    Tok3 --> Vocab
    
    Vocab --> Mat
```

In this example:
- `2` is the START token
- `3` is the STOP token
- `0` is the PAD token
- Other numbers represent vocabulary tokens

Sources:
- [ludwig/features/sequence_feature.py:60-141](ludwig/features/sequence_feature.py)
- [ludwig/utils/strings_utils.py:503-531](ludwig/utils/strings_utils.py)

## Encoding Options

Text and sequence features support various encoder types. The encoder converts token IDs into vector representations.

### Popular Text/Sequence Encoders

| Encoder Type | Description |
|--------------|-------------|
| `bert`       | BERT encoder with transformer architecture |
| `albert`     | A Lite BERT variant |
| `transformer` | Generic transformer encoder |
| `rnn`        | Recurrent Neural Network encoder |
| `passthrough` | Simple embedding lookup without additional processing |
| Many others  | Including various HuggingFace models |

### Text Encoders Architecture

```mermaid
flowchart TD
    subgraph "Input Processing"
        TokenIDs["Token IDs"] --> Embedding["Token Embeddings"]
    end
    
    subgraph "Encoder Types"
        Embedding --> BERT["BERT/Transformer Encoder"]
        Embedding --> RNN["RNN Encoder"]
        Embedding --> PassThrough["Passthrough Encoder"]
    end
    
    subgraph "Output Processing"
        BERT --> SeqReduction["Sequence Reduction"]
        RNN --> SeqReduction
        PassThrough --> SeqReduction
        
        SeqReduction --> |"sum"| Sum["Sum Reduction"]
        SeqReduction --> |"mean"| Mean["Mean Reduction"]
        SeqReduction --> |"last"| Last["Last Token"]
        SeqReduction --> |"first"| First["First Token"]
        SeqReduction --> |"cls_pooled"| CLS["CLS Token (BERT)"]
    end
    
    Sum --> EncoderOutput["Encoder Output"]
    Mean --> EncoderOutput
    Last --> EncoderOutput
    First --> EncoderOutput
    CLS --> EncoderOutput
```

Sources:
- [ludwig/encoders/text_encoders.py:78-1644](ludwig/encoders/text_encoders.py)
- [ludwig/features/sequence_feature.py:291-331](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:245-302](ludwig/features/text_feature.py)

## Sequence and Text Features Implementation Details

### Input Feature Implementation

Both `SequenceInputFeature` and `TextInputFeature` implement the following key functionality:

1. **Forward Pass**: Converts input sequences into encoded representations
2. **Preprocessing**: Handles tokenization and vocabulary lookup
3. **Shape Management**: Defines input and output shapes for the encoder

Key methods:
- `forward()`: Processes input tensors through the encoder
- `create_preproc_module()`: Creates torchscript-compatible preprocessing module
- `update_config_with_metadata()`: Updates configuration with dataset metadata

Sources:
- [ludwig/features/sequence_feature.py:291-336](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:245-302](ludwig/features/text_feature.py)

### Output Feature Implementation

`SequenceOutputFeature` and `TextOutputFeature` implement:

1. **Decoder Logic**: Converts encoded representations into output predictions
2. **Loss Calculation**: Computes training losses
3. **Metric Calculation**: Evaluates prediction quality
4. **Postprocessing**: Converts model outputs back to human-readable format

Key methods:
- `logits()`: Produces raw model outputs
- `create_predict_module()`: Creates prediction module for inference
- `postprocess_predictions()`: Converts model outputs to human-readable format
- `update_metrics()`: Updates evaluation metrics with predictions

Sources:
- [ludwig/features/sequence_feature.py:338-520](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:303-509](ludwig/features/text_feature.py)

## Prediction and Postprocessing

After the model produces logits, the prediction and postprocessing steps convert these back into text:

```mermaid
flowchart TD
    Logits["Decoder Logits"] --> Softmax["Softmax"]
    Softmax --> TokenProbabilities["Token Probabilities"]
    TokenProbabilities --> ArgMax["Argmax"]
    ArgMax --> PredictedIndices["Predicted Token Indices"]
    PredictedIndices --> IndexToToken["Index to Token Conversion"]
    IndexToToken --> TextOutput["Text Output"]
    
    TokenProbabilities --> SequenceProbability["Sequence Probability Calculation"]
    SequenceProbability --> ProbOutput["Probability Outputs"]
    
    subgraph "Postprocessing Components"
        IdxToStr["idx2str Vocabulary Mapping"]
        SpecialTokenRemoval["Special Token Removal"]
    end
    
    IdxToStr --> IndexToToken
    SpecialTokenRemoval --> TextOutput
```

Sources:
- [ludwig/features/sequence_feature.py:144-177](ludwig/features/sequence_feature.py)
- [ludwig/features/sequence_feature.py:462-511](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:414-500](ludwig/features/text_feature.py)

## TorchScript Support

Ludwig provides TorchScript compatibility for text and sequence features to support deployment scenarios. This involves specialized preprocessing, prediction, and postprocessing modules:

```mermaid
flowchart LR
    subgraph "TorchScript Modules"
        PreprocessingModule["_SequencePreprocessing\n_TextPreprocessing"]
        PredictionModule["_SequencePredict"]
        PostprocessingModule["_SequencePostprocessing"]
    end
    
    RawInput["Raw Input Text"] --> PreprocessingModule
    PreprocessingModule --> TokenIDs["Token IDs"]
    TokenIDs --> ModelPrediction["Model Prediction"]
    ModelPrediction --> PredictionModule
    PredictionModule --> Logits["Logits/Probabilities"]
    Logits --> PostprocessingModule
    PostprocessingModule --> FinalOutput["Final Text Output"]
```

These modules enable efficient deployment through export to TorchScript format, allowing models to be used outside of Python runtime environments.

Sources:
- [ludwig/features/sequence_feature.py:60-177](ludwig/features/sequence_feature.py)
- [ludwig/models/inference.py:30-225](ludwig/models/inference.py)
- [tests/integration_tests/test_torchscript.py:58-221](tests/integration_tests/test_torchscript.py)

## Integration with the ECD Architecture

Text and sequence features integrate with Ludwig's Encoder-Combiner-Decoder (ECD) architecture as follows:

```mermaid
flowchart TD
    subgraph "Input Features"
        TextInput["Text Input Feature"]
        SequenceInput["Sequence Input Feature"]
        OtherInputs["Other Input Features"]
    end
    
    subgraph "Encoders"
        TextEncoder["Text Encoder"]
        SequenceEncoder["Sequence Encoder"]
        OtherEncoders["Other Encoders"]
    end
    
    subgraph "Combiner"
        Combined["Combined Representation"]
    end
    
    subgraph "Decoders"
        TextDecoder["Text Decoder"]
        SequenceDecoder["Sequence Decoder"]
        OtherDecoders["Other Decoders"]
    end
    
    subgraph "Output Features"
        TextOutput["Text Output Feature"]
        SequenceOutput["Sequence Output Feature"]
        OtherOutputs["Other Output Features"]
    end
    
    TextInput --> TextEncoder
    SequenceInput --> SequenceEncoder
    OtherInputs --> OtherEncoders
    
    TextEncoder --> Combined
    SequenceEncoder --> Combined
    OtherEncoders --> Combined
    
    Combined --> TextDecoder
    Combined --> SequenceDecoder
    Combined --> OtherDecoders
    
    TextDecoder --> TextOutput
    SequenceDecoder --> SequenceOutput
    OtherDecoders --> OtherOutputs
```

Sources:
- [ludwig/features/base_feature.py:414-536](ludwig/features/base_feature.py)
- [ludwig/features/sequence_feature.py:291-336](ludwig/features/sequence_feature.py)
- [ludwig/features/sequence_feature.py:338-520](ludwig/features/sequence_feature.py)
- [ludwig/features/text_feature.py:245-302](ludwig/features/text_feature.py)
- [ludwig/features/text_feature.py:303-509](ludwig/features/text_feature.py)

## Practical Considerations

When working with text and sequence features in Ludwig, consider the following:

1. **Vocabulary Size**: Larger vocabularies increase model size and may lead to overfitting
2. **Sequence Length**: Longer sequences require more memory and computation
3. **Encoder Selection**: Different encoders provide different trade-offs between accuracy and efficiency
4. **Tokenization**: The choice of tokenizer affects how the text is processed
5. **Special Tokens**: Understanding how special tokens are used is important for correct data preparation
6. **Preprocessing**: Features like lowercase, filtering, etc. can significantly impact model performance

For memory-efficient processing of large text datasets, consider:
- Using smaller vocabulary sizes (via `most_common` parameter)
- Limiting sequence length
- Using more efficient encoders
- Using GPU acceleration when available

Sources:
- [ludwig/features/text_feature.py:159-172](ludwig/features/text_feature.py)
- [ludwig/features/sequence_feature.py:221-246](ludwig/features/sequence_feature.py)

## Summary

Text and sequence features in Ludwig provide a powerful framework for handling natural language processing tasks and sequential data. They offer:

1. Flexible preprocessing options with various tokenizers
2. Support for different encoders, including state-of-the-art transformer models
3. Comprehensive postprocessing for converting predictions to human-readable output
4. TorchScript support for deployment scenarios
5. Integration with Ludwig's ECD architecture

Understanding the implementation details and configuration options allows users to effectively leverage these features for diverse NLP applications.

---

# Page: Image and Audio Features

# Image and Audio Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/data/dataset_synthesizer.py](ludwig/data/dataset_synthesizer.py)
- [ludwig/features/audio_feature.py](ludwig/features/audio_feature.py)
- [ludwig/features/image_feature.py](ludwig/features/image_feature.py)
- [ludwig/utils/audio_utils.py](ludwig/utils/audio_utils.py)
- [ludwig/utils/image_utils.py](ludwig/utils/image_utils.py)

</details>



This document details Ludwig's implementation of image and audio processing features. It explains the architecture, preprocessing steps, feature extraction methods, and configuration options available for handling image and audio data types in machine learning models.

## Feature System Architecture

The image and audio features in Ludwig extend the base feature system to handle multimedia data types. Both feature types follow a similar architecture pattern but with specialized processing specific to each data type.

```mermaid
graph TD
    subgraph "Feature Class Hierarchy"
        BaseFeatureMixin["BaseFeatureMixin"] -->|inherits| ImageFeatureMixin["ImageFeatureMixin"]
        BaseFeatureMixin -->|inherits| AudioFeatureMixin["AudioFeatureMixin"]
        
        ImageFeatureMixin -->|implements| ImageInputFeature["ImageInputFeature"]
        ImageFeatureMixin -->|implements| ImageOutputFeature["ImageOutputFeature"]
        AudioFeatureMixin -->|implements| AudioInputFeature["AudioInputFeature"]
    end
    
    subgraph "Preprocessing Components"
        ImageInputFeature -->|uses| _ImagePreprocessing["_ImagePreprocessing"]
        AudioInputFeature -->|uses| _AudioPreprocessing["_AudioPreprocessing"]
        
        _ImagePreprocessing -->|applies| ImageAugmentation["ImageAugmentation"]
        _ImagePreprocessing -->|calls| resize_image["resize_image()"]
        
        _AudioPreprocessing -->|extracts| audio_features["Audio Feature Extraction"]
    end
    
    subgraph "Utils Library Integration"
        resize_image -->|from| image_utils["image_utils.py"]
        audio_features -->|from| audio_utils["audio_utils.py"]
    end
```

Sources: [ludwig/features/image_feature.py:437-456](), [ludwig/features/audio_feature.py:89-110]()

## Image Features

Images in Ludwig are processed as tensors with shape `[batch_size, channels, height, width]`. The system supports various image formats including PNG, JPEG, TIFF, BMP, and NumPy arrays.

### Image Preprocessing Pipeline

```mermaid
graph LR
    subgraph "Image Preprocessing Flow"
        input["Input Image\n(file/bytes/tensor)"] -->|read| read_image["read_image_from_path/bytes"]
        read_image -->|resize| resize["resize_image()"]
        resize -->|adjust channels| channels["Channel Handling\ngrayscale()/padding"]
        channels -->|normalize| normalize["Normalize\n(0-1 scale, ImageNet)"]
        normalize -->|optional| masking["get_class_mask_from_image()\n(for segmentation)"]
        masking --> output["Processed Tensor"]
    end
    
    subgraph "Configuration Parameters"
        height["height"] -.-> resize
        width["width"] -.-> resize
        resize_method["resize_method"] -.-> resize
        num_channels["num_channels"] -.-> channels
        standardize_image["standardize_image"] -.-> normalize
    end
```

Sources: [ludwig/features/image_feature.py:331-414](), [ludwig/utils/image_utils.py:207-291]()

The `_ImagePreprocessing` class handles the transformation of raw images into tensors suitable for model input. Key functions in this pipeline include:

1. **Image Loading**: Using `read_image_from_path()` or `read_image_from_bytes_obj()` to load image data
2. **Resizing**: Adjusting image dimensions with `resize_image()` using methods like "interpolate" or "crop_or_pad"
3. **Channel Processing**: Ensuring correct number of channels (grayscale, RGB) using `grayscale()` or padding
4. **Normalization**: Scaling pixel values to 0-1 range, with optional standardization (e.g., ImageNet mean/std)
5. **Class Masking**: For segmentation tasks, using `get_class_mask_from_image()` to create class masks

### Image Augmentation

Ludwig provides a comprehensive set of image augmentation operations for training time data enhancement:

```mermaid
graph TD
    subgraph "Image Augmentation Pipeline"
        ImageAugmentation["ImageAugmentation"] -->|applies| augmentation_steps["Sequential Augmentation Steps"]
        
        augmentation_steps -->|operations| RandomHFlip["RandomHFlip"]
        augmentation_steps -->|operations| RandomVFlip["RandomVFlip"]
        augmentation_steps -->|operations| RandomRotate["RandomRotate"]
        augmentation_steps -->|operations| RandomContrast["RandomContrast"]
        augmentation_steps -->|operations| RandomBrightness["RandomBrightness"]
        augmentation_steps -->|operations| RandomBlur["RandomBlur"]
        augmentation_steps -->|operations| AutoAugment["AutoAugment"]
    end
    
    subgraph "Augmentation Process"
        input["Input Tensor"] -->|convert| uint8["Convert to uint8"]
        uint8 -->|augment| augment["Apply Augmentations"]
        augment -->|renormalize| output["Output Tensor"]
    end
```

Sources: [ludwig/features/image_feature.py:108-248]()

Each augmentation operation is implemented as a PyTorch module and can be configured through the feature preprocessing parameters:

| Operation | Class | Description |
|-----------|-------|-------------|
| Auto Augmentation | `AutoAugment` | Applies preset augmentation methods (trivial_augment, auto_augment, rand_augment) |
| Random Vertical Flip | `RandomVFlip` | Flips image vertically with 50% probability |
| Random Horizontal Flip | `RandomHFlip` | Flips image horizontally with 50% probability |
| Random Rotate | `RandomRotate` | Rotates image by random angle within specified range |
| Random Contrast | `RandomContrast` | Adjusts image contrast randomly within specified range |
| Random Brightness | `RandomBrightness` | Adjusts image brightness randomly within specified range |
| Random Blur | `RandomBlur` | Applies Gaussian blur with specified kernel size |

### Image Feature Configuration

An image input feature can be configured with the following parameters:

```yaml
input_features:
  - name: image_feature
    type: image
    preprocessing:
      height: 224  # Image height in pixels
      width: 224   # Image width in pixels
      num_channels: 3  # Number of color channels (1 for grayscale, 3 for RGB)
      resize_method: interpolate  # Method for resizing: "interpolate" or "crop_or_pad"
      standardize_image: imagenet1k  # Standardization method
      infer_image_dimensions: true  # Whether to infer dimensions from dataset
      in_memory: true  # Whether to load and process images in memory
```

Sources: [ludwig/features/image_feature.py:846-956](), [ludwig/features/image_feature.py:456-724]()

## Audio Features

Audio in Ludwig is processed as tensors with shape `[batch_size, max_length, feature_dim]`. The system supports various audio formats including WAV, MP3, FLAC, and OGG.

### Audio Preprocessing Pipeline

```mermaid
graph LR
    subgraph "Audio Preprocessing Flow"
        input["Input Audio\n(file/bytes/tensor)"] -->|read| read_audio["read_audio_from_path/bytes"]
        read_audio -->|emphasize| pre_emphasis["_pre_emphasize_data()"]
        pre_emphasis -->|extract| feature["Feature Extraction\n(by feature_type)"]
        feature -->|normalize| normalize["Normalization\n(per_file/global)"]
        normalize -->|adjust length| length["Pad/Truncate\nto max_length"]
        length --> output["Processed Tensor"]
    end
    
    subgraph "Feature Extraction Methods"
        feature -->|raw| raw["Raw Waveform"]
        feature -->|stft| stft["get_stft_magnitude()"]
        feature -->|stft_phase| phase["get_phase_stft_magnitude()"]
        feature -->|group_delay| group["get_group_delay()"]
        feature -->|fbank| fbank["get_fbank()"]
    end
```

Sources: [ludwig/features/audio_feature.py:55-86](), [ludwig/utils/audio_utils.py:170-237]()

The `_AudioPreprocessing` class handles the transformation of raw audio into features suitable for model input. The key steps in this pipeline are:

1. **Audio Loading**: Using `read_audio_from_path()` or `read_audio_from_bytes_obj()` to load audio data
2. **Pre-emphasis**: Applying `_pre_emphasize_data()` to enhance higher frequencies
3. **Feature Extraction**: Converting audio to the specified feature type using various methods
4. **Normalization**: Applying per-file or global normalization
5. **Length Adjustment**: Padding or truncating to ensure consistent sequence length

### Audio Feature Types

Ludwig supports several types of audio feature extraction methods:

| Feature Type | Function | Description |
|--------------|----------|-------------|
| raw | Direct use | Raw audio waveform |
| stft | `get_stft_magnitude()` | Short-Time Fourier Transform magnitude |
| stft_phase | `get_phase_stft_magnitude()` | STFT with both magnitude and phase information |
| group_delay | `get_group_delay()` | Group delay feature derived from phase information |
| fbank | `get_fbank()` | Mel-filter bank features (similar to MFCC front-end) |

Sources: [ludwig/utils/audio_utils.py:118-236]()

```mermaid
graph TD
    subgraph "Audio Feature Extraction Hierarchy"
        audio["Raw Audio Signal"] -->|transforms to| raw["Raw Waveform"]
        audio -->|STFT| stft["Short-Time Fourier Transform"]
        
        stft -->|magnitude only| stft_mag["get_stft_magnitude()"]
        stft -->|magnitude+phase| stft_phase["get_phase_stft_magnitude()"]
        stft -->|phase derivative| group_delay["get_group_delay()"]
        stft -->|mel filterbank| fbank["get_fbank()"]
    end
    
    subgraph "Feature Properties"
        raw -.->|"temporal, high dim"| raw_props["Temporal resolution\nHigh dimensionality"]
        stft_mag -.->|"frequency domain"| stft_props["Frequency resolution\nCompact representation"]
        stft_phase -.->|"complete info"| phase_props["Complete signal information\nPhase-aware models"]
        group_delay -.->|"transient detection"| gd_props["Transient detection\nPhase information focus"]
        fbank -.->|"perceptual"| fbank_props["Perceptually relevant\nSpeech recognition standard"]
    end
```

Sources: [ludwig/utils/audio_utils.py:170-236](), [ludwig/utils/audio_utils.py:118-169]()

### Audio Feature Configuration

An audio input feature can be configured with the following parameters:

```yaml
input_features:
  - name: audio_feature
    type: audio
    preprocessing:
      feature_type: fbank  # Type of feature extraction: raw, stft, stft_phase, group_delay, fbank
      window_length_in_s: 0.025  # Window length for STFT-based features
      window_shift_in_s: 0.01  # Window shift for STFT-based features
      num_filter_bands: 80  # Number of filter bands for fbank
      audio_file_length_limit_in_s: 10.0  # Maximum audio length in seconds
      norm: per_file  # Normalization type: per_file or global
      padding_value: 0  # Value used for padding
```

Sources: [ludwig/features/audio_feature.py:347-411](), [ludwig/features/audio_feature.py:121-142]()

## Integration with Ludwig's Architecture

Both image and audio features integrate seamlessly with Ludwig's encoder-combiner-decoder architecture. The feature preprocessing transforms raw data into tensors that can be processed by the selected encoders.

```mermaid
graph TD
    subgraph "Ludwig Model Architecture"
        Config["Configuration File"] -->|defines| features["Features"]
        features -->|include| image_features["Image Features"]
        features -->|include| audio_features["Audio Features"]
        
        image_features -->|preprocessed by| _ImagePreprocessing
        audio_features -->|preprocessed by| _AudioPreprocessing
        
        _ImagePreprocessing -->|inputs to| image_encoders["Image Encoders\n(CNN, ResNet, etc.)"]
        _AudioPreprocessing -->|inputs to| audio_encoders["Audio Encoders\n(RNN, Transformer, etc.)"]
        
        image_encoders -->|output to| combiner["Combiner"]
        audio_encoders -->|output to| combiner
        combiner -->|feeds| decoders["Decoders"]
    end
```

Sources: [ludwig/features/image_feature.py:437-456](), [ludwig/features/audio_feature.py:440-470]()

### Torchscript Support

Both image and audio preprocessing modules support Torchscript for efficient inference:

- `_ImagePreprocessing` implements a forward method that handles batched tensor processing
- `_AudioPreprocessing` implements a forward method for processing audio tensors with various feature extraction methods

This enables the creation of optimized models for deployment.

Sources: [ludwig/features/image_feature.py:331-414](), [ludwig/features/audio_feature.py:55-86]()

## Summary

Ludwig provides robust support for both image and audio data types through specialized feature classes that handle the complexities of multimedia data preprocessing. The system is designed to be flexible, supporting various image formats, sizes, and channel configurations, as well as different audio feature extraction methods.

Key strengths of Ludwig's image and audio feature system include:

1. **Automated preprocessing** with sensible defaults and configurable parameters
2. **Comprehensive augmentation** options for image data
3. **Multiple feature extraction** methods for audio data
4. **Integration with deep learning** models through standardized tensor formats
5. **Deployment-ready** with Torchscript support

Sources: [ludwig/features/image_feature.py](), [ludwig/features/audio_feature.py](), [ludwig/utils/image_utils.py](), [ludwig/utils/audio_utils.py]()

---

# Page: Numeric and Categorical Features

# Numeric and Categorical Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/features/bag_feature.py](ludwig/features/bag_feature.py)
- [ludwig/features/base_feature.py](ludwig/features/base_feature.py)
- [ludwig/features/binary_feature.py](ludwig/features/binary_feature.py)
- [ludwig/features/category_feature.py](ludwig/features/category_feature.py)
- [ludwig/features/date_feature.py](ludwig/features/date_feature.py)
- [ludwig/features/h3_feature.py](ludwig/features/h3_feature.py)
- [ludwig/features/number_feature.py](ludwig/features/number_feature.py)
- [ludwig/features/sequence_feature.py](ludwig/features/sequence_feature.py)
- [ludwig/features/set_feature.py](ludwig/features/set_feature.py)
- [ludwig/features/text_feature.py](ludwig/features/text_feature.py)
- [ludwig/features/timeseries_feature.py](ludwig/features/timeseries_feature.py)
- [ludwig/features/vector_feature.py](ludwig/features/vector_feature.py)
- [ludwig/models/inference.py](ludwig/models/inference.py)
- [ludwig/utils/nlp_utils.py](ludwig/utils/nlp_utils.py)
- [ludwig/utils/strings_utils.py](ludwig/utils/strings_utils.py)
- [ludwig/utils/tokenizers.py](ludwig/utils/tokenizers.py)
- [tests/integration_tests/test_torchscript.py](tests/integration_tests/test_torchscript.py)
- [tests/ludwig/features/test_sequence_features.py](tests/ludwig/features/test_sequence_features.py)
- [tests/ludwig/utils/test_normalization.py](tests/ludwig/utils/test_normalization.py)
- [tests/ludwig/utils/test_strings_utils.py](tests/ludwig/utils/test_strings_utils.py)
- [tests/ludwig/utils/test_tokenizers.py](tests/ludwig/utils/test_tokenizers.py)

</details>



This page provides detailed documentation on how Ludwig handles numeric (number), categorical, and binary features for both input and output. These feature types are foundational to many machine learning tasks and form a core part of Ludwig's feature system. For information about text and sequence features, see [Text and Sequence Features](#4.1), and for image and audio, see [Image and Audio Features](#4.2).

## Feature Architecture Overview

Numeric, categorical, and binary features in Ludwig follow a consistent architecture pattern that extends the base feature system.

```mermaid
classDiagram
    BaseFeatureMixin <|-- NumberFeatureMixin
    BaseFeatureMixin <|-- CategoryFeatureMixin
    BaseFeatureMixin <|-- BinaryFeatureMixin
    
    InputFeature <|-- NumberInputFeature
    InputFeature <|-- CategoryInputFeature
    InputFeature <|-- BinaryInputFeature
    
    OutputFeature <|-- NumberOutputFeature
    OutputFeature <|-- CategoryOutputFeature
    OutputFeature <|-- BinaryOutputFeature
    
    NumberFeatureMixin --* NumberInputFeature
    NumberFeatureMixin --* NumberOutputFeature
    
    CategoryFeatureMixin --* CategoryInputFeature
    CategoryFeatureMixin --* CategoryOutputFeature
    
    BinaryFeatureMixin --* BinaryInputFeature
    BinaryFeatureMixin --* BinaryOutputFeature
    
    class BaseFeatureMixin {
        +type()
        +cast_column()
        +get_feature_meta()
        +add_feature_data()
    }
    
    class InputFeature {
        +forward()
        +input_shape
        +output_shape
        +update_config_with_metadata()
    }
    
    class OutputFeature {
        +forward()
        +logits()
        +input_shape
        +output_shape
        +update_config_with_metadata()
        +metric_kwargs()
    }
```

**Feature Type Organization**

Each feature type implements three key classes:
- **FeatureMixin**: Handles preprocessing and common functionality
- **InputFeature**: Processes input data and integrates with encoders
- **OutputFeature**: Processes output data, integrates with decoders, and handles metrics

Sources: [ludwig/features/base_feature.py:57-117](), [ludwig/features/number_feature.py:165-179](), [ludwig/features/category_feature.py:138-194](), [ludwig/features/binary_feature.py:117-143]()

## Numeric Features

Numeric features handle continuous numerical values that can be normalized in various ways to improve model convergence.

### Preprocessing and Normalization

```mermaid
flowchart TD
    subgraph "Data Preprocessing"
        RawData["Raw Numeric Data"] --> Preprocess["NumberFeatureMixin.add_feature_data()"]
        Preprocess --> Transformer{"Select Transformer"}
        
        Transformer -->|"zscore"| ZScore["ZScoreTransformer"]
        Transformer -->|"minmax"| MinMax["MinMaxTransformer"]
        Transformer -->|"iq"| IQ["InterQuartileTransformer"]
        Transformer -->|"log1p"| Log1p["Log1pTransformer"]
        
        ZScore --> ProcessedData["Processed Numeric Data"]
        MinMax --> ProcessedData
        IQ --> ProcessedData
        Log1p --> ProcessedData
    end
    
    subgraph "Model Integration"
        ProcessedData --> InputFeature["NumberInputFeature"]
        InputFeature --> Encoder["Neural Encoder (FCStack, etc.)"]
        
        Encoder --> ModelCore["Model Core (Combiner)"]
        
        ModelCore --> Decoder["Neural Decoder"]
        Decoder --> OutputFeature["NumberOutputFeature"]
        
        OutputFeature --> Predictions["Numeric Predictions"]
    end
```

Ludwig provides several normalization methods for numeric features:

| Normalization | Description | Formula | Use Case |
|---------------|-------------|---------|----------|
| `zscore` | Z-score normalization | (x - μ) / σ | General purpose, when data is approximately normal |
| `minmax` | Min-max scaling | (x - min) / (max - min) | When you need values between 0 and 1 |
| `iq` | Interquartile normalization | (x - median) / (Q3 - Q1) | Robust to outliers |
| `log1p` | Logarithmic transformation | log(1 + x) | For skewed data with long tails |

The normalization process is handled by the `NumberTransformer` class hierarchy:

```mermaid
classDiagram
    class NumberTransformer {
        <<abstract>>
        +transform()
        +inverse_transform()
        +transform_inference()
        +inverse_transform_inference()
        +fit_transform_params()
    }
    
    NumberTransformer <|-- ZScoreTransformer
    NumberTransformer <|-- MinMaxTransformer
    NumberTransformer <|-- InterQuartileTransformer
    NumberTransformer <|-- Log1pTransformer
    
    class ZScoreTransformer {
        -mu: float
        -sigma: float
        +transform()
        +inverse_transform()
    }
    
    class MinMaxTransformer {
        -min_value: float
        -max_value: float
        -range: float
        +transform()
        +inverse_transform()
    }
    
    class InterQuartileTransformer {
        -q1: float
        -q2: float
        -q3: float
        -interquartile_range: float
        +transform()
        +inverse_transform()
    }
    
    class Log1pTransformer {
        +transform()
        +inverse_transform()
    }
```

Each transformer calculates necessary statistics during preprocessing and applies transformations during both training and inference.

Sources: [ludwig/features/number_feature.py:43-216](), [ludwig/features/number_feature.py:165-346](), [tests/ludwig/utils/test_normalization.py:53-104]()

### Numeric Feature Configuration

Numeric features can be configured with preprocessing options like normalization and handling missing values:

```python
number_features = [
    {"name": "amount", "type": "number", "preprocessing": {"normalization": "zscore"}},
    {"name": "age", "type": "number", "preprocessing": {"normalization": "minmax"}},
    {"name": "income", "type": "number", "preprocessing": {"normalization": "log1p"}}
]
```

When used as output features, numeric features typically use a mean squared error loss function.

Sources: [ludwig/features/number_feature.py:165-567](), [tests/integration_tests/test_torchscript.py:227-233]()

## Categorical Features

Categorical features handle discrete values from a finite set, mapping them to indices for use in embeddings or one-hot encoding.

### Preprocessing and Encoding

```mermaid
flowchart TD
    RawData["Raw Categorical Data"] --> Preprocess["CategoryFeatureMixin.add_feature_data()"]
    Preprocess --> CreateVocab["Create vocabulary mapping"]
    CreateVocab --> MapToIndices["Map categories to indices"]
    
    MapToIndices --> InputFeature["CategoryInputFeature"]
    
    InputFeature --> EncoderType{"Encoder Type"}
    EncoderType -->|"passthrough"| PassthroughEncoder["Direct indices"]
    EncoderType -->|"onehot"| OneHotEncoder["One-hot vectors"]
    EncoderType -->|"embed"| EmbeddingEncoder["Dense embeddings"]
    
    PassthroughEncoder --> EncodedFeature["Encoded Feature"]
    OneHotEncoder --> EncodedFeature
    EmbeddingEncoder --> EncodedFeature
    
    EncodedFeature --> ModelCore["Model Core (Combiner)"]
    
    ModelCore --> Decoder["Decoder"]
    Decoder --> OutputFeature["CategoryOutputFeature"]
    
    OutputFeature --> Predictions["Category Predictions"]
    OutputFeature --> Probabilities["Category Probabilities"]
```

Categorical features are processed by:
1. Creating a vocabulary mapping from category values to indices
2. Converting raw category values to their corresponding indices
3. Encoding these indices using one of several encoder types

#### Vocabulary Creation

For categorical features, Ludwig builds a mapping between string values and integer indices:

```python
# Example of str2idx mapping
{
    "red": 0,
    "green": 1,
    "blue": 2,
    "<UNK>": 3  # For unknown values
}
```

This mapping is stored in the feature metadata and used for both preprocessing and postprocessing.

#### Encoding Options

Ludwig provides several encoding options for categorical features:

| Encoder | Description | Use Case |
|---------|-------------|----------|
| `passthrough` | Uses indices directly | When categories have meaningful ordinal relationship |
| `onehot` | Creates one-hot vectors | For small cardinality features |
| `embed` | Creates learned embeddings | For high cardinality features |

Sources: [ludwig/features/category_feature.py:138-531](), [ludwig/utils/strings_utils.py:464-501]()

### Categorical Output Features

For output features, categorical features predict probabilities for each class and can be evaluated with metrics like accuracy and F1 score. They typically use cross entropy loss.

Ludwig also generates a confusion matrix during evaluation:

```python
# Example confusion matrix structure
{
    "confusion_matrix": [[...]], 
    "overall_stats": {
        "accuracy": 0.85,
        "precision": 0.83,
        "recall": 0.81,
        "f1": 0.82
    },
    "per_class_stats": {...}
}
```

Sources: [ludwig/features/category_feature.py:482-488](), [ludwig/features/category_feature.py:389-479]()

## Binary Features

Binary features are a special case of categorical features that have exactly two possible values (true/false). They have specialized preprocessing to handle various boolean representations.

### Boolean Value Handling

Binary features can recognize various string representations of boolean values:

```mermaid
flowchart TD
    RawData["Raw Binary Data"] --> DetectType["Detect data type"]
    
    DetectType -->|"Numbers"| NumberBool["Convert to float, then bool"]
    DetectType -->|"Boolean strings"| BoolStr["Map to boolean values"]
    DetectType -->|"Custom values"| CustomMap["Use fallback_true_label"]
    
    NumberBool --> Indices["Boolean indices (0/1)"]
    BoolStr --> Indices
    CustomMap --> Indices
    
    Indices --> InputFeature["BinaryInputFeature"]
    InputFeature --> ModelCore["Model Core"]
    
    ModelCore --> OutputFeature["BinaryOutputFeature"]
    OutputFeature --> Predictions["Binary Predictions"]
    OutputFeature --> Probability["Prediction Probability"]
```

The system recognizes common boolean string values:
- True strings: `"yes"`, `"y"`, `"true"`, `"t"`, `"1"`, `"1.0"`
- False strings: `"no"`, `"n"`, `"false"`, `"f"`, `"0"`, `"0.0"`, `"-1"`, `"-1.0"`

For custom boolean mappings, you can specify a `fallback_true_label` in preprocessing.

### Binary Feature Evaluation

Binary features produce specialized evaluation metrics including:
- Confusion matrix
- Precision, recall, and F1 score
- ROC curve and AUC
- Precision-recall curve

```python
# Example binary evaluation metrics
{
    "confusion_matrix": [[true_negatives, false_positives], 
                         [false_negatives, true_positives]],
    "overall_stats": {
        "accuracy": 0.92,
        "precision": 0.89,
        "recall": 0.86,
        "f1": 0.87
    },
    "roc_auc_macro": 0.95,
    "average_precision_micro": 0.90
}
```

Sources: [ludwig/features/binary_feature.py:117-398](), [ludwig/utils/strings_utils.py:73-92](), [ludwig/utils/strings_utils.py:36-40]()

## Integration with Machine Learning Models

Numeric, categorical, and binary features integrate with Ludwig's Encoder-Combiner-Decoder (ECD) architecture:

```mermaid
flowchart TD
    subgraph "Input Processing"
        NumericInput["Numeric Inputs"] --> NumericInputFeature["NumberInputFeature"]
        CatInput["Categorical Inputs"] --> CatInputFeature["CategoryInputFeature"]
        BinaryInput["Binary Inputs"] --> BinaryInputFeature["BinaryInputFeature"]
        
        NumericInputFeature --> NumericEncoder["Numeric Encoder"]
        CatInputFeature --> CatEncoder["Categorical Encoder"] 
        BinaryInputFeature --> BinaryEncoder["Binary Encoder"]
    end
    
    subgraph "Model Core"
        NumericEncoder --> Combiner["Combiner"]
        CatEncoder --> Combiner
        BinaryEncoder --> Combiner
        
        Combiner --> Hidden["Hidden Representation"]
    end
    
    subgraph "Output Processing"
        Hidden --> NumericDecoder["Numeric Decoder"]
        Hidden --> CatDecoder["Categorical Decoder"]
        Hidden --> BinaryDecoder["Binary Decoder"]
        
        NumericDecoder --> NumericOutputFeature["NumberOutputFeature"]
        CatDecoder --> CatOutputFeature["CategoryOutputFeature"]
        BinaryDecoder --> BinaryOutputFeature["BinaryOutputFeature"]
        
        NumericOutputFeature --> NumericPred["Numeric Predictions"]
        CatOutputFeature --> CatPred["Category Predictions"]
        BinaryOutputFeature --> BinaryPred["Binary Predictions"]
    end
```

The feature classes handle:
1. Preprocessing raw data into suitable formats for models
2. Encoding processed data into learned representations
3. Decoding model outputs into predictions
4. Evaluating predictions with appropriate metrics
5. Postprocessing predictions back to human-readable formats

Sources: [ludwig/features/base_feature.py:414-536](), [ludwig/models/inference.py:31-78]()

## Runtime Serialization and TorchScript Support

Each feature type implements specialized preprocessing and postprocessing for TorchScript support, enabling efficient deployment:

```mermaid
flowchart TD
    subgraph "Training Time"
        Config["Ludwig Config"] --> Model["LudwigModel"]
        TrainData["Training Data"] --> Model
        
        Model --> TrainedModel["Trained Model"]
        MetaData["Feature Metadata"] --> TrainedModel
    end
    
    subgraph "Export to TorchScript"
        TrainedModel --> PreprocessingModules["Feature Preprocessing Modules"]
        TrainedModel --> PredictorModule["Model Predictor Module"]
        TrainedModel --> PostprocessingModules["Feature Postprocessing Modules"]
        
        PreprocessingModules --> ScriptedPreprocessor["Scripted Preprocessor"]
        PredictorModule --> ScriptedPredictor["Scripted Predictor"]
        PostprocessingModules --> ScriptedPostprocessor["Scripted Postprocessor"]
        
        ScriptedPreprocessor --> InferenceModule["TorchScript InferenceModule"]
        ScriptedPredictor --> InferenceModule
        ScriptedPostprocessor --> InferenceModule
    end
    
    subgraph "Inference Time"
        NewData["New Data"] --> Preprocessed["Preprocessed Data"]
        Preprocessed --> ModelInference["Model Inference"]
        ModelInference --> RawPred["Raw Predictions"]
        RawPred --> ProcessedPred["Processed Predictions"]
        
        InferenceModule -.-> Preprocessed
        InferenceModule -.-> ModelInference
        InferenceModule -.-> ProcessedPred
    end
```

Specialized preprocessing modules for each feature type:
- `_NumberPreprocessing`: Handles numeric feature normalization
- `_CategoryPreprocessing`: Converts category strings to indices
- `_BinaryPreprocessing`: Handles various boolean formats

These modules ensure that deployed models can process raw data in the same way as during training.

Sources: [ludwig/features/number_feature.py:403-490](), [ludwig/features/category_feature.py:61-97](), [ludwig/features/binary_feature.py:47-68](), [tests/integration_tests/test_torchscript.py:58-221]()

## Best Practices

Here are some best practices for using numeric and categorical features:

1. **Numeric Features:**
   - Always normalize numeric features - `zscore` is a good default choice
   - For data with outliers, use `iq` normalization or `log1p` for long-tailed distributions
   - Use `missing_value_strategy` to handle null values appropriately

2. **Categorical Features:**
   - For high cardinality categories (many unique values), use `embed` encoding
   - For low cardinality categories, `onehot` encoding often works well
   - Consider setting `most_common` to limit vocabulary size for features with many rare categories

3. **Binary Features:**
   - Binary features automatically detect boolean-like values
   - For custom boolean mappings, set `fallback_true_label` to your "true" value

4. **General Tips:**
   - Check the preprocessing metadata to ensure features are processed as expected
   - Set appropriate loss functions based on the feature type and task

Sources: [ludwig/features/number_feature.py:165-232](), [ludwig/features/category_feature.py:138-193](), [ludwig/features/binary_feature.py:117-143]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/constants.py](ludwig/constants.py)
- [ludwig/contribs/mlflow/__init__.py](ludwig/contribs/mlflow/__init__.py)
- [ludwig/contribs/mlflow/model.py](ludwig/contribs/mlflow/model.py)
- [ludwig/distributed/base.py](ludwig/distributed/base.py)
- [ludwig/models/ecd.py](ludwig/models/ecd.py)
- [ludwig/models/llm.py](ludwig/models/llm.py)
- [ludwig/models/predictor.py](ludwig/models/predictor.py)
- [ludwig/schema/llms/generation.py](ludwig/schema/llms/generation.py)
- [ludwig/schema/llms/peft.py](ludwig/schema/llms/peft.py)
- [ludwig/schema/metadata/configs/llm.yaml](ludwig/schema/metadata/configs/llm.yaml)
- [requirements_llm.txt](requirements_llm.txt)
- [tests/integration_tests/test_llm.py](tests/integration_tests/test_llm.py)
- [tests/integration_tests/test_mlflow.py](tests/integration_tests/test_mlflow.py)

</details>



This document provides an overview of the different model architectures supported by Ludwig, including their structure, components, and implementations. Ludwig offers multiple model types, each designed for specific use cases and data modalities, while maintaining a consistent API.

For information about specific features and model training, see related pages on [Feature System](#4) and [Training System](#6).

## Supported Model Architectures

Ludwig currently supports three primary model architectures:

1. **Encoder-Combiner-Decoder (ECD)** - The default architecture that supports multi-modal inputs/outputs
2. **Large Language Models (LLMs)** - For working with pre-trained language models, supporting both inference and fine-tuning
3. **Gradient Boosted Machines (GBMs)** - Tree-based models for tabular data

```mermaid
graph TD
    subgraph "Ludwig Model Architecture Types"
        ECD["Encoder-Combiner-Decoder (ECD)\nMODEL_ECD"]
        LLM["Large Language Models (LLM)\nMODEL_LLM"]
        GBM["Gradient Boosted Machines (GBM)\nMODEL_GBM"]
    end
    
    subgraph "Configuration System"
        ModelConfig["ModelConfig"]
        ECDModelConfig["ECDModelConfig"]
        LLMModelConfig["LLMModelConfig"]
        GBMModelConfig["GBMModelConfig"]
    end
    
    subgraph "Implementation Classes"
        BaseModel["BaseModel"]
        ECDImpl["ECD"]
        LLMImpl["LLM"]
        GBMImpl["GBM"]
    end
    
    ModelConfig --> ECDModelConfig
    ModelConfig --> LLMModelConfig
    ModelConfig --> GBMModelConfig
    
    BaseModel --> ECDImpl
    BaseModel --> LLMImpl
    BaseModel --> GBMImpl
    
    ECDModelConfig --> ECD
    LLMModelConfig --> LLM
    GBMModelConfig --> GBM
    
    ECDImpl --> ECDPred["Predictor (ECD)"]
    LLMImpl --> LLMPred["LlmPredictor"]
    GBMImpl --> GBMPred["Predictor (GBM)"]
```

Sources: 
- [ludwig/constants.py:276-280]()
- [ludwig/models/predictor.py:81-84]()

## Base Model Architecture

All model types in Ludwig inherit from a common `BaseModel` abstract base class, which defines the interface for training, evaluation, and prediction.

```mermaid
classDiagram
    class BaseModel {
        +input_features: LudwigFeatureDict
        +output_features: LudwigFeatureDict
        +train_loss()
        +eval_loss()
        +update_metrics()
        +forward()
        +get_args()
        +load()
        +save()
        +outputs_to_predictions()
    }
    
    BaseModel <|-- ECD
    BaseModel <|-- LLM
    BaseModel <|-- GBM
    
    class ECD {
        +encode()
        +combine()
        +decode()
    }
    
    class LLM {
        +generate()
        +prepare_for_training()
        +initialize_adapter()
    }
    
    class GBM {
        +gbm_model
    }
```

Sources:
- [ludwig/models/ecd.py:24-197]()
- [ludwig/models/llm.py:80-736]()

## Encoder-Combiner-Decoder (ECD) Architecture

The ECD architecture is Ludwig's original and most flexible model type. It processes inputs through feature-specific encoders, combines the encoded representations, and generates predictions through feature-specific decoders.

### ECD Data Flow

```mermaid
graph LR
    subgraph "Input Features"
        I1["Text Feature"]
        I2["Image Feature"]
        I3["Numerical Feature"]
        I4["Category Feature"]
    end

    subgraph "Encoders"
        E1["Text Encoder"]
        E2["Image Encoder"]
        E3["Numerical Encoder"]
        E4["Category Encoder"]
    end

    subgraph "Combiner"
        C["Combiner\n(concat, sequence, etc.)"]
    end

    subgraph "Decoders"
        D1["Text Decoder"]
        D2["Image Decoder"]
        D3["Numerical Decoder"]
        D4["Category Decoder"]
    end

    subgraph "Output Features"
        O1["Text Prediction"]
        O2["Image Prediction"]
        O3["Numerical Prediction"]
        O4["Category Prediction"]
    end

    I1 --> E1
    I2 --> E2
    I3 --> E3
    I4 --> E4

    E1 --> C
    E2 --> C
    E3 --> C
    E4 --> C

    C --> D1
    C --> D2
    C --> D3
    C --> D4

    D1 --> O1
    D2 --> O2
    D3 --> O3
    D4 --> O4
```

### ECD Implementation

The ECD model consists of three main components that handle different stages of the prediction pipeline:

1. **Encoders**: Convert input features to fixed-dimensional representations
2. **Combiner**: Combines encoded representations from multiple features
3. **Decoders**: Generate predictions for output features from the combined representation

The forward pass follows this sequence:
```
inputs → encode → combine → decode → predictions
```

Key methods in the ECD class include:

- `encode()`: Processes each input feature through its corresponding encoder
- `combine()`: Combines the encoded representations using the configured combiner
- `decode()`: Generates predictions for each output feature using the corresponding decoder
- `forward()`: Orchestrates the full prediction flow

Sources:
- [ludwig/models/ecd.py:72-154]()

## Large Language Models (LLM)

Ludwig integrates with pre-trained Large Language Models (LLMs) like GPT, BERT, and others through the Hugging Face Transformers library. The LLM model type supports both text generation and fine-tuning.

### LLM Architecture

```mermaid
graph TD
    subgraph "LLM Components"
        BaseModel["Base LLM Model\nHuggingFace Transformers"]
        Tokenizer["Tokenizer"]
        Generation["Generation Config"]
    end
    
    subgraph "Fine-Tuning Methods"
        FullFT["Full Fine-Tuning"]
        PEFT["Parameter-Efficient Fine-Tuning"]
    end
    
    subgraph "PEFT Adapters"
        LoRA["LoRA Adapter"]
        AdaLoRA["AdaLoRA Adapter"]
        IA3["IA3 Adapter"]
    end
    
    subgraph "Quantization"
        Quant["Quantization\n4-bit/8-bit"]
    end
    
    Inputs["Input Text"] --> Tokenizer
    Tokenizer --> |"input_ids"| BaseModel
    BaseModel --> |"logits"| Generation
    Generation --> Outputs["Generated Text"]
    
    PEFT --> LoRA
    PEFT --> AdaLoRA
    PEFT --> IA3
    
    FullFT -.-> BaseModel
    PEFT -.-> BaseModel
    Quant -.-> BaseModel
```

### LLM Implementation

The LLM class in Ludwig provides the following key functionalities:

1. **Model Loading**: Loads pre-trained models from Hugging Face Hub
2. **Text Generation**: Generates text responses using configurable parameters
3. **Fine-Tuning**: Supports multiple fine-tuning approaches
4. **Adapter Integration**: Parameter-efficient fine-tuning methods
5. **Quantization**: Support for 4-bit and 8-bit quantization

The LLM implementation consists of these primary methods:

- `forward()`: Used during fine-tuning to generate logits for training
- `generate()`: Used for inference to generate text predictions
- `initialize_adapter()`: Sets up PEFT adapters for fine-tuning
- `prepare_for_training()`: Prepares the model for fine-tuning

### LLM Fine-Tuning Options

Ludwig supports several Parameter-Efficient Fine-Tuning (PEFT) methods for LLMs:

| Adapter Type | Description | Key Parameters |
|--------------|-------------|----------------|
| LoRA | Low-Rank Adaptation adds trainable matrices to transformer weights | `r`, `alpha`, `target_modules` |
| AdaLoRA | Adaptive version of LoRA with dynamic rank allocation | `target_r`, `init_r`, `beta1`, `beta2` |
| IA3 | Infused Adapter by Inhibiting and Amplifying Inner Activations | `target_modules`, `feedforward_modules` |

Sources:
- [ludwig/models/llm.py:80-736]()
- [ludwig/schema/llms/peft.py:71-490]()
- [ludwig/schema/llms/generation.py:9-337]()

## Model Predictors

Ludwig implements specialized predictors for each model type to handle the prediction workflow:

```mermaid
classDiagram
    class BasePredictor {
        +batch_predict()
        +predict_single()
        +batch_evaluation()
        +batch_collect_activations()
        +shutdown()
    }
    
    BasePredictor <|-- Predictor
    BasePredictor <|-- LlmPredictor
    BasePredictor <|-- LlmFineTunePredictor
    
    class Predictor {
        +batch_predict()
        +batch_evaluation()
        +_predict_on_inputs()
    }
    
    class LlmPredictor {
        +_predict_on_inputs()
    }
    
    class LlmFineTunePredictor {
        +batch_evaluation()
    }
    
    note for LlmPredictor "Used for inference\nwith LLM models"
    note for LlmFineTunePredictor "Used for fine-tuning\nLLM models"
    note for Predictor "Used for ECD and GBM models"
```

The predictors handle different aspects of the prediction flow:

1. **Predictor**: Used for ECD and GBM models, handles standard prediction logic
2. **LlmPredictor**: Specialized for generating text with LLM models
3. **LlmFineTunePredictor**: Specialized for LLM fine-tuning

Sources:
- [ludwig/models/predictor.py:36-531]()

## Distributed Training Support

Ludwig supports distributed training across multiple devices and nodes using different backends and strategies:

```mermaid
graph TD
    subgraph "Distributed Backends"
        LB["Local Backend"]
        RB["Ray Backend"]
        DB["Dask Backend"]
    end
    
    subgraph "Distributed Strategies"
        LS["LocalStrategy"]
        DDP["DistributedDataParallel"]
        DS["DeepSpeed"]
        HVD["Horovod"]
    end
    
    subgraph "Model Compatibility"
        ECD["ECD"]
        LLM["LLM"]
        GBM["GBM"]
    end
    
    LB --> LS
    RB --> DDP
    RB --> DS
    DB --> HVD
    
    LS --> ECD
    LS --> LLM
    LS --> GBM
    
    DDP --> ECD
    DDP --> LLM
    DS --> LLM
    HVD --> ECD
```

The `DistributedStrategy` class is the base interface for all distributed training implementations, handling model and optimizer preparation, gradient updates, and inter-process communication.

Sources:
- [ludwig/distributed/base.py:24-269]()

## MLflow Integration

Ludwig models can be exported to MLflow for tracking, model registry, and deployment:

```mermaid
graph TD
    subgraph "Ludwig Models"
        ECD["ECD Model"]
        LLM["LLM Model"]
        GBM["GBM Model"]
    end
    
    subgraph "MLflow Integration"
        CB["MlflowCallback"]
        ML["MLflow Logger"]
        MR["Model Registry"]
    end
    
    subgraph "Exported Artifacts"
        MC["Model Configuration"]
        MW["Model Weights"]
        MT["Metrics & Metadata"]
    end
    
    ECD --> CB
    LLM --> CB
    GBM --> CB
    
    CB --> ML
    ML --> MC
    ML --> MW
    ML --> MT
    
    ML --> MR
```

The MLflow integration allows:
1. Tracking experiments with metrics and parameters
2. Storing model artifacts
3. Registering models for deployment
4. Loading models for inference

Sources:
- [ludwig/contribs/mlflow/__init__.py:38-216]()
- [ludwig/contribs/mlflow/model.py:42-314]()

## Summary

Ludwig provides three main model architectures:

1. **ECD**: The default flexible architecture for multi-modal inputs and outputs
2. **LLM**: For working with large language models with support for inference and fine-tuning
3. **GBM**: Tree-based models for tabular data

Each architecture is designed to handle specific types of data and use cases while maintaining a consistent API through the Ludwig framework. The architecture selection is specified through the `model_type` parameter in the configuration.

---

# Page: Encoder-Combiner-Decoder (ECD) Architecture

# Encoder-Combiner-Decoder (ECD) Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/contribs/mlflow/__init__.py](ludwig/contribs/mlflow/__init__.py)
- [ludwig/contribs/mlflow/model.py](ludwig/contribs/mlflow/model.py)
- [ludwig/distributed/base.py](ludwig/distributed/base.py)
- [ludwig/models/ecd.py](ludwig/models/ecd.py)
- [ludwig/models/predictor.py](ludwig/models/predictor.py)
- [tests/integration_tests/test_mlflow.py](tests/integration_tests/test_mlflow.py)

</details>



The Encoder-Combiner-Decoder (ECD) architecture is the primary model architecture in Ludwig, designed to provide a flexible framework for multi-modal learning tasks. This document describes the ECD architecture's components, data flow, implementation details, and usage. For information about other model architectures like Large Language Models (LLMs) or Gradient Boosted Machines (GBMs), see [Large Language Models (LLMs)](#5.2) and [Gradient Boosted Machines (GBMs)](#5.3) respectively.

## Overview

The ECD architecture follows a modular design pattern that can handle diverse feature types by breaking down the model into three core components:

1. **Encoders**: Transform input features of various types (text, image, numerical, etc.) into vector representations
2. **Combiner**: Aggregates the encoded representations from different input features
3. **Decoders**: Transform the combined representation into predictions for different output feature types

This architecture allows Ludwig to handle multi-modal inputs and multi-task outputs in a unified framework.

```mermaid
graph TD
    subgraph "Encoder-Combiner-Decoder Architecture"
        direction TB
        
        subgraph "Encoders"
            E1["TextEncoder"] --> ER1["Encoded Representation 1"]
            E2["ImageEncoder"] --> ER2["Encoded Representation 2"]
            E3["CategoryEncoder"] --> ER3["Encoded Representation 3"]
            EN["..."] --> ERN["..."]
        end
        
        subgraph "Combiner"
            ER1 --> C["Combiner"]
            ER2 --> C
            ER3 --> C
            ERN --> C
            C --> CR["Combined Representation"]
        end
        
        subgraph "Decoders"
            CR --> D1["TextDecoder"]
            CR --> D2["CategoryDecoder"]
            CR --> D3["NumericDecoder"]
            CR --> DN["..."]
            
            D1 --> O1["Text Output"]
            D2 --> O2["Category Output"]  
            D3 --> O3["Numeric Output"]
            DN --> ON["..."]
        end
    end
```

Sources: [ludwig/models/ecd.py:24-58]()

## Core Components

### Encoders

Encoders are responsible for transforming raw input features into vector representations that can be processed by the combiner. Each input feature type (text, image, numeric, etc.) has its own specialized encoder implementation.

- Encoders process individual features independently
- They handle feature-specific preprocessing and transformation
- They output fixed-size vector representations or sequences of vectors

The ECD model constructs encoders during initialization based on the input feature configurations:

```python
self.input_features.update(self.build_inputs(input_feature_configs=self.config_obj.input_features))
```

Sources: [ludwig/models/ecd.py:40-46]()

### Combiner

The combiner aggregates the encoded representations from all input features into a single combined representation. This component is critical for multi-modal learning as it merges information from diverse input types.

- Takes multiple encoded representations as input
- Outputs a unified representation for decoding
- Different combiner types implement various strategies for merging representations

The ECD model creates the combiner during initialization using the specified combiner configuration:

```python
self.combiner = create_combiner(self.config_obj.combiner, input_features=self.input_features)
```

Sources: [ludwig/models/ecd.py:48-50]()

### Decoders

Decoders transform the combined representation into predictions for different output feature types. Each output feature type has its specific decoder implementation.

- Each decoder is specialized for a particular output feature type
- Decoders can handle dependencies between output features
- They generate predictions in the appropriate format for each feature

The ECD model constructs decoders during initialization based on the output feature configurations:

```python
self.output_features.update(
    self.build_outputs(output_feature_configs=self.config_obj.output_features, combiner=self.combiner)
)
```

Sources: [ludwig/models/ecd.py:52-55]()

## Data Flow in ECD

The ECD architecture processes data through a sequential flow from inputs to outputs:

```mermaid
flowchart TD
    subgraph "ECD Data Flow"
        I["Inputs"] --> |"encode()"| EO["Encoder Outputs"]
        EO --> |"combine()"| CO["Combiner Output"]
        CO --> |"decode()"| DO["Decoder Outputs"]
        DO --> P["Predictions"]
    end
```

### 1. Encoding Phase

During the encoding phase:
- Each input feature is processed by its corresponding encoder
- Inputs are converted to tensors if needed
- Encoder outputs are collected in a dictionary

```python
# From forward method
encoder_outputs = self.encode(inputs)
```

Implementation details:

```python
def encode(self, inputs):
    # Convert inputs to tensors
    for input_feature_name, input_values in inputs.items():
        if not isinstance(input_values, torch.Tensor):
            inputs[input_feature_name] = torch.from_numpy(input_values)
        else:
            inputs[input_feature_name] = input_values

    encoder_outputs = {}
    for input_feature_name, input_values in inputs.items():
        encoder = self.input_features.get(input_feature_name)
        encoder_output = encoder(input_values)
        encoder_outputs[input_feature_name] = encoder_output

    return encoder_outputs
```

Sources: [ludwig/models/ecd.py:72-91]()

### 2. Combining Phase

During the combining phase:
- All encoder outputs are passed to the combiner
- The combiner merges these representations
- A single combined representation is produced

```python
# From forward method
combiner_outputs = self.combine(encoder_outputs)
```

Implementation:

```python
def combine(self, encoder_outputs):
    return self.combiner(encoder_outputs)
```

Sources: [ludwig/models/ecd.py:93-94]()

### 3. Decoding Phase

During the decoding phase:
- The combined representation is fed to each output feature's decoder
- Decoders may use targets for training
- Each decoder produces its output predictions
- Outputs from all decoders are collected

```python
# From forward method
decoder_outputs = self.decode(combiner_outputs, targets, mask)
```

Implementation:

```python
def decode(self, combiner_outputs, targets, mask):
    # Invoke output features
    output_logits = {}
    output_last_hidden = {}
    for output_feature_name, output_feature in self.output_features.items():
        # Use the presence or absence of targets to signal training or prediction
        target = targets[output_feature_name] if targets is not None else None
        decoder_outputs = output_feature(combiner_outputs, output_last_hidden, mask=mask, target=target)

        # Add decoder outputs to overall output dictionary
        for decoder_output_name, tensor in decoder_outputs.items():
            output_feature_utils.set_output_feature_tensor(
                output_logits, output_feature_name, decoder_output_name, tensor
            )

        # Save the hidden state of the output feature (for feature dependencies)
        output_last_hidden[output_feature_name] = decoder_outputs["last_hidden"]
    return output_logits
```

Sources: [ludwig/models/ecd.py:96-113]()

## Model Processing Flow

The model's forward method orchestrates the entire data flow:

```mermaid
sequenceDiagram
    participant I as Inputs
    participant E as Encoders
    participant C as Combiner
    participant D as Decoders
    participant P as Predictions
    
    I->>E: Raw features
    E->>C: Encoded representations
    C->>D: Combined representation
    D->>P: Output predictions
    
    Note over I,E: encode() method
    Note over E,C: combine() method
    Note over C,D: decode() method
    Note over I,P: forward() method
```

The forward method implementation:

```python
def forward(self, inputs, mask=None):
    """Forward pass of the model.

    Args:
        inputs: Inputs to the model. Can be a dictionary of input names to
            input tensors or a tuple of (inputs, targets) where inputs is
            a dictionary of input names to input tensors and targets is a
            dictionary of target names to target tensors.
        mask: A mask for the inputs.

    Returns:
        A dictionary of output {feature name}::{tensor_name} -> output tensor.
    """
    if isinstance(inputs, tuple):
        inputs, targets = inputs
        # Convert targets to tensors
        for target_feature_name, target_value in targets.items():
            if not isinstance(target_value, torch.Tensor):
                targets[target_feature_name] = torch.from_numpy(target_value)
            else:
                targets[target_feature_name] = target_value
    else:
        targets = None

    assert list(inputs.keys()) == self.input_features.keys()

    encoder_outputs = self.encode(inputs)
    combiner_outputs = self.combine(encoder_outputs)
    decoder_outputs = self.decode(combiner_outputs, targets, mask)

    # Compute the number of used tokens
    decoder_outputs[USED_TOKENS] = get_used_tokens_for_ecd(inputs, targets)
    return decoder_outputs
```

Sources: [ludwig/models/ecd.py:115-154]()

## ECD Integration with Ludwig Framework

The ECD architecture is deeply integrated with the Ludwig framework:

```mermaid
graph LR
    subgraph "Ludwig Framework Integration"
        LM["LudwigModel API"] --> ECD["ECD Model"]
        ECD --> Pred["Predictor"]
        Pred --> Eval["Evaluation"]
        
        ECD --> Train["Trainer"]
        Train --> Dist["Distributed Strategy"]
        
        ECD <--> Save["Model Persistence"]
        
        ECD --> MLflow["MLflow Integration"]
    end
```

### Model Persistence

The ECD model provides methods for saving and loading models:

```python
def save(self, save_path):
    """Saves the model to the given path."""
    weights_save_path = os.path.join(save_path, MODEL_WEIGHTS_FILE_NAME)
    torch.save(self.state_dict(), weights_save_path)

def load(self, save_path):
    """Loads the model from the given path."""
    weights_save_path = os.path.join(save_path, MODEL_WEIGHTS_FILE_NAME)
    device = torch.device(get_torch_device())
    with open_file(weights_save_path, "rb") as f:
        state_dict = torch.load(f, map_location=device)
        self.load_state_dict(update_state_dict(state_dict))
```

Sources: [ludwig/models/ecd.py:160-171]()

### Prediction and Evaluation

The ECD model is used by the Predictor class for making predictions and evaluations:

```python
@register_predictor([MODEL_ECD, MODEL_GBM])
class Predictor(BasePredictor):
    # ...
    def _predict(self, batch: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
        """Predict a batch of data."""
        inputs = {
            i_feat.feature_name: torch.from_numpy(np.array(batch[i_feat.proc_column], copy=True)).to(self.device)
            for i_feat in self.model.input_features.values()
        }

        outputs = self._predict_on_inputs(inputs)
        return self.model.outputs_to_predictions(outputs)
    
    def _predict_on_inputs(self, inputs: Dict) -> Dict:
        return self.dist_model(inputs)
```

Sources: [ludwig/models/predictor.py:81-337]()

### Distributed Training

The ECD model supports distributed training through various distributed strategies:

```python
class DistributedStrategy(ABC):
    """Interface that wraps a distributed training framework (Horovod, DDP)."""
    
    @abstractmethod
    def prepare(
        self,
        model: nn.Module,
        trainer_config: ECDTrainerConfig,
        base_learning_rate: float,
    ) -> tuple[nn.Module, Optimizer]:
        """Modifies the model to support distributed training and creates the optimizer."""
        pass
```

Sources: [ludwig/distributed/base.py:24-39]()

### Integration with MLflow

The ECD model can be tracked and served through MLflow:

```python
def log_saved_model(lpath):
    """Log a saved Ludwig model as an MLflow artifact."""
    log_model(
        _CopyModel(lpath),
        artifact_path=MODEL_FILE_NAME,
    )
```

Sources: [ludwig/contribs/mlflow/model.py:290-299]()

## ECD vs Other Model Architectures

Ludwig supports multiple model types, with ECD being the primary architecture:

| Model Type | Architecture | Use Cases | Strengths |
|------------|--------------|-----------|-----------|
| ECD | Encoder-Combiner-Decoder | Multi-modal, multi-task learning | Flexibility, feature type handling |
| LLM | Pre-trained language models | NLP tasks, text generation | Transfer learning, powerful text capabilities |
| GBM | Gradient boosted trees | Tabular data, regression, classification | Efficiency with structured data |

The ECD model type is defined by:

```python
@staticmethod
def type() -> str:
    return MODEL_ECD
```

Sources: [ludwig/models/ecd.py:25-27](), [ludwig/contribs/mlflow/__init__.py:18-216]()

## Summary

The ECD architecture provides a flexible framework for handling multi-modal inputs and multi-task outputs within Ludwig. Its modular design allows for:

1. Processing different types of input features through specialized encoders
2. Combining representations from diverse sources through the combiner
3. Generating outputs for different types of prediction tasks through specialized decoders

This architecture is the foundation of Ludwig's ability to handle diverse machine learning tasks with a unified, declarative approach.

---

# Page: Large Language Models (LLMs)

# Large Language Models (LLMs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/config_validation/checks.py](ludwig/config_validation/checks.py)
- [ludwig/constants.py](ludwig/constants.py)
- [ludwig/models/llm.py](ludwig/models/llm.py)
- [ludwig/modules/training_hooks.py](ludwig/modules/training_hooks.py)
- [ludwig/schema/llms/base_model.py](ludwig/schema/llms/base_model.py)
- [ludwig/schema/llms/generation.py](ludwig/schema/llms/generation.py)
- [ludwig/schema/llms/model_parameters.py](ludwig/schema/llms/model_parameters.py)
- [ludwig/schema/llms/peft.py](ludwig/schema/llms/peft.py)
- [ludwig/schema/metadata/configs/llm.yaml](ludwig/schema/metadata/configs/llm.yaml)
- [ludwig/schema/model_types/base.py](ludwig/schema/model_types/base.py)
- [ludwig/schema/model_types/utils.py](ludwig/schema/model_types/utils.py)
- [ludwig/utils/llm_utils.py](ludwig/utils/llm_utils.py)
- [requirements_llm.txt](requirements_llm.txt)
- [tests/integration_tests/test_llm.py](tests/integration_tests/test_llm.py)
- [tests/ludwig/config_validation/test_checks.py](tests/ludwig/config_validation/test_checks.py)
- [tests/ludwig/schema/test_model_config.py](tests/ludwig/schema/test_model_config.py)
- [tests/ludwig/utils/test_llm_utils.py](tests/ludwig/utils/test_llm_utils.py)

</details>



This document covers Ludwig's integration with Large Language Models (LLMs), describing the architecture, configuration options, fine-tuning capabilities, and inference mechanisms. Ludwig provides a streamlined interface for working with pretrained LLMs from HuggingFace, supporting both zero-shot/few-shot prediction and Parameter-Efficient Fine-Tuning (PEFT) methods.

## Architecture Overview

Ludwig implements LLMs through a specialized `LLM` class that inherits from `BaseModel`. This class manages the loading of pretrained models, tokenization, fine-tuning with adapters, and text generation.

```mermaid
graph TD
    User(("User")) --> |"YAML Config"| Config["LLMModelConfig"]
    User --> |"Dataset"| Dataset["Text Data"]
    
    Config --> BaseModel["base_model"]
    Config --> Adapter["adapter (optional)"]
    Config --> GenConfig["generation"]
    Config --> Quant["quantization (optional)"]
    
    BaseModel --> LLM["LLM Class"]
    Adapter --> LLM
    GenConfig --> LLM
    Quant --> LLM
    
    Dataset --> Preprocessing["Text Preprocessing"]
    Preprocessing --> InputIDs["Input IDs"]
    
    LLM --> Tokenizer["HFTokenizer"]
    InputIDs --> LLM
    
    LLM --> |"forward()"| Logits["Text Logits"]
    LLM --> |"generate()"| GenTokens["Generated Tokens"]
    
    Logits --> OutputFeature["Output Feature Decoder"]
    OutputFeature --> Predictions["Predictions"]
    GenTokens --> DecodedText["Decoded Text"]
```

Sources:
- [ludwig/models/llm.py:80-103]()
- [ludwig/constants.py:276-280]()
- [ludwig/utils/llm_utils.py:33-65]()

## Supported Models

Ludwig supports a wide range of pretrained models through both preset names and direct HuggingFace paths:

| Preset Name | HuggingFace Path |
|-------------|------------------|
| llama-2-7b | meta-llama/Llama-2-7b-hf |
| llama-2-13b | meta-llama/Llama-2-13b-hf |
| llama-2-70b | meta-llama/Llama-2-70b-hf |
| mistral-7b | mistralai/Mistral-7B-v0.1 |
| mixtral-8x7b | mistralai/Mixtral-8x7B-v0.1 |
| opt-350m | facebook/opt-350m |
| phi-2 | microsoft/phi-2 |

Models are loaded using the `load_pretrained_from_config()` utility function, which handles quantization and model-specific parameters.

Sources:
- [ludwig/schema/llms/base_model.py:19-62]()
- [ludwig/utils/llm_utils.py:33-65]()

## Configuration

The LLM model in Ludwig is configured through several key components:

```yaml
model_type: llm
base_model: "llama-2-7b"  # or any HuggingFace model path

input_features:
  - name: input_text
    type: text

output_features:
  - name: output_text
    type: text

generation:
  temperature: 0.7
  max_new_tokens: 256
  top_p: 0.95
  num_beams: 1
```

Important configuration sections include:

- `base_model`: Specifies the pretrained model to use
- `input_features`/`output_features`: Must include one text input feature and one output feature
- `generation`: Controls text generation parameters
- `adapter`: Optional configuration for fine-tuning adapters
- `quantization`: Optional quantization parameters

Sources:
- [ludwig/schema/model_types/utils.py:306-325]()
- [ludwig/config_validation/checks.py:465-507]()
- [ludwig/schema/llms/generation.py:9-43]()

## Text Generation

The LLM class provides a `generate()` method for text generation, which utilizes HuggingFace's generation capabilities with configurable parameters:

```mermaid
sequenceDiagram
    participant C as "Ludwig API"
    participant M as "LLM Model"
    participant T as "Tokenizer"
    participant G as "HF Generator"
    
    C->>M: predict(dataset)
    M->>T: tokenizer.encode(input_text)
    T->>M: input_ids
    M->>M: remove_left_padding()
    
    Note over M,G: Prepare for generation
    
    M->>G: model.generate(input_ids, generation_config)
    G->>G: Generate tokens
    G->>M: Return sequences
    
    M->>T: tokenizer.decode(sequences)
    M->>C: Return predictions
```

Key generation parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| temperature | Controls randomness (higher = more diverse) | 0.1 |
| max_new_tokens | Maximum tokens to generate | 32 |
| top_k | Number of highest probability tokens to consider | 50 |
| top_p | Cumulative probability threshold for sampling | 1.0 |
| num_beams | Number of beams for beam search | 1 |
| do_sample | Whether to use sampling vs. greedy decoding | True |

Sources:
- [ludwig/models/llm.py:308-359]()
- [ludwig/schema/llms/generation.py:9-143]()
- [tests/integration_tests/test_llm.py:166-184]()

## Fine-tuning with Adapters

Ludwig supports Parameter-Efficient Fine-Tuning (PEFT) of LLMs through various adapter methods, which allow updating only a small subset of model parameters:

```mermaid
flowchart TD
    Config["Ludwig Config with adapter"] --> |"LudwigModel(config)"| Model["LudwigModel"]
    
    Model --> |"model.prepare_for_training()"| PrepModel["Prepare Model"]
    PrepModel --> |"initialize_adapter()"| AdapterInit["Initialize Adapter"]
    AdapterInit --> PEFT["PEFT Model"]
    
    Dataset["Training Dataset"] --> |"model.train(dataset)"| Training["Fine-tuning"]
    PEFT --> Training
    
    Training --> |"Save"| SavedModel["Saved Model"]
    SavedModel --> |"Optional: merge_and_unload()"| MergedModel["Merged Model"]
```

### Supported Adapter Methods

1. **LoRA (Low-Rank Adaptation)**
   ```yaml
   adapter:
     type: lora
     r: 8  # Rank of update matrices
     dropout: 0.05
     target_modules: ["q_proj", "k_proj", "v_proj"]
     use_rslora: false  # Rank-Stabilized LoRA
     use_dora: false    # Weight-Decomposed Low-Rank Adaptation
   ```

2. **AdaLoRA (Adaptive Low-Rank Adaptation)**
   ```yaml
   adapter:
     type: adalora
     init_r: 12
     beta1: 0.85
   ```

3. **IA3 (Infused Adapter by Inhibiting and Amplifying Inner Activations)**
   ```yaml
   adapter:
     type: ia3
     target_modules: ["q_proj", "v_proj"]
     feedforward_modules: ["down_proj"]
   ```

### Merging Adapters

After fine-tuning, adapters can be merged into the base model:

```yaml
adapter:
  type: lora
  r: 8
  postprocessor:
    merge_adapter_into_base_model: true
    progressbar: true
```

This combines adapter weights with the base model weights, creating a single model for inference.

Sources:
- [ludwig/schema/llms/peft.py:70-176]()
- [ludwig/models/llm.py:191-207]()
- [ludwig/models/llm.py:375-388]()
- [tests/integration_tests/test_llm.py:397-432]()

## Quantization

Ludwig supports model quantization to reduce memory usage and speed up inference:

```yaml
quantization:
  bits: 8  # 4 or 8
  bnb_4bit_compute_dtype: "float16"
```

Quantization can be combined with LoRA for QLoRA (Quantized LoRA) fine-tuning, which is particularly useful for large models on limited hardware.

```mermaid
flowchart TD
    Config["Config with quantization"] --> |"load_pretrained_from_config()"| Model["Quantized Model"]
    Model --> |"bits=4/8"| QLoRA["4-bit/8-bit Model"]
    
    Adapter["LoRA adapter"] --> PEFT["PEFT Fine-tuning"]
    QLoRA --> PEFT
    
    PEFT --> |"save_dequantized_base_model()"| Dequantize["Dequantized Model"]
    PEFT --> |"save()"| QuantizedWithAdapter["Quantized Model + Adapter"]
```

The `save_dequantized_base_model()` method allows converting quantized models back to higher precision when needed.

Sources:
- [ludwig/utils/llm_utils.py:39-48]()
- [ludwig/models/llm.py:214-217]()
- [ludwig/models/llm.py:586-632]()
- [tests/integration_tests/test_llm.py:633-677]()

## Advanced Features

### NEFTune Support

Ludwig implements NEFTune (Noisy Embeddings for Tuning) for improved instruction fine-tuning:

```yaml
model_parameters:
  neftune_noise_alpha: 5  # Controls noise added to embeddings
```

This technique adds controlled noise to input embeddings during training, which can improve model performance, particularly for instruction following.

### Context Length and Management

The `LLM` class automatically detects the maximum context length supported by the model. When processing inputs, it handles padding and truncation to ensure compatibility:

```python
self.context_len = get_context_len(self.model_config)
self.global_max_sequence_length = min(
    config_obj.preprocessing.global_max_sequence_length or self.context_len, 
    self.context_len
)
```

During generation, the system handles context length constraints automatically:

```python
max_input_length = self.context_len - self.max_new_tokens - 8
```

Sources:
- [ludwig/modules/training_hooks.py:60-103]()
- [ludwig/models/llm.py:104-116]()
- [ludwig/models/llm.py:716-730]()

## Use Cases

Ludwig supports various LLM use cases:

### Text Generation

```yaml
model_type: llm
base_model: "llama-2-7b"
input_features:
  - name: question
    type: text
output_features:
  - name: answer
    type: text
    decoder:
      type: text_extractor
```

### Zero-shot Classification

```yaml
model_type: llm
base_model: "llama-2-7b"
prompt:
  task: "Classify the sentiment as positive, negative, or neutral."
input_features:
  - name: review
    type: text
output_features:
  - name: sentiment
    type: category
    decoder:
      type: category_extractor
      match:
        positive: {type: "contains", value: "positive"}
        negative: {type: "contains", value: "negative"}
        neutral: {type: "contains", value: "contains", value: "neutral"}
```

### Few-shot Learning

```yaml
model_type: llm
base_model: "llama-2-7b"
prompt:
  retrieval:
    type: random
    k: 3  # Number of examples to include
  task: "Given the sample input, classify the sentiment."
```

Sources:
- [tests/integration_tests/test_llm.py:128-166]()
- [tests/integration_tests/test_llm.py:195-247]()
- [tests/integration_tests/test_llm.py:257-324]()

## Limitations and Constraints

When working with LLMs in Ludwig, be aware of these limitations:

1. Only one text input feature is supported
2. For fine-tuning, the output feature must be a text feature
3. Some adapter methods require specific hardware (e.g., CUDA)
4. 4-bit quantized models cannot be merged with adapters

Ludwig performs validation on your configuration to ensure these requirements are met:

```python
if config.model_type != MODEL_LLM:
    return

if len(config.input_features) == 1 and config.input_features[0].type == TEXT:
    return
else:
    raise ConfigValidationError("LLM requires exactly one text input feature.")
```

Sources:
- [ludwig/config_validation/checks.py:465-507]()
- [tests/ludwig/config_validation/test_checks.py:286-316]()
- [ludwig/schema/model_types/utils.py:306-325]()

---

# Page: Gradient Boosted Machines (GBMs)

# Gradient Boosted Machines (GBMs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/models/gbm.py](ludwig/models/gbm.py)
- [ludwig/schema/trainer.py](ludwig/schema/trainer.py)
- [ludwig/trainers/trainer.py](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py](ludwig/trainers/trainer_lightgbm.py)
- [ludwig/utils/trainer_utils.py](ludwig/utils/trainer_utils.py)
- [tests/integration_tests/test_gbm.py](tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_model_save_and_load.py](tests/integration_tests/test_model_save_and_load.py)
- [tests/integration_tests/test_trainer.py](tests/integration_tests/test_trainer.py)
- [tests/ludwig/utils/test_trainer_utils.py](tests/ludwig/utils/test_trainer_utils.py)

</details>



This document provides a comprehensive overview of Gradient Boosted Machines (GBMs) in Ludwig. It covers how GBMs are implemented, configured, trained, and used within the Ludwig framework as an alternative model type to the default Encoder-Combiner-Decoder (ECD) architecture. For information about the default ECD architecture, see [Encoder-Combiner-Decoder (ECD) Architecture](#5.1). For information about Large Language Models integration, see [Large Language Models (LLMs)](#5.2).

## Overview

Ludwig provides seamless integration with LightGBM for training GBM models. GBMs are particularly well-suited for tabular data and offer competitive performance with simpler training requirements compared to deep learning approaches. Ludwig abstracts the underlying LightGBM implementation, allowing users to leverage the power of gradient boosting while maintaining the same declarative interface used for other model types.

```mermaid
graph TD
    subgraph "Ludwig Framework"
        Model["LudwigModel API"]
        Model --> ModelTypeSelection["Model Type Selection"]
        ModelTypeSelection -->|model_type: gbm| GBM["GBM Model"]
        ModelTypeSelection -->|model_type: ecd| ECD["ECD Model"]
        ModelTypeSelection -->|model_type: llm| LLM["LLM Model"]
        
        GBM --> LightGBMTrainer["LightGBMTrainer"]
        LightGBMTrainer --> LGBM["LightGBM Library"]
        
        GBM --> Hummingbird["Hummingbird Compilation"]
        Hummingbird --> TorchModel["PyTorch Model"]
    end
```

Sources:
- [ludwig/models/gbm.py:20-50](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)
- [ludwig/trainers/trainer_lightgbm.py:60-70](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/trainers/trainer_lightgbm.py)

## Architecture

The GBM implementation in Ludwig consists of several key components, as illustrated below:

```mermaid
graph TD
    Config["GBM Configuration"] --> Model["GBM Model Class"]
    Model --> InputFeatures["Input Features"]
    Model --> OutputFeatures["Output Features"]
    Model --> LGBMModel["LightGBM Model"]
    
    InputFeatures --> |"Encode Features"| FeatureProcessing["Feature Processing"]
    FeatureProcessing --> |"Forward Pass"| Training["Training Process"]
    Training --> |"Update"| LGBMModel
    
    LGBMModel --> |"Optional"| HummingbirdCompilation["Hummingbird Compilation"]
    HummingbirdCompilation --> TorchModule["PyTorch Module"]
    
    LGBMModel --> |"Inference"| Prediction["Prediction"]
    TorchModule --> |"Optimized Inference"| Prediction
    Prediction --> OutputLogits["Output Logits"]
    
    subgraph "Save/Load Workflow"
        ModelSave["Save GBM Model"]
        ModelLoad["Load GBM Model"] 
    end
    
    LGBMModel --> ModelSave
    ModelSave --> |"joblib.dump"| SavedModel["Saved Model File"]
    SavedModel --> |"joblib.load"| ModelLoad
    ModelLoad --> LGBMModel
```

Sources:
- [ludwig/models/gbm.py:24-217](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)
- [ludwig/trainers/trainer_lightgbm.py:64-167](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/trainers/trainer_lightgbm.py)

### GBM Model Class

The `GBM` class in Ludwig extends the `BaseModel` class and implements a gradient boosting machine model using LightGBM. It handles input and output feature processing, model training, and inference.

Key responsibilities of the `GBM` class include:
- Building input and output feature interfaces
- Managing the LightGBM model instance
- Providing forward pass functionality
- Supporting model saving and loading
- Allowing for optional Hummingbird compilation for performance optimization

Sources:
- [ludwig/models/gbm.py:24-217](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)

## Configuration

The GBM trainer in Ludwig is configured using the `GBMTrainerConfig` class, which extends `BaseTrainerConfig`. This class defines all the parameters that can be used to customize the GBM training process.

### Basic Configuration

To use a GBM model in Ludwig, you need to specify `"model_type": "gbm"` in your model configuration:

```python
config = {
    "model_type": "gbm",
    "input_features": [...],
    "output_features": [...],
    "trainer": {
        # GBM-specific parameters
        "learning_rate": 0.03,
        "num_boost_round": 1000,
        # Additional parameters...
    }
}
```

### GBM Training Parameters

The following table summarizes the key parameters available for configuring GBMs in Ludwig:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | 0.03 | Learning rate for the GBM trainer |
| `num_boost_round` | 1000 | Number of boosting rounds to perform |
| `boosting_rounds_per_checkpoint` | 50 | Number of boosting rounds per checkpoint/evaluation round |
| `boosting_type` | "gbdt" | Type of boosting algorithm ("gbdt", "dart") |
| `tree_learner` | "serial" | Type of tree learner ("serial", "feature", "data", "voting") |
| `max_depth` | 18 | Maximum depth of a tree |
| `num_leaves` | 82 | Number of leaves in each tree |
| `min_data_in_leaf` | 20 | Minimum number of samples in a leaf |
| `drop_rate` | 0.1 | Dropout rate (used with "dart" boosting type) |
| `feature_fraction` | 0.75 | Fraction of features to use in each tree |
| `bagging_fraction` | 0.8 | Fraction of data to use for bagging |
| `bagging_freq` | 1 | Frequency of bagging |
| `lambda_l1` | 0.25 | L1 regularization factor |
| `lambda_l2` | 0.2 | L2 regularization factor |

Sources:
- [ludwig/schema/trainer.py:474-741](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/schema/trainer.py)

## Training Process

The training process for GBM models in Ludwig is handled by the `LightGBMTrainer` class. This class manages the creation of LightGBM datasets, boosting rounds, parameter updates, and evaluation.

```mermaid
sequenceDiagram
    participant User
    participant LudwigModel
    participant LightGBMTrainer
    participant GBM
    participant LGBM as "LightGBM Library"
    
    User->>LudwigModel: train(dataset, config)
    LudwigModel->>LightGBMTrainer: train(...)
    
    LightGBMTrainer->>LightGBMTrainer: _construct_lgb_params()
    LightGBMTrainer->>LightGBMTrainer: _construct_lgb_datasets()
    
    loop For each checkpoint
        LightGBMTrainer->>LightGBMTrainer: _train_loop()
        LightGBMTrainer->>LightGBMTrainer: train_step()
        LightGBMTrainer->>LGBM: gbm_sklearn_cls.fit()
        LGBM-->>LightGBMTrainer: return trained model
        
        LightGBMTrainer->>GBM: model.update_metrics()
        
        LightGBMTrainer->>LightGBMTrainer: run_evaluation()
        
        alt validation set available
            LightGBMTrainer->>LightGBMTrainer: check_progress_on_validation()
            
            alt improved performance
                LightGBMTrainer->>GBM: model.save()
            end
            
            alt early stopping criteria met
                LightGBMTrainer-->>LudwigModel: return early
            end
        else no validation set
            LightGBMTrainer->>GBM: model.save()
        end
    end
    
    LightGBMTrainer-->>LudwigModel: return results
    LudwigModel-->>User: return training_stats, preprocessed_data, output_directory
```

Sources:
- [ludwig/trainers/trainer_lightgbm.py:347-621](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/trainers/trainer_lightgbm.py)

### Training Steps

1. **Parameter Construction**: The trainer constructs LightGBM parameters based on the provided configuration.
2. **Dataset Creation**: Training, validation, and test datasets are converted to LightGBM's dataset format.
3. **Training Loop**: The model is trained in a series of boosting rounds, with periodic evaluation.
4. **Evaluation**: After each checkpoint (a set number of boosting rounds), the model is evaluated on training, validation, and test sets.
5. **Early Stopping**: If validation performance does not improve for a specified number of rounds, training can be halted early.
6. **Model Saving**: The best model (based on validation performance) is saved.

Sources:
- [ludwig/trainers/trainer_lightgbm.py:506-563](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/trainers/trainer_lightgbm.py)

## Inference and Prediction

The GBM model in Ludwig supports two inference paths:

1. **Native LightGBM**: Using the trained LightGBM model directly for predictions.
2. **Hummingbird-Compiled**: Using a PyTorch model compiled from the LightGBM model via Hummingbird for potentially faster inference.

```mermaid
graph TD
    subgraph "GBM Inference"
        Input["Input Features"] --> Process["Feature Processing"]
        Process --> Decision{"Using Compiled Model?"}
        
        Decision -->|"No"| LGBMInference["LightGBM Inference"]
        Decision -->|"Yes"| HummingbirdInference["Hummingbird/PyTorch Inference"]
        
        LGBMInference --> ConvertTensor["Convert to Tensor"]
        HummingbirdInference --> Logits["Model Logits"]
        ConvertTensor --> Logits
        
        Logits --> OutputLogits["Output Feature Logits"]
        OutputLogits --> Predictions["Final Predictions"]
    end
```

Sources:
- [ludwig/models/gbm.py:74-183](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)

### Forward Pass Process

The GBM model's forward pass processes input features and generates predictions:

1. If using the compiled model (via Hummingbird):
   - Convert inputs to PyTorch tensors
   - Pass tensors through the compiled PyTorch model
   - Reshape outputs based on the output feature type

2. If using the native LightGBM model:
   - Process and stack feature vectors
   - Use the LightGBM model to predict raw scores
   - Convert predictions to PyTorch tensors

Sources:
- [ludwig/models/gbm.py:95-183](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)

## Hummingbird Integration

Ludwig integrates with Hummingbird to optimize GBM inference performance. Hummingbird converts the trained LightGBM model into a PyTorch model, which can provide faster inference, especially on GPU.

### Compilation Process

The `compile` context manager in the GBM class converts the LightGBM model to a PyTorch model:

```python
@contextmanager
def compile(self):
    """Convert the LightGBM model to a PyTorch model and store internally."""
    if self.lgbm_model is None:
        raise ValueError("Model has not been trained yet.")

    try:
        self.compiled_model = convert(
            self.lgbm_model,
            "torch",
            extra_config={
                # explicitly disable post-transform, so we get logits at inference time
                "post_transform": None,
                # return pytorch module only
                "container": False,
            },
        )
        yield
    finally:
        self.compiled_model = None
```

This compilation is temporary by default (activated using a context manager), but is used permanently when converting the model to TorchScript:

```python
def to_torchscript(self, device: Optional[TorchDevice] = None):
    """Converts the ECD model as a TorchScript model."""
    with self.compile():
        # Disable gradient calculation for hummingbird Parameter nodes.
        device = torch.device(get_torch_device())
        self.compiled_model.to(device)
        self.compiled_model.requires_grad_(False)
        trace = super().to_torchscript(device)
    return trace
```

Sources:
- [ludwig/models/gbm.py:74-94](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)
- [ludwig/models/gbm.py:202-211](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)
- [tests/integration_tests/test_gbm.py:199-251](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_gbm.py)

## Supported Features and Tasks

GBMs in Ludwig support various input and output feature types, with some limitations compared to the ECD architecture.

### Supported Input Features

- **Binary Features**: Boolean values
- **Number Features**: Numerical values
- **Category Features**: Categorical values (using passthrough or one-hot encoding)
- **Text Features**: Using TF-IDF vectorization
- **Vector Features**: Pre-encoded vector data

### Supported Output Tasks

- **Binary Classification**: Predicting boolean values
- **Multiclass Classification**: Predicting categorical values
- **Regression**: Predicting numerical values

Sources:
- [tests/integration_tests/test_gbm.py:87-179](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_gbm.py:378-420](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_gbm.py)

## Limitations and Considerations

When using GBM models in Ludwig, consider the following limitations and best practices:

1. **Single Output Feature**: Currently, GBM models only support a single output feature.
2. **Model Size**: GBMs can become quite large with many trees or deep trees. Consider tuning parameters like `num_leaves` and `max_depth`.
3. **Feature Compatibility**: Some advanced feature types supported by ECD models may not work optimally with GBMs.
4. **Random Forest**: The `"rf"` boosting type is not supported due to LightGBM's limitations with model checkpointing.
5. **Feature Names**: Feature names containing JSON special characters are automatically sanitized to be compatible with LightGBM.

Sources:
- [ludwig/models/gbm.py:57-71](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)
- [tests/integration_tests/test_gbm.py:304-317](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_gbm.py:447-464](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_gbm.py)

## Example Usage

Here's an example of how to define a GBM model configuration in Ludwig:

```python
config = {
    "model_type": "gbm",
    "input_features": [
        {"name": "number_input", "type": "number"},
        {"name": "category_input", "type": "category", "encoder": {"type": "passthrough"}}
    ],
    "output_features": [
        {"name": "binary_output", "type": "binary"}
    ],
    "trainer": {
        "num_boost_round": 100,
        "learning_rate": 0.05,
        "boosting_type": "gbdt",
        "tree_learner": "serial",
        "num_leaves": 31,
        "max_depth": 6,
        "feature_fraction": 0.8,
        "bagging_fraction": 0.8,
        "bagging_freq": 5,
        "lambda_l1": 0.1,
        "lambda_l2": 0.1
    }
}

model = LudwigModel(config)
```

Sources:
- [tests/integration_tests/test_gbm.py:87-94](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_gbm.py:232-258](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_gbm.py)

## Model Saving and Loading

GBM models in Ludwig can be saved and loaded using the standard Ludwig API:

```python
# Save the model
model.save('model_path')

# Load the model
loaded_model = LudwigModel.load('model_path')
```

Under the hood, the GBM model saves its LightGBM model using `joblib.dump()` and loads it using `joblib.load()`. This ensures that all boosting trees and their parameters are properly serialized and deserialized.

Sources:
- [ludwig/models/gbm.py:185-213](https://github.com/ludwig-ai/ludwig/blob/master/ludwig/models/gbm.py)
- [tests/integration_tests/test_model_save_and_load.py:215-302](https://github.com/ludwig-ai/ludwig/blob/master/tests/integration_tests/test_model_save_and_load.py)

## Summary

Gradient Boosted Machines (GBMs) in Ludwig provide a powerful alternative to deep learning models for certain tasks, particularly with tabular data. By integrating LightGBM with Ludwig's declarative interface, users can easily define, train, and deploy GBM models while maintaining consistency with Ludwig's workflow.

The integration includes comprehensive configuration options, efficient training and inference pipelines, and performance optimization through Hummingbird compilation. While there are some limitations compared to ECD models, GBMs offer competitive performance and faster training for many common machine learning tasks.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/models/gbm.py](ludwig/models/gbm.py)
- [ludwig/schema/trainer.py](ludwig/schema/trainer.py)
- [ludwig/trainers/trainer.py](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py](ludwig/trainers/trainer_lightgbm.py)
- [ludwig/utils/trainer_utils.py](ludwig/utils/trainer_utils.py)
- [tests/integration_tests/test_gbm.py](tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_model_save_and_load.py](tests/integration_tests/test_model_save_and_load.py)
- [tests/integration_tests/test_trainer.py](tests/integration_tests/test_trainer.py)
- [tests/ludwig/utils/test_trainer_utils.py](tests/ludwig/utils/test_trainer_utils.py)

</details>



The Training System in Ludwig is responsible for orchestrating the model training process, managing optimization, evaluation, checkpointing, and various training-related features. This page documents the architecture and components of Ludwig's training infrastructure, how they interact, and the configurable training options available to users.

For information about the distributed training capabilities, see [Distributed Training](#7). For hyperparameter optimization, see [Hyperparameter Optimization](#6.2).

## Training System Architecture

Ludwig's training system is designed to support multiple model architectures through a flexible and extensible trainer framework. The system consists of several key components that work together to provide a comprehensive training experience.

```mermaid
graph TD
    subgraph "Training System Components"
        TrainerConfig["Trainer Configuration"]
        ProgressTracker["Progress Tracker"]
        BaseTrainer["BaseTrainer"]
        
        Trainer["Trainer (ECD)"]
        LightGBMTrainer["LightGBMTrainer (GBM)"]
        
        Checkpointing["Checkpoint Management"]
        Evaluation["Evaluation"]
        Optimization["Optimization\n(Optimizers, LR Schedulers)"]
        MetricsTracking["Metrics Tracking"]
    end
    
    TrainerConfig --> |"configures"| BaseTrainer
    BaseTrainer --> |"extended by"| Trainer
    BaseTrainer --> |"extended by"| LightGBMTrainer
    
    Trainer --> |"uses"| Checkpointing
    Trainer --> |"performs"| Evaluation
    Trainer --> |"manages"| Optimization
    Trainer --> |"updates"| MetricsTracking
    Trainer --> |"updates"| ProgressTracker
    
    LightGBMTrainer --> |"uses"| Checkpointing
    LightGBMTrainer --> |"performs"| Evaluation
    LightGBMTrainer --> |"updates"| MetricsTracking
    LightGBMTrainer --> |"updates"| ProgressTracker
    
    Evaluation --> |"provides metrics to"| ProgressTracker
```

### Trainer Class Hierarchy

Ludwig provides specialized trainers for different model types, all inheriting from a common `BaseTrainer` class:

```mermaid
classDiagram
    class BaseTrainer {
        +train()
        +evaluation()
        +run_evaluation()
        +check_progress_on_validation()
        +save_checkpoint()
    }
    
    class Trainer {
        +train_step()
        +clip_grads()
        +tune_batch_size()
        +write_eval_summary()
        +write_step_summary()
    }
    
    class LightGBMTrainer {
        +train_step()
        +_train_loop()
        +_construct_lgb_datasets()
        +_construct_lgb_params()
    }
    
    BaseTrainer <|-- Trainer
    BaseTrainer <|-- LightGBMTrainer
```

Sources: [ludwig/trainers/trainer.py:100-102](). [ludwig/trainers/trainer_lightgbm.py:64-66]().

## Training Configuration System

Ludwig's training system is highly configurable through a structured configuration system. This allows users to specify various training parameters like batch sizes, learning rates, optimization strategies, and more.

```mermaid
graph TD
    subgraph "Configuration Components"
        BaseTrainerConfig["BaseTrainerConfig (Abstract)"]
        ECDTrainerConfig["ECDTrainerConfig"]
        GBMTrainerConfig["GBMTrainerConfig"]
        
        OptimizerConfig["OptimizerConfig"]
        LRSchedulerConfig["LRSchedulerConfig"]
        GradientClippingConfig["GradientClippingConfig"]
        ProfilerConfig["ProfilerConfig"]
    end
    
    BaseTrainerConfig --> |"extended by"| ECDTrainerConfig
    BaseTrainerConfig --> |"extended by"| GBMTrainerConfig
    
    ECDTrainerConfig --> |"contains"| OptimizerConfig
    ECDTrainerConfig --> |"contains"| LRSchedulerConfig
    ECDTrainerConfig --> |"contains"| GradientClippingConfig
    ECDTrainerConfig --> |"contains"| ProfilerConfig
```

### Key Configuration Parameters

Below are the key parameters you can configure for the training process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `batch_size` | Number of samples per batch | "auto" (auto-tuned) |
| `effective_batch_size` | Total samples used to compute a gradient update | "auto" |
| `gradient_accumulation_steps` | Number of steps for gradient accumulation | "auto" |
| `learning_rate` | Learning rate for optimization | 0.001 for ECD, 0.03 for GBM |
| `epochs` | Number of training epochs | 100 |
| `train_steps` | Maximum number of training steps | None (use epochs) |
| `early_stop` | Number of evaluations with no improvement before stopping | 5 |
| `steps_per_checkpoint` | Steps between checkpoints | 0 (checkpoint every epoch) |
| `checkpoints_per_epoch` | Number of checkpoints per epoch | 0 |
| `regularization_type` | Type of regularization | "l2" |
| `regularization_lambda` | Regularization strength | 0.0 |
| `validation_metric` | Metric used for validation | Feature-dependent |
| `validation_field` | Field used for validation metric | First output feature |
| `use_mixed_precision` | Enable automatic mixed precision | False |
| `compile` | Enable PyTorch 2.0 model compilation | False |
| `enable_gradient_checkpointing` | Enable gradient checkpointing | False |

Sources: [ludwig/schema/trainer.py:125-126](). [ludwig/schema/trainer.py:174-466]().

## Training Process

The training process in Ludwig follows a well-defined flow, handling batch processing, optimization, evaluation, and checkpointing.

```mermaid
flowchart TD
    Start([Start Training]) --> InitModel["Initialize model, optimizer, scheduler"]
    InitModel --> DatasetSetup["Setup datasets and batching"]
    DatasetSetup --> TuneBatchSize["Auto-tune batch size (if enabled)"]
    TuneBatchSize --> TrainingLoop["Training Loop"]
    
    subgraph "Training Loop"
        EpochStart["Start epoch"] --> BatchStart["Get batch"]
        BatchStart --> TrainStep["Execute train_step (forward + backward)"]
        TrainStep --> StepsCheck{"Checkpoint\ninterval?"}
        StepsCheck -->|"Yes"| Checkpoint["Save checkpoint"]
        StepsCheck -->|"No"| NextBatch["Next batch"]
        Checkpoint --> Evaluate["Evaluate model"]
        Evaluate --> EarlyStopCheck{"Early\nstop?"}
        EarlyStopCheck -->|"Yes"| EndTraining["End training"]
        EarlyStopCheck -->|"No"| NextBatch
        NextBatch --> EpochCheck{"End of\nepoch?"}
        EpochCheck -->|"No"| BatchStart
        EpochCheck -->|"Yes"| EpochEnd["End epoch"]
        EpochEnd --> EpochsCheck{"All epochs\ncomplete?"}
        EpochsCheck -->|"No"| EpochStart
        EpochsCheck -->|"Yes"| EndTraining
    end
    
    EndTraining --> Finalize["Finalize training (save best model)"]
    Finalize --> End([End Training])
```

### Training Step Details

The core of the training process is the `train_step` method in the `Trainer` class, which performs a single training step:

1. Zero gradients
2. Forward pass through the model
3. Compute loss
4. Backward pass (compute gradients)
5. Clip gradients (if configured)
6. Update model parameters
7. Update metrics

For the Encoder-Combiner-Decoder (ECD) model type, the `train_step` method handles automatic mixed precision (AMP) training if enabled, gradient accumulation, and distributed training operations.

Sources: [ludwig/trainers/trainer.py:292-404]().

### Gradient Accumulation

Gradient accumulation allows training with a larger effective batch size than what can fit in memory by accumulating gradients over multiple batches before updating the model parameters. This is particularly useful for large models or when working with limited GPU memory.

```mermaid
sequenceDiagram
    participant Model
    participant Optimizer
    
    loop Gradient Accumulation Steps
        Model->>Model: Forward pass
        Model->>Model: Compute loss
        Model->>Model: Loss = Loss / gradient_accumulation_steps
        Model->>Model: Backward pass (accumulate gradients)
    end
    
    Model->>Optimizer: Apply gradients
    Optimizer->>Model: Update model parameters
    Model->>Model: Zero gradients
```

Sources: [ludwig/trainers/trainer.py:350-351](). [ludwig/schema/trainer.py:280-289]().

## Progress Tracking and Metrics

The training system uses a `ProgressTracker` to monitor and record training progress, metrics, and various statistics throughout the training process.

```mermaid
graph TD
    subgraph "Progress Tracking Components"
        ProgressTracker["ProgressTracker"]
        TrainMetrics["Training Metrics"]
        ValidationMetrics["Validation Metrics"]
        TestMetrics["Test Metrics"]
        Checkpoints["Checkpoint Tracking"]
        TokenUsage["Token Usage Tracking"]
        BestMetrics["Best Metrics"]
    end
    
    ProgressTracker --> |"contains"| TrainMetrics
    ProgressTracker --> |"contains"| ValidationMetrics
    ProgressTracker --> |"contains"| TestMetrics
    ProgressTracker --> |"manages"| Checkpoints
    ProgressTracker --> |"tracks"| TokenUsage
    ProgressTracker --> |"records"| BestMetrics
```

### Key Tracked Information

The `ProgressTracker` maintains a comprehensive record of training progress, including:

- Current training state (epoch, steps, batch size)
- Metrics for train, validation, and test sets
- Best metrics achieved during training
- Checkpointing history
- Learning rate and batch size adaptation history
- Token usage statistics (for LLMs)

Sources: [ludwig/utils/trainer_utils.py:97-358]().

## Evaluation and Checkpointing

Ludwig's training system performs periodic evaluation on train, validation, and test sets to monitor model performance and save checkpoints of the model.

```mermaid
flowchart TD
    StartEval([Start Evaluation]) --> TrainEval["Evaluate Training Set"]
    TrainEval --> ValidationCheck{"Validation\nSet Exists?"}
    ValidationCheck -->|"Yes"| ValidationEval["Evaluate Validation Set"]
    ValidationCheck -->|"No"| TestCheck
    ValidationEval --> TestCheck{"Test Set\nExists?"}
    TestCheck -->|"Yes"| TestEval["Evaluate Test Set"]
    TestCheck -->|"No"| MetricsOutput
    TestEval --> MetricsOutput["Print Metrics Table"]
    
    MetricsOutput --> ValidationCheck2{"Validation\nSet Exists?"}
    ValidationCheck2 -->|"Yes"| CheckBestMetric["Check If Best Validation Metric"]
    ValidationCheck2 -->|"No"| SaveModel["Save Model (no validation)"]
    
    CheckBestMetric --> IsImproved{"Improved\nMetric?"}
    IsImproved -->|"Yes"| UpdateBest["Update Best Metric Records"]
    IsImproved -->|"No"| CheckEarlyStop["Check Early Stopping Criteria"]
    
    UpdateBest --> SaveBestModel["Save Best Model"]
    SaveBestModel --> CheckEarlyStop
    CheckEarlyStop --> ShouldStop{"Should\nStop?"}
    ShouldStop -->|"Yes"| StopTraining["Signal Early Stop"]
    ShouldStop -->|"No"| ContinueTraining["Continue Training"]
    
    SaveModel --> EndEval([End Evaluation])
    StopTraining --> EndEval
    ContinueTraining --> EndEval
```

The training system uses the validation metric to determine if the model is improving and whether to save a checkpoint. It also implements early stopping based on the validation performance.

Sources: [ludwig/trainers/trainer.py:693-818]().

## Advanced Training Features

Ludwig's training system includes several advanced features to optimize the training process:

### Automatic Mixed Precision (AMP)

When enabled, AMP automatically converts certain operations to use lower precision (typically fp16) to speed up training while maintaining numerical stability.

```mermaid
flowchart TD
    Start([Start Training Step]) --> AMPCheck{"AMP\nEnabled?"}
    AMPCheck -->|"Yes"| AMPContext["Enable torch.cuda.amp.autocast()"]
    AMPCheck -->|"No"| NormalContext["Use normal precision"]
    
    AMPContext --> ForwardPass["Forward Pass"]
    NormalContext --> ForwardPass
    
    ForwardPass --> LossCalc["Calculate Loss"]
    LossCalc --> AMPCheck2{"AMP\nEnabled?"}
    
    AMPCheck2 -->|"Yes"| ScaleBackward["Scale Loss with GradScaler"]
    AMPCheck2 -->|"No"| NormalBackward["Normal Backward Pass"]
    
    ScaleBackward --> Wait["Wait for Gradient Sync"]
    NormalBackward --> Wait
    
    Wait --> AMPCheck3{"AMP\nEnabled?"}
    AMPCheck3 -->|"Yes"| Unscale["Unscale Gradients"]
    AMPCheck3 -->|"No"| ClipCheck
    
    Unscale --> ClipCheck{"Clip\nGradients?"}
    ClipCheck -->|"Yes"| ClipGrads["Clip Gradients"]
    ClipCheck -->|"No"| OptStep
    
    ClipGrads --> OptStep["Optimizer Step"]
    OptStep --> AMPCheck4{"AMP\nEnabled?"}
    
    AMPCheck4 -->|"Yes"| UpdateScaler["Update Scaler"]
    AMPCheck4 -->|"No"| ZeroGrad["Zero Gradients"]
    
    UpdateScaler --> ZeroGrad
    ZeroGrad --> End([End Training Step])
```

Sources: [ludwig/trainers/trainer.py:343-403]().

### Batch Size Tuning

Ludwig can automatically determine the optimal batch size for training based on hardware capabilities and dataset characteristics:

```mermaid
flowchart TD
    Start([Begin Batch Size Tuning]) --> SaveState["Save Current Model State"]
    SaveState --> InitEval["Initialize Batch Size Evaluator"]
    InitEval --> StartSearch["Start Binary Search"]
    
    StartSearch --> FindMax["Find Maximum Possible Batch Size"]
    FindMax --> TestBatch["Test Maximum Batch Size"]
    TestBatch --> FitMemory{"Fits in\nMemory?"}
    
    FitMemory -->|"No"| ReduceSize["Reduce Batch Size"]
    ReduceSize --> TestBatch
    
    FitMemory -->|"Yes"| SetBatchSize["Set Optimal Batch Size"]
    SetBatchSize --> RestoreState["Restore Model State"]
    RestoreState --> End([End Batch Size Tuning])
```

Sources: [ludwig/trainers/trainer.py:554-630]().

### Learning Rate Scheduling

Ludwig supports various learning rate scheduling strategies to dynamically adjust the learning rate during training:

```mermaid
graph TD
    subgraph "Learning Rate Schedulers"
        Constant["Constant"]
        StepDecay["Step Decay"]
        CosineAnnealing["Cosine Annealing"]
        LinearWarmup["Linear Warmup"]
        ReduceOnPlateau["Reduce on Plateau"]
        NoamDecay["Noam Decay"]
    end
    
    LRScheduler["LRScheduler"] --> |"implements"| Constant
    LRScheduler --> |"implements"| StepDecay
    LRScheduler --> |"implements"| CosineAnnealing
    LRScheduler --> |"implements"| LinearWarmup
    LRScheduler --> |"implements"| ReduceOnPlateau
    LRScheduler --> |"implements"| NoamDecay
```

Sources: [ludwig/trainers/trainer.py:290-291]().

## Supported Model Types and Their Trainers

Ludwig provides specialized trainers for different model architectures:

### ECD (Encoder-Combiner-Decoder) Trainer

The default trainer for neural network models in Ludwig, supporting various neural network architectures, optimizers, and training features.

### GBM (Gradient Boosted Machines) Trainer

A specialized trainer for gradient boosted tree models using LightGBM, with support for various boosting algorithms and tree learning methods.

```mermaid
graph TD
    subgraph "Trainer Registry System"
        Registry["Trainer Registry"]
        RegisterTrainer["register_trainer"]
        
        ModelECD["MODEL_ECD (Default)"]
        ModelGBM["MODEL_GBM"]
        ModelLLM["MODEL_LLM"]
        
        TrainerCls["Trainer"]
        LightGBMTrainerCls["LightGBMTrainer"]
        LLMTrainerCls["LLM Trainer"]
    end
    
    RegisterTrainer --> |"registers"| Registry
    Registry --> |"maps"| ModelECD
    Registry --> |"maps"| ModelGBM
    Registry --> |"maps"| ModelLLM
    
    ModelECD --> |"uses"| TrainerCls
    ModelGBM --> |"uses"| LightGBMTrainerCls
    ModelLLM --> |"uses"| LLMTrainerCls
```

Sources: [ludwig/trainers/registry.py](). [ludwig/trainers/trainer.py:100](). [ludwig/trainers/trainer_lightgbm.py:64]().

## Training API Usage

Using the training system involves configuring the appropriate trainer for your model type and dataset. Here's a high-level overview of how the training system is used:

```mermaid
sequenceDiagram
    participant User
    participant LudwigModel
    participant TrainerConfig
    participant Trainer
    participant Model
    
    User->>LudwigModel: Initialize with config
    LudwigModel->>TrainerConfig: Create trainer config
    LudwigModel->>Trainer: Initialize trainer
    
    User->>LudwigModel: train(dataset)
    LudwigModel->>Trainer: train(dataset)
    
    Trainer->>Trainer: maybe tune_batch_size()
    Trainer->>Model: prepare_for_training()
    
    loop For each epoch
        Trainer->>Model: train_step()
        Model->>Model: forward pass
        Model->>Model: backward pass
        Trainer->>Trainer: update parameters
        
        Note over Trainer: At checkpoint intervals
        Trainer->>Trainer: run_evaluation()
        Trainer->>Trainer: save_checkpoint()
        Trainer->>Trainer: check_early_stopping()
    end
    
    Trainer->>LudwigModel: Return training stats
    LudwigModel->>User: Return results
```

Sources: [ludwig/trainers/trainer.py](). [ludwig/trainers/trainer_lightgbm.py]().

## Summary

Ludwig's training system provides a flexible and powerful framework for training various types of models. The system supports a wide range of training configurations and features, from basic settings like batch size and learning rate to advanced capabilities like automatic mixed precision and gradient accumulation.

The modular design allows for specialized trainers for different model architectures while maintaining a consistent interface. The progress tracking, evaluation, and checkpointing systems ensure that training progress is monitored and the best model is saved.

Through its configuration system, Ludwig makes it easy to customize training behavior to suit different requirements and hardware capabilities, while providing sensible defaults for most use cases.

---

# Page: Trainer Classes and Configuration

# Trainer Classes and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/contribs/mlflow/__init__.py](ludwig/contribs/mlflow/__init__.py)
- [ludwig/contribs/mlflow/model.py](ludwig/contribs/mlflow/model.py)
- [ludwig/distributed/base.py](ludwig/distributed/base.py)
- [ludwig/models/ecd.py](ludwig/models/ecd.py)
- [ludwig/models/gbm.py](ludwig/models/gbm.py)
- [ludwig/models/predictor.py](ludwig/models/predictor.py)
- [ludwig/schema/trainer.py](ludwig/schema/trainer.py)
- [ludwig/trainers/trainer.py](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py](ludwig/trainers/trainer_lightgbm.py)
- [ludwig/utils/trainer_utils.py](ludwig/utils/trainer_utils.py)
- [tests/integration_tests/test_gbm.py](tests/integration_tests/test_gbm.py)
- [tests/integration_tests/test_mlflow.py](tests/integration_tests/test_mlflow.py)
- [tests/integration_tests/test_model_save_and_load.py](tests/integration_tests/test_model_save_and_load.py)
- [tests/integration_tests/test_trainer.py](tests/integration_tests/test_trainer.py)
- [tests/ludwig/utils/test_trainer_utils.py](tests/ludwig/utils/test_trainer_utils.py)

</details>



This page documents Ludwig's trainer system, which handles model training, evaluation, and optimization. Trainers are responsible for executing the training loop, computing gradients, updating model weights, performing evaluations, and managing checkpoints. This page covers the trainer class hierarchy, configuration options, and key features.

For information about hyperparameter optimization, see [Hyperparameter Optimization](#6.2). For AutoML capabilities, see [AutoML](#6.3).

## Trainer Architecture and Hierarchy

Ludwig implements a flexible training infrastructure with specialized trainers for different model types. All trainers inherit from a common base class but implement model-specific optimization strategies.

### Trainer Class Hierarchy

```mermaid
classDiagram
    class BaseTrainer {
        <<abstract>>
        +tune_batch_size()
        +train_online()
        +evaluation()
        +check_progress_on_validation()
    }
    
    class Trainer {
        +train_step()
        +clip_grads()
        +run_evaluation()
        +save_checkpoint()
    }
    
    class LightGBMTrainer {
        +train_step()
        +_train_loop()
        +run_evaluation()
    }
    
    class LLMTrainer {
        +train_step()
        +run_evaluation()
    }
    
    BaseTrainer <|-- Trainer
    BaseTrainer <|-- LightGBMTrainer
    BaseTrainer <|-- LLMTrainer
    
    note for BaseTrainer "Abstract base class for all trainers"
    note for Trainer "Default trainer for ECD models"
    note for LightGBMTrainer "Specialized trainer for gradient boosted models"
    note for LLMTrainer "Specialized trainer for large language models"
```

Sources:
- [ludwig/trainers/trainer.py:100-101](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py:64-65](ludwig/trainers/trainer_lightgbm.py)
- [ludwig/schema/trainer.py:37-38](ludwig/schema/trainer.py)

### Trainer Registration System

Trainers are registered to handle specific model types using a registry system. This allows Ludwig to select the appropriate trainer based on the model type specified in the configuration.

```mermaid
graph TD
    subgraph "Trainer Registry"
        register["register_trainer decorator"]
        registry["trainer_registry dictionary"]
    end
    
    subgraph "Model Types"
        ECD["MODEL_ECD (Encoder-Combiner-Decoder)"]
        GBM["MODEL_GBM (Gradient Boosted Machines)"]
        LLM["MODEL_LLM (Large Language Models)"]
    end
    
    subgraph "Trainer Classes"
        ECDTrainer["Trainer class"]
        GBMTrainer["LightGBMTrainer class"]
        LLMTrainer["LLMTrainer class"]
    end
    
    register --> registry
    ECD --> register
    GBM --> register
    LLM --> register
    
    registry --> ECDTrainer
    registry --> GBMTrainer
    registry --> LLMTrainer
```

Sources:
- [ludwig/trainers/registry.py](ludwig/trainers/registry.py)
- [ludwig/trainers/trainer.py:100-101](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py:64-65](ludwig/trainers/trainer_lightgbm.py)

## Trainer Configuration Schema

Each trainer type has a corresponding configuration schema that defines the parameters that can be set to control the training process. The configuration schemas are implemented as dataclasses with validation.

### Configuration Class Hierarchy

```mermaid
classDiagram
    class BaseTrainerConfig {
        <<abstract>>
        +validation_field: str
        +validation_metric: str
        +early_stop: int
        +skip_all_evaluation: bool
        +can_tune_batch_size(): bool
    }
    
    class ECDTrainerConfig {
        +learning_rate: float|str
        +epochs: int
        +batch_size: int|str
        +effective_batch_size: int|str
        +gradient_accumulation_steps: int|str
        +max_batch_size: int
        +optimizer: BaseOptimizerConfig
        +learning_rate_scheduler: LRSchedulerConfig
        +update_batch_size_grad_accum()
    }
    
    class GBMTrainerConfig {
        +boosting_type: str
        +num_boost_round: int
        +boosting_rounds_per_checkpoint: int
        +num_leaves: int
        +tree_learner: str
    }
    
    BaseTrainerConfig <|-- ECDTrainerConfig
    BaseTrainerConfig <|-- GBMTrainerConfig
```

Sources:
- [ludwig/schema/trainer.py:66-120](ludwig/schema/trainer.py)
- [ludwig/schema/trainer.py:124-467](ludwig/schema/trainer.py)
- [ludwig/schema/trainer.py:475-740](ludwig/schema/trainer.py)

## Core Training Components and Flow

The training process in Ludwig involves several key components and follows a structured flow. The main Trainer class is responsible for orchestrating this process.

### Training Workflow

```mermaid
graph TD
    Start([Start]) --> Init["Initialize Trainer"]
    Init --> Prepare["Prepare Model for Training
    - Set learning rate
    - Create optimizer
    - Configure distributed strategy"]
    
    Prepare --> TuneBatch["Tune Batch Size (if auto)"]
    TuneBatch --> TrainLoop["Training Loop"]
    
    TrainLoop --> |"Each batch"| Forward["Forward Pass"]
    Forward --> ComputeLoss["Compute Loss"]
    ComputeLoss --> Backward["Backward Pass"]
    Backward --> |"Accumulate gradients"| GradAccum{"Gradient
    accumulation
    complete?"}
    
    GradAccum --> |"No"| NextBatch["Next Batch"]
    NextBatch --> Forward
    
    GradAccum --> |"Yes"| ClipGrad["Clip Gradients (if configured)"]
    ClipGrad --> UpdateWeights["Update Weights"]
    UpdateWeights --> CheckpointTime{"Checkpoint
    time?"}
    
    CheckpointTime --> |"No"| NextBatch
    
    CheckpointTime --> |"Yes"| Evaluate["Run Evaluation
    - Evaluate on train
    - Evaluate on validation
    - Evaluate on test"]
    
    Evaluate --> SaveCheckpoint["Save Checkpoint"]
    SaveCheckpoint --> EarlyStop{"Early
    Stopping?"}
    
    EarlyStop --> |"Yes"| End([End])
    EarlyStop --> |"No"| NextBatch
```

Sources:
- [ludwig/trainers/trainer.py:292-403](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer.py:676-818](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py:347-410](ludwig/trainers/trainer_lightgbm.py)

### Train Step and Gradient Management

The core of the training process is the `train_step` method, which performs a single training step. It handles forward and backward pass, gradient accumulation, and parameter updates. The implementation depends on the model type:

1. **ECD Models (Trainer)**: Performs standard deep learning steps, including gradient clipping and AMP (Automatic Mixed Precision) when configured.

2. **GBM Models (LightGBMTrainer)**: Uses LightGBM's training API to update the ensemble model.

3. **LLM Models**: Implements specialized training logic for large language models.

Sources:
- [ludwig/trainers/trainer.py:292-403](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py:507-562](ludwig/trainers/trainer_lightgbm.py)

## Trainer Configuration Options

Ludwig provides a rich set of configuration options to control the training process. These are organized in the trainer configuration schemas.

### Common Configuration Parameters

| Parameter | Description | Default | Applicable To |
|-----------|-------------|---------|---------------|
| `validation_field` | Output feature to use for validation | First output feature | All trainers |
| `validation_metric` | Metric to use for validation | Default for feature type | All trainers |
| `early_stop` | Number of evaluations without improvement before stopping | 5 | All trainers |
| `skip_all_evaluation` | Whether to skip evaluation entirely | False | All trainers |
| `learning_rate` | Base learning rate or "auto" for automatic tuning | 0.001 (ECD), 0.03 (GBM) | All trainers |
| `batch_size` | Batch size or "auto" for automatic tuning | "auto" | ECD, LLM |
| `effective_batch_size` | Total batch size across all workers and gradient accumulation | "auto" | ECD, LLM |
| `epochs` | Number of training epochs | 100 | ECD, LLM |
| `train_steps` | Number of training steps (overrides epochs) | None | ECD, LLM |
| `eval_batch_size` | Batch size for evaluation | Same as `batch_size` | All trainers |

Sources:
- [ludwig/schema/trainer.py:66-120](ludwig/schema/trainer.py)
- [ludwig/schema/trainer.py:124-467](ludwig/schema/trainer.py)
- [ludwig/schema/trainer.py:475-740](ludwig/schema/trainer.py)

### ECD-Specific Configuration

The ECD (Encoder-Combiner-Decoder) trainer has the following specific parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `gradient_accumulation_steps` | Number of steps for gradient accumulation | "auto" or 1 |
| `max_batch_size` | Maximum batch size for tuning | 2^40 |
| `optimizer` | Optimizer configuration | "adam" |
| `gradient_clipping` | Gradient clipping configuration | {} |
| `learning_rate_scheduler` | Learning rate scheduler configuration | None |
| `use_mixed_precision` | Enable automatic mixed precision | False |
| `compile` | Compile model with torch.compile | False |
| `enable_gradient_checkpointing` | Use gradient checkpointing to save memory | False |
| `layers_to_freeze_regex` | Regex pattern for freezing specific layers | None |

Sources:
- [ludwig/schema/trainer.py:124-467](ludwig/schema/trainer.py)

### GBM-Specific Configuration

The GBM (Gradient Boosted Machine) trainer has specialized parameters for LightGBM:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `boosting_type` | Type of boosting algorithm | "gbdt" |
| `num_boost_round` | Number of boosting rounds | 1000 |
| `boosting_rounds_per_checkpoint` | Rounds per checkpoint | 50 |
| `tree_learner` | Type of tree learner | "serial" |
| `num_leaves` | Number of leaves in the tree | 82 |
| `max_depth` | Maximum depth of the tree | 18 |
| `feature_fraction` | Fraction of features to use | 0.75 |
| `bagging_fraction` | Fraction of data to use for bagging | 0.8 |

Sources:
- [ludwig/schema/trainer.py:475-740](ludwig/schema/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py:64-157](ludwig/trainers/trainer_lightgbm.py)

## Batch Size Tuning and Optimization

Ludwig can automatically determine the optimal batch size based on your hardware and model configuration.

### Automatic Batch Size Tuning

When `batch_size` is set to "auto", Ludwig tunes the batch size by testing progressively larger values until either:
1. Out-of-memory errors occur
2. Performance starts degrading

The tuner has specialized logic for different model types and hardware configurations:

```mermaid
graph TD
    TuneBatch["Tune Batch Size"] --> IsCPU{"Is CPU Training?"}
    
    IsCPU --> |"Yes"| CPULimit["Limit max batch size to 128"]
    IsCPU --> |"No"| GPULimit["Use configured max_batch_size"]
    
    CPULimit --> TuneLogic["Run batch size tuning logic"]
    GPULimit --> TuneLogic
    
    TuneLogic --> TestBatches["Test progressively larger batch sizes"]
    TestBatches --> OOM{"OOM error?"}
    
    OOM --> |"Yes"| Reduce["Use previous working batch size"]
    OOM --> |"No"| CheckPerf{"Performance good?"}
    
    CheckPerf --> |"Yes"| Continue["Try larger batch size"]
    Continue --> TestBatches
    
    CheckPerf --> |"No"| SetOptimal["Set optimal batch size"]
    Reduce --> SetOptimal
    
    SetOptimal --> CalcGradAccum["Calculate gradient accumulation steps"]
```

Sources:
- [ludwig/trainers/trainer.py:554-629](ludwig/trainers/trainer.py)
- [ludwig/utils/batch_size_tuner.py](ludwig/utils/batch_size_tuner.py)

### Gradient Accumulation

When `effective_batch_size` is set larger than the `batch_size`, Ludwig automatically calculates the number of gradient accumulation steps needed:

```
gradient_accumulation_steps = effective_batch_size / (batch_size * num_workers)
```

This allows training with larger effective batch sizes than would fit in memory, by accumulating gradients over multiple forward/backward passes before updating weights.

Sources:
- [ludwig/schema/trainer.py:185-189](ludwig/schema/trainer.py)
- [ludwig/trainers/trainer.py:292-403](ludwig/trainers/trainer.py)

## Distributed Training Integration

Trainers integrate with distributed training backends through a strategy pattern. The distributed strategy handles operations like gradient synchronization and parameter broadcasting.

### Distributed Strategy Interface

```mermaid
classDiagram
    class DistributedStrategy {
        <<interface>>
        +prepare(model, trainer_config, base_learning_rate)
        +backward(loss, model)
        +step(optimizer, *args, **kwargs)
        +zero_grad(optimizer)
        +size(): int
        +rank(): int
        +local_rank(): int
        +is_coordinator(): bool
        +allreduce(t: Tensor): Tensor
        +broadcast(t: Tensor): Tensor
        +broadcast_object(v: Any): Any
    }
    
    class LocalStrategy {
        +prepare(model, trainer_config, base_learning_rate)
        +size(): int
        +rank(): int
        +local_rank(): int
    }
    
    class HorovodStrategy {
        +prepare(model, trainer_config, base_learning_rate)
        +size(): int
        +rank(): int
        +local_rank(): int
        +allreduce(t: Tensor): Tensor
    }
    
    class DeepSpeedStrategy {
        +prepare(model, trainer_config, base_learning_rate)
        +size(): int
        +rank(): int
        +local_rank(): int
        +backward(loss, model)
    }
    
    DistributedStrategy <|.. LocalStrategy
    DistributedStrategy <|.. HorovodStrategy
    DistributedStrategy <|.. DeepSpeedStrategy
```

Sources:
- [ludwig/distributed/base.py:24-269](ludwig/distributed/base.py)

### Learning Rate Scaling

When training with multiple workers, Ludwig can automatically scale the learning rate based on the number of workers. Three scaling strategies are supported:

1. `constant`: No scaling, use the base learning rate
2. `sqrt`: Scale by square root of number of workers (`lr * sqrt(workers)`)
3. `linear`: Scale linearly with number of workers (`lr * workers`)

This scaling helps maintain stable training when effective batch size increases due to distributed training.

Sources:
- [ludwig/schema/trainer.py:416-428](ludwig/schema/trainer.py)
- [ludwig/trainers/trainer.py:241-245](ludwig/trainers/trainer.py)

## Evaluation and Checkpointing

Trainers perform regular evaluation and checkpointing during training.

### Evaluation Process

```mermaid
graph TD
    EvalStart["Start Evaluation"] --> EvalTrain{"Evaluate
    Training Set?"}
    
    EvalTrain --> |"Yes"| RunTrainEval["Run full evaluation on training set"]
    EvalTrain --> |"No"| UseMetrics["Use metrics accumulated during training"]
    
    RunTrainEval --> Validation{"Validation
    Set exists?"}
    UseMetrics --> Validation
    
    Validation --> |"Yes"| EvalVal["Evaluate on validation set"]
    Validation --> |"No"| TestCheck{"Test Set
    exists?"}
    
    EvalVal --> TestCheck
    
    TestCheck --> |"Yes"| EvalTest["Evaluate on test set"]
    TestCheck --> |"No"| PrintMetrics["Print metrics table"]
    
    EvalTest --> PrintMetrics
    
    PrintMetrics --> CheckImproved{"Validation
    improved?"}
    
    CheckImproved --> |"Yes"| SaveModel["Save best model"]
    CheckImproved --> |"No"| CheckEarlyStop{"Early
    stopping?"}
    
    SaveModel --> CheckEarlyStop
    
    CheckEarlyStop --> |"Yes"| StopTraining["Stop training"]
    CheckEarlyStop --> |"No"| Continue["Continue training"]
```

Sources:
- [ludwig/trainers/trainer.py:676-818](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer_lightgbm.py:230-345](ludwig/trainers/trainer_lightgbm.py)

### Checkpoint Management

Checkpoints are saved at regular intervals during training and when validation metrics improve. The frequency is controlled by the `steps_per_checkpoint` or `checkpoints_per_epoch` parameters.

Sources:
- [ludwig/trainers/trainer.py:820-830](ludwig/trainers/trainer.py)
- [ludwig/utils/checkpoint_utils.py](ludwig/utils/checkpoint_utils.py)

## Advanced Features

### Callbacks System

Ludwig provides a callback system that allows hooks into various stages of the training process. This enables integrations with external systems and customization of the training workflow.

A key example is MLflow integration:

```mermaid
graph TD
    TrainerCallbacks["Trainer Callbacks"] --> |"Execute at key points"| MLflowCallback["MLflow Callback"]
    
    MLflowCallback --> |"on_train_start"| LogParams["Log Parameters"]
    MLflowCallback --> |"on_eval_end"| LogMetrics["Log Metrics"]
    MLflowCallback --> |"on_train_end"| LogArtifacts["Log Model Artifacts"]
    
    LogParams --> MLflow["MLflow Tracking Server"]
    LogMetrics --> MLflow
    LogArtifacts --> MLflow
```

Sources:
- [ludwig/contribs/mlflow/__init__.py:37-316](ludwig/contribs/mlflow/__init__.py)
- [ludwig/contribs/mlflow/model.py:42-313](ludwig/contribs/mlflow/model.py)

### Progress Tracking

Ludwig maintains a detailed progress tracker during training that records:

- Training, validation, and test metrics
- Best validation score and corresponding checkpoint
- Learning rate changes
- Batch size adjustments
- Token usage (for LLMs)

This progress tracker can be saved and loaded to resume training from a checkpoint.

Sources:
- [ludwig/utils/trainer_utils.py:97-255](ludwig/utils/trainer_utils.py)

### Automatic Mixed Precision

For ECD and LLM models, Ludwig supports automatic mixed precision (AMP) to speed up training while reducing memory usage. When enabled with `use_mixed_precision: true`, the trainer uses PyTorch's AMP to:

1. Perform forward pass in FP16
2. Scale loss to prevent underflow
3. Convert gradients back to FP32 for optimizer steps

Sources:
- [ludwig/trainers/trainer.py:225-232](ludwig/trainers/trainer.py)
- [ludwig/trainers/trainer.py:343-390](ludwig/trainers/trainer.py)

## Model-Specific Training Behavior

### ECD Models

For Encoder-Combiner-Decoder models, training follows standard deep learning practices:

1. Forward pass through encoder, combiner, and decoder
2. Calculate loss based on output feature type
3. Backward pass with gradient computation
4. Apply gradient clipping if configured
5. Optimizer step to update weights

Sources:
- [ludwig/models/ecd.py:115-154](ludwig/models/ecd.py)
- [ludwig/trainers/trainer.py:292-403](ludwig/trainers/trainer.py)

### GBM Models

For Gradient Boosted Machine models:

1. Convert data into LightGBM dataset format
2. Train using LightGBM's sklearn interface
3. Store predictions for metrics computation
4. Handle evaluation specially for tree-based models

Sources:
- [ludwig/models/gbm.py:95-154](ludwig/models/gbm.py)
- [ludwig/trainers/trainer_lightgbm.py:507-562](ludwig/trainers/trainer_lightgbm.py)

## Extending the Training System

To create a custom trainer, you would:

1. Create a new class inheriting from `BaseTrainer`
2. Implement required methods like `train_step` and `run_evaluation`
3. Register it using the `register_trainer` decorator
4. Create a corresponding configuration schema

Sources:
- [ludwig/trainers/trainer.py:100-101](ludwig/trainers/trainer.py)
- [ludwig/trainers/registry.py](ludwig/trainers/registry.py)

## Summary

The trainer system is a central component of Ludwig, responsible for managing the training process for all model types. It provides a flexible architecture that can handle different model architectures, optimization strategies, and distributed training backends. The configuration system allows detailed control of the training process, with sensible defaults for ease of use.

Sources:
- [ludwig/trainers/trainer.py](ludwig/trainers/trainer.py)
- [ludwig/schema/trainer.py](ludwig/schema/trainer.py)
- [ludwig/models/base.py](ludwig/models/base.py)

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ludwig/callbacks.py](ludwig/callbacks.py)
- [ludwig/hyperopt/execution.py](ludwig/hyperopt/execution.py)
- [ludwig/hyperopt/run.py](ludwig/hyperopt/run.py)
- [ludwig/hyperopt/utils.py](ludwig/hyperopt/utils.py)
- [tests/integration_tests/test_hyperopt.py](tests/integration_tests/test_hyperopt.py)
- [tests/integration_tests/test_hyperopt_ray.py](tests/integration_tests/test_hyperopt_ray.py)
- [tests/integration_tests/test_hyperopt_ray_horovod.py](tests/integration_tests/test_hyperopt_ray_horovod.py)

</details>



This document describes Ludwig's hyperparameter optimization (HPO) system, which enables automated search for optimal model configurations. The system leverages [Ray Tune](https://docs.ray.io/en/latest/tune/index.html) to provide efficient and distributed hyperparameter tuning capabilities. For information about Ludwig's AutoML capabilities, which build on top of HPO, see [AutoML](#6.3).

## Architecture Overview

Ludwig's hyperparameter optimization system integrates several components to provide a flexible and powerful framework for tuning model hyperparameters.

### Hyperparameter Optimization Components Diagram

```mermaid
graph TD
    subgraph "User Interface"
        Client["User Configuration"] -->|"Ludwig Config with\nHyperopt Section"| HyperoptFunction["hyperopt() function"]
    end
    
    subgraph "Hyperopt Core"
        HyperoptFunction --> ExecBuilder["get_build_hyperopt_executor()"]
        ExecBuilder --> RayTuneExecutor["RayTuneExecutor"]
        
        RayTuneExecutor --> SearchSpace["Search Space Definition"]
        RayTuneExecutor --> SearchAlg["Search Algorithm"]
        RayTuneExecutor --> Scheduler["Scheduler"]
    end
    
    subgraph "Search Algorithms"
        SearchAlg --> VariantGen["variant_generator"]
        SearchAlg --> RandomSearch["random"]
        SearchAlg --> BOHB["bohb"]
        SearchAlg --> BayesOpt["bayesopt"]
        SearchAlg --> OtherAlg["Other Algorithms"]
    end
    
    subgraph "Schedulers"
        Scheduler --> FIFO["fifo"]
        Scheduler --> AsyncHB["asynchyperband"]
        Scheduler --> HB["hyperband"]
        Scheduler --> OtherSched["Other Schedulers"]
    end
    
    subgraph "Execution"
        RayTuneExecutor --> TuneExecution["Ray Tune Trial Execution"]
        TuneExecution --> ModelTraining["Ludwig Model Training"]
        ModelTraining --> Evaluation["Model Evaluation"]
    end
    
    subgraph "Results"
        Evaluation --> TrialResults["Trial Results"]
        TrialResults --> BestModel["Best Model Selection"]
        TrialResults --> HyperoptResults["HyperoptResults Object"]
    end
    
    HyperoptResults --> Client
```

Sources: [ludwig/hyperopt/execution.py:142-669](). [ludwig/hyperopt/run.py:63-402]().

### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant HyperoptFunc as hyperopt()
    participant Executor as RayTuneExecutor
    participant RayTune as Ray Tune
    participant LudwigModel as LudwigModel
    
    User->>HyperoptFunc: Configuration with hyperopt section
    HyperoptFunc->>HyperoptFunc: Validate configuration
    HyperoptFunc->>HyperoptFunc: Update with defaults
    HyperoptFunc->>Executor: Initialize executor
    
    Executor->>RayTune: Create search space
    Executor->>RayTune: Set up search algorithm
    Executor->>RayTune: Configure scheduler
    
    loop For each trial
        RayTune->>LudwigModel: Execute trial with sampled parameters
        LudwigModel->>LudwigModel: Train model
        LudwigModel->>LudwigModel: Evaluate model
        LudwigModel->>RayTune: Report metrics
        RayTune->>RayTune: Update search algorithm
    end
    
    RayTune->>Executor: Provide all trial results
    Executor->>HyperoptFunc: Return HyperoptResults
    HyperoptFunc->>User: Return optimized model & results
```

Sources: [ludwig/hyperopt/run.py:63-402](). [ludwig/hyperopt/execution.py:448-669]().

## Configuration

Hyperparameter optimization in Ludwig is configured through the `hyperopt` section in the Ludwig configuration. This section specifies the parameters to tune, the search algorithm, and the execution settings.

### Configuration Schema

```mermaid
graph TD
    HyperoptConfig["hyperopt configuration"] --> Parameters["parameters"]
    HyperoptConfig --> Goal["goal: minimize/maximize"]
    HyperoptConfig --> OutputFeature["output_feature"]
    HyperoptConfig --> Metric["metric"]
    HyperoptConfig --> Split["split: validation/training/test"]
    HyperoptConfig --> Executor["executor"]
    HyperoptConfig --> SearchAlg["search_alg"]
    
    Parameters --> P1["parameter_path: search_space_config"]
    
    Executor --> ExecutorType["type: ray"]
    Executor --> NumSamples["num_samples"]
    Executor --> MaxConcurrent["max_concurrent_trials"]
    Executor --> Resources["cpu/gpu_resources_per_trial"]
    Executor --> TimeLimit["time_budget_s"]
    Executor --> Scheduler["scheduler"]
    
    SearchAlg --> AlgType["type: variant_generator/random/bohb/etc."]
    SearchAlg --> AlgParams["algorithm specific parameters"]
    
    Scheduler --> SchedType["type: fifo/asynchyperband/etc."]
    Scheduler --> SchedParams["scheduler specific parameters"]
```

Sources: [ludwig/hyperopt/run.py:212-231](). [ludwig/hyperopt/utils.py:177-235]().

### Parameter Specification

Parameters to be tuned are specified using parameter paths and search spaces. Parameter paths follow the format `section.subsection.parameter` (e.g., `trainer.learning_rate`).

```mermaid
graph TD
    SearchSpace["Parameter Search Spaces"] --> GridSearch["grid_search: Exhaustive Search"]
    SearchSpace --> LogUniform["loguniform: Log-Uniform Sampling"]
    SearchSpace --> RandInt["randint: Random Integer Sampling"]
    SearchSpace --> Choice["choice: Selection from Categories"]
    SearchSpace --> Other["Other Ray Tune Search Spaces"]
    
    GridSearch -->|"Example"| GridExample["values: [0.001, 0.01, 0.1]"]
    LogUniform -->|"Example"| LogExample["lower: 0.001, upper: 0.1"]
    RandInt -->|"Example"| IntExample["lower: 1, upper: 10"]
    Choice -->|"Example"| ChoiceExample["categories: [option1, option2, option3]"]
```

Sources: [ludwig/hyperopt/execution.py:189-213](). [tests/integration_tests/test_hyperopt.py:71-75]().

## Execution System

Ludwig's hyperparameter optimization is executed through Ray Tune, which supports distributed execution and efficient search strategies.

### The `RayTuneExecutor` Class

The `RayTuneExecutor` class is the main component responsible for executing hyperparameter optimization trials:

1. It constructs a search space based on the parameter specifications
2. It initializes the search algorithm and scheduler
3. It executes the trials using Ray Tune
4. It collects and processes the results

Sources: [ludwig/hyperopt/execution.py:142-669]().

### Integration with Ray Tune

Ludwig integrates with Ray Tune for distributed execution and sophisticated search algorithms:

```mermaid
graph TD
    subgraph "Ludwig Hyperopt System"
        hyperopt["hyperopt() function"] --> RayTuneExecutor
        RayTuneExecutor --> RayTuneAPI["Ray Tune API"]
    end
    
    subgraph "Ray Tune Components"
        RayTuneAPI --> TuneSearch["Tune Search Algorithms"]
        RayTuneAPI --> TuneScheduler["Tune Schedulers"]
        RayTuneAPI --> TuneTrials["Tune Trial Execution"]
        RayTuneAPI --> TuneResults["Tune Results"]
    end
    
    subgraph "Distributed Execution"
        TuneTrials --> RayCluster["Ray Cluster"]
        RayCluster --> Worker1["Worker 1"]
        RayCluster --> Worker2["Worker 2"]
        RayCluster --> WorkerN["Worker N"]
    end
```

Sources: [ludwig/hyperopt/execution.py:835-934](). [ludwig/hyperopt/execution.py:448-488]().

## Search Algorithms

Ludwig's hyperparameter optimization system supports various search algorithms through Ray Tune. These include:

- **variant_generator**: Basic grid and random search
- **random**: Fully random search 
- **bohb**: Bayesian Optimization and HyperBand
- **bayesopt**: Bayesian Optimization
- **ax**: Facebook Ax platform algorithms
- **dragonfly**: Multi-objective optimization
- **skopt**: Scikit-Optimize algorithms
- **optuna**: Optuna search algorithms

Sources: [tests/integration_tests/test_hyperopt.py:81-94](). [ludwig/hyperopt/execution.py:172-213]().

## Schedulers

Schedulers determine how trials are allocated resources and when they are terminated. Ludwig supports:

- **fifo**: First-In-First-Out scheduler
- **asynchyperband**: Asynchronous HyperBand scheduler
- **hyperband**: HyperBand scheduler
- **hb_bohb**: HyperBand scheduler for BOHB
- **pbt**: Population Based Training
- **medianstopping**: Median Stopping Rule

Sources: [tests/integration_tests/test_hyperopt.py:97-108]().

## Results and Analysis

After executing hyperparameter optimization, Ludwig returns a `HyperoptResults` object containing:

- **ordered_trials**: List of trial results, ordered by performance
- **experiment_analysis**: Ray Tune's `ExperimentAnalysis` object
- **best_trial**: The best-performing trial

The results provide detailed information about each trial, including the parameters used, the metric score achieved, and the training statistics.

```mermaid
graph LR
    HyperoptResults["HyperoptResults"] --> OrderedTrials["ordered_trials: List[TrialResults]"]
    HyperoptResults --> ExperimentAnalysis["experiment_analysis: ExperimentAnalysis"]
    HyperoptResults --> BestTrial["best_trial: TrialResults"]
    
    TrialResults["TrialResults"] --> Parameters["parameters: Dict"]
    TrialResults --> MetricScore["metric_score: float"]
    TrialResults --> TrainingStats["training_stats: Dict"]
    TrialResults --> EvalStats["eval_stats: Dict"]
    TrialResults --> TrialID["trial_id: str"]
    TrialResults --> TrialDir["trial_dir: str"]
```

Sources: [ludwig/hyperopt/results.py](). [ludwig/hyperopt/run.py:381-396]().

## Callbacks Support

Ludwig's hyperparameter optimization system supports callbacks, allowing users to hook into various stages of the optimization process:

```mermaid
graph TD
    subgraph "Hyperopt Callback Methods"
        Callbacks["Callback Class"] --> Init["on_hyperopt_init"]
        Callbacks --> PreprocessStart["on_hyperopt_preprocessing_start"]
        Callbacks --> PreprocessEnd["on_hyperopt_preprocessing_end"]
        Callbacks --> Start["on_hyperopt_start"]
        Callbacks --> End["on_hyperopt_end"]
        Callbacks --> TrialStart["on_hyperopt_trial_start"]
        Callbacks --> TrialEnd["on_hyperopt_trial_end"]
        Callbacks --> ShouldStop["should_stop_hyperopt"]
    end
```

Sources: [ludwig/callbacks.py:56-118](). [ludwig/hyperopt/run.py:309-345]().

## Example Configuration

Here's an example of a hyperparameter optimization configuration in Ludwig:

```yaml
hyperopt:
  parameters:
    trainer.learning_rate:
      space: loguniform
      lower: 0.0001
      upper: 0.1
    trainer.batch_size:
      space: choice
      categories: [32, 64, 128, 256]
    combiner.num_fc_layers:
      space: randint
      lower: 1
      upper: 5
    text_feature.encoder.cell_type:
      space: choice
      categories: ["lstm", "gru", "rnn"]
  goal: minimize
  output_feature: target_feature
  metric: loss
  split: validation
  executor:
    type: ray
    num_samples: 10
    max_concurrent_trials: 4
    gpu_resources_per_trial: 0.5
    cpu_resources_per_trial: 2
  search_alg:
    type: random
```

Sources: [tests/integration_tests/test_hyperopt.py:71-78](). [tests/integration_tests/test_hyperopt_ray.py:54-73]().

## Usage Example

The primary way to use hyperparameter optimization in Ludwig is through the `hyperopt()` function:

```python
from ludwig.hyperopt import hyperopt

# Configuration with hyperopt section
config = {
    "input_features": [...],
    "output_features": [...],
    "combiner": {...},
    "trainer": {...},
    "hyperopt": {
        "parameters": {...},
        "goal": "minimize",
        "output_feature": "output_feature_name",
        "metric": "loss",
        "executor": {...},
        "search_alg": {...}
    }
}

# Run hyperparameter optimization
hyperopt_results = hyperopt(
    config,
    dataset="path/to/dataset.csv",
    output_directory="results"
)

# Access the best trial
best_params = hyperopt_results.best_trial.parameters
best_score = hyperopt_results.best_trial.metric_score

# Load the best model
from ludwig.api import LudwigModel
best_model = LudwigModel.load(hyperopt_results.best_model_path)
```

Sources: [ludwig/hyperopt/run.py:63-402]().

## Best Practices

When using hyperparameter optimization with Ludwig, consider the following best practices:

1. **Define sensible search spaces**: Narrow down the search space based on domain knowledge to make the search more efficient.

2. **Use appropriate search algorithms**:
   - For small search spaces or grid search, use `variant_generator`
   - For larger search spaces, use `random`, `bohb`, or `bayesopt`

3. **Resource allocation**:
   - Set `max_concurrent_trials` based on available resources
   - Specify appropriate `cpu_resources_per_trial` and `gpu_resources_per_trial`

4. **Time budgeting**:
   - Use `time_budget_s` to limit the total optimization time
   - Consider using schedulers like `asynchyperband` to early-stop unpromising trials

5. **Understanding execution behavior**:
   - Grid search with `num_samples > 1` will create duplicate trials; set `num_samples = 1` for grid search
   - When using `max_concurrent_trials="auto"`, Ludwig will automatically determine the optimal concurrency

Sources: [ludwig/hyperopt/utils.py:176-235](). [ludwig/hyperopt/run.py:198-238]().

## Advanced Features

### Distributed Execution

Ludwig supports distributed hyperparameter optimization through Ray:

```mermaid
graph TD
    subgraph "Ray Cluster Setup"
        HeadNode["Ray Head Node"] --> Worker1["Worker Node 1"]
        HeadNode --> Worker2["Worker Node 2"]
        HeadNode --> WorkerN["Worker Node N"]
    end
    
    subgraph "Hyperopt Execution"
        RayTuneExecutor --> SearchController["Search Controller (on Head Node)"]
        SearchController --> Trial1["Trial 1 (Worker Node)"]
        SearchController --> Trial2["Trial 2 (Worker Node)"]
        SearchController --> TrialN["Trial N (Worker Node)"]
        
        Trial1 --> ModelTraining1["LudwigModel Training"]
        Trial2 --> ModelTraining2["LudwigModel Training"]
        TrialN --> ModelTrainingN["LudwigModel Training"]
    end
```

Sources: [ludwig/hyperopt/execution.py:813-845](). [tests/integration_tests/test_hyperopt_ray_horovod.py:90-125]().

### Checkpoint Management

Ludwig's hyperparameter optimization system includes built-in checkpoint management to enable:

1. Resuming interrupted optimization runs
2. Retrieving the best model after optimization
3. Syncing checkpoints across distributed workers

Sources: [ludwig/hyperopt/execution.py:90-141](). [ludwig/hyperopt/execution.py:363-396]().

### Integration with MLflow

Ludwig's hyperparameter optimization can be integrated with MLflow for experiment tracking through callbacks:

```python
from ludwig.contribs.mlflow import MlflowCallback
from ludwig.hyperopt import hyperopt

hyperopt_results = hyperopt(
    config,
    dataset="path/to/dataset.csv",
    callbacks=[MlflowCallback(tracking_uri="mlflow_uri")]
)
```

Sources: [tests/integration_tests/test_hyperopt_ray.py:306-335]().

## Conclusion

Ludwig's hyperparameter optimization system provides a powerful and flexible framework for tuning model hyperparameters. By leveraging Ray Tune, it supports various search algorithms, schedulers, and distributed execution. The system is designed to be user-friendly while offering advanced capabilities for those who need them.

---

# Page: AutoML

# AutoML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/automl/__init__.py](ludwig/automl/__init__.py)
- [ludwig/automl/auto_tune_config.py](ludwig/automl/auto_tune_config.py)
- [ludwig/automl/automl.py](ludwig/automl/automl.py)
- [ludwig/automl/base_config.py](ludwig/automl/base_config.py)
- [tests/integration_tests/test_automl.py](tests/integration_tests/test_automl.py)
- [tests/ludwig/automl/test_base_config.py](tests/ludwig/automl/test_base_config.py)
- [tests/ludwig/automl/test_tune_config.py](tests/ludwig/automl/test_tune_config.py)

</details>



This document describes Ludwig's AutoML system, which provides automatic model configuration, hyperparameter optimization, and resource-aware training. AutoML enables users to train high-quality models with minimal configuration by automatically inferring feature types, selecting appropriate model architectures, and optimizing hyperparameters within resource constraints.

For information about manual hyperparameter optimization, see [Hyperparameter Optimization](#6.2).

## Overview

Ludwig's AutoML system allows users to train models with minimal specification by:

1. Automatically inferring data types from the dataset
2. Creating optimized model configurations with appropriate encoders and combiners
3. Tuning configurations based on available computational resources
4. Running hyperparameter optimization to find the best model

The system is designed to work with various data modalities (tabular, text, image) and selects appropriate architectures based on dataset characteristics.

```mermaid
flowchart TD
    User(("User")) -->|"Dataset + Target"| AutoTrain["auto_train()"]
    
    subgraph "AutoML System"
        AutoTrain --> ConfigGeneration["Configuration Generation"]
        ConfigGeneration --> ResourceTuning["Resource-Aware Tuning"]
        ResourceTuning --> HyperOpt["Hyperparameter Optimization"]
        HyperOpt --> ModelSelection["Best Model Selection"]
    end
    
    ConfigGeneration --> |"Analyzes"| Dataset[(("Dataset"))]
    ModelSelection --> BestModel["Best Model"]
    User --> |"Optional user_config"| ConfigGeneration
    
    classDef system fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class AutoML system;
```

Sources: [ludwig/automl/automl.py:110-146](), [ludwig/automl/base_config.py:1-12]()

## Architecture and Components

The AutoML system consists of several key components that work together to automate the model building process:

```mermaid
classDiagram
    class AutoTrainAPI {
        +auto_train()
        +create_auto_config()
        +train_with_config()
    }
    
    class DataAnalysis {
        +get_dataset_info()
        +get_field_metadata()
        +infer_type()
    }
    
    class ConfigGeneration {
        +create_default_config()
        +get_features_config()
        +_model_select()
    }
    
    class ResourceTuning {
        +memory_tune_config()
        +compute_memory_usage()
        +reduce_text_feature_max_length()
    }
    
    class HyperOpt {
        +hyperopt()
        +_train()
    }
    
    AutoTrainAPI --> DataAnalysis: analyzes dataset
    AutoTrainAPI --> ConfigGeneration: creates config
    AutoTrainAPI --> ResourceTuning: tunes for resources
    AutoTrainAPI --> HyperOpt: optimizes hyperparameters
    
    DataAnalysis --> ConfigGeneration: provides feature metadata
    ConfigGeneration --> ResourceTuning: passes initial config
    ResourceTuning --> HyperOpt: provides tuned config
```

Sources: [ludwig/automl/automl.py:1-9](), [ludwig/automl/base_config.py:70-443]()

### Key Components:

1. **Data Analysis**: Analyzes the dataset to understand feature types, distributions, and statistics
2. **Configuration Generation**: Creates appropriate model configurations based on data analysis
3. **Resource Tuning**: Adjusts configurations based on available computational resources
4. **Hyperparameter Optimization**: Runs experiments to find optimal hyperparameters

## Public API

The AutoML system provides several key API functions for users:

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `auto_train()` | Main API that handles the entire AutoML pipeline | `dataset`, `target`, `time_limit_s`, `output_directory` |
| `create_auto_config()` | Creates configuration without training | `dataset`, `target`, `time_limit_s`, `user_config` |
| `train_with_config()` | Trains using a configuration with hyperopt | `dataset`, `config`, `output_directory` |

### auto_train API

```python
auto_train(
    dataset,              # Data source (filepath, DataFrame, etc.)
    target,               # Target feature name to predict
    time_limit_s,         # Total time budget for AutoML
    output_directory=".", # Directory for results
    tune_for_memory=False,# Tune configuration for memory constraints
    user_config=None,     # Optional user configuration to override defaults
    random_seed=42,       # Random seed for reproducibility
    use_reference_config=False  # Use reference model configs
)
```

This function:
1. Creates an auto-generated configuration
2. Runs hyperparameter optimization within time budget
3. Returns the best model and experiment results

Sources: [ludwig/automl/automl.py:110-157]()

### create_auto_config API

```python
create_auto_config(
    dataset,              # Data source (filepath, DataFrame, DatasetInfo)
    target,               # Target feature name(s) to predict
    time_limit_s,         # Total time budget for AutoML
    tune_for_memory=False,# Tune configuration for memory constraints
    user_config=None,     # Optional user configuration to override defaults
    random_seed=42,       # Random seed for reproducibility
    imbalance_threshold=0.9, # Threshold for determining class imbalance
    use_reference_config=False, # Use reference model configs
    backend=None          # Backend to use for training
)
```

This function analyses the dataset and returns a configuration without starting training.

Sources: [ludwig/automl/automl.py:160-215]()

## Data Type Inference Process

The AutoML system automatically infers appropriate feature types from the dataset:

```mermaid
flowchart TD
    Dataset[(("Dataset"))] --> A["get_dataset_info()"]
    A --> B["Extract field information"]
    B --> C["get_field_metadata()"]
    C --> D["infer_type() for each field"]
    D --> FeatureTypes["Inferred Feature Types"]
    
    subgraph "Type Analysis"
        E1["Analyze numeric distributions"]
        E2["Detect categorical values"]
        E3["Analyze text statistics"]
        E4["Check for image/audio paths"]
        E5["Detect boolean values"]
    end
    
    D --> E1
    D --> E2
    D --> E3
    D --> E4
    D --> E5
    
    E1 --> FeatureTypes
    E2 --> FeatureTypes
    E3 --> FeatureTypes
    E4 --> FeatureTypes
    E5 --> FeatureTypes
    
    FeatureTypes --> ConfigBuilder["Features Configuration"]
```

The system:
1. Collects statistics about each field (unique values, null values, etc.)
2. Analyzes these statistics to determine the most likely feature type
3. Creates appropriate feature configurations based on inferred types

Sources: [ludwig/automl/base_config.py:258-345](), [ludwig/automl/base_config.py:402-433]()

## Configuration Generation

After inferring feature types, AutoML creates a model configuration:

### Model Selection Process

```mermaid
flowchart TD
    DatasetInfo[("Dataset Info")] --> ModelSelect["_model_select()"]
    DefaultConfigs[("Default Configs")] --> ModelSelect
    UserConfig[("User Config")] --> ModelSelect
    
    ModelSelect --> CheckTabular{"Is Tabular?"}
    CheckTabular -->|"Yes"| TabularModel["Select TabNet"]
    CheckTabular -->|"No"| CheckText{"Contains Text?"}
    
    CheckText -->|"Yes"| TextModel["Select BERT + Concat"]
    CheckText -->|"No"| CheckImage{"Contains Images?"}
    
    CheckImage -->|"Yes"| ImageModel["Select CNN + Concat"]
    CheckImage -->|"No"| DefaultModel["Select Concat"]
    
    TabularModel --> FinalConfig["Final Configuration"]
    TextModel --> FinalConfig
    ImageModel --> FinalConfig
    DefaultModel --> FinalConfig
    
    UserConfig --> FinalConfig
```

The model selection logic:
1. Examines dataset characteristics and feature types
2. Selects TabNet for tabular data with multiple features
3. Uses BERT encoder for text features
4. Uses appropriate CNN encoders for images
5. Uses concat combiner for multimodal data

Sources: [ludwig/automl/automl.py:302-388]()

### Default Configuration Templates

The system maintains default configurations for different model types and adapts them based on the dataset characteristics:

```
Base Config → Feature-specific Config → Model-specific Config → Resource-tuned Config
```

Examples of model-specific defaults:
- **Tabular models**: TabNet, concat
- **Text models**: BERT, embed encoders 
- **Image models**: CNN encoders

Sources: [ludwig/automl/base_config.py:53-64](), [ludwig/automl/automl.py:320-351]()

## Resource-Aware Configuration

AutoML tunes configurations based on available computational resources:

```mermaid
flowchart TD
    Config[("Initial Config")] --> Memory["memory_tune_config()"]
    
    subgraph "Memory Analysis"
        A["Estimate model memory usage"]
        B["Check against available resources"]
        C["Adjust hyperparameter search space"]
    end
    
    Memory --> A
    A --> B
    B --> C
    
    C --> TextCheck{"Is text model?"}
    TextCheck -->|"Yes"| D["Reduce sequence length"]
    TextCheck -->|"Yes"| E["Adjust batch size"]
    TextCheck -->|"Yes"| F["Consider smaller encoder"]
    
    TextCheck -->|"No"| G["Reduce model complexity parameters"]
    G --> H["Adjust batch size"]
    
    D --> TunedConfig["Tuned Configuration"]
    E --> TunedConfig
    F --> TunedConfig
    H --> TunedConfig
```

For each model type, AutoML adjusts different parameters to fit within memory constraints:
- **Text models**: Sequence length, batch size, encoder size
- **TabNet**: Batch size, size parameters, output size
- **Concat**: Batch size, output size, number of layers

Sources: [ludwig/automl/auto_tune_config.py:204-287](), [ludwig/automl/auto_tune_config.py:40-68]()

## Hyperparameter Optimization

After generating an optimized configuration, AutoML uses Ray Tune to perform hyperparameter optimization:

```mermaid
flowchart TD
    Config[("Final Config")] --> RayInit["_ray_init()"]
    RayInit --> Hyperopt["hyperopt()"]
    
    subgraph "Ray Tune Optimization"
        A["Define search spaces"]
        B["Execute trials"]
        C["Early stopping via ASHA"]
        D["Analyze results"]
    end
    
    Hyperopt --> A
    A --> B
    B --> C
    C --> D
    
    D --> BestTrial["Best Trial"]
    BestTrial --> BestModel["Best Model"]
```

Key aspects of the hyperparameter optimization process:
1. Uses Ray Tune with Asynchronous Hyperband Scheduler (ASHA)
2. Defines default search spaces based on model type
3. Uses time budget to control experimentation
4. Selects best model based on validation metrics

Sources: [ludwig/automl/automl.py:250-280](), [ludwig/automl/automl.py:391-408]()

### Default Search Spaces

AutoML defines default hyperparameter search spaces appropriate for each model type:

| Model Type | Key Hyperparameters |
|------------|---------------------|
| TabNet | Learning rate, batch size, size parameters |
| Concat | Learning rate, batch size, output size, num_fc_layers |
| Text (BERT) | Learning rate, batch size, fine-tuning parameters |

Sources: [ludwig/automl/base_config.py:144-159]()

## Usage Examples

### Basic AutoML Usage

```python
from ludwig.automl import auto_train

# Run AutoML with just dataset path and target
results = auto_train(
    dataset='my_dataset.csv',  
    target='target_column',    
    time_limit_s=3600          # 1-hour time budget
)

# Get the best model
best_model = results.best_model

# Make predictions with the best model
predictions = best_model.predict(test_data)
```

### Customizing AutoML

```python
from ludwig.automl import auto_train

# Custom configuration to override AutoML defaults
user_config = {
    'trainer': {
        'learning_rate': 0.001,
        'batch_size': 64
    },
    'combiner': {
        'type': 'concat'  # Force using concat combiner
    }
}

results = auto_train(
    dataset='my_dataset.csv',
    target='target_column',
    time_limit_s=3600,
    user_config=user_config,
    output_directory='my_experiment'
)
```

## Limitations and Considerations

- **Time Budget**: The quality of results depends on the allocated time budget
- **Dataset Size**: Very large datasets may require longer time budgets
- **Resource Constraints**: GPU availability significantly impacts performance
- **Multi-Target Prediction**: Currently supports single-target prediction best

Sources: [ludwig/automl/automl.py:122-146]()

## Implementation Details

### AutoTrainResults Class

The `AutoTrainResults` class wraps Ray Tune experiment analysis and provides convenient access to the best model:

```python
class AutoTrainResults:
    def __init__(self, experiment_analysis, creds=None):
        self._experiment_analysis = experiment_analysis
        self._creds = creds

    @property
    def experiment_analysis(self):
        return self._experiment_analysis

    @property
    def best_trial_id(self) -> str:
        return self._experiment_analysis.best_trial.trial_id

    @property
    def best_model(self) -> Optional[LudwigModel]:
        # Load the best model from checkpoint
        # ...
```

Sources: [ludwig/automl/automl.py:79-107]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [ludwig/backend/ray.py](ludwig/backend/ray.py)
- [ludwig/data/dataframe/base.py](ludwig/data/dataframe/base.py)
- [ludwig/data/dataframe/dask.py](ludwig/data/dataframe/dask.py)
- [ludwig/data/dataframe/modin.py](ludwig/data/dataframe/modin.py)
- [ludwig/data/dataframe/pandas.py](ludwig/data/dataframe/pandas.py)
- [ludwig/data/dataset/ray.py](ludwig/data/dataset/ray.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration_tests/test_ray.py](tests/integration_tests/test_ray.py)
- [tests/integration_tests/test_sequence_decoders.py](tests/integration_tests/test_sequence_decoders.py)

</details>



Ludwig provides robust capabilities for distributed training to scale deep learning models across multiple machines and accelerators. This page documents the architecture, components, and configuration options for running distributed training with Ludwig.

For information about other distributed systems in Ludwig, see [Ray Backend](#7.1) and [Horovod and Other Backends](#7.2).

## Overview of Distributed Training in Ludwig

Distributed training in Ludwig allows you to:

1. Train models across multiple GPUs and/or machines
2. Accelerate training with data parallelism
3. Process larger datasets than would fit on a single machine
4. Scale model training to production environments

Ludwig implements distributed training through a backend system that supports different distributed computing frameworks, with Ray being the primary implementation.

```mermaid
graph TD
    subgraph "Ludwig Model API"
        LudwigModel["LudwigModel API"]
        config["Configuration"]
        dataset["Dataset"]
        LudwigModel --- config
        LudwigModel --- dataset
    end
    
    LudwigModel --> Backends["Backend Selection"]
    
    subgraph "Backend System"
        Backends --> RayBackend["RayBackend"]
        Backends --> LocalBackend["LocalBackend"]
        Backends --> OtherBackends["Other Backends"]
        
        RayBackend --> RayTrainer["RayTrainerV2/RayLLMTrainer"]
        RayBackend --> RayPredictor["RayPredictor"]
        
        RayTrainer --> train_fn["train_fn"]
        RayPredictor --> eval_fn["eval_fn"]
    end
    
    subgraph "Distributed Strategies"
        train_fn --> DistStrategy["DistributedStrategy"]
        eval_fn --> DistStrategy
        
        DistStrategy --> DDPStrategy["DDPStrategy"]
        DistStrategy --> LocalStrategy["LocalStrategy"]
        DistStrategy --> HorovodStrategy["HorovodStrategy"]
    end
    
    subgraph "Data Management"
        RayBackend --> RayDatasetManager["RayDatasetManager"] 
        RayDatasetManager --> RayDataset["RayDataset"]
        RayDataset --> RayDatasetShard["RayDatasetShard"]
        RayDatasetShard --> RayDatasetBatcher["RayDatasetBatcher"]
    end
```

Sources: [ludwig/backend/ray.py:1-643](), [ludwig/data/dataset/ray.py:1-507]()

## Backend Architecture

Ludwig's distributed training relies on a modular backend architecture. The `RayBackend` is the primary implementation for distributed training and handles:

1. Data management and distribution
2. Model serialization and distribution
3. Training coordination across workers
4. Resource allocation

### Ray Backend Components

The Ray backend consists of several key components:

```mermaid
classDiagram
    class RayBackend {
        +df_engine: DataFrameEngine
        +dataset_manager: RayDatasetManager
        +create_trainer()
        +create_predictor()
    }
    
    class RayTrainerV2 {
        +model: BaseModel
        +trainer_kwargs: Dict
        +data_loader_kwargs: Dict
        +train()
        +tune_batch_size()
    }
    
    class RayPredictor {
        +model: BaseModel
        +df_engine: DataFrameEngine
        +batch_predict()
        +batch_evaluation()
    }
    
    class RayDatasetManager {
        +create()
        +save()
    }
    
    class RayDataset {
        +ds: Dataset
        +features: Dict
        +training_set_metadata: Dict
        +window_size_bytes: int
        +initialize_batcher()
    }
    
    class DataFrameEngine {
        <<abstract>>
        +df_like()
        +from_ray_dataset()
        +to_ray_dataset()
    }
    
    class DaskEngine {
        +parallelism: int
        +set_parallelism()
    }
    
    class PandasEngine {
    }
    
    class ModinEngine {
    }
    
    RayBackend -- RayDatasetManager
    RayBackend -- RayTrainerV2
    RayBackend -- RayPredictor
    RayDatasetManager -- RayDataset
    DataFrameEngine <|-- DaskEngine
    DataFrameEngine <|-- PandasEngine
    DataFrameEngine <|-- ModinEngine
    RayTrainerV2 -- RayDataset
    RayPredictor -- RayDataset
```

Sources: [ludwig/backend/ray.py:67-631](), [ludwig/data/dataset/ray.py:76-196](), [ludwig/data/dataframe/dask.py:73-274](), [ludwig/data/dataframe/pandas.py:27-115](), [ludwig/data/dataframe/modin.py:28-112]()

## Distributed Training Workflow

The distributed training workflow in Ludwig follows these steps:

```mermaid
sequenceDiagram
    participant U as User
    participant LM as LudwigModel
    participant RB as RayBackend
    participant RT as RayTrainerV2
    participant RA as RayAirRunner
    participant W as Workers
    
    U->>LM: train(dataset)
    LM->>RB: create_trainer()
    RB->>RT: new RayTrainerV2(model, kwargs)
    LM->>RT: train(dataset)
    
    RT->>RA: create_runner(trainer_kwargs)
    RT->>RA: run(train_fn, config)
    
    RA->>W: Distribute model and data
    W->>W: Execute train_fn
    W->>W: Training loop
    W->>RA: Return results
    
    RA->>RT: Return model weights
    RT->>RT: Load state_dict
    RT->>LM: Return trained model
    LM->>U: Return results
```

Sources: [ludwig/backend/ray.py:144-242](), [ludwig/backend/ray.py:444-613]()

### Key Function: `train_fn`

The `train_fn` function is the core of distributed training in Ludwig. It's executed on each worker node and handles:

1. Initialization of the PyTorch environment on the worker
2. Setting up the distributed strategy
3. Loading the model weights
4. Training the model on a shard of data
5. Reporting results back to the coordinator

```mermaid
flowchart TD
    Start["train_fn starts"] --> InitPyTorch["Initialize PyTorch on worker"]
    InitPyTorch --> InitDistStrategy["Initialize Distributed Strategy"]
    InitDistStrategy --> LoadDatasets["Load Dataset Shards"]
    LoadDatasets --> LoadModel["Load Model from Object Store"]
    LoadModel --> MoveToDevice["Move Model to Device"]
    MoveToDevice --> CreateTrainer["Create Remote Trainer"]
    CreateTrainer --> TrainModel["Train Model"]
    TrainModel --> ReportResults["Report Results via Checkpoint"]
    ReportResults --> End["train_fn ends"]
```

Sources: [ludwig/backend/ray.py:168-242]()

## Data Distribution

Ludwig uses Ray's data parallelism features to distribute data across workers:

### RayDatasetShard and Batching

```mermaid
flowchart TD
    RayDataset["RayDataset"] --> RayDatasetShard["RayDatasetShard"]
    RayDatasetShard --> InitializeBatcher["initialize_batcher"]
    InitializeBatcher --> RayDatasetBatcher["RayDatasetBatcher"]
    RayDatasetBatcher --> DatasetEpochIterator["dataset_epoch_iterator"]
    RayDatasetBatcher --> FetchNextEpoch["_fetch_next_epoch"]
    FetchNextEpoch --> CreateBatchIterator["Create Batch Iterator"]
    CreateBatchIterator --> AsyncReader["Async Reader Thread"]
    AsyncReader --> NextBatchMethod["next_batch() method"]
    NextBatchMethod --> PreparedBatch["Prepared Batch Data"]
```

Sources: [ludwig/data/dataset/ray.py:233-507]()

The `RayDatasetBatcher` manages data iteration during training, with efficient asynchronous reading to keep GPUs fed with data.

## Configuration and Usage

### Enabling Distributed Training

To use distributed training in Ludwig, you need to configure the backend in your model configuration:

```python
from ludwig.api import LudwigModel

config = {...}  # Your model configuration

# Basic Ray backend configuration
backend_config = {
    "type": "ray",
    "processor": {
        "type": "dask",  # Options: "dask", "pandas", "modin"
        "parallelism": 8
    }
}

model = LudwigModel(config, backend=backend_config)
model.train(dataset=...)
```

### Configuration Options

The Ray backend supports several configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `processor.type` | DataFrame engine type | `"dask"` |
| `processor.parallelism` | Number of partitions for data processing | Automatic |
| `trainer.strategy` | Distribution strategy | Default strategy |
| `trainer.num_workers` | Number of workers | Detected |
| `trainer.use_gpu` | Whether to use GPU | Detected |
| `trainer.resources_per_worker` | Resources per worker | Automatic |

Sources: [ludwig/backend/ray.py:93-121]()

### Distributed Strategies

Ludwig supports different distributed training strategies:

1. **Local Strategy** - Single process training (not distributed)
2. **DDP Strategy** (Distributed Data Parallel) - PyTorch's DistributedDataParallel
3. **Horovod Strategy** - Horovod-based distribution

```python
# Configure DDP strategy
backend_config = {
    "type": "ray",
    "trainer": {
        "strategy": "ddp",
        "num_workers": 4,
        "use_gpu": True
    }
}
```

## Advanced Features

### Auto Batch Size Tuning

Ludwig can automatically determine the optimal batch size for distributed training:

```mermaid
flowchart TD
    Start["tune_batch_size_fn"] --> InitPyTorch["Initialize PyTorch"]
    InitPyTorch --> InitDistStrat["Initialize Distributed Strategy"]
    InitDistStrat --> LoadDataShard["Load Dataset Shard"]
    LoadDataShard --> LoadModel["Load Model from Object Store"]
    LoadModel --> CreateTrainer["Create Trainer"]
    CreateTrainer --> TuneBatchSize["Tune Batch Size"]
    TuneBatchSize --> ReportResults["Report Best Batch Size"]
    ReportResults --> End["Return Best Batch Size"]
```

Sources: [ludwig/backend/ray.py:244-288]()

### Distributed Batch Prediction and Evaluation

Ludwig also distributes prediction and evaluation across workers:

```mermaid
flowchart TD
    RayPredictor["RayPredictor"] --> BatchPredict["batch_predict"]
    RayPredictor --> BatchEvaluation["batch_evaluation"]
    
    BatchPredict --> GetDistStrategy["Get Distribution Strategy"]
    GetDistStrategy --> SerializeModel["Serialize Model to Object Store"]
    SerializeModel --> CreateBatchInferModel["Create BatchInferModel"]
    CreateBatchInferModel --> MapBatches["Map Batches via Ray Dataset"]
    
    BatchEvaluation --> CreateRunner["Create Runner"]
    CreateRunner --> RunEvalFn["Run eval_fn"]
    RunEvalFn --> CollectMetrics["Collect Evaluation Metrics"]
```

Sources: [ludwig/backend/ray.py:692-835]()

## Testing Distributed Training

Ludwig includes a comprehensive test suite for distributed training. The tests are marked with the `distributed` marker in pytest.

```python
# Example of running distributed tests
pytest -m distributed
```

The tests use Ray clusters with configurable numbers of CPUs for testing different scenarios.

Sources: [.github/workflows/pytest.yml:1-100](), [tests/integration_tests/test_ray.py:1-100](), [tests/conftest.py:155-211]()

## Common Issues and Solutions

### Resource Constraints

If you see resource allocation failures:
- Check that your cluster has enough resources
- Adjust `resources_per_worker` in your configuration
- Consider using `RayBackend.tune_batch_size()` to find an optimal batch size

### Data Windowing

For large datasets that don't fit in memory:
- Use the `window_size_bytes` parameter to enable data windowing
- Ray will stream data in chunks that fit in memory

### Multi-node Setup

For multi-node training:
- Ensure all nodes can communicate
- Initialize Ray with the head node address
- Configure network interfaces if needed

## Conclusion

Ludwig's distributed training capabilities enable scaling model training from a single machine to a large cluster. The Ray backend provides a powerful and flexible foundation for distributed training, with support for different strategies and data processing engines.

For more information on specific backends, see [Ray Backend](#7.1) and [Horovod and Other Backends](#7.2).

---

# Page: Ray Backend

# Ray Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [ludwig/backend/ray.py](ludwig/backend/ray.py)
- [ludwig/data/dataframe/base.py](ludwig/data/dataframe/base.py)
- [ludwig/data/dataframe/dask.py](ludwig/data/dataframe/dask.py)
- [ludwig/data/dataframe/modin.py](ludwig/data/dataframe/modin.py)
- [ludwig/data/dataframe/pandas.py](ludwig/data/dataframe/pandas.py)
- [ludwig/data/dataset/ray.py](ludwig/data/dataset/ray.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration_tests/test_ray.py](tests/integration_tests/test_ray.py)
- [tests/integration_tests/test_sequence_decoders.py](tests/integration_tests/test_sequence_decoders.py)

</details>



This document describes the Ray backend for distributed training and inference in Ludwig. The Ray backend enables horizontal scaling of Ludwig workloads across multiple machines and GPUs. For information about other distributed backends, such as Horovod, see [Horovod and Other Backends](#7.2).

## Overview

The Ray backend leverages [Ray](https://ray.io/), an open-source distributed computing framework, to parallelize training and inference across compute resources. This enables faster processing of large datasets and complex models by distributing the workload across multiple workers.

```mermaid
graph TD
    User((User)) -->|"LudwigModel API"| RB["Ray Backend"]
    
    subgraph "Ray Backend Components"
        RB -->|"manages"| RDM["RayDatasetManager"]
        RB -->|"creates"| RT["RayTrainerV2/RayLLMTrainer"]
        RB -->|"creates"| RP["RayPredictor"]
        
        RDM -->|"creates"| RD["RayDataset"]
        RD -->|"utilized as"| RDS["RayDatasetShard"]
        
        RT -->|"uses"| TF["train_fn"]
        RP -->|"uses"| EF["eval_fn/batch_predict"]
        
        RB -->|"configures"| DFE["DataFrameEngine"]
        DFE -->|"option"| DE["DaskEngine"]
        DFE -->|"option"| ME["ModinEngine"]
        DFE -->|"option"| PE["PandasEngine"]
    end
    
    subgraph "Ray Infrastructure"
        RT -->|"uses"| RAR["RayAirRunner"]
        RAR -->|"creates"| RTC["Ray Trainer"]
        RTC -->|"distributes to"| RW["Ray Workers"]
        
        RP -->|"uses"| RBM["BatchInferModel"]
        
        RD -->|"uses"| RADS["Ray Dataset"]
        RDS -->|"uses"| RDP["Ray Dataset Pipeline"]
    end
    
    class RB,RT,RP,RD emphasis
```

Sources: [ludwig/backend/ray.py](), [ludwig/data/dataset/ray.py]()

## Key Components

### RayBackend

The `RayBackend` class is the main entry point for Ray-based distributed computing in Ludwig. It manages dataset creation, coordinates training, and handles prediction.

### Ray Datasets

The Ray backend uses Ray Datasets for distributed data processing:

```mermaid
classDiagram
    class RayDatasetManager {
        +create()
        +save()
        +can_cache()
        +data_format
    }
    
    class RayDataset {
        +ds: Ray Dataset
        +features: Dict
        +training_set_metadata: Dict
        +window_size_bytes: int
        +get_window_size_bytes()
        +initialize_batcher()
        +to_df()
        +filter_features()
    }
    
    class RayDatasetShard {
        +dataset_shard: DatasetPipeline
        +features: Dict
        +training_set_metadata: Dict
        +create_epoch_iter()
        +initialize_batcher()
    }
    
    class RayDatasetBatcher {
        +dataset_epoch_iterator: Iterator
        +batch_size: int
        +samples_per_epoch: int
        +next_batch()
        +last_batch()
        +set_epoch()
    }
    
    RayDatasetManager --> RayDataset: creates
    RayDataset --> RayDatasetBatcher: initializes
    RayDatasetShard --> RayDatasetBatcher: initializes
```

Sources: [ludwig/data/dataset/ray.py]()

### DataFrameEngine Options

The Ray backend can use different DataFrame engines for data processing:

| Engine | Description | Use Case |
|--------|-------------|----------|
| DaskEngine | Distributed DataFrame processing | Large datasets that need parallel processing |
| ModinEngine | Pandas-like API with distributed execution | When pandas syntax is preferred with distributed execution |
| PandasEngine | Local processing with pandas | Smaller datasets or when parallelism isn't needed |

Sources: [ludwig/data/dataframe/dask.py](), [ludwig/data/dataframe/modin.py](), [ludwig/data/dataframe/pandas.py](), [ludwig/data/dataframe/base.py]()

### Ray Trainers

The Ray backend implements trainers for different model types:

```mermaid
classDiagram
    class BaseTrainer {
        +train()
        +train_online()
        +tune_batch_size()
    }
    
    class RayTrainerV2 {
        +model: BaseModel
        +data_loader_kwargs: Dict
        +executable_kwargs: Dict
        +trainer_kwargs: Dict
        +train()
        +train_online()
        +tune_batch_size()
        +remote_trainer_cls
    }
    
    class RayLLMTrainer {
        +remote_trainer_cls
    }
    
    class RayLLMFineTuneTrainer {
        +get_schema_cls()
        +remote_trainer_cls
    }
    
    BaseTrainer <|-- RayTrainerV2
    RayTrainerV2 <|-- RayLLMTrainer
    RayTrainerV2 <|-- RayLLMFineTuneTrainer
```

Sources: [ludwig/backend/ray.py:444-642]()

## Training Process

The Ray backend distributes training across multiple workers using Ray Air:

```mermaid
sequenceDiagram
    participant User
    participant LudwigModel
    participant RayBackend
    participant RayTrainerV2
    participant RayAirRunner
    participant RayWorkers
    
    User->>LudwigModel: train(dataset)
    LudwigModel->>RayBackend: train(dataset)
    RayBackend->>RayTrainerV2: train(RayDataset)
    
    RayTrainerV2->>RayAirRunner: run(train_fn)
    RayAirRunner->>RayWorkers: execute distributed training
    
    Note over RayWorkers: Each worker processes a shard of the dataset
    
    RayWorkers-->>RayAirRunner: return training results
    RayAirRunner-->>RayTrainerV2: return checkpoint
    RayTrainerV2->>RayTrainerV2: load model from checkpoint
    RayTrainerV2-->>RayBackend: return trained model
    RayBackend-->>LudwigModel: return trained model
    LudwigModel-->>User: return trained model
```

Sources: [ludwig/backend/ray.py:168-242](), [ludwig/backend/ray.py:444-536]()

## Prediction Process

Prediction is also distributed across Ray workers:

```mermaid
graph TD
    User((User)) -->|"predict()"| LM["LudwigModel"]
    LM -->|"predict()"| RB["RayBackend"]
    
    subgraph "Prediction Process"
        RB -->|"creates"| RD["RayDataset"]
        RB -->|"initializes"| RP["RayPredictor"]
        RP -->|"batch_predict()"| BIM["BatchInferModel"]
        
        BIM -->|"distributed to"| W1["Worker 1"]
        BIM -->|"distributed to"| W2["Worker 2"]
        BIM -->|"distributed to"| WN["Worker N"]
        
        W1 -->|"processes"| B1["Batch 1"]
        W2 -->|"processes"| B2["Batch 2"]
        WN -->|"processes"| BN["Batch N"]
        
        B1 --> PR1["Predictions 1"]
        B2 --> PR2["Predictions 2"]
        BN --> PRN["Predictions N"]
        
        PR1 -->|"combined"| FP["Final Predictions"]
        PR2 -->|"combined"| FP
        PRN -->|"combined"| FP
    end
    
    FP -->|"return"| RP
    RP -->|"return"| RB
    RB -->|"return"| LM
    LM -->|"return"| User
```

Sources: [ludwig/backend/ray.py:645-813]()

## Configuration

Here's how to configure Ludwig to use the Ray backend:

```python
config = {
    "backend": {
        "type": "ray",
        "processor": {
            "type": "dask",  # Options: "dask", "modin", "pandas"
            "parallelism": 4  # Number of partitions for Dask
        },
        "trainer": {
            "strategy": "ddp",  # Default distributed strategy
            "use_gpu": True     # Whether to use GPUs if available
        }
    },
    # Other Ludwig configuration...
}

model = LudwigModel(config)
```

The Ray backend automatically detects available resources in the Ray cluster:

| Configuration Option | Description |
|----------------------|-------------|
| `trainer.strategy` | The distributed training strategy (e.g., "ddp") |
| `trainer.use_gpu` | Whether to use GPUs for training |
| `processor.type` | The DataFrame engine to use |
| `processor.parallelism` | Number of data partitions |

Sources: [ludwig/backend/ray.py:93-121]()

## Distributed Strategies

The Ray backend supports different distributed training strategies:

- **DDP (Distributed Data Parallel)**: Uses PyTorch's DDP
- **Horovod**: Uses Uber's Horovod (Note: This is being replaced by DDP. See [.github/workflows/pytest.yml:166-191]())

## Advanced Features

### Batch Size Tuning

The Ray backend supports automatic batch size tuning to find the optimal batch size for training or inference:

```mermaid
graph TD
    User((User)) -->|"tune_batch_size()"| LM["LudwigModel"]
    LM -->|"tune_batch_size()"| RB["RayBackend"]
    RB -->|"tune_batch_size()"| RT["RayTrainer"]
    RT -->|"tune_batch_size_fn"| RAR["RayAirRunner"]
    RAR -->|"distribute to"| Workers["Ray Workers"]
    Workers -->|"evaluate"| BS["Multiple batch sizes"]
    BS -->|"select"| BBS["Best batch size"]
    BBS -->|"return"| RT
    RT -->|"return"| RB
    RB -->|"return"| LM
    LM -->|"return"| User
```

Sources: [ludwig/backend/ray.py:244-288](), [ludwig/backend/ray.py:543-572]()

### Dataset Windowing

For large datasets, Ray datasets can use windowing to prevent out-of-memory errors:

```mermaid
graph TD
    RD["RayDataset"] -->|"configures"| WS["window_size_bytes"]
    WS -->|"enables"| SW["Streaming window"]
    SW -->|"prevents"| OOM["Out-of-memory errors"]
    
    subgraph "Auto Window Sizing"
        AWS["auto window_size_bytes"]
        DS["Dataset size"]
        CS["Cluster memory"]
        
        AWS -->|"compares"| DS
        AWS -->|"compares"| CS
        DS -->|"large relative to"| CS
        CS -->|"20% allocated to"| AW["Automatic window"]
    end
```

Sources: [ludwig/data/dataset/ray.py:105-130](), [ludwig/backend/ray.py:374-406]()

## Resource Management

Ray manages resource allocation for training and prediction:

```mermaid
graph TD
    RM["Ray resource management"] --> CPU["CPU resources"]
    RM --> GPU["GPU resources"]
    
    CPU -->|"allocated for"| CPUWorkers["CPU workers"]
    GPU -->|"allocated for"| GPUWorkers["GPU workers"]
    
    subgraph "Auto Resource Detection"
        GET["get_trainer_kwargs()"]
        GET -->|"detects"| GCPU["Available CPUs"]
        GET -->|"detects"| GGPU["Available GPUs"]
        GET -->|"returns"| SC["Scaling configuration"]
    end
    
    subgraph "Worker Placement"
        PS["Placement strategy"]
        PS -->|"GPU training"| PACK["PACK: minimize network latency"]
        PS -->|"CPU training"| SPREAD["SPREAD: avoid resource contention"]
    end
```

Sources: [ludwig/backend/ray.py:93-121](), [ludwig/backend/ray.py:351-372]()

## Integration with Ray Ecosystem

The Ray backend integrates with several Ray components:

- **Ray Datasets**: For distributed data processing
- **Ray Air**: For distributed training 
- **Ray Tune**: For hyperparameter optimization (when using hyperopt)

## Compatibility and Requirements

- **Ray version**: The codebase is tested with specific Ray versions (e.g., 2.3.1 as shown in [.github/workflows/pytest.yml:31-40]())
- **PyTorch version**: Compatible with various PyTorch versions
- **Python version**: Compatible with Python 3.8, 3.9, and 3.10

## Limitations and Considerations

- Some feature types may have limitations in distributed contexts (e.g., lazy loading for audio features doesn't work, as noted in [tests/integration_tests/test_ray.py:739-752]())
- Proper data partitioning is critical for optimal performance
- The Ray backend must be explicitly initialized (not done automatically in tests, as shown in [tests/conftest.py:76-78]())

## Troubleshooting

Common issues when using the Ray backend:

- **Out-of-Memory Errors**: Consider enabling windowing for large datasets
- **Performance Issues**: Check resource allocation and partitioning 
- **Worker Failures**: Check for exceptions in worker logs
- **Version Compatibility**: Ensure compatible versions of Ray, PyTorch, and Python

---

# Page: Horovod and Other Backends

# Horovod and Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [ludwig/backend/ray.py](ludwig/backend/ray.py)
- [ludwig/data/dataframe/base.py](ludwig/data/dataframe/base.py)
- [ludwig/data/dataframe/dask.py](ludwig/data/dataframe/dask.py)
- [ludwig/data/dataframe/modin.py](ludwig/data/dataframe/modin.py)
- [ludwig/data/dataframe/pandas.py](ludwig/data/dataframe/pandas.py)
- [ludwig/data/dataset/ray.py](ludwig/data/dataset/ray.py)
- [pytest.ini](pytest.ini)
- [requirements.txt](requirements.txt)
- [requirements_distributed.txt](requirements_distributed.txt)
- [requirements_hyperopt.txt](requirements_hyperopt.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration_tests/test_ray.py](tests/integration_tests/test_ray.py)
- [tests/integration_tests/test_sequence_decoders.py](tests/integration_tests/test_sequence_decoders.py)

</details>



This document describes the distributed training backends available in Ludwig, with a focus on Horovod and alternative distributed strategies. The backends enable efficient training and inference across multiple machines and GPUs, which is essential for processing large datasets or complex models.

For detailed information about the primary Ray backend specifically, see [Ray Backend](#7.1).

## Overview of Distributed Backends

Ludwig's backend system is designed to be pluggable, supporting different execution environments while maintaining a consistent API. The available distributed backends include:

```mermaid
graph TD
    User((User)) -->|"backend='ray'"| LudwigModel["LudwigModel"]
    LudwigModel --> BackendSelection["Backend Selection"]
    BackendSelection --> LocalBackend["LocalBackend"]
    BackendSelection --> RayBackend["RayBackend"]
    
    RayBackend --> DistStrategy["Distributed Strategy"]
    DistStrategy --> DDPStrategy["DDPStrategy (PyTorch DDP)"]
    DistStrategy --> LocalStrategy["LocalStrategy (No distribution)"]
    DistStrategy --> HorovodStrategy["HorovodStrategy (Deprecated)"]
    
    RayBackend --> EngineType["DataFrame Engine"]
    EngineType --> DaskEngine["DaskEngine"]
    EngineType --> ModinEngine["ModinEngine"]
    EngineType --> PandasEngine["PandasEngine"]
```

Sources:
- [ludwig/backend/ray.py:93-121]()
- [ludwig/backend/ray.py:141-146]()

## Horovod Backend Status

Horovod was originally used for distributed training in Ludwig but has been largely replaced by PyTorch's DistributedDataParallel (DDP).

### Historical Context

Horovod is a distributed deep learning framework developed by Uber that makes distributed training easier to use and scale efficiently. It was particularly valuable for distributed training on GPU clusters.

In the Ludwig codebase, there are references to Horovod, but most implementations are commented out or marked with skip annotations:

```python
# Skip Horovod and replace with DDP.
# https://github.com/ludwig-ai/ludwig/issues/3468
```

### Current Status

Horovod support is maintained in the codebase but is not actively developed or tested. The pytest marker for Horovod still exists, but tests using it are explicitly skipped:

```python
@pytest.mark.parametrize(
    "trainer_strategy",
    [
        pytest.param("ddp", id="ddp", marks=pytest.mark.distributed),
        pytest.param(
            "horovod",
            id="horovod",
            marks=[
                pytest.mark.distributed,
                pytest.mark.horovod,
                pytest.mark.skip(reason="Horovod tests failing on CI."),
            ],
        ),
    ],
)
```

If you have existing workflows that use Horovod with Ludwig, it's recommended to migrate to the DDP strategy with the Ray backend.

Sources:
- [.github/workflows/pytest.yml:167-192]()
- [tests/integration_tests/test_ray.py:386-433]()
- [pytest.ini:1-15]()

## Alternative Distributed Strategies

### PyTorch DDP (Distributed Data Parallel)

PyTorch's DistributedDataParallel (DDP) is the preferred method for distributed training in Ludwig, especially on GPU clusters. It provides efficient data parallelism with automatic gradient synchronization.

The DDP strategy can be explicitly selected:

```python
backend_config = {
    "type": "ray",
    "trainer": {
        "strategy": "ddp"
    }
}
```

DDP works by creating replicas of the model on each worker, then automatically synchronizing gradients during the backward pass using an all-reduce operation.

```mermaid
graph TD
    subgraph "Worker 1"
        Model1["Model"] --> Forward1["Forward Pass"]
        Forward1 --> Backward1["Backward Pass"]
        Backward1 --> Grads1["Gradients"]
    end
    
    subgraph "Worker 2"
        Model2["Model"] --> Forward2["Forward Pass"]
        Forward2 --> Backward2["Backward Pass"]
        Backward2 --> Grads2["Gradients"]
    end
    
    subgraph "Worker N"
        ModelN["Model"] --> ForwardN["Forward Pass"]
        ForwardN --> BackwardN["Backward Pass"]
        BackwardN --> GradsN["Gradients"]
    end
    
    Grads1 --> AllReduce["All-Reduce Operation"]
    Grads2 --> AllReduce
    GradsN --> AllReduce
    
    AllReduce --> |"Updated Gradients"| Model1
    AllReduce --> |"Updated Gradients"| Model2
    AllReduce --> |"Updated Gradients"| ModelN
```

Sources:
- [ludwig/backend/ray.py:105-106]()

### Local Strategy

When using the Ray backend with a single worker or for debugging purposes, you can explicitly select the local strategy:

```python
backend_config = {
    "type": "ray",
    "trainer": {
        "strategy": "local",
        "num_workers": 1
    }
}
```

This runs the training loop without distributed communication, which can be useful for testing or when working with small datasets.

Sources:
- [ludwig/backend/ray.py:105-121]()

## Distributed Data Processing

### Dataset Components

A key component of distributed training is efficient dataset handling. The Ray backend uses specialized dataset components:

```mermaid
graph TD
    subgraph "Dataset Management"
        RayDatasetManager["RayDatasetManager"] -->|"create()"| RayDataset["RayDataset"]
        RayDataset -->|"window_size_bytes"| MemoryManagement["Memory Management"]
    end
    
    subgraph "Training"
        RayDataset -->|"initialize_batcher()"| RayDatasetBatcher["RayDatasetBatcher"]
        RayDatasetShard["RayDatasetShard"] -->|"initialize_batcher()"| RayDatasetBatcher
        RayDatasetBatcher -->|"next_batch()"| BatchData["Batch Data"]
    end
    
    subgraph "Data Flow"
        BatchData -->|"to Worker 1"| Train1["Train on Worker 1"]
        BatchData -->|"to Worker 2"| Train2["Train on Worker 2"]
        BatchData -->|"to Worker N"| TrainN["Train on Worker N"]
    end
```

Key classes involved:
- **RayDataset**: Wraps a Ray dataset with Ludwig-specific functionality
- **RayDatasetShard**: Represents a portion of a dataset assigned to a specific worker
- **RayDatasetBatcher**: Handles batch creation for training and evaluation
- **RayDatasetManager**: Manages creation and persistence of Ray datasets

These components enable efficient data processing in a distributed setting, with features like:
- Windowed data shuffling to manage memory usage
- Parallel data loading
- Dataset caching to avoid redundant preprocessing

Sources:
- [ludwig/data/dataset/ray.py:76-508]()

### DataFrame Engines

The Ray backend can integrate with different DataFrame engines for data processing:

```mermaid
graph LR
    RayBackend --> |"processor.type"| DataFrameEngines["DataFrame Engines"]
    DataFrameEngines --> DaskEngine["DaskEngine\n(Distributed)"]
    DataFrameEngines --> ModinEngine["ModinEngine\n(Parallel)"]
    DataFrameEngines --> PandasEngine["PandasEngine\n(Local)"]
    
    DaskEngine --> |"to_ray_dataset()"| RayDataset["Ray Dataset"]
    ModinEngine --> |"to_ray_dataset()"| RayDataset
    PandasEngine --> |"to_ray_dataset()"| RayDataset
    
    RayDataset --> |"from_ray_dataset()"| DaskEngine
    RayDataset --> |"from_ray_dataset()"| ModinEngine
    RayDataset --> |"from_ray_dataset()"| PandasEngine
```

Each engine implements the `DataFrameEngine` interface but provides different performance characteristics:

| Engine | Description | Best For |
|--------|-------------|----------|
| **DaskEngine** | Distributed DataFrame processing using Dask | Large datasets that don't fit in single-node memory |
| **ModinEngine** | Parallel DataFrame operations using Modin | Medium datasets with parallel processing needs |
| **PandasEngine** | Standard Pandas for local processing | Small datasets or when simplicity is preferred |

The engine is selected through the backend configuration:

```python
backend_config = {
    "type": "ray",
    "processor": {
        "type": "dask",  # or "modin" or "pandas"
        "parallelism": 4
    }
}
```

Sources:
- [ludwig/backend/ray.py:129-146]()
- [ludwig/data/dataframe/dask.py:48-273]()
- [ludwig/data/dataframe/modin.py:28-112]()
- [ludwig/data/dataframe/pandas.py:27-115]()
- [ludwig/data/dataframe/base.py:22-105]()

## Configuring Distributed Training

### Basic Configuration

To use a distributed backend with Ludwig, include the backend configuration when creating your model:

```python
from ludwig.api import LudwigModel

config = {...}  # Your model configuration
backend_config = {
    "type": "ray",
    "processor": {
        "type": "dask",
        "parallelism": 4
    }
}

model = LudwigModel(config, backend=backend_config)
```

### Resource Allocation

You can control how resources are allocated across workers:

```python
backend_config = {
    "type": "ray",
    "trainer": {
        "num_workers": 4,
        "use_gpu": True,
        "resources_per_worker": {
            "CPU": 1,
            "GPU": 1
        }
    }
}
```

The resource allocation is determined by:
- `num_workers`: Number of parallel workers (defaults to available GPUs or number of nodes)
- `use_gpu`: Whether to use GPU resources
- `resources_per_worker`: Specific resources allocated to each worker

Sources:
- [ludwig/backend/ray.py:93-122]()

### Memory Management

For large datasets, Ray's windowing functionality helps manage memory usage:

```python
backend_config = {
    "type": "ray",
    "data_loader_kwargs": {
        "window_size_bytes": "auto"  # or specific size like 1_000_000_000
    }
}
```

This ensures that only a portion of the dataset is loaded into memory at once, preventing out-of-memory errors.

Sources:
- [ludwig/data/dataset/ray.py:105-131]()

## Dependencies and Requirements

To use distributed backends, ensure you have the required dependencies installed:

```bash
pip install ludwig[distributed]
```

Or install specific components:

```bash
# For Ray backend
pip install "ray[default,data,serve,tune]>=2.0.0"

# For Dask integration
pip install "dask[dataframe]<2023.4.0" pyarrow
```

The main distributed training dependencies are listed in `requirements_distributed.txt`:

```
# requirements for dask
dask[dataframe]<2023.4.0
pyarrow

# requirements for ray
ray[default,data,serve,tune]==2.3.1
tensorboardX<2.3
GPUtil
tblib
awscli
```

Sources:
- [requirements_distributed.txt:1-18]()
- [requirements_hyperopt.txt:1-6]()
- [requirements.txt:1-70]()

## Performance Considerations

When using distributed training backends, consider these factors for optimal performance:

### Batch Size Tuning

For distributed training, the effective batch size is `batch_size × num_workers`. You may need to adjust the per-worker batch size to maintain the same total batch size as in non-distributed training.

Ludwig provides a batch size tuner to automatically find the optimal batch size:

```python
best_batch_size = trainer.tune_batch_size(config, training_set)
```

The `tune_batch_size` method incrementally tries larger batch sizes until it finds one that maximizes training throughput without running out of memory.

Sources:
- [ludwig/backend/ray.py:244-290]()
- [ludwig/backend/ray.py:543-572]()

### Engine Selection

The choice of DataFrame engine significantly impacts performance:

| Engine | Memory Usage | Parallelism | Complexity |
|--------|-------------|------------|------------|
| Dask | Distributed | High | Medium |
| Modin | Shared | Medium | Low |
| Pandas | Local | None | Lowest |

Choose the appropriate engine based on your dataset size and available hardware.

Sources:
- [ludwig/backend/ray.py:142-146]()
- [ludwig/data/dataframe/dask.py:48-273]()
- [ludwig/data/dataframe/modin.py:28-112]()
- [ludwig/data/dataframe/pandas.py:27-115]()

## Choosing the Right Backend

When selecting a backend for your Ludwig workflow, consider:

1. **Dataset Size**:
   - Small datasets: Local backend is sufficient
   - Medium to large datasets: Ray backend with appropriate DataFrame engine

2. **Available Hardware**:
   - Single machine: Local backend or Ray with local resources
   - Multiple machines: Ray backend with distributed strategy
   - GPU clusters: Ray backend with DDP strategy

3. **Integration Requirements**:
   - Need for hyperparameter tuning: Ray backend integrates with Ray Tune
   - Need for custom data processing: Consider specific DataFrame engine capabilities

The default and recommended approach for most production workloads is the Ray backend with DDP strategy for GPU training or Dask for large-scale data processing.

Sources:
- [ludwig/backend/ray.py:1-624]()
- [requirements_distributed.txt:1-18]()

---

# Page: Visualization and Serving

# Visualization and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/serve.py](ludwig/serve.py)
- [ludwig/utils/visualization_utils.py](ludwig/utils/visualization_utils.py)
- [ludwig/visualize.py](ludwig/visualize.py)
- [tests/integration_tests/test_server.py](tests/integration_tests/test_server.py)
- [tests/integration_tests/test_visualization.py](tests/integration_tests/test_visualization.py)
- [tests/integration_tests/test_visualization_api.py](tests/integration_tests/test_visualization_api.py)

</details>



This page documents Ludwig's visualization and serving capabilities. Visualization tools help analyze model performance and results through various graphical representations, while the serving system enables deploying trained Ludwig models as REST APIs. For information about model deployment strategies beyond serving, see [Deployment Strategies](#10.3).

## 1. Visualization System

Ludwig provides a comprehensive suite of visualization tools to help evaluate, compare, and analyze model performance. These visualizations can be accessed via both programmatic API calls and command-line interfaces.

```mermaid
flowchart TD
    subgraph "Visualization Input Sources"
        TrainStats["Training Statistics"]
        TestStats["Test Statistics"]
        Predictions["Model Predictions"]
        Probabilities["Prediction Probabilities"]
        GroundTruth["Ground Truth Data"]
    end

    subgraph "Visualization Functions"
        Learning["learning_curves()"]
        ComparePerf["compare_performance()"]
        CompareClass["compare_classifiers_*()"]
        Confidence["confidence_thresholding_*()"]
        ROC["roc_curves()"]
        PrecRecall["precision_recall_curves()"]
        Calibration["calibration_plot()"]
    end

    subgraph "Output"
        Plots["Saved Plot Files\n(PNG/PDF)"]
    end

    TrainStats --> Learning
    TestStats --> ComparePerf
    TestStats --> CompareClass
    
    Predictions --> CompareClass
    Probabilities --> Confidence
    Probabilities --> ROC
    Probabilities --> PrecRecall
    Probabilities --> Calibration
    
    GroundTruth --> CompareClass
    GroundTruth --> Confidence
    GroundTruth --> ROC
    GroundTruth --> PrecRecall
    
    Learning --> Plots
    ComparePerf --> Plots
    CompareClass --> Plots
    Confidence --> Plots
    ROC --> Plots
    PrecRecall --> Plots
    Calibration --> Plots
```

Sources: [ludwig/visualize.py:52-53](), [ludwig/visualize.py:371-373](), [ludwig/visualize.py:421-428]()

### 1.1 Visualization Types

Ludwig offers various visualization types, each addressing specific analysis needs:

| Visualization Type | Purpose | Key Function |
|-------------------|---------|--------------|
| Learning Curves | Shows training and validation metrics over time | `learning_curves()` |
| Performance Comparison | Compares models based on evaluation metrics | `compare_performance()` |
| Classifier Comparison | Compares classifier performance | `compare_classifiers_performance_from_prob()` |
| Confidence Thresholding | Shows performance at different confidence thresholds | `confidence_thresholding()` |
| ROC Curves | Receiver Operating Characteristic curves | `roc_curves()` |
| Precision-Recall Curves | Precision vs recall curves | `precision_recall_curves()` |
| Calibration Plots | Visualizes model calibration | `calibration_plot()` |

Sources: [ludwig/visualize.py:371-373](), [ludwig/visualize.py:355-356](), [ludwig/visualize.py:421-428]()

### 1.2 Visualization Workflow

The visualization system follows a consistent workflow pattern:

```mermaid
flowchart LR
    subgraph "Input Data Processing"
        LoadData["load_data_for_viz()"]
        ExtractGT["_extract_ground_truth_values()"]
        PrepareData["_get_cols_from_predictions()"]
    end

    subgraph "Visualization Creation"
        VisualizeFn["visualization_function()"]
        PlottingUtils["visualization_utils"]
    end

    subgraph "Output"
        SaveFig["plt.savefig()"]
        ShowFig["plt.show()"]
    end

    LoadData --> VisualizeFn
    ExtractGT --> VisualizeFn
    PrepareData --> VisualizeFn
    
    VisualizeFn --> PlottingUtils
    PlottingUtils --> SaveFig
    PlottingUtils --> ShowFig
```

Sources: [ludwig/visualize.py:128-139](), [ludwig/visualize.py:244-296](), [ludwig/utils/visualization_utils.py:122-126]()

### 1.3 Using the Visualization API

The visualization system can be accessed through Ludwig's programmatic API:

```python
from ludwig.visualize import learning_curves, compare_performance

# Generate learning curves for a model
learning_curves(
    train_stats_per_model,
    output_feature_name='output_feature',
    output_directory='results',
    file_format='png'
)

# Compare performance of multiple models
compare_performance(
    test_stats_per_model,
    output_feature_name='output_feature',
    model_names=['Model1', 'Model2'],
    output_directory='results'
)
```

All visualization functions follow a similar pattern where they accept data to visualize, options to configure the visualization, and output parameters.

Sources: [ludwig/visualize.py:371-373](), [ludwig/visualize.py:355-356]()

### 1.4 Command-Line Interface

Visualizations can also be generated through the command-line interface:

```bash
ludwig visualize --visualization learning_curves \
    --training_statistics results/training_statistics.json \
    --output_directory results

ludwig visualize --visualization compare_performance \
    --test_statistics results/model1/test_statistics.json results/model2/test_statistics.json \
    --model_names Model1 Model2 \
    --output_directory results
```

Each visualization type has its own CLI function that handles parsing command-line arguments and delegating to the core visualization function.

Sources: [ludwig/visualize.py:358-370](), [ludwig/visualize.py:341-356]()

## 2. Serving System

Ludwig provides a serving system to deploy trained models as REST APIs, enabling real-time inference in production environments.

```mermaid
flowchart TD
    subgraph "Serving Components"
        LoadModel["LudwigModel.load()"]
        FastAPI["FastAPI App"]
        PredictRoute["/predict endpoint"]
        BatchRoute["/batch_predict endpoint"]
        HealthRoute["/ (health check)"]
    end

    subgraph "Request Processing"
        ParseForm["convert_input()"]
        ConvertBatch["convert_batch_input()"]
        FileHandling["_write_file(), _read_image_buffer()"]
    end

    subgraph "Model Inference"
        Predict["model.predict()"]
        FormatResponse["to_dict()"]
    end

    LoadModel --> FastAPI
    FastAPI --> PredictRoute
    FastAPI --> BatchRoute
    FastAPI --> HealthRoute
    
    PredictRoute --> ParseForm
    BatchRoute --> ConvertBatch
    
    ParseForm --> FileHandling
    ConvertBatch --> FileHandling
    
    ParseForm --> Predict
    ConvertBatch --> Predict
    
    Predict --> FormatResponse
    FormatResponse --> PredictRoute
    FormatResponse --> BatchRoute
```

Sources: [ludwig/serve.py:59-127](), [ludwig/serve.py:186-208]()

### 2.1 API Endpoints

The serving system provides three main endpoints:

| Endpoint | Method | Purpose | Response |
|----------|--------|---------|----------|
| `/` | GET | Health check | JSON message confirming server is running |
| `/predict` | POST | Single instance prediction | JSON with predictions for one input |
| `/batch_predict` | POST | Batch prediction | JSON with predictions for multiple inputs |

Sources: [ludwig/serve.py:66-68](), [ludwig/serve.py:70-98](), [ludwig/serve.py:100-126]()

### 2.2 Request and Response Formats

#### Single Prediction Request

For `/predict` endpoint, requests should be sent as form data with each input feature as a field:

- Text features: Send as plain text
- Image features: Send as file uploads
- Audio features: Send as file uploads
- Other features: Send as appropriate serialized values

The response is a JSON object containing prediction results for each output feature, including predictions, probabilities, and other relevant values.

#### Batch Prediction Request

For `/batch_predict` endpoint, requests should include:
- A `dataset` field with a JSON structure containing `data`, `columns`, and optionally `index`
- Any file references in the data should be uploaded as part of the form

The response is a JSON object in a split-oriented format with `columns`, `data`, and `index` fields.

Sources: [ludwig/serve.py:70-98](), [ludwig/serve.py:100-126](), [ludwig/serve.py:148-161](), [ludwig/serve.py:165-182]()

### 2.3 Starting the Server

Ludwig provides a command-line interface to start the serving system:

```bash
ludwig serve --model_path /path/to/model --host 0.0.0.0 --port 8000
```

Key parameters:
- `--model_path`: Path to the saved model directory
- `--host`: Host address (default: 0.0.0.0)
- `--port`: Port number (default: 8000)
- `--allowed_origins`: Optional list of origins for CORS

Sources: [ludwig/serve.py:186-208](), [ludwig/serve.py:211-264]()

### 2.4 Handling File Uploads

The serving system can handle file uploads for features like images and audio:

```mermaid
flowchart TD
    Request["Client Request with Files"]
    ParseForm["convert_input()"]
    CheckType{"Is Audio\nFeature?"}
    WriteFile["_write_file()"]
    ReadBuffer["_read_image_buffer()"]
    ModelInput["Prepared Model Input"]
    
    Request --> ParseForm
    ParseForm --> CheckType
    
    CheckType -->|Yes| WriteFile
    CheckType -->|No| ReadBuffer
    
    WriteFile --> ModelInput
    ReadBuffer --> ModelInput
```

For audio features, uploaded files are saved to temporary files and their paths are passed to the model. For image features, files are read directly into memory as tensors.

Sources: [ludwig/serve.py:130-146](), [ludwig/serve.py:148-161](), [ludwig/serve.py:165-182]()

## 3. Integration Examples

### 3.1 Training, Visualizing, and Serving a Model

A typical workflow combining training, visualization, and serving:

```mermaid
flowchart LR
    subgraph "Training"
        Train["Train Model"]
        Evaluate["Evaluate Model"]
    end
    
    subgraph "Analysis"
        Visualize["Generate Visualizations"]
        Refine["Refine Model"]
    end
    
    subgraph "Deployment"
        Serve["Deploy Model with Serving API"]
        Monitor["Monitor & Maintain"]
    end
    
    Train --> Evaluate
    Evaluate --> Visualize
    Visualize --> Refine
    Refine -.-> Train
    Evaluate --> Serve
    Serve --> Monitor
```

1. Train a model using Ludwig's API or CLI
2. Evaluate the model to generate predictions and statistics
3. Use visualization tools to analyze model performance
4. Refine the model based on insights (optional)
5. Deploy the model using the serving system
6. Monitor the deployed model and update as needed

Sources: [ludwig/visualize.py:358-370](), [ludwig/serve.py:186-208]()

### 3.2 Common Use Cases

1. **Model Comparison**: Train multiple models with different configurations, use `compare_performance()` to compare them, and deploy the best model using the serving system.

2. **Confidence Threshold Tuning**: Use confidence thresholding visualizations to determine optimal confidence thresholds, then apply these thresholds in your application that calls the served model.

3. **Model Monitoring**: Periodically collect predictions from the deployed model, compare them with ground truth using visualization tools, and retrain if performance degrades.

4. **Ensemble Deployment**: Deploy multiple models using separate serving instances and implement an ensemble strategy in your application that calls these services.

Sources: [ludwig/visualize.py:421-428](), [ludwig/visualize.py:739-747]()

## 4. Implementation Details

### 4.1 Visualization System Implementation

The visualization system is implemented across two main files:
- `ludwig/visualize.py`: Contains the high-level API and CLI functions
- `ludwig/utils/visualization_utils.py`: Contains the actual plotting functions

The system follows a layered architecture:
1. CLI functions parse arguments and prepare data
2. Core visualization functions process the data and call plotting functions
3. Plotting functions create and save/display visualizations using matplotlib and seaborn

Sources: [ludwig/visualize.py:16-53](), [ludwig/utils/visualization_utils.py:16-52]()

### 4.2 Serving System Implementation

The serving system is implemented in `ludwig/serve.py` using FastAPI. Key components:

1. **Server Creation**: The `server()` function creates a FastAPI application with the necessary endpoints
2. **Request Handling**: Functions to parse and validate requests, handle file uploads, and format responses
3. **Model Integration**: Code to load models and run predictions
4. **CLI Interface**: A command-line interface to start the server

The system ensures proper handling of different input types, including file uploads for images and audio.

Sources: [ludwig/serve.py:59-127](), [ludwig/serve.py:186-208](), [ludwig/serve.py:211-264]()

## 5. Best Practices

### 5.1 Visualization Best Practices

1. **Targeted Analysis**: Choose the most appropriate visualization type for your analysis goals
2. **Consistent Comparison**: When comparing models, ensure they're evaluated on the same test set
3. **Output Management**: Save visualizations to a dedicated directory with descriptive filenames
4. **Resource Considerations**: For large datasets, consider creating visualizations on a subset of the data

### 5.2 Serving Best Practices

1. **Resource Allocation**: Ensure sufficient CPU/GPU resources for your expected load
2. **Security Considerations**: Set up appropriate authentication and CORS policies
3. **Error Handling**: Implement monitoring and error handling in your client applications
4. **Scalability**: Consider using container orchestration for horizontal scaling
5. **Input Validation**: Validate inputs on the client side to reduce unnecessary network traffic

Sources: [ludwig/serve.py:59-127](), [ludwig/serve.py:211-264]()

## 6. Limitations and Considerations

### 6.1 Visualization Limitations

1. **Memory Usage**: Generating visualizations for large datasets can be memory-intensive
2. **Performance**: Some visualizations may be slow to generate for complex models or large datasets
3. **Dependencies**: Visualization requires additional dependencies (`matplotlib`, `seaborn`, etc.)

### 6.2 Serving Limitations

1. **Stateless Operation**: The serving system is stateless and doesn't support session-based interactions
2. **File Handling**: Temporary files are created for certain input types, which can impact performance
3. **Scalability**: The built-in server is suitable for moderate loads but may need additional infrastructure for high-traffic scenarios
4. **Dependencies**: Serving requires additional dependencies (`fastapi`, `uvicorn`, etc.)

Sources: [ludwig/serve.py:37-52](), [ludwig/utils/visualization_utils.py:31-52]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/serve.py](ludwig/serve.py)
- [ludwig/utils/visualization_utils.py](ludwig/utils/visualization_utils.py)
- [ludwig/visualize.py](ludwig/visualize.py)
- [tests/integration_tests/test_server.py](tests/integration_tests/test_server.py)
- [tests/integration_tests/test_visualization.py](tests/integration_tests/test_visualization.py)
- [tests/integration_tests/test_visualization_api.py](tests/integration_tests/test_visualization_api.py)

</details>



Ludwig provides a robust set of visualization tools for analyzing model performance, comparing different models, and interpreting predictions. These visualizations help users gain insights into model behavior, diagnose issues, and make data-driven decisions.

This page documents the various visualization capabilities in Ludwig, how to use them through both the API and command-line interface, and the types of visualizations available. For information about model serving, see [Model Serving](#8.2).

## Visualization System Architecture

Ludwig's visualization system consists of high-level API functions, command-line interfaces for these functions, and low-level plotting utilities. The system leverages matplotlib and seaborn for generating the actual plots.

```mermaid
graph TD
    subgraph "User Interfaces"
        API["Ludwig API\n(Direct function calls)"]
        CLI["Command Line Interface\n(ludwig visualize command)"]
    end
    
    subgraph "Data Inputs"
        TS["Training Statistics\n(training_statistics.json)"]
        TEST["Test Statistics\n(test_statistics.json)"]
        PRED["Predictions\n(predictions.parquet)"]
        GT["Ground Truth\n(Original dataset)"]
        META["Metadata\n(training_set_metadata.json)"]
    end
    
    subgraph "Visualization Functions (visualize.py)"
        LC["Learning Curves"]
        CP["Compare Performance"]
        CCP["Classifier Comparison"]
        CT["Confidence Thresholding"]
        ROC["ROC Curves"]
        PRC["Precision-Recall Curves"]
    end
    
    subgraph "Visualization Utilities (visualization_utils.py)"
        LCP["learning_curves_plot()"]
        CPP["compare_classifiers_plot()"]
        CFP["confidence_filtering_plot()"]
        ROCP["roc_curves()"]
        PRCP["precision_recall_curves_plot()"]
    end
    
    API --> LC & CP & CCP & CT & ROC & PRC
    CLI --> LC & CP & CCP & CT & ROC & PRC
    
    TS --> LC
    TEST --> CP & CCP
    PRED --> CCP & CT & ROC & PRC
    GT --> CCP & CT & ROC & PRC
    META --> CCP & CT & ROC & PRC
    
    LC --> LCP
    CP & CCP --> CPP
    CT --> CFP
    ROC --> ROCP
    PRC --> PRCP
    
    LCP & CPP & CFP & ROCP & PRCP --> Output["Output Visualizations\n(PDF/PNG files)"]
```

Sources:
- [ludwig/visualize.py:62-147](ludwig/visualize.py:62-147)
- [ludwig/utils/visualization_utils.py:30-63](ludwig/utils/visualization_utils.py:30-63)

## Accessing Visualization Tools

Ludwig's visualization tools can be accessed in two ways:

### Python API

The Python API provides direct function calls for creating visualizations:

```python
from ludwig import visualize

# Learning curves visualization
visualize.learning_curves(
    train_stats,
    output_feature_name='output_feature',
    output_directory='results',
    file_format='png'
)

# Compare model performance
visualize.compare_performance(
    test_stats,
    output_feature_name='output_feature',
    model_names=['Model1', 'Model2'],
    output_directory='results',
    file_format='png'
)
```

### Command Line Interface

The CLI allows you to run visualizations from the terminal:

```bash
ludwig visualize --visualization learning_curves \
    --training_statistics results/training_statistics.json \
    --output_directory results

ludwig visualize --visualization compare_performance \
    --test_statistics results/test_statistics.json \
    --model_names Model1 Model2 \
    --output_directory results
```

Sources:
- [ludwig/visualize.py:357-374](ludwig/visualize.py:357-374)
- [ludwig/visualize.py:341-356](ludwig/visualize.py:341-356)
- [tests/integration_tests/test_visualization.py:93-134](tests/integration_tests/test_visualization.py:93-134)

## Available Visualizations

### Learning Curves

Learning curves show how metrics (loss, accuracy, etc.) change during training epochs, helping diagnose issues like overfitting or underfitting.

```mermaid
graph LR
    subgraph "Input"
        TS["Training Statistics"]
    end
    
    subgraph "Processing"
        LC["learning_curves()"]
        LCP["learning_curves_plot()"]
    end
    
    subgraph "Output Plots"
        TrainVali["Training vs Validation\nMetrics Over Time"]
    end
    
    TS --> LC
    LC --> LCP
    LCP --> TrainVali
```

When using the API:
```python
from ludwig import visualize

visualize.learning_curves(
    train_stats,                     # From model.train() results
    output_feature_name='output',    # Optional: specific output feature
    output_directory='results',      # Directory to save plots
    file_format='png'                # 'pdf' or 'png'
)
```

Sources:
- [ludwig/visualize.py:357-374](ludwig/visualize.py:357-374)
- [ludwig/utils/visualization_utils.py:72-127](ludwig/utils/visualization_utils.py:72-127)
- [tests/integration_tests/test_visualization_api.py:133-156](tests/integration_tests/test_visualization_api.py:133-156)

### Performance Comparison

Compare performance of different models across various metrics using bar charts.

```mermaid
graph LR
    subgraph "Input"
        TEST["Test Statistics"]
    end
    
    subgraph "Processing"
        CP["compare_performance()"]
        CPP["compare_classifiers_plot()"]
    end
    
    subgraph "Output Plots"
        Bar["Bar Charts of\nModel Performance"]
    end
    
    TEST --> CP
    CP --> CPP
    CPP --> Bar
```

Example API usage:
```python
visualize.compare_performance(
    test_stats,                      # List of test statistics
    output_feature_name='output',    # Optional: specific output feature
    model_names=['Model1', 'Model2'],# Names to display for models
    output_directory='results',
    file_format='png'
)
```

Sources:
- [ludwig/visualize.py:341-356](ludwig/visualize.py:341-356)
- [ludwig/utils/visualization_utils.py:129-206](ludwig/utils/visualization_utils.py:129-206)
- [tests/integration_tests/test_visualization_api.py:158-181](tests/integration_tests/test_visualization_api.py:158-181)

### Classifier Comparison

Ludwig offers several methods to compare classifier performance:

1. **Compare from probabilities**: Analyze how well models predict probabilities
   ```python
   visualize.compare_classifiers_performance_from_prob(
       probabilities_per_model,     # List of probability arrays
       ground_truth,                # Ground truth values
       metadata,                    # Model metadata
       output_feature_name,         # Feature to analyze
       model_names=['Model1', 'Model2']
   )
   ```

2. **Compare from predictions**: Compare actual predictions
   ```python
   visualize.compare_classifiers_performance_from_pred(
       predictions_per_model,       # List of prediction arrays
       ground_truth,                # Ground truth values
       metadata,                    # Model metadata
       output_feature_name          # Feature to analyze
   )
   ```

3. **Compare subset performance**: Analyze performance on subsets of data
4. **Compare with changing K**: Analyze performance with different thresholds
5. **Compare multiclass performance**: Compare multiclass classification metrics

Sources:
- [ludwig/visualize.py:377-428](ludwig/visualize.py:377-428)
- [ludwig/visualize.py:432-477](ludwig/visualize.py:432-477)
- [ludwig/visualize.py:480-528](ludwig/visualize.py:480-528)
- [ludwig/visualize.py:532-580](ludwig/visualize.py:532-580)
- [ludwig/visualize.py:584-602](ludwig/visualize.py:584-602)
- [tests/integration_tests/test_visualization_api.py:183-235](tests/integration_tests/test_visualization_api.py:183-235)

### Confidence Thresholding

These visualizations show how model performance changes as confidence threshold changes. They help users understand the trade-off between accuracy and data coverage.

```mermaid
graph TD
    subgraph "Input"
        PROB["Probabilities"]
        GT["Ground Truth"]
        META["Metadata"]
    end
    
    subgraph "Processing"
        CT["confidence_thresholding()"]
        CFP["confidence_filtering_plot()"]
    end
    
    subgraph "Output Plots"
        Thresh["Threshold vs\nAccuracy and Coverage"]
        DataAcc["Data Coverage vs\nAccuracy"]
    end
    
    PROB & GT & META --> CT
    CT --> CFP
    CFP --> Thresh & DataAcc
```

Key confidence thresholding functions:

1. **Basic thresholding**: Shows accuracy and data coverage by threshold
   ```python
   visualize.confidence_thresholding(
       probabilities_per_model,     # List of probability arrays
       ground_truth,                # Ground truth values
       metadata,                    # Model metadata
       output_feature_name          # Feature to analyze
   )
   ```

2. **Data vs accuracy**: Plots accuracy against data coverage
   ```python
   visualize.confidence_thresholding_data_vs_acc(
       probabilities_per_model,
       ground_truth,
       metadata,
       output_feature_name
   )
   ```

3. **Subset analysis**: Analyzes specific subsets of data
4. **Per-class analysis**: Analyzes threshold performance by class
5. **Two thresholds**: Analyzes interactions between two thresholds

Sources:
- [ludwig/visualize.py:699-746](ludwig/visualize.py:699-746)
- [ludwig/visualize.py:750-797](ludwig/visualize.py:750-797)
- [ludwig/visualize.py:801-848](ludwig/visualize.py:801-848)
- [ludwig/visualize.py:852-898](ludwig/visualize.py:852-898)
- [ludwig/utils/visualization_utils.py:505-568](ludwig/utils/visualization_utils.py:505-568)
- [tests/integration_tests/test_visualization_api.py:376-456](tests/integration_tests/test_visualization_api.py:376-456)

### ROC and Precision-Recall Curves

These visualizations show the trade-off between true positive rate and false positive rate (ROC) or precision and recall.

```mermaid
graph LR
    subgraph "Input"
        PROB["Probabilities"]
        GT["Ground Truth"]
        TEST["Test Statistics"]
    end
    
    subgraph "Processing"
        ROC["roc_curves()"]
        PRC["precision_recall_curves()"]
        ROCP["roc_curves()"]
        PRCP["precision_recall_curves_plot()"]
    end
    
    subgraph "Output Plots"
        ROCPlot["ROC Curves"]
        PRCPlot["Precision-Recall Curves"]
    end
    
    PROB & GT --> ROC & PRC
    TEST --> ROC & PRC
    ROC --> ROCP
    PRC --> PRCP
    ROCP --> ROCPlot
    PRCP --> PRCPlot
```

Example API usage:
```python
# ROC curves
visualize.roc_curves(
    probabilities_per_model,
    ground_truth,
    metadata,
    output_feature_name,
    positive_label=1
)

# Precision-recall curves
visualize.precision_recall_curves(
    probabilities_per_model,
    ground_truth,
    metadata,
    output_feature_name,
    positive_label=1
)
```

Sources:
- [ludwig/utils/visualization_utils.py:866-914](ludwig/utils/visualization_utils.py:866-914)
- [ludwig/utils/visualization_utils.py:915-963](ludwig/utils/visualization_utils.py:915-963)
- [tests/integration_tests/test_visualization_api.py:665-688](tests/integration_tests/test_visualization_api.py:665-688)
- [tests/integration_tests/test_visualization_api.py:726-753](tests/integration_tests/test_visualization_api.py:726-753)

## Visualization Process Flow

The following diagram shows the process flow of creating visualizations in Ludwig:

```mermaid
sequenceDiagram
    participant User
    participant LudwigCLI as Ludwig CLI
    participant VisFunctions as Visualization Functions
    participant VisUtils as Visualization Utilities
    participant Matplotlib as Matplotlib/Seaborn
    
    User->>LudwigCLI: ludwig visualize command
    LudwigCLI->>LudwigCLI: Parse arguments
    LudwigCLI->>LudwigCLI: Load data files
    LudwigCLI->>VisFunctions: Call visualization function
    
    VisFunctions->>VisFunctions: Process data
    VisFunctions->>VisUtils: Call plotting utility
    VisUtils->>Matplotlib: Create plot
    Matplotlib->>VisUtils: Return figure
    
    alt Save to file
        VisUtils->>VisUtils: Save figure to file
    else Display
        VisUtils->>User: Show figure
    end
```

Sources:
- [ludwig/visualize.py:341-356](ludwig/visualize.py:341-356)
- [ludwig/visualize.py:357-374](ludwig/visualize.py:357-374)
- [ludwig/utils/visualization_utils.py:66-69](ludwig/utils/visualization_utils.py:66-69)

## Common Visualization Parameters

Most visualization functions accept these common parameters:

| Parameter | Description |
|-----------|-------------|
| `output_directory` | Directory to save visualizations |
| `file_format` | Format to save figures ('pdf' or 'png') |
| `model_names` | Names to display for each model in comparison plots |
| `output_feature_name` | Specific output feature to visualize (if not provided, will use all) |
| `ground_truth_metadata` | Metadata about the ground truth data |
| `callbacks` | Optional callbacks to customize visualization |

Sources:
- [ludwig/visualize.py:341-356](ludwig/visualize.py:341-356)
- [ludwig/visualize.py:357-374](ludwig/visualize.py:357-374)
- [ludwig/utils/visualization_utils.py:66-69](ludwig/utils/visualization_utils.py:66-69)

## Visualization Data Flow

The following diagram shows how data flows through the visualization system, from model output files to visualization:

```mermaid
graph TD
    subgraph "Model Output Files"
        TS["Training Statistics\n(training_statistics.json)"]
        TEST["Test Statistics\n(test_statistics.json)"]
        PRED["Predictions\n(predictions.parquet)"]
        META["Metadata\n(training_set_metadata.json)"]
    end
    
    subgraph "Data Loading"
        DL["load_data_for_viz()"]
        EG["_extract_ground_truth_values()"]
        GC["_get_cols_from_predictions()"]
    end
    
    subgraph "Data Processing"
        PROC["Data Processing Functions"]
    end
    
    subgraph "Plotting"
        PLOT["Plotting Functions"]
    end
    
    TS --> DL
    TEST --> DL
    DL --> PROC
    PRED --> GC
    GC --> PROC
    EG --> PROC
    PROC --> PLOT
    PLOT --> OUT["Visualization Output\n(PDF/PNG Files)"]
```

Sources:
- [ludwig/visualize.py:121-155](ludwig/visualize.py:121-155)
- [ludwig/visualize.py:244-320](ludwig/visualize.py:244-320)
- [ludwig/visualize.py:324-337](ludwig/visualize.py:324-337)

## Using Visualizations with Callbacks

Ludwig supports customizing visualizations through callbacks. You can create custom callbacks that modify the visualization figures before they're saved or displayed.

```python
class MyVisualizationCallback(Callback):
    def on_visualize_figure(self, fig):
        # Customize the figure
        fig.suptitle("My Custom Title")
        
# Use the callback with visualizations
visualize.learning_curves(
    train_stats,
    callbacks=[MyVisualizationCallback()]
)
```

The visualization callback system is implemented in `visualization_utils.py` through the `visualize_callbacks` function.

Sources:
- [ludwig/utils/visualization_utils.py:65-69](ludwig/utils/visualization_utils.py:65-69)

## Command-Line Interface Details

The visualization module provides several CLI commands for generating visualizations. These commands follow a consistent pattern, with the main command being `ludwig visualize` followed by the visualization type and parameters.

Common options:
- `--visualization`: Type of visualization to generate
- `--output_directory` (`-od`): Directory to save visualizations
- `--file_format` (`-ff`): Format to save figures ('pdf' or 'png')

Example command:
```bash
ludwig visualize --visualization learning_curves \
    --training_statistics results/training_statistics.json \
    --output_directory results
```

Sources:
- [tests/integration_tests/test_visualization.py:93-134](tests/integration_tests/test_visualization.py:93-134)

## Conclusion

Ludwig's visualization tools provide comprehensive capabilities for analyzing model performance and understanding predictions. They help users diagnose issues, compare models, and make data-driven decisions. By leveraging these tools, users can gain deeper insights into their models and improve their performance.

For serving trained models as HTTP endpoints, see [Model Serving](#8.2).

---

# Page: Model Serving

# Model Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/serve.py](ludwig/serve.py)
- [ludwig/utils/visualization_utils.py](ludwig/utils/visualization_utils.py)
- [ludwig/visualize.py](ludwig/visualize.py)
- [tests/integration_tests/test_server.py](tests/integration_tests/test_server.py)
- [tests/integration_tests/test_visualization.py](tests/integration_tests/test_visualization.py)
- [tests/integration_tests/test_visualization_api.py](tests/integration_tests/test_visualization_api.py)

</details>



This page documents Ludwig's model serving capabilities, which allow you to deploy trained Ludwig models as HTTP services for making predictions. Model serving enables you to integrate your models into applications and services through a simple REST API.

For information about model training, see [Training System](#6). For information about model export to other formats, see [Deployment Strategies](#10.3).

## Overview

Ludwig provides a built-in server that uses FastAPI to expose trained models through HTTP endpoints. The server allows for both single-instance and batch predictions and handles various input types, including text, numbers, images, and audio.

```mermaid
graph TD
    subgraph "Ludwig Model Serving"
        A["Trained Ludwig Model"] --> B["FastAPI Server"]
        B --> C["/predict Endpoint"]
        B --> D["/batch_predict Endpoint"]
        B --> E["/ Health Check Endpoint"]
    end
    
    subgraph "Clients"
        F["Web Application"] --> B
        G["Mobile App"] --> B
        H["Backend Service"] --> B
    end
    
    subgraph "Input Types"
        I["Text Data"]
        J["Numeric Data"]
        K["Image Files"]
        L["Audio Files"]
    end
    
    I --> C
    J --> C
    K --> C
    L --> C
    
    I --> D
    J --> D
    K --> D
    L --> D
```

Sources: [ludwig/serve.py:59-127]()(ludwig/serve.py:59-127)

## Installation

To use Ludwig's serving capabilities, you need to install the required dependencies:

```bash
pip install ludwig[serve]
```

This installs FastAPI, Uvicorn, and other dependencies required for serving Ludwig models.

Sources: [ludwig/serve.py:37-52]()(ludwig/serve.py:37-52)

## Server Architecture

The Ludwig serving system is built around a FastAPI application that exposes HTTP endpoints for making predictions with a trained model. The server supports CORS (Cross-Origin Resource Sharing) for web applications and provides robust error handling.

```mermaid
classDiagram
    class LudwigServer {
        +FastAPI app
        +LudwigModel model
        +allowed_origins
        +input_features
        +middleware
    }
    
    class Endpoints {
        +GET "/"
        +POST "/predict"
        +POST "/batch_predict"
    }
    
    class InputProcessing {
        +convert_input()
        +convert_batch_input()
        +_write_file()
        +_read_image_buffer()
    }
    
    class ModelPrediction {
        +model.predict()
        +validate_input_features()
        +return_response()
    }
    
    LudwigServer --> Endpoints : defines
    Endpoints --> InputProcessing : uses
    InputProcessing --> ModelPrediction : passes to
    ModelPrediction --> LudwigServer : returns response
```

Sources: [ludwig/serve.py:59-127]()(ludwig/serve.py:59-127)

## Starting the Server

You can start the Ludwig server from the command line using:

```bash
ludwig serve --model_path /path/to/model
```

The server accepts several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model_path` | Path to the saved model directory | *Required* |
| `--host` | Host IP address for the server | `0.0.0.0` |
| `--port` | Port number for the server | `8000` |
| `--allowed_origins` | List of origins allowed for CORS | None |
| `--logging_level` | Level of logging detail | `info` |

Sources: [ludwig/serve.py:186-264]()(ludwig/serve.py:186-264)

## API Endpoints

The Ludwig serving API provides the following endpoints:

### Health Check Endpoint

```
GET /
```

Returns a simple JSON response indicating the server is up and running.

Example response:
```json
{"message": "Ludwig server is up"}
```

### Single Prediction Endpoint

```
POST /predict
```

Accepts form data with input features and returns predictions for a single instance.

The input data must include all input features defined in the model. For image and audio features, files can be uploaded directly.

Example response for a classification task:
```json
{
  "class_predictions": "positive",
  "class_probability": 0.92,
  "class_probabilities": [0.08, 0.92],
  "class_probabilities_negative": 0.08,
  "class_probabilities_positive": 0.92
}
```

### Batch Prediction Endpoint

```
POST /batch_predict
```

Accepts batch data in a structured format and returns predictions for multiple instances.

The response contains predictions in a "split" format with columns and data arrays.

Sources: [ludwig/serve.py:66-126]()(ludwig/serve.py:66-126)

## Request and Response Flow

The following diagram illustrates the flow of a prediction request through the Ludwig server:

```mermaid
sequenceDiagram
    participant Client
    participant Server as "FastAPI Server"
    participant InputHandler as "Input Handler"
    participant Model as "Ludwig Model"
    
    Client->>Server: POST /predict with input data
    Server->>InputHandler: convert_input(form, input_features)
    alt Contains file uploads
        InputHandler->>InputHandler: Process file uploads
    end
    InputHandler->>Server: Processed input
    Server->>Server: Validate all required features present
    alt Missing required features
        Server->>Client: 400 Bad Request
    else All features present
        Server->>Model: model.predict(dataset=[entry])
        Model->>Server: Prediction results
        Server->>Client: 200 OK with predictions
    end
```

Sources: [ludwig/serve.py:66-99]()(ludwig/serve.py:66-99), [ludwig/serve.py:100-126]()(ludwig/serve.py:100-126)

## Handling Different Input Types

Ludwig's serving system can handle various input types:

### Text and Numeric Inputs

Text and numeric inputs can be passed directly as form fields in the request.

### Image Inputs

For image inputs, the file is uploaded and automatically processed:

1. The image is read as bytes
2. Converted to a tensor with shape `[channels, height, width]`
3. Passed to the model for processing

### Audio Inputs

For audio inputs, the file is:

1. Uploaded to a temporary location on disk
2. The file path is passed to the model for processing
3. Temporary files are cleaned up after processing

```mermaid
graph TD
    A[Client Request] --> B{"Type of Input?"}
    
    B -->|"Text/Number"| C["Process directly"]
    B -->|"Image"| D["Read image buffer"]
    B -->|"Audio"| E["Write to temp file"]
    
    D --> F["Decode to tensor"]
    E --> G["Pass file path to model"]
    
    C --> H["Model Prediction"]
    F --> H
    G --> H
    
    H --> I["Return JSON Response"]
    
    G --> J["Clean up temp files"]
```

Sources: [ludwig/serve.py:129-182]()(ludwig/serve.py:129-182)

## Client Examples

Here are examples of how to interact with the Ludwig server:

### Health Check

```python
import requests

response = requests.get("http://localhost:8000/")
print(response.json())  # {"message": "Ludwig server is up"}
```

### Single Prediction

```python
import requests

# Text and numeric inputs
data = {
    "text_feature": "Sample text",
    "number_feature": 42
}

# For file uploads
files = {
    "image_feature": open("image.jpg", "rb")
}

response = requests.post(
    "http://localhost:8000/predict",
    data=data,
    files=files
)
print(response.json())
```

### Batch Prediction

```python
import requests
import json
import pandas as pd

# Convert DataFrame to the expected format
df = pd.DataFrame({
    "text_feature": ["Sample 1", "Sample 2"],
    "number_feature": [42, 43]
})

dataset = {
    "columns": df.columns.tolist(),
    "data": df.values.tolist()
}

# For file uploads, add to files dictionary
files = {
    "dataset": (None, json.dumps(dataset), "application/json"),
    "image1.jpg": ("image1.jpg", open("image1.jpg", "rb"), "application/octet-stream")
}

# Replace references to files in the dataset
dataset["data"][0][0] = "image1.jpg"  # Assuming image is the first column

response = requests.post(
    "http://localhost:8000/batch_predict",
    files=files
)
print(response.json())
```

Sources: [tests/integration_tests/test_server.py:144-322]()(tests/integration_tests/test_server.py:144-322)

## Error Handling

The server provides informative error messages for common issues:

| Error | Status Code | Description |
|-------|-------------|-------------|
| Missing input features | 400 | If the request doesn't contain all required input features |
| Inference error | 500 | If the model encounters an error during prediction |
| Parse error | 500 | If the request body cannot be parsed correctly |

Sources: [ludwig/serve.py:54-56]()(ludwig/serve.py:54-56), [ludwig/serve.py:70-95]()(ludwig/serve.py:70-95)

## Performance Considerations

When setting up a Ludwig server for production use, consider the following:

1. **Memory Usage**: Load only the models you need to serve
2. **Batch Size**: Use batch predictions when possible for higher throughput
3. **File Handling**: Temporary files for audio/image inputs are created on disk, which may impact performance
4. **Host and Port**: Configure appropriate host and port settings for your environment
5. **CORS**: Set appropriate CORS settings if your client is a web application

Sources: [ludwig/serve.py:186-208]()(ludwig/serve.py:186-208)

## Advanced Integration

The server function can also be integrated into larger applications:

```python
from ludwig.api import LudwigModel
from ludwig.serve import server

# Load your model
model = LudwigModel.load("path/to/model")

# Create the FastAPI app
app = server(model, allowed_origins=["http://example.com"])

# Use the app in your application
# e.g., with another FastAPI app
from fastapi import FastAPI
main_app = FastAPI()
main_app.mount("/ludwig", app)
```

Sources: [ludwig/serve.py:59-127]()(ludwig/serve.py:59-127), [ludwig/serve.py:186-208]()(ludwig/serve.py:186-208)

## Programming API

For programmatic control of the server, you can use the following function:

```python
from ludwig.serve import run_server

run_server(
    model_path="path/to/model",
    host="0.0.0.0",
    port=8000,
    allowed_origins=["http://example.com"]
)
```

Sources: [ludwig/serve.py:186-208]()(ludwig/serve.py:186-208)

## Input and Output Format

Understanding the input and output format for different types of models is important:

```mermaid
graph TD
    subgraph "Input Formats"
        A["Text Features - String Value"] 
        B["Numeric Features - Number Value"]
        C["Categorical Features - String Value"]
        D["Image Features - File Upload"]
        E["Audio Features - File Upload"]
    end
    
    subgraph "Model Processing"
        F["Ludwig Model"]
    end
    
    subgraph "Output Formats"
        G["Category Predictions - prediction, probability, probabilities"]
        H["Number Predictions - prediction value"]
        I["Text Generation - generated text"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    F --> H
    F --> I
```

For each output feature in your model, the API will return:

1. For category features:
   - `{feature_name}_predictions`: Predicted class
   - `{feature_name}_probability`: Probability of predicted class
   - `{feature_name}_probabilities`: List of probabilities for all classes
   - `{feature_name}_probabilities_{class}`: Probability for each class 

2. For number features:
   - `{feature_name}_predictions`: Predicted value

Sources: [tests/integration_tests/test_server.py:102-117]()(tests/integration_tests/test_server.py:102-117)

## Conclusion

Ludwig's model serving provides a straightforward way to deploy your trained models as HTTP services. By using FastAPI, it offers a robust, high-performance solution for making your models available to applications. The system handles various input types, including text, numbers, images, and audio, making it flexible for a wide range of use cases.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/data/utils.py](ludwig/data/utils.py)
- [ludwig/schema/__init__.py](ludwig/schema/__init__.py)
- [ludwig/schema/common_fields.py](ludwig/schema/common_fields.py)
- [ludwig/schema/defaults/utils.py](ludwig/schema/defaults/utils.py)
- [ludwig/schema/features/preprocessing/utils.py](ludwig/schema/features/preprocessing/utils.py)
- [ludwig/schema/metadata/__init__.py](ludwig/schema/metadata/__init__.py)
- [ludwig/schema/metadata/configs/combiners.yaml](ludwig/schema/metadata/configs/combiners.yaml)
- [ludwig/schema/metadata/configs/common.yaml](ludwig/schema/metadata/configs/common.yaml)
- [ludwig/schema/metadata/configs/preprocessing.yaml](ludwig/schema/metadata/configs/preprocessing.yaml)
- [ludwig/schema/metadata/parameter_metadata.py](ludwig/schema/metadata/parameter_metadata.py)
- [ludwig/schema/optimizers.py](ludwig/schema/optimizers.py)
- [ludwig/schema/preprocessing.py](ludwig/schema/preprocessing.py)
- [ludwig/schema/split.py](ludwig/schema/split.py)
- [ludwig/schema/utils.py](ludwig/schema/utils.py)
- [ludwig/utils/backward_compatibility.py](ludwig/utils/backward_compatibility.py)
- [ludwig/utils/config_utils.py](ludwig/utils/config_utils.py)
- [ludwig/utils/defaults.py](ludwig/utils/defaults.py)
- [ludwig/utils/version_transformation.py](ludwig/utils/version_transformation.py)
- [tests/ludwig/marshmallow/test_fields_misc.py](tests/ludwig/marshmallow/test_fields_misc.py)
- [tests/ludwig/utils/test_backward_compatibility.py](tests/ludwig/utils/test_backward_compatibility.py)
- [tests/ludwig/utils/test_config_utils.py](tests/ludwig/utils/test_config_utils.py)
- [tests/ludwig/utils/test_defaults.py](tests/ludwig/utils/test_defaults.py)
- [tests/ludwig/utils/test_version_transformation.py](tests/ludwig/utils/test_version_transformation.py)

</details>



The Ludwig Configuration System is a robust, schema-based approach to configuring machine learning models. It provides mechanisms for validating, transforming, and applying default values to user-defined configurations. This page documents how the system works, its components, and how to interact with it.

For information about specific configuration options for different model types or features, see the related pages like [Model Architectures](#5) or [Feature System](#4).

## Key Components

The configuration system consists of several key components that work together:

```mermaid
flowchart TD
    subgraph "User Interface"
        YAML["YAML Config"]
        Dict["Dict Config"]
    end

    subgraph "Configuration System"
        Parser["Config Parser"]
        Validator["Schema Validator"]
        Transformer["Version Transformer"]
        DefaultMerger["Default Value Merger"]
        Registry["Type Registries"]
    end

    subgraph "Model Building"
        ModelConfig["ModelConfig Object"]
        ModelBuilder["Model Builder"]
    end

    YAML --> Parser
    Dict --> Parser
    Parser --> Transformer
    Transformer --> Validator
    Validator --> DefaultMerger
    Registry --> Validator
    DefaultMerger --> ModelConfig
    ModelConfig --> ModelBuilder
```

Sources: [ludwig/schema/utils.py:160-213](), [ludwig/utils/defaults.py:35-98]()

### Schema-based Validation

Ludwig uses a schema-based approach for configuration validation. Configurations are defined as dataclasses that specify the expected structure, types, and default values. The system leverages Python's type annotations and marshmallow for validation.

```mermaid
classDiagram
    class BaseMarshmallowConfig {
        +to_dict()
        +from_dict(dict)
        +get_valid_field_names()
        +get_class_schema()
    }
    
    BaseMarshmallowConfig <|-- ModelConfig
    BaseMarshmallowConfig <|-- PreprocessingConfig
    BaseMarshmallowConfig <|-- FeatureConfig
    BaseMarshmallowConfig <|-- OptimizerConfig
    BaseMarshmallowConfig <|-- TrainerConfig
    
    class ModelConfig {
        +input_features
        +output_features
        +preprocessing
        +combiner
        +trainer
        +model_type
    }
    
    class FeatureConfig {
        +name
        +type
        +preprocessing
        +encoder/decoder
    }
```

Sources: [ludwig/schema/utils.py:159-221]()), [ludwig/schema/preprocessing.py:9-56]()

## Configuration Schemas

All Ludwig configuration schemas inherit from the `BaseMarshmallowConfig` class, which provides common functionality for serialization and validation. These schema classes are defined using the `@ludwig_dataclass` decorator, which is a wrapper around `marshmallow_dataclass.dataclass`.

The schemas define:
- Required and optional parameters
- Type constraints and validation rules
- Default values
- Parameter metadata (descriptions, expected impact, etc.)

```python
@ludwig_dataclass
class PreprocessingConfig(schema_utils.BaseMarshmallowConfig):
    """Global preprocessing config is a dataclass that configures the parameters used for global preprocessing."""

    sample_ratio: float = schema_utils.NonNegativeFloat(
        default=1.0,
        description="The ratio of the dataset to use...",
        parameter_metadata=PREPROCESSING_METADATA["sample_ratio"],
    )
    
    # Other fields...
```

Sources: [ludwig/schema/preprocessing.py:9-56](), [ludwig/schema/utils.py:29-159]()

## Field Types and Validation

Ludwig provides specialized field types that incorporate validation rules and constraints. These are defined in `ludwig/schema/utils.py` and include:

| Field Type | Description | Example |
|------------|-------------|---------|
| `StringOptions` | String with predefined valid options | `["relu", "tanh", "sigmoid"]` |
| `Integer` | Integer number | `num_layers: int = Integer(default=2)` |
| `PositiveInteger` | Integer > 0 | `batch_size: int = PositiveInteger(default=32)` |
| `NonNegativeFloat` | Float >= 0 | `learning_rate: float = NonNegativeFloat(default=0.001)` |
| `Dict` | Dictionary field | `params: dict = Dict(default={})` |
| `List` | List field | `layers: list = List(list_type=int)` |
| `Boolean` | Boolean field | `use_bias: bool = Boolean(default=True)` |

Each field type includes:
- Type validation
- Value constraints
- Default values
- Documentation metadata

Sources: [ludwig/schema/utils.py:303-896](), [ludwig/schema/common_fields.py:10-207]()

## Parameter Metadata

The configuration system includes detailed metadata for parameters, which provides documentation and helps UIs properly render options:

```mermaid
classDiagram
    class ParameterMetadata {
        +short_description: str
        +long_description: str
        +ui_display_name: str
        +default_value_reasoning: str
        +example_value: list
        +related_parameters: list
        +expected_impact: ExpectedImpact
        +suggested_values: Any
        +literature_references: list
        +compute_tier: ComputeTier
    }
    
    class ExpectedImpact {
        <<Enum>>
        UNKNOWN = 0
        LOW = 1
        MEDIUM = 2
        HIGH = 3
    }
    
    class ComputeTier {
        <<Enum>>
        CPU = 0
        GPU_LOW = 1
        GPU_MEDIUM = 2
        GPU_HIGH = 3
    }
    
    ParameterMetadata --> ExpectedImpact
    ParameterMetadata --> ComputeTier
```

Sources: [ludwig/schema/metadata/parameter_metadata.py:12-125](), [ludwig/schema/metadata/__init__.py:1-40](), [ludwig/schema/metadata/configs/preprocessing.yaml:1-172]()

## Default Value System

Ludwig provides comprehensive defaults for all configuration parameters. The default system works in multiple layers:

1. **Field-level defaults**: Each field in a schema has a default value 
2. **Schema-level defaults**: Components like features have type-specific defaults
3. **Global defaults**: Found in the defaults section of the model configuration

Default values are applied during configuration loading, ensuring all required parameters have valid values.

```python
# Example of how defaults are applied in the ModelConfig
config = {
    "input_features": [{"name": "x", "type": "number"}],
    "output_features": [{"name": "y", "type": "number"}]
}

# Loading a config applies defaults
complete_config = ModelConfig.from_dict(config).to_dict()
# Now complete_config contains all default values for preprocessing, trainer, etc.
```

Sources: [ludwig/utils/defaults.py:35-98](), [ludwig/schema/defaults/utils.py:1-62]()

## Backward Compatibility

To handle evolving configuration formats across versions, Ludwig includes a robust backward compatibility system:

```mermaid
flowchart TD
    OldConfig["Old Configuration"]
    VersionCheck["Version Check"]
    TransformRegistry["Transformation Registry"]
    ApplyTransform["Apply Transformations"]
    ValidConfig["Updated Configuration"]
    
    OldConfig --> VersionCheck
    VersionCheck --> TransformRegistry
    TransformRegistry --> ApplyTransform
    ApplyTransform --> ValidConfig
    
    subgraph "Transformation Registry"
        Transform1["v0.4 Transformations"]
        Transform2["v0.5 Transformations"]
        Transform3["v0.6 Transformations"]
        Transform4["v0.7 Transformations"]
    end
```

The system uses a decorator-based registration pattern to define version-specific transformations:

```python
@register_config_transformation("0.5")
def rename_training_to_trainer(config: ModelConfigDict) -> ModelConfigDict:
    if TRAINING in config:
        warnings.warn('Config section "training" renamed to "trainer" and will be removed in v0.6', DeprecationWarning)
        config[TRAINER] = config[TRAINING]
        del config[TRAINING]
    return config
```

When loading a configuration, all transformations for versions newer than the config's version are automatically applied in order.

Sources: [ludwig/utils/backward_compatibility.py:90-109](), [ludwig/utils/version_transformation.py:27-246](), [tests/ludwig/utils/test_version_transformation.py:1-47]()

## Configuration Loading and Rendering

The configuration system supports loading from various formats and rendering complete configurations:

```mermaid
flowchart LR
    YAMLString["YAML String"] --> ConfigLoader["Config Loader"]
    YAMLFile["YAML File"] --> ConfigLoader
    PythonDict["Python Dict"] --> ConfigLoader
    
    ConfigLoader --> VersionUpgrade["Version Upgrade"]
    VersionUpgrade --> SchemaLoad["Schema Loading"]
    SchemaLoad --> DefaultsApply["Apply Defaults"]
    DefaultsApply --> CompleteConfig["Complete Config"]
    
    CompleteConfig --> ConfigRender["Config Renderer"]
    ConfigRender --> OutputYAML["Output YAML"]
```

Users can render a complete configuration using the CLI:

```bash
ludwig render_config -c config.yaml -o rendered_config.yaml
```

This produces a full configuration with all default values filled in, which is useful for understanding available options.

Sources: [ludwig/utils/defaults.py:50-98]()

## Type Registries

Ludwig uses registries to manage different types of components (encoders, decoders, optimizers, etc.). The configuration system ensures that type values correspond to registered components:

```mermaid
classDiagram
    class Registry {
        +register(name, item)
        +get(name)
        +keys()
    }
    
    Registry <|-- FeatureRegistry
    Registry <|-- EncoderRegistry
    Registry <|-- DecoderRegistry
    Registry <|-- OptimizerRegistry
    Registry <|-- SplitRegistry
    
    FeatureRegistry --> EncoderRegistry: uses
    FeatureRegistry --> DecoderRegistry: uses
```

Registries allow for extension of Ludwig with custom components while maintaining schema validation.

Sources: [ludwig/schema/optimizers.py:16-27](), [ludwig/schema/split.py:11-201]()

## Configuration Example

Here's an abbreviated example of a Ludwig configuration:

```yaml
input_features:
  - name: text
    type: text
    encoder:
      type: bert
      pretrained_model_name_or_path: bert-base-uncased
      
output_features:
  - name: class
    type: category
    
trainer:
  batch_size: 32
  learning_rate: 0.001
  epochs: 10
```

When processed through the configuration system, all default values are filled in, validation is performed, and the result is a complete configuration that can be used to build a model.

## Creating Custom Configurations

When extending Ludwig with custom components, you need to define corresponding schema classes. A typical pattern is:

1. Create a dataclass that inherits from `BaseMarshmallowConfig`
2. Define fields with appropriate validation types
3. Register the class with the appropriate registry

For example, defining a custom optimizer:

```python
@register_optimizer(name="custom_optimizer")
@ludwig_dataclass
class CustomOptimizerConfig(BaseOptimizerConfig):
    """Parameters for custom optimization."""

    optimizer_class: ClassVar[torch.optim.Optimizer] = CustomOptimizer
    type: str = schema_utils.ProtectedString("custom_optimizer")
    
    # Custom parameters with validation
    my_param: float = schema_utils.NonNegativeFloat(
        default=0.01,
        description="My custom parameter",
    )
```

This ensures your custom components work seamlessly with the configuration system.

Sources: [ludwig/schema/optimizers.py:66-102](), [ludwig/schema/utils.py:32-43]()

---

# Page: Schema Definition

# Schema Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/schema/common_fields.py](ludwig/schema/common_fields.py)
- [ludwig/schema/defaults/utils.py](ludwig/schema/defaults/utils.py)
- [ludwig/schema/features/preprocessing/utils.py](ludwig/schema/features/preprocessing/utils.py)
- [ludwig/schema/metadata/__init__.py](ludwig/schema/metadata/__init__.py)
- [ludwig/schema/metadata/configs/combiners.yaml](ludwig/schema/metadata/configs/combiners.yaml)
- [ludwig/schema/metadata/configs/common.yaml](ludwig/schema/metadata/configs/common.yaml)
- [ludwig/schema/metadata/configs/preprocessing.yaml](ludwig/schema/metadata/configs/preprocessing.yaml)
- [ludwig/schema/metadata/parameter_metadata.py](ludwig/schema/metadata/parameter_metadata.py)
- [ludwig/schema/optimizers.py](ludwig/schema/optimizers.py)
- [ludwig/schema/preprocessing.py](ludwig/schema/preprocessing.py)
- [ludwig/schema/split.py](ludwig/schema/split.py)
- [ludwig/schema/utils.py](ludwig/schema/utils.py)
- [tests/ludwig/marshmallow/test_fields_misc.py](tests/ludwig/marshmallow/test_fields_misc.py)

</details>



## Purpose and Scope

This document details the schema definition system within the Ludwig framework. It focuses on how Ludwig defines, validates, and processes configuration schemas using Python dataclasses and marshmallow. This system ensures type safety, provides validation, and enables rich documentation of configuration parameters. For information about specific configuration options, see [Configuration System](#9) and [Configuration Defaults and Validation](#9.2).

## Schema Architecture Overview

Ludwig's schema system builds strongly typed configuration objects from user-provided YAML or dictionaries. At its core, the system uses marshmallow for serialization/deserialization and Python dataclasses for strongly typed objects.

```mermaid
flowchart TD
    subgraph "Schema Definition System"
        BaseMarshmallowConfig["BaseMarshmallowConfig\n(Base schema class)"]
        SchemaFields["Schema Fields\n(String, Integer, Boolean, etc.)"]
        TypeRegistry["Type Registries\n(optimizer_registry, split_config_registry, etc.)"]
        ParameterMetadata["ParameterMetadata\n(Documentation, impact, defaults)"]
        
        BaseMarshmallowConfig --> |"inherits from"| DomainSchemas["Domain-Specific Schemas\n(OptimizerConfig, SplitConfig, etc.)"]
        SchemaFields --> |"used by"| DomainSchemas
        ParameterMetadata --> |"annotates"| SchemaFields
        DomainSchemas --> |"registered in"| TypeRegistry
    end
    
    UserConfig["User Configuration\n(YAML/Dict)"] --> |"validated against"| DomainSchemas
    DomainSchemas --> |"instantiated as"| ValidConfig["Validated Configuration Objects"]
    ValidConfig --> |"used by"| LudwigModel["Ludwig Model"]

    class BaseMarshmallowConfig,DomainSchemas,SchemaFields emphasis
```

Sources: [ludwig/schema/utils.py:160-221](ludwig/schema/utils.py:160-221), [ludwig/schema/split.py:15-22](ludwig/schema/split.py:15-22), [ludwig/schema/optimizers.py:36-58](ludwig/schema/optimizers.py:36-58)

## Base Schema Class

The `BaseMarshmallowConfig` class is the foundation of all schema definitions in Ludwig. It defines common behaviors for configuration classes, including serialization to/from dictionaries and validation.

```mermaid
classDiagram
    class BaseMarshmallowConfig {
        +to_dict() 
        +from_dict(dict) 
        +get_valid_field_names() 
        +get_class_schema()
        +log_deprecation_warnings_for_any_invalid_parameters()
    }
    
    class Meta {
        +unknown: EXCLUDE
        +ordered: True
    }
    
    BaseMarshmallowConfig --> Meta: contains
    
    class SpecificConfig {
        +specific_field1: type
        +specific_field2: type
    }
    
    BaseMarshmallowConfig <|-- SpecificConfig: inherits
```

The core functionality of the `BaseMarshmallowConfig` class includes:

1. **Dictionary conversion**: The `to_dict()` method converts schema objects to dictionaries, while `from_dict()` creates schema objects from dictionaries.
2. **Schema validation**: The class enforces field validation through marshmallow.
3. **Field introspection**: Methods like `get_valid_field_names()` allow inspection of valid configuration parameters.
4. **Warning mechanism**: The `log_deprecation_warnings_for_any_invalid_parameters()` method logs warnings for unknown parameters.

Sources: [ludwig/schema/utils.py:160-221](ludwig/schema/utils.py:160-221)

## Schema Field Types

Ludwig provides specialized field types for defining configuration parameters. These fields handle validation, type conversion, and store metadata.

| Field Type | Description | Example Usage |
|------------|-------------|---------------|
| `String` | String field with optional pattern validation | Parameter names, file paths |
| `StringOptions` | String with predefined allowed values | Enumerations like activation functions |
| `Boolean` | Boolean field (true/false) | Flags and toggles |
| `Integer` | Integer field with optional range validation | Layer counts, dimensions |
| `PositiveInteger` | Integer that must be positive | Batch sizes, sequence lengths |
| `NonNegativeInteger` | Integer that must be ≥ 0 | Count parameters |
| `Float` | Floating point value | Learning rates, decay values |
| `NonNegativeFloat` | Floating point value ≥ 0 | Dropout rates, regularization |
| `Dict` | Dictionary with string keys | Parameter groups |
| `List` | List of values of a specific type | Layer configurations |
| `DictList` | List of dictionaries | Layer definitions |

Each field type enforces validation rules and stores metadata like descriptions and default values:

```python
# Example field definition
dropout: float = schema_utils.NonNegativeFloat(
    default=0.0,
    description="Dropout rate applied to layers.",
    parameter_metadata=COMMON_METADATA["dropout"],
)
```

Sources: [ludwig/schema/utils.py:304-802](ludwig/schema/utils.py:304-802), [ludwig/schema/common_fields.py:10-67](ludwig/schema/common_fields.py:10-67)

## Parameter Metadata

Ludwig's schema system includes rich metadata for configuration parameters, going beyond simple type validation. This metadata is used for documentation, UIs, and intelligent defaults.

```mermaid
classDiagram
    class ParameterMetadata {
        +short_description: str
        +long_description: str
        +ui_display_name: str
        +default_value_reasoning: str
        +example_value: List[Any]
        +related_parameters: List[str]
        +description_implications: str
        +suggested_values: Any
        +suggested_values_reasoning: str
        +commonly_used: bool
        +expected_impact: ExpectedImpact
        +literature_references: List[str]
        +compute_tier: ComputeTier
        +to_json_dict(): Dict
    }
    
    class ExpectedImpact {
        <<enumeration>>
        UNKNOWN = 0
        LOW = 1
        MEDIUM = 2
        HIGH = 3
    }
    
    class ComputeTier {
        <<enumeration>>
        CPU = 0
        GPU_LOW = 1
        GPU_MEDIUM = 2
        GPU_HIGH = 3
    }
    
    ParameterMetadata --> ExpectedImpact: has impact level
    ParameterMetadata --> ComputeTier: has compute tier
```

The metadata provides:

1. **Documentation**: Descriptions at different levels of detail
2. **Usage guidance**: Suggested values and reasoning
3. **Impact assessment**: Expected impact on model performance
4. **Resource requirements**: Compute tier needed
5. **Reference information**: Related literature and parameters

Metadata is stored in YAML files by category (e.g., optimizers, preprocessing) and loaded at runtime:

```python
# Loading metadata from YAML
PREPROCESSING_METADATA = _load("preprocessing.yaml")
OPTIMIZER_METADATA = _load("optimizers.yaml")
```

Sources: [ludwig/schema/metadata/parameter_metadata.py:12-124](ludwig/schema/metadata/parameter_metadata.py:12-124), [ludwig/schema/metadata/__init__.py:1-40](ludwig/schema/metadata/__init__.py:1-40)

## Schema Registry Pattern

Ludwig uses registries to organize schemas by type. This pattern enables dynamic schema selection based on configuration parameters and decouples schema definitions from their usage.

```mermaid
flowchart LR
    subgraph "Registration"
        SchemaDefinition["Schema Definition\n(e.g., AdamOptimizerConfig)"]
        Registry["Type Registry\n(e.g., optimizer_registry)"]
        Decorator["@register_optimizer('adam')"]
        
        SchemaDefinition --> |"decorated with"| Decorator
        Decorator --> |"registers in"| Registry
    end
    
    subgraph "Usage"
        Config["User Config\n{'type': 'adam', ...}"]
        TypeSelection["TypeSelection Field\n(OptimizerDataclassField)"]
        ValidatedConfig["Type-Specific Config\nInstance of AdamOptimizerConfig"]
        
        Config --> TypeSelection
        TypeSelection --> |"looks up type"| Registry
        Registry --> |"returns schema"| TypeSelection
        TypeSelection --> |"instantiates"| ValidatedConfig
    end
```

Examples of registries in Ludwig:

- `optimizer_registry`: Maps optimizer names to optimizer schema classes
- `split_config_registry`: Maps split strategy names to split schema classes
- `preprocessing_registry`: Maps feature types to preprocessing schema classes

The registry pattern is implemented using decorators:

```python
@register_optimizer(name="adam")
@ludwig_dataclass
class AdamOptimizerConfig(BaseOptimizerConfig):
    optimizer_class: ClassVar[torch.optim.Optimizer] = torch.optim.Adam
    type: str = schema_utils.ProtectedString("adam")
    # ... optimizer parameters ...
```

Sources: [ludwig/schema/optimizers.py:16-26](ludwig/schema/optimizers.py:16-26), [ludwig/schema/split.py:10-18](ludwig/schema/split.py:10-18)

## Type-Based Schema Selection

Ludwig uses a dynamic type selection mechanism to choose the appropriate schema based on a `type` field in the configuration. This enables polymorphic configuration validation.

```mermaid
flowchart TD
    UserConfig["User Configuration\n{'type': 'random', ...}"]
    
    subgraph "Schema Selection"
        TypeField["type: 'random'"]
        ConditionalSchema["JSON Schema Conditionals\nif type=random then validate with RandomSplitConfig"]
        Registry["split_config_registry\nMaps 'random' to RandomSplitConfig"]
    end
    
    UserConfig --> TypeField
    TypeField --> |"used to select schema from"| Registry
    Registry --> |"builds"| ConditionalSchema
    ConditionalSchema --> |"validates"| UserConfig
    
    ConditionalSchema --> |"instantiates"| ValidConfig["Validated Configuration\nInstance of RandomSplitConfig"]
```

This pattern is implemented through specialized fields like `SplitDataclassField` and `OptimizerDataclassField`:

```python
# In PreprocessingConfig
split: BaseSplitConfig = SplitDataclassField(
    default=RANDOM,
)
```

Internally, these fields use the `TypeSelection` class, which:

1. Deserializes a dictionary to a schema object based on its `type` field
2. Generates appropriate JSON Schema for validation
3. Maps between schema types and concrete instances

Sources: [ludwig/schema/split.py:171-201](ludwig/schema/split.py:171-201), [ludwig/schema/optimizers.py:862-907](ludwig/schema/optimizers.py:862-907)

## JSON Schema Generation

Ludwig automatically generates JSON Schema from its Python dataclass schemas. This enables validation in external tools and documentation generation.

```mermaid
flowchart LR
    MarshmallowClass["Ludwig Schema Class\n(BaseMarshmallowConfig)"]
    JSONSchema["JSON Schema\n(For validation & documentation)"]
    
    MarshmallowClass --> |"unload_jsonschema_from_marshmallow_class()"| JSONSchema
    
    subgraph "JSON Schema Components"
        Properties["Properties\n(Field definitions)"]
        Enums["Enumerations\n(Valid values)"]
        Defaults["Default Values"]
        Descriptions["Descriptions"]
        Conditionals["Conditionals\n(Type-dependent validation)"]
    end
    
    JSONSchema --> Properties
    JSONSchema --> Enums
    JSONSchema --> Defaults
    JSONSchema --> Descriptions
    JSONSchema --> Conditionals
```

The JSON Schema conversion process:

1. Uses marshmallow-jsonschema to generate the basic schema
2. Adds Ludwig-specific metadata (parameter_metadata)
3. Configures additional properties behavior
4. Sets up type-dependent conditional validation

Sources: [ludwig/schema/utils.py:231-243](ludwig/schema/utils.py:231-243), [ludwig/schema/optimizers.py:845-858](ludwig/schema/optimizers.py:845-858)

## Schema Usage in Ludwig

The schema system is used throughout Ludwig to validate and transform configuration parameters:

1. **Configuration Loading**: Validates user-provided YAML or dictionary configurations
2. **Default Values**: Provides sensible defaults for omitted parameters
3. **Type Conversion**: Converts string values to appropriate Python types
4. **Validation**: Ensures parameters meet constraints (ranges, allowed values)
5. **Documentation**: Generates API documentation from schemas
6. **UI Generation**: Powers user interfaces with parameter descriptions and constraints

The schema validation process follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant LudwigModel
    participant SchemaValidation
    participant ConfigObject
    
    User->>LudwigModel: Initialize with config dict/YAML
    LudwigModel->>SchemaValidation: load_config()
    SchemaValidation->>SchemaValidation: Validate against schema
    
    alt Valid Configuration
        SchemaValidation->>ConfigObject: Create typed config object
        ConfigObject->>LudwigModel: Return validated config
        LudwigModel->>User: Successfully initialized model
    else Invalid Configuration
        SchemaValidation->>LudwigModel: Raise ValidationError
        LudwigModel->>User: Report configuration error
    end
```

Sources: [ludwig/schema/utils.py:39-82](ludwig/schema/utils.py:39-82)

## Defining Custom Schemas

To define a new schema in Ludwig, developers follow these steps:

1. Create a class inheriting from `BaseMarshmallowConfig`
2. Use the `@ludwig_dataclass` decorator
3. Define fields using schema utility functions
4. Add appropriate metadata and documentation
5. Register the schema if needed (for type-based selection)

Example of a schema definition:

```python
# Example schema definition
@ludwig_dataclass
class MyFeatureConfig(BaseMarshmallowConfig):
    """Configuration for my feature."""
    
    type: str = schema_utils.ProtectedString(
        "my_feature",
        description="Type identifier for this feature.",
    )
    
    param1: int = schema_utils.PositiveInteger(
        default=10,
        description="An important parameter that must be positive.",
        parameter_metadata=MY_FEATURE_METADATA["param1"],
    )
    
    param2: str = schema_utils.StringOptions(
        ["option1", "option2", "option3"],
        default="option1",
        description="Options for param2.",
        parameter_metadata=MY_FEATURE_METADATA["param2"],
    )
```

Sources: [ludwig/schema/utils.py:35-160](ludwig/schema/utils.py:35-160), [ludwig/schema/optimizers.py:184-212](ludwig/schema/optimizers.py:184-212)

## Summary

Ludwig's schema definition system provides a robust foundation for configuration validation, documentation, and type safety. Key components include:

1. **BaseMarshmallowConfig**: Base class for all schema definitions
2. **Field Types**: Specialized fields for different parameter types
3. **Parameter Metadata**: Rich documentation and hints for parameters
4. **Type Registries**: Dynamic schema selection based on type
5. **JSON Schema Generation**: External validation and documentation

This system ensures that Ludwig configurations are valid, well-documented, and properly typed, enhancing both developer and user experience.

---

# Page: Configuration Defaults and Validation

# Configuration Defaults and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/data/utils.py](ludwig/data/utils.py)
- [ludwig/schema/__init__.py](ludwig/schema/__init__.py)
- [ludwig/utils/backward_compatibility.py](ludwig/utils/backward_compatibility.py)
- [ludwig/utils/config_utils.py](ludwig/utils/config_utils.py)
- [ludwig/utils/defaults.py](ludwig/utils/defaults.py)
- [ludwig/utils/version_transformation.py](ludwig/utils/version_transformation.py)
- [tests/ludwig/utils/test_backward_compatibility.py](tests/ludwig/utils/test_backward_compatibility.py)
- [tests/ludwig/utils/test_config_utils.py](tests/ludwig/utils/test_config_utils.py)
- [tests/ludwig/utils/test_defaults.py](tests/ludwig/utils/test_defaults.py)
- [tests/ludwig/utils/test_version_transformation.py](tests/ludwig/utils/test_version_transformation.py)

</details>



This document explains Ludwig's configuration system, specifically how default values are applied and how configurations are validated. The configuration system is a core component of Ludwig that ensures user-provided configurations are valid, complete, and compatible with the current version of the framework.

## Overview of the Configuration System

Ludwig's configuration system manages three key aspects:

1. **Schema Definition**: Defines the structure and valid values for configurations (see [Schema Definition](9.1))
2. **Default Values**: Provides sensible defaults for parameters not specified by users
3. **Validation**: Ensures configurations are valid according to the defined schemas
4. **Backward Compatibility**: Upgrades configurations from older Ludwig versions

```mermaid
graph TD
    User["User Config YAML"] --> Upgrade["Upgrade Config\nto Latest Version"]
    Upgrade --> Schema["Apply Schema\nValidation"]
    Schema --> Defaults["Apply Default\nValues"]
    Defaults --> Complete["Complete Config"]
    Complete --> ModelBuild["Build Ludwig Model"]
    
    class User,Complete emphasis
```

Sources: [ludwig/utils/defaults.py:50-59](), [ludwig/utils/backward_compatibility.py:90-126]()

## Configuration Defaults

Ludwig provides sensible defaults for all configuration parameters. This allows users to specify only the parameters they want to customize while relying on the defaults for everything else.

### Default Random Seed

Ludwig uses a default random seed of 42 for reproducibility:

```mermaid
graph LR
    Config["User Config"] -- "No random_seed specified" --> DefaultSeed["default_random_seed = 42"]
    DefaultSeed --> FinalConfig["Final Config"]
```

Sources: [ludwig/utils/defaults.py:35]()

### Feature-Specific Defaults

Each feature type in Ludwig (text, image, category, number, etc.) has its own set of default parameters for preprocessing, encoding, and decoding. These defaults are defined in their respective schemas and applied automatically when not specified by the user.

```mermaid
graph TD
    subgraph "Feature Type Registry"
        TextReg["TextInputFeature"]
        CatReg["CategoryInputFeature"]
        NumReg["NumberInputFeature"]
        ImgReg["ImageInputFeature"]
        SeqReg["SequenceInputFeature"]
        BinReg["BinaryInputFeature"]
        AudReg["AudioInputFeature"]
    end
    
    subgraph "Default Preprocessing Parameters"
        TextPreproc["Text Preprocessing Defaults"]
        CatPreproc["Category Preprocessing Defaults"]
        NumPreproc["Number Preprocessing Defaults"]
        ImgPreproc["Image Preprocessing Defaults"]
        SeqPreproc["Sequence Preprocessing Defaults"]
        BinPreproc["Binary Preprocessing Defaults"]
        AudPreproc["Audio Preprocessing Defaults"]
    end
    
    TextReg --> TextPreproc
    CatReg --> CatPreproc
    NumReg --> NumPreproc
    ImgReg --> ImgPreproc
    SeqReg --> SeqPreproc
    BinReg --> BinPreproc
    AudReg --> AudPreproc
    
    UserConfig["User Config"] --> FeatConfig["Feature Configuration"]
    FeatConfig --> DefaultMerge["Merge with Defaults"]
    DefaultMerge --> FinalConfig["Final Feature Config"]
    
    TextPreproc --> DefaultMerge
    CatPreproc --> DefaultMerge
    NumPreproc --> DefaultMerge
    ImgPreproc --> DefaultMerge
    SeqPreproc --> DefaultMerge
    BinPreproc --> DefaultMerge
    AudPreproc --> DefaultMerge
```

Sources: [ludwig/utils/defaults.py:37-47](), [ludwig/utils/config_utils.py:42-57]()

### Global Defaults vs. Feature-Specific Defaults

Ludwig's configuration system distinguishes between global defaults and feature-specific defaults:

1. **Global Defaults**: Applied to all features of a specific type
2. **Feature-Specific Defaults**: Applied only to specific named features

When merging defaults, feature-specific settings override global defaults, which in turn override Ludwig's built-in defaults.

```mermaid
flowchart TD
    subgraph "Defaults Precedence"
        A["Built-in Ludwig Defaults"] --> B["Global Defaults from Config"]
        B --> C["Feature-Specific Settings"]
    end
```

Sources: [ludwig/utils/config_utils.py:71-80]()

## Configuration Validation

Ludwig validates configurations using schemas defined with the [marshmallow](https://marshmallow.readthedocs.io/) library. The validation process ensures that:

1. Required parameters are present
2. Parameter values are of the correct type
3. Parameter values meet any defined constraints (e.g., range limits)
4. No invalid or unknown parameters are specified

```mermaid
graph TD
    UserConfig["User Config"] --> BackwardCompat["Backward Compatibility"]
    BackwardCompat --> |"Upgraded Config"| SchemaValidation["Schema Validation"]
    SchemaValidation --> |"Valid?"| Valid{Valid?}
    Valid --> |"Yes"| DefaultsApply["Apply Defaults"]
    Valid --> |"No"| ErrorMsg["Validation Error Message"]
    DefaultsApply --> FinalConfig["Final Config"]
```

Sources: [ludwig/utils/defaults.py:52-53](), [ludwig/schema/model_config.py]() (file referenced in imports)

## Backward Compatibility System

Ludwig's backward compatibility system ensures that configurations created with older versions of Ludwig can still be used with newer versions. This is achieved through a series of version transformations that are applied in order based on the configuration's version.

```mermaid
graph TD
    OldConfig["Old Config (v0.4)"] --> |"Upgrade"| MidConfig["Mid-Version Config (v0.5)"]
    MidConfig --> |"Upgrade"| NewConfig["Latest Config (v0.7+)"]
    
    subgraph "Version Transformations"
        Trans1["Rename training → trainer"]
        Trans2["Upgrade missing_value_strategy"]
        Trans3["Move preprocessing params to defaults"]
        Trans4["Nest encoder/decoder parameters"]
        Trans5["Update hyperopt configuration"]
    end
    
    OldConfig --> Trans1
    Trans1 --> MidConfig
    MidConfig --> Trans2
    Trans2 --> Trans3
    Trans3 --> Trans4
    Trans4 --> Trans5
    Trans5 --> NewConfig
```

Sources: [ludwig/utils/backward_compatibility.py:90-126](), [ludwig/utils/version_transformation.py:121-171]()

### Version Transformation Registry

The backward compatibility system uses a registry of transformations that are applied in order:

```mermaid
classDiagram
    class VersionTransformationRegistry {
        -_registry: Dict[str, List[VersionTransformation]]
        +register(transformation: VersionTransformation)
        +get_transformations(from_version: str, to_version: str): List[VersionTransformation]
        +update_config(config: Dict, from_version: str, to_version: str): Dict
    }
    
    class VersionTransformation {
        +transform: Callable[[Dict], Dict]
        +version: str
        +pkg_version: PackageVersion
        +prefixes: List[str]
        +transform_config(config: Dict)
        +transform_config_with_prefix(config: Dict, prefix: str)
    }
    
    VersionTransformationRegistry o-- VersionTransformation : contains
```

Sources: [ludwig/utils/version_transformation.py:28-171]()

### Common Configuration Transformations

Ludwig applies various transformations to upgrade older configurations:

1. **Renaming Parameters**: For example, renaming `training` to `trainer`
2. **Restructuring Nested Parameters**: Moving parameters into appropriate sections
3. **Updating Feature Types**: For example, changing `numerical` to `number`
4. **Upgrading Missing Value Strategies**: For example, replacing `backfill` with `bfill`
5. **Nesting Encoder/Decoder Parameters**: Moving parameters into proper encoder/decoder sections

Sources: [ludwig/utils/backward_compatibility.py:250-300](), [ludwig/utils/backward_compatibility.py:330-436]()

## Configuration Rendering

Ludwig provides a `render_config` function to display the complete configuration with all defaults applied. This is useful for understanding how Ludwig interprets your configuration and what default values are being used.

```mermaid
graph LR
    UserConfig["User Config"] --> UpgradeConfig["upgrade_config_dict_to_latest_version"]
    UpgradeConfig --> ModelConfig["ModelConfig.from_dict"]
    ModelConfig --> |"Complete Config"| Render["Render to YAML"]
    Render --> Output["Output File or Console"]
```

Sources: [ludwig/utils/defaults.py:50-59](), [ludwig/utils/defaults.py:62-98]()

### CLI Interface

Ludwig provides a command-line interface for rendering configurations:

```
ludwig render_config -c config.yaml -o rendered_config.yaml
```

This command loads a configuration file, applies all upgrades and defaults, and saves the complete configuration to a new file.

Sources: [ludwig/utils/defaults.py:62-98]()

## Common Configuration Patterns

### Missing Value Strategies

Ludwig provides default strategies for handling missing values in features, but these can be overridden:

```python
# Default for input features (typically fill with appropriate value)
config["defaults"]["category"]["preprocessing"]["missing_value_strategy"] = "fill_with_mode"

# Default for output features (typically drop rows with missing values)
config["defaults"]["category"]["preprocessing"]["missing_value_strategy"] = "drop_row"
```

The system will ensure appropriate missing value strategies are applied based on whether a feature is an input or output feature.

Sources: [tests/ludwig/utils/test_defaults.py:118-138]()

### Early Stopping with Hyperopt

When using hyperparameter optimization with a scheduler, early stopping is automatically disabled to allow the scheduler to manage trial lifecycles:

```python
# With hyperopt scheduler
config["hyperopt"]["executor"]["scheduler"] = {"type": "async_hyperband"}
# Result: trainer["early_stop"] = -1 (disabled)

# Without hyperopt scheduler
# Result: trainer["early_stop"] = default value (typically 5)
```

Sources: [tests/ludwig/utils/test_defaults.py:73-115]()

## Summary

Ludwig's configuration system provides a robust mechanism for handling defaults, validating configurations, and ensuring backward compatibility. This allows users to write concise configurations while still having access to all of Ludwig's features through sensible defaults. The system also ensures that configurations created with older versions of Ludwig continue to work with newer versions, providing a smooth upgrade path for users.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/api.py](ludwig/api.py)
- [ludwig/collect.py](ludwig/collect.py)
- [ludwig/evaluate.py](ludwig/evaluate.py)
- [ludwig/experiment.py](ludwig/experiment.py)
- [ludwig/hyperopt_cli.py](ludwig/hyperopt_cli.py)
- [ludwig/predict.py](ludwig/predict.py)
- [ludwig/preprocess.py](ludwig/preprocess.py)
- [ludwig/train.py](ludwig/train.py)
- [ludwig/utils/math_utils.py](ludwig/utils/math_utils.py)

</details>



This page covers advanced features and functionality in Ludwig that go beyond basic model creation, training, and evaluation. These topics are intended for users who want to extend Ludwig's capabilities, optimize their models, or deploy them in production environments. If you're looking for basic functionality, see [Ludwig API](#2), [Training and Prediction Pipelines](#2.2), or [Model Architectures](#5).

## 1. Custom Features and Encoders

Ludwig's feature system is designed to be extensible. You can create custom features and encoders to handle specialized data types or implement novel encoding strategies.

### Creating Custom Features

To create a custom feature, you need to extend the appropriate base feature class and implement the required methods:

```mermaid
classDiagram
    class BaseFeatureMixin {
        +build_input(input_dataframe, training_set_metadata)
        +feature_data(output_df)
        +add_feature_data(feature_config, input_df, set_name)
        +create_sample_feature_config()
    }
    BaseFeatureMixin <|-- CustomFeature
    
    class InputFeature {
        +create_encoder()
        +get_input_dtype()
        +get_output_shape()
    }
    InputFeature <|-- CustomInputFeature
    
    class OutputFeature {
        +create_decoder()
        +get_output_dtype()
        +postprocess_predictions()
    }
    OutputFeature <|-- CustomOutputFeature
```

Example workflow for implementing a custom input feature:

1. Extend the appropriate base class
2. Implement the required methods
3. Register your feature in Ludwig's registry

### Creating Custom Encoders

Custom encoders allow for specialized processing of feature data:

```mermaid
classDiagram
    class Encoder {
        +forward(inputs)
        +get_schema()
        +output_shape
    }
    Encoder <|-- CustomEncoder
    
    class Decoder {
        +forward(combiner_output)
        +get_schema()
    }
    Decoder <|-- CustomDecoder
    
    CustomEncoder --> CustomFeature : provides encoding for
    CustomDecoder --> CustomFeature : provides decoding for
```

When implementing a custom encoder, you need to handle both the model architecture and the data processing logic.

Sources: [ludwig/api.py:1-1161]()

## 2. MLflow Integration

Ludwig integrates with MLflow to track experiments, model parameters, and performance metrics. This integration is done through the callback system.

### Setting Up MLflow Tracking

```mermaid
sequenceDiagram
    participant "User" as User
    participant "LudwigModel" as Ludwig
    participant "MLflowCallback" as MLflow
    participant "MLflow Server" as Server
    
    User->>Ludwig: Create model with MLflowCallback
    Ludwig->>MLflow: Initialize with experiment name
    MLflow->>Server: Create or get experiment
    
    User->>Ludwig: Call train()
    Ludwig->>MLflow: on_train_start(model, config)
    MLflow->>Server: Log parameters from config
    
    loop During Training
        Ludwig->>MLflow: on_epoch_end(progress_tracker)
        MLflow->>Server: Log metrics
    end
    
    Ludwig->>MLflow: on_train_end(output_directory)
    MLflow->>Server: Log model artifacts
```

Example of using MLflow with Ludwig:

```python
from ludwig.callbacks import MLflowCallback

callback = MLflowCallback(
    tracking_uri="http://localhost:5000",
    experiment_name="my_experiment"
)

model = LudwigModel(
    config=config,
    callbacks=[callback]
)
```

MLflow captures:
- Model parameters
- Training metrics
- Validation metrics
- Test metrics
- Model artifacts

Sources: [ludwig/api.py:621-767]()

## 3. Hyperparameter Optimization

Ludwig provides built-in hyperparameter optimization through integration with Ray Tune.

### Basic Hyperopt Configuration

To use hyperparameter optimization, you need to add a `hyperopt` section to your Ludwig configuration:

```mermaid
graph TD
    subgraph "Hyperopt Configuration Flow"
        A["Ludwig Config with hyperopt section"] --> B["Ray Tune Search"]
        B --> C["Model Training"]
        C --> D["Performance Evaluation"]
        D --> B
        B --> E["Best Parameters"]
    end
```

The hyperopt section defines:
- Parameters to optimize
- Search algorithms
- Search spaces
- Execution strategy

### Search Space Definition

Ludwig supports various search space distributions:

| Distribution | Description | Example |
|--------------|-------------|---------|
| `choice` | Random choice from a list of options | `choice([0.1, 0.01, 0.001])` |
| `uniform` | Uniform distribution | `uniform(0, 10)` |
| `loguniform` | Log-uniform distribution | `loguniform(1e-5, 0.1)` |
| `randint` | Random integer | `randint(1, 10)` |

### Running Hyperparameter Optimization

Using the CLI:

```bash
ludwig hyperopt --config hyperopt_config.yaml --dataset data.csv
```

Using the Python API:

```python
from ludwig.hyperopt import hyperopt

results = hyperopt(config=config, dataset=dataset)
```

Sources: [ludwig/hyperopt_cli.py:1-418]()

## 4. Model Inspection and Visualization

Ludwig provides tools to inspect and visualize models, collect activations, and analyze weights.

### Collecting Activations

```mermaid
flowchart TD
    subgraph "Activation Collection Process"
        A["Loaded Model"] --> B["Define Layers to Collect"]
        B --> C["Run collect_activations()"]
        C --> D["Process Dataset"]
        D --> E["Extract Tensors"]
        E --> F["Save as .npy Files"]
    end
```

This feature allows you to extract activation tensors from specific layers as the model processes data, which is useful for:
- Debugging model behavior
- Feature visualization
- Understanding hidden representations

Example using the CLI:

```bash
ludwig collect activations --model_path model --layers layer1 layer2 --dataset test_data.csv
```

### Collecting Weights

Similar to collecting activations, Ludwig also provides tools to extract and analyze model weights:

```bash
ludwig collect weights --model_path model --tensors weight1 weight2
```

### Model Summary

You can print a summary of the model architecture:

```bash
ludwig collect names --model_path model
```

This provides a comprehensive view of all layers and parameters in the model.

Sources: [ludwig/collect.py:1-486]()

## 5. Deployment Strategies

Ludwig offers several deployment options for trained models.

### Saving Models for Inference

```mermaid
flowchart LR
    subgraph "Model Deployment Options"
        A["Trained LudwigModel"] --> B["Save for Inference"]
        A --> C["Deploy as Service"]
        A --> D["Export to Optimized Format"]
        
        B --> E["Lightweight Inference Model"]
        C --> F["REST API Endpoint"]
        D --> G["ONNX / TorchScript"]
    end
```

### Model Serving

Ludwig models can be served as REST APIs:

1. Using the Ludwig Server module
2. Exporting to TorchServe
3. Containerizing with Docker

### Export Options

Models can be exported to:
- ONNX format
- TorchScript
- HuggingFace Hub

Example of uploading to HuggingFace Hub:

```python
model.upload(
    hub="huggingface",
    repo_id="username/model-name",
    private=True
)
```

Sources: [ludwig/api.py:3400-3480]()

## 6. Advanced Math and Processing Utilities

Ludwig includes various utility functions for mathematical operations and data processing that can be useful for advanced use cases.

### Math Utilities

Ludwig provides several mathematical utility functions:

| Function | Description |
|----------|-------------|
| `softmax` | Applies softmax with temperature parameter |
| `int_type` | Determines optimal integer type based on value |
| `convert_size` | Converts bytes to human-readable format |
| `round2precision` | Rounds to specified precision with options |
| `cumsum` | Computes cumulative sum of a list |

Example usage:

```python
from ludwig.utils.math_utils import softmax, convert_size

# Apply softmax with temperature
probabilities = softmax(logits, temperature=0.7)

# Convert bytes to human-readable format
readable_size = convert_size(1048576)  # "1.0 MB"
```

Sources: [ludwig/utils/math_utils.py:1-66]()

## 7. LLM Advanced Usage

Ludwig supports advanced usage patterns with Large Language Models (LLMs).

### Working with Adapters

```mermaid
flowchart TD
    subgraph "LLM Adaptation Process"
        A["Base LLM"] --> B["Initialize with Adapter"]
        B --> C["Fine-tune Adapter Only"]
        C --> D["Evaluate Adapted Model"]
        D --> E{{"Merge and Unload"}}
        E --> F["Optimized Model"]
    end
```

Ludwig supports Parameter-Efficient Fine-Tuning (PEFT) methods:
- LoRA (Low-Rank Adaptation)
- Prefix tuning
- Prompt tuning

### Merging and Unloading Adapters

After training with adapters, you can merge them back into the base model for inference optimization:

```python
# This happens automatically if specified in config
if model.is_merge_and_unload_set():
    model.model.merge_and_unload(progressbar=True)
```

This creates a standalone model without adapter overhead.

### Zero-shot LLM Usage

Ludwig supports using pre-trained LLMs in a zero-shot setting:

```python
config = {
    "model_type": "LLM",
    "base_model": "google/flan-t5-small",
    "trainer": {"type": "none"},
    "input_features": [
        {"name": "input_text", "type": "text"}
    ],
    "output_features": [
        {"name": "output_text", "type": "text"}
    ]
}

model = LudwigModel(config)
predictions = model.predict(dataset=input_data)
```

Sources: [ludwig/api.py:774-786](), [ludwig/api.py:352-362]()

## 8. Experiment CLI and Advanced Workflows

Ludwig provides several command-line interfaces for advanced workflows.

### Experiment Workflow

```mermaid
flowchart TD
    subgraph "Ludwig Experiment Workflow"
        A["Define Config"] --> B["Run Experiment CLI"]
        B --> C["Train Model"]
        C --> D["Evaluate Model"]
        D --> E["Save Results"]
        E --> F["Analyze Performance"]
    end
```

The experiment CLI combines training and evaluation in one command:

```bash
ludwig experiment --config config.yaml --dataset data.csv
```

### K-Fold Cross-Validation

Ludwig supports k-fold cross-validation for more robust model evaluation:

```bash
ludwig experiment --config config.yaml --dataset data.csv --k_fold 5
```

This automatically:
1. Splits data into k folds
2. Trains k separate models
3. Aggregates results across all folds
4. Reports average performance metrics

Sources: [ludwig/experiment.py:1-535](), [ludwig/train.py:1-400](), [ludwig/evaluate.py:1-268]()

## 9. Working with Distributed Training

Ludwig supports distributed training across multiple GPUs and nodes.

### Ray Backend

```mermaid
flowchart TD
    subgraph "Distributed Training with Ray"
        A["LudwigModel API"] --> B["Backend Selection"]
        B --> C["Ray Backend"]
        C --> D["Ray Trainer"]
        D --> E["Ray Dataset"]
        E --> F["Parallel Workers"]
        F --> G["Synchronized Model"]
    end
```

To use Ray for distributed training:

```python
model = LudwigModel(
    config=config,
    backend="ray"
)
```

### Scaling Considerations

When scaling to multiple GPUs or nodes:

1. **Data Parallelism**: Each worker processes a subset of data
2. **Synchronization**: Gradients are synchronized across workers
3. **Resource Allocation**: Configure resources appropriately per worker

Example Ray backend configuration:

```yaml
backend:
  type: ray
  processor:
    type: ray
    num_workers: 4
    cpu_per_worker: 2
    gpu_per_worker: 1
```

Sources: [ludwig/api.py:647-786]()

## 10. Preprocessing Advanced Options

Ludwig offers advanced preprocessing options for specialized data handling.

### Custom Preprocessing Workflows

```mermaid
flowchart LR
    subgraph "Advanced Preprocessing Pipeline"
        A["Raw Data"] --> B["Format Detection"]
        B --> C["Custom Preprocessor"]
        C --> D["Feature Processing"]
        D --> E["Dataset Construction"]
        E --> F["Preprocessed Dataset"]
    end
```

Custom preprocessing can be defined using the preprocessing CLI:

```bash
ludwig preprocess --preprocessing_config preprocess_config.yaml --dataset data.csv
```

This allows for dataset transformation, feature engineering, and specialized handling before model training.

Sources: [ludwig/preprocess.py:1-284]()

## Summary

This page covered the advanced features of Ludwig, including custom extensions, optimization, deployment, and specialized workflows. These tools enable more powerful and flexible use of the Ludwig framework beyond basic model training and prediction.

For more information on specific topics, see the related pages on [Feature System](#4), [Training System](#6), or [Distributed Training](#7).

---

# Page: Custom Features and Encoders

# Custom Features and Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest_slow.yml](.github/workflows/pytest_slow.yml)
- [ludwig/encoders/text_encoders.py](ludwig/encoders/text_encoders.py)
- [ludwig/features/bag_feature.py](ludwig/features/bag_feature.py)
- [ludwig/features/base_feature.py](ludwig/features/base_feature.py)
- [ludwig/features/binary_feature.py](ludwig/features/binary_feature.py)
- [ludwig/features/category_feature.py](ludwig/features/category_feature.py)
- [ludwig/features/date_feature.py](ludwig/features/date_feature.py)
- [ludwig/features/h3_feature.py](ludwig/features/h3_feature.py)
- [ludwig/features/sequence_feature.py](ludwig/features/sequence_feature.py)
- [ludwig/features/set_feature.py](ludwig/features/set_feature.py)
- [ludwig/features/text_feature.py](ludwig/features/text_feature.py)
- [ludwig/features/timeseries_feature.py](ludwig/features/timeseries_feature.py)
- [ludwig/features/vector_feature.py](ludwig/features/vector_feature.py)
- [ludwig/schema/encoders/text_encoders.py](ludwig/schema/encoders/text_encoders.py)
- [ludwig/utils/hf_utils.py](ludwig/utils/hf_utils.py)
- [tests/ludwig/encoders/test_llm_encoders.py](tests/ludwig/encoders/test_llm_encoders.py)
- [tests/ludwig/encoders/test_text_encoders.py](tests/ludwig/encoders/test_text_encoders.py)
- [tests/ludwig/utils/test_hf_utils.py](tests/ludwig/utils/test_hf_utils.py)

</details>



This page provides a comprehensive guide on extending Ludwig's functionality by creating custom features and encoders. Ludwig's modular architecture allows users to implement their own feature types and encoder architectures to handle specialized data formats or build new model architectures.

For information about the built-in feature types, see [Feature System](#4). For details on the preprocessing pipeline, see [Data Processing System](#3).

## Table of Contents
- [Feature System Architecture](#feature-system-architecture)
- [Creating Custom Input Features](#creating-custom-input-features)
- [Creating Custom Output Features](#creating-custom-output-features)
- [Creating Custom Encoders](#creating-custom-encoders)
- [TorchScript Compatibility](#torchscript-compatibility)

## Feature System Architecture

Ludwig's feature system follows a hierarchical architecture with mixins and inheritance to make it both flexible and extensible.

```mermaid
classDiagram
    class BaseFeatureMixin {
        <<Abstract>>
        +type(): str
        +cast_column(column, backend): DataFrame
        +get_feature_meta(...): FeatureMetadataDict
        +add_feature_data(...): None
    }
    
    class InputFeature {
        <<Abstract>>
        +initialize_encoder(encoder_config)
        +forward(inputs): EncoderOutputDict
        +input_shape: torch.Size
        +output_shape: torch.Size
        +input_dtype: torch.dtype
    }
    
    class OutputFeature {
        <<Abstract>>
        +initialize_decoder(decoder_config)
        +logits(inputs): Dict[str, Tensor]
        +predictions(...): Dict[str, Tensor]
        +train_loss(targets, predictions): Tensor
        +eval_loss(targets, predictions): Tensor
    }
    
    BaseFeatureMixin <|-- TextFeatureMixin
    BaseFeatureMixin <|-- BinaryFeatureMixin
    BaseFeatureMixin <|-- SequenceFeatureMixin
    BaseFeatureMixin <|-- CategoryFeatureMixin
    BaseFeatureMixin <|-- SetFeatureMixin
    BaseFeatureMixin <|-- BagFeatureMixin
    BaseFeatureMixin <|-- TimeseriesFeatureMixin
    BaseFeatureMixin <|-- VectorFeatureMixin
    BaseFeatureMixin <|-- DateFeatureMixin
    BaseFeatureMixin <|-- H3FeatureMixin
    
    InputFeature <|-- TextInputFeature
    InputFeature <|-- BinaryInputFeature
    InputFeature <|-- SequenceInputFeature
    InputFeature <|-- CategoryInputFeature
    InputFeature <|-- SetInputFeature
    InputFeature <|-- BagInputFeature
    InputFeature <|-- TimeseriesInputFeature
    InputFeature <|-- VectorInputFeature
    InputFeature <|-- DateInputFeature
    InputFeature <|-- H3InputFeature
    
    OutputFeature <|-- TextOutputFeature
    OutputFeature <|-- BinaryOutputFeature
    OutputFeature <|-- SequenceOutputFeature
    OutputFeature <|-- CategoryOutputFeature
    OutputFeature <|-- SetOutputFeature
    OutputFeature <|-- TimeseriesOutputFeature
    OutputFeature <|-- VectorOutputFeature
    
    TextFeatureMixin -- TextInputFeature
    BinaryFeatureMixin -- BinaryInputFeature
    SequenceFeatureMixin -- SequenceInputFeature
    CategoryFeatureMixin -- CategoryInputFeature
    SetFeatureMixin -- SetInputFeature
    BagFeatureMixin -- BagInputFeature
    TimeseriesFeatureMixin -- TimeseriesInputFeature
    VectorFeatureMixin -- VectorInputFeature
    DateFeatureMixin -- DateInputFeature
    H3FeatureMixin -- H3InputFeature
    
    TextFeatureMixin -- TextOutputFeature
    BinaryFeatureMixin -- BinaryOutputFeature
    SequenceFeatureMixin -- SequenceOutputFeature
    CategoryFeatureMixin -- CategoryOutputFeature
    SetFeatureMixin -- SetOutputFeature
    TimeseriesFeatureMixin -- TimeseriesOutputFeature
    VectorFeatureMixin -- VectorOutputFeature
```

Sources:
- [ludwig/features/base_feature.py:57-117]()
- [ludwig/features/base_feature.py:167-196]()
- [ludwig/features/base_feature.py:202-537]()

The architecture consists of three main components:

1. **BaseFeatureMixin**: The foundation for all features, providing shared preprocessing functionality.
2. **InputFeature**: Base class for all input features, handling encoding of input data.
3. **OutputFeature**: Base class for all output features, handling decoding, loss computation, and metrics.

Feature-specific mixins (like `TextFeatureMixin`, `BinaryFeatureMixin`, etc.) extend `BaseFeatureMixin` to provide type-specific preprocessing functionality. The concrete feature classes (like `TextInputFeature`, `BinaryOutputFeature`) combine the appropriate mixin with either `InputFeature` or `OutputFeature` to create the full feature implementation.

## Creating Custom Input Features

To create a custom input feature, you need to:
1. Create a feature mixin that extends `BaseFeatureMixin`
2. Create an input feature class that extends both your mixin and `InputFeature`

### Step 1: Create a Feature Mixin

The feature mixin handles preprocessing and feature-specific metadata functions:

```python
class CustomFeatureMixin(BaseFeatureMixin):
    @staticmethod
    def type():
        return "custom"  # Feature type identifier
    
    @staticmethod
    def cast_column(column, backend):
        # Convert column to appropriate type
        return column.astype(str)
    
    @staticmethod
    def get_feature_meta(config, column, preprocessing_parameters, backend, is_input_feature):
        # Extract and compute feature metadata from the dataset
        # Return dictionary of metadata
        return {"some_metadata": "value"}
    
    @staticmethod
    def add_feature_data(feature_config, input_df, proc_df, metadata, preprocessing_parameters, backend, skip_save_processed_input):
        # Process the raw data and add it to proc_df
        proc_df[feature_config[PROC_COLUMN]] = process_data(input_df[feature_config[COLUMN]])
        return proc_df
```

### Step 2: Create an Input Feature Class

Next, create the input feature class that implements the neural network functionality:

```python
class CustomInputFeature(CustomFeatureMixin, InputFeature):
    def __init__(self, input_feature_config, encoder_obj=None, **kwargs):
        super().__init__(input_feature_config, **kwargs)
        
        if encoder_obj:
            self.encoder_obj = encoder_obj
        else:
            self.encoder_obj = self.initialize_encoder(input_feature_config.encoder)
    
    def forward(self, inputs):
        # Process inputs and pass them through the encoder
        # Return encoder output dictionary
        return self.encoder_obj(inputs)
    
    @property
    def input_shape(self) -> torch.Size:
        # Return shape of input tensor
        return torch.Size([...])
    
    @property
    def output_shape(self) -> torch.Size:
        # Return shape of output tensor
        return self.encoder_obj.output_shape
    
    @property
    def input_dtype(self):
        # Return dtype of input tensor
        return torch.float32
    
    @staticmethod
    def update_config_with_metadata(feature_config, feature_metadata, *args, **kwargs):
        # Update encoder config with metadata
        feature_config.encoder.some_param = feature_metadata["some_metadata"]
    
    @staticmethod
    def create_preproc_module(metadata: TrainingSetMetadataDict) -> torch.nn.Module:
        # Create TorchScript-compatible preprocessing module
        return CustomPreprocessing(metadata)
```

### Example: Set Feature Implementation

The `SetFeature` is a good example of a custom input feature that handles sets of categorical values:

```mermaid
flowchart LR
    subgraph "SetFeatureMixin Methods"
        type["type() -> SET"]
        cast["cast_column(column, backend) -> Column"]
        meta["get_feature_meta(...) -> Dict"]
        feature_data["feature_data(...) -> Data"]
        add_feature_data["add_feature_data(...) -> DataFrame"]
    end
    
    subgraph "SetInputFeature Methods"
        init["__init__(input_feature_config, encoder_obj)"]
        forward["forward(inputs) -> EncoderOutput"]
        input_shape["input_shape() -> torch.Size"]
        output_shape["output_shape() -> torch.Size"]
        update_config["update_config_with_metadata(...)"]
        create_preproc["create_preproc_module(metadata)"]
    end
    
    subgraph "Preprocessing"
        _SetPreprocessing["_SetPreprocessing"]
    end
    
    SetFeatureMixin --> SetInputFeature
    InputFeature --> SetInputFeature
    SetInputFeature --> _SetPreprocessing
```

Sources:
- [ludwig/features/set_feature.py:144-204]()
- [ludwig/features/set_feature.py:207-247]()

## Creating Custom Output Features

Creating a custom output feature follows a similar pattern but requires additional methods for decoding, loss computation, and metrics:

### Step 1: Create a Feature Mixin

If you're creating a matching output feature for an existing input feature, you can reuse the same mixin.

### Step 2: Create an Output Feature Class

```python
class CustomOutputFeature(CustomFeatureMixin, OutputFeature):
    def __init__(self, output_feature_config, output_features, **kwargs):
        super().__init__(output_feature_config, output_features, **kwargs)
        self.decoder_obj = self.initialize_decoder(output_feature_config.decoder)
        self._setup_loss()
        self._setup_metrics()
    
    def logits(self, inputs, **kwargs):
        # Process inputs and pass them through the decoder
        hidden = inputs[HIDDEN]
        return self.decoder_obj(hidden)
    
    def create_predict_module(self) -> PredictModule:
        # Create module for prediction
        return CustomPredict()
    
    def get_prediction_set(self):
        # Return set of tensor keys for prediction
        return {PREDICTIONS, PROBABILITIES, LOGITS}
    
    @classmethod
    def get_output_dtype(cls):
        # Return dtype of output tensor
        return torch.float32
    
    @property
    def input_shape(self) -> torch.Size:
        # Return shape of input tensor
        return torch.Size([...])
    
    @property
    def output_shape(self) -> torch.Size:
        # Return shape of output tensor
        return torch.Size([...])
    
    @staticmethod
    def update_config_with_metadata(feature_config, feature_metadata, *args, **kwargs):
        # Update decoder config with metadata
        feature_config.decoder.some_param = feature_metadata["some_metadata"]
    
    @staticmethod
    def calculate_overall_stats(predictions, targets, train_set_metadata):
        # Calculate overall statistics for evaluation
        return {}
    
    def postprocess_predictions(self, result, metadata):
        # Postprocess predictions for output
        return result
    
    @staticmethod
    def create_postproc_module(metadata: TrainingSetMetadataDict) -> torch.nn.Module:
        # Create TorchScript-compatible postprocessing module
        return CustomPostprocessing(metadata)
```

### Example: Binary Output Feature

The `BinaryOutputFeature` is a good example of a custom output feature:

```mermaid
flowchart LR
    subgraph "BinaryFeatureMixin Methods"
        type["type() -> BINARY"]
        cast["cast_column(column, backend) -> Column"]
        meta["get_feature_meta(...) -> Dict"]
        add_feature_data["add_feature_data(...) -> DataFrame"]
    end
    
    subgraph "BinaryOutputFeature Methods"
        init["__init__(output_feature_config, output_features)"]
        logits["logits(inputs) -> Tensor"]
        create_calibration["create_calibration_module(feature)"]
        create_predict["create_predict_module() -> _BinaryPredict"]
        get_prediction_set["get_prediction_set() -> Set"]
        update_config["update_config_with_metadata(...)"]
        calculate_stats["calculate_overall_stats(...)"]
        postprocess["postprocess_predictions(result, metadata)"]
        create_postproc["create_postproc_module(metadata)"]
    end
    
    subgraph "Prediction & Postprocessing"
        _BinaryPredict["_BinaryPredict"]
        _BinaryPostprocessing["_BinaryPostprocessing"]
    end
    
    BinaryFeatureMixin --> BinaryOutputFeature
    OutputFeature --> BinaryOutputFeature
    BinaryOutputFeature --> _BinaryPredict
    BinaryOutputFeature --> _BinaryPostprocessing
```

Sources:
- [ludwig/features/binary_feature.py:117-142]()
- [ludwig/features/binary_feature.py:264-398]()

## Creating Custom Encoders

Encoders transform input feature data into a representation that can be used by the model. To create a custom encoder:

1. Create an encoder class that extends `Encoder`
2. Implement the required methods and properties
3. Register the encoder using the `@register_encoder` decorator

### Example: Creating a Custom Text Encoder

```mermaid
flowchart TD
    subgraph "Encoder Hierarchy"
        Encoder["Encoder (Base Class)"]
        HFTextEncoder["HFTextEncoder"]
        HFTextEncoderImpl["HFTextEncoderImpl"]
        ALBERTEncoder["ALBERTEncoder"]
        MT5Encoder["MT5Encoder"]
        LLMEncoder["LLMEncoder"]
    end
    
    subgraph "Registration & Config"
        register_encoder["@register_encoder"]
        EncoderConfig["EncoderConfig"]
        TextEncoderConfig["TextEncoderConfig"]
        HFEncoderConfig["HFEncoderConfig"]
        LLMEncoderConfig["LLMEncoderConfig"]
    end
    
    Encoder --> HFTextEncoder
    HFTextEncoder --> HFTextEncoderImpl
    HFTextEncoder --> ALBERTEncoder
    HFTextEncoder --> MT5Encoder
    HFTextEncoder --> LLMEncoder
    
    register_encoder --> ALBERTEncoder
    register_encoder --> MT5Encoder
    register_encoder --> LLMEncoder
    
    EncoderConfig --> TextEncoderConfig
    TextEncoderConfig --> HFEncoderConfig
    HFEncoderConfig --> LLMEncoderConfig
```

Sources:
- [ludwig/encoders/text_encoders.py:78-154]()
- [ludwig/encoders/text_encoders.py:159-243]()
- [ludwig/encoders/text_encoders.py:246-370]()
- [ludwig/schema/encoders/text_encoders.py:22-96]()

Here's a code structure for creating a custom text encoder:

```python
@register_encoder("custom_text", TEXT)
class CustomTextEncoder(Encoder):
    def __init__(
        self,
        max_sequence_length,
        use_pretrained=True,
        trainable=False,
        reduce_output="sum",
        vocab_size=30000,
        embedding_size=128,
        encoder_config=None,
        **kwargs,
    ):
        super().__init__()
        
        # Initialize your encoder model here
        self.model = YourEncoderModel(...)
        
        self.config = encoder_config
        self.reduce_output = reduce_output
        self.reduce_sequence = SequenceReducer(reduce_mode=reduce_output)
        self.max_sequence_length = max_sequence_length
    
    def forward(self, inputs: torch.Tensor, mask: Optional[torch.Tensor] = None) -> EncoderOutputDict:
        # Process inputs through your model
        outputs = self.model(inputs, attention_mask=mask)
        
        # Apply reduction if needed
        if self.reduce_output is not None:
            hidden = self.reduce_sequence(outputs, self.reduce_output)
        else:
            hidden = outputs
        
        return {ENCODER_OUTPUT: hidden}
    
    @staticmethod
    def get_schema_cls() -> Type[BaseEncoderConfig]:
        # Return schema class for configuration
        return CustomTextEncoderConfig
    
    @property
    def input_shape(self) -> torch.Size:
        return torch.Size([self.max_sequence_length])
    
    @property
    def output_shape(self) -> torch.Size:
        if self.reduce_output is None:
            return torch.Size([self.max_sequence_length, self.model.hidden_size])
        elif self.reduce_output == "concat":
            return torch.Size([self.max_sequence_length * self.model.hidden_size])
        return torch.Size([self.model.hidden_size])
```

## TorchScript Compatibility

To make your custom features compatible with TorchScript for deployment, you need to implement preprocessing and postprocessing modules:

### Preprocessing Module

Preprocessing modules convert raw inputs to tensor format:

```python
class _CustomPreprocessing(torch.nn.Module):
    def __init__(self, metadata: TrainingSetMetadataDict):
        super().__init__()
        # Initialize with metadata parameters
        self.some_param = metadata["preprocessing"]["some_param"]
    
    def forward(self, v: TorchscriptPreprocessingInput) -> torch.Tensor:
        # Convert input to tensor format
        # Must handle different input types (strings, tensors, etc.)
        if torch.jit.isinstance(v, List[str]):
            # Process string inputs
            pass
        elif torch.jit.isinstance(v, torch.Tensor):
            # Process tensor inputs
            pass
        else:
            raise ValueError(f"Unsupported input: {v}")
        
        return processed_tensor
```

### Postprocessing Module

Postprocessing modules convert model outputs back to a user-friendly format:

```python
class _CustomPostprocessing(torch.nn.Module):
    def __init__(self, metadata: TrainingSetMetadataDict):
        super().__init__()
        # Initialize with metadata parameters
        self.idx2str = {i: v for i, v in enumerate(metadata["idx2str"])}
    
    def forward(self, preds: Dict[str, torch.Tensor], feature_name: str) -> FeaturePostProcessingOutputDict:
        # Extract predictions from model outputs
        predictions = output_feature_utils.get_output_feature_tensor(preds, feature_name, "predictions")
        
        # Convert to human-readable format
        processed_predictions = [self.idx2str.get(pred.item()) for pred in predictions]
        
        return {
            "predictions": processed_predictions,
            # Other outputs as needed
        }
```

### Prediction Module

To handle the actual prediction logic, implement a custom `PredictModule`:

```python
class _CustomPredict(PredictModule):
    def __init__(self, threshold=0.5):
        super().__init__()
        self.threshold = threshold
    
    def forward(self, inputs: Dict[str, torch.Tensor], feature_name: str) -> Dict[str, torch.Tensor]:
        # Extract logits from inputs
        logits = output_feature_utils.get_output_feature_tensor(inputs, feature_name, self.logits_key)
        
        # Compute predictions and probabilities
        probabilities = torch.sigmoid(logits)
        predictions = probabilities >= self.threshold
        
        return {
            self.predictions_key: predictions,
            self.probabilities_key: probabilities,
            self.logits_key: logits
        }
```

### Example: Set Feature TorchScript Modules

The Set feature provides a good example of TorchScript-compatible modules:

```mermaid
flowchart TD
    subgraph "Set Feature TorchScript Modules"
        _SetPreprocessing["_SetPreprocessing"]
        _SetPostprocessing["_SetPostprocessing"]
        _SetPredict["_SetPredict"]
    end
    
    subgraph "Methods"
        preproc_forward["forward(v: TorchscriptPreprocessingInput) -> torch.Tensor"]
        postproc_forward["forward(preds: Dict[str, torch.Tensor], feature_name: str) -> Dict"]
        predict_forward["forward(inputs: Dict[str, torch.Tensor], feature_name: str) -> Dict"]
    end
    
    _SetPreprocessing --> preproc_forward
    _SetPostprocessing --> postproc_forward
    _SetPredict --> predict_forward
```

Sources:
- [ludwig/features/set_feature.py:41-92]()
- [ludwig/features/set_feature.py:95-126]()
- [ludwig/features/set_feature.py:129-141]()

## Registering Custom Components

To make Ludwig aware of your custom components, you need to register them:

### Registering Features

Feature types are automatically registered based on their `type()` method, but you need to create a schema class and register it:

```python
from ludwig.schema.utils import ludwig_dataclass

@ludwig_dataclass
class CustomInputFeatureConfig(BaseInputFeatureConfig):
    type: str = schema_utils.ProtectedString("custom", description="Custom feature type")
    param1: str = schema_utils.String(default="value", description="Parameter description")
    # Other parameters

@ludwig_dataclass
class CustomOutputFeatureConfig(BaseOutputFeatureConfig):
    type: str = schema_utils.ProtectedString("custom", description="Custom feature type")
    param1: str = schema_utils.String(default="value", description="Parameter description")
    # Other parameters
```

### Registering Encoders

Register encoders using the `@register_encoder` decorator:

```python
from ludwig.encoders.registry import register_encoder
from ludwig.constants import TEXT

@register_encoder("custom_encoder", TEXT)
class CustomEncoder(Encoder):
    # Encoder implementation
```

By implementing these components, you can extend Ludwig to handle new types of data or create specialized architectures for your specific needs.

---

# Page: MLflow Integration

# MLflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/contribs/mlflow/__init__.py](ludwig/contribs/mlflow/__init__.py)
- [ludwig/contribs/mlflow/model.py](ludwig/contribs/mlflow/model.py)
- [ludwig/distributed/base.py](ludwig/distributed/base.py)
- [ludwig/models/ecd.py](ludwig/models/ecd.py)
- [ludwig/models/predictor.py](ludwig/models/predictor.py)
- [tests/integration_tests/test_mlflow.py](tests/integration_tests/test_mlflow.py)

</details>



This document provides technical documentation for Ludwig's MLflow integration, which enables experiment tracking, model versioning, artifact logging, and model registry capabilities. MLflow is a platform for managing the machine learning lifecycle, including experimentation, reproducibility, and deployment.

## Overview

Ludwig's MLflow integration allows you to:

1. Track experiments with metrics, parameters, and artifacts
2. Register and version models
3. Track distributed training and hyperparameter optimization
4. Export Ludwig models in MLflow format

```mermaid
flowchart TB
    subgraph "Ludwig Framework"
        Training["Training Process"]
        HyperOpt["Hyperparameter Optimization"]
        Prediction["Prediction"]
    end
    
    subgraph "MLflow Integration"
        Callback["MlflowCallback"]
        ModelExport["Model Export"]
    end

    subgraph "MLflow"
        Tracking["Tracking Server"]
        Registry["Model Registry"]
        Artifacts["Artifact Storage"]
    end

    Training -->|"Metrics, Parameters"| Callback
    HyperOpt -->|"Trial Parameters"| Callback
    Callback -->|"Log metrics & params"| Tracking
    Callback -->|"Log model & artifacts"| Artifacts
    ModelExport -->|"Register model"| Registry
    Registry -->|"Load model"| Prediction
```

Sources: 
- [ludwig/contribs/mlflow/__init__.py:37-188]()
- [ludwig/contribs/mlflow/model.py:42-218]()

## Integration Components

The MLflow integration consists of two main components:

1. **MlflowCallback**: A callback class that hooks into Ludwig's training process to log metrics, parameters, and artifacts
2. **Model Export Utilities**: Functions for saving and loading Ludwig models in MLflow format

```mermaid
classDiagram
    class MlflowCallback {
        +tracking_uri
        +experiment_id
        +experiment_name
        +run
        +external_run
        +log_artifacts: bool
        +on_train_init()
        +on_train_start()
        +on_train_end()
        +on_eval_end()
        +on_hyperopt_init()
        +on_hyperopt_trial_start()
        +prepare_ray_tune()
    }
    
    class ModelUtils {
        +save_model()
        +log_model()
        +load_model()
        +export_model()
        +log_saved_model()
    }
    
    Callback <|-- MlflowCallback
    MlflowCallback ..> ModelUtils: uses for model logging
```

Sources:
- [ludwig/contribs/mlflow/__init__.py:37-216]()
- [ludwig/contribs/mlflow/model.py:42-314]()

## Setting Up MLflow with Ludwig

To use MLflow with Ludwig, you need to add the `MlflowCallback` to your Ludwig model. The callback will handle all the interactions with MLflow.

```python
from ludwig.api import LudwigModel
from ludwig.contribs.mlflow import MlflowCallback

# Create an MLflow callback
mlflow_callback = MlflowCallback(
    tracking_uri="<your_mlflow_tracking_uri>",  # Optional
    log_artifacts=True  # Whether to log model artifacts
)

# Initialize Ludwig model with the callback
model = LudwigModel(config, callbacks=[mlflow_callback])

# Train the model - experiment tracking will happen automatically
model.train(dataset=train_data, experiment_name="my_experiment")
```

The `MlflowCallback` constructor accepts two parameters:
- `tracking_uri`: Optional URI for the MLflow tracking server
- `log_artifacts`: Boolean flag indicating whether to log model artifacts (defaults to True)

Sources:
- [ludwig/contribs/mlflow/__init__.py:38-66]()
- [tests/integration_tests/test_mlflow.py:21-45]()

## Tracking Experiments

When you train a Ludwig model with the `MlflowCallback`, it automatically logs various metrics and parameters to MLflow.

### Experiment and Run Management

The callback handles the creation of experiments and runs:

1. If an active MLflow run exists, it uses that run
2. Otherwise, it creates a new experiment if needed and starts a new run

```mermaid
flowchart TD
    Start[on_train_init] --> CheckExists{"Experiment ID\nexists?"}
    CheckExists -->|No| GetOrCreate["Get or create experiment ID"]
    CheckExists -->|Yes| CheckRun{"Active MLflow\nrun exists?"}
    GetOrCreate --> CheckRun
    
    CheckRun -->|Yes| UseExisting["Use existing run"]
    CheckRun -->|No| CheckResume{"Resume\ntraining?"}
    
    CheckResume -->|Yes| FindPreviousRun["Find previous run ID"]
    CheckResume -->|No| StartNew["Start new run"]
    
    FindPreviousRun --> PreviousExists{"Previous run\nfound?"}
    PreviousExists -->|Yes| ResumeRun["Resume run with\nprevious ID"]
    PreviousExists -->|No| StartNew
    
    ResumeRun --> LogConfig["Log configuration"]
    UseExisting --> LogConfig
    StartNew --> LogConfig
```

Sources:
- [ludwig/contribs/mlflow/__init__.py:68-126]()

### Parameter Logging

The callback logs the following parameters:
- Training configuration parameters
- Hyperparameter optimization trial parameters

### Metric Logging

During training, the callback logs metrics at evaluation steps. Metrics are captured from Ludwig's progress tracker and include:
- Training and validation metrics defined in the model
- Learning rate
- Training time

Sources:
- [ludwig/contribs/mlflow/__init__.py:161-167]()
- [ludwig/contribs/mlflow/__init__.py:219-241]()

## Model Logging and Artifacts

### Model Artifacts

When `log_artifacts=True`, the callback logs the following artifacts:
- Model configuration
- Model weights
- Training set metadata
- Other model files

```mermaid
flowchart LR
    subgraph "Ludwig Training"
        Train["train()"]
        Eval["eval_end()"]
    end
    
    subgraph "MlflowCallback"
        Callback["MlflowCallback"]
        LogMetrics["Log metrics"]
        LogArtifacts["Log artifacts"]
    end
    
    subgraph "MLflow"
        Metrics["Metrics"]
        Artifacts["Artifacts"]
        ModelRegistry["Model Registry"]
    end
    
    Train -->|"Progress tracker"| Eval
    Eval -->|"Evaluate"| Callback
    Callback -->|"on_eval_end()"| LogMetrics
    LogMetrics --> Metrics
    
    Train -->|"Complete"| Callback
    Callback -->|"on_train_end()"| LogArtifacts
    LogArtifacts --> Artifacts
    LogArtifacts -->|"Model files"| ModelRegistry
```

Sources:
- [ludwig/contribs/mlflow/__init__.py:132-138]()
- [ludwig/contribs/mlflow/__init__.py:258-265]()
- [ludwig/contribs/mlflow/model.py:42-146]()

### Background Artifact Logging

For better performance, the `MlflowCallback` can log artifacts in a background thread:

1. During training setup, a queue and background thread are initialized if `save_in_background=True`
2. Metrics and model information are added to the queue during training
3. A background thread processes the queue and logs to MLflow

Sources:
- [ludwig/contribs/mlflow/__init__.py:153-159]()
- [ludwig/contribs/mlflow/__init__.py:218-241]()

## Distributed Training with MLflow

Ludwig's MLflow integration works with distributed training backends like Ray.

### Ray Integration

The `MlflowCallback` includes specialized functionality for Ray:

1. The `prepare_ray_tune()` method configures Ray Tune to use MLflow
2. Metrics and parameters from distributed workers are aggregated and logged

```mermaid
flowchart TD
    subgraph "Ludwig API"
        LudwigModel["LudwigModel"]
    end
    
    subgraph "Distributed Training"
        Ray["Ray Backend"]
        Workers["Worker Nodes"]
    end
    
    subgraph "MLflow Integration"
        MlflowCallback["MlflowCallback"]
        Mixin["Ray-MLflow Mixin"]
    end
    
    subgraph "MLflow"
        Tracking["Tracking Server"]
        Artifacts["Artifact Storage"]
    end
    
    LudwigModel -->|"Initialize"| MlflowCallback
    MlflowCallback -->|"prepare_ray_tune()"| Mixin
    LudwigModel -->|"train() with Ray"| Ray
    Ray -->|"Distribute training"| Workers
    Workers -->|"Report metrics"| Mixin
    Mixin -->|"Log metrics"| Tracking
    Workers -->|"Save model"| Artifacts
```

Sources:
- [ludwig/contribs/mlflow/__init__.py:190-201]()
- [tests/integration_tests/test_mlflow.py:177-200]()

## Model Export and Loading

Ludwig provides utilities to export models to MLflow's model format and load them back.

### Saving and Logging Models

The `ludwig.contribs.mlflow.model` module provides functions to:
- Save a Ludwig model in MLflow format (`save_model`)
- Log a model to MLflow during a run (`log_model`)
- Export a saved Ludwig model to MLflow (`export_model`)

```python
from ludwig.contribs.mlflow.model import save_model, log_model, export_model

# Save a model locally in MLflow format
save_model(ludwig_model, path="/path/to/save")

# Log a model to MLflow during a run
log_model(ludwig_model, artifact_path="model")

# Export a saved model to MLflow
export_model("/path/to/ludwig_model", output_path="/path/to/mlflow_model")
```

Sources:
- [ludwig/contribs/mlflow/model.py:42-146]()
- [ludwig/contribs/mlflow/model.py:148-218]()
- [ludwig/contribs/mlflow/model.py:265-288]()

### Loading Models

Models saved in MLflow format can be loaded using MLflow's APIs:

```python
import mlflow.pyfunc

# Load model as a generic Python function
model = mlflow.pyfunc.load_model("runs:/<run_id>/model")

# Make predictions
predictions = model.predict(data)
```

Sources:
- [ludwig/contribs/mlflow/model.py:220-253]()
- [ludwig/contribs/mlflow/model.py:256-262]()

## Integration with Hyperparameter Optimization

The `MlflowCallback` provides integration with Ludwig's hyperparameter optimization:

1. `on_hyperopt_init()` creates an experiment for the hyperparameter optimization
2. `on_hyperopt_trial_start()` logs parameters for each trial
3. Each trial is tracked as a separate MLflow run

```mermaid
flowchart TD
    subgraph "Ludwig"
        HyperOpt["Hyperparameter\nOptimization"]
        Trial1["Trial 1"]
        Trial2["Trial 2"]
        TrialN["Trial N"]
    end
    
    subgraph "MlflowCallback"
        Callback["MlflowCallback"]
        HyperoptInit["on_hyperopt_init()"]
        TrialStart["on_hyperopt_trial_start()"]
    end
    
    subgraph "MLflow"
        Experiment["Experiment"]
        Run1["Run 1"]
        Run2["Run 2"]
        RunN["Run N"]
    end
    
    HyperOpt -->|"Initialize"| HyperoptInit
    HyperoptInit -->|"Create/get experiment"| Experiment
    
    HyperOpt -->|"Start trial"| Trial1
    Trial1 -->|"Report params"| TrialStart
    TrialStart -->|"Log params"| Run1
    
    HyperOpt -->|"Start trial"| Trial2
    Trial2 -->|"Report params"| TrialStart
    TrialStart -->|"Log params"| Run2
    
    HyperOpt -->|"Start trial"| TrialN
    TrialN -->|"Report params"| TrialStart
    TrialStart -->|"Log params"| RunN
```

Sources:
- [ludwig/contribs/mlflow/__init__.py:80-94]()
- [ludwig/contribs/mlflow/__init__.py:202-205]()

## Implementation Details

### MlflowCallback Class

The `MlflowCallback` class inherits from Ludwig's `Callback` class and implements various hook methods:

| Method | Purpose |
|--------|---------|
| `on_preprocess_end` | Captures training set metadata |
| `on_hyperopt_init` | Sets up experiment for hyperparameter optimization |
| `on_hyperopt_trial_start` | Logs parameters for each trial |
| `on_train_init` | Initializes an MLflow run |
| `on_train_start` | Logs training configuration |
| `on_train_end` | Finalizes the run and logs artifacts |
| `on_trainer_train_setup` | Sets up background logging if enabled |
| `on_eval_end` | Logs metrics at evaluation points |
| `prepare_ray_tune` | Configures Ray Tune for MLflow integration |

Sources:
- [ludwig/contribs/mlflow/__init__.py:37-216]()

### MLflow Model Flavor

Ludwig implements a custom MLflow model flavor that includes:

1. Model serialization/deserialization
2. PyFunc wrapper for making predictions
3. Schema information for input and output features

The flavor structure includes:
- Ludwig version
- Schema information for input and output features
- Path to the model data

```
MLmodel
└── flavors
    ├── python_function
    │   ├── loader_module: ludwig.contribs.mlflow.model
    │   └── data: model
    └── ludwig
        ├── ludwig_version: x.y.z
        ├── ludwig_schema:
        │   ├── input_features: [...]
        │   └── output_features: [...]
        └── data: model
```

Sources:
- [ludwig/contribs/mlflow/model.py:22-23]()
- [ludwig/contribs/mlflow/model.py:132-145]()
- [ludwig/contribs/mlflow/model.py:256-262]()

## Conclusion

Ludwig's MLflow integration provides comprehensive experiment tracking and model management capabilities. By using the `MlflowCallback`, you can automatically track experiments, log metrics and parameters, save models, and integrate with distributed training and hyperparameter optimization.

For information on other deployment strategies, see [Deployment Strategies](#10.3).

---

# Page: Deployment Strategies

# Deployment Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [docker/README.md](docker/README.md)
- [docker/ludwig-gpu/Dockerfile](docker/ludwig-gpu/Dockerfile)
- [docker/ludwig-ray-gpu/Dockerfile](docker/ludwig-ray-gpu/Dockerfile)
- [docker/ludwig-ray/Dockerfile](docker/ludwig-ray/Dockerfile)
- [docker/ludwig/Dockerfile](docker/ludwig/Dockerfile)
- [ludwig/serve.py](ludwig/serve.py)
- [ludwig/utils/visualization_utils.py](ludwig/utils/visualization_utils.py)
- [ludwig/visualize.py](ludwig/visualize.py)
- [tests/integration_tests/test_server.py](tests/integration_tests/test_server.py)
- [tests/integration_tests/test_visualization.py](tests/integration_tests/test_visualization.py)
- [tests/integration_tests/test_visualization_api.py](tests/integration_tests/test_visualization_api.py)

</details>



## Purpose and Scope

This page documents the strategies and methods available for deploying Ludwig models to production environments. It covers model serving via REST API, Docker-based deployment options, and integration with distributed systems. For information about building and training models, see [Training System](#6.0), and for model visualization after deployment, see [Visualization and Serving](#8.0).

## Model Serving Architecture

Ludwig provides a built-in model serving capability that allows you to deploy trained models as REST API endpoints. The serving architecture leverages FastAPI to create a high-performance API server that can handle both individual and batch predictions.

### Serving Architecture Diagram

```mermaid
graph TD
    subgraph "Model Serving Layer"
        FastAPI[FastAPI Application]
        HealthEndpoint["/: Health Check"]
        PredictEndpoint["/predict: Single Inference"]
        BatchPredictEndpoint["/batch_predict: Batch Inference"]
        Middleware[CORS Middleware]
        
        FastAPI --> HealthEndpoint
        FastAPI --> PredictEndpoint
        FastAPI --> BatchPredictEndpoint
        FastAPI --> Middleware
    end
    
    subgraph "Model Layer"
        LoadedModel["LudwigModel.load()"]
        Predict["model.predict()"]
        
        PredictEndpoint --> |"calls"| Predict
        BatchPredictEndpoint --> |"calls"| Predict
        LoadedModel --> Predict
    end
    
    subgraph "Data Handling"
        FormParser["parse request form data"]
        FileHandler["temporary file management"]
        ImageTensor["convert image to tensor"]
        AudioPath["handle audio file paths"]
        
        PredictEndpoint --> FormParser
        BatchPredictEndpoint --> FormParser
        FormParser --> FileHandler
        FormParser --> ImageTensor
        FormParser --> AudioPath
    end
    
    Client[Client Application] --> FastAPI
    
    DataStore[(Input Data)] --> Client
    Client --> |"receives"| Predictions[(Predictions)]
```

Sources: [ludwig/serve.py:59-127](). [ludwig/serve.py:186-208]().

### Key Server Components

The server is built around the `server()` function in [ludwig/serve.py](). This function takes a loaded Ludwig model and creates a FastAPI application with the following components:

1. **Endpoints**:
   - `/` - Health check endpoint
   - `/predict` - Single prediction endpoint
   - `/batch_predict` - Batch prediction endpoint

2. **Input Conversion**:
   - The `convert_input()` and `convert_batch_input()` functions handle transformation of form data into the format expected by the model
   - Special handling for file-based inputs like images and audio

3. **Error Handling**:
   - Validation to ensure all required input features are present
   - Error responses for missing features or inference failures

4. **CORS Middleware**:
   - Optional CORS middleware configuration for cross-origin requests

Sources: [ludwig/serve.py:59-127](). [ludwig/serve.py:148-183]().

## Running the Model Server

Ludwig provides a simple command-line interface to start the model server. The server can be launched using:

```
ludwig serve --model_path /path/to/model --host 0.0.0.0 --port 8000
```

Behind the scenes, the `run_server()` function in [ludwig/serve.py:186-208]() performs the following:

1. Loads the pre-trained model using `LudwigModel.load()`
2. Creates the FastAPI application using the `server()` function
3. Starts the server using uvicorn with the specified host and port

Sources: [ludwig/serve.py:186-208](). [ludwig/serve.py:211-264]().

## API Request and Response Flow

### Prediction Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server as "FastAPI Server"
    participant ModelLoader as "Model Loader"
    participant Model as "Ludwig Model"
    participant FileHandler as "Temporary File Handler"
    
    Client->>Server: POST /predict with input features
    Server->>Server: Parse form data
    
    alt Contains file inputs (images/audio)
        Server->>FileHandler: Write files to disk
        FileHandler-->>Server: Return file paths
    end
    
    Server->>Server: Validate input features
    
    alt Missing required features
        Server-->>Client: HTTP 400 error response
    end
    
    Server->>Model: Call model.predict()
    Model-->>Server: Return predictions
    
    alt Prediction error
        Server-->>Client: HTTP 500 error response
    end
    
    Server->>FileHandler: Clean up temporary files
    Server-->>Client: Return prediction results (JSON)
```

Sources: [ludwig/serve.py:70-98](). [ludwig/serve.py:148-161]().

### Batch Prediction Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server as "FastAPI Server"
    participant ModelLoader as "Model Loader"
    participant Model as "Ludwig Model"
    participant FileHandler as "Temporary File Handler"
    
    Client->>Server: POST /batch_predict with dataset and files
    Server->>Server: Parse form data
    Server->>Server: Convert to DataFrame
    
    alt Contains file inputs (images/audio)
        Server->>FileHandler: Write files to disk
        FileHandler-->>Server: Return file paths
    end
    
    Server->>Server: Validate input features
    
    alt Missing required features
        Server-->>Client: HTTP 400 error response
    end
    
    Server->>Model: Call model.predict() with DataFrame
    Model-->>Server: Return predictions
    
    alt Prediction error
        Server-->>Client: HTTP 500 error response
    end
    
    Server->>FileHandler: Clean up temporary files
    Server-->>Client: Return batch prediction results (JSON)
```

Sources: [ludwig/serve.py:100-125](). [ludwig/serve.py:165-182]().

## Docker Deployment Options

Ludwig provides several Docker images to facilitate deployment in various environments. These images bundle Ludwig with different configurations to suit different needs.

### Docker Image Variants

```mermaid
graph TD
    subgraph "Docker Images"
        Ludwig["ludwigai/ludwig"]
        LudwigGPU["ludwigai/ludwig-gpu"]
        LudwigRay["ludwigai/ludwig-ray"]
        LudwigRayGPU["ludwigai/ludwig-ray-gpu"]
    end
    
    CPU[("CPU Environment")] --> Ludwig
    GPU[("GPU Environment")] --> LudwigGPU
    DistributedCPU[("Distributed CPU")] --> LudwigRay
    DistributedGPU[("Distributed GPU")] --> LudwigRayGPU
    
    subgraph "Image Features"
        TextFeatures["Text Features"]
        ImageFeatures["Image Features"]
        AudioFeatures["Audio Features"]
        Visualization["Visualization"]
        HPO["Hyperparameter Optimization"]
        DistTraining["Distributed Training"]
        ModelServing["Model Serving"]
    end
    
    Ludwig --> TextFeatures & ImageFeatures & AudioFeatures & Visualization & HPO & ModelServing
    LudwigGPU --> TextFeatures & ImageFeatures & AudioFeatures & Visualization & HPO & ModelServing
    LudwigRay --> TextFeatures & ImageFeatures & AudioFeatures & Visualization & HPO & DistTraining & ModelServing
    LudwigRayGPU --> TextFeatures & ImageFeatures & AudioFeatures & Visualization & HPO & DistTraining & ModelServing
```

Sources: [docker/ludwig/Dockerfile:1-35](). [docker/ludwig-gpu/Dockerfile:1-42](). [docker/ludwig-ray/Dockerfile:1-43](). [docker/ludwig-ray-gpu/Dockerfile:1-57]().

### Docker Image Comparison

| Image | Base Image | CUDA Support | Ray Support | Best For |
|-------|------------|--------------|------------|----------|
| `ludwigai/ludwig` | python:3.8.13-slim | No | No | Basic deployment, CPU-only environments |
| `ludwigai/ludwig-gpu` | pytorch/pytorch:2.0.1-cuda11.7-cudnn8-devel | Yes | No | GPU acceleration for model inference |
| `ludwigai/ludwig-ray` | rayproject/ray:2.3.1-py38 | No | Yes | Distributed training and serving on CPU clusters |
| `ludwigai/ludwig-ray-gpu` | rayproject/ray:2.3.1-py38-cu118 | Yes | Yes | Distributed training and serving on GPU clusters |

Sources: [docker/ludwig/Dockerfile:12-12](). [docker/ludwig-gpu/Dockerfile:12-12](). [docker/ludwig-ray/Dockerfile:12-12](). [docker/ludwig-ray-gpu/Dockerfile:12-12]().

### Docker Deployment Examples

The following example demonstrates how to serve a model using Docker:

```bash
# Set path to directory containing model
MODEL_DIR=/path/to/model/directory

# Run the model server with the basic Ludwig image
docker run -v ${MODEL_DIR}:/model -p 8000:8000 \
  ludwigai/ludwig:master \
  serve --model_path /model --host 0.0.0.0 --port 8000
```

For GPU-enabled serving:

```bash
# Run the model server with the GPU-enabled Ludwig image
docker run --gpus all -v ${MODEL_DIR}:/model -p 8000:8000 \
  ludwigai/ludwig-gpu:master \
  serve --model_path /model --host 0.0.0.0 --port 8000
```

Sources: [docker/README.md:34-111](). [docker/ludwig/Dockerfile:33-35](). [docker/ludwig-gpu/Dockerfile:41-42]().

## Making Requests to the Model Server

Once the model server is running, you can make requests to it using HTTP clients. The following examples demonstrate how to make requests to the server:

### Single Prediction Request

For a single prediction, send a POST request to the `/predict` endpoint with form-encoded data:

```
POST /predict
Content-Type: multipart/form-data

form-data:
  feature1: value1
  feature2: value2
  image_feature: [binary image file]
  audio_feature: [binary audio file]
```

The server responds with a JSON object containing the prediction results:

```json
{
  "output_feature1_predictions": "predicted_value",
  "output_feature1_probability": 0.95,
  "output_feature1_probabilities": [...],
  "output_feature2_predictions": 42.0
}
```

Sources: [ludwig/serve.py:70-98](). [tests/integration_tests/test_server.py:178-189]().

### Batch Prediction Request

For batch predictions, send a POST request to the `/batch_predict` endpoint with a JSON dataset and any required files:

```
POST /batch_predict
Content-Type: multipart/form-data

form-data:
  dataset: {"columns": ["feature1", "feature2"], "data": [["value1", "value2"], ["value3", "value4"]]}
  file1: [binary file]
  file2: [binary file]
```

The server responds with a JSON object containing the batch prediction results in a split format:

```json
{
  "columns": ["output_feature1_predictions", "output_feature1_probability", ...],
  "data": [
    ["predicted_value1", 0.95, ...],
    ["predicted_value2", 0.87, ...]
  ],
  "index": [0, 1]
}
```

Sources: [ludwig/serve.py:100-125](). [tests/integration_tests/test_server.py:192-204]().

## Handling Special Input Types

Ludwig's server can handle various input types, including text, images, and audio files. The server performs appropriate conversions based on the input feature type.

### Image Features

For image inputs, the server:
1. Reads the image bytes from the uploaded file
2. Converts the bytes to a PyTorch tensor using `decode_image`
3. Returns the tensor in the format expected by the model (channels, height, width)

Sources: [ludwig/serve.py:140-146](). [tests/integration_tests/test_server.py:149-163]().

### Audio Features

For audio inputs, the server:
1. Saves the uploaded file to a temporary location on disk
2. Passes the file path to the model for processing
3. Cleans up the temporary files after prediction

Sources: [ludwig/serve.py:130-137](). [tests/integration_tests/test_server.py:264-322]().

## Security Considerations

When deploying Ludwig models to production, consider the following security aspects:

1. **CORS Configuration**: The model server can be configured with CORS middleware to control which domains can access it. This is done using the `allowed_origins` parameter:

```bash
ludwig serve --model_path /path/to/model --allowed_origins https://example.com
```

2. **Input Validation**: The server validates that all required input features are present before processing a request, but you should consider additional validation layers for production deployments.

3. **Resource Management**: The server creates temporary files for handling uploads like audio files. These files are cleaned up after processing, but in high-traffic environments, monitor disk usage.

Sources: [ludwig/serve.py:59-61](). [ludwig/serve.py:243-248]().

## Integration with Cloud Platforms

Ludwig models can be deployed to various cloud platforms using the Docker images provided. Common deployment options include:

1. **Kubernetes**: Deploy using the provided Docker images with appropriate resource configurations for CPU or GPU workloads.

2. **Cloud Run/App Engine/ECS**: For serverless or managed container deployments, use the basic `ludwigai/ludwig` image.

3. **Ray Clusters**: For distributed training and serving, use the Ray-enabled images (`ludwigai/ludwig-ray` or `ludwigai/ludwig-ray-gpu`).

The Docker images include the necessary dependencies for these deployment scenarios, including Kubernetes integration packages.

Sources: [docker/ludwig-ray-gpu/Dockerfile:14-20](). [.github/workflows/docker.yml:1-137]().

## Advanced Deployment Patterns

### Continuous Integration and Deployment

Ludwig includes GitHub Actions workflows for building and publishing Docker images automatically. The workflow in [.github/workflows/docker.yml]() builds and publishes images to Docker Hub when:

1. Changes are pushed to the master branch
2. Tags with version numbers are created
3. Daily scheduled builds

This enables continuous deployment of the latest Ludwig versions to Docker Hub.

Sources: [.github/workflows/docker.yml:3-136]().

### GPU Resource Management

When deploying GPU-enabled models, consider the following:

1. **GPU Selection**: In multi-GPU environments, you can select specific GPUs using the `CUDA_VISIBLE_DEVICES` environment variable.

2. **Memory Constraints**: Ludwig's GPU images include CUDA 11.7/11.8 with PyTorch 2.0.0/2.1.0, which require specific GPU architectures and memory.

3. **Container Resource Limits**: When deploying with Kubernetes or Docker Compose, set appropriate resource limits for GPU memory.

Sources: [docker/ludwig-gpu/Dockerfile:12-37](). [docker/ludwig-ray-gpu/Dockerfile:12-56]().

## Conclusion

Ludwig provides flexible deployment options through its built-in serving capabilities and Docker images. The choice of deployment strategy depends on your specific requirements:

- For simple deployments with CPU inference, use the basic `ludwig serve` command or the `ludwigai/ludwig` Docker image.
- For GPU acceleration, use the `ludwigai/ludwig-gpu` image.
- For distributed training and serving, use the Ray-enabled images: `ludwigai/ludwig-ray` or `ludwigai/ludwig-ray-gpu`.

By following the patterns described in this document, you can effectively deploy Ludwig models to production environments.