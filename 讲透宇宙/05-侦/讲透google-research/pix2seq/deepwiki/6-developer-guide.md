<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · page 6 Developer Guide · fetched 2026-11-24 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to extend or modify the Pix2Seq codebase. It provides detailed information about the system architecture, key components, and development patterns to help you understand and contribute to the project. For information about using pre-trained models or running inference, see [Getting Started](#2). For details on specific tasks like object detection, see [Core Components](#3).

## Development Environment Setup

To set up your development environment for Pix2Seq:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/pix2seq.git
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download COCO annotations (if working with COCO datasets):
   ```bash
   annotations_dir=/tmp/coco_annotations
   mkdir -p $annotations_dir
   wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/*.json -P $annotations_dir
   ```

Sources: [README.md:72-87]()

## Codebase Architecture Overview

The Pix2Seq codebase follows a modular structure with clear separation of concerns.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Core Components"
        model["Model Classes"]
        task["Task Classes"]
        dataset["Dataset Classes"]
        arch["Architecture Components"]
        config["Configuration System"]
        utils["Utility Functions"]
    end
    
    subgraph "Entry Points"
        run["run.py - Main Orchestrator"]
    end
    
    subgraph "Development Workflow"
        extend["Extend Existing Code"]
        add_task["Add New Task"]
        add_model["Add New Model"]
        add_dataset["Add New Dataset"]
    end
    
    run --> model
    run --> task
    run --> dataset
    model --> arch
    task --> model
    dataset --> task
    config --> model
    config --> task
    config --> dataset
    utils --> model
    utils --> task
    utils --> dataset
    
    extend --> add_task
    extend --> add_model
    extend --> add_dataset
```

Sources: [README.md:3-4]()

### Key Abstractions and Classes

```mermaid
classDiagram
    class Model {
        +__init__(config)
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded)
    }
    
    class Task {
        +__init__(config)
        +preprocess_single(example, batch_duplicates)
        +preprocess_batched(examples, training)
        +infer(model, outputs)
        +postprocess_tpu(examples, pred_seq)
        +postprocess_cpu(outputs)
    }
    
    class Trainer {
        +__init__(config)
        +train_step(examples, tasks, strategy)
        +compute_loss(processed_outputs)
    }
    
    class DatasetBuilder {
        +load(split, training)
        +get_dataset(split, training, global_batch_size)
    }
    
    Model <|-- EncoderDecoderModel
    Task <|-- ObjectDetectionTask
    Task <|-- InstanceSegmentationTask
    Task <|-- KeypointDetectionTask
    Task <|-- CaptioningTask
    Trainer <|-- ARTrainer
    Trainer <|-- DiffusionTrainer
```

Sources: [README.md:13-21]()

## Core Development Patterns

### Model Implementation

Models in Pix2Seq follow a common pattern with encoder-decoder architectures:

```mermaid
flowchart LR
    subgraph "Model Architecture"
        direction TB
        input["Input Images"] --> encoder["Encoder"]
        encoder --> features["Image Features"]
        features --> decoder["Decoder"]
        prompt["Prompt Sequence"] --> decoder
        decoder --> output["Output Sequence"]
    end
    
    subgraph "Encoder Types"
        vit["Vision Transformer (ViT)"]
        resnet["ResNet Transformer"]
        fit["Feature Interaction Transformer (FIT)"]
    end
    
    subgraph "Decoder Types"
        ar["Autoregressive Decoder"]
        diffusion["Diffusion Decoder"]
    end
    
    encoder --- vit
    encoder --- resnet
    encoder --- fit
    
    decoder --- ar
    decoder --- diffusion
```

Sources: [README.md:13-16]()

To implement a new model:

1. Create a new class extending the base `Model` class
2. Implement the required methods (`__init__`, `call`, `infer`)
3. Register your model in the configuration system

### Task Implementation

Tasks define how to process data and generate sequences. Each task follows this pattern:

```mermaid
sequenceDiagram
    participant Dataset as Dataset
    participant Task as Task
    participant Model as Model
    participant Evaluation as Evaluation
    
    Dataset->>Task: raw_examples
    Task->>Task: preprocess_single(examples)
    Task->>Task: preprocess_batched(examples, training)
    Task->>Model: processed_examples
    Model->>Task: output_sequences
    Task->>Task: postprocess_tpu(examples, pred_seq)
    Task->>Task: postprocess_cpu(outputs)
    Task->>Evaluation: final_predictions
