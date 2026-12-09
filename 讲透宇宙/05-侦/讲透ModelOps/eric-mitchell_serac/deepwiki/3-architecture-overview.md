<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/serac · page 3 Architecture Overview · fetched 2026-11-28 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [editable_model.py](editable_model.py)
- [models.py](models.py)

</details>



This document provides a comprehensive overview of the SERAC system architecture, focusing on the core abstractions, infrastructure components, and how they interact to enable model editing research. The material covers the foundational classes, model management systems, and supporting infrastructure that enable the implementation of various model editing algorithms.

For details on specific editing algorithms, see [Model Editing Algorithms](#4). For information about data processing components, see [Data Processing](#5). For configuration details, see [Configuration System](#2.2).

## System Architecture Overview

The SERAC framework is built around a modular architecture that separates concerns between model editing algorithms, base model management, and supporting infrastructure. The system uses a configuration-driven approach with Hydra to manage complex experimental setups.

### Core System Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        HydraConfig["Hydra Configuration Manager"]
        AlgConfigs["Algorithm Configs (alg/*.yaml)"]
        ModelConfigs["Model Configs (model/*.yaml)"]
        ExpConfigs["Experiment Configs (experiment/*.yaml)"]
    end
    
    subgraph "Core Abstractions"
        EditableModel["EditableModel Base Class"]
        ModelLoader["get_model() Function"]
        TokenizerLoader["get_tokenizer() Function"]
    end
    
    subgraph "Model Management"
        BertClassifier["BertClassifier"]
        CastModule["CastModule"]
        TransformerModels["Transformer Models (T5, BERT, BlenderBot)"]
        DropoutReplace["replace_dropout() Function"]
    end
    
    subgraph "Algorithm Implementations"
        REPAlg["REP/SERAC Algorithm"]
        ENNAlg["ENN Algorithm"] 
        FTAlg["FT Algorithm"]
        GTNAlg["GTN Algorithm"]
        LUAlg["LU Algorithm"]
    end
    
    subgraph "Infrastructure"
        LossFunctions["Loss Functions (masked_log_probs)"]
        Metrics["Evaluation Metrics"]
        NeuralNets["Neural Network Components"]
        Hooks["Gradient Hooks"]
    end
    
    HydraConfig --> EditableModel
    AlgConfigs --> REPAlg
    AlgConfigs --> ENNAlg
    AlgConfigs --> FTAlg
    AlgConfigs --> GTNAlg
    AlgConfigs --> LUAlg
    
    ModelConfigs --> ModelLoader
    ModelLoader --> BertClassifier
    ModelLoader --> TransformerModels
    ModelLoader --> CastModule
    
    EditableModel --> REPAlg
    EditableModel --> ENNAlg
    EditableModel --> FTAlg
    EditableModel --> GTNAlg
    EditableModel --> LUAlg
    
    REPAlg --> LossFunctions
    ENNAlg --> Hooks
    FTAlg --> Metrics
    GTNAlg --> NeuralNets
```

**Sources:** [editable_model.py:1-37](), [models.py:90-185]()

## EditableModel Base Class

The `EditableModel` class serves as the foundational abstraction for all model editing algorithms in the framework. It defines a common interface that enables different editing approaches to be used interchangeably while maintaining consistent behavior across the system.

### EditableModel Interface

```mermaid
classDiagram
    class EditableModel {
        +model
        +config
        +model_constructor
        +edit_loss_fn
        +loc_loss_fn
        +__init__(model, config, model_constructor)
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
        +outer_parameters(grouped)
        +generate(*args, **kwargs)
        +base_loss(input_ids, attention_masks, label_ids)
    }
    
    class REPAlgorithm {
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
    }
    
    class ENNAlgorithm {
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
    }
    
    class FTAlgorithm {
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
    }
    
    EditableModel <|-- REPAlgorithm
    EditableModel <|-- ENNAlgorithm
    EditableModel <|-- FTAlgorithm
```

The `EditableModel` class provides several key components:

- **Model Wrapper**: Wraps the underlying transformer model and provides a consistent interface
- **Loss Functions**: Defines `edit_loss_fn` and `loc_loss_fn` using `masked_log_probs` for computing editing and locality losses
- **Forward Pass**: Delegates to the underlying model through `_logits` utility function
- **Abstract Edit Method**: Defines the `edit()` method that must be implemented by subclasses
- **Parameter Management**: Provides `outer_parameters()` method for optimization

**Sources:** [editable_model.py:7-36]()

## Model Management Infrastructure

The system includes sophisticated model loading and management capabilities that handle various transformer architectures, custom modifications, and precision optimizations.

### Model Loading Architecture

```mermaid
graph TD
    subgraph "get_model Function Flow"
        ConfigInput["Config Input"]
        ClassCheck["config.model.class_name Check"]
        BertPath["BertClassifier Creation"]
        TransformerPath["Transformers Library Loading"]
        StateDict["State Dict Loading (config.model.pt)"]
        DropoutConfig["Dropout Configuration"]
        PrecisionHandling["Precision Handling (half/no_grad_layers)"]
        CastModuleWrap["CastModule Wrapping"]
        InnerParamValidation["Inner Parameters Validation"]
        ModelReturn["Model Return"]
    end
    
    ConfigInput --> ClassCheck
    ClassCheck -->|"BertClassifier"| BertPath
    ClassCheck -->|"Other"| TransformerPath
    BertPath --> StateDict
    TransformerPath --> StateDict
    StateDict --> DropoutConfig
    DropoutConfig --> PrecisionHandling
    PrecisionHandling --> CastModuleWrap
    CastModuleWrap --> InnerParamValidation
    InnerParamValidation --> ModelReturn
```

### Key Model Management Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `get_model()` | Main model loading function with configuration support | [models.py:90-185]() |
| `BertClassifier` | Custom BERT-based classifier for relevance detection | [models.py:46-72]() |
| `CastModule` | Precision casting wrapper for mixed-precision training | [models.py:13-44]() |
| `replace_dropout()` | Dropout replacement with fixable dropout modules | [models.py:74-88]() |
| `get_tokenizer()` | Tokenizer loading with configuration support | [models.py:188-190]() |

The `get_model()` function handles several advanced features:

- **Multi-Architecture Support**: Supports both custom classes like `BertClassifier` and standard transformers
- **State Dict Loading**: Loads pretrained weights with automatic prefix handling
- **Precision Optimization**: Supports half-precision with `CastModule` wrapping for gradient computation
- **Dropout Configuration**: Global dropout rate setting across model components
- **Layer Freezing**: Supports freezing lower layers while keeping upper layers trainable

**Sources:** [models.py:90-185](), [models.py:46-72](), [models.py:13-44]()

## Configuration System Architecture

The framework uses Hydra for hierarchical configuration management, enabling complex experimental setups with algorithm, model, and experiment-specific parameters.

### Configuration Hierarchy

```mermaid
graph LR
    subgraph "Configuration Files"
        MainConfig["config.yaml"]
        AlgYamls["alg/enn.yaml<br/>alg/ft.yaml<br/>alg/gtn.yaml<br/>alg/lu.yaml<br/>alg/rep.yaml"]
        ModelYamls["model/bert-base.yaml<br/>model/blender-small.yaml<br/>model/t5large.yaml"]
        ExpYamls["experiment/fnli.yaml<br/>experiment/qa.yaml<br/>experiment/sent.yaml"]
    end
    
    subgraph "Runtime Configuration"
        HydraComposer["Hydra Composer"]
        FinalConfig["Final Merged Config"]
    end
    
    subgraph "System Components"
        EditableModelInit["EditableModel.__init__()"]
        ModelLoader["get_model()"]
        DatasetLoader["Dataset Loading"]
    end
    
    MainConfig --> HydraComposer
    AlgYamls --> HydraComposer
    ModelYamls --> HydraComposer
    ExpYamls --> HydraComposer
    
    HydraComposer --> FinalConfig
    FinalConfig --> EditableModelInit
    FinalConfig --> ModelLoader
    FinalConfig --> DatasetLoader
```

The configuration system enables:

- **Modular Composition**: Separate configuration files for algorithms, models, and experiments
- **Override Capability**: Command-line parameter overrides for experimentation
- **Validation**: Automatic validation of model parameters against actual model structure
- **Precision Control**: Configuration-driven mixed precision and layer freezing

**Sources:** [models.py:131-134](), [editable_model.py:8-13]()

## Training and Evaluation Infrastructure

The framework includes specialized infrastructure for model editing training and evaluation, including custom loss functions, gradient handling, and precision management.

### Infrastructure Components

```mermaid
graph TB
    subgraph "Loss and Metrics"
        MaskedLogProbs["masked_log_probs()"]
        EditLossFn["edit_loss_fn"]
        LocLossFn["loc_loss_fn"] 
        ShiftTargets["shift_targets()"]
    end
    
    subgraph "Model Utilities"
        LogitsUtil["_logits()"]
        ForwardPass["EditableModel.forward()"]
        GenerateMethod["EditableModel.generate()"]
    end
    
    subgraph "Precision Management"
        CastModuleComp["CastModule"]
        InCast["in_cast: torch.dtype"]
        OutCast["out_cast: torch.dtype"]
        CastMethod["cast() method"]
    end
    
    subgraph "Optimization"
        OuterParams["outer_parameters()"]
        GroupedParams["grouped=True/False"]
        LearningRate["config.lr"]
    end
    
    EditLossFn --> MaskedLogProbs
    LocLossFn --> MaskedLogProbs
    MaskedLogProbs --> ShiftTargets
    
    ForwardPass --> LogitsUtil
    
    InCast --> CastMethod
    OutCast --> CastMethod
    CastMethod --> CastModuleComp
    
    OuterParams --> GroupedParams
    GroupedParams --> LearningRate
```

### Key Infrastructure Features

The training infrastructure provides:

- **Unified Loss Functions**: Both editing and locality losses use `masked_log_probs` with configurable target shifting
- **Flexible Forward Pass**: Consistent logit extraction through `_logits` utility across different model types
- **Precision Casting**: `CastModule` enables mixed-precision training with automatic type casting
- **Parameter Grouping**: Support for grouped parameters with different learning rates
- **Generation Support**: Direct delegation to underlying model's generation capabilities

The `EditableModel` base class integrates these infrastructure components to provide a consistent interface across all editing algorithms while allowing for algorithm-specific customizations.

**Sources:** [editable_model.py:15-24](), [models.py:13-44](), [editable_model.py:26-33]()

---

