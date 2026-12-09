<!-- source: DeepWiki mcp.deepwiki.com · repo unitaryai/detoxify · page 2 Core Library · fetched 2026-11-28 -->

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