```

Sources: [README.md:118-146]()

To implement a new task:

1. Create a new task class that inherits from the base `Task` class
2. Implement the required methods:
   - `preprocess_single`: Process individual examples
   - `preprocess_batched`: Process batch examples
   - `infer`: Run inference using the model
   - `postprocess_tpu/postprocess_cpu`: Post-process model outputs

### Configuration System

The configuration system is central to Pix2Seq, allowing flexible definition of models, tasks, and training parameters.

```mermaid
flowchart TD
    subgraph "Configuration Structure"
        config["Config"]
        model_config["model: dict"]
        dataset_config["dataset: dict"]
        task_config["task: dict"]
        train_config["train: dict"]
        eval_config["eval: dict"]
        optimization_config["optimization: dict"]
    end
    
    config --> model_config
    config --> dataset_config
    config --> task_config
    config --> train_config
    config --> eval_config
    config --> optimization_config
    
    model_config --> model_name["name"]
    model_config --> encoder["encoder_variant"]
    model_config --> image_size["image_size"]
    model_config --> vocab_size["vocab_size"]
    
    task_config --> task_name["name"]
    task_config --> quant_bins["quantization_bins"]
    task_config --> max_instances["max_instances_per_image"]
```

Sources: [README.md:96-99]()

## Utility Functions

Pix2Seq provides a rich set of utility functions to make development easier.

### Image Processing Utilities

| Function | Description | File Location |
|----------|-------------|---------------|
| `images2patches` | Extract patches from images at multiple resolutions | [utils.py:95-114]() |
| `patches2images` | Convert patches back to images | [utils.py:117-132]() |
| `extract_patches` | Extract patches with specific ordering | [utils.py:135-157]() |
| `tokens2images` | Convert tokens back to images | [utils.py:160-168]() |
| `split_image_into_sub_images` | Split images into sub-images | [utils.py:171-186]() |

### Quantization Utilities

| Function | Description | File Location |
|----------|-------------|---------------|
| `quantize` | Quantize coordinates to discrete bins | [utils.py:283-287]() |
| `dequantize` | Dequantize discrete tokens back to coordinates | [utils.py:290-294]() |
| `int2bits` | Convert integers to bit representations | [utils.py:79-86]() |
| `bits2int` | Convert bits back to integers | [utils.py:88-92]() |

### Tensor Operations

| Function | Description | File Location |
|----------|-------------|---------------|
| `flatten_batch_dims` | Merge first few dimensions of a tensor | [utils.py:48-61]() |
| `flatten_non_batch_dims` | Merge last few dimensions of a tensor | [utils.py:64-76]() |
| `shape_as_list` | Get tensor shape as a list with dynamic dimensions | [utils.py:263-270]() |
| `pad_to_max_len` | Pad tensor to maximum length on a dimension | [utils.py:273-280]() |
| `tile_along_batch` | Tile tensor in the batch dimension | [utils.py:251-260]() |

Sources: [utils.py:16-542]()

## Distribution Strategy and Training

Pix2Seq supports distributed training on both TPUs and GPUs.

### Building Distribution Strategy

```mermaid
flowchart TD
    subgraph "Distribution Strategy"
        strategy["build_strategy()"]
        check_tpu{"use_tpu?"}
        tpu["TPUStrategy"]
        gpu["MirroredStrategy"]
    end
    
    strategy --> check_tpu
    check_tpu -- "Yes" --> tpu
    check_tpu -- "No" --> gpu
    
    tpu --> tpu_initialize["initialize_tpu_system()"]
    gpu --> cross_device["Configure cross_device_ops"]
```

The `build_strategy` function in [utils.py:398-417]() creates the appropriate distribution strategy:

- For TPUs: Creates a `TPUStrategy` with proper TPU initialization
- For GPUs: Creates a `MirroredStrategy` with configurable cross-device operations

If you encounter NCCL errors during training, you can modify the `cross_device_ops` parameter to use alternative reduction strategies.

Sources: [utils.py:398-417](), [README.md:91-92]()

## Extending the Framework

### Adding a New Task

To add a new task to the Pix2Seq framework:

1. Create a new task class in the `tasks/` directory
2. Implement the required Task interface methods
3. Define a configuration for your task in `configs/`
4. Update the task factory to register your new task

```mermaid
flowchart TD
    subgraph "Task Implementation Steps"
        create_class["1. Create Task Class"]
        implement_methods["2. Implement Required Methods"]
        create_config["3. Create Task Configuration"]
        register_task["4. Register Task"]
    end
    
    create_class --> task_class["YourTaskClass(Task)"]
    implement_methods --> preprocess["preprocess_single/batched"]
    implement_methods --> infer["infer"]
    implement_methods --> postprocess["postprocess_tpu/cpu"]
    create_config --> config_file["configs/your_task_config.py"]
    register_task --> factory["task_factory.py"]
