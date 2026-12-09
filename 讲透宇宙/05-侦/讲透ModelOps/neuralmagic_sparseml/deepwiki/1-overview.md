<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.MAINTAINERS](.MAINTAINERS)
- [LICENSE-ULTRALYTICS](LICENSE-ULTRALYTICS)
- [MANIFEST.in](MANIFEST.in)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/code.md](docs/source/code.md)
- [docs/source/installation.md](docs/source/installation.md)
- [docs/source/onnx_export.md](docs/source/onnx_export.md)
- [setup.py](setup.py)
- [src/sparseml/pytorch/base.py](src/sparseml/pytorch/base.py)

</details>



This document provides a comprehensive overview of SparseML, its architecture, core concepts, and how the major subsystems work together to enable neural network optimization. 

SparseML is a machine learning optimization framework that applies sparsification techniques (pruning, quantization, distillation) to neural networks through a recipe-driven architecture. It supports multiple ML frameworks and provides unified APIs for training sparse models and exporting them for deployment, particularly targeting ONNX format and the DeepSparse inference engine.

For detailed information about installation procedures and dependency management, see [Installation and Setup](#2). For in-depth coverage of recipes and the modifier system, see [Recipes and Recipe Management](#3.1) and [Modifier System and Lifecycle](#3.2).

## Architecture Overview

SparseML's architecture centers around a recipe-driven approach where optimization algorithms are defined declaratively in YAML files and applied through a unified manager system across different ML frameworks.

### High-Level System Architecture

The following diagram illustrates SparseML's overall architecture and how the major subsystems interact:

```mermaid
graph TB
    subgraph "Recipe System"
        A["recipe.yaml"] --> B["Recipe"]
        B --> C["ScheduledModifierManager"]
    end
    
    subgraph "Framework Integrations"
        D["sparseml.pytorch"]
        E["sparseml.transformers"] 
        F["sparseml.keras"]
        G["sparseml.tensorflow_v1"]
        H["sparseml.yolov8"]
    end
    
    subgraph "CLI Entry Points"
        I["sparseml.export"]
        J["sparseml.transformers.train"]
        K["sparseml.image_classification.train"]
        L["sparseml.ultralytics.train"]
    end
    
    subgraph "Core Optimization Engine"
        M["Modifier Classes"]
        N["Pruning Algorithms"]
        O["Quantization Algorithms"]
        P["Distillation Algorithms"]
    end
    
    subgraph "Export Pipeline"
        Q["ModuleExporter"]
        R["ONNX Export"]
        S["DeepSparse Package"]
    end
    
    C --> M
    M --> N
    M --> O  
    M --> P
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    
    I --> Q
    J --> C
    K --> C
    L --> C
    
    D --> Q
    E --> Q
    H --> Q
    
    Q --> R
    R --> S
```

**Sources:** [setup.py:188-307](), [src/sparseml/pytorch/base.py:1-178]()

### Package Structure and Entry Points

SparseML's modular design is reflected in its package structure and CLI entry points:

```mermaid
graph LR
    subgraph "Package Structure"
        A["sparseml"] --> B["sparseml.pytorch"]
        A --> C["sparseml.transformers"]  
        A --> D["sparseml.keras"]
        A --> E["sparseml.tensorflow_v1"]
        A --> F["sparseml.yolov8"]
        A --> G["sparseml.export"]
    end
    
    subgraph "CLI Commands"
        H["sparseml.export=sparseml.export.export:main"]
        I["sparseml.transformers.text_generation.train"]
        J["sparseml.image_classification.train"] 
        K["sparseml.ultralytics.train=sparseml.yolov8.train:main"]
        L["sparseml.framework=sparseml.framework.info:_main"]
    end
    
    B --> J
    C --> I
    F --> K
    G --> H
```

**Sources:** [setup.py:188-307]()

## Core Workflow

The typical SparseML workflow follows a consistent pattern across all supported frameworks:

1. **Recipe Definition**: Optimization strategies are defined in YAML recipe files
2. **Model Integration**: The `ScheduledModifierManager` integrates with framework-specific training loops
3. **Sparsification**: Modifiers apply optimization techniques during training
4. **Export**: Optimized models are exported to ONNX format for deployment

### Recipe-Driven Optimization Process

```mermaid
flowchart TD
    A["Recipe YAML"] --> B["Recipe.from_yaml()"]
    B --> C["ScheduledModifierManager.from_yaml()"]
    
    D["Model + Optimizer"] --> E["manager.modify()"]
    C --> E
    
    E --> F["Modified Training Loop"]
    F --> G["Sparsified Model"]
    
    G --> H["manager.finalize()"]
    H --> I["ModuleExporter.export_onnx()"]
    I --> J["ONNX Model + DeepSparse Package"]
    
    subgraph "Framework Implementations"
        K["PyTorch Training"]
        L["Transformers Training"]
        M["Keras Training"]
    end
    
    F --> K
    F --> L
    F --> M
```

**Sources:** [docs/source/code.md:30-45](), [docs/source/code.md:61-81](), [docs/source/code.md:97-139]()

## Framework Integration Architecture

SparseML supports multiple ML frameworks through a unified interface while maintaining framework-specific optimizations:

### Framework Support Matrix

| Framework | Integration Package | Primary Use Cases | CLI Commands |
|-----------|-------------------|------------------|--------------|
| PyTorch | `sparseml.pytorch` | Image classification, custom models | `sparseml.image_classification.train` |
| Transformers | `sparseml.transformers` | NLP tasks, LLM fine-tuning | `sparseml.transformers.text_generation.train` |
| Keras | `sparseml.keras` | Legacy TensorFlow 2.x models | N/A |
| TensorFlow V1 | `sparseml.tensorflow_v1` | Legacy TensorFlow 1.x models | N/A |
| Ultralytics | `sparseml.yolov8` | Object detection (YOLO) | `sparseml.ultralytics.train` |

**Sources:** [setup.py:46-185](), [docs/source/installation.md:29-67]()

### Framework Detection and Loading

```mermaid
graph TD
    A["Framework Import Attempt"] --> B{"Framework Available?"}
    B -->|Yes| C["check_torch_install()"]
    B -->|No| D["Framework Error Object"]
    
    C --> E{"Version Compatible?"}
    E -->|Yes| F["Framework Loaded"]
    E -->|No| G["Version Error"]
    
    subgraph "Version Checking"
        H["check_version()"]
        I["require_torch()"]
        J["require_torchvision()"]
    end
    
    C --> H
    F --> I
    F --> J
```

**Sources:** [src/sparseml/pytorch/base.py:53-84](), [src/sparseml/pytorch/base.py:119-177]()

## Export and Deployment Pipeline

SparseML's export system is designed to prepare optimized models for deployment, with primary focus on ONNX format and DeepSparse compatibility:

### Export Architecture

```mermaid
graph TD
    subgraph "Framework Models"
        A["PyTorch Model"]
        B["Transformers Model"] 
        C["Keras Model"]
        D["TensorFlow V1 Graph"]
    end
    
    subgraph "Export Classes"
        E["ModuleExporter"]
        F["ModelExporter"] 
        G["GraphExporter"]
    end
    
    subgraph "ONNX Conversion"
        H["torch.onnx.export"]
        I["keras2onnx"]
        J["tf2onnx"]
    end
    
    subgraph "Deployment Package"
        K["model.onnx"]
        L["sample_inputs.json"]
        M["deployment/"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
    
    E --> H
    F --> I  
    G --> J
    
    H --> K
    I --> K
    J --> K
    
    K --> L
    L --> M
```

**Sources:** [docs/source/onnx_export.md:21-36](), [docs/source/onnx_export.md:38-50](), [docs/source/onnx_export.md:52-81]()

## Package Distribution and Dependencies

SparseML uses a flexible package distribution system with optional dependencies for different frameworks:

### Dependency Management

```mermaid
graph TD
    A["sparseml"] --> B["Core Dependencies"]
    A --> C["Optional Framework Dependencies"]
    
    B --> D["pyyaml>=5.0.0"]
    B --> E["numpy>=1.17.0,<2.0"]
    B --> F["onnx>=1.5.0,<1.15.0"]
    B --> G["pydantic>=2.0.0,<2.8.0"]
    
    C --> H["sparseml[torch]"]
    C --> I["sparseml[transformers]"]
    C --> J["sparseml[tf_keras]"]
    C --> K["sparseml[ultralytics]"]
    
    H --> L["torch>=1.7.0"]
    I --> M["transformers<4.41"]
    J --> N["tensorflow~=2.2.0"]
    K --> O["ultralytics==8.0.124"]
```

**Sources:** [setup.py:46-185]()

The framework is designed with extensibility in mind, allowing for custom modifiers and framework integrations while maintaining a consistent API across all supported platforms. For specific implementation details of each framework integration, see [Framework Integrations](#5).

---

