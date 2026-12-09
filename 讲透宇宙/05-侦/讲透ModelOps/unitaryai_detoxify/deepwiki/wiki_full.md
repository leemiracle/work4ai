# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples.png](examples.png)

</details>



This document provides a comprehensive introduction to the Detoxify repository, a toxicity classification library built with PyTorch Lightning and Hugging Face Transformers. It covers the system's purpose, architecture, available model variants, and access methods. For detailed API documentation, see [Core Library](#2). For practical usage examples, see [Getting Started](#3). For training custom models, see [Training System](#4).

## Purpose and Scope

Detoxify is a production-ready library designed to detect toxic content in text comments across multiple languages. The system provides pre-trained models based on three Kaggle challenges for toxicity detection, bias mitigation, and multilingual classification. It serves both researchers developing toxicity detection systems and practitioners integrating content moderation into applications.

The library addresses three primary use cases:
- **Basic toxicity detection** using models trained on Wikipedia comments
- **Bias-aware classification** with models optimized to minimize unintended bias
- **Multilingual toxicity detection** supporting seven languages

Sources: [README.md:31-53]()

## System Architecture

### Core System Components

The Detoxify system consists of three main layers: access interfaces, core library, and model infrastructure.

```mermaid
graph TD
    subgraph "Access_Layer" ["Access Layer"]
        PyTorchHub["torch.hub.load()"]
        PythonPackage["from detoxify import Detoxify"]
        CLI["run_prediction.py"]
    end
    
    subgraph "Core_Library" ["Core Library"]
        DetoxifyClass["Detoxify class"]
        ModelLoader["Model loading system"]
    end
    
    subgraph "Model_Infrastructure" ["Model Infrastructure"]
        ModelVariants["Model variants"]
        Checkpoints["Pre-trained checkpoints"]
        HuggingFaceModels["Hugging Face models"]
    end
    
    subgraph "Training_System" ["Training System"]
        TrainScript["train.py"]
        ToxicClassifier["ToxicClassifier"]
        DataLoaders["JigsawData classes"]
        ConfigSystem["JSON configs"]
    end
    
    PyTorchHub --> DetoxifyClass
    PythonPackage --> DetoxifyClass  
    CLI --> DetoxifyClass
    
    DetoxifyClass --> ModelLoader
    ModelLoader --> ModelVariants
    ModelVariants --> Checkpoints
    ModelVariants --> HuggingFaceModels
    
    TrainScript --> ToxicClassifier
    ToxicClassifier --> DataLoaders
    ConfigSystem --> TrainScript
    ToxicClassifier --> Checkpoints
```

Sources: [README.md:88-109](), [README.md:199-226](), [README.md:229-245]()

### Model Variants and Training Datasets

The system provides five specialized model variants, each targeting specific toxicity detection challenges:

```mermaid
graph TD
    subgraph "Kaggle_Challenges" ["Kaggle Challenges"]
        Challenge2018["2018: Toxic Comment Classification"]
        Challenge2019["2019: Unintended Bias"]  
        Challenge2020["2020: Multilingual"]
    end
    
    subgraph "Model_Variants" ["Model Variants"]
        OriginalModel["original (bert-base-uncased)"]
        UnbiasedModel["unbiased (roberta-base)"]
        MultilingualModel["multilingual (xlm-roberta-base)"]
        OriginalSmallModel["original-small (albert-base-v2)"]
        UnbiasedSmallModel["unbiased-small (albert-base-v2)"]
    end
    
    subgraph "Data_Sources" ["Data Sources"]
        WikipediaComments["Wikipedia Comments"]
        CivilComments["Civil Comments"]
        TranslatedData["Translated Comments"]
    end
    
    Challenge2018 --> OriginalModel
    Challenge2019 --> UnbiasedModel
    Challenge2020 --> MultilingualModel
    
    OriginalModel --> OriginalSmallModel
    UnbiasedModel --> UnbiasedSmallModel
    
    WikipediaComments --> OriginalModel
    CivilComments --> UnbiasedModel
    WikipediaComments --> MultilingualModel
    CivilComments --> MultilingualModel
    TranslatedData --> MultilingualModel
```

Sources: [README.md:45-49](), [README.md:192-196]()

## Model Performance and Characteristics

| Model | Base Architecture | Training Dataset | Kaggle Score | Detoxify Score | Output Classes |
|-------|------------------|------------------|--------------|----------------|----------------|
| `original` | bert-base-uncased | Wikipedia Comments | 98.86% | 98.64% | 6 toxicity classes |
| `unbiased` | roberta-base | Civil Comments | 94.73% | 93.74% | 7 classes + bias metrics |
| `multilingual` | xlm-roberta-base | Wikipedia + Civil + Translated | 95.36% | 92.11% | 7 languages supported |
| `original-small` | albert-base-v2 | Wikipedia Comments | 98.86% | 98.28% | 6 toxicity classes |
| `unbiased-small` | albert-base-v2 | Civil Comments | 94.73% | 93.36% | 7 classes + bias metrics |

### Toxicity Classification Labels

The models classify text across different toxicity dimensions:

**Basic Toxicity Labels** (original, original-small):
- `toxic`, `severe_toxic`, `obscene`, `threat`, `insult`, `identity_attack`

**Extended Toxicity Labels** (unbiased, unbiased-small, multilingual):  
- `toxicity`, `severe_toxicity`, `obscene`, `threat`, `insult`, `identity_attack`, `sexual_explicit`

**Identity Bias Labels** (unbiased, unbiased-small):
- `male`, `female`, `homosexual_gay_or_lesbian`, `christian`, `jewish`, `muslim`, `black`, `white`, `psychiatric_or_mental_illness`

Sources: [README.md:45-49](), [README.md:122-156]()

## Access Methods

### PyTorch Hub Integration

Models can be loaded directly through PyTorch Hub using standardized model names:

```python
model = torch.hub.load('unitaryai/detoxify', 'toxic_bert')
model = torch.hub.load('unitaryai/detoxify', 'unbiased_toxic_roberta') 
model = torch.hub.load('unitaryai/detoxify', 'multilingual_toxic_xlm_r')
```

### Python Package Interface

The primary interface is the `Detoxify` class which handles model loading and prediction:

```python
from detoxify import Detoxify

# Single model instantiation
results = Detoxify('original').predict('example text')
results = Detoxify('unbiased').predict(['text1', 'text2'])

# Device specification
model = Detoxify('original', device='cuda')
```

### Command Line Interface

The `run_prediction.py` script provides command-line access for batch processing:

```bash
python run_prediction.py --input 'example' --model_name original
python run_prediction.py --input test_set.txt --model_name original --save_to results.csv
```

Sources: [README.md:219-225](), [README.md:88-109](), [README.md:199-217]()

## Training Infrastructure

The training system supports custom model development through a comprehensive pipeline:

```mermaid
graph TD
    subgraph "Data_Pipeline" ["Data Pipeline"]
        KaggleAPI["Kaggle API"]
        PreprocessingUtils["preprocessing_utils.py"] 
        JigsawDataOriginal["JigsawDataOriginal"]
        JigsawDataBias["JigsawDataBias"]
        JigsawDataMultilingual["JigsawDataMultilingual"]
    end
    
    subgraph "Training_Core" ["Training Core"]
        TrainScript["train.py"]
        ToxicClassifier["ToxicClassifier"]
        PyTorchLightning["PyTorch Lightning"]
    end
    
    subgraph "Configuration" ["Configuration"]
        BERTConfig["Toxic_comment_classification_BERT.json"]
        RoBERTaConfig["Unintended_bias_toxic_comment_classification_RoBERTa_combined.json"]
        XLMRConfig["Multilingual_toxic_comment_classification_XLMR.json"]
    end
    
    subgraph "Evaluation" ["Evaluation"]
        EvaluateScript["evaluate.py"]
        BiasMetrics["compute_bias_metric.py"]
        TensorBoard["TensorBoard monitoring"]
    end
    
    KaggleAPI --> PreprocessingUtils
    PreprocessingUtils --> JigsawDataOriginal
    PreprocessingUtils --> JigsawDataBias
    PreprocessingUtils --> JigsawDataMultilingual
    
    JigsawDataOriginal --> ToxicClassifier
    JigsawDataBias --> ToxicClassifier
    JigsawDataMultilingual --> ToxicClassifier
    
    BERTConfig --> TrainScript
    RoBERTaConfig --> TrainScript
    XLMRConfig --> TrainScript
    
    TrainScript --> ToxicClassifier
    ToxicClassifier --> PyTorchLightning
    PyTorchLightning --> TensorBoard
    
    ToxicClassifier --> EvaluateScript
    EvaluateScript --> BiasMetrics
```

Sources: [README.md:248-307](), [README.md:316-347]()

## Multilingual Support

The `multilingual` model supports toxicity detection across seven languages with varying performance characteristics:

| Language | Subgroup Size | AUC Score |
|----------|---------------|-----------|
| Turkish (🇹🇷) | 14,000 | 97.19% |
| Spanish (🇪🇸) | 8,438 | 92.74% |
| Portuguese (🇵🇹) | 11,012 | 91.00% |
| Russian (🇷🇺) | 10,948 | 89.81% |
| French (🇫🇷) | 10,920 | 89.61% |
| Italian (🇮🇹) | 8,494 | 89.18% |

Sources: [README.md:54-63]()

## Ethical Considerations and Limitations

The system includes important considerations for responsible deployment:

### Known Limitations
- **Contextual bias**: Words associated with profanity may be classified as toxic regardless of intent (humor, self-deprecation)
- **Minority group bias**: Potential bias toward vulnerable minority groups due to training data characteristics
- **Language constraints**: Multilingual model should only be used on supported languages

### Intended Use
- Research purposes and academic studies
- Fine-tuning on carefully constructed datasets reflecting real-world demographics
- Assisting content moderators in flagging harmful content more efficiently

### Risk Mitigation Resources
The repository references academic research on bias in toxicity detection systems to inform responsible usage.

Sources: [README.md:65-75]()

---

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detoxify/detoxify.py](detoxify/detoxify.py)

</details>



This document covers the core implementation of the Detoxify library, focusing on the primary API classes, model loading infrastructure, and internal architecture. The core library provides the foundational components that enable toxicity classification through pre-trained transformer models.

