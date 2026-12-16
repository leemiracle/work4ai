<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page InfoGAN · fetched 2026-11-19 -->

# InfoGAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/infogan/infogan.py](implementations/infogan/infogan.py)

</details>



## Purpose and Scope

This document describes the InfoGAN implementation within the PyTorch-GAN repository. InfoGAN (Information Maximizing Generative Adversarial Network) is a type of conditional GAN that learns disentangled representations by maximizing the mutual information between a subset of latent variables and the generated data. 

While standard GANs learn mappings from latent space to data space without any structure, InfoGAN enables control over specific generative factors through its unique information-theoretic extension. For standard conditional GANs, see [CGAN](#4.2.1); for GANs with auxiliary classification, see [ACGAN](#4.2.2).

## InfoGAN Concept

InfoGAN extends the standard GAN framework by decomposing the input noise vector into:
1. Incompressible noise (z)
2. Latent code (c) that targets specific semantic features
3. Class labels (when applicable)

The key innovation is the addition of an information-theoretic regularization term that maximizes the mutual information between the latent code and the generator output.

Sources: [implementations/infogan/infogan.py:27-31](), [implementations/infogan/infogan.py:80-85]()

## Architecture Overview

```mermaid
flowchart TD
    subgraph "InfoGAN Architecture"
        z["z (latent noise)"] --> GEN["Generator"]
        labels["label (categorical)"] --> GEN
        code["code (continuous)"] --> GEN
        
        GEN --> img["Generated Image"]
        img --> DISC["Discriminator"]
        
        DISC --> val["Validity (Real/Fake)"]
        DISC --> pred_label["Predicted Label"]
        DISC --> pred_code["Predicted Code"]
        
        val --> adv_loss["Adversarial Loss"]
        pred_label --> cat_loss["Categorical Loss"]
        pred_code --> cont_loss["Continuous Loss"]
        
        real_img["Real Image"] --> DISC
    end
```

Sources: [implementations/infogan/infogan.py:58-121](), [implementations/infogan/infogan.py:124-131]()

## Network Components

### Generator

The Generator network takes three inputs:
- Random noise vector (`latent_dim` = 62 by default)
- One-hot encoded class labels (`n_classes` = 10 by default)
- Continuous latent code (`code_dim` = 2 by default)

It processes these through:
1. A fully connected layer
2. Reshaping to initial convolutional dimensions
3. Two upsampling blocks to increase spatial dimensions
4. Final convolutional layer to produce the output image

```mermaid
flowchart TD
    inputs["Noise + Labels + Code"] --> fc["Linear Layer"]
    fc --> reshape["Reshape to 128 x (img_size/4) x (img_size/4)"]
    reshape --> bn1["BatchNorm + Upsample"]
    bn1 --> conv1["Conv2d(128, 128)"]
    conv1 --> bn2["BatchNorm + LeakyReLU"]
    bn2 --> up2["Upsample"]
    up2 --> conv2["Conv2d(128, 64)"]
    conv2 --> bn3["BatchNorm + LeakyReLU"]
    bn3 --> conv3["Conv2d(64, channels)"]
    conv3 --> tanh["Tanh Activation"]
    tanh --> output["Generated Image"]
```

Sources: [implementations/infogan/infogan.py:58-85]()

### Discriminator

The Discriminator network is more complex than in a standard GAN as it performs multiple tasks:
1. Discriminating between real and fake images (standard GAN behavior)
2. Predicting the class of the input image (auxiliary classification)
3. Regressing the continuous latent code (code prediction)

```mermaid
flowchart TD
    input["Input Image"] --> conv_blocks["Convolutional Blocks"]
    conv_blocks --> flatten["Flatten Features"]
    
    flatten --> adv_layer["Adversarial Layer"]
    flatten --> aux_layer["Auxiliary Layer"]
    flatten --> latent_layer["Latent Code Layer"]
    
    adv_layer --> validity["Validity (Real/Fake)"]
    aux_layer --> label["Predicted Class"]
    latent_layer --> code["Predicted Code"]
```

Sources: [implementations/infogan/infogan.py:88-121]()

## Loss Functions

InfoGAN uses three distinct loss functions:

1. **Adversarial Loss**: MSE loss between discriminator predictions and ground truth labels (real/fake)
2. **Categorical Loss**: Cross-entropy loss between predicted and actual class labels
3. **Continuous Loss**: MSE loss between predicted and actual continuous latent code

These are weighted by the parameters:
- `lambda_cat = 1`: Weight for categorical loss
- `lambda_con = 0.1`: Weight for continuous loss

```mermaid
flowchart TD
    g["Generator"] --> G_loss["G Loss: Fool Discriminator"]
    d["Discriminator"] --> D_loss["D Loss: Real vs Fake"]
    
    subgraph "Information Loss"
        pred_label["Predicted Label"] --> cat_loss["Categorical Loss"]
        gt_label["Ground Truth Label"] --> cat_loss
        
        pred_code["Predicted Code"] --> con_loss["Continuous Loss"]
        gt_code["Ground Truth Code"] --> con_loss
        
        cat_loss --> info_loss["Information Loss"]
        con_loss --> info_loss
    end
```

Sources: [implementations/infogan/infogan.py:124-131](), [implementations/infogan/infogan.py:257-282]()

## Training Process

InfoGAN uses an unusual three-step training process:

1. **Generator Training**: 
   - Generate images with random noise, labels and code
   - Compute adversarial loss to fool the discriminator
   - Update generator parameters

2. **Discriminator Training**:
   - Compute loss for real images
   - Compute loss for fake images
   - Update discriminator parameters

3. **Information Loss Training**:
   - Generate new images using known latent code values
   - Predict labels and code from generated images
   - Compute categorical and continuous losses
   - Update both generator and discriminator parameters

```mermaid
flowchart TD
    start["Start Training"] --> epoch["For each epoch"]
    epoch --> batch["For each batch"]
    
    batch --> train_g["Train Generator"]
    train_g --> train_d["Train Discriminator"]
    train_d --> train_info["Train Information Loss"]
    
    train_info --> logging["Log Progress"]
    logging --> sample["Sample Images"]
    sample --> next_batch{"More batches?"}
    
    next_batch -- "Yes" --> batch
    next_batch -- "No" --> next_epoch{"More epochs?"}
    next_epoch -- "Yes" --> epoch
    next_epoch -- "No" --> end["End Training"]
```

Sources: [implementations/infogan/infogan.py:199-294]()

## Implementation Details

### Generator Implementation

The generator architecture consists of a linear layer followed by convolutional blocks with upsampling:

```
Generator:
  - Linear layer (input_dim → 128 * (img_size/4)²)
  - Reshape to (batch_size, 128, img_size/4, img_size/4)
  - BatchNorm2d + Upsample (2x)
  - Conv2d (128 → 128) + BatchNorm + LeakyReLU
  - Upsample (2x)
  - Conv2d (128 → 64) + BatchNorm + LeakyReLU
  - Conv2d (64 → channels) + Tanh
```

Sources: [implementations/infogan/infogan.py:58-85]()

### Discriminator Implementation

The discriminator uses a series of convolutional blocks followed by three separate output layers:

```
Discriminator:
  - 4 discriminator blocks (each with Conv2d, LeakyReLU, Dropout, and BatchNorm)
  - Feature map size reduced by 16x through strided convolutions
  - Three output layers:
    1. Adversarial layer: Linear(128 * ds_size², 1)
    2. Auxiliary layer: Linear(128 * ds_size², n_classes) + Softmax
    3. Latent layer: Linear(128 * ds_size², code_dim)
```

Sources: [implementations/infogan/infogan.py:88-121]()

### Optimization

InfoGAN uses three separate optimizers for its training process:

| Optimizer | Parameters Updated | Learning Rate | Purpose |
|-----------|-------------------|--------------|---------|
| `optimizer_G` | Generator only | 0.0002 | Adversarial training of generator |
| `optimizer_D` | Discriminator only | 0.0002 | Adversarial training of discriminator |
| `optimizer_info` | Both Generator and Discriminator | 0.0002 | Information maximization |

Sources: [implementations/infogan/infogan.py:163-168]()

## Visualization and Sampling

The implementation includes functionality to visualize how the latent code affects the generated images:

1. **Static Samples**: Generate a grid of digits with fixed noise but varied class labels
2. **Varying c1 Samples**: Generate images by varying the first continuous code dimension
3. **Varying c2 Samples**: Generate images by varying the second continuous code dimension

These visualizations demonstrate how InfoGAN learns disentangled representations, where each dimension of the latent code controls a specific semantic feature.

```mermaid
flowchart TD
    subgraph "Sampling Process"
        static_z["Fixed Noise"] --> gen1["Generator"]
        static_label["Class Labels"] --> gen1
        static_code["Fixed Code"] --> gen1
        gen1 --> static_sample["Static Sample Grid"]
        
        static_z --> gen2["Generator"]
        static_label --> gen2
        c1["Varying Code Dimension 1"] --> gen2
        gen2 --> c1_sample["Varying c1 Sample Grid"]
        
        static_z --> gen3["Generator"]
        static_label --> gen3
        c2["Varying Code Dimension 2"] --> gen3
        gen3 --> c2_sample["Varying c2 Sample Grid"]
    end
```

Sources: [implementations/infogan/infogan.py:181-196]()

## Usage

The implementation uses MNIST dataset by default and can be run with the provided script. Key configurable parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_epochs` | 200 | Number of training epochs |
| `batch_size` | 64 | Batch size |
| `latent_dim` | 62 | Dimension of noise input |
| `code_dim` | 2 | Dimension of latent code |
| `n_classes` | 10 | Number of classes in dataset |
| `img_size` | 32 | Image resolution |

Sources: [implementations/infogan/infogan.py:22-34](), [implementations/infogan/infogan.py:148-161]()

---

