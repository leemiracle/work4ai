<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/watermark-anything · page 4 Training · fetched 2026-11-28 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the training process for the Watermark Anything (WAM) system. It covers the two-stage training pipeline, key configuration parameters, and the commands needed to train your own watermarking model. For detailed information about specific training stages, see [Pretraining](#4.1) and [Finetuning](#4.2).

## Training Pipeline Overview

The Watermark Anything model employs a two-stage training pipeline designed to achieve both robustness and imperceptibility. This approach allows the model to create watermarks that can withstand various image transformations while remaining visually imperceptible.

```mermaid
flowchart LR
    A["Training Data"] --> B["Pretraining Stage"]
    B --> C["Finetuning Stage"]
    C --> D["Trained Model"]
    D --> E["Checkpoint Files"]
    
    subgraph "Stage 1: Robustness"
        B
        F["Augmentation Training"]
        G["Watermark Accuracy Loss"]
    end
    
    subgraph "Stage 2: Imperceptibility & Multi-WM"
        C
        H["JND Attenuation"]
        I["Multiple Watermarks"]
    end
    
    B --> F
    F --> G
    G --> C
    C --> H
    C --> I
```

Sources: [README.md:208-241]()

## Training Configuration Parameters

The training process is controlled by numerous parameters that affect the model's performance, balancing between watermark robustness and image quality. Below are the key parameters used in both training stages:

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `augmentation_config` | YAML file specifying image transformations for training | `configs/all_augs.yaml` |
| `extractor_model` | Model architecture for watermark extraction | `sam_base` |
| `embedder_model` | Model architecture for watermark embedding | `vae_small` |
| `img_size` | Size of input images for training | 256 |
| `batch_size` | Number of images per batch | 8-16 |
| `epochs` | Number of training epochs | 200-300 |
| `optimizer` | Optimization algorithm with parameters | `AdamW,lr=5e-5` |
| `scheduler` | Learning rate scheduler | `CosineLRScheduler` |
| `nbits` | Number of bits in watermark message | 32 |
| `scaling_w` | Watermark strength factor | 0.3-2.0 |
| `attenuation` | JND module for imperceptibility | `jnd_1_3_blue` |
| `lambda_w` | Weight for watermark loss | 1.0 |
| `lambda_w2` | Weight for additional watermark losses | 6.0-10.0 |

Sources: [README.md:214-240]()

## Training Data Requirements

The model is trained using dataset with high-quality images. The examples in the repository use the COCO dataset, though the released model was trained on the Segment Anything (SA-1B) dataset.

```mermaid
flowchart TD
    A["Dataset"] --> B["Training Split"]
    A --> C["Validation Split"]
    
    B --> D["Image Directory"]
    B --> E["Annotation File"]
    
    C --> F["Image Directory"]
    C --> G["Annotation File"]
    
    H["train.py Script"] --> I["Dataset Parameters"]
    
    I --> J["train_dir"]
    I --> K["train_annotation_file"]
    I --> L["val_dir"]
    I --> M["val_annotation_file"]
```

Sources: [README.md:222-224](), [README.md:238-240]()

## Training Process Stages

### Pretraining for Robustness

The pretraining stage focuses on training the model to generate watermarks that can withstand various image transformations. This is achieved by applying a wide range of augmentations to watermarked images during training.

Key characteristics of the pretraining stage:
- Uses extensive augmentations defined in the augmentation config
- Focuses on watermark robustness by maximizing watermark accuracy after transformations
- Uses a lower `scaling_w` value (0.3) to start with subtle watermarks
- Higher emphasis on watermark loss (λ_w and λ_w2)
- No perceptual or image distortion losses used at this stage

Example pretraining command:

```bash
torchrun --nproc_per_node=2  train.py \
    --local_rank -1  --output_dir <PRETRAINING_OUTPUT_DIRECTORY> \
    --augmentation_config configs/all_augs.yaml --extractor_model sam_base --embedder_model vae_small \
    --img_size 256 --batch_size 16 --batch_size_eval 32 --epochs 300 \
    --optimizer "AdamW,lr=5e-5" --scheduler "CosineLRScheduler,lr_min=1e-6,t_initial=300,warmup_lr_init=1e-6,warmup_t=10" \
    --seed 42 --perceptual_loss none --lambda_i 0.0 --lambda_d 0.0 --lambda_w 1.0 --lambda_w2 10.0 \
    --nbits 32 --scaling_i 1.0 --scaling_w 0.3 \
    --train_dir <COCO_TRAIN_DIRECTORY_PATH> --train_annotation_file <COCO_TRAIN_ANNOTATION_FILE_PATH> \
    --val_dir <COCO_VALIDATION_DIRECTORY_PATH> --val_annotation_file <COCO_VALIDATION_ANNOTATION_FILE_PATH>
```

Sources: [README.md:210-224]()

### Finetuning for Imperceptibility and Multiple Watermarks

The finetuning stage builds upon the robustness achieved in pretraining, focusing on making watermarks visually imperceptible and adding support for multiple watermarks in a single image.

Key characteristics of the finetuning stage:
- Starts from the checkpoint produced in the pretraining stage
- Introduces JND (Just Noticeable Difference) attenuation to improve imperceptibility
- Enables training with multiple watermarks per image
- Uses a higher `scaling_w` value (2.0) for stronger watermarks
- Adds roll probability to simulate watermark position changes
- Continues with a similar loss structure but with adjusted weights

Example finetuning command:

```bash
torchrun --nproc_per_node=8 train.py \
    --local_rank 0 --debug_slurm --output_dir <FINETUNING_OUTPUT_DIRECTORY>\
    --augmentation_config configs/all_augs_multi_wm.yaml --extractor_model sam_base --embedder_model vae_small \
    --resume_from <PRETRAINING_OUTPUT_DIRECTORY>/checkpoint.pth \
    --attenuation jnd_1_3_blue --img_size 256 --batch_size 8 --batch_size_eval 16 --epochs 200 \
    --optimizer "AdamW,lr=1e-4" --scheduler "CosineLRScheduler,lr_min=1e-6,t_initial=100,warmup_lr_init=1e-6,warmup_t=5" \
    --seed 42 --perceptual_loss none --lambda_i 0 --lambda_d 0 --lambda_w 1.0 --lambda_w2 6.0 \
    --nbits 32 --scaling_i 1.0 --scaling_w 2.0 --multiple_w 1 --roll_probability 0.2 \
    --train_dir <COCO_TRAIN_DIRECTORY_PATH> --train_annotation_file <COCO_TRAIN_ANNOTATION_FILE_PATH> \
    --val_dir <COCO_VALIDATION_DIRECTORY_PATH> --val_annotation_file <COCO_VALIDATION_ANNOTATION_FILE_PATH>
```

Sources: [README.md:227-240]()

## Training Script Architecture

The `train.py` script orchestrates the entire training process, connecting the configuration parameters to the model components.

```mermaid
classDiagram
    class "train.py" {
        +parse_args()
        +setup_model()
        +train_one_epoch()
        +evaluate()
        +save_checkpoint()
    }
    
    class "Wam" {
        +embedder
        +extractor
        +augmenter
        +attenuation
        +scaling_w
        +scaling_i
    }
    
    class "Optimizer" {
        +AdamW
        +learning_rate
    }
    
    class "Scheduler" {
        +CosineLRScheduler
        +warmup_t
        +t_initial
    }
    
    class "Dataset" {
        +images
        +annotations
    }
    
    class "Augmentations" {
        +configs/all_augs.yaml
        +configs/all_augs_multi_wm.yaml
    }
    
    "train.py" --> "Wam": instantiates
    "train.py" --> "Optimizer": configures
    "train.py" --> "Scheduler": configures
    "train.py" --> "Dataset": loads
    "train.py" --> "Augmentations": applies
```

Sources: [README.md:214-240]()

## Trade-off Control

A critical aspect of training is controlling the trade-off between imperceptibility and robustness. This is primarily controlled by the `scaling_w` parameter:

```mermaid
flowchart LR
    A["scaling_w Parameter"] --> B{"Trade-off Control"}
    B -->|"Lower value (e.g., 0.3)"| C["Higher Imperceptibility"]
    B -->|"Higher value (e.g., 2.0)"| D["Higher Robustness"]
    
    C --> E["Better Image Quality"]
    C --> F["Lower Watermark Robustness"]
    
    D --> G["Stronger Watermark Signal"]
    D --> H["More Visible Artifacts"]
```

During training, the model starts with a lower `scaling_w` value (0.3) in the pretraining stage to focus on learning the fundamentals of watermark embedding and extraction. In the finetuning stage, this value is increased (2.0) to strengthen the watermark signal while using the JND attenuation to maintain visual quality.

After training, users can further adjust this parameter at inference time to find the optimal balance for their specific use case. See [Imperceptibility vs. Robustness](#6) for more details on this trade-off.

Sources: [README.md:106-108](), [README.md:214-240]()

## Checkpoint Management

Training produces checkpoint files that contain the trained model weights and can be loaded for further training or inference.

```mermaid
flowchart LR
    A["Pretraining"] --> B["checkpoint.pth"]
    B --> C["Finetuning"]
    C --> D["Final Checkpoint"]
    D --> E["Inference"]
    
    F["--output_dir Parameter"] --> G["Checkpoint Directory"]
    H["--resume_from Parameter"] --> I["Load Previous Checkpoint"]
```

The `--output_dir` parameter specifies where to save checkpoints during training. The `--resume_from` parameter is used to load a previous checkpoint for finetuning or continuing training.

Sources: [README.md:214-240]()

## Distributed Training

The Watermark Anything model supports distributed training using PyTorch's `torchrun` utility. This allows training on multiple GPUs to accelerate the process.

```bash
torchrun --nproc_per_node=<NUM_GPUS> train.py [other parameters]
```

The `--nproc_per_node` parameter specifies the number of GPUs to use for training. The `--local_rank` parameter is used by PyTorch for distributed training coordination.

Sources: [README.md:214-240]()

---

