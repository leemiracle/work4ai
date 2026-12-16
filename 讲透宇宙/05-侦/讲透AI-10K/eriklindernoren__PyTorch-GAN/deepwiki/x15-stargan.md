<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page StarGAN · fetched 2026-11-19 -->

# StarGAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/stargan/datasets.py](implementations/stargan/datasets.py)
- [implementations/stargan/models.py](implementations/stargan/models.py)
- [implementations/stargan/stargan.py](implementations/stargan/stargan.py)

</details>



## Purpose and Scope

This document describes the implementation of StarGAN, a unified Generative Adversarial Network architecture for multi-domain image-to-image translation. Unlike other image translation GANs (like [CycleGAN](#4.3.2) or [DiscoGAN](#4.3.5)) that require separate models for each domain pair, StarGAN can perform translations across multiple domains using a single generator and discriminator. The implementation in this repository focuses on facial attribute transfer using the CelebA dataset, allowing for modifications such as changing hair color, gender, or age.

Sources: [implementations/stargan/stargan.py:1-9]()

## Architecture Overview

StarGAN consists of two main networks: a generator and a discriminator, both designed to handle multiple domains simultaneously.

```mermaid
flowchart TD
    subgraph "StarGAN Architecture"
        subgraph "Generator"
            input["Input Image"]
            target["Target Domain Vector"]
            concat["Concatenation Layer"]
            down["Downsampling Blocks"]
            res["Residual Blocks"]
            up["Upsampling Blocks"]
            output["Output Image"]
            
            input --> concat
            target --> concat
            concat --> down
            down --> res
            res --> up
            up --> output
        end
        
        subgraph "Discriminator"
            realFake["Real/Fake Output (PatchGAN)"]
            domClass["Domain Classification"]
            disc["Convolutional Layers"]
            
            disc --> realFake
            disc --> domClass
        end
        
        input --> disc
        output --> disc
    end
```

Sources: [implementations/stargan/models.py:34-79](), [implementations/stargan/models.py:87-115]()

### Generator

The generator is a ResNet-based architecture that transforms input images based on target domain attributes:

1. **Input Processing**: Takes an input image and target domain vector, which is spatially replicated and concatenated with the image
2. **Downsampling**: Two downsampling blocks reduce spatial dimensions while increasing feature channels
3. **Residual Blocks**: A series of residual blocks (configurable, default is 6) maintain feature representation
4. **Upsampling**: Two upsampling blocks restore the original image dimensions
5. **Output Layer**: Final convolution layer produces the translated image

```mermaid
flowchart TD
    subgraph "GeneratorResNet"
        input["Input: image + domain vector"]
        initial["Initial Conv (7×7)"]
        down1["Downsample 1: Conv(4×4), InstanceNorm, ReLU"]
        down2["Downsample 2: Conv(4×4), InstanceNorm, ReLU"]
        res["Residual Blocks (6×)"]
        up1["Upsample 1: ConvTranspose(4×4), InstanceNorm, ReLU"]
        up2["Upsample 2: ConvTranspose(4×4), InstanceNorm, ReLU"]
        out["Output Conv (7×7), Tanh"]
        
        input --> initial
        initial --> down1
        down1 --> down2
        down2 --> res
        res --> up1
        up1 --> up2
        up2 --> out
    end
```

Sources: [implementations/stargan/models.py:35-79](), [implementations/stargan/models.py:17-32]()

### Discriminator

The discriminator serves dual purposes:

1. **Adversarial Discrimination**: PatchGAN-style output that classifies whether image patches are real or fake
2. **Domain Classification**: Predicts the domain attributes of input images

```mermaid
flowchart TD
    subgraph "Discriminator"
        input["Input Image"]
        conv["Convolutional Layers (6×)"]
        features["Feature Representation"]
        patchGAN["PatchGAN Output (Real/Fake)"]
        domainClass["Domain Classification Output"]
        
        input --> conv
        conv --> features
        features --> patchGAN
        features --> domainClass
    end
```

Sources: [implementations/stargan/models.py:87-115]()

## Multi-Domain Translation

StarGAN achieves multi-domain translation by conditioning the generator on target domain vectors and training the discriminator to classify domain attributes.

```mermaid
flowchart LR
    subgraph "Multi-Domain Translation Process"
        img["Original Image"]
        vec1["Domain Vector 1 (Black Hair)"]
        vec2["Domain Vector 2 (Blonde Hair)"]
        vec3["Domain Vector 3 (Male)"]
        
        G["Generator"]
        
        img1["Translated Image 1"]
        img2["Translated Image 2"]
        img3["Translated Image 3"]
        
        img --> G
        vec1 --> G
        G --> img1
        
        img --> G2["Generator"]
        vec2 --> G2
        G2 --> img2
        
        img --> G3["Generator"]
        vec3 --> G3
        G3 --> img3
        
        note["Note: Same generator network used for all translations"]
    end
```

The key advantages of StarGAN's design:
- **Single Model**: One generator and discriminator for all domain translations
- **Flexible Attribute Combination**: Can modify multiple attributes simultaneously
- **Efficient Training**: More effective use of training data across domains

Sources: [implementations/stargan/stargan.py:56-62](), [implementations/stargan/stargan.py:165-187]()

## Training Process

The StarGAN training involves a complex interaction between the generator and discriminator with multiple loss functions.

```mermaid
flowchart TD
    subgraph "StarGAN Training Process"
        real["Real Images"]
        labels["Original Domain Labels"]
        targetDomain["Random Target Domain"]
        
        G["Generator"]
        D["Discriminator"]
        
        fake["Fake Images"]
        reconstructed["Reconstructed Images"]
        
        DRealValidity["D(real): Real/Fake Score"]
        DRealClass["D(real): Domain Classification"]
        DFakeValidity["D(fake): Real/Fake Score"]
        
        LossD["Discriminator Loss"]
        LossG["Generator Loss"]
        
        real --> D
        real --> G
        labels --> D
        targetDomain --> G
        
        G --> fake
        fake --> D
        fake --> G
        labels --> G
        G --> reconstructed
        
        D --> DRealValidity
        D --> DRealClass
        D --> DFakeValidity
        
        DRealValidity --> LossD
        DRealClass --> LossD
        DFakeValidity --> LossD
        
        DFakeValidity --> LossG
        DRealClass --> LossG
        reconstructed --> LossG
    end
```

### Loss Functions

StarGAN uses several loss components:

1. **Adversarial Loss**: WGAN-GP style adversarial loss for both generator and discriminator
2. **Domain Classification Loss**: Ensures the generator produces images with the target domain attributes and the discriminator correctly classifies real image attributes
3. **Reconstruction Loss**: Cycle consistency loss that ensures the generator can reconstruct the original image when provided with the original domain labels

The total loss functions are:

**Discriminator Loss**:
```
Loss_D = Loss_D_adv + λ_cls * Loss_D_cls
```

**Generator Loss**:
```
Loss_G = Loss_G_adv + λ_cls * Loss_G_cls + λ_rec * Loss_G_rec
```

Where:
- `Loss_D_adv` = -mean(D(real)) + mean(D(fake)) + λ_gp * gradient_penalty
- `Loss_D_cls` = Binary cross-entropy between predicted and real domain labels
- `Loss_G_adv` = -mean(D(fake))
- `Loss_G_cls` = Binary cross-entropy between predicted and target domain labels
- `Loss_G_rec` = L1 loss between original and reconstructed images

Sources: [implementations/stargan/stargan.py:72-83](), [implementations/stargan/stargan.py:218-264]()

## Dataset Handling

This implementation uses the CelebA dataset for facial attribute translation:

```mermaid
flowchart LR
    subgraph "CelebA Dataset Processing"
        fileList["Image Files (.jpg)"]
        attrFile["Attribute File (.txt)"]
        
        parseAttr["Parse Selected Attributes"]
        loadImg["Load & Transform Images"]
        
        dataset["CelebADataset"]
        dataloader["DataLoader"]
        
        fileList --> dataset
        attrFile --> parseAttr
        parseAttr --> dataset
        dataset --> loadImg
        dataset --> dataloader
        
        training["Training Loop"]
        dataloader --> training
    end
```

### Selected Attributes

The implementation by default focuses on five facial attributes:
- Black Hair
- Blonde Hair
- Brown Hair
- Male
- Young

These attributes can be customized by modifying the `selected_attrs` parameter.

Sources: [implementations/stargan/datasets.py:12-46](), [implementations/stargan/stargan.py:56-62]()

## Usage and Sample Generation

The implementation includes functionality to visualize the translation results. For each sampled image, the model generates translations with different attribute changes:

1. Change hair color to black
2. Change hair color to blonde
3. Change hair color to brown
4. Flip gender
5. Flip age

The `sample_images` function creates a composite image showing the original image alongside its translations with different attribute combinations.

Sources: [implementations/stargan/stargan.py:165-197]()

## Implementation Details

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `residual_blocks` | 6 | Number of residual blocks in generator |
| `lambda_cls` | 1 | Weight for classification loss |
| `lambda_rec` | 10 | Weight for reconstruction loss |
| `lambda_gp` | 10 | Weight for gradient penalty |
| `img_height/width` | 128 | Image dimensions |
| `n_critic` | 5 | Number of discriminator updates per generator update |

Sources: [implementations/stargan/stargan.py:40-63](), [implementations/stargan/stargan.py:80-83]()

### Training Procedure

The training follows these steps:
1. Load a batch of real images with their domain labels
2. Sample random target domains
3. Generate fake images using the generator
4. Train the discriminator with real and fake images
5. Train the generator every `n_critic` iterations
6. Generate samples at regular intervals for visualization

Sources: [implementations/stargan/stargan.py:200-300]()

---

