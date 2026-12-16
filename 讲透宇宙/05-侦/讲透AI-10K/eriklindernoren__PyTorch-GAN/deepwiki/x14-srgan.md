<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page SRGAN · fetched 2026-11-19 -->

# SRGAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/superresgan.png](assets/superresgan.png)
- [implementations/srgan/datasets.py](implementations/srgan/datasets.py)
- [implementations/srgan/models.py](implementations/srgan/models.py)
- [implementations/srgan/srgan.py](implementations/srgan/srgan.py)

</details>



## Purpose and Scope

This document details the Super-Resolution Generative Adversarial Network (SRGAN) implementation in the PyTorch-GAN repository. SRGAN is designed to enhance the resolution of images by generating high-resolution (HR) versions from low-resolution (LR) inputs. This page covers the architecture, training methodology, and usage of the SRGAN implementation. For information about the Enhanced Super-Resolution GAN (ESRGAN), which improves upon SRGAN, see [ESRGAN](#4.4.2).

## Overview

SRGAN tackles the single image super-resolution problem using a generative adversarial approach. Unlike traditional interpolation methods, SRGAN can recover fine texture details in upscaled images by using a perceptual loss function that consists of an adversarial loss and a content loss based on high-level feature maps of a pre-trained VGG network.

Sources: [implementations/srgan/srgan.py:1-9]()

## Architecture

### SRGAN System Components

```mermaid
graph TD
    lr["Low-Resolution Image"] --> generator["GeneratorResNet"]
    generator --> sr["Super-Resolution Image"]
    
    sr --> discriminator["Discriminator"]
    hr["High-Resolution Image"] --> discriminator
    
    sr --> featureExtractor["FeatureExtractor (VGG19)"]
    hr --> featureExtractor
    
    featureExtractor --> contentLoss["Content Loss (L1)"]
    discriminator --> adversarialLoss["Adversarial Loss (MSE)"]
    
    contentLoss --> totalLoss["Total Generator Loss"]
    adversarialLoss --> totalLoss
    
    subgraph "Training Process"
        totalLoss --> optimizerG["Optimizer_G (Adam)"]
        adversarialLoss --> optimizerD["Optimizer_D (Adam)"]
    end
```

Sources: [implementations/srgan/srgan.py:56-82](), [implementations/srgan/models.py:8-15](), [implementations/srgan/models.py:33-71](), [implementations/srgan/models.py:74-105]()

### Generator Architecture

The generator uses a ResNet-like architecture with residual blocks to transform low-resolution images into high-resolution ones.

```mermaid
graph TD
    input["Input LR Image"] --> conv1["Conv2d + PReLU"]
    conv1 --> resBlocks["16 Residual Blocks"]
    resBlocks --> conv2["Conv2d + BatchNorm2d"]
    
    conv1 --> skipConnection["Skip Connection"]
    conv2 --> skipConnection
    
    skipConnection --> upsampling["Upsampling Blocks (2x)"]
    upsampling --> convFinal["Final Conv2d + Tanh"]
    convFinal --> output["Output HR Image"]
    
    subgraph "Residual Block"
        resInput["Input"] --> resConv1["Conv2d + BatchNorm2d + PReLU"]
        resConv1 --> resConv2["Conv2d + BatchNorm2d"]
        resInput --> resSkip["Skip Connection"]
        resConv2 --> resSkip
        resSkip --> resOutput["Output"]
    end
    
    subgraph "Upsampling Block"
        upInput["Input"] --> upConv["Conv2d + BatchNorm2d"]
        upConv --> pixelShuffle["PixelShuffle (2x)"]
        pixelShuffle --> prelu["PReLU"]
    end
```

Sources: [implementations/srgan/models.py:18-71]()

### Discriminator Architecture

The discriminator is a convolutional neural network that classifies images as real or fake.

```mermaid
graph TD
    input["Input Image"] --> block1["Block: 3→64 filters"]
    block1 --> block2["Block: 64→128 filters"]
    block2 --> block3["Block: 128→256 filters"]
    block3 --> block4["Block: 256→512 filters"]
    block4 --> finalConv["Conv2d (1 filter)"]
    finalConv --> output["Output: Real/Fake prediction"]
    
    subgraph "Discriminator Block"
        blockInput["Input"] --> conv1["Conv2d + (BatchNorm2d) + LeakyReLU"]
        conv1 --> conv2["Conv2d + BatchNorm2d + LeakyReLU"]
        conv2 --> blockOutput["Output"]
    end
```

Sources: [implementations/srgan/models.py:74-105]()

## Model Components

### Generator (GeneratorResNet)

The generator transforms low-resolution images into high-resolution images using:

1. **Initial Layer**: A convolutional layer followed by PReLU activation
2. **Residual Blocks**: 16 residual blocks that maintain spatial dimensions
3. **Skip Connection**: Between the output of the first layer and the post-residual processing
4. **Upsampling**: Two upsampling blocks that increase resolution by 4x (2x per block)
5. **Output Layer**: A final convolutional layer with Tanh activation

Each residual block contains:
- Two convolutional layers with batch normalization
- A skip connection that adds the input to the block's output

The upsampling leverages `PixelShuffle` for efficient resolution increase without checkerboard artifacts.

Sources: [implementations/srgan/models.py:33-71](), [implementations/srgan/models.py:18-30]()

### Discriminator

The discriminator evaluates whether an image is real or generated:

1. **Architecture**: Series of convolutional blocks with stride=2 for downsampling
2. **Filter Progression**: 64 → 128 → 256 → 512 filters across blocks
3. **Block Structure**: Each block contains two convolutional layers with batch normalization and LeakyReLU
4. **Output**: Single convolutional layer producing a patch-based prediction

The discriminator outputs a matrix rather than a single scalar, effectively performing classification on image patches. This PatchGAN-like approach helps maintain local texture fidelity.

Sources: [implementations/srgan/models.py:74-105]()

### Feature Extractor

The feature extractor uses a pre-trained VGG19 network to:

1. Extract high-level features from both generated and real high-resolution images
2. Provide feature maps for the perceptual (content) loss
3. Operate in inference mode only (no training)

The implementation uses the first 18 layers of VGG19, effectively capturing perceptually relevant image characteristics.

Sources: [implementations/srgan/models.py:8-15](), [implementations/srgan/srgan.py:59-62]()

## Training Process

### Dataset Preparation

The implementation prepares training data by:

1. Loading high-resolution images (default: CelebA dataset)
2. Creating low-resolution versions by downsampling to 1/4 of the original size
3. Normalizing both HR and LR images using ImageNet statistics
4. Returning paired LR-HR samples for training

Sources: [implementations/srgan/datasets.py:16-45](), [implementations/srgan/srgan.py:86-91]()

### Loss Functions

SRGAN uses two main loss components:

1. **Adversarial Loss**: MSE between discriminator predictions and target labels
   - For generator: MSE between discriminator(generated image) and "real" label
   - For discriminator: MSE between discriminator(real image) and "real" label, plus MSE between discriminator(generated image) and "fake" label

2. **Content Loss**: L1 loss between VGG19 feature maps of generated and real HR images

3. **Total Generator Loss**: Content loss + 0.001 * Adversarial loss

This weighted combination prioritizes content fidelity while incorporating adversarial feedback.

Sources: [implementations/srgan/srgan.py:65-66](), [implementations/srgan/srgan.py:118-126](), [implementations/srgan/srgan.py:138-142]()

### Training Loop

```mermaid
flowchart TD
    start["Start Training Loop"] --> loadBatch["Load LR-HR Image Batch"]
    loadBatch --> trainG["Train Generator"]
    
    subgraph "Generator Training"
        g1["Generate SR Images"] --> g2["Compute Adversarial Loss"]
        g2 --> g3["Extract VGG Features"]
        g3 --> g4["Compute Content Loss"]
        g4 --> g5["Calculate Total G Loss"]
        g5 --> g6["Update Generator"]
    end
    
    trainG --> trainD["Train Discriminator"]
    
    subgraph "Discriminator Training"
        d1["Compute Loss on Real HR"] --> d2["Compute Loss on Generated SR"]
        d2 --> d3["Calculate Total D Loss"]
        d3 --> d4["Update Discriminator"]
    end
    
    trainD --> logging["Log Progress"]
    logging --> samples["Save Sample Images"]
    samples --> checkpoint{{"Checkpoint Epoch?"}}
    checkpoint --> |"Yes"| saveModel["Save Model Checkpoints"]
    checkpoint --> |"No"| nextBatch{{"More Batches?"}}
    saveModel --> nextBatch
    
    nextBatch --> |"Yes"| loadBatch
    nextBatch --> |"No"| nextEpoch{{"More Epochs?"}}
    nextEpoch --> |"Yes"| start
    nextEpoch --> |"No"| endTraining["End Training"]
```

Sources: [implementations/srgan/srgan.py:97-168]()

The training process alternates between updating the generator and discriminator:

1. **Generator Training**:
   - Generate SR images from LR inputs
   - Compute adversarial loss (fooling the discriminator)
   - Compute content loss (perceptual similarity)
   - Update generator parameters

2. **Discriminator Training**:
   - Compute loss for real HR images (should be classified as real)
   - Compute loss for generated SR images (should be classified as fake)
   - Update discriminator parameters

3. **Visualization and Checkpointing**:
   - Regularly save sample outputs
   - Save model checkpoints at specified intervals

Sources: [implementations/srgan/srgan.py:108-145](), [implementations/srgan/srgan.py:156-168]()

## Usage Guide

### Running the Implementation

1. **Data Preparation**:
   - Download the CelebA dataset or provide your custom dataset
   - Place images in the `../../data/img_align_celeba` directory (default)

2. **Start Training**:
   ```
   python srgan.py [arguments]
   ```

3. **Command-line Arguments**:

   | Parameter | Description | Default |
   |-----------|-------------|---------|
   | --epoch | Epoch to start training from | 0 |
   | --n_epochs | Number of epochs | 200 |
   | --dataset_name | Dataset name | img_align_celeba |
   | --batch_size | Batch size | 4 |
   | --lr | Learning rate | 0.0002 |
   | --b1 | Adam optimizer beta1 | 0.5 |
   | --b2 | Adam optimizer beta2 | 0.999 |
   | --decay_epoch | Epoch to start learning rate decay | 100 |
   | --hr_height | High resolution image height | 256 |
   | --hr_width | High resolution image width | 256 |
   | --channels | Number of image channels | 3 |
   | --sample_interval | Interval between image samples | 100 |
   | --checkpoint_interval | Interval between model checkpoints | -1 |

4. **Output**:
   - Generated samples saved to `images/` directory
   - Model checkpoints saved to `saved_models/` directory

Sources: [implementations/srgan/srgan.py:34-49](), [implementations/srgan/srgan.py:31-32](), [implementations/srgan/srgan.py:157-168]()

### Resuming Training

To resume training from a saved checkpoint:

1. Set the `--epoch` parameter to the checkpoint epoch number
2. The script will automatically load the corresponding generator and discriminator states

Sources: [implementations/srgan/srgan.py:75-78]()

## Practical Considerations

1. **Hardware Requirements**:
   - CUDA-capable GPU recommended for efficient training
   - Training automatically uses GPU if available

2. **Dataset Size**:
   - Larger datasets typically yield better results
   - CelebA is used in the default implementation (over 200K face images)

3. **Training Time**:
   - Full training (200 epochs) may take several hours on a modern GPU
   - Sample images allow for monitoring progress during training

4. **Resource Usage**:
   - Memory requirements scale with batch size and image dimensions
   - Batch size can be reduced if memory is limited

Sources: [implementations/srgan/srgan.py:52-53](), [implementations/srgan/srgan.py:97-168]()

---