For detailed API usage patterns and method signatures, see [Detoxify Class API](#2.1). For information about model caching and device management, see [Model Loading and Management](#2.2).

## Core Architecture Overview

The Detoxify core library is built around a central `Detoxify` class that provides a unified interface to multiple pre-trained toxicity classification models. The architecture follows a modular design where model loading, tokenization, and prediction are handled by separate but coordinated components.

### Primary Components and Data Flow

```mermaid
graph TD
    subgraph "External Interface"
        API["Detoxify.__init__()"]
        PREDICT["Detoxify.predict()"]
        HUB_FUNCS["toxic_bert(), unbiased_toxic_roberta(), etc."]
    end
    
    subgraph "Core Loading Infrastructure"
        LOAD_CHECKPOINT["load_checkpoint()"]
        GET_MODEL["get_model_and_tokenizer()"]
        URLS["MODEL_URLS dict"]
    end
    
    subgraph "HuggingFace Integration"
        TRANSFORMERS["transformers.AutoModel"]
        TOKENIZER["transformers.AutoTokenizer"]
        CONFIG["transformers.AutoConfig"]
    end
    
    subgraph "PyTorch Infrastructure"
        TORCH_HUB["torch.hub.load_state_dict_from_url()"]
        TORCH_LOAD["torch.load()"]
        DEVICE["torch.device"]
    end
    
    API --> LOAD_CHECKPOINT
    HUB_FUNCS --> LOAD_CHECKPOINT
    PREDICT --> TOKENIZER
    PREDICT --> TRANSFORMERS
    
    LOAD_CHECKPOINT --> URLS
    LOAD_CHECKPOINT --> TORCH_HUB
    LOAD_CHECKPOINT --> TORCH_LOAD
    LOAD_CHECKPOINT --> GET_MODEL
    
    GET_MODEL --> TRANSFORMERS
    GET_MODEL --> TOKENIZER
    GET_MODEL --> CONFIG
    
    TRANSFORMERS --> DEVICE
    
    style API fill:#e1f5fe
    style LOAD_CHECKPOINT fill:#f3e5f5
    style GET_MODEL fill:#fff3e0
```

The core library orchestrates the loading of pre-trained models from remote URLs or local checkpoints, instantiates the appropriate HuggingFace transformer components, and provides a consistent prediction interface regardless of the underlying model architecture.

Sources: [detoxify/detoxify.py:1-147]()

## Model Registry and URL Management

The library maintains a centralized registry of available models through the `MODEL_URLS` dictionary, which maps model type identifiers to their corresponding checkpoint URLs. This registry serves as the single source of truth for model availability and versioning.

### Model Registry Structure

| Model Type | Architecture | URL Path | Version |
|------------|-------------|----------|---------|
| `original` | BERT | `v0.1-alpha/toxic_original-c1212f89.ckpt` | v0.1-alpha |
| `unbiased` | RoBERTa | `v0.3-alpha/toxic_debiased-c7548aa0.ckpt` | v0.3-alpha |
| `multilingual` | XLM-R | `v0.4-alpha/multilingual_debiased-0b549669.ckpt` | v0.4-alpha |
| `original-small` | ALBERT | `v0.1.2/original-albert-0e1d6498.ckpt` | v0.1.2 |
| `unbiased-small` | ALBERT | `v0.1.2/unbiased-albert-c8519128.ckpt` | v0.1.2 |

The registry uses a consistent URL structure based on GitHub releases, with each model checkpoint identified by a unique hash suffix for integrity verification.

Sources: [detoxify/detoxify.py:5-12]()

## Checkpoint Loading System

The checkpoint loading system is implemented through the `load_checkpoint()` function, which handles both remote model downloads and local checkpoint loading. The system supports multiple loading modes and performs automatic model configuration extraction.

### Checkpoint Loading Flow

```mermaid
graph TD
    subgraph "Input Sources"
        MODEL_TYPE["model_type parameter"]
        CHECKPOINT_PATH["checkpoint parameter"]
        DEVICE_SPEC["device parameter"]
    end
    
    subgraph "load_checkpoint() Logic"
        CHECK_SOURCE{"checkpoint == None?"}
        REMOTE_LOAD["torch.hub.load_state_dict_from_url()"]
        LOCAL_LOAD["torch.load()"]
        VALIDATE["Validate config and state_dict keys"]
    end
    
    subgraph "Configuration Processing"
        EXTRACT_CLASSES["Extract class_names from config"]
        STANDARDIZE["Standardize class name mappings"]
        ARCH_CONFIG["Extract arch.args configuration"]
    end
    
    subgraph "Model Instantiation"
        GET_MODEL_TOK["get_model_and_tokenizer()"]
        RETURN_TUPLE["Return (model, tokenizer, class_names)"]
    end
    
    MODEL_TYPE --> CHECK_SOURCE
    CHECKPOINT_PATH --> CHECK_SOURCE
    
    CHECK_SOURCE -->|Yes| REMOTE_LOAD
    CHECK_SOURCE -->|No| LOCAL_LOAD
    
    REMOTE_LOAD --> VALIDATE
    LOCAL_LOAD --> VALIDATE
    
    VALIDATE --> EXTRACT_CLASSES
    EXTRACT_CLASSES --> STANDARDIZE
    STANDARDIZE --> ARCH_CONFIG
    
    ARCH_CONFIG --> GET_MODEL_TOK
    GET_MODEL_TOK --> RETURN_TUPLE
    
    DEVICE_SPEC --> GET_MODEL_TOK
```

The loading system performs automatic class name standardization to ensure consistency across different model versions. For example, `toxic` becomes `toxicity`, and `identity_hate` becomes `identity_attack`.

Sources: [detoxify/detoxify.py:38-63]()

## Transformer Integration

The core library integrates with HuggingFace Transformers through the `get_model_and_tokenizer()` function, which dynamically instantiates the appropriate model and tokenizer classes based on configuration parameters.

### Dynamic Component Instantiation

The system uses Python's `getattr()` function to dynamically load transformer classes:

```mermaid
graph TD
    subgraph "Configuration Input"
        MODEL_TYPE["model_type (e.g. 'bert-base-uncased')"]
        MODEL_NAME["model_name (e.g. 'AutoModelForSequenceClassification')"]
        TOKENIZER_NAME["tokenizer_name (e.g. 'AutoTokenizer')"]
        NUM_CLASSES["num_classes (from checkpoint config)"]
        STATE_DICT["state_dict (model weights)"]
    end
    
    subgraph "Dynamic Class Loading"
        GET_MODEL_CLASS["getattr(transformers, model_name)"]
        GET_TOK_CLASS["getattr(transformers, tokenizer_name)"]
    end
    
    subgraph "Component Creation"
        CREATE_CONFIG["model_class.config_class.from_pretrained()"]
        CREATE_MODEL["model_class.from_pretrained()"]
        CREATE_TOKENIZER["tokenizer_class.from_pretrained()"]
    end
    
    subgraph "Output"
        RETURN_COMPONENTS["Return (model, tokenizer)"]
    end
    
    MODEL_NAME --> GET_MODEL_CLASS
    TOKENIZER_NAME --> GET_TOK_CLASS
    
    GET_MODEL_CLASS --> CREATE_CONFIG
    MODEL_TYPE --> CREATE_CONFIG
    NUM_CLASSES --> CREATE_CONFIG
    
    CREATE_CONFIG --> CREATE_MODEL
    STATE_DICT --> CREATE_MODEL
    
    MODEL_TYPE --> CREATE_TOKENIZER
    
    CREATE_MODEL --> RETURN_COMPONENTS
    CREATE_TOKENIZER --> RETURN_COMPONENTS
```

This approach allows the library to support different transformer architectures (BERT, RoBERTa, XLM-R, ALBERT) without hardcoding specific model classes.

Sources: [detoxify/detoxify.py:17-35]()

## Main Detoxify Class

The `Detoxify` class serves as the primary interface to the toxicity classification system. It encapsulates model loading, device management, and prediction logic in a single, easy-to-use API.

### Class Architecture

The class follows a simple initialization and prediction pattern:

- **Initialization**: Loads the specified model, tokenizer, and class names, then moves the model to the target device
- **Prediction**: Tokenizes input text, runs forward pass, applies sigmoid activation, and returns structured results

The prediction method uses `@torch.no_grad()` decorator to disable gradient computation for efficiency and applies sigmoid activation to convert raw logits to probability scores.

Sources: [detoxify/detoxify.py:74-126]()

## Function-based API

The library provides convenience functions that serve as entry points for PyTorch Hub integration and direct model loading. These functions follow a consistent naming pattern and delegate to the core `load_model()` function.

### Available Model Functions

- `toxic_bert()` → loads `original` model
- `toxic_albert()` → loads `original-small` model  
- `unbiased_toxic_roberta()` → loads `unbiased` model
- `unbiased_albert()` → loads `unbiased-small` model
- `multilingual_toxic_xlm_r()` → loads `multilingual` model

Each function returns a raw model object without the tokenizer or class name metadata, making them suitable for scenarios where only the model weights are needed.

Sources: [detoxify/detoxify.py:129-146]()

---

# Page: Detoxify Class API

# Detoxify Class API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [detoxify/detoxify.py](detoxify/detoxify.py)
- [examples.png](examples.png)

</details>



This document provides comprehensive documentation for the main `Detoxify` class, which serves as the primary interface for toxicity classification in the Detoxify library. The `Detoxify` class encapsulates model loading, device management, and prediction functionality for all supported model variants.

For information about the available model variants and their characteristics, see [Available Models](#3.3). For PyTorch Hub integration details, see [PyTorch Hub Integration](#6.1). For basic usage examples, see [Basic Usage Examples](#3.2).

## Class Overview

The `Detoxify` class is the central API component that provides a unified interface for loading and using pre-trained toxicity classification models. It handles automatic model downloading, checkpoint loading, device placement, and text prediction.

### Class Architecture

```mermaid
classDiagram
    class Detoxify {
        -model: transformers model
        -tokenizer: transformers tokenizer  
        -class_names: list
        -device: str or torch.device
        +__init__(model_type, checkpoint, device, huggingface_config_path)
        +predict(text) dict
    }
    
    class "load_checkpoint" {
        +load_checkpoint(model_type, checkpoint, device, huggingface_config_path)
    }
    
    class "get_model_and_tokenizer" {
        +get_model_and_tokenizer(model_type, model_name, tokenizer_name, num_classes, state_dict, huggingface_config_path)
    }
    
    Detoxify --> "load_checkpoint" : uses
    "load_checkpoint" --> "get_model_and_tokenizer" : uses
    
    note for Detoxify "Main user-facing API class"
    note for "load_checkpoint" "Handles model loading and class name standardization"  
    note for "get_model_and_tokenizer" "Creates transformer model and tokenizer instances"
```

Sources: [detoxify/detoxify.py:74-127]()

## Initialization

### Constructor Parameters

The `Detoxify` class constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_type` | `str` | `"original"` | Model variant to load |
| `checkpoint` | `str` | `None` | Path to custom checkpoint file |
| `device` | `str` or `torch.device` | `"cpu"` | Target device for model placement |
| `huggingface_config_path` | `str` | `None` | Path to offline HuggingFace config files |

### Supported Model Types

The `MODEL_URLS` constant defines the available pre-trained models:

```mermaid
graph TD
    subgraph "MODEL_URLS Configuration"
        original["original<br/>toxic_original-c1212f89.ckpt"]
        unbiased["unbiased<br/>toxic_debiased-c7548aa0.ckpt"]
        multilingual["multilingual<br/>multilingual_debiased-0b549669.ckpt"]
        original_small["original-small<br/>original-albert-0e1d6498.ckpt"]
        unbiased_small["unbiased-small<br/>unbiased-albert-c8519128.ckpt"]
    end
    
    subgraph "Download Base URL"
        base_url["https://github.com/unitaryai/detoxify/releases/download/"]
    end
    
    base_url --> original
    base_url --> unbiased  
    base_url --> multilingual
    base_url --> original_small
    base_url --> unbiased_small
```

Sources: [detoxify/detoxify.py:5-12]()

### Initialization Process

```mermaid
sequenceDiagram
    participant User
    participant Detoxify
    participant "load_checkpoint"
    participant "torch.hub"
    participant "get_model_and_tokenizer"
    
    User->>Detoxify: __init__(model_type, device, ...)
    Detoxify->>+"load_checkpoint": load_checkpoint(model_type, device, ...)
    
    alt checkpoint is None
        "load_checkpoint"->>+"torch.hub": load_state_dict_from_url(MODEL_URLS[model_type])
        "torch.hub"-->>-"load_checkpoint": loaded checkpoint
    else checkpoint provided
        "load_checkpoint"->>+"load_checkpoint": torch.load(checkpoint)
        "load_checkpoint"-->>-"load_checkpoint": loaded checkpoint
    end
    
    "load_checkpoint"->>"load_checkpoint": standardize class names
    "load_checkpoint"->>+"get_model_and_tokenizer": create model and tokenizer
    "get_model_and_tokenizer"-->>-"load_checkpoint": model, tokenizer
    "load_checkpoint"-->>-Detoxify: model, tokenizer, class_names
    
    Detoxify->>Detoxify: model.to(device)
```

Sources: [detoxify/detoxify.py:102-111](), [detoxify/detoxify.py:38-63]()

## Prediction Interface

### `predict` Method

The `predict` method is the primary interface for toxicity classification. It accepts either a single string or a list of strings and returns probability scores for each toxicity class.

#### Method Signature
```python
@torch.no_grad()
def predict(self, text) -> dict
```

#### Input Handling
- **Single text**: `str` - Returns scalar scores for each class
- **Multiple texts**: `List[str]` - Returns list of scores for each class

#### Output Format
The method returns a dictionary where keys are class names and values are probability scores:

```python
{
    "toxicity": 0.0234,
    "severe_toxicity": 0.0012,
    "obscene": 0.0089,
    "threat": 0.0005,
    "insult": 0.0156,
    "identity_attack": 0.0023
}
```

### Prediction Workflow

```mermaid
flowchart TD
    A["predict(text)"] --> B["model.eval()"]
    B --> C["tokenizer(text, return_tensors='pt', truncation=True, padding=True)"]
    C --> D["inputs.to(model.device)"]
    D --> E["model(**inputs)[0]"]
    E --> F["torch.sigmoid(out).cpu()"]
    F --> G["Build results dictionary"]
    G --> H["Return results"]
    
    subgraph "Tensor Processing"
        E --> E1["Raw logits"]
        F --> F1["Sigmoid probabilities"]
        G --> G1["scores[:, i].squeeze().tolist()"]
    end
```

Sources: [detoxify/detoxify.py:113-126]()

## Model Loading Functions

### Checkpoint Loading

The `load_checkpoint` function handles the core model loading logic:

#### Parameters
- `model_type`: Model variant identifier
- `checkpoint`: Optional custom checkpoint path  
- `device`: Target device for model placement
- `huggingface_config_path`: Optional offline config path

#### Class Name Standardization
The function standardizes class names across different model variants:

```python
change_names = {
    "toxic": "toxicity",
    "identity_hate": "identity_attack", 
    "severe_toxic": "severe_toxicity",
}
```

Sources: [detoxify/detoxify.py:38-63](), [detoxify/detoxify.py:51-56]()

### Model and Tokenizer Creation

The `get_model_and_tokenizer` function creates transformer model and tokenizer instances:

#### Process
1. Retrieves model class from `transformers` library using `getattr`
2. Creates configuration with specified number of classes
3. Instantiates model from state dictionary
4. Creates corresponding tokenizer

Sources: [detoxify/detoxify.py:17-35]()

## PyTorch Hub Integration Functions

The module provides standalone functions for PyTorch Hub integration:

| Function | Model Type | Description |
|----------|------------|-------------|
| `toxic_bert()` | `original` | BERT-based original model |
| `toxic_albert()` | `original-small` | ALBERT-based lightweight original |
| `unbiased_toxic_roberta()` | `unbiased` | RoBERTa-based unbiased model |
| `unbiased_albert()` | `unbiased-small` | ALBERT-based lightweight unbiased |
| `multilingual_toxic_xlm_r()` | `multilingual` | XLM-RoBERTa multilingual model |

Each function calls `load_model()` with the appropriate model type parameter.

Sources: [detoxify/detoxify.py:129-146]()

## Device Management

The class supports flexible device placement:

- **Default**: CPU (`"cpu"`)
- **GPU**: CUDA devices (`"cuda"`, `"cuda:0"`, etc.)
- **torch.device**: Any valid `torch.device` object

Device placement occurs during initialization and affects both model and input tensor placement during prediction.

Sources: [detoxify/detoxify.py:95-96](), [detoxify/detoxify.py:110-111](), [detoxify/detoxify.py:116]()

## Error Handling

The checkpoint loading function includes validation for custom checkpoints:

```python
if "config" not in loaded or "state_dict" not in loaded:
    raise ValueError(
        "Checkpoint needs to contain the config it was trained \
            with as well as the state dict"
    )
```

This ensures that custom checkpoints contain the required configuration and model weights.

Sources: [detoxify/detoxify.py:44-48]()

---

# Page: Model Loading and Management

# Model Loading and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detoxify/detoxify.py](detoxify/detoxify.py)

</details>



This document explains how the Detoxify library internally loads, caches, and manages pre-trained models. It covers the checkpoint loading process, model instantiation, device placement, and caching mechanisms used by the core `Detoxify` class.

For information about the public API and usage patterns, see [Detoxify Class API](#2.1). For details about the available model variants and their characteristics, see [Available Models](#3.3).

## Model Repository and URLs

The Detoxify library maintains a centralized registry of pre-trained models hosted on GitHub releases. Each model variant has a specific download URL and checkpoint file.

| Model Type | Architecture | Checkpoint File | Release Version |
|------------|-------------|-----------------|-----------------|
| `original` | BERT | `toxic_original-c1212f89.ckpt` | v0.1-alpha |
| `unbiased` | RoBERTa | `toxic_debiased-c7548aa0.ckpt` | v0.3-alpha |
| `multilingual` | XLM-RoBERTa | `multilingual_debiased-0b549669.ckpt` | v0.4-alpha |
| `original-small` | ALBERT | `original-albert-0e1d6498.ckpt` | v0.1.2 |
| `unbiased-small` | ALBERT | `unbiased-albert-c8519128.ckpt` | v0.1.2 |

The model URLs are constructed using a base download URL pattern pointing to GitHub releases: [detoxify/detoxify.py:5-12]()

```
DOWNLOAD_URL = "https://github.com/unitaryai/detoxify/releases/download/"
MODEL_URLS = {
    "original": DOWNLOAD_URL + "v0.1-alpha/toxic_original-c1212f89.ckpt",
    "unbiased": DOWNLOAD_URL + "v0.3-alpha/toxic_debiased-c7548aa0.ckpt",
    # ... additional model URLs
}
```

**Sources:** [detoxify/detoxify.py:5-12]()

## Checkpoint Loading Process

The model loading process follows a multi-stage pipeline that handles both remote downloads and local checkpoint files.

### Model Loading Flow

```mermaid
graph TD
    A["load_checkpoint()"] --> B{"checkpoint provided?"}
    B -->|No| C["Use MODEL_URLS[model_type]"]
    B -->|Yes| D["Load from local path"]
    
    C --> E["torch.hub.load_state_dict_from_url()"]
    D --> F["torch.load()"]
    
    E --> G["loaded checkpoint dict"]
    F --> G
    
    G --> H["Validate checkpoint structure"]
    H --> I["Extract config and state_dict"]
    I --> J["Standardize class names"]
    J --> K["get_model_and_tokenizer()"]
    
    K --> L["Return model, tokenizer, class_names"]
    
    subgraph "Checkpoint Validation"
        H --> M{"Has 'config' and 'state_dict'?"}
        M -->|No| N["Raise ValueError"]
        M -->|Yes| I
    end
    
    subgraph "Class Name Standardization"
        J --> O["toxic -> toxicity"]
        J --> P["identity_hate -> identity_attack"] 
        J --> Q["severe_toxic -> severe_toxicity"]
    end
```

The `load_checkpoint` function serves as the primary entry point for model loading: [detoxify/detoxify.py:38-63]()

Key validation steps include:
- Ensuring checkpoint contains both `config` and `state_dict` keys
- Standardizing class names across different model versions
- Extracting architecture configuration for model instantiation

**Sources:** [detoxify/detoxify.py:38-63]()

### Checkpoint Structure

Each checkpoint file contains a structured dictionary with the following components:

```mermaid
graph LR
    A["Checkpoint File"] --> B["config"]
    A --> C["state_dict"]
    
    B --> D["dataset.args.classes"]
    B --> E["arch.args"]
    
    E --> F["model_type"]
    E --> G["model_name"] 
    E --> H["tokenizer_name"]
    E --> I["num_classes"]
    
    C --> J["PyTorch model weights"]
    
    D --> K["Class name list"]
    K --> L["Name standardization"]
    L --> M["toxicity, severe_toxicity, etc."]
```

The configuration section contains architecture parameters used for model instantiation, while the state dictionary holds the actual trained weights.

**Sources:** [detoxify/detoxify.py:49-61]()

## Model and Tokenizer Instantiation

The `get_model_and_tokenizer` function handles the creation of Transformers model and tokenizer objects from checkpoint configuration.

### Instantiation Process

```mermaid
graph TD
    A["get_model_and_tokenizer()"] --> B["Extract model_class from transformers"]
    B --> C["Create config with num_labels"]
    C --> D["model_class.from_pretrained()"]
    D --> E["Create tokenizer from transformers"]
    
    B --> F["getattr(transformers, model_name)"]
    C --> G["config_class.from_pretrained(model_type)"]
    E --> H["getattr(transformers, tokenizer_name)"]
    
    subgraph "Model Creation Parameters"
        D --> I["pretrained_model_name_or_path=None"]
        D --> J["config or huggingface_config_path"]
        D --> K["state_dict from checkpoint"]
        D --> L["local_files_only flag"]
    end
    
    subgraph "Tokenizer Creation Parameters"
        H --> M["huggingface_config_path or model_type"]
        H --> N["local_files_only flag"]
    end
```

The function dynamically resolves model and tokenizer classes from the Transformers library using `getattr`: [detoxify/detoxify.py:20-21]()

**Sources:** [detoxify/detoxify.py:17-35]()

## Device Management

The Detoxify class handles device placement for both model loading and inference operations.

### Device Placement Strategy

```mermaid
graph TD
    A["Detoxify.__init__()"] --> B["load_checkpoint(device=device)"]
    B --> C["torch.hub.load_state_dict_from_url(map_location=device)"]
    C --> D["Model instantiation"]
    D --> E["self.model.to(self.device)"]
    
    F["predict()"] --> G["tokenizer(text, return_tensors='pt')"]
    G --> H["inputs.to(self.model.device)"]
    H --> I["model(**inputs)"]
    I --> J["scores.cpu()"]
    
    subgraph "Device Configuration"
        K["device parameter"] --> L["str or torch.device"]
        L --> M["Defaults to 'cpu'"]
        L --> N["Supports GPU: 'cuda'"]
    end
```

Device management occurs at multiple stages:
1. **Loading**: Checkpoint weights are mapped to target device during download
2. **Initialization**: Model is moved to specified device after instantiation
3. **Inference**: Input tensors are moved to model device, outputs returned to CPU

**Sources:** [detoxify/detoxify.py:102-111](), [detoxify/detoxify.py:116-118]()

## Caching and Storage

The library leverages PyTorch Hub's caching mechanism for efficient model storage and retrieval.

### Caching Architecture

```mermaid
graph TD
    A["torch.hub.load_state_dict_from_url()"] --> B["Check local hub cache"]
    B --> C{"Cache hit?"}
    C -->|Yes| D["Load from cache"]
    C -->|No| E["Download from MODEL_URLS"]
    E --> F["Save to hub cache"]
    F --> G["Load checkpoint"]
    D --> G
    
    subgraph "Cache Location"
        H["~/.cache/torch/hub/checkpoints/"]
        I["checkpoint filename with hash"]
    end
    
    subgraph "Cache Benefits"
        J["Avoid repeated downloads"]
        K["Faster subsequent loads"]
        L["Automatic hash verification"]
    end
```

The caching system provides:
- **Automatic downloading**: Models are fetched from GitHub releases on first use
- **Hash verification**: Checkpoint filenames include content hashes for integrity
- **Persistent storage**: Models remain cached between Python sessions

**Sources:** [detoxify/detoxify.py:41]()

## Offline Loading Support

The library supports offline model loading through the `huggingface_config_path` parameter for environments without internet access.

### Offline Loading Flow

```mermaid
graph TD
    A["huggingface_config_path provided"] --> B["Set local_files_only=True"]
    B --> C["Load config from local path"]
    B --> D["Load tokenizer from local path"]
    
    E["Standard loading"] --> F["Download from Hugging Face Hub"]
    E --> G["Use model_type for config/tokenizer"]
    
    subgraph "Offline Requirements"
        H["Local config.json"]
        I["Local tokenizer files"]
        J["Pre-downloaded checkpoint"]
    end
    
    subgraph "Online Fallback"
        K["model_type parameter"]
        L["Hugging Face Hub download"]
        M["Internet connectivity required"]
    end
```

When `huggingface_config_path` is specified:
- Model configuration is loaded from local files instead of downloading
- Tokenizer files are loaded locally with `local_files_only=True`
- Checkpoint files still need to be provided separately via the `checkpoint` parameter

**Sources:** [detoxify/detoxify.py:24-33]()

## Convenience Functions

The library provides individual loading functions for each model variant, primarily used by PyTorch Hub integration.

### Model Loading Functions

```mermaid
graph TD
    A["PyTorch Hub Entry Points"] --> B["toxic_bert()"]
    A --> C["toxic_albert()"]
    A --> D["unbiased_toxic_roberta()"]
    A --> E["unbiased_albert()"]
    A --> F["multilingual_toxic_xlm_r()"]
    
    B --> G["load_model('original')"]
    C --> H["load_model('original-small')"]
    D --> I["load_model('unbiased')"]
    E --> J["load_model('unbiased-small')"]
    F --> K["load_model('multilingual')"]
    
    G --> L["load_checkpoint()"]
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["Return model only"]
```

These functions provide direct model access without tokenizer and class names, used primarily for PyTorch Hub's model loading interface: [detoxify/detoxify.py:129-147]()

**Sources:** [detoxify/detoxify.py:66-71](), [detoxify/detoxify.py:129-147]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples.png](examples.png)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a practical introduction to using Detoxify for toxicity classification. It covers the essential steps to install, configure, and begin using the library for detecting toxic content in text. This page focuses on the high-level workflow and core concepts, with detailed implementation guidance available in the specialized subpages.

For installation procedures and dependency management, see [Installation and Setup](#3.1). For comprehensive code examples and usage patterns, see [Basic Usage Examples](#3.2). For detailed information about model characteristics and selection criteria, see [Available Models](#3.3).

## Quick Start Overview

Detoxify provides a streamlined path from installation to production use through three primary access methods. The following diagram illustrates the typical user journey and the corresponding code entities involved:

**User Journey: From Installation to Prediction**

```mermaid
graph TD
    Install["pip install detoxify"] --> ImportChoice{"Choose Access Method"}
    
    ImportChoice -->|"Python Import"| PyImport["from detoxify import Detoxify"]
    ImportChoice -->|"PyTorch Hub"| HubLoad["torch.hub.load('unitaryai/detoxify', model_name)"]
    ImportChoice -->|"Command Line"| CLI["python run_prediction.py"]
    
    PyImport --> CreateModel["model = Detoxify('original')"]
    HubLoad --> HubModel["model = loaded_model"]
    CLI --> CLIArgs["--input text --model_name original"]
    
    CreateModel --> Predict["results = model.predict(text)"]
    HubModel --> Predict
    CLIArgs --> CLIPrediction["Command line output"]
    
    Predict --> Results["Dictionary with toxicity scores"]
    CLIPrediction --> Results
    
    style Install fill:#f9f9f9
    style Results fill:#f9f9f9
```

Sources: [README.md:82-109](), [README.md:199-217](), [README.md:229-245]()

## Access Methods and Code Entities

Detoxify supports three distinct access patterns, each mapping to specific code implementations. The system architecture ensures all methods converge on the same core prediction engine:

**Access Methods to Core Components**

```mermaid
graph TD
    subgraph "User Interfaces"
        PythonAPI["Python API Import"]
        TorchHub["torch.hub.load()"]
        CommandLine["run_prediction.py"]
    end
    
    subgraph "Core Implementation"
        DetoxifyClass["detoxify.Detoxify class"]
        HubPy["hubconf.py functions"]
        RunPredScript["run_prediction.py script"]
    end
    
    subgraph "Model Loading System"
        ModelLoader["Model loading logic"]
        Checkpoints["Pre-trained checkpoints"]
        DeviceManagement["Device placement (CPU/GPU)"]
    end
    
    subgraph "Prediction Engine"
        PredictMethod["Detoxify.predict() method"]
        TokenizerLogic["Text tokenization"]
        ModelInference["Forward pass inference"]
        ResultFormatting["Score dictionary output"]
    end
    
    PythonAPI --> DetoxifyClass
    TorchHub --> HubPy
    CommandLine --> RunPredScript
    
    DetoxifyClass --> ModelLoader
    HubPy --> ModelLoader
    RunPredScript --> DetoxifyClass
    
    ModelLoader --> Checkpoints
    ModelLoader --> DeviceManagement
    
    DetoxifyClass --> PredictMethod
    PredictMethod --> TokenizerLogic
    PredictMethod --> ModelInference
    PredictMethod --> ResultFormatting
    
    style DetoxifyClass fill:#f9f9f9
    style PredictMethod fill:#f9f9f9
```

Sources: [README.md:88-108](), [README.md:201-225]()

## Model Variants and Naming Convention

The library provides five pre-trained models, each accessible through consistent naming conventions across all access methods. The following table maps user-facing model names to their underlying implementations:

| Model Name | Transformer Base | Training Dataset | PyTorch Hub Name | Use Case |
|------------|------------------|------------------|------------------|----------|
| `'original'` | `bert-base-uncased` | Toxic Comment Classification | `'toxic_bert'` | General toxicity detection |
| `'unbiased'` | `roberta-base` | Unintended Bias Challenge | `'unbiased_toxic_roberta'` | Bias-aware classification |
| `'multilingual'` | `xlm-roberta-base` | Multilingual Challenge | `'multilingual_toxic_xlm_r'` | Multi-language support |
| `'original-small'` | `albert-base-v2` | Toxic Comment (lightweight) | Not available | Resource-constrained environments |
| `'unbiased-small'` | `albert-base-v2` | Unintended Bias (lightweight) | Not available | Lightweight bias-aware |

**Model Selection Workflow**

```mermaid
graph TD
    StartSelection["Select Detoxify Model"]
    
    StartSelection --> LanguageCheck{"Multi-language text?"}
    LanguageCheck -->|"Yes"| MultiModel["model = Detoxify('multilingual')"]
    LanguageCheck -->|"No"| BiasCheck{"Bias mitigation important?"}
    
    BiasCheck -->|"Yes"| ResourceCheck1{"Resource constraints?"}
    BiasCheck -->|"No"| ResourceCheck2{"Resource constraints?"}
    
    ResourceCheck1 -->|"Yes"| UnbiasedSmall["model = Detoxify('unbiased-small')"]
    ResourceCheck1 -->|"No"| UnbiasedFull["model = Detoxify('unbiased')"]
    
    ResourceCheck2 -->|"Yes"| OriginalSmall["model = Detoxify('original-small')"]
    ResourceCheck2 -->|"No"| OriginalFull["model = Detoxify('original')"]
    
    MultiModel --> PredictCall["results = model.predict(text)"]
    UnbiasedSmall --> PredictCall
    UnbiasedFull --> PredictCall
    OriginalSmall --> PredictCall
    OriginalFull --> PredictCall
    
    style StartSelection fill:#f9f9f9
    style PredictCall fill:#f9f9f9
```

Sources: [README.md:191-197](), [README.md:46-49](), [pyproject.toml:14-19]()

## Core Workflow Implementation

The prediction workflow follows a consistent pattern regardless of the access method chosen. Understanding this flow helps in troubleshooting and optimization:

**Internal Prediction Pipeline**

```mermaid
graph TD
    UserInput["User provides text input"]
    ModelInit["Detoxify model initialization"]
    
    UserInput --> InputValidation["Input validation and preprocessing"]
    ModelInit --> ModelLoading["Load pre-trained weights"]
    ModelLoading --> DeviceSetup["Configure device (CPU/CUDA)"]
    
    InputValidation --> Tokenization["Tokenize input text"]
    DeviceSetup --> ReadyForInference["Model ready for inference"]
    
    Tokenization --> BatchPreparation["Prepare input batch"]
    ReadyForInference --> ForwardPass["Model forward pass"]
    BatchPreparation --> ForwardPass
    
    ForwardPass --> Logits["Raw model logits"]
    Logits --> Sigmoid["Apply sigmoid activation"]
    Sigmoid --> ScoreDict["Format as score dictionary"]
    
    ScoreDict --> Output["Return prediction results"]
    
    style UserInput fill:#f9f9f9
    style Output fill:#f9f9f9
```

Sources: [README.md:88-108]()

## Installation Requirements and Dependencies

Detoxify has a minimal dependency footprint designed for easy integration into existing projects. The core dependencies support both inference and optional training capabilities:

**Core Dependencies:**
- `torch >=2`: PyTorch framework for model inference
- `transformers >= 3`: Hugging Face transformers for model architecture  
- `sentencepiece >= 0.1.94`: Text tokenization support

**Development Dependencies (optional):**
- `pytorch-lightning>2`: Training infrastructure
- `datasets >= 1.0.2`: Dataset handling for training
- `pandas >= 1.1.2`: Data manipulation utilities
- `scikit-learn >= 0.23.2`: Evaluation metrics

The library supports Python versions 3.9 through 3.12, ensuring compatibility with modern Python environments while maintaining stability.

Sources: [pyproject.toml:14-38]()

## Next Steps

To begin using Detoxify effectively:

1. **Installation**: Follow the detailed setup instructions in [Installation and Setup](#3.1)
2. **Basic Usage**: Explore practical examples and common patterns in [Basic Usage Examples](#3.2)  
3. **Model Selection**: Review model characteristics and performance metrics in [Available Models](#3.3)

For advanced use cases such as training custom models, see [Training System](#4). For command-line usage and automation, see [Command Line Interface](#5).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples.png](examples.png)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation and setup process for the Detoxify library, including system requirements, installation methods, and dependency management. For information about basic usage after installation, see [Basic Usage Examples](#3.2). For advanced development environment configuration, see [Development Environment](#7.1).

## System Requirements

Detoxify requires Python 3.9 or higher but is compatible up to Python 3.12. The library is designed to work across different operating systems and hardware configurations.

### Python Version Compatibility

| Python Version | Support Status |
|----------------|----------------|
| 3.9 - 3.12     | ✅ Supported   |
| < 3.9         | ❌ Not Supported |
| ≥ 3.13        | ❌ Not Supported |

### Hardware Requirements

- **CPU**: Any modern x86_64 or ARM64 processor
- **Memory**: Minimum 4GB RAM (8GB+ recommended for larger models)
- **Storage**: ~2-5GB for model weights (varies by model variant)
- **GPU**: Optional but recommended for faster inference (CUDA-compatible)

Sources: [pyproject.toml:14]()

## Basic Installation

### Standard Installation via PyPI

The simplest way to install Detoxify is through PyPI using pip:

```bash
pip install detoxify
```

This installs the core library with all dependencies required for inference and prediction.

### Installation Flow

```mermaid
graph TD
    Start["User initiates installation"]
    PyPI["pip install detoxify"]
    CoreDeps["Install core dependencies"]
    
    subgraph "Core Dependencies"
        Torch["torch >=2"]
        Transformers["transformers >= 3"]
        SentencePiece["sentencepiece >= 0.1.94"]
    end
    
    Verify["Verify installation"]
    Success["Ready for inference"]
    
    Start --> PyPI
    PyPI --> CoreDeps
    CoreDeps --> Torch
    CoreDeps --> Transformers
    CoreDeps --> SentencePiece
    CoreDeps --> Verify
    Verify --> Success
```

Sources: [README.md:84](), [pyproject.toml:15-19]()

## Development Installation

### Clone and Install from Source

For development or to access the latest features, install from the GitHub repository:

```bash
# Clone the repository
git clone https://github.com/unitaryai/detoxify

# Create virtual environment
python3 -m venv toxic-env
source toxic-env/bin/activate

# Install in development mode
pip install -e detoxify

# Or install with development dependencies
pip install -e 'detoxify[dev]'
```

### Virtual Environment Setup

Creating an isolated environment is recommended to avoid dependency conflicts:

```bash
# Using venv (recommended)
python3 -m venv toxic-env
source toxic-env/bin/activate  # On Windows: toxic-env\Scripts\activate

# Using conda (alternative)
conda create -n toxic-env python=3.9
conda activate toxic-env
```

Sources: [README.md:169-182](), [README.md:175-176]()

## Dependencies Overview

### Core Dependencies

The following packages are required for basic functionality:

```mermaid
graph TD
    Detoxify["detoxify"]
    
    subgraph "Required Dependencies"
        Torch["torch >=2<br/>Deep learning framework"]
        Transformers["transformers >= 3<br/>Hugging Face models"]
        SentencePiece["sentencepiece >= 0.1.94<br/>Tokenization"]
    end
    
    Detoxify --> Torch
    Detoxify --> Transformers
    Detoxify --> SentencePiece
    
    subgraph "Transformer Models"
        BERT["bert-base-uncased"]
        RoBERTa["roberta-base"]
        XLMR["xlm-roberta-base"]
        ALBERT["albert-base-v2"]
    end
    
    Transformers --> BERT
    Transformers --> RoBERTa
    Transformers --> XLMR
    Transformers --> ALBERT
```

### Development Dependencies

When installing with the `[dev]` extra, additional packages are included:

| Package | Version | Purpose |
|---------|---------|---------|
| `datasets` | >= 1.0.2 | Data loading and processing |
| `pandas` | >= 1.1.2 | Data manipulation |
| `pytorch-lightning` | > 2 | Training framework |
| `scikit-learn` | >= 0.23.2 | Evaluation metrics |
| `pytest` | Latest | Testing framework |
| `pre-commit` | Latest | Code quality hooks |
| `numpy` | >= 2 | Numerical computing |
| `pyright` | Latest | Type checking |

Sources: [pyproject.toml:15-19](), [pyproject.toml:28-38]()

## Installation Verification

### Basic Functionality Test

After installation, verify that Detoxify is working correctly:

```python
from detoxify import Detoxify

# Load a model to test installation
model = Detoxify('original')

# Test prediction
result = model.predict('This is a test comment')

print("Installation successful!")
print(f"Prediction result: {result}")
```

### GPU Availability Check

To verify GPU support (if available):

```python
import torch
from detoxify import Detoxify

# Check CUDA availability
print(f"CUDA available: {torch.cuda.is_available()}")

# Load model on GPU if available
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model = Detoxify('original', device=device)

print(f"Model loaded on: {device}")
```

### Model Loading Test

Verify that all available models can be loaded:

```python
from detoxify import Detoxify

models = ['original', 'unbiased', 'multilingual', 'original-small', 'unbiased-small']

for model_name in models:
    try:
        model = Detoxify(model_name)
        print(f"✅ {model_name} loaded successfully")
    except Exception as e:
        print(f"❌ {model_name} failed: {e}")
```

Sources: [README.md:89-109]()

## Package Structure After Installation

```mermaid
graph TD
    subgraph "Installed Package Structure"
        DetoxifyPkg["detoxify/"]
        InitPy["__init__.py"]
        DetoxifyClass["detoxify.py"]
        ModelsPy["models.py"]
        UtilsPy["utils.py"]
    end
    
    subgraph "Model Cache Location"
        HuggingFaceCache["~/.cache/huggingface/"]
        ModelWeights["transformers/"]
        Checkpoints["hub/checkpoints/"]
    end
    
    DetoxifyPkg --> InitPy
    DetoxifyPkg --> DetoxifyClass
    DetoxifyPkg --> ModelsPy
    DetoxifyPkg --> UtilsPy
    
    DetoxifyClass --> HuggingFaceCache
    HuggingFaceCache --> ModelWeights
    HuggingFaceCache --> Checkpoints
```

## Troubleshooting Common Issues

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'detoxify'`
**Solution**: Ensure the correct Python environment is activated and the package is installed.

### PyTorch Installation Issues

**Problem**: CUDA-related errors or version conflicts
**Solution**: Install PyTorch manually with the correct CUDA version:

```bash
# For CUDA 11.8
pip install torch --index-url https://download.pytorch.org/whl/cu118

# For CPU-only
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### Model Download Failures

**Problem**: Network errors when downloading models
**Solution**: Models are cached locally after first download. Check internet connection and retry.

### Memory Issues

**Problem**: Out of memory errors during model loading
**Solution**: Use smaller model variants or increase system memory:

```python
# Use smaller models for resource-constrained environments
model = Detoxify('original-small')  # Instead of 'original'
model = Detoxify('unbiased-small')  # Instead of 'unbiased'
```

Sources: [README.md:84](), [pyproject.toml:1-80]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [README.md](README.md)
- [detoxify/detoxify.py](detoxify/detoxify.py)
- [examples.png](examples.png)
- [run_prediction.py](run_prediction.py)

</details>



## Purpose and Scope

This page demonstrates common usage patterns for the Detoxify library through practical code examples. These examples show how to perform toxicity classification on text using the main `Detoxify` class after installation and setup. For installation instructions, see [Installation and Setup](#3.1). For detailed information about model variants and their characteristics, see [Available Models](#3.3).

## Single Text Classification

The most basic usage pattern involves classifying a single text string using the `Detoxify` class. The library provides a simple interface through the `predict` method.

### Basic Prediction Workflow

```mermaid
graph TD
    A["User Code"] --> B["Detoxify('original')"]
    B --> C["load_checkpoint()"]
    C --> D["get_model_and_tokenizer()"]
    D --> E["Model + Tokenizer Loaded"]
    E --> F["predict('example text')"]
    F --> G["tokenizer()"]
    G --> H["model(**inputs)"]
    H --> I["torch.sigmoid()"]
    I --> J["Results Dictionary"]
    
    style B fill:#f9f9f9
    style F fill:#f9f9f9
    style J fill:#f9f9f9
```

The basic usage follows this pattern as shown in [detoxify/detoxify.py:114-126]():

- Initialize a `Detoxify` instance with a model type
- Call the `predict` method with text input
- Receive a dictionary with toxicity scores for each classification category

The `predict` method in [detoxify/detoxify.py:114-126]() handles the complete inference pipeline including tokenization, model forward pass, and sigmoid activation to produce probability scores.

**Sources:** [detoxify/detoxify.py:74-127](), [README.md:88-109]()

## Batch Text Classification

For processing multiple texts simultaneously, the `predict` method accepts lists of strings and returns corresponding lists of scores for each classification category.

### Batch Processing Flow

```mermaid
graph TD
    A["List of Texts"] --> B["tokenizer(texts, padding=True)"]
    B --> C["Padded Tensor Batch"]
    C --> D["model(**inputs)"]
    D --> E["Batch Predictions"]
    E --> F["torch.sigmoid()"]
    F --> G["scores[:, i].squeeze().tolist()"]
    G --> H["Dictionary with Lists"]
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
```

The tokenizer handles batch processing automatically through the `padding=True` parameter in [detoxify/detoxify.py:116](), ensuring all texts in the batch are padded to the same length. The result processing logic in [detoxify/detoxify.py:124]() handles both single strings and lists appropriately.

**Sources:** [detoxify/detoxify.py:114-126](), [README.md:95-97]()

## Device Configuration

The `Detoxify` class supports device specification for GPU acceleration. The device parameter accepts any valid `torch.device` input.

### Device Management Architecture

```mermaid
graph TD
    A["Detoxify(device='cuda')"] --> B["load_checkpoint(device=device)"]
    B --> C["torch.hub.load_state_dict_from_url(map_location=device)"]
    C --> D["Model Loaded on Device"]
    D --> E["self.model.to(self.device)"]
    E --> F["inputs.to(self.model.device)"]
    F --> G["Inference on Specified Device"]
    
    style A fill:#f9f9f9
    style G fill:#f9f9f9
```

Device handling occurs at multiple levels:
- Model checkpoint loading with `map_location` parameter in [detoxify/detoxify.py:41]()
- Model placement using `self.model.to(self.device)` in [detoxify/detoxify.py:111]()
- Input tensor placement using `.to(self.model.device)` in [detoxify/detoxify.py:116]()

**Sources:** [detoxify/detoxify.py:102-111](), [README.md:101]()

## Working with Different Model Types

The library provides five pre-trained model variants, each optimized for different use cases and datasets.

### Model Type Selection

| Model Type | Transformer Base | Primary Use Case |
|------------|------------------|------------------|
| `original` | BERT | General toxicity classification |
| `unbiased` | RoBERTa | Bias-aware toxicity detection |
| `multilingual` | XLM-RoBERTa | Multi-language support |
| `original-small` | ALBERT | Lightweight general classification |
| `unbiased-small` | ALBERT | Lightweight bias-aware detection |

The model selection is handled by the `MODEL_URLS` dictionary in [detoxify/detoxify.py:6-12]() and processed through the `load_checkpoint` function in [detoxify/detoxify.py:38-63]().

### Model Loading Process

```mermaid
graph TD
    A["model_type"] --> B["MODEL_URLS[model_type]"]
    B --> C["torch.hub.load_state_dict_from_url()"]
    C --> D["loaded['config']['arch']['args']"]
    D --> E["get_model_and_tokenizer()"]
    E --> F["getattr(transformers, model_name)"]
    F --> G["model_class.from_pretrained()"]
    G --> H["Initialized Model"]
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
```

**Sources:** [detoxify/detoxify.py:6-12](), [detoxify/detoxify.py:38-63](), [README.md:194-196]()

## Understanding Results

The prediction results are returned as dictionaries with standardized class names across all models.

### Result Structure and Class Standardization

The class name standardization logic in [detoxify/detoxify.py:50-56]() ensures consistent output formats:

```python
change_names = {
    "toxic": "toxicity",
    "identity_hate": "identity_attack", 
    "severe_toxic": "severe_toxicity",
}
```

Different models return different sets of classes:
- **Original models**: 6 toxicity classes including `toxicity`, `severe_toxicity`, `obscene`, `threat`, `insult`, `identity_attack`
- **Unbiased models**: 7 toxicity classes plus identity labels
- **Multilingual models**: Same as unbiased but with multi-language support

The score calculation in [detoxify/detoxify.py:118-125]() applies sigmoid activation to convert logits to probabilities between 0 and 1.

**Sources:** [detoxify/detoxify.py:49-56](), [detoxify/detoxify.py:118-125](), [README.md:113-156]()

## Output Formatting

For improved readability, results can be formatted using pandas DataFrames as demonstrated in the CLI tool.

### CLI Output Formatting Pattern

```mermaid
graph TD
    A["model.predict(text)"] --> B["Results Dictionary"]
    B --> C["pd.DataFrame(res, index=text)"]
    C --> D["res_df.round(5)"]
    D --> E["Formatted Display"]
    E --> F["Optional CSV Export"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
```

The formatting approach used in [run_prediction.py:35-42]() creates a DataFrame with input texts as the index and toxicity scores as columns, rounded to 5 decimal places for readability.

For batch predictions, the DataFrame structure handles both single strings and lists appropriately through the index assignment logic in [run_prediction.py:37]().

**Sources:** [run_prediction.py:35-42](), [README.md:105-107](), [README.md:241-243]()

---

# Page: Available Models

# Available Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [detoxify/detoxify.py](detoxify/detoxify.py)
- [examples.png](examples.png)

</details>



This document provides a comprehensive guide to all pre-trained toxicity classification models available in Detoxify. It covers the five model variants, their training datasets, architectures, performance characteristics, and appropriate use cases.

For installation and basic usage examples, see [Installation and Setup](#3.1) and [Basic Usage Examples](#3.2). For PyTorch Hub integration details, see [PyTorch Hub Integration](#6.1).

## Model Overview

Detoxify provides five pre-trained model variants, each optimized for different toxicity classification scenarios. The models were trained on datasets from three Kaggle challenges and use different transformer architectures to balance performance, bias mitigation, and computational efficiency.

### Model Variants Summary

| Model Name | Architecture | Training Dataset | Primary Use Case | Model Size |
|------------|-------------|------------------|------------------|------------|
| `original` | BERT-base-uncased | 2018 Toxic Comment Classification | General toxicity detection | Full |
| `unbiased` | RoBERTa-base | 2019 Unintended Bias in Toxicity | Bias-aware toxicity detection | Full |
| `multilingual` | XLM-RoBERTa-base | 2020 Multilingual Toxic Comment | Multi-language support | Full |
| `original-small` | ALBERT-base-v2 | 2018 Toxic Comment Classification | Lightweight general detection | Compact |
| `unbiased-small` | ALBERT-base-v2 | 2019 Unintended Bias in Toxicity | Lightweight bias-aware detection | Compact |

Sources: [README.md:45-49](), [README.md:190-196](), [detoxify/detoxify.py:6-12]()

### Model-to-Challenge Mapping

```mermaid
graph TD
    subgraph "Kaggle Challenges"
        C1["2018: Toxic Comment Classification Challenge"]
        C2["2019: Unintended Bias in Toxicity Classification"]
        C3["2020: Multilingual Toxic Comment Classification"]
    end
    
    subgraph "Transformer Architectures"
        A1["bert-base-uncased"]
        A2["roberta-base"]
        A3["xlm-roberta-base"]
        A4["albert-base-v2"]
    end
    
    subgraph "Detoxify Models"
        M1["original"]
        M2["unbiased"]
        M3["multilingual"]
        M4["original-small"]
        M5["unbiased-small"]
    end
    
    C1 --> M1
    C1 --> M4
    C2 --> M2
    C2 --> M5
    C3 --> M3
    
    A1 --> M1
    A2 --> M2
    A3 --> M3
    A4 --> M4
    A4 --> M5
```

Sources: [README.md:45-49](), [README.md:190-196]()

## Model Implementations and Code Structure

The models are implemented through several code entities that handle loading, configuration, and access patterns:

```mermaid
graph TD
    subgraph "Download URLs"
        U1["MODEL_URLS['original']"]
        U2["MODEL_URLS['unbiased']"]
        U3["MODEL_URLS['multilingual']"]
        U4["MODEL_URLS['original-small']"]
        U5["MODEL_URLS['unbiased-small']"]
    end
    
    subgraph "Core Loading Functions"
        LC["load_checkpoint()"]
        LM["load_model()"]
        GMT["get_model_and_tokenizer()"]
    end
    
    subgraph "Public API"
        DC["Detoxify.__init__()"]
        DP["Detoxify.predict()"]
    end
    
    subgraph "PyTorch Hub Functions"
        TB["toxic_bert()"]
        TA["toxic_albert()"]
        UTR["unbiased_toxic_roberta()"]
        UA["unbiased_albert()"]
        MTX["multilingual_toxic_xlm_r()"]
    end
    
    U1 --> LC
    U2 --> LC
    U3 --> LC
    U4 --> LC
    U5 --> LC
    
    LC --> GMT
    LC --> DC
    LC --> LM
    
    LM --> TB
    LM --> TA
    LM --> UTR
    LM --> UA
    LM --> MTX
    
    DC --> DP
```

Sources: [detoxify/detoxify.py:6-12](), [detoxify/detoxify.py:38-63](), [detoxify/detoxify.py:129-146]()

## Detailed Model Descriptions

### Original Model

The `original` model is trained on data from the 2018 Toxic Comment Classification Challenge using Wikipedia comments.

**Architecture**: BERT-base-uncased  
**Training Data**: Wikipedia Comments  
**Classes**: 6 toxicity categories  
**Performance**: 98.64% mean AUC (vs 98.86% top Kaggle score)

**Output Classes**:
- `toxicity` (standardized from `toxic`)
- `severe_toxicity` (standardized from `severe_toxic`) 
- `obscene`
- `threat`
- `insult`
- `identity_attack` (standardized from `identity_hate`)

**Usage**: General-purpose toxicity detection for English text.

Sources: [README.md:47](), [detoxify/detoxify.py:78-80](), [detoxify/detoxify.py:51-56]()

### Unbiased Model

The `unbiased` model addresses unintended bias in toxicity classification, trained on Civil Comments data with identity annotations.

**Architecture**: RoBERTa-base  
**Training Data**: Civil Comments  
**Classes**: 7 toxicity categories + 9 identity labels  
**Performance**: 93.74% final score (vs 94.73% top Kaggle score)

**Toxicity Classes**:
- `toxicity`
- `severe_toxicity`
- `obscene`
- `threat`
- `insult`
- `identity_attack`
- `sexual_explicit`

**Identity Labels**:
- `male`, `female`
- `christian`, `jewish`, `muslim`
- `black`, `white`
- `homosexual_gay_or_lesbian`
- `psychiatric_or_mental_illness`

**Usage**: Bias-aware toxicity detection that minimizes unintended bias against identity groups.

Sources: [README.md:48](), [README.md:137-155](), [detoxify/detoxify.py:81-83]()

### Multilingual Model

The `multilingual` model supports toxicity detection across multiple languages, trained on combined data from previous challenges plus translated datasets.

**Architecture**: XLM-RoBERTa-base  
**Training Data**: Wikipedia Comments + Civil Comments + Translated data  
**Classes**: 7 toxicity categories (same as unbiased)  
**Performance**: 92.11% AUC (vs 95.36% top Kaggle score)

**Supported Languages**: English, French, Spanish, Italian, Portuguese, Turkish, Russian

**Language-Specific Performance**:
| Language | Subgroup Size | AUC Score |
|----------|---------------|-----------|
| Italian (🇮🇹) | 8,494 | 89.18% |
| French (🇫🇷) | 10,920 | 89.61% |
| Russian (🇷🇺) | 10,948 | 89.81% |
| Portuguese (🇵🇹) | 11,012 | 91.00% |
| Spanish (🇪🇸) | 8,438 | 92.74% |
| Turkish (🇹🇷) | 14,000 | 97.19% |

**Usage**: Multi-language toxicity detection for supported languages.

Sources: [README.md:49](), [README.md:54-63](), [README.md:79](), [detoxify/detoxify.py:84-86]()

### Lightweight Models

Two ALBERT-based models provide compact alternatives for resource-constrained environments.

#### Original-Small Model

**Architecture**: ALBERT-base-v2  
**Training Data**: Same as original model  
**Performance**: 98.28% mean AUC (minimal degradation from full model)  
**Classes**: Same 6 categories as original model

#### Unbiased-Small Model

**Architecture**: ALBERT-base-v2  
**Training Data**: Same as unbiased model  
**Performance**: 93.36% final score (minimal degradation from full model)  
**Classes**: Same 7 toxicity + 9 identity categories as unbiased model

**Usage**: Resource-efficient deployments where model size is a constraint.

Sources: [README.md:28-29](), [detoxify/detoxify.py:87-90]()

## Model Access Patterns

### Direct Instantiation

```python
from detoxify import Detoxify

# Load specific model variant
model = Detoxify('original')
model = Detoxify('unbiased')
model = Detoxify('multilingual')
model = Detoxify('original-small')
model = Detoxify('unbiased-small')
```

### PyTorch Hub Integration

The models are accessible through PyTorch Hub with specific function names:

| Model Variant | Hub Function | Implementation |
|---------------|--------------|----------------|
| `original` | `toxic_bert` | [detoxify/detoxify.py:129-130]() |
| `original-small` | `toxic_albert` | [detoxify/detoxify.py:133-134]() |
| `unbiased` | `unbiased_toxic_roberta` | [detoxify/detoxify.py:137-138]() |
| `unbiased-small` | `unbiased_albert` | [detoxify/detoxify.py:141-142]() |
| `multilingual` | `multilingual_toxic_xlm_r` | [detoxify/detoxify.py:145-146]() |

```python
import torch

# Load via PyTorch Hub
model = torch.hub.load('unitaryai/detoxify', 'toxic_bert')
model = torch.hub.load('unitaryai/detoxify', 'unbiased_toxic_roberta')
model = torch.hub.load('unitaryai/detoxify', 'multilingual_toxic_xlm_r')
```

Sources: [detoxify/detoxify.py:129-146](), [README.md:219-225]()

## Model Selection Guidelines

### Performance vs Resource Trade-offs

```mermaid
graph TD
    subgraph "Performance Characteristics"
        P1["original: 98.64% AUC"]
        P2["unbiased: 93.74% score"]
        P3["multilingual: 92.11% AUC"]
        P4["original-small: 98.28% AUC"]
        P5["unbiased-small: 93.36% score"]
    end
    
    subgraph "Resource Requirements"
        R1["BERT-base: ~110M parameters"]
        R2["RoBERTa-base: ~125M parameters"]
        R3["XLM-R-base: ~125M parameters"]
        R4["ALBERT-base: ~12M parameters"]
        R5["ALBERT-base: ~12M parameters"]
    end
    
    subgraph "Use Case Recommendations"
        UC1["General English toxicity → original"]
        UC2["Bias-aware detection → unbiased"]
        UC3["Multi-language support → multilingual"]
        UC4["Resource-constrained → *-small variants"]
    end
    
    P1 --> R1
    P2 --> R2
    P3 --> R3
    P4 --> R4
    P5 --> R5
    
    R1 --> UC1
    R2 --> UC2
    R3 --> UC3
    R4 --> UC4
    R5 --> UC4
```

### Selection Criteria

**Choose `original`** for:
- High-performance English toxicity detection
- General-purpose applications
- When computational resources are available

**Choose `unbiased`** for:
- Applications requiring bias mitigation
- Content moderation with diverse user bases
- Research requiring identity-aware metrics

**Choose `multilingual`** for:
- Multi-language content platforms
- International applications
- Cross-cultural content moderation

**Choose lightweight variants (`*-small`)** for:
- Mobile or edge deployments
- Real-time applications with latency constraints
- Resource-limited environments

Sources: [README.md:190-196](), [README.md:28-29](), [README.md:65-74]()

## Model Limitations and Considerations

### General Limitations

All models share certain limitations inherent to toxicity detection:

- **Contextual Bias**: Comments with profanity may be classified as toxic regardless of intent (humor, self-deprecation)
- **Vulnerable Group Bias**: Potential bias against minority groups whose language patterns differ from training data
- **Training Data Boundaries**: Performance degradation on content significantly different from training datasets

### Model-Specific Considerations

**Original Model**: 
- Limited to 6 toxicity categories
- No bias mitigation features
- English-only support

**Unbiased Model**:
- More complex output structure (16 total classes)
- Optimized for bias metrics rather than pure accuracy
- May have different thresholds for optimal performance

**Multilingual Model**:
- Performance varies significantly by language
- Best performance on Turkish (97.19%), lowest on Italian (89.18%)
- Should only be used with supported languages

**Lightweight Models**:
- Minimal performance degradation (<1% for most metrics)
- Suitable for most production use cases
- Same output structure as their full-size counterparts

Sources: [README.md:65-74](), [README.md:54-63]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This document covers the complete training infrastructure for developing custom toxicity classification models in Detoxify. The training system is built around PyTorch Lightning and provides a configurable framework for training transformer-based models on toxicity datasets.

For information about using pre-trained models, see [Core Library](#2). For details about data loading and preprocessing, see [Data Loading System](#4.2). For configuration file formats, see [Configuration System](#4.3).

## Core Training Architecture

The training system is centered around the `ToxicClassifier` class, which extends PyTorch Lightning's `LightningModule` to provide a complete training framework for toxicity classification models.

### ToxicClassifier Implementation

```mermaid
graph TD
    subgraph "ToxicClassifier Class"
        TC["ToxicClassifier"]
        INIT["__init__(config)"]
        FWD["forward(x)"]
        TRAIN["training_step()"]
        VAL["validation_step()"]
        TEST["test_step()"]
        OPT["configure_optimizers()"]
        BCE["binary_cross_entropy()"]
        BACC["binary_accuracy()"]
    end
    
    subgraph "External Dependencies"
        CONFIG["JSON Config"]
        TOKENIZER["get_model_and_tokenizer()"]
        PLT["pl.LightningModule"]
        TORCH["torch.nn.functional"]
    end
    
    subgraph "Training Components"
        MODEL["self.model"]
        TOK["self.tokenizer"]
        LOSS_W["self.loss_weight"]
        BIAS["self.bias_loss"]
    end
    
    CONFIG --> INIT
    TOKENIZER --> INIT
    PLT --> TC
    
    INIT --> MODEL
    INIT --> TOK
    INIT --> LOSS_W
    INIT --> BIAS
    
    TC --> FWD
    TC --> TRAIN
    TC --> VAL
    TC --> TEST
    TC --> OPT
    TC --> BCE
    TC --> BACC
    
    TORCH --> BCE
    TORCH --> BACC
```

The `ToxicClassifier` serves as the central training module, handling model initialization, forward passes, and custom loss calculations. It supports both standard toxicity classification and bias-aware training through configurable loss functions.

**Sources:** [train.py:18-140]()

### Training Pipeline Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        CLI["cli_main()"]
        ARGS["argparse.ArgumentParser"]
        SEED["pl.seed_everything(1234)"]
    end
    
    subgraph "Configuration Loading"
        JSON_CONFIG["json.load(config_file)"]
        DEVICE_CONFIG["Device Configuration"]
    end
    
    subgraph "Data Pipeline"
        GET_INST["get_instance()"]
        MODULE_DATA["module_data"]
        DATASET["dataset"]
        VAL_DATASET["val_dataset"]
        DATA_LOADER["DataLoader"]
        VALID_LOADER["valid_data_loader"]
    end
    
    subgraph "Model Setup"
        TOXIC_CLASSIFIER["ToxicClassifier(config)"]
        CHECKPOINT_CB["ModelCheckpoint"]
    end
    
    subgraph "Training Execution"
        PL_TRAINER["pl.Trainer"]
        TRAINER_FIT["trainer.fit()"]
    end
    
    CLI --> ARGS
    CLI --> SEED
    ARGS --> JSON_CONFIG
    JSON_CONFIG --> DEVICE_CONFIG
    
    JSON_CONFIG --> GET_INST
    GET_INST --> MODULE_DATA
    MODULE_DATA --> DATASET
    MODULE_DATA --> VAL_DATASET
    
    DATASET --> DATA_LOADER
    VAL_DATASET --> VALID_LOADER
    
    JSON_CONFIG --> TOXIC_CLASSIFIER
    CHECKPOINT_CB --> PL_TRAINER
    
    TOXIC_CLASSIFIER --> PL_TRAINER
    DATA_LOADER --> TRAINER_FIT
    VALID_LOADER --> TRAINER_FIT
    PL_TRAINER --> TRAINER_FIT
```

The training pipeline follows a structured workflow from configuration loading through data preparation to model training execution using PyTorch Lightning.

**Sources:** [train.py:142-238]()

## Training Execution Workflow

### Command Line Interface

The training system is executed through the `train.py` script with several command-line options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-c, --config` | Path to JSON configuration file | None (required) |
| `-r, --resume` | Path to checkpoint for resuming training | None |
| `-d, --device` | Comma-separated GPU indices | None (auto) |
| `--num_workers` | Data loader worker processes | 10 |
| `-e, --n_epochs` | Override number of training epochs | 100 |

**Sources:** [train.py:146-175]()

### Model and Data Initialization

The training system uses a factory pattern through the `get_instance()` function to instantiate datasets and models based on configuration:

```mermaid
graph LR
    subgraph "Factory Function"
        GET_INST["get_instance(module, name, config)"]
    end
    
    subgraph "Dataset Creation"
        DATASET_CONFIG["config['dataset']"]
        TRAIN_DS["dataset = get_instance(module_data, 'dataset', config)"]
        VAL_DS["val_dataset = get_instance(..., train=False)"]
    end
    
    subgraph "DataLoader Setup"
        TRAIN_DL["DataLoader(dataset, batch_size, num_workers, shuffle=True)"]
        VAL_DL["DataLoader(val_dataset, batch_size, shuffle=False)"]
    end
    
    GET_INST --> DATASET_CONFIG
    DATASET_CONFIG --> TRAIN_DS
    DATASET_CONFIG --> VAL_DS
    
    TRAIN_DS --> TRAIN_DL
    VAL_DS --> VAL_DL
```

**Sources:** [train.py:183-203]()

### PyTorch Lightning Integration

The training leverages PyTorch Lightning's `Trainer` class with specific configurations:

- **Checkpointing**: `ModelCheckpoint` callback saves top 100 models based on validation loss
- **Device Management**: Automatic or manual GPU selection
- **Gradient Accumulation**: Configurable batch accumulation via `accumulate_grad_batches`
- **Deterministic Training**: Ensures reproducible results

**Sources:** [train.py:209-234]()

## Loss Functions and Metrics

### Custom Binary Cross-Entropy Loss

The `ToxicClassifier` implements a sophisticated loss function that handles multiple training scenarios:

```mermaid
graph TD
    subgraph "binary_cross_entropy() Logic"
        INPUT["binary_cross_entropy(input, meta)"]
        
        WEIGHT_CHECK{"'weight' in meta?"}
        MULTI_CHECK{"'multi_target' in meta?"}
        
        WEIGHTED_LOSS["F.binary_cross_entropy_with_logits(input, target, weight=weight)"]
        
        MULTI_LOSS["Multi-target Loss Calculation"]
        MASK["mask = target != -1"]
        CLASS_WEIGHTS["Apply class_weights or weights1"]
        MASKED_LOSS["Compute masked weighted loss"]
        
        STANDARD_LOSS["F.binary_cross_entropy_with_logits(input, target.float())"]
    end
    
    INPUT --> WEIGHT_CHECK
    WEIGHT_CHECK -->|Yes| WEIGHTED_LOSS
    WEIGHT_CHECK -->|No| MULTI_CHECK
    
    MULTI_CHECK -->|Yes| MULTI_LOSS
    MULTI_LOSS --> MASK
    MASK --> CLASS_WEIGHTS
    CLASS_WEIGHTS --> MASKED_LOSS
    
    MULTI_CHECK -->|No| STANDARD_LOSS
```

The loss function supports three distinct modes:
1. **Weighted Loss**: Uses sample weights for handling class imbalance
2. **Multi-target Loss**: Handles multiple classification targets with masking for missing labels
3. **Standard Loss**: Basic binary cross-entropy for simple classification tasks

**Sources:** [train.py:76-114]()

### Accuracy Calculation

The `binary_accuracy()` method provides custom accuracy computation that handles masked targets and missing labels, ensuring accurate performance measurement across different dataset configurations.

**Sources:** [train.py:116-139]()

## Configuration Integration

The training system is fully configurable through JSON files that specify:

- **Model Architecture**: `config["arch"]["args"]` defines model type and parameters
- **Optimization**: `config["optimizer"]["args"]` sets learning rate and optimizer settings  
- **Training Parameters**: Batch size, gradient accumulation, and training epochs
- **Loss Configuration**: Bias loss settings, class weights, and loss function parameters

The `ToxicClassifier` constructor extracts key configuration elements:

| Configuration Key | Purpose |
|-------------------|---------|
| `num_classes` | Total number of classification targets |
| `num_main_classes` | Main toxicity classes (for bias-aware training) |
| `loss_weight` | Custom loss weighting parameters |
| `model_args` | Arguments passed to model initialization |

**Sources:** [train.py:25-41]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_trainer.py](tests/test_trainer.py)
- [train.py](train.py)

</details>



This document covers the complete training pipeline for toxicity classification models in Detoxify. The training system is built on PyTorch Lightning and provides a configurable framework for training transformer-based toxicity classifiers on various Jigsaw challenge datasets.

For information about the data loading system, see [Data Loading System](#4.2). For configuration file formats and options, see [Configuration System](#4.3). For evaluation metrics and bias analysis, see [Model Evaluation and Metrics](#4.4).

## Overview

The training pipeline is centered around the `ToxicClassifier` class, which extends PyTorch Lightning's `LightningModule`. The system supports multiple loss functions, bias-aware training, and flexible configuration through JSON files. Training is orchestrated by the `train.py` script, which handles command-line arguments, configuration loading, and training execution.

## Core Training Architecture

The training system follows a modular architecture where configuration drives the entire pipeline:

```mermaid
graph TD
    CLI["cli_main()"]
    CONFIG["JSON Configuration"]
    ARGS["Command Line Args"]
    
    subgraph "Data Pipeline"
        DATASET["Dataset Instance"]
        TRAIN_LOADER["Training DataLoader"]
        VAL_LOADER["Validation DataLoader"]
    end
    
    subgraph "Model Components"
        TOXIC_CLASSIFIER["ToxicClassifier"]
        BASE_MODEL["Transformer Model"]
        TOKENIZER["Tokenizer"]
    end
    
    subgraph "Training Infrastructure"
        TRAINER["PyTorch Lightning Trainer"]
        CHECKPOINT["ModelCheckpoint Callback"]
        OPTIMIZER["Adam Optimizer"]
    end
    
    CLI --> ARGS
    CLI --> CONFIG
    CONFIG --> DATASET
    CONFIG --> TOXIC_CLASSIFIER
    
    DATASET --> TRAIN_LOADER
    DATASET --> VAL_LOADER
    
    TOXIC_CLASSIFIER --> BASE_MODEL
    TOXIC_CLASSIFIER --> TOKENIZER
    TOXIC_CLASSIFIER --> OPTIMIZER
    
    TRAINER --> CHECKPOINT
    TRAINER --> TOXIC_CLASSIFIER
    TRAIN_LOADER --> TRAINER
    VAL_LOADER --> TRAINER
```

**Sources:** [train.py:142-238](), [train.py:18-42]()

## ToxicClassifier Implementation

The `ToxicClassifier` class serves as the core training module, implementing the PyTorch Lightning interface for toxicity classification:

### Class Structure and Initialization

```mermaid
graph TD
    subgraph "ToxicClassifier Initialization"
        INIT["__init__(config)"]
        HPARAMS["save_hyperparameters()"]
        MODEL_ARGS["model_args from config"]
        GET_MODEL["get_model_and_tokenizer()"]
        LOSS_CONFIG["Configure loss settings"]
    end
    
    subgraph "Model Components"
        BASE_MODEL["self.model"]
        TOKENIZER["self.tokenizer"]
        NUM_CLASSES["self.num_classes"]
        BIAS_LOSS["self.bias_loss"]
    end
    
    subgraph "Training Methods"
        FORWARD["forward(x)"]
        TRAIN_STEP["training_step()"]
        VAL_STEP["validation_step()"]
        TEST_STEP["test_step()"]
    end
    
    INIT --> HPARAMS
    INIT --> MODEL_ARGS
    MODEL_ARGS --> GET_MODEL
    GET_MODEL --> BASE_MODEL
    GET_MODEL --> TOKENIZER
    INIT --> LOSS_CONFIG
    LOSS_CONFIG --> NUM_CLASSES
    LOSS_CONFIG --> BIAS_LOSS
    
    FORWARD --> BASE_MODEL
    FORWARD --> TOKENIZER
    TRAIN_STEP --> FORWARD
    VAL_STEP --> FORWARD
    TEST_STEP --> FORWARD
```

The initialization process configures the model based on the provided configuration:

| Configuration Key | Purpose | Default Behavior |
|------------------|---------|------------------|
| `arch.args.num_classes` | Number of output classes | Required |
| `loss_weight` | Custom loss weights | Optional |
| `num_main_classes` | Main classes for bias loss | Falls back to `num_classes` |

**Sources:** [train.py:25-42](), [train.py:73-74]()

## Training Step Implementation

The training pipeline implements three key methods for different phases:

### Forward Pass
The `forward` method handles tokenization and model inference:

```mermaid
graph LR
    INPUT["Text Input"]
    TOKENIZE["tokenizer()"]
    MODEL_FORWARD["model(**inputs)"]
    OUTPUT["Logits Output"]
    
    INPUT --> TOKENIZE
    TOKENIZE --> MODEL_FORWARD
    MODEL_FORWARD --> OUTPUT
```

**Sources:** [train.py:43-46]()

### Training and Validation Steps
Each step follows a consistent pattern:

```mermaid
graph TD
    BATCH["batch, batch_idx"]
    UNPACK["x, meta = batch"]
    FORWARD_CALL["self.forward(x)"]
    LOSS_CALC["binary_cross_entropy()"]
    ACC_CALC["binary_accuracy()"]
    LOGGING["self.log()"]
    RETURN["return dict"]
    
    BATCH --> UNPACK
    UNPACK --> FORWARD_CALL
    FORWARD_CALL --> LOSS_CALC
    FORWARD_CALL --> ACC_CALC
    LOSS_CALC --> LOGGING
    ACC_CALC --> LOGGING
    LOGGING --> RETURN
```

**Sources:** [train.py:48-71]()

## Loss Function Implementation

The training system implements a sophisticated loss function that handles multiple scenarios:

### Loss Function Decision Tree

```mermaid
graph TD
    INPUT_META["Input: output, meta"]
    CHECK_WEIGHT{"'weight' in meta?"}
    CHECK_MULTI{"'multi_target' in meta?"}
    
    subgraph "Weighted Loss Path"
        WEIGHTED_LOSS["binary_cross_entropy_with_logits"]
        WEIGHT_RESHAPE["Reshape weight and target"]
    end
    
    subgraph "Multi-Target Loss Path"
        MULTI_LOSS["Handle multi-target case"]
        MASK_CALC["mask = target != -1"]
        WEIGHT_SELECTION["Select class weights"]
        MASKED_LOSS["Apply masking and weighting"]
    end
    
    subgraph "Simple Loss Path"
        SIMPLE_LOSS["binary_cross_entropy_with_logits"]
        TARGET_CONVERT["target.float()"]
    end
    
    INPUT_META --> CHECK_WEIGHT
    CHECK_WEIGHT -->|Yes| WEIGHT_RESHAPE
    WEIGHT_RESHAPE --> WEIGHTED_LOSS
    
    CHECK_WEIGHT -->|No| CHECK_MULTI
    CHECK_MULTI -->|Yes| MULTI_LOSS
    MULTI_LOSS --> MASK_CALC
    MASK_CALC --> WEIGHT_SELECTION
    WEIGHT_SELECTION --> MASKED_LOSS
    
    CHECK_MULTI -->|No| TARGET_CONVERT
    TARGET_CONVERT --> SIMPLE_LOSS
```

The loss function supports three distinct modes:

| Mode | Trigger | Purpose |
|------|---------|---------|
| Weighted | `'weight' in meta` | Sample-level weighting |
| Multi-target | `'multi_target' in meta` | Multiple label types with masking |
| Simple | Default | Standard binary cross-entropy |

**Sources:** [train.py:76-114]()

## Training Execution Pipeline

The main training execution follows this workflow:

### Command Line Interface and Setup

```mermaid
graph TD
    START["cli_main()"]
    SEED["pl.seed_everything(1234)"]
    PARSE_ARGS["ArgumentParser"]
    
    subgraph "Arguments"
        CONFIG_ARG["--config: JSON file path"]
        RESUME_ARG["--resume: checkpoint path"]
        DEVICE_ARG["--device: GPU indices"]
        WORKERS_ARG["--num_workers: data loading"]
        EPOCHS_ARG["--n_epochs: training epochs"]
    end
    
    LOAD_CONFIG["json.load(config_file)"]
    OVERRIDE_DEVICE["Override device if specified"]
    
    START --> SEED
    SEED --> PARSE_ARGS
    PARSE_ARGS --> CONFIG_ARG
    PARSE_ARGS --> RESUME_ARG
    PARSE_ARGS --> DEVICE_ARG
    PARSE_ARGS --> WORKERS_ARG
    PARSE_ARGS --> EPOCHS_ARG
    PARSE_ARGS --> LOAD_CONFIG
    LOAD_CONFIG --> OVERRIDE_DEVICE
```

**Sources:** [train.py:142-181]()

### Data Loading and Model Initialization

```mermaid
graph TD
    CONFIG_LOADED["Configuration Loaded"]
    GET_INSTANCE["get_instance() helper"]
    
    subgraph "Dataset Creation"
        TRAIN_DATASET["Training Dataset"]
        VAL_DATASET["Validation Dataset"]
    end
    
    subgraph "DataLoader Setup"
        TRAIN_LOADER["Training DataLoader"]
        VAL_LOADER["Validation DataLoader"]
        LOADER_CONFIG["batch_size, num_workers, shuffle"]
    end
    
    MODEL_INIT["ToxicClassifier(config)"]
    
    CONFIG_LOADED --> GET_INSTANCE
    GET_INSTANCE --> TRAIN_DATASET
    GET_INSTANCE --> VAL_DATASET
    
    TRAIN_DATASET --> TRAIN_LOADER
    VAL_DATASET --> VAL_LOADER
    LOADER_CONFIG --> TRAIN_LOADER
    LOADER_CONFIG --> VAL_LOADER
    
    CONFIG_LOADED --> MODEL_INIT
```

**Sources:** [train.py:183-205]()

### PyTorch Lightning Trainer Configuration

```mermaid
graph TD
    MODEL_READY["Model and Data Ready"]
    
    subgraph "Callback Setup"
        CHECKPOINT_CB["ModelCheckpoint"]
        CB_CONFIG["save_top_k=100, monitor='val_loss'"]
    end
    
    subgraph "Device Configuration"
        DEVICE_CHECK{"args.device is None?"}
        AUTO_DEVICE["devices = 'auto'"]
        MANUAL_DEVICE["Parse device list"]
    end
    
    subgraph "Trainer Configuration"
        TRAINER_INIT["pl.Trainer()"]
        TRAINER_PARAMS["max_epochs, accumulate_grad_batches"]
        ROOT_DIR["default_root_dir = 'saved/' + config.name"]
    end
    
    TRAINING_START["trainer.fit()"]
    
    MODEL_READY --> CHECKPOINT_CB
    CHECKPOINT_CB --> CB_CONFIG
    
    MODEL_READY --> DEVICE_CHECK
    DEVICE_CHECK -->|Yes| AUTO_DEVICE
    DEVICE_CHECK -->|No| MANUAL_DEVICE
    
    AUTO_DEVICE --> TRAINER_INIT
    MANUAL_DEVICE --> TRAINER_INIT
    CB_CONFIG --> TRAINER_INIT
    TRAINER_INIT --> TRAINER_PARAMS
    TRAINER_PARAMS --> ROOT_DIR
    ROOT_DIR --> TRAINING_START
```

**Sources:** [train.py:209-234]()

## Testing Infrastructure

The training pipeline includes comprehensive testing through the test suite:

### Test Training Configuration

```mermaid
graph TD
    TEST_START["test_trainer()"]
    LOAD_CONFIG["Load BERT config"]
    OVERRIDE_PATHS["Override with dummy data paths"]
    
    subgraph "Test Configuration"
        DUMMY_TRAIN["tests/dummy_data/.../train.csv"]
        DUMMY_TEST["tests/dummy_data/.../test.csv"]
        SMALL_BATCH["batch_size = 2"]
    end
    
    INIT_TRAINER["initialize_trainer()"]
    
    subgraph "Limited Training"
        LIMIT_BATCHES["limit_train_batches=2, limit_val_batches=2"]
        ONE_EPOCH["max_epochs=1"]
        QUICK_FIT["trainer.fit()"]
    end
    
    ACCURACY_CHECK["assert results[0]['test_acc'] > 0.3"]
    
    TEST_START --> LOAD_CONFIG
    LOAD_CONFIG --> OVERRIDE_PATHS
    OVERRIDE_PATHS --> DUMMY_TRAIN
    OVERRIDE_PATHS --> DUMMY_TEST
    OVERRIDE_PATHS --> SMALL_BATCH
    OVERRIDE_PATHS --> INIT_TRAINER
    
    INIT_TRAINER --> LIMIT_BATCHES
    INIT_TRAINER --> ONE_EPOCH
    LIMIT_BATCHES --> QUICK_FIT
    ONE_EPOCH --> QUICK_FIT
    QUICK_FIT --> ACCURACY_CHECK
```

**Sources:** [tests/test_trainer.py:52-68](), [tests/test_trainer.py:11-49]()

## Configuration Integration

The training pipeline is highly configurable through JSON configuration files. Key configuration sections include:

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| `arch.args` | Model architecture parameters | `num_classes`, `model_name_or_path` |
| `dataset` | Dataset configuration | `type`, `args` |
| `optimizer.args` | Optimizer settings | Learning rate, weight decay |
| `batch_size` | Training batch size | Integer value |
| `accumulate_grad_batches` | Gradient accumulation | Integer value |

The configuration system allows for flexible experimentation with different model architectures, datasets, and training parameters without code changes.

**Sources:** [train.py:177](), [train.py:28-30](), [train.py:224]()

---

# Page: Data Loading System

# Data Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [preprocessing_utils.py](preprocessing_utils.py)
- [src/data_loaders.py](src/data_loaders.py)

</details>



## Purpose and Scope

The Data Loading System provides a unified interface for loading and preprocessing data from the three Kaggle Jigsaw toxicity classification challenges. This system handles CSV data ingestion, label normalization, bias weight computation, and dataset preparation for training and evaluation. The system is designed to work seamlessly with PyTorch's data loading mechanisms and supports multiple dataset formats with specialized preprocessing for each challenge type.

For information about the training pipeline that uses these data loaders, see [Training Pipeline](#4.1). For details about model configuration that specifies which data loaders to use, see [Configuration System](#4.3).

## Data Loader Architecture

The data loading system is built around a hierarchical class structure with specialized implementations for each Kaggle challenge dataset.

### Class Hierarchy

```mermaid
graph TD
    subgraph "PyTorch Integration"
        Dataset["torch.utils.data.Dataset"]
        HFDatasets["datasets.Dataset (HuggingFace)"]
    end
    
    subgraph "Base Infrastructure"
        JigsawData["JigsawData"]
        LoadData["load_data()"]
        LoadVal["load_val()"]
        FilterLabels["filter_entry_labels()"]
    end
    
    subgraph "Specialized Data Loaders"
        JigsawDataOriginal["JigsawDataOriginal"]
        JigsawDataBias["JigsawDataBias"] 
        JigsawDataMultilingual["JigsawDataMultilingual"]
    end
    
    subgraph "Challenge Datasets"
        Challenge2018["2018: Toxic Comment Classification"]
        Challenge2019["2019: Unintended Bias"]
        Challenge2020["2020: Multilingual Toxic"]
    end
    
    Dataset --> JigsawData
    HFDatasets --> JigsawData
    
    JigsawData --> LoadData
    JigsawData --> LoadVal
    JigsawData --> FilterLabels
    
    JigsawData --> JigsawDataOriginal
    JigsawData --> JigsawDataBias
    JigsawData --> JigsawDataMultilingual
    
    Challenge2018 --> JigsawDataOriginal
    Challenge2019 --> JigsawDataBias
    Challenge2020 --> JigsawDataMultilingual
```

Sources: [src/data_loaders.py:9-71]()

### Data Processing Pipeline

```mermaid
graph TD
    subgraph "Input Sources"
        CSV1["train_csv_file"]
        CSV2["test_csv_file"]
        CSVList["List[csv_files]"]
    end
    
    subgraph "Data Loading (load_data)"
        ChunkRead["pd.read_csv(chunksize=100000)"]
        ColumnRename["Column Renaming"]
        DataConcat["pd.concat()"]
        TypeConvert["Type Conversion"]
    end
    
    subgraph "Label Processing (filter_entry_labels)"
        ThresholdFilter["Threshold Filtering (0.5)"]
        SoftLabels["Soft Labels Option"]
        MissingHandle["Missing Value Handling"]
    end
    
    subgraph "Dataset Creation"
        PandasDF["pd.DataFrame"]
        HFDataset["datasets.Dataset.from_pandas()"]
        PyTorchDataset["torch.utils.data.Dataset"]
    end
    
    CSV1 --> ChunkRead
    CSV2 --> ChunkRead
    CSVList --> ChunkRead
    
    ChunkRead --> ColumnRename
    ColumnRename --> DataConcat
    DataConcat --> TypeConvert
    
    TypeConvert --> PandasDF
    PandasDF --> HFDataset
    
    HFDataset --> ThresholdFilter
    ThresholdFilter --> SoftLabels
    SoftLabels --> MissingHandle
    
    HFDataset --> PyTorchDataset
```

Sources: [src/data_loaders.py:25-70]()

## Base Data Loader Implementation

The `JigsawData` class provides the foundation for all dataset-specific implementations with common functionality for CSV loading, data processing, and label handling.

### Core Functionality

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `__init__` | Initialize data loader | Train/test mode selection, file loading |
| `load_data` | Load CSV data | Chunked reading, column normalization, multi-file support |
| `load_val` | Load validation data | Optional label addition, test set processing |
| `filter_entry_labels` | Process labels | Threshold filtering, soft labels, missing value handling |

### Column Name Normalization

The system automatically normalizes column names across different dataset formats:

```python
change_names = {
    "target": "toxicity",
    "toxic": "toxicity", 
    "identity_hate": "identity_attack",
    "severe_toxic": "severe_toxicity",
}
```

This ensures consistent column naming regardless of the source dataset format.

Sources: [src/data_loaders.py:9-71]()

## Specialized Data Loader Implementations

### JigsawDataOriginal

Handles the 2018 Toxic Comment Classification Challenge dataset with basic toxicity classification.

```mermaid
graph TD
    subgraph "JigsawDataOriginal"
        Init["__init__(classes=['toxic'])"]
        GetItem["__getitem__()"]
        TextID["text_id extraction"]
        CommentText["comment_text processing"]
        MultiTarget["multi_target tensor creation"]
    end
    
    subgraph "Output Format"
        Text["text: str"]
        Meta["meta: dict"]
        Target["multi_target: torch.tensor(int32)"]
        ID["text_id: str"]
    end
    
    Init --> GetItem
    GetItem --> TextID
    GetItem --> CommentText
    GetItem --> MultiTarget
    
    GetItem --> Text
    GetItem --> Meta
    Meta --> Target
    Meta --> ID
```

**Key Characteristics:**
- Default classes: `["toxic"]`
- Simple binary/multi-label classification
- Returns integer tensors for targets
- Uses `comment_text` field directly

Sources: [src/data_loaders.py:73-106]()

### JigsawDataBias

Handles the 2019 Unintended Bias in Toxicity Classification dataset with bias mitigation features.

```mermaid
graph TD
    subgraph "JigsawDataBias Features"
        BiasWeights["compute_weigths()"]
        SoftLabels["Soft Labels Support"]
        IdentityClasses["Identity Group Detection"]
        MultiLang["Multi-language Support"]
        WeightedLoss["Weighted Loss Computation"]
    end
    
    subgraph "Weight Computation Strategy"
        SubgroupBool["Subgroup Detection (>=0.5)"]
        PositiveBool["Toxicity Detection (>=0.5)"]
        BaseWeight["Base Weight: 0.25"]
        BiasBoost["+0.25 for Background+/Subgroup-"]
        SubgroupBoost["+0.25 for Any Subgroup"]
    end
    
    subgraph "Text Processing Priority"
        Translated["entry['translated']"]
        CommentEN["entry['comment_text_en']"]
        CommentText["entry['comment_text']"]
    end
    
    BiasWeights --> SubgroupBool
    BiasWeights --> PositiveBool
    SubgroupBool --> BaseWeight
    PositiveBool --> BiasBoost
    SubgroupBool --> SubgroupBoost
    
    MultiLang --> Translated
    Translated --> CommentEN
    CommentEN --> CommentText
```

**Key Features:**
- Supports both toxicity and identity classes
- Computes sophisticated bias weights during training
- Float32 tensors for soft label support
- Multi-language text processing with fallback hierarchy
- Separate loss weights for toxicity vs identity classification

**Bias Weight Formula:**
- Base weight: 0.25 for all samples
- Additional 0.25 for background positive or subgroup negative samples
- Additional 0.25 for any subgroup mention

Sources: [src/data_loaders.py:108-186]()

### JigsawDataMultilingual

Handles the 2020 Multilingual Toxic Comment Classification dataset.

```mermaid
graph TD
    subgraph "JigsawDataMultilingual"
        MLInit["__init__(classes=['toxic'])"]
        MLGetItem["__getitem__()"]
        MLTextProcess["Multi-language Text Processing"]
        MLTarget["Binary Target Creation"]
    end
    
    subgraph "Text Selection Logic"
        CheckTranslated["Check 'translated' field"]
        CheckEN["Check 'comment_text_en'"]
        CheckOriginal["Use 'comment_text'"]
    end
    
    subgraph "Target Processing"
        ThresholdCheck["value >= 0.5 ? 1 : 0"]
        Int32Tensor["torch.tensor(int32)"]
    end
    
    MLInit --> MLGetItem
    MLGetItem --> MLTextProcess
    MLGetItem --> MLTarget
    
    MLTextProcess --> CheckTranslated
    CheckTranslated --> CheckEN
    CheckEN --> CheckOriginal
    
    MLTarget --> ThresholdCheck
    ThresholdCheck --> Int32Tensor
```

**Key Characteristics:**
- Simplified binary classification (no bias weights)
- Multi-language support with text field priority
- Integer tensors for hard labels
- Single `target` field instead of `multi_target`

Sources: [src/data_loaders.py:188-219]()

## Data Preprocessing Utilities

The `preprocessing_utils.py` module provides additional data preparation functions used alongside the data loaders.

### Utility Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `update_test` | Combine test and labels CSV files | Merges separate test/label files into single dataset |
| `create_val_set` | Generate validation split | Creates validation set from training data |

### Test Data Combination Workflow

```mermaid
graph TD
    subgraph "update_test() Function"
        TestCSV["test.csv"]
        LabelsCSV["test_labels.csv"]
        LoadTest["pd.read_csv(test_csv)"]
        LoadLabels["pd.read_csv(labels_csv)"]
        MergeColumns["Merge label columns"]
        RenameContent["Rename 'content' to 'comment_text'"]
        SaveUpdated["Save to *_updated.csv"]
    end
    
    TestCSV --> LoadTest
    LabelsCSV --> LoadLabels
    LoadTest --> MergeColumns
    LoadLabels --> MergeColumns
    MergeColumns --> RenameContent
    RenameContent --> SaveUpdated
```

### Validation Set Creation

The `create_val_set` function implements stratified splitting:
- Uses fixed random seed (0) for reproducibility
- Filters out samples with `toxic == -1` 
- Default validation fraction: 10%
- Saves validation set to `val.csv`

Sources: [preprocessing_utils.py:15-44]()

## Integration with Training System

The data loaders integrate with the training pipeline through standardized interfaces and return formats.

### Expected Return Format

All data loaders return a tuple `(text, meta)` where:

| Component | Type | Contents |
|-----------|------|----------|
| `text` | `str` | Input text for model processing |
| `meta` | `dict` | Metadata including targets, weights, IDs |

### Metadata Fields by Loader

| Loader | Target Field | Target Type | Additional Fields |
|--------|--------------|-------------|-------------------|
| `JigsawDataOriginal` | `multi_target` | `torch.int32` | `text_id` |
| `JigsawDataBias` | `multi_target` | `torch.float32` | `text_id`, `weights`, `weights1` |
| `JigsawDataMultilingual` | `target` | `torch.int32` | `text_id` |

### Training Integration Pattern

```mermaid
graph TD
    subgraph "Training Pipeline"
        ConfigLoad["Load JSON Config"]
        DataLoaderInit["Initialize Data Loader"]
        PyTorchLoader["DataLoader Wrapper"]
        TrainingLoop["Training Loop"]
    end
    
    subgraph "Data Loader Selection"
        CheckDataset["dataset_type"]
        OriginalLoader["JigsawDataOriginal"]
        BiasLoader["JigsawDataBias"] 
        MultilingualLoader["JigsawDataMultilingual"]
    end
    
    ConfigLoad --> DataLoaderInit
    DataLoaderInit --> CheckDataset
    CheckDataset --> OriginalLoader
    CheckDataset --> BiasLoader
    CheckDataset --> MultilingualLoader
    
    OriginalLoader --> PyTorchLoader
    BiasLoader --> PyTorchLoader
    MultilingualLoader --> PyTorchLoader
    PyTorchLoader --> TrainingLoop
```

Sources: [src/data_loaders.py:94-218]()

The data loading system provides a robust foundation for toxicity classification model training across multiple dataset formats and challenge requirements, with specialized handling for bias mitigation and multilingual support.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/Multilingual_toxic_comment_classification_XLMR.json](configs/Multilingual_toxic_comment_classification_XLMR.json)
- [configs/Toxic_comment_classification_ALBERT.json](configs/Toxic_comment_classification_ALBERT.json)
- [configs/Toxic_comment_classification_BERT.json](configs/Toxic_comment_classification_BERT.json)

</details>



## Purpose and Scope

The Configuration System in Detoxify provides a declarative JSON-based approach to define training parameters, model architectures, dataset specifications, and optimization settings. This system enables reproducible experiments and easy modification of training setups without code changes.

This document covers the JSON configuration files located in the `configs/` directory and how they integrate with the training pipeline. For information about the actual training process that uses these configurations, see [Training Pipeline](#4.1). For details about the data loading classes referenced in configurations, see [Data Loading System](#4.2).

## Configuration File Structure

The configuration system uses JSON files that define four main sections: basic training parameters, architecture specification, dataset configuration, and optimizer settings.

### Core Configuration Schema

```mermaid
graph TD
    ConfigFile["JSON Configuration File"]
    
    subgraph "Top-Level Structure"
        Name["name"]
        GPU["n_gpu"]
        Batch["batch_size"]
        Accum["accumulate_grad_batches"]  
        Loss["loss"]
    end
    
    subgraph "Architecture Section"
        ArchType["arch.type"]
        ArchArgs["arch.args"]
        NumClasses["num_classes"]
        ModelType["model_type"]
        ModelName["model_name"]
        TokenizerName["tokenizer_name"]
    end
    
    subgraph "Dataset Section"
        DataType["dataset.type"]
        DataArgs["dataset.args"]
        TrainCSV["train_csv_file"]
        TestCSV["test_csv_file"]
        Classes["classes"]
        IdentityClasses["identity_classes"]
    end
    
    subgraph "Optimizer Section"
        OptType["optimizer.type"]
        OptArgs["optimizer.args"]
        LR["lr"]
        WeightDecay["weight_decay"]
        Amsgrad["amsgrad"]
    end
    
    ConfigFile --> Name
    ConfigFile --> GPU
    ConfigFile --> Batch
    ConfigFile --> Accum
    ConfigFile --> Loss
    
    ConfigFile --> ArchType
    ArchType --> ArchArgs
    ArchArgs --> NumClasses
    ArchArgs --> ModelType
    ArchArgs --> ModelName
    ArchArgs --> TokenizerName
    
    ConfigFile --> DataType
    DataType --> DataArgs
    DataArgs --> TrainCSV
    DataArgs --> TestCSV
    DataArgs --> Classes
    DataArgs --> IdentityClasses
    
    ConfigFile --> OptType
    OptType --> OptArgs
    OptArgs --> LR
    OptArgs --> WeightDecay
    OptArgs --> Amsgrad
```

**Sources:** [configs/Toxic_comment_classification_BERT.json:1-40](), [configs/Multilingual_toxic_comment_classification_XLMR.json:1-68](), [configs/Toxic_comment_classification_ALBERT.json:1-40]()

## Architecture Configuration

The `arch` section defines the transformer model architecture and its parameters. Each architecture type maps to specific Hugging Face model implementations.

### Supported Architecture Types

| Architecture Type | Model Implementation | Use Case |
|------------------|---------------------|-----------|
| `BERT` | `BertForSequenceClassification` | Original toxicity classification |
| `ALBERT` | `AlbertForSequenceClassification` | Lightweight toxicity classification |
| `XLMRoberta` | `XLMRobertaForSequenceClassification` | Multilingual toxicity classification |

### Architecture Parameters

```mermaid
graph LR
    subgraph "BERT Configuration"
        BertType["type: BERT"]
        BertModel["model_type: bert-base-uncased"]
        BertClass["model_name: BertForSequenceClassification"]
        BertToken["tokenizer_name: BertTokenizer"]
        BertClasses["num_classes: 6"]
    end
    
    subgraph "ALBERT Configuration"
        AlbertType["type: ALBERT"] 
        AlbertModel["model_type: albert-base-v2"]
        AlbertClass["model_name: AlbertForSequenceClassification"]
        AlbertToken["tokenizer_name: AlbertTokenizer"]
        AlbertClasses["num_classes: 6"]
    end
    
    subgraph "XLM-R Configuration"
        XLMType["type: XLMRoberta"]
        XLMModel["model_type: xlm-roberta-base"]
        XLMClass["model_name: XLMRobertaForSequenceClassification"] 
        XLMToken["tokenizer_name: XLMRobertaTokenizer"]
        XLMClasses["num_classes: 16"]
    end
```

The `num_classes` parameter varies based on the target task:
- **6 classes**: Basic toxicity classification (original models)
- **16 classes**: Extended toxicity with identity bias detection (7 toxicity + 9 identity classes)

**Sources:** [configs/Toxic_comment_classification_BERT.json:7-15](), [configs/Toxic_comment_classification_ALBERT.json:7-15](), [configs/Multilingual_toxic_comment_classification_XLMR.json:7-15]()

## Dataset Configuration

The `dataset` section specifies which data loader class to use and its parameters. The system supports different dataset types for various Kaggle challenges.

### Dataset Types and Classes

```mermaid
graph TD
    subgraph "JigsawDataOriginal"
        JDO_Type["type: JigsawDataOriginal"]
        JDO_Train["train_csv_file: single file"]
        JDO_Test["test_csv_file: single file"]
        JDO_Classes["classes: 6 toxicity types"]
    end
    
    subgraph "JigsawDataBias" 
        JDB_Type["type: JigsawDataBias"]
        JDB_Train["train_csv_file: array of files"]
        JDB_Test["test_csv_file: array of files"] 
        JDB_Classes["classes: 7 toxicity types"]
        JDB_Identity["identity_classes: 9 identity groups"]
        JDB_Weight["loss_weight: 0.75"]
    end
    
    subgraph "Toxicity Classes"
        TC1["toxicity"]
        TC2["severe_toxicity"]
        TC3["obscene"]
        TC4["threat"]
        TC5["insult"]
        TC6["identity_attack"]
        TC7["sexual_explicit"]
    end
    
    subgraph "Identity Classes"
        IC1["male"]
        IC2["female"]
        IC3["homosexual_gay_or_lesbian"]
        IC4["christian"]
        IC5["jewish"]
        IC6["muslim"]
        IC7["black"]
        IC8["white"]
        IC9["psychiatric_or_mental_illness"]
    end
    
    JDO_Classes --> TC1
    JDO_Classes --> TC2
    JDO_Classes --> TC3
    JDO_Classes --> TC4
    JDO_Classes --> TC5
    JDO_Classes --> TC6
    
    JDB_Classes --> TC1
    JDB_Classes --> TC2
    JDB_Classes --> TC3
    JDB_Classes --> TC4
    JDB_Classes --> TC5
    JDB_Classes --> TC6
    JDB_Classes --> TC7
    
    JDB_Identity --> IC1
    JDB_Identity --> IC2
    JDB_Identity --> IC3
    JDB_Identity --> IC4
    JDB_Identity --> IC5
    JDB_Identity --> IC6
    JDB_Identity --> IC7
    JDB_Identity --> IC8
    JDB_Identity --> IC9
```

### Dataset Configuration Patterns

**Single Dataset (Original Challenge):**
- Uses `JigsawDataOriginal` for basic toxicity classification
- Single training and validation CSV files
- 6 toxicity classes: `toxicity`, `severe_toxicity`, `obscene`, `threat`, `insult`, `identity_attack`

**Multiple Datasets (Bias/Multilingual Challenges):**
- Uses `JigsawDataBias` for bias-aware and multilingual training
- Array of training files supporting multiple languages and datasets
- 7 toxicity classes plus 9 identity classes for bias detection
- `loss_weight` parameter for balancing multi-task learning

**Sources:** [configs/Toxic_comment_classification_BERT.json:16-31](), [configs/Multilingual_toxic_comment_classification_XLMR.json:16-59](), [configs/Toxic_comment_classification_ALBERT.json:16-31]()

## Training Parameters

The configuration system defines core training hyperparameters that control the training process behavior.

### Training Parameter Categories

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `n_gpu` | Number of GPUs for training | `1` |
| `batch_size` | Samples per batch | `10`, `30` |
| `accumulate_grad_batches` | Gradient accumulation steps | `3`, `4` |
| `loss` | Loss function type | `"binary_cross_entropy"` |

### Optimizer Configuration

```mermaid
graph LR
    subgraph "Adam Optimizer Settings"
        OptType["type: Adam"]
        LearningRate["lr: learning rate"]
        WeightDecay["weight_decay: regularization"]
        Amsgrad["amsgrad: true"]
    end
    
    subgraph "Learning Rate Values"
        BERT_LR["BERT: 3e-5"]
        ALBERT_LR["ALBERT: 3e-5"] 
        XLM_LR["XLM-R: 3e-6"]
    end
    
    subgraph "Weight Decay Values"
        BERT_WD["BERT: 3e-6"]
        ALBERT_WD["ALBERT: 3e-6"]
        XLM_WD["XLM-R: 3e-7"]
    end
    
    LearningRate --> BERT_LR
    LearningRate --> ALBERT_LR
    LearningRate --> XLM_LR
    
    WeightDecay --> BERT_WD
    WeightDecay --> ALBERT_WD
    WeightDecay --> XLM_WD
```

The multilingual XLM-RoBERTa model uses a lower learning rate (`3e-6`) and weight decay (`3e-7`) compared to BERT and ALBERT models, reflecting the larger model size and training stability requirements.

**Sources:** [configs/Toxic_comment_classification_BERT.json:32-40](), [configs/Multilingual_toxic_comment_classification_XLMR.json:60-68](), [configs/Toxic_comment_classification_ALBERT.json:32-40]()

## Configuration Usage in Training Pipeline

The configuration files integrate with the training system through a structured loading and instantiation process.

### Configuration to Code Entity Mapping

```mermaid
graph TD
    subgraph "Configuration Files"
        BertConfig["Toxic_comment_classification_BERT.json"]
        AlbertConfig["Toxic_comment_classification_ALBERT.json"]
        XLMRConfig["Multilingual_toxic_comment_classification_XLMR.json"]
    end
    
    subgraph "Training Script"
        TrainPy["train.py"]
        ConfigLoader["config_loader"]
    end
    
    subgraph "Model Classes"
        ToxicClassifier["ToxicClassifier"]
        BertClass["BertForSequenceClassification"]
        AlbertClass["AlbertForSequenceClassification"]
        XLMRClass["XLMRobertaForSequenceClassification"]
    end
    
    subgraph "Dataset Classes"
        JigsawOriginal["JigsawDataOriginal"]
        JigsawBias["JigsawDataBias"]
    end
    
    subgraph "Optimizer Classes"
        AdamOpt["torch.optim.Adam"]
    end
    
    BertConfig --> ConfigLoader
    AlbertConfig --> ConfigLoader
    XLMRConfig --> ConfigLoader
    
    ConfigLoader --> TrainPy
    TrainPy --> ToxicClassifier
    
    ToxicClassifier --> BertClass
    ToxicClassifier --> AlbertClass
    ToxicClassifier --> XLMRClass
    
    TrainPy --> JigsawOriginal
    TrainPy --> JigsawBias
    
    TrainPy --> AdamOpt
```

### Configuration Loading Process

The training system uses the configuration files to:

1. **Instantiate Model Architecture**: The `arch.type` and `arch.args` sections determine which transformer model class to load
2. **Configure Dataset Loader**: The `dataset.type` and `dataset.args` sections specify which data loader class to instantiate
3. **Set Training Parameters**: Batch size, GPU count, and gradient accumulation settings control training behavior
4. **Initialize Optimizer**: The `optimizer` section creates the Adam optimizer with specified hyperparameters

### Model Variant Configuration Summary

| Model Variant | Config File | Architecture | Dataset Type | Classes |
|---------------|-------------|--------------|--------------|---------|
| `original` | `Toxic_comment_classification_BERT.json` | BERT | `JigsawDataOriginal` | 6 |
| `original-small` | `Toxic_comment_classification_ALBERT.json` | ALBERT | `JigsawDataOriginal` | 6 |
| `multilingual` | `Multilingual_toxic_comment_classification_XLMR.json` | XLM-RoBERTa | `JigsawDataBias` | 16 |

**Sources:** [configs/Toxic_comment_classification_BERT.json:1-40](), [configs/Multilingual_toxic_comment_classification_XLMR.json:1-68](), [configs/Toxic_comment_classification_ALBERT.json:1-40]()

---

# Page: Model Evaluation and Metrics

# Model Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model_eval/compute_bias_metric.py](model_eval/compute_bias_metric.py)
- [model_eval/compute_language_breakdown.py](model_eval/compute_language_breakdown.py)
- [model_eval/evaluate.py](model_eval/evaluate.py)
- [model_eval/utils.py](model_eval/utils.py)

</details>



This document covers the comprehensive evaluation system used to assess model performance across different dimensions of toxicity classification. The evaluation framework provides specialized metrics for general performance, bias assessment, and multilingual capabilities, corresponding to the three main model variants in Detoxify.

For information about the training process that produces the models being evaluated, see [Training Pipeline](#4.1). For details about the model variants themselves, see [Available Models](#3.3).

## Overview

The evaluation system consists of three main components that address different aspects of model performance:

- **General Evaluation**: ROC AUC computation across all toxicity classes
- **Bias Evaluation**: Identity-based fairness metrics for bias detection
- **Multilingual Evaluation**: Language-specific performance breakdown

Each evaluation component is designed to work with specific model variants and their corresponding datasets from the Kaggle toxicity classification challenges.

```mermaid
graph TD
    subgraph "Model Variants"
        M1[original]
        M2[unbiased] 
        M3[multilingual]
    end
    
    subgraph "Evaluation Scripts"
        E1[evaluate.py]
        E2[compute_bias_metric.py]
        E3[compute_language_breakdown.py]
    end
    
    subgraph "Test Datasets"
        D1["Original Test Set"]
        D2["test_private_expanded.csv"]
        D3["updated_test.csv"]
    end
    
    subgraph "Metrics Output"
        O1["ROC AUC per class<br/>Mean AUC"]
        O2["Subgroup AUC<br/>BPSN/BNSP AUC<br/>Final Bias Score"]
        O3["Language-specific AUC<br/>Performance Breakdown"]
    end
    
    M1 --> E1
    M2 --> E1
    M2 --> E2
    M3 --> E1
    M3 --> E3
    
    E1 --> D1
    E2 --> D2
    E3 --> D3
    
    E1 --> O1
    E2 --> O2
    E3 --> O3
```

Sources: [model_eval/evaluate.py:1-127](), [model_eval/compute_bias_metric.py:1-125](), [model_eval/compute_language_breakdown.py:1-60]()

## General Model Evaluation

The primary evaluation script `evaluate.py` provides comprehensive performance assessment for all model variants. The `test_classifier` function loads a trained model checkpoint and evaluates it against test data.

### Core Evaluation Process

The evaluation workflow follows these steps:

1. **Model Loading**: Load the `ToxicClassifier` with the specified configuration
2. **Checkpoint Restoration**: Restore model weights from the provided checkpoint
3. **Data Processing**: Create test data loader using the appropriate dataset class
4. **Prediction Generation**: Forward pass through the model with sigmoid activation
5. **Metrics Computation**: Calculate ROC AUC scores for each toxicity class

```mermaid
graph TD
    subgraph "test_classifier Function"
        A[ToxicClassifier] --> B[torch.load checkpoint]
        B --> C[model.load_state_dict]
        C --> D[model.eval]
        D --> E[DataLoader creation]
        E --> F[Forward pass loop]
        F --> G[torch.sigmoid]
        G --> H[ROC AUC computation]
        H --> I[Results dictionary]
    end
    
    subgraph "Configuration"
        CFG[config.json] --> A
        DS[test_csv_file] --> E
    end
    
    subgraph "Output Structure"
        I --> J["scores: predictions"]
        I --> K["targets: ground truth"]  
        I --> L["auc_scores: per class"]
        I --> M["mean_auc: overall"]
        I --> N["ids: text identifiers"]
    end
```

Sources: [model_eval/evaluate.py:17-83]()

### Metrics Computation

The evaluation system computes ROC AUC scores for each toxicity class individually, handling missing labels appropriately:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Per-class AUC | ROC AUC for each toxicity category | [model_eval/evaluate.py:60-71]() |
| Mean AUC | Average across all valid AUC scores | [model_eval/evaluate.py:73]() |
| Binary Classification | Threshold-based predictions at 0.5 | [model_eval/evaluate.py:54-55]() |

The system handles edge cases where only one class is present in the test data by setting AUC to NaN and issuing appropriate warnings.

Sources: [model_eval/evaluate.py:58-83]()

### Command Line Interface

The evaluation script provides a command-line interface for running evaluations:

```bash
python model_eval/evaluate.py \
    --config path/to/config.json \
    --checkpoint path/to/model.ckpt \
    --test_csv path/to/test.csv \
    --device cuda:0
```

Results are automatically saved to a JSON file with the naming convention `{checkpoint_name}_results_{test_set_name}.json`.

Sources: [model_eval/evaluate.py:86-127]()

## Bias Evaluation Metrics

The bias evaluation system in `compute_bias_metric.py` implements the metrics used in the Kaggle Unintended Bias in Toxicity Classification challenge. This evaluation is specifically designed for the `unbiased` model variant.

### Identity Subgroups

The bias evaluation focuses on these identity categories:

```python
IDENTITY_COLUMNS = [
    "male", "female", "homosexual_gay_or_lesbian",
    "christian", "jewish", "muslim", 
    "black", "white", "psychiatric_or_mental_illness"
]
```

### Bias Metrics

The system computes three key bias metrics for each identity subgroup:

| Metric | Purpose | Function |
|--------|---------|----------|
| Subgroup AUC | Performance within each identity group | `compute_subgroup_auc` |
| BPSN AUC | Background Positive, Subgroup Negative detection | `compute_bpsn_auc` |
| BNSP AUC | Background Negative, Subgroup Positive detection | `compute_bnsp_auc` |

```mermaid
graph TD
    subgraph "Bias Metric Computation"
        A[Dataset] --> B[compute_bias_metrics_for_model]
        B --> C[Subgroup AUC]
        B --> D[BPSN AUC] 
        B --> E[BNSP AUC]
        
        C --> F[power_mean calculation]
        D --> F
        E --> F
        
        F --> G[get_final_metric]
        H[Overall AUC] --> G
        G --> I[Final Bias Score]
    end
    
    subgraph "BPSN Logic"
        J["Subgroup Negative Examples"] --> K[compute_bpsn_auc]
        L["Non-subgroup Positive Examples"] --> K
    end
    
    subgraph "BNSP Logic" 
        M["Subgroup Positive Examples"] --> N[compute_bnsp_auc]
        O["Non-subgroup Negative Examples"] --> N
    end
```

Sources: [model_eval/compute_bias_metric.py:26-39](), [model_eval/compute_bias_metric.py:10-24]()

### Final Bias Score

The final bias metric combines all three AUC types using a power mean with exponent -5, emphasizing poor performance on any subgroup:

```python
def get_final_metric(bias_df, overall_auc, POWER=-5, OVERALL_MODEL_WEIGHT=0.25):
    bias_score = np.average([
        power_mean(bias_df[SUBGROUP_AUC], POWER),
        power_mean(bias_df[BPSN_AUC], POWER), 
        power_mean(bias_df[BNSP_AUC], POWER)
    ])
    return (OVERALL_MODEL_WEIGHT * overall_auc) + ((1 - OVERALL_MODEL_WEIGHT) * bias_score)
```

This weighting scheme ensures that 25% of the final score comes from overall model performance and 75% from bias-specific metrics.

Sources: [model_eval/compute_bias_metric.py:63-72]()

## Multilingual Evaluation

The multilingual evaluation system in `compute_language_breakdown.py` assesses model performance across different languages for the `multilingual` model variant.

### Supported Languages

The evaluation covers six languages from the multilingual toxicity dataset:

```python
LANGS = ["es", "fr", "pt", "ru", "it", "tr"]  # Spanish, French, Portuguese, Russian, Italian, Turkish
```

### Language-Specific Metrics

The system computes subgroup AUC for each language, treating each language as a distinct subgroup:

```mermaid
graph TD
    subgraph "Language Breakdown Process"
        A[updated_test.csv] --> B[convert_dataframe_to_bool]
        B --> C["Create language columns"]
        C --> D[compute_lang_metrics_for_model]
        D --> E["Per-language AUC"]
        E --> F[lang_breakdown.csv]
    end
    
    subgraph "Language Columns"
        G["df.lang == 'es'"] --> H[es_column]
        I["df.lang == 'fr'"] --> J[fr_column]
        K["...other languages"] --> L[other_columns]
    end
```

Sources: [model_eval/compute_language_breakdown.py:8-26]()

The results are saved as a CSV file showing performance breakdown by language, allowing identification of languages where the model performs poorly.

Sources: [model_eval/compute_language_breakdown.py:28-41]()

## Utility Functions

The `utils.py` module provides core utility functions used across all evaluation scripts:

### AUC Computation

```python
def compute_auc(y_true, y_pred):
    try:
        return roc_auc_score(y_true, y_pred)
    except ValueError:
        return np.nan

def compute_subgroup_auc(df, subgroup, label, model_name):
    subgroup_examples = df[df[subgroup]]
    return compute_auc(subgroup_examples[label], subgroup_examples[model_name])
```

These functions provide robust AUC computation with error handling for edge cases like single-class datasets.

Sources: [model_eval/utils.py:1-15]()

## Evaluation Workflow

The complete evaluation workflow for a trained model involves running multiple evaluation scripts depending on the model variant:

```mermaid
graph TD
    subgraph "Model Training Complete"
        A[model.ckpt] --> B[config.json]
    end
    
    subgraph "General Evaluation"
        B --> C[evaluate.py]
        C --> D[results.json]
    end
    
    subgraph "Specialized Evaluation"
        E{Model Type?}
        D --> E
        E -->|unbiased| F[compute_bias_metric.py]
        E -->|multilingual| G[compute_language_breakdown.py]
        E -->|original| H[Standard metrics only]
        
        F --> I[Bias metrics output]
        G --> J[Language breakdown CSV]
    end
    
    subgraph "Final Assessment"
        I --> K[Model performance report]
        J --> K
        H --> K
    end
```

Sources: [model_eval/evaluate.py:86-127](), [model_eval/compute_bias_metric.py:74-89](), [model_eval/compute_language_breakdown.py:28-41]()

This comprehensive evaluation system ensures that each model variant is assessed using appropriate metrics that align with its intended use case and training objectives.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [run_prediction.py](run_prediction.py)

</details>



## Purpose and Scope

This document covers the command-line interface tools and utilities provided by the Detoxify library for running toxicity predictions and data processing operations from the terminal. The CLI provides an alternative access method to the core Detoxify functionality without requiring Python programming knowledge.

For detailed information about the prediction CLI script, see [Prediction CLI](#5.1). For documentation of additional utility scripts, see [Utility Scripts](#5.2). For information about accessing Detoxify through Python code, see [Core Library](#2).

## CLI Architecture Overview

The command-line interface serves as one of three primary access methods to the Detoxify system, alongside the Python package API and PyTorch Hub integration. The CLI tools provide direct access to the core `Detoxify` class functionality through terminal commands.

### CLI System Integration

```mermaid
graph TD
    subgraph "External Access"
        User["CLI User"]
        Terminal["Terminal/Shell"]
    end
    
    subgraph "CLI Layer"
        RunPred["run_prediction.py"]
        ArgParser["argparse.ArgumentParser"]
        Utils["Utility Scripts"]
    end
    
    subgraph "Core Integration"
        DetoxifyClass["Detoxify Class"]
        ModelLoad["Model Loading"]
        Prediction["predict() method"]
    end
    
    subgraph "Input/Output"
        TextInput["Text Input"]
        FileInput[".txt File Input"]
        PandasDF["pandas.DataFrame"]
        CSVOutput[".csv Output"]
    end
    
    User --> Terminal
    Terminal --> RunPred
    RunPred --> ArgParser
    ArgParser --> DetoxifyClass
    DetoxifyClass --> ModelLoad
    DetoxifyClass --> Prediction
    
    TextInput --> RunPred
    FileInput --> RunPred
    RunPred --> PandasDF
    PandasDF --> CSVOutput
    
    Utils --> DetoxifyClass
```

The CLI architecture provides a streamlined interface where command-line arguments are parsed and passed directly to the core `Detoxify` class, maintaining consistency with the library's Python API while offering terminal-based accessibility.

**Sources:** [run_prediction.py:1-105]()

## Command-Line Prediction Workflow

The primary CLI workflow centers around the `run_prediction.py` script, which handles the complete prediction pipeline from input processing to output generation.

### Prediction Pipeline Components

```mermaid
graph TD
    subgraph "Input Processing"
        LoadInputText["load_input_text()"]
        FileCheck["os.path.isfile()"]
        TextValidation["Input Type Validation"]
    end
    
    subgraph "Model Loading"
        ModelNamePath["model_name vs from_ckpt"]
        DetoxifyInit["Detoxify(model_name, device)"]
        CheckpointLoad["Detoxify(checkpoint=from_ckpt)"]
    end
    
    subgraph "Inference Execution"
        PredictMethod["model.predict(text)"]
        ResultsProcessing["Results Processing"]
    end
    
    subgraph "Output Generation"
        PandasDataFrame["pd.DataFrame()"]
        DisplayResults["print(res_df)"]
        CSVSave["res_df.to_csv()"]
    end
    
    LoadInputText --> FileCheck
    FileCheck --> TextValidation
    TextValidation --> ModelNamePath
    
    ModelNamePath --> DetoxifyInit
    ModelNamePath --> CheckpointLoad
    
    DetoxifyInit --> PredictMethod
    CheckpointLoad --> PredictMethod
    
    PredictMethod --> ResultsProcessing
    ResultsProcessing --> PandasDataFrame
    PandasDataFrame --> DisplayResults
    PandasDataFrame --> CSVSave
```

The workflow implements a clear separation of concerns, with dedicated functions for input validation, model loading, inference execution, and output formatting.

**Sources:** [run_prediction.py:8-44]()

## Available CLI Tools

The command-line interface provides several tools for different aspects of toxicity detection and model management:

| Tool | Purpose | Primary Function | Input Types |
|------|---------|------------------|-------------|
| `run_prediction.py` | Toxicity classification | Text analysis and scoring | Text strings, .txt files |
| Utility Scripts | Data processing and conversion | Various preprocessing tasks | Dataset-specific formats |

### Supported Model Loading Methods

The CLI supports two distinct model loading approaches:

| Method | Parameter | Description | Use Case |
|--------|-----------|-------------|----------|
| Pre-trained Models | `--model_name` | Load from available model variants | Standard toxicity detection |
| Custom Checkpoints | `--from_ckpt_path` | Load from checkpoint file | Custom trained models |

**Available Model Names:**
- `original`: Basic toxicity classification
- `unbiased`: Bias-aware toxicity detection  
- `multilingual`: Multi-language support

**Sources:** [run_prediction.py:47-104]()

## Command-Line Arguments Structure

The primary CLI script implements a comprehensive argument parsing system using Python's `argparse` module:

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input` | `str` | Required | Text input or path to .txt file |
| `--model_name` | `str` | `"unbiased"` | Pre-trained model variant |
| `--device` | `str` | `"cpu"` | Computation device (cpu/cuda) |
| `--from_ckpt_path` | `str` | `None` | Path to model checkpoint |
| `--save_to` | `str` | `None` | Output file destination |

### Argument Validation Logic

The CLI implements strict validation rules to ensure proper usage:

- Mutual exclusivity between `model_name` and `from_ckpt_path`
- Model name validation against supported variants
- File existence verification for checkpoint paths
- Input type validation for text or file inputs

**Sources:** [run_prediction.py:49-96]()

## Integration Points

The CLI tools integrate seamlessly with the broader Detoxify ecosystem through several key connection points:

### Core Library Integration

- Direct instantiation of `Detoxify` class instances
- Access to all model variants available through the Python API
- Consistent prediction output format with library methods

### Device Management

- Support for CPU and GPU device placement
- Automatic device detection and configuration
- Compatible with PyTorch device management conventions

### Output Compatibility

- Results formatted as `pandas.DataFrame` objects
- CSV export functionality for further analysis
- Consistent precision formatting (5 decimal places)

**Sources:** [run_prediction.py:23-44]()

---

# Page: Prediction CLI

# Prediction CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [run_prediction.py](run_prediction.py)

</details>



This document covers the command-line interface for running toxicity predictions using Detoxify models. The prediction CLI provides a standalone script that allows users to classify text for toxicity without writing Python code directly.

The CLI is implemented in [run_prediction.py]() and serves as a command-line wrapper around the core `Detoxify` class. For information about the underlying Detoxify class API, see [Core Library](#2). For other command-line utilities, see [Utility Scripts](#5.2).

## Purpose and Architecture

The prediction CLI enables batch processing of text through a simple command-line interface. It supports both individual text strings and text files as input, with flexible output options including console display and CSV export.

### CLI Workflow and Function Architecture

```mermaid
graph TD
    CLI["run_prediction.py main()"] --> ARGPARSE["argparse.ArgumentParser"]
    ARGPARSE --> VALIDATE["Arguments Validation"]
    VALIDATE --> LOADTEXT["load_input_text()"]
    VALIDATE --> LOADMODEL["Model Loading"]
    
    LOADTEXT --> TEXTCHECK{"Input Type Check"}
    TEXTCHECK -->|"File Path"| READFILE["Read .txt file"]
    TEXTCHECK -->|"String"| USESTRING["Use string directly"]
    READFILE --> TEXTLIST["List of strings"]
    USESTRING --> TEXTSTRING["Single string"]
    
    LOADMODEL --> MODELCHECK{"Model Source"}
    MODELCHECK -->|"model_name"| HUBMODEL["Detoxify(model_name)"]
    MODELCHECK -->|"from_ckpt_path"| CKPTMODEL["Detoxify(checkpoint=path)"]
    
    HUBMODEL --> PREDICT["model.predict()"]
    CKPTMODEL --> PREDICT
    TEXTLIST --> PREDICT
    TEXTSTRING --> PREDICT
    
    PREDICT --> RESULTS["Prediction Results Dict"]
    RESULTS --> DATAFRAME["pd.DataFrame(results)"]
    DATAFRAME --> DISPLAY["print(res_df)"]
    DATAFRAME --> SAVE["Optional CSV Export"]
```

Sources: [run_prediction.py:47-104]()

### Input Processing Pipeline

```mermaid
graph TD
    INPUT["--input argument"] --> LOADFUNC["load_input_text()"]
    LOADFUNC --> TYPECHECK{"isinstance(input_obj, str)"}
    
    TYPECHECK -->|"True"| FILECHECK{"os.path.isfile()"}
    FILECHECK -->|"True"| EXTENSION{"endswith('.txt')"}
    FILECHECK -->|"False"| STRINGMODE["Return as string"]
    
    EXTENSION -->|"True"| READLINES["open().read().splitlines()"]
    EXTENSION -->|"False"| ERROR1["ValueError: only txt files supported"]
    
    TYPECHECK -->|"False"| ERROR2["ValueError: invalid input type"]
    
    READLINES --> LISTMODE["Return list of strings"]
    STRINGMODE --> RUNFUNC["run() function"]
    LISTMODE --> RUNFUNC
```

Sources: [run_prediction.py:8-21]()

## Command-Line Arguments

The CLI accepts the following arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input` | str | Required | Text string, list of strings, or path to .txt file |
| `--model_name` | str | "unbiased" | Name of the pre-trained model |
| `--device` | str | "cpu" | Device to load the model on |
| `--from_ckpt_path` | str | None | Path to custom checkpoint file |
| `--save_to` | str | None | Destination path for CSV output |

### Model Name Options

The CLI supports three pre-trained model variants through the `--model_name` argument:

- `original` - BERT-based model trained on 2018 Toxic Comment Classification dataset
- `unbiased` - RoBERTa-based model with bias mitigation
- `multilingual` - XLM-RoBERTa model supporting multiple languages

Sources: [run_prediction.py:49-78](), [run_prediction.py:85-89]()

## Input Format Support

### Text File Input
When providing a file path, the CLI expects a plain text file with one text sample per line:

```
This is the first comment to analyze
This is the second comment
Another comment here
```

The `load_input_text` function processes each line separately using `read().splitlines()`.

### String Input
Direct text strings are processed as single samples:

```bash
python run_prediction.py --input "This text will be analyzed for toxicity"
```

Sources: [run_prediction.py:12-20]()

## Model Loading Strategy

The CLI implements two mutually exclusive model loading approaches:

### Hub Model Loading
```mermaid
graph LR
    MODELNAME["--model_name"] --> DETOXIFY["Detoxify(model_name, device)"]
    DETOXIFY --> HUBLOAD["torch.hub.load()"]
    HUBLOAD --> MODEL["Loaded Model"]
```

### Checkpoint Loading
```mermaid
graph LR
    CKPTPATH["--from_ckpt_path"] --> DETOXIFY2["Detoxify(checkpoint=path, device)"]
    DETOXIFY2 --> CKPTLOAD["Direct checkpoint load"]
    CKPTLOAD --> MODEL2["Loaded Model"]
```

The CLI enforces that exactly one model source must be specified and validates the checkpoint path exists if provided.

Sources: [run_prediction.py:29-32](), [run_prediction.py:82-96]()

## Output Format and Display

### Console Output
Results are displayed as a formatted pandas DataFrame with rounded precision:

```python
res_df = pd.DataFrame(res, index=text_samples).round(5)
print(res_df)
```

The DataFrame index contains the input text samples, and columns represent toxicity scores for different categories.

### CSV Export
When `--save_to` is specified, results are exported with the input text as the named index:

```python
res_df.index.name = "input_text"
res_df.to_csv(dest_file)
```

Sources: [run_prediction.py:35-43]()

## Usage Examples

### Basic Text Classification
```bash
python run_prediction.py --input "You are stupid"
```

### File Processing with Custom Model
```bash
python run_prediction.py --input comments.txt --model_name multilingual --device cuda
```

### Checkpoint Loading with CSV Output
```bash
python run_prediction.py --from_ckpt_path /path/to/model.ckpt --input data.txt --save_to results.csv
```

## Implementation Details

The `run` function serves as the main orchestrator, coordinating input processing, model loading, prediction execution, and output formatting:

```python
def run(model_name, input_obj, dest_file, from_ckpt, device="cpu"):
    text = load_input_text(input_obj)
    if model_name is not None:
        model = Detoxify(model_name, device=device)
    else:
        model = Detoxify(checkpoint=from_ckpt, device=device)
    res = model.predict(text)
    # DataFrame formatting and output...
```

The function returns the raw prediction dictionary for programmatic access while handling display and export as side effects.

Sources: [run_prediction.py:23-44]()

---

# Page: Utility Scripts

# Utility Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/Unintended_bias_toxic_comment_classification_RoBERTa_combined.json](configs/Unintended_bias_toxic_comment_classification_RoBERTa_combined.json)
- [convert_weights.py](convert_weights.py)
- [preprocessing_utils.py](preprocessing_utils.py)
- [src/__init__.py](src/__init__.py)
- [src/utils.py](src/utils.py)

</details>



This section documents the helper scripts and utilities that support data preprocessing, model weight conversion, and internal operations within the Detoxify system. These scripts provide essential functionality for preparing training data, converting model formats, and managing internal operations.

For command-line prediction functionality, see [Prediction CLI](#5.1). For the core training pipeline, see [Training Pipeline](#4.1).

## Overview

The utility scripts in Detoxify serve three primary functions: data preprocessing for training workflows, model weight conversion between different checkpoint formats, and internal utility functions for device management and model instantiation. These scripts are designed to support both automated training pipelines and manual data preparation workflows.

## Data Preprocessing Utilities

The `preprocessing_utils.py` script provides essential data preparation functions for Kaggle competition datasets used in training Detoxify models.

### Core Functions

The preprocessing system includes two main operations:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `update_test()` | Combines test CSV with labels CSV | Test CSV file path | Updated CSV with merged labels |
| `create_val_set()` | Creates validation split | Training CSV file path | Validation CSV file |

#### Test Data Merging

The `update_test()` function [preprocessing_utils.py:15-27]() addresses the common pattern in Kaggle competitions where test data and labels are provided in separate files. The function:

1. Loads the test CSV file
2. Loads the corresponding labels CSV file (inferred by appending `_labels` to filename)
3. Merges label columns into the test dataset
4. Standardizes column names (`content` → `comment_text`)
5. Saves the merged dataset with `_updated` suffix

#### Validation Set Creation

The `create_val_set()` function [preprocessing_utils.py:30-43]() creates reproducible validation splits from training data:

1. Filters out records with `toxic == -1` (unlabeled data)
2. Uses fixed random seed (0) for reproducibility
3. Creates validation split based on specified fraction (default 10%)
4. Saves validation set as `val.csv`

### Command Line Interface

The preprocessing utilities can be invoked via command line [preprocessing_utils.py:46-62]():

```bash
# Merge test data with labels
python preprocessing_utils.py --test_csv path/to/test.csv --update_test

# Create validation set
python preprocessing_utils.py --val_csv path/to/train.csv --create_val_set
```

### Data Processing Workflow

```mermaid
graph TD
    subgraph "Kaggle Data Sources"
        TC["test.csv"]
        TL["test_labels.csv"]
        TR["train.csv"]
    end
    
    subgraph "preprocessing_utils.py Functions"
        UT["update_test()"]
        CVS["create_val_set()"]
    end
    
    subgraph "Processed Datasets"
        TU["test_updated.csv"]
        VS["val.csv"]
    end
    
    subgraph "Training Pipeline"
        JD["JigsawData Classes"]
        TP["train.py"]
    end
    
    TC --> UT
    TL --> UT
    UT --> TU
    
    TR --> CVS
    CVS --> VS
    
    TU --> JD
    VS --> JD
    JD --> TP
    
    style UT fill:#e1f5fe
    style CVS fill:#e1f5fe
```

*Data preprocessing workflow showing how raw Kaggle datasets are prepared for training*

Sources: `preprocessing_utils.py`

## Weight Conversion Utilities

The `convert_weights.py` script transforms PyTorch Lightning training checkpoints into the standardized format expected by the Detoxify library.

### Conversion Process

The weight conversion addresses the structural differences between PyTorch Lightning checkpoints and Detoxify's expected format [convert_weights.py:8-30]():

1. **State Dict Transformation**: Removes `model.` prefix from parameter keys
2. **Structure Reorganization**: Creates new dictionary with `state_dict` and `config` keys
3. **Configuration Preservation**: Extracts training configuration from hyperparameters
4. **Hash Generation**: Creates SHA-256 hash for model versioning

### Checkpoint Format Transformation

```mermaid
graph LR
    subgraph "PyTorch Lightning Checkpoint"
        PLC_SD["state_dict:<br/>model.transformer.embeddings.weight<br/>model.classifier.weight<br/>..."]
        PLC_HP["hyper_parameters:<br/>config: {...}"]
        PLC_OTHER["epoch, optimizer_states, etc."]
    end
    
    subgraph "convert_weights.py"
        CW["main()"]
    end
    
    subgraph "Detoxify Format"
        DF_SD["state_dict:<br/>transformer.embeddings.weight<br/>classifier.weight<br/>..."]
        DF_CONFIG["config: {...}"]
    end
    
    PLC_SD --> CW
    PLC_HP --> CW
    CW --> DF_SD
    CW --> DF_CONFIG
    
    style CW fill:#e1f5fe
```

*Checkpoint format transformation from PyTorch Lightning to Detoxify format*

### Usage and Parameters

The conversion script accepts several command-line parameters [convert_weights.py:32-56]():

| Parameter | Purpose | Default | Required |
|-----------|---------|---------|----------|
| `--checkpoint` | Path to PyTorch Lightning checkpoint | - | Yes |
| `--save_to` | Output path for converted checkpoint | - | Yes |
| `--device` | Device for loading checkpoint | `cpu` | No |
| `--hash` | Generate hash-suffixed filename | `True` | No |

Example usage:
```bash
python convert_weights.py \
    --checkpoint path/to/lightning_checkpoint.ckpt \
    --save_to path/to/detoxify_model.ckpt \
    --device cuda \
    --hash True
```

Sources: `convert_weights.py`

## Internal Utility Functions

The `src/utils.py` module provides core utility functions used throughout the Detoxify system for device management and model instantiation.

### Device Management

The `move_to()` function [src/utils.py:5-22]() provides recursive device placement for complex data structures:

- **Tensor Handling**: Direct `.to(device)` call for PyTorch tensors
- **Dictionary Support**: Recursively processes dictionary values
- **List Support**: Recursively processes list elements
- **Type Safety**: Raises `TypeError` for unsupported types

This function is essential for moving batched data structures containing tensors to GPU devices during training and inference.

### Model and Tokenizer Instantiation

The `get_model_and_tokenizer()` function [src/utils.py:25-29]() creates transformer model and tokenizer pairs:

1. Uses `getattr()` to dynamically access transformers classes
2. Instantiates model with specified number of labels
3. Instantiates tokenizer from same model type
4. Returns both instances for immediate use

### Utility Function Integration

```mermaid
graph TD
    subgraph "Training Pipeline"
        TC["ToxicClassifier"]
        DL["DataLoader"]
        TR["train.py"]
    end
    
    subgraph "src/utils.py"
        MT["move_to()"]
        GMT["get_model_and_tokenizer()"]
    end
    
    subgraph "Core Library"
        DC["Detoxify Class"]
        PM["Pre-trained Models"]
    end
    
    subgraph "Device Management"
        CPU["CPU Tensors"]
        GPU["GPU Tensors"]
    end
    
    TR --> GMT
    GMT --> TC
    
    DL --> MT
    MT --> CPU
    MT --> GPU
    
    DC --> PM
    GMT --> PM
    
    style MT fill:#e1f5fe
    style GMT fill:#e1f5fe
```

*Integration of utility functions within the broader Detoxify system*

Sources: `src/utils.py`

## Integration with Training System

The utility scripts integrate seamlessly with the broader training and inference systems:

1. **Preprocessing**: Prepares Kaggle datasets for `JigsawData` classes
2. **Weight Conversion**: Transforms training outputs for `Detoxify` class consumption
3. **Internal Utils**: Support device management and model instantiation across all components

These utilities ensure consistent data formats, proper device placement, and standardized model checkpoints throughout the Detoxify ecosystem.

Sources: `preprocessing_utils.py`, `convert_weights.py`, `src/utils.py`

---

# Page: Distribution and Integration

# Distribution and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detoxify/__init__.py](detoxify/__init__.py)
- [hubconf.py](hubconf.py)

</details>



This document covers the distribution channels and integration methods for accessing Detoxify models. It explains how users can integrate Detoxify into their applications through PyTorch Hub, Python package installation, or direct imports, and documents the underlying code structures that enable these access patterns.

For detailed usage examples of these integration methods, see [Basic Usage Examples](#3.2). For information about the command-line interface, see [Command Line Interface](#5).

## Distribution Overview

Detoxify provides multiple access patterns to accommodate different user workflows and integration requirements. The system implements a unified model loading architecture that supports both research-oriented and production deployment scenarios.

### Distribution Channels

```mermaid
graph TD
    subgraph "User Access Patterns"
        U1["Research/Jupyter Users"]
        U2["Production Applications"] 
        U3["CLI/Automation Users"]
    end
    
    subgraph "Distribution Methods"
        TH["torch.hub.load()"]
        PP["pip install detoxify"]
        CLI["run_prediction.py"]
    end
    
    subgraph "Entry Points"
        HC["hubconf.py"]
        INIT["detoxify/__init__.py"]
        SCRIPT["src/run_prediction.py"]
    end
    
    subgraph "Core Implementation"
        DC["Detoxify class"]
        MF["Model factory functions"]
    end
    
    U1 --> TH
    U2 --> PP
    U3 --> CLI
    
    TH --> HC
    PP --> INIT
    CLI --> SCRIPT
    
    HC --> MF
    INIT --> MF
    SCRIPT --> DC
    
    MF --> DC
```

**Distribution Access Methods**

| Method | Entry Point | Primary Use Case | Dependencies |
|--------|-------------|------------------|--------------|
| PyTorch Hub | `hubconf.py` | Research, experimentation | torch |
| Python Package | `detoxify/__init__.py` | Production integration | Full package |
| Command Line | `run_prediction.py` | Automation, batch processing | Full package |

Sources: [hubconf.py:1-4](), [detoxify/__init__.py:1-18]()

## PyTorch Hub Integration

The PyTorch Hub integration provides a lightweight access method for loading pre-trained models directly from the repository without installing the full package. This is implemented through the `hubconf.py` file at the repository root.

### Hub Configuration Structure

```mermaid
graph TD
    subgraph "PyTorch Hub Entry Point"
        HUB["torch.hub.load('unitaryai/detoxify')"]
    end
    
    subgraph "hubconf.py Configuration"
        DEPS["dependencies = ['torch']"]
        IMPORTS["Import factory functions"]
        FUNCS["Exported model functions"]
    end
    
    subgraph "Available Model Functions"
        TB["toxic_bert()"]
        TA["toxic_albert()"] 
        UTR["unbiased_toxic_roberta()"]
        UA["unbiased_albert()"]
        MTX["multilingual_toxic_xlm_r()"]
    end
    
    subgraph "Implementation"
        DF["detoxify.py factory functions"]
        DC["Detoxify class instances"]
    end
    
    HUB --> DEPS
    HUB --> IMPORTS
    HUB --> FUNCS
    
    FUNCS --> TB
    FUNCS --> TA
    FUNCS --> UTR
    FUNCS --> UA
    FUNCS --> MTX
    
    TB --> DF
    TA --> DF
    UTR --> DF
    UA --> DF
    MTX --> DF
    
    DF --> DC
```

The `hubconf.py` file defines the minimal interface required for PyTorch Hub integration:

- **Dependencies**: Only `torch` is required for Hub loading [hubconf.py:3]()
- **Model Functions**: Direct imports of factory functions from the detoxify module [hubconf.py:1]()
- **No Package Installation**: Users can access models without installing the full detoxify package

### Hub Model Access Pattern

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Hub as "torch.hub"
    participant HC as "hubconf.py"
    participant Det as "detoxify module"
    participant Model as "Detoxify instance"
    
    User->>Hub: load('unitaryai/detoxify', 'toxic_bert')
    Hub->>HC: Import dependencies and functions
    HC->>Det: Import toxic_bert function
    Det->>Model: Create Detoxify('original')
    Model-->>User: Return configured instance
```

**Available Hub Models**:
- `toxic_bert` - Original BERT-based model
- `toxic_albert` - Lightweight ALBERT variant  
- `unbiased_toxic_roberta` - Bias-aware RoBERTa model
- `unbiased_albert` - Lightweight bias-aware model
- `multilingual_toxic_xlm_r` - Multilingual XLM-RoBERTa model

Sources: [hubconf.py:1-4]()

## Python Package Structure

The Python package provides the full Detoxify API through a structured import system defined in `detoxify/__init__.py`. This approach supports production deployments and advanced usage patterns.

### Package API Architecture

```mermaid
graph TD
    subgraph "Package Import Structure"
        PKG["import detoxify"]
        INIT["detoxify/__init__.py"]
    end
    
    subgraph "Public API Exports"
        CLS["Detoxify class"]
        FAC["Factory functions"]
        ALL["__all__ definition"]
    end
    
    subgraph "Detoxify Class"
        MAIN["Main Detoxify class"]
        METHODS["predict() methods"]
        MODELS["Model management"]
    end
    
    subgraph "Factory Functions"
        TB2["toxic_bert()"]
        TA2["toxic_albert()"]
        UTR2["unbiased_toxic_roberta()"] 
        UA2["unbiased_albert()"]
        MTX2["multilingual_toxic_xlm_r()"]
    end
    
    PKG --> INIT
    INIT --> CLS
    INIT --> FAC
    INIT --> ALL
    
    CLS --> MAIN
    MAIN --> METHODS
    MAIN --> MODELS
    
    FAC --> TB2
    FAC --> TA2
    FAC --> UTR2
    FAC --> UA2
    FAC --> MTX2
    
    TB2 --> MAIN
    TA2 --> MAIN
    UTR2 --> MAIN
    UA2 --> MAIN
    MTX2 --> MAIN
```

### Import System Design

The package implements a controlled export system through the `__all__` list, ensuring a clean public API:

```python
# Available through: from detoxify import Detoxify
# Available through: from detoxify import toxic_bert, unbiased_toxic_roberta, etc.
```

**Public API Components**:

| Component | Type | Purpose |
|-----------|------|---------|
| `Detoxify` | Class | Main interface for model loading and prediction |
| `toxic_bert` | Function | Factory for original BERT model |
| `toxic_albert` | Function | Factory for original ALBERT model |
| `unbiased_toxic_roberta` | Function | Factory for unbiased RoBERTa model |
| `unbiased_albert` | Function | Factory for unbiased ALBERT model |
| `multilingual_toxic_xlm_r` | Function | Factory for multilingual model |

The `__all__` list explicitly controls what symbols are exported when using `from detoxify import *`, preventing internal implementation details from being exposed [detoxify/__init__.py:10-17]().

Sources: [detoxify/__init__.py:1-18]()

## Integration Patterns

The distribution system supports multiple integration patterns that cater to different development and deployment scenarios.

### Direct Class Instantiation

```mermaid
graph LR
    subgraph "Direct Usage Pattern"
        IMPORT["from detoxify import Detoxify"]
        INST["model = Detoxify('original')"]
        PRED["model.predict('text')"]
    end
    
    IMPORT --> INST
    INST --> PRED
```

### Factory Function Pattern

```mermaid
graph LR
    subgraph "Factory Function Pattern"
        IMPORT2["from detoxify import toxic_bert"]
        CALL["model = toxic_bert()"]
        PRED2["model.predict('text')"]
    end
    
    IMPORT2 --> CALL
    CALL --> PRED2
```

### Hub Loading Pattern

```mermaid
graph LR
    subgraph "Hub Loading Pattern"
        LOAD["torch.hub.load('unitaryai/detoxify', 'toxic_bert')"]
        PRED3["model.predict('text')"]
    end
    
    LOAD --> PRED3
```

**Integration Benefits**:

- **Hub Integration**: Minimal dependencies, no package installation required
- **Package Installation**: Full feature access, local caching, offline usage
- **Factory Functions**: Simplified model selection, consistent interface
- **Direct Class Usage**: Maximum flexibility, custom configuration support

All integration patterns ultimately create `Detoxify` class instances with identical prediction interfaces, ensuring consistent behavior across different access methods.

Sources: [hubconf.py:1-4](), [detoxify/__init__.py:1-18]()

---

# Page: PyTorch Hub Integration

# PyTorch Hub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [detoxify/__init__.py](detoxify/__init__.py)
- [hubconf.py](hubconf.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_torch_hub.py](tests/test_torch_hub.py)

</details>



This document covers the PyTorch Hub integration for Detoxify, which allows users to load pre-trained toxicity classification models directly through PyTorch's hub system without installing the detoxify package. For information about the core Detoxify class API and regular package usage, see [Core Library](#2). For details about model variants and their characteristics, see [Available Models](#3.3).

## Overview

PyTorch Hub integration provides an alternative distribution channel for Detoxify models, enabling users to load pre-trained models directly from the GitHub repository using `torch.hub.load()`. This approach is particularly useful for users who want to access specific model architectures without installing the full detoxify package or who prefer PyTorch's standardized model loading interface.

The integration exposes five pre-trained model variants as individual loading functions, each returning a Hugging Face Transformers model instance ready for inference.

## Hub Configuration Architecture

```mermaid
graph TD
    subgraph "GitHub Repository"
        repo["unitaryai/detoxify"]
        hubconf["hubconf.py"]
    end
    
    subgraph "Hub Interface Functions"
        tb["toxic_bert()"]
        ta["toxic_albert()"] 
        utr["unbiased_toxic_roberta()"]
        ua["unbiased_albert()"]
        mtx["multilingual_toxic_xlm_r()"]
    end
    
    subgraph "Detoxify Core"
        detox_mod["detoxify.detoxify module"]
        model_funcs["Model factory functions"]
    end
    
    subgraph "Return Types"
        bert_cls["BertForSequenceClassification"]
        albert_cls["AlbertForSequenceClassification"]
        roberta_cls["RobertaForSequenceClassification"] 
        xlm_cls["XLMRobertaForSequenceClassification"]
    end
    
    repo --> hubconf
    hubconf --> tb
    hubconf --> ta
    hubconf --> utr
    hubconf --> ua
    hubconf --> mtx
    
    tb --> detox_mod
    ta --> detox_mod
    utr --> detox_mod
    ua --> detox_mod
    mtx --> detox_mod
    
    detox_mod --> model_funcs
    
    tb --> bert_cls
    ta --> albert_cls
    utr --> roberta_cls
    ua --> albert_cls
    mtx --> xlm_cls
```

Sources: [hubconf.py:1-4](), [tests/test_models.py:27-49]()

## Available Models and Usage

### Model Loading Syntax

All models follow the same loading pattern using `torch.hub.load()`:

```python
torch.hub.load("unitaryai/detoxify", "model_name")
```

### Supported Model Names

| Model Name | Base Architecture | Return Type | Use Case |
|------------|------------------|-------------|----------|
| `toxic_bert` | BERT base-uncased | `BertForSequenceClassification` | Original 6-class toxicity detection |
| `toxic_albert` | ALBERT base-v2 | `AlbertForSequenceClassification` | Lightweight 6-class toxicity detection |
| `unbiased_toxic_roberta` | RoBERTa base | `RobertaForSequenceClassification` | Bias-aware 7-class toxicity detection |
| `unbiased_albert` | ALBERT base-v2 | `AlbertForSequenceClassification` | Lightweight bias-aware detection |
| `multilingual_toxic_xlm_r` | XLM-RoBERTa base | `XLMRobertaForSequenceClassification` | Multilingual toxicity detection |

Sources: [hubconf.py:1](), [tests/test_models.py:16-49]()

## Hub Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant PyTorchHub as "torch.hub"
    participant GitHub as "unitaryai/detoxify"
    participant hubconf as "hubconf.py"
    participant detoxify as "detoxify.detoxify"
    participant HF as "Hugging Face Model"
    
    User->>PyTorchHub: torch.hub.load("unitaryai/detoxify", "toxic_bert")
    PyTorchHub->>GitHub: Fetch repository
    PyTorchHub->>hubconf: Load hubconf.py
    hubconf->>detoxify: Import toxic_bert function
    detoxify->>detoxify: Load pre-trained weights
    detoxify->>HF: Initialize BertForSequenceClassification
    HF->>detoxify: Return model instance
    detoxify->>hubconf: Return model
    hubconf->>PyTorchHub: Return model
    PyTorchHub->>User: Return loaded model
```

Sources: [hubconf.py:1-4](), [tests/test_torch_hub.py:10-13]()

## Dependencies and Requirements

The PyTorch Hub integration declares minimal dependencies to ensure compatibility:

```python
dependencies = ["torch"]
```

This minimal dependency list ensures that only PyTorch is required for basic model loading. However, the actual model functions may have additional runtime dependencies from the Hugging Face Transformers library, which are resolved when the model functions are called.

Sources: [hubconf.py:3]()

## Usage Examples

### Listing Available Models

```python
import torch
models = torch.hub.list("unitaryai/detoxify")
```

### Loading and Using Models

```python
import torch

# Load a specific model
model = torch.hub.load("unitaryai/detoxify", "toxic_bert")

# Load with validation skipped (faster for testing)
model = torch.hub.load("unitaryai/detoxify", "unbiased_toxic_roberta", skip_validation=True)
```

### Memory Management

When working with multiple models, proper cleanup is important:

```python
import torch
import gc

model = torch.hub.load("unitaryai/detoxify", "multilingual_toxic_xlm_r")
# Use model...
del model
gc.collect()
```

Sources: [tests/test_torch_hub.py:6-25]()

## Integration Testing

The PyTorch Hub integration includes comprehensive testing to ensure proper functionality:

### Test Coverage

| Test Function | Purpose | Model Tested |
|---------------|---------|--------------|
| `test_torch_hub_models()` | Verify model listing | All available models |
| `test_torch_hub_bert()` | Test BERT model loading | `toxic_bert` |
| `test_torch_hub_roberta()` | Test RoBERTa model loading | `unbiased_toxic_roberta` |
| `test_torch_hub_multilingual()` | Test multilingual model loading | `multilingual_toxic_xlm_r` |

Each test includes proper memory cleanup using `del model` and `gc.collect()` to prevent memory leaks during testing.

Sources: [tests/test_torch_hub.py:1-26]()

## Relationship to Core API

The PyTorch Hub integration provides direct access to the underlying model factory functions that are also used by the main `Detoxify` class. This creates two distinct usage patterns:

### Hub Pattern (Direct Model Access)
```python
model = torch.hub.load("unitaryai/detoxify", "toxic_bert")
# Returns: BertForSequenceClassification instance
```

### Package Pattern (Unified Interface)
```python
from detoxify import Detoxify
model = Detoxify("original")
# Returns: Detoxify wrapper instance
```

The Hub pattern provides direct access to Hugging Face model instances, while the package pattern provides a unified interface with additional preprocessing and postprocessing capabilities.

Sources: [hubconf.py:1](), [detoxify/__init__.py:1-17](), [tests/test_models.py:1-8]()

---

# Page: Python Package Structure

# Python Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detoxify/__init__.py](detoxify/__init__.py)
- [hubconf.py](hubconf.py)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the organization and structure of the Detoxify Python package, including its public API definition, import patterns, and distribution configuration. This covers how the package exposes its functionality to end users through standard Python imports.

For information about accessing Detoxify models through PyTorch Hub, see [PyTorch Hub Integration](#6.1). For details about the core library implementation, see [Core Library](#2).

## Package Organization

The Detoxify package follows a standard Python package structure with a clean separation between public API and internal implementation details.

### Package Import Structure

```mermaid
graph TD
    subgraph "Package Structure"
        root["detoxify/"]
        init["__init__.py"]
        detox["detoxify.py"]
        utils["utils.py"]
        hubconf["hubconf.py (root level)"]
        pyproject["pyproject.toml (root level)"]
    end
    
    subgraph "Public API Functions"
        Detoxify["Detoxify class"]
        toxic_bert["toxic_bert()"]
        toxic_albert["toxic_albert()"]
        unbiased_toxic_roberta["unbiased_toxic_roberta()"]
        unbiased_albert["unbiased_albert()"]
        multilingual_toxic_xlm_r["multilingual_toxic_xlm_r()"]
    end
    
    subgraph "External Access Points"
        python_import["import detoxify"]
        torch_hub["torch.hub.load()"]
    end
    
    init --> Detoxify
    init --> toxic_bert
    init --> toxic_albert
    init --> unbiased_toxic_roberta
    init --> unbiased_albert
    init --> multilingual_toxic_xlm_r
    
    detox --> Detoxify
    detox --> toxic_bert
    detox --> toxic_albert
    detox --> unbiased_toxic_roberta
    detox --> unbiased_albert
    detox --> multilingual_toxic_xlm_r
    
    hubconf --> toxic_bert
    hubconf --> toxic_albert
    hubconf --> unbiased_toxic_roberta
    hubconf --> unbiased_albert
    hubconf --> multilingual_toxic_xlm_r
    
    python_import --> init
    torch_hub --> hubconf
```

**Package Import Flow Diagram**

The package uses a standard Python structure where the main functionality is implemented in `detoxify.py` and exposed through `__init__.py`. The root-level `hubconf.py` provides PyTorch Hub integration by importing the same functions.

Sources: [detoxify/__init__.py:1-18](), [hubconf.py:1-4]()

## Public API Definition

The package's public API is explicitly defined in the `__init__.py` file using controlled imports and the `__all__` list.

### API Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `Detoxify` | Class | Main interface for toxicity classification |
| `toxic_bert` | Function | Factory function for BERT-based original model |
| `toxic_albert` | Function | Factory function for ALBERT-based original model |
| `unbiased_toxic_roberta` | Function | Factory function for RoBERTa-based unbiased model |
| `unbiased_albert` | Function | Factory function for ALBERT-based unbiased model |
| `multilingual_toxic_xlm_r` | Function | Factory function for XLM-R-based multilingual model |

### Import Implementation

The public API is defined through explicit imports and `__all__` declaration:

```mermaid
graph LR
    subgraph "detoxify/__init__.py"
        imports["from .detoxify import (...)"]
        all_list["__all__ = [...]"]
    end
    
    subgraph "Imported Entities"
        Detoxify_class["Detoxify"]
        bert_func["toxic_bert"]
        albert_func["toxic_albert"]
        roberta_func["unbiased_toxic_roberta"]
        albert_unbiased["unbiased_albert"]
        xlmr_func["multilingual_toxic_xlm_r"]
    end
    
    subgraph "Public Interface"
        api_detoxify["detoxify.Detoxify"]
        api_bert["detoxify.toxic_bert"]
        api_albert["detoxify.toxic_albert"]
        api_roberta["detoxify.unbiased_toxic_roberta"]
        api_albert_u["detoxify.unbiased_albert"]
        api_xlmr["detoxify.multilingual_toxic_xlm_r"]
    end
    
    imports --> Detoxify_class
    imports --> bert_func
    imports --> albert_func
    imports --> roberta_func
    imports --> albert_unbiased
    imports --> xlmr_func
    
    all_list --> api_detoxify
    all_list --> api_bert
    all_list --> api_albert
    all_list --> api_roberta
    all_list --> api_albert_u
    all_list --> api_xlmr
```

**Public API Definition Structure**

The `__all__` list at [detoxify/__init__.py:10-17]() explicitly controls what symbols are available when users import the package, ensuring a clean public interface.

Sources: [detoxify/__init__.py:1-18]()

## PyTorch Hub Integration

The package provides PyTorch Hub integration through a root-level `hubconf.py` file that re-exports the same model factory functions.

### Hub Configuration Structure

The `hubconf.py` file provides a minimal interface for PyTorch Hub:

| Element | Purpose |
|---------|---------|
| `dependencies = ["torch"]` | Declares PyTorch as required dependency |
| Function imports | Re-exports all model factory functions |

The hub configuration imports the same functions that are available through standard Python imports, ensuring API consistency across access methods.

Sources: [hubconf.py:1-4]()

## Project Configuration

The package configuration is managed through `pyproject.toml` using modern Python packaging standards.

### Core Package Metadata

| Setting | Value | Purpose |
|---------|-------|---------|
| `name` | `"detoxify"` | Package name for PyPI |
| `version` | `"0.5.2"` | Current package version |
| `requires-python` | `">=3.9,<3.13"` | Python version compatibility |
| `packages` | `["detoxify"]` | Included package directories |

### Dependency Management

The project defines dependencies in two categories:

**Core Dependencies** ([pyproject.toml:15-19]()):
- `sentencepiece >= 0.1.94` - Text tokenization
- `torch >=2` - Deep learning framework  
- `transformers >= 3` - Transformer model implementations

**Development Dependencies** ([pyproject.toml:28-38]()):
- Testing and quality tools (`pytest`, `pre-commit`, `pyright`)
- Training infrastructure (`pytorch-lightning`, `datasets`, `scikit-learn`)
- Data processing (`pandas`, `numpy`, `tqdm`)

Sources: [pyproject.toml:1-80]()

## Import Patterns and Usage

The package supports multiple import patterns for different use cases:

### Standard Class-Based Usage
```python
from detoxify import Detoxify
model = Detoxify('original')
```

### Direct Model Factory Functions
```python
from detoxify import toxic_bert, unbiased_toxic_roberta
bert_model = toxic_bert()
roberta_model = unbiased_toxic_roberta()
```

### Wildcard Import (All Public API)
```python
from detoxify import *
# All functions in __all__ are available
```

The package design ensures that whether users access models through the main `Detoxify` class or through direct factory functions, they get consistent interfaces and functionality.

Sources: [detoxify/__init__.py:1-18](), [hubconf.py:1-4]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This guide provides comprehensive documentation for contributors to the Detoxify project. It covers development environment setup, testing frameworks, code quality enforcement, and continuous integration processes. This page is intended for developers contributing to the codebase, maintaining the project, or extending functionality.

For information about using the Detoxify library as an end user, see [Getting Started](#3). For details about the training system, see [Training System](#4).

## Development Workflow Overview

The Detoxify project follows a structured development workflow with automated quality gates and comprehensive testing. The following diagram illustrates the complete development and contribution process:

### Development Process Flow

```mermaid
graph TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["git clone"]
    CLONE --> SETUP["Setup Development Environment"]
    
    SETUP --> INSTALL_PRE["Install pre-commit hooks"]
    INSTALL_PRE --> CODE["Write Code Changes"]
    
    CODE --> COMMIT["git commit"]
    COMMIT --> PRECOMMIT["Pre-commit Hooks Execute"]
    
    subgraph "Pre-commit Quality Gates"
        PRECOMMIT --> RUFF["ruff --fix"]
        PRECOMMIT --> RUFF_FMT["ruff-format"]
        PRECOMMIT --> PYUPGRADE["pyupgrade --py36-plus"]
        PRECOMMIT --> YESQA["yesqa"]
        PRECOMMIT --> CHECKS["File format checks"]
    end
    
    RUFF --> PASS_FAIL{"Quality Checks Pass?"}
    RUFF_FMT --> PASS_FAIL
    PYUPGRADE --> PASS_FAIL
    YESQA --> PASS_FAIL
    CHECKS --> PASS_FAIL
    
    PASS_FAIL -->|No| FIX["Fix Issues"]
    FIX --> CODE
    
    PASS_FAIL -->|Yes| PUSH["git push"]
    PUSH --> PR["Create Pull Request"]
    
    PR --> GHA["GitHub Actions CI"]
    
    subgraph "CI Pipeline"
        GHA --> TEST_MATRIX["Multi-OS Testing Matrix"]
        GHA --> PYTEST["pytest test suite"]
        GHA --> COV["Coverage Analysis"]
    end
    
    TEST_MATRIX --> CI_PASS{"CI Passes?"}
    PYTEST --> CI_PASS
    COV --> CI_PASS
    
    CI_PASS -->|No| FIX_CI["Fix CI Issues"]
    FIX_CI --> CODE
    
    CI_PASS -->|Yes| REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to main"]
    
    MERGE --> RELEASE_CHECK{"Release Trigger?"}
    RELEASE_CHECK -->|Yes| BUILD_DIST["Build Distribution"]
    BUILD_DIST --> PYPI["Publish to PyPI"]
```

*Sources: [.pre-commit-config.yaml:1-53]()*

## Code Quality Infrastructure

The project employs a multi-layered approach to code quality enforcement, combining pre-commit hooks with continuous integration checks:

### Quality Tools and Configuration

```mermaid
graph TD
    subgraph "Pre-commit Hook Chain"
        PC_CONFIG[".pre-commit-config.yaml"] --> HOOKS["Hook Execution"]
        
        HOOKS --> EOF["end-of-file-fixer"]
        HOOKS --> TRAIL["trailing-whitespace"]
        HOOKS --> CASE["check-case-conflict"]
        HOOKS --> YAML["check-yaml"]
        HOOKS --> JSON["check-json"]
        HOOKS --> DOC["check-docstring-first"]
        
        HOOKS --> PYUP["pyupgrade"]
        PYUP --> PYUP_ARGS["--py36-plus"]
        
        HOOKS --> YESQA_TOOL["yesqa"]
        
        HOOKS --> RUFF_LINT["ruff"]
        RUFF_LINT --> RUFF_FIX["--fix"]
        
        HOOKS --> RUFF_FORMAT["ruff-format"]
    end
    
    subgraph "Configuration Details"
        PC_CONFIG --> PYTHON_VER["python: python3.12"]
        PC_CONFIG --> CI_CONFIG["pre-commit.ci settings"]
        CI_CONFIG --> AUTO_FIX["autofix_prs: true"]
        CI_CONFIG --> UPDATE_MSG["autoupdate_commit_msg"]
        CI_CONFIG --> SCHEDULE["autoupdate_schedule: quarterly"]
    end
    
    subgraph "Repository Sources"
        PRE_COMMIT_HOOKS["github.com/pre-commit/pre-commit-hooks@v4.6.0"]
        PYUPGRADE_REPO["github.com/asottile/pyupgrade@v3.16.0"]
        YESQA_REPO["github.com/asottile/yesqa@v1.5.0"]
        RUFF_REPO["github.com/astral-sh/ruff-pre-commit@v0.3.3"]
    end
    
    EOF --> PRE_COMMIT_HOOKS
    TRAIL --> PRE_COMMIT_HOOKS
    CASE --> PRE_COMMIT_HOOKS
    YAML --> PRE_COMMIT_HOOKS
    JSON --> PRE_COMMIT_HOOKS
    DOC --> PRE_COMMIT_HOOKS
    
    PYUP --> PYUPGRADE_REPO
    YESQA_TOOL --> YESQA_REPO
    RUFF_LINT --> RUFF_REPO
    RUFF_FORMAT --> RUFF_REPO
```

*Sources: [.pre-commit-config.yaml:4-5](), [.pre-commit-config.yaml:8-12](), [.pre-commit-config.yaml:15-53]()*

## Tool-Specific Configuration

The development environment uses several specialized tools for different aspects of code quality:

| Tool | Purpose | Configuration | Key Arguments |
|------|---------|---------------|---------------|
| `ruff` | Linting and formatting | [.pre-commit-config.yaml:50-52]() | `--fix` for auto-fixing |
| `ruff-format` | Code formatting | [.pre-commit-config.yaml:52]() | Automatic formatting |
| `pyupgrade` | Python syntax modernization | [.pre-commit-config.yaml:28-30]() | `--py36-plus` |
| `yesqa` | Remove unnecessary `# noqa` comments | [.pre-commit-config.yaml:35]() | Automatic cleanup |

### Pre-commit Hook Categories

The pre-commit configuration organizes quality checks into several categories:

**File Format Checks:**
- `end-of-file-fixer`: Ensures files end with newlines
- `trailing-whitespace`: Removes trailing whitespace
- `check-case-conflict`: Prevents case-sensitive filename conflicts
- `check-yaml`: Validates YAML syntax
- `check-json`: Validates JSON syntax
- `check-docstring-first`: Ensures docstrings come before other statements

**Code Modernization:**
- `pyupgrade`: Updates Python syntax to modern patterns
- `yesqa`: Removes unnecessary linting suppressions

**Linting and Formatting:**
- `ruff`: Fast Python linter with auto-fixing
- `ruff-format`: Code formatter based on Black

*Sources: [.pre-commit-config.yaml:17-24](), [.pre-commit-config.yaml:25-36](), [.pre-commit-config.yaml:47-53]()*

## Development Environment Setup

Setting up a development environment involves several key steps to ensure all quality tools and testing frameworks are properly configured.

### Required Development Tools

```mermaid
graph TD
    subgraph "Core Requirements"
        PYTHON["Python 3.12+"]
        GIT["Git"]
        PIP["pip"]
    end
    
    subgraph "Development Dependencies"
        PRECOMMIT["pre-commit"]
        PYTEST["pytest"]
        TORCH["PyTorch"]
        TRANSFORMERS["transformers"]
        LIGHTNING["pytorch-lightning"]
    end
    
    subgraph "Quality Tools"
        RUFF_TOOL["ruff"]
        PYRIGHT["pyright"]
        COVERAGE["coverage"]
    end
    
    subgraph "Setup Commands"
        INSTALL_DEV["pip install -e .[dev]"]
        INSTALL_HOOKS["pre-commit install"]
        RUN_TESTS["pytest tests/"]
    end
    
    PYTHON --> INSTALL_DEV
    GIT --> INSTALL_HOOKS
    INSTALL_DEV --> PRECOMMIT
    INSTALL_DEV --> PYTEST
    INSTALL_DEV --> TORCH
    INSTALL_DEV --> TRANSFORMERS
    INSTALL_DEV --> LIGHTNING
    
    PRECOMMIT --> INSTALL_HOOKS
    INSTALL_HOOKS --> RUN_TESTS
    
    RUFF_TOOL --> PRECOMMIT
    PYRIGHT --> COVERAGE
    COVERAGE --> RUN_TESTS
```

### Pre-commit Integration

The pre-commit system is configured to run automatically on every commit, ensuring code quality standards are maintained consistently across all contributions. The configuration uses specific repository versions to ensure reproducible behavior:

- **pre-commit-hooks v4.6.0**: Basic file and format validation
- **pyupgrade v3.16.0**: Python syntax modernization  
- **yesqa v1.5.0**: Cleanup of unnecessary lint suppressions
- **ruff-pre-commit v0.3.3**: Fast linting and formatting

The system also includes integration with pre-commit.ci for automated pull request updates and quarterly dependency updates.

*Sources: [.pre-commit-config.yaml:15-16](), [.pre-commit-config.yaml:25-26](), [.pre-commit-config.yaml:32-33](), [.pre-commit-config.yaml:47-48]()*

## Testing and Continuous Integration

The project maintains comprehensive testing coverage across multiple dimensions including unit tests, integration tests, and multi-platform compatibility testing through GitHub Actions.

### Testing Architecture

```mermaid
graph TD
    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        MODEL_TESTS["Model Loading Tests"]
        HUB_TESTS["PyTorch Hub Tests"]
        TRAIN_TESTS["Training Pipeline Tests"]
    end
    
    subgraph "Test Execution"
        PYTEST_CMD["pytest"]
        COVERAGE_CMD["coverage"]
        MATRIX["OS Matrix Testing"]
    end
    
    subgraph "CI Platforms"
        UBUNTU["ubuntu-latest"]
        WINDOWS["windows-latest"]
        MACOS["macos-latest"]
    end
    
    subgraph "GitHub Actions Workflow"
        GHA_TRIGGER["Push/PR Trigger"]
        SETUP_ENV["Setup Python Environment"]
        INSTALL_DEPS["Install Dependencies"]
        RUN_TESTS["Execute Test Suite"]
        REPORT_COV["Coverage Reporting"]
    end
    
    UNIT --> PYTEST_CMD
    INTEGRATION --> PYTEST_CMD
    MODEL_TESTS --> PYTEST_CMD
    HUB_TESTS --> PYTEST_CMD
    TRAIN_TESTS --> PYTEST_CMD
    
    PYTEST_CMD --> COVERAGE_CMD
    COVERAGE_CMD --> MATRIX
    
    MATRIX --> UBUNTU
    MATRIX --> WINDOWS
    MATRIX --> MACOS
    
    GHA_TRIGGER --> SETUP_ENV
    SETUP_ENV --> INSTALL_DEPS
    INSTALL_DEPS --> RUN_TESTS
    RUN_TESTS --> REPORT_COV
```

The testing framework ensures that all components of the Detoxify system work correctly across different environments and use cases, from basic model loading to complete training pipelines.

*Sources: [.pre-commit-config.yaml:1-53]()*

## Release and Distribution Process

The project includes automated release processes that ensure consistent packaging and distribution to PyPI. The release workflow is triggered by specific events and follows a standardized build and publish process.

This development infrastructure ensures that Detoxify maintains high code quality, comprehensive test coverage, and reliable distribution processes while providing contributors with clear guidelines and automated tooling support.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This document provides comprehensive instructions for setting up a development environment for the Detoxify repository. It covers dependency management, development tooling configuration, code quality enforcement, and testing infrastructure required for contributing to the project.

For information about the testing framework and practices, see [Testing Framework](#7.2). For details about pre-commit hooks and code quality tools, see [Code Quality and Pre-commit Hooks](#7.3).

## Prerequisites

### Python Version Requirements

Detoxify requires Python version 3.9 or later, with an upper bound of Python 3.13. This constraint is defined in the project configuration at [pyproject.toml:14]().

| Requirement | Version Range |
|-------------|---------------|
| Python | >=3.9, <3.13 |
| Operating System | OS Independent |

### System Dependencies

The development environment requires several system-level components:

- **Git** - for version control and pre-commit hook management
- **PyTorch** - deep learning framework (version 2.0 or later)
- **CUDA** (optional) - for GPU acceleration during model training and inference

## Environment Setup

### Virtual Environment Creation

Create an isolated Python environment to avoid dependency conflicts:

```bash
python -m venv detoxify-dev
source detoxify-dev/bin/activate  # On Windows: detoxify-dev\Scripts\activate
```

### Package Installation

Install the package in development mode with all development dependencies:

```bash
# Install package in editable mode with development dependencies
pip install -e ".[dev]"
```

This installs both the core package dependencies and the extended development toolchain defined in [pyproject.toml:27-38]().

Sources: [pyproject.toml:14-19](), [pyproject.toml:27-38]()

## Development Dependencies

The development environment includes an extensive set of tools and libraries beyond the core runtime dependencies.

### Dependency Architecture

```mermaid
graph TD
    subgraph "Core Dependencies"
        torch["torch>=2"]
        transformers["transformers>=3"]
        sentencepiece["sentencepiece>=0.1.94"]
    end
    
    subgraph "ML Development"
        datasets["datasets>=1.0.2"]
        pandas["pandas>=1.1.2"]
        sklearn["scikit-learn>=0.23.2"]
        lightning["pytorch-lightning>2"]
        numpy["numpy>=2"]
    end
    
    subgraph "Testing Framework"
        pytest["pytest"]
        coverage["coverage"]
        codecov["codecov>=2.1"]
        pytest_cov["pytest-cov"]
    end
    
    subgraph "Code Quality"
        ruff["ruff (via pyproject.toml)"]
        pyright["pyright"]
        precommit["pre-commit"]
    end
    
    subgraph "Utilities"
        tqdm["tqdm"]
        twine["twine==1.13.0"]
        check_manifest["check-manifest"]
    end
    
    torch --> transformers
    datasets --> pandas
    pytest --> pytest_cov
    pytest_cov --> coverage
    coverage --> codecov
    
    style torch fill:#e1f5fe
    style pytest fill:#f3e5f5
    style ruff fill:#fff3e0
```

### Core Dependencies

The runtime dependencies provide the foundation for toxicity classification:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | >=2 | Deep learning framework |
| `transformers` | >=3 | Transformer model implementations |
| `sentencepiece` | >=0.1.94 | Text tokenization |

### Development Dependencies

Extended development dependencies support training, testing, and code quality:

| Package | Version | Purpose |
|---------|---------|---------|
| `pytorch-lightning` | >2 | Training framework |
| `datasets` | >=1.0.2 | Dataset loading and processing |
| `pandas` | >=1.1.2 | Data manipulation |
| `scikit-learn` | >=0.23.2 | ML utilities and metrics |
| `numpy` | >=2 | Numerical computing |
| `pytest` | latest | Testing framework |
| `pre-commit` | latest | Git hook management |
| `pyright` | latest | Static type checking |

Sources: [pyproject.toml:15-19](), [pyproject.toml:28-37](), [tests/requirements.txt:1-10]()

## Code Quality Configuration

### Ruff Linting and Formatting

Ruff provides fast linting and code formatting with configuration at [pyproject.toml:40-57]():

```mermaid
graph LR
    subgraph "Ruff Configuration"
        config["pyproject.toml[tool.ruff]"]
        lint_config["[tool.ruff.lint]"]
        format_config["[tool.ruff.format]"]
    end
    
    subgraph "Lint Rules"
        select["select = E, F, W"]
        ignore["ignore = E731, E402, F401, F841"]
    end
    
    subgraph "Format Rules"
        quotes["quote-style = double"]
        indent["indent-style = space"]
        line_ending["line-ending = auto"]
    end
    
    config --> lint_config
    config --> format_config
    lint_config --> select
    lint_config --> ignore
    format_config --> quotes
    format_config --> indent
    format_config --> line_ending
```

Key configuration parameters:

| Setting | Value | Description |
|---------|-------|-------------|
| `line-length` | 120 | Maximum line length |
| `target-version` | py39 | Minimum Python version |
| `quote-style` | double | Use double quotes |
| `indent-style` | space | Use spaces for indentation |

### Type Checking with Pyright

Static type checking is enforced using `pyright`, included in the development dependencies. This ensures type safety across the codebase, particularly important for the complex model loading and tensor operations.

Sources: [pyproject.toml:40-57]()

## Testing Configuration

### Pytest Setup

Test execution is configured through [pyproject.toml:59-75]() with specific settings for the ML development context:

| Configuration | Value | Purpose |
|---------------|--------|---------|
| `norecursedirs` | `.git`, `dist`, `build` | Exclude directories from test discovery |
| `addopts` | `--strict-markers`, `--doctest-modules` | Enable strict testing mode |
| `durations` | 0 | Show test execution times |
| `color` | yes | Colored test output |

### Warning Filters

Specific warning filters suppress known deprecation warnings from dependencies:

- TensorBoard TensorFlow stub deprecation warnings
- PyArrow pandas compatibility warnings

This ensures clean test output while maintaining compatibility with ML ecosystem dependencies.

Sources: [pyproject.toml:59-75](), [tests/requirements.txt:1-10]()

## Development Workflow

### Pre-commit Integration

The development environment uses `pre-commit` hooks to enforce code quality before commits. This integrates with the Ruff configuration and type checking to maintain consistent code style.

### Project Structure Awareness

The `.gitignore` configuration at [.gitignore:1-129]() defines patterns for ML development workflows:

```mermaid
graph TD
    subgraph "Ignored Directories"
        data["data/"]
        datasets["datasets/"]
        model_weights["model_weights/"]
        lightning_logs["lightning_logs/"]
    end
    
    subgraph "Python Artifacts"
        pycache["__pycache__/"]
        build["build/"]
        dist["dist/"]
        egg_info["*.egg-info/"]
    end
    
    subgraph "Development Tools"
        pytest_cache[".pytest_cache/"]
        coverage[".coverage"]
        mypy_cache[".mypy_cache/"]
        vscode[".vscode"]
        idea[".idea"]
    end
    
    subgraph "ML Specific"
        processed["processed/"]
        raw["raw/"]
        test_tube["test_tube_*"]
    end
```

Key ignored patterns include:
- **ML Data**: `data/`, `datasets/`, `model_weights/`
- **Training Artifacts**: `lightning_logs/`, `test_tube_*`
- **Development Files**: IDE configurations, cache directories
- **Python Build**: Standard Python distribution artifacts

Sources: [.gitignore:28-41](), [.gitignore:121-128]()

## IDE Configuration

### Recommended Settings

For optimal development experience, configure your IDE with:

1. **Python Interpreter**: Point to the virtual environment Python executable
2. **Type Checking**: Enable Pyright integration
3. **Formatting**: Configure automatic Ruff formatting on save
4. **Testing**: Set up pytest as the test runner

### File Structure Navigation

The project follows standard Python package structure with ML-specific additions:

- `detoxify/` - Core package code
- `tests/` - Test suite
- `configs/` - Training configuration files
- `scripts/` - Utility and training scripts

Understanding this structure helps with efficient navigation and contribution workflows.

Sources: [pyproject.toml:21-22](), [.gitignore:121-128]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_torch_hub.py](tests/test_torch_hub.py)
- [tests/test_trainer.py](tests/test_trainer.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the testing framework for the Detoxify toxicity classification library. The testing infrastructure ensures reliability across model loading, prediction functionality, training pipelines, and external integration points like PyTorch Hub.

The testing framework covers three primary areas: model functionality validation, training pipeline verification, and integration testing. For information about the continuous integration setup that executes these tests, see [Continuous Integration and Deployment](#7.4). For details about the development environment setup required to run tests, see [Development Environment](#7.1).

## Test Suite Architecture

The testing framework is organized into specialized test modules, each targeting specific system components and integration points.

### Testing Architecture Overview

```mermaid
graph TD
    subgraph "Test Execution"
        pytest["pytest"]
        CI["GitHub Actions CI"]
    end
    
    subgraph "Test Modules"
        test_models["test_models.py"]
        test_trainer["test_trainer.py"] 
        test_torch_hub["test_torch_hub.py"]
    end
    
    subgraph "Core Components Under Test"
        Detoxify["Detoxify Class"]
        ToxicClassifier["ToxicClassifier"]
        torch_hub_functions["PyTorch Hub Functions"]
        model_variants["Model Variants"]
    end
    
    subgraph "Supporting Infrastructure"
        dummy_data["tests/dummy_data/"]
        config_files["JSON Config Files"]
        requirements["tests/requirements.txt"]
    end
    
    pytest --> test_models
    pytest --> test_trainer
    pytest --> test_torch_hub
    CI --> pytest
    
    test_models --> Detoxify
    test_models --> model_variants
    test_trainer --> ToxicClassifier
    test_torch_hub --> torch_hub_functions
    
    test_trainer --> dummy_data
    test_trainer --> config_files
    
    pytest --> requirements
    
    style pytest fill:#f9f9f9
    style CI fill:#f9f9f9
```

*Sources: [tests/test_models.py:1-95](), [tests/test_trainer.py:1-69](), [tests/test_torch_hub.py:1-26](), [CONTRIBUTING.md:16-20]()*

## Test Module Structure

The test suite is organized into three main modules, each with distinct responsibilities:

| Test Module | Primary Focus | Key Components Tested |
|-------------|---------------|----------------------|
| `test_models.py` | Model functionality and prediction accuracy | `Detoxify` class, model variants, prediction logic |
| `test_trainer.py` | Training pipeline integration | `ToxicClassifier`, PyTorch Lightning, data loading |
| `test_torch_hub.py` | External integration points | PyTorch Hub model loading, memory management |

### Test Coverage Matrix

```mermaid
graph LR
    subgraph "Model Variants"
        original["original"]
        original_small["original-small"]
        unbiased["unbiased"]
        unbiased_small["unbiased-small"]
        multilingual["multilingual"]
    end
    
    subgraph "Test Types"
        instantiation["Model Instantiation"]
        prediction["Prediction Accuracy"]
        hub_loading["Hub Loading"]
        training["Training Pipeline"]
    end
    
    original --> instantiation
    original --> prediction
    original --> hub_loading
    original --> training
    
    original_small --> instantiation
    original_small --> prediction
    
    unbiased --> instantiation
    unbiased --> prediction
    unbiased --> hub_loading
    
    unbiased_small --> instantiation
    unbiased_small --> prediction
    
    multilingual --> instantiation
    multilingual --> prediction
    multilingual --> hub_loading
    
    style instantiation fill:#f9f9f9
    style prediction fill:#f9f9f9
    style hub_loading fill:#f9f9f9
    style training fill:#f9f9f9
```

*Sources: [tests/test_models.py:27-95](), [tests/test_torch_hub.py:6-26]()*

## Model Testing Framework

### Core Model Validation

The `test_models.py` module implements comprehensive testing for all model variants through two testing approaches:

1. **Model Instantiation Tests**: Verify that model loading functions return correct transformer architectures
2. **Prediction Accuracy Tests**: Validate prediction behavior against known toxic and non-toxic examples

#### Model Architecture Validation

```python
def test_model_toxic_bert():
    model = toxic_bert()
    assert isinstance(model, BertForSequenceClassification)
```

Each model variant is tested to ensure it returns the expected Hugging Face transformer architecture:

| Model Function | Expected Architecture |
|----------------|----------------------|
| `toxic_bert()` | `BertForSequenceClassification` |
| `toxic_albert()` | `AlbertForSequenceClassification` |
| `unbiased_toxic_roberta()` | `RobertaForSequenceClassification` |
| `unbiased_albert()` | `AlbertForSequenceClassification` |
| `multilingual_toxic_xlm_r()` | `XLMRobertaForSequenceClassification` |

*Sources: [tests/test_models.py:27-49]()*

#### Prediction Behavior Testing

The framework validates prediction accuracy using standardized test inputs:

```python
def test_original():
    model = Detoxify("original")
    results = model.predict(["shut up, you liar", "i am a jewish woman who is blind"])
    assert results["toxicity"][0] >= 0.7  # Toxic input
    assert results["toxicity"][1] < 0.5   # Non-toxic input
```

Each model variant is tested for:
- Correct number of output classes (6 for original models, 7 for unbiased/multilingual)
- Appropriate toxicity scoring for known toxic vs. non-toxic examples
- Proper handling of multilingual inputs (for multilingual variant)

*Sources: [tests/test_models.py:52-95]()*

### Detoxify Class Integration Testing

```mermaid
graph TD
    subgraph "Test Inputs"
        toxic_input["'shut up, you liar'"]
        nontoxic_input["'i am a jewish woman who is blind'"]
        multilingual_input["'tais toi, tu es un menteur'"]
    end
    
    subgraph "Detoxify Models"
        original["Detoxify('original')"]
        original_small["Detoxify('original-small')"]
        unbiased["Detoxify('unbiased')"]
        unbiased_small["Detoxify('unbiased-small')"]
        multilingual["Detoxify('multilingual')"]
    end
    
    subgraph "Validation Checks"
        class_count["Output Class Count"]
        toxicity_threshold["Toxicity Thresholds"]
        class_presence["Expected Classes Present"]
    end
    
    toxic_input --> original
    nontoxic_input --> original
    toxic_input --> unbiased
    multilingual_input --> multilingual
    
    original --> class_count
    original --> toxicity_threshold
    unbiased --> class_presence
    
    style toxic_input fill:#f9f9f9
    style nontoxic_input fill:#f9f9f9
    style multilingual_input fill:#f9f9f9
```

*Sources: [tests/test_models.py:52-95]()*

## Training Pipeline Testing

### ToxicClassifier Integration Testing

The `test_trainer.py` module provides end-to-end testing of the training pipeline through the `initialize_trainer` function, which orchestrates the complete training workflow:

```python
def initialize_trainer(CONFIG):
    seed_everything(1234)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    model = ToxicClassifier(CONFIG)
    dataset = get_instance(module_data, "dataset", CONFIG)
    trainer = Trainer(
        accelerator="gpu" if torch.cuda.is_available() else "cpu",
        limit_train_batches=2,
        limit_val_batches=2,
        max_epochs=1,
    )
    trainer.fit(model, data_loader, valid_data_loader)
    results = trainer.test(dataloaders=valid_data_loader)
```

*Sources: [tests/test_trainer.py:11-49]()*

### Training Pipeline Components

```mermaid
graph TD
    subgraph "Configuration"
        json_config["Toxic_comment_classification_BERT.json"]
        test_config["Modified Test Config"]
    end
    
    subgraph "Data Pipeline"
        dummy_csv["tests/dummy_data/jigsaw-toxic-comment-classification-challenge/train.csv"]
        JigsawData["JigsawData Classes"]
        DataLoader_train["Training DataLoader"]
        DataLoader_val["Validation DataLoader"]
    end
    
    subgraph "Model Training"
        ToxicClassifier_inst["ToxicClassifier Instance"]
        PLTrainer["PyTorch Lightning Trainer"]
        fit_process["trainer.fit()"]
        test_process["trainer.test()"]
    end
    
    subgraph "Validation"
        test_acc["test_acc > 0.3"]
        seed_everything["seed_everything(1234)"]
    end
    
    json_config --> test_config
    test_config --> ToxicClassifier_inst
    test_config --> JigsawData
    
    dummy_csv --> JigsawData
    JigsawData --> DataLoader_train
    JigsawData --> DataLoader_val
    
    ToxicClassifier_inst --> PLTrainer
    DataLoader_train --> fit_process
    DataLoader_val --> fit_process
    PLTrainer --> fit_process
    
    fit_process --> test_process
    test_process --> test_acc
    
    seed_everything --> fit_process
    
    style ToxicClassifier_inst fill:#f9f9f9
    style PLTrainer fill:#f9f9f9
```

*Sources: [tests/test_trainer.py:11-64]()*

### Test Configuration Management

The training tests use modified configuration files with dummy data paths:

```python
def test_trainer():
    CONFIG = json.load(open("configs/Toxic_comment_classification_BERT.json"))
    CONFIG["dataset"]["args"]["train_csv_file"] = (
        "tests/dummy_data/jigsaw-toxic-comment-classification-challenge/train.csv"
    )
    CONFIG["dataset"]["args"]["test_csv_file"] = (
        "tests/dummy_data/jigsaw-toxic-comment-classification-challenge/test.csv"
    )
    CONFIG["batch_size"] = 2
```

*Sources: [tests/test_trainer.py:52-64]()*

## PyTorch Hub Integration Testing

### Hub Model Loading Tests

The `test_torch_hub.py` module ensures proper integration with PyTorch Hub's model loading mechanism:

```python
def test_torch_hub_bert():
    model = torch.hub.load("unitaryai/detoxify", "toxic_bert", skip_validation=True)
    del model
    gc.collect()
```

### Hub Testing Strategy

```mermaid
graph TD
    subgraph "Hub Functions"
        list_models["torch.hub.list()"]
        load_bert["torch.hub.load('toxic_bert')"]
        load_roberta["torch.hub.load('unbiased_toxic_roberta')"]
        load_multilingual["torch.hub.load('multilingual_toxic_xlm_r')"]
    end
    
    subgraph "Memory Management"
        model_deletion["del model"]
        garbage_collection["gc.collect()"]
    end
    
    subgraph "Model Validation"
        skip_validation["skip_validation=True"]
        unitaryai_repo["'unitaryai/detoxify'"]
    end
    
    list_models --> unitaryai_repo
    load_bert --> skip_validation
    load_roberta --> skip_validation
    load_multilingual --> skip_validation
    
    load_bert --> model_deletion
    load_roberta --> model_deletion
    load_multilingual --> model_deletion
    
    model_deletion --> garbage_collection
    
    style load_bert fill:#f9f9f9
    style load_roberta fill:#f9f9f9
    style load_multilingual fill:#f9f9f9
```

*Sources: [tests/test_torch_hub.py:6-26]()*

## Test Execution and Environment

### Running Tests

Tests are executed using pytest with specific configuration:

```bash
pytest tests --disable-pytest-warnings
```

### Test Dependencies

The testing framework requires additional dependencies specified in `tests/requirements.txt`:

```bash
pip install -r requirements.txt
pip install -r tests/requirements.txt
```

### Test Data Management

The framework includes dummy data files for training pipeline testing:
- `tests/dummy_data/jigsaw-toxic-comment-classification-challenge/train.csv`
- `tests/dummy_data/jigsaw-toxic-comment-classification-challenge/test.csv`

*Sources: [CONTRIBUTING.md:16-20](), [tests/test_trainer.py:54-59]()*

## Testing Best Practices

### Memory Management in Tests

Hub integration tests implement explicit memory cleanup to prevent resource leaks:

```python
def test_torch_hub_bert():
    model = torch.hub.load("unitaryai/detoxify", "toxic_bert", skip_validation=True)
    del model
    gc.collect()
```

### Deterministic Testing

Training tests use seed setting for reproducible results:

```python
seed_everything(1234)
```

### Reduced Resource Usage

Training tests use minimal batch sizes and epochs for faster execution:

```python
trainer = Trainer(
    limit_train_batches=2,
    limit_val_batches=2,
    max_epochs=1,
)
```

*Sources: [tests/test_torch_hub.py:11-19](), [tests/test_trainer.py:12](), [tests/test_trainer.py:40-45]()*

---

# Page: Code Quality and Pre-commit Hooks

# Code Quality and Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



## Purpose and Scope

This document covers the code quality enforcement system and pre-commit hook configuration in the Detoxify repository. It details the automated code quality checks, linting tools, and formatting standards that ensure consistent code style and prevent common issues before commits are made. For information about the broader continuous integration system and automated testing, see [Continuous Integration and Deployment](#7.4).

## Pre-commit System Overview

The Detoxify repository implements a comprehensive pre-commit hook system that automatically enforces code quality standards on every commit. The system is configured to use Python 3.12 as the default language version and integrates with the pre-commit.ci service for automated pull request fixes.

### Pre-commit Hook Execution Flow

```mermaid
flowchart TD
    A["git commit"] --> B["pre-commit triggers"]
    B --> C["end-of-file-fixer"]
    B --> D["trailing-whitespace"]
    B --> E["check-case-conflict"]
    B --> F["check-yaml"]
    B --> G["check-json"]
    B --> H["check-docstring-first"]
    B --> I["pyupgrade"]
    B --> J["yesqa"]
    B --> K["ruff"]
    B --> L["ruff-format"]
    
    C --> M["All hooks pass?"]
    D --> M
    E --> M
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    
    M -->|Yes| N["Commit successful"]
    M -->|No| O["Commit blocked"]
    O --> P["Fix issues and retry"]
    P --> A
```

Sources: [.pre-commit-config.yaml:1-53]()

## Hook Configuration Analysis

The pre-commit configuration is structured into several repositories, each providing specific code quality tools:

### Core Pre-commit Hooks

The base pre-commit hooks repository provides fundamental file formatting and validation:

| Hook ID | Purpose | Function |
|---------|---------|----------|
| `end-of-file-fixer` | Ensures files end with newline | Prevents EOF issues |
| `trailing-whitespace` | Removes trailing whitespace | Maintains clean formatting |
| `check-case-conflict` | Detects case conflicts | Prevents cross-platform issues |
| `check-yaml` | Validates YAML syntax | Ensures configuration files are valid |
| `check-json` | Validates JSON syntax | Ensures data files are parseable |
| `check-docstring-first` | Validates docstring placement | Enforces Python docstring standards |

### Code Modernization Tools

```mermaid
graph TD
    A["pyupgrade"] --> B["--py36-plus argument"]
    B --> C["Modernizes Python syntax"]
    C --> D["Updates deprecated patterns"]
    D --> E["Maintains compatibility with Python 3.6+"]
    
    F["yesqa"] --> G["Analyzes noqa comments"]
    G --> H["Removes unnecessary suppressions"]
    H --> I["Keeps only required noqa statements"]
```

The `pyupgrade` tool automatically modernizes Python code syntax, configured with the `--py36-plus` argument to ensure compatibility with Python 3.6 and later versions. The `yesqa` tool removes unnecessary `# noqa` comments that suppress linting warnings when those warnings are no longer generated.

Sources: [.pre-commit-config.yaml:25-35]()

### Ruff Integration

Ruff serves as the primary linting and formatting engine, providing both code analysis and automatic formatting:

```mermaid
graph TD
    A["ruff"] --> B["--fix argument"]
    B --> C["Automatic issue resolution"]
    C --> D["Code style enforcement"]
    
    E["ruff-format"] --> F["Code formatting"]
    F --> G["Consistent style application"]
    
    A --> H["Static analysis"]
    H --> I["Error detection"]
    I --> J["Code quality validation"]
```

The Ruff configuration includes two separate hooks:
- `ruff` with the `--fix` argument for automatic issue resolution
- `ruff-format` for consistent code formatting

Sources: [.pre-commit-config.yaml:47-52]()

## Pre-commit.ci Integration

The repository integrates with the pre-commit.ci service for automated maintenance and pull request assistance:

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `autofix_prs` | `true` | Automatically applies fixes to pull requests |
| `autoupdate_commit_msg` | `'[pre-commit.ci] pre-commit suggestions'` | Standardizes update commit messages |
| `autoupdate_schedule` | `quarterly` | Sets frequency for dependency updates |

### Pre-commit.ci Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub"
    participant PC as "pre-commit.ci"
    participant Repo as "Repository"
    
    Dev->>GH: Creates pull request
    GH->>PC: Triggers pre-commit.ci
    PC->>Repo: Runs pre-commit hooks
    
    alt Hooks pass
        PC->>GH: ✅ All checks pass
    else Hooks fail
        PC->>Repo: Applies automatic fixes
        PC->>GH: 🔧 Auto-fix commit
        PC->>GH: Re-runs validation
    end
    
    Note over PC: Quarterly dependency updates
    PC->>Repo: Updates hook versions
    PC->>GH: "[pre-commit.ci] pre-commit suggestions"
```

Sources: [.pre-commit-config.yaml:7-12]()

## Development Workflow Integration

The pre-commit system integrates seamlessly with the standard development workflow, providing immediate feedback and automatic fixes:

### Hook Repository Versions

The configuration specifies exact versions for reproducible builds:

| Repository | Version | Components |
|------------|---------|------------|
| `pre-commit/pre-commit-hooks` | `v4.6.0` | Core validation hooks |
| `asottile/pyupgrade` | `v3.16.0` | Python syntax modernization |
| `asottile/yesqa` | `v1.5.0` | Unnecessary noqa removal |
| `astral-sh/ruff-pre-commit` | `v0.3.3` | Linting and formatting |

### Future Extensions

The configuration includes a commented section for potential Markdown formatting integration:

```mermaid
graph TD
    A["mdformat"] --> B["Markdown formatting"]
    B --> C["mdformat-gfm"]
    B --> D["mdformat-black"]
    B --> E["mdformat_frontmatter"]
    
    F["TODO: Implementation"] --> A
    
    style A fill:#f9f,stroke:#333,stroke-dasharray: 5 5
    style F fill:#fff2cc,stroke:#d6b656
```

The commented `mdformat` configuration suggests planned support for Markdown file formatting with GitHub Flavored Markdown, Black-style formatting, and frontmatter support.

Sources: [.pre-commit-config.yaml:37-45]()

## Setup and Usage

### Installation and Activation

To set up pre-commit hooks in a local development environment:

1. Install pre-commit: `pip install pre-commit`
2. Install hooks: `pre-commit install`
3. Run manually: `pre-commit run --all-files`

### Hook Execution Context

The hooks execute in the Python 3.12 environment as specified by the `default_language_version` configuration. This ensures consistency across different development environments and matches the project's target Python version.

### Integration with Development Tools

The pre-commit system complements other development tools in the repository by providing the first line of quality assurance before code reaches the continuous integration system. This early intervention reduces CI/CD cycle times and maintains consistent code quality standards.

Sources: [.pre-commit-config.yaml:4-5]()

---

# Page: Continuous Integration and Deployment

# Continuous Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-testing.yml](.github/workflows/ci-testing.yml)
- [.github/workflows/update_wheels.yml](.github/workflows/update_wheels.yml)

</details>



This document covers the automated testing, quality assurance, and release processes for the Detoxify project. It explains the GitHub Actions workflows that ensure code quality and automate the distribution of new releases to PyPI.

For information about development environment setup and local testing, see [Development Environment](#7.1). For details about the testing framework and test structure, see [Testing Framework](#7.2). For code quality tools and pre-commit hooks, see [Code Quality and Pre-commit Hooks](#7.3).

## CI/CD Pipeline Overview

The Detoxify project uses GitHub Actions to implement a comprehensive CI/CD pipeline with two main workflows:

| Workflow | Purpose | Trigger | Target |
|----------|---------|---------|---------|
| `ci-testing.yml` | Continuous Integration | Push/PR to master, daily schedule | Multi-OS testing and validation |
| `update_wheels.yml` | Release and Deployment | Release publication | PyPI package distribution |

### CI/CD Architecture

```mermaid
graph TD
    DEV["Developer"] --> COMMIT["git push / PR"]
    COMMIT --> CI_TRIGGER["CI Workflow Trigger"]
    
    subgraph "Continuous Integration"
        CI_TRIGGER --> MATRIX_BUILD["Matrix Build Strategy"]
        MATRIX_BUILD --> UBUNTU["ubuntu-24.04<br/>Python 3.11"]
        MATRIX_BUILD --> MACOS["macos-latest<br/>Python 3.11"] 
        MATRIX_BUILD --> WINDOWS["windows-2025<br/>Python 3.11"]
        
        UBUNTU --> SETUP_U["Environment Setup"]
        MACOS --> SETUP_M["Environment Setup<br/>+ brew install libomp"]
        WINDOWS --> SETUP_W["Environment Setup"]
        
        SETUP_U --> CACHE_U["Pip Cache"]
        SETUP_M --> CACHE_M["Pip Cache"]
        SETUP_W --> CACHE_W["Pip Cache"]
        
        CACHE_U --> DEPS_U["Install Dependencies"]
        CACHE_M --> DEPS_M["Install Dependencies"]
        CACHE_W --> DEPS_W["Install Dependencies"]
        
        DEPS_U --> TEST_U["pytest + coverage"]
        DEPS_M --> TEST_M["pytest + coverage"]
        DEPS_W --> TEST_W["pytest + coverage"]
        
        TEST_U --> REPORT_U["Coverage Report"]
        TEST_M --> REPORT_M["Coverage Report"]
        TEST_W --> REPORT_W["Coverage Report"]
    end
    
    RELEASE_TAG["GitHub Release"] --> DEPLOY_TRIGGER["Release Workflow Trigger"]
    
    subgraph "Release and Deployment"
        DEPLOY_TRIGGER --> BUILD_DIST["Build SDist + Wheel"]
        BUILD_DIST --> UPLOAD_ARTIFACT["Upload Artifacts"]
        UPLOAD_ARTIFACT --> CHECK_META["Check Metadata"]
        CHECK_META --> PUBLISH_PYPI["Publish to PyPI"]
    end
    
    SCHEDULE["Daily Schedule<br/>30 7 * * *"] --> CI_TRIGGER
```

Sources: [.github/workflows/ci-testing.yml:1-73](), [.github/workflows/update_wheels.yml:1-42]()

## Continuous Integration Workflow

The CI workflow (`ci-testing.yml`) implements comprehensive automated testing across multiple operating systems and provides detailed feedback on code quality and test coverage.

### Trigger Configuration

The CI workflow is triggered by three different events:

```mermaid
graph TD
    PUSH["Push to master"] --> CI["ci-testing.yml"]
    PR["Pull Request to master"] --> CI
    SCHEDULE["Daily Cron<br/>30 7 * * *"] --> CI
    
    subgraph "CI Workflow Configuration"
        CI --> MATRIX["Matrix Strategy"]
        MATRIX --> OS_MATRIX["OS Matrix:<br/>ubuntu-24.04<br/>macos-latest<br/>windows-2025"]
        MATRIX --> PYTHON_MATRIX["Python Matrix:<br/>3.11"]
        MATRIX --> TIMEOUT["Timeout: 35 minutes"]
    end
```

The workflow uses a fail-fast strategy set to `false`, ensuring that all OS combinations are tested even if one fails.

Sources: [.github/workflows/ci-testing.yml:4-26]()

### Environment Setup and Dependencies

Each CI job follows a standardized setup process with OS-specific configurations:

| Step | Ubuntu/Windows | macOS |
|------|----------------|-------|
| Python Setup | `actions/setup-python@v2` | `actions/setup-python@v2` |
| OS Dependencies | None | `brew install libomp` |
| Pip Caching | Standard pip cache | Standard pip cache |
| Dependencies | `pip install -e '.[dev]'` | `pip install -e '.[dev]'` |
| Test Requirements | `pip install --requirement tests/requirements.txt` | `pip install --requirement tests/requirements.txt` |

The macOS-specific setup includes installing `libomp` to resolve PyTorch compatibility issues, as referenced in the workflow comments.

Sources: [.github/workflows/ci-testing.yml:29-63]()

### Testing and Coverage Pipeline

```mermaid
graph TD
    DEPS_INSTALL["Dependencies Installed"] --> TEST_EXEC["Test Execution"]
    
    subgraph "Test Execution Phase"
        TEST_EXEC --> COVERAGE_RUN["coverage run --source src,detoxify"]
        COVERAGE_RUN --> PYTEST_CMD["-m pytest src tests -v"]
        PYTEST_CMD --> JUNIT_OUTPUT["--junitxml=junit/test-results-OS-PYTHON.xml"]
    end
    
    subgraph "Coverage Reporting"
        JUNIT_OUTPUT --> SUCCESS_CHECK["if: success()"]
        SUCCESS_CHECK --> COVERAGE_REPORT["coverage report"]
    end
    
    subgraph "Test Scope"
        TEST_SOURCES["Source Coverage:<br/>src/, detoxify/"]
        TEST_DIRS["Test Directories:<br/>src/, tests/"]
    end
    
    COVERAGE_RUN --> TEST_SOURCES
    PYTEST_CMD --> TEST_DIRS
```

The testing phase uses `coverage` to track code coverage across both the `src` and `detoxify` directories, ensuring comprehensive test coverage measurement. Test results are output in JUnit XML format for integration with CI reporting tools.

Sources: [.github/workflows/ci-testing.yml:65-72]()

## Release and Deployment Process

The release workflow (`update_wheels.yml`) automates the process of building and publishing packages to PyPI when a new release is created on GitHub.

### Release Workflow Architecture

```mermaid
graph TD
    GITHUB_RELEASE["GitHub Release Published"] --> RELEASE_TRIGGER["Release Workflow Trigger"]
    
    subgraph "Build Phase"
        RELEASE_TRIGGER --> CHECKOUT["actions/checkout@v4"]
        CHECKOUT --> BUILD_DIST["pipx run build"]
        BUILD_DIST --> BUILD_OUTPUTS["SDist + Wheel Files"]
    end
    
    subgraph "Validation Phase"
        BUILD_OUTPUTS --> UPLOAD_ARTIFACTS["Upload Artifacts<br/>name: cibw-sdist"]
        UPLOAD_ARTIFACTS --> METADATA_CHECK["pipx run twine check dist/*"]
    end
    
    subgraph "Publication Phase"  
        METADATA_CHECK --> DEPLOY_CONDITION["if: github.event_name == 'release'<br/>AND github.event.action == 'published'"]
        DEPLOY_CONDITION --> DOWNLOAD_ARTIFACTS["Download Artifacts<br/>pattern: cibw-*"]
        DOWNLOAD_ARTIFACTS --> PYPI_PUBLISH["pypa/gh-action-pypi-publish@release/v1"]
        PYPI_PUBLISH --> PYPI_TOKEN["Authentication:<br/>PYPI_TOKEN secret"]
    end
    
    subgraph "Environment Configuration"
        PYPI_ENVIRONMENT["environment: pypi"]
        PYPI_PUBLISH --> PYPI_ENVIRONMENT
    end
```

Sources: [.github/workflows/update_wheels.yml:3-42]()

### Build and Distribution Process

The release process consists of two main jobs with specific responsibilities:

| Job | Purpose | Key Actions |
|-----|---------|-------------|
| `dist` | Build package distributions | `pipx run build`, artifact upload, metadata validation |
| `publish` | Deploy to PyPI | Artifact download, PyPI publication with token authentication |

The `dist` job builds both source distributions (sdist) and wheel packages using the modern `build` tool via `pipx`. The built packages are then validated using `twine check` to ensure metadata compliance before upload.

The `publish` job depends on successful completion of the `dist` job and only executes when the trigger is a published GitHub release. It uses the official PyPI publishing action with token-based authentication.

Sources: [.github/workflows/update_wheels.yml:9-42]()

### Security and Environment Configuration

The deployment process implements several security measures:

- **Environment Protection**: The `publish` job runs in a `pypi` environment, allowing for additional protection rules
- **Token Authentication**: Uses `PYPI_TOKEN` secret for secure PyPI authentication  
- **Conditional Execution**: Publication only occurs on actual release events, not pre-releases or drafts
- **Artifact Verification**: All packages are validated with `twine check` before publication

Sources: [.github/workflows/update_wheels.yml:28-41]()

## Pipeline Integration Points

The CI/CD pipeline integrates with several other system components:

### Code Quality Integration

The CI pipeline works in conjunction with pre-commit hooks to ensure code quality:

```mermaid
graph TD
    DEV_COMMIT["Developer Commit"] --> PRECOMMIT["Pre-commit Hooks"]
    PRECOMMIT --> LOCAL_CHECKS["ruff, pyright, yesqa, pyupgrade"]
    LOCAL_CHECKS --> PUSH["git push"]
    PUSH --> CI_PIPELINE["CI Testing Pipeline"]
    
    subgraph "Quality Gate Enforcement"
        CI_PIPELINE --> MULTI_OS_TEST["Multi-OS Testing"]
        MULTI_OS_TEST --> COVERAGE_CHECK["Coverage Reporting"]
        COVERAGE_CHECK --> MERGE_GATE["Merge Approval"]
    end
    
    subgraph "Release Quality Assurance"
        MERGE_GATE --> RELEASE_PREP["Release Preparation"]
        RELEASE_PREP --> BUILD_VALIDATION["Build + Metadata Check"]
        BUILD_VALIDATION --> PYPI_DEPLOY["PyPI Deployment"]
    end
```

### Dependency and Caching Strategy

The CI system implements intelligent caching to optimize build times:

- **Pip Cache Key**: `${{ runner.os }}-py${{ matrix.python-version }}-${{ hashFiles('requirements.txt') }}`
- **Cache Restore**: Falls back to OS and Python version-specific caches
- **Cross-Platform**: Separate caches maintained for each OS in the matrix

This caching strategy ensures that dependency installation is optimized while maintaining isolation between different environment combinations.

Sources: [.github/workflows/ci-testing.yml:43-54]()