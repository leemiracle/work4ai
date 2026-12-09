<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 5 Framework Integrations · fetched 2026-11-28 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/keras/__init__.py](src/sparseml/keras/__init__.py)
- [src/sparseml/onnx/__init__.py](src/sparseml/onnx/__init__.py)
- [src/sparseml/openpifpaf/__init__.py](src/sparseml/openpifpaf/__init__.py)
- [src/sparseml/pytorch/image_classification/__init__.py](src/sparseml/pytorch/image_classification/__init__.py)
- [src/sparseml/pytorch/torchvision/__init__.py](src/sparseml/pytorch/torchvision/__init__.py)
- [src/sparseml/tensorflow_v1/__init__.py](src/sparseml/tensorflow_v1/__init__.py)
- [src/sparseml/transformers/__init__.py](src/sparseml/transformers/__init__.py)
- [src/sparseml/transformers/utils/__init__.py](src/sparseml/transformers/utils/__init__.py)
- [src/sparseml/yolact/__init__.py](src/sparseml/yolact/__init__.py)
- [src/sparseml/yolov5/__init__.py](src/sparseml/yolov5/__init__.py)

</details>



## Purpose and Scope

This document provides an overview of how SparseML integrates with different machine learning frameworks. It covers the integration architecture, supported frameworks, and the mechanisms used to adapt SparseML's optimization capabilities to framework-specific workflows.

