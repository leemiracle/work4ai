# Page: Pixel2Style2Pixel Overview

# Pixel2Style2Pixel Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/teaser.png](docs/teaser.png)

</details>



## Purpose and Scope

Pixel2Style2Pixel (pSp) is a generic image-to-image translation framework that enables high-quality conversion between various image domains. This document provides an overview of the pSp system architecture, its core components, and its primary applications. The framework encodes input images directly into StyleGAN's latent space to leverage its generative capabilities without requiring adversarial training.

For detailed information about the training system, see [Training System](#2), and for inference procedures, see [Inference System](#3).

## Core Concept

The key innovation in pSp is its approach to image-to-image translation: instead of training separate end-to-end networks for each translation task, pSp uses an encoder to map input images to StyleGAN's latent space, allowing a pre-trained StyleGAN generator to produce the output images.

```mermaid
graph LR
    subgraph "pSp Framework Concept"
        InputImage["Input Image"] --> Encoder["pSp Encoder"]
        Encoder --> LatentW["W+ Latent Code"]
        LatentW --> StyleGAN["Pre-trained StyleGAN"]
        StyleGAN --> OutputImage["Output Image"]
    end
```

Sources: [README.md:10-17]()

## System Architecture

The pSp system consists of two primary components: an encoder network and a pre-trained StyleGAN generator. The encoder maps input images directly to StyleGAN's extended W+ latent space, which is then used by the StyleGAN generator to produce the output images.

```mermaid
graph TD
    subgraph "pSp System Architecture"
        Input["Input Image"] --> Encoder["pSp Encoder"]
        
        subgraph "Encoder Options"
            Encoder --> GSE["GradualStyleEncoder"]
            Encoder --> BWE["BackboneEncoderUsingLastLayerIntoW"]
            Encoder --> BWEP["BackboneEncoderUsingLastLayerIntoWPlus"]
        end
        
        GSE --> WPlus["W+ Latent Space"]
        BWE --> W["W Latent Space"]
        BWEP --> WPlus
        
        WPlus --> StyleGAN["StyleGAN Generator"]
        W --> StyleGAN
        
        StyleGAN --> Output["Output Image"]
    end
```

Sources: [README.md:25-27]()

### Encoder Architecture

The pSp framework supports several encoder architectures, with the GradualStyleEncoder being the primary one. This encoder progressively generates style vectors for each layer of the StyleGAN generator, resulting in a complete W+ latent code.

The encoder options include:

1. **GradualStyleEncoder** - Produces a series of style vectors directly for the extended W+ latent space
2. **BackboneEncoderUsingLastLayerIntoW** - Maps to the W latent space
3. **BackboneEncoderUsingLastLayerIntoWPlus** - Maps to the W+ latent space

Sources: [README.md:203-204](), [README.md:212-214](), [README.md:242-243]()

### W+ Latent Space

The W+ latent space is an extended version of StyleGAN's original W space, where instead of using a single latent vector for all style layers, a different style vector is used for each layer of the StyleGAN generator. This provides more control over the generated image and allows for better reconstruction quality.

## Data Flow

The pSp system can process various types of inputs through a unified pipeline, making it highly versatile for different image-to-image translation tasks.

```mermaid
flowchart LR
    subgraph "Input"
        SourceImage["Source Image"] 
        Sketch["Sketch"]
        SegMap["Segmentation Map"]
        LowResImage["Low-Resolution Image"]
    end
    
    subgraph "Processing Pipeline"
        Alignment["Face Alignment"]
        Transforms["Image Transforms"]
        Encoder["pSp Encoder"]
        LatentSpace["W+ Latent Space"]
        StyleGAN["StyleGAN Generator"]
    end
    
    SourceImage --> Alignment
    Sketch --> Transforms
    SegMap --> Transforms
    LowResImage --> Transforms
    
    Alignment --> Transforms
    Transforms --> Encoder
    Encoder --> LatentSpace
    LatentSpace --> StyleGAN
    
    StyleGAN --> ResultImage["Result Image"]
```

Sources: [README.md:153-162]()

## Applications

The pSp framework supports multiple image-to-image translation tasks without requiring task-specific architectures. Some of the key applications include:

### StyleGAN Inversion

The encoder can reconstruct real images by finding their corresponding latent representations in StyleGAN's latent space.

### Face Frontalization

This application transforms a profile or angled face image into a front-facing portrait.

### Conditional Image Synthesis

#### Sketch to Face
Converting a sketch drawing of a face into a photorealistic facial image.

#### Segmentation Map to Face
Generating a photorealistic face from a semantic segmentation map.

### Super Resolution

Transforming low-resolution images into high-resolution ones with realistic details.

### Toonify

Converting real face images into cartoon-style faces using a toonified StyleGAN model.

```mermaid
graph TD
    subgraph "pSp Applications"
        pSp["pSp Model"] --> Inversion["StyleGAN Inversion"]
        pSp --> Frontalization["Face Frontalization"]
        pSp --> Sketch2Face["Sketch to Face"]
        pSp --> Seg2Face["Segmentation to Face"]
        pSp --> SuperRes["Super Resolution"]
        pSp --> Toonify["Toonify"]
    end
```

Sources: [README.md:75-103](), [README.md:412-417]()

## Multi-Modal Synthesis with Style-Mixing

One of the powerful features of pSp is the ability to generate multiple plausible outputs for a single input through style-mixing. This is particularly useful for tasks like conditional image synthesis and super-resolution, where multiple valid outputs may exist.

```mermaid
graph LR
    subgraph "Style Mixing Process"
        InputImage["Input Image"] --> Encoder["pSp Encoder"]
        Encoder --> InputLatent["Input W+ Latent"]
        RandomLatent["Random Latent Vectors"] --> StyleMixing["Style Mixing"]
        InputLatent --> StyleMixing
        LatentMask["Latent Mask"] --> StyleMixing
        StyleMixing --> MixedLatents["Mixed Latents"]
        MixedLatents --> StyleGAN["StyleGAN Generator"]
        StyleGAN --> OutputVariants["Multiple Output Variants"]
    end
```

Style-mixing works by replacing certain style vectors in the encoded W+ latent representation with randomly sampled style vectors, resulting in variations in the output image while preserving the content dictated by the unchanged style vectors.

Sources: [README.md:352-376]()

## Training Process

The pSp framework is trained using a combination of losses that ensure both perceptual quality and identity preservation:

| Loss Type | Purpose | Applicable Tasks |
|-----------|---------|------------------|
| LPIPS Loss | Perceptual similarity | All tasks |
| ID Loss | Face identity preservation | Face-related tasks |
| L2 Loss | Pixel-level reconstruction | All tasks |
| W-Norm Loss | Regularization of latent space | All tasks |
| MoCo Loss | Feature similarity for non-facial domains | Non-facial tasks |

The training is managed by the Coach class, which handles the data loading, model initialization, training loop, and evaluation.

Sources: [README.md:188-290](), [README.md:304-311]()

## Implementation Details

The pSp framework is implemented as a PyTorch model that combines the encoder with a pre-trained StyleGAN generator. The main model class is defined in `models/psp.py`, which coordinates the encoding and generation processes.

For the encoder, the primary implementation is the GradualStyleEncoder in `models/encoders/psp_encoders.py`, which generates style vectors progressively for each layer of the StyleGAN generator.

The StyleGAN generator is based on the implementation from rosinality's StyleGAN2 PyTorch port, with adaptations to interface with the pSp encoder.

Sources: [README.md:440-444]()

## Inference Methods

The pSp framework provides several methods for running inference:

1. **Command-line Inference** - Using scripts/inference.py for batch processing
2. **Jupyter Notebook** - Interactive exploration via inference_playground.ipynb
3. **Predictor API** - Programmatic interface for integration into other applications

```mermaid
graph TD
    subgraph "Inference Methods"
        pSp["pSp Model"] --> CLI["Command-line Interface"]
        pSp --> Notebook["Jupyter Notebook"]
        pSp --> API["Predictor API"]
        
        CLI --> InferScript["inference.py"]
        CLI --> StyleMixScript["style_mixing.py"]
        Notebook --> InferNB["inference_playground.ipynb"]
        
        InferScript --> Applications["Applications"]
        StyleMixScript --> MultiModal["Multi-Modal Synthesis"]
        InferNB --> Applications
        InferNB --> MultiModal
        API --> Applications
    end
```

Sources: [README.md:325-350](), [README.md:123-126]()

## Conclusion

Pixel2Style2Pixel represents a significant advancement in image-to-image translation by leveraging the generative capabilities of StyleGAN through a direct encoding approach. Its versatility allows it to handle multiple translation tasks using a single framework, and its multi-modal synthesis capability enables creative applications beyond simple one-to-one mappings.

For more detailed information about specific components or tasks, refer to the other wiki pages in this documentation.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/encoders/psp_encoders.py](models/encoders/psp_encoders.py)
- [models/psp.py](models/psp.py)

</details>



This document explains the core architecture of the Pixel2Style2Pixel (pSp) framework. It details the main components of the model, including the encoder, StyleGAN generator, and latent space representations. For specific applications and implementation details, see [Applications](#1.2) and [Implementation Details](#4).

## Overview

The pSp framework is an image-to-image translation architecture that encodes images directly into the latent space of a pretrained StyleGAN generator. Unlike traditional GAN-based approaches, pSp doesn't require adversarial training for each task, making it more versatile and simpler to train.

```mermaid
graph LR
    subgraph "pSp Architecture"
        Input["Input Image"] --> Encoder["Encoder"]
        Encoder --> LatentSpace["W+ Latent Space"]
        LatentSpace --> StyleGAN["StyleGAN Generator"]
        StyleGAN --> Output["Output Image"]
    end
    
    style Input stroke-width:2px
    style Output stroke-width:2px
    style Encoder stroke-width:2px
    style StyleGAN stroke-width:2px
```

Sources: [models/psp.py:1-116](), [README.md:10-17]()

## Key Components

### pSp Module

The main module that integrates all components is the `pSp` class, which initializes the encoder and decoder (StyleGAN generator) and handles the forward pass through the network.

```mermaid
classDiagram
    class pSp {
        +encoder
        +decoder (Generator)
        +face_pool
        +latent_avg
        +set_encoder()
        +load_weights()
        +forward()
        +set_opts()
    }
```

Sources: [models/psp.py:22-116]()

### Encoder Architecture

The encoder is responsible for mapping input images to the W+ latent space. pSp supports three encoder variants:

1. **GradualStyleEncoder** (default): Produces a series of style vectors at different resolutions
2. **BackboneEncoderUsingLastLayerIntoW**: Maps directly to the W latent space
3. **BackboneEncoderUsingLastLayerIntoWPlus**: Maps directly to the W+ latent space

```mermaid
graph TD
    subgraph "Encoder Options"
        E["set_encoder()"] --> GS["GradualStyleEncoder"]
        E --> BW["BackboneEncoderUsingLastLayerIntoW"]
        E --> BWP["BackboneEncoderUsingLastLayerIntoWPlus"]
    end
    
    subgraph "GradualStyleEncoder Architecture"
        Input["Input Image"] --> InputLayer["Input Layer"]
        InputLayer --> Body["ResNet Body"]
        Body --> C1["Feature Map C1"]
        Body --> C2["Feature Map C2"]
        Body --> C3["Feature Map C3"]
        
        C3 --> CoarseStyles["Coarse Styles (0-2)"]
        C3 --> P2["P2 (Upsample + C2)"]
        P2 --> MiddleStyles["Middle Styles (3-6)"] 
        P2 --> P1["P1 (Upsample + C1)"]
        P1 --> FineStyles["Fine Styles (7-17)"]
        
        CoarseStyles --> Stack["Stack Latents"]
        MiddleStyles --> Stack
        FineStyles --> Stack
        Stack --> WPlus["W+ Latent Code"]
    end
```

Sources: [models/encoders/psp_encoders.py:35-116](), [models/psp.py:36-45]()

#### GradualStyleEncoder Details

The `GradualStyleEncoder` uses an IR-SE ResNet backbone followed by style extraction at different feature resolutions:

- **Coarse styles** (0-2): Generated from the deepest features (C3)
- **Middle styles** (3-6): Generated from upsampled features + mid-level features (P2)
- **Fine styles** (7-17): Generated from further upsampled features + shallow features (P1)

Each style vector is produced using a `GradualStyleBlock`, which consists of:
1. A series of convolutional layers and LeakyReLU activations
2. A final EqualLinear layer to produce a 512-dimensional style vector

Sources: [models/encoders/psp_encoders.py:11-32](), [models/encoders/psp_encoders.py:35-116]()

### W+ Latent Space

The W+ latent space is an extended version of StyleGAN's W space, where:

- **W space**: A single 512-dimensional vector controlling all styles
- **W+ space**: A series of 512-dimensional vectors (one for each style layer)

For a StyleGAN model with output resolution of 1024×1024, there are 18 style vectors (n_styles = 2×log₂(1024)-2 = 18).

```mermaid
graph LR
    subgraph "W Space (Single Vector)"
        W["w ∈ ℝ⁵¹²"]
    end
    
    subgraph "W+ Space (Multiple Vectors)"
        W0["w₀ ∈ ℝ⁵¹²"] 
        W1["w₁ ∈ ℝ⁵¹²"]
        W2["w₂ ∈ ℝ⁵¹²"]
        Wdots["..."]
        W17["w₁₇ ∈ ℝ⁵¹²"]
        
        W0 --- W1
        W1 --- W2
        W2 --- Wdots
        Wdots --- W17
    end
```

Sources: [models/psp.py:25-28]()

### StyleGAN Generator

The StyleGAN generator (decoder) takes the encoded W+ latent codes and generates output images. In pSp, a pretrained StyleGAN2 generator is used. Key features:

- The generator's weights are typically loaded from a pretrained model
- It processes the latent codes through a series of style modulation layers
- The output size can be configured (default is 1024×1024)

Sources: [models/psp.py:30-31](), [models/psp.py:47-67]()

## Data Flow

The following diagram illustrates how data flows through the pSp model during a forward pass:

```mermaid
flowchart TD
    Input["Input Image"] --> Encoder["Encoder"]
    Encoder --> Codes["Latent Codes (W+)"]
    
    subgraph "Optional Processing"
        LatentMask["Latent Mask"]
        InjectLatent["Inject Latent"]
        Alpha["Mixing Alpha"]
    end
    
    Codes --> ProcessedCodes["Processed Latent Codes"]
    LatentMask -.-> ProcessedCodes
    InjectLatent -.-> ProcessedCodes
    Alpha -.-> ProcessedCodes
    
    ProcessedCodes --> Decoder["StyleGAN Decoder"]
    Decoder --> Images["Generated Images"]
    
    subgraph "Optional Resizing"
        ResizeOp["Face Pool (256x256)"]
    end
    
    Images --> ResizeOp
    ResizeOp --> FinalOutput["Final Output Images"]
```

Sources: [models/psp.py:69-105]()

## Forward Pass Implementation

The forward pass in the pSp model consists of these steps:

1. The encoder generates latent codes from the input image
2. If enabled, the codes are normalized with respect to the center of an average face
3. If a latent mask is specified, certain styles can be zeroed out or replaced with injected styles
4. The decoder generates images from the processed latent codes
5. If resize is enabled, the images are resized to 256×256 using a pooling operation

Notable parameters in the forward method:
- `latent_mask`: Allows selective modification of style vectors
- `inject_latent`: Provides alternative style vectors for specified indices
- `alpha`: Controls the mixing between original and injected latents
- `randomize_noise`: Determines whether to use random noise in the StyleGAN generator
- `return_latents`: Whether to return the latent codes alongside the generated images

Sources: [models/psp.py:69-105]()

## Model Initialization and Weight Loading

When initializing a pSp model:

1. The number of style inputs (`n_styles`) is calculated based on the output resolution
2. The encoder is initialized based on the specified encoder type
3. The StyleGAN decoder is initialized with the desired output size
4. Weights are loaded either from a checkpoint or from separate encoder and decoder pretrained models
5. The average latent vector is loaded to enable starting from an average face encoding

Sources: [models/psp.py:24-67]()

## Integration with Other Components

The pSp core architecture integrates with:

1. **Training System**: The Coach class manages the training process, loss calculations, etc.
2. **Inference System**: Various scripts and interfaces allow using trained pSp models for different applications
3. **Applications**: The architecture supports multiple applications including face frontalization, sketch-to-face, etc.

```mermaid
graph TD
    subgraph "Core Architecture"
        pSp["pSp Model"] --> |Contains| Encoder
        pSp --> |Contains| StyleGAN["StyleGAN Generator"]
    end
    
    subgraph "Training System"
        Coach["Coach Class"] --> |Uses| pSp
        Coach --> |Calculates| Losses["Loss Functions"]
    end
    
    subgraph "Inference System"
        Scripts["Inference Scripts"] --> |Use| pSp
        Notebooks["Jupyter Notebooks"] --> |Use| pSp
    end
    
    subgraph "Applications"
        pSp --> StyleGANInversion["StyleGAN Inversion"]
        pSp --> Frontalization["Face Frontalization"]
        pSp --> Sketch2Face["Sketch to Face"]
        pSp --> Seg2Face["Segmentation to Face"]
        pSp --> SuperResolution["Super Resolution"]
    end
```

Sources: [README.md:60-104](), [README.md:25-28]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/frontalization_inputs.jpg](docs/frontalization_inputs.jpg)
- [docs/frontalization_outputs.jpg](docs/frontalization_outputs.jpg)
- [docs/seg2image.png](docs/seg2image.png)
- [docs/sketch2image.png](docs/sketch2image.png)
- [docs/super_res_32.jpg](docs/super_res_32.jpg)
- [docs/toonify_input.jpg](docs/toonify_input.jpg)
- [docs/toonify_output.jpg](docs/toonify_output.jpg)

</details>



This page documents the various applications of the pixel2style2pixel (pSp) framework for image-to-image translation tasks. The pSp model provides a unified approach to solving multiple computer vision tasks by encoding inputs into StyleGAN's W+ latent space.

