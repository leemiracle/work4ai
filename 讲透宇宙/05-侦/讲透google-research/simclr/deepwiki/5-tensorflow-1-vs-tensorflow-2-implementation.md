<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/simclr · page 5 TensorFlow 1 vs TensorFlow 2 Implementation · fetched 2026-11-24 -->

# TensorFlow 1 vs TensorFlow 2 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [tf2/README.md](tf2/README.md)
- [tf2/model.py](tf2/model.py)
- [tf2/requirements.txt](tf2/requirements.txt)
- [tf2/run.py](tf2/run.py)

</details>



## Purpose and Scope

This document provides a comprehensive comparison between the TensorFlow 1 (TF1) and TensorFlow 2 (TF2) implementations within the SimCLR codebase. It outlines the architectural differences, training paradigms, and practical considerations when working with either implementation. This guide is intended for researchers and developers who need to understand the technical distinctions between the two implementations or who are migrating from the TF1 codebase to the TF2 version.

## Overview

The SimCLR repository contains two separate implementations:

1. **TensorFlow 1 Implementation**: Located in the root directory, built using TF1's Estimator API and graph-based execution
2. **TensorFlow 2 Implementation**: Located in the `tf2/` directory, built using TF2's Keras API and eager execution

These implementations share the same underlying SimCLR algorithm but differ significantly in their programming paradigms, execution models, and API usage.

```mermaid
flowchart LR
    subgraph "Repository Structure"
        root["SimCLR Repository"]
        tf1["TensorFlow 1 Implementation\n(root directory)"]
        tf2["TensorFlow 2 Implementation\n(/tf2 directory)"]
        root --> tf1
        root --> tf2
    end
```

Sources: [README.md:1-5](), [tf2/README.md:1-3]()

## Key Differences at a Glance

The following table summarizes the main technical differences between the implementations:

| Feature | TensorFlow 1 Implementation | TensorFlow 2 Implementation |
|---------|---------------------------|---------------------------|
| **Core API** | Estimator API | Keras API |
| **Execution Model** | Graph Mode | Eager Execution |
| **Training Loop** | Estimator-based | Custom training loop with GradientTape |
| **Distribution Strategy** | TPUEstimator | tf.distribute.Strategy |
| **GPU Support** | Limited to single GPU | Multi-GPU support via MirroredStrategy |
| **Model Definition** | Custom model function | Subclassing tf.keras.Model |
| **Input Pipeline** | tf.data with input_fn | tf.data with tf.distribute integration |
| **Primary Files** | run.py, model.py | tf2/run.py, tf2/model.py |
| **TensorFlow Version** | 1.15.4 | 2.x |

Sources: [README.md:61-69](), [tf2/README.md:43-54](), [requirements.txt:1-4](), [tf2/requirements.txt:1-2]()

## Architecture Comparison

```mermaid
flowchart TB
    subgraph "TF1 Implementation"
        direction LR
        tf1_run["run.py\n(Main Entry)"]
        tf1_model["model.py\n(model_fn)"]
        tf1_estimator["TPUEstimator"]
        tf1_input["data_lib.build_input_fn"]
        tf1_dist["TPUEstimator Distribution"]
        
        tf1_run --> tf1_model
        tf1_model --> tf1_estimator
        tf1_run --> tf1_input
        tf1_input --> tf1_estimator
        tf1_estimator --> tf1_dist
    end
    
    subgraph "TF2 Implementation"
        direction LR
        tf2_run["tf2/run.py\n(Main Entry)"]
        tf2_model["tf2/model.py\n(tf.keras.Model)"]
        tf2_tape["GradientTape\nTraining Loop"]
        tf2_input["data_lib.build_distributed_dataset"]
        tf2_dist["tf.distribute.Strategy"]
        
        tf2_run --> tf2_model
        tf2_run --> tf2_tape
        tf2_run --> tf2_input
        tf2_input --> tf2_dist
        tf2_model --> tf2_tape
        tf2_tape --> tf2_dist
    end
```

Sources: [run.py:363-450](), [tf2/run.py:466-671](), [model.py:35-225](), [tf2/model.py:228-280]()

## Training Pipeline Comparison

### TensorFlow 1 Training Pipeline

```mermaid
flowchart TB
    subgraph "TF1 Training Pipeline"
        direction TB
        tf1_start["Entry Point: run.py main()"]
        tf1_model_fn["Build model_fn"]
        tf1_estimator["Create TPUEstimator"]
        tf1_input["Build input_fn"]
        tf1_train["estimator.train()"]
        tf1_eval["estimator.evaluate()"]
        tf1_hubmodule["Export TF-Hub Module"]
        
        tf1_start --> tf1_model_fn
        tf1_model_fn --> tf1_estimator
        tf1_start --> tf1_input
        tf1_estimator --> tf1_train
        tf1_train --> tf1_eval
        tf1_eval --> tf1_hubmodule
    end
```

In the TensorFlow 1 implementation:

