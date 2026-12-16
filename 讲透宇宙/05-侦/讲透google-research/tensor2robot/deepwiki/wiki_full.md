# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hooks/gin_config_hook_builder.py](hooks/gin_config_hook_builder.py)
- [hooks/golden_values_hook_builder.py](hooks/golden_values_hook_builder.py)
- [layers/bcz_networks.py](layers/bcz_networks.py)
- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)
- [research/bcz/README.md](research/bcz/README.md)
- [research/bcz/configs/common_imagedistortions.gin](research/bcz/configs/common_imagedistortions.gin)
- [research/bcz/configs/common_imports.gin](research/bcz/configs/common_imports.gin)
- [research/bcz/configs/run_train_bc_gtcond_trajectory.gin](research/bcz/configs/run_train_bc_gtcond_trajectory.gin)
- [research/bcz/configs/run_train_bc_langcond_trajectory.gin](research/bcz/configs/run_train_bc_langcond_trajectory.gin)
- [utils/t2r_test_fixture.py](utils/t2r_test_fixture.py)
- [utils/train_eval.py](utils/train_eval.py)

</details>



Tensor2Robot (T2R) is a comprehensive machine learning framework specifically designed for robotic perception and control applications. This framework provides a structured approach to training, evaluating, and deploying large-scale neural networks for robotics tasks, with particular emphasis on vision-based control policies and meta-learning capabilities.

T2R addresses common challenges in robotics ML by automating data pipeline generation, providing consistent model interfaces, and supporting both GPU and TPU deployment. The framework is built on TensorFlow and emphasizes scalability, configurability, and reproducibility for robotics research.

For detailed information about specific components, see [Core Framework](#2) for model abstractions, [Data Pipeline](#3) for data handling, [Training & Evaluation](#4) for model training, and [Research Applications](#8) for concrete implementations.

## Purpose and Scope

T2R serves as a production-ready framework for robotics researchers and practitioners who need to:

- Train large-scale vision-based control policies
- Implement meta-learning algorithms for few-shot adaptation
- Deploy models across different hardware platforms (CPU, GPU, TPU)
- Handle complex multi-modal sensor data (images, proprioception, language)
- Maintain reproducible research workflows

The framework is optimized for offline training scenarios with distributed data collection, making it suitable for large-scale robotics datasets but not real-time control applications requiring hard real-time guarantees.

## Key Features and Capabilities

### Core Framework Features

- **Automatic Code Generation**: T2R automatically generates TensorFlow data pipelines and serving placeholders from tensor specifications
- **Multi-Platform Support**: Seamless deployment across CPU, GPU, and TPU hardware with optimized data types (bfloat16 for TPUs)
- **Gin Configuration**: Declarative configuration system for experiments and hyperparameters
- **Meta-Learning Integration**: Built-in support for Model-Agnostic Meta-Learning (MAML) and task adaptation

### Data Pipeline Capabilities

- **Hierarchical Specifications**: Rich tensor specification system supporting nested data structures
- **Multi-Modal Support**: Handles images, sequential data, proprioceptive sensors, and language embeddings
- **Preprocessing Framework**: Modular preprocessing with image augmentation, cropping, and normalization
- **Format Support**: Native support for TFRecord, TFExample, and SequenceExample formats

### Training Infrastructure

- **Distributed Training**: Built on TensorFlow Estimator API with support for multi-GPU and TPU training
- **Export System**: Automatic model export for serving with SavedModel format
- **Monitoring**: Comprehensive logging, metrics, and visualization support
- **Testing Framework**: Robust testing utilities for model validation and regression testing

## High-Level Architecture

### Core Model Framework

```mermaid
graph TB
    subgraph "Model Interface Layer"
        ModelInterface["ModelInterface<br/>tensor2robot.models.model_interface"]
        AbstractT2RModel["AbstractT2RModel<br/>tensor2robot.models.abstract_model"]
        TPUT2RModelWrapper["TPUT2RModelWrapper<br/>tensor2robot.models.tpu_model_wrapper"]
    end
    
    subgraph "Data Specifications"
        TensorSpecStruct["TensorSpecStruct<br/>tensor2robot.utils.tensorspec_utils"]
        ExtendedTensorSpec["ExtendedTensorSpec<br/>tensor2robot.utils.tensorspec_utils"]
    end
    
    subgraph "Training Orchestration"
        train_eval_model["train_eval_model<br/>tensor2robot.utils.train_eval"]
        DefaultRecordInputGenerator["DefaultRecordInputGenerator<br/>tensor2robot.input_generators.default_input_generator"]
        AbstractPreprocessor["AbstractPreprocessor<br/>tensor2robot.preprocessors.abstract_preprocessor"]
    end
    
    subgraph "Model Serving"
        ExportedSavedModelPredictor["ExportedSavedModelPredictor<br/>tensor2robot.predictors.exported_savedmodel_predictor"]
        DefaultExportGenerator["DefaultExportGenerator<br/>tensor2robot.export_generators.default_export_generator"]
    end
    
    ModelInterface --> AbstractT2RModel
    AbstractT2RModel --> TPUT2RModelWrapper
    TensorSpecStruct --> ExtendedTensorSpec
    AbstractT2RModel --> train_eval_model
    train_eval_model --> DefaultRecordInputGenerator
    DefaultRecordInputGenerator --> AbstractPreprocessor
    AbstractT2RModel --> DefaultExportGenerator
    DefaultExportGenerator --> ExportedSavedModelPredictor
    TensorSpecStruct --> AbstractT2RModel
    TensorSpecStruct --> DefaultRecordInputGenerator
```

**Sources:** [models/abstract_model.py](), [models/tpu_model_wrapper.py](), [utils/train_eval.py](), [models/model_interface.py]()

### Data Flow and Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Sources"
        TFRecord["TFRecord Files<br/>tf.train.Example"]
        SequenceExample["SequenceExample<br/>tf.train.SequenceExample"]
    end
    
    subgraph "Input Generation"
        DefaultRecordInputGenerator["DefaultRecordInputGenerator<br/>create_dataset_input_fn"]
        tfdata["tf.data.Dataset<br/>tensor2robot.utils.tfdata"]
    end
    
    subgraph "Preprocessing"
        get_feature_specification["get_feature_specification<br/>AbstractT2RModel"]
        get_label_specification["get_label_specification<br/>AbstractT2RModel"]
        preprocess_fn["preprocess_fn<br/>AbstractPreprocessor"]
    end
    
    subgraph "Model Execution"
        inference_network_fn["inference_network_fn<br/>AbstractT2RModel"]
        model_train_fn["model_train_fn<br/>AbstractT2RModel"]
        model_eval_fn["model_eval_fn<br/>AbstractT2RModel"]
    end
    
    subgraph "Training Infrastructure"
        tf_estimator["tf.estimator.Estimator<br/>contrib_tpu.TPUEstimator"]
        model_fn["model_fn<br/>AbstractT2RModel"]
    end
    
    TFRecord --> DefaultRecordInputGenerator
    SequenceExample --> DefaultRecordInputGenerator
    DefaultRecordInputGenerator --> tfdata
    tfdata --> preprocess_fn
    get_feature_specification --> preprocess_fn
    get_label_specification --> preprocess_fn
    preprocess_fn --> inference_network_fn
    inference_network_fn --> model_train_fn
    inference_network_fn --> model_eval_fn
    model_train_fn --> model_fn
    model_eval_fn --> model_fn
    model_fn --> tf_estimator
```

**Sources:** [utils/train_eval.py:97-128](), [models/abstract_model.py:662-834](), [input_generators/default_input_generator.py]()

## Core Concepts

### T2RModel Architecture

The `AbstractT2RModel` class serves as the foundation for all models in T2R, providing a structured interface for defining neural networks with automatic data pipeline generation. Key components include:

- **Specification System**: Models declare their input requirements through `get_feature_specification()` and `get_label_specification()` methods
- **Network Functions**: Separation of concerns with `inference_network_fn()`, `model_train_fn()`, and `model_eval_fn()`
- **Export Support**: Automatic SavedModel export through `create_export_outputs_fn()`

### Tensor Specifications

T2R uses a hierarchical specification system (`TensorSpecStruct`) to define data requirements:

```python
# Example specification structure
spec = tensorspec_utils.TensorSpecStruct()
spec['image'] = ExtendedTensorSpec(shape=(224, 224, 3), dtype=tf.float32, name='camera_image')
spec['action'] = ExtendedTensorSpec(shape=(7,), dtype=tf.float32, name='robot_action')
```

### Configuration Management

T2R leverages [gin-config](https://github.com/google/gin-config) for declarative experiment configuration, enabling reproducible research workflows and easy hyperparameter management.

### Meta-Learning Integration

The framework includes built-in support for meta-learning through the `MAMLModel` class, which wraps base models to enable few-shot adaptation across different tasks.

## Research Applications

T2R supports several concrete research implementations:

| Application | Description | Key Features |
|-------------|-------------|--------------|
| **BC-Z** | Language-conditioned behavior cloning | Multi-modal fusion, natural language conditioning |
| **Grasp2Vec** | Unsupervised grasp embedding learning | Self-supervised learning, grasp visualization |
| **VRGripper** | Simulation environment for meta-learning | Virtual reality data collection, manipulation tasks |
| **QT-Opt** | Distributed reinforcement learning | Off-policy RL, large-scale data collection |

**Sources:** [research/bcz/](), [research/grasp2vec/](), [research/vrgripper/](), [research/qtopt/](), [README.md:11-16]()

## Platform Support and Deployment

T2R provides comprehensive support for different deployment scenarios:

### Hardware Platforms
- **CPU**: Standard deployment for development and smaller models
- **GPU**: Multi-GPU training with synchronization support
- **TPU**: Optimized deployment with bfloat16 precision and distributed training

### Model Serving
- **SavedModel Export**: TensorFlow SavedModel format for production deployment
- **Predictor Classes**: `ExportedSavedModelPredictor` for inference
- **Multiple Input Formats**: Support for both numpy arrays and TFExample protos

### Development and Testing
- **Mock Systems**: Comprehensive testing infrastructure with mock data generators
- **Golden Value Testing**: Regression testing to ensure model consistency
- **Fixture System**: `T2RModelFixture` for rapid model testing and validation

**Sources:** [models/tpu_model_wrapper.py](), [predictors/exported_savedmodel_predictor.py](), [utils/t2r_test_fixture.py](), [hooks/golden_values_hook_builder.py]()

This overview provides the foundation for understanding T2R's architecture and capabilities. For detailed implementation information, refer to the specific component documentation in the subsequent sections.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/gin_config_hook_builder.py](hooks/gin_config_hook_builder.py)
- [hooks/golden_values_hook_builder.py](hooks/golden_values_hook_builder.py)
- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)
- [predictors/exported_savedmodel_predictor.py](predictors/exported_savedmodel_predictor.py)
- [predictors/exported_savedmodel_predictor_test.py](predictors/exported_savedmodel_predictor_test.py)
- [utils/t2r_test_fixture.py](utils/t2r_test_fixture.py)
- [utils/tensorspec_utils.py](utils/tensorspec_utils.py)
- [utils/tensorspec_utils_test.py](utils/tensorspec_utils_test.py)
- [utils/train_eval.py](utils/train_eval.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Tensor2Robot (T2R) framework, focusing on how the core components interconnect to enable robotics machine learning workflows. It covers the foundational abstractions, data flow patterns, and system boundaries that define T2R's modular design.

For specific implementation details of individual components, see [Core Framework](#2), [Data Pipeline](#3), [Training & Evaluation](#4), and [Model Serving & Inference](#5). For meta-learning specific architecture, see [Meta-Learning](#6).

## Core Architecture Patterns

T2R follows a layered architecture with clear separation between data specifications, model abstractions, training infrastructure, and serving components. The framework is designed around three key principles:

1. **Specification-Driven Design**: All data structures use `TensorSpecStruct` and `ExtendedTensorSpec` for type safety and validation
2. **Modular Model Interface**: The `AbstractT2RModel` provides a consistent interface that can be extended for different use cases
3. **Device-Agnostic Training**: Support for CPU, GPU, and TPU through wrapper classes and optimized data pipelines

## System Component Overview

```mermaid
graph TB
    subgraph "Core Abstractions"
        MI["ModelInterface<br/>/models/model_interface.py"]
        AM["AbstractT2RModel<br/>/models/abstract_model.py"]
        TPU["TPUT2RModelWrapper<br/>/models/tpu_model_wrapper.py"]
        MAML["MAMLModel<br/>/meta_learning/maml_model.py"]
        
        MI --> AM
        AM --> TPU
        AM --> MAML
    end
    
    subgraph "Data Specifications"
        ETS["ExtendedTensorSpec<br/>/utils/tensorspec_utils.py:40-279"]
        TSS["TensorSpecStruct<br/>/utils/tensorspec_utils.py:302-683"]
        
        ETS --> TSS
    end
    
    subgraph "Training Infrastructure"
        TE["train_eval_model<br/>/utils/train_eval.py:424-614"]
        IG["AbstractInputGenerator<br/>/input_generators/"]
        PP["AbstractPreprocessor<br/>/preprocessors/"]
        
        TE --> IG
        IG --> PP
    end
    
    subgraph "Model Serving"
        ESP["ExportedSavedModelPredictor<br/>/predictors/exported_savedmodel_predictor.py:53-360"]
        EG["AbstractExportGenerator<br/>/export_generators/"]
        
        EG --> ESP
    end
    
    AM --> TE
    AM --> EG
    TSS --> AM
    TSS --> IG
    TSS --> PP
    
    style AM fill:#e1f5fe
    style TE fill:#f3e5f5
    style TSS fill:#fff3e0
    style ESP fill:#e8f5e8
```

Sources: [models/abstract_model.py:162-173](), [utils/tensorspec_utils.py:40-279](), [utils/tensorspec_utils.py:302-683](), [utils/train_eval.py:424-614](), [predictors/exported_savedmodel_predictor.py:53-360]()

## Data Flow Architecture

The T2R framework follows a clear data flow pattern from raw inputs through training to model serving:

```mermaid
flowchart LR
    subgraph "Input Processing"
        FP["File Patterns<br/>TFRecord/SSTable"]
        IG["DefaultRecordInputGenerator<br/>/input_generators/default_input_generator.py"]
        TD["tfdata Pipeline<br/>tf.data.Dataset"]
        PP["Preprocessors<br/>get_in_feature_specification()"]
    end
    
    subgraph "Model Training"
        AM["AbstractT2RModel<br/>inference_network_fn()"]
        FS["get_feature_specification()"]
        LS["get_label_specification()"]
        TR["model_train_fn()"]
    end
    
    subgraph "Training Orchestration"
        TE["train_eval_model<br/>create_estimator()"]
        EST["tf.Estimator<br/>tf.contrib.tpu.TPUEstimator"]
        TL["Training Loop"]
        EL["Evaluation Loop"]
    end
    
    subgraph "Model Export"
        EG["Export Generators<br/>create_serving_input_receiver_fn()"]
        SM["SavedModel Export<br/>tf.saved_model"]
        SERVO["Serving Infrastructure<br/>ExportedSavedModelPredictor"]
    end
    
    FP --> IG
    IG --> TD
    TD --> PP
    PP --> AM
    AM --> FS
    AM --> LS
    AM --> TR
    TR --> TE
    TE --> EST
    EST --> TL
    EST --> EL
    TL --> EG
    EG --> SM
    SM --> SERVO
    
    style AM fill:#e1f5fe
    style TE fill:#f3e5f5
    style SM fill:#e8f5e8
```

Sources: [utils/train_eval.py:424-614](), [models/abstract_model.py:307-332](), [models/abstract_model.py:662-799](), [predictors/exported_savedmodel_predictor.py:53-360]()

## Model Interface Contract

The `AbstractT2RModel` defines the core contract that all T2R models must implement:

| Method | Purpose | Input | Output |
|--------|---------|--------|--------|
| `get_feature_specification()` | Define required input features | `mode: ModeKeys` | `TensorSpecStruct` |
| `get_label_specification()` | Define required labels | `mode: ModeKeys` | `TensorSpecStruct` |
| `inference_network_fn()` | Core model inference | `features, labels, mode` | `Dict[str, Tensor]` |
| `model_train_fn()` | Training loss computation | `features, labels, inference_outputs` | `loss, train_outputs` |
| `model_eval_fn()` | Evaluation metrics | `features, labels, inference_outputs, train_loss` | `eval_metrics` |
| `create_export_outputs_fn()` | Serving predictions | `features, inference_outputs` | `predictions, export_outputs` |

Sources: [models/abstract_model.py:307-332](), [models/abstract_model.py:404-451](), [models/abstract_model.py:453-504](), [models/abstract_model.py:506-565](), [models/abstract_model.py:610-661]()

## TPU Optimization Layer

The `TPUT2RModelWrapper` provides TPU-specific optimizations while maintaining the same interface:

```mermaid
graph TB
    subgraph "TPU Optimization"
        TPU["TPUT2RModelWrapper<br/>/models/tpu_model_wrapper.py:53-329"]
        BASE["Wrapped T2RModel<br/>_t2r_model"]
        CAST["dtype Conversion<br/>cast_bfloat16_to_float32()"]
        XS["CrossShardOptimizer<br/>get_cross_shard_optimizer()"]
        
        TPU --> BASE
        TPU --> CAST
        TPU --> XS
    end
    
    subgraph "Preprocessing Optimization"
        TPUP["TPUPreprocessorWrapper<br/>/preprocessors/tpu_preprocessor_wrapper.py"]
        SPEC["Spec Conversion<br/>replace_dtype(float32 -> bfloat16)"]
        
        TPUP --> SPEC
    end
    
    subgraph "Training Integration"
        EST["TPUEstimator<br/>create_tpu_estimator()"]
        SPEC_OUT["TPUEstimatorSpec<br/>contrib_tpu.TPUEstimatorSpec"]
        
        EST --> SPEC_OUT
    end
    
    TPU --> TPUP
    TPU --> EST
    
    style TPU fill:#e1f5fe
    style EST fill:#f3e5f5
```

Sources: [models/tpu_model_wrapper.py:53-329](), [models/tpu_model_wrapper.py:107-120](), [models/tpu_model_wrapper.py:45-49](), [utils/train_eval.py:132-174]()

## Meta-Learning Architecture

For meta-learning applications, T2R provides the `MAMLModel` which extends the base architecture:

```mermaid
graph TB
    subgraph "MAML Architecture"
        MAML["MAMLModel<br/>/meta_learning/maml_model.py:71-502"]
        BASE["base_model<br/>AbstractT2RModel"]
        INNER["MAMLInnerLoopGradientDescent<br/>/meta_learning/maml_inner_loop.py"]
        
        MAML --> BASE
        MAML --> INNER
    end
    
    subgraph "Task Processing"
        TASK["task_learn()<br/>Individual task adaptation"]
        MAP["_map_task_learn()<br/>Vectorized across tasks"]
        PFOR["pfor_map_fn()<br/>Parallel execution"]
        
        TASK --> MAP
        MAP --> PFOR
    end
    
    subgraph "Data Structure"
        COND["condition: features+labels<br/>Training data for adaptation"]
        INF["inference: features+labels<br/>Evaluation data"]
        PRED["Predictions<br/>condition_output + inference_output"]
        
        COND --> TASK
        INF --> TASK
        TASK --> PRED
    end
    
    MAML --> TASK
    
    style MAML fill:#e1f5fe
    style TASK fill:#f3e5f5
```

Sources: [meta_learning/maml_model.py:71-502](), [meta_learning/maml_model.py:229-354](), [meta_learning/maml_model.py:186-227](), [meta_learning/maml_model.py:43-66]()

## Training and Serving Pipeline

The complete training and serving pipeline integrates all components:

```mermaid
sequenceDiagram
    participant TE as "train_eval_model"
    participant IG as "Input Generator"
    participant PP as "Preprocessor"
    participant AM as "AbstractT2RModel"
    participant EST as "Estimator"
    participant EG as "Export Generator"
    participant ESP as "SavedModel Predictor"
    
    TE->>IG: provide_input_generator_with_model_information()
    IG->>PP: set_specification_from_model()
    PP->>AM: get_feature_specification()
    PP->>AM: get_label_specification()
    AM->>EST: model_fn()
    EST->>AM: inference_network_fn()
    EST->>AM: model_train_fn()
    EST->>AM: model_eval_fn()
    TE->>EG: create_default_exporters()
    EG->>ESP: create_serving_input_receiver_fn()
    ESP->>ESP: restore() and predict()
```

Sources: [utils/train_eval.py:97-128](), [utils/train_eval.py:295-386](), [models/abstract_model.py:662-799](), [predictors/exported_savedmodel_predictor.py:94-118]()

## Key Design Decisions

### Specification-First Design
All data structures in T2R are defined using `ExtendedTensorSpec` and `TensorSpecStruct`, providing:
- Type safety and validation at graph construction time
- Automatic conversion between different data formats (numpy, TensorFlow, protocol buffers)
- Hierarchical attribute access with flattened storage for TPU compatibility

### Device Abstraction
The framework supports multiple device types through:
- `AbstractT2RModel.device_type` property determining execution context
- `TPUT2RModelWrapper` for TPU-specific optimizations including bfloat16 conversion
- Automatic selection of appropriate Estimator (`tf.Estimator` vs `contrib_tpu.TPUEstimator`)

### Modular Preprocessing
Preprocessors are separate from models, allowing:
- Model-independent data transformation pipelines
- Reusable preprocessing logic across different model types
- TPU-specific preprocessing optimizations through wrapper classes

Sources: [utils/tensorspec_utils.py:40-279](), [models/abstract_model.py:175-218](), [models/tpu_model_wrapper.py:53-329]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [layers/bcz_networks.py](layers/bcz_networks.py)
- [models/classification_model.py](models/classification_model.py)
- [models/critic_model.py](models/critic_model.py)
- [models/model_interface.py](models/model_interface.py)
- [models/regression_model.py](models/regression_model.py)
- [research/bcz/README.md](research/bcz/README.md)
- [research/bcz/configs/common_imagedistortions.gin](research/bcz/configs/common_imagedistortions.gin)
- [research/bcz/configs/common_imports.gin](research/bcz/configs/common_imports.gin)
- [research/bcz/configs/run_train_bc_gtcond_trajectory.gin](research/bcz/configs/run_train_bc_gtcond_trajectory.gin)
- [research/bcz/configs/run_train_bc_langcond_trajectory.gin](research/bcz/configs/run_train_bc_langcond_trajectory.gin)
- [utils/tensorspec_utils.py](utils/tensorspec_utils.py)
- [utils/tensorspec_utils_test.py](utils/tensorspec_utils_test.py)

</details>



This document introduces the fundamental concepts and abstractions that form the foundation of the Tensor2Robot (T2R) framework. These concepts enable the automatic generation of training pipelines, model serving, and data handling for robotics machine learning applications.

For detailed implementation patterns, see [Model Interface & Abstractions](#2.1). For specific data pipeline concepts, see [TensorSpec System](#3.1).

## TensorSpec System

The TensorSpec system is T2R's core data specification mechanism that enables automatic generation of data pipelines, placeholders, and validation. It extends TensorFlow's basic `TensorSpec` with robotics-specific functionality.

### ExtendedTensorSpec

The `ExtendedTensorSpec` class extends TensorFlow's `TensorSpec` with additional properties essential for robotics data handling:

```mermaid
graph TD
    TSPEC["tf.TensorSpec<br/>Basic tensor specification"] --> ETS["ExtendedTensorSpec<br/>Enhanced tensor specification"]
    ETS --> Props["Additional Properties:<br/>• is_optional<br/>• is_sequence<br/>• data_format<br/>• dataset_key<br/>• varlen_default_value"]
    ETS --> Methods["Key Methods:<br/>• from_spec()<br/>• from_tensor()<br/>• to_proto()"]
```

**Key Properties:**
- `is_optional`: Marks tensors as optional for model inference
- `is_sequence`: Indicates variable-length sequence data for RNNs
- `data_format`: Specifies image formats (jpeg, png) for automatic decoding
- `dataset_key`: Enables multi-dataset input handling
- `varlen_default_value`: Supports variable-length features with padding

**Sources:** [utils/tensorspec_utils.py:40-279]()

### TensorSpecStruct

`TensorSpecStruct` provides hierarchical data organization with both flat dictionary access and attribute-based navigation:

```mermaid
graph LR
    TSS["TensorSpecStruct"] --> Flat["Flat Dictionary Interface<br/>{'train/images': spec1,<br/> 'train/actions': spec2,<br/> 'val/images': spec3}"]
    TSS --> Hierarchical["Hierarchical Access<br/>spec.train.images<br/>spec.train.actions<br/>spec.val.images"]
    Flat <--> Hierarchical
```

**Key Features:**
- Mutable attribute access with dot notation
- Automatic path prefixing for hierarchical specs
- TPU/Estimator compatibility through flat dictionary interface
- Supports nested structures and namedtuples

**Sources:** [utils/tensorspec_utils.py:302-683]()

## Model Interface System

T2R uses a layered model interface system that separates concerns and enables composition:

### Core Model Hierarchy

```mermaid
graph TB
    MI["ModelInterface<br/>Minimal T2R contract"] --> AM["AbstractT2RModel<br/>Base implementation"]
    AM --> SM1["CriticModel<br/>Q-function models"]
    AM --> SM2["RegressionModel<br/>Continuous output"]
    AM --> SM3["ClassificationModel<br/>Discrete output"]
    
    MI --> Methods1["Required Methods:<br/>• get_feature_specification()<br/>• get_label_specification()<br/>• model_fn()"]
    AM --> Methods2["Key Abstractions:<br/>• inference_network_fn()<br/>• model_train_fn()<br/>• create_export_outputs_fn()"]
```

### Model Interface Contract

The `ModelInterface` defines the minimal contract that all T2R models must implement:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_feature_specification()` | Define required input features | `TensorSpecStruct` |
| `get_label_specification()` | Define required training labels | `TensorSpecStruct` |
| `model_fn()` | Estimator-compatible model function | `EstimatorSpec` |
| `preprocessor` | Data preprocessing configuration | `AbstractPreprocessor` |

**Sources:** [models/model_interface.py:47-146]()

### Specialized Model Types

**CriticModel** - For value function estimation:
- Separates state and action specifications
- Supports action batching for prediction
- Implements Q-function interface

**RegressionModel** - For continuous output prediction:
- Simplified interface with `a_func()` method
- Mean squared error loss by default
- Direct inference output mapping

**ClassificationModel** - For discrete classification:
- State-only feature specification
- Configurable loss functions
- Built-in evaluation metrics

**Sources:** [models/critic_model.py:43-238](), [models/regression_model.py:45-168](), [models/classification_model.py:43-238]()

## Gin Configuration

T2R uses [Gin-Config](https://github.com/google/gin-config) for declarative configuration of models, training, and data pipelines. This enables reproducible experiments and parameter sweeps.

### Configuration Pattern

```mermaid
graph LR
    GinFile["Configuration File<br/>(.gin)"] --> Components["Configurable Components"]
    Components --> Model["@BCZModel()<br/>Model configuration"]
    Components --> Train["train_eval_model<br/>Training parameters"]
    Components --> Data["Input generators<br/>Data pipeline"]
    Components --> Preprocess["Preprocessors<br/>Data augmentation"]
```

### Example Configuration Structure

From BC-Z training configuration:

```gin
# Model configuration
BCZModel.image_size = (200, 200)
BCZModel.network_fn = @resnet_film_network
BCZModel.num_waypoints = 10

# Training configuration  
train_eval_model.max_train_steps = 50000
train_eval_model.eval_steps = 1000
LEARNING_RATE = 2.5e-4

# Data configuration
TRAIN_BATCH_SIZE = 32
EVAL_BATCH_SIZE = 64
```

**Sources:** [research/bcz/configs/run_train_bc_langcond_trajectory.gin:1-30]()

## Design Principles

T2R is built around several key design principles that shape its architecture and usage patterns:

### Core Principles

| Principle | Implementation | Benefits |
|-----------|----------------|----------|
| **Scalability** | Distributed training, TPU support, large-scale data handling | Supports real-world robotics model sizes |
| **Minimal Boilerplate** | Auto-generated pipelines, sensible defaults | Reduces development time |
| **Gin-Configurable** | Declarative configuration system | Reproducible experiments |
| **Specification-Driven** | TensorSpec-based data contracts | Automatic pipeline generation |

### Not General-Purpose RL

T2R is specifically designed for robotics perception and control, not general reinforcement learning:

- **Target Use Cases**: Large vision-based models, off-policy RL, supervised learning
- **Performance Assumptions**: 1-10Hz inference, distributed training by default
- **Model Scales**: Designed for large computer vision models (e.g., grasping from vision)

**Sources:** [README.md:42-61]()

## Key Abstractions Overview

The following diagram shows how T2R's key abstractions work together:

```mermaid
graph TB
    subgraph "Data Specifications"
        ETS["ExtendedTensorSpec<br/>Enhanced tensor specs"]
        TSS["TensorSpecStruct<br/>Hierarchical data organization"]
    end
    
    subgraph "Model Abstractions"
        MI["ModelInterface<br/>Minimal contract"]
        AM["AbstractT2RModel<br/>Base implementation"]
        SM["Specialized Models<br/>Critic, Regression, Classification"]
    end
    
    subgraph "Configuration"
        GIN["Gin Configuration<br/>Declarative setup"]
    end
    
    subgraph "Generated Infrastructure"
        IP["Input Pipelines<br/>tf.data.Dataset"]
        PH["Placeholders<br/>Automatic generation"]
        EX["Export Functions<br/>SavedModel creation"]
    end
    
    ETS --> TSS
    TSS --> AM
    AM --> SM
    MI --> AM
    GIN --> AM
    GIN --> IP
    
    AM --> IP
    AM --> PH  
    AM --> EX
    
    style ETS fill:#e1f5fe
    style TSS fill:#e1f5fe
    style AM fill:#f3e5f5
    style GIN fill:#fff3e0
```

### Integration Flow

1. **Specification Definition**: Models define feature and label specifications using `ExtendedTensorSpec` and `TensorSpecStruct`
2. **Automatic Generation**: T2R automatically generates input pipelines, placeholders, and export functions
3. **Configuration**: Gin configuration files declaratively specify model parameters, training settings, and data sources
4. **Training/Serving**: The framework handles the complete pipeline from data loading to model serving

**Sources:** [utils/tensorspec_utils.py](), [models/model_interface.py](), [models/abstract_model.py](), [README.md:91-163]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/classification_model.py](models/classification_model.py)
- [models/critic_model.py](models/critic_model.py)
- [models/model_interface.py](models/model_interface.py)
- [models/regression_model.py](models/regression_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)

</details>



The Core Framework provides the foundational abstractions and interfaces that define the T2R framework. This includes the base model interface, abstract model implementations, device-specific optimizations, and meta-learning integration. All T2R models inherit from these core abstractions to ensure consistency and compatibility with the broader T2R infrastructure.

For information about training infrastructure that uses these models, see [Training & Evaluation](#4). For details on data specifications that models consume, see [Data Pipeline](#3).

## Model Interface & Abstractions

The core framework is built around two primary abstractions: `ModelInterface` and `AbstractT2RModel`. The `ModelInterface` defines the minimal contract required by T2R infrastructure, while `AbstractT2RModel` provides a comprehensive base implementation that most models inherit from.

```mermaid
graph TB
    MI[ModelInterface<br/>"Minimal interface"] --> AM[AbstractT2RModel<br/>"Base implementation"]
    AM --> CM[CriticModel<br/>"Q-value functions"]
    AM --> RM[RegressionModel<br/>"Continuous output"]
    AM --> CLM[ClassificationModel<br/>"Discrete output"]
    AM --> MAML[MAMLModel<br/>"Meta-learning"]
    AM --> TPU[TPUT2RModelWrapper<br/>"TPU optimization"]
    
    MI --> |"Required methods"| METHODS["get_feature_specification()<br/>get_label_specification()<br/>model_fn()<br/>preprocessor"]
    AM --> |"Core functions"| CORE["inference_network_fn()<br/>model_train_fn()<br/>model_eval_fn()<br/>create_export_outputs_fn()"]
```

**Sources:** [models/model_interface.py:47-145](), [models/abstract_model.py:162-173]()

### ModelInterface

The `ModelInterface` class defines the minimal contract that all T2R models must implement. It specifies essential methods for feature/label specifications, model functions, and device configuration.

| Method | Purpose |
|--------|---------|
| `get_feature_specification()` | Define required input features for each mode |
| `get_label_specification()` | Define required labels for training/evaluation |
| `model_fn()` | Main Estimator model function |
| `preprocessor` | Data preprocessing pipeline |
| `is_device_tpu`/`is_device_gpu` | Device type detection |

**Sources:** [models/model_interface.py:47-145]()

### AbstractT2RModel

The `AbstractT2RModel` provides the primary implementation that most T2R models inherit from. It implements the full model lifecycle through a structured set of abstract methods:

```mermaid
graph LR
    FEATURES["Features"] --> INF["inference_network_fn()"]
    LABELS["Labels"] --> INF
    INF --> OUTPUTS["Inference Outputs"]
    
    OUTPUTS --> TRAIN["model_train_fn()"]
    LABELS --> TRAIN
    TRAIN --> LOSS["Loss"]
    
    OUTPUTS --> EVAL["model_eval_fn()"]
    LABELS --> EVAL
    EVAL --> METRICS["Eval Metrics"]
    
    OUTPUTS --> EXPORT["create_export_outputs_fn()"]
    EXPORT --> PREDICTIONS["Predictions"]
```

**Sources:** [models/abstract_model.py:404-451](), [models/abstract_model.py:453-504]()

The `AbstractT2RModel` separates concerns through distinct abstract methods:

- `inference_network_fn()`: Core network computation producing outputs
- `model_train_fn()`: Loss computation and training logic  
- `model_eval_fn()`: Evaluation metrics computation
- `create_export_outputs_fn()`: Model serving and export logic

### Specialized Model Types

The framework provides specialized model classes for common use cases:

**CriticModel** - For Q-value function models in reinforcement learning:
```python
@abc.abstractmethod
def q_func(self, features, scope, mode, config=None, params=None, reuse=tf.AUTO_REUSE):
    """Q(state, action) value function."""
```

**RegressionModel** - For continuous output prediction:
```python
@abc.abstractmethod  
def a_func(self, features, scope, mode, config=None, params=None, reuse=tf.AUTO_REUSE):
    """A(state) regression function."""
```

**ClassificationModel** - For discrete output prediction:
```python
@abc.abstractmethod
def a_func(self, features, scope, mode, config=None, params=None):
    """The F(state) function."""
```

**Sources:** [models/critic_model.py:138-169](), [models/regression_model.py:56-89](), [models/classification_model.py:89-115]()

## TPU Support & Optimization

The `TPUT2RModelWrapper` provides TPU-specific optimizations while maintaining compatibility with CPU/GPU inference. It handles bfloat16 conversion, cross-shard optimization, and TPU-specific model function requirements.

```mermaid
graph TB
    BASE[Base T2R Model] --> WRAPPER[TPUT2RModelWrapper]
    WRAPPER --> TPU_SPEC["TPU Specifications<br/>bfloat16 conversion"]
    WRAPPER --> CROSS_SHARD["CrossShardOptimizer<br/>gradient aggregation"]
    WRAPPER --> TPU_EST["TPUEstimatorSpec<br/>TPU-specific outputs"]
    
    TPU_SPEC --> |"Training"| BFLOAT16["bfloat16_scope()<br/>memory optimization"]
    TPU_SPEC --> |"Inference"| FLOAT32["cast_bfloat16_to_float32()<br/>compatibility"]
    
    CROSS_SHARD --> OPT["get_cross_shard_optimizer()"]
    TPU_EST --> SCAFFOLD["scaffold_fn<br/>initialization"]
```

**Sources:** [models/tpu_model_wrapper.py:53-75](), [models/tpu_model_wrapper.py:45-49]()

### Key TPU Optimizations

**Data Type Conversion**: The wrapper automatically converts float32 tensors to bfloat16 for TPU training while maintaining float32 for CPU/GPU inference:

```python
# TPU training uses bfloat16 for memory efficiency
if self._train_in_bfloat16 and mode == tf_estimator.ModeKeys.TRAIN:
    with contrib_tpu.bfloat16_scope():
        inference_outputs = self._t2r_model.inference_network_fn(...)
```

**Cross-Shard Optimization**: Gradients are aggregated across TPU cores using `CrossShardOptimizer`:

```python
optimizer = get_cross_shard_optimizer(self._t2r_model.create_optimizer(params))
```

**TPU Estimator Integration**: Returns `TPUEstimatorSpec` instead of standard `EstimatorSpec` for TPU compatibility.

**Sources:** [models/tpu_model_wrapper.py:185-191](), [models/tpu_model_wrapper.py:236-237](), [models/tpu_model_wrapper.py:218-219]()

## Meta-Learning Integration

The `MAMLModel` extends `AbstractT2RModel` to support Model-Agnostic Meta-Learning (MAML). It wraps any base T2R model and adds meta-learning capabilities through task-specific adaptation.

```mermaid
graph TB
    BASE_MODEL[Base T2R Model] --> MAML[MAMLModel]
    MAML --> TASK_BATCH["Task Batch<br/>condition/inference split"]
    
    TASK_BATCH --> MAP_FN["_map_task_learn()<br/>vectorized across tasks"]
    MAP_FN --> INNER_LOOP["MAMLInnerLoopGradientDescent<br/>adaptation steps"]
    
    INNER_LOOP --> CONDITION["Condition Outputs<br/>before adaptation"]
    INNER_LOOP --> INFERENCE["Inference Outputs<br/>after adaptation"]
    
    CONDITION --> META_LOSS["Meta Loss<br/>outer loop optimization"]
    INFERENCE --> META_LOSS
    
    META_LOSS --> GRADIENTS["Meta Gradients<br/>update base model"]
```

**Sources:** [meta_learning/maml_model.py:71-112](), [meta_learning/maml_model.py:186-227]()

### MAML Architecture

The `MAMLModel` operates on batches of tasks, each containing conditioning data (for adaptation) and inference data (for evaluation):

**Task Structure**:
```python
# Each task contains condition and inference examples
elems = ((features.condition.features, features.condition.labels),) * num_inner_loop_steps + \
        ((features.inference.features, unused_inference_labels),)
```

**Inner Loop Process**:
1. **Condition Phase**: Model processes conditioning examples
2. **Adaptation**: Gradient descent on condition loss  
3. **Inference Phase**: Adapted model processes inference examples
4. **Meta Loss**: Outer loop optimizes based on inference performance

**Vectorization**: The framework supports both `tf.map_fn` and `tf.vectorized_map` (parallel_for) for efficient task processing.

**Sources:** [meta_learning/maml_model.py:296-298](), [meta_learning/maml_model.py:258-288](), [meta_learning/maml_model.py:200-227]()

### Meta-Learning Model Functions

The `MAMLModel` overrides key `AbstractT2RModel` methods to support meta-learning:

- `get_feature_specification()`: Returns MAML-specific feature specs with condition/inference structure
- `inference_network_fn()`: Executes inner loop adaptation and returns both conditioned and unconditioned outputs  
- `model_train_fn()`: Computes meta-loss using base model's training function on flattened inference data
- `create_train_op()`: Supports configurable variable scoping for meta-parameter updates

**Sources:** [meta_learning/maml_model.py:126-137](), [meta_learning/maml_model.py:229-354](), [meta_learning/maml_model.py:373-413]()

---

# Page: Model Interface & Abstractions

# Model Interface & Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/classification_model.py](models/classification_model.py)
- [models/critic_model.py](models/critic_model.py)
- [models/model_interface.py](models/model_interface.py)
- [models/regression_model.py](models/regression_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)

</details>



This document covers the core model interface and abstractions that form the foundation of the Tensor2Robot (T2R) framework. These abstractions define how models are structured, trained, and deployed across different hardware platforms and learning paradigms.

For training infrastructure details, see [Training Infrastructure](#4.1). For model serving and export, see [Model Serving & Inference](#5). For meta-learning specific implementations, see [Meta-Learning](#6).

## Overview

The T2R model system is built around a hierarchical interface design that separates concerns between minimal contracts, comprehensive base implementations, and specialized model types. This design enables composition, hardware optimization, and extensibility while maintaining consistent behavior across different model architectures.

## Model Interface Hierarchy

```mermaid
classDiagram
    class ModelInterface {
        <<interface>>
        +get_feature_specification_for_packing(mode)
        +get_label_specification_for_packing(mode)
        +preprocessor
        +get_feature_specification(mode)
        +get_label_specification(mode)
        +get_run_config()
        +get_tpu_run_config()
        +model_fn(features, labels, mode, config, params)
        +is_device_tpu
        +is_device_gpu
        +device_type
    }
    
    class AbstractT2RModel {
        +inference_network_fn(features, labels, mode, config, params)
        +model_train_fn(features, labels, inference_outputs, mode, config, params)
        +model_eval_fn(features, labels, inference_outputs, train_loss, train_outputs, mode, config, params)
        +create_export_outputs_fn(features, inference_outputs, mode, config, params)
        +add_summaries(...)
        +create_train_op(loss, optimizer, update_ops, train_outputs)
        +create_optimizer(params)
        +maybe_init_from_checkpoint()
        +create_pack_features(feature_spec, label_spec)
    }
    
    class CriticModel {
        +get_action_specification()
        +get_state_specification()
        +q_func(features, scope, mode, config, params, reuse)
        +loss_fn(features, labels, inference_outputs)
        +pack_state_action_to_feature_spec(state_params, action_params)
    }
    
    class RegressionModel {
        +a_func(features, scope, mode, config, params, reuse)
        +loss_fn(labels, inference_outputs, mode, params)
    }
    
    class ClassificationModel {
        +a_func(features, scope, mode, config, params)
        +loss_fn(labels, inference_outputs)
        +pack_state_to_feature_spec(state_params)
    }
    
    class TPUT2RModelWrapper {
        +get_feature_specification(mode)
        +get_label_specification(mode)
        +model_fn(features, labels, mode, config, params)
        -_t2r_model
        -_train_in_bfloat16
    }
    
    class MAMLModel {
        +get_feature_specification(mode)
        +get_label_specification(mode)
        +inference_network_fn(features, labels, mode, config, params)
        +model_train_fn(features, labels, inference_outputs, mode, config, params)
        +_select_inference_output(predictions)
        -_base_model
        -_num_inner_loop_steps
    }
    
    ModelInterface <|-- AbstractT2RModel
    AbstractT2RModel <|-- CriticModel
    AbstractT2RModel <|-- RegressionModel
    AbstractT2RModel <|-- ClassificationModel
    AbstractT2RModel <|-- MAMLModel
    ModelInterface <|-- TPUT2RModelWrapper
    TPUT2RModelWrapper --> AbstractT2RModel : wraps
    MAMLModel --> AbstractT2RModel : base_model
```

**Sources:** [models/model_interface.py:47-146](), [models/abstract_model.py:162-173](), [models/tpu_model_wrapper.py:53-74](), [models/critic_model.py:42-63](), [models/regression_model.py:44-55](), [models/classification_model.py:42-58](), [meta_learning/maml_model.py:70-113]()

## Core Model Interface

The `ModelInterface` defines the minimal contract required by T2R infrastructure components like input generators, preprocessors, and exporters. This interface ensures that all T2R models can be consistently used across the framework.

### Key Interface Methods

| Method | Purpose |
|--------|---------|
| `get_feature_specification(mode)` | Returns required input features for model |
| `get_label_specification(mode)` | Returns required labels for training/evaluation |
| `get_feature_specification_for_packing(mode)` | Returns feature spec for data packing |
| `get_label_specification_for_packing(mode)` | Returns label spec for data packing |
| `model_fn(features, labels, mode, config, params)` | Main estimator model function |
| `preprocessor` | Returns the preprocessor instance |
| `is_device_tpu` | Returns True if running on TPU |
| `device_type` | Returns device type string |

**Sources:** [models/model_interface.py:47-146]()

## AbstractT2RModel Base Class

`AbstractT2RModel` implements the `ModelInterface` and provides the comprehensive base implementation that most T2R models inherit from. It introduces key abstractions that separate model concerns into distinct, composable functions.

### Model Function Decomposition

```mermaid
graph TB
    subgraph "Model Function Flow"
        A[model_fn] --> B[inference_network_fn]
        B --> C[model_train_fn]
        C --> D[model_eval_fn]
        B --> E[create_export_outputs_fn]
        
        B --> F[add_summaries]
        C --> G[create_train_op]
        G --> H[create_optimizer]
        
        I[maybe_init_from_checkpoint] --> G
    end
    
    subgraph "Mode Handling"
        J[PREDICT] --> B
        J --> E
        K[TRAIN] --> B
        K --> C
        K --> G
        L[EVAL] --> B
        L --> C
        L --> D
    end
    
    subgraph "Specifications"
        M[get_feature_specification]
        N[get_label_specification]
        O[preprocessor]
        P[create_pack_features]
    end
```

**Sources:** [models/abstract_model.py:404-451](), [models/abstract_model.py:453-504](), [models/abstract_model.py:506-565](), [models/abstract_model.py:610-660](), [models/abstract_model.py:662-834]()

### Core Abstract Methods

The `AbstractT2RModel` requires subclasses to implement several key methods:

- **`inference_network_fn`**: Creates the main network based on features, returns inference outputs
- **`model_train_fn`**: Computes loss and training outputs from inference outputs and labels
- **`get_feature_specification`**: Defines required input features for each mode
- **`get_label_specification`**: Defines required labels for each mode
- **`create_pack_features`**: Creates function to pack features for model serving

### Model Lifecycle

```mermaid
sequenceDiagram
    participant E as Estimator
    participant M as AbstractT2RModel
    participant P as Preprocessor
    participant O as Optimizer
    
    E->>M: model_fn(features, labels, mode)
    M->>M: validate_and_pack(features, labels)
    M->>M: inference_network_fn(features, labels, mode)
    
    alt mode == TRAIN
        M->>M: model_train_fn(features, labels, inference_outputs)
        M->>O: create_optimizer(params)
        M->>M: create_train_op(loss, optimizer)
        M->>M: maybe_init_from_checkpoint()
        M->>M: add_summaries(...)
        M-->>E: EstimatorSpec(train_op, loss)
    else mode == EVAL
        M->>M: model_train_fn(features, labels, inference_outputs)
        M->>M: model_eval_fn(features, labels, inference_outputs, train_loss)
        M->>M: add_summaries(...)
        M-->>E: EstimatorSpec(loss, eval_metric_ops)
    else mode == PREDICT
        M->>M: create_export_outputs_fn(features, inference_outputs)
        M-->>E: EstimatorSpec(predictions, export_outputs)
    end
```

**Sources:** [models/abstract_model.py:662-834]()

## Specialized Model Types

T2R provides several specialized model base classes that implement common patterns for different machine learning tasks.

### CriticModel

`CriticModel` is designed for Q-learning and critic networks in reinforcement learning. It separates state and action features and provides structured loss computation.

```mermaid
graph LR
    subgraph "CriticModel Structure"
        A[State Features] --> C[q_func]
        B[Action Features] --> C
        C --> D[Q-Value Output]
        E[Reward Labels] --> F[loss_fn]
        D --> F
        F --> G[MSE Loss]
    end
    
    subgraph "Feature Packing"
        H[get_state_specification] --> I[pack_state_action_to_feature_spec]
        J[get_action_specification] --> I
        I --> K[Combined Feature Spec]
    end
```

**Key Methods:**
- `get_state_specification()`: Returns state feature specification
- `get_action_specification()`: Returns action feature specification  
- `q_func()`: Implements Q(state, action) value function
- `loss_fn()`: Computes loss from Q-values and rewards

**Sources:** [models/critic_model.py:42-63](), [models/critic_model.py:71-88](), [models/critic_model.py:138-169](), [models/critic_model.py:171-192]()

### RegressionModel

`RegressionModel` provides a base for continuous-valued outputs using mean-squared error loss.

**Key Methods:**
- `a_func()`: Implements regression function A(state) → continuous output
- `loss_fn()`: Computes MSE loss between predictions and targets

**Sources:** [models/regression_model.py:44-55](), [models/regression_model.py:56-89](), [models/regression_model.py:91-118]()

### ClassificationModel

`ClassificationModel` provides a base for discrete classification tasks with configurable loss functions.

**Key Methods:**
- `a_func()`: Implements classification function A(state) → class probabilities
- `loss_fn()`: Computes classification loss (default: log loss)
- `pack_state_to_feature_spec()`: Packs state features for serving

**Sources:** [models/classification_model.py:42-58](), [models/classification_model.py:89-115](), [models/classification_model.py:117-134]()

## TPU Optimization Wrapper

The `TPUT2RModelWrapper` provides transparent TPU optimization by handling bfloat16 conversion and TPU-specific configurations.

```mermaid
graph TB
    subgraph "TPUT2RModelWrapper Flow"
        A[Input Features/Labels] --> B[validate_and_pack]
        B --> C{train_in_bfloat16?}
        C -->|Yes & TRAIN| D[bfloat16_scope]
        C -->|No or PREDICT/EVAL| E[cast_bfloat16_to_float32]
        D --> F[base_model.inference_network_fn]
        E --> F
        F --> G[TPUEstimatorSpec]
        
        H[get_cross_shard_optimizer] --> I[create_train_op]
        I --> J[CrossShardOptimizer]
    end
    
    subgraph "Specification Conversion"
        K[base_model specs] --> L[replace_dtype]
        L --> M[float32 → bfloat16]
        M --> N[TPU-optimized specs]
    end
```

**Key Features:**
- Automatic dtype conversion between float32 and bfloat16
- TPU-specific optimizer wrapping with `CrossShardOptimizer`
- Transparent delegation to wrapped model for most operations
- Support for both CPU/GPU and TPU serving from same model

**Sources:** [models/tpu_model_wrapper.py:53-74](), [models/tpu_model_wrapper.py:107-121](), [models/tpu_model_wrapper.py:127-322](), [models/tpu_model_wrapper.py:45-50]()

## Meta-Learning Integration

The `MAMLModel` extends `AbstractT2RModel` to support Model-Agnostic Meta-Learning by wrapping base models and implementing task-level adaptation.

```mermaid
graph TB
    subgraph "MAML Structure"
        A[Base Model] --> B[MAMLModel]
        B --> C[Task Batch]
        C --> D[map_task_learn]
        D --> E[Inner Loop Adaptation]
        E --> F[Outer Loop Optimization]
    end
    
    subgraph "Feature Specification"
        G[Base Feature Spec] --> H[create_maml_feature_spec]
        I[Base Label Spec] --> J[create_maml_label_spec]
        H --> K[Condition + Inference Structure]
        J --> K
    end
    
    subgraph "Inner Loop Process"
        L[Condition Data] --> M[inner_loop]
        N[Inference Data] --> M
        M --> O[Adapted Model]
        O --> P[Task Predictions]
    end
```

**Key Components:**
- Wraps any `AbstractT2RModel` as base model
- Implements task-level batching with condition/inference data structure
- Supports parallel execution via `tf.map_fn` or `tf.vectorized_map`
- Configurable number of inner loop adaptation steps

**Sources:** [meta_learning/maml_model.py:70-113](), [meta_learning/maml_model.py:126-138](), [meta_learning/maml_model.py:186-227](), [meta_learning/maml_model.py:229-354]()

## Model Configuration and Lifecycle

### Device Type Handling

Models support three device types with appropriate optimizations:

```python
DEVICE_TYPE_CPU = 'cpu'
DEVICE_TYPE_GPU = 'gpu'  
DEVICE_TYPE_TPU = 'tpu'
```

The device type affects optimizer selection, summary creation, and data type handling.

### Initialization and Checkpointing

Models support flexible initialization strategies:
- `maybe_init_from_checkpoint()`: Optional checkpoint initialization
- `default_init_from_checkpoint_fn()`: Configurable checkpoint loading
- Support for partial restoration and variable filtering

### Training Operation Creation

The `create_train_op` method handles:
- Gradient summarization (disabled on TPU)
- Variable filtering for selective training
- Update operation integration
- Cross-replica synchronization for multi-device training

**Sources:** [models/abstract_model.py:62-65](), [models/abstract_model.py:86-127](), [models/abstract_model.py:334-381](), [models/abstract_model.py:383-393]()

---

# Page: TPU Support & Optimization

# TPU Support & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)

</details>



This document covers the TPU (Tensor Processing Unit) support and optimization features in the Tensor2Robot framework. The TPU support is designed to enable efficient training and inference on Google's TPU hardware through automatic data type optimization, cross-shard gradient aggregation, and TPU-specific configurations.

For information about the core model abstractions that TPU support builds upon, see [Model Interface & Abstractions](#2.1). For details about training infrastructure that uses TPU optimizations, see [Training Infrastructure](#4.1).

## TPU Device Detection and Configuration

The T2R framework provides device type detection and TPU-specific configuration through the `AbstractT2RModel` base class. Models can be configured to run on different device types including TPUs.

### Device Type Management

```mermaid
graph TB
    subgraph "Device Type Constants"
        CPU["DEVICE_TYPE_CPU<br/>'cpu'"]
        GPU["DEVICE_TYPE_GPU<br/>'gpu'"]
        TPU["DEVICE_TYPE_TPU<br/>'tpu'"]
    end
    
    subgraph "AbstractT2RModel Properties"
        DT["device_type<br/>Property"]
        ITPU["is_device_tpu<br/>Boolean property"]
        IGPU["is_device_gpu<br/>Boolean property"]
    end
    
    subgraph "TPU Configuration"
        TRC["get_tpu_run_config()<br/>Returns contrib_tpu.RunConfig"]
        GTRC["gin_configurable_tpu_run_config_cls<br/>Gin-configurable TPU RunConfig"]
        GTCC["gin_configurable_tpu_config_cls<br/>Gin-configurable TPUConfig"]
    end
    
    TPU --> DT
    DT --> ITPU
    DT --> IGPU
    TRC --> GTRC
    GTRC --> GTCC
```

Sources: [models/abstract_model.py:62-78](), [models/abstract_model.py:967-981](), [models/abstract_model.py:947-954]()

The framework defines three device type constants and provides properties to check the current device configuration. The `get_tpu_run_config()` method returns a TPU-specific RunConfig that includes TPU master configuration and TPU-specific parameters.

### TPU Support Validation

Models can validate TPU support and raise appropriate errors for unsupported operations:

```mermaid
graph LR
    subgraph "TPU Support Validation"
        RST["raise_no_tpu_support()<br/>Raises ValueError for unsupported models"]
        CHECK["if self.is_device_tpu:<br/>  raise ValueError"]
        USAGE["Used in model methods<br/>that don't support TPUs"]
    end
    
    RST --> CHECK
    CHECK --> USAGE
```

Sources: [models/abstract_model.py:394-402]()

## TPUT2RModelWrapper Architecture

The `TPUT2RModelWrapper` class provides the core TPU optimization functionality by wrapping existing T2R models and automatically applying TPU-specific optimizations.

### Wrapper Architecture

```mermaid
graph TB
    subgraph "Base Model"
        AM["AbstractT2RModel<br/>Base model implementation"]
        AMFN["inference_network_fn<br/>model_train_fn<br/>model_eval_fn"]
    end
    
    subgraph "TPU Wrapper"
        TPUW["TPUT2RModelWrapper<br/>TPU optimization wrapper"]
        TPUWFN["model_fn<br/>TPU-optimized model function"]
        GCSO["get_cross_shard_optimizer<br/>CrossShardOptimizer wrapper"]
    end
    
    subgraph "TPU Optimizations"
        BF16["bfloat16 Conversion<br/>Automatic dtype optimization"]
        CAST["cast_bfloat16_to_float32<br/>Conditional casting"]
        SCOPE["contrib_tpu.bfloat16_scope<br/>Training scope"]
    end
    
    subgraph "TPU Estimator"
        TPUES["contrib_tpu.TPUEstimatorSpec<br/>TPU-specific estimator spec"]
        SF["scaffold_fn<br/>TPU scaffold function"]
    end
    
    AM --> TPUW
    AMFN --> TPUWFN
    TPUW --> BF16
    TPUW --> GCSO
    BF16 --> CAST
    BF16 --> SCOPE
    TPUWFN --> TPUES
    TPUES --> SF
```

Sources: [models/tpu_model_wrapper.py:53-75](), [models/tpu_model_wrapper.py:127-322]()

The wrapper validates that the base model has TPU device type configured and provides optimized implementations of key methods while delegating core functionality to the wrapped model.

## bfloat16 Optimization

One of the key TPU optimizations is automatic conversion between float32 and bfloat16 data types to improve memory efficiency and reduce bandwidth requirements.

### Data Type Conversion Strategy

```mermaid
graph TB
    subgraph "Input Processing"
        FS["get_feature_specification<br/>Returns bfloat16 specs"]
        LS["get_label_specification<br/>Returns bfloat16 specs"]
        RDT["tensorspec_utils.replace_dtype<br/>float32 → bfloat16"]
    end
    
    subgraph "Mode-Specific Casting"
        MODE{"mode"}
        TRAIN["TRAIN Mode"]
        EVAL["EVAL Mode"]
        PREDICT["PREDICT Mode"]
        
        TIB16{"train_in_bfloat16?"}
        CAST32["cast_bfloat16_to_float32<br/>Always cast for inference"]
        SCOPE16["contrib_tpu.bfloat16_scope<br/>Keep bfloat16 for training"]
    end
    
    subgraph "Benefits"
        MEM["Reduced Memory Usage<br/>16-bit vs 32-bit"]
        BW["Lower Bandwidth<br/>TPU data transfer"]
        PERF["Better TPU Performance<br/>Native bfloat16 ops"]
    end
    
    FS --> RDT
    LS --> RDT
    MODE --> TRAIN
    MODE --> EVAL
    MODE --> PREDICT
    TRAIN --> TIB16
    TIB16 --> CAST32
    TIB16 --> SCOPE16
    EVAL --> CAST32
    PREDICT --> CAST32
    SCOPE16 --> MEM
    SCOPE16 --> BW
    SCOPE16 --> PERF
```

Sources: [models/tpu_model_wrapper.py:107-121](), [models/tpu_model_wrapper.py:175-191]()

The wrapper automatically converts float32 specifications to bfloat16 for TPU efficiency, but conditionally casts back to float32 based on the training mode and configuration to ensure compatibility with CPU/GPU inference.

## Cross-Shard Optimization

TPU training uses cross-shard optimization to aggregate gradients across multiple TPU cores efficiently.

### Cross-Shard Optimizer Implementation

```mermaid
graph LR
    subgraph "Optimizer Wrapping"
        BASE["base_optimizer<br/>Standard TF optimizer"]
        GCSO["get_cross_shard_optimizer<br/>Wrapper function"]
        CSO["contrib_tpu.CrossShardOptimizer<br/>TPU gradient aggregation"]
        DEBUG["disable_for_cpu_debugging<br/>Gin-configurable flag"]
    end
    
    subgraph "Training Integration"
        CREATE["create_optimizer<br/>In wrapped model"]
        TRAINOP["create_train_op<br/>Uses cross-shard optimizer"]
        TPUES["TPUEstimatorSpec<br/>With optimized train_op"]
    end
    
    BASE --> GCSO
    DEBUG --> GCSO
    GCSO --> CSO
    CREATE --> TRAINOP
    CSO --> TRAINOP
    TRAINOP --> TPUES
```

Sources: [models/tpu_model_wrapper.py:45-49](), [models/tpu_model_wrapper.py:235-240]()

The cross-shard optimizer ensures efficient gradient synchronization across TPU cores, with an optional debug flag to disable this optimization for CPU debugging.

## TPU-Specific Behavior and Limitations

The framework automatically handles several TPU-specific behaviors and limitations to provide a seamless experience.

### Summary and Gradient Handling

```mermaid
graph TB
    subgraph "Summary Limitations"
        US["use_summaries(params)<br/>Returns False for TPUs"]
        TPU_CHECK{"is_device_tpu"}
        DISABLE["Disable summaries<br/>TPUs don't support tf.summary"]
    end
    
    subgraph "Gradient Summary Handling"
        SG["summarize_gradients<br/>User configuration"]
        CTO["create_train_op<br/>Training operation creation"]
        OVERRIDE["Override to False<br/>for TPU devices"]
        LOG["Logging warning<br/>about TPU limitation"]
    end
    
    subgraph "MAML Integration"
        MAML["MAMLModel<br/>Meta-learning support"]
        MAML_CTO["create_train_op<br/>MAML-specific implementation"]
        MAML_SG["Same gradient summary<br/>handling for TPUs"]
    end
    
    TPU_CHECK --> US
    US --> DISABLE
    SG --> CTO
    CTO --> TPU_CHECK
    TPU_CHECK --> OVERRIDE
    OVERRIDE --> LOG
    MAML --> MAML_CTO
    MAML_CTO --> MAML_SG
```

Sources: [models/abstract_model.py:916-936](), [models/abstract_model.py:360-381](), [models/maml_model.py:401-413]()

The framework automatically disables TensorFlow summaries and gradient summaries on TPUs since these operations are not supported on TPU hardware.

## Integration with Training Infrastructure

The TPU wrapper integrates seamlessly with the T2R training infrastructure while providing TPU-specific optimizations.

### Training Pipeline Integration

```mermaid
graph TB
    subgraph "Model Creation"
        BASE["Base T2R Model<br/>AbstractT2RModel"]
        WRAP["TPUT2RModelWrapper<br/>Wraps base model"]
        CONFIG["TPU Configuration<br/>device_type = 'tpu'"]
    end
    
    subgraph "Training Setup"
        TRC["get_tpu_run_config()<br/>TPU RunConfig"]
        TPUE["TPUEstimator<br/>Uses wrapped model"]
        SF["scaffold_fn<br/>TPU-specific scaffold"]
        HOOKS["training_hooks<br/>TPU-compatible hooks"]
    end
    
    subgraph "Training Execution"
        TRAIN["Training Mode<br/>TPUEstimatorSpec"]
        EVAL["Evaluation Mode<br/>TPUEstimatorSpec"]
        EXPORT["Export Mode<br/>Compatible with CPU/GPU"]
    end
    
    subgraph "Optimizations Applied"
        BF16_OPT["bfloat16 Optimization<br/>Memory and bandwidth"]
        CROSS_SHARD["Cross-shard Gradients<br/>Multi-core aggregation"]
        CAST_OPT["Automatic Casting<br/>Mode-specific dtypes"]
    end
    
    BASE --> WRAP
    CONFIG --> WRAP
    WRAP --> TRC
    TRC --> TPUE
    TPUE --> SF
    TPUE --> HOOKS
    TPUE --> TRAIN
    TPUE --> EVAL
    TRAIN --> EXPORT
    WRAP --> BF16_OPT
    WRAP --> CROSS_SHARD
    WRAP --> CAST_OPT
```

Sources: [models/tpu_model_wrapper.py:84-93](), [models/tpu_model_wrapper.py:256-298](), [models/tpu_model_wrapper.py:316-322]()

The wrapper provides a `scaffold_fn` that handles TPU-specific initialization and checkpoint management, while maintaining compatibility with the standard T2R training pipeline.

## TPU Preprocessor Integration

The TPU wrapper also integrates with the preprocessing pipeline to ensure data preparation is optimized for TPU consumption.

### Preprocessor Wrapping

```mermaid
graph LR
    subgraph "Preprocessor Chain"
        BP["Base Preprocessor<br/>Model's preprocessor"]
        TPUW_PP["TPUPreprocessorWrapper<br/>TPU-optimized preprocessing"]
        SPEC["Specification Handling<br/>bfloat16 conversions"]
    end
    
    subgraph "Packing Functions"
        GFSP["get_feature_specification_for_packing<br/>Uses base preprocessor"]
        GLSP["get_label_specification_for_packing<br/>Uses base preprocessor"]
        PACK["create_pack_features<br/>Delegated to base model"]
    end
    
    BP --> TPUW_PP
    TPUW_PP --> SPEC
    GFSP --> BP
    GLSP --> BP
    PACK --> BP
```

Sources: [models/tpu_model_wrapper.py:122-125](), [models/tpu_model_wrapper.py:324-328]()

The TPU wrapper ensures that preprocessing operations are compatible with TPU requirements while maintaining the same interface as the base model's preprocessor.

---

# Page: Meta-Learning Integration

# Meta-Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [meta_learning/maml_model_test.py](meta_learning/maml_model_test.py)
- [meta_learning/meta_tf_models.py](meta_learning/meta_tf_models.py)
- [meta_learning/meta_tfdata.py](meta_learning/meta_tfdata.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)

</details>



## Purpose and Scope

This document explains how meta-learning capabilities are integrated into the Tensor2Robot framework. It covers the `MAMLModel` implementation, meta-learning data processing, and how meta-learning models extend the core T2R abstractions to support few-shot learning and fast adaptation.

For information about the base model abstractions that meta-learning builds upon, see [Model Interface & Abstractions](#2.1). For TPU support with meta-learning models, see [TPU Support & Optimization](#2.2).

## Architecture Overview

The meta-learning integration in T2R follows a wrapper pattern where existing T2R models can be enhanced with meta-learning capabilities without modifying their core implementation. The system is built around the Model-Agnostic Meta-Learning (MAML) algorithm.

```mermaid
graph TB
    subgraph "Base T2R Model"
        BM[AbstractT2RModel]
        BP[BasePreprocessor]
        BIF[inference_network_fn]
        BTF[model_train_fn]
    end
    
    subgraph "Meta-Learning Layer"
        MM[MAMLModel]
        MP[MAMLPreprocessorV2]
        MIL[MAMLInnerLoopGradientDescent]
        MTD[meta_tfdata]
    end
    
    subgraph "Meta-Learning Data Structure"
        CS[condition_samples]
        IS[inference_samples]
        TV[TrainValPair]
    end
    
    BM --> MM
    BP --> MP
    MM --> MIL
    MP --> MTD
    MTD --> CS
    MTD --> IS
    CS --> TV
    IS --> TV
    
    MM --> BIF
    MM --> BTF
    
    style MM fill:#e1f5fe
    style MP fill:#fff3e0
    style MIL fill:#f3e5f5
```

Sources: [meta_learning/maml_model.py:71-550](), [meta_learning/meta_tfdata.py:1-282](), [models/abstract_model.py:162-835]()

## MAMLModel Class

The `MAMLModel` class is the core abstraction for meta-learning in T2R. It wraps an existing `AbstractT2RModel` and extends it with meta-learning capabilities through inner loop gradient descent.

### Class Structure and Inheritance

```mermaid
classDiagram
    class AbstractT2RModel {
        +inference_network_fn()
        +model_train_fn()
        +model_eval_fn()
        +get_feature_specification()
        +get_label_specification()
    }
    
    class MAMLModel {
        -_base_model: AbstractT2RModel
        -_num_inner_loop_steps: int
        -_var_scope: str
        -_use_parallel_for: bool
        +inference_network_fn()
        +model_train_fn()
        +_select_inference_output()
        +_map_task_learn()
        +infer_base_model_output_dtypes()
    }
    
    class MAMLInnerLoopGradientDescent {
        +inner_loop()
        +add_parameter_summaries()
    }
    
    AbstractT2RModel <|-- MAMLModel
    MAMLModel --> MAMLInnerLoopGradientDescent
```

Sources: [meta_learning/maml_model.py:71-112](), [models/abstract_model.py:162-183]()

### Key Configuration Options

The `MAMLModel` provides several key configuration options:

| Parameter | Description | Default | Code Location |
|-----------|-------------|---------|---------------|
| `num_inner_loop_steps` | Number of gradient descent steps per task | 1 | [meta_learning/maml_model.py:78]() |
| `var_scope` | Variable scope for trainable parameters | None | [meta_learning/maml_model.py:79]() |
| `use_parallel_for` | Use `tf.vectorized_map` vs `tf.map_fn` | False | [meta_learning/maml_model.py:80]() |
| `base_model` | Wrapped T2R model for inner loop | Required | [meta_learning/maml_model.py:76]() |

Sources: [meta_learning/maml_model.py:74-112]()

## Data Processing Pipeline

Meta-learning requires a specialized data format that separates conditioning (support) samples from inference (query) samples for each task.

### Data Structure and Flow

```mermaid
graph LR
    subgraph "Raw Data"
        FF[file_patterns]
        TF[TFRecord_files]
    end
    
    subgraph "Meta Data Processing"
        PR[parallel_read]
        STV[split_train_val]
        TVP[TrainValPair]
    end
    
    subgraph "Meta Specifications"
        CFS[condition_features]
        CLS[condition_labels]
        IFS[inference_features]
        ILS[inference_labels]
    end
    
    FF --> TF
    TF --> PR
    PR --> STV
    STV --> TVP
    TVP --> CFS
    TVP --> CLS
    TVP --> IFS
    TVP --> ILS
    
    style PR fill:#e1f5fe
    style TVP fill:#fff3e0
```

Sources: [meta_learning/meta_tfdata.py:31-128](), [meta_learning/meta_tfdata.py:130-151]()

### Specification Creation

The framework automatically creates meta-learning specifications from base model specifications:

```mermaid
graph TB
    subgraph "Base Model Specs"
        BFS[base_feature_spec]
        BLS[base_label_spec]
    end
    
    subgraph "Meta Spec Generation"
        CMFS[create_maml_feature_spec]
        CMLS[create_maml_label_spec]
    end
    
    subgraph "Generated Meta Specs"
        MFS[meta_feature_spec]
        MLS[meta_label_spec]
    end
    
    subgraph "Nested Structure"
        CF["condition.features"]
        CL["condition.labels"]
        IF["inference.features"]
        IL["inference.labels"]
    end
    
    BFS --> CMFS
    BLS --> CMLS
    CMFS --> MFS
    CMLS --> MLS
    MFS --> CF
    MFS --> IF
    MLS --> CL
    MLS --> IL
    
    style CMFS fill:#e1f5fe
    style CMLS fill:#e1f5fe
```

Sources: [meta_learning/maml_model.py:126-137](), [meta_learning/preprocessors.py]()

## Inner Loop Implementation

The inner loop is the core of the MAML algorithm, where the model adapts to individual tasks through gradient descent.

### Inner Loop Execution Flow

```mermaid
sequenceDiagram
    participant MM as MAMLModel
    participant IL as MAMLInnerLoopGradientDescent
    participant BM as base_model
    participant TL as task_learn
    
    MM->>IL: Create maml_inner_loop_instance
    MM->>TL: Define task_learn function
    TL->>IL: Call inner_loop()
    IL->>BM: inference_network_fn()
    IL->>BM: model_train_fn()
    IL->>IL: Compute gradients
    IL->>IL: Update parameters
    IL->>BM: Updated inference_network_fn()
    IL->>TL: Return adapted outputs
    TL->>MM: Return condition_output, inference_output, inner_loss
```

Sources: [meta_learning/maml_model.py:258-288](), [meta_learning/maml_inner_loop.py]()

### Task Learning Function

The `task_learn` function orchestrates the adaptation process for individual tasks:

```mermaid
graph TB
    subgraph "Task Learning Process"
        TL[task_learn_function]
        IL[inner_loop_params]
        MIL[maml_inner_loop_instance]
        CO[condition_outputs]
        IO[inference_output]
        ILS[inner_loss]
    end
    
    subgraph "Base Model Integration"
        INF[inference_network_fn]
        MTF[model_train_fn]
        GD[gradient_descent]
    end
    
    TL --> IL
    IL --> MIL
    MIL --> INF
    MIL --> MTF
    MIL --> GD
    GD --> CO
    GD --> IO
    GD --> ILS
    
    style TL fill:#e1f5fe
    style MIL fill:#fff3e0
```

Sources: [meta_learning/maml_model.py:260-288]()

## Preprocessing Integration

Meta-learning models use specialized preprocessors that handle the train/val split structure required for few-shot learning.

### Preprocessor Architecture

```mermaid
graph TB
    subgraph "Preprocessor Hierarchy"
        AP[AbstractPreprocessor]
        MP[MAMLPreprocessorV2]
        BP[base_preprocessor]
    end
    
    subgraph "Meta Processing Operations"
        CMF[create_meta_map_fn]
        FBE[flatten_batch_examples]
        UBE[unflatten_batch_examples]
        TV[TrainValPair]
    end
    
    AP --> MP
    MP --> BP
    MP --> CMF
    CMF --> FBE
    CMF --> UBE
    FBE --> TV
    UBE --> TV
    
    style MP fill:#e1f5fe
    style CMF fill:#fff3e0
```

Sources: [meta_learning/maml_model.py:114-125](), [meta_learning/preprocessors.py]()

## Training and Evaluation

The meta-learning training process optimizes over task distributions rather than individual samples, implementing the outer loop of the MAML algorithm.

### Meta-Training Flow

```mermaid
graph TB
    subgraph "Meta Training Pipeline"
        MTF[model_train_fn]
        FBE[flatten_batch_examples]
        BMTF[base_model_train_fn]
        OL[outer_loop_loss]
    end
    
    subgraph "Inner Loop Monitoring"
        ILS[inner_loop_steps]
        AS[add_summaries]
        CS[condition_summaries]
        IS[inference_summaries]
    end
    
    subgraph "Loss Computation"
        CFL[condition_features_flat_batch]
        CLL[condition_labels_flat_batch]
        IFL[inference_features_flat_batch]
        LFB[labels_flat_batch]
    end
    
    MTF --> FBE
    FBE --> BMTF
    BMTF --> OL
    MTF --> ILS
    ILS --> AS
    AS --> CS
    AS --> IS
    FBE --> CFL
    FBE --> CLL
    FBE --> IFL
    FBE --> LFB
    
    style MTF fill:#e1f5fe
    style OL fill:#fff3e0
```

Sources: [meta_learning/maml_model.py:415-496](), [meta_learning/maml_model.py:447-465]()

## Integration with T2R Framework

Meta-learning models integrate seamlessly with the existing T2R infrastructure, maintaining compatibility with TPU training and model serving.

### Framework Integration Points

```mermaid
graph TB
    subgraph "T2R Core Infrastructure"
        AI[AbstractT2RModel]
        TW[TPUT2RModelWrapper]
        TE[train_eval_model]
    end
    
    subgraph "Meta-Learning Components"
        MM[MAMLModel]
        MP[MAMLPreprocessorV2]
        MIG[meta_input_generators]
    end
    
    subgraph "Training and Serving"
        EST[tf_estimator]
        TPU[TPUEstimator]
        SM[SavedModel_export]
        PRED[predictor_instances]
    end
    
    AI --> MM
    MM --> TW
    MM --> TE
    MP --> MIG
    TE --> EST
    TE --> TPU
    TE --> SM
    SM --> PRED
    
    style MM fill:#e1f5fe
    style TE fill:#fff3e0
```

Sources: [models/abstract_model.py:162-835](), [models/tpu_model_wrapper.py:53-322](), [meta_learning/maml_model.py:71-550]()

## Parallelization Strategies

The framework provides two parallelization strategies for meta-learning across tasks:

### Map Function Comparison

| Strategy | Implementation | Use Case | Limitations |
|----------|---------------|----------|-------------|
| `tf.map_fn` | Standard sequential mapping | General purpose, stable | Lower performance |
| `tf.vectorized_map` | Parallel vectorized execution | High performance scenarios | No conv layers, no EMA |

```mermaid
graph TB
    subgraph "Parallelization Choice"
        UP[use_parallel_for]
        MF[tf_map_fn]
        PF[pfor_map_fn]
        VM[tf_vectorized_map]
    end
    
    subgraph "Execution Strategies"
        SEQ[sequential_execution]
        PAR[parallel_execution]
        BATCH[batch_size_inference]
        DTYPE[dtype_inference]
    end
    
    UP --> MF
    UP --> PF
    MF --> SEQ
    PF --> PAR
    PF --> VM
    SEQ --> BATCH
    SEQ --> DTYPE
    
    style UP fill:#e1f5fe
    style PF fill:#fff3e0
```

Sources: [meta_learning/maml_model.py:43-67](), [meta_learning/maml_model.py:186-228]()

## Usage Patterns and Examples

### Basic MAML Model Creation

The most common pattern for creating a meta-learning model:

```python
base_model = SomeT2RModel(...)
maml_model = MAMLModel(
    base_model=base_model,
    num_inner_loop_steps=5,
    var_scope="meta_learnable_params"
)
```

### Custom Meta-Learning Implementation

For custom meta-learning algorithms, inherit from `MAMLModel` and implement `_select_inference_output`:

```python
class CustomMAMLModel(MAMLModel):
    def _select_inference_output(self, predictions):
        predictions.condition_output = predictions.full_condition_output.custom_output
        predictions.inference_output = predictions.full_inference_output.custom_output
        return predictions
```

Sources: [meta_learning/maml_model_test.py:237-244]()

## Testing Infrastructure

The framework includes comprehensive testing infrastructure for meta-learning functionality:

### Test Components

```mermaid
graph TB
    subgraph "Test Mocks"
        MMT[MockMetaInputGenerator]
        MEG[MockMetaExportGenerator]
        MAML[MockMAMLModel]
    end
    
    subgraph "Test Scenarios"
        ILS[inner_loop_steps_validation]
        EXP[model_export_testing]
        PRED[prediction_testing]
        SERVO[serving_integration]
    end
    
    subgraph "Test Data"
        COND[condition_samples_per_task]
        INF[inference_samples_per_task]
        BATCH[batch_size_testing]
    end
    
    MMT --> ILS
    MEG --> EXP
    MAML --> PRED
    EXP --> SERVO
    MMT --> COND
    MMT --> INF
    MMT --> BATCH
    
    style MMT fill:#e1f5fe
    style MAML fill:#fff3e0
```

Sources: [meta_learning/maml_model_test.py:43-235](), [meta_learning/maml_model_test.py:246-308]()

## Performance Considerations and Limitations

### Memory and Computational Overhead

| Aspect | Standard Training | Meta-Learning |
|--------|------------------|---------------|
| Memory Usage | O(batch_size) | O(num_tasks × samples_per_task) |
| Computation | Single forward/backward pass | Multiple inner loop iterations |
| Gradient Computation | Standard backprop | Second-order derivatives |

### Technical Limitations

- **Batch Normalization**: Limited support due to `tf.while_loop` usage in inner loop
- **TPU Compatibility**: Requires careful handling of bfloat16 conversions through `TPUT2RModelWrapper`
- **Variable Scoping**: Inner and outer loop variable updates must be carefully managed
- **Convolution Layers**: Not supported with `use_parallel_for=True`

Sources: [meta_learning/maml_model.py:80-94](), [meta_learning/maml_model.py:303-305](), [models/tpu_model_wrapper.py:53-322]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input_generators/default_input_generator.py](input_generators/default_input_generator.py)
- [input_generators/default_input_generator_test.py](input_generators/default_input_generator_test.py)
- [utils/tensorspec_utils.py](utils/tensorspec_utils.py)
- [utils/tensorspec_utils_test.py](utils/tensorspec_utils_test.py)
- [utils/tfdata.py](utils/tfdata.py)
- [utils/tfdata_test.py](utils/tfdata_test.py)

</details>



The Data Pipeline system in Tensor2Robot manages the flow of data from raw files to model inputs, providing a comprehensive framework for data specification, loading, parsing, and preprocessing. This system handles multiple data formats (TFRecord, SSTable), supports complex nested data structures, and integrates with TensorFlow's `tf.data` API for efficient data processing.

For information about model training and evaluation infrastructure that consumes this data pipeline, see [Training & Evaluation](#4). For details about the core model abstractions that define data specifications, see [Model Interface & Abstractions](#2.1).

## Architecture Overview

The data pipeline consists of four main layers that transform raw data files into model-ready tensors:

```mermaid
graph TD
    subgraph "Data Specification Layer"
        ETS["ExtendedTensorSpec<br/>Enhanced tensor specifications"]
        TSS["TensorSpecStruct<br/>Hierarchical data organization"]
        UTIL["tensorspec_utils<br/>Validation and conversion"]
    end
    
    subgraph "Input Generation Layer"
        AIG["AbstractInputGenerator<br/>Base input generator"]
        DRIG["DefaultRecordInputGenerator<br/>TFRecord/SSTable reader"]
        WRIG["WeightedRecordInputGenerator<br/>Multi-dataset sampling"]
        RIG["RandomInputGenerator<br/>Synthetic data generation"]
    end
    
    subgraph "Data Pipeline Layer"
        PR["parallel_read()<br/>Parallel file reading"]
        STP["serialized_to_parsed()<br/>TFExample parsing"]
        PTFE["create_parse_tf_example_fn()<br/>Parsing function factory"]
        COMP["compress/decompress<br/>Image optimization"]
    end
    
    subgraph "Preprocessing Layer"
        PREPROC["preprocess_fn<br/>Data transformations"]
        IMGPROC["Image preprocessing<br/>Augmentation and normalization"]
        BATCH["Batching and shuffling<br/>tf.data operations"]
    end
    
    FILES["Raw Data Files<br/>TFRecord, SSTable"] --> AIG
    ETS --> TSS
    TSS --> UTIL
    UTIL --> AIG
    AIG --> DRIG
    AIG --> WRIG
    AIG --> RIG
    DRIG --> PR
    PR --> STP
    STP --> PTFE
    PTFE --> COMP
    COMP --> PREPROC
    PREPROC --> IMGPROC
    IMGPROC --> BATCH
    BATCH --> MODEL["Model Input<br/>Batched tensors"]
    
    style ETS fill:#e1f5fe
    style AIG fill:#fff3e0
    style PR fill:#e8f5e8
    style PREPROC fill:#f3e5f5
```

Sources: [utils/tensorspec_utils.py:1-1700](), [input_generators/default_input_generator.py:1-315](), [utils/tfdata.py:1-719]()

## Data Specification System

The foundation of the data pipeline is the tensor specification system, which defines the structure, types, and properties of data flowing through the pipeline.

### ExtendedTensorSpec

The `ExtendedTensorSpec` class extends TensorFlow's `TensorSpec` with additional capabilities:

```mermaid
classDiagram
    class ExtendedTensorSpec {
        +shape: TensorShape
        +dtype: tf.DType
        +name: str
        +is_optional: bool
        +is_sequence: bool
        +data_format: str
        +dataset_key: str
        +varlen_default_value: any
        +from_spec(spec, **kwargs)
        +from_tensor(tensor)
        +from_proto(proto)
        +to_proto()
    }
    
    class TensorSpecStruct {
        +OrderedDict functionality
        +Hierarchical access
        +Attribute-style access
        +from_proto(proto)
        +to_proto()
        +to_dict()
    }
    
    ExtendedTensorSpec --> TensorSpecStruct : "organized by"
```

Key features include:
- **Optional tensors**: `is_optional` flag for tensors that may not be present
- **Sequence support**: `is_sequence` for variable-length sequences  
- **Data format**: `data_format` for specifying encoding (e.g., 'jpeg', 'png')
- **Dataset keys**: `dataset_key` for multi-dataset scenarios
- **Variable length**: `varlen_default_value` for padded sequences

Sources: [utils/tensorspec_utils.py:40-279]()

### TensorSpecStruct

The `TensorSpecStruct` class provides hierarchical organization of tensor specifications:

| Feature | Description | Example |
|---------|-------------|---------|
| Hierarchical access | Nested attribute access | `spec.train.images` |
| Flat storage | Internal flat key-value storage | `'train/images'` |
| Mutable operations | Add, delete, modify specs | `spec.train.new_field = tensor_spec` |
| Serialization | Protocol buffer support | `to_proto()`, `from_proto()` |

Sources: [utils/tensorspec_utils.py:302-683]()

## Input Generation Layer

Input generators create `tf.data.Dataset` objects from various data sources, implementing the `AbstractInputGenerator` interface.

### Core Input Generators

```mermaid
graph TD
    subgraph "Input Generator Hierarchy"
        AIG["AbstractInputGenerator<br/>Base class"]
        DRIG["DefaultRecordInputGenerator<br/>File-based data"]
        FRIG["FractionalRecordInputGenerator<br/>Data ablation"]
        MERIG["MultiEvalRecordInputGenerator<br/>Multi-dataset evaluation"]
        WRIG["WeightedRecordInputGenerator<br/>Weighted sampling"]
        GIG["GeneratorInputGenerator<br/>Python generators"]
        RIG["DefaultRandomInputGenerator<br/>Synthetic data"]
        CIG["DefaultConstantInputGenerator<br/>Constant data"]
    end
    
    AIG --> DRIG
    DRIG --> FRIG
    DRIG --> MERIG
    DRIG --> WRIG
    AIG --> GIG
    GIG --> RIG
    GIG --> CIG
    
    DRIG --> TFRECORD["TFRecord Files"]
    DRIG --> SSTABLE["SSTable Files"]
    WRIG --> MULTI["Multiple Datasets"]
    RIG --> SYNTHETIC["Generated Data"]
```

### DefaultRecordInputGenerator

The primary input generator for file-based data supports multiple file formats:

```python
# Configuration options
file_patterns: str          # Comma-separated file patterns
dataset_map: Dict[str, str] # Multi-dataset mapping
batch_size: int            # Batch size for training
preprocess_fn: Callable    # Optional preprocessing function
```

Sources: [input_generators/default_input_generator.py:47-102]()

### Specialized Input Generators

| Generator | Purpose | Key Features |
|-----------|---------|--------------|
| `FractionalRecordInputGenerator` | Data ablation experiments | Selects subset of files |
| `MultiEvalRecordInputGenerator` | Multi-dataset evaluation | Uses `TF_CONFIG` environment |
| `WeightedRecordInputGenerator` | Weighted dataset sampling | Probabilistic file selection |
| `GeneratorInputGenerator` | Python generator support | Custom data generation |

Sources: [input_generators/default_input_generator.py:105-315]()

## Data Pipeline Processing

The tf.data pipeline utilities handle the core data processing operations, transforming serialized data into parsed tensors.

### File Reading and Data Format Detection

```mermaid
flowchart LR
    subgraph "File Pattern Processing"
        FP["File Patterns<br/>comma-separated"] --> IDF["infer_data_format()"]
        IDF --> FORMAT["Data Format<br/>tfrecord, sstable"]
        FORMAT --> GLOB["File Globbing<br/>tf.io.gfile.glob()"]
        GLOB --> FILELIST["File List"]
    end
    
    subgraph "Parallel Reading"
        FILELIST --> PR["parallel_read()"]
        PR --> SHUFFLE["Shard Shuffling"]
        SHUFFLE --> INTERLEAVE["Parallel Interleave"]
        INTERLEAVE --> DATASET["tf.data.Dataset"]
    end
    
    subgraph "Supported Formats"
        TFRECORD["TFRecordDataset"]
        SSTABLE["SSTableDataset"]
    end
    
    FORMAT --> TFRECORD
    FORMAT --> SSTABLE
```

The `parallel_read` function provides efficient multi-file reading:

```python
def parallel_read(file_patterns, num_shards=None, num_readers=None, num_epochs=None):
    # Returns: tf.data.Dataset of serialized examples
```

Sources: [utils/tfdata.py:174-211]()

### TFExample Parsing

The parsing system converts serialized TFExamples into structured tensors:

```mermaid
graph TD
    subgraph "Parsing Pipeline"
        SERIAL["Serialized TFExamples"] --> PARSE["create_parse_tf_example_fn()"]
        PARSE --> WRAPPER["parse_wrapper()"]
        WRAPPER --> FEATURES["Feature Extraction"]
        FEATURES --> DECODE["Image Decoding"]
        DECODE --> VARLEN["VarLen Processing"]
        VARLEN --> VALIDATE["Validation"]
        VALIDATE --> STRUCTURED["Structured Output"]
    end
    
    subgraph "Feature Types"
        FIXED["FixedLenFeature"]
        VARLEN_F["VarLenFeature"]
        SEQUENCE["FixedLenSequenceFeature"]
    end
    
    subgraph "Data Types"
        BFLOAT["bfloat16 Support"]
        IMAGES["Image Decoding"]
        SPARSE["Sparse Tensors"]
    end
    
    WRAPPER --> FIXED
    WRAPPER --> VARLEN_F
    WRAPPER --> SEQUENCE
    FEATURES --> BFLOAT
    DECODE --> IMAGES
    VARLEN --> SPARSE
```

Key parsing features:
- **Multi-dataset support**: Handles multiple datasets with `dataset_key` prefixes
- **Image decoding**: Automatic JPEG/PNG decoding for image specs
- **bfloat16 support**: Automatic dtype conversion for TPU training
- **VarLen features**: Padding and clipping for variable-length sequences

Sources: [utils/tfdata.py:273-543]()

### Data Format Support

| Format | Class | Features |
|--------|-------|----------|
| TFRecord | `tf.data.TFRecordDataset` | Standard TensorFlow format |
| SSTable | `sstable.SSTable` | Large-scale data storage |
| Images | Embedded encoding | JPEG/PNG with automatic decoding |
| Sequences | `SequenceExample` | Variable-length sequences |

Sources: [utils/tfdata.py:29-35]()

## Integration with Training Pipeline

The data pipeline integrates seamlessly with the training infrastructure through the input function pattern:

```mermaid
sequenceDiagram
    participant Model as "T2R Model"
    participant InputGen as "Input Generator"
    participant Pipeline as "tf.data Pipeline"
    participant Estimator as "Estimator"
    
    Model->>InputGen: "set_feature_specifications()"
    Model->>InputGen: "set_label_specifications()"
    InputGen->>Pipeline: "create_dataset()"
    Pipeline->>Pipeline: "parallel_read()"
    Pipeline->>Pipeline: "serialized_to_parsed()"
    Pipeline->>Pipeline: "preprocess_fn()"
    Pipeline->>Estimator: "input_fn()"
    Estimator->>Model: "features, labels"
```

The input function factory pattern enables flexible data pipeline configuration:

```python
def get_input_fn(feature_spec, label_spec, file_patterns, mode, batch_size, preprocess_fn):
    def input_fn(params=None):
        # Returns: tf.data.Dataset
    return input_fn
```

Sources: [utils/tfdata.py:692-719]()

## Data Validation and Error Handling

The pipeline includes comprehensive validation and error handling:

### Specification Validation

```python
# Key validation functions
assert_valid_spec_structure(spec)      # Validates spec structure
assert_equal(spec1, spec2)             # Compares specifications  
assert_required(required, provided)    # Checks required fields
validate_and_pack(spec, tensors)       # Validates and packs tensors
```

### Error Handling

| Error Type | Detection | Handling |
|------------|-----------|----------|
| Invalid data format | File pattern analysis | `ValueError` with format requirements |
| Missing required fields | Spec validation | `ValueError` with missing field names |
| Shape mismatches | Tensor validation | `ValueError` with shape details |
| Type mismatches | Dtype validation | `ValueError` with type information |

Sources: [utils/tensorspec_utils.py:685-1700]()

This data pipeline system provides a robust foundation for handling diverse data sources and formats while maintaining type safety and performance optimization throughout the T2R framework.

---

# Page: TensorSpec System

# TensorSpec System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/tensorspec_utils.py](utils/tensorspec_utils.py)
- [utils/tensorspec_utils_test.py](utils/tensorspec_utils_test.py)

</details>



This document covers the TensorSpec system in Tensor2Robot, which provides enhanced tensor specification capabilities and hierarchical data structures for managing tensor metadata throughout the ML pipeline. The system extends TensorFlow's base `TensorSpec` with additional features for optional tensors, data formats, and hierarchical organization.

For information about how these specifications are used in model definitions, see [Model Interface & Abstractions](#2.1). For details on how tensor specifications integrate with data loading, see [Input Generators](#3.2).

## Core Components

The TensorSpec system consists of two primary components: `ExtendedTensorSpec` for enhanced tensor specifications and `TensorSpecStruct` for hierarchical organization.

### ExtendedTensorSpec Class

```mermaid
graph TB
    subgraph "ExtendedTensorSpec Class"
        ETS[ExtendedTensorSpec]
        ETS --> shape["shape: TensorShape"]
        ETS --> dtype["dtype: tf.DType"]
        ETS --> name["name: str"]
        ETS --> is_optional["is_optional: bool"]
        ETS --> is_sequence["is_sequence: bool"]
        ETS --> data_format["data_format: str"]
        ETS --> dataset_key["dataset_key: str"]
        ETS --> varlen_default_value["varlen_default_value: Any"]
    end
    
    subgraph "Factory Methods"
        from_spec["from_spec()"]
        from_tensor["from_tensor()"]
        from_proto["from_proto()"]
        to_spec["to_spec()"]
    end
    
    subgraph "Serialization"
        to_proto["to_proto()"]
        from_serialized_proto["from_serialized_proto()"]
    end
    
    ETS --> from_spec
    ETS --> from_tensor
    ETS --> from_proto
    ETS --> to_spec
    ETS --> to_proto
    ETS --> from_serialized_proto
```

The `ExtendedTensorSpec` class extends TensorFlow's base `TensorSpec` with additional capabilities:

- **Optional tensors**: `is_optional` flag allows specifications to be marked as optional in the data pipeline
- **Sequence support**: `is_sequence` flag indicates variable-length sequences using `tf.FixedLenSequenceFeature`
- **Data format metadata**: `data_format` field stores encoding information (e.g., 'jpeg', 'png')
- **Dataset routing**: `dataset_key` enables multi-dataset scenarios
- **Variable length handling**: `varlen_default_value` supports padding/clipping of variable-length tensors

**Sources**: [utils/tensorspec_utils.py:40-279]()

### TensorSpecStruct Hierarchical Organization

```mermaid
graph TB
    subgraph "TensorSpecStruct Architecture"
        TSS[TensorSpecStruct]
        TSS --> OD["OrderedDict base"]
        TSS --> path_prefix["_path_prefix: str"]
        TSS --> dict_view["_dict_view: TensorSpecStruct"]
        
        subgraph "Hierarchical Access"
            flat_keys["train/images<br/>train/actions<br/>test/images"]
            attr_access["struct.train.images<br/>struct.train.actions<br/>struct.test.images"]
            flat_keys --> attr_access
        end
        
        subgraph "Operations"
            flatten["flatten_spec_structure()"]
            pack["pack_flat_sequence_to_spec_structure()"]
            validate["validate_and_pack()"]
        end
    end
    
    TSS --> flat_keys
    TSS --> flatten
    TSS --> pack
    TSS --> validate
```

The `TensorSpecStruct` provides a hierarchical data structure that maintains both flat and nested views:

- **Dual representation**: Internally stores flat keys like `'train/images'` while exposing nested attribute access
- **Mutable views**: Attribute access creates proxy objects that operate on the same underlying data
- **Automatic synchronization**: Changes through attribute access propagate to the flat structure and vice versa

**Sources**: [utils/tensorspec_utils.py:302-683]()

## Key Operations

### Flattening and Packing

```mermaid
graph LR
    subgraph "Hierarchical Structure"
        nested["MockNested(<br/>train=MockBar(images=T1, actions=T2),<br/>test=MockBar(images=T1, actions=T2)<br/>)"]
    end
    
    subgraph "Flatten Process"
        flatten_fn["flatten_spec_structure()"]
        nested --> flatten_fn
    end
    
    subgraph "Flat Structure"
        flat["OrderedDict(<br/>'train/images': T1,<br/>'train/actions': T2,<br/>'test/images': T1,<br/>'test/actions': T2<br/>)"]
        flatten_fn --> flat
    end
    
    subgraph "Pack Process"
        pack_fn["pack_flat_sequence_to_spec_structure()"]
        flat --> pack_fn
    end
    
    subgraph "Reconstructed Structure"
        packed["MockNested(<br/>train=MockBar(...),<br/>test=MockBar(...)<br/>)"]
        pack_fn --> packed
    end
```

The system provides bidirectional conversion between hierarchical and flat representations:

- **`flatten_spec_structure()`**: Converts nested structures to flat `OrderedDict` with joined string paths
- **`pack_flat_sequence_to_spec_structure()`**: Reconstructs hierarchical structure from flat sequence
- **Optional handling**: Automatically handles missing optional tensors during packing

**Sources**: [utils/tensorspec_utils.py:1303-1345](), [utils/tensorspec_utils.py:1348-1427]()

### Validation and Type Checking

| Function | Purpose | Key Features |
|----------|---------|-------------|
| `assert_equal()` | Verify spec equality | Shape, dtype, and structure validation |
| `assert_required()` | Check required specs | Optional tensor handling |
| `validate_and_flatten()` | Validate and flatten | Error reporting with detailed logging |
| `validate_and_pack()` | Validate and pack | Ensures spec compliance |

The validation system ensures tensor specifications match expected requirements:

- **Shape compatibility**: Supports flexible batch dimensions and unknown shapes
- **Type safety**: Validates dtype consistency across the pipeline
- **Optional tensor handling**: Distinguishes between required and optional specifications

**Sources**: [utils/tensorspec_utils.py:1142-1207](), [utils/tensorspec_utils.py:1210-1277]()

## Data Type Management

### Type Conversion Utilities

```mermaid
graph TB
    subgraph "Type Conversion System"
        float32["tf.float32 tensors"]
        bfloat16["tf.bfloat16 tensors"]
        
        subgraph "Conversion Functions"
            replace_dtype["replace_dtype()"]
            cast_float32_to_bfloat16["cast_float32_to_bfloat16()"]
            cast_bfloat16_to_float32["cast_bfloat16_to_float32()"]
        end
        
        subgraph "Use Cases"
            tpu_training["TPU Training<br/>(bfloat16 optimization)"]
            cpu_preprocessing["CPU Preprocessing<br/>(float32 required)"]
        end
    end
    
    float32 --> cast_float32_to_bfloat16
    cast_float32_to_bfloat16 --> bfloat16
    bfloat16 --> cast_bfloat16_to_float32
    cast_bfloat16_to_float32 --> float32
    
    replace_dtype --> tpu_training
    cast_float32_to_bfloat16 --> tpu_training
    cast_bfloat16_to_float32 --> cpu_preprocessing
```

The system provides utilities for managing data type conversions, particularly for TPU optimization:

- **`replace_dtype()`**: Replaces all specifications of one dtype with another
- **`cast_float32_to_bfloat16()`**: Converts tensors based on output specification requirements
- **`cast_bfloat16_to_float32()`**: Converts bfloat16 tensors back to float32

**Sources**: [utils/tensorspec_utils.py:690-752]()

### Feature Dictionary Generation

The system converts tensor specifications to TensorFlow feature dictionaries for parsing:

```python
# Example usage pattern
features, tensor_spec_dict = tensorspec_to_feature_dict(
    tensor_spec_struct, decode_images=True)
```

Key capabilities:
- **Image handling**: Automatically detects encoded images via `data_format` field
- **Sequence support**: Generates `tf.FixedLenSequenceFeature` for sequence tensors
- **Variable length**: Creates `tf.VarLenFeature` for variable-length tensors

**Sources**: [utils/tensorspec_utils.py:1596-1628]()

## Integration with TensorFlow

### Placeholder and Tensor Creation

| Function | Purpose | Output |
|----------|---------|--------|
| `make_placeholders()` | Create tf.placeholder from specs | Placeholders with flexible batch dimensions |
| `make_random_tensors()` | Generate random test data | Random tensors matching spec shapes |
| `make_constant_numpy()` | Create constant test arrays | NumPy arrays with constant values |

The system provides utilities for creating TensorFlow graph elements from specifications:

- **Flexible batching**: Supports fixed, variable, and no batch dimensions
- **Sequence handling**: Automatically handles sequence length dimensions
- **Test data generation**: Creates random or constant data for testing

**Sources**: [utils/tensorspec_utils.py:783-920]()

### Variable Length Tensor Support

The system handles variable-length tensors through padding and clipping:

```python
# Specification with variable length support
varlen_spec = ExtendedTensorSpec(
    shape=(3,), dtype=tf.int64, 
    varlen_default_value=0.0)
```

- **Padding**: Extends short sequences with default values
- **Clipping**: Truncates long sequences to specified length
- **Image sequences**: Supports variable-length image lists

**Sources**: [utils/tensorspec_utils.py:1631-1682]()

## Serialization and Persistence

The system provides protocol buffer serialization for persistent storage:

- **ExtendedTensorSpec**: Serializes to `t2r_pb2.ExtendedTensorSpec` proto
- **TensorSpecStruct**: Serializes to `t2r_pb2.TensorSpecStruct` proto
- **Asset management**: Saves specifications alongside exported models

**Sources**: [utils/tensorspec_utils.py:193-208](), [utils/tensorspec_utils.py:424-435](), [utils/tensorspec_utils.py:1685-1733]()

---

# Page: Input Generators

# Input Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export_generators/abstract_export_generator.py](export_generators/abstract_export_generator.py)
- [input_generators/abstract_input_generator.py](input_generators/abstract_input_generator.py)
- [input_generators/default_input_generator.py](input_generators/default_input_generator.py)
- [input_generators/default_input_generator_test.py](input_generators/default_input_generator_test.py)

</details>



Input Generators are responsible for creating `tf.data.Dataset` pipelines that load and batch training data for T2R models. They serve as the bridge between raw data files (TFRecords, SSTables) and the structured tensor specifications that models expect.

For information about data preprocessing after loading, see [Image Preprocessing](#3.4). For details on tensor specifications themselves, see [TensorSpec System](#3.1).

## Overview

Input generators implement the `AbstractInputGenerator` interface and provide dataset creation functionality for the T2R training pipeline. They handle data loading, batching, and integration with the tf.Estimator API.

### Input Generator Architecture

```mermaid
graph TB
    subgraph "Abstract Base"
        AIG["AbstractInputGenerator"]
    end
    
    subgraph "File-based Generators"
        DRIG["DefaultRecordInputGenerator<br/>TFRecord/SSTable loading"]
        FRIG["FractionalRecordInputGenerator<br/>File subset selection"]
        MERIG["MultiEvalRecordInputGenerator<br/>Multi-dataset evaluation"]
        WRIG["WeightedRecordInputGenerator<br/>Weighted dataset sampling"]
    end
    
    subgraph "Generator-based"
        GIG["GeneratorInputGenerator<br/>Python generator base"]
        DRIG_rand["DefaultRandomInputGenerator<br/>Random data generation"]
        DCIG["DefaultConstantInputGenerator<br/>Constant data generation"]
    end
    
    AIG --> DRIG
    AIG --> FRIG
    AIG --> MERIG
    AIG --> WRIG
    AIG --> GIG
    GIG --> DRIG_rand
    GIG --> DCIG
```

**Sources:** [input_generators/abstract_input_generator.py:33-34](), [input_generators/default_input_generator.py:48-49](), [input_generators/default_input_generator.py:105-106](), [input_generators/default_input_generator.py:128-129](), [input_generators/default_input_generator.py:143-146](), [input_generators/default_input_generator.py:197-198](), [input_generators/default_input_generator.py:210-211](), [input_generators/default_input_generator.py:229-230]()

## AbstractInputGenerator

The `AbstractInputGenerator` class provides the foundational interface for all input generators. It manages tensor specifications, preprocessing functions, and dataset creation.

### Core Methods

| Method | Purpose |
|--------|---------|
| `create_dataset()` | Abstract method to create `tf.data.Dataset` |
| `create_dataset_input_fn()` | Returns `input_fn` for tf.Estimator API |
| `set_specification_from_model()` | Configure specs from T2R model |
| `set_preprocess_fn()` | Register preprocessing function |

### Specification Management

Input generators maintain both input and output specifications:

```mermaid
graph LR
    subgraph "Specification Flow"
        FS["_feature_spec<br/>Input feature specs"]
        LS["_label_spec<br/>Input label specs"]
        OFS["_out_feature_spec<br/>Output feature specs"]
        OLS["_out_label_spec<br/>Output label specs"]
        PF["_preprocess_fn<br/>Preprocessing function"]
    end
    
    subgraph "T2R Model Integration"
        MODEL["T2RModel"]
        PREP["Preprocessor"]
    end
    
    MODEL --> PREP
    PREP --> FS
    PREP --> LS
    PREP --> OFS
    PREP --> OLS
    PREP --> PF
```

**Sources:** [input_generators/abstract_input_generator.py:50-57](), [input_generators/abstract_input_generator.py:76-98](), [input_generators/abstract_input_generator.py:64-74]()

## File-based Input Generators

### DefaultRecordInputGenerator

The primary input generator for loading data from TFRecord, SSTable, or Recordio files.

```python
# Configuration options
@gin.configurable
class DefaultRecordInputGenerator(AbstractInputGenerator):
    def __init__(self, 
                 file_patterns=None,
                 dataset_map=None, 
                 label='',
                 **parent_kwargs)
```

**Key Features:**
- Supports single dataset via `file_patterns`
- Supports multi-dataset via `dataset_map` 
- Integrates with `tfdata.get_input_fn()` for dataset creation
- Handles batch sizing and preprocessing

**Sources:** [input_generators/default_input_generator.py:48-76](), [input_generators/default_input_generator.py:77-101]()

### FractionalRecordInputGenerator

Extends `DefaultRecordInputGenerator` to use only a fraction of available files, useful for data ablation studies.

```python
# Uses first file_fraction percent of files
FractionalRecordInputGenerator(
    file_fraction=0.3,  # Use 30% of files
    file_patterns="path/to/files/*.tfrecord"
)
```

**Sources:** [input_generators/default_input_generator.py:105-124]()

### MultiEvalRecordInputGenerator

Enables evaluation on multiple datasets by reading dataset selection from the `TF_CONFIG` environment variable.

```python
# Configured via TF_CONFIG environment variable
os.environ['TF_CONFIG'] = json.dumps({'multi_eval_name': 'dataset_key'})
```

**Sources:** [input_generators/default_input_generator.py:128-140](), [input_generators/default_input_generator.py:36-44]()

### WeightedRecordInputGenerator

Samples from multiple datasets with configurable weights, useful for balancing training data from different sources.

```mermaid
graph TB
    subgraph "Weighted Sampling Process"
        FP["file_patterns<br/>Multiple file patterns"]
        DS["datasets[]<br/>Individual datasets"]
        WS["tf.data.experimental.sample_from_datasets()<br/>Weighted sampling"]
        BD["Batched Dataset<br/>Combined output"]
    end
    
    FP --> DS
    DS --> WS
    WS --> BD
    
    subgraph "Configuration"
        W["weights[]<br/>Sampling weights"]
        SS["shuffle_buffer_size<br/>Shuffle configuration"]
        PC["num_parallel_calls<br/>Parallelization"]
    end
    
    W --> WS
    SS --> DS
    PC --> DS
```

**Sources:** [input_generators/default_input_generator.py:229-314]()

## Generator-based Input Generators

### GeneratorInputGenerator

Abstract base class for creating datasets from Python generators, useful for synthetic data or custom data sources.

**Key Components:**
- `_generator_fn()` - Abstract method to implement data generation
- Automatic shape and dtype inference from specifications
- Support for sequence data via `sequence_length` parameter

**Sources:** [input_generators/default_input_generator.py:143-193]()

### DefaultRandomInputGenerator

Generates random data matching the specified tensor specifications, useful for testing and debugging.

```python
def _generator_fn(self, batch_size):
    while True:
        features = tensorspec_utils.make_random_numpy(
            self._feature_spec, batch_size, self._sequence_length)
        labels = tensorspec_utils.make_random_numpy(
            self._label_spec, batch_size, self._sequence_length)
        yield features, labels
```

**Sources:** [input_generators/default_input_generator.py:197-206]()

### DefaultConstantInputGenerator

Generates constant data with a specified value, useful for testing model behavior with fixed inputs.

**Sources:** [input_generators/default_input_generator.py:210-225]()

## Integration with Training Pipeline

Input generators integrate with the T2R training system through the tf.Estimator API:

```mermaid
graph LR
    subgraph "Training Integration"
        IG["InputGenerator"]
        IF["input_fn()"]
        DS["tf.data.Dataset"]
        EST["tf.Estimator"]
    end
    
    subgraph "Specifications"
        FS["Feature Specs"]
        LS["Label Specs"]
        PF["Preprocess Function"]
    end
    
    FS --> IG
    LS --> IG
    PF --> IG
    IG --> IF
    IF --> DS
    DS --> EST
```

**Usage Pattern:**
1. Input generator configured with data sources
2. Specifications set from T2R model via `set_specification_from_model()`
3. `create_dataset_input_fn()` creates estimator-compatible input function
4. Training system calls input function to get batched data

**Sources:** [input_generators/abstract_input_generator.py:131-160](), [input_generators/abstract_input_generator.py:76-98]()

## Configuration and Testing

Input generators support Gin configuration for flexible parameter management:

```python
# Example Gin configuration
DefaultRecordInputGenerator.file_patterns = "path/to/data/*.tfrecord"
DefaultRecordInputGenerator.batch_size = 32

WeightedRecordInputGenerator.weights = [0.7, 0.3]
WeightedRecordInputGenerator.shuffle_buffer_size = 1000
```

**Testing Infrastructure:**
- Comprehensive test suite in `default_input_generator_test.py`
- Tests for all major input generator types
- Validation of tensor specifications and data shapes
- Multi-dataset and weighted sampling validation

**Sources:** [input_generators/default_input_generator_test.py:101-161]()

---

# Page: tf.data Pipeline Utilities

# tf.data Pipeline Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/tfdata.py](utils/tfdata.py)
- [utils/tfdata_test.py](utils/tfdata_test.py)

</details>



## Purpose and Scope

The tf.data Pipeline Utilities provide a comprehensive set of functions for building efficient TensorFlow data pipelines within the Tensor2Robot framework. These utilities handle the complete data flow from raw file patterns to parsed, batched tensors ready for model consumption. The system automatically infers data formats, handles parallel reading, performs TFExample parsing, and integrates seamlessly with T2R's TensorSpec system.

For information about TensorSpec specifications that define the structure of data flowing through these pipelines, see [TensorSpec System](#3.1). For details on Input Generators that use these utilities, see [Input Generators](#3.2).

## Data Format Detection and File Handling

The system automatically detects data formats from file patterns and manages file discovery:

```mermaid
graph TD
    FP["file_patterns<br/>(comma-separated)"] --> IDF[infer_data_format]
    IDF --> DF["data_format<br/>(tfrecord, sstable, recordio)"]
    
    FP --> GF[get_data_format_and_filenames]
    GF --> FL["filenames<br/>(expanded glob patterns)"]
    
    DF --> DFM["DATA_FORMAT<br/>{tfrecord: TFRecordDataset}"]
    DF --> RR["RECORD_READER<br/>{tfrecord: TFRecordReader}"]
    
    FL --> PR[parallel_read]
    DFM --> PR
    PR --> DS["tf.data.Dataset<br/>(serialized examples)"]
```

**Sources:** [utils/tfdata.py:64-139](), [utils/tfdata.py:29-34]()

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `infer_data_format()` | Detects format from file patterns | file_patterns (str) | data_format (str) |
| `get_data_format_and_filenames()` | Extracts format and expands globs | file_patterns (str) | data_format, filenames (list) |
| `get_dataset_metadata()` | Estimates dataset size | file_patterns (str) | data_format, num_shards, examples_per_shard |

## Parallel Reading Infrastructure

The `parallel_read()` function creates optimized datasets with parallel file reading and shard interleaving:

```mermaid
graph LR
    subgraph "parallel_read Function"
        FP["file_patterns"] --> GDFF[get_data_format_and_filenames]
        GDFF --> FL["filenames[]"]
        FL --> FDS["tf.data.Dataset.from_tensor_slices"]
        FDS --> SH["dataset.shuffle<br/>(avoid inter-shard correlations)"]
        SH --> REP["dataset.repeat<br/>(num_epochs)"]
        REP --> PI["parallel_interleave<br/>(DATA_FORMAT[data_format])"]
        PI --> DS["Dataset<br/>(serialized protos)"]
    end
```

**Sources:** [utils/tfdata.py:174-211]()

The function supports configurable parameters:
- `num_shards`: Controls shard count
- `num_readers`: Parallel reader tasks (defaults to num_shards)
- `num_epochs`: Repetition count (infinite by default)

## TFExample Parsing System

The core parsing system converts serialized TFExample protos to structured tensors using TensorSpec definitions:

```mermaid
graph TD
    subgraph "Parsing Pipeline"
        SP["Serialized Protos"] --> CPTF[create_parse_tf_example_fn]
        CPTF --> PF["parse_tf_example_fn"]
        
        subgraph "Parser Function Components"
            PF --> GPD[_get_sstable_proto_dict]
            GPD --> PW["parse_wrapper<br/>(handles bfloat16, sequences)"]
            PW --> DI["decode_image<br/>(JPEG/PNG decoding)"]
            DI --> VTP["validate_and_pack<br/>(TensorSpec validation)"]
        end
        
        VTP --> FT["features, labels<br/>(structured tensors)"]
    end
    
    subgraph "Spec Integration"
        FS["feature_tspec"] --> CPTF
        LS["label_tspec"] --> CPTF
        TTFD["tensorspec_to_feature_dict"] --> PW
    end
```

**Sources:** [utils/tfdata.py:273-543]()

### Key Parsing Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **bfloat16 Support** | `maybe_map_bfloat()` function | Handles bfloat16 tensors by converting to float32 for parsing |
| **Sequence Support** | `tf.parse_sequence_example()` | Parses SequenceExample protos with context and sequence features |
| **Image Decoding** | `decode_image()` function | Automatically decodes JPEG/PNG images based on TensorSpec |
| **Sparse Tensors** | `tf.sparse.to_dense()` | Converts sparse features to dense with default values |
| **Multi-Dataset** | Dataset key prefixing | Handles multiple datasets in single pipeline |

## Input Pipeline Construction

The `default_input_fn_tmpl()` function provides a complete, configurable input pipeline:

```mermaid
graph TD
    subgraph "Input Pipeline Template"
        FPM["file_patterns_map<br/>{dataset_key: patterns}"] --> RD["Read Datasets"]
        
        subgraph "Per-Dataset Processing"
            RD --> LF["tf.data.Dataset.list_files"]
            LF --> INT["filenames_dataset.interleave<br/>(DATA_FORMAT[data_format])"]
            INT --> SH["dataset.shuffle<br/>(if training)"]
            SH --> REP["dataset.repeat()"]
            REP --> B["dataset.batch<br/>(batch_size)"]
        end
        
        B --> ZIP["tf.data.Dataset.zip<br/>(merge datasets)"]
        ZIP --> STP["serialized_to_parsed"]
        STP --> PP["preprocess_fn<br/>(optional)"]
        PP --> OPT["dataset.with_options<br/>(performance tuning)"]
        OPT --> PF["dataset.prefetch"]
        PF --> FDS["Final Dataset"]
    end
```

**Sources:** [utils/tfdata.py:629-689]()

### Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `num_parallel_calls` | 4 | Parallel parsing operations |
| `shuffle_buffer_size` | 500 | Shuffle buffer size for training |
| `prefetch_buffer_size` | AUTOTUNE | Prefetch buffer optimization |
| `parallel_shards` | 10 | Parallel preprocessing operations |

## Image Compression and Decompression

The system provides specialized image handling utilities:

```mermaid
graph LR
    subgraph "Image Processing"
        IMG["Image Tensors"] --> CF[create_compress_fn]
        CF --> COMP["compress_fn<br/>(JPEG encoding)"]
        COMP --> CIMG["Compressed Images"]
        
        CIMG --> DCF[create_decompress_fn]
        DCF --> DECOMP["decompress_fn<br/>(JPEG decoding)"]
        DECOMP --> DIMG["Decompressed Images"]
    end
    
    subgraph "Spec-Based Processing"
        FS["feature_spec"] --> CF
        LS["label_spec"] --> CF
        FS --> DCF
        LS --> DCF
    end
```

**Sources:** [utils/tfdata.py:546-626]()

The compression functions operate only on features/labels with `data_format='jpeg'` in their TensorSpec, allowing selective compression of image data while preserving other tensor types.

## Integration with T2R Framework

The utilities integrate seamlessly with T2R's core systems:

```mermaid
graph TD
    subgraph "T2R Integration Points"
        IGEN["Input Generators<br/>(from page 3.2)"] --> GIF[get_input_fn]
        GIF --> DIFT[default_input_fn_tmpl]
        
        TSPEC["TensorSpec System<br/>(from page 3.1)"] --> CPTF[create_parse_tf_example_fn]
        CPTF --> STP[serialized_to_parsed]
        
        subgraph "Estimator Integration"
            DIFT --> INPUTFN["input_fn<br/>(for tf.Estimator)"]
            INPUTFN --> GBS[get_batch_size]
            GBS --> PARAMS["params<br/>(TPUEstimator batch size)"]
        end
        
        PREP["Preprocessors<br/>(from page 3.4)"] --> DIFT
    end
```

**Sources:** [utils/tfdata.py:692-718](), [utils/tfdata.py:38-61]()

## Error Handling and Validation

The system includes comprehensive error handling:

| Error Type | Function | Validation |
|------------|----------|------------|
| **Invalid Data Format** | `infer_data_format()` | Checks for supported formats in file patterns |
| **Missing Files** | `get_data_format_and_filenames()` | Validates glob patterns return files |
| **Image Decoding** | `decode_image()` | Handles empty images, validates dimensions |
| **Dtype Validation** | `parse_wrapper()` | Ensures compatible dtypes for tf.parse_example |
| **Pixel Encoding** | Image decoding | Restricts to uint8/uint16 for images |

**Sources:** [utils/tfdata.py:80-89](), [utils/tfdata.py:114-117](), [utils/tfdata.py:459-461](), [utils/tfdata.py:347-350]()

## Usage Examples

The utilities are typically used through the Input Generator system, but can be used directly:

```python
# Direct usage pattern
dataset = tfdata.parallel_read(file_patterns="data/*.tfrecord")
dataset = dataset.batch(32)
dataset = tfdata.serialized_to_parsed(dataset, feature_spec, label_spec)

# Through input function
input_fn = tfdata.get_input_fn(
    feature_spec=feature_spec,
    label_spec=label_spec,
    file_patterns="data/*.tfrecord",
    mode=tf.estimator.ModeKeys.TRAIN,
    batch_size=32,
    preprocess_fn=my_preprocess_fn
)
```

**Sources:** [utils/tfdata_test.py:77-79](), [utils/tfdata_test.py:117-119]()

---

# Page: Image Preprocessing

# Image Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/tec.py](layers/tec.py)
- [preprocessors/distortion.py](preprocessors/distortion.py)
- [preprocessors/image_transformations.py](preprocessors/image_transformations.py)
- [preprocessors/image_transformations_test.py](preprocessors/image_transformations_test.py)

</details>



## Purpose and Scope

This document covers the image preprocessing system in Tensor2Robot, which provides comprehensive image transformation, augmentation, and distortion capabilities for vision-based robotics models. The system handles RGB images, depth images, and image sequences with configurable cropping, photometric distortions, and data augmentation strategies.

For information about the broader data pipeline integration, see [Data Pipeline](#3). For vision models and layers that consume these preprocessed images, see [Vision & Perception](#7).

## Core Image Transformation Functions

The image preprocessing system centers around three main transformation categories: cropping, photometric distortions, and specialized operations for depth images.

```mermaid
graph TD
    Input["Raw Images<br/>[batch, h, w, c]"]
    
    subgraph "Cropping Operations"
        RandomCrop["RandomCropImages<br/>Random location crop"]
        CenterCrop["CenterCropImages<br/>Center crop"]
        CustomCrop["CustomCropImages<br/>Custom location crop"]
    end
    
    subgraph "Photometric Distortions"
        PhotoDist["ApplyPhotometricImageDistortions<br/>Brightness, saturation, hue, contrast, noise"]
        PhotoDistParallel["ApplyPhotometricImageDistortionsParallel<br/>Parallel processing version"]
        PhotoDistCheap["ApplyPhotometricImageDistortionsCheap<br/>Gamma correction only"]
    end
    
    subgraph "Geometric Transformations"
        RandomFlips["ApplyRandomFlips<br/>X-axis and Y-axis flips"]
    end
    
    subgraph "Depth Processing"
        DepthDist["ApplyDepthImageDistortions<br/>Depth-specific augmentation"]
    end
    
    Input --> RandomCrop
    Input --> CenterCrop
    Input --> CustomCrop
    
    RandomCrop --> PhotoDist
    CenterCrop --> PhotoDist
    CustomCrop --> PhotoDist
    
    PhotoDist --> RandomFlips
    PhotoDistParallel --> RandomFlips
    PhotoDistCheap --> RandomFlips
    
    Input --> DepthDist
    
    style Input fill:#f9f9f9
    style PhotoDist fill:#e8f4f8
    style RandomCrop fill:#fff2cc
    style DepthDist fill:#f0f8ff
```

**Sources:** [preprocessors/image_transformations.py:25-460]()

### Cropping Operations

The system provides three cropping strategies implemented in `image_transformations.py`:

| Function | Purpose | Use Case |
|----------|---------|----------|
| `RandomCropImages` | Random location crop | Training data augmentation |
| `CenterCropImages` | Center crop | Evaluation/inference |
| `CustomCropImages` | Custom location crop | Attention-based cropping |

All cropping functions accept a list of images and ensure consistent cropping across the batch. The functions validate input shapes and handle edge cases like crops extending beyond image boundaries.

**Sources:** [preprocessors/image_transformations.py:25-173]()

### Photometric Distortions

The system offers three implementations of photometric distortions with different performance characteristics:

```mermaid
graph LR
    subgraph "Distortion Parameters"
        Brightness["random_brightness<br/>max_delta_brightness"]
        Saturation["random_saturation<br/>lower/upper_saturation"]
        Hue["random_hue<br/>max_delta_hue"]
        Contrast["random_contrast<br/>lower/upper_contrast"]
        Noise["random_noise_level<br/>random_noise_apply_probability"]
    end
    
    subgraph "Implementation Variants"
        Standard["ApplyPhotometricImageDistortions<br/>Sequential processing"]
        Parallel["ApplyPhotometricImageDistortionsParallel<br/>tf.map_fn parallel"]
        Cheap["ApplyPhotometricImageDistortionsCheap<br/>Gamma correction only"]
    end
    
    Brightness --> Standard
    Saturation --> Standard
    Hue --> Standard
    Contrast --> Standard
    Noise --> Standard
    
    Brightness --> Parallel
    Saturation --> Parallel
    Hue --> Parallel
    Contrast --> Parallel
    Noise --> Parallel
    
    Standard --> Output["Distorted Images<br/>Clipped to [0.0, 1.0]"]
    Parallel --> Output
    Cheap --> Output
    
    style Standard fill:#e8f4f8
    style Parallel fill:#fff2cc
    style Cheap fill:#f0f8ff
```

**Sources:** [preprocessors/image_transformations.py:175-385]()

## Distortion and Augmentation Pipeline

The `distortion.py` module provides higher-level orchestration of image preprocessing operations, integrating cropping, resizing, and distortion based on training mode.

```mermaid
graph TB
    Input["Input Images<br/>4D or 5D tensor"]
    
    subgraph "Mode Detection"
        TrainMode["mode == TRAIN"]
        EvalMode["mode == EVAL/PREDICT"]
    end
    
    subgraph "Preprocessing Pipeline"
        Convert["convert_image_dtype<br/>to tf.float32"]
        Sequence["Handle sequence dimension<br/>flatten if 5D"]
        Crop["crop_image<br/>Random or center crop"]
        Resize["resize_images<br/>to target_size"]
        Distort["image_distortion_fn<br/>Apply augmentations"]
        Reshape["Reshape back<br/>if sequence"]
    end
    
    subgraph "Training Augmentations"
        TrainCrop["RandomCropImages"]
        TrainDistort["ApplyPhotometricImageDistortions"]
        TrainFlips["ApplyRandomFlips"]
    end
    
    subgraph "Evaluation Processing"
        EvalCrop["CenterCropImages"]
        EvalDistort["No distortion"]
    end
    
    Input --> Convert
    Convert --> Sequence
    Sequence --> Crop
    Crop --> Resize
    Resize --> Distort
    Distort --> Reshape
    
    TrainMode --> TrainCrop
    TrainMode --> TrainDistort
    TrainMode --> TrainFlips
    
    EvalMode --> EvalCrop
    EvalMode --> EvalDistort
    
    TrainCrop --> Crop
    EvalCrop --> Crop
    
    TrainDistort --> Distort
    EvalDistort --> Distort
    
    style Input fill:#f9f9f9
    style TrainMode fill:#fff2cc
    style EvalMode fill:#e8f4f8
    style Distort fill:#f0f8ff
```

**Sources:** [preprocessors/distortion.py:56-142]()

### Main Preprocessing Function

The `preprocess_image` function serves as the primary entry point for image preprocessing:

```python
def preprocess_image(image, mode, is_sequence, input_size, target_size, 
                    crop_size=None, image_distortion_fn=maybe_distort_image_batch)
```

This function handles:
- **Sequence processing**: Flattens 5D tensors to 4D for processing
- **Data type conversion**: Converts to `tf.float32` for distortion operations
- **Conditional processing**: Applies different strategies based on training mode
- **Size management**: Handles input, crop, and target sizes independently

**Sources:** [preprocessors/distortion.py:56-108]()

## Integration with Training Pipeline

The preprocessing system integrates with the broader T2R training pipeline through mode-aware processing and configurable distortion functions.

```mermaid
graph LR
    subgraph "Training Pipeline"
        InputGen["Input Generators<br/>Load raw images"]
        Preprocessor["Preprocessors<br/>Apply transformations"]
        Model["T2R Models<br/>Vision processing"]
    end
    
    subgraph "Mode-Aware Processing"
        TrainMode["tf.estimator.ModeKeys.TRAIN"]
        EvalMode["tf.estimator.ModeKeys.EVAL"]
        PredictMode["tf.estimator.ModeKeys.PREDICT"]
    end
    
    subgraph "Distortion Functions"
        MaybeDistort["maybe_distort_image_batch"]
        MaybeDistortFlip["maybe_distort_and_flip_image_batch"]
        CustomDistort["Custom distortion_fn"]
    end
    
    InputGen --> Preprocessor
    Preprocessor --> Model
    
    TrainMode --> MaybeDistort
    TrainMode --> MaybeDistortFlip
    EvalMode --> MaybeDistort
    PredictMode --> MaybeDistort
    
    MaybeDistort --> Preprocessor
    MaybeDistortFlip --> Preprocessor
    CustomDistort --> Preprocessor
    
    style InputGen fill:#f9f9f9
    style Preprocessor fill:#e8f4f8
    style TrainMode fill:#fff2cc
```

**Sources:** [preprocessors/distortion.py:23-54]()

## Depth Image Processing

The system provides specialized processing for depth images with noise injection and scaling augmentation:

```mermaid
graph TB
    DepthInput["Depth Images<br/>[batch, h, w, 1]"]
    
    subgraph "Depth Distortions"
        GaussianNoise["Gaussian Noise<br/>random_noise_level"]
        ScalingNoise["Scaling Noise<br/>Gamma distribution"]
        NoiseProb["Apply Probability<br/>random_noise_apply_probability"]
    end
    
    subgraph "Depth Clipping"
        MinDepth["min_depth_allowed<br/>default: 0.25"]
        MaxDepth["max_depth_allowed<br/>default: 2.5"]
        Clip["tf.clip_by_value"]
    end
    
    DepthInput --> GaussianNoise
    GaussianNoise --> ScalingNoise
    ScalingNoise --> NoiseProb
    NoiseProb --> Clip
    
    MinDepth --> Clip
    MaxDepth --> Clip
    
    Clip --> DepthOutput["Processed Depth Images<br/>Clipped to valid range"]
    
    style DepthInput fill:#f9f9f9
    style ScalingNoise fill:#e8f4f8
    style Clip fill:#fff2cc
```

The `ApplyDepthImageDistortions` function applies domain-specific augmentations for depth data:
- **Additive noise**: Gaussian noise with configurable standard deviation
- **Scaling noise**: Gamma distribution scaling to simulate sensor variations
- **Probabilistic application**: Controlled augmentation intensity
- **Valid range clipping**: Ensures depth values remain physically meaningful

**Sources:** [preprocessors/image_transformations.py:402-459]()

## Usage Patterns and Configuration

The image preprocessing system is designed for flexibility through gin configuration and customizable distortion functions:

| Pattern | Implementation | Use Case |
|---------|----------------|----------|
| **Training Augmentation** | `maybe_distort_and_flip_image_batch` | Standard training pipeline |
| **Evaluation Processing** | `preprocess_image` with `EVAL` mode | Consistent evaluation |
| **Custom Distortions** | `custom_distortion_fn` parameter | Domain-specific augmentation |
| **Sequence Processing** | `is_sequence=True` | Video/temporal data |

### Gin Configuration

The system leverages gin configuration for runtime customization:

```python
@gin.configurable
def ApplyPhotometricImageDistortions(...)

@gin.configurable  
def ApplyPhotometricImageDistortionsParallel(...)

@gin.configurable
def ApplyDepthImageDistortions(...)
```

This allows easy adjustment of distortion parameters without code changes.

**Sources:** [preprocessors/image_transformations.py:175-189](), [preprocessors/image_transformations.py:267-282](), [preprocessors/image_transformations.py:402-410]()

---

# Page: Training & Evaluation

# Training & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run_collect_eval.py](bin/run_collect_eval.py)
- [bin/run_t2r_trainer.py](bin/run_t2r_trainer.py)
- [export_generators/abstract_export_generator_test.py](export_generators/abstract_export_generator_test.py)
- [hooks/gin_config_hook_builder.py](hooks/gin_config_hook_builder.py)
- [hooks/golden_values_hook_builder.py](hooks/golden_values_hook_builder.py)
- [policies/policies.py](policies/policies.py)
- [preprocessors/abstract_preprocessor.py](preprocessors/abstract_preprocessor.py)
- [research/dql_grasping_lib/run_env.py](research/dql_grasping_lib/run_env.py)
- [utils/t2r_test_fixture.py](utils/t2r_test_fixture.py)
- [utils/train_eval.py](utils/train_eval.py)

</details>



This page covers the training and evaluation infrastructure in Tensor2Robot (T2R), including the core orchestration system, estimator integration, and evaluation loops. The training system coordinates between data pipelines, models, and serving infrastructure to provide a complete ML workflow.

For information about data pipeline components, see [Data Pipeline](#3). For model serving and inference details, see [Model Serving & Inference](#5). For specific training hooks and monitoring, see [Training Hooks & Monitoring](#4.3).

## Training Infrastructure Overview

The T2R training infrastructure centers around the `train_eval_model` function, which orchestrates training and evaluation using TensorFlow's Estimator API. The system supports both standard CPU/GPU training and TPU acceleration through specialized wrappers.

```mermaid
graph TB
    subgraph "Training Orchestration"
        TEM["train_eval_model()"]
        CE["create_estimator()"]
        CTE["create_tpu_estimator()"]
        
        TEM --> CE
        TEM --> CTE
    end
    
    subgraph "Input Processing"
        IGT["input_generator_train"]
        IGE["input_generator_eval"]
        PIGI["provide_input_generator_with_model_information()"]
        
        IGT --> PIGI
        IGE --> PIGI
    end
    
    subgraph "Estimator API"
        EST["tf.Estimator"]
        TPUEST["TPUEstimator"]
        TS["TrainSpec"]
        ES["EvalSpec"]
        
        CE --> EST
        CTE --> TPUEST
        EST --> TS
        EST --> ES
        TPUEST --> TS
        TPUEST --> ES
    end
    
    subgraph "Model Components"
        T2R["T2RModel"]
        TPUW["TPUT2RModelWrapper"]
        MF["model_fn"]
        
        T2R --> TPUW
        T2R --> MF
        TPUW --> MF
    end
    
    TEM --> IGT
    TEM --> IGE
    PIGI --> T2R
    MF --> EST
    MF --> TPUEST
```

**Sources**: [utils/train_eval.py:424-614](), [utils/train_eval.py:132-204]()

## Training and Evaluation Flow

The training process follows a structured pipeline that integrates data loading, model specification, and evaluation. The system can operate in training-only, evaluation-only, or combined training-and-evaluation modes.

### Core Training Loop

```mermaid
flowchart LR
    subgraph "Data Preparation"
        FP["File Patterns"] --> IG["Input Generator"]
        IG --> PIGI["provide_input_generator_with_model_information()"]
        PIGI --> DS["Dataset Input Function"]
    end
    
    subgraph "Model Setup"
        T2R["T2RModel"] --> PS["print_specification()"]
        T2R --> MF["model_fn"]
        PS --> SPEC["Feature/Label Specs"]
    end
    
    subgraph "Training Execution"
        DS --> TS["TrainSpec"]
        MF --> EST["Estimator"]
        TS --> TL["Training Loop"]
        EST --> TL
        TL --> CP["Checkpoints"]
    end
    
    subgraph "Evaluation"
        DS --> ES["EvalSpec"]
        ES --> EL["Evaluation Loop"]
        EL --> METRICS["Metrics"]
        EL --> EXP["Model Export"]
    end
    
    PIGI --> T2R
    EST --> ES
    CP --> EL
```

The `train_eval_model` function coordinates this entire flow, handling three main execution modes:

1. **Training + Evaluation**: Uses `tf.estimator.train_and_evaluate()` for concurrent training and evaluation
2. **Training Only**: Runs `estimator.train()` with specified training hooks
3. **Evaluation Only**: Runs continuous evaluation with `estimator.evaluate()` or one-time evaluation

**Sources**: [utils/train_eval.py:424-614](), [utils/train_eval.py:97-128]()

### Specification Validation

Before training begins, the system validates model specifications to ensure compatibility between input generators and models:

```mermaid
graph TB
    subgraph "Specification Flow"
        T2R["T2RModel"] --> PP["Preprocessor"]
        PP --> IFS["get_in_feature_specification()"]
        PP --> ILS["get_in_label_specification()"]
        PP --> OFS["get_out_feature_specification()"]
        PP --> OLS["get_out_label_specification()"]
        
        T2R --> MFS["get_feature_specification()"]
        T2R --> MLS["get_label_specification()"]
    end
    
    subgraph "Validation"
        PS["print_specification()"] --> LOG["Specification Logging"]
        IFS --> PS
        ILS --> PS
        OFS --> PS
        OLS --> PS
        MFS --> PS
        MLS --> PS
    end
    
    subgraph "Input Generator Setup"
        IG["Input Generator"] --> SSFM["set_specification_from_model()"]
        SSFM --> IFS
        SSFM --> ILS
    end
```

The `print_specification` function logs detailed specification information for debugging and validation purposes.

**Sources**: [utils/train_eval.py:73-95](), [utils/train_eval.py:97-128]()

## Estimator Integration

T2R provides unified interfaces for both standard TensorFlow Estimators and TPU Estimators, allowing seamless switching between CPU/GPU and TPU hardware.

### Estimator Creation

```mermaid
graph LR
    subgraph "Estimator Selection"
        IDT["is_device_tpu"] --> CE["create_estimator()"]
        IDT --> CTE["create_tpu_estimator()"]
    end
    
    subgraph "Standard Estimator"
        CE --> EST["tf.Estimator"]
        EST --> RC["get_run_config()"]
        EST --> MF1["model_fn"]
    end
    
    subgraph "TPU Estimator"
        CTE --> TPUEST["TPUEstimator"]
        TPUEST --> TRC["get_tpu_run_config()"]
        TPUEST --> MF2["model_fn"]
        TPUEST --> BS["Batch Size Config"]
    end
    
    subgraph "Shared Configuration"
        MD["model_dir"] --> EST
        MD --> TPUEST
        PARAMS["params"] --> EST
        PARAMS --> TPUEST
    end
```

The system automatically selects the appropriate estimator based on the model's `is_device_tpu` property and provides consistent configuration interfaces.

**Sources**: [utils/train_eval.py:177-204](), [utils/train_eval.py:132-175]()

### TPU Optimization

When using TPU hardware, T2R applies the `TPUT2RModelWrapper` to optimize model execution:

```mermaid
graph TB
    subgraph "TPU Wrapper Application"
        TEM["train_eval_model()"] --> UTW["use_tpu_tf_wrapper"]
        UTW --> TPUW["TPUT2RModelWrapper"]
        T2R["Original T2RModel"] --> TPUW
        TPUW --> OPT["Optimized Model"]
    end
    
    subgraph "TPU Optimizations"
        OPT --> BF16["bfloat16 Conversion"]
        OPT --> BATCH["Batch Optimization"]
        OPT --> COMP["Computation Optimization"]
    end
```

**Sources**: [utils/train_eval.py:477-481]()

## Data Pipeline Integration

The training system integrates closely with T2R's data pipeline through input generators, which provide standardized interfaces for data loading and preprocessing.

### Input Generator Configuration

```mermaid
flowchart TB
    subgraph "Input Generator Setup"
        IG["Input Generator"] --> PIGI["provide_input_generator_with_model_information()"]
        T2R["T2RModel"] --> PIGI
        MODE["Training Mode"] --> PIGI
        
        PIGI --> SSFM["set_specification_from_model()"]
        SSFM --> IG
    end
    
    subgraph "Dataset Creation"
        IG --> CDIF["create_dataset_input_fn()"]
        CDIF --> DATASET["tf.data.Dataset"]
        DATASET --> BATCH["Batched Data"]
    end
    
    subgraph "Mode-Specific Processing"
        TRAIN["ModeKeys.TRAIN"] --> BATCH
        EVAL["ModeKeys.EVAL"] --> BATCH
        PREDICT["ModeKeys.PREDICT"] --> BATCH
    end
```

The `provide_input_generator_with_model_information` function ensures that input generators receive the correct feature and label specifications from the model.

**Sources**: [utils/train_eval.py:97-128](), [utils/train_eval.py:488-502]()

## Model Export and Serving

During evaluation, T2R automatically exports models in multiple formats for serving and inference. The export system creates both best-performing and latest checkpoint exports.

### Export Generation

```mermaid
graph TB
    subgraph "Exporter Creation"
        CDE["create_default_exporters()"] --> EG["Export Generator"]
        EG --> NPY["Numpy Exporters"]
        EG --> TFE["TFExample Exporters"]
        EG --> SERVO["Servo Exporter"]
    end
    
    subgraph "Export Types"
        NPY --> BE1["BestExporter (numpy)"]
        NPY --> LE1["LatestExporter (numpy)"]
        TFE --> BE2["BestExporter (tf_example)"]
        TFE --> LE2["LatestExporter (tf_example)"]
        SERVO --> LE3["LatestExporter (servo)"]
    end
    
    subgraph "Comparison Functions"
        CDE --> VRS["create_valid_result_smaller()"]
        CDE --> VRL["create_valid_result_larger()"]
        VRS --> CF["compare_fn"]
        VRL --> CF
    end
    
    subgraph "Assets"
        T2R["T2RModel"] --> SPECS["Feature/Label Specs"]
        SPECS --> T2RA["T2RAssets"]
        T2RA --> ASSETS["assets_extra"]
        ASSETS --> BE1
        ASSETS --> LE1
        ASSETS --> BE2
        ASSETS --> LE2
    end
```

The export system supports multiple serving formats and includes T2R-specific assets for model specification information.

**Sources**: [utils/train_eval.py:295-387](), [utils/train_eval.py:206-293]()

## Hook System

T2R provides a flexible hook system for customizing training behavior through `HookBuilder` classes that create training and evaluation hooks.

### Hook Builder Integration

```mermaid
graph LR
    subgraph "Hook Configuration"
        THB["train_hook_builders"] --> BH["_build_hooks()"]
        CTHB["chief_train_hook_builders"] --> BH
        EHB["eval_hook_builders"] --> BH
    end
    
    subgraph "Hook Creation"
        BH --> CH["create_hooks()"]
        CH --> HOOKS["Training Hooks"]
        T2R["T2RModel"] --> CH
        EST["Estimator"] --> CH
    end
    
    subgraph "Hook Application"
        HOOKS --> TS["TrainSpec"]
        HOOKS --> ES["EvalSpec"]
        TS --> TL["Training Loop"]
        ES --> EL["Evaluation Loop"]
    end
```

The hook system allows for customization of training behavior, including logging, monitoring, and model export operations.

**Sources**: [utils/train_eval.py:515-533](), [utils/train_eval.py:540-555]()

## Testing and Validation

T2R provides comprehensive testing infrastructure through the `T2RModelFixture` class and related testing utilities.

### Test Fixture Architecture

```mermaid
graph TB
    subgraph "Test Fixture"
        TMF["T2RModelFixture"] --> RT["random_train()"]
        TMF --> RTM["random_train_model()"]
        TMF --> RCT["recordio_train()"]
        TMF --> RP["random_predict()"]
    end
    
    subgraph "Test Execution"
        RT --> DRIG["DefaultRandomInputGenerator"]
        RCT --> DRIG2["DefaultRecordInputGenerator"]
        DRIG --> TEM["train_eval_model()"]
        DRIG2 --> TEM
    end
    
    subgraph "Validation"
        TEM --> AOF["assert_output_files()"]
        TEM --> GV["Golden Values"]
        GV --> GVH["GoldenValuesHook"]
        GVH --> TCHGP["train_and_check_golden_predictions()"]
    end
```

The testing system provides utilities for deterministic testing of model training and prediction behavior.

**Sources**: [utils/t2r_test_fixture.py:42-197](), [hooks/golden_values_hook_builder.py:70-80]()

## Command Line Tools

T2R provides command-line entry points for training and evaluation operations.

### Training Entry Point

The main training binary uses Gin configuration for flexible parameter management:

```mermaid
graph LR
    subgraph "Command Line"
        CLI["run_t2r_trainer.py"] --> GIN["Gin Config Parsing"]
        GIN --> FLAGS["gin_configs, gin_bindings"]
    end
    
    subgraph "Configuration"
        FLAGS --> GPC["gin.parse_config_files_and_bindings()"]
        GPC --> TEM["train_eval_model()"]
    end
    
    subgraph "Execution"
        TEM --> EST["Estimator Training"]
        EST --> LOGS["Training Logs"]
        EST --> CKPT["Checkpoints"]
        EST --> EXP["Model Export"]
    end
```

**Sources**: [bin/run_t2r_trainer.py:28-36]()

### Evaluation and Data Collection

For reinforcement learning experiments, T2R provides specialized evaluation tools:

```mermaid
graph TB
    subgraph "Collection/Evaluation"
        RCE["run_collect_eval.py"] --> CEL["collect_eval_loop()"]
        CEL --> POL["Policy Evaluation"]
        POL --> ENV["Environment Interaction"]
    end
    
    subgraph "Environment Support"
        ENV --> GYM["Gym Environments"]
        ENV --> TFA["TF-Agents Environments"]
        GYM --> RE["run_env()"]
        TFA --> RTE["run_tfagents_env()"]
    end
```

This system supports both Gym and TF-Agents environments for policy evaluation and data collection.

**Sources**: [bin/run_collect_eval.py:40-47](), [research/dql_grasping_lib/run_env.py:76-130]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/gin_config_hook_builder.py](hooks/gin_config_hook_builder.py)
- [hooks/golden_values_hook_builder.py](hooks/golden_values_hook_builder.py)
- [utils/t2r_test_fixture.py](utils/t2r_test_fixture.py)
- [utils/train_eval.py](utils/train_eval.py)

</details>



This page documents the core training infrastructure in Tensor2Robot, specifically the `train_eval_model` system and its integration with TensorFlow's Estimator API. This infrastructure orchestrates the complete training and evaluation lifecycle for T2R models.

For information about training hooks and monitoring, see [Training Hooks & Monitoring](#4.3). For details on optimizers and learning rate schedules, see [Optimizers & Learning Rates](#4.2). For testing utilities, see [Testing Infrastructure](#4.4).

## Core Training Orchestration

The training infrastructure centers around the `train_eval_model` function in [utils/train_eval.py:424-614](), which provides a unified interface for training, evaluation, and model export. This function handles both CPU/GPU training via `tf.estimator.Estimator` and TPU training via `contrib_tpu.TPUEstimator`.

### Training Flow Architecture

```mermaid
graph TB
    TEM["train_eval_model()"] --> PIG["provide_input_generator_with_model_information()"]
    TEM --> CE["create_estimator() / create_tpu_estimator()"]
    TEM --> BH["_build_hooks()"]
    
    PIG --> TSIG["input_generator_train.set_specification_from_model()"]
    PIG --> ESIG["input_generator_eval.set_specification_from_model()"]
    
    CE --> EST["tf_estimator.Estimator"]
    CE --> TPUEST["contrib_tpu.TPUEstimator"]
    
    BH --> TH["train_hooks"]
    BH --> EH["eval_hooks"]
    BH --> CTH["chief_train_hooks"]
    
    EST --> TS["tf_estimator.TrainSpec"]
    EST --> ES["tf_estimator.EvalSpec"]
    TPUEST --> TS
    TPUEST --> ES
    
    TS --> TEE["tf_estimator.train_and_evaluate()"]
    ES --> TEE
    
    ES --> EXP["create_exporters_fn()"]
    EXP --> BE["tf_estimator.BestExporter"]
    EXP --> LE["tf_estimator.LatestExporter"]
```

**Sources:** [utils/train_eval.py:424-614]()

### Input Generator Integration

The training infrastructure integrates with the input generation system through the `provide_input_generator_with_model_information` function, which prepares input generators with model specifications:

```mermaid
graph LR
    IG["AbstractInputGenerator"] --> PIGMI["provide_input_generator_with_model_information()"]
    T2RM["T2RModel"] --> PIGMI
    MODE["ModeKeys.TRAIN/EVAL"] --> PIGMI
    
    PIGMI --> SSFM["input_generator.set_specification_from_model()"]
    SSFM --> FS["feature_specification"]
    SSFM --> LS["label_specification"]
    SSFM --> PF["preprocess_fn"]
    
    FS --> CDIN["create_dataset_input_fn()"]
    LS --> CDIN
    PF --> CDIN
    
    CDIN --> ESTIF["estimator.input_fn"]
```

**Sources:** [utils/train_eval.py:97-128]()

## Estimator Creation and Configuration

The training infrastructure supports both standard TensorFlow Estimator and TPU Estimator through factory functions that provide a consistent interface:

### Estimator Factory Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `create_estimator` | Creates `tf_estimator.Estimator` for CPU/GPU training | `t2r_model`, `model_dir`, `params` |
| `create_tpu_estimator` | Creates `contrib_tpu.TPUEstimator` for TPU training | `t2r_model`, `model_dir`, `train_batch_size`, `eval_batch_size`, `use_tpu_hardware` |

Both functions extract the necessary configuration from the T2R model:

```mermaid
graph TB
    T2RM["t2r_model"] --> MF["model_fn"]
    T2RM --> RC["get_run_config()"]
    T2RM --> TRC["get_tpu_run_config()"]
    T2RM --> IDT["is_device_tpu"]
    
    MF --> EST["tf_estimator.Estimator"]
    MF --> TPUEST["contrib_tpu.TPUEstimator"]
    
    RC --> EST
    TRC --> TPUEST
    IDT --> TPUEST
    
    EST --> ESTOUT["Standard Estimator"]
    TPUEST --> TPUOUT["TPU Estimator"]
```

**Sources:** [utils/train_eval.py:178-204](), [utils/train_eval.py:132-174]()

## Training and Evaluation Modes

The `train_eval_model` function supports three execution modes based on the provided input generators:

### Execution Mode Logic

```mermaid
graph TD
    START["train_eval_model()"] --> CHECK{"Input Generators?"}
    
    CHECK -->|"train + eval"| BOTH["Both generators provided"]
    CHECK -->|"train only"| TRAIN["train_generator only"]
    CHECK -->|"eval only"| EVAL["eval_generator only"]
    
    BOTH --> TAE["tf_estimator.train_and_evaluate()"]
    TRAIN --> ESTTRAIN["estimator.train()"]
    EVAL --> CONTEVAL{"use_continuous_eval?"}
    
    CONTEVAL -->|"True"| CKITER["contrib_training.checkpoints_iterator()"]
    CONTEVAL -->|"False"| ESTEVAL["estimator.evaluate()"]
    
    CKITER --> BACKUP["create_backup_checkpoint_for_eval()"]
    BACKUP --> EVALLOOP["Continuous evaluation loop"]
    EVALLOOP --> EXPORT["Export models via exporters"]
```

**Sources:** [utils/train_eval.py:569-614]()

### Continuous Evaluation Implementation

For evaluation-only mode, the infrastructure supports continuous evaluation that monitors for new checkpoints:

```mermaid
graph LR
    CKITER["checkpoints_iterator()"] --> BACKUP["create_backup_checkpoint_for_eval()"]
    BACKUP --> VALIDCK["Validate checkpoint files"]
    VALIDCK --> COPY["Copy checkpoint files"]
    COPY --> EVALCK["estimator.evaluate()"]
    EVALCK --> EXPCK["Export via exporters"]
    EXPCK --> WAIT["Wait for next checkpoint"]
    WAIT --> CKITER
```

The backup checkpoint mechanism prevents evaluation failures due to checkpoint garbage collection during long-running evaluations.

**Sources:** [utils/train_eval.py:587-614](), [utils/train_eval.py:617-684]()

## Model Export Integration

The training infrastructure integrates with the model export system through the `create_default_exporters` function, which creates multiple export formats:

### Export Types and Configuration

| Exporter Type | Purpose | Serving Input Format |
|---------------|---------|---------------------|
| `best_exporter_numpy` | Best model (numpy input) | numpy arrays |
| `latest_exporter_numpy` | Latest model (numpy input) | numpy arrays |
| `best_exporter_tf_example` | Best model (TFExample input) | TFExample protos |
| `latest_exporter_tf_example` | Latest model (TFExample input) | TFExample protos |
| `Servo` | TFX integration | numpy arrays |

```mermaid
graph TB
    CDF["create_default_exporters()"] --> EG["export_generator"]
    CDF --> CF["compare_fn"]
    
    EG --> SIRN["create_serving_input_receiver_numpy_fn()"]
    EG --> SIRTE["create_serving_input_receiver_tf_example_fn()"]
    
    CF --> CVRS["create_valid_result_smaller()"]
    CF --> CVRL["create_valid_result_larger()"]
    
    SIRN --> BE_N["BestExporter (numpy)"]
    SIRN --> LE_N["LatestExporter (numpy)"]
    SIRN --> SERVO["Servo exporter"]
    
    SIRTE --> BE_TE["BestExporter (tf_example)"]
    SIRTE --> LE_TE["LatestExporter (tf_example)"]
    
    BE_N --> ASSETS["T2R Assets (specs)"]
    LE_N --> ASSETS
    BE_TE --> ASSETS
    LE_TE --> ASSETS
```

**Sources:** [utils/train_eval.py:296-386]()

## Hook Integration

The training infrastructure integrates with the hook system to provide extensible training and evaluation monitoring:

### Hook Builder Architecture

```mermaid
graph TB
    TEM["train_eval_model()"] --> BH["_build_hooks()"]
    
    BH --> THB["train_hook_builders"]
    BH --> CTHB["chief_train_hook_builders"]
    BH --> EHB["eval_hook_builders"]
    
    THB --> CH["builder.create_hooks()"]
    CTHB --> CH
    EHB --> CH
    
    CH --> HOOKS["List of SessionRunHook"]
    
    HOOKS --> TS["TrainSpec.hooks"]
    HOOKS --> ES["EvalSpec.hooks"]
    
    TS --> EXEC["Training execution"]
    ES --> EXEC
```

**Sources:** [utils/train_eval.py:516-522]()

## Testing Infrastructure Support

The training infrastructure includes comprehensive testing support through the `T2RModelFixture` class, which provides utilities for testing T2R models:

### Test Fixture Capabilities

```mermaid
graph TD
    TMF["T2RModelFixture"] --> RT["random_train()"]
    TMF --> RTM["random_train_model()"]
    TMF --> RCT["recordio_train()"]
    TMF --> RP["random_predict()"]
    TMF --> TCHGP["train_and_check_golden_predictions()"]
    
    RT --> DIG["DefaultRandomInputGenerator"]
    RTM --> DIG
    RCT --> DRIG["DefaultRecordInputGenerator"]
    RP --> DIG
    
    DIG --> TEV["train_eval.train_eval_model()"]
    DRIG --> TEV
    
    TEV --> MOCK["Mock TPU system"]
    TEV --> ASSERT["Assert output files"]
    
    TCHGP --> GOLDEN["Golden value validation"]
    GOLDEN --> NUMPY["numpy array comparison"]
```

**Sources:** [utils/t2r_test_fixture.py:42-197]()

The test fixture handles TPU mocking, output file validation, and golden value comparison for regression testing, providing a complete testing framework for T2R models.

**Sources:** [utils/t2r_test_fixture.py:1-197](), [hooks/golden_values_hook_builder.py:1-80]()

---

# Page: Optimizers & Learning Rates

# Optimizers & Learning Rates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/async_export_hook_builder_test.py](hooks/async_export_hook_builder_test.py)
- [hooks/async_export_hook_builder_tpu_test.py](hooks/async_export_hook_builder_tpu_test.py)
- [hooks/checkpoint_hooks.py](hooks/checkpoint_hooks.py)
- [models/optimizers.py](models/optimizers.py)
- [research/dql_grasping_lib/tf_modules.py](research/dql_grasping_lib/tf_modules.py)

</details>



This document covers the optimizer creation system and learning rate scheduling utilities in Tensor2Robot. The framework provides a flexible, gin-configurable system for creating optimizers with various learning rate schedules. All optimizer and learning rate functions are designed to work seamlessly with the T2R training infrastructure.

For information about the broader training infrastructure that uses these optimizers, see [Training Infrastructure](#4.1). For details on training hooks and monitoring, see [Training Hooks & Monitoring](#4.3).

## Learning Rate Schedules

T2R provides configurable learning rate schedule functions that can be composed with optimizer creation functions. These functions generate learning rate tensors that change dynamically during training.

### Available Learning Rate Schedules

| Schedule Type | Function | Description |
|---------------|----------|-------------|
| Constant | `create_constant_learning_rate` | Fixed learning rate throughout training |
| Exponential Decay | `create_exp_decaying_learning_rate` | Exponentially decaying learning rate |

#### Constant Learning Rate

The `create_constant_learning_rate` function provides a simple constant learning rate schedule:

```python
@gin.configurable
def create_constant_learning_rate(initial_learning_rate = 0.0001):
```

#### Exponential Decay Learning Rate

The `create_exp_decaying_learning_rate` function implements exponential decay based on `tf.exponential_decay`:

```python
@gin.configurable
def create_exp_decaying_learning_rate(initial_learning_rate = 0.0001,
                                      decay_steps = 10000,
                                      decay_rate = 0.9,
                                      staircase = True):
```

This creates a learning rate that decays according to:
```
decayed_learning_rate = initial_learning_rate * decay_rate^(global_step / decay_steps)
```

**Sources:** [models/optimizers.py:27-58]()

## Optimizer Factory Pattern

T2R uses a factory pattern for optimizer creation, where configuration functions return `create_optimizer_fn` functions rather than optimizers directly. This pattern enables late binding of optimizer creation with the training infrastructure.

### Optimizer Factory Architecture

```mermaid
graph TD
    subgraph "Configuration Layer"
        CLR["create_constant_learning_rate()"]
        EDLR["create_exp_decaying_learning_rate()"]
    end
    
    subgraph "Optimizer Factories"
        CAO["create_adam_optimizer()"]
        CGD["create_gradient_descent_optimizer()"]
        CMO["create_momentum_optimizer()"]
        CMA["create_moving_average_optimizer()"]
    end
    
    subgraph "Runtime Creation"
        COF["create_optimizer_fn(use_summaries)"]
        OPT["TensorFlow Optimizer"]
        SUM["Learning Rate Summaries"]
    end
    
    CLR --> CAO
    EDLR --> CAO
    CLR --> CGD
    EDLR --> CGD
    CLR --> CMO
    EDLR --> CMO
    
    CAO --> COF
    CGD --> COF
    CMO --> COF
    CMA --> COF
    
    COF --> OPT
    COF --> SUM
    
    style CAO fill:#f9f9f9
    style COF fill:#e8f4f8
    style OPT fill:#d4edda
```

**Sources:** [models/optimizers.py:68-146]()

### Available Optimizer Factories

| Optimizer Type | Factory Function | Base TensorFlow Optimizer |
|----------------|------------------|---------------------------|
| Adam | `create_adam_optimizer` | `tf.train.AdamOptimizer` |
| Gradient Descent | `create_gradient_descent_optimizer` | `tf.train.GradientDescentOptimizer` |
| Momentum | `create_momentum_optimizer` | `tf.train.MomentumOptimizer` |
| Moving Average | `create_moving_average_optimizer` | `contrib_opt.MovingAverageOptimizer` |

#### Adam Optimizer Factory

```python
@gin.configurable
def create_adam_optimizer(
    learning_rate_fn = create_constant_learning_rate):
  def create_optimizer_fn(use_summaries):
    learning_rate = learning_rate_fn()
    if use_summaries:
      tf.summary.scalar('learning_rate', learning_rate)
    return tf.train.AdamOptimizer(learning_rate=learning_rate)
  return create_optimizer_fn
```

#### Momentum Optimizer Factory

```python
@gin.configurable
def create_momentum_optimizer(
    learning_rate_fn = create_constant_learning_rate,
    momentum=0.9):
  def create_optimizer_fn(use_summaries):
    learning_rate = learning_rate_fn()
    if use_summaries:
      tf.summary.scalar('learning_rate', learning_rate)
    return tf.train.MomentumOptimizer(learning_rate=learning_rate,
                                      momentum=momentum)
  return create_optimizer_fn
```

**Sources:** [models/optimizers.py:68-129]()

## Integration with Training Pipeline

The optimizer factories integrate with the T2R training infrastructure through the `create_optimizer_fn` pattern. This function is called by the training system with a `use_summaries` parameter that controls whether learning rate summaries are logged.

### Training Integration Flow

```mermaid
flowchart LR
    subgraph "Gin Configuration"
        GIN["Gin Config Files"]
    end
    
    subgraph "Model Definition"
        T2R["AbstractT2RModel"]
        MOF["model_optimizer_fn"]
    end
    
    subgraph "Optimizer Creation"
        OF["Optimizer Factory"]
        COF["create_optimizer_fn"]
        LRF["learning_rate_fn"]
    end
    
    subgraph "Training Infrastructure"
        TE["train_eval_model"]
        EST["tf.Estimator"]
        TS["Training Step"]
    end
    
    GIN --> OF
    T2R --> MOF
    OF --> COF
    LRF --> COF
    MOF --> COF
    COF --> TE
    TE --> EST
    EST --> TS
    
    style COF fill:#f0f8ff
    style TE fill:#f5f5f5
    style LRF fill:#fff5ee
```

**Sources:** [models/optimizers.py:62-79](), [hooks/async_export_hook_builder_test.py:52-57]()

## Moving Average Optimization

T2R provides support for moving average optimization through the `create_moving_average_optimizer` function, which wraps a base optimizer with exponential moving average tracking of model parameters.

```python
@gin.configurable
def create_moving_average_optimizer(optimizer,
                                    average_decay = 0.999):
  return contrib_opt.MovingAverageOptimizer(
      optimizer, average_decay=average_decay)
```

### Swapping Saver Integration

The moving average optimizer can be paired with a swapping saver for checkpoint management:

```python
@gin.configurable(denylist=['optimizer'])
def create_swapping_saver(
    optimizer,
    keep_checkpoint_every_n_hours = 1.0,
    save_relative_paths = False,
    max_to_keep = 5):
  return optimizer.swapping_saver(
      keep_checkpoint_every_n_hours=keep_checkpoint_every_n_hours,
      save_relative_paths=save_relative_paths, max_to_keep=max_to_keep)
```

**Sources:** [models/optimizers.py:132-159]()

## Configuration Examples

The optimizer system is designed to be configured through gin files. Here are common configuration patterns:

### Basic Adam with Constant Learning Rate

```gin
# Configure constant learning rate
create_constant_learning_rate.initial_learning_rate = 0.001

# Configure Adam optimizer
create_adam_optimizer.learning_rate_fn = @create_constant_learning_rate
```

### Exponential Decay with Momentum

```gin
# Configure exponential decay
create_exp_decaying_learning_rate.initial_learning_rate = 0.01
create_exp_decaying_learning_rate.decay_steps = 5000
create_exp_decaying_learning_rate.decay_rate = 0.95

# Configure momentum optimizer
create_momentum_optimizer.learning_rate_fn = @create_exp_decaying_learning_rate
create_momentum_optimizer.momentum = 0.9
```

### Moving Average Optimization

```gin
# Configure base optimizer
create_adam_optimizer.learning_rate_fn = @create_constant_learning_rate

# Wrap with moving average
create_moving_average_optimizer.optimizer = @create_adam_optimizer
create_moving_average_optimizer.average_decay = 0.999
```

**Sources:** [models/optimizers.py:26-146](), [hooks/async_export_hook_builder_test.py:48-49]()

## Summary Integration

All optimizer factories support optional summary logging for learning rates. When `use_summaries=True` is passed to the `create_optimizer_fn`, a scalar summary named `'learning_rate'` is added to track the current learning rate value during training.

This integration enables monitoring of learning rate schedules through TensorBoard and other monitoring tools connected to the T2R training infrastructure.

**Sources:** [models/optimizers.py:63-65](), [models/optimizers.py:75-76]()

---

# Page: Training Hooks & Monitoring

# Training Hooks & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/async_export_hook_builder.py](hooks/async_export_hook_builder.py)
- [hooks/gin_config_hook_builder.py](hooks/gin_config_hook_builder.py)
- [hooks/golden_values_hook_builder.py](hooks/golden_values_hook_builder.py)
- [hooks/hook_builder.py](hooks/hook_builder.py)
- [hooks/td3.py](hooks/td3.py)
- [hooks/td3_test.py](hooks/td3_test.py)
- [utils/t2r_test_fixture.py](utils/t2r_test_fixture.py)
- [utils/train_eval.py](utils/train_eval.py)

</details>



This document covers the training hooks and monitoring system in Tensor2Robot, which provides a flexible framework for extending training and evaluation loops with custom functionality. The hook system enables model export, logging, checkpoint management, and other monitoring capabilities during training.

For information about the core training infrastructure, see [Training Infrastructure](#4.1). For model serving and export details, see [Model Serving & Inference](#5).

## Hook Builder Architecture

The T2R hook system is built around the `HookBuilder` abstract base class, which provides a standardized interface for creating TensorFlow training hooks. Hook builders are instantiated with configuration parameters and then used to create actual hooks during training.

```mermaid
graph TB
    subgraph "Hook Builder Interface"
        HB[HookBuilder<br/>Abstract Base Class]
        CHM[create_hooks<br/>Abstract Method]
        
        HB --> CHM
    end
    
    subgraph "Concrete Hook Builders"
        TD3[TD3Hooks<br/>Distributed training exports]
        AEH[AsyncExportHookBuilder<br/>CPU/TPU serving exports]
        GVH[GoldenValuesHookBuilder<br/>Unit test logging]
        GCH[GinConfigLoggerHookBuilder<br/>Config logging]
        
        TD3 --> HB
        AEH --> HB
        GVH --> HB
        GCH --> HB
    end
    
    subgraph "TensorFlow Hooks"
        SRH[tf.train.SessionRunHook<br/>TensorFlow hook interface]
        ACH[AsyncCheckpointSaverHook<br/>Checkpoint saving]
        GVHook[GoldenValuesHook<br/>Value logging]
        GCHook[GinConfigLoggerHook<br/>Config logging]
        
        TD3 --> ACH
        AEH --> ACH
        GVH --> GVHook
        GCH --> GCHook
        
        ACH --> SRH
        GVHook --> SRH
        GCHook --> SRH
    end
```

**Sources:** [hooks/hook_builder.py:27-44](), [hooks/td3.py:37-133](), [hooks/async_export_hook_builder.py:87-135](), [hooks/golden_values_hook_builder.py:71-80](), [hooks/gin_config_hook_builder.py:48-56]()

## Hook Integration in Training

The training system integrates hooks through the `train_eval_model` function, which accepts lists of hook builders for different training phases and worker types. The system builds hooks dynamically based on the provided builders and passes them to the TensorFlow estimator.

```mermaid
graph LR
    subgraph "Hook Builder Lists"
        THB[train_hook_builders<br/>List of HookBuilder]
        CTHB[chief_train_hook_builders<br/>List of HookBuilder]
        EHB[eval_hook_builders<br/>List of HookBuilder]
    end
    
    subgraph "Hook Building Process"
        BH[_build_hooks<br/>Helper function]
        CH[create_hooks<br/>Method call]
        
        THB --> BH
        CTHB --> BH
        EHB --> BH
        BH --> CH
    end
    
    subgraph "Estimator Integration"
        TS[TrainSpec<br/>hooks parameter]
        ES[EvalSpec<br/>hooks parameter]
        EST[tf.estimator.Estimator<br/>train/evaluate methods]
        
        CH --> TS
        CH --> ES
        TS --> EST
        ES --> EST
    end
    
    subgraph "Hook Execution"
        SRH[tf.train.SessionRunHook<br/>Lifecycle methods]
        begin[before_run]
        after[after_run]
        end_method[end]
        
        EST --> SRH
        SRH --> begin
        SRH --> after
        SRH --> end_method
    end
```

**Sources:** [utils/train_eval.py:435-470](), [utils/train_eval.py:516-522](), [utils/train_eval.py:524-533](), [utils/train_eval.py:535-555]()

## Built-in Hook Implementations

T2R provides several built-in hook implementations for common training and monitoring tasks:

### TD3 Hooks

The `TD3Hooks` class implements hooks for distributed training with SavedModels, specifically designed for the TD3 (Twin Delayed Deep Deterministic Policy Gradient) algorithm. It manages two export directories with lagged model versions.

| Feature | Description |
|---------|-------------|
| Export Directory | Latest model versions for serving |
| Lagged Export Directory | Delayed model versions for stability |
| Save Interval | Configurable time interval for exports |
| Version Management | Automatic cleanup of old model versions |
| Warmup Requests | Generated serving warmup requests |

```mermaid
graph TB
    subgraph "TD3Hooks Configuration"
        ED[export_dir<br/>Latest models]
        LED[lagged_export_dir<br/>Delayed models]
        SS[save_secs<br/>Export interval]
        NV[num_versions<br/>Version count]
        BSE[batch_sizes_for_export<br/>Warmup batches]
    end
    
    subgraph "Export Process"
        EF[_export_fn<br/>Export closure]
        ESM[estimator.export_saved_model<br/>SavedModel creation]
        WR[create_warmup_requests_numpy<br/>Warmup generation]
        A[assets_extra<br/>T2R assets & warmup]
        
        EF --> ESM
        EF --> WR
        ESM --> A
        WR --> A
    end
    
    subgraph "Checkpoint Management"
        ACSH[AsyncCheckpointSaverHook<br/>Checkpoint saving]
        LCL[LaggedCheckpointListener<br/>Export on checkpoint]
        
        ACSH --> LCL
        LCL --> EF
    end
```

**Sources:** [hooks/td3.py:37-133](), [hooks/td3.py:104-119](), [hooks/td3.py:121-132]()

### Async Export Hook Builder

The `AsyncExportHookBuilder` provides a more general-purpose export mechanism for CPU and TPU serving, with customizable export functions and asset management.

```mermaid
graph TB
    subgraph "AsyncExportHookBuilder"
        AEH[AsyncExportHookBuilder<br/>General export hook]
        CEF[create_export_fn<br/>Customizable export]
        EG[export_generator<br/>Serving input receiver]
    end
    
    subgraph "Default Export Function"
        DEF[default_create_export_fn<br/>Standard export logic]
        FS[get_feature_specification_for_packing<br/>Feature specs]
        LS[get_label_specification_for_packing<br/>Label specs]
        TA[T2RAssets<br/>Asset creation]
        
        DEF --> FS
        DEF --> LS
        DEF --> TA
    end
    
    subgraph "Export Execution"
        EF[_export_fn<br/>Export closure]
        ESM[export_saved_model<br/>SavedModel creation]
        AE[assets_extra<br/>T2R assets]
        
        EF --> ESM
        EF --> AE
    end
```

**Sources:** [hooks/async_export_hook_builder.py:87-135](), [hooks/async_export_hook_builder.py:42-84](), [hooks/async_export_hook_builder.py:117-134]()

### Golden Values Hook

The `GoldenValuesHookBuilder` creates hooks for logging tensor values during training, primarily used for unit testing and regression detection.

```mermaid
graph TB
    subgraph "Golden Values System"
        AGT[add_golden_tensor<br/>Tensor registration]
        COL[COLLECTION = 'golden'<br/>TensorFlow collection]
        PRE[PREFIX = 'golden_'<br/>Tensor naming]
        
        AGT --> COL
        AGT --> PRE
    end
    
    subgraph "GoldenValuesHook"
        GVH[GoldenValuesHook<br/>SessionRunHook]
        BEG[begin<br/>Initialize measurements]
        BR[before_run<br/>Fetch golden tensors]
        AR[after_run<br/>Record values]
        END[end<br/>Save to file]
        
        GVH --> BEG
        GVH --> BR
        GVH --> AR
        GVH --> END
    end
    
    subgraph "File Output"
        GVF[golden_values.npy<br/>NumPy array file]
        LD[log_directory<br/>Output location]
        
        END --> GVF
        GVF --> LD
    end
```

**Sources:** [hooks/golden_values_hook_builder.py:37-40](), [hooks/golden_values_hook_builder.py:42-68](), [hooks/golden_values_hook_builder.py:71-80]()

### Gin Config Logger Hook

The `GinConfigLoggerHookBuilder` creates hooks for logging the operative Gin configuration, useful for debugging and reproducibility.

**Sources:** [hooks/gin_config_hook_builder.py:28-56]()

## Monitoring and Logging

The hook system provides comprehensive monitoring capabilities through various mechanisms:

### Checkpoint-based Monitoring

Many hooks integrate with TensorFlow's checkpoint system to trigger actions when new checkpoints are saved:

| Hook Type | Monitoring Trigger | Action |
|-----------|-------------------|---------|
| `TD3Hooks` | Checkpoint save | Export SavedModel to multiple directories |
| `AsyncExportHookBuilder` | Checkpoint save | Export SavedModel for serving |
| `GoldenValuesHook` | Training step | Log tensor values |

### Asset Management

The hook system automatically manages additional assets alongside exported models:

```mermaid
graph TB
    subgraph "T2R Assets"
        TA[T2RAssets<br/>Protocol buffer]
        FS[feature_spec<br/>Feature specifications]
        LS[label_spec<br/>Label specifications]
        GS[global_step<br/>Training step]
        
        TA --> FS
        TA --> LS
        TA --> GS
    end
    
    subgraph "Asset Files"
        TAF[T2R_ASSETS_FILENAME<br/>Asset file]
        WRF[tf_serving_warmup_requests<br/>Warmup requests]
        AE[assets_extra<br/>Export assets]
        
        TAF --> AE
        WRF --> AE
    end
    
    subgraph "Export Integration"
        ESM[export_saved_model<br/>SavedModel export]
        SM[SavedModel<br/>Exported model]
        
        AE --> ESM
        ESM --> SM
    end
```

**Sources:** [hooks/td3.py:96-119](), [hooks/async_export_hook_builder.py:57-82](), [utils/tensorspec_utils.py]()

## Custom Hook Development

To create custom hooks, implement the `HookBuilder` interface:

### Hook Builder Implementation

1. **Inherit from `HookBuilder`**: Extend the abstract base class
2. **Implement `create_hooks`**: Return a list of `tf.train.SessionRunHook` instances
3. **Access model and estimator**: Use the provided `t2r_model` and `estimator` parameters
4. **Configure with Gin**: Use `@gin.configurable` decorator for configuration

### Hook Lifecycle Integration

Custom hooks can integrate with the TensorFlow training lifecycle:

```mermaid
graph TB
    subgraph "SessionRunHook Lifecycle"
        BEG[begin<br/>Session creation]
        ACS[after_create_session<br/>Session ready]
        BR[before_run<br/>Before each step]
        AR[after_run<br/>After each step]
        END[end<br/>Session cleanup]
        
        BEG --> ACS
        ACS --> BR
        BR --> AR
        AR --> BR
        AR --> END
    end
    
    subgraph "Hook Actions"
        INIT[Initialize state]
        FETCH[Fetch tensors]
        PROCESS[Process results]
        SAVE[Save outputs]
        CLEANUP[Cleanup resources]
        
        BEG --> INIT
        BR --> FETCH
        AR --> PROCESS
        AR --> SAVE
        END --> CLEANUP
    end
```

**Sources:** [hooks/hook_builder.py:27-44](), [hooks/golden_values_hook_builder.py:42-68](), [hooks/gin_config_hook_builder.py:28-45]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/mocks.py](utils/mocks.py)
- [utils/train_eval_test.py](utils/train_eval_test.py)
- [utils/train_eval_test_utils.py](utils/train_eval_test_utils.py)

</details>



The testing infrastructure in Tensor2Robot provides comprehensive utilities for validating model training, evaluation, and export functionality. This system includes mock implementations of core T2R components, testing utilities for gin configuration validation, and automated verification of training outputs.

For information about the core training and evaluation system being tested, see [Training Infrastructure](#4.1). For details about the model interfaces that the mock implementations emulate, see [Model Interface & Abstractions](#2.1).

## Mock System Architecture

The testing infrastructure centers around mock implementations that provide deterministic, controllable versions of core T2R components for reliable testing scenarios.

### Mock System Components

```mermaid
graph TB
    subgraph "Real T2R Interfaces"
        AIG["AbstractInputGenerator"]
        AT2RM["AbstractT2RModel"] 
        AEG["AbstractExportGenerator"]
    end
    
    subgraph "Mock Implementations"
        MIG["MockInputGenerator"]
        MT2RM["MockT2RModel"]
        MTF2T2RM["MockTF2T2RModel"]
        MEG["MockExportGenerator"]
    end
    
    subgraph "Test Data Generation"
        CND["create_numpy_data()"]
        LS["Linearly Separable Dataset"]
        SEED["Fixed Seed (1234)"]
    end
    
    subgraph "Mock Model Architecture"
        FC1["Dense Layer 32"]
        BN1["BatchNorm"]
        FC2["Dense Layer 16"] 
        BN2["BatchNorm"]
        FC3["Dense Layer 8"]
        BN3["BatchNorm"]
        OUT["Output Layer 1"]
    end
    
    AIG --> MIG
    AT2RM --> MT2RM
    AT2RM --> MTF2T2RM
    AEG --> MEG
    
    MIG --> CND
    CND --> LS
    CND --> SEED
    
    MT2RM --> FC1
    FC1 --> BN1
    BN1 --> FC2
    FC2 --> BN2
    BN2 --> FC3
    FC3 --> BN3
    BN3 --> OUT
    
    style MIG fill:#e8f5e8
    style MT2RM fill:#e8f5e8
    style MTF2T2RM fill:#e8f5e8
    style MEG fill:#e8f5e8
```

**Sources:** [utils/mocks.py:43-237](), [utils/mocks.py:33-41]()

### Mock Data Generation

The `MockInputGenerator` creates deterministic datasets for consistent testing across runs. The data generation process produces linearly separable positive and negative samples with associated binary labels.

```mermaid
flowchart LR
    subgraph "Data Generation Process"
        SEED["np.random.seed(1234)"]
        POS["Positive Data<br/>uniform(0.2, 1.0)<br/>size=(64, 3)"]
        NEG["Negative Data<br/>uniform(-1.0, -0.2)<br/>size=(64, 3)"]
        CONCAT["Concatenate Features"]
        LABELS["Binary Labels<br/>ones/zeros"]
    end
    
    subgraph "Dataset Creation"
        TFCONST["tf.constant()"]
        TFDATA["tf.data.Dataset"]
        BATCH["Batching"]
        SHUFFLE["Shuffling (train mode)"]
        REPEAT["Repeat (train mode)"]
    end
    
    SEED --> POS
    SEED --> NEG
    POS --> CONCAT
    NEG --> CONCAT
    CONCAT --> LABELS
    
    CONCAT --> TFCONST
    LABELS --> TFCONST
    TFCONST --> TFDATA
    TFDATA --> BATCH
    TFDATA --> SHUFFLE
    TFDATA --> REPEAT
    
    style SEED fill:#fff3e0
    style POS fill:#e8f5e8
    style NEG fill:#ffebee
```

**Sources:** [utils/mocks.py:53-71](), [utils/mocks.py:73-96]()

## Testing Utilities

The framework provides utilities for validating gin configurations and verifying training outputs through automated file pattern matching and content validation.

### Gin Configuration Testing

```mermaid
graph TB
    subgraph "Gin Config Testing Flow"
        GIN["gin_config_file.gin"]
        PARSE["gin.parse_config_file()"]
        BIND["gin.bind_parameter()"]
        OVERWRITES["gin_overwrites_fn()"]
        TRAIN["train_eval_model()"]
        VALIDATE["assert_output_files()"]
    end
    
    subgraph "Output Validation"
        PATTERNS["Expected File Patterns"]
        TRAIN_FILES["Training Files<br/>• operative_config-0.gin<br/>• model.ckpt-0.*<br/>• checkpoint<br/>• graph.pbtxt"]
        EVAL_FILES["Evaluation Files<br/>• eval/events.*"]
        EXISTS["File Existence Check"]
        SIZE["File Size > 0 Check"]
    end
    
    GIN --> PARSE
    PARSE --> BIND
    BIND --> OVERWRITES
    OVERWRITES --> TRAIN
    TRAIN --> VALIDATE
    
    VALIDATE --> PATTERNS
    PATTERNS --> TRAIN_FILES
    PATTERNS --> EVAL_FILES
    TRAIN_FILES --> EXISTS
    EVAL_FILES --> EXISTS
    EXISTS --> SIZE
    
    style GIN fill:#fff3e0
    style VALIDATE fill:#e8f5e8
```

**Sources:** [utils/train_eval_test_utils.py:68-147](), [utils/train_eval_test_utils.py:26-30]()

### File Pattern Validation

The testing system validates training outputs by checking for expected file patterns and ensuring non-empty file contents.

| File Pattern | Purpose | Location |
|--------------|---------|----------|
| `operative_config-0.gin` | Gin configuration snapshot | Training directory |
| `model.ckpt-0.*` | Model checkpoint files | Training directory |
| `checkpoint` | Checkpoint metadata | Training directory |
| `graph.pbtxt` | Model graph definition | Training directory |
| `eval/events.*` | Evaluation event logs | Evaluation subdirectory |

**Sources:** [utils/train_eval_test_utils.py:26-30](), [utils/train_eval_test_utils.py:33-63]()

## Test Scenarios and Validation

The testing infrastructure covers comprehensive scenarios including basic training/evaluation, checkpoint continuation, and specialized training configurations.

### Core Test Scenarios

```mermaid
graph TB
    subgraph "TrainEvalTest Scenarios"
        BASIC["test_train_eval_model()"]
        CKPT["test_init_from_checkpoint_global_step()"]
        AVG["test_init_from_checkpoint_use_avg_model_params_and_weights()"]
        FREEZE["test_freezing_some_variables()"]
    end
    
    subgraph "Validation Components"
        HOOKS["Hook Testing<br/>FakeHook, FakeHookBuilder"]
        EXPORT["Export Validation<br/>numpy & tf_example predictors"]
        LOSS["Loss Computation<br/>categorical_hinge reference"]
        PERF["Performance Validation<br/>Classification accuracy"]
    end
    
    subgraph "Model Continuity Tests"
        GLOBAL["Global Step Preservation"]
        WEIGHTS["Weight Preservation"]
        CKPT_COUNT["Checkpoint Count Validation"]
        PARAMS["Parameter Comparison"]
    end
    
    BASIC --> HOOKS
    BASIC --> EXPORT
    BASIC --> LOSS
    BASIC --> PERF
    
    CKPT --> GLOBAL
    CKPT --> CKPT_COUNT
    
    AVG --> WEIGHTS
    AVG --> PARAMS
    
    FREEZE --> WEIGHTS
    
    style BASIC fill:#e8f5e8
    style CKPT fill:#fff3e0
    style AVG fill:#e1f5fe
    style FREEZE fill:#f3e5f5
```

**Sources:** [utils/train_eval_test.py:87-202](), [utils/train_eval_test.py:204-247](), [utils/train_eval_test.py:249-351](), [utils/train_eval_test.py:353-393]()

### Export Model Validation

The testing system validates both numpy and tf_example export formats by comparing predictions against reference implementations.

```mermaid
flowchart LR
    subgraph "Export Testing Pipeline"
        TRAIN["Training Complete"]
        EXPORT["Model Export<br/>numpy & tf_example"]
        LOAD["Load Saved Models"]
        PREDICT["Generate Predictions"]
        COMPARE["Compare with Reference"]
    end
    
    subgraph "Validation Methods"
        REF["Reference Estimator"]
        NUMPY["Numpy Predictor"]
        TFEX["TF Example Predictor"]
        LOSS["Loss Computation"]
        ACCURACY["Classification Check"]
    end
    
    subgraph "Assertions"
        PATHS["Model Path Existence"]
        COUNT["Model Count (≤5)"]
        PERF["Performance Equality"]
        CLASSIFY["Perfect Classification"]
    end
    
    TRAIN --> EXPORT
    EXPORT --> LOAD
    LOAD --> PREDICT
    PREDICT --> COMPARE
    
    COMPARE --> REF
    COMPARE --> NUMPY
    COMPARE --> TFEX
    REF --> LOSS
    NUMPY --> LOSS
    TFEX --> LOSS
    LOSS --> ACCURACY
    
    ACCURACY --> PATHS
    ACCURACY --> COUNT
    ACCURACY --> PERF
    ACCURACY --> CLASSIFY
    
    style EXPORT fill:#e8f5e8
    style COMPARE fill:#fff3e0
    style CLASSIFY fill:#e1f5fe
```

**Sources:** [utils/train_eval_test.py:113-202](), [utils/train_eval_test.py:77-85]()

## Integration with Training Pipeline

The testing infrastructure integrates seamlessly with the standard T2R training pipeline, providing drop-in replacements for production components during testing.

### Testing Configuration

```mermaid
graph TB
    subgraph "Test Configuration"
        CONSTANTS["Test Constants<br/>MAX_TRAIN_STEPS=400<br/>EVAL_STEPS=40<br/>BATCH_SIZE=4<br/>EVAL_THROTTLE_SECS=0.0"]
        TEMPDIR["Temporary Directories<br/>self.create_tempdir()"]
        GIN_CONFIG["Gin Parameter Binding<br/>save_checkpoints_steps=100"]
    end
    
    subgraph "Component Integration"
        MOCK_MODEL["MockT2RModel"]
        MOCK_INPUT["MockInputGenerator"]
        NOOP_PREP["NoOpPreprocessor"]
        FAKE_HOOKS["FakeHookBuilder"]
    end
    
    subgraph "Training Orchestration"
        TRAIN_EVAL["train_eval.train_eval_model()"]
        ESTIMATOR["tf_estimator.Estimator"]
        HOOKS["Training/Eval Hooks"]
        EXPORT["Default Exporters"]
    end
    
    CONSTANTS --> MOCK_MODEL
    CONSTANTS --> MOCK_INPUT
    TEMPDIR --> TRAIN_EVAL
    GIN_CONFIG --> TRAIN_EVAL
    
    MOCK_MODEL --> TRAIN_EVAL
    MOCK_INPUT --> TRAIN_EVAL
    NOOP_PREP --> MOCK_MODEL
    FAKE_HOOKS --> TRAIN_EVAL
    
    TRAIN_EVAL --> ESTIMATOR
    TRAIN_EVAL --> HOOKS
    TRAIN_EVAL --> EXPORT
    
    style CONSTANTS fill:#fff3e0
    style MOCK_MODEL fill:#e8f5e8
    style TRAIN_EVAL fill:#e1f5fe
```

**Sources:** [utils/train_eval_test.py:37-40](), [utils/train_eval_test.py:89-109](), [utils/train_eval_test.py:57-69]()

The testing infrastructure provides a complete framework for validating T2R functionality through deterministic mock implementations, comprehensive output validation, and automated testing scenarios that ensure system reliability and correctness.

---

# Page: Model Serving & Inference

# Model Serving & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [predictors/exported_savedmodel_predictor.py](predictors/exported_savedmodel_predictor.py)
- [predictors/exported_savedmodel_predictor_test.py](predictors/exported_savedmodel_predictor_test.py)
- [predictors/saved_model_v2_predictor.py](predictors/saved_model_v2_predictor.py)
- [predictors/saved_model_v2_predictor_test.py](predictors/saved_model_v2_predictor_test.py)
- [requirements.txt](requirements.txt)
- [research/qtopt/optimizer_builder.py](research/qtopt/optimizer_builder.py)

</details>



This document covers the T2R model serving and inference system, which provides the infrastructure for loading trained models and running predictions on them. The system supports both TensorFlow 1.x and 2.x SavedModels, with automatic model restoration, feature specification management, and robust error handling.

For information about model export and preparation for serving, see [Export Generators](#5.2). For details on the training infrastructure that produces these models, see [Training & Evaluation](#4).

## Predictor Architecture

The T2R serving system is built around a hierarchy of predictor classes that abstract model loading and inference execution:

### Class Hierarchy

```mermaid
classDiagram
    class AbstractPredictor {
        <<abstract>>
        +predict(features)
        +get_feature_specification()
        +get_label_specification()
        +restore()
        +init_randomly()
        +close()
        +assert_is_loaded()
    }
    
    class ExportedSavedModelPredictor {
        -_export_dir: str
        -_predict_fn: Callable
        -_feature_spec: TensorSpecStruct
        -_label_spec: TensorSpecStruct
        -_global_step: int
        +predict(features)
        +restore(is_async=False)
        +model_version: int
        +global_step: int
        +model_path: str
    }
    
    class SavedModelPredictorBase {
        <<abstract>>
        -_saved_model_path: str
        -_model: SavedModel
        -_feature_spec: TensorSpecStruct
        -_label_spec: TensorSpecStruct
        +predict(features)
        +wait_and_restore()
        +restore(checkpoint_dir=None)
    }
    
    class SavedModelTF2Predictor {
        +predict(features)
        +global_step: int
    }
    
    class SavedModelTF1Predictor {
        -_graph: tf.Graph
        -_session: tf.Session
        -_predictions: Tensor
        -_features: Dict
        +predict(features)
        +restore()
        +global_step: int
    }
    
    AbstractPredictor <|-- ExportedSavedModelPredictor
    AbstractPredictor <|-- SavedModelPredictorBase
    SavedModelPredictorBase <|-- SavedModelTF2Predictor
    SavedModelPredictorBase <|-- SavedModelTF1Predictor
```

Sources: [predictors/exported_savedmodel_predictor.py:53-360](), [predictors/saved_model_v2_predictor.py:33-290]()

### Core Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ExportedSavedModelPredictor` | Primary predictor for T2R exported models | Model versioning, async restoration, T2R assets integration |
| `SavedModelTF2Predictor` | TF2.x compatible predictor | Eager execution support, numpy output conversion |
| `SavedModelTF1Predictor` | TF1.x compatible predictor | Graph mode execution, session management |
| `SavedModelPredictorBase` | Base class for SavedModel predictors | Common model loading logic, feature expansion |

## Model Loading and Restoration

The model loading process involves discovering saved models, loading T2R assets, and initializing the prediction function:

### Model Discovery Flow

```mermaid
flowchart TD
    A["export_dir"] --> B{"_is_final_export_dir()"}
    B -->|True| C["Direct model path"]
    B -->|False| D["_latest_valid_model_dirs()"]
    D --> E["Scan subdirectories"]
    E --> F["Filter numeric timestamps"]
    F --> G["Check for saved_model.pb"]
    G --> H["Check for assets.extra/t2r_assets.pbtxt"]
    H --> I["Select latest valid model"]
    
    C --> J["Load T2R Assets"]
    I --> J
    J --> K["tensorspec_utils.load_t2r_assets_to_file()"]
    K --> L["TensorSpecStruct.from_proto()"]
    L --> M["Load SavedModel"]
    M --> N["contrib_predictor.from_saved_model()"]
    N --> O["Ready for inference"]
```

Sources: [predictors/exported_savedmodel_predictor.py:164-272](), [predictors/saved_model_v2_predictor.py:129-173]()

### Restoration Options

The `ExportedSavedModelPredictor` supports multiple restoration modes:

```python
@gin.constants_from_enum
class RestoreOptions(enum.Enum):
  DO_NOT_RESTORE = 0
  RESTORE_SYNCHRONOUSLY = 1
  RESTORE_ASYNCHRONOUSLY = 2
```

- **DO_NOT_RESTORE**: Manual restoration required via `restore()` call
- **RESTORE_SYNCHRONOUSLY**: Blocks constructor until model is loaded
- **RESTORE_ASYNCHRONOUSLY**: Loads model in background thread

Sources: [predictors/exported_savedmodel_predictor.py:45-50](), [predictors/exported_savedmodel_predictor.py:90-92]()

## T2R Assets Integration

T2R models store metadata in `assets.extra/t2r_assets.pbtxt` files that contain feature and label specifications:

### Assets Loading Process

```mermaid
sequenceDiagram
    participant P as "Predictor"
    participant F as "File System"
    participant TU as "tensorspec_utils"
    participant TS as "TensorSpecStruct"
    
    P->>F: Check for t2r_assets.pbtxt
    F-->>P: File exists
    P->>TU: load_t2r_assets_to_file()
    TU-->>P: t2r_assets proto
    P->>TS: TensorSpecStruct.from_proto(feature_spec)
    TS-->>P: _feature_spec
    P->>TS: TensorSpecStruct.from_proto(label_spec)
    TS-->>P: _label_spec
    P->>P: Store global_step if available
```

Sources: [predictors/exported_savedmodel_predictor.py:230-245](), [predictors/saved_model_v2_predictor.py:160-168]()

## Inference Execution

### Feature Processing and Prediction

The inference process handles feature preprocessing, dimension expansion, and prediction execution:

```mermaid
flowchart LR
    A["Input features"] --> B["assert_is_loaded()"]
    B --> C["Feature specification lookup"]
    C --> D["_maybe_expand_dim()"]
    D --> E["Dimension expansion if needed"]
    E --> F["self._predict_fn(features)"]
    F --> G["Prediction results"]
    
    subgraph "Feature Expansion Logic"
        H["Check model_spec.shape"]
        I["Compare with input shape"]
        J["np.expand_dims(val, 0) if match"]
    end
    
    D --> H
    H --> I
    I --> J
    J --> E
```

Sources: [predictors/exported_savedmodel_predictor.py:94-118](), [predictors/saved_model_v2_predictor.py:61-91]()

### TF1 vs TF2 Prediction Differences

| Aspect | TF1 Predictor | TF2 Predictor |
|--------|---------------|---------------|
| Execution | Session-based graph execution | Eager execution with concrete functions |
| Output format | TensorFlow tensors | Numpy arrays (via `.numpy()`) |
| Session management | Manual session and graph management | Automatic session handling |
| Initialization | Variable initialization required | No explicit initialization |

Sources: [predictors/saved_model_v2_predictor.py:256-289](), [predictors/saved_model_v2_predictor.py:219-227]()

## Model Versioning and Monitoring

### Version Management

The predictors provide access to model metadata for monitoring and debugging:

```python
@property
def model_version(self):
    """The timestamp since Unix Epoch identifying the exported model."""
    return int(os.path.basename(self._latest_export_dir))

@property  
def global_step(self):
    """The global step the model was exported at."""
    return self._global_step

@property
def model_path(self):
    """The path of the model currently in use."""
    return self._latest_export_dir
```

Sources: [predictors/exported_savedmodel_predictor.py:288-312](), [predictors/saved_model_v2_predictor.py:191-207]()

### Continuous Model Updates

The `wait_and_restore()` method enables continuous monitoring for new model versions:

```mermaid
flowchart TD
    A["wait_and_restore()"] --> B["Scan for new model directories"]
    B --> C["Filter numeric timestamps"]
    C --> D{"New model available?"}
    D -->|No| E["Sleep 10 seconds"]
    E --> B
    D -->|Yes| F["restore(checkpoint_dir)"]
    F --> G{"Restore successful?"}
    G -->|Yes| H["Update _last_checkpoint_path"]
    G -->|No| I["Try next model"]
    I --> D
    H --> J["Return True"]
```

Sources: [predictors/saved_model_v2_predictor.py:104-128]()

## Configuration and Deployment

### Gin Configuration

The predictors support Gin configuration for deployment customization:

```python
@gin.configurable
def create_tf_config(per_process_gpu_memory_fraction):
    """Creates TensorFlow configuration for GPU memory management."""
    tf_config = tf.ConfigProto()
    if per_process_gpu_memory_fraction is not None:
        tf_config.gpu_options.CopyFrom(
            tf.GPUOptions(per_process_gpu_memory_fraction=per_process_gpu_memory_fraction))
    return tf_config
```

Sources: [predictors/exported_savedmodel_predictor.py:35-42]()

### Error Handling and Timeouts

The system includes robust error handling with configurable timeouts:

- **Model discovery timeout**: Configurable wait time for model availability
- **Loading retry logic**: Automatic retry with exponential backoff
- **Busy waiting**: Throttled polling to avoid resource exhaustion
- **Graceful degradation**: Clear error messages for debugging

Sources: [predictors/exported_savedmodel_predictor.py:207-272](), [predictors/saved_model_v2_predictor.py:143-157]()

---

# Page: SavedModel Predictors

# SavedModel Predictors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [predictors/exported_savedmodel_predictor.py](predictors/exported_savedmodel_predictor.py)
- [predictors/exported_savedmodel_predictor_test.py](predictors/exported_savedmodel_predictor_test.py)
- [predictors/saved_model_v2_predictor.py](predictors/saved_model_v2_predictor.py)
- [predictors/saved_model_v2_predictor_test.py](predictors/saved_model_v2_predictor_test.py)
- [requirements.txt](requirements.txt)
- [research/qtopt/optimizer_builder.py](research/qtopt/optimizer_builder.py)

</details>



The SavedModel Predictors system provides inference capabilities for trained T2R models by loading TensorFlow SavedModels and executing predictions. This system enables deployment and real-time inference from models exported during training, supporting both TF1 and TF2 SavedModel formats with flexible restoration and prediction options.

For information about model export and generation of SavedModels, see [Export Generators](#5.2). For training infrastructure that generates the models, see [Training & Evaluation](#4).

## Architecture Overview

The SavedModel Predictors system consists of three main predictor implementations that inherit from `AbstractPredictor`:

```mermaid
graph TB
    AbstractPredictor["AbstractPredictor<br/>Base interface"]
    
    ExportedSavedModelPredictor["ExportedSavedModelPredictor<br/>TF1 exported model loading"]
    SavedModelPredictorBase["SavedModelPredictorBase<br/>Base for TF1/TF2 models"]
    
    SavedModelTF1Predictor["SavedModelTF1Predictor<br/>TF1 graph mode predictor"]
    SavedModelTF2Predictor["SavedModelTF2Predictor<br/>TF2 eager mode predictor"]
    
    AbstractPredictor --> ExportedSavedModelPredictor
    AbstractPredictor --> SavedModelPredictorBase
    SavedModelPredictorBase --> SavedModelTF1Predictor
    SavedModelPredictorBase --> SavedModelTF2Predictor
    
    subgraph "Core Components"
        TensorSpecStruct["TensorSpecStruct<br/>Feature/label specs"]
        T2RAssets["T2RAssets<br/>Model metadata"]
        ConfigProto["tf.ConfigProto<br/>Session configuration"]
    end
    
    ExportedSavedModelPredictor --> TensorSpecStruct
    SavedModelPredictorBase --> TensorSpecStruct
    ExportedSavedModelPredictor --> T2RAssets
    SavedModelPredictorBase --> T2RAssets
    ExportedSavedModelPredictor --> ConfigProto
    SavedModelTF1Predictor --> ConfigProto
```

Sources: [predictors/exported_savedmodel_predictor.py:53-360](), [predictors/saved_model_v2_predictor.py:33-290]()

## Core Predictor Types

### ExportedSavedModelPredictor

The `ExportedSavedModelPredictor` is the primary predictor for loading TF1-style exported SavedModels with timestamp-based model selection:

```mermaid
graph LR
    ExportDir["export_dir<br/>Directory with timestamped models"]
    ModelSelection["_latest_valid_model_dirs()<br/>Select latest valid model"]
    AssetsLoad["Load t2r_assets.pbtxt<br/>Extract feature/label specs"]
    PredictorLoad["contrib_predictor.from_saved_model()<br/>Load prediction function"]
    
    ExportDir --> ModelSelection
    ModelSelection --> AssetsLoad
    AssetsLoad --> PredictorLoad
    
    subgraph "Restore Options"
        DoNotRestore["DO_NOT_RESTORE<br/>Manual restoration"]
        RestoreSync["RESTORE_SYNCHRONOUSLY<br/>Block until loaded"]
        RestoreAsync["RESTORE_ASYNCHRONOUSLY<br/>Background thread"]
    end
    
    PredictorLoad --> DoNotRestore
    PredictorLoad --> RestoreSync
    PredictorLoad --> RestoreAsync
```

Key features:
- **Timestamp-based model selection**: Automatically selects the latest valid model from timestamped directories
- **Asynchronous restoration**: Supports background loading with `RestoreOptions.RESTORE_ASYNCHRONOUSLY`
- **Timeout handling**: Configurable timeout for model availability and loading
- **Feature expansion**: Automatically handles batch dimension expansion for single examples

Sources: [predictors/exported_savedmodel_predictor.py:53-93](), [predictors/exported_savedmodel_predictor.py:136-162](), [predictors/exported_savedmodel_predictor.py:181-272]()

### SavedModelTF2Predictor

The `SavedModelTF2Predictor` provides TF2-compatible inference with eager execution support:

```mermaid
graph TB
    SavedModelPath["saved_model_path<br/>Path to SavedModel"]
    LoadModel["tf.saved_model.load()<br/>Load TF2 SavedModel"]
    LoadAssets["Load t2r_assets.pbtxt<br/>Feature/label specifications"]
    
    SavedModelPath --> LoadModel
    SavedModelPath --> LoadAssets
    
    subgraph "Prediction Flow"
        ExpandDims["_maybe_expand_dims()<br/>Handle batch dimensions"]
        ModelPredict["model.predict() or<br/>model.signatures['serving_default']"]
        NumpyConvert["tf.nest.map_structure()<br/>Convert to numpy arrays"]
    end
    
    LoadModel --> ExpandDims
    LoadAssets --> ExpandDims
    ExpandDims --> ModelPredict
    ModelPredict --> NumpyConvert
```

Key features:
- **Eager execution compatibility**: Works with TF2 eager mode
- **Automatic tensor conversion**: Converts TF tensors to numpy arrays for output
- **Signature-based prediction**: Uses SavedModel signatures for inference

Sources: [predictors/saved_model_v2_predictor.py:210-228](), [predictors/saved_model_v2_predictor.py:61-91]()

### SavedModelTF1Predictor

The `SavedModelTF1Predictor` provides TF1 graph mode inference with session management:

```mermaid
graph TB
    TF1Graph["tf.compat.v1.Graph()<br/>Create TF1 graph"]
    TF1Session["tf.compat.v1.Session()<br/>Create TF1 session"]
    LoadModel["tf.saved_model.load()<br/>Load model in graph"]
    CreatePlaceholders["tensorspec_utils.make_placeholders()<br/>Create input placeholders"]
    
    TF1Graph --> TF1Session
    TF1Session --> LoadModel
    LoadModel --> CreatePlaceholders
    
    subgraph "Prediction Execution"
        FeedDict["tensorspec_utils.map_feed_dict()<br/>Map features to placeholders"]
        SessionRun["session.run()<br/>Execute prediction"]
    end
    
    CreatePlaceholders --> FeedDict
    FeedDict --> SessionRun
```

Key features:
- **Graph mode execution**: Explicit graph and session management
- **Placeholder-based input**: Uses TF1 placeholders for model input
- **Session-based prediction**: Executes predictions through `session.run()`

Sources: [predictors/saved_model_v2_predictor.py:231-290](), [predictors/saved_model_v2_predictor.py:256-283]()

## Model Loading and Restoration

### Export Directory Structure

The predictors expect SavedModels to be organized in timestamp-based directories:

```mermaid
graph TB
    ExportDir["export_dir/"]
    Timestamp1["1609459200/<br/>Timestamped model directory"]
    Timestamp2["1609459260/<br/>Later timestamped model"]
    SavedModel["saved_model.pb<br/>TF SavedModel protobuf"]
    AssetsExtra["assets.extra/<br/>T2R-specific assets"]
    T2RAssets["t2r_assets.pbtxt<br/>Feature/label specifications"]
    
    ExportDir --> Timestamp1
    ExportDir --> Timestamp2
    Timestamp1 --> SavedModel
    Timestamp1 --> AssetsExtra
    Timestamp2 --> SavedModel
    Timestamp2 --> AssetsExtra
    AssetsExtra --> T2RAssets
```

The system validates models by checking for:
- Numeric directory names (timestamps)
- Presence of `saved_model.pb`
- Existence of `assets.extra/t2r_assets.pbtxt`

Sources: [predictors/exported_savedmodel_predictor.py:314-352](), [predictors/exported_savedmodel_predictor.py:164-179]()

### Asset Loading and Specification Extraction

```mermaid
graph LR
    T2RAssetsFile["t2r_assets.pbtxt<br/>Protobuf asset file"]
    LoadAssets["tensorspec_utils.load_t2r_assets_to_file()<br/>Parse protobuf"]
    ExtractSpecs["TensorSpecStruct.from_proto()<br/>Convert to TensorSpec"]
    
    T2RAssetsFile --> LoadAssets
    LoadAssets --> ExtractSpecs
    
    subgraph "Extracted Specifications"
        FeatureSpec["feature_spec<br/>Input tensor specifications"]
        LabelSpec["label_spec<br/>Output tensor specifications"]
        GlobalStep["global_step<br/>Training step metadata"]
    end
    
    ExtractSpecs --> FeatureSpec
    ExtractSpecs --> LabelSpec
    ExtractSpecs --> GlobalStep
```

Sources: [predictors/exported_savedmodel_predictor.py:230-245](), [predictors/saved_model_v2_predictor.py:159-168]()

## Prediction Workflow

### Feature Processing and Batch Handling

All predictors handle automatic batch dimension expansion for single examples:

```mermaid
graph TB
    InputFeatures["Input Features<br/>Dict of numpy arrays"]
    FeatureSpec["Feature Specification<br/>Expected tensor shapes"]
    MaybeExpand["_maybe_expand_dim()<br/>Add batch dimension if needed"]
    ModelPredict["Model Prediction<br/>Execute inference"]
    
    InputFeatures --> MaybeExpand
    FeatureSpec --> MaybeExpand
    MaybeExpand --> ModelPredict
    
    subgraph "Batch Dimension Logic"
        CheckShape["Compare input.shape<br/>vs spec.shape"]
        ExpandDims["np.expand_dims(val, 0)<br/>Add batch dimension"]
        KeepOriginal["Keep original shape<br/>Already batched"]
    end
    
    MaybeExpand --> CheckShape
    CheckShape --> ExpandDims
    CheckShape --> KeepOriginal
```

Sources: [predictors/exported_savedmodel_predictor.py:111-118](), [predictors/saved_model_v2_predictor.py:72-78]()

### Prediction Execution Patterns

| Predictor Type | Execution Method | Return Type | Session Management |
|---|---|---|---|
| `ExportedSavedModelPredictor` | `contrib_predictor.from_saved_model()` | Raw predictions | Managed by predictor |
| `SavedModelTF2Predictor` | `model.predict()` or signatures | Numpy arrays | Eager execution |
| `SavedModelTF1Predictor` | `session.run()` | Raw predictions | Explicit session |

Sources: [predictors/exported_savedmodel_predictor.py:247-249](), [predictors/saved_model_v2_predictor.py:79-89](), [predictors/saved_model_v2_predictor.py:256-265]()

## Configuration Options

### Restoration Options

The `ExportedSavedModelPredictor` supports three restoration modes via `RestoreOptions`:

```mermaid
graph TB
    RestoreOptions["RestoreOptions<br/>Enum configuration"]
    
    DoNotRestore["DO_NOT_RESTORE<br/>Manual restoration required"]
    RestoreSync["RESTORE_SYNCHRONOUSLY<br/>Block constructor until loaded"]
    RestoreAsync["RESTORE_ASYNCHRONOUSLY<br/>Background thread loading"]
    
    RestoreOptions --> DoNotRestore
    RestoreOptions --> RestoreSync
    RestoreOptions --> RestoreAsync
    
    subgraph "Async Restoration"
        Thread["threading.Thread<br/>Background restore thread"]
        JoinThread["_maybe_join_restore_thread()<br/>Wait for completion"]
    end
    
    RestoreAsync --> Thread
    Thread --> JoinThread
```

Sources: [predictors/exported_savedmodel_predictor.py:45-50](), [predictors/exported_savedmodel_predictor.py:90-92](), [predictors/exported_savedmodel_predictor.py:152-159]()

### TensorFlow Configuration

Both `ExportedSavedModelPredictor` and `SavedModelTF1Predictor` support TF session configuration:

```mermaid
graph LR
    TFConfig["tf.ConfigProto<br/>Session configuration"]
    GPUOptions["gpu_options<br/>GPU memory settings"]
    CreateTFConfig["create_tf_config()<br/>Gin-configurable factory"]
    
    CreateTFConfig --> TFConfig
    TFConfig --> GPUOptions
    
    subgraph "Configuration Options"
        MemoryFraction["per_process_gpu_memory_fraction<br/>GPU memory limit"]
        OtherOptions["Other tf.ConfigProto options<br/>Session behavior"]
    end
    
    GPUOptions --> MemoryFraction
    TFConfig --> OtherOptions
```

Sources: [predictors/exported_savedmodel_predictor.py:35-42](), [predictors/saved_model_v2_predictor.py:237-252]()

## Usage Examples

### Basic ExportedSavedModelPredictor Usage

```python
# Create predictor with synchronous restoration
predictor = ExportedSavedModelPredictor(
    export_dir="/path/to/exported/models",
    restore_model_option=RestoreOptions.RESTORE_SYNCHRONOUSLY
)

# Get model specifications
feature_spec = predictor.get_feature_specification()
label_spec = predictor.get_label_specification()

# Make predictions
features = {...}  # Dict of numpy arrays
predictions = predictor.predict(features)
```

### TF2 SavedModel Prediction

```python
# Create TF2 predictor
predictor = SavedModelTF2Predictor(
    saved_model_path="/path/to/saved/model"
)

# Restore model
predictor.restore()

# Predict (returns numpy arrays)
predictions = predictor.predict(features)
```

Sources: [predictors/exported_savedmodel_predictor_test.py:64-85](), [predictors/saved_model_v2_predictor_test.py:96-111]()

---

# Page: Export Generators

# Export Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export_generators/abstract_export_generator.py](export_generators/abstract_export_generator.py)
- [export_generators/default_export_generator_test.py](export_generators/default_export_generator_test.py)
- [input_generators/abstract_input_generator.py](input_generators/abstract_input_generator.py)
- [research/vrgripper/vrgripper_env_meta_models.py](research/vrgripper/vrgripper_env_meta_models.py)
- [research/vrgripper/vrgripper_env_models.py](research/vrgripper/vrgripper_env_models.py)
- [research/vrgripper/vrgripper_env_wtl_models.py](research/vrgripper/vrgripper_env_wtl_models.py)

</details>



## Purpose and Scope

Export Generators are utilities in the Tensor2Robot framework that handle the export of trained T2R models into TensorFlow SavedModel format for deployment and serving. They provide a standardized interface for creating serving input receivers that can accept different input formats (numpy arrays, tf.Example protos) and generate the necessary assets for TensorFlow Serving deployment.

For information about model serving and inference after export, see [SavedModel Predictors](#5.1). For training infrastructure that produces the models to be exported, see [Training Infrastructure](#4.1).

## Architecture Overview

The Export Generators system provides a clean abstraction layer between trained T2R models and TensorFlow Serving infrastructure. The system centers around the `AbstractExportGenerator` base class that defines the interface for creating serving input receivers and managing export assets.

```mermaid
graph TB
    subgraph "T2R Model Components"
        T2RModel["AbstractT2RModel"]
        Preprocessor["AbstractPreprocessor"] 
        FeatureSpec["TensorSpec Structure"]
    end
    
    subgraph "Export Generator System"
        AbstractExportGen["AbstractExportGenerator"]
        DefaultExportGen["DefaultExportGenerator"]
        InputReceivers["Input Receiver Functions"]
    end
    
    subgraph "TensorFlow Serving"
        SavedModel["SavedModel Export"]
        ServingInputs["Serving Input Receivers"]
        WarmupRequests["Warmup Requests"]
    end
    
    subgraph "Input Formats"
        NumpyInputs["Numpy Arrays"]
        TFExample["tf.Example Protos"]
    end
    
    T2RModel --> AbstractExportGen
    Preprocessor --> AbstractExportGen
    FeatureSpec --> AbstractExportGen
    
    AbstractExportGen --> DefaultExportGen
    DefaultExportGen --> InputReceivers
    InputReceivers --> ServingInputs
    
    ServingInputs --> SavedModel
    AbstractExportGen --> WarmupRequests
    
    NumpyInputs --> InputReceivers
    TFExample --> InputReceivers
```

**Sources:** [export_generators/abstract_export_generator.py:37-143]()

## Core Components

### AbstractExportGenerator

The `AbstractExportGenerator` is the base class that defines the interface for all export generators. It manages the integration between T2R models and TensorFlow Serving infrastructure.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Feature Specification Management | Stores input/output tensor specifications | `set_specification_from_model()` |
| Input Receiver Creation | Abstract methods for creating serving inputs | `create_serving_input_receiver_numpy_fn()`, `create_serving_input_receiver_tf_example_fn()` |
| Warmup Request Generation | Creates TensorFlow Serving warmup requests | `create_warmup_requests_numpy()` |
| Raw Receiver Support | Optional export without preprocessing | `export_raw_receivers` flag |

The class maintains key state including:
- `_feature_spec`: Input feature specifications from the model
- `_out_feature_spec`: Output feature specifications after preprocessing  
- `_preprocess_fn`: Preprocessing function from the model
- `_model_name`: Model class name for serving

**Sources:** [export_generators/abstract_export_generator.py:38-68]()

### DefaultExportGenerator

The `DefaultExportGenerator` extends `AbstractExportGenerator` to provide concrete implementations for the most common export scenarios in T2R.

```mermaid
graph LR
    subgraph "DefaultExportGenerator Methods"
        NumpyReceiver["create_serving_input_receiver_numpy_fn()"]
        TFExampleReceiver["create_serving_input_receiver_tf_example_fn()"]
    end
    
    subgraph "Input Processing"
        NumpyPlaceholders["tf.placeholder creation"]
        TFExampleParsing["tf.parse_example()"]
        Preprocessing["Model preprocessing"]
    end
    
    subgraph "Output"
        ServingInputReceiver["tf.estimator.export.ServingInputReceiver"]
    end
    
    NumpyReceiver --> NumpyPlaceholders
    TFExampleReceiver --> TFExampleParsing
    
    NumpyPlaceholders --> Preprocessing
    TFExampleParsing --> Preprocessing
    
    Preprocessing --> ServingInputReceiver
```

**Sources:** [export_generators/default_export_generator_test.py:74-84](), [export_generators/default_export_generator_test.py:117-124]()

## Export Workflow

The export process follows a standardized workflow that integrates T2R models with TensorFlow's export infrastructure:

```mermaid
flowchart TD
    TrainedModel["Trained T2R Model"]
    ExportGen["Export Generator"]
    FeatureSpecs["Extract Feature Specs"]
    PreprocessFn["Extract Preprocess Function"]
    
    CreateReceiver["Create Serving Input Receiver"]
    EstimatorExport["tf.Estimator.export_saved_model()"]
    SavedModelOutput["SavedModel Directory"]
    
    WarmupReqs["Generate Warmup Requests"]
    ServingAssets["TensorFlow Serving Assets"]
    
    TrainedModel --> ExportGen
    ExportGen --> FeatureSpecs
    ExportGen --> PreprocessFn
    
    FeatureSpecs --> CreateReceiver
    PreprocessFn --> CreateReceiver
    
    CreateReceiver --> EstimatorExport
    EstimatorExport --> SavedModelOutput
    
    ExportGen --> WarmupReqs
    WarmupReqs --> ServingAssets
    
    SavedModelOutput --> ServingAssets
```

### Integration with T2R Models

The export generator integrates with T2R models through the `set_specification_from_model()` method:

```python
# From abstract_export_generator.py:54-67
def set_specification_from_model(self, t2r_model):
    preprocessor = t2r_model.preprocessor
    self._feature_spec = preprocessor.get_in_feature_specification(MODE)
    self._out_feature_spec = preprocessor.get_out_feature_specification(MODE)
    self._preprocess_fn = functools.partial(preprocessor.preprocess, mode=MODE)
    self._model_name = type(t2r_model).__name__
```

This method extracts the necessary specifications and preprocessing function from the T2R model's preprocessor, ensuring that the exported model maintains consistency with the training pipeline.

**Sources:** [export_generators/abstract_export_generator.py:54-67]()

## Input Receiver Functions

Export generators create serving input receiver functions that handle different input formats for deployed models:

### Numpy Input Receivers

These receivers accept numpy arrays directly and are useful for programmatic access to the model:

```python
# Abstract method signature from abstract_export_generator.py:81-92
def create_serving_input_receiver_numpy_fn(self, params=None):
    """Create a serving input receiver for numpy."""
```

The implementation creates `tf.placeholder` tensors matching the model's feature specifications and applies preprocessing if needed.

### TF Example Input Receivers  

These receivers parse `tf.Example` protocol buffers, which is the standard format for TensorFlow Serving:

```python
# Abstract method signature from abstract_export_generator.py:95-107
def create_serving_input_receiver_tf_example_fn(self, params=None):
    """Create a serving input receiver for tf_examples."""
```

The implementation uses `tf.parse_example()` to parse the protocol buffers into tensors matching the model's expected input format.

**Sources:** [export_generators/abstract_export_generator.py:81-107]()

## Warmup Request Generation

The export generator can create warmup requests for TensorFlow Serving to improve cold-start performance:

```mermaid
graph LR
    FeatureSpec["Feature Specifications"]
    BatchSizes["Requested Batch Sizes"]
    NumpyData["Generate Numpy Data"]
    
    PredictRequest["PredictRequest Protos"]
    PredictionLog["PredictionLog Protos"]
    TFRecordFile["tf_serving_warmup_requests"]
    
    FeatureSpec --> NumpyData
    BatchSizes --> NumpyData
    NumpyData --> PredictRequest
    PredictRequest --> PredictionLog
    PredictionLog --> TFRecordFile
```

The `create_warmup_requests_numpy()` method:
1. Generates constant numpy arrays for each batch size
2. Creates `PredictRequest` protos with the model name and input tensors
3. Wraps requests in `PredictionLog` protos
4. Writes to a TFRecord file in the export directory

**Sources:** [export_generators/abstract_export_generator.py:109-142]()

## Raw Receiver Support

Export generators support an optional `export_raw_receivers` flag that exports receivers without preprocessing enabled:

```python
# From abstract_export_generator.py:69-78
def _get_input_features_for_receiver_fn(self):
    if self._export_raw_receivers:
        return self._out_feature_spec  # Post-preprocessing spec
    else:
        return self._feature_spec      # Pre-preprocessing spec
```

This is useful for serving scenarios where preprocessing is handled client-side, such as with custom Servo configurations.

**Sources:** [export_generators/abstract_export_generator.py:69-78]()

## Testing and Validation

The export generator system includes comprehensive testing that validates the export process:

### Test Workflow

```mermaid
flowchart TD
    MockModel["MockT2RModel"]
    TrainEstimator["Train with TPUEstimator"]
    ExportGen["DefaultExportGenerator"]
    
    CreateReceiver["Create Input Receiver"]
    ExportSavedModel["Export SavedModel"]
    LoadPredictor["Load with contrib_predictor"]
    
    ValidatePredictions["Validate Predictions Match"]
    
    MockModel --> TrainEstimator
    TrainEstimator --> ExportGen
    ExportGen --> CreateReceiver
    CreateReceiver --> ExportSavedModel
    ExportSavedModel --> LoadPredictor
    LoadPredictor --> ValidatePredictions
```

### Test Coverage

The tests validate:
- **Numpy input receivers**: Direct numpy array serving
- **TF Example input receivers**: Protocol buffer parsing and serving
- **Multi-dataset support**: Handling models with multiple input datasets
- **Prediction consistency**: Exported models produce identical results to training models

**Sources:** [export_generators/default_export_generator_test.py:32-69](), [export_generators/default_export_generator_test.py:71-105](), [export_generators/default_export_generator_test.py:107-154]()

---

# Page: Meta-Learning

# Meta-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/mdn.py](layers/mdn.py)
- [layers/mdn_test.py](layers/mdn_test.py)
- [layers/spatial_softmax_test.py](layers/spatial_softmax_test.py)
- [layers/tec_test.py](layers/tec_test.py)
- [layers/vision_layers.py](layers/vision_layers.py)
- [meta_learning/maml_model_test.py](meta_learning/maml_model_test.py)
- [meta_learning/meta_policies.py](meta_learning/meta_policies.py)
- [meta_learning/meta_tf_models.py](meta_learning/meta_tf_models.py)
- [meta_learning/meta_tfdata.py](meta_learning/meta_tfdata.py)
- [meta_learning/preprocessors.py](meta_learning/preprocessors.py)
- [meta_learning/preprocessors_test.py](meta_learning/preprocessors_test.py)

</details>



This document covers the meta-learning capabilities within the Tensor2Robot framework, including Model-Agnostic Meta-Learning (MAML), task adaptation mechanisms, and few-shot learning systems. Meta-learning enables models to quickly adapt to new tasks with minimal training data by learning how to learn from prior experience.

For information about the core MAML implementation details, see [MAML Framework](#6.1). For meta-learning policy implementations, see [Meta-Learning Policies](#6.2). For data processing specifics, see [Meta-Learning Data Processing](#6.3). For task-embedded control networks, see [Task-Embedded Control (TEC)](#6.4).

## Architecture Overview

The meta-learning system in T2R extends the core framework to support few-shot learning and rapid task adaptation. The system transforms standard T2R models into meta-learning variants by wrapping them with specialized preprocessors, data pipelines, and model abstractions.

### Meta-Learning System Architecture

```mermaid
graph TB
    subgraph "Meta-Learning Extensions"
        MetaPreprocessor["MetaPreprocessor<br/>Wraps base preprocessor"]
        MAMLPreprocessorV2["MAMLPreprocessorV2<br/>MAML-specific preprocessing"]
        FixedLenMetaExamplePreprocessor["FixedLenMetaExamplePreprocessor<br/>Fixed-length episode processing"]
        
        MetaPreprocessor --> MAMLPreprocessorV2
        MetaPreprocessor --> FixedLenMetaExamplePreprocessor
    end
    
    subgraph "Meta-Learning Models"
        MetalearningModel["MetalearningModel<br/>Base meta-learning model"]
        MAMLModel["MAMLModel<br/>MAML implementation"]
        
        MetalearningModel --> MAMLModel
    end
    
    subgraph "Meta-Data Pipeline"
        parallel_read["parallel_read<br/>Multi-task data loading"]
        split_train_val["split_train_val<br/>Train/val splitting"]
        flatten_batch_examples["flatten_batch_examples<br/>Batch flattening"]
        unflatten_batch_examples["unflatten_batch_examples<br/>Batch unflattening"]
        
        parallel_read --> split_train_val
        split_train_val --> flatten_batch_examples
        flatten_batch_examples --> unflatten_batch_examples
    end
    
    subgraph "Meta-Learning Policies"
        MetaLearningPolicy["MetaLearningPolicy<br/>Base policy interface"]
        MAMLCEMPolicy["MAMLCEMPolicy<br/>CEM with MAML adaptation"]
        MAMLRegressionPolicy["MAMLRegressionPolicy<br/>Regression with MAML adaptation"]
        
        MetaLearningPolicy --> MAMLCEMPolicy
        MetaLearningPolicy --> MAMLRegressionPolicy
    end
    
    subgraph "Core T2R Framework"
        AbstractT2RModel["AbstractT2RModel<br/>Base T2R model"]
        AbstractPreprocessor["AbstractPreprocessor<br/>Base preprocessor"]
        Policy["Policy<br/>Base policy"]
    end
    
    MetaPreprocessor --> AbstractPreprocessor
    MetalearningModel --> AbstractT2RModel
    MetaLearningPolicy --> Policy
    
    MAMLModel --> MetaPreprocessor
    MAMLCEMPolicy --> parallel_read
    MAMLRegressionPolicy --> parallel_read
    
    style MetalearningModel fill:#e1f5fe
    style MAMLModel fill:#f3e5f5
    style MetaPreprocessor fill:#fff3e0
    style parallel_read fill:#e8f5e8
```

Sources: [meta_learning/meta_tf_models.py:239-321](), [meta_learning/preprocessors.py:84-131](), [meta_learning/meta_tfdata.py:31-128](), [meta_learning/meta_policies.py:26-37]()

## Core Concepts

### Meta-Learning Task Structure

Meta-learning in T2R operates on the concept of tasks, where each task consists of support (conditioning) examples and query (inference) examples. The system learns to quickly adapt to new tasks by using the support examples to condition the model before making predictions on query examples.

```mermaid
graph LR
    subgraph "Task Structure"
        Task["Task<br/>Collection of episodes"]
        
        subgraph "Support Set"
            ConditionFeatures["condition.features<br/>Conditioning inputs"]
            ConditionLabels["condition.labels<br/>Conditioning targets"]
        end
        
        subgraph "Query Set"
            InferenceFeatures["inference.features<br/>Query inputs"]
            InferenceLabels["inference.labels<br/>Query targets"]
        end
        
        Task --> ConditionFeatures
        Task --> ConditionLabels
        Task --> InferenceFeatures
        Task --> InferenceLabels
    end
    
    subgraph "Meta-Learning Process"
        Adaptation["Adaptation Phase<br/>Learn from support set"]
        Evaluation["Evaluation Phase<br/>Test on query set"]
        
        ConditionFeatures --> Adaptation
        ConditionLabels --> Adaptation
        Adaptation --> Evaluation
        InferenceFeatures --> Evaluation
        InferenceLabels --> Evaluation
    end
```

Sources: [meta_learning/preprocessors.py:34-67](), [meta_learning/meta_tf_models.py:61-118]()

### TensorSpec Structure for Meta-Learning

The meta-learning system extends T2R's `TensorSpec` system to handle hierarchical task structures. The `create_maml_feature_spec` and `create_maml_label_spec` functions transform standard specifications into meta-learning variants.

```mermaid
graph TB
    subgraph "Standard TensorSpec"
        FeatureSpec["feature_spec<br/>Standard features"]
        LabelSpec["label_spec<br/>Standard labels"]
    end
    
    subgraph "Meta TensorSpec Structure"
        MetaFeatureSpec["meta_feature_spec<br/>Hierarchical structure"]
        
        subgraph "Condition Branch"
            ConditionSpec["condition_spec<br/>TensorSpecStruct"]
            ConditionFeatures["condition.features<br/>Conditioning inputs"]
            ConditionLabels["condition.labels<br/>Conditioning targets"]
            
            ConditionSpec --> ConditionFeatures
            ConditionSpec --> ConditionLabels
        end
        
        subgraph "Inference Branch"
            InferenceSpec["inference_spec<br/>TensorSpecStruct"]
            InferenceFeatures["inference.features<br/>Query inputs"]
            
            InferenceSpec --> InferenceFeatures
        end
        
        MetaFeatureSpec --> ConditionSpec
        MetaFeatureSpec --> InferenceSpec
    end
    
    subgraph "Meta Label Spec"
        MetaLabelSpec["meta_label_spec<br/>Flattened query labels"]
    end
    
    FeatureSpec --> MetaFeatureSpec
    LabelSpec --> MetaFeatureSpec
    LabelSpec --> MetaLabelSpec
```

Sources: [meta_learning/preprocessors.py:34-81](), [meta_learning/meta_tf_models.py:61-118]()

## Data Flow Architecture

### Meta-Learning Data Pipeline

The meta-learning data pipeline transforms standard T2R data into the format required for few-shot learning algorithms. The pipeline handles batching, episode grouping, and train/validation splitting.

```mermaid
flowchart TD
    subgraph "Input Data"
        FilePatterns["file_patterns<br/>Task-specific files"]
        ParseFn["parse_fn<br/>TFExample parsing"]
    end
    
    subgraph "parallel_read Processing"
        ShuffleFiles["shuffle_filenames<br/>Random task sampling"]
        TaskBatching["Task Batching<br/>num_train + num_val samples"]
        FilterFn["filter_fn<br/>Optional data filtering"]
        Interleave["interleave<br/>Multi-task sampling"]
    end
    
    subgraph "Meta-Structure Creation"
        MetaMapFn["create_meta_map_fn<br/>Split into condition/inference"]
        BatchVerify["_verify_batch_size<br/>Validate batch dimensions"]
        SplitCondition["_split_batch_into_condition<br/>Extract conditioning data"]
        SplitInference["_split_batch_into_inference<br/>Extract query data"]
    end
    
    subgraph "Meta-Preprocessing"
        FlattenBatch["flatten_batch_examples<br/>Merge task/sample dims"]
        BasePreprocess["base_preprocessor.preprocess<br/>Apply base preprocessing"]
        UnflattenBatch["unflatten_batch_examples<br/>Restore task/sample dims"]
    end
    
    FilePatterns --> ShuffleFiles
    ParseFn --> TaskBatching
    ShuffleFiles --> TaskBatching
    TaskBatching --> FilterFn
    FilterFn --> Interleave
    
    Interleave --> MetaMapFn
    MetaMapFn --> BatchVerify
    BatchVerify --> SplitCondition
    BatchVerify --> SplitInference
    
    SplitCondition --> FlattenBatch
    SplitInference --> FlattenBatch
    FlattenBatch --> BasePreprocess
    BasePreprocess --> UnflattenBatch
```

Sources: [meta_learning/meta_tfdata.py:32-128](), [meta_learning/preprocessors.py:132-232](), [meta_learning/meta_tf_models.py:195-236]()

## Integration with T2R Framework

### Model Integration

Meta-learning models integrate with the T2R framework by extending `AbstractT2RModel` and wrapping existing models with meta-learning capabilities.

```mermaid
graph TB
    subgraph "T2R Core Integration"
        AbstractT2RModel["AbstractT2RModel<br/>Base T2R model interface"]
        BaseModel["base_model<br/>Wrapped T2R model"]
        
        subgraph "Meta-Learning Model Wrapper"
            MetalearningModel["MetalearningModel<br/>Base meta-learning wrapper"]
            MAMLModel["MAMLModel<br/>MAML implementation"]
            
            MetalearningModel --> MAMLModel
        end
        
        AbstractT2RModel --> MetalearningModel
        BaseModel --> MetalearningModel
    end
    
    subgraph "Preprocessor Integration"
        AbstractPreprocessor["AbstractPreprocessor<br/>Base preprocessor"]
        BasePreprocessor["base_preprocessor<br/>Wrapped preprocessor"]
        
        subgraph "Meta-Learning Preprocessor"
            MetaPreprocessor["MetaPreprocessor<br/>Base meta preprocessor"]
            MAMLPreprocessorV2["MAMLPreprocessorV2<br/>MAML preprocessor"]
            
            MetaPreprocessor --> MAMLPreprocessorV2
        end
        
        AbstractPreprocessor --> MetaPreprocessor
        BasePreprocessor --> MetaPreprocessor
    end
    
    subgraph "Specification Flow"
        GetFeatureSpec["get_feature_specification<br/>Meta feature specs"]
        GetLabelSpec["get_label_specification<br/>Meta label specs"]
        CreateMetaSpec["_create_meta_spec<br/>TrainValPair creation"]
        
        GetFeatureSpec --> CreateMetaSpec
        GetLabelSpec --> CreateMetaSpec
    end
    
    MetalearningModel --> MetaPreprocessor
    MAMLModel --> MAMLPreprocessorV2
    MetalearningModel --> GetFeatureSpec
    MetalearningModel --> GetLabelSpec
```

Sources: [meta_learning/meta_tf_models.py:239-321](), [meta_learning/preprocessors.py:84-131](), [meta_learning/meta_tf_models.py:61-118]()

### Policy Integration

Meta-learning policies extend the standard T2R policy interface to support task adaptation and few-shot learning scenarios.

| Policy Class | Base Policy | Meta-Learning Feature | Use Case |
|--------------|-------------|---------------------|----------|
| `MAMLCEMPolicy` | `CEMPolicy` | MAML gradient adaptation | Cross-entropy method with fast adaptation |
| `MAMLRegressionPolicy` | `RegressionPolicy` | MAML adaptation with regression | Direct action prediction with adaptation |
| `FixedLengthSequentialRegressionPolicy` | `RegressionPolicy` | Sequential episode processing | Fixed-length temporal sequences |
| `ScheduledExplorationMAMLRegressionPolicy` | `ScheduledExplorationRegressionPolicy` | MAML with scheduled exploration | Exploration with fast adaptation |

Sources: [meta_learning/meta_policies.py:40-202]()

## Key Components Summary

### Data Processing Components

- **`parallel_read`**: Multi-task data loading with train/val splitting per task
- **`flatten_batch_examples`** / **`unflatten_batch_examples`**: Batch dimension management for meta-learning
- **`create_meta_map_fn`**: Creates mapping functions for condition/inference data splitting
- **`stack_intra_task_episodes`**: Stacks episodes within tasks for fixed-length processing

### Model Components

- **`MetalearningModel`**: Base class for meta-learning models that wrap standard T2R models
- **`MAMLModel`**: MAML implementation with gradient-based adaptation
- **`MetaPreprocessor`**: Base preprocessor that creates TrainValPair structures
- **`MAMLPreprocessorV2`**: MAML-specific preprocessing with condition/inference splitting

### Policy Components

- **`MetaLearningPolicy`**: Abstract base class with `adapt()` and `reset_task()` methods
- **`MAMLCEMPolicy`**: Combines MAML adaptation with cross-entropy method optimization
- **`MAMLRegressionPolicy`**: Direct regression policy with MAML adaptation capabilities

Sources: [meta_learning/meta_tfdata.py:32-282](), [meta_learning/meta_tf_models.py:239-321](), [meta_learning/preprocessors.py:84-414](), [meta_learning/meta_policies.py:26-202]()

---

# Page: MAML Framework

# MAML Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta_learning/maml_model.py](meta_learning/maml_model.py)
- [meta_learning/maml_model_test.py](meta_learning/maml_model_test.py)
- [meta_learning/meta_tf_models.py](meta_learning/meta_tf_models.py)
- [meta_learning/meta_tfdata.py](meta_learning/meta_tfdata.py)
- [models/abstract_model.py](models/abstract_model.py)
- [models/tpu_model_wrapper.py](models/tpu_model_wrapper.py)

</details>



This document covers the Model-Agnostic Meta-Learning (MAML) framework implementation in T2R, which enables gradient-based meta-learning for robotics models. The framework wraps existing T2R models to perform few-shot adaptation through inner/outer loop optimization.

For information about other meta-learning approaches, see [Meta-Learning Policies](#6.2). For meta-learning data preprocessing, see [Meta-Learning Data Processing](#6.3).

## Architecture Overview

The MAML framework implements a two-level optimization approach where an inner loop performs task-specific adaptation using gradient descent, while an outer loop optimizes the meta-parameters across tasks. The system wraps any existing T2R model to make it meta-learning capable.

```mermaid
graph TB
    subgraph "MAML Framework Core"
        MAMLModel["MAMLModel<br/>main wrapper class"]
        BaseModel["base_model<br/>wrapped T2R model"]
        InnerLoop["MAMLInnerLoopGradientDescent<br/>gradient descent adaptation"]
        
        MAMLModel --> BaseModel
        MAMLModel --> InnerLoop
    end
    
    subgraph "Data Processing"
        MetaSpec["create_maml_*_spec<br/>meta-learning tensor specs"]
        MetaPreprocessor["MAMLPreprocessorV2<br/>data structure handling"]
        ParallelRead["parallel_read<br/>task-based data loading"]
        
        MetaSpec --> MetaPreprocessor
        ParallelRead --> MetaPreprocessor
    end
    
    subgraph "Execution Strategy"
        MapFn["_map_task_learn<br/>vectorized task processing"]
        PforMap["pfor_map_fn<br/>parallel execution"]
        TfMap["tf.map_fn<br/>sequential execution"]
        
        MapFn --> PforMap
        MapFn --> TfMap
    end
    
    subgraph "Base Model Integration"
        InferenceNet["inference_network_fn<br/>forward pass"]
        ModelTrain["model_train_fn<br/>loss computation"]
        ModelEval["model_eval_fn<br/>evaluation metrics"]
        
        BaseModel --> InferenceNet
        BaseModel --> ModelTrain
        BaseModel --> ModelEval
    end
    
    MAMLModel --> MetaPreprocessor
    MAMLModel --> MapFn
    InnerLoop --> InferenceNet
    InnerLoop --> ModelTrain
    
    style MAMLModel fill:#e1f5fe
    style InnerLoop fill:#f3e5f5
    style MetaPreprocessor fill:#fff3e0
    style MapFn fill:#e8f5e8
```

**Sources:** [meta_learning/maml_model.py:69-124](), [meta_learning/preprocessors.py](), [meta_learning/maml_inner_loop.py]()

## Core Components

### MAMLModel Class

The `MAMLModel` class is the main entry point that wraps any T2R model to enable meta-learning capabilities. It extends `AbstractT2RModel` and manages the inner/outer loop optimization process.

| Component | Type | Purpose |
|-----------|------|---------|
| `base_model` | `AbstractT2RModel` | The wrapped model to make meta-learning capable |
| `num_inner_loop_steps` | `int` | Number of gradient descent steps in inner loop |
| `var_scope` | `str` | Optional variable scope for training subset |
| `use_parallel_for` | `bool` | Whether to use parallel execution for tasks |

Key methods:
- `inference_network_fn`: Orchestrates the meta-learning forward pass
- `model_train_fn`: Computes outer loop loss for meta-optimization
- `_select_inference_output`: Abstract method for selecting model outputs

**Sources:** [meta_learning/maml_model.py:69-124]()

### Inner Loop Execution

The inner loop performs task-specific adaptation using gradient descent. The framework supports both sequential and parallel execution across tasks.

```mermaid
graph LR
    subgraph "Task Data"
        ConditionData["condition data<br/>support set"]
        InferenceData["inference data<br/>query set"]
    end
    
    subgraph "Inner Loop Process"
        InitParams["θ (initial params)"]
        GradStep1["∇θ L_task(θ)"]
        UpdatedParams["θ' = θ - α∇θ L_task(θ)"]
        FinalOutput["model(query, θ')"]
        
        InitParams --> GradStep1
        GradStep1 --> UpdatedParams
        UpdatedParams --> FinalOutput
    end
    
    subgraph "Execution Strategy"
        TaskLearn["task_learn function"]
        MapTaskLearn["_map_task_learn"]
        PforExec["pfor_map_fn<br/>parallel execution"]
        TfMapExec["tf.map_fn<br/>sequential execution"]
        
        TaskLearn --> MapTaskLearn
        MapTaskLearn --> PforExec
        MapTaskLearn --> TfMapExec
    end
    
    ConditionData --> TaskLearn
    InferenceData --> TaskLearn
    TaskLearn --> InitParams
    
    style TaskLearn fill:#e1f5fe
    style UpdatedParams fill:#f3e5f5
    style MapTaskLearn fill:#e8f5e8
```

**Sources:** [meta_learning/maml_model.py:186-227](), [meta_learning/maml_model.py:43-66](), [meta_learning/maml_inner_loop.py]()

### Data Structure Handling

The MAML framework transforms standard T2R data structures into meta-learning format with condition and inference splits.

```mermaid
graph TB
    subgraph "Input Data Structure"
        BaseFeatures["base features<br/>standard T2R format"]
        BaseLabels["base labels<br/>standard T2R format"]
    end
    
    subgraph "MAML Data Structure"
        MAMLFeatures["features.condition<br/>features.inference"]
        MAMLLabels["labels (inference only)"]
        
        subgraph "Condition Data"
            CondFeatures["condition.features<br/>support examples"]
            CondLabels["condition.labels<br/>support labels"]
        end
        
        subgraph "Inference Data"
            InfFeatures["inference.features<br/>query examples"]
            InfLabels["inference.labels<br/>query labels"]
        end
        
        MAMLFeatures --> CondFeatures
        MAMLFeatures --> InfFeatures
        MAMLLabels --> InfLabels
    end
    
    subgraph "Transformation Functions"
        CreateSpec["create_maml_*_spec<br/>spec transformation"]
        MapFn["meta_map_fn<br/>data transformation"]
        FlattenBatch["flatten_batch_examples<br/>dimension handling"]
    end
    
    BaseFeatures --> CreateSpec
    BaseLabels --> CreateSpec
    CreateSpec --> MapFn
    MapFn --> MAMLFeatures
    MapFn --> MAMLLabels
    
    style MAMLFeatures fill:#e1f5fe
    style CreateSpec fill:#f3e5f5
    style MapFn fill:#e8f5e8
```

**Sources:** [meta_learning/preprocessors.py](), [meta_learning/meta_tfdata.py:174-198](), [meta_learning/maml_model.py:126-137]()

## Data Flow and Processing

### Meta-Learning Data Pipeline

The data pipeline handles the transformation from standard T2R data to meta-learning format with task-based batching.

| Stage | Function | Purpose |
|-------|----------|---------|
| File Reading | `parallel_read` | Load data from task-specific files |
| Task Splitting | `split_train_val` | Split each task into train/val sets |
| Batch Processing | `flatten_batch_examples` | Reshape for base model compatibility |
| Specification | `create_maml_*_spec` | Create meta-learning tensor specs |

**Sources:** [meta_learning/meta_tfdata.py:31-127](), [meta_learning/meta_tfdata.py:130-151](), [meta_learning/preprocessors.py]()

### Inner Loop Optimization Flow

The inner loop performs gradient-based adaptation for each task, with configurable number of steps.

```mermaid
sequenceDiagram
    participant Tasks as "Task Batch"
    participant InnerLoop as "MAMLInnerLoop"
    participant BaseModel as "Base Model"
    participant Optimizer as "Inner Optimizer"
    
    Tasks->>InnerLoop: condition/inference data
    loop for each task
        InnerLoop->>BaseModel: forward pass (condition data)
        BaseModel->>InnerLoop: predictions
        InnerLoop->>InnerLoop: compute loss
        InnerLoop->>Optimizer: compute gradients
        Optimizer->>InnerLoop: updated parameters
        note over InnerLoop: repeat for num_inner_loop_steps
        InnerLoop->>BaseModel: forward pass (inference data, updated params)
        BaseModel->>InnerLoop: final predictions
    end
    InnerLoop->>Tasks: adapted predictions
```

**Sources:** [meta_learning/maml_model.py:260-288](), [meta_learning/maml_inner_loop.py]()

## Implementation Details

### Variable Scope Management

The framework provides fine-grained control over which variables participate in inner and outer loop optimization.

```python
# Configure variable scope for training subset
var_scope = "policy_network"  # Only train policy network variables
```

**Sources:** [meta_learning/maml_model.py:373-413]()

### Parallel Execution Options

The framework supports two execution strategies for processing tasks:

| Strategy | When to Use | Limitations |
|----------|-------------|-------------|
| `use_parallel_for=True` | Faster execution, simple models | No conv layers, no EMA |
| `use_parallel_for=False` | Complex models, debugging | Slower execution |

**Sources:** [meta_learning/maml_model.py:43-66](), [meta_learning/maml_model.py:186-227]()

### Output Selection

Subclasses must implement `_select_inference_output` to specify which model outputs are used for meta-learning:

```python
def _select_inference_output(self, predictions):
    predictions.condition_output = predictions.full_condition_output.logit
    predictions.inference_output = predictions.full_inference_output.logit
    return predictions
```

**Sources:** [meta_learning/maml_model.py:356-371](), [meta_learning/maml_model_test.py:237-243]()

## Usage Patterns

### Basic MAML Model Creation

```python
# Wrap existing T2R model with MAML
maml_model = MAMLModel(
    base_model=existing_t2r_model,
    num_inner_loop_steps=5,
    var_scope="trainable_variables",
    use_parallel_for=False
)
```

### Data Generator Configuration

Meta-learning requires specialized input generators that handle task-based data structure:

```python
# Configure for meta-learning data format
input_generator.set_specification_from_model(maml_model, mode)
meta_map_fn = maml_model.preprocessor.create_meta_map_fn(
    num_condition_samples=4,
    num_inference_samples=1
)
```

**Sources:** [meta_learning/maml_model_test.py:43-94](), [meta_learning/maml_model_test.py:96-172]()

### Training Integration

The MAML model integrates with the standard T2R training pipeline:

```python
train_eval.train_eval_model(
    t2r_model=maml_model,
    input_generator_train=meta_input_generator,
    input_generator_eval=meta_eval_generator,
    export_generator=meta_export_generator
)
```

**Sources:** [meta_learning/maml_model_test.py:282-289]()

---

# Page: Meta-Learning Policies

# Meta-Learning Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/mdn.py](layers/mdn.py)
- [layers/mdn_test.py](layers/mdn_test.py)
- [layers/spatial_softmax_test.py](layers/spatial_softmax_test.py)
- [layers/tec_test.py](layers/tec_test.py)
- [layers/vision_layers.py](layers/vision_layers.py)
- [meta_learning/meta_policies.py](meta_learning/meta_policies.py)

</details>



## Purpose and Scope

This document covers the meta-learning policy implementations in Tensor2Robot, which enable rapid adaptation to new tasks through few-shot learning. These policies combine Model-Agnostic Meta-Learning (MAML) with various control strategies to create adaptive robotic controllers.

For information about the core MAML framework implementation, see [MAML Framework](#6.1). For details on meta-learning data processing and preprocessing, see [Meta-Learning Data Processing](#6.3).

## Core Interface and Abstractions

### MetaLearningPolicy Base Class

The `MetaLearningPolicy` abstract class extends the standard `policies.Policy` interface to support task adaptation through gradient-based meta-learning.

```mermaid
classDiagram
    class Policy {
        <<abstract>>
    }
    
    class MetaLearningPolicy {
        <<abstract>>
        +reset_task()
        +adapt(episode_data)*
    }
    
    class MAMLCEMPolicy {
        -_prev_episode_data
        -_cem_iters: int
        -_cem_samples: int
        -_num_elites: int
        +adapt(episode_data)
        +SelectAction(state, context, timestep)
    }
    
    class MAMLRegressionPolicy {
        -_prev_episode_data
        +adapt(episode_data)
        +SelectAction(state, context, timestep)
        +sample_action(obs, explore_prob)
    }
    
    class FixedLengthSequentialRegressionPolicy {
        -_prev_episode_data
        -_current_episode_data
        -_t: int
        +reset()
        +adapt(episode_data)
        +SelectAction(state, context, timestep)
    }
    
    Policy <|-- MetaLearningPolicy
    MetaLearningPolicy <|-- MAMLCEMPolicy
    MetaLearningPolicy <|-- MAMLRegressionPolicy
    MetaLearningPolicy <|-- FixedLengthSequentialRegressionPolicy
```

The key interface additions are:
- `reset_task()`: Resets policy state between different tasks
- `adapt(episode_data)`: Adapts policy parameters using demonstration data

**Sources:** [meta_learning/meta_policies.py:26-36]()

### Task Adaptation Workflow

Meta-learning policies follow a standard adaptation workflow that enables few-shot learning:

```mermaid
sequenceDiagram
    participant Agent
    participant MetaLearningPolicy
    participant T2RModel
    participant Predictor
    
    Agent->>MetaLearningPolicy: reset_task()
    Agent->>MetaLearningPolicy: adapt(episode_data)
    MetaLearningPolicy->>MetaLearningPolicy: Store episode_data
    
    loop Action Selection
        Agent->>MetaLearningPolicy: SelectAction(state, context, timestep)
        MetaLearningPolicy->>T2RModel: pack_features(state, episode_data, timestep)
        T2RModel-->>MetaLearningPolicy: np_features
        MetaLearningPolicy->>Predictor: predict(np_features)
        Predictor-->>MetaLearningPolicy: predictions
        MetaLearningPolicy-->>Agent: action
    end
```

**Sources:** [meta_learning/meta_policies.py:31-35](), [meta_learning/meta_policies.py:62-64]()

## MAML-Based Policy Implementations

### MAMLCEMPolicy

The `MAMLCEMPolicy` combines Cross-Entropy Method (CEM) optimization with MAML for action selection. It uses CEM to search over action space while leveraging adapted model parameters.

Key features:
- Inherits from both `MetaLearningPolicy` and `policies.CEMPolicy`
- Uses `objective_fn` that evaluates Q-values for action candidates
- Switches between 'train_output' and 'val_output' predictions based on adaptation state

```mermaid
flowchart TD
    A["MAMLCEMPolicy.SelectAction()"] --> B["Generate CEM samples"]
    B --> C["objective_fn(samples)"]
    C --> D["t2r_model.pack_features()"]
    D --> E["predictor.predict()"]
    E --> F{"Has adapted?"}
    F -->|Yes| G["Use 'val_output'"]
    F -->|No| H["Use 'train_output' * 0"]
    G --> I["Return Q-values"]
    H --> I
    I --> J["get_cem_action()"]
    J --> K["Return best action"]
```

**Sources:** [meta_learning/meta_policies.py:40-95]()

### MAMLRegressionPolicy

The `MAMLRegressionPolicy` implements direct action prediction using neural networks adapted through MAML. It provides a simpler interface compared to CEM-based policies.

Key implementation details:
- Uses 'inference_output' key for predictions (required by MAMLModel)
- Handles variable action dimensionality (rank 3 and 4 tensors)
- Implements `sample_action()` method for replay buffer compatibility

```mermaid
flowchart TD
    A["MAMLRegressionPolicy.SelectAction()"] --> B["pack_features(state, prev_episode_data, timestep)"]
    B --> C["predictor.predict(np_features)"]
    C --> D["Extract 'inference_output'"]
    D --> E{"Action rank?"}
    E -->|Rank 4| F["Return action[0,0,0]"]
    E -->|Rank 3| G["Return action[0,0]"]
    E -->|Other| H["Raise ValueError"]
```

**Sources:** [meta_learning/meta_policies.py:98-133]()

### FixedLengthSequentialRegressionPolicy

This policy handles sequential decision-making with fixed episode lengths, where each timestep's action is the corresponding output from the model.

Key features:
- Maintains both conditioning episode data (`_prev_episode_data`) and current episode context (`_current_episode_data`)
- Tracks timestep counter (`_t`) for sequential action selection
- Action tensor has shape `[batch, inference_episode, T, action_dim]`

**Sources:** [meta_learning/meta_policies.py:136-164]()

### ScheduledExplorationMAMLRegressionPolicy

Extends `MAMLRegressionPolicy` with scheduled exploration noise, inheriting from `policies.ScheduledExplorationRegressionPolicy`.

```mermaid
flowchart TD
    A["ScheduledExplorationMAMLRegressionPolicy"] --> B["MAMLRegressionPolicy.SelectAction()"]
    B --> C["Get base action"]
    C --> D["get_noise()"]
    D --> E["Return action + noise"]
```

**Sources:** [meta_learning/meta_policies.py:167-202]()

## Integration with T2R Framework

### Model Integration

Meta-learning policies integrate tightly with T2R models through the `pack_features` interface, which combines state observations with episode data for adaptation.

```mermaid
graph TB
    subgraph "T2R Model Layer"
        TM["T2RModel"] --> PF["pack_features()"]
        PF --> MAMLModel["MAMLModel"]
    end
    
    subgraph "Policy Layer"
        MLP["MetaLearningPolicy"] --> SA["SelectAction()"]
        SA --> PF
    end
    
    subgraph "Predictor Layer"
        PRED["Predictor"] --> TO["'train_output'"]
        PRED --> VO["'val_output'"]
        PRED --> IO["'inference_output'"]
    end
    
    PF --> PRED
    TO --> SA
    VO --> SA
    IO --> SA
```

**Sources:** [meta_learning/meta_policies.py:85-91](), [meta_learning/meta_policies.py:118-122]()

### Gin Configuration

All meta-learning policies are decorated with `@gin.configurable`, enabling flexible configuration through Gin dependency injection.

| Policy Class | Configurable Parameters |
|-------------|-------------------------|
| `MAMLCEMPolicy` | `action_size`, `cem_iters`, `cem_samples`, `num_elites` |
| `MAMLRegressionPolicy` | Inherits from parent classes |
| `FixedLengthSequentialRegressionPolicy` | Inherits from parent classes |
| `ScheduledExplorationMAMLRegressionPolicy` | Inherits from parent classes |

**Sources:** [meta_learning/meta_policies.py:39](), [meta_learning/meta_policies.py:97](), [meta_learning/meta_policies.py:135](), [meta_learning/meta_policies.py:166]()

## Usage Patterns

### Typical Adaptation Cycle

```python
# Initialize policy
policy = MAMLRegressionPolicy(t2r_model, predictor)

# Reset for new task
policy.reset_task()

# Adapt using demonstration
policy.adapt(demonstration_episode_data)

# Execute policy
for timestep in range(episode_length):
    action = policy.SelectAction(state, context, timestep)
    state = env.step(action)
```

### Episode Data Structure

The `episode_data` parameter in `adapt()` method contains structured demonstration data that the policy uses for few-shot adaptation. The exact format depends on the specific T2R model implementation.

**Sources:** [meta_learning/meta_policies.py:62-64](), [meta_learning/meta_policies.py:107-108]()

---

# Page: Meta-Learning Data Processing

# Meta-Learning Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta_learning/maml_model_test.py](meta_learning/maml_model_test.py)
- [meta_learning/meta_tf_models.py](meta_learning/meta_tf_models.py)
- [meta_learning/meta_tfdata.py](meta_learning/meta_tfdata.py)
- [meta_learning/preprocessors.py](meta_learning/preprocessors.py)
- [meta_learning/preprocessors_test.py](meta_learning/preprocessors_test.py)

</details>



This document covers the data processing infrastructure for meta-learning algorithms in Tensor2Robot. It explains how data is organized, transformed, and fed to meta-learning models like MAML, including the specialized preprocessors and data pipeline utilities that handle the unique requirements of meta-learning scenarios.

For information about the MAML framework itself, see [MAML Framework](#6.1). For meta-learning policies, see [Meta-Learning Policies](#6.2).

## Overview

Meta-learning algorithms require data to be organized differently than traditional supervised learning. Instead of processing individual examples, meta-learning operates on tasks, where each task contains both conditioning (support) data and inference (query) data. The meta-learning data processing system handles this transformation through specialized preprocessors and data pipeline utilities.

## Data Organization Structure

Meta-learning data processing is built around the `TrainValPair` structure, which organizes data into training and validation splits per task:

```mermaid
graph TD
    subgraph "TrainValPair Structure"
        TVP[TrainValPair] --> TRAIN["train: TensorSpecStruct"]
        TVP --> VAL["val: TensorSpecStruct"]
        TVP --> MODE["val_mode: tf.bool"]
    end
    
    subgraph "MAML Meta Structure"
        MS[MetaFeatures] --> COND["condition: TensorSpecStruct"]
        MS --> INF["inference: TensorSpecStruct"]
        COND --> CF["features: Dict[str, Tensor]"]
        COND --> CL["labels: Dict[str, Tensor]"]
        INF --> IF["features: Dict[str, Tensor]"]
    end
    
    subgraph "Meta Labels"
        ML[MetaLabels] --> ML_DICT["Dict[str, Tensor]"]
    end
    
    MS --> ML
```

Sources: [meta_learning/meta_tfdata.py:27-28](), [meta_learning/preprocessors.py:34-66]()

## Meta-Learning Preprocessors

The framework provides two main preprocessor classes for handling meta-learning data:

### MAMLPreprocessorV2

The primary preprocessor for MAML-style meta-learning that wraps a base preprocessor and transforms its outputs into meta-learning format:

```mermaid
graph LR
    subgraph "MAMLPreprocessorV2 Flow"
        BASE[base_preprocessor] --> MAML[MAMLPreprocessorV2]
        MAML --> CMF[create_meta_map_fn]
        CMF --> SPLIT[split_batch_into_condition/inference]
        SPLIT --> FLATTEN[flatten_batch_examples]
        FLATTEN --> PREPROCESS[base_preprocessor.preprocess]
        PREPROCESS --> UNFLATTEN[unflatten_batch_examples]
    end
    
    subgraph "Data Transformation"
        INPUT[Raw Features/Labels] --> BATCH[Batched Data]
        BATCH --> COND_INF[Condition + Inference Split]
        COND_INF --> META_SPEC[Meta Feature/Label Spec]
    end
```

Sources: [meta_learning/preprocessors.py:84-285]()

### FixedLenMetaExamplePreprocessor

A specialized preprocessor for handling fixed-length meta-examples that are stored as individual episodes:

| Method | Purpose | Input Format |
|--------|---------|--------------|
| `get_in_feature_specification` | Creates meta-example specs with episode indices | `"<prefix>_ep<i>/<feature_name>"` |
| `stack_intra_task_episodes` | Stacks episodes from same task | Individual episodes → Batched episodes |
| `create_metaexample_spec` | Generates specs for meta-examples | Base spec → Episode-indexed specs |

Sources: [meta_learning/preprocessors.py:341-414]()

## Data Pipeline Utilities

The `meta_tfdata` module provides essential utilities for meta-learning data processing:

### Parallel Reading and Task Sampling

```mermaid
graph TD
    subgraph "parallel_read Function"
        FP["file_patterns"] --> DS["tf.data.Dataset.from_tensor_slices"]
        DS --> SHUFFLE["shuffle filenames"]
        SHUFFLE --> MAP["filename_map_fn"]
        MAP --> BATCH["batch(num_train + num_val)"]
        BATCH --> PARSE["parse_fn"]
        PARSE --> FILTER["filter_fn (optional)"]
        FILTER --> INTERLEAVE["interleave tasks"]
    end
    
    subgraph "Task File Processing"
        TF["Task File"] --> TASK_DS["Task Dataset"]
        TASK_DS --> TASK_SHUFFLE["shuffle examples"]
        TASK_SHUFFLE --> TASK_BATCH["batch episodes"]
        TASK_BATCH --> TASK_PARSE["parse examples"]
    end
```

Sources: [meta_learning/meta_tfdata.py:31-128]()

### Data Reshaping Operations

The framework provides utilities for reshaping data between different batch organizations:

| Function | Purpose | Input Shape | Output Shape |
|----------|---------|-------------|--------------|
| `flatten_batch_examples` | Merge task and sample dimensions | `[num_tasks, num_samples, ...]` | `[num_tasks * num_samples, ...]` |
| `unflatten_batch_examples` | Separate task and sample dimensions | `[num_tasks * num_samples, ...]` | `[num_tasks, num_samples, ...]` |
| `split_train_val` | Split dataset into train/val pairs | `[num_train + num_val, ...]` | `TrainValPair` |

Sources: [meta_learning/meta_tfdata.py:130-151](), [meta_learning/meta_tfdata.py:174-220]()

## Specification Creation

Meta-learning requires specialized tensor specifications that handle the nested structure of tasks and episodes:

```mermaid
graph LR
    subgraph "Spec Creation Functions"
        BFS["Base Feature Spec"] --> CMFS["create_maml_feature_spec"]
        BLS["Base Label Spec"] --> CMLS["create_maml_label_spec"]
        CMFS --> MFS["Meta Feature Spec"]
        CMLS --> MLS["Meta Label Spec"]
        
        BFS --> CMES["create_metaexample_spec"]
        CMES --> MEES["MetaExample Spec"]
    end
    
    subgraph "Spec Structure"
        MFS --> COND_SPEC["condition: {features, labels}"]
        MFS --> INF_SPEC["inference: {features}"]
        MLS --> META_LABELS["meta_labels: Dict"]
    end
```

Sources: [meta_learning/preprocessors.py:34-81](), [meta_learning/preprocessors.py:287-312]()

## Processing Workflow

The typical meta-learning data processing workflow involves several stages:

1. **Task Organization**: Data is organized by tasks, with each task containing multiple episodes
2. **Episode Batching**: Episodes within each task are batched together
3. **Train/Val Splitting**: Episodes are split into conditioning and inference sets
4. **Meta-Mapping**: Data is transformed into meta-learning format using `create_meta_map_fn`
5. **Preprocessing**: Base preprocessor is applied to flattened data
6. **Reshaping**: Data is reshaped back to meta-learning format

### Example Usage Pattern

```python
# Create meta preprocessor
maml_preprocessor = MAMLPreprocessorV2(base_preprocessor=base_preprocessor)

# Create meta mapping function
meta_map_fn = maml_preprocessor.create_meta_map_fn(
    num_condition_samples_per_task=2,
    num_inference_samples_per_task=1
)

# Apply to dataset
dataset = dataset.batch(batch_size=3)  # condition + inference samples
dataset = dataset.map(meta_map_fn)
dataset = dataset.batch(meta_batch_size)
```

Sources: [meta_learning/maml_model_test.py:58-93]()

## Advanced Features

### Multi-Batch Operations

The framework supports vectorized operations across multiple batch dimensions using `multi_batch_apply`:

```mermaid
graph TD
    subgraph "multi_batch_apply"
        INPUTS["Multi-batch Tensors"] --> FLATTEN["merge_first_n_dims"]
        FLATTEN --> APPLY["Apply Function f"]
        APPLY --> EXPAND["expand_batch_dims"]
        EXPAND --> OUTPUTS["Multi-batch Outputs"]
    end
```

Sources: [meta_learning/meta_tfdata.py:261-282]()

### Meta-Example Stacking

For fixed-length meta-examples, the `stack_intra_task_episodes` function combines individual episode tensors:

```python
# Input: {"feature/0": tensor, "feature/1": tensor, ...}
# Output: {"feature": stacked_tensor}
```

Sources: [meta_learning/preprocessors.py:315-337]()

---

# Page: Task-Embedded Control (TEC)

# Task-Embedded Control (TEC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/tec.py](layers/tec.py)
- [preprocessors/distortion.py](preprocessors/distortion.py)

</details>



This document covers the Task-Embedded Control (TEC) system in Tensor2Robot, which provides networks for embedding task information into control policies. TEC enables robots to learn representations that encode task-relevant information from demonstrations and condition their control policies on these task embeddings.

For broader meta-learning concepts and MAML integration, see [MAML Framework](#6.1). For meta-learning policy implementations, see [Meta-Learning Policies](#6.2).

## Overview

Task-Embedded Control (TEC) is a meta-learning approach that learns to embed task information from demonstration episodes and use these embeddings to condition control policies. The system is based on the research paper at https://arxiv.org/abs/1810.03237.

The core idea is to learn task embeddings from condition episodes (demonstrations) and use these embeddings to inform inference episodes (policy execution). TEC employs contrastive learning to ensure that embeddings from the same task are similar while embeddings from different tasks are dissimilar.

```mermaid
graph TD
    subgraph "TEC Architecture"
        CE["Condition Episodes<br/>(Demonstrations)"] --> ECI["embed_condition_images"]
        ECI --> RTE["reduce_temporal_embeddings"]
        RTE --> TaskEmb["Task Embedding"]
        
        IE["Inference Episodes<br/>(Policy Execution)"] --> EFS["embed_fullstate"]
        EFS --> Policy["Control Policy"]
        
        TaskEmb --> Policy
        TaskEmb --> CL["Contrastive Loss"]
        EFS --> CL
        
        CL --> "compute_embedding_contrastive_loss"
    end
```

Sources: [layers/tec.py:16-19](), [layers/tec.py:172-257]()

## Core Embedding Functions

### Full State Embedding

The `embed_fullstate` function processes non-visual state observations (such as robot poses) into fixed-size embeddings:

```mermaid
graph LR
    FS["fullstate<br/>[N, F]"] --> FC1["Fully Connected Layers<br/>fc_layers=(100,)"]
    FC1 --> LN["Layer Normalization"]
    LN --> FC2["Final FC Layer<br/>→ embed_size"]
    FC2 --> EMB["Embedding<br/>[N, embed_size]"]
```

The function uses a configurable number of fully connected layers with ReLU activations and layer normalization between them.

Sources: [layers/tec.py:30-57]()

### Condition Image Embedding

The `embed_condition_images` function processes visual observations from demonstration episodes:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `condition_image` | Input images `[N, H, W, C]` | Required |
| `use_spatial_softmax` | Use spatial softmax for feature extraction | `True` |
| `fc_layers` | Additional fully connected layers | `None` |

The function leverages the existing vision infrastructure through `vision_layers.BuildImagesToFeaturesModel` and optionally applies additional processing layers.

Sources: [layers/tec.py:60-110]()

### Temporal Embedding Reduction

The `reduce_temporal_embeddings` function combines embeddings across the temporal dimension of episodes:

```mermaid
graph TD
    TE["temporal_embedding<br/>[N, time_dim, feature_dim]"] --> CM{"combine_mode"}
    
    CM -->|"temporal_conv"| CONV["1D Convolution<br/>conv1d_layers=(64,)"]
    CM -->|"temporal_conv_avg_after"| CONV2["1D Conv + Average"]
    CM -->|"average"| AVG["Simple Average"]
    
    CONV --> FLAT["Flatten"]
    CONV2 --> AVG2["Average Pooling"]
    AVG2 --> FC["FC Layers"]
    AVG --> FC
    FLAT --> FC
    FC --> OUT["Output<br/>[N, output_size]"]
```

Sources: [layers/tec.py:113-169]()

## Contrastive Learning

### Embedding Contrastive Loss

The `compute_embedding_contrastive_loss` function implements several contrastive learning strategies to ensure task embeddings are discriminative:

| Mode | Description | Behavior |
|------|-------------|----------|
| `default` | Standard contrastive loss | Anchor inference → condition embeddings |
| `both_directions` | Bidirectional contrastive loss | Both inf→con and con→inf |
| `reverse_direction` | Reverse contrastive loss | Anchor condition → inference embeddings |
| `cross_entropy` | Cross-entropy based loss | Temperature-scaled cosine similarity |
| `triplet` | Triplet loss | Semi-hard negative mining |

The function expects L2-normalized embeddings and uses the first task in the batch as the anchor for comparison.

Sources: [layers/tec.py:172-257]()

### Triplet Loss Implementation

The system includes a custom `cosine_triplet_semihard_loss` function that implements triplet loss using cosine distance instead of L2 distance:

```mermaid
graph TD
    EMB["Embeddings<br/>[batch_size, feature_dim]"] --> PD["cosine_pairwise_distance"]
    PD --> ADJ["Build Adjacency Matrix<br/>tf.equal(labels, labels.T)"]
    ADJ --> MASK["Semi-hard Negative Mask"]
    MASK --> NEG["Select Semi-hard Negatives"]
    NEG --> LOSS["Triplet Loss<br/>margin + d_ap - d_an"]
```

Sources: [layers/tec.py:322-383](), [layers/tec.py:298-319]()

## Integration with T2R Framework

TEC integrates with several T2R components:

```mermaid
graph TB
    subgraph "T2R Integration"
        VL["vision_layers<br/>BuildImagesToFeaturesModel"] --> TEC["TEC Networks"]
        GIN["@gin.configurable<br/>Configuration System"] --> TEC
        
        TEC --> MAML["MAML Models<br/>Meta-learning integration"]
        TEC --> DIST["Image Distortion<br/>Data augmentation"]
        
        subgraph "TEC Components"
            ECI["embed_condition_images"]
            EFS["embed_fullstate"] 
            RTE["reduce_temporal_embeddings"]
            CL["compute_embedding_contrastive_loss"]
        end
        
        TEC --> ECI
        TEC --> EFS
        TEC --> RTE
        TEC --> CL
    end
```

The TEC system is designed to be gin-configurable, allowing researchers to easily experiment with different embedding architectures and contrastive learning strategies. All main functions are decorated with `@gin.configurable` for flexible parameter tuning.

Sources: [layers/tec.py:23-28](), [layers/tec.py:60](), [layers/tec.py:113](), [layers/tec.py:172]()

## Utility Functions

The TEC module includes several utility functions for contrastive learning:

- `masked_maximum` and `masked_minimum`: Compute axis-wise extrema over selected elements using boolean masks
- `cosine_pairwise_distance`: Compute pairwise cosine distances between embeddings
- Helper functions for semi-hard negative mining in triplet loss

These utilities support the contrastive learning pipeline by enabling efficient computation of distances and selection of training examples.

Sources: [layers/tec.py:260-296](), [layers/tec.py:298-319]()

---

# Page: Vision & Perception

# Vision & Perception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/film_resnet_model.py](layers/film_resnet_model.py)
- [layers/mdn.py](layers/mdn.py)
- [layers/mdn_test.py](layers/mdn_test.py)
- [layers/resnet.py](layers/resnet.py)
- [layers/resnet_test.py](layers/resnet_test.py)
- [layers/spatial_softmax_test.py](layers/spatial_softmax_test.py)
- [layers/tec_test.py](layers/tec_test.py)
- [layers/vision_layers.py](layers/vision_layers.py)
- [meta_learning/meta_policies.py](meta_learning/meta_policies.py)
- [research/grasp2vec/resnet.py](research/grasp2vec/resnet.py)

</details>



This document covers the vision and perception components of the Tensor2Robot framework, focusing on neural network architectures and layers for processing visual inputs in robotics applications. The system provides sophisticated vision models including ResNet architectures with FiLM conditioning, spatial feature extraction, and probabilistic output decoders.

For information about specific ResNet implementations and vision model architectures, see [ResNet & Vision Models](#7.1). For details on vision processing layers and utilities, see [Vision Layers & Utilities](#7.2). For research applications using these vision components, see [BC-Z](#8.1) and [Grasp2Vec](#8.2).

## Core Vision Architecture

The T2R vision system is built around several key components that work together to process visual inputs for robotic control:

```mermaid
graph TB
    subgraph "Input Processing"
        IMG["Input Images<br/>[batch, H, W, C]"]
        PREP["Image Preprocessing<br/>& Augmentation"]
    end
    
    subgraph "Core Vision Models"
        RESNET["resnet_model()<br/>ResNet with FiLM"]
        FILM_GEN["linear_film_generator()<br/>FiLM Conditioning"]
        EMBED["Conditioning Embedding<br/>Language/Task Context"]
    end
    
    subgraph "Feature Extraction"
        CONV_FEAT["Convolutional Features<br/>[batch, h, w, channels]"]
        SPAT_SOFT["BuildSpatialSoftmax()<br/>Feature Point Extraction"]
        FEAT_PTS["Feature Points<br/>[batch, num_features*2]"]
    end
    
    subgraph "Output Processing"
        VISION_LAYERS["BuildImagesToFeaturesModel()<br/>Vision Feature Processing"]
        MDN["MDNDecoder<br/>Probabilistic Outputs"]
        POSE_MODEL["BuildImageFeaturesToPoseModel()<br/>Pose Regression"]
    end
    
    IMG --> PREP
    PREP --> RESNET
    EMBED --> FILM_GEN
    FILM_GEN --> RESNET
    RESNET --> CONV_FEAT
    CONV_FEAT --> SPAT_SOFT
    SPAT_SOFT --> FEAT_PTS
    FEAT_PTS --> POSE_MODEL
    VISION_LAYERS --> MDN
    CONV_FEAT --> VISION_LAYERS
    
    style RESNET fill:#e1f5fe
    style SPAT_SOFT fill:#fff3e0
    style MDN fill:#f3e5f5
```

**Vision Pipeline Architecture**

Sources: [layers/resnet.py:147-209](), [layers/vision_layers.py:29-159](), [layers/mdn.py:127-168](), [layers/spatial_softmax.py]()

## ResNet with FiLM Conditioning

The core vision model in T2R is based on ResNet architectures enhanced with Feature-wise Linear Modulation (FiLM) for conditional processing:

```mermaid
graph LR
    subgraph "FiLM Generation"
        COND_EMB["Conditioning Embedding<br/>Language/Task Context"]
        FILM_GEN["linear_film_generator()"]
        GAMMA_BETA["Gamma/Beta Parameters<br/>Per Block Layer"]
    end
    
    subgraph "ResNet Processing"
        INPUT_IMG["Input Images"]
        INIT_CONV["Initial Convolution<br/>initial_conv"]
        POOL1["Max Pool<br/>initial_max_pool"]
        
        BLOCK1["Block Layer 1<br/>block_layer1"]
        BLOCK2["Block Layer 2<br/>block_layer2"] 
        BLOCK3["Block Layer 3<br/>block_layer3"]
        BLOCK4["Block Layer 4<br/>block_layer4"]
        
        FINAL_POOL["Global Average Pool<br/>final_reduce_mean"]
        DENSE["Dense Layer<br/>final_dense"]
    end
    
    subgraph "FiLM Application"
        FILM_APP["_apply_film()<br/>(1+gamma)*x + beta"]
    end
    
    COND_EMB --> FILM_GEN
    FILM_GEN --> GAMMA_BETA
    
    INPUT_IMG --> INIT_CONV
    INIT_CONV --> POOL1
    POOL1 --> BLOCK1
    BLOCK1 --> BLOCK2
    BLOCK2 --> BLOCK3
    BLOCK3 --> BLOCK4
    BLOCK4 --> FINAL_POOL
    FINAL_POOL --> DENSE
    
    GAMMA_BETA --> FILM_APP
    FILM_APP --> BLOCK1
    FILM_APP --> BLOCK2
    FILM_APP --> BLOCK3
    FILM_APP --> BLOCK4
    
    style FILM_GEN fill:#fff3e0
    style FILM_APP fill:#e8f5e8
```

**ResNet with FiLM Conditioning Flow**

The `resnet_model()` function creates ResNet architectures with optional FiLM conditioning. The `linear_film_generator()` produces conditioning parameters that modulate feature maps at each block layer through the `_apply_film()` function.

Sources: [layers/resnet.py:97-143](), [layers/resnet.py:147-209](), [layers/film_resnet_model.py:108-116](), [layers/film_resnet_model.py:525-629]()

## Vision Feature Extraction Pipeline

The vision layers provide specialized processing for converting images to actionable features:

```mermaid
graph TB
    subgraph "Image Processing"
        IMG["Input Images<br/>[batch, H, W, C]"]
        CONV_BLOCKS["Convolutional Blocks<br/>filter_size, num_blocks"]
        FILM_COND["FiLM Conditioning<br/>film_output_params"]
    end
    
    subgraph "Feature Extraction"
        FEAT_MAPS["Feature Maps<br/>[batch, h, w, num_output_maps]"]
        SPAT_SOFT["BuildSpatialSoftmax()<br/>spatial_softmax"]
        FEAT_PTS["Feature Points<br/>[batch, num_output_maps*2]"]
    end
    
    subgraph "Pose Regression"
        AUX_INPUT["Auxiliary Input<br/>Robot Configuration"]
        CONCAT["Concatenation"]
        FC_LAYERS["FC Layers<br/>hidden_dim, num_layers"]
        POSE_OUT["Pose Output<br/>[batch, num_outputs]"]
        AUX_OUT["Auxiliary Output<br/>[batch, aux_output_dim]"]
    end
    
    IMG --> CONV_BLOCKS
    FILM_COND --> CONV_BLOCKS
    CONV_BLOCKS --> FEAT_MAPS
    FEAT_MAPS --> SPAT_SOFT
    SPAT_SOFT --> FEAT_PTS
    
    FEAT_PTS --> CONCAT
    AUX_INPUT --> CONCAT
    CONCAT --> FC_LAYERS
    FC_LAYERS --> POSE_OUT
    FEAT_PTS --> AUX_OUT
    
    style SPAT_SOFT fill:#fff3e0
    style FC_LAYERS fill:#e1f5fe
```

**Vision Feature Extraction Architecture**

The `BuildImagesToFeaturesModel()` processes images through convolutional blocks with optional FiLM conditioning, followed by spatial softmax for feature point extraction. The `BuildImageFeaturesToPoseModel()` then regresses from feature points to pose outputs.

Sources: [layers/vision_layers.py:29-159](), [layers/vision_layers.py:276-351](), [layers/spatial_softmax.py]()

## Spatial Softmax and Feature Points

Spatial softmax is a key component that converts convolutional feature maps into spatial attention and feature point coordinates:

| Component | Function | Input Shape | Output Shape |
|-----------|----------|-------------|--------------|
| `BuildSpatialSoftmax()` | Attention mechanism | `[batch, h, w, channels]` | `[batch, channels*2]` |
| Feature Points | Spatial coordinates | Feature maps | `[x1, x2, ..., xN, y1, y2, ..., yN]` |
| Softmax | Attention weights | Feature maps | `[batch, h, w, channels]` |

The spatial softmax layer computes expected feature locations by:
1. Applying softmax over spatial dimensions for each channel
2. Computing weighted average of spatial coordinates
3. Outputting concatenated (x, y) coordinates for each feature channel

Sources: [layers/vision_layers.py:154-156](), [layers/spatial_softmax.py]()

## Mixture Density Networks

For probabilistic outputs, T2R includes MDN (Mixture Density Network) decoders that predict mixture distributions:

```mermaid
graph LR
    subgraph "MDN Components"
        INPUT["Input Features"]
        PARAMS["predict_mdn_params()"]
        ALPHAS["Mixture Weights<br/>alphas"]
        MUS["Component Means<br/>mus"]
        SIGMAS["Component Std Dev<br/>sigmas"]
    end
    
    subgraph "Distribution Construction"
        MIX_DIST["Categorical Distribution<br/>mixture_distribution"]
        COMP_DIST["MultivariateNormalDiag<br/>components_distribution"]
        GM["MixtureSameFamily<br/>Gaussian Mixture"]
    end
    
    subgraph "Output Processing"
        MODE["gaussian_mixture_approximate_mode()"]
        SAMPLE["Distribution Sampling"]
        LOSS["Negative Log Likelihood"]
    end
    
    INPUT --> PARAMS
    PARAMS --> ALPHAS
    PARAMS --> MUS
    PARAMS --> SIGMAS
    
    ALPHAS --> MIX_DIST
    MUS --> COMP_DIST
    SIGMAS --> COMP_DIST
    
    MIX_DIST --> GM
    COMP_DIST --> GM
    
    GM --> MODE
    GM --> SAMPLE
    GM --> LOSS
    
    style GM fill:#f3e5f5
    style MODE fill:#e8f5e8
```

**MDN Architecture and Processing**

The `MDNDecoder` class provides an object-oriented interface for creating mixture density networks. It uses `predict_mdn_params()` to generate distribution parameters and `get_mixture_distribution()` to construct the mixture model.

Sources: [layers/mdn.py:75-115](), [layers/mdn.py:127-168](), [layers/mdn.py:30-73](), [layers/mdn.py:117-125]()

## Integration with Meta-Learning

The vision system integrates closely with meta-learning policies for fast adaptation to new visual tasks:

```mermaid
graph TB
    subgraph "Meta-Learning Policies"
        MAML_CEM["MAMLCEMPolicy"]
        MAML_REG["MAMLRegressionPolicy"]
        SCHEDULED["ScheduledExplorationMAMLRegressionPolicy"]
    end
    
    subgraph "Vision Processing"
        STATE["Visual State<br/>Image Observations"]
        PACK_FEAT["pack_features()"]
        VISION_NET["Vision Network<br/>ResNet + FiLM"]
        FEAT_OUT["Feature Output"]
    end
    
    subgraph "Meta-Learning Integration"
        PREV_EP["Previous Episode Data<br/>Demonstration/Context"]
        ADAPT["adapt() Method"]
        PRED["Predictor.predict()"]
        ACTION["Action Output"]
    end
    
    STATE --> PACK_FEAT
    PREV_EP --> PACK_FEAT
    PACK_FEAT --> VISION_NET
    VISION_NET --> FEAT_OUT
    FEAT_OUT --> PRED
    PRED --> ACTION
    
    PREV_EP --> ADAPT
    ADAPT --> MAML_CEM
    ADAPT --> MAML_REG
    ADAPT --> SCHEDULED
    
    style VISION_NET fill:#e1f5fe
    style ADAPT fill:#fff3e0
```

**Meta-Learning Integration with Vision**

Meta-learning policies like `MAMLCEMPolicy` and `MAMLRegressionPolicy` use vision networks to process visual states. The `pack_features()` method combines current observations with previous episode data for conditioning.

Sources: [meta_learning/meta_policies.py:40-95](), [meta_learning/meta_policies.py:98-133](), [meta_learning/meta_policies.py:167-202]()

## Research Applications

The vision system supports several research applications:

| Application | Vision Components | Key Features |
|-------------|------------------|--------------|
| **Grasp2Vec** | Modified ResNet50 | Spatial features, grasp embeddings |
| **BC-Z** | ResNet + FiLM | Language conditioning, behavior cloning |
| **VRGripper** | Meta-learning vision | Simulation environment, fast adaptation |

The `get_resnet50_spatial()` function in Grasp2Vec provides spatial features before global pooling, while BC-Z uses FiLM conditioning for language-guided manipulation.

Sources: [research/grasp2vec/resnet.py:537-559](), [research/grasp2vec/resnet.py:505-535]()

## Vision Layer Utilities

Additional utilities support the vision pipeline:

- **High-Resolution Processing**: `BuildImagesToFeaturesModelHighRes()` combines features from multiple resolutions
- **FiLM Parameter Generation**: `BuildFILMParams()` creates conditioning parameters from embeddings
- **Bias Transformation**: Learnable bias variables for improved adaptation
- **Normalization Options**: Support for batch norm, layer norm, and custom normalizers

Sources: [layers/vision_layers.py:184-274](), [layers/vision_layers.py:161-182](), [layers/vision_layers.py:324-328]()

---

# Page: ResNet & Vision Models

# ResNet & Vision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/film_resnet_model.py](layers/film_resnet_model.py)
- [layers/resnet.py](layers/resnet.py)
- [layers/resnet_test.py](layers/resnet_test.py)
- [research/grasp2vec/resnet.py](research/grasp2vec/resnet.py)

</details>



This document covers the ResNet (Residual Network) implementations in Tensor2Robot, focusing on the core vision backbone architectures used throughout the framework. The ResNet implementations provide FiLM (Feature-wise Linear Modulation) conditioning capabilities for multi-modal robotics applications.

For information about additional vision layers and utilities like spatial softmax and vision-to-pose networks, see [Vision Layers & Utilities](#7.2).

## Architecture Overview

The T2R ResNet system consists of multiple layers of abstraction, from high-level wrapper functions to low-level block implementations with optional FiLM conditioning.

```mermaid
graph TB
    subgraph "High-Level Interface"
        resnet_model["resnet_model()"]
        linear_film_generator["linear_film_generator()"]
        resnet_endpoints["resnet_endpoints()"]
    end
    
    subgraph "Core Implementation"
        Model["Model class"]
        block_layer["block_layer()"]
        _apply_film["_apply_film()"]
    end
    
    subgraph "Block Types"
        building_block_v1["_building_block_v1()"]
        building_block_v2["_building_block_v2()"]
        bottleneck_block_v1["_bottleneck_block_v1()"]
        bottleneck_block_v2["_bottleneck_block_v2()"]
    end
    
    subgraph "Specialized Variants"
        grasp2vec_resnet["get_resnet50_spatial()"]
        get_resnet_model["get_resnet_model()"]
    end
    
    resnet_model --> Model
    linear_film_generator --> _apply_film
    resnet_endpoints --> Model
    
    Model --> block_layer
    block_layer --> building_block_v1
    block_layer --> building_block_v2
    block_layer --> bottleneck_block_v1
    block_layer --> bottleneck_block_v2
    
    block_layer --> _apply_film
    
    Model --> grasp2vec_resnet
    Model --> get_resnet_model
```

**Sources:** [layers/resnet.py:97-210](), [layers/film_resnet_model.py:391-629](), [research/grasp2vec/resnet.py:505-559]()

## Core ResNet Implementation

### Main Entry Point

The `resnet_model()` function serves as the primary interface for creating ResNet models with optional FiLM conditioning:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `images` | Input image tensor [N,H,W,C] | Required |
| `is_training` | Training mode flag | Required |
| `num_classes` | Output dimension | Required |
| `resnet_size` | ResNet variant (18,34,50,101,152,200) | 50 |
| `film_generator_fn` | FiLM conditioning function | None |
| `film_generator_input` | Conditioning embedding | None |
| `return_intermediate_values` | Return endpoint dictionary | False |
| `pretrain_checkpoint` | Checkpoint path for initialization | None |

**Sources:** [layers/resnet.py:147-210]()

### ResNet Model Architecture

The `Model` class implements the core ResNet architecture with configurable block types and FiLM conditioning:

```mermaid
graph LR
    subgraph "ResNet Model Flow"
        input["Input Images"]
        initial_conv["Initial Conv"]
        initial_pool["Initial Max Pool"]
        
        subgraph "Block Layers"
            block1["Block Layer 1"]
            block2["Block Layer 2"]
            block3["Block Layer 3"]
            block4["Block Layer 4"]
        end
        
        pre_final["Pre-Final Pool"]
        global_pool["Global Average Pool"]
        dense["Final Dense"]
        output["Output Logits"]
    end
    
    subgraph "FiLM Conditioning"
        film_input["FiLM Input"]
        film_generator["film_generator_fn"]
        film_params["FiLM Parameters"]
    end
    
    input --> initial_conv
    initial_conv --> initial_pool
    initial_pool --> block1
    block1 --> block2
    block2 --> block3
    block3 --> block4
    block4 --> pre_final
    pre_final --> global_pool
    global_pool --> dense
    dense --> output
    
    film_input --> film_generator
    film_generator --> film_params
    film_params --> block1
    film_params --> block2
    film_params --> block3
    film_params --> block4
```

**Sources:** [layers/film_resnet_model.py:525-629]()

### Block Size Configurations

The framework supports standard ResNet configurations with predefined block sizes:

```python
# ResNet size to block configuration mapping
{
    18: [2, 2, 2, 2],
    34: [3, 4, 6, 3],
    50: [3, 4, 6, 3],
    101: [3, 4, 23, 3],
    152: [3, 8, 36, 3],
    200: [3, 24, 36, 3]
}
```

**Sources:** [layers/resnet.py:31-63]()

## FiLM Conditioning

### Linear FiLM Generator

The `linear_film_generator()` function creates FiLM parameters for conditioning ResNet blocks on external embeddings:

```mermaid
graph TB
    subgraph "FiLM Generation Process"
        embedding["Conditioning Embedding"]
        film_gen["linear_film_generator()"]
        
        subgraph "Block Layer Processing"
            enabled_check["Check enabled_block_layers"]
            linear_proj["Linear Projection"]
            split_params["Split into Blocks"]
        end
        
        subgraph "FiLM Parameters"
            gamma_beta["[gamma, beta] pairs"]
            film_output["FiLM Output per Block"]
        end
    end
    
    embedding --> film_gen
    film_gen --> enabled_check
    enabled_check --> linear_proj
    linear_proj --> split_params
    split_params --> gamma_beta
    gamma_beta --> film_output
```

**Sources:** [layers/resnet.py:98-144]()

### FiLM Application

The `_apply_film()` function applies FiLM conditioning to ResNet block activations:

```python
# FiLM application: (1 + gamma) * x + beta
def _apply_film(inputs, film_gamma_beta):
    if film_gamma_beta is not None:
        film_gamma_beta = tf.expand_dims(film_gamma_beta, axis=-2)
        film_gamma_beta = tf.expand_dims(film_gamma_beta, axis=-2)
        gamma, beta = tf.split(film_gamma_beta, 2, axis=-1)
        inputs = (1+gamma) * inputs + beta
    return inputs
```

**Sources:** [layers/film_resnet_model.py:108-116]()

## Block Types and Versions

### ResNet Block Variants

The framework implements four block types combining ResNet versions (v1/v2) and architectures (regular/bottleneck):

| Block Type | Description | Used For |
|------------|-------------|----------|
| `_building_block_v1` | Conv-BN-ReLU ordering | ResNet-18, ResNet-34 |
| `_building_block_v2` | BN-ReLU-Conv ordering | ResNet-18, ResNet-34 (v2) |
| `_bottleneck_block_v1` | 1x1-3x3-1x1 Conv-BN-ReLU | ResNet-50+ |
| `_bottleneck_block_v2` | 1x1-3x3-1x1 BN-ReLU-Conv | ResNet-50+ (v2) |

**Sources:** [layers/film_resnet_model.py:121-341]()

### Block Layer Construction

The `block_layer()` function creates complete layers of ResNet blocks with optional FiLM conditioning:

```mermaid
graph LR
    subgraph "Block Layer Construction"
        input_tensor["Input Tensor"]
        first_block["First Block + Projection"]
        
        subgraph "Remaining Blocks"
            block2["Block 2"]
            block3["Block 3"]
            blockN["Block N"]
        end
        
        output_tensor["Output Tensor"]
    end
    
    subgraph "FiLM Parameters"
        film_list["film_gamma_betas[i]"]
        film_0["film_gamma_betas[0]"]
        film_1["film_gamma_betas[1]"]
        film_N["film_gamma_betas[N]"]
    end
    
    input_tensor --> first_block
    first_block --> block2
    block2 --> block3
    block3 --> blockN
    blockN --> output_tensor
    
    film_list --> film_0
    film_list --> film_1
    film_list --> film_N
    
    film_0 --> first_block
    film_1 --> block2
    film_N --> blockN
```

**Sources:** [layers/film_resnet_model.py:343-389]()

## Specialized Variants

### Grasp2Vec ResNet

The Grasp2Vec research application provides specialized ResNet variants optimized for spatial feature extraction:

| Function | Purpose | Key Differences |
|----------|---------|-----------------|
| `get_resnet_model()` | Legacy Grasp2Vec ResNet | Custom pooling, truncated layers |
| `get_resnet50_spatial()` | Spatial feature extraction | No global pooling, returns spatial features |

**Sources:** [research/grasp2vec/resnet.py:505-559]()

### Checkpoint Initialization

The `resnet_init_from_checkpoint_fn()` provides checkpoint initialization excluding the final classification layer:

```python
def resnet_init_from_checkpoint_fn(checkpoint):
    assignment_map = {}
    for var in contrib_framework.get_variables(scope=resnet_scope):
        if 'dense' not in var.op.name:  # Exclude final dense layer
            name_in_ckpt = var.op.name.replace(resnet_scope, 'resnet_model/')
            assignment_map[name_in_ckpt] = var
    tf.train.init_from_checkpoint(checkpoint, assignment_map)
```

**Sources:** [layers/resnet.py:213-233]()

## Endpoint Extraction

### Intermediate Value Access

The `resnet_endpoints()` function extracts intermediate activations from trained ResNet models:

```mermaid
graph TB
    subgraph "ResNet Endpoints"
        model["ResNet Model"]
        endpoints["resnet_endpoints()"]
        
        subgraph "Available Endpoints"
            initial_conv["initial_conv"]
            initial_pool["initial_max_pool"]
            block1["block_layer1"]
            block2["block_layer2"]
            block3["block_layer3"]
            block4["block_layer4"]
            pre_final["pre_final_pool"]
            final_mean["final_reduce_mean"]
            final_dense["final_dense"]
        end
    end
    
    model --> endpoints
    endpoints --> initial_conv
    endpoints --> initial_pool
    endpoints --> block1
    endpoints --> block2
    endpoints --> block3
    endpoints --> block4
    endpoints --> pre_final
    endpoints --> final_mean
    endpoints --> final_dense
```

**Sources:** [layers/resnet.py:80-95]()

## Usage Patterns

### Basic ResNet Usage

```python
# Standard ResNet without conditioning
logits = resnet_model(
    images=input_images,
    is_training=True,
    num_classes=1000,
    resnet_size=50
)
```

### FiLM-Conditioned ResNet

```python
# ResNet with FiLM conditioning
logits = resnet_model(
    images=input_images,
    is_training=True,
    num_classes=1000,
    resnet_size=50,
    film_generator_fn=linear_film_generator,
    film_generator_input=language_embedding
)
```

### Spatial Feature Extraction

```python
# Extract spatial features for robotics
spatial_features = get_resnet50_spatial(
    images=input_images,
    is_training=True
)
```

**Sources:** [layers/resnet_test.py:28-56](), [research/grasp2vec/resnet.py:537-559]()

---

# Page: Vision Layers & Utilities

# Vision Layers & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/mdn.py](layers/mdn.py)
- [layers/mdn_test.py](layers/mdn_test.py)
- [layers/spatial_softmax_test.py](layers/spatial_softmax_test.py)
- [layers/tec.py](layers/tec.py)
- [layers/tec_test.py](layers/tec_test.py)
- [layers/vision_layers.py](layers/vision_layers.py)
- [meta_learning/meta_policies.py](meta_learning/meta_policies.py)
- [preprocessors/distortion.py](preprocessors/distortion.py)

</details>



This document covers the vision processing layers and utilities in Tensor2Robot, focusing on image feature extraction, spatial processing, and vision-based control components. These utilities provide the foundation for vision-based robotics models that can extract meaningful features from camera images and transform them into actionable representations.

For information about ResNet implementations and vision models, see [ResNet & Vision Models](#7.1). For meta-learning applications of vision components, see [Meta-Learning Framework](#6.1).

## Core Vision Processing Pipeline

The vision processing pipeline in T2R transforms raw camera images into features suitable for robotic control through a series of configurable layers and utilities.

```mermaid
flowchart TD
    subgraph "Image Input"
        IMG["Raw Images<br/>[batch, H, W, C]"]
    end
    
    subgraph "Preprocessing"
        DIST["Image Distortion<br/>maybe_distort_image_batch"]
        CROP["Image Cropping<br/>crop_image"]
        RESIZE["Image Resizing<br/>preprocess_image"]
    end
    
    subgraph "Feature Extraction"
        CONV["Convolutional Layers<br/>BuildImagesToFeaturesModel"]
        FILM["FiLM Conditioning<br/>BuildFILMParams"]
        SPATIAL["Spatial Softmax<br/>BuildSpatialSoftmax"]
    end
    
    subgraph "Feature Processing"
        FEAT["Feature to Pose<br/>BuildImageFeaturesToPoseModel"]
        MDN["Mixture Density Network<br/>MDNDecoder"]
        TEC["Task Embedding<br/>embed_condition_images"]
    end
    
    subgraph "Output"
        POSE["Pose Predictions"]
        EMBED["Feature Embeddings"]
        DIST_PARAMS["Distribution Parameters"]
    end
    
    IMG --> DIST
    DIST --> CROP
    CROP --> RESIZE
    RESIZE --> CONV
    CONV --> FILM
    FILM --> SPATIAL
    SPATIAL --> FEAT
    SPATIAL --> MDN
    SPATIAL --> TEC
    FEAT --> POSE
    MDN --> DIST_PARAMS
    TEC --> EMBED
```

Sources: [layers/vision_layers.py:1-351](), [preprocessors/distortion.py:1-142](), [layers/tec.py:60-110](), [layers/mdn.py:127-168]()

## Image Feature Extraction Models

The core vision models extract features from images through convolutional networks with optional conditioning mechanisms.

```mermaid
classDiagram
    class BuildImagesToFeaturesModel {
        +images: Tensor[batch, H, W, C]
        +filter_size: int
        +num_blocks: int
        +num_output_maps: int
        +film_output_params: Optional[Tensor]
        +use_spatial_softmax: bool
        +returns: Tensor, dict
    }
    
    class BuildFILMParams {
        +embedding: Tensor[N, embedding_size]
        +film_output_size: int
        +returns: Tensor[N, film_output_size]
    }
    
    class BuildImagesToFeaturesModelHighRes {
        +images: Tensor[batch, H, W, C]
        +filter_size: int
        +num_blocks: int
        +num_output_maps: int
        +returns: Tensor, dict
    }
    
    class BuildImageFeaturesToPoseModel {
        +expected_feature_points: Tensor
        +num_outputs: int
        +aux_input: Optional[Tensor]
        +hidden_dim: int
        +num_layers: int
        +returns: Tensor, Optional[Tensor]
    }
    
    BuildImagesToFeaturesModel --> BuildFILMParams : "uses for conditioning"
    BuildImagesToFeaturesModel --> BuildImageFeaturesToPoseModel : "features to"
    BuildImagesToFeaturesModelHighRes --> BuildImageFeaturesToPoseModel : "features to"
```

Sources: [layers/vision_layers.py:29-159](), [layers/vision_layers.py:161-182](), [layers/vision_layers.py:184-273](), [layers/vision_layers.py:276-351]()

### Primary Feature Extraction

The `BuildImagesToFeaturesModel` function creates a convolutional network that processes images through multiple conv-pool blocks with optional FiLM conditioning:

- **Input**: Images as `[batch_size, height, width, channels]` tensors
- **Architecture**: Configurable number of conv blocks with filter sizes and output maps
- **Conditioning**: Optional FiLM (Feature-wise Linear Modulation) parameters for task conditioning
- **Output**: Either spatial feature maps or spatial softmax features depending on `use_spatial_softmax`

Key parameters from [layers/vision_layers.py:30-39]():
- `filter_size`: Width and height of convolutional filters
- `num_blocks`: Number of pool-conv-conv_1x1 blocks
- `num_output_maps`: Number of output feature maps
- `film_output_params`: Optional tensor for FiLM conditioning

### High-Resolution Feature Extraction

The `BuildImagesToFeaturesModelHighRes` function provides an alternative architecture that combines features from multiple resolutions:

- **Multi-scale Features**: Combines outputs from different conv blocks at various scales
- **Upsampling**: Resizes all feature maps to the highest resolution before combining
- **Spatial Softmax**: Always applies spatial softmax to the combined features

Sources: [layers/vision_layers.py:185-273]()

## Spatial Processing Components

Spatial processing transforms convolutional features into structured representations suitable for control tasks.

```mermaid
graph TB
    subgraph "Spatial Softmax Processing"
        CONV_FEAT["Convolutional Features<br/>[batch, H, W, num_maps]"]
        SPATIAL_SOFT["BuildSpatialSoftmax<br/>spatial_softmax.py"]
        FEAT_POINTS["Feature Points<br/>[batch, num_maps * 2]"]
        SOFTMAX_WEIGHTS["Softmax Weights<br/>[batch, H, W, num_maps]"]
    end
    
    subgraph "Feature to Pose Conversion"
        AUX_INPUT["Auxiliary Input<br/>robot configuration"]
        BIAS_TRANSFORM["Bias Transform<br/>learnable bias vector"]
        FC_LAYERS["Fully Connected Layers<br/>configurable depth"]
        POSE_OUTPUT["Pose Output<br/>[batch, num_outputs]"]
        AUX_OUTPUT["Auxiliary Output<br/>[batch, aux_output_dim]"]
    end
    
    CONV_FEAT --> SPATIAL_SOFT
    SPATIAL_SOFT --> FEAT_POINTS
    SPATIAL_SOFT --> SOFTMAX_WEIGHTS
    FEAT_POINTS --> FC_LAYERS
    AUX_INPUT --> FC_LAYERS
    BIAS_TRANSFORM --> FC_LAYERS
    FC_LAYERS --> POSE_OUTPUT
    FEAT_POINTS --> AUX_OUTPUT
```

Sources: [layers/vision_layers.py:154-156](), [layers/vision_layers.py:276-351]()

### Spatial Softmax Integration

The spatial softmax layer converts spatial feature maps into expected feature point locations:

- **Input**: Feature maps from convolutional layers `[batch, H, W, num_maps]`
- **Processing**: Applies softmax across spatial dimensions for each feature map
- **Output**: Expected (x, y) coordinates for each feature map `[batch, num_maps * 2]`

The coordinate arrangement follows the pattern: `[x1, x2, ..., xN, y1, y2, ..., yN]` as documented in [layers/vision_layers.py:63-65]().

## Mixture Density Networks (MDN)

MDN components enable probabilistic output predictions with uncertainty quantification.

```mermaid
classDiagram
    class MDNDecoder {
        +num_mixture_components: int
        +__call__(params, output_size): Tensor
        +loss(labels): Tensor
        -_gm: MixtureSameFamily
    }
    
    class predict_mdn_params {
        +inputs: Tensor
        +num_alphas: int
        +sample_size: int
        +condition_sigmas: bool
        +returns: Tensor
    }
    
    class get_mixture_distribution {
        +params: Tensor
        +num_alphas: int
        +sample_size: int
        +output_mean: Optional[Tensor]
        +min_sigma: float
        +returns: MixtureSameFamily
    }
    
    class gaussian_mixture_approximate_mode {
        +gm: MixtureSameFamily
        +returns: Tensor
    }
    
    MDNDecoder --> predict_mdn_params : "uses"
    predict_mdn_params --> get_mixture_distribution : "creates"
    get_mixture_distribution --> gaussian_mixture_approximate_mode : "processed by"
```

Sources: [layers/mdn.py:75-114](), [layers/mdn.py:30-72](), [layers/mdn.py:117-125](), [layers/mdn.py:127-168]()

### MDN Parameter Prediction

The `predict_mdn_params` function generates mixture density network parameters:

- **Mixture Components**: `num_alphas` gaussian components with shared or conditioned variance
- **Parameter Structure**: Concatenated alphas (mixture weights), means, and standard deviations
- **Conditional Variance**: Optional conditioning of sigma parameters on input features

From [layers/mdn.py:95-114](), the output tensor has shape `[..., num_alphas + 2 * num_alphas * sample_size]`.

### Distribution Construction

The `get_mixture_distribution` function constructs TensorFlow Probability distributions:

- **Mixture Distribution**: Categorical distribution over mixture components
- **Component Distributions**: Multivariate normal distributions with diagonal covariance
- **Numerical Stability**: Minimum sigma value to prevent numerical issues

## Task-Embedded Control Vision Components

TEC vision components enable task-conditioned visual processing for meta-learning applications.

```mermaid
flowchart LR
    subgraph "Image Embedding"
        COND_IMG["Condition Images<br/>[N, H, W, C]"]
        EMBED_FUNC["embed_condition_images"]
        IMG_EMBED["Image Embeddings<br/>[N, embed_size]"]
    end
    
    subgraph "Temporal Processing"
        TEMP_EMBED["Temporal Embeddings<br/>[N, time_dim, feature_dim]"]
        CONV1D["1D Convolutions<br/>conv1d_layers"]
        REDUCE_FUNC["reduce_temporal_embeddings"]
        FINAL_EMBED["Final Embeddings<br/>[N, output_size]"]
    end
    
    subgraph "Contrastive Learning"
        INF_EMBED["Inference Embeddings<br/>[num_tasks, num_episodes, K]"]
        CON_EMBED["Condition Embeddings<br/>[num_tasks, num_episodes, K]"]
        CONTRAST_LOSS["compute_embedding_contrastive_loss"]
        LOSS_VALUE["Contrastive Loss"]
    end
    
    COND_IMG --> EMBED_FUNC
    EMBED_FUNC --> IMG_EMBED
    TEMP_EMBED --> CONV1D
    CONV1D --> REDUCE_FUNC
    REDUCE_FUNC --> FINAL_EMBED
    INF_EMBED --> CONTRAST_LOSS
    CON_EMBED --> CONTRAST_LOSS
    CONTRAST_LOSS --> LOSS_VALUE
```

Sources: [layers/tec.py:60-110](), [layers/tec.py:113-169](), [layers/tec.py:172-257]()

### Image Embedding for Task Conditioning

The `embed_condition_images` function processes images for task-embedded control:

- **Base Processing**: Uses `BuildImagesToFeaturesModel` for initial feature extraction
- **Spatial Processing**: Optional spatial softmax for feature point extraction
- **Post-processing**: Configurable fully connected or 1x1 convolutional layers

Key configuration from [layers/tec.py:64-75]():
- `use_spatial_softmax`: Controls whether to use spatial softmax
- `fc_layers`: Optional additional processing layers

### Temporal Embedding Reduction

The `reduce_temporal_embeddings` function combines temporal information:

- **Input**: Temporal embeddings `[N, time_dim, feature_dim]`
- **Processing**: 1D convolutions across temporal dimension
- **Reduction**: Configurable combining strategies (averaging, flattening)
- **Output**: Fixed-size embeddings `[N, output_size]`

## Image Preprocessing and Augmentation

Image preprocessing utilities handle data augmentation and input standardization.

```mermaid
graph TB
    subgraph "Distortion Functions"
        MAYBE_DIST["maybe_distort_image_batch"]
        MAYBE_FLIP["maybe_distort_and_flip_image_batch"]
        PHOTOMETRIC["ApplyPhotometricImageDistortions"]
        RANDOM_FLIP["ApplyRandomFlips"]
    end
    
    subgraph "Cropping Functions"
        CROP_IMG["crop_image"]
        RANDOM_CROP["RandomCropImages"]
        CENTER_CROP["CenterCropImages"]
    end
    
    subgraph "Main Preprocessing"
        PREPROCESS["preprocess_image"]
        CONVERT_DTYPE["convert_image_dtype"]
        RESIZE["resize_images"]
        RESHAPE["reshape operations"]
    end
    
    subgraph "Mode-based Processing"
        TRAIN_MODE["TRAIN mode"]
        EVAL_MODE["EVAL/PREDICT mode"]
    end
    
    MAYBE_DIST --> PHOTOMETRIC
    MAYBE_FLIP --> PHOTOMETRIC
    MAYBE_FLIP --> RANDOM_FLIP
    CROP_IMG --> RANDOM_CROP
    CROP_IMG --> CENTER_CROP
    PREPROCESS --> CONVERT_DTYPE
    PREPROCESS --> CROP_IMG
    PREPROCESS --> RESIZE
    PREPROCESS --> RESHAPE
    TRAIN_MODE --> RANDOM_CROP
    EVAL_MODE --> CENTER_CROP
```

Sources: [preprocessors/distortion.py:23-36](), [preprocessors/distortion.py:39-53](), [preprocessors/distortion.py:56-107](), [preprocessors/distortion.py:110-141]()

### Unified Preprocessing Pipeline

The `preprocess_image` function provides a comprehensive preprocessing pipeline:

- **Data Type Conversion**: Converts images to `tf.float32` for processing
- **Sequence Handling**: Supports both single images and image sequences
- **Mode-aware Processing**: Different behavior for training vs evaluation
- **Size Transformations**: Configurable cropping and resizing

Key parameters from [preprocessors/distortion.py:56-77]():
- `input_size`: Original image dimensions `[h, w]`
- `target_size`: Desired output dimensions `[h, w]`
- `crop_size`: Intermediate crop size for multi-stage processing
- `image_distortion_fn`: Configurable distortion function

### Training vs Evaluation Processing

The preprocessing pipeline adapts based on the training mode:

**Training Mode** ([preprocessors/distortion.py:132-135]()):
- Random cropping for data augmentation
- Photometric distortions (brightness, contrast, saturation)
- Optional random flips

**Evaluation Mode** ([preprocessors/distortion.py:137-140]()):
- Center cropping for consistent evaluation
- No distortions applied
- Deterministic processing

This mode-aware processing ensures consistent training augmentation while maintaining reproducible evaluation results.

---

# Page: Research Applications

# Research Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export_generators/default_export_generator_test.py](export_generators/default_export_generator_test.py)
- [research/bcz/model.py](research/bcz/model.py)
- [research/bcz/model_test.py](research/bcz/model_test.py)
- [research/bcz/pose_components_lib.py](research/bcz/pose_components_lib.py)
- [research/grasp2vec/grasp2vec_model.py](research/grasp2vec/grasp2vec_model.py)
- [research/grasp2vec/networks.py](research/grasp2vec/networks.py)
- [research/pose_env/pose_env_maml_models.py](research/pose_env/pose_env_maml_models.py)
- [research/pose_env/pose_env_models.py](research/pose_env/pose_env_models.py)
- [research/vrgripper/vrgripper_env_meta_models.py](research/vrgripper/vrgripper_env_meta_models.py)
- [research/vrgripper/vrgripper_env_models.py](research/vrgripper/vrgripper_env_models.py)
- [research/vrgripper/vrgripper_env_wtl_models.py](research/vrgripper/vrgripper_env_wtl_models.py)

</details>



This document covers the concrete research implementations and applications built using the Tensor2Robot (T2R) framework. These applications demonstrate how the core framework components can be composed to create specific robotics research systems, from language-conditioned behavior cloning to unsupervised grasp learning.

For information about the core framework components that these applications build upon, see [Core Framework](#2). For details about meta-learning capabilities used in several applications, see [Meta-Learning](#6).

## Research Application Architecture

The research applications in T2R follow a common architectural pattern where domain-specific models extend the core framework abstractions while leveraging shared infrastructure for training, evaluation, and deployment.

```mermaid
graph TB
    subgraph "Core T2R Framework"
        AM["AbstractT2RModel"]
        TS["TensorSpecStruct"]
        TE["train_eval_model"]
        EG["Export Generators"]
    end
    
    subgraph "Research Applications"
        BCZ["BCZModel<br/>Language-conditioned<br/>behavior cloning"]
        G2V["Grasp2VecModel<br/>Unsupervised grasp<br/>embeddings"]
        VRG["VRGripperRegressionModel<br/>Simulated manipulation"]
        POSE["PoseEnvRegressionModel<br/>Pose prediction"]
    end
    
    subgraph "Meta-Learning Extensions"
        MAML["MAMLModel"]
        TEC["VRGripperEnvTecModel<br/>Task-Embedded Control"]
        PMAML["PoseEnvRegressionModelMAML"]
    end
    
    subgraph "Specialized Components"
        FILM["ResNet + FiLM"]
        SPATIAL["Spatial Softmax"]
        MDN["MDN Decoders"]
        TRIPLET["Triplet Loss"]
    end
    
    AM --> BCZ
    AM --> G2V
    AM --> VRG
    AM --> POSE
    
    MAML --> TEC
    MAML --> PMAML
    
    BCZ --> FILM
    BCZ --> SPATIAL
    VRG --> MDN
    G2V --> TRIPLET
    
    TS --> BCZ
    TS --> G2V
    TS --> VRG
    TS --> POSE
    
    TE --> BCZ
    TE --> G2V
    TE --> VRG
    TE --> POSE
```

Sources: [research/bcz/model.py:641-711](), [research/grasp2vec/grasp2vec_model.py:136-155](), [research/vrgripper/vrgripper_env_models.py:140-178](), [research/pose_env/pose_env_models.py:231-261]()

## Application Data Flow

Research applications process different types of input data through specialized preprocessors and models, ultimately producing domain-specific outputs for robotics tasks.

```mermaid
flowchart LR
    subgraph "Input Data Types"
        IMG["Images<br/>(RGB, Depth)"]
        LANG["Language<br/>(Embeddings, Task IDs)"]
        POSE["Poses<br/>(Gripper, Object)"]
        TRAJ["Trajectories<br/>(Action sequences)"]
    end
    
    subgraph "Preprocessors"
        BCZP["BCZPreprocessor<br/>Image cropping, mixup"]
        G2VP["Grasp2VecPreprocessor<br/>Multi-image cropping"]
        VRGP["DefaultVRGripperPreprocessor<br/>Distortion, normalization"]
        POSEP["PoseEnvPreprocessor<br/>Image dtype conversion"]
    end
    
    subgraph "Models"
        BCZM["BCZModel<br/>resnet_film_network"]
        G2VM["Grasp2VecModel<br/>Embedding networks"]
        VRGM["VRGripperRegressionModel<br/>Vision + FC layers"]
        POSEM["PoseEnvRegressionModel<br/>CNN + regression"]
    end
    
    subgraph "Outputs"
        ACTIONS["Action Trajectories<br/>(xyz, quaternion, gripper)"]
        EMBED["Grasp Embeddings<br/>(pre/post/goal vectors)"]
        CONT["Continuous Control<br/>(pose predictions)"]
        QVALS["Q-Values<br/>(state-action values)"]
    end
    
    IMG --> BCZP
    LANG --> BCZP
    POSE --> BCZP
    TRAJ --> BCZP
    
    IMG --> G2VP
    IMG --> VRGP
    IMG --> POSEP
    POSE --> VRGP
    POSE --> POSEP
    
    BCZP --> BCZM
    G2VP --> G2VM
    VRGP --> VRGM
    POSEP --> POSEM
    
    BCZM --> ACTIONS
    G2VM --> EMBED
    VRGM --> CONT
    POSEM --> CONT
    POSEM --> QVALS
```

Sources: [research/bcz/model.py:69-194](), [research/grasp2vec/grasp2vec_model.py:76-132](), [research/vrgripper/vrgripper_env_models.py:40-136](), [research/pose_env/pose_env_models.py:41-88]()

## BC-Z: Language-Conditioned Behavior Cloning

BC-Z implements language-conditioned behavior cloning using ResNet with FiLM conditioning for multi-task robotics manipulation.

### Core Components

The `BCZModel` class extends `AbstractT2RModel` and supports configurable action components, multi-waypoint prediction, and language conditioning.

| Component | Class | Purpose |
|-----------|-------|---------|
| Model | `BCZModel` | Main model class for behavior cloning |
| Preprocessor | `BCZPreprocessor` | Image preprocessing and augmentation |
| Network | `resnet_film_network` | ResNet-50 with FiLM conditioning |
| Alternative Network | `spatial_softmax_network` | Spatial softmax-based architecture |

### Action Components

BC-Z uses a configurable action space defined by `ActionComponent` tuples:

```python
# (name, size, is_residual, loss_weight)
DEFAULT_ACTION_COMPONENTS = [
    ('xyz', 3, True, 100.),
    ('quaternion', 4, False, 10.),
    ('target_close', 1, False, 1.),
]
```

### Language Conditioning

The model supports two conditioning modes:
- `ONEHOT_TASKID`: One-hot encoded task identifiers
- `LANGUAGE_EMBEDDING`: 512-dimensional sentence embeddings

```mermaid
graph LR
    subgraph "Language Conditioning"
        TASKID["subtask_id<br/>One-hot encoding"]
        LANGEMB["sentence_embedding<br/>512-dim vector"]
    end
    
    subgraph "Vision Processing"
        IMG["image<br/>100x100x3"]
        RESNET["ResNet-50"]
        FILM["FiLM Conditioning"]
    end
    
    subgraph "Action Prediction"
        MLP["Multi-Head MLP"]
        ACTIONS["Action Components<br/>xyz, quaternion, gripper"]
    end
    
    TASKID --> FILM
    LANGEMB --> FILM
    IMG --> RESNET
    RESNET --> FILM
    FILM --> MLP
    MLP --> ACTIONS
```

Sources: [research/bcz/model.py:641-711](), [research/bcz/model.py:244-285](), [research/bcz/pose_components_lib.py:29-34]()

## Grasp2Vec: Unsupervised Grasp Embeddings

Grasp2Vec learns visual embeddings for grasp understanding using triplet learning on pregrasp, postgrasp, and goal images.

### Model Architecture

The `Grasp2VecModel` processes three image types through shared ResNet-50 encoders:

| Image Type | Purpose | Processing |
|------------|---------|------------|
| Pregrasp | Scene before grasp | ResNet-50 → spatial features |
| Postgrasp | Scene after grasp | ResNet-50 → spatial features |
| Goal | Target scene state | ResNet-50 → spatial features |

### Embedding Learning

The model uses unsupervised learning with configurable loss functions:

```python
embedding_loss_fn = losses.NPairsLoss  # or losses.TripletLoss
```

The loss encourages pregrasp and goal embeddings to be similar, while postgrasp embeddings are pushed away.

```mermaid
graph TB
    subgraph "Input Images"
        PRE["pregrasp_image<br/>472x472x3"]
        POST["postgrasp_image<br/>472x472x3"]
        GOAL["goal_image<br/>472x472x3"]
    end
    
    subgraph "Embedding Networks"
        SCENE["Scene Encoder<br/>ResNet-50"]
        GOALENC["Goal Encoder<br/>ResNet-50"]
    end
    
    subgraph "Embeddings"
        PREV["pre_vector"]
        POSTV["post_vector"]
        GOALV["goal_vector"]
        PRES["pre_spatial"]
        POSTS["post_spatial"]
        GOALS["goal_spatial"]
    end
    
    subgraph "Loss Computation"
        LOSS["NPairsLoss<br/>Triplet Learning"]
    end
    
    PRE --> SCENE
    POST --> SCENE
    GOAL --> GOALENC
    
    SCENE --> PREV
    SCENE --> POSTV
    SCENE --> PRES
    SCENE --> POSTS
    GOALENC --> GOALV
    GOALENC --> GOALS
    
    PREV --> LOSS
    POSTV --> LOSS
    GOALV --> LOSS
```

Sources: [research/grasp2vec/grasp2vec_model.py:136-155](), [research/grasp2vec/grasp2vec_model.py:180-217](), [research/grasp2vec/networks.py:24-42]()

## VRGripper Environment

The VRGripper environment provides a simulated manipulation testbed with support for both standard and meta-learning models.

### Model Variants

| Model Class | Purpose | Meta-Learning |
|-------------|---------|---------------|
| `VRGripperRegressionModel` | Basic regression model | No |
| `VRGripperEnvTecModel` | Task-Embedded Control | Yes |
| `VRGripperEnvRegressionModelMAML` | MAML-based adaptation | Yes |
| `VRGripperEnvSimpleTrialModel` | Simple trial learning | Yes |

### Task-Embedded Control (TEC)

The `VRGripperEnvTecModel` implements Task-Embedded Control networks that learn task embeddings for rapid adaptation:

```python
def _embed_episode(self, episode_data):
    """Produces embeddings from episode data."""
    image_embedding = meta_tfdata.multi_batch_apply(
        tec.embed_condition_images, 3,
        episode_data.features.image,
        'image_embedding')
    embedding = meta_tfdata.multi_batch_apply(
        tec.reduce_temporal_embeddings, 2,
        image_embedding, self._fc_embed_size, 'fc_reduce')
    return tf.math.l2_normalize(embedding, axis=-1)
```

### Meta-Learning Data Flow

```mermaid
graph TB
    subgraph "Episode Data"
        DEMO["Demonstration<br/>Episodes"]
        TRIAL["Trial<br/>Episodes"]
    end
    
    subgraph "Feature Packing"
        PACK["pack_vrgripper_meta_features"]
        COND["condition/features"]
        INF["inference/features"]
    end
    
    subgraph "Model Processing"
        EMBED["Episode Embedding<br/>TEC networks"]
        ADAPT["Policy Adaptation<br/>MAML gradients"]
    end
    
    subgraph "Outputs"
        ACTION["Action Prediction"]
        LOSS["Adaptation Loss"]
    end
    
    DEMO --> PACK
    TRIAL --> PACK
    PACK --> COND
    PACK --> INF
    
    COND --> EMBED
    EMBED --> ADAPT
    INF --> ADAPT
    
    ADAPT --> ACTION
    ADAPT --> LOSS
```

Sources: [research/vrgripper/vrgripper_env_models.py:140-194](), [research/vrgripper/vrgripper_env_meta_models.py:117-135](), [research/vrgripper/vrgripper_env_meta_models.py:234-244]()

## PoseEnv: Pose Prediction

The PoseEnv application focuses on pose prediction tasks, supporting both regression and critic models with optional meta-learning capabilities.

### Model Types

| Model Class | Type | Purpose |
|-------------|------|---------|
| `PoseEnvRegressionModel` | Regression | Direct pose prediction |
| `PoseEnvContinuousMCModel` | Critic | Q-value estimation |
| `PoseEnvRegressionModelMAML` | Meta-learning | Few-shot adaptation |

### Architecture

The regression model uses a CNN-based architecture for pose prediction:

```python
def a_func(self, features, scope, mode, **kwargs):
    """State to action regression function."""
    image = tf.image.convert_image_dtype(features.state, tf.float32)
    with tf.variable_scope(scope, reuse=reuse, use_resource=True):
        feature_points, _ = vision_layers.BuildImagesToFeaturesModel(
            image, is_training=is_training)
        estimated_pose, _ = vision_layers.BuildImageFeaturesToPoseModel(
            feature_points, num_outputs=self._action_size)
    return {'inference_output': estimated_pose}
```

### Meta-Learning Integration

The MAML variant enables few-shot learning for new pose prediction tasks:

```mermaid
graph LR
    subgraph "Input Processing"
        STATE["state<br/>64x64x3 image"]
        CONTEXT["prev_episode_data<br/>Demonstration"]
    end
    
    subgraph "Feature Extraction"
        CNN["CNN Layers<br/>vision_layers"]
        FEAT["feature_points"]
    end
    
    subgraph "Meta-Learning"
        MAML["MAML Adaptation<br/>Inner/outer loops"]
        ADAPT["Task Adaptation"]
    end
    
    subgraph "Output"
        POSE["estimated_pose<br/>2D coordinates"]
        REWARD["reward<br/>Success signal"]
    end
    
    STATE --> CNN
    CONTEXT --> MAML
    CNN --> FEAT
    FEAT --> MAML
    MAML --> ADAPT
    ADAPT --> POSE
    ADAPT --> REWARD
```

Sources: [research/pose_env/pose_env_models.py:231-261](), [research/pose_env/pose_env_models.py:268-318](), [research/pose_env/pose_env_maml_models.py:28-49]()

## Common Patterns and Utilities

### Vision Processing

All research applications leverage common vision processing utilities:

- `vision_layers.BuildImagesToFeaturesModel`: Converts images to feature representations
- `vision_layers.BuildImageFeaturesToPoseModel`: Maps features to pose predictions
- Spatial softmax for feature point extraction
- ResNet architectures with optional FiLM conditioning

### Data Preprocessing

Research applications use specialized preprocessors:

- Image cropping and resizing
- Data augmentation (mixup, cutout)
- Dtype conversions (uint8 → float32)
- Multi-modal input handling

### Export and Deployment

All applications inherit export capabilities through the core framework:

- `SavedModel` export for inference
- TensorFlow Serving compatibility
- Flexible input receivers for different deployment scenarios

Sources: [research/bcz/model.py:197-241](), [research/grasp2vec/grasp2vec_model.py:113-132](), [research/vrgripper/vrgripper_env_models.py:103-136](), [research/pose_env/pose_env_models.py:79-88]()

---

# Page: BC-Z: Language-Conditioned Behavior Cloning

# BC-Z: Language-Conditioned Behavior Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [layers/bcz_networks.py](layers/bcz_networks.py)
- [research/bcz/README.md](research/bcz/README.md)
- [research/bcz/configs/common_imagedistortions.gin](research/bcz/configs/common_imagedistortions.gin)
- [research/bcz/configs/common_imports.gin](research/bcz/configs/common_imports.gin)
- [research/bcz/configs/run_train_bc_gtcond_trajectory.gin](research/bcz/configs/run_train_bc_gtcond_trajectory.gin)
- [research/bcz/configs/run_train_bc_langcond_trajectory.gin](research/bcz/configs/run_train_bc_langcond_trajectory.gin)
- [research/bcz/model.py](research/bcz/model.py)
- [research/bcz/model_test.py](research/bcz/model_test.py)
- [research/bcz/pose_components_lib.py](research/bcz/pose_components_lib.py)

</details>



## Purpose and Scope

BC-Z is a language-conditioned behavior cloning system that enables robots to learn manipulation skills from demonstrations and generalize to new tasks specified through natural language instructions. This document covers the BC-Z implementation within the Tensor2Robot framework, including the model architecture, data pipeline, training procedures, and configuration system.

For general information about the T2R model framework and abstractions, see [Model Interface & Abstractions](#2.1). For details about vision processing components, see [Vision & Perception](#7). For meta-learning capabilities that can be combined with BC-Z, see [Meta-Learning](#6).

## Architecture Overview

The BC-Z system extends the T2R framework with language-conditioned behavior cloning capabilities. The core architecture consists of vision processing, language conditioning, and action prediction components.

### BC-Z Framework Integration

```mermaid
graph TB
    subgraph "T2R Framework"
        AM[AbstractT2RModel]
        IG[Input Generators]
        PP[Preprocessors]
    end
    
    subgraph "BC-Z Implementation"
        BCZModel[BCZModel]
        BCZPreprocessor[BCZPreprocessor]
        
        subgraph "Network Functions"
            SSN[spatial_softmax_network]
            RFN[resnet_film_network]
            PSN[predict_stop_network]
        end
        
        subgraph "Action Components"
            PC[pose_components_lib]
            AC[ActionComponent]
            SC[StateComponent]
        end
        
        subgraph "Network Layers"
            MHMLP[MultiHeadMLP]
            VL[vision_layers]
            BN[bcz_networks]
        end
    end
    
    AM --> BCZModel
    PP --> BCZPreprocessor
    BCZModel --> SSN
    BCZModel --> RFN
    BCZModel --> PSN
    BCZModel --> PC
    PC --> AC
    PC --> SC
    SSN --> VL
    RFN --> VL
    MHMLP --> BN
    RFN --> MHMLP
```

Sources: [research/bcz/model.py:641-711](), [research/bcz/pose_components_lib.py:23-34](), [layers/bcz_networks.py:106-146]()

### Conditioning Modes

BC-Z supports two conditioning modes for task specification:

```mermaid
graph LR
    subgraph "Input Modalities"
        TID[Task ID]
        LE[Language Embedding]
    end
    
    subgraph "Conditioning Modes"
        OH[ConditionMode.ONEHOT_TASKID]
        LEM[ConditionMode.LANGUAGE_EMBEDDING]
    end
    
    subgraph "Processing"
        OHE[tf.one_hot]
        EMBED[sentence_embedding]
    end
    
    subgraph "Network Conditioning"
        CI[condition_input]
        FILM[FiLM Generator]
        CONCAT[Concatenation]
    end
    
    TID --> OH
    LE --> LEM
    OH --> OHE
    LEM --> EMBED
    OHE --> CI
    EMBED --> CI
    CI --> FILM
    CI --> CONCAT
```

Sources: [research/bcz/model.py:62-66](), [research/bcz/model.py:856-863]()

## Model Components

### BCZModel Class

The `BCZModel` class is the primary model implementation that extends `AbstractT2RModel` to provide behavior cloning with language conditioning.

| Component | Type | Purpose |
|-----------|------|---------|
| `state_components` | `List[StateComponent]` | Auxiliary state inputs for policy conditioning |
| `action_components` | `List[ActionComponent]` | Output action predictions |
| `network_fn` | `Callable` | Vision network function (spatial_softmax or resnet_film) |
| `cond_modality` | `ConditionMode` | Task conditioning mode (onehot or language) |
| `num_waypoints` | `int` | Number of future waypoints to predict |
| `predict_stop` | `bool` | Whether to predict stop states |

Sources: [research/bcz/model.py:641-711]()

### BCZPreprocessor Class

The `BCZPreprocessor` handles image preprocessing and data augmentation for BC-Z training.

```mermaid
graph LR
    subgraph "Input Processing"
        RAW[Raw Image 512x640]
        CROP[Crop to crop_size]
        RESIZE[Resize to image_size]
        JPEG[JPEG Decode]
    end
    
    subgraph "Augmentation"
        MIXUP[Mixup Regularization]
        CUTOUT[Cutout Augmentation]
        DIST[distortion.preprocess_image]
    end
    
    subgraph "Gripper Processing"
        BIN[Binarize Gripper]
        RESCALE[Rescale Gripper]
        THRESH[GRIPPER_CLOSE_FRACTION_TO_OPEN_GRIPPER]
    end
    
    RAW --> CROP
    CROP --> RESIZE
    RESIZE --> JPEG
    JPEG --> DIST
    DIST --> MIXUP
    MIXUP --> CUTOUT
    DIST --> BIN
    BIN --> RESCALE
    RESCALE --> THRESH
```

Sources: [research/bcz/model.py:68-195](), [research/bcz/model.py:58-60]()

### Network Functions

BC-Z provides two main network architectures:

#### Spatial Softmax Network
```mermaid
graph TB
    IMG[features.image] --> VL[vision_layers.BuildImagesToFeaturesModel]
    VL --> FP[feature_points]
    CI[condition_input] --> CONCAT[tf.concat]
    FP --> CONCAT
    CONCAT --> POSE[vision_layers.BuildImageFeaturesToPoseModel]
    POSE --> OUT[network_output_dict]
```

#### ResNet FiLM Network
```mermaid
graph TB
    IMG[features.image] --> RESNET[resnet.resnet_model]
    CI[condition_input] --> FILM[film_generator_fn]
    FILM --> RESNET
    RESNET --> NET[final_reduce_mean]
    NET --> MHMLP[MultiHeadMLP]
    MHMLP --> HEADS[action_components]
    RESNET --> STATE[block_layer3]
    STATE --> FEATURES[state_features]
```

Sources: [research/bcz/model.py:197-242](), [research/bcz/model.py:244-286]()

## Data Pipeline

### Feature Specifications

BC-Z defines hierarchical feature specifications for training and inference:

```mermaid
graph TB
    subgraph "Feature Specifications"
        FS[get_feature_specification]
        
        subgraph "Image Features"
            IMG[features.image]
            ORIG[features.original_image]
        end
        
        subgraph "Present State"
            PRESENT[features.present]
            POSE[present pose components]
        end
        
        subgraph "Conditioning"
            TASK[features.subtask_id]
            LANG[features.sentence_embedding]
            USER[features.user_id]
        end
        
        subgraph "Optional Features"
            CAM[features.camera_intrinsics]
            CAMPOSE[features.camera_pose_base]
        end
    end
    
    FS --> IMG
    FS --> ORIG
    FS --> PRESENT
    FS --> TASK
    FS --> LANG
    FS --> USER
    FS --> CAM
    FS --> CAMPOSE
    PRESENT --> POSE
```

Sources: [research/bcz/model.py:737-793]()

### Label Specifications

```mermaid
graph TB
    subgraph "Label Specifications"
        LS[get_label_specification]
        
        subgraph "Future Actions"
            FUTURE[labels.future]
            AC[action_components]
        end
        
        subgraph "Optional Labels"
            STOP[labels.future.stop_state]
            TOKEN[labels.future.stop_token]
        end
    end
    
    LS --> FUTURE
    FUTURE --> AC
    LS --> STOP
    LS --> TOKEN
```

Sources: [research/bcz/model.py:795-812]()

### Action and State Components

The system uses typed tuples to define action and state components:

| Component Type | Fields | Purpose |
|---------------|---------|---------|
| `ActionComponent` | `(name, size, is_residual, weight)` | Defines action output parameters |
| `StateComponent` | `(name, size, is_residual)` | Defines state input parameters |

Default action components:
- `xyz`: 3D position (residual, weight=100.0)
- `quaternion`: 4D orientation (absolute, weight=10.0)  
- `target_close`: Gripper state (absolute, weight=1.0)

Sources: [research/bcz/pose_components_lib.py:21-34]()

## Training and Inference

### Training Pipeline

```mermaid
graph TB
    subgraph "Training Flow"
        FEAT[features] --> INF[inference_network_fn]
        LAB[labels] --> TRAIN[model_train_fn]
        INF --> NET[network_output_dict]
        NET --> TRAIN
        TRAIN --> LOSS[training_outputs]
        
        subgraph "Loss Components"
            POSE[pose losses]
            QUAT[quaternion_penalty]
            STOP[stop_state_loss]
            REG[regularization_losses]
        end
        
        LOSS --> POSE
        LOSS --> QUAT
        LOSS --> STOP
        LOSS --> REG
    end
```

Sources: [research/bcz/model.py:847-895](), [research/bcz/model.py:475-586]()

### Inference Pipeline

```mermaid
graph TB
    subgraph "Inference Flow"
        NET[network_output_dict] --> INF[infer_outputs]
        FEAT[features] --> INF
        
        subgraph "Output Processing"
            XYZ[xyz processing]
            QUAT[quaternion normalization]
            GRIP[gripper sigmoid]
            TRAJ[action_trajectory]
        end
        
        INF --> XYZ
        INF --> QUAT
        INF --> GRIP
        INF --> TRAJ
    end
```

Sources: [research/bcz/model.py:321-459]()

### Loss Functions

BC-Z supports multiple loss functions for different action components:

| Loss Type | Components | Function |
|-----------|------------|----------|
| `huber` | xyz, quaternion, joints | `tf.losses.huber_loss` |
| `mse` | xyz, quaternion, joints | `tf.losses.mean_squared_error` |
| `log_loss` | target_close, stop_token | `tf.losses.log_loss` |
| `softmax_cross_entropy` | stop_state | `compute_stop_state_loss` |

Sources: [research/bcz/model.py:502-517](), [research/bcz/model.py:462-473]()

## Configuration

### Training Configuration

BC-Z uses Gin configuration files to specify training parameters:

```mermaid
graph TB
    subgraph "Configuration Files"
        BASE[common_imports.gin]
        IMG[common_imagedistortions.gin]
        GT[run_train_bc_gtcond_trajectory.gin]
        LANG[run_train_bc_langcond_trajectory.gin]
    end
    
    subgraph "Key Parameters"
        BATCH[TRAIN_BATCH_SIZE]
        LEARN[LEARNING_RATE]
        WAYP[NUM_WAYPOINTS]
        COMP[ACTION_COMPONENTS]
        NET[network_fn]
        COND[cond_modality]
    end
    
    BASE --> GT
    IMG --> GT
    GT --> LANG
    GT --> BATCH
    GT --> LEARN
    GT --> WAYP
    GT --> COMP
    GT --> NET
    LANG --> COND
```

Sources: [research/bcz/configs/run_train_bc_gtcond_trajectory.gin:1-106](), [research/bcz/configs/run_train_bc_langcond_trajectory.gin:1-30]()

### Model Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `image_size` | `(100, 100)` | Input image dimensions |
| `num_waypoints` | `1` | Number of future waypoints |
| `network_fn` | `resnet_film_network` | Vision network architecture |
| `cond_modality` | `ONEHOT_TASKID` | Task conditioning mode |
| `predict_stop` | `False` | Enable stop state prediction |
| `task_embedding_noise_std` | `0.1` | Noise added to task embeddings |

Sources: [research/bcz/model.py:644-688]()

---

# Page: Grasp2Vec: Grasp Embedding Learning

# Grasp2Vec: Grasp Embedding Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/variable_logger_hook.py](hooks/variable_logger_hook.py)
- [research/grasp2vec/grasp2vec_model.py](research/grasp2vec/grasp2vec_model.py)
- [research/grasp2vec/losses.py](research/grasp2vec/losses.py)
- [research/grasp2vec/networks.py](research/grasp2vec/networks.py)
- [research/grasp2vec/visualization.py](research/grasp2vec/visualization.py)
- [research/pose_env/pose_env_maml_models.py](research/pose_env/pose_env_maml_models.py)
- [research/pose_env/pose_env_models.py](research/pose_env/pose_env_models.py)

</details>



## Purpose and Scope

This document covers the Grasp2Vec system for learning grasp embeddings in an unsupervised manner. Grasp2Vec learns dense vector representations of visual scenes and objects to enable grasp-related reasoning through vector arithmetic. The system trains on triplets of pregrasp scenes, postgrasp scenes, and goal objects to learn embeddings where `pregrasp - postgrasp = goal`.

For information about the broader T2R model framework that Grasp2Vec extends, see [Core Framework](#2). For general vision processing utilities, see [Vision & Perception](#7).

## System Architecture

Grasp2Vec implements an unsupervised learning approach for grasp embeddings using the T2R framework. The system processes three types of images through shared embedding networks and enforces geometric relationships between their embeddings.

### Core Model Architecture

```mermaid
graph TB
    subgraph "Input Images"
        PI["pregrasp_image<br/>Scene before grasp"]
        PGI["postgrasp_image<br/>Scene after grasp"]
        GI["goal_image<br/>Target object"]
    end
    
    subgraph "Preprocessing"
        GVP["Grasp2VecPreprocessor<br/>Crops, augments, normalizes"]
    end
    
    subgraph "Embedding Networks"
        SE["Scene Embedding<br/>networks.Embedding<br/>scope='scene'"]
        GE["Goal Embedding<br/>networks.Embedding<br/>scope='goal'"]
    end
    
    subgraph "Embeddings"
        PRE["pre_vector<br/>pre_spatial"]
        POST["post_vector<br/>post_spatial"]
        GOAL["goal_vector<br/>goal_spatial"]
    end
    
    subgraph "Loss Functions"
        NP["NPairsLoss"]
        TL["TripletLoss"]
        EMB["Embedding Loss<br/>pre - post = goal"]
    end
    
    PI --> GVP
    PGI --> GVP
    GI --> GVP
    
    GVP --> SE
    GVP --> GE
    
    SE --> PRE
    SE --> POST
    GE --> GOAL
    
    PRE --> EMB
    POST --> EMB
    GOAL --> EMB
    
    EMB --> NP
    EMB --> TL
```

Sources: [research/grasp2vec/grasp2vec_model.py:136-241](), [research/grasp2vec/networks.py:24-42]()

### Grasp2VecModel Implementation

The `Grasp2VecModel` class extends `AbstractT2RModel` and implements the core learning system:

```mermaid
graph TB
    subgraph "Grasp2VecModel"
        GVM["Grasp2VecModel<br/>extends AbstractT2RModel"]
        
        subgraph "Key Methods"
            IFN["inference_network_fn()<br/>Forward pass through embeddings"]
            MTF["model_train_fn()<br/>Computes embedding loss"]
            AS["add_summaries()<br/>Visualization summaries"]
        end
        
        subgraph "Configuration"
            SS["_scene_size<br/>Height, width of scene images"]
            GS["_goal_size<br/>Height, width of goal images"]
            ELF["_embedding_loss_fn<br/>NPairsLoss or TripletLoss"]
        end
    end
    
    subgraph "Preprocessor"
        GVP2["Grasp2VecPreprocessor<br/>default_preprocessor_cls"]
        
        subgraph "Preprocessing Steps"
            CROP["Crop images<br/>maybe_crop_images()"]
            AUG["Data augmentation<br/>Random flip, normalize"]
        end
    end
    
    GVM --> IFN
    GVM --> MTF
    GVM --> AS
    GVM --> SS
    GVM --> GS
    GVM --> ELF
    
    GVM --> GVP2
    GVP2 --> CROP
    GVP2 --> AUG
```

Sources: [research/grasp2vec/grasp2vec_model.py:76-133](), [research/grasp2vec/grasp2vec_model.py:180-241]()

## Embedding Network Architecture

The embedding network processes images through a ResNet50 backbone to produce both global vector embeddings and spatial feature maps.

### Network Components

| Component | Function | Output |
|-----------|----------|---------|
| `networks.Embedding` | Main embedding function | `(summed_embeddings, spatial_maps)` |
| `resnet.get_resnet50_spatial` | ResNet50 backbone | Spatial feature maps |
| Global pooling | `tf.reduce_mean` over spatial dims | Dense vector embedding |

### Embedding Function Flow

```mermaid
graph LR
    subgraph "networks.Embedding"
        IMG["Input Image<br/>Batch x H x W x 3"]
        RN["resnet.get_resnet50_spatial<br/>ResNet50 backbone"]
        RELU["tf.nn.relu<br/>Activation"]
        POOL["tf.reduce_mean<br/>Global average pooling"]
        
        subgraph "Outputs"
            VEC["Vector Embedding<br/>Batch x D"]
            SPATIAL["Spatial Maps<br/>Batch x H' x W' x D"]
        end
    end
    
    IMG --> RN
    RN --> RELU
    RELU --> POOL
    RELU --> SPATIAL
    POOL --> VEC
```

Sources: [research/grasp2vec/networks.py:24-42]()

## Loss Functions

Grasp2Vec implements several loss functions that enforce the relationship `pregrasp - postgrasp = goal` between embeddings.

### NPairsLoss (Default)

The primary loss function uses n-pairs loss in both directions:

```mermaid
graph TB
    subgraph "NPairsLoss Implementation"
        PRE["pregrasp_embedding"]
        POST["postgrasp_embedding"]
        GOAL["goal_embedding"]
        
        DIFF["pair_a = pregrasp - postgrasp"]
        GOALB["pair_b = goal_embedding"]
        
        LABELS["labels = tf.range(batch_size)"]
        
        L1["loss_1 = npairs_loss(labels, pair_a, pair_b)"]
        L2["loss_2 = npairs_loss(labels, pair_b, pair_a)"]
        
        TOTAL["total_loss = loss_1 + loss_2"]
    end
    
    PRE --> DIFF
    POST --> DIFF
    GOAL --> GOALB
    
    DIFF --> L1
    GOALB --> L1
    GOALB --> L2
    DIFF --> L2
    
    L1 --> TOTAL
    L2 --> TOTAL
```

### Alternative Loss Functions

| Loss Function | Description | Use Case |
|---------------|-------------|----------|
| `TripletLoss` | Semi-hard mining triplet loss | Alternative to NPairs |
| `L2ArithmeticLoss` | Direct L2 distance on arithmetic | Simple baseline |
| `CosineArithmeticLoss` | Cosine distance on normalized embeddings | Angle-based similarity |

Sources: [research/grasp2vec/losses.py:159-185](), [research/grasp2vec/losses.py:55-77]()

## Visualization and Monitoring

Grasp2Vec includes comprehensive visualization tools for monitoring training and understanding learned embeddings.

### Visualization Components

```mermaid
graph TB
    subgraph "Visualization System"
        VIZ["visualization.py"]
        
        subgraph "Core Functions"
            HMS["add_heatmap_summary<br/>Goal-scene attention maps"]
            ASS["add_spatial_softmax<br/>Keypoint visualization"]
            PD["plot_distances<br/>Embedding distance metrics"]
        end
        
        subgraph "Rendering"
            NPR["np_render_keypoints<br/>Overlay keypoints on images"]
            GSV["get_softmax_viz<br/>Arrange softmax maps in grid"]
            TPT["tf_put_text<br/>Add text annotations"]
        end
    end
    
    subgraph "Model Integration"
        AS2["Grasp2VecModel.add_summaries<br/>Called during training"]
        
        subgraph "Generated Summaries"
            IMG["tf.summary.image<br/>Input images"]
            HEAT["Heatmap summaries<br/>Goal-pregrasp attention"]
            SOFT["Spatial softmax<br/>Keypoint locations"]
        end
    end
    
    VIZ --> HMS
    VIZ --> ASS
    VIZ --> PD
    VIZ --> NPR
    VIZ --> GSV
    VIZ --> TPT
    
    AS2 --> IMG
    AS2 --> HEAT
    AS2 --> SOFT
    
    HMS --> HEAT
    ASS --> SOFT
```

### Key Visualization Metrics

The system tracks several important metrics during training:

| Metric | Purpose | Implementation |
|--------|---------|----------------|
| `correct_distances` | Distance between `pregrasp - (goal + postgrasp)` | `plot_distances()` |
| `goal_cosine_similarity` | Similarity between adjacent goal embeddings | Cosine similarity histogram |
| `goal_pregrasp_map` | Attention heatmap of goal on pregrasp scene | `add_heatmap_summary()` |
| Embedding norms | Size of embedding vectors | Histogram summaries |

Sources: [research/grasp2vec/visualization.py:55-71](), [research/grasp2vec/visualization.py:73-92](), [research/grasp2vec/grasp2vec_model.py:219-241]()

## Data Specifications

Grasp2Vec defines specific tensor specifications for the three input image types:

### Feature Specifications

```mermaid
graph TB
    subgraph "Input Features"
        FSPEC["get_feature_specification()"]
        
        subgraph "Image Specs"
            PREG["pregrasp_image<br/>TensorSpec(scene_size + (3,))"]
            POSTG["postgrasp_image<br/>TensorSpec(scene_size + (3,))"]
            GOALG["goal_image<br/>TensorSpec(goal_size + (3,))"]
        end
        
        subgraph "Properties"
            DTYPE["dtype=tf.float32"]
            FORMAT["data_format='jpeg'"]
            NAMES["Specific names for each image type"]
        end
    end
    
    subgraph "Label Specifications"
        LSPEC["get_label_specification()"]
        EMPTY["TensorSpecStruct()<br/>Empty - unsupervised learning"]
    end
    
    FSPEC --> PREG
    FSPEC --> POSTG
    FSPEC --> GOALG
    
    PREG --> DTYPE
    POSTG --> DTYPE
    GOALG --> DTYPE
    
    PREG --> FORMAT
    POSTG --> FORMAT
    GOALG --> FORMAT
```

### Preprocessing Pipeline

The `Grasp2VecPreprocessor` handles image preprocessing:

| Step | Function | Purpose |
|------|----------|---------|
| Shape declaration | `_transform_in_feature_specification()` | Declares raw image shapes (512x640x3) |
| Cropping | `maybe_crop_images()` | Crops to target size with random offsets |
| Augmentation | Random flip left/right, up/down | Training-time data augmentation |
| Normalization | `tf.image.convert_image_dtype()` | Convert uint8 to float32 |

Sources: [research/grasp2vec/grasp2vec_model.py:157-174](), [research/grasp2vec/grasp2vec_model.py:100-132]()

## Training Integration

Grasp2Vec integrates with the T2R training infrastructure through standard interfaces:

### Training Flow

```mermaid
graph LR
    subgraph "T2R Training Pipeline"
        IG["Input Generators<br/>Load image triplets"]
        PREP["Grasp2VecPreprocessor<br/>Crop and augment"]
        MODEL["Grasp2VecModel<br/>Forward pass"]
        LOSS["Embedding Loss<br/>NPairs or Triplet"]
        OPT["Optimizer<br/>Standard T2R optimizers"]
    end
    
    subgraph "Grasp2Vec Specifics"
        TRIP["Image Triplets<br/>pregrasp, postgrasp, goal"]
        EMB["Embedding Networks<br/>Shared ResNet50"]
        ARITH["Vector Arithmetic<br/>pre - post = goal"]
        VIZ["Visualization<br/>Heatmaps and metrics"]
    end
    
    IG --> PREP
    PREP --> MODEL
    MODEL --> LOSS
    LOSS --> OPT
    
    IG --> TRIP
    MODEL --> EMB
    LOSS --> ARITH
    MODEL --> VIZ
```

The system is configured via Gin and follows standard T2R patterns for model definition, training, and evaluation.

Sources: [research/grasp2vec/grasp2vec_model.py:205-217](), [research/grasp2vec/grasp2vec_model.py:139-155]()

---

# Page: VRGripper Environment

# VRGripper Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export_generators/default_export_generator_test.py](export_generators/default_export_generator_test.py)
- [research/vrgripper/vrgripper_env_meta_models.py](research/vrgripper/vrgripper_env_meta_models.py)
- [research/vrgripper/vrgripper_env_models.py](research/vrgripper/vrgripper_env_models.py)
- [research/vrgripper/vrgripper_env_wtl_models.py](research/vrgripper/vrgripper_env_wtl_models.py)

</details>



The VRGripper Environment is a simulated robotics environment designed for manipulation tasks involving gripper control. It provides a comprehensive framework for training vision-based control policies using meta-learning approaches, with particular emphasis on few-shot adaptation to new tasks. The environment supports both standard supervised learning and meta-learning paradigms including MAML (Model-Agnostic Meta-Learning) and Task-Embedded Control (TEC).

For information about the core meta-learning framework that VRGripper integrates with, see [Meta-Learning](#6). For details on the underlying T2R model abstractions, see [Core Framework](#2).

## Architecture Overview

The VRGripper Environment consists of several model classes that handle different aspects of manipulation learning:

```mermaid
graph TB
    subgraph "VRGripper Environment Models"
        VRM[VRGripperRegressionModel<br/>"Standard regression model"]
        VDAM[VRGripperDomainAdaptiveModel<br/>"Domain adaptation model"]
        VMAML[VRGripperEnvRegressionModelMAML<br/>"MAML meta-learning model"]
        VTEC[VRGripperEnvTecModel<br/>"Task-embedded control model"]
    end
    
    subgraph "Watch-Try-Learn Models"
        VSTM[VRGripperEnvSimpleTrialModel<br/>"Simple trial model"]
        VVTM[VRGripperEnvVisionTrialModel<br/>"Vision-based trial model"]
    end
    
    subgraph "Data Processing"
        DVGP[DefaultVRGripperPreprocessor<br/>"Image preprocessing"]
        PVMF[pack_vrgripper_meta_features<br/>"Meta-learning data packing"]
        PWTL[pack_wtl_meta_features<br/>"Watch-try-learn data packing"]
    end
    
    subgraph "T2R Framework"
        AM[AbstractT2RModel<br/>"Base model interface"]
        RM[RegressionModel<br/>"Regression base class"]
        MAML[MAMLModel<br/>"Meta-learning base class"]
    end
    
    VRM --> RM
    VDAM --> VRM
    VMAML --> MAML
    VTEC --> AM
    VSTM --> AM
    VVTM --> AM
    
    RM --> AM
    MAML --> AM
    
    VRM --> DVGP
    VMAML --> PVMF
    VTEC --> PVMF
    VSTM --> PWTL
    VVTM --> PWTL
    
    style VRM fill:#e1f5fe
    style VTEC fill:#f3e5f5
    style VMAML fill:#fff3e0
```

Sources: [research/vrgripper/vrgripper_env_models.py:140-444](), [research/vrgripper/vrgripper_env_meta_models.py:118-413](), [research/vrgripper/vrgripper_env_wtl_models.py:136-571]()

## Core Models and Components

### VRGripperRegressionModel

The `VRGripperRegressionModel` serves as the foundation for standard supervised learning in the VRGripper environment. It extends the T2R `RegressionModel` with VRGripper-specific features:

| Component | Description | Configuration |
|-----------|-------------|---------------|
| **Vision Input** | 100x100x3 RGB images | `image_spec = TensorSpec(shape=(100, 100, 3))` |
| **Gripper State** | 14-dimensional pose vector | `gripper_pose_spec = TensorSpec(shape=(14,))` |
| **Action Output** | 7-dimensional control (x,y,z,rx,ry,rz,gripper) | `action_spec = TensorSpec(shape=(7,))` |
| **Episode Length** | Fixed sequence length | Default: 40 timesteps |

The model implements the `a_func` method that processes image and gripper pose inputs through vision layers and produces continuous action predictions.

Sources: [research/vrgripper/vrgripper_env_models.py:140-325]()

### VRGripperEnvTecModel

The Task-Embedded Control (TEC) model implements the architecture from the TEC paper for learning task embeddings:

```mermaid
graph TB
    subgraph "Conditioning Episodes"
        CE[condition_features<br/>"Previous episode data"]
        CL[condition_labels<br/>"Previous episode actions"]
    end
    
    subgraph "Current State"
        IF[inference_features<br/>"Current image and pose"]
    end
    
    subgraph "Embedding Generation"
        ECI[embed_condition_images<br/>"Vision embedding"]
        RTE[reduce_temporal_embeddings<br/>"Temporal reduction"]
        EMB[condition_embedding<br/>"Task embedding"]
    end
    
    subgraph "Action Prediction"
        SF[state_features<br/>"Current state features"]
        FC[fc_inputs<br/>"Concatenated features"]
        AP[action_params<br/>"Action parameters"]
        AD[action_decoder<br/>"MDN or regression"]
    end
    
    CE --> ECI
    CL --> ECI
    ECI --> RTE
    RTE --> EMB
    
    IF --> SF
    EMB --> FC
    SF --> FC
    FC --> AP
    AP --> AD
    
    style EMB fill:#f3e5f5
    style AD fill:#e1f5fe
```

The TEC model supports several key features:
- **Embedding loss**: Contrastive loss between condition and inference embeddings
- **End token prediction**: Predicting episode termination
- **FiLM conditioning**: Optional Feature-wise Linear Modulation
- **Mixed Density Networks**: Support for multi-modal action distributions

Sources: [research/vrgripper/vrgripper_env_meta_models.py:138-413]()

### VRGripperEnvRegressionModelMAML

The MAML integration wraps the base VRGripper models with meta-learning capabilities:

```mermaid
graph TB
    subgraph "Meta-Learning Structure"
        MS[meta_features<br/>"MetaExample format"]
        CF[condition_features<br/>"Support episodes"]
        CL[condition_labels<br/>"Support actions"]
        IF[inference_features<br/>"Query episodes"]
    end
    
    subgraph "Base Model"
        BM[base_model<br/>"VRGripper regression model"]
        IL[inner_loop<br/>"Fast adaptation"]
        OL[outer_loop<br/>"Meta-optimization"]
    end
    
    subgraph "Feature Packing"
        PVMF[pack_vrgripper_meta_features<br/>"Episode to meta format"]
        FLE[fixed_length_episodes<br/>"Standardized length"]
    end
    
    MS --> CF
    MS --> CL
    MS --> IF
    
    CF --> BM
    CL --> BM
    IF --> BM
    
    BM --> IL
    IL --> OL
    
    PVMF --> MS
    FLE --> PVMF
    
    style BM fill:#fff3e0
    style IL fill:#e1f5fe
```

Sources: [research/vrgripper/vrgripper_env_meta_models.py:118-135]()

## Data Processing Pipeline

### DefaultVRGripperPreprocessor

The `DefaultVRGripperPreprocessor` handles image preprocessing and data augmentation:

| Feature | Function | Parameters |
|---------|----------|------------|
| **Image Resizing** | `preprocess_image` | `src_img_res=(220, 300)`, `crop_size=(200, 280)` |
| **Data Augmentation** | Mixup augmentation | `mixup_alpha` configurable |
| **Format Conversion** | uint8 → float32 | `convert_image_dtype` |
| **Batch Processing** | Multi-batch support | `multi_batch_apply` |

Sources: [research/vrgripper/vrgripper_env_models.py:40-137]()

### Meta-Learning Data Packing

The `pack_vrgripper_meta_features` function converts episode data into the MetaExample format required by MAML:

```mermaid
graph TB
    subgraph "Input Data"
        CS[current_state<br/>"VRGripperObservation"]
        PED[prev_episode_data<br/>"List of episodes"]
        TS[timestep<br/>"Current timestep"]
    end
    
    subgraph "Processing"
        FL[fixed_length<br/>"Standardize episode length"]
        TILE[tile_operations<br/>"Replicate current state"]
        STACK[stack_operations<br/>"Batch episode data"]
    end
    
    subgraph "Output Structure"
        CF[condition_features<br/>"Support set features"]
        CL[condition_labels<br/>"Support set labels"]
        IF[inference_features<br/>"Query set features"]
    end
    
    CS --> TILE
    PED --> FL
    FL --> STACK
    TILE --> IF
    STACK --> CF
    STACK --> CL
    
    style CS fill:#e1f5fe
    style CF fill:#f3e5f5
    style IF fill:#fff3e0
```

Sources: [research/vrgripper/vrgripper_env_meta_models.py:41-114]()

## Watch-Try-Learn Models

The Watch-Try-Learn (WTL) models implement the paradigm from the WTL paper for learning from demonstrations and trials:

### VRGripperEnvSimpleTrialModel

This model operates on low-dimensional state representations rather than images:

| Component | Specification | Purpose |
|-----------|---------------|---------|
| **State Input** | `full_state_pose` (32-dim) | Low-dimensional robot state |
| **Embedding** | `fc_embed_size=32` | Task embedding size |
| **Episodes** | `episode_length=40` | Fixed episode length |
| **Conditioning** | `num_condition_samples_per_task=1` | Number of demo episodes |

Sources: [research/vrgripper/vrgripper_env_wtl_models.py:136-352]()

### VRGripperEnvVisionTrialModel

This model extends the simple trial model with vision-based processing:

```mermaid
graph TB
    subgraph "Vision Processing"
        IMG[image_features<br/>"100x100x3 RGB"]
        ECI[embed_condition_images<br/>"Vision embedding"]
        GP[gripper_pose<br/>"14-dim pose"]
    end
    
    subgraph "Embedding Generation"
        DE[demo_embedding<br/>"From demonstration"]
        TE[trial_embedding<br/>"From previous trials"]
        CE[combined_embedding<br/>"Concatenated"]
    end
    
    subgraph "Action Prediction"
        SF[state_features<br/>"Current state"]
        FC[fc_inputs<br/>"Combined features"]
        AP[action_prediction<br/>"7-dim action"]
    end
    
    IMG --> ECI
    ECI --> DE
    ECI --> TE
    GP --> FC
    
    DE --> CE
    TE --> CE
    CE --> FC
    SF --> FC
    FC --> AP
    
    style CE fill:#f3e5f5
    style AP fill:#e1f5fe
```

Sources: [research/vrgripper/vrgripper_env_wtl_models.py:355-571]()

## Training and Evaluation

### Loss Functions

The VRGripper models support various loss functions depending on the model type:

| Model Type | Loss Function | Implementation |
|------------|---------------|----------------|
| **Regression** | Mean Squared Error | `tf.losses.mean_squared_error` |
| **Mixture Models** | Negative Log Likelihood | `gm.log_prob(labels.action)` |
| **TEC Models** | BC Loss + Embedding Loss | `bc_loss + embed_loss_weight * embed_loss` |
| **Domain Adaptive** | Learned Loss | Custom learned loss network |

### Evaluation Metrics

The models track various metrics during training:

- **BC Loss**: Behavior cloning loss for action prediction
- **Embed Loss**: Contrastive embedding loss for TEC models
- **End Loss**: End token prediction loss
- **Action Histograms**: Distribution of predicted actions across dimensions

Sources: [research/vrgripper/vrgripper_env_models.py:310-325](), [research/vrgripper/vrgripper_env_meta_models.py:330-391]()

## Integration with T2R Framework

The VRGripper Environment integrates seamlessly with the T2R framework components:

```mermaid
graph TB
    subgraph "T2R Integration"
        TS[TensorSpecStruct<br/>"Data specifications"]
        PP[Preprocessors<br/>"Data preprocessing"]
        IG[InputGenerators<br/>"Data loading"]
        TE[train_eval_model<br/>"Training orchestration"]
    end
    
    subgraph "VRGripper Models"
        VRM[VRGripperRegressionModel]
        VTEC[VRGripperEnvTecModel]
        VMAML[VRGripperEnvRegressionModelMAML]
    end
    
    subgraph "Meta-Learning"
        MAML[MAMLModel<br/>"Meta-learning base"]
        FMEP[FixedLenMetaExamplePreprocessor<br/>"Meta preprocessing"]
        MFS[create_maml_feature_spec<br/>"Meta specifications"]
    end
    
    VRM --> TS
    VTEC --> TS
    VMAML --> MAML
    
    TS --> PP
    PP --> IG
    IG --> TE
    
    MAML --> FMEP
    FMEP --> MFS
    
    style VRM fill:#e1f5fe
    style MAML fill:#f3e5f5
    style TS fill:#fff3e0
```

Sources: [research/vrgripper/vrgripper_env_models.py:197-221](), [research/vrgripper/vrgripper_env_meta_models.py:212-232]()

---

# Page: Utilities & Extensions

# Utilities & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run_collect_eval.py](bin/run_collect_eval.py)
- [bin/run_t2r_trainer.py](bin/run_t2r_trainer.py)
- [export_generators/abstract_export_generator_test.py](export_generators/abstract_export_generator_test.py)
- [policies/policies.py](policies/policies.py)
- [preprocessors/abstract_preprocessor.py](preprocessors/abstract_preprocessor.py)
- [research/dql_grasping_lib/run_env.py](research/dql_grasping_lib/run_env.py)
- [utils/cross_entropy.py](utils/cross_entropy.py)
- [utils/subsample.py](utils/subsample.py)
- [utils/subsample_test.py](utils/subsample_test.py)

</details>



This document covers the supporting utilities, command-line tools, and extended functionality that complement the core Tensor2Robot framework. These components provide essential infrastructure for training, evaluation, data collection, and policy execution but exist outside the main model and data pipeline abstractions.

For information about core framework components, see [Core Framework](#2). For training and evaluation infrastructure, see [Training & Evaluation](#4). For model serving capabilities, see [Model Serving & Inference](#5).

## Command Line Tools

T2R provides several command-line entry points for common operations. These tools serve as the primary interface for training models, collecting data, and running evaluations.

### Training Entry Point

The primary training tool is `run_t2r_trainer.py`, which provides a standardized interface for training T2R models using the Estimator API.

```mermaid
graph TB
    subgraph "Training Pipeline"
        CLI["run_t2r_trainer.py<br/>Command Line Interface"]
        GIN["gin.parse_config_files_and_bindings<br/>Configuration Parser"]
        TRAIN["train_eval.train_eval_model<br/>Training Orchestrator"]
        EST["tf.Estimator<br/>Training Loop"]
    end
    
    CLI --> GIN
    GIN --> TRAIN
    TRAIN --> EST
    
    subgraph "Configuration"
        CONFIGS["--gin_configs<br/>Configuration Files"]
        BINDINGS["--gin_bindings<br/>Parameter Overrides"]
    end
    
    CONFIGS --> CLI
    BINDINGS --> CLI
```

The trainer accepts Gin configuration files and parameter bindings, then delegates to the main training orchestration system [bin/run_t2r_trainer.py:28-31]().

**Sources:** [bin/run_t2r_trainer.py:1-37]()

### Data Collection and Evaluation

The `run_collect_eval.py` tool provides continuous data collection and policy evaluation for reinforcement learning experiments.

```mermaid
graph TB
    subgraph "Collection & Evaluation Pipeline"
        COLLECT["run_collect_eval.py<br/>Collection Entry Point"]
        LOOP["continuous_collect_eval.collect_eval_loop<br/>Main Loop"]
        ENV["Environment<br/>Gym/TF-Agents"]
        POLICY["Policy<br/>Action Selection"]
        REPLAY["Replay Writer<br/>Data Storage"]
    end
    
    COLLECT --> LOOP
    LOOP --> ENV
    LOOP --> POLICY
    LOOP --> REPLAY
    
    subgraph "Configuration"
        ROOT["--root_dir<br/>Experiment Directory"]
        GINCFG["--gin_configs<br/>Configuration Files"]
    end
    
    ROOT --> COLLECT
    GINCFG --> COLLECT
```

This tool is designed for continuous operation, alternating between data collection and policy evaluation phases [bin/run_collect_eval.py:40-43]().

**Sources:** [bin/run_collect_eval.py:1-48]()

## Utility Functions

T2R includes several utility modules that provide common functionality needed across the framework.

### Sequence Subsampling

The `subsample.py` module provides various strategies for sampling subsequences from temporal data, which is essential for processing variable-length episodes and sequences.

| Function | Purpose | Behavior |
|----------|---------|----------|
| `get_subsample_indices` | Standard subsampling | Always includes first and last frames |
| `get_uniform_subsample_indices` | Uniform frame rate | Consistent frame selection, includes last frame |
| `get_subsample_indices_nofirstlast` | Random sampling | No requirement for first/last frames |
| `get_subsample_indices_randomized_boundary` | Windowed sampling | Random boundaries with configurable window size |
| `get_np_subsample_indices` | NumPy version | Same as standard but in NumPy format |

```mermaid
graph TB
    subgraph "Subsampling Strategies"
        SEQ["sequence_lengths<br/>Input Sequence Lengths"]
        
        UNIFORM["get_uniform_subsample_indices<br/>Uniform Frame Rate"]
        STANDARD["get_subsample_indices<br/>First + Last Required"]
        NOFIRST["get_subsample_indices_nofirstlast<br/>Pure Random"]
        BOUNDARY["get_subsample_indices_randomized_boundary<br/>Random Window"]
        
        INDICES["indices<br/>Sampling Indices [B, min_length]"]
    end
    
    SEQ --> UNIFORM
    SEQ --> STANDARD
    SEQ --> NOFIRST
    SEQ --> BOUNDARY
    
    UNIFORM --> INDICES
    STANDARD --> INDICES
    NOFIRST --> INDICES
    BOUNDARY --> INDICES
```

The subsampling functions handle padding awareness and support both with-replacement and without-replacement sampling strategies based on sequence length [utils/subsample.py:22-51]().

**Sources:** [utils/subsample.py:1-245](), [utils/subsample_test.py:1-193]()

### Cross-Entropy Method Optimization

The `cross_entropy.py` module implements the Cross-Entropy Method (CEM) for continuous optimization, which is used by CEM-based policies for action selection.

```mermaid
graph TB
    subgraph "Cross-Entropy Method"
        INIT["initial_params<br/>Initial Distribution Parameters"]
        SAMPLE["sample_fn<br/>Sample Generation"]
        OBJECTIVE["objective_fn<br/>Objective Evaluation"]
        UPDATE["update_fn<br/>Parameter Update"]
        
        ELITE["elite_samples<br/>Top Performers"]
        FINAL["final_params<br/>Optimized Parameters"]
    end
    
    INIT --> SAMPLE
    SAMPLE --> OBJECTIVE
    OBJECTIVE --> ELITE
    ELITE --> UPDATE
    UPDATE --> SAMPLE
    UPDATE --> FINAL
    
    subgraph "Specialized Implementation"
        NORMAL["NormalCrossEntropyMethod<br/>Gaussian Distribution"]
        MEAN["mean/stddev<br/>Distribution Parameters"]
    end
    
    NORMAL --> MEAN
```

The CEM implementation supports both generic sample batches (lists or dictionaries) and a specialized normal distribution version [utils/cross_entropy.py:30-107]().

**Sources:** [utils/cross_entropy.py:1-155]()

## Policy Framework

T2R includes a comprehensive policy framework for action selection in reinforcement learning and robotics applications.

### Policy Hierarchy

```mermaid
graph TB
    subgraph "Policy Base Classes"
        ABSTRACT["Policy<br/>Abstract Base Class"]
        PREDICTOR["predictor<br/>Model Predictor"]
        
        ABSTRACT --> PREDICTOR
    end
    
    subgraph "Continuous Action Policies"
        CEM["CEMPolicy<br/>CEM Optimization"]
        LSTM["LSTMCEMPolicy<br/>LSTM + CEM"]
        REG["RegressionPolicy<br/>Direct Regression"]
        SEQ["SequentialRegressionPolicy<br/>Sequential Context"]
        OU["OUExploreRegressionPolicy<br/>Ornstein-Uhlenbeck Noise"]
        SCHED["ScheduledExplorationRegressionPolicy<br/>Scheduled Noise"]
    end
    
    subgraph "Meta Policies"
        SWITCH["PerEpisodeSwitchPolicy<br/>Exploration/Greedy Switch"]
    end
    
    ABSTRACT --> CEM
    ABSTRACT --> LSTM
    ABSTRACT --> REG
    ABSTRACT --> SEQ
    ABSTRACT --> OU
    ABSTRACT --> SCHED
    ABSTRACT --> SWITCH
```

All policies implement the `SelectAction` method for action selection and the `sample_action` method for compatibility with the DQL grasping framework [policies/policies.py:40-102]().

**Sources:** [policies/policies.py:1-365]()

### Policy Implementations

The framework provides several specialized policy implementations:

- **CEMPolicy**: Uses Cross-Entropy Method for continuous action optimization with critic models
- **LSTMCEMPolicy**: Extends CEM with LSTM hidden state caching for recurrent policies
- **RegressionPolicy**: Direct action prediction using regression models
- **OUExploreRegressionPolicy**: Adds Ornstein-Uhlenbeck process noise for exploration
- **ScheduledExplorationRegressionPolicy**: Uses scheduled Gaussian noise for exploration
- **PerEpisodeSwitchPolicy**: Switches between exploration and greedy policies per episode

Each policy type handles different aspects of action selection, from optimization-based approaches to direct prediction with various exploration strategies [policies/policies.py:105-365]().

## Environment Integration

The `run_env.py` module provides a standardized interface for running policies in both Gym and TF-Agents environments.

### Environment Abstraction

```mermaid
graph TB
    subgraph "Environment Interface"
        ENV["Environment<br/>Gym or TF-Agents"]
        RESET["reset_fn<br/>Environment Reset"]
        STEP["step_fn<br/>Environment Step"]
        
        ENV --> RESET
        ENV --> STEP
    end
    
    subgraph "Policy Execution"
        POLICY["Policy<br/>Action Selection"]
        ACTION["action<br/>Selected Action"]
        OBS["obs<br/>Observation"]
        
        POLICY --> ACTION
        ACTION --> STEP
        STEP --> OBS
        OBS --> POLICY
    end
    
    subgraph "Data Collection"
        EPISODE["episode_data<br/>Episode Buffer"]
        TRANS["episode_to_transitions_fn<br/>Transition Conversion"]
        REPLAY["replay_writer<br/>Data Storage"]
        
        EPISODE --> TRANS
        TRANS --> REPLAY
    end
    
    STEP --> EPISODE
```

The environment integration supports both Gym and TF-Agents environments through adapter functions that normalize the interfaces [research/dql_grasping_lib/run_env.py:50-74]().

### Episode Management

The environment runner handles complete episode execution with configurable exploration schedules, data collection, and performance monitoring:

- **Episode Loop**: Manages reset, action selection, stepping, and termination
- **Exploration Scheduling**: Interpolates between exploration and greedy policies
- **Data Collection**: Converts episodes to transition format and writes to replay buffers
- **Performance Monitoring**: Tracks episode rewards and Q-values with TensorBoard logging

The system supports both data collection and evaluation modes, with configurable episode counts and logging frequencies [research/dql_grasping_lib/run_env.py:132-236]().

**Sources:** [research/dql_grasping_lib/run_env.py:1-236]()

## Testing and Validation

The utilities include comprehensive testing infrastructure to ensure reliability:

- **Subsampling Tests**: Validate all subsampling strategies with various sequence lengths and batch sizes
- **Export Generator Tests**: Test model export and warmup request generation
- **Mock Systems**: Provide testing doubles for T2R models and components

The testing framework uses parameterized tests to cover multiple scenarios and edge cases, ensuring robust behavior across different use cases [utils/subsample_test.py:25-193]().

**Sources:** [utils/subsample_test.py:1-193](), [export_generators/abstract_export_generator_test.py:1-56]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run_collect_eval.py](bin/run_collect_eval.py)
- [bin/run_t2r_trainer.py](bin/run_t2r_trainer.py)
- [export_generators/abstract_export_generator_test.py](export_generators/abstract_export_generator_test.py)
- [policies/policies.py](policies/policies.py)
- [preprocessors/abstract_preprocessor.py](preprocessors/abstract_preprocessor.py)
- [research/dql_grasping_lib/run_env.py](research/dql_grasping_lib/run_env.py)

</details>



This document covers the command line entry points and executable binaries provided by Tensor2Robot for training models, collecting data, and evaluating policies. These tools serve as the primary interface for running experiments and orchestrating the T2R training pipeline.

For information about the underlying training infrastructure, see [Training Infrastructure](#4.1). For details about model serving and inference, see [Model Serving & Inference](#5).

## Main Command Line Entry Points

The T2R framework provides several command line tools located in the `bin/` directory that serve as entry points for different types of experiments and workflows.

### Training Entry Point

The primary training binary is `run_t2r_trainer.py`, which provides a simple interface for training T2R models using the Estimator API.

```mermaid
graph TD
    CLI["`run_t2r_trainer.py`"] --> GIN["`gin.parse_config_files_and_bindings()`"]
    GIN --> TRAIN["`train_eval.train_eval_model()`"]
    TRAIN --> EST["`tf.Estimator/TPUEstimator`"]
    EST --> MODEL["`AbstractT2RModel`"]
    MODEL --> EXPORT["`Model Export`"]
    
    FLAGS["`FLAGS.gin_configs`<br/>`FLAGS.gin_bindings`"] --> GIN
    LOGGING["`tf.logging.set_verbosity()`"] --> CLI
```

The training binary accepts configuration through gin files and bindings, then delegates to the core training infrastructure. The implementation is minimal and focused:

- Parses gin configuration files and bindings [bin/run_t2r_trainer.py:29-30]()
- Calls `train_eval.train_eval_model()` to start training [bin/run_t2r_trainer.py:31]()
- Sets up logging verbosity [bin/run_t2r_trainer.py:35]()

**Sources:** [bin/run_t2r_trainer.py:16-36]()

### Data Collection and Evaluation Entry Point

The `run_collect_eval.py` binary handles data collection and policy evaluation for reinforcement learning experiments.

```mermaid
graph TD
    CLI["`run_collect_eval.py`"] --> GIN["`gin.parse_config_files_and_bindings()`"]
    GIN --> COLLECT["`continuous_collect_eval.collect_eval_loop()`"]
    COLLECT --> ENV["`Environment`"]
    COLLECT --> POLICY["`Policy`"]
    ENV --> RUNENV["`run_env()`"]
    POLICY --> RUNENV
    RUNENV --> WRITER["`replay_writer`"]
    
    FLAGS["`FLAGS.gin_configs`<br/>`FLAGS.gin_bindings`<br/>`FLAGS.root_dir`"] --> GIN
```

This binary provides:

- Gin configuration parsing [bin/run_collect_eval.py:42]()
- Continuous collection and evaluation loop [bin/run_collect_eval.py:43]()
- Root directory specification for experiment outputs [bin/run_collect_eval.py:35-36]()

**Sources:** [bin/run_collect_eval.py:16-47]()

## Training Workflow

The training workflow follows a standardized pattern that integrates configuration, model instantiation, and training orchestration.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "run_t2r_trainer.py"
    participant Gin as "gin.parse_config_files_and_bindings"
    participant TrainEval as "train_eval.train_eval_model"
    participant Estimator as "tf.Estimator"
    participant Model as "AbstractT2RModel"
    
    User->>CLI: Execute with gin configs
    CLI->>Gin: Parse configuration
    Gin->>TrainEval: Configure and call
    TrainEval->>Estimator: Create and configure
    Estimator->>Model: Initialize from config
    Model->>Estimator: Provide model_fn
    Estimator->>Model: Train and evaluate
    Model->>Estimator: Export SavedModel
```

The training process is highly configurable through gin configuration files, which specify:

- Model architecture and parameters
- Data input generators and preprocessing
- Training hyperparameters and schedules
- Export specifications

**Sources:** [bin/run_t2r_trainer.py:28-31]()

## Data Collection and Evaluation Workflow

The data collection workflow supports both Gym and TF-Agents environments and can run policies for data collection or evaluation purposes.

```mermaid
graph TD
    COLLECT["`continuous_collect_eval.collect_eval_loop()`"] --> RUNENV["`run_env()`"]
    COLLECT --> RUNTFA["`run_tfagents_env()`"]
    
    subgraph "Environment Loop"
        RESET["`reset_fn(env)`"] --> STEP["`step_fn(env, action)`"]
        STEP --> POLICY["`policy.sample_action()`"]
        POLICY --> STEP
        STEP --> DONE{"`done?`"}
        DONE -->|No| POLICY
        DONE -->|Yes| RESET
    end
    
    RUNENV --> RESET
    RUNTFA --> RESET
    
    STEP --> WRITER["`replay_writer.write()`"]
    STEP --> SUMMARY["`tf.Summary`"]
    
    subgraph "Policy Types"
        CEMPOL["`CEMPolicy`"]
        REGPOL["`RegressionPolicy`"]
        OUPOL["`OUExploreRegressionPolicy`"]
        SCHPOL["`ScheduledExplorationRegressionPolicy`"]
    end
    
    POLICY --> CEMPOL
    POLICY --> REGPOL
    POLICY --> OUPOL
    POLICY --> SCHPOL
```

The data collection system supports:

- Both Gym and TF-Agents environment interfaces [research/dql_grasping_lib/run_env.py:50-74]()
- Multiple policy types with different exploration strategies [policies/policies.py:106-364]()
- Automatic data recording and summary generation [research/dql_grasping_lib/run_env.py:177-236]()
- Configurable exploration schedules [research/dql_grasping_lib/run_env.py:156-157]()

**Sources:** [bin/run_collect_eval.py:40-43](), [research/dql_grasping_lib/run_env.py:76-236]()

## Configuration System

Both command line tools use gin configuration as the primary configuration mechanism, providing a declarative approach to experiment setup.

| Configuration Element | Purpose | Example Usage |
|----------------------|---------|---------------|
| `gin_configs` | Configuration file paths | `--gin_configs=config.gin` |
| `gin_bindings` | Parameter overrides | `--gin_bindings='batch_size=32'` |
| `root_dir` | Experiment output directory | `--root_dir=/tmp/experiment` |

The configuration system provides:

- Hierarchical configuration through multiple gin files
- Parameter binding and override capabilities [bin/run_t2r_trainer.py:29-30]()
- Automatic printing of configuration for reproducibility [bin/run_t2r_trainer.py:30]()

**Sources:** [bin/run_t2r_trainer.py:29-30](), [bin/run_collect_eval.py:42]()

## Policy Execution System

The command line tools integrate with a comprehensive policy system that supports various action selection strategies and exploration mechanisms.

```mermaid
graph TD
    subgraph "Policy Hierarchy"
        BASEPOL["`Policy`<br/>Base class"] --> CEMPOL["`CEMPolicy`<br/>Cross-entropy method"]
        BASEPOL --> REGPOL["`RegressionPolicy`<br/>Direct action prediction"]
        BASEPOL --> OUPOL["`OUExploreRegressionPolicy`<br/>Ornstein-Uhlenbeck noise"]
        BASEPOL --> SCHPOL["`ScheduledExplorationRegressionPolicy`<br/>Scheduled Gaussian noise"]
        BASEPOL --> SWPOL["`PerEpisodeSwitchPolicy`<br/>Episode-level switching"]
    end
    
    subgraph "Policy Interface"
        SELECTACTION["`SelectAction(state, context, timestep)`"]
        SAMPLEACTION["`sample_action(obs, explore_prob)`"]
        RESET["`reset()`"]
        RESTORE["`restore()`"]
    end
    
    CEMPOL --> SELECTACTION
    REGPOL --> SELECTACTION
    OUPOL --> SELECTACTION
    SCHPOL --> SELECTACTION
    SWPOL --> SELECTACTION
    
    SELECTACTION --> SAMPLEACTION
    
    subgraph "Predictor Integration"
        PREDICTOR["`abstract_predictor`"]
        MODEL["`AbstractT2RModel`"]
        PREDICTOR --> MODEL
    end
    
    BASEPOL --> PREDICTOR
```

The policy system provides:

- Unified interface for action selection [policies/policies.py:40-55]()
- Support for exploration strategies [policies/policies.py:258-320]()
- Integration with model predictors [policies/policies.py:36-38]()
- Episode and timestep management [policies/policies.py:57-58]()

**Sources:** [policies/policies.py:32-364]()

## Usage Examples

### Training a Model

```bash
python bin/run_t2r_trainer.py \
  --gin_configs=config/bc_z_model.gin \
  --gin_bindings='batch_size=32' \
  --gin_bindings='learning_rate=0.001'
```

### Data Collection and Evaluation

```bash
python bin/run_collect_eval.py \
  --gin_configs=config/collect_eval.gin \
  --root_dir=/tmp/experiment \
  --gin_bindings='num_episodes=100'
```

These command line tools provide the primary interface for running T2R experiments, handling configuration management, and orchestrating the training and evaluation pipelines in a standardized, reproducible manner.

**Sources:** [bin/run_t2r_trainer.py:34-36](), [bin/run_collect_eval.py:46-47]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/cross_entropy.py](utils/cross_entropy.py)
- [utils/subsample.py](utils/subsample.py)
- [utils/subsample_test.py](utils/subsample_test.py)

</details>



This document covers the utility functions provided by the Tensor2Robot framework that support various data processing and optimization tasks across the system. These utilities primarily focus on sequence subsampling operations for time series data and cross-entropy optimization methods.

For model-specific utilities integrated into the core framework, see [Core Framework](#2). For training-specific utilities and hooks, see [Training Hooks & Monitoring](#4.3).

## Overview

The utility functions in T2R provide essential building blocks for:
- **Sequence Processing**: Subsampling time series and sequential data for training and inference
- **Optimization**: Cross-entropy method implementations for continuous parameter optimization
- **Data Handling**: Supporting functions for batched operations and tensor manipulations

These utilities are designed to work seamlessly with TensorFlow operations and support both eager and graph execution modes.

## Sequence Subsampling Utilities

### Subsampling Strategy Overview

The subsampling utilities handle the common robotics task of selecting representative frames from longer sequences while respecting padding and sequence length constraints.

```mermaid
graph TD
    subgraph "Subsampling Functions"
        USI[get_uniform_subsample_indices<br/>"Deterministic uniform sampling"]
        SSI[get_subsample_indices<br/>"Random sampling with first/last"]
        SSINFL[get_subsample_indices_nofirstlast<br/>"Random sampling without constraints"]
        SSIRB[get_subsample_indices_randomized_boundary<br/>"Random boundary sampling"]
        NPSI[get_np_subsample_indices<br/>"NumPy implementation"]
    end
    
    subgraph "Input Processing"
        SL[sequence_lengths<br/>"Batch of sequence lengths"]
        ML[min_length<br/>"Target subsample length"]
        DT[delta_t_constraints<br/>"Time window constraints"]
    end
    
    subgraph "Output Generation"
        IDX[indices<br/>"Shape [B, min_length]"]
        GATHER[tf.gather<br/>"Index into sequences"]
        SUBSEQ[subsampled_sequences<br/>"Processed time series"]
    end
    
    SL --> USI
    SL --> SSI
    SL --> SSINFL
    SL --> SSIRB
    SL --> NPSI
    
    ML --> USI
    ML --> SSI
    ML --> SSINFL
    ML --> SSIRB
    ML --> NPSI
    
    DT --> SSIRB
    
    USI --> IDX
    SSI --> IDX
    SSINFL --> IDX
    SSIRB --> IDX
    NPSI --> IDX
    
    IDX --> GATHER
    GATHER --> SUBSEQ
```

Sources: [utils/subsample.py:1-245]()

### Core Subsampling Functions

#### Standard Subsampling with Boundary Preservation

The `get_subsample_indices` function provides the primary subsampling mechanism used throughout T2R:

| Function | Behavior | First Frame | Last Frame | Use Case |
|----------|----------|-------------|------------|----------|
| `get_subsample_indices` | Smart sampling with/without replacement | Always included | Always included | General sequence processing |
| `get_subsample_indices_nofirstlast` | Random sampling with replacement | Not guaranteed | Not guaranteed | Uniform random sampling |
| `get_uniform_subsample_indices` | Deterministic uniform spacing | Not guaranteed | Always included | Consistent frame rates |

**Key Implementation Details**:
- Handles sequences shorter than `min_length` via sampling with replacement
- Respects sequence length constraints to avoid sampling padding
- Returns sorted indices for consistent temporal ordering
- Supports batched operations with `tf.map_fn`

Sources: [utils/subsample.py:22-138]()

#### Randomized Boundary Sampling

The `get_subsample_indices_randomized_boundary` function adds temporal window constraints:

```mermaid
graph LR
    subgraph "Boundary Sampling Process"
        SEQ[sequence_length<br/>"Full sequence length"]
        DELTA[episode_delta_t<br/>"Random window size"]
        START[episode_start<br/>"Random start position"]
        END[episode_end<br/>"Window end position"]
        SAMPLE[subsample_within_window<br/>"Sample from window"]
    end
    
    SEQ --> DELTA
    DELTA --> START
    START --> END
    END --> SAMPLE
    
    subgraph "Constraints"
        MINDT[min_delta_t<br/>"Minimum window size"]
        MAXDT[max_delta_t<br/>"Maximum window size"]
    end
    
    MINDT --> DELTA
    MAXDT --> DELTA
```

This approach is particularly useful for:
- Temporal consistency in training sequences
- Controlling the time horizon of sampled episodes
- Ensuring sufficient temporal diversity in meta-learning scenarios

Sources: [utils/subsample.py:141-216]()

#### NumPy Implementation

The `get_np_subsample_indices` function provides equivalent functionality in NumPy for cases where TensorFlow graph construction is not needed:

```python
# Example usage pattern
sequence_lengths = np.array([10, 8, 12, 6])
indices = get_np_subsample_indices(sequence_lengths, min_length=5)
# Returns: array of indices shape [4, 5]
```

Sources: [utils/subsample.py:219-244]()

## Cross-Entropy Method Optimization

### CEM Framework Architecture

The cross-entropy method utilities provide a general framework for continuous optimization problems commonly encountered in robotics policy learning:

```mermaid
graph TD
    subgraph "CEM Core Components"
        SAMPLE[sample_fn<br/>"Generate candidate solutions"]
        OBJ[objective_fn<br/>"Evaluate candidates"]
        UPDATE[update_fn<br/>"Update distribution parameters"]
        PARAMS[params<br/>"Distribution parameters"]
    end
    
    subgraph "CEM Iteration Loop"
        INIT[initial_params<br/>"Starting distribution"]
        ITER[num_iterations<br/>"Optimization steps"]
        ELITES[num_elites<br/>"Top-k selection"]
        TERM[threshold_to_terminate<br/>"Early stopping"]
    end
    
    subgraph "Specialized Implementations"
        NORM[NormalCrossEntropyMethod<br/>"Gaussian distribution CEM"]
        CUSTOM[Custom CEM<br/>"Domain-specific sampling"]
    end
    
    INIT --> SAMPLE
    SAMPLE --> OBJ
    OBJ --> ELITES
    ELITES --> UPDATE
    UPDATE --> PARAMS
    PARAMS --> SAMPLE
    
    ITER --> SAMPLE
    TERM --> OBJ
    
    SAMPLE --> NORM
    SAMPLE --> CUSTOM
```

Sources: [utils/cross_entropy.py:1-155]()

### General CEM Implementation

The `CrossEntropyMethod` function provides a flexible framework supporting both list and dictionary-based sample representations:

**Function Signature**:
```python
CrossEntropyMethod(
    sample_fn,           # Sampling function: **params -> samples
    objective_fn,        # Evaluation function: samples -> values
    update_fn,          # Parameter update: (params, elite_samples) -> new_params
    initial_params,     # Starting distribution parameters
    num_elites,         # Number of elite samples to keep
    num_iterations=1,   # Optimization iterations
    threshold_to_terminate=None  # Early stopping threshold
)
```

**Sample Batch Formats**:
- **List format**: `[x0, x1, ..., xn]` - Simple sample lists
- **Dictionary format**: `{key1: [x0, x1, ..., xn], key2: [...]}` - Multi-modal samples

Sources: [utils/cross_entropy.py:30-107]()

### Normal Distribution CEM

The `NormalCrossEntropyMethod` provides a specialized implementation for Gaussian distributions:

```mermaid
graph LR
    subgraph "Normal CEM Process"
        MEAN[mean<br/>"Initial mean parameters"]
        STD[stddev<br/>"Initial standard deviation"]
        SAMPLE[normal_sampling<br/>"Generate Gaussian samples"]
        EVAL[objective_evaluation<br/>"Score samples"]
        ELITE[elite_selection<br/>"Select top performers"]
        UPDATE[parameter_update<br/>"Update mean/stddev"]
    end
    
    MEAN --> SAMPLE
    STD --> SAMPLE
    SAMPLE --> EVAL
    EVAL --> ELITE
    ELITE --> UPDATE
    UPDATE --> MEAN
    UPDATE --> STD
```

**Key Features**:
- Automatic mean and standard deviation updates from elite samples
- Bessel's correction for unbiased standard deviation estimation
- Broadcasting support for multi-dimensional parameter spaces
- Direct integration with robotics control optimization

Sources: [utils/cross_entropy.py:110-154]()

## Integration with T2R Framework

### Usage in Training Pipelines

The utility functions integrate with T2R's training infrastructure through several key patterns:

```mermaid
graph TD
    subgraph "Data Pipeline Integration"
        INPUT[input_generators<br/>"Load sequence data"]
        SUBSAMPLE[subsample_utilities<br/>"Process time series"]
        BATCH[batched_sequences<br/>"Training batches"]
    end
    
    subgraph "Model Training Integration"
        POLICY[policy_models<br/>"Control policies"]
        CEM[cross_entropy_optimization<br/>"Parameter search"]
        OPTIM[optimized_parameters<br/>"Updated policies"]
    end
    
    subgraph "Meta-Learning Integration"
        MAML[maml_models<br/>"Meta-learning tasks"]
        TASK_SAMPLE[task_subsampling<br/>"Episode sampling"]
        ADAPT[adaptation_steps<br/>"Fast adaptation"]
    end
    
    INPUT --> SUBSAMPLE
    SUBSAMPLE --> BATCH
    BATCH --> POLICY
    
    POLICY --> CEM
    CEM --> OPTIM
    OPTIM --> POLICY
    
    MAML --> TASK_SAMPLE
    TASK_SAMPLE --> ADAPT
    SUBSAMPLE --> TASK_SAMPLE
```

**Common Integration Patterns**:
- Sequence subsampling in input generators for consistent episode lengths
- CEM optimization in policy search and hyperparameter tuning
- Temporal window sampling for meta-learning task construction
- Batch processing support for distributed training scenarios

Sources: [utils/subsample.py:1-245](), [utils/cross_entropy.py:1-155]()

### Testing and Validation

The utility functions include comprehensive test coverage ensuring correctness across different scenarios:

| Test Category | Coverage | Key Validations |
|---------------|----------|-----------------|
| Subsampling Correctness | Multiple sequence lengths | No padding sampling, index consistency |
| Boundary Preservation | First/last frame inclusion | Temporal ordering, range constraints |
| Randomized Sampling | Statistical properties | Distribution uniformity, reproducibility |
| NumPy Compatibility | Cross-implementation consistency | Identical behavior across TF/NumPy |
| Edge Cases | Boundary conditions | Single frame, short sequences |

Sources: [utils/subsample_test.py:1-193]()