For information on the core architecture of pSp, see [Core Architecture](#1.1).

## Overview of Applications

The pSp framework maps input images to StyleGAN's W+ latent space, enabling various image-to-image translation tasks without requiring task-specific architectures or adversarial training.

```mermaid
graph LR
    subgraph "pSp Framework Flow"
        Input["Input Image"] --> Encoder["pSp Encoder"]
        Encoder --> LatentSpace["W+ Latent Space"]
        LatentSpace --> StyleGAN["StyleGAN Generator"]
        StyleGAN --> Output["Output Image"]
    end
    
    subgraph "Application Types"
        Inv["StyleGAN Inversion"]
        Front["Face Frontalization"]
        S2F["Sketch to Face"]
        Seg2F["Segmentation to Face"]
        SR["Super Resolution"]
        Toon["Toonify"]
    end
    
    Output --> Inv
    Output --> Front
    Output --> S2F
    Output --> Seg2F
    Output --> SR
    Output --> Toon
```

Sources: [README.md:75-104]()

## StyleGAN Encoding (Inversion)

StyleGAN encoding, also called inversion, finds the latent code of real images in the latent domain of a pretrained StyleGAN generator, enabling accurate reconstruction.

```mermaid
graph LR
    subgraph "StyleGAN Inversion Process"
        RealImage["Real Face Image"] --> pSpEncoder["pSp Encoder"]
        pSpEncoder --> WPlus["W+ Latent Vector"]
        WPlus --> StyleGANGen["StyleGAN Generator"]
        StyleGANGen --> ReconImage["Reconstructed Image"]
    end
```

### Training Configuration

To train a pSp model for StyleGAN inversion, the following specific configuration is used:

```
dataset_type: ffhq_encode
encoder_type: GradualStyleEncoder
lpips_lambda: 0.8
l2_lambda: 1
id_lambda: 0.1
```

This configuration balances reconstruction quality with identity preservation using LPIPS perceptual loss, L2 pixel-wise loss, and identity loss.

### Example Results

StyleGAN encoding accurately reconstructs real images by finding their latent representation:

![StyleGAN Encoding](/docs/encoding_inputs.jpg)
![StyleGAN Encoding Outputs](/docs/encoding_outputs.jpg)

Sources: [README.md:192-208](), [README.md:76-81]()

## Face Frontalization

Face frontalization generates a front-facing face from a given input image (which may be a profile or angled view).

```mermaid
graph LR
    subgraph "Face Frontalization Pipeline"
        ProfileFace["Profile/Angled Face"] --> FaceAlignment["Face Alignment"]
        FaceAlignment --> pSpEncoder["pSp Encoder"]
        pSpEncoder --> WPlus["W+ Latent Vector"]
        WPlus --> StyleGANGen["StyleGAN Generator"]
        StyleGANGen --> FrontalFace["Frontal Face"]
    end
```

### Training Configuration

Frontalization requires specialized loss weights to focus on preserving identity:

```
dataset_type: ffhq_frontalize
lpips_lambda: 0.08
l2_lambda: 0.001
lpips_lambda_crop: 0.8
l2_lambda_crop: 0.01
id_lambda: 1
w_norm_lambda: 0.005
```

The higher `id_lambda` ensures the frontalized face maintains the identity of the input face, while the `lpips_lambda_crop` and `l2_lambda_crop` focus reconstruction on the face region.

### Example Results

The model successfully generates front-facing faces from profile or angled images:

![Frontalization Inputs](/docs/frontalization_inputs.jpg)
![Frontalization Outputs](/docs/frontalization_outputs.jpg)

Sources: [README.md:210-229](), [README.md:84-89]()

## Conditional Image Synthesis

Conditional image synthesis generates photo-realistic face images from abstract inputs such as sketches or segmentation maps. This is a more ambiguous task that can produce multiple valid outputs.

### Sketch to Face

This application transforms simple sketch inputs into realistic face images.

```mermaid
graph LR
    subgraph "Sketch to Face Pipeline"
        Sketch["Face Sketch"] --> InputTransform["Input Transforms"]
        InputTransform --> pSpEncoder["pSp Encoder"]
        pSpEncoder --> WPlus["W+ Latent Vector"]
        
        RandomLatent["Random Latent Vector"] --> StyleMixing["Style Mixing"]
        WPlus --> StyleMixing
        
        StyleMixing --> StyleGANGen["StyleGAN Generator"]
        StyleGANGen --> RealisticFace["Realistic Face"]
    end
```

#### Training Configuration

Sketch-to-face conversion requires specific input channel configuration:

```
dataset_type: celebs_sketch_to_face
label_nc: 1
input_nc: 1
lpips_lambda: 0.8
l2_lambda: 1
id_lambda: 0
w_norm_lambda: 0.005
```

Note the `id_lambda: 0` - identity preservation is not used since there's no ground truth identity to preserve.

### Segmentation Map to Face

This application transforms semantic segmentation maps into realistic face images.

```mermaid
graph LR
    subgraph "Segmentation to Face Pipeline"
        SegMap["Segmentation Map"] --> InputTransform["Input Transforms"]
        InputTransform --> pSpEncoder["pSp Encoder"]
        pSpEncoder --> WPlus["W+ Latent Vector"]
        
        RandomLatent["Random Latent Vector"] --> StyleMixing["Style Mixing"]
        WPlus --> StyleMixing
        LatentMask["Latent Mask (8-17)"] --> StyleMixing
        
        StyleMixing --> StyleGANGen["StyleGAN Generator"]
        StyleGANGen --> RealisticFace["Realistic Face"]
    end
```

#### Training Configuration

Segmentation-to-face conversion requires multi-channel input:

```
dataset_type: celebs_seg_to_face
label_nc: 19
input_nc: 19
lpips_lambda: 0.8
l2_lambda: 1
id_lambda: 0
w_norm_lambda: 0.005
```

The `label_nc: 19` parameter specifies 19 semantic categories in the segmentation maps.

### Example Results

The model generates realistic faces from both sketches and segmentation maps:

![Segmentation to Image](/docs/seg2image.png)
![Sketch to Image](/docs/sketch2image.png)

Sources: [README.md:231-273](), [README.md:91-96]()

## Super Resolution

The super resolution application generates high-resolution images from low-resolution inputs, supporting upscaling factors up to 32x.

```mermaid
graph LR
    subgraph "Super Resolution Pipeline"
        LowResImage["Low Resolution Image"] --> pSpEncoder["pSp Encoder"]
        pSpEncoder --> WPlus["W+ Latent Vector"]
        WPlus --> StyleGANGen["StyleGAN Generator"]
        StyleGANGen --> HighResImage["High Resolution Image"]
    end
    
    subgraph "Multi-Modal Output with Style Mixing"
        WPlus --> |"Coarse styles unchanged"| MixedLatent1["Mixed Latent 1"]
        WPlus --> |"Coarse styles unchanged"| MixedLatent2["Mixed Latent 2"]
        RandomLatent1["Random Latent 1"] --> |"Fine styles (8-17)"| MixedLatent1
        RandomLatent2["Random Latent 2"] --> |"Fine styles (8-17)"| MixedLatent2
        MixedLatent1 --> StyleGANGen1["StyleGAN Generator"]
        MixedLatent2 --> StyleGANGen2["StyleGAN Generator"]
        StyleGANGen1 --> Output1["Output Variant 1"]
        StyleGANGen2 --> Output2["Output Variant 2"]
    end
```

### Training Configuration

Super resolution requires training with multiple downsampling factors:

```
dataset_type: celebs_super_resolution
resize_factors: 1,2,4,8,16,32
lpips_lambda: 0.8
l2_lambda: 1
id_lambda: 0.1
w_norm_lambda: 0.005
```

The `resize_factors` parameter trains the model to handle multiple levels of degradation.

### Example Results

The model successfully upscales extremely low-resolution inputs:

![Super Resolution 32x](/docs/super_res_32.jpg)
![Super Resolution Style Mixing](/docs/super_res_style_mixing.jpg)

Sources: [README.md:275-292](), [README.md:98-103]()

## Multi-Modal Synthesis with Style-Mixing

Style-mixing is a key feature of pSp that enables generating multiple plausible outputs from a single input by manipulating the latent representation.

```mermaid
graph LR
    subgraph "Style Mixing Process"
        InputImage["Input Image"] --> pSpEncoder["pSp Encoder"]
        pSpEncoder --> SourceLatent["Source W+ Latent"]
        
        RandomLatents["Random Latents"] --> StyleMixing["Style Mixing"]
        SourceLatent --> StyleMixing
        LatentMask["Latent Mask (e.g., 8-17)"] --> StyleMixing
        
        StyleMixing --> MixedLatents["Multiple Mixed Latents"]
        MixedLatents --> StyleGANGen["StyleGAN Generator"]
        StyleGANGen --> MultipleOutputs["Multiple Output Variants"]
    end
```

### Implementation

Style mixing is implemented in `scripts/style_mixing.py` and can be configured with:

- `n_outputs_to_generate`: Number of style variants to produce
- `latent_mask`: Which latent dimensions to mix (typically 8-17 for fine details)
- `mix_alpha`: Interpolation factor between original and random latents

Style mixing is especially useful for ambiguous tasks like sketch-to-face and super-resolution where multiple outputs could be valid.

Sources: [README.md:352-376]()

## Additional Applications: Toonify

Toonify transforms real face images into cartoon-style renderings using a specialized StyleGAN generator.

```mermaid
graph LR
    subgraph "Toonify Pipeline"
        RealFace["Real Face Image"] --> pSpEncoder["pSp Encoder"]
        pSpEncoder --> WPlus["W+ Latent Vector"]
        WPlus --> ToonStyleGAN["Toonified StyleGAN Generator"]
        ToonStyleGAN --> ToonifiedFace["Toonified Face"]
    end
```

### Training Configuration

Toonify uses the same setup as StyleGAN inversion but with a specialized StyleGAN model:

```
dataset_type: ffhq_encode
stylegan_weights: path/to/toonify_stylegan.pt
id_lambda: 1
w_norm_lambda: 0.025
max_steps: 6000
```

The increased `id_lambda` and `w_norm_lambda` help preserve facial identity while achieving the toonified effect.

### Example Results

The model successfully transforms real faces into toonified versions:

![Toonify Input](/docs/toonify_input.jpg)
![Toonify Output](/docs/toonify_output.jpg)

Sources: [README.md:411-430]()

## Pretrained Models

The following pretrained models are available for the various applications:

| Application | Model Path | Description |
|-------------|------------|-------------|
| StyleGAN Inversion | `pretrained_models/psp_ffhq_encode.pt` | pSp trained with FFHQ dataset for StyleGAN inversion |
| Face Frontalization | `pretrained_models/psp_ffhq_frontalization.pt` | pSp trained with FFHQ dataset for face frontalization |
| Sketch to Face | `pretrained_models/psp_celebs_sketch_to_face.pt` | pSp trained with CelebA-HQ for sketch to face synthesis |
| Segmentation to Face | `pretrained_models/psp_celebs_seg_to_face.pt` | pSp trained with CelebAMask-HQ for segmentation to face synthesis |
| Super Resolution | `pretrained_models/psp_celebs_super_resolution.pt` | pSp trained with CelebA-HQ for super resolution (up to 32x) |
| Toonify | `pretrained_models/psp_ffhq_toonify.pt` | pSp trained with FFHQ dataset for toonification |

These models can be used directly with the inference scripts for quick results without retraining.

Sources: [README.md:128-138]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [training/coach.py](training/coach.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Pixel2Style2Pixel (pSp) training system. It explains the architecture, components, and workflow of the training pipeline used to train the pSp encoder-decoder model for various image-to-image translation tasks. This page focuses on the training process itself, while the specific details of the Coach class that manages training, loss functions, and training configuration are covered in [Coach Class](#2.1), [Loss Functions](#2.2), and [Training Configuration](#2.3) respectively.

## Training System Architecture

The training system in pSp is designed to be flexible and support multiple image-to-image translation tasks, from face frontalization to sketch-to-image conversion. It centers around the Coach class which orchestrates the entire training process.

### Training System Overview

```mermaid
graph TD
    subgraph "Training Pipeline"
        TrainOpts["Training Options"] --> Coach
        Dataset["Dataset Configuration"] --> Coach
        
        subgraph "Coach Class Components"
            Coach --> ModelInit["Initialize pSp Model"]
            Coach --> LossInit["Initialize Loss Functions"]
            Coach --> DatasetInit["Configure Datasets"]
            Coach --> OptimizerInit["Configure Optimizer"]
            Coach --> TrainLoop["Training Loop"]
            Coach --> Validation["Validation Logic"]
            Coach --> Checkpoint["Checkpoint Management"]
            Coach --> Logging["Logging & Visualization"]
        end
        
        subgraph "Loss Functions"
            LossInit --> MSE["L2/MSE Loss"]
            LossInit --> LPIPS["LPIPS Loss"]
            LossInit --> ID["ID Loss"]
            LossInit --> WNorm["W-Norm Loss"]
            LossInit --> MoCo["MoCo Loss"]
        end
        
        subgraph "Logging Systems"
            Logging --> TensorBoard["TensorBoard"]
            Logging --> WandB["Weights & Biases"]
        end
    end

    style Coach stroke-width:2px
    style TrainLoop stroke-width:2px
```

Sources: [training/coach.py:22-291](), [README.md:85-104]()

### Training Data Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        SourceImg["Source Image"] --> Transform["Transformations"]
        Transform --> Encoder["pSp Encoder"]
        Encoder --> LatentW["W+ Latent Space"]
        LatentW --> Generator["StyleGAN Generator"]
        Generator --> OutputImg["Output Image"]
    end
    
    subgraph "Loss Calculation"
        OutputImg --> LossCalc["Loss Calculation"]
        TargetImg["Target Image"] --> LossCalc
        SourceImg -.-> LossCalc
        LatentW -.-> LossCalc
        LossCalc --> TotalLoss["Total Loss"]
    end
    
    subgraph "Optimization"
        TotalLoss --> Backprop["Backpropagation"]
        Backprop --> Optimizer["Optimizer (Adam/Ranger)"]
        Optimizer --> UpdateWeights["Update Model Weights"]
    end
    
    subgraph "Monitoring"
        TotalLoss --> Logger["Logging (TensorBoard/W&B)"]
        OutputImg --> Logger
        Logger --> Metrics["Training Metrics"]
        Logger --> Images["Generated Images"]
    end
```

Sources: [training/coach.py:84-126](), [training/coach.py:206-242]()

## Training Process

The pSp training process follows a supervised learning approach where the model is trained to translate source images to target images. The training is managed by the Coach class which handles the initialization, training loop, validation, and checkpointing.

### Initialization Phase

Before training begins, the Coach class performs several initialization steps:

1. **Model Initialization**: Creates and initializes the pSp model, which consists of an encoder and a pre-trained StyleGAN generator.
2. **Loss Function Initialization**: Initializes all required loss functions based on the provided configuration.
3. **Optimizer Configuration**: Sets up the optimizer (Adam or Ranger) for updating model parameters.
4. **Dataset Configuration**: Creates training and test datasets with appropriate transformations.
5. **Logging Setup**: Initializes TensorBoard and optionally Weights & Biases for logging training progress.

```mermaid
sequenceDiagram
    participant TrainScript as "Train Script"
    participant Coach as "Coach Class"
    participant PSP as "pSp Model"
    participant Losses as "Loss Functions"
    participant DataLoaders as "DataLoaders"
    participant Logger as "Logger"
    
    TrainScript->>Coach: Initialize(opts)
    Coach->>PSP: Initialize model
    Coach->>Losses: Initialize loss functions
    Coach->>Coach: Configure optimizer
    Coach->>DataLoaders: Configure datasets and dataloaders
    Coach->>Logger: Initialize TensorBoard/W&B
    Coach->>Coach: Create checkpoint directory
    TrainScript->>Coach: train()
```

Sources: [training/coach.py:23-83]()

### Training Loop

The training loop is the core of the training process, where the model learns to map source images to target images:

1. For each batch of training data:
   - Reset the optimizer gradients
   - Forward pass through the model to get output images and latent vectors
   - Calculate loss using various loss functions
   - Backward pass to compute gradients
   - Update model parameters using the optimizer
   - Log metrics and images periodically
   - Perform validation at specified intervals
   - Save checkpoints as needed

```mermaid
graph TD
    Start["Start Training"] --> Loop["For each batch"]
    Loop --> ZeroGrad["Zero Gradients"]
    ZeroGrad --> Forward["Forward Pass (x → y_hat, latent)"]
    Forward --> LossCalc["Calculate Loss (x, y, y_hat, latent)"]
    LossCalc --> Backward["Backward Pass"]
    Backward --> OptStep["Optimizer Step"]
    OptStep --> Logging["Log Metrics & Images (if interval)"]
    Logging --> Validation["Validation (if interval)"]
    Validation --> Checkpoint["Save Checkpoint (if interval)"]
    Checkpoint --> Check["Global Step < Max Steps?"]
    Check -->|Yes| Loop
    Check -->|No| End["End Training"]
```

Sources: [training/coach.py:84-126]()

### Validation Process

Validation is performed at regular intervals to evaluate the model's performance on unseen data:

1. Set the model to evaluation mode
2. For each batch in the validation dataset:
   - Forward pass through the model
   - Calculate validation loss
   - Log validation metrics and images
3. Return to training mode
4. Update best model if validation loss improved

Sources: [training/coach.py:127-158]()

### Checkpointing

The training system periodically saves model checkpoints to allow resuming training and using the trained model for inference:

1. **Regular Checkpoints**: Saved at specified intervals
2. **Best Model Checkpoint**: Saved when validation loss improves
3. **Final Checkpoint**: Saved at the end of training

Each checkpoint contains:
- Model state dictionary
- Training options
- Latent average (if using latent averaging)

Sources: [training/coach.py:160-172](), [training/coach.py:282-290]()

## Loss Functions

The pSp training system uses multiple loss functions that can be combined with different weights to achieve the desired results for various tasks:

| Loss Function | Purpose | Configuration Parameter |
|---------------|---------|-------------------------|
| L2 (MSE) Loss | Pixel-level reconstruction | `l2_lambda` |
| LPIPS Loss | Perceptual similarity | `lpips_lambda` |
| ID Loss | Face identity preservation | `id_lambda` |
| W-Norm Loss | Latent space regularization | `w_norm_lambda` |
| MoCo Loss | Non-facial domain similarity | `moco_lambda` |
| Crop Losses | Focus on facial regions | `lpips_lambda_crop`, `l2_lambda_crop` |

The loss calculation combines these individual losses based on their respective lambda values:

```
total_loss = id_lambda * id_loss + 
             l2_lambda * l2_loss + 
             lpips_lambda * lpips_loss + 
             lpips_lambda_crop * lpips_crop_loss + 
             l2_lambda_crop * l2_crop_loss + 
             w_norm_lambda * w_norm_loss + 
             moco_lambda * moco_loss
```

Note: ID Loss and MoCo Loss cannot be used simultaneously - only one should have a non-zero lambda value.

Sources: [training/coach.py:43-54](), [training/coach.py:206-242]()

## Dataset Configuration

The training system supports various dataset configurations for different image-to-image translation tasks:

```mermaid
flowchart TD
    subgraph "Dataset Configuration"
        Config["Dataset Configuration"] --> TypeSelection["Dataset Type Selection"]
        TypeSelection --> TransformConfig["Transform Configuration"]
        TransformConfig --> SourceTransform["Source Image Transforms"]
        TransformConfig --> TargetTransform["Target Image Transforms"]
        SourceTransform --> DataLoader["DataLoader Creation"]
        TargetTransform --> DataLoader
    end
    
    subgraph "Dataset Types"
        DatasetType["Dataset Type"] --> FFHQ["FFHQ Encode"]
        DatasetType --> Frontalize["FFHQ Frontalize"]
        DatasetType --> Sketch["Sketch to Face"]
        DatasetType --> Seg["Segmentation to Face"]
        DatasetType --> SuperRes["Super Resolution"]
    end
```

The dataset configuration includes:
- Source and target data roots
- Image transformations for source and target images
- Batch size and number of workers
- Additional dataset-specific parameters

Sources: [training/coach.py:183-204]()

## Task-Specific Configurations

The pSp training system supports various image-to-image translation tasks, each with its recommended configuration:

### StyleGAN Inversion

Used to find the latent code of real images in StyleGAN's latent space:

```
python scripts/train.py \
--dataset_type=ffhq_encode \
--lpips_lambda=0.8 \
--l2_lambda=1 \
--id_lambda=0.1
```

### Face Frontalization

Generates front-facing images from profile face images:

```
python scripts/train.py \
--dataset_type=ffhq_frontalize \
--lpips_lambda=0.08 \
--l2_lambda=0.001 \
--lpips_lambda_crop=0.8 \
--l2_lambda_crop=0.01 \
--id_lambda=1 \
--w_norm_lambda=0.005
```

### Conditional Image Synthesis

For generating images from sketches or segmentation maps:

```
python scripts/train.py \
--dataset_type=celebs_sketch_to_face \
--lpips_lambda=0.8 \
--l2_lambda=1 \
--id_lambda=0 \
--w_norm_lambda=0.005 \
--label_nc=1 \
--input_nc=1
```

### Super Resolution

For enhancing low-resolution images:

```
python scripts/train.py \
--dataset_type=celebs_super_resolution \
--lpips_lambda=0.8 \
--l2_lambda=1 \
--id_lambda=0.1 \
--w_norm_lambda=0.005 \
--resize_factors=1,2,4,8,16,32
```

Sources: [README.md:192-291]()

## Monitoring and Logging

The training system provides comprehensive monitoring and logging capabilities:

1. **TensorBoard Integration**:
   - Loss metrics logging
   - Generated image visualization
   - Learning rate tracking

2. **Weights & Biases Integration** (optional):
   - Remote experiment tracking
   - Collaborative experiment management
   - Advanced visualization

3. **Local Image Logging**:
   - Input, target, and output image visualization
   - Regular sampling during training
   - Validation batch visualization

Sources: [training/coach.py:244-280](), [README.md:313-322]()

## Code Structure and Implementation

The training system is primarily implemented in the `training/coach.py` file, with the main class being `Coach`. Here's a summary of the key methods:

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize the Coach with options, model, losses, datasets, etc. |
| `train` | Main training loop |
| `validate` | Validation logic |
| `checkpoint_me` | Save model checkpoints |
| `configure_optimizers` | Set up the optimizer |
| `configure_datasets` | Set up datasets and dataloaders |
| `calc_loss` | Calculate combined loss from individual losses |
| `log_metrics` | Log metrics to TensorBoard/W&B |
| `parse_and_log_images` | Process and log images |

Sources: [training/coach.py:22-291]()

## Conclusion

The pSp training system is a flexible and powerful framework for training image-to-image translation models using the pixel2style2pixel approach. It supports various tasks, loss functions, and monitoring tools, making it adaptable to different applications and research needs. The system is centered around the Coach class, which manages the entire training process, from initialization to model checkpointing.

For more detailed information about specific components, refer to the following pages:
- [Coach Class](#2.1) - Detailed explanation of the Coach class implementation
- [Loss Functions](#2.2) - In-depth coverage of the various loss functions
- [Training Configuration](#2.3) - Comprehensive documentation of training configuration options

---

# Page: Coach Class

# Coach Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/coach.py](training/coach.py)
- [utils/wandb_utils.py](utils/wandb_utils.py)

</details>



The Coach class is the central training manager for the Pixel2Style2Pixel (pSp) framework. It orchestrates the entire training process, including model initialization, loss function setup, dataset configuration, optimization, training loop execution, validation, and model checkpointing. This page documents the Coach class implementation, its components, and how it fits into the broader pSp training system.

For information about the specific loss functions used in training, see [Loss Functions](#2.2). For details on training configuration options, see [Training Configuration](#2.3).

## Overview

The Coach class provides a comprehensive training framework that handles:

1. Model initialization and setup
2. Loss function configuration
3. Dataset and dataloader preparation
4. Optimization strategy implementation
5. Training loop execution
6. Periodic validation
7. Model checkpointing
8. Logging and visualization

```mermaid
flowchart TD
    subgraph "Coach Class Architecture"
        init["Initialize"]
        train["Train"]
        validate["Validate"]
        calcLoss["Calculate Loss"]
        checkpoint["Checkpoint Model"]
        configureOpt["Configure Optimizers"]
        configureDS["Configure Datasets"]
        logMetrics["Log Metrics"]
        
        init --> |"Creates model,\nlosses, optimizers"| train
        train --> |"Periodic validation"| validate
        train --> |"Calculate loss"| calcLoss
        validate --> |"Calculate loss"| calcLoss
        train --> |"Save model"| checkpoint
        validate --> |"Return best model"| checkpoint
        init --> |"Setup optimizer"| configureOpt
        init --> |"Setup datasets"| configureDS
        train --> |"Log progress"| logMetrics
        validate --> |"Log results"| logMetrics
    end
```

Sources: [training/coach.py:22-83](training/coach.py:22-83), [training/coach.py:84-126](training/coach.py:84-126), [training/coach.py:127-158](training/coach.py:127-158)

## Coach Initialization

When instantiated, the Coach class sets up all components needed for training:

```mermaid
sequenceDiagram
    participant "Training Script" as Script
    participant "Coach" as Coach
    participant "pSp Model" as Model
    participant "Loss Functions" as Loss
    participant "Datasets" as Data
    participant "Optimizer" as Opt
    participant "Logger" as Log

    Script->>Coach: __init__(opts)
    Coach->>Model: Initialize pSp model
    Coach->>Loss: Initialize loss functions
    Coach->>Opt: Configure optimizers
    Coach->>Data: Configure datasets & dataloaders
    Coach->>Log: Initialize loggers (TensorBoard, WandB)
    Coach->>Coach: Setup checkpoint directory
```

The initialization process follows these steps:

1. Store training options and initialize global step counter
2. Set up device for training (CUDA)
3. Initialize WandB logger if enabled
4. Create and configure the pSp model
5. Estimate latent average if not available
6. Initialize loss functions based on configuration:
   - MSE Loss
   - LPIPS Loss
   - ID Loss
   - W-Norm Loss
   - MoCo Loss
7. Set up the optimizer
8. Configure datasets and dataloaders
9. Initialize TensorBoard logger
10. Set up checkpoint directory

Sources: [training/coach.py:22-83](training/coach.py:22-83)

## Key Components

### Model Initialization

The Coach initializes the pSp model and configures it for training:

```python
# Initialize network
self.net = pSp(self.opts).to(self.device)

# Estimate latent_avg via dense sampling if latent_avg is not available
if self.net.latent_avg is None:
    self.net.latent_avg = self.net.decoder.mean_latent(int(1e5))[0].detach()
```

Sources: [training/coach.py:35-40](training/coach.py:35-40)

### Loss Function Setup

The Coach class supports multiple loss functions that can be combined during training:

| Loss Function | Config Parameter | Purpose |
|---------------|------------------|---------|
| MSE Loss | `l2_lambda` | Pixel-level reconstruction loss |
| LPIPS Loss | `lpips_lambda` | Perceptual similarity loss |
| ID Loss | `id_lambda` | Identity preservation loss |
| W-Norm Loss | `w_norm_lambda` | Latent space regularization |
| MoCo Loss | `moco_lambda` | Contrastive learning loss |
| MSE Loss (crop) | `l2_lambda_crop` | Pixel-level loss on cropped face area |
| LPIPS Loss (crop) | `lpips_lambda_crop` | Perceptual loss on cropped face area |

These loss functions are initialized conditionally based on their respective lambda values:

```python
self.mse_loss = nn.MSELoss().to(self.device).eval()
if self.opts.lpips_lambda > 0:
    self.lpips_loss = LPIPS(net_type='alex').to(self.device).eval()
if self.opts.id_lambda > 0:
    self.id_loss = id_loss.IDLoss().to(self.device).eval()
# ... and so on
```

Sources: [training/coach.py:42-54](training/coach.py:42-54), [training/coach.py:206-242](training/coach.py:206-242)

### Optimizer Configuration

The Coach supports two optimizers:
- Adam optimizer
- Ranger optimizer (RAdam + LookAhead)

The optimizer is configured to train the encoder parameters by default, with optional decoder training:

```python
def configure_optimizers(self):
    params = list(self.net.encoder.parameters())
    if self.opts.train_decoder:
        params += list(self.net.decoder.parameters())
    if self.opts.optim_name == 'adam':
        optimizer = torch.optim.Adam(params, lr=self.opts.learning_rate)
    else:
        optimizer = Ranger(params, lr=self.opts.learning_rate)
    return optimizer
```

Sources: [training/coach.py:173-181](training/coach.py:173-181)

### Dataset Configuration

The Coach configures datasets and dataloaders for training and validation:

```mermaid
flowchart TD
    subgraph "Dataset Configuration Flow"
        opts["Training Options"]
        datasetType["Dataset Type"]
        dsConfig["Dataset Config"]
        transforms["Transforms Configuration"]
        trainDS["Training Dataset"]
        testDS["Test Dataset"]
        dataloader["Data Loaders"]
        
        opts --> datasetType
        datasetType --> dsConfig
        dsConfig --> transforms
        transforms --> trainDS
        transforms --> testDS
        trainDS --> dataloader
        testDS --> dataloader
    end
```

The dataset configuration process:
1. Validates dataset type against available configurations
2. Retrieves dataset arguments from the configuration
3. Sets up appropriate transforms
4. Creates training and test datasets with source and target roots
5. Configures dataloaders with batch size and worker settings

Sources: [training/coach.py:183-204](training/coach.py:183-204)

## Training Process

The training process is implemented in the `train()` method, which executes the main training loop:

```mermaid
flowchart TD
    start["Start Training"] --> loop["For each batch in dataloader"]
    loop --> zeroGrad["Zero Gradients"]
    zeroGrad --> forward["Forward Pass"]
    forward --> loss["Calculate Loss"]
    loss --> backward["Backward Pass"]
    backward --> step["Optimizer Step"]
    step --> logging["Log Progress"]
    logging --> validation["Periodic Validation"]
    validation --> checkpoint["Save Checkpoint"]
    checkpoint --> continue["Continue Loop?"]
    continue -->|"Yes"| loop
    continue -->|"No"| end["End Training"]
    
    subgraph "Forward Pass"
        loadBatch["Load batch"]
        toDevice["Move to device"]
        runModel["Run pSp model"]
        returnLatents["Return y_hat and latents"]
    end
    
    subgraph "Calculate Loss"
        idLoss["ID Loss"]
        l2Loss["L2 Loss"]
        lpipsLoss["LPIPS Loss"]
        wNormLoss["W-Norm Loss"]
        mocoLoss["MoCo Loss"]
        combineLoss["Combine weighted losses"]
    end
```

The training process includes:

1. Setting the model to training mode
2. Iterating through batches until reaching max_steps
3. Processing batches:
   - Zero gradients
   - Forward pass through pSp model
   - Loss calculation
   - Backward pass
   - Optimizer step
4. Periodic logging and visualization
5. Periodic validation and checkpointing

Sources: [training/coach.py:84-126](training/coach.py:84-126)

### Loss Calculation

The loss calculation process combines multiple loss components:

```python
def calc_loss(self, x, y, y_hat, latent):
    loss_dict = {}
    loss = 0.0
    id_logs = None
    
    # Identity loss
    if self.opts.id_lambda > 0:
        loss_id, sim_improvement, id_logs = self.id_loss(y_hat, y, x)
        loss_dict['loss_id'] = float(loss_id)
        loss_dict['id_improve'] = float(sim_improvement)
        loss = loss_id * self.opts.id_lambda
    
    # L2 loss
    if self.opts.l2_lambda > 0:
        loss_l2 = F.mse_loss(y_hat, y)
        loss_dict['loss_l2'] = float(loss_l2)
        loss += loss_l2 * self.opts.l2_lambda
    
    # ... additional losses ...
    
    loss_dict['loss'] = float(loss)
    return loss, loss_dict, id_logs
```

Sources: [training/coach.py:206-242](training/coach.py:206-242)

### Validation Process

The validation method evaluates the model on the test dataset:

1. Sets the model to evaluation mode
2. Processes batches from the test dataloader
3. Computes loss without gradient calculation
4. Logs images and metrics
5. Aggregates and returns loss dictionary
6. Returns the model to training mode

```python
def validate(self):
    self.net.eval()
    agg_loss_dict = []
    for batch_idx, batch in enumerate(self.test_dataloader):
        x, y = batch
        with torch.no_grad():
            x, y = x.to(self.device).float(), y.to(self.device).float()
            y_hat, latent = self.net.forward(x, return_latents=True)
            loss, cur_loss_dict, id_logs = self.calc_loss(x, y, y_hat, latent)
        agg_loss_dict.append(cur_loss_dict)
        # ... logging ...
    loss_dict = train_utils.aggregate_loss_dict(agg_loss_dict)
    self.log_metrics(loss_dict, prefix='test')
    self.print_metrics(loss_dict, prefix='test')
    self.net.train()
    return loss_dict
```

Sources: [training/coach.py:127-158](training/coach.py:127-158)

## Logging and Visualization

The Coach class implements comprehensive logging and visualization:

### Metrics Logging

```python
def log_metrics(self, metrics_dict, prefix):
    for key, value in metrics_dict.items():
        self.logger.add_scalar(f'{prefix}/{key}', value, self.global_step)
    if self.opts.use_wandb:
        self.wb_logger.log(prefix, metrics_dict, self.global_step)
```

Sources: [training/coach.py:244-248](training/coach.py:244-248)

### Image Logging

The Coach visualizes training progress through image logging:

1. Input, target, and output faces are logged
2. Identity metrics visualization if available
3. Images are saved to the log directory
4. Images are logged to WandB if enabled

```python
def parse_and_log_images(self, id_logs, x, y, y_hat, title, subscript=None, display_count=2):
    im_data = []
    for i in range(display_count):
        cur_im_data = {
            'input_face': common.log_input_image(x[i], self.opts),
            'target_face': common.tensor2im(y[i]),
            'output_face': common.tensor2im(y_hat[i]),
        }
        if id_logs is not None:
            for key in id_logs[i]:
                cur_im_data[key] = id_logs[i][key]
        im_data.append(cur_im_data)
    self.log_images(title, im_data=im_data, subscript=subscript)
```

Sources: [training/coach.py:255-267](training/coach.py:255-267)

### WandB Integration

The Coach integrates with Weights & Biases for experiment tracking:

```mermaid
flowchart TD
    subgraph "WandB Integration"
        coach["Coach"]
        wb["WBLogger"]
        metrics["Metrics Logging"]
        images["Image Logging"]
        dataset["Dataset Visualization"]
        bestModel["Best Model Tracking"]
        
        coach -->|"Initialize if enabled"| wb
        coach -->|"Log metrics"| metrics
        coach -->|"Log images"| images
        coach -->|"Log datasets"| dataset
        coach -->|"Log best model"| bestModel
        
        wb -->|"wandb.init"| project["pixel2style2pixel Project"]
        metrics -->|"wandb.log"| run["WandB Run"]
        images -->|"wandb.Table"| run
        dataset -->|"wandb.Image"| run
        bestModel -->|"wandb.run.summary"| run
    end
```

Sources: [training/coach.py:31-33](training/coach.py:31-33), [utils/wandb_utils.py:9-47](utils/wandb_utils.py:9-47)

## Checkpointing

The Coach implements checkpointing to save model state:

```python
def checkpoint_me(self, loss_dict, is_best):
    save_name = 'best_model.pt' if is_best else f'iteration_{self.global_step}.pt'
    save_dict = self.__get_save_dict()
    checkpoint_path = os.path.join(self.checkpoint_dir, save_name)
    torch.save(save_dict, checkpoint_path)
    with open(os.path.join(self.checkpoint_dir, 'timestamp.txt'), 'a') as f:
        if is_best:
            f.write(f'**Best**: Step - {self.global_step}, Loss - {self.best_val_loss} \n{loss_dict}\n')
            if self.opts.use_wandb:
                self.wb_logger.log_best_model()
        else:
            f.write(f'Step - {self.global_step}, \n{loss_dict}\n')
```

The checkpoint includes:
- Model state dictionary
- Training options
- Latent average (if starting from latent average)

Sources: [training/coach.py:160-171](training/coach.py:160-171), [training/coach.py:282-290](training/coach.py:282-290)

## Interaction with the pSp Model

The Coach interacts with the pSp model for:

```mermaid
flowchart LR
    subgraph "Coach-pSp Interaction"
        coach["Coach Class"]
        psp["pSp Model"]
        encoder["Encoder"]
        decoder["StyleGAN Decoder"]
        latent["W+ Latent Space"]
        
        coach -->|"Initialize"| psp
        coach -->|"Forward pass"| psp
        coach -->|"Update params"| psp
        psp -->|"Contains"| encoder
        psp -->|"Contains"| decoder
        encoder -->|"Maps to"| latent
        latent -->|"Input to"| decoder
    end
```

The Coach specifically:
1. Initializes the pSp model with provided options
2. Estimates the latent average if not available
3. Performs forward passes for training and validation
4. Updates model parameters through the optimizer
5. Saves model state during checkpointing

Sources: [training/coach.py:35-40](training/coach.py:35-40), [training/coach.py:84-126](training/coach.py:84-126)

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [criteria/lpips/utils.py](criteria/lpips/utils.py)
- [criteria/moco_loss.py](criteria/moco_loss.py)
- [training/coach.py](training/coach.py)

</details>



This document provides a detailed explanation of the various loss functions used in the training of the Pixel2Style2Pixel (pSp) model. Loss functions play a crucial role in guiding the training process by quantifying how well the model is performing and providing gradients for optimization. For information about the overall training system, see [Training System](#2).

## Overview

The pSp model utilizes a combination of loss functions, each designed to enforce different aspects of the generated images. These loss functions are weighted by lambda parameters that control their relative importance in the total loss calculation.

```mermaid
flowchart TD
    subgraph "Loss Functions in pSp"
        Input["Input Image"] --> Encoder["pSp Encoder"]
        Target["Target Image"] --> LossCalc["Loss Calculation"]
        
        Encoder --> Latent["W+ Latent Space"]
        Latent --> Generator["StyleGAN Generator"]
        Generator --> Output["Output Image"]
        
        Output --> LossCalc
        Target --> LossCalc
        Input --> LossCalc
        Latent --> WNormLoss["W-Norm Loss"]
        
        LossCalc --> L2Loss["L2 Loss"]
        LossCalc --> LPIPSLoss["LPIPS Loss"]
        LossCalc --> IDLoss["ID Loss"]
        LossCalc --> MoCoLoss["MoCo Loss"]
        
        WNormLoss --> TotalLoss["Total Loss"]
        L2Loss --> TotalLoss
        LPIPSLoss --> TotalLoss
        IDLoss --> TotalLoss
        MoCoLoss --> TotalLoss
    end
```

Sources: [training/coach.py:206-242]()

## Loss Function Components

The pSp model combines multiple loss functions, each serving a specific purpose in guiding the training process:

### 1. L2 Loss (MSE Loss)

The L2 loss calculates the pixel-wise mean squared error between the generated and target images.

- **Purpose**: Ensures pixel-level similarity between output and target
- **Implementation**: Standard PyTorch MSE loss function
- **Options**:
  - Full image L2 loss
  - Cropped region L2 loss (focused on facial features)

```python
# L2 Loss calculation
if self.opts.l2_lambda > 0:
    loss_l2 = F.mse_loss(y_hat, y)
    loss_dict['loss_l2'] = float(loss_l2)
    loss += loss_l2 * self.opts.l2_lambda
```

Sources: [training/coach.py:215-218]()

### 2. LPIPS Loss

The LPIPS (Learned Perceptual Image Patch Similarity) loss calculates perceptual similarity between images using deep features.

- **Purpose**: Captures perceptual differences that may not be evident in pixel-space
- **Implementation**: Uses AlexNet as the backbone network
- **Options**:
  - Full image LPIPS loss
  - Cropped region LPIPS loss

```python
# LPIPS Loss calculation
if self.opts.lpips_lambda > 0:
    loss_lpips = self.lpips_loss(y_hat, y)
    loss_dict['loss_lpips'] = float(loss_lpips)
    loss += loss_lpips * self.opts.lpips_lambda
```

Sources: [training/coach.py:219-222](), [criteria/lpips/utils.py:6-8]()

### 3. ID Loss

The ID Loss measures identity preservation by comparing facial identity features.

- **Purpose**: Ensures the identity of the person in the output image matches the target
- **Implementation**: Uses a pre-trained facial recognition network
- **Note**: Cannot be used simultaneously with MoCo loss

```python
# ID Loss calculation
if self.opts.id_lambda > 0:
    loss_id, sim_improvement, id_logs = self.id_loss(y_hat, y, x)
    loss_dict['loss_id'] = float(loss_id)
    loss_dict['id_improve'] = float(sim_improvement)
    loss = loss_id * self.opts.id_lambda
```

Sources: [training/coach.py:210-214]()

### 4. W-Norm Loss

The W-Norm loss penalizes deviation from the average latent vector in StyleGAN's W space.

- **Purpose**: Encourages the generated latent codes to stay close to the distribution center
- **Implementation**: Computes the L2 distance between the predicted latent code and the average latent code

```python
# W-Norm Loss calculation
if self.opts.w_norm_lambda > 0:
    loss_w_norm = self.w_norm_loss(latent, self.net.latent_avg)
    loss_dict['loss_w_norm'] = float(loss_w_norm)
    loss += loss_w_norm * self.opts.w_norm_lambda
```

Sources: [training/coach.py:231-234]()

### 5. MoCo Loss

The MoCo (Momentum Contrast) loss is a contrastive loss based on features extracted from a MoCo-trained ResNet-50 network.

- **Purpose**: Similar to ID loss, ensures semantic similarity between output and target
- **Implementation**: Uses a pre-trained ResNet-50 model from MoCo
- **Note**: Cannot be used simultaneously with ID loss

```python
# MoCo Loss calculation
if self.opts.moco_lambda > 0:
    loss_moco, sim_improvement, id_logs = self.moco_loss(y_hat, y, x)
    loss_dict['loss_moco'] = float(loss_moco)
    loss_dict['id_improve'] = float(sim_improvement)
    loss += loss_moco * self.opts.moco_lambda
```

Sources: [training/coach.py:235-239](), [criteria/moco_loss.py:7-69]()

## Loss Calculation Process

The loss calculation process combines all the individual loss components weighted by their respective lambda values. This process takes place in the `calc_loss` method of the `Coach` class.

```mermaid
sequenceDiagram
    participant Coach as "Coach"
    participant Training as "Training Loop"
    participant LossCalc as "calc_loss Method"
    participant ID as "ID Loss"
    participant L2 as "L2 Loss"
    participant LPIPS as "LPIPS Loss"
    participant WNorm as "W-Norm Loss"
    participant MoCo as "MoCo Loss"
    
    Coach->>LossCalc: Initialize loss components
    Training->>LossCalc: Forward pass results (x, y, y_hat, latent)
    
    alt id_lambda > 0
        LossCalc->>ID: Calculate ID loss
        ID->>LossCalc: Return loss_id, sim_improvement, id_logs
    end
    
    alt l2_lambda > 0
        LossCalc->>L2: Calculate L2 loss
        L2->>LossCalc: Return loss_l2
    end
    
    alt lpips_lambda > 0
        LossCalc->>LPIPS: Calculate LPIPS loss
        LPIPS->>LossCalc: Return loss_lpips
    end
    
    alt w_norm_lambda > 0
        LossCalc->>WNorm: Calculate W-Norm loss
        WNorm->>LossCalc: Return loss_w_norm
    end
    
    alt moco_lambda > 0
        LossCalc->>MoCo: Calculate MoCo loss
        MoCo->>LossCalc: Return loss_moco, sim_improvement, id_logs
    end
    
    LossCalc->>Training: Return combined loss, loss_dict, id_logs
```

Sources: [training/coach.py:206-242]()

## Loss Configuration

The loss functions are configured through lambda parameters in the training options. These parameters control the weight of each loss component in the total loss calculation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `id_lambda` | Weight for ID loss | Varies by application |
| `l2_lambda` | Weight for L2 loss on full image | Varies by application |
| `lpips_lambda` | Weight for LPIPS loss on full image | Varies by application |
| `l2_lambda_crop` | Weight for L2 loss on cropped region | Varies by application |
| `lpips_lambda_crop` | Weight for LPIPS loss on cropped region | Varies by application |
| `w_norm_lambda` | Weight for W-Norm loss | Varies by application |
| `moco_lambda` | Weight for MoCo loss | Varies by application |

**Important Note**: The implementation enforces that either `id_lambda` or `moco_lambda` can be greater than 0, but not both simultaneously, as they serve similar purposes:

```python
# Check for invalid configuration
if self.opts.id_lambda > 0 and self.opts.moco_lambda > 0:
    raise ValueError('Both ID and MoCo loss have lambdas > 0! Please select only one to have non-zero lambda!')
```

Sources: [training/coach.py:43-44]()

## MoCo Loss Implementation Details

The MoCo loss deserves special attention due to its complexity. It uses a pre-trained ResNet-50 model to extract features for contrastive learning.

```mermaid
flowchart TD
    subgraph "MoCo Loss"
        X["Input Image (x)"] --> Feats["Feature Extraction"]
        Y["Target Image (y)"] --> Feats
        YHat["Generated Image (y_hat)"] --> Feats
        
        Feats --> XFeats["x_feats"]
        Feats --> YFeats["y_feats"]
        Feats --> YHatFeats["y_hat_feats"]
        
        XFeats --> Sim1["Input-Output Similarity"]
        YHatFeats --> Sim1
        
        YFeats --> Sim2["Target-Output Similarity"]
        YHatFeats --> Sim2
        
        XFeats --> Sim3["Input-Target Similarity"]
        YFeats --> Sim3
        
        Sim1 --> SimDiff["Similarity Improvement"]
        Sim3 --> SimDiff
        
        Sim2 --> Loss["MoCo Loss = 1 - Target-Output Similarity"]
    end
```

Key components of the MoCo loss:

1. **Feature Extraction**: All images (input, target, and output) are resized to 224×224 and passed through a pre-trained ResNet-50 model to extract 2048-dimensional feature vectors.

2. **Similarity Calculation**: The similarity between feature vectors is calculated using the dot product.

3. **Loss Calculation**: The loss is defined as 1 minus the similarity between the output and target features.

4. **Similarity Improvement**: The improvement in similarity is tracked by comparing the similarity between output and target with the similarity between input and target.

Sources: [criteria/moco_loss.py:40-69]()

## Integration with Training System

The loss functions are integrated into the training loop via the `Coach` class. During each training iteration:

1. The model performs a forward pass to generate output images and latent codes
2. The `calc_loss` method computes the combined loss
3. Backpropagation is performed based on the combined loss
4. The optimizer updates the model parameters

The same loss calculation is used during validation to evaluate model performance on the test dataset.

Sources: [training/coach.py:84-158]()

## Conclusion

The combination of these loss functions allows the pSp model to generate high-quality images that preserve both pixel-level details and perceptual/semantic characteristics of the target images. The flexible weighting system through lambda parameters enables task-specific tuning of the loss function balance.

For information about the overall training system configuration, see [Training Configuration](#2.3).

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data_configs.py](configs/data_configs.py)
- [configs/paths_config.py](configs/paths_config.py)
- [configs/transforms_config.py](configs/transforms_config.py)
- [options/train_options.py](options/train_options.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the training configuration system in the Pixel2Style2Pixel (pSp) framework. It covers all available configuration options for controlling model training, including dataset selection, model architecture parameters, optimization settings, loss function weights, and logging preferences. For information about the actual training process and implementation, see [Coach Class](#2.1). For details on the specific loss functions used, see [Loss Functions](#2.2).

## Overview

The pSp framework uses a flexible configuration system that allows researchers to customize various aspects of the training process through command-line arguments. The configuration options are organized into a hierarchical structure that includes:

1. Training options (general parameters)
2. Dataset configuration
3. Image transformation settings
4. Model paths and checkpoints

```mermaid
flowchart TD
    subgraph "Training Configuration System"
        TO["TrainOptions Class"] --> CLA["Command-line Arguments"]
        CLA --> |parsed by| TO
        TO --> |creates| TO_OBJ["opts Object"]
        
        TO_OBJ --> DataConfig["Dataset Configuration"]
        TO_OBJ --> ModelConfig["Model Configuration"]
        TO_OBJ --> OptimConfig["Optimization Configuration"]
        TO_OBJ --> LossConfig["Loss Configuration"]
        TO_OBJ --> LogConfig["Logging Configuration"]
        
        DataConfig --> DC["DATASETS Dictionary"]
        DC --> Transforms["TransformsConfig Classes"]
        
        ModelConfig --> Paths["Model Paths"]
        
        TO_OBJ --> |passed to| Coach["Coach Class"]
    end
```

Sources: [options/train_options.py:5-55](), [configs/data_configs.py:5-41](), [configs/transforms_config.py:6-14]()

## Command-line Arguments

The training configuration is primarily controlled through the `TrainOptions` class in [options/train_options.py](), which defines the available command-line arguments for training a pSp model.

### General Options

| Option | Default | Description |
|--------|---------|-------------|
| `--exp_dir` | None | Path to experiment output directory |
| `--dataset_type` | `ffhq_encode` | Type of dataset/experiment to run |
| `--max_steps` | 500000 | Maximum number of training steps |

Sources: [options/train_options.py:12-13](), [options/train_options.py:41]()

### Model Architecture Options

| Option | Default | Description |
|--------|---------|-------------|
| `--encoder_type` | `GradualStyleEncoder` | Encoder architecture to use |
| `--input_nc` | 3 | Number of input image channels |
| `--label_nc` | 0 | Number of input label channels (for segmentation) |
| `--output_size` | 1024 | Output size of generator |
| `--start_from_latent_avg` | False | Add average latent vector when generating codes |
| `--learn_in_w` | False | Learn in W space instead of W+ space |

Sources: [options/train_options.py:14-17](), [options/train_options.py:27-28]()

### Dataloader Options

| Option | Default | Description |
|--------|---------|-------------|
| `--batch_size` | 4 | Batch size for training |
| `--test_batch_size` | 2 | Batch size for testing and inference |
| `--workers` | 4 | Number of training dataloader workers |
| `--test_workers` | 2 | Number of test/inference dataloader workers |

Sources: [options/train_options.py:19-22]()

### Optimization Options

| Option | Default | Description |
|--------|---------|-------------|
| `--learning_rate` | 0.0001 | Optimizer learning rate |
| `--optim_name` | `ranger` | Optimizer to use |
| `--train_decoder` | False | Whether to train the decoder model |

Sources: [options/train_options.py:24-26]()

### Loss Function Weights

| Option | Default | Description |
|--------|---------|-------------|
| `--lpips_lambda` | 0.8 | LPIPS loss multiplier factor |
| `--id_lambda` | 0 | ID loss multiplier factor |
| `--l2_lambda` | 1.0 | L2 loss multiplier factor |
| `--w_norm_lambda` | 0 | W-norm loss multiplier factor |
| `--lpips_lambda_crop` | 0 | LPIPS loss multiplier for inner image region |
| `--l2_lambda_crop` | 0 | L2 loss multiplier for inner image region |
| `--moco_lambda` | 0 | MoCo-based feature similarity loss multiplier |

Sources: [options/train_options.py:30-36]()

### Paths and Checkpoints

| Option | Default | Description |
|--------|---------|-------------|
| `--stylegan_weights` | Path to FFHQ StyleGAN | Path to pre-trained StyleGAN model weights |
| `--checkpoint_path` | None | Path to pre-trained pSp model checkpoint for resuming training |

Sources: [options/train_options.py:38-39]()

### Logging and Checkpoint Options

| Option | Default | Description |
|--------|---------|-------------|
| `--image_interval` | 100 | Interval for logging train images |
| `--board_interval` | 50 | Interval for logging metrics to tensorboard |
| `--val_interval` | 1000 | Validation interval |
| `--save_interval` | None | Model checkpoint interval |
| `--use_wandb` | False | Whether to use Weights & Biases for experiment tracking |

Sources: [options/train_options.py:42-48]()

### Task-Specific Options

| Option | Default | Description |
|--------|---------|-------------|
| `--resize_factors` | None | For super-resolution: comma-separated resize factors for inference |

Sources: [options/train_options.py:51]()

## Dataset Configuration System

The dataset configuration system defines which datasets to use for different types of experiments and how to transform the images for training and testing.

```mermaid
flowchart TD
    subgraph "Dataset Configuration Flow"
        opts["opts Object"] -->|dataset_type| DATASETS["DATASETS Dictionary"]
        DATASETS -->|transforms| TC["TransformsConfig"]
        TC -->|instantiates| TCI["TransformConfig Instance"]
        TCI -->|get_transforms| TD["transforms_dict"]
        
        opts -->|applied to| DL["DataLoader"]
        TD -->|applied to| DL
        DATASETS -->|source/target paths| DL
    end
```

Sources: [configs/data_configs.py:5-41](), [configs/transforms_config.py:6-154]()

### Available Dataset Types

The `dataset_type` parameter selects a specific dataset configuration from the `DATASETS` dictionary in [configs/data_configs.py](). The following dataset types are available:

| Dataset Type | Description | Transform Type |
|--------------|-------------|----------------|
| `ffhq_encode` | Standard face encoding using FFHQ dataset | `EncodeTransforms` |
| `ffhq_frontalize` | Face frontalization using FFHQ dataset | `FrontalizationTransforms` |
| `celebs_sketch_to_face` | Converting sketches to faces using CelebA | `SketchToImageTransforms` |
| `celebs_seg_to_face` | Converting segmentation maps to faces | `SegToImageTransforms` |
| `celebs_super_resolution` | Super-resolution of face images | `SuperResTransforms` |

Sources: [configs/data_configs.py:5-41]()

### Image Transformations

Each dataset type has an associated transform configuration class that defines the image transformations applied during training and testing. All transform classes inherit from the base `TransformsConfig` class.

```mermaid
classDiagram
    TransformsConfig <|-- EncodeTransforms
    TransformsConfig <|-- FrontalizationTransforms
    TransformsConfig <|-- SketchToImageTransforms
    TransformsConfig <|-- SegToImageTransforms
    TransformsConfig <|-- SuperResTransforms
    
    class TransformsConfig {
        +__init__(opts)
        +get_transforms()
    }
    
    class EncodeTransforms {
        +get_transforms()
    }
    
    class FrontalizationTransforms {
        +get_transforms()
    }
    
    class SketchToImageTransforms {
        +get_transforms()
    }
    
    class SegToImageTransforms {
        +get_transforms()
    }
    
    class SuperResTransforms {
        +get_transforms()
    }
```

Sources: [configs/transforms_config.py:6-154]()

Each transform configuration class provides four types of transforms:

1. `transform_gt_train`: Applied to ground truth images during training
2. `transform_source`: Applied to source images during training
3. `transform_test`: Applied to images during testing
4. `transform_inference`: Applied during inference

For example, `EncodeTransforms` includes:

```python
transforms_dict = {
    'transform_gt_train': transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.RandomHorizontalFlip(0.5),
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])]),
    'transform_source': None,
    'transform_test': transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])]),
    'transform_inference': transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor(),
        transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])])
}
```

Sources: [configs/transforms_config.py:16-38]()

## Model Paths Configuration

The `paths_config.py` file contains paths to datasets and pre-trained models used during training:

```python
dataset_paths = {
    'celeba_train': '',
    'celeba_test': '',
    'celeba_train_sketch': '',
    'celeba_test_sketch': '',
    'celeba_train_segmentation': '',
    'celeba_test_segmentation': '',
    'ffhq': '',
}

