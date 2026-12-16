<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page Pix2Pix · fetched 2026-11-19 -->

# Pix2Pix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/pix2pix/models.py](implementations/pix2pix/models.py)
- [implementations/pix2pix/pix2pix.py](implementations/pix2pix/pix2pix.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides technical documentation for the Pix2Pix implementation in the PyTorch-GAN repository. Pix2Pix is a conditional image-to-image translation GAN that transforms images from one domain to another using paired training data. This implementation follows the architecture proposed in the "Image-to-Image Translation with Conditional Adversarial Networks" paper.

For information about other image-to-image translation GANs like CycleGAN (which operates on unpaired data), see [CycleGAN](#4.3.2).

Sources: [implementations/pix2pix/pix2pix.py](), [implementations/pix2pix/models.py]()

## Architecture Overview

Pix2Pix consists of two main components:
1. A U-Net Generator that translates source images to target domain
2. A PatchGAN Discriminator that evaluates image patches rather than entire images

```mermaid
flowchart LR
    subgraph "Pix2Pix Architecture"
        input["Input Image"]
        generated["Generated Image"]
        target["Target Image"]
        
        subgraph "Generator (U-Net)"
            unet["GeneratorUNet"]
        end
        
        subgraph "Discriminator (PatchGAN)"
            disc["Discriminator"]
        end
        
        subgraph "Loss Functions"
            advLoss["Adversarial Loss"]
            pixelLoss["Pixel-wise Loss (L1)"]
        end
        
        input --> unet
        unet --> generated
        generated --> disc
        target --> disc
        generated --> pixelLoss
        target --> pixelLoss
        disc --> advLoss
    end
```

Sources: [implementations/pix2pix/models.py:55-101](), [implementations/pix2pix/models.py:109-133](), [implementations/pix2pix/pix2pix.py:49-54]()

## Generator Architecture

The generator uses a U-Net architecture, which includes encoder and decoder paths with skip connections between corresponding layers. This preserves spatial information that would otherwise be lost in the encoding process.

```mermaid
flowchart TD
    subgraph "GeneratorUNet"
        input["Input Image"]
        
        subgraph "Encoder Path (UNetDown)"
            d1["down1: 3→64"]
            d2["down2: 64→128"]
            d3["down3: 128→256"]
            d4["down4: 256→512 (dropout=0.5)"]
            d5["down5: 512→512 (dropout=0.5)"]
            d6["down6: 512→512 (dropout=0.5)"]
            d7["down7: 512→512 (dropout=0.5)"]
            d8["down8: 512→512 (dropout=0.5)"]
        end
        
        subgraph "Decoder Path (UNetUp)"
            u1["up1: 512→512 (dropout=0.5)"]
            u2["up2: 1024→512 (dropout=0.5)"]
            u3["up3: 1024→512 (dropout=0.5)"]
            u4["up4: 1024→512 (dropout=0.5)"]
            u5["up5: 1024→256"]
            u6["up6: 512→128"]
            u7["up7: 256→64"]
            final["final: 128→3"]
        end
        
        output["Output Image"]
        
        input --> d1
        d1 --> d2
        d2 --> d3
        d3 --> d4
        d4 --> d5
        d5 --> d6
        d6 --> d7
        d7 --> d8
        
        d8 --> u1
        d7 -- "Skip Connection" --> u1
        u1 --> u2
        d6 -- "Skip Connection" --> u2
        u2 --> u3
        d5 -- "Skip Connection" --> u3
        u3 --> u4
        d4 -- "Skip Connection" --> u4
        u4 --> u5
        d3 -- "Skip Connection" --> u5
        u5 --> u6
        d2 -- "Skip Connection" --> u6
        u6 --> u7
        d1 -- "Skip Connection" --> u7
        u7 --> final --> output
    end
```

Sources: [implementations/pix2pix/models.py:20-101]()

### U-Net Down-sampling Block

Each down-sampling block in the encoder path consists of:
- Convolutional layer (stride 2 for downsampling)
- Instance normalization (except first layer)
- LeakyReLU activation
- Dropout (in deeper layers)

```python
# UNetDown sample: Conv2d → InstanceNorm2d → LeakyReLU → Dropout(optional)
```

Sources: [implementations/pix2pix/models.py:20-32]()

### U-Net Up-sampling Block

Each up-sampling block in the decoder path consists of:
- Transposed convolutional layer (stride 2 for upsampling)
- Instance normalization
- ReLU activation
- Dropout (in initial decoder layers)
- Concatenation with corresponding encoder features (skip connection)

```python
# UNetUp sample: ConvTranspose2d → InstanceNorm2d → ReLU → Dropout(optional) → Concatenate
```

Sources: [implementations/pix2pix/models.py:35-52]()

## Discriminator Architecture

The discriminator uses a PatchGAN architecture that classifies whether each N×N patch in an image is real or fake, allowing it to focus on high-frequency structure.

```mermaid
flowchart LR
    subgraph "Discriminator (PatchGAN)"
        input["Input: Concatenated (Input Image, Target/Generated Image)"]
        
        block1["Conv Block 1: (channels*2)→64"]
        block2["Conv Block 2: 64→128"]
        block3["Conv Block 3: 128→256"]
        block4["Conv Block 4: 256→512"]
        output["Output: 1-channel PatchGAN"]
        
        input --> block1
        block1 --> block2
        block2 --> block3
        block3 --> block4
        block4 --> output
        
        subgraph "Conv Block Structure"
            conv["Conv2d (stride=2)"]
            norm["InstanceNorm2d (optional)"]
            leak["LeakyReLU(0.2)"]
            
            conv --> norm --> leak
        end
    end
```

Each discriminator block performs:
1. Convolution with stride 2 (for downsampling)
2. Instance normalization (except first block)
3. LeakyReLU activation

The discriminator takes the input image concatenated with either the target image (real pairs) or the generated image (fake pairs) and outputs a patch of predictions rather than a single value.

Sources: [implementations/pix2pix/models.py:109-133](), [implementations/pix2pix/pix2pix.py:57]()

## Training Process

The Pix2Pix training process alternates between training the generator and the discriminator:

```mermaid
flowchart TD
    start["Start Training"]
    loadData["Load Paired Images (A: target, B: source)"]
    
    subgraph "Generator Training"
        zeroGradG["Zero Generator Gradients"]
        genImage["Generate Fake B from Real A"]
        discFake["Discriminator(fake B, real A)"]
        calcAdvLoss["Calculate Adversarial Loss"]
        calcPixelLoss["Calculate L1 Pixel-wise Loss"]
        calcTotalG["Calculate Total G Loss = Adv + λ*Pixel"]
        backpropG["Backpropagate & Update Generator"]
    end
    
    subgraph "Discriminator Training"
        zeroGradD["Zero Discriminator Gradients"]
        discReal["Discriminator(real B, real A)"]
        calcRealLoss["Calculate Real Loss"]
        discFake2["Discriminator(fake B.detach(), real A)"]
        calcFakeLoss["Calculate Fake Loss"]
        calcTotalD["Calculate Total D Loss = 0.5*(Real + Fake)"]
        backpropD["Backpropagate & Update Discriminator"]
    end
    
    logging["Log Progress & Save Samples"]
    nextEpoch["Next Epoch"]
    
    start --> loadData
    loadData --> zeroGradG
    
    zeroGradG --> genImage
    genImage --> discFake
    discFake --> calcAdvLoss
    genImage --> calcPixelLoss
    calcAdvLoss --> calcTotalG
    calcPixelLoss --> calcTotalG
    calcTotalG --> backpropG
    
    backpropG --> zeroGradD
    zeroGradD --> discReal
    discReal --> calcRealLoss
    calcRealLoss --> discFake2
    discFake2 --> calcFakeLoss
    calcFakeLoss --> calcTotalD
    calcTotalD --> backpropD
    
    backpropD --> logging
    logging --> nextEpoch
    nextEpoch --> loadData
```

Sources: [implementations/pix2pix/pix2pix.py:121-207]()

### Loss Functions

The training utilizes two primary loss functions:

1. **Adversarial Loss (MSE)**: Encourages the generator to produce images that the discriminator cannot distinguish from real images.
2. **Pixel-wise Loss (L1)**: Ensures the generated images are structurally similar to the target images.

The total generator loss is a weighted combination:
```
loss_G = loss_GAN + lambda_pixel * loss_pixel
```
where `lambda_pixel = 100` by default, emphasizing the pixel-wise reconstruction.

Sources: [implementations/pix2pix/pix2pix.py:49-54](), [implementations/pix2pix/pix2pix.py:143-148]()

## Usage and Configuration

The implementation provides various configuration options through command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--epoch` | 0 | Epoch to start training from |
| `--n_epochs` | 200 | Number of epochs for training |
| `--dataset_name` | facades | Name of the dataset |
| `--batch_size` | 1 | Batch size for training |
| `--lr` | 0.0002 | Learning rate for Adam optimizer |
| `--img_height/width` | 256 | Input image dimensions |
| `--sample_interval` | 500 | Interval for saving sample images |
| `--checkpoint_interval` | -1 | Interval for saving model checkpoints |

Sources: [implementations/pix2pix/pix2pix.py:24-41]()

### Dataset Format

The implementation expects paired training data organized in a specific format, with input and target images stored side by side in a single image file. The `ImageDataset` class handles loading and preprocessing of the data.

Sources: [implementations/pix2pix/pix2pix.py:83-101]()

## Examples and Applications

Pix2Pix can be applied to various image-to-image translation tasks including:

1. Semantic maps to photo-realistic images
2. Black and white to color images
3. Sketch to photo
4. Day to night scenes
5. Aerial photos to maps

The default dataset used in this implementation is "facades" which translates building facades to their corresponding architectural drawings or vice versa.

Sources: [implementations/pix2pix/pix2pix.py:27]()

---

