<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 6 Model Training · fetched 2026-11-24 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive information about training the FILM (Frame Interpolation for Large Motion) neural network model from scratch. It covers the training pipeline, configuration options, required datasets, loss functions, and the process for exporting trained models.

For information about running inference with pre-trained models, see [Command-line Interfaces](#3). For dataset preparation, refer to [Dataset Processing](#5).

## Training Overview

The FILM model can be trained using the official training script with various configuration options. Training requires frame triplets organized in TFRecord format and can be run with different loss functions depending on the desired characteristics of the output model.

Sources: [README.md:162-195]()

## Training Pipeline

The training pipeline for the FILM model involves several components, from dataset preparation to model checkpointing and evaluation.

```mermaid
flowchart TD
    A["Raw Frame Triplets"] --> B["TFRecord Creation"]
    B --> C["TFRecord Files"]
    
    C --> D["Data Loader"]
    D --> E["Data Augmentation"]
    E --> F["Model Training Loop"]
    
    G["Model Configuration (Gin)"] --> F
    H["Loss Function"] --> F
    
    F --> I["Model Checkpoints"]
    F --> J["TensorBoard Metrics"]
    I --> K["SavedModel Export"]
    
    subgraph "Training Infrastructure"
        D
        E
        F
        J
    end
    
    subgraph "Configuration"
        G
        H
    end
    
    subgraph "Output Artifacts"
        I
        K
    end
```

Sources: [README.md:162-195]()

## Dataset Preparation

Before training, you need to prepare your datasets in TFRecord format. The repository provides scripts for converting common benchmark datasets to the required format.

### TFRecord Creation

The FILM model training requires frame triplets (three consecutive frames) stored in TFRecord format. The repository includes scripts for creating these records from various datasets:

```mermaid
flowchart LR
    A["Raw Dataset Images"] --> B["TFRecord Creation Scripts"]
    B --> C["TFRecord Files"]
    
    subgraph "Creation Scripts"
        D["create_vimeo90K_tfrecord"]
        E["create_middlebury_tfrecord"]
        F["create_ucf101_tfrecord"]
        G["create_xiph_tfrecord"]
    end
    
    B --- D
    B --- E
    B --- F
    B --- G
```

Example command to create a TFRecord from the Middlebury dataset:

```bash
python3 -m datasets.create_middlebury_tfrecord \
  --input_dir=<root folder of middlebury-other> \
  --output_tfrecord_filepath=<output tfrecord filepath> \
  --num_shards=3
```

Sources: [README.md:127-160]()

## Configuration Options

FILM training is configured using Gin configuration files. The repository provides three main configuration files based on different loss functions.

| Configuration File | Loss Function | Description |
|--------------------|--------------|-------------|
| film_net-L1.gin | L1 Loss | Simple pixel-wise L1 loss |
| film_net-VGG.gin | VGG Loss | Perceptual loss using VGG network features |
| film_net-Style.gin | Style Loss | Combined perceptual and style transfer losses |

Sources: [README.md:162-176]()

## Training Command

To start training a FILM model, use the following command:

```bash
python3 -m training.train \
   --gin_config training/config/<config filename>.gin \
   --base_folder <base folder for all training runs> \
   --label <descriptive label for the run>
```

By default, the training utilizes all available GPUs. To train on CPU or for debugging purposes, add the `--mode cpu` flag.

Sources: [README.md:177-184]()

## Training Output Structure

After training completes, the following folder structure is created:

```
<base_folder>/
├── <label>/
│   ├── config.gin
│   ├── eval/
│   ├── train/
│   ├── saved_model/
```

Where:
- `config.gin` is the saved configuration
- `eval/` contains evaluation metrics
- `train/` contains training checkpoints and logs
- `saved_model/` contains the exported TensorFlow SavedModel

Sources: [README.md:185-195]()

## Loss Functions

The FILM model can be trained with different loss functions, each providing different characteristics in the resulting model.

```mermaid
flowchart TD
    A["FILM Training"] --> B["Loss Functions"]
    
    B --> C["L1 Loss"]
    B --> D["VGG Loss"]
    B --> E["Style Loss"]
    
    C --> F["film_net-L1.gin"]
    D --> G["film_net-VGG.gin"]
    E --> H["film_net-Style.gin"]
    
    subgraph "Loss Characteristics"
        I["Pixel Accuracy"]
        J["Perceptual Quality"]
        K["Style Preservation"]
    end
    
    C --> I
    D --> J
    E --> K
    E --> J
```

### Loss Function Characteristics

| Loss Function | Strengths | Use Case |
|---------------|-----------|----------|
| L1 Loss | Better pixel-wise accuracy, lower perceptual quality | When absolute pixel accuracy is critical |
| VGG Loss | Better perceptual quality, may sacrifice some pixel accuracy | General purpose interpolation with good visual quality |
| Style Loss | Best perceptual quality, preserves style elements | High-quality visual results, especially for artistic content |

Sources: [README.md:162-176]()

## Building a SavedModel

Once training is complete, you can build a SavedModel for inference. A SavedModel is automatically created at the end of training, but you can also manually create one from checkpoints using:

```bash
python3 -m training.build_saved_model_cli \
   --base_folder <base folder of training sessions> \
   --label <the name of the run>
```

The SavedModel will be saved at `<base_folder>/<label>/saved_model`.

Sources: [README.md:197-210]()

## Training on Custom Datasets

To train on your own dataset:

1. Organize your data as frame triplets (3 consecutive frames)
2. Create a TFRecord conversion script similar to the existing ones
3. Convert your data to TFRecord format
4. Update the Gin configuration file to point to your TFRecord
5. Run the training command with your configuration

The frame triplets should be in the correct order and represent consecutive frames from a video sequence.

Sources: [README.md:127-160]()

## Advanced Configuration

The training script uses Gin configuration for detailed model settings. These configurations control model architecture, training hyperparameters, and data processing.

Key configuration parameters include:

- Learning rate and schedule
- Batch size
- Network architecture details
- Data augmentation options
- Loss function weights and parameters

To customize these settings, create a copy of one of the existing configuration files and modify the parameters as needed.

Sources: [README.md:162-176]()

## Hardware Requirements

Training the FILM model requires substantial computational resources:

- NVIDIA GPU with at least 16GB VRAM recommended
- CUDA 11.2.1 and cuDNN 8.1.0 
- At least 32GB system RAM

For faster training, multiple GPUs can be utilized as the training script automatically uses all available GPUs.

Sources: [README.md:40-50]()

## Training Progress Monitoring

During training, progress can be monitored using TensorBoard:

```bash
tensorboard --logdir=<base_folder>/<label>
```

This provides visualization of:
- Training and validation loss
- Image samples
- Model metrics
- Learning rate schedule

Sources: [README.md:185-195]()

## Evaluation During Training

The training script periodically evaluates the model on a validation set. These metrics are saved in the `eval/` directory and can be visualized in TensorBoard.

For full benchmark evaluation after training, see [Evaluation](#7).

Sources: [README.md:185-195](), [README.md:211-236]()

---