model_paths = {
    'stylegan_ffhq': 'pretrained_models/stylegan2-ffhq-config-f.pt',
    'ir_se50': 'pretrained_models/model_ir_se50.pth',
    'circular_face': 'pretrained_models/CurricularFace_Backbone.pth',
    'mtcnn_pnet': 'pretrained_models/mtcnn/pnet.npy',
    'mtcnn_rnet': 'pretrained_models/mtcnn/rnet.npy',
    'mtcnn_onet': 'pretrained_models/mtcnn/onet.npy',
    'shape_predictor': 'shape_predictor_68_face_landmarks.dat',
    'moco': 'pretrained_models/moco_v2_800ep_pretrain.pth.tar'
}
```

These paths should be updated with the appropriate locations on your system before training.

Sources: [configs/paths_config.py:1-20]()

## Training Configuration Flow

The following diagram illustrates how the training configuration flows through the system from command-line arguments to the actual training process:

```mermaid
sequenceDiagram
    participant User
    participant TrainOptions
    participant Coach
    participant Dataset
    participant Model
    
    User->>TrainOptions: Pass command-line arguments
    TrainOptions->>TrainOptions: Parse arguments
    TrainOptions->>Coach: Create Coach with opts
    Coach->>Dataset: Configure datasets based on dataset_type
    Coach->>Model: Configure model architecture
    Coach->>Coach: Set up optimization parameters
    Coach->>Coach: Configure loss functions with weights
    Coach->>Coach: Set up logging intervals
    Coach->>Coach: Begin training loop
