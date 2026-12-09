<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/model-soups · page 6 Examples and Demonstrations · fetched 2026-11-28 -->

# Examples and Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune.py](finetune.py)
- [wise-ft-example.py](wise-ft-example.py)
- [zeroshot.py](zeroshot.py)

</details>



This document covers the standalone example scripts that demonstrate key techniques used in the model soups research. These scripts provide focused, minimal implementations of zero-shot classification, fine-tuning, and WiSE-FT (Weight-space Ensembling of Fine-tuned models) techniques.

For the main experimental pipeline that combines 72 models into soups, see [Core Pipeline](#2). For advanced model combination techniques, see [Model Combination Techniques](#3).

## Overview

The repository includes three primary demonstration scripts that illustrate different aspects of the model soups methodology:

| Script | Purpose | Key Technique |
|--------|---------|---------------|
| `zeroshot.py` | Zero-shot image classification | CLIP text-image alignment |
| `finetune.py` | Model fine-tuning on ImageNet | Supervised learning with pre-trained features |
| `wise-ft-example.py` | Weight interpolation demonstration | Linear interpolation between model parameters |

These examples serve as educational tools and starting points for researchers wanting to understand or extend the core techniques.

```mermaid
graph TB
    subgraph "Example Scripts Architecture"
        ZeroShot["zeroshot.py<br/>Zero-shot Classification"]
        FineTune["finetune.py<br/>Fine-tuning Pipeline"]
        WiseFT["wise-ft-example.py<br/>WiSE-FT Demonstration"]
    end
    
    subgraph "Shared Infrastructure"
        Utils["utils.py<br/>ModelWrapper, test_model_on_dataset"]
        Datasets["datasets/*<br/>ImageNet, ImageNetR, etc."]
        Templates["openai_imagenet_template.py<br/>Text templates"]
    end
    
    subgraph "External Dependencies"
        CLIP["CLIP<br/>Pre-trained models"]
        PyTorch["PyTorch<br/>Deep learning framework"]
        TIMM["timm<br/>Data augmentation"]
    end
    
    ZeroShot --> Utils
    FineTune --> Utils
    WiseFT --> Utils
    
    ZeroShot --> Datasets
    FineTune --> Datasets
    WiseFT --> Datasets
    
    ZeroShot --> Templates
    FineTune --> Templates
    
    Utils --> CLIP
    Utils --> PyTorch
    FineTune --> TIMM
```

**Sources:** `zeroshot.py`, `finetune.py`, `wise-ft-example.py`, `utils.py`

## Zero-shot Classification Workflow

The `zeroshot.py` script demonstrates how to perform zero-shot image classification using CLIP models without any task-specific training.

### Core Process

The zero-shot classification process involves building a classifier from text descriptions of class names:

```mermaid
flowchart LR
    subgraph "Input Processing"
        ClassNames["dset.classnames<br/>['dog', 'cat', ...]"]
        Templates["openai_imagenet_template<br/>['a photo of a {}', ...]"]
    end
    
    subgraph "Text Encoding"
        TextGen["Text Generation<br/>template(classname)"]
        Tokenize["clip.tokenize<br/>Convert to tokens"]
        TextEncode["model.encode_text<br/>Generate embeddings"]
        Normalize1["L2 Normalization<br/>class_embeddings.norm()"]
    end
    
    subgraph "Classifier Construction"
        Average["Mean Pooling<br/>class_embeddings.mean(dim=0)"]
        Normalize2["Final Normalization<br/>class_embedding.norm()"]
        Stack["torch.stack<br/>zeroshot_weights"]
    end
    
    subgraph "Model Evaluation"
        ModelWrapper["ModelWrapper<br/>initialize with weights"]
        TestDataset["test_model_on_dataset<br/>Evaluate accuracy"]
    end
    
    ClassNames --> TextGen
    Templates --> TextGen
    TextGen --> Tokenize
    Tokenize --> TextEncode
    TextEncode --> Normalize1
    Normalize1 --> Average
    Average --> Normalize2
    Normalize2 --> Stack
    Stack --> ModelWrapper
    ModelWrapper --> TestDataset
```

**Sources:** [zeroshot.py:51-64](), [zeroshot.py:77-93]()

### Key Implementation Details

The `zeroshot_classifier` function builds classification weights by:

1. **Text Template Processing**: For each class name, multiple text templates are applied [zeroshot.py:56]()
2. **Text Encoding**: Templates are tokenized and encoded using CLIP's text encoder [zeroshot.py:57-58]()  
3. **Embedding Normalization**: Text embeddings are L2-normalized for stable comparison [zeroshot.py:59]()
4. **Template Averaging**: Multiple template embeddings per class are averaged [zeroshot.py:60]()
5. **Weight Construction**: Final classifier weights are constructed and scaled [zeroshot.py:63-64]()

The script supports multiple datasets through dynamic import: [zeroshot.py:78]()
```python
dset = getattr(datasets, args.dataset)(preprocess, location=args.data_location, ...)
```

**Sources:** [zeroshot.py:51-64](), [zeroshot.py:67-93]()

## Fine-tuning Implementation

The `finetune.py` script provides a complete pipeline for fine-tuning CLIP models on ImageNet using supervised learning.

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Preparation"
        ImageNet98p["ImageNet98p<br/>98% train split"]
        ImageNet["ImageNet<br/>Full test set"]
        Preprocess["preprocess<br/>Image transforms"]
        DataAug["timm transforms<br/>Optional augmentation"]
    end
    
    subgraph "Model Initialization"
        CLIPLoad["clip.load<br/>Base model"]
        ZeroshotClf["zeroshot_classifier<br/>Initial weights"]
        ModelWrap["ModelWrapper<br/>Add classification head"]
        DataParallel["torch.nn.DataParallel<br/>Multi-GPU support"]
    end
    
    subgraph "Training Loop"
        AdamW["torch.optim.AdamW<br/>Optimizer"]
        CosineLR["cosine_lr<br/>Learning rate scheduling"]
        CrossEntropy["torch.nn.CrossEntropyLoss<br/>Loss function"]
        GradClip["torch.nn.utils.clip_grad_norm_<br/>Gradient clipping"]
    end
    
    subgraph "Evaluation and Checkpointing"
        Validation["Validation Loop<br/>test_model_on_dataset"]
        SaveModel["torch.save<br/>model.module.state_dict()"]
    end
    
    ImageNet98p --> ModelWrap
    CLIPLoad --> ZeroshotClf
    ZeroshotClf --> ModelWrap
    ModelWrap --> DataParallel
    DataParallel --> AdamW
    AdamW --> CosineLR
    CosineLR --> CrossEntropy
    CrossEntropy --> GradClip
    GradClip --> Validation
    Validation --> SaveModel
```

**Sources:** [finetune.py:88-122](), [finetune.py:124-181]()

### Training Configuration

The fine-tuning process uses several key components:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Dataset Split** | `ImageNet98p` | 98% train, 2% held-out validation [finetune.py:98]() |
| **Initialization** | `zeroshot_classifier` | Warm-start with zero-shot weights [finetune.py:100]() |
| **Scheduler** | `cosine_lr` with warmup | Learning rate scheduling [finetune.py:116]() |
| **Regularization** | Gradient clipping (1.0) | Training stability [finetune.py:141]() |
| **Checkpointing** | Per-epoch saving | Model persistence [finetune.py:120-122](), [finetune.py:179-181]() |

The training loop implements standard supervised learning with evaluation after each epoch [finetune.py:124-181]().

**Sources:** [finetune.py:79-181]()

## WiSE-FT Demonstration

The `wise-ft-example.py` script demonstrates Weight-space Ensembling of Fine-tuned models, which interpolates between zero-shot and fine-tuned model parameters.

### Parameter Interpolation Process

```mermaid
flowchart LR
    subgraph "Model Download"
        Download1["wget.download<br/>zero-shot-vit-l14.pt"]
        Download2["wget.download<br/>checkpoint-4-vit-l14.pt"]
    end
    
    subgraph "State Dict Loading"
        LoadZero["torch.load<br/>zero_shot_sd"]
        LoadFT["torch.load<br/>ft_sd"]
    end
    
    subgraph "Parameter Interpolation"
        Interpolate["Linear Combination<br/>(1-α)×zero + α×finetune"]
    end
    
    subgraph "Model Evaluation"
        GetModel1["get_model_from_sd<br/>Zero-shot model"]
        GetModel2["get_model_from_sd<br/>Fine-tuned model"]
        GetModel3["get_model_from_sd<br/>WiSE-FT model"]
        
        Eval1["test_model_on_dataset<br/>ImageNet, ImageNetR"]
        Eval2["test_model_on_dataset<br/>ImageNet, ImageNetR"]
        Eval3["test_model_on_dataset<br/>ImageNet, ImageNetR"]
    end
    
    Download1 --> LoadZero
    Download2 --> LoadFT
    LoadZero --> Interpolate
    LoadFT --> Interpolate
    
    LoadZero --> GetModel1
    LoadFT --> GetModel2
    Interpolate --> GetModel3
    
    GetModel1 --> Eval1
    GetModel2 --> Eval2
    GetModel3 --> Eval3
```

**Sources:** [wise-ft-example.py:48-79]()

### Weight Interpolation Formula

The core interpolation is performed using a simple linear combination [wise-ft-example.py:69]():

```python
wise_ft_sd = {k : zero_shot_sd[k] * (1 - args.alpha) + ft_sd[k] * args.alpha for k in zero_shot_sd}
```

Where `alpha` controls the interpolation weight (default 0.75), balancing between:
- **Zero-shot model**: Better out-of-distribution robustness
- **Fine-tuned model**: Better in-distribution performance

### Expected Performance Results

The script includes expected performance benchmarks in comments [wise-ft-example.py:81-91]():

| Model Type | ImageNet Accuracy | ImageNet-R Accuracy |
|------------|-------------------|---------------------|
| Zero-shot ViT-L | 75.5% | 87.8% |
| Fine-tuned ViT-L | 85.5% | 84.3% |
| WiSE-FT (α=0.75) | 86.0% | 87.4% |

The WiSE-FT model achieves the best of both worlds: high in-distribution accuracy while maintaining robustness.

**Sources:** [wise-ft-example.py:45-91]()

## Common Patterns and Utilities

All example scripts share several common patterns and utility functions that facilitate consistent evaluation and model handling.

### Shared Infrastructure Components

```mermaid
graph TB
    subgraph "Argument Parsing"
        DataLoc["--data-location<br/>~/data"]
        ModelLoc["--model-location<br/>~/ssd/checkpoints/soups"]
        BatchSize["--batch-size<br/>256/512"]
        Workers["--workers<br/>4/8"]
    end
    
    subgraph "Model Management"
        CLIPLoad["clip.load<br/>Base model loading"]
        GetModelSD["get_model_from_sd<br/>State dict to model"]
        ModelWrap["ModelWrapper<br/>Standardized interface"]
        TestModel["test_model_on_dataset<br/>Evaluation function"]
    end
    
    subgraph "Template System"
        OpenAITemplate["openai_imagenet_template<br/>Standard templates"]
        CustomTemplate["custom_template<br/>Simple 'a photo of' format"]
    end
    
    DataLoc --> CLIPLoad
    ModelLoc --> GetModelSD
    CLIPLoad --> ModelWrap
    GetModelSD --> ModelWrap
    ModelWrap --> TestModel
    
    OpenAITemplate --> ModelWrap
    CustomTemplate --> ModelWrap
```

**Sources:** [zeroshot.py:12-49](), [finetune.py:17-77](), [wise-ft-example.py:11-43]()

### Standard Evaluation Pattern

All scripts follow a consistent evaluation pattern:

1. **Model Loading**: Load base CLIP model [zeroshot.py:77](), [finetune.py:88](), [wise-ft-example.py:62]()
2. **Dataset Preparation**: Initialize dataset with preprocessing [zeroshot.py:78](), [finetune.py:98-99]()
3. **Model Wrapping**: Use `ModelWrapper` for standardized interface [zeroshot.py:83](), [finetune.py:104]()
4. **GPU Setup**: Enable CUDA and DataParallel support [zeroshot.py:87-89](), [finetune.py:108-110]()
5. **Evaluation**: Use `test_model_on_dataset` for accuracy computation [zeroshot.py:91](), [wise-ft-example.py:78]()

This standardization ensures consistent results across different experimental conditions and makes the examples easy to understand and extend.

**Sources:** [utils.py](), [zeroshot.py:67-93](), [finetune.py:79-181](), [wise-ft-example.py:45-79]()

---

