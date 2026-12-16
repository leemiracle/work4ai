<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 5 Model Architectures · fetched 2026-11-19 -->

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