```

Sources: [options/train_options.py:5-55]()

## Example Usage

Here's an example of how to start training with a specific configuration:

```bash
python scripts/train.py \
  --exp_dir=experiments/ffhq_encode \
  --dataset_type=ffhq_encode \
  --encoder_type=GradualStyleEncoder \
  --output_size=1024 \
  --batch_size=8 \
  --learning_rate=0.0001 \
  --lpips_lambda=0.8 \
  --id_lambda=0.1 \
  --l2_lambda=1.0 \
  --max_steps=100000 \
  --image_interval=200 \
  --save_interval=5000 \
  --use_wandb
```

This example configures training for an FFHQ encoding experiment with the `GradualStyleEncoder`, a batch size of 8, and specific loss weights. It also enables Weights & Biases logging.

Sources: [options/train_options.py:11-52]()

## Configuration Interdependencies

Some configuration options affect others or are only relevant in certain contexts:

```mermaid
flowchart TD
    subgraph "Configuration Interdependencies"
        dataset_type -->|Determines| transforms_type["Transform Type"]
        transforms_type -->|Provides| image_transforms["Image Transformations"]
        
        encoder_type -->|Affects| learn_in_w
        learn_in_w -->|Determines| latent_space["W or W+ Latent Space"]
        
        dataset_type -->|May require| label_nc
        dataset_type -->|If super-resolution| resize_factors
        
        id_lambda -->|If > 0| requires["Requires Identity Model"]
        moco_lambda -->|If > 0| requires_moco["Requires MoCo Model"]
    end
