<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · page 4 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_det_finetune.py](configs/config_det_finetune.py)
- [configs/config_multi_task.py](configs/config_multi_task.py)
- [requirements.txt](requirements.txt)

</details>



The Pix2Seq configuration system provides a flexible and modular way to define model architectures, training parameters, and task-specific settings. This page documents the structure and components of the configuration system, explaining how to use existing configurations and create customized ones for different tasks.

## Configuration System Overview

The configuration system in Pix2Seq uses a hierarchical dictionary-like structure to organize settings for models, tasks, datasets, optimization, training, and evaluation. Configurations are defined in Python files and returned by the `get_config()` function.

```mermaid
graph TD
    subgraph "Configuration File Structure"
        Config["Config"] --> ModelConfig["model: dict"]
        Config --> TasksConfig["tasks: list[dict]"]
        Config --> DatasetsConfig["datasets: list[dict]"]
        Config --> OptimizationConfig["optimization: dict"]
        Config --> TrainConfig["train: dict"]
        Config --> EvalConfig["eval: dict"]
        Config --> TokenizerConfig["tokenizer: dict (optional)"]
    end
```

Sources: [configs/config_det_finetune.py:77-142](), [configs/config_multi_task.py:184-248]()

## Configuration Components

### Model Configuration

Model configuration defines the architecture, dimensions, and other key parameters of the model:

```mermaid
graph TD
    subgraph "Model Configuration"
        ModelConfig["model: dict"] --> ModelName["name (encoder_ar_decoder)"]
        ModelConfig --> ImageSize["image_size (height, width)"]
        ModelConfig --> MaxSeqLen["max_seq_len"]
        ModelConfig --> VocabSize["vocab_size"]
        ModelConfig --> CoordVocabShift["coord_vocab_shift"]
        ModelConfig --> TextVocabShift["text_vocab_shift"]
        ModelConfig --> SharedDecEmb["shared_decoder_embedding"]
        ModelConfig --> PatchSize["patch_size"]
        ModelConfig --> PosEncoding["pos_encoding"]
        ModelConfig --> PretrainedCkpt["pretrained_ckpt"]
        ModelConfig --> ArchitectureParams["architecture-specific params"]
    end
```

Sources: [configs/config_det_finetune.py:84-102](), [configs/config_multi_task.py:191-208]()

### Task Configuration

Task configurations define task-specific parameters such as maximum instances per image, quantization bins, transforms, and evaluation metrics:

```mermaid
graph TD
    subgraph "Task Configuration"
        TaskConfig["task: dict"] --> Name["name (e.g., object_detection)"]
        TaskConfig --> VocabID["vocab_id"]
        TaskConfig --> ImageSize["image_size"]
        TaskConfig --> QuantBins["quantization_bins"]
        TaskConfig --> MaxInst["max_instances_per_image"]
        TaskConfig --> TaskTransforms["train_transforms/eval_transforms"]
        TaskConfig --> TaskSpecificParams["task-specific parameters"]
        TaskConfig --> Metric["metric (name, parameters)"]
    end
```

Sources: [configs/config_det_finetune.py:43-67](), [configs/config_multi_task.py:43-175]()

### Configuration Structure Code Example

Here's a simplified example of the configuration structure:

```
config = D(
    dataset=dataset_list[0],     # Primary dataset
    datasets=dataset_list,       # All datasets for multi-task
    
    task=task_d_list[0],         # Primary task
    tasks=task_d_list,           # All tasks
    
    model=D(
        name='encoder_ar_decoder',
        image_size=(640, 640),
        max_seq_len=512,
        vocab_size=3000,
        coord_vocab_shift=1000,
        text_vocab_shift=3000,
        # ... more model parameters
    ),
    
    optimization=D( /* ... */ ),
    train=D( /* ... */ ),
    eval=D( /* ... */ ),
)
```

Sources: [configs/config_det_finetune.py:77-135](), [configs/config_multi_task.py:184-248]()

## Configuration Types

Pix2Seq provides different configuration templates for various use cases:

### Object Detection Configuration

The object detection configuration (`config_det_finetune.py`) provides settings for fine-tuning and evaluating object detection models on datasets like COCO.

Key features:
- Object bounding box quantization
- Noise object handling
- Class label corruption options
- Decoding parameters (temperature, top_k, top_p)

Sources: [configs/config_det_finetune.py:1-171]()

### Multi-Task Configuration

The multi-task configuration (`config_multi_task.py`) allows combining multiple tasks such as object detection, instance segmentation, keypoint detection, and captioning in a single model.

Key features:
- Support for multiple tasks with their specific parameters
- Shared encoder architecture among tasks
- Task-specific vocabularies and transforms
- Support for text tokenization via SentencePiece

Sources: [configs/config_multi_task.py:1-285]()

## Configuration Structure Relationship

The following diagram illustrates how different parts of the configuration relate to each other and to the code modules they configure:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigFile["Configuration Files\n(config_*.py)"] --> get_config["get_config() function"]
        get_config --> ConfigDict["Configuration Dictionary"]
    end
    
    subgraph "Runtime Components"
        ModelComponents["Model Components"]
        TaskComponents["Task Components"]
        DatasetComponents["Dataset Components"]
        TrainingComponents["Training Loop"]
        EvalComponents["Evaluation Loop"]
    end
    
    ConfigDict -- "model section" --> ModelComponents
    ConfigDict -- "tasks section" --> TaskComponents
    ConfigDict -- "datasets section" --> DatasetComponents
    ConfigDict -- "optimization & train sections" --> TrainingComponents
    ConfigDict -- "eval section" --> EvalComponents
