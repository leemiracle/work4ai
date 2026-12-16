<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 1 Overview · fetched 2026-11-24 -->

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