For detailed information about specific framework integrations, see [PyTorch Integration](#5.1), [Transformers Integration](#5.2), [YOLO Integration](#5.3), and [Framework Registry and Auto-Detection](#5.4). For information about exporting optimized models to deployment formats, see [Model Export and Deployment](#6).

## Integration Architecture Overview

SparseML's framework integration system provides a unified interface for applying sparsification techniques across different ML frameworks. The architecture separates framework-specific implementation details from the core optimization logic, allowing the same recipes and modifiers to work across multiple frameworks.

### Core Integration Components

```mermaid
graph TB
    subgraph "Framework Integration Layer"
        A["transformers/__init__.py"] --> B["SparseAutoModel"]
        A --> C["SparseAutoModelForCausalLM"] 
        A --> D["check_transformers_install()"]
        
        E["pytorch/image_classification/__init__.py"] --> F["PyTorch Image Classification"]
        
        G["yolov5/__init__.py"] --> H["_check_yolov5_install()"]
        G --> I["YOLOv5 Integration"]
        
        J["onnx/__init__.py"] --> K["detect_framework()"]
        J --> L["sparsification_info()"]
    end
    
    subgraph "Core SparseML System"
        M["ScheduledModifierManager"]
        N["Recipe System"]
        O["Modifier Registry"]
    end
    
    subgraph "Legacy Framework Support"
        P["keras/__init__.py"] --> Q["Keras Integration (Deprecated)"]
        R["tensorflow_v1/__init__.py"] --> S["TensorFlow V1 (Deprecated)"]
    end
    
    B --> M
    C --> M
    F --> M
    I --> M
    K --> M
    
    M --> N
    M --> O
    
    style P fill:#ffcccc
    style R fill:#ffcccc
    style Q fill:#ffcccc
    style S fill:#ffcccc
```

Sources: [src/sparseml/transformers/__init__.py:15-38](), [src/sparseml/pytorch/image_classification/__init__.py:15-18](), [src/sparseml/yolov5/__init__.py:15-49](), [src/sparseml/onnx/__init__.py:15-29](), [src/sparseml/keras/__init__.py:15-35](), [src/sparseml/tensorflow_v1/__init__.py:15-35]()

## Framework Support Matrix

SparseML provides varying levels of support across different ML frameworks, with some frameworks having full feature support while others are maintained for legacy compatibility.

| Framework | Status | Entry Point | Key Features |
|-----------|--------|-------------|--------------|
| **Transformers** | Active | `sparseml.transformers` | Full sparsification, export, fine-tuning |
| **PyTorch** | Active | `sparseml.pytorch` | Image classification, custom models |
| **YOLOv5** | Active | `sparseml.yolov5` | Object detection optimization |
| **ONNX** | Active | `sparseml.onnx` | Model analysis, export optimization |
| **OpenPifPaf** | Active | `sparseml.openpifpaf` | Pose estimation |
| **YOLACT** | Active | `sparseml.yolact` | Instance segmentation |
| **Keras** | Deprecated | `sparseml.keras` | Legacy support only |
| **TensorFlow V1** | Deprecated | `sparseml.tensorflow_v1` | Legacy support only |

## Integration Patterns

### Dependency Checking and Installation

Each framework integration includes dependency validation and optional auto-installation capabilities:

```mermaid
flowchart TD
    A["Framework Import"] --> B{"Dependencies Available?"}
    
    B -->|Yes| C["Initialize Integration"]
    B -->|No| D["Check Auto-Install Policy"]
    
    D --> E{"NM_NO_AUTOINSTALL Set?"}
    E -->|Yes| F["Raise ImportError"]
    E -->|No| G["Auto-Install Dependencies"]
    
    G --> H{"Installation Success?"}
    H -->|Yes| C
    H -->|No| F
    
    C --> I["Send Analytics Event"]
    I --> J["Expose Framework API"]
    
    subgraph "Framework Examples"
        K["check_transformers_install()"]
        L["_check_yolov5_install()"]
        M["_autoinstall_yolact()"]
    end
```

Sources: [src/sparseml/transformers/__init__.py:21-24](), [src/sparseml/yolov5/__init__.py:38-49](), [src/sparseml/yolact/__init__.py:37-136]()

### Analytics Integration

All framework integrations include analytics tracking for usage monitoring:

```mermaid
graph LR
    A["Framework Import"] --> B["sparseml_analytics"]
    B --> C["send_event()"]
    
    subgraph "Analytics Events"
        D["python__transformers__init"]
        E["python__yolov5__init"]
        F["python__pytorch__image_classification__init"]
        G["python__onnx__init"]
        H["python__keras__init"]
        I["python__tensorflow_v1__init"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [src/sparseml/transformers/__init__.py:24](), [src/sparseml/yolov5/__init__.py:33](), [src/sparseml/pytorch/image_classification/__init__.py:18](), [src/sparseml/onnx/__init__.py:29](), [src/sparseml/keras/__init__.py:35](), [src/sparseml/tensorflow_v1/__init__.py:35]()

## Framework-Specific Components

### Transformers Integration

The Transformers integration provides the most comprehensive feature set:

```mermaid
graph TB
    A["sparseml.transformers"] --> B["SparseAutoModel"]
    A --> C["SparseAutoModelForCausalLM"]
    A --> D["SparseAutoConfig"]
    A --> E["SparseAutoTokenizer"]
    
    A --> F["utils module"]
    A --> G["sparsification module"]
    A --> H["export module"]
    A --> I["finetune module"]
    
    F --> J["helpers"]
    F --> K["load_task_dataset"]
    F --> L["metrics"]
    
    subgraph "Core Transformers Components"
        M["check_transformers_install()"]
        N["Hugging Face Model Zoo"]
        O["Text Generation Pipeline"]
    end
    
    B --> M
    C --> M
    D --> N
    E --> N
```

Sources: [src/sparseml/transformers/__init__.py:30-37](), [src/sparseml/transformers/utils/__init__.py:20-22]()

### YOLO Integration

The YOLO integration includes specialized dependency management:

```mermaid
graph TB
    A["sparseml.yolov5"] --> B["Dependency Check"]
    B --> C["cv2 (OpenCV)"]
    B --> D["torchvision"]
    B --> E["yolov5 (NeuralMagic Fork)"]
    
    A --> F["_check_yolov5_install()"]
    F --> G{"nm-yolov5 Available?"}
    G -->|No| H["Raise ImportError"]
    G -->|Yes| I["Import helpers"]
    
    subgraph "Required Dependencies"
        J["nn-yolov5 package"]
        K["OpenCV for image processing"]
        L["TorchVision for vision utilities"]
    end
    
    C --> K
    D --> L
    E --> J
```

Sources: [src/sparseml/yolov5/__init__.py:25-49](), [src/sparseml/yolov5/__init__.py:51]()

### ONNX Integration

The ONNX integration focuses on model analysis and optimization:

```mermaid
graph TB
    A["sparseml.onnx"] --> B["detect_framework()"]
    A --> C["framework_info()"]
    A --> D["is_supported()"]
    
    A --> E["sparsification_info()"]
    A --> F["ModelInfo"]
    A --> G["get_analyzer_impls()"]
    
    A --> H["benchmark module"]
    
    subgraph "ONNX Capabilities"
        I["Framework Detection"]
        J["Model Analysis"]
        K["Sparsification Info"]
        L["Benchmarking"]
    end
    
    B --> I
    E --> K
    F --> J
    H --> L
```

Sources: [src/sparseml/onnx/__init__.py:23-27]()

## Legacy Framework Support

### Deprecation Warnings

Keras and TensorFlow V1 integrations include deprecation warnings:

```mermaid
graph TB
    A["sparseml.keras"] --> B["deprecation_warning()"]
    C["sparseml.tensorflow_v1"] --> D["deprecation_warning()"]
    
    B --> E["Warning Message"]
    D --> F["Warning Message"]
    
    E --> G["sparseml.keras is deprecated and will be removed in a future version"]
    F --> H["sparseml.tensorflow_v1 is deprecated and will be removed in a future version"]
    
    subgraph "Legacy Components Still Available"
        I["framework detection"]
        J["sparsification_info"]
        K["base functionality"]
    end
    
    A --> I
    A --> J
    A --> K
    C --> I
    C --> J
    C --> K
```

Sources: [src/sparseml/keras/__init__.py:24-26](), [src/sparseml/tensorflow_v1/__init__.py:24-26]()

## Integration Testing and Validation

Each framework integration includes validation mechanisms to ensure proper installation and compatibility:

| Framework | Validation Method | Error Handling |
|-----------|------------------|----------------|
| **Transformers** | `check_transformers_install()` | ImportError on missing dependencies |
| **YOLOv5** | `_check_yolov5_install()` | ImportError with installation instructions |
| **YOLACT** | `_autoinstall_yolact()` | Automatic installation or detailed error messages |
| **OpenPifPaf** | Direct import validation | ImportError with installation hint |
| **TorchVision** | Direct import validation | ImportError with installation hint |

Sources: [src/sparseml/transformers/__init__.py:21-23](), [src/sparseml/yolov5/__init__.py:38-46](), [src/sparseml/yolact/__init__.py:37-108](), [src/sparseml/openpifpaf/__init__.py:18-23](), [src/sparseml/pytorch/torchvision/__init__.py:18-22]()

---

