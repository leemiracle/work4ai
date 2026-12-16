<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page ESRGAN · fetched 2026-11-19 -->

# ESRGAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/enhanced_superresgan.png](assets/enhanced_superresgan.png)
- [implementations/esrgan/datasets.py](implementations/esrgan/datasets.py)
- [implementations/esrgan/esrgan.py](implementations/esrgan/esrgan.py)
- [implementations/esrgan/models.py](implementations/esrgan/models.py)
- [implementations/esrgan/test_on_image.py](implementations/esrgan/test_on_image.py)

</details>



## Purpose and Scope

This document covers the Enhanced Super-Resolution Generative Adversarial Network (ESRGAN) implementation in the PyTorch-GAN repository. ESRGAN is an advanced architecture for single image super-resolution that builds upon SRGAN with significant improvements in architecture and training methodology. This page explains the model architecture, training process, and how to use the implementation. For information about the basic Super-Resolution GAN, see [SRGAN](#4.4.1).

## Overview

ESRGAN enhances low-resolution images to high-resolution versions with improved texture detail and visual quality. This implementation provides a 4× upscaling factor and incorporates several key innovations:

1. Residual-in-Residual Dense Block (RRDB) network in the generator
2. Relativistic average GAN (RaGAN) for adversarial training
3. Perceptual loss using VGG19 feature maps
4. Multi-stage training strategy with pixel-wise warmup

```mermaid
graph TD
    subgraph "ESRGAN System Architecture"
        lr["Low-Resolution Image"] --> generator["Generator (RRDB)"]
        generator --> hr["Generated HR Image"]
        hr --> discriminator["Discriminator (VGG-style)"]
        hrReal["Real HR Image"] --> discriminator
        
        hr --> featureExtractor["Feature Extractor (VGG19)"]
        hrReal --> featureExtractor
        
        featureExtractor --> perceptualLoss["Perceptual Loss"]
        discriminator --> adversarialLoss["Relativistic Adversarial Loss"]
        hr --> pixelLoss["Pixel-wise Loss"]
        hrReal --> pixelLoss
    end
```

Sources: [implementations/esrgan/esrgan.py:108-144](implementations/esrgan/esrgan.py:108-144), [implementations/esrgan/models.py:8-15](implementations/esrgan/models.py:8-15)

## Model Architecture

### Generator

The generator transforms low-resolution images into high-resolution images using a deep network with Residual-in-Residual Dense Blocks (RRDB). This architecture enables better feature propagation and more stable training.

```mermaid
graph TD
    subgraph "Generator Architecture"
        input["Input LR Image"] --> conv1["First Conv Layer"]
        conv1 --> rrdbBlocks["RRDB Blocks (×23)"]
        rrdbBlocks --> conv2["Second Conv Layer"]
        conv1 --> addOp(("+"))
        conv2 --> addOp
        addOp --> upsampling["Upsampling Blocks (×2)"]
        upsampling --> conv3["Final Conv Layers"]
        conv3 --> output["Output HR Image"]
    end
```

The generator consists of:
1. Initial convolutional layer to extract shallow features
2. Multiple Residual-in-Residual Dense Blocks (default: 23)
3. Skip connection from first to last feature extraction layer
4. Upsampling modules using pixel shuffle (×4 total upscaling)
5. Final convolutional layers for reconstruction

Sources: [implementations/esrgan/models.py:60-93](implementations/esrgan/models.py:60-93)

### Residual-in-Residual Dense Block (RRDB)

The core innovation of ESRGAN is the RRDB structure, which combines residual learning with dense connections.

```mermaid
graph TD
    subgraph "Residual-in-Residual Dense Block (RRDB)"
        input["Input Features"] --> DRB1["Dense Residual Block 1"]
        DRB1 --> DRB2["Dense Residual Block 2"]
        DRB2 --> DRB3["Dense Residual Block 3"]
        DRB3 --> scale["× 0.2"]
        scale --> add(("+"))
        input --> add
        add --> output["Output Features"]
    end
    
    subgraph "Dense Residual Block"
        in["Input"] --> conv1["Conv 3×3"]
        conv1 --> leaky1["LeakyReLU"]
        
        in --> concat1(("Concat"))
        leaky1 --> concat1
        concat1 --> conv2["Conv 3×3"]
        conv2 --> leaky2["LeakyReLU"]
        
        concat1 --> concat2(("Concat"))
        leaky2 --> concat2
        concat2 --> conv3["Conv 3×3"]
        conv3 --> leaky3["LeakyReLU"]
        
        concat2 --> concat3(("Concat"))
        leaky3 --> concat3
        concat3 --> conv4["Conv 3×3"]
        conv4 --> leaky4["LeakyReLU"]
        
        concat3 --> concat4(("Concat"))
        leaky4 --> concat4
        concat4 --> conv5["Conv 3×3"]
        
        conv5 --> scale2["× 0.2"]
        scale2 --> add2(("+"))
        in --> add2
        add2 --> out["Output"]
    end
```

Sources: [implementations/esrgan/models.py:18-57](implementations/esrgan/models.py:18-57)

### Discriminator

The discriminator follows a VGG-style architecture with multiple convolutional layers. It outputs a patch-based prediction map rather than a single scalar value for enhanced training stability.

```mermaid
graph TD
    subgraph "Discriminator Architecture"
        input["Input HR Image"] --> block1["Discriminator Block 1<br>(64 filters)"]
        block1 --> block2["Discriminator Block 2<br>(128 filters)"]
        block2 --> block3["Discriminator Block 3<br>(256 filters)"]
        block3 --> block4["Discriminator Block 4<br>(512 filters)"]
        block4 --> convFinal["Final Conv Layer<br>(1 channel output)"]
        convFinal --> output["Patch Validity Map"]
    end
    
    subgraph "Discriminator Block"
        in["Input"] --> conv1["Conv 3×3, stride=1"]
        conv1 --> bn1["BatchNorm"]
        bn1 --> leaky1["LeakyReLU(0.2)"]
        leaky1 --> conv2["Conv 3×3, stride=2"]
        conv2 --> bn2["BatchNorm"]
        bn2 --> leaky2["LeakyReLU(0.2)"]
        leaky2 --> out["Output"]
    end
```

Sources: [implementations/esrgan/models.py:96-127](implementations/esrgan/models.py:96-127)

### Feature Extractor

A pre-trained VGG19 network is used as a feature extractor for calculating perceptual loss during training.

```mermaid
graph LR
    subgraph "Feature Extractor"
        input["Input Image"] --> vgg["VGG19 (pretrained)<br>First 35 layers"] --> output["Feature Maps"]
    end
```

Sources: [implementations/esrgan/models.py:8-15](implementations/esrgan/models.py:8-15)

## Training Process

The ESRGAN training process involves multiple loss components and a specific training strategy.

### Loss Functions

The implementation uses three main loss components:

1. **Pixel-wise Loss**: L1 loss between generated and ground truth high-resolution images
2. **Adversarial Loss**: Relativistic average GAN loss that measures how much more realistic the real images are compared to the fake ones
3. **Perceptual Loss**: L1 loss between VGG19 features of generated and ground truth images

The total generator loss is a weighted combination of these losses:

```
Loss_G = Loss_content + λ_adv * Loss_GAN + λ_pixel * Loss_pixel
```

The default weights are:
- λ_adv = 5e-3
- λ_pixel = 1e-2

Sources: [implementations/esrgan/esrgan.py:68-71](implementations/esrgan/esrgan.py:68-71), [implementations/esrgan/esrgan.py:142-143](implementations/esrgan/esrgan.py:142-143)

### Training Strategy

```mermaid
flowchart TD
    start["Start Training"] --> loadData["Load Dataset"]
    loadData --> initModels["Initialize Models<br>Generator, Discriminator, Feature Extractor"]
    initModels --> training["Training Loop"]
    
    subgraph "Training Loop"
        warmup{"Batches < warmup_batches?"}
        warmup -->|"Yes"| pixelOnly["Train Generator with<br>Pixel Loss Only"]
        warmup -->|"No"| fullTraining["Full GAN Training"]
        
        subgraph "Full GAN Training"
            trainG["Train Generator<br>- Content Loss<br>- Adversarial Loss<br>- Pixel Loss"]
            trainD["Train Discriminator<br>- Real Loss<br>- Fake Loss"]
        end
    end
    
    training --> save["Save Model Checkpoints"]
```

Key aspects of the training:

1. **Warm-up phase**: For the first 500 batches (default), the generator is trained using only pixel-wise loss to provide a good initialization
2. **Full training**: After warm-up, the adversarial and perceptual losses are incorporated
3. **Relativistic GAN**: The discriminator predicts the relative realism instead of absolute realness probabilities
4. **Checkpointing**: Models are saved at regular intervals during training

Sources: [implementations/esrgan/esrgan.py:90-195](implementations/esrgan/esrgan.py:90-195)

## Dataset and Data Processing

The implementation uses the CelebA dataset by default, but can be applied to other datasets as well. The data processing pipeline includes:

1. Loading high-resolution images
2. Creating low-resolution versions by downsampling (4×)
3. Normalization using ImageNet mean and standard deviation

| Processing Step | Low-Resolution Images | High-Resolution Images |
|-----------------|----------------------|------------------------|
| Size | HR height/4 × HR width/4 | HR height × HR width |
| Resize Method | Bicubic interpolation | Bicubic interpolation |
| Normalization | ImageNet mean/std | ImageNet mean/std |

Sources: [implementations/esrgan/datasets.py:16-52](implementations/esrgan/datasets.py:16-52)

## Usage

### Training

To train the ESRGAN model, use:

```bash
python esrgan.py
```

Key command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| --epoch | Epoch to start training from | 0 |
| --n_epochs | Number of epochs | 200 |
| --dataset_name | Dataset name | img_align_celeba |
| --batch_size | Batch size | 4 |
| --lr | Learning rate | 0.0002 |
| --hr_height/width | High-resolution image size | 256 |
| --residual_blocks | Number of residual blocks | 23 |
| --warmup_batches | Number of batches with pixel-wise loss only | 500 |
| --lambda_adv | Adversarial loss weight | 5e-3 |
| --lambda_pixel | Pixel-wise loss weight | 1e-2 |

Sources: [implementations/esrgan/esrgan.py:34-52](implementations/esrgan/esrgan.py:34-52)

### Testing on a Single Image

To run super-resolution on a single image using a pre-trained model:

```bash
python test_on_image.py --image_path path/to/image.jpg --checkpoint_model path/to/model.pth
```

Sources: [implementations/esrgan/test_on_image.py:11-39](implementations/esrgan/test_on_image.py:11-39)

## Implementation Details

### Code Organization

```mermaid
graph TD
    subgraph "ESRGAN Implementation Files"
        esrgan["esrgan.py<br>Main training script"] 
        models["models.py<br>Network architectures"]
        datasets["datasets.py<br>Data loading and processing"]
        test["test_on_image.py<br>Inference script"]
    end
    
    esrgan --> models
    esrgan --> datasets
    test --> models
    test --> datasets
```

### Model Initialization and Configuration

The implementation allows flexible configuration of the generator architecture through command-line arguments, particularly the number of residual blocks (default: 23). The discriminator follows a fixed architecture but adapts its output size based on the input resolution.

The feature extractor is initialized with pre-trained VGG19 weights and is set to evaluation mode, as it's only used for feature extraction and not training.

Sources: [implementations/esrgan/esrgan.py:60-66](implementations/esrgan/esrgan.py:60-66), [implementations/esrgan/models.py:60-93](implementations/esrgan/models.py:60-93)

### Differences from Original ESRGAN Paper

While this implementation follows the core principles of the ESRGAN paper, there are some implementation-specific details:

1. Uses 23 residual blocks by default (configurable)
2. Trains on CelebA dataset with 256×256 resolution
3. Implements a 4× upscaling factor specifically
4. Uses a warm-up phase with only pixel-wise loss

Sources: [implementations/esrgan/esrgan.py:1-9](implementations/esrgan/esrgan.py:1-9), [implementations/esrgan/esrgan.py:45-50](implementations/esrgan/esrgan.py:45-50)

---