1. The training pipeline is built using `TPUEstimator` and follows a graph-based execution model
2. Model construction happens through `model_lib.build_model_fn` which returns a function used by the estimator
3. Input pipeline is defined with `data_lib.build_input_fn` 
4. Execution is handled internally by the Estimator API
5. After training, models are exported as TensorFlow Hub modules

Key code paths:
- Main entry point: [run.py:363-450]()
- Model function builder: [model.py:35-225]()
- Training execution: [run.py:437-439]()
- Evaluation function: [run.py:308-360]()

Sources: [run.py:363-450](), [model.py:35-225](), [run.py:248-306]()

### TensorFlow 2 Training Pipeline

```mermaid
flowchart TB
    subgraph "TF2 Training Pipeline"
        direction TB
        tf2_start["Entry Point: tf2/run.py main()"]
        tf2_strategy["Create Distribution Strategy"]
        tf2_model["Create Model(num_classes)"]
        tf2_dataset["Build distributed_dataset"]
        tf2_optimizer["Create optimizer"]
        tf2_loop["Custom training loop with GradientTape"]
        tf2_metrics["Log metrics with tf.summary"]
        tf2_savedmodel["Export SavedModel"]
        
        tf2_start --> tf2_strategy
        tf2_strategy --> tf2_model
        tf2_start --> tf2_dataset
        tf2_start --> tf2_optimizer
        tf2_model & tf2_dataset & tf2_optimizer --> tf2_loop
        tf2_loop --> tf2_metrics
        tf2_metrics --> tf2_savedmodel
    end
```

In the TensorFlow 2 implementation:

1. The training pipeline uses eager execution with a custom training loop
2. Model is built by subclassing `tf.keras.Model`
3. Distribution strategy is created explicitly via `tf.distribute.Strategy`
4. Training loop is implemented explicitly using `tf.GradientTape`
5. After training, models are exported as SavedModel format

Key code paths:
- Main entry point: [tf2/run.py:466-671]()
- Model class: [tf2/model.py:228-280]()
- Custom training loop: [tf2/run.py:557-623]()
- SavedModel export: [tf2/run.py:287-306]()

Sources: [tf2/run.py:466-671](), [tf2/model.py:228-280](), [tf2/run.py:557-623](), [tf2/run.py:287-306]()

## Model Implementation Differences

### TensorFlow 1 Model Structure

In TF1, the model is defined through a model function that is passed to the Estimator:

```mermaid
flowchart LR
    subgraph "TF1 Model Structure"
        direction TB
        tf1_model_fn["model_fn()"]
        tf1_base["base_model (ResNet)"]
        tf1_proj["projection_head"]
        tf1_sup["supervised_head"]
        tf1_loss["contrastive_loss + supervised_loss"]
        tf1_opt["optimizer"]
        
        tf1_model_fn --> tf1_base
        tf1_base --> tf1_proj
        tf1_base --> tf1_sup
        tf1_proj & tf1_sup --> tf1_loss
        tf1_loss --> tf1_opt
    end
```

The TF1 implementation uses:
- A model function builder that returns a function compatible with `TPUEstimator`
- Model components are constructed imperatively inside the model function
- Different code paths for pretraining and fine-tuning based on `FLAGS.train_mode`
- Graph-based variable collections for controlling which variables to train

Sources: [model.py:35-225](), [run.py:415-419]()

### TensorFlow 2 Model Structure

In TF2, the model is defined using Keras subclassing:

```mermaid
flowchart LR
    subgraph "TF2 Model Structure"
        direction TB
        tf2_model["Model class (tf.keras.Model)"]
        tf2_resnet["ResNet (self.resnet_model)"]
        tf2_projhead["ProjectionHead class"]
        tf2_suphead["SupervisedHead class"]
        tf2_call["__call__ method"]
        
        tf2_model --> tf2_resnet
        tf2_model --> tf2_projhead
        tf2_model --> tf2_suphead
        tf2_resnet & tf2_projhead & tf2_suphead --> tf2_call
    end
```

The TF2 implementation uses:
- Object-oriented design with Keras model subclassing
- Separate classes for model components (ProjectionHead, SupervisedHead)
- Model components are composed within the Model class
- Clean separation of pretraining and fine-tuning logic in the `__call__` method

Sources: [tf2/model.py:157-280](), [tf2/model.py:119-155](), [tf2/model.py:216-226]()

## Distribution Strategy Differences

```mermaid
flowchart TB
    subgraph "TF1 Distribution (TPUEstimator)"
        tf1_dist_start["TPUClusterResolver"]
        tf1_runconfig["TPURunConfig"]
        tf1_estimator["TPUEstimator"]
        tf1_train["estimator.train()"]
        
        tf1_dist_start --> tf1_runconfig
        tf1_runconfig --> tf1_estimator
        tf1_estimator --> tf1_train
    end
    
    subgraph "TF2 Distribution (Strategy API)"
        tf2_dist_start["TPUClusterResolver\nor MirroredStrategy"]
        tf2_scope["strategy.scope()"]
        tf2_dataset["build_distributed_dataset"]
        tf2_run["strategy.run(single_step, args)"]
        
        tf2_dist_start --> tf2_scope
        tf2_scope --> tf2_dataset
        tf2_scope --> tf2_run
    end
```

