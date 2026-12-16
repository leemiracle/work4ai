<!-- source: DeepWiki mcp.deepwiki.com · repo junyanz/pytorch-CycleGAN-and-pix2pix · page 4 Network Architecture · fetched 2026-11-19 -->

# Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/networks.py](models/networks.py)

</details>



## Purpose and Scope

This document describes the neural network architectures provided by the `models/networks.py` module. It covers the factory functions for creating generators and discriminators, the specific architectures available (ResNet-based and U-Net generators, PatchGAN and PixelGAN discriminators), loss functions, and weight initialization strategies.

For information about how models use these networks in training workflows, see [Models](#3). For details on specific model implementations like CycleGAN and Pix2Pix, see [CycleGAN Model](#3.2) and [Pix2Pix Model](#3.3).

---

## Overview

The `networks.py` module serves as the architecture library for the entire codebase. It provides:

1. **Factory functions** (`define_G`, `define_D`) that instantiate network architectures based on string identifiers
2. **Generator architectures** (ResNet-based, U-Net-based) for image-to-image translation
3. **Discriminator architectures** (PatchGAN, PixelGAN) for adversarial training
4. **Loss functions** (`GANLoss`) supporting multiple GAN objectives
5. **Utility functions** for weight initialization, normalization, and learning rate scheduling

All model implementations ([CycleGANModel](#3.2), [Pix2PixModel](#3.3), [ColorizationModel](#3.5)) depend on this module to create their neural networks.

**Sources:** [models/networks.py:1-589]()

---

## Network Creation Flow

The system uses a factory pattern to create networks. Models call `define_G()` or `define_D()` with configuration parameters, which instantiate the appropriate architecture class and initialize its weights.

### Network Instantiation Flow

```mermaid
flowchart TD
    Model["Model Class<br/>(CycleGANModel, Pix2PixModel)"]
    
    Model --> DefineG["define_G()<br/>models/networks.py:132"]
    Model --> DefineD["define_D()<br/>models/networks.py:163"]
    
    DefineG --> NormG["get_norm_layer()<br/>models/networks.py:18"]
    DefineD --> NormD["get_norm_layer()<br/>models/networks.py:18"]
    
    NormG --> SelectG{Generator Type?}
    SelectG -->|"'resnet_9blocks'"| ResNet9["ResnetGenerator<br/>n_blocks=9"]
    SelectG -->|"'resnet_6blocks'"| ResNet6["ResnetGenerator<br/>n_blocks=6"]
    SelectG -->|"'unet_128'"| UNet128["UnetGenerator<br/>num_downs=7"]
    SelectG -->|"'unet_256'"| UNet256["UnetGenerator<br/>num_downs=8"]
    
    NormD --> SelectD{Discriminator Type?}
    SelectD -->|"'basic'"| PatchGAN3["NLayerDiscriminator<br/>n_layers=3"]
    SelectD -->|"'n_layers'"| PatchGANN["NLayerDiscriminator<br/>n_layers=n_layers_D"]
    SelectD -->|"'pixel'"| PixelGAN["PixelDiscriminator"]
    
    ResNet9 --> InitNet["init_net()<br/>models/networks.py:109"]
    ResNet6 --> InitNet
    UNet128 --> InitNet
    UNet256 --> InitNet
    PatchGAN3 --> InitNet
    PatchGANN --> InitNet
    PixelGAN --> InitNet
    
    InitNet --> Device["Assign to GPU<br/>cuda:local_rank"]
    InitNet --> InitWeights["init_weights()<br/>models/networks.py:74"]
    
    InitWeights --> Method{Init Type?}
    Method -->|"'normal'"| Normal["init.normal_<br/>mean=0, std=init_gain"]
    Method -->|"'xavier'"| Xavier["init.xavier_normal_<br/>gain=init_gain"]
    Method -->|"'kaiming'"| Kaiming["init.kaiming_normal_<br/>mode='fan_in'"]
    Method -->|"'orthogonal'"| Ortho["init.orthogonal_<br/>gain=init_gain"]
```

**Sources:** [models/networks.py:132-160](), [models/networks.py:163-203](), [models/networks.py:74-129]()

---

## Generator Architectures

The system provides two families of generator architectures: ResNet-based and U-Net-based. The choice depends on the task requirements and image resolution.

### Generator Architecture Comparison

| Architecture | Class | Configuration | Use Case | Skip Connections |
|-------------|-------|---------------|----------|------------------|
| `resnet_9blocks` | `ResnetGenerator` | 9 ResNet blocks | High-resolution images (256×256+), style transfer | Residual connections within blocks |
| `resnet_6blocks` | `ResnetGenerator` | 6 ResNet blocks | Medium-resolution images (128×128) | Residual connections within blocks |
| `unet_128` | `UnetGenerator` | 7 downsampling layers | 128×128 images, requires precise localization | Long skip connections across encoder-decoder |
| `unet_256` | `UnetGenerator` | 8 downsampling layers | 256×256 images, requires precise localization | Long skip connections across encoder-decoder |

**Sources:** [models/networks.py:132-160]()

---

### ResNet Generator Architecture

The `ResnetGenerator` consists of three stages: downsampling, transformation, and upsampling. It uses residual blocks for the transformation stage.

#### ResNet Generator Structure Diagram

```mermaid
flowchart LR
    Input["Input Image<br/>input_nc channels"]
    
    subgraph Initial["Initial Convolution"]
        Pad1["ReflectionPad2d(3)"]
        Conv1["Conv2d(input_nc, ngf)<br/>kernel=7"]
        Norm1["norm_layer(ngf)"]
        ReLU1["ReLU"]
    end
    
    subgraph Downsample["Downsampling (×2)"]
        Down1["Conv2d stride=2<br/>ngf → ngf×2"]
        Down2["Conv2d stride=2<br/>ngf×2 → ngf×4"]
    end
    
    subgraph Transform["ResNet Blocks (×6 or ×9)"]
        RB1["ResnetBlock(ngf×4)"]
        RB2["ResnetBlock(ngf×4)"]
        RBN["..."]
    end
    
    subgraph Upsample["Upsampling (×2)"]
        Up1["ConvTranspose2d<br/>ngf×4 → ngf×2"]
        Up2["ConvTranspose2d<br/>ngf×2 → ngf"]
    end
    
    subgraph Output["Output Convolution"]
        Pad2["ReflectionPad2d(3)"]
        Conv2["Conv2d(ngf, output_nc)<br/>kernel=7"]
        Tanh["Tanh()"]
    end
    
    Input --> Pad1
    Pad1 --> Conv1 --> Norm1 --> ReLU1
    ReLU1 --> Down1 --> Down2
    Down2 --> RB1 --> RB2 --> RBN
    RBN --> Up1 --> Up2
    Up2 --> Pad2 --> Conv2 --> Tanh
    Tanh --> OutputImg["Output Image<br/>output_nc channels"]
```

#### ResNet Block Structure

```mermaid
flowchart TD
    Input["Input x<br/>(ngf×4 channels)"]
    
    subgraph Block1["First Conv Block"]
        Pad1["Padding Layer"]
        Conv1["Conv2d(dim, dim)<br/>kernel=3"]
        Norm1["norm_layer(dim)"]
        ReLU1["ReLU"]
        Drop1["Dropout(0.5)<br/>(if use_dropout)"]
    end
    
    subgraph Block2["Second Conv Block"]
        Pad2["Padding Layer"]
        Conv2["Conv2d(dim, dim)<br/>kernel=3"]
        Norm2["norm_layer(dim)"]
    end
    
    Input --> Pad1
    Pad1 --> Conv1 --> Norm1 --> ReLU1 --> Drop1
    Drop1 --> Pad2 --> Conv2 --> Norm2
    
    Norm2 --> Add["Addition (+)"]
    Input --> Add
    Add --> Output["Output<br/>(x + conv_block(x))"]
```

**Key characteristics:**
- **Input/Output resolution:** Spatial dimensions reduced by 4× during downsampling, then restored
- **Filter progression:** `ngf` → `ngf×2` → `ngf×4` (then reversed during upsampling)
- **Padding:** Reflection padding for boundary handling
- **Residual connections:** Element-wise addition within each ResNet block enables gradient flow

**Sources:** [models/networks.py:313-362](), [models/networks.py:364-421]()

---

### U-Net Generator Architecture

The `UnetGenerator` uses an encoder-decoder architecture with long skip connections that concatenate features from the encoder to the decoder at each resolution level.

#### U-Net Recursive Construction

```mermaid
flowchart TD
    Input["Input Image<br/>input_nc channels"]
    
    Outer["UnetSkipConnectionBlock<br/>outermost=True<br/>output_nc → ngf"]
    L1["UnetSkipConnectionBlock<br/>ngf → ngf×2"]
    L2["UnetSkipConnectionBlock<br/>ngf×2 → ngf×4"]
    L3["UnetSkipConnectionBlock<br/>ngf×4 → ngf×8"]
    
    Middle["Intermediate Blocks<br/>(num_downs - 5 times)<br/>ngf×8 → ngf×8"]
    
    Inner["UnetSkipConnectionBlock<br/>innermost=True<br/>ngf×8 → ngf×8"]
    
    Output["Output Image<br/>output_nc channels"]
    
    Input --> Outer
    Outer --> L1
    L1 --> L2
    L2 --> L3
    L3 --> Middle
    Middle --> Inner
    Inner --> Middle
    Middle --> L3
    L3 --> L2
    L2 --> L1
    L1 --> Outer
    Outer --> Output
    
    Note1["Skip connections concatenate<br/>encoder features to decoder"]
    Note2["Built recursively from<br/>innermost to outermost layer"]
```

#### U-Net Skip Connection Block

```mermaid
flowchart LR
    Input["Input x<br/>(input_nc channels)"]
    
    subgraph Encoder["Downsampling"]
        Down["Conv2d stride=2<br/>kernel=4<br/>input_nc → inner_nc"]
        DownNorm["norm_layer(inner_nc)"]
        DownReLU["LeakyReLU(0.2)"]
    end
    
    Submodule["Submodule<br/>(nested U-Net block)"]
    
    subgraph Decoder["Upsampling"]
        UpReLU["ReLU"]
        Up["ConvTranspose2d stride=2<br/>kernel=4<br/>inner_nc×2 → outer_nc"]
        UpNorm["norm_layer(outer_nc)"]
    end
    
    Input --> Down
    Down --> DownNorm --> DownReLU --> Submodule
    Submodule --> UpReLU --> Up --> UpNorm
    
    Input --> Concat["Concatenate"]
    UpNorm --> Concat
    Concat --> Output["Output<br/>(concatenated channels)"]
    
    Note["Skip connection: cat([x, decoder_output], dim=1)"]
```

**Key characteristics:**
- **Skip connections:** Encoder features at resolution *i* are concatenated to decoder features at resolution *i*
- **Recursive structure:** Built from innermost layer outward using nested `UnetSkipConnectionBlock` instances
- **Channel progression:** Doubles at each downsampling level (up to `ngf×8`)
- **Innermost layer:** No skip connection, bottleneck representation
- **Outermost layer:** Uses `Tanh()` activation for output

**Sources:** [models/networks.py:424-453](), [models/networks.py:456-515]()

---

## Discriminator Architectures

The system provides two discriminator types that differ in their receptive field size.

### Discriminator Comparison

| Architecture | Class | Receptive Field | Output Size | Use Case |
|-------------|-------|-----------------|-------------|----------|
| `basic` (PatchGAN) | `NLayerDiscriminator` | 70×70 patches | H×W×1 prediction map | Default discriminator, balances local and global features |
| `n_layers` | `NLayerDiscriminator` | Configurable | H×W×1 prediction map | Custom receptive field via `n_layers_D` parameter |
| `pixel` (PixelGAN) | `PixelDiscriminator` | 1×1 pixels | H×W×1 prediction map | Per-pixel classification, encourages color diversity |

**Sources:** [models/networks.py:163-203]()

---

### PatchGAN (NLayerDiscriminator)

The `NLayerDiscriminator` implements the PatchGAN architecture, which classifies whether N×N overlapping patches are real or fake rather than classifying the entire image.

#### PatchGAN Architecture Flow

```mermaid
flowchart TD
    Input["Input Image<br/>(input_nc channels)"]
    
    Layer0["Conv2d stride=2<br/>input_nc → ndf<br/>LeakyReLU(0.2)"]
    
    subgraph Progressive["Progressive Downsampling"]
        Layer1["Conv2d stride=2<br/>ndf → ndf×2<br/>norm + LeakyReLU"]
        Layer2["Conv2d stride=2<br/>ndf×2 → ndf×4<br/>norm + LeakyReLU"]
        LayerN["...<br/>(n_layers times)"]
    end
    
    LayerFinal["Conv2d stride=1<br/>ndf×mult → ndf×mult<br/>norm + LeakyReLU"]
    
    OutputLayer["Conv2d stride=1<br/>ndf×mult → 1"]
    
    Output["Prediction Map<br/>(1 channel, reduced spatial size)"]
    
    Input --> Layer0
    Layer0 --> Layer1 --> Layer2 --> LayerN
    LayerN --> LayerFinal
    LayerFinal --> OutputLayer
    OutputLayer --> Output
    
    Note["Default n_layers=3<br/>Receptive field = 70×70"]
```

**Key characteristics:**
- **Patch-based classification:** Each output value corresponds to a 70×70 region in the input
- **Strided convolutions:** Reduce spatial dimensions without pooling layers
- **LeakyReLU:** Activation function with negative slope 0.2
- **Final output:** H×W×1 prediction map (not reduced to single scalar)
- **Filter progression:** `ndf` → `ndf×2` → `ndf×4` → ... (up to `ndf×8`)

**Sources:** [models/networks.py:518-555]()

---

### PixelGAN (PixelDiscriminator)

The `PixelDiscriminator` uses 1×1 convolutions to classify each pixel independently, with no spatial downsampling.

#### PixelGAN Architecture

```mermaid
flowchart LR
    Input["Input Image<br/>(input_nc channels)"]
    
    Conv1["Conv2d kernel=1<br/>input_nc → ndf<br/>LeakyReLU(0.2)"]
    
    Conv2["Conv2d kernel=1<br/>ndf → ndf×2<br/>norm + LeakyReLU"]
    
    Conv3["Conv2d kernel=1<br/>ndf×2 → 1"]
    
    Output["Prediction Map<br/>(1 channel, same spatial size)"]
    
    Input --> Conv1 --> Conv2 --> Conv3 --> Output
    
    Note["Receptive field = 1×1<br/>No spatial downsampling"]
```

**Key characteristics:**
- **1×1 convolutions only:** No change in spatial dimensions
- **Per-pixel classification:** Each output pixel corresponds to a single input pixel
- **Shallow architecture:** Only 3 convolutional layers
- **Use case:** Encourages color diversity without spatial coherence constraints

**Sources:** [models/networks.py:558-588]()

---

## Loss Functions

### GANLoss Class

The `GANLoss` class provides a unified interface for multiple GAN objectives. It abstracts away label tensor creation and supports three loss modes.

#### GAN Loss Mode Selection

```mermaid
flowchart TD
    Init["GANLoss.__init__<br/>(gan_mode)"]
    
    Init --> Mode{gan_mode?}
    
    Mode -->|"'lsgan'"| LSGAN["self.loss = nn.MSELoss()<br/>Least Squares GAN"]
    Mode -->|"'vanilla'"| Vanilla["self.loss = nn.BCEWithLogitsLoss()<br/>Original GAN"]
    Mode -->|"'wgangp'"| WGAN["self.loss = None<br/>Wasserstein GAN-GP"]
    
    LSGAN --> Register["Register buffers:<br/>real_label=1.0<br/>fake_label=0.0"]
    Vanilla --> Register
    WGAN --> Register
    
    Register --> Call["__call__(prediction, target_is_real)"]
    
    Call --> Check{gan_mode?}
    
    Check -->|"'lsgan' or 'vanilla'"| Target["get_target_tensor()<br/>Create label tensor<br/>same size as prediction"]
    Check -->|"'wgangp'"| Direct["Direct computation:<br/>real: -prediction.mean()<br/>fake: prediction.mean()"]
    
    Target --> Compute["self.loss(prediction, target)"]
    Direct --> Return["Return loss"]
    Compute --> Return
```

#### Loss Computation Table

| Mode | Loss Function | Formula | Notes |
|------|--------------|---------|-------|
| `lsgan` | Mean Squared Error | `MSELoss(prediction, target)` | Stabilizes training, no saturation |
| `vanilla` | Binary Cross-Entropy | `BCEWithLogitsLoss(prediction, target)` | Original GAN formulation |
| `wgangp` | Wasserstein Distance | `-pred.mean()` (real), `pred.mean()` (fake) | Requires gradient penalty (see below) |

**Sources:** [models/networks.py:209-275]()

---

### Gradient Penalty (WGAN-GP)

The `cal_gradient_penalty()` function computes the gradient penalty term required for Wasserstein GAN with Gradient Penalty (WGAN-GP).

#### Gradient Penalty Computation Flow

```mermaid
flowchart TD
    Start["cal_gradient_penalty<br/>(netD, real_data, fake_data)"]
    
    Start --> Check{lambda_gp > 0?}
    Check -->|No| Return0["Return 0.0, None"]
    
    Check -->|Yes| InterpolateType{type?}
    
    InterpolateType -->|"'real'"| UseReal["interpolatesv = real_data"]
    InterpolateType -->|"'fake'"| UseFake["interpolatesv = fake_data"]
    InterpolateType -->|"'mixed'"| Mix["alpha ~ U(0,1)<br/>interpolatesv = alpha×real + (1-alpha)×fake"]
    
    UseReal --> Grad["interpolatesv.requires_grad_(True)"]
    UseFake --> Grad
    Mix --> Grad
    
    Grad --> Forward["disc_interpolates = netD(interpolatesv)"]
    Forward --> Compute["gradients = autograd.grad(<br/>outputs=disc_interpolates,<br/>inputs=interpolatesv,<br/>create_graph=True)"]
    
    Compute --> Flatten["gradients = gradients[0].view(batch, -1)"]
    Flatten --> Penalty["gradient_penalty = <br/>mean(((||gradients||_2 - constant)^2)) × lambda_gp"]
    
    Penalty --> ReturnGP["Return gradient_penalty, gradients"]
```

**Key parameters:**
- **type:** `'real'`, `'fake'`, or `'mixed'` (mixed is default, creates interpolation between real and fake)
- **constant:** Target gradient norm (default 1.0)
- **lambda_gp:** Weight for gradient penalty term (default 10.0)

**Purpose:** Enforces 1-Lipschitz constraint on discriminator to stabilize WGAN training.

**Sources:** [models/networks.py:278-310]()

---

## Normalization and Initialization

### Normalization Layer Selection

The `get_norm_layer()` function returns the appropriate normalization layer based on the configuration.

#### Normalization Options

| Type | Layer | Configuration | Use Case |
|------|-------|---------------|----------|
| `batch` | `nn.BatchNorm2d` | `affine=True, track_running_stats=True` | Standard training, batch statistics |
| `syncbatch` | `nn.SyncBatchNorm` | `affine=True, track_running_stats=True` | Distributed training, synchronized across GPUs |
| `instance` | `nn.InstanceNorm2d` | `affine=False, track_running_stats=False` | Style transfer, per-instance normalization |
| `none` | `Identity` | No normalization | When normalization not desired |

**Note:** Instance normalization is commonly used in image-to-image translation tasks because it normalizes each image independently, which is beneficial for style transfer.

**Sources:** [models/networks.py:18-40]()

---

### Weight Initialization Strategies

The `init_weights()` function applies one of four initialization strategies to network parameters.

#### Initialization Strategy Table

| Strategy | Method | Target Layers | Distribution | Notes |
|----------|--------|---------------|--------------|-------|
| `normal` | `init.normal_` | Conv, Linear | Normal(0, `init_gain`) | Default for pix2pix/CycleGAN papers |
| `xavier` | `init.xavier_normal_` | Conv, Linear | Xavier normal(`gain`) | Good for sigmoid/tanh activations |
| `kaiming` | `init.kaiming_normal_` | Conv, Linear | He normal(mode='fan_in') | Recommended for ReLU activations |
| `orthogonal` | `init.orthogonal_` | Conv, Linear | Orthogonal(`gain`) | Preserves gradient norms |

**Additional initialization rules:**
- **Bias terms:** Always initialized to 0.0
- **BatchNorm weights:** Initialized to Normal(1.0, `init_gain`)
- **BatchNorm biases:** Initialized to 0.0

**Default:** `init_type='normal'`, `init_gain=0.02`

**Sources:** [models/networks.py:74-107]()

---

### Learning Rate Schedulers

The `get_scheduler()` function creates learning rate schedulers for optimization.

#### Learning Rate Policy Comparison

| Policy | Scheduler | Configuration | Behavior |
|--------|-----------|---------------|----------|
| `linear` | `LambdaLR` | Custom lambda function | Constant for `n_epochs`, then linear decay to 0 over `n_epochs_decay` |
| `step` | `StepLR` | `step_size=lr_decay_iters, gamma=0.1` | Multiply LR by 0.1 every `lr_decay_iters` epochs |
| `plateau` | `ReduceLROnPlateau` | `factor=0.2, patience=5` | Reduce LR when metric plateaus |
| `cosine` | `CosineAnnealingLR` | `T_max=n_epochs` | Cosine annealing from initial LR to 0 |

**Linear policy formula:**
```python
lr_lambda = 1.0 - max(0, epoch + epoch_count - n_epochs) / float(n_epochs_decay + 1)
```

**Sources:** [models/networks.py:43-71]()

---

## Integration with Models

The following diagram shows how model classes interact with the networks module.

### Model-Network Integration

```mermaid
flowchart TD
    subgraph CycleGAN["CycleGANModel"]
        CG_Init["__init__()"]
        CG_Init --> CG_GA["self.netG_A = define_G(...)"]
        CG_Init --> CG_GB["self.netG_B = define_G(...)"]
        CG_Init --> CG_DA["self.netD_A = define_D(...)"]
        CG_Init --> CG_DB["self.netD_B = define_D(...)"]
        CG_Init --> CG_Loss["self.criterionGAN = GANLoss(...)"]
    end
    
    subgraph Pix2Pix["Pix2PixModel"]
        P2P_Init["__init__()"]
        P2P_Init --> P2P_G["self.netG = define_G(...)"]
        P2P_Init --> P2P_D["self.netD = define_D(...)"]
        P2P_Init --> P2P_Loss["self.criterionGAN = GANLoss(...)"]
    end
    
    subgraph Networks["models/networks.py"]
        DefG["define_G()"]
        DefD["define_D()"]
        GANLoss["GANLoss"]
        ResNet["ResnetGenerator"]
        UNet["UnetGenerator"]
        NLayer["NLayerDiscriminator"]
        Pixel["PixelDiscriminator"]
    end
    
    CG_GA --> DefG
    CG_GB --> DefG
    CG_DA --> DefD
    CG_DB --> DefD
    CG_Loss --> GANLoss
    
    P2P_G --> DefG
    P2P_D --> DefD
    P2P_Loss --> GANLoss
    
    DefG --> ResNet
    DefG --> UNet
    DefD --> NLayer
    DefD --> Pixel
```

**Sources:** [models/networks.py:132-203]()

---

## Common Configuration Examples

### Typical Generator Configurations

```python
# CycleGAN: ResNet with 9 blocks (for 256×256 images)
netG = define_G(
    input_nc=3, 
    output_nc=3, 
    ngf=64, 
    netG='resnet_9blocks',
    norm='instance',
    use_dropout=False,
    init_type='normal',
    init_gain=0.02
)

# Pix2Pix: U-Net with 8 downsampling layers (for 256×256 images)
netG = define_G(
    input_nc=3,
    output_nc=3,
    ngf=64,
    netG='unet_256',
    norm='batch',
    use_dropout=True,  # Dropout enabled for U-Net
    init_type='normal',
    init_gain=0.02
)
```

### Typical Discriminator Configurations

```python
# PatchGAN discriminator with 70×70 receptive field
netD = define_D(
    input_nc=3,
    ndf=64,
    netD='basic',  # n_layers=3
    norm='instance',
    init_type='normal',
    init_gain=0.02
)

# Deeper PatchGAN with 286×286 receptive field
netD = define_D(
    input_nc=3,
    ndf=64,
    netD='n_layers',
    n_layers_D=5,  # Custom depth
    norm='instance',
    init_type='normal',
    init_gain=0.02
)
```

**Sources:** [models/networks.py:132-203]()

---

## Summary

The `models/networks.py` module provides a comprehensive library of neural network architectures for image-to-image translation:

- **Factory pattern:** `define_G()` and `define_D()` create networks based on string identifiers
- **Generator options:** ResNet-based (9 or 6 blocks) and U-Net-based (128 or 256 resolution)
- **Discriminator options:** PatchGAN (configurable receptive field) and PixelGAN (1×1 receptive field)
- **Loss functions:** `GANLoss` supports vanilla, LSGAN, and WGAN-GP objectives
- **Initialization:** Multiple weight initialization strategies (normal, xavier, kaiming, orthogonal)
- **Normalization:** Supports batch, sync batch, instance, or no normalization
- **Learning rate:** Four scheduling policies (linear, step, plateau, cosine)

All models in the codebase ([CycleGAN](#3.2), [Pix2Pix](#3.3), [Test](#3.4), [Colorization](#3.5)) use these factory functions to instantiate their networks, ensuring consistent initialization and configuration across the entire system.

**Sources:** [models/networks.py:1-589]()

---

