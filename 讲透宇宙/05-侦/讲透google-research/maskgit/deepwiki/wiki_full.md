# Page: MaskGIT Overview

# MaskGIT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/class-conditional-teaser-small.png](imgs/class-conditional-teaser-small.png)
- [imgs/teaser.png](imgs/teaser.png)

</details>



## Purpose and Scope

This document provides an introduction to MaskGIT (Masked Generative Image Transformer), a novel image synthesis system that uses masked modeling techniques with transformers for high-quality image generation and editing. This overview explains the core concepts, system architecture, and capabilities of MaskGIT. For detailed information about installation, see [Installation & Setup](#1.1), and for a quick introduction to using the system, see [Quick Start Guide](#1.2).

Sources: [README.md:11-12]()

## What is MaskGIT?

MaskGIT is a bidirectional transformer-based image synthesis model that generates images using an innovative non-autoregressive approach. Unlike traditional autoregressive models that generate image tokens sequentially, MaskGIT generates all tokens simultaneously and then refines them iteratively. This parallel generation approach allows for significantly faster inference while maintaining high image quality.

MaskGIT can perform both class-conditional image generation and region-based image editing. The system has been trained on ImageNet and achieves competitive FID scores for image generation at 256×256 resolution (6.06) and 512×512 resolution (7.32).

```mermaid
flowchart TD
    subgraph "MaskGIT Core Concepts"
        A["Bidirectional Transformer"] --> B["Masked Token Modeling"]
        B --> C["Parallel Token Generation"]
        C --> D["Iterative Refinement"]
        
        E["VQGAN Tokenization"] --> F["Discrete Image Tokens"]
        F --> G["Transformer Processing"]
        G --> H["Image Reconstruction"]
        
        I["Class Conditioning"] --> J["Conditional Generation"]
        K["Region Masking"] --> L["Regional Editing"]
    end
```

Sources: [README.md:11-12](), [README.md:16-24]()

## System Architecture

MaskGIT consists of two main components: a VQGAN Tokenizer and a MaskGIT Transformer. The Tokenizer converts images to and from discrete tokens, while the Transformer predicts masked tokens during training and generation.

```mermaid
graph TD
    subgraph "MaskGIT System Architecture"
        A["MaskGIT System"] --> B["VQGAN Tokenizer"]
        A --> C["MaskGIT Transformer"]
        A --> D["Parallel Decoding Module"]
        
        B --> B1["VQVAE Encoder"]
        B --> B2["Vector Quantizer"]
        B --> B3["VQVAE Decoder"]
        
        C --> C1["Bidirectional Self-Attention"]
        C --> C2["Token Embeddings"]
        C --> C3["Feed-Forward Networks"]
        
        D --> D1["Mask Scheduling"]
        D --> D2["Confidence Scoring"]
        D --> D3["Iterative Refinement"]
    end
```

### VQGAN Tokenizer

The VQGAN Tokenizer discretizes images into tokens that can be processed by the transformer. It contains:
- An encoder that downsamples the image into a feature map
- A vector quantizer that maps features to discrete tokens from a learned codebook
- A decoder that reconstructs the image from the tokenized representation

The tokenizer achieves low reconstruction FIDs of 2.28 for 256×256 images and 1.97 for 512×512 images.

For more details, see [VQGAN Tokenizer](#2.1).

### MaskGIT Transformer

The transformer model processes the discrete tokens and is trained using a masked modeling objective:
- During training, random tokens in the image are masked
- The model learns to predict the original tokens using bidirectional attention
- The model is conditioned on class labels for class-conditional generation

For more details, see [MaskGIT Transformer](#2.2).

### Parallel Decoding Process

The parallel decoding algorithm is a key innovation in MaskGIT:

```mermaid
flowchart TD
    A["Initialize with all masked tokens"] --> B["Predict all tokens simultaneously"]
    B --> C["Calculate confidence scores"]
    C --> D["Keep high-confidence tokens"]
    D --> E["Mask low-confidence tokens"]
    E --> F["Predict masked tokens again"]
    F --> |"Repeat for T iterations"| C
    
    G["Mask schedule controls \n masking ratio per iteration"] --> E
```

For each iteration:
1. The transformer predicts all currently masked tokens
2. Tokens are ranked by confidence (probability)
3. High-confidence tokens are kept, low-confidence tokens are re-masked
4. The ratio of masked tokens decreases over time according to a schedule (typically cosine)

This approach allows for fast generation while maintaining coherence across the image. For more details, see [Parallel Decoding](#2.3).

Sources: [README.md:16-24]()

## Core Capabilities

### Class-Conditional Image Generation

MaskGIT can generate diverse, high-quality images conditioned on class labels from ImageNet.

```mermaid
flowchart LR
    A["Class Label"] --> B["Create Input Tokens"]
    B --> C["Initialize All-Mask Tokens"]
    C --> D["Parallel Decoding Process"]
    D --> E["Final Token Sequence"]
    E --> F["VQGAN Decoder"]
    F --> G["Generated Image"]
```

The generation process:
1. The class label is embedded and provided as conditioning
2. All image tokens start as mask tokens
3. The parallel decoding algorithm progressively fills in tokens
4. The final token sequence is converted back to an image using the VQGAN decoder

For detailed usage and examples, see [Class-Conditional Image Generation](#3).

Sources: [README.md:16-24](), [README.md:25-27]()

### Region-Based Image Editing

MaskGIT can edit specific regions of an image while maintaining coherence with the unedited portions.

```mermaid
flowchart LR
    A["Input Image"] --> B["VQGAN Encoder + Quantizer"]
    B --> C["Image Tokens"]
    
    D["Region Mask"] --> E["Mask Selected Tokens"]
    C --> E
    
    F["Target Class"] --> G["Class Conditioning"]
    
    E --> H["Parallel Decoding of Masked Region"]
    G --> H
    
    H --> I["Updated Tokens"]
    I --> J["VQGAN Decoder"]
    J --> K["Edited Image"]
```

The editing process:
1. The input image is encoded into tokens
2. Tokens corresponding to the region to be edited are masked
3. The transformer generates new tokens for the masked region, conditioned on the target class
4. The updated tokens are decoded back into an image

For detailed usage and examples, see [Image Editing](#4).

Sources: [README.md:25-27]()

## Implementation Details

MaskGIT is implemented in JAX, a high-performance numerical computing library. The codebase provides:

- Pre-trained tokenizer models for 256×256 and 512×512 resolutions
- Pre-trained MaskGIT transformer models for class-conditional generation
- A demo Colab notebook for trying out generation and editing capabilities
- (Future) Training code for customizing models

The system uses a configuration-based approach for defining model architectures and training parameters. For more information on implementation specifics, see the following pages:
- [System Architecture](#2)
- [Configuration System](#5)
- [Implementation Details](#6)

Sources: [README.md:14-27]()

## Research Background

MaskGIT was introduced in the CVPR 2022 paper "MaskGIT: Masked Generative Image Transformer" by Huiwen Chang, Han Zhang, Lu Jiang, Ce Liu, and William T. Freeman. The paper demonstrates state-of-the-art results for non-autoregressive image generation.

Sources: [README.md:2-7](), [README.md:34-43]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing MaskGIT (Masked Generative Image Transformer) and setting up the required environment. For getting started with using MaskGIT once installed, refer to the [Quick Start Guide](#1.2).

## Prerequisites

Before installing MaskGIT, ensure your system meets the following requirements:

- Python 3.7 or higher
- Sufficient disk space for the code repository and pretrained models
- For optimal performance: CUDA-compatible GPU with at least 8GB VRAM

## Installation Options

There are two primary ways to use MaskGIT:

1. **Google Colab (No Installation Required)**
2. **Local Installation**

Let's explore each option in detail.

### Option 1: Google Colab

The simplest way to try MaskGIT without any local installation is through the provided Google Colab notebook.

```mermaid
flowchart LR
    A["Access Colab"] --> B["Open MaskGIT Demo Notebook"]
    B --> C["Run the cells"]
    C --> D["Use MaskGIT"]
```

1. Open the [Demo Colab](https://colab.research.google.com/github/google-research/maskgit/blob/main/MaskGIT_demo.ipynb) mentioned in the README
2. The notebook comes with all dependencies pre-configured
3. Run the cells to experiment with class-conditional generation and image editing

Sources: [README.md:7-7](), [README.md:25-25]()

### Option 2: Local Installation

For users who want to run MaskGIT on their own machines, follow these steps:

#### 1. Clone the Repository

```bash
git clone https://github.com/google-research/maskgit.git
cd maskgit
```

#### 2. Install Dependencies

MaskGIT requires several specific dependencies as listed in the `requirements.txt` file:

```bash
pip install -r requirements.txt
```

This will install the following packages:
- numpy (≥1.21.5)
- tensorflow (2.8.0)
- matplotlib (3.2.2)
- jax (≥0.3.4)
- flax (≥0.4.1)

For GPU acceleration, ensure you have compatible CUDA drivers installed for TensorFlow 2.8.0 and JAX.

Sources: [requirements.txt:1-6]()

## Dependency Structure

The following diagram illustrates the relationship between MaskGIT components and their dependencies:

```mermaid
graph TD
    subgraph "MaskGIT System"
        MaskGIT["MaskGIT Library"]
        TokenizerModel["VQGAN Tokenizer Models"]
        TransformerModel["MaskGIT Transformer Models"]
    end

    subgraph "Dependencies"
        NumPy["numpy (≥1.21.5)"]
        TensorFlow["tensorflow (2.8.0)"]
        JAX["jax (≥0.3.4)"]
        Flax["flax (≥0.4.1)"]
        Matplotlib["matplotlib (3.2.2)"]
    end

    MaskGIT --> NumPy
    MaskGIT --> TensorFlow
    MaskGIT --> JAX
    MaskGIT --> Flax
    MaskGIT --> Matplotlib
    MaskGIT --> TokenizerModel
    MaskGIT --> TransformerModel
```

Sources: [requirements.txt:1-6](), [README.md:14-23]()

## Downloading Pretrained Models

MaskGIT provides pretrained models for both tokenization and transformer components at different resolutions:

| Component | Resolution | Checkpoint Link | Purpose |
|-----------|------------|----------------|---------|
| Tokenizer | 256 x 256 | [checkpoint](https://storage.googleapis.com/maskgit-public/checkpoints/tokenizer_imagenet256_checkpoint) | Image tokenization |
| Tokenizer | 512 x 512 | [checkpoint](https://storage.googleapis.com/maskgit-public/checkpoints/tokenizer_imagenet512_checkpoint) | Higher resolution tokenization |
| MaskGIT Transformer | 256 x 256 | [checkpoint](https://storage.googleapis.com/maskgit-public/checkpoints/maskgit_imagenet256_checkpoint) | Token prediction |
| MaskGIT Transformer | 512 x 512 | [checkpoint](https://storage.googleapis.com/maskgit-public/checkpoints/maskgit_imagenet512_checkpoint) | Higher resolution prediction |

To download these models for local use:

```bash
mkdir -p checkpoints
wget https://storage.googleapis.com/maskgit-public/checkpoints/tokenizer_imagenet256_checkpoint -O checkpoints/tokenizer_imagenet256_checkpoint
wget https://storage.googleapis.com/maskgit-public/checkpoints/maskgit_imagenet256_checkpoint -O checkpoints/maskgit_imagenet256_checkpoint
```

For 512x512 resolution models, use the corresponding links.

Sources: [README.md:16-23]()

## Complete Installation Workflow

The following diagram illustrates the complete installation and setup process:

```mermaid
flowchart TD
    Start["Start Installation"] --> Choice{"Choose Installation Method"}
    
    Choice --> Colab["Google Colab"]
    Choice --> Local["Local Installation"]
    
    Colab --> OpenNotebook["Open Demo Notebook"]
    OpenNotebook --> RunCells["Run Notebook Cells"]
    RunCells --> Ready["Ready to Use"]
    
    Local --> CloneRepo["Clone Repository: 
    git clone https://github.com/google-research/maskgit.git"]
    CloneRepo --> InstallDeps["Install Dependencies: 
    pip install -r requirements.txt"]
    InstallDeps --> DownloadModels["Download Pretrained Models"]
    DownloadModels --> Ready
```

Sources: [README.md:7-25](), [requirements.txt:1-6]()

## Verifying Installation

To verify your installation is working correctly, you can run the following test code:

```python
import jax
import flax
import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt

# Check available devices
print("JAX devices:", jax.devices())
print("TensorFlow GPUs:", tf.config.list_physical_devices('GPU'))

# Print package versions
print("JAX version:", jax.__version__)
print("Flax version:", flax.__version__)
print("TensorFlow version:", tf.__version__)
print("NumPy version:", np.__version__)
```

## Troubleshooting

### Common Issues

1. **JAX GPU support not working**
   - Ensure your CUDA toolkit and cuDNN versions are compatible with JAX
   - Check that your GPU is recognized using `nvidia-smi`

2. **Import errors**
   - Verify all dependencies are installed with the correct versions
   - Try creating a fresh virtual environment

3. **Model download failures**
   - Try downloading through a browser if wget fails
   - Ensure you have sufficient disk space

## Next Steps

Once you have successfully installed MaskGIT and configured your environment, proceed to the [Quick Start Guide](#1.2) to learn how to:

1. Generate images with class conditioning
2. Perform region-based image editing
3. Customize the generation process

Sources: [README.md:25-27]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)
- [README.md](README.md)

</details>



This guide provides step-by-step instructions for getting started with MaskGIT for class-conditional image generation and region-based image editing. For an overview of MaskGIT's architecture and theory, see [MaskGIT Overview](#1) and [System Architecture](#2).

## Environment Setup

MaskGIT requires JAX, Flax, and a few other dependencies to run. The system can be run on Google Colab with GPU acceleration enabled for optimal performance.

```mermaid
flowchart LR
    A["Install Dependencies"] --> B["Clone Repository"]
    B --> C["Import MaskGIT Modules"]
    C --> D["Download Pretrained Models"]
    D --> E["Initialize Generators"]
    E --> F["Generate or Edit Images"]
```

Sources: [MaskGIT_demo.ipynb:47-57](), [MaskGIT_demo.ipynb:69-79](), [MaskGIT_demo.ipynb:91-108]()

### Installation Steps

1. Install the required Python packages:

```python
%pip install jax flax
%pip install numpy tensorflow matplotlib ml_collections
```

2. Clone the repository:

```python
!git clone https://github.com/google-research/maskgit.git
%cd maskgit
```

3. Import the necessary modules:

```python
import numpy as np
import jax
import jax.numpy as jnp
import os
from maskgit.utils import visualize_images, read_image_from_url, draw_image_with_bbox, Bbox
from maskgit.inference import ImageNet_class_conditional_generator
```

Sources: [MaskGIT_demo.ipynb:47-79](), [MaskGIT_demo.ipynb:91-108]()

## Downloading Pretrained Models

MaskGIT provides pretrained models for both tokenization and transformer-based generation at 256×256 and 512×512 resolutions.

### Available Models

| Model Type | Resolution | Purpose |
|------------|------------|---------|
| Tokenizer | 256×256 | Converts images to/from discrete tokens |
| Tokenizer | 512×512 | Converts images to/from discrete tokens (higher resolution) |
| MaskGIT Transformer | 256×256 | Generates class-conditional images |
| MaskGIT Transformer | 512×512 | Generates class-conditional images (higher resolution) |

### Downloading Code

```python
!mkdir -p checkpoints/

models_to_download = itertools.product( 
    *[ ["maskgit", "tokenizer"], [256, 512] ])

for (type_, resolution) in models_to_download:
  canonical_path = ImageNet_class_conditional_generator.checkpoint_canonical_path(type_, resolution)
  if os.path.isfile(canonical_path):
    print(f"Checkpoint for {resolution} {type_} already exists, not downloading again")
  else:
    source_url = f'https://storage.googleapis.com/maskgit-public/checkpoints/{type_}_imagenet{resolution}_checkpoint'
    !wget {source_url} -O {canonical_path}
```

Sources: [MaskGIT_demo.ipynb:124-136](), [README.md:16-24]()

## Initializing Generators

Before generating or editing images, you need to initialize the generators and set the run mode.

```python
generator_256 = ImageNet_class_conditional_generator(image_size=256)
generator_512 = ImageNet_class_conditional_generator(image_size=512)
arbitrary_seed = 42
rng = jax.random.PRNGKey(arbitrary_seed) 

run_mode = 'normal'  # Options: 'normal' or 'pmap'

p_generate_256_samples = generator_256.p_generate_samples()
p_edit_512_samples = generator_512.p_edit_samples()
```

**Run Mode Options:**
- `normal`: Standard execution mode, suitable for most hardware.
- `pmap`: Parallelized execution using `jax.pmap`, offering significant speedup on compatible hardware (TPUs, high-memory GPUs).

Sources: [MaskGIT_demo.ipynb:168-176]()

## Class-Conditional Image Generation

MaskGIT can generate high-quality images based on ImageNet class labels. The following diagram shows the generation pipeline and its corresponding code entities:

```mermaid
flowchart LR
    A["Select ImageNet Class Label"] --> B["create_input_tokens_normal()"]
    B --> C["generate_samples()"]
    C --> D["Parallel Token Decoding"]
    D --> E["visualize_images()"]
    
    subgraph "Code Entities"
        B
        C
        E
    end
    
    subgraph "Internal Process"
        D
    end
```

**Generation Pipeline Diagram**

Sources: [MaskGIT_demo.ipynb:205-211](), [MaskGIT_demo.ipynb:222-247]()

### Generation Steps

1. Select an ImageNet class label:

```python
category = "90) lorikeet"  # Select from 1000 ImageNet classes
label = int(category.split(')')[0])

# Create input tokens based on the chosen label
input_tokens = generator_256.create_input_tokens_normal(label)
pmap_input_tokens = generator_256.pmap_input_tokens(input_tokens)
```

2. Generate images:

```python
image_size = 256  # Default resolution for generation examples

rng, sample_rng = jax.random.split(rng)

if run_mode == 'normal':
    results = generator_256.generate_samples(input_tokens, sample_rng)
elif run_mode == 'pmap':
    sample_rngs = jax.random.split(sample_rng, jax.local_device_count())
    results = p_generate_256_samples(pmap_input_tokens, sample_rngs)
    results = results.reshape([-1, image_size, image_size, 3])

# Visualize the generated images
visualize_images(results, title='results')
```

The generation process typically produces a batch of 8 images. On a V80 GPU, generation takes approximately 25 seconds for 256×256 images and 75 seconds for 512×512 images in 'normal' mode.

Sources: [MaskGIT_demo.ipynb:205-247]()

## Region-Based Image Editing

MaskGIT also supports editing specific regions of an image by replacing them with content matching a target class. The following diagram shows the editing pipeline and its corresponding code entities:

```mermaid
flowchart LR
    A["Input Image"] --> B["read_image_from_url()"]
    C["Bounding Box"] --> D["Bbox()"]
    E["Target Class"] --> F
    
    B --> G["draw_image_with_bbox()"]
    D --> G
    
    B --> F["create_latent_mask_and_input_tokens_for_image_editing()"]
    D --> F
    E --> F
    
    F --> H["generate_samples()"]
    H --> I["composite_outputs()"]
    I --> J["visualize_images()"]
    
    subgraph "Code Entities"
        B
        D
        F
        H
        I
        J
    end
```

**Editing Pipeline Diagram**

Sources: [MaskGIT_demo.ipynb:284-300](), [MaskGIT_demo.ipynb:312-336]()

### Editing Steps

1. Select a target class and define the region to edit:

```python
category = "345) ox"  # Select from 1000 ImageNet classes
label = int(category.split(')')[0])

image_size = 512  # Higher resolution for editing examples

# Define the bounding box as "top_left_y_top_left_x_height_width"
bbox_top_left_height_width = '128_64_256_288'
img_url = 'https://storage.googleapis.com/maskgit-public/imgs/class_cond_input_1.png'

bbox = Bbox(bbox_top_left_height_width)
```

2. Load and prepare the image:

```python
# Load the input image
image = read_image_from_url(
    img_url, 
    height=image_size, 
    width=image_size)

# Visualize the image with the bounding box
draw_image_with_bbox(image, bbox)

# Prepare for editing
latent_mask, input_tokens = generator_512.create_latent_mask_and_input_tokens_for_image_editing(
    image, bbox, label)
pmap_input_tokens = generator_512.pmap_input_tokens(input_tokens)
```

3. Edit the image:

```python
rng, sample_rng = jax.random.split(rng)

if run_mode == 'normal':
    results = generator_512.generate_samples(
        input_tokens, 
        sample_rng, 
        start_iter=2, 
        num_iterations=12)
elif run_mode == 'pmap':
    sample_rngs = jax.random.split(sample_rng, jax.local_device_count())
    results = p_edit_512_samples(pmap_input_tokens, sample_rngs)
    results = results.reshape([-1, image_size, image_size, 3])

# Composite the edited region with the original image
composite_images = generator_512.composite_outputs(image, latent_mask, results)

# Visualize the results
visualize_images(composite_images, title='outputs')
```

The editing process generates multiple variations of the edited image.

Sources: [MaskGIT_demo.ipynb:267-341]()

## Under the Hood: MaskGIT's Generation Process

Understanding how MaskGIT generates images can help you optimize your usage:

```mermaid
flowchart TD
    A["Initialize with Masked Tokens"] --> B["Initial Step t=0"]
    B --> C["Predict All Tokens in Parallel"]
    C --> D["Score Token Confidences"]
    D --> E["Keep High-Confidence Tokens"]
    E --> F["Mask Low-Confidence Tokens"]
    F --> G["Next Step t+1"]
    G --> C
    
    H["Mask Schedule"] --> F
    
    I["VQGAN Decoder"] --> J["Render Final Image"]
    G --> |"When Complete"| I
```

**MaskGIT Parallel Decoding Process**

Unlike autoregressive models that generate one token at a time, MaskGIT:
1. Predicts all tokens simultaneously in each iteration
2. Keeps high-confidence predictions
3. Re-predicts low-confidence tokens in the next iteration
4. Follows a mask schedule that gradually decreases the number of masked tokens

This parallel decoding approach enables faster generation while maintaining high quality.

Sources: [MaskGIT_demo.ipynb:222-241]()

## Running the Complete Demo

For a full interactive experience, you can run the complete MaskGIT demo notebook in Google Colab:

1. Open the [demo notebook](https://colab.research.google.com/github/google-research/maskgit/blob/main/MaskGIT_demo.ipynb)
2. Make sure to select a GPU runtime (Runtime > Change runtime type > Hardware accelerator > GPU)
3. Run the cells in order to explore both generation and editing capabilities

Sources: [MaskGIT_demo.ipynb:22-35](), [README.md:7]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maskgit/inference.py](maskgit/inference.py)

</details>



## Purpose and Scope

This document provides an overview of MaskGIT's system architecture, explaining the key components and their interactions. It describes the high-level structure of MaskGIT, the data flow for generation and editing tasks, and how the system is implemented in code. For detailed information about specific components, see [VQGAN Tokenizer](#2.1), [MaskGIT Transformer](#2.2), and [Parallel Decoding](#2.3).

Sources: [README.md:11-12]()

## High-Level System Architecture

MaskGIT is a novel image synthesis system that uses a bidirectional transformer decoder to generate and edit images in a non-autoregressive manner. The system consists of three primary components that work together to enable class-conditional image generation and region-based image editing.

```mermaid
graph TD
    MaskGIT["MaskGIT System"] --> Tokenizer["VQGAN Tokenizer"]
    MaskGIT --> Transformer["MaskGIT Transformer"]
    MaskGIT --> ParallelDecode["Parallel Decoding"]
    
    Tokenizer --> VQVAEEncoder["VQVAE Encoder"]
    Tokenizer --> VQVAEDecoder["VQVAE Decoder"]
    Tokenizer --> VQ["Vector Quantizer"]
    
    Transformer --> TransformerModel["Bidirectional Transformer"]
    Transformer --> MaskModeling["Masked Token Modeling"]
    
    ParallelDecode --> MaskSchedule["Mask Scheduling"]
    ParallelDecode --> TokenConfidence["Token Confidence Scoring"]
    
    Generator["ImageNet_class_conditional_generator"] --> Tokenizer
    Generator --> Transformer
    Generator --> ParallelDecode
```

The core system is implemented in the `ImageNet_class_conditional_generator` class, which orchestrates the interactions between these components during both training and inference.

Sources: [README.md:11-12](), [maskgit/inference.py:36-133]()

## Key Components

### VQGAN Tokenizer

The VQGAN Tokenizer converts images to and from discrete tokens. It consists of:

- A VQVAE encoder that downsamples images into latent representations
- A vector quantizer that maps continuous latent vectors to discrete codes
- A VQVAE decoder that reconstructs images from discrete tokens

In code, this is implemented as the `VQVAE` class, which is instantiated in the `ImageNet_class_conditional_generator` as `tokenizer_model`.

Sources: [maskgit/inference.py:46]()

### MaskGIT Transformer

The MaskGIT Transformer is a bidirectional transformer model that predicts masked tokens based on unmasked context. It consists of:

- Token embeddings for both image tokens and class tokens
- Multiple transformer layers with self-attention mechanisms
- A prediction head for token classification

In code, this is implemented as the `Transformer` class, which is instantiated in the `ImageNet_class_conditional_generator` as `transformer_model`.

Sources: [maskgit/inference.py:52-60]()

### Parallel Decoding

The Parallel Decoding module implements MaskGIT's non-autoregressive generation algorithm. It enables the model to generate all tokens simultaneously and then iteratively refine them. Key components include:

- A mask scheduling algorithm that controls the rate of token refinement
- A token confidence scoring mechanism to determine which tokens to keep or mask
- An iterative decoding process that progressively refines the image

In code, this is implemented through the `parallel_decode.decode` function, which is called in the `generate_samples` method.

Sources: [maskgit/inference.py:74-89]()

## Data Flow Architecture

### Class-Conditional Image Generation

```mermaid
flowchart LR
    ClassLabel["Class Label"] --> InputTokens["create_input_tokens_normal()"]
    InputTokens --> MaskedTokens["Initial Masked Tokens"]
    MaskedTokens --> ParallelDecode["parallel_decode.decode()"]
    ParallelDecode --> TokensToLogits["tokens_to_logits()"]
    TokensToLogits --> TransformerModel["transformer_model.apply()"]
    TransformerModel --> TokenPredictions["Token Predictions"]
    TokenPredictions --> ParallelDecode
    ParallelDecode --> GeneratedTokens["Generated Tokens"]
    GeneratedTokens --> TokenizerDecode["tokenizer_model.decode_from_indices()"]
    TokenizerDecode --> GeneratedImage["Generated Image"]
```

For class-conditional generation, the process starts with a class label that is converted to input tokens through the `create_input_tokens_normal` method. These tokens serve as the conditioning signal for the transformer. All image tokens are initially masked, and the parallel decoding process iteratively refines them until a complete image is generated.

Sources: [maskgit/inference.py:74-97](), [maskgit/inference.py:99-108]()

### Region-Based Image Editing

```mermaid
flowchart LR
    InputImage["Input Image"] --> TokenizerEncode["tokenizer_model.encode_to_indices()"]
    TokenizerEncode --> ImageTokens["Image Tokens"]
    
    BBox["Bounding Box"] --> LatentMask["Latent Mask Creation"]
    TargetLabel["Target Class"] --> LabelTokens["Label Tokens"]
    
    ImageTokens --> MaskedTokens["Masked Image Tokens"]
    LatentMask --> MaskedTokens
    
    MaskedTokens --> InputTokens["Input Tokens"]
    LabelTokens --> InputTokens
    
    InputTokens --> ParallelDecode["parallel_decode.decode()"]
    ParallelDecode --> GeneratedTokens["Generated Tokens"]
    GeneratedTokens --> TokenizerDecode["tokenizer_model.decode_from_indices()"]
    TokenizerDecode --> RegionOutput["Region Output"]
    
    RegionOutput --> Composite["composite_outputs()"]
    InputImage --> Composite
    LatentMask --> Composite
    Composite --> FinalImage["Edited Image"]
```

For region-based editing, an input image is first encoded into tokens using the VQGAN encoder. Then, tokens in the region specified by a bounding box are masked. The parallel decoding process regenerates these masked tokens conditioned on the target class label, and the result is composited with the original image to create the final edited image.

Sources: [maskgit/inference.py:137-172]()

## Component Interactions During Inference

```mermaid
sequenceDiagram
    participant Client
    participant Generator as "ImageNet_class_conditional_generator"
    participant Transformer as "transformer_model"
    participant Tokenizer as "tokenizer_model"
    participant ParallelDecode as "parallel_decode.decode"
    
    Client->>Generator: create_input_tokens_normal(label)
    Generator->>Client: input_tokens
    
    Client->>Generator: generate_samples(input_tokens, rng)
    Generator->>ParallelDecode: decode(input_tokens, rng, tokens_to_logits)
    
    loop For each iteration
        ParallelDecode->>Transformer: tokens_to_logits(tokens)
        Transformer->>ParallelDecode: token logits
        ParallelDecode->>ParallelDecode: Select tokens to keep/mask
    end
    
    ParallelDecode->>Generator: output_tokens
    Generator->>Tokenizer: decode_from_indices(output_tokens)
    Tokenizer->>Generator: generated_images
    Generator->>Client: generated_images
```

During inference, the `ImageNet_class_conditional_generator` class coordinates the interactions between components. The client provides a class label, which is converted to input tokens. These tokens are passed to the parallel decoding process, which iteratively refines them using the transformer model. The final tokens are then decoded into an image using the VQGAN decoder.

Sources: [maskgit/inference.py:74-97]()

## Implementation Details

### Configuration System

MaskGIT uses a configuration system to define model parameters and training settings. The main configuration is defined in `maskgit_class_cond_config.py` and includes parameters for:

- Image size (256×256 or 512×512)
- Batch size
- VQGAN tokenizer settings
- Transformer architecture settings
- Sampling parameters

The configuration is loaded and used to initialize the models in the `ImageNet_class_conditional_generator` class.

```mermaid
graph TD
    Config["maskgit_class_cond_config"] --> GeneratorConfig["Generator Configuration"]
    GeneratorConfig --> TokenizerConfig["Tokenizer Configuration"]
    GeneratorConfig --> TransformerConfig["Transformer Configuration"]
    GeneratorConfig --> ParallelDecodeConfig["Parallel Decode Configuration"]
    
    TokenizerConfig --> TokenizerParams["VQVAE Parameters:<br>- codebook_size<br>- image_size"]
    TransformerConfig --> TransformerParams["Transformer Parameters:<br>- num_layers<br>- num_heads<br>- hidden_size<br>- mask_token_id"]
    ParallelDecodeConfig --> DecodeParams["Decode Parameters:<br>- num_iterations<br>- choice_temperature"]
```

Sources: [maskgit/inference.py:40-63]()

### Checkpoints and Loading

MaskGIT relies on pre-trained models for both the VQGAN tokenizer and the transformer. These models are loaded from checkpoints:

1. The tokenizer checkpoint contains the weights for the VQVAE encoder, decoder, and vector quantizer
2. The transformer checkpoint contains the weights for the bidirectional transformer model

The `ImageNet_class_conditional_generator` class loads these checkpoints in its initialization method using the `restore_from_path` utility.

Sources: [maskgit/inference.py:66-72]()

## Conclusion

The MaskGIT system architecture provides a powerful framework for class-conditional image generation and region-based image editing. The combination of a VQGAN tokenizer, a bidirectional transformer, and a parallel decoding algorithm enables efficient and high-quality image synthesis. The design allows for both flexibility in use cases and scalability to different image resolutions.

For more detailed information about specific components, refer to the dedicated pages on [VQGAN Tokenizer](#2.1), [MaskGIT Transformer](#2.2), and [Parallel Decoding](#2.3).

---

# Page: VQGAN Tokenizer

# VQGAN Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/configs/vqgan_config.py](maskgit/configs/vqgan_config.py)
- [maskgit/nets/vqgan_tokenizer.py](maskgit/nets/vqgan_tokenizer.py)

</details>



## Purpose and Overview

The VQGAN Tokenizer is a critical component within the MaskGIT system that converts images to and from discrete tokens. This tokenization process serves as the foundation for the masked image modeling approach in MaskGIT, where images are represented as sequences of discrete tokens that can be predicted by a transformer model. For information about the transformer model that predicts these tokens, see [MaskGIT Transformer](#2.2).

The tokenizer is based on Vector Quantized GAN (VQGAN) architecture, reimplementing the approach from the [VQGAN paper](https://arxiv.org/abs/2012.09841) with specific modifications to enhance performance, such as removing non-local layers for faster processing.

Sources: [maskgit/nets/vqgan_tokenizer.py:15-19]()

## Architecture

The VQGAN Tokenizer consists of three primary components:

1. **Encoder**: Transforms images into continuous latent representations
2. **Vector Quantizer**: Discretizes the continuous representations into tokens from a learned codebook
3. **Decoder**: Reconstructs images from the quantized representations

```mermaid
flowchart LR
    subgraph "VQGAN Tokenizer"
        direction TB
        I["Input Image"] --> E["Encoder"]
        E --> L["Latent Features"]
        L --> Q["Vector Quantizer"]
        Q --> QF["Quantized Features"]
        Q --- CB["Codebook\n(1024 entries)"]
        Q --> IND["Token Indices"]
        QF --> D["Decoder"]
        D --> O["Output Image"]
    end
    
    IND --> T["To MaskGIT\nTransformer"]
    T --> PI["Predicted Indices"]
    PI --> Q
```

Sources: [maskgit/nets/vqgan_tokenizer.py:277-342]()

## Components

### VQVAE

The `VQVAE` class serves as the main container for the tokenizer's components, coordinating their interaction and exposing the tokenization and detokenization APIs.

```mermaid
classDiagram
    class VQVAE {
        +config: ConfigDict
        +train: bool
        +dtype: jnp.dtype
        +encoder: Encoder
        +decoder: Decoder
        +quantizer: VectorQuantizer or GumbelVQ
        +encode(input_dict): tuple
        +decode(x): jnp.ndarray
        +encode_to_indices(inputs): jnp.ndarray
        +decode_from_indices(inputs): jnp.ndarray
    }
    VQVAE --> Encoder
    VQVAE --> Decoder
    VQVAE --> VectorQuantizer
    VQVAE --> GumbelVQ
    
    class Encoder {
        +config: ConfigDict
        +filters: int
        +num_res_blocks: int
        +channel_multipliers: list
        +embedding_dim: int
        +__call__(x): jnp.ndarray
    }
    
    class Decoder {
        +config: ConfigDict
        +filters: int
        +num_res_blocks: int
        +channel_multipliers: list
        +output_dim: int
        +__call__(x): jnp.ndarray
    }
    
    class VectorQuantizer {
        +config: ConfigDict
        +train: bool
        +__call__(x): tuple
        +quantize(z): jnp.ndarray
        +decode_ids(ids): jnp.ndarray
    }
    
    class GumbelVQ {
        +config: ConfigDict
        +train: bool
        +__call__(x, tau): tuple
        +quantize(z): jnp.ndarray
        +decode_ids(ids): jnp.ndarray
    }
```

The VQVAE exposes key methods:
- `encode`: Processes an input image through the encoder and quantizer
- `decode`: Processes quantized features through the decoder to produce an image
- `encode_to_indices`: A convenience method that returns only the discrete token indices
- `decode_from_indices`: A convenience method that reconstructs an image directly from token indices

Sources: [maskgit/nets/vqgan_tokenizer.py:277-342]()

### Encoder

The Encoder transforms input images into continuous latent representations. It consists of a series of residual blocks with progressive downsampling.

```mermaid
flowchart TD
    I["Input Image"] --> C1["Initial Convolution\n(3×3, filters)"]
    C1 --> B1["Residual Blocks\n(×num_res_blocks)"]
    
    subgraph "For each channel multiplier"
        B1 --> B2["Residual Blocks\n(×num_res_blocks)"]
        B2 --> DS["Downsample\n(factor of 2)"]
    end
    
    DS --> B3["Final Residual Blocks\n(×num_res_blocks)"]
    B3 --> N["Normalization"]
    N --> A["Activation"]
    A --> C2["1×1 Convolution\n(embedding_dim)"]
    C2 --> O["Output Features"]
```

Key properties of the Encoder:
- Uses residual blocks for feature extraction
- Progressively increases feature channels according to `channel_multipliers`
- Reduces spatial dimensions through downsampling
- Final output dimension is controlled by `embedding_dim`

Sources: [maskgit/nets/vqgan_tokenizer.py:63-112](), [maskgit/nets/vqgan_tokenizer.py:31-60]()

### Vector Quantizer

The Vector Quantizer transforms continuous latent features into discrete tokens using a learned codebook.

```mermaid
flowchart TD
    I["Input Features\nShape: B×H×W×C"] --> D["Compute Distances\nto Codebook Entries"]
    D --> M["Find Nearest\nCodebook Entry"]
    M --> IND["Discrete Indices\nShape: B×H×W"]
    IND --> OH["One-Hot Encoding\nShape: B×H×W×codebook_size"]
    OH --> Q["Quantized Features\nShape: B×H×W×C"]
    
    CB["Codebook\nShape: codebook_size×C"] --> D
    CB --> Q
    
    subgraph "Training Only"
        Q --> SG1["Stop Gradient"]
        I --> SG2["Stop Gradient"]
        SG1 --> CL["Commitment Loss"]
        SG2 --> QL["Quantization Loss"]
        D --> EL["Entropy Loss"]
        CL --> L["Total Loss"]
        QL --> L
        EL --> L
    end
```

Key aspects of the Vector Quantizer:
- Maintains a codebook of learned embedding vectors
- For each spatial position in the input features, finds the nearest codebook entry
- Returns both the quantized features and the discrete indices
- During training, applies commitment and quantization losses to ensure the encoder outputs are close to valid codebook entries
- Optionally applies entropy loss to encourage uniform usage of the codebook

The system also supports an alternative quantization approach called GumbelVQ that uses the Gumbel-Softmax trick during training for improved discretization.

Sources: [maskgit/nets/vqgan_tokenizer.py:165-229](), [maskgit/nets/vqgan_tokenizer.py:231-274]()

### Decoder

The Decoder reconstructs images from quantized features, essentially reversing the encoding process.

```mermaid
flowchart TD
    I["Quantized Features"] --> C1["Initial Convolution\n(3×3, filters)"]
    C1 --> B1["Residual Blocks\n(×num_res_blocks)"]
    
    subgraph "For each channel multiplier (reversed)"
        B1 --> B2["Residual Blocks\n(×num_res_blocks)"]
        B2 --> US["Upsample\n(factor of 2)"]
        US --> C2["Convolution\n(3×3, filters)"]
    end
    
    C2 --> N["Normalization"]
    N --> A["Activation"]
    A --> C3["Final Convolution\n(3×3, output_dim)"]
    C3 --> O["Output Image"]
```

Key properties of the Decoder:
- Mirror structure to the Encoder but with upsampling instead of downsampling
- Processes features through residual blocks
- Progressively decreases feature channels
- Final convolution produces the output image with `output_dim` channels (typically 3 for RGB)

Sources: [maskgit/nets/vqgan_tokenizer.py:115-162](), [maskgit/nets/vqgan_tokenizer.py:31-60]()

## Configuration

The VQGAN Tokenizer is highly configurable through the configuration system. The key parameters are defined in `vqgan_config.py`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `vqvae.quantizer` | Quantization method ("vq" or "gumbel") | "vq" |
| `vqvae.codebook_size` | Number of entries in the codebook | 1024 |
| `vqvae.embedding_dim` | Dimension of codebook vectors | 256 |
| `vqvae.commitment_cost` | Weight of commitment loss | 0.25 |
| `vqvae.entropy_loss_ratio` | Weight of entropy loss | 0.1 |
| `vqvae.filters` | Base number of convolutional filters | 128 |
| `vqvae.num_res_blocks` | Number of residual blocks per level | 2 |
| `vqvae.channel_multipliers` | Multipliers for filter count at each level | [1, 1, 2, 2, 4] |
| `vqvae.conv_downsample` | Whether to use convolution for downsampling | False |
| `vqvae.activation_fn` | Activation function ("relu" or "swish") | "swish" |
| `vqvae.norm_type` | Normalization type | "GN" (Group Norm) |

Sources: [maskgit/configs/vqgan_config.py:43-65]()

## Tokenization and Detokenization Process

### Tokenization
```mermaid
sequenceDiagram
    participant Client
    participant VQVAE as "VQVAE"
    participant Enc as "Encoder"
    participant VQ as "Vector Quantizer"
    
    Client->>VQVAE: encode_to_indices(image)
    VQVAE->>Enc: encoder(image)
    Enc->>VQVAE: encoded_feature
    VQVAE->>VQ: quantizer(encoded_feature)
    VQ->>VQVAE: _, result_dict
    VQVAE->>Client: result_dict["encoding_indices"]
```

### Detokenization
```mermaid
sequenceDiagram
    participant Client
    participant VQVAE as "VQVAE"
    participant VQ as "Vector Quantizer"
    participant Dec as "Decoder"
    
    Client->>VQVAE: decode_from_indices(indices)
    VQVAE->>VQ: decode_ids(indices)
    VQ->>VQVAE: features
    VQVAE->>Dec: decoder(features)
    Dec->>VQVAE: reconstructed_image
    VQVAE->>Client: reconstructed_image
```

Sources: [maskgit/nets/vqgan_tokenizer.py:303-337]()

## Usage in MaskGIT

In the MaskGIT system, the VQGAN Tokenizer serves two key functions:

1. **During Training**:
   - Images are encoded into discrete tokens that serve as the prediction targets for the transformer model
   - The transformer is trained to predict masked tokens based on unmasked context

2. **During Inference**:
   - For generation: The transformer predicts token sequences that are decoded back to images
   - For editing: Specific regions of a tokenized image are masked and regenerated conditionally while preserving the unmasked parts

The tokenizer provides an efficient and effective way to represent images as discrete token sequences, enabling MaskGIT to apply masked token modeling techniques from natural language processing to image generation.

Sources: [maskgit/nets/vqgan_tokenizer.py:15-19](), [maskgit/nets/vqgan_tokenizer.py:277-342]()

---

# Page: MaskGIT Transformer

# MaskGIT Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/configs/maskgit_class_cond_config.py](maskgit/configs/maskgit_class_cond_config.py)
- [maskgit/nets/maskgit_transformer.py](maskgit/nets/maskgit_transformer.py)

</details>



## Purpose and Scope

The MaskGIT Transformer is a core component of the MaskGIT system responsible for predicting masked visual tokens during image generation and editing. This document covers the architecture, implementation details, and functionality of the transformer model that enables MaskGIT's non-autoregressive generation capabilities. For information about how this transformer is used in the parallel decoding process, see [Parallel Decoding](#2.3).

Sources: [maskgit/nets/maskgit_transformer.py:15-22]()

## Overview

The MaskGIT Transformer is based on a simplified version of BERT (Bidirectional Encoder Representations from Transformers), specifically adapted for masked visual token modeling (MVTM). Unlike the original BERT implementation, this version removes components related to next sentence prediction and segment IDs to focus purely on token prediction tasks.

The transformer takes masked tokens as input and outputs probability distributions over all possible tokens for each masked position, enabling the model to generate and edit images efficiently.

```mermaid
flowchart TD
    subgraph "MaskGIT_Transformer_Overview"
        A["Input Masked Tokens"] --> B["Transformer.call()"]
        B --> C["Token Predictions"]
        
        subgraph "Token Processing Flow"
            B1["Embed Layer"] --> B2["TransformerLayers"] --> B3["MlmLayer"]
        end
    end
```

Sources: [maskgit/nets/maskgit_transformer.py:237-284]()

## Architecture Components

The MaskGIT Transformer consists of several modular components that work together to process visual tokens and make predictions:

```mermaid
classDiagram
    class Transformer {
        +vocab_size: int
        +hidden_size: int
        +num_hidden_layers: int
        +num_attention_heads: int
        +intermediate_size: int
        +call(input_ids, deterministic): logits
    }
    
    class TransformerLayer {
        +intermediate_size: int
        +hidden_size: int
        +num_attention_heads: int
        +call(layer_input, input_mask, deterministic): layer_output
    }
    
    class Attention {
        +hidden_size: int
        +num_attention_heads: int
        +call(layer_input, input_mask, deterministic): attention_output
    }
    
    class Mlp {
        +hidden_size: int
        +intermediate_size: int
        +call(attention_output, deterministic): layer_output
    }
    
    class Embed {
        +embedding_size: int
        +vocab_size: int
        +max_position_embeddings: int
        +call(input_ids, deterministic): input_embeddings
    }
    
    class MlmLayer {
        +hidden_size: int
        +call(last_layer, embeddings): logits
    }
    
    Transformer --> TransformerLayer : "uses"
    Transformer --> Embed : "uses"
    Transformer --> MlmLayer : "uses"
    TransformerLayer --> Attention : "contains"
    TransformerLayer --> Mlp : "contains"
```

Sources: [maskgit/nets/maskgit_transformer.py:46-236]()

### Key Components

1. **Transformer**: The main class that orchestrates the entire model implementation
2. **TransformerLayer**: Combines attention and MLP components into a single transformer block
3. **Attention**: Implements multi-head self-attention for token relationships
4. **Mlp**: Implements feed-forward network with GELU activation
5. **Embed**: Handles token embedding and positional encoding
6. **MlmLayer**: Predicts tokens based on transformer outputs (MLM = Masked Language Modeling)

## Transformer Processing Flow

The following diagram shows how data flows through the transformer during token prediction:

```mermaid
flowchart TD
    subgraph "Transformer.call()"
        A["input_ids"] --> B["Embed"]
        B --> |"input_embeddings"| C["First TransformerLayer"]
        
        C --> D["Intermediate TransformerLayers"]
        D --> E["Final TransformerLayer"]
        
        E --> |"layer_output"| F["MlmLayer"]
        F --> |"logits"| G["Token Predictions"]
    end
    
    subgraph "TransformerLayer.call()"
        TL1["layer_input"] --> TL2["Attention"]
        TL2 --> |"attention_output"| TL3["Mlp"]
        TL3 --> |"layer_output"| TL4["Return to next layer"]
    end
```

Sources: [maskgit/nets/maskgit_transformer.py:237-284](), [maskgit/nets/maskgit_transformer.py:109-138]()

## Implementation Details

### Configuration Parameters

The MaskGIT Transformer is configured through parameters defined in the configuration file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_layers` | Number of transformer layers | 24 |
| `patch_size` | Size of image patches | 16 |
| `num_embeds` | Size of embedding vectors | 768 |
| `intermediate_size` | Size of intermediate layer in MLP | 3072 |
| `num_heads` | Number of attention heads | 16 |
| `dropout_rate` | Dropout probability | 0.1 |
| `mask_token_id` | Token ID used for masking | -1 |
| `latent_size` | Size of the latent dimension | 16 |

Sources: [maskgit/configs/maskgit_class_cond_config.py:54-62]()

### Transformer Class

The main `Transformer` class (`maskgit/nets/maskgit_transformer.py:237-284`) is the entry point for token prediction. It's initialized with parameters such as vocabulary size, hidden size, and the number of layers.

```python
class Transformer(nn.Module):
  """Transformer modified from BERT."""
  vocab_size: int
  hidden_size: int = 768
  num_hidden_layers: int = 12
  num_attention_heads: int = 12
  intermediate_size: int = 3072
  hidden_dropout_prob: float = 0.1
  attention_probs_dropout_prob: float = 0.1
  max_position_embeddings: int = 256
  initializer_range: float = 0.02
```

The forward pass method `call()` processes the input token IDs through the embedding layer, transformer layers, and finally the MLM layer to produce token predictions.

Sources: [maskgit/nets/maskgit_transformer.py:237-284]()

### Attention Mechanism

The `Attention` class (`maskgit/nets/maskgit_transformer.py:46-75`) implements the self-attention mechanism using Flax's `SelfAttention` module. It computes attention masks from the input, applies multi-head self-attention, and includes dropout and layer normalization:

```mermaid
flowchart LR
    subgraph "Attention.call()"
        A["layer_input"] --> B["Create attention_mask"]
        B --> C["SelfAttention"]
        C --> D["Dropout"]
        D --> E["LayerNorm(output + residual)"]
        E --> F["attention_output"]
    end
```

Sources: [maskgit/nets/maskgit_transformer.py:46-75]()

### MLP Layer

The `Mlp` class (`maskgit/nets/maskgit_transformer.py:78-106`) implements a feed-forward network with two dense layers and a GELU activation function. It includes dropout and layer normalization with a residual connection:

```mermaid
flowchart LR
    subgraph "Mlp.call()"
        A["attention_output"] --> B["Dense(intermediate_size)"]
        B --> C["GELU activation"]
        C --> D["Dense(hidden_size)"]
        D --> E["Dropout"]
        E --> F["LayerNorm(output + residual)"]
        F --> G["layer_output"]
    end
```

Sources: [maskgit/nets/maskgit_transformer.py:78-106]()

### Embedding Layer

The `Embed` class (`maskgit/nets/maskgit_transformer.py:141-181`) combines token embeddings with positional embeddings to provide context about token positions in the sequence:

```mermaid
flowchart LR
    subgraph "Embed.call()"
        A["input_ids"] --> B["word_embeddings"]
        C["position_ids"] --> D["position_embeddings"]
        B --> E["word_embeddings + position_embeddings"]
        D --> E
        E --> F["LayerNorm"]
        F --> G["Optional Dense projection"]
        G --> H["Dropout"]
        H --> I["input_embeddings"]
    end
```

Sources: [maskgit/nets/maskgit_transformer.py:141-181]()

### MLM Layer

The `MlmLayer` class (`maskgit/nets/maskgit_transformer.py:214-234`) is responsible for the final prediction layer. It takes the output of the last transformer layer, applies transformations, and projects it to the vocabulary space:

```mermaid
flowchart LR
    subgraph "MlmLayer.call()"
        A["last_layer"] --> B["Dense(hidden_size)"]
        B --> C["GELU activation"]
        C --> D["LayerNorm"]
        E["embeddings"] --> F["Transpose embeddings"]
        D --> G["Matrix multiplication"]
        F --> G
        G --> H["Add bias"]
        H --> I["logits"]
    end
```

Sources: [maskgit/nets/maskgit_transformer.py:214-234]()

## Usage in MaskGIT

The MaskGIT Transformer is used in two primary scenarios:

1. **Training**: During training, the model learns to predict masked tokens based on visible tokens in the context.

2. **Inference**: During parallel decoding, the model iteratively predicts tokens for masked positions with decreasing mask ratios over time.

The architecture allows the transformer to model relationships between tokens in the visual vocabulary, enabling high-quality image generation and editing.

### Integration with Other Components

```mermaid
flowchart TD
    subgraph "MaskGIT_System_Integration"
        A["VQGAN Tokenizer"] --> |"discrete tokens"| B["MaskGIT Transformer"]
        B --> |"token predictions"| C["Parallel Decoding"]
        C --> |"final tokens"| D["VQGAN Decoder"]
        D --> E["Generated Image"]
    end
```

The MaskGIT Transformer interfaces with:

1. **VQGAN Tokenizer**: Receives discrete tokens representing the image
2. **Parallel Decoding**: Provides token predictions for masked positions
3. **Inference Module**: Used for both generation and editing tasks

This integration enables MaskGIT's capabilities for class-conditional image generation and region-based image editing.

Sources: [maskgit/configs/maskgit_class_cond_config.py:54-67]()

## Implementation Notes

1. The transformer uses a truncated normal initialization strategy similar to BERT, with an initializer range of 0.02 by default.

2. Layer normalization epsilon is set to 1e-12, matching BERT's settings.

3. The model shares weights between the embedding layer and the output prediction layer, a technique commonly used in transformer models to improve efficiency.

4. Unlike traditional autoregressive models, the MaskGIT transformer predicts all tokens in parallel, which is what enables its efficient parallel decoding process.

Sources: [maskgit/nets/maskgit_transformer.py:32-43](), [maskgit/nets/maskgit_transformer.py:237-284]()

---

# Page: Parallel Decoding

# Parallel Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/libml/mask_schedule.py](maskgit/libml/mask_schedule.py)
- [maskgit/libml/parallel_decode.py](maskgit/libml/parallel_decode.py)

</details>



## Purpose and Scope

This document explains the non-autoregressive parallel decoding algorithm that is central to MaskGIT's generation process. Unlike traditional autoregressive models that generate tokens sequentially, MaskGIT's parallel decoding enables simultaneous prediction of multiple tokens, significantly accelerating the generation process while maintaining high-quality outputs. For information about the MaskGIT Transformer model itself, see [MaskGIT Transformer](#2.2).

## Overview of Parallel Decoding

MaskGIT's parallel decoding is a non-autoregressive approach that generates all tokens simultaneously and iteratively refines them. The algorithm starts with a sequence of tokens that are initially all masked (except for conditional tokens like class labels). During each iteration, the model predicts all masked tokens in parallel, retains high-confidence predictions, and re-masks low-confidence ones for further refinement in subsequent iterations.

```mermaid
flowchart TD
    A["Initial State (All Tokens Masked)"] --> B["Transformer Prediction"]
    B --> C["Confidence Scoring"]
    C --> D["Keep High-Confidence Tokens"]
    D --> E["Mask Low-Confidence Tokens"]
    E --> F["Next Iteration"]
    F --> B
    
    G["Mask Schedule"] --> |"Controls masking ratio"| E
    H["Final Output"] --> |"After T iterations"| D
```

Sources: [maskgit/libml/parallel_decode.py:79-105](). [maskgit/libml/parallel_decode.py:15-16]()

## Decoding Algorithm

The parallel decoding algorithm works through an iterative process where each step refines the generated tokens:

1. **Initialize**: Start with a sequence where some or all tokens are masked
2. **Predict**: Run the transformer model to predict all masked tokens
3. **Sample**: Sample new token values based on prediction probabilities
4. **Score**: Calculate confidence scores for each predicted token
5. **Mask Selection**: Based on the mask schedule, select which tokens to mask for the next iteration
6. **Iterate**: Repeat steps 2-5 for a fixed number of iterations
7. **Finalize**: Return the final sequence after all iterations

```mermaid
sequenceDiagram
    participant I as "Input Tokens"
    participant M as "MaskGIT Transformer"
    participant S as "Token Sampler"
    participant C as "Confidence Scorer"
    participant MS as "Mask Scheduler"
    participant O as "Output Tokens"
    
    I->>M: Masked sequence
    loop Each iteration t
        M->>S: Generate logits
        S->>C: Sample tokens
        C->>MS: Calculate confidence scores
        MS->>M: Select tokens to mask
    end
    M->>O: Final token sequence
```

Sources: [maskgit/libml/parallel_decode.py:79-170]()

## Mask Scheduling

The mask scheduling determines how many tokens to mask at each iteration. As generation progresses, fewer tokens are masked, allowing the model to gradually refine the generation.

### Mask Ratio Calculation

The mask ratio is calculated using a scheduling function that converts the current iteration ratio (t/T, where t is the current iteration and T is the total number of iterations) into a mask ratio between 0 and 1.

```mermaid
graph TD
    A["Iteration Ratio (t/T)"] --> B["Mask Schedule Function"]
    B --> C["Mask Ratio"]
    C --> D["Number of Tokens to Mask"]
    
    E["Total Unknown Tokens"] --> D
```

Sources: [maskgit/libml/mask_schedule.py:21-52]()

### Available Scheduling Methods

MaskGIT implements several scheduling functions, each with different characteristics:

| Schedule Method | Formula | Characteristics |
|-----------------|---------|-----------------|
| Uniform | 1 - ratio | Linear decrease in mask ratio |
| Cosine | cos(π/2 * ratio) | Non-linear decrease, smooth transition |
| Power | 1 - ratio^exponent | Adjustable decay rate based on exponent |
| Log | -log₂(ratio)/log₂(total_unknown) | Faster initial decrease |
| Exp | 1 - 2^(-log₂(total_unknown) * (1-ratio)) | Slower initial decrease |

The default scheduling method is cosine, which provides a smooth transition from high masking rates to low masking rates.

Sources: [maskgit/libml/mask_schedule.py:21-52]()

## Confidence Scoring and Token Selection

A key part of the parallel decoding algorithm is determining which tokens to keep and which to mask in each iteration.

### Confidence Calculation

The confidence of each token is determined by its predicted probability from the transformer model. Tokens that have already been determined from the input (not masked) are assigned an infinite confidence to ensure they are never re-masked.

```mermaid
flowchart LR
    A["Transformer Output (Logits)"] --> B["Softmax"]
    B --> C["Token Probabilities"]
    C --> D["Extract Probabilities of Selected Tokens"]
    D --> E["Apply Infinite Confidence to Input Tokens"]
    E --> F["Final Confidence Scores"]
```

Sources: [maskgit/libml/parallel_decode.py:141-146]()

### Token Masking Strategy

To introduce randomness and prevent deterministic behavior, MaskGIT uses a stochastic approach when selecting which tokens to mask:

1. Calculate the number of tokens to mask based on the mask schedule
2. Add Gumbel noise to confidence scores to introduce randomness
3. Mask tokens with the lowest confidence scores after noise addition
4. Adjust the temperature parameter to control randomness (lower temperature = less random)

```mermaid
flowchart TD
    A["Token Confidence Scores"] --> B["Add Gumbel Noise"]
    C["Temperature Parameter"] --> B
    B --> D["Rank Tokens by Confidence"]
    E["Mask Ratio from Schedule"] --> F["Calculate Number of Tokens to Mask"]
    D --> G["Select Lowest Confidence Tokens"]
    F --> G
    G --> H["Create Binary Mask"]
```

Sources: [maskgit/libml/parallel_decode.py:29-56](), [maskgit/libml/parallel_decode.py:156-161]()

## Implementation Details

The core implementation of parallel decoding is contained in the `decode` function in `parallel_decode.py`. This function handles the iterative process of predicting and masking tokens.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `inputs` | Initial token sequence with mask tokens | Required |
| `tokens_to_logits` | Function that converts tokens to logits | Required |
| `mask_token_id` | ID of the mask token | -1 |
| `num_iter` | Number of decoding iterations | 12 |
| `choice_temperature` | Temperature for controlling randomness | 1.0 |
| `mask_scheduling_method` | Method for determining mask ratio | "cosine" |

Sources: [maskgit/libml/parallel_decode.py:79-105]()

### State Management

The decoding process uses a `State` dataclass to keep track of:
- Current iteration index
- Current token sequence
- Random number generator state
- History of sequences at each iteration

```mermaid
classDiagram
    class State {
        +cur_index: jnp.DeviceArray
        +cur_seqs: jnp.DeviceArray
        +rng: jnp.DeviceArray
        +final_seqs: jnp.DeviceArray
    }
```

Sources: [maskgit/libml/parallel_decode.py:59-67](), [maskgit/libml/parallel_decode.py:70-77]()

## Integration with MaskGIT System

The parallel decoding module integrates with the broader MaskGIT system by serving as the generation algorithm that bridges the transformer model's token predictions with the final output generation.

```mermaid
flowchart LR
    A["Class Label Input"] --> B["Create Initial Tokens"]
    B --> C["Initialize with Mask Tokens"]
    C --> D["parallel_decode.decode()"]
    E["MaskGIT Transformer"] --> |"tokens_to_logits"| D
    F["mask_schedule.schedule()"] --> D
    D --> G["Generated Token Sequence"]
    G --> H["VQGAN Decoder"]
    H --> I["Generated Image"]
```

During each iteration, the transformer model is used as a callback function (`tokens_to_logits`) that takes a batch of token sequences and returns logits for each position. The mask scheduling function determines how many tokens to mask for the next iteration, creating a gradual refinement process.

Sources: [maskgit/libml/parallel_decode.py:79-170]()

## Performance Characteristics

The parallel decoding approach offers several advantages over traditional autoregressive methods:

1. **Speed**: By predicting multiple tokens in parallel, generation is significantly faster than one-token-at-a-time approaches
2. **Quality**: The iterative refinement process allows the model to revise earlier predictions based on later context
3. **Flexibility**: Different mask scheduling strategies can be used to balance speed and quality

The default configuration uses 12 iterations with a cosine mask schedule, which has been found to produce high-quality results while maintaining reasonable generation speed.

Sources: [maskgit/libml/parallel_decode.py:79-105]()

---

# Page: Class-Conditional Image Generation

# Class-Conditional Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)
- [maskgit/inference.py](maskgit/inference.py)

</details>



This page documents the class-conditional image generation capabilities of MaskGIT, explaining how the system generates high-quality images based on specified ImageNet class labels. MaskGIT uses a non-autoregressive parallel decoding approach that allows it to generate images efficiently while maintaining high fidelity.

For information about region-based image editing using MaskGIT, see [Image Editing](#4).

## Overview

Class-conditional image generation enables the creation of images that correspond to specific categories without needing additional input beyond the class label. MaskGIT implements this functionality through a two-stage process:

1. **Tokenization**: Converting images to and from discrete tokens using a VQGAN model
2. **Masked Token Modeling**: Predicting masked tokens conditioned on a class label using a transformer

The generation process starts with a class label and proceeds through iterative refinement using parallel decoding, resulting in high-quality, diverse images that belong to the specified class.

Sources: [maskgit/inference.py:36-98](), [MaskGIT_demo.ipynb:208-248]()

## System Architecture

The class-conditional generation system consists of the following key components:

```mermaid
flowchart TD
    subgraph "Class-Conditional Generation System"
        ImageNetGenerator["ImageNet_class_conditional_generator"]
        TokenizerModel["VQVAE Tokenizer"]
        TransformerModel["MaskGIT Transformer"]
        ParallelDecode["Parallel Decode"]
        
        ImageNetGenerator --> TokenizerModel
        ImageNetGenerator --> TransformerModel
        ImageNetGenerator --> ParallelDecode
        
        classlabel["Class Label Input"] --> InputTokens["create_input_tokens_normal()"]
        InputTokens --> MaskedSeq["Masked Token Sequence"]
        MaskedSeq --> DecodeFn["generate_samples()"]
        DecodeFn --> TokensToLogits["tokens_to_logits()"]
        TokensToLogits --> TransformerModel
        DecodeFn --> ParallelDecode
        ParallelDecode --> OutputTokens["Output Tokens"]
        OutputTokens --> TokenizerDecode["tokenizer_model.decode_from_indices()"]
        TokenizerDecode --> GeneratedImage["Generated Image"]
    end
```

The `ImageNet_class_conditional_generator` class serves as the main interface for class-conditional generation, orchestrating the interaction between the tokenizer, transformer, and parallel decoding components.

Sources: [maskgit/inference.py:36-41](), [maskgit/inference.py:74-97]()

## Generation Process

The process of generating class-conditional images follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Generator as "ImageNet_class_conditional_generator"
    participant Transformer as "Transformer Model"
    participant Decode as "Parallel Decode"
    participant Tokenizer as "VQGAN Tokenizer"
    
    User->>Generator: Select class label (0-999)
    Generator->>Generator: create_input_tokens_normal(label)
    Note over Generator: Prepend class token and<br/>fill with mask tokens
    Generator->>Decode: decode(input_tokens, rng)
    
    loop For num_iterations
        Decode->>Transformer: tokens_to_logits(current_tokens)
        Transformer-->>Decode: token predictions
        Decode->>Decode: Score token confidences
        Decode->>Decode: Keep high-confidence tokens
        Decode->>Decode: Mask low-confidence tokens
    end
    
    Decode-->>Generator: Final token sequence
    Generator->>Generator: Reshape tokens to 2D grid
    Generator->>Tokenizer: decode_from_indices(tokens)
    Tokenizer-->>Generator: Generated image
    Generator-->>User: Return image
```

During each iteration of the parallel decoding process, the transformer predicts all masked tokens simultaneously. The tokens with the highest confidence scores are kept, while the less confident ones are masked again for the next iteration. This process continues until all tokens have been generated or the maximum number of iterations is reached.

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:222-248]()

## Input Token Creation

The creation of input tokens is a critical step in the generation process. The system prepends a class token to a sequence of mask tokens, allowing the transformer to condition its generation on the specified class.

```mermaid
flowchart LR
    subgraph "Input Token Creation"
        ClassLabel["Class Label (0-999)"] --> |"+ codebook_size"| ShiftedLabel["Shifted Class Token"]
        ShiftedLabel --> Concat["Concatenate"]
        MaskTokens["Mask Tokens"] --> Concat
        Concat --> InputSequence["Input Sequence"]
    end
```

The class token is shifted by adding the codebook size to avoid overlap with the token IDs used for image content. The resulting sequence serves as the starting point for the parallel decoding process.

Sources: [maskgit/inference.py:99-108]()

## API Reference

### Main Class

The `ImageNet_class_conditional_generator` class provides the primary interface for class-conditional image generation.

#### Constructor Parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| image_size | int | The size of generated images (default: 256) |

#### Important Methods:

| Method | Description | Parameters |
|--------|-------------|------------|
| create_input_tokens_normal | Creates input tokens based on a class label | label: int (0-999) |
| generate_samples | Generates images from input tokens | input_tokens: array, rng: PRNGKey, start_iter: int (optional), num_iterations: int (optional) |
| p_generate_samples | Parallelized version of generate_samples | start_iter: int (optional), num_iterations: int (optional) |
| pmap_input_tokens | Prepares input tokens for parallelized generation | input_tokens: array |

Sources: [maskgit/inference.py:36-133]()

## Generation Example

The following example demonstrates how to generate images using the class-conditional generator:

1. Initialize the generator:
```python
generator = ImageNet_class_conditional_generator(image_size=256)
```

2. Choose a class label (e.g., "90) lorikeet") and extract the label ID:
```python
label = 90  # Index of the desired ImageNet class
```

3. Create input tokens:
```python
input_tokens = generator.create_input_tokens_normal(label)
```

4. Generate samples:
```python
rng = jax.random.PRNGKey(42)  # Random seed
generated_images = generator.generate_samples(input_tokens, rng)
```

For improved performance on compatible hardware, the parallelized version can be used:
```python
p_generate = generator.p_generate_samples()
pmap_tokens = generator.pmap_input_tokens(input_tokens)
sample_rngs = jax.random.split(rng, jax.local_device_count())
generated_images = p_generate(pmap_tokens, sample_rngs)
```

Sources: [MaskGIT_demo.ipynb:203-247]()

## Implementation Details

### Parallel Decoding

The core of MaskGIT's generation capability is its parallel decoding approach, which allows it to generate tokens in parallel rather than sequentially:

```mermaid
flowchart TB
    subgraph "Parallel Decoding Process"
        InputSeq["Input Sequence with<br/>Class Token + Mask Tokens"] --> Iteration1["Iteration 1"]
        
        Iteration1 --> Prediction1["Transformer Predictions"]
        Prediction1 --> Confidence1["Token Confidence Scoring"]
        Confidence1 --> Selection1["Select Tokens to Unmask"]
        Selection1 --> NextIterInput["Next Iteration Input"]
        
        subgraph "Iterations 2...N"
            NextIterInput --> |"Repeat"| FinalTokens["Final Token Sequence"]
        end
        
        FinalTokens --> Reshape["Reshape to 2D Grid"]
        Reshape --> DecodedImage["Decoded Image"]
    end
```

The number of tokens unmasked in each iteration follows a schedule that typically unmasks more tokens in earlier iterations and fewer in later iterations, ensuring stable generation.

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:222-248]()

### Token-to-Logits Function

The `tokens_to_logits` function is a critical component that interfaces between the token sequence and the transformer model:

```mermaid
flowchart LR
    subgraph "tokens_to_logits function"
        TokenSeq["Token Sequence"] --> TransformerApply["transformer_model.apply()"]
        TransformerApply --> FullLogits["Full Logits"]
        FullLogits --> SliceLogits["Slice to codebook_size"]
        SliceLogits --> OutputLogits["Output Logits"]
    end
```

This function takes the current token sequence, runs it through the transformer model, and returns logits for each position. Only the logits corresponding to the visual tokens (up to codebook_size) are used, excluding logits for class tokens or special tokens.

Sources: [maskgit/inference.py:75-78]()

## Performance Considerations

The generation process in MaskGIT offers two execution modes:

1. **Normal Mode**: Standard execution mode suitable for most hardware
2. **PMAP Mode**: Parallel execution using JAX's `pmap` functionality for accelerators with sufficient memory

The PMAP mode offers substantial speedup but requires more memory. On supported hardware like TPUs or high-memory GPUs, generation time can be reduced to less than 1 second per image.

Sources: [MaskGIT_demo.ipynb:150-176](), [maskgit/inference.py:110-126]()

---

# Page: Generation Examples

# Generation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)

</details>



This page showcases examples of class-conditional image generation with MaskGIT, demonstrating how the system can generate high-quality, diverse images based on class labels. For information about the underlying generation API, see [Generation API](#3.2). For image editing capabilities, see [Image Editing](#4).

## Overview of Class-Conditional Generation

MaskGIT enables the generation of images conditioned on class labels (such as ImageNet categories) through a non-autoregressive parallel decoding process. This allows for efficient generation of high-quality images without the sequential constraints of traditional autoregressive models.

Sources: [MaskGIT_demo.ipynb:23-31]()

## Generation Process

The class-conditional generation process involves the following steps:

1. Select an ImageNet class label
2. Convert the label to input tokens
3. Initialize a grid of mask tokens
4. Perform iterative parallel decoding to predict tokens
5. Convert the final tokens to a synthesized image

### Generation Pipeline Diagram

```mermaid
flowchart LR
    A["Class Label"] --> B["create_input_tokens_normal()"]
    B --> C["Input Tokens"]
    C --> D["generate_samples()"]
    D --> E["Parallel Decoding"]
    E --> F["Final Tokens"]
    F --> G["VQGAN Decoder"]
    G --> H["Generated Image"]

    subgraph "Image Generation Pipeline"
        B
        C
        D
        E
        F
        G
    end
```

Sources: [MaskGIT_demo.ipynb:207-211](), [MaskGIT_demo.ipynb:232-242]()

### Code Component Interaction

```mermaid
flowchart TD
    A["User Input: Class Label"] --> B["label = int(category.split(')')[0])"]
    B --> C["ImageNet_class_conditional_generator.create_input_tokens_normal(label)"]
    C --> D["input_tokens"]
    
    E["PRNGKey:sample_rng"] --> F["generate_samples() or p_generate_256_samples()"]
    D --> F
    
    F --> G["results array"]
    G --> H["visualize_images()"]
    
    subgraph "MaskGIT System Components"
        C
        F
        subgraph "Mode Selection"
            I["run_mode='normal'"] --> |Direct generation| J["generator_256.generate_samples()"]
            I2["run_mode='pmap'"] --> |Parallel device generation| K["p_generate_256_samples()"]
        end
    end
```

Sources: [MaskGIT_demo.ipynb:207-211](), [MaskGIT_demo.ipynb:232-242]()

## Example Usage

The following example demonstrates class-conditional generation using a "lorikeet" class (ImageNet category 90):

1. Select a class label (in this case, "90) lorikeet")
2. Convert to numerical label (90)
3. Create input tokens: `input_tokens = generator_256.create_input_tokens_normal(label)`
4. Generate images: `results = generator_256.generate_samples(input_tokens, sample_rng)`
5. Visualize the results: `visualize_images(results, title='results')`

Sources: [MaskGIT_demo.ipynb:206-248]()

### Generation Modes

MaskGIT supports two generation modes:

| Mode | Description | Performance | Use Case |
|------|-------------|------------|----------|
| normal | Default mode for single device | ~25s for 8 256×256 images on V80 GPU | Standard usage, lower memory requirements |
| pmap | Parallelized across multiple devices | <1s per image on TPU | High-performance environments, requires more memory |

Sources: [MaskGIT_demo.ipynb:152-160](), [MaskGIT_demo.ipynb:232-242]()

## Behind the Scenes: Parallel Decoding

The core of MaskGIT's generation capability is its parallel decoding algorithm, which iteratively refines predictions for all tokens simultaneously.

```mermaid
sequenceDiagram
    participant IT as "Input Tokens"
    participant MT as "MaskGIT Transformer"
    participant CS as "Confidence Scoring"
    participant MS as "Mask Scheduler"
    participant TK as "Token Update"
    participant DEC as "VQGAN Decoder"

    Note over IT, DEC: "Parallel Decoding Process"
    IT->>MT: Initialize with masked tokens
    loop For each iteration t
        MT->>CS: Predict all masked tokens
        CS->>MS: Calculate confidence scores
        MS->>TK: Determine which tokens to keep/mask
        Note right of MS: "Based on cosine schedule"
        TK->>MT: Update token grid with new predictions
    end
    TK->>DEC: Final predicted tokens
    DEC->>DEC: Decode to image
```

Sources: [MaskGIT_demo.ipynb:223-248]()

## Performance Considerations

Generation performance varies based on several factors:

| Factor | Impact | Notes |
|--------|--------|-------|
| Image Resolution | Higher resolution = longer generation time | 512×512 takes ~3× longer than 256×256 |
| Batch Size | Larger batches use more memory | Default is 8 images per batch |
| Run Mode | pmap provides significant speedup | Requires adequate hardware |
| Iteration Count | More iterations may improve quality | Default is set based on optimal quality/speed trade-off |

Sources: [MaskGIT_demo.ipynb:232-242]()

## Tips for Quality Generation

For optimal generation results:

1. **Resolution Selection**: Choose appropriate resolution (256×256 or 512×512) based on your needs
2. **Seed Control**: Set a consistent random seed for reproducible results using `jax.random.PRNGKey(seed)`
3. **Class Selection**: Some classes produce more consistent results than others
4. **Batch Generation**: Generate multiple samples to select the best output

```mermaid
flowchart TD
    A["ImageNet Class Label"] --> B["Input Configuration"]
    B --> C["Generator Selection"]
    C --> D["256×256 Generator"]
    C --> E["512×512 Generator"]
    
    F["Random Seed"] --> G["JAX PRNG Key"]
    G --> H["Sample Generation"]
    
    D --> H
    E --> H
    
    H --> I["Result Visualization"]
    
    subgraph "Generation Workflow"
        B
        C
        G
        H
    end
```

Sources: [MaskGIT_demo.ipynb:207-248]()

---

# Page: Generation API

# Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)
- [maskgit/inference.py](maskgit/inference.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Generation API in MaskGIT, which enables class-conditional image generation and region-based image editing using pretrained MaskGIT models. This API is the primary interface for generating and editing images with the MaskGIT transformer. For information about editing specific regions of images, see [Image Editing](#4).

The Generation API is primarily implemented in the `ImageNet_class_conditional_generator` class, which handles the coordination between the VQGAN tokenizer, MaskGIT transformer, and parallel decoding algorithm to produce high-quality image outputs.

Sources: [maskgit/inference.py:36-166]()

## API Overview

```mermaid
flowchart TB
    subgraph "Generation API"
        ICG["ImageNet_class_conditional_generator"]
        
        subgraph "Initialization"
            init["__init__()"]
            load["_load_checkpoints()"]
        end
        
        subgraph "Generation Methods"
            create_tokens["create_input_tokens_normal()"]
            gen_samples["generate_samples()"]
            p_gen_samples["p_generate_samples()"]
        end
        
        subgraph "Editing Methods"
            create_mask["create_latent_mask_and_input_tokens_for_image_editing()"]
            p_edit["p_edit_samples()"]
            composite["composite_outputs()"]
        end
        
        subgraph "Utility Methods"
            pmap_tokens["pmap_input_tokens()"]
            eval_batch["eval_batch_size()"]
        end
        
        init --> load
        
        ICG --> Initialization
        ICG --> "Generation Methods"
        ICG --> "Editing Methods"
        ICG --> "Utility Methods"
    end
    
    ICG --> Tokenizer["VQGAN Tokenizer"]
    ICG --> Transformer["MaskGIT Transformer"]
    ICG --> Decoder["Parallel Decoder"]
```

Sources: [maskgit/inference.py:36-166]()

## Initialization

The Generation API is implemented as the `ImageNet_class_conditional_generator` class, which must be initialized with a specific image size before use.

```python
generator = ImageNet_class_conditional_generator(image_size=256)
```

During initialization, the class:

1. Configures the model parameters based on the provided image size
2. Initializes the VQGAN tokenizer for encoding/decoding images
3. Initializes the MaskGIT transformer for predicting masked tokens
4. Loads the pretrained model checkpoints

Available image sizes are 256 and 512, with corresponding pretrained models.

Sources: [maskgit/inference.py:40-64](), [maskgit/inference.py:66-72](), [MaskGIT_demo.ipynb:168-169]()

## Class-Conditional Generation API

### Generation Workflow

```mermaid
sequenceDiagram
    participant Client
    participant Generator as "ImageNet_class_conditional_generator"
    participant Tokenizer as "VQGAN Tokenizer"
    participant Transformer as "MaskGIT Transformer"
    participant Decoder as "Parallel Decoder"
    
    Client->>Generator: Initialize with image_size
    Client->>Generator: create_input_tokens_normal(class_label)
    Generator-->>Client: input_tokens
    
    Client->>Generator: generate_samples(input_tokens, rng)
    Generator->>Decoder: decode(input_tokens, tokens_to_logits)
    
    loop For num_iterations
        Decoder->>Transformer: tokens_to_logits(tokens)
        Transformer-->>Decoder: logits
        Decoder->>Decoder: Select tokens to mask
    end
    
    Decoder-->>Generator: output_tokens
    Generator->>Tokenizer: decode_from_indices(output_tokens)
    Tokenizer-->>Generator: generated_images
    Generator-->>Client: generated_images
```

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:222-247]()

### Key Generation Methods

#### create_input_tokens_normal

Creates the input tokens for the generation process based on a class label.

```python
input_tokens = generator.create_input_tokens_normal(label)
```

This method:
1. Creates tokens for the class label
2. Shifts the label tokens by the codebook size
3. Creates blank masked tokens
4. Concatenates the label tokens with the masked tokens

Sources: [maskgit/inference.py:99-108](), [MaskGIT_demo.ipynb:209-211]()

#### generate_samples

The core method for generating images from input tokens.

```python
results = generator.generate_samples(input_tokens, sample_rng)
```

Parameters:
- `input_tokens`: Tokens created by `create_input_tokens_normal`
- `rng`: Random number generator key
- `start_iter`: Starting iteration (default: 0)
- `num_iterations`: Number of decoding iterations (default: 16)

This method:
1. Defines a function to get logits from tokens using the transformer
2. Uses parallel decoding to iteratively predict masked tokens
3. Reshapes the output tokens
4. Decodes the tokens to images using the tokenizer

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:234-235]()

## Parallel Generation API

For hardware with sufficient memory (like TPUs or high-end GPUs), MaskGIT provides parallel generation methods that significantly improve performance.

### p_generate_samples

Creates a pmapped version of `generate_samples` for parallel execution.

```python
p_generate = generator.p_generate_samples()
results = p_generate(pmap_input_tokens, sample_rngs)
```

This wrapper:
1. Creates a partial function of `generate_samples` with specified start_iter and num_iterations
2. Applies jax.pmap to parallelize execution across devices

Sources: [maskgit/inference.py:110-114](), [MaskGIT_demo.ipynb:175-176](), [MaskGIT_demo.ipynb:236-238]()

### pmap_input_tokens

Prepares input tokens for parallel execution by reshaping them to match device count.

```python
pmap_input_tokens = generator.pmap_input_tokens(input_tokens)
```

Sources: [maskgit/inference.py:122-126](), [MaskGIT_demo.ipynb:211]()

## Performance Considerations

The API provides two execution modes:

1. **Normal mode**: Standard execution, suitable for all hardware
   - Slower but works on GPUs with limited memory
   - Takes ~25 seconds for 8 images at 256×256 resolution on a V100 GPU

2. **PMAP mode**: Parallel execution, significantly faster but requires more memory
   - Can generate images in under 1 second on a TPU
   - May cause out-of-memory errors on GPUs with limited memory

```mermaid
graph TB
    start["Choose Execution Mode"]
    norm["Normal Mode<br/>generate_samples()"]
    pmap["PMAP Mode<br/>p_generate_samples()"]
    
    subgraph "Normal Mode Flow"
        norm_create["Create Input Tokens"]
        norm_gen["Generate Samples"]
        norm_viz["Visualize Results"]
    end
    
    subgraph "PMAP Mode Flow"
        pmap_create["Create Input Tokens"]
        pmap_prep["Prepare for PMAP<br/>pmap_input_tokens()"]
        pmap_split["Split RNG Keys"]
        pmap_gen["Generate Samples<br/>in Parallel"]
        pmap_reshape["Reshape Results"]
        pmap_viz["Visualize Results"]
    end
    
    start -->|"Limited Memory"| norm
    start -->|"High Memory (TPU/V100)"| pmap
    
    norm --> norm_create --> norm_gen --> norm_viz
    pmap --> pmap_create --> pmap_prep --> pmap_split --> pmap_gen --> pmap_reshape --> pmap_viz
```

Sources: [MaskGIT_demo.ipynb:170-176](), [MaskGIT_demo.ipynb:226-247]()

## Usage Examples

### Basic Class-Conditional Generation

```python
# Initialize the generator
generator = ImageNet_class_conditional_generator(image_size=256)

# Choose a class label (ImageNet class index)
label = 90  # lorikeet

# Create input tokens
input_tokens = generator.create_input_tokens_normal(label)

# Generate samples
rng = jax.random.PRNGKey(42)
results = generator.generate_samples(input_tokens, rng)

# Visualize results
visualize_images(results, title='Generated Images')
```

Sources: [MaskGIT_demo.ipynb:168-169](), [MaskGIT_demo.ipynb:206-208](), [MaskGIT_demo.ipynb:209-211](), [MaskGIT_demo.ipynb:229-247]()

### Parallel Generation

```python
# Initialize the generator
generator = ImageNet_class_conditional_generator(image_size=256)

# Create parallelized generation function
p_generate_samples = generator.p_generate_samples()

# Choose a class label and create input tokens
label = 90  # lorikeet
input_tokens = generator.create_input_tokens_normal(label)
pmap_input_tokens = generator.pmap_input_tokens(input_tokens)

# Generate samples in parallel
rng = jax.random.PRNGKey(42)
sample_rngs = jax.random.split(rng, jax.local_device_count())
results = p_generate_samples(pmap_input_tokens, sample_rngs)

# Reshape and visualize results
results = results.reshape([-1, image_size, image_size, 3])
visualize_images(results, title='Generated Images')
```

Sources: [MaskGIT_demo.ipynb:168-176](), [MaskGIT_demo.ipynb:209-211](), [MaskGIT_demo.ipynb:236-247]()

## API Method Reference

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|-------------|
| `__init__` | Initialize the generator | `image_size`: Size of generated images (256 or 512) | None |
| `create_input_tokens_normal` | Create input tokens for generation | `label`: ImageNet class index | Input tokens for the transformer |
| `generate_samples` | Generate images | `input_tokens`: Tokens from create_input_tokens_normal<br>`rng`: Random number generator key<br>`start_iter`: Starting iteration (default: 0)<br>`num_iterations`: Number of iterations (default: 16) | Generated images |
| `p_generate_samples` | Create parallel generation function | `start_iter`: Starting iteration (default: 0)<br>`num_iterations`: Number of iterations (default: 16) | Function for parallel generation |
| `pmap_input_tokens` | Prepare tokens for parallel execution | `input_tokens`: Tokens to reshape | Reshaped tokens for pmap |
| `eval_batch_size` | Get batch size | None | Batch size used for generation |

Sources: [maskgit/inference.py:36-166]()

---

# Page: Image Editing

# Image Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)
- [maskgit/inference.py](maskgit/inference.py)

</details>



## Purpose and Scope

This document describes the region-based image editing capabilities of MaskGIT, which allows for targeted modification of specific areas within an existing image while preserving the rest of the content. The editing is class-conditional, meaning users can specify the desired object class for the edited region.

For information about generating entirely new images from scratch, see [Class-Conditional Image Generation](#3).

## Overview of Image Editing

MaskGIT's image editing feature enables precise modifications to regions of interest within an image by leveraging the same masked token modeling approach used in image generation. The key difference is that instead of generating all tokens from scratch, editing retains tokens from unmodified regions and only regenerates tokens in the specified area.

```mermaid
flowchart LR
    subgraph "Region-Based Image Editing Process"
        A["Input Image"] --> B["VQGAN Encoder"]
        B --> C["Image Tokens"]
        
        D["Region Mask"] --> E["Mask Selected Tokens"]
        C --> E
        
        F["Target Class"] --> G["Class Conditioning"]
        E --> H["Iterative Parallel Decoding"]
        G --> H
        
        H --> I["Generated Tokens"]
        I --> J["VQGAN Decoder"]
        J --> K["Edited Region"]
        
        K --> L["Composite with Original"]
        A --> L
        
        L --> M["Final Edited Image"]
    end
```

Sources: [MaskGIT_demo.ipynb:255-343](), [maskgit/inference.py:134-172]()

## Editing Process in Detail

The editing process involves several key steps that transform a region of an input image according to a target class:

### 1. Image Tokenization and Mask Creation

The first step involves tokenizing the entire input image and creating a mask for the region to be edited.

```mermaid
flowchart TD
    A["Input Image"] --> B["VQGAN Encoder"]
    B --> C["Image Tokens\n(16x smaller than image)"]
    
    D["Bounding Box\n(x, y, width, height)"] --> E["Create Latent Mask"]
    E --> F["Mask for Selected Region"]
    
    C --> G["Apply Mask to Tokens"]
    F --> G
    G --> H["Masked Image Tokens"]
```

The process:
1. The input image is encoded using the VQGAN encoder to create discrete tokens
2. A latent mask is created from the provided bounding box, scaled to match the token resolution
3. Tokens within the masked region are replaced with mask tokens

Sources: [maskgit/inference.py:137-155]()

### 2. Conditional Token Generation

After masking the region to be edited, MaskGIT generates new tokens for that region based on the target class:

```mermaid
flowchart LR
    A["Masked Tokens"] --> B["Input to Transformer"]
    C["Target Class Label"] --> D["Create Class Token"]
    D --> E["Prepend to Tokens"]
    B --> E
    
    E --> F["Transformer Prediction"]
    F --> G["Iterative Parallel Decoding"]
    G --> H["Final Token Sequence"]
    
    H --> I["Extract Image Tokens"]
    I --> J["VQGAN Decoder"]
    J --> K["Decoded Image"]
```

The process:
1. A class token representing the target class is created and prepended to the masked token sequence
2. The transformer model predicts token distributions for masked positions
3. Parallel decoding iteratively refines token predictions
4. The final token sequence is decoded back to an image using the VQGAN decoder

Sources: [maskgit/inference.py:74-97](), [MaskGIT_demo.ipynb:310-336]()

### 3. Image Compositing

The final step blends the edited region with the original image using a soft mask:

```mermaid
flowchart TD
    A["Original Image"] --> D["Composite Result"]
    B["Generated Image"] --> D
    C["Soft Mask"] --> D
    
    E["Latent Mask"] --> F["Resize to Image Size"]
    F --> G["Apply Gaussian Blur"]
    G --> C
```

The process:
1. The binary latent mask is resized to match the original image dimensions
2. A Gaussian blur is applied to create a soft transition between edited and original regions
3. The generated image and original image are blended according to the soft mask

Sources: [maskgit/inference.py:166-172]()

## Using the Image Editing API

### Key Components

MaskGIT's image editing functionality is implemented in the `ImageNet_class_conditional_generator` class, which provides methods for creating input tokens, generating masked predictions, and compositing results.

```mermaid
classDiagram
    class "ImageNet_class_conditional_generator" {
        +tokenizer_model
        +transformer_model
        +generate_samples()
        +create_latent_mask_and_input_tokens_for_image_editing()
        +composite_outputs()
    }
```

Sources: [maskgit/inference.py:36-172]()

### API Usage Example

The following steps demonstrate how to use the image editing API:

1. **Create a bounding box** for the region to edit
2. **Load the input image**
3. **Create a mask and input tokens** for editing
4. **Generate edited tokens** using the transformer
5. **Composite** the edited region with the original image

Here's a simplified example based on the demo notebook:

```
# Initialize the generator
generator = ImageNet_class_conditional_generator(image_size=512)

# Define bounding box and load image
bbox = Bbox("128_64_256_288")  # Format: top_left_height_width
image = read_image_from_url(img_url, height=512, width=512)

# Create mask and input tokens
latent_mask, input_tokens = generator.create_latent_mask_and_input_tokens_for_image_editing(
    image, bbox, target_label)

# Generate the edited image
results = generator.generate_samples(
    input_tokens,
    rng,
    start_iter=2,  # Start from iteration 2 since we're editing existing content
    num_iterations=12
)

# Composite the result with the original image
composite_images = generator.composite_outputs(image, latent_mask, results)
```

Sources: [MaskGIT_demo.ipynb:277-336]()

## Implementation Details

### Mask Creation

The latent mask is created by converting the bounding box coordinates to token space (16x smaller than the original image):

```python
latent_mask = np.zeros((batch_size, image_size//16, image_size//16))
latent_t = max(0, bbox.top//16-1)
latent_b = min(image_size//16, bbox.height//16+bbox.top//16+1)
latent_l = max(0, bbox.left//16-1)
latent_r = min(image_size//16, bbox.left//16+bbox.width//16+1)
latent_mask[:, latent_t:latent_b, latent_l:latent_r] = 1
```

Sources: [maskgit/inference.py:147-153]()

### Token Preparation for Editing

The method `create_latent_mask_and_input_tokens_for_image_editing` performs several key operations:

1. Encodes the input image to tokens
2. Creates a mask corresponding to the edit region
3. Replaces tokens in the masked region with mask token IDs
4. Prepends a class token for the target class

The resulting token sequence serves as input to the transformer model.

Sources: [maskgit/inference.py:137-164]()

### Parallel Decoding for Editing

The image editing process uses the same parallel decoding approach as generation, but with a different starting point:

```
p_edit_samples = generator_512.p_edit_samples()  # Default start_iter=2
```

By default, editing starts from iteration 2 (rather than 0), which acknowledges the fact that some tokens are already known from the input image. This speeds up the process and helps maintain coherence between the edited region and the rest of the image.

Sources: [maskgit/inference.py:116-120](), [MaskGIT_demo.ipynb:312-329]()

### Compositing with Smooth Transitions

To create a seamless blend between the edited region and the original image, a Gaussian blur is applied to the mask:

```python
composit_mask = Image.fromarray(np.uint8(latent_mask[0] * 255.))
composit_mask = composit_mask.resize((image_size, image_size))
composit_mask = composit_mask.filter(ImageFilter.GaussianBlur(radius=image_size//16-1))
composit_mask = np.float32(composit_mask)[:, :, np.newaxis] / 255.
return outputs * composit_mask + (1-composit_mask) * imgs
```

This creates a soft transition that helps avoid harsh boundaries between the edited and unedited regions.

Sources: [maskgit/inference.py:166-172]()

## Limitations and Considerations

When using the image editing functionality, consider the following:

1. **Coherence with surrounding content**: The edited region needs to be semantically compatible with the rest of the image for best results
   
2. **Context sensitivity**: The model works best when the surrounding context provides cues about the appropriate appearance of the edited region
   
3. **Resolution constraints**: Editing is performed at the token resolution (16x smaller than the image), which limits the precision of edits for small details

4. **Performance considerations**: Editing in high resolution (512×512) requires more memory and computation time than lower resolution (256×256)

Sources: [MaskGIT_demo.ipynb:146-164](), [MaskGIT_demo.ipynb:312-329]()

---

# Page: Editing Examples

# Editing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskGIT_demo.ipynb](MaskGIT_demo.ipynb)

</details>



This page demonstrates how to use MaskGIT for region-based image editing with class conditioning. The examples showcase how you can select a region of an image and transform it into a desired class while preserving the rest of the image. For information about the underlying editing API, see [Editing API](#4.2).

## Overview of Region-Based Image Editing

MaskGIT allows you to edit specific regions of an image by specifying a bounding box and a target class. The system will replace the content inside the box with new content that matches the specified class while maintaining consistency with the surrounding context.

```mermaid
flowchart LR
    subgraph "Region-Based Image Editing Process"
        A["Input Image"] --> B["VQGAN Encoder"]
        B --> C["Image Tokens"]
        D["Bounding Box"] --> E["Create Latent Mask"]
        E --> F["Mask Selected Tokens"]
        C --> F
        G["Target Class"] --> H["Class Conditioning"]
        F --> I["Masked Tokens"]
        I --> J["Iterative Parallel Decoding"]
        H --> J
        J --> K["Final Generated Tokens"]
        K --> L["VQGAN Decoder"]
        L --> M["Generated Image"]
        M --> N["Composite with Original"]
        A --> N
        N --> O["Final Edited Image"]
    end
```

Sources: [MaskGIT_demo.ipynb:258-343]()

## Example 1: Editing a Region with Ox Class

In this example, we'll edit a region of an image by replacing it with an ox.

### Input and Region Selection

The first step is to load an input image and define a bounding box that specifies the region to edit:

```mermaid
flowchart TD
    subgraph "Input Preparation"
        A["Load Image from URL"] --> B["Define Bounding Box"]
        B --> C["Visualize Box on Image"]
        C --> D["Create Latent Mask & Input Tokens"]
    end
```

Sources: [MaskGIT_demo.ipynb:283-300]()

The bounding box is defined using the format `top_left_height_width`. For example, `128_64_256_288` specifies a box with top-left corner at (128, 64) with height 256 and width 288.

### Editing Process

Once we have the input image and bounding box, the editing process follows these steps:

1. Create latent mask and input tokens for the specified region and target class
2. Generate new content for the masked region
3. Composite the generated content with the original image

```mermaid
sequenceDiagram
    participant User
    participant Generator as "ImageNet_class_conditional_generator"
    participant Decoder as "Parallel Decoder"
    participant Compositor as "Compositor"
    
    User->>Generator: create_latent_mask_and_input_tokens_for_image_editing(image, bbox, label)
    Generator->>User: latent_mask, input_tokens
    User->>Generator: generate_samples(input_tokens, sample_rng, start_iter=2)
    Generator->>Decoder: decode(tokens, transformer, mask, start_iter=2)
    Decoder->>Generator: results
    Generator->>User: generated images
    User->>Compositor: composite_outputs(image, latent_mask, results)
    Compositor->>User: final composite images
```

Sources: [MaskGIT_demo.ipynb:311-336]()

### Visualization of Results

The final result shows the original image with the selected region replaced by an ox. The system maintains visual consistency between the edited region and the rest of the image.

## Example 2: Multiple Editing Options

When generating edited images, MaskGIT can produce multiple variations for the same input configuration. This allows you to choose from different possible edits.

```mermaid
graph TD
    subgraph "Multiple Generation Options"
        A["Input Image + Bounding Box"] --> B["Generate Multiple Samples"]
        B --> C1["Option 1"]
        B --> C2["Option 2"]
        B --> C3["Option 3"]
        B --> C4["Option 4"]
        B --> C5["Option 5"]
        B --> C6["Option 6"]
        B --> C7["Option 7"]
        B --> C8["Option 8"]
    end
```

Sources: [MaskGIT_demo.ipynb:311-335]()

By default, the system generates 8 different variations. This is controlled by the batch size parameter in the `ImageNet_class_conditional_generator` class.

## Performance Considerations

The image editing process can be run in two different modes:

| Run Mode | Description | Performance |
|----------|-------------|-------------|
| `normal` | Standard mode suitable for most GPUs | ~75 seconds for 512×512 on V80 |
| `pmap` | Uses JAX parallel mapping for faster processing | <1 second on TPU (if available) |

The editing examples in the demo use the 512×512 resolution model by default, which provides higher quality results but requires more computational resources than the 256×256 model.

Sources: [MaskGIT_demo.ipynb:168-176]()

## Technical Implementation Details

The image editing functionality is implemented through several key components in the MaskGIT system:

```mermaid
classDiagram
    class ImageNet_class_conditional_generator {
        +create_latent_mask_and_input_tokens_for_image_editing()
        +generate_samples()
        +composite_outputs()
        +p_edit_samples()
    }
    
    class Bbox {
        +top
        +left
        +height
        +width
    }
    
    class Utils {
        +read_image_from_url()
        +draw_image_with_bbox()
        +visualize_images()
    }
    
    ImageNet_class_conditional_generator --> Bbox: uses
    ImageNet_class_conditional_generator --> Utils: uses
```

Sources: [MaskGIT_demo.ipynb:93-102]()

### Key Methods

- `create_latent_mask_and_input_tokens_for_image_editing`: Prepares the input for editing by creating a mask for the specified region and setting up input tokens with the target class
- `generate_samples`: Produces new image content for the masked region
- `composite_outputs`: Blends the generated content with the original image using the latent mask
- `p_edit_samples`: Parallel version of the editing process for faster generation

## Advanced Editing Capabilities

While the basic editing example shows replacing a region with a specific class, MaskGIT can handle more complex editing scenarios:

1. **Multi-region editing**: Edit multiple disconnected regions in the same image
2. **Context-aware generation**: The generated content adapts to match the style and context of the original image
3. **Resolution flexibility**: Support for both 256×256 and 512×512 resolution editing

Sources: [MaskGIT_demo.ipynb:124-136]()

## Conclusion

The region-based image editing capabilities of MaskGIT demonstrate how masked generative image transformers can be used for controlled image manipulation. By specifying a region and target class, users can selectively modify portions of an image while maintaining overall coherence.

---

# Page: Editing API

# Editing API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/inference.py](maskgit/inference.py)
- [maskgit/utils.py](maskgit/utils.py)

</details>



This page documents the region-based image editing API in MaskGIT, which allows for targeted editing of specific regions in an image by replacing them with content consistent with a specified class label. For information about the general image generation capabilities, see [Class-Conditional Image Generation](#3) and [Generation API](#3.2).

## Overview

The Editing API enables users to select regions of an existing image and transform those regions to match a target class while maintaining coherence with the unedited portions of the image. This functionality leverages the same underlying MaskGIT architecture used for image generation but applies the generative process selectively to the masked region.

```mermaid
flowchart LR
    subgraph "Region-Based Image Editing Flow"
        A["Input Image"] --> B["Tokenize"]
        B --> C["Create Region Mask"]
        C --> D["Apply Mask to Tokens"]
        D --> E["Edit with Target Class"]
        E --> F["Decode Tokens"]
        F --> G["Composite Result"]
    end
```

Sources: [maskgit/inference.py:137-166]()

## Core Components

The Editing API is primarily implemented through the `ImageNet_class_conditional_generator` class, which provides methods for tokenizing images, creating masks, generating new content for masked regions, and compositing the results.

```mermaid
classDiagram
    class ImageNet_class_conditional_generator {
        +tokenizer_model
        +transformer_model
        +tokenizer_variables
        +transformer_variables
        +create_latent_mask_and_input_tokens_for_image_editing()
        +generate_samples()
        +p_edit_samples()
        +composite_outputs()
    }
    
    class Bbox {
        +top: int
        +left: int
        +height: int
        +width: int
    }
    
    ImageNet_class_conditional_generator -- Bbox : uses
```

Sources: [maskgit/inference.py:36-166](), [maskgit/utils.py:56-60]()

## API Reference

### Creating an Image Generator

To use the Editing API, you first need to create an instance of the `ImageNet_class_conditional_generator` class:

```python
generator = ImageNet_class_conditional_generator(image_size=256)
```

Parameters:
- `image_size`: Resolution of the images to be processed (default: 256)

Sources: [maskgit/inference.py:40-64]()

### Creating Masks and Input Tokens

Before editing an image, you need to create a mask identifying the region to edit and prepare the input tokens:

```python
latent_mask, input_tokens = generator.create_latent_mask_and_input_tokens_for_image_editing(
    image, bbox, target_label)
```

Parameters:
- `image`: The input image to be edited (numpy array with shape [height, width, 3] and values in [0, 1])
- `bbox`: A `Bbox` object defining the region to be edited
- `target_label`: The class label to use for the edited region (integer)

Returns:
- `latent_mask`: A binary mask indicating which tokens to replace
- `input_tokens`: The prepared input tokens for the transformer

Sources: [maskgit/inference.py:137-164]()

### Editing Image Regions

To perform the actual editing, use the `generate_samples` or `p_edit_samples` method:

```python
# For single-device processing
edited_tokens = generator.generate_samples(
    input_tokens, rng, start_iter=2, num_iterations=12)

# For parallel processing across multiple devices
p_edit_fn = generator.p_edit_samples()
pmap_input_tokens = generator.pmap_input_tokens(input_tokens)
edited_tokens = p_edit_fn(pmap_input_tokens, rng)
```

Parameters:
- `input_tokens`: The tokens prepared by `create_latent_mask_and_input_tokens_for_image_editing`
- `rng`: A JAX random number generator key
- `start_iter`: Starting iteration for the decoding process (default: 2 for editing)
- `num_iterations`: Total number of decoding iterations (default: 12 for editing)

Returns:
- Decoded images with the edited region

Sources: [maskgit/inference.py:74-97](), [maskgit/inference.py:116-120]()

### Compositing the Results

After generating the edited region, it needs to be composited with the original image:

```python
final_image = generator.composite_outputs(input_image, latent_mask, edited_tokens)
```

Parameters:
- `input_image`: The original input image
- `latent_mask`: The mask created earlier
- `edited_tokens`: The output from `generate_samples` or `p_edit_samples`

Returns:
- A composited image where the edited region is blended with the original image

Sources: [maskgit/inference.py:166-172]()

## Usage Pattern

The typical workflow for using the Editing API follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Generator as "ImageNet_class_conditional_generator"
    participant Tokenizer as "VQVAE Tokenizer"
    participant Transformer
    
    User->>Generator: initialize(image_size=256)
    User->>Generator: create_latent_mask_and_input_tokens_for_image_editing(image, bbox, target_label)
    Generator->>Tokenizer: encode_to_indices(image)
    Tokenizer-->>Generator: image_tokens
    Generator->>Generator: create mask from bbox
    Generator->>Generator: apply mask to tokens
    Generator-->>User: latent_mask, input_tokens
    
    User->>Generator: p_edit_samples()
    Generator-->>User: edit_function
    User->>Generator: pmap_input_tokens(input_tokens)
    Generator-->>User: pmap_input_tokens
    User->>User: create JAX RNG key
    User->>Generator: edit_function(pmap_input_tokens, rng)
    Generator->>Transformer: predict tokens for masked regions
    Generator->>Tokenizer: decode tokens to image
    Generator-->>User: edited_region
    
    User->>Generator: composite_outputs(image, latent_mask, edited_region)
    Generator->>Generator: blend edited region with original image
    Generator-->>User: final_composited_image
```

Sources: [maskgit/inference.py:36-172]()

## Bounding Box Definition

The region to be edited is specified using a `Bbox` object, which defines a rectangular area in the image:

```python
bbox = Bbox("top_left_height_width")
```

Where:
- `top`: Y-coordinate of the top-left corner
- `left`: X-coordinate of the top-left corner
- `height`: Height of the bounding box
- `width`: Width of the bounding box

Example:
```python
bbox = Bbox("100_120_50_80")  # top=100, left=120, height=50, width=80
```

Sources: [maskgit/utils.py:56-60]()

## Implementation Details

The editing process uses the same MaskGIT transformer as generation, but with different parameters:

1. For generation, the process starts with all tokens masked (`start_iter=0`).
2. For editing, some tokens are preserved from the original image, and only the masked region is regenerated (`start_iter=2`).
3. The number of decoding iterations is typically lower for editing (12) compared to generation (16).

The mask is applied in the latent space after tokenization, which corresponds to a 16× downsampled resolution compared to the original image.

```mermaid
flowchart TD
    A["Original Image (256×256)"] --> B["Tokenized Image (16×16 tokens)"]
    C["Bounding Box (pixel coordinates)"] --> D["Latent Space Mask (token coordinates)"]
    B --> E["Apply Mask"]
    D --> E
    E --> F["Masked Tokens"]
    G["Target Class Label"] --> H["Class Token"]
    F --> I["Transformer Input"]
    H --> I
    I --> J["MaskGIT Transformer"]
    J --> K["Predicted Tokens"]
    K --> L["VQGAN Decoder"]
    L --> M["Generated Image"]
    M --> N["Gaussian Blur Mask"]
    N --> O["Composite with Original"]
    A --> O
    O --> P["Final Edited Image"]
```

Sources: [maskgit/inference.py:137-172]()

## Notes and Limitations

- The edit region is expanded slightly in the latent space to ensure smooth transitions.
- The final compositing uses a Gaussian-blurred version of the mask to create a smooth blend between the original and edited regions.
- The quality of the edit depends on the size of the region and how well it aligns with the 16×16 token grid.
- While the API accepts arbitrary bounding boxes, better results are achieved when the bounding box aligns with the 16-pixel grid of the tokenizer.

Sources: [maskgit/inference.py:148-153](), [maskgit/inference.py:166-172]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/configs/base_config.py](maskgit/configs/base_config.py)
- [maskgit/configs/maskgit_class_cond_config.py](maskgit/configs/maskgit_class_cond_config.py)
- [maskgit/configs/vqgan_config.py](maskgit/configs/vqgan_config.py)

</details>



The MaskGIT configuration system provides a structured approach to defining and managing parameters for model training, evaluation, and inference. This page explains how configurations are organized, inherited, and used across different components of the MaskGIT codebase.

For specific configuration details related to individual components, see:
- [MaskGIT Transformer](#2.2)
- [VQGAN Tokenizer](#2.1) 
- [Parallel Decoding](#2.3)

## Configuration Overview

MaskGIT uses `ml_collections.ConfigDict` objects to organize configuration parameters in a hierarchical structure. This approach allows for modular configuration management where specialized components can inherit from base configurations and override or extend them as needed.

```mermaid
graph TD
    A["Base Configuration<br>(base_config.py)"] --> B["VQGAN Configuration<br>(vqgan_config.py)"]
    A --> C["MaskGIT Configuration<br>(maskgit_class_cond_config.py)"]
    B -.-> C["MaskGIT Configuration<br>(imports VQGAN config)"]
```

Sources: [maskgit/configs/base_config.py](), [maskgit/configs/vqgan_config.py](), [maskgit/configs/maskgit_class_cond_config.py]()

## Configuration Components

The configuration system consists of three main components:

```mermaid
classDiagram
    class BaseConfig {
        +get_config()
        +get_hyper(h)
        -seed: 42
        -image_size: 256
        -batch_size: 256
        -optimizer: ConfigDict
        -num_train_steps: 1,000,000
    }
    
    class VQGANConfig {
        +get_config()
        +get_hyper(h)
        -model_class: "vqgan"
        -vqgan: ConfigDict
        -vqvae: ConfigDict
        -discriminator: ConfigDict
    }
    
    class MaskGITConfig {
        +get_config()
        +get_hyper(h)
        -model_class: "maskgit_class_cond"
        -transformer: ConfigDict
        -mask_scheduling_method: "cosine"
    }
    
    BaseConfig <|-- VQGANConfig
    BaseConfig <|-- MaskGITConfig
    VQGANConfig <.. MaskGITConfig: imports
```

Sources: [maskgit/configs/base_config.py](), [maskgit/configs/vqgan_config.py](), [maskgit/configs/maskgit_class_cond_config.py]()

Each configuration file defines a `get_config()` function that returns a complete configuration, and a `get_hyper()` function that enables parameter sweeping for experimentation.

## Base Configuration

The base configuration ([maskgit/configs/base_config.py]()) defines common parameters used by all models in the MaskGIT system.

Key parameters include:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `seed` | 42 | Random seed for reproducibility |
| `image_size` | 256 | Image dimensions (pixels) |
| `batch_size` | 256 | Training batch size |
| `eval_batch_size` | 64 | Evaluation batch size |
| `dataset` | "imagenet2012" | Dataset identifier |
| `num_train_steps` | 1,000,000 | Total training steps |
| `eval_every_steps` | 100 | Frequency of evaluations |
| `checkpoint_every_steps` | 10,000 | Frequency of checkpoints |

The base configuration also includes detailed optimizer settings:

```
config.optimizer = ml_collections.ConfigDict()
config.optimizer.type = "adam"
config.optimizer.lr = 0.0001
config.optimizer.beta1 = 0.0
config.optimizer.beta2 = 0.999
config.optimizer.lr_schedule = "constant"
```

Sources: [maskgit/configs/base_config.py:19-60]()

## VQGAN Configuration

The VQGAN configuration ([maskgit/configs/vqgan_config.py]()) extends the base configuration with parameters specific to the Vector Quantized GAN tokenizer.

```mermaid
flowchart TD
    subgraph "VQGAN Configuration"
        VQGANConfig["vqgan: ConfigDict"] --> LossType["loss_type: 'non-saturating'"]
        VQGANConfig --> AdversarialLoss["g_adversarial_loss_weight: 0.1"]
        VQGANConfig --> GradPenalty["gradient_penalty: 'r1'"]
        
        VQVAEConfig["vqvae: ConfigDict"] --> Quantizer["quantizer: 'vq'"]
        VQVAEConfig --> CodebookSize["codebook_size: 1024"]
        VQVAEConfig --> ArchParams["filters, num_res_blocks, etc."]
        
        DiscConfig["discriminator: ConfigDict"] --> ChannelMult["channel_multiplier: 1"]
        DiscConfig --> BlurResample["blur_resample: true"]
    end
```

Key sections of the VQGAN configuration include:

1. **VQGAN parameters** - Controls the Vector Quantized GAN training process:
   - Loss type and weights
   - Gradient penalty settings

2. **VQVAE parameters** - Defines the Vector Quantized Variational Autoencoder:
   - Codebook size (1024 tokens)
   - Quantizer type
   - Network architecture (filters, blocks, etc.)
   - Commitment cost and entropy loss settings

3. **Discriminator parameters** - Configures the discriminator network for adversarial training

Sources: [maskgit/configs/vqgan_config.py:21-75]()

## MaskGIT Configuration

The MaskGIT configuration ([maskgit/configs/maskgit_class_cond_config.py]()) extends the base configuration and incorporates the VQGAN configuration for class-conditional image generation.

```mermaid
flowchart TD
    subgraph "MaskGIT Configuration"
        MaskConfig["MaskGIT Class Conditional Config"] --> ModelClass["model_class: 'maskgit_class_cond'"]
        MaskConfig --> ClassParams["num_class: 1000"]
        MaskConfig --> MaskParams["mask_scheduling_method: 'cosine'"]
        
        TransConfig["transformer: ConfigDict"] --> NumLayers["num_layers: 24"]
        TransConfig --> PatchSize["patch_size: 16"]
        TransConfig --> NumEmbeds["num_embeds: 768"]
        TransConfig --> NumHeads["num_heads: 16"]
        TransConfig --> LatentSize["latent_size: 16"]
        
        MaskConfig --> ImportVQGAN["imports VQGAN config"]
    end
```

Key sections include:

1. **General parameters**:
   - Class conditioning (1000 classes for ImageNet)
   - Mask scheduling method ("cosine")
   - Sampling parameters (choice temperature: 4.5)

2. **Transformer architecture**:
   - Number of layers (24)
   - Patch size (16)
   - Embedding dimensions (768)
   - Number of attention heads (16)
   - Dropout rate (0.1)

3. **Imported VQGAN configuration**:
   - Inherits all VQGAN and VQVAE parameters

Sources: [maskgit/configs/maskgit_class_cond_config.py:22-68]()

## Configuration Usage

The configuration system follows these patterns throughout the codebase:

```mermaid
sequenceDiagram
    participant TrainScript as "Training Script"
    participant ConfigModule as "Config Module<br>(get_config)"
    participant ModelFactory as "Model Factory"
    participant Model as "Model Instance"
    
    TrainScript->>ConfigModule: get_config()
    ConfigModule->>ConfigModule: Set default values
    ConfigModule->>TrainScript: Return ConfigDict
    TrainScript->>TrainScript: Modify config if needed
    TrainScript->>ModelFactory: Create model with config
    ModelFactory->>Model: Initialize with config params
    Model->>Model: Access config values<br>during execution
```

Sources: [maskgit/configs/base_config.py:19-60](), [maskgit/configs/vqgan_config.py:21-75](), [maskgit/configs/maskgit_class_cond_config.py:22-68]()

## Configuration Parameter Types

The MaskGIT configuration system organizes parameters into several logical groups:

| Parameter Group | Description | Examples |
|-----------------|-------------|----------|
| Training Parameters | Controls the training process | `num_train_steps`, `batch_size`, `eval_every_steps` |
| Optimization Parameters | Defines optimization algorithms | `optimizer.type`, `optimizer.lr`, `optimizer.beta1` |
| Model Architecture | Defines network structures | `transformer.num_layers`, `vqvae.filters` |
| Loss Functions | Configures loss calculations | `vqgan.g_adversarial_loss_weight`, `vqvae.commitment_cost` |
| Generation Parameters | Controls image generation | `mask_scheduling_method`, `sample_choice_temperature` |

Sources: [maskgit/configs/base_config.py:19-60](), [maskgit/configs/vqgan_config.py:21-75](), [maskgit/configs/maskgit_class_cond_config.py:22-68]()

## Hyperparameter Sweeping

Each configuration file also provides a `get_hyper()` function that enables parameter sweeping for experimental exploration. This function defines which parameters to sweep and their ranges, facilitating systematic investigation of different configurations.

For example, the MaskGIT configuration's `get_hyper()` function sweeps over image sizes and loss computation strategies:

```python
def get_hyper(h):
  return h.product([
      h.sweep("image_size", [256, 512]),
      h.sweep("compute_loss_for_all", [True, False]),
  ], name="config")
```

Sources: [maskgit/configs/maskgit_class_cond_config.py:71-76]()

## Conclusion

The MaskGIT configuration system provides a flexible and modular approach to managing parameters across different components. By using a hierarchical structure, it enables code reuse while allowing specialized components to customize their behavior. The parameter sweeping functionality further supports experimental research by facilitating exploration of different hyperparameter settings.

---

# Page: Base Configuration

# Base Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/configs/base_config.py](maskgit/configs/base_config.py)

</details>



The Base Configuration in MaskGIT establishes the foundational hyperparameters and settings shared across all models in the system. It provides default values for essential parameters related to training, evaluation, optimization, and dataset configuration.

For model-specific configurations, see:
- [MaskGIT Configuration](#5.2) for transformer model settings
- [VQGAN Configuration](#5.3) for tokenizer settings

## Configuration System Overview

MaskGIT uses Google's `ml_collections.ConfigDict` for managing configurations, which provides a flexible, hierarchical structure for organizing hyperparameters with type safety and serialization capabilities.

```mermaid
graph TD
    A["get_config()"] --> B["ConfigDict"]
    B --> C["Core Parameters"]
    B --> D["Optimizer ConfigDict"]
    
    C --> C1["seed, image_size, batch_size, etc."]
    D --> D1["type, lr, beta1, beta2"]
    D --> D2["lr_schedule, lr_max, lr_min, etc."]
```

*Diagram: Base Configuration Structure in base_config.py*

Sources: [maskgit/configs/base_config.py:19-60]()

## Core Parameters

The base configuration defines several categories of parameters that control the behavior of training, evaluation, and model performance.

### Basic Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `seed` | 42 | Random seed for reproducibility |
| `image_size` | 256 | Size of images to process (pixels) |
| `batch_size` | 256 | Training batch size |
| `eval_batch_size` | 64 | Evaluation batch size |
| `dtype` | "float32" | Data type for model parameters |
| `dataset` | "imagenet2012" | Default dataset for training |

Sources: [maskgit/configs/base_config.py:21-27]()

### Training Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_train_steps` | 1,000,000 | Total number of training steps |
| `eval_every_steps` | 100 | Frequency of evaluation during training |
| `checkpoint_every_steps` | 10,000 | Frequency of model checkpointing |
| `polyak_decay` | 0.999 | Exponential moving average decay for weights |
| `batch_norm_group_size` | -1 | Group size for batch normalization |
| `save_train_iter` | False | Whether to save training iterations |
| `shuffle_buffer_size` | 1000 | Size of buffer for dataset shuffling |
| `train_shuffle` | True | Whether to shuffle training data |

Sources: [maskgit/configs/base_config.py:28-36](), [maskgit/configs/base_config.py:43-47]()

### Evaluation Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `eval_num` | 30,000 | Number of examples to evaluate on |
| `eval_avg_num` | 1 | Number of evaluations to average |
| `eval_exact_match` | True | Whether to use exact matching in evaluation |
| `eval_is_splits` | 1 | Number of splits for Inception Score calculation |
| `eval_random_show` | True | Whether to randomly select samples to display |
| `eval_show_num` | 16 | Number of examples to show during evaluation |
| `eval_pad_last_batch` | False | Whether to pad the last batch during evaluation |

Sources: [maskgit/configs/base_config.py:38-46]()

## Optimizer Configuration

The optimizer section defines the optimization algorithm and learning rate schedule used during training.

```mermaid
flowchart TD
    A["config.optimizer"] --> B["optimizer.type='adam'"]
    A --> C["optimizer.lr=0.0001"]
    A --> D["optimizer.beta1=0.0"]
    A --> E["optimizer.beta2=0.999"]
    A --> F["lr_schedule"]
    
    F --> G["lr_schedule='constant'"]
    F --> H["lr_max=1e-4"]
    F --> I["lr_min=0.0"]
    F --> J["lr_warmup_steps=2000"]
    F --> K["lr_decay_steps=98000"]
```

*Diagram: Optimizer Configuration Structure*

Sources: [maskgit/configs/base_config.py:49-59]()

### Optimizer Types and Parameters

The default optimizer is Adam with the following parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `type` | "adam" | Optimization algorithm |
| `lr` | 0.0001 | Base learning rate |
| `beta1` | 0.0 | Adam optimizer first moment decay |
| `beta2` | 0.999 | Adam optimizer second moment decay |

Sources: [maskgit/configs/base_config.py:50-53]()

### Learning Rate Schedule

The learning rate can be controlled with a scheduling mechanism:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `lr_schedule` | "constant" | Type of learning rate schedule |
| `lr_max` | 1e-4 | Maximum learning rate |
| `lr_min` | 0.0 | Minimum learning rate |
| `lr_warmup_steps` | 2,000 | Number of warmup steps |
| `lr_decay_steps` | 98,000 | Number of decay steps |

Sources: [maskgit/configs/base_config.py:55-59]()

## Integration with MaskGIT System

The base configuration serves as the foundation for model-specific configurations in the MaskGIT system. It is imported and extended by other configuration modules.

```mermaid
graph TD
    A["base_config.get_config()"] -->|provides defaults for| B["maskgit_config.py"]
    A -->|provides defaults for| C["vqgan_config.py"]
    
    B --> D["MaskGIT Transformer Configuration"]
    C --> E["VQGAN Tokenizer Configuration"]
    
    D --> F["ImageNet_class_conditional_generator"]
    E --> G["VQGAN Encoder/Decoder"]
    
    F --> H["Class-Conditional Image Generation"]
    F --> I["Region-Based Image Editing"]
    G --> H
    G --> I
```

*Diagram: Configuration System Integration with MaskGIT Components*

Sources: [maskgit/configs/base_config.py:19-60]()

## Hyperparameter Sweeping

The base configuration also includes a `get_hyper` function that enables hyperparameter sweeping for experimentation:

```python
def get_hyper(h):
  return h.product([
      h.sweep("trial", range(1)),
  ], name="config")
```

This function allows for systematic exploration of different hyperparameter combinations during model development and optimization.

Sources: [maskgit/configs/base_config.py:63-66]()

## Usage Example

To access and use the base configuration:

```python
from maskgit.configs import base_config

# Get default configuration
config = base_config.get_config()

# Modify specific parameters
config.batch_size = 128
config.optimizer.lr = 0.0002
config.image_size = 512
```

The base configuration provides sensible defaults while allowing flexibility to customize parameters for specific experiments.

Sources: [maskgit/configs/base_config.py:19-60]()

---

# Page: MaskGIT Configuration

# MaskGIT Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/configs/maskgit_class_cond_config.py](maskgit/configs/maskgit_class_cond_config.py)

</details>



This document details the configuration system for the MaskGIT (Masked Generative Image Transformer) model. It covers the specific parameters and settings used to define the behavior and architecture of the transformer-based model responsible for predicting masked tokens in the image generation process.

For information about the general configuration framework, see [Base Configuration](#5.1). For VQGAN tokenizer configuration, see [VQGAN Configuration](#5.3).

## Configuration Overview

MaskGIT's configuration system defines the parameters for the transformer architecture, masking strategy, training process, and integration with the VQGAN tokenizer. The configuration is structured hierarchically, extending a base configuration with MaskGIT-specific settings.

```mermaid
flowchart TD
    subgraph "MaskGIT Configuration System"
        BaseConfig["Base Configuration"] --> MaskGITConfig["MaskGIT Configuration"]
        VQGANConfig["VQGAN Configuration"] --> MaskGITConfig
        
        MaskGITConfig --> ExpSettings["Experiment Settings"]
        MaskGITConfig --> ModelParams["Model Parameters"]
        MaskGITConfig --> MaskingParams["Masking Parameters"]
        MaskGITConfig --> OptimizerParams["Optimizer Settings"]
        MaskGITConfig --> TransformerConfig["Transformer Architecture"]
        MaskGITConfig --> VQGANSettings["VQGAN Settings"]
    end
```

Sources: [maskgit/configs/maskgit_class_cond_config.py:22-68]()

## Configuration Definition

The MaskGIT configuration is defined in `maskgit_class_cond_config.py` through the `get_config()` function, which:
1. Extends the base configuration
2. Adds MaskGIT-specific parameters 
3. Incorporates VQGAN configuration

Each configuration instance is an `ml_collections.ConfigDict` object containing nested parameters that control model behavior.

Sources: [maskgit/configs/maskgit_class_cond_config.py:22-24]()

## Core Configuration Parameters

### Experiment Settings

These parameters define the basic experiment setup:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `experiment` | `"maskgit_class_cond"` | Identifier for the experiment |
| `model_class` | `"maskgit_class_cond"` | Model class to use |
| `sequence_order` | `"horizontal"` | Order to process token sequences |

Sources: [maskgit/configs/maskgit_class_cond_config.py:24-27]()

### Model and Training Parameters

These settings control the model size, training process, and evaluation:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_class` | `1000` | Number of classes (for ImageNet) |
| `batch_size` | `256` | Training batch size |
| `eval_batch_size` | `8` | Evaluation batch size |
| `image_size` | `256` | Input/output image resolution |
| `num_train_steps` | `2,000,000` | Total training steps |
| `eval_every_steps` | `10,000` | Steps between evaluations |
| `checkpoint_every_steps` | `10,000` | Steps between checkpoints |
| `eval_show_num` | `16` | Number of examples to show in evaluation |
| `eval_num` | `50,000` | Number of evaluation examples |
| `eval_avg_num` | `3` | Number of times to average evaluation |
| `eval_exact_match` | `True` | Whether to require exact matches in evaluation |

Sources: [maskgit/configs/maskgit_class_cond_config.py:29-39]()

### Masking and Sampling Parameters

These parameters control the token masking and prediction process that is central to MaskGIT:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `compute_loss_for_all` | `False` | Whether to compute loss for all tokens or just masked ones |
| `label_smoothing` | `0.1` | Label smoothing factor for loss calculation |
| `mask_scheduling_method` | `"cosine"` | Schedule for token masking during decoding |
| `sample_choice_temperature` | `4.5` | Temperature for token sampling |
| `min_masking_rate` | `0.5` | Minimum masking rate for training |

```mermaid
flowchart LR
    subgraph "Masking Configuration Impact"
        MaskSchedule["mask_scheduling_method: cosine"] --> TokenMasking["Token Masking Strategy"]
        Temperature["sample_choice_temperature: 4.5"] --> TokenSelection["Token Selection"]
        MinRate["min_masking_rate: 0.5"] --> MaskingBounds["Masking Bounds"]
        
        TokenMasking --> Decoding["Decoding Process"]
        TokenSelection --> Decoding
        MaskingBounds --> Decoding
        
        Decoding --> ImageGeneration["Image Generation"]
    end
```

Sources: [maskgit/configs/maskgit_class_cond_config.py:41-46]()

### Optimizer Configuration

These settings define the optimization process for training:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `optimizer.lr` | `0.0001` | Learning rate |
| `optimizer.beta1` | `0.9` | Adam optimizer beta1 parameter |
| `optimizer.beta2` | `0.96` | Adam optimizer beta2 parameter |
| `optimizer.warmup_steps` | `5000` | Learning rate warmup steps |
| `optimizer.weight_decay` | `4.5e-2` | Weight decay regularization |

Sources: [maskgit/configs/maskgit_class_cond_config.py:48-52]()

## Transformer Architecture Configuration

The transformer architecture is defined by a nested `ConfigDict` with these parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_layers` | `24` | Number of transformer layers |
| `patch_size` | `16` | Size of image patches |
| `num_embeds` | `768` | Dimension of embedding vectors |
| `intermediate_size` | `3072` | Size of intermediate feed-forward layer |
| `num_heads` | `16` | Number of attention heads |
| `dropout_rate` | `0.1` | Dropout probability |
| `mask_token_id` | `-1` | ID for mask tokens |
| `latent_size` | `16` | Size of latent grid (tokens per dimension) |

```mermaid
graph TD
    subgraph "MaskGIT Transformer Architecture"
        Input["Image Tokens (16×16 grid)"] --> Embedding["Token Embedding (dim=768)"]
        Embedding --> TransformerStack["Transformer Stack (24 layers)"]
        
        subgraph "Transformer Layer Details"
            Attention["Self-Attention (16 heads)"] --> FF["Feed-Forward Network (dim=3072)"]
            FF --> Dropout["Dropout (rate=0.1)"]
        end
        
        TransformerStack --> TokenPrediction["Token Prediction"]
        TokenPrediction --> Output["Generated Tokens"]
    end
```

Sources: [maskgit/configs/maskgit_class_cond_config.py:54-62]()

## VQGAN Integration

MaskGIT incorporates VQGAN configuration settings directly:

```python
vqgan_cf = vqgan_config.get_config()
config.vqgan = vqgan_cf.vqgan
config.vqvae = vqgan_cf.vqvae
```

These settings control the VQGAN tokenizer that converts images to and from discrete tokens. For detailed information about these parameters, see [VQGAN Configuration](#5.3).

Sources: [maskgit/configs/maskgit_class_cond_config.py:64-66]()

## Hyperparameter Tuning

The configuration system includes support for hyperparameter sweeps through the `get_hyper()` function. By default, it provides options to explore:

- Different image resolutions (`256` or `512`)
- Whether to compute loss for all tokens or just masked ones

```mermaid
flowchart TD
    subgraph "Hyperparameter Sweep"
        HyperSwitch["get_hyper() Function"]
        
        HyperSwitch --> ImageSize["image_size: [256, 512]"]
        HyperSwitch --> LossCompute["compute_loss_for_all: [True, False]"]
        
        ImageSize --> Combinations["4 Possible Configurations"]
        LossCompute --> Combinations
    end
```

Sources: [maskgit/configs/maskgit_class_cond_config.py:71-76]()

## Complete Configuration Structure

The full MaskGIT configuration combines all these elements into a unified structure that defines the model's behavior:

| Configuration Level | Key Parameters | Purpose |
|--------------------|----------------|---------|
| Base Settings | `experiment`, `model_class`, `sequence_order` | General experiment setup |
| Model Parameters | `num_class`, `batch_size`, `image_size` | Control model size and training |
| Masking Parameters | `mask_scheduling_method`, `sample_choice_temperature` | Define token masking strategy |
| Optimizer | `lr`, `beta1`, `beta2`, `warmup_steps` | Control optimization process |
| Transformer | `num_layers`, `num_heads`, `num_embeds` | Define transformer architecture |
| VQGAN | (Imported from VQGAN config) | Control tokenization process |

Sources: [maskgit/configs/maskgit_class_cond_config.py:22-68]()

---

# Page: VQGAN Configuration

# VQGAN Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/configs/vqgan_config.py](maskgit/configs/vqgan_config.py)

</details>



This document details the configuration parameters for the VQGAN (Vector Quantized Generative Adversarial Network) tokenizer used in MaskGIT. VQGAN serves as the discrete tokenizer that converts images to and from tokens that the MaskGIT transformer can process. For information about the MaskGIT transformer configuration, see [MaskGIT Configuration](#5.2).

## Configuration Structure Overview

The VQGAN configuration is defined in the codebase through a hierarchical structure of parameters that control various aspects of the model's behavior, training, and architecture.

```mermaid
graph TD
    subgraph "VQGAN Configuration Structure"
        VQGANConfig["VQGANConfig"] --> General["General Training Parameters"]
        VQGANConfig --> Optimizer["Optimizer Parameters"]
        VQGANConfig --> VQGANSpecific["VQGAN-specific Parameters"]
        VQGANConfig --> VQVAESpecific["VQVAE-specific Parameters"]
        VQGANConfig --> DiscConfig["Discriminator Parameters"]
        VQGANConfig --> TauAnneal["Tau Annealing Parameters"]
        
        VQVAESpecific --> Quantizer["Quantizer Settings"]
        VQVAESpecific --> Architecture["VQVAE Architecture"]
        VQVAESpecific --> LossSettings["Loss Settings"]
    end
```

Sources: [maskgit/configs/vqgan_config.py:21-75]()

## VQGAN System Components

The following diagram illustrates the main components of the VQGAN system and how they relate to the configuration parameters:

```mermaid
graph TD
    subgraph "VQGAN System"
        Image["Input Image"] --> Encoder["Encoder"]
        Encoder --> LatentRep["Latent Representation"]
        LatentRep --> VQ["Vector Quantizer"]
        VQ --> QuantizedLatent["Quantized Latent"]
        QuantizedLatent --> Decoder["Decoder"]
        Decoder --> ReconImage["Reconstructed Image"]
        
        VQ <--> Codebook["Codebook 
        vqvae.codebook_size = 1024
        vqvae.embedding_dim = 256"]
        
        ReconImage --> Discriminator["Discriminator
        discriminator.channel_multiplier
        discriminator.blur_resample"]
        
        Image --> Discriminator
    end
    
    subgraph "Loss Components"
        RecLoss["Reconstruction Loss"] --> TotalLoss["Total Loss"]
        CommitLoss["Commitment Loss
        vqvae.commitment_cost = 0.25"] --> TotalLoss
        AdvLoss["Adversarial Loss
        vqgan.g_adversarial_loss_weight = 0.1"] --> TotalLoss
        PercLoss["Perceptual Loss
        perceptual_loss_weight = 0.1"] --> TotalLoss
        EntLoss["Entropy Loss
        vqvae.entropy_loss_ratio = 0.1"] --> TotalLoss
    end
```

Sources: [maskgit/configs/vqgan_config.py:43-64]()

## General Training Configuration

The general training configuration specifies model-wide parameters that control training behavior and evaluation settings.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `model_class` | `"vqgan"` | Specifies this is a VQGAN model |
| `d_step_per_g_step` | 1 | Number of discriminator updates per generator update |
| `image_size` | 256 | Size of input images (width and height) |
| `batch_size` | 256 | Training batch size |
| `eval_batch_size` | 128 | Evaluation batch size |
| `eval_every_steps` | 10,000 | Frequency of evaluation in training steps |
| `num_train_steps` | 1,000,000 | Total number of training steps |
| `pretrained_image_model` | True | Whether to use a pretrained image model for perceptual loss |
| `perceptual_loss_weight` | 0.1 | Weight for perceptual loss component |
| `perceptual_loss_on_logit` | False | Whether to compute perceptual loss on logits |
| `eval_exact_match` | True | Whether to use exact matching for evaluation |
| `eval_num` | 50,000 | Number of examples to evaluate on |

Sources: [maskgit/configs/vqgan_config.py:24-35]()

## Optimizer Configuration

The optimizer configuration controls learning parameters for both the generator and discriminator.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `optimizer.lr` | None | Global learning rate (not used when g_lr and d_lr are set) |
| `optimizer.beta1` | 0.0 | First moment decay rate for Adam optimizer |
| `optimizer.beta2` | 0.99 | Second moment decay rate for Adam optimizer |
| `optimizer.g_lr` | 0.0001 | Generator learning rate |
| `optimizer.d_lr` | 0.0001 | Discriminator learning rate |

Sources: [maskgit/configs/vqgan_config.py:37-41]()

## VQGAN-specific Configuration

These parameters specifically control the GAN training aspects of VQGAN.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `vqgan.loss_type` | `"non-saturating"` | Type of GAN loss function |
| `vqgan.g_adversarial_loss_weight` | 0.1 | Weight for generator adversarial loss |
| `vqgan.gradient_penalty` | `"r1"` | Type of gradient penalty applied to discriminator |
| `vqgan.grad_penalty_cost` | 10.0 | Cost factor for gradient penalty |

Sources: [maskgit/configs/vqgan_config.py:43-47]()

## VQVAE-specific Configuration

The VQVAE configuration controls the vector quantization mechanism and the encoder-decoder architecture.

### Quantizer Settings

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `vqvae.quantizer` | `"vq"` | Type of vector quantizer to use |
| `vqvae.codebook_size` | 1024 | Number of discrete codes in the codebook |
| `vqvae.embedding_dim` | 256 | Dimension of each codebook vector |
| `vqvae.entropy_loss_ratio` | 0.1 | Weight for entropy loss |
| `vqvae.entropy_temperature` | 0.01 | Temperature parameter for entropy calculation |
| `vqvae.entropy_loss_type` | `"softmax"` | Type of entropy loss computation |
| `vqvae.commitment_cost` | 0.25 | Weight for commitment loss in VQ-VAE |

### Architecture Settings

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `vqvae.filters` | 128 | Base number of filters in convolutional layers |
| `vqvae.num_res_blocks` | 2 | Number of residual blocks in encoder and decoder |
| `vqvae.channel_multipliers` | [1, 1, 2, 2, 4] | Multipliers for channels at different resolution levels |
| `vqvae.conv_downsample` | False | Whether to use convolution for downsampling |
| `vqvae.activation_fn` | `"swish"` | Activation function used throughout the network |
| `vqvae.norm_type` | `"GN"` | Normalization type (Group Normalization) |

Sources: [maskgit/configs/vqgan_config.py:49-64]()

## VQVAE Architecture Visualization

```mermaid
flowchart TD
    subgraph "VQVAE Architecture"
        Input["Input Image"] --> Encoder

        subgraph "Encoder"
            Encoder["Initial Convolution
            filters = 128"] --> EncoderDownsample["Downsampling Layers
            channel_multipliers = [1,1,2,2,4]"]
            EncoderDownsample --> EncoderResBlocks["Residual Blocks
            num_res_blocks = 2"]
        end

        EncoderResBlocks --> LatentSpace["Latent Space"]
        
        LatentSpace --> VQ["Vector Quantizer
        codebook_size = 1024
        embedding_dim = 256"]
        
        VQ --> QuantizedLatent["Quantized Latent"]
        
        QuantizedLatent --> Decoder
        
        subgraph "Decoder"
            Decoder["Initial Convolution"] --> DecoderResBlocks["Residual Blocks
            num_res_blocks = 2"]
            DecoderResBlocks --> DecoderUpsample["Upsampling Layers
            channel_multipliers reversed"]
        end
        
        DecoderUpsample --> Output["Reconstructed Image"]
    end
```

Sources: [maskgit/configs/vqgan_config.py:58-63]()

## Discriminator Configuration

The discriminator is a critical component of the VQGAN that helps improve the quality of reconstructed images.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `discriminator.channel_multiplier` | 1 | Multiplier for discriminator channel depths |
| `discriminator.blur_resample` | True | Whether to apply blur during resampling operations |

Sources: [maskgit/configs/vqgan_config.py:66-68]()

## Tau Annealing Configuration

Tau annealing controls temperature parameters that affect the sharpness of probability distributions during training.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `tau_anneal.tau_max` | 1.0 | Maximum value for temperature parameter |
| `tau_anneal.tau_min` | 0.6 | Minimum value for temperature parameter |
| `tau_anneal.tau_warmup_steps` | 0 | Number of warmup steps before annealing begins |
| `tau_anneal.tau_decay_steps` | 100,000 | Number of steps over which to anneal tau from max to min |

Sources: [maskgit/configs/vqgan_config.py:70-74]()

## Configuration Loading and Usage

The VQGAN configuration is initialized through the `get_config()` function in the vqgan_config.py file. It builds on the base configuration and adds VQGAN-specific parameters.

```mermaid
flowchart TD
    BaseConfig["base_config.get_config()"] --> VQGANConfig["VQGAN Configuration"]
    VQGANConfig --> TrainVQGAN["Train VQGAN Model"]
    VQGANConfig --> EvaluateVQGAN["Evaluate VQGAN Model"]
    TrainVQGAN --> TrainedModel["Trained VQGAN Tokenizer"]
    TrainedModel --> MaskGIT["Use in MaskGIT System"]
```

Sources: [maskgit/configs/vqgan_config.py:21-23]()

## Default Configuration Example

Below is a summary of the complete default VQGAN configuration as specified in the codebase:

```
model_class: "vqgan"
d_step_per_g_step: 1
image_size: 256
batch_size: 256
eval_batch_size: 128
eval_every_steps: 10,000
num_train_steps: 1,000,000
pretrained_image_model: True
perceptual_loss_weight: 0.1
perceptual_loss_on_logit: False
eval_exact_match: True
eval_num: 50,000

optimizer:
  lr: None
  beta1: 0.0
  beta2: 0.99
  g_lr: 0.0001
  d_lr: 0.0001

vqgan:
  loss_type: "non-saturating"
  g_adversarial_loss_weight: 0.1
  gradient_penalty: "r1"
  grad_penalty_cost: 10.0

vqvae:
  quantizer: "vq"
  codebook_size: 1024
  entropy_loss_ratio: 0.1
  entropy_temperature: 0.01
  entropy_loss_type: "softmax"
  commitment_cost: 0.25
  filters: 128
  num_res_blocks: 2
  channel_multipliers: [1, 1, 2, 2, 4]
  embedding_dim: 256
  conv_downsample: False
  activation_fn: "swish"
  norm_type: "GN"

discriminator:
  channel_multiplier: 1
  blur_resample: True

tau_anneal:
  tau_max: 1.0
  tau_min: 0.6
  tau_warmup_steps: 0
  tau_decay_steps: 100,000
```

Sources: [maskgit/configs/vqgan_config.py:21-75]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/libml/losses.py](maskgit/libml/losses.py)
- [maskgit/nets/discriminator.py](maskgit/nets/discriminator.py)
- [maskgit/nets/layers.py](maskgit/nets/layers.py)

</details>



This page provides a deep dive into the implementation details of MaskGIT's various components, including neural network architectures, loss functions, mask scheduling algorithms, and other technical aspects of the system. For a high-level overview of the system architecture, see [System Architecture](#2).

## Core Implementation Components

MaskGIT is implemented through several key components that work together to enable masked generative image transformation. This page focuses on the fundamental building blocks and algorithms that power the system.

```mermaid
graph TD
    subgraph "MaskGIT Implementation Components"
        NNL["Neural Network Layers"]
        DISC["Discriminator"]
        LOSS["Loss Functions"]
        MASK["Mask Scheduling"]
        VQ["Vector Quantization"]
        TRANS["Transformer"]
        
        NNL --> DISC
        NNL --> TRANS
        NNL --> VQ
        LOSS --> DISC
        LOSS --> TRANS
        LOSS --> VQ
        MASK --> TRANS
    end
```

Sources: All files reviewed

## Neural Network Layers

MaskGIT implements several custom neural network layers and utilities to support its architecture.

### Normalization Layers

The system provides a `get_norm_layer` function that returns the appropriate normalization layer based on the specified type:

- **BatchNorm** - Standard batch normalization (default)
- **LayerNorm** - Layer normalization for transformer components
- **GroupNorm** - Group normalization as an alternative to BatchNorm

```mermaid
graph TD
    GetNorm["get_norm_layer()"]
    BN["BatchNorm"]
    LN["LayerNorm"]
    GN["GroupNorm"]
    
    GetNorm -->|"norm_type='BN'"| BN
    GetNorm -->|"norm_type='LN'"| LN
    GetNorm -->|"norm_type='GN'"| GN
```

Sources: [maskgit/nets/layers.py:49-66]()

### Resampling Operations

The codebase includes custom implementations for upsampling and downsampling operations:

- **upsample** - Increases spatial dimensions using nearest neighbor interpolation
- **dsample** - Reduces spatial dimensions using custom average pooling
- **tensorflow_style_avg_pooling** - Implementation that matches TensorFlow's behavior

```mermaid
flowchart LR
    subgraph "Resampling Operations"
        UP["upsample(x, factor=2)"]
        DOWN["dsample(x)"]
        TFPOOL["tensorflow_style_avg_pooling()"]
    
        UP -->|"Resize using\nnearest neighbor"| UPOUT["(n, h*factor, w*factor, c)"]
        X1["(n, h, w, c)"] --> UP
        
        X2["(n, h, w, c)"] --> DOWN
        DOWN -->|"Average pooling\nstride 2"| DOWNOUT["(n, h/2, w/2, c)"]
        
        DOWN --> TFPOOL
    end
```

Sources: [maskgit/nets/layers.py:69-101]()

## Discriminator Architecture

MaskGIT uses a StyleGAN-inspired discriminator for adversarial training of the VQGAN component.

### BlurPool2D

The discriminator implements `BlurPool2D` for anti-aliased downsampling, helping maintain shift invariance:

```mermaid
flowchart TD
    subgraph "BlurPool2D Implementation"
        INIT["Initialize Filter\n(sizes 3-7 supported)"]
        FILTER["Create 2D Filter\nfrom Tensor Product"]
        NORM["Normalize Filter"]
        TILE["Tile Filter for\nChannel-Wise Application"]
        CONV["Apply as Depthwise\nConvolution"]
        
        INIT --> FILTER
        FILTER --> NORM
        NORM --> TILE
        TILE --> CONV
        INPUT["Input Features"] --> CONV
        CONV --> OUTPUT["Downsampled Features"]
    end
```

Sources: [maskgit/nets/discriminator.py:42-87]()

### ResBlock

The discriminator uses residual blocks for feature processing and downsampling:

```mermaid
flowchart TD
    subgraph "ResBlock Architecture"
        CONV1["3×3 Conv"]
        ACT1["Leaky ReLU"]
        DOWN["BlurPool2D or dsample"]
        CONV2["3×3 Conv"]
        ACT2["Leaky ReLU"]
        
        RESDOWN["Residual Downsampling Path"]
        CONV1x1["1×1 Conv"]
        
        ADD["Add"]
        NORM["Normalize by 1/sqrt(2)"]
        
        INPUT["Input"] --> CONV1
        CONV1 --> ACT1
        ACT1 --> DOWN
        DOWN --> CONV2
        CONV2 --> ACT2
        
        INPUT --> RESDOWN
        RESDOWN --> CONV1x1
        
        ACT2 --> ADD
        CONV1x1 --> ADD
        ADD --> NORM
        NORM --> OUTPUT["Output"]
    end
```

Sources: [maskgit/nets/discriminator.py:90-117]()

### Full Discriminator Network

The complete discriminator progressively downsamples the input image through a series of residual blocks:

```mermaid
flowchart TD
    subgraph "Discriminator Architecture"
        CONV1["Initial 3×3 Conv"]
        ACT1["Leaky ReLU"]
        
        RESBLOCKS["Multiple ResBlocks\n(Progressive Downsampling)"]
        
        CONVFINAL["Final 3×3 Conv"]
        ACTFINAL["Leaky ReLU"]
        
        FLATTEN["Flatten"]
        DENSE1["Dense Layer"]
        DENSEACT["Leaky ReLU"]
        DENSEOUT["Output Dense (1)"]
        
        INPUT["Input Image"] --> CONV1
        CONV1 --> ACT1
        ACT1 --> RESBLOCKS
        RESBLOCKS --> CONVFINAL
        CONVFINAL --> ACTFINAL
        ACTFINAL --> FLATTEN
        FLATTEN --> DENSE1
        DENSE1 --> DENSEACT
        DENSEACT --> DENSEOUT
        DENSEOUT --> OUTPUT["Discriminator Score"]
    end
```

The number of filters at each resolution is determined by a configuration dictionary, with the option to scale capacity using a `channel_multiplier` parameter.

Sources: [maskgit/nets/discriminator.py:120-161]()

## Loss Functions

MaskGIT implements various loss functions to support both VQGAN training and masked token prediction.

### Distance Calculations and Utilities

For vector quantization and similarity calculations, efficient implementations are provided:

- **squared_euclidean_distance** - Computes pairwise distances efficiently
- **l1_loss** and **l2_loss** - Standard L1 and L2 loss functions
- **sigmoid_cross_entropy_with_logits** - Numerically stable implementation 

```mermaid
flowchart LR
    subgraph "Distance and Loss Utilities"
        SED["squared_euclidean_distance()"]
        L1["l1_loss()"]
        L2["l2_loss()"]
        BCE["sigmoid_cross_entropy_with_logits()"]
        
        SED -->|"a2 - 2*ab + b2"| SEDOUT["Pairwise Distances"]
        L1 -->|"mean(abs(diff))"| L1OUT["L1 Loss"]
        L2 -->|"mean(square(diff))"| L2OUT["L2 Loss"]
        BCE -->|"Stable Formula"| BCEOUT["Binary Cross Entropy"]
    end
```

Sources: [maskgit/libml/losses.py:21-88](), [maskgit/libml/losses.py:123-132]()

### GAN Losses

For adversarial training, MaskGIT provides:

- **generator_loss** - Supports hinge or non-saturating formulations
- **discriminator_loss** - Complementary discriminator objectives 
- **r1_gradient_penalty** - Regularization for stable GAN training

```mermaid
flowchart TD
    subgraph "GAN Loss Functions"
        DLOSS["discriminator_loss()"]
        GLOSS["generator_loss()"]
        R1["r1_gradient_penalty()"]
        
        DLOSS -->|"loss_type='hinge'"| DHINGE["relu(1-real) + relu(1+fake)"]
        DLOSS -->|"loss_type='non-saturating'"| DBCE["BCE for real/fake"]
        
        GLOSS -->|"loss_type='hinge'"| GHINGE["-mean(fake_logit)"]
        GLOSS -->|"loss_type='non-saturating'"| GBCE["BCE with ones"]
        
        R1 --> GRADPEN["Gradient Penalty"]
    end
```

Sources: [maskgit/libml/losses.py:213-241](), [maskgit/libml/losses.py:135-168]()

### Masked Modeling Losses

For training the transformer component, MaskGIT uses:

- **sequence_cross_entropy_loss** - For token prediction
- **weighted_sequence_cross_entropy_loss** - With position-specific weights
- **apply_label_smoothing** - Optional regularization for classification

```mermaid
flowchart TD
    subgraph "Masked Modeling Losses"
        SEQ["sequence_cross_entropy_loss()"]
        WSEQ["weighted_sequence_cross_entropy_loss()"]
        LS["apply_label_smoothing()"]
        
        SEQ -->|"One-hot + log_softmax"| SEQOUT["Token Prediction Loss"]
        WSEQ -->|"Weighted by position"| WSEQOUT["Weighted Token Loss"]
        LS -->|"Smooth target distribution"| LSOUT["Smoothed Targets"]
        
        WSEQ --> LS
    end
```

Sources: [maskgit/libml/losses.py:241-280](), [maskgit/libml/losses.py:91-120]()

### Vector Quantization Losses

For the VQGAN's vector quantizer:

- **get_perplexity** - Measures codebook utilization
- **entropy_loss** - Encourages diverse codebook usage

```mermaid
flowchart LR
    subgraph "Vector Quantization Losses"
        PERP["get_perplexity()"]
        ENT["entropy_loss()"]
        
        PERP -->|"exp(-sum(p*log(p)))"| PERPOUT["Codebook Perplexity"]
        ENT -->|"sample_entropy - avg_entropy"| ENTOUT["Diversity Loss"]
    end
```

Sources: [maskgit/libml/losses.py:177-210]()

## Parallel Decoding Process

The parallel decoding algorithm is a key innovation in MaskGIT, enabling efficient non-autoregressive generation.

### Mask Scheduling

The mask scheduler determines how many tokens remain masked at each decoding iteration:

```mermaid
flowchart LR
    subgraph "Mask Scheduling Algorithms"
        MS["Mask Scheduler"]
        
        MS -->|"t/T ratio"| COS["Cosine Schedule\ncos(π/2 * ratio)"]
        MS -->|"t/T ratio"| UNI["Uniform Schedule\n1 - ratio"]
        MS -->|"t/T ratio"| POW["Power Schedule\n1 - ratio^exponent"]
        
        COS --> RATIO["Mask Ratio at Step t"]
        UNI --> RATIO
        POW --> RATIO
        
        RATIO -->|"Controls"| MASK["Number of\nTokens to Mask"]
    end
```

The cosine schedule is the default choice as it provides a smooth token revealing process with more aggressive revealing in the middle iterations.

Sources: All files reviewed

## Neural Network Design Principles

MaskGIT's implementation follows several design principles for efficient deep learning:

1. **Numerical Stability** - Custom implementations of loss functions to ensure stable training
2. **Optimization for JAX** - Use of JAX-specific patterns like `vmap` for vectorization
3. **Configurable Architecture** - Components parameterized through configuration objects

### Implementation Pattern Example

Below is a representative pattern of how components are implemented in MaskGIT:

```mermaid
flowchart TD
    subgraph "Implementation Pattern"
        CONFIG["Configuration Object"]
        MODULE["Flax Module Definition"]
        FUNCS["Utility Functions"]
        
        CONFIG --> MODULE
        FUNCS --> MODULE
        
        MODULE -->|"setup()"| PARAMS["Initialize Parameters"]
        MODULE -->|"__call__()"| FORWARD["Forward Pass Logic"]
        
        PARAMS --> FORWARD
    end
```

Sources: [maskgit/nets/discriminator.py:120-161](), [maskgit/nets/layers.py:49-66]()

## Summary

MaskGIT's implementation consists of carefully designed neural network components, loss functions, and algorithms that work together to enable high-quality image generation and editing. The codebase uses modern deep learning techniques and is implemented with a focus on efficiency and numerical stability.

For more specific details on particular aspects, see:
- [Loss Functions](#6.1) for in-depth coverage of the loss implementations
- [Mask Scheduling](#6.2) for details on the parallel decoding process
- [Neural Network Components](#6.3) for more information on the custom layers

Sources: All files reviewed

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/libml/losses.py](maskgit/libml/losses.py)

</details>



This page documents the loss functions used in training the MaskGIT system. These functions are critical components for both the VQGAN tokenizer training and the MaskGIT transformer's masked modeling training.

## Overview

The MaskGIT system employs various loss functions across its components:

1. **VQGAN Training**:
   - Generator and discriminator losses for adversarial training
   - Reconstruction losses (L1/L2)
   - Gradient penalty for GAN stability
   - Vector quantization-related losses

2. **MaskGIT Transformer Training**:
   - Cross-entropy losses for masked token prediction

The diagram below illustrates how different loss functions fit into the MaskGIT system:

```mermaid
graph TD
    subgraph "MaskGIT System Loss Functions"
        VQGAN["VQGAN Training"] --> GL["Generator Loss"]
        VQGAN --> DL["Discriminator Loss"]
        VQGAN --> RecL["Reconstruction Loss<br/>L1/L2"]
        VQGAN --> GP["Gradient Penalty"]
        VQGAN --> VQL["Vector Quantization<br/>Related Losses"]
        
        Transformer["MaskGIT Transformer Training"] --> SCE["Sequence Cross-Entropy Loss"]
        Transformer --> WSCE["Weighted Cross-Entropy Loss"]
    end
```

Sources: [maskgit/libml/losses.py:15-16]()

## GAN-Related Loss Functions

### Generator Loss

The generator loss encourages the generator to produce images that the discriminator classifies as real. MaskGIT implements two types:

1. **Hinge Loss**: Minimizes the negative of the discriminator's output on fake images.
2. **Non-Saturating Loss**: Uses cross-entropy to encourage the discriminator to classify fake images as real.

```mermaid
flowchart LR
    FI["Fake Image"] --> D["Discriminator"]
    D --> FL["Fake Logit"]
    FL --> GL["Generator Loss"]
    GL -->|"Hinge"| HL["−mean(fake_logit)"]
    GL -->|"Non-Saturating"| NSL["CE(ones, fake_logit)"]
```

Sources: [maskgit/libml/losses.py:228-238]()

### Discriminator Loss

The discriminator loss encourages correct classification of real and fake images:

1. **Hinge Loss**: `relu(1.0 - real_logit) + relu(1.0 + fake_logit)`
2. **Non-Saturating Loss**: Uses cross-entropy for classifying real as real and fake as fake

```mermaid
flowchart TD
    RI["Real Image"] --> D1["Discriminator"]
    FI["Fake Image"] --> D2["Discriminator"]
    D1 --> RL["Real Logit"]
    D2 --> FL["Fake Logit"]
    RL --> DL["Discriminator Loss"]
    FL --> DL
    DL -->|"Hinge"| HL["relu(1−real) + relu(1+fake)"]
    DL -->|"Non-Saturating"| NSL["CE(ones, real) + CE(zeros, fake)"]
```

Sources: [maskgit/libml/losses.py:213-225]()

### R1 Gradient Penalty

The R1 gradient penalty regularizes the discriminator by penalizing the squared gradient norm with respect to real data inputs, improving GAN training stability:

```python
gradient = gradient.reshape((x.shape[0], -1))
penalty = jnp.sum(jnp.square(gradient), axis=-1)
penalty = jnp.mean(penalty) * penalty_cost
```

Sources: [maskgit/libml/losses.py:135-141]()

### Reconstruction Losses

MaskGIT uses both L1 and L2 losses for image reconstruction:

- **L1 Loss**: Mean absolute error between original and reconstructed images
- **L2 Loss**: Mean squared error between original and reconstructed images

```mermaid
flowchart LR
    OI["Original Image"] --> D["Difference"]
    RI["Reconstructed Image"] --> D
    D -->|"mean(abs(diff))"| L1["L1 Loss"]
    D -->|"mean(square(diff))"| L2["L2 Loss"]
```

Sources: [maskgit/libml/losses.py:123-132]()

## Masked Modeling Loss Functions

### Sequence Cross-Entropy Loss

This loss function measures how accurately the transformer predicts masked tokens:

```mermaid
flowchart LR
    L["Labels<br/>(Ground Truth Tokens)"] --> OH["One-Hot Encoding"]
    P["Predictions<br/>(Logits)"] --> LS["Log Softmax"]
    OH --> CE["Cross-Entropy"]
    LS --> CE
    CE -->|"−mean(sum(logprobs * labels))"| Loss["Loss"]
```

Implementation details:
```python
labels_one_hot = jax.nn.one_hot(labels, num_classes)
logprobs = jax.nn.log_softmax(logits, axis=-1)
return -jnp.mean(jnp.sum(logprobs * labels_one_hot, axis=-1))
```

Sources: [maskgit/libml/losses.py:241-255]()

### Weighted Sequence Cross-Entropy Loss

This extends the standard cross-entropy loss by:
1. Allowing different weights for different tokens
2. Supporting label smoothing for better generalization

```mermaid
flowchart TD
    L["Labels"] --> OH["One-Hot Encoding"]
    OH --> LS["Label Smoothing"]
    P["Predictions"] --> LSM["Log Softmax"]
    LS --> CE["Cross-Entropy"]
    LSM --> CE
    CE --> W["Apply Weights"]
    W -->|"mean(weighted loss)"| Loss["Final Loss"]
```

Sources: [maskgit/libml/losses.py:258-280]()

## Auxiliary Loss Functions

### Label Smoothing

Label smoothing transforms one-hot labels to soft labels, which helps reduce overconfidence and improve generalization:

```python
on_value = 1.0 - label_smoothing
num_classes = one_hot_targets.shape[-1]
off_value = label_smoothing / num_classes
one_hot_targets = one_hot_targets * on_value + off_value
```

This transforms one-hot vectors from `[0,0,1,0,0]` to something like `[0.01,0.01,0.95,0.01,0.01]`.

Sources: [maskgit/libml/losses.py:91-120]()

### Perplexity Calculation

Perplexity measures the diversity of the learned discrete codes in the VQGAN's vector quantizer:

```mermaid
flowchart LR
    I["Input Probabilities"] --> MP["Mean Probabilities"]
    MP --> E["Entropy"]
    E -->|"exp(−sum(p * log(p)))"| P["Perplexity"]
```

A higher perplexity indicates a more uniform usage of the codebook entries, which is desirable for effective representation.

Sources: [maskgit/libml/losses.py:177-187]()

### Entropy Loss

Entropy loss helps prevent "codebook collapse" in the VQGAN's vector quantizer by encouraging a uniform distribution of codes:

```python
avg_probs = jnp.mean(target_probs, axis=0)
avg_entropy = -jnp.sum(avg_probs * jnp.log(avg_probs + 1e-5))
sample_entropy = -jnp.mean(jnp.sum(target_probs * log_probs, axis=-1))
loss = sample_entropy - avg_entropy
```

The loss attempts to maximize the difference between individual sample entropy and average entropy across all samples.

Sources: [maskgit/libml/losses.py:190-210]()

## Integration in the MaskGIT System

The following diagram shows how these loss functions fit into the overall MaskGIT training process:

```mermaid
graph TD
    subgraph "MaskGIT Training System"
        subgraph "VQGAN Training"
            Image["Input Image"] --> Encoder["VQVAE Encoder"]
            Encoder --> VQ["Vector Quantizer"]
            VQ --> Decoder["VQVAE Decoder"]
            Decoder --> RecImg["Reconstructed Image"]
            
            RecImg --> RecLoss["Reconstruction Loss<br/>(L1/L2)"]
            VQ --> Perplexity["Perplexity Loss"]
            VQ --> EntropyLoss["Entropy Loss"]
            
            RecImg --> Disc["Discriminator"]
            Image --> Disc
            
            Disc --> DLoss["Discriminator Loss"]
            Disc --> GradPenalty["R1 Gradient Penalty"]
            RecImg --> GLoss["Generator Loss"]
        end
        
        subgraph "MaskGIT Transformer Training"
            VQ --> Tokens["Image Tokens"]
            Tokens --> Masking["Apply Random Masking"]
            Masking --> MaskedTokens["Masked Token Sequence"]
            MaskedTokens --> Transformer["Transformer Model"]
            Transformer --> TokenPreds["Token Predictions"]
            TokenPreds --> CrossEntropy["Sequence Cross-Entropy Loss"]
            Tokens --> CrossEntropy
        end
    end
```

Sources: [maskgit/libml/losses.py:15-16](), [maskgit/libml/losses.py:241-280]()

## References to Related Components

For more information on:
- The VQGAN component, see [VQGAN Tokenizer](#2.1)
- The MaskGIT transformer, see [MaskGIT Transformer](#2.2)
- Mask scheduling used during inference, see [Mask Scheduling](#6.2)

---

# Page: Mask Scheduling

# Mask Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/libml/mask_schedule.py](maskgit/libml/mask_schedule.py)
- [maskgit/libml/parallel_decode.py](maskgit/libml/parallel_decode.py)

</details>



Mask scheduling is a critical component of MaskGIT's parallel decoding process that determines how many tokens remain masked during each iteration of the generation procedure. This page explains the mask scheduling algorithms, their implementation, and how they integrate with the parallel decoding process described in [Parallel Decoding](#2.3).

## Purpose

The purpose of mask scheduling is to define a function that determines what proportion of tokens should remain masked at each step of the iterative generation process. Different scheduling functions can significantly impact generation quality and speed by controlling how gradually or rapidly tokens are revealed during the generation process.

Sources: [maskgit/libml/mask_schedule.py:15-16](), [maskgit/libml/parallel_decode.py:15]()

## Mask Schedule Function

The core of mask scheduling is implemented in the `schedule` function in `mask_schedule.py`:

```mermaid
flowchart TD
    Input["Input: ratio, total_unknown, method"] --> Method{"Select Schedule Method"}
    Method -->|"uniform"| Uniform["mask_ratio = 1 - ratio"]
    Method -->|"cosine"| Cosine["mask_ratio = cos(π/2 * ratio)"]
    Method -->|"pow{exponent}"| Power["mask_ratio = 1 - ratio^exponent"]
    Method -->|"log"| Log["mask_ratio = -log2(ratio) / log2(total_unknown)"]
    Method -->|"exp"| Exp["mask_ratio = 1 - 2^(-log2(total_unknown) * (1-ratio))"]
    Uniform --> Clip
    Cosine --> Clip
    Power --> Clip
    Log --> Clip
    Exp --> Clip
    Clip["Clip mask_ratio to [ε, 1]"] --> Output["Output: mask_ratio"]
```

The `schedule` function takes the following parameters:
- `ratio`: A value between 0 and 1 representing progress through the decoding process
- `total_unknown`: The total number of tokens that can be masked (e.g., 256 for 256×256 images)
- `method`: The scheduling method to use (default is "cosine")

Available scheduling methods include:
- **uniform**: Linear decrease in mask ratio (mask_ratio = 1 - ratio)
- **cosine**: Cosine-based decrease in mask ratio (mask_ratio = cos(π/2 * ratio))
- **pow{exponent}**: Power-based decrease with custom exponent (mask_ratio = 1 - ratio^exponent)
- **log**: Logarithmic decrease based on total_unknown
- **exp**: Exponential decrease based on total_unknown

Sources: [maskgit/libml/mask_schedule.py:21-52]()

## Mask Scheduling in Practice

During inference, the ratio parameter is calculated as `t/T`, where `t` is the current iteration and `T` is the total number of iterations. The resulting mask ratio is then used to determine how many tokens to mask in the next iteration.

```mermaid
flowchart LR
    subgraph "Mask Scheduling in Decoding Process"
        A["Current iteration t"] --> B["Calculate ratio = t/T"]
        B --> C["Determine mask_ratio = schedule(ratio, total_unknown, method)"]
        C --> D["Calculate tokens to mask = floor(unknown_number_in_beginning * mask_ratio)"]
        D --> E["Mask lowest confidence tokens"]
        E --> F["Predict new values for masked tokens"]
        F --> G["Next iteration t+1"]
        G --> |"Loop until t = T"| B
    end
```

### Scheduling Behavior Comparison

Different mask scheduling methods produce different masking behaviors over time:

```mermaid
flowchart TD
    subgraph "Mask Ratio Curves by Method"
        Axis["Horizontal: Ratio (t/T)<br/>Vertical: Mask Ratio"] --- Methods

        Methods --- Uniform["Uniform:<br/>Linear decrease"]
        Methods --- Cosine["Cosine:<br/>Starts slow, accelerates in middle"]
        Methods --- Power["Power:<br/>Different decay rates based on exponent"]
        Methods --- Log["Log:<br/>Rapid initial decrease, slow finish"]
        Methods --- Exp["Exp:<br/>Slow initial decrease, rapid finish"]
    end
```

The cosine schedule (the default in MaskGIT) starts with a slow decrease in the mask ratio, accelerates in the middle iterations, and then slows down again toward the end. This behavior has been empirically shown to work well for image generation tasks.

Sources: [maskgit/libml/mask_schedule.py:21-52](), [maskgit/libml/parallel_decode.py:134-136]()

## Implementation in Parallel Decode

In the `decode` function, the mask scheduling is integrated with the token selection process:

1. The model predicts logits for the current sequence
2. These logits are converted to probabilities
3. New token values are sampled for currently masked positions
4. The mask ratio for the next iteration is calculated using the schedule function
5. Tokens with the lowest confidence scores are masked according to the mask ratio
6. The process repeats for the next iteration

Key implementation details:
- The mask length is calculated as `floor(unknown_number_in_the_beginning * mask_ratio)`
- At least one token is always kept from the current predictions
- At least one token is always masked for the next iteration (unless we're in the final iteration)
- A temperature parameter controls the randomness of the masking process, which decreases over time

```mermaid
sequenceDiagram
    participant Decoder as "Decoder Loop"
    participant MaskSched as "Mask Scheduler"
    participant Model as "Transformer Model"
    
    Decoder->>Model: Request token predictions
    Model->>Decoder: Return logits for all positions
    Decoder->>Decoder: Sample new token values
    Decoder->>MaskSched: Request mask ratio (step/total_steps)
    MaskSched->>MaskSched: Calculate ratio = step/total_steps
    MaskSched->>MaskSched: Apply schedule function
    MaskSched->>Decoder: Return mask_ratio
    Decoder->>Decoder: Calculate tokens to mask
    Decoder->>Decoder: Apply confidence-based masking
    Note over Decoder: Save current tokens to final_seqs
    Decoder->>Decoder: Move to next iteration
```

Sources: [maskgit/libml/parallel_decode.py:79-170](), [maskgit/libml/parallel_decode.py:134-161]()

## Temperature Control for Masking

The `mask_by_random_topk` function introduces controlled randomness in the token selection process. This function combines token confidence scores with Gumbel noise to determine which tokens to mask:

1. Confidence scores are calculated from the token probabilities
2. Gumbel noise is added to introduce randomness
3. A temperature parameter controls the level of randomness:
   - Higher temperature increases randomness
   - Lower temperature makes the selection more deterministic based on confidence scores
4. As generation progresses, the temperature is gradually reduced using `choice_temperature * (1. - ratio)`

This temperature annealing ensures that:
- Early iterations have more exploration (higher randomness)
- Later iterations are more exploitation-focused (more deterministic based on confidence)

Sources: [maskgit/libml/parallel_decode.py:29-56](), [maskgit/libml/parallel_decode.py:157-159]()

## Practical Considerations

When using MaskGIT for generative tasks, the choice of mask scheduling method and parameters can significantly impact results:

- The default **cosine** schedule works well for most image generation tasks
- For faster generation with fewer iterations, **pow** schedules with higher exponents can be used
- The number of iterations (`num_iter`) should be chosen considering the trade-off between quality and speed
- Temperature parameters can be adjusted to control the diversity of generated samples

The choice of mask scheduling method is provided as a parameter to the `decode` function via the `mask_scheduling_method` parameter, with "cosine" being the default.

Sources: [maskgit/libml/parallel_decode.py:86](), [maskgit/libml/parallel_decode.py:134-136]()

---

# Page: Neural Network Components

# Neural Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maskgit/nets/discriminator.py](maskgit/nets/discriminator.py)
- [maskgit/nets/layers.py](maskgit/nets/layers.py)

</details>



This document describes the custom neural network components used in the MaskGIT system. These components serve as building blocks for both the VQGAN Tokenizer (see [VQGAN Tokenizer](#2.1)) and the MaskGIT Transformer (see [MaskGIT Transformer](#2.2)), enabling the system's image generation and editing capabilities.

## Core Utility Layers

MaskGIT implements several fundamental neural network layers and utilities that form the foundation of its architecture.

```mermaid
flowchart TD
    subgraph "Core Neural Network Components"
        A["Normalization Layers"] --> A1["BatchNorm"]
        A --> A2["LayerNorm"]
        A --> A3["GroupNorm"]
        
        B["Resampling Operations"] --> B1["upsample()"]
        B --> B2["dsample()"]
        B --> B3["BlurPool2D"]
        
        C["Utility Functions"] --> C1["_l2_normalize()"]
        C --> C2["tensorflow_style_avg_pooling()"]
    end
```

Sources: [maskgit/nets/layers.py:31-47](). [maskgit/nets/layers.py:49-66](), [maskgit/nets/layers.py:69-101]()

### Normalization Layers

MaskGIT provides a flexible normalization system through the `get_norm_layer` function, which supports three types of normalization:

| Normalization Type | Description | Parameters |
|-------------------|-------------|------------|
| BatchNorm (BN) | Normalizes activations within a batch | momentum=0.9, epsilon=1e-5 |
| LayerNorm (LN) | Normalizes across feature dimensions | - |
| GroupNorm (GN) | Normalizes across groups of channels | - |

The implementation allows for consistent normalization throughout the architecture while supporting different training and inference modes.

Sources: [maskgit/nets/layers.py:49-66]()

### Resampling Operations

MaskGIT includes specialized resampling operations for manipulating feature maps:

1. **Upsampling** (`upsample`): Increases spatial dimensions using nearest neighbor interpolation.
   ```python
   def upsample(x, factor=2):
     n, h, w, c = x.shape
     x = jax.image.resize(x, (n, h * factor, w * factor, c), method='nearest')
     return x
   ```

2. **Downsampling** (`dsample`): Reduces spatial dimensions using average pooling.
   ```python
   def dsample(x):
     return tensorflow_style_avg_pooling(x, (2, 2), strides=(2, 2), padding='same')
   ```

3. **Blur Pooling** (`BlurPool2D`): Applies a blur filter before downsampling to improve shift invariance.

Sources: [maskgit/nets/layers.py:94-101](), [maskgit/nets/discriminator.py:42-87]()

## StyleGAN-based Discriminator

The discriminator in MaskGIT is based on the StyleGAN architecture and plays a crucial role in the VQGAN training process.

```mermaid
classDiagram
    class Discriminator {
        +config: ConfigDict
        +train: bool
        +dtype: jnp.float32
        +setup()
        +__call__(x)
    }
    
    class ResBlock {
        +filters: int
        +activation_fn: Any
        +blur_resample: bool
        +__call__(x)
    }
    
    class BlurPool2D {
        +filter_size: int
        +strides: Tuple[int, int]
        +padding: str
        +setup()
        +__call__(inputs)
    }
    
    Discriminator --> ResBlock : uses
    ResBlock --> BlurPool2D : uses conditionally
```

Sources: [maskgit/nets/discriminator.py:42-87](), [maskgit/nets/discriminator.py:90-117](), [maskgit/nets/discriminator.py:120-161]()

### BlurPool2D Layer

The `BlurPool2D` layer implements the technique described in "Making Convolutional Networks Shift-Invariant Again" (Zhang et al.) to improve shift invariance in convolutional networks. It applies a blur filter before downsampling:

1. Supports filter sizes of 3, 4, 5, 6, or 7
2. Creates a separable 2D filter from 1D binomial coefficients
3. Applies the filter as a depthwise convolution
4. Downsamples using the specified strides

```mermaid
flowchart TD
    A["Input Feature Map"] --> B["Create Blur Filter"]
    B --> C["Apply Depthwise Convolution"]
    C --> D["Downsample via Strided Convolution"]
    D --> E["Output Feature Map"]
```

Sources: [maskgit/nets/discriminator.py:42-87]()

### ResBlock

The `ResBlock` is a StyleGAN-inspired residual block used in the discriminator:

```mermaid
flowchart LR
    A["Input"] --> B["Conv 3×3"]
    B --> C["Activation (Leaky ReLU)"]
    C --> D{"blur_resample?"}
    D -->|"Yes"| E["BlurPool2D"]
    D -->|"No"| F["Average Pooling (dsample)"]
    
    A --> G{"blur_resample?"}
    G -->|"Yes"| H["BlurPool2D"]
    G -->|"No"| I["Average Pooling (dsample)"]
    I --> J["Conv 1×1"]
    H --> J
    
    F --> K["Conv 3×3"]
    E --> K
    K --> L["Activation (Leaky ReLU)"]
    
    J --> M["Add & Normalize (÷ √2)"]
    L --> M
    M --> N["Output"]
```

The ResBlock implements two processing paths:
1. **Main path**: Conv3×3 → Activation → Downsample → Conv3×3 → Activation
2. **Skip path**: Downsample → Conv1×1

These paths are combined with a skip connection and normalized by dividing by √2 for improved training stability.

Sources: [maskgit/nets/discriminator.py:90-117]()

### Discriminator Architecture

The `Discriminator` class implements a multi-scale architecture that processes images at different resolutions:

1. Starts with an initial 3×3 convolutional layer
2. Processes the feature maps through a series of ResBlocks, progressively reducing spatial dimensions
3. Applies a final 3×3 convolution followed by dense layers to produce the discriminator output

The number of filters at each resolution follows this pattern:
- 4×4 to 32×32: 512 filters
- 64×64: 256 × channel_multiplier
- 128×128: 128 × channel_multiplier
- 256×256: 64 × channel_multiplier
- 512×512: 32 × channel_multiplier
- 1024×1024: 16 × channel_multiplier

```mermaid
flowchart TD
    A["Input Image"] --> B["Initial Conv 3×3"]
    B --> C["Activation (Leaky ReLU)"]
    
    C --> D["ResBlock Series"]
    D --> |"Progressive Downsampling"| E["Final Conv 3×3"]
    E --> F["Activation (Leaky ReLU)"]
    F --> G["Flatten"]
    G --> H["Dense Layer"]
    H --> I["Activation (Leaky ReLU)"]
    I --> J["Output Dense Layer"]
```

Sources: [maskgit/nets/discriminator.py:120-161]()

## Integration with MaskGIT System

These neural network components are integrated into the broader MaskGIT system architecture, particularly in the VQGAN Tokenizer component which requires a discriminator during training.

```mermaid
flowchart TD
    subgraph "MaskGIT System"
        A["VQGAN Tokenizer"] --> B["Encoder"]
        A --> C["Decoder"]
        A --> D["Vector Quantizer"]
        
        E["MaskGIT Transformer"] --> F["Self-Attention Layers"]
        E --> G["Feed-Forward Networks"]
        
        H["Parallel Decoding"] --> I["Mask Scheduling"]
    end
    
    subgraph "Neural Network Components"
        J["Normalization Layers"]
        K["Resampling Operations"]
        L["Discriminator"] --> M["ResBlock"]
        M --> N["BlurPool2D"]
    end
    
    B -.-> J & K
    C -.-> J & K
    L -.-> A
    F -.-> J
    G -.-> J
```

The neural network components described in this document provide essential building blocks used throughout the MaskGIT architecture:

1. **Normalization layers** maintain stability during training in both the VQGAN components and the transformer.
2. **Resampling operations** enable the encoder and decoder to manipulate feature map dimensions.
3. **The discriminator architecture** provides adversarial training signals for the VQGAN tokenizer.

These components work together to enable MaskGIT's masked generative image modeling capabilities.

Sources: [maskgit/nets/discriminator.py](), [maskgit/nets/layers.py]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



This document provides guidance for developers interested in contributing to the MaskGIT project. It covers the setup process, contribution workflow, and important guidelines to follow when submitting code to this repository. For information about using MaskGIT, see [MaskGIT Overview](#1) or the [Quick Start Guide](#1.2).

## Prerequisites and Setup

Before contributing to MaskGIT, ensure your development environment is properly configured with the required dependencies.

### Environment Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/google-research/maskgit.git
   cd maskgit
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

The MaskGIT repository requires the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| numpy | ≥1.21.5 | Numerical computing |
| tensorflow | 2.8.0 | Machine learning framework |
| matplotlib | 3.2.2 | Visualization library |
| jax | ≥0.3.4 | High-performance computing |
| flax | ≥0.4.1 | Neural network library |

Sources: [requirements.txt:1-6]()

## Contribution Process

The following diagram outlines the general contribution workflow for the MaskGIT project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Setup Development Environment"]
    B --> C["Identify Issue or Feature"]
    C --> D["Create Feature Branch"]
    D --> E["Implement Changes"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -- No --> E
    G -- Yes --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{Approved?}
    J -- No --> K["Address Feedback"]
    K --> I
    J -- Yes --> L["Merge to Main Branch"]
```

### Finding Issues to Work On

Before starting work, check the GitHub Issues tab for open issues labeled as "good first issue" or "help wanted." If you have a new feature or bug fix in mind, create a new issue to discuss it before implementation.

### Making and Testing Changes

1. Create a new branch for your changes
2. Implement your feature or fix
3. Add appropriate tests
4. Ensure your code follows the project's style guidelines
5. Verify that all tests pass before submitting a pull request

### Code Style and Documentation

When contributing to MaskGIT, adhere to the coding style used throughout the existing codebase. Key points include:

- Write clear, readable code with meaningful variable names
- Include docstrings for all functions, classes, and modules
- Document complex algorithms with comments
- Add type hints where appropriate

## Legal Requirements

### Contributor License Agreement

As stated in the project guidelines, all contributions must be accompanied by a Contributor License Agreement (CLA):

> Contributions to this project must be accompanied by a Contributor License Agreement (CLA). You (or your employer) retain the copyright to your contribution; this simply gives us permission to use and redistribute your contributions as part of the project.

You can sign the CLA at https://cla.developers.google.com/. Usually, you only need to submit a CLA once, even if you contribute to multiple Google projects.

Sources: [CONTRIBUTING.md:6-17]()

### Code Reviews

All contributions require code review:

> All submissions, including submissions by project members, require review. We use GitHub pull requests for this purpose.

Sources: [CONTRIBUTING.md:19-24]()

### License Compliance

MaskGIT is licensed under the Apache License 2.0. Ensure that your contributions comply with this license. Any new files should include the appropriate license header.

Sources: [LICENSE:1-202]()

## Project Structure for Contributors

The following diagram illustrates the main components of MaskGIT and their relationships, highlighting areas where contributors might focus their efforts:

```mermaid
graph TD
    subgraph "MaskGIT Contribution Areas"
        A["maskgit/architecture"] --> B["maskgit/vqgan"]
        A --> C["maskgit/transformer"]
        A --> D["maskgit/parallel_decode"]
        
        B --> B1["Vector Quantizer"]
        B --> B2["VQVAE Encoder/Decoder"]
        
        C --> C1["MaskGIT Transformer Layers"]
        C --> C2["Masked Token Modeling"]
        
        D --> D1["Mask Scheduling"]
        D --> D2["Token Confidence Scoring"]
        
        E["maskgit/demo"] --> E1["Class-Conditional Generation"]
        E --> E2["Region-Based Image Editing"]
        
        F["Testing & Documentation"] --> F1["Unit Tests"]
        F --> F2["Integration Tests"]
        F --> F3["Demo Notebooks"]
        F --> F4["API Documentation"]
    end
```

### Key Areas for Contribution

1. **VQGAN Tokenizer Improvements**
   - Enhancing the Vector Quantizer component
   - Optimizing the encoder/decoder architecture

2. **Transformer Model Enhancements**
   - Improving the masked token prediction accuracy
   - Optimizing transformer architecture for better performance

3. **Parallel Decoding Optimizations**
   - Creating new mask scheduling algorithms
   - Enhancing the token confidence scoring mechanism

4. **Demo Applications**
   - Developing new examples showcasing MaskGIT capabilities
   - Improving existing demos with better UI/UX

5. **Documentation and Testing**
   - Expanding unit and integration test coverage
   - Enhancing API documentation
   - Creating tutorial content

## Submission Process

The following diagram illustrates the pull request review and merge process:

```mermaid
sequenceDiagram
    participant Contributor
    participant Reviewer
    participant Repository
    
    Contributor->>Repository: Fork Repository
    Contributor->>Contributor: Make Changes
    Contributor->>Repository: Create Pull Request
    Repository->>Reviewer: Notify of New PR
    Reviewer->>Repository: Review Code
    
    alt Changes Requested
        Reviewer->>Contributor: Request Changes
        Contributor->>Contributor: Address Feedback
        Contributor->>Repository: Update Pull Request
        Repository->>Reviewer: Re-review
    else Approved
        Reviewer->>Repository: Approve PR
        Repository->>Repository: Merge Changes
        Repository->>Contributor: Notify of Merge
    end
```

### Pull Request Guidelines

When submitting a pull request:

1. **Provide a clear description** of your changes
2. **Reference any related issues** using GitHub's issue linking
3. **Keep changes focused** - address one concern per pull request
4. **Include tests** demonstrating the functionality of your changes
5. **Update documentation** as needed

## Community Guidelines

As stated in the CONTRIBUTING.md file:

> This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/).

Contributors are expected to adhere to these guidelines in all interactions within the project.

Sources: [CONTRIBUTING.md:26-29]()

## Getting Help

If you have questions or need assistance with your contribution, you can:

1. Open an issue on GitHub with your question
2. Ask for clarification in an existing relevant issue
3. Include questions or areas of uncertainty in your pull request description

By following these guidelines, you'll help maintain the quality and consistency of the MaskGIT codebase while making your contribution process smoother.