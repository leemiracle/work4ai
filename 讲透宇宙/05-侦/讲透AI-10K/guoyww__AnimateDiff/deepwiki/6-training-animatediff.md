<!-- source: DeepWiki mcp.deepwiki.com · repo guoyww/AnimateDiff · page 6 Training AnimateDiff · fetched 2026-11-19 -->

# Training AnimateDiff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)

</details>



This document provides instructions for training your own AnimateDiff models. AnimateDiff is designed as a plug-and-play module that turns text-to-image diffusion models into animation generators without specific tuning. If you're looking for information on how to use pre-trained AnimateDiff models for inference, see [Using AnimateDiff](#4).

## Training Pipeline Overview

Training AnimateDiff involves three main stages as illustrated in the diagram below:

```mermaid
flowchart TB
    subgraph "1. Alleviate Negative Effects"
        DomainAdapter["Domain Adapter Training"]
    end
    
    subgraph "2. Learn Motion Priors"
        MotionModule["Motion Module Training"]
    end
    
    subgraph "3. Adapt to New Patterns (Optional)"
        MotionLoRA["MotionLoRA Training"]
    end
    
    DomainAdapter --> MotionModule
    MotionModule --> MotionLoRA
    
    class DomainAdapter,MotionModule,MotionLoRA secondaryNode
```

1. **Alleviate Negative Effects**: Training domain adapters to fit defective visual artifacts (e.g., watermarks) in the training dataset, which helps with disentangled learning of motion and spatial appearance.

2. **Learn Motion Priors**: Training motion modules to learn real-world motion patterns from videos.

3. **Adapt to New Patterns (Optional)**: Training MotionLoRA to efficiently adapt motion modules for specific motion patterns (camera zooming, rolling, etc.).

Sources: `README.md:106-119`

## Dataset Preparation

AnimateDiff is trained on the WebVid10M dataset, which contains 10 million video clips and their corresponding metadata.

### Dataset Setup

Before training, you need to:

1. Download the video files and the `.csv` annotations of WebVid10M to your local machine
2. Place all video files in a single folder (this is the default setup expected by the dataset loader)
3. Ensure the CSV annotation file is accessible

```mermaid
flowchart LR
    WebVid["WebVid10M"] --> Videos["Video Files\n(Single Folder)"]
    WebVid --> CSV["CSV Annotations"]
    Videos --> DataLoader["animatediff/data/dataset.py"]
    CSV --> DataLoader
    DataLoader --> TrainingPipeline["Training Pipeline"]
```

Sources: `__assets__/docs/animatediff.md:3-6`

### Configuration

After preparing the dataset, update the data paths in the configuration YAML files located in the `configs/training/` folder:

```yaml
train_data:
  csv_path: [Replace with .csv Annotation File Path]
  video_folder: [Replace with Video Folder Path]
  sample_size: 256
```

Other training parameters such as learning rate, epochs, and validation settings are also included in these configuration files.

Sources: `__assets__/docs/animatediff.md:8-14`

## Training Process

### Training System Architecture

The following diagram illustrates the overall training system architecture:

```mermaid
flowchart TB
    subgraph Data
        WebVid["WebVid10M Dataset"]
        WebVid --> DataLoader["WebVid10M DataLoader"]
    end
    
    subgraph Models
        DataLoader --> Process["Convert to Latents\nAdd Noise"]
        Process --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> Update["Optimizer Step"]
        
        InitModels["Load Models"]
        InitModels --> Freeze["Freeze VAE\nFreeze Text Encoder"]
        InitModels --> UNetSetup["UNet"]
        UNetSetup --> Trainable["Set Trainable Modules"]
        Trainable --> OptimizerInit["Initialize Optimizer"]
        OptimizerInit --> Forward
    end
    
    subgraph Periodic
        Update --> Check["Check Current Step"]
        Check --> Validation["Run Validation"]
        Check --> Save["Save Checkpoint"]
        Check --> Continue["Continue Training"]
        Continue --> DataLoader
    end
    
    TrainScript["train.py"] --> DataLoader
    TrainScript --> InitModels
    ConfigFile["Configuration YAML"] --> TrainScript
```

In this architecture:
- The WebVid10M dataset is loaded and processed
- Models are initialized, with the VAE and Text Encoder frozen
- Only specific modules in the UNet are set as trainable
- Training proceeds with forward pass, loss calculation, backward pass, and optimization
- Checkpoints are saved periodically and validation is performed

Sources: `README.md:141-143`

### Training Commands

#### Stage 1: Fine-tuning the UNet's Image Layers

To train the domain adapter (alleviate negative effects from dataset):

```bash
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/image_finetune.yaml
```

#### Stage 2: Training Motion Modules

To train the motion modules (learn temporal patterns):