```

### Adding a New Model Architecture

To add a new model architecture:

1. Create a new model class in the `models/` directory
2. Implement the required Model interface methods
3. Add architecture components in `architectures/` as needed
4. Define a configuration for your model
5. Register the model in the model factory

```mermaid
flowchart TD
    subgraph "Model Implementation Steps"
        create_model["1. Create Model Class"]
        implement_model_methods["2. Implement Required Methods"]
        add_components["3. Add Architecture Components"]
        create_model_config["4. Create Model Configuration"]
        register_model["5. Register Model"]
    end
    
    create_model --> model_class["YourModel(Model)"]
    implement_model_methods --> call["call()"]
    implement_model_methods --> infer["infer()"]
    add_components --> arch_components["architectures/your_components.py"]
    create_model_config --> model_config["configs/your_model_config.py"]
    register_model --> model_factory["model_factory.py"]
```

## Checkpoint Management

Pix2Seq provides utilities for managing model checkpoints.

### Restoring from Checkpoints

The `restore_from_checkpoint` function in [utils.py:344-369]() handles restoring model variables from checkpoints:

```python
latest_ckpt, checkpoint, verify_restored = restore_from_checkpoint(
    model_dir=config.model_dir,
    except_partial=True,
    model=model,
    optimizer=optimizer,
    global_step=global_step
)
```

For verifying checkpoint restoration, use the `check_checkpoint_restored` function:

```python
strict_verifiers, loose_verifiers = check_checkpoint_restored(
    [verify_restored], [optional_verifier]
)
```

Sources: [utils.py:344-395](), [README.md:89-90]()

## Tips for Efficient Development

1. **Run in eager mode for debugging**:
   - Use `--run_eagerly=True` when executing `run.py` for interactive debugging

2. **Start with small datasets and models**:
   - Reduce the batch size and use smaller models during development
   - Use a subset of the dataset by limiting steps with `--config.train.steps=N`

3. **Use TensorBoard for monitoring**:
   - Set up TensorBoard with `tensorboard --logdir=/path/to/model_dir`
   - Visualize training metrics, evaluation results, and model predictions

4. **Optimize distribution strategy**:
   - If training fails due to NCCL errors, try different `cross_device_ops` in `build_strategy`
   - Options include `HierarchicalCopyAllReduce` and `ReductionToOneDevice`

5. **Pre-download checkpoints**:
   - If cloud access is slow, download checkpoints locally with `gsutil cp -r gs://cloud_folder local_folder`
   - Update `pretrained_ckpt` in the config file accordingly

Sources: [README.md:91-92](), [README.md:101-104](), [README.md:89-90]()

## Common Development Workflows

### Training a Model with Custom Configuration

1. Create or modify a configuration file in the `configs/` directory
2. Set the required parameters for your model, task, dataset, and training
3. Run training with:
   ```bash
   python3 run.py --mode=train \
       --model_dir=/path/to/model_dir \
       --config=configs/your_config.py \
       --config.train.batch_size=32 \
       --config.optimization.learning_rate=3e-5
   ```

### Evaluating a Model

1. Ensure your configuration is correct for evaluation
2. Run evaluation with:
   ```bash
   python3 run.py --mode=eval \
       --model_dir=/path/to/model_dir \
       --config=configs/your_config.py \
       --config.eval.batch_size=40
   ```

Sources: [README.md:93-114]()

## Debugging and Performance Analysis

Pix2Seq provides several utilities for debugging and analyzing model performance:

1. **Parameter Counting**:
   - Use `count_params(model)` from [utils.py:449-460]() to count parameters in your model

2. **Configuration Logging**:
   - The `get_and_log_config` function logs the configuration to both terminal and a file
   - Configuration is saved as JSON in the model directory

3. **TPU/GPU Topology Information**:
   - When using TPUs, topology information is logged during initialization
   - For GPUs, the number of replicas is logged

Sources: [utils.py:398-417](), [utils.py:449-460](), [utils.py:473-489]()

---

This Developer Guide provides an overview of the key components and development patterns in the Pix2Seq codebase. For more detailed information about specific components, refer to the corresponding wiki pages such as [Model Architecture](#3.1), [Tasks](#3.2), or [Configuration System](#4).

---

