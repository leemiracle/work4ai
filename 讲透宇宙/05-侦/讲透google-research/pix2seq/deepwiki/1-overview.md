<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Pix2Seq repository, a comprehensive framework for transforming computer vision tasks into sequence generation problems. The codebase implements a unified approach to handle various vision tasks through generative modeling techniques, supporting both autoregressive and diffusion models.

## Purpose of Pix2Seq

Pix2Seq converts traditional computer vision tasks into sequence generation problems, providing a language-like interface for visual understanding. This approach enables a single architecture to handle multiple tasks such as object detection, instance segmentation, keypoint detection, and image captioning by generating appropriate sequences for each task.

The system treats vision tasks as sequence-to-sequence problems, where:
- Input: An image processed through an encoder to extract features
- Output: A sequence of tokens representing task-specific information (coordinates, classes, mask points, etc.)

For more detailed information about the key concepts behind Pix2Seq, see [Key Concepts](#1.1).

Sources: [README.md:3-4]()

## System Overview

Pix2Seq employs an encoder-decoder architecture that processes images and generates sequences:

```mermaid
flowchart LR
    subgraph "Pix2Seq Core Architecture"
        Image["Input Image"] --> Encoder["Image Encoder\n(ViT/ResNet/FIT)"]
        Encoder --> Features["Image Features"]
        Features --> Decoder["Sequence Decoder\n(Autoregressive/Diffusion)"]
        Decoder --> Sequence["Output Sequence"]
        Sequence --> TaskSpecific["Task-Specific\nPostprocessing"]
    end
```

The main components include:

1. **Image Encoder**: Extracts visual features from input images
   - Supports multiple architectures: Vision Transformer (ViT), ResNet, and Feature Interaction Transformer (FIT)

2. **Sequence Decoder**: Generates task-specific sequences
   - **Autoregressive Decoder**: Generates one token at a time, conditioned on previous tokens
   - **Diffusion Decoder**: Uses diffusion models for sequence generation

3. **Task-Specific Processing**: Interprets the generated sequences according to the task (detection, segmentation, etc.)

Sources: [README.md:3-4](), [README.md:13-19]()

## Task Support

Pix2Seq supports multiple computer vision tasks through a unified sequence generation interface:

```mermaid
flowchart TD
    subgraph "Task Implementations in Pix2Seq"
        TaskInterface["Sequence Interface"]
        
        TaskInterface --> ObjDet["Object Detection\n(tasks/object_detection.py)"]
        TaskInterface --> InstSeg["Instance Segmentation\n(tasks/instance_segmentation.py)"]
        TaskInterface --> Keypoint["Keypoint Detection\n(tasks/keypoint_detection.py)"]
        TaskInterface --> Caption["Image Captioning\n(tasks/captioning.py)"]
        TaskInterface --> PanopticDiff["Panoptic Diffusion\n(tasks/panoptic_diffusion.py)"]
        
        ObjDet -->|"[x1, y1, x2, y2, class]"| Boxes["Bounding Boxes"]
        InstSeg -->|"[x1, y1, x2, y2, mask_points]"| Masks["Instance Masks"]
        Keypoint -->|"[x1, y1, x2, y2, keypoints]"| Points["Keypoint Coordinates"]
        Caption -->|"[text_tokens]"| Text["Text Description"]
        PanopticDiff -->|"Diffusion Process"| PanopticSeg["Panoptic Segmentation"]
    end
```

Each task converts its specific visual elements into a sequence format:

1. **Object Detection**: Generates sequences of bounding box coordinates and class labels
2. **Instance Segmentation**: Generates bounding boxes with additional mask point coordinates
3. **Keypoint Detection**: Generates bounding boxes with keypoint coordinates
4. **Image Captioning**: Generates text tokens describing the image content
5. **Panoptic Diffusion**: Uses diffusion models for panoptic segmentation

Sources: [README.md:53-58](), [README.md:118-164]()

## Model Architecture

The Pix2Seq codebase implements several model architectures for both encoding and decoding:

```mermaid
classDiagram
    class Model {
        +__init__(config)
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded)
    }
    
    class EncoderTypes {
        VisionTransformer
        ResNetTransformer
        FITEncoder
    }
    
    class DecoderTypes {
        AutoregressiveDecoder
        DiffusionDecoder
    }
    
    class TransformerEncoder {
        +__init__(config)
        +call(x, mask, training, ret_list)
    }
    
    class VisionTransformer {
        +__init__(config)
        +call(x, training)
    }
    
    class ResNetTransformer {
        +__init__(config)
        +call(x, training)
    }
    
    class AutoregressiveDecoder {
        +__init__(config)
        +call(tokens, encoded, training)
        +infer(prompt, encoded, max_seq_len)
    }
    
    class FIT {
        +__init__(config)
        +call(x, y, training)
    }
    
    class Task {
        +__init__(config)
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs)
    }
    
    Model --> EncoderTypes : uses
    Model --> DecoderTypes : uses
    
    EncoderTypes --> VisionTransformer : includes
    EncoderTypes --> ResNetTransformer : includes
    EncoderTypes --> FIT : includes
    
    DecoderTypes --> AutoregressiveDecoder : includes
    DecoderTypes --> FIT : includes
    
    Task --> Model : uses
```

Key architectural components:

1. **Encoders**:
   - **Vision Transformer (ViT)**: Processes images as sequences of patches
   - **ResNet Transformer**: Uses ResNet backbone with transformer layers
   - **FIT (Feature Interaction Transformer)**: A novel architecture with far-reaching interleaved transformers

2. **Decoders**:
   - **Autoregressive Decoder**: Generates sequences token by token
   - **Diffusion Decoder**: Uses diffusion models for sequence generation

3. **Tasks**: Each task implementation handles preprocessing, inference, and postprocessing for its specific requirements

Sources: [README.md:13-15](), [README.md:18-19](), [README.md:23-51]()

## Configuration System

Pix2Seq uses a flexible configuration system to specify model architectures, tasks, datasets, and training parameters:

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config["Config"]
        Config --> ModelConfig["model: dict"]
        Config --> DatasetConfig["dataset: dict"]
        Config --> TaskConfig["task: dict"]
        Config --> OptimizationConfig["optimization: dict"]
        Config --> TrainConfig["train: dict"]
        Config --> EvalConfig["eval: dict"]
        
        ModelConfig --> EncoderType["encoder_name\n(vit, resnet, fit)"]
        ModelConfig --> EncoderVariant["encoder_variant\n(B/L for ViT, etc.)"]
        ModelConfig --> ImageSize["image_size"]
        ModelConfig --> MaxSeqLen["max_seq_len"]
        ModelConfig --> PretrainedCkpt["pretrained_ckpt"]
        
        TaskConfig --> TaskName["task_name\n(object_detection, etc.)"]
        TaskConfig --> TaskParams["task-specific parameters"]
        
        DatasetConfig --> DatasetName["dataset_name"]
        DatasetConfig --> DatasetParams["dataset parameters"]
    end
```

The configuration system supports:

1. **Model configuration**: Specifies encoder type, image size, sequence length, etc.
2. **Task configuration**: Defines the task type and its specific parameters
3. **Dataset configuration**: Specifies the dataset and its parameters
4. **Training configuration**: Defines batch size, epochs, etc.
5. **Evaluation configuration**: Specifies evaluation parameters and metrics

Key configuration files include:
- `config_det_finetune.py`: For object detection fine-tuning
- `config_multi_task.py`: For multi-task training and evaluation
- `config_diffusion_*.py`: For diffusion models

Sources: [README.md:92-99](), [README.md:109-110](), [README.md:118-122]()

## Available Models and Checkpoints

Pix2Seq provides several pretrained checkpoints for various tasks:

| Task Type | Backbone Options | Image Sizes | Available In |
|-----------|------------------|-------------|--------------|
| Object Detection | ResNet-50, ResNet-50 (C4), ViT-B, ViT-L | 640×640, 1024×1024, 1333×1333 | Cloud Storage |
| Multi-task Models | ViT-B | 640×640, 1024×1024 | Cloud Storage |

These pretrained models can be used for inference or fine-tuning on custom datasets.

Sources: [README.md:26-59]()

## Extension Components

The Pix2Seq repository includes several extensions beyond the core functionality:

1. **FitTransformer (FIT)**: A novel architecture with far-reaching interleaved transformers that can be used as an encoder, diffusion decoder, or autoregressive decoder

2. **Diffusion Models**:
   - **Bit Diffusion**: For generating discrete data
   - **RIN (Recursive Iterative Network)**: For scalable adaptive computation
   - **Panoptic Diffusion**: For panoptic segmentation tasks

For more detailed information about these extensions, see [FIT Architecture](#3.1.2) and [Diffusion Models](#5).

Sources: [README.md:13-21](), [README.md:202-244]()

The Pix2Seq repository offers a flexible and unified approach to computer vision tasks through sequence generation, supporting multiple architectures and tasks within a consistent framework.

---