```bash
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/training.yaml
```

Sources: `__assets__/docs/animatediff.md:19-26`

### Motion Module Architecture

The motion module is integrated into different resolution levels of the UNet model:

```mermaid
flowchart TB
    subgraph "UNet3DConditionModel"
        Down["Down Blocks"] --> Mid["Mid Block"] --> Up["Up Blocks"]
        
        Down --> DownMM["Motion Modules"]
        Mid --> MidMM["Motion Module"]
        Up --> UpMM["Motion Modules"]
        
        DownMM --> TempTrans1["Temporal Transformer"]
        MidMM --> TempTrans2["Temporal Transformer"]
        UpMM --> TempTrans3["Temporal Transformer"]
        
        TempTrans1 --> TempAtt1["Temporal Attention"]
        TempTrans2 --> TempAtt2["Temporal Attention"]
        TempTrans3 --> TempAtt3["Temporal Attention"]
    end
```

During training, these motion modules learn to capture temporal relationships across video frames, enabling the generation of coherent animations.

Sources: `README.md:106-119`

## Model Versions and Training Requirements

Different versions of AnimateDiff have different training requirements and capabilities:

### AnimateDiff v1 (2023.07)

The initial release with basic motion modules.
- Models: `mm_sd_v14.ckpt`, `mm_sd_v15.ckpt`

### AnimateDiff v2 (2023.09)

Trained with larger resolution and batch size, significantly improving motion quality and diversity.
- Main model: `mm_sd_v15_v2.ckpt`
- Also includes MotionLoRA for eight basic camera movements (e.g., zoom in/out, pan left/right)

### AnimateDiff v3 (2023.12)

Uses Domain Adapter LoRA for image model fine-tuning and implements SparseCtrl encoders.
- Domain adapter: `v3_sd15_adapter.ckpt`
- Motion module: `v3_sd15_mm.ckpt`
- SparseCtrl encoders: `v3_sd15_sparsectrl_scribble.ckpt`, `v3_sd15_sparsectrl_rgb.ckpt`

Sources: `README.md:141-213`

## Advanced Training: MotionLoRA

MotionLoRA adapters allow for controlling specific motion patterns such as camera movements. They are much smaller than full motion modules (only 77MB per model) and can be trained after the main motion module training.

The training process for MotionLoRA would involve:

1. Starting with a pre-trained motion module
2. Training LoRA adapters for specific motion patterns using video examples of those motions
3. The LoRA adapters can then be applied to the motion module at inference time to control the generated animation

Sources: `README.md:229-232`

## Technical Implementation Details

The training implementation involves several key components:

1. **Data Loading**: The `animatediff/data/dataset.py` file handles loading and preprocessing of the WebVid10M dataset.

2. **Model Architecture**: The UNet3DConditionModel incorporates motion modules that add temporal processing capabilities.

3. **Training Loop**: The training loop includes:
   - Loading and preprocessing video frames
   - Converting frames to latent space using the VAE
   - Adding noise according to the diffusion schedule
   - Forward pass through the UNet with motion modules
   - Computing loss and backpropagation
   - Updating model parameters
   - Periodic validation and checkpoint saving

4. **Configuration**: YAML files in the `configs/training/` directory control all aspects of training, including:
   - Dataset paths and preprocessing
   - Model architecture
   - Training hyperparameters (learning rate, batch size, etc.)
   - Validation frequency and checkpointing

Sources: `README.md:141-143`

## Training Tips and Best Practices

1. **Hardware Requirements**:
   - A GPU with at least 24GB VRAM is recommended
   - Training the full motion module may require multiple GPUs or gradient accumulation

2. **Dataset Considerations**:
   - Start with a subset of WebVid10M to test your setup
   - Ensure videos are preprocessed consistently (resolution, frame rate, etc.)

3. **Training Stability**:
   - Begin with a lower learning rate and gradually increase if training is stable
   - Monitor training loss carefully and adjust hyperparameters as needed
   - Save checkpoints frequently to avoid losing progress

4. **Validation**:
   - Set up periodic validation to generate test animations
   - Subjective evaluation is important as metrics may not fully capture animation quality

5. **Resource Management**:
   - The full WebVid10M dataset is large (~2TB), so ensure sufficient storage
   - Consider using gradient checkpointing if memory is limited

Sources: `README.md`, `__assets__/docs/animatediff.md`

## Conclusion

Training AnimateDiff involves preparing the WebVid10M dataset, configuring training parameters, and running the training script for the different components (domain adapters, motion modules, and optionally MotionLoRA). The process requires substantial computational resources but results in a model that can convert static text-to-image diffusion models into animation generators.

For further details on using the trained models, refer to [Using AnimateDiff](#4) and [Advanced Usage](#5) in the wiki.

---