```

Sources: [options/train_options.py:11-52](), [configs/transforms_config.py:6-154]()

## Default Configuration Values

The default configuration in `TrainOptions` is optimized for face encoding using the FFHQ dataset. Different applications may require adjusting various parameters:

- For **face frontalization**: Use `dataset_type=ffhq_frontalize`
- For **sketch to face**: Use `dataset_type=celebs_sketch_to_face`
- For **segmentation to face**: Use `dataset_type=celebs_seg_to_face` and set appropriate `label_nc`
- For **super-resolution**: Use `dataset_type=celebs_super_resolution` and configure `resize_factors`

Sources: [options/train_options.py:11-52](), [configs/data_configs.py:5-41]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/inference.py](scripts/inference.py)

</details>



## Purpose and Scope

The Inference System in the Pixel2Style2Pixel (pSp) framework provides mechanisms for applying trained pSp models to perform various image-to-image translation tasks. This document details the components, workflows, and usage patterns of the inference system, enabling users to leverage trained models for tasks such as StyleGAN inversion, face frontalization, sketch-to-face conversion, segmentation-to-face conversion, super-resolution, and toonification.

For information about training pSp models, see [Training System](#2).

## Core Components

```mermaid
graph TD
    subgraph "Inference System Components"
        CLI["Command-line Inference
        (inference.py)"]
        SM["Style Mixing
        (style_mixing.py)"]
        INB["Inference Notebook
        (inference_playground.ipynb)"]
        PRED["Predictor API
        (predictor.py)"]
        
        pSp["pSp Model"]
        FA["Face Alignment"]
        
        CLI --> pSp
        SM --> pSp
        INB --> pSp
        PRED --> pSp
        
        FA --> CLI
        FA --> INB
    end
    
    subgraph "Data Flow"
        Input["Input Images"]
        Output["Output Images"]
        
        Input --> FA
        Input --> CLI
        Input --> SM
        Input --> INB
        Input --> PRED
        
        CLI --> Output
        SM --> Output
        INB --> Output
        PRED --> Output
    end
```

Sources: [README.md:325-349](), [README.md:352-376]()

The Inference System consists of four main components for using trained pSp models:

1. **Command-line Inference** - Implemented in `inference.py`, this script provides a straightforward way to process batches of images using a trained model.
2. **Style Mixing** - Implemented in `style_mixing.py`, this component enables multi-modal synthesis by injecting random style vectors into specific layers.
3. **Inference Notebook** - An interactive Jupyter notebook that allows for exploratory inference.
4. **Predictor API** - A programmatic interface for incorporating pSp inference into other applications.

## Inference Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as "inference.py"
    participant Model as "pSp Model"
    participant Dataset as "InferenceDataset"
    participant Storage as "File System"
    
    User->>Script: Run with options (checkpoint_path, data_path, etc.)
    Script->>Storage: Load checkpoint
    Script->>Model: Initialize pSp with options
    Script->>Dataset: Create dataset from input directory
    
    loop For each batch of images
        Script->>Dataset: Get input batch
        Script->>Model: run_on_batch(input_batch)
        Model-->>Script: Return result_batch
        
        loop For each image in batch
            Script->>Storage: Save result image
            opt If couple_outputs is True
                Script->>Storage: Save side-by-side comparison
            end
        end
    end
    
    Script->>Storage: Save runtime statistics
```

Sources: [scripts/inference.py:22-109]()

### Loading the Model

The inference system loads a trained pSp model from a checkpoint file and initializes it with options from both the checkpoint and user-provided test options. This ensures that the model is configured correctly for the specific task:

```python
# Load checkpoint and update options
ckpt = torch.load(test_opts.checkpoint_path, map_location='cpu')
opts = ckpt['opts']
opts.update(vars(test_opts))
# Initialize model
net = pSp(opts)
net.eval()
net.cuda()
```

Sources: [scripts/inference.py:39-51]()

### Processing Input Images

The system supports various input types through the `InferenceDataset` class, which applies appropriate transformations based on the dataset type:

```python
# Create dataset and dataloader
dataset_args = data_configs.DATASETS[opts.dataset_type]
transforms_dict = dataset_args['transforms'](opts).get_transforms()
dataset = InferenceDataset(root=opts.data_path,
                           transform=transforms_dict['transform_inference'],
                           opts=opts)
dataloader = DataLoader(dataset,
                        batch_size=opts.test_batch_size,
                        shuffle=False,
                        num_workers=int(opts.test_workers),
                        drop_last=True)
```

Sources: [scripts/inference.py:53-63]()

### Generating Outputs

The core inference functionality is implemented in the `run_on_batch` function, which handles the forward pass through the model:

```mermaid
flowchart TD
    subgraph "run_on_batch function"
        Input["Input Batch"] --> CheckMask["Check for Latent Mask"]
        
        CheckMask -->|"No Mask"| StandardInference["Standard Inference:
        net(inputs, randomize_noise=False)"]
        
        CheckMask -->|"Has Mask"| StyleMixing["Style Mixing Process"]
        
        StyleMixing --> GenerateLatent["Generate Random Latent Vector"]
        GenerateLatent --> InjectLatent["Inject Latent into Specified Layers"]
        InjectLatent --> MixedOutput["Output with Mixed Styles"]
        
        StandardInference --> Output["Result Batch"]
        MixedOutput --> Output
    end
```

Sources: [scripts/inference.py:112-132]()

When no latent mask is provided, the function performs standard inference. When a latent mask is specified, it performs style mixing by:
1. Generating a random latent vector
2. Injecting this vector into specific layers of the StyleGAN generator (specified by the latent mask)
3. Controlling the mixing strength with the alpha parameter

## Style Mixing for Multi-Modal Synthesis

Style mixing enables generating multiple outputs from a single input image by injecting random style vectors into specific layers of the StyleGAN generator:

```mermaid
graph TD
    subgraph "Style Mixing Process"
        Input["Input Image"] --> Encoder["pSp Encoder"]
        Encoder --> LatentW["W+ Latent Space"]
        
        RandomLatent["Random Latent
        Vectors"] --> Injection["Latent Injection"]
        
        LatentW --> Injection
        LatentMask["Latent Mask
        e.g. 8,9,10,...,17"] --> Injection
        MixAlpha["Mix Alpha
        (Mixing Strength)"] --> Injection
        
        Injection --> StyleGAN["StyleGAN Generator"]
        StyleGAN --> OutputVariants["Multiple Output
        Variants"]
    end
```

Sources: [README.md:352-376]()

The style mixing functionality is controlled by several parameters:
- `latent_mask`: Specifies which StyleGAN layers to inject the random latent code into (e.g., `8,9,10,11,12,13,14,15,16,17` for fine details)
- `mix_alpha`: Controls the mixing strength between the input latent and the randomly drawn latent
- `n_outputs_to_generate`: Determines how many variants to generate for each input image

Style mixing is particularly useful for conditional image synthesis tasks (sketch-to-face, segmentation-to-face) and super-resolution, where multiple plausible outputs might exist for a single input.

## Command-line Interface

The inference system provides a command-line interface through `scripts/inference.py` with the following key options:

| Option | Description |
|--------|-------------|
| `--exp_dir` | Directory to save experiment results |
| `--checkpoint_path` | Path to model checkpoint |
| `--data_path` | Path to the test data |
| `--test_batch_size` | Batch size for testing |
| `--test_workers` | Number of test workers |
| `--couple_outputs` | Whether to save a side-by-side comparison of input and output |
| `--resize_outputs` | Whether to resize outputs to 256x256 (default is 1024x1024) |
| `--resize_factors` | Comma-separated downsampling factors for super-resolution |
| `--latent_mask` | Comma-separated list of latent indices to manipulate |
| `--mix_alpha` | Alpha value for latent mixing (default=None) |
| `--n_images` | Maximum number of images to process |

Sources: [scripts/inference.py:1-136](), [README.md:325-349]()

## Applications and Use Cases

The inference system supports various image-to-image translation applications:

### StyleGAN Inversion

Maps real images to the StyleGAN latent space, enabling high-quality reconstruction.

### Face Frontalization

Generates front-facing faces from profile or angled face images.

### Conditional Image Synthesis

Transforms sketch images or segmentation maps into photorealistic face images.

### Super Resolution

Upscales low-resolution images to higher resolutions with realistic details.

### Toonification

Converts real face images into toonified versions using a specialized StyleGAN generator.

Sources: [README.md:76-103](), [README.md:411-419]()

## Inference Outputs

The system saves outputs in two directories:
1. `inference_results`: Contains only the output images
2. `inference_coupled`: Contains side-by-side comparisons of input and output (when `--couple_outputs` is used)

For super-resolution tasks, the coupled output includes the original high-resolution image, the downsampled input, and the generated output.

Sources: [scripts/inference.py:82-101]()

## Runtime Performance

The system measures and reports inference runtime statistics, saving them to a `stats.txt` file in the experiment directory:

```
Runtime {mean}+-{std}
```

where `mean` and `std` are the mean and standard deviation of processing time per batch.

Sources: [scripts/inference.py:104-109]()

---

# Page: Command-line Inference

# Command-line Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/test_options.py](options/test_options.py)
- [scripts/inference.py](scripts/inference.py)

</details>



This document details how to use the command-line inference script in the pixel2style2pixel (pSp) framework. The command-line interface provides a straightforward way to run inference on images using trained pSp models. For interactive inference using notebooks, see [Inference Notebook](#3.3). For programmatic API access, see [Prediction API](#3.4).

## Overview

The command-line inference system allows you to:
- Process multiple images from a directory
- Apply various transformations based on the model type (inversion, frontalization, sketch-to-face, etc.)
- Control output formatting and processing options
- Perform style mixing with random latent vectors

```mermaid
graph TD
    subgraph "Command-line Inference Flow"
        CLI["Command Line Arguments"] --> TestOptions["TestOptions Parser"]
        TestOptions --> Inference["inference.py"]
        Inference --> LoadModel["Load pSp Model"]
        LoadModel --> CreateDataset["Create Inference Dataset"]
        CreateDataset --> ProcessBatches["Process Image Batches"]
        ProcessBatches --> SaveResults["Save Results"]
    end
```

Sources: [scripts/inference.py:22-109](), [options/test_options.py:4-33]()

## Basic Usage

### Command Syntax

The basic command to run inference is:

```
python scripts/inference.py --exp_dir=PATH_TO_OUTPUT --checkpoint_path=PATH_TO_MODEL --data_path=PATH_TO_IMAGES
```

### Required Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--exp_dir` | Directory where results will be saved | None (required) |
| `--checkpoint_path` | Path to the trained pSp model checkpoint | None (required) |
| `--data_path` | Directory containing images to process | 'gt_images' |

### Example

```
python scripts/inference.py --exp_dir=results/face_inversion --checkpoint_path=pretrained_models/psp_ffhq_encode.pt --data_path=images/faces
```

Sources: [scripts/inference.py:22-24](), [options/test_options.py:12-14]()

## Inference Process Diagram

The following diagram illustrates how the inference script processes images:

```mermaid
flowchart TD
    subgraph "Inference Process"
        A["Input Images"] --> B["DataLoader"]
        B --> C["Batch Processing"]
        C --> D["pSp Model"]
        D --> E["Forward Pass"]
        
        subgraph "Processing Options"
            F["Standard Processing"]
            G["Style Mixing"]
        end
        
        E --> F
        E --> G
        F --> H["Output Images"]
        G --> H
        H --> I["Save Results"]
    end
```

Sources: [scripts/inference.py:65-102](), [scripts/inference.py:112-132]()

## Input and Output Files

The inference script processes images from the specified `data_path` and saves results in two directories under the experiment directory:

1. `inference_results/` - Contains the output images
2. `inference_coupled/` - Contains side-by-side comparisons of input and output (when using `--couple_outputs`)

For super-resolution tasks, a subdirectory is created with the downsampling factor in the name (e.g., `inference_results/downsampling_4`).

```mermaid
graph TD
    subgraph "File Organization"
        Input["Input Directory\n(--data_path)"] --> Inference["inference.py"]
        Inference --> ExpDir["Experiment Directory\n(--exp_dir)"]
        ExpDir --> Results["inference_results/\n(Output Images)"]
        ExpDir --> Coupled["inference_coupled/\n(Side-by-side Comparisons)"]
        ExpDir --> Stats["stats.txt\n(Performance Statistics)"]
    end
```

Sources: [scripts/inference.py:25-37](), [scripts/inference.py:97-109]()

## Advanced Options

### Output Formatting

| Argument | Description | Default |
|----------|-------------|---------|
| `--couple_outputs` | Save input and output images side-by-side | False |
| `--resize_outputs` | Resize outputs to 256×256 (otherwise keeps original size) | False |
| `--n_images` | Number of images to process (if None, processes all images) | None |

Sources: [options/test_options.py:15-17](), [options/test_options.py:22]()

### Batch Processing

| Argument | Description | Default |
|----------|-------------|---------|
| `--test_batch_size` | Number of images to process simultaneously | 2 |
| `--test_workers` | Number of data loading worker threads | 2 |

Sources: [options/test_options.py:18-19]()

### Style Mixing

Style mixing allows you to inject random style vectors into specific layers of the StyleGAN generator. This creates variations in the output while preserving certain aspects of the input.

| Argument | Description | Default |
|----------|-------------|---------|
| `--latent_mask` | Comma-separated list of latent indices to perform style mixing with | None |
| `--mix_alpha` | Blending factor for style mixing (0-1) | None |

Example of style mixing command:

```
python scripts/inference.py --exp_dir=results/style_mix --checkpoint_path=pretrained_models/psp_ffhq_encode.pt --data_path=images/faces --latent_mask=4,5,6 --mix_alpha=0.3
```

Sources: [scripts/inference.py:113-131](), [options/test_options.py:23-25]()

### Super-Resolution

The pSp framework can be used for super-resolution tasks by specifying a downsampling factor.

| Argument | Description | Default |
|----------|-------------|---------|
| `--resize_factors` | Downsampling factor for super-resolution | None |

When using super-resolution, the coupled output will show the original image, the downsampled input, and the super-resolved output side by side.

Example super-resolution command:

```
python scripts/inference.py --exp_dir=results/super_res --checkpoint_path=pretrained_models/psp_ffhq_superres.pt --data_path=images/faces --resize_factors=4
```

Sources: [scripts/inference.py:25-32](), [scripts/inference.py:87-93](), [options/test_options.py:28-29]()

## Implementation Details

### Code Structure

```mermaid
classDiagram
    class TestOptions{
        +ArgumentParser parser
        +initialize()
        +parse()
    }
    
    class InferenceScript{
        +run()
        +run_on_batch()
    }
    
    class InferenceDataset{
        +root
        +transform
        +opts
    }
    
    class pSp{
        +encoder
        +decoder
        +forward()
    }
    
    TestOptions -- InferenceScript: provides options
    InferenceScript -- InferenceDataset: loads data
    InferenceScript -- pSp: runs model
```

The inference script follows these steps:

1. Parse command-line arguments using `TestOptions`
2. Set up output directories
3. Load the pSp model checkpoint
4. Create an `InferenceDataset` from the specified images
5. Process images in batches
6. Save the results and performance statistics

Sources: [scripts/inference.py:22-109](), [options/test_options.py:4-33]()

### Processing Flow

Each batch of images is processed through the `run_on_batch` function, which handles either standard inference or style mixing depending on the specified options:

- Standard inference: The model directly processes the input images
- Style mixing: The model generates a random latent vector, injects it into specified layers, and then processes the input images

The processing time for each batch is recorded, and statistics are saved to a `stats.txt` file in the experiment directory.

Sources: [scripts/inference.py:70-78](), [scripts/inference.py:112-132](), [scripts/inference.py:104-109]()

## Troubleshooting

Common issues when running inference:

1. **CUDA out of memory errors**: Reduce the `--test_batch_size` value
2. **Model loading failures**: Ensure the checkpoint path is correct and the model architecture matches
3. **Empty results**: Verify that the `--data_path` contains supported image formats

If you encounter issues with specific model types or applications, refer to the [Applications](#1.2) page for guidance on model-specific settings.

---

# Page: Style Mixing

# Style Mixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/super_res_style_mixing.jpg](docs/super_res_style_mixing.jpg)
- [scripts/style_mixing.py](scripts/style_mixing.py)

</details>



## Purpose and Scope

Style Mixing is a functionality within the Pixel2Style2Pixel (pSp) framework that enables the generation of multiple stylistically diverse outputs from a single input image. By leveraging StyleGAN's latent space properties, style mixing preserves the core content of an input image while varying its stylistic elements. This document covers how to use the style mixing functionality, its implementation details, and its relationship to other pSp components.

For basic inference without style manipulation, see [Command-line Inference](#3.1). For interactive experimentation, see [Inference Notebook](#3.3).

Sources: [scripts/style_mixing.py:21-101]()

## Overview of Style Mixing

Style mixing in pSp works by selectively injecting random style vectors into specific portions of the latent space representation of an input image. This creates variations with the same content but different stylistic attributes such as lighting, texture, or colors.

```mermaid
graph TD
    subgraph "Style Mixing Pipeline"
        Input["Input Image"] --> Encoder["pSp Encoder"]
        Encoder --> InputLatent["Input W+ Latent Code"]
        
        RandomVec["Random Vector"] --> StyleEncode["Style Encoding"]
        StyleEncode --> StyleLatent["Style Latent Code"]
        
        InputLatent --> LatentMix["Latent Mixing"]
        StyleLatent --> LatentMix
        LatentMask["Latent Mask"] --> LatentMix
        MixAlpha["Mixing Alpha"] --> LatentMix
        
        LatentMix --> MixedLatent["Mixed Latent Code"]
        MixedLatent --> StyleGAN["StyleGAN Generator"]
        StyleGAN --> Output["Stylized Output Image"]
    end
```

Sources: [scripts/style_mixing.py:59-85]()

## Style Mixing Parameters

The style mixing process is controlled by several key parameters:

| Parameter | Description |
|-----------|-------------|
| `latent_mask` | Comma-separated list of indices specifying which latent dimensions to modify |
| `mix_alpha` | Controls the strength of style injection (0.0-1.0) |
| `n_outputs_to_generate` | Number of different style variations to create |

The latent mask is particularly important as it determines which hierarchical levels of the StyleGAN latent space are affected by the style mixing.

Sources: [scripts/style_mixing.py:59-62](), [scripts/style_mixing.py:71-72]()

## StyleGAN Latent Space Structure

Understanding how the latent mask works requires knowledge of StyleGAN's latent space structure:

```mermaid
graph TD
    subgraph "W+ Latent Space Structure"
        WPlus["W+ Latent Space (18×512)"]
        
        subgraph "Style Levels"
            CoarseStyles["Coarse Styles (0-3)"]
            MidStyles["Middle Styles (4-7)"]
            FineStyles["Fine Styles (8-17)"]
        end
        
        WPlus --> CoarseStyles
        WPlus --> MidStyles
        WPlus --> FineStyles
        
        CoarseStyles --> CoarseFeatures["Pose, Shape, Layout"]
        MidStyles --> MidFeatures["Facial Features, Hair Style"]
        FineStyles --> FineFeatures["Colors, Textures, Details"]
    end
    
    subgraph "Latent Mask Application"
        InputMask["Latent Mask (e.g., '4,5,6,7')"]
        InputMask --> MaskSelection["Select Style Levels"]
        
        OrigStyle["Original Image Latent"]
        RandStyle["Random Style Latent"]
        Alpha["mix_alpha value"]
        
        MaskSelection --> StyleMix["Style Mixing"]
        OrigStyle --> StyleMix
        RandStyle --> StyleMix
        Alpha --> StyleMix
        
        StyleMix --> Result["Final Mixed Latent"]
    end
```

For example, setting `latent_mask="4,5,6,7"` would affect the middle-level styles, potentially changing facial features while preserving overall pose and fine details.

Sources: [scripts/style_mixing.py:59](), [scripts/style_mixing.py:82-84]()

## Implementation Details

### Style Mixing Script Workflow

The style mixing functionality is implemented in `scripts/style_mixing.py`, which follows this general workflow:

1. Load the trained pSp model and configuration
2. Set up the dataset for input images
3. Process each input image:
   - Generate random vectors for style variation
   - Encode each random vector to a latent code
   - Mix the input image's latent code with each style latent using the latent mask and alpha parameter
   - Generate multiple output images with different styles
   - Save a composite image showing all variations

Sources: [scripts/style_mixing.py:21-42](), [scripts/style_mixing.py:63-97]()

### Random Vector Generation and Injection

For each input image, the script generates multiple random vectors to create different style variations:

```mermaid
flowchart TD
    subgraph "Style Variation Generation"
        Input["Input Image"] --> |"Encode"|InputLatent["Input Latent"]
        
        RandVecs["Generate n_outputs_to_generate Random Vectors"]
        --> |"For each vector"|ProcessVec["Process Vector"]
        
        ProcessVec --> ConvertVec["Convert to Tensor"]
        ConvertVec --> EncodeVec["Encode to Latent"]
        EncodeVec --> Inject["Inject into Input Latent using mask & alpha"]
        Inject --> Generate["Generate Image"]
        Generate --> Store["Store Result"]
        
        Store --> Concatenate["Concatenate All Results"]
        Input --> Concatenate
        Concatenate --> SaveImage["Save Composite Image"]
    end
```

The random vectors are 512-dimensional and are processed through the network to obtain latent codes suitable for injection.

Sources: [scripts/style_mixing.py:71-85](), [scripts/style_mixing.py:89-96]()

### Core Style Mixing Operation

The actual style mixing occurs in these key lines:

```python
# Get latent vector from random input
_, latent_to_inject = net(cur_vec, input_code=True, return_latents=True)

# Mix with input image latent using mask and alpha
res = net(input_image.unsqueeze(0).to("cuda").float(),
          latent_mask=latent_mask,
          inject_latent=latent_to_inject,
          alpha=opts.mix_alpha,
          resize=opts.resize_outputs)
```

The `latent_mask` specifies which dimensions to modify, while `alpha` controls the strength of the mixture.

Sources: [scripts/style_mixing.py:76-84]()

## Usage

### Command Line Interface

To use the style mixing functionality, run the `style_mixing.py` script with appropriate parameters:

```
python scripts/style_mixing.py \
    --exp_dir=experiments/my_experiment \
    --checkpoint_path=checkpoints/model.pt \
    --data_path=images/input \
    --test_batch_size=1 \
    --latent_mask="4,5,6,7" \
    --mix_alpha=0.3 \
    --n_outputs_to_generate=5
```

### Output Format

The script generates a composite image for each input, showing the original along with all style variations side by side. These images are saved in the `<exp_dir>/style_mixing` directory.

Sources: [scripts/style_mixing.py:27-31](), [scripts/style_mixing.py:89-96]()

## Integration with the pSp Framework

Style mixing builds on the core pSp architecture, using the trained encoder and StyleGAN generator. The process integrates with the latent space manipulation capabilities of the pSp model.

```mermaid
graph TD
    subgraph "pSp Framework Integration"
        InfSystem["Inference System"]
        StyleMix["Style Mixing"]
        pSpModel["pSp Model"]
        Encoder["Encoder"]
        StyleGAN["StyleGAN Generator"]
        
        InfSystem --> pSpModel
        StyleMix --> pSpModel
        
        pSpModel --> Encoder
        pSpModel --> StyleGAN
        
        Encoder --> WPlus["W+ Latent Space"]
        WPlus --> StyleGAN
        
        StyleMix -- "Manipulates" --> WPlus
    end
```

Style mixing is one of several inference methods in the pSp framework, focused specifically on generating multiple stylistic variations of input images.

Sources: [scripts/style_mixing.py:42-45]()

---

# Page: Inference Notebook

# Inference Notebook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/inference_playground.ipynb](notebooks/inference_playground.ipynb)
- [scripts/align_all_parallel.py](scripts/align_all_parallel.py)

</details>



This document provides a comprehensive guide to using the inference playground notebook in the pixel2style2pixel (pSp) repository. The inference notebook serves as an interactive environment for testing and visualizing results from pre-trained pSp models. For information about command-line inference, see [Command-line Inference](#3.1), and for programmatic inference via the API, see [Prediction API](#3.4).

## Purpose and Overview

The inference notebook (`inference_playground.ipynb`) allows users to:

1. Select from various pSp experiment types
2. Download and use pretrained models
3. Process input images (including face alignment)
4. Run inference with pSp models
5. Visualize and compare results

It provides a user-friendly interface to explore the different capabilities of the pSp framework without needing to work with the command-line interface or write custom code.

Sources: [notebooks/inference_playground.ipynb:3-9]()

## Notebook Workflow

The notebook follows a structured, step-by-step workflow to guide users through the inference process:

```mermaid
flowchart TD
    subgraph "Notebook Workflow"
        A["1. Select Experiment Type"] --> B["2. Download Pretrained Model"]
        B --> C["3. Define Inference Parameters"]
        C --> D["4. Load Pretrained Model"]
        D --> E["5. Visualize Input Image"]
        E --> F["6. Align Image (if applicable)"]
        F --> G["7. Perform Inference"]
        G --> H["8. Visualize Result"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [notebooks/inference_playground.ipynb:92-649]()

## Step 1: Selecting an Experiment Type

The first step is to select which type of experiment you want to perform. The notebook supports several different experiments:

```
experiment_type = 'celebs_seg_to_face' #@param ['ffhq_encode', 'ffhq_frontalize', 'celebs_sketch_to_face', 'celebs_seg_to_face', 'celebs_super_resolution', 'toonify']
```

Each experiment type uses a different pretrained model and may require different preprocessing steps:

| Experiment Type | Description | Input Type |
|-----------------|-------------|------------|
| ffhq_encode | Basic encoding of faces into the StyleGAN latent space | Face image |
| ffhq_frontalize | Converts profile face images to front-facing | Face image |
| celebs_sketch_to_face | Converts face sketches to realistic faces | Sketch image |
| celebs_seg_to_face | Generates faces from segmentation maps | Segmentation mask |
| celebs_super_resolution | Enhances low-resolution face images | Low-res face image |
| toonify | Applies cartoon-like styling to faces | Face image |

Sources: [notebooks/inference_playground.ipynb:92-106]()

## Step 2: Downloading Pretrained Models

The notebook provides functionality to automatically download the appropriate pretrained model for the selected experiment type:

```mermaid
flowchart LR
    subgraph "Model Download Process"
        A["Select Experiment Type"] --> B["Get Model ID & Name"]
        B --> C["Generate Download Command"]
        C --> D["Execute Download Command"]
        D --> E["Verify Model Size"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The models are hosted on Google Drive and are automatically downloaded to the `pretrained_models` directory. The notebook includes verification to ensure the models are downloaded correctly, checking file size to confirm complete downloads.

Sources: [notebooks/inference_playground.ipynb:112-172](), [notebooks/inference_playground.ipynb:260-278]()

## Step 3: Defining Inference Parameters

Each experiment type has specific parameters, including the model path, input image path, and appropriate image transformations:

```python
EXPERIMENT_DATA_ARGS = {
    "ffhq_encode": {
        "model_path": "pretrained_models/psp_ffhq_encode.pt",
        "image_path": "notebooks/images/input_img.jpg",
        "transform": transforms.Compose([
            transforms.Resize((256, 256)),
            transforms.ToTensor(),
            transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])]
        )
    },
    # Other experiment types...
}
```

The parameters include:
- The path to the pretrained model
- The path to the input image
- Specific transformations needed for that experiment type

Sources: [notebooks/inference_playground.ipynb:194-245]()

## Step 4: Loading the Pretrained Model

The notebook loads the pretrained model using PyTorch and initializes the pSp architecture:

```mermaid
flowchart TD
    subgraph "Model Loading Process"
        A["Load Checkpoint"] --> B["Extract Options"]
        B --> C["Update Options"]
        C --> D["Initialize pSp Model"]
        D --> E["Move to GPU"]
        E --> F["Set to Eval Mode"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

This process involves:
1. Loading the checkpoint file
2. Extracting and updating the model options
3. Initializing the pSp model with the options
4. Moving the model to GPU and setting it to evaluation mode

Sources: [notebooks/inference_playground.ipynb:292-398]()

## Step 5: Visualizing the Input

Before processing, the notebook displays the input image to provide a reference for comparison with the output:

```python
original_image = Image.open(image_path)
if opts.label_nc == 0:
    original_image = original_image.convert("RGB")
else:
    original_image = original_image.convert("L")
original_image.resize((256, 256))
```

Sources: [notebooks/inference_playground.ipynb:401-454]()

## Step 6: Image Alignment

For tasks that require face inputs (except for sketch and segmentation tasks), the notebook aligns the face using the `align_face` function:

```mermaid
flowchart TD
    subgraph "Face Alignment Process"
        A["Input Image"] --> B["Face Detection"]
        B --> C["Find Facial Landmarks"]
        C --> D["Calculate Alignment Vectors"]
        D --> E["Choose Oriented Crop Rectangle"]
        E --> F["Transform & Resize"]
        F --> G["Aligned Image"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The alignment process uses dlib to detect facial landmarks and aligns the face based on eye and mouth positions. It ensures that all faces are in a standardized position and orientation for more consistent results.

Sources: [notebooks/inference_playground.ipynb:456-523](), [scripts/align_all_parallel.py:32-138]()

Key steps in the alignment process:
1. Detect the face using dlib's frontal face detector
2. Find the 68 facial landmarks using the shape predictor
3. Calculate auxiliary vectors (eye-to-eye, eye-to-mouth)
4. Choose an oriented crop rectangle
5. Transform the image to align the face

## Step 7: Performing Inference

The inference step takes the prepared input and runs it through the pSp model:

```mermaid
flowchart TD
    subgraph "Inference Process"
        A["Transformed Image"] --> B["run_on_batch Function"]
        
        subgraph "run_on_batch"
            C["Apply Optional Latent Mask"] --> D["Process Image"]
            D --> E["Generate Output"]
        end
        
        B --> F["Result Image"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The `run_on_batch` function handles the inference process, which may include:
- An optional latent mask for conditional image synthesis
- Randomization control for the noise
- Style injection for certain tasks

Latent masks are primarily used for conditional synthesis tasks like sketch-to-face and segmentation-to-face conversion. They control which latent codes from the input are preserved and which are replaced.

Sources: [notebooks/inference_playground.ipynb:555-641]()

## Step 8: Visualizing Results

Finally, the notebook visualizes the input and output images side by side for comparison:

```python
# Visualize input and output
input_vis_image = log_input_image(transformed_image, opts)
output_image = tensor2im(result_image)

# Concatenate images for comparison
res = np.concatenate([np.array(input_vis_image.resize((256, 256))),
                     np.array(output_image.resize((256, 256)))], axis=1)
```

For super-resolution, it shows the original low-res image, the preprocessed input, and the high-res output.

Sources: [notebooks/inference_playground.ipynb:652-691]()

## Available Experiment Types in Detail

Below is a more detailed explanation of each experiment type:

### FFHQ Encode
Encodes face images into the StyleGAN latent space (W+). This is the basic functionality of pSp that maps an input face image to StyleGAN's latent space for perfect reconstruction.

### FFHQ Frontalize
Converts profile or angled face images to front-facing poses while preserving identity. This experiment takes a face at any angle and generates a front-facing version.

### Celebs Sketch to Face
Converts face sketches to realistic face images. This experiment demonstrates the model's ability to generate detailed face images from simple sketch inputs.

### Celebs Segmentation to Face
Generates realistic face images from segmentation maps. This shows how the model can create faces from semantic segmentation inputs where each color represents a different facial feature.

### Celebs Super Resolution
Enhances low-resolution face images to high-resolution. The model takes a low-resolution input and generates a high-quality, detailed output.

### Toonify
Applies a cartoon-like style to face images while preserving identity. This demonstrates the model's ability to perform style transfer.

Sources: [notebooks/inference_playground.ipynb:92-106](), [notebooks/inference_playground.ipynb:194-245]()

## Latent Space Manipulation

The notebook allows for manipulating the latent space through latent masks. This is particularly useful for conditional image synthesis tasks where you want to preserve certain aspects of the input while modifying others:

```python
# Conditionally set latent mask based on experiment type
if experiment_type in ["celebs_sketch_to_face", "celebs_seg_to_face"]:
    latent_mask = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
else:
    latent_mask = None
```

The latent mask specifies which indices in the W+ latent space should be replaced by the model, allowing for controlled image synthesis.

Sources: [notebooks/inference_playground.ipynb:589-613]()

## Technical Implementation Details

The inference notebook relies on several key components from the pSp framework:

1. **pSp Model**: The core model that maps input images to StyleGAN's latent space
2. **Image Transformations**: Pre-processing steps specific to each experiment type
3. **Face Alignment**: Specialized processing for face inputs
4. **Latent Manipulation**: Controls for the latent space encoding
5. **Visualization Utilities**: Tools for displaying inputs and outputs

```mermaid
flowchart TD
    subgraph "Inference Notebook Components"
        A["Input Image"] --> B["Preprocessing"]
        B --> C["pSp Model"]
        C --> D["StyleGAN Generator"]
        D --> E["Output Image"]
        
        subgraph "Preprocessing"
            F["Image Loading"] --> G["Optional Alignment"]
            G --> H["Image Transformations"]
        end
        
        subgraph "pSp Model"
            I["Encoder"] --> J["W+ Latent Space"]
            J --> K["Optional Latent Mask"]
        end
        
        K --> D
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
    style K fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [notebooks/inference_playground.ipynb:66-84](), [notebooks/inference_playground.ipynb:555-586]()

## Usage Tips

1. **Input Image Selection**: For best results, use clear, well-lit images that match the requirement of your experiment type.

2. **Face Alignment**: For face-related tasks, the notebook automatically aligns the face, but starting with a relatively front-facing image is recommended.

3. **Model Verification**: Always check that the model download was successful by verifying the file size. If the file is only a few KB, you might be experiencing a quota exceeded error from Google Drive.

4. **Latent Mask Customization**: For advanced users, you can modify the latent mask to control which aspects of the input are preserved and which are modified.

5. **Performance Considerations**: Inference typically takes less than a second on a GPU, but can be slower on CPU-only systems.

Sources: [notebooks/inference_playground.ipynb:260-278](), [notebooks/inference_playground.ipynb:589-613]()

## Conclusion

The inference notebook provides an accessible interface to the powerful capabilities of the pSp framework. It allows users to easily experiment with different image translation and manipulation tasks without requiring deep technical knowledge of the underlying architecture. By following the step-by-step workflow, users can quickly generate impressive results using the pretrained models provided by the authors.

For more advanced usage, users can refer to the command-line interface ([Command-line Inference](#3.1)) or the programmatic API ([Prediction API](#3.4)).

---

# Page: Prediction API

# Prediction API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cog.yaml](cog.yaml)
- [options/test_options.py](options/test_options.py)
- [predict.py](predict.py)

</details>



The Prediction API provides a programmatic interface for running inference with trained pSp (pixel2style2pixel) models. This page documents the `Predictor` class, which is a wrapper around the pSp model that enables easy inference for various image-to-image translation tasks. For command-line inference options, see [Command-line Inference](#3.1), and for interactive use cases, refer to the [Inference Notebook](#3.3).

## 1. Overview

The `Predictor` class encapsulates the functionality needed to load pre-trained pSp models and run inference on input images. It handles model initialization, image transformations, face alignment, and the inference pipeline.

```mermaid
flowchart TD
    subgraph "Prediction API"
        pred["Predictor Class"]
        setup["setup()"]
        predict["predict()"]
        align["run_alignment()"]
        run["run_on_batch()"]
        
        pred --> setup
        pred --> predict
        predict --> align
        predict --> run
    end
    
    subgraph "External Components"
        models["Pre-trained Models"]
        dlib["dlib Face Predictor"]
        psp["pSp Model"]
        align_face["align_face()"]
    end
    
    subgraph "Input/Output"
        input["Input Image"]
        output["Output Image"]
    end
    
    setup --> models
    setup --> dlib
    predict --> psp
    align --> align_face
    input --> predict
    predict --> output
```

Sources: [predict.py:24-162]()

## 2. Predictor Class Structure

The `Predictor` class is designed to work with the Cog framework, which is used for packaging and deploying machine learning models. It implements two main methods:

1. `setup()`: Initializes the face alignment predictor, loads pre-trained models, and prepares image transformations
2. `predict()`: Runs inference on an input image using the specified model type

Additionally, it contains a helper method:
- `run_alignment()`: Processes face alignment for applicable model types

The class works in conjunction with the `run_on_batch()` function which handles the actual inference.

Sources: [predict.py:24-162](), [cog.yaml:24]()

## 3. Supported Models

The `Predictor` supports four pre-trained pSp models, each designed for a specific image-to-image translation task:

| Model Type | Description | Requires Face Alignment | Uses Latent Mask |
|------------|-------------|-------------------------|------------------|
| `ffhq_frontalize` | Frontalization of face images | Yes | No |
| `celebs_sketch_to_face` | Converting sketches to photorealistic faces | No | Yes (layers 8-17) |
| `celebs_super_resolution` | Super-resolution of low-resolution images | Yes | No |
| `toonify` | Stylization of faces with cartoon-like features | Yes | No |

Each model has its own pre-trained weights file and specific image transformation pipeline.

Sources: [predict.py:27-32](), [predict.py:106-117]()

## 4. Setup Process

### 4.1. Model Loading

During initialization, the `Predictor` loads all supported pre-trained models:

```mermaid
flowchart TD
    setup["setup()"]
    
    subgraph "Load Face Predictor"
        dlib["Load dlib shape predictor"]
    end
    
    subgraph "Define Model Paths"
        ffhq["ffhq_frontalize path"]
        sketch["celebs_sketch_to_face path"]
        super_res["celebs_super_resolution path"]
        toonify["toonify path"]
    end
    
    subgraph "Load Models"
        load["Load models with torch.load()"]
        extract["Extract model opts"]
        update["Update opts with paths"]
    end
    
    subgraph "Setup Transformations"
        face_transforms["Setup transforms for face models"]
        sketch_transforms["Setup transforms for sketch model"]
        super_res_transforms["Setup transforms for super-resolution"]
    end
    
    setup --> dlib
    setup --> ffhq & sketch & super_res & toonify
    ffhq & sketch & super_res & toonify --> load
    load --> extract
    extract --> update
    update --> face_transforms & sketch_transforms & super_res_transforms
```

The setup process consists of:
1. Loading the dlib face shape predictor for face alignment
2. Defining paths to pre-trained model weights
3. Loading each model's weights and configuration options
4. Setting up appropriate image transformations for each model type

Sources: [predict.py:25-72]()

### 4.2. Image Transformations

Each model type requires specific image transformations:

- **Face Models** (`ffhq_frontalize`, `toonify`):
  ```python
  transforms.Compose([
      transforms.Resize((256, 256)),
      transforms.ToTensor(),
      transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
  ])
  ```

- **Sketch to Face**:
  ```python
  transforms.Compose([
      transforms.Resize((256, 256)), 
      transforms.ToTensor()
  ])
  ```

- **Super Resolution**:
  ```python
  transforms.Compose([
      transforms.Resize((256, 256)),
      augmentations.BilinearResize(factors=[16]),
      transforms.Resize((256, 256)),
      transforms.ToTensor(),
      transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
  ])
  ```

Sources: [predict.py:49-72]()

## 5. Prediction Flow

The prediction process consists of several key steps:

```mermaid
sequenceDiagram
    participant User
    participant Predictor
    participant FaceAlignment
    participant pSpModel
    participant ImageProcessing
    
    User->>Predictor: predict(image, model_type)
    Predictor->>Predictor: Load options for model_type
    Predictor->>pSpModel: Initialize model
    Predictor->>ImageProcessing: Open image
    
    alt model requires alignment
        Predictor->>FaceAlignment: run_alignment(image)
        FaceAlignment-->>Predictor: aligned_image
    else model doesn't require alignment
        ImageProcessing-->>Predictor: original_image
    end
    
    Predictor->>ImageProcessing: Apply transformations
    
    alt model uses latent_mask
        Predictor->>pSpModel: run_on_batch with latent_mask
    else model doesn't use latent_mask
        Predictor->>pSpModel: run_on_batch
    end
    
    pSpModel-->>Predictor: result_image
    
    alt model is super_resolution
        Predictor->>ImageProcessing: Concatenate input and output
    else other models
        Predictor->>ImageProcessing: Resize output
    end
    
    Predictor->>User: Return output image
```

### 5.1. Input Processing

1. The input image is loaded and converted to the appropriate format (RGB or grayscale)
2. For models requiring face alignment (`ffhq_frontalize`, `celebs_super_resolution`, `toonify`), the image is aligned using the dlib face predictor
3. The appropriate image transformation is applied based on the model type

Sources: [predict.py:96-112]()

### 5.2. Model Inference

The `run_on_batch` function handles the actual inference process:

1. For most models, it's a straightforward forward pass through the pSp network
2. For models using latent masking (like `celebs_sketch_to_face`):
   - A random latent vector is generated
   - This vector is injected into specific layers of the model (layers 8-17)
   - The resulting combined latent code is used to generate the output

Sources: [predict.py:120-122](), [predict.py:165-187]()

### 5.3. Output Generation

The output processing depends on the model type:

1. For `celebs_super_resolution`, the input and output images are concatenated side-by-side
2. For other models, only the output image is returned
3. The image is resized to the specified output size and saved as a PNG file

Sources: [predict.py:123-157]()

## 6. Using the Predictor API

### 6.1. Basic Usage

The `Predictor` is designed to be used with the Cog framework, but the core functionality can be used in any Python application. Here's the typical usage pattern:

1. Instantiate the `Predictor` class
2. Call its `setup()` method to initialize models and transformations
3. Call the `predict()` method with an input image and model type
4. Process the resulting output image

### 6.2. Input Parameters

The `predict()` method accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | Path | Path to the input image file |
| `model` | str | Model type to use for inference (one of: `ffhq_frontalize`, `celebs_sketch_to_face`, `celebs_super_resolution`, `toonify`) |

### 6.3. Output

The `predict()` method returns a `Path` object pointing to the generated output image.

Sources: [predict.py:74-157]()

## 7. Integration with the Inference System

The Prediction API is part of the broader inference system in the pSp framework:

```mermaid
flowchart TD
    subgraph "Inference System"
        cli["Command-line Interface"]
        notebook["Jupyter Notebook"]
        api["Prediction API"]
    end
    
    subgraph "Core Components"
        psp["pSp Model"]
        style_gan["StyleGAN Generator"]
        encoder["Encoder"]
        alignment["Face Alignment"]
    end
    
    cli --> psp
    notebook --> psp
    api --> psp
    
    psp --> encoder
    psp --> style_gan
    api --> alignment
    
    subgraph "Applications"
        frontalize["Face Frontalization"]
        sketch["Sketch to Face"]
        super_res["Super Resolution"]
        toonify["Toonify"]
    end
    
    api --> frontalize & sketch & super_res & toonify
```

The Predictor API provides a programmatic interface to the same functionality available through the command-line scripts and Jupyter notebooks, making it suitable for integration into larger applications or web services.

Sources: [predict.py:24-162](), [cog.yaml:24]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/psp.py](models/psp.py)

</details>



This document provides a comprehensive overview of the technical implementation of the pixel2style2pixel (pSp) framework. It covers the core architecture, key components, data flow, and essential design choices that enable the framework's functionality. For information about training the system, see [Training System](#2) and for using a trained model, see [Inference System](#3).

## Core Architecture Implementation

The pixel2style2pixel framework consists of two main components: an encoder that maps input images to StyleGAN's W+ latent space, and a pre-trained StyleGAN generator that produces the output images.

```mermaid
graph LR
    subgraph "pSp Model"
        Input["Input Image"] --> Encoder["Encoder"]
        Encoder --> LatentW["W+ Latent Space"]
        LatentW --> Decoder["StyleGAN Decoder"]
        Decoder --> Output["Output Image"]
        LatentAvg["Latent Average"] -.-> LatentW
    end
```

The core implementation of the pSp model is in the `pSp` class, which inherits from `nn.Module`:

Sources: [models/psp.py:22-117]()

### Model Initialization

During initialization, the pSp model:

1. Sets the number of style inputs based on the output resolution: `n_styles = int(math.log(output_size, 2)) * 2 - 2`
2. Initializes the encoder based on the specified encoder type
3. Initializes the StyleGAN Generator as the decoder
4. Loads pre-trained weights if provided

```mermaid
flowchart TD
    subgraph "pSp Model Initialization"
        init["__init__"] --> setOpts["set_opts"]
        init --> calcStyles["Calculate n_styles"]
        init --> setEncoder["set_encoder"]
        init --> initDecoder["Initialize Generator"]
        init --> loadWeights["load_weights"]
        
        loadWeights --> checkpointPath{"checkpoint_path exists?"}
        checkpointPath -->|"Yes"| loadFullModel["Load full pSp model"]
        checkpointPath -->|"No"| loadSeparate["Load encoder and decoder separately"]
        
        loadSeparate --> loadEnc["Load encoder from IR-SE50"]
        loadSeparate --> loadDec["Load decoder from StyleGAN"]
        loadSeparate --> loadLatent["Load latent_avg"]
    end
```

Sources: [models/psp.py:24-67]()

### Forward Pass Implementation

The forward pass in the pSp model has several key steps:

1. If input is not already a latent code, encode the input image
2. Apply latent average if specified in the options
3. Apply latent manipulation if a latent mask and inject latent are provided
4. Generate images using the StyleGAN decoder
5. Resize output images if needed

```mermaid
flowchart TD
    subgraph "pSp Forward Pass"
        input{"input_code = True?"} -->|"Yes"| useCodes["Use x as codes"]
        input -->|"No"| encodeInput["codes = encoder(x)"]
        
        encodeInput --> avgCheck{"start_from_latent_avg = True?"}
        avgCheck -->|"Yes"| applyAvg["Add latent_avg to codes"]
        avgCheck -->|"No"| skipAvg["Skip averaging"]
        
        applyAvg --> maskCheck{"latent_mask exists?"}
        skipAvg --> maskCheck
        useCodes --> maskCheck
        
        maskCheck -->|"Yes"| applyMask["Apply latent mask and injection"]
        maskCheck -->|"No"| skipMask["Skip masking"]
        
        applyMask --> genImages["Generate images with decoder"]
        skipMask --> genImages
        
        genImages --> resizeCheck{"resize = True?"}
        resizeCheck -->|"Yes"| resizeImages["Resize with face_pool"]
        resizeCheck -->|"No"| skipResize["Skip resizing"]
        
        resizeImages --> returnCheck{"return_latents = True?"}
        skipResize --> returnCheck
        
        returnCheck -->|"Yes"| returnBoth["Return images, result_latent"]
        returnCheck -->|"No"| returnImages["Return images"]
    end
```

Sources: [models/psp.py:69-106]()

## Encoder Implementations

The pSp framework supports three different encoder architectures, each with its own approach to mapping images to the StyleGAN latent space:

```mermaid
graph TD
    subgraph "Encoder Types"
        BaseEncoder["psp_encoders base"] --> GradStyle["GradualStyleEncoder"]
        BaseEncoder --> BackboneW["BackboneEncoderUsingLastLayerIntoW"]
        BaseEncoder --> BackboneWPlus["BackboneEncoderUsingLastLayerIntoWPlus"]
    end
    
    GradStyle --> WPlusLatent["W+ Latent Space<br/>(Multiple n×512 vectors)"]
    BackboneW --> WLatent["W Latent Space<br/>(Single 512-dim vector)"]
    BackboneWPlus --> WPlusLatent
    
    subgraph "Architecture"
        IR-SE50["IR-SE50 Backbone"] -.-> GradStyle
        IR-SE50 -.-> BackboneW
        IR-SE50 -.-> BackboneWPlus
    end
```

### GradualStyleEncoder

This is the primary encoder used in the paper. It progressively extracts style information at different resolutions from the input image and directly produces vectors in the W+ space. The architecture uses an IR-SE50 backbone with additional layers to extract style vectors.

### BackboneEncoderUsingLastLayerIntoW

This encoder maps the input image to a single 512-dimensional vector in the W latent space, using only the last layer features from the backbone network.

### BackboneEncoderUsingLastLayerIntoWPlus

Similar to the previous encoder, but it maps to the extended W+ latent space by replicating the W vector across all style layers.

Sources: [models/psp.py:36-45]()

## Data Processing Implementation

The data processing pipeline in pSp is flexible and configurable, supporting various types of inputs and transformations:

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        config["Configs"] --> dataConfig["data_configs.py"]
        config --> transformConfig["transforms_config.py"]
        config --> pathConfig["paths_config.py"]
        
        dataConfig --> dataset["Dataset Objects"]
        transformConfig --> transforms["Transformation Objects"]
        pathConfig --> paths["Data & Model Paths"]
        
        dataset --> dataloader["DataLoader"]
        transforms --> dataloader
        paths --> dataloader
        
        dataloader --> Model["pSp Model"]
    end
```

### Transform Types

Different transform configurations are available for different tasks:

| Transform Class | Purpose | Key Transformations |
|----------------|---------|---------------------|
| `EncodeTransforms` | StyleGAN Inversion | Image normalization, random flips |
| `FrontalizationTransforms` | Face Frontalization | Face alignment, normalization |
| `SketchToImageTransforms` | Sketch to Face | Sketch processing, normalization |
| `SegToImageTransforms` | Segmentation to Face | Segmentation map processing |
| `SuperResTransforms` | Super Resolution | Multi-resolution downsampling, upsampling |

### Input Type Handling

The encoder is designed to handle different input types:

1. For RGB images (`label_nc=0`), the standard encoder weights are loaded
2. For non-RGB inputs like sketches or segmentation maps (`label_nc>0`), the input layer weights are modified accordingly

Sources: [models/psp.py:55-60]()

## Latent Space Manipulation

The pSp framework implements several methods for manipulating the latent space during inference:

```mermaid
graph TD
    subgraph "Latent Manipulation"
        WPlus["W+ Latent Vector"]
        Mask["Latent Mask"] -->|"Select which latents<br/>to manipulate"| MaskedW["Masked W+ Vector"]
        WPlus --> MaskedW
        
        Inject["Inject Latent"] -->|"Replace or mix<br/>selected latents"| MixedW["Mixed W+ Vector"]
        MaskedW --> MixedW
        
        Alpha["Mixing Alpha"] -->|"Control mixing ratio"| MixedW
        
        MixedW --> StyleGAN["StyleGAN Generator"]
    end
```

Key latent manipulation features:

1. **Latent Masking**: Zeroing out specific style vectors in the W+ space
2. **Latent Injection**: Replacing specific style vectors with externally provided vectors
3. **Style Mixing**: Mixing the original latent code with injected codes using a mixing coefficient alpha

This functionality enables multi-modal synthesis, style transfer, and controlled editing.

Sources: [models/psp.py:83-92]()

## StyleGAN Integration

The pSp framework uses a pre-trained StyleGAN2 generator as its decoder. The integration includes:

1. Loading pre-trained StyleGAN weights
2. Computing and using the latent average as a starting point
3. Passing the generated latent codes to StyleGAN in the appropriate format

```mermaid
flowchart LR
    subgraph "StyleGAN Integration"
        Encoder["pSp Encoder"] --> LatentW["W/W+ Latent Code"]
        LatentAvg["Latent Average"] -->|"Add to encoded vectors"| LatentW
        LatentW --> Generator["StyleGAN2 Generator"]
        Generator --> DecoderInput["Input to StyleGAN"]
        DecoderInput -->|"input_is_latent=True"| StyleGANForward["StyleGAN Forward Pass"]
        StyleGANForward --> Output["Generated Image"]
    end
```

Sources: [models/psp.py:93-97](), [models/psp.py:110-116]()

## Output Processing

The framework includes output processing capabilities for the generated images:

1. **Resizing**: The images can be resized using an adaptive average pooling layer for better visualization
2. **Return Options**: The forward pass can optionally return the latent representations along with the generated images

This allows for flexible usage in different scenarios, from simple inference to more complex applications like style mixing.

Sources: [models/psp.py:98-105]()

## Implementation Considerations

Several key design choices in the implementation enable the framework's flexibility:

1. **Modular Architecture**: The separation of the encoder and decoder allows for easy experimentation with different encoder architectures
2. **Latent Space Manipulation**: The ability to manipulate the latent space enables various applications beyond simple encoding-decoding
3. **Pre-trained Component Reuse**: Leveraging pre-trained models (IR-SE50 for the encoder, StyleGAN for the decoder) reduces training requirements
4. **Configuration-driven Design**: Extensive use of options and configurations makes the framework adaptable to different tasks

These design choices allow the pixel2style2pixel framework to be applied to a wide range of image-to-image translation tasks.

Sources: [models/psp.py:22-117]()

---

# Page: Encoders

# Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/encoders/psp_encoders.py](models/encoders/psp_encoders.py)

</details>



## Overview

This document details the encoder architectures used in the Pixel2Style2Pixel (pSp) framework. Encoders serve as the critical first component in the pSp pipeline, mapping input images to StyleGAN's latent space. For information about how these encoders are used in the overall system, see [Pixel2Style2Pixel Overview](#1) and [Core Architecture](#1.1).

The pSp framework implements three main encoder architectures, each with different approaches to encoding input images into the W or W+ latent space:

1. GradualStyleEncoder - A hierarchical encoder that generates style codes at multiple resolutions
2. BackboneEncoderUsingLastLayerIntoW - A ResNet-based encoder that maps directly to the W latent space
3. BackboneEncoderUsingLastLayerIntoWPlus - Similar to the above, but maps to the extended W+ latent space

Sources: [models/encoders/psp_encoders.py:35-116](), [models/encoders/psp_encoders.py:119-149](), [models/encoders/psp_encoders.py:152-186]()

## Encoder Architecture Overview

```mermaid
graph TD
    subgraph "pSp Encoder Options"
        Input["Input Image"] --> Backbone["ResNet Backbone<br>(50, 100, or 152 layers)"]
        
        Backbone --> GSE["GradualStyleEncoder<br>models/encoders/psp_encoders.py:35"]
        Backbone --> BWE["BackboneEncoderUsingLastLayerIntoW<br>models/encoders/psp_encoders.py:119"]
        Backbone --> BWEP["BackboneEncoderUsingLastLayerIntoWPlus<br>models/encoders/psp_encoders.py:152"]
        
        GSE --> WPlus["W+ Latent Space<br>(Multi-scale features)"]
        BWE --> W["W Latent Space<br>(Single 512-dim vector)"]
        BWEP --> WPlus2["W+ Latent Space<br>(Multiple 512-dim vectors)"]
        
        WPlus --> StyleGAN["StyleGAN Generator"]
        W --> StyleGAN
        WPlus2 --> StyleGAN
        
        StyleGAN --> Output["Output Image"]
    end
```

The encoder in pSp takes an input image and processes it through a backbone network (ResNet-based) to extract features. Depending on the encoder variant chosen, these features are then mapped to either the W or W+ latent space of StyleGAN. The latent code is subsequently fed to the StyleGAN generator to produce the output image.

Sources: [models/encoders/psp_encoders.py:35-186]()

## GradualStyleEncoder

The `GradualStyleEncoder` is the most sophisticated encoder in the pSp framework, implementing a hierarchical approach to feature extraction.

```mermaid
graph TD
    subgraph "GradualStyleEncoder"
        Input["Input Image"] --> InputLayer["Input Layer<br>Conv2d + BatchNorm2d + PReLU"]
        InputLayer --> ResNetBody["ResNet Body<br>(IR or IR-SE blocks)"]
        
        ResNetBody --> C1["C1 Features<br>(Layer 6)"]
        ResNetBody --> C2["C2 Features<br>(Layer 20)"]
        ResNetBody --> C3["C3 Features<br>(Layer 23)"]
        
        C3 --> CoarseStyles["Coarse Styles<br>(0-2)"]
        
        C3 --> LatLayer1["Lateral Layer 1"]
        C2 --> LatLayer1
        LatLayer1 --> P2["P2 Features"]
        
        P2 --> MiddleStyles["Middle Styles<br>(3-6)"]
        
        P2 --> LatLayer2["Lateral Layer 2"]
        C1 --> LatLayer2
        LatLayer2 --> P1["P1 Features"]
        
        P1 --> FineStyles["Fine Styles<br>(7-17)"]
        
        CoarseStyles --> Stack["Stack Latents"]
        MiddleStyles --> Stack
        FineStyles --> Stack
        
        Stack --> Output["W+ Latent Code<br>(n_styles × 512)"]
    end
```

The `GradualStyleEncoder` extracts features at three different scales:

1. **Coarse features** (from deep layers) - For capturing global structure
2. **Middle features** (from intermediate layers) - For capturing mid-level details
3. **Fine features** (from early layers) - For capturing fine details

For each scale, the features are processed through one or more `GradualStyleBlock` instances, which progressively downsample the features and map them to 512-dimensional style vectors. The style vectors from all scales are then stacked to form the final W+ latent code.

Key implementation details:
- Uses Feature Pyramid Network (FPN) approach with lateral connections
- Processes features at different spatial resolutions (16×16, 32×32, 64×64)
- Produces n_styles different 512-dimensional vectors (typically 18 for StyleGAN2)

Sources: [models/encoders/psp_encoders.py:35-116](), [models/encoders/psp_encoders.py:11-32]()

## GradualStyleBlock

The `GradualStyleBlock` is a submodule used by the `GradualStyleEncoder` to process features at a specific spatial resolution.

```mermaid
graph TD
    subgraph "GradualStyleBlock"
        Input["Input Features<br>(C × H × W)"] --> ConvStack["Convolutional Stack<br>Progressive downsampling"]
        ConvStack --> Flatten["Flatten"]
        Flatten --> Linear["EqualLinear<br>out_c → out_c"]
        Linear --> Output["Style Vector<br>(512-dim)"]
    end
```

The `GradualStyleBlock` takes features at a specific spatial resolution and progressively downsamples them using a series of convolutional layers with stride 2, followed by LeakyReLU activations. The number of convolutional layers depends on the spatial resolution of the input features. The final output is a 512-dimensional style vector.

Sources: [models/encoders/psp_encoders.py:11-32]()

## BackboneEncoderUsingLastLayerIntoW

The `BackboneEncoderUsingLastLayerIntoW` is a simpler encoder that maps the input image directly to the W latent space of StyleGAN.

```mermaid
graph TD
    subgraph "BackboneEncoderUsingLastLayerIntoW"
        Input["Input Image"] --> InputLayer["Input Layer<br>Conv2d + BatchNorm2d + PReLU"]
        InputLayer --> ResNetBody["ResNet Body<br>(IR or IR-SE blocks)"]
        ResNetBody --> AvgPool["Adaptive Average Pooling<br>(1 × 1)"]
        AvgPool --> Flatten["Flatten"]
        Flatten --> Linear["EqualLinear<br>512 → 512"]
        Linear --> Output["W Latent Code<br>(Single 512-dim vector)"]
    end
```

This encoder processes the input image through a ResNet backbone (with IR or IR-SE blocks) and uses global average pooling to obtain a 512-dimensional feature vector. This vector is then linearly transformed to produce the final W latent code.

Key implementation details:
- Simpler architecture compared to GradualStyleEncoder
- Maps directly to W space (single 512-dimensional vector)
- Uses adaptive average pooling to handle variable input sizes

Sources: [models/encoders/psp_encoders.py:119-149]()

## BackboneEncoderUsingLastLayerIntoWPlus

The `BackboneEncoderUsingLastLayerIntoWPlus` is similar to the previous encoder but maps to the W+ latent space instead of W.

```mermaid
graph TD
    subgraph "BackboneEncoderUsingLastLayerIntoWPlus"
        Input["Input Image"] --> InputLayer["Input Layer<br>Conv2d + BatchNorm2d + PReLU"]
        InputLayer --> ResNetBody["ResNet Body<br>(IR or IR-SE blocks)"]
        ResNetBody --> BN["BatchNorm2d"]
        BN --> AvgPool["Adaptive Average Pooling<br>(7 × 7)"]
        AvgPool --> Flatten["Flatten"]
        Flatten --> FC["Linear<br>512 × 7 × 7 → 512"]
        FC --> Linear["EqualLinear<br>512 → 512 × n_styles"]
        Linear --> Reshape["Reshape<br>(-1, n_styles, 512)"]
        Reshape --> Output["W+ Latent Code<br>(n_styles × 512)"]
    end
```

This encoder extends the previous one by mapping the 512-dimensional feature vector to multiple 512-dimensional vectors (one for each style layer in StyleGAN). The number of style vectors is determined by the `n_styles` parameter, which is typically 18 for StyleGAN2.

Key implementation details:
- Similar to BackboneEncoderUsingLastLayerIntoW but with additional output processing
- Maps to W+ space (multiple 512-dimensional vectors)
- Uses a single linear layer to generate all style vectors at once

Sources: [models/encoders/psp_encoders.py:152-186]()

## ResNet Backbone Options

All three encoders use a ResNet backbone with either IR (Inverted Residual) or IR-SE (IR with Squeeze and Excitation) blocks. The backbone can be configured with different numbers of layers:

| Configuration | Layers | Description |
|---------------|--------|-------------|
| ResNet-50     | 50     | Lighter model, faster inference |
| ResNet-100    | 100    | Medium model, balanced performance |
| ResNet-152    | 152    | Heavier model, potentially better encoding |

The IR and IR-SE blocks are defined in the helpers module and follow the architecture described in the papers "ArcFace: Additive Angular Margin Loss for Deep Face Recognition" and "Squeeze-and-Excitation Networks" respectively.

Sources: [models/encoders/psp_encoders.py:35-42](), [models/encoders/psp_encoders.py:119-129](), [models/encoders/psp_encoders.py:152-162]()

## Encoder Selection and Configuration

The choice of encoder depends on the specific application and desired trade-offs:

1. **GradualStyleEncoder**: Best for applications requiring detailed control over different scales of features (like face editing, where some attributes are global and others are local)

2. **BackboneEncoderUsingLastLayerIntoW**: Suitable for applications where a global representation is sufficient (like classification or recognition tasks)

3. **BackboneEncoderUsingLastLayerIntoWPlus**: Good middle ground - provides multiple style vectors like GradualStyleEncoder but with a simpler architecture

All encoders can be configured with different backbone architectures (IR or IR-SE) and different numbers of layers (50, 100, or 152), allowing for trade-offs between model size, inference speed, and encoding quality.

Sources: [models/encoders/psp_encoders.py:35-42](), [models/encoders/psp_encoders.py:119-129](), [models/encoders/psp_encoders.py:152-162]()

## Input and Output Specifications

All encoders expect input images with the following characteristics:
- Input channels specified by `opts.input_nc` (typically 3 for RGB images)
- Variable spatial dimensions (handled by adaptive pooling or lateral connections)

The output of the encoders depends on the specific type:
- **GradualStyleEncoder**: Tensor of shape [batch_size, n_styles, 512]
- **BackboneEncoderUsingLastLayerIntoW**: Tensor of shape [batch_size, 512]
- **BackboneEncoderUsingLastLayerIntoWPlus**: Tensor of shape [batch_size, n_styles, 512]

Where n_styles is the number of style layers in StyleGAN (typically 18 for StyleGAN2).

Sources: [models/encoders/psp_encoders.py:45-47](), [models/encoders/psp_encoders.py:129-134](), [models/encoders/psp_encoders.py:163-170]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data_configs.py](configs/data_configs.py)
- [configs/transforms_config.py](configs/transforms_config.py)

</details>



## Purpose and Scope

This document describes the data processing pipeline in the pixel2style2pixel (pSp) system. It covers dataset configurations, transformation pipelines, and augmentation techniques used for various image-to-image translation tasks. For information about the encoder architectures that process this data, see [Encoders](#4.1).

## Dataset Configuration System

The pSp framework uses a flexible dataset configuration system defined in `configs/data_configs.py`. This configuration system maps task names to specific datasets and transformations.

```mermaid
graph TD
    subgraph "Dataset Configuration System"
        DATASETS["DATASETS Dictionary"] --> Task1["ffhq_encode"]
        DATASETS --> Task2["ffhq_frontalize"]
        DATASETS --> Task3["celebs_sketch_to_face"]
        DATASETS --> Task4["celebs_seg_to_face"]
        DATASETS --> Task5["celebs_super_resolution"]
        
        Task1 --> Config1["Configuration Properties"]
        Task2 --> Config2["Configuration Properties"]
        Task3 --> Config3["Configuration Properties"]
        Task4 --> Config4["Configuration Properties"]
        Task5 --> Config5["Configuration Properties"]
        
        Config1 --> Props["- transforms\n- train_source_root\n- train_target_root\n- test_source_root\n- test_target_root"]
    end
```

Sources: [configs/data_configs.py:5-41]()

Each task configuration in the `DATASETS` dictionary contains the following properties:

| Property | Description |
|----------|-------------|
| `transforms` | The transformation class to apply to the dataset |
| `train_source_root` | Root directory for source training images |
| `train_target_root` | Root directory for target training images |
| `test_source_root` | Root directory for source test images |
| `test_target_root` | Root directory for target test images |

The predefined dataset configurations cover the following tasks:

| Task | Transform Class | Source Images | Target Images |
|------|----------------|---------------|---------------|
| `ffhq_encode` | EncodeTransforms | FFHQ images | Same FFHQ images |
| `ffhq_frontalize` | FrontalizationTransforms | FFHQ profile faces | FFHQ frontal faces |
| `celebs_sketch_to_face` | SketchToImageTransforms | Face sketches | Real face images |
| `celebs_seg_to_face` | SegToImageTransforms | Face segmentation maps | Real face images |
| `celebs_super_resolution` | SuperResTransforms | Low-res face images | High-res face images |

Sources: [configs/data_configs.py:5-41]()

## Transform Configuration System

The transform configuration system defines how images are processed before being fed to the model. It is implemented through a class hierarchy in `configs/transforms_config.py`.

```mermaid
classDiagram
    class TransformsConfig {
        +__init__(opts)
        +get_transforms() abstract
    }
    
    class EncodeTransforms {
        +get_transforms()
    }
    
    class FrontalizationTransforms {
        +get_transforms()
    }
    
    class SketchToImageTransforms {
        +get_transforms()
    }
    
    class SegToImageTransforms {
        +get_transforms()
    }
    
    class SuperResTransforms {
        +get_transforms()
    }
    
    TransformsConfig <|-- EncodeTransforms
    TransformsConfig <|-- FrontalizationTransforms
    TransformsConfig <|-- SketchToImageTransforms
    TransformsConfig <|-- SegToImageTransforms
    TransformsConfig <|-- SuperResTransforms
```

Sources: [configs/transforms_config.py:6-14](), [configs/transforms_config.py:16-154]()

Each transform configuration class inherits from the base `TransformsConfig` class and implements the `get_transforms()` method, which returns a dictionary with four transform categories:

1. `transform_gt_train`: Applied to ground truth (target) images during training
2. `transform_source`: Applied to source images during training
3. `transform_test`: Applied to images during testing
4. `transform_inference`: Applied to images during inference

## Transform Operations

Each transform pipeline is composed of a sequence of operations implemented using PyTorch's transform library and custom augmentations.

```mermaid
graph TD
    subgraph "Transform Pipeline Example"
        Input["Input Image"] --> Resize["Resize(256, 256)"]
        Resize --> Optional1["Optional: RandomHorizontalFlip"]
        Optional1 --> Optional2["Optional: Task-Specific Transform"]
        Optional2 --> ToTensor["ToTensor()"]
        ToTensor --> Optional3["Optional: Normalize"]
        Optional3 --> Output["Transformed Image"]
    end
```

Sources: [configs/transforms_config.py:16-154]()

### Common Operations

Most transform pipelines include the following operations:

1. **Resize**: All images are resized to 256×256 pixels
2. **ToTensor**: Images are converted to PyTorch tensors
3. **Normalize**: Pixel values are normalized to the range [-1, 1] using mean [0.5, 0.5, 0.5] and std [0.5, 0.5, 0.5]

### Task-Specific Operations

Different tasks use specialized transformations:

| Task | Special Transformations |
|------|-------------------------|
| Encoding | Random horizontal flipping for training augmentation |
| Frontalization | Random horizontal flipping for training augmentation |
| Sketch-to-Image | No normalization for source sketches |
| Segmentation-to-Image | One-hot encoding for segmentation maps |
| Super-Resolution | Bilinear resizing with various downsampling factors |

Sources: [configs/transforms_config.py:16-154]()

### Example: Segmentation-to-Image Transforms

```mermaid
graph TD
    subgraph "SegToImageTransforms"
        subgraph "Source Image (Segmentation Map)"
            SegInput["Segmentation Map"] --> SegResize["Resize(256, 256)"]
            SegResize --> ToOneHot["ToOneHot(label_nc)"]
            ToOneHot --> SegToTensor["ToTensor()"]
            SegToTensor --> SegOutput["Transformed Segmentation Map"]
        end
        
        subgraph "Target Image (Real Face)"
            GTInput["Ground Truth Image"] --> GTResize["Resize(256, 256)"]
            GTResize --> GTToTensor["ToTensor()"]
            GTToTensor --> GTNormalize["Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])"]
            GTNormalize --> GTOutput["Transformed Ground Truth"]
        end
    end
```

Sources: [configs/transforms_config.py:95-119]()

### Example: Super-Resolution Transforms

```mermaid
graph TD
    subgraph "SuperResTransforms"
        subgraph "Source Image (Low Resolution)"
            SRInput["Input Image"] --> SRResize1["Resize(256, 256)"]
            SRResize1 --> BilinearResize["BilinearResize(factors=[1,2,4,8,16,32])"]
            BilinearResize --> SRResize2["Resize(256, 256)"]
            SRResize2 --> SRToTensor["ToTensor()"]
            SRToTensor --> SRNormalize["Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])"]
            SRNormalize --> SROutput["Transformed Low-Res Image"]
        end
        
        subgraph "Target Image (High Resolution)"
            HRInput["High-Res Image"] --> HRResize["Resize(256, 256)"]
            HRResize --> HRToTensor["ToTensor()"]
            HRToTensor --> HRNormalize["Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])"]
            HRNormalize --> HROutput["Transformed High-Res Image"]
        end
    end
```

Sources: [configs/transforms_config.py:122-154]()

## Custom Augmentations

The pSp system implements custom augmentations for specialized processing tasks:

1. **ToOneHot**: Converts segmentation maps to one-hot encoding
2. **BilinearResize**: Creates low-resolution versions of images by downsampling and then upsampling

The `BilinearResize` transformation is particularly important for super-resolution tasks. It takes an image, downsamples it by a factor from the specified list (e.g., 1, 2, 4, 8, 16, 32), and then upsamples it back to the original size. This creates low-resolution images with varying degrees of detail loss, which are used to train the model to restore high-resolution details.

```mermaid
graph TD
    subgraph "BilinearResize Process"
        Original["Original Image (256×256)"] --> Downsample["Downsample by factor"]
        Downsample --> LowRes["Low-Resolution Image (256÷factor × 256÷factor)"]
        LowRes --> Upsample["Upsample back to 256×256"]
        Upsample --> Degraded["Degraded Image (256×256)"]
    end
```

Sources: [configs/transforms_config.py:137-140](), [configs/transforms_config.py:148-151]()

## Data Flow in the Pipeline

The following diagram illustrates how data flows through the complete processing pipeline during training and inference:

```mermaid
graph TD
    subgraph "Data Processing Pipeline"
        Input["Input Images"] --> DataConfig["Dataset Configuration"]
        DataConfig --> Split{{"Train/Test Split"}}
        
        Split -->|"Training"| SrcTgt{{"Source/Target Split"}}
        Split -->|"Testing"| TestProc["Test Processing"]
        
        SrcTgt -->|"Source"| SrcTrans["Source Transforms"]
        SrcTgt -->|"Target"| TgtTrans["Target/GT Transforms"]
        
        SrcTrans --> Encoder["pSp Encoder"]
        Encoder --> Latent["W+ Latent Code"]
        Latent --> Generator["StyleGAN Generator"]
        Generator --> Output["Generated Image"]
        
        TgtTrans --> GT["Ground Truth Image"]
        Output --> LossCalc["Loss Calculation"]
        GT --> LossCalc
        
        TestProc --> TestTrans["Test Transforms"]
        TestTrans --> EvalEncoder["Encoder (Evaluation)"]
        EvalEncoder --> EvalLatent["W+ Latent Code"]
        EvalLatent --> EvalGen["Generator (Evaluation)"]
        EvalGen --> EvalOut["Generated Image"]
        EvalOut --> Metrics["Evaluation Metrics"]
    end
```

Sources: [configs/data_configs.py:5-41](), [configs/transforms_config.py:16-154]()

During training:
1. Input images are loaded from the source and target directories specified in the dataset configuration
2. Source images are processed using the source transforms
3. Target images are processed using the ground truth transforms
4. The transformed source images are fed to the encoder to produce latent codes
5. The latent codes are fed to the StyleGAN generator to produce output images
6. The output images are compared with the transformed target images to compute losses

During inference:
1. Input images are processed using the inference transforms
2. The transformed images are fed to the encoder to produce latent codes
3. The latent codes are fed to the StyleGAN generator to produce output images

This flexible data processing architecture enables the pSp system to handle a wide range of image-to-image translation tasks with minimal code changes.

---

# Page: Appendix

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [licenses/LICENSE_HuangYG123](licenses/LICENSE_HuangYG123)
- [licenses/LICENSE_S-aiueo32](licenses/LICENSE_S-aiueo32)
- [licenses/LICENSE_TreB1eN](licenses/LICENSE_TreB1eN)
- [licenses/LICENSE_lessw2020](licenses/LICENSE_lessw2020)
- [licenses/LICENSE_rosinality](licenses/LICENSE_rosinality)

</details>



This appendix provides essential reference information to support users of the Pixel2Style2Pixel (pSp) framework. It covers installation instructions, environment setup, and comprehensive licensing information for all components used in the codebase. For information about the core architecture of pSp, see [Core Architecture](#1.1). For details about specific applications, see [Applications](#1.2).

## 5.1 Installation and Setup

This section provides detailed instructions for setting up the pSp environment and installing all necessary dependencies.

### Prerequisites

The pSp framework requires the following system setup:

- Linux or macOS operating system
- NVIDIA GPU with CUDA CuDNN installed (CPU operation may be possible with modifications but is not officially supported)
- Python 2 or 3

### Installation Process

```mermaid
flowchart TD
    subgraph "Installation Workflow"
        Start["Start Installation"] --> Clone["Clone Repository"]
        Clone --> Environment["Set Up Anaconda Environment"]
        Environment --> Models["Download Pretrained Models"]
        Models --> End["Ready to Use"]
    end
    
    Clone --> |"git clone"| GitRepo["pixel2style2pixel repository"]
    Environment --> |"environment/psp_env.yaml"| Conda["Anaconda"]
    Models --> |"Download from Google Drive"| ModelTypes["Model Types"]
    
    subgraph "Pretrained Models"
        ModelTypes --> AppModels["Application Models"]
        ModelTypes --> AuxModels["Auxiliary Models"]
        
        AppModels --> Inversion["StyleGAN Inversion"]
        AppModels --> Front["Face Frontalization"]
        AppModels --> Sketch["Sketch to Image"]
        AppModels --> Seg["Segmentation to Image"]
        AppModels --> SR["Super Resolution"]
        AppModels --> Toon["Toonify"]
        
        AuxModels --> StyleGAN["FFHQ StyleGAN"]
        AuxModels --> IRSE["IR-SE50 Model"]
        AuxModels --> MoCo["MoCo ResNet-50"]
        AuxModels --> CurricularFace["CurricularFace Backbone"]
        AuxModels --> MTCNN["MTCNN"]
    end
```

**Step 1: Clone the repository**
```
git clone https://github.com/eladrich/pixel2style2pixel.git
cd pixel2style2pixel
```

**Step 2: Set up the Anaconda environment**
The repository provides an environment file with all dependencies at `environment/psp_env.yaml`. Create and activate the environment using:
```
conda env create -f environment/psp_env.yaml
conda activate psp_env
```

**Step 3: Download pretrained models**
The framework requires several pretrained models for different tasks. Download these from the links below and place them in the appropriate directories.

Sources: [README.md:107-137]()

### Pretrained Models

The pSp framework relies on several pretrained models for both applications and auxiliary purposes:

#### Application Models

| Model | Description | Path |
|-------|-------------|------|
| [StyleGAN Inversion](https://drive.google.com/file/d/1bMTNWkh5LArlaWSc_wa8VKyq2V42T2z0/view?usp=sharing) | pSp trained with the FFHQ dataset for StyleGAN inversion | `pretrained_models/psp_ffhq_encode.pt` |
| [Face Frontalization](https://drive.google.com/file/d/1_S4THAzXb-97DbpXmanjHtXRyKxqjARv/view?usp=sharing) | pSp trained with the FFHQ dataset for face frontalization | `pretrained_models/psp_ffhq_frontalize.pt` |
| [Sketch to Image](https://drive.google.com/file/d/1lB7wk7MwtdxL-LL4Z_T76DuCfk00aSXA/view?usp=sharing) | pSp trained with the CelebA-HQ dataset for image synthesis from sketches | `pretrained_models/psp_celebs_sketch_to_face.pt` |
| [Segmentation to Image](https://drive.google.com/file/d/1VpEKc6E6yG3xhYuZ0cq8D2_1CbT0Dstz/view?usp=sharing) | pSp trained with the CelebAMask-HQ dataset for image synthesis from segmentation maps | `pretrained_models/psp_celebs_seg_to_face.pt` |
| [Super Resolution](https://drive.google.com/file/d/1ZpmSXBpJ9pFEov6-jjQstAlfYbkebECu/view?usp=sharing) | pSp trained with the CelebA-HQ dataset for super resolution | `pretrained_models/psp_celebs_super_resolution.pt` |
| [Toonify](https://drive.google.com/file/d/1YKoiVuFaqdvzDP5CZaqa3k5phL-VDmyz/view) | pSp trained with the FFHQ dataset for toonification | `pretrained_models/psp_ffhq_toonify.pt` |

#### Auxiliary Models

| Model | Description | Path |
|-------|-------------|------|
| [FFHQ StyleGAN](https://drive.google.com/file/d/1EM87UquaoQmk17Q8d5kYIAHqu0dkYqdT/view?usp=sharing) | StyleGAN model pretrained on FFHQ (1024x1024 resolution) | `pretrained_models/stylegan2-ffhq-config-f.pt` |
| [IR-SE50 Model](https://drive.google.com/file/d/1KW7bjndL3QG3sxBbZxreGHigcCCpsDgn/view?usp=sharing) | Pretrained IR-SE50 model for ID loss during training | `pretrained_models/model_ir_se50.pth` |
| [MoCo ResNet-50](https://drive.google.com/file/d/18rLcNGdteX5LwT7sv_F7HWr12HpVEzVe/view?usp=sharing) | Pretrained ResNet-50 model for MoCo-based similarity loss | `pretrained_models/moco_v2_800ep_pretrain.pt` |
| [CurricularFace](https://drive.google.com/file/d/1f4IwVa2-Bn9vWLwB-bUwm53U_MlvinAj/view?usp=sharing) | Pretrained CurricularFace model for ID similarity metrics | `pretrained_models/CurricularFace_Backbone.pth` |
| [MTCNN](https://drive.google.com/file/d/1tJ7ih-wbCO6zc3JhI_1ZGjmwXKKaPlja/view?usp=sharing) | Weights for MTCNN model for face detection and alignment | `pretrained_models/mtcnn/*.npy` |

By default, all models should be placed in the `pretrained_models` directory. Path configurations can be modified in `configs/path_configs.py`.

Sources: [README.md:128-150]()

## 5.2 License Information

The Pixel2Style2Pixel framework incorporates several external components, each with its own licensing terms. This section provides detailed information about the licenses governing each component.

```mermaid
graph TD
    subgraph "License Structure"
        pSp["pixel2style2pixel"]
        
        subgraph "MIT Licensed Components"
            StyleGAN2["StyleGAN2 Implementation<br>(rosinality)"]
            FaceModels["MTCNN, IR-SE50, ArcFace<br>(TreB1eN)"]
            CurricularFace["CurricularFace<br>(HuangYG123)"]
        end
        
        subgraph "Other Licenses"
            LPIPS["LPIPS Implementation<br>(S-aiueo32)<br>BSD 2-Clause"]
            Ranger["Ranger Optimizer<br>(lessw2020)<br>Apache License 2.0"]
            CUDA["StyleGAN2 CUDA Operations<br>Nvidia Source Code License-NC"]
        end
        
        pSp --> StyleGAN2
        pSp --> FaceModels
        pSp --> CurricularFace
        pSp --> LPIPS
        pSp --> Ranger
        pSp --> CUDA
    end
```

### Component Licenses

The pSp codebase incorporates the following components with their respective licenses:

#### MIT License

1. **StyleGAN2 Implementation**
   - Copyright (c) 2019 Kim Seonghyeon
   - GitHub: https://github.com/rosinality/stylegan2-pytorch
   - License: MIT

2. **MTCNN, IR-SE50, and ArcFace Models and Implementations**
   - Copyright (c) 2018 TreB1eN
   - GitHub: https://github.com/TreB1eN/InsightFace_Pytorch
   - License: MIT

3. **CurricularFace Model and Implementation**
   - Copyright (c) 2020 HuangYG123
   - GitHub: https://github.com/HuangYG123/CurricularFace
   - License: MIT

#### BSD 2-Clause License

4. **LPIPS Implementation**
   - Copyright (c) 2020, Sou Uchida
   - GitHub: https://github.com/S-aiueo32/lpips-pytorch
   - License: BSD 2-Clause

#### Apache License 2.0

5. **Ranger Optimizer Implementation**
   - GitHub: https://github.com/lessw2020/Ranger-Deep-Learning-Optimizer
   - License: Apache License 2.0

#### Nvidia Source Code License-NC

6. **StyleGAN2 CUDA Operations**
   - The CUDA files under `models/stylegan2/op` directory are made available under the Nvidia Source Code License-NC
   - License: https://nvlabs.github.io/stylegan2/license.html

This summary provides an overview of the licensing terms for each component. Users should consult the original license files for complete details about rights and limitations.

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_S-aiueo32](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_lessw2020](), [licenses/LICENSE_rosinality](), [README.md:452-480]()

## 5.3 Repository Structure

The pSp codebase is organized into several key directories, each serving specific functions within the framework:

```mermaid
graph TD
    Root["pixel2style2pixel"] --> Configs["configs/"]
    Root --> Criteria["criteria/"]
    Root --> Datasets["datasets/"]
    Root --> Environment["environment/"]
    Root --> Models["models/"]
    Root --> Notebook["notebook/"]
    Root --> Options["options/"]
    Root --> Scripts["scripts/"]
    Root --> Training["training/"]
    Root --> Utils["utils/"]
    
    Configs --> PathConfigs["path_configs.py<br>Define model/data paths"]
    Configs --> TransformConfigs["transforms_config.py<br>Define data transforms"]
    Configs --> DataConfigs["data_configs.py<br>Define dataset configurations"]
    
    Criteria --> LossFunctions["Loss functions<br>(LPIPS, ID, L2, etc.)"]
    
    Models --> Encoders["encoders/<br>pSp encoder implementations"]
    Models --> MTCNN["mtcnn/<br>Face detection"]
    Models --> StyleGAN2["stylegan2/<br>StyleGAN2 generator"]
    Models --> PSP["psp.py<br>Main model implementation"]
    
    Scripts --> Train["train.py<br>Main training script"]
    Scripts --> Inference["inference.py<br>Inference script"]
    Scripts --> StyleMixing["style_mixing.py<br>Style mixing script"]
    Scripts --> Metrics["Evaluation metrics scripts"]
```

### Directory Descriptions

| Directory | Description |
|-----------|-------------|
| `configs/` | Configuration files defining paths, transforms, and dataset settings |
| `criteria/` | Loss functions implementation for training |
| `datasets/` | Dataset objects and data augmentation implementations |
| `environment/` | Anaconda environment file for setup |
| `models/` | Core model implementations including encoders, StyleGAN2, and pSp |
| `notebook/` | Jupyter notebook for inference playground |
| `options/` | Command-line options for training and testing |
| `scripts/` | Running scripts for training, inference, and evaluation |
| `training/` | Training logic and optimizer implementations |
| `utils/` | Utility functions used throughout the codebase |

Sources: [README.md:432-450]()

## 5.4 Command-Line Reference

This section provides a reference for the command-line options used in the primary scripts of the pSp framework.

### Training Script Options

The main training script is located at `scripts/train.py`. Key options include:

| Option | Description | Default |
|--------|-------------|---------|
| `--dataset_type` | Type of dataset to use (e.g., ffhq_encode, ffhq_frontalize) | Required |
| `--exp_dir` | Path to save experiment outputs | Required |
| `--workers` | Number of data loading workers | 4 |
| `--batch_size` | Batch size for training | 4 |
| `--test_batch_size` | Batch size for testing | 2 |
| `--test_workers` | Number of test data loading workers | 2 |
| `--val_interval` | Validation interval | 1000 |
| `--save_interval` | Model checkpoint interval | 5000 |
| `--encoder_type` | Type of encoder to use | Required |
| `--start_from_latent_avg` | Start from latent average | False |
| `--lpips_lambda` | LPIPS loss weight | 0 |
| `--l2_lambda` | L2 loss weight | 0 |
| `--id_lambda` | ID loss weight | 0 |
| `--moco_lambda` | MoCo-based similarity loss weight | 0 |
| `--w_norm_lambda` | W-norm regularization loss weight | 0 |
| `--output_size` | Output image resolution | 1024 |

### Inference Script Options

The inference script is located at `scripts/inference.py`. Key options include:

| Option | Description | Default |
|--------|-------------|---------|
| `--exp_dir` | Path to experiment outputs | Required |
| `--checkpoint_path` | Path to model checkpoint | Required |
| `--data_path` | Path to test data | Required |
| `--test_batch_size` | Batch size for testing | 2 |
| `--test_workers` | Number of test data loading workers | 2 |
| `--couple_outputs` | Save input and output side-by-side | False |
| `--resize_outputs` | Resize outputs to 256x256 | False |
| `--latent_mask` | Latent mask for conditional generation | None |
| `--resize_factors` | Resize factor for super-resolution | None |

### Style Mixing Script Options

The style mixing script is located at `scripts/style_mixing.py`. Key options include:

| Option | Description | Default |
|--------|-------------|---------|
| `--exp_dir` | Path to experiment outputs | Required |
| `--checkpoint_path` | Path to model checkpoint | Required |
| `--data_path` | Path to test data | Required |
| `--test_batch_size` | Batch size for testing | 2 |
| `--test_workers` | Number of test data loading workers | 2 |
| `--n_images` | Number of images to test | None |
| `--n_outputs_to_generate` | Number of outputs to generate per image | 5 |
| `--latent_mask` | Latent mask for style mixing | None |
| `--mix_alpha` | Alpha value for style mixing | None |
| `--resize_outputs` | Resize outputs to 256x256 | False |

For a complete list of options and their descriptions, refer to `options/train_options.py` and `options/test_options.py`.

Sources: [README.md:187-401]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed instructions for installing and setting up the Pixel2Style2Pixel (pSp) framework on your system. It covers system requirements, dependency installation, environment configuration, and downloading pretrained models necessary to run the pSp applications.

For information about running inference or training your own models, please see [Inference System](#3) and [Training System](#2).

## System Requirements

The pSp framework has the following system requirements:

- Linux or macOS operating system
- NVIDIA GPU with CUDA and CuDNN support
- Python 2 or 3 (Python 3.6+ recommended)

While CPU-only operation might be possible with modifications, the codebase is designed and optimized for GPU execution.

Sources: [README.md:108-110]()

## Installation Process

The installation process consists of three main steps: cloning the repository, setting up the Anaconda environment, and downloading the necessary pretrained models.

```mermaid
flowchart TD
    subgraph "Installation Process"
        Clone["Clone Repository"] --> SetupEnv["Setup Anaconda Environment"]
        SetupEnv --> DownloadModels["Download Pretrained Models"]
        DownloadModels --> ConfigurePaths["Configure Path Settings"]
        ConfigurePaths --> Ready["Ready for Use"]
    end
```

Sources: [README.md:112-121]()

### 1. Clone the Repository

First, clone the GitHub repository to your local machine:

```bash
git clone https://github.com/eladrich/pixel2style2pixel.git
cd pixel2style2pixel
```

Sources: [README.md:114-117]()

### 2. Set Up the Environment

The repository provides an Anaconda environment file that includes all necessary dependencies. It's recommended to use Anaconda for managing the environment:

1. If you don't have Anaconda installed, download and install it from [https://www.anaconda.com/](https://www.anaconda.com/)
2. Create and activate the environment using the provided configuration file:

```bash
conda env create -f environment/psp_env.yaml
conda activate psp_env
```

The environment file (`psp_env.yaml`) defines all required packages for both training and inference.

Sources: [README.md:118-120]()

## Pretrained Models

The pSp framework requires several pretrained models for different applications and functionality. These models fall into two categories:

1. **pSp Models**: Complete pSp architecture models for specific applications
2. **Auxiliary Models**: Support models needed for training and evaluation

```mermaid
flowchart LR
    subgraph "Pretrained Models Structure"
        direction TB
        Models["Pretrained Models"] --> PSP["pSp Application Models"]
        Models --> Auxiliary["Auxiliary Models"]
        
        PSP --> Inversion["StyleGAN Inversion"]
        PSP --> Frontalization["Face Frontalization"]
        PSP --> Sketch["Sketch to Image"]
        PSP --> Segmentation["Segmentation to Image"]
        PSP --> SuperRes["Super Resolution"]
        PSP --> Toonify["Toonify"]
        
        Auxiliary --> StyleGAN["FFHQ StyleGAN"]
        Auxiliary --> IRSE["IR-SE50 Model"]
        Auxiliary --> MoCo["MoCo ResNet-50"]
        Auxiliary --> CurricularFace["CurricularFace Backbone"]
        Auxiliary --> MTCNN["MTCNN Face Detection"]
    end
```

Sources: [README.md:128-149]()

### pSp Application Models

These models contain the complete pSp architecture (encoder and decoder) for specific applications:

| Application | Description | Download Link |
|-------------|-------------|--------------|
| StyleGAN Inversion | Maps real images to the StyleGAN latent space | [Link](https://drive.google.com/file/d/1bMTNWkh5LArlaWSc_wa8VKyq2V42T2z0/view?usp=sharing) |
| Face Frontalization | Converts profile face images to frontal view | [Link](https://drive.google.com/file/d/1_S4THAzXb-97DbpXmanjHtXRyKxqjARv/view?usp=sharing) |
| Sketch to Image | Generates realistic faces from sketches | [Link](https://drive.google.com/file/d/1lB7wk7MwtdxL-LL4Z_T76DuCfk00aSXA/view?usp=sharing) |
| Segmentation to Image | Generates faces from segmentation maps | [Link](https://drive.google.com/file/d/1VpEKc6E6yG3xhYuZ0cq8D2_1CbT0Dstz/view?usp=sharing) |
| Super Resolution | Enhances low-resolution images | [Link](https://drive.google.com/file/d/1ZpmSXBpJ9pFEov6-jjQstAlfYbkebECu/view?usp=sharing) |
| Toonify | Transforms real faces into cartoon style | [Link](https://drive.google.com/file/d/1YKoiVuFaqdvzDP5CZaqa3k5phL-VDmyz/view) |

Sources: [README.md:132-137]()

### Auxiliary Models

These models are needed for training and evaluating pSp models:

| Model | Description | Purpose | Download Link |
|-------|-------------|---------|--------------|
| FFHQ StyleGAN | StyleGAN model pretrained on FFHQ | Base StyleGAN generator | [Link](https://drive.google.com/file/d/1EM87UquaoQmk17Q8d5kYIAHqu0dkYqdT/view?usp=sharing) |
| IR-SE50 | Pretrained face recognition model | Used for ID loss during training | [Link](https://drive.google.com/file/d/1KW7bjndL3QG3sxBbZxreGHigcCCpsDgn/view?usp=sharing) |
| MoCo ResNet-50 | Pretrained MOCOv2 model | For similarity loss on non-facial domains | [Link](https://drive.google.com/file/d/18rLcNGdteX5LwT7sv_F7HWr12HpVEzVe/view?usp=sharing) |
| CurricularFace | Pretrained face recognition model | For ID similarity metric computation | [Link](https://drive.google.com/file/d/1f4IwVa2-Bn9vWLwB-bUwm53U_MlvinAj/view?usp=sharing) |
| MTCNN | Face detection and alignment model | For ID similarity metric computation | [Link](https://drive.google.com/file/d/1tJ7ih-wbCO6zc3JhI_1ZGjmwXKKaPlja/view?usp=sharing) |

Sources: [README.md:144-149]()

## Configuring Paths

After downloading the models, you need to configure the paths in the codebase to locate them correctly. By default, the system expects all pretrained models to be stored in the `pretrained_models` directory within the repository.

The path configuration is defined in `configs/path_configs.py`. You can modify this file to point to your custom model locations if needed.

```mermaid
flowchart TD
    subgraph "Path Configuration"
        PathConfig["configs/path_configs.py"] --> ModelPaths["Model Paths"]
        PathConfig --> DatasetPaths["Dataset Paths"]
        
        ModelPaths --> StyleGANPath["stylegan_weights_path"]
        ModelPaths --> FaceRecogPath["ir_se50_weights_path"]
        ModelPaths --> MoCoPath["moco_weights_path"]
        
        DatasetPaths --> FFHQPath["ffhq_path"]
        DatasetPaths --> CelebAPath["celeba_path"]
    end
```

Sources: [README.md:150-151](), [README.md:166-170]()

### Example Path Configuration

The path configuration file allows you to specify the locations of datasets and models. Here's an example structure:

```python
# In configs/path_configs.py
dataset_paths = {
    'ffhq': '/path/to/ffhq/images256x256',
    'celeba_test': '/path/to/CelebAMask-HQ/test_img',
}

model_paths = {
    'stylegan_ffhq': '/path/to/pretrained_models/stylegan2-ffhq-config-f.pt',
    'ir_se50': '/path/to/pretrained_models/model_ir_se50.pth',
    'moco': '/path/to/pretrained_models/moco_v2_800ep_pretrain.pt',
}
```

Sources: [README.md:166-170]()

## Verifying Installation

After setting up the environment and downloading the necessary models, you can verify your installation using the provided inference notebook:

1. Launch Jupyter notebook:
   ```bash
   jupyter notebook
   ```

2. Navigate to and open `notebooks/inference_playground.ipynb`

3. Run the cells in the notebook to test basic inference functionality

The notebook will automatically download any missing pretrained models and run inference on sample images located in `notebooks/images`.

Sources: [README.md:122-126]()

## Troubleshooting Common Issues

Here are some common issues that may arise during installation:

1. **CUDA/CuDNN compatibility issues**: Ensure that your NVIDIA drivers, CUDA, and CuDNN versions are compatible with each other and with PyTorch.

2. **Missing models**: If running the inference notebook fails due to missing models, check that the model paths are correctly configured in `configs/path_configs.py`.

3. **Environment errors**: If you encounter errors related to missing packages, try updating your environment:
   ```bash
   conda env update -f environment/psp_env.yaml
   ```

Sources: [README.md:108-110]()

## Next Steps

After successful installation, you can:

1. Explore the inference notebook to understand the capabilities of pSp
2. Run inference on your own images using the command-line interface (see [Command-line Inference](#3.1))
3. Train your own pSp models for specific applications (see [Training System](#2))

Sources: [README.md:39-43]()

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [licenses/LICENSE_HuangYG123](licenses/LICENSE_HuangYG123)
- [licenses/LICENSE_S-aiueo32](licenses/LICENSE_S-aiueo32)
- [licenses/LICENSE_TreB1eN](licenses/LICENSE_TreB1eN)
- [licenses/LICENSE_lessw2020](licenses/LICENSE_lessw2020)
- [licenses/LICENSE_rosinality](licenses/LICENSE_rosinality)

</details>



## Purpose and Scope

This document provides technical details about the licensing structure of the Pixel2Style2Pixel (pSp) repository. It maps the specific licenses to corresponding code components and outlines the requirements for each license. This information is essential for developers who intend to use, modify, or redistribute components of the pSp codebase.

## License Architecture Overview

The pSp repository incorporates components under three different open source licenses: MIT License, BSD 2-Clause License, and Apache License 2.0. Each license applies to specific code components contributed by different authors.

### License Distribution Diagram

```mermaid
graph TD
    subgraph "License Structure"
        pSp["pSp Repository"]
        
        pSp --> MIT1["MIT License - TreB1eN\n(ID Loss Implementation)"]
        pSp --> MIT2["MIT License - HuangYG123\n(Encoder Architecture)"]
        pSp --> MIT3["MIT License - rosinality\n(StyleGAN2 Implementation)"]
        pSp --> BSD["BSD 2-Clause License - S-aiueo32\n(LPIPS Implementation)"]
        pSp --> Apache["Apache License 2.0 - lessw2020\n(Optimizer Implementation)"]
    end
```

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_rosinality](), [licenses/LICENSE_S-aiueo32](), [licenses/LICENSE_lessw2020]()

## Code Component to License Mapping

This diagram maps specific code files and components to their corresponding licenses:

```mermaid
graph TD
    subgraph "Code Components"
        StyleGAN["models/stylegan2/*.py\n(StyleGAN2 Generator)"]
        Encoders["models/encoders/*.py\n(pSp Encoders)"]
        IDLoss["models/id_loss.py\n(Identity Loss)"]
        LPIPS["models/lpips.py\n(LPIPS Loss)"]
        Ranger["training/ranger.py\n(Ranger Optimizer)"]
    end
    
    StyleGAN --> MIT_R["MIT License\n© 2019 Kim Seonghyeon"]
    Encoders --> MIT_H["MIT License\n© 2020 HuangYG123"]
    IDLoss --> MIT_T["MIT License\n© 2018 TreB1eN"]
    LPIPS --> BSD_S["BSD 2-Clause License\n© 2020 Sou Uchida"]
    Ranger --> Apache_L["Apache License 2.0\nlessw2020"]
```

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_rosinality](), [licenses/LICENSE_S-aiueo32](), [licenses/LICENSE_lessw2020]()

## License Requirements Summary

The following table provides a technical summary of the license requirements for each component:

| Component | File Path | License | License File | Copyright Holder | Year | Requirements |
|-----------|-----------|---------|--------------|------------------|------|--------------|
| StyleGAN2 | `models/stylegan2/*.py` | MIT | [licenses/LICENSE_rosinality]() | Kim Seonghyeon | 2019 | Copyright notice and license inclusion |
| Encoders | `models/encoders/*.py` | MIT | [licenses/LICENSE_HuangYG123]() | HuangYG123 | 2020 | Copyright notice and license inclusion |
| ID Loss | `models/id_loss.py` | MIT | [licenses/LICENSE_TreB1eN]() | TreB1eN | 2018 | Copyright notice and license inclusion |
| LPIPS | `models/lpips.py` | BSD 2-Clause | [licenses/LICENSE_S-aiueo32]() | Sou Uchida | 2020 | Copyright notice and license inclusion in source and binary forms |
| Ranger Optimizer | `training/ranger.py` | Apache 2.0 | [licenses/LICENSE_lessw2020]() | lessw2020 | - | Copyright notice, license inclusion, and state changes |

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_rosinality](), [licenses/LICENSE_S-aiueo32](), [licenses/LICENSE_lessw2020]()

## MIT License Components

The MIT License is used for three key components in the pSp repository:

1. **StyleGAN2 Implementation**
   - License: MIT License
   - Copyright: (c) 2019 Kim Seonghyeon (rosinality)
   - File path: `models/stylegan2/*.py`
   - License file: [licenses/LICENSE_rosinality]()

2. **Encoder Architectures**
   - License: MIT License
   - Copyright: (c) 2020 HuangYG123
   - File path: `models/encoders/*.py`
   - License file: [licenses/LICENSE_HuangYG123]()

3. **ID Loss Implementation**
   - License: MIT License
   - Copyright: (c) 2018 TreB1eN
   - File path: `models/id_loss.py`
   - License file: [licenses/LICENSE_TreB1eN]()

The MIT License permits users to use, copy, modify, merge, publish, distribute, sublicense, and sell the software, provided that the copyright notice and permission notice are included in all copies or substantial portions of the software.

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_rosinality]()

## BSD 2-Clause License Components

The BSD 2-Clause License applies to:

1. **LPIPS Loss Implementation**
   - License: BSD 2-Clause License
   - Copyright: (c) 2020 Sou Uchida (S-aiueo32)
   - File path: `models/lpips.py`
   - License file: [licenses/LICENSE_S-aiueo32]()

The BSD 2-Clause License allows redistribution and use in source and binary forms, with or without modification, provided that the copyright notice, list of conditions, and disclaimer are retained.

Sources: [licenses/LICENSE_S-aiueo32]()

## Apache License 2.0 Components

The Apache License 2.0 applies to:

1. **Ranger Optimizer Implementation**
   - License: Apache License 2.0
   - Copyright: lessw2020
   - File path: `training/ranger.py`
   - License file: [licenses/LICENSE_lessw2020]()

The Apache License 2.0 requires preservation of copyright, patent, trademark, and attribution notices. Modified files must carry notices stating that they were changed.

Sources: [licenses/LICENSE_lessw2020]()

## Developer Requirements

When using, modifying, or redistributing the pSp codebase, developers must adhere to the following requirements:

1. **MIT Licensed Components**:
   - Include the original copyright notice
   - Include the permission notice

2. **BSD 2-Clause Licensed Components**:
   - Include the copyright notice
   - Include the list of conditions and disclaimer in both source and binary distributions

3. **Apache 2.0 Licensed Components**:
   - Include the copyright notice
   - Include the license text
   - Document any changes made to the files
   - Preserve all notices in the source code

All license files are stored in the `licenses/` directory using the naming convention `LICENSE_[contributor]`, where `[contributor]` is the GitHub username of the contributor.

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_rosinality](), [licenses/LICENSE_S-aiueo32](), [licenses/LICENSE_lessw2020]()

## License Compatibility

The MIT License, BSD 2-Clause License, and Apache License 2.0 are all compatible open source licenses. This means developers can incorporate components under these licenses into a single project without legal conflicts. However, the specific requirements of each license must still be adhered to for the respective components.

## License File Reference

For full license terms, refer to the following files in the repository:

- MIT License (TreB1eN): [licenses/LICENSE_TreB1eN]()
- MIT License (HuangYG123): [licenses/LICENSE_HuangYG123]()
- MIT License (rosinality): [licenses/LICENSE_rosinality]()
- BSD 2-Clause License (S-aiueo32): [licenses/LICENSE_S-aiueo32]()
- Apache License 2.0 (lessw2020): [licenses/LICENSE_lessw2020]()

Sources: [licenses/LICENSE_TreB1eN](), [licenses/LICENSE_HuangYG123](), [licenses/LICENSE_rosinality](), [licenses/LICENSE_S-aiueo32](), [licenses/LICENSE_lessw2020]()