```

Sources: [configs/config_det_finetune.py:28-142](), [configs/config_multi_task.py:27-255]()

## Configuration Parameters

### Common Model Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `name` | Model architecture name | `'encoder_ar_decoder'` |
| `image_size` | Input image dimensions | `(640, 640)` |
| `max_seq_len` | Maximum sequence length | `512` |
| `vocab_size` | Total vocabulary size | `3000` or `35000` |
| `coord_vocab_shift` | Shift for coordinate tokens | `1000` |
| `text_vocab_shift` | Shift for text tokens | `3000` |
| `patch_size` | Size of image patches | `16` |
| `pos_encoding` | Positional encoding type | `'sin_cos'` |
| `pretrained_ckpt` | Path to pretrained checkpoint | Varies by architecture |

Sources: [configs/config_det_finetune.py:84-102](), [configs/config_multi_task.py:191-208]()

### Common Task Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `name` | Task name | `'object_detection'` |
| `vocab_id` | Task-specific vocabulary ID | `10` |
| `quantization_bins` | Number of quantization bins | `1000` |
| `max_instances_per_image` | Maximum objects per image | `100` |
| `train_transforms` | Data transforms for training | Function reference |
| `eval_transforms` | Data transforms for evaluation | Function reference |
| `weight` | Task weight for multi-task learning | `1.0` |
| `metric` | Evaluation metric configuration | `D(name='coco_object_detection')` |

Sources: [configs/config_det_finetune.py:43-67](), [configs/config_multi_task.py:43-175]()

## Architecture Selection

The configuration system supports different encoder architectures through the `architecture_config_map` dictionary. These are applied to the base configuration:

```mermaid
flowchart TD
    subgraph "Architecture Selection"
        ConfigString["Configuration String\n(task,architecture)"] --> TaskVar["Task Variant"]
        ConfigString --> ArchVar["Encoder Variant\n(resnet, vit-b, etc.)"]
        
        ArchVar --> arch_config_map["architecture_config_map[variant]"]
        
        arch_config_map --> BaseConfig["Base Model Configuration"]
        
        BaseConfig --> FinalConfig["Final Model Configuration"]
    end
```

Sources: [configs/config_det_finetune.py:138-140](), [configs/config_multi_task.py:251-253]()

## Task-Specific Configurations

The configuration system has specialized sections for different computer vision tasks:

```mermaid
graph TD
    subgraph "Task-Specific Configurations"
        TaskConfigs["task_config_map"] --> ObjDet["object_detection"]
        TaskConfigs --> InstSeg["instance_segmentation"]
        TaskConfigs --> KeyPoint["keypoint_detection"]
        TaskConfigs --> Caption["captioning"]
        TaskConfigs --> PanopticSeg["panoptic_segmentation"]
    end
    
    ObjDet --> ObjDetParams["- quantization_bins\n- max_instances_per_image\n- eos_token_weight\n- noise_bbox_weight"]
    InstSeg --> InstSegParams["- max_points_per_object\n- ensemble parameters\n- crop_to_bbox"]
    KeyPoint --> KeyPointParams["- max_points_per_object\n- invisible_token_weight\n- crop_to_bbox_pad_scale"]
    Caption --> CaptionParams["- captions_per_image\n- input_seq_drop_rate"]
    PanopticSeg --> PanSegParams["- object_order\n- min_pixels"]
```

Sources: [configs/config_multi_task.py:43-175]()

## Creating and Customizing Configurations

To create a new configuration or customize an existing one:

1. Start with an existing configuration file as a template
2. Modify the `get_config()` function to accept your desired configuration parameters
3. Update the configuration dictionaries for your specific needs
4. Ensure all required parameters for your tasks and models are properly defined

When creating a custom configuration, pay attention to:
- Vocabulary sizes and shifts (must be large enough for all tasks)
- Image sizes (consistent across model and tasks)
- Task-specific parameters (transforms, max instances, etc.)
- Relationships between tasks (for multi-task configurations)

Sources: [configs/config_det_finetune.py:28-142](), [configs/config_multi_task.py:27-255]()

## Checkpoint Configuration

The configuration system supports specifying pretrained checkpoints and evaluation checkpoints:

```mermaid
flowchart LR
    subgraph "Checkpoint Configuration"
        PretrainedFunctions["get_obj365_pretrained_checkpoint()"] --> PretrainedPath["Pretrained Checkpoint Path"]
        PretrainedPath --> ModelConfig["model.pretrained_ckpt"]
        
        EvalCheckpointFunctions["get_coco_finetuned_checkpoint()"] --> EvalPath["Evaluation Checkpoint Path"]
        EvalPath --> EvalConfig["eval.checkpoint_dir"]
    end
```

Sources: [configs/config_det_finetune.py:147-170](), [configs/config_multi_task.py:258-284]()

## Using the Configuration System

To use a configuration:

1. Import the configuration module
2. Call the `get_config()` function with optional configuration string
3. Pass the configuration to the model, trainer, or evaluation code

Example:
```python
from configs import config_det_finetune

# Get default configuration
config = config_det_finetune.get_config()

# Or get a specific configuration variant
config = config_det_finetune.get_config('object_detection@coco/2017_object_detection,vit-b')
```

The configuration string format is typically `task@dataset,architecture`, where multiple tasks can be combined with `+`.

Sources: [configs/config_det_finetune.py:28-32](), [configs/config_multi_task.py:27-36]()

This documentation covers the main aspects of the Pix2Seq configuration system. For information about specific model architectures, see [Model Architecture](#3.1).

---

