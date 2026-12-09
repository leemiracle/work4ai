<!-- source: DeepWiki mcp.deepwiki.com · repo unitaryai/detoxify · page 1 Overview · fetched 2026-11-28 -->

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