### TensorFlow 1 Distribution

- Uses TPUEstimator for distribution
- Cannot easily support multi-GPU training (limited to single GPU)
- Distribution logic is handled internally by the Estimator
- TPU-specific configuration through TPUConfig and TPURunConfig

Sources: [run.py:391-419](), [README.md:66-67]()

### TensorFlow 2 Distribution

- Uses tf.distribute.Strategy API
- Supports both TPUs (TPUStrategy) and multiple GPUs (MirroredStrategy)
- Explicit distribution logic using strategy.scope() and strategy.run()
- More flexible and transparent distribution mechanisms

Sources: [tf2/run.py:490-508](), [tf2/README.md:47-49](), [tf2/run.py:626-638]()

## Input Pipeline Differences

Although both implementations use TensorFlow Datasets (TFDS) for data loading, there are significant differences in how the input pipelines are constructed:

### TensorFlow 1 Input Pipeline

- Uses `data_lib.build_input_fn` which returns a function for the Estimator
- Input pipeline operates in graph mode
- Preprocessing is defined within the input function
- Data augmentation is applied during graph execution

### TensorFlow 2 Input Pipeline

- Uses `data_lib.build_distributed_dataset` which returns a distributed dataset
- Input pipeline operates in eager mode
- Integration with tf.distribute for sharding and distribution
- Data augmentation can leverage eager execution benefits

Sources: [run.py:427-428](), [tf2/run.py:525-526]()

## Checkpoint and Model Saving

```mermaid
flowchart LR
    subgraph "TF1 Model Export"
        tf1_ckpt["Estimator Checkpoints"]
        tf1_hub["TF-Hub Module"]
        tf1_signature["Hub Signatures"]
        
        tf1_ckpt --> tf1_hub
        tf1_hub --> tf1_signature
    end
    
    subgraph "TF2 Model Export"
        tf2_ckpt["tf.train.Checkpoint"]
        tf2_manager["CheckpointManager"]
        tf2_saved["SavedModel"]
        
        tf2_ckpt --> tf2_manager
        tf2_manager --> tf2_saved
    end
```

### TensorFlow 1 Export

- Saves models using the estimator's checkpoint mechanism
- Exports models as TensorFlow Hub modules
- Exports signatures for different use cases (training/inference)

Sources: [run.py:248-306]()

### TensorFlow 2 Export

- Uses tf.train.Checkpoint and CheckpointManager
- Exports models in the SavedModel format
- Simpler signature mechanism through the @tf.function decorator

Sources: [tf2/run.py:287-306](), [tf2/run.py:263-281]()

## Practical Considerations

### Code Migration Considerations

When migrating from TF1 to TF2 implementation, consider:

1. **Execution Model**: Transition from graph-based to eager execution
2. **API Changes**: Move from Estimator to Keras Model + custom training loops
3. **Distribution Strategy**: TPUEstimator to tf.distribute.Strategy
4. **Model Definition**: Function-based to class-based model definitions

### Running on Different Hardware

- **TF1 Implementation**:
  - TPUs: Fully supported through TPUEstimator
  - Single GPU: Supported but requires `--use_tpu=False`
  - Multiple GPUs: Not directly supported

- **TF2 Implementation**:
  - TPUs: Fully supported through TPUStrategy
  - Single GPU: Fully supported
  - Multiple GPUs: Supported through MirroredStrategy

Sources: [README.md:64-67](), [tf2/README.md:45-49]()

### Converting Checkpoints

The TF2 implementation includes converted checkpoints from the TF1 models:

- TF1 checkpoints are exported as TF-Hub modules
- TF2 converted models are saved in the SavedModel format

Sources: [tf2/README.md:14-28]()

## Feature Differences

Some features are implemented differently or have additional capabilities in the TF2 version:

- **Linear evaluation while pretraining**: In TF2, there's an option to perform linear evaluation alongside pretraining using `--lineareval_while_pretraining=True`
- **Model visualization**: TF2 provides better integration with TensorBoard for model visualization
- **Metrics tracking**: TF2 uses Keras metrics for more standardized metrics tracking

Sources: [tf2/run.py:110-111](), [tf2/model.py:272-278](), [tf2/run.py:647-658]()

## Conclusion

The SimCLR repository provides two complete implementations of the same algorithm, catering to different TensorFlow ecosystems. The TF1 implementation uses the Estimator API with graph-based execution, while the TF2 implementation adopts the modern Keras API with eager execution.

The TF2 implementation offers several advantages including:
- More intuitive, object-oriented coding style
- Better support for multiple GPUs
- More flexible training loop with explicit control
- Better integration with the TensorFlow ecosystem
- Easier debugging through eager execution

However, both implementations achieve the same results and can be used depending on your existing codebase and familiarity with the respective TensorFlow versions.

---

